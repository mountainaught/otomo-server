import asyncio
from bless import (
    BlessServer,
    GATTCharacteristicProperties,
    GATTAttributePermissions,
)

SERVICE_UUID = "A07498CA-AD5B-474E-940D-16F1FBE7E8CD"
DATA_CHAR_UUID = "51FF12BB-3ED8-46E5-B4F9-D64E2FEC021B"
_server: BlessServer | None = None

async def start(loop: asyncio.AbstractEventLoop):
    global _server

    if _server is not None:
        return

    gatt = {
        SERVICE_UUID: {
            DATA_CHAR_UUID: {
                "Properties": (
                        GATTCharacteristicProperties.read
                        | GATTCharacteristicProperties.notify
                ),
                "Permissions": (
                    GATTAttributePermissions.readable
                    | GATTAttributePermissions.writeable
                ),
                "Value": None,
            }
        }
    }

    server = BlessServer(name="Five", loop=loop)
    await server.add_gatt(gatt)
    await server.start()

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
