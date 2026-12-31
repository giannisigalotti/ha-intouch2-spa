"""Binary sensors: geckolib sensors, spa in use, registers of the table."""

from __future__ import annotations

from collections.abc import Iterable
from typing import TYPE_CHECKING, Any

from homeassistant.components.binary_sensor import (
    BinarySensorDeviceClass,
    BinarySensorEntity,
)
from homeassistant.helpers import entity_registry as er

from .const import DOMAIN
from .entity import SpaEntity
from .platform import Source, register_sources, register_unique_id, setup_platform
from .registers import (
    BINARY_SENSORS,
    FORMER_ERRORS,
    SpaBinarySensorDescription,
    error_descriptions,
)

if TYPE_CHECKING:
    from homeassistant.core import HomeAssistant
    from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

    from . import SpaConfigEntry
    from .spa import SpaConnection


async def async_setup_entry(
    hass: HomeAssistant,
    entry: SpaConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Set up the binary sensors."""
    _remove_former_errors(hass, entry.runtime_data)
    setup_platform(
        entry,
        async_add_entities,
        _facade_sources,
        register_sources(BINARY_SENSORS, RegisterBinarySensor),
        _error_sources,
    )


def _remove_former_errors(hass: HomeAssistant, spa: SpaConnection) -> None:
    """Remove the sensors of the status flags once shown as errors."""
    registry = er.async_get(hass)
    for key in FORMER_ERRORS:
        entity_id = registry.async_get_entity_id(
            "binary_sensor", DOMAIN, register_unique_id(spa, key)
        )
        if entity_id is not None:
            registry.async_remove(entity_id)


def _error_sources(spa: SpaConnection) -> Iterable[Source]:
    facade = spa.ready_facade
    if facade is None:
        return
    rows = error_descriptions(facade.spa.struct.error_keys, spa.accessors)
    yield from register_sources(rows, RegisterBinarySensor)(spa)


def _facade_sources(spa: SpaConnection) -> Iterable[Source]:
    facade = spa.ready_facade
    if facade is None:
        return
    for obj in [*facade.binary_sensors, facade.spa_in_use_sensor]:
        yield Source(
            obj.unique_id,
            obj,
            lambda o=obj: AutomationBinarySensor(spa, o.unique_id, name=o.name),
        )


class AutomationBinarySensor(SpaEntity, BinarySensorEntity):
    """A geckolib binary sensor."""

    @property
    def is_on(self) -> bool | None:
        """State from geckolib."""
        return None if self.obj is None else self.obj.is_on

    @property
    def device_class(self) -> BinarySensorDeviceClass | None:
        """Device class from geckolib, when Home Assistant knows it."""
        try:
            return BinarySensorDeviceClass(getattr(self.obj, "device_class", None))
        except ValueError:
            return None


class RegisterBinarySensor(SpaEntity, BinarySensorEntity):
    """A binary sensor reading one register from the declarative table."""

    entity_description: SpaBinarySensorDescription

    def __init__(
        self, spa: SpaConnection, description: SpaBinarySensorDescription
    ) -> None:
        """Initialize the sensor for the register named by the description."""
        super().__init__(spa, register_unique_id(spa, description.key))
        self.entity_description = description

    @property
    def is_on(self) -> bool | None:
        """On when the register holds one of the "on" values."""
        if self.obj is None:
            return None
        value: Any = self.obj.value
        return value in self.entity_description.on_values
