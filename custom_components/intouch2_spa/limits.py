"""Range of the target temperature offered in Home Assistant.

The spa sends its own limits (``MinSetpointG`` / ``MaxSetpointG``, read by
geckolib). The user may narrow them in the options, for example to keep a
dashboard slider or a voice assistant away from the top of the range. The
options are in degrees Celsius; they can only narrow the spa's limits, never
widen them, and nothing is written to the spa.
"""

from __future__ import annotations

from homeassistant.const import UnitOfTemperature
from homeassistant.exceptions import ServiceValidationError
from homeassistant.util.unit_conversion import TemperatureConverter

from .const import DOMAIN


def target_range(
    spa_min: float,
    spa_max: float,
    unit: str,
    user_min_c: float | None,
    user_max_c: float | None,
) -> tuple[float, float]:
    """Return (min, max) in the spa's unit, within the spa's own limits."""

    def _to_spa_unit(celsius: float) -> float:
        if unit == UnitOfTemperature.FAHRENHEIT:
            return round(
                TemperatureConverter.convert(
                    celsius, UnitOfTemperature.CELSIUS, UnitOfTemperature.FAHRENHEIT
                )
            )
        return celsius

    low = spa_min if user_min_c is None else max(spa_min, _to_spa_unit(user_min_c))
    high = spa_max if user_max_c is None else min(spa_max, _to_spa_unit(user_max_c))
    if low > high:
        # The options fall outside what this spa allows: keep the spa's.
        return spa_min, spa_max
    return low, high


def check_target(value: float, low: float, high: float) -> None:
    """Refuse a target outside the range, before anything reaches the spa."""
    if not low <= value <= high:
        raise ServiceValidationError(
            translation_domain=DOMAIN,
            translation_key="target_out_of_range",
            translation_placeholders={
                "value": f"{value:g}",
                "low": f"{low:g}",
                "high": f"{high:g}",
            },
        )
