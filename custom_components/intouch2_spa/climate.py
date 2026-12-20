"""Climate: the heater with the WaterCare modes as presets."""

from __future__ import annotations

from collections.abc import Iterable
from typing import TYPE_CHECKING, Any

from homeassistant.components.climate import (
    ClimateEntity,
    ClimateEntityFeature,
    HVACAction,
    HVACMode,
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
    """Set up the climate entity."""
    setup_platform(entry, async_add_entities, _sources)


def _sources(spa: SpaConnection) -> Iterable[Source]:
    facade = spa.ready_facade
    if facade is not None and facade.water_heater.is_available:
        heater = facade.water_heater
        yield Source(
            heater.unique_id,
            facade,
            lambda: SpaClimate(spa, heater.unique_id, name=heater.name),
        )


class SpaClimate(SpaEntity, ClimateEntity):
    """Thermostat of the spa; bound to the facade (heater + WaterCare)."""

    _attr_hvac_modes = [HVACMode.AUTO]
    _attr_hvac_mode = HVACMode.AUTO
    _attr_supported_features = (
        ClimateEntityFeature.TARGET_TEMPERATURE | ClimateEntityFeature.PRESET_MODE
    )
    _attr_icon = "mdi:hot-tub"

    def observables(self, obj: Any) -> list[Any]:
        """Follow the heater and, when present, WaterCare."""
        watched = [obj.water_heater]
        if obj.water_care.is_available:
            watched.append(obj.water_care)
        return watched

    @property
    def available(self) -> bool:
        """Available while the heater is."""
        return super().available and self.obj.water_heater.is_available

    # Home Assistant reads some properties even when unavailable: every one
    # falls back to the default while the spa is not connected.

    @property
    def temperature_unit(self) -> str:
        """Unit set on the spa."""
        if self.obj is None:
            return UnitOfTemperature.CELSIUS
        return self.obj.water_heater.temperature_unit

    @property
    def current_temperature(self) -> float | None:
        """Water temperature."""
        return None if self.obj is None else self.obj.water_heater.current_temperature

    @property
    def target_temperature(self) -> float | None:
        """Set temperature."""
        return None if self.obj is None else self.obj.water_heater.target_temperature

    def _range(self) -> tuple[float, float]:
        heater = self.obj.water_heater
        return target_range(
            heater.min_temp,
            heater.max_temp,
            heater.temperature_unit,
            *self._spa.target_range_c,
        )

    @property
    def min_temp(self) -> float:
        """Lowest temperature: the spa's, or higher if set in the options."""
        return super().min_temp if self.obj is None else self._range()[0]

    @property
    def max_temp(self) -> float:
        """Highest temperature: the spa's, or lower if set in the options."""
        return super().max_temp if self.obj is None else self._range()[1]

    @property
    def hvac_action(self) -> HVACAction | None:
        """Heating, cooling or idle, from geckolib."""
        if self.obj is None:
            return None
        try:
            return HVACAction(self.obj.water_heater.current_operation.lower())
        except ValueError:
            return None

    @property
    def preset_modes(self) -> list[str] | None:
        """WaterCare modes."""
        return None if self.obj is None else self.obj.water_care.modes

    @property
    def preset_mode(self) -> str | None:
        """Current WaterCare mode (None until the spa has sent it)."""
        if self.obj is None or self.obj.water_care.mode is None:
            return None
        return self.obj.water_care.modes[self.obj.water_care.mode]

    async def async_set_temperature(self, **kwargs: Any) -> None:
        """Set the temperature through geckolib, within the range."""
        check_target(kwargs["temperature"], *self._range())
        await self.obj.water_heater.async_set_target_temperature(kwargs["temperature"])

    async def async_set_preset_mode(self, preset_mode: str) -> None:
        """Set the WaterCare mode through geckolib."""
        await self.obj.water_care.async_set_mode(preset_mode)

    async def async_set_hvac_mode(self, hvac_mode: HVACMode) -> None:
        """Only automatic mode exists."""
