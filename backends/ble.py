import asyncio
import logging
import struct
from typing import Dict

from bless import (
    BlessServer,
    GATTCharacteristicProperties,
    GATTAttributePermissions,
)

from backends.websocket import manager

CMD_SERVICE = "ad23266b-4eb2-47f4-9cf7-6d17c9ab3e2d"
CMD_GREET_CHAR = "750a9aaf-bcc1-41be-9960-89ed077f944a"

LNS_SERVICE = "00001819-0000-1000-8000-00805f9b34fb"
LNS_LOC_CHAR = "00002a67-0000-1000-8000-00805f9b34fb"

logger = logging.getLogger(__name__)


# todo: add heartbeats, connection checks, reconnect, etc

class BLE:
    def __init__(self, on_status):
        self._server: BlessServer | None = None
        self.on_status = on_status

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
            await manager.broadcast({
                "type": "status",
                "id": "status-ble",
                "value": "FAULT"
            })
        else:
            logger.info("ble started!")
            await manager.broadcast({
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

    # def is_running(self):
    #     return self._server is not None

    async def push_command(self, cmd):
        if self._server is None:
            raise RuntimeError("server no runnington")

        characteristic = self._server.get_characteristic(CMD_GREET_CHAR)
        characteristic.value = bytearray(cmd, 'utf-8')
        self._server.update_value(CMD_SERVICE, CMD_GREET_CHAR)

        return cmd

    async def push_location(self, lat, lon):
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
