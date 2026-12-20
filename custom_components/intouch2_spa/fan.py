"""Fans: pumps, blowers, waterfall and bubble generator."""

from __future__ import annotations

from collections.abc import Iterable
from typing import TYPE_CHECKING, Any

from geckolib import GeckoBlower, GeckoBubbleGenerator, GeckoPump, GeckoWaterfall
from homeassistant.components.fan import FanEntity, FanEntityFeature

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
    """Set up the pumps and blowers."""
    setup_platform(entry, async_add_entities, _sources)


def _icon(obj: Any) -> str:
    if isinstance(obj, GeckoBlower):
        return "mdi:fan"
    if isinstance(obj, GeckoWaterfall):
        return "mdi:waterfall"
    if isinstance(obj, GeckoBubbleGenerator):
        return "mdi:chart-bubble"
    return "mdi:pump"


def _sources(spa: SpaConnection) -> Iterable[Source]:
    facade = spa.ready_facade
    if facade is None:
        return
    for obj in [*facade.pumps, *facade.blowers]:
        yield Source(
            obj.unique_id,
            obj,
            lambda o=obj: SpaFan(spa, o.unique_id, name=o.name, icon=_icon(o)),
        )


class SpaFan(SpaEntity, FanEntity):
    """A pump or blower, commanded through geckolib."""

    @property
    def is_on(self) -> bool | None:
        """On or off."""
        return None if self.obj is None else self.obj.is_on

    @property
    def supported_features(self) -> FanEntityFeature:
        """On/off, plus speeds or presets depending on the pump."""
        features = FanEntityFeature.TURN_ON | FanEntityFeature.TURN_OFF
        pump_type = getattr(self.obj, "pump_type", None)
        if pump_type == GeckoPump.PumpType.TWO_SPEED:
            features |= FanEntityFeature.PRESET_MODE
        if pump_type == GeckoPump.PumpType.VARIABLE_SPEED:
            features |= FanEntityFeature.SET_SPEED
        return features

    @property
    def preset_modes(self) -> list[str] | None:
        """Pump speeds (e.g. OFF, LO, HI)."""
        return None if self.obj is None else self.obj.modes

    @property
    def preset_mode(self) -> str | None:
        """Current speed."""
        return None if self.obj is None else self.obj.mode

    @property
    def percentage(self) -> int | None:
        """Speed of a variable speed pump."""
        if getattr(self.obj, "pump_type", None) == GeckoPump.PumpType.VARIABLE_SPEED:
            return self.obj.percentage
        return None

    async def async_turn_on(
        self,
        percentage: int | None = None,
        preset_mode: str | None = None,
        **_kwargs: Any,
    ) -> None:
        """Turn on through geckolib."""
        await self.obj.async_turn_on(percentage, preset_mode)

    async def async_turn_off(self, **_kwargs: Any) -> None:
        """Turn off through geckolib."""
        await self.obj.async_turn_off()

    async def async_set_percentage(self, percentage: int) -> None:
        """Set the speed of a variable speed pump."""
        await self.obj.async_turn_on(percentage, None)

    async def async_set_preset_mode(self, preset_mode: str) -> None:
        """Set the speed of a two speed pump."""
        await self.obj.async_set_mode(preset_mode)
