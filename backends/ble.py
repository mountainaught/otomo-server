import asyncio
import logging
import struct
from typing import Dict

from bless import (
    BlessServer,
    GATTCharacteristicProperties,
    GATTAttributePermissions,
)

CMD_SERVICE = "ad23266b-4eb2-47f4-9cf7-6d17c9ab3e2d"
CMD_GREET_CHAR = "750a9aaf-bcc1-41be-9960-89ed077f944a"

LNS_SERVICE = "00001819-0000-1000-8000-00805f9b34fb"
LNS_LOC_CHAR = "00002a67-0000-1000-8000-00805f9b34fb"

_server: BlessServer | None = None

logger = logging.getLogger(__name__)


async def start(loop: asyncio.AbstractEventLoop):
    global _server

    if _server is not None:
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

    server = BlessServer(name="Five", loop=loop)
    await server.add_gatt(gatt)
    logger.info("REGISTERED:")
    for service_uuid, characteristics in gatt.items():
        logger.info(service_uuid)
        for char_uuid in characteristics:
            try:
                char = server.get_characteristic(char_uuid)
                logger.info("  ", char_uuid, "=>", char)
            except Exception as e:
                logger.info("  ", char_uuid, "=> ERROR:", repr(e))

    await server.start()
    logger.info("ble started!")
    _server = server


async def stop():
    global _server
    if _server is None:
        return

    await _server.stop()
    _server = None


def is_running():
    return _server is not None


async def push_command(cmd):
    if _server is None:
        raise RuntimeError("server no runnington")

    characteristic = _server.get_characteristic(CMD_GREET_CHAR)
    characteristic.value = bytearray(cmd, 'utf-8')
    _server.update_value(CMD_SERVICE, CMD_GREET_CHAR)

    return cmd


async def push_location(lat, lon):
    try:
        if _server is None:
            return

        logger.debug("rcv lns, pushing %d, %d", lat, lon)

        # format, LNS flags (lat n lon), latitude, longitude
        payload = struct.pack('<Hii', (1 << 2) | (0b01 << 7),
                              int(lat * 1e7), int(lon * 1e7))

        char = _server.get_characteristic(LNS_LOC_CHAR)
        char.value = bytearray(payload)
        _server.update_value(LNS_SERVICE, LNS_LOC_CHAR)

    except Exception:
        logger.exception("Failed to push LNS location")
