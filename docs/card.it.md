# Card in.touch2 Spa

Una card per la dashboard di Home Assistant: un disegno 3D della spa che puoi
girare con un dito, con accanto i comandi della spa. Arriva insieme
all'integrazione, quindi non c'è altro da installare.

![Pannello compatto](img/card-compact.png)

## Aggiungere la card

- **Dal selettore delle card:** *Aggiungi card* → **in.touch2 Spa**. L'editor
  ha un campo per ogni opzione qui sotto.
- **In YAML:** `type: custom:intouch2-spa-card`. Con una sola spa non serve
  altro; con più spa, imposta `device` col dispositivo della spa.

Se la card non compare subito dopo un aggiornamento, ricarica la pagina (nell'app
companion: Impostazioni → App companion → Debug → Reimposta la cache del
frontend).

## Cosa mostra il disegno

- La **luce** della spa, con stato e colore reali. Se la luce in Home
  Assistant non ha colore, imposta `light_color`.
- Le **bolle** crescono con la velocità delle pompe, la **schiuma** compare
  con una pompa al massimo, il **vapore** sale mentre la spa scalda.
- Il tasto rotondo sotto quello della rotazione apre una riga di colori per le
  luci nel disegno; ogni dispositivo ricorda la scelta. Cambia solo il disegno,
  non la luce vera (la maggior parte delle spa ha una luce accesa/spenta), e
  sparisce se la luce in Home Assistant ha un colore suo.
- Trascina per girare la vasca, pizzica per ingrandire. Il disegno rallenta
  quando non succede nulla e si ferma quando è fuori schermo.

## Pannello intero e pannello compatto

![Pannello intero](img/card-full.png)

Il tasto in alto a destra passa dal pannello **intero** (qui sopra) a quello
**compatto** (in cima a questa pagina): temperatura con − / + e una riga di
icone per i comandi. Ogni dispositivo ricorda la scelta.

| Opzione | Effetto |
|:--|:--|
| `mode: full` / `compact` | come si apre la card la prima volta |
| `collapsible: false` | nasconde il tasto di passaggio |
| `compact_view: false` | niente disegno nel pannello compatto |

## Scegliere il modello

Scegli il modello della tua spa con `model:`. È una scelta nella card, mai
ricavata dalla scheda, perché la scheda non dice in che vasca si trova.

![Alcuni modelli](img/models.png)

| Modello | `model:` | Misure (m) | Lettini | Sedute |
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

**Quanto è fedele?** Per 17 modelli (Mars, Everest, Kilimanjaro, Elbrus, Atlas,
Mandala, Teide, Prague, Malaga, Lima, Manhattan, Vienna, Lugano, Mont Blanc,
Monte Rosa, Houston, Hercules) la posizione di ogni posto è letta dalla vista
dall'alto del catalogo o della scheda prodotto del costruttore, e i getti (con le bolle che ne escono)
sono disegnati davanti a ogni seduta. La Mars ha i suoi 37 getti messi uno a uno; per gli altri modelli i getti
sono raggruppati per seduta e, dove il costruttore indica il numero di getti,
il disegno ne ha altrettanti. Misure, numero di lettini e di sedute vengono dalle
schede prodotto del costruttore, lette a dicembre 2026 (le versioni che
differiscono solo per la finitura, come Premium, Deluxe o Essential, hanno
una sola voce). Per gli altri modelli l'**ordine dei posti** non è preso da nessuna pianta: i lettini
sono disegnati contro la parete di fondo e le altre sedute sono distribuite
lungo le pareti. Fidati di misure e numero di posti, non della pianta. I
disegni sono originali: nessuna foto né disegno del costruttore. `round` è
una vasca rotonda generica a sei posti.

Wellis e i nomi dei modelli appartengono al loro proprietario e qui servono
solo a dire quale spa è disegnata; il progetto non è affiliato a Wellis né a
Gecko. Mancano gli altri modelli Wellis e le altre marche con in.touch2: apri una
segnalazione con misure e posti reali se te ne serve uno.

## Colori, pavimento e ambiente

![Pedana di legno, fiancata marrone](img/card-deck-brown.png)

- `cladding:` `anthracite`, `brown`, `ash_grey`, `teak`, `black`, `ice_white`,
  oppure un qualsiasi `#rrggbb`.
- `floor:` `stone` (pietra), `deck` (pedana di legno), `tiles` (piastrelle),
  `parquet`, `marble` (marmo), `slate` (ardesia), `terracotta` (cotto),
  `pebbles` (ciottoli), `grass` (prato), `concrete` (cemento).
- `backdrop:` `evening` (giardino al tramonto, con le piante) o `room` (stanza
  piastrellata con finestra).
- `wall:` finitura delle pareti interne, solo nella stanza: `tiles`
  (piastrelle), `plaster` (intonaco), `wood` (legno), `stone` (pietra).
  `wall_color:` `white`, `cream`, `grey`, `sage`, `blue`, `terracotta`,
  `anthracite`, oppure un `#rrggbb`.

![Stanza piastrellata, fiancata teak](img/card-room-teak.png)

## Sezioni e tasti dei comandi

La card ha sei **sezioni**, in quest'ordine di default: `view`, `temperature`,
`watercare`, `controls`, `filtration`, `reminders`. Elenca solo quelle che
vuoi, nell'ordine che vuoi:

```yaml
sections: [view, temperature, controls]
```

I **comandi** sono tasti: `pumps`, `light`, `eco`, `standby`, `keypad`,
`backlight`. Puoi aggiungere qualsiasi entità come tasto, con nome e icona:

```yaml
controls:
  - pumps
  - light
  - entity: switch.luci_giardino
    name: Giardino
    icon: mdi:string-lights
controls_columns: 3
```

Entrambe le liste si cambiano anche dall'editor, con le spunte e le frecce.
Tastiera e retroilluminazione aprono i dettagli dell'entità invece di
scrivere sulla spa.

## Quando la card non trova un'entità

La card trova le entità della spa dagli identificativi dell'integrazione, non
dal nome, quindi puoi rinominarle. Se ne manca una, indica tu quale usare:

```yaml
entities:
  light: light.luce_della_spa
  standby: switch.standby_della_spa
```

Ruoli: `climate`, `heater`, `light`, `pumps`, `standby`, `eco`, `lock`,
`backlight`, `errors`, `reminders`, `filtration_cycles`, `filtration_start`,
`filtration_duration`.

## Tutte le opzioni

```yaml
type: custom:intouch2-spa-card
device: <id del dispositivo della spa>   # facoltativo con una sola spa
title: Spa
model: mars
cladding: anthracite
floor: stone
backdrop: evening
wall: tiles                      # solo stanza
wall_color: cream                # solo stanza
light_color: [46, 155, 255]      # colore dei LED se la luce non ne ha
mode: full                       # full o compact
collapsible: true
compact_view: true
sections: [view, temperature, watercare, controls, filtration, reminders]
controls: [pumps, light, eco, standby, keypad, backlight]
controls_columns: 3
entities: {}                     # solo per correggere ciò che la card trova
```
