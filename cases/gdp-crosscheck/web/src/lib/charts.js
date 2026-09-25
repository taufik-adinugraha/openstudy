// Charts for the GDP cross-check, drawn at build time as plain SVG strings.
//
// Every value comes from the records export_web.py wrote; nothing here computes a result.
// Each chart is an <svg> with role="img", an aria-label, and one hover/keyboard target per
// period (or per mark) carrying `data-tip` — the page script shows it on hover and on arrow
// keys when the chart has focus. Every chart on a page also has a table, so no value is
// reachable only by hovering.
//
// Colour follows the job: official series use the site-wide --official teal, independent
// evidence uses the case's --evidence, and every series also differs in dash and carries a
// direct label, so identity never rests on colour alone.

import { scaleLinear, line as d3line } from "d3";

const esc = (s) => String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;")
  .replace(/"/g, "&quot;");
const MINUS = "−";
export const f = (v, d = 1) => (v == null || !isFinite(v) ? "—" : (v < 0 ? MINUS : "") + Math.abs(v).toFixed(d));
export const sg = (v, d = 1) => (v == null || !isFinite(v) ? "—" : (v < 0 ? MINUS : v > 0 ? "+" : "") + Math.abs(v).toFixed(d));
export const pc = (v, d = 0) => (v == null || !isFinite(v) ? "—" : `${(v * 100).toFixed(d)}%`);

// a period's position on the time axis: the middle of its quarter or year
export const tq = (p) => (p.q ? p.year + (p.q - 1) / 4 + 0.125 : p.year + 0.5);

const r1 = (x) => Math.round(x * 10) / 10;

function yearTicks(x0, x1, every) {
  const out = [];
  for (let y = Math.ceil(x0); y <= Math.floor(x1); y++) if ((y - Math.ceil(x0)) % every === 0) out.push(y);
  return out;
}

function frame({ w, h, m, x, y, ticksX, fmtY, yLabel, xEvery }) {
  const yt = y.ticks(5);
  let s = "";
  for (const t of yt) {
    s += `<line class="grid${t === 0 ? " zero" : ""}" x1="${m.l}" x2="${w - m.r}" y1="${r1(y(t))}" y2="${r1(y(t))}"/>`;
    s += `<text class="tick" x="${m.l - 6}" y="${r1(y(t)) + 4}" text-anchor="end">${esc(fmtY(t))}</text>`;
  }
  if (ticksX) for (const t of yearTicks(x.domain()[0], x.domain()[1], xEvery ?? 2)) {
    s += `<line class="xtick" x1="${r1(x(t))}" x2="${r1(x(t))}" y1="${h - m.b}" y2="${h - m.b + 4}"/>`;
    s += `<text class="tick" x="${r1(x(t))}" y="${h - m.b + 16}" text-anchor="middle">${t}</text>`;
  }
  if (yLabel) s += `<text class="axis-label" x="${m.l}" y="${m.t - 6}">${esc(yLabel)}</text>`;
  return s;
}

// Train / excluded / test backdrop. `windows` is summary.windows from the record.
function shading({ x, m, h, windows, end, labels = true }) {
  const [a, b] = windows.train;
  const parts = [
    { from: Math.max(a, x.domain()[0]), to: b + 1, cls: "sh-train", label: `fitted ${a}–${b}` },
    { from: windows.excluded[0], to: windows.excluded[1] + 1, cls: "sh-excl", label: "not used" },
    { from: windows.test_from, to: end, cls: "sh-test", label: `tested ${windows.test_from}–` },
  ];
  let s = "";
  for (const p of parts) {
    const x0 = x(Math.max(p.from, x.domain()[0])), x1 = x(Math.min(p.to, x.domain()[1]));
    if (x1 <= x0) continue;
    s += `<rect class="${p.cls}" x="${r1(x0)}" y="${m.t}" width="${r1(x1 - x0)}" height="${h - m.t - m.b}"/>`;
    if (labels) s += `<text class="sh-label" x="${r1(x0 + 4)}" y="${m.t + 12}">${esc(p.label)}</text>`;
  }
  return s;
}

function endLabels(items, minGap = 13) {
  const s = [...items].sort((p, q) => p.y - q.y);
  for (let i = 1; i < s.length; i++) if (s[i].y - s[i - 1].y < minGap) s[i].y = s[i - 1].y + minGap;
  return s.map((it) => `<text class="end-label" x="${r1(it.x)}" y="${r1(it.y + 4)}">${esc(it.text)}</text>`).join("");
}

/**
 * Growth over time: several lines on ONE percent axis, shaded by train / excluded / test.
 * lines: [{key, label, cls, points: [{t, v}]}]; tips: [{t, text}] one per period.
 */
export function timeChart({ lines, tips = [], windows, w = 880, h = 300, xDomain, yLabel = "% year on year",
                            aria, clampY, step = 0.25, endLabel = true, shade = true, xEvery = 2 }) {
  const m = { t: 24, r: endLabel ? 150 : 14, b: 28, l: 44 };
  const vals = lines.flatMap((l) => l.points.map((p) => p.v)).filter((v) => v != null && isFinite(v));
  let lo = Math.min(0, ...vals), hi = Math.max(0, ...vals);
  if (clampY) { lo = Math.max(lo, clampY[0]); hi = Math.min(hi, clampY[1]); }
  const x = scaleLinear().domain(xDomain).range([m.l, w - m.r]);
  const y = scaleLinear().domain([lo, hi]).nice().range([h - m.b, m.t]).clamp(true);
  let s = `<svg class="chart" data-end viewBox="0 0 ${w} ${h}" role="img" tabindex="0" aria-label="${esc(aria)}">`;
  if (shade && windows) s += shading({ x, m, h, windows, end: xDomain[1] });
  s += frame({ w, h, m, x, y, ticksX: true, fmtY: (t) => f(t, 0), yLabel, xEvery });
  const ends = [];
  for (const l of lines) {
    const pts = l.points.filter((p) => p.t >= xDomain[0] && p.t <= xDomain[1]);
    const gen = d3line().defined((p) => p.v != null && isFinite(p.v)).x((p) => r1(x(p.t))).y((p) => r1(y(p.v)));
    s += `<path class="ln ${l.cls}" d="${gen(pts)}"/>`;
    const last = [...pts].reverse().find((p) => p.v != null && isFinite(p.v));
    if (last && endLabel) ends.push({ x: x(last.t) + 6, y: y(last.v), text: l.label });
  }
  if (endLabel) s += endLabels(ends);
  const half = (x(step) - x(0)) / 2;
  for (const t of tips) {
    if (t.t < xDomain[0] || t.t > xDomain[1]) continue;
    s += `<rect class="hit" x="${r1(x(t.t) - half)}" y="${m.t}" width="${r1(half * 2)}" height="${h - m.t - m.b}" data-tip="${esc(t.text)}"/>`;
  }
  return s + "</svg>";
}

/**
 * The rule itself: official minus the evidence-implied figure, one bar per period, with the
 * registered margin drawn as a band over the test period and the test-period mean as a line.
 */
export function gapChart({ rows, windows, margin, mean, w = 880, h = 190, xDomain, step = 0.25, aria, unit = "pp" }) {
  const m = { t: 24, r: 150, b: 28, l: 44 };
  const vals = rows.map((r) => r.gap).filter((v) => v != null && isFinite(v));
  const lo = Math.min(-margin, ...vals), hi = Math.max(margin, ...vals);
  const x = scaleLinear().domain(xDomain).range([m.l, w - m.r]);
  const y = scaleLinear().domain([lo, hi]).nice().range([h - m.b, m.t]);
  const bw = Math.max(2, Math.min(24, (x(step) - x(0)) * 0.62));
  let s = `<svg class="chart" data-end viewBox="0 0 ${w} ${h}" role="img" tabindex="0" aria-label="${esc(aria)}">`;
  s += shading({ x, m, h, windows, end: xDomain[1], labels: false });
  const tx0 = x(windows.test_from), tx1 = x(xDomain[1]);
  s += `<rect class="margin-band" x="${r1(tx0)}" y="${r1(y(margin))}" width="${r1(tx1 - tx0)}" height="${r1(y(-margin) - y(margin))}"/>`;
  s += frame({ w, h, m, x, y, ticksX: true, fmtY: (t) => f(t, 0), yLabel: `gap, ${unit}` });
  for (const r of rows) {
    if (r.gap == null || !isFinite(r.gap) || r.t < xDomain[0]) continue;
    const y0 = y(0), y1 = y(r.gap);
    const top = Math.min(y0, y1), hh = Math.max(1, Math.abs(y1 - y0));
    s += `<rect class="gbar ${r.set}" x="${r1(x(r.t) - bw / 2)}" y="${r1(top)}" width="${r1(bw)}" height="${r1(hh)}" rx="1.5" data-tip="${esc(r.text)}"/>`;
  }
  if (mean != null && isFinite(mean)) {
    s += `<line class="mean-line" x1="${r1(tx0)}" x2="${r1(tx1)}" y1="${r1(y(mean))}" y2="${r1(y(mean))}"/>`;
    s += endLabels([{ x: tx1 + 6, y: y(mean), text: `mean ${sg(mean, 2)}` },
                    { x: tx1 + 6, y: y(margin), text: `margin ±${f(margin, 1)}` }]);
  }
  return s + "</svg>";
}

/** Yearly rank correlations as columns, with the two registered bars drawn as lines. */
export function rhoChart({ years, agree, disagree, medianTest, medianTrain, w = 880, h = 250, aria, windows }) {
  const m = { t: 24, r: 190, b: 28, l: 44 };
  const x0 = Math.min(...years.map((r) => r.year)), x1 = Math.max(...years.map((r) => r.year)) + 1;
  const x = scaleLinear().domain([x0, x1]).range([m.l, w - m.r]);
  const vals = years.map((r) => r.rho);
  const y = scaleLinear().domain([Math.min(-0.2, ...vals), Math.max(0.6, ...vals)]).nice().range([h - m.b, m.t]);
  const bw = Math.min(24, (x(1) - x(0)) * 0.55);
  let s = `<svg class="chart" data-end viewBox="0 0 ${w} ${h}" role="img" tabindex="0" aria-label="${esc(aria)}">`;
  s += shading({ x, m, h, windows, end: x1 });
  s += frame({ w, h, m, x, y, ticksX: false, fmtY: (t) => f(t, 1), yLabel: "rank correlation" });
  for (const r of years) {
    const cx = x(r.year + 0.5), top = Math.min(y(0), y(r.rho)), hh = Math.max(1, Math.abs(y(r.rho) - y(0)));
    s += `<rect class="rbar ${r.set}" x="${r1(cx - bw / 2)}" y="${r1(top)}" width="${r1(bw)}" height="${r1(hh)}" rx="1.5" data-tip="${esc(r.text)}"/>`;
    s += `<text class="tick" x="${r1(cx)}" y="${h - m.b + 16}" text-anchor="middle">${r.year}</text>`;
  }
  s += `<line class="bar-line agree" x1="${m.l}" x2="${w - m.r}" y1="${r1(y(agree))}" y2="${r1(y(agree))}"/>`;
  s += `<line class="bar-line disagree" x1="${m.l}" x2="${w - m.r}" y1="${r1(y(disagree))}" y2="${r1(y(disagree))}"/>`;
  const tx0 = x(windows.test_from);
  if (medianTest != null) s += `<line class="mean-line" x1="${r1(tx0)}" x2="${r1(x(x1))}" y1="${r1(y(medianTest))}" y2="${r1(y(medianTest))}"/>`;
  s += endLabels([{ x: w - m.r + 6, y: y(agree), text: `agrees at ${f(agree, 1)} or more` },
                  { x: w - m.r + 6, y: y(disagree), text: `disagrees at ${f(disagree, 1)} or less` },
                  ...(medianTest != null ? [{ x: w - m.r + 6, y: y(medianTest), text: `test median ${f(medianTest, 2)}` }] : [])], 14);
  return s + "</svg>";
}

/** Official against electricity growth across provinces, one small panel for one year. */
export function scatter({ pts, w = 300, h = 240, aria, xLabel, yLabel, title, dom }) {
  const m = { t: 28, r: 12, b: 34, l: 40 };
  const x = scaleLinear().domain(dom.x).nice().range([m.l, w - m.r]);
  const y = scaleLinear().domain(dom.y).nice().range([h - m.b, m.t]);
  let s = `<svg class="chart sc" viewBox="0 0 ${w} ${h}" role="img" tabindex="0" aria-label="${esc(aria)}">`;
  for (const t of y.ticks(4)) {
    s += `<line class="grid${t === 0 ? " zero" : ""}" x1="${m.l}" x2="${w - m.r}" y1="${r1(y(t))}" y2="${r1(y(t))}"/>`;
    s += `<text class="tick" x="${m.l - 6}" y="${r1(y(t)) + 4}" text-anchor="end">${f(t, 0)}</text>`;
  }
  for (const t of x.ticks(4)) {
    s += `<line class="grid${t === 0 ? " zero" : ""}" y1="${m.t}" y2="${h - m.b}" x1="${r1(x(t))}" x2="${r1(x(t))}"/>`;
    s += `<text class="tick" x="${r1(x(t))}" y="${h - m.b + 14}" text-anchor="middle">${f(t, 0)}</text>`;
  }
  s += `<text class="axis-label" x="${m.l}" y="${m.t - 16}">${esc(title)}</text>`;
  s += `<text class="axis-label sm" x="${m.l}" y="${m.t - 5}">${esc(yLabel)}</text>`;
  s += `<text class="axis-label sm" x="${w - m.r}" y="${h - 4}" text-anchor="end">${esc(xLabel)}</text>`;
  for (const p of pts) {
    const cx = r1(x(Math.max(dom.x[0], Math.min(dom.x[1], p.x)))), cy = r1(y(Math.max(dom.y[0], Math.min(dom.y[1], p.y))));
    s += `<circle class="dot" cx="${cx}" cy="${cy}" r="4"/>`;
    s += `<circle class="hit-dot" cx="${cx}" cy="${cy}" r="11" data-tip="${esc(p.text)}"/>`;
  }
  return s + "</svg>";
}

/**
 * Each province's usual range (train mean ± k SD, a bar), its train mean (a tick) and its
 * test-period mean (a dot: filled inside the range, open outside it).
 */
export function bandRows({ rows, w = 880, aria, xLabel }) {
  const rh = 18, m = { t: 14, r: 20, b: 32, l: 170 };
  const h = m.t + m.b + rows.length * rh;
  const vals = rows.flatMap((r) => [r.lo, r.hi, r.test_mean]).filter((v) => v != null && isFinite(v));
  const x = scaleLinear().domain([Math.min(...vals), Math.max(...vals)]).nice().range([m.l, w - m.r]);
  let s = `<svg class="chart" viewBox="0 0 ${w} ${h}" role="img" tabindex="0" aria-label="${esc(aria)}">`;
  for (const t of x.ticks(6)) {
    s += `<line class="grid${t === 0 ? " zero" : ""}" y1="${m.t}" y2="${h - m.b}" x1="${r1(x(t))}" x2="${r1(x(t))}"/>`;
    s += `<text class="tick" x="${r1(x(t))}" y="${h - m.b + 14}" text-anchor="middle">${f(t, 0)}</text>`;
  }
  s += `<text class="axis-label" x="${w - m.r}" y="${h - 4}" text-anchor="end">${esc(xLabel)}</text>`;
  rows.forEach((r, i) => {
    const cy = m.t + i * rh + rh / 2;
    s += `<text class="row-label${r.strong ? " strong" : ""}" x="${m.l - 8}" y="${r1(cy + 4)}" text-anchor="end">${esc(r.label)}</text>`;
    if (r.lo != null) s += `<line class="band-bar" x1="${r1(x(r.lo))}" x2="${r1(x(r.hi))}" y1="${r1(cy)}" y2="${r1(cy)}"/>`;
    if (r.train_mean != null) s += `<line class="band-mid" x1="${r1(x(r.train_mean))}" x2="${r1(x(r.train_mean))}" y1="${r1(cy - 5)}" y2="${r1(cy + 5)}"/>`;
    if (r.test_mean != null) s += `<circle class="band-dot ${r.in_band ? "in" : "out"}" cx="${r1(x(r.test_mean))}" cy="${r1(cy)}" r="4.5"/>`;
    s += `<rect class="hit" x="${m.l}" y="${r1(cy - rh / 2)}" width="${w - m.l - m.r}" height="${rh}" data-tip="${esc(r.text)}"/>`;
  });
  return s + "</svg>";
}

/** The partners' ratio over time, its registered band, and the all-reporter ratio beside it. */
export function ratioChart({ rows, band, windows, w = 880, h = 260, aria }) {
  const m = { t: 24, r: 130, b: 28, l: 50 };
  const x0 = Math.min(...rows.map((r) => r.year)), x1 = Math.max(...rows.map((r) => r.year)) + 1;
  const x = scaleLinear().domain([x0, x1]).range([m.l, w - m.r]);
  const vals = rows.flatMap((r) => [r.ratio, r.ratio_all]).concat([band.lo, band.hi]);
  const y = scaleLinear().domain([Math.min(...vals), Math.max(...vals)]).nice().range([h - m.b, m.t]);
  let s = `<svg class="chart" data-end viewBox="0 0 ${w} ${h}" role="img" tabindex="0" aria-label="${esc(aria)}">`;
  s += shading({ x, m, h, windows, end: x1 });
  s += `<rect class="margin-band" x="${m.l}" y="${r1(y(band.hi))}" width="${w - m.l - m.r}" height="${r1(y(band.lo) - y(band.hi))}"/>`;
  s += frame({ w, h, m, x, y, ticksX: true, fmtY: (t) => f(t, 2), yLabel: "partners' imports ÷ Indonesia's exports", xEvery: 2 });
  const pts = (k) => rows.map((r) => ({ t: r.year + 0.5, v: r[k] }));
  const gen = d3line().x((p) => r1(x(p.t))).y((p) => r1(y(p.v)));
  s += `<path class="ln l-aside" d="${gen(pts("ratio_all"))}"/>`;
  s += `<path class="ln l-evidence" d="${gen(pts("ratio"))}"/>`;
  for (const r of rows) {
    const out = r.set === "test" && !(band.lo <= r.ratio && r.ratio <= band.hi);
    s += `<circle class="dot${out ? " out" : ""}" cx="${r1(x(r.year + 0.5))}" cy="${r1(y(r.ratio))}" r="${out ? 5 : 3.5}"/>`;
    s += `<rect class="hit" x="${r1(x(r.year))}" y="${m.t}" width="${r1(x(1) - x(0))}" height="${h - m.t - m.b}" data-tip="${esc(r.text)}"/>`;
  }
  const last = rows[rows.length - 1];
  s += endLabels([{ x: x(last.year + 0.5) + 8, y: y(last.ratio), text: "fixed partners" },
                  { x: x(last.year + 0.5) + 8, y: y(last.ratio_all), text: "all reporters" }], 15);
  return s + "</svg>";
}

/** Relative steadiness ratios per pair, with the registered floor as a line. */
export function steadyChart({ groups, floor, w = 880, h = 240, aria }) {
  const m = { t: 22, r: 16, b: 40, l: 40 };
  const flat = groups.flatMap((g) => g.bars);
  const y = scaleLinear().domain([0, Math.max(1.2, ...flat.map((b) => b.v))]).nice().range([h - m.b, m.t]);
  const gw = (w - m.l - m.r) / groups.length, bw = 24, gap = 64;
  let s = `<svg class="chart" viewBox="0 0 ${w} ${h}" role="img" tabindex="0" aria-label="${esc(aria)}">`;
  for (const t of y.ticks(5)) {
    s += `<line class="grid" x1="${m.l}" x2="${w - m.r}" y1="${r1(y(t))}" y2="${r1(y(t))}"/>`;
    s += `<text class="tick" x="${m.l - 6}" y="${r1(y(t)) + 4}" text-anchor="end">${f(t, 1)}</text>`;
  }
  s += `<text class="axis-label" x="${m.l}" y="${m.t - 8}">steadiness ratio ÷ its first-period value</text>`;
  groups.forEach((g, i) => {
    const gx = m.l + i * gw + gw / 2, n = g.bars.length, span = n * bw + (n - 1) * gap;
    g.bars.forEach((b, j) => {
      const bx = gx - span / 2 + j * (bw + gap), top = y(b.v);
      s += `<rect class="sbar ${b.cls}" x="${r1(bx)}" y="${r1(top)}" width="${bw}" height="${r1(y(0) - top)}" rx="2" data-tip="${esc(b.text)}"/>`;
      s += `<text class="tick" x="${r1(bx + bw / 2)}" y="${h - m.b + 14}" text-anchor="middle">${esc(b.label)}</text>`;
      s += `<text class="val" x="${r1(bx + bw / 2)}" y="${r1(top - 5)}" text-anchor="middle">${f(b.v, 2)}</text>`;
    });
    s += `<text class="group-label" x="${r1(gx)}" y="${h - 8}" text-anchor="middle">${esc(g.label)}</text>`;
  });
  s += `<line class="bar-line disagree" x1="${m.l}" x2="${w - m.r}" y1="${r1(y(floor))}" y2="${r1(y(floor))}"/>`;
  s += `<text class="end-label" x="${w - m.r}" y="${r1(y(floor)) - 5}" text-anchor="end">floor ×${f(floor, 1)}</text>`;
  return s + "</svg>";
}

/** Share of the economy: what the checks pair with an independent measure, and what they cannot see.
 *  Plain HTML rather than SVG, so its labels stay legible at any width. */
export function shareBar({ parts, aria }) {
  return `<div class="sharebar" role="img" aria-label="${esc(aria)}">` + parts.map((p) =>
    `<div class="seg ${p.cls}" style="flex: ${Math.max(0.01, p.share).toFixed(4)} 1 0"><i></i><span class="sv">${esc(pc(p.share))}</span><span class="sl">${esc(p.label)}</span></div>`).join("") + "</div>";
}
