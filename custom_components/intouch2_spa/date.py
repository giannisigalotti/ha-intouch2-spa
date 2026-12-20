"""Dates: maintenance reminders, settable like in the in.touch2 app."""

from __future__ import annotations

from collections.abc import Iterable
from datetime import UTC, date, datetime
import logging
from typing import TYPE_CHECKING

from geckolib import GeckoReminderType
from homeassistant.components.date import DateEntity
from homeassistant.const import EntityCategory

from .entity import SpaEntity
from .platform import Source, setup_platform
from .sensor import REMINDER_NAMES, reminder_due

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
    """Set up the reminder dates."""
    setup_platform(entry, async_add_entities, _sources)


def _sources(spa: SpaConnection) -> Iterable[Source]:
    facade = spa.ready_facade
    if facade is None or not facade.reminders_manager.is_available:
        return
    reminders = facade.reminders_manager
    for reminder in reminders.reminders:
        kind = reminder.reminder_type
        unique_id = f"{spa.unique_id}-{GeckoReminderType.to_string(kind)}"
        yield Source(
            unique_id,
            reminders,
            lambda k=kind, u=unique_id: ReminderDate(spa, u, k),
        )


class ReminderDate(SpaEntity, DateEntity):
    """Due date of a reminder; setting it reschedules the reminder."""

    def __init__(
        self, spa: SpaConnection, unique_id: str, kind: GeckoReminderType
    ) -> None:
        """Initialize the reminder date."""
        super().__init__(
            spa,
            unique_id,
            name=f"{REMINDER_NAMES.get(kind, 'Unknown')} due",
            entity_category=EntityCategory.CONFIG,
            icon="mdi:reminder",
        )
        self._kind = kind

    @property
    def native_value(self) -> date | None:
        """Due day."""
        due = reminder_due(self.obj, self._kind)
        return None if due is None else due.date()

    async def async_set_value(self, value: date) -> None:
        """Reschedule the reminder through geckolib."""
        days = (value - datetime.now(tz=UTC).date()).days
        _LOGGER.debug("Set reminder %s to %d days", self._kind, days)
        await self.obj.set_reminder(self._kind, days)
