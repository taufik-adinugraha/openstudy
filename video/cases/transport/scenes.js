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
  // a test's band, from its key in the record: its figure id ("<30" -> "lt30", "25000+" -> "25000plus") and its words
  const bandId = (b) => b.replace("<", "lt").replace("+", "plus").replace(/[^0-9a-z]+/g, "_").replace(/^_|_$/g, "");
  const bandSay = (b, unit) => (b.startsWith("<") ? "under " + nf(+b.slice(1)) : b.endsWith("+") ? nf(+b.slice(0, -1)) + " or more" : b.split("-").map((x) => nf(+x)).join(" to ")) + (unit || "");
  const MON = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"];
  const ym = (s) => MON[+String(s).slice(5, 7) - 1] + " " + String(s).slice(0, 4);
  // the as-of line (the owner's rule: "Made <month year> · data <from> to <to>"), read from the records (visuals.py: D.asof)
  const MADE = "Made " + V.month(D.asof.made) + " · data " + ym(D.asof.data_from) + " to " + ym(D.asof.data_to);
  const SUBSCRIM = el("div", "subscrim"); $("#subs").before(SUBSCRIM); tl.set(SUBSCRIM, { autoAlpha: 1 }, 0);
  // (stage C follow-up, the owner's "never red": the kit's village paints its tile roofs in three brick reds, set once per house
  //  when the village is first drawn, inside the kit, where the video cannot reach the built houses. So those three reds, and only
  //  they, become warm grey-browns as they are set: three.js's InstancedMesh.setColorAt is wrapped once, here, at load, in the very
  //  module the stage draws with (the page's import map), which settles before the first studio frame (the village is built the
  //  first time the road is seen, on a seek, after load). The kit's files are not changed; nothing here runs while seeking)
  const ROOFS = { 0x8a4632: 0x6b6157, 0x7a3e2e: 0x5f554c, 0x9a5236: 0x7a6e62 };
  import("three").then((T) => { const P = T.InstancedMesh.prototype; if (P.__roofsWarmGrey) return; const set0 = P.setColorAt; P.__roofsWarmGrey = true;
    P.setColorAt = function (i, c) { const h = c && c.isColor ? c.getHex() : null;
      return set0.call(this, i, h != null && ROOFS[h] != null ? new T.Color(ROOFS[h]) : c); }; });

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
  // a leader from a label's 3D point to the label, drawn inside the label (dx, dy: the label's offset from its point, as given to
  // label3d; ex, ey: where the line meets the label, in the label's own pixels); a dot on the point
  const leader = (dx, dy, ex, ey) => '<svg class="lead" aria-hidden="true"><line x1="' + (-dx) + '" y1="' + (-dy) + '" x2="' + ex + '" y2="' + ey + '"/><circle cx="' + (-dx) + '" cy="' + (-dy) + '" r="5"/></svg>';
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
    map: D.map, hot: ["-"], litOrder: [], litN: 0, columns: [], rings: RINGS, arcs: ARCS, markers: MKS, sparks: SPK,
    heat: { map: { vb: D.map.vb, list: D.map.provinces }, fill: {}, order: [], n: 0, k: 0, mode: 0, key: "" } });
  // a light, translucent fill on some units (the kit's heat, added as glow: the map and its lights show through), each its colour
  // (B1 fix: the warm "hot" fill at 0.3 was an opaque ochre wash). fill: {code: [r, g, b, a]}; key names the drawing
  const heatOn = (t, key, fill, k, d) => { tl.set(RL.heat, { fill, order: Object.keys(fill), n: Object.keys(fill).length, key }, t - 0.03);
    tl.fromTo(RL.heat, { k: 0 }, { k: k == null ? 0.5 : k, duration: d || 0.5, immediateRender: false }, t); };
  const heatOff = (t, d) => tl.to(RL.heat, { k: 0, duration: d || 0.4 }, t);
  const RCOLS = RL.columns;                // every column on the map, made once at build time (a column keeps its first colour)
  const reliefOn = (t0, cfg, fin) => { tl.set(RL, Object.assign({}, DAWNR, cfg), Math.max(0, t0 - 0.05));
    tl.fromTo(RL, { on: 0 }, { on: 1, duration: fin || 0.8, ease: "sine.out", immediateRender: false }, t0); };
  const reliefOff = (t, d) => tl.to(RL, { on: 0, duration: d || 0.6, ease: "sine.in" }, t - (d || 0.6));
  const camR = (t, d, cam, ease) => tl.to(RL, Object.assign({}, cam, { duration: Math.max(0.3, d), ease: ease || "sine.inOut" }), t);
  // the thirteen names on the map, quiet (each on the point where its people live); the five of Jakarta smaller
  // (where two names would meet, one stands a little off its point: Tangerang regency west of Tangerang city, Bekasi regency east)
  const NAMEOFF = { Tangerang: [-0.1, 0.02], Bekasi: [0.06, 0], "Kota Bekasi": [0.05, 0.005], "Jakarta Utara": [0, 0.035], "Jakarta Barat": [-0.035, 0.0],
    "Jakarta Pusat": [0.005, 0.0], "Jakarta Timur": [0.02, -0.005], "Jakarta Selatan": [-0.02, -0.03], "Kota Tangerang Selatan": [-0.035, 0.0],
    Bogor: [-0.12, -0.05] };
  const unitName = (code, t0, t1, o) => { o = o || {}; const u = UN[code], off = NAMEOFF[code] || [0, 0];
    // (each name's box as wide as its words, so neighbouring names' boxes do not overlap where their words do not)
    const txt = (o.html || u.say).replace(/<[^>]+>/g, ""), w = o.w || Math.round(Math.max(64, txt.length * (u.jakarta ? 10.6 : 12.6) + 6));
    return place(o.html || u.say, u.lon + off[0] + (o.dlon || 0), u.lat + off[1] + (o.dlat || 0), t0, t1, { cls: "unit nodot " + (u.jakarta ? "jkt " : "") + (o.cls || ""), w, dx: o.dx == null ? -w / 2 : o.dx, dy: o.dy == null ? -14 : o.dy }); };

  // ═════════════ orbit: the real Earth and Sentinel-5P (the air chapter only; the forest remake's helpers) ═════════════
  // regions: the air test's box over the plants west of Jakarta (air.json t10.box), outlined when it is the point
  SP.regions = [{ box: D.boxes.plants, k: 0, color: 0xd5dce6 }];
  Object.assign(SAT, { moon: 0 });
  const spaceOn = (t0, cfg, fin, to) => { tl.set(SP, Object.assign({ rot: 0, chase: 0, lookR: 0, shiftX: 0, shiftY: 0, fov: 30, sunLon: 116, sunLat: 4, clouds: 0.55, cloudShift: 0 }, cfg), Math.max(0, t0 - 0.05));
    tl.fromTo(SP, { on: 0 }, { on: to == null ? 1 : to, duration: fin || 0.9, ease: "sine.out", immediateRender: false }, t0); };
  const spaceOff = (t, d) => tl.to(SP, { on: 0, duration: d || 0.6, ease: "sine.in" }, t - (d || 0.6));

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
  // (stage C, the Indonesian reader's S5: on Indonesian roads the dashes between lanes going the same way are white; the kit's road
  //  paints them yellow. A thin white dash lies over each yellow one, in the texture's own places (four dashes in each 8 units, from
  //  0.3125 to 1.40625 of every 2, on each road's centre line); greyer where the road fades into the floor, none where it has gone)
  const DASHW = (() => { const out = [], L = HW1 - HW0;
    for (let k = 0; k < 5; k++) { const zc = laneC(2 * k) + LANE / 2;
      for (let j = 0; 2 * j + 0.3125 < L; j++) { const x0 = HW0 + 0.3125 + 2 * j - 0.03, x1 = Math.min(HW1, HW0 + 1.40625 + 2 * j + 0.03), u = ((x0 + x1) / 2 - HW0) / L;
        const a = Math.min(1, u / 0.18, (1 - u) / 0.18); if (a < 0.3) continue;
        out.push(bx(x0, 0.011, zc, x1 - x0, 0.004, 0.115, a > 0.9 ? "steelLit" : a > 0.6 ? "slate" : "dim", { grow: 1 })); } }
    return out; })();
  addU({ kind: "bars", x: 0, y: 0, z: 0, bars: DASHW }, 0, TOTAL);
  const SLOTX0 = 1.6, SLOTDX = 1.15, slotX = (c) => SLOTX0 + c * SLOTDX;      // formation: column c (0 at the front, east) .. slot
  // south of the highway: the rail line (from x RAIL0 east) and, west of it, the busway that serves the station's first bay
  const RAILZ = 7.3, BUSZ = RAILZ, RAIL0 = 2.3;
  addU({ kind: "bars", x: 0, y: 0, z: 0, bars: [bx(-9, 0, RAILZ, RAIL0 + 9, 0.014, 1.05, "dim", { grow: 1 }),
    bx(-9, 0.014, RAILZ - 0.5, RAIL0 + 9, 0.01, 0.04, "rkSteel", { grow: 1 }), bx(-9, 0.014, RAILZ + 0.5, RAIL0 + 9, 0.01, 0.04, "rkSteel", { grow: 1 }),
    bx(RAIL0, 0, RAILZ, HW1 - RAIL0, 0.05, 0.9, "dim", { grow: 1 }), bx(RAIL0, 0.05, RAILZ - 0.3, HW1 - RAIL0, 0.04, 0.05, "steelLit", { grow: 1 }),
    bx(RAIL0, 0.05, RAILZ + 0.3, HW1 - RAIL0, 0.04, 0.05, "steelLit", { grow: 1 })] }, 0, TOTAL);

  // ── vehicles from boxes (no rider, no driver; lights on). Each is one bars item at (x, z), nose to +x; o.s scales it ──
  const STY = { amber: "rkAmber", teal: "cyan", grey: "steelLit" };
  // a wheel seen from the side: two crossed boxes (the small far-away models of share.6, which are turned round and seen whole)
  const wheel = (cx, cy, r, d) => [bx(cx - r, cy - r * 0.62, 0, 2 * r, 1.24 * r, d, "slate"), bx(cx - r * 0.62, cy - r, 0, 1.24 * r, 2 * r, d, "slate"),
    bx(cx - r * 0.32, cy - r * 0.32, 0, 0.64 * r, 0.64 * r, d * 1.12, "steelLit")];
  // (stage C follow-up: the boxes still read as square blocks. A motorbike on the road now carries round wheels drawn side-on, a dark
  //  tyre and a lighter hub (assets/pics/moto-wheels.png, visuals.py), laid as a cut-out on its south side, the side every camera of
  //  the road sees it from; under them only a small dark block a wheel, inside the circle, so the wheels still show from above)
  const tyres = (s) => [-0.21, 0.23].map((cx) => bx((cx - 0.05) * s, 0.03 * s, 0, 0.1 * s, 0.12 * s, 0.05 * s, "dim"));
  const VEH = {
    // (stage C, the panel's M1: it read as "a stapler or a forklift". Now a scooter: two round wheels, a slim body panel (the only
    //  part in its colour), a dark seat, the stem up to a handlebar across it, a round headlight). round: the wheels come as the
    //  cut-out (veh()), not as boxes
    moto: (c, s, round) => [...(round ? tyres(s) : [...wheel(-0.21 * s, 0.09 * s, 0.09 * s, 0.065 * s), ...wheel(0.23 * s, 0.09 * s, 0.09 * s, 0.065 * s)]),
      bx(-0.27 * s, 0.12 * s, 0, 0.33 * s, 0.13 * s, 0.11 * s, c),                              // the body panel, over the rear wheel
      bx(-0.25 * s, 0.25 * s, 0, 0.27 * s, 0.04 * s, 0.1 * s, "dim"),                            // the seat
      bx(0.05 * s, 0.1 * s, 0, 0.11 * s, 0.03 * s, 0.1 * s, "dim"),                              // the floorboard
      bx(0.14 * s, 0.1 * s, 0, 0.05 * s, 0.27 * s, 0.09 * s, "dim"),                             // the front apron
      bx(0.2 * s, 0.07 * s, 0, 0.03 * s, 0.24 * s, 0.04 * s, "slate"),                           // the fork
      bx(0.14 * s, 0.37 * s, 0, 0.07 * s, 0.03 * s, 0.27 * s, "slate"),                          // the handlebar
      bx(0.19 * s, 0.31 * s, 0, 0.035 * s, 0.055 * s, 0.06 * s, "rkSteel")],                     // the headlight
    ojek: (c, s, round) => [...VEH.moto(c, s, round), bx(-0.11 * s, 0.31 * s, 0, 0.05 * s, 0.17 * s, 0.05 * s, "rkSteel")],
    car: (c, s) => [bx(-0.31 * s, 0, 0, 0.16 * s, 0.15 * s, 0.44 * s, "dim"), bx(0.17 * s, 0, 0, 0.16 * s, 0.15 * s, 0.44 * s, "dim"),
      bx(-0.42 * s, 0.07 * s, 0, 0.84 * s, 0.17 * s, 0.4 * s, c), bx(-0.24 * s, 0.24 * s, 0, 0.42 * s, 0.14 * s, 0.36 * s, c),
      bx(0.42 * s, 0.11 * s, 0, 0.03 * s, 0.06 * s, 0.34 * s, "rkSteel")],
    bus: (c, s) => [bx(-0.42 * s, 0, 0, 0.16 * s, 0.14 * s, 0.46 * s, "dim"), bx(0.26 * s, 0, 0, 0.16 * s, 0.14 * s, 0.46 * s, "dim"),
      bx(-0.5 * s, 0.07 * s, 0, 1.0 * s, 0.44 * s, 0.42 * s, c), bx(-0.46 * s, 0.32 * s, 0, 0.92 * s, 0.12 * s, 0.43 * s, "dim"),
      bx(0.5 * s, 0.12 * s, 0, 0.03 * s, 0.07 * s, 0.34 * s, "rkSteel")],
    // an angkot: a short van, its side door open on the south side (a dark gap), a windscreen
    van: (c, s) => [bx(-0.36 * s, 0, 0, 0.16 * s, 0.14 * s, 0.42 * s, "dim"), bx(0.2 * s, 0, 0, 0.16 * s, 0.14 * s, 0.42 * s, "dim"),
      bx(-0.44 * s, 0.08 * s, 0, 0.84 * s, 0.4 * s, 0.4 * s, c), bx(-0.36 * s, 0.28 * s, 0, 0.68 * s, 0.13 * s, 0.41 * s, "dim"),
      bx(-0.06 * s, 0.1 * s, 0.01 * s, 0.22 * s, 0.34 * s, 0.4 * s, "dim"), bx(0.4 * s, 0.12 * s, 0, 0.03 * s, 0.06 * s, 0.32 * s, "rkSteel")],
    bike: (c, s) => [bx(-0.3 * s, 0, 0, 0.2 * s, 0.2 * s, 0.03 * s, c), bx(0.12 * s, 0, 0, 0.2 * s, 0.2 * s, 0.03 * s, c),
      bx(-0.2 * s, 0.17 * s, 0, 0.42 * s, 0.03 * s, 0.03 * s, c), bx(0.1 * s, 0.2 * s, 0, 0.03 * s, 0.14 * s, 0.03 * s, c)],
  };
  // a vehicle: one bars item at (x, z), nose to +x. A motorbike or an ojek also gets its wheels' cut-out (the kit's photo item, cut out
  // by the picture's alpha) just south of its body; what veh() returns then stands for both: its x, y and z move the body and the
  // wheels together, and its bars (what vOn, vOff and vSet grow) hold one more entry whose grow is the wheels' fade. Every tween and
  // set of the scenes on a vehicle works on it unchanged
  const ROUND = { moto: 1, ojek: 1 };
  const veh = (kind, col, x, z, t0, t1, o) => { o = o || {}; const s = o.s || 1, round = !!ROUND[kind] && !o.rot;
    const it = addU({ kind: "bars", x, y: 0, z, rot: o.rot || 0, bars: VEH[kind](STY[col] || col, s, round) }, t0, t1);
    if (!round) return it;
    const DX = 0.01 * s, DZ = 0.052 * s;
    const W = addU({ kind: "photo", a: "t-wheels", cut: true, x: x + DX, y: 0, z: z + DZ, w: 0.66 * s, h: 0.21 * s, rot: 0, tilt: 0, on: 0, drop: 0, bright: 1.15 }, t0, t1);
    const fade = {}; Object.defineProperty(fade, "grow", { get: () => W.on, set: (v) => { W.on = v; }, enumerable: true });
    const P = { it, W, bars: it.bars.concat([fade]) };
    Object.defineProperty(P, "x", { get: () => it.x, set: (v) => { it.x = v; W.x = v + DX; }, enumerable: true });
    Object.defineProperty(P, "z", { get: () => it.z, set: (v) => { it.z = v; W.z = v + DZ; }, enumerable: true });
    Object.defineProperty(P, "y", { get: () => it.y, set: (v) => { it.y = v; W.y = v; }, enumerable: true });
    return P; };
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

  // ── TRAFFIC for the cost and jam chapters: fifty vehicles on the ten lanes (own motorbikes and cars amber, buses teal; seeded),
  //    hidden until a scene drives them. TRAF[j].lane: 0 .. 9 (north to south) ──
  const TRAF = (() => { const r = V.rng(41), out = [];
    for (let j = 0; j < NL; j++) for (let q = 0; q < 5; q++) { const u = r(), kind = u < 0.62 ? "moto" : u < 0.86 ? "car" : "bus", col = kind === "bus" ? "teal" : "amber";
      const x = 2.5 + q * 6.2 + r() * 3.6; out.push({ lane: j, kind, x0: x, it: veh(kind, col, x, laneC(j) + (r() - 0.5) * 0.2, 0, TOTAL, { s: kind === "bus" ? 1.3 : 1.15 }) }); }
    return out; })();
  const trafOn = (t, f) => TRAF.filter(f || (() => true)).forEach((v) => { tl.set(v.it, { x: v.x0 }, t - 0.02); vOn(v.it, t, 0.3); });
  const trafOff = (t, f) => TRAF.filter(f || (() => true)).forEach((v) => vOff(v.it, t, 0.3));
  const trafDrive = (t, d, dx, f, ease) => TRAF.filter(f || (() => true)).forEach((v) => tl.to(v.it, { x: "+=" + dx * (v.kind === "bus" ? 0.85 : 1), duration: d, ease: ease || "none" }, t));

  // ── THE GANTRY of five lamps over the highway at x GX: two posts and a beam across the lanes; the lamps hang from the beam,
  //    facing west (the camera finds them from the houses' end, looking east). Lamp i: dark, lit teal / amber / half teal; the
  //    speed and cost lamps carry a frosted ring ("rough") from their In short on ──
  // (seen from the south-east, az near 60: the first lamp, riders, on the left, so it stands at +z)
  const GX = 15.6, GH = 4.3, GZ = [4.4, 2.2, 0, -2.2, -4.4];
  const GANTRY = addU({ kind: "bars", x: 0, y: 0, z: 0, bars: [
    { x: GX, z: -6.2, w: 0.32, d: 0.32, h: GH + 0.5, style: "steelLit", grow: 1 }, { x: GX, z: 6.2, w: 0.32, d: 0.32, h: GH + 0.5, style: "steelLit", grow: 1 },
    bx(GX - 0.18, GH + 0.25, 0, 0.36, 0.4, 12.8, "slate", { grow: 1 })] }, 0, TOTAL);
  const LAMPN = ["riders", "share of trips", "a stop within a walk", "speed", "cost"];
  // (B1 fix, the main session's style check: lamps, not dark boxes. Each is a housing hanging from the beam, a soft metal rim on
  //  its east face round a glass lens; unlit, the lens is smoky glass with a faint warm-grey glow, a lamp waiting to light; lit,
  //  its colour wipes round the lens (the kit's ring, its fill as the lit glass) and it glows teal or amber; "for some trips"
  //  fills half the lens. The answer each lamp will give is its lens's colour (riders teal; share, reach, speed amber; cost half
  //  teal): set once, shown only at its chapter's In short. The speed and cost lamps take a frosted ring, "rough".)
  const LANS = ["teal", "amber", "amber", "amber", "half"], LY = GH - 0.95, LC = LY + 0.6, LFX = GX + 0.31, WK = 0.1;
  const ringU = (o) => addU(Object.assign({ kind: "donut", x: 0, y: 0, z: 0, r: 0.4, w: 0.08, h: 0.06, share: 1, k: 0, on: 0, rot: 90, tilt: 0, style: "rkSteel" }, o), 0, TOTAL);
  // (stage C, the panel's lamp faults: an unlit lens read as lit, the speed lamp as half lit and the cost lamp as half white. Now
  //  three clear states: dark (smoky glass, no highlight; a faint warm rim from a glow BEHIND the housing, which the housing hides
  //  in the middle), the pointer (a dim white light, dimmer than any lit lamp) and lit (the lens in its answer's colour). The frost
  //  of "rough" is only a pale ring round the lamp and a soft halo behind the housing: nothing washes over the glass. A glow in
  //  front of a lens is a camera-facing sprite that cuts through the tilted lens: it whitened half of it, on a diagonal)
  const LAMP = GZ.map((z, i) => { const it = addU({ kind: "bars", x: GX, y: LY, z, bars: [
      { x: 0, z: 0, w: 0.6, d: 1.34, h: 1.2, style: "dim", grow: 1 }] }, 0, TOTAL);                              // the housing
    const bez = ringU({ x: LFX, y: LC, z, r: 0.6, w: 0.12, h: 0.12, share: 0, on: 1, style: "slate" });        // the rim (the kit's ring: slate)
    const glass = ringU({ x: LFX + 0.01, y: LC, z, r: 0.49, w: 0.47, h: 0.04, share: 1, k: 1, on: 1, style: "base" });   // the glass, unlit: smoky
    const lens = ringU({ x: LFX + 0.05, y: LC, z, r: 0.5, w: 0.48, h: 0.04, share: LANS[i] === "half" ? 0.5 : 1, k: 1, on: 0,
      style: LANS[i] === "amber" ? "rkAmber" : "cyan" });                                                          // the glass, lit (on 0 .. 1)
    const W = spot(GX - 0.45, LC, z, 0, TOTAL, { size: 6.5, color: 0xd9cdb8, seed: 30 + i });                    // the warm-grey rim, unlit (behind)
    // (the half lamp's glow is the riders lamp's own, the same size and strength, centred on its lit half: the donut fills
    //  clockwise from the top, its right half facing north, -z; the glow's soft edge stops short of the dark half. Stage C
    //  follow-up: a smaller glow made the lit half read as a dark disc with a teal sliver and a bright dot)
    const G = spot(LFX + 0.3, LC, z - (LANS[i] === "half" ? 0.22 : 0), 0, TOTAL, { size: 3.9, color: 0x35c6e0, seed: 40 });
    const A = spot(LFX + 0.3, LC, z, 0, TOTAL, { size: 3.9, color: 0xffb547, seed: 50 + i });
    const P = spot(LFX + 0.55, LC + 0.1, z, 0, TOTAL, { size: 9.5, color: 0xdfe6ee, seed: 60 + i });          // the pointer: a faint white wash
    // (the half lamp's lit half: the riders lamp's lit lens as it renders, painted on the right half of a disc the lens's size,
    //  centred on the lens, cut out by its alpha (visuals.py: lamp-half.png); turned to face east like the lens, its right half to
    //  the north, -z, as the donut's fill)
    const H = LANS[i] === "half" ? addU({ kind: "photo", a: "t-lamphalf", cut: true, x: LFX + 0.16, y: LC - 0.5, z, w: 1.0, h: 1.0, rot: 90, tilt: 0, on: 0, drop: 0, bright: 1.0 }, 0, TOTAL) : null;
    return { it, bez, glass, lens, W, G, A, P, H, z, i }; });
  // lamp i lights in the colour of its answer (LANS): the colour wipes round its lens, the glow comes up, the warm-grey goes
  const lampLit = (i, t, d) => { const L = LAMP[i], k = LANS[i];
    tl.fromTo(L.lens, { on: 0 }, { on: 1, duration: d || 0.6, ease: "back.out(1.8)", immediateRender: false }, t);
    tl.to(L.W, { on: 0, duration: 0.4 }, t);
    if (k === "amber") tl.to(L.A, { on: 1, duration: 0.5 }, t + 0.1); else if (L.H) tl.to(L.H, { on: 1, duration: 0.5 }, t + 0.1); else tl.to(L.G, { on: 1, duration: 0.5 }, t + 0.1);
    return L; };
  // all five dark again (the close lights them once more, one by one)
  const lampsDark = (t) => LAMP.forEach((L) => { tl.set(L.lens, { on: 0 }, t); tl.set([L.G, L.A], { on: 0 }, t); if (L.H) tl.set(L.H, { on: 0 }, t); tl.set(L.W, { on: WK }, t); });
  // the pointer as a test begins: a dim neutral white light falls on the lamp, twice, and rests on it until tOut (no colour before
  // its answer: teal means yes; dimmer than any lit lamp, so it never reads as an answer; the lamp's name carries the pointing)
  const lampPoint = (i, t, tOut) => { const P = LAMP[i].P;
    [[0, 0.2], [0.22, 0.05], [0.42, 0.22], [0.7, 0.085]].forEach(([dt, v]) => tl.to(P, { on: v, duration: 0.16, ease: "sine.inOut" }, t + dt));
    tl.to(P, { on: 0, duration: 0.5 }, Math.max(t + 1.0, tOut || t + 2.5)); };
  // the frosted ring, "rough": a pale ring drawn round the lamp, with a soft white halo behind the housing; on speed and cost
  const FROST = [3, 4].map((i) => ({ i, ring: ringU({ x: LFX + 0.06, y: LC, z: GZ[i], r: 0.9, w: 0.16, h: 0.1, share: 1, style: "rkSteel" }),
    halo: spot(GX - 0.6, LC, GZ[i], 0, TOTAL, { size: 12, color: 0xe6eef6, seed: 70 + i }) }));
  const FROSTK = 0.42;
  const frostOn = (i, t) => { const R = FROST.find((f) => f.i === i);
    tl.set(R.ring, { on: 1 }, t); tl.fromTo(R.ring, { k: 0 }, { k: 1, duration: 0.8, ease: "power2.inOut", immediateRender: false }, t);
    tl.to(R.halo, { on: FROSTK, duration: 0.6 }, t + 0.2); return R; };
  // "rough" under a frosted lamp (the speed and cost lamps, wherever they show after their In short)
  const roughLab = (i, t0, t1, o) => lab3("<b>rough</b>", GX + 0.3, LY - 0.08, GZ[i], t0, t1, "nmx plate nw " + ((o && o.cls) || ""), { w: 110, dy: (o && o.dy) != null ? o.dy : 6 });
  // every part of the gantry with its height, so it rises as one (hook.6) and is put back where a later scene begins
  const GPARTS = [[GANTRY, 0]].concat(LAMP.flatMap((L) => [[L.it, LY], [L.bez, LC], [L.glass, LC], [L.lens, LC], [L.W, LC], [L.G, LC], [L.A, LC], [L.P, LC + 0.2]].concat(L.H ? [[L.H, LC - 0.5]] : [])),
    FROST.flatMap((f) => [[f.ring, LC], [f.halo, LC]]));
  const gantryRise = (t, d) => GPARTS.forEach(([o, y]) => tl.fromTo(o, { y: y - 6 }, { y, duration: d, ease: "power3.out", immediateRender: false }, t));
  const gantrySet = (t) => GPARTS.forEach(([o, y]) => tl.set(o, { y }, t));
  // (stage C: each name on a dark plate, on one line, so it reads over the houses behind)
  // (1 Dec, the owner: "i barely notice it": larger, brighter names on an edged plate; the long name on two lines so it keeps
  //  clear of its neighbours)
  const lampName = (i, t0, t1, o) => { const nm = LAMPN[i] === "a stop within a walk" ? "a stop<br>within a walk" : LAMPN[i];
    const w = Math.round(Math.max(80, Math.max(...nm.split("<br>").map((x) => x.length)) * 13.5 + 12)) + 36;
    return lab3(nm, GX + 0.3, LY - 0.06, GZ[i], t0, t1, "nm lamp plate nw " + ((o && o.cls) || ""), { w, dy: 10 }); };
  // the camera on the gantry: from the south-east, its five lamps left to right, the road and the hundred beyond
  const CAMG = { tx: GX, ty: GH - 1.4, tz: 0.2, dist: 15.5, az: 62, el: 9 };

  // ── the towers at the east end (the work end of every trip) ──
  const TOWX = 40, TW = [[0, -3.6, 1.6, 6.2], [1.9, -2.0, 1.3, 4.6], [-0.4, -0.6, 1.5, 7.4], [2.0, 0.9, 1.4, 5.4], [0.3, 2.6, 1.7, 4.2], [2.4, 3.6, 1.2, 3.4]];
  // (stage C: a few lit windows on each tower's south and west faces, so they read as offices, not server racks; seeded)
  const TWIN = (() => { const r = V.rng(57), out = [];
    TW.forEach(([dx, z, w, h]) => { for (let k = 0; k < 7; k++) { const f = 0.08 + r() * 0.84, south = r() < 0.6, u = (r() - 0.5) * (w - 0.4);
      if (south) out.push(bx(dx + u - 0.14, h * f, z + w / 2 + 0.005, 0.28, 0.17, 0.02, "rkSteel", { grow: 1 }));
      else out.push(bx(dx - w / 2 - 0.01, h * f, z + u, 0.02, 0.17, 0.28, "rkSteel", { grow: 1 })); } });
    return out; })();
  const TOWERS = addU({ kind: "bars", x: TOWX, y: 0, z: 0, bars: TW.flatMap(([dx, z, w, h]) => [{ x: dx, z, w, d: w, h, style: "slate", grow: 1 },
    ...[0.22, 0.45, 0.68].map((f) => bx(dx - w / 2 - 0.01, h * f, z, w + 0.02, 0.06, w + 0.02, "rkSteel", { grow: 1 }))]).concat(TWIN) }, 0, TOTAL);
  // (stage C, the Indonesian reader's S6: one landmark every Indonesian knows among the boxes, Monas: a slim obelisk on a wide square
  //  base, a cup near the top and a small gold flame)
  // (south-east of the towers, between the highway's end and the rail line: seen beside the cluster from the usual south-west views)
  const MONX = TOWX + 4.2, MONZ = 5.95;
  addU({ kind: "bars", x: MONX, y: 0, z: MONZ, bars: [{ x: 0, z: 0, w: 1.3, d: 1.3, h: 0.22, style: "steelLit", grow: 1 }, { x: 0, z: 0, w: 0.72, d: 0.72, h: 0.5, style: "steelLit", grow: 1 },
    { x: 0, z: 0, w: 0.24, d: 0.24, h: 3.7, style: "steelLit", grow: 1 }, bx(-0.3, 3.7, 0, 0.6, 0.1, 0.6, "slate", { grow: 1 }), { x: 0, z: 0, w: 0.16, d: 0.16, h: 4.05, style: "slate", grow: 1 },
    { x: 0, z: 0, w: 0.12, d: 0.12, h: 4.26, style: "rkAmber", grow: 1 }] }, 0, TOTAL);
  tl.set(spot(MONX, 4.32, MONZ, 0, TOTAL, { size: 2.2, color: 0xffd27a, seed: 58 }), { on: 0.85 }, 0);

  // ── THE STATION: a long platform south of the rail line, six bays along it, each with a gate ──
  const STX0 = 0.6, STDX = 3.4, STZ = 9.2, bayX = (i) => STX0 + i * STDX;
  const SYS = ["krl", "transjakarta", "mrt", "lrt_jakarta", "lrt_jabodebek", "airport_train"];
  // (B1 fix: the station was plain. Now: a row of lights along the platform's edge, a small sign over each bay on two posts, and a
  //  counter over each gate that glows when it counts. No canopy: from above it hid the trains)
  const EDGEN = 18, EDGE0 = STX0 - STDX / 2 + 0.3, EDGEDX = (6 * STDX - 0.6) / (EDGEN - 1);
  const STN = addU({ kind: "bars", x: 0, y: 0, z: 0, bars: [bx(STX0 - STDX / 2 - 0.2, 0, STZ, 6 * STDX + 0.4, 0.22, 2.0, "slate"),
    ...SYS.map((_, i) => bx(bayX(i) - STDX / 2 + 0.12, 0.22, STZ - 1.0, STDX - 0.24, 0.03, 0.06, "rkSteel")),             // each bay's edge line
    ...SYS.map((_, i) => bx(bayX(i) + 0.55, 0.22, STZ + 0.35, 0.08, 0.5, 0.5, "steelLit")),               // gate posts
    ...SYS.map((_, i) => bx(bayX(i) - 0.63, 0.22, STZ + 0.35, 0.08, 0.5, 0.5, "steelLit")),
    ...SYS.flatMap((_, i) => [-0.7, 0.66].map((dx) => bx(bayX(i) + dx, 0.22, STZ - 0.45, 0.05, 1.12, 0.05, "steelLit"))),   // each sign's two posts
    ...Array.from({ length: EDGEN }, (_, k) => bx(EDGE0 + k * EDGEDX - 0.08, 0.22, STZ - 0.9, 0.16, 0.035, 0.09, "rkSteel")),    // the edge lights' fittings
    ] }, 0, TOTAL);
  const EDGEL = Array.from({ length: EDGEN }, (_, k) => spot(EDGE0 + k * EDGEDX, 0.3, STZ - 0.9, 0, TOTAL, { size: 1.0, color: 0xfff1d6, seed: 80 + k }));
  const GATE = SYS.map((_, i) => addU({ kind: "bars", x: bayX(i), y: 0.22, z: STZ + 0.35, bars: [bx(-0.55, 0.22, 0, 1.1, 0.05, 0.05, "rkSteel"), bx(-0.55, 0.35, 0, 1.1, 0.05, 0.05, "rkSteel")] }, 0, TOTAL));
  const GGLOW = SYS.map((_, i) => spot(bayX(i), 0.98, STZ + 0.4, 0, TOTAL, { size: 2.0, color: 0x7fe9ff, seed: 100 + i }));
  const gateGlow = (i, t, k) => { tl.to(GGLOW[i], { on: k || 0.9, duration: 0.08 }, t); tl.to(GGLOW[i], { on: 0.15, duration: 0.3 }, t + 0.1); };
  const gateGlowOff = (t) => tl.to(GGLOW, { on: 0, duration: 0.3 }, t);
  const stationOn = (t, d) => { tl.to(STN.bars, { grow: 1, duration: d || 0.6, ease: "power2.out", stagger: 0.01 }, t); tl.to(GATE.flatMap((g) => g.bars), { grow: 1, duration: 0.4, stagger: 0.02 }, t + 0.3);
    tl.to(EDGEL, { on: 0.75, duration: 0.3, stagger: 0.03 }, t + 0.3); };
  const stationOff = (t, d) => { tl.to(STN.bars.concat(GATE.flatMap((g) => g.bars)), { grow: 0, duration: d || 0.5, ease: "power2.in" }, t); tl.to(EDGEL.concat(GGLOW), { on: 0, duration: d || 0.5 }, t); };
  // the signs over the bays, in the order of the bays (TransJakarta at the west end, on its busway; the trains along the rail)
  // (stage C: the sixth sign carries the name people use, KA BANDARA; the label under it glosses it, "the airport train")
  const SIGNS = ["TRANSJAKARTA", "KRL", "MRT", "LRT JAKARTA", "LRT JABODEBEK", "KA BANDARA"];
  const stationSigns = (t0, t1, only) => SIGNS.map((n, i) => (only && !only.includes(i)) ? null :
    board([n], { x: bayX(i) - 0.02, y: 1.47, z: STZ - 0.45, w: 1.58, h: 0.34, depth: 0.06, tilt: 0, bg: "#0E1A24", fg: "#9FE9FF", drop: 0.7 }, t0 + i * 0.05, t1));

  // ── THE STAIRCASE of light (chapter 4, glimpsed in hook.7 and riders.7): ten yearly steps from 2019 to 2029 rising to the
  //    master plan's 60% (equal steps from Jakarta's 2019 share), to scale: KS units a percentage point ──
  // (stage C, the panel's M5: it was a royal-blue wall, the most saturated thing in the video, and the yearly bars in front of it lost
  //  their contrast. Now dark steps, near the floor's own navy, each with only its top front edge lit; the 2029 platform pale)
  const KS = 0.085, SX0 = 23.5, SDX = 1.25, SZ = 11.5, STEPS = Array.from({ length: 11 }, (_, i) => F("share_2019") + (F("target_pct") - F("share_2019")) * i / 10);
  const STAIR = addU({ kind: "bars", x: 0, y: 0, z: 0, bars: STEPS.flatMap((v, i) => { const d = i === 10 ? 3.2 : 2.2;
    return [bx(SX0 + i * SDX, 0, SZ, SDX - 0.04, v * KS, d, i === 10 ? "carGrey" : "dim", { laser: false }),
      bx(SX0 + i * SDX, v * KS, SZ + d / 2 - 0.04, SDX - 0.04, 0.03, 0.07, i === 10 ? "steelLit" : "rkSteel")]; }) }, 0, TOTAL);
  const stairsUp = (t, d) => tl.to(STAIR.bars, { grow: 1, duration: 0.5, ease: "power2.out", stagger: (d || 1.4) / 22 }, t);
  const stairsDown = (t) => tl.to(STAIR.bars, { grow: 0, duration: 0.4, ease: "power2.in" }, t);
  const STAIRTOP = [SX0 + 10 * SDX + SDX / 2, STEPS[10] * KS, SZ];

  // ── the air over the road and the towers: two layers, never named in the hook (B1 fix: they read as blurred blobs). VEIL is
  //    the gas: a smooth translucent sheet lying over the road and the towers' lower floors (many faint soft dots that merge),
  //    which thins; MOTES is the fine dust: a fine grain of tiny specks through the whole air, which stays. Neither is coloured
  //    (grey, the kit's gas) ──
  const VEIL = addU({ kind: "gas", mode: "field", color: "grey", n: 10000, x: TOWX - 4, z: 0, box: [30, 3.2, 17], size: 3.8, t: 0, on: 0, alpha: 0.016, seed: 9 }, 0, TOTAL);
  clock(VEIL, 0, TOTAL);
  const MOTES = [addU({ kind: "gas", mode: "field", color: "grey", n: 2600, x: TOWX - 3, z: 0, box: [28, 9.5, 17], size: 0.2, t: 0, on: 0, alpha: 0.7, seed: 17 }, 0, TOTAL)];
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
    // (stage C, the panel's M20: the three suggestions were a 90 px streak and a small clock over a still map. Each now has its own
    //  picture in the right half, about 330 px tall, cleared before the next: two headlights pulling out side by side; a coin
    //  dropping at a fare gate and a pump's counter running; a queue of tail lights under a sweeping clock. Drawn, not data: no
    //  number in them)
    const S0 = UN["Jakarta Selatan"];
    const VX = 1300, VY = 206, VW = 440, VH = 330, VPX = VX + VW / 2, VPY = VY + VH * 0.42, BOT = VY + VH;
    const vign = (t0, t1, id) => { const g = layer(t0, t1, "zoom"), defs = svgEl("defs", {}, g);
      const cp = svgEl("clipPath", { id: "vgc-" + id }, defs); svgEl("rect", { x: VX, y: VY, width: VW, height: VH, rx: 28 }, cp);
      svgEl("rect", { x: VX - 6, y: VY - 6, width: VW + 12, height: VH + 12, rx: 32, class: "vg-halo" }, g);
      const inner = svgEl("g", { "clip-path": "url(#vgc-" + id + ")" }, g);
      return { g, defs, inner, id, rim: () => svgEl("rect", { x: VX, y: VY, width: VW, height: VH, rx: 28, class: "vg-rim" }, g) }; };
    const stops = (el0, ss) => ss.forEach(([o, c, a]) => svgEl("stop", { offset: o, "stop-color": c, "stop-opacity": a == null ? 1 : a }, el0));
    const lgrad = (v, k, ss, x2, y2) => { const id = v.id + "-" + k; stops(svgEl("linearGradient", { id, x1: 0, y1: 0, x2: x2 == null ? 0 : x2, y2: y2 == null ? 1 : y2 }, v.defs), ss); return "url(#" + id + ")"; };
    const rgrad = (v, k, ss) => { const id = v.id + "-" + k; stops(svgEl("radialGradient", { id }, v.defs), ss); return "url(#" + id + ")"; };
    const glow = (v, k, col) => rgrad(v, k, [[0, col, 0.85], [0.35, col, 0.32], [1, col, 0]]);
    // a night street in one-point perspective: the sky with the city's glow, a far skyline, a road of three lanes running to the
    // vanishing point; laneAt(f, u): where lane f (0 left .. 1 right) is at depth u (0 the vanishing point .. 1 the near edge)
    const laneAt = (f, u) => [VPX - 16 + 32 * f + ((VX - 70 + (VW + 140) * f) - (VPX - 16 + 32 * f)) * u, VPY + (BOT - VPY) * u];
    const street = (v) => {
      svgEl("rect", { x: VX, y: VY, width: VW, height: VH, fill: lgrad(v, "sky", [[0, "#04080f"], [0.4, "#111c30"], [0.42, "#0a0f17"], [1, "#0a0f17"]]) }, v.inner);
      svgEl("ellipse", { cx: VPX, cy: VPY, rx: 240, ry: 46, fill: rgrad(v, "cg", [[0, "#ffd49a", 0.3], [1, "#ffd49a", 0]]) }, v.inner);
      [[-196, 44, 26], [-160, 70, 22], [-128, 34, 20], [-96, 88, 26], [-62, 52, 18], [-30, 30, 16], [36, 40, 18], [70, 96, 24], [104, 58, 20], [140, 76, 26], [178, 40, 22], [206, 60, 18]]
        .forEach(([dx, h, w], k) => { svgEl("rect", { x: VPX + dx - w / 2, y: VPY - h, width: w, height: h, fill: "#0e1727" }, v.inner);
          if (k % 3 !== 1) svgEl("rect", { x: VPX + dx - 3, y: VPY - h + 10 + (k % 4) * 7, width: 5, height: 4, fill: "#ffe3b0", opacity: 0.55 }, v.inner); });
      const [a0, a1] = [laneAt(0, 0), laneAt(1, 0)], [b0, b1] = [laneAt(0, 1), laneAt(1, 1)];
      svgEl("polygon", { points: `${a0[0]},${a0[1]} ${a1[0]},${a1[1]} ${b1[0]},${b1[1]} ${b0[0]},${b0[1]}`, fill: lgrad(v, "road", [[0, "#0d121a"], [1, "#2b323d"]]) }, v.inner);
      [0, 1].forEach((f) => { const p = laneAt(f, 0), q = laneAt(f, 1); svgEl("line", { x1: p[0], y1: p[1], x2: q[0], y2: q[1], class: "vg-edge" }, v.inner); });
      [1 / 3, 2 / 3].forEach((f) => { const p = laneAt(f, 0.02), q = laneAt(f, 1); svgEl("line", { x1: p[0], y1: p[1], x2: q[0], y2: q[1], class: "vg-lane" }, v.inner); }); };
    // a moving thing on the street: a group drawn round its foot (0, 0) at full size, put at lane f and depth u, scaled with u
    // (its transform attribute, tweened as a string: GSAP's x/y/scale on these groups did not show)
    const atLane = (f, u) => { const [x, y] = laneAt(f, u); return { attr: { transform: `translate(${x.toFixed(1)} ${y.toFixed(1)}) scale(${u.toFixed(3)})` } }; };
    // hook.2 · two headlights pulling out side by side: a motorbike's single lamp (amber) and a bus's pair (teal), coming on
    const t2a = at("hook.2", 0.05), t3a = at("hook.3", -0.12), tGo2 = wx("hook.2", "bus", -0.1);
    const V2 = vign(t2a, t3a, "v2"); street(V2);
    const MOTO = svgEl("g", {}, V2.inner), BUS = svgEl("g", {}, V2.inner);
    svgEl("ellipse", { cx: 0, cy: 6, rx: 60, ry: 12, fill: glow(V2, "mp", "#ffcf7a") }, MOTO);
    svgEl("rect", { x: -9, y: -40, width: 18, height: 40, rx: 8, fill: "#151b24" }, MOTO);                             // the front wheel
    svgEl("path", { d: "M -21 -34 L 21 -34 L 17 -86 L -17 -86 Z", fill: "#1d2633" }, MOTO);                              // the apron
    svgEl("path", { d: "M -21 -34 L -27 -62 L -18 -84 L -17 -86 Z M 21 -34 L 27 -62 L 18 -84 L 17 -86 Z", fill: "#e9a23b" }, MOTO);   // the body panel's sides
    svgEl("rect", { x: -34, y: -98, width: 68, height: 6, rx: 3, fill: "#6f7c8c" }, MOTO);                               // the handlebar
    svgEl("circle", { cx: 0, cy: -78, r: 60, fill: glow(V2, "mg", "#ffd68a") }, MOTO);
    svgEl("circle", { cx: 0, cy: -78, r: 9, fill: "#fff6e2" }, MOTO);
    svgEl("ellipse", { cx: 0, cy: 8, rx: 150, ry: 16, fill: glow(V2, "bp", "#9fe9ff") }, BUS);
    svgEl("rect", { x: -78, y: -214, width: 156, height: 214, rx: 14, fill: "#1a2431" }, BUS);
    svgEl("rect", { x: -68, y: -200, width: 136, height: 84, rx: 8, fill: lgrad(V2, "ws", [[0, "#1f6f82"], [1, "#0d2a35"]]) }, BUS);     // the windscreen
    svgEl("rect", { x: -50, y: -210, width: 100, height: 9, rx: 3, fill: "#5fe3fb" }, BUS);                               // its sign
    svgEl("rect", { x: -78, y: -20, width: 156, height: 20, rx: 6, fill: "#10161f" }, BUS);
    [-52, 52].forEach((dx, k) => { svgEl("circle", { cx: dx, cy: -42, r: 54, fill: glow(V2, "bh" + k, "#c9f6ff") }, BUS); svgEl("circle", { cx: dx, cy: -42, r: 10, fill: "#f2fdff" }, BUS); });
    // (the two start side by side by the far end, at a stop; on "bus" they pull out together and come on)
    tl.set(MOTO, atLane(0.5, 0.2), 0); tl.set(BUS, atLane(0.83, 0.2), 0);
    tl.to(MOTO, Object.assign(atLane(0.5, 0.96), { duration: t3a - 0.3 - tGo2, ease: "power2.in" }), tGo2);
    tl.to(BUS, Object.assign(atLane(0.83, 0.9), { duration: t3a - 0.3 - tGo2, ease: "power2.in" }), tGo2);
    V2.rim();
    // hook.3 · a coin drops at a fare gate; beside it a fuel pump's counter runs (its segments, no digits)
    const t4a = at("hook.4", -0.12);
    const V3 = vign(t3a, t4a, "v3");
    svgEl("rect", { x: VX, y: VY, width: VW, height: VH, fill: lgrad(V3, "bg", [[0, "#070c15"], [0.62, "#121b2b"], [0.63, "#0e141d"], [1, "#1c232e"]]) }, V3.inner);
    svgEl("ellipse", { cx: VX + 130, cy: VY + 268, rx: 120, ry: 22, fill: glow(V3, "fp", "#7fe9ff") }, V3.inner);
    svgEl("ellipse", { cx: VX + 318, cy: VY + 270, rx: 110, ry: 22, fill: glow(V3, "pp", "#ffc46a") }, V3.inner);
    // the fare gate: a cabinet seen a little from above, its reader lit teal, a glass flap that opens as the coin goes in
    const FGx = VX + 92, FGy = VY + 262;
    svgEl("path", { d: `M ${FGx} ${FGy} L ${FGx} ${FGy - 120} L ${FGx + 70} ${FGy - 120} L ${FGx + 70} ${FGy} Z`, fill: "#2a3646" }, V3.inner);
    svgEl("path", { d: `M ${FGx} ${FGy - 120} L ${FGx + 22} ${FGy - 138} L ${FGx + 92} ${FGy - 138} L ${FGx + 70} ${FGy - 120} Z`, fill: "#3b4a5e" }, V3.inner);
    svgEl("path", { d: `M ${FGx + 70} ${FGy} L ${FGx + 70} ${FGy - 120} L ${FGx + 92} ${FGy - 138} L ${FGx + 92} ${FGy - 18} Z`, fill: "#1c2633" }, V3.inner);
    svgEl("rect", { x: FGx + 30, y: FGy - 133, width: 34, height: 6, rx: 2, fill: "#0b1118" }, V3.inner);                 // the slot
    const READ = svgEl("rect", { x: FGx + 12, y: FGy - 104, width: 46, height: 26, rx: 5, fill: "#35c6e0" }, V3.inner);
    const RFL = svgEl("circle", { cx: FGx + 35, cy: FGy - 91, r: 70, fill: glow(V3, "rf", "#7fe9ff"), opacity: 0 }, V3.inner);
    const FLAP = svgEl("rect", { x: FGx + 92, y: FGy - 96, width: 66, height: 58, rx: 6, fill: "#7fe9ff", opacity: 0.32, stroke: "#bff4ff", "stroke-width": 2 }, V3.inner);
    V.origin(FLAP, `${FGx + 92} ${FGy - 67}`);
    const COIN = svgEl("ellipse", { cx: FGx + 47, cy: FGy - 250, rx: 15, ry: 15, fill: "#f2c14e", stroke: "#a9781c", "stroke-width": 3 }, V3.inner);
    const tCoin = t3a + 0.1;
    tl.fromTo(COIN, { attr: { cy: FGy - 250 } }, { attr: { cy: FGy - 136 }, duration: 0.42, ease: "power2.in", immediateRender: false }, tCoin);
    [[0, 15], [0.12, 4], [0.24, 14], [0.36, 3]].forEach(([dt, ry]) => tl.to(COIN, { attr: { ry }, duration: 0.12, ease: "none" }, tCoin + dt));
    tl.to(COIN, { attr: { ry: 2 }, opacity: 0, duration: 0.12 }, tCoin + 0.42);
    tl.fromTo(RFL, { opacity: 0 }, { opacity: 1, duration: 0.1, immediateRender: false }, tCoin + 0.45); tl.to(RFL, { opacity: 0.35, duration: 0.5 }, tCoin + 0.6);
    tl.fromTo(FLAP, { scaleX: 1 }, { scaleX: 0.12, duration: 0.35, ease: "power2.out", immediateRender: false }, tCoin + 0.5);
    // the fuel pump: a tall body, its display lit amber, a hose to the nozzle in its holster; the display's segments run
    const PX = VX + 280, PY = VY + 266;
    svgEl("path", { d: `M ${PX} ${PY} L ${PX} ${PY - 176} Q ${PX} ${PY - 192} ${PX + 16} ${PY - 192} L ${PX + 76} ${PY - 192} Q ${PX + 92} ${PY - 192} ${PX + 92} ${PY - 176} L ${PX + 92} ${PY} Z`, fill: "#2a3646" }, V3.inner);
    svgEl("rect", { x: PX + 10, y: PY - 176, width: 72, height: 46, rx: 6, fill: "#1a1206" }, V3.inner);
    svgEl("circle", { cx: PX + 46, cy: PY - 153, r: 64, fill: glow(V3, "dg", "#ffb547"), opacity: 0.55 }, V3.inner);
    const SEG = Array.from({ length: 6 }, (_, k) => svgEl("rect", { x: PX + 16 + k * 10.5, y: PY - 166, width: 8, height: 26, rx: 2, fill: "#ffb547", opacity: 0.18 }, V3.inner));
    svgEl("rect", { x: PX + 92, y: PY - 120, width: 16, height: 40, rx: 4, fill: "#1c2633" }, V3.inner);
    svgEl("path", { d: `M ${PX + 100} ${PY - 80} C ${PX + 136} ${PY - 40}, ${PX + 130} ${PY + 6}, ${PX + 96} ${PY - 6}`, fill: "none", stroke: "#111821", "stroke-width": 7, "stroke-linecap": "round" }, V3.inner);
    for (let q = 0, t = t3a + 0.15; t < t4a - 0.05; q++, t += 0.085) SEG.forEach((s, k) => tl.set(s, { opacity: k <= q % 7 ? 0.95 : 0.18 }, t));
    V3.rim();
    // hook.4 · a queue of tail lights standing still, and a clock's hand sweeping over it
    const tJam = wx("hook.4", "jams", -0.4);
    const V4 = vign(t4a, tBox, "v4"); street(V4);
    const QUEUE = [[0.18, 0.95], [0.5, 0.93], [0.82, 0.97], [0.17, 0.72], [0.5, 0.7], [0.83, 0.74], [0.17, 0.55], [0.5, 0.53], [0.82, 0.57], [0.17, 0.42], [0.5, 0.41], [0.82, 0.44],
      [0.17, 0.32], [0.5, 0.31], [0.83, 0.34], [0.17, 0.24], [0.5, 0.24], [0.83, 0.26], [0.17, 0.18], [0.5, 0.17], [0.83, 0.19]];
    const TLS = [];
    QUEUE.forEach(([f, u], k) => { const g = svgEl("g", {}, V4.inner), w = 64 + (k % 3 === 1 ? 26 : 0);
      svgEl("rect", { x: -w / 2, y: -66, width: w, height: 58, rx: 10, fill: "#151d29" }, g);
      [-1, 1].forEach((s) => { svgEl("circle", { cx: s * (w / 2 - 9), cy: -26, r: 26, fill: glow(V4, "tl" + k + s, "#ffb547") }, g);
        TLS.push(svgEl("rect", { x: s * (w / 2 - 9) - 7, y: -30, width: 14, height: 8, rx: 3, fill: "#ffcf7a" }, g)); });
      tl.set(g, atLane(f, u), 0); });
    // (back to front, so the near ones cover the far ones)
    [...V4.inner.children].slice(-QUEUE.length).reverse().forEach((g) => V4.inner.appendChild(g));
    TLS.forEach((r, k) => tl.fromTo(r, { opacity: 0.75 }, { opacity: 1, duration: 0.5, ease: "sine.inOut", yoyo: true, repeat: 3, immediateRender: false }, t4a + 0.2 + (k % 5) * 0.11));
    const K4 = clockFace(V4.g, VX + VW - 70, VY + 72, 42);
    K4.set(5, 0, 0); K4.run(5, 6.5, tJam - 0.2, tBox - tJam - 0.2);
    V4.rim();

    // ── hook.5 · the premise: the thirteen tiles outlined and named; on "4.4" lines of light from where people live to where
    //    they work or study, each as wide as the number who make the trip; the camera rises to hold all thirteen ──
    const t5 = at("hook.5"), tCity = wx("hook.5", "cities", -0.2), t44 = wx("hook.5", "4.4", -0.1), t6 = at("hook.6");
    camR(tBox, t44 - tBox, { camLon: JX + 0.02, camLat: -7.24, camAlt: 0.62, tgtLon: JX, tgtLat: -6.40, fov: 34 }, "power2.inOut");
    camR(t44, t6 - t44 + 0.2, { camLon: JX + 0.04, camLat: -7.2, camAlt: 0.72, tgtLon: JX + 0.01, tgtLat: -6.41 }, "sine.inOut");
    tl.to(RL, { borders: 1, duration: 0.8, ease: "power2.out" }, tCity);
    tl.to(RL, { night: 0.6, duration: 3, ease: "sine.inOut" }, t5);
    D.units.forEach((u, i) => unitName(u.code, tCity + 0.05 * i, t6 + 0.4));
    // (stage C, the panel's M18: every line looked the same width and the brightest knot was in the east. Now each line's width is
    //  in proportion to its commuters, on a wide scale (linear, not square root), and its light too, so the largest, Depok to South
    //  Jakarta, is plainly the widest; it brightens again when its name comes, and the name is tied to it by a leader)
    const FLW = D.flows.filter((f) => f.n >= 30000), NMAX = D.flows[0].n;
    if (FLW[0].n !== NMAX || FLW[0].n !== F("largest_n")) throw new Error("the largest flow is no longer the first");
    const mixC = (a, b, t) => [16, 8, 0].reduce((c, s) => c + (Math.round(((a >> s) & 255) + (((b >> s) & 255) - ((a >> s) & 255)) * t) << s), 0);
    FLW.forEach((f, i) => { const d = Math.hypot(f.lon1 - f.lon0, f.lat1 - f.lat0), u = f.n / NMAX;
      const A = arc("flow-" + i, f.lon0, f.lat0, f.lon1, f.lat1, { lift: d * 0.16, r: 0.0075 * u, color: i === 0 ? 0x9fe9ff : mixC(0x123c4a, 0x47b8d4, u) });
      tl.to(A, { k: 1, duration: 1.1, ease: "power2.out" }, t44 + 0.25 + i * 0.07);
      tl.to(A, { k: 0, duration: 0.6 }, t6 + 0.2); });
    const F0 = FLW[0], d0 = Math.hypot(F0.lon1 - F0.lon0, F0.lat1 - F0.lat0), tLarge = t44 + 1.6;
    const HI = arc("flow-hi", F0.lon0, F0.lat0, F0.lon1, F0.lat1, { lift: d0 * 0.16, r: 0.0075 * 0.62, color: 0xe2fbff });
    tl.to(HI, { k: 1, duration: 0.7, ease: "power2.out" }, tLarge - 0.2); tl.to(HI, { k: 0, duration: 0.6 }, t6 + 0.2);
    const m5 = scene(t44 - 0.2, t6 + 0.4, "cut");
    tag(m5, "Commuters, every day", "<b>" + (F("commuters") / 1e6).toFixed(1) + " million</b><em>cross into another city or regency (kota or kabupaten) for work or school · BPS, " + F("survey_year") + "</em>",
      LX, 112, t44 + 0.2, t6 + 0.2, { cls: "big plate", w: 600 });
    credit(tCity + 0.3, t6 + 0.2, "Commuters: " + D.credits.bps + " · " + D.credits.map);
    // the widest line: Depok to South Jakarta, named once it is drawn, the name tied to the line's top by a leader
    const LDX = 200, LDY = 130;
    place(leader(LDX, LDY, 0, 26) + "<small>the largest flow</small>" + F("largest_from") + " to " + F("largest_to"), (F0.lon0 + F0.lon1) / 2, (F0.lat0 + F0.lat1) / 2,
      tLarge, t6 + 0.2, { cls: "plate tl nw", w: 330, dx: LDX, dy: LDY, alt: 0.04 + d0 * 0.08 });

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
    gantryRise(tAny - 0.9, 1.2);
    LAMP.forEach((L, i) => tl.to(L.W, { on: WK, duration: 0.6 }, tAny + 0.2 + i * 0.12));                  // the lamps, waiting to light
    [tRid, tSh, tWk, tSp, tCo].forEach((t, i) => lampName(i, t, t7 - 0.35));
    // (1 Dec, the owner: the sign on the beam was hidden behind the lamps: now a plate above the beam, over the middle lamp)
    lab3("set before measuring", GX + 0.3, GH + 0.95, GZ[2], tCo + 0.5, t7 - 0.2, "nm kick plate nw", { w: 380, dy: -6 });
    credit(tCut + 0.6, t7 - 0.25, "The five tests and their wordings: the study's plan, written before any result (October 2026)");
    studioOff(t7, 0.3);
    gantrySet(t7);

    // ── hook.7 · the glimpse of chapters 3 and 4: a train and a bus pull into the station; beads of light pass its gates; a lit bar
    //    rises past its glass outline of 2019; on "asks for more" a staircase of light rises behind into the dark, toward a far
    //    platform; the shot leaves before any share is shown ──
    const t8 = at("hook.8", 0.3), tAsk = wx("hook.7", "asks", -0.2), tMore7 = wx("hook.7", "riders", -0.3);
    studioOn(t7 + 0.05, { tx: 6.0, ty: 1.0, tz: 8.6, dist: 17, az: 14, el: 16, night: 0.45 }, 0.32);
    veilLight(t7 + 0.1, { k: 0.4, in: 0.2, out: 0.45 });
    stationOn(t7 - 0.02, 0.01); stationSigns(t7 + 0.2, t8);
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
    const t9 = at("hook.9", 0.3), tMoto8 = wx("hook.8", "motorbike", -0.3), tOj8 = wx("hook.8", "ojek", -0.3), tFew = wx("hook.8", "Few", -0.2), tMost = tFew + 1.3;
    studioOn(t8 + 0.05, { tx: -9, ty: 0.6, tz: 0.6, dist: 27, az: -6, el: 32, night: 0.45 }, 0.32);
    veilLight(t8 + 0.1, { k: 0.4, in: 0.2, out: 0.45 });
    // (B1 fix: in the widest shot the motorbikes were specks; the camera now comes in low and rides with them to the towers)
    camU(tMoto8 - 0.3, 0.9, { tx: -8, ty: 0.4, tz: 1.6, dist: 12.5, az: -24, el: 17 }, "power2.inOut");
    camU(tMoto8 + 0.6, tOj8 - tMoto8 - 0.8, { tx: 29, ty: 0.5, tz: 0.8, dist: 13.5, az: -16, el: 18 }, "sine.inOut");    // with the motorbikes, to the towers
    const STILLH = HOUSES[3 * HCOLS + 15];
    camU(tMost - 0.4, 1.6, { tx: -9, ty: 0.6, tz: 0.6, dist: 26, az: -4, el: 30 }, "power2.inOut");                     // back: most lights have not moved
    camU(tMost + 1.25, t9 - 0.4 - tMost - 1.25, { tx: STILLH.door[0], ty: 0.35, tz: STILLH.door[2], dist: 6.5, az: -14, el: 14 }, "sine.inOut");
    const OWN8 = HUN.filter((v) => v.col === "amber"), REST8 = HUN.filter((v) => v.col !== "amber");
    REST8.forEach((v) => vOff(v.it, t8 + 0.02, 0.01));
    OWN8.forEach((v, k) => { const t = tMoto8 + (19 - v.H.c) * 0.05 + v.H.r * 0.03, z1 = laneZ(v.H.r);
      tl.to(v.it, { z: z1, duration: 0.25 }, t); tl.to(v.it, { x: TOWX - 5 - (k % 4) * 0.6, z: laneC((k * 3) % NL) * 0.9, duration: 2.6 + (19 - v.H.c) * 0.03, ease: "power1.inOut" }, t + 0.2); });
    // the bus and train trips of the same hundred: a teal light at every door; eight arrive with the motorbikes, fifty-three well
    // after; thirty-nine never move (the split the race of chapter 6 draws: F race_* and w4)
    const NFAST = Math.round(F("w4_pct")), NNONE = Math.round(F("w4_noroute")), NSLOW = HN - NFAST - NNONE;
    const ordT = Array.from({ length: HN }, (_, i) => i), rT = V.rng(77);
    for (let i = HN - 1; i > 0; i--) { const j = Math.floor(rT() * (i + 1)); [ordT[i], ordT[j]] = [ordT[j], ordT[i]]; }
    // (an ojek at one of the doors, on "ojek": it waits there and leaves with that door's light)
    if (ordT.slice(0, NFAST + NSLOW).includes(STILLH.i)) { const a = ordT.indexOf(STILLH.i), b = HN - 1; [ordT[a], ordT[b]] = [ordT[b], ordT[a]]; }
    const HO8 = HOUSES[ordT.slice(NFAST, NFAST + NSLOW).find((h) => HOUSES[h].r === 4 && HOUSES[h].c > 2 && HOUSES[h].c < 17) ?? ordT[NFAST]], kO8 = ordT.indexOf(HO8.i);
    const OJ8 = veh("ojek", "teal", HO8.door[0] - 3.2, laneZ(HO8.r), t8, t9, { s: 1.4 }); vSet(OJ8, tOj8 - 0.2);
    tl.to(OJ8, { x: HO8.door[0] + 0.1, duration: 0.9, ease: "power2.out" }, tOj8);
    tl.to(OJ8, { x: HO8.door[0] + 8, duration: 1.6, ease: "power1.in" }, tFew + 0.5);
    camU(tOj8 - 0.15, 1.1, { tx: HO8.door[0] + 0.4, ty: 0.4, tz: laneZ(HO8.r), dist: 9, az: -18, el: 20 }, "power2.inOut");
    camU(tOj8 + 1.0, tFew - tOj8 - 0.1, { az: -10, dist: 8.6 }, "sine.inOut");
    const TL8 = HOUSES.map((H) => addU({ kind: "lights", n: 1, w: 0, d: 0, x: H.door[0], y: 0.2, z: H.door[2] + 0.2, size: 3.0, color: 0x35c6e0, k: 1, t: 0, on: 0, seed: 5 + H.i }, t8, t9));
    TL8.forEach((L, i) => tl.to(L, { on: 0.95, duration: 0.4 }, t8 + 0.4 + (i % 10) * 0.02));
    ordT.forEach((h, k) => { const L = TL8[h], H = HOUSES[h]; if (k >= NFAST + NSLOW) return;
      const t = k < NFAST ? tMoto8 + 0.4 + k * 0.2 : tFew + 0.6 + (k - NFAST) * 0.03, d = k < NFAST ? 2.8 : 3.4;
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
    const LR = box(m10, "lamprow plate", LAMPN.map((n) => '<span class="lmp"><i></i>' + n + "</span>").join(""), LX, 548, 1100);   // (on a dark plate: clear of the lights)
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
    // (B1 fix: a light, translucent highlight, the map and its lights showing through; the borders of the two glow faintly)
    tl.set(RL, { hot: ["Kota Depok", "Jakarta Selatan"] }, tCr - 0.05); tl.to(RL, { hotK: 0.1, duration: 0.5 }, tCr + 1.0);
    heatOn(tCr + 1.0, "c2-cross", { "Kota Depok": [215, 236, 248, 0.34], "Jakarta Selatan": [215, 236, 248, 0.34] }, 0.5);
    const C2b = arc("c2-in", EJ.lon - 0.03, EJ.lat + 0.03, EJ.lon + 0.025, EJ.lat - 0.01, { lift: 0.006, r: 0.0018, color: 0x8a99ad });
    tl.to(C2b, { k: 1, duration: 1.0 }, wx("commute.2", "work", -0.2));
    const m2 = scene(t2, t3 + 0.2, "cut");
    tag(m2, "A commuter", "crosses into another city or regency, every day", LX, 112, tCr + 0.2, tReg - 0.2, { cls: "plate", w: 600 });
    place("not counted", EJ.lon + 0.03, EJ.lat - 0.01, wx("commute.2", "school.", -0.4), tReg, { cls: "plate grey tl", w: 200, dx: 16, alt: 0.006 });
    // (stage C, the Indonesian reader's S11: the crossing's two places named while the light crosses)
    place("Depok", DP.lon, DP.lat, tCr + 0.1, tReg - 0.2, { cls: "plate mid nw", w: 110, dx: -55, dy: 14, alt: 0.006 });
    place("South Jakarta", SJ.lon, SJ.lat, tCr + 0.5, tReg - 0.2, { cls: "plate mid nw", w: 190, dx: -95, dy: -52, alt: 0.006 });
    tl.to([C2, C2b], { k: 0, duration: 0.5 }, tReg - 0.2); tl.to(RL, { hotK: 0, duration: 0.3 }, tReg - 0.2); heatOff(tReg - 0.2, 0.3);
    const BC = UN["Kota Bogor"], BR = UN["Bogor"];
    camR(tReg - 0.2, t3 - tReg + 0.4, { camLon: BC.lon + 0.06, camLat: -7.18, camAlt: 0.38, tgtLon: BC.lon - 0.02, tgtLat: -6.56 }, "sine.inOut");
    // (B1 fix: the regency was an opaque ochre wash; now a light warm glow over the regency and a paler, brighter one over the
    //  city, so the satellite map and the lights show through and the two read apart; their borders glow faintly)
    tl.set(RL, { hot: ["Kota Bogor", "Bogor"] }, tReg + 0.15); tl.to(RL, { hotK: 0.08, duration: 0.5 }, tReg + 0.2);
    heatOn(tReg + 0.2, "c2-bogor", { Bogor: [255, 222, 168, 0.13], "Kota Bogor": [205, 242, 255, 0.42] }, 0.5);
    place("Bogor <b>city</b>", BC.lon, BC.lat, tReg + 0.3, t3 + 0.1, { cls: "plate mid", w: 180, dx: -90, dy: -40, alt: 0.006 });
    place("Bogor <b>regency</b>", BR.lon - 0.12, BR.lat - 0.04, tReg + 0.5, t3 + 0.1, { cls: "plate mid", w: 220, dx: -110, dy: -40, alt: 0.006 });
    tag(m2, "Regency (kabupaten)", "a district at the same level as a city", LX, 112, tReg + 0.25, t3 + 0.1, { cls: "plate", w: 560 });
    tl.to(RL, { hotK: 0, duration: 0.4 }, t3 - 0.1); heatOff(t3 - 0.1);
    // ── commute.3 · the clock runs from 5:00 to 7:00; the lights of the commute stream into Jakarta, each 2,500 people; a ring
    //    round the clock fills to 52%; the four names around Jakarta light their letters, BO · DE · TA · BEK ──
    const tSev = wx("commute.3", "seven", -0.3), tLeft = wx("commute.3", "left", 0), JK = D.units.filter((u) => u.jakarta).map((u) => u.code);
    camR(t3 - 0.2, t4 - t3, { camLon: JX + 0.06, camLat: -7.1, camAlt: 0.58, tgtLon: JX, tgtLat: -6.3 }, "sine.inOut");
    CK.run(5, 7, tSev, 3.2); CK.ring(F("before7_pct") / 100, tSev + 0.4, 2.8);
    [["5:00", 0], ["5:30", 0.8], ["6:00", 1.6], ["6:30", 2.4], ["7:00", 3.2]].forEach(([s, d]) => tl.set(CKT, { textContent: s }, tSev + d));
    // (stage C, the statistician's S1: the 52% is of all 4.4 million commuters, not of the 1.5 million into Jakarta: said so, big)
    const CKL = svgEl("g", {}, gK);
    T(CKL, 1680, 736, Math.round(F("before7_pct")) + "%", "clk-big", "middle");
    T(CKL, 1680, 772, "of all " + (F("commuters") / 1e6).toFixed(1) + " million commuters", "clk-l", "middle");
    T(CKL, 1680, 802, "have left home", "clk-l", "middle");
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
    // (stage C, the panel's M18: as wide as the number who make each trip, as in hook.5, on a gentler scale: the lights run on them)
    const NIN0 = Math.max(...IN.map((f) => f.n));
    IN.filter((f) => f.n >= 20000).forEach((f, i) => { const A = arc("c3-" + i, f.lon0, f.lat0, f.lon1, f.lat1, { lift: 0.004, r: 0.0045 * f.n / NIN0, color: 0x2f8fa8 });
      tl.to(A, { k: 1, duration: 0.8 }, tSev - 0.2 + i * 0.04); tl.to(A, { k: 0, duration: 0.5 }, t4 + 0.4); });
    tl.to(RL, { lightsK: 0.45, duration: 0.8 }, tSev - 0.4); tl.to(RL, { lightsK: 1, duration: 0.8 }, t4);
    const m3 = scene(t3, t4 + 0.4, "cut");
    // (stage C, the editor's S14: the four lit syllables put together, Bodetabek, and what it is)
    tag(m3, "Into Jakarta from Bodetabek", "<b>" + (F("into_jakarta") / 1e6).toFixed(1) + " million</b> a day · each light: " + nf(F("dot")) + " people<em>Bo·De·Ta·Bek: Bogor, Depok, Tangerang and Bekasi, around Jakarta</em>", LX, 112, tSev + 0.6, t4 + 0.2, { cls: "plate", w: 720 });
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
    // (stage C, the motion designer's S3: the teal vehicles stayed visible between the roofs before their line; they now come to
    //  their doors only as they roll out, in commute.5)
    HUN.forEach((v) => { home(v, tCut - 0.06); if (v.col === "amber") vSet(v.it, tCut - 0.05); else vOff(v.it, tCut - 0.05, 0.01); });
    gantrySet(tCut - 0.05);
    // (stage C, the viewer's M1: what the hundred houses are, said on screen as the doors open)
    tag(scene(tCut + 0.2, t5 - 0.1, "cut"), "The hundred", "<b>100 houses</b> = every 100 commuters", LX, 112, tCut + 0.4, t5 - 0.3, { cls: "plate", w: 460 });
    camU(tCut + 0.1, t79 - tCut, { tx: -9, ty: 0.4, tz: 0.8, dist: 22, az: -18, el: 34 }, "power2.inOut");
    // (stage C, the motion designer's S4: a little higher and further south, so the train on the rail line passes above the subtitles)
    camU(t79 + 0.1, t5 - t79 + 1.0, { tx: 2.5, ty: 0.4, tz: 2.6, dist: 25.5, az: -10, el: 43 }, "sine.inOut");
    const OWN = HUN.filter((v) => v.col === "amber"), PUB = HUN.filter((v) => v.col !== "amber");
    // (east first, so no vehicle drives through one still at its door)
    OWN.slice().sort((a, b) => b.H.c - a.H.c || a.H.r - b.H.r).forEach((v, k) => leave(v, t79 + 0.15 + k * 0.03, 2.6 + (19 - v.H.c) * 0.04));
    const tFormed = t79 + 0.15 + OWN.length * 0.03 + 2.6;
    lab3("own motorbike or car<b>" + Math.round(F("private_pct")) + "%</b>", slotX(6), 0.4, laneC(0) - 1.0, t79 + 1.6, t6 - 0.2, "amber up plate", { w: 300, dy: -10 });
    // ── commute.5 · twenty more roll out in teal (buses, taxis, ojek with an app pin), a train passes on the line beside the road;
    //    one bicycle last, grey ──
    const tPT = wx("commute.5", "public", -0.3), tOj = wx("commute.5", "ojek,", -0.2), tBk = wx("commute.5", "taxi.", 0);
    PUB.filter((v) => v.col === "teal").sort((a, b) => b.H.c - a.H.c || a.H.r - b.H.r).forEach((v, k) => { const t = Math.max(tPT, tFormed - 0.6) + k * 0.06;
      vOn(v.it, t - 0.35, 0.3); leave(v, t, 2.4 + (19 - v.H.c) * 0.04); });
    const BIKE = PUB.find((v) => v.col === "grey"); vOn(BIKE.it, tBk - 0.9, 0.3); leave(BIKE, tBk - 0.6, 3.0);
    // (stage C, the motion designer's S4: three cars that come on in the right half and run east, above the subtitles)
    const TR5 = train(6, RAILZ, 3, "cyan", t5, t6 + 0.4, { pant: true }); vOn(TR5, t5, 0.5);
    tl.fromTo(TR5, { x: 6 }, { x: 36, duration: t6 - t5 + 0.4, ease: "none", immediateRender: false }, t5);
    // (stage C, the editor's S4: the plate says "about 20%", as the voice does; the 19.5% stays in the source line)
    lab3("public transport<b>about " + Math.round(F("public_pct")) + "%</b><em>taxis and ojek included</em>", slotX(1), 0.4, laneC(0) - 1.0, tPT + 1.4, t6 - 0.2, "teal up plate", { w: 300, dy: -10 });
    // (the motion designer's S4: the gloss pinned to one ojek in the formation, on a dark plate, by a leader)
    const OJK = PUB.filter((v) => v.kind === "ojek").sort((a, b) => a.sx - b.sx || Math.abs(a.sz - 0.5) - Math.abs(b.sz - 0.5))[0];
    lab3(leader(-330, -70, 300, 24) + "<b>ojek</b>: a motorbike taxi", OJK.sx, 0.42, OJK.sz, tOj, t6 - 0.2, "plate nmx nw", { w: 300, dx: -330, dy: -70 });
    credit(t4 + 1.4, t6 - 0.3, "Main way to work or school, " + F("survey_year") + ": " + D.credits.bps + ", Table 27 (public transport " + p1(F("public_pct")) + "%) · each colour's vehicles are illustration");
    // ── commute.6 · In short: the hundred from above, in ten rows: 79 amber, 20 teal, 1 grey; a slow circle, then a hold ──
    inShort("commute.6", t7 - 0.2);
    camU(t6 - 0.3, 2.2, { tx: slotX(4.5), ty: 0, tz: 0.6, dist: 25, az: -8, el: 58 }, "power2.inOut");
    camU(t6 + 1.95, t7 - t6 - 2.4, { az: 8, el: 56, dist: 24.5 }, "sine.inOut");
    lab3("<b>" + Math.round(F("private_pct")) + "</b>own motorbike or car", slotX(5.5), 0.2, laneC(0) - 1.1, t6 + 2.1, t7 - 0.3, "amber up plate", { w: 300, dy: -6 });
    lab3("<b>" + Math.round(F("public_pct")) + "</b>public transport<em>taxis and ojek included</em>", slotX(1), 0.2, laneC(0) - 1.1, t6 + 2.3, t7 - 0.3, "teal up plate", { w: 260, dy: -6 });
    // (stage C, the viewer's M1: the three counts are of every 100 commuters)
    tag(scene(t6 + 1.6, t7 - 0.2, "cut"), "", "of every <b>100</b> commuters", LX, 168, t6 + 1.9, t7 - 0.3, { cls: "plate", w: 360 });
    lab3("<b>" + (HN - Math.round(F("private_pct")) - Math.round(F("public_pct"))) + "</b>walking, cycling or other", BIKE.sx, 0.2, BIKE.sz + 0.9, t6 + 2.5, t7 - 0.3, "grey plate", { w: 300, dx: 30, dy: -120 });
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
    lampPoint(0, tFirst + 0.1, cEnd + 0.9);                                      // (B1 fix: a neutral white light, not teal)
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
    const NAME = { krl: "KRL", transjakarta: "TransJakarta", mrt: "MRT", lrt_jakarta: "LRT Jakarta", lrt_jabodebek: "LRT Jabodebek", airport_train: "KA Bandara" };
    // bays: TransJakarta at the west end, on its busway; the trains along the rail line
    const BAY = { transjakarta: 0, krl: 1, mrt: 2, lrt_jakarta: 3, lrt_jabodebek: 4, airport_train: 5 };
    const ORD = Object.keys(BAY).sort((a, b) => BAY[a] - BAY[b]);
    // the hundred leave the picture; the studio turns from the gantry to the station
    HUN.forEach((v) => vOff(v.it, c0 + 0.6, 0.4));
    chapKick("riders", t1 + 0.4);
    stationOn(c0 + 0.3, 0.9); stationSigns(c0 + 0.7, cEnd + 0.4);
    camU(c0 + 0.2, t1 - c0 + 0.3, { tx: bayX(2), ty: 0.8, tz: STZ - 0.6, dist: 22, az: -36, el: 18 }, "power2.inOut");
    camU(t1 + 0.6, t2 - t1, { tx: bayX(1.2), ty: 0.7, tz: STZ - 0.4, dist: 16, az: -28, el: 16 }, "sine.inOut");     // along the platform
    lampPoint(0, t1 - 0.6, t1 + 1.6);                                            // (B1 fix: the neutral pointer, no colour before its answer)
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
    // ── riders.1 · (B1 fix: the yes acted out) a bus and a train pull in; beads of light pass the two gates onto them, each gate
    //    glowing as a bead passes; on "Yes." both glow. (Stage C, the statistician's M8: no digits here: a count of the animation's
    //    beads read as data; the counters first come in riders.2, where a boarding is defined) ──
    const NOSE = (i) => bayX(i) - STDX / 2 + 0.15;                     // (a train comes in from the east, nose first: its cars trail east)
    vSet(VE.transjakarta, t1 + 0.1); tl.fromTo(VE.transjakarta, { x: -9 }, { x: bayX(0) - 0.05, duration: 1.6, ease: "power2.out", immediateRender: false }, t1 + 0.1);
    vSet(VE.krl, t1 - 0.1); tl.fromTo(VE.krl, { x: 40 }, { x: NOSE(1), duration: 1.8, ease: "power2.out", immediateRender: false }, t1 - 0.1);
    {
      const tYes1 = wx("riders.1", "Yes.", 0), tOn = t1 + 1.5, tOff = t2 - 0.9, N = 4, SPD = 0.5, FG = 0.95 / 2.1;
      [0, 1].forEach((g) => {
        const x = bayX(g) - 0.05;
        beads([[x, 0.4, STZ + 1.3], [x, 0.4, STZ + 0.35], [x, 0.4, STZ - 0.8]], "cyan", tOn + g * 0.13, tOff, { n: N, speed: SPD });
        // the times a bead passes the gate (the kit's flow: bead i at (t x speed + i/n) mod 1 of its path, t from tOn - 0.05)
        const ts = []; for (let q = -N; q < 200; q++) { const t = tOn + g * 0.13 - 0.05 + (FG + q / N) / SPD; if (t < tOn + g * 0.13 + 0.2) continue; if (t > tOff + 0.3) break; ts.push(t); }
        ts.forEach((t) => gateGlow(g, t, Math.abs(t - tYes1) < 0.45 ? 1 : 0.7));
        tl.to(GGLOW[g], { on: 0.9, duration: 0.15 }, tYes1); tl.to(GGLOW[g], { on: 0, duration: 0.4 }, t2 - 0.4);
      });
    }
    ["lrt_jakarta", "lrt_jabodebek", "airport_train"].forEach((s) => { vSet(VE[s], tName[s] - 0.9);
      tl.fromTo(VE[s], { x: 40 }, { x: NOSE(BAY[s]), duration: 1.4, ease: "power2.out", immediateRender: false }, tName[s] - 0.9); });
    vSet(VE.mrt, tName.mrt - 0.6); tl.fromTo(VE.mrt, { y: -1.0 }, { y: 0, duration: 1.0, ease: "power2.out", immediateRender: false }, tName.mrt - 0.5);
    tl.to(MOUTH.bars, { grow: 1, duration: 0.3 }, tName.mrt - 0.8);
    // the names, each with its gloss, as it is said
    const GLOSS = { krl: "electric commuter train", transjakarta: "Jakarta's bus company", mrt: "metro", lrt_jakarta: "light rail", lrt_jabodebek: "light rail", airport_train: "the airport train" };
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
    // (stage C, the Indonesian reader's S1: the record counts the MRT and LRT Jakarta from their first month running in 2019, so
    //  "counted from"; LRT Jabodebek opened in August 2023. The motion designer's S5: staggered, on plates, clear of the signs)
    [["mrt", "mrt_opened", "counted from"], ["lrt_jakarta", "lrtj_opened", "counted from"], ["lrt_jabodebek", "lrtb_opened", "opened"]].forEach(([s, f, w], k) =>
      lab3(w + "<b>" + F(f) + "</b>", bayX(BAY[s]), Math.max(B25(s), B19(s)) * K + 0.25, BZ, tIn25 + 0.9, tMore + 0.5, "nmx up small plate", { w: 220, dy: k === 1 ? -104 : -6 }));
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
      const it = block3(x, F("b2025") * K + 0.6, SZt, 0.6, 0.6, h, "cyan", t5, cEnd, { laser: s === "transjakarta" });       // (stage C: teal, not blue)
      tl.set(it.bars[0], { grow: 1 }, t5 + 0.78); tl.to(it, { y: 0, duration: 0.9, ease: "power2.inOut" }, t5 + 0.9 + k * 0.05); return { s, it, x, h }; });
    lab3("TransJakarta<b>" + Math.round(F("tj_share_of_rise")) + "% of the rise</b>", PCS[0].x, PCS[0].h + 0.2, SZt, tTJ + 0.4, t6 - 0.1, "teal up plate", { w: 250, dy: -6 });
    lab3("KRL <b>+" + p1(F("krl_more_pct")) + "%</b>", PCS[3].x, PCS[3].h + 0.15, SZt + 0.2, tKRL + 0.4, t6 - 0.1, "teal up plate nmx", { w: 160, dx: 10, dy: -30 });
    // (stage C, the statistician's S3 and the editor's S9: the row of pieces named)
    lab3("the rise, system by system", (PCS[1].x + PCS[5].x) / 2, 0.05, SZt + 0.5, t5 + 1.4, t6 - 0.1, "nmx small plate nw", { w: 300, dy: 12 });
    camU(t5 - 0.1, t6 - t5 - 0.3, { tx: SXa + 0.4, ty: 1.4, tz: SZt - 0.6, dist: 19, az: 12, el: 14 }, "sine.inOut");
    // the gate counters: the bus gate's spins, the KRL's turns slowly (whole millions of boardings in 2025, counted up)
    // (each counter glows as it counts: B1 fix)
    // (stage C, the statistician's M8: the counters here carry their unit: millions more boardings, 2025 against 2019)
    const cnt = (g, nMax, t0, d, steps) => { const L = lab3("", bayX(g), 1.0, STZ + 0.35, t0 - 0.1, t6, "count big plate nw", { w: 220, dy: -10 });
      for (let i = 0; i <= steps; i++) { tl.set(L, { innerHTML: '<span class="pl">+' + nf(Math.round(nMax * i / steps)) + " <small>million</small></span>" }, t0 + d * i / steps); if (i % 2 === 0 || steps < 10) gateGlow(g, t0 + d * i / steps, 0.8); }
      tl.to(GGLOW[g], { on: 0, duration: 0.4 }, t6 - 0.3); return L; };
    cnt(0, F("b_transjakarta_2025") / 1e6 - F("b_transjakarta_2019") / 1e6, tTJ, 1.6, 24);
    cnt(1, F("b_krl_2025") / 1e6 - F("b_krl_2019") / 1e6, tKRL, 1.6, 6);
    lab3("<small>more boardings a year,<br>2025 against 2019</small>", bayX(0.5), 1.0, STZ + 0.35, tTJ + 0.2, t6, "nmx plate", { w: 300, dy: -96 });

    // ── riders.6 · In short: the station, its six vehicles, the two columns; the first lamp lights teal ("riders: yes") ──
    inShort("riders.6", t7 - 0.2);
    const tYes = wx("riders.6", "yes.", -0.1);
    // (stage C, the panel's M4: the first lamp to light was seen edge-on, a teal dot. Now the gantry three-quarter on, its lamps
    //  facing the camera, the station and the two columns in the lower half)
    camU(t6 - 0.3, 2.0, { tx: 7.6, ty: 2.7, tz: 5.6, dist: 31.5, az: 50, el: 15 }, "power2.inOut");
    camU(t6 + 1.75, t7 - t6 - 2.1, { az: 46, dist: 31 }, "sine.inOut");
    PCS.forEach((P) => tl.to(P.it.bars[0], { grow: 0, duration: 0.4, ease: "power2.in" }, t6 - 0.2));          // (the pieces were told in riders.5)
    lampLit(0, tYes);
    lab3("riders: <b>yes</b>", GX + 0.3, GH + 0.5, GZ[0], tYes + 0.2, cEnd + 0.6, "teal up plate nmx lamp", { w: 200, dy: -6 });
    // (the statistician's S3: the unit in full, and the +34% kept)
    lab3("2019: <b>" + Math.round(F("b2019") / 1e6) + " million</b>", SXa, F("b2019") * K + 0.15, SZt, t6 + 0.6, t7 - 0.2, "teal up nmx plate nw", { w: 230, dx: -236, dy: -6 });
    lab3("2025: <b>" + Math.round(F("b2025") / 1e6) + " million</b><em>boardings a year</em>", SXb, F("b2025") * K + 0.15, SZt, t6 + 0.7, t7 - 0.2, "teal up nmx plate nw", { w: 230, dx: 14, dy: -6 });
    lab3("<b>+" + Math.round(F("w1_more_pct")) + "%</b>", SXb, F("b2019") * K + (F("b2025") - F("b2019")) * K / 2, SZt, t6 + 0.8, t7 - 0.2, "teal plate nmx", { w: 110, dx: 26, dy: -20 });
    // ── riders.7 · the camera lifts from the station to the staircase in the dark beyond it; its far platform glows, 60% ──
    const tAskR = wx("riders.7", "target", -0.3);
    camU(t7 - 0.1, cEnd - t7 + 0.6, { tx: STAIRTOP[0] - 6.5, ty: 2.6, tz: SZ, dist: 31, az: -24, el: 12 }, "power2.inOut");
    stairsUp(t7 + 0.2, 1.6);
    const STG = spot(STAIRTOP[0], STAIRTOP[1] + 0.25, STAIRTOP[2], t7, cEnd + 1.5, { size: 6, color: 0xbff4ff, seed: 62 });
    tl.to(STG, { on: 1, duration: 0.8 }, tAskR);
    lab3("<b>" + F("target_pct") + "%</b>", STAIRTOP[0], STAIRTOP[1] + 0.3, STAIRTOP[2], tAskR + 0.4, cEnd + 1.5, "teal up big2", { w: 140, dy: -10 });
  }

  // ═════════════ 4 · the share of trips ═════════════
  // The staircase of light (ten yearly steps from Jakarta's 2019 share to the master plan's 60% at the end of 2029, to scale) is
  // the chapter's object. The second lamp takes the neutral pointer; the camera looks up the stairs. The master plan's plaque at
  // their foot; on a platform at the top a hundred bays fill, 60 with teal. Jakarta's transport agency's plaque; a lit bar for
  // each year beside the steps, 2019 to 2025. A light walks up the steps to 2025, where equal steps stand at 44.7%; a glass
  // column drops beside the 2025 bar and the gap between their tops glows. The agency's own 2025 target: a thin line just under
  // the bar's top, which turns teal, "met". The 2025 bar opens into Jakarta's hundred trips: 24 light; the twelve kinds pass in a
  // row; of the 24, the 12 trains and TransJakarta pulse teal, 10 ojek, ride-hailing cars and taxis pale, 2 others dim. In
  // short: the staircase, the bars, the glass column; the second lamp lights amber; a teal flag on the 2025 bar. Then one house,
  // a stop far down the street, a dotted walk that stops short; the third lamp's pointer.
  {
    const c0 = BEG("share"), t1 = at("share.1"), t2 = at("share.2"), t3 = at("share.3"), t4 = at("share.4"), t5 = at("share.5");
    const t6 = at("share.6"), t7 = at("share.7"), t8 = at("share.8"), t9 = at("share.9"), cEnd = END("share");
    chapKick("share", t1 + 0.4);
    // ── the lead: the camera turns from the stairs to the gantry; the second lamp takes the pointer ──
    camU(c0 + 0.1, 2.0, { tx: GX + 0.5, ty: 3.2, tz: 1.0, dist: 17, az: 66, el: 8 }, "power2.inOut");
    lampPoint(1, c0 + 1.7, t1 + 0.6);
    lampName(1, c0 + 1.5, t1 + 0.7);
    // ── share.1 · the staircase along the road; the camera looks up the stairs from the bottom ──
    const tNo = wx("share.1", "No.", 0);
    camU(t1 + 0.4, t2 - t1 - 0.2, { tx: SX0 + 6, ty: 2.4, tz: SZ, dist: 16, az: -42, el: 7 }, "power2.inOut");
    // ── share.2 · the master plan's plaque at the foot; on a platform at the top a hundred bays fill, 60 with teal ──
    const tPlan = wx("share.2", "master", -0.2), t2029 = wx("share.2", "2029,", -0.2), t60 = wx("share.2", "carry", 0);
    board(["GREATER JAKARTA TRANSPORT MASTER PLAN, " + F("plan_year")], { x: SX0 - 0.6, y: 0.32, z: SZ + 1.9, w: 4.4, h: 0.5, rot: -10, tilt: 20, bg: "#0E1A24", fg: "#9FE9FF", drop: 1.0 }, tPlan, t3 + 0.2);
    // the region's hundred trips at the end of 2029: a hundred bays on the floor before the top of the stairs, 60 of them teal
    const PCX = SX0 + 10.6 * SDX, PCZ = SZ + 4.0, PY = STEPS[10] * KS;
    const BAYS = addU({ kind: "waffle", n: 100, cols: 10, x: PCX, z: PCZ, size: 0.27, gap: 0.07, show: 0, style: "dim", paint: [{ from: 0, to: F("target_pct"), style: "cyan", k: 0 }] }, c0, t3 + 0.6);
    tl.to(BAYS, { show: 100, duration: 1.0, ease: "none" }, t2029 - 0.2);
    tl.to(BAYS.paint[0], { k: 1, duration: 1.4, ease: "none" }, t60 - 0.2);
    tl.to(BAYS, { show: 0, duration: 0.5, ease: "none" }, t3 + 0.05);
    lab3("<b>" + F("target_pct") + "%</b> of the region’s trips<em>by public transport, end of " + F("target_year") + "</em>", PCX, 0.5, PCZ - 2.0, t60 + 0.6, t3 + 0.2, "teal up plate", { w: 320, dy: -6 });
    const STG2 = spot(STAIRTOP[0], STAIRTOP[1] + 0.25, STAIRTOP[2], t2 - 0.5, t3 + 0.3, { size: 6, color: 0xbff4ff, seed: 63 }); tl.to(STG2, { on: 0.9, duration: 0.6 }, t2029);
    camU(tPlan - 0.4, t2029 - tPlan + 0.4, { tx: 28, ty: 1.0, tz: 11, dist: 20, az: -26, el: 8 }, "sine.inOut");                  // the plaque at the foot, the stairs climbing
    camU(t2029 + 0.1, t3 - t2029 - 0.3, { tx: 36, ty: 1.5, tz: 13, dist: 20, az: -60, el: 14 }, "power2.inOut");                // the top, and the bays before it
    credit(tPlan, t3 - 0.2, "Target: Greater Jakarta transport master plan (RITJ, Perpres 55/" + F("plan_year") + "), via BPTJ and the transport ministry");
    // ── share.3 · the agency's plaque; a lit bar for each year beside the steps, 2019 to 2025 (the same scale as the steps) ──
    const YRS = [2019, 2020, 2021, 2022, 2023, 2024, 2025], BZ = SZ + 2.3, BXc = (i) => SX0 + i * SDX + SDX / 2;
    const SH = YRS.map((y) => F("share_y" + y));
    const tAg = wx("share.3", "agency", -0.3), tEach = wx("share.3", "each", -0.2), t25 = wx("share.3", "2025,", 0);
    // (stage C, the Indonesian reader's S3: the name people know, Dishub, on the plaque; the plaque under the bars, inside the frame)
    const PLQ = board(["JAKARTA’S TRANSPORT AGENCY (DISHUB) · TRIPS INSIDE JAKARTA"], { x: SX0 + 4.3, y: 0.32, z: BZ + 1.6, w: 6.8, h: 0.5, rot: 0, tilt: 22, bg: "#0E1A24", fg: "#9FE9FF", drop: 1.0 }, tAg, t6 + 0.2);
    tl.to(PLQ, { on: 0, duration: 0.4 }, at("share.5", -0.3));                     // (stage C: off before the camera pulls back, clear of the strip)
    const YB = cols3({ vals: SH, x: BXc(0), dx: SDX, z: BZ, w: 0.62, K: KS, style: "cyan" }, c0, cEnd + 0.6);
    const tStand0 = wx("share.4", "stand", -0.2);
    YRS.forEach((y, i) => { const t = tEach + i * ((t25 - tEach) / 6); YB.rise(i, t, 0.6);
      lab3("<small>" + y + "</small>" + p1(SH[i]) + "%", BXc(i), SH[i] * KS + 0.12, BZ, t + 0.3, i >= 5 ? tStand0 + 0.5 : t6 + 0.3, "nmx teal up", { w: 110, dy: -4 }); });
    camU(t3 - 0.2, 1.6, { tx: BXc(1.6), ty: 1.2, tz: BZ, dist: 13.5, az: -8, el: 10 }, "power2.inOut");
    // (stage C, the panel's M6: the travel stops a bar earlier, so the plaque and the 2019 bar stay inside the frame)
    camU(t3 + 1.5, t4 - t3 - 1.4, { tx: BXc(3.9), ty: 1.6, tz: BZ - 0.4, dist: 14.5, az: 4, el: 10 }, "sine.inOut");                  // along the bars
    credit(t3 + 0.4, t5 - 0.1, "Share of trips inside Jakarta: Dinas Perhubungan DKI Jakarta (performance report 2025; its 2019 figure from its Busworld 2026 slides)");
    // ── share.4 · a light walks up the steps from 2019, the same rise each year; at 2025 it stands at 44.7%; a glass column drops
    //    from that step to the floor beside the 2025 bar, and the gap between their tops glows ──
    const tEq = wx("share.4", "equal", -0.2), tStand = wx("share.4", "stand", -0.2), tBy = wx("share.4", "by", 0);
    camU(t4 - 0.2, 1.4, { tx: BXc(3.5), ty: 2.0, tz: SZ + 1.2, dist: 19, az: 0, el: 6 }, "power2.inOut");                          // side-on
    // (a small block of light, not a spot: the kit's lights keep the height they are made with, a block's height moves)
    const WALK = block3(BXc(0), STEPS[0] * KS, SZ + 0.7, 0.28, 0.28, 0.28, "rkSteel", t4, t8, { laser: true });
    tl.to(WALK.bars[0], { grow: 1, zap: 0.8, duration: 0.3 }, tEq - 0.2);
    for (let i = 1; i <= 6; i++) { const t = tEq + (i - 1) * ((tStand - tEq) / 6);
      tl.to(WALK, { x: BXc(i), duration: 0.3, ease: "sine.inOut" }, t); tl.to(WALK, { y: STEPS[i] * KS, duration: 0.3, ease: "power2.out" }, t); }
    tl.to(WALK.bars[0], { grow: 0, duration: 0.3 }, t8 - 0.4);
    const P25 = F("share_path"), L25 = F("share_latest");
    lab3("2025 on equal steps<b>" + p1(P25) + "%</b>", BXc(6), P25 * KS + 0.3, SZ, tStand + 0.2, t5 + 0.2, "teal up plate", { w: 250, dy: -10 });
    // (stage C, the panel's M6: the 2025 bar's own label leaves the glass column for its left side, on a plate)
    const tOwn0 = wx("share.5", "own", -0.2);
    lab3("<small>2025</small>" + p1(L25) + "%", BXc(6) - 0.32, L25 * KS * 0.55, BZ, tStand + 0.5, tOwn0 + 1.3, "nmx teal plate nw", { w: 120, dx: -136, dy: -26 });
    const GC = addU({ kind: "outline", x: BXc(6) + 0.66, y: 0, z: BZ, w: 0.6, h: P25 * KS, d: 0.6, on: 0, color: 0x9fe9ff }, t4, cEnd + 0.6);
    tl.fromTo(GC, { y: 2.2, on: 0 }, { y: 0, on: 0.95, duration: 0.8, ease: "power2.out", immediateRender: false }, tStand + 0.4);
    const GAP = addU({ kind: "bars", x: BXc(6), y: 0, z: BZ, bars: [{ x: 0, z: 0, w: 0.64, d: 0.64, h: L25 * KS, style: "cyan", grow: 0, band: [L25 * KS, P25 * KS] }] }, t4, cEnd + 0.6);
    tl.to(GAP.bars[0], { grow: 1, duration: 0.9, ease: "power2.out" }, tBy - 0.1);
    lab3("the gap<b>" + Math.round(P25 - L25) + " points</b>", BXc(6) + 1.0, (P25 + L25) / 2 * KS, BZ, tBy + 0.5, t5 - 0.1, "teal plate", { w: 170, dx: 30, dy: -24 });
    // ── share.5 · on "the region's target" the platform's label lights; on "the agency's own target" a thin line crosses the 2025
    //    bar just under its top, the bar's top above it, and the line turns teal: met ──
    const tReg = wx("share.5", "region's", -0.2), tOwn = wx("share.5", "own", -0.2), tMet = wx("share.5", "met", -0.1);
    camU(t5 - 0.2, tOwn - t5 - 0.1, { tx: SX0 + 7, ty: 3.0, tz: SZ + 0.6, dist: 22, az: -12, el: 8 }, "sine.inOut");
    lab3("<b>" + F("target_pct") + "%</b> the region’s target", PCX, PY + 0.3, SZ - 1.6, tReg, tOwn + 0.4, "teal up plate", { w: 260, dy: -6 });
    // (stage C, the panel's A14: pulled back, so the 2025 bar, its glass column and the target line fill at most half the frame)
    camU(tOwn - 0.3, 1.5, { tx: BXc(6) + 0.2, ty: L25 * KS * 0.9, tz: BZ, dist: 14.5, az: -8, el: 13 }, "power2.inOut");
    camU(tOwn + 1.3, t6 - tOwn - 1.3, { dist: 14.0, az: -6 }, "sine.inOut");                 // in on the bar's top
    const AT = F("agency_target_2025"), AR = F("agency_real_2025");
    const TL = addU({ kind: "bars", x: 0, y: 0, z: 0, bars: [bx(BXc(6) - 0.48, AT * KS - 0.012, BZ, 0.96, 0.024, 0.78, "rkSteel")] }, t5, cEnd + 0.6);
    tl.to(TL.bars, { grow: 1, duration: 0.5, ease: "power2.out" }, tOwn + 1.1);
    tl.set(TL.bars[0], { style: "cyan" }, tMet);
    // (the panel's M6 and the editor's S10: the target's card to the right of the glass column, tied to the line by a leader)
    lab3(leader(150, -30, 0, 22) + "the agency’s 2025 target: <b>" + AT.toFixed(2) + "%</b>", BXc(6) + 0.48, AT * KS, BZ, tOwn + 1.3, t6 + 0.2, "nmx plate nw tl", { w: 330, dx: 150, dy: -30 });
    lab3("2025<b>" + AR.toFixed(2) + "%</b>", BXc(6) - 0.32, AR * KS * 0.55, BZ, tOwn + 1.4, t6 + 0.2, "teal plate nw", { w: 130, dx: -146, dy: -40 });
    lab3("<b>met</b>", BXc(6) + 0.48, AT * KS, BZ, tMet + 0.1, t6 + 0.2, "teal plate", { w: 90, dx: 150, dy: 24 });
    credit(t5, t6 - 0.2, "The agency’s own 2025 target: Dinas Perhubungan DKI Jakarta, LKIP 2025, Table 3.3");
    // ── share.6 · the 2025 bar opens into Jakarta's hundred trips: 24 of the hundred light; the twelve kinds pass in a row ──
    const tTw = wx("share.6", "Twelve", -0.1), tOnl = wx("share.6", "online", -0.1), tRide = wx("share.6", "ride-hailing", -0.1), tTaxi = wx("share.6", "taxis.", -0.1);
    const NS = F("hund_sched"), NA = F("hund_app"), NO = F("hund_other"), NLIT = NS + NA + NO;
    if (NLIT !== Math.round(L25)) throw new Error("the hundred's lit trips no longer match the share");
    const HX0 = SX0 + 8.6, HZ0b = BZ + 1.9, HD = 0.42;
    const HUNJ = addU({ kind: "bars", x: 0, y: 0, z: 0, bars: Array.from({ length: 100 }, (_, k) => { const r = Math.floor(k / 10), c = k % 10;
      return { x: HX0 + c * HD, z: HZ0b + r * HD, w: 0.3, d: 0.3, h: 0.22, style: "dim", grow: 0 }; }) }, t6 - 0.3, cEnd + 0.6);
    tl.to(HUNJ.bars, { grow: 1, duration: 0.3, ease: "back.out(1.5)", stagger: 0.008 }, t6 + 0.2);
    // (the lit 24: in the hundred's first rows; the groups set in share.7)
    for (let k = 0; k < NLIT; k++) tl.set(HUNJ.bars[k], { style: "cyan" }, t6 + 0.5 + k * 0.03);
    tag(scene(t6 + 0.2, t7 + 0.2, "cut"), "Jakarta’s trips, 2025", "of every hundred, <b>" + NLIT + "</b> by public transport<em>as the agency counts them</em>", LX, 112, t6 + 0.6, t7, { cls: "plate", w: 470 });
    camU(t6 - 0.2, tTw - t6 + 0.2, { tx: HX0 + 1.0, ty: 0.6, tz: HZ0b + 2.2, dist: 13, az: -28, el: 40 }, "power2.inOut");
    // the twelve kinds: small models in a row, driving in from the east to stand along the hundred's south side
    const RZ = HZ0b + 10 * HD + 1.3, RX = (j) => SX0 + 4.2 + j * 1.05;
    // (stage C, the motion designer's S14: one meaning for blue, none: the ojek, taxis and ride-hailing cars in a pale teal)
    const KINDS = [["transjakarta", "bus", "cyan"], ["krl", "train", "cyan"], ["mrt", "train", "cyan"], ["lrt_jakarta", "train", "cyan"], ["lrt_jabodebek", "train", "cyan"],
      ["railink", "train", "cyan"], ["bus_angkot", "bus", "slate"], ["ojek_online", "ojek", "carCyan"], ["taxi_bajaj", "car", "carCyan"], ["ask", "car", "carCyan"],
      ["kapal", "boat", "slate"], ["bus_sekolah", "bus", "slate"]];
    const MOD = KINDS.map(([k, kind, sty], j) => { const tIn = tTw + j * 0.14;
      const bars = kind === "train" ? [bx(-0.42, 0.06, 0, 0.84, 0.3, 0.3, sty), bx(-0.38, 0.22, 0, 0.76, 0.07, 0.31, "dim")]
        : kind === "boat" ? [bx(-0.4, 0, 0, 0.8, 0.14, 0.34, sty), bx(-0.18, 0.14, 0, 0.36, 0.16, 0.24, "steelLit")] : VEH[kind](sty, kind === "bus" ? 0.8 : 1.0);
      if (k === "ojek_online" || k === "ask") bars.push(bx(-0.04, kind === "car" ? 0.5 : 0.42, 0, 0.08, 0.12, 0.08, "rkSteel"));           // the app's pin
      const it = addU({ kind: "bars", x: RX(j) + 9, y: 0, z: RZ, rot: 180, bars }, tIn - 0.1, cEnd + 0.6);
      vOn(it, tIn); tl.to(it, { x: RX(j), duration: 1.0, ease: "power2.out" }, tIn); return it; });
    camU(tTw + 0.1, t7 - tTw - 0.2, { tx: RX(5.5), ty: 0.5, tz: RZ - 1.2, dist: 16.5, az: -6, el: 30 }, "sine.inOut");
    lab3("<b>" + F("n_kinds") + " kinds</b> counted", RX(2.5), 0.7, RZ, tTw + 0.4, t7 + 0.2, "nmx up plate", { w: 200, dy: -40 });
    // (the motion designer's S9: names at the standard size; the Indonesian reader's S9: the bajaj glossed)
    [[7, "online ojek", tOnl, -6], [9, "ride-hailing car", tRide, -6], [8, "taxi, bajaj<em>bajaj: a three-wheeled taxi</em>", tTaxi, -62]].forEach(([j, n, t, dy]) =>
      lab3(n, RX(j), 0.6, RZ, t + 0.2, t7 + 0.2, "nmx up plate nw", { w: j === 8 ? 290 : Math.round(n.length * 11 + 40), dy }));
    // ── share.7 · of the 24 lit: the 12 trains and TransJakarta pulse teal; 10 ojek, ride-hailing cars and taxis glow paler; 2 other
    //    buses and boats stay dim; the camera looks down on the hundred ──
    const tTr = wx("share.7", "Trains", 0), tTJ7 = wx("share.7", "TransJakarta", 0);
    for (let k = NS; k < NS + NA; k++) tl.set(HUNJ.bars[k], { style: "rkSteel" }, tTr + 0.3);
    for (let k = NS + NA; k < NLIT; k++) tl.set(HUNJ.bars[k], { style: "slate" }, tTr + 0.3);
    tl.to(HUNJ.bars.slice(0, NS), { h: 0.42, duration: 0.35, ease: "power2.out", yoyo: true, repeat: 3 }, tTJ7);
    camU(t7 - 0.1, t8 - t7 - 0.1, { tx: HX0 + 1.9, ty: 0.2, tz: HZ0b + 1.9, dist: 11.5, az: -10, el: 62 }, "sine.inOut");
    lab3("trains and TransJakarta<b>" + p1(F("sched_share") * 100) + "%</b><em>of trips inside Jakarta</em>", HX0 + 1.0, 0.5, HZ0b, tTJ7 + 0.3, t8 - 0.1, "teal up plate", { w: 300, dx: -320, dy: -10 });
    // (the motion designer's S9: beside the grid, each tied to its group by a leader, at the standard size)
    lab3(leader(250, -40, 0, 20) + "ojek, ride-hailing cars, taxis <b>" + NA + "</b>", HX0 + 9 * HD, 0.25, HZ0b + 1 * HD, tTr + 0.8, t8 - 0.1, "nmx plate nw tl", { w: 360, dx: 250, dy: -40 });
    lab3(leader(140, 30, 0, 20) + "other buses, boats <b>" + NO + "</b>", HX0 + 3 * HD, 0.25, HZ0b + 2 * HD, tTr + 1.2, t8 - 0.1, "nmx plate nw tl", { w: 260, dx: 140, dy: 30 });
    credit(t6 + 0.2, t8 - 0.2, "Trips a day inside Jakarta by twelve kinds of transport: Dinas Perhubungan DKI Jakarta, LKIP 2025");
    // ── share.8 · In short: the staircase, the yearly bars and the glass column at 2025; the second lamp lights amber; a teal flag
    //    on the 2025 bar: its own target met ──
    inShort("share.8", t9 - 0.2);
    const tNo8 = wx("share.8", "no.", -0.1);
    MOD.forEach((it) => vOff(it, t8 - 0.3, 0.3)); tl.to(HUNJ.bars, { grow: 0, duration: 0.3, ease: "power2.in" }, t8 - 0.3);
    camU(t8 - 0.3, 2.0, { tx: 25, ty: 2.2, tz: 8, dist: 26, az: 44, el: 7 }, "power2.inOut");
    camU(t8 + 1.75, t9 - t8 - 2.0, { az: 40, dist: 25.5 }, "sine.inOut");
    lampLit(1, tNo8);
    lab3("share of trips: <b>no</b><em>behind the path to " + F("target_pct") + "%</em>", GX + 0.3, GH + 0.6, GZ[1], tNo8 + 0.2, t9 + 0.3, "amber up plate nmx", { w: 250, dy: -6 });
    lab3("own 2025 target: <b>met</b>", BXc(6), L25 * KS + 0.15, BZ, t8 + 1.0, t9 - 0.1, "teal up plate nmx", { w: 230, dx: 10, dy: -6 });
    // (stage C, the statistician's S4: the In short's bars carry the figures the voice says)
    lab3("2025: <b>" + p1(L25) + "%</b><em>inside Jakarta</em>", BXc(6), L25 * KS * 0.55, BZ, t8 + 1.2, t9 - 0.1, "teal plate nmx nw", { w: 190, dx: -210, dy: -20 });
    lab3("equal steps: <b>" + p1(P25) + "%</b>", BXc(6) + 0.66, P25 * KS + 0.1, BZ, t8 + 1.4, t9 - 0.1, "up plate nmx nw", { w: 230, dx: 10, dy: -6 });
    // ── share.9 · one house, and a bus stop far down the street; a dotted walk draws from the door and stops short; the third lamp
    //    takes the pointer as the camera rises along the dotted line ──
    // (stage C, the panel's M7: the stop was half out of the frame and the walk not seen. Now a view along the lane: the house at the
    //  left third, the stop at the right third, the dotted walk from the door stopping short, the label over the gap)
    const H9 = HOUSES[4 * HCOLS + 6], LZ = laneZ(4), SX9 = -13.0, tFar = wx("share.9", "far.", -0.2), tThird = wx("share.9", "third", -0.2);
    const STOP = addU({ kind: "bars", x: SX9, y: 0, z: LZ + 0.55, bars: [bx(-0.04, 0, 0.3, 0.08, 1.2, 0.08, "steelLit"), bx(-0.5, 1.12, 0, 1.0, 0.07, 0.7, "slate"),
      bx(-0.45, 0, -0.3, 0.9, 0.06, 0.06, "steelLit"), bx(-0.22, 1.25, 0.32, 0.44, 0.22, 0.04, "cyan")] }, t9 - 0.6, cEnd + 0.8);
    vOn(STOP, t9 - 0.4, 0.4);
    const STG9 = spot(SX9, 1.4, LZ + 0.9, t9 - 0.4, cEnd + 0.8, { size: 3.2, color: 0x7fe9ff, seed: 93 }); tl.to(STG9, { on: 0.8, duration: 0.5 }, t9 - 0.2);
    const ND = 18, DX0 = H9.door[0] + 0.3, DX1 = DX0 + (SX9 - DX0) * 0.55;
    const DOTS = addU({ kind: "bars", x: 0, y: 0, z: 0, bars: Array.from({ length: ND }, (_, k) => bx(DX0 + (DX1 - DX0) * k / (ND - 1), 0.01, LZ, 0.14, 0.03, 0.14, "rkSteel")) }, t9 - 0.3, cEnd + 0.8);
    tl.to(DOTS.bars, { grow: 1, duration: 0.2, stagger: (tFar - t9 + 0.4) / ND }, t9 + 0.2);
    const DOOR9 = spot(H9.win[0], H9.win[1], H9.win[2] + 0.05, t9 - 0.3, cEnd + 0.8, { size: 1.4, color: 0xffd9a0, seed: 94 }); tl.to(DOOR9, { on: 1, duration: 0.4 }, t9);
    const MX9 = (DX0 + SX9) / 2;
    VROWS.forEach((it) => { tl.to(it, { lit: 0.25, duration: 0.5 }, t9 - 0.5); tl.to(it, { lit: 1, duration: 0.5 }, cEnd + 0.6); });   // (one house lit: the rest dim)
    camU(t9 - 0.6, tFar - t9 + 0.6, { tx: MX9, ty: 0.7, tz: LZ, dist: 14, az: 0, el: 14 }, "power2.inOut");
    camU(tFar, tThird - tFar - 0.3, { tx: MX9, ty: 1.2, tz: LZ, dist: 15, az: 4, el: 24 }, "sine.inOut");       // rising along the line
    camU(tThird - 0.3, 1.8, { tx: GX + 0.5, ty: 3.2, tz: -1.0, dist: 17, az: 66, el: 8 }, "power2.inOut");                         // on to the gantry
    lampName(2, tThird + 0.6, cEnd + 1.2);
    lab3("stop too far<em>the main reason for " + p1(F("far_pct")) + "% of commuters<br>who would not switch (BPS)</em>", (DX1 + SX9) / 2, 0.25, LZ, tFar + 0.2, tThird - 0.3, "nmx up plate", { w: 330, dy: -40 });
    lampPoint(2, tThird + 0.1, cEnd + 1.0);
    credit(t9 + 0.3, cEnd + 0.4, "Reasons for not switching: " + D.credits.bps + ", Table 33");
    stairsDown(t9 - 0.3); tl.to(YB.P.bars, { grow: 0, duration: 0.4, ease: "power2.in" }, t9 - 0.3); tl.to([GC], { on: 0, duration: 0.4 }, t9 - 0.3);
    tl.to([GAP.bars[0], TL.bars[0]], { grow: 0, duration: 0.4, ease: "power2.in" }, t9 - 0.3);
  }

  // ═════════════ 5 · a stop within a walk ═════════════
  // The road sinks back into the map (place is the point). The study's rail stations fall as points of light and the lines
  // between them draw (the study's own timetable; the bus stops' places are not on this machine, so only the trains' are
  // drawn). Down to one stop on the road: a bus comes, a clock's hand turns, the next bus comes before ten minutes; paths of
  // light spread along the streets from the stop and end at a 500 m walk; the houses along them light. Up over Jakarta: a
  // hundred houses stand on its tiles and 24 light, a lit bar beside them; out over Bodetabek, BO · DE · TA · BEK: a hundred,
  // and 1 lights. A dashed outline rises above Jakarta's bar: a minimum (Mikrotrans). Over the boundary: the rail lines stay
  // lit, the cities and regencies around are greyed: not in the count. A stop of any kind: Jakarta's tiles fill, 92 of the
  // hundred light; two plaques the same size. In short: the two hundreds from above; the third lamp lights amber in the row of
  // five. Then down to one house's door: a motorbike stands there; a bus stop glows far down the street.
  {
    const c0 = BEG("reach"), t1 = at("reach.1"), t2 = at("reach.2"), t3 = at("reach.3"), t4 = at("reach.4"), t5 = at("reach.5");
    const t6 = at("reach.6"), t7 = at("reach.7"), t8 = at("reach.8"), cEnd = END("reach");
    const JX = 106.84, JY = -6.24;
    chapKick("reach", t1 + 0.4);
    // ── the lead: the road sinks back into the map ──
    const tSink = c0 + 0.9;
    camU(c0 + 0.1, 0.9, { ty: 1.0, dist: 26, el: 40 }, "power2.in");
    studioOff(tSink + 0.05, 0.4); veilLight(tSink, { k: 0.6, in: 0.3, out: 0.55 });
    reliefOn(tSink, { camLon: JX + 0.02, camLat: -6.58, camAlt: 0.30, tgtLon: JX, tgtLat: -6.24, fov: 34, night: 0.62, lightsK: 0.55, borders: 0.8 }, 0.5);
    // ── reach.1 · the study's rail stations as points of light, the lines between them drawn; the camera sweeps outward ──
    const tFew = wx("reach.1", "Few", 0);
    tl.set(SPK, { pts: D.rail.stations, n: 0, k: 1, fallN: 10, h: 0.03, size: 0.03, color: 0xbff4ff }, tSink - 0.05);
    tl.to(SPK, { n: D.rail.stations.length, duration: 2.6, ease: "none" }, t1 - 0.6);
    // (stage C, the editor's S6: every line at half its light; only the stretches between two frequent stations of one line lit,
    //  by the study's own rule and timetable: D.rail.freq)
    const RAILA = [], RAILF = [];
    D.rail.lines.forEach((L, li) => L.pts.slice(1).forEach((p, k) => { const q = L.pts[k];
      const A = arc("rail-" + li + "-" + k, q[0], q[1], p[0], p[1], { lift: 0.002, r: 0.001, color: 0x2f6672 }); RAILA.push(A);
      tl.to(A, { k: 1, duration: 0.35, ease: "none" }, t1 - 0.4 + k * 0.05 + li * 0.08); }));
    D.rail.freq.forEach(([a0, b0, a1, b1], k) => { const A = arc("railf-" + k, a0, b0, a1, b1, { lift: 0.0022, r: 0.0017, color: 0xaef0ff }); RAILF.push(A);
      tl.to(A, { k: 1, duration: 0.3, ease: "none" }, tFew - 0.6 + (k % 30) * 0.025); });
    camR(t1 - 0.4, t2 - t1 + 0.2, { camLon: JX + 0.05, camLat: -6.95, camAlt: 0.52, tgtLon: JX, tgtLat: -6.38 }, "sine.inOut");      // from the centre outward
    credit(t1, t2 - 0.2, "Rail stations and lines: the study’s timetable of the region’s trains, September 2026 · map: geoBoundaries, EOxCloudless 2016, GHS-POP 2025");
    tag(scene(t1 + 0.4, t2, "cut"), "Stations", "every train station, frequent or not<em>lit: a line every " + F("headway_min") + " minutes or less, 7 to 9 in the morning</em>", LX, 112, t1 + 0.5, t2 - 0.2, { cls: "plate", w: 560 });
    // ── reach.2 · down to one stop on the road: a bus comes, a clock's hand turns, the next bus comes before ten minutes; paths of
    //    light along the streets from the stop end at a 500 m walk; the houses along them light ──
    const tDive = t2 - 0.6, tCut = t2 + 0.5, tFreq = wx("reach.2", "frequent", -0.1), tWhere = wx("reach.2", "where", -0.2), tTen = wx("reach.2", "ten", -0.4);
    camR(tDive, tCut - tDive, { camLon: JX - 0.02, camLat: -6.27, camAlt: 0.012, tgtLon: JX - 0.02, tgtLat: -6.262 }, "power2.in");
    tl.to(SPK, { k: 0, duration: 0.4 }, tCut - 0.3); RAILA.concat(RAILF).forEach((A) => tl.to(A, { k: 0, duration: 0.3 }, tCut - 0.3));
    reliefOff(tCut + 0.05, 0.3); veilLight(tCut, { k: 0.7, in: 0.3, out: 0.5 });
    const SX2 = -4.6, SZ2 = laneZ(4) + 0.55, LZ4 = laneZ(4);
    studioOn(tCut, { tx: SX2, ty: 0.6, tz: SZ2, dist: 9.5, az: -20, el: 16, night: 0.45 }, 0.35);
    const STP = addU({ kind: "bars", x: SX2, y: 0, z: SZ2, bars: [bx(-0.04, 0, 0.3, 0.08, 1.2, 0.08, "steelLit"), bx(-0.5, 1.12, 0, 1.0, 0.07, 0.7, "slate"),
      bx(-0.45, 0, -0.3, 0.9, 0.06, 0.06, "steelLit"), bx(-0.22, 1.25, 0.32, 0.44, 0.22, 0.04, "cyan")] }, tCut - 0.1, t3 + 0.6);
    vSet(STP, tCut - 0.05);
    const STGL = spot(SX2, 1.4, SZ2 + 0.35, tCut, t3 + 0.6, { size: 3.0, color: 0x7fe9ff, seed: 95 }); tl.to(STGL, { on: 0.85, duration: 0.4 }, tCut + 0.2);
    // two buses on the busway: the first stops and leaves; the next comes before the hand reaches ten minutes
    const BA = veh("bus", "teal", -12, BUSZ, tCut, t3 + 0.4, { s: 1.6 }), BB = veh("bus", "teal", -14, BUSZ, tCut, t3 + 0.4, { s: 1.6 });
    vSet(BA, tCut); tl.to(BA, { x: SX2 + 0.4, duration: 1.4, ease: "power2.out" }, tCut + 0.1); tl.to(BA, { x: 6, duration: 1.4, ease: "power2.in" }, tFreq + 0.2);
    vSet(BB, tFreq + 1.6); tl.fromTo(BB, { x: -14 }, { x: SX2 + 0.4, duration: 1.6, ease: "power2.out", immediateRender: false }, tWhere + 0.6);
    const gC = layer(tFreq - 0.2, tWhere + 3.2, "cut"), CK = clockFace(gC, 1660, 560, 62);
    CK.set(7, 0, 0); CK.ring(F("headway_min") / 60, tFreq + 0.1, 0.6); CK.run(7, 7 + (F("headway_min") - 2) / 60, tFreq + 0.3, tWhere + 2.2 - tFreq - 0.3);
    tl.fromTo(CK.g, { opacity: 0 }, { opacity: 1, duration: 0.4, immediateRender: false }, tFreq - 0.1);
    T(gC, 1660, 690, "within ten minutes", "clk-l", "middle");
    tag(scene(tFreq, t3, "cut"), "A frequent stop", "one line or route, every " + F("headway_min") + " minutes or less,<br>7 to 9 in the morning", LX, 112, tFreq + 0.1, t3 - 0.2, { cls: "plate", w: 520 });
    // the paths of light: west along the stop's street, north along the cross street, west into two lanes; together a 500 m walk
    const PW8 = 8.0, XC = -1.6, pathsBars = [bx(SX2 - 0.1 - PW8, 0.012, LZ4, PW8, 0.025, 0.14, "cyan"), bx(SX2 + 0.1, 0.012, LZ4, XC - SX2 - 0.1, 0.025, 0.14, "cyan")];
    const PATH = addU({ kind: "bars", x: 0, y: 0, z: 0, bars: pathsBars }, tCut, t3 + 0.6);
    const NORTH = addU({ kind: "bars", x: XC, y: 0, z: LZ4, rot: 90, bars: [bx(0, 0.012, 0, LZ4 - laneZ(2), 0.025, 0.14, "cyan")] }, tCut, t3 + 0.6);
    const LANES = addU({ kind: "bars", x: 0, y: 0, z: 0, bars: [bx(XC - (PW8 - (XC - SX2) - (LZ4 - laneZ(3))), 0.012, laneZ(3), PW8 - (XC - SX2) - (LZ4 - laneZ(3)), 0.025, 0.14, "cyan"),
      bx(XC - (PW8 - (XC - SX2) - (LZ4 - laneZ(2))), 0.012, laneZ(2), PW8 - (XC - SX2) - (LZ4 - laneZ(2)), 0.025, 0.14, "cyan")] }, tCut, t3 + 0.6);
    const tPath = tTen - 0.6;
    tl.to(PATH.bars, { grow: 1, duration: 1.2, ease: "power1.out" }, tPath); tl.to(NORTH.bars, { grow: 1, duration: 0.9, ease: "power1.out" }, tPath + 0.4);
    tl.to(LANES.bars, { grow: 1, duration: 0.9, ease: "power1.out", stagger: 0.3 }, tPath + 1.1);
    // the houses along them: a door within one lane's width of a path lights its window
    const onPath = (H) => (H.r === 4 && H.door[0] > SX2 - PW8 - 0.2) || (H.r === 3 && H.door[0] > XC - (PW8 - (XC - SX2) - (LZ4 - laneZ(3))) - 0.2) ||
      (H.r === 2 && H.door[0] > XC - (PW8 - (XC - SX2) - (LZ4 - laneZ(2))) - 0.2);
    HOUSES.filter(onPath).forEach((H, k) => { const L = spot(H.win[0], H.win[1], H.win[2] + 0.05, tCut, t3 + 0.6, { size: 1.6, color: 0xffd9a0, seed: 120 + k });
      tl.to(L, { on: 1, duration: 0.3 }, tPath + 1.4 + k * 0.05); });
    lab3("<b>" + F("walk_m") + " m</b> walk", SX2 - PW8 - 0.1, 0.1, LZ4, tPath + 1.4, t3 + 0.2, "teal up plate nmx", { w: 160, dy: -10 });
    camU(tCut + 0.1, tWhere - tCut, { tx: SX2 - 0.5, ty: 0.7, tz: SZ2, dist: 10.5, az: -12, el: 18 }, "sine.inOut");
    camU(tWhere, t3 - tWhere - 0.3, { tx: SX2 - 1.5, ty: 0.3, tz: laneZ(3), dist: 15, az: -8, el: 48 }, "power2.inOut");               // up, to see the paths
    // ── reach.3 · back up over Jakarta: a hundred houses on its tiles, 24 light, a lit bar beside them; out over Bodetabek: a
    //    hundred, 1 lights ──
    const tUp = t3 - 0.25, tJ = wx("reach.3", "Jakarta,", 0), tBdt = wx("reach.3", "Bodetabek,", -0.2), tB12 = wx("reach.3", "percent.", -0.6);
    studioOff(tUp + 0.05, 0.3); veilLight(tUp, { k: 0.6, in: 0.25, out: 0.5 });
    // (stage C, the panel's M8: at this range the lights were a pale tan blur, the brightest picture in the video: darker and cooler
    //  under the grids, the lights low)
    reliefOn(tUp, { camLon: JX, camLat: -6.38, camAlt: 0.21, tgtLon: JX, tgtLat: -6.235, fov: 34, night: 0.7, lightsK: 0.14, dim: 0.35, borders: 0.8 }, 0.4);
    // the two hundreds on the map (a block of ten by ten, about a kilometre apart): small houses (a body and a ridge above it, the
    // ridge in a roof's warm grey: the panel's M8, not cubes); a house within the walk has its body lit teal. Jakarta's lit in a
    // seeded order (the 24 of reach.3 and reach.7 are among the 92 of reach.6)
    const KR = 0.0016, CW = 0.0048, SP = 0.0085, HB = 0.0026, ROOF = 0xa08470;
    const block = (lon0, lat0) => Array.from({ length: 100 }, (_, k) => [lon0 + ((k % 10) - 4.5) * SP, lat0 + (Math.floor(k / 10) - 4.5) * SP]);
    const BJ = block(106.83, -6.205), BB0 = block(106.795, -6.49);
    const ordJ = Array.from({ length: 100 }, (_, i) => i), rJ = V.rng(55);
    for (let i = 99; i > 0; i--) { const j = Math.floor(rJ() * (i + 1)); [ordJ[i], ordJ[j]] = [ordJ[j], ordJ[i]]; }
    const NJ = Math.round(F("reach_jkt")), NB = Math.round(F("reach_bdt")), N92 = Math.round(F("tj_cover_agency"));
    if (NB !== 1) throw new Error("Bodetabek's hundred no longer lights one");
    const body = ([lon, lat]) => ({ lon, lat, h: HB, w: CW, color: 0x5d6776, grow: 0 }), ridge = ([lon, lat]) => ({ lon, lat, h: HB * 1.45, w: CW * 0.72, color: ROOF, grow: 0 });
    const lit = ([lon, lat]) => ({ lon, lat, h: HB * 1.04, w: CW * 1.1, color: 0x35c6e0, grow: 0 });
    const dimJ = BJ.map(body).concat(BJ.map(ridge)), litJ = ordJ.map((k) => lit(BJ[k]));
    const dimB = BB0.map(body).concat(BB0.map(ridge)), litB = [lit(BB0[44])];
    const BIGJ = { lon: 106.83 + 6 * SP, lat: -6.205, h: F("reach_jkt") * KR, w: 0.011, color: 0x35c6e0, grow: 0 };
    const BIGB = { lon: 106.795 + 6 * SP, lat: -6.49, h: F("reach_bdt") * KR, w: 0.011, color: 0x35c6e0, grow: 0 };
    // (the statistician's S5: Jakarta's height over Bodetabek's bar, as a column of light: the kit's dashed outline drew a hair-thin
    //  solid line at this scale)
    const GHB = { lon: BIGB.lon, lat: BIGB.lat, h: F("reach_jkt") * KR, w: 0.0115, color: 0x9fe9ff, grow: 0, laser: true, zap: 0 };
    const MYCOLS = [...dimJ, ...litJ, ...dimB, ...litB, BIGJ, BIGB, GHB]; RCOLS.push(...MYCOLS);        // (every column on the map is made once, grow 0)
    tl.to(dimJ, { grow: 1, duration: 0.3, stagger: 0.003 }, tUp + 0.3);
    tl.to(litJ.slice(0, NJ), { grow: 1, duration: 0.3, stagger: 0.04 }, tJ + 0.5);
    tl.to(BIGJ, { grow: 1, duration: 0.8, ease: "power2.out" }, tJ + 1.3);
    camR(tUp + 0.1, tBdt - tUp - 0.4, { camLon: JX + 0.02, camLat: -6.37, camAlt: 0.2, tgtLon: 106.85, tgtLat: -6.21 }, "sine.inOut");
    place("Jakarta<br><b>" + p1(F("reach_jkt")) + "%</b>", BIGJ.lon, BIGJ.lat, tJ + 1.6, tBdt + 1.2, { cls: "plate mid tl tealv", w: 190, dx: 26, dy: -60, alt: 0.03 });
    tag(scene(tJ, t5, "cut"), "Within a " + F("walk_m") + " m walk of a frequent stop", "of every hundred residents", LX, 112, tJ + 0.3, t4 - 0.3, { cls: "plate", w: 600 });
    // out over Bodetabek, its four names lighting their letters again; the camera rises so both hundreds stay in the picture
    camR(tBdt - 0.4, tB12 - tBdt + 1.0, { camLon: 106.82, camLat: -6.84, camAlt: 0.3, tgtLon: 106.81, tgtLat: -6.47 }, "sine.inOut");
    const BDTB = { Bogor: ["<b>Bo</b>gor", 0.1], "Kota Depok": ["<b>De</b>pok", 0], Tangerang: ["<b>Ta</b>ngerang", 0], Bekasi: ["<b>Bek</b>asi", 0] };
    Object.entries(BDTB).forEach(([c, [h, dl]]) => unitName(c, tBdt + 0.1, (c === "Tangerang" || c === "Bekasi") ? tBdt + 1.4 : t4 - 0.1, { html: h, cls: "bdtb", dlat: dl }));
    tl.to(dimB, { grow: 1, duration: 0.3, stagger: 0.003 }, tBdt + 0.2);
    tl.to(litB, { grow: 1, duration: 0.4 }, tB12); tl.to(BIGB, { grow: 1, duration: 0.6 }, tB12 + 0.3); tl.to(GHB, { grow: 1, duration: 0.6 }, tB12 + 0.9);
    // (the editor's S14: the four lit syllables put together)
    place("<small>Bo·De·Ta·Bek</small>Bodetabek<br><b>" + p1(F("reach_bdt")) + "%</b><em>the column of light: Jakarta’s " + p1(F("reach_jkt")) + "%</em>", BIGB.lon, BIGB.lat, tB12 + 0.6, t4 + 0.6,
      { cls: "plate mid tl tealv nw", w: 330, dx: 30, dy: -70, alt: 0.012 });
    credit(t3, t5 - 0.2, "A " + F("walk_m") + " m walk of a frequent stop: the study’s count, WorldPop 2025, TransJakarta’s timetable (July 2026), the rail timetables, OpenStreetMap");
    // ── reach.4 · back over Jakarta: Mikrotrans, the neighbourhood minibuses, run their routes (grey); their stops open rings; an
    //    arrow rises from Jakarta's bar: a minimum (no level is drawn: no record says how much higher it would be) ──
    const tMin = wx("reach.4", "minimum.", -0.2), tMik = wx("reach.4", "Mikrotrans,", -0.2), tNone = wx("reach.4", "none", -0.2);
    camR(t4 - 0.3, tMik - t4 + 0.2, { camLon: 106.81, camLat: -6.42, camAlt: 0.25, tgtLon: 106.815, tgtLat: -6.228 }, "sine.inOut");
    tl.to(GHB, { grow: 0, duration: 0.4 }, t4 - 0.3);
    // (the statistician's M6: an arrow up out of the bar carries "a minimum"; no outline, so no height is implied)
    const ARX = 18, ARY = -132;
    place('<svg class="lead upar" aria-hidden="true"><line x1="' + -ARX + '" y1="' + -ARY + '" x2="' + -ARX + '" y2="' + (-ARY - 118) + '"/><path d="M ' + (-ARX - 11) + " " + (-ARY - 102) + " L " + -ARX + " " + (-ARY - 120) + " L " + (-ARX + 11) + " " + (-ARY - 102) + '"/></svg><b>a minimum</b>',
      BIGJ.lon, BIGJ.lat, tMin + 0.1, t5 + 0.2, { cls: "plate tl nw", w: 170, dx: ARX, dy: ARY, alt: F("reach_jkt") * KR + 0.002 });
    // the minibuses: short grey runs along side streets, their stops open grey rings (an illustration: the stops' places are not on
    // this machine; the count is in the card)
    const MKR = [[106.905, -6.262], [106.925, -6.248], [106.94, -6.226], [106.952, -6.205], [106.775, -6.262], [106.757, -6.247], [106.742, -6.228],
      [106.84, -6.283], [106.862, -6.292], [106.885, -6.284], [106.9, -6.3], [106.8, -6.29], [106.815, -6.3], [106.83, -6.275]];
    const MRG = MKR.map(([lon, lat]) => ring(lon, lat, 0.32, { color: 0xaab6c4 }));
    MRG.forEach((R, k) => { tl.to(R, { k: 1, duration: 0.4 }, tMik + 0.3 + k * 0.08); tl.to(R, { k: 0, duration: 0.4 }, t5 + 0.2); });
    const ROUTES = [[0, 1], [1, 2], [2, 3], [4, 5], [5, 6], [7, 8], [8, 9], [9, 10], [11, 12], [12, 13], [13, 7]];
    const MRA = ROUTES.map(([a, b], k) => arc("mikro-" + k, MKR[a][0], MKR[a][1], MKR[b][0], MKR[b][1], { lift: 0.0015, r: 0.0011, color: 0x8996a6 }));
    MRA.forEach((A, k) => { tl.to(A, { k: 1, duration: 1.1, ease: "power1.inOut" }, tMik + 0.6 + (k % 6) * 0.35); tl.to(A, { k: 0, duration: 0.4 }, t5 + 0.2); });
    // (the panel's M9 and the Indonesian reader's S7: the card in two lines, clear of the grid; "free" from the study's word list)
    tag(scene(tMik - 0.2, t5 + 0.3, "cut"), "Mikrotrans", (F("mikro_free") ? "free " : "") + "neighbourhood minibuses · frequency not known<em><b>" +
      nf(F("mikro_stops")) + "</b> of " + nf(F("tj_stops")) + " stops · drawn: grey runs and open rings</em>", LX, 112, tMik, t5, { cls: "plate", w: 600 });
    camR(tMik + 0.3, t5 - tMik, { camLon: 106.81, camLat: -6.43, camAlt: 0.26, tgtLon: 106.815, tgtLat: -6.235 }, "sine.inOut");
    // ── reach.5 · over the boundary: the rail lines stay lit; the cities and regencies around are greyed: their own buses and the
    //    angkot are not in the count; an angkot and a local bus drawn in grey outline beside the gloss ──
    const tOut = wx("reach.5", "Outside", 0), tTrn = wx("reach.5", "trains", -0.2), tSur = wx("reach.5", "surrounding", -0.2), tAng = wx("reach.5", "angkot,", -0.2);
    const BDTBC = D.units.filter((u) => !u.jakarta).map((u) => u.code), JKC = D.units.filter((u) => u.jakarta).map((u) => u.code);
    camR(t5 - 0.2, t6 - t5 + 0.2, { camLon: 106.86, camLat: -6.95, camAlt: 0.5, tgtLon: 106.84, tgtLat: -6.36 }, "sine.inOut");
    tl.set(RL, { hot: [...JKC, "-"] }, tOut - 0.05); tl.to(RL, { hotK: 0.1, duration: 0.5 }, tOut);
    RAILA.forEach((A, k) => tl.to(A, { k: 1, duration: 0.4 }, tTrn + (k % 20) * 0.02));
    RAILF.forEach((A, k) => tl.to(A, { k: 1, duration: 0.4 }, tTrn + 0.2 + (k % 20) * 0.02));
    heatOn(tSur, "r5-grey", Object.fromEntries(BDTBC.map((c) => [c, [150, 160, 172, 0.3]])), 0.45);
    place("not in the count<em>the cities’ and regencies’ own buses, and angkot</em>", 106.5, -6.36, tSur + 0.4, t6, { cls: "plate grey tl nw", w: 450, dx: -60, dy: -30, alt: 0.01 });
    const mA = scene(tAng - 0.2, t6 + 0.2, "cut");
    tag(mA, "Angkot", "a shared minibus", LX, 112, tAng, t6, { cls: "plate", w: 380 });
    // (the Indonesian reader's S8: an angkot, a short van with its side door open, and a local bus, in grey outline: not counted)
    const gA = layer(tAng, t6 + 0.2, "rise"), AX = LX, AY = 196;
    svgEl("rect", { x: AX - 16, y: AY, width: 470, height: 150, rx: 14, class: "vg-card" }, gA);
    const outl = (d) => svgEl("path", { d, class: "vg-grey" }, gA);
    outl(`M ${AX + 10} ${AY + 112} L ${AX + 10} ${AY + 62} Q ${AX + 12} ${AY + 46} ${AX + 30} ${AY + 44} L ${AX + 128} ${AY + 44} L ${AX + 156} ${AY + 72} L ${AX + 160} ${AY + 112} Z`);   // the angkot
    outl(`M ${AX + 38} ${AY + 56} L ${AX + 70} ${AY + 56} L ${AX + 70} ${AY + 78} L ${AX + 38} ${AY + 78} Z M ${AX + 124} ${AY + 52} L ${AX + 146} ${AY + 74} L ${AX + 124} ${AY + 74} Z`);
    outl(`M ${AX + 78} ${AY + 52} L ${AX + 104} ${AY + 52} L ${AX + 104} ${AY + 112} L ${AX + 78} ${AY + 112} Z`);              // its side door, open
    [AX + 40, AX + 132].forEach((cx) => svgEl("circle", { cx, cy: AY + 114, r: 13, class: "vg-grey" }, gA));
    outl(`M ${AX + 196} ${AY + 112} L ${AX + 196} ${AY + 36} Q ${AX + 196} ${AY + 26} ${AX + 206} ${AY + 26} L ${AX + 410} ${AY + 26} Q ${AX + 424} ${AY + 26} ${AX + 426} ${AY + 40} L ${AX + 430} ${AY + 112} Z`);   // the bus
    [0, 1, 2, 3, 4].forEach((k) => outl(`M ${AX + 210 + k * 40} ${AY + 40} L ${AX + 240 + k * 40} ${AY + 40} L ${AX + 240 + k * 40} ${AY + 70} L ${AX + 210 + k * 40} ${AY + 70} Z`));
    [AX + 236, AX + 386].forEach((cx) => svgEl("circle", { cx, cy: AY + 114, r: 14, class: "vg-grey" }, gA));
    T(gA, AX + 86, AY + 142, "angkot", "vg-cap", "middle"); T(gA, AX + 312, AY + 142, "a local bus", "vg-cap", "middle");
    tl.to(RL, { hotK: 0, duration: 0.4 }, t6 - 0.2); heatOff(t6 - 0.2);
    // ── reach.6 · a stop of any kind: Jakarta's tiles fill with light; of the hundred, 92 light; two plaques the same size; the camera
    //    pulls up and back; Jakarta's frequent-stop bar sinks while the 92 are lit (the statistician's S6) ──
    const tAny = wx("reach.6", "any", -0.2), tSays = wx("reach.6", "says", -0.1), tStudy = wx("reach.6", "study's", -0.2), tAgr = wx("reach.6", "agrees.", -0.2);
    RAILA.concat(RAILF).forEach((A) => tl.to(A, { k: 0, duration: 0.4 }, t6));                                // (an arc's k is how much of it is drawn)
    camR(t6 - 0.2, t7 - t6, { camLon: 106.84, camLat: -6.4, camAlt: 0.25, tgtLon: 106.84, tgtLat: -6.21 }, "sine.inOut");
    heatOn(tSays, "r6-tj", Object.fromEntries(JKC.map((c) => [c, [80, 200, 230, 0.3]])), 0.5);
    tl.to(litJ.slice(NJ, N92), { grow: 1, duration: 0.25, stagger: 0.025 }, tSays + 0.3);
    tl.to(BIGJ, { grow: 0, duration: 0.4 }, tSays);
    tl.to(dimB.concat(litB, [BIGB, GHB]), { grow: 0, duration: 0.4 }, t6 - 0.2);                  // (the motion designer's S10: no leftover grid under the subtitles)
    tag(scene(tSays - 0.2, t7, "cut"), "Within 500 m of any TransJakarta stop", "<span class='krow'>Jakarta’s transport agency (Dishub) <b>" + p1(F("tj_cover_agency")) + "%</b></span>" +
      "<span class='krow'>the study’s own count <b>" + p1(F("tj_cover_study")) + "%</b></span>", LX, 112, tSays + 0.3, t7 - 0.2, { cls: "plate key", w: 620 });
    // (the editor's S15: "92 of the hundred" tied to its grid by a leader)
    place(leader(70, 26, 0, 22) + "<b>" + N92 + "</b> of the hundred", BJ[9][0] + SP * 0.5, BJ[9][1], tSays + 1.4, t7 - 0.2, { cls: "plate tl nw", w: 220, dx: 70, dy: 26, alt: 0.004 });
    credit(t6 + 0.2, t7 - 0.2, "92.4%: Dinas Perhubungan DKI Jakarta, Busworld Southeast Asia 2026 slides · the study’s count: within 500 m in a straight line, TransJakarta’s timetable (July 2026)");
    // ── reach.7 · In short: the two hundreds from above; 24 lit in Jakarta, 1 around it; the third lamp lights amber in the row of
    //    five (the gantry's lamps, shown over the map) ──
    inShort("reach.7", t8 - 0.3);
    const tFewP = wx("reach.7", "people.", -0.4);
    heatOff(t7 - 0.4, 0.5); tl.to(litJ.slice(NJ, N92), { grow: 0, duration: 0.4 }, t7 - 0.3);
    tl.to(BIGJ, { grow: 1, duration: 0.5 }, t7 - 0.2); tl.to(dimB.concat(litB, [BIGB]), { grow: 1, duration: 0.4, stagger: 0.002 }, t7 - 0.2); tl.to(GHB, { grow: 1, duration: 0.5 }, t7 + 0.2);
    camR(t7 - 0.3, 2.0, { camLon: 106.75, camLat: -6.62, camAlt: 0.62, tgtLon: 106.76, tgtLat: -6.36 }, "power2.inOut");   // (the blocks right of the row of lamps, larger)
    camR(t7 + 1.75, t8 - t7 - 2.1, { camAlt: 0.6, camLon: 106.745 }, "sine.inOut");
    place("Jakarta<br><b>" + p1(F("reach_jkt")) + "%</b><em>a minimum</em>", BIGJ.lon, BIGJ.lat, t7 + 0.8, t8 - 0.2, { cls: "plate mid tl tealv", w: 190, dx: 26, dy: -40, alt: 0.03 });
    place("Bodetabek<br><b>" + p1(F("reach_bdt")) + "%</b><em>light: Jakarta’s height</em>", BIGB.lon, BIGB.lat, t7 + 1.0, t8 - 0.2, { cls: "plate mid tl tealv nw", w: 250, dx: 26, dy: -124, alt: 0.03 });
    const mR = scene(t7 - 0.2, t8 - 0.2, "cut");
    const LR7 = box(mR, "lamprow plate", LAMPN.map((n, i) => '<span class="lmp l' + i + '"><i></i>' + n + "</span>").join(""), LX, 182, 1240);
    on(LR7, t7 + 0.3, t8 - 0.4, { y: 8, in: 0.4 });
    [0, 1].forEach((i) => LR7.querySelector(".l" + i).classList.add(LANS[i]));
    const L2 = LR7.querySelector(".l2"); tl.set(L2, { attr: { class: "lmp l2 amber" } }, tFewP);
    tag(mR, "", "a stop within a walk: <b>few people</b>", LX, 246, tFewP + 0.3, t8 - 0.4, { cls: "ans plate amberans", w: 520 });
    lampLit(2, tFewP);                                                                     // (the gantry's own lamp, seen again in reach.8)
    // ── reach.8 · down from the map to one house's door on the road: a motorbike stands at the door; a bus stop glows far down
    //    the street ──
    const tCut8 = t8 + 0.5, H8 = HOUSES[4 * HCOLS + 6];
    camR(t8 - 0.3, tCut8 - t8 + 0.3, { camLon: 106.70, camLat: -6.235, camAlt: 0.012, tgtLon: 106.70, tgtLat: -6.227 }, "power2.in");
    tl.to(MYCOLS, { grow: 0, duration: 0.3 }, tCut8 - 0.3);
    reliefOff(tCut8 + 0.05, 0.3); veilLight(tCut8, { k: 0.7, in: 0.3, out: 0.5 });
    studioOn(tCut8, { tx: H8.door[0] + 1.6, ty: 0.5, tz: laneZ(4), dist: 6.6, az: -34, el: 9, night: 0.45 }, 0.35);
    const M8 = veh("moto", "amber", H8.door[0] + 0.1, H8.door[2] + 0.25, tCut8 - 0.1, cEnd + 0.8, { s: 1.4 }); vSet(M8, tCut8 - 0.05);
    const STP8 = addU({ kind: "bars", x: -5.2, y: 0, z: laneZ(4) + 0.55, bars: [bx(-0.04, 0, 0.3, 0.08, 1.2, 0.08, "steelLit"), bx(-0.5, 1.12, 0, 1.0, 0.07, 0.7, "slate"),
      bx(-0.45, 0, -0.3, 0.9, 0.06, 0.06, "steelLit"), bx(-0.22, 1.25, 0.32, 0.44, 0.22, 0.04, "cyan")] }, tCut8 - 0.1, cEnd + 0.8);
    vSet(STP8, tCut8 - 0.05);
    const SG8 = spot(-5.2, 1.4, laneZ(4) + 0.9, tCut8, cEnd + 0.8, { size: 3.4, color: 0x7fe9ff, seed: 97 }); tl.to(SG8, { on: 0.9, duration: 0.5 }, tCut8 + 0.4);
    const W8 = spot(H8.win[0], H8.win[1], H8.win[2] + 0.05, tCut8, cEnd + 0.8, { size: 1.5, color: 0xffd9a0, seed: 98 }); tl.to(W8, { on: 1, duration: 0.4 }, tCut8 + 0.2);
    // (stage C, the panel's M1: the motorbike seen from its side, so its two wheels, body and handlebar read; the stop glows down the lane)
    camU(tCut8 + 0.2, cEnd - tCut8 + 0.6, { tx: H8.door[0] + 2.6, ty: 0.5, tz: laneZ(4), dist: 6.4, az: -4, el: 7 }, "sine.inOut");
  }

  // ═════════════ 6 · as fast as a motorbike? ═════════════
  // The road from above under a plaque, "the study's model"; the fourth lamp takes the pointer. One trip on two lanes: a
  // motorbike from the door to the towers; a bead of light that walks to the stop (footprints of light), waits while a clock
  // turns, rides a bus, changes to a train and walks the last stretch: door to door. Then the race: all hundred set off twice;
  // a dial counts in the motorbike's own time; at 1x every motorbike is in, at 1.5x 8 buses and trains (8%). The camera flies
  // back to the houses: 39 never left, a ring round each door (no bus or train within reach, in the model). At one of them an
  // angkot, grey and outlined: not in the model; four local buses, lit: in it. The dial runs on: by 2x 26, by 3x 54, 7 more after.
  // An ojek at a door, a clock and a coin; then the race again with an ojek whenever it is faster, 21 ringed. Two rows of lit bars, the model's times and BPS's in five bands, the first band short; a
  // frosted ring over the dial, rough; the hundred dim together. In short: the fourth lamp lights amber inside its frosted ring.
  {
    const c0 = BEG("time"), t1 = at("time.1"), t2 = at("time.2"), t3 = at("time.3"), t4 = at("time.4"), t5 = at("time.5");
    const t6 = at("time.6"), t7 = at("time.7"), t8 = at("time.8"), cEnd = END("time");
    chapKick("time", t1 + 0.4);
    // ── the lead and time.1 · the road from above; a plaque, "the study's model"; the fourth lamp takes the pointer ──
    // (stage C, the panel's M10 and the viewer's M7: what the model is, on a card at the standard size; a closer three-quarter
    //  view, the houses left, the towers right)
    camU(c0 + 0.1, t1 - c0 + 0.6, { tx: 13, ty: 0.8, tz: 1.0, dist: 38, az: -26, el: 24 }, "power2.inOut");
    tag(scene(t1 + 0.3, t2 + 0.2, "cut"), "The study’s model", "the bus and train timetables and the roads,<br>run over " + nf(F("model_trips")) + " commuter trips from BPS’s survey", LX, 112, t1 + 0.5, t2, { cls: "plate", w: 560 });
    lampPoint(3, wx("time.1", "No,", -0.3), t2 + 0.4);
    lampName(3, wx("time.1", "No,", -0.6), t2 + 0.6);
    camU(t1 + 0.7, t2 - t1, { tx: 12, dist: 36, az: -20, el: 22 }, "sine.inOut");
    // ── time.2 · one trip, twice: a motorbike from the door to the towers; a bead that walks to the stop (footprints of light),
    //    waits while a clock turns, rides a bus, changes to a train and walks the last stretch ──
    const H2 = HOUSES[2 * HCOLS + 15], L2z = laneZ(2), tMo = wx("time.2", "motorbike", -0.1), tDoor = wx("time.2", "door", -0.2);
    const tWalk = wx("time.2", "way", -0.4), tWait = wx("time.2", "wait", -0.5), tCh = wx("time.2", "changes.", -0.4);
    const M2 = veh("moto", "amber", H2.door[0], H2.door[2], t2 - 0.3, t3 + 0.2, { s: 1.3 }); vSet(M2, t2 - 0.2);
    tl.to(M2, { z: L2z, duration: 0.3 }, tMo); tl.to(M2, { x: EXITX, duration: 0.6, ease: "none" }, tMo + 0.25);
    tl.to(M2, { x: TOWX - 3.0, z: -1.5, duration: 1.5, ease: "power1.inOut" }, tMo + 0.85);
    // (the bead floats a little above the ground, so it shows over the bus's and the train's roofs as it rides)
    const BD = spot(H2.door[0] + 0.2, 0.95, H2.door[2] + 0.1, t2 - 0.3, t3 + 0.2, { size: 2.4, color: 0xbff4ff, seed: 140 });
    tl.to(BD, { on: 1, duration: 0.3 }, tDoor - 0.3);
    // the walk to the stop: along the lane to the cross street, then to the stop by the busway (footprints appear behind it)
    const SXs = -0.4, SZs = BUSZ - 0.7, W1 = [H2.door[0] + 0.2, L2z], W2 = [-1.4, L2z], W3 = [SXs, SZs];
    tl.to(BD, { z: L2z, duration: 0.3 }, tDoor); tl.to(BD, { x: W2[0], duration: 1.1, ease: "none" }, tDoor + 0.3); tl.to(BD, { x: SXs, z: SZs, duration: 0.6, ease: "none" }, tDoor + 1.4);
    const NF = 14, FP = addU({ kind: "bars", x: 0, y: 0, z: 0, bars: Array.from({ length: NF }, (_, k) => { const u = k / (NF - 1), x = u < 0.7 ? W1[0] + (W2[0] - W1[0]) * (u / 0.7) : W2[0] + (SXs - W2[0]) * ((u - 0.7) / 0.3);
      const z = u < 0.7 ? L2z : L2z + (SZs - L2z) * ((u - 0.7) / 0.3); return bx(x - 0.05, 0.01, z + (k % 2 ? 0.08 : -0.08), 0.1, 0.02, 0.07, "rkSteel"); }) }, tDoor, t3 + 0.2);
    FP.bars.forEach((b, k) => tl.to(b, { grow: 1, duration: 0.15 }, tDoor + 0.2 + k * (1.8 / NF)));
    const STP2 = addU({ kind: "bars", x: SXs, y: 0, z: SZs - 0.1, bars: [bx(-0.04, 0, -0.3, 0.08, 1.2, 0.08, "steelLit"), bx(-0.5, 1.12, 0, 1.0, 0.07, 0.7, "slate"), bx(-0.22, 1.25, -0.32, 0.44, 0.22, 0.04, "cyan")] }, t2, t3 + 0.2);
    vSet(STP2, t2 + 0.1);
    // the wait: a clock in the corner turns; the bus comes, the bead rides it east; at the change it steps across to a train
    const gW = layer(tWait - 0.4, tCh + 0.6, "cut"), KW = clockFace(gW, 1660, 560, 56);
    KW.set(7, 10, 0); KW.run(7, 7 + 7 / 60, tWait - 0.2, 1.4); tl.fromTo(KW.g, { opacity: 0 }, { opacity: 1, duration: 0.3, immediateRender: false }, tWait - 0.4);
    T(gW, 1660, 680, "the wait", "clk-l", "middle");
    const BU2 = veh("bus", "teal", -9, BUSZ, t2, t3 + 0.2, { s: 1.4 }); vSet(BU2, tWait - 0.6);
    tl.fromTo(BU2, { x: -9 }, { x: SXs, duration: 1.1, ease: "power2.out", immediateRender: false }, tWait - 0.4);
    const XCH = 9.5;
    tl.to(BU2, { x: XCH, duration: 1.0, ease: "power1.inOut" }, tWait + 0.8); tl.to(BD, { x: XCH, z: BUSZ, duration: 1.0, ease: "power1.inOut" }, tWait + 0.8);
    const TR2 = train(XCH + 1.2, RAILZ, 2, "cyan", t2, t3 + 0.2, { pant: true }); vSet(TR2, tCh - 0.6);
    tl.to(BD, { x: XCH + 1.0, z: RAILZ, duration: 0.4 }, tCh); tl.to(TR2, { x: TOWX - 7, duration: 1.0, ease: "power1.inOut" }, tCh + 0.45);
    tl.to(BD, { x: TOWX - 8.2, duration: 1.0, ease: "power1.inOut" }, tCh + 0.45);
    tl.to(BD, { x: TOWX - 3.0, z: 1.5, duration: 0.6 }, tCh + 1.5);
    tag(scene(tDoor - 0.2, t3, "cut"), "Door to door", "the whole trip: the way to the stop, the wait, the changes", LX, 112, tDoor, t3 - 0.2, { cls: "plate", w: 620 });
    camU(t2 - 0.2, tMo - t2 + 0.3, { tx: H2.door[0] + 2, ty: 0.5, tz: L2z, dist: 11, az: -30, el: 22 }, "power2.inOut");
    // (closer, riding along with it: the C list's thin band)
    camU(tMo + 0.2, 0.6, { tx: EXITX + 0.4, ty: 0.5, tz: L2z - 0.2, dist: 9, az: -24, el: 20 }, "sine.inOut");
    camU(tMo + 0.85, 1.5, { tx: TOWX - 2.6, ty: 0.5, tz: -1.4, dist: 9.5, az: -24, el: 20 }, "power1.inOut");
    camU(tDoor - 0.6, 1.1, { tx: H2.door[0] + 3, ty: 0.5, tz: L2z + 0.4, dist: 10.5, az: -24, el: 27 }, "power2.inOut"); // back to the bead, then along with it
    camU(tDoor + 0.55, tWait - tDoor - 0.6, { tx: -2.5, ty: 0.5, tz: (L2z + SZs) / 2, dist: 11, az: -22, el: 26 }, "sine.inOut");
    camU(tWait + 0.3, tCh + 1.8 - tWait, { tx: 14, ty: 0.8, tz: 6.5, dist: 25, az: -4, el: 24 }, "sine.inOut");
    // ── the race (time.3, then on in time.6): all hundred set off twice; the dial counts in the motorbike's own time ──
    const RACE = [F("race_0_1_0"), F("race_1_0_1_5"), F("race_1_5_2_0"), F("race_2_0_3_0"), F("race_3_0_inf")];
    const N15 = Math.round(RACE[0] + RACE[1]), N2 = Math.round(RACE[0] + RACE[1] + RACE[2]), N3 = Math.round(RACE[0] + RACE[1] + RACE[2] + RACE[3]);
    const NIN = Math.round(F("routable_pct")), NNO = HN - NIN;
    if (N15 !== Math.round(F("w4_pct")) || NNO !== Math.round(F("w4_noroute"))) throw new Error("the race's counts no longer match the record");
    const tGo = t3 + 0.25, tOneHalf = wx("time.3", "one", -0.4);
    // the dial's segments: [n0, n1, t0, t1] (n: multiples of the motorbike's time); held still between them
    const SEG = [[0, 1, tGo, tGo + 1.8], [1, 1.5, tOneHalf, tOneHalf + 1.3], [1.5, 2, t6 + 0.2, t6 + 1.5], [2, 3, t6 + 1.9, t6 + 3.4], [3, 3.6, t6 + 3.7, t6 + 4.6]];
    const dialT = (n) => { for (const [a, b, ta, tb] of SEG) if (n <= b + 1e-9) return n < a ? ta : ta + (tb - ta) * (n - a) / (b - a); return SEG[SEG.length - 1][3]; };
    // each trip's multiple m: 3 within 1.5x, 11 more by 2x, 20 more by 3x, 5 after; the rest never move. A seeded order of houses
    const ordR = Array.from({ length: HN }, (_, i) => i), rR = V.rng(79);
    for (let i = HN - 1; i > 0; i--) { const j = Math.floor(rR() * (i + 1)); [ordR[i], ordR[j]] = [ordR[j], ordR[i]]; }
    const mOf = (k) => k < N15 ? 1.15 + 0.3 * k / N15 : k < N2 ? 1.55 + 0.4 * (k - N15) / (N2 - N15) : k < N3 ? 2.05 + 0.9 * (k - N2) / (N3 - N2) : k < NIN ? 3.1 + 0.45 * (k - N3) / (NIN - N3) : null;
    // a move along a path of legs [[x, z], ...] as the dial runs from 0 to m (breakpoints at the legs' ends and the dial's)
    const moveAlong = (it, pts, m, y) => { const segL = pts.slice(1).map((p, i) => Math.hypot(p[0] - pts[i][0], p[1] - pts[i][1])), L = segL.reduce((a, b) => a + b, 0);
      const cum = [0]; segL.forEach((l) => cum.push(cum[cum.length - 1] + l / L));
      const posAt = (f) => { for (let i = 0; i < segL.length; i++) if (f <= cum[i + 1] + 1e-9) { const u = (f - cum[i]) / (cum[i + 1] - cum[i] || 1); return [pts[i][0] + (pts[i + 1][0] - pts[i][0]) * u, pts[i][1] + (pts[i + 1][1] - pts[i][1]) * u]; } return pts[pts.length - 1]; };
      const ns = [...new Set([0, ...cum.map((c) => c * m), ...SEG.flatMap(([a, b]) => [a, b]).filter((n) => n < m), m])].sort((a, b) => a - b);
      for (let i = 0; i < ns.length - 1; i++) { const ta = dialT(ns[i]), tb = dialT(ns[i + 1]); if (tb - ta < 0.005) continue;
        const [x, z] = posAt(ns[i + 1] / m); const o = { x, z, duration: tb - ta, ease: "none" }; if (y != null) o.y = y; tl.to(it, o, ta); } };
    // (the arrivals line up from the middle lanes outward, so the first three stand in the middle, in sight)
    const LORD = [4, 5, 3, 6, 2, 7, 1, 8, 0, 9];
    const FINM = (k) => [30.2 + Math.floor(k / 10) * 0.6, laneC(k % 10) * 0.92], FINP = (k) => [36.6 + Math.floor(k / 10) * 0.62, laneC(LORD[k % 10]) * 0.92];
    const RM = HOUSES.map((H, k) => veh("moto", "amber", H.door[0], H.door[2], t3 - 0.4, cEnd + 0.6));
    RM.forEach((v, k) => { vSet(v, t3 - 0.3); const H = HOUSES[k]; moveAlong(v, [[H.door[0], H.door[2]], [H.door[0], laneZ(H.r)], [EXITX, laneZ(H.r)], FINM(k)], 1); });
    const PT = HOUSES.map((H) => addU({ kind: "lights", n: 1, w: 0, d: 0, x: H.door[0] + 0.25, y: 0.25, z: H.door[2] + 0.2, size: 2.6, color: 0x35c6e0, k: 1, t: 0, on: 0, seed: 200 + H.i }, t3 - 0.4, cEnd + 0.6));
    tl.to(PT, { on: 0.55, duration: 0.4 }, t3 - 0.2);
    const ARR = [];
    ordR.forEach((h, k) => { const m = mOf(k); if (m == null) return; const H = HOUSES[h], slot = ARR.length; ARR.push({ h, k, m });
      moveAlong(PT[h], [[H.door[0] + 0.25, H.door[2] + 0.2], [H.door[0] + 0.25, laneZ(H.r)], [EXITX, laneZ(H.r) + 0.3], FINP(slot)], m);
      tl.to(PT[h], { on: 1, duration: 0.25 }, dialT(m)); });
    // the dial (over the road, top right): a needle over 0 .. 3.6 multiples, marks at 1x, 1.5x, 2x, 3x; the count of buses and
    // trains in under it
    // (stage C, the panel's M11: "1x" collided with "1.5x" and the needle crossed the count. The marks' words now stand outside the
    //  arc, the count under the dial, a caption over it; the dial shows only while it counts (time.3, time.6) and for its frosted ring)
    const gD = layer(t3 - 0.2, t8 - 0.2, "cut"), DX = 1636, DY = 318, DR = 112, ang = (n) => -135 + n * (270 / 3.6);
    const dg = svgEl("g", { transform: `translate(${DX},${DY})` }, gD);
    svgEl("circle", { cx: 0, cy: 0, r: DR + 50, class: "dial-bg" }, dg);
    svgEl("path", { d: `M ${(DR * Math.sin(-135 * Math.PI / 180)).toFixed(1)} ${(-DR * Math.cos(-135 * Math.PI / 180)).toFixed(1)} A ${DR} ${DR} 0 1 1 ${(DR * Math.sin(135 * Math.PI / 180)).toFixed(1)} ${(-DR * Math.cos(135 * Math.PI / 180)).toFixed(1)}`, class: "dial-arc" }, dg);
    [[1, "1×"], [F("w4_k"), "1.5×"], [2, "2×"], [3, "3×"]].forEach(([n, s]) => { const a = ang(n) * Math.PI / 180;
      svgEl("line", { x1: (DR - 14) * Math.sin(a), y1: -(DR - 14) * Math.cos(a), x2: (DR + 6) * Math.sin(a), y2: -(DR + 6) * Math.cos(a), class: "dial-tk" + (n === F("w4_k") ? " k" : "") }, dg);
      T(dg, (DR + 30) * Math.sin(a), -(DR + 30) * Math.cos(a) + 9, s, "dial-l" + (n === F("w4_k") ? " k" : ""), "middle"); });
    const ND = svgEl("line", { x1: 0, y1: 14, x2: 0, y2: -(DR - 22), class: "dial-n" }, dg); svgEl("circle", { cx: 0, cy: 0, r: 8, class: "dial-hub" }, dg);
    V.origin(ND, "0 0"); tl.set(ND, { rotation: ang(0) }, 0);
    SEG.forEach(([a, b, ta, tb]) => tl.fromTo(ND, { rotation: ang(a) }, { rotation: ang(b), duration: tb - ta, ease: "none", immediateRender: false }, ta));
    T(dg, 0, -(DR + 64), "trip time, in motorbike trips", "dial-cap", "middle");
    tl.fromTo(dg, { opacity: 0 }, { opacity: 1, duration: 0.4, immediateRender: false }, t3 - 0.1);
    svgEl("rect", { x: -150, y: DR + 66, width: 300, height: 44, rx: 12, class: "dial-cbg" }, dg);
    const CNT = T(dg, 0, DR + 96, "", "dial-c", "middle");
    [[tGo + 1.85, "every motorbike in"], [dialT(F("w4_k")) + 0.05, "bus or train in: " + N15 + " of 100"], [dialT(2) + 0.05, "bus or train in: " + N2 + " of 100"], [dialT(3) + 0.05, "bus or train in: " + N3 + " of 100"],
      [dialT(3.6) + 0.05, "bus or train in: " + NIN + " of 100"]].forEach(([t, s]) => tl.set(CNT, { textContent: s }, t));
    // (the panel's M11: the camera on the other side of the finish, the towers behind the pack, not in front of it)
    const CAMF = { tx: 34.2, ty: 0.9, tz: 0.4, dist: 19.5, az: -44, el: 25 };
    camU(t3 - 0.3, 2.0, CAMF, "power2.inOut");                                                                                         // at the finish, looking back
    // the three that keep up: teal vehicles where their lights arrive, each with a ring that pulses; "3%" on a solid card
    ARR.slice(0, N15).forEach(({ m }, j) => { const [x, z] = FINP(j), ta = dialT(m);
      const B = veh("bus", "teal", x + 0.5, z, t3, cEnd + 0.6, { s: 1.0 }); vOn(B, ta + 0.05, 0.3);
      const R = model("zonering", { x: x + 0.5, y: 0.03, z, r: 0.62, color: 0x7fe9ff, k: 0, on: 1, drop: 0 }, t3, t4 + 0.3);
      tl.to(R, { k: 1, duration: 0.5 }, ta + 0.1); tl.fromTo(R, { on: 1 }, { on: 0.55, duration: 0.45, ease: "sine.inOut", yoyo: true, repeat: 5, immediateRender: false }, ta + 0.6);
      tl.to(R, { k: 0, duration: 0.3 }, t4); });
    lab3("<b>" + Math.round(F("w4_pct")) + "%</b><em>within " + F("w4_k") + " times<br>the motorbike’s time, in the model</em>", FINP(0)[0] + 0.5, 0.9, FINP(0)[1], tOneHalf + 1.6, t4 - 0.1, "teal up plate solid", { w: 260, dy: -26 });
    credit(t3, t5 - 0.1, "The race: the study’s model of " + nf(F("model_trips")) + " commuter trips drawn from BPS’s 2023 flows, timed door to door by motorbike and by bus or train");
    // ── time.4 · back to the houses: 61 never left; a ring round each door: no bus or train within a 1.5 km walk, in the model ──
    const tRing = wx("time.4", "finds", -0.3);
    camU(t4 - 0.3, 2.2, { tx: -12, ty: 0.4, tz: 2.6, dist: 25, az: -10, el: 44 }, "power2.inOut");              // (the houses above the source strip)
    const STILL = ordR.slice(NIN);
    const RINGS6 = STILL.map((h, k) => { const H = HOUSES[h]; return model("zonering", { x: H.door[0] + 0.25, y: 0.03, z: H.door[2] + 0.15, r: 0.62, color: 0xa8b6c8, k: 0, on: 1, drop: 0 }, t4 - 0.2, cEnd + 0.6); });
    RINGS6.forEach((R, k) => tl.to(R, { k: 1, duration: 0.6, ease: "power1.inOut" }, tRing + (k % 20) * 0.04));
    lab3("no bus or train within reach, in the model: <b>" + Math.round(F("w4_noroute")) + "%</b><em>a walk of " + F("max_walk_km") + " km, or an ojek ride of " + F("ojek_max_km") + " km</em>", -12, 1.4, -6.2, tRing + 0.9, t5 + 0.4, "nmx up plate nw", { w: 620, dy: 46 });
    // ── time.5 · at one of the 39: an angkot pulls up, grey, outlined: not in the model; then four local buses, lit, pass one after
    //    another: the four services in the model, their names on a card ──
    const H5 = HOUSES[STILL.find((h) => HOUSES[h].r === 4 && HOUSES[h].c > 3 && HOUSES[h].c < 11) ?? STILL.find((h) => HOUSES[h].r === 4)], L5 = laneZ(4);
    const tAng = wx("time.5", "angkot,", -0.4), tFour = wx("time.5", "four", -0.4), tOSM = wx("time.5", "OpenStreetMap", -0.3), tLim = wx("time.5", "limit", -0.2);
    if (F("n_bus_services") !== 4 || F("bus_names").length !== 4) throw new Error("the model no longer has four local bus services");
    camU(t5 - 0.2, tAng - t5, { tx: H5.door[0] + 1.4, ty: 0.4, tz: L5 + 0.5, dist: 12, az: -14, el: 34 }, "power2.inOut");
    camU(tAng, t6 - tAng, { tx: H5.door[0] + 1.6, az: 14, el: 30, dist: 12.5 }, "sine.inOut");                                      // circling the house
    const AK = veh("van", "grey", H5.door[0] - 3.5, L5, t5, t6 + 0.2, { s: 1.5 }); vSet(AK, tAng - 0.1);
    tl.to(AK, { x: H5.door[0] + 0.4, duration: 1.0, ease: "power2.out" }, tAng);
    const AO = addU({ kind: "outline", x: H5.door[0] + 0.4, y: 0, z: L5, w: 1.5, h: 0.9, d: 0.75, on: 0, color: 0xb4c3d2 }, tAng, t6 + 0.2); tl.to(AO, { on: 0.9, duration: 0.4 }, tAng + 0.9);
    lab3("<b>angkot</b>, a shared minibus<em>not in the model</em>", H5.door[0] + 0.4, 1.0, L5, tAng + 0.6, t6, "nmx up plate grey", { w: 300, dy: -6 });
    const LB5 = [0, 1, 2, 3].map((k) => { const v = veh("bus", "teal", H5.door[0] - 7, L5 + 1.7, t5, t6 + 0.2, { s: 1.1 }); vSet(v, tFour + k * 0.28 - 0.1);
      tl.to(v, { x: H5.door[0] + 4.6 - k * 1.5, duration: 1.7, ease: "power2.out" }, tFour + k * 0.28); return v; });
    lab3("<b>four</b> local bus services<em>in the model</em>", H5.door[0] + 2.4, 0.85, L5 + 1.7, tFour + 1.5, t6, "teal nmx plate nw", { w: 300, dy: 150 });
    tag(scene(tLim - 0.2, t6 + 0.2, "cut"), "A limit of the model", F("bus_names").slice(0, 2).join(" · ") + "<br>" + F("bus_names").slice(2).join(" · ") + "<br>the local bus services OpenStreetMap maps", LX, 112, tOSM, t6, { cls: "plate", w: 820 });
    credit(t5 + 0.3, t6 - 0.1, "Local bus routes outside Jakarta: © OpenStreetMap contributors, read by the study");
    // ── time.6 · the dial runs on: by 2x 14 are in, by 3x 34, 5 more after; the 39 line up at the towers by their motorbikes ──
    const tTyp = wx("time.6", "typically", -0.3);
    camU(t6 - 0.3, 2.0, CAMF, "power2.inOut");
    const tTakes = wx("time.6", "It", -0.2), tSaved = wx("time.6", "saved", -0.4), tFare6 = wx("time.6", "fare.", -0.4), tIf = wx("time.6", "If", -0.2), t21 = wx("time.6", Math.round(F("w4_fastest")) + "", -0.3), tAns = wx("time.6", "answer", -0.2);
    tag(scene(tTyp - 0.2, tTakes + 0.3, "cut"), "Where the model finds a trip", "typically <b>" + p1(F("w4_p50")) + " times</b> the motorbike’s time", LX, 112, tTyp + 0.1, tTakes - 0.1, { cls: "plate", w: 520 });
    // an ojek at a door on "ojek": a clock for the time it saves, a coin for its fare; the model takes it only where the first is worth the second
    const HO = HOUSES[ordR.slice(N2, N3).find((h) => HOUSES[h].r === 4) ?? ordR[N2]], LO = laneZ(HO.r);
    const OJ6 = veh("ojek", "teal", HO.door[0] - 4, LO, t6, t7 + 0.2, { s: 1.5 }); vSet(OJ6, tTakes);
    tl.to(OJ6, { x: HO.door[0] + 0.2, duration: 1.0, ease: "power2.out" }, tTakes + 0.1);
    tl.to(OJ6, { x: HO.door[0] + 7, duration: 1.5, ease: "power1.in" }, tIf - 0.9);
    camU(tTakes, 1.3, { tx: HO.door[0] + 0.6, ty: 0.5, tz: LO, dist: 10.5, az: -12, el: 22 }, "power2.inOut");
    camU(tTakes + 1.3, tIf - tTakes - 1.5, { az: 4, dist: 10 }, "sine.inOut");
    const gO = layer(tSaved - 0.1, tIf + 0.2, "cut"), KO = clockFace(gO, 560, 730, 60);
    KO.set(7, 0, 0); KO.run(7, 7 + 15 / 60, tSaved, 1.0); tl.fromTo(KO.g, { opacity: 0 }, { opacity: 1, duration: 0.3, immediateRender: false }, tSaved - 0.1);
    T(gO, 560, 856, "the time saved", "clk-l", "middle");
    const CO6 = addU({ kind: "flow", pts: [[HO.door[0] + 2.2, 2.4, LO], [HO.door[0] + 2.2, 1.7, LO], [HO.door[0] + 2.2, 1.0, LO]], color: "amber", bead: "coin", n: 1, speed: 1.6, stopAt: 0.999, t: 0, on: 0 }, tFare6 - 0.2, tIf + 0.2);
    tl.fromTo(CO6, { t: 0 }, { t: 0.62, duration: 0.6, ease: "power2.in", immediateRender: false }, tFare6 - 0.1); tl.set(CO6, { on: 1 }, tFare6 - 0.1);
    lab3("the fare", HO.door[0] + 2.2, 0.5, LO, tFare6 + 0.3, tIf, "amber plate nmx nw", { w: 130, dy: 30 });
    tl.to(dg, { opacity: 0, duration: 0.4 }, tTakes - 0.2);
    // then the same race with an ojek whenever it is faster: back at the finish, the next thirteen lights brighten inside rings, 21 in all
    const NFST = Math.round(F("w4_fastest"));
    if (!(NFST > N15 && NFST <= NIN)) throw new Error("the fastest way's share no longer lies between the two");
    camU(tIf - 0.2, 1.8, CAMF, "power2.inOut");
    camU(tIf + 1.7, t7 - tIf - 2.2, { dist: 17.8, az: -40 }, "sine.inOut");
    // (thirteen more buses line up behind the eight, in the pale teal of "what if")
    for (let k = N15; k < NFST; k++) { const j = k - N15, v = veh("bus", "carCyan", FINP(0)[0] + 0.5 + 1.4 * (1 + Math.floor(j / 8)), laneC(LORD[j % 8]) * 0.92, tIf, t7 + 0.4, { s: 1.0 });
      vOn(v, t21 + j * 0.06, 0.3); vOff(v, t7 - 0.1, 0.3); }
    tag(scene(tIf - 0.2, t7, "cut"), "An ojek whenever it is faster", "<b>" + NFST + "%</b> within " + F("w4_k") + " times the motorbike’s time, not " + Math.round(F("w4_pct")) + "%", LX, 112, t21 + 0.2, t7 - 0.2, { cls: "plate", w: 640 });
    tag(scene(tAns - 0.2, t7, "cut"), "", "the answer would become: <b>for some trips</b>", LX, 224, tAns + 0.4, t7 - 0.2, { cls: "plate", w: 560 });
    // ── time.7 · two rows of lit bars: the model's commute times and BPS's, in five bands; the first band short; a frosted ring
    //    closes over the dial; on "no one's own trip" the hundred dim together ──
    const BANDS = F("t5_bands").map((b, i) => [bandId(b), bandSay(b, i === 0 ? " min" : "")]);
    // (each band a pair side by side: the model's bar, white, then BPS's, blue; read from the south, over the road)
    const KB7 = 0.075, BX7 = (i) => 18.6 + i * 2.4, BZm = -8.4, BZb = -8.4;
    // (stage C, the panel's M12: the model's bars in the frosted grey of "rough", the survey's in a calm slate, never blue; the first
    //  band's two values labelled and the gap between them glowing on the model's bar; the other bands dimmed)
    const MB = cols3({ vals: BANDS.map(([b]) => F("t5m_" + b)), x: BX7(0) - 0.47, dx: 2.4, z: BZm, w: 0.8, K: KB7, style: "rkSteel" }, t7 - 0.3, t8 + 0.4);
    const BB = cols3({ vals: BANDS.map(([b]) => F("t5b_" + b)), x: BX7(0) + 0.47, dx: 2.4, z: BZb, w: 0.8, K: KB7, style: "slate" }, t7 - 0.3, t8 + 0.4);
    if (!(F("t5m_lt30") < F("t5b_lt30"))) throw new Error("the time test's first band no longer runs short");
    const GAP7 = addU({ kind: "bars", x: 0, y: 0, z: 0, bars: [{ x: BX7(0) - 0.47, z: BZm, w: 0.82, d: 0.82, h: F("t5m_lt30") * KB7, style: "rkSteel", grow: 0, band: [F("t5m_lt30") * KB7, F("t5b_lt30") * KB7] }] }, t7 - 0.3, t8 + 0.4);
    const tSet = wx("time.7", "set", -0.2), tShort = wx("time.7", "short", -0.3), tRough = wx("time.7", "rough,", -0.2), tOwn = wx("time.7", "one's", -0.3);
    BANDS.forEach((_, i) => { MB.rise(i, tSet + i * 0.12, 0.7); BB.rise(i, tSet + 0.3 + i * 0.12, 0.7); });
    const tB7 = tRough - 0.3;
    BANDS.forEach(([b, s], i) => lab3(s, BX7(i), 0.05, BZm + 0.7, tSet + 0.4, tB7, "nmx small", { w: 150, dy: 6 }));
    tag(scene(tSet, tB7 + 0.2, "cut"), "Time to work, share of commutes", "<span class='krow'><i class='sw white'></i>the model</span><span class='krow'><i class='sw slate'></i>BPS’s survey</span>",
      LX, 112, tSet + 0.3, tB7, { cls: "plate key", w: 460 });
    tl.set(GAP7.bars[0], { grow: 1 }, tShort); tl.set(MB.P.bars[0], { grow: 0 }, tShort);
    for (let i = 1; i < BANDS.length; i++) { tl.set(MB.P.bars[i], { style: "dim" }, tShort + 0.1); tl.set(BB.P.bars[i], { style: "dim" }, tShort + 0.1); }
    lab3("the model <b>" + p1(F("t5m_lt30")) + "%</b>", BX7(0) - 0.47, F("t5m_lt30") * KB7, BZm, tShort + 0.2, tB7, "plate nmx nw", { w: 190, dx: -206, dy: 6 });
    lab3("BPS <b>" + p1(F("t5b_lt30")) + "%</b>", BX7(0) + 0.47, F("t5b_lt30") * KB7 + 0.1, BZb, tShort + 0.4, tB7, "up plate nmx nw", { w: 140, dx: 6, dy: -4 });
    lab3("the gap", BX7(0) - 0.47, F("t5b_lt30") * KB7, BZm, tShort + 0.6, tB7, "plate nmx nw", { w: 110, dx: -126, dy: -46 });
    camU(t7 - 0.3, 2.0, { tx: BX7(2), ty: 1.2, tz: BZm, dist: 15, az: -4, el: 12 }, "power2.inOut");                                   // from the south, over the road
    tl.to(MB.P.bars.concat(BB.P.bars, GAP7.bars), { grow: 0, duration: 0.4, ease: "power2.in" }, tB7 + 0.2);
    // the frosted ring over the dial, "rough"
    const FR = svgEl("circle", { cx: 0, cy: 0, r: DR + 30, class: "frost-ring", "stroke-dasharray": "0 1000" }, dg);
    const FRL = T(dg, -(DR + 44), 10, "rough", "frost-l", "end");
    tl.set(FRL, { opacity: 0 }, 0);
    tl.to(FR, { attr: { "stroke-dasharray": `${(2 * Math.PI * (DR + 30)).toFixed(0)} 1000` }, duration: 0.9, ease: "power2.inOut" }, tRough - 0.3);
    tl.to(FRL, { opacity: 1, duration: 0.4 }, tRough + 0.3);
    // (the panel's S11: the dial only while it counts and for its frosted ring; not over time.4, time.5 or the bars of time.7)
    tl.to(dg, { opacity: 0, duration: 0.4 }, t4 + 0.1); tl.to(dg, { opacity: 1, duration: 0.4 }, t6 - 0.3);
    tl.to(dg, { opacity: 1, duration: 0.4 }, tRough - 0.6);
    camU(tRough - 0.4, t8 - tRough + 0.2, Object.assign({}, CAMF, { dist: 17 }), "power2.inOut");                      // back to the hundred
    tl.to(PT, { on: 0.3, duration: 0.6 }, tOwn);
    tag(scene(tOwn - 0.2, t8, "cut"), "", "no one’s own trip", LX, 112, tOwn, t8 - 0.2, { cls: "plate", w: 380 });
    credit(t7, t8 - 0.2, "Trips by time to work: the model against " + D.credits.bps + ", Table 20 (each band had to be within 7 points)");
    // ── time.8 · In short: the 3 arrived, the 61 at home inside their rings; the fourth lamp lights amber inside its frosted ring ──
    inShort("time.8", cEnd - 0.2);
    const tNo8 = wx("time.8", "no,", -0.1), tFail8 = wx("time.8", "failed", -0.1);
    tl.to(PT, { on: 0.55, duration: 0.4 }, t8 - 0.4);
    // (stage C: lower and level with the lamps, so the gantry stands in the middle of the frame and "rough" clear of the subtitles)
    camU(t8 - 0.3, 2.0, { tx: 5, ty: 3.0, tz: -1.5, dist: 25, az: 78, el: 5 }, "power2.inOut");
    camU(t8 + 1.75, cEnd - t8 - 2.2, { az: 74, dist: 24.5 }, "sine.inOut");
    lampLit(3, tNo8); frostOn(3, tFail8);
    lab3("speed: <b>no</b><em>by a model that failed its test</em>", GX + 0.3, GH + 0.6, GZ[3], tNo8 + 0.2, cEnd + 0.6, "amber up plate nmx", { w: 260, dy: -6 });
    roughLab(3, tFail8 + 0.6, cEnd + 0.6);
    // (stage C, the panel's M2 and every reviewer: the 61 with its condition, time.4's own words; of the hundred)
    // (on cards under the In short: the gantry fills the middle of the frame, the houses and their rings beyond it)
    const m8 = scene(t8 + 0.4, cEnd - 0.2, "cut");
    tag(m8, "", "<b>" + Math.round(F("w4_pct")) + "</b> of the hundred within " + F("w4_k") + " times the motorbike’s time", LX, 160, t8 + 1.0, cEnd - 0.4, { cls: "plate nw", w: 900 });
    tag(m8, "", "<b>" + Math.round(F("w4_noroute")) + "</b> of the hundred: no bus or train within reach, in the model", LX, 222, t8 + 1.4, cEnd - 0.4, { cls: "plate nw", w: 900 });
    // the race ends with the chapter: its pieces go as the next begins
    tl.to(PT, { on: 0, duration: 0.4 }, cEnd + 0.2); RM.forEach((v) => vOff(v, cEnd + 0.2, 0.3)); RINGS6.forEach((R) => tl.to(R, { k: 0, duration: 0.3 }, cEnd + 0.2));
  }

  // ═════════════ 7 · cheaper? ═════════════
  // By the towers stand a fare gate, a fuel pump and a parking gate with its barrier; the fifth lamp takes the pointer. A coin
  // drops at each payment and goes: at the fare gate as a bead taps through, there and back; at the pump as a motorbike fills; at
  // the parking barrier as it passes (one coin at a time, nothing to count: the two days' medians are not like for like). The
  // hundred trips as a block: 27 teal (no dearer by bus or train), 39 dark (no bus or train within reach in the model:
  // counted as not cheaper). The 39 slide away; of the 61, 27 are lit, a lit bar of 44% inside a glass column of the 61. The
  // parking gate: paid, a coin drops; then free, the barrier stays up, no coin; the 39 come back and lit trips go dark until 11
  // of the hundred are left; lit again, then ojeks and an hour at twice the price: 8 left. Two rows of lit bars, the model's daily costs and BPS's; the cheap end's gap glowing; a frosted ring
  // round the three things, rough. In short: the fifth lamp lights half teal inside its frosted ring, "rough" under speed and
  // cost; the block with its 30 lit of all 100 and 77% of the 39. Then the motorbikes, cars and buses merge onto the one road,
  // and their brake lights come on down its length.
  {
    const c0 = BEG("cost"), t1 = at("cost.1"), t2 = at("cost.2"), t3 = at("cost.3"), t4 = at("cost.4"), t5 = at("cost.5");
    const t6 = at("cost.6"), t7 = at("cost.7"), t8 = at("cost.8"), cEnd = END("cost");
    chapKick("cost", t1 + 0.4);
    // ── the three things, north of the road by the towers: a fare gate, a fuel pump, a parking gate with its barrier ──
    const ZQ = -7.6, FGX = 28.2, PMX = 32.0, PGX = 35.4;
    const FG = addU({ kind: "bars", x: FGX, y: 0, z: ZQ, bars: [bx(-0.6, 0, 0, 0.1, 0.95, 0.5, "steelLit"), bx(0.5, 0, 0, 0.1, 0.95, 0.5, "steelLit"), bx(-0.5, 0.55, 0, 1.0, 0.05, 0.05, "rkSteel"),
      bx(-0.62, 0.95, 0, 0.14, 0.2, 0.52, "cyan")] }, c0, cEnd + 0.6);
    const PM = addU({ kind: "bars", x: PMX, y: 0, z: ZQ, bars: [bx(-0.35, 0, 0, 0.7, 1.4, 0.5, "slate"), bx(-0.25, 0.95, 0.26, 0.5, 0.28, 0.02, "rkAmber"), bx(0.35, 0.6, 0, 0.18, 0.06, 0.08, "dim"),
      bx(-0.45, 1.4, 0, 0.9, 0.12, 0.6, "steelLit")] }, c0, cEnd + 0.6);
    const PG = addU({ kind: "bars", x: PGX, y: 0, z: ZQ, bars: [bx(-0.25, 0, 0, 0.5, 0.95, 0.4, "slate"), bx(-0.18, 0.95, 0.21, 0.36, 0.14, 0.02, "rkSteel")] }, c0, cEnd + 0.6);
    const ARM = addU({ kind: "bars", x: PGX, y: 0, z: ZQ, bars: [bx(0.25, 0.72, 0, 2.2, 0.08, 0.08, "rkSteel")] }, c0, cEnd + 0.6);
    const PROPS = [FG, PM, PG, ARM];
    PROPS.forEach((it, k) => vOn(it, c0 + 0.6 + k * 0.12, 0.5));
    lab3("fare gate", FGX, 0, ZQ - 0.6, t1, wx("cost.2", "fuel", -0.4), "nmx plate nw", { w: 140, dy: 8 }); lab3("fuel pump", PMX, 0, ZQ - 0.6, t1 + 0.15, t3, "nmx plate nw", { w: 140, dy: 8 });
    lab3("parking gate", PGX + 0.3, 0, ZQ - 0.6, t1 + 0.3, t3, "nmx plate nw", { w: 170, dx: -140, dy: 8 });
    camU(c0 + 0.2, t1 - c0 + 0.4, { tx: GX + 0.5, ty: 3.0, tz: -2.0, dist: 17, az: 70, el: 9 }, "power2.inOut");
    lampPoint(4, c0 + 1.6, t1 + 1.0); lampName(4, c0 + 1.4, t1 + 1.4);
    // (stage C, the panel's M13: the three things across the middle of the frame, about 300 px tall, their names whole)
    camU(t1 + 0.4, 2.1, { tx: 32.9, ty: 0.8, tz: ZQ, dist: 12.6, az: -4, el: 11 }, "power2.inOut");                         // moving in (settled before the line ends)
    // ── cost.2 · a coin drops at each payment and goes: the fare gate as a bead taps through, there and back; the pump as a motorbike
    //    fills; the parking barrier as it passes. (Stage C, the panel's A5: no stacks: the two days' medians are not like for like
    //    (the fare's covers only trips with a fare; the motorbike's has the model's parking in it), and the line says the comparison,
    //    not its result: so nothing can be counted. Coins are discs: the kit's coin) ──
    const tFare = wx("cost.2", "fares", -0.3), tFuel = wx("cost.2", "fuel", -0.4), tPark = wx("cost.2", "parking", -0.1);
    const coinDrop = (x, z, y0, y1, t) => { const it = addU({ kind: "flow", pts: [[x, y0, z], [x, (y0 + y1) / 2, z], [x, y1, z]], color: "amber", bead: "coin", n: 1, speed: 1.6, stopAt: 0.999, t: 0, on: 0 }, t - 0.1, t + 1.3);
      // (the flow puts its bead at (t x speed) mod 1 of the path: t stops just short of one lap, so the coin rests where it lands)
      tl.fromTo(it, { t: 0 }, { t: 0.62, duration: 0.6, ease: "power2.in", immediateRender: false }, t); tl.set(it, { on: 1 }, t); tl.set(it, { on: 0 }, t + 1.05);
      const G = spot(x, y1 + 0.05, z + 0.3, t, t + 1.3, { size: 2.6, color: 0xffd27a, seed: Math.round(x * 10) }); tl.to(G, { on: 0.9, duration: 0.08 }, t + 0.6); tl.to(G, { on: 0, duration: 0.4 }, t + 0.7);
      return it; };
    const BF = spot(FGX - 1.2, 0.32, ZQ + 0.05, t2, t3, { size: 1.8, color: 0xbff4ff, seed: 150 });
    tl.to(BF, { on: 1, duration: 0.2 }, tFare - 0.4); tl.to(BF, { x: FGX + 1.2, duration: 0.6, ease: "sine.inOut" }, tFare - 0.2);
    tl.to(BF, { x: FGX - 1.2, duration: 0.6, ease: "sine.inOut" }, tFare + 0.6); tl.to(BF, { on: 0, duration: 0.3 }, tFare + 1.3);
    coinDrop(FGX - 0.55, ZQ, 2.2, 1.17, tFare - 0.5); coinDrop(FGX - 0.55, ZQ, 2.2, 1.17, tFare + 0.3);
    const MB2 = veh("moto", "amber", PMX - 3.5, ZQ + 0.75, t2, t3 + 0.2, { s: 1.3 }); vSet(MB2, tFuel - 0.8);
    tl.to(MB2, { x: PMX + 0.1, duration: 0.7, ease: "power2.out" }, tFuel - 0.7);
    coinDrop(PMX, ZQ, 2.5, 1.54, tFuel - 0.5);
    tl.to(ARM, { y: 0.9, duration: 0.4, ease: "power2.out" }, tPark - 0.1); tl.to(MB2, { x: PGX + 3.4, duration: 0.9, ease: "power1.in" }, tPark);
    coinDrop(PGX, ZQ, 2.1, 1.11, tPark - 0.5); tl.to(ARM, { y: 0, duration: 0.4, ease: "power2.in" }, tPark + 1.0);
    // "and any ojek to the stop": an ojek pulls up by the gate, a coin drops for it
    const tOj2 = wx("cost.2", "ojek", -0.3), OJ2 = veh("ojek", "teal", FGX - 4.5, ZQ + 1.5, t2, t3 + 0.2, { s: 1.3 }); vSet(OJ2, tOj2 - 0.4);
    tl.to(OJ2, { x: FGX + 1.7, duration: 0.8, ease: "power2.out" }, tOj2 - 0.3); coinDrop(FGX + 1.7, ZQ + 1.5, 2.2, 0.85, tOj2 + 0.5);
    lab3("a day’s fares<em>and any ojek to the stop</em>", FGX, 1.5, ZQ, tFare + 0.6, t3 + 0.1, "teal up plate nmx nw", { w: 260, dy: -40 });
    lab3("a day’s fuel and parking", (PMX + PGX) / 2, 1.7, ZQ, tPark + 0.2, t3 + 0.1, "amber up plate nmx nw", { w: 300, dy: -40 });
    camU(t2 - 0.2, tFuel - t2 + 0.2, { tx: 32.2, ty: 0.9, tz: ZQ - 0.4, dist: 13, az: -6, el: 13 }, "sine.inOut");
    camU(tFuel, t3 - tFuel - 0.2, { tx: 33.0, ty: 0.9, tz: ZQ - 0.4, dist: 13, az: 4, el: 13 }, "sine.inOut");
    credit(t2, t6 - 0.1, "The costs: the study’s model of a day’s fares by bus or train with any ojek to the stop, and a day’s fuel and parking for a motorbike (" + nf(F("parking_rp")) + " rupiah a day to park at work)");
    // ── cost.3 · the hundred trips as a block: 30 teal (no dearer by bus or train); 61 dark (no bus or train within a 1.5 km walk in
    //    the model, counted as not cheaper); 9 dim slate (dearer). (Stage C: the lit rows stand at the block's far side, so their
    //    label sits above the block and the 61's below it, clear of the source strip) ──
    const NW5 = Math.round(F("w5_pct")), NNR = Math.round(F("w4_noroute")), NRT = HN - NNR, NW5R = Math.round(F("w5_free_parking"));
    const BKX = 21.0, BKZ = -8.4, BKD = 0.46, cell = (k) => [BKX + (k % 10) * BKD, BKZ - (9 - Math.floor(k / 10)) * BKD];
    const BLK = addU({ kind: "bars", x: 0, y: 0, z: 0, bars: Array.from({ length: HN }, (_, k) => ({ x: cell(k)[0], z: cell(k)[1], w: 0.34, d: 0.34, h: 0.26,
      style: k < NW5 ? "cyan" : k < NRT ? "slate" : "dim", grow: 0 })) }, t3 - 0.3, cEnd + 0.6);
    const tAll = wx("cost.3", "all", -0.2), tBut = wx("cost.3", "But", -0.1), tNC = wx("cost.3", "not", -0.2);
    tl.to(BLK.bars, { grow: 1, duration: 0.3, ease: "back.out(1.4)", stagger: 0.008 }, tAll);
    tl.set(BLK.bars.slice(0, NW5), { h: 0.26 }, 0); tl.to(BLK.bars.slice(0, NW5), { h: 0.42, duration: 0.4, ease: "power2.out" }, tAll + 2.0);
    // (the statistician's S8: "in the model" with the model's figure at its first showing)
    lab3("bus or train costs no more, in the model: <b>" + NW5 + "%</b>", cell(4.5)[0], 0.5, cell(0)[1] - 0.3, tAll + 2.2, t4 + 0.2, "teal up plate nmx nw", { w: 470, dy: -10 });
    // (every reviewer: the 61 with the condition of time.4, the 1.5 km walk)
    // (beside the block, at the height of its dark rows: below it, the subtitles would hide it)
    lab3(leader(30, -22, 0, 34) + "<b>" + NNR + "</b>: no bus or train within reach,<br>in the model · <b>counted as not cheaper</b>", cell(79)[0] + 0.25, 0.2, cell(79)[1], tNC, t4 + 0.6,
      "plate grey nmx nw tl", { w: 480, dx: 30, dy: -22 });
    camU(t3 - 0.3, tBut - t3, { tx: cell(55)[0], ty: 0.2, tz: cell(45)[1], dist: 12.5, az: -4, el: 56 }, "power2.inOut");                // down on the block
    camU(tBut, t4 - tBut, { tx: cell(55)[0], az: 6, el: 44, dist: 13 }, "sine.inOut");                                                  // then tilting
    // ── cost.4 · the 61 slide away; of the 39 left, 30 lit; a lit bar beside them, 77%, inside a glass column of all 39 ──
    const tWh = wx("cost.4", "Where", 0), t77 = wx("cost.4", "costs", 0);
    tl.to(BLK.bars.slice(NRT), { x: "+=7.5", duration: 1.1, ease: "power2.inOut", stagger: 0.004 }, tWh);
    tl.to(BLK.bars.slice(NRT), { grow: 0.35, duration: 0.6 }, tWh + 0.9);
    const K77 = 0.026, X77 = BKX + 10 * BKD + 0.5, Z77 = cell(15)[1];
    const B77 = cols3({ vals: [F("w5_routable_pct")], x: X77, dx: 0, z: Z77, w: 0.7, K: K77, style: "cyan" }, t4, cEnd + 0.6);
    const G77 = addU({ kind: "outline", x: X77, y: 0, z: Z77, w: 0.8, h: 100 * K77, d: 0.8, on: 0, color: 0x9fe9ff }, t4, cEnd + 0.6);
    B77.rise(0, t77, 0.9); tl.to(G77, { on: 0.9, duration: 0.5 }, t77 - 0.3);
    // (the statistician's S10: the bar inside a glass column of all 39, so the 77% has its whole beside it)
    lab3("of the <b>" + NRT + "</b> where the model finds a bus or train: <b>" + Math.round(F("w5_routable_pct")) + "%</b><em>glass: all " + NRT + "</em>", X77, 100 * K77 + 0.12, Z77, t77 + 0.6, t5 + 1.0,
      "teal up plate nmx nw", { w: 560, dy: -6 });
    camU(t4 - 0.1, t5 - t4, { tx: cell(14)[0] + 1.4, ty: 1.0, tz: cell(14)[1] + 0.2, dist: 11, az: -10, el: 24 }, "power2.inOut");
    // ── cost.5 · the parking gate: paid, the barrier lifts and a coin drops; then free, the barrier stays up and no coin drops; the 61
    //    come back and lit trips go dark until 14 of the hundred are left ──
    const tTurn = wx("cost.5", "turns", -0.2), tPays = wx("cost.5", "pays", -0.3), tFree = wx("cost.5", "free", -0.3), tFewer = wx("cost.5", "fewer", -0.2);
    camU(tTurn - 0.3, tFree - tTurn + 0.2, { tx: PGX, ty: 0.9, tz: ZQ - 0.4, dist: 10, az: -4, el: 16 }, "power2.inOut");
    const MB5 = veh("moto", "amber", PGX - 3.2, ZQ + 0.75, t5, t6, { s: 1.3 }), MB6 = veh("moto", "amber", PGX - 3.2, ZQ + 0.75, t5, t6, { s: 1.3 });
    vSet(MB5, tPays - 0.8); tl.to(MB5, { x: PGX - 0.6, duration: 0.6, ease: "power2.out" }, tPays - 0.7);
    tl.to(ARM, { y: 0.9, duration: 0.4 }, tPays); tl.to(MB5, { x: PGX + 10, duration: 1.2, ease: "power1.in" }, tPays + 0.3);
    coinDrop(PGX, ZQ, 2.1, 1.11, tPays - 0.2); tl.to(ARM, { y: 0, duration: 0.4 }, tPays + 1.2);
    lab3(nf(F("parking_rp")) + " rupiah a day<em>in the model</em>", PGX, 1.6, ZQ, tPays + 0.6, tFree, "amber up plate nmx nw", { w: 240, dy: -10 });
    tl.to(ARM, { y: 0.9, duration: 0.4 }, tFree - 0.2);                                                       // free: it stays up, no coin
    vSet(MB6, tFree); tl.to(MB6, { x: PGX + 3.4, duration: 1.4, ease: "power1.inOut" }, tFree + 0.1);
    lab3("free parking", PGX, 1.6, ZQ, tFree + 0.3, tFewer + 0.4, "nmx up plate nw", { w: 170, dy: -10 });
    tl.to(B77.P.bars[0], { grow: 0, duration: 0.4 }, tFree); tl.to(G77, { on: 0, duration: 0.4 }, tFree);
    // (the statistician's S9: the 61 back in view, so the 14 read as 14 of all 100 trips)
    tl.to(BLK.bars.slice(NRT), { x: "-=7.5", grow: 1, duration: 0.9, ease: "power2.inOut", stagger: 0.003 }, tFree + 0.2);
    camU(tFree + 1.4, 1.6, { tx: cell(45)[0] + 0.5, ty: 0.3, tz: cell(45)[1] + 0.5, dist: 12.5, az: -4, el: 50 }, "power2.inOut");
    camU(tFree + 3.1, t6 - tFree - 3.3, { az: 4, dist: 12.2 }, "sine.inOut");
    for (let k = NW5 - 1, q = 0; k >= NW5R; k--, q++) tl.set(BLK.bars[k], { style: "slate", h: 0.26 }, tFewer + q * 0.06);
    const tAlso = wx("cost.5", "also", -0.2), tTw = wx("cost.5", "twice", -0.3), tRide = wx("cost.5", "ride", -0.4), NWT = Math.round(F("w5_twice"));
    lab3("with free parking, in the model: <b>about " + NW5R + "%</b> of all trips", cell(4.5)[0], 0.5, cell(0)[1] - 0.3, tFewer + 1.2, tAlso - 0.1, "teal up plate nmx nw", { w: 520, dy: -10 });
    // then the other turn: the 27 lit again; an hour at twice the price, ojeks ride past one after another, and lit trips go dark to 8
    for (let k = NW5R; k < NW5; k++) tl.set(BLK.bars[k], { style: "cyan", h: 0.42 }, tAlso + (k - NW5R) * 0.03);
    [0, 1, 2].forEach((q) => { const v = veh("ojek", "teal", cell(9)[0] + 1.2, cell(20 + q * 20)[1] + 0.3, t5, t6, { s: 1.5 }); vOn(v, tRide + 0.1 + q * 0.4, 0.3); coinDrop(cell(9)[0] + 1.9, cell(20 + q * 20)[1] + 0.3, 1.8, 0.6, tRide + 0.2 + q * 0.4); });
    for (let k = NW5 - 1, q = 0; k >= NWT; k--, q++) tl.set(BLK.bars[k], { style: "slate", h: 0.26 }, tRide + q * 0.06);
    lab3("with an hour at twice the minimum wage, in the model: <b>about " + NWT + "%</b> of all trips", cell(4.5)[0], 0.5, cell(0)[1] - 0.3, tRide + 0.6, t6, "teal up plate nmx nw", { w: 700, dy: -10 });
    // ── cost.6 · two rows of lit bars, the model's daily costs and BPS's; the cheap end, under 10,000 rupiah a day, far the shorter in
    //    the model, its gap glowing; the other bands dimmed; a frosted ring closes round the three things: rough. (Stage C, the
    //    panel's M12: the model's bars in the frosted grey of "rough", the survey's in a calm slate, never blue; the block and the
    //    three things away while the bars stand, so nothing is left behind them; the bars east of the gantry, so the legend is clear) ──
    const CBN = F("t6_bands").map((b) => [bandId(b), bandSay(b)]);
    const KC = 0.07, CX6 = (i) => 24.4 + i * 2.5, CZm = 10.0, CZb = 10.0;
    const CMB = cols3({ vals: CBN.map(([b]) => F("t6m_" + b)), x: CX6(0) - 0.47, dx: 2.5, z: CZm, w: 0.8, K: KC, style: "rkSteel" }, t6 - 0.3, t7 + 0.4);
    const CBB = cols3({ vals: CBN.map(([b]) => F("t6b_" + b)), x: CX6(0) + 0.47, dx: 2.5, z: CZb, w: 0.8, K: KC, style: "slate" }, t6 - 0.3, t7 + 0.4);
    // the cheap end: the bands under the test's cheap mark (their keys say where they end), the model's and BPS's summed, as the record's
    const CHEAP = CBN.map(([b], i) => i).filter((i) => { const k = F("t6_bands")[i]; return k.startsWith("<") ? +k.slice(1) <= F("t6_lt_rp") : !k.endsWith("+") && +k.split("-")[1] < F("t6_lt_rp"); });
    const sumM = CHEAP.reduce((a, i) => a + F("t6m_" + CBN[i][0]), 0), sumB = CHEAP.reduce((a, i) => a + F("t6b_" + CBN[i][0]), 0);
    if (Math.abs(sumM - F("t6_model_lt10k")) > 0.02 || Math.abs(sumB - F("t6_bps_lt10k")) > 0.02) throw new Error("the cost test's cheap bands no longer add up to the record's");
    const tSet6 = wx("cost.6", "set", -0.2), tCheap = wx("cost.6", "cheap", -0.4), tFail6 = wx("cost.6", "failed", -0.2);
    CBN.forEach((_, i) => { CMB.rise(i, tSet6 - 0.6 + i * 0.1, 0.7); CBB.rise(i, tSet6 - 0.3 + i * 0.1, 0.7); });
    const GAP6 = addU({ kind: "bars", x: 0, y: 0, z: 0, bars: CHEAP.map((i) => ({ x: CX6(i) - 0.47, z: CZm, w: 0.82, d: 0.82, h: F("t6m_" + CBN[i][0]) * KC, style: "rkSteel", grow: 0,
      band: [F("t6m_" + CBN[i][0]) * KC, F("t6b_" + CBN[i][0]) * KC] })) }, t6 - 0.3, t7 + 0.4);
    const tB6 = wx("cost.6", "commutes.", 0), tHas = wx("cost.6", "has", -0.1);
    CBN.forEach(([b, s], i) => lab3(s, CX6(i), 0.05, CZm + 0.7, tSet6, tB6, "nmx small", { w: 190, dy: 6 }));
    tag(scene(tSet6 - 0.3, tB6 + 0.2, "cut"), "A day’s cost, rupiah, share of commutes", "<span class='krow'><i class='sw white'></i>the model</span><span class='krow'><i class='sw slate'></i>BPS’s survey</span>",
      LX, 112, tSet6, tB6, { cls: "plate key", w: 520 });
    CHEAP.forEach((i) => { tl.set(GAP6.bars[CHEAP.indexOf(i)], { grow: 1 }, tHas); tl.set(CMB.P.bars[i], { grow: 0 }, tHas); });
    CBN.forEach((_, i) => { if (!CHEAP.includes(i)) { tl.set(CMB.P.bars[i], { style: "dim" }, tHas + 0.1); tl.set(CBB.P.bars[i], { style: "dim" }, tHas + 0.1); } });
    lab3("under " + nf(F("t6_lt_rp")) + " rupiah a day: the model <b>" + Math.round(F("t6_model_lt10k")) + "%</b>, BPS <b>" + Math.round(F("t6_bps_lt10k")) + "%</b>",
      (CX6(CHEAP[0]) + CX6(CHEAP[CHEAP.length - 1])) / 2, Math.max(...CHEAP.map((i) => F("t6b_" + CBN[i][0]))) * KC + 0.45, CZb, tHas, tB6 + 0.5, "up plate nmx nw", { w: 520, dy: -6 });
    camU(t6 - 0.3, 2.0, { tx: CX6(2), ty: 1.2, tz: CZm, dist: 15.5, az: -2, el: 12 }, "power2.inOut");
    tl.to(BLK.bars, { grow: 0, duration: 0.4, ease: "power2.in" }, t6 - 0.3); PROPS.forEach((it) => tl.to(it.bars, { grow: 0, duration: 0.4 }, t6 - 0.3));
    tl.to(CMB.P.bars.concat(CBB.P.bars, GAP6.bars), { grow: 0, duration: 0.4, ease: "power2.in" }, tB6 + 0.6);
    PROPS.forEach((it, k) => vOn(it, tB6 + 0.3 + k * 0.08, 0.4));
    const FRT = model("zonering", { x: (FGX + PGX + 1.1) / 2, y: 0.06, z: ZQ, r: 4.6, color: 0xe6eef6, k: 0, on: 1, drop: 0 }, t6, cEnd + 0.6);
    const FRH = spot((FGX + PGX + 1.1) / 2, 0.6, ZQ, t6, cEnd + 0.6, { size: 9, color: 0xe6eef6, seed: 151 });
    camU(tB6 + 0.3, t7 - tB6 - 0.3, { tx: (FGX + PGX + 1.1) / 2, ty: 0.6, tz: ZQ, dist: 15, az: -4, el: 34 }, "power2.inOut");                           // to the three things
    tl.to(FRT, { k: 1, duration: 0.8, ease: "power2.inOut" }, tB6 + 0.6); tl.to(FRH, { on: 0.35, duration: 0.6 }, tB6 + 0.8);
    lab3("rough", (FGX + PGX + 1.1) / 2, 0.3, ZQ + 4.6, tB6 + 0.8, t7 - 0.2, "nmx up plate", { w: 110, dy: -4 });
    credit(t6, t7 - 0.2, "Daily cost of the commute: the model against " + D.credits.bps + ", Table 35 (the cheapest and dearest shares had to be within 5 points)");
    // ── cost.7 · In short: the fifth lamp lights half teal inside its frosted ring; "rough" under speed and cost; the block with its
    //    30 lit of all 100, and 77% of the 39. (Stage C, the panel's M5 and M14: both figures whole, one above the block and one
    //    below it, the 61 back in the picture; the three things gone, so the block and the lamps are the picture) ──
    inShort("cost.7", t8 - 0.3);
    const tSome = wx("cost.7", "some", -0.2), tFail7 = wx("cost.7", "failed", -0.1);
    for (let k = NWT; k < NW5; k++) tl.set(BLK.bars[k], { style: "cyan", h: 0.42 }, t7 - 0.3);
    tl.to(BLK.bars, { grow: 1, duration: 0.4, ease: "power2.out" }, t7 - 0.3);
    PROPS.forEach((it) => tl.to(it.bars, { grow: 0, duration: 0.4 }, t7 - 0.3)); tl.to(FRT, { k: 0, duration: 0.3 }, t7 - 0.3); tl.to(FRH, { on: 0, duration: 0.3 }, t7 - 0.3);
    // (from the east, face on to the lamps: the gantry across the top, the block in the lower right, room for a figure above and below it)
    camU(t7 - 0.3, 2.0, { tx: 21, ty: 1.2, tz: -6.4, dist: 22, az: 95, el: 16 }, "power2.inOut");
    camU(t7 + 1.75, t8 - t7 - 2.1, { az: 99, dist: 21.6 }, "sine.inOut");
    lampLit(4, tSome); frostOn(4, tFail7);
    lab3("cost: <b>for some trips</b><em>by a model that failed its test</em>", GX + 0.3, GH + 0.6, GZ[4], tSome + 0.2, cEnd + 0.6, "teal up plate nmx", { w: 280, dy: -6 });
    roughLab(3, t7 - 0.1, cEnd + 0.4); roughLab(4, tFail7 + 0.6, cEnd + 0.4);
    lab3("<b>" + NW5 + "</b> of all 100 trips", cell(4.5)[0], 0.45, cell(4.5)[1], t7 + 0.8, t8 - 0.3, "teal up plate nmx nw", { w: 240, dy: -40 });
    lab3("<b>" + Math.round(F("w5_routable_pct")) + "%</b> of the " + NRT + " where the model finds a bus or train", cell(94.5)[0], 0.05, cell(94.5)[1], t7 + 1.0, t8 - 0.3, "teal plate nmx nw",
      { w: 540, dx: -190, dy: 92 });
    tag(scene(t7 + 0.4, t8 - 0.2, "cut"), "Not counted", "buying or servicing the motorbike; parking at the station", LX, 650, t7 + 1.2, t8 - 0.4, { cls: "plate", w: 600 });
    // ── cost.8 · the camera rises clear of the towers and pulls back; motorbikes, cars and buses merge onto the one road; brake lights
    //    come on down its length (stage C, the panel's M11: it began behind a tower) ──
    const tShare8 = wx("cost.8", "share", -0.2), tJam = wx("cost.8", "jams?", -0.4);
    [BLK].forEach((it) => tl.to(it.bars, { grow: 0, duration: 0.4, ease: "power2.in" }, t8 + 0.2));
    trafOn(t8 - 0.1); trafDrive(t8 - 0.1, cEnd - t8 + 0.15, 6.5, null, "power2.out");
    camU(t8 - 0.2, 1.4, { el: 46, dist: 30, ty: 1.5 }, "power2.inOut");
    camU(t8 + 1.2, cEnd - t8 - 0.2, { tx: 18, ty: 0.6, tz: 0, dist: 30, az: -24, el: 22 }, "sine.inOut");
    const BRK = addU({ kind: "lights", n: 90, w: 36, d: 9.4, x: 21, y: 0.2, z: 0, size: 0.55, color: 0xffa64d, k: 0, t: 0, on: 0, seed: 77 }, t8, cEnd + 1.2);
    tl.to(BRK, { on: 0, duration: 0.6 }, cEnd + 0.4);
    tl.set(BRK, { on: 1 }, tShare8); tl.to(BRK, { k: 1, duration: 1.4, ease: "none" }, tJam);
  }

  // ═════════════ 8 · the jams ═════════════
  // Two copies of the road side by side: on the empty half a car runs to the towers and its timer stops; on the full half the
  // same car is still on its way, and arrives when its timer has run 60% further (lit bars, TomTom's city-centre average). Dusk:
  // over the road a week stands as seven rows of twenty-four short columns, each as tall as that hour's delay; the weekday
  // columns at six in the evening tower, amber; on the road everything brakes. One motorbike in the queue; above it a year as 250
  // tiles; from each a thin slice lifts and stacks into a column of hour blocks, up to 100. One day's tile comes forward; a clock
  // fills 24 minutes. The column is weighed in two stacks: tall glass (time, at the minimum wage), small solid (fuel). A frosted
  // ring closes round the column: rough. In short: the two roads and their bars, the column inside its ring; no lamp lights.
  // Exhaust rises from the queue into the dusk; the camera rises with it over the towers.
  {
    const c0 = BEG("jams"), t1 = at("jams.1"), t2 = at("jams.2"), t3 = at("jams.3"), t4 = at("jams.4"), t5 = at("jams.5");
    const t6 = at("jams.6"), t7 = at("jams.7"), t8 = at("jams.8"), cEnd = END("jams");
    chapKick("jams", t1 + 0.4);
    const north = (v) => v.lane < 5, south = (v) => v.lane >= 5;
    // ── jams.1 · two halves of the road: the north half empties, the south half stays full; a car on each runs to the towers ──
    trafOff(c0 + 0.4, north);
    const tEmpty = wx("jams.1", "empty", -0.3), tTT = wx("jams.1", "TomTom,", -0.3), tStart = t1 + 0.3, RUN = 4.2, SLOW = RUN * (1 + F("tt_center") / 100);
    const CE = veh("car", "amber", 1.0, laneC(2), c0, t3, { s: 1.25 }), CF = veh("car", "amber", 1.0, laneC(7), c0, t3, { s: 1.25 });
    vSet(CE, tStart - 0.2); vSet(CF, tStart - 0.2);
    tl.to(CE, { x: 33.5, duration: RUN, ease: "power1.inOut" }, tStart); tl.to(CF, { x: 33.5, duration: SLOW, ease: "power1.inOut" }, tStart);
    trafDrive(c0 + 0.2, t2 - c0, 2.6, south, "none");
    // their timers: two lit bars at the finish that grow while their cars run (to scale: the full road's ends 60% taller)
    const KT = 0.55, TB = cols3({ vals: [RUN, SLOW], x: 36.2, dx: 0, z: 0, w: 0.7, K: KT, style: "rkSteel" }, c0, t8 - 0.3);
    tl.set(TB.P.bars[0], { z: laneC(2) }, 0); tl.set(TB.P.bars[1], { z: laneC(7) }, 0);
    tl.set(TB.P.bars[1], { style: "amber" }, 0);                                // (stage C, the motion designer's S13: the deeper amber, not a glowing slab)
    tl.set(TB.P.bars, { grow: 1 }, tStart); tl.to(TB.P.bars[0], { h: RUN * KT, duration: RUN, ease: "none" }, tStart); tl.to(TB.P.bars[1], { h: SLOW * KT, duration: SLOW, ease: "none" }, tStart);
    // (the panel's M16: the two timer bars stood as a white pillar in the jam cost's shot; away from jams.3, back for the In short)
    tl.to(TB.P.bars, { grow: 0, duration: 0.4, ease: "power2.in" }, t3 - 0.2); tl.to(TB.P.bars, { grow: 1, duration: 0.5, ease: "power2.out" }, t7 - 0.3);
    lab3("empty roads", 36.2, 0.2, laneC(2) - 1.0, tStart + 0.6, t2 + 0.4, "nmx up plate", { w: 170, dy: -6 });
    lab3("<b>+" + Math.round(F("tt_center")) + "%</b><em>a trip in the centre, 2025 average</em>", 36.2, SLOW * KT + 0.15, laneC(7), tStart + SLOW, t2 + 0.3, "amber up plate", { w: 280, dy: -8 });
    camU(c0 + 0.1, tStart - c0, { tx: 6, ty: 0.8, tz: 0, dist: 16, az: -24, el: 24 }, "power2.inOut");
    camU(tStart, SLOW + 0.4, { tx: 31, ty: 1.2, tz: 0.5, dist: 17, az: -26, el: 22 }, "sine.inOut");                                   // running with the slower car
    credit(t1 + 0.3, t3 - 0.2, "TomTom Traffic Index 2025, TomTom International BV · city-centre zone · " + F("tt_edition"));
    // ── jams.2 · dusk: over the road a week as seven rows of twenty-four columns, each as tall as that hour's delay; weekdays at six
    //    in the evening tower, amber; on the road everything brakes ──
    const tSix = wx("jams.2", "six", -0.3), tTw = wx("jams.2", "twice", -0.3), HPK = +F("tt_pm_hour");
    const hourSay = (h) => (h === 0 ? "midnight" : h < 12 ? h + " am" : h === 12 ? "noon" : h - 12 + " pm");
    tl.to(U, { night: 0.62, duration: 1.6, ease: "sine.inOut" }, t2 - 0.6);
    const WX = (h) => 21.0 + h * 0.62, WZ = (d) => -7.0 - d * 0.75, KW = 0.016;
    const WEEK = addU({ kind: "bars", x: 0, y: 0, z: 0, bars: D.week.map(([d, h, c]) => ({ x: WX(h), z: WZ(d), w: 0.46, d: 0.5, h: Math.max(0.02, c * KW),
      style: h === HPK && d < 5 ? "rkAmber" : "slate", grow: 0 })) }, t2 - 0.6, t3 + 0.6);
    D.week.forEach(([d, h], k) => tl.to(WEEK.bars[k], { grow: 1, duration: 0.4, ease: "power2.out" }, t2 - 0.4 + h * 0.06 + d * 0.04));
    tl.to(WEEK.bars, { grow: 0, duration: 0.4, ease: "power2.in" }, t3 + 0.1);
    ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"].forEach((s, d) => lab3(s, WX(0) - 0.6, 0, WZ(d), t2, tTw + 0.3, "nmx small", { w: 70, dx: -76, dy: -12 }));
    // (stage C, the panel's M15: the hours on plates, "6 pm" no longer amber on amber; the camera keeps them above the source strip)
    [0, 6, 12, HPK].forEach((h) => lab3(hourSay(h), WX(h), 0, WZ(6) - 0.7, t2 + 0.2, tTw + 0.3, "nmx plate nw" + (h === HPK ? " amber" : ""), { w: 110, dx: -55, dy: -44 }));   // (along the far edge: clear of the strip)
    lab3("weekdays, " + hourSay(HPK) + "<b>" + p1(F("tt_pm_kmh")) + " km/h</b><em>" + Math.round(F("tt_pm")) + "% longer than on empty roads</em>", WX(HPK), F("tt_pm") * KW + 0.3, WZ(2), tSix + 0.5, t3 - 0.1, "amber up plate", { w: 300, dy: -8 });
    trafOn(t2 - 0.4, north); trafDrive(t2 - 0.4, 1.6, 1.4, north, "power2.out");
    camU(t2 - 0.4, tTw - t2 + 0.6, { tx: WX(13), ty: 1.0, tz: WZ(1.6), dist: 18, az: -12, el: 36 }, "power2.inOut");
    camU(tTw + 0.3, t3 - tTw, { tx: 26, ty: 0.4, tz: 1.0, dist: 9, az: -34, el: 10 }, "power2.inOut");                                   // down into the queue
    // ── jams.3 · one motorbike in the queue; above it a year as 250 tiles (working days); from each a slice lifts and stacks into a
    //    column of hour blocks, up to 100 ──
    const tYear = wx("jams.3", "year", -0.3), tHours = wx("jams.3", "hours", -0.2), WD = F("working_days");
    // (one of the queue's own motorbikes, in the north half's last lane, nearest the middle of the road)
    const MQv = TRAF.filter((v) => v.lane === 4 && v.kind === "moto").sort((a, b) => Math.abs(a.x0 + 1.4 - 26) - Math.abs(b.x0 + 1.4 - 26))[0];
    const MQX = MQv.x0 + 1.4;
    const SPM = spot(MQX + 0.6, 0.3, laneC(4), t3 - 0.3, t6, { size: 2.8, color: 0xfff1d6, seed: 160 }); tl.to(SPM, { on: 0.9, duration: 0.4 }, t3);
    const YX = (k) => 22.6 + (k % 25) * 0.34, YZ = (k) => -6.9 - Math.floor(k / 25) * 0.34;
    const TILES = addU({ kind: "bars", x: 0, y: 0, z: 0, bars: Array.from({ length: WD }, (_, k) => ({ x: YX(k), z: YZ(k), w: 0.27, d: 0.27, h: 0.05, style: "rkSteel", grow: 0 })) }, t3 - 0.3, t6 + 0.4);
    tl.to(TILES.bars, { grow: 1, duration: 0.2, stagger: 1.2 / WD }, t3 + 0.2);
    lab3("a year: " + WD + " working days", YX(12), 0.1, YZ(WD - 1) - 0.4, t3 + 0.9, t5 - 0.1, "nmx up plate small", { w: 280, dy: -6 });
    const COLX = YX(24) + 1.8, COLZ = YZ(125);
    const HRS = addU({ kind: "stack", x: COLX, z: COLZ, n: F("jam_hours"), size: 0.62, blockH: 0.045, gap: 0.012, show: 0, style: "amber" }, t3, cEnd + 0.6);
    tl.to(HRS, { show: F("jam_hours"), duration: tHours - tYear + 1.6, ease: "power1.inOut" }, tYear - 0.4);
    tl.to(TILES.bars, { h: 0.025, duration: 0.25, stagger: (tHours - tYear + 1.4) / WD }, tYear - 0.3);
    const HTOP = F("jam_hours") * 0.057;
    lab3("about <b>" + Math.round(F("jam_hours")) + " hours</b> a year<em>in the model · by motorbike · by car: " + Math.round(F("jam_hours_car")) + "</em>", COLX, HTOP + 0.2, COLZ, tHours + 0.6, t4, "amber up plate", { w: 300, dy: -8 });
    camU(t3 - 0.1, tYear - t3 + 0.3, { tx: MQX, ty: 0.6, tz: -3, dist: 13, az: -24, el: 26 }, "power2.inOut");
    camU(tYear + 0.3, t4 - tYear - 0.3, { tx: COLX - 2.5, ty: 3.2, tz: COLZ, dist: 20, az: -14, el: 16 }, "sine.inOut");               // craning up the column
    credit(t3, t7 - 0.3, "The hours: the study’s time model (TomTom’s hourly delays on each commuter trip’s roads, " + WD + " working days)");
    // ── jams.4 · one day's tile comes forward; a clock on it fills a wedge of 24 minutes ──
    const tDay = wx("jams.4", "every", -0.4), K1 = 60;
    const DAY = block3(YX(0), 0, YZ(0) + 1.1, 0.6, 0.6, 0.08, "rkSteel", t4 - 0.3, t5 + 0.4);
    tl.to(DAY.bars[0], { grow: 1, duration: 0.3 }, t4 - 0.1); tl.to(DAY, { y: 0.6, duration: 0.6, ease: "power2.out" }, t4); tl.to(DAY.bars[0], { grow: 0, duration: 0.3 }, t5 - 0.4);
    // (stage C, the panel's M15: the clock and its words on a dark card to the left of the column, not on the amber)
    const gK = layer(t4 - 0.2, t5 + 0.2, "cut");
    svgEl("rect", { x: 230, y: 370, width: 340, height: 420, rx: 22, class: "vg-card" }, gK);
    const CK = clockFace(gK, 400, 520, 92);
    CK.set(0, 0, 0); tl.fromTo(CK.g, { opacity: 0 }, { opacity: 1, duration: 0.35, immediateRender: false }, t4);
    CK.ring(F("jam_min_day") / K1, t4 + 0.3, 1.6); CK.run(0, F("jam_min_day") / K1, t4 + 0.3, 1.6);
    T(gK, 400, 690, "about " + Math.round(F("jam_min_day")) + " minutes", "clk-t", "middle"); T(gK, 400, 728, "every working day", "clk-l", "middle");
    T(gK, 400, 762, "in the model", "clk-l2", "middle");
    camU(t4 - 0.2, t5 - t4 + 0.2, { tx: YX(0) + 0.6, ty: 0.7, tz: YZ(0) + 1.1, dist: 7.5, az: -26, el: 22 }, "power2.inOut");
    // ── jams.5 · the column of hours weighed in two stacks: tall glass (the time, at the minimum wage), small solid (fuel) ──
    // (stage C, the panel's M16: the price stood beside the solid column of hours and read as a stack of cash. Now the two money
    //  stacks stand a clear step west of the hours (the towers out of the shot, the year's tiles gone), the glass one filled with
    //  pale glass, its label on it; the hours keep their own label)
    const tTime = wx("jams.5", "time,", -0.3), tFuel5 = wx("jams.5", "fuel", -0.3), KM = 1.15, GX5 = COLX - 2.5, SX5 = COLX - 3.9;
    tl.to(TILES.bars, { grow: 0, duration: 0.4, ease: "power2.in" }, t5 - 0.4);
    const RT = F("jam_rp_time") / 1e6, RF = F("jam_rp_fuel") / 1e6;
    const GLS = addU({ kind: "outline", x: GX5, y: 0, z: COLZ, w: 0.9, h: RT * KM, d: 0.9, on: 0, color: 0xe4ebf2 }, t5 - 0.2, cEnd + 0.6);
    // (pale glass: a band of glass from the floor to its height, densest low, a bright line round its top)
    const GLC = addU({ kind: "bars", x: 0, y: 0, z: 0, bars: [{ x: GX5, z: COLZ, w: 0.86, d: 0.86, h: 0.002, style: "rkSteel", grow: 0, band: [0.002, RT * KM] }] }, t5 - 0.2, cEnd + 0.6);
    tl.to(GLS, { on: 0.9, duration: 0.6 }, tTime); tl.to(GLC.bars[0], { grow: 1, duration: 0.9, ease: "power2.out" }, tTime);
    const SOL = block3(SX5, 0, COLZ, 0.9, 0.9, RF * KM, "amber", t5 - 0.2, cEnd + 0.6); tl.to(SOL.bars[0], { grow: 1, duration: 0.6, ease: "power2.out" }, tFuel5);
    // (the statistician's S11: whose money: a commuter's who rides or drives, as the page words it)
    lab3("time, valued at the minimum wage<b>Rp " + p1(RT) + " million</b> a year<em>for a commuter who rides or drives</em>", GX5, RT * KM + 0.2, COLZ, tTime + 0.6, t6 + 0.2, "up plate nw", { w: 380, dy: -6 });
    lab3("fuel burned in queues<b>Rp " + p1(RF) + " million</b>", SX5, RF * KM + 0.2, COLZ, tFuel5 + 0.5, t6 + 0.2, "amber up plate nw", { w: 250, dx: -250, dy: -6 });
    lab3("about <b>" + Math.round(F("jam_hours")) + " hours</b> a year<em>in the model</em>", COLX, HTOP + 0.2, COLZ, t5 - 0.2, t7 - 0.2, "amber up plate nw", { w: 230, dy: -8 });
    tag(scene(tTime, t6 + 0.2, "cut"), "", "<b>" + Math.round(F("jam_time_pct")) + "%</b> is time, not money paid out", LX, 112, tTime + 0.6, t6, { cls: "plate", w: 480 });
    camU(t5 - 0.2, tFuel5 - t5 + 0.2, { tx: GX5 + 0.5, ty: 3.1, tz: COLZ, dist: 18.5, az: -8, el: 12 }, "power2.inOut");
    camU(tFuel5, t6 - tFuel5, { tx: GX5 - 0.1, ty: 3.0, tz: COLZ, dist: 19, az: -14, el: 13 }, "sine.inOut");
    // ── jams.6 · a frosted ring closes round the column of hours: from the same model, rough ──
    const tRough6 = wx("jams.6", "rough", -0.3);
    // (the kit's ring adds its own y to the item's, so half of the height is given)
    const FRJ = model("zonering", { x: COLX, y: HTOP * 0.275, z: COLZ, r: 0.95, color: 0xe6eef6, k: 0, on: 1, drop: 0 }, t6 - 0.2, cEnd + 0.6);
    const FRJh = spot(COLX, HTOP * 0.55, COLZ + 0.6, t6 - 0.2, cEnd + 0.6, { size: 8, color: 0xe6eef6, seed: 161 });
    tl.to(FRJ, { k: 1, duration: 0.9, ease: "power2.inOut" }, wx("jams.6", "failed", -0.4)); tl.to(FRJh, { on: 0.45, duration: 0.6 }, wx("jams.6", "failed", -0.2));
    lab3("from the same model: <b>rough</b>", COLX, HTOP * 0.55, COLZ, tRough6, t8, "nmx plate", { w: 260, dx: 60, dy: -10 });
    camU(t6 - 0.2, t7 - t6, { tx: COLX - 0.6, ty: HTOP * 0.56, tz: COLZ, dist: 19, az: -16, el: 20 }, "sine.inOut");
    // ── jams.7 · In short: the two roads and their bars, the column of 100 hours inside its ring; no lamp lights ──
    inShort("jams.7", t8 - 0.3);
    camU(t7 - 0.3, 2.0, { tx: 31, ty: 1.4, tz: -3.0, dist: 27, az: -26, el: 18 }, "power2.inOut");
    camU(t7 + 1.75, t8 - t7 - 2.1, { az: -20, dist: 26.5 }, "sine.inOut");
    // (stage C, the editor's S8: "+60%" has its place, and the white bar its name)
    lab3("<b>+" + Math.round(F("tt_center")) + "%</b> in the centre", 36.2, SLOW * KT + 0.15, laneC(7), t7 + 0.4, t8 - 0.3, "amber up plate nmx nw", { w: 200, dy: -8 });
    lab3("empty roads", 36.2, RUN * KT + 0.15, laneC(2), t7 + 0.5, t8 - 0.3, "up plate nmx nw", { w: 150, dy: -8 });
    lab3("about <b>" + Math.round(F("jam_hours")) + " hours</b> a year", COLX, HTOP * 0.85, COLZ, t7 + 0.6, t8 - 0.3, "amber plate nmx", { w: 230, dx: -260, dy: -10 });
    // ── jams.8 · exhaust rises from the queue into the dusk; the camera rises with it over the towers ──
    const tExh = wx("jams.8", "exhaust", -0.6);
    [FRJ].forEach((R) => tl.to(R, { k: 0, duration: 0.3 }, t8)); tl.to(FRJh, { on: 0, duration: 0.3 }, t8);
    tl.to(GLS, { on: 0, duration: 0.4 }, t8); tl.to([SOL.bars[0], GLC.bars[0]], { grow: 0, duration: 0.4 }, t8); tl.to(HRS, { show: 0, duration: 0.5 }, t8);
    const PL = [6, 14, 22, 30].map((x, k) => addU({ kind: "gas", mode: "plume", color: "grey", n: 520, x: 0, z: 0, src: [x, 0.4, (k % 2 ? 2 : -2)], run: 3, rise: 7.5, spread: 3.6, dir: 0.4,
      size: 3.2, t: 0, on: 0, alpha: 0.12, life: 1, seed: 170 + k }, t8 - 0.4, cEnd + 1.2));
    PL.forEach((g) => { clock(g, t8 - 0.4, cEnd + 1.2); tl.to(g, { on: 1, duration: 1.2 }, tExh); tl.to(g, { on: 0, duration: 0.8 }, cEnd + 0.3); });
    camU(t8 - 0.2, cEnd - t8 + 1.2, { tx: 26, ty: 6.5, tz: 0, dist: 24, az: -18, el: 16 }, "sine.inOut");
    trafOff(cEnd + 0.4); tl.to(U, { night: 0.45, duration: 0.6 }, cEnd + 0.6);
  }

  // ═════════════ 9 · the air ═════════════
  // Over the skyline the two layers of hook.9 again: the gas, a smooth sheet over the road and the towers' lower floors, and
  // the fine dust; the camera rises through both, on into orbit: the real Earth, Java below; Sentinel-5P passes, its strip
  // sweeping western Java, once a day (place and instrument: the only orbit in the video). Back on the road: a weekday, the road
  // full and the sheet thick; a Sunday, the road thin and the sheet thinner; two lit bars, midweek and Sunday (26% lower). The
  // map: west along the coast to the plants and industry at Suralaya and Cilegon; a column over each place, its midweek level
  // dashed: Jakarta 26% lower, the plants 8% lower; no line joins them. Lebaran: streams of light leave Greater Jakarta; both
  // columns fall; the test card: failed. On a roof in the city a monitor; the dust as thick on a Sunday; the monitor's bar inside
  // a wide glass bracket. Dust drifts in from the city's edges. In short: the city from above on a Sunday, the sheet thinned,
  // the dust as it was, the amber card beside it. No lamp lights.
  {
    const c0 = BEG("air"), t1 = at("air.1"), t2 = at("air.2"), t3 = at("air.3"), t4 = at("air.4"), t5 = at("air.5");
    const t6 = at("air.6"), t7 = at("air.7"), t8 = at("air.8"), cEnd = END("air");
    chapKick("air", t1 + 0.4);
    const globeLab = (html, lon, lat, t0, t1x, o) => { o = o || {}; const w = o.w || 300;
      return label3d("space", plated(html, o.cls), { lon, lat, alt: 0.01, dx: o.dx == null ? 16 : o.dx, dy: o.dy == null ? -18 : o.dy }, t0, t1x, { cls: "place " + (o.cls || ""), w }); };
    // ── air.1 · over the skyline the two layers; the camera rises through both ──
    const tYes = wx("air.1", "yes.", -0.2), tDust = wx("air.1", "dust,", -0.3);
    tl.set(VEIL, { on: 0 }, c0); tl.to(VEIL, { on: 1, duration: 1.2 }, c0 + 0.4); tl.to(MOTES, { on: 0.9, duration: 1.2 }, c0 + 0.6);
    camU(c0 + 0.1, t1 - c0 + 0.2, { tx: TOWX - 4, ty: 1.4, tz: 1.0, dist: 22, az: -30, el: 6 }, "power2.inOut");
    camU(t1 + 0.4, t2 - t1 - 0.2, { tx: TOWX - 3, ty: 7.5, tz: 0.5, dist: 20, az: -24, el: 16 }, "power1.in");                           // rising through both
    // ── air.2 · orbit: the real Earth, Java below; Sentinel-5P passes, its strip sweeping western Java ──
    const tUp = t2 - 0.55, tNO2 = wx("air.2", "dioxide,", -0.3), tS5 = wx("air.2", "Sentinel-5P", -0.3), tOnce = wx("air.2", "once", -0.2);
    veilLight(tUp, { k: 0.6, in: 0.45, out: 0.7 }); studioOff(tUp + 0.05, 0.4);
    tl.set([VEIL, ...MOTES], { on: 0 }, tUp + 0.1);
    spaceOn(tUp, { lookLon: 107.0, lookLat: -6.7, lookR: 1, camLon: 108.2, camLat: -16.5, camDist: 1.45, clouds: 0.4, sunLon: 108, sunLat: -2 }, 0.6);
    tl.to(SP, { camLon: 107.4, camLat: -14.5, camDist: 1.33, lookLat: -6.5, duration: t3 - tUp - 0.4, ease: "sine.inOut" }, tUp + 0.2);
    // (stage C, the panel's M17: the craft was under the source strip, blown out, then gone. It now flies through the upper middle of
    //  the frame for most of the line, with its strip behind it, lit softly so its panels show)
    tl.set(SAT, { lon0: 110.2, lat0: -14.5, heading: 349, alt: 824, size: 0.0072, swathKm: 2600, veil: 0.12, paint: 0, from: 0, frame: 0, beam: 0, along: 0, moon: 0.55 }, tUp - 0.05);
    tl.set(SAT, { on: 1 }, tUp + 0.1); tl.set(SAT, { on: 0 }, t3 + 0.2);
    tl.fromTo(SAT, { along: 0 }, { along: 8.4, duration: t3 + 0.2 - tUp, ease: "none", immediateRender: false }, tUp);
    tl.to(SAT, { beam: 1, duration: 0.6 }, tS5);
    globeLab("<b>Jakarta</b>", 106.85, -6.2, tUp + 0.8, t3, { cls: "nodot plate", w: 150, dx: -75, dy: -46 });
    tag(scene(tNO2 - 0.2, t3 + 0.2, "cut"), "NO2: nitrogen dioxide", "a gas from burning fuel", LX, 112, tNO2, t3, { cls: "plate", w: 460 });
    globeLab("<small>Sentinel-5P</small>once a day, around " + F("s5p_time"), 109.4, -9.0, tS5 + 0.4, t3, { cls: "nodot plate", w: 330, dx: 20, dy: -150 });
    credit(tUp + 0.4, t3 - 0.1, "Earth: NASA Blue Marble · the satellite and its strip: a drawing · Contains modified Copernicus Sentinel data, Sentinel-5P TROPOMI");
    // ── air.3 · back on the road: a weekday, full, the sheet thick; a Sunday, thin, the sheet thinner; two lit bars ──
    const tSun = wx("air.3", "Sundays,", -0.2), tLow3 = wx("air.3", "lower", -0.3), tMid = wx("air.3", "midweek", -0.3), t26 = wx("air.3", "26", -0.1);
    const tDown = t3 - 0.1;
    veilLight(tDown + 0.1, { k: 0.55, in: 0.3, out: 0.55 }); spaceOff(tDown + 0.2, 0.3);
    studioOn(tDown + 0.1, { tx: TOWX - 7, ty: 1.6, tz: 1.0, dist: 24, az: -26, el: 12, night: 0.45 }, 0.4);
    tl.set(VEIL, { on: 1 }, tDown); tl.set(MOTES, { on: 0.9 }, tDown);
    trafOn(tDown + 0.1); trafDrive(tDown + 0.1, tSun - tDown + 0.6, 3, null, "none");
    // the Sunday: the road thins as the line begins, by TomTom's Sunday congestion against midweek at the satellite's hour (the
    // statistician's S12: not a hand-set one in six); the sheet thins a beat later, on "26", by the record's own ratio
    const NKEEP = Math.round(TRAF.length * F("sun_traffic_ratio")), KORD = TRAF.map((_, k) => k).sort((a, b) => ((a * 37) % 50) - ((b * 37) % 50));
    const KEEPS = new Set(KORD.slice(0, NKEEP));
    TRAF.forEach((v, k) => { if (!KEEPS.has(k)) vOff(v.it, tSun + 0.1 + (k % 10) * 0.05, 0.3); });
    TRAF.forEach((v, k) => { if (KEEPS.has(k)) tl.to(v.it, { x: "+=3.5", duration: t4 - tSun, ease: "none" }, tSun + 0.3); });
    tl.to(VEIL, { on: F("no2_sun"), duration: 1.4, ease: "sine.inOut" }, t26);
    // (the panel's S14: one meaning for blue, none: Sunday's bar in teal, the lit answer "for one gas, yes")
    const KA = 3.2, AB = cols3({ vals: [1, F("no2_sun")], x: TOWX - 9.5, dx: 1.3, z: 9.6, w: 0.9, K: KA, style: (i) => (i ? "cyan" : "rkSteel") }, t3, t4 + 0.4);
    AB.rise(0, tMid - 0.2, 0.8); AB.rise(1, tLow3, 0.9);
    lab3("a midweek day<em>with the same weather</em>", TOWX - 9.5, KA + 0.15, 9.6, tMid + 0.2, t4, "nmx up plate", { w: 220, dx: -230, dy: -8 });
    lab3("Sunday<b>" + Math.round(F("no2_sun_pct")) + "% lower</b>", TOWX - 8.2, F("no2_sun") * KA + 0.15, 9.6, tLow3 + 0.4, t4, "up plate", { w: 190, dx: 10, dy: -8 });
    // (the statistician's S13: the Sundays with a reading)
    tag(scene(tSun - 0.2, t4, "cut"), "NO2 over Jakarta", F("no2_sundays") + " Sundays with a reading, " + F("no2_y0") + " to " + F("no2_y1"), LX, 112, tSun, t4 - 0.2, { cls: "plate", w: 520 });
    // (the panel's M17: the bars' floor above the source strip)
    camU(tDown + 0.2, t4 - tDown - 0.3, { tx: TOWX - 8, ty: 1.2, tz: 5.6, dist: 21, az: -18, el: 18 }, "sine.inOut");
    credit(t3 + 0.3, t4 - 0.2, "NO2: Copernicus Sentinel-5P TROPOMI (Contains modified Copernicus Sentinel data) · weather: ERA5 · the study’s weather-adjusted ratio");
    // ── air.4 · the map: west along the coast to the plants and industry at Suralaya and Cilegon; a column over each place, its
    //    midweek level dashed: Jakarta 26% lower, the plants 8% lower; no line joins them; the camera holds both ──
    const PB = D.boxes.plants, PLON = (PB[0] + PB[2]) / 2, PLAT = (PB[1] + PB[3]) / 2, JLON = 106.84, JLAT = -6.21, KN = 0.06;
    const tAlso = wx("air.4", "also", -0.2), tPlants = wx("air.4", "plants", -0.3), tSingle = wx("air.4", "single", -0.3);
    const CJ = { lon: JLON, lat: JLAT, h: KN * F("no2_sun"), w: 0.032, color: 0x8fdcec, grow: 0, ghost: KN, ghostK: 0, ghostColor: 0xe4ebf2 };
    const CP = { lon: PLON, lat: PLAT, h: KN * F("no2_ctl"), w: 0.032, color: 0x8fdcec, grow: 0, ghost: KN, ghostK: 0, ghostColor: 0xe4ebf2 };
    RCOLS.push(CJ, CP);
    const tMap = t4 - 0.3;
    veilLight(tMap + 0.1, { k: 0.55, in: 0.3, out: 0.55 }); studioOff(tMap + 0.15, 0.3); trafOff(tMap + 0.2); tl.set([VEIL, ...MOTES], { on: 0 }, tMap + 0.4);
    reliefOn(tMap + 0.1, { camLon: JLON - 0.05, camLat: -6.5, camAlt: 0.55, tgtLon: JLON - 0.1, tgtLat: -6.2, fov: 34, night: 0.1, lightsK: 0.15, borders: 0.5 }, 0.5);
    tl.to([CJ], { grow: 1, ghostK: 1, duration: 0.7 }, tMap + 0.5);
    camR(tMap + 0.2, tPlants - tMap, { camLon: 106.45, camLat: -6.72, camAlt: 1.12, tgtLon: 106.45, tgtLat: -6.12 }, "sine.inOut");     // west along the coast
    tl.to([CP], { grow: 1, ghostK: 1, duration: 0.7 }, tPlants);
    const PMK = mk(PLON, PLAT, { h: 0.06, size: 0.6 }); tl.to(PMK, { on: 1, duration: 0.5 }, tPlants - 0.2); tl.to(PMK, { on: 0, duration: 0.4 }, t6 - 0.4);
    place("power plants and industry<em>Suralaya and Cilegon</em>", PLON, PLAT, tPlants + 0.2, t5 + 0.3, { cls: "plate tl", w: 280, dx: -300, dy: -70, alt: 0.01 });
    place("Jakarta<br><b>" + Math.round(F("no2_sun_pct")) + "% lower</b><em>on Sundays</em>", JLON, JLAT, tAlso - 0.4, t5 + 0.3, { cls: "plate mid tl tealv", w: 190, dx: 24, dy: -96, alt: 0.01 });
    place("<b>" + Math.round(F("no2_ctl_pct")) + "% lower</b><em>on Sundays</em>", PLON, PLAT, tPlants + 0.8, t5 + 0.3, { cls: "plate mid tl tealv", w: 160, dx: 24, dy: -96, alt: 0.01 });
    tag(scene(tSingle - 0.2, t5 + 0.2, "cut"), "", "a Sunday cannot single out traffic", LX, 112, tSingle, t5, { cls: "plate", w: 470 });
    credit(t4, t6 - 0.3, "NO2: Copernicus Sentinel-5P TROPOMI (Contains modified Copernicus Sentinel data) · map: geoBoundaries, EOxCloudless 2016");
    // ── air.5 · Lebaran: streams of light leave Greater Jakarta along the roads out; both columns fall; the test card: failed ──
    const tLeb = wx("air.5", "Lebaran,", -0.2), tLeave = wx("air.5", "leave", -0.4), tFailA = wx("air.5", "failed:", -0.2), tToo = wx("air.5", "plants", -0.3);
    camR(t5 - 0.3, t6 - t5 + 0.1, { camLon: 106.5, camLat: -6.8, camAlt: 1.2, tgtLon: 106.5, tgtLat: -6.16 }, "sine.inOut");
    // (stage C, the Indonesian reader's S12: mudik does not leave in a star. Three streams along the roads out, drawn as illustration:
    //  the widest east along the north coast (the Trans-Java toll road), one west to the ferry at Merak, one south-east toward Bandung)
    const ROUTES5 = [[[JLON, JLAT], [107.0, -6.25], [107.15, -6.3], [107.38, -6.32], 0.0034], [[JLON, JLAT], [106.63, -6.18], [106.35, -6.12], [106.15, -6.11], [105.99, -5.94], 0.0024],
      [[JLON, JLAT], [106.95, -6.36], [107.12, -6.5], [107.38, -6.62], 0.002]];
    const OUT = ROUTES5.flatMap((R, ri) => { const pts = R.slice(0, -1), r = R[R.length - 1];
      return pts.slice(1).map((q, k) => ({ A: arc("leb-" + ri + "-" + k, pts[k][0], pts[k][1], q[0], q[1], { lift: 0.004, r, color: 0xffe2b0 }), ri, k })); });
    OUT.forEach(({ A, ri, k }) => { tl.to(A, { k: 1, duration: 0.7, ease: "none" }, tLeave + ri * 0.2 + k * 0.6); tl.to(A, { k: 0, duration: 0.5 }, t6 - 0.4); });
    tl.to(RL, { lightsK: 0.05, duration: 1.2 }, tLeave + 0.6);
    tl.to(CJ, { h: KN * F("t10_jkt"), duration: 0.9, ease: "power2.inOut" }, tLeave + 0.8);
    tl.to(CP, { h: KN * F("t10_ctl"), duration: 0.9, ease: "power2.inOut" }, tToo);
    tag(scene(tLeb - 0.2, t6, "cut"), "Lebaran", "the holiday at the end of Ramadan", LX, 112, tLeb, tFailA - 0.3, { cls: "plate", w: 470 });
    const CARD = tag(scene(tFailA - 0.3, cEnd + 0.4, "cut"), "", "the Lebaran test: <b>failed</b><em>NO2 fell over the plants too</em>", LX, 112, tFailA, null, { cls: "ans plate amberans", w: 460 });
    tl.to(CARD, { autoAlpha: 0, duration: 0.3 }, t6 - 0.2); tl.to(CARD, { autoAlpha: 1, duration: 0.4 }, t8 + 0.3);
    // ── air.6 · on a roof in the city: a monitor; the dust drifting; a weekday, then a Sunday: as thick; its bar inside a wide
    //    glass bracket: no clear change ──
    const tGround = wx("air.6", "ground,", -0.3), tEmb = wx("air.6", "Embassy's", -0.3), tSun6 = wx("air.6", "Sundays,", -0.2), tNo6 = wx("air.6", "no", -0.2);
    reliefOff(t6 - 0.05, 0.4); tl.to(RCOLS.slice(-2), { grow: 0, ghostK: 0, duration: 0.3 }, t6 - 0.4);
    veilLight(t6, { k: 0.55, in: 0.3, out: 0.55 });
    const RT = TW[4], RX6 = TOWX + RT[0], RZ6 = RT[1], RH = RT[3], PBX = RX6 - 2.6, PBZ = RZ6 + 0.8;          // a lower tower's roof; the bar on the floor beside it
    // (stage C, the panel's M17: the camera tilted, so the monitor and its beam are whole)
    studioOn(t6, { tx: RX6, ty: RH + 0.9, tz: RZ6, dist: 11, az: -30, el: 14, night: 0.45 }, 0.4);
    tl.set(MOTES, { on: 0.9 }, t6); tl.set(VEIL, { on: 0.6 }, t6);
    const MON = addU({ kind: "bars", x: RX6, y: RH, z: RZ6, bars: [bx(-0.35, 0, 0, 0.7, 0.5, 0.5, "steelLit"), bx(-0.05, 0.5, 0, 0.1, 0.35, 0.1, "steelLit"), bx(-0.2, 0.85, 0, 0.4, 0.06, 0.25, "slate")] }, t6, t7 + 0.6);
    vOn(MON, t6 + 0.4);
    const BEAM = spot(RX6, RH + 1.0, RZ6, t6, t8, { size: 5.5, color: 0xdfe8f2, seed: 180 }); tl.to(BEAM, { on: 0.6, duration: 0.6 }, t6 + 0.6);
    const KP = 2.2, PMB = addU({ kind: "bars", x: PBX, y: 0, z: PBZ, bars: [{ x: 0, z: 0, w: 0.6, d: 0.6, h: F("pm_sun") * KP, style: "rkSteel", grow: 0 }] }, t6, t8 + 0.3);
    const BRK6 = addU({ kind: "outline", x: PBX, y: F("pm_lo") * KP, z: PBZ, w: 0.9, h: (F("pm_hi") - F("pm_lo")) * KP, d: 0.9, on: 0, color: 0xbfe0ff }, t6, t8 + 0.3);
    const MIDW = addU({ kind: "bars", x: 0, y: 0, z: 0, bars: [bx(PBX - 0.4, KP - 0.01, PBZ, 0.8, 0.02, 0.8, "rkSteel")] }, t6, t8 + 0.3);
    tl.to(PMB.bars[0], { grow: 1, duration: 0.8 }, tSun6); tl.to(BRK6, { on: 0.95, duration: 0.6 }, tNo6 - 0.2); tl.to(MIDW.bars, { grow: 1, duration: 0.4 }, tSun6);
    // (the Indonesian reader's M2: the monitors stopped in 2025; their readings' window on the plaque, from the record)
    lab3("US Embassy<em>" + ["", "one monitor", "two monitors", "three monitors"][F("pm_monitors")] + " · readings " + ym(F("pm_first")) + " to " + ym(F("pm_last")) + "</em>", RX6, RH + 0.2, RZ6, tEmb, t7 + 0.2,
      "nmx plate nw", { w: 470, dx: 34, dy: -12 });                            // (right of the monitor: clear of the bar's labels)
    tag(scene(t6, t7 + 0.2, "cut"), "PM2.5", "fine dust", LX, 112, wx("air.6", "particles", -0.2), t7, { cls: "plate", w: 300 });
    const DAYL = lab3("a weekday", PBX, KP + 0.3, PBZ, tGround, t7, "nmx up plate", { w: 300, dx: -320, dy: -150 });
    tl.set(DAYL, { innerHTML: '<span class="pl">Sunday against a midweek day</span>' }, tSun6);
    lab3("from " + Math.round((1 - F("pm_lo")) * 100) + "% lower to " + Math.round((F("pm_hi") - 1) * 100) + "% higher<b>no clear change</b>", PBX, F("pm_hi") * KP, PBZ, tNo6 + 0.3, t7 + 0.2, "up plate", { w: 300, dx: 40, dy: -40 });
    camU(t6 + 0.1, t7 - t6, { tx: (RX6 + PBX) / 2, ty: 3.2, tz: PBZ, dist: 15.5, az: -18, el: 13 }, "sine.inOut");
    credit(t6 + 0.3, t7 - 0.1, "Fine dust: the US Embassy’s monitors (U.S. Department of State), via OpenAQ · readings " + ym(F("pm_first")) + " to " + ym(F("pm_last")) + " · " + F("pm_sundays") + " Sundays with readings · weather: ERA5");
    // ── air.7 · the camera pulls up; dust drifts in over the city's edges: from chimneys, burning fields and the cities round it ──
    const tSrc = wx("air.7", "sources", -0.3), tOut7 = wx("air.7", "outside", -0.3);
    camU(t7 - 0.2, t8 - t7 + 0.2, { tx: TOWX - 2, ty: 2.4, tz: 0, dist: 34, az: -22, el: 34 }, "power2.inOut");
    // (dust drifting in on the wind: fine plumes from the chimneys and the cities to the west, from the burning fields to the east)
    const DFL = [[TOWX - 20, 3.6, -10.5, 1], [TOWX - 18, 2.2, 12.5, 1], [TOWX + 16, 0.6, 9.5, -1]].map(([x, y, z, dir], k) => {
      const it = addU({ kind: "gas", mode: "plume", color: "grey", n: 900, x: 0, z: 0, src: [x, y, z], run: 19, rise: 1.4, spread: 2.6, dir, size: 0.42, t: 0, on: 0, alpha: 0.55, life: 1, seed: 185 + k }, t7 - 0.2, cEnd + 0.4);
      clock(it, t7 - 2.2, cEnd + 0.4); tl.to(it, { on: 1, duration: 0.8 }, tSrc + k * 0.25); tl.to(it, { on: 0, duration: 0.5 }, t8 + 0.4); return it; });
    const CHIM = addU({ kind: "bars", x: TOWX - 20.5, y: 0, z: -10.5, bars: [{ x: 0, z: 0, w: 0.5, d: 0.5, h: 3.6, style: "slate", grow: 0 }, { x: 1.0, z: 0.3, w: 0.4, d: 0.4, h: 2.8, style: "slate", grow: 0 }] }, t7 - 0.2, t8 + 0.6);
    vOn(CHIM, tSrc - 0.2, 0.5);
    const FIRE = addU({ kind: "lights", n: 26, w: 4, d: 3, x: TOWX + 16, y: 0.15, z: 9.5, size: 0.9, color: 0xffa64d, k: 1, t: 0, on: 0, seed: 181 }, t7 - 0.2, t8 + 0.6);
    clock(FIRE, t7 - 0.2, t8 + 0.6); tl.to(FIRE, { on: 0.8, duration: 0.5 }, tSrc + 0.3); tl.to(FIRE, { on: 0, duration: 0.4 }, t8 + 0.2);
    const TOWN = addU({ kind: "bars", x: TOWX - 18, y: 0, z: 12.5, bars: [[0, 0, 1.6], [1.0, 0.4, 2.2], [-0.9, 0.6, 1.3], [0.4, -0.8, 1.8]].map(([dx, dz, h]) => ({ x: dx, z: dz, w: 0.8, d: 0.8, h, style: "slate", grow: 0 })) }, t7 - 0.2, t8 + 0.6);
    vOn(TOWN, tSrc + 0.5, 0.5);
    [CHIM, TOWN].forEach((it) => tl.to(it.bars, { grow: 0, duration: 0.4 }, t8 + 0.2));
    tag(scene(tOut7 - 0.2, t8, "cut"), "ITB, 2026", Math.round(F("itb_pct") * 10) / 10 + "% of Jakarta’s fine dust would come from the cities around it,<br>even if Jakarta emitted none", LX, 112, tOut7, t8 - 0.2, { cls: "plate", w: 720 });
    // (stage C, the editor's S7: the outside figure with its own source strip)
    credit(tOut7, t8 - 0.1, "Fine dust from the cities around Jakarta: " + F("itb_src"));
    // ── air.8 · In short: the city from above on a Sunday: the sheet thinned, the dust as it was, the amber card beside it ──
    inShort("air.8", cEnd - 0.2);
    tl.to(VEIL, { on: F("no2_sun") * 0.45, duration: 1.0 }, t8);
    [MON, PMB, MIDW].forEach((it) => tl.to(it.bars, { grow: 0, duration: 0.3 }, t7 + 0.2)); tl.to(BRK6, { on: 0, duration: 0.3 }, t7 + 0.2); tl.to(BEAM, { on: 0, duration: 0.3 }, t7 + 0.2);
    camU(t8 - 0.2, 2.0, { tx: TOWX - 1, ty: 1.0, tz: 0.5, dist: 30, az: -14, el: 58 }, "power2.inOut");
    camU(t8 + 1.8, cEnd - t8 - 2.1, { az: -8, dist: 29.5 }, "sine.inOut");
    tl.set(CARD, { y: 66 }, t8 + 0.2);                                                       // (under the In-short kicker)
    tag(scene(t8 + 0.4, cEnd - 0.1, "cut"), "On Sundays", "<span class='krow'>NO2 over Jakarta: <b>" + Math.round(F("no2_sun_pct")) + "% lower</b></span><span class='krow'>fine dust: <b>no clear change</b></span>",
      LX, 320, t8 + 1.0, cEnd - 0.3, { cls: "plate key", w: 460 });
    tl.to([VEIL, ...MOTES], { on: 0, duration: 0.6 }, cEnd + 0.3);
  }

  // ═════════════ 10 · the answer ═════════════
  // The map at dawn and the search box with the title question in it. The road and its gantry: the five lamps light one by one
  // with the voice, teal, amber, amber, amber, half teal. The first three shine clear; the frosted rings on speed and cost pulse:
  // rough. The hundred on the road together; a dotted line starts from one door and fades before it arrives: no single trip; at
  // the roadside the ojek and the local bus in grey outline. The good news: the light warms; TransJakarta's buses pull in one
  // after another and the gate counter spins; a glass column for 2019 and a lit bar for 2025 (+57%, 150 million more). The
  // yearly bars again: a light steps up them from 2020, each higher than the last, through the glass line of 2019 at 2024. The
  // map: a pin drops on one city, then a second, then a third: when they leave, how far, by what. The end card.
  {
    const c0 = BEG("close"), t1 = at("close.1"), t2 = at("close.2"), t3 = at("close.3"), t4 = at("close.4"), t5 = at("close.5");
    const t6 = at("close.6"), t7 = at("close.7"), t8 = at("close.8");
    const JX = 106.84;
    // ── close.1 · the map at dawn; the search box with the title question ──
    studioOff(c0 + 0.5, 0.4); veilLight(c0 + 0.45, { k: 0.55, in: 0.3, out: 0.6 });
    reliefOn(c0 + 0.45, { camLon: JX - 0.16, camLat: -6.98, camAlt: 0.30, tgtLon: JX - 0.13, tgtLat: -6.24, fov: 34, night: 0.66, lightsK: 0.9 }, 0.7);
    camR(c0 + 0.5, t2 - c0, { camLon: JX - 0.1, camLat: -6.94, camAlt: 0.34, tgtLon: JX - 0.1, tgtLat: -6.26 }, "sine.inOut");
    const m1 = scene(c0 + 0.4, t2 + 0.2, "cut");
    recapAsk(m1, ["hook.1"], { x: LX, y: 170, w: 1080, size: 34, label: "What people ask", t: c0 + 0.7, out: t2 }).classList.add("solo");
    // ── close.2 · the road and its gantry: the five lamps light one by one with the voice ──
    const tCut2 = t2 - 0.2;
    reliefOff(tCut2 + 0.05, 0.35); veilLight(tCut2, { k: 0.55, in: 0.3, out: 0.55 });
    lampsDark(tCut2 - 0.1);
    studioOn(tCut2, { tx: GX + 2, ty: 3.0, tz: 0.4, dist: 24, az: 72, el: 6, night: 0.45 }, 0.4);
    camU(tCut2 + 0.1, t3 - tCut2 + 0.2, Object.assign({}, CAMG, { dist: 17, el: 4, ty: GH - 1.0 }), "sine.inOut");
    const tL = [wx("close.2", "riders,", -0.1), wx("close.2", "share", -0.1), wx("close.2", "stops", -0.1), wx("close.2", "speed,", -0.1), wx("close.2", "cost,", -0.1)];
    tL.forEach((t, i) => { lampLit(i, t); lampName(i, t - 0.1, t4 - 0.2); });
    const ANS = ["yes", "no", "no", "no", "for some trips"];
    tL.forEach((t, i) => lab3("<b>" + ANS[i] + "</b>", GX + 0.3, GH + 0.6, GZ[i], t + 0.3, t4 - 0.2, (i === 0 || i === 4 ? "teal" : "amber") + " up plate nmx", { w: 170, dy: -6 }));
    // (stage C, the panel's A2: "rough" under both frosted lamps wherever they show, under their names here)
    [3, 4].forEach((i) => roughLab(i, tL[i] + 0.4, t4 - 0.2, { dy: 60 }));
    // ── close.3 · the first three shine clear; the frosted rings on speed and cost pulse: rough ──
    const tRough = wx("close.3", "rough.", -0.2), tMod = wx("close.3", "models", -0.2);
    FROST.forEach((f, k) => { [[0, 0.8], [0.45, 0.25], [0.9, 0.8], [1.4, FROSTK]].forEach(([dt, v]) => tl.to(f.halo, { on: v, duration: 0.3, ease: "sine.inOut" }, tMod + dt + k * 0.1)); });
    camU(t3 + 0.1, t4 - t3, { az: 56, dist: 16.5 }, "sine.inOut");
    // ── close.4 · the hundred on the road together; a dotted line starts from one door and fades before it arrives; the ojek and
    //    the local bus in grey outline at the roadside ──
    const tWhich = wx("close.4", "which", -0.2), tFoot = wx("close.4", "angkot,", -0.3), tLocal = wx("close.4", "local", -0.3);
    HUN.forEach((v) => { inSlot(v, t4 - 0.4); vOn(v.it, t4 - 0.3 + (v.slot % 10) * 0.02, 0.3); });
    camU(t4 - 0.3, tWhich - t4 + 0.4, { tx: -4, ty: 0.4, tz: 0.8, dist: 32, az: -6, el: 44 }, "power2.inOut");
    const H4 = HOUSES[2 * HCOLS + 12], L4 = laneZ(2), ND4 = 18, X41 = H4.door[0] + 9;
    const DOT4 = addU({ kind: "bars", x: 0, y: 0, z: 0, bars: Array.from({ length: ND4 }, (_, k) => bx(H4.door[0] + 0.3 + (X41 - H4.door[0] - 0.3) * k / (ND4 - 1), 0.01, L4, 0.14, 0.03, 0.14, "rkSteel")) }, t4, t5);
    tl.to(DOT4.bars, { grow: 1, duration: 0.2, stagger: 1.6 / ND4 }, tWhich);
    tl.to(DOT4.bars, { grow: 0, duration: 0.6, stagger: 0.03 }, tWhich + 1.5);
    lab3("no single trip", X41, 0.4, L4, tWhich + 1.2, tFoot, "nmx up plate", { w: 200, dy: -8 });
    const OJ4 = veh("van", "grey", 2.4, 6.1, t4, t5 + 0.2, { s: 1.3 }), LB4 = [0, 1, 2, 3].map((k) => veh("bus", "teal", 4.6 + k * 1.35, 6.1, t4, t5 + 0.2, { s: 1.05 }));
    if (F("n_bus_services") !== 4) throw new Error("the models no longer have four local bus services");
    vOn(OJ4, tFoot - 0.2); LB4.forEach((v, k) => vOn(v, tLocal - 0.4 + k * 0.15));
    const O4a = addU({ kind: "outline", x: 2.4, y: 0, z: 6.1, w: 1.3, h: 0.8, d: 0.6, on: 0, color: 0xb4c3d2 }, t4, t5 + 0.2);
    tl.to(O4a, { on: 0.9, duration: 0.4 }, tFoot);
    lab3("angkot<em>not in the models</em>", 2.4, 1.0, 6.1, tFoot + 0.3, t5 - 0.1, "nmx up plate grey nw", { w: 260, dy: -8 });
    lab3("four local bus services<em>in the models</em>", 6.6, 1.0, 6.1, tLocal + 0.2, t5 - 0.1, "teal nmx up plate nw", { w: 400, dy: -8 });
    camU(tFoot - 0.6, t5 - tFoot + 0.4, { tx: 4.6, ty: 0.5, tz: 5.0, dist: 12.5, az: -10, el: 26 }, "power2.inOut");
    tag(scene(t4 + 0.1, t5, "cut"), "What this cannot tell", "which is faster or cheaper for any one person’s trip", LX, 112, t4 + 0.3, t5 - 0.2, { cls: "plate", w: 600 });
    // ── close.5 · the good news: the light warms; TransJakarta's buses pull in one after another; the gate counter spins; a glass
    //    column for 2019, a lit bar for 2025 ──
    const tGood = wx("close.5", "good", -0.2), tTJ = wx("close.5", "TransJakarta", -0.2), tAbout = wx("close.5", "million", -0.8);
    HUN.forEach((v) => vOff(v.it, t5 - 0.3, 0.3));
    tl.to(U, { night: 0.28, duration: 1.4, ease: "sine.inOut" }, t5);
    const WARM = spot(bayX(0) + 2, 2.2, STZ + 2.4, t5, t6, { size: 8, color: 0xffd9a0, seed: 190 }); tl.to(WARM, { on: 0.22, duration: 1.2 }, t5 + 0.2);
    stationOn(t5 - 0.2, 0.6); stationSigns(t5, t6 + 0.2, [0, 1]);
    const BUS5 = [0, 1, 2].map((k) => veh("bus", "teal", -12 - k * 4, BUSZ, t5, t6, { s: 1.7 }));
    BUS5.forEach((b, k) => { vSet(b, tTJ - 0.6 + k * 1.3); tl.to(b, { x: bayX(0) - 0.05, duration: 1.2, ease: "power2.out" }, tTJ - 0.5 + k * 1.3);
      if (k < 2) tl.to(b, { x: 14, duration: 1.2, ease: "power2.in" }, tTJ + 0.9 + k * 1.3); });
    const K5 = 5.4 / F("b2025"), X19 = bayX(0) - STDX / 2 - 2.4, X25 = X19 + 1.1, Z5 = STZ + 1.35;
    const G5 = addU({ kind: "outline", x: X19, y: 0, z: Z5, w: 0.72, h: F("b_transjakarta_2019") * K5, d: 0.72, on: 0, color: 0x9fe9ff }, t5, t6 + 0.3);
    tl.to(G5, { on: 0.95, duration: 0.5 }, tTJ + 0.6);
    // (stage C, the editor's S13: 2025 a solid lit bar, 2019 the glass, as in riders.4: the laser column read as glass)
    const B5 = cols3({ vals: [F("b_transjakarta_2025")], x: X25, dx: 0, z: Z5, w: 0.7, K: K5, style: "cyan" }, t5, t6 + 0.3);
    B5.rise(0, tTJ + 1.2, 1.2);
    lab3("2019<br><b>" + Math.round(F("b_transjakarta_2019") / 1e6) + " million</b><em>boardings</em>", X19, F("b_transjakarta_2019") * K5 + 0.15, Z5, tTJ + 0.9, t6 + 0.2, "teal up plate nmx", { w: 170, dx: -190, dy: -6 });
    lab3("2025<br><b>" + Math.round(F("b_transjakarta_2025") / 1e6) + " million</b>", X25, F("b_transjakarta_2025") * K5 + 0.15, Z5, tTJ + 1.9, t6 + 0.2, "teal up plate nmx", { w: 170, dx: 10, dy: -6 });
    lab3("<b>+" + Math.round(F("tj_more_pct")) + "%</b> · " + Math.round(F("tj_more_n") / 1e6) + " million more", X25, F("b_transjakarta_2019") * K5 + (F("b_transjakarta_2025") - F("b_transjakarta_2019")) * K5 / 2, Z5,
      tAbout, t6 + 0.2, "teal plate", { w: 280, dx: 40, dy: -100 });
    // (the motion designer's S17: the unit in the counter itself, not floating over the sign)
    const C5 = lab3("", bayX(0), 1.0, STZ + 0.35, tTJ + 0.4, tAbout - 0.1, "count big plate nw", { w: 320, dy: -10 });
    const n19 = Math.round(F("b_transjakarta_2019") / 1e6), n25 = Math.round(F("b_transjakarta_2025") / 1e6);
    for (let i = 0; i <= 24; i++) { tl.set(C5, { innerHTML: '<span class="pl">' + nf(Math.round(n19 + (n25 - n19) * i / 24)) + " <small>million boardings a year</small></span>" }, tTJ + 0.5 + 2.4 * i / 24); if (i % 2 === 0) gateGlow(0, tTJ + 0.5 + 2.4 * i / 24, 0.8); }
    tag(scene(tGood - 0.2, t6, "cut"), "The good news", "TransJakarta, 2025 against 2019", LX, 112, tGood, t6 - 0.2, { cls: "plate", w: 460 });
    camU(t5 - 0.3, tTJ - t5 + 0.6, { tx: bayX(0) - 1.2, ty: 1.2, tz: STZ, dist: 15, az: -26, el: 18 }, "power2.inOut");
    camU(tTJ + 0.4, t6 - tTJ - 0.3, { tx: (X19 + bayX(0)) / 2, ty: 1.6, tz: STZ + 0.8, dist: 12.5, az: -14, el: 14 }, "sine.inOut");
    credit(t5 + 0.2, t6 - 0.2, "TransJakarta’s boardings: BPS and BPS Jakarta, as the study collected them");
    // ── close.6 · the yearly bars again: a light steps up them from 2020, each higher than the last; a glass line at the 2019 level;
    //    at 2024 the bars rise through it ──
    const tRisen = wx("close.6", "risen", -0.3), t2024 = wx("close.6", "2024,", -0.2), tPass = wx("close.6", "passed", -0.2);
    stationOff(t6 - 0.3, 0.4); tl.to(U, { night: 0.45, duration: 1.0 }, t6);
    const YRS = [2019, 2020, 2021, 2022, 2023, 2024, 2025], BXc = (i) => SX0 + i * SDX + SDX / 2, BZ6 = SZ + 2.3, SH = YRS.map((y) => F("share_y" + y));
    const YB6 = cols3({ vals: SH, x: BXc(0), dx: SDX, z: BZ6, w: 0.62, K: KS, style: "cyan" }, t6 - 0.3, t7 + 0.4);
    YRS.forEach((_, i) => YB6.rise(i, t6 - 0.1 + i * 0.08, 0.5));
    YRS.forEach((y, i) => lab3(String(y), BXc(i), 0, BZ6 + 0.5, t6, t7 - 0.1, "nmx small", { w: 80, dy: 6 }));
    const L19 = addU({ kind: "bars", x: 0, y: 0, z: 0, bars: [bx(BXc(0) - 0.45, SH[0] * KS - 0.012, BZ6, BXc(6) - BXc(0) + 0.9, 0.024, 0.8, "rkSteel")] }, t6, t7 + 0.4);
    tl.to(L19.bars, { grow: 1, duration: 0.8, ease: "power2.out" }, t6 + 0.5);
    // (stage C, the panel's M19: at the line's west end, inside the frame)
    lab3("the 2019 level", BXc(1.5), SH[0] * KS, BZ6, t6 + 0.9, t7 - 0.1, "nmx plate nw", { w: 170, dx: -85, dy: -50 });          // (over the line where 2020 and 2021 stand below it: in frame all along)
    const STEPL = block3(BXc(1), SH[1] * KS, BZ6, 0.3, 0.3, 0.3, "rkSteel", t6, t7 + 0.4, { laser: true });
    tl.to(STEPL.bars[0], { grow: 1, zap: 0.8, duration: 0.3 }, tRisen - 0.2);
    for (let i = 2; i <= 6; i++) { const t = tRisen + (i - 2) * ((t2024 - tRisen + 0.4) / 4); tl.to(STEPL, { x: BXc(i), y: SH[i] * KS, duration: 0.35, ease: "power2.out" }, t); }
    [5, 6].forEach((i) => lab3("<b>" + p1(SH[i]) + "%</b>", BXc(i), SH[i] * KS + 0.15, BZ6, tPass + (i - 5) * 0.4, t7 - 0.1, "teal up plate nmx", { w: 100, dy: -6 }));
    lab3("<b>" + p1(SH[0]) + "%</b>", BXc(0), SH[0] * KS + 0.15, BZ6, t6 + 0.8, t7 - 0.1, "up plate nmx", { w: 100, dy: -6 });
    camU(t6 - 0.3, 1.8, { tx: BXc(1.5), ty: 0.6, tz: BZ6, dist: 12, az: -6, el: 12 }, "power2.inOut");
    camU(t6 + 1.6, t7 - t6 - 1.6, { tx: BXc(4.2), ty: 0.9, dist: 13, az: 4, el: 17 }, "sine.inOut");                              // along the bars, lifting
    credit(t6, t7 - 0.2, "Share of trips inside Jakarta: Dinas Perhubungan DKI Jakarta");
    // ── close.7 · the map: a pin drops on one city with what the look-up gives, then hops to a second and a third ──
    const tLook = wx("close.7", "look", -0.3), tWhen = wx("close.7", "when", -0.2);
    studioOff(t7 + 0.1, 0.4); veilLight(t7 + 0.05, { k: 0.5, in: 0.25, out: 0.5 });
    reliefOn(t7 + 0.05, { camLon: JX - 0.05, camLat: -7.0, camAlt: 0.5, tgtLon: JX - 0.05, tgtLat: -6.38, fov: 34, night: 0.5, lightsK: 0.8, borders: 0.8 }, 0.5);
    camR(t7 + 0.1, END("close") - t7, { camLon: JX - 0.02, camAlt: 0.48 }, "sine.inOut");
    // (stage C, the Indonesian reader's S13: one place per pin, the third a regency, so those who live in one see it too)
    const CITIES = ["Kota Depok", "Kota Bekasi", "Bogor"].map((c) => UN[c]);
    CITIES.forEach((u, k) => { const P = mk(u.lon, u.lat, { h: 0.05, size: 0.32 }), t = tLook + k * 1.55;
      tl.fromTo(P, { on: 0 }, { on: 1, duration: 0.4, ease: "power2.in", immediateRender: false }, t); tl.fromTo(P, { pulse: 0 }, { pulse: 2, duration: 2, ease: "none", immediateRender: false }, t);
      tl.set(RL, { hot: [u.code, "-"] }, t - 0.02); tl.to(RL, { hotK: 0.14, duration: 0.3 }, t);
      if (k < 2) tl.to(P, { on: 0, duration: 0.3 }, t + 1.3); else tl.to(P, { on: 0, duration: 0.5 }, t8 - 0.3);
      place("<b>" + u.say + "</b><em>when they leave · how far · by what</em>", u.lon, u.lat, t + 0.2, k < 2 ? t + 1.2 : t8 - 0.3, { cls: "plate tl nw", w: 420, dx: 24, dy: -64, alt: 0.01 }); });
    tl.to(RL, { hotK: 0, duration: 0.4 }, t8 - 0.4);
    credit(t7 + 0.2, t8 - 0.3, "On the site: Your city’s commute, from " + D.credits.bps);
    // ── close.8 · the end card: the address, the Made line, every source shown, BPS's notice ──
    reliefOff(at("close.8", -0.4), 0.5); V.nosub("close.8");
    const em = V.endCard(at("close.8", -0.5), { tagline: "", asof: false, credits: '<span class="bpsn">' + D.bpsNotice + "</span>" + D.endCredits });
    tl.to(SUBSCRIM, { autoAlpha: 0, duration: 0.4 }, at("close.8", -0.5));
    on(box(em, "asof-end made", MADE, 116, 640, 1700), at("close.8", 0.6), null, { y: 8 });
  }

  V.finish();
})();
