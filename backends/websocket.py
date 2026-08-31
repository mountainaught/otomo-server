import logging
from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from uvicorn.protocols.utils import ClientDisconnected

from backends import ble

router = APIRouter()
logger = logging.getLogger(__name__)


class ConnectionManager:
    def __init__(self):
        self.active: set[WebSocket] = set()

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active.add(websocket)
        logger.info("added new websocket")

    def disconnect(self, websocket: WebSocket):
        self.active.discard(websocket)
        logger.info("removed websocket")

    async def broadcast(self, data: dict):
        logger.debug("rcv lns, broadcasting %s", data)
        dead = set()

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
            value = await ble.push_command(message)
            await manager.broadcast({"type": "cmd", "value": value})

    except WebSocketDisconnect:
        pass
