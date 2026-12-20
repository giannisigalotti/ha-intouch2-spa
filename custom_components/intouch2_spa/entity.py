"""Base entity bound to one geckolib object.

The object is an automation item (pump, light, heater...), a connection item
(status, radio...) or a register. After a reconnection geckolib builds new
objects: the platform binds the entity to the new one, and the entity is
unavailable while it has none.
"""

from __future__ import annotations

import contextlib
from typing import TYPE_CHECKING, Any

from geckolib import Observable
from homeassistant.helpers.entity import Entity

from .names import translated

if TYPE_CHECKING:
    from homeassistant.const import EntityCategory

    from .spa import SpaConnection


class SpaEntity(Entity):
    """Entity showing one geckolib object."""

    _attr_has_entity_name = True
    _attr_should_poll = False

    def __init__(
        self,
        spa: SpaConnection,
        unique_id: str,
        *,
        name: str | None = None,
        entity_category: EntityCategory | None = None,
        icon: str | None = None,
    ) -> None:
        """Initialize the entity; ``bind`` gives it its object."""
        self._spa = spa
        self._obj: Any = None
        self._watched: list[Observable] = []
        self._attr_unique_id = unique_id
        self._attr_device_info = spa.device_info
        if name is not None:
            # A known geckolib name is shown in the user's language.
            if (known := translated(name)) is not None:
                self._attr_translation_key, self._attr_translation_placeholders = known
            else:
                self._attr_name = name
        if entity_category is not None:
            self._attr_entity_category = entity_category
        if icon is not None:
            self._attr_icon = icon

    @property
    def obj(self) -> Any:
        """The geckolib object currently shown."""
        return self._obj

    def observables(self, obj: Any) -> list[Any]:
        """Objects whose changes update this entity."""
        return [obj] if isinstance(obj, Observable) else []

    @property
    def available(self) -> bool:
        """Available while bound to an object of the connected spa."""
        return self._obj is not None

    def bind(self, obj: Any) -> None:
        """Show ``obj``, a new geckolib object or the same one again."""
        if obj is self._obj:
            return
        self._unwatch()
        self._obj = obj
        for observable in self.observables(obj):
            observable.watch(self._on_change)
            self._watched.append(observable)
        self._write_state()

    def unbind(self) -> None:
        """Drop the object: the entity becomes unavailable."""
        if self._obj is None:
            return
        self._unwatch()
        self._obj = None
        self._write_state()

    async def async_will_remove_from_hass(self) -> None:
        """Stop following the object."""
        self._unwatch()

    def _unwatch(self) -> None:
        for observable in self._watched:
            # On teardown geckolib may already have dropped every observer.
            with contextlib.suppress(ValueError):
                observable.unwatch(self._on_change)
        self._watched.clear()

    def _write_state(self) -> None:
        if self.hass is not None and self.entity_id is not None:
            self.async_write_ha_state()

    def _on_change(self, _sender: Any, _old: Any, _new: Any) -> None:
        if self.hass is not None:
            self.async_schedule_update_ha_state()
