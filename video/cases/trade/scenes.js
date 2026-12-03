/* What does Indonesia trade with the world, and did hilirisasi pay off? The trade study's video (stage B1, 2 December 2026): story
 * first, led by animation, in the style of the GDP pilot the owner approved ("very good", 26 November) and the transport remake.
 * The plan for every picture is remake/DIRECTION.md, section 3; the words are remake/APPROVED-2026-12-01.md (never changed here).
 *
 * One object carries the story: THE QUAY, a model port on a dark studio floor at dusk, still water along its edge. The leaving
 * berth on the left (its ship's lights warm white: what Indonesia sells), the arriving berth on the right (blue: what it buys);
 * each deck holds ten rows of ten containers, one container 1% of a year's exports or imports. Cranes and trucks work with nobody
 * at the controls. Behind the berths the yard: the ore heap and its loader, the smelter (furnace, stack), the tank farm, the
 * warehouse; the clock tower that carries the year; between the berths THE SIGNAL MAST of five lamps, one for each question the
 * study set for nickel, lit only at its answer (teal is yes; a frosted ring "ore count uncertain"; never red or green).
 * Two other worlds, each for a reason: the real Earth (the kit's space world) for the lanes to the partners (today.5, graph.1);
 * THE NETWORK (chapter 4): sixty economies as points of light in dark space, in the seeded 3D layout the page draws. It is not a
 * map: it stands in the studio, the world where figures become objects, with nothing placed by geography.
 *
 * The quay, the decks, the mast, the lanes and the network are drawn here, inside the kit's own worlds: the stage calls each
 * world's scene.onBeforeRender as it draws it, and the hook set once below adds this video's objects to that scene the first time
 * and sets them from plain numbers on every drawing. Those numbers are tweened on the timeline like every other number, so a frame
 * is still a function of its time only (no clock, no Math.random, no callback while seeking). The kit's files are not changed.
 *
 * Every picture is cued to a line of the recorded narration or a word in it (wx() matches the word exactly as timings.json has it,
 * punctuation included, and throws on a word the voice did not say). Every number on screen comes from figures.json (F) or the
 * study's records through visuals.py (D). Words stay inside x 60-1860 and y 80-880; the left margin is x 110; the top right is the
 * brand's. Helpers are the GDP and transport remakes' (video/cases/transport/scenes.js.head), copied.
 */
(function () {
  const V = window.V, S = V.S, tl = V.tl, D = V.D, $ = V.$;
  const { at, end, F, nf, scene, layer: layer0, box, T, svgEl, el, on, off, pop, addU, label3d, zap3, gmod } = V;
  const LX = 110, RX = 1810, END = (c) => V.chap(c).end, BEG = (c) => V.chap(c).start, TOTAL = S.total;
  const D3 = V.d3(), U = D3.studio, SP = D3.space;
  Object.assign(U, { night: 0 });
  const clamp01 = (x) => Math.max(0, Math.min(1, x));
  const lerp = (a, b, k) => a + (b - a) * k;
  const p1 = (v) => Number(v).toFixed(1);
  const MON = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"];
  const ym = (s) => (String(s).length > 4 ? MON[+String(s).slice(5, 7) - 1] + " " : "") + String(s).slice(0, 4);
  // the as-of line (the owner's rule: "Made <month year> · data <from> to <to>"), read from the records (visuals.py: D.asof)
  const MADE = "Made " + V.month(D.asof.made) + " · data " + ym(D.asof.data_from) + " to " + ym(D.asof.data_to);
  const SUBSCRIM = el("div", "subscrim"); $("#subs").before(SUBSCRIM); tl.set(SUBSCRIM, { autoAlpha: 1 }, 0);

  // ── words: a cue on a spoken word matches it exactly as the voice's timings have it (punctuation included), its nth match ──
  const wi = (id, w, nth, from) => { const L = V.L[id]; if (!L) throw new Error("no line " + id); let n = 0;
    for (let k = from || 0; k < L.words.length; k++) if (L.words[k][0] === w && ++n === (nth || 1)) return k; return -1; };
  const wx = (id, w, plus, nth) => { const k = wi(id, w, nth); if (k < 0) throw new Error("no word '" + w + "' (" + (nth || 1) + ") in " + id); return V.L[id].words[k][1] + (plus || 0); };
  const wxEnd = (id, w, plus, nth) => { const k = wi(id, w, nth); if (k < 0) throw new Error("no word '" + w + "' (" + (nth || 1) + ") in " + id); return V.L[id].words[k][2] + (plus || 0); };

  // ── grounds: dusk in every chapter; no chapter cards (each chapter opens on its own picture, a small kicker in the top left) ──
  V.atmosphere({
    hook: { base: ["#04070C", "#0C121B"], a: "#1A3446", b: "#2E2012", motes: "dust" },
    history: { base: ["#06070A", "#14110E"], a: "#3A2A16", b: "#1A2A3A", motes: "dust" },
    today: { base: ["#04070C", "#0C121B"], a: "#1A3446", b: "#2E2012", motes: "dust" },
    graph: { base: ["#020306", "#06080E"], a: "#1A1A3A", b: "#101A2A", motes: "star" },
    ore: { base: ["#05070B", "#10141B"], a: "#24364A", b: "#3A2A16", motes: "dust" },
    net: { base: ["#05070B", "#10141B"], a: "#24364A", b: "#3A2A16", motes: "dust" },
    gain: { base: ["#05070B", "#10141B"], a: "#24364A", b: "#3A2A16", motes: "dust" },
    palm: { base: ["#05070B", "#10141B"], a: "#24364A", b: "#3A2A16", motes: "dust" },
    bought: { base: ["#05070B", "#10141B"], a: "#1E3A4A", b: "#2A2A1A", motes: "dust" },
    said: { base: ["#06070B", "#12131A"], a: "#2A3046", b: "#3A2A16", motes: "dust" },
    close: { base: ["#05080C", "#0E141C"], a: "#1E3A4A", b: "#5A3A16", motes: "star" },
  });
  V.openers({}, { skip: S.chapters.map((c) => c.id) });
  const layer = (t0, t1, how) => layer0(t0, t1, how);

  // ── words on screen: a quiet note on the picture (a small kicker over a line, no box; kickers stay under 40 characters) ──
  const tag = (parent, kicker, html, x, y, t0, t1, o) => { o = o || {};
    if (kicker && kicker.length > (o.max || 40)) throw new Error("kicker over " + (o.max || 40) + " characters: " + kicker);
    const b = box(parent, "pic-tag " + (o.cls || ""), (kicker ? "<small>" + kicker + "</small>" : "") + html, x, y, o.w || 640); on(b, t0, t1, { y: 12, in: 0.35 }); return b; };
  const chapKick = (cid, t1) => { const c = V.chap(cid), m = scene(c.start + 0.3, t1, "cut");
    tag(m, String(c.n).padStart(2, "0") + " · " + c.title, "", LX, 104, c.start + 0.35, t1, { cls: "chapk", w: 820, max: 52 }); return m; };   // (a chapter's title may run longer)
  const credit = (t0, t1, text, o) => { o = o || {}; const g = gmod(); tl.fromTo(g, { autoAlpha: 0 }, { autoAlpha: 1, duration: 0.35 }, t0); tl.to(g, { autoAlpha: 0, duration: 0.35 }, t1 - 0.35);
    const x = o.x == null ? LX : o.x, y = o.y || 846, w = Math.min(1720, text.length * 10.4 + 60);
    svgEl("rect", { x: (o.anchor === "end" ? x - w + 30 : x - 30), y: y - 25, width: w, height: 36, rx: 18, class: "credit-band" }, g);
    T(g, x, y, text, "credit-svg", o.anchor || "start"); return g; };
  const inShort = (id, t1) => tag(scene(at(id, -0.2), t1, "cut"), "In short", "", LX, 112, at(id, -0.1), null, { cls: "soft short", w: 300 });
  const plated = (html, cls) => (/\bplate\b/.test(cls || "") ? '<span class="pl">' + html + "</span>" : html);
  // a leader from a label's 3D point to the label, drawn inside the label (dx, dy: the label's offset from its point; ex, ey: where
  // the line meets the label, in the label's own pixels); a dot on the point
  const leader = (dx, dy, ex, ey) => '<svg class="lead" aria-hidden="true"><line x1="' + (-dx) + '" y1="' + (-dy) + '" x2="' + ex + '" y2="' + ey + '"/><circle cx="' + (-dx) + '" cy="' + (-dy) + '" r="5"/></svg>';
  // a label on a studio point, centred over it (w wide) unless dx says otherwise
  const lab3 = (html, x, y, z, t0, t1, cls, o) => { o = o || {}; const w = o.w || 160;
    return label3d("studio", plated(html, cls), { x, y, z, dx: o.dx == null ? -w / 2 : o.dx, dy: o.dy == null ? -40 : o.dy }, t0, t1, { cls: "s3 " + (cls || ""), w }); };
  // a label on a point of the real Earth
  const globeLab = (html, lon, lat, t0, t1, o) => { o = o || {}; const w = o.w || 300;
    return label3d("space", plated(html, o.cls), { lon, lat, alt: o.alt == null ? 30 : o.alt, dx: o.dx == null ? 14 : o.dx, dy: o.dy == null ? -18 : o.dy }, t0, t1, { cls: "place " + (o.cls || ""), w }); };

  // ═════════════ the kit's worlds: the studio (the quay, the network), the real Earth ═════════════
  const studioOn = (t0, cam0, fin) => { tl.set(U, Object.assign({ tx: 0, ty: 1, tz: 0, dist: 20, az: 0, el: 12, fov: 30, shiftX: 0, shiftY: 0 }, cam0), Math.max(0, t0 - 0.05));
    tl.fromTo(U, { on: 0 }, { on: 1, duration: fin || 0.7, ease: "sine.out", immediateRender: false }, t0); };
  const studioOff = (t, d) => tl.to(U, { on: 0, duration: d || 0.6, ease: "sine.in" }, t - (d || 0.6));
  const camU = (t, d, cam, ease) => tl.to(U, Object.assign({}, cam, { duration: Math.max(0.3, d), ease: ease || "sine.inOut" }), t);
  const spaceOn = (t0, cfg, fin, to) => { tl.set(SP, Object.assign({ rot: 0, chase: 0, lookR: 0, shiftX: 0, shiftY: 0, fov: 32, sunLon: 112, sunLat: 8, clouds: 0.45, cloudShift: 0 }, cfg), Math.max(0, t0 - 0.05));
    tl.fromTo(SP, { on: 0 }, { on: to == null ? 1 : to, duration: fin || 0.9, ease: "sine.out", immediateRender: false }, t0); };
  const spaceOff = (t, d) => tl.to(SP, { on: 0, duration: d || 0.6, ease: "sine.in" }, t - (d || 0.6));
  // the camera of the space world, the real Earth (rules_check.py sees each use: the Earth only where place is the point)
  const space = (t, d, cam, ease) => tl.to(SP, Object.assign({}, cam, { duration: Math.max(0.3, d), ease: ease || "sine.inOut" }), t);
  const board = (lines, o, t, t1) => { const it = addU(Object.assign({ kind: "plaque", lines, x: 0, y: 1, z: 0, w: 3, h: 1, rot: 0, tilt: 0, roll: 0, on: 0, drop: 2.2, bg: "#0E1A24", fg: "#DCE6EF" }, o), t - 0.05, t1);
    tl.to(it, { on: 1, duration: 0.55, ease: "power3.out" }, t); return it; };
  const bx = (x, y, z, len, t, d, style, o) => Object.assign({ axis: "x", x, y, z, h: len, t, d, style, grow: 0 }, o || {});
  // a soft spot of light at a point (its brightness is "on", 0..1)
  const spot = (x, y, z, t0, t1, o) => { o = o || {}; return addU({ kind: "lights", n: 1, w: 0, d: 0, x, y, z, size: o.size || 1.5, color: o.color || 0xffd9a0, k: 1, t: 0, on: 0, seed: o.seed || 3 }, t0, t1); };
  const clock = (it, t0, t1) => tl.fromTo(it, { t: 0 }, { t: t1 - t0, duration: t1 - t0, ease: "none", immediateRender: false }, t0);
  // a soft light that hides the moment one world (or one view) gives way to another (a glow, never a flash)
  const veilLight = (t, o) => { o = o || {}; const v = el("div", "worldveil " + (o.cls || ""), $("#left"));
    tl.set(v, { autoAlpha: 0 }, 0); tl.to(v, { autoAlpha: o.k || 0.85, duration: o.in || 0.28, ease: "power1.in" }, t - (o.in || 0.28)); tl.to(v, { autoAlpha: 0, duration: o.out || 0.45, ease: "power1.out" }, t); return v; };
  // an older light over the picture (the glimpse of the history, the log ramp): warmer, a little faded, as an old photograph
  const OLDLIGHT = el("div", "oldlight", $("#left")); tl.set(OLDLIGHT, { autoAlpha: 0 }, 0);
  const oldOn = (t, d, k) => tl.to(OLDLIGHT, { autoAlpha: k == null ? 1 : k, duration: d || 0.8, ease: "sine.inOut" }, t);
  const oldOff = (t, d) => tl.to(OLDLIGHT, { autoAlpha: 0, duration: d || 0.8, ease: "sine.inOut" }, t);

  // ═════════════ the search box of the opening; the questions back in it for the promise (the GDP and transport remakes') ═════════════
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
    const bar = el("div", "sask-bar", b, LENS("#d8d0c2")), q = el("div", "sask-q", bar);
    const tIn = Math.max(0, at(ids[0]) - 0.7);
    tl.fromTo(b, { autoAlpha: 0, y: u(18) }, { autoAlpha: 1, y: 0, duration: 0.5, ease: "power3.out" }, tIn);
    const chars = [], ws = V.L[ids[0]].words;
    ws.forEach((w, j) => { const s = curly(w[0]), d = Math.max(0.12, w[2] - w[1]);
      [...s].forEach((ch, i) => chars.push([ch, w[1] + (d * i) / s.length])); if (j < ws.length - 1) chars.push([" ", w[2]]); });
    chars.forEach(([ch, t]) => { const sp = el("span", "", q); sp.textContent = ch; sp.style.display = "none"; tl.set(sp, { display: "inline" }, t); });
    const caret = el("i", "sask-caret", q), tA = chars[0][1], tZ = chars[chars.length - 1][1] + 0.1;
    blink(caret, tIn, tA); tl.set(caret, { opacity: 1 }, tA); blink(caret, tZ + 0.45, tOut);
    const panel = el("div", "sask-panel", b), hl = el("div", "sask-hl", panel), RH = u(102), PAD = u(15), H = (n) => u(3) + 2 * PAD + n * RH;
    const rows = [];
    ids.slice(1).forEach((id, i) => {
      const r = el("div", "sask-row", panel, LENS("#7d93a8") + "<span></span>");
      r.lastChild.textContent = sayIt(id); r.style.top = (PAD + i * RH).toFixed(2) + "px"; rows.push(r);
      const t = at(id, -0.12);
      if (i === 0) { gsap.set(panel, { height: H(1) }); tl.fromTo(panel, { autoAlpha: 0, y: -u(10) }, { autoAlpha: 1, y: 0, duration: 0.35, ease: "power2.out" }, t - 0.05); }
      else tl.to(panel, { height: H(i + 1), duration: 0.35, ease: "power2.out" }, t);
      tl.fromTo(r, { autoAlpha: 0, y: -u(14) }, { autoAlpha: 1, y: 0, duration: 0.4, ease: "power2.out" }, t);
      if (i === 0) tl.fromTo(hl, { autoAlpha: 0 }, { autoAlpha: 1, duration: 0.25 }, t + 0.05);
      else tl.to(hl, { y: i * RH, duration: 0.3, ease: "power2.inOut" }, t);
    });
    tl.to(hl, { autoAlpha: 0, duration: 0.3 }, end(ids[ids.length - 1], 0.1));
    tl.to(b, { autoAlpha: 0, y: -u(24), duration: 0.45, ease: "power2.in" }, tOut - 0.45);
    b.rows = rows; return b;
  }
  const TICK = '<svg class="sask-tick" viewBox="0 0 24 24" fill="none" aria-hidden="true"><circle cx="12" cy="12" r="8" stroke="#9fdbe8" stroke-width="2"/><circle cx="12" cy="12" r="3.6" fill="#9fdbe8"/></svg>';
  function recapAsk(parent, ids, o) {
    const k = (o.size || 30) / 42, u = (n) => n * k;
    const b = box(parent, "sask recap", "", o.x, o.y, o.w);
    b.style.setProperty("--k", k.toFixed(4));
    el("div", "sask-lab", b, "<i></i><span>" + (o.label || "") + "</span>");
    el("div", "sask-q", el("div", "sask-bar", b, LENS("#d8d0c2"))).textContent = sayIt(ids[0]);
    const panel = el("div", "sask-panel", b), RH = u(102), PAD = u(15);
    panel.style.height = (u(3) + 2 * PAD + (ids.length - 1) * RH).toFixed(1) + "px";
    ids.slice(1).forEach((id, i) => { const r = el("div", "sask-row", panel, LENS("#7d93a8") + "<span></span>"); r.lastChild.textContent = sayIt(id); r.style.top = (PAD + i * RH).toFixed(2) + "px";
      tl.fromTo(r, { autoAlpha: 0, x: -u(20) }, { autoAlpha: 1, x: 0, duration: 0.35, ease: "power2.out" }, o.t + 0.25 + i * 0.18); });
    tl.fromTo(b, { autoAlpha: 0, y: u(18) }, { autoAlpha: 1, y: 0, duration: 0.5, ease: "power3.out" }, o.t);
    tl.to(b, { autoAlpha: 0, y: -u(20), duration: 0.45, ease: "power2.in" }, o.out - 0.45);
    return b;
  }

  // ═════════════ THE QUAY: places (studio units; x west (-) to east (+), z the yard (-) to the water (+); the camera usually south) ═════════════
  const QT = 0.5;                                   // the quay's top over the water
  const SHZ = 2.3, SHX = 8.65, DECKY = 0.95;        // the ships' centre line, each ship's middle (x = ±SHX), its deck
  const CLN = 0.63, CHT = 0.28, CWD = 0.28, PXB = 0.68, PZR = 0.31;   // a container, and the deck's pitch along and across
  const bayX = (b) => -3.335 + PXB * b, rowZ = (r) => -1.395 + PZR * r;   // a slot on its ship (local x runs bow -5.3 .. stern 5.3)
  // slot s of a deck: row floor(s / 10) across (row 0 on the water side), bay s % 10 along from the bow: a block of slots is a band
  // along the ship, its label at the bow end of its band
  const slotW = (side, s) => { const b = s % 10, r = Math.floor(s / 10), xl = bayX(b), zl = -rowZ(r);
    return side === "L" ? [-SHX + xl, DECKY, SHZ + zl] : [SHX - xl, DECKY, SHZ + zl]; };
  const CRX = { L: slotW("L", 42)[0], R: slotW("R", 42)[0] };    // the cranes work over bay 2 of each deck; they park toward the sterns
  const CPARK = { L: -4.35 - slotW("L", 42)[0], R: 4.35 - slotW("R", 42)[0] };
  const LANEZ = -2.5;                               // the trucks' lane on the quay
  const MAST = [-1.6, QT, -1.3];                    // the signal mast, between the berths (left of the middle: the fuel pieces stand right of it)
  const CLK = [-7.2, QT, -0.36], CLKF = 2.6;        // the clock tower, slim, on the quay's edge at the leaving berth (the cranes' front legs
                                                    // pass behind it as they park), and its face's height over the quay
  const HEAP = [-12.8, QT, -9.4], SMELT = [-5.0, QT, -11.0], FURN = [-2.3, QT, -9.8], STACK = [-6.7, QT, -12.1];
  const STILL = [3.4, QT, -8.0], TANKS = [6.0, QT, -8.5], WARE = [14.4, QT, -9.9];
  const RAMPX = -19.7, MILL = [-19.6, QT, -10.6], TRAY = [[-16.6, QT, -2.2], [-14.6, QT, -2.2]];
  const PRESSX = -18.45;                            // the plywood presses' block: four a row, two rows, east of the log ramp
  const SHEDS = [-17.2, -15.4, -13.6], SHEDZ = -5.0;
  const TAGW = { y: 2.6, z: -0.7, x0: -21.0, x1: -15.2 }; // hook.9's wire of tags, at the quay's far west end (nothing tall behind it: the mast
                                                    // and the cranes far off; the log ramp, the mill and the sheds are not standing then)
  const FUELP = [12.0, QT, -4.3], FUELS = 0.85;     // today.4: where the two fuel blocks meet and open, on the open apron east of the
                                                    // arriving berth's parked crane (no mast, crane or pole in the line of sight); the pieces' scale
  const DRUM = [-11.3, QT, -1.5];                   // the oil drum with its price tag (history.3-4), on the quay behind the leaving deck
  const BARS = { L: [-6.3, QT, -5.8], R: [6.3, QT, -5.8] };   // hook.6's two lit bars at the berths
  const GATEX = { L: -4.2, R: 4.2 };                // the customs gates on the trucks' lane, one at each berth
  const H8 = [-9.2, QT, -5.6];                      // hook.8's earnings bar (its ore heap and price tag at its foot)
  const CRATE = [-12.6, QT, -1.1];                  // history.2's small crate of manufactures, on the quay behind the rubber block (left of the plaque)
  const JETTY = [-0.5, QT - 0.12, 1.2];             // hook.8: the smelter's own jetty, between the sterns (a short pier; the barge ties up east of it)
  // ── the nickel chapters' places (stage B2) ──
  const L1Z = FURN[2], L2Z = -11.7, LX0 = FURN[0] + 0.95, LX1 = 2.6;   // the smelter's two lines, running east: line 1 from the furnace, line 2 from
  const PTANK = [-1.1, QT, L2Z];                    // the pressure tank (ore in acid), on its saddles
  const GC = [H8[0] - 1.7, QT, H8[2]], EB = [H8[0], QT, H8[2]];   // ore.4: the glass column (2017-2019) and the lit earnings bar (2023-2025), the
                                                    // bar where hook.8's stood, so the heap and the price tag of the glimpse are at its foot again
  const MG = [H8[0] + 1.85, QT, H8[2]], MB = [H8[0] + 3.05, QT, H8[2]];   // ore.5: nickel mined, the glass column and the bar
  const HB0 = 0.7;                                  // the height of each pair's glass column (the bars stand in proportion to it)
  const INP = [1.6, QT, -1.45];                     // ore.7: where the barge's inputs are set down, on the quay by the jetty
  const BALC = [8.2, QT, -5.3], BALW = 2.2, BALH = 2.75;    // net: the balance (its middle; half its beam; its pivot's height), east of the
                                                    // arriving berth's parked crane, near enough to the mast for one picture
  const NBX = [12.1, 13.0, 13.9], NBZ = -7.2, KB = 0.85;   // (east of the balance, behind it: the beam crosses none of them)
  const P5X = [3.6, 5.15], P5Z = -4.9;                 // (west of the balance)             // net.5: the two small pairs (ore processed; nickel mined), beside the energy ministry's plaque
  const CREAST = 16.6;                              // the arriving berth's crane parked at the quay's east end for the nickel chapters (clear of every
                                                    // picture of the mast, the balance and its pieces); it comes to the balance's right pan in net.2       // net.4: the three bars behind it; a unit of the ore's value, in height
  const SCALEP = [11.35, QT, -7.2];                   // the scale behind the balance, small ore heaps for its ticks
  const RACK = { x0: -15.8, x1: -5.0, z: -3.0 };    // gain.4: the rack of hard hats, along the west yard
  const SBOX = [0.5, QT, -4.5];                     // gain.5: the strongbox, beside the mast (between the two parked cranes; the trucks' lane in
                                                    // front of it): its lamp and the box in one picture

  // ═════════════ THE NUMBERS THE DRAWN WORLD READS (plain objects, tweened on the timeline) ═════════════
  // the quay
  const QS = {
    show: 1,                                        // the quay drawn in the studio (0 while the network is)
    shipL: { lights: 0, x: 0 }, shipR: { lights: 0, x: 0 },
    crane: { L: { tz: -2.5, hy: 2.6, carry: 1, tone: 0, run: 0, dx: 0, legs: 1 }, R: { tz: 1.5, hy: 2.6, carry: 0, tone: 1, run: 0, dx: 0, legs: 1 } },
    trucks: [{ x: CRX.L, z: LANEZ, on: 0, rot: 0, carry: 0, tone: 0 }, { x: CRX.R, z: LANEZ, on: 0, rot: 180, carry: 0, tone: 1 }],
    gate: { on: 0, run: 0, plates: 0 },             // the customs gates, the trucks through them (seconds), their plates
    lamps: [0, 1, 2, 3, 4].map(() => ({ lit: 0, warm: 1, point: 0, frost: 0, white: 0 })),   // (white: lit white, an answer not a yes or no)
    key: { x: 0, y: 3, z: 0, k: 0, d: 12 },          // one warm key light, where a picture needs it (its place, brightness, reach)
    furnace: 0.25, flare: 0,                        // the furnace's glow; a flare of it (hook.4)
    ore: { load: 0, smelt: 0, run: 0, ingots: 0, barrier: 0 },   // ore to the ship / to the furnace (0..1 shown), its run (s), ingots out
    still: { on: 0, pour: 0, bottles: 0 },          // hook.5: a drum of dark oil into a still, clear bottles out
    clock: 0, clk: 1,                               // the clock tower's face lit; the tower shown
    olds: { k: 0, on: 0 },                          // hook.3: the older ships passing (0..1 along)
    logs: { on: 0, roll: 0, barrier: 0, ship: 0 },  // the log ramp, its logs rolling (s), the barrier, the old log ship
    mill: { on: 0, presses: 0, sheets: 0, load: 0 },// the plywood mill: presses shown (0..8), sheets stacked (0..1), loaded
    trays: { on: 0, load: 0, tip: 0 },              // history.6: the beam, its two covered loads (0..1), its tip
    sheds: { on: 0, run: 0 },                       // history.4: the factory sheds risen, their belts running (s)
    pdrum: 0, ptag: 0.34,                           // the oil drum; its price tag's size (2.5 at its largest: the tag's length 1.0)
    barge: { k: 0 },                                // hook.8's blue coal barge (0 out at sea .. 1 tied up)
    tags: { on: 0, t: 0, clips: 0, drop: 0, lit: 0 },       // hook.9's tags on a wire: shown, sway time (s), clips closed (0..n), one dropped
    lane: 0,                                        // today.6: the lane to China on the water
    fuel: { lift: 0, openX: 0, openM: 0 },          // today.4: the two fuel blocks lifted and met; each opened into what it is
    crate: 0,                                       // history.2: one small crate on the quay (manufactures, too small to fill a container)
    h8: { on: 0, tag: 0 },                          // hook.8: a small heap of ore and a price tag at the foot of the earnings bar
    bloomK: 0.7,                                    // the bloom over the quay: soft glows on its lamps, no flares
    wdoor: 1,                                       // the warehouse's lit door (dimmed when it would read as something else)
  };
  // the nickel chapters (stage B2): the loader's swing, the smelter's two lines, the inputs, the balance and its scale, the rack of
  // hard hats, the strongbox (each 0 hidden .. 1 shown unless said)
  const NK = {
    swing: 0,                                       // ore.2: the loader swung from the ship (0) to the smelter (1)
    lines: 0, lrun: 0, l2batt: 0,                   // ore.3: the two lines shown; their run (s); gain.1: line 2 carries the battery things
    coil: 0, fn: -1, mt: -1,                        // ore.3: the stainless coil rolled off; ferronickel and matte along line 1 (0..1; -1 not there)
    heapLit: 0, gcol: 0, mcol: 0,                   // ore.4: the heap at the bar's foot lit ("mostly more nickel"); the two glass columns
    cargo: 1, inputs: 0, inpOn: 1, bpl: 1, fsm: 0,          // (fsm: the furnace's small glow of the nickel chapters)                    // ore.7: the barge's cargo aboard; set down on the quay (0..1); its lamp (a factor)
    bal: 0, tilt: 0, oreL: 0, oreK: 1, prodR: 0, pallet: 0, held: 0, yp: 0,   // net: the balance, its tilt (+: the products' side down), its
                                                    // pans; its year plate
    scale: 0, mark: 0, markW: 0, one: 0,            // net.3-4: the scale, the marker (0..1 of the way to 3.3), across the bars, the line at 1
    brA: 0, brB: 0, ring: 0, sm: 0, ingot: 0,       // net.6 brackets; net.5 frosted ring, smelter outlines; net.3 ingot and scoop
    p5a: 0, p5b: 0,                                 // net.5: the two small pairs' glass columns
    rack: 0, hats: 0, grey: 0, pegs: 0,             // gain.4: the rack, its hats (count), the last few as grey outlines, the empty peg row
    seal: 0,                                        // ore.1: the sealed card under the lamps
    sbox: 0, slots: 0, slane: 0,                    // gain.5: the strongbox, its slots lit (count), the lane leading away
  };
  // stage B2b (chapters 8 to 11): the palm gate and tanks, the fuel and rice pieces, the gauging shed, the answer's outlines
  const TWN = 100, TWP = 0.36, TWZ = -5.2, TWX = [11.6, 15.6];          // the two walls of a hundred tanks (Indonesia's, Malaysia's): 10 x 10, filled from the foot
  const TOLLP = [7.1, QT, -4.3];                    // the toll gate with two lanes
  const REFP = [7.1, QT, -6.2];                     // the refinery column behind it
  const TLX0 = 6.6, TLP = 1.0, TLZ = -0.9, TLR = 2.1;          // the seventeen year tiles along the quay, east of the arriving berth's parked crane
  const RICEX0 = 8.4, RICEP = 0.75, RICEZ = -1.4;   // the rice bars, one a year; the pile of sacks at their end
  const TK0 = 4.4, TK1 = TK0 * F("kt_to") / F("kt_from"), TKX = [1.4, 1.4 + TK0 + 0.9], TKZ = 2.6;   // the two tankers: lengths in proportion to their tonnes, end to end in one line (the same
                                                    // distance from a camera square to it, so their lengths on screen are in proportion too)
  const BILLP = [9.6, QT, -1.5];                    // the oil bill: a column of coins, a coin a billion dollars
  const SH = { x0: -21.8, x1: -14.7, z0: -7.2, z1: -1.2, y: 3.6, cx: -18.25 };     // the gauging shed, at the quay's far west end: timber, open to the water
  const GRX = [-2, -1, 0, 1, 2].map((k) => SH.cx + 1.36 * k), GRZ = -5.3;          // the five groups' posts, one row
  const GGP = [-15.65, QT + 2.2, -2.5], GGS = 1.5;      // the gauge: where a tag hangs in its slot, and the tag's scale there
  const JT0 = 0.95, JTN = 0.165, JTD = 0.8;             // said.3's rhythm: the first three one at a time, the rest every JTN seconds
  const JTOTAL = 3 * JT0 + (F("tags_27").length - 3) * JTN + JTD;
  const GTW = [F("ch75_2025"), F("chain_2025"), F("chain72_2025")].map((v) => v / 1e9 * 0.045), GBW = 0.55, GTZ = -2.0, GBZ = -2.0, GBH = 2.5 / (F("chain72_2025") / 1e9);
  const GTX = [], GBX = []; { let x = -13.9; GTW.forEach((w) => { GTX.push(x + w / 2); x += w + 0.3; GBX.push(x + GBW / 2); x += GBW + 0.3; }); }   // (each gate as wide as what passes through it, its bar beside it)
  const CAP = (t) => t.charAt(0).toUpperCase() + t.slice(1), LOW = (t) => t.charAt(0).toLowerCase() + t.slice(1), HALF = (t) => { const k = t.lastIndexOf(" ", Math.ceil(t.length * 0.62)); return [t.slice(0, k), t.slice(k + 1)]; };
  const SIGN_A = [CAP(F("title").split(", and ")[1]), ...HALF(LOW(F("page_paid")).replace(/\.$/, ""))], SIGN_B = F("page_policy").replace("This page", "This study").replace(/\.$/, "").split(" ").reduce((a, w) => { const c = (a[a.length - 1] + " " + w).trim(); if (c.length > 23) a.push(w); else a[a.length - 1] = c; return a; }, [""]);
  const PQ = {
    toll: 0, coinC: 0, coinR: 0, ref: 0, tw: 0, twM: 1, nI: F("palm_tanks").IDN[0], nM: F("palm_tanks").MYS[0], rise: 0, join: 0, roll: 0, warm: 0,
    tkA: 0, tkB: 0, tiles: 0, tilesOn: 0, bill: 0, billOn: 0, sacks: 0,
    shed: 0, fill: 1, wup: 0, grp: 0, wire: 0, jt: -1, rows: 0, gauge: 0, gz: 0, duo: 0, big: 0, turn: 0, sign: 0, sign2: 0, upost: 0, gates: 0, gateF: 0, third: 0, flow: 0, out4: [0, 0, 0, 0], poles: [1, 1, 1, 1] };
  // the two decks: paint layers, applied in order on every drawing (a later one wins). A layer gives slots from..to-1 a cargo, a
  // tone (0 dim .. 1 lit), an open lid (0..1) or presence (vis), one slot after another as its k runs 0 -> 1 (rev: from the far end)
  const CG = { none: 0, rubber: 1, drums: 2, sacks: 3, ore: 4, crates: 5, coal: 6, palm: 7, coils: 8, tanks: 9, machines: 10, screens: 11, cells: 12, nickel: 13 };
  const DK = { L: { layers: [], gap: 0 }, R: { layers: [], gap: 0 } };   // (gap: history.8s's four bands drawn apart)
  // (a layer that holds from the very start is made with k 1: no zero-length set at 0:00, which a render can drop)
  const paint = (side, from, to, look, t, d, o) => { const Lr = Object.assign({ from, to, k: t <= 0 ? 1 : 0, rev: !!(o && o.rev) }, look); DK[side].layers.push(Lr);
    if (t <= 0) return Lr; if (d <= 0.001) tl.set(Lr, { k: 1 }, t); else tl.to(Lr, { k: 1, duration: d, ease: (o && o.ease) || "none" }, t); return Lr; };
  // one of several values shown at a time on the screen (a year, a rank): spans in an element, the k-th shown from times[k]
  const steps = (parent, values, times, t1) => { values.forEach((v, k) => { const sp = el("span", "stp", parent, String(v)); sp.style.display = "none";
    tl.set(sp, { display: "inline" }, times[k]); if (k + 1 < times.length) tl.set(sp, { display: "none" }, times[k + 1]); else if (t1 != null) tl.set(sp, { display: "none" }, t1); }); return parent; };
  // the sea lanes' waypoints (the drawing's own, not data: only the lanes' widths are), Jakarta to each partner through the seas
  const VIA = { china: [[107.5, 1.5], [111.5, 10], [117, 20], [121.5, 30]], asean: [[106.4, 3]], japan: [[109.5, 2.5], [119, 14], [128, 26]],
    korea: [[109.5, 2.5], [119, 14], [124.5, 28]], usa: [[117, -3.5], [128, 1], [146, 12], [175, 25], [-150, 33], [-122, 34], [-98, 36]],
    eu: [[104, 1.3], [97, 5.5], [80, 6], [60, 13], [44, 12.6], [38.5, 20], [32.6, 30], [24, 34], [10, 38], [3, 44]] };
  // today.5's two small decks: over open ocean, the Philippine Sea east of the lanes (over no country: Palau lies south, Guam east)
  const DECKLL = [134, 17];
  // the lanes on the Earth and the network's start on it (the space world)
  const GS = { lanes: 0, year: 2025, buy: 0, flow: 0, deck: 0, nX: 0, nM: 0, deckYear: 2002, rise: 0, nodes: 0, lift: 0, morph: 0, threads: 0,
    dim: 0, drop: 0, stars: 1, earth: 1, bloomK: 0.62, bloomT: 0.9, only: 0, thin: 1, hDeck: 0, hN: 0, hBars: 0, hTag: 0 };   // (only: China's lane alone; thin: its width; h: close.6's pieces)
  // the relief map's nickel provinces: their outlines drawn on the ground (0..1), how far round each outline the line has run
  const PRV = { outline: 0, draw: 0 };
  const CTRYB = { on: 0, tank: 0, tI: F("palm_tanks").IDN[0], tM: F("palm_tanks").MYS[0] };       // palm.3: the two countries' outlines; the hundred tanks by each, clear ones
  // the relief world (the kit's Indonesia relief, the same as the GDP pilot's): every province's outline for its faint borders;
  // the three nickel provinces filled with a soft warm light when they are "lit" (gain.3), through the kit's overlay (its own
  // highlight is amber, kept for "no")
  const RL = D3.relief;
  { const codes = D.nickelProv.map((p) => p.code), byc = Object.fromEntries(D.map.provinces.map((q) => [q.code, q]));
    Object.assign(RL, { map: D.map, hot: [], columns: [], rings: [], arcs: [], markers: [],
      heat: { map: { vb: D.map.vb, list: codes.map((c) => ({ code: c, d: byc[c].d })) }, fill: Object.fromEntries(codes.map((c) => [c, [255, 238, 212, 0.4]])), order: codes, n: codes.length, k: 0, mode: 0, key: "nickel" } }); }
  const camR = (t, d, cam, ease) => tl.to(RL, Object.assign({}, cam, { duration: Math.max(0.3, d), ease: ease || "sine.inOut" }), t);
  // the mast's lamps: where each one's words stand (beside it, to its right); a lamp's name, and its answer when it lights
  const LAMPP = (i) => [MAST[0], QT + [5.55, 4.7, 3.85, 3.0, 2.15][i], MAST[2] + 0.58];
  // the network (the studio): see THE NETWORK below
  const NETY = 30;                                  // the network's centre in the studio: high over the quay, out of its sight
  const NS = { show: 0, year: 2024, threads: 1, threadK: 1, flow: 0, wash: 0, win: 0, inter: 0, idn: 1, ring: 0, ringYear: 1996,
    rays: 0, rayYear: 2024, share: 0, shareWin: 0, nk: -1, nkK: 0, stream: 0, cells: -1, cellsK: 0, steel: 0, mini: 0, dive: 0, dust: 1, nodes: 1, all: 1,
    dimOthers: 0, gapK: 0, idnGlow: 0, morph: 1, lift: 0, vflash: 0,
    glow: 0, glowK: 1,                              // each member point's glow in its group's colour (graph.3, 4, 6: the groups found); its strength
    dimIdn: 0,                                      // Indonesia's own threads dimmed too (graph.5: under the warm pulses)
    pulseS: 0.019, streamS: 0.026, streamW: 0,      // the pulses' and the stream's dots (size), the warm thread under the stream (0..1)
    bloomK: 0.34, bloomT: 0.97 };                   // the bloom over the network: low, so the middle reads as separate points

  // ═════════════ THE NETWORK'S DATA (figures.json, read from the page's export and the records) ═════════════
  const NODES = F("net_nodes"), PAIRS = F("net_pairs"), SLOTC = F("net_slot_colour"), YEARS = F("net_years");
  const Y0 = YEARS[0], Y1 = YEARS[1];
  const IX = Object.fromEntries(NODES.map((n, i) => [n.iso3, i])), IDN = IX.IDN, CHN = IX.CHN;
  const WK = Object.keys(SLOTC);                    // the two windows of the groups ("2000-2002", "2022-2024")
  const NSCALE = 1.15;                              // the layout (largest coordinate 1) to studio units
  const nodeP = (i) => NODES[i].pos.map((v) => v * NSCALE);
  // a point's score in a year (fractional years glide between the two records), null before its first scored year
  const scoreAt = (i, y) => { const xs = NODES[i].xs, k = Math.max(0, Math.min(Y1 - Y0, y - Y0)), a = Math.floor(k), b = Math.min(a + 1, Y1 - Y0), f = k - a;
    const sa = xs[a], sb = xs[b]; if (sa == null && sb == null) return null; if (sa == null) return f > 0.999 ? sb : null; return sb == null ? sa : sa + (sb - sa) * f; };
  const firstYear = (i) => Y0 + NODES[i].xs.findIndex((v) => v != null);
  const KR = 0.2;                                   // a point's radius: KR x the square root of its score (one scale, every point, every year)
  const COLS = { violet: [0.62, 0.36, 1.0], rose: [1.0, 0.38, 0.62], sky: [0.42, 0.66, 1.0], sand: [0.95, 0.74, 0.36], none: [0.66, 0.7, 0.76],
    warm: [1.0, 0.94, 0.84] };
  // the fan of the nickel's other buyers with no thread from Indonesia (graph.5): away from China, a little up
  const FANDIR = (() => { const az = (101 + 90 + 145) * Math.PI / 180, v = [Math.cos(az), 0.3, -Math.sin(az)], l = Math.hypot(v[0], v[1], v[2]); return v.map((x) => x / l); })();
  // (graph.5's camera looks from az 336: its screen-right is this way, so the fan parts to the right of Indonesia, in the frame)
  const slotCol = (w, g) => (g == null ? null : SLOTC[WK[w]][String(g)] || null);
  // the order in which the groups take their colours (graph.3): rose, violet, pale sky, sand (DIRECTION.md)
  const WASH = { rose: 0, violet: 1, sky: 2, sand: 3 };

  // ═════════════ THE DRAWN WORLD: the hook, and the objects ═════════════
  const OBJ = { studio: null, space: null, relief: null };
  // the bloom, turned down where it would hide what matters (the network's middle, the quay's lamps): each frame this video's drawing
  // sets BLOOM.studio or BLOOM.space just before the kit's bloom pass runs, and the pass reads its strength and threshold from it (the
  // kit's files are not changed: its pass's render is wrapped; a pass is known by its own settings; other worlds keep the kit's)
  const BLOOM = { studio: null, space: null };
  import("./vendor/jsm/postprocessing/UnrealBloomPass.js").then(({ UnrealBloomPass }) => { const BP = UnrealBloomPass.prototype; if (BP.__tradeWrap) return; BP.__tradeWrap = true;
    const R = BP.render;
    BP.render = function (...a) { if (this.__s0 == null) { this.__s0 = this.strength; this.__t0 = this.threshold; }
      const w = this.__s0 === 0.32 && this.__t0 === 0.95 ? BLOOM.studio : this.__s0 === 0.42 && this.__t0 === 0.9 ? BLOOM.space : null;
      this.strength = this.__s0 * (w ? w.k : 1); this.threshold = w && w.t != null ? w.t : this.__t0; return R.apply(this, a); };
  }).catch((e) => console.error("trade bloom: " + e));
  import("three").then((THREE) => {
    const P = THREE.Scene.prototype;
    if (P.__tradeHook) return;
    P.__tradeHook = true;
    // (the warm white of what is sold, for the kit's lit bars too: its rkCoral, a colour this video never shows (never red), is made
    //  warm white as the kit makes its material; the kit's files are not changed)
    const SV = THREE.MeshStandardMaterial.prototype.setValues;
    THREE.MeshStandardMaterial.prototype.setValues = function (v) {
      if (v && v.color === 0xf26d5b && v.emissive === 0xa83a2c) v = Object.assign({}, v, { color: 0xf3e4c6, emissive: 0xa8936c, emissiveIntensity: 0.72 });
      return SV.call(this, v); };
    const isStudio = (sc) => !!sc.fog && sc.children.some((c) => c.isMesh && c.geometry && c.geometry.parameters && c.geometry.parameters.width === 200 && c.geometry.parameters.height === 200);
    const isSpace = (sc) => sc.children.some((c) => c.isGroup && c.children[0] && c.children[0].geometry && c.children[0].geometry.parameters && c.children[0].geometry.parameters.widthSegments === 360);
    const isRelief = (sc) => sc.children.some((c) => c.isMesh && c.material && c.material.uniforms && c.material.uniforms.provTex && c.material.uniforms.hMap);
    P.onBeforeRender = function (renderer, sc, camera) {
      let kind = this.__trade;
      if (kind === undefined) kind = this.__trade = isSpace(this) ? "space" : isStudio(this) ? "studio" : isRelief(this) ? "relief" : "other";
      try {
        // (three.js has already updated the scene's matrices when it calls this: what is moved here is brought up to date at once,
        //  or each moved thing would be drawn where it stood at the drawing before: in stills, the time of the still before)
        if (kind === "studio") { if (!OBJ.studio) OBJ.studio = buildStudio(THREE, this); OBJ.studio(camera); this.updateMatrixWorld(true);
          // (a label the camera has carried wholly out of the frame is not shown; one that touches the frame is left as it is)
          if (camera.isPerspectiveCamera) { const AV = this.__av || (this.__av = new THREE.Vector3());
            (window.__3d.anchors || []).forEach((a) => { if (!a.el || a.world !== "studio") return; if (a.w0 == null) a.w0 = parseFloat(a.el.style.width) || 160;
              AV.set(a.x || 0, a.y || 0, a.z || 0).project(camera); const x = (AV.x * 0.5 + 0.5) * 1920 + (a.dx || 0), y = (-AV.y * 0.5 + 0.5) * 1080 + (a.dy || 0);
              a.el.classList.toggle("offf", AV.z > 1 || x + a.w0 < 0 || x > 1920 || y < -14); }); } }
        else if (kind === "space") { if (!OBJ.space) OBJ.space = buildSpace(THREE, this); OBJ.space(camera); this.updateMatrixWorld(true); }
        else if (kind === "relief") { if (!OBJ.relief) OBJ.relief = buildRelief(THREE, this); if (OBJ.relief) { OBJ.relief(camera); this.updateMatrixWorld(true); } }
      } catch (e) { console.error("trade drawing: " + (e && e.stack ? e.stack : e)); }
    };
  });

  // ─────────── shared pieces of drawing ───────────
  function kitOf(THREE) {
    const Mat = (c, o) => new THREE.MeshStandardMaterial(Object.assign({ color: c, roughness: 0.7, metalness: 0.15 }, o || {}));
    const Basic = (c, o) => new THREE.MeshBasicMaterial(Object.assign({ color: c }, o || {}));
    // pieces joined into one geometry (position, normal; non-indexed), each placed by a matrix
    // (the matrix first, on the piece as made, so its own smooth normals turn with it; then unindexed: no normals recomputed)
    const merge = (list) => { const geos = list.map(([g, m]) => { const c = g.clone(); if (m) c.applyMatrix4(m); return c.index ? c.toNonIndexed() : c; });
      let n = 0; geos.forEach((g) => (n += g.attributes.position.count));
      const pos = new Float32Array(n * 3), nor = new Float32Array(n * 3); let o = 0;
      geos.forEach((g) => { pos.set(g.attributes.position.array, o * 3); nor.set(g.attributes.normal.array, o * 3); o += g.attributes.position.count; });
      const out = new THREE.BufferGeometry(); out.setAttribute("position", new THREE.BufferAttribute(pos, 3)); out.setAttribute("normal", new THREE.BufferAttribute(nor, 3)); return out; };
    const M4 = (x, y, z, rx, ry, rz, sx, sy, sz) => new THREE.Matrix4().compose(new THREE.Vector3(x || 0, y || 0, z || 0),
      new THREE.Quaternion().setFromEuler(new THREE.Euler(rx || 0, ry || 0, rz || 0)), new THREE.Vector3(sx == null ? 1 : sx, sy == null ? (sx == null ? 1 : sx) : sy, sz == null ? (sx == null ? 1 : sx) : sz));
    const Box = (w, h, d) => new THREE.BoxGeometry(w, h, d).translate(0, h / 2, 0);     // standing on y = 0
    const Cyl = (r0, r1, h, n) => new THREE.CylinderGeometry(r0, r1, h, n || 20).translate(0, h / 2, 0);
    // a rod between two points
    const rodM = (a, b, r) => { const A = new THREE.Vector3(...a), B = new THREE.Vector3(...b), d = B.clone().sub(A), L = d.length();
      const q = new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0, 1, 0), d.clone().normalize());
      return [new THREE.CylinderGeometry(r, r, L, 6).translate(0, L / 2, 0), new THREE.Matrix4().compose(A, q, new THREE.Vector3(1, 1, 1))]; };
    const mesh = (g, m, o) => { const x = new THREE.Mesh(g, m); x.castShadow = !(o && o.noShadow); x.receiveShadow = true; return x; };
    // a soft round glow (a camera-facing sprite), additive
    let GLOW = null;
    const glowTex = () => { if (GLOW) return GLOW; const c = document.createElement("canvas"); c.width = c.height = 128; const x = c.getContext("2d"), g = x.createRadialGradient(64, 64, 0, 64, 64, 64);
      [[0, 1], [0.12, 0.7], [0.3, 0.26], [0.55, 0.06], [0.78, 0.01], [1, 0]].forEach(([k, a]) => g.addColorStop(k, "rgba(255,255,255," + a + ")")); x.fillStyle = g; x.fillRect(0, 0, 128, 128);
      return (GLOW = new THREE.CanvasTexture(c)); };
    const sprite = (color, size) => { const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: glowTex(), color, transparent: true, opacity: 0, depthWrite: false, blending: THREE.AdditiveBlending }));
      s.scale.setScalar(size); s.renderOrder = 6; return s; };
    return { Mat, Basic, merge, M4, Box, Cyl, rodM, mesh, sprite, glowTex };
  }

  // the billboard and ribbon shaders of the network and the lanes (light, added: where threads cross they add up to a glow)
  const BILL_VS = `uniform float uMaxS; attribute vec3 iPos; attribute float iSize; attribute vec3 iCol; attribute float iK; attribute float iCore;
    varying vec2 vUv; varying vec3 vCol; varying float vK; varying float vCore;
    void main(){ vUv = position.xy; vCol = iCol; vK = iK; vCore = iCore;
      vec4 mv = modelViewMatrix * vec4(iPos, 1.0); mv.xy += position.xy * min(iSize, max(-mv.z, 0.001) * uMaxS); gl_Position = projectionMatrix * mv; }`;
  // a point of light: a glowing sphere (a disc brightest in its middle, its edge soft) in a soft halo
  const POINT_FS = `varying vec2 vUv; varying vec3 vCol; varying float vK; varying float vCore;
    void main(){ float d = length(vUv); if (d > 1.0 || vK < 0.002) discard;
      float c = vCore, core = smoothstep(c, c * 0.88, d), body = core * (0.4 + 0.5 * sqrt(max(0.0, 1.0 - d * d / (c * c))));
      float halo = (1.0 - core) * (exp(-pow(d / (c * 1.6), 2.0)) * 0.1 + exp(-d * d * 5.0) * 0.025);
      gl_FragColor = vec4(vCol * (body + halo) * vK, 1.0); }`;
  // a member's glow: a soft disc of its group's colour round its point
  const GLOW_FS = `varying vec2 vUv; varying vec3 vCol; varying float vK; varying float vCore;
    void main(){ float d = length(vUv); if (d > 1.0 || vK < 0.002) discard; float a = exp(-d * d * 3.4) * smoothstep(1.0, 0.72, d);
      gl_FragColor = vec4(vCol * a * vK, 1.0); }`;
  // a hollow ring of pale light (China's cells, the stainless steel), or the glass ring round Indonesia (iCore: the ring's radius)
  const RING_FS = `varying vec2 vUv; varying vec3 vCol; varying float vK; varying float vCore;
    void main(){ float d = length(vUv); if (d > 1.0 || vK < 0.002) discard;
      float w = 0.06, r = vCore, ring = exp(-pow((d - r) / w, 2.0)) + 0.2 * exp(-pow((d - r) / (w * 3.0), 2.0));
      gl_FragColor = vec4(vCol * ring * vK, 1.0); }`;
  // a thread between two points: a strip facing the camera, its width in world units; a light runs along it (uTime, s)
  const RIB_VS = `uniform float uMaxW; attribute vec3 iA; attribute vec3 iB; attribute float iW; attribute vec3 iCol; attribute float iK; attribute float iPh;
    varying float vSide; varying float vT; varying vec3 vCol; varying float vK; varying float vPh; varying float vLen;
    void main(){ vec4 a = modelViewMatrix * vec4(iA, 1.0), b = modelViewMatrix * vec4(iB, 1.0);
      vec4 p = mix(a, b, position.x); vec3 dir = b.xyz - a.xyz; float L = length(dir); dir = L > 1e-6 ? dir / L : vec3(1.0, 0.0, 0.0);
      vec3 side = cross(dir, normalize(-p.xyz)); float sl = length(side); side = sl > 1e-6 ? side / sl : vec3(0.0, 1.0, 0.0);
      float depth = max(-p.z, 0.001), w = min(iW, depth * uMaxW);               // (a thread near the camera stays a thread: at most about 7 px wide)
      p.xyz += side * position.y * w * 0.5; gl_Position = projectionMatrix * p;
      vSide = position.y; vT = position.x; vCol = iCol; vK = iK * smoothstep(0.12, 0.5, depth); vPh = iPh; vLen = length(iB - iA); }`;
  const RIB_FS = `uniform float uTime; uniform float uFlow; varying float vSide; varying float vT; varying vec3 vCol; varying float vK; varying float vPh; varying float vLen;
    void main(){ if (vK < 0.002) discard; float e = 1.0 - vSide * vSide;
      float s = 0.5 + 0.5 * sin((vT * vLen - uTime * 0.16) * 6.2832 / 0.42 + vPh);
      float fl = 1.0 + uFlow * 0.85 * pow(s, 10.0);
      gl_FragColor = vec4(vCol * vK * e * fl, 1.0); }`;
  // an instanced set of billboards or ribbons: n of them; set(i, ...) fills their numbers; done() marks them changed
  function instSet(THREE, kind, n, fs) {
    const base = kind === "rib" ? new THREE.PlaneGeometry(1, 2, 1, 1).translate(0.5, 0, 0) : new THREE.PlaneGeometry(2, 2, 1, 1);
    const g = new THREE.InstancedBufferGeometry(); g.index = base.index; g.setAttribute("position", base.attributes.position); g.instanceCount = n;
    const A = {};
    const add = (name, k) => { A[name] = new THREE.InstancedBufferAttribute(new Float32Array(n * k), k); A[name].setUsage(THREE.DynamicDrawUsage); g.setAttribute(name, A[name]); };
    if (kind === "rib") { add("iA", 3); add("iB", 3); add("iW", 1); add("iCol", 3); add("iK", 1); add("iPh", 1); }
    else { add("iPos", 3); add("iSize", 1); add("iCol", 3); add("iK", 1); add("iCore", 1); }
    const Un = { uTime: { value: 0 }, uFlow: { value: 0 }, uMaxW: { value: 0.0036 }, uMaxS: { value: 1000 } };
    // (both faces: a strip turned to the camera can wind either way, and a culled strip is a thread never drawn)
    const m = new THREE.Mesh(g, new THREE.ShaderMaterial({ uniforms: Un, vertexShader: kind === "rib" ? RIB_VS : BILL_VS, fragmentShader: fs || (kind === "rib" ? RIB_FS : POINT_FS),
      transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide }));
    m.frustumCulled = false; m.renderOrder = kind === "rib" ? 5 : 7;
    const out = { mesh: m, U: Un, A, n,
      bill(i, p, size, col, k, core) { A.iPos.setXYZ(i, p[0], p[1], p[2]); A.iSize.setX(i, size); A.iCol.setXYZ(i, col[0], col[1], col[2]); A.iK.setX(i, k); A.iCore.setX(i, core); },
      rib(i, a, b, w, col, k, ph) { A.iA.setXYZ(i, a[0], a[1], a[2]); A.iB.setXYZ(i, b[0], b[1], b[2]); A.iW.setX(i, w); A.iCol.setXYZ(i, col[0], col[1], col[2]); A.iK.setX(i, k); A.iPh.setX(i, ph || 0); },
      off(i) { A.iK.setX(i, 0); },
      done() { Object.values(A).forEach((a) => (a.needsUpdate = true)); } };
    return out;
  }

  // ─────────── the network's drawing: the same in both worlds (space for graph.1's start, the studio after), placed at C ───────────
  // the miniature quay in Indonesia's light (graph.5): the berths, two ships, a crane, the smelter and its glowing furnace, drawn once
  function miniQuay(THREE) {
    const c = document.createElement("canvas"); c.width = c.height = 256; const x = c.getContext("2d");
    x.fillStyle = "rgba(0,0,0,0)"; x.fillRect(0, 0, 256, 256);
    x.fillStyle = "rgba(20,30,44,0.95)"; x.fillRect(40, 148, 176, 14);                     // the quay
    x.fillStyle = "rgba(14,22,34,0.95)"; x.beginPath(); x.moveTo(44, 162); x.lineTo(118, 162); x.lineTo(112, 176); x.lineTo(54, 176); x.fill();   // the ships
    x.beginPath(); x.moveTo(138, 162); x.lineTo(212, 162); x.lineTo(202, 176); x.lineTo(144, 176); x.fill();
    x.fillStyle = "rgba(255,236,200,0.9)"; for (let k = 0; k < 6; k++) x.fillRect(58 + k * 9, 157, 6, 5);
    x.fillStyle = "rgba(150,190,255,0.9)"; for (let k = 0; k < 6; k++) x.fillRect(150 + k * 9, 157, 6, 5);
    x.fillStyle = "rgba(24,34,48,0.95)"; x.fillRect(96, 104, 52, 44); x.fillRect(150, 70, 9, 78); x.fillRect(70, 96, 5, 52); x.fillRect(66, 96, 40, 4);   // the hall, the stack, a crane
    const g = x.createRadialGradient(128, 112, 0, 128, 112, 46); g.addColorStop(0, "rgba(255,246,222,1)"); g.addColorStop(0.25, "rgba(255,214,150,0.8)"); g.addColorStop(1, "rgba(255,190,110,0)");
    x.fillStyle = g; x.fillRect(70, 60, 116, 100);                                          // the furnace's glow
    const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t;
  }
  function netDraw(THREE, sc, C, world) {
    const K = kitOf(THREE), grp = new THREE.Group(); grp.position.set(C[0], C[1], C[2]); sc.add(grp);
    const N = NODES.length, PTS = instSet(THREE, "bill", N + 1), THR = instSet(THREE, "rib", PAIRS.length), RAYS = instSet(THREE, "rib", 170);
    const SH = instSet(THREE, "rib", 10), PUL = instSet(THREE, "bill", 120), RNG = instSet(THREE, "bill", 80, RING_FS), GLASS = instSet(THREE, "bill", 1, RING_FS);
    const GLW = instSet(THREE, "bill", N, GLOW_FS); GLW.mesh.renderOrder = 6; GLW.U.uMaxS.value = 0.034;    // (a glow at most about 70 px across)
    SH.U.uMaxW.value = 0.07;                            // (Indonesia's threads to its partners keep their widths near the camera: they are the data)
    [THR.mesh, RAYS.mesh, SH.mesh, GLW.mesh, PTS.mesh, PUL.mesh, RNG.mesh, GLASS.mesh].forEach((m) => grp.add(m));
    // (no shells: a group is read from its members' colour and the soft glow round each member, so no sphere covers a point of
    //  another group, and the camera is never inside one)
    // the fine dust that drifts past (seeded): depth
    const DN = 1400, dpos = new Float32Array(DN * 3), dsd = new Float32Array(DN); let sd = 20261202 >>> 0; const rnd = () => ((sd = (sd * 1664525 + 1013904223) >>> 0) / 4294967296);
    for (let i = 0; i < DN; i++) { dpos.set([(rnd() - 0.5) * 6, (rnd() - 0.5) * 4, (rnd() - 0.5) * 6], i * 3); dsd[i] = rnd(); }
    const dg = new THREE.BufferGeometry(); dg.setAttribute("position", new THREE.BufferAttribute(dpos, 3)); dg.setAttribute("aSd", new THREE.BufferAttribute(dsd, 1));
    const DU = { uT: { value: 0 }, uK: { value: 0 } };
    const dust = new THREE.Points(dg, new THREE.ShaderMaterial({ uniforms: DU, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending,
      vertexShader: `attribute float aSd; uniform float uT; uniform float uK; varying float vA;
        void main(){ vec3 p = position; p.x = mod(p.x + uT * (0.02 + 0.03 * aSd) + 3.0, 6.0) - 3.0; p.y += sin(uT * 0.3 + aSd * 40.0) * 0.05;
          vec4 mv = modelViewMatrix * vec4(p, 1.0); gl_Position = projectionMatrix * mv; vA = uK * (0.25 + 0.75 * aSd) * smoothstep(9.0, 1.5, -mv.z);
          gl_PointSize = 1.2 + 1.6 * aSd; }`,
      fragmentShader: `varying float vA; void main(){ float d = length(gl_PointCoord - 0.5); if (d > 0.5) discard; gl_FragColor = vec4(vec3(0.75, 0.82, 0.95) * vA * (1.0 - d * 2.0) * 0.5, 1.0); }` }));
    dust.frustumCulled = false; dust.renderOrder = 3; grp.add(dust);
    // the miniature quay inside Indonesia's light
    const mini = new THREE.Sprite(new THREE.SpriteMaterial({ map: miniQuay(THREE), transparent: true, opacity: 0, depthWrite: false })); mini.renderOrder = 8; grp.add(mini);
    // the threads' geometry: each link's two ends; inside a group or between two, by window
    const tw = PAIRS.map(([a, b, w]) => Math.sqrt(w));
    const intra = PAIRS.map(([a, b]) => [0, 1].map((w) => (NODES[a].g[w] != null && NODES[a].g[w] === NODES[b].g[w] ? 1 : 0)));
    const ph = PAIRS.map((_, k) => (k * 2.399) % 6.283);
    // where each point is: its layout place, or (graph.1, the space world) rising off the globe at its place on the Earth
    const glob = NODES.map((n) => D.geo[n.iso3]);
    const ll2v = (lon, lat, r) => { const ph2 = (lon + 180) * Math.PI / 180, th = (90 - lat) * Math.PI / 180; return [-Math.cos(ph2) * Math.sin(th) * r, Math.cos(th) * r, Math.sin(ph2) * Math.sin(th) * r]; };
    // the pulses of nickel: each to its destination's point (or, with no thread to it, a short fan that fades: "other buyers")
    const DEST = F("n3_dests"), linkSet = new Set(PAIRS.map(([a, b]) => Math.min(a, b) + "-" + Math.max(a, b)));
    const hasLink = (a, b) => linkSet.has(Math.min(a, b) + "-" + Math.max(a, b));
    // (the hundred leave one at a time, every 0.096 s, the destinations interleaved in proportion, so the 28 that go elsewhere part
    //  from the stream all along it; each travels at one even pace, about 0.29 units a second, so they stay apart and can be counted)
    const r2 = (() => { let s = 77 >>> 0; return () => ((s = (s * 1664525 + 1013904223) >>> 0) / 4294967296); })();
    const seq = []; DEST.forEach((d, di) => { for (let q = 0; q < d.pulses; q++) seq.push({ d, di, key: (q + 0.5) / d.pulses }); });
    seq.sort((a, b) => a.key - b.key || a.di - b.di);
    const PULSES = seq.map((e, q) => { const j = e.d.iso3 != null ? IX[e.d.iso3] : undefined, fan = j == null || !hasLink(IDN, j);
      const dir0 = FANDIR.map((v) => v + (r2() - 0.5) * 0.55), dl = Math.hypot(dir0[0], dir0[1], dir0[2]), dir = dir0.map((v) => v / dl);
      const L = fan ? 0.3 : Math.hypot(nodeP(j)[0] - nodeP(IDN)[0], nodeP(j)[1] - nodeP(IDN)[1], nodeP(j)[2] - nodeP(IDN)[2]);
      return { j: fan ? null : j, dir, s: q * 0.096, dur: fan ? 1.1 : Math.max(1.1, Math.min(2.8, L / 0.29)) }; });
    // the hollow rings: China's lithium-ion cells to their five largest buyers; stainless steel from China, Taiwan and India (fainter).
    // (Taiwan's and India's cells are in the record too, but the picture draws China's only: India's went partly to Indonesia,
    //  and rings running up Indonesia's own thread would look like its nickel travelling on, just where the records stop)
    const ST2 = F("n3_stage2"), RINGS = [];
    ST2.forEach((s) => { const a = IX[s.from]; if (a == null) return; const cells = s.good === "lithium-ion cells";
      if (cells && s.from !== "CHN") return;
      s.to.forEach((t) => { const b = IX[t.iso3]; if (b == null) return; const n = Math.max(1, Math.round(t.share / (cells ? 4.5 : 6)));
        for (let q = 0; q < n; q++) RINGS.push({ a, b, cells, s: q / n + (b % 7) * 0.031, k: cells ? 1 : 0.5 }); }); });
    // the rays round Indonesia: one per buyer of at least US$10 million (seeded directions)
    const RAYD = Array.from({ length: 170 }, (_, k) => { const u = (k + 0.5) / 170, phi = Math.acos(1 - 2 * u), th = k * 2.39996;
      return [Math.sin(phi) * Math.cos(th), Math.cos(phi), Math.sin(phi) * Math.sin(th)]; });
    const P10 = F("partners10m_by_year");
    const PIN0 = F("partners_in_w0"), PIN1 = F("partners_in_w1");
    const SHP = [...new Set(PIN0.concat(PIN1).map((p) => p.iso3))].map((iso3) => ({ iso3, s0: (PIN0.find((p) => p.iso3 === iso3) || { share: 0 }).share, s1: (PIN1.find((p) => p.iso3 === iso3) || { share: 0 }).share }));
    const cur = new Array(N);
    return function (camera, st) {
      const vis = st.show > 0.5; grp.visible = vis; if (!vis) return;
      grp.updateMatrixWorld(true);
      const year = st.year;
      // where each point is now
      for (let i = 0; i < N; i++) {
        const L = nodeP(i);
        if (world === "space" && st.morph < 0.999) { const g = glob[i], G = ll2v(g[0], g[1], 1.004 + 0.26 * st.lift), m = st.morph * st.morph * (3 - 2 * st.morph);
          const bul = Math.sin(Math.PI * m) * 0.35; cur[i] = [lerp(G[0], L[0], m) * (1 + bul * 0.2), lerp(G[1], L[1], m) + bul * 0.15, lerp(G[2], L[2], m) * (1 + bul * 0.2)]; }
        else cur[i] = L;
      }
      // the points: size by the score in the year; colour by group (washing in, then from one window's group to the other's); round
      // each member of a group, as the group is found, a soft glow of its colour (graph.1's flash: Indonesia's group of 2022-2024 only)
      const IG1 = NODES[IDN].g[1];
      for (let i = 0; i < N; i++) {
        const sc2 = scoreAt(i, year), fy = firstYear(i);
        let k = sc2 == null ? 0 : clamp01((year - fy) + 1.0);              // (absent before its first score; fading in, never growing from nothing)
        const r = sc2 == null ? KR * Math.sqrt(NODES[i].xs.find((v) => v != null)) : KR * Math.sqrt(sc2);
        const c0 = slotCol(0, NODES[i].g[0]), c1 = slotCol(1, NODES[i].g[1]);
        const wa = clamp01(st.wash - WASH[c0 || "sand"]), wb = clamp01(st.wash - WASH[c1 || "sand"]);
        const A = c0 ? COLS[c0] : COLS.none, B = c1 ? COLS[c1] : COLS.none;
        let col = [0, 1, 2].map((q) => lerp(lerp(COLS.none[q], A[q], wa), lerp(COLS.none[q], B[q], Math.max(wa, wb)), st.win));
        const mem1 = IG1 != null && NODES[i].g[1] === IG1 && slotCol(1, IG1) === "violet";
        if (st.vflash > 0 && mem1) col = col.map((v, q) => lerp(v, COLS.violet[q], st.vflash));
        const gcol = lerp(c0 ? 1 : 0, c1 ? 1 : 0, st.win) > 0.5 ? [0, 1, 2].map((q) => lerp(A[q], B[q], st.win)) : null;
        const gk = Math.max(gcol ? st.glow * lerp(wa, Math.max(wa, wb), st.win) : 0, mem1 ? st.vflash : 0);
        let core = 0.42, size = Math.max(r / core, 0.034);
        const kg = k * st.all * (i === IDN ? 1 : st.nodes * (1 - 0.6 * st.dimOthers));
        const flashWins = mem1 && st.vflash > 0 && st.vflash >= (gcol ? st.glow * lerp(wa, Math.max(wa, wb), st.win) : 0);
        GLW.bill(i, cur[i], Math.max(r * 3.2, 0.07), flashWins ? COLS.violet : gcol || COLS.violet, 0.4 * gk * kg * st.glowK, 0);
        if (i === IDN) { col = COLS.warm; k *= st.idn * (1 - 0.55 * st.mini); }
        else k *= st.nodes * (1 - 0.6 * st.dimOthers);
        PTS.bill(i, cur[i], size, col.map((v) => v * (i === IDN ? 1.15 : 0.84)), k * st.all, Math.min(0.92, r / size));
      }
      GLW.done();
      // Indonesia's group glow behind its point (graph.1's answer, graph.4 inside the violet shell): the group's colour
      { const c1 = slotCol(st.win > 0.5 ? 1 : 0, NODES[IDN].g[st.win > 0.5 ? 1 : 0]) || "violet", r = KR * Math.sqrt(scoreAt(IDN, year) || 0.01);
        PTS.bill(N, cur[IDN], r * 16, COLS.warm.map((v) => v * 1.1), st.idnGlow != null ? st.idnGlow : 0, 0.05); }   // (the dive: its light fills the frame)
      PTS.done();
      // the threads: wider and brighter with the square root of their trade; inside a group brighter, between groups dimmer
      for (let k = 0; k < PAIRS.length; k++) { const [a, b] = PAIRS[k], f = tw[k];
        const inside = lerp(intra[k][0], intra[k][1], st.win), gk = st.inter * (inside > 0.5 ? 0.7 : -0.7);
        const kk = st.threads * st.threadK * (0.26 + 0.64 * f) * (1 + gk) * st.all * (1 - 0.7 * st.dimOthers * (a === IDN || b === IDN ? st.dimIdn : 1));
        const c = 0.5 + 0.3 * f, ga = slotCol(st.win > 0.5 ? 1 : 0, NODES[a].g[st.win > 0.5 ? 1 : 0]), tint = inside > 0.5 && ga ? clamp01(st.wash - WASH[ga]) * 0.55 : 0, G2 = ga ? COLS[ga] : COLS.none;
        THR.rib(k, cur[a], cur[b], 0.0055 + 0.014 * f, [c * lerp(0.9, G2[0], tint), c * lerp(0.95, G2[1], tint), c * lerp(1.05, G2[2], tint)], kk * 0.58, ph[k]); }
      THR.done(); THR.U.uTime.value = st.flow; THR.U.uFlow.value = 1;
      // Indonesia's own threads to its five largest partners inside its group (graph.4), by their share of its trade
      // (one thread for each partner in either window's five: its width goes from its 2000-2002 share to its 2022-2024 share, so the
      //  thread to Japan thins and the one to China widens; a partner not among a window's five has no thread in it)
      for (let q = 0; q < SHP.length; q++) { const p = SHP[q], sh = lerp(p.s0, p.s1, st.shareWin);
        if (IX[p.iso3] == null || st.share < 0.01 || sh < 0.05) { SH.off(q); continue; }
        SH.rib(q, cur[IDN], cur[IX[p.iso3]], 0.0021 * sh, [1.0, 0.95, 0.86], st.share * 0.95, q * 1.3); }
      // graph.5, 6: the thread to China lit warm under the stream of nickel
      if (st.streamW > 0.01) SH.rib(9, cur[IDN], cur[CHN], 0.0075, [1.0, 0.84, 0.6], 0.55 * st.streamW, 0); else SH.off(9);
      SH.done(); SH.U.uTime.value = st.flow; SH.U.uFlow.value = 0.5;
      // the rays: one for each buyer of at least US$10 million in the year
      { const ny = Math.round(Math.max(Y0, Math.min(Y1, st.rayYear))), nr = P10[String(ny)] || 0, R0 = cur[IDN], rr = KR * Math.sqrt(scoreAt(IDN, year) || 0.01);
        for (let q = 0; q < 170; q++) { if (q >= nr || st.rays < 0.01) { RAYS.off(q); continue; } const d = RAYD[q], l0 = rr * 1.2, l1 = rr * 1.2 + 0.06 + 0.03 * ((q * 7) % 5) / 5;
          RAYS.rib(q, [R0[0] + d[0] * l0, R0[1] + d[1] * l0, R0[2] + d[2] * l0], [R0[0] + d[0] * l1, R0[1] + d[1] * l1, R0[2] + d[2] * l1], 0.0022, [1.0, 0.93, 0.8], 0.55 * st.rays, 0); }
        RAYS.done(); RAYS.U.uFlow.value = 0; }
      // the glass ring at Indonesia's 1995-1997 size
      { const rr = KR * Math.sqrt(scoreAt(IDN, st.ringYear) || 0.01) * 1.12; GLASS.bill(0, cur[IDN], rr / 0.8, [0.9, 0.95, 1.05], 1.25 * st.ring, 0.8); GLASS.done(); }
      // the nickel: a hundred pulses from Indonesia, each along its thread; then a steady stream on the thread to China
      { const R0 = cur[IDN], C0 = cur[CHN];
        for (let q = 0; q < PULSES.length && q < 100; q++) { const p = PULSES[q], tt = (st.nk - p.s) / p.dur;
          if (st.nk < 0 || tt <= 0 || tt >= 1 || st.nkK < 0.01) { PUL.off(q); continue; }
          const B = p.j != null ? cur[p.j] : [R0[0] + p.dir[0] * 0.3, R0[1] + p.dir[1] * 0.3, R0[2] + p.dir[2] * 0.3];
          const k = (p.j != null ? 1 : 1 - 0.85 * tt) * Math.min(1, tt * 10) * (p.j != null ? 1 - clamp01((tt - 0.94) / 0.06) : 1 - clamp01((tt - 0.8) / 0.2));
          PUL.bill(q, [lerp(R0[0], B[0], tt), lerp(R0[1], B[1], tt), lerp(R0[2], B[2], tt)], st.pulseS, [1.0, 0.86, 0.62], 1.25 * k * st.nkK, 0.42); }
        for (let q = 0; q < 20; q++) { const tt = ((st.flow * 0.3 + q / 12) % 1);
          if (st.stream < 0.01 || q >= 12) { PUL.off(100 + q); continue; }
          PUL.bill(100 + q, [lerp(R0[0], C0[0], tt), lerp(R0[1], C0[1], tt), lerp(R0[2], C0[2], tt)], st.streamS, [1.0, 0.86, 0.62], 1.1 * st.stream * Math.min(1, tt * 6) * (1 - clamp01((tt - 0.88) / 0.12)), 0.42); }
        PUL.done(); }
      // the hollow rings, leaving China's (and Taiwan's, India's) far side, never warm white; a dark gap between the two streams
      for (let q = 0; q < RINGS.length && q < 80; q++) { const r = RINGS[q], A = cur[r.a], B = cur[r.b];
        if (st.cells < 0 || (r.cells ? st.cellsK : st.steel) < 0.01) { RNG.off(q); continue; }
        const tt = ((st.cells * 0.3 + r.s) % 1), gap = 0.3, d = Math.hypot(B[0] - A[0], B[1] - A[1], B[2] - A[2]), f0 = Math.min(0.45, gap / Math.max(d, 1e-3));
        const u = f0 + (1 - f0) * tt, k = (r.cells ? st.cellsK : st.steel) * r.k * Math.min(1, tt * 5) * (1 - clamp01((tt - 0.85) / 0.15));
        RNG.bill(q, [lerp(A[0], B[0], u), lerp(A[1], B[1], u), lerp(A[2], B[2], u)], 0.032, [0.82, 0.9, 1.0], 1.2 * k, 0.62); }
      RNG.done();
      // the dust; the miniature quay
      DU.uT.value = st.flow; DU.uK.value = st.dust * st.all;
      mini.material.opacity = st.mini; mini.visible = st.mini > 0.002; mini.position.set(cur[IDN][0], cur[IDN][1], cur[IDN][2]);
      mini.scale.setScalar(KR * Math.sqrt(scoreAt(IDN, year) || 0.01) * 2.8);
    };
  }

  // ─────────── the space world: the lanes to the partners (today.5), graph.1's lights rising off the globe ───────────
  function buildSpace(THREE, sc) {
    const K = kitOf(THREE);
    const earth = sc.children.find((c) => c.isGroup), stars = sc.children.find((c) => c.isPoints);
    // the stars, their brightness ours to turn down (the same shader, one number added)
    const SU = { uK: { value: 1 } };
    if (stars) stars.material = new THREE.ShaderMaterial({ uniforms: SU, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, vertexShader: stars.material.vertexShader,
      fragmentShader: `uniform float uK; varying vec3 vC; void main(){ float d = length(gl_PointCoord - 0.5); gl_FragColor = vec4(vC * smoothstep(0.5, 0.0, d) * uK, 1.0); }` });
    // a dark veil over the Earth (graph.1: it dims, then falls away below)
    const veil = new THREE.Mesh(new THREE.SphereGeometry(1.045, 96, 48), new THREE.MeshBasicMaterial({ color: 0x010207, transparent: true, opacity: 0, depthWrite: false }));
    veil.renderOrder = 4; if (earth) earth.add(veil);
    // the lanes: a curve from Jakarta to each partner's place, lifted off the globe; sold (warm white) on one side, bought (blue) on the other
    const ll2v = (lon, lat, r) => { const ph = (lon + 180) * Math.PI / 180, th = (90 - lat) * Math.PI / 180; return new THREE.Vector3(-Math.cos(ph) * Math.sin(th) * r, Math.cos(th) * r, Math.sin(ph) * Math.sin(th) * r); };
    const KEYS = F("lane_keys"), home = D.home, NSEG = 64;
    const LANE_VS = `attribute float aT; attribute vec3 aNrm; attribute float aSide; uniform float uW; uniform float uOff; uniform float uDraw;
      varying float vT; varying float vSide; varying float vKeep;
      void main(){ vT = aT; vSide = aSide; vKeep = step(aT, uDraw + 0.0001);
        vec3 p = position + aNrm * (uOff + aSide * uW * 0.5);
        gl_Position = projectionMatrix * modelViewMatrix * vec4(p, 1.0); }`;
    const LANE_FS = `uniform vec3 uCol; uniform float uK; uniform float uTime; uniform float uDir; uniform float uLen; varying float vT; varying float vSide; varying float vKeep;
      void main(){ if (vKeep < 0.5 || uK < 0.002) discard; float e = pow(max(0.0, 1.0 - vSide * vSide), 1.5);
        float s = 0.5 + 0.5 * sin((vT * uLen - uDir * uTime * 0.12) * 6.2832 / 0.18);
        float fade = smoothstep(0.0, 0.03, vT) * smoothstep(1.0, 0.94, vT);
        gl_FragColor = vec4(uCol * uK * e * fade * (0.75 + 0.55 * pow(s, 8.0)), 1.0); }`;
    // (each lane runs from Jakarta to its partner through the seas a ship would take: a few waypoints, the drawing's own, not data;
    //  its width is the data. The lanes to the United States and the European Union go on beyond the visible Earth)

    const lanes = KEYS.concat(["china~"]).map((kk) => { const k = kk.replace("~", ""), sm = kk !== k;
      const way = [home].concat(VIA[k] || [], [D.laneEnds[k]]).map(([lo, la]) => ll2v(lo, la, 1));
      const dense = []; way.forEach((a, i) => { if (i === way.length - 1) { dense.push(a.clone()); return; } const b = way[i + 1], ang2 = a.angleTo(b), n = Math.max(2, Math.ceil(ang2 / 0.02)), ax = new THREE.Vector3().crossVectors(a, b).normalize();
        for (let j = 0; j < n; j++) dense.push(a.clone().applyAxisAngle(ax, ang2 * j / n)); });
      if (sm) for (let it = 0; it < 60; it++) for (let i = 1; i < dense.length - 1; i++) dense[i].multiplyScalar(2).add(dense[i - 1]).add(dense[i + 1]).normalize();     // (close.6: its corners rounded)
      const cum = [0]; for (let i = 1; i < dense.length; i++) cum.push(cum[i - 1] + dense[i - 1].angleTo(dense[i]));
      const tot = cum[cum.length - 1], lift = 0.008 + 0.03 * Math.min(1, tot / 1.6);
      const pos = [], nrm = [], tt = [], side = [];
      const pts = Array.from({ length: NSEG + 1 }, (_, i) => { const f = i / NSEG, at2 = f * tot; let j = 1; while (j < cum.length - 1 && cum[j] < at2) j++;
        const u = (at2 - cum[j - 1]) / Math.max(1e-6, cum[j] - cum[j - 1]), q = dense[j - 1].clone().lerp(dense[j], u).normalize();
        return q.multiplyScalar(1.004 + lift * Math.sin(Math.PI * f)); });
      pts.forEach((p, i) => { const pr = pts[Math.max(0, i - 1)], nx = pts[Math.min(NSEG, i + 1)], tg = nx.clone().sub(pr).normalize(), up = p.clone().normalize(), n = new THREE.Vector3().crossVectors(tg, up).normalize();
        [-1, 1].forEach((s) => { pos.push(p.x, p.y, p.z); nrm.push(n.x, n.y, n.z); tt.push(i / NSEG); side.push(s); }); });
      const idx = []; for (let i = 0; i < NSEG; i++) { const a = 2 * i; idx.push(a, a + 1, a + 2, a + 1, a + 3, a + 2); }
      const g = new THREE.BufferGeometry(); g.setAttribute("position", new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute("aNrm", new THREE.Float32BufferAttribute(nrm, 3));
      g.setAttribute("aT", new THREE.Float32BufferAttribute(tt, 1)); g.setAttribute("aSide", new THREE.Float32BufferAttribute(side, 1)); g.setIndex(idx);
      const len = tot * (1 + lift);
      const mk = (col, dir) => { const Un = { uCol: { value: new THREE.Color(...col) }, uK: { value: 0 }, uW: { value: 0.01 }, uOff: { value: 0 }, uDraw: { value: 0 }, uTime: { value: 0 }, uDir: { value: dir }, uLen: { value: len } };
        const m = new THREE.Mesh(g, new THREE.ShaderMaterial({ uniforms: Un, vertexShader: LANE_VS, fragmentShader: LANE_FS, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide }));
        m.renderOrder = 5; m.frustumCulled = false; if (earth) earth.add(m); return { m, U: Un }; };
      return { k, sm, sold: mk([1.0, 0.88, 0.68], 1), bought: mk([0.1, 0.32, 1.0], -1) }; });
    const LX2 = F("lane_x_by_year"), LM = F("lane_imports");
    const shareX = (k, y) => { const ys = Object.keys(LX2).map(Number).sort((a, b) => a - b), yc = Math.max(ys[0], Math.min(ys[ys.length - 1], y)), a = Math.floor(yc), b = Math.min(a + 1, ys[ys.length - 1]), f = yc - a;
      return lerp(LX2[String(a)][k], LX2[String(b)][k], f); };
    const WPER = 0.0016;                                // a lane's width: 0.0016 Earth radii a percent
    // the two small decks beside the lane to China: a hundred containers each, seen from above, lit by count
    const deckGrp = new THREE.Group(); sc.add(deckGrp);
    const mkDeck = (col) => { const m = new THREE.InstancedMesh(new THREE.BoxGeometry(0.0158, 0.0072, 0.004), new THREE.MeshBasicMaterial({ color: 0xffffff }), 100); m.frustumCulled = false; m.renderOrder = 8; deckGrp.add(m); return m; };
    const decks = [mkDeck(), mkDeck()], DC = [new THREE.Color(1.0, 0.92, 0.76), new THREE.Color(0.45, 0.7, 1.15)], DIM = new THREE.Color(0.1, 0.13, 0.18), m4 = new THREE.Matrix4(), cc = new THREE.Color();
    // palm.3: Indonesia and Malaysia outlined on the Earth; by each, over the open sea, a hundred tanks in a 10 x 10 wall
    const CSEG = []; Object.values(D.countries).forEach((rings) => rings.forEach((r) => { for (let k = 0; k < r.length; k++) { const a = r[k], b = r[(k + 1) % r.length]; CSEG.push([ll2v(a[0], a[1], 1.004), ll2v(b[0], b[1], 1.004)]); } }));
    const CSEGI = D.countries.IDN.reduce((n, r) => n + r.length, 0);      // (Indonesia's outline warm white, Malaysia's pale blue)
    const CRIB = instSet(THREE, "rib", CSEG.length); CRIB.U.uMaxW.value = 0.0065; CRIB.mesh.renderOrder = 6; if (earth) earth.add(CRIB.mesh);
    const tGrp = [new THREE.Group(), new THREE.Group()]; tGrp.forEach((g) => sc.add(g));
    const tankG = (() => { const g = new THREE.CylinderGeometry(0.0107, 0.0107, 0.0182, 24).toNonIndexed(), nn = g.attributes.normal, cA = []; for (let q = 0; q < nn.count; q++) { const v = nn.getY(q) > 0.7 ? 1.12 : nn.getY(q) < -0.7 ? 0.3 : 0.34 + 0.62 * Math.max(0, 0.72 * -nn.getX(q) + 0.62 * nn.getZ(q)); cA.push(v, v, v); } g.setAttribute("color", new THREE.Float32BufferAttribute(cA, 3)); return g.rotateX(0.3); })();
    const tMesh = tGrp.map((g) => { const m = new THREE.InstancedMesh(tankG, new THREE.MeshBasicMaterial({ color: 0xffffff, vertexColors: true, depthTest: false, depthWrite: false, transparent: true, side: THREE.FrontSide }), TWN); m.frustumCulled = false; m.renderOrder = 60 + tGrp.indexOf(g); g.add(m); return m; });
    // close.6: in front of the Earth, turned to the camera: the sold deck's hundred, the nickel products' exports month by month as lit bars, a tag
    const HUD = new THREE.Group(); sc.add(HUD); const hMat = (c) => new THREE.MeshBasicMaterial({ color: c || 0xffffff, vertexColors: true, depthTest: false, depthWrite: false, transparent: true });
    const faceBox = (w, h, d) => { const g = new THREE.BoxGeometry(w, h, d), c = [0.62, 0.45, 1.0, 0.4, 0.86, 0.4], a = []; c.forEach((v) => { for (let q = 0; q < 4; q++) a.push(v, v, v); }); g.setAttribute("color", new THREE.Float32BufferAttribute(a, 3)); return g; };
    const hDeck = new THREE.InstancedMesh(faceBox(0.02, 0.0135, 0.012), hMat(), 100); hDeck.frustumCulled = false; hDeck.renderOrder = 20; const hDG = new THREE.Group(); hDG.position.set(-0.45, 0.165, -1); hDG.rotation.set(0.2, 0.12, 0); hDG.add(hDeck); HUD.add(hDG);
    const NMO = F("nickel_months"), NMX = Math.max(...NMO.map((m) => m.usd)), hBars = new THREE.InstancedMesh(faceBox(1, 1, 1).translate(0, 0.5, 0), hMat(0xf3e4c6), NMO.length); hBars.frustumCulled = false; hBars.renderOrder = 21; const hBG = new THREE.Group(); hBG.position.set(-0.45, -0.135, -1); hBG.rotation.set(0.12, 0.04, 0); hBG.add(hBars); HUD.add(hBG);
    const hTag = (() => { const sh = new THREE.Shape(); [[-0.08, 0], [0.08, 0], [0.17, -0.1], [0.17, -0.5], [-0.17, -0.5], [-0.17, -0.1]].forEach(([x, y], k) => (k ? sh.lineTo(x, y) : sh.moveTo(x, y))); const h = new THREE.Path(); h.absarc(0, -0.06, 0.026, 0, 7, true); sh.holes.push(h);
      const m = new THREE.Mesh(new THREE.ExtrudeGeometry(sh, { depth: 0.03, bevelEnabled: false }).scale(0.1, 0.1, 0.1), new THREE.MeshBasicMaterial({ color: 0xd0b07c, depthTest: false, transparent: true })); m.renderOrder = 22; HUD.add(m); return m; })();
    { const cv = document.createElement("canvas"); cv.width = cv.height = 128; const x = cv.getContext("2d"); x.filter = "blur(11px)"; x.fillStyle = "rgba(2,5,10,1)"; x.fillRect(26, 26, 76, 76); const tx = new THREE.CanvasTexture(cv);      // (a soft shadow behind each hundred)
      tGrp.forEach((g) => { const b = new THREE.Mesh(new THREE.PlaneGeometry(0.37, 0.36), new THREE.MeshBasicMaterial({ map: tx, transparent: true, opacity: 0.62, depthTest: false, depthWrite: false })); b.renderOrder = 59; b.position.set(0.006, -0.006, -0.012); g.add(b); }); }
    const TPLACE = [[104.5, -12.2], [113.4, 10.2]], TLIT = new THREE.Color(0.5, 0.56, 0.63), TDRK = new THREE.Color(0.2, 0.14, 0.1);
    // graph.1: the network's lights rising off the globe, in the space world until the camera hands over to the studio
    const net = netDraw(THREE, sc, [0, 0, 0], "space");
    return function (camera) {
      const on = SP.on > 0.001;
      BLOOM.space = { k: GS.bloomK, t: GS.bloomT };
      const eRot = (SP.rot || 0) * Math.PI / 180;
      if (earth) { earth.position.y = -GS.drop; earth.visible = GS.earth > 0.5; }
      veil.material.opacity = GS.dim;
      SU.uK.value = GS.stars;
      lanes.forEach((L) => { const ws = WPER * shareX(L.k, GS.year) * GS.thin, wb = WPER * LM[L.k] * GS.thin;
        const rise = GS.rise, one = L.sm ? GS.only : 1 - GS.only, kS = GS.lanes * (1 - rise) * one, kB = GS.buy * (1 - rise) * one;
        L.sold.U.uW.value = ws; L.sold.U.uOff.value = ws * 0.5 + 0.0025; L.sold.U.uK.value = kS * 0.5; L.sold.U.uDraw.value = GS.lanes; L.sold.U.uTime.value = GS.flow;
        L.bought.U.uW.value = wb; L.bought.U.uOff.value = -(wb * 0.5 + 0.0025); L.bought.U.uK.value = kB * 0.72; L.bought.U.uDraw.value = GS.buy; L.bought.U.uTime.value = GS.flow;
        L.sold.m.position.set(0, 0, 0); L.sold.m.scale.setScalar(1 + rise * 0.18); L.bought.m.scale.setScalar(1 + rise * 0.18); });
      // the small decks: beside the lane to China, facing the camera
      deckGrp.visible = GS.deck > 0.01;
      if (deckGrp.visible) { const mid = ll2v(DECKLL[0], DECKLL[1], 1.07).applyAxisAngle(new THREE.Vector3(0, 1, 0), eRot);
        deckGrp.position.copy(mid); deckGrp.quaternion.copy(camera.quaternion); deckGrp.scale.setScalar(0.62); deckGrp.updateMatrixWorld(true);
        decks.forEach((m, d) => { const n = d === 0 ? GS.nX : GS.nM;
          for (let s = 0; s < 100; s++) { const b = s % 10, r = Math.floor(s / 10), x = (d === 0 ? -0.2 : 0.012) + b * 0.0188, y = 0.05 - r * 0.0104;
            m4.makeScale(GS.deck, GS.deck, GS.deck).setPosition(x, y, 0); m.setMatrixAt(s, m4);
            const lit = clamp01(n - s); cc.copy(DIM).lerp(DC[d], lit); m.setColorAt(s, cc); }
          m.instanceMatrix.needsUpdate = true; if (m.instanceColor) m.instanceColor.needsUpdate = true; }); }
      { const k = CTRYB.on; CRIB.mesh.visible = k > 0.01; if (CRIB.mesh.visible) { CSEG.forEach((c, i) => CRIB.rib(i, c[0].toArray(), c[1].toArray(), 0.0052, i < CSEGI ? [1.1, 0.42, 0.02] : [0.06, 0.5, 1.5], k, 0)); CRIB.done(); CRIB.U.uFlow.value = 0; } }
      tGrp.forEach((g, d) => { g.visible = CTRYB.tank > 0.01; if (!g.visible) return;
        { const sh = -(SP.shiftX || 0) * 2 * Math.tan((SP.fov || 32) * Math.PI / 360) * 16 / 9; g.position.set((d ? 0.345 : -0.345) + sh, -0.012, -1).applyQuaternion(camera.quaternion).add(camera.position); } g.quaternion.copy(camera.quaternion); g.rotateY(d ? -0.16 : 0.16); g.scale.setScalar(Math.max(0.001, CTRYB.tank));
        const n = d ? CTRYB.tM : CTRYB.tI;
        for (let s = 0; s < TWN; s++) { const b = s % 10, r = Math.floor(s / 10); m4.makeRotationX(0).setPosition((b - 4.5) * 0.0222, (r - 4.5) * 0.0212, 0); tMesh[d].setMatrixAt(s, m4);
          const lit = clamp01(n - s); cc.copy(TDRK).lerp(TLIT, lit); tMesh[d].setColorAt(s, cc); }
        tMesh[d].instanceMatrix.needsUpdate = true; if (tMesh[d].instanceColor) tMesh[d].instanceColor.needsUpdate = true; });
      HUD.visible = GS.hDeck + GS.hBars + GS.hTag > 0.01; if (HUD.visible) { HUD.position.copy(camera.position); HUD.quaternion.copy(camera.quaternion); HUD.translateX(-(SP.shiftX || 0) * 2 * Math.tan((SP.fov || 32) * Math.PI / 360) * 16 / 9);      // (the frame's shift taken off: these stay at the left)
        hDeck.visible = GS.hDeck > 0.01; for (let s = 0; s < 100; s++) { m4.makeScale(GS.hDeck, GS.hDeck, GS.hDeck).setPosition((s % 10) * 0.0235, -(9 - Math.floor(s / 10)) * 0.0165, 0); hDeck.setMatrixAt(s, m4); cc.copy(DIM).lerp(DC[0], clamp01(GS.hN - s)); cc.multiplyScalar(0.8); hDeck.setColorAt(s, cc); } hDeck.instanceMatrix.needsUpdate = true; if (hDeck.instanceColor) hDeck.instanceColor.needsUpdate = true;
        hBars.visible = GS.hBars > 0.01; NMO.forEach((m, k) => { const u = clamp01(GS.hBars * NMO.length - k); m4.makeScale(u > 0.01 ? 0.0058 : 0.00001, Math.max(0.0001, 0.11 * (m.usd / NMX) * u), 0.012).setPosition(k * 0.0078, 0, 0); hBars.setMatrixAt(k, m4); }); hBars.instanceMatrix.needsUpdate = true;
        hTag.visible = GS.hTag > 0.01; hTag.position.set(-0.45 + NMO.length * 0.0078 + 0.043, -0.03 + 0.16 * (1 - GS.hTag), -0.96); hTag.rotation.set(0, -0.12, 0.3 * (1 - GS.hTag)); }
      net(camera, Object.assign({}, NS, { show: GS.nodes > 0.001 ? 1 : 0, all: GS.nodes, threads: GS.threads, morph: GS.morph, lift: GS.lift, year: 2024, wash: 0, win: 0, glow: 0, vflash: 0,
        idnGlow: 0, rays: 0, ring: 0, share: 0, nk: -1, stream: 0, cells: -1, mini: 0, dust: GS.morph }));
    };
  }


  // ─────────── the relief map (ore.2, gain.3): the three nickel provinces' outlines, drawn on the ground in warm white ───────────
  // (lines of their own, laid on the kit's relief at its own heights, which the relief's material holds; the kit's glow for a
  //  highlighted province is amber, kept in this video for "no", so it is not used. Built once the heights are there)
  function buildRelief(THREE, sc) {
    const m0 = sc.children.find((c) => c.isMesh && c.material && c.material.uniforms && c.material.uniforms.provTex && c.material.uniforms.hMap);
    const Un = m0 && m0.material.uniforms, hT = Un && Un.hMap.value;
    if (!hT || !hT.image || !hT.image.data) return null;
    const data = hT.image.data, hw = hT.image.width, hh = hT.image.height, bx = Un.box.value, BW = bx.x, BS = bx.y, BE = bx.z, BN = bx.w, LON0 = (BW + BE) / 2, LAT0 = (BS + BN) / 2;
    const h2f = (h) => { const e = (h >> 10) & 31, f = h & 1023; return e === 0 ? (f / 1024) * 6.103515625e-5 : e === 31 ? 0 : Math.pow(2, e - 15) * (1 + f / 1024); };
    const hAt = (lon, lat) => { let m = 0;                     // (the highest of the nearest four: the line rides over the coast's own edge)
      for (const [dx, dy] of [[0, 0], [1, 0], [0, 1], [1, 1]]) { const x = Math.max(0, Math.min(hw - 1, Math.floor((lon - BW) / (BE - BW) * (hw - 1)) + dx)), y = Math.max(0, Math.min(hh - 1, Math.floor((BN - lat) / (BN - BS) * (hh - 1)) + dy));
        m = Math.max(m, h2f(data[y * hw + x])); } return m; };
    const segs = [];
    D.nickelProv.forEach((p) => p.rings.forEach((ring) => { for (let k = 0; k < ring.length; k++) { const a = ring[k], b = ring[(k + 1) % ring.length];
      segs.push({ a: [a[0] - LON0, -(a[1] - LAT0)], b: [b[0] - LON0, -(b[1] - LAT0)], ha: hAt(a[0], a[1]), hb: hAt(b[0], b[1]), f: k / ring.length }); } }));
    const RIBS = instSet(THREE, "rib", segs.length); RIBS.U.uMaxW.value = 0.006; RIBS.mesh.renderOrder = 8; sc.add(RIBS.mesh);
    return function () {
      const kz = Un.kz.value, k = PRV.outline, d = PRV.draw;
      RIBS.mesh.visible = k > 0.002; if (!RIBS.mesh.visible) return;
      segs.forEach((g, i) => RIBS.rib(i, [g.a[0], g.ha * kz + 0.012, g.a[1]], [g.b[0], g.hb * kz + 0.012, g.b[1]], 0.02, [1.0, 0.93, 0.8], g.f <= d ? k : 0, 0));
      RIBS.done(); RIBS.U.uFlow.value = 0; };
  }

  // ─────────── the studio: the quay, and the network high above it ───────────
  function buildStudio(THREE, sc) {
    const K = kitOf(THREE), { Mat, Basic, merge, M4, Box, Cyl, rodM, mesh, sprite } = K;
    const floor = sc.children.find((c) => c.isMesh && c.geometry && c.geometry.parameters && c.geometry.parameters.width === 200);
    const pool = sc.children.find((c) => c.isMesh && c.geometry && c.geometry.type === "CircleGeometry");
    const Q = new THREE.Group(); sc.add(Q);
    const lit = [];                                      // lights of ours: [light, intensity at 1]
    const keyL = new THREE.PointLight(0xffd6a0, 0, 12, 1.5); Q.add(keyL);
    const point = (color, x, y, z, dist, k) => { const p = new THREE.PointLight(color, 0, dist, 2); p.position.set(x, y, z); Q.add(p); lit.push([p, k]); return p; };
    // ── materials ──
    const M = {
      quay: Mat(0x2a3039, { roughness: 0.92 }), curb: Mat(0x7d8794, { roughness: 0.8 }), dark: Mat(0x161c25, { roughness: 0.8 }),
      hull: Mat(0x1a232e, { roughness: 0.55, metalness: 0.35 }), deck: Mat(0x2a333f, { roughness: 0.8 }), sheer: Mat(0x9aa6b4, { roughness: 0.5, metalness: 0.4 }),
      house: Mat(0xc9d1dc, { roughness: 0.55, metalness: 0.2 }), steel: Mat(0xaab5c2, { roughness: 0.6, metalness: 0.4 }), slate: Mat(0x5b6575, { roughness: 0.55, metalness: 0.3 }),
      tank: Mat(0xc4ccd6, { roughness: 0.45, metalness: 0.35 }), ore: Mat(0x5c4636, { roughness: 1.0 }), coal: Mat(0x141619, { roughness: 0.85, metalness: 0.1 }),
      wood: Mat(0x7a6247, { roughness: 0.9 }), log: Mat(0x6a5440, { roughness: 0.95 }), bale: Mat(0xa69a86, { roughness: 0.95 }), sack: Mat(0xcabd9f, { roughness: 1 }),
      drum: Mat(0x3a4656, { roughness: 0.5, metalness: 0.5 }), drumW: Mat(0xd6dbe2, { roughness: 0.45, metalness: 0.3 }), band: Mat(0xc4a24e, { roughness: 0.5, metalness: 0.3 }),
      coil: Mat(0xb6c0cc, { roughness: 0.3, metalness: 0.85 }), mach: Mat(0x7a8a9e, { roughness: 0.45, metalness: 0.5 }), screen: Mat(0x222b36, { roughness: 0.4, metalness: 0.3, emissive: 0x6f8fb0, emissiveIntensity: 0.55 }),
      crate: Mat(0x8a7656, { roughness: 0.9 }), glassD: Mat(0x0d141d, { roughness: 0.12, metalness: 0.75 }), rim: Mat(0x6a7584, { roughness: 0.35, metalness: 0.8 }),
      housing: Mat(0x141a23, { roughness: 0.6, metalness: 0.4 }), white: Mat(0xdfe5ec, { roughness: 0.55 }), barrier: Mat(0xe4e9ef, { roughness: 0.5 }), stripe: Mat(0x2b3440, { roughness: 0.6 }),
      sil: Basic(0x05080d), hallW: Mat(0x3e4a58, { roughness: 0.7, metalness: 0.35 }), roof: Mat(0x56606c, { roughness: 0.75 }), coin: Mat(0xd5dce6, { roughness: 0.38, metalness: 0.45 }),
      ingot: Mat(0xd3dae3, { roughness: 0.28, metalness: 0.9 }), bottle: Mat(0xe8d9a8, { roughness: 0.1, metalness: 0.1, transparent: true, opacity: 0.85, emissive: 0x6a5a30, emissiveIntensity: 0.4 }),
      ply: Mat(0xc2a57c, { roughness: 0.85 }),
      // (stage B2) MHP's real colour is green, and the owner's rule is never red or green: a muted grey olive, a material, never a signal
      paste: Mat(0x7a7a62, { roughness: 0.72, metalness: 0.05 }), npi: Mat(0x8b939c, { roughness: 0.45, metalness: 0.7 }),
      cell: Mat(0xaeb7c1, { roughness: 0.35, metalness: 0.65 }), cellTop: Mat(0xdfe4ea, { roughness: 0.3, metalness: 0.6 }),
      bag: Mat(0xe2e0d8, { roughness: 0.95 }), plate: Mat(0xc3c9cf, { roughness: 0.3, metalness: 0.85 }), matte: Mat(0x34383e, { roughness: 0.55, metalness: 0.55 }),
      coke: Mat(0x4b4e54, { roughness: 0.9, metalness: 0.15 }), sulphur: Mat(0xd9c65a, { roughness: 0.85 }), glassE: Basic(0xdfeaf6, { transparent: true, opacity: 0.7, depthWrite: false }),
      glassF: Basic(0xc9dcf0, { transparent: true, opacity: 0.09, depthWrite: false }), board: Mat(0x1b2330, { roughness: 0.8 }), safe: Mat(0x6e7886, { roughness: 0.5, metalness: 0.35 }),
      hat: Mat(0xeef0f2, { roughness: 0.5, metalness: 0.05 }),
    };
    const warmLight = Basic(0xffe8c2), blueLight = Basic(0x9fc8ff);

    // ── the quay: an apron of concrete over the water's edge, a curb, bollards, fenders, a painted lane ──
    { const ap = mesh(Box(40, QT, 15), M.quay); ap.position.set(-2, 0, -7.6); Q.add(ap);
      const cu = mesh(Box(40, 0.07, 0.22), M.curb); cu.position.set(-2, QT, -0.26); Q.add(cu);
      const bol = []; for (let x = -21; x <= 17; x += 1.9) bol.push([Cyl(0.07, 0.09, 0.16, 10), M4(x, QT, -0.45)]);
      Q.add(mesh(merge(bol), M.dark));
      const fen = []; for (let x = -21.4; x <= 17.4; x += 1.2) fen.push([Box(0.3, 0.3, 0.1), M4(x, 0.12, -0.05)]);
      Q.add(mesh(merge(fen), M.dark));
      const dash = []; for (let x = -21; x <= 17; x += 1.6) dash.push([Box(0.8, 0.012, 0.05), M4(x, QT, LANEZ + 0.62)], [Box(0.8, 0.012, 0.05), M4(x, QT, LANEZ - 0.62)]);
      Q.add(mesh(merge(dash), Mat(0x8a96a4, { roughness: 0.9 }))); }
    // ── the ships: a hull with a pointed bow and a rounded stern, its deck, a sheer line, the house at the stern with its windows,
    //    a funnel, masts with lights; the leaving ship's lights warm white, the arriving ship's blue ──
    const hullShape = (len, beam) => { const s = new THREE.Shape(), h = len / 2, b = beam / 2;
      s.moveTo(-h, 0); s.quadraticCurveTo(-h + len * 0.12, b * 1.02, -h + len * 0.2, b); s.lineTo(h - len * 0.05, b); s.quadraticCurveTo(h, b * 0.98, h, b * 0.55);
      s.lineTo(h, -b * 0.55); s.quadraticCurveTo(h, -b * 0.98, h - len * 0.05, -b); s.lineTo(-h + len * 0.2, -b); s.quadraticCurveTo(-h + len * 0.12, -b * 1.02, -h, 0); return s; };
    const hullGeo = (len, beam, hgt) => new THREE.ExtrudeGeometry(hullShape(len, beam), { depth: hgt, bevelEnabled: false, curveSegments: 10 }).rotateX(-Math.PI / 2);
    const SHIP = {};
    const buildShip = (side, light) => { const g = new THREE.Group(); Q.add(g);
      const hull = mesh(hullGeo(10.6, 3.7, DECKY), [M.deck, M.hull]); g.add(hull);
      const sh = mesh(hullGeo(10.66, 3.76, 0.07), M.sheer, { noShadow: true }); sh.position.y = DECKY - 0.12; g.add(sh);
      const boot = mesh(hullGeo(10.64, 3.74, 0.05), Mat(0x2f3a48), { noShadow: true }); boot.position.y = 0.06; g.add(boot);
      // the house at the stern (local +x), its bridge, the funnel
      const hs = mesh(merge([[Box(1.15, 1.25, 2.8), M4(3.95, DECKY)], [Box(1.3, 0.1, 3.5), M4(3.85, DECKY + 1.25)], [Box(0.9, 0.42, 2.2), M4(4.0, DECKY + 1.35)]]), M.house); g.add(hs);
      const fun = mesh(merge([[Box(0.55, 0.75, 0.7), M4(4.55, DECKY + 1.35)]]), M.slate); g.add(fun);
      const win = [];                                    // window bands on the house's faces (lit in the ship's colour)
      [DECKY + 0.42, DECKY + 0.82, DECKY + 1.53].forEach((y) => { win.push([Box(0.02, 0.1, y > DECKY + 1.4 ? 2.0 : 2.5), M4(3.37, y)]); [-1, 1].forEach((s) => win.push([Box(0.8, 0.1, 0.02), M4(3.95, y, s * 1.41)])); });
      const winMat = Basic(light === "warm" ? 0xffe6bf : 0x8fbfff, { transparent: true, opacity: 0.15 });
      const wm = new THREE.Mesh(merge(win), winMat); wm.renderOrder = 2; g.add(wm);
      // masts: at the bow and over the house; lights on them and along the rail
      g.add(mesh(merge([[Cyl(0.035, 0.04, 1.4, 8), M4(-4.6, DECKY)], [Cyl(0.03, 0.035, 0.8, 8), M4(4.1, DECKY + 1.77)]]), M.steel));
      const col = light === "warm" ? 0xffe4b8 : 0x8fc0ff, glows = [];
      [[-4.6, DECKY + 1.42, 0, 0.9], [4.1, DECKY + 2.58, 0, 0.9], [3.35, DECKY + 1.0, 1.2, 0.55], [3.35, DECKY + 1.0, -1.2, 0.55], [-3.6, DECKY + 0.15, 1.85, 0.45], [-3.6, DECKY + 0.15, -1.85, 0.45],
        [0.2, DECKY + 0.15, 1.85, 0.45], [0.2, DECKY + 0.15, -1.85, 0.45], [2.8, DECKY + 0.15, 1.85, 0.45], [2.8, DECKY + 0.15, -1.85, 0.45]].forEach(([x, y, z, s]) => { const sp = sprite(col, s); sp.position.set(x, y, z); g.add(sp); glows.push(sp); });
      const pl = new THREE.PointLight(col, 0, 9, 2); pl.position.set(1.0, DECKY + 2.2, 0); g.add(pl);
      const pl2 = new THREE.PointLight(col, 0, 7, 2); pl2.position.set(-3.0, DECKY + 1.6, 0); g.add(pl2);
      if (side === "R") g.rotation.y = Math.PI;
      SHIP[side] = { g, winMat, glows, pl, pl2 }; };
    buildShip("L", "warm"); buildShip("R", "blue");
    // mooring lines, from each ship's rail to the bollards
    const MOOR = [1, -1].map((s) => { const ln = []; [[-SHX * s - 4.3 * s, -SHX * s - 5.4 * s], [-SHX * s + 3.6 * s, -SHX * s + 4.9 * s], [-SHX * s - 1.0 * s, -SHX * s - 0.2 * s]].forEach(([x0, x1]) => ln.push(rodM([x0, DECKY, SHZ - 1.75], [x1, QT + 0.12, -0.45], 0.012)));
      const m = mesh(merge(ln), M.dark, { noShadow: true }); Q.add(m); return m; });

    // ── the decks: a hundred containers each (walls, a lid), the cargo in them, a glow when lit ──
    const DCK = {};
    // a shipping container: walls with corrugated sides (ribs), corner posts, doors with locking bars at one end, a ribbed roof
    const RIBX = Array.from({ length: 11 }, (_, k) => -0.26 + k * 0.052);
    const cont = merge([[Box(CLN, 0.025, CWD), M4()], [Box(CLN, CHT, 0.022), M4(0, 0, CWD / 2 - 0.011)], [Box(CLN, CHT, 0.022), M4(0, 0, -CWD / 2 + 0.011)],
      [Box(0.022, CHT, CWD), M4(CLN / 2 - 0.011)], [Box(0.022, CHT, CWD), M4(-CLN / 2 + 0.011)],
      ...RIBX.flatMap((x) => [[Box(0.016, CHT * 0.86, 0.01), M4(x, 0.02, CWD / 2 + 0.005)], [Box(0.016, CHT * 0.86, 0.01), M4(x, 0.02, -CWD / 2 - 0.005)]]),
      ...[[-1, -1], [-1, 1], [1, -1], [1, 1]].map(([sx, sz]) => [Box(0.03, CHT, 0.03), M4(sx * (CLN / 2 - 0.015), 0, sz * (CWD / 2 - 0.015))]),
      [Box(0.008, CHT * 0.9, 0.012), M4(CLN / 2 + 0.004, 0.012, 0)], ...[-0.075, -0.035, 0.035, 0.075].map((z) => [Box(0.01, CHT * 0.84, 0.008), M4(CLN / 2 + 0.006, 0.02, z)])]);
    const lid = merge([[new THREE.BoxGeometry(CLN, 0.024, CWD).translate(0, 0.012, 0), M4()], ...Array.from({ length: 7 }, (_, k) => [new THREE.BoxGeometry(0.014, 0.012, CWD * 0.94).translate(0, 0.03, 0), M4(-0.24 + k * 0.08)])]);
    const glowBox = new THREE.BoxGeometry(CLN + 0.03, CHT + 0.03, CWD + 0.03).translate(0, CHT / 2, 0);
    const CARGO = {
      [CG.rubber]: [merge([[Box(0.27, 0.13, 0.12), M4(-0.14, 0.025, -0.06)], [Box(0.27, 0.13, 0.12), M4(0.14, 0.025, -0.06)], [Box(0.27, 0.13, 0.12), M4(-0.14, 0.025, 0.065)], [Box(0.27, 0.13, 0.12), M4(0.14, 0.025, 0.065)],
        [Box(0.27, 0.12, 0.12), M4(-0.07, 0.155, 0)], [Box(0.27, 0.12, 0.12), M4(0.2, 0.155, 0)]]), M.bale],
      [CG.drums]: [merge([-0.2, 0, 0.2].flatMap((x) => [[Cyl(0.06, 0.06, 0.25, 12), M4(x, 0.025, -0.065)], [Cyl(0.06, 0.06, 0.25, 12), M4(x, 0.025, 0.065)]])), M.drum],
      [CG.sacks]: [merge([-0.18, 0, 0.18].flatMap((x) => [[new THREE.SphereGeometry(0.1, 10, 8), M4(x, 0.1, -0.05, 0, 0, 0, 0.9, 0.55, 0.62)], [new THREE.SphereGeometry(0.1, 10, 8), M4(x + 0.05, 0.19, 0.04, 0, 0, 0, 0.85, 0.5, 0.6)]])), M.sack],
      [CG.ore]: [merge([[-0.2, 0.08, -0.05], [-0.05, 0.1, 0.06], [0.1, 0.09, -0.04], [0.22, 0.07, 0.05], [0.02, 0.17, 0], [-0.13, 0.15, 0.03]].map(([x, y, z], k) => [new THREE.DodecahedronGeometry(0.075 + 0.01 * (k % 3), 0), M4(x, y, z, k, k * 0.7, 0)])), M.ore],
      [CG.crates]: [merge([[Box(0.27, 0.2, 0.22), M4(-0.14, 0.025)], [Box(0.27, 0.2, 0.22), M4(0.15, 0.025)], [Box(0.27, 0.012, 0.23), M4(-0.14, 0.12)], [Box(0.27, 0.012, 0.23), M4(0.15, 0.12)]]), M.crate],
      [CG.coal]: [merge([[new THREE.ConeGeometry(0.2, 0.22, 14).translate(0, 0.11, 0), M4(-0.12, 0.025, 0, 0, 0, 0, 1.2, 1, 0.65)], [new THREE.ConeGeometry(0.17, 0.2, 14).translate(0, 0.1, 0), M4(0.15, 0.025, 0, 0, 0, 0, 1.1, 1, 0.62)]]), M.coal],
      [CG.palm]: [merge([-0.2, 0, 0.2].flatMap((x) => [[Cyl(0.06, 0.06, 0.25, 12), M4(x, 0.025, -0.065)], [Cyl(0.06, 0.06, 0.25, 12), M4(x, 0.025, 0.065)]])), M.drumW],
      [CG.coils]: [merge([[new THREE.TorusGeometry(0.085, 0.045, 10, 18), M4(-0.13, 0.135, 0, 0, Math.PI / 2, 0)], [new THREE.TorusGeometry(0.085, 0.045, 10, 18), M4(0.13, 0.135, 0, 0, Math.PI / 2, 0)]]), M.coil],
      [CG.tanks]: [merge([[new THREE.CylinderGeometry(0.11, 0.11, 0.5, 16), M4(0, 0.14, 0, 0, 0, Math.PI / 2)], [Box(0.02, 0.25, 0.25), M4(-0.28, 0.02)], [Box(0.02, 0.25, 0.25), M4(0.28, 0.02)]]), M.tank],
      [CG.machines]: [merge([[Box(0.3, 0.16, 0.2), M4(-0.08, 0.025)], [new THREE.CylinderGeometry(0.06, 0.06, 0.16, 12), M4(0.17, 0.11, 0, 0, 0, Math.PI / 2)], [Box(0.08, 0.06, 0.12), M4(-0.08, 0.185)]]), M.mach],
      [CG.screens]: [merge([[Box(0.26, 0.17, 0.035), M4(-0.13, 0.025, -0.05)], [Box(0.26, 0.17, 0.035), M4(0.13, 0.025, -0.05)], [Box(0.26, 0.17, 0.035), M4(-0.13, 0.025, 0.06)], [Box(0.26, 0.17, 0.035), M4(0.13, 0.025, 0.06)]]), M.screen],
      // (stage B2) battery cells upright in a tray; nickel products (pig iron ingots, stacked)
      [CG.cells]: [merge([[Box(0.56, 0.03, 0.22), M4(0, 0.025)], ...[-0.21, -0.07, 0.07, 0.21].flatMap((x) => [[Cyl(0.045, 0.045, 0.17, 12), M4(x, 0.055, -0.055)], [Cyl(0.045, 0.045, 0.17, 12), M4(x, 0.055, 0.055)]])]), M.cell],
      [CG.nickel]: [merge([[-0.15, 0.025], [0.15, 0.025], [0, 0.1]].map(([x, y]) => [new THREE.CylinderGeometry(0.09, 0.13, 0.08, 4, 1).rotateY(Math.PI / 4).scale(1.6, 1, 0.7).translate(0, 0.04, 0), M4(x, y)])), M.npi],
    };
    const CARGO_BAND = merge([-0.2, 0, 0.2].flatMap((x) => [[Cyl(0.0615, 0.0615, 0.03, 12), M4(x, 0.13, -0.065)], [Cyl(0.0615, 0.0615, 0.03, 12), M4(x, 0.13, 0.065)]]));
    const mkDeck = (side) => { const body = new THREE.InstancedMesh(cont, Mat(0xffffff, { roughness: 0.6, metalness: 0.25 }), 100); body.castShadow = body.receiveShadow = true;
      const top = new THREE.InstancedMesh(lid, Mat(0xffffff, { roughness: 0.6, metalness: 0.25 }), 100); top.castShadow = true;
      const glow = new THREE.InstancedMesh(glowBox, Basic(0xffffff, { transparent: true, opacity: 0.5, depthWrite: false, blending: THREE.AdditiveBlending }), 100); glow.renderOrder = 3;
      const cargo = {}; Object.entries(CARGO).forEach(([k, [g, m]]) => { const im = new THREE.InstancedMesh(g, m, 100); im.castShadow = true; cargo[k] = im; Q.add(im); });
      const band = new THREE.InstancedMesh(CARGO_BAND, M.band, 100); Q.add(band);
      [body, top, glow].forEach((m) => { m.frustumCulled = false; Q.add(m); }); Object.values(cargo).forEach((m) => (m.frustumCulled = false)); band.frustumCulled = false;
      DCK[side] = { body, top, glow, cargo, band }; };
    mkDeck("L"); mkDeck("R");
    const DIMC = new THREE.Color(0x4a5464), DARKC = new THREE.Color(0x262d38), LITC = { L: new THREE.Color(0xd9c6a2), R: new THREE.Color(0x6f9fd8) }, GLC = { L: new THREE.Color(1.0, 0.86, 0.6), R: new THREE.Color(0.35, 0.6, 1.0) };
    // an open container's tray in its cargo's own tone (so a block of one cargo reads apart from the next without its label)
    const CTINT = { [CG.rubber]: 0xc2ab84, [CG.drums]: 0x3f4b5b, [CG.sacks]: 0xdccca8, [CG.ore]: 0x7e5a44, [CG.crates]: 0xa88c62, [CG.coal]: 0x2a2d31, [CG.palm]: 0xe8e4da,
      [CG.coils]: 0xa9b4c0, [CG.tanks]: 0xc4ccd6, [CG.machines]: 0x6d7e94, [CG.screens]: 0x2c3846, [CG.cells]: 0xb8c2cc, [CG.nickel]: 0x8f98a2 };
    const CTC = Object.fromEntries(Object.entries(CTINT).map(([k, v]) => [k, new THREE.Color(v)]));
    const m4 = new THREE.Matrix4(), qI = new THREE.Quaternion(), v3 = new THREE.Vector3(), s3 = new THREE.Vector3(), cc = new THREE.Color();
    const SHADE = Array.from({ length: 100 }, (_, s) => 1 + 0.06 * Math.sin(s * 12.9898 + (s % 7) * 4.1414));
    const slotState = (side) => { const out = []; for (let s = 0; s < 100; s++) out.push({ cargo: 0, tone: 0, open: 0, vis: 1, lift: 0, pop: 0, dark: 0 });
      DK[side].layers.forEach((Lr) => { if (Lr.k <= 0) return; const n = Lr.to - Lr.from;
        for (let s = Lr.from; s < Lr.to; s++) { const j = Lr.rev ? Lr.to - 1 - s : s - Lr.from, kk = clamp01(Lr.k * n - j); if (kk <= 0) continue; const o = out[s];
          if (Lr.tone != null) o.tone = lerp(o.tone, Lr.tone, kk); if (Lr.open != null) o.open = lerp(o.open, Lr.open, kk); if (Lr.vis != null) o.vis = lerp(o.vis, Lr.vis, kk);
          if (Lr.lift != null) o.lift = lerp(o.lift, Lr.lift, kk); if (Lr.dark != null) o.dark = lerp(o.dark, Lr.dark, kk);
          if (Lr.cargo != null && kk > 0.5) o.cargo = Lr.cargo; if (Lr.pop) o.pop = Math.max(o.pop, Math.sin(Math.PI * kk)); } });
      return out; };
    const drawDeck = (side) => { const d = DCK[side], st = slotState(side);
      const counts = {}; Object.keys(d.cargo).forEach((k) => (counts[k] = 0));
      const bandZ = (s) => -(Math.floor(s / 25) - 1.5) * 0.13 * DK[side].gap;
      for (let s = 0; s < 100; s++) { const o = st[s], [x00, y, z0] = slotW(side, s), x = x00 + (side === "L" ? QS.shipL.x : QS.shipR.x), z = z0 + bandZ(s), sc2 = o.vis * (1 + 0.06 * o.pop), ly = y + o.lift * 3.2;
        const lo = o.open, wall = 1 - 0.74 * lo;                 // (open: the walls fold down to a low tray, so the cargo shows)
        m4.compose(v3.set(x, ly, z), qI, s3.set(sc2, sc2 * wall, sc2)); d.body.setMatrixAt(s, m4);
        cc.copy(DIMC).lerp(DARKC, o.dark).lerp(LITC[side], o.tone); if (lo > 0 && CTC[o.cargo]) cc.lerp(CTC[o.cargo], 0.6 * lo); cc.multiplyScalar(SHADE[s]); d.body.setColorAt(s, cc); d.top.setColorAt(s, cc);
        m4.compose(v3.set(x + lo * 0.0, ly + CHT + lo * 0.3, z), qI, s3.set(sc2 * (1 - lo), sc2 * (1 - lo), sc2 * (1 - lo))); d.top.setMatrixAt(s, m4);
        m4.compose(v3.set(x, ly, z), qI, s3.set(sc2, sc2 * wall, sc2)); d.glow.setMatrixAt(s, m4); cc.copy(GLC[side]).multiplyScalar(0.11 * o.tone * o.vis); d.glow.setColorAt(s, cc);
        Object.keys(d.cargo).forEach((k) => { const show = +k === o.cargo ? clamp01(o.open * 1.6 - 0.2) * o.vis * 1.12 : 0;
          m4.compose(v3.set(x, ly, z), qI, s3.set(show, show, show)); d.cargo[k].setMatrixAt(s, m4); });
        const bs = o.cargo === CG.palm ? clamp01(o.open * 1.6 - 0.2) * o.vis * 1.12 : 0; m4.compose(v3.set(x, ly, z), qI, s3.set(bs, bs, bs)); d.band.setMatrixAt(s, m4); }
      [d.body, d.top, d.glow, d.band, ...Object.values(d.cargo)].forEach((m) => { m.instanceMatrix.needsUpdate = true; if (m.instanceColor) m.instanceColor.needsUpdate = true; }); };

    // ── the cranes: two portal legs on the quay, the boom over the ship, a trolley, cables, the spreader and what it carries ──
    const CR = {};
    const buildCrane = (side) => { const cx = CRX[side], g = new THREE.Group(); Q.add(g); const H = QT + 5.3, parts = [], legP = [];
      [-1.2, 1.2].forEach((dx) => { [-0.75, -4.35].forEach((z) => legP.push([Box(0.2, 5.3, 0.2), M4(cx + dx, QT, z)]));
        legP.push([Box(0.18, 0.22, 3.8), M4(cx + dx, H - 0.2, -2.55)], [Box(0.16, 0.18, 3.8), M4(cx + dx, QT + 1.6, -2.55)]);
        legP.push(rodM([cx + dx, QT + 1.7, -0.85], [cx + dx, H - 0.25, -4.25], 0.05), rodM([cx + dx, QT + 1.7, -4.25], [cx + dx, H - 0.25, -0.85], 0.05)); });
      [-0.75, -4.35].forEach((z) => legP.push([Box(2.6, 0.22, 0.2), M4(cx, H - 0.22, z)]));
      [-0.55, 0.55].forEach((dx) => parts.push([Box(0.16, 0.36, 11.8), M4(cx + dx, H, -0.5)]));
      parts.push([Box(1.6, 0.75, 1.5), M4(cx, H + 0.36, -5.4)], [Box(0.18, 2.1, 0.18), M4(cx - 0.55, H + 0.36, -2.6)], [Box(0.18, 2.1, 0.18), M4(cx + 0.55, H + 0.36, -2.6)]);
      parts.push(rodM([cx - 0.55, H + 2.4, -2.6], [cx - 0.55, H + 0.3, 5.2], 0.035), rodM([cx + 0.55, H + 2.4, -2.6], [cx + 0.55, H + 0.3, 5.2], 0.035),
        rodM([cx - 0.55, H + 2.4, -2.6], [cx - 0.55, H + 0.3, -6.2], 0.035), rodM([cx + 0.55, H + 2.4, -2.6], [cx + 0.55, H + 0.3, -6.2], 0.035));
      const frame = mesh(merge(parts), M.steel); g.add(frame); const legs = mesh(merge(legP), M.steel); g.add(legs);
      const trolley = mesh(merge([[Box(1.4, 0.3, 0.95), M4(0, -0.3)], [Box(0.5, 0.35, 0.6), M4(0.2, -0.65)]]), M.slate); g.add(trolley);
      const cab = new THREE.Mesh(new THREE.BoxGeometry(0.46, 0.2, 0.02), Basic(0x6d7e92)); cab.position.set(0.2, -0.48, 0.31); trolley.add(cab);
      const cables = new THREE.Mesh(merge([[-0.25, -0.1], [0.25, -0.1], [-0.25, 0.1], [0.25, 0.1]].map(([x, z]) => [Box(0.012, 1, 0.012), M4(x, 0, z)])), M.dark); g.add(cables);
      const spreader = mesh(merge([[Box(0.7, 0.07, 0.3), M4()], [Box(0.06, 0.1, 0.06), M4(-0.3, -0.03, 0.12)], [Box(0.06, 0.1, 0.06), M4(0.3, -0.03, -0.12)]]), M.slate); g.add(spreader);
      const box2 = mesh(cont, Mat(0xffffff, { roughness: 0.6, metalness: 0.25 })); g.add(box2);
      const box2lid = mesh(lid, box2.material); g.add(box2lid);
      const fl = [sprite(0xffe6c0, 0.2), sprite(0xffe6c0, 0.2)]; fl.forEach((s, k) => { s.position.set(cx + (k ? 0.5 : -0.5), H - 0.25, 1.6); g.add(s); });
      const lamp = new THREE.PointLight(0xffe2b8, 0, 9, 2); lamp.position.set(cx, H - 0.5, 1.6); Q.add(lamp);
      CR[side] = { g, cx, H, frame, legs, trolley, cables, spreader, box2, box2lid, fl, lamp }; };
    buildCrane("L"); buildCrane("R");
    // ── trucks: a tractor (its windows dark: nobody at the wheel), a chassis, a container on it; headlights ──
    const TRK = QS.trucks.map((T2, k) => { const g = new THREE.Group(); Q.add(g);
      g.add(mesh(merge([[Box(0.42, 0.34, 0.4), M4(0.5, 0.08)], [Box(1.2, 0.07, 0.36), M4(-0.18, 0.12)]]), M.slate));
      g.add(mesh(merge([[0.55, 0.19], [0.55, -0.19], [-0.25, 0.19], [-0.25, -0.19], [-0.6, 0.19], [-0.6, -0.19]].map(([x, z]) => [new THREE.CylinderGeometry(0.075, 0.075, 0.06, 12).rotateX(Math.PI / 2), M4(x, 0.075, z)])), M.dark));
      const c = mesh(cont, Mat(0xffffff, { roughness: 0.6, metalness: 0.25 })); c.position.set(-0.18, 0.19, 0); g.add(c);
      const cl = mesh(lid, c.material); cl.position.set(-0.18, 0.19 + CHT, 0); g.add(cl);
      const hl = [sprite(0xfff0d8, 0.35), sprite(0xfff0d8, 0.35)]; hl.forEach((s, j) => { s.position.set(0.73, 0.22, j ? 0.13 : -0.13); g.add(s); });
      return { g, c, cl, hl }; });

    // ── the signal mast between the berths: a lattice tower, five lamps facing the water. Each lamp: a dark housing, a soft metal rim,
    //    a smoky glass lens; unlit, a faint warm-grey glow behind the housing (a lamp waiting); lit, the lens teal (yes) with its glow;
    //    the frosted ring (ore count uncertain) a pale ring round it with a soft white halo behind. Never red, never green ──
    const LAMPY = [5.55, 4.7, 3.85, 3.0, 2.15].map((y) => QT + y), LZ = MAST[2] + 0.42;
    { const parts = [], h = 6.3, w = 0.2;
      [[-w, -w], [w, -w], [-w, w], [w, w]].forEach(([x, z]) => parts.push([Box(0.05, h, 0.05), M4(MAST[0] + x, QT, MAST[2] + z)]));
      for (let y = 0.4; y < h; y += 0.55) parts.push([Box(0.45, 0.035, 0.035), M4(MAST[0], QT + y, MAST[2] - w)], [Box(0.45, 0.035, 0.035), M4(MAST[0], QT + y, MAST[2] + w)],
        [Box(0.035, 0.035, 0.45), M4(MAST[0] - w, QT + y, MAST[2])], [Box(0.035, 0.035, 0.45), M4(MAST[0] + w, QT + y, MAST[2])]);
      for (let y = 0.4; y < h - 0.6; y += 0.55) parts.push(rodM([MAST[0] - w, QT + y, MAST[2] + w], [MAST[0] + w, QT + y + 0.55, MAST[2] + w], 0.012), rodM([MAST[0] - w, QT + y, MAST[2] - w], [MAST[0] + w, QT + y + 0.55, MAST[2] - w], 0.012));
      parts.push([Box(0.7, 0.08, 0.7), M4(MAST[0], QT + h, MAST[2])], [Box(0.9, 0.12, 0.9), M4(MAST[0], QT, MAST[2])]);
      LAMPY.forEach((y) => parts.push([Box(0.12, 0.06, 0.3), M4(MAST[0], y - 0.03, MAST[2] + 0.2)]));
      Q.add(mesh(merge(parts), M.steel)); }
    const LAMPS = LAMPY.map((y, i) => { const g = new THREE.Group(); g.position.set(MAST[0], y, LZ); Q.add(g);
      const hs = mesh(new THREE.CylinderGeometry(0.33, 0.36, 0.34, 32).rotateX(Math.PI / 2), M.housing); hs.position.z = -0.02; g.add(hs);
      const hood = mesh(new THREE.CylinderGeometry(0.37, 0.37, 0.22, 32, 1, true, -Math.PI / 2, Math.PI).rotateX(-Math.PI / 2), M.housing); hood.position.set(0, 0.0, 0.2); g.add(hood);
      const rim = mesh(new THREE.TorusGeometry(0.3, 0.035, 12, 40), M.rim); rim.position.z = 0.16; g.add(rim);
      const glass = new THREE.Mesh(new THREE.CircleGeometry(0.285, 40), M.glassD); glass.position.z = 0.155; g.add(glass);
      const lens = new THREE.Mesh(new THREE.CircleGeometry(0.285, 40), Basic(0x35c6e0, { transparent: true, opacity: 0, depthWrite: false })); lens.position.z = 0.158; lens.renderOrder = 4;
      lens.material.color.setRGB(0.22, 0.78, 0.9); g.add(lens);   // (the lens shows its teal; no white-out)
      const warm = sprite(0xd9cdb8, 1.7); warm.position.z = -0.3; g.add(warm);
      const wl = new THREE.Mesh(new THREE.CircleGeometry(0.285, 40), Basic(0xd9cdb8, { transparent: true, opacity: 0, depthWrite: false, blending: THREE.AdditiveBlending })); wl.position.z = 0.157; wl.renderOrder = 3; g.add(wl);
      const hi = new THREE.Mesh(new THREE.CircleGeometry(0.075, 20), Basic(0xffffff, { transparent: true, opacity: 0.3, depthWrite: false, blending: THREE.AdditiveBlending })); hi.position.set(-0.1, 0.11, 0.16); hi.scale.set(1.0, 0.55, 1); hi.rotation.z = 0.6; hi.renderOrder = 5; g.add(hi);
      const tg = sprite(0x35c6e0, 2.6); tg.position.z = 0.35; g.add(tg);
      const pt = sprite(0xdfe6ee, 3.0); pt.position.z = 0.5; g.add(pt);
      const fr = new THREE.Mesh(new THREE.TorusGeometry(0.48, 0.05, 10, 48), Basic(0xeef3f8, { transparent: true, opacity: 0, depthWrite: false })); fr.position.z = 0.18; fr.renderOrder = 5; g.add(fr);
      const fh = sprite(0xe6eef6, 2.4); fh.position.z = -0.4; g.add(fh);
      // (lit white: an answer that is not a yes or a no, ore.6's "mostly more nickel"; and a lamp's flicker before its answer)
      const lw = new THREE.Mesh(new THREE.CircleGeometry(0.285, 40), Basic(0xf6f2ea, { transparent: true, opacity: 0, depthWrite: false })); lw.position.z = 0.159; lw.renderOrder = 4; g.add(lw);
      const tw = sprite(0xf2eee6, 2.0); tw.position.z = 0.35; g.add(tw);
      return { g, lens, warm, wl, tg, pt, fr, fh, lw, tw }; });

    // ── the yard: the ore heap and its loader, the smelter (hall, kiln, furnace, stack), the still, the tank farm, the warehouse ──
    { const g = new THREE.ConeGeometry(2.3, 1.55, 48, 8), p = g.attributes.position; let s = 11 >>> 0; const r = () => ((s = (s * 1664525 + 1013904223) >>> 0) / 4294967296);
      for (let i = 0; i < p.count; i++) { const y = p.getY(i); if (y > -0.77 && y < 0.77) { const f = 1 + (r() - 0.5) * 0.12; p.setX(i, p.getX(i) * f); p.setZ(i, p.getZ(i) * f); p.setY(i, y + (r() - 0.5) * 0.05); } }
      g.translate(0, 0.775, 0); g.computeVertexNormals(); const h = mesh(g, M.ore); h.position.set(...HEAP); h.scale.set(1, 1, 0.8); Q.add(h); }
    // the loader: an inclined belt from the heap to the leaving berth, on legs; a second belt to the furnace (hook.5, hook.8)
    const belt = (a, b, w) => { const A = new THREE.Vector3(...a), B = new THREE.Vector3(...b), d = B.clone().sub(A), L = d.length();
      const g = new THREE.Group(); g.position.copy(A); g.lookAt(B); Q.add(g);
      const frame = mesh(merge([[new THREE.BoxGeometry(w, 0.12, L).translate(0, 0, L / 2), M4()], [new THREE.BoxGeometry(0.04, 0.2, L).translate(0, 0, L / 2), M4(w / 2, 0.05)], [new THREE.BoxGeometry(0.04, 0.2, L).translate(0, 0, L / 2), M4(-w / 2, 0.05)]]), M.steel); g.add(frame);
      const legs = []; for (let k = 1; k <= Math.floor(L / 1.6); k++) { const P = A.clone().lerp(B, k / (Math.floor(L / 1.6) + 1)); legs.push([Box(0.08, P.y - QT, 0.08), M4(P.x, QT, P.z)]); }
      const lm = legs.length ? mesh(merge(legs), M.steel) : null; if (lm) Q.add(lm);
      return { g, A, B, L, lm }; };
    const LOADER = belt([HEAP[0] + 0.3, QT + 0.9, HEAP[2] + 1.6], [HEAP[0] + 0.6, QT + 3.1, -0.6], 0.42);
    const TOFURN = belt([HEAP[0] + 1.7, QT + 0.7, HEAP[2] - 0.3], [FURN[0] - 0.9, QT + 1.5, FURN[2] - 0.1], 0.36);
    TOFURN.g.visible = false;
    const lumps = new THREE.InstancedMesh(new THREE.DodecahedronGeometry(0.09, 0), M.ore, 48); lumps.castShadow = true; lumps.frustumCulled = false; Q.add(lumps);
    // the barrier across the loader's foot: a post and a boom striped white and dark grey (never red), raised or dropped
    const BAR = new THREE.Group(); BAR.position.set(HEAP[0] + 0.85, QT, HEAP[2] + 2.5); Q.add(BAR);
    BAR.add(mesh(merge([[Box(0.16, 1.45, 0.16), M4()], [Box(0.3, 0.12, 0.3), M4()]]), M.slate));
    const boom = new THREE.Group(); boom.position.set(0, 1.35, 0); BAR.add(boom);
    for (let k = 0; k < 6; k++) { const b = mesh(new THREE.BoxGeometry(0.34, 0.1, 0.1).translate(-0.17 - k * 0.34, 0, 0), k % 2 ? M.stripe : M.barrier); boom.add(b); }
    // the smelter
    { const parts = [[Box(4.4, 2.1, 2.5), M4(SMELT[0], QT, SMELT[2])]], roof = [[new THREE.CylinderGeometry(1.3, 1.3, 4.4, 3, 1).rotateZ(Math.PI / 2).rotateX(Math.PI / 6).scale(1, 0.42, 1), M4(SMELT[0], QT + 2.1 + 0.27, SMELT[2])]];
      Q.add(mesh(merge(parts), M.hallW)); Q.add(mesh(merge(roof), M.roof));
      const rib = []; for (let x = -2.0; x <= 2.0; x += 0.25) rib.push([Box(0.03, 2.0, 0.03), M4(SMELT[0] + x, QT, SMELT[2] + 1.26)]); Q.add(mesh(merge(rib), M.slate));
      Q.add(mesh(merge([[new THREE.CylinderGeometry(0.34, 0.34, 3.2, 20).rotateZ(Math.PI / 2), M4(SMELT[0] - 0.2, QT + 0.95, SMELT[2] + 2.05)], [Box(0.3, 0.6, 0.5), M4(SMELT[0] - 1.2, QT, SMELT[2] + 2.05)],
        [Box(0.3, 0.6, 0.5), M4(SMELT[0] + 0.8, QT, SMELT[2] + 2.05)]]), M.dark));
      Q.add(mesh(merge([[Cyl(0.28, 0.32, 6.4, 20), M4(...STACK)], [Cyl(0.3, 0.3, 0.16, 20), M4(STACK[0], QT + 5.0, STACK[2])], [Cyl(0.3, 0.3, 0.16, 20), M4(STACK[0], QT + 5.6, STACK[2])]]), M.white));
      Q.add(mesh(merge([[Cyl(0.82, 0.9, 1.25, 28), M4(...FURN)], [Cyl(0.35, 0.4, 0.9, 16), M4(FURN[0] + 0.45, QT + 1.25, FURN[2] - 0.3)]]), M.slate)); }
    const molten = new THREE.Mesh(new THREE.CircleGeometry(0.7, 28).rotateX(-Math.PI / 2), Basic(0xffffff)); molten.position.set(FURN[0], QT + 1.26, FURN[2]); Q.add(molten);
    const fglow = sprite(0xffd9a0, 3.2); fglow.position.set(FURN[0], QT + 1.7, FURN[2]); Q.add(fglow);
    const fLight = point(0xffd6a0, FURN[0], QT + 2.2, FURN[2] + 0.6, 10, 1);
    const ingots = new THREE.InstancedMesh(merge([[new THREE.CylinderGeometry(0.1, 0.14, 0.09, 4, 1).rotateY(Math.PI / 4).scale(1.6, 1, 0.7).translate(0, 0.045, 0), M4()]]), M.ingot, 12);
    ingots.castShadow = true; ingots.frustumCulled = false; Q.add(ingots);
    // the still (crude palm oil into cooking oil): a column with its platforms, a dark drum that tips, clear bottles out
    Q.add(mesh(merge([[Cyl(0.26, 0.3, 2.4, 18), M4(...STILL)], [Cyl(0.42, 0.42, 0.05, 18), M4(STILL[0], QT + 0.9, STILL[2])], [Cyl(0.42, 0.42, 0.05, 18), M4(STILL[0], QT + 1.7, STILL[2])],
      [Box(0.9, 0.5, 0.6), M4(STILL[0] + 0.8, QT, STILL[2])]]), M.steel));
    const sdrum = new THREE.Group(); sdrum.position.set(STILL[0] - 0.85, QT + 0.75, STILL[2] + 0.05); Q.add(sdrum);
    sdrum.add(mesh(merge([[Cyl(0.16, 0.16, 0.42, 16), M4()]]), Mat(0x2a221a, { roughness: 0.5, metalness: 0.4 })));
    Q.add(mesh(merge([[Box(0.4, 0.75, 0.4), M4(STILL[0] - 0.85, QT, STILL[2] + 0.05)]]), M.slate));                                  // the drum's stand
    Q.add(mesh(new THREE.CylinderGeometry(0.14, 0.035, 0.2, 16, 1, true).translate(0, -0.1, 0), M.steel).translateX(STILL[0] - 0.33).translateY(QT + 0.47).translateZ(STILL[2] + 0.05)); // the funnel
    const pourS = mesh(new THREE.CylinderGeometry(0.02, 0.016, 1, 8).translate(0, -0.5, 0), Mat(0x1c150e, { roughness: 0.2, metalness: 0.2 }), { noShadow: true }); Q.add(pourS);
    const bottles = new THREE.InstancedMesh(merge([[Cyl(0.05, 0.05, 0.16, 10), M4()], [Cyl(0.02, 0.03, 0.06, 8), M4(0, 0.16)]]), M.bottle, 8); bottles.frustumCulled = false; Q.add(bottles);
    // the tank farm, the warehouse, pipes
    { const tk = [], pp = []; [[0, 0], [2.1, 0], [4.2, 0], [0, -2.3], [2.1, -2.3], [4.2, -2.3]].forEach(([dx, dz]) => { tk.push([Cyl(0.85, 0.85, 1.5, 28), M4(TANKS[0] + dx, QT, TANKS[2] + dz)]); pp.push([Cyl(0.87, 0.87, 0.06, 28), M4(TANKS[0] + dx, QT + 1.5, TANKS[2] + dz)]); });
      Q.add(mesh(merge(tk), M.tank)); Q.add(mesh(merge(pp), M.slate));
      Q.add(mesh(merge([[Box(5.2, 0.08, 0.08), M4(TANKS[0] + 2.1, QT + 0.3, TANKS[2] + 1.0)], [Box(0.08, 0.08, 3.6), M4(TANKS[0] - 1.1, QT + 0.3, TANKS[2] - 0.8)]]), M.steel));
      Q.add(mesh(merge([[Box(4.8, 1.7, 3.4), M4(...WARE)]]), M.hallW));
      Q.add(mesh(merge([[new THREE.CylinderGeometry(1.0, 1.0, 4.8, 3, 1).rotateZ(Math.PI / 2).rotateX(Math.PI / 6).scale(1, 0.5, 1.75), M4(WARE[0], QT + 1.7 + 0.25, WARE[2])]]), M.roof)); }
    const wdoor = new THREE.Mesh(new THREE.PlaneGeometry(1.0, 0.9), Basic(0xffe2b0)); wdoor.position.set(WARE[0] - 1.0, QT + 0.45, WARE[2] + 1.71); Q.add(wdoor);
    // the clock tower: a slim tower, a lit face toward the water (the year stands on it)
    const CLKM = (mesh(merge([[Box(0.4, CLKF - 0.3, 0.4), M4(...CLK)], [Box(0.72, 0.6, 0.5), M4(CLK[0], CLK[1] + CLKF - 0.3, CLK[2])],
      [new THREE.ConeGeometry(0.5, 0.42, 4).rotateY(Math.PI / 4).scale(1, 1, 0.7).translate(0, 0.21, 0), M4(CLK[0], CLK[1] + CLKF + 0.3, CLK[2])]]), M.slate)); Q.add(CLKM);
    const cface = new THREE.Mesh(new THREE.PlaneGeometry(0.62, 0.5), Basic(0xfff0d6, { transparent: true, opacity: 0.2 })); cface.position.set(CLK[0], CLK[1] + CLKF, CLK[2] + 0.255); Q.add(cface);
    // quay floodlights on poles: warm pools on the apron
    // (each pool's light stands off its pole, toward the water: a light against the pole blasted it and anything near into a flare)
    const POLES = [[-21, -0.9], [-14.8, -6.4], [17.2, -6.2], [16.5, -0.9]].map(([x, z]) => { const pm = (mesh(merge([[Cyl(0.05, 0.06, 4.4, 8), M4(x, QT, z)], [Box(0.5, 0.12, 0.3), M4(x, QT + 4.4, z)]]), M.steel)); Q.add(pm);
      const s = sprite(0xffe2b8, 0.5); s.position.set(x, QT + 4.34, z); s.material.opacity = 0.45; Q.add(s); return { pm, s, p: point(0xffdcae, x, QT + 3.3, z + 1.5, 13, 24) }; });

    // ── the history's pieces: the log ramp and its old ship, the barrier, the plywood mill and its presses, sheets; two trays of
    //    coins; the factory sheds and their belts; the older ships passing; the oil drum with its price tag ──
    const LOG = new THREE.Group(); Q.add(LOG);
    { const A = new THREE.Vector3(RAMPX, QT + 0.85, -6.2), B = new THREE.Vector3(RAMPX, 0.12, 0.8), g = new THREE.Group(); g.position.copy(A); g.lookAt(B); LOG.add(g);
      const L = A.distanceTo(B); g.add(mesh(merge([[new THREE.BoxGeometry(1.6, 0.1, L).translate(0, -0.05, L / 2), M4()], [new THREE.BoxGeometry(0.08, 0.22, L).translate(0, 0.06, L / 2), M4(0.82)], [new THREE.BoxGeometry(0.08, 0.22, L).translate(0, 0.06, L / 2), M4(-0.82)]]), M.wood));
      LOG.add(mesh(merge([[Box(1.8, 0.85, 1.4), M4(RAMPX, QT, -7.0)]]), M.wood)); }
    const logs = new THREE.InstancedMesh(new THREE.CylinderGeometry(0.11, 0.11, 1.4, 10).rotateZ(Math.PI / 2), M.log, 16); logs.castShadow = true; logs.frustumCulled = false; LOG.add(logs);
    const logPile = mesh(merge(Array.from({ length: 9 }, (_, k) => [new THREE.CylinderGeometry(0.11, 0.11, 1.4, 10).rotateZ(Math.PI / 2), M4(RAMPX, QT + 0.97 + Math.floor(k / 4) * 0.19, -7.4 + (k % 4) * 0.24 + Math.floor(k / 4) * 0.12)])), M.log); LOG.add(logPile);
    const oldShip = new THREE.Group(); oldShip.position.set(RAMPX - 0.4, 0, 3.0); oldShip.rotation.y = Math.PI / 2; LOG.add(oldShip);
    oldShip.add(mesh(hullGeo(5.2, 1.7, 0.6), [M.wood, Mat(0x3a3127, { roughness: 0.8 })])); oldShip.add(mesh(merge([[Box(0.8, 0.7, 1.2), M4(1.6, 0.6)], [Cyl(0.03, 0.03, 2.2, 6), M4(-1.2, 0.6)]]), M.wood));
    const shipLogs = mesh(merge(Array.from({ length: 8 }, (_, k) => [new THREE.CylinderGeometry(0.1, 0.1, 1.3, 10).rotateX(Math.PI / 2), M4(-1.0 + (k % 4) * 0.28, 0.7 + Math.floor(k / 4) * 0.2, 0)])), M.log); oldShip.add(shipLogs);
    const LBAR = new THREE.Group(); LBAR.position.set(RAMPX - 1.25, QT, -2.6); LOG.add(LBAR);
    LBAR.add(mesh(merge([[Box(0.16, 1.0, 0.16), M4()], [Box(0.3, 0.12, 0.3), M4()]]), M.slate));
    const lboom = new THREE.Group(); lboom.position.set(0, 0.9, 0); LBAR.add(lboom);
    for (let k = 0; k < 8; k++) lboom.add(mesh(new THREE.BoxGeometry(0.34, 0.1, 0.1).translate(0.17 + k * 0.34, 0, 0), k % 2 ? M.stripe : M.barrier));
    // the plywood mill: its shed, eight presses (one at first), sheets stacking
    const MILLG = new THREE.Group(); Q.add(MILLG);
    MILLG.add(mesh(merge([[Box(3.6, 1.5, 2.4), M4(...MILL)]]), M.hallW)); MILLG.add(mesh(merge([[new THREE.CylinderGeometry(1.0, 1.0, 3.6, 3, 1).rotateZ(Math.PI / 2).rotateX(Math.PI / 6).scale(1, 0.45, 1.3), M4(MILL[0], QT + 1.5 + 0.22, MILL[2])]]), M.roof));
    const mwin = new THREE.Mesh(new THREE.PlaneGeometry(2.8, 0.3), Basic(0xffe2b0, { transparent: true, opacity: 0.8 })); mwin.position.set(MILL[0], QT + 1.0, MILL[2] + 1.21); MILLG.add(mwin);
    const press = new THREE.InstancedMesh(merge([[Box(0.56, 0.12, 0.44), M4()], [Box(0.07, 0.86, 0.07), M4(-0.23, 0.1, 0)], [Box(0.07, 0.86, 0.07), M4(0.23, 0.1, 0)], [Box(0.6, 0.13, 0.3), M4(0, 0.9)],
      [Box(0.46, 0.06, 0.36), M4(0, 0.5)], [Box(0.06, 0.32, 0.06), M4(0, 0.56)]]), M.slate, 8); press.castShadow = true; press.frustumCulled = false; MILLG.add(press);
    const veneer = new THREE.InstancedMesh(new THREE.BoxGeometry(0.42, 0.18, 0.32).translate(0, 0.21, 0), M.ply, 8); veneer.frustumCulled = false; MILLG.add(veneer);
    const sheets = new THREE.InstancedMesh(new THREE.BoxGeometry(0.62, 0.035, 0.46).translate(0, 0.0175, 0), M.ply, 24); sheets.castShadow = true; sheets.frustumCulled = false; MILLG.add(sheets);
    // history.6: a plain beam with a covered load on each tray, the two loads the same shape and size (the article gives no amounts):
    // it tips a little when the line says one side did not make up for the other; nothing on it can be counted or measured
    const TRAYG = new THREE.Group(); Q.add(TRAYG); const TRM = [(TRAY[0][0] + TRAY[1][0]) / 2, QT + 0.62, TRAY[0][2]];
    TRAYG.add(mesh(merge([[Box(0.7, 0.08, 0.7), M4(TRM[0], QT, TRM[2])], [Cyl(0.06, 0.12, 0.6, 12), M4(TRM[0], QT + 0.04, TRM[2])]]), M.steel));
    const TRBEAM = mesh(merge([[Box(2.3, 0.07, 0.12), M4(0, -0.035)], [Cyl(0.09, 0.09, 0.2, 14), M4(0, -0.1)]]), M.steel); TRBEAM.position.set(...TRM); TRAYG.add(TRBEAM);
    const TRSIDE = TRAY.map((p) => { const g = new THREE.Group(); TRAYG.add(g);
      g.add(mesh(merge([[Box(1.2, 0.05, 0.95), M4()], [Box(1.26, 0.1, 0.04), M4(0, 0, 0.48)], [Box(1.26, 0.1, 0.04), M4(0, 0, -0.48)]]), M.steel));
      const cl = mesh(merge([[new THREE.SphereGeometry(0.5, 28, 14, 0, Math.PI * 2, 0, Math.PI / 2).scale(0.98, 0.86, 0.8), M4(0, 0.05)], [new THREE.TorusGeometry(0.45, 0.02, 8, 30).rotateX(Math.PI / 2).scale(1, 1, 0.82), M4(0, 0.16)],
        [Cyl(0.05, 0.09, 0.1, 10), M4(0, 0.46)]]), Mat(0xb09a72, { roughness: 0.96 })); g.add(cl); return g; });
    const coinG = new THREE.CylinderGeometry(0.16, 0.16, 0.05, 20).translate(0, 0.025, 0);
    // the factory sheds (sawtooth roofs, lit windows) and their belts to the quay, things riding on them
    const SHEDG = new THREE.Group(); Q.add(SHEDG);
    SHEDS.forEach((x) => { SHEDG.add(mesh(merge([[Box(1.5, 1.35, 1.5), M4(x, 0, 0)], ...[0, 1, 2].map((k) => [new THREE.CylinderGeometry(0.42, 0.42, 1.5, 3, 1).rotateZ(Math.PI / 2).rotateX(-Math.PI / 6).scale(1, 0.85, 0.62), M4(x, 1.55, -0.5 + k * 0.5)])]), Mat(0x56606c, { roughness: 0.7 })));
      [0.45, 0.9].forEach((y) => { const w = new THREE.Mesh(new THREE.PlaneGeometry(1.25, 0.26), Basic(0xffe2b0)); w.position.set(x, y, 0.76); SHEDG.add(w); });
      SHEDG.add(mesh(merge([[new THREE.BoxGeometry(0.34, 0.08, 2.6).translate(0, 0, 1.3), M4(x, 0.36, 0.75)]]), M.steel)); });
    SHEDG.position.set(0, QT, SHEDZ);
    const goods = new THREE.InstancedMesh(new THREE.BoxGeometry(0.22, 0.08, 0.16).translate(0, 0.04, 0), Mat(0xd8d2c2, { roughness: 0.7 }), 18); goods.castShadow = true; goods.frustumCulled = false; SHEDG.add(goods);
    // the older ships, passing in silhouette: a steamer, then a sailing ship, each smaller and older in shape
    // (dark hulls that take a little of the dusk's light, a dim rim from the water's side, and a few warm lights: a steamer, then a
    //  sailing ship, passing; never holes in the picture)
    const OLDS = new THREE.Group(); Q.add(OLDS); const OLDL = [];
    { const SIL = Mat(0x26303d, { roughness: 0.55, metalness: 0.3, emissive: 0x0c1118 }), SAIL = Mat(0x4a4f57, { roughness: 0.9, emissive: 0x0e1014 });
      const st = new THREE.Group(); st.add(mesh(hullGeo(5.4, 1.3, 0.75), SIL)); st.add(mesh(merge([[Box(1.8, 0.6, 1.0), M4(0.2, 0.75)], [Cyl(0.18, 0.2, 1.3, 12), M4(0.3, 1.3)], [Cyl(0.04, 0.04, 2.2, 6), M4(-1.6, 0.75)], [Cyl(0.04, 0.04, 2.0, 6), M4(1.6, 0.75)]]), SIL));
      st.add(mesh(merge([[Box(5.0, 0.03, 0.02), M4(0, 0.74, 0.66)]]), Mat(0x8a93a0, { roughness: 0.5, metalness: 0.5 })));      // a pale rail: the hull's edge reads
      [-1.8, -1.0, -0.2, 0.6, 1.4].forEach((x) => { const sp = sprite(0xffd9a6, 0.22); sp.position.set(x, 0.45, 0.68); st.add(sp); OLDL.push(sp); });
      [[-1.6, 2.95, 0, 0.36], [0.2, 1.1, 0.52, 0.3], [0.9, 1.1, 0.52, 0.3]].forEach(([x, y, z, sz]) => { const sp = sprite(0xffe2b8, sz); sp.position.set(x, y, z); st.add(sp); OLDL.push(sp); });
      st.position.set(0, 0, 0); OLDS.add(st);
      const sl = new THREE.Group(); sl.add(mesh(hullGeo(3.8, 1.0, 0.6), SIL));
      sl.add(mesh(merge([[Cyl(0.035, 0.035, 2.8, 6), M4(-0.6, 0.6)], [Cyl(0.03, 0.03, 2.3, 6), M4(0.7, 0.6)]]), SIL));
      sl.add(mesh(merge([[Box(0.04, 1.6, 1.0), M4(-0.6, 1.1)], [Box(0.04, 1.3, 0.85), M4(0.7, 1.05)], [Box(0.04, 0.9, 0.7), M4(-1.6, 0.8, 0, 0, 0, -0.5)]]), SAIL));
      [[1.5, 0.95, 0, 0.3], [-0.6, 3.45, 0, 0.26]].forEach(([x, y, z, sz]) => { const sp = sprite(0xffd9a6, sz); sp.position.set(x, y, z); sl.add(sp); OLDL.push(sp); });
      sl.position.set(7.5, 0, 0); sl.scale.setScalar(0.85); OLDS.add(sl); }
    const oldRim = new THREE.PointLight(0xb9c8dc, 0, 16, 2); oldRim.position.set(0, 2.6, 12.5); OLDS.add(oldRim);
    // the oil drum with its price tag (history.3-4)
    // (a full-size drum, and on a stick from its lid a paper price tag that swells and shrinks with the price: its length, 1.0 at
    //  QS.ptag 2.5, is in proportion to the price shown beside it)
    const PDRUM = new THREE.Group(); PDRUM.position.set(...DRUM); Q.add(PDRUM);
    PDRUM.add(mesh(merge([[Cyl(0.3, 0.3, 0.86, 24), M4()], [Cyl(0.306, 0.306, 0.05, 24), M4(0, 0.28)], [Cyl(0.306, 0.306, 0.05, 24), M4(0, 0.58)], [Cyl(0.05, 0.05, 0.03, 10), M4(0.15, 0.86)]]), M.drum));
    PDRUM.add(mesh(merge([[Cyl(0.012, 0.012, 0.42, 6), M4(-0.12, 0.86)]]), M.steel));
    const PTAGG = new THREE.Group(); PTAGG.position.set(-0.12, 1.26, 0.02); PDRUM.add(PTAGG);
    { const sh = new THREE.Shape(); sh.moveTo(0, 0); sh.lineTo(0.08, 0.07); sh.lineTo(0.4, 0.07); sh.lineTo(0.4, -0.07); sh.lineTo(0.08, -0.07); sh.lineTo(0, 0);
      const h = new THREE.Path(); h.absarc(0.07, 0, 0.018, 0, Math.PI * 2, true); sh.holes.push(h);
      const tg = mesh(new THREE.ExtrudeGeometry(sh, { depth: 0.01, bevelEnabled: false }).translate(0, 0, -0.005).scale(2.5 / 2.5, 1.6, 1), Mat(0xe9e3d6, { roughness: 0.75, emissive: 0x2a271f }), { noShadow: true });
      PTAGG.add(tg); }
    // hook.8's coal barge (blue lights: what is bought), tying up at the jetty between the sterns
    { const pr = [[Box(0.9, 0.1, 2.8), M4(JETTY[0], JETTY[1], JETTY[2] - 1.35)]];
      [-0.38, 0.38].forEach((dx) => [-0.9, 0.0, 0.9].forEach((dz) => pr.push([Cyl(0.05, 0.05, JETTY[1] + 0.05, 8), M4(JETTY[0] + dx, 0, JETTY[2] + dz)])));
      Q.add(mesh(merge(pr), M.wood)); Q.add(mesh(merge([0.3, 1.9].map((dz) => [Cyl(0.06, 0.07, 0.14, 10), M4(JETTY[0] + 0.36, JETTY[1] + 0.1, dz)])), M.dark)); }
    const BARGE = new THREE.Group(); Q.add(BARGE);
    BARGE.add(mesh(hullGeo(3.2, 1.25, 0.45), [M.deck, M.hull])); BARGE.add(mesh(new THREE.ConeGeometry(0.75, 0.55, 18).translate(0, 0.27, 0).scale(1.4, 1, 0.8), M.coal)); BARGE.children[1].position.set(-0.2, 0.45, 0);
    const bglow = [sprite(0x8fc0ff, 0.8), sprite(0x8fc0ff, 0.8), sprite(0x8fc0ff, 0.6)]; bglow.forEach((s, k) => { s.position.set([-1.4, 1.4, 0.2][k], [0.75, 0.75, 1.1][k], 0); BARGE.add(s); });
    BARGE.add(mesh(merge([[Box(0.5, 0.45, 0.7), M4(1.15, 0.45)], [Cyl(0.03, 0.03, 0.6, 6), M4(0.2, 0.45)]]), M.house));
    const bpl = new THREE.PointLight(0x8fc0ff, 0, 6, 2); bpl.position.set(0, 1.4, 0.6); BARGE.add(bpl);
    // today.6: the lane to China on the water (sold warm white, bought blue), leading out from the berths
    const WPATH_VS = `attribute float aT; attribute float aSide; varying float vT; varying float vSide; void main(){ vT = aT; vSide = aSide; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }`;
    const WPATH_FS = `uniform vec3 uCol; uniform float uK; uniform float uTime; uniform float uDir; varying float vT; varying float vSide;
      void main(){ if (uK < 0.002) discard; float e = pow(1.0 - vSide * vSide, 1.4), s = 0.5 + 0.5 * sin((vT * 9.0 - uDir * uTime * 0.9) * 6.2832);
        float fade = smoothstep(0.0, 0.05, vT) * smoothstep(1.0, 0.86, vT); gl_FragColor = vec4(uCol * uK * e * fade * (0.45 + 0.75 * pow(s, 5.0)), 1.0); }`;
    const WP = (a, c, b, col, dir) => { const n = 60, pos = [], tt = [], sd = [];
      const at = (t) => [(1 - t) * (1 - t) * a[0] + 2 * (1 - t) * t * c[0] + t * t * b[0], (1 - t) * (1 - t) * a[1] + 2 * (1 - t) * t * c[1] + t * t * b[1]];
      for (let i = 0; i <= n; i++) { const t = i / n, P = at(t), Q2 = at(Math.min(1, t + 0.01)), P0 = at(Math.max(0, t - 0.01)), tx = Q2[0] - P0[0], tz = Q2[1] - P0[1], l = Math.hypot(tx, tz) || 1, nx = -tz / l, nz = tx / l, w = 0.2 + 0.08 * t;
        [-1, 1].forEach((sg) => { pos.push(P[0] + nx * w * sg, 0.03, P[1] + nz * w * sg); tt.push(t); sd.push(sg); }); }
      const idx = []; for (let i = 0; i < n; i++) { const k = 2 * i; idx.push(k, k + 1, k + 2, k + 1, k + 3, k + 2); }
      const g = new THREE.BufferGeometry(); g.setAttribute("position", new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute("aT", new THREE.Float32BufferAttribute(tt, 1)); g.setAttribute("aSide", new THREE.Float32BufferAttribute(sd, 1)); g.setIndex(idx);
      const Un = { uCol: { value: new THREE.Color(...col) }, uK: { value: 0 }, uTime: { value: 0 }, uDir: { value: dir } };
      const m = new THREE.Mesh(g, new THREE.ShaderMaterial({ uniforms: Un, vertexShader: WPATH_VS, fragmentShader: WPATH_FS, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide }));
      m.renderOrder = 2; m.frustumCulled = false; Q.add(m); return { m, U: Un }; };
    // (out from the leaving ship's side, round to the far point where China is named; in from there to the arriving ship's side)
    const WLANE = [WP([-6.2, 4.15], [-3.2, 7.6], [-0.22, 8.3], [1.1, 0.95, 0.78], 1), WP([0.22, 8.3], [3.2, 7.6], [6.2, 4.15], [0.35, 0.6, 1.25], 1)];
    // today.4: the two fuel blocks (sixteen containers each, lifted off the decks and met over the quay) open into what they are:
    // sold, a black heap of raw coal with a smaller gas tank; bought, a large tank of refined fuel with a petrol and a diesel pump on
    // its side, beside a smaller tank of crude
    const FUEL = new THREE.Group(); FUEL.position.set(...FUELP); FUEL.scale.setScalar(FUELS); Q.add(FUEL);
    const COALM = Mat(0x1a1c20, { roughness: 0.38, metalness: 0.4 });
    const coalHeap = (() => { const g = new THREE.ConeGeometry(1.0, 0.95, 40, 6), p = g.attributes.position; let sd2 = 29 >>> 0; const r = () => ((sd2 = (sd2 * 1664525 + 1013904223) >>> 0) / 4294967296);
      for (let i = 0; i < p.count; i++) { const y = p.getY(i); if (y > -0.47 && y < 0.47) { const f = 1 + (r() - 0.5) * 0.14; p.setX(i, p.getX(i) * f); p.setZ(i, p.getZ(i) * f); } }
      g.translate(0, 0.475, 0); g.computeVertexNormals();
      const lumps = []; for (let k = 0; k < 70; k++) { const a = r() * Math.PI * 2, h = r() * 0.85, rr = (1 - h / 0.95) * 1.0 * (0.92 + 0.1 * r());
        lumps.push([new THREE.DodecahedronGeometry(0.05 + 0.05 * r(), 0), M4(Math.cos(a) * rr, h + 0.02, Math.sin(a) * rr, r() * 3, r() * 3, r() * 3)]); }
      const m = new THREE.Group(); m.add(mesh(g, COALM)); m.add(mesh(merge(lumps), COALM)); return m; })();
    coalHeap.position.set(-1.9, 0, 0); FUEL.add(coalHeap);
    const TANKF = Mat(0x9aa4b0, { roughness: 0.62, metalness: 0.3 });              // (a duller tank, so its top does not flare under the light)
    const gasTank = mesh(new THREE.SphereGeometry(0.34, 24, 16).translate(0, 0.45, 0), TANKF); gasTank.position.set(-0.75, 0, 0.35); FUEL.add(gasTank);
    gasTank.add(mesh(merge([[Cyl(0.03, 0.03, 0.25, 6), M4(-0.2, 0, 0.2)], [Cyl(0.03, 0.03, 0.25, 6), M4(0.2, 0, 0.2)], [Cyl(0.03, 0.03, 0.25, 6), M4(0, 0, -0.25)]]), M.steel));
    const refTank = new THREE.Group(); refTank.add(mesh(merge([[Cyl(0.62, 0.62, 1.15, 28), M4()], [Cyl(0.64, 0.64, 0.05, 28), M4(0, 1.15)]]), TANKF)); refTank.position.set(1.25, 0, 0); FUEL.add(refTank);
    // the petrol pump and the diesel pump on the refined tank's side toward the camera (south-west): a cabinet, a lit display, a hose
    const PUMPS = [-0.32, 0.32].map((da, k) => { const a = Math.atan2(0.95, -0.31) + da, g = new THREE.Group(); g.position.set(Math.cos(a) * 0.78, 0, Math.sin(a) * 0.78); g.rotation.y = -a + Math.PI / 2; refTank.add(g);
      g.add(mesh(merge([[Box(0.26, 0.58, 0.18), M4()], [Box(0.3, 0.06, 0.22), M4(0, 0.58)], [Box(0.32, 0.05, 0.24), M4()]]), Mat(k ? 0x5f6d80 : 0xb9c3cf, { roughness: 0.5, metalness: 0.3 })));
      const disp = new THREE.Mesh(new THREE.PlaneGeometry(0.18, 0.1), Basic(0xfff0d8)); disp.position.set(0, 0.44, 0.092); g.add(disp);
      g.add(mesh(merge([rodM([0.13, 0.36, 0.06], [0.2, 0.12, 0.12], 0.015), rodM([0.2, 0.12, 0.12], [0.16, 0.26, 0.14], 0.015)]), M.dark)); return { g, disp }; });
    const fuelLight = new THREE.PointLight(0xfff0dc, 0, 11, 2); fuelLight.position.set(-0.6, 3.4, 2.6); FUEL.add(fuelLight);
    const crudeTank = mesh(merge([[Cyl(0.36, 0.36, 0.7, 24), M4()]]), Mat(0x2c2620, { roughness: 0.5, metalness: 0.4 })); crudeTank.position.set(2.45, 0, 0.3); FUEL.add(crudeTank);
    const pumpLights = PUMPS.map((P) => { const s = sprite(0xfff0d8, 0.22); s.position.set(0, 0.44, 0.12); P.g.add(s); return s; });
    const fuelBlocks = [0, 1].map((k) => { const m = new THREE.InstancedMesh(cont, Mat(k ? 0x7fb0f0 : 0xf3e4c6, { roughness: 0.6, metalness: 0.25 }), 16); m.frustumCulled = false; m.castShadow = true; Q.add(m); return m; });

    // a manila cargo tag: its string, an eyelet, a chamfered head, its thickness; hung from its string's top (0, 0)
    const tagBody = (() => { const sh = new THREE.Shape(); [[-0.08, -0.11], [0.08, -0.11], [0.17, -0.21], [0.17, -0.61], [-0.17, -0.61], [-0.17, -0.21]].forEach(([x, y], k) => (k ? sh.lineTo(x, y) : sh.moveTo(x, y)));
      const h = new THREE.Path(); h.absarc(0, -0.165, 0.024, 0, Math.PI * 2, true); sh.holes.push(h); return new THREE.ExtrudeGeometry(sh, { depth: 0.022, bevelEnabled: false }).translate(0, 0, -0.011); })();
    const tagStr = merge([[new THREE.CylinderGeometry(0.006, 0.006, 0.17, 6).translate(0, -0.085, 0), M4()], [new THREE.TorusGeometry(0.036, 0.01, 8, 18), M4(0, -0.165, 0)]]);
    const tagMM = Mat(0xd0b07c, { roughness: 0.86 }), strMM = Mat(0x7d7060, { roughness: 0.9 });
    // hook.9: a wire over the quay, a line of identical tags hanging from it; small teal clips close on the ones that match
    const TAGS = F("tags_h9"), TAGG = new THREE.Group(); Q.add(TAGG);
    TAGG.add(mesh(merge([rodM([TAGW.x0 - 0.4, TAGW.y, TAGW.z], [TAGW.x1 + 0.4, TAGW.y, TAGW.z], 0.012), [Box(0.08, TAGW.y - QT, 0.08), M4(TAGW.x0 - 0.4, QT, TAGW.z)], [Box(0.08, TAGW.y - QT, 0.08), M4(TAGW.x1 + 0.4, QT, TAGW.z)]]), M.steel));
    const tagShape = (() => { const s = new THREE.Shape(); s.moveTo(-0.17, 0); s.lineTo(0.17, 0); s.lineTo(0.17, -0.3); s.lineTo(0.08, -0.4); s.lineTo(-0.08, -0.4); s.lineTo(-0.17, -0.3); s.lineTo(-0.17, 0);
      const h = new THREE.Path(); h.absarc(0, -0.335, 0.025, 0, Math.PI * 2, true); s.holes.push(h); return s; })();
    const tagGeo = new THREE.ExtrudeGeometry(tagShape, { depth: 0.012, bevelEnabled: false }).translate(0, -0.06, -0.006).scale(0.78, 0.78, 1);
    const tagMat = Mat(0xe6e0d2, { roughness: 0.8 }), clipMat = Basic(0x2fa9c2), tagM9 = Mat(0xd0b07c, { roughness: 0.86, emissive: 0xd0b07c, emissiveIntensity: 0.3 }), tagM9L = tagM9.clone();
    const TAGO = TAGS.map((t, k) => { const g = new THREE.Group(); g.position.set(lerp(TAGW.x0, TAGW.x1, (k + 0.5) / TAGS.length), TAGW.y, TAGW.z); TAGG.add(g);
      const gg = new THREE.Group(); gg.scale.setScalar(0.78); g.add(gg); gg.add(mesh(tagBody, t.year === F("year") ? tagM9L : tagM9)); gg.add(mesh(tagStr, strMM));
      const clip = new THREE.Mesh(new THREE.BoxGeometry(0.13, 0.06, 0.03).translate(0, 0, 0.016), clipMat); clip.scale.setScalar(0.001); g.add(clip);
      return { g, clip, match: t.match }; });
    // ── the customs gates: a portal over the trucks' lane at each berth, a light that sweeps each container as it passes; trucks
    //    passing through them, one container each (gate.run: seconds of the passing) ──
    const GATES = {};
    ["L", "R"].forEach((sd) => { const x = GATEX[sd], g = new THREE.Group(); g.position.set(x, QT, LANEZ); Q.add(g);
      g.add(mesh(merge([[Box(0.16, 1.5, 0.16), M4(0, 0, -0.75)], [Box(0.16, 1.5, 0.16), M4(0, 0, 0.75)], [Box(0.3, 0.22, 1.8), M4(0, 1.5)]]), M.steel));
      const sign = new THREE.Mesh(new THREE.PlaneGeometry(0.02, 0.16).rotateY(Math.PI / 2), Basic(0x9fe9ff)); g.add(sign);
      const beam = new THREE.Mesh(new THREE.PlaneGeometry(0.06, 1.25).rotateY(Math.PI / 2), Basic(0xdfe6ee, { transparent: true, opacity: 0, depthWrite: false, blending: THREE.AdditiveBlending }));
      beam.position.set(0, 0.85, 0); beam.renderOrder = 3; g.add(beam);
      const flash = sprite(0xdfe6ee, 1.1); flash.position.set(0, 1.62, 0.7); g.add(flash);
      GATES[sd] = { g, beam, flash, x }; });
    const GTRK = [0, 1, 2, 3, 4, 5].map((k) => { const g = new THREE.Group(); Q.add(g); g.visible = false;
      g.add(mesh(merge([[Box(0.42, 0.34, 0.4), M4(0.5, 0.08)], [Box(1.2, 0.07, 0.36), M4(-0.18, 0.12)]]), M.slate));
      g.add(mesh(merge([[0.55, 0.19], [0.55, -0.19], [-0.25, 0.19], [-0.25, -0.19], [-0.6, 0.19], [-0.6, -0.19]].map(([x, z]) => [new THREE.CylinderGeometry(0.075, 0.075, 0.06, 12).rotateX(Math.PI / 2), M4(x, 0.075, z)])), M.dark));
      const c = mesh(cont, Mat(k < 3 ? 0xf3e4c6 : 0x7fb0f0, { roughness: 0.6, metalness: 0.25 })); c.position.set(-0.18, 0.19, 0); g.add(c);
      const cl = mesh(lid, c.material); cl.position.set(-0.18, 0.19 + CHT, 0); g.add(cl);
      const hl = sprite(0xfff0d8, 0.4); hl.position.set(0.74, 0.22, 0); g.add(hl);
      return { g, hl, side: k < 3 ? "L" : "R", ph: (k % 3) / 3 }; });
    // one small crate on the quay: the manufactures of 1962, too small to fill a container
    const CRATEM = mesh(merge([[Box(0.34, 0.26, 0.26), M4()], ...[0.06, 0.13, 0.2].map((y) => [Box(0.36, 0.025, 0.275), M4(0, y)]), [Box(0.025, 0.27, 0.275), M4(-0.16)], [Box(0.025, 0.27, 0.275), M4(0.16)]]), M.crate);
    CRATEM.position.set(...CRATE); Q.add(CRATEM);
    // hook.8: at the earnings bar's foot, unlabelled, a small heap of ore and a price tag
    const H8G = new THREE.Group(); H8G.position.set(...H8); Q.add(H8G);
    // (each piece placed, then added: add() returns the group, so a chained position would move the group)
    const h8heap = mesh(new THREE.ConeGeometry(0.42, 0.36, 20).translate(0, 0.18, 0), M.ore); h8heap.position.set(-0.75, 0, 0.55); H8G.add(h8heap);
    const ptag = mesh(new THREE.ExtrudeGeometry(tagShape, { depth: 0.02, bevelEnabled: false }).translate(0, 0, -0.01), Mat(0xe6e0d2, { roughness: 0.7 }));
    ptag.scale.setScalar(1.6); ptag.position.set(0.85, 1.12, 0.55); ptag.rotation.set(0, -0.3, 0.12); H8G.add(ptag);
    const h8post = mesh(merge([[Box(0.06, 1.15, 0.06), M4()]]), M.steel); h8post.position.set(0.85, 0, 0.55); H8G.add(h8post);


    // ═════════════ stage B2: the nickel chapters' pieces ═════════════
    const tmpM0 = new THREE.Matrix4();
    // ── ore.2: the loader swings from the ship to the smelter (about its foot at the heap); a post holds its foot ──
    const SWC = new THREE.Vector3(FURN[0] - 0.85, QT + 2.3, FURN[2] + 0.15);       // where the swung loader drops ore into the furnace
    Q.add(mesh(merge([[Box(0.16, LOADER.A.y - QT, 0.16), M4(LOADER.A.x, QT, LOADER.A.z)]]), M.steel));
    const swAng = (v) => Math.atan2(v.z - LOADER.A.z, v.x - LOADER.A.x);
    const swB = { th: swAng(LOADER.B), hl: Math.hypot(LOADER.B.x - LOADER.A.x, LOADER.B.z - LOADER.A.z), dy: LOADER.B.y - LOADER.A.y };
    const swC = { th: swAng(SWC), hl: Math.hypot(SWC.x - LOADER.A.x, SWC.z - LOADER.A.z), dy: SWC.y - LOADER.A.y };
    if (swC.th - swB.th > Math.PI) swC.th -= 2 * Math.PI; if (swB.th - swC.th > Math.PI) swC.th += 2 * Math.PI;
    const swEnd = new THREE.Vector3();
    const swingTo = (k) => { const e = k * k * (3 - 2 * k), th = lerp(swB.th, swC.th, e), hl = lerp(swB.hl, swC.hl, e), dy = lerp(swB.dy, swC.dy, e);
      return swEnd.set(LOADER.A.x + Math.cos(th) * hl, LOADER.A.y + dy, LOADER.A.z + Math.sin(th) * hl); };

    // ── ore.3, gain.1: the smelter's two lines, running east. Line 1: the furnace, grey ingots of nickel pig iron on a belt, a coil of
    //    stainless steel rolling off its end; ferronickel and matte as they pass. Line 2: the pressure tank (ore in acid), its hopper,
    //    drums of paste on a belt (in gain.1 also bags of nickel sulphate, plates of nickel metal, trays of battery cells) ──
    const LN = new THREE.Group(); Q.add(LN);
    const beltAt = (x0, x1, z) => { const parts = [[Box(x1 - x0, 0.08, 0.5), M4((x0 + x1) / 2, QT + 0.38, z)], [Box(x1 - x0, 0.12, 0.04), M4((x0 + x1) / 2, QT + 0.38, z + 0.27)], [Box(x1 - x0, 0.12, 0.04), M4((x0 + x1) / 2, QT + 0.38, z - 0.27)]];
      for (let x = x0 + 0.2; x < x1; x += 0.9) parts.push([Box(0.06, 0.38, 0.06), M4(x, QT, z + 0.2)], [Box(0.06, 0.38, 0.06), M4(x, QT, z - 0.2)]);
      LN.add(mesh(merge(parts), M.steel)); LN.add(mesh(merge([[Box(x1 - x0, 0.012, 0.44), M4((x0 + x1) / 2, QT + 0.46, z)]]), M.dark)); };
    const BTOP = QT + 0.472;
    beltAt(LX0, LX1, L1Z); beltAt(PTANK[0] + 1.05, LX1, L2Z);
    // the pressure tank: a horizontal vessel with domed ends on two saddles, a hopper on top, a pipe down to its belt
    { const T = new THREE.Group(); T.position.set(PTANK[0], QT + 0.62, PTANK[2]); LN.add(T);
      T.add(mesh(merge([[new THREE.CylinderGeometry(0.5, 0.5, 1.5, 28).rotateZ(Math.PI / 2), M4()], [new THREE.SphereGeometry(0.5, 24, 12, 0, Math.PI * 2, 0, Math.PI / 2).rotateZ(-Math.PI / 2).scale(0.45, 1, 1), M4(0.75)],
        [new THREE.SphereGeometry(0.5, 24, 12, 0, Math.PI * 2, 0, Math.PI / 2).rotateZ(Math.PI / 2).scale(0.45, 1, 1), M4(-0.75)]]), Mat(0x7f8a97, { roughness: 0.55, metalness: 0.5 })));      // (a darker vessel: the furnace's light is close)
      T.add(mesh(merge([[Box(0.16, 0.36, 0.7), M4(-0.45, -0.62)], [Box(0.16, 0.36, 0.7), M4(0.45, -0.62)], [new THREE.ConeGeometry(0.26, 0.34, 16).rotateX(Math.PI).translate(0, 0.17, 0), M4(-0.2, 0.46)],
        [Cyl(0.05, 0.05, 0.3, 8), M4(-0.2, 0.42)], [new THREE.CylinderGeometry(0.06, 0.06, 0.5, 8).rotateZ(Math.PI / 2), M4(0.95, -0.08)]]), M.steel)); }
    const hopLumps = new THREE.InstancedMesh(new THREE.DodecahedronGeometry(0.05, 0), M.ore, 6); hopLumps.frustumCulled = false; LN.add(hopLumps);
    // line 1's things: six ingots of pig iron riding; the ferronickel (granules in a small tray) and the matte (dark slabs); the coil
    const ingotG = new THREE.CylinderGeometry(0.1, 0.14, 0.09, 4, 1).rotateY(Math.PI / 4).scale(1.6, 1, 0.7).translate(0, 0.045, 0);
    const l1ing = new THREE.InstancedMesh(ingotG, M.npi, 6); l1ing.frustumCulled = false; l1ing.castShadow = true; LN.add(l1ing);
    const FNI = new THREE.Group(); LN.add(FNI);
    FNI.add(mesh(merge([[Box(0.34, 0.03, 0.26), M4()], ...Array.from({ length: 14 }, (_, k) => [new THREE.SphereGeometry(0.035, 8, 6), M4(-0.12 + (k % 5) * 0.06, 0.05 + Math.floor(k / 5) * 0.035, -0.07 + (k % 3) * 0.07)])]), M.npi));
    const MTI = mesh(merge([[Box(0.32, 0.07, 0.22), M4()], [Box(0.28, 0.06, 0.2), M4(0.02, 0.07)]]), M.matte); LN.add(MTI);
    const COIL = mesh(new THREE.TorusGeometry(0.16, 0.08, 12, 24), M.coil); COIL.castShadow = true; LN.add(COIL);
    // line 2's things: drums of paste (steel drums, open, the paste in them grey olive); bags of nickel sulphate; plates of nickel
    // metal; trays of battery cells
    const drumG = merge([[Cyl(0.12, 0.12, 0.3, 16), M4()], [Cyl(0.124, 0.124, 0.025, 16), M4(0, 0.1)], [Cyl(0.124, 0.124, 0.025, 16), M4(0, 0.2)]]);
    const pasteG = new THREE.CircleGeometry(0.11, 16).rotateX(-Math.PI / 2).translate(0, 0.302, 0);
    const bagG = new THREE.SphereGeometry(0.16, 12, 8).scale(1, 0.62, 0.78).translate(0, 0.1, 0);
    const plateG = merge([[Box(0.36, 0.025, 0.26), M4()], [Box(0.36, 0.025, 0.26), M4(0.01, 0.03)], [Box(0.36, 0.025, 0.26), M4(-0.01, 0.06)]]);
    const trayG = CARGO[CG.cells][0];
    const L2 = { drum: new THREE.InstancedMesh(drumG, M.steel, 7), paste: new THREE.InstancedMesh(pasteG, M.paste, 7), bag: new THREE.InstancedMesh(bagG, M.bag, 7),
      plate: new THREE.InstancedMesh(plateG, M.plate, 7), tray: new THREE.InstancedMesh(trayG, M.cell, 7) };
    Object.values(L2).forEach((m) => { m.frustumCulled = false; m.castShadow = true; LN.add(m); });
    const pasteBlob = mesh(new THREE.SphereGeometry(0.06, 10, 8), M.paste); LN.add(pasteBlob);
    // ── ore.4, ore.5: the glass columns of the old heights (a pale box with bright edges) ──
    const glassCol = (w, h, d) => { const g = new THREE.Group(), t = 0.022, E = [];
      for (const y of [0, h]) for (const z of [-d / 2, d / 2]) E.push([Box(w, t, t), M4(0, y - t / 2, z)]);
      for (const y of [0, h]) for (const x of [-w / 2, w / 2]) E.push([Box(t, t, d), M4(x, y - t / 2, 0)]);
      for (const x of [-w / 2, w / 2]) for (const z of [-d / 2, d / 2]) E.push([Box(t, h, t), M4(x, 0, z)]);
      const e = new THREE.Mesh(merge(E), M.glassE.clone()); e.renderOrder = 4; g.add(e);
      const f = new THREE.Mesh(new THREE.BoxGeometry(w, h, d).translate(0, h / 2, 0), M.glassF.clone()); f.renderOrder = 3; g.add(f);
      g.userData = { e, f }; return g; };
    const glassK = (g, k) => { g.visible = k > 0.002; g.userData.e.material.opacity = 0.75 * k; g.userData.f.material.opacity = 0.09 * k; g.scale.y = Math.max(0.001, Math.min(1, k * 1.25)); };
    const GCOL = glassCol(0.82, HB0, 0.82); GCOL.position.set(...GC); Q.add(GCOL);
    const MCOL = glassCol(0.82, HB0, 0.82); MCOL.position.set(...MG); Q.add(MCOL);
    const heapGlow = sprite(0xf3e4c6, 1.4); heapGlow.position.set(H8[0] - 0.75, QT + 0.25, H8[2] + 0.55); Q.add(heapGlow);
    // ── ore.7: the barge's cargo (coal, coke, yellow sulphur, a small heap of ore from abroad), then the same set down on the quay ──
    const cargoHeaps = (parent, s) => { const g = new THREE.Group(); parent.add(g);
      [[M.coal, -0.75, 0.34], [M.coke, -0.25, 0.3], [M.sulphur, 0.25, 0.28], [M.ore, 0.72, 0.22]].forEach(([m, x, r]) => {
        const h = mesh(new THREE.ConeGeometry(r * s, r * s * 0.85, 16).translate(0, r * s * 0.425, 0), m); h.position.set(x * s, 0, 0); g.add(h); });
      return g; };
    const BCARGO = cargoHeaps(BARGE, 1.0); BCARGO.position.set(0.1, 0.45, 0); BARGE.children[1].visible = false;
    const INPG = new THREE.Group(); INPG.position.set(...INP); Q.add(INPG); cargoHeaps(INPG, 0.85);
    // ── net: the balance. A plinth and a post; the beam turns about its pivot; the two pans hang level from its ends (left: the ore,
    //    as it would have been sold raw; right: the nickel products, and on them the pallet of imported inputs a crane lifts off) ──
    const BALG = new THREE.Group(); BALG.position.set(...BALC); Q.add(BALG);
    BALG.add(mesh(merge([[Box(1.4, 0.16, 1.0), M4()], [Box(0.2, BALH, 0.2), M4(0, 0.16)], [Box(0.4, 0.26, 0.34), M4(0, BALH - 0.06)]]), M.steel));
    const yplate = new THREE.Mesh(new THREE.PlaneGeometry(0.62, 0.36), Basic(0xfff0d6, { transparent: true, opacity: 0.85 })); yplate.position.set(0, 1.35, 0.105); BALG.add(yplate);
    BALG.add(mesh(merge([[Box(0.7, 0.44, 0.03), M4(0, 1.17, 0.085)]]), M.slate));
    const BEAM = new THREE.Group(); BEAM.position.set(0, BALH + 0.12, 0); BALG.add(BEAM);
    BEAM.add(mesh(merge([[new THREE.BoxGeometry(2 * BALW + 0.3, 0.13, 0.15), M4()], [new THREE.BoxGeometry(0.12, 0.24, 0.2), M4(-BALW)], [new THREE.BoxGeometry(0.12, 0.24, 0.2), M4(BALW)],
      [new THREE.ConeGeometry(0.08, 0.34, 4).rotateX(Math.PI), M4(0, 0.28)]]), M.steel));
    const PANS = [-1, 1].map(() => { const g = new THREE.Group(); BALG.add(g);
      g.add(mesh(merge([[Cyl(0.66, 0.58, 0.07, 32), M4(0, -1.32)], [Cyl(0.05, 0.05, 0.05, 8), M4(0, -0.03)]]), M.steel));
      g.add(mesh(merge([0, 2.094, 4.189].map((a) => rodM([0, 0, 0], [Math.cos(a) * 0.58, -1.27, Math.sin(a) * 0.58], 0.012))), M.dark, { noShadow: true }));
      return g; });
    const PANY = -1.25;                                   // the pan's top, below its hook
    const oreHeapL = mesh(new THREE.ConeGeometry(0.52, 0.46, 24, 3).translate(0, 0.23, 0), M.ore); PANS[0].add(oreHeapL);
    // the products on the right pan: three ingots, two coils, two drums of paste, appearing one by one (prodR 0..1)
    const PROD = [];
    [[-0.28, 0, 0.12], [0.02, 0, 0.14], [0.3, 0, 0.1], [0.06, 0.09, 0.12]].forEach(([x, y, z]) => { const m = mesh(ingotG, M.npi); m.position.set(x, PANY + y, z); PANS[1].add(m); PROD.push(m); });
    [[-0.3, -0.18], [0.3, -0.2]].forEach(([x, z]) => { const m = mesh(new THREE.TorusGeometry(0.11, 0.055, 10, 20), M.coil); m.position.set(x, PANY + 0.165, z); PANS[1].add(m); PROD.push(m); });
    [[-0.02, -0.26]].forEach(([x, z]) => { const g = new THREE.Group(); g.add(mesh(drumG, M.steel)); g.add(new THREE.Mesh(pasteG, M.paste)); g.position.set(x, PANY, z); g.scale.setScalar(0.85); PANS[1].add(g); PROD.push(g); });
    // the pallet of imported inputs: on the products, until the crane lifts it off
    const PAL = new THREE.Group(); Q.add(PAL);
    PAL.add(mesh(merge([[Box(0.74, 0.05, 0.5), M4()]]), M.wood)); { const ch = cargoHeaps(PAL, 0.42); ch.position.y = 0.05; }
    // the scale behind the balance: a post with shelves at 1, 2, 3, 4 times the ore's value, a small heap of ore on each
    const SCL = new THREE.Group(); SCL.position.set(...SCALEP); Q.add(SCL);
    SCL.add(mesh(merge([[Box(0.08, KB * 4.4, 0.08), M4()], [Box(0.46, 0.06, 0.36), M4()], ...[1, 2, 3, 4].map((k) => [Box(0.3, 0.025, 0.22), M4(-0.16, KB * k - 0.0125)])]), M.steel));
    SCL.add(mesh(merge([1, 2, 3, 4].map((k) => [new THREE.ConeGeometry(0.1, 0.09, 14).translate(0, 0.045, 0), M4(-0.18, KB * k + 0.0125)])), M.ore));
    // a slab of glass across the scale and the bars (the marker at 3.3; the line at 1): a pale sheet with a bright front edge
    const slab = () => { const g = new THREE.Group();
      const f = new THREE.Mesh(new THREE.BoxGeometry(1, 0.035, 0.86), Basic(0xdfeaf6, { transparent: true, opacity: 0.2, depthWrite: false })); f.renderOrder = 4; g.add(f);
      const e = new THREE.Mesh(new THREE.BoxGeometry(1, 0.03, 0.03).translate(0, 0, 0.43), Basic(0xf2f7fc, { transparent: true, opacity: 0.9, depthWrite: false })); e.renderOrder = 5; g.add(e);
      Q.add(g); g.userData = { f, e }; return g; };
    const MARK = slab(), ONE = slab(), RMARK = F("r_mark");
    const BRV = [[F("r_2025"), F("oc_R_2025_at_mined_growth")], [F("r_2023"), F("oc_R_2023_at_minister")]];   // the brackets: from the result to the other count's
    const BARX0 = SCALEP[0] - 0.3, BARX1 = NBX[2] + 0.48;
    // the two brackets (net.6): a glass rod beside a bar from one value to the other, a short cap at each end
    const bracket = () => { const g = new THREE.Group(); Q.add(g);
      const rod = new THREE.Mesh(new THREE.BoxGeometry(0.05, 1, 0.05).translate(0, 0.5, 0), Basic(0xe8f1fa, { transparent: true, opacity: 0.85, depthWrite: false }));
      const c0 = new THREE.Mesh(new THREE.BoxGeometry(0.26, 0.04, 0.05), rod.material), c1 = c0.clone(); [rod, c0, c1].forEach((m) => { m.renderOrder = 5; g.add(m); });
      g.userData = { rod, c0, c1 }; return g; };
    const BRK = [bracket(), bracket()];
    // the frosted ring (net.5): closes round the 2025 bar, "ore count uncertain"
    const FRING = new THREE.Group(); Q.add(FRING);
    FRING.add(new THREE.Mesh(new THREE.TorusGeometry(1, 0.05, 10, 56).rotateX(Math.PI / 2), Basic(0xeef3f8, { transparent: true, opacity: 0.8, depthWrite: false })));
    const fringHalo = sprite(0xe6eef6, 2.0); FRING.add(fringHalo);
    // three smelter outlines in a row (net.5), one for each year: glass halls
    const SMO = [0, 1, 2].map((k) => { const g = glassCol(0.72, 0.42, 0.5); g.position.set(NBX[k], QT, NBZ + 0.78); Q.add(g);
      const roof = new THREE.Mesh(merge([rodM([-0.36, 0.42, 0], [0, 0.62, 0], 0.012), rodM([0, 0.62, 0], [0.36, 0.42, 0], 0.012)]), M.glassE.clone()); roof.renderOrder = 4; g.add(roof); g.userData.roof = roof; return g; });
    // net.5: the two small pairs' glass columns (each pair: the glass column of the earlier count, a lit bar of the later)
    const P5G = [0, 1].map((k) => { const g = glassCol(0.5, 0.9, 0.5); g.position.set(P5X[k] - 0.29, QT, P5Z); Q.add(g); return g; });
    // net.3: one ingot and one scoop of ore, each on a small stand with a price tag
    // (two low plinths: on the left one grey ingot, on the right one scoop of ore, a little heap in a steel scoop; their price tags are
    //  the words beside them)
    const NI3 = new THREE.Group(); NI3.position.set(4.0, QT, -4.5); Q.add(NI3);
    NI3.add(mesh(merge([[Box(0.62, 0.16, 0.46), M4(-0.42)], [Box(0.62, 0.16, 0.46), M4(0.42)]]), M.slate));
    { const ig = mesh(ingotG, M.npi); ig.position.set(-0.42, 0.16, 0); ig.scale.setScalar(2.3); NI3.add(ig);
      NI3.add(mesh(merge([[new THREE.CylinderGeometry(0.24, 0.2, 0.1, 24, 1, true), M4(0.42, 0.16)], [new THREE.CylinderGeometry(0.2, 0.2, 0.01, 24), M4(0.42, 0.16)], [Box(0.05, 0.04, 0.34), M4(0.42, 0.2, 0.36)]]), M.steel));
      NI3.add(mesh(new THREE.ConeGeometry(0.2, 0.2, 18).translate(0.42, 0.27, 0), M.ore)); }
    // ── gain.4: the rack of hard hats along the west yard: a long dark board on short feet, four rows of pegs for the hats (130 to a
    //    row) and a fifth row of empty pegs; one hat for every thousand workers; the last few hats grey outlines ──
    const RK = new THREE.Group(); Q.add(RK);
    const RW = RACK.x1 - RACK.x0, RROWS = [1.62, 1.31, 1.0, 0.69, 0.38].map((y) => QT + y), RPER = 130;
    RK.add(mesh(merge([[Box(RW + 0.4, 1.78, 0.08), M4((RACK.x0 + RACK.x1) / 2, QT + 0.12, RACK.z - 0.08)], [Box(0.12, 0.12, 0.5), M4(RACK.x0 - 0.1, QT, RACK.z - 0.08)], [Box(0.12, 0.12, 0.5), M4(RACK.x1 + 0.1, QT, RACK.z - 0.08)],
      ...RROWS.map((y) => [Box(RW + 0.2, 0.02, 0.04), M4((RACK.x0 + RACK.x1) / 2, y - 0.05, RACK.z - 0.02)])]), Mat(0x34404f, { roughness: 0.85 })));
    const rkL = [-12.7, -7.9].map((x) => { const p = new THREE.PointLight(0xfff0dc, 0, 7, 2); p.position.set(x, QT + 2.4, RACK.z + 1.6); Q.add(p); return p; });
    const slotX = (c) => RACK.x0 + 0.06 + (c * (RW - 0.12)) / (RPER - 1);
    const pegs = new THREE.InstancedMesh(new THREE.CylinderGeometry(0.008, 0.008, 0.07, 6).rotateX(Math.PI / 2).translate(0, 0, 0.035), M.steel, RPER * 5); pegs.frustumCulled = false; RK.add(pegs);
    { let n = 0; for (let r = 0; r < 5; r++) for (let c = 0; c < RPER; c++) { tmpM0.makeTranslation(slotX(c), RROWS[r] + 0.03, RACK.z - 0.04); pegs.setMatrixAt(n++, tmpM0);
        const x = slotX(c), fe = r === 4 ? clamp01((x - (RACK.x0 + 0.4)) / 3.4) * clamp01((RACK.x1 - 1.0 - x) / 2.6) : 1; pegs.setColorAt(n - 1, new THREE.Color(fe, fe, fe)); }
      pegs.instanceMatrix.needsUpdate = true; pegs.instanceColor.needsUpdate = true; }
    const hatG = merge([[new THREE.SphereGeometry(0.034, 24, 14, 0, Math.PI * 2, 0, Math.PI / 2).scale(1, 1.05, 1.1), M4(0, 0.012)], [new THREE.CylinderGeometry(0.043, 0.045, 0.006, 28).scale(1, 1, 1.15), M4(0, 0.012)],
      [new THREE.CylinderGeometry(0.03, 0.033, 0.006, 20).scale(1.1, 1, 1), M4(0, 0.011, 0.037)], [new THREE.TorusGeometry(0.0345, 0.0042, 8, 24, Math.PI).rotateY(Math.PI / 2).scale(1, 1.05, 1.1), M4(0, 0.013)]]);
    const HATS1 = F("jobs_hats")[1], HATN = HATS1 + 4, NGREY = 3, hats = new THREE.InstancedMesh(hatG, M.hat, HATN); hats.frustumCulled = false; hats.castShadow = true; RK.add(hats);
    const ghats = new THREE.InstancedMesh(hatG, Basic(0x8c96a2, { transparent: true, opacity: 0.28, depthWrite: false }), 16); ghats.frustumCulled = false; RK.add(ghats);
    // ── gain.5: the strongbox, shut; a row of forty small slots before it (ten lit); a lane leading away from it, to the sea ──
    const SB = new THREE.Group(); SB.position.set(...SBOX); Q.add(SB);
    SB.add(mesh(merge([[Box(1.0, 0.92, 0.8), M4()], [Box(1.06, 0.06, 0.86), M4(0, 0.92)], [Box(0.06, 0.12, 0.06), M4(-0.42, -0.1, 0.36)], [Box(0.06, 0.12, 0.06), M4(0.42, -0.1, 0.36)]]), M.safe));
    SB.add(mesh(merge([[Box(0.82, 0.74, 0.03), M4(0, 0.09, 0.41)], [new THREE.CylinderGeometry(0.11, 0.11, 0.05, 24).rotateX(Math.PI / 2), M4(0.1, 0.52, 0.44)], [Box(0.04, 0.22, 0.05), M4(-0.22, 0.36, 0.44)],
      [Box(0.04, 0.16, 0.06), M4(-0.4, 0.2, 0.43)], [Box(0.04, 0.16, 0.06), M4(-0.4, 0.62, 0.43)]]), Mat(0x9aa4b0, { roughness: 0.35, metalness: 0.5 })));
    { const e = new THREE.LineSegments(new THREE.EdgesGeometry(new THREE.BoxGeometry(1.06, 0.98, 0.86).translate(0, 0.46, 0)), new THREE.LineBasicMaterial({ color: 0xe6edf4, transparent: true, opacity: 0.85 })); SB.add(e); }
    const sbL = new THREE.PointLight(0xf2f4f8, 0, 5, 2); sbL.position.set(SBOX[0] - 0.4, QT + 1.9, SBOX[2] + 1.6); Q.add(sbL);
    const SLN = F("q_needed"), SLC = 10, SLP = 0.16, SLB = [SBOX[0] + 1.55, QT + 0.42, SBOX[2] + 0.55];   // the board: ten to a row, rows bottom-up
    const slotPos = (k) => [SLB[0] + ((k % SLC) - (SLC - 1) / 2) * SLP, SLB[1] + (Math.floor(SLN / SLC) - 1 - Math.floor(k / SLC)) * SLP + 0.12, SLB[2] + 0.03];
    const SLBRD = mesh(merge([[Box(SLC * SLP + 0.14, Math.ceil(SLN / SLC) * SLP + 0.1, 0.04), M4(SLB[0], SLB[1] + 0.07, SLB[2])], [Box(0.05, SLB[1] - QT + 0.1, 0.05), M4(SLB[0] - SLC * SLP / 2, QT, SLB[2] - 0.02)],
      [Box(0.05, SLB[1] - QT + 0.1, 0.05), M4(SLB[0] + SLC * SLP / 2, QT, SLB[2] - 0.02)]]), Mat(0x2c3542, { roughness: 0.8 })); Q.add(SLBRD);
    const slotG = new THREE.BoxGeometry(0.12, 0.12, 0.03);
    const sl0 = new THREE.InstancedMesh(slotG, Mat(0x66727f, { roughness: 0.9 }), SLN), sl1 = new THREE.InstancedMesh(slotG, Basic(0xfff0d8), SLN); [sl0, sl1].forEach((m) => { m.frustumCulled = false; Q.add(m); });
    for (let k = 0; k < SLN; k++) { tmpM0.makeTranslation(...slotPos(k)); sl0.setMatrixAt(k, tmpM0); } sl0.instanceMatrix.needsUpdate = true;
    const SLANE = (() => { const a = [SBOX[0] - 0.1, SBOX[2] + 0.75], c = [-1.6, 0.2], b = [-2.2, 9.5], n = 72, pos = [], tt = [], sd = [];
      const at = (t) => [(1 - t) * (1 - t) * a[0] + 2 * (1 - t) * t * c[0] + t * t * b[0], (1 - t) * (1 - t) * a[1] + 2 * (1 - t) * t * c[1] + t * t * b[1]];
      for (let i = 0; i <= n; i++) { const t = i / n, P = at(t), Q2 = at(Math.min(1, t + 0.01)), P0 = at(Math.max(0, t - 0.01)), tx = Q2[0] - P0[0], tz = Q2[1] - P0[1], l = Math.hypot(tx, tz) || 1, nx = -tz / l, nz = tx / l, w = 0.13;
        const y = P[1] < -0.2 ? QT + 0.014 : 0.03;
        [-1, 1].forEach((sg) => { pos.push(P[0] + nx * w * sg, y, P[1] + nz * w * sg); tt.push(t); sd.push(sg); }); }
      const idx = []; for (let i = 0; i < n; i++) { const k = 2 * i; idx.push(k, k + 1, k + 2, k + 1, k + 3, k + 2); }
      const g = new THREE.BufferGeometry(); g.setAttribute("position", new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute("aT", new THREE.Float32BufferAttribute(tt, 1)); g.setAttribute("aSide", new THREE.Float32BufferAttribute(sd, 1)); g.setIndex(idx);
      const Un = { uCol: { value: new THREE.Color(0.86, 0.9, 0.95) }, uK: { value: 0 }, uTime: { value: 0 }, uDir: { value: 1 } };
      const m = new THREE.Mesh(g, new THREE.ShaderMaterial({ uniforms: Un, vertexShader: WPATH_VS, fragmentShader: WPATH_FS, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide }));
      m.renderOrder = 2; m.frustumCulled = false; Q.add(m); return { m, U: Un }; })();
    // ore.1: the sealed card under the mast's lamps: a pale card with a seal
    const CARD = new THREE.Group(); CARD.position.set(MAST[0], QT + 1.55, MAST[2] + 0.5); Q.add(CARD);
    CARD.add(mesh(merge([[Box(0.6, 0.42, 0.02), M4()]]), Mat(0xe9e3d6, { roughness: 0.85 })));
    CARD.add(mesh(new THREE.CylinderGeometry(0.075, 0.075, 0.03, 20).rotateX(Math.PI / 2).translate(0.17, 0.12, 0.02), Mat(0x5a6472, { roughness: 0.4, metalness: 0.45 })));

    // ── the network, high above the quay ──
    const net = netDraw(THREE, sc, [0, NETY, 0], "studio");

    // ── every drawing: the numbers above, set on the objects ──
    // ═════════════ stage B2b: chapters 8 to 11 ═════════════
    // palm: the toll gate with two lanes (a stack of coins each: a coin half a percent of duty), two drums, the refinery column, the
    // two walls of a hundred tanks, drums rolling to the ship
    const TG = new THREE.Group(); TG.position.set(...TOLLP); Q.add(TG);
    TG.add(mesh(merge([[-1.4, 0, 1.4].map((x) => [Box(0.14, 1.3, 0.14), M4(x, 0, -0.5)])].flat().concat([[Box(1.3, 0.05, 0.1), M4(-0.7, 1.2, -0.5)], [Box(1.3, 0.05, 0.1), M4(0.7, 1.2, -0.5)]])), M.steel));
    TG.add(mesh(merge([[-0.7, 0.7].map((x) => [Box(0.5, 0.05, 0.42), M4(x * 0.55, 0, 0.25)])].flat()), M.slate));
    const coinP = new THREE.InstancedMesh(new THREE.CylinderGeometry(0.15, 0.15, 0.028, 22).translate(0, 0.014, 0), Mat(0xe2c07a, { roughness: 0.4, metalness: 0.35, emissive: 0x6b5526, emissiveIntensity: 0.35 }), 80); coinP.castShadow = true; coinP.frustumCulled = false; TG.add(coinP);
    const DRUMD = mesh(merge([[Cyl(0.28, 0.28, 0.72, 24), M4()], [Cyl(0.29, 0.29, 0.04, 24), M4(0, 0.22)], [Cyl(0.29, 0.29, 0.04, 24), M4(0, 0.46)]]), Mat(0x1a1410, { roughness: 0.45, metalness: 0.4 })); DRUMD.position.set(-1.02, 0, 0.3); TG.add(DRUMD);
    const DRUMC = mesh(merge([[Cyl(0.28, 0.28, 0.72, 24), M4()], [Cyl(0.29, 0.29, 0.04, 24), M4(0, 0.22)], [Cyl(0.29, 0.29, 0.04, 24), M4(0, 0.46)]]), Mat(0xd9e2ea, { roughness: 0.25, metalness: 0.15, transparent: true, opacity: 0.75 })); DRUMC.position.set(1.02, 0, 0.3); TG.add(DRUMC);
    const REFG = new THREE.Group(); REFG.position.set(...REFP); Q.add(REFG);
    REFG.add(mesh(merge([[Cyl(0.46, 0.5, 3.0, 24), M4()], [Cyl(0.5, 0.5, 0.08, 24), M4(0, 0.9)], [Cyl(0.5, 0.5, 0.08, 24), M4(0, 1.9)], [Cyl(0.24, 0.3, 0.5, 16), M4(0, 3.0)], [Cyl(0.3, 0.3, 1.1, 16), M4(1.1, 0)], [Cyl(0.3, 0.3, 1.1, 16), M4(-1.1, 0)]]), M.steel));
    const refB = [0.6, 1.5, 2.4].map((y) => { const b = new THREE.Mesh(new THREE.CylinderGeometry(0.485, 0.485, 0.16, 24, 1, true), Basic(0xffe6bf, { transparent: true, opacity: 0.15 })); b.position.y = y; REFG.add(b); return b; });
    const refL = new THREE.PointLight(0xffe2b8, 0, 7, 2); refL.position.set(REFP[0], QT + 2.2, REFP[2] + 1.6); Q.add(refL);
    const TWG = TWX.map((x) => { const g = new THREE.Group(); g.position.set(x, 0, TWZ); Q.add(g); const m = new THREE.InstancedMesh(new THREE.CylinderGeometry(0.145, 0.145, 0.3, 16), new THREE.MeshStandardMaterial({ roughness: 0.35, metalness: 0.2 }), TWN); m.frustumCulled = false; m.castShadow = true; g.add(m); return { g, m }; });
    const warmL = new THREE.PointLight(0xffb868, 0, 16, 1.6); warmL.position.set(TWX[0] - 0.4, QT + 3.2, TWZ + 4.2); Q.add(warmL);
    const tollL = new THREE.PointLight(0xfff0dc, 0, 9, 2); tollL.position.set(TOLLP[0], QT + 2.6, TOLLP[2] + 2.4); Q.add(tollL);
    const TJ = new THREE.Mesh(new THREE.BoxGeometry(1, 0.03, 0.03), Basic(0xf2f7fc, { transparent: true, opacity: 0.9 })); Q.add(TJ);
    const DR8 = new THREE.InstancedMesh(new THREE.CylinderGeometry(0.2, 0.2, 0.5, 18).rotateX(Math.PI / 2), M.drumW, 8); DR8.frustumCulled = false; DR8.castShadow = true; Q.add(DR8);
    // fuel and rice: two tankers drawn to length, the bill of coins, the seventeen tiles, the sacks
    const mkTanker = (L) => { const g = new THREE.Group(); Q.add(g); g.add(mesh(hullGeo(L, 1.6, 0.75), [Mat(0x54657c, { roughness: 0.6 }), Mat(0x2c4668, { roughness: 0.55, emissive: 0x0c1c34, emissiveIntensity: 1.0 })]));
      g.add(mesh(merge([[Box(0.75, 0.55, 1.1), M4(L / 2 - 0.55, 0.75)], [Box(0.45, 0.25, 0.8), M4(L / 2 - 0.55, 1.3)], [Cyl(0.16, 0.18, 0.5, 12), M4(L / 2 - 0.3, 1.5)], [Box(L - 2.6, 0.07, 0.1), M4(-0.6, 0.8)], ...Array.from({ length: Math.floor(L / 0.7) }, (_, k) => [Cyl(0.05, 0.05, 0.3, 8), M4(-L / 2 + 0.6 + k * 0.7, 0.75)])]), M.house));
      const gl = [sprite(0x8fc0ff, 0.42), sprite(0x8fc0ff, 0.42)]; gl[0].position.set(-L / 2 + 0.3, 1.1, 0); gl[1].position.set(L / 2 - 0.55, 1.9, 0); gl.forEach((x) => g.add(x)); return { g, gl, L }; };
    const TKR = [mkTanker(TK0), mkTanker(TK1)];
    const BILLC = new THREE.InstancedMesh(new THREE.CylinderGeometry(0.42, 0.42, 0.06, 28).translate(0, 0.026, 0), M.coin, 60); BILLC.frustumCulled = false; BILLC.castShadow = true; Q.add(BILLC);
    const TILES = [0, 1].map((w) => w), YT = F("tr2b_price_years"), tileY = Array.from({ length: F("tr2b_n_years") }, (_, k) => F("tr2b_y0") + k);
    const tileObjs = tileY.map((y, k) => { const g = new THREE.Group(); g.position.set(TLX0 + (k % 9) * TLP, QT, TLZ - (k < 9 ? TLR : 0)); Q.add(g); g.add(mesh(merge([[Box(0.86, 0.06, 0.9), M4()]]), Mat(0x202a36, { roughness: 0.8 })));
      const pl = YT.includes(y), m1 = mesh(tagGeo, pl ? Basic(0xfff0d6) : Mat(0x8a8477, { roughness: 0.9 })); m1.scale.setScalar(pl ? 1.9 : 0.8); m1.position.set(pl ? -0.02 : 0.2, pl ? 0.72 : 0.42, 0.05); g.add(m1);
      const tk = new THREE.Group(); tk.add(mesh(merge([[hullGeo(0.42, 0.17, 0.1), M4(0, 0)], [Box(0.09, 0.1, 0.12), M4(0.13, 0.1)], [Cyl(0.02, 0.02, 0.08, 8), M4(0.17, 0.2)]]), pl ? Mat(0x7a8592, { roughness: 0.8 }) : Basic(0x9fd0ff))); tk.scale.setScalar(pl ? 0.8 : 1.9); tk.position.set(pl ? -0.22 : -0.06, pl ? 0.12 : 0.36, 0.28); g.add(tk); return g; });
    const SACK = new THREE.InstancedMesh(new THREE.SphereGeometry(0.17, 12, 8), Mat(0xdccca8, { roughness: 0.85 }), 60); SACK.frustumCulled = false; SACK.castShadow = true; Q.add(SACK);
    // a board with words painted on it (a canvas drawn once the fonts are there), for what must be read on a thing in the place
    const paintBoard = (w, h, draw, o) => { o = o || {}; const c = document.createElement("canvas"); c.width = 1024; c.height = Math.round(1024 * h / w);
      const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8;
      const front = new THREE.MeshStandardMaterial({ map: t, roughness: 0.7, emissive: 0xffffff, emissiveMap: t, emissiveIntensity: o.em == null ? 0.3 : o.em }), flat = o.flat ? Basic(0xffffff, { map: t }) : null, side = Mat(o.side || 0x2a2118, { roughness: 0.9 });
      const m = new THREE.Mesh(new THREE.BoxGeometry(w, h, 0.05), [side, side, side, side, flat || front, side]); if (flat) flat.color.setScalar(o.flat); let ok = false;
      const upd = () => { if (ok) return; ok = !document.fonts || document.fonts.check("700 40px " + PFONT); const x = c.getContext("2d"); draw(x, c.width, c.height); t.needsUpdate = true; };
      upd(); return { m, front, upd }; };
    const PFONT = '"IBM Plex Sans", "Helvetica Neue", Arial, sans-serif';
    const lines2 = (x, W, H, ls, fs, col, y0) => { x.font = "700 " + fs + "px " + PFONT; x.fillStyle = col; x.textAlign = "center"; x.textBaseline = "middle"; ls.forEach((l, k) => x.fillText(l, W / 2, (y0 == null ? H / 2 : y0) + (k - (ls.length - 1) / 2) * fs * 1.16)); };
    // ── the gauging shed: timber walls of boards, a board floor, posts, a front beam and rafters, one hanging work lamp ──
    const SHG = new THREE.Group(); Q.add(SHG);
    { const WD = [0x6e563d, 0x5d4933, 0x7b6246].map((c) => Mat(c, { roughness: 0.92 })), P3 = [[], [], []], W = SH.x1 - SH.x0, DZ = SH.z1 - SH.z0, hs = (k) => Math.abs(Math.sin(k * 12.9898) * 43758.5453) % 1;
      for (let k = 0; k < 26; k++) P3[Math.floor(hs(k + 1) * 3)].push([Box(W / 26 - 0.014, SH.y - 0.02 - 0.05 * hs(k + 70), 0.05), M4(SH.x0 + (k + 0.5) * W / 26, QT, SH.z0)]);
      [SH.x0, SH.x1].forEach((x, q) => { for (let k = 0; k < 20; k++) P3[Math.floor(hs(k + 200 + q * 50) * 3)].push([Box(0.05, SH.y - 0.03 * hs(k), (DZ - 0.3) / 20 - 0.014), M4(x, QT, SH.z0 + (k + 0.5) * (DZ - 0.3) / 20)]); });
      for (let k = 0; k < 18; k++) P3[Math.floor(hs(k + 400) * 3)].push([Box(W / 18 - 0.012, 0.03, DZ), M4(SH.x0 + (k + 0.5) * W / 18, QT, (SH.z0 + SH.z1) / 2)]);
      P3.forEach((pp, k) => { const m = mesh(merge(pp), WD[k]); m.castShadow = false; SHG.add(m); });
      const fr = [[SH.x0, SH.z1], [SH.x1, SH.z1], [SH.x0 + 0.1, SH.z0 + 0.1], [SH.x1 - 0.1, SH.z0 + 0.1]].map(([x, z]) => [Box(0.18, SH.y, 0.18), M4(x, QT, z)]);
      fr.push([Box(W + 0.3, 0.2, 0.18), M4(SH.cx, QT + SH.y - 0.2, SH.z1)], [Box(W, 0.14, 0.1), M4(SH.cx, QT + 2.3, SH.z0 + 0.08)]);
      for (let k = 0; k < 6; k++) fr.push([Box(0.1, 0.18, DZ), M4(SH.x0 + (k + 0.5) * W / 6, QT + SH.y - 0.2, (SH.z0 + SH.z1) / 2)]);
      const fm = mesh(merge(fr), Mat(0x4b3b2a, { roughness: 0.95 })); fm.castShadow = false; SHG.add(fm);
      const rf = mesh(merge([[Box(W + 0.5, 0.06, DZ + 0.4), M4(SH.cx, QT + SH.y, (SH.z0 + SH.z1) / 2)]]), Mat(0x3a3f46, { roughness: 0.85, metalness: 0.2 })); rf.castShadow = false; SHG.add(rf);
      SHG.add(mesh(merge([[Box(0.014, 0.3, 0.014), M4(SH.cx, QT + SH.y - 0.3, -1.8)], [new THREE.ConeGeometry(0.24, 0.17, 28, 1, true), M4(SH.cx, QT + SH.y - 0.34, -1.8)]]), M.dark));
      const blb = new THREE.Mesh(new THREE.SphereGeometry(0.06, 16, 12), Basic(0xffe6bf)); blb.position.set(SH.cx, QT + SH.y - 0.43, -1.8); SHG.add(blb);
      const bg = sprite(0xffdba6, 0.5); bg.position.copy(blb.position); bg.material.opacity = 0.32; SHG.add(bg); }
    const shL = new THREE.PointLight(0xffdcae, 0, 6.5, 1.5); shL.position.set(SH.cx, QT + SH.y - 0.6, -1.8); Q.add(shL);             // the lamp's own pool, on the floor and the beams
    const shF = new THREE.PointLight(0xfff0dc, 0, 16, 0.5); shF.position.set(SH.cx, QT + 2.3, 3.4); Q.add(shF);                        // the fill: nearly the same on all five groups
    const hs2 = (k) => Math.abs(Math.sin(k * 78.233 + 1.7) * 43758.5453) % 1;
    // said.1: five loose bundles, all the same (too many, too close to count), each hung from a post under its board
    const bunG = [[], []]; for (let k = 0; k < 26; k++) { const m = new THREE.Matrix4().compose(new THREE.Vector3((hs2(k + 4) - 0.5) * 0.05, -0.1 - 0.05 * hs2(k + 40), (k - 12.5) * 0.017), new THREE.Quaternion().setFromEuler(new THREE.Euler((hs2(k + 9) - 0.5) * 0.1, (hs2(k + 20) - 0.5) * 0.3, (hs2(k + 60) - 0.5) * 0.17)), new THREE.Vector3(1.05, 1.05, 1.05)); bunG[0].push([tagBody, m]); if (k % 3 === 1) bunG[1].push([tagStr, m]); bunG[1].push([new THREE.TorusGeometry(0.035, 0.015, 8, 18).translate(0, -0.165, 0), m]); }
    bunG[1].push([new THREE.TorusGeometry(0.1, 0.014, 10, 26).rotateY(Math.PI / 2).scale(1, 1, 2.1), M4(0, -0.12)]);
    const bunB = merge(bunG[0]), bunS = merge(bunG[1]);
    const GRPS = F("claims_groups").map((nm, k) => { const g = new THREE.Group(); g.position.set(GRX[k], QT, GRZ); SHG.add(g);
      g.add(mesh(merge([[Box(0.12, 2.95, 0.12), M4()], [Box(0.06, 0.06, 0.34), M4(0, 2.12, 0.2)], [Box(0.36, 0.06, 0.36), M4()]]), Mat(0x55422e, { roughness: 0.95 })));
      const nm2 = nm.replace("tickets of", "tickets (candidate pairs) of"), big = nm2 !== nm, ws = nm2.split(" "), ls = [""]; ws.forEach((w) => { const c = (ls[ls.length - 1] + " " + w).trim(); if (c.length > (big ? 17 : 15) && ls[ls.length - 1]) ls.push(w); else ls[ls.length - 1] = c; });
      const b = paintBoard(1.26, 0.66, (x, W, H) => { x.fillStyle = "#2d2318"; x.fillRect(0, 0, W, H); x.strokeStyle = "rgba(255,240,214,0.05)"; for (let q = 0; q < 14; q++) { x.lineWidth = 2 + (q % 3); x.beginPath(); x.moveTo(0, (q + 0.4) * H / 14); x.bezierCurveTo(W * 0.3, (q + 0.1) * H / 14, W * 0.6, (q + 0.9) * H / 14, W, (q + 0.5) * H / 14); x.stroke(); }
        x.fillStyle = "#8f8678"; [[0.04, 0.1], [0.96, 0.1], [0.04, 0.9], [0.96, 0.9]].forEach(([a, c2]) => { x.beginPath(); x.arc(a * W, c2 * H, 11, 0, 7); x.fill(); }); lines2(x, W, H, ls, big ? 104 : 118, "#f0e7d4"); }, { flat: 0.74 });
      b.m.position.set(0, 2.62, 0.09); g.add(b.m);
      const bn = new THREE.Group(); bn.position.set(0, 2.16, 0.34); bn.scale.setScalar(0.82); g.add(bn); bn.add(mesh(bunB, tagMM)); bn.add(mesh(bunS, strMM)); return { g, b, bn }; });
    // said.2: one wire that folds back through the shed, three runs, sagging between its hooks; the 123 tags on it in order of date
    const ALLN = F("n_claims"), FW = { x0: -21.45, x1: -15.05, z: [-6.6, -5.75, -4.9], y: [3.2, 2.62, 2.04].map((y) => QT + y) };
    const WUP = (y) => lerp(y, QT + 3.4 - 0.07 * (QT + 3.2 - y), Math.min(1, PQ.wup));
    const foldAt = (u) => { const r = Math.min(2, Math.floor(u * 3)), f = u * 3 - r, ff = r % 2 ? 1 - f : f, sp = (ff * 4) % 1; return [lerp(lerp(FW.x0, FW.x1, ff), lerp(-21.3, -16.9, ff), Math.min(1, PQ.wup)), WUP(FW.y[r] - 0.1 * 4 * sp * (1 - sp)), FW.z[r] - 0.35 * Math.min(1, PQ.wup)]; };
    const foldG = (() => { const pts = []; for (let r = 0; r < 3; r++) for (let q = 0; q <= 40; q++) { const ff = q / 40, sp = (ff * 4) % 1; pts.push(new THREE.Vector3(lerp(FW.x0, FW.x1, r % 2 ? 1 - ff : ff), FW.y[r] - 0.1 * 4 * sp * (1 - sp), FW.z[r])); } return new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts, false, "catmullrom", 0), 360, 0.011, 6); })();
    const FOLD = mesh(foldG, M.steel); SHG.add(FOLD);
    const TALL = new THREE.InstancedMesh(tagBody, tagMM, ALLN), TALLS = new THREE.InstancedMesh(tagStr, strMM, ALLN); [TALL, TALLS].forEach((m) => { m.frustumCulled = false; SHG.add(m); }); TALL.castShadow = true;
    // the display: three sagging wires, nine tags each, in order of date (left to right, the top one first)
    const RW3 = { x0: -21.35, dx: 0.575, y: [3.0, 2.15, 1.3].map((y) => QT + y), z: [-4.0, -3.75, -3.5] };
    const rowAt = (k) => { const r = Math.floor(k / 9), f = (k % 9) / 8; return [RW3.x0 + (k % 9) * RW3.dx, RW3.y[r] - 0.16 * 4 * f * (1 - f), RW3.z[r]]; };
    const ROWW = mesh(merge([0, 1, 2].map((r) => { const pts = []; for (let q = 0; q <= 24; q++) { const f = q / 24; pts.push(new THREE.Vector3(lerp(RW3.x0 - 0.35, RW3.x0 + 8 * RW3.dx + 0.35, f), RW3.y[r] - 0.16 * 4 * f * (1 - f) + 0.005, RW3.z[r])); } return [new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), 60, 0.009, 6), M4()]; })), M.steel); SHG.add(ROWW);
    const T27 = F("tags_27"), T27O = T27.map((t, k) => { const g = new THREE.Group(); SHG.add(g); g.add(mesh(tagBody, tagMM)); g.add(mesh(tagStr, strMM));
      const c = new THREE.Group(); c.position.set(0, -0.28, 0); g.add(c); c.add(new THREE.Mesh(new THREE.BoxGeometry(0.2, 0.085, 0.055), Basic(t.match ? 0x2fa9c2 : 0xc4c9ce))); c.visible = false; return { g, c, t }; });
    // the gauge on its bench: a slot between two jaws; a band of light at each edge, 5% of the slot's width either side of the count's edge
    const GAUGE = new THREE.Group(); GAUGE.position.set(GGP[0], QT, GGP[2]); SHG.add(GAUGE);
    { const hw = 0.17 * GGS, mg = F("claims_rule_pct") / 100;
      GAUGE.add(mesh(merge([[Box(1.5, 0.08, 0.8), M4(0, 0.95)], ...[[-0.65, -0.3], [0.65, -0.3], [-0.65, 0.3], [0.65, 0.3]].map(([x, z]) => [Box(0.09, 0.95, 0.09), M4(x, 0, z)]), [Box(1.2, 1.3, 0.06), M4(0, 1.03, -0.12)], [Box(0.1, 0.1, 0.3), M4(0, 2.22, -0.02)]]), Mat(0x6a5239, { roughness: 0.92 })));
      GAUGE.add(mesh(merge([-1, 1].map((q) => [Box(0.13, 1.02, 0.12), M4(q * (hw * (1 + mg) + 0.067), 1.05, 0)])), M.steel)); }
    const gBand = [-1, 1].map((q) => { const hw = 0.17 * GGS, mg = F("claims_rule_pct") / 100, b = new THREE.Mesh(new THREE.BoxGeometry(2 * hw * mg, 0.98, 0.02), Basic(0xfff0d0, { transparent: true, opacity: 0.8, depthWrite: false })); b.position.set(q * hw, 1.55, 0.075); GAUGE.add(b); b.renderOrder = 6; return b; });
    const GTAG = new THREE.Group(); SHG.add(GTAG); GTAG.add(mesh(tagBody, tagMM)); GTAG.add(mesh(tagStr, strMM));
    // said.5's end: three stands on the quay, a matched tag hung on each (the first three different counts by date): beside a gate only where the
    // tag's count is that gate's own count, else by itself
    const GATECT = ["chapter 75", "the nickel chain with nickel ore"];
    const DUOI = F("tags_duo"); DUOI.forEach((k) => { if (GATECT.indexOf(T27[k].count) < 0) throw new Error("said.5: a 2025 tag's count is no gate's: " + T27[k].count); });
    const B3P = DUOI.map((k) => { const g = GATECT.indexOf(T27[k].count); return [GTX[g], QT + 1.62, GTZ + 0.16]; });
    // close.3-4: the standing sign: the question and the page's words; its second line lights when it is said
    const SIGN = new THREE.Group(); SIGN.position.set(3.3, QT, -4.2); SIGN.scale.setScalar(0.78); Q.add(SIGN); SIGN.add(mesh(merge([[Box(0.1, 7.0, 0.1), M4(-2.1)], [Box(0.1, 7.0, 0.1), M4(2.1)]]), M.steel));
    const sgT = paintBoard(4.7, 1.3, (x, W, H) => { x.fillStyle = "#0E1A24"; x.fillRect(0, 0, W, H); lines2(x, W, H, SIGN_A, 74, "#E6EEF6"); }, { side: 0x0b141c }), sgB = paintBoard(4.7, 1.3, (x, W, H) => { x.fillStyle = "#0E1A24"; x.fillRect(0, 0, W, H); lines2(x, W, H, SIGN_B, 74, "#E6EEF6"); }, { side: 0x0b141c });
    sgT.m.position.set(0, 6.4, 0.1); sgB.m.position.set(0, 6.4, 0.1); SIGN.add(sgT.m, sgB.m);
    SIGN.add(mesh(merge([[Box(4.82, 0.06, 0.08), M4(0, 7.05, 0.1)], [Box(4.82, 0.06, 0.08), M4(0, 5.72, 0.1)], [Box(0.06, 1.36, 0.08), M4(-2.38, 5.72, 0.1)], [Box(0.06, 1.36, 0.08), M4(2.38, 5.72, 0.1)]]), M.steel));
    // ore.5: the two posts of the US Geological Survey's plaque
    const UPOST = mesh(merge([[Box(0.07, 2.85, 0.07), M4(-0.9)], [Box(0.07, 2.85, 0.07), M4(0.9)]]), M.steel); UPOST.position.set(-11.9, QT, -6.72); UPOST.rotation.y = -26 * Math.PI / 180; Q.add(UPOST);
    const GTS = GTX.map((x, k) => { const g = new THREE.Group(); g.position.set(x, QT, GTZ); Q.add(g); const w = GTW[k], mt = k === 2 ? Mat(0x8a97a6, { transparent: true, opacity: 0.6, roughness: 0.8 }) : M.steel;
      g.add(mesh(merge([[Box(0.14, 1.6, 0.14), M4(-w / 2, 0)], [Box(0.14, 1.6, 0.14), M4(w / 2, 0)], [Box(w + 0.3, 0.18, 0.2), M4(0, 1.6)]]), mt)); return g; });
    // (nickel plates through both gates; pig-iron and ferronickel ingots and stainless coils through the wide one only)
    const GOOD = [new THREE.BoxGeometry(0.3, 0.05, 0.24), ingotG.clone().scale(1.5, 1.6, 1.5), new THREE.TorusGeometry(0.14, 0.07, 10, 20).translate(0, 0.2, 0)].map((gm, k) => { const m = new THREE.InstancedMesh(gm, [Mat(0xd2d9df, { roughness: 0.3, metalness: 0.6 }), M.npi, M.coil][k], 16); m.frustumCulled = false; m.castShadow = true; Q.add(m); return m; });
    const GLASS3 = glassCol(GBW, GBH * (F("chain72_2025") / 1e9), GBW); GLASS3.position.set(GBX[2], QT, GBZ); Q.add(GLASS3);
    // close.4: four grey outlines beside the mast, named as they are said
    const O4 = [0, 1, 2, 3].map((k) => { const g = glassCol(0.62, 1.1, 0.5); g.position.set(-0.1 + k * 1.95, QT, -2.4); Q.add(g); return g; });
    const tmpM = new THREE.Matrix4(), cc0 = new THREE.Color(), RISEC = new THREE.Color(1.5, 1.2, 0.72), e3b = new THREE.Euler(), q3b = new THREE.Quaternion();
    return function (camera) {
      const netOn = NS.show > 0.5;
      BLOOM.studio = netOn ? { k: NS.bloomK, t: NS.bloomT } : { k: QS.bloomK, t: null };
      Q.visible = !netOn && QS.show > 0.5;
      if (floor) floor.visible = !netOn; if (pool) pool.visible = !netOn;
      if (netOn) { sc.background.setHex(0x010207); if (sc.fog) sc.fog.color.setHex(0x010207); }
      lit.forEach(([p, k]) => (p.intensity = Q.visible ? k : 0));
      net(camera, NS);
      if (!Q.visible) { Object.values(SHIP).forEach((s) => { s.pl.intensity = 0; s.pl2.intensity = 0; }); fLight.intensity = 0; return; }
      // ships
      ["L", "R"].forEach((sd) => { const s = SHIP[sd], st = sd === "L" ? QS.shipL : QS.shipR, k = st.lights;
        MOOR[sd === "L" ? 0 : 1].visible = Math.abs(st.x) < 0.05; s.g.position.set((sd === "L" ? -SHX : SHX) + st.x, 0, SHZ); s.winMat.opacity = 0.12 + 0.88 * k;
        s.glows.forEach((g, j) => (g.material.opacity = k * (j < 2 ? 0.9 : 0.75))); s.pl.intensity = 34 * k; s.pl2.intensity = 18 * k; });
      drawDeck("L"); drawDeck("R");
      // cranes
      ["L", "R"].forEach((sd) => { const c = CR[sd], st = QS.crane[sd], cy = st.hy + QT, cx = c.cx + st.dx; c.g.position.x = 0;
        c.frame.position.x = st.dx; c.legs.position.x = st.dx; c.legs.visible = st.legs !== 0; c.fl.forEach((f2, k) => (f2.position.x = c.cx + (k ? 0.5 : -0.5) + st.dx)); c.lamp.position.x = c.cx + st.dx;
        c.trolley.position.set(cx, c.H, st.tz); c.spreader.position.set(cx, cy + CHT + 0.03, st.tz);
        const top = c.H - 0.45, bot = cy + CHT + 0.1; c.cables.position.set(cx, bot, st.tz); c.cables.scale.set(1, Math.max(0.01, top - bot), 1);
        c.box2.visible = c.box2lid.visible = st.carry > 0.5; c.box2.position.set(cx, cy, st.tz); c.box2lid.position.set(cx, cy + CHT, st.tz);
        c.box2.material.color.copy(DIMC).lerp(LITC[sd], st.tone);
        // (a crane's lamps burn while it works; parked, they are out: no flare over the decks from above)
        const work = 1 - clamp01(Math.abs(st.dx) / 2.0); c.fl.forEach((s) => (s.material.opacity = 0.32 * work)); c.lamp.intensity = 5 * work * (Q.visible ? 1 : 0); });
      // trucks
      QS.trucks.forEach((st, k) => { const t = TRK[k]; t.g.visible = st.on > 0.01; t.g.position.set(st.x, QT, st.z); t.g.rotation.y = st.rot * Math.PI / 180;
        t.c.visible = t.cl.visible = st.carry > 0.5; t.c.material.color.copy(DIMC).lerp(k === 0 ? LITC.L : LITC.R, st.tone); t.hl.forEach((s) => (s.material.opacity = 0.85 * st.on)); });
      // lamps
      LAMPS.forEach((Lp, i) => { const s = QS.lamps[i];
        const on = Math.max(s.lit, s.white), dc = camera ? camera.position.distanceTo(Lp.g.position) : 20, cap = (b) => Math.min(b, 0.085 * dc);
        Lp.tg.scale.setScalar(cap(2.6)); Lp.tw.scale.setScalar(cap(2.2)); Lp.fh.scale.setScalar(cap(2.4)); Lp.pt.scale.setScalar(cap(3.0)); Lp.warm.scale.setScalar(cap(1.7));
        Lp.lens.material.opacity = s.lit; Lp.tg.material.opacity = 0.85 * s.lit; Lp.warm.material.opacity = 0.5 * s.warm * (1 - on); Lp.wl.material.opacity = 0.2 * s.warm * (1 - on); Lp.pt.material.opacity = 0.22 * s.point;
        Lp.lw.material.opacity = 0.92 * s.white * (1 - s.lit); Lp.tw.material.opacity = 0.62 * s.white * (1 - s.lit);
        Lp.fr.material.opacity = 0.75 * s.frost; Lp.fh.material.opacity = 0.35 * s.frost; });
      // the furnace
      { const f = QS.furnace + QS.flare, sm = NK.fsm; molten.material.color.setRGB(1.0 * (0.4 + 0.6 * f), 0.8 * (0.4 + 0.55 * f), 0.52 * (0.4 + 0.5 * f));
        if (sm > 0) molten.material.color.lerp(cc0.setRGB(0.95, 0.52, 0.16), sm * 0.85);
        molten.scale.setScalar(1 - 0.55 * sm); molten.position.y = QT + 1.26 - 0.0 * sm;
        fglow.material.opacity = Math.min(0.5, 0.2 + 0.4 * f) * (1 - 0.35 * sm); fglow.scale.setScalar((1.5 + 0.6 * f) * (1 - 0.5 * sm)); fglow.position.y = QT + 1.7 - 0.3 * sm;
        fLight.intensity = (6 + 24 * f) * (1 - 0.3 * sm); }
      { const K = QS.key; keyL.position.set(K.x, K.y, K.z); keyL.distance = K.d; keyL.intensity = K.k; }
      // the loader's swing (ore.2): its legs go as it turns from the ship to the furnace; the ore runs on along it
      { const k = NK.swing; if (LOADER.lm) LOADER.lm.visible = k < 0.001;
        if (k > 0.001) { const E = swingTo(k); LOADER.g.lookAt(E); LOADER.g.scale.set(1, 1, LOADER.A.distanceTo(E) / LOADER.L); LOADER.E = E; }
        else { LOADER.g.lookAt(LOADER.B); LOADER.g.scale.set(1, 1, 1); LOADER.E = null; } }
      // ore on the belts; ingots out
      { const o = QS.ore; TOFURN.g.visible = o.smelt > 0.01; let n = 0;
        const run = (B, k, cnt) => { for (let q = 0; q < cnt; q++) { const u = ((o.run * 0.22 + q / cnt) % 1); const P = B.A.clone().lerp(B.E || B.B, u); tmpM.compose(P.add(new THREE.Vector3(0, 0.12, 0)), qI, s3.set(k, k, k)); lumps.setMatrixAt(n++, tmpM); } };
        run(LOADER, o.load, 22); run(TOFURN, o.smelt, 22); for (; n < 48; n++) { tmpM.makeScale(0, 0, 0); lumps.setMatrixAt(n, tmpM); } lumps.instanceMatrix.needsUpdate = true;
        for (let q = 0; q < 12; q++) { const k = clamp01(o.ingots * 12 - q); tmpM.compose(v3.set(FURN[0] + 1.1 + (q % 4) * 0.34, QT + Math.floor(q / 4) * 0.1, FURN[2] + 1.1 + Math.floor(q / 4) * 0.02), qI, s3.set(k, k, k)); ingots.setMatrixAt(q, tmpM); }
        ingots.instanceMatrix.needsUpdate = true; boom.rotation.z = -(1 - o.barrier) * Math.PI / 2 * 0.98; }
      // the still: the drum tips, bottles appear
      { const s = QS.still; sdrum.rotation.z = -s.pour * 1.1;
        { const th = -s.pour * 1.1, mx = sdrum.position.x + 0.16 * Math.cos(th) - 0.42 * Math.sin(th), my = sdrum.position.y + 0.16 * Math.sin(th) + 0.42 * Math.cos(th), fx = STILL[0] - 0.33, fy = QT + 0.47;
          const L = Math.hypot(fx - mx, fy - my); pourS.visible = s.pour > 0.7; pourS.position.set(mx, my, STILL[2] + 0.05); pourS.scale.set(1, Math.max(0.01, L), 1); pourS.rotation.z = Math.atan2(fx - mx, -(fy - my)); } for (let q = 0; q < 8; q++) { const k = clamp01(s.bottles * 8 - q) * s.on; tmpM.compose(v3.set(STILL[0] + 0.5 + (q % 4) * 0.16, QT + 0.5, STILL[2] + 0.1 + Math.floor(q / 4) * 0.16), qI, s3.set(k, k, k)); bottles.setMatrixAt(q, tmpM); }
        bottles.instanceMatrix.needsUpdate = true; }
      cface.material.opacity = 0.18 + 0.75 * QS.clock; CLKM.visible = cface.visible = QS.clk > 0.5;
      // the older ships, passing in silhouette
      OLDS.visible = QS.olds.on > 0.01; OLDS.position.set(lerp(30, -34, QS.olds.k), 0, 8.2); OLDL.forEach((sp) => (sp.material.opacity = 0.85 * QS.olds.on)); oldRim.intensity = 7 * QS.olds.on;
      // the log ramp, its logs, the barrier, the old ship; the mill, its presses and sheets
      { const g = QS.logs; LOG.visible = g.on > 0.01; lboom.rotation.z = (1 - g.barrier) * Math.PI / 2 * 0.98;
        for (let q = 0; q < 16; q++) { const u = ((g.roll * 0.18 + q / 16) % 1), stop = g.barrier > 0.5 ? Math.min(u, 0.42 - (q % 4) * 0.03) : u;
          const P = new THREE.Vector3(RAMPX, lerp(QT + 1.0, 0.24, stop), lerp(-6.0, 0.6, stop)); tmpM.compose(P, new THREE.Quaternion().setFromEuler(new THREE.Euler(stop * 30, 0, 0)), s3.set(g.on, g.on, g.on)); logs.setMatrixAt(q, tmpM); }
        logs.instanceMatrix.needsUpdate = true; oldShip.visible = g.ship > 0.01;
        const m = QS.mill; MILLG.visible = m.on > 0.01; MILLG.position.y = (m.on - 1) * 2.5;
        for (let q = 0; q < 8; q++) { const k = clamp01(m.presses - q); tmpM.compose(v3.set(PRESSX + (q % 4) * 0.62, QT, q < 4 ? -8.45 : -9.0), qI, s3.set(k, k, k)); press.setMatrixAt(q, tmpM); veneer.setMatrixAt(q, tmpM); }
        press.instanceMatrix.needsUpdate = true; veneer.instanceMatrix.needsUpdate = true;
        for (let q = 0; q < 24; q++) { const k = clamp01(m.sheets * 24 - q), mv = clamp01(m.load * 24 - q);
          const P = v3.set(lerp(PRESSX + 2.6, RAMPX, mv), QT + (q % 12) * 0.036 + mv * 0.3, lerp(-8.6 + Math.floor(q / 12) * 0.55, 2.9, mv)); tmpM.compose(P, qI, s3.set(k * (1 - mv * 0.999), k, k)); sheets.setMatrixAt(q, tmpM); }
        sheets.instanceMatrix.needsUpdate = true; }
      // history.6's beam: the two covered loads appear together; the beam tips by a fixed small angle
      { const t = QS.trays; TRAYG.visible = t.on > 0.01; const an = -0.13 * t.tip; TRBEAM.rotation.z = an;
        TRSIDE.forEach((g, k) => { const d = (k ? 1 : -1) * 1.0; g.position.set(TRM[0] + d * Math.cos(an), TRM[1] + d * Math.sin(an) + 0.03, TRM[2]); g.scale.setScalar(Math.max(0.001, clamp01(t.load))); }); }
      // the factory sheds rise; things ride their belts to the quay
      { const s = QS.sheds; SHEDG.visible = s.on > 0.01; SHEDG.scale.set(1, Math.max(0.001, s.on), 1);
        for (let q = 0; q < 18; q++) { const b = q % 3, u = ((s.run * 0.16 + Math.floor(q / 3) / 6) % 1); tmpM.compose(v3.set(SHEDS[b], 0.42, 0.85 + u * 2.4), qI, s3.set(s.on, s.on, s.on)); goods.setMatrixAt(q, tmpM); }
        goods.instanceMatrix.needsUpdate = true; }
      PDRUM.visible = QS.pdrum > 0.01; PDRUM.scale.setScalar(Math.max(0.001, QS.pdrum)); PTAGG.scale.setScalar(Math.max(0.001, QS.ptag)); PTAGG.rotation.z = Math.sin(QS.tags.t * 0.9) * 0.03;
      CRATEM.visible = QS.crate > 0.01; CRATEM.scale.setScalar(Math.max(0.001, QS.crate));
      H8G.visible = QS.h8.on > 0.01; H8G.scale.setScalar(Math.max(0.001, QS.h8.on)); ptag.rotation.z = 0.12 + Math.sin(QS.tags.t * 1.1) * 0.06;
      // the gates: each truck passes its gate in turn; the light sweeps it and the gate's lamp blinks as it is counted
      { const G2 = QS.gate; Object.values(GATES).forEach((gt) => { gt.g.visible = G2.on > 0.01; gt.g.scale.set(1, Math.max(0.001, G2.on), 1); gt.beam.material.opacity = 0; gt.flash.material.opacity = 0; });
        GTRK.forEach((tr) => { const gt = GATES[tr.side], u = ((G2.run * 0.2 + tr.ph) % 1), dir = tr.side === "L" ? -1 : 1, x = gt.x + dir * lerp(-3.2, 3.2, u);
          tr.g.visible = G2.on > 0.5; tr.g.position.set(x, QT, LANEZ); tr.g.rotation.y = dir < 0 ? Math.PI : 0; tr.hl.material.opacity = 0.8 * G2.on;
          const near = Math.max(0, 1 - Math.abs(x - gt.x) / 0.5); if (G2.on > 0.5 && near > 0) { gt.beam.material.opacity = Math.max(gt.beam.material.opacity, 0.55 * near); gt.flash.material.opacity = Math.max(gt.flash.material.opacity, 0.9 * near); } }); }
      BARGE.visible = QS.barge.k > 0.001; BARGE.position.set(JETTY[0] + 1.25, 0, lerp(14, 1.65, QS.barge.k)); BARGE.rotation.y = Math.PI / 2; bglow.forEach((s) => { s.material.opacity = 0.4 * Math.min(1, QS.barge.k * 3); s.scale.setScalar(0.42); }); bpl.intensity = 5 * NK.bpl * Math.min(1, QS.barge.k * 3);
      // the tags on the wire: swaying; clips closing on the ones that match; one dropped
      { const g = QS.tags; TAGG.visible = g.on > 0.01; TAGG.position.y = (g.on - 1) * 3; let m2 = 0;
        tagM9.emissiveIntensity = 0.3 * (1 - 0.8 * g.lit); tagM9.color.setHex(0xd0b07c).multiplyScalar(1 - 0.34 * g.lit); tagM9L.emissiveIntensity = 0.3 + 0.25 * g.lit;
        TAGO.forEach((o, k) => { o.g.rotation.x = Math.sin(g.t * 1.3 + k * 0.9) * 0.18; o.g.rotation.z = Math.sin(g.t * 0.9 + k * 1.7) * 0.05;
          if (o.match) { const kk = clamp01(g.clips - m2); o.clip.scale.setScalar(Math.max(0.001, kk)); o.clip.position.y = -0.225; m2++; }
          o.g.visible = !(k === TAGO.length - 1 && g.drop > 0.5); }); }
      WLANE.forEach((w, k) => { w.U.uK.value = QS.lane * (k ? 0.8 : 0.62); w.U.uTime.value = QS.tags.t; });
      // today.4's fuel blocks: up off the decks, over the quay, opened into what they are
      { const f = QS.fuel, lift = f.lift;
        fuelBlocks.forEach((m, k) => { const open = k ? f.openM : f.openX, show = lift > 0.001 && open < 0.999; m.visible = show; if (!show) return; const side = k ? "R" : "L";
          for (let q = 0; q < 16; q++) { const [x, y, z] = slotW(side, q), b = q % 4, r = Math.floor(q / 4), tx = FUELP[0] + (k ? 1.4 : -1.4) + (b - 1.5) * 0.66, tz = FUELP[2] + (r - 1.5) * 0.31;
            const e = lift * lift * (3 - 2 * lift), P = v3.set(lerp(x, tx, e), lerp(y, QT + 0.75 + Math.floor(q / 8) * 0.29, e) + Math.sin(Math.PI * e) * 1.5, lerp(z, tz, e)), sc3 = 1 - open;
            tmpM.compose(P, qI, s3.set(sc3, sc3, sc3)); m.setMatrixAt(q, tmpM); } m.instanceMatrix.needsUpdate = true; });
        FUEL.visible = f.openX + f.openM > 0.001; [[coalHeap, f.openX], [gasTank, f.openX], [refTank, f.openM], [crudeTank, f.openM]].forEach(([o, op], k) => o.scale.setScalar(Math.max(0.001, clamp01(op * 1.3 - (k % 2) * 0.12))));
        pumpLights.forEach((s) => (s.material.opacity = 0.55 * f.openM)); fuelLight.intensity = 7 * Math.max(f.openX, f.openM); }
      wdoor.visible = QS.wdoor > 0.05; wdoor.material.color.setRGB(1.0 * QS.wdoor, 0.886 * QS.wdoor, 0.69 * QS.wdoor);
      // ═════ stage B2: the nickel chapters' pieces ═════
      // the smelter's two lines (ore.3, gain.1)
      { const on = NK.lines; LN.visible = on > 0.01; LN.scale.y = Math.max(0.001, Math.min(1, on)); LN.position.y = (1 - Math.min(1, on)) * -0.2;
        if (LN.visible) { const r = NK.lrun, span = LX1 - LX0 - 0.5;
          for (let k = 0; k < 6; k++) { const u = (r * 0.12 + k / 6) % 1; tmpM.compose(v3.set(LX0 + 0.25 + u * span, BTOP, L1Z), qI, s3.set(1, 1, 1)); l1ing.setMatrixAt(k, tmpM); }
          l1ing.instanceMatrix.needsUpdate = true;
          FNI.visible = NK.fn >= 0 && NK.fn <= 1; FNI.position.set(lerp(LX0 + 0.3, LX1 - 0.2, clamp01(NK.fn)), BTOP, L1Z);
          MTI.visible = NK.mt >= 0 && NK.mt <= 1; MTI.position.set(lerp(LX0 + 0.3, LX1 - 0.2, clamp01(NK.mt)), BTOP, L1Z);
          { const c = NK.coil; COIL.visible = c > 0.001; COIL.position.set(LX1 + 0.12 + c * 0.8, QT + 0.24 + Math.max(0, 0.24 * (1 - c * 2.5)), L1Z); COIL.rotation.set(0, Math.PI / 2, -c * 5); }
          const x0 = PTANK[0] + 1.3, s2 = LX1 - x0 - 0.2, kinds = ["drum", "bag", "plate", "tray"], cnt = { drum: 0, bag: 0, plate: 0, tray: 0 };
          for (let k = 0; k < 7; k++) { const u = (r * 0.11 + k / 7) % 1, kind = NK.l2batt > 0.5 ? kinds[k % 4] : "drum", sc = Math.min(1, u * 14, (1 - u) * 14);
            tmpM.compose(v3.set(x0 + u * s2, BTOP, L2Z), qI, s3.set(sc, sc, sc)); L2[kind].setMatrixAt(cnt[kind], tmpM); if (kind === "drum") L2.paste.setMatrixAt(cnt.drum, tmpM); cnt[kind]++; }
          Object.keys(cnt).forEach((kind) => { L2[kind].count = cnt[kind]; L2[kind].instanceMatrix.needsUpdate = true; }); L2.paste.count = cnt.drum; L2.paste.instanceMatrix.needsUpdate = true;
          for (let k = 0; k < 6; k++) { const u = (r * 0.6 + k / 6) % 1; tmpM.compose(v3.set(PTANK[0] - 0.2 + ((k % 3) - 1) * 0.06, QT + 1.12 + 0.7 * (1 - u), PTANK[2] + ((k % 2) - 0.5) * 0.08), qI, s3.set(1, 1, 1)); hopLumps.setMatrixAt(k, tmpM); }
          hopLumps.instanceMatrix.needsUpdate = true; pasteBlob.visible = false; } }
      // the glass columns (ore.4, 5); the heap at the bar's foot lit
      glassK(GCOL, NK.gcol); glassK(MCOL, NK.mcol); heapGlow.material.opacity = 0.6 * NK.heapLit;
      // the barge's cargo; the same set down on the quay
      { const k = NK.inputs, e = k * k * (3 - 2 * k); BCARGO.visible = k < 0.02 && NK.cargo > 0.01; BCARGO.scale.setScalar(Math.max(0.001, NK.cargo) * 1.47); INPG.visible = k > 0.01;
        BCARGO.getWorldPosition(v3); INPG.position.set(lerp(v3.x, INP[0], e), lerp(v3.y, INP[1], e) + Math.sin(Math.PI * e) * 1.1, lerp(v3.z, INP[2], e)); INPG.scale.setScalar((1.25 + 0.35 * e) * Math.max(0.001, NK.inpOn)); }
      // the balance: rises from under the quay; the beam tips (tilt: the products' side down); the pans hang level from its ends
      { const b = NK.bal; BALG.visible = b > 0.01; BALG.position.y = QT + (Math.min(1, b) - 1) * 3.4;
        const t = NK.tilt, c = Math.cos(t), sn = Math.sin(t); BEAM.rotation.z = -t;
        PANS[0].position.set(-BALW * c, BALH + 0.12 + BALW * sn, 0); PANS[1].position.set(BALW * c, BALH + 0.12 - BALW * sn, 0);
        yplate.visible = NK.yp > 0.01; yplate.scale.setScalar(Math.max(0.001, NK.yp));      // (no blank plate before the year is read)
        oreHeapL.visible = NK.oreL > 0.01; oreHeapL.position.y = PANY; oreHeapL.scale.setScalar(Math.max(0.001, NK.oreL * Math.cbrt(NK.oreK)));
        PROD.forEach((m, k) => { const kk = clamp01(NK.prodR * PROD.length - k); m.visible = kk > 0.01; m.scale.setScalar(Math.max(0.001, kk) * (m.isGroup ? 0.85 : 1)); });
        PAL.visible = BALG.visible && NK.pallet > 0.01; PAL.scale.setScalar(Math.max(0.001, NK.pallet));
        if (NK.held > 0.5) { const st = QS.crane.R; PAL.position.set(CR.R.cx + st.dx, st.hy + QT, st.tz); }
        else PAL.position.set(BALC[0] + PANS[1].position.x, BALG.position.y + PANS[1].position.y + PANY + 0.3, BALC[2]); }
      // the scale; the marker at 3.3 (sliding up the scale, then across the bars); the line at 1
      { SCL.visible = NK.scale > 0.01; SCL.scale.y = Math.max(0.001, NK.scale);
        const k = NK.mark, x0 = SCALEP[0] - 0.3, x1 = lerp(SCALEP[0] + 0.32, BARX1, NK.markW);
        MARK.visible = SCL.visible && k > 0.001; MARK.position.set((x0 + x1) / 2, QT + KB * RMARK * k, NBZ); MARK.scale.x = x1 - x0;
        ONE.visible = NK.one > 0.01; ONE.position.set((BARX0 + 0.25 + BARX1) / 2, QT + KB, NBZ); ONE.scale.x = BARX1 - BARX0 - 0.25;
        ONE.userData.f.material.opacity = 0.2 * NK.one; ONE.userData.e.material.opacity = 0.9 * NK.one; }
      // the two brackets (net.6)
      [[NK.brA, NBX[2], BRV[0][0], BRV[0][1]], [NK.brB, NBX[0], BRV[1][0], BRV[1][1]]].forEach(([k, x, v0, v1], i) => { const g = BRK[i]; g.visible = k > 0.005; if (!g.visible) return;
        const y0 = QT + KB * v0, y1 = QT + KB * lerp(v0, v1, k), lo = Math.min(y0, y1), hi = Math.max(y0, y1);
        const sd = i ? -1 : 1; g.position.set(x + sd * 0.47, 0, NBZ); g.userData.rod.position.set(0, lo, 0); g.userData.rod.scale.y = Math.max(0.001, hi - lo);
        g.userData.c0.position.set(-0.1 * sd, y0, 0); g.userData.c1.position.set(-0.1 * sd, y1, 0); });
      // the frosted ring round the 2025 bar (net.5)
      { const k = NK.ring; FRING.visible = k > 0.005; const r = lerp(1.5, 0.5, k * k * (3 - 2 * k));
        FRING.position.set(NBX[2], QT + KB * BRV[0][0] * 0.62, NBZ); FRING.children[0].scale.set(r, 1, r); FRING.children[0].material.opacity = 0.8 * Math.min(1, k * 2);
        fringHalo.material.opacity = 0.22 * k; fringHalo.scale.setScalar(r * 2.4); }
      P5G.forEach((g, k) => glassK(g, k ? NK.p5b : NK.p5a));
      SMO.forEach((g) => { glassK(g, NK.sm); g.userData.roof.material.opacity = 0.75 * NK.sm; g.scale.y = 1; });
      NI3.visible = NK.ingot > 0.01; NI3.scale.setScalar(Math.max(0.001, NK.ingot));
      // the rack of hard hats (gain.4): the first row, then hats dropping onto the rows below; the last few grey outlines
      { RK.visible = NK.rack > 0.01; RK.position.y = (Math.min(1, NK.rack) - 1) * 2.2; rkL.forEach((p) => (p.intensity = 5 * Math.min(1, NK.rack)));
        if (RK.visible) { const n = NK.hats, ng = Math.round(NK.grey * NGREY); let a = 0, b = 0;
          for (let i = 0; i < Math.min(HATN, Math.ceil(n)); i++) { const kk = clamp01(n - i), r = Math.floor(i / RPER), c = r ? RPER - 1 - (i % RPER) : i % RPER, drop = (1 - kk) * 0.8;
            tmpM.compose(v3.set(slotX(c), RROWS[r] + 0.04 + drop, RACK.z + 0.03), qI, s3.set(1, 1, 1));
            if (ng > 0 && i >= HATS1 - ng && i < HATS1) ghats.setMatrixAt(b++, tmpM); else hats.setMatrixAt(a++, tmpM); }
          hats.count = a; ghats.count = b; hats.instanceMatrix.needsUpdate = true; ghats.instanceMatrix.needsUpdate = true; } }
      // the strongbox; its slots; the lane leading away from it
      { SB.visible = NK.sbox > 0.01; SB.position.y = QT + (Math.min(1, NK.sbox) - 1) * 1.4; sl0.visible = SLBRD.visible = NK.sbox > 0.5; sl1.visible = NK.slots > 0.01; sbL.intensity = 3.5 * clamp01(NK.sbox);
        let a = 0; for (let k = 0; k < Math.min(SLN, Math.ceil(NK.slots)); k++) { const kk = clamp01(NK.slots - k), P = slotPos(k); tmpM.compose(v3.set(P[0], P[1], P[2] + 0.01), qI, s3.set(kk, kk, 1)); sl1.setMatrixAt(a++, tmpM); }
        sl1.count = a; sl1.instanceMatrix.needsUpdate = true;
        SLANE.U.uK.value = 0.32 * NK.slane; SLANE.U.uTime.value = QS.tags.t; SLANE.m.visible = NK.slane > 0.01; }
      CARD.visible = NK.seal > 0.01; CARD.scale.setScalar(Math.max(0.001, NK.seal));
      POLES.forEach((o, k) => { const v = PQ.poles[k] > 0.5; o.pm.visible = v; o.s.visible = v; if (!v) o.p.intensity = 0; });
      // ── stage B2b ──
      { const v3b = v3, qb = qI, sb = s3, P = PQ; let n = 0;
        TG.visible = P.toll > 0.01; TG.scale.y = Math.max(0.001, Math.min(1, P.toll * 1.2));
        if (TG.visible) { const put = (x, c) => { for (let q = 0; q < Math.floor(c); q++) { tmpM.compose(v3b.set(x * 0.55, 0.05 + q * 0.029, 0.25), qb, sb.set(1, 1, 1)); coinP.setMatrixAt(n++, tmpM); } }; put(-0.7, P.coinC); put(0.7, P.coinR); coinP.count = n; coinP.instanceMatrix.needsUpdate = true; }
        warmL.intensity = 13 * P.warm; tollL.intensity = 16 * P.toll * (P.tw > 0.01 ? 0.35 : 1);
        REFG.visible = P.ref > 0.005; refB.forEach((b, k) => (b.material.opacity = 0.1 + 0.55 * clamp01(P.ref * 3 - k * 0.5))); refL.intensity = 2.2 * P.ref;
        TWG.forEach((w, d) => { w.g.visible = P.tw > 0.01 && (d === 0 || P.twM > 0.5); if (!w.g.visible) return; const nC = d ? P.nM : P.nI, y0 = 0.2 + QT, k = Math.min(1, P.tw);
          for (let s = 0; s < TWN; s++) { const c = s % 10, r = Math.floor(s / 10); tmpM.compose(v3b.set((c - 4.5) * TWP, y0 + (r + 0.5) * TWP * k, 0), qb, sb.set(1, k, 1)); w.m.setMatrixAt(s, tmpM);
            const lit = clamp01(nC - s); cc0.setRGB(lerp(0.5, 0.86, lit), lerp(0.31, 0.93, lit), lerp(0.2, 1.0, lit)); if (d === 0 && s >= F("palm_tanks").IDN[0] && s < nC && P.rise > 0) cc0.lerp(RISEC, P.rise); w.m.setColorAt(s, cc0); }
          w.m.instanceMatrix.needsUpdate = true; if (w.m.instanceColor) w.m.instanceColor.needsUpdate = true; });
        { const y = (nC) => QT + 0.2 + Math.min(10, nC / 10) * TWP; TJ.visible = P.join > 0.01; if (TJ.visible) { const x0 = TWX[0] + 1.8, x1 = TWX[1] - 1.8, ya = y(P.nI), yb = y(P.nM), L2 = Math.hypot(x1 - x0, yb - ya); TJ.position.set((x0 + x1) / 2, (ya + yb) / 2, TWZ + 0.2); TJ.scale.x = L2 * P.join; TJ.rotation.z = Math.atan2(yb - ya, x1 - x0); } }
        DR8.visible = P.roll > 0.01; if (DR8.visible) { DR8.count = 5; for (let k = 0; k < 5; k++) { const u = (P.roll * 0.12 + k * 0.2) % 1; tmpM.compose(v3b.set(lerp(9.6, 3.4, u), QT + 0.2, lerp(-4.3, -0.55, u)), q3b.setFromEuler(e3b.set(0, -0.7, 0)), sb.set(1, 1, 1)); DR8.setMatrixAt(k, tmpM); } DR8.instanceMatrix.needsUpdate = true; }
        TKR.forEach((tk, d) => { const kk = d ? P.tkB : P.tkA; tk.g.visible = kk > 0.01; tk.g.position.set(TKX[d] + tk.L / 2 + (1 - kk) * 26, 0, TKZ); tk.gl.forEach((x) => (x.material.opacity = 0.8 * kk)); });
        n = 0; BILLC.visible = P.billOn > 0.01; if (BILLC.visible) { for (let q = 0; q < Math.floor(P.bill); q++) { tmpM.compose(v3b.set(BILLP[0], QT + q * 0.062, BILLP[2]), qb, sb.set(1, 1, 1)); BILLC.setMatrixAt(n++, tmpM); } BILLC.count = n; BILLC.instanceMatrix.needsUpdate = true; BILLC.scale.setScalar(1); }
        tileObjs.forEach((g, k) => { g.visible = P.tilesOn > 0.01; g.position.y = QT - (1 - Math.min(1, P.tilesOn)) * 0.8; g.children.forEach((c, j) => { if (j > 0) c.visible = P.tiles > k + 0.1; }); });
        n = 0; SACK.visible = P.sacks > 0.5; if (SACK.visible) { for (let q = 0; q < Math.floor(P.sacks); q++) { const lv = Math.floor(q / 9), j = q % 9; tmpM.compose(v3b.set(RICEX0 + 7.5 + (j % 3) * 0.32 - 0.1 * lv * 0, QT + 0.12 + lv * 0.17, RICEZ - 0.3 + Math.floor(j / 3) * 0.28), qb, sb.set(1.1, 0.62, 0.8)); SACK.setMatrixAt(n++, tmpM); } SACK.count = n; SACK.instanceMatrix.needsUpdate = true; }
        SHG.visible = P.shed > 0.01; shL.intensity = 1.0 * P.shed; shF.intensity = 9 * P.shed * P.fill;
        if (SHG.visible) { const e = P.wire, T = QS.tags.t, ease = (u) => { const c = clamp01(u); return c * c * (3 - 2 * c); };
          GRPS.forEach((o, k) => { o.g.visible = P.grp > 0.01; o.g.position.y = QT + (Math.min(1, P.grp) - 1) * 3.4; o.b.upd(); o.bn.rotation.set(0, 0.06 * Math.sin(T * 0.8), 0.025 * Math.sin(T * 1.1)); o.bn.visible = e < 0.02; });
          FOLD.scale.y = lerp(1, 0.07, Math.min(1, P.wup)); FOLD.position.y = P.wup * (QT + 3.4 - 0.07 * (QT + 3.2)); FOLD.position.z = -0.35 * P.wup; { const sx = 4.4 / (FW.x1 - FW.x0), wu = Math.min(1, P.wup); FOLD.scale.x = lerp(1, sx, wu); FOLD.position.x = wu * (-21.3 - sx * FW.x0); } FOLD.visible = e > 0.01 && P.wup < 0.97; TALL.visible = TALLS.visible = e > 0.01 && P.wup < 0.97;
          if (TALL.visible) { for (let i = 0; i < ALLN; i++) { const gi = i % 5, B = foldAt(i / (ALLN - 1)), u = ease(e * 1.5 - 0.5 * (i / ALLN)), ax = GRX[gi] + (hs2(i) - 0.5) * 0.4, ay = QT + 1.95 - 0.4 * hs2(i + 5), az = GRZ + 0.34 + (hs2(i + 8) - 0.5) * 0.3;
              e3b.set(0.05 * Math.sin(T * 0.9 + i), (hs2(i + 3) - 0.5) * 0.9, (hs2(i + 2) - 0.5) * 0.16 + 0.05 * Math.sin(T * 1.15 + i * 1.7)); q3b.setFromEuler(e3b); const sc2 = lerp(0.92, 0.44, u) * Math.max(0.001, 1 - P.wup);
              tmpM.compose(v3b.set(lerp(ax, B[0], u), lerp(ay, B[1], u) + 0.35 * Math.sin(Math.PI * u), lerp(az, B[2], u)), q3b, sb.set(sc2, sc2, sc2)); TALL.setMatrixAt(i, tmpM); TALLS.setMatrixAt(i, tmpM); }
            TALL.instanceMatrix.needsUpdate = true; TALLS.instanceMatrix.needsUpdate = true; }
          ROWW.visible = P.rows > 0.01; GAUGE.visible = P.gauge > 0.01; gBand.forEach((b) => (b.material.opacity = 0.85 * P.gauge));
          // a blank tag sliding into the slot (the rule shown)
          GTAG.visible = P.gz > 0.01 && P.gz < 1.99; if (GTAG.visible) { const u = ease(P.gz <= 1 ? P.gz : 2 - P.gz); GTAG.position.set(GGP[0] - 0.9 * (1 - u), GGP[1] + 0.95 * (1 - u), GGP[2] + 0.05 + 0.5 * (1 - u)); GTAG.scale.setScalar(GGS); GTAG.rotation.set(0, 0.5 * (1 - u), 0.25 * (1 - u)); }
          // the 27: from the wire to the gauge's slot, held there, to their place on the display; a clip closes on each as it leaves the slot
          T27O.forEach((o, k) => { const t0 = k < 3 ? k * JT0 : 3 * JT0 + (k - 3) * JTN, d = k < 3 ? JT0 : JTD, u = clamp01((P.jt - t0) / d); o.g.visible = P.jt > t0 && P.rows > 0.01; if (!o.g.visible) return;
            const A = foldAt(k / (T27.length - 1)), R = rowAt(k), a = ease(u / 0.4), b = ease((u - 0.62) / 0.38), sw = 0.04 * Math.sin(T * 1.1 + k * 2.1) * b, tl0 = (hs2(k + 31) - 0.5) * 0.1 * b;
            const gx = o.t.match ? GGP[0] : GGP[0] - 0.88;
            let x = lerp(lerp(A[0], gx, a), R[0], b), y = lerp(lerp(A[1], GGP[1], a), R[1], b) + 0.3 * Math.sin(Math.PI * b), z = lerp(lerp(A[2], GGP[2] + 0.05, a), R[2], b) + 0.5 * Math.sin(Math.PI * a) * (1 - b), sc2 = lerp(lerp(0.44, GGS, a), 0.98, b), ry = (hs2(k + 17) - 0.5) * 0.36 * b;
            const di = DUOI.indexOf(k), bi = DUOI.indexOf(k);
            if (di >= 0 && P.duo > 0.001) { const q = ease(P.duo); x = lerp(x, SH.cx - 0.85 + di * 1.75, q); y = lerp(y, QT + 3.0, q); z = lerp(z, -2.35, q); sc2 = lerp(sc2, 2.15, q); ry = lerp(ry, di ? -0.16 : 0.16, q); }
            if (bi >= 0 && P.big > 0.001) { const q = ease(P.big * 1.4 - 0.2 * bi), S3 = B3P[bi]; x = lerp(x, S3[0], q); y = lerp(y, S3[1], q) + 0.6 * Math.sin(Math.PI * q); z = lerp(z, S3[2], q) + 1.2 * Math.sin(Math.PI * q); sc2 = lerp(sc2, 1.2, q); ry = lerp(ry, 0, q); }
            o.g.position.set(x, y, z); o.g.scale.setScalar(sc2); o.g.rotation.set(0, ry, tl0 + sw); o.c.visible = u > 0.55; o.c.rotation.x = bi >= 0 ? Math.PI * 2 * ease(P.turn) : 0; }); }
        SIGN.visible = P.sign > 0.01; SIGN.position.y = QT + (Math.min(1, P.sign) - 1) * 6.4; if (SIGN.visible) { sgT.upd(); sgB.upd(); sgB.m.visible = P.sign2 > 0.01; sgT.m.visible = !sgB.m.visible; sgB.front.emissiveIntensity = 0.36 * P.sign2; sgB.front.color.setScalar(P.sign2); }
        UPOST.visible = P.upost > 0.01; UPOST.scale.y = Math.max(0.001, P.upost);
        GTS.forEach((g, k) => { g.visible = (k < 2 ? P.gates : P.third) > 0.01; g.scale.y = Math.max(0.001, k < 2 ? P.gates : P.third); });
        GOOD.forEach((m, k) => { m.visible = P.gateF > 0.01; const N2 = k === 0 ? 14 : 7; m.count = N2;
          for (let q = 0; q < N2; q++) { const g1 = k === 0 && q < 7, u = ((P.flow * 0.1 + (q % 7) / 7 + (g1 ? 0 : [0.05, 0.33, 0.66][k] / 7 * 1.5)) % 1), x = g1 ? GTX[0] : GTX[1] + [-0.48, 0, 0.48][k]; tmpM.compose(v3b.set(x, QT + 0.01, GTZ - 2.0 + u * 3.6), qb, sb.set(1, 1, 1)); m.setMatrixAt(q, tmpM); } m.instanceMatrix.needsUpdate = true; });
        glassK(GLASS3, P.third); O4.forEach((g, k) => glassK(g, P.out4[k])); }
    };
  }

  // ═════════════ 1 · the question ═════════════
  // The quay at dusk, almost dark, seen low from the water. The four questions type into a frosted search box: the leaving ship's
  // lights come on, warm white, and a crane lowers a container onto its deck; the arriving ship's lights come on, blue, and a crane
  // lifts one off; older ships pass in silhouette, a steamer, then a sailing ship; the furnace behind the berths glows once. The
  // premise: ore into the furnace and ingots out, a drum of dark oil into a still and clear bottles out ("hilirisasi: processing at
  // home before export"); both ships, the customs gates counting every container, two lit bars for 2025. Three glimpses that hold
  // back their key: the log ramp in an older light, its barrier dropping; the barrier across the ore loader, the bar of earnings
  // past its old height, a heap of ore and a price tag, a blue coal barge tying up; tags on a wire with figures in billions, small
  // teal clips closing on most of them. The promise: the search box again, one tag dropping into it.
  const run = (o, k, t0, t1) => tl.fromTo(o, { [k]: 0 }, { [k]: t1 - t0, duration: t1 - t0, ease: "none", immediateRender: false }, t0);
  const SKY = addU({ kind: "skydome", r: 90, ratio: 5, mw: 0.2, keep: 0.22, dawn: 0.7, dawnAz: 180, spin: 0, t: 0, on: 1, size: 2.0, seed: 31 }, 0, TOTAL);
  const SEA = addU({ kind: "model", name: "water", x: 0, y: 0, z: 17.5, w: 92, d: 35, on: 1, drop: 0, t: 0, lampK: 0.55, lx: 0, ly: 3.2, lz: -0.4, moon: 0.75 }, 0, TOTAL);
  clock(SKY, 0, TOTAL); clock(SEA, 0, TOTAL);
  run(QS.tags, "t", 0, TOTAL); run(QS.ore, "run", 0, TOTAL); run(QS.logs, "roll", 0, TOTAL); run(QS.gate, "run", 0, TOTAL); run(QS.sheds, "run", 0, TOTAL);
  run(NS, "flow", 0, TOTAL); run(GS, "flow", 0, TOTAL);
  // the slot each crane works in the opening (bay 4, row 2): empty on the leaving deck until the crane sets its container down
  const SLOT0 = 42, SLOTZ = slotW("L", SLOT0)[2];
  paint("L", SLOT0, SLOT0 + 1, { vis: 0 }, 0, 0);
  Object.assign(QS.crane.L, { tz: LANEZ, hy: 2.5, carry: 1, tone: 0 }); Object.assign(QS.crane.R, { tz: SLOTZ, hy: DECKY - QT, carry: 0, tone: 0 });
  // the camera's first place: out over the water, low, the quay across the frame at dusk (almost dark)
  Object.assign(U, { tx: 0.4, ty: 1.6, tz: 0.2, dist: 31, az: 3, el: 7.0, fov: 30, shiftX: 0.08, shiftY: 0.0, night: 0.82 });
  tl.fromTo(U, { on: 0 }, { on: 1, duration: 1.4, ease: "sine.out", immediateRender: false }, 0);
  {
    const tBox = at("hook.5", -0.3), m = scene(0, tBox + 0.4, "cut");
    const sb = searchAsk(m, ["hook.1", "hook.2", "hook.3", "hook.4"], { x: LX, y: 150, w: 1080, size: 33, label: "What people ask", out: tBox });
    camU(0.3, at("hook.5") - 0.6, { tx: 0.2, ty: 1.5, tz: -0.2, dist: 27, az: -2, el: 8.5, shiftY: 0.02 }, "sine.inOut");
    tl.to(U, { night: 0.62, duration: 9, ease: "sine.inOut" }, 1.0);
    // hook.1: the leaving ship's lights come on; its crane takes the container out over the deck and sets it down
    const t1 = at("hook.1", 0.1), tLand = t1 + 2.2;
    tl.to(QS.shipL, { lights: 1, duration: 1.2, ease: "sine.inOut" }, wx("hook.1", "Indonesia", -0.1));
    tl.to(QS.crane.L, { tz: SLOTZ, duration: 1.3, ease: "sine.inOut" }, t1);
    tl.to(QS.crane.L, { hy: DECKY - QT, duration: 0.9, ease: "power2.inOut" }, t1 + 1.3);
    tl.set(QS.crane.L, { carry: 0 }, tLand); paint("L", SLOT0, SLOT0 + 1, { vis: 1 }, tLand, 0);
    tl.to(QS.crane.L, { hy: 2.5, duration: 0.9, ease: "power2.inOut" }, tLand + 0.15);
    tl.to(QS.crane.L, { tz: LANEZ, duration: 1.3, ease: "sine.inOut" }, tLand + 1.05);
    // hook.2: the arriving ship's lights come on, blue; its crane lifts a container off the deck
    const t2 = wx("hook.2", "buy?", 0.05);
    tl.to(QS.shipR, { lights: 1, duration: 1.0, ease: "sine.inOut" }, at("hook.2", -0.15));
    tl.set(QS.crane.R, { carry: 1 }, t2); paint("R", SLOT0, SLOT0 + 1, { vis: 0 }, t2, 0);
    tl.to(QS.crane.R, { hy: 2.5, duration: 0.9, ease: "power2.inOut" }, t2 + 0.05);
    tl.to(QS.crane.R, { tz: LANEZ, duration: 1.3, ease: "sine.inOut" }, t2 + 0.9);
    // hook.3: a row of older ships passes in silhouette, a steamer, then a sailing ship
    tl.set(QS.olds, { on: 1 }, at("hook.3", -0.2));
    tl.fromTo(QS.olds, { k: 0.05 }, { k: 0.92, duration: at("hook.5") - at("hook.3", -0.2), ease: "none", immediateRender: false }, at("hook.3", -0.2));
    tl.set(QS.olds, { on: 0 }, at("hook.5", 0.1));
    // hook.4: the word stays bright in its row; behind the berths the furnace glows once
    const r4 = sb.rows[2], w4 = "hilirisasi";
    r4.lastChild.innerHTML = r4.lastChild.textContent.replace(w4, '<b class="hlw">' + w4 + "</b>");
    const hw = r4.querySelector(".hlw"), tH = wx("hook.4", "hilirisasi");
    tl.fromTo(hw, { color: "#e3eaf2", textShadow: "0 0 0px rgba(255,236,200,0)" }, { color: "#FFF1D6", textShadow: "0 0 18px rgba(255,226,170,0.85)", duration: 0.4, immediateRender: false }, tH);
    tl.to(QS, { flare: 1.1, duration: 0.35, ease: "power2.out" }, tH + 0.15); tl.to(QS, { flare: 0, duration: 1.3, ease: "sine.in" }, tH + 0.55);
  }
  // ── hook.5 · the premise: ore slides into the furnace and ingots come out; a drum of dark oil pours into a still, clear bottles come
  //    out. The label stays on the furnace: what the word means. The camera passes close to both ──
  {
    const t5 = at("hook.5"), tN = wx("hook.5", "nickel", -0.2), tMet = wx("hook.5", "metal,"), tCr = wx("hook.5", "crude", -0.3), tCo = wx("hook.5", "cooking"), t6 = at("hook.6");
    // (from the south: each chain reads left to right, the belt's ore into the furnace and the ingots out; then the drum pouring into
    //  the still and the bottles out)
    // (from the south-west, clear of the mast: the belt's ore at the left, the furnace, the ingots at the right)
    camU(at("hook.5", -0.6), 1.6, { tx: FURN[0] + 0.3, ty: 1.1, tz: FURN[2] + 0.6, dist: 9.6, az: -20, el: 16, shiftX: 0, shiftY: 0.03 }, "power2.inOut");
    camU(at("hook.5", 1.0), tCr - 0.4 - at("hook.5", 1.0), { tx: FURN[0] + 0.5, dist: 9.2, az: -15, el: 15 }, "sine.inOut");
    tl.to(QS.ore, { smelt: 1, duration: 0.6 }, t5 + 0.3);
    tl.to(QS, { furnace: 0.8, duration: 1.2, ease: "sine.inOut" }, tN);
    tl.to(QS.ore, { ingots: 1, duration: 1.5, ease: "none" }, tMet - 0.2);
    const lb = lab3("<b>hilirisasi</b>processing at home before export", FURN[0] + 0.1, QT + 2.55, FURN[2] + 0.2, t5 + 0.7, tCr - 0.15, "big2 plate nw", { w: 430, dx: -215, dy: -70 });
    // (inland of the mast, in two moves: straight across, the camera went through its lattice)
    camU(tCr - 0.35, 0.75, { tx: FURN[0] + 1.2, dist: 6.2, az: -12, el: 13 }, "power1.in");
    camU(tCr + 0.4, 1.0, { tx: STILL[0] - 0.1, ty: 1.05, tz: STILL[2] + 0.3, dist: 5.6, az: 6, el: 12, shiftX: 0 }, "power1.out");
    camU(tCr + 1.4, t6 - tCr - 1.0, { tx: STILL[0] + 0.05, dist: 5.3, az: 2 }, "sine.inOut");
    tl.set(QS.key, { x: STILL[0] - 1.1, y: QT + 3.0, z: STILL[2] + 2.6, d: 9, k: 0 }, tCr - 0.7); tl.to(QS.key, { k: 28, duration: 0.8 }, tCr - 0.2); tl.to(QS.key, { k: 0, duration: 0.6 }, t6 - 0.1);      // (the refinery lit as the furnace is)
    tl.to(QS.still, { on: 1, duration: 0.4 }, tCr - 0.6);
    tl.to(QS.still, { pour: 1, duration: 0.9, ease: "power2.inOut" }, wx("hook.5", "palm", -0.1));
    tl.to(QS.still, { bottles: 1, duration: 0.9, ease: "none" }, tCo - 0.8);
    tl.to(QS.still, { pour: 0, duration: 0.6, ease: "sine.inOut" }, tCo + 0.3);
    tl.to(QS, { furnace: 0.35, duration: 1.0 }, t6);
  }
  // ── hook.6 · the camera rises to hold both ships; at the customs gate of each berth every container passes and is counted; two lit
  //    bars rise at the berths: what was sold and what was bought in 2025 (BPS's customs records) ──
  {
    const t6 = at("hook.6"), tC = wx("hook.6", "customs", -0.2), tX = wx("hook.6", "billion", -0.4, 1), tM = wx("hook.6", "billion", -0.4, 2), t7 = at("hook.7s");
    camU(t6 - 0.5, 2.6, { tx: 0, ty: 0.9, tz: -1.8, dist: 32, az: 0, el: 27, shiftX: 0, shiftY: 0.03 }, "power2.inOut");
    camU(t6 + 2.1, t7 - t6 - 2.3, { az: -6, dist: 30.5, el: 25 }, "sine.inOut");
    tl.to(QS.gate, { on: 1, duration: 0.7, ease: "power2.out" }, tC);
    const Y = F("year"), KB = 4.0 / (F("exports_musd") / 1000), hX = KB * F("exports_musd") / 1000, hM = KB * F("imports_musd") / 1000;
    const bX = addU({ kind: "bars", x: BARS.L[0], y: QT, z: BARS.L[2], bars: [{ x: 0, z: 0, w: 1.0, d: 1.0, h: hX, style: "rkCoral", grow: 0 }] }, t6, t7 + 0.6);
    const bM = addU({ kind: "bars", x: BARS.R[0], y: QT, z: BARS.R[2], bars: [{ x: 0, z: 0, w: 1.0, d: 1.0, h: hM, style: "rkBlue", grow: 0 }] }, t6, t7 + 0.6);
    tl.to(bX.bars[0], { grow: 1, duration: 1.1, ease: "power2.out" }, tX); tl.to(bM.bars[0], { grow: 1, duration: 1.1, ease: "power2.out" }, tM);
    tl.to([bX.bars[0], bM.bars[0]], { grow: 0, duration: 0.5, ease: "power2.in" }, t7 - 0.2);
    lab3("<small>sold, " + Y + "</small><b>US$" + Math.round(F("exports_musd") / 1000) + " billion</b>", BARS.L[0], QT + hX + 0.25, BARS.L[2], tX + 0.6, t7 - 0.2, "warm up plate nw", { w: 300, dy: -16 });
    lab3("<small>bought</small><b>US$" + Math.round(F("imports_musd") / 1000) + " billion</b>", BARS.R[0], QT + hM + 0.25, BARS.R[2], tM + 0.6, t7 - 0.2, "blue up plate nw", { w: 300, dy: -16 });
    credit(tC, t7 - 0.1, F("page_bps") + " · customs records · imports include freight and insurance");
    on(box(scene(t6, t7, "cut"), "madeline", MADE, LX, 772, 900), t6 + 0.8, t7 - 0.1);
    lab3("counted at customs", GATEX.L, QT + 2.1, LANEZ, tC + 0.6, wx("hook.6", "dollars", 0.2), "nm plate nw t28", { w: 300, dy: -34 });
  }
  // ── hook.7s · the glimpse of chapter 2: the quay in an older light; a ramp of logs runs to a ship and a barrier drops across it. The
  //    shot leaves before anything is built behind it ──
  {
    const t7 = at("hook.7s"), tB = wx("hook.7s", "logs.", -0.1), t8 = at("hook.8");
    oldOn(t7 - 0.5, 0.8, 0.9); oldOff(t8 - 0.4, 0.6);
    tl.set(QS.logs, { on: 1, ship: 1 }, t7 - 0.55);
    // (while the camera is at the log ramp the cranes run along their rails to park toward the sterns: the decks stay clear from above)
    tl.to(QS.crane.L, { dx: CPARK.L, duration: 3.0, ease: "sine.inOut" }, t7); tl.to(QS.crane.R, { dx: CPARK.R, duration: 3.0, ease: "sine.inOut" }, t7);
    camU(t7 - 0.6, 1.0, { tx: RAMPX + 0.8, ty: 1.0, tz: -1.6, dist: 12.5, az: 38, el: 14, shiftX: 0, shiftY: 0 }, "power2.inOut");
    camU(t7 + 0.4, t8 - t7 - 1.0, { tx: RAMPX + 0.6, tz: -1.9, dist: 11, az: 28, el: 12 }, "sine.inOut");
    lab3("logs", RAMPX + 0.2, QT + 1.5, -2.6, t7 + 0.6, t8 - 0.5, "nm plate nw t28", { w: 110, dy: -14 });
    tl.to(QS.logs, { barrier: 1, duration: 0.55, ease: "power2.in" }, tB);
    tl.set(QS.logs, { on: 0, ship: 0, barrier: 0 }, t8 + 0.2);
  }
  // ── hook.8 · the glimpse of the nickel chapters: a barrier drops across the ore loader and the heap turns toward the smelter; a lit
  //    bar of earnings climbs past a glass outline of its old height, a heap of ore and a price tag at its foot, unlabelled; "after
  //    paying for imports", a blue coal barge ties up. The shot leaves before either question is answered ──
  {
    const t8 = at("hook.8"), tBan = wx("hook.8", "ban", -0.1), tE = wx("hook.8", "earned", -0.2), tQ = wx("hook.8", "Was"), tI = wx("hook.8", "after", -0.2), t9 = at("hook.9");
    tl.set(QS.ore, { smelt: 0, load: 1, ingots: 0 }, t8 - 0.6); tl.set(QS, { furnace: 0.3 }, t8 - 0.6);
    // (close: the barrier across the loader at the left, the bar, and at its foot the heap of ore and the price tag; then, on "after
    //  paying for imports", along the quay to the jetty between the sterns, where the barge ties up)
    // (the whole bar in the frame with its glass outline, so the rise to five times reads against the old height; the heap and the
    //  tag at its foot stay above the subtitles)
    camU(t8 - 0.7, 1.1, { tx: -10.2, ty: 2.2, tz: -5.4, dist: 13.0, az: -4, el: 11, shiftX: 0, shiftY: 0 }, "power2.inOut");
    camU(t8 + 0.5, tI - t8 - 0.9, { tx: -10.0, ty: 2.1, dist: 12.5, az: 0, el: 10 }, "sine.inOut");
    camU(tI - 0.5, 1.3, { tx: 0.2, ty: 0.7, tz: 1.8, dist: 10, az: 20, el: 38 }, "power2.inOut");      // (the mast's lamps out of the frame)
    camU(tI + 0.9, t9 - tI - 1.2, { dist: 9.6, az: 16, el: 37 }, "sine.inOut");
    tl.to(QS.ore, { barrier: 1, duration: 0.55, ease: "power2.in" }, tBan);
    tl.to(QS.ore, { load: 0, duration: 0.5 }, tBan + 0.4); tl.to(QS.ore, { smelt: 1, duration: 0.8 }, tBan + 1.0);
    tl.to(QS, { furnace: 0.7, duration: 1.0 }, tBan + 1.2);
    const h0 = 0.62, h1 = h0 * F("nickel_x_ratio");
    const eb = addU({ kind: "bars", x: H8[0], y: QT, z: H8[2], bars: [{ x: 0, z: 0, w: 0.8, d: 0.8, h: h0, style: "rkCoral", grow: 0 }] }, t8, t9 + 1.0);
    const ol = addU({ kind: "outline", x: H8[0], y: QT, z: H8[2], w: 0.92, h: h0, d: 0.92, on: 0, color: 0xdfe6ee }, t8, t9 + 1.0);
    tl.to(QS.h8, { on: 1, duration: 0.6, ease: "back.out(1.5)" }, tE - 0.8);
    tl.to(eb.bars[0], { grow: 1, duration: 0.5 }, tE - 0.5); tl.to(ol, { on: 1, duration: 0.5 }, tE - 0.3);
    tl.to(eb.bars[0], { h: h1, duration: 1.8, ease: "power2.inOut" }, tE + 0.2);
    lab3("nickel export earnings<br>in each year’s dollars", H8[0] + 0.62, QT + h1 * 0.72, H8[2] + 0.4, tE + 0.6, tI - 0.6, "nm plate nw t28 left", { w: 360, dx: 20, dy: -34 });
    // the two questions: a soft light falls on the heap of ore, then on the price tag (no words on either)
    const sO = spot(H8[0] - 0.75, QT + 0.6, H8[2] + 0.55, t8, t9, { size: 1.15, color: 0xe6eef6, seed: 21 }), sP = spot(H8[0] + 0.85, QT + 0.9, H8[2] + 0.55, t8, t9, { size: 1.15, color: 0xe6eef6, seed: 22 });
    tl.to(sO, { on: 0.4, duration: 0.3 }, wx("hook.8", "nickel,", -0.2)); tl.to(sO, { on: 0, duration: 0.5 }, wx("hook.8", "or", 0.1));
    tl.to(sP, { on: 0.4, duration: 0.3 }, wx("hook.8", "prices?", -0.2)); tl.to(sP, { on: 0, duration: 0.5 }, wx("hook.8", "And", 0.2));
    tl.to(QS.barge, { k: 1, duration: 2.4, ease: "power2.out" }, tI - 0.5);
    tl.to(eb.bars[0], { grow: 0, duration: 0.4 }, t9 + 0.5); tl.to(ol, { on: 0, duration: 0.3 }, t9 + 0.5); tl.to(QS.h8, { on: 0, duration: 0.4 }, t9 + 0.5);
    tl.to(QS.barge, { k: 0, duration: 0.01 }, t9 + 0.3);
    tl.to(QS.ore, { barrier: 0, smelt: 0, duration: 0.01 }, t9 + 0.3); tl.to(QS, { furnace: 0.3, duration: 0.8 }, t9);
  }
  // ── hook.9 · the glimpse of the claims: a line of identical cargo tags sways on a wire, each a figure in billions, none with a name;
  //    small teal clips close on most of them as "match" is said. The shot leaves before any gauge is shown ──
  const TAGXS = F("tags_h9").map((t, k) => lerp(TAGW.x0, TAGW.x1, (k + 0.5) / F("tags_h9").length));
  {
    const t9 = at("hook.9"), tF = wx("hook.9", "figures", -0.1), tMa = wx("hook.9", "match", -0.15), t10 = at("hook.10");
    tl.to(QS.tags, { on: 1, duration: 0.7, ease: "power2.out" }, t9 - 0.5);
    tl.set(PQ.poles, { 0: 0, 1: 0 }, t9 - 0.6); tl.set(PQ.poles, { 0: 1, 1: 1 }, END("hook") + 0.6);      // (the two floodlight poles at the wire out: they washed out its first tags)
    const TXM = (TAGW.x0 + TAGW.x1) / 2;
    camU(t9 - 0.85, 2.0, { tx: TXM, ty: TAGW.y - 0.42, tz: TAGW.z, dist: 6.9, az: 2, el: 9, shiftX: 0, shiftY: 0.02 }, "power2.inOut");
    camU(t9 + 1.2, t10 - t9 - 1.4, { dist: 6.7, az: -2, el: 10 }, "sine.inOut");
    F("tags_h9").forEach((t, k) => { const v = t.bn >= 10 ? p1(t.bn).replace(/\.0$/, "") : t.bn >= 1 ? p1(t.bn) : String(Math.round(t.bn * 100) / 100);
      lab3(v, TAGXS[k], TAGW.y - 0.375, TAGW.z + 0.03, tF - 0.2 + k * 0.03, t10 + 0.2, "tagnum", { w: 72, dy: -12 }); });
    tag(scene(tF, t10, "cut"), "Nickel exports, as quoted", "figures in US$ billion · no names", LX, 150, tF + 0.2, tMa + 1.2, { w: 520 });
    const tD9 = wx("hook.9", "differ", -0.1); tl.to(QS.tags, { lit: 1, duration: 0.4 }, tD9); tl.to(QS.tags, { lit: 0, duration: 0.4 }, wx("hook.9", "yet", 0.1));      // (two figures for one year, billions apart)
    tag(scene(tD9, t10, "cut"), "", "the lit figures: all for " + F("year"), LX, 236, tD9 + 0.2, wx("hook.9", "yet", 0.5), { w: 620, cls: "t28" });
    tl.to(QS.tags, { clips: F("tags_h9").filter((t) => t.match).length, duration: 1.0, ease: "none" }, tMa);
  }
  // ── hook.10 · the promise: the search box again over the quay at dusk, both ships lit; on "check a claim yourself" one tag drops
  //    from the wire into the box ──
  {
    const t10 = at("hook.10"), tCh = wx("hook.10", "check", -0.1), tEnd = END("hook");
    camU(t10 - 0.6, 1.4, { tx: 0.6, ty: 1.6, tz: -0.6, dist: 27, az: 2, el: 8.5, shiftX: 0.12, shiftY: -0.1 }, "power2.inOut");
    camU(t10 + 0.8, tEnd - t10 - 0.6, { dist: 26, az: -3, el: 9.5 }, "sine.inOut");
    const m = scene(t10 - 0.4, tEnd + 0.4, "cut");
    const rb = recapAsk(m, ["hook.1", "hook.2", "hook.3", "hook.4"], { x: LX, y: 150, w: 1000, size: 28, t: t10 - 0.3, out: tEnd + 0.3, label: "What people ask" });
    // the tag that drops: the last on the wire leaves it, and a tag falls into the search bar
    tl.set(QS.tags, { drop: 1 }, tCh);
    const tg = box(m, "droptag", '<svg viewBox="0 0 40 52" aria-hidden="true"><path d="M12 2 H28 L38 16 V50 H2 V16 Z" fill="#D0B07C" stroke="#8A7550" stroke-width="1.5"/><circle cx="20" cy="12" r="3" fill="#2a3340"/></svg>', LX + 960, 40, 44);
    tl.fromTo(tg, { autoAlpha: 0, y: 0, rotation: -12 }, { autoAlpha: 1, y: 70, rotation: 6, duration: 0.55, ease: "power2.in", immediateRender: false }, tCh);
    tl.to(tg, { y: 132, scale: 0.6, rotation: 0, duration: 0.35, ease: "power2.out" }, tCh + 0.55);
    tl.to(tg, { autoAlpha: 0, duration: 0.3 }, tEnd + 0.1);                    // (it stays in the box to the end of the line)
    tl.to(QS.tags, { on: 0, duration: 0.6 }, tEnd - 0.2);
    chapKick("history", at("history.1", 2.2));
  }

  // ═════════════ 2 · the turns in world trade ═════════════
  // The leaving ship through the decades, its hundred containers dark, then lit and opened by cargo as the World Bank's series counts
  // them: 1962's rubber bales, the oil drums that push them off by 1982 (a price tag on a drum swelling, then shrinking in 1986), the
  // factory crates that come down the belts of sheds rising behind the quay by 2000. The quay's clock tower carries the year. Then
  // the log ramp of the glimpse in an older light: the barrier drops, the plywood mill rises, its one press becomes eight; two trays:
  // the mill's coins against the taller stacks taken from the government and the log producers, the gap they leave. In short: the
  // deck from above in four bands, one for each time, the log ramp's barrier behind.
  const lr = (shares, total) => { const s = shares.reduce((a, b) => a + b, 0), raw = shares.map((v) => (v * total) / s), out = raw.map(Math.floor);
    raw.map((v, i) => [v - out[i], i]).sort((a, b) => b[0] - a[0]).slice(0, total - out.reduce((a, b) => a + b, 0)).forEach(([, i]) => out[i]++); return out; };
  const GRP = ["agri", "fuel", "food", "ores", "manuf"], CARGO_OF = { agri: CG.rubber, fuel: CG.drums, food: CG.sacks, ores: CG.ore, manuf: CG.crates };
  const WC = F("wdi_containers");
  // the deck in a year's blocks (bow to stern: farm raw materials, fuel, food, ores, manufactures), each block lit and opened on its cargo
  const deckYear = (year, t, d, o) => { let s0 = 0; const lay = [];
    GRP.forEach((g) => { const n = WC[String(year)][g]; if (n > 0) lay.push(paint("L", s0, s0 + n, { cargo: CARGO_OF[g], tone: 1, open: 1, dark: 0 }, t, d * n / 100, o)); s0 += n; });
    return lay; };
  // the middle of a block of slots on the leaving deck (over its containers)
  const blockMid = (from, to) => { let x = 0, z = 0; for (let s = from; s < to; s++) { const p = slotW("L", s); x += p[0]; z += p[2]; } return [x / (to - from), DECKY + CHT + 0.05, z / (to - from)]; };
  // a block's label beside it, not on it: off the hull on the water if the block lies on the water side (rows 0-4), else over the
  // quay's edge (rows 5-9); [x, y, z, dy]
  const beside = (from, to) => { let x = 0, r = 0; for (let s = from; s < to; s++) { x += slotW("L", s)[0]; r += Math.floor(s / 10); } x /= to - from; r /= to - from;
    return r < 4.5 ? [x, 0.55, SHZ + 1.88, -16] : [x, QT + 0.05, SHZ - 2.25, -62]; };          // (water side: on the hull's side under the block)
  const labBeside = (html, from, to, t0, t1, cls, w) => { const [x, y, z, dy] = beside(from, to);
    if (z < SHZ) return lab3(html, x, y, z, t0, t1, cls, { w, dy });
    // (a block on the water side: the label stands off the bow at the left, over no cargo, a leader to the block's end)
    let mx = Infinity, mz = 0; for (let s = from; s < to; s++) { const p = slotW("L", s); mx = Math.min(mx, p[0]); mz += p[2]; }
    const W = w + 60, DX = -(W + 90), DY = -40;
    return lab3(leader(DX, DY, W - 16, 44) + plated(html, "plate"), mx - 0.35, DECKY + CHT, mz / (to - from), t0, t1, cls.replace("up ", "").replace(" plate", "") + " nw left plb0", { w: W, dx: DX, dy: DY }); };
  // the clock tower's year (one figure shown at a time, running from one year to the next)
  const CLKP = [CLK[0], CLK[1] + CLKF, CLK[2] + 0.27];
  const yearsOn = (parent, segs, tEnd) => { const vals = [], times = [];
    segs.forEach(([y0, y1, t0, t1]) => { for (let y = y0; y <= y1; y++) { if (vals.length && vals[vals.length - 1] === y) continue; vals.push(y); times.push(y1 === y0 ? t0 : t0 + ((y - y0) / (y1 - y0)) * (t1 - t0)); } });
    return steps(parent, vals, times, tEnd); };
  {
    const c0 = BEG("history"), h1 = at("history.1"), h2 = at("history.2"), h3 = at("history.3"), h4 = at("history.4"), h5 = at("history.5"), h6 = at("history.6"), h8 = at("history.8s"), cEnd = END("history");
    // history.1: the leaving ship at its berth, its hundred containers dark; the tower reads 1962; the camera circles the deck from above
    camU(c0 - 0.2, 2.6, { tx: -8.4, ty: 0.9, tz: 1.0, dist: 17.5, az: 18, el: 40, shiftX: 0, shiftY: 0.02 }, "power2.inOut");
    camU(c0 + 2.4, h2 - c0 - 2.4, { tx: -9.4, tz: 1.4, dist: 16.5, az: -8, el: 46 }, "sine.inOut");      // (the mast's lamps out of the top right, where the mark is)
    tl.to(U, { night: 0.55, duration: 2 }, c0);
    paint("L", 0, 100, { dark: 1, tone: 0, open: 0, cargo: CG.none }, c0 + 0.2, 1.2);
    tl.to(QS, { clock: 1, duration: 0.6 }, h1 - 0.4);
    const clk = label3d("studio", "", { x: CLKP[0], y: CLKP[1], z: CLKP[2], dx: -42, dy: -15 }, h1 - 0.3, cEnd, { cls: "clockyr", w: 84 });
    // ("Yes, more than once.": the tower's year flicks forward through the turns the chapter tells, and back to 1962)
    const tYes = wx("history.1", "Yes,", 0.05), FL = [F("fuel_peak_year"), F("manuf_peak_year"), F("year"), F("wdi_first_year")];
    yearsOn(clk, [[F("wdi_first_year"), F("wdi_first_year"), h1 - 0.3, h1 - 0.3], ...FL.map((y, k) => [y, y, tYes + 0.15 + k * 0.3, tYes + 0.15 + k * 0.3]),
      [F("wdi_first_year"), F("crude_y1"), wx("history.3", "From", 0), wxEnd("history.3", "1974,")],
      [F("crude_y1"), F("fuel_peak_year"), wx("history.3", "By", 0), wxEnd("history.3", "1982,")], [F("fuel_peak_year"), F("oil_fall_year"), h4 - 0.2, wxEnd("history.4", "1986,")],
      [F("oil_fall_year"), F("manuf_peak_year"), wx("history.4", "By", 0), wxEnd("history.4", "2000,")]], h5 - 0.4);
    // history.2: the hundred light by cargo in 1962; the rubber block the largest; one small crate on the quay, too small for a container
    const tFarm = wx("history.2", "farm", -0.2), tRub = wx("history.2", "rubber,", 0.2), tWB = wx("history.2", "World", -0.2), y62 = String(F("wdi_first_year"));
    let s0 = 0; const B62 = {}; GRP.forEach((g) => { B62[g] = [s0, s0 + WC[y62][g]]; s0 += WC[y62][g]; });
    paint("L", B62.agri[0], B62.agri[1], { cargo: CG.rubber, tone: 1, open: 1, dark: 0, pop: 1 }, tFarm, 1.4);
    ["fuel", "food", "ores"].forEach((g, k) => paint("L", B62[g][0], B62[g][1], { cargo: CARGO_OF[g], tone: 1, open: 1, dark: 0, pop: 1 }, tRub + k * 0.35, 0.9));
    // (the deck views sit a little high, so a label beside a block on the water side stays clear of the subtitles)
    camU(h2 + 0.4, tWB - h2, { tx: blockMid(...B62.agri)[0], tz: 1.6, dist: 12.5, az: -30, el: 38, shiftY: 0.01 }, "sine.inOut");
    camU(tWB, h3 - tWB, { tx: -9.6, tz: 1.0, dist: 15, az: -14, el: 36, shiftY: 0.02 }, "sine.inOut");
    labBeside("<small>farm raw materials</small><b>" + Math.round(F("x1962_agri")) + "% of exports, " + y62 + "</b>", ...B62.agri, tFarm + 1.0, h3 - 0.2, "warm up plate", 300);
    tl.to(QS, { crate: 1, duration: 0.5, ease: "back.out(1.6)" }, tRub - 0.3);
    lab3("<small>manufactures</small><b>" + p1(F("x1962_manuf")) + "%</b>", CRATE[0], QT + 0.34, CRATE[2], tRub, h3 - 0.2, "warm up plate", { w: 170, dy: -50 });
    board(["World Bank", "World Development Indicators"], { x: -10.0, y: QT + 0.55, z: -1.55, w: 3.2, h: 0.62, depth: 0.08, tilt: 8, bg: "#0E1A24", fg: "#DCE6EF" }, tWB, h3 + 0.2);
    tl.to(QS, { crate: 0, duration: 0.4 }, h3 + 0.2);
    // history.3: the counter runs to 1974; a price tag on an oil drum swells; drums roll onto the deck and push the bales off; 1982
    const tPr = wx("history.3", "price", -0.2), tSev = wx("history.3", "times.", 0), tBy = wx("history.3", "By", -0.1), tPc = wx("history.3", "percent", -0.6);
    tl.to(QS, { pdrum: 1, duration: 0.6, ease: "back.out(1.5)" }, h3 + 0.2);
    // (the price's words beside the tag; the tag itself, on its stick from the drum's lid, is 0.135 long at US$1.70 and swells to 1.0
    //  at US$12.60: its length in proportion to the price, sevenfold; 1986's fall shrinks it by the same rule, US$25 to US$13)
    const tagHTML = '<div class="ptg"><div class="ptg-a">US$' + F("crude_p0").toFixed(2) + " a barrel, " + F("crude_y0") + '<span class="ptg-a2"> → US$' + F("crude_p1").toFixed(2) + ", " + F("crude_y1") + "</span></div>" +
      '<div class="ptg-b">US$' + F("oil_fall_p0") + " → US$" + F("oil_fall_p1") + " a barrel, " + F("oil_fall_year") + "</div></div>";
    const pt = label3d("studio", tagHTML, { x: DRUM[0] + 0.4, y: DRUM[1] + 1.95, z: DRUM[2], dx: -165, dy: -44 }, h3 + 0.6, wx("history.4", "turned", 0), { cls: "pricetag", w: 330 });
    const ptA = pt.querySelector(".ptg-a"), ptA2 = pt.querySelector(".ptg-a2"), ptB = pt.querySelector(".ptg-b");
    tl.set(ptB, { display: "none" }, h3 + 0.5); tl.set(ptA2, { display: "none" }, h3 + 0.5);
    const TAGL = 2.5;                                       // the tag's size factor at US$12.60 (its length 1.0)
    tl.set(QS, { ptag: TAGL * F("crude_p0") / F("crude_p1") }, h3 + 0.5);
    tl.to(QS, { ptag: TAGL, duration: 1.8, ease: "power1.inOut" }, tPr);
    tl.set(ptA2, { display: "inline" }, tPr + 1.6);
    camU(h3, tBy - h3, { tx: -9.6, ty: 0.9, tz: 0.2, dist: 12.5, az: -12, el: 22, shiftY: -0.07 }, "sine.inOut");
    const y82 = String(F("fuel_peak_year"));
    paint("L", WC[y82].agri, WC[y82].agri + WC[y82].fuel, { cargo: CG.drums, tone: 1, open: 1, dark: 0 }, tSev - 0.6, 3.4, { rev: true });
    let s82 = WC[y82].agri + WC[y82].fuel;
    ["food", "ores", "manuf"].forEach((g) => { paint("L", s82, s82 + WC[y82][g], { cargo: CARGO_OF[g], tone: 1, open: 1, dark: 0 }, tBy + 0.2, 0.6); s82 += WC[y82][g]; });
    camU(tBy, h4 - tBy, { tx: -9.4, ty: 0.8, tz: 1.6, dist: 17, az: -6, el: 58, shiftY: -0.022 }, "power1.inOut");
    labBeside("<small>fuel</small><b>" + Math.round(F("fuel_peak")) + "% of exports, " + y82 + "</b>", WC[y82].agri, WC[y82].agri + WC[y82].fuel, tPc, h4 + 0.2, "warm up plate", 280);
    // history.4: 1986: the tag shrinks; drums roll back off; factory sheds rise and light behind the quay and crates come down their
    // belts; by 2000 the factory crates are the largest block
    const tFell = wx("history.4", "fell", -0.2), tFac = wx("history.4", "factories.", -0.6), tB2 = wx("history.4", "By", -0.1), tPc2 = wx("history.4", "percent", -0.6);
    tl.set(ptA, { display: "none" }, tFell - 0.05); tl.set(ptB, { display: "block" }, tFell - 0.05);
    tl.to(QS, { ptag: TAGL * F("oil_fall_p1") / F("oil_fall_p0"), duration: 1.1, ease: "power2.inOut" }, tFell);
    tl.to(QS, { pdrum: 0, duration: 0.5 }, wx("history.4", "turned", 0));
    deckYear(F("oil_fall_year"), tFell + 0.3, 2.4, { rev: false });
    tl.to(QS.sheds, { on: 1, duration: 1.4, ease: "power2.out" }, tFac);
    camU(h4, tFac + 0.4 - h4, { tx: -13.2, ty: 0.9, tz: -2.2, dist: 13.5, az: 24, el: 24, shiftY: 0.02 }, "power2.inOut");
    camU(tFac + 0.6, tB2 - tFac - 0.4, { tx: -14.6, tz: -3.0, dist: 11, az: 14, el: 20 }, "sine.inOut");
    camU(tB2 + 0.1, h5 - tB2 - 0.1, { tx: -9.4, ty: 0.8, tz: 1.4, dist: 16.5, az: -10, el: 52, shiftY: -0.04 }, "power2.inOut");
    deckYear(F("manuf_peak_year"), tB2 + 0.3, 2.2);
    const y00 = String(F("manuf_peak_year")), c00 = 100 - WC[y00].manuf;
    labBeside("<small>manufactured goods</small><b>" + Math.round(F("manuf_peak")) + "% of exports, " + y00 + "</b>", c00, 100, tPc2, h5 - 0.3, "warm up plate", 300);
    tl.to(QS.sheds, { on: 0, duration: 0.6 }, h5 - 0.4);
    // history.5: back to the log ramp, in an older light; logs roll toward the ship; the barrier drops; the plywood mill rises
    const tBan = wx("history.5", "banned", -0.1), tPly = wx("history.5", "plywood", -0.4);
    oldOn(h5 - 0.6, 0.8, 0.9);
    tl.set(QS.logs, { on: 1, ship: 1, barrier: 0 }, h5 - 0.55);
    tl.set(PQ.poles, { 0: 0 }, h5 - 0.4); tl.set(PQ.poles, { 0: 1 }, cEnd + 1.2);      // (the floodlight pole west of the ramp: history.6's camera went through it)
    camU(h5 - 0.6, 1.2, { tx: RAMPX + 0.8, ty: 1.0, tz: -1.8, dist: 12.5, az: 40, el: 14, shiftX: 0, shiftY: 0 }, "power2.inOut");
    camU(h5 + 0.6, tPly - h5 - 0.4, { tx: RAMPX - 0.2, tz: -3.4, dist: 11.5, az: -28, el: 16 }, "sine.inOut");
    camU(tPly + 0.2, h6 - tPly - 0.6, { tx: RAMPX + 0.2, ty: 1.2, tz: -6.0, dist: 12, az: -36, el: 18 }, "sine.inOut");
    tl.to(QS.logs, { barrier: 1, duration: 0.55, ease: "power2.in" }, tBan);
    lab3("<small>log exports banned</small><b>early " + F("logs_decade") + "</b>", RAMPX - 0.4, QT + 1.55, -2.6, tBan + 0.4, tPly + 1.2, "up plate", { w: 260, dy: -8 });
    tl.to(QS.mill, { on: 1, presses: 1, duration: 1.2, ease: "power2.out" }, tPly);
    lab3("<small>processing at home, an earlier try</small><b>logs into plywood</b>", MILL[0], QT + 2.5, MILL[2], tPly + 0.6, h6 + 2.2, "up plate", { w: 500, dy: 36 });
    // history.6: one press becomes eight; plywood sheets stack and load. Then the two studies, on a plain beam
    const t8x = wx("history.6", "eightfold.", -0.4), tTwo = wx("history.6", "two", -0.1), tOne = wx("history.6", "One", -0.1), tOth = wx("history.6", "other", -0.2), tNet = wx("history.6", "net", -0.2), tInc = wx("history.6", "income", -0.2);
    camU(h6 - 0.5, 1.3, { tx: PRESSX + 0.93, ty: 0.9, tz: -8.7, dist: 6.0, az: -12, el: 30, shiftX: 0, shiftY: 0.02 }, "power2.inOut");      // (the presses, clear of the ramp)
    tl.to(QS.mill, { presses: 8, duration: 1.4, ease: "none" }, t8x);
    tl.to(QS.mill, { sheets: 1, duration: 2.4, ease: "none" }, t8x + 0.4); tl.to(QS.mill, { load: 1, duration: 2.0, ease: "none" }, t8x + 1.6);
    lab3("<small>plywood capacity</small><b>" + F("plywood_times") + " times</b>", PRESSX + 0.93, QT + 1.25, -9.0, t8x + 0.6, tTwo + 1.6, "up plate", { w: 200, dy: -14 });
    // (the two studies: a plain beam, a covered load on each tray, the same size: no amount is drawn. The first study's finding
    //  (earnings) comes over the loading plywood; the beam is the second study's, and comes with "the other")
    const TMX = (TRAY[0][0] + TRAY[1][0]) / 2;
    camU(tTwo + 1.7, tOne - tTwo - 1.8, { tx: PRESSX + 0.4, ty: 0.9, tz: -5.2, dist: 10.5, az: -22, el: 22, shiftX: 0.17, shiftY: 0 }, "power2.inOut");
    camU(tOne - 0.05, tOth - tOne - 0.7, { dist: 9.7, az: -16 }, "sine.inOut");
    camU(tOth - 0.7, 1.4, { tx: TMX, ty: 0.95, tz: -2.2, dist: 7.6, az: 8, el: 16, shiftX: 0.17, shiftY: 0 }, "power2.inOut");
    camU(tOth + 0.75, h8 - tOth - 1.35, { dist: 6.9, az: -7, el: 15 }, "sine.inOut");
    tl.to(QS.trays, { on: 1, load: 1, duration: 0.6, ease: "back.out(1.3)" }, tOth - 0.4);
    const m6s = scene(tOne, h8, "cut"), cited = "as cited in Kurniadi and others, " + F("loss_article_year");
    tag(m6s, "one study", "wood export earnings " + F("log_earn_pct") + "% lower than without a ban<em>" + cited + "</em>", LX, 170, tOne + 0.2, h8 - 0.3, { cls: "plate t28", w: 640 });
    tag(m6s, "the other", F("log_net_loss") + " for Indonesia<em>" + cited + "</em>", LX, 350, tNet - 0.3, h8 - 0.3, { cls: "plate t28", w: 640 });
    lab3("the industry<br>earned", TRAY[0][0], QT + 0.46, TRAY[0][2] + 0.6, tOth + 0.9, h8 - 0.3, "nm plate nw t28", { w: 220, dy: 6 });
    lab3("government and log<br>producers lost", TRAY[1][0] + 0.1, QT + 0.34, TRAY[1][2] + 0.6, tOth + 0.9, h8 - 0.3, "nm plate nw t28", { w: 310, dy: 6 });
    tl.to(QS.trays, { tip: 1, duration: 1.6, ease: "sine.inOut" }, tInc + 0.2);
    tag(m6s, "", "amounts not given in the article · not to scale", LX, 520, tNet + 0.2, h8 - 0.3, { cls: "t28", w: 640 });
    tl.to(QS.trays, { on: 0, load: 0, duration: 0.4 }, h8 - 0.2);
    tl.to(QS.mill, { on: 0, duration: 0.6 }, h8 - 0.2);
    // history.8s, in short: the leaving ship from above, its deck in four bands, one for each time (rubber, oil, factories, a mix: the
    // latest year's groups); the log ramp's barrier behind. A slow circle, then a hold
    inShort("history.8s", cEnd + 0.2); tag(scene(h8, cEnd + 0.2, "cut"), "", "four periods, not shares", LX, 156, h8 + 1.2, cEnd, { cls: "t28", w: 500 });
    oldOff(h8 - 0.4, 0.8);
    const yL = String(F("wdi_years") && Object.keys(F("wdi_years")).map(Number).sort((a, b) => b - a)[0]);
    const mix = lr(GRP.map((g) => WC[yL][g]), 25);
    paint("L", 0, 25, { cargo: CG.rubber, tone: 1, open: 1, dark: 0 }, h8 - 0.2, 0.8);
    paint("L", 25, 50, { cargo: CG.drums, tone: 1, open: 1, dark: 0 }, h8 - 0.2, 0.8);
    paint("L", 50, 75, { cargo: CG.crates, tone: 1, open: 1, dark: 0 }, h8 - 0.2, 0.8);
    { let s = 75; GRP.forEach((g, k) => { const n = mix[k]; for (let q = 0; q < n; q++) { paint("L", s, s + 1, { cargo: CARGO_OF[g], tone: 1, open: 1, dark: 0 }, h8 - 0.2, 0.05); s++; } }); }
    tl.to(DK.L, { gap: 1, duration: 0.8, ease: "sine.inOut" }, h8 - 0.2); tl.to(DK.L, { gap: 0, duration: 0.5 }, cEnd + 0.3);
    camU(h8 - 0.6, 1.6, { tx: -11.5, ty: 0.9, tz: 1.0, dist: 21, az: -10, el: 65, shiftX: 0, shiftY: -0.08 }, "power2.inOut");
    camU(h8 + 1.0, cEnd - h8 - 1.2, { az: -4, el: 64, dist: 20.6 }, "sine.inOut");
    tl.set(QS.logs, { on: 1, ship: 0, barrier: 1 }, h8 - 0.6);
    [["rubber,", 0, 25, "rubber"], ["oil,", 25, 50, "oil"], ["factories,", 50, 75, "factories"], ["mix.", 75, 100, "a mix"]].forEach(([w, a, b, txt]) =>
      lab3(txt, ...blockMid(a, b), wx("history.8s", w, -0.2), cEnd - 0.2, "nmx plate nw", { w: Math.round(txt.length * 13 + 50), dy: -12 }));
    tl.set(QS.logs, { on: 0, barrier: 0 }, cEnd + 0.4);
  }

  // ═════════════ 3 · sold and bought, and with whom ═════════════
  // Both ships at their berths in 2025, the clock tower's year; at each customs gate the passing container's HS chapter shows on the
  // gate's plate (BPS's plaque; what an HS chapter is, on screen). Each deck counted from above: the leaving deck's three largest
  // groups open on their cargo and light warm white (16 + 12 + 10 = 38), the arriving deck's light blue (16 + 15 + 13 = 44). The two
  // fuel blocks lift off and meet over the quay: the sold one opens into a heap of raw coal and a smaller gas tank, the bought one
  // into a large tank of refined fuel with a petrol and a diesel pump on its side, beside a smaller tank of crude. The camera rises to
  // the real Earth: lanes to the partners as wide as their shares, the year running 2002 to 2025, China's lane thickening, the two
  // small decks beside it counting; the lanes of what is bought drawn for 2025. In short: back to both decks from above, lit.
  {
    const c0 = BEG("today"), d1 = at("today.1s"), d2 = at("today.2"), d3 = at("today.3"), d4 = at("today.4"), d5 = at("today.5"), d6 = at("today.6"), cEnd = END("today");
    chapKick("today", d1 + 2.2);
    tl.to(QS.gate, { on: 0, duration: 0.3 }, at("hook.7s", -0.3));
    // today.1s: both ships side by side; the tower reads 2025; at the gates each container's chapter shows on a plate as it passes
    paint("L", 0, 100, { dark: 0, tone: 0, open: 0, cargo: CG.none }, c0 + 0.3, 1.0);
    paint("R", 0, 100, { dark: 0, tone: 0, open: 0, cargo: CG.none }, c0 + 0.3, 1.0);
    tl.to(U, { night: 0.6, duration: 1.5 }, c0);
    camU(c0 - 0.2, 2.6, { tx: 0, ty: 1.2, tz: -1.6, dist: 25, az: 0, el: 11, shiftX: 0, shiftY: 0.02 }, "power2.inOut");
    camU(c0 + 2.6, d2 - c0 - 2.8, { dist: 22.5, az: 5, el: 12 }, "sine.inOut");
    const clk = label3d("studio", "", { x: CLK[0], y: CLK[1] + CLKF, z: CLK[2] + 0.27, dx: -42, dy: -15 }, c0 + 0.6, d2, { cls: "clockyr", w: 84 }); steps(clk, [F("year")], [c0 + 0.6]);
    tl.to(QS.gate, { on: 1, duration: 0.6 }, c0 + 0.5);
    // the gates' plates: the chapter of each container as it passes (the leaving side's three largest, the arriving side's), one at a
    // time, as each truck reaches its gate (the trucks pass every 5/3 s: gate.run runs with the timeline)
    const codesX = [1, 2, 3].map((k) => F("x_top" + k + "_ch")), codesM = [1, 2, 3].map((k) => F("m_top" + k + "_ch"));
    ["L", "R"].forEach((sd) => { const pl = label3d("studio", "", { x: GATEX[sd], y: QT + 1.85, z: LANEZ + 0.95, dx: -30, dy: -18 }, d1 - 0.2, d2 - 0.3, { cls: "hsplate", w: 60 });
      const vals = [], times = []; for (let t = 0; t < TOTAL; t += 5 / 3) { const tt = t + (sd === "L" ? 0.83 : 0.83); if (tt < d1 - 0.2 || tt > d2) continue; vals.push((sd === "L" ? codesX : codesM)[vals.length % 3]); times.push(tt); }
      steps(pl, vals, times, d2 - 0.3); });
    board([F("page_bps")], { x: 0.95, y: QT + 0.75, z: -1.2, w: 4.4, h: 0.7, depth: 0.08, tilt: 4, bg: "#0E1A24", fg: "#DCE6EF" }, wx("today.1s", "BPS,", -0.1), d2 - 0.2);
    tag(scene(d1, d2, "cut"), "HS chapter", "a customs group of goods with a number (" + F("x_top1_ch") + " is fuels, " + F("x_top3_ch") + " is " + F("x_top3_say") + ")", LX, 250, d1 + 0.2, d2 - 0.3, { w: 590, cls: "plate t28" });
    tl.to(QS.gate, { on: 0, duration: 0.4 }, d2 - 0.2);
    // today.2: the leaving deck from above; its three largest groups open on their cargo and light warm white; the rest stay dim
    const XC = F("x_containers"), nCoal = Math.round(XC[0] * F("fuel_x_rest_pct") / 100);
    const XB = [[0, XC[0]], [XC[0], XC[0] + XC[1]], [XC[0] + XC[1], XC[0] + XC[1] + XC[2]]];
    const tF = wx("today.2", "fuels,", -0.2), tP = wx("today.2", "palm", -0.2), tI = wx("today.2", "iron", -0.2), tT = wx("today.2", "together", -0.1);
    camU(d2 - 0.6, 1.6, { tx: -SHX + 0.4, ty: 0.8, tz: SHZ - 0.4, dist: 15.5, az: -10, el: 58, shiftX: 0.15 }, "power2.inOut");
    tl.to(QS.shipL, { lights: 0.06, duration: 0.8 }, d2 - 0.4); tl.to(QS, { bloomK: 0.3, duration: 0.8 }, d2 - 0.4); tl.to(QS.shipL, { lights: 1, duration: 0.8 }, d3); tl.to(QS.shipR, { lights: 0.1, duration: 0.8 }, d3); tl.to(QS.shipR, { lights: 1, duration: 0.8 }, d4 - 0.2); tl.to(QS, { bloomK: 0.7, duration: 0.8 }, d4 - 0.2);      // (no glow over the tiles being counted)
    camU(d2 + 1.0, d3 - d2 - 1.4, { dist: 14.5, az: 4, el: 62 }, "sine.inOut");
    paint("L", 0, nCoal, { cargo: CG.coal, tone: 1, open: 1, pop: 1 }, tF, 0.7); paint("L", nCoal, XC[0], { cargo: CG.drums, tone: 1, open: 1, pop: 1 }, tF + 0.5, 0.4);
    paint("L", XB[1][0], XB[1][1], { cargo: CG.palm, tone: 1, open: 1, pop: 1 }, tP, 0.8);
    paint("L", XB[2][0], XB[2][1], { cargo: CG.coils, tone: 1, open: 1, pop: 1 }, tI, 0.7);
    // a block's label over its middle (the blocks are bands along the deck, one after another from the water side)
    const midS = (side) => (a, b) => { let x = 0, z = 0; for (let s = a; s < b; s++) { const p = slotW(side, s); x += p[0]; z += p[2]; } return [x / (b - a), DECKY + CHT + 0.15, z / (b - a)]; };
    const midL = midS("L");
    const pctX = (k) => p1(F("x_top" + k + "_pct")) + "%";
    // (each label off the bow, beside the deck, over no tile: a leader to its block's end)
    const endLab = (side, html, a, b, t, t1, w, dy) => { const L = side === "L"; let mx = L ? Infinity : -Infinity, mz = 0; for (let s = a; s < b; s++) { const p = slotW(side, s); mx = L ? Math.min(mx, p[0]) : Math.max(mx, p[0]); mz += p[2]; }
      const dx = L ? -(w + 110) : 110; return lab3(leader(dx, dy, L ? w + 2 : -2, 24) + plated(html, "plate"), mx + (L ? -0.35 : 0.35), DECKY + CHT, mz / (b - a), t, t1, "nmx t28 nw " + (L ? "right" : "left"), { w, dx, dy }); };
    endLab("L", "fuels <b>" + pctX(1) + "</b>", ...XB[0], tF + 0.4, d3 - 0.2, 230, 60);
    endLab("L", "palm oil and other<br>fats and oils <b>" + pctX(2) + "</b>", ...XB[1], tP + 0.4, d3 - 0.2, 320, -40);
    endLab("L", "iron and steel <b>" + pctX(3) + "</b>", ...XB[2], tI + 0.4, d3 - 0.2, 320, -110);
    tag(scene(tT, d3, "cut"), "", "<b>" + Math.round(F("x_three_pct")) + "% of exports</b>", LX, 150, tT, d3 - 0.2, { cls: "warm plate big38", w: 360 });
    // today.3: the camera crosses to the arriving deck; its three largest light blue
    const MC = F("m_containers"), MB = [[0, MC[0]], [MC[0], MC[0] + MC[1]], [MC[0] + MC[1], MC[0] + MC[1] + MC[2]]];
    const tF3 = wx("today.3", "fuels,", -0.2), tM3 = wx("today.3", "machinery,", -0.2), tE3 = wx("today.3", "electrical", -0.2), tT3 = wx("today.3", "together", -0.1);
    camU(d3 - 0.3, 1.8, { tx: SHX - 0.4, ty: 0.8, tz: SHZ - 0.4, dist: 15.5, az: 8, el: 58, shiftX: -0.15 }, "power2.inOut");
    camU(d3 + 1.5, d4 - d3 - 1.7, { dist: 14.5, az: -4, el: 62 }, "sine.inOut");
    paint("R", MB[0][0], MB[0][1], { cargo: CG.tanks, tone: 1, open: 1, pop: 1 }, tF3, 0.7);
    paint("R", MB[1][0], MB[1][1], { cargo: CG.machines, tone: 1, open: 1, pop: 1 }, tM3, 0.7);
    paint("R", MB[2][0], MB[2][1], { cargo: CG.screens, tone: 1, open: 1, pop: 1 }, tE3, 0.7);
    const midR = midS("R");
    const pctM = (k) => p1(F("m_top" + k + "_pct")) + "%";
    endLab("R", "fuels <b>" + pctM(1) + "</b>", ...MB[0], tF3 + 0.4, d4 - 0.2, 230, 60);
    endLab("R", "machinery <b>" + pctM(2) + "</b>", ...MB[1], tM3 + 0.4, d4 - 0.2, 270, -20);
    endLab("R", "electrical goods<br>and electronics <b>" + pctM(3) + "</b>", ...MB[2], tE3 + 0.4, d4 - 0.2, 330, -120);
    tag(scene(tT3, d4, "cut"), "", "<b>" + Math.round(F("m_three_pct")) + "% of imports</b>", LX, 150, tT3, d4 - 0.2, { cls: "blue plate big38", w: 360 });
    // today.4: the two fuel blocks lift off their decks and meet over the quay; the sold one opens into raw coal and a smaller gas tank,
    // the bought one into a large tank of refined fuel (a petrol and a diesel pump on its side) and a smaller tank of crude
    const tC4 = wx("today.4", "coal,", -0.6), tO4 = wx("today.4", "oil,", -0.5), tR4 = wx("today.4", "refined,", -0.2);
    // (from the south-west, over the arriving ship's bow: the blocks fly in from the decks; the tank farm and the warehouse far behind)
    camU(d4 - 0.4, 2.0, { tx: FUELP[0] + 0.25, ty: 0.8, tz: FUELP[2] + 0.2, dist: 6.6, az: -16, el: 21, shiftX: 0, shiftY: 0.03 }, "power2.inOut");
    camU(d4 + 1.8, d5 - d4 - 3.4, { dist: 6.3, az: -22, el: 20 }, "sine.inOut");
    tl.to(QS, { wdoor: 0, duration: 0.6 }, d4 - 0.4); tl.to(QS, { wdoor: 1, duration: 0.4 }, d5 + 0.6);
    // (the pumps on the refined tank's side toward the camera: the head places them; their names as "petrol" and "diesel" are said)
    { const R = 0.78 * FUELS, a0 = Math.atan2(0.95, -0.31), pp = (da) => [FUELP[0] + FUELS * 1.25 + Math.cos(a0 + da) * R, QT + 0.66 * FUELS, FUELP[2] + Math.sin(a0 + da) * R];
      lab3("petrol", ...pp(0.32), wx("today.4", "petrol,", -0.1), d5 - 0.4, "nm plate nw", { w: 110, dy: -34 });
      lab3("diesel", ...pp(-0.32), wx("today.4", "diesel", -0.1), d5 - 0.4, "nm plate nw", { w: 110, dy: -34 }); }
    paint("L", 0, XC[0], { vis: 0 }, d4 + 0.05, 0.05); paint("R", 0, MC[0], { vis: 0 }, d4 + 0.05, 0.05);
    tl.to(QS.fuel, { lift: 1, duration: 2.2, ease: "power1.inOut" }, d4 + 0.05);
    tl.to(QS.fuel, { openX: 1, duration: 1.0, ease: "power2.out" }, tC4);
    tl.to(QS.fuel, { openM: 1, duration: 1.0, ease: "power2.out" }, tO4);
    lab3("<small>sold</small><b>mainly coal, a raw fuel</b>", FUELP[0] - 1.9 * FUELS, QT + 1.25 * FUELS, FUELP[2], tC4 + 0.8, d5 - 0.4, "warm up plate nw", { w: 300, dy: -10 });
    lab3("<small>bought</small><b>mainly oil, most of it<br>already refined</b>", FUELP[0] + 1.6 * FUELS, QT + 1.5 * FUELS, FUELP[2], tR4, d5 - 0.4, "blue up plate nw", { w: 300, dy: -10 });
    // (the blocks back on their decks while the Earth is on screen, the fuel pieces gone)
    tl.set(QS.fuel, { lift: 0, openX: 0, openM: 0 }, d5 + 0.6); paint("L", 0, XC[0], { vis: 1 }, d5 + 0.6, 0.05); paint("R", 0, MC[0], { vis: 1 }, d5 + 0.6, 0.05);
    // today.5: the camera rises from the quay to the real Earth: the lanes to the partners, each as wide as its share; the years run
    // from 2002 to 2025 and China's lane thickens; the leaving deck's hundred beside it counts 5, then 24; the arriving deck's, 36
    const t24 = wx("today.5", "24", 0.1), tUp = end("today.4", 0.15), tSw = d5 + 0.05, tCh = wx("today.5", "China", -0.3), t02 = wx("today.5", "2002,", 0.2), t25 = wx("today.5", "2025.", 0.1), tAl = wx("today.5", "supplied", -0.4);
    camU(tUp, tSw - tUp + 0.1, { tx: 0, ty: 1.0, tz: 4, dist: 46, az: 0, el: 86 }, "power2.in");
    veilLight(tSw, { k: 0.8, in: 0.3, out: 0.5 });
    tl.set(U, { on: 0 }, tSw);
    tl.set(SP, { on: 1, rot: 0, chase: 0, lookR: 0, shiftX: 0.1, shiftY: 0, fov: 32, sunLon: 112, sunLat: 6, clouds: 0.4, camLon: D.home[0], camLat: D.home[1], camDist: 1.25 }, tSw);
    space(tSw + 0.05, 1.6, { camLon: 114, camLat: 11, camDist: 3.05 }, "power2.out");
    space(tSw + 1.8, t25 - tSw - 1.8, { camLon: 115.5, camLat: 11.3, camDist: 3.0 }, "sine.inOut");
    space(t25 + 0.2, d6 - t25 - 1.4, { camLon: 112, camLat: 11, camDist: 3.0 }, "sine.inOut");
    Object.assign(GS, { lanes: 0, buy: 0, year: F("china_x_first_year"), deck: 0, nX: 0, nM: 0 });
    tl.to(GS, { lanes: 1, duration: 1.4, ease: "power1.inOut" }, tSw + 0.5);
    const yX0 = F("china_x_first_year"), yX1 = F("year");
    tl.to(GS, { year: yX1, duration: t24 - t02 + 0.3, ease: "none" }, t02 - 0.2);
    tl.to(GS, { deck: 1, duration: 0.6 }, tCh);
    tl.to(GS, { nX: Math.round(F("china_x_first")), duration: 0.5, ease: "none" }, wx("today.5", "percent", -0.3, 1));
    tl.to(GS, { nX: Math.round(F("china_x_pct")), duration: t24 - t02, ease: "none" }, t02);
    tl.to(GS, { buy: 1, duration: 1.2, ease: "power1.inOut" }, tAl);
    tl.to(GS, { nM: Math.round(F("china_m_pct")), duration: 1.1, ease: "none" }, tAl + 0.3);
    const yr5 = box(scene(tCh - 0.3, d6, "cut"), "datestamp yr-big", "<small>Year</small>", LX, 690, 260); on(yr5, tCh - 0.2, d6 - 0.6);
    const ys = []; for (let y = yX0; y <= yX1; y++) ys.push(y);
    steps(el("div", "tk", yr5), ys, ys.map((y) => (t02 - 0.2) + ((y - yX0) / (yX1 - yX0)) * (t24 - t02 + 0.3)), d6);
    // the lanes' names, at their ends or where they leave the visible Earth (the United States and the European Union lie beyond it)
    const slerpLL = (a, b, f) => { const v = (lo, la) => [Math.cos(la * Math.PI / 180) * Math.cos(lo * Math.PI / 180), Math.cos(la * Math.PI / 180) * Math.sin(lo * Math.PI / 180), Math.sin(la * Math.PI / 180)];
      const A = v(...a), B = v(...b), w = Math.acos(Math.max(-1, Math.min(1, A[0] * B[0] + A[1] * B[1] + A[2] * B[2]))), s1 = Math.sin((1 - f) * w) / Math.sin(w), s2 = Math.sin(f * w) / Math.sin(w);
      const P = [0, 1, 2].map((k) => s1 * A[k] + s2 * B[k]); return [Math.atan2(P[1], P[0]) * 180 / Math.PI, Math.asin(P[2]) * 180 / Math.PI]; };
    const NAMES = Object.fromEntries(F("lane_keys").map((k, i) => [k, F("lanes")[i]]));
    const far = { usa: VIA.usa[2], eu: VIA.eu[3] };              // (where those two lanes still show on the Earth's near side)
    F("lane_keys").forEach((k) => { if (k === "china") return; const p = far[k] || D.laneEnds[k];
      globeLab(k === "asean" ? "other ASEAN countries" : k === "eu" ? "to the European Union" : NAMES[k], p[0], p[1], tSw + 1.2, d6 - 0.5, k === "eu" ? { cls: "nodot lanenm ends", w: 250, dx: -310, dy: -14, alt: 60 } : k === "asean" ? { cls: "nodot lanenm ends", w: 250, dx: -262, dy: -14, alt: 60 } : { cls: "nodot lanenm", w: 170, dx: -15, dy: -14, alt: 60 }); });
    globeLab("China", D.laneEnds.china[0], D.laneEnds.china[1], tSw + 1.2, d6 - 0.5, { cls: "nodot lanenm hi", w: 120, dx: -30, dy: -16, alt: 60 });
    // the two small decks beside the lane: which is which
    globeLab("sold", DECKLL[0], DECKLL[1], tCh + 0.4, d6 - 0.5, { cls: "nodot lanenm warmw", w: 90, dx: -107, dy: 42, alt: 400 });
    globeLab("bought", DECKLL[0], DECKLL[1], tAl + 0.2, d6 - 0.5, { cls: "nodot lanenm buyb", w: 90, dx: 21, dy: 42, alt: 400 });
    const pX = (v) => Math.round(v) + "%";
    tag(scene(tCh, d6, "cut"), "to China", pX(F("china_x_first")) + " of exports, " + yX0 + " → <b>" + pX(F("china_x_pct")) + "</b>, " + yX1, LX, 486, t02 + 0.2, d6 - 0.5, { cls: "warm", w: 330 });
    tag(scene(tAl, d6, "cut"), "from China", "<b>" + pX(F("china_m_pct")) + "</b> of imports, " + yX1, LX, 600, tAl + 0.6, d6 - 0.5, { cls: "blue", w: 330 });
    credit(tSw + 0.6, d6 - 0.3, F("page_bps"), { y: 814 }); credit(tSw + 0.6, d6 - 0.3, "by destination and by origin");
    // today.6, in short: back to the quay, both decks from above, the 38 and the 44 lit, the lane to China bright on the water beyond
    const tDn = d6 - 1.0;
    space(tDn, 0.95, { camLon: D.home[0], camLat: D.home[1], camDist: 1.06 }, "power2.in");
    veilLight(d6 - 0.05, { k: 0.8, in: 0.3, out: 0.5 });
    tl.set(SP, { on: 0 }, d6 - 0.05);
    // (from nearly straight above: the cranes' legs and booms stand beside the decks, not over them; the lane on the water in front)
    tl.set(U, { on: 1, tx: 0, ty: 0.8, tz: 4.0, dist: 38, az: 0, el: 87, shiftX: 0, shiftY: 0 }, d6 - 0.05);
    camU(d6, 1.6, { dist: 30.4, el: 84, az: 1.5, tz: 4.2 }, "power2.out");
    camU(d6 + 1.6, cEnd - d6 - 1.4, { az: -3.5, el: 80, dist: 29.4 }, "sine.inOut");
    tl.to([QS.shipL, QS.shipR], { lights: 0.12, duration: 0.6 }, d6); tl.to(QS, { bloomK: 0.34, duration: 0.6 }, d6); tl.to([QS.shipL, QS.shipR], { lights: 1, duration: 0.8 }, cEnd + 1.7); tl.to(QS, { bloomK: 0.7, duration: 0.8 }, cEnd + 1.7);      // (no glow over the lit tiles)
    inShort("today.6", cEnd + 0.2);
    tl.to(QS, { lane: 1, duration: 1.0 }, d6 + 0.6);
    lab3("<b>" + Math.round(F("x_three_pct")) + "% of exports</b>", -SHX, DECKY + CHT + 0.3, SHZ + 2.3, d6 + 0.9, cEnd - 0.2, "warm up plate big2 nw", { w: 240, dy: -10 });
    lab3("<b>" + Math.round(F("m_three_pct")) + "% of imports</b>", SHX, DECKY + CHT + 0.3, SHZ + 2.3, d6 + 0.9, cEnd - 0.2, "blue up plate big2 nw", { w: 240, dy: -10 });
    lab3("China", 0, 0.05, 8.35, d6 + 1.4, cEnd + 0.2, "nm plate nw t28", { w: 150, dy: -60 });
  }

  // ═════════════ 4 · the trade network ═════════════
  // One unbroken flight (DIRECTION.md section 3, chapter 4). From today.6's rest the camera rises along the lane to China to the real
  // Earth of today.5. On "network" the lanes lift off as threads of light and the sixty economies' lights rise from their places on
  // the Earth; the Earth dims and falls away; the lights drift to the places the page's seeded layout gives them and stop. From
  // there the network stands in the studio (the camera hands over with the same view, so nothing jumps): sixty points of light in
  // dark space, 380 threads, a point's size its PageRank in the year on the counter, Indonesia warm white. The counter spins back to
  // 1995 and runs forward with the voice while the camera flies through the middle; Indonesia's rank rides beside it; a glass ring
  // holds its 1995-1997 size. The groups take their colours one after another (violet with Indonesia, rose, pale sky, sand) inside
  // a soft glow round each member; between the two windows the colours change at one even pace and Indonesia's own threads change
  // width with their shares (Japan thins, China widens). A hundred pulses of nickel leave Indonesia, 72 down the thread to China; China's lithium-ion cells leave its far
  // side as hollow rings, a dark gap between the streams. In short: the whole network turning; then the dive into Indonesia's light,
  // the quay opening beneath, over the ore heap. No teal, no amber: these results have no pass mark. It is not a map: the points
  // stand where the page's layout puts them, in the studio, and the tag of graph.1 says so on screen.
  {
    const c0 = BEG("graph"), g1 = at("graph.1"), g2 = at("graph.2"), g3 = at("graph.3"), g4 = at("graph.4"), g5 = at("graph.5"), g6 = at("graph.6"), cEnd = END("graph");
    const NP3 = (i) => { const p = nodeP(i); return [p[0], NETY + p[1], p[2]]; };
    const RANK = F("rank_by_year"), P10 = F("partners10m_by_year");
    Object.keys(RANK).forEach((y) => { if (NODES[IDN].xr[+y - Y0] !== RANK[y]) throw new Error("the page's rank for Indonesia differs from TR-N1 in " + y); });
    const ord = (n) => n + (n % 100 >= 11 && n % 100 <= 13 ? "th" : ["th", "st", "nd", "rd"][n % 10] || "th");
    const rad = (i, y) => KR * Math.sqrt(scoreAt(i, y) || NODES[i].xs.find((v) => v != null));
    const top10 = (y) => NODES.map((n, i) => [n.xr[y - Y0], i]).filter(([r]) => r != null && r <= 10).map(([, i]) => i);
    const byName = (nm) => { const i = NODES.findIndex((n) => n.name === nm); if (i < 0) throw new Error("no point named " + nm); return i; };
    const tD = end("graph.6", 1.0), tQ = tD + 1.25;        // the dive into Indonesia's light, and the quay beneath it
    const netTag = (kicker, html, t0, t1, o) => tag(scene(t0 - 0.05, t1 + 0.4, "cut"), kicker, html, LX, (o && o.y) || 150, t0, t1, { w: (o && o.w) || 640, cls: "net" + (o && o.t28 ? " t28" : "") });

    // ── where things will be seen. The camera's moves in the network are recorded as they are made (camN), so that the names can be
    //    laid out, after the chapter's last move, where each point will be on the frame at every moment its name shows. The camera
    //    is placed as the kit's studio places it (studio3d.js, apply: az, el and dist round the target, fov 30, shiftX and shiftY in
    //    frames), and each move runs from where the camera was when it began, as GSAP runs it ──
    const TAN = Math.tan(15 * Math.PI / 180), CT = [];
    const camN = (t, d, cam, ease) => { CT.push({ t, d: Math.max(0.3, d), cam, ease: ease || "sine.inOut" }); camU(t, d, cam, ease); };
    const EZ = { "sine.inOut": (k) => 0.5 - Math.cos(Math.PI * k) / 2, "power2.inOut": (k) => (k < 0.5 ? 4 * k * k * k : 1 - Math.pow(2 - 2 * k, 3) / 2),
      "power2.in": (k) => k * k * k, "power2.out": (k) => 1 - Math.pow(1 - k, 3) };
    let CAM0 = null, CS = null;
    const camAt = (t) => {
      if (!CS) { const L = CT.slice().sort((a, b) => a.t - b.t), from = [];
        const run = (tt, n) => { const s = Object.assign({}, CAM0);
          for (let j = 0; j < n; j++) { const e = L[j]; if (tt <= e.t) continue; const q = (EZ[e.ease] || EZ["sine.inOut"])(Math.min(1, (tt - e.t) / e.d));
            Object.keys(e.cam).forEach((p) => { s[p] = from[j][p] + (e.cam[p] - from[j][p]) * q; }); }
          return s; };
        L.forEach((e, j) => { from[j] = run(e.t, j); }); CS = { run: (tt) => run(tt, L.length), memo: new Map() }; }
      const k = Math.round(t * 20); if (!CS.memo.has(k)) CS.memo.set(k, CS.run(k / 20)); return CS.memo.get(k); };
    const proj = (c, P) => { const az = c.az * Math.PI / 180, el = c.el * Math.PI / 180, d = c.dist;
      const e = [c.tx + d * Math.cos(el) * Math.sin(az), c.ty + d * Math.sin(el), c.tz + d * Math.cos(el) * Math.cos(az)];
      const f = [c.tx - e[0], c.ty - e[1], c.tz - e[2]], fl = Math.hypot(f[0], f[1], f[2]); f[0] /= fl; f[1] /= fl; f[2] /= fl;
      const rl = Math.hypot(f[2], f[0]) || 1, r = [-f[2] / rl, 0, f[0] / rl], u = [-r[2] * f[1], r[2] * f[0] - r[0] * f[2], r[0] * f[1]];
      const v = [P[0] - e[0], P[1] - e[1], P[2] - e[2]], z = v[0] * f[0] + v[1] * f[1] + v[2] * f[2];
      const X = v[0] * r[0] + v[2] * r[2], Y = v[0] * u[0] + v[1] * u[1] + v[2] * u[2];
      return { x: 960 + (540 * X) / (z * TAN) + (c.shiftX || 0) * 1920, y: 540 - (540 * Y) / (z * TAN) + (c.shiftY || 0) * 1080, z }; };
    // a camera that holds a set of points inside a box of the frame, looking at their middle from az and el: the nearest that fits
    // (the box's middle made the frame's by shiftX and shiftY)
    const fitCam = (ids, az, el, bx, year, qn) => { let ps = ids.map(NP3), m = [0, 1, 2].map((k) => ps.reduce((s, p) => s + p[k], 0) / ps.length);
      if (qn) { const ds = ids.map((i, k) => [Math.hypot(ps[k][0] - m[0], ps[k][1] - m[1], ps[k][2] - m[2]), i]).sort((a, b) => a[0] - b[0]);
        ids = ds.slice(0, Math.max(2, Math.round(ds.length * qn))).map(([, i]) => i); }
      const sx = ((bx[0] + bx[2]) / 2 - 960) / 1920, sy = ((bx[1] + bx[3]) / 2 - 540) / 1080;
      let lo = 0.4, hi = 14;
      for (let it = 0; it < 32; it++) { const d = (lo + hi) / 2, c = { tx: m[0], ty: m[1], tz: m[2], az, el, dist: d, shiftX: sx, shiftY: sy };
        const ok = ids.every((i) => { const q = proj(c, NP3(i)); if (q.z <= 0.1) return false; const rp = (rad(i, year) * 540) / (q.z * TAN);
          return q.x - rp >= bx[0] && q.x + rp <= bx[2] && q.y - rp >= bx[1] && q.y + rp <= bx[3]; });
        if (ok) hi = d; else lo = d; }
      return { tx: m[0], ty: m[1], tz: m[2], az, el, dist: hi * 1.04, shiftX: sx, shiftY: sy }; };

    // ── the names on the points. Each name takes, in turn (Indonesia, China, the names the lines say, then the others), the first
    //    of twelve places round its point that stays clear, through its whole time on screen, of the names already placed, of the
    //    plates that stand where they are put (the rank, the held ranks, the gap), of the tags, the counter and its note, the credit,
    //    the subtitles and the brand; with none clear, the least covered. A name shown over several shots glides to its next place
    //    while the camera moves ──
    const ZONES = [[100, 60, 790, 345], [100, 596, 560, 722], [100, 740, 830, 806], [70, 812, 430, 864], [0, 852, 1920, 1080], [1600, 0, 1920, 92]];
    const FIX = [], REQ = []; let KEY = 0;
    const nm = (i, segs, o) => { o = o || {}; const key = ++KEY, w = Math.round((i === IDN ? 11.4 : 10.6) * NODES[i].name.length + 22);
      segs.forEach(([t0, t1, year]) => { if (t1 - t0 > 0.5) REQ.push({ i, t0, t1, year: year || 2024, key, cls: o.cls || "", pri: o.pri == null ? 3 : o.pri, w, h: 29 }); }); };
    const fixAt = (i, t0, t1, ox, oy, w, h) => FIX.push({ i, t0, t1, ox, oy, w, h });
    const fixP = (P, t0, t1, ox, oy, w, h) => FIX.push({ P, t0, t1, ox, oy, w, h });
    const cover = (a, b) => Math.max(0, Math.min(a[2], b[2]) - Math.max(a[0], b[0]) + 10) * Math.max(0, Math.min(a[3], b[3]) - Math.max(a[1], b[1]) + 6);
    const rectAt = (q, t, ox, oy) => { const p = proj(camAt(t), q.P || NP3(q.i)); if (p.z < 0.08) return null; ox = ox == null ? q.ox : ox; oy = oy == null ? q.oy : oy;
      return [p.x + ox - q.w / 2, p.y + oy - q.h / 2, p.x + ox + q.w / 2, p.y + oy + q.h / 2]; };
    const layNames = () => {
      const placed = FIX.slice();
      REQ.slice().sort((a, b) => a.pri - b.pri || a.t0 - b.t0).forEach((q) => {
        const n = Math.max(3, Math.min(9, Math.ceil((q.t1 - q.t0) / 0.8))), ts = [];
        for (let k = 0; k < n; k++) ts.push(q.t0 + 0.3 + ((q.t1 - q.t0 - 0.5) * k) / (n - 1));
        const pm = proj(camAt((q.t0 + q.t1) / 2), NP3(q.i)), g = Math.min(90, (rad(q.i, q.year) * 540 * 1.05) / (Math.max(0.08, pm.z) * TAN)) + 9, W2 = q.w / 2, H2 = q.h / 2, gd = g * 0.72;
        const CAND = [[g + W2, -H2 * 0.6], [-(g + W2), -H2 * 0.6], [gd + W2, -(gd + H2)], [-(gd + W2), -(gd + H2)], [gd + W2, gd + H2], [-(gd + W2), gd + H2],
          [0, -(g + H2)], [0, g + H2], [g + W2, -(g + q.h * 1.6)], [-(g + W2), -(g + q.h * 1.6)], [g + W2, g + q.h * 1.6], [-(g + W2), g + q.h * 1.6]];
        let best = CAND[0], bestS = Infinity;
        CAND.forEach(([ox, oy], ci) => { let s = ci * 0.5;
          ts.forEach((t) => { const R = rectAt(q, t, ox, oy); if (!R) return;
            if (R[0] < 24 || R[2] > 1896 || R[1] < 24) s += 4000;
            ZONES.forEach((Z) => { s += cover(R, Z); });
            placed.forEach((o) => { if (t < o.t0 || t > o.t1) return; const B = rectAt(o, t); if (B) s += 2 * cover(R, B); }); });
          if (s < bestS) { bestS = s; best = [ox, oy]; } });
        q.ox = best[0]; q.oy = best[1]; placed.push(q); });
      // one plate for each name (its box 240 wide, the name centred in it), gliding to its next place between its windows
      const byKey = new Map(); REQ.forEach((q) => { if (!byKey.has(q.key)) byKey.set(q.key, []); byKey.get(q.key).push(q); });
      byKey.forEach((segs) => { segs.sort((a, b) => a.t0 - b.t0); const s0 = segs[0], P = NP3(s0.i);
        label3d("studio", plated(NODES[s0.i].name, "plate"), { x: P[0], y: P[1], z: P[2], dx: s0.ox - s0.w / 2 - 3, dy: s0.oy - s0.h / 2 }, s0.t0, segs[segs.length - 1].t1,
          { cls: "netnm plate nw" + (s0.i === IDN ? " idn" : "") + (s0.cls ? " " + s0.cls : ""), w: s0.w + 6 });
        const A = D3.anchors[D3.anchors.length - 1];
        for (let k = 1; k < segs.length; k++) tl.to(A, { dx: segs[k].ox - s0.w / 2 - 3, dy: segs[k].oy - segs[k].h / 2, duration: 0.8, ease: "sine.inOut" }, segs[k].t0 - 0.4); }); };

    // ── the lead: from today.6's rest the camera rises along the lane to China; the real Earth of today.5, with its lanes ──
    const tSw0 = c0 + 1.5, LON1 = 101, LAT1 = 15, DIST1 = 4.6, A0 = LON1 + 90;
    chapKick("graph", g1 + 1.6);
    camU(c0 + 0.05, tSw0 - c0, { tx: 0, ty: 0.8, tz: 9, dist: 50, el: 87, az: 0 }, "power2.in");
    veilLight(tSw0, { k: 0.8, in: 0.3, out: 0.5 });
    tl.set(U, { on: 0 }, tSw0); tl.set(QS, { lane: 0 }, tSw0);
    tl.set(GS, { lanes: 1, buy: 1, year: F("year"), deck: 0, rise: 0, nodes: 0, lift: 0, morph: 0, threads: 0, dim: 0, drop: 0, stars: 1, earth: 1 }, tSw0);
    tl.set(SP, { on: 1, rot: 0, chase: 0, lookR: 0, shiftX: 0, shiftY: 0, fov: 30, sunLon: 112, sunLat: 6, clouds: 0.4, camLon: D.home[0], camLat: D.home[1], camDist: 1.25 }, tSw0);
    space(tSw0 + 0.05, g1 - tSw0 + 0.6, { camLon: 114, camLat: 10, camDist: 2.6 }, "power2.out");
    // ── graph.1: on "network" the lanes lift off as threads and the economies' lights rise; the Earth dims and falls away; the lights
    //    drift to the layout's places and stop: the only time a point moves ──
    const tNet = wx("graph.1", "network:", -0.1), tEv = wx("graph.1", "every", -0.2, 1), tWh = wx("graph.1", "Where", -0.2), tAb = wx("graph.1", "About", -0.1), tChi = wx("graph.1", "China.", -0.3);
    tl.to(GS, { rise: 1, duration: 1.4, ease: "power1.in" }, tNet);
    tl.to(GS, { nodes: 1, duration: 0.9 }, tNet + 0.1); tl.to(GS, { lift: 1, duration: 1.6, ease: "power2.out" }, tNet + 0.1);
    tl.to(GS, { dim: 1, stars: 0, duration: 1.4, ease: "sine.inOut" }, tNet + 0.9);
    tl.to(GS, { drop: 4.5, duration: 2.2, ease: "power2.in" }, tNet + 1.4);
    tl.to(GS, { morph: 1, duration: 3.4, ease: "sine.inOut" }, tNet + 1.1);
    tl.to(GS, { threads: 1, duration: 2.2, ease: "sine.inOut" }, tNet + 1.9);
    tl.to(GS, { bloomK: 0.26, bloomT: 0.97, duration: 2.4, ease: "sine.inOut" }, tNet + 1.0);      // (the space world's bloom at the network's by the hand-over)
    tl.set(GS, { earth: 0 }, tNet + 3.7);
    const tSW = tNet + 4.7;                                // the hand-over to the studio: the same view
    space(tNet + 0.5, tSW - tNet - 0.5, { camLon: LON1, camLat: LAT1, camDist: DIST1 }, "sine.inOut");
    tl.set(SP, { on: 0 }, tSW); tl.set(GS, { nodes: 0 }, tSW + 0.05);
    CAM0 = { tx: 0, ty: NETY, tz: 0, az: A0, el: LAT1, dist: DIST1, shiftX: 0, shiftY: 0 };
    tl.set(U, Object.assign({ on: 1, fov: 30 }, CAM0), tSW);
    tl.set(NS, { show: 1, year: 2024, threads: 1, threadK: 1, all: 1, nodes: 1, idn: 1 }, tSW);
    tl.set(QS, { show: 0 }, tSW); tl.set([SKY, SEA], { on: 0 }, tSW); tl.set(GS, { bloomK: 0.62, bloomT: 0.9 }, tSW + 0.3);
    // (closer: the nearest 72 percent of the points held in the frame right of the words, the far ones free to leave it)
    camN(tSW + 0.05, g2 - tSW + 0.2, fitCam(NODES.map((_, i) => i), A0 + 16, 16, [620, 40, 1880, 870], Y1, 0.6), "sine.inOut");
    netTag("Network", "each point an economy, each thread the trade between two", tEv, tWh - 0.3, { w: 560 });
    netTag("The " + F("net_shown") + " largest trading economies", "of more than " + F("econ_floor100") + " · placed by who trades with whom, not by the map<em>threads: trade in " + F("net_links_window").replace("-", "–") + "</em>", tWh, g2 - 0.4, { w: 640 });
    tl.to(NS, { vflash: 0.75, duration: 0.9, ease: "sine.inOut" }, tAb + 0.6); tl.to(NS, { vflash: 0, duration: 1.4, ease: "sine.inOut" }, tChi + 0.9);
    // (the half that speaks of the 1990s is the rank's; the group is the last window's: each with its own label as it is said)
    netTag("", "by rank: <b>about " + ord(F("rank_w0_round")) + "</b> in the 1990s, then <b>about " + ord(F("rank_w1_round")) + "</b>", tAb, g2 - 0.2, { w: 480, y: 420, t28: 1 });
    { const P = NP3(CHN); fixAt(CHN, tAb + 0.5, g2 - 0.1, 150, 62, 250, 44);
      label3d("studio", plated("the group in " + F("grp_w1_from") + "–" + F("grp_w1_to"), "plate"), { x: P[0], y: P[1], z: P[2], dx: 24, dy: 40 }, wx("graph.1", "group", -0.2), g2 - 0.1, { cls: "netnm plate nw violet t28", w: 320 }); }
    // names: Indonesia and China, which the line names, and, quieter, the three highest-ranked others of the last year
    const r24 = NODES.map((n, i) => [n.xr[Y1 - Y0], i]).filter(([r, i]) => r != null && i !== IDN && i !== CHN).sort((a, b) => a[0] - b[0]).slice(0, 3).map(([, i]) => i);
    nm(CHN, [[tSW + 0.4, g2 + 0.2, Y1]], { pri: 1 });
    r24.forEach((i, k) => nm(i, [[tSW + 0.5, g2 + 0.2, Y1]], { cls: "dim", pri: 3 + k / 10 }));
    credit(tNet + 0.4, tQ, "CEPII, BACI · " + Y0 + "–" + Y1);

    // ── graph.2: the counter, large and low in the frame, spins back to 1995; the points take their 1995 sizes and the threads fall to
    //    a faint trace. Then the years run forward with the voice while the camera flies through the middle, between the largest
    //    points, and ends beside Indonesia; its rank rides beside it. "24th": a glass ring at its 1995-1997 size; "25th": its point
    //    at its 2022-2024 size inside it. Then the buyers of at least US$10 million, and the rank by export value ──
    const tPR = wx("graph.2", "PageRank", -0.3), tOf = wx("graph.2", "Of", -0.1), t24 = wx("graph.2", "24th", -0.1), t25 = wx("graph.2", "25th", -0.1), tR2 = end("graph.2", -0.5);
    const tR1 = t25 - 0.2;
    tl.to(NS, { year: Y0, duration: 1.4, ease: "power2.inOut" }, g2 + 0.1); tl.to(NS, { threadK: 0.15, duration: 0.9 }, g2 + 0.1);
    tl.to(NS, { year: 2023, duration: tR1 - tOf, ease: "none" }, tOf); tl.to(NS, { year: Y1, duration: tR2 - tR1, ease: "none" }, tR1);
    tl.to(NS, { threadK: 1, duration: tR2 - tOf, ease: "none" }, tOf);
    const timeOf = (y) => (y <= Y0 ? tOf : y <= 2023 ? tOf + ((y - Y0) / (2023 - Y0)) * (tR1 - tOf) : tR1 + ((y - 2023) / (Y1 - 2023)) * (tR2 - tR1));
    // the counter: 2024 spinning back to 1995, then running to 2024; then the windows of the groups
    const yrb = box(scene(g2 - 0.1, tQ + 0.3, "cut"), "datestamp yr-big netyr", "<small>Year</small>", LX, 616, 420); on(yrb, g2, tQ - 0.1);
    const yrk = el("div", "tk", yrb), back = [], backT = [];
    for (let y = Y1; y >= Y0; y--) { back.push(y); backT.push(g2 + 0.1 + ((Y1 - y) / (Y1 - Y0)) * 1.4); }
    const fwd = [], fwdT = []; for (let y = Y0 + 1; y <= Y1; y++) { fwd.push(y); fwdT.push(timeOf(y - 0.5)); }
    const W0 = F("grp_w0_from") + "–" + F("grp_w0_to"), W1 = F("grp_w1_from") + "–" + F("grp_w1_to");
    const tIn22 = wx("graph.4", "In", -0.1, 2);
    steps(yrk, back.concat(fwd, [W0, W1]), backT.concat(fwdT, [g3 + 0.2, tIn22]), tQ + 0.3);
    netTag("PageRank", "higher when large, well-connected economies buy from you", tPR, tOf - 0.3, { w: 560 });
    // the flight: up a little as the counter spins back, then through the middle, between the largest points, to Indonesia
    const C3 = NP3(CHN), US3 = NP3(IX.USA), DE3 = NP3(IX.DEU), JP3 = NP3(IX.JPN), ID3 = NP3(IDN);
    const mid3 = [(C3[0] + US3[0] + DE3[0] + JP3[0]) / 4, (C3[1] + US3[1] + DE3[1] + JP3[1]) / 4, (C3[2] + US3[2] + DE3[2] + JP3[2]) / 4];
    camN(g2 + 0.1, tOf - g2 - 0.1, { tx: 0, ty: NETY, tz: 0, az: A0 + 26, el: 22, dist: 4.4, shiftX: 0.08, shiftY: 0 }, "sine.inOut");
    camN(tOf, (t24 - tOf) * 0.55, { tx: mid3[0], ty: mid3[1], tz: mid3[2], dist: 1.9, az: A0 + 70, el: 12, shiftX: 0, shiftY: 0 }, "sine.inOut");
    camN(tOf + (t24 - tOf) * 0.55, t25 - tOf - (t24 - tOf) * 0.55, { tx: ID3[0], ty: ID3[1], tz: ID3[2], dist: 0.95, az: A0 + 118, el: 9 }, "sine.inOut");
    camN(t25, tR2 - t25 + 0.6, { dist: 1.05, az: A0 + 128, el: 10 }, "sine.inOut");
    // names: the ten highest-ranked of each year, quiet, as the years run (the higher the rank, the earlier each is placed)
    NODES.forEach((n, i) => { if (i === IDN) return; let a = null;
      for (let y = Y0; y <= Y1 + 1; y++) { const r = y <= Y1 ? n.xr[y - Y0] : null, inTop = r != null && r <= 10;
        if (inTop && a == null) a = y;
        if (!inTop && a != null) { const t0 = Math.max(tOf, timeOf(a - 0.5)), t1 = Math.min(tR2 + 0.4, timeOf(y - 0.5)), bestR = Math.min(...n.xr.slice(a - Y0, y - Y0).filter((v) => v != null));
          nm(i, [[t0, t1, Math.min(y - 1, Y1)]], { cls: "dim", pri: 4 + bestR / 100 }); a = null; } } });
    // Indonesia's rank, riding beside it with the year
    const rp = label3d("studio", "<small>rank</small>", { x: ID3[0], y: ID3[1], z: ID3[2], dx: 30, dy: 16 }, tOf, t24 + 0.1, { cls: "rankpl", w: 130 });      // (until the first held plate: never three ranks at once)
    fixAt(IDN, tOf, t24 + 0.1, 95, 42, 86, 54);
    const rkk = el("div", "rk", rp), rv = [], rt = []; for (let y = Y0; y <= Y1; y++) { if (y > Y0 && timeOf(y - 0.5) > t24) break; rv.push(ord(RANK[String(y)])); rt.push(y === Y0 ? tOf : timeOf(y - 0.5)); }
    steps(rkk, rv, rt, t24 + 0.6);
    // the rays: one for each economy that bought at least US$10 million from Indonesia that year
    tl.to(NS, { rays: 1, duration: 0.6 }, tOf + 0.2); tl.to(NS, { rayYear: Y0, duration: 0.01 }, tOf - 0.05);
    tl.to(NS, { rayYear: 2023, duration: tR1 - tOf, ease: "none" }, tOf); tl.to(NS, { rayYear: Y1, duration: tR2 - tR1, ease: "none" }, tR1);
    tl.to(NS, { rays: 0, duration: 0.6 }, g3 - 0.2);
    netTag("Buyers of at least US$10 million a year", Math.round(F("partners10m_w0")) + " → " + Math.round(F("partners10m_w1")) + " <em>in each year's dollars; one short ray each</em>", tOf + 0.5, t24 - 0.3, { w: 560, t28: 1 });
    // the glass ring and the two held plates (left of Indonesia's point)
    tl.set(NS, { ringYear: (F("rank_w0_from") + F("rank_w0_to")) / 2 }, g2);
    tl.to(NS, { ring: 1, duration: 0.6 }, t24); tl.to(NS, { ring: 0, duration: 0.5 }, g3 + 0.2);
    const held = (txt, sub, t0, t1, dy) => { fixAt(IDN, t0, t1, -118, dy + 32, 156, 64);
      return label3d("studio", plated("<b>" + txt + "</b><small>" + sub + "</small>", "plate"), { x: ID3[0], y: ID3[1], z: ID3[2], dx: -212, dy }, t0, t1, { cls: "heldpl plate nw", w: 170 }); };
    held("about " + ord(F("rank_w0_round")), F("rank_w0_from") + "–" + F("rank_w0_to"), t24 + 0.2, g3 + 0.2, -86);
    held("about " + ord(F("rank_w1_round")), F("rank_w1_from") + "–" + F("rank_w1_to"), t25 + 0.2, g3 + 0.2, -16);

    // ── graph.3: the camera rises out of the network into a slow circle; the counter reads the first window; colour washes through the
    //    points one group after another, a soft glow of the group's colour round each member; threads inside a group brighten,
    //    between groups dim ──
    const tTG = wx("graph.3", "trading", -0.2), tThey = wx("graph.3", "They", -0.2), tSug = wxEnd("graph.3", "suggest.");
    tl.to(NS, { year: (F("grp_w0_from") + F("grp_w0_to")) / 2, duration: 1.5, ease: "sine.inOut" }, g3);
    camN(g3 - 0.3, 2.0, { tx: 0, ty: NETY, tz: 0, dist: 4.1, az: A0 + 150, el: 24, shiftX: 0.1 }, "power2.inOut");
    camN(g3 + 1.7, g4 - g3 - 1.5, { az: A0 + 138, el: 30, dist: 3.9 }, "sine.inOut");     // (toward graph.4's view: from above Indonesia's fan of partners)
    tl.to(NS, { wash: 4, duration: tSug - tTG + 0.4, ease: "none" }, tTG);
    tl.to(NS, { glow: 1, duration: 1.2 }, tTG + 0.2); tl.to(NS, { inter: 1, duration: 1.6 }, tTG + 0.6);
    netTag("Trading group", "economies that trade more with each other than their size alone would suggest", tTG, tThey - 0.3, { w: 600 });
    netTag("", "not a bloc, an agreement or a policy", tThey, g4 - 0.3, { w: 620, t28: 1 });
    const notBloc = (t, t1) => tag(scene(t, t1 + 0.4, "cut"), "", "not a bloc, an agreement or a policy", LX, 744, t, t1, { cls: "net t28", w: 620 });
    // names: those DIRECTION.md names for each group, in the group's colour as it takes it (gone before the camera comes down)
    const named = { rose: ["DEU", "GBR", "FRA"], violet: ["JPN", "CHN", "KOR"], sky: ["USA", "CAN", "MEX"], sand: ["ZAF"] };
    Object.entries(named).forEach(([c, isos]) => { const tw = tTG + WASH[c] * ((tSug - tTG + 0.4) / 4);
      isos.forEach((iso) => nm(IX[iso], [[tw + 0.2, g4 - 0.2, 2001]], { cls: c, pri: iso === "CHN" ? 1 : 2 })); });

    // ── graph.4: the camera comes down to Indonesia's group, its partners held in the frame right of the words; its five largest
    //    threads inside the group, each as wide as its share of Indonesia's trade (Japan the widest) and lit above the rest; on "In
    //    2022 to 2024" the counter turns, the points take their sizes and colours for those years at one even pace, the violet group
    //    gathers its new members, and the threads change: Japan thins, China becomes the widest. The group's three largest are named ──
    const tJp = wx("graph.4", "Japan.", -0.2), tCn = wx("graph.4", "China,", -0.2);
    const P0 = F("partners_in_w0").map((p) => IX[p.iso3]).filter((i) => i != null), P1 = F("partners_in_w1").map((p) => IX[p.iso3]).filter((i) => i != null);
    const G3 = F("grp_w1_three").map(byName), G4 = [IDN].concat(P0, P1, G3).filter((i, k, a) => a.indexOf(i) === k);
    const BOX4 = [860, 150, 1800, 790];
    // (from above the fan of Indonesia's partners: in the page's layout they all lie on one side of it, Japan and China close
    //  together; from here Japan's thread runs down to the right and China's down to the left, each with its share on it)
    camN(g4 - 0.4, 1.8, fitCam(G4, A0 + 140, 46, BOX4, 2001), "power2.inOut");
    camN(g4 + 1.5, g5 - g4 - 1.9, fitCam(G4, A0 + 134, 50, BOX4, 2023), "sine.inOut");
    // each of the two threads named, with its share of Indonesia's trade, on the thread (Japan's on its right, China's on its
    // left): the number runs from the first window's share to the second's together with the widths, over the same 1.8 s
    // (shareWin's tween, linear), a figure every 0.1 s
    { const sh = (iso, w) => (F(w ? "partners_in_w1" : "partners_in_w0").find((p) => p.iso3 === iso) || { share: null }).share;
      const nameOf = (iso) => F("partners_in_w1").concat(F("partners_in_w0")).find((p) => p.iso3 === iso).name;
      [["JPN", 1], ["CHN", -1]].forEach(([iso, side]) => { const B = NP3(IX[iso]), M = [lerp(ID3[0], B[0], 0.56), lerp(ID3[1], B[1], 0.56), lerp(ID3[2], B[2], 0.56)];
        const s0 = sh(iso, 0), s1 = sh(iso, 1), w = 210, vals = [], times = [];
        vals.push(p1(s0) + "%", p1(s1) + "%"); times.push(g4 + 0.9, tIn22);      // (in one step with the year: no value between the windows)
        const e = label3d("studio", plated('<span class="snm">' + nameOf(iso) + '</span> <span class="sv"></span>', "plate"), { x: M[0], y: M[1], z: M[2], dx: side > 0 ? 18 : -18 - w, dy: -14 }, g4 + 0.9, g5 - 0.3, { cls: "sharepl plate nw t28" + (side > 0 ? "" : " rt"), w });
        steps(e.querySelector(".sv"), vals, times, g5 - 0.3);
        fixP(M, g4 + 0.9, g5 - 0.3, side > 0 ? 18 + w / 2 : -18 - w / 2, 0, w, 30); }); }
    tl.to(NS, { share: 1, duration: 0.9 }, g4 + 0.3); tl.to(NS, { dimOthers: 0.72, glowK: 0.55, duration: 0.9 }, g4 + 0.3);
    const pct = (v) => p1(v) + "%";
    netTag("Japan", pct(F("japan_w0_pct")) + " of Indonesia’s trade, both ways <em>" + W0 + "</em>", tJp, tIn22 - 0.2, { w: 520 });
    tl.to(NS, { year: (F("grp_w1_from") + F("grp_w1_to")) / 2, win: 1, shareWin: 1, duration: 1.8, ease: "none" }, tIn22);
    netTag(F("grp_w1_three").join(" · "), "the group’s three largest", tCn, g5 + 0.4, { w: 520 });
    netTag("China", pct(F("partner1_w1_pct")) + " of Indonesia’s trade, both ways <em>" + W1 + "</em>", tCn + 0.4, g5 + 0.4, { w: 520, y: 262 });
    notBloc(g4, g5 + 0.4);
    // names: the first window's five partners; the second's; the group's three largest from "China" (one plate for a name in both)
    G4.filter((i) => i !== IDN && i !== CHN && i !== IX.JPN).forEach((i) => { const in0 = P0.includes(i), in1 = P1.includes(i) || G3.includes(i);
      const t0 = in0 ? g4 + 0.6 : P1.includes(i) ? tIn22 + 1.0 : tCn + 0.2, t1 = in1 ? g5 - 0.3 : tIn22 + 1.0;
      nm(i, [[t0, t1, in1 ? 2023 : 2001]], { pri: i === CHN ? 1 : G3.includes(i) ? 2 : 3 }); });

    // ── graph.5: the camera drops to Indonesia's point until it fills a third of the frame: inside its light the quay in miniature, the
    //    furnace glowing; a hundred pulses of nickel run out along its threads, 72 down the one to China, and the camera rides with them.
    //    On "Where that nickel goes next" they sink into China's point, and nothing leaves it: the records cannot follow ──
    const tCar = wx("graph.5", "carries", -0.2), t72 = wx("graph.5", "percent", -0.6, 1), tWhr = wx("graph.5", "Where", -0.2), tTr = wx("graph.5", "trade", -0.2);
    camN(g5 - 0.6, 1.4, { tx: ID3[0], ty: ID3[1], tz: ID3[2], dist: 0.34, az: A0 + 170, el: 8, shiftX: 0, shiftY: 0 }, "power2.inOut");
    tl.to(NS, { mini: 1, duration: 0.8 }, g5 - 0.3); tl.to(NS, { share: 0, dimOthers: 0.78, dimIdn: 0.85, glowK: 0.3, duration: 0.6 }, g5 - 0.3);
    tl.to(NS, { nkK: 1, duration: 0.2 }, tCar); tl.fromTo(NS, { nk: 0 }, { nk: 13, duration: 13, ease: "none", immediateRender: false }, tCar);
    const MIDIC = [(ID3[0] + C3[0]) / 2, (ID3[1] + C3[1]) / 2, (ID3[2] + C3[2]) / 2];      // (between Indonesia and China: both in the frame)
    camN(t72 - 0.2, 2.6, { tx: MIDIC[0], ty: MIDIC[1], tz: MIDIC[2], dist: 1.45, az: A0 + 150, el: 10 }, "sine.inOut");
    camN(t72 + 2.4, tWhr - t72 - 2.2, { dist: 1.75, az: A0 + 142, el: 12 }, "sine.inOut");
    tl.to(NS, { mini: 0, duration: 0.6 }, t72 + 0.6);
    tl.to(NS, { stream: 1, streamW: 1, duration: 1.0 }, tWhr - 0.4);
    netTag("Nickel ore and nickel products", F("n3_y0") + "–" + F("n3_y1") + ": <b>" + Math.round(F("n3_china")) + "% to China</b> <em>by value</em>", t72, tWhr - 0.3, { w: 560 });
    // (nothing leaves China: the records cannot follow the nickel there)
    // (round to where the gap between the two streams lies clear on the right of China, then a slow drift)
    camN(tWhr - 0.1, tTr - tWhr + 0.3, { tx: C3[0] + 0.05, ty: C3[1] - 0.05, tz: C3[2] - 0.02, dist: 2.3, az: A0 + 196, el: 24 }, "sine.inOut");
    camN(tTr + 0.25, g6 - tTr - 0.5, { az: A0 + 204, el: 25, dist: 2.35 }, "sine.inOut");
    const GAPP = [C3[0], C3[1], C3[2]];
    // (the plate stands in the clear space right of the gap, a short leader from the gap's middle to it)
    label3d("studio", leader(90, 60, 0, 14) + plated("trade records cannot follow<br>Indonesia’s nickel past here", "plate"), { x: GAPP[0], y: GAPP[1], z: GAPP[2], dx: 90, dy: 60 }, tWhr + 0.2, g6 + 0.2, { cls: "gappl left plate nw t28", w: 400 });
    fixP(GAPP, tWhr, g6 + 0.2, 90 + 200, 60 + 38, 410, 80);
    // the fan of the other buyers with no thread from Indonesia, when its pulses leave (the head's order: interleaved in proportion)
    { const links = new Set(PAIRS.map(([a, b]) => Math.min(a, b) + "-" + Math.max(a, b))), seq = [];
      F("n3_dests").forEach((d, di) => { for (let q = 0; q < d.pulses; q++) seq.push({ d, di, key: (q + 0.5) / d.pulses }); });
      seq.sort((a, b) => a.key - b.key || a.di - b.di);
      const fq = seq.map((e, q) => [e, q]).filter(([e]) => { const j = e.d.iso3 != null ? IX[e.d.iso3] : undefined; return j == null || !links.has(Math.min(IDN, j) + "-" + Math.max(IDN, j)); }).map(([, q]) => q);
      if (fq.length) { const FP = [ID3[0] + FANDIR[0] * 0.36, ID3[1] + FANDIR[1] * 0.36, ID3[2] + FANDIR[2] * 0.36], f0 = tCar + fq[0] * 0.096 - 0.2, f1 = tCar + fq[fq.length - 1] * 0.096 + 1.6;
        label3d("studio", plated("other buyers", "plate"), { x: FP[0], y: FP[1], z: FP[2], dx: -120, dy: -14 }, f0, f1, { cls: "netnm plate nw dim", w: 240 }); fixP(FP, f0, f1, 0, 0, 140, 29); } }
    // names: where the rest of the nickel goes, as the camera pulls back to ride with the stream; then the buyers of China's cells
    const ND = F("n3_dests").filter((d) => d.iso3 && d.iso3 !== "CHN" && IX[d.iso3] != null && d.pulses >= 3).map((d) => IX[d.iso3]);
    ND.forEach((i) => nm(i, [[t72 + 0.4, tWhr + 0.6, 2023]], { pri: 2 }));

    // ── graph.6, in short: the camera draws back until the whole network turns slowly in frame: Indonesia lit with its glass ring and
    //    the two rank plates; the violet shell with China the largest point in it; the warm stream on the thread to China. Nothing new
    //    enters. Then, after the second of rest, the dive along Indonesia's light into its point; the quay opens beneath, over the ore ──
    const tTh = wx("graph.6", "That", -0.2);
    inShort("graph.6", tD + 0.2);
    tl.to(NS, { nkK: 0, cellsK: 0, steel: 0, dimOthers: 0, dimIdn: 0, streamS: 0.055, glowK: 1, duration: 0.8 }, g6 - 0.2);
    tl.to(NS, { ring: 1, duration: 0.8 }, g6 + 0.6);
    camN(g6 - 0.3, 2.2, { tx: 0, ty: NETY, tz: 0, dist: 5.0, az: A0 + 200, el: 18 }, "power2.inOut");
    camN(g6 + 1.9, tD - g6 - 1.9, { az: A0 + 224, dist: 4.3, el: 20 }, "sine.inOut");
    held("about " + ord(F("rank_w0_round")), F("rank_w0_from") + "–" + F("rank_w0_to"), g6 + 0.9, tD, -86);
    held("about " + ord(F("rank_w1_round")), F("rank_w1_from") + "–" + F("rank_w1_to"), g6 + 0.9, tD, -16);
    netTag("The shape of trade", "a rank or a group describes the shape of trade · it does not say why the shape changed, and it does not judge a policy", tTh, tD - 0.1, { w: 600 });
    notBloc(g6 + 0.8, tD - 0.1);
    // Indonesia's name through the chapter (hidden while the camera is inside its light), and China's from the stream to the end
    nm(IDN, [[tSW + 0.3, g2 + 0.1, Y1], [g2 + 0.1, g3 + 0.3, Y1], [g3 + 0.3, g4 - 0.3, 2001], [g4 - 0.3, g5 - 0.5, 2023]], { pri: 0 });
    nm(IDN, [[t72 + 0.4, g6 - 0.2, 2023], [g6 - 0.2, tD + 0.3, 2023]], { pri: 0 });
    nm(CHN, [[t72 - 0.2, g6 - 0.2, 2023], [g6 - 0.2, tD + 0.3, 2023]], { pri: 1 });
    // the dive: along Indonesia's light into its point, which fills the frame; the quay opens beneath it, the camera over the ore heap
    camN(tD, tQ - tD, { tx: ID3[0], ty: ID3[1], tz: ID3[2], dist: 0.05, el: 12 }, "power2.in");
    layNames();
    tl.to(NS, { idnGlow: 1.0, duration: tQ - tD, ease: "power2.in" }, tD);
    veilLight(tQ, { cls: "warm", k: 0.92, in: 0.35, out: 0.7 });
    tl.set(NS, { show: 0, idnGlow: 0 }, tQ); tl.set(QS, { show: 1 }, tQ); tl.set([SKY, SEA], { on: 1 }, tQ);
    tl.set(U, { tx: HEAP[0], ty: 0.8, tz: HEAP[2] + 1.6, dist: 36, az: 4, el: 86, fov: 30, shiftX: 0, shiftY: 0, night: 0.6 }, tQ);
    camU(tQ + 0.05, at("ore.1", -0.2) - tQ, { dist: 14.5, az: -16, el: 34 }, "power2.out");
  }

  // ═════════════ 5 · Nickel: more nickel, or higher prices? ═════════════
  // (DIRECTION.md section 3, chapter 5.) The dive of graph.6 ends over the ore heap. ore.1: the heap under the loader, the barrier
  // raised and ready over it ("the try this study tests"); the furnace's label of hook.5 again; the plaque of the question on the
  // smelter's wall, with the page's words; the mast's five dark lamps named as the camera passes, the sealed card under them.
  // ore.2: up to the relief map, the three nickel provinces outlined and named, nothing else marked; back down to the quay: the
  // barrier drops across the loader, the loader swings from the ship to the smelter. ore.3: the smelter's two lines (pig iron and a
  // stainless coil; MHP), ferronickel and matte as they pass. ore.4: the glass column of 2017-2019 and the lit bar of 2023-2025, the
  // heap and the price tag of the glimpse named, the heap lit. ore.5: nickel mined, the same style; the bar's rise split. ore.6, in
  // short: the split bar, the loaded ship, the first lamp lit white. ore.7: the barge unloads its inputs; the camera turns to the
  // balance standing on the quay. Numbers: figures.json. Every lamp lights only where the direction says; none answers the
  // question on the plaque.
  {
    const c0 = BEG("ore"), o1 = at("ore.1"), o2 = at("ore.2"), o3 = at("ore.3"), o4 = at("ore.4"), o5 = at("ore.5"), o6 = at("ore.6"), o7 = at("ore.7"), cEnd = END("ore");
    const tQ = end("graph.6", 1.0) + 1.25;                     // (the dive's light: the quay comes back under it; see body4)
    chapKick("ore", o1 + 1.6);
    run(NK, "lrun", 0, TOTAL);
    // (the quay as the nickel chapters find it, set under the dive's light: the decks plain and closed; the ore running to the ship)
    paint("L", 0, 100, { dark: 0, tone: 0.22, open: 0, cargo: CG.none }, tQ - 0.12, 0.05); paint("R", 0, 100, { dark: 0, tone: 0.22, open: 0, cargo: CG.none }, tQ - 0.12, 0.05);
    tl.set(QS.crane.L, { dx: 26 - CRX.L }, tQ - 0.1);            // (the leaving berth's crane away for the nickel chapters, under the dive's light: it crossed ore.1's camera)
    tl.to(QS.ore, { load: 1, duration: 0.05 }, tQ - 0.12); tl.to(QS, { furnace: 0.45, duration: 0.6 }, tQ);
    // (every plaque the same size in the frame, about 480 px wide, two lines of type of about 29 px: its world size follows the distance
    //  of the camera that reads it, d)
    const plaque = (lines, x, z, t0, t1, d, o) => { const w = 0.238 * d; return board(lines, Object.assign({ x, y: QT + 0.05 + w / 10.4, z, w, h: w / 5.2, depth: 0.05, tilt: 6, bg: "#0E1A24", fg: "#DCE6EF" }, o || {}), t0, t1); };

    // ── ore.1: the barrier raised over the loader; the furnace's word; the question's plaque; the mast's five lamps, named ──
    // (the heap's and the furnace's words go as the camera leaves them for the mast)
    lab3("<small>the step this study tests</small><b>ore into metal</b>", HEAP[0] + 0.85, QT + 1.75, HEAP[2] + 2.5, c0 + 0.8, o1 - 0.7, "up plate nw t28", { w: 340, dy: -10 });
    lab3("<b>hilirisasi</b>processing at home before export", FURN[0] + 0.1, QT + 2.55, FURN[2] + 0.2, o1 - 0.6, o1 + 1.5, "big2 plate nw t28", { w: 520, dx: -260, dy: -70 });
    // (the question's plaque high on the smelter's wall, over the kiln that stands in front of it)
    { const q = F("page_wtw"), k = q.lastIndexOf(" ", Math.ceil(q.length * 0.62));       // (the question only, on two lines, turned to the camera)
      plaque([q.slice(0, k), q.slice(k + 1)], SMELT[0] - 0.2, SMELT[2] + 2.25, o1 - 0.7, o1 + 1.9, 19, { y: QT + 1.6, rot: -30, tilt: 0 }); }
    // (from the south-west, the parked crane of the leaving berth out of the picture; then up over the cranes and down to the mast
    //  from the south-east, all five lamps and the card in the frame)
    tl.to(QS, { clock: 0, duration: 0.5 }, c0 + 0.4);             // (the clock tower's face dark until a year is read on it again)
    camU(o1 - 1.2, 2.2, { tx: -7.6, ty: 1.5, tz: -8.8, dist: 14, az: -30, el: 19, shiftX: 0, shiftY: 0 }, "sine.inOut");
    camU(o1 + 1.6, 0.65, { tx: -3.2, ty: 3.4, tz: -3.2, dist: 13, az: 0, el: 30 }, "power1.in");
    camU(o1 + 2.25, 0.75, { tx: -0.2, ty: 3.75, tz: -0.7, dist: 11.6, az: 16, el: 4 }, "power2.out"); camU(o1 + 3.0, o2 - o1 - 3.5, { tx: -0.1, dist: 11.2, az: 13 }, "sine.inOut");      // (the whole mast in the frame before a lamp is named)
    ["more nickel or higher prices", "after imported inputs", "batteries", "jobs", "profits"].forEach((nm, i) =>
      lab3(nm, ...LAMPP(i), o1 + 2.8 + i * 0.2, o2 - 0.1, "lampnm plate nw t28", { w: 440, dx: 56, dy: -20 }));
    tl.to(NK, { seal: 1, duration: 0.5, ease: "back.out(1.4)" }, o1 + 3.7);
    lab3("<b>five questions</b>set before any figure was computed", MAST[0], QT + 1.62, MAST[2] + 0.62, o1 + 3.9, o2 - 0.1, "lampnm plate nw t28", { w: 520, dx: 36, dy: -30 });

    // ── ore.2: the rule
    //    (stage C: no map; the barrier drops across the loader; the loader swings from the ship to the smelter) ──
    // (no map here: gain.3 shows the provinces; the rule's own steps stand on one plate while the barrier drops across the loader)
    camU(o2 - 0.5, 1.9, { tx: HEAP[0] + 0.85, ty: 1.2, tz: HEAP[2] + 3.2, dist: 11.5, az: -16, el: 16, shiftX: 0.08, shiftY: 0 }, "power2.inOut");
    camU(o2 + 1.4, wx("ore.2", "goes", -0.5) - o2 - 1.5, { dist: 10.2, az: -27, el: 18 }, "sine.inOut");
    tl.set(QS.crane.R, { dx: CREAST - CRX.R, carry: 0 }, o2 + 1.5);      // (the arriving berth's crane to the quay's east end, out of sight)
    tl.set(PQ.poles, { 0: 0, 1: 0 }, o2 - 0.1); tl.set(PQ.poles, { 0: 1, 1: 1 }, o3 + 0.5);      // (the floodlight poles out: one crossed the plate)
    { const tOff = wx("ore.2", "goes", -0.1), b = tag(scene(o2, o3, "cut"), "Nickel ore exports", "", LX, 150, o2 + 0.5, tOff, { cls: "plate t28", w: 560 });
      [["banned " + F("ore_ban1_month"), o2 + 0.8], ["low-grade ore allowed out from " + F("ore_eased_year"), o2 + 1.4], ["banned again " + F("ore_ban_month"), wx("ore.2", "January", -0.1)]].forEach(([tx, t]) => on(el("div", "ruleln", b, tx), t, null, { y: 6, in: 0.3 })); }
    const tBan = wx("ore.2", "ban.", -0.15);
    tl.to(QS.ore, { barrier: 1, duration: 0.5, ease: "power2.in" }, tBan);
    lab3("<small>" + F("ore_ban_month") + "</small><b>nickel ore exports stop</b>", HEAP[0] + 0.85, QT + 1.75, HEAP[2] + 2.5, tBan - 0.3, wx("ore.2", "goes", 0.1), "up plate nw t28", { w: 360, dy: -10 });   // (gone as the camera turns)
    tag(scene(tBan - 0.1, o3, "cut"), "The ore ban", F("ore_ban_rule"), LX, 150, wx("ore.2", "goes", 0.3), o3 - 0.4, { w: 560, cls: "t28" });
    const tGo = wx("ore.2", "goes", -0.25);
    tl.to(NK, { swing: 1, duration: 2.3, ease: "sine.inOut" }, tGo);
    tl.to(QS, { furnace: 0.6, duration: 1.2 }, tGo + 1.6);
    camU(tGo - 0.2, 2.6, { tx: -7.6, ty: 1.6, tz: -7.8, dist: 13.5, az: -20, el: 27 }, "sine.inOut");     // (west of the parked crane's legs)
    camU(tGo + 2.6, o3 - tGo - 3.4, { tx: -6.2, dist: 12.8, az: -26, el: 25 }, "sine.inOut");
    lab3("<small>smelter</small><b>a plant that turns ore into metal</b>", SMELT[0] - 0.4, QT + 2.5, SMELT[2] + 0.4, wx("ore.2", "plants", -0.2), o3 + 0.3, "up plate", { w: 330, dy: 0 });

    // ── ore.3: the smelter's two lines, the camera moving down them: line 1, ore into the furnace, grey ingots of pig iron out, a coil
    //    of stainless steel rolling off its end; line 2, ore into the pressure tank of acid, drums of paste out. Ferronickel and matte
    //    named as they pass on line 1 ──
    tl.to(NK, { lines: 1, duration: 1.0, ease: "power2.out" }, o3 - 1.0); tl.to(NK, { fsm: 1, duration: 0.8 }, o3 - 1.2);
    camU(o3 - 0.9, 0.85, { tx: -3.0, ty: 1.2, tz: -10.0, dist: 8.0, az: -8, el: 22, shiftX: 0, shiftY: 0 }, "power1.in");      // (inland of the mast: straight across, the camera went through it)
    camU(o3 - 0.05, 0.95, { tx: 0.4, ty: 0.9, tz: -10.8, dist: 7.6, az: 20, el: 22 }, "power1.out");   // (both lines; the furnace at the
    camU(o3 + 1.0, o4 - o3 - 1.8, { tx: 1.0, dist: 8.4, az: -6, el: 25 }, "sine.inOut");                                      //  left edge, its glow small)
    lab3("<small>nickel pig iron (NPI)</small><b>iron and nickel, for stainless steel</b>", 0.7, QT + 0.3, L1Z + 0.4, wx("ore.3", "nickel", -0.1, 1), o4 - 0.5, "plate nw t28", { w: 540, dy: 0 });
    const tSt = wx("ore.3", "stainless", -0.25);
    tl.to(NK, { coil: 1, duration: 1.4, ease: "power1.out" }, tSt);
    lab3("stainless steel", LX1 + 0.92, QT + 0.62, L1Z, tSt + 1.0, o4 - 0.5, "nm plate nw t28", { w: 220, dy: -8 });
    lab3("<small>MHP</small><b>nickel paste for electric-car batteries</b>", 1.2, QT + 1.15, L2Z, wx("ore.3", "MHP,", -0.1), o4 - 0.5, "up plate nw t28", { w: 580, dy: -14 });
    // (ferronickel and matte ride line 1 with their names: each name's anchor goes along with its piece)
    const rider = (key, name, t0, d) => { tl.fromTo(NK, { [key]: 0 }, { [key]: 1, duration: d, ease: "none", immediateRender: false }, t0); tl.set(NK, { [key]: -1 }, t0 + d + 0.05);
      lab3(name, LX0 + 0.3, QT + 0.78, L1Z, t0 + 0.2, t0 + d - 0.1, "nm plate nw", { w: 140, dy: -10 }); const A = D3.anchors[D3.anchors.length - 1];
      tl.fromTo(A, { x: LX0 + 0.3 }, { x: LX1 - 0.2, duration: d, ease: "none", immediateRender: false }, t0); };
    rider("fn", "ferronickel", wx("ore.3", "low-grade", -0.3), 4.2);
    rider("mt", "matte", wx("ore.3", "nickel", -0.4, 2), 2.9);
    tl.to(QS, { furnace: 0.3, duration: 0.8 }, o3 - 1.0);             // (close by, a lower glow: the furnace walls and the tank not blown out)

    // ── ore.4: the glass column of 2017-2019 and, beside it, the lit bar of 2023-2025, five and a half times its height; at the bar's
    //    foot the heap and the price tag of the glimpse, now named; on "Mostly more nickel" the heap lights ──
    const H1 = HB0 * F("nickel_x_ratio"), W0 = F("x4a_w0_from") + "–" + F("x4a_w0_to"), W1 = F("x4a_w1_from") + "–" + F("x4a_w1_to");
    camU(o4 - 0.8, 1.8, { tx: -9.4, ty: 2.5, tz: -5.4, dist: 13.1, az: -28, el: 12, shiftX: 0, shiftY: 0 }, "power2.inOut");   // (from the south-west:
    camU(o4 + 1.2, o5 - o4 - 1.7, { az: -22, dist: 12.8, el: 11 }, "sine.inOut");                                        //  the clock tower and the crane out of the line of sight)
    tl.to(NK, { gcol: 1, duration: 0.8, ease: "power2.out" }, o4 + 0.1);
    lab3("<small>" + W0 + " · in each year’s dollars</small><b>US$" + p1(F("x4a_v0") / 1e9) + " billion a year</b>", GC[0] - 0.5, QT + HB0 + 0.3, GC[2], o4 + 0.5, wx("ore.5", "78", -0.4), "up plate nw t28", { w: 400, dy: -10 });
    const tE = wx("ore.4", "earned", -0.1), tSplit = wx("ore.5", "78", -0.25);
    const eb = addU({ kind: "bars", x: EB[0], y: QT, z: EB[2], bars: [{ x: 0, z: 0, w: 0.82, d: 0.82, h: H1, style: "rkCoral", grow: 0 }] }, o4, tSplit + 0.05);
    tl.to(eb.bars[0], { grow: 1, duration: 1.6, ease: "power2.out" }, tE);
    lab3("<small>" + W1 + " · in each year’s dollars</small><b>US$" + p1(F("x4a_v1") / 1e9) + " billion a year</b>", EB[0], QT + H1 + 0.3, EB[2], wx("ore.4", "2023", -0.1), wx("ore.5", "78", -0.4), "warm up plate nw t28", { w: 400, dy: -10 });
    if (F("chain72_share_pct") <= 50) throw new Error("less than half of the chain is in chapter 72: the plate must go");
    tag(scene(tE, o5, "cut"), "", "most of this is counted under iron and steel, the third largest group sold", 1290, 400, tE + 2.4, o5 - 0.2, { cls: "plate t28", w: 520 });
    lab3("<b>" + p1(F("nickel_x_ratio")) + " times</b><small>in each year’s dollars</small>", EB[0] + 0.41, QT + H1 * 0.55, EB[2] + 0.41, wx("ore.4", "five", -0.05), wx("ore.5", "78", -0.4), "big2 left plate nw", { w: 300, dx: 16, dy: -26 });   // (on the bar's side)
    const tMn = wx("ore.4", "More", -0.35);
    tl.to(QS.h8, { on: 1, duration: 0.6, ease: "back.out(1.5)" }, tMn);
    lab3("more nickel", H8[0] - 0.75, QT + 0.55, H8[2] + 0.55, tMn + 0.3, wx("ore.5", "78", -0.35), "nm plate nw t28", { w: 190, dy: -6 });
    lab3("higher prices", H8[0] + 0.85, QT + 1.55, H8[2] + 0.55, wx("ore.4", "higher", -0.1), wx("ore.5", "78", -0.35), "nm plate nw t28", { w: 210, dy: -8 });
    tl.to(NK, { heapLit: 1, duration: 0.5 }, wx("ore.4", "Mostly", -0.1));
    credit(o4 + 0.4, o5 - 0.1, F("page_bps") + " · customs records");

    // ── ore.5: nickel mined, a second pair in the same style (US Geological Survey); the earnings bar's rise splits in two: the larger
    //    part "more nickel shipped", the smaller "more value for each tonne" ──
    const HM = HB0 * F("x4a_q_ratio"), RISE = H1 - HB0, S1 = RISE * F("x4a_share"), S2 = RISE - S1;
    camU(o5 - 0.6, 1.7, { tx: -8.2, ty: 2.38, tz: -5.4, dist: 14.2, az: -30, el: 11 }, "power2.inOut");
    camU(o5 + 1.2, o6 - o5 - 1.9, { az: -26, dist: 13.9 }, "sine.inOut");
    tl.to(NK, { mcol: 1, duration: 0.8, ease: "power2.out" }, o5 + 0.05);
    const mb = addU({ kind: "bars", x: MB[0], y: QT, z: MB[2], bars: [{ x: 0, z: 0, w: 0.82, d: 0.82, h: HM, style: "rkCoral", grow: 0 }] }, o5, o7 + 0.6);
    tl.to(mb.bars[0], { grow: 1, duration: 1.4, ease: "power2.out" }, o5 + 0.4);
    lab3("<small>nickel mined · US Geological Survey</small><b>" + p1(F("x4a_q_ratio")) + " times</b>", (MG[0] + MB[0]) / 2 + 0.2, QT + HM + 0.35, MB[2], o5 + 0.9, o6 - 0.4, "up plate nw t28", { w: 460, dy: -10 });
    // the split: three parts stand where the bar stood (its old height, then the rise in two), then part a little
    const part = (y, h, style) => addU({ kind: "bars", x: EB[0], y, z: EB[2], bars: [{ x: 0, z: 0, w: 0.82, d: 0.82, h, style, grow: 0 }] }, tSplit - 0.05, o7 + 0.6);
    const pB = part(QT, HB0, "rkCoral"), p1b = part(QT + HB0, S1, "rkCoral"), p2b = part(QT + HB0 + S1, S2, "rkSteel");
    tl.set(eb.bars[0], { grow: 0 }, tSplit); [pB, p1b, p2b].forEach((b) => tl.set(b.bars[0], { grow: 1 }, tSplit));
    tl.to(p1b, { y: QT + HB0 + 0.07, duration: 0.6, ease: "power2.out" }, tSplit + 0.1); tl.to(p2b, { y: QT + HB0 + S1 + 0.15, duration: 0.6, ease: "power2.out" }, tSplit + 0.1);
    // (each piece's label to the left of the bar, over no piece, a leader to the piece it names)
    const pieceLab = (html, y, t, w, dy) => lab3(leader(-(w + 120), dy, w + 2, 34) + plated(html, "plate"), EB[0] - 0.43, y, EB[2] + 0.2, t, o7 - 0.3, "t28 nw right", { w, dx: -(w + 120), dy });
    pieceLab("<small>more nickel, as mined</small><b>" + Math.round(F("x4a_share") * 100) + "%</b><small>of the growth, as rates</small>", QT + HB0 + S1 * 0.55, wx("ore.5", "percent", -0.1, 1), 310, -30);
    pieceLab("<small>more value for each tonne</small><b>world prices and more processing</b>", QT + HB0 + S1 + S2 / 2 + 0.15, wx("ore.5", "rest", -0.1), 560, -70);
    // (the split: the glimpse's heap and tag go, so the earnings pair and the mined pair stand apart; the note on the mined pair)
    { const tS = wx("ore.5", "78", -0.35); tl.to(QS.h8, { on: 0, duration: 0.4 }, tS); tl.to(NK, { heapLit: 0, duration: 0.4 }, tS); }
    lab3("counted as nickel mined,<br>not the nickel in each shipment", MB[0] + 0.45, QT + 0.35, MB[2] + 0.41, wx("ore.5", "each", -0.2), o6 - 0.3, "nm left plate nw t28", { w: 440, dx: 18, dy: -16 });
    credit(o5 + 0.2, o6 - 0.3, F("page_bps") + " · customs records · nickel mined: US Geological Survey", { x: RX, anchor: "end" }); credit(o6 + 0.4, o7 - 0.1, "BPS · US Geological Survey", { x: RX, anchor: "end" });   // (right: the plaque stands low at the left)

    // ── ore.6, in short: the split bar and the loaded ship; the first lamp lights white, not teal: "mostly more nickel". A slow circle,
    //    then a hold. (Cued to the line's start and end, not its words: the take's word times run ahead of the voice) ──
    tl.to(QS, { bloomK: 0.36, duration: 0.6 }, o6 - 0.4); tl.to(QS, { bloomK: 0.7, duration: 0.6 }, o7 - 0.4); tl.to(QS.shipL, { lights: 0.25, duration: 0.6 }, o6 - 0.4); tl.to(QS.shipL, { lights: 1, duration: 0.6 }, o7 - 0.4);
    tl.set(QS, { clk: 0 }, o6 - 0.2); tl.set(QS, { clk: 1 }, o7 + 1.4);      // (the clock tower out: it crossed the mined bar)
    inShort("ore.6", o7 - 0.2); tag(scene(o6, o7, "cut"), "", "earnings in each year’s dollars", LX, 156, o6 + 0.8, o7 - 0.2, { cls: "t28", w: 520 });
    paint("L", 0, 100, { tone: 0.75, open: 0, cargo: CG.none, dark: 0 }, o6 - 1.0, 0.9);
    camU(o6 - 0.7, 2.0, { tx: -7.6, ty: 2.6, tz: -1.0, dist: 23, az: 0, el: 14 }, "power2.inOut");     // (from the south: nothing crosses the mast)
    camU(o6 + 1.5, 4.6, { az: -3, dist: 22.6 }, "sine.inOut");
    tl.to(QS.lamps[0], { white: 1, duration: 0.6, ease: "sine.out" }, o6 + 0.9);
    lab3('<span class="w">mostly more nickel</span>', ...LAMPP(0), o6 + 1.2, o7 - 0.2, "lampans plate nw t28", { w: 296, dx: 36, dy: -20 });

    // ── ore.7: at the smelter's own jetty the blue barge unloads coal, coke, yellow sulphur and a small heap of ore from abroad:
    //    "imported inputs". The camera turns to the balance standing on the quay ──
    tl.to(QS.barge, { k: 1, duration: 2.3, ease: "power2.out" }, o7 - 1.3);
    camU(o7 - 0.8, 1.8, { tx: 1.2, ty: 0.9, tz: 0.2, dist: 4.4, az: -35, el: 24, shiftX: 0, shiftY: 0 }, "power2.inOut");    // (from the water west of the
    camU(o7 + 1.2, wx("ore.7", "So", -0.4) - o7 - 1.2, { tz: -0.4, dist: 4.4, az: -28 }, "sine.inOut");                                 //  barge: it, and the quay behind)
    tl.to(NK, { bpl: 0.08, duration: 0.6 }, o7 - 1.0);                  // (close by, the barge's own lamp low: its house not a white glare)
    const tCoal = wx("ore.7", "coal,", -0.25);
    tl.to(NK, { inputs: 1, duration: 2.4, ease: "none" }, tCoal);
    lab3("imported inputs", INP[0], QT + 1.0, INP[2], tCoal + 2.0, cEnd - 0.4, "nm plate nw t28", { w: 250, dy: -8 });
    tl.to(NK, { bal: 1, duration: 1.3, ease: "power2.out" }, o7 + 1.2);        // (the balance rises out of sight, on the east apron)
    tl.to(QS.h8, { on: 0, duration: 0.4 }, o7 + 0.4); tl.to(NK, { gcol: 0, mcol: 0, heapLit: 0, duration: 0.4 }, o7 + 0.4);
    [mb, pB, p1b, p2b].forEach((b) => tl.to(b.bars[0], { grow: 0, duration: 0.4 }, o7 + 0.2));
    const tSo = wx("ore.7", "So", -0.3);
    // (the turn: the mast at the left, the balance at the right; the arriving berth's crane parked between them. The warehouse's lit
    //  door, behind the balance, dimmed for the nickel chapters: it read as a blank card)
    tl.to(QS, { wdoor: 0, duration: 0.6 }, tSo - 0.8);
    camU(tSo, cEnd - tSo + 1.0, { tx: 6.0, ty: 3.0, tz: -3.8, dist: 24, az: 4, el: 10 }, "sine.inOut");
  }

  // ═════════════ 6 · Nickel: against the ore ═════════════
  // (DIRECTION.md section 3, chapter 6.) The balance on the quay. net.1: its pans empty, the second lamp flickers (white: no
  // colour before its answer), the camera looks up at the beam. net.2: the year 2023 (on the balance's own plate: the clock tower
  // is out of this picture); the nickel products stack on the right pan; a crane lifts off them a pallet of the barge's coal,
  // coke, sulphur and ore ("less imported inputs"); the same ore set down raw on the left pan; the beam settles toward the products.
  // net.3: the scale behind the balance, its ticks small heaps of ore; the glass marker slides to 3.3; the industry ministry's
  // plaque, one ingot and one scoop of ore with their price tags. net.4: three lit bars, one a year, measured against the ore's
  // value (the glass line at 1), the marker across all three; the balance moves through the years. net.5: the 2025 pan of ore;
  // the energy ministry's plaque; the two pairs (ore processed, nickel mined); the frosted ring closes round the 2025 bar; three
  // smelter outlines with a question mark of light. net.6: the two glass brackets, side-on. net.7, in short: the balance, the bars,
  // the marker and the brackets; the second lamp teal inside the frosted ring. No bar changes colour.
  {
    const c0 = BEG("net"), n1 = at("net.1"), n2 = at("net.2"), n3 = at("net.3"), n4 = at("net.4"), n5 = at("net.5"), n6 = at("net.6"), n7 = at("net.7"), cEnd = END("net");
    chapKick("net", n1 + 1.6);
    // (every plaque the same size in the frame as in chapter 5: its world size follows the distance d of the camera that reads it)
    const plaque = (lines, x, z, t0, t1, d, o) => { const w = 0.238 * d; return board(lines, Object.assign({ x, y: QT + 0.05 + w / 10.4, z, w, h: w / 5.2, depth: 0.05, tilt: 6, bg: "#0E1A24", fg: "#DCE6EF" }, o || {}), t0, t1); };
    const PLX = 2.3, PLZ = -4.7;                      // (the industry ministry's plaque, then the energy ministry's, west of the balance)
    const tiltOf = (r) => 0.24 * Math.log(r) / Math.log(4);       // the beam's tip: more the more the products outweigh the ore
    const YRS = F("r_years"), R = Object.fromEntries(YRS.map((y) => [y, F("r_" + y)])), ORE = Object.fromEntries(YRS.map((y) => [y, F("ore_mt_" + y)]));
    const LP = [BALC[0] - BALW, BALC[2]], RP = [BALC[0] + BALW, BALC[2]];   // the two pans, as seen from the quay
    const WIDE = { tx: 6.0, ty: 3.0, tz: -3.8, dist: 24, az: 4, el: 10, shiftX: 0, shiftY: 0 };   // the mast, the balance and the bars in one picture
    const tGone = at("gain.1") - 0.3; tl.set(NK, { p5a: 0, p5b: 0 }, tGone);                // (the bars and pairs go while the camera is on the smelter's lines, out of their sight)
    credit(n2 + 0.3, cEnd - 0.3, "BPS · ESDM, the energy ministry · US Geological Survey");      // (short: it ends left of the bars' feet)

    // ── net.1: the balance, its pans empty; the second lamp flickers; the camera looks up at the beam ──
    [0.15, 0.55, 0.8, 1.3].forEach((dt, k) => tl.to(QS.lamps[1], { white: k % 2 ? 0 : 0.55, duration: 0.12 }, n1 + dt));
    tl.to(QS.lamps[1], { white: 0, duration: 0.3 }, n1 + 1.7);
    tl.set(QS.key, { x: BALC[0] - 2.6, y: QT + 5.2, z: BALC[2] + 3.6, d: 13, k: 0 }, n1 - 0.2); tl.to(QS.key, { k: 60, duration: 1.4 }, n1 + 1.2); tl.to(QS.key, { k: 30, duration: 1.0 }, n2 + 0.4); tl.to(QS.key, { k: 0, duration: 0.8 }, n3 - 0.2);      // (one warm key on the beam and its pans)
    tag(scene(n1, n2, "cut"), "", '<span class="yesw">yes</span>, in every year tested', LX, 150, wx("net.1", "Yes,", -0.1), n2 - 0.3, { cls: "plate t28", w: 440 });
    camU(n1 + 1.9, 2.4, { tx: BALC[0], ty: 3.1, tz: BALC[2], dist: 7.6, az: 10, el: -3 }, "sine.inOut");
    camU(n1 + 4.4, n2 - n1 - 4.6, { az: -4, dist: 7.2 }, "sine.inOut");

    // ── net.2: 2023; the products on the right pan; the crane lifts off the inputs; the same ore on the left pan, raw ──
    tl.to(NK, { yp: 1, duration: 0.4, ease: "back.out(1.4)" }, n2 - 0.1);
    const yr = label3d("studio", "", { x: BALC[0], y: QT + 1.35, z: BALC[2] + 0.11, dx: -42, dy: -15 }, n2 + 0.1, cEnd, { cls: "clockyr", w: 84 });
    steps(yr, YRS, [n2 + 0.1, wx("net.4", "3.7", -0.15), wx("net.4", "2.3", -0.15)], cEnd);
    const tEx = wx("net.2", "exports", -0.3), tSub = wx("net.2", "subtract", -0.1), tSame = wx("net.2", "same", -0.3), tPr = wx("net.2", "price", -0.2);
    // (low cameras: the pans and the beam stand against the sky above the tank farm's roofs)
    camU(n2 - 0.4, 1.6, { tx: LP[0] + 0.6, ty: 2.1, tz: BALC[2], dist: 7.0, az: 10, el: -4 }, "power2.inOut");
    // (the right pan through the crane's portal, from the south: its legs frame the pan, none crosses it)
    camU(tEx - 0.6, tSub - tEx + 1.4, { tx: RP[0], ty: 2.3, dist: 9.8, az: 0, el: -3 }, "sine.inOut");
    tl.to(NK, { prodR: 1, pallet: 1, duration: 1.6, ease: "none" }, tEx);
    tl.to(NK, { tilt: 0.34, duration: 1.6, ease: "sine.inOut" }, tEx + 0.2);
    lab3("exports of nickel products", RP[0], QT + 1.95, RP[1], tEx + 0.6, tSame - 0.3, "warm up plate nw t28", { w: 420, dy: -10 });
    // the crane of the arriving berth runs along its rails from the quay's east end to the right pan, lowers onto the pallet, lifts it off
    const CRR = QS.crane.R, dxPan = RP[0] - CRX.R, panTop = (t) => BALH + 0.12 - BALW * Math.sin(t) - 1.25 + 0.3;
    tl.set(CRR, { legs: 0 }, n1 + 3.0); tl.set(CRR, { legs: 1 }, n3 + 1.5);      // (its legs away while it works, its arm alone over the pan; back out of sight)
    tl.to(CRR, { dx: dxPan, duration: 3.0, ease: "sine.inOut" }, n2 + 1.2);
    tl.to(CRR, { tz: BALC[2], duration: 1.4, ease: "sine.inOut" }, n2 + 3.4);
    tl.to(CRR, { hy: panTop(0.34), duration: 0.8, ease: "power2.inOut" }, tSub - 0.55);
    tl.set(NK, { held: 1 }, tSub + 0.3);
    tl.to(CRR, { hy: 3.3, duration: 1.3, ease: "power2.inOut" }, tSub + 0.35);
    // (then it carries the load away at once, back to the quay's east end, clear of every picture of the scale and the bars)
    tl.to(CRR, { dx: CREAST - CRX.R, duration: 2.6, ease: "sine.inOut" }, tSub + 1.75); tl.to(CRR, { tz: LANEZ, hy: 2.5, duration: 1.6, ease: "sine.inOut" }, tSub + 2.2);
    tl.to(NK, { pallet: 0, duration: 0.4 }, tSub + 3.9); tl.set(NK, { held: 0 }, tSub + 4.4);
    tl.to(NK, { tilt: 0.3, duration: 1.0, ease: "sine.inOut" }, tSub + 0.6);
    // (the label rides on the load the crane lifts off, and goes with it)
    lab3("less imported inputs", RP[0], QT + 3.3 + 0.42, RP[1], tSub + 1.3, tSub + 3.9, "up plate nw t28", { w: 320, dy: -10 });
    { const A = D3.anchors[D3.anchors.length - 1];
      tl.fromTo(A, { x: RP[0] }, { x: CREAST, duration: 2.6, ease: "sine.inOut", immediateRender: false }, tSub + 1.75);
      tl.fromTo(A, { y: QT + 3.3 + 0.42, z: RP[1] }, { y: QT + 2.5 + 0.42, z: LANEZ, duration: 1.6, ease: "sine.inOut", immediateRender: false }, tSub + 2.2); }
    camU(tSub + 1.5, tSame - tSub - 2.5, { tx: 9.6, ty: 2.5, tz: -5.0, dist: 15, az: 6, el: 4, shiftX: 0.1 }, "sine.inOut");   // (back: the crane drives off with the load)
    camU(tSame - 0.9, 2.2, { tx: LP[0] + 0.6, ty: 2.1, dist: 8.6, az: 8, el: -4 }, "sine.inOut");
    tl.to(NK, { oreL: 1, duration: 1.0, ease: "back.out(1.3)" }, tSame);
    tl.to(NK, { tilt: tiltOf(R[YRS[0]]), duration: 1.4, ease: "sine.inOut" }, tSame + 0.5);
    lab3("the same ore, sold raw, at the " + F("r_ore_window").replace("-", "–") + " export price", LP[0], QT + 1.95, LP[1], tSame + 0.7, n3 - 0.3, "up plate nw t28", { w: 760, dy: -10 });
    // (what the sum leaves out, from the sum to the chapter's end, in the sky at the top left: under the ministry's plate in net.3, under "In short" in net.7)
    { const tI2 = wx("net.3", "industry", -0.3); [[tSub + 2.4, tI2 + 0.3, 104], [tI2 + 0.3, n4 + 0.1, 286], [n4 + 0.1, n7 - 0.2, 104], [n7 - 0.2, cEnd, 158]].forEach(([t0, t1, y]) =>
        tag(scene(t0 - 0.05, t1 + 0.4, "cut"), "", "not subtracted: Indonesian coal burned by smelters; profits paid abroad", LX, y, t0, t1, { cls: "plate t28", w: 420 })); }
    tag(scene(tPr, n3, "cut"), "In constant dollars", "each year’s dollars adjusted by a World Bank price index, so the years compare", 1290, 150, wx("net.2", "before", -0.2), n3 - 0.3, { w: 560, cls: "plate t28" });
    camU(tPr, n3 - tPr - 0.3, { tx: BALC[0], ty: 2.4, dist: 9.6, az: 4, el: -3 }, "sine.inOut");

    // ── net.3: the scale; the glass marker slides to 3.3; the industry ministry's plaque, one ingot and one scoop of ore, priced ──
    tl.to(NK, { scale: 1, duration: 0.9, ease: "power2.out" }, n3 - 0.6);
    // (the glass marker slides up the scale to 3.3, its words riding with it)
    const tMk = wx("net.3", "beforehand:", -0.4);
    tl.to(NK, { mark: 1, duration: 2.0, ease: "power2.inOut" }, tMk);
    camU(n3 - 0.4, 1.8, { tx: SCALEP[0] + 0.05, ty: 2.5, tz: NBZ + 0.3, dist: 6.4, az: -6, el: 4, shiftX: 0.03 }, "power2.inOut");
    lab3("<small>the mark, set beforehand</small><b>" + p1(F("r_mark")) + " times</b>", SCALEP[0] - 0.3, QT + 0.1, NBZ, tMk + 0.1, n4 + 0.6, "right plate nw t28", { w: 340, dx: -372, dy: -30 });
    { const A = D3.anchors[D3.anchors.length - 1]; tl.fromTo(A, { y: QT + 0.1 }, { y: QT + KB * F("r_mark"), duration: 2.0, ease: "power2.inOut", immediateRender: false }, tMk); }
    tl.set(QS.shipR, { x: 60 }, n1 + 4.0); tl.set(QS.shipR, { x: 0 }, tGone);      // (the arriving ship away, behind the camera: net.3 to net.5 moved through its bridge)
    tl.to(NK, { inpOn: 0, duration: 0.4 }, n3 + 2.0); tl.to(NK, { inpOn: 1, duration: 0.4 }, n7 - 0.6);    // (the quay's heaps of inputs out of this picture)
    const tInd = wx("net.3", "industry", -0.3);
    tag(scene(tInd, n4, "cut"), "Kemenperin, the industry ministry", "its spokesman’s example, as reported by " + F("kem_outlet") + ", " + F("kem_date"), LX, 104, tInd, n4 - 0.2, { cls: "plate t28", w: 480 });
    tl.to(NK, { ingot: 1, duration: 0.7, ease: "back.out(1.4)" }, tInd + 0.5);
    camU(tInd - 0.6, 1.8, { tx: PLX + 1.5, ty: 1.0, tz: -4.4, dist: 5.6, az: 0, el: 12, shiftX: 0.06 }, "power2.inOut");
    // (one grey ingot and one scoop of ore, each with its price tag: the ore's price 1, the pig iron's 3.3 times it)
    lab3("<small>price</small><b>" + p1(F("kem_npi")) + "</b>", 3.58, QT + 0.02, -4.1, tInd + 0.9, n4 - 0.2, "nm plate nw t28", { w: 110, dx: -55, dy: 10 });
    lab3("<small>price</small><b>1</b>", 4.42, QT + 0.02, -4.1, tInd + 1.0, n4 - 0.2, "nm plate nw t28", { w: 110, dx: -55, dy: 10 });
    lab3("<small>nickel pig iron</small><b>" + p1(F("kem_npi")) + " times the ore’s price · before any cost</b>", 4.0, QT + 1.05, -4.5, wx("net.3", "nickel", -0.2), n4 - 0.2, "up plate nw t28", { w: 620, dy: -30 });
    tl.to(NK, { ingot: 0, duration: 0.5 }, n4 + 0.4);

    // ── net.4: three lit bars, one a year, against the ore's value; the glass line at 1; the marker across all three ──
    const bars4 = addU({ kind: "bars", x: 0, y: QT, z: 0, bars: YRS.map((y, k) => ({ x: NBX[k], z: NBZ, w: 0.62, d: 0.62, h: KB * R[y], style: "rkCoral", grow: 0 })) }, n4 - 0.5, tGone);
    // (the bars stand east of the balance, behind it: from the south-west the beam crosses none; the warehouse's dark wall and the sky
    //  behind them)
    camU(n4 - 0.5, 1.8, { tx: NBX[1] + 0.2, ty: 2.1, tz: NBZ + 0.4, dist: 10.9, az: -6, el: 3, shiftX: 0 }, "power2.inOut");
    camU(n4 + 1.4, n5 - n4 - 1.8, { az: -9, dist: 10.7 }, "sine.inOut");
    // (the marker named from here to the chapter's end, so "above the mark" and "below it" point at something)
    lab3(p1(F("r_mark")) + ": the mark", NBX[2] + 0.5, QT + KB * F("r_mark"), NBZ, n4 + 1.3, cEnd + 0.4, "nm left plate nw t28", { w: 200, dx: 14, dy: -8 });
    tl.to(NK, { one: 1, duration: 0.6 }, n4 + 0.2); tl.to(NK, { markW: 1, duration: 1.0, ease: "sine.inOut" }, n4 + 0.4);
    lab3("1: the ore’s own value", NBX[2] + 0.5, QT + KB, NBZ, n4 + 0.5, n5 + 0.4, "nm left plate nw t28", { w: 330, dx: 14, dy: -8 });
    YRS.forEach((y, k) => { const t = wx("net.4", p1(R[y]), -0.15);
      tl.to(bars4.bars[k], { grow: 1, duration: 1.2, ease: "power2.out" }, t);
      lab3("<small>" + y + "</small><b>" + p1(R[y]) + " times</b>", NBX[k], QT + KB * R[y] + 0.25, NBZ, t + 0.5, n7 - 0.3, "warm up plate nw t28", { w: 150, dy: -10 });
      if (k > 0) { tl.to(NK, { tilt: tiltOf(R[y]), oreK: ORE[y] / ORE[YRS[0]], duration: 1.2, ease: "sine.inOut" }, t); } });

    // ── net.5: the 2025 pan of ore; the energy ministry's plaque; the two pairs; the frosted ring; the three smelter outlines ──
    const tEn = wx("net.5", "energy", -0.4), tRose = wx("net.5", "rose", -0.3), tMin = wx("net.5", "mined", -0.3), tCould = wx("net.5", "could", -0.3), tThree = wx("net.5", "three", -0.3);
    camU(n5 - 0.3, 1.8, { tx: LP[0], ty: 2.0, tz: LP[1], dist: 4.8, az: -22, el: 4 }, "power2.inOut");     // (low: the heap against the sky)
    lab3("<small>2025</small><b>the ore processed at home</b>", LP[0], QT + 1.95, LP[1], n5 + 0.6, tEn + 1.2, "up plate nw t28", { w: 420, dy: -10 });
    tag(scene(tEn, n6, "cut"), "ESDM, the energy ministry", "ore processed at home", LX, 246, tEn, tCould - 0.2, { cls: "plate t28", w: 480 });
    camU(tEn - 0.3, 2.0, { tx: PLX + 1.6, ty: 1.25, tz: -4.6, dist: 7.2, az: 0, el: 11 }, "power2.inOut");
    // (beside the plaque, two small pairs: the glass column of the earlier count, a lit bar of the later; the columns are the quay's own)
    const PAIRS5 = [[P5X[0], ORE[YRS[1]], ORE[YRS[2]]], [P5X[1], 1, 1 + F("oc_mined_rise")]], HP = 0.9, PZ = P5Z;
    PAIRS5.forEach(([x, a, b], k) => { const g = addU({ kind: "bars", x: 0, y: QT, z: 0, bars: [{ x: x + 0.29, z: PZ, w: 0.5, d: 0.5, h: HP * (b / a), style: "rkCoral", grow: 0 }] }, tRose - 0.2, tGone);
      const t = k ? tMin : tRose; tl.to(NK, { [k ? "p5b" : "p5a"]: 1, duration: 0.5 }, t); tl.to(g.bars[0], { grow: 1, duration: 1.0, ease: "power2.out" }, t + 0.3); });
    lab3("<small>ore processed, million tonnes, " + YRS[1] + " → " + YRS[2] + "</small><b>" + Math.round(ORE[YRS[1]]) + " → " + Math.round(ORE[YRS[2]]) + ", +" + Math.round(F("oc_O_rise") * 100) + "%</b>", PAIRS5[0][0], QT + HP * (ORE[YRS[2]] / ORE[YRS[1]]) + 0.3, PZ, tRose + 0.6, tCould - 0.2, "up plate nw t28", { w: 520, dx: -190, dy: -12 });
    lab3("<small>nickel mined, " + YRS[1] + " → " + YRS[2] + " (" + YRS[2] + " estimated)</small><b>+" + p1(F("oc_mined_rise") * 100) + "%</b>", PAIRS5[1][0], QT + HP * (1 + F("oc_mined_rise")) + 0.3, PZ, tMin + 0.6, tCould - 0.2, "up plate nw t28", { w: 520, dx: 10, dy: -12 });
    camU(tCould - 0.6, 2.0, { tx: NBX[1] - 0.2, ty: 2.15, tz: NBZ + 0.2, dist: 10.4, az: -2, el: 4 }, "power2.inOut");   // (the bars, the ring, the outlines at their feet)
    tl.to(NK, { ring: 1, duration: 1.2, ease: "power2.inOut" }, tCould);
    lab3("ore count uncertain", NBX[2] + 0.62, QT + KB * R[YRS[2]] * 0.62, NBZ, tCould + 0.8, n7 - 0.3, "nm left plate nw t28", { w: 310, dx: 20, dy: -20 });
    tl.to(NK, { sm: 1, duration: 0.8 }, tThree);
    // (the three smelter outlines stand at the bars' feet, one for each year; the question mark of light between the last two)
    const qx = (NBX[1] + NBX[2]) / 2;
    const q = label3d("studio", "?", { x: NBX[2] + 0.72, y: QT + 0.42, z: NBZ + 0.78, dx: 14, dy: -36 }, tThree + 0.3, n6 + 0.4, { cls: "qlight", w: 80 });
    lab3("the same smelters counted?", NBX[2] + 0.72, QT + 0.42, NBZ + 0.78, tThree + 0.5, n6 + 0.4, "nm left plate nw t28", { w: 410, dx: 112, dy: -20 });

    // ── net.6: the two glass brackets, side-on: 2025 up to 3.6, above the marker; 2023 down to 3.1, below it ──
    camU(n6 - 0.5, 1.8, { tx: NBX[1], ty: 2.3, tz: NBZ, dist: 9.9, az: -4, el: 2 }, "power2.inOut");    // (side-on: both brackets cross the marker)
    camU(n6 + 1.4, n7 - n6 - 1.8, { az: -11, dist: 9.6 }, "sine.inOut");
    tl.to(NK, { sm: 0, duration: 0.5 }, n6 + 0.4);
    const tA = wx("net.6", "3.6", -0.9), tB = wx("net.6", "3.1", -0.9);
    tl.to(NK, { brA: 1, duration: 1.4, ease: "power2.inOut" }, tA);
    lab3("if ore grew as nickel mined did: <b>" + p1(F("oc_R_2025_at_mined_growth")) + "</b>", NBX[2] + 0.5, QT + KB * F("oc_R_2025_at_mined_growth"), NBZ, tA + 1.0, n7 - 0.3, "brk left plate nw t28", { w: 480, dx: 24, dy: -64 });
    tl.to(NK, { brB: 1, duration: 1.4, ease: "power2.inOut" }, tB);
    lab3("with the energy minister’s figure<br>for what smelters needed in " + YRS[0] + ",<br>" + Math.round(F("oc_minister_2023_mt")) + " million tonnes: <b>" + p1(F("oc_R_2023_at_minister")) + "</b>", NBX[0] - 0.55, QT + KB * F("oc_R_2023_at_minister"), NBZ, tB + 1.0, n7 - 0.3, "brk right plate nw t28", { w: 480, dx: -500, dy: 10 });

    // ── net.7, in short: the balance, the three bars, the marker, the brackets; the second lamp teal inside the frosted ring ──
    inShort("net.7", cEnd + 0.4); tl.set(NK, { yp: 0 }, cEnd);      // (no blank year plate after its year)
    camU(n7 - 0.6, 2.4, { tx: 7.1, ty: 4.2, tz: -4.2, dist: 24, az: 12, el: 6, shiftX: 0, shiftY: 0 }, "power2.inOut");      // (the lamp at the left, the bars at the right, as near as both fit)
    camU(n7 + 2.0, cEnd - n7 - 2.0, { az: 19, dist: 23.2 }, "sine.inOut");
    tl.to(QS.lamps[1], { lit: 1, frost: 1, duration: 0.7, ease: "sine.out" }, n7 + 0.8);
    lab3('worth more than the ore: <span class="y">yes</span><br>' + p1(F("r_mark")) + ' times every year: <span class="fr">uncertain</span>', ...LAMPP(1), n7 + 1.1, cEnd + 0.4, "lampans plate nw t28", { w: 440, dx: 44, dy: -34 });
  }

  // ═════════════ 7 · Nickel: batteries, jobs and profits ═════════════
  // (DIRECTION.md section 3, chapter 7; with CUT 2 gain.2 is gone, and gain.1 takes its label.) gain.1: the smelter's second line
  // again, drums of paste, bags of nickel sulphate, plates of nickel metal and trays of battery cells coming down it; "MHP exported,
  // 2025: 99.9% to China"; on the leaving deck a hundred containers of nickel products, the clock tower running 2022 to 2025 as
  // 7, then 10, 19 and 24 of them light; at the line's end the third lamp lights teal. gain.3: the relief map again, the three
  // provinces lit and named; BPS's survey on a plaque. gain.4: the long rack of hard hats, one for every thousand workers: the first
  // row 130, then 426; a few grey outlines; an empty row of pegs; the fourth lamp lights teal. gain.5: the strongbox, shut, its lane
  // leading away; forty slots, ten lit; the fifth lamp stays dark; a container through the customs gate, its plate read. gain.6, in
  // short: the battery containers, the rack, the shut strongbox, the lamps. Nothing cheers a teal lamp.
  {
    const c0 = BEG("gain"), g1 = at("gain.1"), g3 = at("gain.3"), g4 = at("gain.4"), g5 = at("gain.5"), g6 = at("gain.6"), cEnd = END("gain"), e1 = end("gain.1");
    chapKick("gain", g1 + 1.6);
    const YB = F("batt_y0"), YB1 = F("batt_y1"), LIT = F("batt_lit"), HATS = F("jobs_hats");
    // the lamps' words from the earlier chapters go; the lamps keep their light
    // ── gain.1: line 2 carries the battery things; the leaving deck's hundred, the year running, the battery containers lighting;
    //    the third lamp at the line's end ──
    tl.set(NK, { l2batt: 1 }, c0 + 0.5);
    camU(c0 + 0.2, g1 - c0 + 0.2, { tx: 1.3, ty: 0.9, tz: -11.4, dist: 5.8, az: -10, el: 28, shiftX: 0, shiftY: 0 }, "power2.inOut");
    lab3("<small>MHP exported, " + YB1 + "</small><b>" + p1(F("mhp_china_pct")) + "% to China (BPS)</b>", 1.6, QT + 1.0, L2Z, g1 + 0.3, wx("gain.1", "Battery", -0.4), "up plate nw t28", { w: 340, dy: -10 });
    lab3("paste · nickel sulphate · nickel metal · battery cells", 1.0, QT + 0.3, L2Z + 0.55, g1 + 0.6, wx("gain.1", "Battery", -0.4), "nm plate nw t28", { w: 660, dy: 8 });   // (under the belt)
    // (a new count: the leaving deck is cleared, then refilled with a hundred plain closed containers of nickel products; the battery
    //  materials and cells then light as one block, 7, 10, 19 and 24 of them)
    const tBt = wx("gain.1", "Battery", -0.3), tY = [0, 1, 2, 3].map((k) => tBt + 1.95 + k * 0.9);
    paint("L", 0, 100, { lift: 1, vis: 0 }, tBt - 0.2, 0.8);
    paint("L", 0, 100, { lift: 0, vis: 1, tone: 0, open: 0, dark: 0.45, cargo: CG.none }, tBt + 0.7, 1.0);     // (plain, unlit: the lit ones stand out)
    // (the deck's lit cells, the clock tower and the mast in one picture, the lamp's words to its left, clear of the brand mark)
    tl.set(PQ.poles, { 1: 0 }, tBt - 0.3); tl.set(PQ.poles, { 1: 1 }, g4 + 8);      // (its pole crossed the count's words)
    tl.to(QS, { bloomK: 0.36, duration: 0.6 }, tBt - 0.6); tl.to(QS.shipL, { lights: 0.25, duration: 0.6 }, tBt - 0.6); tl.to(QS, { bloomK: 0.7, duration: 0.4 }, g3 + 1.0); tl.to(QS.shipL, { lights: 1, duration: 0.4 }, g3 + 1.0);      // (no glow over the containers being counted)
    camU(tBt - 0.6, 0.75, { tx: -3.6, ty: 1.5, tz: -6.5, dist: 7.4, az: -8, el: 36 }, "power1.in");      // (west of the mast: straight back, the camera went through its lamps)
    camU(tBt + 0.15, 0.95, { tx: -6.4, ty: 2.2, tz: 0.4, dist: 19, az: 6, el: 30 }, "power1.out");
    camU(tBt + 1.1, e1 - tBt - 0.9, { az: 3, dist: 18.6 }, "sine.inOut");
    tl.to(QS, { clock: 1, duration: 0.4 }, tBt - 0.6);
    const tUp = e1 + 0.25;                                // (the camera rises to the relief map: the clock's year goes with the quay)
    const clk = label3d("studio", "", { x: CLKP[0], y: CLKP[1], z: CLKP[2], dx: -42, dy: -15 }, tBt - 0.4, tUp, { cls: "clockyr", w: 84 });
    const yrsB = []; for (let y = YB; y <= YB1; y++) yrsB.push(y);
    steps(clk, yrsB, tY, tUp);
    LIT.forEach((n, k) => paint("L", k ? LIT[k - 1] : 0, n, { tone: 1, dark: 0, open: 0, pop: 1 }, tY[k], 0.4));
    tag(scene(tY[0] + 0.2, e1 + 0.4, "cut"), "battery materials and cells", Math.round(F("batt_" + YB) * 100) + "% → <b>" + Math.round(F("batt_" + YB1) * 100) + "%</b> of nickel products exported", LX, 150, tY[3] + 0.4, e1 + 0.3, { w: 640, cls: "t28" });
    credit(tBt, e1, F("page_bps") + " · customs records", { x: RX, anchor: "end" });   // (off the lit containers)
    tl.to(QS.lamps[2], { lit: 1, duration: 0.6, ease: "sine.out" }, e1 - 0.6);
    lab3('batteries: <span class="y">yes</span>', ...LAMPP(2), e1 - 0.3, e1 + 1.1, "lampans plate nw t28", { w: 250, dx: -290, dy: -18 });

    // ── gain.3: the relief map again, the three nickel provinces lit and named; BPS's labour survey on a plaque ──
    const tSwR = g3 + 0.3, tDn = g4 - 0.4;
    camU(tUp, tSwR - tUp + 0.1, { tx: -5.0, ty: 1.0, tz: -2.0, dist: 46, az: 0, el: 86 }, "power2.in");
    veilLight(tSwR, { k: 0.8, in: 0.3, out: 0.5 });
    tl.set(U, { on: 0 }, tSwR);
    // (while the map is up and the quay out of sight, the nickel chapters' things go: the balance and its scale, the inputs, the
    //  barge; the arriving berth's crane back at its parking place; the warehouse's door lit again, the clock's face dark)
    const tClr = tSwR + 0.35;
    tl.set(NK, { bal: 0, scale: 0, mark: 0, markW: 0, one: 0, brA: 0, brB: 0, ring: 0, oreL: 0, prodR: 0, inputs: 0, yp: 0 }, tClr);
    tl.set(QS.barge, { k: 0 }, tClr); tl.set(QS.crane.R, { dx: 22 - CRX.R }, tClr);
     tl.set(QS, { wdoor: 1, clock: 0 }, tClr);
    tl.set(RL, { on: 1, camLon: 124.6, camLat: -5.6, camAlt: 26, tgtLon: 124.8, tgtLat: -2.6, tgtAlt: 0, fov: 34, exag: 10, borders: 0.32, night: 0, lightsK: 0, dim: 0.04, glow: 0, lift: 0,
      hotK: 0, hotLift: 0, litK: 0, lowK: 0, fog: 0.006, shiftX: 0, shiftY: 0 }, tSwR);
    camR(tSwR + 0.05, 2.3, { camLon: 124.6, camLat: -14, camAlt: 7.6, tgtLon: 125.0, tgtLat: -3.0 }, "power2.out");
    camR(tSwR + 2.4, tDn - tSwR - 3.3, { camLon: 125.2, camLat: -13.8, camAlt: 7.4 }, "sine.inOut");
    const tBPS = wx("gain.3", "BPS's", -0.2), tMan = wx("gain.3", "manufacturing", -0.2), tProv = wx("gain.3", "provinces:", -0.4);
    label3d("relief", plated("BPS · labour force survey, " + F("survey_rounds"), "plate"), { lon: 128.4, lat: -4.9, alt: 0.05, dx: -200, dy: -24 }, tBPS, tDn - 0.4, { cls: "mapplaque plate nw", w: 400 });   // (on the Banda Sea, in the picture)
    tag(scene(tMan - 0.1, tDn, "cut"), "", "people whose main work is in manufacturing, " + F("jobs_y0") + " → " + F("jobs_y1"), LX, 150, tMan, tDn - 0.4, { w: 620, cls: "plate t28" });
    tl.to(RL.heat, { k: 0.16, duration: 0.9, ease: "sine.inOut" }, tProv);     // (a soft warm light on the three, the outlines still read)
    D.nickelProv.forEach((p, i) => { const J = F("jobs_prov")[p.name], w = Math.max(330, Math.round(p.name.length * 16 + 40)), t = wx("gain.3", p.name.split(" ")[0], -0.15);
      label3d("relief", plated(p.name + "<br><b>" + nf(J[0]) + " → " + nf(J[1]) + "</b>", "plate"), { lon: p.at[0], lat: p.at[1], alt: 0.3, dx: i === 0 ? -w - 40 : i === 1 ? 70 : 60, dy: i === 1 ? -20 : -36 }, t, tDn - 0.4, { cls: "provnm plate nw t28", w }); });
    credit(tSwR + 0.8, tDn - 0.2, "BPS · labour force survey · relief: NASA Blue Marble, ETOPO 2022 · province outlines: geoBoundaries, © OpenStreetMap contributors");
    camR(tDn - 0.95, 0.9, { camLon: 124.6, camLat: -5.6, camAlt: 26, tgtLon: 124.8, tgtLat: -2.6 }, "power2.in");
    veilLight(tDn, { k: 0.8, in: 0.3, out: 0.5 });
    tl.set(RL, { on: 0 }, tDn); tl.to(RL.heat, { k: 0, duration: 0.3 }, tDn + 0.1);

    // ── gain.4: the rack of hard hats along the west yard, one for every thousand workers: the first row holds 130 (2014); hats drop
    //    onto the rows below until there are 426 (2025); a few at the end grey outlines; an empty row of pegs; the fourth lamp ──
    tl.set(NK, { rack: 1, hats: HATS[0] }, tDn - 0.1);
    const RYP = (r) => QT + [1.62, 1.31, 1.0, 0.69, 0.38][r];
    // (from the south-west, looking along the rack: the first row full, receding toward the mast; as the hats drop the camera travels
    //  east along it to the last ones, the grey outlines and the empty row; then back, the mast in the picture for the fourth lamp)
    // (close enough that a hat reads as a hard hat, dome and brim: from the rack's west end along it, then along it to the east part)
    tl.set(U, { on: 1, tx: -15.35, ty: 2.12, tz: RACK.z, dist: 26, az: -14, el: 62, shiftX: 0, shiftY: 0 }, tDn);
    camU(tDn + 0.05, 1.3, { dist: 1.55, az: -16, el: 9 }, "power2.out");     // (the first hats close: dome, brim, ridge; then back along the row)
    camU(tDn + 1.75, 1.2, { tx: -13.5, ty: 1.7, dist: 3.6, az: -40, el: 9 }, "power2.inOut");
    const t426 = wx("gain.4", "426", -0.35), tNot = wx("gain.4", "Not", -0.1), tWork = wx("gain.4", "workers", -0.2), tL4 = end("gain.4", -0.8);
    lab3("<small>" + F("jobs_y0") + "</small><b>" + nf(F("jobs_0")) + "</b>", -13.9, RYP(0) + 0.18, RACK.z + 0.1, wx("gain.4", "130", -0.2), tNot - 0.2, "warm up plate nw t28", { w: 180, dy: -12 });
    tl.to(NK, { hats: HATS[1], duration: 2.8, ease: "none" }, t426);
    camU(t426 - 0.3, tNot - t426 + 0.1, { tx: -7.9, ty: 1.3, dist: 3.6, az: -36, el: 8 }, "sine.inOut");
    const lastX = RACK.x0 + 0.06 + (129 - ((HATS[1] - 1) % 130)) * (RACK.x1 - RACK.x0 - 0.12) / 129;    // (row 3 fills from the east end)
    lab3("<small>" + F("jobs_y1") + "</small><b>" + nf(F("jobs_1")) + "</b>", lastX, RYP(3) + 0.12, RACK.z + 0.1, t426 + 2.0, tWork + 1.0, "warm up plate nw t28", { w: 180, dx: -200, dy: -30 });
    tl.to(NK, { grey: 1, duration: 0.6 }, tNot);
    lab3(F("page_plant"), lastX, RYP(3) - 0.12, RACK.z + 0.1, tNot + 0.3, tWork + 1.0, "nm plate nw t28", { w: 560, dx: -580, dy: 6 });
    camU(tNot + 0.2, tWork - tNot + 1.2, { tx: -7.7, dist: 3.9, az: -32 }, "sine.inOut");
    lab3("workers in company dormitories may be missed", -7.4, RYP(4) + 0.12, RACK.z + 0.1, tWork, tL4 + 0.4, "nm plate nw t28", { w: 620, dy: -8 });   // (clear of the credit)
    // (back from the rack, its east part in the picture and the mast beyond it, the lamps' lenses toward the camera: the fourth lamp
    //  lights with the rack still in view)
    camU(tWork + 1.0, tL4 + 0.4 - tWork - 1.0, { tx: -5.5, ty: 2.95, tz: -2.4, dist: 14.6, az: -27, el: 5, shiftX: -0.08 }, "sine.inOut");
    // (the leaving ship is out while the rack and the mast are the picture; it comes back to its berth at the end of gain.5)
    tl.set(QS, { clk: 0 }, tDn - 0.2);                   // (the clock tower stood in front of the rack; back for chapter 8)
    tl.set(QS.shipL, { x: -42 }, tDn - 0.2); tl.to(QS.shipL, { x: 0, duration: 2.6, ease: "power2.out" }, g6 - 3.2);
    tl.to(QS.lamps[3], { lit: 1, duration: 0.6, ease: "sine.out" }, tL4);
    lab3('jobs in the survey: <span class="y">yes</span>', ...LAMPP(3), end("gain.4", -0.5), g5 - 0.2, "lampans plate nw t28", { w: 330, dx: -370, dy: -18 });
    credit(tDn + 0.2, g5 - 0.2, "BPS · labour force survey (Sakernas), " + F("survey_rounds"));
    credit(g5 + 0.3, g6 - 3.1, F("seki_src").replace("SEKI table", "SEKI, table") + " · " + F("page_bps") + " · customs records");   // (gain.5's own records)
    credit(g6 + 0.2, cEnd - 0.2, F("page_bps") + " · customs records · labour force survey (Sakernas), " + F("survey_rounds"));

    // ── gain.5: the strongbox, shut, its lane leading away to the sea; forty small slots, ten lit; the fifth lamp stays dark; behind,
    //    a container passes the customs gate and its plate is read; the strongbox is not opened ──
    tl.to(NK, { sbox: 1, duration: 0.9, ease: "power2.out" }, g5 - 0.6);
    const tTr = wx("gain.5", "Trade", -0.3);
    camU(g5 - 0.4, 1.8, { tx: 1.15, ty: 0.95, tz: -4.4, dist: 5.2, az: -10, el: 8, shiftX: 0 }, "power2.inOut");      // (first the box and its board of forty slots)
    camU(g5 + 1.5, tTr - g5 - 1.9, { az: 4, dist: 4.7 }, "sine.inOut");
    camU(tTr - 0.5, 1.7, { tx: -0.3, ty: 2.5, tz: -3.4, dist: 19, az: -2, el: 8, shiftX: 0 }, "power2.inOut");     // (the box, its board of forty slots, the mast's lamps whole,
    camU(tTr + 1.3, g6 - tTr - 2.0, { az: 1, dist: 18.4 }, "sine.inOut");                                  //  the fifth the subject, the gate)                                   //  forty slots, the fifth lamp, the gate)
    tl.to(NK, { slane: 1, duration: 1.2 }, g5 + 0.6);
    tl.to(QS.lamps[4], { warm: 0.6, duration: 0.6 }, wx("gain.5", "cannot", -0.2));
    lab3('profits paid abroad: <span class="g">not tested</span>', ...LAMPP(4), tTr + 0.5, g6 + 0.5, "lampans plate nw t28", { w: 400, dx: 40, dy: -20 });
    const tQ = wx("gain.5", "quarters", -0.4);
    tl.to(NK, { slots: F("q_had"), duration: 1.6, ease: "none" }, tQ);
    lab3("<small>the test needed " + F("q_needed") + " quarters of matching records</small><b>it had " + F("q_had") + "</b>", SBOX[0] + 1.55, QT + 1.05, SBOX[2] + 0.55, tQ + 0.4, tTr - 0.4, "up plate nw t28", { w: 640, dx: -320, dy: -30 });
    tl.to(QS.gate, { on: 1, duration: 0.6 }, tTr - 0.4);
    const C75 = Object.keys(F("counts_2025")).find((k) => F("counts_2025")[k] === F("ch75_2025")).replace(/\D/g, "");
    label3d("studio", "customs group " + C75 + ": nickel", { x: GATEX.L, y: QT + 1.85, z: LANEZ + 0.95, dx: -190, dy: -22 }, tTr + 1.2, g6 - 0.2, { cls: "hsplate t28", w: 380 });
    lab3("customs count what crosses the border", GATEX.L, QT + 2.3, LANEZ, tTr + 1.4, g6 - 0.2, "nm plate nw t28", { w: 520, dx: -400, dy: -40 });
    tl.to(QS.gate, { on: 0, duration: 0.5 }, g6 - 0.2);

    // ── gain.6, in short: the battery containers lit on the deck, the rack of hats, the shut strongbox; on the mast the third and
    //    fourth lamps teal, the fifth dark. A slow circle, then a hold ──
    tl.to(QS, { bloomK: 0.36, duration: 0.6 }, g6 - 0.2); tl.to(QS, { bloomK: 0.7, duration: 0.6 }, cEnd + 2.6); tl.to(QS.shipL, { lights: 0.25, duration: 0.6 }, g6 - 0.2); tl.to(QS.shipL, { lights: 1, duration: 0.6 }, cEnd + 2.6);
    inShort("gain.6", cEnd + 0.4);
    camU(g6 - 0.6, 2.2, { tx: -6.5, ty: 1.8, tz: -1.5, dist: 25, az: 16, el: 20 }, "power2.inOut");      // (from the south-east: the mast in front of the
    camU(g6 + 1.8, 7.0, { tx: -6.5, ty: 1.8, tz: -1.7, az: 14, dist: 23, el: 18 }, "sine.inOut");                                     //  parked crane, the deck, the rack and the box;
                                                                                                           //  the circle a little closer)
    tl.to(NK, { slane: 0.4, duration: 1.0 }, g6);
  }

  // ═════════════ 8 · Palm oil ═════════════
  // (DIRECTION.md section 3, chapter 8.) palm.1: a toll gate with two lanes by the tank farm; a drum of dark crude oil pays a tall stack
  // of coins, a drum of clear refined oil a short one (a coin half a percent of duty). palm.2: the refinery column lights; the answer
  // "yes". palm.3: the real Earth, Indonesia and Malaysia outlined and named, a hundred tanks by each over the open sea. palm.4: the
  // two hundreds side by side on the quay, the gate apart from them, no arrow. palm.5, in short: the hundreds, Indonesia's rise lit.
  {
    const c0 = BEG("palm"), p1t = at("palm.1"), p2t = at("palm.2"), p3t = at("palm.3"), p4t = at("palm.4"), p5t = at("palm.5"), cEnd = END("palm");
    const plaque = (lines, x, z, t0, t1, d, o) => { const w = 0.238 * d; return board(lines, Object.assign({ x, y: QT + 0.05 + w / 10.4, z, w, h: w / 5.2, depth: 0.05, tilt: 6, bg: "#0E1A24", fg: "#DCE6EF" }, o || {}), t0, t1); };
    chapKick("palm", p1t + 1.6);
    const RATE = 2;                                           // (two coins a percent: a coin half a percent of duty)
    // ── palm.1: from the smelter's side to the tank farm: the gate, two lanes, two drums ──
    tl.to(QS, { wdoor: 0, duration: 0.6 }, c0 - 0.4); tl.set(PQ.poles, { 2: 0, 3: 0 }, c0 - 0.5);      // (the warehouse's door dark; the two east poles out, they blasted the tanks)
    camU(c0 - 0.2, 2.6, { tx: TOLLP[0], ty: 1.15, tz: TOLLP[2] - 0.2, dist: 6.4, az: 12, el: 13, shiftX: 0, shiftY: 0 }, "power2.inOut");
    tl.set(QS.key, { x: TOLLP[0] - 1.8, y: QT + 3.4, z: TOLLP[2] + 1.7, d: 8, k: 0 }, c0); tl.to(QS.key, { k: 30, duration: 1.2 }, c0 + 2.0); tl.to(QS.key, { k: 22, duration: 1.0 }, p2t); tl.to(QS.key, { k: 0, duration: 0.4 }, p3t - 0.6);      // (one warm key on the gate and the coins)
    camU(c0 + 2.6, p2t - c0 - 3.0, { az: 18, dist: 6.1 }, "sine.inOut");
    tl.to(PQ, { toll: 1, duration: 1.0, ease: "power2.out" }, c0 + 0.6);
    lab3("crude palm oil<br><small>as it leaves the mill</small>", TOLLP[0] - 1.02, QT + 0.85, TOLLP[2] + 0.3, c0 + 1.6, p2t - 0.2, "up plate nw t28", { w: 300, dy: -8 });
    lab3("refined oil", TOLLP[0] + 1.02, QT + 0.85, TOLLP[2] + 0.3, wx("palm.1", "refined", -0.2), p2t - 0.2, "up plate nw t28", { w: 190, dy: -8 });
    const tHi = wx("palm.1", "higher", -0.1), tRe = wx("palm.1", "refined", -0.1);
    tl.to(PQ, { coinC: Math.round(F("duty_crude") * RATE), duration: 1.6, ease: "none" }, tHi); tl.to(PQ, { coinR: Math.round(F("duty_olein") * RATE), duration: 1.1, ease: "none" }, tRe);
    tag(scene(tHi, p2t, "cut"), "Export duty from " + F("duty_year"), "up to " + F("duty_crude") + "% on crude palm oil · " + F("duty_olein") + "% or less on refined", LX, 150, tHi + 0.4, p2t - 0.3, { w: 560, cls: "plate t28" });
    credit(tHi, p2t - 0.2, F("duty_src"));
    // ── palm.2: the refinery column lights behind the gate; the question's plaque; the answer ──
    tl.to(PQ, { ref: 1, duration: 1.4, ease: "sine.inOut" }, p2t - 0.3);
    camU(p2t - 0.3, 1.6, { tx: 7.8, ty: 1.9, tz: -5.6, dist: 9.4, az: 6, el: 10 }, "power2.inOut");
    plaque(["Did exports turn", "toward refined oil?"], 10.2, -4.6, p2t + 0.1, p3t + 0.1, 9.4, { rot: 6 });
    lab3('<span class="y">yes</span>', 10.2, QT + 0.5, -4.5, wx("palm.2", "Yes,", -0.1), p3t + 0.1, "lampans plate nw", { w: 110, dx: -55, dy: -56 });
    // ── palm.3: up to the real Earth: the two countries outlined and named; a hundred tanks by each, over the open sea ──
    const tSw = p3t + 0.05, tI = wx("palm.3", "and", -0.1), tMy = wx("palm.3", "Malaysia,", -0.2), tFl = wx("palm.3", "such", 0.0), tDn = p4t - 0.45;
    camU(p3t - 0.9, 1.0, { tx: 6, ty: 1.0, tz: -4, dist: 46, az: 0, el: 86 }, "power2.in");
    veilLight(tSw, { k: 0.8, in: 0.3, out: 0.5 });
    tl.set(U, { on: 0 }, tSw);
    tl.set(SP, { on: 1, rot: 0, chase: 0, lookR: 0, shiftX: 0, shiftY: 0, fov: 32, sunLon: 114, sunLat: 8, clouds: 0.04, camLon: 112, camLat: -2, camDist: 1.25 }, tSw);
    // (while the quay is out of sight: the rack, the strongbox and the lane go; the arriving berth's ship leaves for the fuel chapter)
    tl.set(NK, { rack: 0, sbox: 0, slots: 0, slane: 0, hats: 0, grey: 0 }, tSw + 0.4); paint("L", 0, 100, { tone: 0.22, dark: 0, open: 0, vis: 1, cargo: CG.none }, tSw + 0.4, 0.05); paint("R", 0, 100, { vis: 0 }, tSw + 0.4, 0.05);
    tl.set(QS, { clk: 1 }, tSw + 0.5); tl.set(QS.crane.L, { dx: CPARK.L }, tSw + 0.5); tl.set(QS.crane.R, { dx: 22 - CRX.R }, tSw + 0.5);      // (the arriving berth's crane away, east of the quay, for the fuel chapter)
    tl.set(GS, { dim: 0, drop: 0, stars: 1, earth: 1, rise: 0, nodes: 0, lift: 0, morph: 0, threads: 0, lanes: 0, buy: 0, deck: 0 }, tSw + 0.02);
    tl.set(QS.shipR, { x: 60 }, tSw + 0.5); tl.to(U, { night: 0.6, duration: 0.01 }, tSw + 0.5);
    space(tSw + 0.05, 1.8, { camLon: 118.0, camLat: 1.0, camDist: 4.0 }, "power2.out");
    space(tSw + 2.0, tDn - tSw - 3.0, { camLon: 116.0, camLat: 2.0, camDist: 3.8 }, "sine.inOut");
    Object.assign(CTRYB, { on: 0, tank: 0, tI: F("palm_tanks").IDN[0], tM: F("palm_tanks").MYS[0] });
    tl.to(CTRYB, { on: 1, duration: 1.0, ease: "sine.inOut" }, tSw + 0.5); tl.to(CTRYB, { tank: 1, duration: 0.9, ease: "power2.out" }, wx("palm.3", "39", -0.5));
    globeLab('<span style="color:#FFD08A">Indonesia</span>', 120, -2.5, tSw + 0.9, tDn, { cls: "nodot", w: 180, alt: 60, dx: -90, dy: 66 }); globeLab('<span style="color:#9CCBFF">Malaysia</span>', 103, 4.2, tSw + 0.9, tDn, { cls: "nodot", w: 160, alt: 60, dx: -4, dy: -20 }); globeLab('<span style="color:#9CCBFF">Malaysia</span>', 115.2, 5.0, tSw + 0.9, tDn, { cls: "nodot", w: 160, alt: 60, dx: -60, dy: -54 });
    tl.to(CTRYB, { tI: F("palm_tanks").IDN[1], duration: 1.2, ease: "none" }, tI - 0.4);
    tl.to(CTRYB, { tM: F("palm_tanks").MYS[1], duration: 1.0, ease: "none" }, tFl);
    const wY = (a, b) => a + "–" + b;
    tag(scene(tSw + 0.5, tDn, "cut"), "Refined oil", "share of palm oil exports, by weight · a tank is 1%", LX, 150, wx("palm.3", "Refined", 0.4), tDn - 0.3, { w: 460, cls: "t28" });
    const f2 = (v) => Math.round(v) + "%";
    // (each share with its own years over its own hundred: the two countries' counts move at different moments)
    const m3 = scene(tSw, tDn, "cut"), shr = (nm, v, a, b, x, t0, t1, cls) => tag(m3, "", "<b>" + nm + " " + f2(v) + "</b> <em>" + wY(a, b) + "</em>", x, 276, t0, t1, { cls: "t28 " + cls, w: 420 });
    const t39 = wx("palm.3", "39", 0);
    shr("Indonesia", F("palm_idn_before"), F("palm_w0_from"), F("palm_w0_to"), LX, t39, tI + 0.2, "warm"); shr("Indonesia", F("palm_idn_after"), F("palm_w1_from"), F("palm_w1_to"), LX, tI + 0.25, tDn, "warm");
    shr("Malaysia", F("palm_mys_before"), F("palm_w0_from"), F("palm_w0_to"), 1400, t39, tFl + 0.4, "mys"); shr("Malaysia", F("palm_mys_after"), F("palm_w1_from"), F("palm_w1_to"), 1400, tFl + 0.45, tDn, "mys");
    const MYD = "Malaysia lowered its own duty on crude palm oil in " + F("my_duty_when");
    tag(m3, "", MYD, 1400, 770, tMy + 0.2, tDn - 0.1, { cls: "t28", w: 460 });
    credit(tSw + 0.8, tDn - 0.2, "CEPII, BACI · Malaysia’s duty: US Trade Representative, 2014 · Earth: NASA Blue Marble");
    // ── palm.4: back to the quay: the two hundreds side by side, the gate apart, no arrow from it ──
    space(tDn - 0.2, 0.6, { camLon: 114, camLat: 0, camDist: 1.15 }, "power2.in");
    veilLight(tDn + 0.25, { k: 0.8, in: 0.3, out: 0.5 });
    tl.set(SP, { on: 0 }, tDn + 0.25); tl.set(CTRYB, { on: 0, tank: 0 }, tDn + 0.3);
    tl.set(U, { on: 1, tx: 13.4, ty: 2.0, tz: TWZ, dist: 34, az: -18, el: 55, shiftX: 0, shiftY: 0 }, tDn + 0.25);
    tl.set(PQ, { tw: 1, twM: 1, nI: F("palm_tanks").IDN[1], nM: F("palm_tanks").MYS[1], ref: 0, toll: 1 }, tDn + 0.25);
    camU(tDn + 0.3, 1.5, { tx: 12.2, ty: 2.1, tz: TWZ + 0.4, dist: 15, az: -6, el: 7 }, "power2.out");
    camU(tDn + 1.9, p5t - tDn - 2.4, { az: 1, dist: 13.9 }, "sine.inOut");
    tl.to(PQ, { join: 1, duration: 1.0, ease: "power2.inOut" }, p4t + 1.0);
    lab3("<small>Indonesia</small><b>" + F("palm_tanks").IDN[1] + "%</b>", TWX[0], QT + 4.2, TWZ, p4t + 0.6, p5t - 0.2, "warm up plate nw t28", { w: 200, dy: -8 });
    lab3("<small>Malaysia</small><b>" + F("palm_tanks").MYS[1] + "%</b>", TWX[1], QT + 4.2, TWZ, p4t + 0.6, p5t - 0.2, "up plate nw t28", { w: 200, dy: -8 });
    tag(scene(p4t, cEnd, "cut"), "", "after the change; not shown to be caused by it", LX, 560, wx("palm.4", "after", -0.2), cEnd - 0.4, { cls: "plate t28", w: 380 });
    lab3(MYD.replace(" on crude", "<br>on crude"), TWX[1], QT + 0.05, TWZ + 0.5, p4t + 0.8, cEnd - 0.4, "nm plate nw t28", { w: 520, dy: 8 });
    { const y = (n) => QT + 0.2 + Math.min(10, n / 10) * TWP, YM = (y(F("palm_tanks").IDN[1]) + y(F("palm_tanks").MYS[1])) / 2;
      lab3(leader(-130, -292, 130, 70) + plated("Indonesia still<br>below Malaysia", "plate"), (TWX[0] + TWX[1]) / 2, YM, TWZ + 0.3, p4t + 1.8, cEnd - 0.4, "t28 nw", { w: 260, dx: -130, dy: -292 }); }
    credit(p4t, cEnd - 0.2, "palm oil exports by weight: CEPII, BACI · Malaysia’s duty: US Trade Representative, 2014");
    // ── palm.5, in short: the two hundreds, Indonesia's rise marked in light. A slow hold ──
    inShort("palm.5", cEnd - 0.4);
    tl.to(PQ, { rise: 1, duration: 1.2, ease: "sine.inOut" }, p5t + 0.4);
    camU(p5t - 0.3, 2.0, { tx: 12.8, ty: 2.1, tz: TWZ, dist: 14.4, az: -4, el: 6 }, "power2.inOut");
    camU(p5t + 1.8, cEnd - p5t - 2.4, { az: 4, dist: 13.4 }, "sine.inOut");
    lab3("<small>Indonesia</small><b>" + F("palm_tanks").IDN[0] + "% → " + F("palm_tanks").IDN[1] + "%</b>", TWX[0], QT + 4.2, TWZ, p5t + 0.3, cEnd - 0.4, "warm up plate nw t28", { w: 260, dy: -8 });
    lab3("<small>Malaysia</small><b>" + F("palm_tanks").MYS[0] + "% → " + F("palm_tanks").MYS[1] + "%</b>", TWX[1], QT + 4.2, TWZ, p5t + 0.3, cEnd - 0.4, "up plate nw t28", { w: 260, dy: -8 });
    tl.to(PQ, { toll: 0, duration: 0.5 }, cEnd - 0.2); tl.to(PQ, { tw: 0, join: 0, rise: 0, duration: 0.5 }, cEnd + 0.3);
  }

  // ═════════════ 9 · Fuel and rice ═════════════
  // (DIRECTION.md section 3, chapter 9; bought.3 and bought.6 are cut.) bought.1: an oil tanker ties up, blue-lit; the bill as a column
  // of coins rises and falls as the years run. bought.2: seventeen year tiles, a price tag or a tanker on each, the larger lit; then
  // two tankers drawn to length. bought.4: a ship of rice sacks; lit bars, one a year; the sacks pile high in 2024. bought.5s, in
  // short: the two tankers and the rice bars. No lamp lights in this chapter.
  {
    const c0 = BEG("bought"), b1 = at("bought.1"), b2 = at("bought.2"), b4 = at("bought.4"), b5 = at("bought.5s"), cEnd = END("bought");
    chapKick("bought", b1 + 1.6);
    // ── bought.1: the arriving berth: the tanker ties up; the bill of coins ──
    tl.to(QS, { wdoor: 0, duration: 0.3 }, c0); tl.set(PQ.poles, { 2: 0, 3: 0 }, c0);
    camU(c0 - 0.2, 2.6, { tx: 5.4, ty: 1.5, tz: 0.4, dist: 12, az: 10, el: 15, shiftX: 0, shiftY: 0 }, "power2.inOut");
    camU(c0 + 2.5, b2 - c0 - 2.8, { az: 4, dist: 11.7 }, "sine.inOut");
    tl.set(PQ, { billOn: 1, bill: 0 }, c0 + 0.4);
    tl.to(PQ, { tkA: 1, duration: 2.2, ease: "power2.out" }, b1 - 0.6);
    const BY = F("oil_bill_by_year"), BYR = Object.keys(BY).map(Number), tB0 = b1 + 0.6, step = 0.34;
    tl.to(PQ, { bill: BY[BYR[0]] / 1000, duration: 0.6, ease: "power2.out" }, tB0 - 0.5);
    BYR.slice(1).forEach((y, k) => tl.to(PQ, { bill: BY[y] / 1000, duration: 0.3, ease: "power1.inOut" }, tB0 + 0.2 + (k + 1) * step));
    const yrB = box(scene(b1, b2, "cut"), "datestamp yr-big", "<small>Year</small>", LX, 430, 300); on(yrB, b1 + 0.3, b2 - 0.3);
    steps(el("div", "tk", yrB), BYR, BYR.map((y, k) => (k ? tB0 + 0.2 + k * step : tB0)), b2 - 0.3);
    tag(scene(b1, b2, "cut"), "The oil bill", "crude oil and oil products bought from abroad<br><em>a coin: US$1 billion, in each year’s dollars</em>", LX, 150, b1 + 0.8, b2 - 0.3, { cls: "plate t28 blk", w: 640 });
    tag(scene(b1 + 2, b2, "cut"), "", "oil and gas: bought more than sold in every year since " + F("oilgas_deficit_since") + " (BPS)", LX, 310, b1 + 3.0, b2 - 0.3, { cls: "plate t28", w: 640 });
    credit(b1 + 0.5, b2 - 0.2, F("page_bps") + " · oil and gas trade by value", { x: RX, anchor: "end" });
    // ── bought.2: the seventeen tiles; then the two tankers ──
    const tBut = wx("bought.2", "But", -0.25);
    tl.to(PQ, { billOn: 0, duration: 0.01 }, b2 + 0.4); tl.to(PQ, { tkA: 0, duration: 0.8, ease: "power2.in" }, b2 - 0.4);
    camU(b2 - 0.6, 1.9, { tx: TLX0 + 4 * TLP - 0.1, ty: 0.7, tz: TLZ - 0.5, dist: 11.4, az: 0, el: 32 }, "power2.inOut");
    camU(b2 + 1.4, tBut - b2 - 1.8, { az: 2, dist: 11.2 }, "sine.inOut");
    tl.to(PQ, { tilesOn: 1, duration: 0.7, ease: "power2.out" }, b2 - 0.5); tl.to(PQ, { tiles: 17, duration: 4.6, ease: "none" }, b2 + 0.1);
    const YR = Array.from({ length: F("tr2b_n_years") }, (_, k) => F("tr2b_y0") + k);
    YR.forEach((y, k) => lab3(String(y), TLX0 + (k % 9) * TLP, QT + 0.1, TLZ - (k < 9 ? TLR : 0) + 0.5, b2 + 0.1 + (k + 0.4) * 0.26, tBut - 0.3, "nm t28", { w: 90, dy: -2 }));
    tag(scene(b2, tBut, "cut"), "What moved the bill that year", "price tag: a change in prices · tanker: a change in the amount bought", LX, 150, b2 + 0.4, tBut - 0.3, { w: 640, cls: "plate t28" });
    credit(b2 + 0.4, tBut - 0.2, F("page_bps") + " · oil and gas trade");
    tl.to(PQ, { tilesOn: 0, duration: 0.7, ease: "power2.in" }, tBut);
    tl.to(PQ, { tkA: 1, tkB: 1, duration: 1.8, ease: "power2.out" }, tBut + 0.3);
    // (square to the line the two lie on, so both are the same distance away: their lengths on screen are in proportion)
    camU(tBut - 0.2, 2.2, { tx: (TKX[0] + TKX[1] + TK1) / 2, ty: 0.9, tz: TKZ, dist: 15.2, az: 0, el: 20, shiftX: 0, shiftY: 0 }, "power2.inOut");
    camU(tBut + 2.2, b4 - tBut - 3.0, { dist: 14.6, el: 23 }, "sine.inOut");
    lab3("<small>" + F("whole_from") + "</small><b>" + Math.round(F("kt_from") / 1000) + " million tonnes</b>", TKX[0] + TK0 / 2, QT + 1.5, TKZ, wx("bought.2", "35", -0.2), b4 - 0.3, "up plate nw t28", { w: 280, dy: -8 });
    lab3("<small>" + F("whole_to") + "</small><b>" + Math.round(F("kt_to") / 1000) + " million tonnes</b>", TKX[1] + TK1 / 2, QT + 1.5, TKZ, wx("bought.2", "55", -0.2), b4 - 0.3, "up plate nw t28", { w: 280, dy: -8 });
    tag(scene(tBut, b4, "cut"), "", F("whole_from") + " to " + F("whole_to") + ": more bought added US$" + p1(F("whole_v") / 1000) + " billion; prices took US$" + p1(-F("whole_p") / 1000) + " billion off<br>the bill itself: US$" + p1(BY[F("whole_from")] / 1000) + " → " + p1(BY[F("whole_to")] / 1000) + " billion; the two effects overlap by US$" + p1(-F("whole_rem") / 1000) + " billion", LX, 714, wx("bought.2", "grew:", 0.4), b4 - 0.3, { w: 1280, cls: "plate t28 nobal" });
    credit(tBut + 0.2, b4 - 0.2, F("page_bps") + " · oil and gas trade by weight", { x: RX, anchor: "end" });
    // ── bought.4: a ship of rice sacks at the same berth; the lit bars; the sacks on the quay ──
    tl.to(PQ, { tkA: 0, tkB: 0, duration: 0.8, ease: "power2.in" }, b4 - 0.6);
    tl.to(QS.shipR, { lights: 0.35, duration: 0.2 }, b4 - 0.6);
    tl.set(QS.shipR, { x: 22 }, b4 - 0.3); tl.to(QS.shipR, { x: 0, duration: 1.4, ease: "power2.out" }, b4 - 0.2);
    paint("R", 0, 100, { vis: 1, dark: 0, tone: 0.5, open: 1, cargo: CG.sacks }, b4 - 0.3, 0.02);
    camU(b4 - 0.6, 1.8, { tx: 11.2, ty: 1.3, tz: -1.0, dist: 12.4, az: -10, el: 25, shiftX: 0, shiftY: -0.1 }, "power2.inOut");
    camU(b4 + 1.3, b5 - b4 - 1.8, { az: 4, dist: 12 }, "sine.inOut");
    const RB = F("rice_by_year"), RY = Object.keys(RB).map(Number), RH = 2.5 / F("rice_peak"), tGrow = b4 + 0.6;
    const rbar = addU({ kind: "bars", x: 0, y: QT, z: 0, bars: RY.map((y, k) => ({ x: RICEX0 + k * RICEP, z: RICEZ, w: 0.5, d: 0.5, h: RB[y] * RH, style: "rkCoral", grow: 0 })) }, b4 - 0.3, cEnd + 0.4);
    const t24 = wx("bought.4", "2024,", -0.6), t25 = wx("bought.4", "2025", -0.4);
    RY.forEach((y, k) => tl.to(rbar.bars[k], { grow: 1, duration: 0.7, ease: "power2.out" }, F("rice_base_years").includes(y) ? tGrow + k * 0.3 : y === F("rice_peak_year") ? t24 - 0.2 : y === F("rice_last_year") ? t25 - 0.2 : t24 - 1.0));
    lab3("<small>" + RY[0] + "–" + F("rice_base_years")[3] + "</small><b>about " + p1(F("rice_base") / 1e6) + " million tonnes a year</b>", RICEX0 + 1.1, QT + 0.7, RICEZ, tGrow + 1.4, t25 + 0.3, "up plate nw t28", { w: 440, dy: -10 });
    lab3("<small>" + (F("rice_base_years")[3] + 1) + "</small><b>" + p1(F("rice_2023") / 1e6) + "</b>", RICEX0 + 4 * RICEP, QT + F("rice_2023") * RH + 0.15, RICEZ, t24 - 0.6, b5 - 0.2, "warm up plate nw t28", { w: 130, dy: -8 });
    lab3("<small>" + F("rice_peak_year") + "</small><b>" + p1(F("rice_peak") / 1e6) + " million tonnes</b>", RICEX0 + 5 * RICEP, QT + F("rice_peak") * RH + 0.15, RICEZ, t24 + 0.1, b5 - 0.2, "warm up plate nw t28", { w: 290, dy: -8 });
    lab3("<small>" + F("rice_last_year") + "</small><b>" + (F("rice_last") / 1e6).toFixed(2) + "</b>", RICEX0 + 6 * RICEP, QT + F("rice_last") * RH + 0.15, RICEZ, t25 + 0.1, b5 - 0.2, "warm up plate nw t28", { w: 130, dy: -8 });
    tl.to(PQ, { sacks: F("rice_base") / 1e5, duration: 0.8, ease: "none" }, tGrow); tl.to(PQ, { sacks: F("rice_2023") / 1e5, duration: 0.6 }, t24 - 1.0); tl.to(PQ, { sacks: F("rice_peak") / 1e5, duration: 1.2, ease: "none" }, t24 - 0.2); tl.to(PQ, { sacks: F("rice_last") / 1e5, duration: 1.0, ease: "power1.in" }, t25 - 0.2);
    RY.forEach((y, k) => lab3("’" + String(y).slice(2), RICEX0 + k * RICEP, QT + 0.1, RICEZ + 0.38, b4 + 0.9, b5 - 0.2, "nm t28", { w: 70, dy: 2 }));
    credit(b4 + 0.4, b5 - 0.2, F("page_bps") + " · rice imports, by weight", { x: RX, anchor: "end" });
    // ── bought.5s, in short: the two tankers and the rice bars; a slow circle, then a hold ──
    inShort("bought.5s", cEnd + 0.2);
    tl.to(QS.shipR, { x: 60, duration: 1.0, ease: "power2.in" }, b5 - 0.5); paint("R", 0, 100, { vis: 0 }, b5 - 0.2, 0.05);
    tl.to(PQ, { tkA: 1, tkB: 1, duration: 1.4, ease: "power2.out" }, b5 - 0.2);
    camU(b5 - 0.4, 2.2, { tx: 7.9, ty: 1.3, tz: 0.8, dist: 18.5, az: -6, el: 19, shiftY: 0 }, "power2.inOut");
    camU(b5 + 2.0, cEnd - b5 - 2.2, { az: 5, dist: 16.6 }, "sine.inOut");
    tl.to(PQ, { tkA: 0, tkB: 0, sacks: 0, duration: 0.4 }, cEnd + 0.6); tl.to(PQ, { tilesOn: 0, duration: 0.1 }, cEnd);
  }

  // ═════════════ 10 · The numbers in the debate ═════════════
  // (DIRECTION.md section 3, chapter 10; said.6 is cut.) The gauging shed at the quay's west end. said.1: tags in five equal groups
  // under equal plaques (drawn as equal bundles: their sizes are not shown), the camera passing at one speed. said.2: one wire, in
  // order of date; the gauge with its 5% margin of light. said.3: the 27 that could be scored come forward: 18 take a teal clip with
  // the name of the count, 9 a white one, "record beside, no verdict". said.4: two teal-clipped tags, billions apart; the gates.
  // said.5: three counting gates and their bars, 2025. said.7, in short: the wire of 27 and the gates behind. Nothing marks who is on
  // which tag; no group has the light, the centre or the last word.
  {
    const c0 = BEG("said"), d1 = at("said.1"), d2 = at("said.2"), d3 = at("said.3"), d4 = at("said.4"), d5 = at("said.5"), d7 = at("said.7"), cEnd = END("said");
    const plaque = (lines, x, z, t0, t1, d, o) => { const w = 0.238 * d; return board(lines, Object.assign({ x, y: QT + 0.05 + w / 10.4, z, w, h: w / 5.2, depth: 0.05, tilt: 6, bg: "#0E1A24", fg: "#DCE6EF" }, o || {}), t0, t1); };
    chapKick("said", d1 + 1.6);
    // the shed, where the camera turns to after the rice (the same turn bought.6 would have made)
    tl.set(PQ, { shed: 1, grp: 1, wire: 0, jt: -1, rows: 0, gauge: 0, gz: 0, duo: 0, big: 0, turn: 0 }, c0 - 0.6);
    tl.set(QS.gate, { on: 0 }, c0); tl.set(QS.tags, { on: 0 }, c0);
    tl.set(QS.shipL, { x: -40 }, c0 - 0.3); paint("L", 0, 100, { vis: 0 }, c0 - 0.3, 0.02); tl.set(PQ.poles, { 0: 0, 1: 0 }, c0 - 0.3); tl.set(QS.crane.R, { dx: 22 - CRX.R }, c0 - 0.1); tl.set(QS.crane.L, { dx: 26 - CRX.L }, c0 - 0.1);   // (the leaving ship, its lamps and both cranes away; the poles at the shed out)
    // ── said.1: into the shed; along the five groups at one speed, the angle turning as the camera goes; then all five, whole and equal ──
    camU(c0 - 0.4, 2.6, { tx: SH.cx - 0.6, ty: 2.2, tz: -4.0, dist: 12.5, az: -16, el: 7, shiftX: 0, shiftY: 0 }, "power2.inOut");
    camU(c0 + 2.2, 3.5, { tx: GRX[0] + 0.75, ty: 2.28, tz: GRZ, dist: 5.4, az: 20, el: 5 }, "sine.inOut");
    const tPan = wx("said.1", "from", -0.5), tPan1 = wx("said.1", "companies.", -0.05);
    camU(tPan, tPan1 - tPan, { tx: GRX[4] - 0.75, az: -20 }, "none");
    camU(tPan1, 0.8, { tx: SH.cx, ty: 2.1, tz: GRZ, dist: 8.6, az: 0, el: 3 }, "power2.inOut");
    tag(scene(d1, d2, "cut"), F("n_claims") + " claims", "each checked against a saved copy of its source · five groups, drawn the same size", LX, 770, wx("said.1", "hundred", 0.1), d2 - 0.1, { cls: "plate t28", w: 1120 });
    // ── said.2: the boards go; the tags hang on one wire that folds back through the shed, in order of date; then the rule, at the gauge ──
    tl.to(PQ, { wire: 1, duration: 2.8, ease: "none" }, d2 + 0.1); tl.to(PQ, { grp: 0, duration: 1.1, ease: "power2.in" }, d2 + 0.25);
    camU(d2 + 0.1, 2.6, { tx: SH.cx + 0.1, ty: 2.5, tz: -5.2, dist: 8.9, az: 20, el: 4 }, "sine.inOut");
    camU(d2 + 2.7, 1.5, { az: 12, dist: 8.5 }, "sine.inOut");
    const CD = F("claims_dates");
    lab3(CD[0], -21.45, QT + 3.1, -6.6, d2 + 2.6, d2 + 4.3, "up plate nw t28", { w: 340, dx: -10, dy: -14 });
    lab3(CD[CD.length - 1], -15.05, QT + 1.72, -4.9, d2 + 2.8, d2 + 4.3, "up plate nw t28", { w: 280, dx: -160, dy: 28 });
    const tFig = wx("said.2", "figure", -0.5), tIn = wx("said.2", "within", -0.5);
    tl.to(PQ, { gauge: 1, duration: 0.6 }, tFig - 0.2);
    camU(tFig - 0.5, 1.6, { tx: GGP[0] + 0.1, ty: 2.02, tz: GGP[2], dist: 3.3, az: -17, el: 6 }, "power2.inOut");
    camU(tFig + 1.2, d3 - tFig - 1.4, { az: 11, dist: 3.0, el: 4 }, "sine.inOut");
    tl.to(PQ, { gz: 1, duration: 1.5, ease: "none" }, tIn);
    lab3("<small>the slot</small><b>a BPS count for the same year</b>", GGP[0] - 0.17 * GGS, QT + 1.95, GGP[2] + 0.1, tIn + 0.2, d3 - 0.2, "up plate nw t28", { w: 480, dx: -600, dy: -20 });
    lab3("<b>" + F("claims_rule_pct") + "%</b> either side", GGP[0] + 0.17 * GGS, QT + 1.3, GGP[2] + 0.1, wx("said.2", "5", -0.2), d3 - 0.2, "up plate nw t28", { w: 260, dx: 90, dy: -20 });
    credit(d2 + 0.4, d3 + 0.2, F("page_bps") + " · exports by HS code");
    // ── said.3: the 27 that could be scored, one after another through the gauge: the first three one at a time, then an even rhythm; a clip on each ──
    tl.to(PQ, { gz: 2, duration: 0.5 }, d3 - 0.1); tl.to(PQ, { rows: 1, duration: 0.2 }, d3 - 0.1);
    const tJ = d3 + 0.35; tl.fromTo(PQ, { jt: 0 }, { jt: JTOTAL, duration: JTOTAL, ease: "none", immediateRender: false }, tJ);
    camU(d3 - 0.05, 2.9, { tx: GGP[0] - 0.7, ty: 2.0, tz: GGP[2], dist: 4.6, az: 12, el: 5 }, "sine.inOut");
    tl.to(PQ, { wup: 1, duration: 1.4, ease: "sine.inOut" }, tJ + 3 * JT0 - 0.2);
    camU(tJ + 3 * JT0 - 0.35, 1.7, { tx: -18.5, ty: 1.72, tz: -3.3, dist: 8.2, az: 13, el: 5 }, "power2.inOut");
    camU(tJ + 3 * JT0 + 1.4, d4 - tJ - 3 * JT0 - 1.8, { az: -7, dist: 7.9 }, "sine.inOut");
    tag(scene(d3, d4, "cut"), "", F("claims_entries") + " figures in " + F("n_claims") + " claims: " + F("claims_nickel") + " are nickel export values; " + F("claims_scored") + " name their year or years and can be scored", 1270, 704, d3 + 3.4, d4 - 0.2, { cls: "plate t28", w: 540 });
    // (two legends, the same size and weight)
    const m3 = scene(d3 + 2, d4, "cut"), leg = (cls, txt, x, t) => on(box(m3, "leg27 " + cls, "<i></i>" + txt, x, 770, 500), t, d4 - 0.1, { y: 10, in: 0.35 });
    leg("teal", F("n_match") + " match a BPS count", LX, wx("said.3", "match.", 0.1)); leg("wht", F("n_beside") + " · record beside, no verdict", LX + 620, wx("said.3", "record", -0.1));
    credit(d3 + 0.3, d4 - 0.1, F("page_bps") + " · exports by HS code");
    // ── said.4: the two matching figures for 2025 come forward, billions apart; then the two gates ──
    const tGate = wx("said.4", "counted", -0.3);
    tl.to(PQ, { duo: 1, duration: 1.2, ease: "none" }, d4 + 0.1);
    camU(d4 - 0.1, 1.6, { tx: SH.cx, ty: 2.15, tz: -2.35, dist: 4.9, az: -15, el: 5 }, "power2.inOut");
    camU(d4 + 1.5, tGate - d4 - 1.7, { az: 2, dist: 4.7 }, "sine.inOut");
    const bn = (v) => p1(v / 1e9).replace(/\.0$/, "");     // (as each was quoted: no decimal added)
    F("tags_duo").forEach((k, q) => lab3("<b>US$" + bn(F("tags_27")[k].usd) + " billion</b>", SH.cx - 0.85 + q * 1.75, QT + 2.02, -2.28, d4 + 1.2 + q * 0.2, tGate - 0.1, "big2 plate nw", { w: 260, dy: -18 }));
    lab3("<small>2025</small>nickel exports, as quoted".replace("2025", F("year")), SH.cx, QT + 1.2, -2.3, d4 + 1.0, tGate - 0.1, "up plate nw t28", { w: 400, dy: -16 });
    tl.to(PQ, { gates: 1, duration: 1.0, ease: "power2.out" }, tGate - 0.4);
    camU(tGate - 0.2, 1.8, { tx: -12.0, ty: 1.4, tz: -2.6, dist: 9.0, az: -2, el: 12 }, "sine.inOut");
    tl.to(PQ, { big: 1, duration: 1.6, ease: "sine.inOut" }, tGate - 0.1); tl.set(PQ, { duo: 0 }, tGate + 2.2);      // (the two tags go from the shed to their gates in one move)
    // ── said.5: 2025: the gates, the goods through them, the bars on one scale ──
    const CHV = F("ch75_2025") / 1e9, CNV = F("chain_2025") / 1e9, C3V = F("chain72_2025") / 1e9;
    tl.to(PQ, { fill: 0.4, duration: 0.8 }, d5 - 0.5); tl.to(PQ, { fill: 1, duration: 0.8 }, d7 - 0.6);
    camU(d5 - 0.3, 2.0, { tx: -11.6, ty: 1.7, tz: -2.2, dist: 12.8, az: -13, el: 13 }, "power2.inOut");
    camU(d5 + 1.8, wx("said.5", "chain,", -0.5) - d5 - 1.8, { az: -8, dist: 12.5 }, "sine.inOut");
    run(PQ, "flow", d5, d7 + 2);
    tl.to(PQ, { gateF: 1, duration: 0.3 }, d5 + 0.2);
    tl.to(QS, { clock: 1, duration: 0.4 }, d5 - 0.3);
    const clk = label3d("studio", "", { x: CLK[0], y: CLK[1] + CLKF, z: CLK[2] + 0.27, dx: -42, dy: -15 }, d5 + 0.1, wx("said.5", "34.6", -0.2), { cls: "clockyr", w: 84 }); steps(clk, [F("year")], [d5 + 0.1]);
    const t97 = wx("said.5", "9.7", -0.6), t34 = wx("said.5", "34.6", -0.6), t38 = end("said.5", 0.4);
    const gb = [["bar1", GBX[0], CHV, t97], ["bar2", GBX[1], CNV, t34]].map(([k, x, v, t]) => { const b = addU({ kind: "bars", x: 0, y: QT, z: 0, bars: [{ x, z: GBZ, w: GBW, d: GBW, h: v * GBH, style: "rkCoral", grow: 0 }] }, d5 - 0.2, cEnd + 0.4); tl.to(b.bars[0], { grow: 1, duration: 1.1, ease: "power2.out" }, t); return b; });
    lab3("<small>nickel and nickel articles</small><b>US$" + p1(CHV) + " billion</b>", GBX[0], QT + Math.max(1.95, CHV * GBH + 0.2), GBZ, t97 + 0.7, d7 - 0.2, "warm up plate nw t28", { w: 340, dx: -230, dy: -8 });
    lab3("<small>the whole nickel chain, with ore</small><b>US$" + p1(CNV) + " billion</b>", GBX[1], QT + CNV * GBH + 0.2, GBZ, t34 + 0.7, d7 - 0.2, "warm up plate nw t28", { w: 440, dx: -330, dy: -8 });
    tl.to(PQ, { third: 1, duration: 0.8 }, t34 + 0.8);
    lab3("<small>with all iron and steel</small><b>US$" + p1(C3V) + " billion</b>", GBX[2], QT + C3V * GBH + 0.2, GBZ, t34 + 1.1, d7 - 0.2, "up plate nw t28", { w: 320, dy: -8 });
    tl.to(QS, { clk: 0, duration: 0.3 }, t34 + 0.1); tl.set(QS, { clk: 1 }, cEnd);      // (the tower goes as the third bar comes: its label stood across it)
    tag(scene(t34, d7, "cut"), "", F("match_all_steel") + " of the " + F("n_match") + " match only with all iron and steel counted in", LX, 150, t34 + 0.9, d7 - 0.2, { cls: "plate t28", w: 480 });
    // (the plaque stands on the quay, left of the gates; it goes as the two tags come)
    const tB3 = wx("said.5", "chain,", -0.1);
    plaque(["BPS, exports", "by HS code"], -15.35, -0.8, d5 + 1.5, tB3 - 0.2, 11.6, { rot: -10 });
    // the clips turn (CUT 6): said.4's two tags, the two figures for 2025 that match, hang one at each of the gates whose count they match; the
    // clip turns; a short name under the gate. The third gate has no tag
    camU(tB3 - 0.3, 1.7, { tx: -10.9, ty: 1.35, tz: -1.8, dist: 11.8, az: -5, el: 9 }, "power2.inOut");
    tl.to(PQ, { turn: 1, duration: 0.9, ease: "power2.inOut" }, tB3 + 1.1);
    ["matches: nickel<br>and nickel articles", "matches: the nickel<br>chain, with ore"].forEach((nm, g) => lab3(nm, GTX[g], QT + 0.02, GTZ + 1.75, tB3 + 1.4 + g * 0.15, d7 - 0.15, "hold3 plate nw", { w: 330, dy: 4 }));
    credit(d5, d7 + 0.2, F("page_bps") + " · exports by HS code, " + F("year"), { x: RX, anchor: "end" });
    // ── said.7, in short: the wire of 27, the gates behind ──
    inShort("said.7", cEnd + 0.2);
    tl.to(PQ, { big: 0, duration: 0.8, ease: "power2.inOut" }, d7 - 0.3); tl.to(QS, { clock: 0, duration: 0.4 }, d7 - 0.2);
    gb.forEach((b) => tl.to(b.bars[0], { grow: 0, duration: 0.5 }, d7 - 0.4)); tl.to(PQ, { gateF: 0, duration: 0.3 }, d7 - 0.5);
    camU(d7 - 0.6, 2.2, { tx: -17.2, ty: 2.3, tz: -3.0, dist: 11.6, az: 8, el: 6 }, "power2.inOut");
    camU(d7 + 1.8, cEnd - d7 - 2.0, { az: -2, dist: 10.2 }, "sine.inOut");
    tag(scene(d7, cEnd + 0.2, "cut"), "", "every claim, with who said it and when: openstudy.id/trade", LX, 156, wx("said.7", "18", -0.2), cEnd, { w: 560, cls: "plate t28" });
    tl.to(PQ, { shed: 0, gates: 0, gateF: 0, third: 0, rows: 0, wire: 0, wup: 0, gauge: 0, duration: 0.5 }, cEnd + 0.9); tl.set(PQ.poles, { 0: 1, 1: 1, 2: 1, 3: 1 }, cEnd + 1.4);
  }

  // ═════════════ 11 · The answer ═════════════
  // (DIRECTION.md section 3, chapter 11.) close.1: the quay at dusk and the search box with the title question. close.2: both decks
  // from above, the 38 and the 44 lit and named, the lane to China. close.3: the mast and the plaque of the question with the page's
  // words; the lamps as they were left; the balance and the rack behind; no lamp for the question itself. close.4: the fifth lamp
  // dark; four grey outlines named as they are said. close.5: the hopeful fact: 39, then 84 clear tanks of a hundred. close.6: the
  // look-up, from the Earth. close.7: the end card. Nothing cheers.
  {
    const c0 = BEG("close"), c1 = at("close.1"), c2 = at("close.2"), c3 = at("close.3"), c4 = at("close.4"), c5 = at("close.5"), c6 = at("close.6"), c7 = at("close.7"), cEnd = END("close");
    const plaque = (lines, x, z, t0, t1, d, o) => { const w = 0.238 * d; return board(lines, Object.assign({ x, y: QT + 0.05 + w / 10.4, z, w, h: w / 5.2, depth: 0.05, tilt: 6, bg: "#0E1A24", fg: "#DCE6EF" }, o || {}), t0, t1); };
    chapKick("close", c1 + 1.6);
    const XC = F("x_containers"), MC = F("m_containers");
    // ── close.1: the quay at dusk, both ships lit; the search box ──
    tl.set(QS.shipL, { x: 0 }, c0 - 0.5); tl.set(QS.shipR, { x: 0 }, c0 - 0.4); tl.set(QS.crane.R, { dx: 22 - CRX.R }, c0 - 0.2); tl.set(QS.crane.L, { dx: 26 - CRX.L }, c0 - 0.2); tl.to(QS, { wdoor: 0, duration: 0.3 }, c0); paint("R", 0, 100, { vis: 1, dark: 0, tone: 0.2, open: 0, cargo: CG.none }, c0 - 0.4, 0.05); paint("L", 0, 100, { vis: 1, dark: 0, tone: 0.2, open: 0, cargo: CG.none }, c0 - 0.4, 0.05);
    tl.set(PQ, { shed: 0 }, c0 + 0.2);
    camU(c0 - 0.2, 2.6, { tx: 0.6, ty: 1.6, tz: -0.6, dist: 27, az: 2, el: 8.5, shiftX: 0.27, shiftY: -0.04 }, "power2.inOut");
    camU(c0 + 2.6, c2 - c0 - 2.8, { az: -2, dist: 26, shiftX: 0.27 }, "sine.inOut");
    tl.to(U, { night: 0.62, duration: 0.8 }, c0);
    const mq = scene(c1 - 0.4, c2 - 0.1, "cut"), bq = box(mq, "sask recap", "", LX, 130, 1090);
    bq.style.setProperty("--k", (29 / 42).toFixed(4));
    el("div", "sask-lab", bq, "<i></i><span>What people ask</span>");
    el("div", "sask-q", el("div", "sask-bar", bq, LENS("#d8d0c2"))).textContent = curly(F("title"));
    tl.fromTo(bq, { autoAlpha: 0, y: 18 }, { autoAlpha: 1, y: 0, duration: 0.5, ease: "power3.out" }, c1 - 0.3); tl.to(bq, { autoAlpha: 0, duration: 0.4 }, c2 - 0.5);
    // ── close.2: both decks from above, lit and named, the lane to China ──
    const XB = [[0, XC[0]], [XC[0], XC[0] + XC[1]], [XC[0] + XC[1], XC[0] + XC[1] + XC[2]]], MB = [[0, MC[0]], [MC[0], MC[0] + MC[1]], [MC[0] + MC[1], MC[0] + MC[1] + MC[2]]];
    const tFu = wx("close.2", "fuels,", -0.2, 1), tPa = wx("close.2", "palm", -0.2), tSt = wx("close.2", "steel.", -0.2), tBu = wx("close.2", "buys", -0.3), tCh = wx("close.2", "China", -0.2);
    tl.to([QS.shipL, QS.shipR], { lights: 0.12, duration: 0.6 }, c2 - 0.2); tl.to(QS, { bloomK: 0.34, duration: 0.6 }, c2 - 0.2); tl.to(QS, { bloomK: 0.7, duration: 0.8 }, c3 - 0.2);
    camU(c2 - 0.6, 1.8, { tx: 0, ty: 0.8, tz: 5.5, dist: 30.2, az: 0, el: 87, shiftX: 0, shiftY: 0 }, "power2.inOut");
    camU(c2 + 1.2, c3 - c2 - 1.7, { dist: 29.4, az: 0, tz: 5.2 }, "sine.inOut");
    const kinds = [[CG.coal, CG.palm, CG.coils], [CG.tanks, CG.machines, CG.screens]];
    XB.forEach((b, k) => paint("L", b[0], b[1], { cargo: kinds[0][k], tone: 1, open: 1, dark: 0 }, [tFu, tPa, tSt][k], 0.5));
    MB.forEach((b, k) => paint("R", b[0], b[1], { cargo: kinds[1][k], tone: 1, open: 1, dark: 0 }, tBu + 0.3 + k * 0.55, 0.5));
    const midS = (side) => (a, b) => { let x = 0, z = 0; for (let s = a; s < b; s++) { const p = slotW(side, s); x += p[0]; z += p[2]; } return [x / (b - a), DECKY + CHT + 0.15, z / (b - a)]; };
    // (each name under the ship, a line from it to its own block)
    const pickS = (b, bay) => { let best = b[0]; for (let q = b[0]; q < b[1]; q++) if (Math.abs(q % 10 - bay) < Math.abs(best % 10 - bay)) best = q; return best; };
    const nmB = (side, nm, b, bay, t, w, cls) => { const P = slotW(side, pickS(b, bay)), dy = (SHZ + 2.85 - P[2]) * 66; lab3(leader(-w / 2, dy, w / 2, 6), P[0], DECKY + CHT + 0.1, P[2], t, c3 - 0.3, "nmx nw", { w, dx: -w / 2, dy }); lab3("<span class=\"pl\">" + nm + "</span>", P[0], 0.1, SHZ + 3.0, t, c3 - 0.3, cls + " nmx nw t28", { w: { fuels: 108, "palm oil": 140, steel: 106, machines: 158, electronics: 190 }[nm], dy: 0 }); };
    ["fuels", "palm oil", "steel"].forEach((nm, k) => nmB("L", nm, XB[k], [1, 5, 8][k], [tFu, tPa, tSt][k] + 0.3, 130, "warm plb"));
    ["fuels", "machines", "electronics"].forEach((nm, k) => nmB("R", nm, MB[k], [8, 5, 1][k], tBu + 0.6 + k * 0.55, 136, "blue plb"));
    lab3("<b>" + Math.round(F("x_three_pct")) + "% of exports</b>", -SHX, 0.1, SHZ + 4.7, tSt + 0.4, c3 - 0.3, "warm up plate nw t28", { w: 300, dy: 0 });
    lab3("<b>" + Math.round(F("m_three_pct")) + "% of imports</b>", SHX, 0.1, SHZ + 4.7, tBu + 2.0, c3 - 0.3, "blue up plate nw t28", { w: 300, dy: 0 });
    tl.to(QS, { lane: 1, duration: 1.0 }, tCh - 0.4); tl.to(QS, { lane: 0, duration: 0.8 }, c3 + 0.2);
    lab3("China", 0, 0.05, 8.35, tCh, c3 - 0.2, "nm plate nw t28", { w: 150, dy: 4 });
    credit(c2 + 0.3, c3 - 0.2, F("page_bps") + " · customs records");
    // ── close.3: the mast, the question's plaque, the lamps as they were left; the balance and the rack behind ──
    // (the balance, the rack of hats back while the camera is above the decks; the lamps keep their light)
    tl.set(NK, { bal: 1, tilt: 0.24 * Math.log(F("r_2025")) / Math.log(4), oreL: 1, oreK: F("ore_mt_2025") / F("ore_mt_2023"), prodR: 1, yp: 0, rack: 1, hats: F("jobs_hats")[1], grey: 0 }, c2 + 2.4);
    tl.to(QS.shipR, { x: 7, duration: 2.0, ease: "sine.inOut" }, c3 - 0.5); tl.to(QS.shipL, { x: -5, duration: 2.0, ease: "sine.inOut" }, c3 - 0.5); tl.set(QS, { clk: 0 }, c3 + 0.9);      // (both ships draw off along the quay: neither bridge stands before the balance or the rack)
    tl.to([QS.shipL, QS.shipR], { lights: 0.35, duration: 1.0 }, c3 + 0.2);                // (their lamps low: no flare beside the mast)
    // (a small board to one side keeps the question and its scope once they have been said; no word on it is being said while it stands)
    tl.to(PQ, { sign: 1, duration: 0.9, ease: "power2.out" }, wx("close.3", "After", 0)); tl.to(PQ, { sign2: 1, duration: 0.5 }, wx("close.4", "So", -0.1)); tl.to(PQ, { sign: 0, duration: 0.4 }, c5 - 0.2);      // (then the study's own limit, to the line's end)
    // (each lamp's words as the line reaches what it answers)
    const L3 = ['<span class="w">mostly more nickel</span>', 'worth more than the ore: <span class="y">yes</span><br>by how much: <span class="fr">uncertain</span>', 'batteries: <span class="y">yes</span>', 'jobs in the survey: <span class="y">yes</span>'];
    const tL3 = [wx("close.3", "answer", 0.1), wx("close.3", "worth", -0.1), wx("close.3", "Factory", -0.9), wx("close.3", "jobs", -0.1)];
    L3.forEach((h, i) => { const w = [300, 420, 240, 340][i]; lab3(h, ...LAMPP(i), tL3[i], c4 + 3, "lampans right plate nw t28", { w, dx: -(w + [52, 70, 52, 52][i]), dy: [-22, -34, -22, -22][i] }); });
    // (down the mast, lamp by lamp, as each answer is said; then west, the rack of hats behind)
    camU(c3 - 0.4, 2.2, { tx: 1.4, ty: 4.5, tz: -2.2, dist: 14.6, az: 4, el: 5, shiftX: 0, shiftY: 0 }, "power2.inOut");
    camU(c3 + 1.9, tL3[1] - c3 - 2.4, { dist: 13.8 }, "sine.inOut");
    camU(tL3[1] - 0.6, 2.4, { tx: 1.0, ty: 3.9, dist: 14.4, az: 0 }, "sine.inOut");
    camU(tL3[2] - 0.8, 2.6, { tx: -1.2, ty: 3.35, dist: 14.8, az: -6 }, "sine.inOut");
    camU(tL3[2] + 1.9, c4 - tL3[2] - 2.4, { tx: -2.0, dist: 14.2 }, "sine.inOut");
    tag(scene(tL3[3], c5, "cut"), "", "all manufacturing, not only nickel plants · " + F("jobs_y0") + " to " + F("jobs_y1"), 1330, 736, tL3[3] + 0.4, c4 + 3, { cls: "plate t28", w: 500 });
    // ── close.4: the fifth lamp dark; four grey outlines named as they are said ──
    lab3('profits: <span class="g">not tested</span>', ...LAMPP(4), c4 + 0.4, c5 - 0.2, "lampans right plate nw t28", { w: 300, dx: -352, dy: -22 });
    camU(c4 - 0.2, 2.2, { tx: 0.8, ty: 2.75, tz: -2.2, dist: 17.2, az: -3, el: 6 }, "power2.inOut");
    camU(c4 + 2.2, c5 - c4 - 2.8, { az: 5, tx: 1.1, dist: 15.4 }, "sine.inOut");
    const N4 = [["costs paid<br>inside Indonesia", "Costs"], ["taxes<br>forgone", "taxes"], ["pollution", "pollution"], ["health", "health"]];
    N4.forEach(([nm, w], k) => { const t = wx("close.4", w === "Costs" ? "Costs" : w, -0.1); tl.to(PQ.out4, { [k]: 1, duration: 0.6 }, t); lab3("<b>" + nm + "</b>", -0.1 + k * 1.95, QT + 0.55, -2.1, t, c5 - 0.2, "nm plate nw t28", { w: w === "Costs" ? 290 : 190, dy: 28 }); });
    lab3("not counted here", 2.8, QT + 1.3, -2.4, wx("close.4", "counted.", -0.1), c5 - 0.2, "up plate nw t28", { w: 270, dy: -8 });
    // ── close.5: the hopeful fact: 39, then 84 of a hundred tanks, the light warming; the drums roll to the ship ──
    const WH = F("palm_tanks").IDN, tW = wx("close.5", "39", -0.2), tR = wx("close.5", "84", -0.4);
    tl.set(NK, { bal: 0, rack: 0 }, c5 + 0.4); tl.set(PQ.poles, { 2: 0, 3: 0 }, c4 + 2); tl.set(QS.crane.R, { dx: 22 - CRX.R }, c4 + 2); [0, 1, 2, 3].forEach((k) => tl.set(PQ.out4, { [k]: 0 }, c5 + 0.6));
    tl.set(PQ, { twM: 0, nI: WH[0], rise: 0 }, c5 - 0.1); tl.to(PQ, { tw: 1, duration: 0.6 }, c5 + 0.2); tl.set(PQ, { sign2: 0 }, c5 + 0.4);
    // (the arriving ship leaves; the leaving ship draws along the quay to the tanks: the refined drums roll to it)
    tl.to(QS.shipR, { x: 60, duration: 2.0, ease: "power1.in" }, c5 - 1.0); tl.to(QS.shipL, { x: 1, duration: 2.6, ease: "sine.inOut" }, c5 - 0.2); tl.to(QS.shipL, { lights: 0.3, duration: 1.0 }, c5);
    camU(c5 - 0.3, 2.0, { tx: 10.0, ty: 2.7, tz: -4.6, dist: 13, az: 2, el: 7, shiftX: 0, shiftY: 0 }, "power2.inOut");
    camU(c5 + 1.8, c6 - c5 - 2.4, { az: -6, dist: 12.9 }, "sine.inOut");
    tl.to(PQ, { warm: 0.22, duration: 2.4, ease: "sine.inOut" }, c5 + 0.6); tl.to(PQ, { warm: 0, duration: 0.6 }, c6 - 0.3);      // (the light warms on the tanks)
    tl.to(PQ, { nI: WH[2], duration: 2.0, ease: "none" }, tR); tl.to(PQ, { rise: 1, duration: 1.5 }, tR);
    run(PQ, "roll", tR, c6);
    lab3("<small>" + F("palm_w0_from") + "–" + F("palm_w0_to") + "</small><b>" + WH[0] + "%</b>", TWX[0] - 1.1, QT + 4.2, TWZ, tW, tR + 0.2, "up plate nw t28", { w: 190, dy: -8 });
    lab3("<small>" + F("palm_last_from") + "–" + F("palm_last_to") + "</small><b>" + WH[2] + "%</b>", TWX[0] + 1.0, QT + 4.2, TWZ, tR + 0.6, c6 - 0.2, "warm up plate nw t28", { w: 190, dy: -8 });
    tag(scene(c5, c6, "cut"), "refined oil", "share of palm oil exports, by weight", LX, 150, c5 + 1.0, c6 - 0.3, { w: 520, cls: "t28" });
    credit(tW, c6 - 0.2, "palm oil exports by weight: CEPII, BACI", { x: RX, anchor: "end" });
    // ── close.6: from the Earth: the look-up ──
    const tUp = c6 - 0.9, tS6 = c6 + 0.1;
    camU(tUp, tS6 - tUp + 0.1, { tx: 4, ty: 1.0, tz: -4, dist: 46, az: 0, el: 86 }, "power2.in");
    veilLight(tS6, { k: 0.8, in: 0.3, out: 0.5 });
    tl.set(U, { on: 0 }, tS6);
    tl.set(SP, { on: 1, rot: 0, chase: 0, lookR: 0, shiftX: 0.29, shiftY: 0, fov: 32, sunLon: 116, sunLat: 6, clouds: 0.4, camLon: 114, camLat: 4, camDist: 2.2 }, tS6);
    Object.assign(GS, { year: F("year"), nX: 0, nM: 0 }); tl.set(GS, { dim: 0, drop: 0, stars: 1, earth: 1, rise: 0, nodes: 0, lift: 0, morph: 0, threads: 0, lanes: 0, buy: 0, deck: 0, nX: 0, nM: 0 }, tS6 + 0.02);
    space(tS6 + 0.05, 1.6, { camLon: 116, camLat: 13, camDist: 3.3 }, "power2.out"); space(tS6 + 1.8, c7 - tS6 - 2.2, { camLon: 118, camDist: 3.25 }, "sine.inOut");
    // (the Earth at the right, shiftX 0.29; the dark space at the left for the rest)
    // (the sold deck, one product group lit; one partner's lane; the nickel products month by month; a tag beside the last month's bar)
    tl.set(GS, { only: 1, thin: 0.22, hN: 0 }, tS6 + 0.02); tl.to(GS, { hDeck: 1, duration: 0.5 }, tS6 + 0.3); tl.to(GS, { hN: XC[0], duration: 0.6, ease: "none" }, wx("close.6", "product", -0.2));
    tl.to(GS, { lanes: 1, duration: 0.8 }, wx("close.6", "partner,", -0.2)); tl.to(GS, { buy: 1, duration: 0.8 }, wx("close.6", "partner,", 0.1));
    const tMo = wx("close.6", "nickel", -0.2), tCl = wx("close.6", "claim", -0.2), NM = F("nickel_months"), LM = NM[NM.length - 1];
    tl.to(GS, { hBars: 1, duration: 1.5, ease: "none" }, tMo); tl.to(GS, { hTag: 1, duration: 0.6, ease: "power2.in" }, tCl);
    const m6 = scene(tS6, c7 + 0.6, "cut"), t6 = (html, x, y, t, w) => on(box(m6, "pic-tag h6", html, x, y, w), t, c7 - 0.3, { y: 8, in: 0.35 });
    t6("<small>any product group</small>here fuels, " + p1(F("x_top1_pct")) + "% of exports", 94, 128, wx("close.6", "product", -0.1), 560);
    globeLab("<b style=\"color:#F3E9D6\">any partner</b><em>here China</em>", D.laneEnds.china[0], D.laneEnds.china[1], wx("close.6", "partner,", 0), c7 - 0.3, { cls: "nodot", w: 220, dx: 24, dy: -30, alt: 60 });
    t6("<small>nickel products without ore, by month</small>" + ym(NM[0].m) + " to " + ym(LM.m) + ", US$", 94, 806, tMo + 0.2, 620);
    t6("<small>beside the record</small>" + ym(LM.m) + ":<br>US$" + (LM.usd / 1e9).toFixed(2) + " billion", 640, 440, tCl + 0.5, 260);
    credit(tS6 + 0.6, c7 - 0.5, "Earth: NASA Blue Marble · " + F("page_bps") + " · customs records", { x: RX, anchor: "end" });
    // ── close.7: the end card ──
    tl.set(SP, { on: 0 }, c7 - 0.35); tl.set(GS, { deck: 0, lanes: 0, buy: 0, hDeck: 0, hBars: 0, hTag: 0 }, c7 - 0.3);
    const eC = V.endCard(c7 - 0.4, { tagline: "", asof: false, credits: '<span class="bpsn">' + D.bpsNotice + "</span>" + D.endCredits });
    tl.to(SUBSCRIM, { autoAlpha: 0, duration: 0.4 }, c7 - 0.4); V.nosub("close.7");
    on(box(eC, "asof-end made", MADE, 116, 640, 1700), c7 + 0.6, null, { y: 8 });
    on(box(eC, "asof-end made", "not covered: who owns the smelters, foreign workers, state revenue, other minerals", 116, 690, 1700), c7 + 0.9, null, { y: 8 });
  }

  V.finish();
})();
