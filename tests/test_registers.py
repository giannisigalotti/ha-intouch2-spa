"""The declarative table against the boards known to geckolib."""

from __future__ import annotations

import importlib
import json
from pathlib import Path
import re

import geckolib.driver.packs as packs_pkg
import pytest

from custom_components.intouch2_spa.names import (
    FIXED,
    PLATFORMS as NAME_PLATFORMS,
    TEXTS,
    translated,
)
from custom_components.intouch2_spa.registers import (
    BINARY_SENSORS,
    ERROR_NAMES,
    FORMER_ERRORS,
    NEVER_WRITE,
    SENSORS,
    SpaBinarySensorDescription,
    available,
    error_descriptions,
    minutes,
)

ALL_ROWS = (*SENSORS, *BINARY_SENSORS)


def _registers(pattern: str) -> set[str]:
    """Register names in the geckolib pack modules matching ``pattern``."""
    names: set[str] = set()
    for file in Path(packs_pkg.__file__).parent.glob("*.py"):
        match = re.fullmatch(pattern, file.stem)
        if not match:
            continue
        module = importlib.import_module(f"geckolib.driver.packs.{file.stem}")
        cls = getattr(module, "GeckoConfigStruct", None) or module.GeckoLogStruct
        names.update(cls(None).accessors)
    return names


@pytest.fixture(scope="module")
def every_register() -> set[str]:
    return _registers(r".+-(cfg|log)-\d+")


def test_every_row_names_a_known_register(every_register: set[str]) -> None:
    unknown = [row.key for row in ALL_ROWS if row.key not in every_register]
    assert unknown == []


def test_installer_registers_exist(every_register: set[str]) -> None:
    """A typo in NEVER_WRITE would silently protect nothing."""
    assert sorted(NEVER_WRITE - every_register) == []


def test_rows_are_unique() -> None:
    keys = [row.key for row in ALL_ROWS]
    assert len(keys) == len(set(keys))


def test_reference_board_has_every_row() -> None:
    """Gianni's board (inYJ, config 58, log 57) has all rows of the table."""
    inyj = _registers(r"inyj-cfg-58") | _registers(r"inyj-log-57")
    assert [row.key for row in ALL_ROWS if row.key not in inyj] == []


def test_available_keeps_only_present_registers() -> None:
    row = SpaBinarySensorDescription(key="ThermFuseErr")
    accessors = {"ThermFuseErr": object(), "SomethingElse": object()}
    assert [d.key for d in available([row], accessors)] == ["ThermFuseErr"]
    assert available([row], {}) == []


def _log_struct(stem: str):
    module = importlib.import_module(f"geckolib.driver.packs.{stem}")
    return module.GeckoLogStruct(None)


def test_every_named_error_is_an_error_of_some_board() -> None:
    """A typo in ERROR_NAMES would leave an error without its name."""
    declared: set[str] = set()
    for file in Path(packs_pkg.__file__).parent.glob("*-log-*.py"):
        declared.update(_log_struct(file.stem).error_keys)
    assert sorted(set(ERROR_NAMES) - declared) == []


def test_errors_of_the_reference_board() -> None:
    log = _log_struct("inyj-log-57")
    rows = {row.key: row for row in error_descriptions(log.error_keys, log.accessors)}

    # One sensor per error the board declares: all on/off on this board.
    assert set(rows) == set(log.error_keys) - set(FORMER_ERRORS)
    assert rows["ThermFuseErr"].translation_key == "thermal_fuse_error"
    # Unknown meaning: shown with the register name.
    assert rows["KinPumpOff"].translation_key is None
    assert rows["KinPumpOff"].name == "KinPumpOff"
    # Second board errors: present but off by default.
    assert rows["SlaveThermFuseErr"].entity_registry_enabled_default is False
    assert rows["ThermFuseErr"].entity_registry_enabled_default is True
    assert all(r.device_class == "problem" for r in rows.values())


def test_status_flags_are_not_errors() -> None:
    accessors = _log_struct("inyj-log-57").accessors
    assert set(FORMER_ERRORS) & set(accessors)
    assert error_descriptions(FORMER_ERRORS, accessors) == []


def test_numeric_error_codes_are_left_out() -> None:
    accessors = {"VSP1ErrorID": object()}
    assert error_descriptions(["VSP1ErrorID", "Missing"], accessors) == []


def test_every_translation_key_is_translated() -> None:
    root = Path(__file__).parents[1] / "custom_components" / "intouch2_spa"
    wanted: dict[str, set[str]] = {
        "sensor": {r.translation_key for r in SENSORS},
        "binary_sensor": {r.translation_key for r in BINARY_SENSORS}
        | set(ERROR_NAMES.values()),
    }
    for key, platforms in NAME_PLATFORMS.items():
        for platform in platforms:
            wanted.setdefault(platform, set()).add(key)
    for path in (root / "strings.json", *(root / "translations").glob("*.json")):
        entity = json.loads(path.read_text())["entity"]
        assert sorted(entity) == sorted(wanted), path.name
        for platform, keys in wanted.items():
            assert sorted(keys ^ set(entity[platform])) == [], (path.name, platform)


def test_geckolib_names_are_translated() -> None:
    assert translated("Pump 1") == ("pump", {"number": "1"})
    assert translated("Key Pump 2") == ("key_pump", {"number": "2"})
    assert translated("Pump 1 State") == ("pump_state", {"number": "1"})
    assert translated("Heater") == ("heater", {})
    assert translated("Something new") is None
    # Every key has a text, and the English text is the geckolib name.
    assert set(TEXTS) == set(NAME_PLATFORMS)
    for name, key in FIXED.items():
        if key != "light":
            assert TEXTS[key][0] == name


@pytest.mark.parametrize(
    ("value", "expected"),
    [("02:00", 120), ("00:30", 30), ("00:00", 0), (None, None), ("x", None)],
)
def test_minutes(value: object, expected: int | None) -> None:
    assert minutes(value) == expected
