import logging
from fastapi import APIRouter, WebSocket, WebSocketDisconnect
import json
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
        logger.info("removed an websocket")

    async def broadcast(self, data: dict):
        dead = set()
        logger.info("rcv lns, broadcasting %s", data)
        for ws in self.active:
            try:
                await ws.send_text(json.dumps(data))
            except Exception:
                dead.add(ws)
        self.active -= dead


manager = ConnectionManager()


@router.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await manager.connect(websocket)
    try:
        while True:
            message = await websocket.receive_text()
            value = await ble.push(message)
            # switch to json later for even more data
            # await websocket.send_json({"type": "update", "value": value})
            await websocket.send_text(f"Message text was: {value}")

    except WebSocketDisconnect:
        pass
