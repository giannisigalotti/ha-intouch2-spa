"""Setup and unload without any spa answering."""

from __future__ import annotations

from homeassistant.config_entries import ConfigEntryState
from homeassistant.core import HomeAssistant
from homeassistant.helpers import entity_registry as er
import pytest
from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.intouch2_spa.const import DOMAIN

from .conftest import entity_ids

pytestmark = pytest.mark.usefixtures("no_network")


async def test_no_entities_while_the_spa_is_silent(
    hass: HomeAssistant, config_entry: MockConfigEntry
) -> None:
    config_entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(config_entry.entry_id)
    await hass.async_block_till_done()
    assert config_entry.state is ConfigEntryState.LOADED
    assert entity_ids(hass, config_entry.entry_id) == {}

    spa = config_entry.runtime_data
    assert await hass.config_entries.async_unload(config_entry.entry_id)
    await hass.async_block_till_done()
    assert config_entry.state is ConfigEntryState.NOT_LOADED
    spa.async_close.assert_awaited_once()


async def test_sensors_of_former_errors_are_removed(
    hass: HomeAssistant, config_entry: MockConfigEntry
) -> None:
    """The status flags once shown as errors leave the registry, errors stay."""
    config_entry.add_to_hass(hass)
    registry = er.async_get(hass)
    prefix = await _unique_id_prefix(hass, config_entry)
    for key in ("OverTemp", "TempNotValid", "ThermFuseErr"):
        registry.async_get_or_create(
            "binary_sensor",
            DOMAIN,
            f"{prefix}-reg-{key}",
            config_entry=config_entry,
        )
    assert await hass.config_entries.async_setup(config_entry.entry_id)
    await hass.async_block_till_done()
    assert set(entity_ids(hass, config_entry.entry_id)) == {
        ("binary_sensor", f"{prefix}-reg-ThermFuseErr")
    }
    assert await hass.config_entries.async_unload(config_entry.entry_id)


async def _unique_id_prefix(hass: HomeAssistant, entry: MockConfigEntry) -> str:
    """Return the unique id geckolib gives to this spa."""
    assert await hass.config_entries.async_setup(entry.entry_id)
    prefix = entry.runtime_data.unique_id
    assert await hass.config_entries.async_unload(entry.entry_id)
    return prefix
