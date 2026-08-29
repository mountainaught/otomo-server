import asyncio
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from backends import websocket, ble
from backends.ublox import Ublox

ubx = Ublox()


@asynccontextmanager
async def lifespan(app: FastAPI):
    loop = asyncio.get_running_loop()

    await ble.start(loop)
    ubx.start()
    yield
    await ubx.stop()
    await ble.stop()
app = FastAPI(lifespan=lifespan)
app.include_router(websocket.router)
app.mount("/static", StaticFiles(directory="static"), name="static")


@app.get("/")
async def get():
    return FileResponse("static/index.html")
