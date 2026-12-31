# Changelog

## 0.1.5

- Reminders (rinse filter, change water...) are counted from the date in Home
  Assistant's time zone. They used the UTC date, so the due day could be one day
  off, for several hours a day in America, and so could a date you set.
- Card: the days left to a reminder no longer drop by one in the afternoon.
- geckolib 1.0.20 (was 1.0.16). The thermostat no longer disappears while the
  board says its temperature reading is not valid, which also happens in normal
  energy saving: only the current temperature is unknown.
- `OverTemp` and "Temperature not valid" are no longer shown as errors: they are
  status flags of the board, also on when nothing is wrong. Their sensors are
  removed by the update.
- Also from geckolib: inMix light colours now reach the spa, and spas with an
  Onzen salt water system get its schedule, read only (not tried on a real one).

## 0.1.4

- README: pictures of the card (full and compact panel, models seen from above,
  a room) and an animation of the 3D drawing with bubbles and light colours.

## 0.1.3

- README: installation by One-click button (My Home Assistant), HACS custom
  repository, and manual copy from a local download; how to add the card.
- Card: Mars now follows the top view of its product page (loungers head to
  head on the short wall, one seat at the other end) and has its 37 jets drawn
  one by one, with the bubbles rising from them.
- Card: the Mars is now just "Mars", like the other models (no brand in any
  model name).
- Card: a colour picker on the drawing (round button under the rotate one) to
  choose the colour of the lights in the 3D drawing; the choice is kept per
  device. It changes only the drawing, never the real light, and it is hidden
  when the light in Home Assistant has a colour of its own.
- Card: where the manufacturer prints the number of jets (22 models), the
  drawing has that many, shared among the seats.
- Card: for 16 Wellis models (Everest, Kilimanjaro, Elbrus, Atlas, Mandala,
  Teide, Prague, Malaga, Lima, Manhattan, Vienna, Lugano, Mont Blanc, Monte
  Rosa, Houston, Hercules) the seats, and so the jets and bubbles, follow the
  top view in the manufacturer's catalogue instead of an approximate layout.
  Nothing from the catalogue is copied: only a few numbers per seat.

## 0.1.2

- Card: Wellis models to choose from (sizes and seat counts from the
  manufacturer's pages; seat order approximate), and a guide with pictures in
  `docs/card.md` / `docs/card.it.md`.
- Card: Houston, Milano, Oslo and Rental Escape added (36 Wellis models).
- Card: five more floors (parquet, marble, slate, terracotta, pebbles) and,
  for the indoor room, the finish (`wall`) and colour (`wall_color`) of the
  walls.
- Card: standby, economy, lock, backlight and reminders are found by the
  integration's translation keys, not by English words in their names, so
  translated or renamed entities are still found.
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
