"""Numbers: Mr.Steam run time and Bain Ultra settings."""

from __future__ import annotations

from collections.abc import Iterable
from typing import TYPE_CHECKING, Any

from homeassistant.components.number import NumberEntity, NumberMode
from homeassistant.const import EntityCategory

from .entity import SpaEntity
from .platform import Source, setup_platform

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
    """Set up the numbers."""
    setup_platform(entry, async_add_entities, _sources)


def _sources(spa: SpaConnection) -> Iterable[Source]:
    facade = spa.ready_facade
    if facade is None:
        return
    numbers: list[tuple[Any, EntityCategory | None]] = []
    if facade.mrsteam.is_available:
        numbers.append((facade.mrsteam.user_runtime, None))
    bain = facade.bainultra
    if bain.is_available:
        numbers += [(bain.bath_runtime, None), (bain.bath_intensity, None)]
        numbers += [
            (obj, EntityCategory.CONFIG)
            for obj in (
                bain.drying_cycle_delay,
                bain.drying_cycle_hour,
                bain.drying_cycle_minute,
            )
        ]
    for obj, category in numbers:
        yield Source(
            obj.unique_id,
            obj,
            lambda o=obj, c=category: SpaNumber(
                spa, o.unique_id, name=o.name, entity_category=c
            ),
        )


class SpaNumber(SpaEntity, NumberEntity):
    """A geckolib number."""

    @property
    def native_value(self) -> float | None:
        """Current value."""
        return None if self.obj is None else self.obj.native_value

    @property
    def native_min_value(self) -> float:
        """Minimum."""
        return (
            super().native_min_value if self.obj is None else self.obj.native_min_value
        )

    @property
    def native_max_value(self) -> float:
        """Maximum."""
        return (
            super().native_max_value if self.obj is None else self.obj.native_max_value
        )

    @property
    def native_step(self) -> float | None:
        """Step."""
        return None if self.obj is None else self.obj.native_step

    @property
    def native_unit_of_measurement(self) -> str | None:
        """Unit."""
        return None if self.obj is None else self.obj.native_unit_of_measurement

    @property
    def mode(self) -> NumberMode:
        """Slider or box, as geckolib suggests."""
        try:
            return NumberMode(getattr(self.obj, "mode", NumberMode.AUTO))
        except ValueError:
            return NumberMode.AUTO

    async def async_set_native_value(self, value: float) -> None:
        """Set the value through geckolib."""
        await self.obj.async_set_native_value(value)
