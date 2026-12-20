// Lovelace card for the in.touch2 Spa integration: a 3D spa that shows the
// real light, pump and heating, with a control panel underneath. Sections
// and command tiles can be switched off and put in any order.
import { CONTROLS, MODEL_KEYS, MODEL_NAMES, SECTIONS } from "./catalog.js";
import { findEntities, nextPumpCall, pumpLevel, shortName, spaDevices } from "./entities.js";
import { texts } from "./i18n.js";
import "./editor.js";

const VERSION = "0.1.3";
const DEFAULT_COLOR = "#2E9BFF";
// Colours offered for the lights in the drawing (the real light is not changed).
const PALETTE = ["#2E9BFF", "#27d3e6", "#33d17a", "#f5e03a", "#ff9a2e", "#ff3b3b", "#e63fd0", "#9b5cff", "#ffffff"];

const STYLE = `
:host{display:block}
ha-card{overflow:hidden;padding:0 0 4px}
.head{display:flex;align-items:center;gap:8px;padding:10px 12px 0 16px;min-height:12px}
.title{flex:1;font-size:20px;font-weight:500}
.mode{border:0;padding:6px;border-radius:50%;width:36px;height:36px;color:var(--secondary-text-color)}
.compact .row{display:flex;align-items:center;gap:10px}
.compact .temp{flex:1;min-width:0;cursor:pointer}
.compact .temp b{font-size:24px;font-weight:500}
.compact .temp span{color:var(--secondary-text-color);font-size:14px;margin-left:6px}
.compact .ib{width:36px;height:36px;font-size:20px}
.compact .icons{display:flex;gap:6px;flex-wrap:wrap;margin-top:10px}
.compact .icons button{width:40px;height:40px;padding:0;border-radius:50%}
.compact .icons ha-icon{--mdc-icon-size:20px}
.compact .note{font-size:13px;margin-top:6px}
.sec{padding:12px 16px 0}
.sec:last-child{padding-bottom:12px}
.view{position:relative;border-radius:16px;overflow:hidden;background:#12171d;touch-action:none;min-height:120px}
.view .tag{position:absolute;left:10px;bottom:8px;color:#fff;font-size:12px;opacity:.75;pointer-events:none}
.view button.spin{position:absolute;right:8px;top:8px;width:34px;height:34px;border-radius:50%;border:0;background:rgba(0,0,0,.35);color:#fff;cursor:pointer;font-size:16px}
.view button.spin.on{background:rgba(255,255,255,.25)}
.view button.pal{position:absolute;right:8px;top:48px;width:34px;height:34px;border-radius:50%;border:0;background:rgba(0,0,0,.35);color:#fff;cursor:pointer;font-size:16px;display:none}
.view button.pal.show{display:block}
.view .swatches{position:absolute;right:48px;top:48px;display:none;gap:6px;padding:6px 8px;border-radius:18px;background:rgba(0,0,0,.45)}
.view .swatches.open{display:flex}
.view .swatches i{width:22px;height:22px;border-radius:50%;cursor:pointer;border:2px solid rgba(255,255,255,.5)}
.view .swatches i.sel{border-color:#fff;box-shadow:0 0 0 2px rgba(255,255,255,.4)}
button{font:inherit;color:var(--primary-text-color);background:transparent;border:1px solid var(--divider-color);border-radius:10px;padding:8px 12px;cursor:pointer}
button.on{background:rgba(var(--rgb-primary-color),.12);color:var(--primary-color);border-color:var(--primary-color)}
button:disabled{opacity:.4;cursor:default}
.top{display:flex;align-items:center;gap:10px}
.ib{width:42px;height:42px;border-radius:50%;padding:0;font-size:22px;flex:none}
.ring{flex:none;cursor:pointer;color:var(--primary-text-color)}
.info{flex:1;min-width:0}
.r{display:flex;justify-content:space-between;gap:8px;font-size:14px;padding:3px 0;color:var(--secondary-text-color)}
.r b{font-weight:400;color:var(--primary-text-color);text-align:right}
.info .r{font-size:13px}
.warn{color:var(--warning-color,#c77700)!important}.err{color:var(--error-color,#db4437)!important}.ok{color:var(--success-color,#43a047)!important}
.seg{display:flex;gap:6px;flex-wrap:wrap}
.seg button{font-size:12px;padding:5px 9px}
.tiles{display:grid;gap:8px}
.tl{border-radius:12px;padding:10px 4px;font-size:13px;display:flex;flex-direction:column;align-items:center;gap:2px;text-align:center}
.tl ha-icon{--mdc-icon-size:22px}
.list .r{cursor:pointer}
.msg{padding:16px;color:var(--secondary-text-color)}
[hidden]{display:none!important}
`;

const TOGGLE = new Set(["light", "switch", "fan", "input_boolean", "automation", "siren", "humidifier"]);

/** The card configuration with defaults; old keys keep working. */
export function normalizeConfig(config) {
  const cfg = { model: "mars", cladding: "anthracite", controls_columns: 3, ...config };
  let sections = Array.isArray(config.sections) ? config.sections.filter((s) => SECTIONS.includes(s)) : [...SECTIONS];
  if (config.show_filtration === false) sections = sections.filter((s) => s !== "filtration");
  if (config.show_reminders === false) sections = sections.filter((s) => s !== "reminders");
  cfg.sections = sections;
  cfg.controls = Array.isArray(config.controls)
    ? config.controls.filter((c) => (typeof c === "string" ? CONTROLS.includes(c) : c && typeof c.entity === "string"))
    : [...CONTROLS];
  return cfg;
}

class InTouch2SpaCard extends HTMLElement {
  static getConfigElement() {
    return document.createElement("intouch2-spa-card-editor");
  }

  static getStubConfig(hass) {
    const [device] = spaDevices(hass)[0] || [];
    return { model: "mars", cladding: "anthracite", ...(device ? { device } : {}) };
  }

  setConfig(config) {
    if (config.model && !MODEL_KEYS.includes(config.model)) throw new Error(`Unknown model: ${config.model}`);
    this._config = normalizeConfig(config);
    if (this._root) {
      this._layout();
      this._update();
    }
  }

  set hass(hass) {
    this._hass = hass;
    if (!this._root) this._build();
    this._update();
  }

  getCardSize() {
    if (this._compact) return this._config.compact_view !== false && this._config.sections.includes("view") ? 7 : 2;
    const sizes = { view: 5, temperature: 2, watercare: 1, controls: 2, filtration: 1, reminders: 2 };
    return 1 + this._config.sections.reduce((n, s) => n + sizes[s], 0);
  }

  getGridOptions() {
    return { columns: 12, min_columns: 6, rows: "auto" };
  }

  connectedCallback() {
    if (this._root) this._layout();
  }

  disconnectedCallback() {
    this._stopScene();
  }

  // ---------- structure ----------
  _build() {
    const root = (this._root = this.attachShadow({ mode: "open" }));
    root.innerHTML = `<style>${STYLE}</style><ha-card>
      <div class="head" id="head"><div class="title" id="title"></div><button class="mode" id="mode"><ha-icon id="modeicon"></ha-icon></button></div>
      <div class="msg" id="msg" hidden></div>
      <div id="main"></div>
    </ha-card>
    <template id="parts">
      <div class="sec" data-s="view"><div class="view" id="view"><span class="tag" id="tag"></span><button class="spin on" id="spin">⟳</button><button class="pal" id="pal">◐</button><div class="swatches" id="swatches"></div></div></div>
      <div class="sec" data-s="temperature"><div class="top">
        <button class="ib" id="dn">−</button>
        <svg class="ring" id="ring" viewBox="0 0 80 80" width="96" height="96">
          <circle cx="40" cy="40" r="32" fill="none" stroke="var(--divider-color)" stroke-width="6" stroke-dasharray="151 201" transform="rotate(135 40 40)" stroke-linecap="round"/>
          <circle id="arc" cx="40" cy="40" r="32" fill="none" stroke="#EF9F27" stroke-width="6" stroke-dasharray="0 201" transform="rotate(135 40 40)" stroke-linecap="round"/>
          <text id="cur" x="40" y="45" text-anchor="middle" font-size="15" font-weight="600" fill="currentColor">–</text>
        </svg>
        <button class="ib" id="up">+</button>
        <div class="info">
          <div class="r"><span id="l_target"></span><b id="target">–</b></div>
          <div class="r"><span id="l_heat"></span><b id="heat">–</b></div>
          <div class="r"><span id="l_err"></span><b id="err">–</b></div>
        </div></div></div>
      <div class="sec" data-s="watercare"><div class="seg" id="wc"></div></div>
      <div class="sec" data-s="controls"><div class="tiles" id="tiles"></div></div>
      <div class="sec list" data-s="filtration" id="filtration"></div>
      <div class="sec list" data-s="reminders" id="reminders"></div>
      <div class="sec compact" data-s="compact">
        <div class="row"><div class="temp" id="ctemp"><b id="ccur">–</b><span id="ctarget"></span></div>
          <button class="ib" id="cdn">−</button><button class="ib" id="cup">+</button></div>
        <div class="note" id="cnote"></div>
        <div class="icons" id="cicons"></div>
      </div>
    </template>`;
    // Sections live in a fragment; _layout() puts the chosen ones in order.
    this._parts = Object.fromEntries(
      [...root.getElementById("parts").content.children].map((el) => [el.dataset.s, el]),
    );
    const part = (id) => Object.values(this._parts).map((p) => (p.id === id ? p : p.querySelector(`#${id}`))).find(Boolean);
    this.$ = (id) => root.getElementById(id) || part(id);
    const $ = this.$;
    $("dn").onclick = $("cdn").onclick = () => this._step(-1);
    $("up").onclick = $("cup").onclick = () => this._step(1);
    $("ctemp").onclick = () => this._moreInfo(this._e.climate || this._e.heater);
    $("mode").onclick = () => {
      this._compact = !this._compact;
      try { localStorage.setItem(this._modeKey(), this._compact ? "compact" : "full"); } catch (_) { /* private mode */ }
      this._layout();
      this._update();
      this.dispatchEvent(new Event("iron-resize", { bubbles: true, composed: true }));
    };
    $("ring").onclick = () => this._moreInfo(this._e.climate || this._e.heater);
    $("spin").onclick = () => {
      this._spin = !this._spin;
      this._scene?.setSpin(this._spin);
      $("spin").classList.toggle("on", this._spin);
    };
    this._spin = true;
    const sw = $("swatches");
    for (const c of PALETTE) { const d = document.createElement("i"); d.style.background = c; d.dataset.c = c; sw.appendChild(d); }
    $("pal").onclick = () => sw.classList.toggle("open");
    sw.onclick = (ev) => {
      const c = ev.target?.dataset?.c;
      if (!c) return;
      this._drawColor = c;
      try { localStorage.setItem(`${this._modeKey()}-color`, c); } catch (_) { /* private mode */ }
      sw.classList.remove("open");
      this._update();
    };
    try { this._drawColor = localStorage.getItem(`${this._modeKey()}-color`) || null; } catch (_) { this._drawColor = null; }
    this._layout();
  }

  _modeKey() {
    return `intouch2-spa-card:${this._config.device || ""}:${this._config.title || ""}`;
  }

  _layout() {
    const main = this.$("main");
    if (this._compact === undefined) {
      let saved = null;
      try { saved = localStorage.getItem(this._modeKey()); } catch (_) { /* private mode */ }
      this._compact = saved ? saved === "compact" : this._config.mode === "compact";
    }
    // The compact panel keeps the drawing on top, unless switched off.
    const drawing = this._config.sections.includes("view") && this._config.compact_view !== false;
    const wanted = this._compact ? (drawing ? ["view", "compact"] : ["compact"]) : this._config.sections;
    for (const [name, el] of Object.entries(this._parts)) if (!wanted.includes(name)) el.remove();
    wanted.forEach((name) => main.appendChild(this._parts[name]));
    this.$("tiles").style.gridTemplateColumns = `repeat(${Math.max(1, Math.min(6, Number(this._config.controls_columns) || 3))},1fr)`;
    this.$("head").hidden = !this._config.title && this._config.collapsible === false;
    this.$("mode").hidden = this._config.collapsible === false;
    if (wanted.includes("view") && this.isConnected) this._startScene();
    else this._stopScene();
  }

  // The 3D code (three.js, most of the card's weight) is loaded only when
  // the drawing is shown.
  async _startScene() {
    if (this._scene || this._loading) return;
    this._loading = true;
    try {
      const { createSpaScene } = await import("./spa-scene.js");
      if (!this.isConnected || !this._config.sections.includes("view") || this._scene) return;
      this._scene = createSpaScene(this.$("view"), {
        model: this._config.model,
        cladding: this._config.cladding,
        floor: this._config.floor,
        backdrop: this._config.backdrop,
        wall: this._config.wall,
        wall_color: this._config.wall_color,
        state: { spin: this._spin },
        onSpinChange: (on) => {
          this._spin = on;
          this.$("spin").classList.toggle("on", on);
        },
      });
      this._update();
    } finally {
      this._loading = false;
    }
  }

  _stopScene() {
    this._scene?.dispose();
    this._scene = null;
  }

  // ---------- state → card ----------
  _update() {
    const hass = this._hass;
    if (!hass || !this._config || !this._root) return;
    const t = texts(hass);
    const $ = this.$;
    const cfg = this._config;
    const devices = spaDevices(hass);
    const deviceId = cfg.device || devices[0]?.[0];
    const deviceName = devices.find(([id]) => id === deviceId)?.[1];
    const e = (this._e = findEntities(hass, deviceId, cfg.entities));
    const st = (id) => (id ? hass.states[id] : undefined);

    $("title").textContent = cfg.title || "";
    $("modeicon").setAttribute("icon", this._compact ? "mdi:arrow-expand" : "mdi:arrow-collapse");
    $("mode").title = this._compact ? t.expand : t.collapse;
    const control = st(e.climate) || st(e.heater);
    const found = !!(control || st(e.light) || e.pumps.length);
    $("msg").hidden = found;
    $("msg").textContent = t.no_spa;
    $("main").hidden = !found;
    if (!found) return;

    // drawing
    const light = st(e.light);
    const climate = st(e.climate);
    const heating = climate ? climate.attributes.hvac_action === "heating" : (st(e.heater)?.state || "").toLowerCase() === "heating";
    const rgb = light?.attributes.rgb_color;
    const hex = (c) => `#${c.map((v) => Number(v).toString(16).padStart(2, "0")).join("")}`;
    const color = rgb ? hex(rgb) : this._drawColor || (Array.isArray(cfg.light_color) ? hex(cfg.light_color) : cfg.light_color || DEFAULT_COLOR);
    // The picker only colours the drawing: it is hidden when the real light has a colour of its own.
    $("pal").classList.toggle("show", !rgb);
    for (const i of $("swatches").children) i.classList.toggle("sel", i.dataset.c.toLowerCase() === color.toLowerCase());
    this._scene?.setModel(cfg.model);
    this._scene?.setCladding(cfg.cladding);
    this._scene?.setSurroundings({ floor: cfg.floor || "stone", backdrop: cfg.backdrop || "evening", wall: cfg.wall || "tiles", wall_color: cfg.wall_color || "cream" });
    this._scene?.setState({ light: light?.state === "on", color, pump: Math.max(0, ...e.pumps.map((id) => pumpLevel(st(id)))), heat: heating });
    $("tag").textContent = t.models[cfg.model] || MODEL_NAMES[cfg.model] || "";
    $("spin").title = t.rotate;
    $("pal").title = t.light_pick;

    // temperature
    const unavailable = !control || control.state === "unavailable";
    const a = control?.attributes || {};
    const unit = hass.config?.unit_system?.temperature || "°C";
    const cur = a.current_temperature;
    const target = this._pending ?? a.temperature;
    const min = a.min_temp ?? 26, max = a.max_temp ?? 40;
    const frac = typeof cur === "number" ? Math.max(0, Math.min(1, (cur - min) / (max - min))) : 0;
    $("arc").setAttribute("stroke-dasharray", `${(151 * frac).toFixed(1)} 201`);
    $("cur").textContent = typeof cur === "number" ? `${cur}°` : "–";
    $("l_target").textContent = t.target;
    $("target").textContent = unavailable ? t.unavailable : typeof target === "number" ? `${target} ${unit}` : "–";
    $("l_heat").textContent = t.heating;
    $("heat").textContent = heating ? t.heating_on : t.heating_off;
    $("heat").className = heating ? "warn" : "";
    $("dn").disabled = $("up").disabled = $("cdn").disabled = $("cup").disabled = unavailable || typeof target !== "number";
    $("ccur").textContent = typeof cur === "number" ? `${cur}°` : "–";
    $("ctarget").textContent = unavailable ? t.unavailable : typeof target === "number" ? `→ ${target}°${heating ? " · " + t.heating_on.toLowerCase() : ""}` : "";
    const active = e.errors.filter((id) => st(id)?.state === "on");
    $("l_err").textContent = t.errors;
    $("err").textContent = active.length ? active.map((id) => shortName(hass, id, deviceName)).join(", ") : t.no_errors;
    $("err").className = active.length ? "err" : "ok";
    $("cnote").textContent = active.length ? `${t.errors}: ${$("err").textContent}` : "";
    $("cnote").className = "note err";
    $("cnote").hidden = !active.length;

    // WaterCare (climate presets)
    const presets = climate?.attributes.preset_modes || [];
    this._renderList($("wc"), presets, (b, mode) => {
      b.textContent = t.watercare[mode] || mode;
      b.classList.toggle("on", climate.attributes.preset_mode === mode);
      b.onclick = () => this._call("climate", "set_preset_mode", { entity_id: e.climate, preset_mode: mode });
    });
    this._parts.watercare.hidden = !presets.length;

    // command tiles, in the configured order
    const tiles = cfg.controls.flatMap((c) => this._tiles(c, e, t, hass, deviceName)).filter((x) => x.id && st(x.id));
    this._renderList($("tiles"), tiles, (b, x) => {
      const s = st(x.id);
      b.className = "tl" + (x.on(s) ? " on" : "");
      b.disabled = s.state === "unavailable";
      b.innerHTML = `<ha-icon></ha-icon><span></span>`;
      b.firstChild.setAttribute("icon", x.icon);
      b.lastChild.textContent = x.sub ? `${x.label} · ${x.sub(s)}` : x.label;
      b.onclick = () => x.tap(s);
    });
    this._parts.controls.hidden = !tiles.length;
    this._renderList($("cicons"), tiles, (b, x) => {
      const s = st(x.id);
      b.className = x.on(s) ? "on" : "";
      b.disabled = s.state === "unavailable";
      b.title = x.sub ? `${x.label} · ${x.sub(s)}` : x.label;
      b.innerHTML = "<ha-icon></ha-icon>";
      b.firstChild.setAttribute("icon", x.icon);
      b.onclick = () => x.tap(s);
    });

    // filtration (read only)
    const rows = [];
    const fc = st(e.filtration_cycles), fs = st(e.filtration_start), fd = st(e.filtration_duration);
    if (fc && fs && fd && fc.state !== "unavailable") {
      const minutes = Number(fd.state);
      const dur = minutes % 60 ? `${Math.floor(minutes / 60)} h ${minutes % 60} min` : `${minutes / 60} h`;
      rows.push([t.filtration, t.filtration_value(fc.state, dur, fs.state), "", e.filtration_start]);
    }
    this._rows($("filtration"), rows);

    // reminders
    const due = [];
    for (const id of e.reminders) {
      const s = st(id);
      if (!s || Number.isNaN(Date.parse(s.state))) continue;
      const days = Math.round((Date.parse(s.state) - Date.now()) / 86400000);
      const name = shortName(hass, id, deviceName).replace(/ due$/, "");
      due.push([t.reminders[name] || name, t.due_in(days), days <= 7 ? "warn" : "", id]);
    }
    this._rows($("reminders"), due);
  }

  /** Tiles for one entry of `controls`: a built-in name or {entity, name, icon}. */
  _tiles(c, e, t, hass, deviceName) {
    const toggle = (id) => () => this._call(id.split(".")[0], "toggle", { entity_id: id });
    const isOn = (s) => s.state === "on";
    if (typeof c === "object") {
      const domain = c.entity.split(".")[0];
      const fmt = (s) => (hass.formatEntityState ? hass.formatEntityState(s) : s.state);
      const s0 = hass.states[c.entity];
      return [{
        id: c.entity,
        icon: c.icon || s0?.attributes.icon || "mdi:gesture-tap",
        label: c.name || (s0 ? shortName(hass, c.entity, deviceName) : c.entity),
        sub: TOGGLE.has(domain) ? null : fmt,
        on: (s) => TOGGLE.has(domain) && isOn(s),
        tap: () => {
          if (TOGGLE.has(domain)) toggle(c.entity)();
          else if (domain === "button" || domain === "input_button") this._call(domain, "press", { entity_id: c.entity });
          else if (domain === "script" || domain === "scene") this._call(domain, "turn_on", { entity_id: c.entity });
          else this._moreInfo(c.entity);
        },
      }];
    }
    const pumpText = (s) => [t.off, t.low, t.high][pumpLevel(s)];
    switch (c) {
      case "pumps":
        return e.pumps.map((id, i) => ({
          id, icon: "mdi:pump", label: e.pumps.length > 1 ? `${t.pump} ${i + 1}` : t.pump, sub: pumpText,
          on: isOn, tap: (s) => this._call(...nextPumpCall(s)),
        }));
      case "light":
        return [{ id: e.light, icon: "mdi:lightbulb", label: t.light, on: isOn, tap: toggle(e.light || "") }];
      case "eco":
        return [{ id: e.eco, icon: "mdi:leaf", label: t.eco, on: isOn, tap: toggle(e.eco || "") }];
      case "standby":
        return [{ id: e.standby, icon: "mdi:power-standby", label: t.standby, on: isOn, tap: toggle(e.standby || "") }];
      case "keypad":
        return [{ id: e.lock, icon: "mdi:lock", label: t.keypad, sub: (s) => s.state, on: () => false, tap: () => this._moreInfo(e.lock) }];
      case "backlight":
        return [{ id: e.backlight, icon: "mdi:brightness-6", label: t.backlight, sub: (s) => s.state, on: () => false, tap: () => this._moreInfo(e.backlight) }];
      default:
        return [];
    }
  }

  _rows(parent, rows) {
    this._renderList(parent, rows, (div, [label, value, cls, id]) => {
      div.className = "r";
      div.innerHTML = "<span></span><b></b>";
      div.firstChild.textContent = label;
      div.lastChild.textContent = value;
      div.lastChild.className = cls;
      div.onclick = id ? () => this._moreInfo(id) : null;
    }, "div");
    parent.hidden = !rows.length;
  }

  _renderList(parent, items, fill, tag = "button") {
    while (parent.children.length > items.length) parent.lastChild.remove();
    while (parent.children.length < items.length) parent.appendChild(document.createElement(tag));
    items.forEach((item, i) => fill(parent.children[i], item));
  }

  // ---------- actions ----------
  _step(dir) {
    const id = this._e.climate || this._e.heater;
    const s = id && this._hass.states[id];
    if (!s) return;
    const a = s.attributes;
    const stepSize = a.target_temp_step || 0.5;
    const base = this._pending ?? a.temperature;
    this._pending = Math.max(a.min_temp, Math.min(a.max_temp, Math.round((base + dir * stepSize) / stepSize) * stepSize));
    this._update();
    clearTimeout(this._timer);
    this._timer = setTimeout(async () => {
      const value = this._pending;
      try {
        await this._call(id.split(".")[0], "set_temperature", { entity_id: id, temperature: value });
      } finally {
        this._pending = undefined;
        this._update();
      }
    }, 900);
  }

  _call(domain, service, data) {
    return this._hass.callService(domain, service, data);
  }

  _moreInfo(entityId) {
    if (!entityId) return;
    this.dispatchEvent(new CustomEvent("hass-more-info", { detail: { entityId }, bubbles: true, composed: true }));
  }
}

customElements.define("intouch2-spa-card", InTouch2SpaCard);

window.customCards = window.customCards || [];
window.customCards.push({
  type: "intouch2-spa-card",
  name: "in.touch2 Spa",
  description: "3D spa with light, pumps and heating, and a control panel.",
  preview: true,
  documentationURL: "https://github.com/giannisigalotti/ha-intouch2-spa",
});

console.info(`%c intouch2-spa-card %c ${VERSION} `, "color:#fff;background:#185FA5;border-radius:3px 0 0 3px", "color:#185FA5;background:#E6F1FB;border-radius:0 3px 3px 0");
