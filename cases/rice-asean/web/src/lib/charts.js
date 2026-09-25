// Static SVG charts, drawn at build time from the exported records. No figure lives here:
// every value arrives as an argument. Every chart ships with a table on the page.
//
// Text size: the viewBox is W units wide and the chart is shown at most MAXW px wide and at
// least the phone column (about 358 px at a 390 px screen). Text of FS units then lands between
// FS * 358 / W (>= 11 px) and FS * MAXW / W on screen.
export const W = 440;
export const FS = 16;
export const MAXW = 620;

/** 300000 -> "300k", 1500000 -> "1.5M"; small numbers unchanged. */
export function abbr(v) {
  const a = Math.abs(v);
  if (a >= 1e6) return `${+(v / 1e6).toFixed(1)}M`;
  if (a >= 1e4) return `${+(v / 1e3).toFixed(0)}k`;
  if (a >= 1e3) return `${+(v / 1e3).toFixed(1)}k`;
  return String(+v.toFixed(2));
}
const MON = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"];
/** "2025-10" -> "Oct 25". */
export const monthLabel = (ym) => `${MON[Number(String(ym).slice(5, 7)) - 1]} ${String(ym).slice(2, 4)}`;

const esc = (s) => String(s ?? "").replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;");
const r1 = (x) => Math.round(x * 10) / 10;

export function niceTicks(lo, hi, count = 5) {
  const span = hi - lo || 1;
  const step0 = span / count;
  const mag = 10 ** Math.floor(Math.log10(step0));
  const step = [1, 2, 2.5, 5, 10].map((k) => k * mag).find((s) => span / s <= count) ?? 10 * mag;
  const out = [];
  for (let v = Math.ceil(lo / step - 1e-9) * step; v <= hi + 1e-9; v += step) out.push(+v.toFixed(10));
  return out;
}

const svg = (h, label, body) =>
  `<svg class="chart" viewBox="0 0 ${W} ${h}" role="img" aria-label="${esc(label)}" style="max-width:${MAXW}px" font-size="${FS}">${body}</svg>`;

const text = (x, y, s, { anchor = "start", fill = "var(--ink-muted)", weight = 400, size = FS } = {}) =>
  `<text x="${r1(x)}" y="${r1(y)}" text-anchor="${anchor}" fill="${fill}" font-weight="${weight}" font-size="${size}">${esc(s)}</text>`;

/** Horizontal bars for values in [min, max] with labelled reference lines (e.g. pass marks). */
export function hbars({ rows, min = -1, max = 1, refs = [], label, fmt = (v) => v.toFixed(2), color = "var(--s-radar)", median = null }) {
  const lw = 160, pad = 10, rowH = 32, top = 38 + Math.max(0, refs.length - 1) * (FS + 2);
  const x0 = lw + pad, x1 = W - 16;
  const sx = (v) => x0 + ((v - min) / (max - min)) * (x1 - x0);
  const h = top + rows.length * rowH + 30;
  let b = "";
  for (const t of niceTicks(min, max, 4)) {
    b += `<line x1="${r1(sx(t))}" x2="${r1(sx(t))}" y1="${top - 6}" y2="${h - 26}" stroke="var(--hairline)" />`;
    b += text(sx(t), h - 8, fmt(t).replace(/\.?0+$/, "") || "0", { anchor: "middle" });
  }
  refs.forEach((r, k) => {
    const x = sx(r.v);
    b += `<line x1="${r1(x)}" x2="${r1(x)}" y1="${top - 10}" y2="${h - 26}" stroke="var(--ink-muted)" stroke-dasharray="4 3" />`;
    // keep the label inside the chart (estimated width), one line per mark
    const w = String(r.label).length * FS * 0.55;
    const anchor = x + w / 2 > W - 4 ? "end" : x - w / 2 < 4 ? "start" : "middle";
    const lx = anchor === "end" ? Math.min(x + 4, W - 4) : anchor === "start" ? Math.max(x - 4, 4) : x;
    b += text(lx, top - 16 - k * (FS + 2), r.label, { anchor, size: FS });
  });
  const z = sx(Math.max(min, Math.min(max, 0)));
  rows.forEach((r, i) => {
    const y = top + i * rowH;
    b += text(lw, y + rowH / 2 + 5, r.label, { anchor: "end", fill: "var(--ink)" });
    if (r.value == null) {
      b += text(x0 + 4, y + rowH / 2 + 5, r.none || "no value", {});
      return;
    }
    const xv = sx(Math.max(min, Math.min(max, r.value)));
    const xa = Math.min(z, xv), wv = Math.max(2, Math.abs(xv - z));
    b += `<rect x="${r1(xa)}" y="${y + 7}" width="${r1(wv)}" height="${rowH - 14}" rx="3" fill="${r.color || color}"><title>${esc(r.label)}: ${esc(fmt(r.value))}</title></rect>`;
    const right = r.value >= 0;
    b += text(right ? xv + 5 : xv - 5, y + rowH / 2 + 5, fmt(r.value), { anchor: right ? "start" : "end", fill: "var(--ink)", size: FS });
  });
  b += `<line x1="${r1(z)}" x2="${r1(z)}" y1="${top - 6}" y2="${h - 26}" stroke="var(--ink-muted)" />`;
  if (median != null) {
    const xm = sx(Math.max(min, Math.min(max, median)));
    b += `<line x1="${r1(xm)}" x2="${r1(xm)}" y1="${top - 4}" y2="${h - 26}" stroke="var(--ink)" stroke-width="2.5" />`;
    b += text(xm + 92 > W ? xm - 4 : xm + 4, h - 30, `median ${fmt(median)}`, { anchor: xm + 92 > W ? "end" : "start", fill: "var(--ink)", size: FS });
  }
  return svg(h, label, b);
}

/** Line chart over categorical x (months); several series on one y axis, with a legend. */
export function lines({ x, series, label, yLabel, fmt = (v) => v.toFixed(2), every = 3, ymin = null }) {
  const left = 60, right = 14, top = 40, bottom = 50, h = 300;
  const all = series.flatMap((s) => s.values).filter((v) => v != null && isFinite(v));
  let lo = ymin ?? Math.min(0, ...all), hi = Math.max(...all, lo + 1e-9);
  const ticks = niceTicks(lo, hi, 4);
  if (ticks[ticks.length - 1] < hi) ticks.push(+(ticks[ticks.length - 1] + (ticks[1] - ticks[0])).toFixed(10));
  lo = Math.min(lo, ticks[0]); hi = Math.max(hi, ticks[ticks.length - 1]);
  const sx = (i) => left + (x.length > 1 ? (i / (x.length - 1)) * (W - left - right) : 0);
  const sy = (v) => h - bottom - ((v - lo) / (hi - lo)) * (h - top - bottom);
  let b = "";
  for (const t of ticks) {
    b += `<line x1="${left}" x2="${W - right}" y1="${r1(sy(t))}" y2="${r1(sy(t))}" stroke="var(--hairline)" />`;
    b += text(left - 6, sy(t) + 5, fmt(t), { anchor: "end" });
  }
  x.forEach((lab, i) => {
    const last = i === x.length - 1;
    if (i % every === 0 || (last && i % every >= Math.ceil(every / 2)))
      b += text(sx(i), h - bottom + 22, lab, { anchor: last ? "end" : i === 0 ? "start" : "middle", size: FS });
  });
  if (yLabel) b += text(left, 16, yLabel, { size: FS });
  let lx = left;
  series.forEach((s) => {
    const pts = s.values.map((v, i) => (v == null ? null : [sx(i), sy(v)]));
    const d = pts.map((p, i) => (p ? `${pts[i - 1] ? "L" : "M"}${r1(p[0])},${r1(p[1])}` : "")).join("");
    b += `<path d="${d}" fill="none" stroke="${s.color}" stroke-width="2" ${s.dash ? `stroke-dasharray="${s.dash}"` : ""} />`;
    pts.forEach((p, i) => { if (p) b += `<circle cx="${r1(p[0])}" cy="${r1(p[1])}" r="4" fill="${s.color}" stroke="var(--surface)" stroke-width="2"><title>${esc(s.name)}, ${esc(x[i])}: ${esc(fmt(s.values[i]))}</title></circle>`; });
    b += `<line x1="${lx}" x2="${lx + 18}" y1="${h - 10}" y2="${h - 10}" stroke="${s.color}" stroke-width="3" ${s.dash ? `stroke-dasharray="${s.dash}"` : ""} />`;
    b += text(lx + 24, h - 5, s.name, { fill: "var(--ink)", size: FS });
    lx += 38 + s.name.length * 9;
  });
  return svg(h, label, b);
}

/** Scatter with an optional y = x line; both axes share a scale. */
export function scatter({ points, label, xLabel, yLabel, diag = true, fmt = (v) => String(Math.round(v)), color = "var(--s-agency)" }) {
  const left = 52, right = 16, top = 30, bottom = 48, h = 360;
  const vals = points.flatMap((p) => [p.x, p.y]).filter((v) => v != null && isFinite(v));
  let lo = Math.min(...vals), hi = Math.max(...vals);
  const tk = niceTicks(lo, hi, 5);
  if (tk[tk.length - 1] < hi) tk.push(+(tk[tk.length - 1] + (tk[1] - tk[0])).toFixed(10));
  lo = Math.min(lo, tk[0]); hi = Math.max(hi, tk[tk.length - 1]);
  const sx = (v) => left + ((v - lo) / (hi - lo)) * (W - left - right);
  const sy = (v) => h - bottom - ((v - lo) / (hi - lo)) * (h - top - bottom);
  let b = "";
  for (const t of tk) {
    b += `<line x1="${left}" x2="${W - right}" y1="${r1(sy(t))}" y2="${r1(sy(t))}" stroke="var(--hairline)" />`;
    b += text(left - 6, sy(t) + 5, fmt(t), { anchor: "end" });
    b += text(sx(t), h - bottom + 20, fmt(t), { anchor: "middle" });
  }
  if (diag) b += `<line x1="${r1(sx(lo))}" y1="${r1(sy(lo))}" x2="${r1(sx(hi))}" y2="${r1(sy(hi))}" stroke="var(--ink-muted)" stroke-dasharray="4 3" />`;
  for (const p of points) {
    if (p.x == null || p.y == null) continue;
    b += `<circle cx="${r1(sx(p.x))}" cy="${r1(sy(p.y))}" r="5" fill="${p.color || color}" stroke="var(--surface)" stroke-width="2"><title>${esc(p.label)}: ${esc(fmt(p.x))}, ${esc(fmt(p.y))}</title></circle>`;
  }
  b += text(left, 16, yLabel, { size: FS });
  b += text(W - right, h - 6, xLabel, { anchor: "end", size: FS });
  return svg(h, label, b);
}

/** Vertical bars over categories (counts or hectares). */
export function vbars({ cats, values, label, fmt = abbr, color = "var(--s-radar)", every = 1, yLabel }) {
  const left = 58, right = 12, top = 34, bottom = 44, h = 260;
  const hi = Math.max(...values, 1e-9);
  const tk = niceTicks(0, hi, 4);
  if (tk[tk.length - 1] < hi) tk.push(+(tk[tk.length - 1] + (tk[1] - tk[0])).toFixed(10));
  const top_ = tk[tk.length - 1];
  const bw = (W - left - right) / cats.length;
  const sy = (v) => h - bottom - (v / top_) * (h - top - bottom);
  let b = "";
  for (const t of tk) {
    b += `<line x1="${left}" x2="${W - right}" y1="${r1(sy(t))}" y2="${r1(sy(t))}" stroke="var(--hairline)" />`;
    b += text(left - 6, sy(t) + 5, fmt(t), { anchor: "end" });
  }
  cats.forEach((c, i) => {
    const v = values[i] || 0;
    const x = left + i * bw + 1;
    b += `<rect x="${r1(x)}" y="${r1(sy(v))}" width="${r1(Math.max(1, bw - 2))}" height="${r1(sy(0) - sy(v))}" rx="2" fill="${color}"><title>${esc(c)}: ${esc(fmt(v))}</title></rect>`;
    const last = i === cats.length - 1;
    if (i % every === 0 || (last && i % every >= Math.ceil(every / 2)))
      b += text(x + bw / 2, h - bottom + 22, c, { anchor: last ? "end" : "middle", size: FS });
  });
  if (yLabel) b += text(left, 16, yLabel, { size: FS });
  return svg(h, label, b);
}

/** Dots at unit points, coloured by a binned value; units still waiting are hollow rings. */
export function dotmap({ points, label, breaks, ramp, box }) {
  const [w0, s0, e0, n0] = box;
  const kx = Math.cos(((s0 + n0) / 2) * Math.PI / 180);
  const aspect = ((n0 - s0) / ((e0 - w0) * kx));
  const pad = 10, iw = W - 2 * pad, ih = Math.min(420, Math.max(160, iw * aspect));
  const sc = Math.min(iw / ((e0 - w0) * kx), ih / (n0 - s0));
  const ox = pad + (iw - (e0 - w0) * kx * sc) / 2, oy = pad + (ih - (n0 - s0) * sc) / 2;
  const px = (lon) => ox + (lon - w0) * kx * sc, py = (lat) => oy + (n0 - lat) * sc;
  let b = "";
  const bin = (d) => breaks.filter((x) => d >= x).length;
  for (const p of points) {
    if (p.lon == null) continue;
    const cx = r1(px(p.lon)), cy = r1(py(p.lat));
    if (p.days == null) b += `<circle cx="${cx}" cy="${cy}" r="4" fill="none" stroke="var(--idle)" stroke-width="1.6"><title>${esc(p.name || p.unit_id)}: not started</title></circle>`;
    else b += `<circle cx="${cx}" cy="${cy}" r="5" fill="${ramp[Math.min(ramp.length - 1, bin(p.days))]}" stroke="var(--surface)" stroke-width="1"><title>${esc(p.name || p.unit_id)}: ${esc(p.tip ?? p.days)}</title></circle>`;
  }
  return svg(ih + 2 * pad, label, b);
}
