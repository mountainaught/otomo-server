import asyncio
import logging
from serial import Serial, SerialException

from backends.bus import bus
from backends.websocket import manager

logger = logging.getLogger(__name__)


class ESP32:
    def __init__(self):
        self.stream = None
        self._task = None

    async def start(self, DATA=None):
        logger.info("connecting to esp32...")
        try:
            self.stream = Serial('/dev/ttyUSB0', 115200)
        except SerialException:
            logger.error("no serial device present. skipping.")
            await (bus.dispatch(DATA.WS, {
                "type": "status",
                "id": "status-esp",
                "value": "FAULT"
            }))
            return

        await asyncio.sleep(2)
        self.stream.reset_input_buffer()
        logger.info("esp connected!")
        self._task = asyncio.create_task(self._run())

        await manager.broadcast({
            "type": "status",
            "id": "status-esp",
            "value": "OK"
        })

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
