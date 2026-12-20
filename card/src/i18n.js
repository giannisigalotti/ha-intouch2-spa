// Card texts. The language follows the user's Home Assistant profile.

const TEXT = {
  en: {
    target: "Set", heating: "Heating", heating_on: "On", heating_off: "Idle",
    errors: "Errors", no_errors: "None", light: "Light", pump: "Pump", eco: "Eco",
    standby: "Standby", keypad: "Keypad", backlight: "Backlight", rotate: "Rotate", expand: "Full panel", collapse: "Compact panel",
    off: "Off", low: "Low", high: "High", filtration: "Filtration",
    filtration_value: (n, h, s) => `${n} × ${h} from ${s}`, due_in: (d) => (d <= 0 ? "now" : d === 1 ? "in 1 day" : `in ${d} days`),
    no_spa: "No in.touch2 spa found. Choose the device in the card settings.",
    unavailable: "The spa is not answering",
    watercare: {},
    reminders: {},
    mode: "Panel when opened", mode_full: "Full", mode_compact: "Compact", collapsible: "Button to switch full / compact",
    controls_columns: "Columns of command tiles",
    sections: "Sections", sections_hint: "Tick to show, arrows to change the order.",
    controls: "Commands", controls_hint: "Tick to show, arrows to change the order. Any entity can be added.",
    add_entity: "Add an entity",
    section_names: { view: "3D drawing", temperature: "Temperature", watercare: "WaterCare", controls: "Commands", filtration: "Filtration", reminders: "Reminders" },
    control_names: { pumps: "Pumps", light: "Light", eco: "Eco", standby: "Standby", keypad: "Keypad lock", backlight: "Keypad backlight" },
    floor: "Floor", backdrop: "Surroundings",
    floors: { stone: "Stone slabs", deck: "Wooden deck", tiles: "Light tiles", grass: "Lawn", concrete: "Concrete" },
    backdrops: { evening: "Garden in the evening", room: "Indoor room" },
    model: "Model", cladding: "Cladding colour", light_color: "Colour of the spa lights in the drawing (used when the light in Home Assistant has no colour)", compact_view: "Show the 3D drawing in the compact panel",
    device: "Spa", title: "Title (optional)", show_filtration: "Show filtration", show_reminders: "Show reminders",
    models: { mars: "Wellis Mars", kilimanjaro: "Kilimanjaro Life", olympus: "Olympus Life", venus: "Venus", round: "Round" },
    claddings: { anthracite: "Anthracite", brown: "Brown", ash_grey: "Ash grey", teak: "Teak", black: "Black", ice_white: "Ice white" },
  },
  it: {
    target: "Impostata", heating: "Riscalda", heating_on: "In corso", heating_off: "Fermo",
    errors: "Errori", no_errors: "Nessuno", light: "Luce", pump: "Pompa", eco: "Eco",
    standby: "Standby", keypad: "Tastiera", backlight: "Retroill.", rotate: "Gira", expand: "Pannello intero", collapse: "Pannello compatto",
    off: "Spenta", low: "Bassa", high: "Alta", filtration: "Filtrazione",
    filtration_value: (n, h, s) => `${n} × ${h} dalle ${s}`, due_in: (d) => (d <= 0 ? "adesso" : d === 1 ? "domani" : `tra ${d} giorni`),
    no_spa: "Nessuna spa in.touch2 trovata. Scegli il dispositivo nelle impostazioni della card.",
    unavailable: "La spa non risponde",
    reminders: { "Rinse filter": "Sciacquare filtro", "Clean filter": "Pulire filtro", "Change water": "Cambio acqua", "Check Spa": "Controllo spa", "Change Ozonator": "Cambio ozonatore", "Change Vision cartridge": "Cambio cartuccia Vision" },
    watercare: { "Away From Home": "Fuori casa", Standard: "Standard", "Energy Saving": "Risparmio", "Super Energy Saving": "Super risparmio", Weekender: "Weekend" },
    mode: "Pannello all'apertura", mode_full: "Intero", mode_compact: "Compatto", collapsible: "Tasto per passare da intero a compatto",
    controls_columns: "Colonne dei comandi",
    sections: "Sezioni", sections_hint: "Spunta per mostrare, frecce per cambiare l'ordine.",
    controls: "Comandi", controls_hint: "Spunta per mostrare, frecce per cambiare l'ordine. Si può aggiungere qualsiasi entità.",
    add_entity: "Aggiungi un'entità",
    section_names: { view: "Disegno 3D", temperature: "Temperatura", watercare: "WaterCare", controls: "Comandi", filtration: "Filtrazione", reminders: "Promemoria" },
    control_names: { pumps: "Pompe", light: "Luce", eco: "Eco", standby: "Standby", keypad: "Blocco tastiera", backlight: "Retroilluminazione tastiera" },
    floor: "Pavimento", backdrop: "Ambiente",
    floors: { stone: "Lastre di pietra", deck: "Pedana in legno", tiles: "Piastrelle chiare", grass: "Prato", concrete: "Cemento" },
    backdrops: { evening: "Giardino di sera", room: "Stanza interna" },
    model: "Modello", cladding: "Colore della fiancata", light_color: "Colore delle luci della spa nel disegno (usato se la luce in Home Assistant non ha colori)", compact_view: "Disegno 3D anche nel pannello compatto",
    device: "Spa", title: "Titolo (facoltativo)", show_filtration: "Mostra la filtrazione", show_reminders: "Mostra i promemoria",
    models: { mars: "Wellis Mars", kilimanjaro: "Kilimanjaro Life", olympus: "Olympus Life", venus: "Venus", round: "Rotonda" },
    claddings: { anthracite: "Antracite", brown: "Marrone", ash_grey: "Grigio cenere", teak: "Teak", black: "Nero", ice_white: "Bianco ghiaccio" },
  },
};

export function texts(hass) {
  const lang = (hass?.locale?.language || hass?.language || "en").slice(0, 2);
  return TEXT[lang] || TEXT.en;
}
