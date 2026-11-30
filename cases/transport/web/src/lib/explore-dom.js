// What the dashboard's tools share in the browser: the data written into the page, small DOM and SVG builders, scales,
// number formats (the page's own, lib/fmt-page.js), the chip groups and a chart frame that redraws at the width it has.
// Text is always set with textContent. Charts carry class "chart" and `data-tip` marks, so the page's one tooltip
// (lib/tips.js) serves them under the pointer and on the arrow keys.
import { f, int, pct, word, join } from "./fmt-page.js";
export { f, int, pct, word, join };
export const Word = (k) => { const w = word(k); return w[0].toUpperCase() + w.slice(1); };

const NS = "http://www.w3.org/2000/svg";
let DATA = null;
export const data = () => (DATA ??= JSON.parse(document.getElementById("xd-data")?.textContent || "{}"));

export const h = (tag, attrs = {}, kids = []) => {
  const e = document.createElement(tag);
  for (const [k, v] of Object.entries(attrs)) { if (v == null || v === false) continue; if (k === "text") e.textContent = v; else if (k === "class") e.className = v; else e.setAttribute(k, v === true ? "" : v); }
  for (const c of [].concat(kids)) if (c != null && c !== false) e.append(c);
  return e;
};
export const s = (tag, attrs = {}, text) => {
  const e = document.createElementNS(NS, tag);
  for (const [k, v] of Object.entries(attrs)) if (v != null && v !== false) e.setAttribute(k, v);
  if (text != null) e.textContent = text;
  return e;
};
export const r1 = (x) => Math.round(x * 10) / 10;
export const rp = (v) => `Rp ${int(v)}`;
export const rpM = (v, d = 1) => `Rp ${f(v / 1e6, d)} million`;
export const mil = (v, d = 1) => (Math.abs(v) >= 1e6 ? `${f(v / 1e6, d)} million` : int(v));
export const lower = (ratio) => (ratio <= 1 ? `${f((1 - ratio) * 100, 0)}% lower` : `${f((ratio - 1) * 100, 0)}% higher`);
export const hourSaid = (hh) => (hh === 0 ? "midnight" : hh < 12 ? `${hh} am` : hh === 12 ? "noon" : `${hh - 12} pm`);
export const MONTHS = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"];
export const ymSaid = (ym) => `${MONTHS[Number(ym.slice(5, 7)) - 1]} ${ym.slice(0, 4)}`;

export const lin = (d0, d1, a, b) => (v) => a + ((v - d0) / (d1 - d0 || 1)) * (b - a);
// round tick values between lo and hi, about n of them
export const ticks = (lo, hi, n = 5) => {
  const span = hi - lo || 1, raw = span / n, mag = 10 ** Math.floor(Math.log10(raw)), norm = raw / mag;
  const step = (norm >= 5 ? 10 : norm >= 2 ? 5 : norm >= 1 ? 2 : 1) * mag, out = [];
  for (let v = Math.ceil(lo / step) * step; v <= hi + step * 1e-6; v += step) out.push(Math.round(v / step) * step);
  return out;
};
export const niceMax = (v, n = 5) => { const t = ticks(0, v, n); const step = t[1] - t[0] || 1; return t[t.length - 1] >= v ? t[t.length - 1] : t[t.length - 1] + step; };

// A group of chips. single: one pressed at a time; otherwise each toggles (never leaving none). Calls back with the keys.
export function chips(group, onChange, { single = true } = {}) {
  if (!group) return () => [];
  const bs = [...group.querySelectorAll("button[data-v]")];
  const on = () => bs.filter((b) => b.getAttribute("aria-pressed") === "true" && !b.disabled).map((b) => b.dataset.v);
  for (const b of bs) b.addEventListener("click", () => {
    if (single) for (const x of bs) x.setAttribute("aria-pressed", x === b ? "true" : "false");
    else { const was = b.getAttribute("aria-pressed") === "true"; if (was && on().length === 1) return; b.setAttribute("aria-pressed", was ? "false" : "true"); }
    onChange(single ? on()[0] : on());
  });
  return on;
}

// A chart that fills its host and is drawn again when the host's width changes. draw(width, narrow) returns an <svg>.
export function frame(host, draw) {
  if (!host) return () => {};
  let w = 0;
  const paint = () => { const now = Math.max(280, Math.round(host.clientWidth || 640)); w = now; host.replaceChildren(draw(now, now < 520)); };
  if ("ResizeObserver" in window) new ResizeObserver(() => { const now = Math.max(280, Math.round(host.clientWidth || 640)); if (Math.abs(now - w) > 4) paint(); }).observe(host);
  paint();
  return paint;
}
export const svg = (W, H, cls, aria) => s("svg", { class: `chart ${cls}`, viewBox: `0 0 ${W} ${r1(H)}`, role: "img", tabindex: "0", "aria-label": `${aria} Arrow keys read each mark.` });

// the numbers behind a chart, as a table inside its <details>
export function table(host, caption, head, rows) {
  if (!host) return;
  const t = h("table", { class: "vals" }, [h("caption", { text: caption }),
    h("thead", {}, h("tr", {}, head.map((x) => h("th", { scope: "col", text: x })))),
    h("tbody", {}, rows.map((r) => h("tr", {}, r.map((c, i) => h(i ? "td" : "th", i ? { text: String(c) } : { scope: "row", text: String(c) })))))]);
  host.replaceChildren(t);
}
// a legend: [[class, label, shape]] with shape "k-sw" (a fill), "k-ln" (a line) or "k-ref" (a dashed line)
export function legend(host, items) {
  if (!host) return;
  host.replaceChildren(...items.map(([cls, lab, shape = "k-sw"]) => h("li", {}, [h("i", { class: `${shape} ${cls}` }), lab])));
}
// a sentence with its key figures in bold: parts are strings, or [string] for a bold run
export function say(host, parts) {
  if (!host) return;
  host.replaceChildren(...parts.map((p) => (Array.isArray(p) ? h("b", { text: p[0] }) : document.createTextNode(p))));
}
