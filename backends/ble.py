import asyncio
import logging
import struct
from typing import Dict
from backends.bus import bus, DEST

from bless import (
    BlessServer,
    GATTCharacteristicProperties,
    GATTAttributePermissions,
)

CMD_SERVICE = "ad23266b-4eb2-47f4-9cf7-6d17c9ab3e2d"
CMD_GREET_CHAR = "750a9aaf-bcc1-41be-9960-89ed077f944a"

LNS_SERVICE = "00001819-0000-1000-8000-00805f9b34fb"
LNS_LOC_CHAR = "00002a67-0000-1000-8000-00805f9b34fb"

logger = logging.getLogger(__name__)


class BLE:
    def __init__(self):
        self._server: BlessServer | None = None

    async def start(self):
        if self._server is not None:
            return

        gatt: Dict = {
            LNS_SERVICE: {
                LNS_LOC_CHAR: {
                    "Properties": (
                            GATTCharacteristicProperties.read
                            | GATTCharacteristicProperties.notify
                    ),
                    "Permissions": GATTAttributePermissions.readable,
                    "Value": None,
                }
            },
            CMD_SERVICE: {
                CMD_GREET_CHAR: {
                    "Properties": (
                            GATTCharacteristicProperties.read
                            | GATTCharacteristicProperties.notify
                    ),
                    "Permissions": GATTAttributePermissions.readable,
                    "Value": None,
                }
            }
        }

        server = BlessServer(name="Five", loop=asyncio.get_running_loop())
        await server.add_gatt(gatt)
        fault = False

        logger.info("REGISTERED:")
        for service_uuid, characteristics in gatt.items():
            logger.info(service_uuid)
            for char_uuid in characteristics:
                try:
                    char = server.get_characteristic(char_uuid)
                    logger.info("  %s => %s", char_uuid, char)
                except Exception as e:
                    logger.info("  => ERROR:", char_uuid, repr(e))
                    fault = True

        await server.start()

        if fault:
            logger.info("ble started with errors")
            bus.dispatch(DEST.WS, data={
                "type": "status",
                "id": "status-ble",
                "value": "FAULT"
            })
        else:
            logger.info("ble started!")
            bus.dispatch(DEST.WS, data={
                "type": "status",
                "id": "status-ble",
                "value": "OK"
            })

        self._server = server

    async def stop(self):
        if self._server is None:
            return

        await self._server.stop()
        self._server = None

    def handle_message(self, data):
        data_type = data.get("type")
        if data_type == "cmd":
            asyncio.create_task(self._push_command(data.get("value")))
        elif data_type == "lns":
            lat = data.get("gps-lat")
            lon = data.get("gps-lon")
            asyncio.create_task(self._push_location(lat, lon))

    async def _push_command(self, cmd):
        if self._server is None:
            logger.error("ble not running, can't push cmd %s", cmd)

        logger.debug("rcv cmd, pushing %s", cmd)
        characteristic = self._server.get_characteristic(CMD_GREET_CHAR)
        characteristic.value = bytearray(cmd, 'utf-8')
        self._server.update_value(CMD_SERVICE, CMD_GREET_CHAR)

    async def _push_location(self, lat, lon):
        try:
            if self._server is None:
                return

            logger.debug("rcv lns, pushing %d, %d", lat, lon)

            # format, LNS flags (lat n lon), latitude, longitude
            payload = struct.pack('<Hii', (1 << 2) | (0b01 << 7),
                                  int(lat * 1e7), int(lon * 1e7))

            char = self._server.get_characteristic(LNS_LOC_CHAR)
            char.value = bytearray(payload)
            self._server.update_value(LNS_SERVICE, LNS_LOC_CHAR)

        except Exception:
            logger.exception("Failed to push LNS location")
