import asyncio
import logging
import struct
from bless import (
    BlessServer,
    GATTCharacteristicProperties,
    GATTAttributePermissions,
)

SERVICE_UUID = "d10d951b-aecd-44f0-ad4d-42eaeb1106bd"
DATA_CHAR_UUID = "51FF12BB-3ED8-46E5-B4F9-D64E2FEC021B"

LNS_SERVICE = "00001819-0000-1000-8000-00805f9b34fb"
LNS_LOC_CHAR = "00002a67-0000-1000-8000-00805f9b34fb"

_server: BlessServer | None = None

logger = logging.getLogger(__name__)


async def start(loop: asyncio.AbstractEventLoop):
    global _server

    if _server is not None:
        return

    gatt = {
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
        SERVICE_UUID: {
            DATA_CHAR_UUID: {
                "Properties": GATTCharacteristicProperties.read,
                "Permissions": GATTAttributePermissions.readable,
                "Value": None,
            }
        }
    }

    server = BlessServer(name="Five", loop=loop)
    await server.add_gatt(gatt)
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


async def push(value):
    if _server is None:
        raise RuntimeError("server no runnington")

    characteristic = _server.get_characteristic(DATA_CHAR_UUID)
    characteristic.value = bytes([int(value)])
    _server.update_value(SERVICE_UUID, DATA_CHAR_UUID)

    return value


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
