/* Is public transport winning in Greater Jakarta? The transport study's video (30 November 2026): story first, led by animation,
 * in the style of the GDP pilot the owner approved ("very good", 26 November) and the GDP and forest remakes. The plan for every
 * picture is direction/DIRECTION.md, section 3.
 *
 * One object carries the story: THE HUNDRED, a hundred commuter trips on one morning, each a small house with a lit window and the
 * vehicle that leaves its door (no person is drawn: the vehicles have their lights on, no rider, no driver). Over their road stands
 * THE GANTRY of five lamps, one for each test of "winning": dark until its chapter's "In short", then teal for yes, amber for no,
 * half teal for "for some trips"; the speed and cost lamps carry a frosted ring, "rough". Never red or green.
 * Three worlds, each for a reason:
 *   - the road: a dark studio floor at dawn; a highway from the hundred houses (west) to the office towers (east), a rail line and
 *     a station beside it (south), a staircase of light beyond the station; most of the video;
 *   - the map: Greater Jakarta in 3D relief (its own region, region/: Sentinel-2 true colour on ETOPO heights), the thirteen
 *     cities and regencies as named tiles, only where place is the point;
 *   - orbit: the real Earth with Sentinel-5P, in the air chapter only.
 * One picture turns into the next (a dive, a rise, a soft light between worlds): no cut to a slide. Numbers are small labels fixed
 * to what they measure; where a number needs a scale, lit 3D bars true to scale. Every picture is cued to a line of the recorded
 * narration or a word in it: wx() matches the word exactly as timings.json has it, punctuation included, and throws on a word the
 * voice did not say. Every number on screen comes from figures.json (F) or the study's records through visuals.py (D).
 * Deterministic only: no clock, no Math.random, no callbacks while seeking. Words stay inside x 60-1860 and y 80-880; the left
 * margin is x 110; the top right is the brand's.
 * Helpers are the GDP and forest remakes' (video/cases/gdp/scenes.js.head), copied; the kit and the other videos are not changed.
 */
(function () {
  const V = window.V, S = V.S, tl = V.tl, D = V.D, $ = V.$;
  const { at, end, F, nf, scene, layer: layer0, box, T, svgEl, el, on, off, pop, addU, label3d, zap3, gmod } = V;
  const LX = 110, RX = 1810, END = (c) => V.chap(c).end, BEG = (c) => V.chap(c).start, TOTAL = S.total;
  const D3 = V.d3(), U = D3.studio, SP = D3.space, SAT = D3.sat, RL = D3.relief;
  Object.assign(U, { night: 0 });
  const p1 = (v) => Number(v).toFixed(1).replace("-", "−");
  const MON = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"];
  const ym = (s) => MON[+String(s).slice(5, 7) - 1] + " " + String(s).slice(0, 4);
  // the as-of line (the owner's rule: "Made <month year> · data <from> to <to>"), read from the records (visuals.py: D.asof)
  const MADE = "Made " + V.month(D.asof.made) + " · data " + ym(D.asof.data_from) + " to " + ym(D.asof.data_to);
  const SUBSCRIM = el("div", "subscrim"); $("#subs").before(SUBSCRIM); tl.set(SUBSCRIM, { autoAlpha: 1 }, 0);

  // ── words: a cue on a spoken word matches it exactly as the voice's timings have it (punctuation included), its nth match ──
  const wi = (id, w, nth, from) => { const L = V.L[id]; if (!L) throw new Error("no line " + id); let n = 0;
    for (let k = from || 0; k < L.words.length; k++) if (L.words[k][0] === w && ++n === (nth || 1)) return k; return -1; };
  const wx = (id, w, plus, nth) => { const k = wi(id, w, nth); if (k < 0) throw new Error("no word '" + w + "' (" + (nth || 1) + ") in " + id); return V.L[id].words[k][1] + (plus || 0); };
  const wxEnd = (id, w, plus, nth) => { const k = wi(id, w, nth); if (k < 0) throw new Error("no word '" + w + "' (" + (nth || 1) + ") in " + id); return V.L[id].words[k][2] + (plus || 0); };

  // ── grounds: dawn in every chapter; no chapter cards (each chapter opens on its own picture, a small kicker in the top left) ──
  V.atmosphere({
    hook: { base: ["#04070C", "#0C121B"], a: "#1A3446", b: "#2E2012", motes: "dust" },
    commute: { base: ["#05080D", "#0F151E"], a: "#24405A", b: "#4A3016", motes: "dust" },
    riders: { base: ["#04080C", "#0C141B"], a: "#14454E", b: "#3A2A14", motes: "dust" },
    share: { base: ["#06080C", "#10161E"], a: "#1E3A4A", b: "#4A3A14", motes: "dust" },
    reach: { base: ["#05080C", "#0E141C"], a: "#1E3A4A", b: "#3A2A14", motes: "dust" },
    time: { base: ["#06070B", "#12131A"], a: "#2A3046", b: "#4A3016", motes: "dust" },
    cost: { base: ["#07070A", "#14121A"], a: "#3A2A1A", b: "#1A3A40", motes: "dust" },
    jams: { base: ["#0A0706", "#1A100E"], a: "#5A3418", b: "#46203A", motes: "dust" },
    air: { base: ["#05070B", "#0E121A"], a: "#2A3A4A", b: "#3A2A1A", motes: "star" },
    close: { base: ["#05080C", "#0E141C"], a: "#1E3A4A", b: "#5A3A16", motes: "star" },
  });
  V.openers({}, { skip: S.chapters.map((c) => c.id) });
  const layer = (t0, t1, how) => layer0(t0, t1, how);

  // ── words on screen: a quiet note on the picture (a small kicker over a line, no box; kickers stay under 40 characters) ──
  const tag = (parent, kicker, html, x, y, t0, t1, o) => { o = o || {};
    if (kicker && kicker.length > 40) throw new Error("kicker over 40 characters: " + kicker);
    const b = box(parent, "pic-tag " + (o.cls || ""), (kicker ? "<small>" + kicker + "</small>" : "") + html, x, y, o.w || 640); on(b, t0, t1, { y: 12, in: 0.35 }); return b; };
  const chapKick = (cid, t1) => { const c = V.chap(cid), m = scene(c.start + 0.3, t1, "cut");
    tag(m, String(c.n).padStart(2, "0") + " · " + c.title, "", LX, 104, c.start + 0.35, t1, { cls: "chapk", w: 640 }); return m; };
  const credit = (t0, t1, text, o) => { o = o || {}; const g = gmod(); tl.fromTo(g, { autoAlpha: 0 }, { autoAlpha: 1, duration: 0.35 }, t0); tl.to(g, { autoAlpha: 0, duration: 0.35 }, t1 - 0.35);
    const x = o.x == null ? LX : o.x, y = o.y || 846, w = Math.min(1720, text.length * 10.4 + 60);
    svgEl("rect", { x: (o.anchor === "end" ? x - w + 30 : x - 30), y: y - 25, width: w, height: 36, rx: 18, class: "credit-band" }, g);
    T(g, x, y, text, "credit-svg", o.anchor || "start"); return g; };
  const inShort = (id, t1) => tag(scene(at(id, -0.2), t1, "cut"), "In short", "", LX, 112, at(id, -0.1), null, { cls: "soft short", w: 300 });
  const plated = (html, cls) => (/\bplate\b/.test(cls || "") ? '<span class="pl">' + html + "</span>" : html);
  const lastAnchor = () => D3.anchors[D3.anchors.length - 1];
  // a label on a studio point, centred over it (w wide) unless dx says otherwise; "up" grows it upward from its point
  const lab3 = (html, x, y, z, t0, t1, cls, o) => { o = o || {}; const w = o.w || 160;
    return label3d("studio", plated(html, cls), { x, y, z, dx: o.dx == null ? -w / 2 : o.dx, dy: o.dy == null ? -40 : o.dy }, t0, t1, { cls: "s3 " + (cls || ""), w }); };
  // a label pinned to a place on the relief
  const place = (html, lon, lat, t0, t1, o) => { o = o || {}; const w = o.w || 320;
    return label3d("relief", plated(html, o.cls), { lon, lat, alt: o.alt == null ? 0.004 : o.alt, dx: o.dx == null ? 18 : o.dx, dy: o.dy == null ? -18 : o.dy }, t0, t1, { cls: "place " + (o.cls || ""), w }); };

  // ═════════════ the studio ═════════════
  const studioOn = (t0, cam0, fin) => { tl.set(U, Object.assign({ tx: 0, ty: 1, tz: 0, dist: 20, az: 0, el: 12, fov: 30, shiftX: 0, shiftY: 0 }, cam0), Math.max(0, t0 - 0.05));
    tl.fromTo(U, { on: 0 }, { on: 1, duration: fin || 0.7, ease: "sine.out", immediateRender: false }, t0); };
  const studioOff = (t, d) => tl.to(U, { on: 0, duration: d || 0.6, ease: "sine.in" }, t - (d || 0.6));
  const camU = (t, d, cam, ease) => tl.to(U, Object.assign({}, cam, { duration: Math.max(0.3, d), ease: ease || "sine.inOut" }), t);
  const model = (name, o, t0, t1) => addU(Object.assign({ kind: "model", name, on: 0, drop: 2 }, o), t0, t1);
  const growIn = (it, t, d) => tl.to(it, { on: 1, duration: d || 0.7, ease: "back.out(1.4)" }, t);
  const sinkOut = (it, t, d) => tl.to(it, { on: 0, duration: d || 0.5, ease: "power2.in" }, t);
  const board = (lines, o, t, t1) => { const it = addU(Object.assign({ kind: "plaque", lines, x: 0, y: 1, z: 0, w: 3, h: 1, rot: 0, tilt: 0, roll: 0, on: 0, drop: 2.2, bg: "#0E1A24", fg: "#7FE9FF" }, o), t - 0.05, t1);
    tl.to(it, { on: 1, duration: 0.55, ease: "power3.out" }, t); return it; };
  // a row of studio columns true to the scale (the GDP builder's cols3): C.rise(i, t, d), C.to(i, v, t, d), C.sink(i, t, d)
  const cols3 = (o, t0, t1) => {
    const K = o.K, y0 = o.y0 || 0, X = (i) => o.x + i * o.dx, sty = (i, v) => (typeof o.style === "function" ? o.style(i, v) : o.style), z = o.z || 0, d = o.d || o.w;
    const P = addU({ kind: "bars", x: 0, y: y0, z: 0, bars: o.vals.map((v, i) => ({ x: X(i), z, w: o.w, d, h: 0.001, style: sty(i, v), grow: 0, laser: !!o.laser, zap: 0 })) }, t0, t1);
    const C = { P, X, y0, K, v: o.vals.map(() => 0),
      to(i, v, t, dd, ease) { tl.to(P.bars[i], { h: Math.max(0.001, v * K), duration: dd, ease: ease || "power2.out" }, t); C.v[i] = v; return C; },
      rise(i, t, dd) { tl.set(P.bars[i], { grow: 1 }, t); if (o.laser) zap3(P.bars[i], t, dd || 0.8); return C.to(i, o.vals[i], t, dd || 0.8); },
      sink(i, t, dd) { tl.to(P.bars[i], { grow: 0, duration: dd || 0.5, ease: "power2.in" }, t); return C; },
      top: (i) => y0 + Math.max(0, C.v[i]) * K };
    return C; };
  // one box anywhere (an axis-x bar: from x to x+len, y to y+t, centred on z, d deep): the kit's bars stand on their item's floor,
  // so every raised part of the things below is one of these
  const bx = (x, y, z, len, t, d, style, o) => Object.assign({ axis: "x", x, y, z, h: len, t, d, style, grow: 0 }, o || {});
  const block3 = (x, y, z, w, d, h, style, t0, t1, o) => addU({ kind: "bars", x, y, z, rot: (o && o.rot) || 0, bars: [{ x: 0, z: 0, w, d, h, style, grow: 0, laser: !!(o && o.laser), zap: 0 }] }, t0, t1);
  // a soft spot of light at a point (a lit window, a lamp, a glow): k 0..1
  // (its brightness is "on", 0..1: the kit's lights item switches each point at k, so k stays 1)
  const spot = (x, y, z, t0, t1, o) => { o = o || {}; return addU({ kind: "lights", n: 1, w: 0, d: 0, x, y, z, size: o.size || 1.5, color: o.color || 0xffd9a0, k: 1, t: 0, on: 0, seed: o.seed || 3 }, t0, t1); };
  // a flow of beads along a path, its time running from tOn (so the beads move), on from tOn, off at tOff
  const beads = (pts, color, tOn, tOff, o) => { o = o || {};
    const it = addU({ kind: "flow", pts, color, bead: o.bead, n: o.n || 12, speed: o.speed || 0.42, t: 0, on: 0 }, tOn - 0.1, tOff + 0.6);
    tl.fromTo(it, { t: 0 }, { t: tOff + 0.6 - tOn, duration: tOff + 0.6 - tOn, ease: "none", immediateRender: false }, tOn - 0.05);
    tl.to(it, { on: 1, duration: 0.5 }, tOn); tl.to(it, { on: 0, duration: 0.5 }, tOff); return it; };
  const clock = (it, t0, t1) => tl.fromTo(it, { t: 0 }, { t: t1 - t0, duration: t1 - t0, ease: "none", immediateRender: false }, t0);
  // a soft light that hides the moment one world (or one view) gives way to another (a glow, never a flash)
  const veilLight = (t, o) => { o = o || {}; const v = el("div", "worldveil " + (o.cls || ""), $("#left"));
    tl.set(v, { autoAlpha: 0 }, 0); tl.to(v, { autoAlpha: o.k || 0.85, duration: o.in || 0.28, ease: "power1.in" }, t - (o.in || 0.28)); tl.to(v, { autoAlpha: 0, duration: o.out || 0.45, ease: "power1.out" }, t); return v; };

  // ═════════════ the search box of the opening; the questions back in it for the promise (the GDP and forest remakes') ═════════════
  const curly = (s) => s.replace(/'/g, "’");
  const LENS = (stroke) => '<svg viewBox="0 0 24 24" fill="none" stroke="' + stroke + '" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="11" cy="11" r="7"/><path d="M20 20l-3.5-3.5"/></svg>';
  const blink = (e, t0, t1) => { for (let t = t0, v = 1; t < t1 - 0.05; t += 0.53, v = 1 - v) tl.set(e, { opacity: v }, t); };
  const sayIt = (id) => curly(V.L[id].words.map((w) => w[0]).join(" "));
  function searchAsk(parent, ids, o) {
    const k = (o.size || 42) / 42, u = (n) => n * k, tOut = o.out;
    ids.forEach((id) => V.nosub(id));
    const b = box(parent, "sask", "", o.x, o.y, o.w);
    b.style.setProperty("--k", k.toFixed(4));
    el("div", "sask-lab", b, "<i></i><span>" + (o.label || "") + "</span>");
    const bar = el("div", "sask-bar", b, LENS("#9fdbe8")), q = el("div", "sask-q", bar);
    const tIn = Math.max(0, at(ids[0]) - 0.7);
    tl.fromTo(b, { autoAlpha: 0, y: u(18) }, { autoAlpha: 1, y: 0, duration: 0.5, ease: "power3.out" }, tIn);
    const chars = [], ws = V.L[ids[0]].words;
    ws.forEach((w, j) => { const s = curly(w[0]), d = Math.max(0.12, w[2] - w[1]);
      [...s].forEach((ch, i) => chars.push([ch, w[1] + (d * i) / s.length])); if (j < ws.length - 1) chars.push([" ", w[2]]); });
    chars.forEach(([ch, t]) => { const sp = el("span", "", q); sp.textContent = ch; sp.style.display = "none"; tl.set(sp, { display: "inline" }, t); });
    const caret = el("i", "sask-caret", q), tA = chars[0][1], tZ = chars[chars.length - 1][1] + 0.1;
    blink(caret, tIn, tA); tl.set(caret, { opacity: 1 }, tA); blink(caret, tZ + 0.45, tOut);
    const panel = el("div", "sask-panel", b), hl = el("div", "sask-hl", panel), RH = u(102), PAD = u(15), H = (n) => u(3) + 2 * PAD + n * RH;
    ids.slice(1).forEach((id, i) => {
      const r = el("div", "sask-row", panel, LENS("#7d93a8") + "<span></span>");
      r.lastChild.textContent = sayIt(id); r.style.top = (PAD + i * RH).toFixed(2) + "px";
      const t = at(id, -0.12);
      if (i === 0) { gsap.set(panel, { height: H(1) }); tl.fromTo(panel, { autoAlpha: 0, y: -u(10) }, { autoAlpha: 1, y: 0, duration: 0.35, ease: "power2.out" }, t - 0.05); }
      else tl.to(panel, { height: H(i + 1), duration: 0.35, ease: "power2.out" }, t);
      tl.fromTo(r, { autoAlpha: 0, y: -u(14) }, { autoAlpha: 1, y: 0, duration: 0.4, ease: "power2.out" }, t);
      if (i === 0) tl.fromTo(hl, { autoAlpha: 0 }, { autoAlpha: 1, duration: 0.25 }, t + 0.05);
      else tl.to(hl, { y: i * RH, duration: 0.3, ease: "power2.inOut" }, t);
    });
    tl.to(hl, { autoAlpha: 0, duration: 0.3 }, end(ids[ids.length - 1], 0.1));
    tl.to(b, { autoAlpha: 0, y: -u(24), duration: 0.45, ease: "power2.in" }, tOut - 0.45);
    return b;
  }
  const TICK = '<svg class="sask-tick" viewBox="0 0 24 24" fill="none" aria-hidden="true"><circle cx="12" cy="12" r="8" stroke="#9fdbe8" stroke-width="2"/><circle cx="12" cy="12" r="3.6" fill="#9fdbe8"/></svg>';
  function recapAsk(parent, ids, o) {
    const k = (o.size || 30) / 42, u = (n) => n * k;
    const b = box(parent, "sask recap", "", o.x, o.y, o.w);
    b.style.setProperty("--k", k.toFixed(4));
    el("div", "sask-lab", b, "<i></i><span>" + (o.label || "") + "</span>");
    el("div", "sask-q", el("div", "sask-bar", b, LENS("#9fdbe8"))).textContent = sayIt(ids[0]);
    const panel = el("div", "sask-panel", b), RH = u(102), PAD = u(15);
    panel.style.height = (u(3) + 2 * PAD + (ids.length - 1) * RH).toFixed(1) + "px";
    ids.slice(1).forEach((id, i) => { const r = el("div", "sask-row", panel, LENS("#7d93a8") + "<span></span>"); r.lastChild.textContent = sayIt(id); r.style.top = (PAD + i * RH).toFixed(2) + "px";
      tl.fromTo(r, { autoAlpha: 0, x: -u(20) }, { autoAlpha: 1, x: 0, duration: 0.35, ease: "power2.out" }, o.t + 0.25 + i * 0.18); });
    const ticks = [b.querySelector(".sask-bar"), ...panel.querySelectorAll(".sask-row")].map((row) => { const tk = el("span", "sask-tk", row, TICK); tl.set(tk, { autoAlpha: 0 }, 0); return tk; });
    (o.ticks || []).forEach((t, i) => { if (ticks[i]) tl.fromTo(ticks[i], { autoAlpha: 0, scale: 0.4 }, { autoAlpha: 1, scale: 1, duration: 0.3, ease: "back.out(2.2)", immediateRender: false }, t); });
    tl.fromTo(b, { autoAlpha: 0, y: u(18) }, { autoAlpha: 1, y: 0, duration: 0.5, ease: "power3.out" }, o.t);
    tl.to(b, { autoAlpha: 0, y: -u(20), duration: 0.45, ease: "power2.in" }, o.out - 0.45);
    return b;
  }

  // ═════════════ the map: Greater Jakarta in 3D relief (its own region: region/region.json) ═════════════
  // The thirteen units are D.map's shapes (codes: BPS's names); hot = warm highlight, borders = faint outlines, litOrder/litN = lit
  // in cyan one by one, heat = each its own colour. Arcs (the flows) and markers (pins) are made once, in fixed places in their
  // lists. Before dawn: night high, the lights are where people live (pop-glow.png as the relief's night texture).
  const DAWNR = { night: 0.78, lightsK: 1.0, sweepLon: 200, dim: 0, glow: 0, lift: 0, exag: 3.2, borders: 0, hotK: 0, hotLift: 0, litK: 0, lowK: 0, fog: 0.42, lightsMix: 1 };
  const UN = Object.fromEntries(D.units.map((u) => [u.code, u]));
  const ARCS = [], arcix = {};
  const arc = (key, lon0, lat0, lon1, lat1, o) => { arcix[key] = ARCS.length; ARCS.push(Object.assign({ lon0, lat0, lon1, lat1, lift: 0.03, r: 0.004, k: 0, color: 0x9fe9ff }, o || {})); return ARCS[arcix[key]]; };
  const MKS = [], mk = (lon, lat, o) => { MKS.push(Object.assign({ lon, lat, on: 0, h: 0.12, size: 1, pulse: 0 }, o || {})); return MKS[MKS.length - 1]; };
  const RINGS = [], ring = (lon, lat, km, o) => { RINGS.push(Object.assign({ lon, lat, km, k: 0, color: 0x9fe9ff }, o || {})); return RINGS[RINGS.length - 1]; };
  const SPK = { pts: [], n: 0, fallN: 12, h: 0.02, size: 0.022, color: 0xbff4ff, k: 0 };
  // (hot starts as a placeholder, not empty: the kit draws the map's shapes only when the set changes from its last drawing,
  // which starts empty, so an empty set would leave the outlines and the land mask undrawn)
  Object.assign(RL, DAWNR, { on: 0, camLon: 106.84, camLat: -7.1, camAlt: 0.6, tgtLon: 106.84, tgtLat: -6.3, tgtAlt: 0, fov: 34, shiftX: 0, shiftY: 0,
    map: D.map, hot: ["-"], litOrder: [], litN: 0, columns: [], rings: RINGS, arcs: ARCS, markers: MKS, sparks: SPK });
  const reliefOn = (t0, cfg, fin) => { tl.set(RL, Object.assign({}, DAWNR, cfg), Math.max(0, t0 - 0.05));
    tl.fromTo(RL, { on: 0 }, { on: 1, duration: fin || 0.8, ease: "sine.out", immediateRender: false }, t0); };
  const reliefOff = (t, d) => tl.to(RL, { on: 0, duration: d || 0.6, ease: "sine.in" }, t - (d || 0.6));
  const camR = (t, d, cam, ease) => tl.to(RL, Object.assign({}, cam, { duration: Math.max(0.3, d), ease: ease || "sine.inOut" }), t);
  // the thirteen names on the map, quiet (each on the point where its people live); the five of Jakarta smaller
  // (where two names would meet, one stands a little off its point: Tangerang regency west of Tangerang city, Bekasi regency east)
  const NAMEOFF = { Tangerang: [-0.1, 0.02], Bekasi: [0.06, 0], "Kota Bekasi": [0.05, 0.005], "Jakarta Utara": [0, 0.035], "Jakarta Barat": [-0.035, 0.0],
    "Jakarta Pusat": [0.005, 0.0], "Jakarta Timur": [-0.015, -0.012], "Jakarta Selatan": [0.0, -0.025], "Kota Tangerang Selatan": [-0.035, 0.0],
    Bogor: [-0.12, -0.05] };
  const unitName = (code, t0, t1, o) => { o = o || {}; const u = UN[code], off = NAMEOFF[code] || [0, 0];
    return place(o.html || u.say, u.lon + off[0] + (o.dlon || 0), u.lat + off[1] + (o.dlat || 0), t0, t1, { cls: "unit nodot " + (u.jakarta ? "jkt " : "") + (o.cls || ""), w: o.w || 220, dx: o.dx == null ? -110 : o.dx, dy: o.dy == null ? -14 : o.dy }); };

  // ═════════════ an analogue clock with a digital time and a ring (the morning: commute.1 and commute.3) ═════════════
  // K.set(h, m, t) jumps; K.run(h0, h1, t, d) runs the hands; K.ring(frac, t, d) fills the ring round the face
  const clockFace = (parent, x, y, r, t0, t1) => {
    const g = svgEl("g", { transform: `translate(${x},${y})` }, parent);
    svgEl("circle", { cx: 0, cy: 0, r: r + 14, class: "clk-track" }, g);
    const arcR = r + 14, C = 2 * Math.PI * arcR;
    const ringP = svgEl("circle", { cx: 0, cy: 0, r: arcR, class: "clk-ring", "stroke-dasharray": `0 ${C.toFixed(1)}`, transform: "rotate(-90)" }, g);
    svgEl("circle", { cx: 0, cy: 0, r, class: "clk-face" }, g);
    for (let i = 0; i < 12; i++) { const a = (i / 12) * 2 * Math.PI; svgEl("line", { x1: Math.sin(a) * (r - 10), y1: -Math.cos(a) * (r - 10), x2: Math.sin(a) * (r - 3), y2: -Math.cos(a) * (r - 3), class: "clk-tick" }, g); }
    const hh = svgEl("line", { x1: 0, y1: 6, x2: 0, y2: -r * 0.52, class: "clk-h" }, g), mm = svgEl("line", { x1: 0, y1: 8, x2: 0, y2: -r * 0.8, class: "clk-m" }, g);
    svgEl("circle", { cx: 0, cy: 0, r: 5, class: "clk-hub" }, g);
    V.origin(hh, "0 0"); V.origin(mm, "0 0");
    const K = { g, ringP, C,
      set(h, m, t) { tl.set(hh, { rotation: ((h % 12) + m / 60) * 30 }, t); tl.set(mm, { rotation: m * 6 }, t); return K; },
      run(h0, h1, t, d) { tl.fromTo(hh, { rotation: (h0 % 12) * 30 }, { rotation: (h0 % 12) * 30 + (h1 - h0) * 30, duration: d, ease: "none", immediateRender: false }, t);
        tl.fromTo(mm, { rotation: 0 }, { rotation: (h1 - h0) * 360, duration: d, ease: "none", immediateRender: false }, t); return K; },
      ring(f, t, d) { tl.to(ringP, { attr: { "stroke-dasharray": `${(C * f).toFixed(1)} ${C.toFixed(1)}` }, duration: d || 0.6, ease: "power2.out" }, t); return K; } };
    return K; };

  // ═════════════ THE ROAD: the shared world of the studio ═════════════
  // x runs west (the houses) to east (the towers); z runs north (-) to south (+); the camera usually stands south (az near 0).
  // THE HUNDRED: five rows of twenty houses (the kit's village, one item a row, so the lanes between the rows stay clear), each row
  // facing south onto its lane; a vehicle at every door. The highway: ten lanes from x 0 to the towers; under its gantry the
  // hundred form up in ten rows of ten. South of the highway: a bus lane, the rail line, the station of six bays; beyond the
  // station, east, the staircase of light (chapter 4).
  const HN = 100, HROWS = 5, HCOLS = 20, HGAPX = 1.3, HGAPZ = 2.3, HX = -14.4, HZ0 = -4.6;
  const rowZ = (r) => HZ0 + r * HGAPZ;
  const villageRow = (r) => { const n = HCOLS, cols = HCOLS, gap = HGAPX, seed = 7 + r * 13; let sd = seed >>> 0;
    const rr = () => ((sd = (sd * 1664525 + 1013904223) >>> 0) / 4294967296), out = [];
    for (let i = 0; i < n; i++) { const c = i % cols;
      const w = 0.95 + rr() * 0.4, h = 0.72 + rr() * 0.22, d = 0.85 + rr() * 0.3, rot = (rr() - 0.5) * 0.35;
      const x = (c - (cols - 1) / 2) * gap + (rr() - 0.5) * gap * 0.35, z = (rr() - 0.5) * gap * 0.35;
      rr(); if (rr() < 0.3) rr(); else rr(); rr();
      const turn = (lx, ly, lz) => [HX + x + lx * Math.cos(rot) + lz * Math.sin(rot), ly, rowZ(r) + z - lx * Math.sin(rot) + lz * Math.cos(rot)];
      out.push({ i: r * HCOLS + c, r, c, x: HX + x, z: rowZ(r) + z, w, h, d, rot, win: turn(-w * 0.18, h * 0.48, d / 2 + 0.05), door: turn(w * 0.22, 0.02, d / 2 + 0.36) }); }
    return { seed, houses: out }; };
  const ROWS = Array.from({ length: HROWS }, (_, r) => villageRow(r));
  const HOUSES = ROWS.flatMap((R) => R.houses);
  const VROWS = ROWS.map((R, r) => addU({ kind: "village", n: HCOLS, cols: HCOLS, gap: HGAPX, x: HX, z: rowZ(r), seed: R.seed, lit: 0, t: 0 }, 0, TOTAL));
  VROWS.forEach((it) => clock(it, 0, TOTAL));
  const laneZ = (r) => rowZ(r) + 1.15;
  // the highway: ten lanes (five roads of two), from x HW0 to HW1; the hundred's slots: ten rows (along x) of ten lanes (along z)
  const HW0 = -1.0, HW1 = 46, LANE = 1.0, NL = 10, laneC = (j) => (j - (NL - 1) / 2) * LANE;
  const ROADS = [0, 1, 2, 3, 4].map((k) => model("road", { x: (HW0 + HW1) / 2, z: laneC(2 * k) + LANE / 2, len: HW1 - HW0, w: 2 * LANE, on: 1, drop: 0, roll: 0 }, 0, TOTAL));
  const SLOTX0 = 1.6, SLOTDX = 1.15, slotX = (c) => SLOTX0 + c * SLOTDX;      // formation: column c (0 at the front, east) .. slot
  // south of the highway: the rail line (from x RAIL0 east) and, west of it, the busway that serves the station's first bay
  const RAILZ = 7.3, BUSZ = RAILZ, RAIL0 = 2.3;
  addU({ kind: "bars", x: 0, y: 0, z: 0, bars: [bx(-9, 0, RAILZ, RAIL0 + 9, 0.014, 1.05, "dim", { grow: 1 }),
    bx(-9, 0.014, RAILZ - 0.5, RAIL0 + 9, 0.01, 0.04, "rkSteel", { grow: 1 }), bx(-9, 0.014, RAILZ + 0.5, RAIL0 + 9, 0.01, 0.04, "rkSteel", { grow: 1 }),
    bx(RAIL0, 0, RAILZ, HW1 - RAIL0, 0.05, 0.9, "dim", { grow: 1 }), bx(RAIL0, 0.05, RAILZ - 0.3, HW1 - RAIL0, 0.04, 0.05, "steelLit", { grow: 1 }),
    bx(RAIL0, 0.05, RAILZ + 0.3, HW1 - RAIL0, 0.04, 0.05, "steelLit", { grow: 1 })] }, 0, TOTAL);

  // ── vehicles from boxes (no rider, no driver; lights on). Each is one bars item at (x, z), nose to +x; o.s scales it ──
  const STY = { amber: "rkAmber", teal: "cyan", grey: "steelLit" };
  const VEH = {
    moto: (c, s) => [bx(-0.3 * s, 0, -0.03 * s, 0.2 * s, 0.2 * s, 0.07 * s, "dim"), bx(0.14 * s, 0, -0.03 * s, 0.2 * s, 0.2 * s, 0.07 * s, "dim"),
      bx(-0.22 * s, 0.1 * s, 0, 0.46 * s, 0.13 * s, 0.13 * s, c), bx(-0.2 * s, 0.23 * s, 0, 0.24 * s, 0.05 * s, 0.11 * s, "dim"),
      bx(0.22 * s, 0.2 * s, 0, 0.06 * s, 0.07 * s, 0.07 * s, "rkSteel")],
    ojek: (c, s) => [...VEH.moto(c, s), bx(-0.1 * s, 0.3 * s, 0, 0.05 * s, 0.17 * s, 0.05 * s, "rkSteel")],
    car: (c, s) => [bx(-0.31 * s, 0, 0, 0.16 * s, 0.15 * s, 0.44 * s, "dim"), bx(0.17 * s, 0, 0, 0.16 * s, 0.15 * s, 0.44 * s, "dim"),
      bx(-0.42 * s, 0.07 * s, 0, 0.84 * s, 0.17 * s, 0.4 * s, c), bx(-0.24 * s, 0.24 * s, 0, 0.42 * s, 0.14 * s, 0.36 * s, c),
      bx(0.42 * s, 0.11 * s, 0, 0.03 * s, 0.06 * s, 0.34 * s, "rkSteel")],
    bus: (c, s) => [bx(-0.42 * s, 0, 0, 0.16 * s, 0.14 * s, 0.46 * s, "dim"), bx(0.26 * s, 0, 0, 0.16 * s, 0.14 * s, 0.46 * s, "dim"),
      bx(-0.5 * s, 0.07 * s, 0, 1.0 * s, 0.44 * s, 0.42 * s, c), bx(-0.46 * s, 0.32 * s, 0, 0.92 * s, 0.12 * s, 0.43 * s, "dim"),
      bx(0.5 * s, 0.12 * s, 0, 0.03 * s, 0.07 * s, 0.34 * s, "rkSteel")],
    bike: (c, s) => [bx(-0.3 * s, 0, 0, 0.2 * s, 0.2 * s, 0.03 * s, c), bx(0.12 * s, 0, 0, 0.2 * s, 0.2 * s, 0.03 * s, c),
      bx(-0.2 * s, 0.17 * s, 0, 0.42 * s, 0.03 * s, 0.03 * s, c), bx(0.1 * s, 0.2 * s, 0, 0.03 * s, 0.14 * s, 0.03 * s, c)],
  };
  const veh = (kind, col, x, z, t0, t1, o) => { o = o || {}; const s = o.s || 1;
    return addU({ kind: "bars", x, y: 0, z, rot: o.rot || 0, bars: VEH[kind](STY[col] || col, s) }, t0, t1); };
  const vOn = (v, t, d) => tl.to(v.bars, { grow: 1, duration: d || 0.35, ease: "back.out(1.6)", stagger: 0.02 }, t);
  const vOff = (v, t, d) => tl.to(v.bars, { grow: 0, duration: d || 0.3, ease: "power2.in" }, t);
  const vSet = (v, t) => tl.set(v.bars, { grow: 1 }, t);
  // a train of n cars on the rail line (or anywhere), nose to +x; o.pant: a pantograph on each car (the KRL)
  const train = (x, z, n, col, t0, t1, o) => { o = o || {}; const L = o.len || 2.1, g = 0.12, bars = [];
    for (let i = 0; i < n; i++) { const x0 = -i * (L + g);
      bars.push(bx(x0 - L, 0.08, 0, L, 0.62, 0.62, col), bx(x0 - L + 0.12, 0.4, 0, L - 0.24, 0.16, 0.63, "dim"));
      if (o.pant) bars.push(bx(x0 - L * 0.6, 0.7, 0, 0.5, 0.06, 0.36, "steelLit"), bx(x0 - L * 0.4, 0.76, 0, 0.06, 0.18, 0.06, "steelLit")); }
    bars.push(bx(0, 0.2, 0, 0.03, 0.12, 0.4, "rkSteel"));
    return addU({ kind: "bars", x, y: 0, z, rot: o.rot || 0, bars }, t0, t1); };

  // ── THE HUNDRED's vehicles: 79 own (amber: motorbikes and cars, in 2019's proportion between them), 20 public (teal: buses,
  //    ojek with an app pin, taxis), 1 walking or cycling (grey). Which house is which is seeded, spread through the rows; the
  //    formation is sorted by colour, so its ten rows can be counted (79 amber, 20 teal, 1 grey). Mix inside each colour is
  //    illustration (the 2023 survey has only the three groups): no label counts it ──
  const N_OWN = Math.round(F("private_pct")), N_PUB = Math.round(F("public_pct")), N_OTH = HN - N_OWN - N_PUB;
  if (N_OWN !== 79 || N_PUB !== 20 || N_OTH !== 1) throw new Error("the hundred no longer splits 79 / 20 / 1");
  const N_CAR = Math.round(N_OWN * F("car_2019_pct") / (F("car_2019_pct") + F("moto_2019_pct")));
  const rng = V.rng(31), order = Array.from({ length: HN }, (_, i) => i);
  for (let i = HN - 1; i > 0; i--) { const j = Math.floor(rng() * (i + 1)); [order[i], order[j]] = [order[j], order[i]]; }
  const COLOF = {}; order.forEach((h, k) => { COLOF[h] = k < N_OWN ? "amber" : k < N_OWN + N_PUB ? "teal" : "grey"; });
  const PUBK = ["bus", "ojek", "bus", "car", "ojek", "bus", "ojek", "bus", "car", "ojek", "bus", "ojek", "bus", "ojek", "bus", "ojek", "bus", "ojek", "bus", "ojek"];
  let nOwn = 0, nPub = 0;
  const HUN = HOUSES.map((H) => { const col = COLOF[H.i]; let kind;
    if (col === "amber") kind = (nOwn++ % Math.round(N_OWN / N_CAR)) === 3 ? "car" : "moto";
    else if (col === "teal") kind = PUBK[nPub++ % PUBK.length]; else kind = "bike";
    return { H, col, kind }; });
  // formation slots: sorted amber, teal, grey; slot s at row (lane) s % 10, column floor(s / 10) from the front (east)
  const byCol = ["amber", "teal", "grey"].flatMap((c) => HUN.filter((v) => v.col === c).sort((a, b) => a.H.r - b.H.r || b.H.c - a.H.c));
  byCol.forEach((v, s) => { v.slot = s; v.sx = slotX(9 - Math.floor(s / NL)); v.sz = laneC(s % NL); });
  HUN.forEach((v) => { v.it = veh(v.kind, v.col, v.H.door[0], v.H.door[2], 0, TOTAL); });
  // a vehicle's drive from its door: down its lane to the highway's start, then into its slot (two straight legs, eased)
  const EXITX = HW0 - 0.6;
  const leave = (v, t, d) => { const z1 = laneZ(v.H.r), d1 = d * 0.62, d2 = d - d1;
    tl.to(v.it, { z: z1, duration: 0.25, ease: "sine.inOut" }, t);
    tl.to(v.it, { x: EXITX, duration: d1, ease: "power1.in" }, t + 0.2);
    tl.to(v.it, { x: v.sx, z: v.sz, duration: d2, ease: "power2.out" }, t + 0.2 + d1); };
  const home = (v, t) => tl.set(v.it, { x: v.H.door[0], z: v.H.door[2] }, t);
  const inSlot = (v, t) => tl.set(v.it, { x: v.sx, z: v.sz }, t);

  // ── THE GANTRY of five lamps over the highway at x GX: two posts and a beam across the lanes; the lamps hang from the beam,
  //    facing west (the camera finds them from the houses' end, looking east). Lamp i: dark, lit teal / amber / half teal; the
  //    speed and cost lamps carry a frosted ring ("rough") from their In short on ──
  // (seen from the south-east, az near 60: the first lamp, riders, on the left, so it stands at +z)
  const GX = 15.6, GH = 4.3, GZ = [4.4, 2.2, 0, -2.2, -4.4];
  const GANTRY = addU({ kind: "bars", x: 0, y: 0, z: 0, bars: [
    { x: GX, z: -6.2, w: 0.32, d: 0.32, h: GH + 0.5, style: "steelLit", grow: 1 }, { x: GX, z: 6.2, w: 0.32, d: 0.32, h: GH + 0.5, style: "steelLit", grow: 1 },
    bx(GX - 0.18, GH + 0.25, 0, 0.36, 0.4, 12.8, "slate", { grow: 1 })] }, 0, TOTAL);
  const LAMPN = ["riders", "share of trips", "a stop within a walk", "speed", "cost"];
  const LAMP = GZ.map((z, i) => { const it = addU({ kind: "bars", x: GX, y: GH - 0.55, z, bars: [
      bx(-0.3, 0.55, 0, 0.6, 0.25, 0.08, "steelLit", { grow: 1 }),                       // its hanger
      bx(-0.36, 0, -0.36, 0.72, 0.62, 0.72, "slate", { grow: 1 }), bx(-0.36, 0, 0.36, 0.72, 0.62, 0.72, "slate", { grow: 1 }),   // its two halves (slate: dark, still seen)
    ] }, 0, TOTAL);
    const G = spot(GX + 0.45, GH - 0.25, z + 0.3, 0, TOTAL, { size: 3.2, color: 0x35c6e0, seed: 40 + i });
    const A = spot(GX + 0.45, GH - 0.25, z + 0.3, 0, TOTAL, { size: 3.2, color: 0xffb547, seed: 50 + i });
    return { it, G, A, z, i }; });
  // lamp i lights: "teal" | "amber" | "half" (teal on its left half); flicker(i, t): a short flicker as its chapter begins
  const lampLit = (i, kind, t) => { const L = LAMP[i];
    if (kind === "teal") { tl.set(L.it.bars[1], { style: "cyan" }, t); tl.set(L.it.bars[2], { style: "cyan" }, t); tl.to(L.G, { on: 1, duration: 0.5 }, t); }
    else if (kind === "amber") { tl.set(L.it.bars[1], { style: "rkAmber" }, t); tl.set(L.it.bars[2], { style: "rkAmber" }, t); tl.to(L.A, { on: 1, duration: 0.5 }, t); }
    else { tl.set(L.it.bars[1], { style: "cyan" }, t); tl.to(L.G, { on: 0.6, duration: 0.5 }, t); }
    return L; };
  const lampFlicker = (i, t, kind) => { const L = LAMP[i], G = kind === "amber" ? L.A : L.G;
    [[0, 0.7], [0.12, 0.1], [0.24, 0.8], [0.4, 0.15], [0.6, 0.5], [0.8, 0]].forEach(([dt, v]) => tl.to(G, { on: v, duration: 0.1, ease: "none" }, t + dt)); };
  const lampName = (i, t0, t1, o) => lab3(LAMPN[i], GX + 0.3, GH - 0.62, GZ[i], t0, t1, "nm lamp " + ((o && o.cls) || ""), { w: 200, dy: 8 });
  // the camera on the gantry: from the south-east, its five lamps left to right, the road and the hundred beyond
  const CAMG = { tx: GX, ty: GH - 1.4, tz: 0.2, dist: 15.5, az: 62, el: 9 };

  // ── the towers at the east end (the work end of every trip) ──
  const TOWX = 40, TW = [[0, -3.6, 1.6, 6.2], [1.9, -2.0, 1.3, 4.6], [-0.4, -0.6, 1.5, 7.4], [2.0, 0.9, 1.4, 5.4], [0.3, 2.6, 1.7, 4.2], [2.4, 3.6, 1.2, 3.4]];
  const TOWERS = addU({ kind: "bars", x: TOWX, y: 0, z: 0, bars: TW.flatMap(([dx, z, w, h]) => [{ x: dx, z, w, d: w, h, style: "slate", grow: 1 },
    ...[0.22, 0.45, 0.68].map((f) => bx(dx - w / 2 - 0.01, h * f, z, w + 0.02, 0.06, w + 0.02, "rkSteel", { grow: 1 }))]) }, 0, TOTAL);

  // ── THE STATION: a long platform south of the rail line, six bays along it, each with a gate ──
  const STX0 = 0.6, STDX = 3.4, STZ = 9.2, bayX = (i) => STX0 + i * STDX;
  const SYS = ["krl", "transjakarta", "mrt", "lrt_jakarta", "lrt_jabodebek", "airport_train"];
  const STN = addU({ kind: "bars", x: 0, y: 0, z: 0, bars: [bx(STX0 - STDX / 2 - 0.2, 0, STZ, 6 * STDX + 0.4, 0.22, 2.0, "slate"),
    ...SYS.map((_, i) => bx(bayX(i) - STDX / 2 + 0.12, 0.22, STZ - 1.0, STDX - 0.24, 0.03, 0.06, "rkSteel")),             // each bay's edge line
    ...SYS.map((_, i) => bx(bayX(i) + 0.55, 0.22, STZ + 0.35, 0.08, 0.5, 0.5, "steelLit")),               // gate posts
    ...SYS.map((_, i) => bx(bayX(i) - 0.63, 0.22, STZ + 0.35, 0.08, 0.5, 0.5, "steelLit")),
    ] }, 0, TOTAL);
  const GATE = SYS.map((_, i) => addU({ kind: "bars", x: bayX(i), y: 0.22, z: STZ + 0.35, bars: [bx(-0.55, 0.22, 0, 1.1, 0.05, 0.05, "rkSteel"), bx(-0.55, 0.35, 0, 1.1, 0.05, 0.05, "rkSteel")] }, 0, TOTAL));
  const stationOn = (t, d) => { tl.to(STN.bars, { grow: 1, duration: d || 0.6, ease: "power2.out", stagger: 0.01 }, t); tl.to(GATE.flatMap((g) => g.bars), { grow: 1, duration: 0.4, stagger: 0.02 }, t + 0.3); };
  const stationOff = (t, d) => { tl.to(STN.bars.concat(GATE.flatMap((g) => g.bars)), { grow: 0, duration: d || 0.5, ease: "power2.in" }, t); };

  // ── THE STAIRCASE of light (chapter 4, glimpsed in hook.7 and riders.7): ten yearly steps from 2019 to 2029 rising to the
  //    master plan's 60% (equal steps from Jakarta's 2019 share), to scale: KS units a percentage point ──
  const KS = 0.085, SX0 = 23.5, SDX = 1.25, SZ = 11.5, STEPS = Array.from({ length: 11 }, (_, i) => F("share_2019") + (F("target_pct") - F("share_2019")) * i / 10);
  const STAIR = addU({ kind: "bars", x: 0, y: 0, z: 0, bars: STEPS.map((v, i) => bx(SX0 + i * SDX, 0, SZ, SDX - 0.04, v * KS, i === 10 ? 3.2 : 2.2, i === 10 ? "rkSteel" : "blue", { laser: false })) }, 0, TOTAL);
  const stairsUp = (t, d) => tl.to(STAIR.bars, { grow: 1, duration: 0.5, ease: "power2.out", stagger: (d || 1.4) / 11 }, t);
  const stairsDown = (t) => tl.to(STAIR.bars, { grow: 0, duration: 0.4, ease: "power2.in" }, t);
  const STAIRTOP = [SX0 + 10 * SDX + SDX / 2, STEPS[10] * KS, SZ];

  // ── the sky over the towers: a veil of gas and a drift of fine motes (the air; glimpsed in hook.9) ──
  const VEIL = addU({ kind: "gas", mode: "field", color: "grey", n: 650, x: TOWX + 1, z: 0, box: [20, 8.5, 14], size: 7, t: 0, on: 0, alpha: 0.045, seed: 9 }, 0, TOTAL);
  clock(VEIL, 0, TOTAL);
  const MOTES = [4.2, 6.0].map((y, k) => addU({ kind: "lights", n: 300, w: 14, d: 10, x: TOWX + 1, y, z: 0, size: 0.13, color: 0xc9d1dc, k: 1, t: 0, on: 0, seed: 17 + k }, 0, TOTAL));
  MOTES.forEach((it) => clock(it, 0, TOTAL));

  // ═════════════ 1 · the question ═════════════
  // Greater Jakarta in relief before dawn, its lights where people live coming on from the west; the four questions type into a
  // frosted search box (two lights pull out side by side on one road, a road of tail lights stands still under a clock's hand).
  // The premise: the thirteen tiles outlined and named, lines of light from where people live to where they work or study. The
  // dive to one street, which becomes the road: the hundred houses, the towers, the gantry of five dark lamps, named one by one,
  // "set before measuring". Three glimpses that hold back their key (the station, its gates and a bar past its 2019 outline, the
  // staircase rising into the dark; the hundred setting off, the motorbikes in, a handful of bus and train lights, most lights
  // not moved; a Sunday road, a veil and motes over the skyline, one thinning). The promise: the search box over the map, the
  // five lamps under it, a pin on one tile.
  {
    const tBox = at("hook.5", 0.15);
    const JX = 106.84, JY = -6.30;                                         // where the camera looks: Greater Jakarta's middle
    // (the camera looks a little west of the middle, so the city sits right of the search box and the two roads show)
    reliefOn(0, { camLon: JX - 0.2, camLat: -7.05, camAlt: 0.34, tgtLon: JX - 0.16, tgtLat: -6.22, fov: 34, night: 0.86, lightsK: 0.8, sweepLon: 106.0 }, 1.4);
    camR(0.2, tBox, { camLon: JX - 0.16, camLat: -6.98, camAlt: 0.30, tgtLon: JX - 0.13, tgtLat: -6.24 }, "sine.inOut");
    tl.to(RL, { sweepLon: 108.6, duration: 9.0, ease: "sine.inOut" }, 1.4);           // the first windows light, west to east
    tl.to(RL, { night: 0.8, duration: 6, ease: "sine.inOut" }, 6);
    const mq = scene(0, tBox + 0.4, "cut");
    on(box(mq, "madeline", MADE, LX, 96, 900), 0.5, tBox);
    searchAsk(mq, ["hook.1", "hook.2", "hook.3", "hook.4"], { x: LX, y: 170, w: 1080, size: 34, label: "What people ask", out: tBox });
    // hook.2: on one road into the city, a motorbike's light and a bus's lights pull out side by side
    const tMo = wx("hook.2", "motorbike?", -0.9), D0 = UN["Kota Depok"], S0 = UN["Jakarta Selatan"], BK = UN["Kota Bekasi"], EJ0 = UN["Jakarta Timur"];
    const A2 = arc("h2-moto", BK.lon, BK.lat - 0.005, EJ0.lon, EJ0.lat - 0.005, { lift: 0.008, r: 0.003, color: 0xffb547 });
    const B2 = arc("h2-bus", BK.lon, BK.lat + 0.005, EJ0.lon, EJ0.lat + 0.005, { lift: 0.008, r: 0.0034, color: 0x35c6e0 });
    tl.to(A2, { k: 1, duration: 1.6, ease: "power1.inOut" }, tMo); tl.to(B2, { k: 1, duration: 2.1, ease: "power1.inOut" }, tMo + 0.15);
    tl.to([A2, B2], { k: 0, duration: 0.5 }, at("hook.4", 0.4));
    // hook.4: a road of tail lights into the city, standing still, and a clock's hand sweeping over it
    const tJam = wx("hook.4", "jams", -0.4), B1 = UN["Bekasi"], E1 = UN["Kota Bekasi"];
    const J4 = arc("h4-jam", B1.lon, B1.lat + 0.02, E1.lon + 0.01, E1.lat + 0.01, { lift: 0.006, r: 0.004, color: 0xff9a3c });
    tl.to(J4, { k: 1, duration: 0.6, ease: "power2.out" }, tJam);
    tl.to(J4, { k: 0, duration: 0.5 }, tBox + 0.2);
    const g4 = layer(tJam - 0.1, tBox, "cut"), K4 = clockFace(g4, 1640, 640, 54, tJam, tBox);
    K4.set(5, 0, 0); K4.run(5, 6, tJam + 0.2, 1.8);
    tl.fromTo(K4.g, { opacity: 0 }, { opacity: 1, duration: 0.3 }, tJam);

    // ── hook.5 · the premise: the thirteen tiles outlined and named; on "4.4" lines of light from where people live to where
    //    they work or study, each as wide as the number who make the trip; the camera rises to hold all thirteen ──
    const t5 = at("hook.5"), tCity = wx("hook.5", "cities", -0.2), t44 = wx("hook.5", "4.4", -0.1), t6 = at("hook.6");
    camR(tBox, t44 - tBox, { camLon: JX + 0.02, camLat: -7.24, camAlt: 0.62, tgtLon: JX, tgtLat: -6.40, fov: 34 }, "power2.inOut");
    camR(t44, t6 - t44 + 0.2, { camLon: JX + 0.04, camLat: -7.2, camAlt: 0.72, tgtLon: JX + 0.01, tgtLat: -6.41 }, "sine.inOut");
    tl.to(RL, { borders: 1, duration: 0.8, ease: "power2.out" }, tCity);
    tl.to(RL, { night: 0.6, duration: 3, ease: "sine.inOut" }, t5);
    D.units.forEach((u, i) => unitName(u.code, tCity + 0.05 * i, t6 + 0.4));
    const FLW = D.flows.filter((f) => f.n >= 30000), NMAX = D.flows[0].n;
    FLW.forEach((f, i) => { const d = Math.hypot(f.lon1 - f.lon0, f.lat1 - f.lat0);
      const A = arc("flow-" + i, f.lon0, f.lat0, f.lon1, f.lat1, { lift: d * 0.16, r: 0.0009 + 0.0034 * Math.sqrt(f.n / NMAX), color: i === 0 ? 0x9fe9ff : 0x3aa8c4 });
      tl.to(A, { k: 1, duration: 1.1, ease: "power2.out" }, t44 + 0.25 + i * 0.07);
      tl.to(A, { k: 0, duration: 0.6 }, t6 + 0.2); });
    const m5 = scene(t44 - 0.2, t6 + 0.4, "cut");
    tag(m5, "Commuters, every day", "<b>" + (F("commuters") / 1e6).toFixed(1) + " million</b><em>cross into another city or regency for work or school · BPS, " + F("survey_year") + "</em>",
      LX, 112, t44 + 0.2, t6 + 0.2, { cls: "big plate", w: 560 });
    credit(tCity + 0.3, t6 + 0.2, "Commuters: " + D.credits.bps + " · " + D.credits.map);
    // the widest line: Depok to South Jakarta, named once it is drawn
    place("<small>the largest flow</small>" + F("largest_from") + " to " + F("largest_to"), (FLW[0].lon0 + FLW[0].lon1) / 2, (FLW[0].lat0 + FLW[0].lat1) / 2,
      t44 + 1.6, t6 + 0.2, { cls: "plate tl", w: 300, dx: 60, dy: 20, alt: 0.012 });

    // ── hook.6 · the dive to one street, which becomes the road on the studio floor: the hundred houses, the highway, the towers;
    //    the gantry rises with five dark lamps, each named as it is said; a sealed card under it, "set before measuring" ──
    const tDive = t6 + 0.1, tCut = t6 + 1.45, t7 = at("hook.7", 0.3);
    camR(tDive, tCut - tDive, { camLon: S0.lon + 0.01, camLat: S0.lat - 0.02, camAlt: 0.012, tgtLon: S0.lon + 0.01, tgtLat: S0.lat + 0.0005 }, "power2.in");
    reliefOff(tCut + 0.05, 0.3);
    veilLight(tCut, { k: 0.75, in: 0.3, out: 0.55 });
    studioOn(tCut, { tx: 6, ty: 0, tz: 0.4, dist: 32, az: -6, el: 84, night: 0.45 }, 0.35);
    VROWS.forEach((it) => tl.set(it, { lit: 1 }, tCut));
    HUN.forEach((v) => { home(v, tCut - 0.05); vSet(v.it, tCut - 0.04); });
    const tAny = wx("hook.6", "any:", 0), tRid = wx("hook.6", "riders,", -0.15), tSh = wx("hook.6", "share", -0.1), tWk = wx("hook.6", "walk,", -0.35);
    const tSp = wx("hook.6", "speed", -0.1), tCo = wx("hook.6", "cost.", -0.1);
    camU(tCut + 0.1, tAny - tCut - 0.3, { tx: 9, ty: 1.0, tz: 0.6, dist: 48, az: -26, el: 30 }, "power2.inOut");           // the whole street: houses, gantry, towers
    camU(tAny - 0.15, tCo - tAny + 0.7, CAMG, "sine.inOut");                                                            // the gantry, its lamps left to right
    tl.fromTo([GANTRY].concat(LAMP.map((L) => L.it)), { y: (i) => (i ? GH - 0.55 : 0) - 6 }, { y: (i) => (i ? GH - 0.55 : 0), duration: 1.2, ease: "power3.out", immediateRender: false }, tAny - 0.9);
    [tRid, tSh, tWk, tSp, tCo].forEach((t, i) => lampName(i, t, t7 - 0.35));
    const CARD = board(["SET BEFORE MEASURING"], { x: GX + 0.26, y: GH + 0.27, z: 0, w: 4.6, h: 0.36, depth: 0.06, rot: 90, tilt: 0, bg: "#0E1A24", fg: "#9FE9FF", drop: 0.9 }, tCo + 0.5, t7);
    credit(tCut + 0.6, t7 - 0.25, "The five tests and their wordings: the study's plan, written before any result (October 2026)");
    studioOff(t7, 0.3);
    tl.set(GANTRY, { y: 0 }, t7); LAMP.forEach((L) => tl.set(L.it, { y: GH - 0.55 }, t7));

    // ── hook.7 · the glimpse of chapters 3 and 4: a train and a bus pull into the station; beads of light pass its gates; a lit bar
    //    rises past its glass outline of 2019; on "asks for more" a staircase of light rises behind into the dark, toward a far
    //    platform; the shot leaves before any share is shown ──
    const t8 = at("hook.8", 0.3), tAsk = wx("hook.7", "asks", -0.2), tMore7 = wx("hook.7", "riders", -0.3);
    studioOn(t7 + 0.05, { tx: 6.0, ty: 1.0, tz: 8.6, dist: 17, az: 14, el: 16, night: 0.45 }, 0.32);
    veilLight(t7 + 0.1, { k: 0.4, in: 0.2, out: 0.45 });
    stationOn(t7 - 0.02, 0.01);
    camU(t7 + 0.1, tAsk - t7 - 0.1, { tx: 9.5, ty: 1.2, tz: 8.8, dist: 18, az: 6, el: 15 }, "sine.inOut");
    camU(tAsk, t8 - 0.3 - tAsk, { tx: 26, ty: 2.6, tz: 10.0, dist: 34, az: -8, el: 11 }, "power2.inOut");                     // up and on to the stairs
    const TR7 = train(30, RAILZ, 4, "cyan", t7, t8, { pant: true, rot: 180 });
    vSet(TR7, t7); tl.to(TR7, { x: bayX(1) - STDX / 2 + 0.15, duration: 3.2, ease: "power2.out" }, t7 + 0.1);
    const BU7 = veh("bus", "teal", -8, BUSZ, t7, t8, { s: 1.5 }); vSet(BU7, t7); tl.to(BU7, { x: bayX(0) - 0.1, duration: 2.8, ease: "power2.out" }, t7 + 0.4);
    [0, 1, 2].forEach((k) => beads([[bayX(k) - 0.05, 0.4, STZ + 1.3], [bayX(k) - 0.05, 0.4, STZ + 0.35], [bayX(k) - 0.05, 0.4, STZ - 0.8]], "cyan", t7 + 1.6 + k * 0.3, tAsk, { n: 6, speed: 0.6 }));
    // the bar past its outline: boardings, 2019 as glass, then the lit bar for 2025 (to the same scale as riders.4)
    const KB = 3.2 / F("b2025"), BX7 = bayX(5) + 2.6, BZ7 = STZ - 0.2;
    const OUT7 = addU({ kind: "outline", x: BX7, y: 0, z: BZ7, w: 0.9, h: F("b2019") * KB, d: 0.9, on: 0, color: 0x9fe9ff }, t7, t8);
    tl.to(OUT7, { on: 0.9, duration: 0.5 }, t7 + 1.0);
    const BAR7 = cols3({ vals: [F("b2025")], x: BX7, dx: 0, z: BZ7, w: 0.8, K: KB, style: "cyan", laser: true }, t7, t8);
    BAR7.rise(0, tMore7, 1.4);
    stairsUp(tAsk + 0.2, 1.6);
    const STG = spot(STAIRTOP[0], STAIRTOP[1] + 0.2, STAIRTOP[2], tAsk, t8, { size: 5, color: 0xbff4ff, seed: 61 });
    tl.to(STG, { on: 0.9, duration: 0.8 }, tAsk + 1.6);
    studioOff(t8, 0.3);
    stairsDown(t8 + 0.02); stationOff(t8 + 0.02, 0.01);

    // ── hook.8 · the glimpse of chapter 6: the hundred houses; the motorbikes leave and reach the towers; behind them a handful of
    //    bus and train lights arrive; most of the houses' lights have not moved; the camera pushes in on one still house ──
    const t9 = at("hook.9", 0.3), tMoto8 = wx("hook.8", "motorbike", -0.3), tFew = wx("hook.8", "Few", -0.2), tMost = wx("hook.8", "most", -0.3);
    studioOn(t8 + 0.05, { tx: -9, ty: 0.6, tz: 0.6, dist: 27, az: -6, el: 32, night: 0.45 }, 0.32);
    veilLight(t8 + 0.1, { k: 0.4, in: 0.2, out: 0.45 });
    camU(tMoto8 + 0.2, tFew - tMoto8 - 0.3, { tx: 22, ty: 0.6, tz: 0.4, dist: 30, az: 4, el: 26 }, "power2.inOut");    // with the motorbikes, to the towers
    const STILLH = HOUSES[3 * HCOLS + 15];
    camU(tMost - 0.4, 1.6, { tx: -9, ty: 0.6, tz: 0.6, dist: 26, az: -4, el: 30 }, "power2.inOut");                     // back: most lights have not moved
    camU(tMost + 1.25, t9 - 0.4 - tMost - 1.25, { tx: STILLH.door[0], ty: 0.35, tz: STILLH.door[2], dist: 6.5, az: -14, el: 14 }, "sine.inOut");
    const OWN8 = HUN.filter((v) => v.col === "amber"), REST8 = HUN.filter((v) => v.col !== "amber");
    REST8.forEach((v) => vOff(v.it, t8 + 0.02, 0.01));
    OWN8.forEach((v, k) => { const t = tMoto8 + (19 - v.H.c) * 0.05 + v.H.r * 0.03, z1 = laneZ(v.H.r);
      tl.to(v.it, { z: z1, duration: 0.25 }, t); tl.to(v.it, { x: TOWX - 5 - (k % 4) * 0.6, z: laneC((k * 3) % NL) * 0.9, duration: 2.6 + (19 - v.H.c) * 0.03, ease: "power1.inOut" }, t + 0.2); });
    // the bus and train trips of the same hundred: a teal light at every door; three arrive with the motorbikes, thirty-six well
    // after; sixty-one never move (the split the race of chapter 6 draws: F race_* and w4)
    const NFAST = Math.round(F("w4_pct")), NNONE = Math.round(F("w4_noroute")), NSLOW = HN - NFAST - NNONE;
    const ordT = Array.from({ length: HN }, (_, i) => i), rT = V.rng(77);
    for (let i = HN - 1; i > 0; i--) { const j = Math.floor(rT() * (i + 1)); [ordT[i], ordT[j]] = [ordT[j], ordT[i]]; }
    if (ordT.slice(0, NFAST + NSLOW).includes(STILLH.i)) { const a = ordT.indexOf(STILLH.i), b = HN - 1; [ordT[a], ordT[b]] = [ordT[b], ordT[a]]; }
    const TL8 = HOUSES.map((H) => addU({ kind: "lights", n: 1, w: 0, d: 0, x: H.door[0], y: 0.2, z: H.door[2] + 0.2, size: 3.0, color: 0x35c6e0, k: 1, t: 0, on: 0, seed: 5 + H.i }, t8, t9));
    TL8.forEach((L, i) => tl.to(L, { on: 0.95, duration: 0.4 }, t8 + 0.4 + (i % 10) * 0.02));
    ordT.forEach((h, k) => { const L = TL8[h], H = HOUSES[h]; if (k >= NFAST + NSLOW) return;
      const t = k < NFAST ? tMoto8 + 0.4 + k * 0.2 : tFew + 0.6 + (k - NFAST) * 0.06, d = k < NFAST ? 2.8 : 3.4;
      tl.to(L, { z: laneZ(H.r) + 0.2, duration: 0.25 }, t); tl.to(L, { x: TOWX - 4.5, z: laneC(k % NL) * 0.8, duration: d, ease: "power1.inOut" }, t + 0.2); });
    studioOff(t9, 0.3);
    OWN8.forEach((v) => home(v, t9 + 0.02)); HUN.forEach((v) => vOff(v.it, t9 + 0.02, 0.01));

    // ── hook.9 · the glimpse of chapter 9: the road on a Sunday, almost empty; over the skyline a thin veil and a drift of fine
    //    motes; one of the two thins, the other hangs as it was; neither is named ──
    const t10 = at("hook.10", 0.3), tLow = wx("hook.9", "lower.", -0.3), tAno = wx("hook.9", "Another", 0);
    studioOn(t9 + 0.05, { tx: TOWX - 4, ty: 3.2, tz: 1.0, dist: 24, az: -32, el: 6, night: 0.5 }, 0.32);
    veilLight(t9 + 0.1, { k: 0.4, in: 0.2, out: 0.45 });
    camU(t9 + 0.1, t10 - 0.4 - t9, { tx: TOWX - 2, ty: 3.6, dist: 22, az: -22, el: 8 }, "sine.inOut");
    const SUN9 = [veh("car", "amber", 22, laneC(3), t9, t10), veh("moto", "amber", 28, laneC(6), t9, t10), veh("bus", "teal", 16, laneC(8), t9, t10, { s: 1.4 })];
    SUN9.forEach((v, k) => { vSet(v, t9); tl.to(v, { x: "+=9", duration: t10 - t9, ease: "none" }, t9); });
    tl.set(VEIL, { on: 0 }, t9); tl.to(VEIL, { on: 1, duration: 1.0 }, t9 + 0.3); tl.to(VEIL, { on: 0.28, duration: 1.4, ease: "sine.inOut" }, tLow);
    tl.to(MOTES, { on: 0.9, duration: 1.0 }, t9 + 0.5);                                            // (the motes hang as they were)
    studioOff(t10, 0.3);
    tl.set([VEIL, ...MOTES], { on: 0 }, t10 + 0.02);

    // ── hook.10 · the promise: the search box over the map with the five lamps in a row under it, still dark; on "your own city's
    //    commute" a pin of light drops on one tile and its outline lights ──
    const tEnd = at("hook.10", 0) - 0.2, tCom = wx("hook.10", "commute.", -0.5), tOut10 = BEG("commute") + 2.4;
    reliefOn(t10 + 0.05, { camLon: JX, camLat: -7.15, camAlt: 0.66, tgtLon: JX, tgtLat: -6.33, fov: 34, night: 0.7, lightsK: 1, borders: 0.7 }, 0.4);
    veilLight(t10 + 0.1, { k: 0.4, in: 0.2, out: 0.45 });
    const m10 = scene(t10, tOut10, "cut");
    recapAsk(m10, ["hook.1", "hook.2", "hook.3", "hook.4"], { x: LX, y: 150, w: 940, size: 28, label: "What people ask", t: t10 + 0.1, out: tOut10 - 0.3 });
    const LR = box(m10, "lamprow", LAMPN.map((n) => '<span class="lmp"><i></i>' + n + "</span>").join(""), LX, 548, 1100);
    on(LR, t10 + 0.9, tOut10 - 0.3, { y: 10, in: 0.4 });
    const PC = UN["Kota Bekasi"], PIN = mk(PC.lon, PC.lat, { h: 0.05, size: 0.3 });
    tl.to(PIN, { on: 1, duration: 0.5, ease: "power2.out" }, tCom); tl.fromTo(PIN, { pulse: 0 }, { pulse: 3, duration: 3, ease: "none", immediateRender: false }, tCom);
    tl.set(RL, { hot: ["Kota Bekasi", "-"] }, tCom - 0.05); tl.to(RL, { hotK: 0.6, duration: 0.5 }, tCom);
    tl.to(PIN, { on: 0, duration: 0.5 }, tOut10); tl.to(RL, { hotK: 0, duration: 0.5 }, tOut10);
  }

  // ═════════════ 2 · one morning ═════════════
  // Dawn over the map: a clock at 5:00, BPS's survey named. One light crosses from Depok into South Jakarta, the line it crosses
  // glowing (a commuter); a light inside one tile stays dim (not counted); Bogor city and Bogor regency light (regency). The clock
  // runs to seven, the lights of the commute stream into Jakarta (each 2,500 people, as the page's map draws them), a ring round
  // the clock fills. The camera drops to the road: the hundred houses' vehicles roll out, 79 amber, then 20 teal and 1 grey, and
  // form up in ten rows under the gantry (the In short). One motorbike to the front: 2019's split; the first lamp flickers.
  {
    const c0 = BEG("commute"), t1 = at("commute.1"), t2 = at("commute.2"), t3 = at("commute.3"), t4 = at("commute.4"), t5 = at("commute.5");
    const t6 = at("commute.6"), t7 = at("commute.7"), cEnd = END("commute");
    const JX = 106.84;
    chapKick("commute", t1 + 0.4);
    // ── commute.1 · dawn over the relief map; a clock at 5:00; BPS's survey; windows light across the tiles; a slow circle ──
    camR(c0 + 0.2, t2 - c0, { camLon: JX + 0.22, camLat: -7.12, camAlt: 0.62, tgtLon: JX, tgtLat: -6.34 }, "sine.inOut");
    tl.to(RL, { night: 0.42, borders: 0.85, duration: 5, ease: "sine.inOut" }, c0 + 0.4);
    const gK = layer(t1 - 0.4, t4 - 0.2, "cut"), CK = clockFace(gK, 1680, 560, 62);
    CK.set(5, 0, 0); tl.fromTo(CK.g, { opacity: 0 }, { opacity: 1, duration: 0.5, immediateRender: false }, t1 - 0.3);
    const CKT = T(gK, 1680, 682, "5:00", "clk-t", "middle");
    const m1 = scene(t1, t3 - 0.1, "cut");
    tag(m1, "BPS · Statistics Indonesia", "commuter survey, " + F("survey"), LX, 112, wx("commute.1", "BPS,", -0.1), t2 + 0.2, { cls: "plate", w: 520 });
    credit(t1 + 0.3, t4 - 0.3, D.credits.bps + " · " + D.credits.map);
    // ── commute.2 · a commuter: one light from a house in Depok into South Jakarta, the line it crosses glowing; a light inside
    //    one tile stays dim (not counted); on "A regency" Bogor city and Bogor regency light ──
    const DP = UN["Kota Depok"], SJ = UN["Jakarta Selatan"], EJ = UN["Jakarta Timur"], tCr = wx("commute.2", "crosses", -0.2), tReg = wx("commute.2", "regency", -0.3, 2);
    camR(t2, tReg - t2 - 0.2, { camLon: SJ.lon + 0.52, camLat: -6.62, camAlt: 0.30, tgtLon: SJ.lon - 0.02, tgtLat: -6.33 }, "sine.inOut");
    const C2 = arc("c2-one", DP.lon - 0.02, DP.lat - 0.03, SJ.lon - 0.01, SJ.lat + 0.02, { lift: 0.01, r: 0.0026, color: 0xbff4ff });
    tl.to(C2, { k: 1, duration: 1.6, ease: "power1.inOut" }, tCr);
    tl.set(RL, { hot: ["Kota Depok", "Jakarta Selatan"] }, tCr - 0.05); tl.to(RL, { hotK: 0.32, duration: 0.5 }, tCr + 1.0);
    const C2b = arc("c2-in", EJ.lon - 0.03, EJ.lat + 0.03, EJ.lon + 0.025, EJ.lat - 0.01, { lift: 0.006, r: 0.0018, color: 0x8a99ad });
    tl.to(C2b, { k: 1, duration: 1.0 }, wx("commute.2", "work", -0.2));
    const m2 = scene(t2, t3 + 0.2, "cut");
    tag(m2, "A commuter", "crosses into another city or regency, every day", LX, 112, tCr + 0.2, tReg - 0.2, { cls: "plate", w: 600 });
    place("not counted", EJ.lon + 0.03, EJ.lat - 0.01, wx("commute.2", "school.", -0.4), tReg, { cls: "plate grey tl", w: 200, dx: 16, alt: 0.006 });
    tl.to([C2, C2b], { k: 0, duration: 0.5 }, tReg - 0.2); tl.to(RL, { hotK: 0, duration: 0.3 }, tReg - 0.2);
    const BC = UN["Kota Bogor"], BR = UN["Bogor"];
    camR(tReg - 0.2, t3 - tReg + 0.4, { camLon: BC.lon + 0.06, camLat: -7.18, camAlt: 0.38, tgtLon: BC.lon - 0.02, tgtLat: -6.56 }, "sine.inOut");
    tl.set(RL, { hot: ["Kota Bogor", "Bogor"] }, tReg + 0.15); tl.to(RL, { hotK: 0.3, duration: 0.5 }, tReg + 0.2);
    place("Bogor <b>city</b>", BC.lon, BC.lat, tReg + 0.3, t3 + 0.1, { cls: "plate mid", w: 180, dx: -90, dy: -40, alt: 0.006 });
    place("Bogor <b>regency</b>", BR.lon - 0.12, BR.lat - 0.04, tReg + 0.5, t3 + 0.1, { cls: "plate mid", w: 220, dx: -110, dy: -40, alt: 0.006 });
    tag(m2, "Regency (kabupaten)", "a district at the same level as a city", LX, 112, tReg + 0.25, t3 + 0.1, { cls: "plate", w: 560 });
    tl.to(RL, { hotK: 0, duration: 0.4 }, t3 - 0.1);
    // ── commute.3 · the clock runs from 5:00 to 7:00; the lights of the commute stream into Jakarta, each 2,500 people; a ring
    //    round the clock fills to 52%; the four names around Jakarta light their letters, BO · DE · TA · BEK ──
    const tSev = wx("commute.3", "seven", -0.3), tLeft = wx("commute.3", "left", 0), JK = D.units.filter((u) => u.jakarta).map((u) => u.code);
    camR(t3 - 0.2, t4 - t3, { camLon: JX + 0.06, camLat: -7.1, camAlt: 0.58, tgtLon: JX, tgtLat: -6.3 }, "sine.inOut");
    CK.run(5, 7, tSev, 3.2); CK.ring(F("before7_pct") / 100, tSev + 0.4, 2.8);
    [["5:00", 0], ["5:30", 0.8], ["6:00", 1.6], ["6:30", 2.4], ["7:00", 3.2]].forEach(([s, d]) => tl.set(CKT, { textContent: s }, tSev + d));
    const CKL = T(gK, 1680, 722, Math.round(F("before7_pct")) + "% have left home", "clk-l", "middle");
    tl.set(CKL, { opacity: 0 }, 0); tl.to(CKL, { opacity: 1, duration: 0.4 }, tLeft);
    // the stream: each of the flows from the cities and regencies around Jakarta into Jakarta, as lights of 2,500 people (the
    // page's own dot) spread along its line; they light in order of how far along they are, so the lights run in
    const IN = D.flows.filter((f) => !UN[f.from].jakarta && UN[f.to].jakarta), rS = V.rng(23), P = [];
    IN.forEach((f) => { const m = Math.round(f.n / F("dot")), dx = f.lon1 - f.lon0, dy = f.lat1 - f.lat0, L = Math.hypot(dx, dy);
      for (let j = 0; j < m; j++) { const u = (j + 0.5) / m, side = (rS() - 0.5) * 0.012;
        P.push([u + rS() * 0.18, f.lon0 + dx * u - (dy / L) * side, f.lat0 + dy * u + (dx / L) * side]); } });
    const NIN = IN.reduce((a, f) => a + f.n, 0);
    if (Math.abs(NIN - F("into_jakarta")) > 1) throw new Error("the flows into Jakarta no longer add up to the record's total");
    SPK.pts = P.sort((a, b) => a[0] - b[0]).map((p) => [p[1], p[2]]);
    tl.set(SPK, { n: 0, k: 1 }, t3 - 0.1); tl.to(SPK, { n: SPK.pts.length, duration: 3.6, ease: "none" }, tSev + 0.1);
    tl.to(SPK, { k: 0, duration: 0.5 }, t4 + 0.6);
    // (the lines they run along, faint, and the city's own lights dimmed, so the stream stands out)
    IN.filter((f) => f.n >= 20000).forEach((f, i) => { const A = arc("c3-" + i, f.lon0, f.lat0, f.lon1, f.lat1, { lift: 0.004, r: 0.0011, color: 0x3aa8c4 });
      tl.to(A, { k: 1, duration: 0.8 }, tSev - 0.2 + i * 0.04); tl.to(A, { k: 0, duration: 0.5 }, t4 + 0.4); });
    tl.to(RL, { lightsK: 0.45, duration: 0.8 }, tSev - 0.4); tl.to(RL, { lightsK: 1, duration: 0.8 }, t4);
    const m3 = scene(t3, t4 + 0.4, "cut");
    tag(m3, "Into Jakarta from around it", "<b>" + (F("into_jakarta") / 1e6).toFixed(1) + " million</b> a day<em>each light: " + nf(F("dot")) + " people</em>", LX, 112, tSev + 0.6, t4 + 0.2, { cls: "plate", w: 520 });
    const BDTB = { Bogor: ["<b>Bo</b>gor", 0.1], "Kota Depok": ["<b>De</b>pok", 0], Tangerang: ["<b>Ta</b>ngerang", 0], Bekasi: ["<b>Bek</b>asi", 0] };
    Object.entries(BDTB).forEach(([c, [h, dl]]) => unitName(c, tSev + 0.8, t4 + 0.3, { html: h, cls: "bdtb", dlat: dl }));
    JK.forEach((c, i) => unitName(c, tSev + 0.5 + i * 0.05, t4 + 0.3, { cls: "dim" }));

    // ── commute.4 · the camera drops to the road: the hundred houses' doors open and 79 vehicles roll out, amber, and form up
    //    under the gantry ──
    const tDrop = t4 - 0.1, tCut = t4 + 1.0, t79 = wx("commute.4", "79", -0.2);
    camR(tDrop, tCut - tDrop, { camLon: DP.lon, camLat: DP.lat - 0.03, camAlt: 0.015, tgtLon: DP.lon, tgtLat: DP.lat + 0.001 }, "power2.in");
    tl.to(gK, { opacity: 0, duration: 0.4 }, tDrop);
    reliefOff(tCut + 0.05, 0.3);
    veilLight(tCut, { k: 0.7, in: 0.3, out: 0.5 });
    studioOn(tCut, { tx: -12, ty: 0, tz: 0.6, dist: 26, az: 4, el: 82, night: 0.45 }, 0.35);
    VROWS.forEach((it) => tl.set(it, { lit: 1 }, tCut));
    HUN.forEach((v) => { home(v, tCut - 0.06); vSet(v.it, tCut - 0.05); });
    tl.set(LAMP.map((L) => L.it).concat([GANTRY]), { y: (i) => (i < 5 ? GH - 0.55 : 0) }, tCut - 0.05);
    camU(tCut + 0.1, t79 - tCut, { tx: -9, ty: 0.4, tz: 0.8, dist: 22, az: -18, el: 34 }, "power2.inOut");
    camU(t79 + 0.1, t5 - t79 + 1.0, { tx: 2.5, ty: 0.4, tz: 0.4, dist: 24, az: -10, el: 32 }, "sine.inOut");
    const OWN = HUN.filter((v) => v.col === "amber"), PUB = HUN.filter((v) => v.col !== "amber");
    // (east first, so no vehicle drives through one still at its door)
    OWN.slice().sort((a, b) => b.H.c - a.H.c || a.H.r - b.H.r).forEach((v, k) => leave(v, t79 + 0.15 + k * 0.03, 2.6 + (19 - v.H.c) * 0.04));
    const tFormed = t79 + 0.15 + OWN.length * 0.03 + 2.6;
    lab3("own motorbike or car<b>" + Math.round(F("private_pct")) + "%</b>", slotX(6), 0.4, laneC(0) - 1.0, t79 + 1.6, t6 - 0.2, "amber up plate", { w: 300, dy: -10 });
    // ── commute.5 · twenty more roll out in teal (buses, taxis, ojek with an app pin), a train passes on the line beside the road;
    //    one bicycle last, grey ──
    const tPT = wx("commute.5", "public", -0.3), tOj = wx("commute.5", "ojek,", -0.2), tBk = wx("commute.5", "taxi.", 0);
    PUB.filter((v) => v.col === "teal").sort((a, b) => b.H.c - a.H.c || a.H.r - b.H.r).forEach((v, k) => leave(v, Math.max(tPT, tFormed - 0.6) + k * 0.06, 2.4 + (19 - v.H.c) * 0.04));
    const BIKE = PUB.find((v) => v.col === "grey"); leave(BIKE, tBk - 0.6, 3.0);
    const TR5 = train(-14, RAILZ, 5, "cyan", t5, t6 + 0.4, { pant: true }); vSet(TR5, t5);
    tl.fromTo(TR5, { x: -14 }, { x: 30, duration: t6 - t5 + 0.4, ease: "none", immediateRender: false }, t5);
    lab3("public transport<b>" + p1(F("public_pct")) + "%</b><em>taxis and ojek included</em>", slotX(1), 0.4, laneC(0) - 1.0, tPT + 1.4, t6 - 0.2, "teal up plate", { w: 300, dy: -10 });
    const m5 = scene(tOj - 0.3, t6, "cut");
    tag(m5, "Ojek", "a motorbike taxi", LX, 112, tOj - 0.1, t6 - 0.2, { cls: "plate", w: 380 });
    credit(t4 + 1.4, t6 - 0.3, "Main way to work or school, " + F("survey_year") + ": " + D.credits.bps + ", Table 27 · each colour's vehicles are illustration");
    // ── commute.6 · In short: the hundred from above, in ten rows: 79 amber, 20 teal, 1 grey; a slow circle, then a hold ──
    inShort("commute.6", t7 - 0.2);
    camU(t6 - 0.3, 2.2, { tx: slotX(4.5), ty: 0, tz: 0.6, dist: 25, az: -8, el: 58 }, "power2.inOut");
    camU(t6 + 1.95, t7 - t6 - 2.4, { az: 8, el: 56, dist: 24.5 }, "sine.inOut");
    lab3("<b>" + Math.round(F("private_pct")) + "</b>own motorbike or car", slotX(5.5), 0.2, laneC(0) - 1.1, t6 + 2.1, t7 - 0.3, "amber up plate", { w: 300, dy: -6 });
    lab3("<b>" + Math.round(F("public_pct")) + "</b>public transport", slotX(1), 0.2, laneC(0) - 1.1, t6 + 2.3, t7 - 0.3, "teal up plate", { w: 220, dy: -6 });
    lab3("<b>" + (HN - Math.round(F("private_pct")) - Math.round(F("public_pct"))) + "</b>walking, cycling or other", BIKE.sx, 0.2, BIKE.sz + 0.9, t6 + 2.5, t7 - 0.3, "grey plate", { w: 300, dy: 6 });
    // ── commute.7 · one amber motorbike rolls to the front, its headlight brightening; 2019's split, motorbike against car; on
    //    "the first test" the camera turns to the gantry and the first lamp flickers ──
    const tTwo = wx("commute.7", "Two", 0), tVeh = wx("commute.7", "vehicle", -0.2), tBut = wx("commute.7", "But", -0.2), tFirst = tBut + 1.5;
    const MO = OWN.filter((v) => v.kind === "moto").sort((a, b) => b.sx - a.sx || Math.abs(a.sz) - Math.abs(b.sz))[0];
    camU(t7 - 0.2, tBut - t7 + 0.1, { tx: MO.sx + 1.6, ty: 0.4, tz: MO.sz, dist: 9, az: -58, el: 14 }, "power2.inOut");
    tl.to(MO.it, { x: MO.sx + 2.2, duration: 1.6, ease: "power2.inOut" }, tTwo);
    const HL = spot(MO.sx + 2.2 + 0.32, 0.22, MO.sz, tTwo, cEnd, { size: 2.6, color: 0xfff1d6, seed: 9 });
    tl.to(HL, { on: 1, duration: 0.6 }, tTwo + 1.5);
    board(["2019: THE LAST COUNT THAT SEPARATES THEM"], { x: MO.sx + 3.0, y: 0.05, z: MO.sz - 1.5, w: 4.2, h: 0.42, rot: -58, tilt: 14, bg: "#1A160C", fg: "#FFC46A", drop: 1.2 }, tVeh, tBut + 0.4);
    lab3("motorbike <b>" + Math.round(F("moto_2019_pct")) + "%</b> · car <b>" + Math.round(F("car_2019_pct")) + "%</b><em>of commuters, BPS, 2019</em>", MO.sx + 3.0, 0.8, MO.sz - 1.5,
      tVeh + 0.5, tBut + 0.4, "amber up plate nmx", { w: 330, dy: -12 });
    credit(tVeh, tBut + 0.3, "Main mode, 2019: BPS, Statistik Komuter Jabodetabek 2019, Table 27");
    camU(tBut, 1.5, CAMG, "power2.inOut");
    lampFlicker(0, tFirst + 0.1, "teal");
    lampName(0, tFirst - 0.2, cEnd + 1.0);
  }

  // ═════════════ 3 · riders ═════════════
  // The station beside the road: six bays, each with a gate; the first lamp flickers above. A bead of light passes a gate onto a
  // bus (1), steps off and passes a second gate onto a train (2): one trip, two boardings. The six systems pull in, each on its
  // name. Glass columns for 2019 and lit bars for 2025 stand at each bay, then slide together into two: the part above the glass
  // glows (+34%); three bays carry when their line opened. The glowing part lifts off and comes apart by system: TransJakarta's
  // piece far the largest, the KRL's a sliver; the bus gate's counter spins, the KRL's turns slowly. In short: the first lamp
  // lights teal. The camera lifts to the staircase in the dark, its far platform glowing 60%.
  {
    const c0 = BEG("riders"), t1 = at("riders.1"), t2 = at("riders.2"), t3 = at("riders.3"), t4 = at("riders.4"), t5 = at("riders.5");
    const t6 = at("riders.6"), t7 = at("riders.7"), cEnd = END("riders");
    const NAME = { krl: "KRL", transjakarta: "TransJakarta", mrt: "MRT", lrt_jakarta: "LRT Jakarta", lrt_jabodebek: "LRT Jabodebek", airport_train: "airport train" };
    // bays: TransJakarta at the west end, on its busway; the trains along the rail line
    const BAY = { transjakarta: 0, krl: 1, mrt: 2, lrt_jakarta: 3, lrt_jabodebek: 4, airport_train: 5 };
    const ORD = Object.keys(BAY).sort((a, b) => BAY[a] - BAY[b]);
    // the hundred leave the picture; the studio turns from the gantry to the station
    HUN.forEach((v) => vOff(v.it, c0 + 0.6, 0.4));
    chapKick("riders", t1 + 0.4);
    stationOn(c0 + 0.3, 0.9);
    camU(c0 + 0.2, t1 - c0 + 0.3, { tx: bayX(2), ty: 0.8, tz: STZ - 0.6, dist: 22, az: -36, el: 18 }, "power2.inOut");
    camU(t1 + 0.6, t2 - t1, { tx: bayX(1.2), ty: 0.7, tz: STZ - 0.4, dist: 16, az: -28, el: 16 }, "sine.inOut");     // along the platform
    lampFlicker(0, wx("riders.1", "Yes.", -0.1), "teal");
    // ── the six vehicles: each pulls in on its name in riders.3 (the KRL's pantographs up; the MRT up out of a tunnel mouth; the
    //    airport train under a small sign); the bus on its busway ──
    const VE = {
      transjakarta: veh("bus", "teal", -9, BUSZ, c0, cEnd, { s: 1.7 }),
      krl: train(40, RAILZ, 2, "cyan", c0, cEnd, { pant: true, rot: 180, len: 1.5 }),
      mrt: train(bayX(2) - STDX / 2 + 0.15, RAILZ, 2, "cyan", c0, cEnd, { rot: 180, len: 1.5 }),
      lrt_jakarta: train(40, RAILZ, 1, "cyan", c0, cEnd, { rot: 180, len: 1.8 }),
      lrt_jabodebek: train(40, RAILZ, 2, "cyan", c0, cEnd, { rot: 180, len: 1.4 }),
      airport_train: train(40, RAILZ, 2, "cyan", c0, cEnd, { rot: 180, len: 1.5 }),
    };
    const MOUTH = addU({ kind: "bars", x: 0, y: 0, z: 0, bars: [bx(bayX(2) - STDX / 2 + 0.05, 0, RAILZ, 3.3, 0.02, 1.0, "base")] }, c0, cEnd);
    const tName = { krl: wx("riders.3", "KRL,", -0.2), transjakarta: wx("riders.3", "TransJakarta,", -0.2), mrt: wx("riders.3", "MRT,", -0.2),
      lrt_jakarta: wx("riders.3", "light-rail", -0.2), lrt_jabodebek: wx("riders.3", "LRT.", -0.4), airport_train: wx("riders.3", "airport", -0.2) };
    // (the bus is in at riders.2, for the bead; it lights on its name)
    vSet(VE.transjakarta, t2 - 1.6); tl.fromTo(VE.transjakarta, { x: -9 }, { x: bayX(0) - 0.05, duration: 1.5, ease: "power2.out", immediateRender: false }, t2 - 1.6);
    const NOSE = (i) => bayX(i) - STDX / 2 + 0.15;                     // (a train comes in from the east, nose first: its cars trail east)
    vSet(VE.krl, t2 - 1.4); tl.fromTo(VE.krl, { x: 40 }, { x: NOSE(1), duration: 1.6, ease: "power2.out", immediateRender: false }, t2 - 1.4);
    ["lrt_jakarta", "lrt_jabodebek", "airport_train"].forEach((s) => { vSet(VE[s], tName[s] - 0.9);
      tl.fromTo(VE[s], { x: 40 }, { x: NOSE(BAY[s]), duration: 1.4, ease: "power2.out", immediateRender: false }, tName[s] - 0.9); });
    vSet(VE.mrt, tName.mrt - 0.6); tl.fromTo(VE.mrt, { y: -1.0 }, { y: 0, duration: 1.0, ease: "power2.out", immediateRender: false }, tName.mrt - 0.5);
    tl.to(MOUTH.bars, { grow: 1, duration: 0.3 }, tName.mrt - 0.8);
    const SIGN = board(["AIRPORT"], { x: bayX(5), y: 1.45, z: STZ - 0.4, w: 1.4, h: 0.38, tilt: 0, bg: "#0E1A24", fg: "#9FE9FF", drop: 0.8 }, tName.airport_train + 0.2, cEnd);
    // the names, each with its gloss, as it is said
    const GLOSS = { krl: "electric commuter train", transjakarta: "Jakarta's bus company", mrt: "metro", lrt_jakarta: "light rail", lrt_jabodebek: "light rail", airport_train: "" };
    ORD.forEach((s) => lab3("<b>" + NAME[s] + "</b>" + (GLOSS[s] ? "<em>" + GLOSS[s] + "</em>" : ""), bayX(BAY[s]), 1.95, STZ - 0.9, tName[s] + 0.15, t4 + 0.4, "nmx teal up", { w: 220, dy: -8 }));
    camU(t3 - 0.3, t4 - t3, { tx: bayX(4), ty: 1.0, tz: STZ - 0.6, dist: 19, az: -18, el: 17 }, "sine.inOut");     // bay to bay
    // ── riders.2 · one bead passes a gate onto the bus (1), steps off, passes a second gate onto a train (2) ──
    const tB1 = wx("riders.2", "boarding", -0.3), tGet = wx("riders.2", "getting", -0.1), tCh = wx("riders.2", "change", -0.2), tTw = wx("riders.2", "twice.", -0.2);
    const BEAD = spot(bayX(0), 0.42, STZ + 1.2, t2, t3 + 0.3, { size: 1.6, color: 0xbff4ff, seed: 71 });
    tl.to(BEAD, { on: 1, duration: 0.3 }, tB1);
    tl.to(BEAD, { z: STZ + 0.35, duration: 0.6, ease: "sine.inOut" }, tGet);
    tl.to(BEAD, { z: RAILZ + 0.25, duration: 0.7, ease: "sine.inOut" }, tGet + 0.6);
    const CN0 = lab3("1", bayX(0), 0.95, STZ + 0.35, tGet + 0.55, t3 + 0.2, "count plate", { w: 70, dy: -10 });
    tl.to(BEAD, { z: STZ - 0.1, duration: 0.5, ease: "sine.inOut" }, tCh - 0.9);
    tl.to(BEAD, { x: bayX(1), duration: 0.8, ease: "sine.inOut" }, tCh - 0.4);
    tl.to(BEAD, { z: STZ + 0.35, duration: 0.3 }, tCh + 0.4);
    tl.to(BEAD, { z: RAILZ + 0.3, duration: 0.6, ease: "sine.inOut" }, tCh + 0.7);
    const CN1 = lab3("2", bayX(1), 0.95, STZ + 0.35, tCh + 0.6, t3 + 0.2, "count plate", { w: 70, dy: -10 });
    tl.to(BEAD, { on: 0, duration: 0.4 }, t3);
    const m2 = scene(t2, t3 + 0.4, "cut");
    tag(m2, "Boardings", "one trip, two boardings", LX, 112, tTw - 0.4, t3 + 0.2, { cls: "plate", w: 460 });
    camU(t2 - 0.1, t3 - t2 - 0.2, { tx: bayX(0.5), ty: 0.6, tz: STZ - 0.4, dist: 12, az: -16, el: 24 }, "sine.inOut");

    // ── riders.4 · at each bay a glass column for 2019 and a lit bar growing for 2025 (to one scale); then the six pairs slide
    //    together into two, 2019 and 2025, the part above the glass glowing; three bays say when their line opened ──
    const K = 5.4 / F("b2025"), BZ = STZ + 1.55, B19 = (s) => F("b_" + s + "_2019"), B25 = (s) => F("b_" + s + "_2025");
    const tIn25 = wx("riders.4", "2025,", -0.1), tMore = wx("riders.4", "boardings", -0.2), tLast = wx("riders.4", "last", -0.2);
    const GL = {}, LB = {};
    ORD.forEach((s, k) => { const x = bayX(BAY[s]);
      GL[s] = addU({ kind: "outline", x: x - 0.42, y: 0, z: BZ, w: 0.6, h: Math.max(0.004, B19(s) * K), d: 0.6, on: 0, color: 0x9fe9ff }, t4 - 0.2, cEnd);
      tl.to(GL[s], { on: 0.9, duration: 0.4 }, t4 + 0.1 + k * 0.08);
      LB[s] = block3(x + 0.4, 0, BZ, 0.6, 0.6, Math.max(0.006, B25(s) * K), "cyan", t4 - 0.2, cEnd, { laser: false });
      tl.to(LB[s].bars[0], { grow: 1, duration: 0.8, ease: "power2.out" }, tIn25 + 0.2 + k * 0.1); });
    camU(t4 - 0.2, tMore - t4 + 0.4, { tx: bayX(2.5), ty: 1.4, tz: BZ - 1.0, dist: 22, az: -10, el: 17 }, "sine.inOut");
    tag(scene(tIn25 + 0.3, tMore + 1.0, "cut"), "Boardings, by system", "glass: 2019 · lit: 2025", LX, 112, tIn25 + 0.4, tMore + 0.8, { cls: "plate", w: 420 });
    [["mrt", "mrt_opened"], ["lrt_jakarta", "lrtj_opened"], ["lrt_jabodebek", "lrtb_opened"]].forEach(([s, f]) =>
      lab3("opened<b>" + F(f) + "</b>", bayX(BAY[s]), Math.max(B25(s), B19(s)) * K + 0.25, BZ, tIn25 + 0.9, tMore + 0.5, "nmx up small", { w: 210, dy: -6 }));
    // the slide: the six 2025 bars stack, TransJakarta at the bottom, into one column at the station's west end; the six glass
    // columns stack into one beside it; the part of the 2025 column above the 2019 glass is its own glowing piece
    const SXb = bayX(0) - STDX / 2 - 1.3, SXa = SXb - 1.0, SZt = BZ - 0.2, tSl = tMore + 0.2;
    let y25 = 0, y19 = 0;
    ["transjakarta", "krl", "mrt", "lrt_jabodebek", "airport_train", "lrt_jakarta"].forEach((s, k) => {
      tl.to(LB[s], { x: SXb, z: SZt, y: y25, duration: 1.0, ease: "power2.inOut" }, tSl + k * 0.07); y25 += B25(s) * K;
      tl.to(GL[s], { x: SXa, z: SZt, y: y19, duration: 1.0, ease: "power2.inOut" }, tSl + k * 0.07); y19 += B19(s) * K; });
    const G19 = addU({ kind: "outline", x: SXa, y: 0, z: SZt, w: 0.66, h: F("b2019") * K, d: 0.66, on: 0, color: 0x9fe9ff }, t4, cEnd);
    tl.to(G19, { on: 0.95, duration: 0.4 }, tSl + 1.3); ORD.forEach((s) => tl.to(GL[s], { on: 0, duration: 0.4 }, tSl + 1.3));
    const TOP = block3(SXb, F("b2019") * K, SZt, 0.66, 0.66, (F("b2025") - F("b2019")) * K, "cyan", t4, cEnd, { laser: true });
    tl.set(TOP.bars[0], { grow: 1 }, tLast); zap3(TOP.bars[0], tLast, 1.0);
    lab3("2019<b>" + Math.round(F("b2019") / 1e6) + " million</b><em>boardings</em>", SXa, F("b2019") * K + 0.15, SZt, tSl + 1.2, t5, "teal up plate", { w: 190, dx: -210, dy: -6 });
    lab3("2025<b>" + Math.round(F("b2025") / 1e6) + " million</b>", SXb, F("b2025") * K + 0.15, SZt, tSl + 1.4, t5, "teal up plate", { w: 190, dx: 24, dy: -6 });
    lab3("<b>+" + Math.round(F("w1_more_pct")) + "%</b>", SXb, F("b2019") * K + (F("b2025") - F("b2019")) * K / 2, SZt, tLast + 0.3, t5 + 0.6, "teal plate", { w: 110, dx: 26, dy: -20 });
    camU(tMore + 0.5, t5 - tMore - 0.4, { tx: SXb - 0.5, ty: 2.9, tz: SZt, dist: 15, az: 22, el: 12 }, "sine.inOut");      // craning up the tall bar
    credit(t4 + 0.3, t6 - 0.3, "Boardings: BPS, BPS Jakarta and the operators (KAI Commuter, MRT Jakarta, LRT Jabodebek, Railink), as the study collected them");

    // ── riders.5 · the glowing part lifts off and comes apart by system: TransJakarta's far the largest, the KRL's a sliver; the
    //    bus gate's counter spins, the KRL's turns slowly ──
    const tTJ = wx("riders.5", "TransJakarta.", -0.3), tKRL = wx("riders.5", "KRL", -0.2);
    const RISE = ["transjakarta", "lrt_jabodebek", "mrt", "krl", "lrt_jakarta", "airport_train"];
    tl.to(TOP, { y: F("b2025") * K + 0.6, duration: 0.7, ease: "power2.out" }, t5 + 0.1);
    tl.to(TOP.bars[0], { grow: 0, duration: 0.3 }, t5 + 0.8);
    let xr = SXa - 1.5;
    const PCS = RISE.map((s, k) => { const h = Math.max(0.006, (B25(s) - B19(s)) * K), x = xr; xr -= 0.72;
      const it = block3(x, F("b2025") * K + 0.6, SZt, 0.6, 0.6, h, s === "transjakarta" ? "cyan" : "rkBlue", t5, cEnd, { laser: s === "transjakarta" });
      tl.set(it.bars[0], { grow: 1 }, t5 + 0.78); tl.to(it, { y: 0, duration: 0.9, ease: "power2.inOut" }, t5 + 0.9 + k * 0.05); return { s, it, x, h }; });
    lab3("TransJakarta<b>" + Math.round(F("tj_share_of_rise")) + "% of the rise</b>", PCS[0].x, PCS[0].h + 0.2, SZt, tTJ + 0.4, t6 - 0.1, "teal up plate", { w: 250, dy: -6 });
    lab3("KRL <b>+" + p1(F("krl_more_pct")) + "%</b>", PCS[3].x, PCS[3].h + 0.15, SZt + 0.2, tKRL + 0.4, t6 - 0.1, "teal up plate nmx", { w: 160, dx: 10, dy: -30 });
    camU(t5 - 0.1, t6 - t5 - 0.3, { tx: SXa + 0.4, ty: 1.4, tz: SZt - 0.6, dist: 19, az: 12, el: 14 }, "sine.inOut");
    // the gate counters: the bus gate's spins, the KRL's turns slowly (whole millions of boardings in 2025, counted up)
    const cnt = (x, nMax, t0, d, steps) => { const L = lab3("", x, 1.0, STZ + 0.35, t0 - 0.1, t6, "count big", { w: 140, dy: -10 });
      for (let i = 0; i <= steps; i++) tl.set(L, { innerHTML: nf(Math.round(nMax * i / steps)) }, t0 + d * i / steps); return L; };
    cnt(bayX(0), F("b_transjakarta_2025") / 1e6 - F("b_transjakarta_2019") / 1e6, tTJ, 1.6, 24);
    cnt(bayX(1), F("b_krl_2025") / 1e6 - F("b_krl_2019") / 1e6, tKRL, 1.6, 6);
    lab3("<small>million more boardings,<br>2025 against 2019</small>", bayX(0.5), 1.5, STZ + 0.35, tTJ + 0.2, t6, "nmx", { w: 300, dy: -70 });

    // ── riders.6 · In short: the station, its six vehicles, the two columns; the first lamp lights teal ("riders: yes") ──
    inShort("riders.6", t7 - 0.2);
    const tYes = wx("riders.6", "yes.", -0.1);
    camU(t6 - 0.3, 2.0, { tx: 6.0, ty: 2.2, tz: 4.0, dist: 34, az: 14, el: 20 }, "power2.inOut");
    camU(t6 + 1.75, t7 - t6 - 2.1, { az: 4, dist: 33, el: 19 }, "sine.inOut");
    lampLit(0, "teal", tYes);
    lab3("riders: <b>yes</b>", GX + 0.3, GH + 0.5, GZ[0], tYes + 0.2, cEnd + 0.6, "teal up plate nmx lamp", { w: 200, dy: -6 });
    lab3("2019<b>" + Math.round(F("b2019") / 1e6) + "m</b>", SXa, F("b2019") * K + 0.15, SZt, t6 + 0.6, t7 - 0.2, "teal up nmx", { w: 120, dx: -140, dy: -6 });
    lab3("2025<b>" + Math.round(F("b2025") / 1e6) + "m</b>", SXb, F("b2025") * K + 0.15, SZt, t6 + 0.7, t7 - 0.2, "teal up nmx", { w: 120, dx: 14, dy: -6 });
    // ── riders.7 · the camera lifts from the station to the staircase in the dark beyond it; its far platform glows, 60% ──
    const tAskR = wx("riders.7", "target", -0.3);
    camU(t7 - 0.1, cEnd - t7 + 0.6, { tx: STAIRTOP[0] - 6.5, ty: 2.6, tz: SZ, dist: 31, az: -24, el: 12 }, "power2.inOut");
    stairsUp(t7 + 0.2, 1.6);
    const STG = spot(STAIRTOP[0], STAIRTOP[1] + 0.25, STAIRTOP[2], t7, cEnd + 1.5, { size: 6, color: 0xbff4ff, seed: 62 });
    tl.to(STG, { on: 1, duration: 0.8 }, tAskR);
    lab3("<b>" + F("target_pct") + "%</b>", STAIRTOP[0], STAIRTOP[1] + 0.3, STAIRTOP[2], tAskR + 0.4, cEnd + 1.5, "teal up big2", { w: 140, dy: -10 });
    // (B2 picks the staircase up in chapter 4; until then the studio closes on it)
    studioOff(cEnd + 1.2, 0.5);
  }

  V.finish();
})();
