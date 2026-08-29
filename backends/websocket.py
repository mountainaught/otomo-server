from fastapi import APIRouter, WebSocket, WebSocketDisconnect
import ble

router = APIRouter()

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