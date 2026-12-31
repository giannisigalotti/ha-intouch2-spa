"""Declarative table of the entities: one row per spa register.

Each row names a geckolib register (accessor) by its key, never by its
position, so the same table works on every board geckolib supports: an
entity is created only when the connected board has that register.

All entities are read-only for now. Registers in ``NEVER_WRITE`` belong to the
installer settings (power supply, fuses, outputs, dealer lock) and must never
be offered as writable entities.
"""

from __future__ import annotations

from collections.abc import Callable, Iterable, Mapping
from dataclasses import dataclass
from typing import Any

from geckolib.driver import GeckoBoolStructAccessor
from homeassistant.components.binary_sensor import (
    BinarySensorDeviceClass,
    BinarySensorEntityDescription,
)
from homeassistant.components.sensor import SensorDeviceClass, SensorEntityDescription
from homeassistant.const import EntityCategory, UnitOfTime

# Installer registers: never writable, whatever the future rows say.
NEVER_WRITE: frozenset[str] = frozenset(
    {
        "RemoteConfigIndex",
        "RemoteNbOfPhases",
        "RemoteBreakerIndex",
        "DealerLockKey",
        "DealerLockSupport",
        "ConfigNumber",
        "UL_CE",
        "NbPhases",
        "MaxNumberOfPhases",
        "InputCurrent",
        "InputMenu",
        "Out1Fuse",
        "Out2Fuse",
        "Out3Fuse",
        "Direct1Fuse",
        "OutHtrFuse",
        "F1Current",
        "F2Current",
        "F3Current",
        "F1Line",
        "F2Line",
        "F3Line",
        "Out1",
        "Out2",
        "Out3",
        "Out4",
        "Out5",
        "OutHtr",
        "Direct",
        "Out1Cur",
        "Out2Cur",
        "Out3Cur",
        "OutHtRCur",
        "DirectCur",
        "MasterSlave",
        "SlaveConfig",
    }
)


@dataclass(frozen=True, kw_only=True)
class SpaSensorDescription(SensorEntityDescription):
    """A sensor read from one register; ``key`` is the register name."""

    # Turns the register value into the sensor value (default: as it is).
    value_fn: Callable[[Any], Any] | None = None


def minutes(value: Any) -> int | None:
    """Duration "HH:MM", as geckolib reads time registers, in minutes."""
    try:
        hours, mins = str(value).split(":")
        return int(hours) * 60 + int(mins)
    except ValueError:
        return None


@dataclass(frozen=True, kw_only=True)
class SpaBinarySensorDescription(BinarySensorEntityDescription):
    """A binary sensor read from one register; ``key`` is the register name."""

    # Register values meaning "on" (booleans are on when True).
    on_values: tuple[Any, ...] = (True,)


# The water temperature already comes from the geckolib heater, like in
# ``gecko``: the table holds only what the automation objects do not offer.
SENSORS: tuple[SpaSensorDescription, ...] = (
    # Filtration program, as set on the panel: read only. geckolib and gecko
    # never use these registers; whether and how to change them is still open.
    SpaSensorDescription(
        key="FiltFreq",
        translation_key="filtration_cycles",
        icon="mdi:sync",
    ),
    SpaSensorDescription(
        key="FiltStart",
        translation_key="filtration_start",
        icon="mdi:clock-start",
    ),
    SpaSensorDescription(
        key="FiltDur",
        translation_key="filtration_duration",
        device_class=SensorDeviceClass.DURATION,
        native_unit_of_measurement=UnitOfTime.MINUTES,
        value_fn=minutes,
    ),
    # Economy program (lower target temperature at set hours), as set on the
    # panel: read only. gecko offers only the on/off switch (EconActive).
    SpaSensorDescription(
        key="EconStart",
        translation_key="economy_start",
        icon="mdi:clock-start",
    ),
    SpaSensorDescription(
        key="EconDur",
        translation_key="economy_duration",
        device_class=SensorDeviceClass.DURATION,
        native_unit_of_measurement=UnitOfTime.MINUTES,
        value_fn=minutes,
    ),
    SpaSensorDescription(
        key="EconType",
        translation_key="economy_type",
        icon="mdi:leaf",
        entity_category=EntityCategory.DIAGNOSTIC,
    ),
    SpaSensorDescription(
        key="EconProgAvailable",
        translation_key="economy_program_available",
        icon="mdi:leaf",
        entity_category=EntityCategory.DIAGNOSTIC,
    ),
    # Automatic switch-off of pump and light, as set on the board: read only.
    SpaSensorDescription(
        key="PumpTimeOut",
        translation_key="pump_timeout",
        device_class=SensorDeviceClass.DURATION,
        native_unit_of_measurement=UnitOfTime.MINUTES,
        entity_category=EntityCategory.DIAGNOSTIC,
    ),
    SpaSensorDescription(
        key="LightTimeOut",
        translation_key="light_timeout",
        device_class=SensorDeviceClass.DURATION,
        native_unit_of_measurement=UnitOfTime.MINUTES,
        entity_category=EntityCategory.DIAGNOSTIC,
    ),
    # Minutes left before the automatic switch-off of what the user turned on
    # (confirmed on a real spa: the value counts down once a minute).
    SpaSensorDescription(
        key="UdPumpTime",
        translation_key="pump_time_left",
        device_class=SensorDeviceClass.DURATION,
        native_unit_of_measurement=UnitOfTime.MINUTES,
        entity_category=EntityCategory.DIAGNOSTIC,
    ),
    SpaSensorDescription(
        key="UdLightTime",
        translation_key="light_time_left",
        device_class=SensorDeviceClass.DURATION,
        native_unit_of_measurement=UnitOfTime.MINUTES,
        entity_category=EntityCategory.DIAGNOSTIC,
    ),
    SpaSensorDescription(
        key="UdQuietTime",
        translation_key="standby_time_left",
        device_class=SensorDeviceClass.DURATION,
        native_unit_of_measurement=UnitOfTime.MINUTES,
        entity_category=EntityCategory.DIAGNOSTIC,
        entity_registry_enabled_default=False,
    ),
)

BINARY_SENSORS: tuple[SpaBinarySensorDescription, ...] = (
    SpaBinarySensorDescription(
        key="FiltSuspendByUD",
        translation_key="filtration_suspended_by_use",
        icon="mdi:pause-circle-outline",
    ),
    SpaBinarySensorDescription(
        key="FiltSuspendedByOT",
        translation_key="filtration_suspended_by_ot",
        icon="mdi:pause-circle-outline",
    ),
    SpaBinarySensorDescription(
        key="UDProgEcon",
        translation_key="economy_program_enabled",
        icon="mdi:leaf",
    ),
    SpaBinarySensorDescription(
        key="ProgEconActive",
        translation_key="economy_program_running",
        icon="mdi:leaf",
        device_class=BinarySensorDeviceClass.RUNNING,
    ),
)

# Error registers. Which ones exist is decided by the board itself: geckolib
# lists them in ``error_keys`` (the same list behind its single "Error(s)"
# text), so every board gets one binary sensor per error, without guessing.
# Known errors get a translated name; any other keeps its register name.
# Only names that are plain translations of the register name are kept here:
# nothing is guessed (Gecko only documents the thermal fuse and stuck relays).
ERROR_NAMES: Mapping[str, str] = {
    "ThermFuseErr": "thermal_fuse_error",
    "ThermistanceErr": "probe_error",
    "RegOverHeat": "overheat_error",
    "HeaterStuck": "heater_relay_stuck",
    "RelayStuck": "relay_stuck",
    "P1HStuck": "pump_1_high_speed_relay_stuck",
    "P2HStuck": "pump_2_high_speed_relay_stuck",
    "AmbiantOHLevel2": "ambient_overheat_level_2",
    "FiltSuspendedByErr": "filtration_suspended_by_error",
}

# Status flags that geckolib lists, or listed up to 1.0.16, among the errors:
# they are also on when the spa has no error, so they get no sensor. The ones
# made by the versions before 0.1.5 are removed.
FORMER_ERRORS = ("OverTemp", "TempNotValid", "SlaveOverTemp", "SlaveTempNotValid")

# Errors of an optional second (slave) board: off by default, since most
# spas have none.
SLAVE_PREFIX = "Slave"


def error_descriptions(
    error_keys: Iterable[str], accessors: Mapping[str, Any]
) -> list[SpaBinarySensorDescription]:
    """Rows for the on/off error registers the board declares."""
    rows = []
    for key in error_keys:
        if key in FORMER_ERRORS:
            continue
        accessor = accessors.get(key)
        if not isinstance(accessor, GeckoBoolStructAccessor):
            continue  # numeric error codes are not on/off: left out for now
        translation_key = ERROR_NAMES.get(key)
        # A translated name, or else the register name.
        naming: dict[str, Any] = (
            {"name": key}
            if translation_key is None
            else {"translation_key": translation_key}
        )
        rows.append(
            SpaBinarySensorDescription(
                key=key,
                **naming,
                device_class=BinarySensorDeviceClass.PROBLEM,
                entity_category=EntityCategory.DIAGNOSTIC,
                entity_registry_enabled_default=not key.startswith(SLAVE_PREFIX),
            )
        )
    return rows


def available[D: SensorEntityDescription | BinarySensorEntityDescription](
    descriptions: Iterable[D], accessors: Mapping[str, Any]
) -> list[D]:
    """Rows whose register exists on the connected board."""
    return [d for d in descriptions if d.key in accessors]
