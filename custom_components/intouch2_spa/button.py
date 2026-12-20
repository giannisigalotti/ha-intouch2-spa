"""Buttons: keypad keys, reconnect, resync, snapshot."""

from __future__ import annotations

from collections.abc import Iterable
from datetime import datetime
import logging
from typing import TYPE_CHECKING

from homeassistant.components import persistent_notification
from homeassistant.components.button import ButtonEntity
from homeassistant.const import EntityCategory

from .entity import SpaEntity
from .platform import Source, setup_platform

if TYPE_CHECKING:
    from homeassistant.core import HomeAssistant
    from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

    from . import SpaConfigEntry
    from .spa import SpaConnection

_LOGGER = logging.getLogger(__name__)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: SpaConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Set up the buttons."""
    setup_platform(entry, async_add_entities, _sources)


def _sources(spa: SpaConnection) -> Iterable[Source]:
    facade = spa.ready_facade
    if facade is not None:
        snapshot_id = f"{spa.unique_id}-SNAPSHOT"
        yield Source(snapshot_id, facade, lambda: SnapshotButton(spa, snapshot_id))
        for key in facade.keypad.buttons:
            yield Source(
                key.unique_id,
                key,
                lambda k=key: AutomationButton(spa, k.unique_id, name=k.name),
            )
    for obj, icon in (
        (spa.reconnect_button, "mdi:connection"),
        (spa.resync_button, "mdi:refresh"),
    ):
        if obj is not None:
            yield Source(
                obj.unique_id,
                obj,
                lambda o=obj, i=icon: AutomationButton(
                    spa,
                    o.unique_id,
                    name=o.name,
                    entity_category=EntityCategory.DIAGNOSTIC,
                    icon=i,
                ),
            )


class AutomationButton(SpaEntity, ButtonEntity):
    """A geckolib button: keypad key, reconnect or resync."""

    async def async_press(self) -> None:
        """Press it through geckolib."""
        if self.obj is not None:
            await self.obj.async_press()


class SnapshotButton(SpaEntity, ButtonEntity):
    """Show the spa data for support requests, as ``gecko`` does (read-only)."""

    def __init__(self, spa: SpaConnection, unique_id: str) -> None:
        """Initialize the snapshot button."""
        super().__init__(
            spa,
            unique_id,
            name="Snapshot",
            entity_category=EntityCategory.DIAGNOSTIC,
            icon="mdi:magnify-scan",
        )

    async def async_press(self) -> None:
        """Log the snapshot and show it as a persistent notification."""
        if self.obj is None:
            return
        data = self.obj.spa.get_snapshot_data()
        _LOGGER.info("SNAPSHOT ========%s========", data)
        persistent_notification.async_create(
            self.hass,
            f"Snapshot taken at {datetime.now().astimezone().isoformat()}\n"
            f"<details><summary>Click to expand</summary>\n\n```{data}```</details>",
            title="Spa snapshot",
        )
