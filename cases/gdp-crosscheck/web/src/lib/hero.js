// The opening map: Indonesia's ports, seen through ship tracking (IMF PortWatch), week by week, with
// a slim timeline of national calls and cargo (index) beside BPS's official quarterly growth.
//
// Everything drawn comes from web/public/data/hero/frames.json, which
// pipeline/presentation/hero.py writes; this file decodes that record, projects it and draws. It
// computes no figure of its own beyond interpolating between two recorded weeks while the map
// plays. Colours are read from tokens.css through getComputedStyle, never written here, and are
// re-read when the theme changes. Dot AREA carries cargo; the colour is one neutral data colour
// (--tested), so nothing rests on colour. Chart text is drawn at 11-12 CSS px at every width.

const MON = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"];
const MINUS = "−";
const DAY = 86400000;
const STEP_MS = 150;                     // one week per 150 ms while playing
const int = (n) => Math.round(n).toLocaleString("en-US");
const mt = (t) => (t / 1e6).toFixed(1);
const sg = (v, d = 2) => (v < 0 ? MINUS : v > 0 ? "+" : "") + Math.abs(v).toFixed(d);

function utc(s) { const [y, m, d] = s.split("-").map(Number); return Date.UTC(y, m - 1, d); }
function weekLabel(t0) {
  const a = new Date(t0), b = new Date(t0 + 6 * DAY);
  const A = (x) => `${x.getUTCDate()} ${MON[x.getUTCMonth()]}`;
  if (a.getUTCFullYear() !== b.getUTCFullYear()) return `${A(a)} ${a.getUTCFullYear()} – ${A(b)} ${b.getUTCFullYear()}`;
  if (a.getUTCMonth() !== b.getUTCMonth()) return `${A(a)} – ${A(b)} ${b.getUTCFullYear()}`;
  return `${a.getUTCDate()}–${b.getUTCDate()} ${MON[b.getUTCMonth()]} ${b.getUTCFullYear()}`;
}

function decodeU16(b64, n) {
  const bin = atob(b64);
  const out = new Uint16Array(n);
  for (let i = 0; i < n; i++) out[i] = bin.charCodeAt(2 * i) | (bin.charCodeAt(2 * i + 1) << 8);
  return out;
}
function decodeRings(list, q) {
  return list.map((r) => {
    const pts = [];
    let x = 0, y = 0;
    for (let i = 0; i < r.length; i += 2) { x += r[i]; y += r[i + 1]; pts.push([x / q, y / q]); }
    return pts;
  });
}

// A token's colour as [r, g, b]: a fresh 2D context normalises whatever CSS colour syntax the token uses.
function rgb(c) {
  const probe = document.createElement("canvas").getContext("2d");
  if (c) probe.fillStyle = c;
  const s = probe.fillStyle;
  if (s[0] === "#") return [1, 3, 5].map((i) => parseInt(s.slice(i, i + 2), 16));
  const m = s.match(/[\d.]+/g);
  return m ? m.slice(0, 3).map(Number) : [0, 0, 0];
}
const rgba = (c, a) => `rgba(${c[0]},${c[1]},${c[2]},${a})`;
function lum([r, g, b]) {
  const f = (v) => { v /= 255; return v <= 0.03928 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4; };
  return 0.2126 * f(r) + 0.7152 * f(g) + 0.0722 * f(b);
}
function readTokens(el) {
  const cs = getComputedStyle(el);
  const v = (n) => cs.getPropertyValue(`--${n}`).trim();
  const T = {};
  for (const k of ["ground", "surface", "surface-raised", "ink", "ink-muted", "hairline", "tested", "fitted", "official"])
    T[k] = rgb(v(k));
  T.fontData = v("font-data") || "monospace";
  T.dark = lum(T.ground) < 0.3;
  return T;
}

function sizeCanvas(cv, w, h) {
  const dpr = Math.min(window.devicePixelRatio || 1, 2);
  cv.width = Math.round(w * dpr);
  cv.height = Math.round(h * dpr);
  cv.style.width = `${w}px`;
  cv.style.height = `${h}px`;
  const ctx = cv.getContext("2d");
  ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
  return ctx;
}

function niceStep(span, target) {
  const raw = span / target, p = 10 ** Math.floor(Math.log10(raw)), m = raw / p;
  return (m < 1.5 ? 1 : m < 3.5 ? 2 : m < 7.5 ? 5 : 10) * p;
}

// ------------------------------------------------------------------ one figure
async function mount(root) {
  const mode = root.dataset.mode || "full";
  const still = mode === "still";
  let D;
  try {
    const r = await fetch(root.dataset.src);
    if (!r.ok) throw new Error(String(r.status));
    D = await r.json();
  } catch {
    root.setAttribute("data-failed", "");
    return;
  }
  root.setAttribute("data-ready", "");

  const nW = D.weeks.n, nP = D.ports.id.length;
  const t0 = utc(D.weeks.first);
  const weekT = (i) => t0 + 7 * DAY * i;
  const M = decodeU16(D.cargo.b64, nW * nP);
  const S = D.cargo.scale_t;
  const val = (w, p) => M[w * nP + p] * S;
  const vmax = D.vmax_t;
  const nat = D.national;
  const land = { idn: decodeRings(D.land.idn, D.land.q), near: decodeRings(D.land.near, D.land.q) };
  const [bx0, by0, bx1, by1] = D.land.bbox;
  const kx = Math.cos(((by0 + by1) / 2) * Math.PI / 180);
  const gdp = D.gdp.map((g) => ({ ...g, a: (Date.UTC(g.year, (g.q - 1) * 3, 1) - t0) / (7 * DAY),
                                   b: (Date.UTC(g.year, g.q * 3, 1) - t0) / (7 * DAY) }));
  const topSet = new Set(D.top);

  const mapBox = root.querySelector(".ph-map");
  const mapCv = mapBox.querySelector("canvas");
  const timeBox = root.querySelector(".ph-time");
  const timeCv = timeBox ? timeBox.querySelector("canvas") : null;
  const btn = root.querySelector(".ph-play");
  const scrub = root.querySelector(".ph-scrub");
  const scrubWrap = root.querySelector(".ph-scrubwrap");
  const out = {
    date: root.querySelector("[data-o=date]"), cargo: root.querySelector("[data-o=cargo]"),
    calls: root.querySelector("[data-o=calls]"), idx: root.querySelector("[data-o=idx]"),
    gdp: root.querySelector("[data-o=gdp]"), live: root.querySelector(".ph-readout"),
  };
  const legendDots = [...root.querySelectorAll("[data-legend-t]")];
  const tip = document.getElementById("tip");
  const reduce = matchMedia("(prefers-reduced-motion: reduce)");

  let T = readTokens(root);
  let W = 0, H = 0, s = 1, rmax = 10, base = null, labels = [];
  let TW = 0, TH = 0, tStatic = null, tm = null, tctx = null, mctx = null;
  let pos = nW - 1, playing = false, last = 0, shownWeek = -1;

  const proj = (lon, lat) => [(lon - bx0) * kx * s, (by1 - lat) * s];
  const radius = (v) => (v > 0 ? rmax * Math.sqrt(v / vmax) : 0);
  const at = (p) => {                      // interpolated cargo per port at a fractional week
    const a = Math.floor(p), b = Math.min(nW - 1, a + 1), f = p - a;
    const o = new Float64Array(nP);
    for (let j = 0; j < nP; j++) o[j] = val(a, j) * (1 - f) + val(b, j) * f;
    return o;
  };

  // ---------------------------------------------------------------- map
  function layoutMap() {
    W = Math.max(280, Math.floor(mapBox.clientWidth));
    s = W / ((bx1 - bx0) * kx);
    H = Math.round((by1 - by0) * s);
    rmax = Math.max(9, Math.min(34, W * (still ? 0.03 : 0.028)));
    mctx = sizeCanvas(mapCv, W, H);
    // coastlines, drawn once per size and theme
    base = document.createElement("canvas");
    const b = sizeCanvas(base, W, H);
    const ring = (ctx, rs) => {
      ctx.beginPath();
      for (const r of rs) {
        r.forEach(([lon, lat], i) => { const [x, y] = proj(lon, lat); i ? ctx.lineTo(x, y) : ctx.moveTo(x, y); });
        ctx.closePath();
      }
    };
    ring(b, land.near);
    b.fillStyle = rgba(T.surface, 1);
    b.fill("evenodd");
    ring(b, land.idn);
    b.fillStyle = rgba(T.hairline, 1);
    b.fill("evenodd");
    b.strokeStyle = rgba(T.fitted, T.dark ? 0.45 : 0.5);
    b.lineWidth = 0.6;
    b.stroke();
    // every port's position, so a port with no cargo that week is still on the map
    b.fillStyle = rgba(T["ink-muted"], 0.75);
    for (let j = 0; j < nP; j++) {
      const [x, y] = proj(D.ports.lon[j], D.ports.lat[j]);
      b.beginPath(); b.arc(x, y, 1.1, 0, 2 * Math.PI); b.fill();
    }
    placeLabels();
    for (const el of legendDots) {
      const r = radius(Number(el.dataset.legendT));
      el.setAttribute("width", String(Math.ceil(2 * r + 2)));
      el.setAttribute("height", String(Math.ceil(2 * r + 2)));
      const c = el.querySelector("circle");
      c.setAttribute("cx", String(r + 1)); c.setAttribute("cy", String(r + 1)); c.setAttribute("r", String(r));
    }
  }

  // The five largest ports keep one label each, placed once per size: the first position around
  // the dot that overlaps no other label and stays inside the frame. Sized for the port's largest
  // week, so a label never sits under its own dot.
  function placeLabels() {
    const font = W < 520 ? 11 : 12;
    mctx.font = `600 ${font}px ${T.fontData}`;
    const placed = [];
    labels = [];
    const hit = (a, b) => a.x < b.x + b.w && b.x < a.x + a.w && a.y < b.y + b.h && b.y < a.y + a.h;
    const circ = D.top.map((j) => {
      let peak = 0;
      for (let w = 0; w < nW; w++) peak = Math.max(peak, val(w, j));
      const [x, y] = proj(D.ports.lon[j], D.ports.lat[j]);
      return { j, x, y, r: radius(peak) * 0.8 + 3 };
    });
    // a label may not cover another labelled port's dot, so each name sits nearest its own port
    const onDot = (box, self) => circ.some((c) => c.j !== self && Math.max(box.x - c.x, 0, c.x - box.x - box.w) ** 2
      + Math.max(box.y - c.y, 0, c.y - box.y - box.h) ** 2 < (c.r * 0.9) ** 2);
    for (const { j, x, y, r } of circ) {
      const text = D.ports.name[j];
      const tw = mctx.measureText(text).width, th = font;
      const cands = [];
      for (const k of [1, 1.8, 2.6]) {
        const d = r * k;
        cands.push([x + d, y - th / 2, "left"], [x - d - tw, y - th / 2, "left"], [x - tw / 2, y + d, "left"],
                   [x - tw / 2, y - d - th, "left"], [x + d * 0.7, y + d * 0.7, "left"], [x - d * 0.7 - tw, y + d * 0.7, "left"],
                   [x + d * 0.7, y - d * 0.7 - th, "left"], [x - d * 0.7 - tw, y - d * 0.7 - th, "left"]);
      }
      let best = null;
      for (const [lx, ly] of cands) {
        const box = { x: lx - 2, y: ly - 1, w: tw + 4, h: th + 2 };
        if (box.x < 2 || box.y < 2 || box.x + box.w > W - 2 || box.y + box.h > H - 2) continue;
        if (placed.some((p) => hit(p, box)) || onDot(box, j)) continue;
        best = { lx, ly, box };
        break;
      }
      if (!best) continue;
      placed.push(best.box);
      const far = Math.hypot(best.lx + tw / 2 - x, best.ly + th / 2 - y) > r * 1.6 + tw / 2;
      labels.push({ j, text, x, y, lx: best.lx, ly: best.ly, tw, th, font, far });
    }
  }

  function drawMap(p) {
    const ctx = mctx;
    ctx.clearRect(0, 0, W, H);
    ctx.drawImage(base, 0, 0, W, H);
    const v = at(p);
    const idx = [...v.keys()].filter((j) => v[j] > 0).sort((a, b) => v[b] - v[a]);
    // glow first, all ports, so the cores sit cleanly on top
    ctx.save();
    ctx.globalCompositeOperation = T.dark ? "lighter" : "source-over";
    for (const j of idx) {
      const r = radius(v[j]);
      if (r < 1.2) continue;
      const [x, y] = proj(D.ports.lon[j], D.ports.lat[j]);
      const g = ctx.createRadialGradient(x, y, r * 0.4, x, y, r * 2.4);
      g.addColorStop(0, rgba(T.tested, T.dark ? 0.26 : 0.1));
      g.addColorStop(1, rgba(T.tested, 0));
      ctx.fillStyle = g;
      ctx.beginPath(); ctx.arc(x, y, r * 2.4, 0, 2 * Math.PI); ctx.fill();
    }
    ctx.restore();
    for (const j of idx) {
      const r = radius(v[j]);
      if (r < 0.6) continue;
      const [x, y] = proj(D.ports.lon[j], D.ports.lat[j]);
      ctx.beginPath(); ctx.arc(x, y, r, 0, 2 * Math.PI);
      ctx.fillStyle = rgba(T.tested, T.dark ? 0.5 : 0.28);
      ctx.fill();
      ctx.lineWidth = r > 3 ? 1 : 0.6;
      ctx.strokeStyle = rgba(T.tested, 0.95);
      ctx.stroke();
    }
    // labels, with a halo in the ground colour so they read over dots and land
    for (const L of labels) {
      ctx.font = `600 ${L.font}px ${T.fontData}`;
      ctx.textBaseline = "top";
      if (L.far) {
        ctx.strokeStyle = rgba(T["ink-muted"], 0.8); ctx.lineWidth = 1;
        const cx = Math.max(L.lx, Math.min(L.x, L.lx + L.tw)), cy = L.ly + L.th / 2;
        ctx.beginPath(); ctx.moveTo(L.x, L.y); ctx.lineTo(cx, cy); ctx.stroke();
      }
      ctx.lineJoin = "round"; ctx.lineWidth = 3.2; ctx.strokeStyle = rgba(T.ground, 0.9);
      ctx.strokeText(L.text, L.lx, L.ly);
      ctx.fillStyle = rgba(T.ink, 1);
      ctx.fillText(L.text, L.lx, L.ly);
    }
  }

  // ---------------------------------------------------------------- timeline
  function layoutTime() {
    if (!timeCv) return;
    TW = Math.max(280, Math.floor(timeBox.clientWidth));
    const narrow = TW < 560;
    TH = narrow ? 200 : 214;
    const m = { l: narrow ? 34 : 40, r: narrow ? 8 : 92, t: 18, b: 22 };
    const pw = TW - m.l - m.r;
    const gap = 26;
    const hTop = Math.round((TH - m.t - m.b - gap) * 0.64);
    const top = { y0: m.t, y1: m.t + hTop };
    const bot = { y0: top.y1 + gap, y1: TH - m.b };
    const x = (i) => m.l + ((i + 0.5) / nW) * pw;
    // domains padded a little around the data; ticks only at round values inside them
    const all = nat.idx_cargo.concat(nat.idx_calls).filter((v) => v != null);
    const amin = Math.min(...all), amax = Math.max(...all), apad = (amax - amin) * 0.06;
    const lo = amin - apad, hi = amax + apad, st = niceStep(hi - lo, 2.5);
    const yT = (v) => top.y1 - ((v - lo) / (hi - lo)) * (top.y1 - top.y0);
    const gv = gdp.map((g) => g.yoy);
    const gmin = Math.min(0, ...gv), gmax = Math.max(0, ...gv), gpad = (gmax - gmin) * 0.06;
    const glo = gmin - gpad, ghi = gmax + gpad, gst = niceStep(ghi - glo, 2.5);
    const yB = (v) => bot.y1 - ((v - glo) / (ghi - glo)) * (bot.y1 - bot.y0);
    const ticks = (a, b, k) => { const o = []; for (let v = Math.ceil(a / k) * k; v <= b + 1e-9; v += k) o.push(Math.round(v * 1e6) / 1e6); return o; };
    tm = { m, pw, x, yT, yB, top, bot, narrow };
    // the scrubber spans the plot area, so its thumb (16 px) sits under the playhead
    if (scrubWrap) { scrubWrap.style.paddingLeft = `${Math.max(0, m.l - 8)}px`; scrubWrap.style.paddingRight = `${Math.max(0, m.r - 8)}px`; }
    tctx = sizeCanvas(timeCv, TW, TH);
    tStatic = document.createElement("canvas");
    const c = sizeCanvas(tStatic, TW, TH);
    const font = narrow ? 11 : 12;
    c.font = `${font}px ${T.fontData}`;
    c.textBaseline = "alphabetic";
    // year ticks, the same axis for both strips
    const y0 = new Date(t0).getUTCFullYear(), y1 = new Date(weekT(nW - 1)).getUTCFullYear();
    for (let y = y0; y <= y1 + 1; y++) {
      const wi = (Date.UTC(y, 0, 1) - t0) / (7 * DAY);
      const xp = m.l + (wi / nW) * pw;
      if (xp >= m.l && xp <= m.l + pw) {
        c.strokeStyle = rgba(T.hairline, 1); c.lineWidth = 1;
        c.beginPath(); c.moveTo(xp, top.y0); c.lineTo(xp, bot.y1 + 4); c.stroke();
      }
      const xa = Math.max(m.l, xp), xb = Math.min(m.l + pw, m.l + ((Date.UTC(y + 1, 0, 1) - t0) / (7 * DAY) / nW) * pw);
      const label = narrow && y % 2 ? "" : String(y);    // narrow: even years, so 2020 keeps its label
      if (label && xb - xa > c.measureText(label).width + 4) {
        c.fillStyle = rgba(T["ink-muted"], 1); c.textAlign = "center";
        c.fillText(label, (xa + xb) / 2, TH - 6);
      }
    }
    c.textAlign = "left";
    // top strip: index lines
    for (const v of ticks(lo, hi, st)) {
      const yy = yT(v);
      c.strokeStyle = rgba(v === D.base.value ? T["ink-muted"] : T.hairline, v === D.base.value ? 0.8 : 1);
      c.setLineDash(v === D.base.value ? [2, 3] : []);
      c.beginPath(); c.moveTo(m.l, yy); c.lineTo(m.l + pw, yy); c.stroke();
      c.setLineDash([]);
      c.fillStyle = rgba(T["ink-muted"], 1); c.textAlign = "right";
      c.fillText(String(Math.round(v)), m.l - 5, yy + 4);
    }
    c.textAlign = "left";
    c.fillStyle = rgba(T["ink-muted"], 1);
    c.fillText(`weekly index, ${D.base.year} = ${D.base.value}`, m.l, top.y0 - 6);
    const line = (arr, color, width, dash) => {
      c.strokeStyle = color; c.lineWidth = width; c.setLineDash(dash); c.lineJoin = "round";
      c.beginPath();
      let on = false;
      arr.forEach((v, i) => { if (v == null) { on = false; return; } on ? c.lineTo(x(i), yT(v)) : c.moveTo(x(i), yT(v)); on = true; });
      c.stroke(); c.setLineDash([]);
    };
    // thin: each week; thick: the trailing average of the latest weeks, both from the record
    line(nat.idx_calls, rgba(T.fitted, T.dark ? 0.55 : 0.5), 0.8, []);
    line(nat.idx_cargo, rgba(T.tested, T.dark ? 0.4 : 0.35), 0.8, []);
    line(nat.ma_calls, rgba(T.fitted, 1), 1.8, [5, 3]);
    line(nat.ma_cargo, rgba(T.tested, 1), 2.2, []);
    if (!narrow) {
      const e = nW - 1;
      const ends = [{ t: "cargo", v: nat.ma_cargo[e], c: T.tested }, { t: "ship calls", v: nat.ma_calls[e], c: T["ink-muted"] }]
        .map((o) => ({ ...o, y: yT(o.v) + 4 })).sort((a, b) => a.y - b.y);
      if (ends[1].y - ends[0].y < font + 2) ends[1].y = ends[0].y + font + 2;
      for (const o of ends) { c.fillStyle = rgba(o.c, 1); c.fillText(o.t, m.l + pw + 8, o.y); }
    }
    // bottom strip: official quarterly growth, one bar per quarter across its own weeks
    for (const v of ticks(glo, ghi, gst)) {
      const yy = yB(v);
      c.strokeStyle = rgba(v === 0 ? T["ink-muted"] : T.hairline, v === 0 ? 0.8 : 1);
      c.beginPath(); c.moveTo(m.l, yy); c.lineTo(m.l + pw, yy); c.stroke();
      c.fillStyle = rgba(T["ink-muted"], 1); c.textAlign = "right";
      c.fillText(v === 0 ? "0" : `${v < 0 ? MINUS : ""}${Math.abs(v)}`, m.l - 5, yy + 4);
    }
    c.textAlign = "left";
    c.fillStyle = rgba(T["ink-muted"], 1);
    c.fillText(narrow ? "official GDP growth, % (BPS)" : "official GDP growth, % on the same quarter a year earlier (BPS)", m.l, bot.y0 - 6);
    for (const g of gdp) {
      const xa = Math.max(m.l, m.l + (g.a / nW) * pw) + 1, xb = Math.min(m.l + pw, m.l + (g.b / nW) * pw) - 1;
      if (xb <= xa) continue;
      const ya = yB(Math.max(0, g.yoy)), yb = yB(Math.min(0, g.yoy));
      c.fillStyle = rgba(T.official, 0.9);
      c.fillRect(xa, ya, xb - xa, Math.max(1, yb - ya));
    }
    if (!narrow) { c.fillStyle = rgba(T.official, 1); c.fillText("GDP growth", m.l + pw + 8, yB(gdp[gdp.length - 1].yoy) + 4); }
  }

  function drawTime(p) {
    if (!timeCv) return;
    const c = tctx, { x, yT, yB, top, bot } = tm;
    c.clearRect(0, 0, TW, TH);
    c.drawImage(tStatic, 0, 0, TW, TH);
    const i = Math.round(p);
    const q = gdp.find((g) => i + 0.5 >= g.a && i + 0.5 < g.b);
    if (q) {
      const { m, pw } = tm;
      const xa = Math.max(m.l, m.l + (q.a / nW) * pw) + 1, xb = Math.min(m.l + pw, m.l + (q.b / nW) * pw) - 1;
      const ya = yB(Math.max(0, q.yoy)), yb = yB(Math.min(0, q.yoy));
      c.strokeStyle = rgba(T.ink, 1); c.lineWidth = 1.5;
      c.strokeRect(xa, ya, xb - xa, Math.max(1, yb - ya));
    }
    const xp = x(p);
    c.strokeStyle = rgba(T.ink, 0.9); c.lineWidth = 1.25;
    c.beginPath(); c.moveTo(xp, top.y0 - 2); c.lineTo(xp, bot.y1 + 2); c.stroke();
    for (const [arr, col] of [[nat.idx_calls, T.fitted], [nat.idx_cargo, T.tested]]) {
      c.fillStyle = rgba(col, 1); c.strokeStyle = rgba(T.ground, 1); c.lineWidth = 1.5;
      c.beginPath(); c.arc(xp, yT(arr[i]), 3.2, 0, 2 * Math.PI); c.fill(); c.stroke();
    }
  }

  // ---------------------------------------------------------------- read-out
  function readout(i) {
    if (i === shownWeek) return;
    shownWeek = i;
    const lab = weekLabel(weekT(i));
    if (out.date) out.date.textContent = lab;
    if (out.cargo) out.cargo.textContent = `${mt(nat.cargo_t[i])} million tonnes`;
    if (out.calls) out.calls.textContent = int(nat.calls[i]);
    if (out.idx) out.idx.textContent = `${Math.round(nat.idx_cargo[i])} and ${Math.round(nat.idx_calls[i])}`;
    if (out.gdp) {
      const d = new Date(weekT(i) + 3 * DAY);
      const qn = Math.floor(d.getUTCMonth() / 3) + 1, yr = d.getUTCFullYear();
      const g = D.gdp.find((x) => x.year === yr && x.q === qn);
      out.gdp.textContent = g ? `${sg(g.yoy)}% in ${yr} Q${qn}` : `not yet published for ${yr} Q${qn}`;
    }
    if (scrub) { scrub.value = String(i); scrub.setAttribute("aria-valuetext", lab); }
  }

  function render() {
    drawMap(pos);
    drawTime(pos);
    readout(Math.round(pos));
  }

  // ---------------------------------------------------------------- playback
  function setPlaying(on) {
    playing = on;
    if (btn) {
      btn.setAttribute("aria-label", on ? "Pause" : "Play");
      btn.setAttribute("aria-pressed", on ? "true" : "false");
      btn.dataset.state = on ? "playing" : "paused";
    }
    if (out.live) out.live.setAttribute("aria-live", on ? "off" : "polite");
    if (on) { last = 0; requestAnimationFrame(tick); }
  }
  function tick(t) {
    if (!playing) return;
    if (!last) last = t;
    pos = Math.min(nW - 1, pos + (t - last) / STEP_MS);
    last = t;
    render();
    if (pos >= nW - 1) { setPlaying(false); return; }
    requestAnimationFrame(tick);
  }
  if (btn) btn.addEventListener("click", () => {
    if (playing) { setPlaying(false); pos = Math.round(pos); render(); return; }
    if (pos >= nW - 1) pos = 0;
    setPlaying(true);
  });
  if (scrub) scrub.addEventListener("input", () => { setPlaying(false); pos = Number(scrub.value); render(); });
  if (timeCv) {
    const seek = (e) => {
      const r = timeCv.getBoundingClientRect();
      const f = (e.clientX - r.left - tm.m.l) / tm.pw;
      pos = Math.max(0, Math.min(nW - 1, Math.round(f * nW - 0.5)));
      setPlaying(false); render();
    };
    timeCv.addEventListener("pointerdown", (e) => { seek(e); timeCv.setPointerCapture(e.pointerId); });
    timeCv.addEventListener("pointermove", (e) => { if (e.buttons) seek(e); });
  }

  // hover a dot: the port, the week, its cargo
  if (tip) {
    mapCv.addEventListener("pointermove", (e) => {
      const r = mapCv.getBoundingClientRect();
      const mx = e.clientX - r.left, my = e.clientY - r.top;
      const i = Math.round(pos), v = at(i);
      let best = -1, bd = Infinity;
      for (let j = 0; j < nP; j++) {
        const [x, y] = proj(D.ports.lon[j], D.ports.lat[j]);
        const d = Math.hypot(mx - x, my - y);
        if (d <= Math.max(radius(v[j]), 5) + 2 && d < bd) { bd = d; best = j; }
      }
      if (best < 0) { tip.hidden = true; return; }
      tip.replaceChildren();
      const b = document.createElement("b"); b.textContent = D.ports.name[best]; tip.appendChild(b);
      tip.appendChild(document.createElement("br"));
      tip.appendChild(document.createTextNode(weekLabel(weekT(i))));
      tip.appendChild(document.createElement("br"));
      tip.appendChild(document.createTextNode(`cargo ${int(val(i, best))} tonnes`));
      tip.hidden = false;
      const tr = tip.getBoundingClientRect();
      let left = e.clientX + 14, topY = e.clientY + 14;
      if (left + tr.width > innerWidth - 8) left = e.clientX - tr.width - 14;
      if (topY + tr.height > innerHeight - 8) topY = e.clientY - tr.height - 14;
      tip.style.left = `${Math.max(6, left)}px`; tip.style.top = `${Math.max(6, topY)}px`;
    });
    mapCv.addEventListener("pointerleave", () => { tip.hidden = true; });
  }

  // ---------------------------------------------------------------- size and theme
  const relayout = () => { layoutMap(); layoutTime(); shownWeek = -1; render(); };
  let rw = 0;
  new ResizeObserver(() => {
    const w = Math.floor(mapBox.clientWidth);
    if (w && w !== rw) { rw = w; relayout(); }
  }).observe(mapBox);
  const retheme = () => { T = readTokens(root); relayout(); };
  new MutationObserver(retheme).observe(document.documentElement, { attributes: true, attributeFilter: ["data-theme"] });
  matchMedia("(prefers-color-scheme: light)").addEventListener("change", retheme);
  if (document.fonts && document.fonts.ready) document.fonts.ready.then(() => { if (W) relayout(); });

  rw = Math.floor(mapBox.clientWidth);
  relayout();
  // autoplay once, from the first week to the latest, unless motion is reduced or this is the still
  if (!still && !reduce.matches) { pos = 0; render(); setPlaying(true); }
}

export function mountAll() {
  document.querySelectorAll("[data-ports-hero]").forEach((el) => { mount(el); });
}
