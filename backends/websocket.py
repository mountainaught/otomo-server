import logging
import asyncio
from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from backends import ble

router = APIRouter()
logger = logging.getLogger(__name__)

clients: set[WebSocket] = set()
broadcast_queue: asyncio.Queue[dict] = asyncio.Queue()


# note for future: might bring back connection manager. whole program could use some
# oop design and error handling but idk even what a asyncio is
def queue(data: dict):
    logger.info("rcv lns, queueing...")
    broadcast_queue.put(data)


async def broadcast():
    while True:
        data = await broadcast_queue.get()
        logger.info("broadcasting %s", data)

        for ws in clients.copy():
            try:
                await ws.send_json(data)
            except Exception:
                clients.discard(ws)


@router.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await websocket.accept()
    try:
        while True:
            message = await websocket.receive_text()
            value = await ble.push(message)
            # switch to json later for even more data
            # await websocket.send_json({"type": "update", "value": value})
            await websocket.send_text(f"Message text was: {value}")

    except WebSocketDisconnect:
        pass
