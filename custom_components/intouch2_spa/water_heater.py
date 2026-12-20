"""Water heater: the spa heater and, when present, the Mr.Steam unit."""

from __future__ import annotations

from collections.abc import Iterable
from typing import TYPE_CHECKING, Any

from homeassistant.components.water_heater import (
    WaterHeaterEntity,
    WaterHeaterEntityFeature,
)
from homeassistant.const import UnitOfTemperature

from .entity import SpaEntity
from .limits import check_target, target_range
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
    """Set up the water heaters."""
    setup_platform(entry, async_add_entities, _sources)


def _sources(spa: SpaConnection) -> Iterable[Source]:
    facade = spa.ready_facade
    if facade is None:
        return
    heaters = []
    if facade.water_heater.is_available:
        # The spa heater follows the range chosen in the options.
        heaters.append((facade.water_heater, "mdi:hot-tub", True))
    if facade.mrsteam.is_available:
        heaters.append((facade.mrsteam, "mdi:steam", False))
    for obj, icon, limited in heaters:
        yield Source(
            obj.unique_id,
            obj,
            lambda o=obj, i=icon, lim=limited: SpaWaterHeater(
                spa, o.unique_id, name=o.name, icon=i, limited=lim
            ),
        )


class SpaWaterHeater(SpaEntity, WaterHeaterEntity):
    """A geckolib heater."""

    _attr_supported_features = WaterHeaterEntityFeature.TARGET_TEMPERATURE

    def __init__(self, *args: Any, limited: bool = False, **kwargs: Any) -> None:
        """Initialize; ``limited`` applies the range chosen in the options."""
        super().__init__(*args, **kwargs)
        self._limited = limited

    def _range(self) -> tuple[float, float]:
        if not self._limited:
            return self.obj.min_temp, self.obj.max_temp
        return target_range(
            self.obj.min_temp,
            self.obj.max_temp,
            self.obj.temperature_unit,
            *self._spa.target_range_c,
        )

    @property
    def available(self) -> bool:
        """Available while geckolib says so."""
        return super().available and self.obj.is_available

    # Home Assistant reads some properties even when unavailable: every one
    # falls back to the default while the spa is not connected.

    @property
    def current_operation(self) -> str | None:
        """Current operation from geckolib."""
        return None if self.obj is None else self.obj.current_operation

    @property
    def temperature_unit(self) -> str:
        """Unit set on the spa."""
        return (
            UnitOfTemperature.CELSIUS if self.obj is None else self.obj.temperature_unit
        )

    @property
    def current_temperature(self) -> float | None:
        """Water temperature."""
        return None if self.obj is None else self.obj.current_temperature

    @property
    def target_temperature(self) -> float | None:
        """Set temperature."""
        return None if self.obj is None else self.obj.target_temperature

    @property
    def min_temp(self) -> float:
        """Lowest temperature allowed."""
        return super().min_temp if self.obj is None else self._range()[0]

    @property
    def max_temp(self) -> float:
        """Highest temperature allowed."""
        return super().max_temp if self.obj is None else self._range()[1]

    async def async_set_temperature(self, **kwargs: Any) -> None:
        """Set the temperature through geckolib, within the range."""
        check_target(kwargs["temperature"], *self._range())
        await self.obj.async_set_target_temperature(kwargs["temperature"])
