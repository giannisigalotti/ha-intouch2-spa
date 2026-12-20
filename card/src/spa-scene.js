// 3D spa for the in.touch2 Spa card: a procedural model (no photos), with
// light colour, bubbles by pump speed and steam while heating.
// Units: metres. Origin: centre of the floor under the spa; y up.
// three is pinned to r147: the lights are tuned for its legacy lighting.
import { JET_TOTALS, JETS, LAYOUTS } from "./models-layout.js";
import { AUTO_MODELS } from "./models-data.js";
import * as THREE from "three";
import { OrbitControls } from "three/examples/jsm/controls/OrbitControls.js";
import { RoomEnvironment } from "three/examples/jsm/environments/RoomEnvironment.js";
import { CLADDING } from "./catalog.js";

const P = Math.PI;

const claddingColor = (c) => CLADDING[c] || (/^#[0-9a-f]{6}$/i.test(c || "") ? c : CLADDING.anthracite);

// ---------- models (chosen in the configuration, never from the board) ----------
// Sizes in metres. step: "front" (Mars) or [x, z, width, depth]; every
// model has the rim wave. Seats: [type, x, z, ry]; ry turns the seat so that its
// back faces the wall (0: back wall, PI: front, PI/2: left, -PI/2: right).
export const MODELS = {
  // Mars P&P: the two loungers have their heads on a short wall, side by side,
  // the single seat is at the opposite end (seats: LAYOUTS.mars).
  mars: { name: "Wellis Mars", note: "2 lettini + 1 seduta · posti dal catalogo", W: 1.6, D: 2.13, openR: 0.2, step: [0, 0.2, 0.3, 0.56], noBackWave: true,
    seats: [], skimmer: [0, "front"] },
  kilimanjaro: { name: "Kilimanjaro Life", note: "1 lettino + 5 sedute", W: 2.36, D: 2.36, openR: 0.3, step: [0, 0, 0.42, 0.42],
    seats: [["lounger", -0.72, -0.35, 0], ["seat", 0.0, -0.73, 0], ["seat", 0.62, -0.73, 0], ["seat", 0.73, 0.08, -P / 2], ["seat", 0.62, 0.73, P], ["seat", 0.0, 0.73, P]], skimmer: [-0.7, "front"] },
  olympus: { name: "Olympus Life", note: "2 lettini + 7 sedute", W: 3.56, D: 2.31, openR: 0.32, step: [0.35, 0, 0.5, 0.42],
    seats: [["lounger", -1.3, -0.35, 0], ["lounger", -0.72, -0.35, 0], ["seat", 0.4, -0.73, 0], ["seat", 1.36, -0.22, -P / 2],
      ["seat", 1.1, 0.73, P], ["seat", 0.5, 0.73, P], ["seat", -0.1, 0.73, P], ["seat", -0.7, 0.73, P], ["seat", -1.3, 0.73, P]], skimmer: [0.95, "back"] },
  venus: { name: "Venus", note: "1 lettino + 5 sedute · disposizione indicativa", W: 2.15, D: 2.15, openR: 0.3, step: [0, 0, 0.42, 0.42],
    seats: [["lounger", 0.68, -0.33, 0], ["seat", 0.0, -0.68, 0], ["seat", -0.6, -0.68, 0], ["seat", -0.68, 0.08, P / 2], ["seat", -0.6, 0.68, P], ["seat", 0.0, 0.68, P]], skimmer: [0.68, "front"] },
  round: { name: "Rotonda", note: "modello generico · 6 sedute", W: 2.1, D: 2.1, round: true, step: [0, 0, 0.4, 0.4],
    seats: [0, 1, 2, 3, 4, 5].map((i) => { const a = (i / 6) * 2 * P + P / 6, r = 0.7; return ["seat", Math.cos(a) * r, Math.sin(a) * r, Math.atan2(-Math.cos(a), -Math.sin(a))]; }), skimmer: [0, "front"] },
};

// Skimmer on a wall, away from the seats.
function pickSkimmer({ seats, W }) {
  const ox = (W - 0.24) / 2;
  for (const side of ["front", "back"]) {
    for (const x of [0, -0.5, 0.5, -0.9, 0.9, -0.25, 0.25]) {
      if (Math.abs(x) > ox - 0.25) continue;
      const near = seats.some(([, sx, sz]) => (side === "front" ? sz > 0.3 : sz < -0.3) && Math.abs(sx - x) < 0.4);
      if (!near) return [x, side];
    }
  }
  return [0, "front"];
}

// Seats from a layout of models-layout.js: wall + position along it.
function layoutSeats(W, D, layout) {
  const RIMW = 0.12, hx = (W - 2 * RIMW) / 2 - 0.3, hz = (D - 2 * RIMW) / 2 - 0.3;
  const CORNER = { bl: [-1, -1, P / 4], br: [1, -1, -P / 4], fl: [-1, 1, 3 * P / 4], fr: [1, 1, -3 * P / 4] };
  return layout.map(([kind, wall, along = 0]) => {
    const type = kind === "L" ? "lounger" : "seat", inward = kind === "L" ? 0.37 : 0;
    if (CORNER[wall]) { const [sx, sz, rot] = CORNER[wall], k = inward / Math.SQRT2 + 0.05; return [type, sx * (hx - k), sz * (hz - k), rot]; }
    if (wall === "b") return [type, along * hx, -hz + inward, 0];
    if (wall === "f") return [type, along * hx, hz - inward, P];
    if (wall === "r") return [type, hx - inward, along * hz, -P / 2];
    return [type, -hx + inward, along * hz, P / 2];
  });
}

// The other Wellis tubs: seats spread around the walls from their size and
// number of loungers and upright seats (models-data.js). The order of the
// seats is an approximation, not read from any drawing.
function autoSpec([name, W, D, loungers, uprights]) {
  const RIMW = 0.12, ox = (W - 2 * RIMW) / 2, oz = (D - 2 * RIMW) / 2, hx = ox - 0.3, hz = oz - 0.3;
  const seats = [];
  let xEnd = -ox;
  for (let i = 0; i < loungers; i++) { const x = -ox + 0.3 + i * 0.58; seats.push(["lounger", x, -oz + 0.67, 0]); xEnd = x + 0.29; }
  // Path along the walls, clockwise from the back: back, right, front, left.
  const start = loungers ? Math.min(xEnd + 0.32, hx) : -hx;
  const endZ = loungers ? Math.min(Math.max(-oz + 1.45, -hz), hz) : -hz;
  const segs = [
    { a: [start, -hz], b: [hx, -hz], rot: 0 },
    { a: [hx, -hz], b: [hx, hz], rot: -P / 2 },
    { a: [hx, hz], b: [-hx, hz], rot: P },
    { a: [-hx, hz], b: [-hx, endZ], rot: P / 2 },
  ].filter((g) => Math.hypot(g.b[0] - g.a[0], g.b[1] - g.a[1]) > 0.01);
  const len = (g) => Math.hypot(g.b[0] - g.a[0], g.b[1] - g.a[1]);
  const total = segs.reduce((n, g) => n + len(g), 0);
  for (let i = 0; i < uprights; i++) {
    let d = ((i + 0.5) * total) / uprights;
    for (const g of segs) {
      if (d <= len(g) + 1e-6) { const t = d / len(g); seats.push(["seat", g.a[0] + (g.b[0] - g.a[0]) * t, g.a[1] + (g.b[1] - g.a[1]) * t, g.rot]); break; }
      d -= len(g);
    }
  }
  const skimmer = pickSkimmer({ seats, W });
  return { name, note: `${loungers ? loungers + (loungers > 1 ? " lettini + " : " lettino + ") : ""}${uprights} sedute · disposizione indicativa`, W, D, openR: 0.3,
    step: Math.min(2 * ox, 2 * oz) >= 1.45 ? [0, 0, 0.42, 0.42] : undefined, seats, skimmer };
}
for (const [key, row] of Object.entries(AUTO_MODELS)) MODELS[key] = autoSpec(row);
for (const [key, layout] of Object.entries(LAYOUTS)) { const m = MODELS[key]; m.seats = layoutSeats(m.W, m.D, layout); m.skimmer = pickSkimmer(m); m.note = m.note.replace("disposizione indicativa", "posti dal catalogo"); }


/**
 * Draw a spa in `host`. Returns an object to change what it shows:
 * setState({light, color, pump: 0|1|2, heat}), setModel(key),
 * setCladding(key or "#rrggbb"), setSpin(bool), dispose().
 */
export function createSpaScene(host, options = {}) {
  THREE.ColorManagement.legacyMode = false;
  const st = { light: false, color: "#2E9BFF", pump: 0, heat: false, spin: true, cladding: "anthracite", ...options.state };
  if (options.cladding) st.cladding = options.cladding;
  st.backdrop = options.backdrop === "room" ? "room" : "evening";
  let disposed = false, visible = true, frame = 0;

  const renderer = new THREE.WebGLRenderer({ antialias: true });
  renderer.setPixelRatio(Math.min(window.devicePixelRatio, 1.5));
  renderer.outputEncoding = THREE.sRGBEncoding;
  renderer.toneMapping = THREE.ACESFilmicToneMapping;
  renderer.toneMappingExposure = 1.15;
  renderer.shadowMap.enabled = true;
  renderer.shadowMap.type = THREE.PCFSoftShadowMap;
  renderer.domElement.style.display = "block";
  renderer.domElement.style.touchAction = "none";
  host.appendChild(renderer.domElement);

  const scene = new THREE.Scene();
  scene.background = new THREE.Color("#12171d");
  scene.fog = new THREE.Fog("#12171d", 6, 14);

  const camera = new THREE.PerspectiveCamera(38, 1, 0.05, 50);
  camera.position.set(2.5, 3.0, 3.1);

  const controls = new OrbitControls(camera, renderer.domElement);
  controls.target.set(0, 0.45, 0);
  controls.enableDamping = true;
  controls.dampingFactor = 0.08;
  controls.maxPolarAngle = Math.PI * 0.47;
  controls.enablePan = false;
  controls.autoRotate = st.spin;
  controls.autoRotateSpeed = 0.8;
  controls.addEventListener("start", () => { st.spin = false; controls.autoRotate = false; options.onSpinChange?.(false); });

  // ---------- textures made on the fly ----------
  function canvasTex(w, h, draw, repeatX = 1, repeatY = 1) {
    const c = document.createElement("canvas"); c.width = w; c.height = h;
    draw(c.getContext("2d"), w, h);
    const t = new THREE.CanvasTexture(c);
    t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(repeatX, repeatY);
    t.encoding = THREE.sRGBEncoding; t.anisotropy = 8;
    return t;
  }
  function rnd(a, b) { return a + Math.random() * (b - a); }

  // Synthetic wood cladding: horizontal planks in neutral grey; the
  // material colour tints it (anthracite, brown, ...). 512 px = 1 m.
  const woodTex = canvasTex(512, 512, (g, w, h) => {
    const plank = 512 / 6.5;
    for (let y = 0; y < h; y += plank) {
      const L = rnd(196, 226);
      g.fillStyle = `rgb(${Math.round(L)},${Math.round(L)},${Math.round(L)})`;
      g.fillRect(0, y, w, plank);
      for (let i = 0; i < 26; i++) {
        const gy = y + rnd(3, plank - 3), s = rnd(-1, 1);
        g.strokeStyle = s > 0 ? `rgba(255,255,255,${rnd(0.05, 0.12)})` : `rgba(0,0,0,${rnd(0.05, 0.14)})`;
        g.lineWidth = rnd(0.6, 2);
        g.beginPath(); g.moveTo(0, gy);
        for (let x = 0; x <= w; x += 32) g.lineTo(x, gy + Math.sin(x / rnd(50, 120) + i) * rnd(0.4, 1.6));
        g.stroke();
      }
      g.fillStyle = "rgba(0,0,0,0.75)"; g.fillRect(0, y, w, 3);
      g.fillStyle = "rgba(255,255,255,0.12)"; g.fillRect(0, y + 3, w, 2);
    }
  });
  const woodBump = woodTex.clone(); woodBump.needsUpdate = true;

  // Soft round sprite for bubbles, glow and steam.
  const softTex = canvasTex(128, 128, (g, w) => {
    const r = g.createRadialGradient(w / 2, w / 2, 0, w / 2, w / 2, w / 2);
    r.addColorStop(0, "rgba(255,255,255,1)"); r.addColorStop(0.35, "rgba(255,255,255,0.6)"); r.addColorStop(1, "rgba(255,255,255,0)");
    g.fillStyle = r; g.fillRect(0, 0, w, w);
  });
  const bubbleTex = canvasTex(64, 64, (g, w) => {
    g.strokeStyle = "rgba(255,255,255,0.95)"; g.lineWidth = 5;
    g.beginPath(); g.arc(w / 2, w / 2, w / 2 - 5, 0, Math.PI * 2); g.stroke();
    g.fillStyle = "rgba(255,255,255,0.35)"; g.beginPath(); g.arc(w / 2, w / 2, w / 2 - 8, 0, Math.PI * 2); g.fill();
    g.fillStyle = "rgba(255,255,255,1)"; g.beginPath(); g.arc(w * 0.36, w * 0.34, 5, 0, Math.PI * 2); g.fill();
  });

  // ---------- helpers ----------
  function roundedRect(w, d, r) {
    const s = new THREE.Shape(), x = -w / 2, y = -d / 2;
    s.moveTo(x + r, y); s.lineTo(x + w - r, y); s.quadraticCurveTo(x + w, y, x + w, y + r);
    s.lineTo(x + w, y + d - r); s.quadraticCurveTo(x + w, y + d, x + w - r, y + d);
    s.lineTo(x + r, y + d); s.quadraticCurveTo(x, y + d, x, y + d - r);
    s.lineTo(x, y + r); s.quadraticCurveTo(x, y, x + r, y);
    return s;
  }
  function roundedBox(w, h, d, r, mat) {
    const shape = roundedRect(w, d, Math.min(r, w / 2 - 0.001, d / 2 - 0.001));
    const geo = new THREE.ExtrudeGeometry(shape, { depth: h - 2 * Math.min(r, h / 2 - 0.001) * 0.5, bevelEnabled: true, bevelThickness: Math.min(r, h / 2) * 0.5, bevelSize: Math.min(r, h / 2) * 0.5, bevelSegments: 4, curveSegments: 10 });
    geo.rotateX(-Math.PI / 2); geo.center();
    const m = new THREE.Mesh(geo, mat); m.castShadow = m.receiveShadow = true; return m;
  }

  // ---------- materials ----------
  const mWood = new THREE.MeshStandardMaterial({ map: woodTex, bumpMap: woodBump, bumpScale: 0.004, roughness: 0.72, metalness: 0, color: claddingColor(st.cladding) });
  const mBase = new THREE.MeshStandardMaterial({ color: "#1d1b19", roughness: 0.9 });
  // Pearl acrylic, as on the real spa: bright, with a soft sheen.
  const mRim = new THREE.MeshPhysicalMaterial({ color: "#f3f1ec", roughness: 0.22, metalness: 0.08, clearcoat: 1, clearcoatRoughness: 0.1, sheen: 0.6, sheenColor: new THREE.Color("#ffffff") });
  const mShell = new THREE.MeshPhysicalMaterial({ color: "#e4e6e8", roughness: 0.22, clearcoat: 1, clearcoatRoughness: 0.08, sheen: 0.4, sheenColor: new THREE.Color("#cfe3ff"), side: THREE.DoubleSide });
  const mPillow = new THREE.MeshStandardMaterial({ color: "#2f3236", roughness: 0.55 });
  const mSteel = new THREE.MeshStandardMaterial({ color: "#c9ced2", roughness: 0.25, metalness: 1 });
  const hidden = new THREE.MeshBasicMaterial({ visible: false }); // open top: the shell is inside
  const mGround = new THREE.MeshStandardMaterial({ color: "#2b2d30", roughness: 0.95 });

  // ---------- surroundings: floor and backdrop ----------
  // Floors are drawn in code; 512 px of texture = 1.5 m on the ground.
  const speckle = (g, w, n, a) => { for (let i = 0; i < n; i++) { g.fillStyle = `rgba(${Math.random() > .5 ? 255 : 0},${Math.random() > .5 ? 255 : 0},${Math.random() > .5 ? 255 : 0},${a})`; g.fillRect(rnd(0, w), rnd(0, w), 2, 2); } };
  const FLOOR_TEX = {
    stone: (g, w) => { // grey stone slabs
      g.fillStyle = "#8a8783"; g.fillRect(0, 0, w, w); speckle(g, w, 4000, 0.025);
      for (let y = 0; y < w; y += 128) for (let x = 0; x < w; x += 128) { g.fillStyle = `rgba(0,0,0,${rnd(0, 0.08)})`; g.fillRect(x, y, 128, 128); }
      g.strokeStyle = "rgba(0,0,0,0.5)"; g.lineWidth = 3;
      for (let x = 0; x <= w; x += 128) { g.beginPath(); g.moveTo(x, 0); g.lineTo(x, w); g.stroke(); g.beginPath(); g.moveTo(0, x); g.lineTo(w, x); g.stroke(); }
    },
    deck: (g, w) => { // warm wooden decking
      const plank = w / 10;
      for (let y = 0; y < w; y += plank) {
        const L = rnd(0.85, 1.05);
        g.fillStyle = `rgb(${Math.round(150 * L)},${Math.round(98 * L)},${Math.round(62 * L)})`; g.fillRect(0, y, w, plank);
        for (let i = 0; i < 18; i++) { g.strokeStyle = `rgba(60,30,10,${rnd(0.05, 0.15)})`; g.lineWidth = rnd(0.5, 1.5); const gy = y + rnd(2, plank - 2); g.beginPath(); g.moveTo(0, gy); for (let x = 0; x <= w; x += 32) g.lineTo(x, gy + Math.sin(x / 70 + i) * 1.2); g.stroke(); }
        g.fillStyle = "rgba(20,10,4,0.8)"; g.fillRect(0, y, w, 3);
        const cut = rnd(0, w); g.fillRect(cut, y, 3, plank);
      }
    },
    tiles: (g, w) => { // large light tiles, as in an indoor spa room
      g.fillStyle = "#d9d2c5"; g.fillRect(0, 0, w, w);
      for (let y = 0; y < w; y += 128) for (let x = 0; x < w; x += 256) { g.fillStyle = `rgba(${rnd(0, 1) > .5 ? 255 : 120},${120},${90},${rnd(0.02, 0.06)})`; g.fillRect(x, y, 256, 128); }
      speckle(g, w, 2500, 0.02);
      g.fillStyle = "rgba(120,110,95,0.7)";
      for (let y = 0; y <= w; y += 128) g.fillRect(0, y - 1, w, 2);
      for (let y = 0; y < w; y += 128) for (let x = (y / 128) % 2 ? 128 : 0; x <= w; x += 256) g.fillRect(x - 1, y, 2, 128);
    },
    parquet: (g, w) => { // oak boards laid in a staggered pattern
      const plank = w / 8;
      for (let y = 0; y < w; y += plank) {
        for (let x = -((y / plank) % 2) * 128; x < w; x += 256) {
          const L = rnd(0.88, 1.06);
          g.fillStyle = `rgb(${Math.round(176 * L)},${Math.round(132 * L)},${Math.round(86 * L)})`; g.fillRect(x, y, 256, plank);
          for (let i = 0; i < 6; i++) { g.strokeStyle = `rgba(90,55,25,${rnd(0.05, 0.14)})`; g.lineWidth = 1; const gy = y + rnd(3, plank - 3); g.beginPath(); g.moveTo(x, gy); g.lineTo(x + 256, gy + rnd(-2, 2)); g.stroke(); }
          g.fillStyle = "rgba(40,22,8,0.7)"; g.fillRect(x, y, 256, 2); g.fillRect(x, y, 2, plank);
        }
      }
    },
    marble: (g, w) => { // white marble with grey veins
      g.fillStyle = "#e8e6e1"; g.fillRect(0, 0, w, w);
      for (let i = 0; i < 26; i++) { g.strokeStyle = `rgba(110,112,118,${rnd(0.08, 0.28)})`; g.lineWidth = rnd(0.6, 2.4); g.beginPath(); let x = rnd(0, w), y = rnd(0, w); g.moveTo(x, y); for (let k = 0; k < 7; k++) { x += rnd(-70, 70); y += rnd(10, 80); g.lineTo(x, y); } g.stroke(); }
      speckle(g, w, 1500, 0.015);
      g.fillStyle = "rgba(90,90,95,0.55)"; for (let k = 0; k <= w; k += 256) { g.fillRect(0, k - 1, w, 2); g.fillRect(k - 1, 0, 2, w); }
    },
    slate: (g, w) => { // dark slate tiles
      g.fillStyle = "#3a3d42"; g.fillRect(0, 0, w, w);
      for (let y = 0; y < w; y += 128) for (let x = 0; x < w; x += 128) { g.fillStyle = `rgba(${rnd(0, 1) > .5 ? 255 : 0},${rnd(0, 1) > .5 ? 255 : 0},${rnd(0, 1) > .5 ? 255 : 0},${rnd(0.02, 0.07)})`; g.fillRect(x, y, 128, 128); }
      speckle(g, w, 3500, 0.03);
      g.fillStyle = "rgba(10,10,12,0.85)"; for (let k = 0; k <= w; k += 128) { g.fillRect(0, k - 1, w, 3); g.fillRect(k - 1, 0, 3, w); }
    },
    terracotta: (g, w) => { // warm terracotta tiles
      for (let y = 0; y < w; y += 128) for (let x = 0; x < w; x += 128) { const L = rnd(0.9, 1.08); g.fillStyle = `rgb(${Math.round(176 * L)},${Math.round(98 * L)},${Math.round(66 * L)})`; g.fillRect(x, y, 128, 128); }
      speckle(g, w, 3000, 0.03);
      g.fillStyle = "rgba(90,60,45,0.8)"; for (let k = 0; k <= w; k += 128) { g.fillRect(0, k - 1, w, 3); g.fillRect(k - 1, 0, 3, w); }
    },
    pebbles: (g, w) => { // river pebbles
      g.fillStyle = "#6e6a63"; g.fillRect(0, 0, w, w);
      for (let i = 0; i < 700; i++) { const x = rnd(0, w), y = rnd(0, w), r = rnd(7, 15), t = rnd(0.55, 1.1); g.fillStyle = `rgb(${Math.round(150 * t)},${Math.round(144 * t)},${Math.round(134 * t)})`; g.beginPath(); g.ellipse(x, y, r, r * rnd(0.6, 0.9), rnd(0, 3), 0, 6.3); g.fill(); g.fillStyle = "rgba(0,0,0,0.25)"; g.beginPath(); g.ellipse(x + 2, y + 2, r * 0.9, r * 0.6, 0, 0, 6.3); g.fill(); }
    },
    grass: (g, w) => { // short lawn
      g.fillStyle = "#3f6b2c"; g.fillRect(0, 0, w, w);
      for (let i = 0; i < 9000; i++) { const x = rnd(0, w), y = rnd(0, w); g.strokeStyle = `rgba(${rnd(40, 120)},${rnd(110, 170)},${rnd(30, 60)},0.5)`; g.lineWidth = 1; g.beginPath(); g.moveTo(x, y); g.lineTo(x + rnd(-2, 2), y - rnd(3, 7)); g.stroke(); }
    },
    concrete: (g, w) => { // smooth grey concrete
      g.fillStyle = "#6f7173"; g.fillRect(0, 0, w, w); speckle(g, w, 7000, 0.03);
      g.fillStyle = "rgba(0,0,0,0.35)"; g.fillRect(0, 0, w, 2); g.fillRect(0, 0, 2, w);
    },
  };
  const floorTex = {};
  const floorMap = (k) => (floorTex[k] ||= canvasTex(512, 512, FLOOR_TEX[k] || FLOOR_TEX.stone, 12, 12));
  mGround.color.set("#ffffff"); mGround.roughness = 0.9;
  mGround.map = floorMap(st.floor = FLOOR_TEX[options.floor] ? options.floor : "stone");
  const ground = new THREE.Mesh(new THREE.CircleGeometry(9, 64), mGround);
  ground.rotation.x = -Math.PI / 2; ground.receiveShadow = true; scene.add(ground);

  // Backdrop: an evening sky with a few plants, or a tiled room. Both are
  // seen from inside only (back faces), so they never hide the spa.
  const skyTex = canvasTex(16, 256, (g, w, h) => {
    const gr = g.createLinearGradient(0, 0, 0, h);
    gr.addColorStop(0, "#0b1320"); gr.addColorStop(0.42, "#1d2d45"); gr.addColorStop(0.5, "#5a5266"); gr.addColorStop(0.53, "#2a2f36"); gr.addColorStop(1, "#15181c");
    g.fillStyle = gr; g.fillRect(0, 0, w, h);
  });
  skyTex.wrapS = skyTex.wrapT = THREE.ClampToEdgeWrapping; skyTex.repeat.set(1, 1);
  // Interior walls: near-white textures, tinted by the wall colour.
  const WALL_TEX = {
    tiles: (g, w) => {
      g.fillStyle = "#ffffff"; g.fillRect(0, 0, w, w);
      for (let y = 0; y < w; y += 128) for (let x = 0; x < w; x += 256) { g.fillStyle = `rgba(120,110,100,${rnd(0.02, 0.07)})`; g.fillRect(x, y, 256, 128); }
      for (let i = 0; i < 60; i++) { g.strokeStyle = `rgba(120,110,100,${rnd(0.04, 0.1)})`; g.beginPath(); const y = rnd(0, w); g.moveTo(0, y); g.bezierCurveTo(w / 3, y + rnd(-20, 20), w * 2 / 3, y + rnd(-20, 20), w, y + rnd(-10, 10)); g.stroke(); }
      g.fillStyle = "rgba(90,85,75,0.55)"; for (let y = 0; y <= w; y += 128) g.fillRect(0, y - 1, w, 2); for (let x = 0; x <= w; x += 256) g.fillRect(x - 1, 0, 2, w);
    },
    plaster: (g, w) => { // smooth painted plaster
      g.fillStyle = "#ffffff"; g.fillRect(0, 0, w, w);
      for (let i = 0; i < 5000; i++) { g.fillStyle = `rgba(${rnd(0, 1) > .5 ? 0 : 120},${rnd(0, 1) > .5 ? 0 : 120},${rnd(0, 1) > .5 ? 0 : 120},0.02)`; g.fillRect(rnd(0, w), rnd(0, w), rnd(2, 8), rnd(2, 8)); }
    },
    wood: (g, w) => { // vertical wooden panels
      const bw = w / 8;
      for (let x = 0; x < w; x += bw) { const L = rnd(0.86, 1); g.fillStyle = `rgb(${Math.round(255 * L)},${Math.round(255 * L)},${Math.round(255 * L)})`; g.fillRect(x, 0, bw, w);
        for (let i = 0; i < 10; i++) { g.strokeStyle = `rgba(70,50,30,${rnd(0.05, 0.14)})`; g.beginPath(); const gx = x + rnd(3, bw - 3); g.moveTo(gx, 0); for (let y = 0; y <= w; y += 32) g.lineTo(gx + Math.sin(y / 60 + i) * 1.2, y); g.stroke(); }
        g.fillStyle = "rgba(40,28,15,0.7)"; g.fillRect(x, 0, 2, w); }
    },
    stone: (g, w) => { // stacked stone blocks
      g.fillStyle = "#ffffff"; g.fillRect(0, 0, w, w);
      for (let y = 0; y < w; y += 85) { let x = -rnd(0, 120); while (x < w) { const bw = rnd(110, 200), L = rnd(0.82, 1); g.fillStyle = `rgb(${Math.round(255 * L)},${Math.round(255 * L)},${Math.round(255 * L)})`; g.fillRect(x, y, bw, 85); g.fillStyle = "rgba(60,60,60,0.7)"; g.fillRect(x, y, 3, 85); x += bw; } g.fillRect(0, y, w, 3); }
      speckle(g, w, 3000, 0.03);
    },
  };
  const WALL_COLORS = { white: "#f4f2ee", cream: "#e6e0d4", grey: "#b9b8b5", sage: "#aebfa4", blue: "#9fb7c9", terracotta: "#c98a6b", anthracite: "#55575a" };
  const wallTexCache = {};
  const wallMap = (k) => (wallTexCache[k] ||= canvasTex(512, 512, WALL_TEX[k] || WALL_TEX.tiles));
  const wallColor = (c) => WALL_COLORS[c] || (/^#[0-9a-f]{6}$/i.test(c || "") ? c : WALL_COLORS.cream);
  st.wall = WALL_TEX[options.wall] ? options.wall : "tiles"; st.wallColor = options.wall_color || "cream";
  const mLeaf = new THREE.MeshStandardMaterial({ color: "#2f5a2a", roughness: 0.8, flatShading: true });
  const mPot = new THREE.MeshStandardMaterial({ color: "#3a3d42", roughness: 0.6 });
  let setting = null, roomHalf = 0;
  function plant(x, z, h) {
    const g = new THREE.Group(); g.position.set(x, 0, z);
    const pot = new THREE.Mesh(new THREE.CylinderGeometry(0.22, 0.17, 0.42, 24), mPot); pot.position.y = 0.21; pot.castShadow = true; g.add(pot);
    for (let i = 0; i < 7; i++) {
      const leaf = new THREE.Mesh(new THREE.IcosahedronGeometry(rnd(0.16, 0.26), 0), mLeaf);
      leaf.position.set(rnd(-0.14, 0.14), 0.45 + (i / 7) * h, rnd(-0.14, 0.14)); leaf.castShadow = true; g.add(leaf);
    }
    return g;
  }
  function buildSetting() {
    if (setting) { scene.remove(setting); setting.traverse((o) => o.geometry?.dispose()); }
    setting = new THREE.Group(); scene.add(setting);
    const W = M ? M.W : 2.13, D = M ? M.D : 1.6;
    if (st.backdrop === "room") {
      const size = Math.max(8, 2 * controls.minDistance + 3), hgt = 3.2; roomHalf = size / 2;
      const walls = wallMap(st.wall).clone(); walls.needsUpdate = true; walls.repeat.set(size / 1.5, hgt / 1.5);
      const wallMat = () => new THREE.MeshStandardMaterial({ map: walls, color: wallColor(st.wallColor), side: THREE.BackSide, roughness: st.wall === "plaster" ? 0.9 : 0.7 });
      const room = new THREE.Mesh(new THREE.BoxGeometry(size, hgt, size), [
        wallMat(), wallMat(),
        new THREE.MeshStandardMaterial({ color: "#cfcac0", side: THREE.BackSide, roughness: 1 }),
        new THREE.MeshBasicMaterial({ visible: false }),
        wallMat(), wallMat(),
      ]);
      room.position.y = hgt / 2; room.receiveShadow = true; setting.add(room);
      // a night window on the back wall
      const win = new THREE.Mesh(new THREE.PlaneGeometry(1.1, 0.9), new THREE.MeshBasicMaterial({ color: "#3d5f8a" }));
      win.position.set(0, 1.9, -roomHalf + 0.01); setting.add(win);
      const frame = new THREE.Mesh(new THREE.BoxGeometry(1.24, 1.04, 0.04), new THREE.MeshStandardMaterial({ color: "#f4f4f2", roughness: 0.4 }));
      frame.position.set(0, 1.9, -roomHalf + 0.005); setting.add(frame);
      win.position.z += 0.02;
      scene.background = new THREE.Color("#2a2a2a"); scene.fog = null;
      roomLight.intensity = 0.8;
    } else {
      roomHalf = 0;
      const sky = new THREE.Mesh(new THREE.SphereGeometry(16, 32, 16), new THREE.MeshBasicMaterial({ map: skyTex, side: THREE.BackSide, fog: false }));
      setting.add(sky);
      setting.add(plant(-(W / 2 + 0.7), -(D / 2 + 0.2), 0.7), plant(W / 2 + 0.6, -(D / 2 + 0.5), 0.5), plant(-(W / 2 + 0.4), D / 2 + 0.9, 0.35));
      scene.background = new THREE.Color("#15181c"); scene.fog = new THREE.Fog("#1f2733", 7, 15);
      roomLight.intensity = 0;
    }
    controls.maxDistance = roomHalf ? Math.min(7.5 * kSpa, roomHalf - 0.4) : 7.5 * kSpa;
  }
  let kSpa = 1;

  // Outline with true circular corners: r = w/2 = d/2 gives a circle.
  function outline(w, d, r) {
    const s = new THREE.Shape(), x = -w / 2, y = -d / 2;
    s.moveTo(x + r, y); s.lineTo(x + w - r, y); s.absarc(x + w - r, y + r, r, -P / 2, 0);
    s.lineTo(x + w, y + d - r); s.absarc(x + w - r, y + d - r, r, 0, P / 2);
    s.lineTo(x + r, y + d); s.absarc(x + r, y + d - r, r, P / 2, P);
    s.lineTo(x, y + r); s.absarc(x + r, y + r, r, P, 1.5 * P);
    return s;
  }
  function extrudeUp(shape, h, mats, seg = 24) {
    const geo = new THREE.ExtrudeGeometry(shape, { depth: h, bevelEnabled: false, curveSegments: seg });
    geo.rotateX(-P / 2);
    const m = new THREE.Mesh(geo, mats); m.castShadow = m.receiveShadow = true; return m;
  }
  const ribTex = canvasTex(64, 256, (g, w, h) => {
    g.fillStyle = "#3a3d42"; g.fillRect(0, 0, w, h);
    g.fillStyle = "#24262a"; for (let y = 4; y < h; y += 16) g.fillRect(0, y, w, 6);
    g.fillStyle = "rgba(255,255,255,0.08)"; for (let y = 10; y < h; y += 16) g.fillRect(0, y, w, 2);
  });
  const mRib = new THREE.MeshStandardMaterial({ map: ribTex, roughness: 0.85 });
  const grilleTex = canvasTex(128, 64, (g, w, h) => {
    g.fillStyle = "#1b1c1e"; g.fillRect(0, 0, w, h);
    g.fillStyle = "#4a4d52"; for (let x = 8; x < w - 4; x += 10) g.fillRect(x, 6, 4, h - 12);
  });
  const mGrille = new THREE.MeshStandardMaterial({ map: grilleTex, roughness: 0.6 });
  const mScreen = new THREE.MeshBasicMaterial({ color: "#ff7a1a", toneMapped: false });
  const WATER_OFF = new THREE.Color("#4cc3ec");
  const mWater = new THREE.MeshStandardMaterial({ color: WATER_OFF, emissive: "#0f8fc4", emissiveIntensity: 0.06, transparent: true, opacity: 0.55, toneMapped: false, roughness: 0.1, metalness: 0, envMapIntensity: 0.3, side: THREE.DoubleSide, depthWrite: false });
  const ledMat = new THREE.MeshBasicMaterial({ color: st.color, toneMapped: false });
  const ledGlowMat = new THREE.SpriteMaterial({ map: softTex, color: st.color, transparent: true, blending: THREE.AdditiveBlending, depthWrite: false, opacity: 0.2 });
  const shellLedMat = new THREE.MeshBasicMaterial({ color: st.color, toneMapped: false });
  const bMat = new THREE.PointsMaterial({ map: bubbleTex, size: 0.028, transparent: true, depthWrite: false, opacity: 0.9 });
  const sMat = new THREE.PointsMaterial({ map: softTex, size: 0.6, transparent: true, opacity: 0.04, depthWrite: false, color: "#dfe6ee" });
  const H = 0.78, DEPTH = 0.62, WATER = H - 0.11, FLOOR = H - 0.05 - DEPTH, RIM = 0.12;
  const MAXB = 420, MAXS = 24;
  let M = null; // the spa on screen: its group and moving parts

  function buildSpa(key) {
    const spec = MODELS[key];
    const W = spec.W, D = spec.D, OW = W - 2 * RIM, OD = D - 2 * RIM;
    const cabR = spec.round ? W / 2 : 0.15, openR = spec.round ? OW / 2 : spec.openR;
    const spa = new THREE.Group(), lights = [];
    const add = (o) => { spa.add(o); return o; };
    // Keep a point inside the opening (rounded corners included).
    function inside(x, z, m = 0) {
      const hx = OW / 2 - m, hz = OD / 2 - m, r = Math.max(openR - m, 0.001);
      x = Math.max(-hx, Math.min(hx, x)); z = Math.max(-hz, Math.min(hz, z));
      const cx = Math.sign(x) * (hx - r), cz = Math.sign(z) * (hz - r);
      if (Math.abs(x) > hx - r && Math.abs(z) > hz - r) { const dx = x - cx, dz = z - cz, d = Math.hypot(dx, dz); if (d > r) { x = cx + (dx / d) * r; z = cz + (dz / d) * r; } }
      return [x, z];
    }

    // cabinet
    add(extrudeUp(outline(W - 0.05, D - 0.05, Math.max(cabR - 0.025, 0.1)), 0.07, mBase));
    const sides = add(extrudeUp(outline(W - 0.02, D - 0.02, Math.max(cabR - 0.01, 0.12)), H - 0.13, [hidden, mWood], spec.round ? 64 : 24)); sides.position.y = 0.07;

    // rim + shell
    const rimShape = outline(W + 0.04, D + 0.04, spec.round ? W / 2 + 0.02 : 0.2);
    rimShape.holes.push(outline(OW, OD, openR));
    const rimGeo = new THREE.ExtrudeGeometry(rimShape, { depth: 0.03, bevelEnabled: true, bevelThickness: 0.035, bevelSize: 0.03, bevelSegments: 6, curveSegments: spec.round ? 64 : 20 });
    rimGeo.rotateX(-P / 2);
    const rim = add(new THREE.Mesh(rimGeo, mRim)); rim.position.y = H - 0.06; rim.castShadow = rim.receiveShadow = true;
    // Sculpted wave on the outer face of the rim: a pearl apron whose
    // lower edge undulates, with a rounded ridge along the wave.
    if (spec.round) {
      const R0 = W / 2 + 0.022, n = 192, waves = 10, wy = (a) => -0.07 - 0.028 * Math.sin(a * waves);
      const band = new THREE.CylinderGeometry(R0, R0, 1, n, 1, true), bp = band.attributes.position;
      for (let i = 0; i < bp.count; i++) { const a = Math.atan2(bp.getZ(i), bp.getX(i)); bp.setY(i, bp.getY(i) > 0 ? 0 : wy(a)); }
      band.computeVertexNormals();
      const b = add(new THREE.Mesh(band, mRim)); b.position.y = H - 0.03; b.castShadow = true;
      const pts = []; for (let i = 0; i < n; i++) { const a = (i / n) * 2 * P; pts.push(new THREE.Vector3(Math.cos(a) * (R0 + 0.004), H - 0.03 + wy(a) * 0.55, Math.sin(a) * (R0 + 0.004))); }
      add(new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts, true), 384, 0.009, 10, true), mRim));
    } else {
      const apronAt = (len, waves, depth, amp, place) => {
        const wy = (u) => -depth - amp * Math.sin((u / len) * P * waves);
        const sh = new THREE.Shape(); sh.moveTo(-len / 2, 0); sh.lineTo(len / 2, 0);
        for (let i = 48; i >= 0; i--) { const u = -len / 2 + (len * i) / 48; sh.lineTo(u, wy(u)); }
        const m = new THREE.Mesh(new THREE.ExtrudeGeometry(sh, { depth: 0.012, bevelEnabled: true, bevelThickness: 0.01, bevelSize: 0.01, bevelSegments: 4 }), mRim);
        m.castShadow = true;
        const pts = []; for (let i = 0; i <= 60; i++) { const u = -len / 2 + 0.03 + ((len - 0.06) * i) / 60; pts.push(new THREE.Vector3(u, wy(u) * 0.55, 0.022)); }
        const r = new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), 120, 0.009, 10), mRim);
        const g = add(new THREE.Group()); g.add(m); g.add(r); place(g);
      };
      const FW = W - 0.34, SD = D - 0.36;
      const nf = Math.max(2, Math.round(FW / 0.48)), ns = Math.max(2, Math.round(SD / 0.5));
      apronAt(FW, nf, 0.075, 0.03, (g) => g.position.set(0, H - 0.03, D / 2 + 0.01));
      if (!spec.noBackWave) apronAt(FW, nf, 0.075, 0.03, (g) => { g.rotation.y = P; g.position.set(0, H - 0.03, -D / 2 - 0.01); });
      apronAt(SD, ns, 0.07, 0.025, (g) => { g.rotation.y = P / 2; g.position.set(W / 2 + 0.01, H - 0.03, 0); });
      apronAt(SD, ns, 0.07, 0.025, (g) => { g.rotation.y = -P / 2; g.position.set(-W / 2 - 0.01, H - 0.03, 0); });
    }
    const wallShape = outline(OW + 0.04, OD + 0.04, openR + 0.02);
    wallShape.holes.push(outline(OW, OD, openR));
    const wallGeo = new THREE.ExtrudeGeometry(wallShape, { depth: DEPTH, bevelEnabled: false, curveSegments: spec.round ? 64 : 16 });
    wallGeo.rotateX(P / 2);
    const wall = add(new THREE.Mesh(wallGeo, mShell)); wall.position.y = H - 0.05; wall.receiveShadow = true;
    const floorGeo = new THREE.ShapeGeometry(outline(OW, OD, openR), spec.round ? 64 : 16); floorGeo.rotateX(-P / 2);
    const floor = add(new THREE.Mesh(floorGeo, mShell)); floor.position.y = FLOOR; floor.receiveShadow = true;

    // seats: local frame with the back towards -z
    const jets = [], own = !!JETS[key];
    const jet = (g, x, y, z, rx, big) => { const j = new THREE.Mesh(new THREE.CylinderGeometry(big ? 0.02 : 0.018, big ? 0.02 : 0.018, 0.01, 16), mSteel); j.position.set(x, y, z); j.rotation.x = rx; g.add(j); const v = new THREE.Vector3(x, 0, z).applyEuler(g.rotation).add(g.position); jets.push(new THREE.Vector3(v.x, 0, v.z)); };
    // Jets per seat: the printed total shared out (a lounger counts double).
    const unit = JET_TOTALS[key] ? JET_TOTALS[key] / Math.max(1, spec.seats.reduce((n, [type]) => n + (type === "lounger" ? 2 : 1), 0)) : 4;
    const nUp = Math.max(2, Math.min(12, Math.round(unit))), nLo = Math.max(4, Math.min(20, Math.round(2 * unit)));
    for (const [type, x, z, ry] of spec.seats) {
      const g = new THREE.Group(); g.position.set(x, FLOOR, z); g.rotation.y = ry; add(g);
      if (type === "lounger") {
        const body = roundedBox(0.5, 0.16, 1.22, 0.08, mShell); body.position.set(0, 0.2, 0.02); body.rotation.x = 0.16; g.add(body);
        const legs = roundedBox(0.5, 0.2, 0.5, 0.08, mShell); legs.position.set(0, 0.1, 0.45); g.add(legs);
        const back = roundedBox(0.5, 0.5, 0.18, 0.08, mShell); back.position.set(0, 0.36, -0.55); back.rotation.x = -0.5; g.add(back);
        const pillow = roundedBox(0.3, 0.07, 0.16, 0.035, mPillow); pillow.position.set(0, 0.6, -0.58); pillow.rotation.x = -0.5; g.add(pillow);
        if (!own) { const cols = nLo > 12 ? 3 : 2, xs = cols === 3 ? [-0.15, 0, 0.15] : [-0.1, 0.1], step = Math.min(0.22, 0.95 / Math.ceil(nLo / cols)); for (let i = 0; i < nLo; i++) { const zz = -0.35 + Math.floor(i / cols) * step; jet(g, xs[i % cols], 0.29 + -zz * 0.144, zz, 0.16); } }
      } else {
        const seat = roundedBox(0.52, 0.32, 0.46, 0.08, mShell); seat.position.set(0, 0.16, 0.02); g.add(seat);
        const back = roundedBox(0.52, 0.46, 0.12, 0.06, mShell); back.position.set(0, 0.42, -0.22); back.rotation.x = -0.18; g.add(back);
        const pillow = roundedBox(0.28, 0.07, 0.11, 0.035, mPillow); pillow.position.set(0, DEPTH + 0.03, -0.25); g.add(pillow);
        if (!own) { const cols = nUp > 8 ? 3 : 2, xs = cols === 3 ? [-0.15, 0, 0.15] : [-0.1, 0.1]; for (let i = 0; i < nUp; i++) jet(g, xs[i % cols], 0.34 + Math.floor(i / cols) * Math.min(0.12, 0.3 / Math.ceil(nUp / cols)), -0.155, P / 2 - 0.18, true); }
      }
    }
    // Jets one by one, where the model has its own list (JETS): on the seat
    // surface where they fall inside a seat, on the floor otherwise.
    if (own) {
      const inSeat = (px, pz) => spec.seats.some(([type, x, z, ry]) => {
        const dx = px - x, dz = pz - z, lx = dx * Math.cos(ry) - dz * Math.sin(ry), lz = dx * Math.sin(ry) + dz * Math.cos(ry);
        return Math.abs(lx) < 0.27 && (type === "lounger" ? lz > -0.62 && lz < 0.6 : lz > -0.25 && lz < 0.25);
      });
      for (const [u, v] of JETS[key]) {
        const x = (u * W) / 2, z = (v * D) / 2;
        const j = add(new THREE.Mesh(new THREE.CylinderGeometry(0.018, 0.018, 0.01, 16), mSteel));
        j.position.set(x, FLOOR + (inSeat(x, z) ? 0.3 : 0.05), z);
        jets.push(new THREE.Vector3(x, 0, z));
      }
    }
    // Step (pedana) with a ribbed non-slip top: at the front between two
    // seats on the Mars, in the middle of the footwell on the others.
    if (spec.step) {
      const sH = spec.step === "front" ? 0.3 : 0.24;
      const [sx, sz, sw, sd] = spec.step === "front" ? [0, OD / 2 - 0.3, 0.3, 0.56] : spec.step;
      const s = add(roundedBox(sw, sH, sd, 0.05, mShell)); s.position.set(sx, FLOOR + sH / 2, sz);
      const m = add(roundedBox(sw - 0.06, 0.02, sd - 0.08, 0.008, mRib)); m.position.set(sx, FLOOR + sH + 0.005, sz);
    }
    // control panel on the rim at the back, skimmer on a wall
    const back = spec.round ? OW / 2 : OD / 2;
    const panel = add(roundedBox(0.2, 0.03, 0.08, 0.015, mPillow)); panel.position.set(0, H + 0.03, -back - 0.05);
    const screen = add(new THREE.Mesh(new THREE.PlaneGeometry(0.07, 0.025), mScreen)); screen.rotation.x = -P / 2; screen.position.set(0, H + 0.046, -back - 0.05);
    {
      const [sx, side] = spec.skimmer, f = side === "front" ? 1 : -1;
      const zWall = spec.round ? Math.sqrt(Math.max((OW / 2) ** 2 - sx * sx, 0)) : OD / 2;
      const gr = add(new THREE.Mesh(new THREE.PlaneGeometry(0.3, 0.16), mGrille)); gr.position.set(sx, WATER - 0.02, f * (zWall - 0.012)); gr.rotation.y = f > 0 ? P : 0;
      const fr = add(roundedBox(0.34, 0.2, 0.02, 0.02, mPillow)); fr.position.set(sx, WATER - 0.02, f * (zWall + 0.002));
    }
    // small LED spots around the shell wall, just under the water
    const ledGeo = new THREE.SphereGeometry(0.012, 12, 8);
    const nLed = Math.round((2 * (OW + OD)) / 0.45);
    for (let i = 0; i < nLed; i++) {
      const a = (i / nLed) * 2 * P; let [x, z] = inside(Math.cos(a) * 9, Math.sin(a) * 9, 0.004);
      const m = add(new THREE.Mesh(ledGeo, shellLedMat)); m.position.set(x, WATER - 0.13, z);
    }

    // water: a grid pulled inside the opening, so it waves and fits any shape
    const wGeo = new THREE.PlaneGeometry(OW, OD, Math.round(OW * 34), Math.round(OD * 34)); wGeo.rotateX(-P / 2);
    const pa = wGeo.attributes.position.array;
    for (let i = 0; i < pa.length; i += 3) { const [x, z] = inside(pa[i], pa[i + 2]); pa[i] = x; pa[i + 2] = z; }
    const wBase = Float32Array.from(pa);
    const water = add(new THREE.Mesh(wGeo, mWater)); water.position.y = WATER;

    // LED strip around the cabinet + coloured light spill on the ground
    const ledY = H - 0.2, glows = [];
    const glowAt = (x, z) => { const s = add(new THREE.Sprite(ledGlowMat)); s.position.set(x, ledY, z); s.scale.set(0.26, 0.12, 1); };
    if (spec.round) {
      const ring = add(new THREE.Mesh(new THREE.TorusGeometry(W / 2 - 0.002, 0.007, 8, 128), ledMat)); ring.rotation.x = P / 2; ring.position.y = ledY;
      const n = Math.round((P * W) / 0.12); for (let i = 0; i < n; i++) { const a = (i / n) * 2 * P; glowAt(Math.cos(a) * (W / 2 + 0.01), Math.sin(a) * (W / 2 + 0.01)); }
    } else {
      const strip = (len, x, z, rotY) => {
        const m = add(new THREE.Mesh(new THREE.BoxGeometry(len, 0.012, 0.012), ledMat)); m.position.set(x, ledY, z); m.rotation.y = rotY;
        const n = Math.round(len / 0.12); for (let i = 0; i <= n; i++) { const t = -len / 2 + (len * i) / n; glowAt(x + Math.cos(rotY) * t, z - Math.sin(rotY) * t); }
      };
      strip(W - 0.3, 0, D / 2 - 0.002, 0); strip(W - 0.3, 0, -D / 2 + 0.002, 0);
      strip(D - 0.3, W / 2 - 0.002, 0, P / 2); strip(D - 0.3, -W / 2 + 0.002, 0, P / 2);
    }
    for (const [x, z] of [[0, D / 2], [0, -D / 2], [W / 2, 0], [-W / 2, 0]]) { const l = new THREE.PointLight(st.color, 1.4, 2.6, 2); l.position.set(x * 1.35, 0.25, z * 1.35); add(l); lights.push(l); }
    const uw = [new THREE.PointLight(st.color, 2.2, 2.2 * Math.max(1, W / 2.13), 1.6)]; uw[0].position.set(0, H - 0.45, 0);
    if (W > 2.5) { for (const sx of [-1, 1]) { const l = new THREE.PointLight(st.color, 1.2, 1.8, 1.6); l.position.set(sx * W / 4, H - 0.5, 0); uw.push(l); } }
    uw.forEach((l) => add(l));

    // bubbles from the jets, foam on top, steam above
    const bGeo = new THREE.BufferGeometry(), bPos = new Float32Array(MAXB * 3), bSpd = new Float32Array(MAXB);
    bGeo.setAttribute("position", new THREE.BufferAttribute(bPos, 3));
    add(new THREE.Points(bGeo, bMat));
    const resetBubble = (i) => {
      const src = Math.random() < 0.8 ? jets[(Math.random() * jets.length) | 0] : new THREE.Vector3(rnd(-OW / 2, OW / 2), 0, rnd(-OD / 2, OD / 2));
      const [x, z] = inside(src.x + rnd(-0.12, 0.12), src.z + rnd(-0.12, 0.12), 0.05);
      bPos[i * 3] = x; bPos[i * 3 + 1] = WATER - rnd(0.05, 0.4); bPos[i * 3 + 2] = z; bSpd[i] = rnd(0.15, 0.45);
    };
    for (let i = 0; i < MAXB; i++) resetBubble(i);
    const foamMat = new THREE.SpriteMaterial({ map: softTex, color: "#ffffff", transparent: true, opacity: 0, depthWrite: false });
    const foams = jets.filter((_, i) => i % 2 === 0).map((j) => { const s = add(new THREE.Sprite(foamMat.clone())); s.position.set(j.x, WATER + 0.005, j.z); s.scale.set(0.3, 0.3, 1); return s; });
    const sGeo = new THREE.BufferGeometry(), sPos = new Float32Array(MAXS * 3), sAge = new Float32Array(MAXS);
    sGeo.setAttribute("position", new THREE.BufferAttribute(sPos, 3));
    add(new THREE.Points(sGeo, sMat));
    const resetSteam = (i) => { const [x, z] = inside(rnd(-OW / 2, OW / 2), rnd(-OD / 2, OD / 2), 0.2); sPos[i * 3] = x; sPos[i * 3 + 1] = WATER + 0.02; sPos[i * 3 + 2] = z; sAge[i] = rnd(0, 1); };
    for (let i = 0; i < MAXS; i++) resetSteam(i);

    return { key, spec, W, D, spa, lights, uw, jets, wGeo, wBase, bGeo, bPos, bSpd, resetBubble, foams, sGeo, sPos, sAge, resetSteam };
  }

  function showSpa(key) {
    if (M) {
      scene.remove(M.spa);
      M.spa.traverse((o) => { if (o.geometry) o.geometry.dispose(); if (o.isSprite && o.material !== ledGlowMat) o.material.dispose(); });
    }
    M = buildSpa(key); scene.add(M.spa);
    const k = (kSpa = Math.max(M.W / 2.13, M.D / 1.6 * 0.85));
    controls.minDistance = 2.2 * k; controls.maxDistance = 7.5 * k;
    buildSetting();
    camera.position.copy(new THREE.Vector3(2.5, 3.0, 3.1).multiplyScalar(k)); controls.update();
    applyLight();
  }

  // ---------- lights ----------
  // Soft studio reflections for the acrylic, the steel and the water.
  const pmrem = new THREE.PMREMGenerator(renderer);
  scene.environment = pmrem.fromScene(new RoomEnvironment(), 0.04).texture;
  [mWood, mPillow, mGround].forEach((m) => (m.envMapIntensity = 0.35)); mRim.envMapIntensity = 0.7; mShell.envMapIntensity = 0.35;
  scene.add(new THREE.HemisphereLight("#a9bcd2", "#2a241e", 0.7));
  const moon = new THREE.DirectionalLight("#e6edff", 1.6); moon.position.set(-3, 6, 2.5);
  moon.castShadow = true; moon.shadow.mapSize.set(1024, 1024); moon.shadow.camera.left = -3; moon.shadow.camera.right = 3; moon.shadow.camera.top = 3; moon.shadow.camera.bottom = -3; moon.shadow.radius = 4;
  scene.add(moon);
  const warm = new THREE.PointLight("#ffcf99", 0.6, 8); warm.position.set(2.5, 2.2, -2); scene.add(warm);
  const roomLight = new THREE.PointLight("#fff1dc", 0, 10, 1.5); roomLight.position.set(0, 2.9, 0.5); scene.add(roomLight);

  // ---------- state → scene ----------
  function applyLight() {
    const c = new THREE.Color(st.color);
    const on = st.light;
    ledMat.color.set(on ? c : new THREE.Color("#3c3a37"));
    ledGlowMat.color.set(c); ledGlowMat.opacity = on ? 0.2 : 0;
    M.lights.forEach((l) => { l.color.set(c); l.intensity = on ? 1.0 : 0; });
    M.uw.forEach((l, i) => { l.color.set(c); l.intensity = on ? (i ? 0.9 : 1.6) : 0; });
    mWater.color.set(on ? c.clone().multiplyScalar(0.8) : WATER_OFF);
    mWater.emissive.set(on ? c : new THREE.Color("#0f8fc4")); mWater.emissiveIntensity = on ? 0.4 : 0.06;
    shellLedMat.color.set(on ? c : new THREE.Color("#a3abb2"));
  }

  // ---------- loop ----------
  const clock = new THREE.Clock();
  function resize() {
    const w = Math.max(host.clientWidth, 100), h = Math.round(w * 0.72);
    renderer.setSize(w, h, false); renderer.domElement.style.width = "100%"; renderer.domElement.style.height = h + "px";
    camera.aspect = w / h; camera.updateProjectionMatrix();
  }
  resize();

  // 30 frames a second while something moves, 12 when the spa is still:
  // smooth enough, and much lighter on a phone than the screen's 60-120.
  let last = 0, touching = false;
  controls.addEventListener("start", () => (touching = true));
  controls.addEventListener("end", () => (touching = false));
  function tick(now = performance.now()) {
    const fps = st.pump || st.spin || touching ? 30 : 12;
    if (now - last < 1000 / fps - 2) { frame = visible && !disposed ? requestAnimationFrame(tick) : 0; return; }
    last = now;
    const dt = Math.min(clock.getDelta(), 0.1), t = clock.elapsedTime;
    const { wGeo, wBase, jets, bGeo, bPos, bSpd, foams, sGeo, sPos, sAge } = M;
    const amp = [0.004, 0.012, 0.028][st.pump], freq = [1.2, 3.5, 6][st.pump];
    const p = wGeo.attributes.position.array;
    for (let i = 0; i < p.length; i += 3) {
      const x = wBase[i], z = wBase[i + 2];
      let y = Math.sin(x * 6 + t * freq * 0.7) * amp * 0.5 + Math.cos(z * 7 - t * freq * 0.6) * amp * 0.5;
      if (st.pump) for (let k = 0; k < jets.length; k += 3) { const j = jets[k]; const d = Math.hypot(x - j.x, z - j.z); y += Math.sin(d * 40 - t * freq * 3) * amp * Math.exp(-d * 6); }
      p[i + 1] = y;
    }
    wGeo.attributes.position.needsUpdate = true; wGeo.computeVertexNormals();

    const nB = [0, 160, MAXB][st.pump];
    for (let i = 0; i < MAXB; i++) {
      if (i >= nB) { bPos[i * 3 + 1] = -10; continue; }
      bPos[i * 3 + 1] += bSpd[i] * dt * (st.pump === 2 ? 1.6 : 1); bPos[i * 3] += Math.sin(t * 3 + i) * 0.0008;
      if (bPos[i * 3 + 1] > WATER + 0.01 || bPos[i * 3 + 1] < -5) M.resetBubble(i);
    }
    bGeo.attributes.position.needsUpdate = true;
    foams.forEach((f, i) => { f.material.opacity = st.pump ? (0.25 + 0.2 * Math.sin(t * 4 + i)) * (st.pump === 2 ? 1.6 : 1) : 0; const s = (st.pump === 2 ? 0.42 : 0.3) + 0.05 * Math.sin(t * 3 + i); f.scale.set(s, s, 1); });

    for (let i = 0; i < MAXS; i++) {
      sAge[i] += dt * 0.18; sPos[i * 3 + 1] = WATER + 0.02 + sAge[i] * 0.9; sPos[i * 3] += Math.sin(t + i) * 0.0006;
      if (sAge[i] > 1) M.resetSteam(i);
    }
    sGeo.attributes.position.needsUpdate = true; sMat.opacity = st.heat ? 0.04 : 0;

    controls.update();
    renderer.render(scene, camera);
    frame = visible && !disposed ? requestAnimationFrame(tick) : 0;
  }

  // Draw only while on screen: a dashboard may hold the card out of view.
  const io = new IntersectionObserver((entries) => {
    visible = entries.some((e) => e.isIntersecting);
    if (visible && !frame && !disposed) { clock.getDelta(); frame = requestAnimationFrame(tick); }
  });
  io.observe(host);
  const ro = new ResizeObserver(() => resize());
  ro.observe(host);

  showSpa(MODELS[options.model] ? options.model : "mars");
  frame = requestAnimationFrame(tick);

  return {
    setState(patch) {
      const lightChanged = "light" in patch || "color" in patch;
      Object.assign(st, patch);
      if (lightChanged) applyLight();
    },
    setModel(key) { if (MODELS[key] && key !== M.key) showSpa(key); },
    setCladding(c) { st.cladding = c; mWood.color.set(claddingColor(c)); },
    setSurroundings({ floor, backdrop, wall, wall_color }) {
      let rebuild = false;
      if (wall && WALL_TEX[wall] && wall !== st.wall) { st.wall = wall; rebuild = true; }
      if (wall_color && wall_color !== st.wallColor) { st.wallColor = wall_color; rebuild = true; }
      if (floor && FLOOR_TEX[floor] && floor !== st.floor) { st.floor = floor; mGround.map = floorMap(floor); mGround.needsUpdate = true; }
      if (backdrop && backdrop !== st.backdrop) { st.backdrop = backdrop; rebuild = true; }
      if (rebuild) buildSetting();
    },
    setSpin(on) { st.spin = on; controls.autoRotate = on; },
    dispose() {
      disposed = true; cancelAnimationFrame(frame); io.disconnect(); ro.disconnect(); controls.dispose();
      scene.traverse((o) => { o.geometry?.dispose(); });
      renderer.dispose(); renderer.forceContextLoss(); renderer.domElement.remove();
    },
  };
}
