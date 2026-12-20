"""Shared platform setup: entities follow the objects geckolib offers."""

from __future__ import annotations

from collections.abc import Callable, Iterable
from dataclasses import dataclass
from typing import TYPE_CHECKING, Any

from homeassistant.core import callback
from homeassistant.helpers.dispatcher import async_dispatcher_connect

from .const import signal_refresh
from .registers import available

if TYPE_CHECKING:
    from homeassistant.helpers.entity import EntityDescription
    from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

    from . import SpaConfigEntry
    from .entity import SpaEntity
    from .spa import SpaConnection


@dataclass(frozen=True)
class Source:
    """One entity to show: its unique id, its object, how to build it."""

    unique_id: str
    obj: Any
    make: Callable[[], SpaEntity]


Discover = Callable[["SpaConnection"], Iterable[Source]]


def setup_platform(
    entry: SpaConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
    *discoverers: Discover,
) -> None:
    """Add, rebind or mark unavailable the entities at every refresh.

    An entity is created the first time its object appears and kept for the
    life of the entry; after a reconnection it is bound to the new object.
    """
    spa = entry.runtime_data
    entities: dict[str, SpaEntity] = {}

    @callback
    def _refresh() -> None:
        seen: set[str] = set()
        new: list[SpaEntity] = []
        for discover in discoverers:
            for source in discover(spa):
                if source.unique_id in seen:
                    continue
                seen.add(source.unique_id)
                entity = entities.get(source.unique_id)
                if entity is None:
                    entity = entities[source.unique_id] = source.make()
                    new.append(entity)
                entity.bind(source.obj)
        for unique_id, entity in entities.items():
            if unique_id not in seen:
                entity.unbind()
        if new:
            async_add_entities(new)

    entry.async_on_unload(
        async_dispatcher_connect(spa.hass, signal_refresh(entry.entry_id), _refresh)
    )
    _refresh()


def register_sources[D: EntityDescription](
    descriptions: Iterable[D],
    factory: Callable[[SpaConnection, D], SpaEntity],
) -> Discover:
    """Build sources for the rows of the table present on the board."""

    def _discover(spa: SpaConnection) -> Iterable[Source]:
        accessors = spa.accessors
        for description in available(descriptions, accessors):
            yield Source(
                register_unique_id(spa, description.key),
                accessors[description.key],
                lambda d=description: factory(spa, d),
            )

    return _discover


def register_unique_id(spa: SpaConnection, key: str) -> str:
    """Return the unique id of a register entity (distinct from geckolib ids)."""
    return f"{spa.unique_id}-reg-{key}"
