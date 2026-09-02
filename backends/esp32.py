import asyncio
import logging
from serial import Serial, SerialException

logger = logging.getLogger(__name__)


class ESP32:
    def __init__(self):
        self.stream = None
        self._task = None

    def start(self):
        logger.info("connecting to esp32...")
        try:
            self.stream = Serial('/dev/ttyUSB0', 115200)
        except SerialException:
            logger.error("no serial device present. skipping.")
            return

        asyncio.sleep(2)
        self.stream.reset_input_buffer()

        logger.info("esp connected!")
        self._task = asyncio.create_task(self._run())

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