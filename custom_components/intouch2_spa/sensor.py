"""Sensors: connection, heater, geckolib sensors, reminders, errors, registers."""

from __future__ import annotations

from collections.abc import Iterable
from datetime import date, datetime, timedelta
from typing import TYPE_CHECKING, Any

from geckolib import GeckoReminderType
from homeassistant.components.sensor import SensorDeviceClass, SensorEntity
from homeassistant.const import EntityCategory, UnitOfTemperature
from homeassistant.util import dt as dt_util

from .entity import SpaEntity
from .platform import Source, register_sources, register_unique_id, setup_platform
from .registers import SENSORS, SpaSensorDescription

if TYPE_CHECKING:
    from homeassistant.core import HomeAssistant
    from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

    from . import SpaConfigEntry
    from .spa import SpaConnection

REMINDER_NAMES = {
    GeckoReminderType.RINSE_FILTER: "Rinse filter",
    GeckoReminderType.CLEAN_FILTER: "Clean filter",
    GeckoReminderType.CHANGE_WATER: "Change water",
    GeckoReminderType.CHECK_SPA: "Check Spa",
    GeckoReminderType.CHANGE_OZONATOR: "Change Ozonator",
    GeckoReminderType.CHANGE_VISION_CARTRIDGE: "Change Vision cartridge",
}


async def async_setup_entry(
    hass: HomeAssistant,
    entry: SpaConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Set up the sensors."""
    setup_platform(
        entry,
        async_add_entities,
        _connection_sources,
        _facade_sources,
        register_sources(SENSORS, RegisterSensor),
    )


def _sensor(spa: SpaConnection, obj: Any, **kwargs: Any) -> Source:
    return Source(
        obj.unique_id,
        obj,
        lambda: AutomationSensor(spa, obj.unique_id, name=obj.name, **kwargs),
    )


def _connection_sources(spa: SpaConnection) -> Iterable[Source]:
    """Status, radio and link sensors: they exist before the spa answers."""
    diagnostic = {"entity_category": EntityCategory.DIAGNOSTIC}
    candidates = [spa.status_sensor, spa.last_data_sensor, spa.radio_sensor]
    candidates.append(spa.channel_sensor)
    if spa.show_ping:
        candidates.append(spa.ping_sensor)
    for obj in candidates:
        if obj is not None:
            yield _sensor(spa, obj, **diagnostic)


def _facade_sources(spa: SpaConnection) -> Iterable[Source]:
    facade = spa.ready_facade
    if facade is None:
        return
    heater = facade.water_heater
    if heater.is_available:
        current = heater.current_temperature_sensor
        yield Source(
            current.unique_id,
            current,
            lambda: CurrentTemperatureSensor(spa, current.unique_id, name=current.name),
        )
        yield _sensor(spa, heater.target_temperature_sensor)
        yield _sensor(spa, heater.real_target_temperature_sensor)
    for obj in facade.sensors:
        yield _sensor(spa, obj)
    reminders = facade.reminders_manager
    if reminders.is_available:
        for reminder in reminders.reminders:
            kind = reminder.reminder_type
            unique_id = f"{spa.unique_id}-{GeckoReminderType.to_string(kind)}"
            yield Source(
                unique_id,
                reminders,
                lambda k=kind, u=unique_id: ReminderSensor(spa, u, k),
            )
    error = facade.error_sensor
    yield Source(
        f"{spa.unique_id}-ERR",
        error,
        lambda: AutomationSensor(
            spa,
            f"{spa.unique_id}-ERR",
            name="Error(s)",
            entity_category=EntityCategory.DIAGNOSTIC,
            icon="mdi:alert",
        ),
    )
    if facade.mrsteam.is_available:
        yield _sensor(spa, facade.mrsteam.remaining_runtime)


class AutomationSensor(SpaEntity, SensorEntity):
    """A geckolib sensor."""

    @property
    def native_value(self) -> Any:
        """Sensor state from geckolib."""
        return None if self.obj is None else self.obj.state

    @property
    def native_unit_of_measurement(self) -> str | None:
        """Unit from geckolib."""
        return getattr(self.obj, "unit_of_measurement", None)

    @property
    def device_class(self) -> SensorDeviceClass | None:
        """Device class from geckolib, when Home Assistant knows it."""
        try:
            return SensorDeviceClass(getattr(self.obj, "device_class", None))
        except ValueError:
            return None


class CurrentTemperatureSensor(AutomationSensor):
    """Water temperature: unavailable with the heater, unknown if not valid."""

    @property
    def native_value(self) -> Any:
        """Temperature, or None while the board says its reading is not valid."""
        facade = self._spa.ready_facade
        if facade is None or not facade.water_heater.is_temperature_valid:
            return None
        return super().native_value

    @property
    def available(self) -> bool:
        """Follow the heater availability, like ``gecko``."""
        facade = self._spa.ready_facade
        return (
            super().available
            and facade is not None
            and facade.water_heater.is_available
        )

    def observables(self, obj: Any) -> list[Any]:
        """Also follow the heater."""
        facade = self._spa.ready_facade
        extra = [] if facade is None else [facade.water_heater]
        return [*super().observables(obj), *extra]


class ReminderSensor(SpaEntity, SensorEntity):
    """Due date of a maintenance reminder."""

    _attr_device_class = SensorDeviceClass.TIMESTAMP

    def __init__(
        self, spa: SpaConnection, unique_id: str, kind: GeckoReminderType
    ) -> None:
        """Initialize the reminder sensor."""
        super().__init__(
            spa,
            unique_id,
            name=f"{REMINDER_NAMES.get(kind, 'Unknown')} due",
            icon="mdi:reminder",
        )
        self._kind = kind

    @property
    def native_value(self) -> datetime | None:
        """Midnight of the due day, in the time zone of Home Assistant."""
        due = reminder_due(self.obj, self._kind)
        return None if due is None else dt_util.start_of_local_day(due)


def reminder_due(reminders: Any, kind: GeckoReminderType) -> date | None:
    """Due day of a reminder, or None when unknown.

    The spa counts the days left: they start from today where Home Assistant
    is, not from the UTC date.
    """
    if reminders is None:
        return None
    reminder = reminders.get_reminder(kind)
    if reminder is None:
        return None
    return dt_util.now().date() + timedelta(days=reminder.days)


class RegisterSensor(SpaEntity, SensorEntity):
    """A sensor reading one register from the declarative table."""

    entity_description: SpaSensorDescription

    def __init__(self, spa: SpaConnection, description: SpaSensorDescription) -> None:
        """Initialize the sensor for the register named by the description."""
        super().__init__(spa, register_unique_id(spa, description.key))
        self.entity_description = description

    @property
    def native_value(self) -> Any:
        """Register value (converted by geckolib, then by the row)."""
        if self.obj is None:
            return None
        convert = self.entity_description.value_fn
        return self.obj.value if convert is None else convert(self.obj.value)

    @property
    def native_unit_of_measurement(self) -> str | None:
        """Temperatures follow the unit set on the spa."""
        if self.entity_description.device_class != SensorDeviceClass.TEMPERATURE:
            return self.entity_description.native_unit_of_measurement
        units = self._spa.accessors.get("TempUnits")
        if units is not None and units.value == "F":
            return UnitOfTemperature.FAHRENHEIT
        return UnitOfTemperature.CELSIUS
