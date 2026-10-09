// Charts for Ready for the Energy Transition?, drawn at build time as plain SVG strings.
//
// Every value comes from the case's records; nothing here computes a result. Colours come from tokens.css through
// classes (case.css): each part of readiness has one hue (k-A aqua, k-B blue, k-C orange), context marks are a
// neutral tone (k-X), and a check's result takes its outcome's colour beside its outcome's word. Where two kinds of
// mark share a chart they also differ in shape (hollow for an earlier year, filled for a later one), so identity
// never rests on colour alone. Each chart is an <svg role="img"> with an aria-label, one hover/keyboard target per
// mark carrying `data-tip` (lib/tip.js), and a data table beside it on the page. Text sizes are chosen so that, at
// the width each chart is shown, no label falls below 11 px.
import { scaleLinear } from "d3";
import { f } from "./fmt.js";

const esc = (s) => String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;");
const r1 = (x) => Math.round(x * 10) / 10;
const KEYS = " Arrow keys read each mark.";
const tipOf = (t) => (t ? ` data-tip="${esc(t)}"` : "");
const svg = (cls, W, H, aria, body) =>
  `<svg class="chart ${cls}" viewBox="0 0 ${W} ${r1(H)}" role="img" tabindex="0" aria-label="${esc((aria ?? "") + KEYS)}">${body}</svg>`;

// A horizontal bar with a rounded data end and a square base, growing right (w > 0) or left (w < 0) from x0.
function hbar(x0, yc, w, h, cls, r = 4) {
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
    s += `<text class="val" x="${r1(tx)}" y="${r1(yy + 4)}" text-anchor="${r.v >= 0 ? "start" : "end"}">${esc(r.lab ?? fm(r.v))}</text>`;
    s += `<rect class="hit" x="0" y="${r1(m.t + i * rh)}" width="${W}" height="${rh}"${tipOf(r.tip ?? `${r.label}\n${fm(r.v)}`)}/>`;
  });
  // an annotation bracket to the right of a run of rows, its label beside it (one line per array entry)
  if (o.bracket) {
    const { from, to, label } = o.bracket;
    const run = rows.slice(from, to + 1);
    const reach = Math.max(...run.map((r) => x(Math.max(0, r.v)) + 6 + [...String(fm(r.v))].length * 7.2));
    const bx = reach + 10, ya = m.t + from * rh + 5, yb = m.t + (to + 1) * rh - 5;
    s += `<path class="bracket" d="M${r1(bx)} ${r1(ya)}H${r1(bx + 6)}V${r1(yb)}H${r1(bx)}"/>`;
    const lines = [].concat(label), ym = (ya + yb) / 2 - ((lines.length - 1) * 15) / 2;
    lines.forEach((ln, i) => { s += `<text class="${i ? "note" : "note strong"}" x="${r1(bx + 14)}" y="${r1(ym + 4 + i * 15)}">${esc(ln)}</text>`; });
  }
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
  const x = scaleLinear().domain([o.xmin ?? 0, o.xmax ?? Math.max(...vals)]).range([m.l, W - m.r]);
  if (o.xmax == null) x.nice(4);
  const fm = o.fmt ?? ((v) => f(v, 0));
  const lc = o.small ? "row-label sm" : "row-label";
  let s = "";
  for (const t of o.tickValues ?? x.ticks(o.ticks ?? 4)) {
    s += `<line class="grid${t === 0 ? " zero" : ""}" x1="${r1(x(t))}" x2="${r1(x(t))}" y1="${m.t - 4}" y2="${H - m.b + 4}"/>`;
    s += `<text class="tick" x="${r1(x(t))}" y="${H - m.b + 18}" text-anchor="middle">${esc((o.tickFmt ?? fm)(t))}</text>`;
  }
  rows.forEach((r, i) => {
    const yy = m.t + i * rh + rh / 2;
    const cls = r.cls ?? o.cls;
    s += `<text class="${lc}" x="${lw - 8}" y="${r1(yy + 4)}" text-anchor="end">${esc(r.label)}</text>`;
    if (r.a != null && r.b != null) s += `<line class="connector ${cls}" x1="${r1(x(r.a))}" x2="${r1(x(r.b))}" y1="${r1(yy)}" y2="${r1(yy)}"/>`;
    if (r.a != null) s += mark("hollow", x(r.a), yy, 4.2, cls);
    if (r.b != null) s += mark("dot", x(r.b), yy, 4.6, cls);
    const hi = Math.max(r.a ?? -Infinity, r.b ?? -Infinity);
    if (o.label && r.b != null) s += `<text class="val" x="${r1(x(hi) + 9)}" y="${r1(yy + 4)}">${esc(r.lab ?? fm(r.b))}</text>`;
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
      if (o.noValues) { s += `<rect class="hit" x="0" y="${r1(m.t + i * rh)}" width="${W}" height="${rh}"${tipOf(r.tip ?? `${r.label}\n${fm(r.v)}`)}/>`; return; }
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

// ── the design pass: waffle, slope, bullet, stacked bars, range dots, paired dots and a step chart ─────────────

// A waffle: one square per unit of a quantity, so two quantities compare by area; each group is one block under
// its own label, and one hover target. groups: [{label, n, cls, tip}]
export function waffle(groups, o = {}) {
  const sz = o.size ?? 12, g = o.gap ?? 2, cols = o.cols ?? 30;
  const W = cols * (sz + g) - g;
  let y = 0, body = "";
  for (const gr of groups) {
    body += `<text class="wf-label" x="0" y="${r1(y + 13)}">${esc(gr.label)}</text>`;
    y += 22;
    const rows = Math.max(1, Math.ceil(gr.n / cols));
    let cells = "";
    for (let i = 0; i < gr.n; i++) {
      const r = Math.floor(i / cols), c = i % cols;
      cells += `<rect class="sq ${gr.cls}" x="${c * (sz + g)}" y="${r1(y + r * (sz + g))}" width="${sz}" height="${sz}" rx="2"/>`;
    }
    body += `<g class="wf" data-anim="fade">${cells}</g>`;
    body += `<rect class="hit" x="0" y="${r1(y)}" width="${W}" height="${rows * (sz + g) - g}"${tipOf(gr.tip)}/>`;
    y += rows * (sz + g) - g + 20;
  }
  return svg("waffle", W, y - 8, o.aria, body);
}

// Labels for one side of a chart, kept at least `gap` apart and inside [top, bottom]; each keeps the y of its mark
// so a leader line can join the two when the label had to move. items: [{y, ...}] -> [{..., ly}]
function spread(items, top, bottom, gap = 14) {
  const out = [...items].sort((a, b) => a.y - b.y).map((d) => ({ ...d, ly: d.y }));
  for (let i = 1; i < out.length; i++) if (out[i].ly - out[i - 1].ly < gap) out[i].ly = out[i - 1].ly + gap;
  const over = out.length ? out[out.length - 1].ly - bottom : 0;
  if (over > 0) {
    out[out.length - 1].ly = bottom;
    for (let i = out.length - 2; i >= 0; i--) if (out[i + 1].ly - out[i].ly < gap) out[i].ly = out[i + 1].ly - gap;
  }
  if (out.length && out[0].ly < top) {
    out[0].ly = top;
    for (let i = 1; i < out.length; i++) if (out[i].ly - out[i - 1].ly < gap) out[i].ly = out[i - 1].ly + gap;
  }
  return out;
}

// Two years, one line per item. kind "emph" draws the series colour with end dots and labels, "ink" a neutral line
// with labels, "mute" a thin context line with no label; every line has a wide hover target. An optional `ref` line
// (dashed) is a comparison. lines: [{label, a, b, kind, cls, tip}]
export function slope(lines, o = {}) {
  const W = o.W ?? 640, H = o.H ?? 380;
  const m = { t: 34, b: 14, l: o.l ?? 92, r: o.r ?? 200 };
  const ok = (d) => d.a != null && d.b != null && isFinite(d.a) && isFinite(d.b);
  const L = lines.filter(ok);
  const vals = L.flatMap((d) => [d.a, d.b]);
  if (o.ref) vals.push(o.ref.a, o.ref.b);
  const y = scaleLinear().domain([Math.min(0, ...vals), Math.max(...vals) * 1.04]).range([H - m.b, m.t]);
  const x0 = m.l, x1 = W - m.r;
  const fm = o.fmt ?? ((v) => f(v, 0));
  let s = "";
  for (const t of y.ticks(4)) {
    s += `<line class="grid${t === 0 ? " zero" : ""}" x1="${x0}" x2="${x1}" y1="${r1(y(t))}" y2="${r1(y(t))}"/>`;
    s += `<text class="tick" x="0" y="${r1(y(t) + 4)}">${esc(fm(t))}</text>`;
  }
  s += `<text class="col-head" x="${x0}" y="14" text-anchor="middle">${esc(o.years?.[0] ?? "")}</text>`;
  s += `<text class="col-head" x="${x1}" y="14" text-anchor="middle">${esc(o.years?.[1] ?? "")}</text>`;
  if (o.ref) {
    s += `<line class="refline" x1="${x0}" x2="${x1}" y1="${r1(y(o.ref.a))}" y2="${r1(y(o.ref.b))}"/>`;
  }
  const rank = { mute: 0, ink: 1, emph: 2 };
  for (const d of [...L].sort((p, q) => rank[p.kind ?? "mute"] - rank[q.kind ?? "mute"])) {
    const k = d.kind ?? "mute";
    const cls = k === "emph" ? `sl-emph ${d.cls ?? o.cls ?? ""}` : k === "ink" ? "sl-ink" : "sl-mute";
    s += `<g class="sl sl-${k}">`;
    s += `<line class="sl-line ${cls}" x1="${x0}" x2="${x1}" y1="${r1(y(d.a))}" y2="${r1(y(d.b))}"/>`;
    if (k !== "mute") {
      const dc = k === "emph" ? (d.cls ?? o.cls ?? "") : "k-ink";
      s += `<circle class="pt ${dc}" cx="${x0}" cy="${r1(y(d.a))}" r="4.5"/><circle class="pt ${dc}" cx="${x1}" cy="${r1(y(d.b))}" r="4.5"/>`;
    }
    s += `<line class="hitline" x1="${x0}" x2="${x1}" y1="${r1(y(d.a))}" y2="${r1(y(d.b))}"${tipOf(d.tip ?? `${d.label}\n${o.years?.[0]}: ${fm(d.a)}\n${o.years?.[1]}: ${fm(d.b)}`)}/>`;
    s += `</g>`;
  }
  const named = L.filter((d) => (d.kind ?? "mute") !== "mute");
  const right = spread([...named.map((d) => ({ y: y(d.b), t: `${d.label} ${fm(d.b)}`, k: d.kind })),
    ...(o.ref ? [{ y: y(o.ref.b), t: `${o.ref.label} ${fm(o.ref.b)}`, k: "ref" }] : [])], m.t, H - m.b);
  for (const d of right) {
    if (Math.abs(d.ly - d.y) > 2) s += `<path class="leader" d="M${r1(x1 + 6)} ${r1(d.y)}L${r1(x1 + 12)} ${r1(d.ly)}"/>`;
    s += `<text class="${d.k === "emph" ? "lab strong" : "lab"}" x="${r1(x1 + 14)}" y="${r1(d.ly + 4)}">${esc(d.t)}</text>`;
  }
  if (o.leftValues) {
    const left = spread([...named.map((d) => ({ y: y(d.a), t: fm(d.a) })), ...(o.ref ? [{ y: y(o.ref.a), t: fm(o.ref.a) }] : [])], m.t, H - m.b);
    for (const d of left) {
      if (Math.abs(d.ly - d.y) > 2) s += `<path class="leader" d="M${r1(x0 - 6)} ${r1(d.y)}L${r1(x0 - 12)} ${r1(d.ly)}"/>`;
      s += `<text class="lab" x="${r1(x0 - 14)}" y="${r1(d.ly + 4)}" text-anchor="end">${esc(d.t)}</text>`;
    }
  }
  return svg("slope", W, H, o.aria, s);
}

// A result against its pass mark on a small axis: the side that passes is shaded, the pass mark is a tick, an
// interval found after the results (if any) is a band, and the result is a dot in its outcome's colour.
// rows: [{label, v, lab, ref, dir: ">=" | "<=", lo, hi, band, status, others: [{v, label}], mark: {v, label}}]
export function bullet(rows, o = {}) {
  const W = o.W ?? 300, rh = rows.length > 1 ? 56 : 50, top = rows.some((r) => r.label) ? 4 : 6;
  const m = { l: 6, r: 10 };
  const x = scaleLinear().domain([o.min ?? 0, o.max ?? 1]).range([m.l, W - m.r]).clamp(true);
  const fm = o.fmt ?? ((v) => f(v, 2));
  let s = "";
  rows.forEach((r, i) => {
    const y0 = top + i * rh, yt = y0 + (r.label ? 33 : 27);
    if (r.label) s += `<text class="tick" x="${m.l}" y="${r1(y0 + 10)}">${esc(r.label)}</text>`;
    const pz = r.dir === "<=" ? [x(o.min ?? 0), x(r.ref)] : [x(r.ref), x(o.max ?? 1)];
    s += `<rect class="passzone" x="${r1(pz[0])}" y="${r1(yt - 6)}" width="${r1(Math.max(0, pz[1] - pz[0]))}" height="12" rx="2"/>`;
    s += `<line class="track" x1="${m.l}" x2="${W - m.r}" y1="${r1(yt)}" y2="${r1(yt)}"/>`;
    if (r.lo != null && r.hi != null) s += `<rect class="band" x="${r1(x(r.lo))}" y="${r1(yt - 3)}" width="${r1(Math.max(1, x(r.hi) - x(r.lo)))}" height="6" rx="3"/>`;
    s += `<line class="passmark" x1="${r1(x(r.ref))}" x2="${r1(x(r.ref))}" y1="${r1(yt - 7)}" y2="${r1(yt + 7)}"/>`;
    if (r.mark) s += `<path class="refmark" d="M${r1(x(r.mark.v))} ${r1(yt - 6)}l5 6l-5 6l-5 -6Z"/>`;
    for (const q of r.others ?? []) s += `<circle class="pt k-X" cx="${r1(x(q.v))}" cy="${r1(yt)}" r="3.5"/>`;
    s += `<circle class="pt res-${r.status}" cx="${r1(x(r.v))}" cy="${r1(yt)}" r="5.5"/>`;
    const lab = r.lab ?? fm(r.v), lw = [...lab].length * 7.2;
    const lx = Math.min(Math.max(x(r.v), m.l + lw / 2), W - m.r - lw / 2 + 8);
    s += `<text class="val" x="${r1(lx)}" y="${r1(yt - 11)}" text-anchor="middle">${esc(lab)}</text>`;
    // under the track: the pass mark's label at the mark, and the axis ends wherever they do not collide with it
    const pl = `pass ${r.dir === "<=" ? "≤" : "≥"} ${fm(r.ref)}`, pw = [...pl].length * 6.6;
    const pmx = Math.min(Math.max(x(r.ref), m.l + pw / 2), W - m.r - pw / 2);
    const lo = fm(o.min ?? 0), hi = fm(o.max ?? 1), last = i === rows.length - 1;
    if (last && m.l + [...lo].length * 6.6 + 6 < pmx - pw / 2) s += `<text class="tick" x="${m.l}" y="${r1(yt + 21)}">${esc(lo)}</text>`;
    if (last && W - m.r - [...hi].length * 6.6 - 6 > pmx + pw / 2) s += `<text class="tick" x="${r1(W - m.r)}" y="${r1(yt + 21)}" text-anchor="end">${esc(hi)}</text>`;
    s += `<text class="tick" x="${r1(pmx)}" y="${r1(yt + 21)}" text-anchor="middle">${esc(pl)}</text>`;
    const tip = [r.title ?? r.label ?? "", `found: ${lab}`, `pass mark: ${r.dir === "<=" ? "at most" : "at least"} ${fm(r.ref)}`,
      ...(r.lo != null ? [`${r.bandLabel ?? "interval"}: ${fm(r.lo)} to ${fm(r.hi)}`] : []), ...(r.mark ? [`${r.mark.label}: ${fm(r.mark.v)}`] : [])].filter(Boolean).join("\n");
    s += `<rect class="hit" x="0" y="${r1(y0)}" width="${W}" height="${rh}"${tipOf(tip)}/>`;
  });
  return svg("bullet", W, top + rows.length * rh + 2, o.aria, s);
}

// Horizontal stacked bars, one per row, segments in the order given and separated by a 2 px surface gap; a
// segment's value is written inside it only where it fits. rows: [{label, values: {key: v}}], segs: [{key, name, cls}]
export function stack(rows, segs, o = {}) {
  const W = o.W ?? 720, lw = o.lw ?? 110, rh = o.rh ?? 58, bh = o.bh ?? 22;
  const m = { t: 10, r: o.r ?? 30, b: o.axis ? 40 : 24, l: lw };
  const H = m.t + m.b + rows.length * rh;
  const tot = rows.map((r) => segs.reduce((a, g) => a + (r.values[g.key] ?? 0), 0));
  const x = scaleLinear().domain([0, Math.max(...tot)]).nice(4).range([m.l, W - m.r]);
  const fm = o.fmt ?? ((v) => f(v, 0));
  let s = "";
  for (const t of x.ticks(o.ticks ?? 4)) {
    s += `<line class="grid${t === 0 ? " zero" : ""}" x1="${r1(x(t))}" x2="${r1(x(t))}" y1="${m.t}" y2="${H - m.b + 4}"/>`;
    s += `<text class="tick" x="${r1(x(t))}" y="${H - m.b + 18}" text-anchor="middle">${esc((o.tickFmt ?? fm)(t))}</text>`;
  }
  rows.forEach((r, i) => {
    const yc = m.t + i * rh + rh / 2 + 6, y0 = yc - bh / 2;
    s += `<text class="row-label" x="${lw - 10}" y="${r1(yc + 4)}" text-anchor="end">${esc(r.label)}</text>`;
    const above = [];   // outside labels already placed above this row, so a second one that would touch them goes below
    let acc = 0;
    const present = segs.filter((g) => (r.values[g.key] ?? 0) > 0);
    present.forEach((g, k) => {
      const v = r.values[g.key];
      const xa = x(acc), xb = x(acc + v), last = k === present.length - 1;
      const w = Math.max(0.5, xb - xa - (last ? 0 : 2));
      if (last) s += hbar(xa, yc, w, bh, `seg ${g.cls}`);
      else s += `<rect class="bar seg ${g.cls}" x="${r1(xa)}" y="${r1(y0)}" width="${r1(w)}" height="${bh}"/>`;
      // the value sits inside its segment where it fits (ink chosen for the fill), otherwise outside with a short leader:
      // after the bar's end for the last segment, above the segment for any other
      const lab = fm(v), need = [...lab].length * 7.2 + 14;
      if (w >= need) s += `<text class="seg-in on-${g.cls}" x="${r1(xa + 7)}" y="${r1(yc + 4)}">${esc(lab)}</text>`;
      else if (o.inside) { /* a value that does not fit inside its segment is left to the tooltip and the table */ }
      else if (last) {
        s += `<path class="leader" d="M${r1(xa + w + 2)} ${r1(yc)}H${r1(xa + w + 9)}"/>`;
        s += `<text class="val" x="${r1(xa + w + 12)}" y="${r1(yc + 4)}">${esc(lab)}</text>`;
      } else {
        const cx = xa + w / 2, half = ([...lab].length * 7.2) / 2;
        if (!above.some(([a, b]) => cx - half < b + 4 && cx + half > a - 4)) {
          above.push([cx - half, cx + half]);
          s += `<path class="leader" d="M${r1(cx)} ${r1(y0 - 1)}V${r1(y0 - 7)}"/>`;
          s += `<text class="val" x="${r1(cx)}" y="${r1(y0 - 10)}" text-anchor="middle">${esc(lab)}</text>`;
        } else {
          s += `<path class="leader" d="M${r1(cx)} ${r1(y0 + bh + 1)}V${r1(y0 + bh + 7)}"/>`;
          s += `<text class="val" x="${r1(cx)}" y="${r1(y0 + bh + 18)}" text-anchor="middle">${esc(lab)}</text>`;
        }
      }
      s += `<rect class="hit" x="${r1(xa)}" y="${r1(m.t + i * rh)}" width="${r1(Math.max(4, xb - xa))}" height="${rh}"${tipOf(`${r.label}\n${g.name}: ${fm(v)}${o.unit ? ` ${o.unit}` : ""}`)}/>`;
      acc += v;
    });
  });
  if (o.axis) s += `<text class="axis-label" x="${W - m.r}" y="${H - 4}" text-anchor="end">${esc(o.axis)}</text>`;
  return svg("stack", W, H, o.aria, s);
}

// A range per row on one axis: a hollow dot at `a`, a filled dot at `b`, joined by a line; an optional second panel
// to the right draws `c` as a bar on its own scale (a separate panel, not a second axis on the same plot).
// rows: [{label, a, b, c, tip, emph}]
export function rangedot(rows, o = {}) {
  const W = o.W ?? 720, lw = o.lw ?? 180, rh = o.rh ?? 20;
  const cw = o.cw ?? 0, gap = cw ? 28 : 0;
  const m = { t: 42, r: 18, b: 10, l: lw };
  const H = m.t + m.b + rows.length * rh;
  const xa = scaleLinear().domain([o.min ?? 0, o.max ?? 100]).range([m.l, W - m.r - cw - gap]);
  const xc = cw ? scaleLinear().domain([0, o.cmax ?? Math.max(...rows.map((r) => r.c ?? 0))]).range([W - m.r - cw, W - m.r]) : null;
  const fm = o.fmt ?? ((v) => `${f(v, 0)}%`), fc = o.cfmt ?? ((v) => f(v, 0));
  const lc = o.small ? "row-label sm" : "row-label";
  let s = "";
  s += `<text class="col-head" x="${m.l}" y="12">${esc(o.head ?? "")}</text>`;
  for (const t of o.ticks ?? xa.ticks(4)) {
    s += `<line class="grid" x1="${r1(xa(t))}" x2="${r1(xa(t))}" y1="${m.t - 6}" y2="${H - m.b}"/>`;
    s += `<text class="tick" x="${r1(xa(t))}" y="${m.t - 9}" text-anchor="middle">${esc(fm(t))}</text>`;
  }
  if (xc) {
    s += `<text class="col-head" x="${r1(W - m.r - cw)}" y="12">${esc(o.chead ?? "")}</text>`;
    s += `<text class="col-scale" x="${r1(W - m.r - cw)}" y="${m.t - 9}">0</text>`;
    s += `<text class="col-scale" x="${r1(W - m.r)}" y="${m.t - 9}" text-anchor="end">${esc(fc(xc.domain()[1]))}</text>`;
  }
  rows.forEach((r, i) => {
    const yc = m.t + i * rh + rh / 2;
    s += `<text class="${lc}${r.emph ? " strong" : ""}" x="${lw - 8}" y="${r1(yc + 4)}" text-anchor="end">${esc(r.label)}</text>`;
    s += `<line class="track" x1="${m.l}" x2="${r1(xa(o.max ?? 100))}" y1="${r1(yc)}" y2="${r1(yc)}"/>`;
    if (r.a != null && r.b != null) s += `<line class="connector ${o.cls}" x1="${r1(xa(r.a))}" x2="${r1(xa(r.b))}" y1="${r1(yc)}" y2="${r1(yc)}"/>`;
    if (r.a != null) s += mark("hollow", xa(r.a), yc, 4.2, o.cls);
    if (r.b != null) s += mark("dot", xa(r.b), yc, 4.6, o.cls);
    if (xc && r.c != null) s += hbar(xc(0), yc, xc(r.c) - xc(0), Math.min(10, rh - 8), `${o.ccls ?? o.cls} side`);
    s += `<rect class="hit" x="0" y="${r1(m.t + i * rh)}" width="${W}" height="${rh}"${tipOf(r.tip)}/>`;
  });
  return svg("rangedot", W, H, o.aria, s);
}

// Two marks per row on one axis: a diamond at the published value and a dot at the value rebuilt from another
// source, the gap written beside them. rows: [{label, pub, reb, note, tip}]
export function pairdots(rows, o = {}) {
  const W = o.W ?? 720, lw = o.lw ?? 170, rh = o.rh ?? 46;
  const m = { t: 8, r: o.r ?? 150, b: 30, l: lw };
  const H = m.t + m.b + rows.length * rh;
  const x = scaleLinear().domain([o.min ?? 0, o.max ?? 20]).range([m.l, W - m.r]);
  const fm = o.fmt ?? ((v) => `${f(v, 1)}%`);
  let s = "";
  for (const t of o.ticks ?? x.ticks(4)) {
    s += `<line class="grid${t === 0 ? " zero" : ""}" x1="${r1(x(t))}" x2="${r1(x(t))}" y1="${m.t}" y2="${H - m.b + 4}"/>`;
    s += `<text class="tick" x="${r1(x(t))}" y="${H - m.b + 18}" text-anchor="middle">${esc((o.tickFmt ?? fm)(t))}</text>`;
  }
  rows.forEach((r, i) => {
    const yc = m.t + i * rh + rh / 2;
    s += `<text class="row-label" x="${lw - 10}" y="${r1(yc + 4)}" text-anchor="end">${esc(r.label)}</text>`;
    s += `<line class="track" x1="${m.l}" x2="${W - m.r}" y1="${r1(yc)}" y2="${r1(yc)}"/>`;
    s += `<line class="connector ${o.cls}" x1="${r1(x(r.reb))}" x2="${r1(x(r.pub))}" y1="${r1(yc)}" y2="${r1(yc)}"/>`;
    s += mark("dot", x(r.reb), yc, 4.8, o.cls);
    s += mark("diamond", x(r.pub), yc, 4.6, `${o.cls} pub`);
    const xr = Math.max(x(r.pub), x(r.reb)) + 12;
    s += `<text class="val" x="${r1(xr)}" y="${r1(yc + 4)}">${esc(r.note ?? "")}</text>`;
    s += `<rect class="hit" x="0" y="${r1(m.t + i * rh)}" width="${W}" height="${rh}"${tipOf(r.tip)}/>`;
  });
  return svg("pairdots", W, H, o.aria, s);
}

// A value that changes as parts are added one after another: a dot per step, joined by a step line, each step
// named under its dot. steps: [{label: [line, line], v, tip}]
export function steps(rowsIn, o = {}) {
  const W = o.W ?? 640, H = o.H ?? 200;
  const m = { t: 26, r: 24, b: 44, l: 44 };
  const n = rowsIn.length;
  const x = (i) => m.l + ((W - m.l - m.r) * (i + 0.5)) / n;
  const y = scaleLinear().domain([0, o.max ?? Math.max(...rowsIn.map((r) => r.v)) * 1.15]).nice(3).range([H - m.b, m.t]);
  const fm = o.fmt ?? ((v) => `${f(v, 1)}%`);
  let s = "";
  for (const t of y.ticks(3)) {
    s += `<line class="grid${t === 0 ? " zero" : ""}" x1="${m.l}" x2="${W - m.r}" y1="${r1(y(t))}" y2="${r1(y(t))}"/>`;
    s += `<text class="tick" x="${m.l - 6}" y="${r1(y(t) + 4)}" text-anchor="end">${esc((o.tickFmt ?? fm)(t))}</text>`;
  }
  let d = "";
  rowsIn.forEach((r, i) => {
    const xl = i ? (x(i - 1) + x(i)) / 2 : x(i) - 20, xr = i < n - 1 ? (x(i) + x(i + 1)) / 2 : x(i) + 20;
    d += `${i ? "L" : "M"}${r1(xl)} ${r1(y(r.v))}H${r1(xr)}`;
  });
  s += `<path class="ln ${o.cls}" d="${d}"/>`;
  rowsIn.forEach((r, i) => {
    s += mark("dot", x(i), y(r.v), 5, o.cls);
    s += `<text class="val" x="${r1(x(i))}" y="${r1(y(r.v) - 11)}" text-anchor="middle">${esc(fm(r.v))}</text>`;
    [].concat(r.label).forEach((ln, k) => { s += `<text class="tick" x="${r1(x(i))}" y="${r1(H - m.b + 18 + k * 14)}" text-anchor="middle">${esc(ln)}</text>`; });
    s += `<rect class="hit" x="${r1(x(i) - (W - m.l - m.r) / n / 2)}" y="${m.t}" width="${r1((W - m.l - m.r) / n)}" height="${H - m.t}"${tipOf(r.tip)}/>`;
  });
  return svg("steps", W, H, o.aria, s);
}

// Horizontal bars from zero, one per row, each in its own class, with the value at the bar's end and an optional
// dashed reference line (a pass mark), labelled above the plot. Bars may run left of zero. rows: [{label, v, cls, lab, tip}]
export function refbars(rows, o = {}) {
  const W = o.W ?? 640, lw = o.lw ?? 200, rh = o.rh ?? 28, bh = o.bh ?? 14;
  const m = { t: o.ref != null ? 26 : 8, r: o.r ?? 56, b: o.axis ? 44 : 28, l: lw };
  const H = m.t + m.b + rows.length * rh;
  const vals = rows.map((r) => r.v).filter((v) => v != null && isFinite(v));
  const x = scaleLinear().domain([o.xmin ?? Math.min(0, ...vals), o.xmax ?? Math.max(0, ...vals, o.ref ?? 0)]).range([m.l, W - m.r]);
  if (o.xmin == null || o.xmax == null) x.nice(4);
  const fm = o.fmt ?? ((v) => f(v, 2));
  const lc = o.small ? "row-label sm" : "row-label";
  let s = "";
  for (const t of o.tickValues ?? x.ticks(o.ticks ?? 4)) {
    s += `<line class="grid${t === 0 ? " zero" : ""}" x1="${r1(x(t))}" x2="${r1(x(t))}" y1="${m.t - 4}" y2="${H - m.b + 4}"/>`;
    s += `<text class="tick" x="${r1(x(t))}" y="${H - m.b + 18}" text-anchor="middle">${esc((o.tickFmt ?? fm)(t))}</text>`;
  }
  rows.forEach((r, i) => {
    const yy = m.t + i * rh + rh / 2;
    s += `<text class="${lc}${r.strong ? " strong" : ""}" x="${lw - 8}" y="${r1(yy + 4)}" text-anchor="end">${esc(r.label)}</text>`;
    if (r.v == null || !isFinite(r.v)) {
      s += `<text class="na" x="${r1(x(0) + 4)}" y="${r1(yy + 4)}">no data</text>`;
    } else {
      s += hbar(x(0), yy, x(r.v) - x(0), bh, r.cls ?? o.cls);
      const right = r.v >= 0;
      s += `<text class="val" x="${r1(right ? x(r.v) + 6 : x(r.v) - 6)}" y="${r1(yy + 4)}" text-anchor="${right ? "start" : "end"}">${esc(r.lab ?? fm(r.v))}</text>`;
    }
    s += `<rect class="hit" x="0" y="${r1(m.t + i * rh)}" width="${W}" height="${rh}"${tipOf(r.tip ?? `${r.label}\n${fm(r.v)}`)}/>`;
  });
  if (o.ref != null) {
    s += `<line class="refline" x1="${r1(x(o.ref))}" x2="${r1(x(o.ref))}" y1="${m.t - 6}" y2="${H - m.b + 4}"/>`;
    const anchor = x(o.ref) > W - m.r - 60 ? "end" : x(o.ref) < m.l + 60 ? "start" : "middle";
    s += `<text class="axis-label" x="${r1(x(o.ref))}" y="${m.t - 10}" text-anchor="${anchor}">${esc(o.refLabel ?? fm(o.ref))}</text>`;
  }
  if (o.axis) s += `<text class="axis-label" x="${W - m.r}" y="${H - 6}" text-anchor="end">${esc(o.axis)}</text>`;
  return svg("refbars", W, H, o.aria, s);
}
