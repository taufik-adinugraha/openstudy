// Charts for the forest main page and article, drawn at build time as plain SVG strings (after the air-quality case's
// lib/story-charts.js, itself after the El Niño case's). Every value comes from the records the pipeline wrote; nothing
// here computes a result.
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
  for (const w of o.wins ?? []) {
    const xa = m.l + step * w.i0 + 2, xb = m.l + step * (w.i1 + 1) - 2, yy = y(w.y);
    s += `<rect class="win" x="${r1(xa)}" y="${m.t}" width="${r1(xb - xa)}" height="${r1(H - m.b - m.t)}"/>`;
    s += `<line class="winline" x1="${r1(xa)}" x2="${r1(xb)}" y1="${r1(yy)}" y2="${r1(yy)}"/>`;
    // the label sits at the top of its shaded window, clear of the bars and of the next window's label
    if (w.label) s += `<text class="note strong winlab" x="${r1((xa + xb) / 2)}" y="${r1(m.t + 13)}" text-anchor="middle">${esc(w.label)}</text>`;
  }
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
  for (const c of o.curves ?? []) {
    s += `<path class="fitcurve ${c.cls ?? ""}" d="${c.pts.map((p, i) => `${i ? "L" : "M"}${r1(x(p.x))} ${r1(y(p.y))}`).join("")}"/>`;
    if (c.label) { const e = c.pts[c.pts.length - 1]; s += `<text class="note strong" x="${r1(x(e.x) - 4)}" y="${r1(y(e.y) - 8)}" text-anchor="end">${esc(c.label)}</text>`; }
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

// ── charts added for the air-quality page ─────────────────────────────────────────────────────────────────────────

// Values and limits on one axis: limits are dashed lines with their label above, values are dots on the axis with their
// label above; labels that would collide drop to a lower row. o.marks: [{v, label, kind: "limit" | "value", cls, tip}]
export function scale1d(o = {}) {
  const W = o.W ?? 640, rowH = 15, rows = o.narrow ? 4 : 3;
  const m = { t: 10 + rows * rowH, r: o.narrow ? 18 : 28, b: 46, l: o.narrow ? 14 : 22 };
  const H = m.t + 34 + m.b;
  const vals = o.marks.map((k) => k.v);
  const x = scaleLinear().domain([o.x0 ?? 0, o.x1 ?? Math.max(...vals)]).nice(o.narrow ? 4 : 6).range([m.l, W - m.r]);
  const yA = H - m.b;
  let s = `<line class="axisline" x1="${m.l}" x2="${W - m.r}" y1="${yA}" y2="${yA}"/>`;
  for (const t of x.ticks(o.narrow ? 4 : 8)) {
    s += `<line class="grid" x1="${r1(x(t))}" x2="${r1(x(t))}" y1="${yA}" y2="${yA + 5}"/>`;
    s += `<text class="tick" x="${r1(x(t))}" y="${yA + 19}" text-anchor="middle">${esc((o.xfmt ?? ((v) => f(v, 0)))(t))}</text>`;
  }
  if (o.unit) s += `<text class="axis-label" x="${W - m.r}" y="${H - 4}" text-anchor="end">${esc(o.unit)}</text>`;
  const placed = [];
  const sorted = [...o.marks].sort((a, b) => a.v - b.v);
  for (const k of sorted) {
    const xx = x(k.v), label = o.narrow && k.short ? k.short : k.label, w = label.length * 7.2 + 6;   // IBM Plex Mono at 12px
    const span = (anchor) => { const x0 = anchor === "end" ? xx - w : anchor === "start" ? xx : xx - w / 2; return [x0, x0 + w]; };
    const clash = (row, x0, x1) => placed.some((p) => p.row === row && !(x1 < p.x0 - 10 || x0 > p.x1 + 10));
    // the first row and side where the label overlaps no label, no leader from above crosses it, and its own leader
    // crosses no label below; failing that, the first row where it overlaps no label
    let pick = null;
    for (let row = 0; row < rows && !pick; row++) for (const anchor of ["middle", "start", "end"]) {
      const [x0, x1] = span(anchor);
      if (x0 < 2 || x1 > W - 2 || clash(row, x0, x1)) continue;
      if (placed.some((p) => p.row < row && p.xx >= x0 - 6 && p.xx <= x1 + 6)) continue;
      if (placed.some((p) => p.row > row && xx >= p.x0 - 6 && xx <= p.x1 + 6)) continue;
      pick = { row, anchor, x0, x1 };
      break;
    }
    if (!pick) {
      const anchor = xx + w / 2 > W - 4 ? "end" : xx - w / 2 < 4 ? "start" : "middle", [x0, x1] = span(anchor);
      let row = 0;
      while (row < rows - 1 && clash(row, x0, x1)) row++;
      pick = { row, anchor, x0, x1 };
    }
    const { row, anchor, x0 } = pick;
    placed.push({ ...pick, xx });
    const ly = m.t - 4 - (rows - 1 - row) * rowH;
    if (k.kind === "limit") s += `<line class="limitline" x1="${r1(xx)}" x2="${r1(xx)}" y1="${r1(ly + 4)}" y2="${yA}"/>`;
    else s += `<line class="leader" x1="${r1(xx)}" x2="${r1(xx)}" y1="${r1(ly + 4)}" y2="${yA - 7}"/>`
      + `<circle class="pt ${k.cls ?? "k-1"}" cx="${r1(xx)}" cy="${yA}" r="${k.big ? 6.5 : 5}"/>`;
    s += `<text class="${k.kind === "limit" ? "note" : "note strong"}" x="${r1(xx)}" y="${r1(ly)}" text-anchor="${anchor}">${esc(label)}</text>`;
    s += `<rect class="hit" x="${r1(Math.min(x0, xx - 8))}" y="${r1(ly - 12)}" width="${r1(Math.max(w, 16))}" height="${r1(yA - ly + 18)}"${tipOf(k.tip ?? `${label}\n${f(k.v, 1)}`)}/>`;
  }
  return svg("scale1d", W, H, o.aria, s);
}

// Ranges on a 0-100% track: each row a bar from lo to hi (a dot when lo = hi), labelled at its right.
// rows: [{label, lo, hi, cls, lab, tip, sub}]
export function ranges(rows, o = {}) {
  const W = o.W ?? 640, lw = o.narrow ? 0 : (o.lw ?? 210), rh = o.narrow ? 46 : 32, bh = 12;
  const m = { t: 6, r: o.narrow ? 16 : 64, b: 26, l: lw || 10 };
  const H = m.t + m.b + rows.length * rh;
  const x = scaleLinear().domain([0, o.x1 ?? 60]).range([m.l, W - m.r]);
  let s = "";
  for (const t of x.ticks(o.narrow ? 3 : 6)) {
    s += `<line class="grid${t === 0 ? " zero" : ""}" x1="${r1(x(t))}" x2="${r1(x(t))}" y1="${m.t}" y2="${H - m.b + 4}"/>`;
    s += `<text class="tick" x="${r1(x(t))}" y="${H - 8}" text-anchor="middle">${esc(o.xfmt ? o.xfmt(t) : `${t}%`)}</text>`;
  }
  rows.forEach((r, i) => {
    const top = m.t + i * rh, yy = top + (o.narrow ? 31 : rh / 2);
    if (o.narrow) s += `<text class="row-label" x="${m.l}" y="${top + 13}">${esc(r.label)}</text>`;
    else s += `<text class="row-label" x="${lw - 10}" y="${r1(yy + 4)}" text-anchor="end">${esc(r.label)}</text>`;
    const a = x(r.lo), b = x(r.hi ?? r.lo);
    if (b - a < 3) s += `<circle class="pt ${r.cls ?? "k-1"}" cx="${r1(a)}" cy="${r1(yy)}" r="5.5"/>`;
    else s += `<rect class="bar ${r.cls ?? "k-1"}" x="${r1(a)}" y="${r1(yy - bh / 2)}" width="${r1(b - a)}" height="${bh}" rx="${bh / 2}"/>`;
    s += `<text class="val" x="${r1(Math.max(a, b) + 9)}" y="${r1(yy + 4)}">${esc(r.lab)}</text>`;
    s += `<rect class="hit" x="0" y="${r1(top)}" width="${W}" height="${rh}"${tipOf(r.tip)}/>`;
  });
  return svg("ranges", W, H, o.aria, s);
}

// Two category rulers on one concentration axis (the two scales of chapter 3): each ruler is a run of coloured bands,
// named inside when the name fits and in the hover read-out always. rulers: [{name, bands: [{lo, hi, name, cls, tip}]}];
// o.marker: {v, label} draws one concentration across both.
export function rulers(list, o = {}) {
  const W = o.W ?? 640, lw = o.narrow ? 0 : 92, rh = o.narrow ? 54 : 44, bh = 26;
  const m = { t: o.marker ? 34 : 8, r: 14, b: o.unit ? 46 : 30, l: lw || 6 };
  const H = m.t + m.b + list.length * rh;
  const x = scaleLinear().domain([0, o.x1]).range([m.l, W - m.r]);
  let s = "";
  list.forEach((ru, i) => {
    const top = m.t + i * rh, y0 = top + (o.narrow ? 22 : (rh - bh) / 2);
    if (o.narrow) s += `<text class="row-label strong" x="${m.l}" y="${top + 13}">${esc(ru.name)}</text>`;
    else s += `<text class="row-label strong" x="${lw - 10}" y="${r1(y0 + bh / 2 + 4)}" text-anchor="end">${esc(ru.name)}</text>`;
    for (const b of ru.bands) {
      const a = x(Math.max(0, b.lo)), e = x(Math.min(o.x1, b.hi));
      if (e <= a) continue;
      s += `<rect class="cat ${b.cls}" x="${r1(a + 1)}" y="${r1(y0)}" width="${r1(Math.max(1, e - a - 2))}" height="${bh}" rx="2"${tipOf(b.tip)}/>`;
      const lab = b.short && (e - a) < b.name.length * 6.4 + 10 ? b.short : b.name;
      if ((e - a) > lab.length * 6.4 + 10) s += `<text class="cat-l ${b.ink ?? ""}" x="${r1(a + 6)}" y="${r1(y0 + bh / 2 + 4)}">${esc(lab)}</text>`;
    }
  });
  for (const t of x.ticks(o.narrow ? 4 : 10)) {
    s += `<line class="grid" x1="${r1(x(t))}" x2="${r1(x(t))}" y1="${H - m.b}" y2="${H - m.b + 5}"/>`;
    s += `<text class="tick" x="${r1(x(t))}" y="${H - m.b + 19}" text-anchor="middle">${esc(f(t, 0))}</text>`;
  }
  if (o.unit) s += `<text class="axis-label" x="${W - m.r}" y="${H - 4}" text-anchor="end">${esc(o.unit)}</text>`;
  if (o.marker && o.marker.v <= o.x1) {
    const xx = x(o.marker.v);
    s += `<line class="marker" x1="${r1(xx)}" x2="${r1(xx)}" y1="${m.t - 6}" y2="${H - m.b}"/>`;
    s += `<text class="note strong" x="${r1(xx)}" y="${m.t - 12}" text-anchor="${xx > W * 0.7 ? "end" : xx < W * 0.3 ? "start" : "middle"}">${esc(o.marker.label)}</text>`;
  }
  return svg("rulers", W, H, o.aria, s, false);
}

// Horizontal stacked bars: one row per category, its parts end to end with a 2px gap, each part labelled with its value
// where the label fits inside, and the row's total after it. rows: [{label, parts: {key: v}, tip, lab}];
// keys: [{key, cls, ink}] (cls a category class; ink "light" on a dark fill).
export function hstack(rows, keys, o = {}) {
  const W = o.W ?? 640, lw = o.lw ?? (o.narrow ? 124 : 210), rh = o.rh ?? 36, bh = o.bh ?? 24;
  const m = { t: o.head ? 26 : 8, r: o.r ?? (o.narrow ? 44 : 56), b: o.unit ? 44 : 26, l: lw };
  const H = m.t + m.b + rows.length * rh;
  const tot = (r) => keys.reduce((a, k) => a + (r.parts[k.key] ?? 0), 0);
  const x = scaleLinear().domain([0, o.max ?? Math.max(1, ...rows.map(tot))]).nice(4).range([m.l, W - m.r]);
  const fm = o.fmt ?? ((v) => f(v, 0));
  let s = "";
  for (const t of x.ticks(o.narrow ? 3 : 4)) {
    s += `<line class="grid${t === 0 ? " zero" : ""}" x1="${r1(x(t))}" x2="${r1(x(t))}" y1="${m.t - 4}" y2="${H - m.b + 4}"/>`;
    s += `<text class="tick" x="${r1(x(t))}" y="${H - m.b + 18}" text-anchor="middle">${esc(fm(t))}</text>`;
  }
  if (o.head) s += `<text class="row-label strong" x="${lw - 8}" y="${m.t - 10}" text-anchor="end">${esc(o.head)}</text>`;
  if (o.unit) s += `<text class="axis-label" x="${W - m.r}" y="${H - 4}" text-anchor="end">${esc(o.unit)}</text>`;
  rows.forEach((r, i) => {
    const yy = m.t + i * rh + rh / 2;
    s += `<text class="row-label${r.strong ? " strong" : ""}" x="${lw - 8}" y="${r1(yy + 4)}" text-anchor="end">${esc(r.label)}</text>`;
    let a = 0;
    for (const k of keys) {
      const v = r.parts[k.key] ?? 0;
      if (!v) continue;
      const x0 = x(a) + (a ? 1 : 0), w = Math.max(0.8, x(a + v) - x0 - 1);
      s += `<rect class="cat ${k.cls}" x="${r1(x0)}" y="${r1(yy - bh / 2)}" width="${r1(w)}" height="${bh}" rx="2"/>`;
      const lab = fm(v);
      if (w > lab.length * 7.4 + 10) s += `<text class="cat-l ${k.ink ?? ""}" x="${r1(x0 + 6)}" y="${r1(yy + 4)}">${esc(lab)}</text>`;
      a += v;
    }
    s += `<text class="val" x="${r1(x(a) + 6)}" y="${r1(yy + 4)}">${esc(r.lab ?? fm(a))}</text>`;
    s += `<rect class="hit" x="0" y="${r1(m.t + i * rh)}" width="${W}" height="${rh}"${tipOf(r.tip)}/>`;
  });
  return svg("hstack", W, H, o.aria, s);
}

// A year-by-day strip calendar: one row per year, one column per day of the year, each day coloured by its class.
// cal: {years: [y], days: {"YYYY-MM-DD": v}}; o.cls(v) -> class or null (a gap). Runs of one class are one path, so the
// file stays small; hover reads a month at a time.
export function strip(cal, o = {}) {
  const W = o.W ?? 900, lw = o.narrow ? 34 : 44, rh = o.narrow ? 13 : 16, gap = 3;
  const m = { t: 18, r: 6, b: 8, l: lw };
  const H = m.t + m.b + cal.years.length * (rh + gap);
  const dw = (W - m.l - m.r) / 366;
  const MON3 = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"];
  const doy = (y, mo, d) => Math.round((Date.UTC(y, mo - 1, d) - Date.UTC(y, 0, 1)) / 86400000);
  let back = "", hits = "";
  for (let k = 0; k < 12; k++) {
    if (o.narrow && k % 3) continue;
    back += `<text class="tick" x="${r1(m.l + doy(2001, k + 1, 1) * dw)}" y="12">${MON3[k]}</text>`;
  }
  const paths = {};
  cal.years.forEach((y, i) => {
    const top = m.t + i * (rh + gap);
    back += `<text class="tick" x="${lw - 6}" y="${r1(top + rh / 2 + 4)}" text-anchor="end">${y}</text>`;
    back += `<rect class="strip-bg" x="${m.l}" y="${top}" width="${r1(W - m.l - m.r)}" height="${rh}"/>`;
    let run = null;
    const flush = () => {
      if (run && run.cls) (paths[run.cls] ??= []).push(`M${r1(m.l + run.a * dw)} ${top}h${r1((run.b - run.a + 1) * dw)}v${rh}h${r1(-(run.b - run.a + 1) * dw)}z`);
    };
    const n = (y % 4 === 0 && (y % 100 !== 0 || y % 400 === 0)) ? 366 : 365;
    for (let d = 0; d < n; d++) {
      const dt = new Date(Date.UTC(y, 0, 1) + d * 86400000).toISOString().slice(0, 10);
      const v = cal.days[dt];
      const c = v == null ? null : o.cls(v);
      if (run && run.cls === c && run.b === d - 1) run.b = d;
      else { flush(); run = { cls: c, a: d, b: d }; }
    }
    flush();
    for (let k = 0; k < 12; k++) {
      const a = doy(y, k + 1, 1), b = k < 11 ? doy(y, k + 2, 1) : n;
      const t = o.monthTip ? o.monthTip(y, k + 1) : "";
      if (t) hits += `<rect class="hit" x="${r1(m.l + a * dw)}" y="${top}" width="${r1((b - a) * dw)}" height="${rh}"${tipOf(t)}/>`;
    }
  });
  const body = Object.entries(paths).map(([c, ps]) => `<path class="day ${c}" d="${ps.join("")}"/>`).join("");
  return svg("strip", W, H, o.aria, back + body + hits);
}

// Before and after for each row: a dot for each, joined by a line, values written beside them. rows: [{label, a, b, tip}]
export function dumbbell(rows, o = {}) {
  const W = o.W ?? 640, lw = o.lw ?? (o.narrow ? 112 : 150), rh = o.narrow ? 30 : 30;
  const m = { t: 8, r: o.narrow ? 14 : 96, b: o.xlab ? 44 : 28, l: lw };
  const H = m.t + m.b + rows.length * rh;
  const x = scaleLinear().domain([0, o.x1 ?? Math.max(...rows.flatMap((r) => [r.a, r.b]))]).nice(5).range([m.l, W - m.r]);
  let s = "";
  for (const t of x.ticks(o.narrow ? 4 : 6)) {
    s += `<line class="grid${t === 0 ? " zero" : ""}" x1="${r1(x(t))}" x2="${r1(x(t))}" y1="${m.t}" y2="${H - m.b + 4}"/>`;
    s += `<text class="tick" x="${r1(x(t))}" y="${H - m.b + 18}" text-anchor="middle">${esc((o.xfmt ?? ((v) => f(v, 0)))(t))}</text>`;
  }
  rows.forEach((r, i) => {
    const yy = m.t + i * rh + rh / 2;
    s += `<text class="row-label" x="${lw - 8}" y="${r1(yy + 4)}" text-anchor="end">${esc(r.label)}</text>`;
    s += `<line class="joint" x1="${r1(x(r.a))}" x2="${r1(x(r.b))}" y1="${r1(yy)}" y2="${r1(yy)}"/>`;
    s += `<circle class="pt ${o.clsA ?? "k-2"}" cx="${r1(x(r.a))}" cy="${r1(yy)}" r="5"/>`;
    s += `<circle class="pt ${o.clsB ?? "k-1"}" cx="${r1(x(r.b))}" cy="${r1(yy)}" r="5"/>`;
    const right = Math.max(x(r.a), x(r.b));
    if (!o.narrow) s += `<text class="val" x="${r1(right + 9)}" y="${r1(yy + 4)}">${esc(r.lab ?? "")}</text>`;
    s += `<rect class="hit" x="0" y="${r1(yy - rh / 2)}" width="${W}" height="${rh}"${tipOf(r.tip)}/>`;
  });
  if (o.xlab) s += `<text class="axis-label" x="${W - m.r}" y="${H - 4}" text-anchor="end">${esc(o.xlab)}</text>`;
  return svg("dumbbell", W, H, o.aria, s);
}

// Estimates with their 95% intervals against reference lines (a ratio of 1 = no change). rows: [{label, v, lo, hi, cls, tip, lab}]
export function forest(rows, o = {}) {
  const W = o.W ?? 640, lw = o.narrow ? 0 : 230, rh = o.narrow ? 48 : 34;
  const m = { t: 26, r: o.narrow ? 14 : 70, b: 30, l: lw || 12 };
  const H = m.t + m.b + rows.length * rh;
  const all = rows.flatMap((r) => [r.v, r.lo, r.hi]).concat((o.refs ?? []).map((q) => q.v)).filter((v) => v != null);
  const x = scaleLinear().domain([Math.min(...all), Math.max(...all)]).nice(5).range([m.l, W - m.r]);
  let s = "";
  for (const t of x.ticks(o.narrow ? 4 : 6)) {
    s += `<line class="grid" x1="${r1(x(t))}" x2="${r1(x(t))}" y1="${m.t}" y2="${H - m.b + 4}"/>`;
    s += `<text class="tick" x="${r1(x(t))}" y="${H - 8}" text-anchor="middle">${esc((o.xfmt ?? ((v) => f(v, 2)))(t))}</text>`;
  }
  for (const q of o.refs ?? []) {
    s += `<line class="${q.cls ?? "refline"}" x1="${r1(x(q.v))}" x2="${r1(x(q.v))}" y1="${m.t - 6}" y2="${H - m.b}"/>`;
    s += `<text class="note" x="${r1(x(q.v))}" y="${m.t - 10}" text-anchor="${q.anchor ?? "middle"}">${esc(q.label)}</text>`;
  }
  rows.forEach((r, i) => {
    const top = m.t + i * rh, yy = top + (o.narrow ? 32 : rh / 2);
    if (o.narrow) s += `<text class="row-label" x="${m.l}" y="${top + 14}">${esc(r.label)}</text>`;
    else s += `<text class="row-label" x="${lw - 10}" y="${r1(yy + 4)}" text-anchor="end">${esc(r.label)}</text>`;
    if (r.lo != null && r.hi != null) s += `<line class="ci ${r.cls ?? "k-1"}" x1="${r1(x(r.lo))}" x2="${r1(x(r.hi))}" y1="${r1(yy)}" y2="${r1(yy)}"/>`;
    s += `<circle class="pt ${r.cls ?? "k-1"}" cx="${r1(x(r.v))}" cy="${r1(yy)}" r="5.5"/>`;
    if (!o.narrow && r.lab) s += `<text class="val" x="${r1(x(r.hi ?? r.v) + 9)}" y="${r1(yy + 4)}">${esc(r.lab)}</text>`;
    s += `<rect class="hit" x="0" y="${r1(top)}" width="${W}" height="${rh}"${tipOf(r.tip)}/>`;
  });
  return svg("forest", W, H, o.aria, s);
}

// Eight compass sectors as bars out from the centre, longer for a higher value. rows: [{s: "N".."NW", v, tip}]
export function rose(rows, o = {}) {
  const W = o.W ?? 360, H = W, c = W / 2, R = W / 2 - 34, r0 = 14;
  const max = o.max ?? Math.max(...rows.map((r) => r.v ?? 0));
  const ang = { N: 0, NE: 45, E: 90, SE: 135, S: 180, SW: 225, W: 270, NW: 315 };
  const rr = (v) => r0 + (R - r0) * (v / max);
  // the ring labels run along the gap between the two neighbouring directions with the shortest petals, over the petals
  const dirs = Object.keys(ang), val = (k) => rows.find((r) => r.s === k)?.v ?? 0;
  let gap = 202.5, low = Infinity;
  dirs.forEach((k, i) => { const m = Math.max(val(k), val(dirs[(i + 1) % dirs.length])); if (m < low) { low = m; gap = ang[k] + 22.5; } });
  const g = (gap * Math.PI) / 180, rings = o.rings ?? [max / 2, max];
  let s = "", labs = "";
  rings.forEach((t, i) => {
    s += `<circle class="ring" cx="${c}" cy="${c}" r="${r1(rr(t))}"/>`;
    const txt = (o.fmt ? o.fmt(t) : f(t, 0)) + (o.unit && i === rings.length - 1 ? ` ${o.unit}` : "");
    labs += `<text class="tick ring-l" x="${r1(c + rr(t) * Math.sin(g))}" y="${r1(c - rr(t) * Math.cos(g) + 4)}" text-anchor="middle">${esc(txt)}</text>`;
  });
  for (const r of rows) {
    if (r.v == null) continue;
    const a0 = ((ang[r.s] - 19) * Math.PI) / 180, a1 = ((ang[r.s] + 19) * Math.PI) / 180, e = rr(r.v);
    const P = (a, d) => `${r1(c + d * Math.sin(a))} ${r1(c - d * Math.cos(a))}`;
    s += `<path class="bar ${r.cls ?? "k-1"}" d="M${P(a0, r0)}L${P(a0, e)}A${r1(e)} ${r1(e)} 0 0 1 ${P(a1, e)}L${P(a1, r0)}A${r0} ${r0} 0 0 0 ${P(a0, r0)}Z"${tipOf(r.tip)}/>`;
  }
  s += labs;
  for (const [k, a] of Object.entries(ang)) {
    const rad = (a * Math.PI) / 180;
    s += `<text class="row-label strong" x="${r1(c + (R + 18) * Math.sin(rad))}" y="${r1(c - (R + 18) * Math.cos(rad) + 4)}" text-anchor="middle">${k}</text>`;
  }
  return svg("rose", W, H, o.aria, s);
}

// ── charts added for the forest page ─────────────────────────────────────────────────────────────────────────────

// Year-to-year steps of two records side by side (L-2): for each step an arrow up or down for each record, and a mark
// where the two moved the same way. rows: [{label, a, b, same, tip}] with a and b the signed changes; o.names: [a, b].
export function steps(rows, o = {}) {
  const W = o.W ?? 640, lw = o.narrow ? 70 : 128, colw = (W - lw - 8) / rows.length;
  const rh = 34, m = { t: 20, b: 26 };
  const H = m.t + m.b + rh * 2 + 18;
  const arrow = (cx, cy, up, cls) => {
    const h = 11, w = 7;
    return up ? `<path class="arw ${cls}" d="M${r1(cx)} ${r1(cy - h)}L${r1(cx + w)} ${r1(cy + h * 0.6)}L${r1(cx - w)} ${r1(cy + h * 0.6)}Z"/>`
      : `<path class="arw ${cls}" d="M${r1(cx)} ${r1(cy + h)}L${r1(cx + w)} ${r1(cy - h * 0.6)}L${r1(cx - w)} ${r1(cy - h * 0.6)}Z"/>`;
  };
  let s = "";
  (o.names ?? ["", ""]).forEach((n, k) => {
    s += `<text class="row-label" x="${lw - 8}" y="${r1(m.t + rh * k + rh / 2 + 4)}" text-anchor="end">${esc(n)}</text>`;
  });
  rows.forEach((r, i) => {
    const cx = lw + colw * i + colw / 2;
    s += `<rect class="stepcol${r.same ? " same" : ""}" x="${r1(lw + colw * i + 2)}" y="${m.t - 6}" width="${r1(colw - 4)}" height="${r1(rh * 2 + 8)}" rx="4"/>`;
    s += arrow(cx, m.t + rh / 2, r.a > 0, r.a > 0 ? "up" : "down");
    s += arrow(cx, m.t + rh + rh / 2, r.b > 0, r.b > 0 ? "up" : "down");
    // on a phone the columns are too narrow for the words, so a sign says it: = moved the same way, ≠ apart
    s += `<text class="note${r.same ? " strong" : ""}" x="${r1(cx)}" y="${r1(m.t + rh * 2 + 16)}" text-anchor="middle">${o.narrow ? (r.same ? "=" : "≠") : r.same ? "same" : "apart"}</text>`;
    s += `<text class="tick" x="${r1(cx)}" y="${H - 6}" text-anchor="middle">${esc(r.label)}</text>`;
    s += `<rect class="hit" x="${r1(lw + colw * i)}" y="${m.t - 6}" width="${r1(colw)}" height="${r1(rh * 2 + 30)}"${tipOf(r.tip)}/>`;
  });
  return svg("steps", W, H, o.aria, s);
}
