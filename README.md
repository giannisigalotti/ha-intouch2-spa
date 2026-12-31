# in.touch2 Spa

[Italiano](README.it.md)

Home Assistant integration for Gecko spas with the **in.touch2** module.
Local only: it talks to the spa over your network, with no cloud and no
account. Built on [geckolib](https://github.com/gazoodle/geckolib), like the
original [gecko integration](https://github.com/gazoodle/gecko-home-assistant),
and it can take over that integration's entities (see below).

It works with every spa pack geckolib supports: entities are created only for
what the connected board has.

![The card: full panel, compact panel, and another model on a wooden deck](docs/img/hero.png)

The 3D drawing is alive: turn it with a finger, watch the bubbles rise with the
pump speed, and pick the colour of the lights.

![The 3D spa turning, with bubbles and changing light colours](docs/img/animation.gif)

## Requirements

- A spa (hot tub) with a **Gecko Alliance** control system and the
  **in.touch2** module, the Wi-Fi/RF module used by the Gecko *in.touch2*
  app. Many brands use Gecko packs (for example Wellis).
- The in.touch2 module reachable on the same local network as Home Assistant.
- Home Assistant 2026.10 or later.

The integration uses **[geckolib](https://github.com/gazoodle/geckolib)**, the
Python library by gazoodle that speaks the in.touch2 protocol; Home Assistant
installs it automatically (version pinned in `manifest.json`). It is not for
in.touch 3 or other cloud-only Gecko modules, which geckolib does not support.

## What you get

- **Everything the gecko integration offers:** pumps and blowers, lights,
  thermostat with the WaterCare presets, water heater, economy mode and
  standby, keypad lock and backlight, keypad keys, reminders, connection
  sensors, Onzen salt water schedule (read only). Commands go through the same
  geckolib automation objects.
- **Separate error sensors:** one problem sensor per error the board reports
  (thermal fuse, probes, overheat, stuck relays, …) instead of a single text.
- **Filtration program** (read only): cycles per day, start time, duration,
  whether it is suspended by use or overheat.
- **Economy program** (read only): start time, duration, whether it is enabled
  and whether it is running now.
- **Narrower thermostat range** (optional, in the options): a lowest and highest
  target temperature inside the spa's own limits.
- **A dashboard card** with a 3D spa (see below), loaded by the integration.
- **Safety:** installer registers (power supply, breakers, outputs, dealer
  lock) are never offered as writable entities; the new sensors only read.
- **Diagnostics** for bug reports, without IP address or spa identifiers.

## Installation

The card is part of the integration: installing the integration installs the
card, there is nothing else to download.

### One click (My Home Assistant)

On any version (Marketplace on Home Assistant 2026.11 or later, or
[HACS](https://hacs.xyz)), this button opens your Home Assistant on the page of
this repository, ready to download (it asks for the address of your Home
Assistant the first time):

[![Open your Home Assistant instance and open this repository in HACS.](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=giannisigalotti&repository=ha-intouch2-spa&category=integration)

Press **Download**, then restart Home Assistant. After the restart this second
button starts the setup:

[![Open your Home Assistant instance and start setting up the integration.](https://my.home-assistant.io/badges/config_flow_start.svg)](https://my.home-assistant.io/redirect/config_flow_start/?domain=intouch2_spa)

### Marketplace, by hand (Home Assistant 2026.11 or later)

1. *Settings → Marketplace*. On the first visit, read and accept the warning.
2. *Add from link*, *GitHub link*
   `https://github.com/giannisigalotti/ha-intouch2-spa`, then *Add*. If asked,
   choose *Integration* as *Type*.
3. Open **in.touch2 Spa**, select *Install* and restart Home Assistant.

### HACS, by hand (Home Assistant 2026.10 or earlier, custom repository)

1. HACS → ⋮ → *Custom repositories* → add
   `https://github.com/giannisigalotti/ha-intouch2-spa`, category
   *Integration*.
2. Download **in.touch2 Spa** and restart Home Assistant.

### Manual, from a local copy

1. Download the latest release from the
   [Releases page](https://github.com/giannisigalotti/ha-intouch2-spa/releases)
   (Source code, zip) and unpack it on your computer.
2. Copy the folder `custom_components/intouch2_spa` into the
   `custom_components` folder of your Home Assistant configuration (the one with
   `configuration.yaml`). Use the Samba or SSH add-on, or the File editor. If
   the `custom_components` folder does not exist, create it.
3. Restart Home Assistant.

To update by hand, replace the whole `intouch2_spa` folder with the new one and
restart.

### Add the card to a dashboard

After the restart, open a dashboard → *Edit* → *Add card* → **in.touch2 Spa**,
and choose the spa and its model. If the card is not in the list, reload the
page (in the companion app: Settings → Companion app → Debugging → Reset
frontend cache). All options are in [the card guide](docs/card.md).

## Setup

Settings → Devices & services → *Add integration* → **in.touch2 Spa**. Enter
the IP address of the in.touch2 module (give it a fixed address on your
router): the integration finds the spa there. If more than one spa answers,
you choose which one.

Options (⋮ → *Configure*): ping sensor, lowest/highest target temperature.

## Moving from the gecko integration

The two integrations cannot talk to the same spa at the same time from one
Home Assistant: the in.touch2 module mixes up the two connections. This
integration can instead **take over** the gecko entities, keeping entity ids,
names, icons, areas and history, so dashboards and automations keep working.

1. Make a backup of Home Assistant.
2. Add this integration for the same spa (see *Setup*).
3. Disable the gecko entry: Settings → Devices & services → Gecko → ⋮ →
   *Disable*.
4. Open the options of this integration and choose *Take over the entities of
   the Gecko integration*, then confirm.

Entities this integration had created for the same things are removed; its
other entities are renamed after the device name and get its area, both taken
from the gecko device. The gecko entry stays disabled and can be deleted.

## Dashboard card

The integration serves the card `custom:intouch2-spa-card` and loads it in
the frontend: there is nothing else to install. It is in the card picker as
**in.touch2 Spa**, with a visual editor.

- **3D spa** drawn in code (no photos), which you can turn with a finger. The
  spa light shows its real state and colour, the water bubbles with the pump
  speed, steam rises while heating.
- Only **Wellis** tubs are drawn in 3D (that is the spa of the author); the
  integration itself and every control work with any spa that uses an
  in.touch2 module, whatever the brand.
- The **model** is chosen in the card settings, never guessed from the board:
  36 Wellis models plus a generic round tub (sizes and seat counts from the
  manufacturer's pages, seat order approximate). Also the
  **cladding colour**, the **floor** (stone, wooden deck, light tiles, lawn,
  concrete) and the **surroundings** (garden in the evening, indoor room).
- **Control panel:** temperature with − / +, heating, errors, WaterCare,
  pumps, light, eco, standby, keypad, filtration program and reminders.
- **Sections and command tiles** can be switched off and put in any order;
  any entity can be added as a tile.
- **Compact panel:** a button switches between the full panel and a compact
  one (temperature, − / + and command icons, with or without the drawing);
  each device remembers the choice.
- **Light on phones:** the 3D code (three.js, about 130 KB compressed) is
  downloaded only when the drawing is shown; the drawing slows down when
  nothing moves and stops when it is off screen.

![Some of the 36 Wellis models, seen from above](docs/img/models.png)

![Tiled room with teak cladding](docs/img/card-room-teak.png)

The full guide, with pictures and every option, is in
[docs/card.md](docs/card.md).

```yaml
type: custom:intouch2-spa-card
device: <device id of the spa>   # optional with a single spa
title: Spa                       # optional
model: mars                      # see docs/card.md for the list of models
cladding: anthracite             # anthracite, brown, ash_grey, teak, black, ice_white or #rrggbb
floor: stone                     # stone, deck, tiles, grass, concrete
backdrop: evening                # evening or room
light_color: [46, 155, 255]      # spa lights in the drawing, when the light has no colour
mode: full                       # full or compact, when first opened
collapsible: true                # button to switch full / compact
compact_view: true               # 3D drawing also in the compact panel
sections: [view, temperature, watercare, controls, filtration, reminders]
controls:                        # built-in tiles and any entity, in order
  - pumps
  - light
  - eco
  - standby
  - keypad
  - backlight
  - entity: switch.garden_lights
    name: Garden
    icon: mdi:string-lights
controls_columns: 3
entities:                        # optional: only to override what the card finds
  light: light.my_spa_light
```

If the card is not found right after an update, reload the page (in the
companion app: Settings → Companion app → Debugging → Reset frontend cache).

## Notes

- Not affiliated with Gecko Alliance or Wellis. "in.touch2" is a product of
  Gecko Alliance; spa model names belong to their makers.
- geckolib's protocol support was worked out by its author by observation:
  this integration does not write anything to the spa beyond what the gecko
  integration already does.

## Development

```bash
python3 -m venv .venv-ha
.venv-ha/bin/pip install -r requirements_test.txt ruff
.venv-ha/bin/python -m pytest -q
.venv-ha/bin/ruff check . && .venv-ha/bin/ruff format --check .
```

The tests run the integration against geckolib's spa simulator (real UDP
protocol on 127.0.0.1, with the recording of an inYJ board in
`tests/snapshots`). With a clone of `gecko-home-assistant` next to the code,
`tests/test_parity.py` and `tests/test_migrate.py` also run the original
integration on the same simulated spa: same entities and states, and the
takeover of its entities.

`tools/` rebuilds the register table of a board from the geckolib packs, e.g.
`docs/registri_inyj_v40.md`.

The card lives in `card/` and is built into the integration (the build is
committed and checked by CI):

```bash
cd card && npm ci && npm run build
```

`card/dev/index.html` runs the built card against a fake Home Assistant
(serve the repository with `python3 -m http.server` and open it).

## More integrations
Other Home Assistant integrations by the same author are listed on the [GitHub profile](https://github.com/giannisigalotti).

## Licence

MIT, see [LICENSE](LICENSE). geckolib, a dependency installed by Home
Assistant, is GPL-3.0; so is the test recording in `tests/snapshots`.
