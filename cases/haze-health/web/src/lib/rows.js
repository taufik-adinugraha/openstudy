// Charts as rows of plain HTML, drawn at build time: a label, a track and the value in words. The words keep their size at any
// width, so nothing shrinks on a phone. Every value comes from a record the pages read; nothing here computes a result.
const esc = (s) => String(s ?? "").replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;");
const wrap = (aria, body, o = {}) => `<div class="rw" role="img" aria-label="${esc(aria)}"${o.style ? ` style="${o.style}"` : ""}>${body}</div>`;
const lab = (r) => `<span class="rw-l">${esc(r.label)}${r.sub ? `<small>${esc(r.sub)}</small>` : ""}</span>`;
const row = (r, track) => `<div class="rw-r${r.on ? " on" : ""}${r.cls ? ` ${r.cls}` : ""}">${lab(r)}<span class="rw-t">${track}</span><span class="rw-v">${esc(r.say)}</span></div>`;
const axis = (ticks, at) => `<div class="rw-r rw-x" aria-hidden="true"><span class="rw-l"></span><span class="rw-t">${ticks.map(([v, t]) => `<span${at(v) > 97 ? ' class="end"' : ""} style="left:${at(v)}%">${esc(t)}</span>`).join("")}</span><span class="rw-v"></span></div>`;
const pct = (min, max) => (v) => Math.round(1000 * Math.min(1, Math.max(0, (v - min) / (max - min)))) / 10;

// two models' values on one row, joined: a (ring) and b (filled)
export function pairs(rows, o) {
  const at = pct(o.min ?? 0, o.max);
  return wrap(o.aria, rows.map((r) => { const l = at(Math.min(r.a, r.b)), h = at(Math.max(r.a, r.b));
    return row(r, `<i class="rw-b" style="left:${l}%;width:${Math.max(0.4, h - l)}%"></i><i class="rw-d o" style="left:${at(r.a)}%"></i><i class="rw-d" style="left:${at(r.b)}%"></i>`); }).join("")
    + axis(o.ticks, at), o);
}
// one value against a cloud of others: the others as small dots, a dashed mark, the value as a large dot
export function against(rows, o) {
  const at = pct(o.min, o.max);
  return wrap(o.aria, rows.map((r) => row(r, r.others.map((v) => `<i class="rw-s" style="left:${at(v)}%"></i>`).join("")
    + `<i class="rw-k" style="left:${at(r.mark)}%"></i><i class="rw-d" style="left:${at(r.v)}%"></i>`)).join("") + axis(o.ticks, at), o);
}
// a value with its interval, on a scale that crosses nought
export function intervals(rows, o) {
  const at = pct(o.min, o.max);
  return wrap(o.aria, rows.map((r) => row(r, `<i class="rw-k" style="left:${at(0)}%"></i><i class="rw-w" style="left:${at(r.lo)}%;width:${at(r.hi) - at(r.lo)}%"></i><i class="rw-d" style="left:${at(r.v)}%"></i>`)).join("")
    + axis(o.ticks, at), o);
}
// plain bars from nought
export function plain(rows, o) {
  const at = pct(0, o.max);
  return wrap(o.aria, rows.map((r) => row(r, `<i class="rw-f" style="width:${at(r.v)}%"></i>`)).join(""), o);
}
