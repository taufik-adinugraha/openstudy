// Charts for Energy Transition, Measured, drawn at build time as plain SVG strings.
//
// Every value comes from the records export_web.py wrote; nothing here computes a result. Colours come from
// tokens.css through classes (case.css): clean power, coal and access each have one hue, and exposure is drawn
// in a neutral tone because it sits beside the measures, not inside them. Where two kinds of mark share a chart
// they also differ in shape (a ring for a nickel park, a filled dot for a plant; hollow for an earlier year,
// filled for a later one), so identity never rests on colour alone. Each chart is an <svg role="img"> with an
// aria-label, one hover/keyboard target per mark carrying `data-tip` (lib/tip.js), and a data table beside it
// on the page. Text sizes are chosen so that, at the width each chart is shown, no label falls below 11 px.
import { scaleLinear } from "d3";
import { f } from "./fmt.js";

const esc = (s) => String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;");
const r1 = (x) => Math.round(x * 10) / 10;
const KEYS = " Arrow keys read each mark.";
const tipOf = (t) => (t ? ` data-tip="${esc(t)}"` : "");
const svg = (cls, W, H, aria, body) =>
  `<svg class="chart ${cls}" viewBox="0 0 ${W} ${r1(H)}" role="img" tabindex="0" aria-label="${esc((aria ?? "") + KEYS)}">${body}</svg>`;

// A horizontal bar with a rounded data end and a square base, growing right (w > 0) or left (w < 0) from x0.
function hbar(x0, yc, w, h, cls, r = 3) {
  const y0 = r1(yc - h / 2), aw = Math.abs(w);
  if (aw < 0.6) return `<line class="zero ${cls}" x1="${r1(x0)}" x2="${r1(x0)}" y1="${y0}" y2="${r1(yc + h / 2)}"/>`;
  const rr = Math.min(r, aw, h / 2);
  if (w > 0) {
    return `<path class="bar ${cls}" d="M${r1(x0)} ${y0}H${r1(x0 + aw - rr)}A${rr} ${rr} 0 0 1 ${r1(x0 + aw)} ${r1(y0 + rr)}`
      + `V${r1(y0 + h - rr)}A${rr} ${rr} 0 0 1 ${r1(x0 + aw - rr)} ${r1(y0 + h)}H${r1(x0)}Z"/>`;
  }
  return `<path class="bar ${cls}" d="M${r1(x0)} ${y0}H${r1(x0 - aw + rr)}A${rr} ${rr} 0 0 0 ${r1(x0 - aw)} ${r1(y0 + rr)}`
    + `V${r1(y0 + h - rr)}A${rr} ${rr} 0 0 0 ${r1(x0 - aw + rr)} ${r1(y0 + h)}H${r1(x0)}Z"/>`;
}

function mark(shape, x, y, s, cls) {
  if (shape === "ring") return `<circle class="ring ${cls}" cx="${r1(x)}" cy="${r1(y)}" r="${r1(s)}"/>`;
  if (shape === "hollow") return `<circle class="hollow ${cls}" cx="${r1(x)}" cy="${r1(y)}" r="${r1(s)}"/>`;
  if (shape === "diamond") {
    const d = s * 1.3;
    return `<path class="pt ${cls}" d="M${r1(x)} ${r1(y - d)}L${r1(x + d)} ${r1(y)}L${r1(x)} ${r1(y + d)}L${r1(x - d)} ${r1(y)}Z"/>`;
  }
  return `<circle class="pt ${cls}" cx="${r1(x)}" cy="${r1(y)}" r="${r1(s)}"/>`;
}

// A table drawn as small multiples: one row per province, one column per measure, each column on its own scale
// with the scale's two ends printed under its head. Bars grow from the column's low end; a "dot" column places a
// dot on its scale, for a measure that sits in a narrow band. Rows keep the order they are given and a change of
// `group` starts a labelled block. A head may be one line or several (an array).
// rows: [{label, group?, cells: {key: value|null}, note?: {key: string}}]
// cols: [{key, head, name, lo = 0, hi, type = "bar" | "dot", cls, fmt, axisFmt, sep}]  (sep: a wider gap before it)
export function matrix(rows, cols, o = {}) {
  const W = o.W ?? 760, lw = o.lw ?? 184, rh = o.rh ?? 17, bh = o.bh ?? 10;
  const sepW = o.sepW ?? 22, gap = o.gap ?? 12, padR = 6;
  const heads = cols.map((c) => (Array.isArray(c.head) ? c.head : [c.head]));
  const nl = Math.max(...heads.map((h) => h.length));
  const scaleY = 13 + nl * 14 + 2, top = scaleY + 10;
  const nsep = cols.filter((c, i) => c.sep && i).length;
  const cw = (W - lw - padR - nsep * sepW - (cols.length - 1) * gap) / cols.length;
  let cx = lw;
  const pos = cols.map((c, i) => { if (c.sep && i) cx += sepW; const x0 = cx; cx += cw + gap; return x0; });
  const scale = cols.map((c, i) => scaleLinear().domain([c.lo ?? 0, c.hi]).range([pos[i], pos[i] + cw - 2]).clamp(true));
  const lc = o.small ? "row-label sm" : "row-label";
  let s = "";
  cols.forEach((c, i) => {
    const afm = c.axisFmt ?? c.fmt ?? ((v) => f(v, 0));
    heads[i].forEach((line, k) => { s += `<text class="col-head" x="${r1(pos[i])}" y="${13 + k * 14}">${esc(line)}</text>`; });
    s += `<text class="col-scale" x="${r1(pos[i])}" y="${scaleY}">${esc(afm(c.lo ?? 0))}</text>`;
    s += `<text class="col-scale" x="${r1(pos[i] + cw - 2)}" y="${scaleY}" text-anchor="end">${esc(afm(c.hi))}</text>`;
    if (c.sep && i) s += `<line class="sep" x1="${r1(pos[i] - sepW / 2 - gap / 2)}" x2="${r1(pos[i] - sepW / 2 - gap / 2)}" y1="4" y2="__H__"/>`;
  });
  let y = top, prev = null;
  for (const r of rows) {
    if (r.group && r.group !== prev) {
      y += prev === null ? 6 : 10;
      s += `<text class="group-label" x="0" y="${r1(y + 10)}">${esc(r.group.toUpperCase())}</text>`;
      s += `<line class="grid" x1="0" x2="${r1(W - padR)}" y1="${r1(y + 15)}" y2="${r1(y + 15)}"/>`;
      y += 19;
      prev = r.group;
    }
    const yy = y + rh / 2;
    s += `<text class="${lc}" x="${lw - 8}" y="${r1(yy + 4)}" text-anchor="end">${esc(r.label)}</text>`;
    cols.forEach((c, i) => {
      const v = r.cells[c.key];
      const fm = c.fmt ?? ((t) => f(t, 0));
      const x0 = pos[i], sx = scale[i];
      s += `<line class="track" x1="${r1(x0)}" x2="${r1(x0 + cw - 2)}" y1="${r1(yy)}" y2="${r1(yy)}"/>`;
      if (v == null || !isFinite(v)) {
        s += `<text class="na" x="${r1(x0 + 2)}" y="${r1(yy + 4)}">no data</text>`;
      } else if (c.type === "dot") {
        s += mark("dot", sx(v), yy, 4, `${c.cls}`);
      } else {
        s += hbar(x0, yy, sx(v) - x0, bh, c.cls);
      }
      const tip = `${r.label}\n${c.name}: ${v == null || !isFinite(v) ? "no data" : fm(v)}${r.note?.[c.key] ? `\n${r.note[c.key]}` : ""}`;
      s += `<rect class="hit" x="${r1(x0 - gap / 2)}" y="${r1(y)}" width="${r1(cw + gap)}" height="${rh}"${tipOf(tip)}/>`;
    });
    y += rh;
  }
  const H = y + 8;
  return svg("matrix", W, H, o.aria, s.replaceAll("__H__", String(r1(H - 4))));
}

// Horizontal bars from a zero line, the value written at each bar's tip. Rows marked `emph` carry the series
// colour and the rest are drawn as context in a muted tone: the emphasised rows are the chart's point.
// rows: [{label, v, emph, tip}]
export function hbars(rows, o = {}) {
  const W = o.W ?? 720, lw = o.lw ?? 196, rh = o.rh ?? 26, bh = o.bh ?? 14;
  const m = { t: 10, r: o.r ?? 76, b: o.axis ? 44 : 28, l: lw };
  const H = m.t + m.b + rows.length * rh;
  const vals = rows.map((r) => r.v).filter((v) => v != null && isFinite(v));
  const x = scaleLinear().domain([Math.min(0, ...vals), Math.max(0, ...vals)]).nice(4).range([m.l, W - m.r]);
  const fm = o.fmt ?? ((v) => f(v, 0));
  const lc = o.small ? "row-label sm" : "row-label";
  let s = "";
  for (const t of x.ticks(o.ticks ?? 4)) {
    s += `<line class="grid${t === 0 ? " zero" : ""}" x1="${r1(x(t))}" x2="${r1(x(t))}" y1="${m.t - 4}" y2="${H - m.b + 4}"/>`;
    s += `<text class="tick" x="${r1(x(t))}" y="${H - m.b + 18}" text-anchor="middle">${esc((o.tickFmt ?? fm)(t))}</text>`;
  }
  rows.forEach((r, i) => {
    const yy = m.t + i * rh + rh / 2;
    s += `<text class="${lc}" x="${lw - 8}" y="${r1(yy + 4)}" text-anchor="end">${esc(r.label)}</text>`;
    const cls = r.emph ? o.cls : `${o.cls} dim`;
    s += hbar(x(0), yy, x(r.v) - x(0), bh, cls);
    const tx = r.v >= 0 ? x(r.v) + 6 : x(r.v) - 6;
    s += `<text class="val" x="${r1(tx)}" y="${r1(yy + 4)}" text-anchor="${r.v >= 0 ? "start" : "end"}">${esc(fm(r.v))}</text>`;
    s += `<rect class="hit" x="0" y="${r1(m.t + i * rh)}" width="${W}" height="${rh}"${tipOf(r.tip ?? `${r.label}\n${fm(r.v)}`)}/>`;
  });
  if (o.axis) s += `<text class="axis-label" x="${W - m.r}" y="${H - 6}" text-anchor="end">${esc(o.axis)}</text>`;
  return svg("hbars", W, H, o.aria, s);
}

// One source's values year by year, on a scale every panel shares, so equal heights mean equal values. The
// last value is written at the end of the line; every year is a hover and keyboard target.
// pts: [{x: year, y: value | null}]
export function spark(pts, o = {}) {
  const W = o.W ?? 260, H = o.H ?? 118;
  const m = { t: 10, r: 42, b: 22, l: 36 };
  const xs = pts.map((p) => p.x);
  const x = scaleLinear().domain([Math.min(...xs), Math.max(...xs)]).range([m.l, W - m.r]);
  const y = scaleLinear().domain([o.ymin ?? 0, o.ymax]).range([H - m.b, m.t]);
  if (o.nice) y.nice(3);
  const fm = o.fmt ?? ((v) => f(v, 0));
  let s = "";
  for (const t of o.yticks ?? y.ticks(3)) {
    s += `<line class="grid${t === 0 ? " zero" : ""}" x1="${m.l}" x2="${W - m.r}" y1="${r1(y(t))}" y2="${r1(y(t))}"/>`;
    s += `<text class="tick" x="${m.l - 5}" y="${r1(y(t)) + 4}" text-anchor="end">${esc(fm(t))}</text>`;
  }
  const first = pts[0], last = pts[pts.length - 1];
  s += `<text class="tick" x="${r1(x(first.x))}" y="${H - 5}" text-anchor="start">${first.x}</text>`;
  s += `<text class="tick" x="${r1(x(last.x))}" y="${H - 5}" text-anchor="end">${last.x}</text>`;
  const ok = pts.filter((p) => p.y != null && isFinite(p.y));
  let d = "", pen = false;
  for (const p of pts) {
    if (p.y == null || !isFinite(p.y)) { pen = false; continue; }
    d += `${pen ? "L" : "M"}${r1(x(p.x))} ${r1(y(p.y))}`;
    pen = true;
  }
  if (d) s += `<path class="ln ${o.cls}" d="${d}"/>`;
  for (const p of ok) s += mark(o.shape ?? "dot", x(p.x), y(p.y), 3.4, o.cls);
  const end = [...ok].pop();
  if (end) s += `<text class="val" x="${r1(x(end.x) + 7)}" y="${r1(y(end.y) + 4)}">${esc(fm(end.y))}</text>`;
  const step = (W - m.l - m.r) / Math.max(1, pts.length - 1);
  for (const p of pts) {
    const tip = `${o.label ?? ""}, ${p.x}\n${p.y == null || !isFinite(p.y) ? "no usable year" : `${o.what ?? ""}${fm(p.y)}${o.unit ? ` ${o.unit}` : ""}`}`;
    s += `<rect class="hit" x="${r1(x(p.x) - step / 2)}" y="${m.t}" width="${r1(step)}" height="${H - m.t - m.b}"${tipOf(tip)}/>`;
  }
  return svg("spark", W, H, o.aria, s);
}

// Points on two linear axes. Shape carries identity where two kinds of point share a chart. Each point has a
// round hit area much larger than the mark, so it can be found by hovering near it.
// pts: [{x, y, shape: "dot" | "ring", cls, tip}]
export function scatter(pts, o = {}) {
  const W = o.W ?? 560, H = o.H ?? 340;
  const m = { t: 30, r: 16, b: 44, l: 52 };
  const xv = pts.map((p) => p.x), yv = pts.map((p) => p.y);
  const x = scaleLinear().domain([o.xmin ?? Math.min(0, ...xv), o.xmax ?? Math.max(...xv) * 1.05]).nice(o.xticks ?? 5).range([m.l, W - m.r]);
  const y = scaleLinear().domain([o.ymin ?? Math.min(0, ...yv), o.ymax ?? Math.max(...yv) * 1.05]).nice(o.yticks ?? 5).range([H - m.b, m.t]);
  const fx = o.xfmt ?? ((v) => f(v, 0)), fy = o.yfmt ?? ((v) => f(v, 0));
  let s = "";
  for (const t of x.ticks(o.xticks ?? 5)) {
    s += `<line class="grid" x1="${r1(x(t))}" x2="${r1(x(t))}" y1="${m.t}" y2="${H - m.b}"/>`;
    s += `<text class="tick" x="${r1(x(t))}" y="${H - m.b + 17}" text-anchor="middle">${esc(fx(t))}</text>`;
  }
  for (const t of y.ticks(o.yticks ?? 5)) {
    s += `<line class="grid${t === 0 ? " zero" : ""}" x1="${m.l}" x2="${W - m.r}" y1="${r1(y(t))}" y2="${r1(y(t))}"/>`;
    s += `<text class="tick" x="${m.l - 6}" y="${r1(y(t)) + 4}" text-anchor="end">${esc(fy(t))}</text>`;
  }
  if (o.xlab) s += `<text class="axis-label" x="${W - m.r}" y="${H - 6}" text-anchor="end">${esc(o.xlab)}</text>`;
  if (o.ylab) s += `<text class="axis-label" x="${m.l - 6}" y="${m.t - 14}">${esc(o.ylab)}</text>`;
  const order = [...pts].sort((a, b) => (a.shape === "ring" ? 1 : 0) - (b.shape === "ring" ? 1 : 0));
  for (const p of order) s += mark(p.shape ?? "dot", x(p.x), y(p.y), p.shape === "ring" ? 5.2 : 4.4, p.cls ?? o.cls);
  for (const p of pts) s += `<circle class="hit" cx="${r1(x(p.x))}" cy="${r1(y(p.y))}" r="${o.hitR ?? 11}"${tipOf(p.tip)}/>`;
  return svg("scatter", W, H, o.aria, s);
}

// Before and after on one axis: a hollow mark for the earlier value and a filled one for the later, joined by a
// line, so a fall reads as clearly as a rise. rows: [{label, a, b, tip}]
export function dumbbell(rows, o = {}) {
  const W = o.W ?? 720, lw = o.lw ?? 196, rh = o.rh ?? 22;
  const m = { t: 8, r: o.r ?? 70, b: o.axis ? 44 : 28, l: lw };
  const H = m.t + m.b + rows.length * rh;
  const vals = rows.flatMap((r) => [r.a, r.b]).filter((v) => v != null && isFinite(v));
  const x = scaleLinear().domain([0, Math.max(...vals)]).nice(4).range([m.l, W - m.r]);
  const fm = o.fmt ?? ((v) => f(v, 0));
  const lc = o.small ? "row-label sm" : "row-label";
  let s = "";
  for (const t of x.ticks(o.ticks ?? 4)) {
    s += `<line class="grid${t === 0 ? " zero" : ""}" x1="${r1(x(t))}" x2="${r1(x(t))}" y1="${m.t - 4}" y2="${H - m.b + 4}"/>`;
    s += `<text class="tick" x="${r1(x(t))}" y="${H - m.b + 18}" text-anchor="middle">${esc((o.tickFmt ?? fm)(t))}</text>`;
  }
  rows.forEach((r, i) => {
    const yy = m.t + i * rh + rh / 2;
    s += `<text class="${lc}" x="${lw - 8}" y="${r1(yy + 4)}" text-anchor="end">${esc(r.label)}</text>`;
    if (r.a != null && r.b != null) s += `<line class="connector ${o.cls}" x1="${r1(x(r.a))}" x2="${r1(x(r.b))}" y1="${r1(yy)}" y2="${r1(yy)}"/>`;
    if (r.a != null) s += mark("hollow", x(r.a), yy, 4.2, o.cls);
    if (r.b != null) s += mark("dot", x(r.b), yy, 4.6, o.cls);
    const hi = Math.max(r.a ?? -Infinity, r.b ?? -Infinity);
    if (o.label && r.b != null) s += `<text class="val" x="${r1(x(hi) + 9)}" y="${r1(yy + 4)}">${esc(fm(r.b))}</text>`;
    s += `<rect class="hit" x="0" y="${r1(m.t + i * rh)}" width="${W}" height="${rh}"${tipOf(r.tip)}/>`;
  });
  if (o.axis) s += `<text class="axis-label" x="${W - m.r}" y="${H - 6}" text-anchor="end">${esc(o.axis)}</text>`;
  return svg("dumbbell", W, H, o.aria, s);
}

// One value per row on a shared axis, the value written beside each mark (or `lab`, where a row's value has its own
// printed form), with an optional reference line (a pass mark, labelled). rows: [{label, v, lab, shape, cls, tip}]
export function dotrow(rows, o = {}) {
  const W = o.W ?? 720, lw = o.lw ?? 250, rh = o.rh ?? 28;
  const m = { t: o.ref != null ? 26 : 10, r: o.r ?? 60, b: o.axis ? 44 : 28, l: lw };
  const H = m.t + m.b + rows.length * rh;
  const vals = rows.map((r) => r.v).filter((v) => v != null && isFinite(v));
  const x = scaleLinear().domain([o.xmin ?? Math.min(0, ...vals), o.xmax ?? Math.max(...vals) * 1.1]).nice(4).range([m.l, W - m.r]);
  const fm = o.fmt ?? ((v) => f(v, 2));
  const lc = o.small ? "row-label sm" : "row-label";
  let s = "";
  for (const t of x.ticks(o.ticks ?? 4)) {
    s += `<line class="grid${t === 0 ? " zero" : ""}" x1="${r1(x(t))}" x2="${r1(x(t))}" y1="${m.t - 4}" y2="${H - m.b + 4}"/>`;
    s += `<text class="tick" x="${r1(x(t))}" y="${H - m.b + 18}" text-anchor="middle">${esc((o.tickFmt ?? fm)(t))}</text>`;
  }
  if (o.ref != null) {
    s += `<line class="refline" x1="${r1(x(o.ref))}" x2="${r1(x(o.ref))}" y1="${m.t - 6}" y2="${H - m.b + 4}"/>`;
    s += `<text class="axis-label" x="${r1(x(o.ref))}" y="${m.t - 10}" text-anchor="middle">${esc(o.refLabel ?? fm(o.ref))}</text>`;
  }
  rows.forEach((r, i) => {
    const yy = m.t + i * rh + rh / 2;
    s += `<text class="${lc}" x="${lw - 8}" y="${r1(yy + 4)}" text-anchor="end">${esc(r.label)}</text>`;
    s += `<line class="track" x1="${m.l}" x2="${W - m.r}" y1="${r1(yy)}" y2="${r1(yy)}"/>`;
    if (r.v != null && isFinite(r.v)) {
      s += mark(r.shape ?? "dot", x(r.v), yy, 5, r.cls ?? o.cls);
      // the value goes right of its mark, unless a reference line just to the right would cross it
      const lab = r.lab ?? fm(r.v), lw0 = [...String(lab)].length * 7.2;
      const left = o.ref != null && r.v < o.ref && x(r.v) + 10 + lw0 > x(o.ref) - 3;
      s += `<text class="val" x="${r1(left ? x(r.v) - 10 : x(r.v) + 10)}" y="${r1(yy + 4)}"${left ? ' text-anchor="end"' : ""}>${esc(lab)}</text>`;
    }
    s += `<rect class="hit" x="0" y="${r1(m.t + i * rh)}" width="${W}" height="${rh}"${tipOf(r.tip ?? `${r.label}\n${fm(r.v)}`)}/>`;
  });
  if (o.axis) s += `<text class="axis-label" x="${W - m.r}" y="${H - 6}" text-anchor="end">${esc(o.axis)}</text>`;
  return svg("dotrow", W, H, o.aria, s);
}
