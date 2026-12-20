"""Switches: economy mode, standby, Mr.Steam and Bain Ultra switches."""

from __future__ import annotations

from collections.abc import Iterable
from typing import TYPE_CHECKING, Any

from homeassistant.components.switch import SwitchEntity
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
    """Set up the switches."""
    setup_platform(entry, async_add_entities, _sources)


def _sources(spa: SpaConnection) -> Iterable[Source]:
    facade = spa.ready_facade
    if facade is None:
        return
    switches: list[tuple[Any, EntityCategory | None]] = [
        (obj, EntityCategory.CONFIG)
        for obj in (facade.eco_mode, facade.standby)
        if obj is not None
    ]
    if facade.mrsteam.is_available:
        switches.extend((obj, None) for obj in facade.mrsteam.switches)
    if facade.bainultra.is_available:
        switches.extend((obj, None) for obj in facade.bainultra.switches)
    for obj, category in switches:
        yield Source(
            obj.unique_id,
            obj,
            lambda o=obj, c=category: SpaSwitch(
                spa,
                o.unique_id,
                name=o.name,
                entity_category=c,
                icon="mdi:toggle-switch",
            ),
        )


class SpaSwitch(SpaEntity, SwitchEntity):
    """A geckolib switch."""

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
