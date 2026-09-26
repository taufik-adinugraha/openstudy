// Charts for air-ASEAN, drawn at build time as plain SVG strings.
//
// Every value comes from the records export_web.py wrote; nothing here computes a result. Measured
// values are drawn in ink (filled dots), modelled ones in colour, and the three rungs of the ladder also
// differ in shape (circle, square, diamond), so identity never rests on colour alone. Each chart is an
// <svg role="img"> with an aria-label, one hover/keyboard target per mark carrying `data-tip` (lib/tip.js),
// and a data table beside it on the page. Text sizes are chosen so that, at the width each chart is shown,
// no label falls below 11 px on screen.
import { scaleLinear, scaleBand, line as d3line, area as d3area } from "d3";
import { f, pc, dshort, mshort, UG } from "./fmt.js";

const esc = (s) => String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;");
const r1 = (x) => Math.round(x * 10) / 10;
const KEYS = " Arrow keys read each mark.";
export const RUNG_SHAPE = { m0: "circle", m1: "square", m2: "diamond" };

export function mark(shape, x, y, s, cls, tip = "") {
  const t = tip ? ` data-tip="${esc(tip)}"` : "";
  if (shape === "square") return `<rect class="${cls}" x="${r1(x - s)}" y="${r1(y - s)}" width="${r1(2 * s)}" height="${r1(2 * s)}"${t}/>`;
  if (shape === "diamond") return `<path class="${cls}" d="M${r1(x)} ${r1(y - s * 1.35)}L${r1(x + s * 1.35)} ${r1(y)}L${r1(x)} ${r1(y + s * 1.35)}L${r1(x - s * 1.35)} ${r1(y)}Z"${t}/>`;
  if (shape === "tri") return `<path class="${cls}" d="M${r1(x)} ${r1(y - s)}L${r1(x + s)} ${r1(y + s * 0.8)}L${r1(x - s)} ${r1(y + s * 0.8)}Z"${t}/>`;
  return `<circle class="${cls}" cx="${r1(x)}" cy="${r1(y)}" r="${r1(s)}"${t}/>`;
}

// One city's window: the 80% range as a band, the central estimate as a line, the ground and the live
// feed where they exist, and a tick above each day flagged unlike training.
export function panel(p, rung, { W = 360, H = 200, label = "", pct = "" } = {}) {
  const m = { t: 34, r: 10, b: 26, l: 38 };
  const days = p.days;
  const vals = days.flatMap((d) => [d.hi, d.est, d.ground, d.live]).filter((v) => v != null && isFinite(v));
  const ymax = Math.max(10, ...vals) * 1.05;
  const x = scaleLinear().domain([0, days.length - 1]).range([m.l, W - m.r]);
  const y = scaleLinear().domain([0, ymax]).nice(4).range([H - m.b, m.t]);
  let s = "";
  for (const t of y.ticks(4)) {
    s += `<line class="grid${t === 0 ? " zero" : ""}" x1="${m.l}" x2="${W - m.r}" y1="${r1(y(t))}" y2="${r1(y(t))}"/>`;
    s += `<text class="tick" x="${m.l - 5}" y="${r1(y(t)) + 4}" text-anchor="end">${t}</text>`;
  }
  days.forEach((d, i) => {
    if (d.date.slice(8, 10) === "01" || i === 0) {
      s += `<line class="xtick" x1="${r1(x(i))}" x2="${r1(x(i))}" y1="${H - m.b}" y2="${H - m.b + 4}"/>`;
      s += `<text class="tick" x="${r1(x(i))}" y="${H - m.b + 17}" text-anchor="${i === 0 ? "start" : "middle"}">${mshort(d.date)}</text>`;
    }
  });
  const ok = (d) => d.lo != null && d.hi != null && isFinite(d.lo) && isFinite(d.hi);
  const band = d3area().defined(ok).x((_, i) => x(i)).y0((d) => y(Math.max(0, d.lo))).y1((d) => y(Math.min(ymax, d.hi)));
  s += `<path class="band r-${rung}" d="${band(days)}"/>`;
  const ln = d3line().defined((d) => d.est != null && isFinite(d.est)).x((_, i) => x(i)).y((d) => y(d.est));
  s += `<path class="ln r-${rung}" d="${ln(days)}"/>`;
  days.forEach((d, i) => {
    if (d.flag) s += `<line class="flagtick" x1="${r1(x(i))}" x2="${r1(x(i))}" y1="${m.t - 10}" y2="${m.t - 3}"/>`;
    if (d.ground != null && isFinite(d.ground)) s += mark("circle", x(i), y(d.ground), 2.6, "pt-measured");
    if (d.live != null && isFinite(d.live)) s += mark("diamond", x(i), y(d.live), 2.8, "pt-live");
  });
  const step = (W - m.l - m.r) / Math.max(1, days.length - 1);
  days.forEach((d, i) => {
    const lines = [dshort(d.date) + " " + d.date.slice(0, 4),
      d.est != null ? `estimate ${f(d.est, 1)} ${UG}` : "no estimate (no model input)",
      d.lo != null ? `${pct}% range ${f(Math.max(0, d.lo), 1)}–${f(d.hi, 1)}` : null,
      d.ground != null ? `measured ${f(d.ground, 1)}` : null,
      d.live != null ? `live feed ${f(d.live, 1)}` : null,
      d.flag ? "unlike the training days" : null].filter(Boolean);
    s += `<rect class="hit" x="${r1(x(i) - step / 2)}" y="${m.t}" width="${r1(step)}" height="${H - m.t - m.b}" data-tip="${esc(lines.join("\n"))}"/>`;
  });
  s += `<text class="axis-label" x="${m.l - 5}" y="12" text-anchor="end">${esc(UG)}</text>`;
  const aria = `${label}: daily estimates with their ${pct}% range${p.ground_days ? ", measured values as dots" : ""}${p.live_days ? ", live-feed values as diamonds" : ""}.${KEYS}`;
  return `<svg class="chart panel" viewBox="0 0 ${W} ${H}" role="img" tabindex="0" aria-label="${esc(aria)}">${s}</svg>`;
}

// Rows of dots on a shared axis: one row per city (or unit), one mark per series.
// series: [{key, cls, label, shape}]; opts: {band: [lo, hi], ref: value, fmt, xmin, xmax, W, lw}
export function dotplot(rows, series, o = {}) {
  const W = o.W ?? 340, lw = o.lw ?? 104, rh = o.rh ?? 26;
  const m = { t: 26, r: 14, b: 30, l: lw };
  const H = m.t + m.b + rows.length * rh;
  const vals = rows.flatMap((r) => series.map((s) => r[s.key])).filter((v) => v != null && isFinite(v));
  const lo = o.xmin ?? Math.min(0, ...vals), hi = o.xmax ?? Math.max(...vals) * 1.08;
  const x = scaleLinear().domain([lo, hi]).nice(5).range([m.l, W - m.r]);
  const fmt = o.fmt ?? ((v) => f(v, 1));
  let s = "";
  if (o.band) s += `<rect class="okband" x="${r1(x(o.band[0]))}" y="${m.t - 6}" width="${r1(x(o.band[1]) - x(o.band[0]))}" height="${H - m.t - m.b + 12}"/>`;
  for (const t of x.ticks(o.ticks ?? 5)) {
    s += `<line class="grid" x1="${r1(x(t))}" x2="${r1(x(t))}" y1="${m.t - 6}" y2="${H - m.b + 6}"/>`;
    s += `<text class="tick" x="${r1(x(t))}" y="${H - m.b + 20}" text-anchor="middle">${esc((o.tickFmt ?? fmt)(t))}</text>`;
  }
  if (o.ref != null) s += `<line class="refline" x1="${r1(x(o.ref))}" x2="${r1(x(o.ref))}" y1="${m.t - 8}" y2="${H - m.b + 6}"/>`;
  if (o.axis) s += `<text class="axis-label" x="${m.l}" y="${m.t - 12}">${esc(o.axis)}</text>`;
  rows.forEach((r, i) => {
    const yy = m.t + i * rh + rh / 2;
    s += `<text class="row-label" x="${m.l - 8}" y="${r1(yy + 4)}" text-anchor="end">${esc(r.label)}</text>`;
    const xs = series.map((sr) => r[sr.key]).filter((v) => v != null && isFinite(v));
    if (xs.length > 1) s += `<line class="connector" x1="${r1(x(Math.min(...xs)))}" x2="${r1(x(Math.max(...xs)))}" y1="${r1(yy)}" y2="${r1(yy)}"/>`;
    for (const sr of series) {
      const v = r[sr.key];
      if (v == null || !isFinite(v)) continue;
      s += mark(sr.shape, x(v), yy, 5, `dot ${sr.cls}`, `${r.label}\n${sr.label}: ${fmt(v)}${r.tip ? "\n" + r.tip : ""}`);
    }
  });
  return `<svg class="chart dotplot" viewBox="0 0 ${W} ${H}" role="img" tabindex="0" aria-label="${esc((o.aria ?? "") + KEYS)}">${s}</svg>`;
}

// Five bins of the unlike-training score: the median absolute error (log scale) as bars, coverage below.
export function bins(bs, { W = 340, H = 220, pct = "" } = {}) {
  const m = { t: 26, r: 12, b: 44, l: 44 };
  const x = scaleBand().domain(bs.map((b) => b.bin)).range([m.l, W - m.r]).padding(0.28);
  const y = scaleLinear().domain([0, Math.max(...bs.map((b) => b.median_abs_log_error)) * 1.15]).nice(4).range([H - m.b, m.t]);
  let s = "";
  for (const t of y.ticks(4)) {
    s += `<line class="grid${t === 0 ? " zero" : ""}" x1="${m.l}" x2="${W - m.r}" y1="${r1(y(t))}" y2="${r1(y(t))}"/>`;
    s += `<text class="tick" x="${m.l - 5}" y="${r1(y(t)) + 4}" text-anchor="end">${f(t, 2)}</text>`;
  }
  bs.forEach((b, i) => {
    const bx = x(b.bin), bw = x.bandwidth(), v = b.median_abs_log_error;
    const tip = `group ${b.bin} of ${bs.length}\nmedian error (log scale) ${f(v, 3)}\n${pct}% range held ${pc(b.coverage)}\n${b.n.toLocaleString("en-US")} station-days`;
    s += `<rect class="bar" x="${r1(bx)}" y="${r1(y(v))}" width="${r1(bw)}" height="${r1(y(0) - y(v))}" data-tip="${esc(tip)}"/>`;
    s += `<text class="val" x="${r1(bx + bw / 2)}" y="${r1(y(v) - 5)}" text-anchor="middle">${f(v, 3)}</text>`;
    s += `<text class="tick" x="${r1(bx + bw / 2)}" y="${H - m.b + 16}" text-anchor="middle">${b.bin}</text>`;
    s += `<text class="tick dim" x="${r1(bx + bw / 2)}" y="${H - m.b + 32}" text-anchor="middle">${pc(b.coverage)}</text>`;
  });
  s += `<text class="axis-label" x="${m.l}" y="${m.t - 12}">median absolute error, log scale</text>`;
  return `<svg class="chart bins" viewBox="0 0 ${W} ${H}" role="img" tabindex="0" aria-label="Median error in five groups of days, from most like Thailand's training days to least like them, with the share of days inside the ${pct}% range below each bar.${KEYS}">${s}</svg>`;
}
