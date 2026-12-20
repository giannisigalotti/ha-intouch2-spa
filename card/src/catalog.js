// What the user can choose for the drawing. Kept apart from the 3D code, so
// the card and its editor load without three.js.

export const MODEL_KEYS = ["mars", "kilimanjaro", "olympus", "venus", "round"];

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
