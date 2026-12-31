"""The integration against geckolib's simulated inYJ spa (real protocol)."""

from __future__ import annotations

from geckolib.utils.simulator import GeckoSimulator
from homeassistant.const import STATE_OFF, STATE_ON, STATE_UNAVAILABLE, STATE_UNKNOWN
from homeassistant.core import Event, HomeAssistant, callback
from homeassistant.exceptions import ServiceValidationError
import pytest
from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.intouch2_spa.const import CONF_MAX_TARGET, CONF_MIN_TARGET
from custom_components.intouch2_spa.diagnostics import (
    async_get_config_entry_diagnostics,
)
from custom_components.intouch2_spa.spa import async_find_spas

from .conftest import entity_ids, make_entry, wait_until
from .simulator import SIM_ADDRESS, SIM_ID, SIM_NAME

pytestmark = pytest.mark.usefixtures("simulator")


def _by_name(hass: HomeAssistant, entry: MockConfigEntry) -> dict[str, str]:
    """Map "domain/Name" (without the spa name) to entity_id."""
    names = {}
    for entity_id in entity_ids(hass, entry.entry_id).values():
        state = hass.states.get(entity_id)
        if state is not None:
            name = state.attributes.get("friendly_name", "").removeprefix("Sim spa ")
            names[f"{state.domain}/{name}"] = entity_id
    return names


async def _setup(hass: HomeAssistant, entry: MockConfigEntry) -> dict[str, str]:
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await wait_until(lambda: entry.runtime_data.ready)
    await hass.async_block_till_done()
    return _by_name(hass, entry)


async def _unload(hass: HomeAssistant, entry: MockConfigEntry) -> None:
    assert await hass.config_entries.async_unload(entry.entry_id)
    await hass.async_block_till_done()


async def test_entities_of_an_inyj(
    hass: HomeAssistant, sim_entry: MockConfigEntry
) -> None:
    names = await _setup(hass, sim_entry)
    try:
        expected = {
            "fan/Pump 1",
            "light/Light",
            "climate/Heater",
            "water_heater/Heater",
            "switch/Economy Mode",
            "switch/Standby",
            "select/Lock Mode",
            "select/WaterCare",
            "select/Keypad Backlight",
            "button/Key Light",
            "button/Key Pump 1",
            "button/Reconnect",
            "button/Resync",
            "button/Snapshot",
            "sensor/Status",
            "sensor/Current Temperature",
            "sensor/Error(s)",
            "sensor/Rinse filter due",
            "binary_sensor/Circulating Pump",
            "binary_sensor/Spa In Use",
            "date/Rinse filter due",
            # New in this integration: one sensor per error of the board.
            "binary_sensor/Thermal fuse error",
            "binary_sensor/Temperature probe error",
            "binary_sensor/Overheat error",
            "binary_sensor/RhRegProbeErr",
            "binary_sensor/Heater relay stuck",
            "binary_sensor/Relay stuck",
            "binary_sensor/Pump 1 high speed relay stuck",
            "binary_sensor/Pump 2 high speed relay stuck",
            "binary_sensor/Ambient overheat level 2",
            "binary_sensor/Filtration suspended by an error",
            "binary_sensor/KinPumpOff",
        }
        assert expected - set(names) == set(), sorted(names)

        climate = hass.states.get(names["climate/Heater"])
        assert climate.state == "auto"
        assert climate.attributes["preset_mode"] in climate.attributes["preset_modes"]
        assert (
            hass.states.get(names["binary_sensor/Thermal fuse error"]).state
            == STATE_OFF
        )
        # Filtration program of the snapshot, read only.
        assert hass.states.get(names["sensor/Filtration cycles per day"]).state == "2"
        assert hass.states.get(names["sensor/Filtration start"]).state == "02:00"
        duration = hass.states.get(names["sensor/Filtration duration"])
        assert (duration.state, duration.attributes["unit_of_measurement"]) == (
            "120",
            "min",
        )
        assert (
            hass.states.get(names["binary_sensor/Filtration suspended by use"]).state
            == STATE_OFF
        )
        # Economy program of the snapshot, read only.
        economy = {
            name: hass.states.get(entity_id).state
            for name, entity_id in names.items()
            if "Economy program" in name
        }
        assert economy == {
            "binary_sensor/Economy program enabled": STATE_OFF,
            "binary_sensor/Economy program running": STATE_OFF,
            "sensor/Economy program start": "16:00",
            "sensor/Economy program duration": "180",
            "sensor/Economy program type": "Standard",
            "sensor/Economy program available": "STANDARD",
        }
        # Automatic switch-off times and minutes left: read only.
        assert hass.states.get(
            names["sensor/Pump automatic switch-off"]
        ).state.isdigit()
        assert hass.states.get(
            names["sensor/Light automatic switch-off"]
        ).state.isdigit()
        assert hass.states.get(names["sensor/Pump time left"]).state.isdigit()
        assert "sensor/Standby time left" not in names  # off by default
        # Second board errors exist but are disabled: no state.
        assert not any("Slave" in name for name in names)
    finally:
        await _unload(hass, sim_entry)


async def test_light_command_reaches_the_spa(
    hass: HomeAssistant, sim_entry: MockConfigEntry, simulator: GeckoSimulator
) -> None:
    names = await _setup(hass, sim_entry)
    light = names["light/Light"]
    try:
        assert hass.states.get(light).state == STATE_OFF
        await hass.services.async_call(
            "light", "turn_on", {"entity_id": light}, blocking=True
        )
        await wait_until(lambda: hass.states.get(light).state == STATE_ON)
        assert simulator.structure.accessors["UdLi"].value == "HI"

        await hass.services.async_call(
            "light", "turn_off", {"entity_id": light}, blocking=True
        )
        await wait_until(lambda: hass.states.get(light).state == STATE_OFF)
    finally:
        await _unload(hass, sim_entry)


async def test_a_fault_of_the_spa_turns_its_sensor_on(
    hass: HomeAssistant, sim_entry: MockConfigEntry, simulator: GeckoSimulator
) -> None:
    """The simulated board raises the thermal fuse error, then clears it."""
    names = await _setup(hass, sim_entry)
    fuse = names["binary_sensor/Thermal fuse error"]
    errors = names["sensor/Error(s)"]
    register = simulator.structure.accessors["ThermFuseErr"]

    async def _set_on_the_simulator(value: bool) -> None:
        simulator.dispatch(register.async_set_value, value)
        await hass.async_add_executor_job(simulator.queue.join)

    try:
        assert hass.states.get(fuse).state == STATE_OFF
        await _set_on_the_simulator(True)
        await wait_until(lambda: hass.states.get(fuse).state == STATE_ON)
        # The single text of geckolib names the same error.
        assert "ThermFuseErr" in hass.states.get(errors).state

        await _set_on_the_simulator(False)
        await wait_until(lambda: hass.states.get(fuse).state == STATE_OFF)
    finally:
        await _unload(hass, sim_entry)


async def test_target_range_from_the_options(
    hass: HomeAssistant, simulator: GeckoSimulator
) -> None:
    """A narrower range in the options: shown, enforced, nothing else changes."""
    sim_entry = make_entry(
        SIM_ADDRESS, SIM_ID, SIM_NAME, {CONF_MIN_TARGET: 20, CONF_MAX_TARGET: 37}
    )
    names = await _setup(hass, sim_entry)
    climate = names["climate/Heater"]
    heater = names["water_heater/Heater"]
    setpoint = simulator.structure.accessors["SetpointG"]
    try:
        for entity_id in (climate, heater):
            state = hass.states.get(entity_id)
            assert (state.attributes["min_temp"], state.attributes["max_temp"]) == (
                20,
                37,
            )
        before = setpoint.value
        with pytest.raises(ServiceValidationError):
            await hass.services.async_call(
                "water_heater",
                "set_temperature",
                {"entity_id": heater, "temperature": 38},
                blocking=True,
            )
        with pytest.raises(ServiceValidationError):
            await hass.services.async_call(
                "climate",
                "set_temperature",
                {"entity_id": climate, "temperature": 38},
                blocking=True,
            )
        assert setpoint.value == before

        await hass.services.async_call(
            "climate",
            "set_temperature",
            {"entity_id": climate, "temperature": 36},
            blocking=True,
        )
        await wait_until(lambda: setpoint.value == 36)
    finally:
        await _unload(hass, sim_entry)


async def test_entities_survive_a_reconnection(
    hass: HomeAssistant, sim_entry: MockConfigEntry
) -> None:
    names = await _setup(hass, sim_entry)
    light = names["light/Light"]
    before = entity_ids(hass, sim_entry.entry_id)
    try:
        seen_unavailable = []

        @callback
        def _on_state(event: Event) -> None:
            new = event.data["new_state"]
            if new is not None and new.state == STATE_UNAVAILABLE:
                seen_unavailable.append(event.data["entity_id"])

        hass.bus.async_listen("state_changed", _on_state)
        await hass.services.async_call(
            "button", "press", {"entity_id": names["button/Reconnect"]}, blocking=True
        )
        await wait_until(lambda: light in seen_unavailable)
        await wait_until(lambda: hass.states.get(light).state == STATE_OFF)

        # Same entities, bound to the new geckolib objects: commands work.
        assert entity_ids(hass, sim_entry.entry_id) == before
        await hass.services.async_call(
            "light", "turn_on", {"entity_id": light}, blocking=True
        )
        await wait_until(lambda: hass.states.get(light).state == STATE_ON)
    finally:
        await _unload(hass, sim_entry)


async def test_discovery_finds_the_simulated_spa() -> None:
    """The real discovery used by the config flow (not mocked) finds the spa."""
    assert await async_find_spas(SIM_ADDRESS) == [(SIM_ID, SIM_NAME)]


async def test_diagnostics_hide_address_and_ids(
    hass: HomeAssistant, sim_entry: MockConfigEntry
) -> None:
    """Board versions and registers, without IP address, spa id or client id."""
    await _setup(hass, sim_entry)
    try:
        result = await async_get_config_entry_diagnostics(hass, sim_entry)
        text = str(result)
        assert SIM_ADDRESS not in text
        assert SIM_ID not in text
        assert sim_entry.data["client_id"] not in text
        assert result["board"]["pack"]
        assert result["registers"]["FiltStart"] == "02:00"
    finally:
        await _unload(hass, sim_entry)


async def test_a_reading_not_valid_hides_only_the_temperature(
    hass: HomeAssistant, sim_entry: MockConfigEntry, simulator: GeckoSimulator
) -> None:
    """The thermostat stays, its temperature is unknown and there is no error."""
    names = await _setup(hass, sim_entry)
    climate = names["climate/Heater"]
    current = names["sensor/Current Temperature"]
    register = simulator.structure.accessors["TempNotValid"]

    def _temperature() -> float | None:
        return hass.states.get(climate).attributes["current_temperature"]

    async def _set_on_the_simulator(value: bool) -> None:
        simulator.dispatch(register.async_set_value, value)
        await hass.async_add_executor_job(simulator.queue.join)

    try:
        reading = hass.states.get(current).state
        assert _temperature() is not None
        errors = hass.states.get(names["sensor/Error(s)"]).state

        await _set_on_the_simulator(True)
        await wait_until(lambda: hass.states.get(current).state == STATE_UNKNOWN)
        await wait_until(lambda: _temperature() is None)
        assert hass.states.get(climate).state == "auto"
        assert hass.states.get(names["sensor/Error(s)"]).state == errors

        await _set_on_the_simulator(False)
        await wait_until(lambda: hass.states.get(current).state == reading)
    finally:
        await _unload(hass, sim_entry)
