// Seat layouts of the Wellis tubs, read by eye from the top views of the
// manufacturer's catalogue (nothing is copied from it: only the position of
// each seat, noted here in a few numbers). Loaded with the 3D code only.
//
// Each seat: [kind, wall, along]
//   kind  "L" lounger (head against the wall) or "U" upright seat
//   wall  b back, r right, f front, l left; corners bl, br, fl, fr
//   along position on the wall, -1..1: left to right on b and f,
//         back to front on l and r (ignored for corners)
// The tub is seen from above with the back at the top. Seats and jets are
// placed from here; where a model is not listed, seats are spread around
// the walls (autoSpec in spa-scene.js).
export const LAYOUTS = {
  // Mars P&P (wellis.it): loungers head to head on the short back wall, one seat at the other end.
  mars: [["L", "b", -0.9], ["L", "b", 0.9], ["U", "f", -0.45]],
  everest_life: [["U", "b", -0.05], ["U", "r", -0.55], ["U", "l", -0.05], ["L", "f", -0.45], ["L", "fr"]],
  kilimanjaro: [["U", "b", -0.2], ["U", "r", -0.5], ["U", "l", 0], ["U", "r", 0.2], ["U", "fl"], ["L", "fr"]],
  elbrus_life: [["U", "bl"], ["U", "br"], ["U", "fl"], ["U", "fr"], ["U", "b", 0], ["U", "r", 0], ["U", "f", 0]],
  atlas_life: [["U", "b", -0.55], ["U", "br"], ["U", "r", 0.1], ["U", "fr"], ["U", "f", 0], ["L", "f", -0.6]],
  mandala_life: [["U", "bl"], ["U", "br"], ["U", "fl"], ["U", "fr"], ["U", "b", 0], ["U", "f", 0], ["U", "l", 0]],
  // Long side drawn horizontally: the catalogue shows it upright, turned here.
  teide_life: [["U", "r", -0.4], ["U", "l", -0.4], ["L", "l", 0.45]],
  manhattan_life: [["U", "r", -0.4], ["U", "l", -0.4], ["L", "l", 0.45]],
  prague_life: [["U", "b", -0.55], ["U", "br"], ["U", "r", 0], ["U", "fr"], ["U", "f", 0.05], ["L", "fl"]],
  malaga_life: [["U", "bl"], ["U", "br"], ["U", "l", 0], ["U", "r", 0], ["U", "f", 0], ["L", "l", 0.6]],
  lima_life: [["U", "bl"], ["U", "br"], ["U", "fl"], ["U", "fr"], ["U", "l", 0], ["U", "r", 0], ["U", "f", 0]],
  vienna_life: [["U", "bl"], ["U", "br"], ["U", "fl"], ["U", "fr"], ["U", "b", 0], ["U", "r", 0], ["U", "f", 0]],
  lugano_life: [["U", "b", 0.05], ["U", "br"], ["U", "r", 0], ["U", "fr"], ["U", "f", 0], ["L", "b", -0.58]],
  mont_blanc: [["U", "bl"], ["U", "br"], ["U", "fl"], ["U", "fr"], ["U", "l", 0], ["U", "r", 0], ["U", "b", 0]],
  monte_rosa: [["U", "b", -0.6], ["U", "br"], ["U", "r", 0], ["U", "fr"], ["U", "f", 0.1], ["L", "f", -0.6]],
  houston: [["U", "bl"], ["U", "br"], ["U", "fl"], ["U", "fr"], ["U", "b", 0], ["U", "r", 0], ["U", "f", 0]],
  hercules: [["U", "bl"], ["U", "b", 0], ["U", "br"], ["U", "l", 0.1], ["U", "r", 0], ["L", "r", 0.65]],
};

// Individual jets, as [u, v] in -1..1 across the tub (u: left to right, v:
// back to front), read from the product picture. A model listed here gets
// exactly these jets (and bubbles from them); the others get a few per seat.
export const JETS = {
  // Mars P&P: 37 jets, as on its product page.
  mars: [[0.59,0.53],[0.4,0.54],[0.57,0.31],[0.37,0.31],[0.57,0.18],[0.35,0.18],[0.54,-0.07],[0.34,-0.06],[-0.37,0.62],[-0.57,0.61],[-0.34,0.48],[-0.56,0.47],[-0.34,0.26],[-0.56,0.25],[-0.34,0.14],[-0.56,0.13],[-0.32,-0.02],[-0.53,-0.02],[0.14,0.8],[-0.1,0.8],[0.12,0.76],[-0.09,0.76],[0.49,-0.5],[0.29,-0.5],[0.52,-0.6],[0.28,-0.59],[0.55,-0.69],[0.24,-0.67],[-0.29,-0.42],[-0.47,-0.43],[-0.28,-0.52],[-0.49,-0.53],[-0.21,-0.59],[-0.56,-0.61],[-0.39,-0.65],[-0.22,-0.67],[-0.57,-0.68]],
};

// Total number of jets printed by the manufacturer (product pages and
// catalogue). Where known, the seats share this total instead of a fixed few.
export const JET_TOTALS = {
  mars: 37, everest_life: 68, kilimanjaro: 59, elbrus_life: 61, atlas_life: 43, mandala_life: 46, teide_life: 32,
  prague_life: 50, malaga_life: 40, lima_life: 40, manhattan_life: 30, vienna_life: 62, lugano_life: 52,
  monte_rosa: 64, mont_blanc: 78, houston: 66, hercules: 45, milano: 36, oslo: 30, rental_escape: 44,
  olympus: 88, marbella: 30,
};
