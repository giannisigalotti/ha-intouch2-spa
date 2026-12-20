# Changelog

## Unreleased

- Error names: only plain translations of the register name are kept. The
  "Water too hot" and "Regulation probe error" labels were guesses and are
  gone (`OverTemp` and `RhRegProbeErr` show their register name); the
  ambient overheat one now says level 2, and "filtration suspended by
  overheat" became "by OT".
- The pump and light timers are now "time left" sensors in minutes (confirmed on
  a real spa: they count down); the standby one stays off by default.

## 0.1.1

- Entity names that come from geckolib ("Pump 1", "Heater", "Rinse filter
  due"…) are now translated; Italian added. Entity ids do not change.
- Read-only sensors for the automatic switch-off of pump and light, and
  (disabled by default) the user request timers.
- Fixed the Home Assistant 2026.12 warnings about `DeviceInfo` and
  `UNDEFINED`.

## 0.1.0

First version.

- Everything the gecko integration offers, through the same geckolib
  automation objects.
- Separate error sensors, one per error the board reports.
- Filtration and economy programs, read only.
- Optional narrower thermostat range in the options.
- Takeover of the gecko integration's entities, from the options.
- Dashboard card `custom:intouch2-spa-card` with a 3D spa, served by the
  integration.
- Diagnostics without IP address or spa identifiers.
