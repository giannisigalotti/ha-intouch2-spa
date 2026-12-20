// Visual editor of the card: spa, drawing, panel mode, and which sections
// and command tiles are shown, in which order.
import { BACKDROPS, CLADDING, WALLS, WALL_COLORS, CONTROLS, FLOORS, MODEL_KEYS, MODEL_NAMES, SECTIONS } from "./catalog.js";
import { PLATFORM } from "./entities.js";
import { texts } from "./i18n.js";

const STYLE = `
.box{margin-top:16px}
.box h3{font-size:15px;font-weight:500;margin:0 0 6px}
.item{display:flex;align-items:center;gap:6px;padding:4px 0;border-bottom:1px solid var(--divider-color)}
.item label{flex:1;display:flex;align-items:center;gap:8px;cursor:pointer}
.item button{font:inherit;width:32px;height:32px;border-radius:50%;border:1px solid var(--divider-color);background:transparent;color:var(--primary-text-color);cursor:pointer}
.item button:disabled{opacity:.3;cursor:default}
.hint{font-size:12px;color:var(--secondary-text-color);margin:4px 0}
`;

class InTouch2SpaCardEditor extends HTMLElement {
  setConfig(config) {
    this._config = config;
    this._render();
  }

  set hass(hass) {
    this._hass = hass;
    this._render();
  }

  _emit(config) {
    for (const [k, v] of Object.entries(config)) if (v === "" || v === undefined) delete config[k];
    this._config = config;
    this.dispatchEvent(new CustomEvent("config-changed", { detail: { config }, bubbles: true, composed: true }));
    this._render();
  }

  _schema(t) {
    return [
      { name: "device", selector: { device: { integration: PLATFORM } } },
      { name: "title", selector: { text: {} } },
      { name: "model", selector: { select: { mode: "dropdown", options: MODEL_KEYS.map((k) => ({ value: k, label: t.models[k] || MODEL_NAMES[k] || k })) } } },
      { name: "cladding", selector: { select: { mode: "dropdown", options: Object.keys(CLADDING).map((k) => ({ value: k, label: t.claddings[k] || k })) } } },
      { name: "floor", selector: { select: { mode: "dropdown", options: FLOORS.map((k) => ({ value: k, label: t.floors[k] || k })) } } },
      { name: "backdrop", selector: { select: { mode: "dropdown", options: BACKDROPS.map((k) => ({ value: k, label: t.backdrops[k] || k })) } } },
      { name: "wall", selector: { select: { mode: "dropdown", options: WALLS.map((k) => ({ value: k, label: t.walls[k] || k })) } } },
      { name: "wall_color", selector: { select: { mode: "dropdown", options: Object.keys(WALL_COLORS).map((k) => ({ value: k, label: t.wall_colors[k] || k })) } } },
      { name: "light_color", selector: { color_rgb: {} } },
      { name: "mode", selector: { select: { mode: "dropdown", options: [{ value: "full", label: t.mode_full }, { value: "compact", label: t.mode_compact }] } } },
      { name: "collapsible", selector: { boolean: {} } },
      { name: "compact_view", selector: { boolean: {} } },
      { name: "controls_columns", selector: { number: { min: 1, max: 6, mode: "slider" } } },
    ];
  }

  _render() {
    if (!this._hass || !this._config) return;
    const t = texts(this._hass);
    if (!this._form) {
      this.innerHTML = `<style>${STYLE}</style>`;
      this._form = document.createElement("ha-form");
      this._form.computeLabel = (s) => t[s.name] || s.name;
      this._form.addEventListener("value-changed", (ev) => this._emit({ ...this._config, ...ev.detail.value }));
      this.appendChild(this._form);
      this._sections = this._box(t.sections, t.sections_hint);
      this._controls = this._box(t.controls, t.controls_hint);
      this._add = document.createElement("ha-form");
      this._add.computeLabel = () => t.add_entity;
      this._add.addEventListener("value-changed", (ev) => {
        const entity = ev.detail.value.entity;
        if (!entity) return;
        this._emit({ ...this._config, controls: [...this._list("controls"), { entity }] });
        this._add.data = {};
      });
      this._controls.appendChild(this._add);
    }
    this._form.hass = this._hass;
    this._form.schema = this._schema(t);
    this._form.data = { compact_view: true, light_color: [46, 155, 255], floor: "stone", backdrop: "evening", wall: "tiles", wall_color: "cream", mode: "full", collapsible: true, controls_columns: 3, ...this._config };
    // An older "#rrggbb" text is shown in the colour picker as [r, g, b].
    const lc = this._config.light_color;
    if (typeof lc === "string" && /^#[0-9a-f]{6}$/i.test(lc)) this._form.data = { ...this._form.data, light_color: [1, 3, 5].map((i) => parseInt(lc.slice(i, i + 2), 16)) };
    this._add.hass = this._hass;
    this._add.schema = [{ name: "entity", selector: { entity: {} } }];
    this._add.data = {};

    // Sections: all of them, the shown ones first in their order.
    const shown = this._list("sections");
    this._fillList(this._sections, [...shown, ...SECTIONS.filter((s) => !shown.includes(s))], shown, "sections", (s) => t.section_names[s] || s);
    // Controls: built-in tiles plus added entities.
    const ctl = this._list("controls");
    const key = (c) => (typeof c === "string" ? c : c.entity);
    const extra = CONTROLS.filter((c) => !ctl.includes(c));
    this._fillList(this._controls, [...ctl, ...extra], ctl, "controls", (c) =>
      typeof c === "string" ? t.control_names[c] || c : c.name || this._hass.states[c.entity]?.attributes.friendly_name || c.entity, key);
  }

  /** The configured list, or the default one. */
  _list(name) {
    const all = name === "sections" ? SECTIONS : CONTROLS;
    let list = Array.isArray(this._config[name]) ? [...this._config[name]] : [...all];
    if (name === "sections") {
      if (this._config.show_filtration === false) list = list.filter((s) => s !== "filtration");
      if (this._config.show_reminders === false) list = list.filter((s) => s !== "reminders");
    }
    return list;
  }

  _box(title, hint) {
    const box = document.createElement("div");
    box.className = "box";
    box.innerHTML = `<h3></h3><div class="hint"></div><div class="items"></div>`;
    box.querySelector("h3").textContent = title;
    box.querySelector(".hint").textContent = hint;
    this.appendChild(box);
    return box;
  }

  _fillList(box, items, shown, name, label, key = (x) => x) {
    const list = box.querySelector(".items");
    list.innerHTML = "";
    const shownKeys = shown.map(key);
    items.forEach((item) => {
      const on = shownKeys.includes(key(item));
      const i = shownKeys.indexOf(key(item));
      const row = document.createElement("div");
      row.className = "item";
      row.innerHTML = `<label><input type="checkbox"><span></span></label><button title="↑">↑</button><button title="↓">↓</button>`;
      const [check] = row.getElementsByTagName("input");
      const [up, down] = row.getElementsByTagName("button");
      check.checked = on;
      row.querySelector("span").textContent = label(item);
      up.disabled = !on || i === 0;
      down.disabled = !on || i === shown.length - 1;
      const save = (next) => {
        const config = { ...this._config, [name]: next };
        if (name === "sections") { delete config.show_filtration; delete config.show_reminders; }
        this._emit(config);
      };
      check.onchange = () => save(on ? shown.filter((x) => key(x) !== key(item)) : [...shown, item]);
      const move = (d) => { const next = [...shown]; [next[i], next[i + d]] = [next[i + d], next[i]]; save(next); };
      up.onclick = () => move(-1);
      down.onclick = () => move(1);
      list.appendChild(row);
    });
  }
}

customElements.define("intouch2-spa-card-editor", InTouch2SpaCardEditor);
