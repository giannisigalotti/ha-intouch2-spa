"""Reminders: the days left are counted from the local date."""

from __future__ import annotations

from datetime import date
from types import SimpleNamespace
from unittest.mock import AsyncMock, MagicMock

from freezegun.api import FrozenDateTimeFactory
from geckolib import GeckoReminderType
from homeassistant.core import HomeAssistant
from homeassistant.util import dt as dt_util
import pytest

from custom_components.intouch2_spa.date import ReminderDate
from custom_components.intouch2_spa.sensor import ReminderSensor

KIND = GeckoReminderType.CLEAN_FILTER


# Two moments when the local date is not the UTC one, behind and ahead of it.
@pytest.mark.parametrize(
    ("zone", "now", "due"),
    [
        ("America/New_York", "2027-01-11T01:00:00+00:00", date(2027, 1, 13)),
        ("Europe/Rome", "2027-01-10T23:30:00+00:00", date(2027, 1, 14)),
        # Daylight saving time starts in between: still midnight.
        ("America/New_York", "2027-03-13T17:00:00+00:00", date(2027, 3, 16)),
    ],
)
async def test_due_day_is_local(
    hass: HomeAssistant,
    freezer: FrozenDateTimeFactory,
    zone: str,
    now: str,
    due: date,
) -> None:
    await hass.config.async_set_time_zone(zone)
    freezer.move_to(now)
    reminders = MagicMock()
    reminders.get_reminder.return_value = SimpleNamespace(days=3)
    reminders.set_reminder = AsyncMock()
    spa = MagicMock()

    sensor = ReminderSensor(spa, "sensor", KIND)
    sensor.bind(reminders)
    shown = dt_util.as_local(sensor.native_value)
    assert (shown.date(), shown.hour, shown.minute) == (due, 0, 0)

    entity = ReminderDate(spa, "date", KIND)
    entity.bind(reminders)
    assert entity.native_value == due
    # Setting the day shown sends back the same number of days.
    await entity.async_set_value(due)
    reminders.set_reminder.assert_awaited_once_with(KIND, 3)
