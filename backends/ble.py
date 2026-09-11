# todo: add a connection state check to see if device is connected, update ws status.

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
        """ble start. registers GATT services, starts bless shell, done."""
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

        server = BlessServer(name="otomo", loop=asyncio.get_running_loop())
        await server.add_gatt(gatt)
        await server.start()

        logger.info("ble started!")
        bus.dispatch(DEST.WS, message={
            "type": "status",
            "id": "status-ble",
            "data": "OK"
        })

        self._server = server

    async def stop(self):
        """stops the ble innit"""
        if self._server is None:
            return

        await self._server.stop()
        self._server = None

    def handle_bus(self, msg):
        """backend bus handler. acts as a static dispatcher for the async pushers"""
        if self._server is None:
            logger.error("ble not running, can't push data %s of type %s",
                         msg.get("data"), msg.get("type"))
            return

        data_type = msg.get("type")
        if data_type == "cmd":
            asyncio.create_task(self._push_command(msg.get("data")))
        elif data_type == "lns":
            data = msg.get("data")
            asyncio.create_task(self._push_location(
                data.get("lat"),
                data.get("lon"),
                data.get("alt"),
                data.get("spd"),
                data.get("fix")))

    async def _handle_on_subscribe(self, characteristic):
        """called when a client subscribes to a characteristic"""
        logger.debug("client subscribed to %s", characteristic.uuid)
        bus.dispatch(DEST.WS, message={
            "type": "status",
            "id": "status-ble",
            "data": "OK"
        })

    async def _push_command(self, cmd):
        """sends a command to the device running otomo-display. what the commands are is TBD"""
        logger.debug("rcv cmd, pushing %s", cmd)
        characteristic = self._server.get_characteristic(CMD_GREET_CHAR)
        characteristic.value = bytearray(cmd, 'utf-8')
        self._server.update_value(CMD_SERVICE, CMD_GREET_CHAR)

    async def _push_location(self, lat, lon, alt, spd, fix):
        """relays location, speed and altitude info from ublox to otomo-display"""
        logger.debug("rcv lns, pushing lat %d, lon %d, alt %d, spd %d, fix %d", lat, lon, alt, spd, fix)

        # flags:  0x00 spd | 0x02 lat/lon | 0x03 alt | 0x07/0x08 fix (enabled)
        flags = ((1 << 0) | (1 << 2) | (1 << 3) | (fix << 7))

        # format, LNS flags, latitude, longitude, altitude, speed
        payload = struct.pack(
            "<HiiiH", flags,
            int(lat * 1e7), int(lon * 1e7),
            int(alt * 100), int(spd * 100)
        )

        char = self._server.get_characteristic(LNS_LOC_CHAR)
        char.value = bytearray(payload)
        self._server.update_value(LNS_SERVICE, LNS_LOC_CHAR)
