import logging
from enum import Enum

logger = logging.getLogger(__name__)


class DEST(Enum):
    WS = "websocket"
    BLE = "ble"
    UBX = "ublox"
    ESP32 = "esp32"


class Bus:
    def __init__(self):
        self._handlers = {}

    def add_handler(self, dest: DEST, handler):
        self._handlers[dest] = handler
        logger.debug(f"added handler {handler} for {dest}")

    def dispatch(self, *dests: DEST, data: dict):
        for dest in dests:
            self._handlers[dest](data)
            logger.debug(f"routed {data} to {dest}")


bus = Bus()
