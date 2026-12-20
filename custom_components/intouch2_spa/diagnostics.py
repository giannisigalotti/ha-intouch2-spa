"""Diagnostics: what helps with a bug report, without addresses or ids."""

from __future__ import annotations

from typing import Any

from homeassistant.components.diagnostics import async_redact_data
from homeassistant.core import HomeAssistant

from . import SpaConfigEntry
from .const import CONF_CLIENT_ID, CONF_SPA_ADDRESS, CONF_SPA_IDENTIFIER

TO_REDACT = {CONF_CLIENT_ID, CONF_SPA_ADDRESS, CONF_SPA_IDENTIFIER}


async def async_get_config_entry_diagnostics(
    _hass: HomeAssistant, entry: SpaConfigEntry
) -> dict[str, Any]:
    """Return the board, its versions and the register values."""
    spa = entry.runtime_data
    result: dict[str, Any] = {
        "entry": {
            "data": async_redact_data(dict(entry.data), TO_REDACT),
            "options": dict(entry.options),
        },
        "ready": spa.ready,
    }
    facade = spa.ready_facade
    if facade is not None:
        board = facade.spa
        result["board"] = {
            "pack": board.pack,
            "version": board.version,
            "revision": board.revision,
            "config_version": board.config_version,
            "log_version": board.log_version,
            "intouch_version_en": board.intouch_version_en,
            "intouch_version_co": board.intouch_version_co,
        }
        result["registers"] = {
            name: str(accessor.value)
            for name, accessor in sorted(spa.accessors.items())
        }
    return result
