"""Target temperature range: the spa's limits, narrowed by the options."""

from __future__ import annotations

from homeassistant.const import UnitOfTemperature
from homeassistant.exceptions import ServiceValidationError
import pytest

from custom_components.intouch2_spa.limits import check_target, target_range

C = UnitOfTemperature.CELSIUS
F = UnitOfTemperature.FAHRENHEIT


def test_without_options_the_spa_decides() -> None:
    assert target_range(15, 40, C, None, None) == (15, 40)


def test_options_narrow_the_range() -> None:
    assert target_range(15, 40, C, 20, 37.5) == (20, 37.5)
    assert target_range(15, 40, C, None, 38) == (15, 38)


def test_options_never_widen_the_range() -> None:
    assert target_range(15, 40, C, 5, 45) == (15, 40)


def test_options_are_converted_for_a_spa_in_fahrenheit() -> None:
    assert target_range(59, 104, F, 20, 38) == (68, 100)


def test_options_outside_the_spa_range_are_ignored() -> None:
    assert target_range(15, 40, C, 41, None) == (15, 40)


def test_a_target_outside_the_range_is_refused() -> None:
    check_target(38, 15, 38)
    with pytest.raises(ServiceValidationError):
        check_target(38.5, 15, 38)
