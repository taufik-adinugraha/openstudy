// Charts the transport page adds to the shared lib/story-charts.js, drawn at build time as plain SVG strings in the same
// conventions (role="img", an aria-label, keyboard-readable `data-tip` marks, text in ink tokens).
import { scaleLinear } from "d3";
import { f } from "./fmt-page.js";

const esc = (s) => String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;");
const r1 = (x) => Math.round(x * 10) / 10;

// A week of hours as a grid: one row a day, one cell an hour, each cell in one of six steps of one hue by its value.
// cells: [{row, col, v, tip}], rows: [labels], o.cols: 24, o.steps: [edges between the six steps], o.top: the cell to ring
export function heat(cells, rows, o = {}) {
  const W = o.W ?? 640, cols = o.cols ?? 24, lw = o.narrow ? 34 : 44, ch = o.narrow ? 18 : 22, top = 18, bottom = 4;
  const cw = (W - lw - 4) / cols, H = top + rows.length * (ch + 2) + bottom;
  const q = (v) => { const e = o.steps ?? [10, 25, 40, 60, 90]; let k = 0; while (k < e.length && v >= e[k]) k++; return `q${k}`; };
  let s = "";
  for (let c = 0; c < cols; c += o.narrow ? 6 : 3) s += `<text class="tick" x="${r1(lw + c * cw + cw / 2)}" y="12" text-anchor="middle">${esc((o.colLabel ?? String)(c))}</text>`;
  rows.forEach((lab, i) => { s += `<text class="row-label" x="${lw - 6}" y="${r1(top + i * (ch + 2) + ch / 2 + 4)}" text-anchor="end">${esc(lab)}</text>`; });
  for (const c of cells) {
    const x = lw + c.col * cw, y = top + c.row * (ch + 2);
    const ring = o.top && o.top.row === c.row && o.top.col === c.col;
    s += `<rect class="heat-c ${q(c.v)}${ring ? " top" : ""}" x="${r1(x)}" y="${r1(y)}" width="${r1(cw)}" height="${ch}" rx="2" data-tip="${esc(c.tip)}"/>`;
  }
  return `<svg class="chart heat" viewBox="0 0 ${W} ${r1(H)}" role="img" tabindex="0" aria-label="${esc((o.aria ?? "") + " Arrow keys read each hour.")}">${s}</svg>`;
}

// A share on its way to a target: the measured points joined, and a dashed straight line from the first point to the
// target year. pts: [{x, y, tip}], path: [{x, y}], target {x, y, label}
export function pathChart(pts, path, target, o = {}) {
  const W = o.W ?? 640, H = o.H ?? (o.narrow ? 250 : 280);
  const m = { t: 22, r: o.narrow ? 40 : 64, b: 28, l: o.narrow ? 34 : 44 };
  const x0 = Math.min(...pts.map((p) => p.x)), x1 = target.x;
  const x = scaleLinear().domain([x0, x1]).range([m.l, W - m.r]);
  const y = scaleLinear().domain([0, Math.max(target.y, ...pts.map((p) => p.y))]).nice(5).range([H - m.b, m.t]);
  let s = "";
  for (const t of y.ticks(o.narrow ? 4 : 5)) {
    s += `<line class="grid${t === 0 ? " zero" : ""}" x1="${m.l}" x2="${W - m.r}" y1="${r1(y(t))}" y2="${r1(y(t))}"/>`;
    s += `<text class="tick" x="${m.l - 6}" y="${r1(y(t)) + 4}" text-anchor="end">${esc(`${t}%`)}</text>`;
  }
  for (let t = x0; t <= x1; t += o.narrow ? 2 : 1) s += `<text class="tick" x="${r1(x(t))}" y="${H - 8}" text-anchor="middle">${o.narrow ? `’${String(t).slice(2)}` : t}</text>`;
  s += `<path class="ln k-mute dash" d="${path.map((p, i) => `${i ? "L" : "M"}${r1(x(p.x))} ${r1(y(p.y))}`).join("")}"/>`;
  s += `<circle class="pt k-mute" cx="${r1(x(target.x))}" cy="${r1(y(target.y))}" r="4.5"/>`;
  s += `<text class="note strong" x="${r1(x(target.x) - 6)}" y="${r1(y(target.y) - 10)}" text-anchor="end">${esc(target.label)}</text>`;
  s += `<path class="ln k-1" d="${pts.map((p, i) => `${i ? "L" : "M"}${r1(x(p.x))} ${r1(y(p.y))}`).join("")}"/>`;
  for (const p of pts) s += `<circle class="pt k-1" cx="${r1(x(p.x))}" cy="${r1(y(p.y))}" r="${p.big ? 5 : 3.6}"/>`;
  for (const n of o.notes ?? []) s += `<text class="note${n.strong ? " strong" : ""}" x="${r1(x(n.x) + (n.dx ?? 0))}" y="${r1(y(n.y) + (n.dy ?? 0))}" text-anchor="${n.anchor ?? "start"}">${esc(n.text)}</text>`;
  const xs = pts.map((p) => x(p.x));
  pts.forEach((p, i) => {
    const a = i ? (xs[i - 1] + xs[i]) / 2 : m.l, b = i < xs.length - 1 ? (xs[i] + xs[i + 1]) / 2 : xs[i] + 24;
    s += `<rect class="hit" x="${r1(a)}" y="${m.t}" width="${r1(Math.max(1, b - a))}" height="${r1(H - m.b - m.t)}" data-tip="${esc(p.tip)}"/>`;
  });
  return `<svg class="chart path" viewBox="0 0 ${W} ${r1(H)}" role="img" tabindex="0" aria-label="${esc((o.aria ?? "") + " Arrow keys read each mark.")}">${s}</svg>`;
}
export { f };
