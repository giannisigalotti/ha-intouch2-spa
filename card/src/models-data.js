// Wellis hot tubs the drawing can show. Plain data, no three.js, so the card
// and its editor can list them without loading the 3D code.
//
// Sizes (metres, long side first), loungers and upright seats come from the
// product pages of the manufacturer (wellis.com and wellisspa.com, read in
// December 2026); where a page prints inches they were converted. The tubs
// are drawn as a square or rectangle with rounded corners, with the seats
// spread around the walls: the order of the seats is NOT taken from any
// drawing, so it is only an approximation. Versions of one model that differ
// only in finish (Premium / Deluxe / Essential) or in the way they are
// installed (P&P / PRO, as Milano and Oslo) share a size and seats.
//
//   key: [name, long side, short side, loungers, upright seats]
export const AUTO_MODELS = {
  marbella: ["Marbella", 1.905, 1.803, 0, 4],
  mont_blanc: ["Mont Blanc", 2.311, 2.311, 0, 7],
  monte_rosa: ["Monte Rosa", 2.311, 2.311, 1, 5],
  lugano_life: ["Lugano Life", 2.311, 2.311, 1, 5],
  vienna_life: ["Vienna Life", 2.311, 2.311, 0, 7],
  malaga_life: ["Malaga Life", 2.184, 2.184, 1, 5],
  lima_life: ["Lima Life", 2.184, 2.184, 0, 7],
  prague_life: ["Prague Life", 2.007, 2.007, 1, 5],
  hercules: ["Hercules", 2.159, 2.159, 1, 5],
  everest_life: ["Everest Life", 2.362, 2.362, 2, 3],
  elbrus_life: ["Elbrus Life", 2.362, 2.362, 0, 7],
  atlas_life: ["Atlas Life", 2.159, 2.159, 1, 5],
  mandala_life: ["Mandala Life", 2.159, 2.159, 0, 7],
  teide_life: ["Teide Life", 2.159, 1.6, 1, 2],
  pluto: ["Pluto", 2.0, 2.0, 2, 3],
  jupiter: ["Jupiter", 2.0, 2.0, 1, 5],
  makalu_life: ["Makalu Life", 2.15, 2.15, 2, 3],
  makalu_life_essential: ["Makalu Life Essential", 2.36, 2.36, 2, 3],
  palermo_life: ["Palermo Life", 2.18, 2.18, 2, 3],
  budapest_life: ["Budapest Life", 2.0, 2.0, 2, 3],
  firenze_life: ["Firenze Life", 2.13, 1.6, 2, 1],
  porto: ["Porto", 1.9, 1.8, 0, 4],
  cordoba: ["Cordoba", 2.18, 2.18, 1, 5],
  valencia: ["Valencia", 2.18, 2.18, 0, 7],
  callisto: ["Callisto P&P", 2.0, 2.0, 2, 3],
  castor: ["Castor P&P", 2.0, 2.0, 1, 5],
  sevilla: ["Sevilla P&P", 2.0, 2.0, 1, 5],
  manhattan_life: ["Manhattan Life", 2.01, 1.53, 1, 2],
  houston: ["Houston", 2.159, 2.159, 0, 7],
  milano: ["Milano", 2.159, 1.905, 1, 4],
  oslo: ["Oslo", 2.007, 1.499, 2, 1],
  rental_escape: ["Rental Escape", 2.184, 2.184, 0, 7],
};

// Models with a hand-made seat layout (in spa-scene.js).
export const HAND_MODELS = {
  mars: "Wellis Mars",
  kilimanjaro: "Kilimanjaro Life",
  olympus: "Olympus Life",
  venus: "Venus",
};
