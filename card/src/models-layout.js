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
