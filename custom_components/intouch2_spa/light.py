"""Lights: spa lights and inMix colour zones."""

from __future__ import annotations

from collections.abc import Iterable
from typing import TYPE_CHECKING, Any

from homeassistant.components.light import ColorMode, LightEntity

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
    """Set up the lights."""
    setup_platform(entry, async_add_entities, _sources)


def _sources(spa: SpaConnection) -> Iterable[Source]:
    facade = spa.ready_facade
    if facade is None:
        return
    for obj in facade.lights:
        yield Source(
            obj.unique_id,
            obj,
            lambda o=obj: SpaLight(spa, o.unique_id, name=o.name, icon="mdi:lightbulb"),
        )
    if facade.inmix.is_available:
        for obj in facade.inmix.zones:
            yield Source(
                obj.unique_id,
                obj,
                lambda o=obj: InMixZone(
                    spa, o.unique_id, name=o.name, icon="mdi:lightbulb"
                ),
            )


class SpaLight(SpaEntity, LightEntity):
    """An on/off light."""

    _attr_color_mode = ColorMode.ONOFF
    _attr_supported_color_modes = {ColorMode.ONOFF}

    @property
    def is_on(self) -> bool | None:
        """On or off."""
        return None if self.obj is None else self.obj.is_on

    async def async_turn_on(self, **_kwargs: Any) -> None:
        """Turn on through geckolib."""
        await self.obj.async_turn_on()

    async def async_turn_off(self, **_kwargs: Any) -> None:
        """Turn off through geckolib."""
        await self.obj.async_turn_off()


class InMixZone(SpaEntity, LightEntity):
    """An inMix RGB zone."""

    _attr_color_mode = ColorMode.RGB
    _attr_supported_color_modes = {ColorMode.RGB}

    @property
    def is_on(self) -> bool | None:
        """On or off."""
        return None if self.obj is None else self.obj.is_on

    @property
    def rgb_color(self) -> tuple[int, int, int] | None:
        """Colour."""
        return None if self.obj is None else self.obj.rgb_color

    @property
    def brightness(self) -> int | None:
        """Brightness."""
        return None if self.obj is None else self.obj.brightness

    async def async_turn_on(self, **kwargs: Any) -> None:
        """Turn on through geckolib."""
        await self.obj.async_turn_on(**kwargs)

    async def async_turn_off(self, **kwargs: Any) -> None:
        """Turn off through geckolib."""
        await self.obj.async_turn_off(**kwargs)
