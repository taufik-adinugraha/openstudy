// The Learn hub's card for the orbits lesson: a small live globe, drawn with a plain 2D
// canvas. No WebGL and no three.js, so it runs in every browser -- including the ones
// where the lesson's own globe cannot -- and costs the hub page a few kilobytes.
//
// What is real: the low satellites our cases read, from today's orbital elements (SGP4, the
// same as the lesson), the sun, the turning Earth, the strip each instrument records and
// whether it can record there (the camera strips stop on the night side), and every
// "records Jakarta" line, which uses the lesson's own rule (strip.js). What is not: heights
// are drawn three times real so the orbits stand clear of the ground, and the card says so.
//
// KEPT LIGHT. The lesson draws every public-data Earth-observing satellite; this card draws
// only the ones our cases read, and gets them from the hub page as a short list (`sats`)
// rather than importing the full satellite data, which only the lesson needs.
//
// It replays one Jakarta morning at a time, 05:30 to 14:30 WIB, twelve minutes a second:
// dawn crosses Java, the camera satellites come through around half past ten, and the
// early-afternoon group comes through after one. Then the next day, for a week.
//
// The Earth is drawn per pixel. The view is fixed to the sun, so each pixel's lighting,
// glint and atmosphere never change and are worked out once; each frame only slides the
// map under them. That is two texture reads a pixel, and it is redrawn a few times a
// second at most, because at this speed the ground moves a fraction of a pixel a frame.

import { twoline2satrec, propagate, gstime } from "satellite.js";
import { sunEci } from "./sun.js";
import { stripSpan, inStrip } from "./strip.js";

const RE = 6371;
const DEG = Math.PI / 180;
const STEP = 20000;                  // one table row per 20 s of flight
const LIFT = 3;                      // heights drawn three times real
const TRAIL = 30 * 60000;            // a satellite's light trail: its last half hour
const STRIP = 45 * 60000;            // how long a recorded strip stays painted
const PRE = 105 * 60000;             // a full lap before the window opens, so rings close
const WIB = 7 * 3600000;
const OPEN = 5.5, CLOSE = 14.5;      // the window replayed each day, WIB
const DAYS = 7;
const BASE = 720, FAST = 2880;       // 1 s = 12 min; 48 min while the pointer is on the card
const FADE = 700;
const JAKARTA = [-6.2, 106.85];
const MU = 398600.4418;

// The camera sits over the morning side, 60 degrees round from the sun and a little north:
// the night is a crescent on the left, the ground flows out of it into daylight, and the
// 10:30 camera satellites cross the lit face just right of centre -- where it is 10:30.
const CAZ = -60 * DEG, CEL = 12 * DEG;
const CAM = [Math.cos(CEL) * Math.cos(CAZ), Math.cos(CEL) * Math.sin(CAZ), Math.sin(CEL)];
const RIGHT = [-Math.sin(CAZ), Math.cos(CAZ), 0];
const UP = [-Math.sin(CEL) * Math.cos(CAZ), -Math.sin(CEL) * Math.sin(CAZ), Math.cos(CEL)];

const dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
const unit = (v) => { const m = Math.hypot(v[0], v[1], v[2]) || 1; return [v[0] / m, v[1] / m, v[2] / m]; };
const cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
const smooth = (a, b, x) => { const t = Math.min(1, Math.max(0, (x - a) / (b - a))); return t * t * (3 - 2 * t); };
const toVec = ([la, lo]) => [Math.cos(la * DEG) * Math.cos(lo * DEG), Math.cos(la * DEG) * Math.sin(lo * DEG), Math.sin(la * DEG)];
const J = toVec(JAKARTA);
const hex = (h) => [parseInt(h.slice(1, 3), 16), parseInt(h.slice(3, 5), 16), parseInt(h.slice(5, 7), 16)];
const rgba = ([r, g, b], a) => `rgba(${r},${g},${b},${a})`;
const pad = (n) => String(n).padStart(2, "0");

function loadImage(src) {
  return new Promise((ok, no) => { const i = new Image(); i.decoding = "async"; i.onload = () => ok(i); i.onerror = no; i.src = src; });
}
function pixels(img, w, h) {
  const c = document.createElement("canvas"); c.width = w; c.height = h;
  const x = c.getContext("2d", { willReadFrequently: true }); x.drawImage(img, 0, 0, w, h);
  return x.getImageData(0, 0, w, h).data;
}

// `sats`: { [catalogue number]: { name, color, swath, offset, look, daylightOnly } }, the
// satellites to draw; orbits without an entry here are left out.
export function mountCardGlobe(view, { orbits, textures, sats: META = {}, reducedMotion = false, hud = {}, hoverTarget = view }) {
  const canvas = document.createElement("canvas");
  canvas.setAttribute("aria-hidden", "true");
  view.prepend(canvas);
  const ctx = canvas.getContext("2d");
  if (!ctx) return null;

  // ── satellites ──
  const sats = orbits.sats
    .filter((s) => META[s.id] && stripSpan(META[s.id]))
    .map((s) => {
      const meta = META[s.id], col = hex(meta.color), span = stripSpan(meta);
      let rec = null; try { rec = twoline2satrec(s.tle1, s.tle2); } catch (e) {}
      const n = parseFloat(s.tle2.slice(52, 63));                   // revolutions a day
      const altKm = Math.cbrt(MU / (n * 2 * Math.PI / 86400) ** 2) - RE;
      return { id: s.id, meta, col, rec, span, altKm, lapRows: Math.round(86400000 / n / STEP), edges: [span.lo, span.hi],
        core: rgba(col.map((c) => Math.round(c + (255 - c) * 0.72)), 1),
        // Narrow strips are drawn strong; the 2,300-3,000 km wide imagers faintly, or
        // four of them would wash the whole lit face green.
        stripA: Math.max(0.06, Math.min(0.52, 110 / meta.swath)), beam: meta.swath < 700 };
    })
    .filter((s) => s.rec);
  // the highest ring, in Earth radii, as drawn
  const SPAN = 1 + ((Math.max(830, ...sats.map((s) => s.altKm)) / RE) * LIFT);

  // ── the day being replayed, and its table of positions ──
  const today = Math.floor((Date.now() + WIB) / 86400000);
  let dayK = 0, winStart = 0, winEnd = 0, t0 = 0, rows = 0, simT = 0;
  let pending = [], log = [];
  function startDay(k) {
    dayK = k;
    winStart = (today + k) * 86400000 - WIB + OPEN * 3600000;
    winEnd = winStart + (CLOSE - OPEN) * 3600000;
    t0 = winStart - PRE;
    rows = Math.ceil((winEnd - t0 + FADE * FAST) / STEP) + 4;     // room to fly on while fading out
    for (const s of sats) {
      s.pos = new Float32Array(rows * 3); s.sw = new Float32Array(rows * 6);
      s.ok = new Uint8Array(rows); s.on = new Uint8Array(rows);
      s.filled = 0; s.prev = null; s.ahead = null;
    }
    pending = []; log = []; renderLog();
    simT = winStart;
    fill(winStart + 3 * STEP);
  }
  // Propagate each satellite up to time `upto`, and for every new row work out its
  // recorded strip and whether Jakarta just passed through it.
  function fill(upto) {
    const had = pending.length;
    for (const s of sats) {
      while (s.filled < rows && t0 + s.filled * STEP <= upto) {
        const i = s.filled++, ms = t0 + i * STEP, date = new Date(ms);
        const pv = propagate(s.rec, date);
        if (!pv || !pv.position || typeof pv.position === "boolean") { s.prev = null; continue; }
        const P = pv.position; s.pos[i * 3] = P.x; s.pos[i * 3 + 1] = P.y; s.pos[i * 3 + 2] = P.z; s.ok[i] = 1;
        const g = gstime(date), cg = Math.cos(g), sg = Math.sin(g);
        const p = unit([P.x * cg + P.y * sg, -P.x * sg + P.y * cg, P.z]);        // Earth-fixed
        const se = sunEci(ms), sun = [se.x * cg + se.y * sg, -se.x * sg + se.y * cg, se.z];
        if (s.prev) {
          const d = [p[0] - s.prev[0], p[1] - s.prev[1], p[2] - s.prev[2]], a = dot(d, p);
          const fw = unit([d[0] - a * p[0], d[1] - a * p[1], d[2] - a * p[2]]);
          const right = cross(fw, p);
          for (let e = 0; e < 2; e++) {
            const ang = s.edges[e] / RE, c = Math.cos(ang), sn = Math.sin(ang);
            for (let q = 0; q < 3; q++) s.sw[i * 6 + e * 3 + q] = p[q] * c + right[q] * sn;
          }
          s.on[i] = !s.meta.daylightOnly || dot(p, sun) > 0.02 ? 1 : 0;
          // The lesson's rule (passes.js): Jakarta has just gone abeam, it lies inside the
          // strip, and -- for an instrument that needs the sun -- it is daylight there.
          const ahead = dot(J, fw) > 0;
          if (s.ahead === true && !ahead && dot(J, p) > 0.75 && ms >= winStart) {
            const km = Math.asin(Math.max(-1, Math.min(1, dot(J, right)))) * RE;
            if (inStrip(s.span, km) && (!s.meta.daylightOnly || dot(J, sun) > 0)) pending.push({ t: ms, s });
          }
          s.ahead = ahead;
        }
        s.prev = p;
      }
    }
    if (pending.length > had) pending.sort((a, b) => a.t - b.t);   // filled one satellite at a time
  }

  // ── the log of recordings ──
  function wibText(ms) { const d = new Date(ms + WIB); return `${pad(d.getUTCHours())}:${pad(d.getUTCMinutes())}`; }
  function renderLog() {
    if (!hud.log) return;
    hud.log.replaceChildren(...log.slice(-3).map((e, k, arr) => {
      const li = document.createElement("li");
      if (k === arr.length - 1 && e.fresh) li.className = "fresh";
      const i = document.createElement("i"); i.style.background = rgba(e.s.col, 1);
      const b = document.createElement("b"); b.textContent = wibText(e.t);
      li.append(i, b, ` ${e.s.meta.name} records Jakarta`);
      return li;
    }));
  }
  let ripples = [];
  function fire(now) {
    let changed = false;
    while (pending.length && pending[0].t <= simT) {
      const e = pending.shift(); log.push({ ...e, fresh: !reducedMotion }); changed = true;
      ripples.push({ at: now, col: e.s.col });
    }
    if (changed) { renderLog(); for (const e of log) e.fresh = false; }
  }

  // ── sizes, and the parts drawn once per size ──
  let W = 0, H = 0, dpr = 1, R = 0, cx = 0, cy = 0;
  const bg = document.createElement("canvas"), halo = document.createElement("canvas");
  const glow = {};
  function layout() {
    const r = view.getBoundingClientRect();
    if (r.width < 10 || r.height < 10) return false;
    dpr = Math.min(2, window.devicePixelRatio || 1);
    W = r.width; H = r.height;
    canvas.width = Math.round(W * dpr); canvas.height = Math.round(H * dpr);
    // Large enough to read the ground; the outer rings may run off the top and bottom of
    // the pane, which reads as a window onto something bigger rather than a diagram.
    R = Math.max(40, Math.min(H * 0.41, (W / 2 - 12) / SPAN, 190));
    cx = W / 2; cy = H / 2;
    // space: a faint lift behind the planet, and stars that do not move
    bg.width = canvas.width; bg.height = canvas.height;
    const b = bg.getContext("2d"); b.scale(dpr, dpr);
    const gr = b.createRadialGradient(cx, cy, R * 0.5, cx, cy, Math.max(W, H) * 0.75);
    gr.addColorStop(0, "#0f2c36"); gr.addColorStop(1, "#06161C");
    b.fillStyle = gr; b.fillRect(0, 0, W, H);
    let seed = 7; const rnd = () => ((seed = (seed * 16807) % 2147483647) / 2147483647);
    for (let k = 0, n = Math.round(W * H / 1400); k < n; k++) {
      const x = rnd() * W, y = rnd() * H, m = rnd();
      b.fillStyle = m > 0.93 ? `rgba(255,226,190,${0.5 + rnd() * 0.4})` : m > 0.86 ? `rgba(190,215,255,${0.5 + rnd() * 0.4})` : `rgba(230,240,255,${0.15 + rnd() * 0.5})`;
      const sz = m > 0.97 ? 1.3 : m > 0.8 ? 0.9 : 0.6;
      b.fillRect(x, y, sz, sz);
    }
    // the atmosphere's glow, brightest toward the sun
    const hs = Math.ceil(R * 3 * dpr); halo.width = halo.height = hs;
    const h = halo.getContext("2d"), hc = hs / 2, Rp = R * dpr;
    const hg = h.createRadialGradient(hc, hc, Rp * 0.96, hc, hc, Rp * 1.4);
    hg.addColorStop(0, "rgba(110,180,255,0.62)"); hg.addColorStop(0.12, "rgba(80,150,255,0.26)");
    hg.addColorStop(0.45, "rgba(60,120,240,0.07)"); hg.addColorStop(1, "rgba(60,120,240,0)");
    h.fillStyle = hg; h.fillRect(0, 0, hs, hs);
    h.globalCompositeOperation = "destination-in";
    const sx = dot(SUN, RIGHT), sy = -dot(SUN, UP), sm = Math.hypot(sx, sy) || 1;
    const lg = h.createLinearGradient(hc - (sx / sm) * Rp * 1.4, hc - (sy / sm) * Rp * 1.4, hc + (sx / sm) * Rp * 1.4, hc + (sy / sm) * Rp * 1.4);
    lg.addColorStop(0, "rgba(0,0,0,0.12)"); lg.addColorStop(0.5, "rgba(0,0,0,0.45)"); lg.addColorStop(1, "rgba(0,0,0,1)");
    h.fillStyle = lg; h.fillRect(0, 0, hs, hs);
    // one soft glow per colour, for the satellites
    for (const s of sats) {
      const k = s.col.join(); if (glow[k]) continue;
      const gc = document.createElement("canvas"), gs = 64; gc.width = gc.height = gs;
      const g = gc.getContext("2d"), rg = g.createRadialGradient(gs / 2, gs / 2, 0, gs / 2, gs / 2, gs / 2);
      rg.addColorStop(0, rgba(s.col, 0.95)); rg.addColorStop(0.18, rgba(s.col, 0.5)); rg.addColorStop(1, rgba(s.col, 0));
      g.fillStyle = rg; g.fillRect(0, 0, gs, gs); glow[k] = gc;
    }
    buildGlobe();
    return true;
  }

  // ── the Earth, per pixel ──
  let SUN = [1, 0, 0];
  function setSun(ms) { const s = sunEci(ms); SUN = [Math.cos(Math.asin(s.z)), 0, s.z]; }
  const gcan = document.createElement("canvas"), gctx = gcan.getContext("2d");
  let img = null, P = null, TW = 0, TH = 0, tex = null, Rd = 0, D = 0;
  function buildGlobe() {
    Rd = Math.round(R * dpr); D = 2 * Rd + 2;
    gcan.width = gcan.height = D; img = gctx.createImageData(D, D);
    if (!tex) { P = null; return; }
    const cap = Math.ceil(Math.PI * (Rd + 1) * (Rd + 1));
    const idx = new Int32Array(cap), row = new Int32Array(cap), col = new Int32Array(cap);
    const day = new Float32Array(cap), night = new Float32Array(cap), spec = new Float32Array(cap);
    const atm = new Float32Array(cap), tw = new Float32Array(cap), alpha = new Uint8Array(cap);
    const half = unit([SUN[0] + CAM[0], SUN[1] + CAM[1], SUN[2] + CAM[2]]);
    let n = 0;
    for (let j = 0; j < D; j++) for (let i = 0; i < D; i++) {
      let nx = (i + 0.5 - (Rd + 1)) / Rd, ny = ((Rd + 1) - (j + 0.5)) / Rd;
      const r = Math.hypot(nx, ny), cov = Math.min(1, Math.max(0, (1 - r) * Rd + 0.5));
      if (cov <= 0) continue;
      if (r > 0.9995) { nx *= 0.9995 / r; ny *= 0.9995 / r; }
      const nz = Math.sqrt(Math.max(0, 1 - nx * nx - ny * ny));
      const N = [nx * RIGHT[0] + ny * UP[0] + nz * CAM[0], nx * RIGHT[1] + ny * UP[1] + nz * CAM[1], nx * RIGHT[2] + ny * UP[2] + nz * CAM[2]];
      const lat = Math.asin(Math.max(-1, Math.min(1, N[2]))), az = Math.atan2(N[1], N[0]);
      const sd = dot(N, SUN), nh = Math.max(0, dot(N, half)), rim = Math.pow(1 - nz, 2.2);
      idx[n] = (j * D + i) * 4;
      row[n] = Math.min(TH - 1, Math.floor((0.5 - lat / Math.PI) * TH)) * TW * 4;
      col[n] = Math.round(((az + Math.PI) / (2 * Math.PI)) * TW) & (TW - 1);
      day[n] = smooth(-0.1, 0.2, sd) * (0.16 + 1.08 * Math.pow(Math.max(sd, 0), 0.72)) * 1.5;
      night[n] = (1 - smooth(-0.2, 0.03, sd)) * 1.7;
      spec[n] = (Math.pow(nh, 160) * 0.85 + Math.pow(nh, 16) * 0.035) * smooth(0, 0.25, sd);
      atm[n] = rim * (0.06 + 0.94 * smooth(-0.25, 0.35, sd)) * 0.9;
      tw[n] = Math.exp(-(((sd - 0.03) / 0.08) ** 2)) * 0.22 * (0.5 + 0.8 * rim);
      alpha[n] = Math.round(cov * 255);
      n++;
    }
    P = { n, idx, row, col, day, night, spec, atm, tw, alpha };
    lastOff = null;
  }
  let lastOff = null, globeCost = 0, globeEvery = 2, frame = 0;
  function paintGlobe(ms) {
    if (!P) return;
    const se = sunEci(ms), as = Math.atan2(se.y, se.x), g = gstime(new Date(ms));
    let off = ((as - g) / (2 * Math.PI)) * TW; off = ((off % TW) + TW) % TW;
    if (lastOff !== null && Math.abs(off - lastOff) < 0.15) return;
    lastOff = off;
    const t = performance.now();
    const { n, idx, row, col, day, night, spec, atm, tw, alpha } = P;
    const d = img.data, dt = tex.day, nt = tex.night, lt = tex.land, M = TW - 1;
    const oi = off | 0, f = off - oi, fi = 1 - f;
    for (let k = 0; k < n; k++) {
      const c1 = (col[k] + oi) & M, a = row[k] + (c1 << 2), b = row[k] + (((c1 + 1) & M) << 2);
      const dF = day[k], nF = night[k];
      let r = (dt[a] * fi + dt[b] * f) * dF, gg = (dt[a + 1] * fi + dt[b + 1] * f) * dF, bb = (dt[a + 2] * fi + dt[b + 2] * f) * dF;
      if (nF > 0.004) {
        const l = ((nt[a] + nt[a + 1]) * fi + (nt[b] + nt[b + 1]) * f) * 0.5 * nF;
        r += l; gg += l * 0.76; bb += l * 0.46;
      }
      const sp = spec[k];
      if (sp > 0.002) { const w = (1 - (lt[a] * fi + lt[b] * f) / 255) * sp * 255; r += w; gg += w * 0.95; bb += w * 0.86; }
      const at = atm[k], tv = tw[k];
      r += at * 60 + tv * 255; gg += at * 132 + tv * 100; bb += at * 255 + tv * 45;
      const o = idx[k]; d[o] = r; d[o + 1] = gg; d[o + 2] = bb; d[o + 3] = alpha[k];
    }
    gctx.putImageData(img, 0, 0);
    // Keep the per-pixel pass under about a quarter of a frame, however slow the device.
    globeCost = globeCost * 0.8 + (performance.now() - t) * 0.2;
    globeEvery = Math.max(1, Math.min(8, Math.ceil(globeCost / 4)));
  }

  // ── projection ──
  let rot = { ic: 1, is: 0, fc: 1, fs: 0 };        // inertial -> view, Earth-fixed -> view
  function frameRot(ms) {
    const se = sunEci(ms), as = Math.atan2(se.y, se.x), g = gstime(new Date(ms)), th = g - as;
    rot = { ic: Math.cos(as), is: Math.sin(as), fc: Math.cos(th), fs: Math.sin(th) };
  }
  const out = { x: 0, y: 0, z: 0 };
  function projI(x, y, z) {                       // inertial km, lifted, -> screen
    const r = Math.hypot(x, y, z) / RE, k = (1 + (r - 1) * LIFT) / (r * RE);
    const vx = (x * rot.ic + y * rot.is) * k, vy = (-x * rot.is + y * rot.ic) * k, vz = z * k;
    out.x = cx + R * (vx * RIGHT[0] + vy * RIGHT[1] + vz * RIGHT[2]);
    out.y = cy - R * (vx * UP[0] + vy * UP[1] + vz * UP[2]);
    out.z = vx * CAM[0] + vy * CAM[1] + vz * CAM[2];
    return out;
  }
  function projF(x, y, z) {                       // Earth-fixed unit vector -> screen
    const vx = x * rot.fc - y * rot.fs, vy = x * rot.fs + y * rot.fc;
    out.x = cx + R * (vx * RIGHT[0] + vy * RIGHT[1] + z * RIGHT[2]);
    out.y = cy - R * (vx * UP[0] + vy * UP[1] + z * UP[2]);
    out.z = vx * CAM[0] + vy * CAM[1] + z * CAM[2];
    return out;
  }

  // ── one frame ──
  const TRAIL_ROWS = TRAIL / STEP, STRIP_ROWS = STRIP / STEP;
  function head(s, t) {
    const fi = (t - t0) / STEP, i = Math.floor(fi), f = fi - i;
    if (i < 0 || i + 1 >= s.filled || !s.ok[i] || !s.ok[i + 1]) return null;
    const p = s.pos, a = i * 3, b = a + 3;
    return { i, x: p[a] + (p[b] - p[a]) * f, y: p[a + 1] + (p[b + 1] - p[a + 1]) * f, z: p[a + 2] + (p[b + 2] - p[a + 2]) * f };
  }
  // Rings and trails are split by which side of the planet they are on: the far side is
  // drawn before the Earth, which then covers whatever of it is behind the disc.
  function drawOrbits(s, h, back) {
    const p = s.pos;
    // the ring: the last lap, faint
    ctx.beginPath(); let pen = false;
    for (let i = h.i, end = Math.max(0, h.i - s.lapRows); i >= end; i -= 2) {
      if (!s.ok[i]) { pen = false; continue; }
      const q = projI(p[i * 3], p[i * 3 + 1], p[i * 3 + 2]);
      if ((q.z < 0) !== back) { pen = false; continue; }
      pen ? ctx.lineTo(q.x, q.y) : ctx.moveTo(q.x, q.y); pen = true;
    }
    ctx.strokeStyle = rgba(s.col, back ? 0.07 : 0.11); ctx.lineWidth = 1; ctx.stroke();
    // the trail, bright at the satellite and fading over half an hour
    const B = 9, per = TRAIL_ROWS / B;
    const hp = projI(h.x, h.y, h.z); let lx = hp.x, ly = hp.y, lz = hp.z;
    for (let bk = 0; bk < B; bk++) {
      ctx.beginPath(); let any = false;
      for (let i = h.i - Math.floor(bk * per), end = h.i - Math.floor((bk + 1) * per); i > end && i >= 0; i--) {
        if (!s.ok[i]) break;
        const q = projI(p[i * 3], p[i * 3 + 1], p[i * 3 + 2]);
        if (((q.z + lz) / 2 < 0) === back) { ctx.moveTo(lx, ly); ctx.lineTo(q.x, q.y); any = true; }
        lx = q.x; ly = q.y; lz = q.z;
      }
      if (any) {
        const a = Math.pow(1 - (bk + 0.5) / B, 1.5) * (back ? 0.45 : 0.9);
        ctx.strokeStyle = rgba(s.col, a); ctx.lineWidth = back ? 1.1 : 1.7; ctx.stroke();
      }
    }
  }
  function drawHead(s, h, back) {
    const q = projI(h.x, h.y, h.z);
    if ((q.z < 0) !== back) return;
    const sz = back ? 15 : 26;
    ctx.globalAlpha = back ? 0.55 : 1;
    ctx.drawImage(glow[s.col.join()], q.x - sz / 2, q.y - sz / 2, sz, sz);
    ctx.fillStyle = s.core; ctx.beginPath(); ctx.arc(q.x, q.y, back ? 1.2 : 2, 0, 2 * Math.PI); ctx.fill();
    ctx.globalAlpha = 1;
  }
  function drawStrip(s, h) {
    const B = 6, per = STRIP_ROWS / B, sw = s.sw;
    const v = new Float32Array(12);
    for (let bk = 0; bk < B; bk++) {
      ctx.beginPath(); let any = false;
      for (let i = h.i - Math.floor(bk * per), end = h.i - Math.floor((bk + 1) * per); i > end && i > 0; i--) {
        if (!s.on[i] || !s.on[i - 1]) continue;
        let front = true;
        for (let c = 0; c < 4; c++) {
          const r = (c < 2 ? i : i - 1) * 6 + (c === 0 || c === 3 ? 0 : 3);
          const q = projF(sw[r], sw[r + 1], sw[r + 2]);
          if (q.z < 0.02) { front = false; break; }
          v[c * 3] = q.x; v[c * 3 + 1] = q.y;
        }
        if (!front) continue;
        ctx.moveTo(v[0], v[1]); ctx.lineTo(v[3], v[4]); ctx.lineTo(v[6], v[7]); ctx.lineTo(v[9], v[10]); ctx.closePath(); any = true;
      }
      if (any) { ctx.fillStyle = rgba(s.col, s.stripA * Math.pow(1 - bk / B, 1.3)); ctx.fill(); }
    }
  }
  function drawBeam(s, h) {
    const i = h.i; if (!s.beam || !s.on[i]) return;
    const q = projI(h.x, h.y, h.z); if (q.z < -0.05) return;
    const hx = q.x, hy = q.y, e = s.sw, r = i * 6;
    const a = projF(e[r], e[r + 1], e[r + 2]); if (a.z < 0.05) return; const ax = a.x, ay = a.y;
    const b = projF(e[r + 3], e[r + 4], e[r + 5]); if (b.z < 0.05) return;
    const g = ctx.createLinearGradient(hx, hy, (ax + b.x) / 2, (ay + b.y) / 2);
    g.addColorStop(0, rgba(s.col, 0.36)); g.addColorStop(1, rgba(s.col, 0.05));
    ctx.fillStyle = g; ctx.beginPath(); ctx.moveTo(hx, hy); ctx.lineTo(ax, ay); ctx.lineTo(b.x, b.y); ctx.closePath(); ctx.fill();
  }
  const LOCUS = [255, 200, 87];
  function drawPin(now, heads) {
    const q = projF(J[0], J[1], J[2]); if (q.z < 0) return;
    const x = q.x, y = q.y, vis = smooth(0, 0.18, q.z);
    ctx.globalAlpha = vis;
    // a line to each satellite passing near overhead
    for (const [s, h] of heads) {
      const g = unit([h.x, h.y, h.z]), gi = [g[0] * rot.ic + g[1] * rot.is, -g[0] * rot.is + g[1] * rot.ic, g[2]];
      const jv = [J[0] * rot.fc - J[1] * rot.fs, J[0] * rot.fs + J[1] * rot.fc, J[2]];
      const c = dot(gi, jv); if (c < 0.94) continue;
      const hp = projI(h.x, h.y, h.z); if (hp.z < 0) continue;
      ctx.strokeStyle = rgba(s.col, 0.65 * smooth(0.94, 0.995, c)); ctx.lineWidth = 1; ctx.setLineDash([3, 3]);
      ctx.beginPath(); ctx.moveTo(x, y); ctx.lineTo(hp.x, hp.y); ctx.stroke(); ctx.setLineDash([]);
    }
    const ph = reducedMotion ? 0.35 : (now % 2600) / 2600;
    ctx.strokeStyle = rgba(LOCUS, 0.7 * (1 - ph)); ctx.lineWidth = 1.2;
    ctx.beginPath(); ctx.arc(x, y, 3 + ph * 13, 0, 2 * Math.PI); ctx.stroke();
    ripples = ripples.filter((r) => now - r.at < 1800);
    for (const r of ripples) for (const lag of [0, 260]) {
      const p = (now - r.at - lag) / 1500; if (p < 0 || p > 1) continue;
      ctx.strokeStyle = rgba(r.col, 0.95 * (1 - p)); ctx.lineWidth = 1.8;
      ctx.beginPath(); ctx.arc(x, y, 4 + p * 30, 0, 2 * Math.PI); ctx.stroke();
    }
    ctx.fillStyle = "#0A0E0D"; ctx.beginPath(); ctx.arc(x, y, 4.2, 0, 2 * Math.PI); ctx.fill();
    ctx.fillStyle = rgba(LOCUS, 1); ctx.beginPath(); ctx.arc(x, y, 3, 0, 2 * Math.PI); ctx.fill();
    ctx.font = '600 11px "IBM Plex Sans", "Helvetica Neue", Arial, sans-serif';
    ctx.lineWidth = 3; ctx.strokeStyle = "rgba(6,9,9,0.85)"; ctx.strokeText("Jakarta", x + 8, y + 4);
    ctx.fillStyle = "rgba(232,239,236,0.95)"; ctx.fillText("Jakarta", x + 8, y + 4);
    ctx.globalAlpha = 1;
  }

  let globeIn = 0, fade = 0;
  function draw(now) {
    if (!W || !bg.width) return;
    const c = ctx;
    c.setTransform(1, 0, 0, 1, 0, 0);
    c.globalCompositeOperation = "source-over"; c.globalAlpha = 1;
    c.drawImage(bg, 0, 0);
    c.setTransform(dpr, 0, 0, dpr, 0, 0);
    frameRot(simT);
    if (!P || frame % globeEvery === 0) paintGlobe(simT);
    const hs = halo.width / dpr;
    c.globalCompositeOperation = "lighter";
    c.drawImage(halo, cx - hs / 2, cy - hs / 2, hs, hs);
    const heads = [];
    for (const s of sats) { const h = head(s, simT); if (h) heads.push([s, h]); }
    for (const [s, h] of heads) drawOrbits(s, h, true);
    for (const [s, h] of heads) drawHead(s, h, true);
    c.globalCompositeOperation = "source-over";
    // the planet: a dark sphere until the maps arrive, then the maps
    c.fillStyle = "#0b1a24"; c.beginPath(); c.arc(cx, cy, R, 0, 2 * Math.PI); c.fill();
    if (P) { c.globalAlpha = globeIn; c.drawImage(gcan, cx - (Rd + 1) / dpr, cy - (Rd + 1) / dpr, D / dpr, D / dpr); c.globalAlpha = 1; }
    c.globalCompositeOperation = "lighter";
    c.save(); c.beginPath(); c.arc(cx, cy, R, 0, 2 * Math.PI); c.clip();
    for (const [s, h] of heads) drawStrip(s, h);
    c.restore();
    for (const [s, h] of heads) drawBeam(s, h);
    for (const [s, h] of heads) drawOrbits(s, h, false);
    for (const [s, h] of heads) drawHead(s, h, false);
    // the lit edge of the atmosphere
    const sx = dot(SUN, RIGHT), sy = -dot(SUN, UP), sm = Math.hypot(sx, sy) || 1;
    const rg = c.createLinearGradient(cx - (sx / sm) * R, cy - (sy / sm) * R, cx + (sx / sm) * R, cy + (sy / sm) * R);
    rg.addColorStop(0, "rgba(140,195,255,0)"); rg.addColorStop(0.55, "rgba(140,195,255,0.1)"); rg.addColorStop(1, "rgba(160,210,255,0.6)");
    c.strokeStyle = rg; c.lineWidth = 1.4; c.beginPath(); c.arc(cx, cy, R + 0.4, 0, 2 * Math.PI); c.stroke();
    c.globalCompositeOperation = "source-over";
    drawPin(now, heads);
    if (fade > 0) { c.fillStyle = `rgba(6,9,9,${fade})`; c.fillRect(0, 0, W, H); }
  }

  // ── the words on the glass ──
  let lastMin = -1;
  function renderHud(speed) {
    const m = Math.floor(simT / 60000);
    if (m !== lastMin && hud.time) {
      lastMin = m;
      const d = new Date(simT + WIB);
      hud.time.textContent = `${pad(d.getUTCHours())}:${pad(d.getUTCMinutes())}`;
      if (hud.date) hud.date.textContent = d.toLocaleDateString("en-GB", { weekday: "short", day: "numeric", month: "short", timeZone: "UTC" });
    }
    if (hud.speed) {
      const t = reducedMotion ? "Still: your device asks for less motion" : `1 second = ${Math.round(speed / 60)} minutes`;
      if (hud.speed.textContent !== t) hud.speed.textContent = t;
    }
  }

  // ── running ──
  let speed = BASE, target = BASE, last = 0, raf = 0, onScreen = true, ready = false, fadeDir = 0;
  function tick(now) {
    raf = 0;
    const dt = Math.min(50, last ? now - last : 16); last = now;
    speed += (target - speed) * (1 - Math.exp(-dt / 350));
    if (fade < 1) simT += dt * speed;
    // end of the window: fade out, move to the next day, fade back in
    if (simT >= winEnd && fadeDir === 0) fadeDir = 1;
    if (fadeDir) {
      fade = Math.min(1, Math.max(0, fade + (fadeDir * dt) / FADE));
      if (fadeDir > 0 && fade >= 1) { startDay((dayK + 1) % DAYS); lastMin = -1; fadeDir = -1; }
      else if (fadeDir < 0 && fade <= 0) fadeDir = 0;
    }
    if (P && globeIn < 1) globeIn = Math.min(1, globeIn + dt / 600);
    fill(simT + 3 * STEP);
    fire(now);
    draw(now);
    renderHud(speed);
    frame++;
    schedule();
  }
  function schedule() {
    if (!raf && ready && onScreen && !document.hidden && !reducedMotion) raf = requestAnimationFrame(tick);
  }

  // Reduced motion: one still frame, mid-morning, with the morning's recordings logged.
  function still() {
    simT = winStart + 5.1 * 3600000;                // 10:36 WIB
    fill(simT + 3 * STEP);
    fire(performance.now()); ripples = [];
    globeIn = 1; lastOff = null; frame = 0;
    draw(performance.now()); renderHud(0);
  }

  const ro = new ResizeObserver(() => { if (layout() && ready) { lastOff = null; reducedMotion ? still() : draw(performance.now()); } });
  const io = new IntersectionObserver((es) => { onScreen = es[0].isIntersecting; schedule(); }, { rootMargin: "60px" });
  const vis = () => { last = 0; schedule(); };
  document.addEventListener("visibilitychange", vis);
  hoverTarget.addEventListener("pointerenter", () => { target = FAST; });
  hoverTarget.addEventListener("pointerleave", () => { target = BASE; });
  hoverTarget.addEventListener("focusin", () => { target = FAST; });
  hoverTarget.addEventListener("focusout", () => { target = BASE; });

  setSun(Date.now());
  startDay(0);
  layout();
  ro.observe(view); io.observe(view);
  ready = true;
  reducedMotion ? still() : schedule();

  // The maps arrive when they arrive; until then the planet is a dark sphere. The 2048
  // maps are the ones the lesson itself loads, so the next page finds them cached.
  (async () => {
    try {
      const [d, n, l] = await Promise.all([textures.day, textures.night, textures.land].map(loadImage));
      const big = Math.round(R * dpr) > 150;
      TW = big ? 2048 : 1024; TH = TW / 2;
      tex = { day: pixels(d, TW, TH), night: pixels(n, TW, TH), land: pixels(l, TW, TH) };
      buildGlobe();
      if (reducedMotion) still();
    } catch (e) { /* the dark sphere stays; the satellites are still right */ }
  })();

  return { stop: () => { cancelAnimationFrame(raf); ro.disconnect(); io.disconnect(); document.removeEventListener("visibilitychange", vis); } };
}
