import asyncio
import logging
from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from uvicorn.protocols.utils import ClientDisconnected
from backends.bus import bus, DEST

router = APIRouter()
logger = logging.getLogger(__name__)


class ConnectionManager:
    """multiple websocket management implementation"""
    def __init__(self):
        self.active: set[WebSocket] = set()
        self.queue = []  # todo: add some form of duplication-overwriting so stale data isn't stored

    async def connect(self, websocket: WebSocket):
        """manages new connections and dispatches latest queued data if first device"""
        await websocket.accept()
        self.active.add(websocket)
        logger.info("added new websocket")

        if self.queue:
            for data in self.queue:
                logger.debug("dispatching from queue: %s", data)
                await websocket.send_json(data)
            self.queue.clear()

    def disconnect(self, websocket: WebSocket):
        """manages disconnections"""
        self.active.discard(websocket)
        logger.info("removed websocket")

    def handle_bus(self, data: dict):
        """handles incoming data from the bus"""
        asyncio.create_task(self.broadcast(data))

    async def broadcast(self, data: dict):
        """broadcasts data to websockets. if none are active, data is queued until one becomes active"""
        dead = set()

        if not self.active:
            logger.debug(f"no active websocket, adding {data} to queue")
            if data.get("type") != "status":
                return

            self.queue.append(data)
            return

        logger.debug("rcv data, broadcasting %s", data)
        for ws in self.active.copy():
            try:
                await ws.send_json(data)
            except ClientDisconnected:
                logger.info("client disconnected, removing")
                dead.add(ws)

        self.active -= dead


manager = ConnectionManager()


@router.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await manager.connect(websocket)
    try:
        while True:
            message = await websocket.receive_text()
            logger.info("received message: %s from websocket", message)
            data = {"type": "cmd", "value": message}
            bus.dispatch(DEST.BLE, data=data)
            await manager.broadcast(data)

    except WebSocketDisconnect:
        pass
