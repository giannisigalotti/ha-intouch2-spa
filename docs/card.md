# in.touch2 Spa card

A card for the Home Assistant dashboard: a 3D drawing of the spa you can turn
with a finger, with the controls of the spa next to it. It comes with the
integration, so there is nothing else to install.

![Compact panel](img/card-compact.png)

## Add the card

- **From the card picker:** *Add card* → **in.touch2 Spa**. The editor has a
  field for every option below.
- **In YAML:** `type: custom:intouch2-spa-card`. With a single spa nothing
  else is needed; with several, set `device` to the device of the spa.

If the card does not show up right after an update, reload the page (in the
companion app: Settings → Companion app → Debugging → Reset frontend cache).

## What the drawing shows

- The **light** of the spa, with its real state and colour. If the light in
  Home Assistant has no colour, set `light_color`.
- **Bubbles** that grow with the speed of the pumps, **foam** when a pump is on
  high, **steam** while the spa is heating.
- The round button under the rotate one opens a row of colours for the lights in
  the drawing; each device remembers its choice. It changes only the drawing,
  not the real light (most spas have an on/off light), and it is hidden when the
  light in Home Assistant has a colour of its own.
- Drag to turn the tub, pinch to zoom. The drawing moves slowly when nothing
  happens and stops when it is off screen.

## Full panel and compact panel

![Full panel](img/card-full.png)

The button at the top right switches between the **full** panel (above) and
the **compact** one (at the top of this page): temperature with − / +, and a
row of icons for the commands. Each device remembers its choice.

| Option | Effect |
|:--|:--|
| `mode: full` / `compact` | how the card opens the first time |
| `collapsible: false` | hide the switch button |
| `compact_view: false` | no drawing in the compact panel |

## Choose your model

Pick the model of your spa with `model:`. It is a choice in the card, never
guessed from the board, because the board does not say which tub it is in.

![Some models](img/models.png)

| Model | `model:` | Size (m) | Loungers | Seats |
|:--|:--|:--|--:|--:|
| Atlas Life | `atlas_life` | 2.16 × 2.16 | 1 | 5 |
| Budapest Life | `budapest_life` | 2.0 × 2.0 | 2 | 3 |
| Callisto P&P | `callisto` | 2.0 × 2.0 | 2 | 3 |
| Castor P&P | `castor` | 2.0 × 2.0 | 1 | 5 |
| Cordoba | `cordoba` | 2.18 × 2.18 | 1 | 5 |
| Elbrus Life | `elbrus_life` | 2.36 × 2.36 | 0 | 7 |
| Everest Life | `everest_life` | 2.36 × 2.36 | 2 | 3 |
| Firenze Life | `firenze_life` | 2.13 × 1.6 | 2 | 1 |
| Hercules | `hercules` | 2.16 × 2.16 | 1 | 5 |
| Houston | `houston` | 2.16 × 2.16 | 0 | 7 |
| Jupiter | `jupiter` | 2.0 × 2.0 | 1 | 5 |
| Kilimanjaro Life | `kilimanjaro` | 2.36 × 2.36 | 1 | 5 |
| Lima Life | `lima_life` | 2.18 × 2.18 | 0 | 7 |
| Lugano Life | `lugano_life` | 2.31 × 2.31 | 1 | 5 |
| Makalu Life | `makalu_life` | 2.15 × 2.15 | 2 | 3 |
| Makalu Life Essential | `makalu_life_essential` | 2.36 × 2.36 | 2 | 3 |
| Malaga Life | `malaga_life` | 2.18 × 2.18 | 1 | 5 |
| Mandala Life | `mandala_life` | 2.16 × 2.16 | 0 | 7 |
| Manhattan Life | `manhattan_life` | 2.01 × 1.53 | 1 | 2 |
| Marbella | `marbella` | 1.91 × 1.8 | 0 | 4 |
| Milano | `milano` | 2.16 × 1.91 | 1 | 4 |
| Mont Blanc | `mont_blanc` | 2.31 × 2.31 | 0 | 7 |
| Monte Rosa | `monte_rosa` | 2.31 × 2.31 | 1 | 5 |
| Olympus Life | `olympus` | 3.56 × 2.31 | 2 | 7 |
| Oslo | `oslo` | 2.01 × 1.5 | 2 | 1 |
| Palermo Life | `palermo_life` | 2.18 × 2.18 | 2 | 3 |
| Pluto | `pluto` | 2.0 × 2.0 | 2 | 3 |
| Porto | `porto` | 1.9 × 1.8 | 0 | 4 |
| Prague Life | `prague_life` | 2.01 × 2.01 | 1 | 5 |
| Rental Escape | `rental_escape` | 2.18 × 2.18 | 0 | 7 |
| Sevilla P&P | `sevilla` | 2.0 × 2.0 | 1 | 5 |
| Teide Life | `teide_life` | 2.16 × 1.6 | 1 | 2 |
| Valencia | `valencia` | 2.18 × 2.18 | 0 | 7 |
| Venus | `venus` | 2.15 × 2.15 | 1 | 5 |
| Vienna Life | `vienna_life` | 2.31 × 2.31 | 0 | 7 |
| Wellis Mars | `mars` | 2.13 × 1.6 | 2 | 1 |

**How accurate is it?** For 17 models (Mars, Everest, Kilimanjaro, Elbrus, Atlas,
Mandala, Teide, Prague, Malaga, Lima, Manhattan, Vienna, Lugano, Mont Blanc,
Monte Rosa, Houston, Hercules) the position of every seat was read from the
top view in the manufacturer's catalogue or product page, and the jets (and the bubbles that
rise from them) are drawn in front of each seat. The Mars has its 37 jets placed one by one; for the other models the jets are
grouped per seat, and where the manufacturer prints the number of jets the
drawing has that many. Sizes, number of loungers and number of upright seats of every model
come from the product pages of the manufacturer, read in December 2026
(versions that differ only in finish, such as Premium, Deluxe or Essential,
share one entry). For the other models the **order of the seats** is not taken from any plan: the
loungers are drawn against the back wall and the other seats are spread
around the walls. Treat it as a faithful size and seat count, not as a
floor plan. The drawings are original; no photos or drawings of the
manufacturer are used. `round` is a generic round tub with six seats.

Wellis and the model names belong to their owner. They are used here only to
tell which spa is drawn; this project is not affiliated with Wellis or Gecko.
Other Wellis models, and other brands that use in.touch2, are not included:
open an issue with the real size and seats if you need one.

## Colours, floor and surroundings

![Wooden deck, brown cladding](img/card-deck-brown.png)

- `cladding:` `anthracite`, `brown`, `ash_grey`, `teak`, `black`, `ice_white`,
  or any `#rrggbb`.
- `floor:` `stone`, `deck` (wooden deck), `tiles`, `parquet`, `marble`, `slate`,
  `terracotta`, `pebbles`, `grass`, `concrete`.
- `backdrop:` `evening` (garden at dusk, with plants) or `room` (tiled indoor
  room with a window).
- `wall:` finish of the indoor walls, room only: `tiles`, `plaster`, `wood`,
  `stone`. `wall_color:` `white`, `cream`, `grey`, `sage`, `blue`,
  `terracotta`, `anthracite`, or any `#rrggbb`.

![Tiled room, teak cladding](img/card-room-teak.png)

## Sections and command tiles

The card has six **sections**, in this order by default:
`view`, `temperature`, `watercare`, `controls`, `filtration`, `reminders`.
List only the ones you want, in the order you want:

```yaml
sections: [view, temperature, controls]
```

The **controls** are tiles: `pumps`, `light`, `eco`, `standby`, `keypad`,
`backlight`. Any entity can be added as a tile, with its own name and icon:

```yaml
controls:
  - pumps
  - light
  - entity: switch.garden_lights
    name: Garden
    icon: mdi:string-lights
controls_columns: 3
```

Both lists can also be changed in the editor, with check boxes and arrows.
Keypad and backlight open the details of the entity instead of writing to the
spa.

## When the card does not find an entity

The card finds the entities of the spa by the integration's own identifiers,
not by their name, so renaming them is fine. If one is still missing, say
which entity to use:

```yaml
entities:
  light: light.my_spa_light
  standby: switch.my_spa_standby
```

Roles: `climate`, `heater`, `light`, `pumps`, `standby`, `eco`, `lock`,
`backlight`, `errors`, `reminders`, `filtration_cycles`, `filtration_start`,
`filtration_duration`.

## All options

```yaml
type: custom:intouch2-spa-card
device: <device id of the spa>   # optional with a single spa
title: Spa
model: mars
cladding: anthracite
floor: stone
backdrop: evening
wall: tiles                      # room only
wall_color: cream                # room only
light_color: [46, 155, 255]      # colour of the LEDs when the light has none
mode: full                       # full or compact
collapsible: true
compact_view: true
sections: [view, temperature, watercare, controls, filtration, reminders]
controls: [pumps, light, eco, standby, keypad, backlight]
controls_columns: 3
entities: {}                     # only to override what the card finds
```
