"""Selects: WaterCare, keypad lock and backlight, heat pump, inGrid, inMix, Bain Ultra."""

from __future__ import annotations

from collections.abc import Iterable
from typing import TYPE_CHECKING, Any

from homeassistant.components.select import SelectEntity
from homeassistant.const import EntityCategory

from .entity import SpaEntity
from .platform import Source, setup_platform

if TYPE_CHECKING:
    from homeassistant.core import HomeAssistant
    from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

    from . import SpaConfigEntry
    from .spa import SpaConnection

CONFIG = EntityCategory.CONFIG


async def async_setup_entry(
    hass: HomeAssistant,
    entry: SpaConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Set up the selects."""
    setup_platform(entry, async_add_entities, _sources)


def _sources(spa: SpaConnection) -> Iterable[Source]:
    facade = spa.ready_facade
    if facade is None:
        return
    # (object, category, icon); the lock icon follows its state.
    selects: list[tuple[Any, EntityCategory | None, str | None]] = []
    if facade.heatpump.is_available:
        selects.append((facade.heatpump, CONFIG, "mdi:heat-pump-outline"))
    if facade.ingrid.is_available:
        selects.append((facade.ingrid, CONFIG, "mdi:heat-wave"))
    if facade.lockmode.is_available:
        selects.append((facade.lockmode, CONFIG, None))
    if facade.keypad.backlight.is_available:
        selects.append((facade.keypad.backlight, CONFIG, "mdi:alarm-panel-outline"))
    if facade.inmix.is_available and facade.inmix.syncro.is_available:
        selects.append((facade.inmix.syncro, None, "mdi:alarm-panel-outline"))
    if facade.water_care.is_available:
        selects.append((facade.water_care, CONFIG, "mdi:water-check"))
    bain = facade.bainultra
    if bain.is_available:
        selects.extend((obj, None, "mdi:heat-wave") for obj in bain.selects)
        if bain.chroma.is_available:
            selects.append((bain.chroma, None, "mdi:looks"))
        selects.append((bain.drying_cycle, CONFIG, None))
    for obj, category, icon in selects:
        cls = LockModeSelect if obj is facade.lockmode else SpaSelect
        yield Source(
            obj.unique_id,
            obj,
            lambda o=obj, c=category, i=icon, k=cls: k(
                spa, o.unique_id, name=o.name, entity_category=c, icon=i
            ),
        )


class SpaSelect(SpaEntity, SelectEntity):
    """A geckolib select."""

    @property
    def options(self) -> list[str]:
        """Choices offered by geckolib."""
        return [] if self.obj is None else list(self.obj.states)

    @property
    def current_option(self) -> str | None:
        """Current choice."""
        return None if self.obj is None else self.obj.state

    async def async_select_option(self, option: str) -> None:
        """Set the choice through geckolib."""
        await self.obj.async_set_state(option)


class LockModeSelect(SpaSelect):
    """Keypad lock: the icon shows the lock state."""

    @property
    def icon(self) -> str:
        """Open, partial or closed lock."""
        option = self.current_option or ""
        if option == "Unlocked":
            return "mdi:lock-open-variant-outline"
        if option.startswith("Partial"):
            return "mdi:lock-minus-outline"
        return "mdi:lock-outline"
