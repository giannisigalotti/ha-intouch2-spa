"""The in.touch2 Spa integration: local control of Gecko spas."""

from __future__ import annotations

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers import config_validation as cv
from homeassistant.helpers.typing import ConfigType

from .const import (
    CONF_CLIENT_ID,
    CONF_MAX_TARGET,
    CONF_MIN_TARGET,
    CONF_SHOW_PING,
    CONF_SPA_ADDRESS,
    CONF_SPA_IDENTIFIER,
    CONF_SPA_NAME,
    DOMAIN,
    PLATFORMS,
)
from .frontend import async_register_card
from .spa import SpaConnection

type SpaConfigEntry = ConfigEntry[SpaConnection]

CONFIG_SCHEMA = cv.config_entry_only_config_schema(DOMAIN)


async def async_setup(hass: HomeAssistant, _config: ConfigType) -> bool:
    """Serve the dashboard card."""
    await async_register_card(hass)
    return True


async def async_setup_entry(hass: HomeAssistant, entry: SpaConfigEntry) -> bool:
    """Connect to the spa and set up the platforms.

    The connection runs in the background: entities appear when the spa
    answers and are unavailable while it does not.
    """
    spa = SpaConnection(
        hass,
        entry.entry_id,
        entry.data[CONF_CLIENT_ID],
        spa_address=entry.data[CONF_SPA_ADDRESS],
        spa_identifier=entry.data[CONF_SPA_IDENTIFIER],
        spa_name=entry.data[CONF_SPA_NAME],
        show_ping=entry.options.get(CONF_SHOW_PING, False),
        target_range_c=(
            entry.options.get(CONF_MIN_TARGET),
            entry.options.get(CONF_MAX_TARGET),
        ),
    )
    await spa.__aenter__()
    entry.runtime_data = spa
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    entry.async_on_unload(entry.add_update_listener(_async_options_updated))
    return True


async def async_unload_entry(hass: HomeAssistant, entry: SpaConfigEntry) -> bool:
    """Unload the platforms and close the connection."""
    unloaded = await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
    if unloaded:
        await entry.runtime_data.async_close()
    return unloaded


async def _async_options_updated(hass: HomeAssistant, entry: SpaConfigEntry) -> None:
    await hass.config_entries.async_reload(entry.entry_id)
