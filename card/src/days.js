/** Calendar days from today to a due day given as its midnight (any hour of today counts the same). */
export function daysUntil(due, now = new Date()) {
  const today = new Date(now.getFullYear(), now.getMonth(), now.getDate());
  return Math.round((Date.parse(due) - today.getTime()) / 86400000);
}
