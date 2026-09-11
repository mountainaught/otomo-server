import asyncio
import logging
from serial import Serial, SerialException
from pyubx2 import UBXReader
from backends.bus import bus, DEST

logger = logging.getLogger(__name__)


class Ublox:
    def __init__(self):
        self.stream = None
        self.ubx = None
        self._task = None

    async def start(self):
        try:
            self.stream = Serial('/dev/cu.usbmodem1101', 9600)
        except SerialException:
            logger.warning("no serial device present. skipping.")
            bus.dispatch(DEST.WS, message={
                "type": "status",
                "id": "status-gps",
                "data": "FAULT"
            })
            return False

        self.ubx = UBXReader(self.stream)
        logger.info("ubx started!")
        bus.dispatch(DEST.WS, message={
            "type": "status",
            "id": "status-gps",
            "data": "OK"
        })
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
                alt = parsed_data.hMSL / 1000.0  # meters
                spd = parsed_data.gSpeed * 0.0036  # km/h
                fix = 1 if (parsed_data.gnssFixOk and parsed_data.fixType >= 2) else 0
                logger.info("ubx rcv: %d, %d", lat, lon)

                bus.dispatch(DEST.BLE, DEST.WS, message={
                    "type": "lns",
                    "id": "",
                    "data": {
                        "lat": lat,
                        "lon": lon,
                        "alt": alt,
                        "spd": spd,
                        "fix": fix
                    }})
