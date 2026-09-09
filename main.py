import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from backends import websocket
from backends.ublox import Ublox
from backends.ble import BLE

ubx = Ublox()
ble = BLE()
logging.basicConfig(level=logging.DEBUG)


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
