"""Translated names for the entities named by geckolib.

geckolib names its objects in English ("Pump 1", "Heater", "Rinse filter
due"…). The names known here become translation keys, so Home Assistant shows
them in the user's language; the English text in ``strings.json`` is the
geckolib name, so nothing changes for English users. Any other name (a board
this table does not know) stays as geckolib gives it.
"""

from __future__ import annotations

import re

# geckolib name -> translation key
FIXED: dict[str, str] = {
    "Light": "light",
    "Lights": "light",
    "Heater": "heater",
    "Blower": "blower",
    "Circulating Pump": "circulating_pump",
    "Ozone": "ozone",
    "Heating": "heating",
    "Spa In Use": "spa_in_use",
    "Filter Status:Clean": "filter_clean",
    "Filter Status:Purge": "filter_purge",
    "Smart Winter Mode:Active": "smart_winter_active",
    "Smart Winter Mode:Risk": "smart_winter_risk",
    "Reconnect": "reconnect",
    "Resync": "resync",
    "Snapshot": "snapshot",
    "Key Light": "key_light",
    "Key Temperature Up": "key_temperature_up",
    "Key Temperature Down": "key_temperature_down",
    "Keypad Backlight": "keypad_backlight",
    "Lock Mode": "lock_mode",
    "WaterCare": "watercare",
    "Economy Mode": "economy_mode",
    "Standby": "standby",
    "Error(s)": "errors",
    "RF Channel": "rf_channel",
    "RF Signal": "rf_signal",
    "Status": "status",
    "Ping": "ping",
    "Current Temperature": "current_temperature",
    "Target Temperature": "target_temperature",
    "Real Target Temperature": "real_target_temperature",
    "Last Data": "last_data",
    "Rinse filter due": "rinse_filter_due",
    "Clean filter due": "clean_filter_due",
    "Change water due": "change_water_due",
    "Check Spa due": "check_spa_due",
}

# Names with a number: pattern -> translation key ({number} in the text)
NUMBERED: tuple[tuple[re.Pattern[str], str], ...] = (
    (re.compile(r"Pump (\d+)"), "pump"),
    (re.compile(r"Pump (\d+) State"), "pump_state"),
    (re.compile(r"Key Pump (\d+)"), "key_pump"),
    (re.compile(r"Blower (\d+)"), "blower_n"),
)

# English (geckolib) and Italian text of each key.
TEXTS: dict[str, tuple[str, str]] = {
    "light": ("Light", "Luce"),
    "heater": ("Heater", "Riscaldatore"),
    "blower": ("Blower", "Soffiante"),
    "circulating_pump": ("Circulating Pump", "Pompa di circolazione"),
    "ozone": ("Ozone", "Ozono"),
    "heating": ("Heating", "Riscaldamento in corso"),
    "spa_in_use": ("Spa In Use", "Spa in uso"),
    "filter_clean": ("Filter Status:Clean", "Filtro: pulizia"),
    "filter_purge": ("Filter Status:Purge", "Filtro: spurgo"),
    "smart_winter_active": (
        "Smart Winter Mode:Active",
        "Modalità invernale smart attiva",
    ),
    "smart_winter_risk": ("Smart Winter Mode:Risk", "Rischio gelo"),
    "reconnect": ("Reconnect", "Riconnetti"),
    "resync": ("Resync", "Risincronizza"),
    "snapshot": ("Snapshot", "Istantanea"),
    "key_light": ("Key Light", "Tasto luce"),
    "key_temperature_up": ("Key Temperature Up", "Tasto temperatura su"),
    "key_temperature_down": ("Key Temperature Down", "Tasto temperatura giù"),
    "keypad_backlight": ("Keypad Backlight", "Retroilluminazione tastiera"),
    "lock_mode": ("Lock Mode", "Blocco tastiera"),
    "watercare": ("WaterCare", "WaterCare"),
    "economy_mode": ("Economy Mode", "Modalità economica"),
    "standby": ("Standby", "Standby"),
    "errors": ("Error(s)", "Errori"),
    "rf_channel": ("RF Channel", "Canale radio"),
    "rf_signal": ("RF Signal", "Segnale radio"),
    "status": ("Status", "Stato"),
    "ping": ("Ping", "Ping"),
    "current_temperature": ("Current Temperature", "Temperatura attuale"),
    "target_temperature": ("Target Temperature", "Temperatura impostata"),
    "real_target_temperature": (
        "Real Target Temperature",
        "Temperatura impostata effettiva",
    ),
    "last_data": ("Last Data", "Ultimo dato"),
    "rinse_filter_due": ("Rinse filter due", "Scadenza risciacquo filtro"),
    "clean_filter_due": ("Clean filter due", "Scadenza pulizia filtro"),
    "change_water_due": ("Change water due", "Scadenza cambio acqua"),
    "check_spa_due": ("Check Spa due", "Scadenza controllo spa"),
    "pump": ("Pump {number}", "Pompa {number}"),
    "pump_state": ("Pump {number} State", "Stato pompa {number}"),
    "key_pump": ("Key Pump {number}", "Tasto pompa {number}"),
    "blower_n": ("Blower {number}", "Soffiante {number}"),
}

# Platforms whose entities may carry each key (translations live per platform).
PLATFORMS: dict[str, tuple[str, ...]] = {
    "light": ("light",),
    "heater": ("climate", "water_heater"),
    "blower": ("fan",),
    "blower_n": ("fan",),
    "pump": ("fan",),
    "circulating_pump": ("binary_sensor",),
    "ozone": ("binary_sensor",),
    "heating": ("binary_sensor",),
    "spa_in_use": ("binary_sensor",),
    "filter_clean": ("binary_sensor",),
    "filter_purge": ("binary_sensor",),
    "smart_winter_active": ("binary_sensor",),
    "smart_winter_risk": ("sensor",),
    "reconnect": ("button",),
    "resync": ("button",),
    "snapshot": ("button",),
    "key_light": ("button",),
    "key_temperature_up": ("button",),
    "key_temperature_down": ("button",),
    "key_pump": ("button",),
    "keypad_backlight": ("select",),
    "lock_mode": ("select",),
    "watercare": ("select",),
    "economy_mode": ("switch",),
    "standby": ("switch",),
    "errors": ("sensor",),
    "rf_channel": ("sensor",),
    "rf_signal": ("sensor",),
    "status": ("sensor",),
    "ping": ("sensor",),
    "current_temperature": ("sensor",),
    "target_temperature": ("sensor",),
    "real_target_temperature": ("sensor",),
    "last_data": ("sensor",),
    "pump_state": ("sensor",),
    "rinse_filter_due": ("sensor", "date"),
    "clean_filter_due": ("sensor", "date"),
    "change_water_due": ("sensor", "date"),
    "check_spa_due": ("sensor", "date"),
}


def translated(name: str) -> tuple[str, dict[str, str]] | None:
    """Return the translation key and placeholders of a geckolib name."""
    if (key := FIXED.get(name)) is not None:
        return key, {}
    for pattern, key in NUMBERED:
        if match := pattern.fullmatch(name):
            return key, {"number": match.group(1)}
    return None
