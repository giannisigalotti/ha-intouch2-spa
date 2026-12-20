"""Constants for the in.touch2 Spa integration."""

from __future__ import annotations

from homeassistant.const import Platform

DOMAIN = "intouch2_spa"

CONF_CLIENT_ID = "client_id"
CONF_SPA_ADDRESS = "address"
CONF_SPA_IDENTIFIER = "identifier"
CONF_SPA_NAME = "name"

# Options
CONF_SHOW_PING = "show_ping"
CONF_MIN_TARGET = "min_target_temperature"
CONF_MAX_TARGET = "max_target_temperature"

PLATFORMS: list[Platform] = [
    Platform.BINARY_SENSOR,
    Platform.BUTTON,
    Platform.CLIMATE,
    Platform.DATE,
    Platform.FAN,
    Platform.LIGHT,
    Platform.NUMBER,
    Platform.SELECT,
    Platform.SENSOR,
    Platform.SWITCH,
    Platform.WATER_HEATER,
]

# Seconds to wait for the spa to answer during configuration.
DISCOVERY_TIMEOUT = 15


def signal_refresh(entry_id: str) -> str:
    """Dispatcher signal: the objects offered by geckolib have changed."""
    return f"{DOMAIN}_refresh_{entry_id}"
