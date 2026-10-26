// Charts for the El Niño and rice main page, drawn at build time as plain SVG strings (after the GDP case's lib/story-charts.js).
// Every value comes from the records the pipeline wrote; nothing here computes a result.
//
// Colours come from classes (styles/main.css): k-1 .. k-5 are the five validated categorical slots, k-off the official
// series, k-mute context marks. Text wears ink tokens, never a series colour. Each chart is an <svg role="img"> with an
// aria-label and hover/keyboard targets carrying `data-tip` (lib/tip.js). Marks are thin: 2px lines, bars at most 24px,
// a 2px surface gap between stacked segments, 4px rounded data ends. A chart may be drawn twice, wide and narrow
// (`both`), so that its text stays at 11px or more on a phone.
import { scaleLinear, hierarchy, treemap, treemapSquarify } from "d3";
import { f } from "./fmt-page.js";

const esc = (s) => String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;");
const r1 = (x) => Math.round(x * 10) / 10;
const KEYS = " Arrow keys read each mark.";
const tipOf = (t) => (t ? ` data-tip="${esc(t)}"` : "");
const svg = (cls, W, H, aria, body, keys = true) =>
  `<svg class="chart ${cls}" viewBox="0 0 ${W} ${r1(H)}" role="img"${keys ? ' tabindex="0"' : ""} aria-label="${esc((aria ?? "") + (keys ? KEYS : ""))}">${body}</svg>`;

// a wide and a narrow drawing of the same chart; CSS shows one of the two by width
export const both = (fn, a, wide = {}, narrow = {}) =>
  `<div class="cw">${fn(a, { ...wide })}</div><div class="cn">${fn(a, { W: 360, narrow: true, ...narrow })}</div>`;

// A bar with a rounded data end and a square base, growing up (h > 0) or down (h < 0) from y0.
function vbar(x, y0, w, h, cls, r = 4) {
  const ah = Math.abs(h);
  if (ah < 0.6) return `<line class="zero ${cls}" x1="${r1(x)}" x2="${r1(x + w)}" y1="${r1(y0)}" y2="${r1(y0)}"/>`;
  const rr = Math.min(r, ah, w / 2);
  if (h > 0) {   // upward: data end at the top
    const yt = y0 - ah;
    return `<path class="bar ${cls}" d="M${r1(x)} ${r1(y0)}V${r1(yt + rr)}A${rr} ${rr} 0 0 1 ${r1(x + rr)} ${r1(yt)}H${r1(x + w - rr)}`
      + `A${rr} ${rr} 0 0 1 ${r1(x + w)} ${r1(yt + rr)}V${r1(y0)}Z"/>`;
  }
  const yb = y0 + ah;
  return `<path class="bar ${cls}" d="M${r1(x)} ${r1(y0)}V${r1(yb - rr)}A${rr} ${rr} 0 0 0 ${r1(x + rr)} ${r1(yb)}H${r1(x + w - rr)}`
    + `A${rr} ${rr} 0 0 0 ${r1(x + w)} ${r1(yb - rr)}V${r1(y0)}Z"/>`;
}
// A horizontal bar with a rounded data end, growing right (w > 0) or left (w < 0) from x0.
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

// Horizontal bars from a zero line, the value written at each bar's tip. rows: [{label, v, cls, lab, tip}]
export function hbars(rows, o = {}) {
  const W = o.W ?? 640, lw = o.lw ?? (o.narrow ? 120 : 190), rh = o.rh ?? 28, bh = Math.min(o.bh ?? 14, 24);
  const m = { t: 8, r: o.r ?? (o.narrow ? 54 : 70), b: 26, l: lw };
  const H = m.t + m.b + rows.length * rh;
  const vals = rows.map((r) => r.v).filter((v) => v != null && isFinite(v));
  const x = scaleLinear().domain([Math.min(0, o.min ?? 0, ...vals), o.max ?? Math.max(0, ...vals)]).nice(4).range([m.l, W - m.r]);
  const fm = o.fmt ?? ((v) => f(v, 1));
  let s = "";
  for (const t of x.ticks(o.narrow ? 3 : 4)) {
    s += `<line class="grid${t === 0 ? " zero" : ""}" x1="${r1(x(t))}" x2="${r1(x(t))}" y1="${m.t - 4}" y2="${H - m.b + 4}"/>`;
    s += `<text class="tick" x="${r1(x(t))}" y="${H - m.b + 18}" text-anchor="middle">${esc((o.tickFmt ?? fm)(t))}</text>`;
  }
  rows.forEach((r, i) => {
    const yy = m.t + i * rh + rh / 2;
    s += `<text class="row-label${r.strong ? " strong" : ""}" x="${lw - 8}" y="${r1(yy + 4)}" text-anchor="end">${esc(r.label)}</text>`;
    if (r.v == null) return;
    s += hbar(x(0), yy, x(r.v) - x(0), bh, r.cls ?? o.cls ?? "k-1");
    const tx = r.v >= 0 ? x(r.v) + 6 : x(r.v) - 6;
    s += `<text class="val" x="${r1(tx)}" y="${r1(yy + 4)}" text-anchor="${r.v >= 0 ? "start" : "end"}">${esc(r.lab ?? fm(r.v))}</text>`;
    s += `<rect class="hit" x="0" y="${r1(m.t + i * rh)}" width="${W}" height="${rh}"${tipOf(r.tip ?? `${r.label}\n${fm(r.v)}`)}/>`;
  });
  return svg("hbars", W, H, o.aria, s);
}

// Lines over a numeric x (years, or years with quarters as fractions), with optional bands, reference lines, shaded
// spans and vertical marks; one hover target per x step. o.series: [{cls, pts: [{x, y}], w, end, dash}]
export function lines(o = {}) {
  const W = o.W ?? 640, H = o.H ?? (o.narrow ? 250 : 280);
  const m = { t: o.top ?? 22, r: o.r ?? (o.narrow ? 46 : 64), b: 28, l: o.l ?? (o.narrow ? 36 : 44) };
  const allY = [];
  for (const sr of o.series ?? []) for (const p of sr.pts) if (p.y != null) allY.push(p.y);
  for (const b of o.bands ?? []) for (const p of b.pts) { if (p.lo != null) allY.push(p.lo); if (p.hi != null) allY.push(p.hi); }
  for (const rf of o.refs ?? []) allY.push(rf.y);
  const x = scaleLinear().domain([o.x0, o.x1]).range([m.l, W - m.r]);
  const y = scaleLinear().domain([o.y0 ?? Math.min(0, ...allY), o.y1 ?? Math.max(...allY)]).nice(o.narrow ? 4 : 5).range([H - m.b, m.t]);
  const fy = o.yfmt ?? ((v) => f(v, 0)), fx = o.xfmt ?? ((v) => String(v));
  let s = "";
  for (const sp of o.spans ?? []) {
    s += `<rect class="span ${sp.cls ?? ""}" x="${r1(x(sp.x0))}" y="${m.t}" width="${r1(Math.max(1, x(sp.x1) - x(sp.x0)))}" height="${r1(H - m.b - m.t)}"/>`;
    if (sp.label) s += `<text class="note" x="${r1(x(sp.x0) + 4)}" y="${m.t + 12}">${esc(sp.label)}</text>`;
  }
  for (const t of y.ticks(o.narrow ? 4 : 5)) {
    s += `<line class="grid${t === 0 ? " zero" : ""}" x1="${m.l}" x2="${W - m.r}" y1="${r1(y(t))}" y2="${r1(y(t))}"/>`;
    s += `<text class="tick" x="${m.l - 6}" y="${r1(y(t)) + 4}" text-anchor="end">${esc(fy(t))}</text>`;
  }
  for (const t of o.xticks ?? x.ticks(o.narrow ? 4 : 7)) {
    s += `<text class="tick" x="${r1(x(t))}" y="${H - 8}" text-anchor="middle">${esc(fx(t))}</text>`;
  }
  for (const b of o.bands ?? []) {
    const pts = b.pts.filter((p) => p.lo != null && p.hi != null);
    if (pts.length < 2) continue;
    const top = pts.map((p, i) => `${i ? "L" : "M"}${r1(x(p.x))} ${r1(y(p.hi))}`).join("");
    const bot = [...pts].reverse().map((p) => `L${r1(x(p.x))} ${r1(y(p.lo))}`).join("");
    s += `<path class="band ${b.cls ?? ""}" d="${top}${bot}Z"/>`;
  }
  for (const rf of o.refs ?? []) {
    s += `<line class="refline ${rf.cls ?? ""}" x1="${m.l}" x2="${W - m.r}" y1="${r1(y(rf.y))}" y2="${r1(y(rf.y))}"/>`;
    if (rf.label) s += `<text class="note" x="${W - m.r - 4}" y="${r1(y(rf.y) - 5)}" text-anchor="end">${esc(rf.label)}</text>`;
  }
  for (const sr of o.series ?? []) {
    let d = "", pen = false;
    for (const p of sr.pts) {
      if (p.y == null) { pen = false; continue; }
      d += `${pen ? "L" : "M"}${r1(x(p.x))} ${r1(y(p.y))}`;
      pen = true;
    }
    s += `<path class="ln ${sr.cls}${sr.dash ? " dash" : ""}" d="${d}"${sr.w ? ` style="stroke-width:${sr.w}px"` : ""}/>`;
    if (sr.dots) for (const p of sr.pts) if (p.y != null) s += `<circle class="pt ${sr.cls}" cx="${r1(x(p.x))}" cy="${r1(y(p.y))}" r="${p.big ? 4.5 : 3}"/>`;
    const last = [...sr.pts].reverse().find((p) => p.y != null);
    if (last && sr.end) {
      s += `<circle class="pt ${sr.cls}" cx="${r1(x(last.x))}" cy="${r1(y(last.y))}" r="4"/>`;
      s += `<text class="val" x="${r1(x(last.x) + 7)}" y="${r1(y(last.y) + 4 + (sr.endDy ?? 0))}">${esc(sr.end)}</text>`;
    }
  }
  for (const mk of o.marks ?? []) {
    s += `<line class="mark" x1="${r1(x(mk.x))}" x2="${r1(x(mk.x))}" y1="${m.t - 2}" y2="${H - m.b}"/>`;
    if (mk.label) s += `<text class="note${mk.strong ? " strong" : ""}" x="${r1(x(mk.x) + (mk.anchor === "end" ? -4 : 4))}" y="${r1(m.t + 10 + (mk.dy ?? 0))}" text-anchor="${mk.anchor ?? "start"}">${esc(mk.label)}</text>`;
  }
  for (const n of o.notes ?? []) {
    s += `<text class="note${n.strong ? " strong" : ""}" x="${r1(x(n.x))}" y="${r1(y(n.y) + (n.dy ?? 0))}" text-anchor="${n.anchor ?? "start"}">${esc(n.text)}</text>`;
  }
  const tips = o.tips ?? [];
  if (tips.length) {
    const xs = tips.map((t) => x(t.x));
    tips.forEach((t, i) => {
      const a = i ? (xs[i - 1] + xs[i]) / 2 : m.l, b = i < xs.length - 1 ? (xs[i] + xs[i + 1]) / 2 : W - m.r;
      s += `<rect class="hit" x="${r1(a)}" y="${m.t}" width="${r1(Math.max(1, b - a))}" height="${r1(H - m.b - m.t)}"${tipOf(t.text)}/>`;
    });
  }
  if (o.ylab) s += `<text class="axis-label" x="${m.l - 6}" y="${m.t - 9}">${esc(o.ylab)}</text>`;
  return svg(`lines ${o.cls ?? ""}`, W, H, o.aria, s);
}

// Vertical columns, positive and negative, one per category, with optional points or a line over them.
// rows: [{label, v, cls, tip, tick}]; o.over: [{i, y}] drawn as a line with dots (same unit, one axis)
export function columns(rows, o = {}) {
  const W = o.W ?? 640, H = o.H ?? (o.narrow ? 230 : 260);
  const m = { t: o.top ?? 20, r: 12, b: 28, l: o.narrow ? 36 : 44 };
  const vals = rows.map((r) => r.v).filter((v) => v != null);
  for (const p of o.over ?? []) if (p.y != null) vals.push(p.y);
  for (const rf of o.refs ?? []) vals.push(rf.y);
  const y = scaleLinear().domain([Math.min(0, o.y0 ?? 0, ...vals), Math.max(0, o.y1 ?? 0, ...vals)]).nice(4).range([H - m.b, m.t]);
  const step = (W - m.l - m.r) / rows.length, bw = Math.min(24, step * 0.66);
  const cx = (i) => m.l + step * i + step / 2;
  const fy = o.yfmt ?? ((v) => f(v, 0));
  let s = "";
  for (const t of y.ticks(4)) {
    s += `<line class="grid${t === 0 ? " zero" : ""}" x1="${m.l}" x2="${W - m.r}" y1="${r1(y(t))}" y2="${r1(y(t))}"/>`;
    s += `<text class="tick" x="${m.l - 6}" y="${r1(y(t)) + 4}" text-anchor="end">${esc(fy(t))}</text>`;
  }
  for (const rf of o.refs ?? []) {
    s += `<line class="refline ${rf.cls ?? ""}" x1="${m.l}" x2="${W - m.r}" y1="${r1(y(rf.y))}" y2="${r1(y(rf.y))}"/>`;
    if (rf.label) s += `<text class="note" x="${W - m.r - 2}" y="${r1(y(rf.y) - 5)}" text-anchor="end">${esc(rf.label)}</text>`;
  }
  rows.forEach((r, i) => {
    if (r.v != null) s += vbar(cx(i) - bw / 2, y(0), bw, y(0) - y(r.v), r.cls ?? o.cls ?? "k-1");
    if (r.tick !== false && (r.tick || !o.every || i % o.every === 0))
      s += `<text class="tick" x="${r1(cx(i))}" y="${H - 9}" text-anchor="middle">${esc(r.tickLabel ?? r.label)}</text>`;
  });
  if (o.over?.length) {
    let d = "";
    o.over.forEach((p, k) => { if (p.y != null) d += `${d ? "L" : "M"}${r1(cx(p.i))} ${r1(y(p.y))}`; });
    s += `<path class="ln ${o.overCls ?? "k-off"}" d="${d}"/>`;
    for (const p of o.over) if (p.y != null) s += `<circle class="pt ${o.overCls ?? "k-off"}" cx="${r1(cx(p.i))}" cy="${r1(y(p.y))}" r="3.2"/>`;
  }
  rows.forEach((r, i) => {
    s += `<rect class="hit" x="${r1(m.l + step * i)}" y="${m.t}" width="${r1(step)}" height="${r1(H - m.b - m.t)}"${tipOf(r.tip ?? `${r.label}\n${fy(r.v)}`)}/>`;
  });
  if (o.ylab) s += `<text class="axis-label" x="${m.l - 6}" y="${m.t - 8}">${esc(o.ylab)}</text>`;
  return svg("columns", W, H, o.aria, s);
}

// Stacked columns around zero: positive parts stack up, negative parts down, each segment separated by a 2px gap in
// the surface colour; a dot marks each column's total. keys: [{key, cls, name}]; rows: [{label, parts: {key: v}, total, tip}]
export function stacked(rows, keys, o = {}) {
  const W = o.W ?? 640, H = o.H ?? (o.narrow ? 260 : 300);
  const m = { t: 18, r: 12, b: 28, l: o.narrow ? 34 : 44 };
  let lo = 0, hi = 0;
  for (const r of rows) {
    let p = 0, n = 0;
    for (const k of keys) { const v = r.parts[k.key] ?? 0; if (v > 0) p += v; else n += v; }
    hi = Math.max(hi, p, r.total ?? 0); lo = Math.min(lo, n, r.total ?? 0);
  }
  const y = scaleLinear().domain([lo, hi]).nice(5).range([H - m.b, m.t]);
  const step = (W - m.l - m.r) / rows.length, bw = Math.min(24, step * 0.66);
  const fy = o.yfmt ?? ((v) => f(v, 0));
  let s = "";
  for (const t of y.ticks(5)) {
    s += `<line class="grid${t === 0 ? " zero" : ""}" x1="${m.l}" x2="${W - m.r}" y1="${r1(y(t))}" y2="${r1(y(t))}"/>`;
    s += `<text class="tick" x="${m.l - 6}" y="${r1(y(t)) + 4}" text-anchor="end">${esc(fy(t))}</text>`;
  }
  rows.forEach((r, i) => {
    const x0 = m.l + step * i + (step - bw) / 2;
    let up = 0, dn = 0;
    for (const k of keys) {
      const v = r.parts[k.key] ?? 0;
      if (!v) continue;
      const a = v > 0 ? up : dn, b = a + v;
      const ya = y(a), yb = y(b);
      const top = Math.min(ya, yb), h = Math.abs(yb - ya);
      if (h > 2.2) s += `<rect class="seg ${k.cls}" x="${r1(x0)}" y="${r1(top + 1)}" width="${r1(bw)}" height="${r1(h - 2)}" rx="1.5"/>`;
      else if (h > 0.4) s += `<rect class="seg ${k.cls}" x="${r1(x0)}" y="${r1(top)}" width="${r1(bw)}" height="${r1(Math.max(0.8, h))}"/>`;
      if (v > 0) up = b; else dn = b;
    }
    if (r.total != null) s += `<circle class="total" cx="${r1(x0 + bw / 2)}" cy="${r1(y(r.total))}" r="4"/>`;
    if (!o.every || i % o.every === 0 || r.tick) s += `<text class="tick" x="${r1(x0 + bw / 2)}" y="${H - 9}" text-anchor="middle">${esc(r.tickLabel ?? r.label)}</text>`;
    s += `<rect class="hit" x="${r1(m.l + step * i)}" y="${m.t}" width="${r1(step)}" height="${r1(H - m.b - m.t)}"${tipOf(r.tip)}/>`;
  });
  if (o.ylab) s += `<text class="axis-label" x="${m.l - 6}" y="${m.t - 6}">${esc(o.ylab)}</text>`;
  return svg("stacked", W, H, o.aria, s);
}

// Blocks sized by share (a squarified treemap). items: [{name, v, cls, tip, short}]; a block's label is written only
// where it fits with room to spare, so no label is ever clipped.
export function blocks(items, o = {}) {
  const W = o.W ?? 640, H = o.H ?? (o.narrow ? 420 : 340);
  const root = hierarchy({ children: items }).sum((d) => d.v ?? 0).sort((a, b) => b.value - a.value);
  treemap().tile(treemapSquarify.ratio(1.2)).size([W, H]).paddingInner(2).round(true)(root);
  const cw = 6.6;   // rough width of one character at 11.5px
  let s = "";
  for (const n of root.leaves()) {
    const d = n.data, w = n.x1 - n.x0, h = n.y1 - n.y0;
    s += `<rect class="blk ${d.cls ?? ""}" x="${n.x0}" y="${n.y0}" width="${Math.max(0, w)}" height="${Math.max(0, h)}" rx="3"${tipOf(d.tip)}/>`;
    const lab = w > (d.name.length * cw + 14) ? d.name : d.short && w > d.short.length * cw + 14 ? d.short : "";
    const val = d.lab ?? "";
    if (lab && h > 34) {
      s += `<text class="blk-l" x="${n.x0 + 7}" y="${n.y0 + 17}">${esc(lab)}</text>`;
      if (val && h > 50) s += `<text class="blk-v" x="${n.x0 + 7}" y="${n.y0 + 34}">${esc(val)}</text>`;
    } else if (val && w > val.length * cw + 10 && h > 20) {
      s += `<text class="blk-v" x="${n.x0 + 5}" y="${n.y0 + 15}">${esc(val)}</text>`;
    }
  }
  return svg("blocks", W, H, o.aria, s);
}

// Parts of one whole on a 0-100% track: [{label, parts: [{v (0-100), cls, lab}], tip}]
export function shareBars(rows, o = {}) {
  const W = o.W ?? 640, lw = o.narrow ? 0 : 170, rh = o.narrow ? 58 : 44, bh = 22;
  const m = { t: 6, r: 10, b: 22, l: lw };
  const H = m.t + m.b + rows.length * rh;
  const x = scaleLinear().domain([0, 100]).range([m.l, W - m.r]);
  let s = "";
  for (const t of [0, 25, 50, 75, 100]) {
    s += `<line class="grid${t === 0 ? " zero" : ""}" x1="${r1(x(t))}" x2="${r1(x(t))}" y1="${m.t}" y2="${H - m.b + 4}"/>`;
    s += `<text class="tick" x="${r1(x(t))}" y="${H - 6}" text-anchor="middle">${t}%</text>`;
  }
  rows.forEach((r, i) => {
    const top = m.t + i * rh, yy = top + (o.narrow ? 32 : rh / 2);
    if (o.narrow) s += `<text class="row-label" x="${m.l}" y="${top + 14}">${esc(r.label)}</text>`;
    else s += `<text class="row-label" x="${lw - 10}" y="${r1(yy + 4)}" text-anchor="end">${esc(r.label)}</text>`;
    let a = 0;
    for (const p of r.parts) {
      const x0 = x(a), x1 = x(a + p.v);
      s += `<rect class="seg ${p.cls}" x="${r1(x0 + (a ? 1 : 0))}" y="${r1(yy - bh / 2)}" width="${r1(Math.max(0.8, x1 - x0 - (a ? 1 : 0) - (a + p.v < 100 ? 1 : 0)))}" height="${bh}" rx="2"/>`;
      if (p.lab && x1 - x0 > p.lab.length * 7.4 + 10) s += `<text class="seg-l${p.dark ? " dark" : ""}" x="${r1(x0 + 7)}" y="${r1(yy + 4)}">${esc(p.lab)}</text>`;
      a += p.v;
    }
    s += `<rect class="hit" x="0" y="${r1(top)}" width="${W}" height="${rh}"${tipOf(r.tip)}/>`;
  });
  return svg("shares", W, H, o.aria, s);
}


// Dots on two numeric axes, with an optional straight line and labelled dots. o.pts: [{x, y, cls, tip, label, big}],
// o.line: [{x, y}, {x, y}], o.xfmt / o.yfmt, o.xlab / o.ylab. The hover targets are the dots themselves (a little larger
// than drawn), so neighbouring seasons can each be read.
export function scatter(o = {}) {
  const W = o.W ?? 640, H = o.H ?? (o.narrow ? 300 : 340);
  const m = { t: o.top ?? 18, r: o.r ?? (o.narrow ? 14 : 22), b: 40, l: o.l ?? (o.narrow ? 40 : 50) };
  const xs = o.pts.map((p) => p.x).concat((o.line ?? []).map((p) => p.x)), ys = o.pts.map((p) => p.y).concat((o.line ?? []).map((p) => p.y));
  const x0s = scaleLinear().domain([o.x0 ?? Math.min(...xs), o.x1 ?? Math.max(...xs)]);
  const x = (o.xnice === false ? x0s : x0s.nice(o.narrow ? 4 : 6)).range([m.l, W - m.r]);
  const y = scaleLinear().domain([o.y0 ?? Math.min(0, ...ys), o.y1 ?? Math.max(0, ...ys)]).nice(o.narrow ? 4 : 6).range([H - m.b, m.t]);
  const fx = o.xfmt ?? ((v) => f(v, 1)), fy = o.yfmt ?? ((v) => f(v, 0));
  let s = "";
  for (const t of y.ticks(o.narrow ? 4 : 6)) {
    s += `<line class="grid${t === 0 ? " zero" : ""}" x1="${m.l}" x2="${W - m.r}" y1="${r1(y(t))}" y2="${r1(y(t))}"/>`;
    s += `<text class="tick" x="${m.l - 6}" y="${r1(y(t)) + 4}" text-anchor="end">${esc(fy(t))}</text>`;
  }
  for (const t of o.xticks ?? x.ticks(o.narrow ? 4 : 6)) {
    s += `<line class="grid${t === 0 ? " zero" : ""}" x1="${r1(x(t))}" x2="${r1(x(t))}" y1="${m.t}" y2="${H - m.b}"/>`;
    s += `<text class="tick" x="${r1(x(t))}" y="${H - m.b + 17}" text-anchor="middle">${esc(fx(t))}</text>`;
  }
  if (o.xlab) s += `<text class="axis-label" x="${W - m.r}" y="${H - 6}" text-anchor="end">${esc(o.xlab)}</text>`;
  if (o.ylab) s += `<text class="axis-label" x="${m.l - 6}" y="${m.t - 6}">${esc(o.ylab)}</text>`;
  if (o.line?.length === 2) {
    const [a, b] = o.line;
    s += `<line class="fitline ${o.lineCls ?? ""}" x1="${r1(x(a.x))}" y1="${r1(y(a.y))}" x2="${r1(x(b.x))}" y2="${r1(y(b.y))}"/>`;
    if (o.lineLabel) s += `<text class="note strong" x="${r1(x(b.x) - 4)}" y="${r1(y(b.y) - 8)}" text-anchor="end">${esc(o.lineLabel)}</text>`;
  }
  for (const p of o.pts) {
    s += `<circle class="dot ${p.cls ?? "k-1"}" cx="${r1(x(p.x))}" cy="${r1(y(p.y))}" r="${p.big ? 5.5 : 4}"/>`;
  }
  // labels, nudged down when they would overlap one already placed (about 7 px a character at 12 px)
  const placed = [];
  for (const p of o.pts.filter((q) => q.label).sort((a, b) => y(a.y) - y(b.y))) {
    const right = x(p.x) < W - 80, w = p.label.length * 7;
    const bx0 = right ? x(p.x) + 8 : x(p.x) - 8 - w, bx1 = bx0 + w;
    let ty = y(p.y) + 4;
    for (let k = 0; k < 6; k++) {
      const hit = placed.find((q) => !(bx1 < q.x0 || bx0 > q.x1) && Math.abs(q.y - ty) < 14);
      if (!hit) break;
      ty = hit.y + 14;
    }
    placed.push({ x0: bx0, x1: bx1, y: ty });
    s += `<text class="note strong" x="${r1(x(p.x) + (right ? 8 : -8))}" y="${r1(ty)}" text-anchor="${right ? "start" : "end"}">${esc(p.label)}</text>`;
  }
  for (const p of o.pts) s += `<circle class="hit" cx="${r1(x(p.x))}" cy="${r1(y(p.y))}" r="9"${tipOf(p.tip)}/>`;
  return svg(`scatter ${o.cls ?? ""}`, W, H, o.aria, s);
}
