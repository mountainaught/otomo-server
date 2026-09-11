import logging
from enum import Enum

logger = logging.getLogger(__name__)


class DEST(Enum):
    """enumerators for the different backends that need to communicate with eachother."""
    WS = "websocket"
    BLE = "ble"
    UBX = "ublox"
    ESP32 = "esp32"


class Bus:
    def __init__(self):
        self._handlers = {}

    def add_handler(self, dest: DEST, handler):
        """assign a destination class' handler to it's enum"""
        self._handlers[dest] = handler
        logger.info(f"added handler {handler} for {dest}")

    def dispatch(self, *dests: DEST, message: dict):
        """routes data to the destination, async stuff is handled there"""
        for dest in dests:
            self._handlers[dest](message)
            logger.debug(f"routed {message} to {dest}")


bus = Bus()
