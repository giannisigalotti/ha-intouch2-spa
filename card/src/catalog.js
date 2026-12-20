// What the user can choose for the drawing. Kept apart from the 3D code, so
// the card and its editor load without three.js.

import { AUTO_MODELS, HAND_MODELS } from "./models-data.js";

// Names of the models, and their keys in the order of the editor: Mars (the
// default) first, then the others by name, the generic round tub last.
export const MODEL_NAMES = { ...HAND_MODELS, ...Object.fromEntries(Object.entries(AUTO_MODELS).map(([k, v]) => [k, v[0]])) };
export const MODEL_KEYS = [
  "mars",
  ...Object.keys(MODEL_NAMES).filter((k) => k !== "mars").sort((a, b) => MODEL_NAMES[a].localeCompare(MODEL_NAMES[b])),
  "round",
];

export const CLADDING = {
  anthracite: "#55575a",
  brown: "#6b4a35",
  ash_grey: "#9b9892",
  teak: "#9a6a42",
  black: "#2c2c2c",
  ice_white: "#e4e2dc",
};

// Floors and backdrops of the drawing.
export const FLOORS = ["stone", "deck", "tiles", "grass", "concrete"];
export const BACKDROPS = ["evening", "room"];

// Card sections, in their default order.
export const SECTIONS = ["view", "temperature", "watercare", "controls", "filtration", "reminders"];

// Built-in command tiles, in their default order. Any entity can be added too.
export const CONTROLS = ["pumps", "light", "eco", "standby", "keypad", "backlight"];
