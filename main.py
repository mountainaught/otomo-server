import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse

from backends import websocket
from backends.ublox import Ublox
from backends.ble import BLE
from backends.bus import bus, DEST

logging.basicConfig(level=logging.DEBUG)


ubx = Ublox()
ble = BLE()

bus.add_handler(DEST.WS, websocket.manager.handle_bus)
bus.add_handler(DEST.BLE, ble.handle_message)


@asynccontextmanager
async def lifespan(app: FastAPI):
    logging.info("starting async loops ble and ublox...")
    await ble.start()
    await ubx.start()
    logging.info("done!")
    yield
    await ubx.stop()
    await ble.stop()
app = FastAPI(lifespan=lifespan)
app.include_router(websocket.router)
app.mount("/static", StaticFiles(directory="static"), name="static")


@app.get("/")
async def get():
    return FileResponse("static/index.html")
