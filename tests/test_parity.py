"""Parity with the original ``gecko`` integration, both on one simulated spa.

Runs only where the upstream clone ``gecko-home-assistant`` sits next to this
repository (local development): it is not part of this project.
"""

from __future__ import annotations

from pathlib import Path
import sys

from homeassistant.core import HomeAssistant
import pytest
from pytest_homeassistant_custom_component.common import MockConfigEntry

from .conftest import entity_ids, wait_until
from .simulator import SIM_ADDRESS, SIM_ID, SIM_NAME

GECKO = Path(__file__).parents[1] / "gecko-home-assistant"

pytestmark = [
    pytest.mark.usefixtures("simulator"),
    pytest.mark.skipif(
        not (GECKO / "custom_components" / "gecko").is_dir(),
        reason="gecko-home-assistant clone not present",
    ),
]

# Values that change on their own between two reads.
VOLATILE = ("LASTDATA", "PING", "RADIO")


@pytest.fixture
def gecko_on_path() -> None:
    """Make ``custom_components.gecko`` importable next to this integration."""
    sys.path.insert(0, str(GECKO))
    yield
    sys.path.remove(str(GECKO))
    for name in [m for m in sys.modules if m.startswith("custom_components.gecko")]:
        del sys.modules[name]


def _gecko_entry() -> MockConfigEntry:
    return MockConfigEntry(
        domain="gecko",
        version=2,
        title=SIM_NAME,
        data={
            "spaname": SIM_NAME,
            "spaidentifier": SIM_ID,
            "spaipaddress": SIM_ADDRESS,
            "clientid": "00000000-0000-0000-0000-000000000002",
        },
    )


def _states(hass: HomeAssistant, ids: dict[tuple[str, str], str]) -> dict:
    """(platform, unique_id) -> (state, relevant attributes)."""
    result = {}
    for key, entity_id in ids.items():
        state = hass.states.get(entity_id)
        attrs = {
            k: v
            for k, v in state.attributes.items()
            if k
            in (
                "unit_of_measurement",
                "options",
                "preset_modes",
                "preset_mode",
                "min_temp",
                "max_temp",
                "temperature",
                "current_temperature",
                "hvac_action",
            )
        }
        result[key] = (state.state, attrs)
    return result


@pytest.mark.usefixtures("gecko_on_path")
async def test_same_entities_and_states_as_gecko(
    hass: HomeAssistant, sim_entry: MockConfigEntry
) -> None:
    # gecko counted the reminders from the UTC date up to 0.1.34: same day here.
    await hass.config.async_set_time_zone("UTC")
    old = _gecko_entry()
    old.add_to_hass(hass)
    sim_entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(old.entry_id)
    assert await hass.config_entries.async_setup(sim_entry.entry_id)
    try:
        await wait_until(lambda: sim_entry.runtime_data.ready)
        # gecko reloads its platforms when the facade is ready.
        await wait_until(
            lambda: any(p == "climate" for p, _ in entity_ids(hass, old.entry_id))
        )
        await hass.async_block_till_done()

        old_ids = entity_ids(hass, old.entry_id)
        new_ids = entity_ids(hass, sim_entry.entry_id)

        # Every entity of gecko exists here, same platform and unique id.
        assert sorted(set(old_ids) - set(new_ids)) == []

        # Same state and attributes for each of them.
        old_states = _states(hass, old_ids)
        new_states = _states(hass, {k: new_ids[k] for k in old_ids})
        # Known fix: gecko puts a datetime in its date entities
        # ("2027-02-04T00:00:00+00:00"); here they hold the date itself.
        for key, (state, attrs) in old_states.items():
            if key[0] == "date":
                old_states[key] = (state[:10], attrs)
        differences = {
            key: (old_states[key], new_states[key])
            for key in old_ids
            if old_states[key] != new_states[key]
            and not any(v in key[1] for v in VOLATILE)
        }
        assert differences == {}

        # What this integration adds: only the rows of the register table.
        extra = sorted(uid for _, uid in set(new_ids) - set(old_ids))
        assert all("-reg-" in uid for uid in extra), extra

        # Both clients see a command given by the other one.
        light_key = next(k for k in old_ids if k[0] == "light" and "-LI" in k[1])
        await hass.services.async_call(
            "light", "turn_on", {"entity_id": new_ids[light_key]}, blocking=True
        )
        await wait_until(lambda: hass.states.get(old_ids[light_key]).state == "on")
        await hass.services.async_call(
            "light", "turn_off", {"entity_id": old_ids[light_key]}, blocking=True
        )
        await wait_until(lambda: hass.states.get(new_ids[light_key]).state == "off")
    finally:
        assert await hass.config_entries.async_unload(sim_entry.entry_id)
        assert await hass.config_entries.async_unload(old.entry_id)
        await hass.async_block_till_done()
