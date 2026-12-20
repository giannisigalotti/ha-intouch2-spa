"""Taking over the ``gecko`` entities, with both integrations on the simulator.

Runs only where the upstream clone ``gecko-home-assistant`` is present (see
``test_parity``).
"""

from __future__ import annotations

from homeassistant.config_entries import ConfigEntryDisabler, ConfigEntryState
from homeassistant.core import HomeAssistant
from homeassistant.data_entry_flow import FlowResultType
from homeassistant.helpers import (
    area_registry as ar,
    device_registry as dr,
    entity_registry as er,
)
import pytest
from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.intouch2_spa.const import DOMAIN

from .conftest import entity_ids, wait_until
from .simulator import SIM_ID
from .test_parity import GECKO, _gecko_entry, gecko_on_path  # noqa: F401

KEY = SIM_ID.replace(":", "")

pytestmark = [
    pytest.mark.usefixtures("simulator", "gecko_on_path"),
    pytest.mark.skipif(
        not (GECKO / "custom_components" / "gecko").is_dir(),
        reason="gecko-home-assistant clone not present",
    ),
]


async def _gecko_ready(hass: HomeAssistant, old: MockConfigEntry) -> None:
    assert await hass.config_entries.async_setup(old.entry_id)
    await wait_until(
        lambda: any(p == "climate" for p, _ in entity_ids(hass, old.entry_id))
    )
    await hass.async_block_till_done()


async def test_takeover_keeps_ids_names_and_history_keys(
    hass: HomeAssistant, sim_entry: MockConfigEntry
) -> None:
    ent_reg = er.async_get(hass)
    dev_reg = dr.async_get(hass)
    old = _gecko_entry()
    old.add_to_hass(hass)
    await _gecko_ready(hass, old)

    # What a user did with gecko: renamed device, area, one renamed entity
    # with its own icon.
    old_device = dev_reg.async_get_device_by_identifier(("gecko", KEY), old.entry_id)
    area = ar.async_get(hass).async_create("Wellness")
    dev_reg.async_update_device(
        old_device.id, name_by_user="Idromassaggio", area_id=area.id
    )
    pump = next(
        e
        for e in er.async_entries_for_config_entry(ent_reg, old.entry_id)
        if e.domain == "fan"
    )
    ent_reg.async_update_entity(
        pump.entity_id, new_entity_id="fan.idromassaggio_pump_1", icon="mdi:pump"
    )
    await hass.async_block_till_done()
    old_ids = entity_ids(hass, old.entry_id)

    # This integration ran next to it for a while: twins with "_2".
    sim_entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(sim_entry.entry_id)
    await wait_until(lambda: sim_entry.runtime_data.ready)
    await hass.async_block_till_done()
    assert any(
        eid.endswith("_2") for eid in entity_ids(hass, sim_entry.entry_id).values()
    )

    # The options offer the takeover; it refuses while gecko runs.
    result = await hass.config_entries.options.async_init(sim_entry.entry_id)
    assert result["type"] is FlowResultType.MENU
    result = await hass.config_entries.options.async_configure(
        result["flow_id"], {"next_step_id": "migrate_gecko"}
    )
    assert result["type"] is FlowResultType.FORM
    assert result["description_placeholders"]["count"] == str(len(old_ids))
    flow_id = result["flow_id"]
    result = await hass.config_entries.options.async_configure(flow_id, {})
    assert result["errors"] == {"base": "gecko_loaded"}

    # gecko disabled by the user: the takeover goes through.
    await hass.config_entries.async_set_disabled_by(
        old.entry_id, ConfigEntryDisabler.USER
    )
    await hass.async_block_till_done()
    result = await hass.config_entries.options.async_configure(flow_id, {})
    assert result["type"] is FlowResultType.ABORT
    assert result["reason"] == "migrated"
    assert result["description_placeholders"]["moved"] == str(len(old_ids))
    await hass.async_block_till_done()
    assert sim_entry.state is ConfigEntryState.LOADED
    await wait_until(lambda: sim_entry.runtime_data.ready)
    await hass.async_block_till_done()

    try:
        new_ids = entity_ids(hass, sim_entry.entry_id)
        # Every gecko entity is here now, with the same entity id, enabled.
        assert {k: new_ids[k] for k in old_ids} == old_ids
        assert entity_ids(hass, old.entry_id) == {}
        for entity_id in old_ids.values():
            entry = ent_reg.async_get(entity_id)
            assert entry.platform == DOMAIN
            assert entry.disabled_by is None
        assert ent_reg.async_get("fan.idromassaggio_pump_1").icon == "mdi:pump"
        # No twin left; the other entities follow the device name.
        twins = [e for e in new_ids.values() if e.endswith("_2")]
        assert twins in ([], ["binary_sensor.idromassaggio_ambient_overheat_level_2"])
        extra = [eid for k, eid in new_ids.items() if k not in old_ids]
        assert extra
        assert all(eid.split(".")[1].startswith("idromassaggio_") for eid in extra)
        device = dev_reg.async_get_device_by_identifier(
            (DOMAIN, KEY), sim_entry.entry_id
        )
        assert device.name_by_user == "Idromassaggio"
        assert device.area_id == area.id

        # The moved entities are live: state, and a command.
        await wait_until(
            lambda: hass.states.get("fan.idromassaggio_pump_1").state == "off"
        )
        light = next(eid for k, eid in old_ids.items() if k[0] == "light")
        await hass.services.async_call(
            "light", "turn_on", {"entity_id": light}, blocking=True
        )
        await wait_until(lambda: hass.states.get(light).state == "on")
    finally:
        assert await hass.config_entries.async_unload(sim_entry.entry_id)
        await hass.async_block_till_done()


async def test_menu_only_when_gecko_has_the_spa(
    hass: HomeAssistant, config_entry: MockConfigEntry
) -> None:
    """Without gecko for this spa the options are the settings form."""
    config_entry.add_to_hass(hass)
    result = await hass.config_entries.options.async_init(config_entry.entry_id)
    assert result["type"] is FlowResultType.FORM
    assert result["step_id"] == "settings"
