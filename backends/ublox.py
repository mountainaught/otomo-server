import asyncio
import logging
from serial import Serial, SerialException
from pyubx2 import UBXReader
from backends import ble
from backends.websocket import manager

logger = logging.getLogger(__name__)


class Ublox:
    def __init__(self):
        # add error handling for missing device
        self.stream = None
        self.ubx = None
        self._task = None

    def start(self):
        try:
            self.stream = Serial('/dev/ttyACM0', 9600)
        except SerialException:
            logger.warning("no serial device present. skipping.")
            return False

        self.ubx = UBXReader(self.stream)
        logger.info("ubx started!")
        self._task = asyncio.create_task(self._run())
        return True

    async def stop(self):
        if self._task is not None:
            self._task.cancel()
            try:
                await self._task
            except asyncio.CancelledError:
                pass
        self.stream.close()

    async def _run(self):
        loop = asyncio.get_running_loop()
        while True:
            raw_data, parsed_data = await loop.run_in_executor(None, self.ubx.read)

            if parsed_data is None:
                continue

            if parsed_data.identity == "NAV-PVT":
                lat, lon = parsed_data.lat, parsed_data.lon
                logger.info("ubx rcv: %d, %d", lat, lon)

                # consider changing ble to avoid having one thread await another
                await ble.push_location(lat, lon)
                await manager.broadcast({
                    "type": "position",
                    "lat": lat,
                    "lon": lon,
                })
