// Find the entities of one spa of the in.touch2 Spa integration.
// The card is configured with a device; each role can also be set by hand.

export const PLATFORM = "intouch2_spa";

// Translation keys of the maintenance reminder sensors.
const REMINDER_KEYS = ["rinse_filter_due", "clean_filter_due", "change_water_due", "check_spa_due"];

/** Devices of the integration, as [device_id, name]. */
export function spaDevices(hass) {
  const ids = new Set(
    Object.values(hass.entities || {})
      .filter((e) => e.platform === PLATFORM && e.device_id)
      .map((e) => e.device_id),
  );
  return [...ids].map((id) => [id, hass.devices?.[id]?.name_by_user || hass.devices?.[id]?.name || id]);
}

const has = (state, word) =>
  state.entity_id.includes(word) || (state.attributes.friendly_name || "").toLowerCase().includes(word);

/**
 * Roles of the card → entity ids. `overrides` (config.entities) wins.
 * Entities are matched by domain and, where a domain holds several, by
 * their id or name, so a renamed entity may need an override.
 */
export function findEntities(hass, deviceId, overrides = {}) {
  const regs = Object.values(hass.entities || {}).filter(
    (e) => e.platform === PLATFORM && (!deviceId || e.device_id === deviceId) && !e.hidden,
  );
  const states = regs.map((e) => hass.states[e.entity_id]).filter(Boolean);
  const reg = Object.fromEntries(regs.map((e) => [e.entity_id, e]));
  const of = (domain) => states.filter((s) => s.entity_id.startsWith(domain + ".")).sort((a, b) => a.entity_id.localeCompare(b.entity_id));
  const byKey = (key) => regs.find((e) => e.translation_key === key)?.entity_id;

  const switches = of("switch");
  const selects = of("select");
  const found = {
    climate: of("climate")[0]?.entity_id,
    heater: of("water_heater").find((s) => !has(s, "steam"))?.entity_id,
    light: of("light")[0]?.entity_id,
    pumps: of("fan").map((s) => s.entity_id),
    // By translation key first (names are translated, so ids and names may be
    // in any language); the English words are the fallback for old entries.
    standby: byKey("standby") || switches.find((s) => has(s, "standby"))?.entity_id,
    eco: byKey("economy_mode") || switches.find((s) => has(s, "econom"))?.entity_id,
    lock: byKey("lock_mode") || selects.find((s) => has(s, "lock"))?.entity_id,
    backlight: byKey("keypad_backlight") || selects.find((s) => has(s, "backlight"))?.entity_id,
    errors: of("binary_sensor")
      .filter((s) => s.attributes.device_class === "problem")
      .map((s) => s.entity_id),
    reminders: of("sensor")
      .filter((s) => s.attributes.device_class === "timestamp" && (REMINDER_KEYS.includes(reg[s.entity_id]?.translation_key) || s.entity_id.endsWith("_due")))
      .map((s) => s.entity_id),
    filtration_cycles: byKey("filtration_cycles"),
    filtration_start: byKey("filtration_start"),
    filtration_duration: byKey("filtration_duration"),
  };
  for (const [role, value] of Object.entries(overrides || {})) {
    if (value) found[role] = role === "pumps" || role === "errors" || role === "reminders" ? [].concat(value) : value;
  }
  found._reg = reg;
  return found;
}

/** Name of an entity without the spa name in front. */
export function shortName(hass, entityId, deviceName) {
  const name = hass.states[entityId]?.attributes.friendly_name || entityId;
  return deviceName && name.startsWith(deviceName + " ") ? name.slice(deviceName.length + 1) : name;
}

/** Pump speed for the drawing: 0 off, 1 low, 2 high. */
export function pumpLevel(state) {
  if (!state || state.state !== "on") return 0;
  const mode = (state.attributes.preset_mode || "").toUpperCase();
  if (mode === "HI" || mode === "HIGH") return 2;
  if (mode === "LO" || mode === "LOW") return 1;
  const pct = state.attributes.percentage;
  if (typeof pct === "number") return pct > 50 ? 2 : 1;
  return 2;
}

/** Next speed when the pump tile is tapped: off → low → high → off. */
export function nextPumpCall(state) {
  const id = state.entity_id;
  const modes = (state.attributes.preset_modes || []).filter((m) => m.toUpperCase() !== "OFF");
  if (state.state !== "on") {
    return modes.length ? ["fan", "set_preset_mode", { entity_id: id, preset_mode: modes[0] }] : ["fan", "turn_on", { entity_id: id }];
  }
  const i = modes.indexOf(state.attributes.preset_mode);
  if (modes.length && i >= 0 && i < modes.length - 1) {
    return ["fan", "set_preset_mode", { entity_id: id, preset_mode: modes[i + 1] }];
  }
  return ["fan", "turn_off", { entity_id: id }];
}
