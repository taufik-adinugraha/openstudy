// Charts for the night-lights page, drawn at build time as plain SVG strings (after the energy case's lib/charts.js).
//
// Every value comes from the records the pipeline wrote; nothing here computes a result. Colours come from tokens
// through classes (styles/case.css): amber for light seen from space, a cool blue for people where no light is seen,
// a neutral tone for context. Each chart is an <svg role="img"> with an aria-label and one hover/keyboard target per
// mark carrying `data-tip` (lib/tip.js). Text sizes keep every label at 11 px or more at the width it is shown.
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

// Horizontal bars from a zero line, the value written at each bar's tip. Rows marked `emph` carry the series colour
// and the rest are drawn as context in a muted tone. rows: [{label, v, emph, cls, lab, tip}]
export function hbars(rows, o = {}) {
  const W = o.W ?? 640, lw = o.lw ?? 170, rh = o.rh ?? 28, bh = o.bh ?? 15;
  const m = { t: 10, r: o.r ?? 76, b: o.axis ? 44 : 28, l: lw };
  const H = m.t + m.b + rows.length * rh;
  const vals = rows.map((r) => r.v).filter((v) => v != null && isFinite(v));
  const x = scaleLinear().domain([Math.min(0, ...vals), o.max ?? Math.max(0, ...vals)]).nice(4).range([m.l, W - m.r]);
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
    const cls = r.cls ?? (r.emph === false ? `${o.cls} dim` : o.cls);
    s += hbar(x(0), yy, x(r.v) - x(0), bh, cls);
    const tx = r.v >= 0 ? x(r.v) + 6 : x(r.v) - 6;
    s += `<text class="val" x="${r1(tx)}" y="${r1(yy + 4)}" text-anchor="${r.v >= 0 ? "start" : "end"}">${esc(r.lab ?? fm(r.v))}</text>`;
    s += `<rect class="hit" x="0" y="${r1(m.t + i * rh)}" width="${W}" height="${rh}"${tipOf(r.tip ?? `${r.label}\n${fm(r.v)}`)}/>`;
  });
  if (o.ref != null) {
    s += `<line class="refline" x1="${r1(x(o.ref))}" x2="${r1(x(o.ref))}" y1="${m.t - 6}" y2="${H - m.b + 4}"/>`;
    if (o.refLabel) s += `<text class="note" x="${r1(x(o.ref) + 5)}" y="${m.t + 2}">${esc(o.refLabel)}</text>`;
  }
  if (o.axis) s += `<text class="axis-label" x="${W - m.r}" y="${H - 6}" text-anchor="end">${esc(o.axis)}</text>`;
  return svg("hbars", W, H, o.aria, s);
}

// Two shares on one 0-100% scale, each a full-width track with its bar: "share of the light" against "share of the
// land". rows: [{label, v (0-1), cls, tip}]
export function shares(rows, o = {}) {
  const W = o.W ?? 640, lw = o.lw ?? 150, rh = o.rh ?? 40, bh = o.bh ?? 18;
  const m = { t: 6, r: 64, b: 24, l: lw };
  const H = m.t + m.b + rows.length * rh;
  const x = scaleLinear().domain([0, 1]).range([m.l, W - m.r]);
  let s = "";
  for (const t of [0, 0.25, 0.5, 0.75, 1]) {
    s += `<line class="grid${t === 0 ? " zero" : ""}" x1="${r1(x(t))}" x2="${r1(x(t))}" y1="${m.t}" y2="${H - m.b + 4}"/>`;
    s += `<text class="tick" x="${r1(x(t))}" y="${H - 6}" text-anchor="middle">${t * 100}%</text>`;
  }
  rows.forEach((r, i) => {
    const yy = m.t + i * rh + rh / 2;
    s += `<text class="row-label${o.small ? " sm" : ""}" x="${lw - 10}" y="${r1(yy + 4)}" text-anchor="end">${esc(r.label)}</text>`;
    s += `<rect class="trackbar" x="${m.l}" y="${r1(yy - bh / 2)}" width="${r1(x(1) - m.l)}" height="${bh}" rx="3"/>`;
    s += hbar(x(0), yy, x(r.v) - x(0), bh, r.cls);
    s += `<text class="val big" x="${r1(x(r.v) + 7)}" y="${r1(yy + 5)}">${esc(r.lab ?? `${f(r.v * 100, 0)}%`)}</text>`;
    s += `<rect class="hit" x="0" y="${r1(m.t + i * rh)}" width="${W}" height="${rh}"${tipOf(r.tip)}/>`;
  });
  return svg("shares", W, H, o.aria, s);
}

// A monthly series as a line, with a dot per month: filled where the satellite saw at least half of what it sees in a
// clear month, hollow where cloud hid most of the country. pts: [{m: "2018-01", v, ok, tip}]
// With o.cov, a strip of bars under the axis shows each month's coverage (0-1): how much of the country the satellite saw.
export function monthly(pts, o = {}) {
  const W = o.W ?? 640, CB = o.cov ? 46 : 0, H = (o.H ?? 260) + CB;
  const m = { t: 16, r: 18, b: 30 + CB, l: o.l ?? 58 };
  const x = scaleLinear().domain([0, pts.length - 1]).range([m.l, W - m.r]);
  const vals = pts.map((p) => p.v).filter((v) => v != null && isFinite(v));
  const y = scaleLinear().domain([0, Math.max(...vals) * 1.08]).nice(4).range([H - m.b, m.t]);
  const fy = o.yfmt ?? ((v) => f(v, 0));
  let s = "";
  for (const t of y.ticks(4)) {
    s += `<line class="grid${t === 0 ? " zero" : ""}" x1="${m.l}" x2="${W - m.r}" y1="${r1(y(t))}" y2="${r1(y(t))}"/>`;
    s += `<text class="tick" x="${m.l - 6}" y="${r1(y(t)) + 4}" text-anchor="end">${esc(fy(t))}</text>`;
  }
  pts.forEach((p, i) => {
    if (p.m.endsWith("-01")) s += `<text class="tick" x="${r1(x(i))}" y="${H - CB - 8}" text-anchor="middle">${p.m.slice(0, 4)}</text>`;
  });
  if (o.cov) {
    const top = H - CB + 8, ch = CB - 22, bw = Math.max(1.5, (W - m.l - m.r) / pts.length - 1.2);
    pts.forEach((p, i) => { const h = Math.max(1, p.cov * ch); s += `<rect class="covbar" x="${r1(x(i) - bw / 2)}" y="${r1(top + ch - h)}" width="${r1(bw)}" height="${r1(h)}"/>`; });
    s += `<line class="grid" x1="${m.l}" x2="${W - m.r}" y1="${r1(top + ch)}" y2="${r1(top + ch)}"/>`;
    s += `<text class="axis-label" x="${m.l}" y="${r1(top + ch + 13)}">${esc(o.cov)}</text>`;
  }
  let d = "";
  pts.forEach((p, i) => { if (p.v != null) d += `${d ? "L" : "M"}${r1(x(i))} ${r1(y(p.v))}`; });
  s += `<path class="ln ${o.cls}" d="${d}"/>`;
  const end = pts[pts.length - 1];
  if (end?.v != null) {
    s += `<circle class="pt ${o.cls}" cx="${r1(x(pts.length - 1))}" cy="${r1(y(end.v))}" r="3.6"/>`;
    s += `<text class="val" x="${r1(x(pts.length - 1) - 6)}" y="${r1(y(end.v) - 9)}" text-anchor="end">${esc(o.endLabel ?? fy(end.v))}</text>`;
  }
  const step = (W - m.l - m.r) / Math.max(1, pts.length - 1);
  pts.forEach((p, i) => { s += `<rect class="hit" x="${r1(x(i) - step / 2)}" y="${m.t}" width="${r1(step)}" height="${H - m.t - 30}"${tipOf(p.tip)}/>`; });
  if (o.ylab) s += `<text class="axis-label" x="${m.l}" y="${m.t - 4}">${esc(o.ylab)}</text>`;
  return svg("monthly", W, H, o.aria, s);
}

// Points on two linear axes, with the fitted line and its R² written on the chart when given. Each point has a round
// hit area much larger than the mark. pts: [{x, y, tip, emph}]
export function scatter(pts, o = {}) {
  const W = o.W ?? 340, H = o.H ?? 300;
  const m = { t: 30, r: 14, b: 44, l: 46 };
  const x = scaleLinear().domain([o.xmin, o.xmax]).range([m.l, W - m.r]).clamp(true);
  const y = scaleLinear().domain([o.ymin, o.ymax]).range([H - m.b, m.t]).clamp(true);
  const fx = o.xfmt ?? ((v) => f(v, 0)), fy = o.yfmt ?? ((v) => f(v, 0));
  let s = "";
  for (const t of o.xt ?? x.ticks(4)) {
    s += `<line class="grid${t === 0 ? " zero" : ""}" x1="${r1(x(t))}" x2="${r1(x(t))}" y1="${m.t}" y2="${H - m.b}"/>`;
    s += `<text class="tick" x="${r1(x(t))}" y="${H - m.b + 16}" text-anchor="middle">${esc(fx(t))}</text>`;
  }
  for (const t of o.yt ?? y.ticks(4)) {
    s += `<line class="grid${t === 0 ? " zero" : ""}" x1="${m.l}" x2="${W - m.r}" y1="${r1(y(t))}" y2="${r1(y(t))}"/>`;
    s += `<text class="tick" x="${m.l - 6}" y="${r1(y(t)) + 4}" text-anchor="end">${esc(fy(t))}</text>`;
  }
  if (o.xlab) s += `<text class="axis-label" x="${W - m.r}" y="${H - 8}" text-anchor="end">${esc(o.xlab)}</text>`;
  if (o.ylab) s += `<text class="axis-label" x="${m.l - 6}" y="${m.t - 14}">${esc(o.ylab)}</text>`;
  // a point beyond an edge is drawn on the edge as a small arrow pointing out, so it is still there to hover
  const inside = (p) => p.x >= o.xmin && p.x <= o.xmax && p.y >= o.ymin && p.y <= o.ymax;
  const arrow = (p) => {
    const cx = x(p.x), cy = y(p.y), s3 = p.emph ? 6 : 4.5;
    if (p.x > o.xmax) return `M${r1(cx + s3)} ${r1(cy)}L${r1(cx - s3)} ${r1(cy - s3)}L${r1(cx - s3)} ${r1(cy + s3)}Z`;
    if (p.x < o.xmin) return `M${r1(cx - s3)} ${r1(cy)}L${r1(cx + s3)} ${r1(cy - s3)}L${r1(cx + s3)} ${r1(cy + s3)}Z`;
    if (p.y > o.ymax) return `M${r1(cx)} ${r1(cy - s3)}L${r1(cx - s3)} ${r1(cy + s3)}L${r1(cx + s3)} ${r1(cy + s3)}Z`;
    return `M${r1(cx)} ${r1(cy + s3)}L${r1(cx - s3)} ${r1(cy - s3)}L${r1(cx + s3)} ${r1(cy - s3)}Z`;
  };
  for (const p of pts) {
    if (inside(p)) s += `<circle class="dot ${p.emph ? "emph " : ""}${o.cls}" cx="${r1(x(p.x))}" cy="${r1(y(p.y))}" r="${p.emph ? 4.2 : 3}"/>`;
    else s += `<path class="dot off ${p.emph ? "emph " : ""}${o.cls}" d="${arrow(p)}"/>`;
  }
  if (o.fit) {
    const { a, b } = o.fit;                           // y = a + b·x over the plotted range
    s += `<line class="fit" x1="${r1(x(o.xmin))}" y1="${r1(y(a + b * o.xmin))}" x2="${r1(x(o.xmax))}" y2="${r1(y(a + b * o.xmax))}"/>`;
  }
  if (o.note) s += `<text class="note strong" x="${m.l + 6}" y="${m.t + 12}">${esc(o.note)}</text>`;
  for (const p of pts) s += `<circle class="hit" cx="${r1(x(p.x))}" cy="${r1(y(p.y))}" r="7"${tipOf(p.tip)}/>`;
  return svg("scatter", W, H, o.aria, s);
}

// A result against its pass mark, on one line: the zone that passes shaded, the mark, and the result as a dot coloured
// by the outcome. rows: [{title, v, ref, dir: ">=" | "<=", status, lab}]
export function bullet(rows, o = {}) {
  const W = o.W ?? 300, rh = 50, top = 6;
  const m = { l: 6, r: 10 };
  const x = scaleLinear().domain([o.min ?? 0, o.max ?? 1]).range([m.l, W - m.r]).clamp(true);
  const fm = o.fmt ?? ((v) => f(v, 2));
  let s = "";
  rows.forEach((r, i) => {
    const y0 = top + i * rh, yt = y0 + 27;
    const pz = r.dir === "<=" ? [x(o.min ?? 0), x(r.ref)] : [x(r.ref), x(o.max ?? 1)];
    s += `<rect class="passzone" x="${r1(pz[0])}" y="${r1(yt - 6)}" width="${r1(Math.max(0, pz[1] - pz[0]))}" height="12" rx="2"/>`;
    s += `<line class="track" x1="${m.l}" x2="${W - m.r}" y1="${r1(yt)}" y2="${r1(yt)}"/>`;
    s += `<line class="passmark" x1="${r1(x(r.ref))}" x2="${r1(x(r.ref))}" y1="${r1(yt - 7)}" y2="${r1(yt + 7)}"/>`;
    s += `<circle class="pt res-${r.status}" cx="${r1(x(r.v))}" cy="${r1(yt)}" r="5.5"/>`;
    const lab = r.lab ?? fm(r.v), lw = [...lab].length * 7.2;
    const lx = Math.min(Math.max(x(r.v), m.l + lw / 2), W - m.r - lw / 2 + 8);
    s += `<text class="val" x="${r1(lx)}" y="${r1(yt - 11)}" text-anchor="middle">${esc(lab)}</text>`;
    const pl = `pass ${r.dir === "<=" ? "≤" : "≥"} ${fm(r.ref)}`, pw = [...pl].length * 6.6;
    const pmx = Math.min(Math.max(x(r.ref), m.l + pw / 2), W - m.r - pw / 2);
    const lo = fm(o.min ?? 0), hi = fm(o.max ?? 1);
    if (m.l + [...lo].length * 6.6 + 6 < pmx - pw / 2) s += `<text class="tick" x="${m.l}" y="${r1(yt + 21)}">${esc(lo)}</text>`;
    if (W - m.r - [...hi].length * 6.6 - 6 > pmx + pw / 2) s += `<text class="tick" x="${r1(W - m.r)}" y="${r1(yt + 21)}" text-anchor="end">${esc(hi)}</text>`;
    s += `<text class="tick" x="${r1(pmx)}" y="${r1(yt + 21)}" text-anchor="middle">${esc(pl)}</text>`;
    const tip = [r.title ?? "", `found: ${lab}`, `pass mark: ${r.dir === "<=" ? "at most" : "at least"} ${fm(r.ref)}`].filter(Boolean).join("\n");
    s += `<rect class="hit" x="0" y="${r1(y0)}" width="${W}" height="${rh}"${tipOf(tip)}/>`;
  });
  return svg("bullet", W, top + rows.length * rh + 2, o.aria, s);
}
