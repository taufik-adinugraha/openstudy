/* El Niño is back. Will Indonesia's rice harvest shrink, or just arrive late? The pictures, rebuilt in November 2026 in the fire video's
 * style (docs/elnino-rice/video-direction-2026-11.md, section 3): one moving world per chapter, no chapter cards, headline strips, tag
 * boxes or number cards; each chapter opens on its own picture with a quiet whoosh; its question set big as it is said (kinPart);
 * counts that roll (counter1, roll); short kickers (.qkick); caveats as quiet notes (.note); labels pinned to what they name
 * (place, gpl, lab, spot); real layers (NOAA's measured sea-surface anomaly on the real globe, Java's regencies on the relief, 3D
 * columns in the studio); the brand mark in every frame (the kit's brand.bug); credits above the subtitle band (CRED1).
 * Every scene starts and ends on a line (V.at, V.end) or a spoken word (V.word); every figure comes from figures.json (V.F) or the
 * case's records through visuals.py (V.D). Deterministic only: no clock, no Math.random, no callbacks while seeking.
 * Word rules: the El Niño index named wherever a value is shown; "record" only of the traditional weekly index; BMKG's figures in
 * BMKG's words with their dates; no retail prices; never "shortage", "crisis" or "failure" about supply; the 2027 checks as dates.
 * RELIEF COLUMNS keep the colour they were first drawn with (the fire video's rule), so the video uses one list, fixed: 0-99 the
 * waffle's plain blocks, 100-199 the same blocks lit amber, 200-299 lit cyan.
 */
(function () {
  const V = window.V, S = V.S, tl = V.tl, D = V.D, $ = V.$;
  const { at, end, word, F, nf, scene, layer, box, T, svgEl, el, on, off, win, fade, pop, grow, draw, kinetic, addU, label3d, COL, gmod, zap3 } = V;
  const LX = 110, RX = 1810, END = (c) => V.chap(c).end, START = (c) => V.chap(c).start;
  const D3 = V.d3(), U = D3.studio, SP = D3.space, ST = D3.sat, RL = D3.relief;
  const MON = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"];
  const dayMonth = (iso) => { const [, m, d] = iso.split("-").map(Number); return d + " " + MON[m - 1]; };
  const longDate = (iso) => dayMonth(iso) + " " + iso.slice(0, 4);
  const monthYear = (ym) => MON[Number(ym.slice(5, 7)) - 1] + " " + ym.slice(0, 4);
  const sgn = (x, d) => (x >= 0 ? "+" : "−") + Math.abs(x).toFixed(d);
  const pc = (x, d) => (x * 100).toFixed(d || 0);
  // when the video was made (git, through the kit) and when its data run (the case's records): the opening and the end card
  const ASOF = "Built " + V.month(D.asof.made) + " · data " + D.window.from + " to " + monthYear(D.window.to);

  // ── grounds; no chapter cards: every chapter opens on its own picture ──
  V.atmosphere({
    hook: { base: ["#02040B", "#08101E"], a: "#13305E", b: "#5A2A12", motes: "star" },
    strength: { base: ["#03060D", "#0A1424"], a: "#1A3A66", b: "#6A3416", motes: "star" },
    reach: { base: ["#03070C", "#0B1A22"], a: "#14506A", b: "#2A4A2A", motes: "dust" },
    harvest: { base: ["#0B0905", "#1C160A"], a: "#6A4A16", b: "#2A3A1E", motes: "dust" },
    rains: { base: ["#03060C", "#0A1626"], a: "#1A4A7A", b: "#3A3A2A", motes: "streak" },
    prices: { base: ["#0C0806", "#1E140C"], a: "#6A3E16", b: "#2A2A3A", motes: "dust" },
    buffers: { base: ["#05080D", "#101820"], a: "#2A4A6A", b: "#4A3A1A", motes: "dust" },
    who: { base: ["#0A0806", "#1A140E"], a: "#5A3A1A", b: "#1E3A2A", motes: "dust" },
    space: { base: ["#02040A", "#060C1A"], a: "#16306A", b: "#2A1A4A", motes: "star" },
    decades: { base: ["#04050E", "#0C1022"], a: "#2A2A6A", b: "#163A4A", motes: "star" },
    you: { base: ["#0A0806", "#18120C"], a: "#5A3A16", b: "#163A4A", motes: "dust" },
    close: { base: ["#02040B", "#060E20"], a: "#5A3A16", b: "#164A72", motes: "star" },
  });
  const ACC = { hook: "#FFB27A", strength: "#FFB27A", reach: "#7FD8FF", harvest: "#FFD27A", rains: "#7FD8FF", prices: "#FFB27A", buffers: "#9FE6C8",
    who: "#FFB27A", space: "#7FD8FF", decades: "#B9B2FF", you: "#FFD27A", close: "#FFD27A" };
  V.openers({}, { skip: S.chapters.map((c) => c.id) });
  const WARM = 0xff8a3d, GOLD = 0xffc06a, STEEL = 0x9fb4cc, CYAN = 0x7fd8ff, AMBER = 0xffb547;

  // ── words on screen ──
  // where a figure comes from, small (svg, so the audit counts it as a credit)
  const src = (t0, t1, text, o) => { o = o || {}; const g = gmod(); tl.fromTo(g, { autoAlpha: 0 }, { autoAlpha: 1, duration: 0.35 }, t0); tl.to(g, { autoAlpha: 0, duration: 0.35 }, t1 - 0.35);
    T(g, o.x == null ? RX : o.x, o.y || 852, text, "credit-svg", o.anchor || "end"); return g; };
  const CRED1 = (t0, t1, text) => src(t0, t1, text, { x: LX, anchor: "start", y: 870 });          // (above the subtitles)
  const STAMP = (parent, x, y, w) => box(parent, "datestamp", "", x, y, w || 900);
  const counter1 = (parent, cls, num, cap, x, y) => box(parent, "cnt " + cls, '<div class="cnt-n">' + num + '</div><div class="cnt-c">' + cap + "</div>", x, y, 860);
  // a number rolling up to its value in steps, eased, written as fmt writes it
  const roll = (numEl, value, t0, d, fmt, from) => { const n = 24, a = from || 0; for (let k = 1; k <= n; k++) { const e = 1 - Math.pow(1 - k / n, 3);
    tl.set(numEl, { textContent: fmt(k === n ? value : a + (value - a) * e) }, t0 + ((k - 1) / (n - 1)) * d); } };
  // part of a line set big, each word rising as it is said (words i0 to i1 - 1); those words are not subtitled as well
  const kkey = (s) => s.toLowerCase().replace(/[^a-z0-9]/g, "");
  const kinPart = (parent, id, i0, i1, o) => {
    const b = box(parent, "kin " + (o.cls || ""), "", o.x, o.y, o.w); if (o.size) b.style.fontSize = o.size + "px";
    const em = new Set((o.em || []).map(kkey)), ws = V.L[id].words.slice(i0, i1);
    ws.forEach((w) => { const sp = el("span", em.has(kkey(w[0])) ? "em" : "", b); sp.textContent = w[0] + " ";
      tl.fromTo(sp, { autoAlpha: 0, y: 26 }, { autoAlpha: 1, y: 0, duration: 0.32, ease: "power3.out" }, w[1] - 0.06); });
    tl.set(b, { autoAlpha: 1 }, ws[0][1] - 0.1);
    if (o.out != null) off(b, o.out, 0.45);
    V.nosubWords(id, i0, i1);
    return b; };
  const widx = (id, w, nth) => { const k = kkey(w); let n = 0; const ws = V.L[id].words; for (let i = 0; i < ws.length; i++) if (kkey(ws[i][0]).startsWith(k) && ++n === (nth || 1)) return i; throw new Error("no word " + w + " in " + id); };
  const qk = (parent, text, x, y, w, t0, t1) => { const b = box(parent, "qkick", text, x, y, w || 900); on(b, t0, t1, { in: 0.35, y: 8 }); return b; };
  const note = (parent, html, x, y, w, t0, t1) => { const b = box(parent, "note", html, x, y, w || 640); on(b, t0, t1, { in: 0.45, y: 8 }); return b; };
  // a dark fall-off behind the words on the left, over a picture that runs behind them
  const DEFS = $("#fx defs");
  const grad = (id, stops, o) => { o = o || {};
    const g = svgEl(o.radial ? "radialGradient" : "linearGradient", o.radial ? { id } : { id, x1: 0, y1: 0, x2: o.x2 == null ? 0 : o.x2, y2: o.y2 == null ? 1 : o.y2 }, DEFS);
    stops.forEach(([off0, c, a]) => svgEl("stop", { offset: off0, "stop-color": c, "stop-opacity": a == null ? 1 : a }, g)); };
  grad("pp-panel", [[0, "#04070D", 0.86], [0.66, "#04070D", 0.62], [1, "#04070D", 0]], { x2: 1, y2: 0 });
  grad("pp-low", [[0, "#04070D", 0], [0.45, "#04070D", 0.62], [1, "#04070D", 0.82]]);
  const panel = (t0, t1, w) => svgEl("rect", { x: 0, y: 0, width: w || 1160, height: 1080, fill: "url(#pp-panel)" }, layer(t0, t1, "cut"));
  // the last word of a section: what it comes to, said and shown word by word over the picture, and left to rest before the next
  const inShort = (id, o) => { o = o || {};
    const ch = V.L[id].chapter, t0 = at(id, -0.3), t1 = END(ch) + 0.1, m = scene(t0, t1, "cut");
    panel(t0, t1, o.panel || 1220);
    const b = kinetic(m, id, { x: LX, y: o.y == null ? 230 : o.y, w: o.w || 900, size: o.size || 60, em: o.em || [], cls: "short" });
    b.style.setProperty("--accent", o.accent || ACC[ch]);
    b.children[1].textContent = "short ";
    const first = b.children[2]; first.textContent = first.textContent[0].toUpperCase() + first.textContent.slice(1);
    b.insertBefore(document.createElement("br"), b.children[2]);
    return { t0, t1, m }; };
  // a 2D picture never stands still: a slow push-in and a sideways glide, strong enough to read as a camera move
  const pan = (g, t0, t1, cx, cy, k, dx) => { gsap.set(g, { svgOrigin: cx + " " + cy });
    tl.fromTo(g, { scale: 1, x: 0 }, { scale: k || 1.07, x: dx == null ? -36 : dx, duration: Math.max(0.5, t1 - t0), ease: "sine.inOut" }, t0); };
  const say = (g, x, y, text, cls, anchor, t, t1) => { const e = T(g, x, y, text, cls, anchor); on(e, t, t1, { y: 8, in: 0.35 }); return e; };

  // ── bars drawn in 2D as solid blocks, lit from the upper left (the electric car's style: real depth, lit faces) ──
  const FACE = { cy: ["#8AE6F6", "#35C6E0", "#1A7F99", "#BDF2FB", "#12677D"], gas: ["#FFD998", "#FFB547", "#C47C1C", "#FFE8BF", "#99601A"],
    steel: ["#C8D3E0", "#8FA0B4", "#566577", "#E2E9F1", "#465465"], warm: ["#FFC79A", "#FF8A3D", "#B4541C", "#FFDDBF", "#8E4214"],
    good: ["#9FF5D2", "#5BF0B0", "#2A9A6E", "#C7F9E3", "#1F8A62"], bad: ["#FFAB9C", "#F26D5B", "#AD3D2C", "#FFCABF", "#8E3020"] };
  const fl0 = svgEl("filter", { id: "f-floor", x: "-5%", y: "-100%", width: "110%", height: "300%" }, DEFS); svgEl("feGaussianBlur", { stdDeviation: 7 }, fl0);
  Object.keys(FACE).forEach((k) => { const lg = svgEl("linearGradient", { id: "face-" + k, x1: 0, x2: 0, y1: 0, y2: 1 }, DEFS); [0, 1, 2].forEach((i) => svgEl("stop", { offset: i * 50 + "%", "stop-color": FACE[k][i] }, lg)); });
  const block = (g, x, y, w, h, cls, o) => { o = o || {};
    const Dp = o.depth == null ? Math.max(6, Math.min(16, Math.round(w * 0.26))) : o.depth, tone = FACE[cls], b = svgEl("g", { class: "block " + cls }, g);
    if (tone) svgEl("rect", { x: x + 4, y: y + h - 3, width: w + Dp, height: Math.min(22, Math.max(8, h * 0.3)), rx: 4, class: "b-floor", filter: "url(#f-floor)" }, b);
    const top = svgEl("path", { d: "M" + x + " " + y + "L" + (x + Dp) + " " + (y - Dp) + "H" + (x + w + Dp) + "L" + (x + w) + " " + y + "Z", class: "b-top" }, b);
    const side = svgEl("path", { d: "M" + (x + w) + " " + y + "L" + (x + w + Dp) + " " + (y - Dp) + "V" + (y + h - Dp) + "L" + (x + w) + " " + (y + h) + "Z", class: "b-side" }, b);
    const front = svgEl("rect", { x, y, width: w, height: h, class: "b-front" }, b);
    if (tone) { front.setAttribute("fill", "url(#face-" + cls + ")"); top.setAttribute("fill", tone[3]); side.setAttribute("fill", tone[4]); svgEl("rect", { x, y, width: w, height: Math.max(1.5, h * 0.03), class: "b-edge" }, b); }
    return b; };
  const vb = (g, x, base, w, h, cls, t, d) => { const r = block(g, x, base - h, w, Math.max(2, h), cls); grow(r, x, base, t, d || 0.9, "y"); return r; };
  const hb = (g, x0, y, w, h, cls, t, d) => { const r = block(g, x0, y, Math.max(2, w), h, cls, { depth: Math.max(6, Math.min(16, Math.round(h * 0.26))) }); grow(r, x0, y + h / 2, t, d || 0.9); return r; };

  // ── the studio: a shot fitted before it fades in, then moved in steps; labels on points ──
  const shot = (t0, t1, cam0, o) => { o = o || {};
    const fi = o.fin == null ? 0.6 : o.fin, fo = o.fout == null ? 0.45 : o.fout;
    tl.set(U, Object.assign({ tx: 0, ty: 1, tz: 0, dist: 20, az: 0, el: 16, fov: 30, shiftX: 0, shiftY: 0 }, cam0), t0);
    tl.fromTo(U, { on: 0 }, { on: 1, duration: fi, ease: "sine.out", immediateRender: false }, t0);
    tl.to(U, { on: 0, duration: fo, ease: "sine.in" }, t1 - fo); };
  const move = (t, d, cam, ease) => tl.to(U, Object.assign({}, cam, { duration: Math.max(0.3, d), ease: ease || "sine.inOut" }), t);
  const lab = (html, x, y, z, t0, t1, cls, o) => { o = o || {}; const w = o.w || 300;
    return label3d("studio", html, { x, y, z, dx: o.dx == null ? -w / 2 : o.dx, dy: o.dy == null ? -96 : o.dy }, t0, t1 == null ? null : Math.max(t1, t0 + 1.0), { cls: cls || "", w }); };
  const spot = (html, x, y, z, t0, t1, o) => lab(html, x, y, z, t0, t1, "place side " + ((o && o.cls) || ""), Object.assign({ w: 320, dx: 18, dy: -18 }, o));

  // ── the real Earth ──
  // SP.regions: 0 the Niño 3.4 box, 1 and 2 the Dipole's two boxes; the drape: the sea's warmth against normal (three weeks); a storm
  SP.regions = [{ box: [190, -5, 240, 5], k: 0, color: 0xffd27a }, { box: D.iod.west, k: 0, color: 0xffb27a }, { box: D.iod.east, k: 0, color: 0x7fd8ff }];
  SP.drape = { tex: "t-sst26", k: 0, gain: 1.0, swath: 0 }; SP.land = 0; ST.moon = 0;
  SP.storm = { lon: 118, lat: -2, r: 13, k: 0, seed: 3.1 };
  const globeOn = (t0, cam, o) => { o = o || {};
    tl.set(SP, Object.assign({ rot: 0, lookR: 0, chase: 0, shiftX: 0.28, shiftY: 0, fov: 30, sunLat: 2, clouds: 0.5, cloudShift: 0 }, cam), t0 - 0.02);
    tl.fromTo(SP, { on: 0 }, { on: 1, duration: o.fin || 0.8, ease: "sine.out", immediateRender: false }, t0); };
  const globeOff = (t) => tl.to(SP, { on: 0, duration: 0.5, ease: "sine.in" }, t - 0.5);
  const gpl = (html, lon, lat, t0, t1, o) => { o = o || {}; const w = o.w || 320;
    return label3d("space", html, { lon, lat, alt: o.alt == null ? 30 : o.alt, dx: o.dx == null ? 18 : o.dx, dy: o.dy == null ? -18 : o.dy }, t0, t1, { cls: "place side " + (o.cls || ""), w }); };
  const span = (a, b) => (a.slice(0, 7) === b.slice(0, 7) ? Number(a.slice(8)) + " to " + longDate(b) : dayMonth(a) + " to " + longDate(b));
  const SSTC = (y) => "sea surface against its " + D.sst[y].base + " normal: NOAA OISST v2.1 (NCEI), " + span(D.sst[y].from, D.sst[y].to) + (D.sst[y].prelim ? ", preliminary" : "");

  // ── Indonesia in relief ──
  const JAVA = { camLon: 110.4, camLat: -14.2, camAlt: 4.5, tgtLon: 110.4, tgtLat: -7.1, tgtAlt: 0, fov: 34, shiftX: 0.14, shiftY: 0.04 };
  const INDO = { camLon: 116.5, camLat: -24.0, camAlt: 17.5, tgtLon: 116.5, tgtLat: -2.0, tgtAlt: 0, fov: 36, shiftX: 0.12, shiftY: -0.03 };
  const DUSK = { night: 0.32, lightsK: 0.06, sweepLon: 200, dim: 0.22, glow: 0, lift: 0, exag: 7, borders: 0.42, hotK: 0, hotLift: 0, litK: 0, lowK: 0, fog: 0.006, lightsMix: 1 };
  // Java's regencies on the relief: lit (cyan) in an order; the heat layer paints them (or the provinces) by a fill
  const HJ = { map: { vb: D.map.vb, list: D.map.provinces }, fill: {}, order: D.java.order_central, n: 0, k: 0, mode: 0, key: "hj" };
  const HP = { map: { vb: D.provs.vb, list: D.provs.list }, fill: {}, order: D.provs.list.map((p) => p.code), n: 0, k: 0, mode: 0, key: "hp" };
  // the waffles' blocks: one list for the whole video (see the note at the top)
  const RCOL = [], WS = 0.2, WZ = 0.15, W0 = [109.05, -5.95];
  for (const [color, sc] of [[0x5d6b7c, 1], [AMBER, 1.08], [CYAN, 1.08]])
    for (let i = 0; i < 100; i++) RCOL.push({ lon: W0[0] + (i % 10) * WS, lat: W0[1] + Math.floor(i / 10) * WS, h: WZ * sc, w: WZ * (sc > 1 ? 1.06 : 1), color, grow: 0 });
  Object.assign(RL, { lightsMix: 1, map: D.map, litOrder: D.java.order_normal, litN: 0, low: "", heat: HJ, hot: [], rings: [], arcs: [], columns: RCOL, markers: [],
    overlay: { a: "t-none", b: "t-none", box: [95, -11.5, 141.5, 6.5], k: 0, wipe: 0, dark: 0, rep: 0 }, sparks: { pts: [], n: 0, fallN: 30, h: 0.3, size: 0.05, color: CYAN, k: 0 } });
  const lin = (r, g, b, a) => [r, g, b].map((c) => { const x = c / 255; return Math.round(255 * (x <= 0.04045 ? x / 12.92 : Math.pow((x + 0.055) / 1.055, 2.4))); }).concat([a]);
  const reliefOn = (t0, cfg, o) => { tl.set(RL, Object.assign({}, DUSK, cfg), t0 - 0.05); tl.fromTo(RL, { on: 0 }, { on: 1, duration: (o && o.fin) || 0.7, ease: "sine.out", immediateRender: false }, t0); };
  const reliefOff = (t) => tl.to(RL, { on: 0, duration: 0.5, ease: "sine.in" }, t - 0.5);
  const place = (html, lon, lat, t0, t1, o) => { o = o || {}; const w = o.w || 300;
    return label3d("relief", html, { lon, lat, alt: o.alt == null ? 0.1 : o.alt, dx: o.dx == null ? 18 : o.dx, dy: o.dy == null ? -18 : o.dy }, t0, t1, { cls: "place side " + (o.cls || ""), w }); };
  const REG = Object.fromEntries(D.java.regs.map((r) => [r.c, r]));
  const waffle = (set, n, t0, step) => { for (let i = 0; i < n; i++) tl.to(RCOL[set * 100 + i], { grow: 1, duration: 0.3, ease: "power2.out" }, t0 + i * (step || 0.012)); };
  const waffleOff = (set, t) => tl.to(RCOL.slice(set * 100, set * 100 + 100), { grow: 0, duration: 0.4, ease: "power2.in" }, t);
  const CREDREL = "relief: NASA Blue Marble on ETOPO 2022";

  // ═════════════ 1 · the question (one moving world: the Earth, then the three teasers' glimpses, then Java) ═════════════
  {
    // the Earth turns from Indonesia to the Pacific as the questions are asked; NOAA's measured warmth of the sea lies on it
    const t0 = 0, t5 = at("hook.5", -0.3), t6 = at("hook.6", -0.3);
    globeOn(t0, { camLon: 112, camLat: -4, camDist: 3.35, sunLon: 128, clouds: 0.55 }, { fin: 1.0 });
    tl.to(SP, { camLon: 214, camLat: 1, camDist: 3.05, sunLon: 222, cloudShift: 0.01, duration: t5 - 0.5, ease: "sine.inOut" }, 0.2);
    tl.to(SP.drape, { k: 1, duration: 2.6, ease: "sine.inOut" }, 1.2);
    tl.to(SP.regions[0], { k: 0.6, duration: 0.9, ease: "power2.out" }, word("hook.4", "Niño", -0.2));
    gpl("<small>El Niño</small>the Pacific along the equator, warmer than normal", 214, 12, word("hook.4", "back", -0.1), t5 + 0.2, { w: 360, dx: -180, dy: -130, cls: "mid nodot" });
    // the premise: it all comes back to the rain; rain clouds over Indonesia drift away east
    tl.to(SP, { camLon: 152, camLat: -2, camDist: 3.45, sunLon: 168, duration: 3.2, ease: "sine.inOut" }, t5);
    tl.to(SP, { camLon: 146, camDist: 3.3, duration: t6 - t5 - 3.2, ease: "sine.inOut" }, t5 + 3.2);
    tl.set(SP.storm, { lon: 116, lat: -3, r: 13, k: 0 }, t5);
    tl.to(SP.storm, { k: 0.95, duration: 1.0 }, word("hook.5", "rain", -0.2));
    tl.to(SP.storm, { lon: 152, r: 15, duration: 3.4, ease: "power1.inOut" }, word("hook.5", "late", -0.1));
    gpl("Indonesia", 112, 3, t5 + 0.4, t6, { w: 220 });
    globeOff(t6 + 0.2);
    tl.set(SP.storm, { k: 0 }, t6 + 0.25);
    const m = scene(0, t6 + 0.1, "cut");
    kinetic(m, "hook.1", { x: LX, y: 300, w: 980, size: 84, em: ["strongest", "ever?"], out: end("hook.1", 0.3) });
    kinetic(m, "hook.2", { x: LX, y: 300, w: 980, size: 84, em: ["rain"], out: end("hook.2", 0.3) });
    kinetic(m, "hook.3", { x: LX, y: 300, w: 980, size: 84, em: ["cost", "more?"], out: end("hook.3", 0.3) });
    kinetic(m, "hook.4", { x: LX, y: 250, w: 900, size: 76, em: ["shrink,", "late?"], out: t5 - 0.1 });
    kinPart(m, "hook.5", 0, 7, { x: LX, y: 260, w: 860, size: 64, em: ["rain."], out: word("hook.5", "Rice", -0.2) });
    kinPart(m, "hook.5", widx("hook.5", "so"), 33, { x: LX, y: 260, w: 860, size: 60, em: ["harvest,", "price", "earn."], out: t6 + 0.1 });
    CRED1(0.6, t5 - 0.2, ASOF + " · Earth: NASA Blue Marble · " + SSTC("2026"));
    CRED1(t5, t6, "Earth: NASA Blue Marble · rain clouds drawn to show where the rain goes");
  }
  {
    // teaser 1: three rulers. On the traditional weekly index (each El Niño's peak week) 2026 stands highest; on NOAA's official
    // index (July to September) 1997 does. Why they disagree is held back for chapter 2
    const t0 = at("hook.6", -0.3), t1 = at("hook.7", -0.3), tOf = word("hook.6", "official", -0.2), tWhy = word("hook.6", "Why", -0.1);
    const pk = (y) => Math.max(...D.enso.weekly[y].map((p) => p[1])), K = 1.25, X = [-2.6, 0, 2.6], YS = ["1997", "2015", "2026"];
    shot(t0, t1 + 0.1, { tx: 0, ty: 2.9, tz: 0, dist: 19, az: -22, el: 13, shiftX: 0.2, shiftY: -0.13 }, { fin: 0.6, fout: 0.4 });
    move(t0, t1 - t0, { az: -6, dist: 17.8 });
    const R = addU({ kind: "bars", bars: YS.map((y, i) => ({ x: X[i], z: 0, w: 1.5, d: 1.5, h: pk(y) * K, style: y === "2026" ? "rkAmber" : "rkSteel", grow: 0, laser: true, zap: 0 })) }, t0, t1 + 0.1);
    R.bars.forEach((b, i) => { tl.to(b, { grow: 1, duration: 1.0, ease: "power3.out" }, t0 + 0.5 + i * 0.25); zap3(b, t0 + 0.5 + i * 0.25, 1.0); });
    R.bars.forEach((b, i) => tl.to(b, { h: D.enso.rel[YS[i]] * K, duration: 1.0, ease: "power2.inOut" }, tOf + 0.2));
    YS.forEach((y, i) => lab(y, X[i], 0, 1.2, t0 + 0.7 + i * 0.25, t1, "lab34", { w: 160, dy: 10 }));
    const m = scene(t0, t1 + 0.1, "cut");
    kinPart(m, "hook.6", 0, 3, { x: LX, y: 200, w: 760, size: 72, em: ["strongest"], out: t1 });
    const k1 = qk(m, "Traditional weekly index · each year's peak week", LX, 340, 760, word("hook.6", "measure", -0.2), tOf + 0.1);
    void k1; qk(m, "NOAA's official index · July to September", LX, 340, 760, tOf + 0.2, t1);
    lab("?", 0, 4.6, 0, tWhy, t1, "qmark", { w: 120, dx: -60, dy: -70 });
    CRED1(t0 + 0.4, t1, "NOAA Climate Prediction Center: the weekly Niño 3.4 index and the relative Oceanic Niño Index");
  }
  {
    // teaser 2: the year's harvest month by month. 2023's months stand; January to April shrink to 2024's (March sinks, April rises);
    // May to December rise to 2024's; where did the rice go?
    const t0 = at("hook.7", -0.3), t1 = at("hook.8", -0.3), tF = word("hook.7", "fell", -0.2), tY = word("hook.7", "Yet", -0.1), tSo = word("hook.7", "So", -0.1);
    const M23 = D.harvest.months["2023"], M24 = D.harvest.months["2024"], K = 0.44, xs = (i) => -5.06 + 0.92 * i;
    shot(t0, t1 + 0.1, { tx: 0.3, ty: 2.5, tz: 0, dist: 18.8, az: 18, el: 14, shiftX: 0.12, shiftY: -0.05 }, { fin: 0.6, fout: 0.4 });
    move(t0, t1 - t0, { az: 4, dist: 18.0 });
    const B = addU({ kind: "bars", bars: M23.map((v, i) => ({ x: xs(i), z: 0, w: 0.72, d: 0.72, h: v * K, style: "rkSteel", grow: 0 })) }, t0, t1 + 0.1);
    B.bars.forEach((b, i) => tl.to(b, { grow: 1, duration: 0.7, ease: "power3.out" }, t0 + 0.3 + i * 0.05));
    B.bars.slice(0, 4).forEach((b, i) => { tl.set(b, { style: "rkAmber" }, tF); tl.to(b, { h: M24[i] * K, duration: 0.9, ease: "power2.inOut" }, tF + 0.05); });
    B.bars.slice(4).forEach((b, i) => { tl.set(b, { style: "rkAmber" }, tY); tl.to(b, { h: M24[i + 4] * K, duration: 0.9, ease: "power2.inOut" }, tY + 0.05 + i * 0.03); });
    lab("March", xs(2), 0, 0.9, t0 + 1.0, t1, "lab34 side-r", { w: 140, dx: -146, dy: 8 }); lab("April", xs(3), 0, 0.9, t0 + 1.1, t1, "lab34 side", { w: 140, dx: 6, dy: 8 });
    lab("?", xs(3) + 0.5, 4.4, 0, tSo, t1, "qmark", { w: 120, dx: -20, dy: -70 });
    const m = scene(t0, t1 + 0.1, "cut");
    qk(m, "Rice harvested each month, 2023, then 2024", LX, 200, 760, t0 + 0.5, t1);
    const c1 = counter1(m, "", "0%", "January to April 2024, against 2023", LX, 270); on(c1, tF - 0.1, t1, { in: 0.3, y: 10 });
    roll(c1.querySelector(".cnt-n"), Math.abs(F("f24_janapr")) * 100, tF, 1.0, (v) => "−" + Math.round(v) + "%");
    const c2 = counter1(m, "cy", "0%", "the whole year", LX, 440); on(c2, tY - 0.1, t1, { in: 0.3, y: 10 });
    roll(c2.querySelector(".cnt-n"), Math.abs(F("f24_year")) * 100, tY, 1.0, (v) => "−" + v.toFixed(1) + "%");
    CRED1(t0 + 0.4, t1, "BPS, rice production by month, tonnes of dry unhusked grain");
  }
  {
    // teaser 3: farmers' terms of trade through 2024 (what farmers get against what they pay), peaking in February, over Java at dusk;
    // then the promise: Java's rice regencies light up in the order their rains usually begin, and the three questions come back
    const t0 = at("hook.8", -0.3), t9 = at("hook.9", -0.3), t1 = END("hook") + 0.2;
    reliefOn(t0, Object.assign({}, JAVA, { camAlt: 7.0, camLat: -16.5, borders: 0.3 }));
    tl.to(RL, { camAlt: JAVA.camAlt, camLat: JAVA.camLat, camLon: JAVA.camLon - 1.2, tgtLon: JAVA.tgtLon - 1.0, duration: t9 - t0, ease: "sine.inOut" }, t0);
    tl.to(RL, { camLon: JAVA.camLon + 0.8, tgtLon: JAVA.tgtLon + 0.8, duration: t1 - t9 + 0.4, ease: "sine.inOut" }, t9);
    const g = layer(t0 + 0.2, t9 + 0.2), N = D.ntp24.slice(0, 12), lo = 98, hi = 124, X0 = LX + 70, X1 = LX + 800, Y0 = 760, Y1 = 440;
    const px = (i) => X0 + (i / 11) * (X1 - X0), py = (v) => Y0 - ((v - lo) / (hi - lo)) * (Y0 - Y1);
    svgEl("rect", { x: 0, y: 0, width: 1100, height: 1080, fill: "url(#pp-panel)" }, g);
    const pth = svgEl("path", { d: "M" + N.map((v, i) => px(i).toFixed(1) + " " + py(v).toFixed(1)).join("L"), class: "ntp-line" }, g);
    draw(pth, t0 + 0.5, 2.2, "power1.inOut");
    MON.forEach((mo, i) => { if (i % 2 === 0) say(g, px(i), Y0 + 40, mo.slice(0, 3), "rib-mo", "middle", t0 + 0.6 + i * 0.05); });
    const dot = svgEl("circle", { cx: px(1), cy: py(N[1]), r: 9, class: "rib-dot" }, g); on(dot, t0 + 1.8, null, { in: 0.3 });
    say(g, px(1) + 18, py(N[1]) - 22, "February 2024: the peak", "rib-hot", "start", t0 + 1.9);
    say(g, X0, Y1 - 46, "Farmers' terms of trade, food crops, 2024", "rib-lab", "start", t0 + 0.4);
    pan(g, t0 + 0.2, t9 + 0.2, 560, 560, 1.06, -14);
    const m = scene(t0, t9, "cut");
    kinPart(m, "hook.8", widx("hook.8", "Many"), 99, { x: LX, y: 170, w: 860, size: 56, em: ["not,"], out: t9 });
    CRED1(t0 + 0.4, t9, "BPS, farmers' terms of trade for food crops (2018 = 100) · " + CREDREL);
    // the promise
    tl.set(RL, { litOrder: D.java.order_normal, litN: 0, litK: 0 }, t9 - 0.05);
    tl.to(RL, { litK: 0.9, duration: 0.6 }, t9 + 0.2);
    tl.to(RL, { litN: D.java.order_normal.length, duration: 4.4, ease: "none" }, t9 + 0.3);
    const mp = scene(t9, t1, "cut");
    panel(t9, t1, 1100);
    qk(mp, "By the end", LX, 200, 600, t9 + 0.1, t1);
    ["The strongest ever?", "Where did the rice go?", "Why do many farm families not gain?"].forEach((q, i) => on(box(mp, "promise-q", q, LX, 260 + i * 66, 820), word("hook.9", "three", -0.3) + i * 0.3, t1, { in: 0.35, y: 10 }));
    const R0 = REG["3201"];
    place("<small>Where you live</small>when the rains usually start", R0.lon, R0.lat, word("hook.9", "where", -0.2), t1, { w: 300 });
    CRED1(t9, t1 - 0.1, "Java's rice regencies, lit as their rains usually begin: the study's record, CHIRPS rain · regency outlines: HDX COD-AB (BPS) · " + CREDREL);
    reliefOff(t1 + 0.3);
  }

  // ═════════════ 2 · how strong is this El Niño? (the globe with NOAA's measured warmth; the indices as columns of light) ═════════════
  {
    const c0 = START("strength") + 0.3, t2 = at("strength.2", -0.3), t3 = at("strength.3", -0.3), t4 = at("strength.4", -0.3);
    const tW = word("strength.1", "warming", -0.2), tMv = word("strength.1", "moves", -0.2), tPv = word("strength.3", "previous", -0.2);
    globeOn(c0, { camLon: 158, camLat: 2, camDist: 3.45, sunLon: 172, clouds: 0.5, shiftX: 0.3 }, { fin: 0.9 });
    tl.set(SP.drape, { tex: "t-sst26", k: 0 }, c0 - 0.02); tl.set(SP.regions[0], { k: 0 }, c0 - 0.02);
    tl.to(SP, { camLon: 172, camLat: 1, camDist: 3.25, sunLon: 186, duration: t2 - c0, ease: "sine.inOut" }, c0);
    tl.to(SP, { camLon: 214, camLat: 3, camDist: 3.35, sunLon: 222, shiftX: 0.18, duration: 3.0, ease: "sine.inOut" }, t2);
    tl.to(SP, { camLon: 219, camDist: 3.2, duration: t4 - t2 - 3.0, ease: "sine.inOut" }, t2 + 3.0);
    tl.to(SP.drape, { k: 1, duration: 1.6, ease: "sine.inOut" }, tW);
    tl.set(SP.storm, { lon: 122, lat: -2, r: 13, k: 0 }, c0);
    tl.to(SP.storm, { k: 0.9, duration: 0.8 }, word("strength.1", "comes", -0.4));
    tl.to(SP.storm, { lon: 168, r: 15, duration: 2.8, ease: "power1.inOut" }, tMv);
    tl.to(SP.storm, { k: 0, duration: 0.8 }, t2 + 0.6);
    gpl("Indonesia", 114, 3, c0 + 0.6, t2 + 0.4, { w: 220 });
    gpl("<small>El Niño</small>the Pacific along the equator, warmer than normal", 178, 8, tW + 0.6, t2 + 0.2, { w: 360, dx: -180, dy: -110, cls: "mid nodot" });
    // where it is measured: the Niño 3.4 box lights on the sea
    tl.to(SP.regions[0], { k: 0.6, duration: 0.9, ease: "power2.out" }, word("strength.2", "patch", -0.2));
    gpl("<small>Niño 3.4</small>where El Niño is measured", 215, -5, word("strength.2", "called", -0.2), t4, { w: 330, dx: -250, dy: 22 });
    // the weekly index: the latest weeks, then 2015's peak week, each as NOAA's satellites and buoys measured the sea
    const m = scene(c0, t4 + 0.1, "cut");
    kinPart(m, "strength.1", 0, 6, { x: LX, y: 190, w: 760, size: 74, em: ["strong"], out: t2 });
    const st = STAMP(m, LX, 780, 760); st.textContent = "Week of " + longDate(D.sst["2026"].centre); on(st, tW, t4, { in: 0.35, y: 8 });
    qk(m, "NOAA's traditional weekly index", LX, 200, 760, t3 + 0.2, t4);
    const cv = counter1(m, "", "+0.0 °C", "weeks centred on " + dayMonth(F("weekly_d_before")) + " and " + longDate(F("weekly_d")), LX, 250); cv.style.maxWidth = "600px";
    on(cv, word("strength.3", "patch", -0.2), t4, { in: 0.3, y: 10 }); roll(cv.querySelector(".cnt-n"), F("weekly_v"), word("strength.3", "read", -0.1), 1.0, (v) => "+" + v.toFixed(1) + " °C");
    note(m, "The highest since that weekly record began, in " + F("weekly_first").slice(0, 4) + ".", LX, 400, 560, word("strength.3", "highest", -0.2), t4);
    tl.to(SP.drape, { k: 0.08, duration: 0.45, ease: "sine.in" }, tPv - 0.1);
    tl.set(SP.drape, { tex: "t-sst15" }, tPv + 0.36);
    tl.to(SP.drape, { k: 1, duration: 0.6, ease: "sine.out" }, tPv + 0.38);
    tl.set(st, { textContent: "Week of " + longDate(D.sst["2015"].centre) }, tPv + 0.36);
    const cp = counter1(m, "gold sm", sgn(F("weekly_prev"), 1) + " °C", "the previous high: week of " + longDate(F("weekly_prev_d")), LX, 470); cp.style.maxWidth = "600px";
    on(cp, tPv + 0.4, t4, { in: 0.3, y: 10 });
    CRED1(c0 + 0.4, t3, "Earth: NASA Blue Marble · " + SSTC("2026"));
    CRED1(t3, tPv + 0.3, "NOAA Climate Prediction Center, weekly Niño 3.4 (read " + longDate(F("weekly_read")) + ") · " + SSTC("2026"));
    CRED1(tPv + 0.3, t4, "NOAA Climate Prediction Center, weekly Niño 3.4 · " + SSTC("2015"));
    globeOff(t4 + 0.2);
    tl.set(SP.regions[0], { k: 0 }, t4 + 0.3);
  }
  // the official index: July to September, then August to October, as four columns of light; why the two indices disagree
  const OFF = { x: [-3.3, -1.1, 1.1, 3.3], y: ["1997", "2015", "2023", "2026"], K: 1.45 };
  {
    const t4 = at("strength.4", -0.3), t5 = at("strength.5", -0.3), t6 = at("strength.6", -0.3), t1 = end("strength.5", 0.35);
    const t97 = word("strength.4", "only", -0.2);
    shot(t4, t1, { tx: 0, ty: 2.7, tz: 0, dist: 18.5, az: -24, el: 14, shiftX: 0.2, shiftY: -0.13 }, { fin: 0.6, fout: 0.4 });
    move(t4, t5 - t4, { az: -12, el: 10, dist: 17.2 });
    move(t5, t1 - t5, { az: -4, dist: 16.6 });
    const B = addU({ kind: "bars", bars: OFF.y.map((y, i) => ({ x: OFF.x[i], z: 0, w: 1.3, d: 1.3, h: D.enso.rel[y] * OFF.K, style: y === "2026" ? "rkAmber" : "rkSteel", grow: 0, laser: true, zap: 0 })) }, t4, t1 + 0.05);
    B.bars.forEach((b, i) => { tl.to(b, { grow: 1, duration: 1.0, ease: "power3.out" }, t4 + 0.5 + i * 0.22); zap3(b, t4 + 0.5 + i * 0.22, 1.0); });
    zap3(B.bars[0], t97 + 0.3, 0.9);
    OFF.y.forEach((y, i) => lab(y, OFF.x[i], 0, 1.1, t4 + 0.7 + i * 0.22, t1, "lab34", { w: 150, dy: 10 }));
    OFF.y.forEach((y, i) => lab(sgn(D.enso.rel[y], 2), OFF.x[i], D.enso.rel[y] * OFF.K, 0, word("strength.4", "degrees", -0.4) + (y === "2026" ? 0 : 0.5), t5 + 0.2, "val" + (y === "2026" ? " hot" : ""), { w: 150, dy: -64 }));
    // August to October: each column grows to its next three-month value
    B.bars.forEach((b, i) => tl.to(b, { h: D.enso.rel_aso[OFF.y[i]] * OFF.K, duration: 1.0, ease: "power2.inOut" }, t5 + 0.3 + i * 0.05));
    OFF.y.forEach((y, i) => lab(sgn(D.enso.rel_aso[y], 2), OFF.x[i], D.enso.rel_aso[y] * OFF.K, 0, t5 + 1.0, t1, "val" + (y === "2026" ? " hot" : ""), { w: 150, dy: -64 }));
    const m = scene(t4, t1, "cut");
    qk(m, "NOAA's official index · July to September", LX, 200, 760, t4 + 0.4, t5 + 0.2);
    qk(m, "NOAA's official index · August to October", LX, 200, 760, t5 + 0.3, t1);
    note(m, "Since " + F("roni_first") + ", only <em>1997</em> stood higher at this point of the season.", LX, 252, 600, t97, t1);
    CRED1(t4 + 0.4, t1, "NOAA Climate Prediction Center: the relative Oceanic Niño Index, three-month seasons, 1950 to 2026");
    void t6;
  }
  {
    // why they disagree: the whole tropical ocean has warmed. December 1997's warmth against normal, then October 2026's: warm water
    // everywhere, not only on the equator. Then the two indices for July to September 2026 as one column: the traditional one counts
    // that warming (the glass), the official one takes it out (the solid part)
    const t6 = at("strength.6", -0.3), tWr = word("strength.6", "warmer", -0.4), tTr = word("strength.6", "traditional", -0.3), tOut = word("strength.6", "takes", -0.2);
    const t7 = at("strength.7", -0.3), t8 = at("strength.8", -0.3);
    globeOn(t6, { camLon: 178, camLat: -6, camDist: 3.55, sunLon: 190, clouds: 0.35, shiftX: 0.26 }, { fin: 0.5 });
    tl.set(SP.drape, { tex: "t-sst97", k: 0 }, t6 - 0.02);
    tl.to(SP.drape, { k: 1, duration: 0.6 }, t6 + 0.1);
    tl.to(SP, { camLon: 168, camDist: 3.75, duration: tTr - t6, ease: "sine.inOut" }, t6);
    tl.to(SP.drape, { k: 0.08, duration: 0.4 }, tWr - 0.2); tl.set(SP.drape, { tex: "t-sst26" }, tWr + 0.22); tl.to(SP.drape, { k: 1, duration: 0.6 }, tWr + 0.24);
    const m0 = scene(t6, tTr, "cut");
    kinPart(m0, "strength.6", 0, 3, { x: LX, y: 190, w: 760, size: 74, em: ["disagree?"], out: tTr });
    const s0 = STAMP(m0, LX, 780, 760); s0.textContent = "Week of " + longDate(D.sst["1997"].centre); on(s0, t6 + 0.3, tTr, { in: 0.3, y: 8 });
    tl.set(s0, { textContent: "Week of " + longDate(D.sst["2026"].centre) }, tWr + 0.22);
    CRED1(t6 + 0.2, tWr + 0.2, "Earth: NASA Blue Marble · " + SSTC("1997"));
    CRED1(tWr + 0.2, tTr, "Earth: NASA Blue Marble · " + SSTC("2026"));
    globeOff(tTr + 0.3);
    // the studio: one column for July to September 2026
    const K = 1.6, tr = D.enso.trad["2026"], rl = D.enso.rel["2026"];
    shot(tTr, t8 + 0.05, { tx: 0.3, ty: 2.2, tz: 0, dist: 15.5, az: -26, el: 12, shiftX: 0.22, shiftY: 0.02 }, { fin: 0.5, fout: 0.4 });
    move(tTr, t7 - tTr, { az: -12, dist: 14.8 });
    const G = addU({ kind: "column", x: 0, z: 0, w: 2.0, d: 2.0, h: tr * K, grow: 0, on: 1, color: 0xffb27a }, tTr, t7 + 0.05);
    const Bs = addU({ kind: "bars", bars: [{ x: 0, z: 0, w: 1.55, d: 1.55, h: rl * K, style: "rkBlue", grow: 0 }] }, tTr, t8 + 0.05);
    tl.to(G, { grow: 1, duration: 0.9, ease: "power2.out" }, tTr + 0.2);
    tl.to(Bs.bars[0], { grow: 1, duration: 1.0, ease: "power2.out" }, tTr + 0.6);
    lab("<small>Traditional index</small>" + sgn(tr, 2) + " °C", 0, tr * K, 0, tTr + 0.5, tOut + 0.4, "val hot", { w: 320, dx: 60, dy: -40 });
    spot("the warming of the whole tropical ocean, counted as El Niño", 1.05, (tr + rl) / 2 * K, 0, word("strength.6", "counts", -0.2), tOut + 0.6, { w: 330 });
    tl.to(G, { h: rl * K + 0.02, duration: 1.0, ease: "power2.inOut" }, tOut + 0.2);
    tl.to(G, { on: 0, duration: 0.6 }, tOut + 1.0);
    lab("<small>Official, relative index</small>" + sgn(rl, 2) + " °C", 0, rl * K, 0, tOut + 0.6, t7, "val cy", { w: 340, dx: 150, dy: -40 });
    lab("July to September 2026", 0, 0, 1.3, tTr + 0.6, t7, "lab34 soft", { w: 360, dy: 12 });
    const m1 = scene(tTr, t7, "cut");
    note(m1, F("relative_text"), LX, 200, 560, tOut, t7);
    CRED1(tTr + 0.2, t7, "NOAA Climate Prediction Center: the traditional and the relative Oceanic Niño Index, July to September 2026");
    // NOAA's chance: October to December passing +2.5 °C, stronger than any El Niño since 1950
    const tCh = word("strength.7", "83", -0.3), tPs = word("strength.7", "pass", -0.2);
    move(t7, t8 - t7, { az: -2, el: 9, dist: 16.5, ty: 2.6 });
    const TH = addU({ kind: "bars", bars: [{ x: -2.0, y: F("noaa_threshold") * K - 0.03, z: 0, h: 4.0, t: 0.06, d: 2.6, style: "rkSteel", grow: 0, axis: "x" }] }, t7, t8 + 0.05);
    tl.to(TH.bars[0], { grow: 1, duration: 0.8, ease: "power2.out" }, tPs);
    lab("+" + F("noaa_threshold").toFixed(1) + " °C<em>stronger than any El Niño since " + F("roni_first") + "</em>", 0, F("noaa_threshold") * K, 0, tPs + 0.3, t8, "val", { w: 420, dy: -110 });
    lab(sgn(rl, 2) + " °C<em>July to September 2026</em>", 0, rl * K, 0, t7 + 0.3, t8, "val cy", { w: 300, dx: 60, dy: -40 });
    const m2 = scene(t7, t8, "cut");
    qk(m2, "On the official index: not yet", LX, 200, 760, t7 + 0.2, t8);
    const c = counter1(m2, "", "0%", "NOAA's chance, on " + longDate(F("noaa_date")) + ", that October to December 2026 passes it", LX, 250); c.style.maxWidth = "620px";
    on(c, tCh - 0.1, t8, { in: 0.3, y: 10 }); roll(c.querySelector(".cnt-n"), F("noaa_chance"), tCh, 1.1, (v) => Math.round(v) + "%");
    CRED1(t7 + 0.2, t8, "NOAA Climate Prediction Center, ENSO diagnostic discussion of " + longDate(F("noaa_date")));
  }
  {
    // the Indian Ocean: the globe turns west; the Dipole's two boxes light; the In short over the turning Earth
    const t8 = at("strength.8", -0.3), t9 = at("strength.9", -0.3), tE = END("strength") + 0.1;
    const tS = word("strength.8", "Sumatra", -0.3), tPo = word("strength.8", "positive", -0.2), tBu = word("strength.8", "Australia's", -0.2);
    globeOn(t8, { camLon: 74, camLat: -6, camDist: 3.3, sunLon: 86, clouds: 0.45, shiftX: 0.26 }, { fin: 0.7 });
    tl.set(SP.drape, { tex: "t-sst26", k: 0.85 }, t8 - 0.02);
    tl.to(SP, { camLon: 88, camLat: -4, camDist: 2.95, sunLon: 98, duration: t9 - t8, ease: "sine.inOut" }, t8);
    tl.to(SP.regions[2], { k: 1, duration: 0.8 }, tS);
    tl.to(SP.regions[1], { k: 1, duration: 0.8 }, tPo);
    gpl("<small>Off Sumatra and Java</small>in a positive Dipole, cooler than normal", 100, -10, tS + 0.3, t9, { w: 330, dx: -348, cls: "rt" });
    gpl("<small>The western Indian Ocean</small>warmer", 70, 10, tPo + 0.2, t9, { w: 300, dx: -320, cls: "rt" });
    const m = scene(t8, t9, "cut");
    kinPart(m, "strength.8", 0, 5, { x: LX, y: 190, w: 700, size: 64, em: ["Indian"], out: t9 });
    note(m, "Australia's Bureau of Meteorology, " + longDate(F("iod_date")) + ": the Dipole neutral, its weekly values above the positive threshold for " + F("iod_weeks") + " weeks in a row; a positive Dipole expected to develop.", LX, 380, 560, tBu, t9);
    CRED1(t8 + 0.3, t9, "Earth: NASA Blue Marble · " + SSTC("2026") + " · Dipole boxes: NOAA PSL · Bureau of Meteorology");
    tl.to(SP, { camLon: 150, camLat: 0, camDist: 3.6, sunLon: 164, shiftX: 0.34, duration: tE - t9, ease: "sine.inOut" }, t9);
    tl.to([SP.regions[1], SP.regions[2]], { k: 0, duration: 0.6 }, t9);
    inShort("strength.9", { em: ["strongest", "record;", "second"], w: 860 });
    CRED1(t9 + 0.2, tE - 0.1, "Earth: NASA Blue Marble · " + SSTC("2026") + " · NOAA Climate Prediction Center");
    globeOff(tE + 0.2);
  }

  // ═════════════ 3 · from the Pacific to the paddy (the globe, then Java in relief: the rule, the regencies, the seasons) ═════════════
  {
    const c0 = START("reach") + 0.3, t2 = at("reach.2", -0.3), t3 = at("reach.3", -0.3), tEl = word("reach.2", "El", -0.2), tDr = word("reach.2", "drift", -0.3);
    globeOn(c0, { camLon: 196, camLat: 1, camDist: 3.3, sunLon: 206, clouds: 0.45, shiftX: 0.22 }, { fin: 0.8 });
    tl.set(SP.drape, { tex: "t-sst26", k: 0.75 }, c0 - 0.02);
    tl.to(SP, { camLon: 150, camLat: -2, camDist: 3.45, sunLon: 162, duration: t2 - c0 + 1.5, ease: "sine.inOut" }, c0);
    tl.to(SP, { camLon: 140, camDist: 3.25, duration: t3 - t2 - 1.5, ease: "sine.inOut" }, t2 + 1.5);
    tl.set(SP.storm, { lon: 116, lat: -2, r: 13, k: 0 }, c0);
    tl.to(SP.storm, { k: 1, duration: 1.0 }, word("reach.2", "rains", -0.4));
    tl.to(SP.storm, { lon: 170, r: 16, duration: 3.2, ease: "power1.inOut" }, tDr);
    tl.to(SP.drape, { k: 1, duration: 1.0 }, tEl);
    gpl("<small>Normally</small>rising air and rain over Indonesia", 116, 9, word("reach.2", "Normally", -0.1), tDr, { w: 320 });
    gpl("<small>In an El Niño year</small>the rain drifts east with the warm water", 156, 8, tDr + 0.6, t3, { w: 340, dx: -358, cls: "rt" });
    gpl("Indonesia dries", 110, -4, word("reach.2", "dries", -0.3), t3, { w: 240, cls: "rt", dx: -260 });
    const m = scene(c0, t3, "cut");
    kinPart(m, "reach.1", widx("reach.1", "how"), 99, { x: LX, y: 190, w: 760, size: 70, em: ["rice", "field"], out: t2 + 1.0 });
    CRED1(c0 + 0.4, t3, "Earth: NASA Blue Marble · " + SSTC("2026") + " · rain clouds drawn to show where the rain goes");
    tl.to(SP, { camDist: 2.2, camLat: -10, duration: 0.8, ease: "power2.in" }, t3 - 0.5);
    globeOff(t3 + 0.3);
    tl.set(SP.storm, { k: 0 }, t3 + 0.4);
  }
  // Java at dusk, from the south; a ribbon of months along the bottom
  const RIB = { x0: LX, x1: RX, y: 796 };
  {
    // reach.3: planting waits for the rains, the harvest waits for planting; El Niño can push both two months later
    const t3 = at("reach.3", -0.3), t4 = at("reach.4", -0.3), tPl = word("reach.3", "planting", -0.2), tHv = word("reach.3", "harvest", -0.2), tDl = word("reach.3", "delay", -0.2);
    reliefOn(t3, Object.assign({}, JAVA, { camAlt: 9, camLat: -19, borders: 0.3 }));
    tl.to(RL, { camAlt: JAVA.camAlt, camLat: JAVA.camLat, duration: 2.4, ease: "power2.out" }, t3);
    tl.to(RL, { camLon: JAVA.camLon - 1.0, tgtLon: JAVA.tgtLon - 0.8, duration: t4 - t3 - 2.4, ease: "sine.inOut" }, t3 + 2.4);
    const g = layer(t3 + 0.2, t4 + 0.2), M0 = Date.UTC(2026, 8, 1), M1 = Date.UTC(2027, 5, 1), X = (y, mo, d) => RIB.x0 + ((Date.UTC(y, mo - 1, d) - M0) / (M1 - M0)) * (RIB.x1 - RIB.x0);
    svgEl("rect", { x: 0, y: 690, width: 1920, height: 200, fill: "url(#pp-low)" }, g);
    on(svgEl("line", { x1: RIB.x0, x2: RIB.x1, y1: RIB.y, y2: RIB.y, class: "rib-track" }, g), t3 + 0.3, null, { in: 0.4 });
    for (let k = 0; k < 9; k++) { const y = k < 4 ? 2026 : 2027, mo = ((8 + k) % 12) + 1, xx = X(y, mo, 1), tk = svgEl("g", {}, g);
      svgEl("line", { x1: xx, x2: xx, y1: RIB.y - 7, y2: RIB.y + 7, class: "rib-tick" }, tk); T(tk, xx + 8, RIB.y + 30, MON[mo - 1].slice(0, 3), "rib-mo"); on(tk, t3 + 0.35 + k * 0.04, null, { in: 0.3 }); }
    // the usual planting window (late October to early December, years without El Niño or La Niña) and the usual biggest month, March
    const pA = X(2026, 10, 21), pB = X(2026, 12, 10), hA = X(2027, 3, 1), hB = X(2027, 4, 1), sh = X(2026, 11, 1) - X(2026, 9, 1);
    const plant = svgEl("g", {}, g), harv = svgEl("g", {}, g);
    svgEl("rect", { x: pA, y: RIB.y - 11, width: pB - pA, height: 22, rx: 6, class: "rib-block" }, plant); T(plant, (pA + pB) / 2, RIB.y - 26, "planting", "rib-cy", "middle");
    svgEl("rect", { x: hA, y: RIB.y - 11, width: hB - hA, height: 22, rx: 6, class: "rib-block hot" }, harv); T(harv, (hA + hB) / 2, RIB.y - 26, "harvest", "rib-hot", "middle");
    on(plant, tPl, null, { in: 0.35, y: -10 }); on(harv, tHv, null, { in: 0.35, y: -10 });
    tl.to([plant, harv], { x: sh, duration: 1.4, ease: "power2.inOut" }, tDl + 0.2);
    const ar = svgEl("path", { d: "M" + (pA + 4) + " " + (RIB.y - 70) + "H" + (pA + sh - 6) + "M" + (pA + sh - 18) + " " + (RIB.y - 79) + "L" + (pA + sh - 6) + " " + (RIB.y - 70) + "L" + (pA + sh - 18) + " " + (RIB.y - 61), class: "rib-arrow" }, g);
    on(ar, tDl + 0.6, null, { in: 0.3 }); say(g, pA + sh / 2, RIB.y - 86, "up to two months later", "rib-hot", "middle", tDl + 0.8);
    const m = scene(t3, t4, "cut");
    note(m, "In years without El Niño or La Niña, Java's main rice crop is planted between late October and early December (Naylor et al., 2007). In most years, March brings the biggest harvest (BPS).", LX, 170, 620, tPl + 0.3, t4);
    CRED1(t3 + 0.4, t4, "Naylor et al. 2007, PNAS · BPS, monthly harvests 2018 to 2026 · " + CREDREL);
  }
  {
    // reach.4: BMKG's rule, acted out on one regency's season: Indramayu, 2020/21, the rain in each ten-day stretch from the study's
    // record; the false starts light and fall back; the start of the rains when three stretches in a row pass 50 mm
    const t4 = at("reach.4", -0.3), t5 = at("reach.5", -0.3), O = D.onset, ex = O.example, R0 = REG[ex.code];
    const tDa = word("reach.4", "first", -0.2), tMm = word("reach.4", "millimetres", -0.6), tTw = word("reach.4", "followed", -0.1);
    tl.to(RL, { camLon: R0.lon + 0.2, camLat: -11.6, camAlt: 2.8, tgtLon: R0.lon, tgtLat: R0.lat, shiftX: 0.16, shiftY: -0.08, duration: 2.2, ease: "sine.inOut" }, t4);
    tl.to(RL, { camLon: R0.lon + 0.9, camAlt: 2.6, duration: t5 - t4 - 2.2, ease: "sine.inOut" }, t4 + 2.2);
    tl.set(RL, { hot: [ex.code, "-"], hotK: 0, hotLift: 0 }, t4);
    tl.to(RL, { hotK: 1, hotLift: 0.06, duration: 0.7 }, t4 + 0.6);
    tl.to(RL, { hotK: 0, hotLift: 0, duration: 0.5 }, t5 - 0.2);
    place("<small>" + ex.name + "</small>the " + ex.season + "/" + String(ex.season + 1).slice(2) + " season", R0.lon, R0.lat, t4 + 0.8, t5, { w: 280 });
    const S = ex.stretches, n = S.length, g = layer(t4 + 0.2, t5 + 0.1), x0 = LX + 40, bw = 76, gap = 22, base = 800, Hk = 1.35, mx = Math.max(...S.map((s) => s.mm));
    svgEl("rect", { x: 0, y: 470, width: 1920, height: 420, fill: "url(#pp-low)" }, g);
    const bars = S.map((s, i) => vb(g, x0 + i * (bw + gap), base, bw, s.mm * Hk, "steel", tDa + i * 0.06, 0.6));
    [0, 1, 2].forEach((k) => { const i = ex.onset_index + k, b = block(g, x0 + i * (bw + gap), base - S[i].mm * Hk, bw, S[i].mm * Hk, "cy"); on(b, tTw + 0.1 + k * 0.15, null, { in: 0.3 }); });
    S.forEach((s, i) => { if (i % 2 === 0) say(g, x0 + i * (bw + gap) + bw / 2, base + 30, s.label, "tick-s", "middle", tDa + i * 0.06); });
    const thr = svgEl("line", { x1: x0 - 20, x2: x0 + n * (bw + gap), y1: base - O.rule.mm * Hk, y2: base - O.rule.mm * Hk, class: "thr" }, g);
    on(thr, tMm, null, { in: 0.4 }); say(g, x0 - 20, base - O.rule.mm * Hk - 14, O.rule.mm + " mm in ten days", "rib-lab", "start", tMm + 0.1);
    // the false starts: past 50 mm, but the next two are not; then the start, three in a row
    ex.false_starts.forEach((i, k) => { const b = bars[i]; tl.to(b, { opacity: 0.35, duration: 0.25, yoyo: true, repeat: 1 }, tMm + 0.5 + k * 0.4); });
    const i0 = ex.onset_index, xa = x0 + i0 * (bw + gap), xb = x0 + (i0 + 3) * (bw + gap) - gap;
    const br = svgEl("path", { d: "M" + xa + " " + (base - mx * Hk - 26) + "V" + (base - mx * Hk - 40) + "H" + xb + "V" + (base - mx * Hk - 26), class: "rib-arrow" }, g);
    on(br, tTw + 0.5, null, { in: 0.3 }); say(g, (xa + xb) / 2, base - mx * Hk - 56, "the rains begin: " + longDate(ex.onset_date), "rib-cy", "middle", tTw + 0.6);
    void mx;
    const m = scene(t4, t5, "cut");
    qk(m, "A dasarian: a ten-day stretch", LX, 170, 700, word("reach.4", "dasarian", -0.3), t5);
    CRED1(t4 + 0.4, t5, "The rule: BMKG · the rain: CHIRPS (Climate Hazards Center, UC Santa Barbara), the study's record · " + CREDREL);
  }
  {
    // reach.5: every rice regency of Java lights as its rains usually begin; the study's counts stand beside them
    const t5 = at("reach.5", -0.3), t6 = at("reach.6", -0.3), tJ = word("reach.5", "Java's", -0.2), tSe = word("reach.5", "seasons", -0.3);
    tl.to(RL, Object.assign({}, JAVA, { duration: 2.0, ease: "sine.inOut" }), t5);
    tl.to(RL, { camLon: JAVA.camLon + 0.9, tgtLon: JAVA.tgtLon + 0.8, duration: t6 - t5 - 2.0, ease: "sine.inOut" }, t5 + 2.0);
    tl.set(RL, { litOrder: D.java.order_normal, litN: 0 }, t5);
    tl.to(RL, { litK: 0.9, duration: 0.5 }, tJ - 0.2);
    const regs = D.java.order_normal.map((c) => REG[c]), d0 = Date.UTC(2026, 8, 15), d1 = Date.UTC(2027, 0, 5), tA = tJ, tB = t6 - 1.0;
    const tOf = (iso) => { const [y, mo, d] = iso.split("-").map(Number); return tA + ((Date.UTC(y, mo - 1, d) - d0) / (d1 - d0)) * (tB - tA); };
    regs.forEach((r, k) => tl.set(RL, { litN: k + 1 }, tOf(r.normal)));
    const g = layer(t5, t6 + 0.1), X = (ms) => RIB.x0 + ((ms - d0) / (d1 - d0)) * (RIB.x1 - RIB.x0);
    svgEl("rect", { x: 0, y: 690, width: 1920, height: 200, fill: "url(#pp-low)" }, g);
    svgEl("line", { x1: RIB.x0, x2: RIB.x1, y1: RIB.y, y2: RIB.y, class: "rib-track" }, g);
    [[2026, 9], [2026, 10], [2026, 11], [2026, 12], [2027, 1]].forEach(([y, mo]) => { const xx = X(Date.UTC(y, mo - 1, 1)); if (xx < RIB.x0) return;
      svgEl("line", { x1: xx, x2: xx, y1: RIB.y - 7, y2: RIB.y + 7, class: "rib-tick" }, g); T(g, xx + 8, RIB.y + 30, MON[mo - 1].slice(0, 3), "rib-mo"); });
    const cur = svgEl("g", {}, g); svgEl("circle", { cx: 0, cy: 0, r: 8, class: "rib-dot cy" }, cur);
    tl.fromTo(cur, { x: RIB.x0, y: RIB.y }, { x: RIB.x1, y: RIB.y, duration: tB - tA, ease: "none", immediateRender: false }, tA);
    on(cur, tA - 0.1, t6, { in: 0.2 });
    say(g, RIB.x0, RIB.y - 22, "when each regency's rains usually begin", "rib-lab cy", "start", tA + 0.2, t6);
    const m = scene(t5, t6, "cut");
    on(counter1(m, "cy sm", String(F("g1_regencies")), "rice regencies on Java: districts, each its own map shape", LX, 170), tJ, t6, { in: 0.3, y: 10 });
    on(counter1(m, "gold sm", String(F("seasons")), "seasons dated, " + F("first_season") + " to " + F("last_season"), LX, 330), tSe - 0.2, t6, { in: 0.3, y: 10 });
    CRED1(t5 + 0.4, t6, "The study's dates, from CHIRPS rain with BMKG's rule · regency outlines: HDX COD-AB (BPS), CC BY-IGO · " + CREDREL);
    reliefOff(t6 + 0.3);
  }
  {
    // reach.6: the 45 seasons on a board: July to September warmth (NOAA's traditional index) across, days late up; the line rises
    const t6 = at("reach.6", -0.3), t7 = at("reach.7", -0.3), tL = word("reach.6", "later", -0.2), tAc = word("reach.6", "Across", -0.2), tN = word("reach.6", "nearly", -0.2);
    const M = D.mech;
    shot(t6, t7 + 0.2, { tx: 0.6, ty: 2.6, tz: 0, dist: 16.5, az: -16, el: 6, shiftX: 0.14, shiftY: 0.0 }, { fin: 0.6, fout: 0.5 });
    move(t6, t7 - t6, { az: 6, dist: 14.6 });
    const P = addU({ kind: "scatter", pts: M.seasons.map((s) => [s[0], s[1]]), xr: [-1.6, 2.2], yr: [-80, 60], w: 7.2, h: 5.0, x: 0.6, y: 0, z: 0, k: 0, line: [M.slope, M.intercept], lineK: 0, color: 0xffb547, size: 0.09, on: 1 }, t6, t7 + 0.2);
    tl.to(P, { k: 1, duration: 1.8, ease: "none" }, t6 + 0.5);
    tl.to(P, { lineK: 1, duration: 1.4, ease: "power2.inOut" }, tL);
    lab("<small>Across</small>NOAA's traditional index, July to September, °C", 0.6, -0.15, 0, t6 + 0.6, t7, "lab34 soft", { w: 600, dy: 22 });
    lab("<small>Up</small>days later than usual", -3.2, 5.1, 0, t6 + 0.7, t7, "lab34 soft", { w: 320, dx: -10, dy: -60 });
    spot("about " + Math.round(F("slope")) + " days later for each degree", 2.4, 3.6, 0, tAc + 0.4, t7, { w: 300, cls: "rt", dx: -318, dy: -60 });
    const m = scene(t6, t7, "cut");
    qk(m, F("seasons") + " seasons, " + F("first_season") + " to " + F("last_season"), LX, 200, 600, t6 + 0.4, t7);
    const c = counter1(m, "cy sm", "0 of " + F("g1_regencies"), "regencies with the same pattern", LX, 250); on(c, tN - 0.1, t7, { in: 0.3, y: 10 });
    roll(c.querySelector(".cnt-n"), Math.round(F("g1_share") * F("g1_regencies")), tN, 1.0, (v) => Math.round(v) + " of " + F("g1_regencies"));
    CRED1(t6 + 0.4, t7, "The study's dates from CHIRPS rain · NOAA PSL, Niño 3.4 (traditional), July to September");
  }
  {
    // the In short, over Java with its regencies lit
    const t7 = at("reach.7", -0.3), tE = END("reach") + 0.1;
    reliefOn(t7, Object.assign({}, JAVA, { camLon: JAVA.camLon - 2.2, tgtLon: JAVA.tgtLon - 1.6, camAlt: JAVA.camAlt + 0.6, litOrder: D.java.order_normal, litN: D.java.order_normal.length, litK: 0.85 }));
    tl.to(RL, { camLon: JAVA.camLon - 0.9, tgtLon: JAVA.tgtLon - 0.4, duration: tE - t7, ease: "sine.inOut" }, t7);
    inShort("reach.7", { em: ["later", "nearly", "every"], w: 820 });
    CRED1(t7 + 0.3, tE - 0.1, "The study's dates, CHIRPS rain · NOAA PSL · " + CREDREL);
    reliefOff(tE + 0.2);
    tl.set(RL, { litK: 0, litN: 0 }, tE + 0.25);
  }

  // ═════════════ 4 · less rice, or later rice? (the studio: the year's harvest month by month as columns) ═════════════
  {
    const c0 = START("harvest") + 0.3, tE = END("harvest") + 0.1, H = D.harvest.months, K = 0.42, xs = (i) => -5.06 + 0.92 * i, AX = 6.5;
    const t2 = at("harvest.2", -0.3), t3 = at("harvest.3", -0.3), t4 = at("harvest.4", -0.3), t5 = at("harvest.5", -0.3), t6 = at("harvest.6", -0.3);
    const t7 = at("harvest.7", -0.3), t8 = at("harvest.8", -0.3), t9 = at("harvest.9", -0.3);
    // the twelve months, from 2023; each year is the same twelve columns, changing height and colour
    shot(c0, t5 + 0.1, { tx: 0.9, ty: 2.6, tz: 0, dist: 21, az: -20, el: 13, shiftX: 0.2, shiftY: -0.09 }, { fin: 0.8, fout: 0.45 });
    const MB = addU({ kind: "bars", bars: H["2023"].map((v, i) => ({ x: xs(i), z: 0, w: 0.72, d: 0.72, h: v * K, style: "rkSteel", grow: 0 })) }, c0, t5 + 0.1);
    MB.bars.forEach((b, i) => tl.to(b, { grow: 1, duration: 0.8, ease: "power3.out" }, c0 + 0.4 + i * 0.06));
    const setYear = (y, t, from, to, style, d) => MB.bars.slice(from, to).forEach((b, k) => { const i = from + k;
      tl.set(b, { style }, t + k * 0.03); tl.to(b, { h: H[y][i] * K, duration: d || 0.9, ease: "power2.inOut" }, t + k * 0.03); });
    const mlab = (t1) => ["J", "F", "M", "A", "M", "J", "J", "A", "S", "O", "N", "D"].forEach((c, i) => lab(c, xs(i), 0, 0.75, word("harvest.2", "every", -0.2) + i * 0.03, t1, "lab34 soft", { w: 60, dy: 6 }));
    // harvest.1: the question; harvest.2: the answer first, then 2024 against 2023
    const tAns = word("harvest.2", "BPS", -0.2), t24 = word("harvest.2", "January", -0.2), tTn = word("harvest.2", "about", -0.2), tYr = word("harvest.2", "But", -0.1);
    const tMo = word("harvest.2", "about", -0.2, 2), tPc = word("harvest.2", "about", -0.2, 3);
    move(c0, t2 - c0, { az: -12, dist: 20 });
    move(t2, t3 - t2, { az: 2, dist: 19.4 });
    const m1 = scene(c0, t3, "cut");
    kinPart(m1, "harvest.1", 0, 99, { x: LX, y: 190, w: 760, size: 70, em: ["less", "later"], out: t2 + 0.2 });
    kinPart(m1, "harvest.2", 0, 4, { x: LX, y: 190, w: 760, size: 70, em: ["later,", "less."], out: tAns + 0.6 });
    mlab(t5);
    qk(m1, "Rice harvested each month, 2023", LX, 190, 760, tAns + 0.7, t24);
    qk(m1, "2024, after the late rains of 2023, against 2023", LX, 190, 760, t24, t3);
    setYear("2024", t24 + 0.1, 0, 4, "rkAmber");
    const ca = counter1(m1, "", "0%", "January to April 2024", LX, 240); on(ca, t24 + 0.2, t3, { in: 0.3, y: 10 });
    roll(ca.querySelector(".cnt-n"), Math.abs(F("f24_janapr")) * 100, t24 + 0.3, 1.1, (v) => "−" + v.toFixed(2) + "%");
    on(box(m1, "note", "about <b>" + F("loss_janapr_2024_mt").toFixed(1) + " million tonnes</b> of grain", LX, 360, 600), tTn, t3, { in: 0.35, y: 8 });
    setYear("2024", tYr + 0.1, 4, 12, "rkAmber");
    const cy = counter1(m1, "cy", "0%", "the whole year 2024", LX, 430); on(cy, tYr, t3, { in: 0.3, y: 10 });
    roll(cy.querySelector(".cnt-n"), Math.abs(F("f24_year")) * 100, tYr + 0.1, 1.0, (v) => "−" + v.toFixed(2) + "%");
    on(box(m1, "note", "about <b>" + F("loss_year_2024_mt").toFixed(2) + " million tonnes</b>: about " + Math.round(F("loss_year_month_share") * 100) + "% of one average month's harvest that year", LX, 550, 600), tMo, t3, { in: 0.35, y: 8 });
    // one average month of 2024, beside the year, and the year's loss in it
    tl.to(U, { tx: 2.2, dist: 22.5, az: -6, duration: 1.4, ease: "sine.inOut" }, tMo - 0.4);
    const AV = addU({ kind: "column", x: AX, z: 0, w: 1.1, d: 1.1, h: F("avg_month_2024_mt") * K, grow: 0, on: 1, color: 0xdce6f0 }, tMo, t3 + 0.1);
    const LS = addU({ kind: "bars", bars: [{ x: AX, z: 0, w: 0.86, d: 0.86, h: F("loss_year_2024_mt") * K, style: "rkCoral", grow: 0 }] }, tMo, t3 + 0.1);
    tl.to(AV, { grow: 1, duration: 0.8, ease: "power2.out" }, tMo + 0.1); tl.to(LS.bars[0], { grow: 1, duration: 0.8, ease: "power2.out" }, tPc);
    lab("<small>One average month, 2024</small>about " + F("avg_month_2024_mt").toFixed(1) + " million tonnes<em>coral: the year's loss, about " + Math.round(F("loss_year_month_share") * 100) + "% of it</em>", AX, F("avg_month_2024_mt") * K, 0, tMo + 0.5, t3, "lab34", { w: 280, dx: -240, dy: -150 });
    CRED1(c0 + 0.4, t3, "BPS, rice production by month, tonnes of dry unhusked grain (GKG) · BPS national totals, 2023 and 2024");
    // harvest.3: 2020 against 2019, faster
    const m3 = scene(t3, t4, "cut");
    tl.to(U, { tx: 0.9, dist: 20, az: -16, duration: 1.0, ease: "sine.inOut" }, t3);
    setYear("2019", t3 + 0.1, 0, 12, "rkSteel", 0.7);
    qk(m3, "2020, after the late rains of 2019, against 2019", LX, 190, 760, t3 + 0.2, t4);
    setYear("2020", word("harvest.3", "January", -0.1), 0, 4, "rkAmber", 0.7);
    setYear("2020", word("harvest.3", "year", -0.4), 4, 12, "rkAmber", 0.7);
    const c3 = counter1(m3, "", "0%", "January to April 2020", LX, 240); on(c3, word("harvest.3", "fell", -0.2), t4, { in: 0.3, y: 10 });
    roll(c3.querySelector(".cnt-n"), Math.abs(F("f20_janapr")) * 100, word("harvest.3", "fell", -0.1), 0.9, (v) => "−" + v.toFixed(1) + "%");
    on(counter1(m3, "cy", sgn(F("f20_year") * 100, 2) + "%", "the whole year 2020: flat", LX, 430), word("harvest.3", "year", -0.2), t4, { in: 0.3, y: 10 });
    CRED1(t3 + 0.2, t4, "BPS, rice production by month, tonnes of dry unhusked grain");
    // harvest.4: where the rice went: back to 2024; in most years March is the biggest month; in 2024, April. Then the January to
    // April fall as an empty column, filling to what May to December made up
    const m4 = scene(t4, t5, "cut");
    const tMr = word("harvest.4", "March", -0.2), tAp = word("harvest.4", "April", -0.2), tDe = word("harvest.4", "December", -0.2);
    setYear("2023", t4 + 0.1, 0, 12, "rkSteel", 0.6);
    setYear("2024", tMr - 0.4, 0, 12, "rkAmber", 0.8);
    kinPart(m4, "harvest.4", 0, 9, { x: LX, y: 190, w: 760, size: 64, em: ["later."], out: tMr - 0.2 });
    lab("March", xs(2), H["2024"][2] * K, 0, tMr, tDe, "lab34 soft", { w: 160, dy: -60 });
    lab("April<em>" + F("apr_mar_2024").toFixed(2) + " times March, 2024</em>", xs(3), H["2024"][3] * K, 0, tAp + 0.2, tDe, "lab34 hot", { w: 300, dx: 30, dy: -70 });
    tl.to(U, { tx: 2.2, dist: 22.5, az: -4, duration: 1.4, ease: "sine.inOut" }, tDe - 0.6);
    const FG = addU({ kind: "column", x: AX, z: 0, w: 1.1, d: 1.1, h: F("loss_janapr_2024_mt") * K, grow: 0, on: 1, color: 0xffb27a }, tDe - 0.3, t5 + 0.1);
    const FB = addU({ kind: "bars", bars: [{ x: AX, z: 0, w: 0.86, d: 0.86, h: F("loss_janapr_2024_mt") * F("f24_back") * K, style: "rkAmber", grow: 0 }] }, tDe - 0.3, t5 + 0.1);
    tl.to(FG, { grow: 1, duration: 0.7, ease: "power2.out" }, tDe - 0.2); tl.to(FB.bars[0], { grow: 1, duration: 1.6, ease: "power1.inOut" }, tDe + 0.6);
    lab("<small>January to April's fall, 2024</small>about " + F("loss_janapr_2024_mt").toFixed(1) + " million tonnes<em>filled: about " + Math.round(F("f24_back") * 100) + "% made up, May to December</em>", AX, F("loss_janapr_2024_mt") * K, 0, tDe, t5, "lab34", { w: 300, dx: -260, dy: -170 });
    CRED1(t4 + 0.2, t5, "BPS, rice production by month, 2023 and 2024, tonnes of dry unhusked grain");
    // harvest.5: 1997/98, the only El Niño higher than this one on the official index: the fall in rice as a hundred blocks, ninety lit
    const tUn = word("harvest.5", "unplanted", -0.2), tOv = word("harvest.5", "Over", -0.2);
    shot(t5, t6 + 0.1, { tx: 0, ty: 0.9, tz: 0, dist: 19, az: -30, el: 36, shiftX: 0.22, shiftY: -0.02 }, { fin: 0.5, fout: 0.4 });
    move(t5, t6 - t5, { az: -12, el: 32, dist: 18 });
    const WF = addU({ kind: "waffle", n: 100, cols: 10, size: 0.5, gap: 0.1, x: 0, z: 0, show: 0, style: "rkSteel", paint: [{ from: 0, to: 90, k: 0, style: "rkAmber", lift: 0.12 }] }, t5, t6 + 0.1);
    tl.to(WF, { show: 100, duration: 1.4, ease: "none" }, t5 + 0.4);
    tl.to(WF.paint[0], { k: 1, duration: 1.4, ease: "none" }, tOv);
    const m5 = scene(t5, t6, "cut");
    kinPart(m5, "harvest.5", 0, 5, { x: LX, y: 190, w: 700, size: 64, em: ["less."], out: tUn });
    qk(m5, "1997/98: the fall in rice, as 100 blocks", LX, 190, 700, tUn, t6);
    const c5 = counter1(m5, "", "over 0%", "from fields left unplanted after the late rains", LX, 240); on(c5, tOv - 0.1, t6, { in: 0.3, y: 10 });
    roll(c5.querySelector(".cnt-n"), F("fao_share"), tOv, 1.4, (v) => "over " + Math.round(v) + "%");
    CRED1(t5 + 0.2, t6, "FAO and WFP, crop and food supply assessment for Indonesia, " + longDate("1998-04-17"));
    // harvest.6: September 2026 against September 2025, as BPS released it on 2 November 2026
    const tSp = word("harvest.6", "September", -0.2), t18 = word("harvest.6", "below", -0.4);
    shot(t6, t7 + 0.1, { tx: 0.2, ty: 2.0, tz: 0, dist: 15.5, az: -22, el: 12, shiftX: 0.22, shiftY: -0.04 }, { fin: 0.5, fout: 0.4 });
    move(t6, t7 - t6, { az: -6, dist: 14.8 });
    const SB = addU({ kind: "bars", bars: [{ x: -1.0, z: 0, w: 1.4, d: 1.4, h: F("sep25_mt") * 0.5, style: "rkSteel", grow: 0 }, { x: 1.2, z: 0, w: 1.4, d: 1.4, h: F("sep26_mt") * 0.5, style: "rkAmber", grow: 0 }] }, t6, t7 + 0.1);
    tl.to(SB.bars[0], { grow: 1, duration: 0.8, ease: "power3.out" }, t6 + 0.4); tl.to(SB.bars[1], { grow: 1, duration: 0.9, ease: "power3.out" }, tSp);
    lab("<small>September 2025</small>" + F("sep25_mt").toFixed(2) + " Mt", -1.0, F("sep25_mt") * 0.5, 0, t6 + 0.8, t7, "lab34", { w: 260, dy: -90 });
    lab("<small>September 2026</small>" + F("sep26_mt").toFixed(2) + " Mt", 1.2, F("sep26_mt") * 0.5, 0, tSp + 0.6, t7, "lab34 hot", { w: 260, dy: -90 });
    const m6 = scene(t6, t7, "cut");
    qk(m6, "BPS, " + longDate(F("sep26_release")) + ": September measured", LX, 190, 760, t6 + 0.3, t7);
    const c6 = counter1(m6, "", "0%", "September 2026 against September 2025", LX, 240); on(c6, t18, t7, { in: 0.3, y: 10 });
    roll(c6.querySelector(".cnt-n"), F("sep26_fall"), t18 + 0.1, 0.9, (v) => "−" + Math.round(v) + "%");
    CRED1(t6 + 0.2, t7, "BPS, Berita Resmi Statistik of " + longDate(F("sep26_release")) + ": rice production, million tonnes of dry unhusked grain");
    // harvest.7: no forecast (the study's lost to a three-year average); a scenario instead: January to April 2027 if it fell as 2024's
    // did, or as 2020's, against January to April 2026
    const tSc = word("harvest.7", "scenario", -0.3), t20 = word("harvest.7", "against", -0.2), SK = 0.13;
    shot(t7, t9 + 0.1, { tx: 0.2, ty: 2.2, tz: 0, dist: 17.5, az: -20, el: 12, shiftX: 0.22, shiftY: -0.03 }, { fin: 0.5, fout: 0.5 });
    move(t7, t8 - t7, { az: -6, dist: 15.8 });
    const SC = addU({ kind: "bars", bars: [{ x: -2.4, z: 0, w: 1.4, d: 1.4, h: F("scen_from") / 1e6 * SK, style: "rkSteel", grow: 0 },
      { x: 0, z: 0, w: 1.4, d: 1.4, h: F("scen_like24") / 1e6 * SK, style: "rkAmber", grow: 0 }, { x: 2.4, z: 0, w: 1.4, d: 1.4, h: F("scen_like20") / 1e6 * SK, style: "rkAmber", grow: 0 }] }, t7, t9 + 0.1);
    tl.to(SC.bars[0], { grow: 1, duration: 0.9, ease: "power3.out" }, t7 + 0.5);
    tl.to(SC.bars[1], { grow: 1, duration: 0.9, ease: "power3.out" }, tSc + 0.6);
    tl.to(SC.bars[2], { grow: 1, duration: 0.9, ease: "power3.out" }, tSc + 1.0);
    lab("<small>January to April 2026</small>" + (F("scen_from") / 1e6).toFixed(1) + " Mt", -2.4, F("scen_from") / 1e6 * SK, 0, t7 + 1.0, t8, "lab34", { w: 280, dy: -90 });
    lab("<small>2027, if it falls as 2024 did</small>" + (F("scen_like24") / 1e6).toFixed(1) + " Mt", 0, F("scen_like24") / 1e6 * SK, 0, tSc + 1.0, t8, "lab34 hot", { w: 280, dy: -90 });
    lab("<small>As 2020 did</small>" + (F("scen_like20") / 1e6).toFixed(1) + " Mt", 2.4, F("scen_like20") / 1e6 * SK, 0, tSc + 1.4, t8, "lab34 hot", { w: 240, dy: -90 });
    const m7 = scene(t7, t8, "cut");
    note(m7, "No forecast: tested on past years, the study's harvest forecast did worse than the average of the " + F("g4_years") + " years before.", LX, 190, 560, word("harvest.7", "forecast", -0.3), t8);
    note(m7, "<em>Arithmetic, not a forecast:</em> January to April 2026, cut by 2024's fall or by 2020's.", LX, 330, 560, tSc + 1.2, t8);
    CRED1(t7 + 0.2, t8, "BPS, rice production by month · the study's arithmetic (scenarios, not forecasts), million tonnes of dry unhusked grain");
    // harvest.8: the two tests set before the season, as two dates on a ribbon through 2027
    const RIB = { x0: LX, x1: RX, y: 660 };                            // (higher than the other ribbons: the studio is empty under it)
    const g8 = layer(t8 + 0.1, t9), Y0 = Date.UTC(2027, 0, 1), Y1 = Date.UTC(2028, 0, 1), X = (y, mo) => RIB.x0 + ((Date.UTC(y, mo - 1, 1) - Y0) / (Y1 - Y0)) * (RIB.x1 - RIB.x0);
    move(t8, t9 - t8, { az: 6, dist: 18 });
    tl.to(SC.bars, { grow: 0, duration: 0.6, ease: "power2.in" }, t8);
    svgEl("rect", { x: 0, y: 640, width: 1920, height: 250, fill: "url(#pp-low)" }, g8);
    svgEl("line", { x1: RIB.x0, x2: RIB.x1, y1: RIB.y, y2: RIB.y, class: "rib-track" }, g8);
    for (let mo = 1; mo <= 12; mo++) { const xx = X(2027, mo); svgEl("line", { x1: xx, x2: xx, y1: RIB.y - 7, y2: RIB.y + 7, class: "rib-tick" }, g8); if (mo % 2 === 1) T(g8, xx + 8, RIB.y + 30, MON[mo - 1].slice(0, 3), "rib-mo"); }
    T(g8, RIB.x0, RIB.y - 22, "2027", "rib-mo");
    const pin = (ym, txt, t) => { const [y, mo] = ym.split("-").map(Number), xx = X(y, mo) + (X(y, mo + 1 > 12 ? 1 : mo + 1) - X(y, mo)) / 2, p = svgEl("g", {}, g8);
      svgEl("line", { x1: xx, x2: xx, y1: RIB.y, y2: RIB.y - 108, class: "mark" }, p); svgEl("circle", { cx: xx, cy: RIB.y, r: 8, class: "rib-dot" }, p);
      const a = xx > 1400 ? "end" : "start", dx = xx > 1400 ? -12 : 12; T(p, xx + dx, RIB.y - 112, monthYear(ym), "rib-hot", a); T(p, xx + dx, RIB.y - 84, txt, "rib-soft", a); tl.fromTo(p, { autoAlpha: 0, y: -20 }, { autoAlpha: 1, y: 0, duration: 0.4, ease: "back.out(1.6)" }, t); };
    pin(F("e1a_when"), "Will April 2027 beat March?", word("harvest.8", "Will", -0.2));
    pin(F("e1b_when"), "The crop year: later, or less?", word("harvest.8", "crop", -0.2));
    const m8 = scene(t8, t9, "cut");
    qk(m8, "Two tests, set before this season", LX, 190, 760, t8 + 0.2, t9);
    note(m8, "Later, not much less: the crop year, October to September, falls by <em>less than half as much</em> as January to April.", LX, 240, 560, word("harvest.8", "That", -0.2), t9);
    CRED1(t8 + 0.2, t9, "The study's checks, set before the 2026/27 season (its plan, October 2026), scored on BPS's releases");
    // In short: the twelve months of 2024 again
    shot(t9, tE, { tx: 0.9, ty: 2.0, tz: 0, dist: 20.5, az: 14, el: 13, shiftX: 0.24, shiftY: 0.02 }, { fin: 0.5, fout: 0.45 });
    move(t9, tE - t9, { az: 2, dist: 19.5 });
    const MS = addU({ kind: "bars", bars: H["2024"].map((v, i) => ({ x: xs(i), z: 0, w: 0.72, d: 0.72, h: v * K, style: "rkAmber", grow: 0 })) }, t9, tE);
    MS.bars.forEach((b, i) => tl.to(b, { grow: 1, duration: 0.7, ease: "power3.out" }, t9 + 0.2 + i * 0.05));
    inShort("harvest.9", { em: ["later,", "less,"], w: 820 });
    CRED1(t9 + 0.2, tE - 0.1, "BPS, rice production by month, 2024, tonnes of dry unhusked grain");
  }

  // ═════════════ 5 · when will the rain come? (Indonesia in relief: BMKG's zones as a hundred blocks; Java's regencies on a ribbon) ═════════════
  {
    const c0 = START("rains") + 0.3, t2 = at("rains.2", -0.3), t3 = at("rains.3", -0.3), t4 = at("rains.4", -0.3);
    const tZo = word("rains.2", "zone,", -0.2), tLt = word("rains.2", "late", -0.2), tMo = word("rains.3", "most", -0.2), tBy = word("rains.3", "By", -0.2), tJv = word("rains.3", "Java,", -0.2);
    const zl = Math.round((100 * F("bmkg_late")) / F("bmkg_zones")), zb = Math.round((100 * F("bmkg_begun")) / F("bmkg_zones"));
    const ZV = { camLon: 110.2, camLat: -12.6, camAlt: 4.6, tgtLon: 110.2, tgtLat: -4.6, tgtAlt: 0, fov: 34, shiftX: 0.16, shiftY: 0.02 };
    reliefOn(c0, Object.assign({}, INDO, { borders: 0.25 }), { fin: 0.9 });
    tl.to(RL, { camLon: INDO.camLon - 2, camAlt: INDO.camAlt - 1.5, duration: t2 - c0, ease: "sine.inOut" }, c0);
    tl.to(RL, Object.assign({}, ZV, { duration: 2.6, ease: "sine.inOut" }), tZo - 0.4);
    tl.to(RL, { camLon: ZV.camLon + 0.8, camAlt: ZV.camAlt - 0.3, duration: tJv - tZo - 2.4, ease: "sine.inOut" }, tZo + 2.2);
    waffle(0, 100, tZo + 0.4, 0.01);
    waffle(1, zl, tLt + 0.1, 0.016);
    place("<small>BMKG, " + longDate(F("bmkg_late_date")) + "</small>rains expected late in " + nf(F("bmkg_late")) + " of " + nf(F("bmkg_zones")) + " zones", RCOL[100 + 9].lon + 0.25, RCOL[100 + 9].lat, tLt + 0.8, tBy, { w: 320, alt: WZ + 0.05 });
    place("one block: 1% of the zones", RCOL[0].lon, RCOL[0].lat, tZo + 1.0, tBy, { w: 300, alt: WZ + 0.05, dx: -318, cls: "rt" });
    // 2 October: most of the country in November or December; by 31 October only 59 zones had begun
    place("<small>BMKG, " + longDate(F("bmkg_when_date")) + "</small>most zones expected in November (" + F("bmkg_nov") + ") or December (" + F("bmkg_dec") + ")", RCOL[100 + 9].lon + 0.25, RCOL[100 + 9].lat, tMo, tBy, { w: 340, alt: WZ + 0.05, dy: -120 });
    waffleOff(1, tBy - 0.2);
    waffle(2, zb, tBy + 0.5, 0.06);
    place("<small>BMKG, " + longDate(F("bmkg_begun_date")) + "</small>" + F("bmkg_begun") + " of " + nf(F("bmkg_zones")) + " zones in the rainy season", RCOL[200 + 7].lon + 0.25, RCOL[200].lat, tBy + 1.0, tJv - 0.4, { w: 320, alt: WZ + 0.05, cls: "cyspot" });
    // on Java, only a small part of Bogor
    tl.to(RL, { camLon: 106.9, camLat: -11.2, camAlt: 2.9, tgtLon: 106.8, tgtLat: -6.6, shiftX: 0.16, shiftY: 0.0, duration: 2.0, ease: "sine.inOut" }, tJv - 0.6);
    tl.set(RL, { hot: ["3201", "-"], hotK: 0, hotLift: 0 }, tJv - 0.6);
    tl.to(RL, { hotK: 1, hotLift: 0.05, duration: 0.6 }, tJv + 0.4);
    place("<small>On Java</small>only a small part of Bogor (BMKG)", REG["3201"].lon, REG["3201"].lat, tJv + 0.6, t4, { w: 300, cls: "cyspot" });
    const m = scene(c0, t4, "cut");
    kinPart(m, "rains.1", 0, 99, { x: LX, y: 190, w: 760, size: 70, em: ["your", "regency?"], out: t2 + 0.6 });
    qk(m, "A season zone: an area with a clear rainy and dry season", LX, 190, 760, tZo, tLt + 2.4);
    note(m, "BMKG's zones are not regencies: a regency can hold several zones, and a zone several regencies.", LX, 236, 560, tZo + 1.0, tLt + 2.4);
    CRED1(c0 + 0.4, tBy - 0.2, "BMKG, season outlooks of " + longDate(F("bmkg_late_date")) + " and " + longDate(F("bmkg_when_date")) + ", in BMKG's words · " + CREDREL);
    CRED1(tBy - 0.2, t4, "BMKG, Analisis Dinamika Atmosfer Dasarian III Oktober 2026 (" + longDate("2026-11-03") + "), in BMKG's words · " + CREDREL);
    waffleOff(0, tJv - 0.6); waffleOff(2, tJv - 0.6);
    tl.to(RL, { hotK: 0, duration: 0.5 }, t4 - 0.4);
  }
  // the study's outlook on a ribbon from September 2026 to April 2027: each regency lights cyan on its usual date, amber on the outlook's
  {
    const t4 = at("rains.4", -0.3), t5 = at("rains.5", -0.3), t6 = at("rains.6", -0.3), tE = END("rains") + 0.1;
    const tOu = word("rains.4", "outlook", -0.2), tTy = word("rains.4", "typical", -0.3), tUs = word("rains.4", "usually", -0.2), tCo = word("rains.4", "come", -0.2);
    tl.to(RL, Object.assign({}, JAVA, { shiftY: -0.04, duration: 2.2, ease: "sine.inOut" }), t4);
    tl.to(RL, { camLon: JAVA.camLon + 1.2, tgtLon: JAVA.tgtLon + 1.0, duration: t6 - t4 - 2.2, ease: "sine.inOut" }, t4 + 2.2);
    const d0 = Date.UTC(2026, 8, 1), d1 = Date.UTC(2027, 4, 1), X = (ms) => RIB.x0 + ((ms - d0) / (d1 - d0)) * (RIB.x1 - RIB.x0);
    const ms = (iso) => { const [y, mo, d] = iso.split("-").map(Number); return Date.UTC(y, mo - 1, d); };
    const tA = tOu + 0.4, tB = tCo + 0.4, tOf = (iso) => tA + ((ms(iso) - d0) / (d1 - d0)) * (tB - tA);
    tl.set(RL, { litOrder: D.java.order_normal, litN: 0, litK: 0 }, t4);
    tl.to(RL, { litK: 0.85, duration: 0.4 }, tA);
    D.java.order_normal.forEach((c, k) => tl.set(RL, { litN: k + 1 }, tOf(REG[c].normal)));
    D.java.order_central.forEach((c) => { HJ.fill[c] = lin(255, 150, 60, 0.7); });
    tl.set(HJ, { order: D.java.order_central, n: 0, k: 0, key: "hj-out" }, t4);
    tl.set(RL, { heat: HJ }, t4);
    tl.to(HJ, { k: 1, duration: 0.4 }, tA);
    D.java.order_central.forEach((c, k) => tl.set(HJ, { n: k + 1 }, tOf(REG[c].central)));
    tl.to(RL, { litK: 0.25, duration: 0.8 }, tB);
    const g = layer(t4 + 0.1, tE), cur = svgEl("g", {}, g), CT = T(cur, 0, -22, "", "rib-curt", "middle");
    svgEl("rect", { x: 0, y: 690, width: 1920, height: 200, fill: "url(#pp-low)" }, g);
    svgEl("line", { x1: RIB.x0, x2: RIB.x1, y1: RIB.y, y2: RIB.y, class: "rib-track" }, g);
    for (let k = 0; k < 8; k++) { const y = k < 4 ? 2026 : 2027, mo = ((8 + k) % 12) + 1, xx = X(Date.UTC(y, mo - 1, 1));
      svgEl("line", { x1: xx, x2: xx, y1: RIB.y - 7, y2: RIB.y + 7, class: "rib-tick" }, g); T(g, xx + 8, RIB.y + 30, MON[mo - 1].slice(0, 3) + (mo === 1 ? " 2027" : mo === 9 ? " 2026" : ""), "rib-mo"); }
    svgEl("circle", { cx: 0, cy: 0, r: 8, class: "rib-dot" }, cur); g.appendChild(cur);
    tl.fromTo(cur, { x: RIB.x0, y: RIB.y }, { x: RIB.x1, y: RIB.y, duration: tB - tA, ease: "none", immediateRender: false }, tA);
    for (let k = 0; k <= 32; k++) { const tt = tA + (k / 32) * (tB - tA), dd = new Date(d0 + (k / 32) * (d1 - d0)); tl.set(CT, { textContent: dd.getUTCDate() + " " + MON[dd.getUTCMonth()].slice(0, 3) + " " + dd.getUTCFullYear() }, tt); }
    on(cur, tA - 0.1, tB + 0.6, { in: 0.2 });
    const xr = X(ms(F("rain_through")));
    const rr = svgEl("g", {}, g); svgEl("line", { x1: xr, x2: xr, y1: RIB.y + 12, y2: RIB.y - 130, class: "mark" }, rr); T(rr, xr + 8, RIB.y - 136, "the rain record ends: " + longDate(F("rain_through")), "rib-soft");
    on(rr, tOf(F("rain_through")), t6, { in: 0.3 });
    // the typical regency's two dates
    const xa = X(ms(F("typ_normal"))), xb = X(ms(F("typ_expected")));
    const tw = svgEl("g", {}, g);
    svgEl("rect", { x: xa - 4, y: RIB.y - 10, width: 8, height: 20, rx: 3, class: "rib-block" }, tw); svgEl("rect", { x: xb - 4, y: RIB.y - 10, width: 8, height: 20, rx: 3, class: "rib-block hot" }, tw);
    const ar = svgEl("path", { d: "M" + (xa + 8) + " " + (RIB.y - 40) + "H" + (xb - 8) + "M" + (xb - 20) + " " + (RIB.y - 49) + "L" + (xb - 8) + " " + (RIB.y - 40) + "L" + (xb - 20) + " " + (RIB.y - 31), class: "rib-arrow" }, tw);
    void ar; T(tw, (xa + xb) / 2, RIB.y - 56, "about " + F("outlook_weeks") + " weeks", "rib-hot", "middle");
    T(tw, xa, RIB.y - 86, "the typical regency, usually: about " + dayMonth(F("typ_normal")), "rib-lab cy", "end"); T(tw, xb + 6, RIB.y - 86, "expected: about " + dayMonth(F("typ_expected")), "rib-lab", "start");
    on(tw, tUs, t6, { in: 0.35, y: -8 });
    const m = scene(t4, t6, "cut");
    qk(m, "The study's outlook, issued " + longDate(F("outlook_issued")), LX, 170, 760, t4 + 0.3, t6);
    const c4 = counter1(m, "", "0 days", "later than usual, for the typical one of " + F("outlook_regencies") + " rice regencies", LX, 216); on(c4, tTy, t5, { in: 0.3, y: 10 });
    roll(c4.querySelector(".cnt-n"), F("outlook_later"), tTy + 0.1, 1.0, (v) => "about " + Math.round(v) + " days");
    note(m, "<em>Later than in any season since " + F("first_season") + ":</em> the latest, " + F("latest_median_season") + "/" + String(F("latest_median_season") + 1).slice(2) + ", was about " + Math.round(F("latest_median_days")) + " days.", LX, 216, 600, t5 + 0.2, t6);
    note(m, "A research test, not BMKG's forecast; checked against the real rains by " + longDate(F("g10_by")) + ".", LX, 330, 600, word("rains.5", "test", -0.2), t6);
    CRED1(t4 + 0.2, t6, "The study's outlook of " + longDate(F("outlook_issued")) + ", from CHIRPS rain and NOAA's indices · regency outlines: HDX COD-AB (BPS) · " + CREDREL);
    // In short, over the map with the outlook's dates glowing
    tl.to(RL, { camLon: JAVA.camLon - 1.4, tgtLon: JAVA.tgtLon - 1.0, camAlt: JAVA.camAlt + 0.5, duration: tE - t6, ease: "sine.inOut" }, t6);
    inShort("rains.6", { em: ["late", "seven", "test,"], w: 820 });
    CRED1(t6 + 0.2, tE - 0.1, "BMKG · the study's outlook (a research test) · " + CREDREL);
    reliefOff(tE + 0.2);
    tl.set(HJ, { k: 0, n: 0 }, tE + 0.25); tl.set(RL, { litK: 0, litN: 0 }, tE + 0.25);
  }

  // ═════════════ 6 · will rice cost more? (prices as blocks and lines that drift; no retail prices) ═════════════
  {
    const c0 = START("prices") + 0.3, t2 = at("prices.2", -0.3), t3 = at("prices.3", -0.3), t4 = at("prices.4", -0.3), t5 = at("prices.5", -0.3), tE = END("prices") + 0.1;
    const P = D.prices, m0 = P.mill_prev, m1 = F("mill_date"), A = P.mill[m0], B = P.mill[m1];
    // the mill: premium and medium, a year apart, as solid blocks on one scale
    const g2 = layer(c0, t3 + 0.2), base = 760, KP = 0.032, bw = 150, gx = (i) => 1000 + i * 190;
    pan(g2, c0, t3 + 0.2, 1380, 600, 1.06, -40);
    const tPr = word("prices.2", "premium", -0.2), tMd = word("prices.2", "medium", -0.2), tBg = word("prices.2", "That", -0.2);
    [[A[0], "steel", 0], [B[0], "warm", 1], [A[1], "steel", 2.25], [B[1], "gas", 3.25]].forEach(([v, cls, i], k) => {
      const t = k === 0 ? t2 + 0.3 : k === 2 ? t2 + 0.5 : k < 2 ? tPr + 0.3 : tMd + 0.3; vb(g2, gx(i), base, bw, v * KP, cls, t, 0.8);
      say(g2, gx(i) + bw / 2, base - v * KP - 26, "Rp " + nf(v), "tick-s" + (k % 2 ? " hot" : ""), "middle", t + 0.5); });
    say(g2, gx(0.5) + bw / 2, base + 40, "Premium", "rib-lab", "middle", t2 + 0.4); say(g2, gx(2.75) + bw / 2, base + 40, "Medium", "rib-lab", "middle", t2 + 0.6);
    say(g2, gx(0) + bw / 2, base + 72, monthYear(m0), "tick-s", "middle", t2 + 0.4); say(g2, gx(1) + bw / 2, base + 72, monthYear(m1), "tick-s hot", "middle", tPr + 0.3);
    const m2 = scene(c0, t3, "cut");
    kinPart(m2, "prices.1", 0, 99, { x: LX, y: 190, w: 760, size: 70, em: ["cost", "more?"], out: t2 + 0.6 });
    qk(m2, "Rice at the mill, rupiah a kilogram", LX, 190, 700, t2 + 0.6, t3);
    const cp = counter1(m2, "", "+0%", "premium rice, " + monthYear(m1) + ", against a year earlier", LX, 240); on(cp, tPr, t3, { in: 0.3, y: 10 });
    roll(cp.querySelector(".cnt-n"), F("mill_premium_yoy"), tPr + 0.1, 0.9, (v) => "+" + v.toFixed(1) + "%");
    const cm = counter1(m2, "gold sm", "+0%", "medium rice", LX, 400); on(cm, tMd, t3, { in: 0.3, y: 10 });
    roll(cm.querySelector(".cnt-n"), F("mill_medium_yoy"), tMd + 0.1, 0.8, (v) => "+" + v.toFixed(1) + "%");
    const cb = counter1(m2, "sm", "Rp 0", "more for a " + F("bag_kg") + "-kilogram bag of premium rice at the mill, than a year before", LX, 540); cb.style.maxWidth = "620px";
    on(cb, tBg, t3, { in: 0.3, y: 10 }); roll(cb.querySelector(".cnt-n"), Math.round(F("bag_rise_rp") / 100) * 100, tBg + 0.3, 1.1, (v) => "about Rp " + nf(Math.round(v / 100) * 100));
    CRED1(c0 + 0.4, t3, "BPS, Berita Resmi Statistik 96/10/Th. XXIX (" + longDate("2026-10-01") + "): rice prices at the mill · a bag's rise: the study's arithmetic");
    // abroad: world rice in rupiah and Indonesia's wholesale price, January 2021 to September 2026, as two lines with blocks at their ends
    const g3 = layer(t3, tE), M = P.months, n = M.length, X0 = 840, X1 = 1650, YB = 760, KY = 0.034, px = (i) => X0 + (i / (n - 1)) * (X1 - X0), py = (v) => YB - (v - 4000) * KY;
    pan(g3, t3, tE, 1250, 560, 1.06, -46);
    [6000, 9000, 12000, 15000].forEach((v) => { svgEl("line", { x1: X0, x2: X1, y1: py(v), y2: py(v), class: "grid" }, g3); T(g3, X0 - 12, py(v) + 7, "Rp " + nf(v), "tick-s", "end"); });
    [2021, 2022, 2023, 2024, 2025, 2026].forEach((y) => { const i = M.findIndex((r) => r[0] === y + "-01"); if (i >= 0) T(g3, px(i), YB + 34, String(y), "tick-s", "middle"); });
    const LA = svgEl("path", { d: "M" + M.map((r, i) => px(i).toFixed(1) + " " + py(r[2]).toFixed(1)).join("L"), class: "line-b" }, g3);
    const LB = svgEl("path", { d: "M" + M.map((r, i) => px(i).toFixed(1) + " " + py(r[1]).toFixed(1)).join("L"), class: "line-a" }, g3);
    draw(LA, t3 + 0.3, 2.2, "power1.inOut"); draw(LB, t3 + 0.5, 2.2, "power1.inOut");
    say(g3, X0, py(M[0][2]) - 18, "wholesale rice in Indonesia", "rib-cy", "start", t3 + 0.8);
    say(g3, X0, py(M[0][1]) + 34, "world rice in rupiah, before shipping and duty", "rib-hot", "start", t3 + 1.0);
    const iBan = M.findIndex((r) => r[0] === P.ban.slice(0, 7)), iLift = M.findIndex((r) => r[0] === P.lift.slice(0, 7));
    [[iBan, "India bans exports, " + longDate(P.ban)], [iLift, "India lifts the ban, " + longDate(P.lift)]].forEach(([i, txt], k) => { const q = svgEl("g", {}, g3);
      svgEl("line", { x1: px(i), x2: px(i), y1: YB, y2: py(16200) + k * 26, class: "mark" }, q); T(q, px(i) - 8, py(16200) - 8 + k * 26, txt, "tick-s", "end"); on(q, t3 + 1.6 + k * 0.3, t5, { in: 0.3 }); });
    const tGap = word("prices.3", "Yet", -0.2), last = M[n - 1];
    const ea = vb(g3, X1 + 30, YB, 50, (last[2] - 4000) * KY, "cy", tGap, 0.8), eb = vb(g3, X1 + 100, YB, 50, (last[1] - 4000) * KY, "warm", tGap + 0.3, 0.8);
    void ea; void eb;
    say(g3, X1 + 55, py(last[2]) - 22, "Rp " + nf(last[2]), "tick-s", "middle", tGap + 0.5); say(g3, X1 + 125, py(last[1]) - 22, "Rp " + nf(last[1]), "tick-s hot", "middle", tGap + 0.8);
    const m3 = scene(t3, t5, "cut");
    qk(m3, "Rupiah a kilogram, " + monthYear(M[0][0]) + " to " + monthYear(last[0]), LX, 190, 700, t3 + 0.3, t5);
    const cw = counter1(m3, "", "+0%", "world rice in dollars, " + monthYear(last[0]) + " against a year earlier", LX, 270); cw.style.maxWidth = "560px";
    on(cw, word("prices.3", "cost", -0.2), t4, { in: 0.3, y: 10 }); roll(cw.querySelector(".cnt-n"), F("world_yoy") * 100, word("prices.3", "cost", -0.1), 0.9, (v) => "+" + Math.round(v) + "%");
    const cr = counter1(m3, "cy", "0%", "of Indonesia's wholesale price: world rice in rupiah, before shipping and duty", LX, 450); cr.style.maxWidth = "560px";
    on(cr, tGap + 0.4, t5, { in: 0.3, y: 10 }); roll(cr.querySelector(".cnt-n"), F("world_share") * 100, tGap + 0.5, 0.9, (v) => "about " + Math.round(v) + "%");
    note(m3, "The study tried to split a price rise into a part from abroad and a part from home. The split did not hold, so it is not shown.", LX, 620, 560, word("prices.4", "split", -0.3), t5);
    CRED1(t3 + 0.2, t5, "World Bank Commodity Price Data, Thai white rice 5% (CC BY 4.0), at ECB reference rates · BPS, wholesale rice prices");
    inShort("prices.5", { em: ["more", "cannot"], w: 540, size: 50, panel: 800 });
    CRED1(t5 + 0.2, tE - 0.1, "BPS · World Bank (CC BY 4.0) at ECB rates");
    void t4;
  }

  // ═════════════ 7 · can the government soften the blow? (the studio: Bulog's rice as blocks; imports; then the pumps on Java) ═════════════
  {
    const c0 = START("buffers") + 0.3, t2 = at("buffers.2", -0.3), t3 = at("buffers.3", -0.3), t4 = at("buffers.4", -0.3), t6 = at("buffers.6", -0.3), tE = END("buffers") + 0.1;
    const tNb = word("buffers.1", "Nobody", -0.15), tBut = word("buffers.1", "But", -0.15), t23 = word("buffers.2", "September", -0.3), t26 = word("buffers.2", "October", -0.3);
    const tTw = word("buffers.2", "two", -0.3), tJu = word("buffers.2", "June", -0.3);
    const n23 = Math.round(F("bulog_2023") * 10), n26 = Math.round(F("bulog_oct") * 10), XA = -2.7, XB = 2.4, WCOLS = 6;
    // Bulog's rice, a block for each 100,000 tonnes: late September 2023 against early October 2026
    shot(c0, t3 + 0.1, { tx: 0.6, ty: 1.0, tz: -0.6, dist: 18.5, az: -24, el: 30, shiftX: 0.12, shiftY: 0.0 }, { fin: 0.8, fout: 0.45 });
    move(c0, t2 - c0, { az: -14, dist: 16.6 }); move(t2, t3 - t2, { az: 2, el: 26, dist: 16.2 });
    const WA = addU({ kind: "waffle", n: n23, cols: WCOLS, size: 0.56, gap: 0.1, x: XA, z: 0, show: 0, style: "rkSteel" }, c0, t3 + 0.1);
    const WB = addU({ kind: "waffle", n: n26, cols: WCOLS, size: 0.56, gap: 0.1, x: XB, z: 0, show: 0, style: "rkAmber" }, c0, t3 + 0.1);
    tl.to(WA, { show: n23, duration: 0.9, ease: "none" }, tBut);
    tl.to(WB, { show: n26, duration: 1.6, ease: "none" }, t26 + 0.2);
    lab("<small>Bulog, " + longDate(F("bulog_2023_date")) + "</small>" + F("bulog_2023").toFixed(1) + " million tonnes", XA, 0.6, -1.2, t23, t3, "lab34", { w: 340, dy: -130 });
    lab("<small>Bulog, " + longDate(F("bulog_oct_date")) + "</small>about " + F("bulog_oct").toFixed(1) + " million tonnes", XB, 0.6, -2.9, t26 + 0.6, t3, "lab34 hot", { w: 360, dy: -130 });
    const m = scene(c0, t3, "cut");
    kinPart(m, "buffers.1", 0, 6, { x: LX, y: 190, w: 760, size: 66, em: ["soften"], out: tNb - 0.05 });
    kinPart(m, "buffers.1", 6, 10, { x: LX, y: 190, w: 760, size: 66, em: ["Nobody"], out: t23 - 0.2 });
    qk(m, "Rice held by Bulog · one block: 100,000 tonnes", LX, 190, 720, t23, t3);
    const c = counter1(m, "", "0 times", "as much rice in store, early October 2026 against late September 2023", LX, 250); c.style.maxWidth = "560px";
    on(c, tTw - 0.1, t3, { in: 0.3, y: 10 }); roll(c.querySelector(".cnt-n"), F("stock_times"), tTw, 1.0, (v) => v.toFixed(1) + " times");
    note(m, "The agriculture minister, " + monthYear(F("stock_to_may_date")) + ": the rice in stock would last until <em>May 2027</em>.", LX, 400, 420, tJu, t3);
    CRED1(c0 + 0.4, t3, "Bulog's stock: Investortrust (" + longDate(F("bulog_2023_date")) + "); Fortune Indonesia (" + longDate(F("bulog_oct_date")) + ") · the minister: Metro TV (" + longDate("2026-06-24") + ")");
    // imports by year (BPS), and none planned for eating in 2026; ships pass behind
    const I = D.imports, YS = Object.keys(I), KI = 0.75, xs = (i) => -3.6 + i * 1.35, tNo = word("buffers.3", "government", -0.2);
    shot(t3, t4 + 0.1, { tx: 0, ty: 2.0, tz: 0, dist: 17.5, az: -18, el: 12, shiftX: 0.22, shiftY: -0.04 }, { fin: 0.5, fout: 0.45 });
    move(t3, t4 - t3, { az: -4, dist: 16.2 });
    const IB = addU({ kind: "bars", bars: YS.map((y, i) => ({ x: xs(i), z: 0, w: 1.0, d: 1.0, h: Math.max(0.05, I[y] * KI), style: y === "2023" || y === "2024" ? "rkAmber" : "rkSteel", grow: 0 })) }, t3, t4 + 0.1);
    IB.bars.forEach((b, i) => tl.to(b, { grow: 1, duration: 0.8, ease: "power3.out" }, t3 + 0.4 + i * 0.12));
    YS.forEach((y, i) => { lab(y, xs(i), 0, 0.8, t3 + 0.6 + i * 0.12, t4, "lab34 soft", { w: 120, dy: 8 }); lab(I[y].toFixed(2), xs(i), I[y] * KI, 0, t3 + 0.9 + i * 0.12, t4, "val" + (y === "2023" || y === "2024" ? " hot" : ""), { w: 140, dy: -60 }); });
    const OL = addU({ kind: "outline", x: xs(YS.length), y: 0, z: 0, w: 1.0, h: 1.2, d: 1.0, on: 0, color: 0x9fe6c8 }, t3, t4 + 0.1);
    tl.to(OL, { on: 1, duration: 0.6 }, tNo);
    lab("2026", xs(YS.length), 0, 0.8, tNo, t4, "lab34 soft", { w: 120, dy: 8 });
    lab("none planned for eating", xs(YS.length), 1.3, 0, tNo + 0.3, t4, "lab34 soft side-r", { w: 260, dx: -250, dy: -70 });
    const SH = addU({ kind: "ships", lanes: [[[-12, 0, -6], [-2, 0, -7.5], [12, 0, -6]], [[12, 0, -9], [0, 0, -10.5], [-12, 0, -9]]], per: 2, speed: 0.05, t: 0, on: 0, scale: 0.3 }, t3, t4 + 0.1);
    tl.to(SH, { on: 1, duration: 0.6 }, t3 + 0.3); tl.fromTo(SH, { t: 0 }, { t: t4 - t3, duration: t4 - t3, ease: "none", immediateRender: false }, t3);
    const m3 = scene(t3, t4, "cut");
    qk(m3, "Rice imported each year, million tonnes", LX, 190, 700, t3 + 0.3, t4);
    CRED1(t3 + 0.2, t4, "BPS, rice imports by year · CNBC Indonesia (" + longDate("2025-01-16") + ") · the government on 2026: Metro TV");
    // the pumps: on Java, where the President's staff office found some in highlands with almost no rice fields
    const tKs = word("buffers.4", "staff", -0.3), tWh = word("buffers.5", "Where", -0.2), tRs = word("buffers.5", "Whether", -0.2, 2);
    const R0 = REG["3323"];
    reliefOn(t4, Object.assign({}, JAVA, { camLon: 110.2, tgtLon: 110.2, camAlt: 4.4, borders: 0.35 }));
    tl.to(RL, { camLon: R0.lon + 0.3, camLat: -11.9, camAlt: 2.6, tgtLon: R0.lon, tgtLat: R0.lat, duration: tKs - t4 + 1.0, ease: "sine.inOut" }, t4);
    tl.to(RL, { camLon: R0.lon + 1.4, camAlt: 3.4, duration: t6 - tKs - 1.0, ease: "sine.inOut" }, tKs + 1.0);
    tl.set(RL, { hot: ["3323", "-"], hotK: 0, hotLift: 0 }, t4);
    tl.to(RL, { hotK: 1, hotLift: 0.05, duration: 0.7 }, tKs);
    place("<small>Temanggung</small>highlands with almost no rice fields", R0.lon, R0.lat, tKs + 0.3, t6, { w: 300 });
    const m4 = scene(t4, t6, "cut");
    const cpn = counter1(m4, "cy", "0", "water pumps handed out in 2024, by the agriculture ministry's report", LX, 190); cpn.style.maxWidth = "600px";
    on(cpn, word("buffers.4", "reports", -0.3), t6, { in: 0.3, y: 10 }); roll(cpn.querySelector(".cnt-n"), F("pumps"), word("buffers.4", "reports", -0.2), 1.4, (v) => nf(v));
    on(counter1(m4, "cy sm", nf(F("pumps_ha")) + " ha", "of fields they irrigate, by the same report", LX, 350), word("buffers.4", "irrigate", -0.3), t6, { in: 0.3, y: 10 });
    note(m4, "Where they all went has not been made public.", LX, 490, 560, tWh, t6);
    note(m4, "Whether the reserves softened prices: checked once this season is over.", LX, 545, 560, tRs, t6);
    CRED1(t4 + 0.2, t6, "Ministry of Agriculture (" + longDate("2025-02-28") + ") · the President's staff office, via Kontan (" + longDate("2024-08-05") + ") · " + CREDREL);
    reliefOff(t6 + 0.3);
    tl.set(RL, { hotK: 0, hot: [] }, t6 + 0.35);
    // In short, over the rice in store
    shot(t6, tE, { tx: 1.0, ty: 1.0, tz: -0.6, dist: 21, az: 10, el: 30, shiftX: 0.23, shiftY: 0.0 }, { fin: 0.6, fout: 0.45 });
    move(t6, tE - t6, { az: 0, dist: 20 });
    const WC = addU({ kind: "waffle", n: n23, cols: WCOLS, size: 0.56, gap: 0.1, x: XA + 1.4, z: 0, show: n23, style: "rkSteel" }, t6, tE);
    const WD = addU({ kind: "waffle", n: n26, cols: WCOLS, size: 0.56, gap: 0.1, x: XB + 0.6, z: 0, show: n26, style: "rkAmber" }, t6, tE);
    void WC; void WD;
    inShort("buffers.6", { em: ["far", "more", "never"], w: 800 });
    CRED1(t6 + 0.2, tE - 0.1, "Bulog, via Investortrust and Fortune Indonesia · Ministry of Agriculture · the President's staff office, via Kontan");
  }

  // ═════════════ 8 · who loses? (Indonesia in relief: rain-fed fields, Java against the rest; the farmers' prices; who buys rice) ═════════════
  {
    const c0 = START("who") + 0.3, t2 = at("who.2", -0.3), t3 = at("who.3", -0.3), t4 = at("who.4", -0.3), t5 = at("who.5", -0.3), t6 = at("who.6", -0.3), t7 = at("who.7", -0.3), t8 = at("who.8", -0.3), tE = END("who") + 0.1;
    const ZV = { camLon: 110.2, camLat: -12.6, camAlt: 4.6, tgtLon: 110.2, tgtLat: -4.6, tgtAlt: 0, fov: 34, shiftX: 0.16, shiftY: 0.02 };
    const rf = Math.round(F("rainfed_share") * 100), tRf = word("who.2", "They", -0.2), tJ = word("who.3", "Java:", -0.2), tRest = word("who.3", "rest", -0.3), tPr = word("who.3", "provinces", -0.2);
    reliefOn(c0, Object.assign({}, INDO, { borders: 0.25 }), { fin: 0.9 });
    tl.to(RL, Object.assign({}, ZV, { duration: 2.6, ease: "sine.inOut" }), t2 - 0.2);
    tl.to(RL, { camLon: ZV.camLon + 0.9, camAlt: ZV.camAlt - 0.3, duration: t3 - t2 - 2.4, ease: "sine.inOut" }, t2 + 2.4);
    waffle(0, 100, t2 + 0.6, 0.01);
    waffle(1, rf, tRf, 0.02);
    place("<small>Rain-fed</small>" + rf + "% of Indonesia's rice fields: no irrigation, planted only once the rain has soaked the soil", RCOL[109].lon + 0.25, RCOL[109].lat, tRf + 0.6, t3, { w: 360, alt: WZ + 0.05 });
    waffleOff(0, t3 + 0.2); waffleOff(1, t3 + 0.2);
    // 2024: Java's six provinces lost, the rest of Indonesia grew
    const JV = ["31", "32", "33", "34", "35", "36"];
    D.provs.list.forEach((p) => { HP.fill[p.code] = JV.includes(p.code) ? lin(242, 109, 91, 0.82) : lin(127, 216, 255, 0.42); });
    tl.set(HP, { n: 0, k: 0, key: "hp-2024" }, t3);
    tl.set(RL, { heat: HP }, t3);
    tl.to(RL, Object.assign({}, INDO, { camLon: INDO.camLon - 3, duration: 2.4, ease: "sine.inOut" }), t3);
    tl.to(RL, { camLon: INDO.camLon - 1, camAlt: INDO.camAlt - 1.5, duration: t4 - t3 - 2.4, ease: "sine.inOut" }, t3 + 2.4);
    tl.set(HP, { order: JV.concat(D.provs.list.map((p) => p.code).filter((c) => !JV.includes(c))) }, t3);
    tl.to(HP, { k: 1, duration: 0.6 }, tJ - 0.2);
    tl.to(HP, { n: 6, duration: 0.6, ease: "none" }, tJ - 0.2);
    tl.to(HP, { n: 34, duration: 0.8, ease: "none" }, tRest);
    const cj = D.provs.centres["32"], ck = D.provs.centres["62"];
    place("<small>Java, 2024</small><b>" + sgn(D.java_vs_rest.java * 100, 1) + "%</b><em>against 2023</em>", cj[0], cj[1], tJ + 0.4, t4, { w: 220, dy: -110 });
    place("<small>The rest of Indonesia</small><b>" + sgn(D.java_vs_rest.rest * 100, 1) + "%</b>", ck[0], ck[1], tRest + 0.4, t4, { w: 280 });
    const m = scene(c0, t5, "cut");
    kinPart(m, "who.1", 0, 99, { x: LX, y: 190, w: 760, size: 70, em: ["loses"], out: t2 + 0.6 });
    note(m, "Provinces that rely more on rain did not clearly lose more from January to April 2024 (" + F("e3_n") + " provinces; rain-fed shares of " + F("rainfed_year") + ").", LX, 190, 560, tPr, t4);
    kinPart(m, "who.4", widx("who.4", "a"), 99, { x: LX, y: 190, w: 760, size: 58, em: ["rice", "sell."], out: t5 });
    CRED1(c0 + 0.4, t3, "Ministry of Agriculture (" + longDate("2025-02-28") + "): rain-fed rice fields · " + CREDREL);
    CRED1(t3, t5, "BPS, rice production by province, 2023 and 2024 · province outlines: geoBoundaries, © OpenStreetMap contributors (ODbL) · " + CREDREL);
    tl.to(RL, { camLon: INDO.camLon + 1.5, duration: t5 - t4, ease: "sine.inOut" }, t4);
    reliefOff(t5 + 0.3);
    tl.set(HP, { k: 0 }, t5 + 0.35);
    // who.5: farmers' terms of trade through 2024 above that year's harvest, month by month: the peak in February, the thinnest month
    const g5 = layer(t5, t6 + 0.1), N = D.ntp24, H = D.harvest.months["2024"], X0 = 880, X1 = 1760, px = (i) => X0 + (i / 11) * (X1 - X0), lo = 98, hi = 124, py = (v) => 520 - ((v - lo) / (hi - lo)) * 330;
    pan(g5, t5, t6 + 0.1, 1300, 560, 1.07, -40);
    const tFb = word("who.5", "peaked", -0.3), tHv = word("who.5", "harvested", -0.4), tLt = word("who.5", "late", -0.3);
    H.forEach((v, i) => { vb(g5, px(i) - 22, 800, 44, v * 22, i === 1 ? "warm" : "steel", t5 + 0.3 + i * 0.05, 0.6); if (i % 2 === 0) say(g5, px(i), 836, MON[i].slice(0, 3), "tick-s", "middle", t5 + 0.4); });
    say(g5, X0 - 34, 790, "rice harvested each month, 2024", "rib-soft", "end", t5 + 0.6);
    const ln = svgEl("path", { d: "M" + N.map((v, i) => px(i).toFixed(1) + " " + py(v).toFixed(1)).join("L"), class: "ntp-line" }, g5);
    draw(ln, t5 + 0.6, 1.8, "power1.inOut");
    say(g5, X0 - 30, py(hi) - 20, "farmers' terms of trade, food crops (2018 = 100)", "rib-lab", "start", t5 + 0.6);
    const pk = svgEl("circle", { cx: px(1), cy: py(N[1]), r: 9, class: "rib-dot" }, g5); on(pk, tFb, null, { in: 0.3 });
    say(g5, px(1) + 18, py(N[1]) - 14, N[1].toFixed(2) + ", February 2024", "rib-hot", "start", tFb + 0.1);
    say(g5, X0 - 34, 740, "February: about " + (F("feb_2024_t") / 1e6).toFixed(1) + " million tonnes", "tick-s hot", "end", tHv);
    const mk = svgEl("circle", { cx: px(4), cy: py(N[4]), r: 8, class: "rib-dot cy" }, g5); on(mk, tLt, null, { in: 0.3 });
    say(g5, px(4) + 16, py(N[4]) + 30, N[4].toFixed(2) + ", May 2024", "rib-cy", "start", tLt + 0.1);
    const m5 = scene(t5, t6, "cut");
    qk(m5, "The late harvest of 2024", LX, 190, 640, t5 + 0.3, t6);
    note(m5, "Farmers' terms of trade: what farmers get for their crop against what they pay. Above 100, better than in 2018.", LX, 240, 600, t5 + 0.8, t6);
    CRED1(t5 + 0.2, t6, "BPS, farmers' terms of trade for food crops, and rice production by month, 2024");
    // who.6 and who.7: farm families who buy more rice than they sell, as two hundreds of blocks
    const tL = word("who.6", "with", -0.2), tNl = word("who.6", "without", -0.2), WX = [-2.9, 2.9];
    shot(t6, t8 + 0.1, { tx: 0.6, ty: 0.4, tz: 0.4, dist: 20, az: -16, el: 36, shiftX: 0.1, shiftY: 0.06 }, { fin: 0.6, fout: 0.45 });
    move(t6, t8 - t6, { az: -2, dist: 17.6 });
    const NA = addU({ kind: "waffle", n: 100, cols: 10, size: 0.42, gap: 0.08, x: WX[0], z: 0, show: 0, style: "rkSteel", paint: [{ from: 0, to: F("net_land"), k: 0, style: "rkAmber", lift: 0.08 }] }, t6, t8 + 0.1);
    const NB = addU({ kind: "waffle", n: 100, cols: 10, size: 0.42, gap: 0.08, x: WX[1], z: 0, show: 0, style: "rkSteel", paint: [{ from: 0, to: F("net_landless"), k: 0, style: "rkAmber", lift: 0.08 }] }, t6, t8 + 0.1);
    tl.to([NA, NB], { show: 100, duration: 1.2, ease: "none" }, t6 + 0.3);
    tl.to(NA.paint[0], { k: 1, duration: 1.2, ease: "none" }, tL); tl.to(NB.paint[0], { k: 1, duration: 1.2, ease: "none" }, tNl);
    lab("<small>Farm families with land</small>about " + F("net_land") + "%", WX[0], 0.3, -2.9, tL + 0.2, t7 + 0.2, "lab34 hot", { w: 340, dy: -120 });
    lab("<small>Without land</small>almost " + F("net_landless") + "%", WX[1], 0.3, -2.9, tNl + 0.2, t7 + 0.2, "lab34 hot", { w: 300, dy: -120 });
    const m6 = scene(t6, t8, "cut");
    qk(m6, "Buy more rice than they sell · one block: 1%", LX, 190, 700, t6 + 0.3, t7);
    note(m6, "From the 2003 Agricultural Census, the latest such count found (Dartanto, 2010).", LX, 240, 560, word("who.6", "census", -0.3), t7);
    kinPart(m6, "who.7", 0, 99, { x: LX, y: 190, w: 700, size: 64, em: ["cost,"], out: t8 });
    CRED1(t6 + 0.2, t8, "Dartanto (2010), Economics and Finance in Indonesia, from the 2003 Agricultural Census");
    // In short: Java's provinces again, over the moving map
    reliefOn(t8, Object.assign({}, INDO, { camLon: INDO.camLon - 4.5, tgtLon: INDO.tgtLon - 3.0, borders: 0.25 }));
    tl.set(HP, { n: 6, k: 1 }, t8 - 0.05);
    tl.to(RL, { camLon: INDO.camLon - 2.5, duration: tE - t8, ease: "sine.inOut" }, t8);
    inShort("who.8", { em: ["Java,", "cost,"], w: 820 });
    CRED1(t8 + 0.2, tE - 0.1, "BPS · Dartanto (2010) · " + CREDREL);
    reliefOff(tE + 0.2);
    tl.set(HP, { k: 0, n: 0 }, tE + 0.25); tl.set(RL, { heat: HJ }, tE + 0.25);
  }

  // ═════════════ 9 · watching from space (a radar satellite's pass over Java; the clouds; what the radar found) ═════════════
  {
    const c0 = START("space") + 0.3, t2 = at("space.2", -0.3), t3 = at("space.3", -0.3), t4 = at("space.4", -0.3), t5 = at("space.5", -0.3), t6 = at("space.6", -0.3), tE = END("space") + 0.1;
    const tCr = word("space.2", "crop", -0.3), tLost = word("space.4", "One", -0.2), tGr = word("space.4", "And", -0.2);
    // a pass over Java at dusk: the satellite (an illustration), its beam and its strip
    const pass = (tA, tB, o) => { o = o || {};
      const A0 = -6, A1 = 6, alongAt = (t) => A0 + ((A1 - A0) * (t - tA)) / (tB - tA + 0.6);
      tl.set(ST, { lon0: 109, lat0: -7, heading: -12, alt: 693, size: 0.0026, swathKm: 250, veil: 0.25, from: alongAt(tA + 0.4), frame: 0, paint: 0, beam: 0 }, tA - 0.02);
      tl.set(SP, { rot: 0, chase: 0, lookLon: 110, lookLat: -7, lookR: 1, camLon: 116, camLat: -28, camDist: 1.62, shiftX: 0.12, shiftY: -0.04, fov: 40, sunLon: 120, sunLat: -3, clouds: 0.62, cloudShift: 0.01, land: 0 }, tA - 0.02);
      tl.set(SP.drape, { k: 0 }, tA - 0.02);
      tl.fromTo(SP, { on: 0 }, { on: 1, duration: 0.8, ease: "sine.out", immediateRender: false }, tA);
      tl.set(ST, { on: 1 }, tA);
      tl.fromTo(ST, { along: A0 }, { along: A1, duration: tB - tA + 0.6, ease: "none", immediateRender: false }, tA);
      tl.fromTo(ST, { beam: 0 }, { beam: 1, duration: 0.5, ease: "power1.out", immediateRender: false }, tA + 0.4);
      tl.to(SP, { camLon: o.lon1 || 107, camLat: -24, camDist: 1.5, duration: tB - tA, ease: "sine.inOut" }, tA);
      tl.to(SP, { on: 0, duration: 0.5, ease: "sine.in" }, tB - 0.5);
      tl.set(ST, { on: 0 }, tB + 0.05);
      return alongAt; };
    const along1 = pass(c0, tCr + 0.2);
    { const tN = c0 + 1.2, h = (-12 * Math.PI) / 180, pos = (t) => { const a = along1(t); return { lon: 109 + a * Math.sin(h), lat: -7 + a * Math.cos(h) }; }, p0 = pos(tN), p1 = pos(tCr);
      label3d("space", "<small>Radar satellite</small>Sentinel-1", { lon: p0.lon, lat: p0.lat, alt: 693, dx: 26, dy: -26 }, tN, tCr, { cls: "place", w: 260 });
      const A = V.d3().anchors[V.d3().anchors.length - 1];
      tl.fromTo(A, { lon: p0.lon, lat: p0.lat }, { lon: p1.lon, lat: p1.lat, duration: tCr - tN, ease: "none", immediateRender: false }, tN); }
    const m = scene(c0, tCr, "cut");
    kinPart(m, "space.1", 0, 99, { x: LX, y: 190, w: 760, size: 70, em: ["watch"], out: t2 + 0.3 });
    note(m, "<em>The rain, yes, month by month:</em> rain measured from space agrees fairly well with rain gauges over Indonesia, month by month (Ramadhan et al., 2022).", LX, 190, 600, word("space.2", "rain", 0.3), tCr);
    CRED1(c0 + 0.4, tCr, "Earth: NASA Blue Marble, Black Marble · the satellite: an illustration, not to scale");
    // the clouds: how many ordinary satellite pictures were clear enough to use, month by month, over six of Java's rice regencies
    const CL = D.radar.cloud, KC = 6.0, xs = (i) => -5.5 + i;
    shot(tCr, t4 + 0.1, { tx: 1.2, ty: 1.9, tz: 0, dist: 19.5, az: -18, el: 13, shiftX: 0.2, shiftY: -0.07 }, { fin: 0.6, fout: 0.45 });
    move(tCr, t3 - tCr, { az: -6, dist: 18.2 });
    const wet = (mo) => mo === 12 || mo <= 3, dry = (mo) => mo >= 6 && mo <= 9;
    const CB = addU({ kind: "bars", bars: CL.map(([mo, u]) => ({ x: xs(mo - 1), z: 0, w: 0.72, d: 0.72, h: Math.max(0.05, u * KC), style: wet(mo) ? "rkCoral" : dry(mo) ? "rkBlue" : "rkSteel", grow: 0 })) }, tCr, t3 + 0.1);
    CB.bars.forEach((b, i) => tl.to(b, { grow: 1, duration: 0.7, ease: "power3.out" }, tCr + 0.3 + i * 0.05));
    ["J", "F", "M", "A", "M", "J", "J", "A", "S", "O", "N", "D"].forEach((c, i) => lab(c, xs(i), 0, 0.75, tCr + 0.4 + i * 0.03, t3, "lab34 soft", { w: 60, dy: 6 }));
    const m2 = scene(tCr, t3, "cut");
    qk(m2, "Ordinary satellite pictures clear enough to use (under " + F("cloud_max") + "% cloud)", LX, 190, 640, tCr + 0.3, t3);
    const cw = counter1(m2, "bad", "0%", "December to March", LX, 270); on(cw, word("space.2", "only", -0.2), t3, { in: 0.3, y: 10 });
    roll(cw.querySelector(".cnt-n"), F("cloud_wet") * 100, word("space.2", "only", -0.1), 0.8, (v) => Math.round(v) + "%");
    on(counter1(m2, "cy sm", Math.round(F("cloud_dry") * 100) + "%", "June to September", LX, 430), word("space.2", "clear", -0.3), t3, { in: 0.3, y: 10 });
    CRED1(tCr + 0.2, t3, "Copernicus Sentinel-2 scene counts (Earth Search), " + D.radar.years[0].year + " to " + D.radar.years[D.radar.years.length - 1].year + ": the study's arithmetic");
    // what the radar found: BPS's rice area as a glass column, the radar's share of it solid, year by year
    const RY = D.radar.years, KR = 4.2, rx = (i) => -2.6 + i * 2.6, tFd = word("space.3", "found", -0.2);
    move(t3, t4 - t3, { az: 4, dist: 17.4, tx: 0.4 });
    tl.to(CB.bars, { grow: 0, duration: 0.4, ease: "power2.in" }, t3 - 0.1);
    RY.forEach((r, i) => { const G = addU({ kind: "column", x: rx(i), z: 0, w: 1.4, d: 1.4, h: KR, grow: 0, on: 1, color: 0xdce6f0 }, t3, t4 + 0.1); tl.to(G, { grow: 1, duration: 0.7, ease: "power2.out" }, t3 + 0.4 + i * 0.15); });
    const RB = addU({ kind: "bars", bars: RY.map((r, i) => ({ x: rx(i), z: 0, w: 1.1, d: 1.1, h: r.found_share * KR, style: "rkAmber", grow: 0 })) }, t3, t4 + 0.1);
    RB.bars.forEach((b, i) => tl.to(b, { grow: 1, duration: 0.9, ease: "power2.out" }, tFd + i * 0.2));
    RY.forEach((r, i) => { lab(String(r.year), rx(i), 0, 1.0, t3 + 0.6, t4, "lab34 soft", { w: 120, dy: 8 }); lab(Math.round(r.found_share * 100) + "%", rx(i), r.found_share * KR, 0, tFd + 0.4 + i * 0.2, t4, "val hot", { w: 120, dy: -60 }); });
    lab("BPS's rice area: 100%", rx(1), KR, 0, t3 + 1.0, t4, "lab34 soft", { w: 300, dy: -96 });
    const m3 = scene(t3, t4, "cut");
    note(m3, "Elsewhere in Asia, radar mapped rice at 13 sites in six countries with " + F("riice_lo") + " to " + F("riice_hi") + "% accuracy (Nelson et al., 2014).", LX, 190, 560, word("space.3", "Asia", -0.2), t4);
    qk(m3, "Rice area the study's radar found, against BPS's count", LX, 330, 560, tFd, t4);
    CRED1(t3 + 0.2, t4, "The study's radar test: Copernicus Sentinel-1 (via Microsoft Planetary Computer), " + F("radar_regencies") + " regencies · BPS harvested area");
    // three reasons: one 100-metre cell holds many small fields, planted on different days; one of the two satellites lost; no ground examples
    const tCe = word("space.4", "cells,", -0.3);
    shot(t4, tLost + 0.2, { tx: 0, ty: 0.6, tz: 0, dist: 12.5, az: -30, el: 38, shiftX: 0.22, shiftY: 0.04 }, { fin: 0.5, fout: 0.4 });
    move(t4, tLost - t4, { az: -12, el: 32, dist: 11.6 });
    const FW = addU({ kind: "waffle", n: 25, cols: 5, size: 0.62, gap: 0.08, x: 0, z: 0, show: 0, style: "green",
      paint: [{ from: 0, to: 25, k: 0, style: "rkBlue" }, { from: 9, to: 25, k: 0, style: "rkAmber" }] }, t4, tLost + 0.2);
    tl.to(FW, { show: 25, duration: 0.8, ease: "none" }, t4 + 0.4);
    tl.to(FW.paint[0], { k: 0.36, duration: 0.01 }, tCe + 0.9); tl.to(FW.paint[1], { k: 0.5, duration: 0.01 }, tCe + 1.4);
    const OC = addU({ kind: "outline", x: 0, y: 0, z: 0, w: 3.75, h: 0.9, d: 3.75, on: 0, color: 0x7fe9ff }, t4, tLost + 0.2);
    tl.to(OC, { on: 1, duration: 0.5 }, t4 + 0.8);
    lab("<small>One cell of the radar's map</small>" + F("radar_cell") + " metres across", 0, 1.0, -1.9, tCe, tLost, "lab34 cy", { w: 360, dy: -110 });
    spot("small fields, planted on different days: flooded, green, ripening", 1.95, 0.3, 0, tCe + 1.4, tLost, { w: 320 });
    const m4 = scene(t4, tLost, "cut");
    qk(m4, "Three reasons", LX, 190, 600, t4 + 0.2, tLost);
    // the lost satellite, then newer ones: the pass again
    const along2 = pass(tLost, t6 + 0.2, { lon1: 105 });
    { const tN = tLost + 1.0, h = (-12 * Math.PI) / 180, pos = (t) => { const a = along2(t); return { lon: 109 + a * Math.sin(h), lat: -7 + a * Math.cos(h) }; }, p0 = pos(tN), p1 = pos(t5);
      label3d("space", "<small>Sentinel-1B</small>lost " + (F("s1b_text").match(/\d{1,2} [A-Z][a-z]+ \d{4}/) || ["?"])[0] + "; one satellite left", { lon: p0.lon, lat: p0.lat, alt: 693, dx: 26, dy: -26 }, tN, tGr, { cls: "place", w: 340 });
      const A = V.d3().anchors[V.d3().anchors.length - 1];
      tl.fromTo(A, { lon: p0.lon, lat: p0.lat }, { lon: p1.lon, lat: p1.lat, duration: t5 - tN, ease: "none", immediateRender: false }, tN); }
    const m5 = scene(tLost, t6, "cut");
    panel(tLost, t6, 1000);
    note(m5, "Each place seen half as often.", LX, 190, 560, word("space.4", "half", -0.3), t5);
    note(m5, "No examples from the ground to learn from.", LX, 236, 560, tGr, t5);
    note(m5, "Since 2025, Sentinel-1C and 1D fly in tandem (ESA).", LX, 190, 560, word("space.5", "newer", -0.3), t6);
    note(m5, "<em>Even then:</em> a satellite sees area and timing, not tonnes.", LX, 236, 560, word("space.5", "Even", -0.2), t6);
    CRED1(tLost + 0.2, t6, "ESA (Sentinel-1B, Sentinel-1C and 1D) · Earth: NASA Blue Marble, Black Marble · the satellite: an illustration, not to scale");
    // In short, over the Earth from space
    globeOn(t6, { camLon: 128, camLat: -6, camDist: 3.2, sunLon: 136, clouds: 0.6, shiftX: 0.32 }, { fin: 0.7 });
    tl.set(SP, { lookR: 0 }, t6 - 0.02);
    tl.to(SP, { camLon: 116, camDist: 2.9, duration: tE - t6, ease: "sine.inOut" }, t6);
    inShort("space.6", { em: ["rain", "crop."], w: 820 });
    CRED1(t6 + 0.2, tE - 0.1, "Earth: NASA Blue Marble · Ramadhan et al. 2022 · the study's radar test");
    globeOff(tE + 0.2);
    void t2; void t5;
  }

  // ═════════════ 10 · over the decades (the studio: the 45 seasons, the trend, and the range it lies in) ═════════════
  {
    const c0 = START("decades") + 0.3, t2 = at("decades.2", -0.3), t3 = at("decades.3", -0.3), tE = END("decades") + 0.1, DC = D.decades;
    const tNo = word("decades.2", "No.", -0.15), tSw = word("decades.2", "With", -0.2), tRg = word("decades.2", "range,", -0.4), tAz = word("decades.2", "almost", -0.2);
    const tWo = word("decades.3", "Worked", -0.2), tLo = word("decades.3", "left", -0.3), tSo = word("decades.3", "So", -0.15);
    shot(c0, tE, { tx: 0.6, ty: 2.6, tz: 0, dist: 15.5, az: -14, el: 6, shiftX: 0.2, shiftY: 0.0 }, { fin: 0.8, fout: 0.45 });
    move(c0, tRg - c0, { az: 4, dist: 14.8 });
    const s0 = DC.trend[0], s1 = DC.trend[1], sl = (s1[1] - s0[1]) / (s1[0] - s0[0]);
    const P = addU({ kind: "scatter", pts: DC.seasons.map((s) => [s[0], s[1]]), xr: [1979, 2027], yr: [-50, 40], w: 7.2, h: 4.6, x: 0.6, y: 0, z: 0, k: 0, line: [sl, s0[1] - sl * s0[0]], lineK: 0, color: 0x9fc4ff, size: 0.08, on: 1 }, c0, tRg + 0.4);
    tl.to(P, { k: 1, duration: 2.4, ease: "none" }, c0 + 0.6);
    tl.to(P, { lineK: 1, duration: 1.4, ease: "power2.inOut" }, tSw);
    lab("<small>Across</small>" + DC.seasons[0][0] + " to " + DC.seasons[DC.seasons.length - 1][0], 0.6, -0.15, 0, c0 + 0.8, tRg, "lab34 soft", { w: 360, dy: 22 });
    lab("<small>Up</small>days later than usual, El Niño and the Dipole taken out", 4.2, 4.7, 0, c0 + 0.9, tRg, "lab34 soft side-r", { w: 420, dx: -420, dy: -80 });
    // the trend's 95% range on a ruler of days a decade: earlier to the left, later to the right, no change at zero
    const KD = 0.42, X0 = 0.4, zx = (v) => X0 + v * KD, lo = DC.ci[0], hi = DC.ci[1];
    move(tRg - 0.2, tE - tRg, { tx: 0.2, ty: 1.4, dist: 13.5, az: -8, el: 18 });
    const RB = addU({ kind: "bars", bars: [{ x: zx(lo), y: 0.9, z: 0, h: (hi - lo) * KD, t: 0.5, d: 1.0, style: "rkBlue", grow: 0, axis: "x" },
      { x: zx(DC.nodip.ci[0]), y: 0.15, z: 0, h: (DC.nodip.ci[1] - DC.nodip.ci[0]) * KD, t: 0.32, d: 0.8, style: "rkSteel", grow: 0, axis: "x" },
      { x: zx(0), y: 0, z: 0, w: 0.07, h: 2.2, d: 1.8, style: "rkAmber", grow: 0 }] }, tRg - 0.2, tE);
    tl.to(RB.bars[2], { grow: 1, duration: 0.6 }, tRg);
    tl.to(RB.bars[0], { grow: 1, duration: 1.0, ease: "power2.out" }, tRg + 0.3);
    tl.to(RB.bars[1], { grow: 1, duration: 1.0, ease: "power2.out" }, tLo);
    lab("no change", zx(0), 2.4, 0, tRg + 0.2, tE, "lab34", { w: 200, dy: -56 });
    lab("← earlier", zx(-9.6), 1.2, 0, tRg + 0.4, tE, "lab34 soft", { w: 180, dy: -40 }); lab("later →", zx(4.2), 1.2, 0, tRg + 0.4, tE, "lab34 soft", { w: 160, dy: -40 });
    lab("about " + Math.abs(DC.value).toFixed(1) + " days a decade earlier", zx(DC.value), 1.4, 0, tRg + 0.8, tWo, "val cy", { w: 300, dx: -150, dy: -110 });
    lab(sgn(lo, 2), zx(lo), 0.9, 0.5, tRg + 1.2, tE, "lab34 cy", { w: 120, dx: -130, dy: -20 });
    lab(sgn(hi, 2) + "<em>almost zero</em>", zx(hi), 0.9, 0.5, tAz, tE, "lab34 cy", { w: 200, dx: 12, dy: -30 });
    lab("<small>With the Indian Ocean left out</small>" + sgn(DC.nodip.ci[0], 2) + " to " + sgn(DC.nodip.ci[1], 2) + ": no trend", zx((DC.nodip.ci[0] + DC.nodip.ci[1]) / 2), 0.15, 0.4, tLo + 0.6, tE, "lab34 soft", { w: 380, dx: -190, dy: 24 });
    const m = scene(c0, tE, "cut");
    kinPart(m, "decades.1", widx("decades.1", "are"), 99, { x: LX, y: 190, w: 760, size: 64, em: ["later"], out: t2 });
    kinPart(m, "decades.2", 0, 1, { x: LX, y: 190, w: 400, size: 120, em: ["No."], out: tRg });
    qk(m, "The trend's 95% range, days a decade", LX, 190, 640, tRg, tWo - 0.1);
    note(m, F("e4_detect_text"), LX, 240, 520, tRg + 1.0, tWo - 0.1);
    note(m, "Worked out slightly differently, the range reaches zero.", LX, 240, 520, tWo, tSo);
    kinPart(m, "decades.3", widx("decades.3", "So"), 99, { x: LX, y: 190, w: 700, size: 60, em: ["nothing"] });
    CRED1(c0 + 0.4, tE - 0.1, "The study's dates from CHIRPS rain, " + F("oj_first") + " to " + F("oj_last") + ", with NOAA's relative index and NOAA PSL's Dipole index held fixed");
    void tNo; void t3;
  }

  // ═════════════ 11-12 · what it means for you; the close (Java at dusk, the outlook's dates glowing; the end card) ═════════════
  {
    const c0 = START("you") + 0.3, t2 = at("you.2", -0.3), t3 = at("you.3", -0.3), t4 = at("you.4", -0.3), cE = END("you");
    const k0 = at("close.1", -0.3), k2 = at("close.2", -0.3), k3 = at("close.3", -0.3), k4 = at("close.4", -0.4);
    D.java.order_central.forEach((c) => { HJ.fill[c] = lin(255, 150, 60, 0.7); });
    reliefOn(c0, Object.assign({}, JAVA, { camLon: JAVA.camLon - 2.6, tgtLon: JAVA.tgtLon - 2.0, camAlt: JAVA.camAlt + 1.2, night: 0.42, lightsK: 0.12 }), { fin: 0.9 });
    tl.set(HJ, { order: D.java.order_central, n: D.java.order_central.length, k: 0, key: "hj-you" }, c0 - 0.05);
    tl.set(RL, { heat: HJ }, c0 - 0.05);
    tl.to(HJ, { k: 0.8, duration: 1.2 }, c0 + 0.4);
    tl.to(RL, { camLon: JAVA.camLon + 1.4, tgtLon: JAVA.tgtLon + 1.2, camAlt: JAVA.camAlt, duration: k3 - c0, ease: "sine.inOut" }, c0);
    const m = scene(c0, cE + 0.1, "cut");
    panel(c0, k3, 1160);
    kinPart(m, "you.1", 0, 99, { x: LX, y: 190, w: 760, size: 66, em: ["you?"], out: t2 });
    qk(m, "If you buy rice", LX, 190, 700, t2, t3);
    kinPart(m, "you.2", widx("you.2", "last"), 99, { x: LX, y: 240, w: 720, size: 50, em: ["smaller", "later,"], out: t3 });
    qk(m, "If you farm rain-fed land", LX, 190, 700, t3, t4);
    kinPart(m, "you.3", widx("you.3", "planting"), 99, { x: LX, y: 240, w: 720, size: 50, em: ["rain,", "official"], out: t4 });
    qk(m, "What this cannot tell you", LX, 190, 700, t4, cE + 0.1);
    kinPart(m, "you.4", widx("you.4", "how"), 99, { x: LX, y: 240, w: 720, size: 50, em: ["2027", "abroad."], out: cE + 0.1 });
    CRED1(c0 + 0.4, cE, "Java's rice regencies, lit at the outlook's dates (a research test) · BMKG · " + CREDREL);
    // the close: the question from the start, and its answer
    const mc = scene(k0, k4, "cut");
    kinPart(mc, "close.1", widx("close.1", "will"), 99, { x: LX, y: 200, w: 760, size: 64, em: ["shrink,", "late?"], out: k2 });
    kinPart(mc, "close.2", widx("close.2", "mostly"), widx("close.2", "Last", 2), { x: LX, y: 200, w: 760, size: 84, em: ["later,", "less."], out: k3 });
    note(mc, "Last time: by December " + (F("f24_season") + 1) + ", about " + Math.round(F("f24_back") * 100) + "% of the January to April fall was made up.", LX, 420, 600, word("close.2", "Last", -0.2, 2), k3);
    note(mc, "The tests set for 2027 start to tell in " + monthYear(F("e1a_when")) + ".", LX, 490, 600, word("close.2", "tests", -0.3), k3);
    // close.3: on the website, a regency's own page: when its rains usually start, the outlook's date, its rice land outside irrigation
    const R = REG["3212"];
    tl.to(RL, { camLon: R.lon + 0.4, camLat: -11.6, camAlt: 2.6, tgtLon: R.lon, tgtLat: R.lat, duration: 2.0, ease: "sine.inOut" }, k3 - 0.2);
    tl.to(RL, { camLon: R.lon + 1.1, duration: k4 - k3 - 1.6, ease: "sine.inOut" }, k3 + 1.8);
    tl.set(RL, { hot: ["3212", "-"], hotK: 0, hotLift: 0 }, k3);
    tl.to(HJ, { k: 0.3, duration: 0.8 }, k3);
    tl.to(RL, { hotK: 1, hotLift: 0.05, duration: 0.6 }, k3 + 0.4);
    place("<small>" + R.n + ", on the website</small>rains usually start about " + dayMonth(R.normal) + "<em>the outlook: about " + longDate(R.central) + " · " +
      Math.round(R.rainfed * 100) + "% of its rice land outside an irrigation scheme</em>", R.lon, R.lat, word("close.3", "find", -0.2), k4, { w: 400, dy: -190 });
    panel(k0, k3, 1100);
    CRED1(k0 + 0.2, k4 - 0.1, "The study's outlook (a research test) and record · regency outlines: HDX COD-AB (BPS) · " + CREDREL);
    reliefOff(k4 + 0.6);
    V.nosub("close.4");
    V.endCard(k4, { asof: false, credits: D.credits });
    on(box(V.$("#end"), "asof-end", ASOF, 116, 730, 1700), k4 + 2.0, null, { y: 8 });
  }

  V.finish();
})();
