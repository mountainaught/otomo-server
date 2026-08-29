import asyncio
import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from backends import websocket, ble
from backends.ublox import Ublox

ubx = Ublox()
logging.basicConfig(level=logging.INFO)


@asynccontextmanager
async def lifespan(app: FastAPI):
    loop = asyncio.get_running_loop()

    logging.info("starting async loops ble and ublox...")
    await ble.start(loop)
    ubx.start()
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
