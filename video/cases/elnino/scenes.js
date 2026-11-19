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
  const year = (fid) => String(F(fid)).slice(0, 4);              // a year held by a figure (a number, or a date's first four digits)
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
  // the same fall-off from the right, behind a chart laid over a world
  grad("pp-right", [[0, "#04070D", 0], [0.32, "#04070D", 0.6], [1, "#04070D", 0.78]], { x2: 1, y2: 0 });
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
  // a dashed line of light at a height across the studio's columns (from x0 to x1, just in front of them), to read heights against
  // a bracket of light over a run of columns, from x0 to x1 at height y, its ends turned down; returned so a scene can take it away
  const bracket3 = (x0, x1, y, z, t0, t1) => { const S = { kind: "bars", bars: [{ x: x0, y: y - 0.02, z, h: x1 - x0, t: 0.04, d: 0.04, style: "rkSteel", grow: 0, axis: "x" }] };
    const E = { kind: "bars", y: y - 0.3, bars: [{ x: x0, z, w: 0.04, d: 0.04, h: 0.3, style: "rkSteel", grow: 0 }, { x: x1, z, w: 0.04, d: 0.04, h: 0.3, style: "rkSteel", grow: 0 }] };
    addU(S, t0, t1); addU(E, t0, t1);
    tl.to(E.bars, { grow: 1, duration: 0.3, ease: "power2.out" }, t0); tl.to(S.bars[0], { grow: 1, duration: 0.6, ease: "power2.out" }, t0 + 0.1);
    return [S.bars[0]].concat(E.bars); };
  // (gaps: [[a, b], ...] x-ranges left clear, so the line passes behind the columns and never through their labels)
  const dashLine = (x0, x1, y, z, t0, t1, gaps) => { const n = Math.max(2, Math.round((x1 - x0) / 0.42)), L = (x1 - x0) / n;
    const keep = (i) => !(gaps || []).some(([a, b]) => x0 + i * L < b && x0 + i * L + L * 0.62 > a);
    const R = addU({ kind: "bars", bars: Array.from({ length: n }, (_, i) => i).filter(keep).map((i) => ({ x: x0 + i * L, y: y - 0.02, z, h: L * 0.62, t: 0.04, d: 0.04, style: "rkSteel", grow: 0, axis: "x" })) }, t0, t1);
    R.bars.forEach((b, i) => tl.to(b, { grow: 1, duration: 0.25, ease: "power2.out" }, t0 + i * 0.02)); return R; };

  // ── the real Earth ──
  // SP.regions: 0 the Niño 3.4 box, 1 and 2 the Dipole's two boxes; the drape: the sea's warmth against normal (three weeks); a storm
  SP.regions = [{ box: [190, -5, 240, 5], k: 0, color: 0xffd27a }, { box: D.iod.west, k: 0, color: 0xffb27a }, { box: D.iod.east, k: 0, color: 0x7fd8ff }];
  // the sea: by default the week of 28 October 2026 against the whole tropics' average that week (the idea behind NOAA's relative
  // index), so the warm water reads where it is warmer than the rest; strength.3 and strength.6 show it against the old normal too
  SP.drape = { tex: "t-sst26r", k: 0, gain: 1.0, swath: 0 }; SP.land = 0; ST.moon = 0;
  SP.storm = { lon: 118, lat: -2, r: 13, k: 0, seed: 3.1 };
  const globeOn = (t0, cam, o) => { o = o || {};
    tl.set(SP, Object.assign({ rot: 0, lookR: 0, chase: 0, shiftX: 0.28, shiftY: 0, fov: 30, sunLat: 2, clouds: 0.5, cloudShift: 0 }, cam), t0 - 0.02);
    tl.fromTo(SP, { on: 0 }, { on: 1, duration: o.fin || 0.8, ease: "sine.out", immediateRender: false }, t0); };
  const globeOff = (t) => tl.to(SP, { on: 0, duration: 0.5, ease: "sine.in" }, t - 0.5);
  const gpl = (html, lon, lat, t0, t1, o) => { o = o || {}; const w = o.w || 320;
    return label3d("space", html, { lon, lat, alt: o.alt == null ? 30 : o.alt, dx: o.dx == null ? 18 : o.dx, dy: o.dy == null ? -18 : o.dy }, t0, t1, { cls: "place side " + (o.cls || ""), w }); };
  const span = (a, b) => (a.slice(0, 7) === b.slice(0, 7) ? Number(a.slice(8)) + " to " + longDate(b) : dayMonth(a) + " to " + longDate(b));
  const SSTC = (y) => "sea surface against its " + D.sst[y].base + " normal: NOAA OISST v2.1 (NCEI), " + span(D.sst[y].from, D.sst[y].to) + (D.sst[y].prelim ? ", preliminary" : "");
  const SSTR = (y) => "sea surface against the whole tropics' average that week: NOAA OISST v2.1 (NCEI), " + span(D.sst[y].from, D.sst[y].to) + (D.sst[y].prelim ? ", preliminary" : "");
  // the key to the sea's colours, bottom right, on a soft dark card: "rel" against the whole tropics' average that week (20°S to
  // 20°N), "norm" against the 1971-2000 normal; the ramp is prep_sst.py's (the fire video's), from -2 to +3 °C
  grad("sea-key", [[0, "#3a84ca"], [0.2, "#2b639c"], [0.4, "#2c3742"], [0.6, "#a83825"], [0.8, "#dc532d"], [1, "#f8824c"]], { x2: 1, y2: 0 });
  const seaKey = (t0, t1, mode) => { const g = layer(t0, t1), x0 = 1540, x1 = 1790, y = 752;
    svgEl("rect", { x: x0 - 24, y: y - 76, width: x1 - x0 + 48, height: 132, rx: 14, class: "key-bg" }, g);
    T(g, x0, y - 44, "cooler · warmer, °C", "key-t");
    T(g, x0, y - 18, mode === "rel" ? "than the whole tropics' average" : "than the " + D.sst["2026"].base + " normal", "key-s");
    svgEl("rect", { x: x0, y, width: x1 - x0, height: 12, rx: 6, fill: "url(#sea-key)" }, g);
    [-2, 0, 1, 2, 3].forEach((v) => T(g, x0 + ((v + 2) / 5) * (x1 - x0), y + 38, (v > 0 ? "+" : v < 0 ? "−" : "") + Math.abs(v), "key-n", "middle"));
    return g; };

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
    CRED1(0.6, t5 - 0.2, ASOF + " · Earth: NASA Blue Marble · " + SSTR("2026"));
    CRED1(t5, t6, "Earth: NASA Blue Marble · " + SSTR("2026") + " · rain clouds drawn to show where the rain goes");
    seaKey(2.2, t6 + 0.1, "rel");
  }
  {
    // teaser 1: three rulers. On the traditional weekly index (each El Niño's peak week) 2026 stands highest; on NOAA's official
    // index (July to September) 1997 does. Why they disagree is held back for chapter 2. A low camera, straight on, so the columns
    // stand on one floor line and their heights compare true; a dashed line at 1997's height
    const t0 = at("hook.6", -0.3), t1 = at("hook.7", -0.3), tOf = word("hook.6", "official", -0.2);
    const pk = (y) => Math.max(...D.enso.weekly[y].map((p) => p[1])), K = 1.25, X = [-2.6, 0, 2.6], YS = ["1997", "2015", "2026"];
    shot(t0, t1 + 0.1, { tx: 0, ty: 2.3, tz: 0, dist: 19, az: 0, el: 5, shiftX: 0.2, shiftY: -0.04 }, { fin: 0.6, fout: 0.4 });
    move(t0, t1 - t0, { dist: 18.2 });
    const R = addU({ kind: "bars", bars: YS.map((y, i) => ({ x: X[i], z: 0, w: 1.5, d: 1.5, h: pk(y) * K, style: y === "2026" ? "rkAmber" : "rkSteel", grow: 0, laser: true, zap: 0 })) }, t0, t1 + 0.1);
    R.bars.forEach((b, i) => { tl.to(b, { grow: 1, duration: 1.0, ease: "power3.out" }, t0 + 0.5 + i * 0.25); zap3(b, t0 + 0.5 + i * 0.25, 1.0); });
    R.bars.forEach((b, i) => tl.to(b, { h: D.enso.rel[YS[i]] * K, duration: 1.0, ease: "power2.inOut" }, tOf + 0.2));
    YS.forEach((y, i) => lab(y, X[i], 0, 1.2, t0 + 0.7 + i * 0.25, t1, "lab34", { w: 160, dy: 10 }));
    YS.forEach((y, i) => lab(sgn(pk(y), 1), X[i], pk(y) * K, 0, t0 + 1.2 + i * 0.25, tOf + 0.15, "val" + (y === "2026" ? " hot" : ""), { w: 150, dy: -64 }));
    YS.forEach((y, i) => lab(sgn(D.enso.rel[y], 2), X[i], D.enso.rel[y] * K, 0, tOf + 1.1, t1, "val" + (y === "2026" ? " hot" : ""), { w: 150, dy: -64 }));
    const L = dashLine(-3.5, 3.5, pk("1997") * K, 0.8, t0 + 1.6, t1 + 0.1, X.map((x) => [x - 0.85, x + 0.85]));
    L.bars.forEach((b) => tl.to(b, { y: D.enso.rel["1997"] * K - 0.02, duration: 1.0, ease: "power2.inOut" }, tOf + 0.2));
    // what the columns measure, on the floor in front of them
    const m = scene(t0, t1 + 0.1, "cut");
    kinPart(m, "hook.6", 0, 3, { x: LX, y: 200, w: 760, size: 72, em: ["strongest"], out: t1 });
    // what the columns measure, under the question
    note(m, "The traditional weekly index: each El Niño's peak week, °C", LX, 330, 420, t0 + 0.6, tOf + 0.15);
    note(m, "NOAA's official index: July to September, °C", LX, 330, 420, tOf + 0.2, t1);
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
    ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"].forEach((c, i) => lab(c, xs(i), 0, 0.75, t0 + 0.5 + i * 0.03, t1, "lab34 soft", { w: 84, dy: 6 }));
    // each count pinned to what it counts: January to April's fall over those four months, then the year's over all twelve
    const ja = lab("<small>January to April</small><b>0%</b>", (xs(0) + xs(3)) / 2, Math.max(...M23.slice(0, 4)) * K, 0, tF - 0.1, tY + 0.1, "val", { w: 300, dy: -150 });
    roll(ja.querySelector("b"), Math.abs(F("f24_janapr")) * 100, tF, 1.0, (v) => "−" + Math.round(v) + "%");
    const yr = lab("<small>The whole year</small><b>0%</b>", (xs(4) + xs(11)) / 2, Math.max(...M23) * K, 0, tY - 0.1, t1, "val cy", { w: 300, dy: -130 });
    roll(yr.querySelector("b"), Math.abs(F("f24_year")) * 100, tY, 1.0, (v) => "−" + v.toFixed(1) + "%");
    const m = scene(t0, t1 + 0.1, "cut");
    void m; void tSo;
    CRED1(t0 + 0.4, t1, "BPS, rice production by month, 2023 (steel) and 2024 (amber), tonnes of dry unhusked grain");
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
    ["The strongest ever?", "Where did the rice go?", "Why do many farm families not gain?"].forEach((q, i) => on(box(mp, "promise-q", q, LX, 220 + i * 66, 820), word("hook.9", "three", -0.3) + i * 0.3, t1, { in: 0.35, y: 10 }));
    const R0 = REG["3201"];
    place("<small>Where you live</small>when the rains usually start", R0.lon, R0.lat, word("hook.9", "where", -0.2), t1, { w: 300 });
    CRED1(t9, t1 - 0.1, "Java's rice regencies, lit as their rains usually begin: the study's record, CHIRPS rain · regency outlines: HDX COD-AB (BPS) · " + CREDREL);
    reliefOff(t1 + 0.3);
  }

  // ═════════════ 2 · how strong is this El Niño? (the globe with NOAA's measured warmth; the indices as columns of light) ═════════════
  {
    const c0 = START("strength") + 0.3, t2 = at("strength.2", -0.3), t3 = at("strength.3", -0.3), t4 = at("strength.4", -0.3);
    const tW = word("strength.1", "warming", -0.2), tMv = word("strength.1", "moves", -0.2), tPv = word("strength.3", "previous", -0.2), tRd = word("strength.3", "read", -0.1);
    globeOn(c0, { camLon: 158, camLat: 2, camDist: 3.45, sunLon: 172, clouds: 0.5, shiftX: 0.3 }, { fin: 0.9 });
    tl.set(SP.drape, { tex: "t-sst26r", k: 0 }, c0 - 0.02); tl.set(SP.regions[0], { k: 0 }, c0 - 0.02);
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
    gpl("<small>Niño 3.4</small>where El Niño is measured", 215, -5, word("strength.2", "called", -0.2), tRd - 0.2, { w: 330, dx: -250, dy: 22 });
    // strength.3: the traditional weekly index, so the sea against its old normal: the latest weeks, then 2015's peak week. The count
    // rolls on the box it measures
    tl.to(SP.drape, { k: 0.08, duration: 0.4 }, t3 + 0.1); tl.set(SP.drape, { tex: "t-sst26" }, t3 + 0.52); tl.to(SP.drape, { k: 1, duration: 0.6 }, t3 + 0.54);
    const v1 = gpl("<small>Traditional weekly index</small><b>+0.0 °C</b><em>the week centred on " + longDate(F("weekly_d")) + "</em>",
      215, -5, tRd - 0.1, tPv + 0.3, { w: 380, dx: -260, dy: 22, cls: "bigv" });
    roll(v1.querySelector("b"), F("weekly_v"), tRd, 1.0, (v) => "+" + v.toFixed(1) + " °C");
    tl.to(SP.drape, { k: 0.08, duration: 0.45, ease: "sine.in" }, tPv - 0.1);
    tl.set(SP.drape, { tex: "t-sst15" }, tPv + 0.36);
    tl.to(SP.drape, { k: 1, duration: 0.6, ease: "sine.out" }, tPv + 0.38);
    gpl("<small>The previous high</small><b>" + sgn(F("weekly_prev"), 1) + " °C</b>",
      215, -5, tPv + 0.4, t4, { w: 380, dx: -260, dy: 22, cls: "bigv gold" });
    const m = scene(c0, t4 + 0.1, "cut");
    kinPart(m, "strength.1", 0, 6, { x: LX, y: 190, w: 760, size: 74, em: ["strong"], out: t2 });
    const st = STAMP(m, LX, 780, 760); st.textContent = "Week of " + longDate(D.sst["2026"].centre); on(st, tW, t4, { in: 0.35, y: 8 });
    tl.set(st, { textContent: "Week of " + longDate(D.sst["2015"].centre) }, tPv + 0.36);
    seaKey(tW + 0.4, t3 + 0.5, "rel"); seaKey(t3 + 0.4, t4 + 0.1, "norm");
    CRED1(c0 + 0.4, t3 + 0.4, "Earth: NASA Blue Marble · " + SSTR("2026"));
    CRED1(t3 + 0.4, tPv + 0.3, "NOAA Climate Prediction Center, weekly Niño 3.4 (read " + longDate(F("weekly_read")) + ") · " + SSTC("2026"));
    CRED1(tPv + 0.3, t4, "NOAA Climate Prediction Center, weekly Niño 3.4 · " + SSTC("2015"));
    globeOff(t4 + 0.2);
    tl.set(SP.regions[0], { k: 0 }, t4 + 0.3);
  }
  // the official index: July to September, then August to October, as four columns of light seen low and straight on, so they stand
  // on one floor line and their heights compare true; a dashed line at 1997's height
  const OFF = { x: [-3.3, -1.1, 1.1, 3.3], y: ["1997", "2015", "2023", "2026"], K: 1.45 };
  {
    const t4 = at("strength.4", -0.3), t5 = at("strength.5", -0.3), t1 = end("strength.5", 0.35);
    const t97 = word("strength.4", "only", -0.2);
    shot(t4, t1, { tx: 0, ty: 2.1, tz: 0, dist: 18.5, az: 0, el: 5, shiftX: 0.2, shiftY: -0.05 }, { fin: 0.6, fout: 0.4 });
    move(t4, t1 - t4, { dist: 17.6 });
    const B = addU({ kind: "bars", bars: OFF.y.map((y, i) => ({ x: OFF.x[i], z: 0, w: 1.3, d: 1.3, h: D.enso.rel[y] * OFF.K, style: y === "2026" ? "rkAmber" : "rkSteel", grow: 0, laser: true, zap: 0 })) }, t4, t1 + 0.05);
    B.bars.forEach((b, i) => { tl.to(b, { grow: 1, duration: 1.0, ease: "power3.out" }, t4 + 0.5 + i * 0.22); zap3(b, t4 + 0.5 + i * 0.22, 1.0); });
    zap3(B.bars[0], t97 + 0.3, 0.9);
    OFF.y.forEach((y, i) => lab(y, OFF.x[i], 0, 1.1, t4 + 0.7 + i * 0.22, t1, "lab34", { w: 150, dy: 10 }));
    OFF.y.forEach((y, i) => lab(sgn(D.enso.rel[y], 2), OFF.x[i], D.enso.rel[y] * OFF.K, 0, word("strength.4", "degrees", -0.4) + (y === "2026" ? 0 : 0.5), t5 + 0.2, "val" + (y === "2026" ? " hot" : ""), { w: 150, dy: -64 }));
    const L = dashLine(-4.3, 4.3, D.enso.rel["1997"] * OFF.K, 0.75, t97 + 0.2, t1 + 0.05, OFF.x.map((x) => [x - 0.75, x + 0.75]));
    // August to October: each column grows to its next three-month value, and the line with 1997's
    B.bars.forEach((b, i) => tl.to(b, { h: D.enso.rel_aso[OFF.y[i]] * OFF.K, duration: 1.0, ease: "power2.inOut" }, t5 + 0.3 + i * 0.05));
    L.bars.forEach((b) => tl.to(b, { y: D.enso.rel_aso["1997"] * OFF.K - 0.02, duration: 1.0, ease: "power2.inOut" }, t5 + 0.3));
    OFF.y.forEach((y, i) => lab(sgn(D.enso.rel_aso[y], 2), OFF.x[i], D.enso.rel_aso[y] * OFF.K, 0, t5 + 1.0, t1, "val" + (y === "2026" ? " hot" : ""), { w: 150, dy: -64 }));
    // what the columns measure, on the floor in front of them
    lab("NOAA's official index: July to September, °C", 0, D.enso.rel_aso["1997"] * OFF.K + 1.25, 0, t4 + 0.5, t5 + 0.25, "lab34 soft small", { w: 620 });
    lab("NOAA's official index: August to October, °C", 0, D.enso.rel_aso["1997"] * OFF.K + 1.25, 0, t5 + 0.3, t1, "lab34 soft small", { w: 620 });
    const m = scene(t4, t1, "cut");
    note(m, "Three-month averages. The " + sgn(F("weekly_v"), 1) + " °C was one week's value, in late October.", LX, 200, 480, t4 + 0.9, t1);
    CRED1(t4 + 0.4, t1, "NOAA Climate Prediction Center: the relative Oceanic Niño Index, three-month seasons, 1950 to 2026");
  }
  {
    // why they disagree, on the globe: December 1997's sea against its old normal, then October 2026's, warm nearly everywhere (the
    // whole tropics have warmed); then the same week against the whole tropics' average, as the official index counts it: the
    // Pacific's equator stays warm, the rest falls back. Then, in the studio, August to October 2026 on both indices and NOAA's +2.5 °C
    const t6 = at("strength.6", -0.3), tWr = word("strength.6", "warmer", -0.4), tTr = word("strength.6", "traditional", -0.3), tOut = word("strength.6", "takes", -0.2);
    const t7 = at("strength.7", -0.3), t8 = at("strength.8", -0.3), tSt = word("strength.7", "yet", 0.15);   // (the sea against the tropics rests into strength.7's "not yet")
    globeOn(t6, { camLon: 178, camLat: -6, camDist: 3.55, sunLon: 190, clouds: 0.35, shiftX: 0.26 }, { fin: 0.5 });
    tl.set(SP.drape, { tex: "t-sst97", k: 0 }, t6 - 0.02);
    tl.to(SP.drape, { k: 1, duration: 0.6 }, t6 + 0.1);
    tl.to(SP, { camLon: 168, camDist: 3.75, duration: tOut - t6, ease: "sine.inOut" }, t6);
    tl.to(SP, { camLon: 204, camDist: 3.6, shiftX: 0.12, duration: Math.max(0.6, tSt - tOut), ease: "sine.inOut" }, tOut - 0.3);
    tl.to(SP.drape, { k: 0.08, duration: 0.4 }, tWr - 0.2); tl.set(SP.drape, { tex: "t-sst26" }, tWr + 0.22); tl.to(SP.drape, { k: 1, duration: 0.6 }, tWr + 0.24);
    tl.to(SP.drape, { k: 0.08, duration: 0.45 }, tOut - 0.1); tl.set(SP.drape, { tex: "t-sst26r" }, tOut + 0.37); tl.to(SP.drape, { k: 1, duration: 0.7 }, tOut + 0.39);
    tl.to(SP.regions[0], { k: 0.6, duration: 0.6 }, tOut + 0.6);
    gpl("<small>Against the whole tropics</small>the Pacific's equator stays warm", 207, 6, tOut + 0.9, tSt, { w: 330, dx: -165, dy: -124, cls: "mid nodot" });
    const m0 = scene(t6, tSt, "cut");
    kinPart(m0, "strength.6", 0, 3, { x: LX, y: 190, w: 760, size: 74, em: ["disagree?"], out: tTr });
    const s0 = STAMP(m0, LX, 780, 760); s0.textContent = "Week of " + longDate(D.sst["1997"].centre); on(s0, t6 + 0.3, tSt, { in: 0.3, y: 8 });
    tl.set(s0, { textContent: "Week of " + longDate(D.sst["2026"].centre) }, tWr + 0.22);
    seaKey(t6 + 0.3, tOut + 0.4, "norm"); seaKey(tOut + 0.3, tSt + 0.1, "rel");
    CRED1(t6 + 0.2, tWr + 0.2, "Earth: NASA Blue Marble · " + SSTC("1997"));
    CRED1(tWr + 0.2, tOut + 0.4, "Earth: NASA Blue Marble · " + SSTC("2026"));
    CRED1(tOut + 0.4, tSt, "Earth: NASA Blue Marble · " + SSTR("2026"));
    globeOff(tSt + 0.3);
    tl.set(SP.regions[0], { k: 0 }, tSt + 0.4);
    // strength.7: August to October 2026 as one column: the traditional index as glass, the official one solid inside it; the glass
    // goes as NOAA's +2.5 °C comes in, with its chance that October to December passes it
    const K = 1.6, tr = F("trad_aso_2026"), rl = F("roni_aso_2026"), tCh = word("strength.7", "60", -0.3);
    shot(tSt, t8 + 0.05, { tx: 0, ty: 2.6, tz: 0, dist: 15.5, az: -6, el: 6, shiftX: 0.14, shiftY: -0.02 }, { fin: 0.5, fout: 0.4 });
    move(tSt, t8 - tSt, { az: 4, dist: 15.0 });
    const G = addU({ kind: "column", x: 0, z: 0, w: 2.0, d: 2.0, h: tr * K, grow: 0, on: 1, color: 0xdce6f0 }, tSt, t8 + 0.05);
    const Bs = addU({ kind: "bars", bars: [{ x: 0, z: 0, w: 1.5, d: 1.5, h: rl * K, style: "rkAmber", grow: 0, laser: true, zap: 0 }] }, tSt, t8 + 0.05);
    tl.to(G, { grow: 1, duration: 0.8, ease: "power2.out" }, tSt + 0.2);
    tl.to(Bs.bars[0], { grow: 1, duration: 0.9, ease: "power2.out" }, tSt + 0.4); zap3(Bs.bars[0], tSt + 0.4, 0.9);
    tl.to(G, { on: 0, duration: 0.6 }, tCh - 0.3);
    lab("<small>Traditional index</small>" + sgn(tr, 2) + " °C<em>counts the whole tropics' warming</em>", 0, tr * K, 0, tSt + 0.5, tCh - 0.2, "val side-r", { w: 330, dx: -490, dy: -60 });
    lab("<small>Official index</small>" + sgn(rl, 2) + " °C", 0, rl * K, 0, tSt + 0.8, t8, "val hot side", { w: 260, dx: 158, dy: -40 });
    lab("August to October 2026", 0, 0, 1.5, tSt + 0.5, t8, "lab34 soft", { w: 380, dy: 14 });
    dashLine(-2.0, 2.0, F("noaa_threshold") * K, 0.4, tCh - 0.1, t8 + 0.05);
    lab("+" + F("noaa_threshold").toFixed(1) + " °C<em>stronger than every El Niño since " + F("roni_first") + "</em>", 2.05, F("noaa_threshold") * K, 0.4, tCh + 0.2, t8, "val side", { w: 260, dx: 14, dy: -34 });
    const ch = lab("<b>0%</b><em>NOAA's chance, on " + longDate(F("noaa_date")) + ", that October to December passes it</em>", -1.1, (rl + F("noaa_threshold")) / 2 * K, 0, tCh - 0.1, t8, "val side-r", { w: 330, dx: -350, dy: -40 });
    roll(ch.querySelector("b"), F("noaa_chance"), tCh, 1.1, (v) => Math.round(v) + "%");
    CRED1(tSt + 0.2, t8, "NOAA Climate Prediction Center: the traditional and the relative Oceanic Niño Index, August to October 2026 · ENSO diagnostic discussion of " + longDate(F("noaa_date")));
  }
  {
    // the Indian Ocean: the globe turns west; the Dipole's two boxes light on the sea against the whole tropics' average (the box off
    // Sumatra and Java the cooler); the In short over the turning Earth
    const t8 = at("strength.8", -0.3), t9 = at("strength.9", -0.3), tE = END("strength") + 0.1;
    const tS = word("strength.8", "Sumatra", -0.3), tPo = word("strength.8", "positive", -0.2), tBu = word("strength.8", "Australia's", -0.2);
    globeOn(t8, { camLon: 74, camLat: -6, camDist: 3.3, sunLon: 86, clouds: 0.45, shiftX: 0.26 }, { fin: 0.7 });
    tl.set(SP.drape, { tex: "t-sst26r", k: 0.85 }, t8 - 0.02);
    tl.to(SP, { camLon: 88, camLat: -4, camDist: 2.95, sunLon: 98, duration: t9 - t8, ease: "sine.inOut" }, t8);
    tl.to(SP.regions[2], { k: 1, duration: 0.8 }, tS);
    tl.to(SP.regions[1], { k: 1, duration: 0.8 }, tPo);
    gpl("<small>Off Sumatra and Java</small>cooler than the tropics' average this week", 89, -5, tS + 0.3, t9, { w: 320, dx: -334, dy: -30, cls: "rt nodot" });
    gpl("<small>The western Indian Ocean</small>warmer than off Sumatra and Java", 60, 13, tPo + 0.2, t9, { w: 340, dx: -170, dy: -96, cls: "mid nodot" });
    const m = scene(t8, t9, "cut");
    kinPart(m, "strength.8", 0, 5, { x: LX, y: 190, w: 700, size: 64, em: ["Indian"], out: t9 });
    note(m, "A positive Dipole: on " + longDate(F("iod_date")) + ", Australia's Bureau of Meteorology said one was under way.", LX, 380, 460, tBu, t9);
    seaKey(t8 + 0.3, tE, "rel");
    CRED1(t8 + 0.3, t9, "Earth: NASA Blue Marble · " + SSTR("2026") + " · Dipole boxes: NOAA PSL · Bureau of Meteorology");
    tl.to(SP, { camLon: 150, camLat: 0, camDist: 3.7, sunLon: 164, shiftX: 0.42, duration: tE - t9, ease: "sine.inOut" }, t9);
    tl.to([SP.regions[1], SP.regions[2]], { k: 0, duration: 0.6 }, t9);
    inShort("strength.9", { em: ["highest", "second", "60"], w: 860, size: 50, y: 190 });
    CRED1(t9 + 0.2, tE - 0.1, "Earth: NASA Blue Marble · " + SSTR("2026") + " · NOAA Climate Prediction Center");
    globeOff(tE + 0.2);
  }

  // ═════════════ 3 · from the Pacific to the paddy (the globe, then Java in relief: the rule, the regencies, the seasons) ═════════════
  {
    const c0 = START("reach") + 0.3, t2 = at("reach.2", -0.3), t3 = at("reach.3", -0.3), tEl = word("reach.2", "El", -0.2), tDr = word("reach.2", "drift", -0.3);
    globeOn(c0, { camLon: 196, camLat: 1, camDist: 3.3, sunLon: 206, clouds: 0.45, shiftX: 0.22 }, { fin: 0.8 });
    tl.set(SP.drape, { tex: "t-sst26r", k: 0.75 }, c0 - 0.02);
    tl.to(SP, { camLon: 150, camLat: -2, camDist: 3.45, sunLon: 162, duration: t2 - c0 + 1.5, ease: "sine.inOut" }, c0);
    tl.to(SP, { camLon: 166, camDist: 3.75, shiftX: 0.1, sunLon: 176, duration: t3 - t2 - 2.0, ease: "sine.inOut" }, t2 + 1.5);
    tl.set(SP.storm, { lon: 116, lat: -2, r: 13, k: 0 }, c0);
    tl.to(SP.storm, { k: 1, duration: 1.0 }, word("reach.2", "rains", -0.4));
    tl.to(SP.storm, { lon: 170, r: 16, duration: 3.2, ease: "power1.inOut" }, tDr);
    tl.to(SP.drape, { k: 1, duration: 1.0 }, tEl);
    gpl("<small>Normally</small>rising air and rain over Indonesia", 116, 9, word("reach.2", "Normally", -0.1), tDr, { w: 320 });
    gpl("<small>In an El Niño year</small>the rain drifts east with the warm water", 156, 8, tDr + 0.6, t3, { w: 340, dx: -358, cls: "rt" });
    gpl("Indonesia dries", 110, -4, word("reach.2", "dries", -0.3), t3, { w: 240, cls: "rt", dx: -260 });
    const m = scene(c0, t3, "cut");
    kinPart(m, "reach.1", widx("reach.1", "how"), 99, { x: LX, y: 190, w: 760, size: 70, em: ["rice", "field"], out: t2 + 1.0 });
    seaKey(c0 + 0.6, t3 + 0.1, "rel");
    CRED1(c0 + 0.4, t3, "Earth: NASA Blue Marble · " + SSTR("2026") + " · rain clouds drawn to show where the rain goes");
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
    svgEl("rect", { x: 0, y: 600, width: 1920, height: 480, fill: "url(#pp-low)" }, g);
    on(svgEl("line", { x1: RIB.x0, x2: RIB.x1, y1: RIB.y, y2: RIB.y, class: "rib-track" }, g), t3 + 0.3, null, { in: 0.4 });
    for (let k = 0; k < 9; k++) { const y = k < 4 ? 2026 : 2027, mo = ((8 + k) % 12) + 1, xx = X(y, mo, 1), tk = svgEl("g", {}, g);
      svgEl("line", { x1: xx, x2: xx, y1: RIB.y - 7, y2: RIB.y + 7, class: "rib-tick" }, tk); T(tk, xx + 8, RIB.y + 30, MON[mo - 1].slice(0, 3), "rib-mo"); on(tk, t3 + 0.35 + k * 0.04, null, { in: 0.3 }); }
    // the usual planting window (late October to early December, years without El Niño or La Niña) and the usual biggest month, March
    const pA = X(2026, 10, 21), pB = X(2026, 12, 10), hA = X(2027, 3, 1), hB = X(2027, 4, 1), sh = X(2026, 11, 1) - X(2026, 9, 1);
    const plant = svgEl("g", {}, g), harv = svgEl("g", {}, g);
    // where they were, left dim behind as they move
    const ghost = svgEl("g", { opacity: 0.32 }, g);
    svgEl("rect", { x: pA, y: RIB.y - 11, width: pB - pA, height: 22, rx: 6, class: "rib-block" }, ghost); svgEl("rect", { x: hA, y: RIB.y - 11, width: hB - hA, height: 22, rx: 6, class: "rib-block hot" }, ghost);
    on(ghost, tDl + 0.2, null, { in: 0.3 });
    svgEl("rect", { x: pA, y: RIB.y - 11, width: pB - pA, height: 22, rx: 6, class: "rib-block" }, plant);
    svgEl("rect", { x: hA, y: RIB.y - 11, width: hB - hA, height: 22, rx: 6, class: "rib-block hot" }, harv);
    on(plant, tPl, null, { in: 0.35, y: -10 }); on(harv, tHv, null, { in: 0.35, y: -10 });
    say(g, (pA + pB) / 2, RIB.y - 26, "planting, in ordinary years", "rib-cy", "middle", tPl + 0.1);
    say(g, (hA + hB) / 2, RIB.y - 26, "the biggest harvest", "rib-hot", "middle", tHv + 0.1);
    tl.to([plant, harv], { x: sh, duration: 1.4, ease: "power2.inOut" }, tDl + 0.2);
    const ar = svgEl("path", { d: "M" + (pA + 4) + " " + (RIB.y - 70) + "H" + (pA + sh - 6) + "M" + (pA + sh - 18) + " " + (RIB.y - 79) + "L" + (pA + sh - 6) + " " + (RIB.y - 70) + "L" + (pA + sh - 18) + " " + (RIB.y - 61), class: "rib-arrow" }, g);
    on(ar, tDl + 0.6, null, { in: 0.3 }); say(g, pA + sh / 2, RIB.y - 86, "up to two months later", "rib-hot", "middle", tDl + 0.8);
    CRED1(t3 + 0.4, t4, "Planting in ordinary years (without El Niño or La Niña): Naylor et al. 2007, PNAS · the biggest month, March in most years: BPS, monthly harvests 2018 to 2026 · " + CREDREL);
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
    place("<small>" + ex.name + "</small>a rice regency (district) on Java<em>its " + ex.season + "/" + String(ex.season + 1).slice(2) + " season</em>", R0.lon, R0.lat, t4 + 0.8, t5, { w: 320 });
    const S = ex.stretches, n = S.length, g = layer(t4 + 0.2, t5 + 0.1), x0 = LX + 40, bw = 76, gap = 22, base = 800, Hk = 1.35, mx = Math.max(...S.map((s) => s.mm));
    svgEl("rect", { x: 0, y: 470, width: 1920, height: 610, fill: "url(#pp-low)" }, g);
    const bars = S.map((s, i) => vb(g, x0 + i * (bw + gap), base, bw, s.mm * Hk, "steel", tDa + i * 0.06, 0.6));
    [0, 1, 2].forEach((k) => { const i = ex.onset_index + k, b = block(g, x0 + i * (bw + gap), base - S[i].mm * Hk, bw, S[i].mm * Hk, "cy"); on(b, tTw + 0.1 + k * 0.15, null, { in: 0.3 }); });
    S.forEach((s, i) => { if (i % 2 === 0) say(g, x0 + i * (bw + gap) + bw / 2, base + 30, s.label, "tick-s", "middle", tDa + i * 0.06); });
    const thr = svgEl("line", { x1: x0 - 20, x2: x0 + n * (bw + gap), y1: base - O.rule.mm * Hk, y2: base - O.rule.mm * Hk, class: "thr" }, g);
    on(thr, tMm, null, { in: 0.4 }); say(g, x0 - 20, base - O.rule.mm * Hk - 14, O.rule.mm + " mm in ten days", "rib-lab", "start", tMm + 0.1);
    // the false starts: past 50 mm, but the next two are not; then the start, three in a row
    ex.false_starts.forEach((i, k) => { const b = bars[i]; tl.to(b, { opacity: 0.35, duration: 0.25, yoyo: true, repeat: 1 }, tMm + 0.5 + k * 0.4); });
    // the false start: two stretches over the line, then one short of it (its rain written on it), so the rains have not begun
    const f0 = ex.false_starts[0], f1 = ex.false_starts[ex.false_starts.length - 1] + 1, fa = x0 + f0 * (bw + gap), fb = x0 + f1 * (bw + gap) + bw;
    const fTop = base - Math.max(...ex.false_starts.map((i) => S[i].mm)) * Hk - 26;
    const fs = svgEl("g", {}, g);
    svgEl("path", { d: "M" + fa + " " + (fTop + 12) + "V" + fTop + "H" + fb + "V" + (fTop + 12), class: "rib-arrow soft" }, fs);
    T(fs, (fa + fb) / 2, fTop - 14, "a false start: the next stretch fell short", "rib-soft", "middle");
    T(fs, x0 + f1 * (bw + gap) + bw / 2, base - 18, Math.round(S[f1].mm) + " mm", "in-bar", "middle");
    on(fs, tMm + 0.7, null, { in: 0.35, y: -8 });
    const i0 = ex.onset_index, xa = x0 + i0 * (bw + gap), xb = x0 + (i0 + 3) * (bw + gap) - gap;
    const br = svgEl("path", { d: "M" + xa + " " + (base - mx * Hk - 26) + "V" + (base - mx * Hk - 40) + "H" + xb + "V" + (base - mx * Hk - 26), class: "rib-arrow" }, g);
    on(br, tTw + 0.5, null, { in: 0.3 });
    say(g, (xa + xb) / 2, base - mx * Hk - 84, "three stretches in a row over the line", "rib-soft", "middle", tTw + 0.5);
    say(g, (xa + xb) / 2, base - mx * Hk - 56, "the rains begin: " + longDate(ex.onset_date), "rib-cy", "middle", tTw + 0.7);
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
    svgEl("rect", { x: 0, y: 600, width: 1920, height: 480, fill: "url(#pp-low)" }, g);
    svgEl("line", { x1: RIB.x0, x2: RIB.x1, y1: RIB.y, y2: RIB.y, class: "rib-track" }, g);
    [[2026, 9], [2026, 10], [2026, 11], [2026, 12], [2027, 1]].forEach(([y, mo]) => { const xx = X(Date.UTC(y, mo - 1, 1)); if (xx < RIB.x0) return;
      svgEl("line", { x1: xx, x2: xx, y1: RIB.y - 7, y2: RIB.y + 7, class: "rib-tick" }, g); T(g, xx + 8, RIB.y + 30, MON[mo - 1].slice(0, 3), "rib-mo"); });
    const cur = svgEl("g", {}, g); svgEl("circle", { cx: 0, cy: 0, r: 8, class: "rib-dot cy" }, cur);
    const CN = T(cur, 0, -24, "", "rib-curt", "middle");
    tl.fromTo(cur, { x: RIB.x0, y: RIB.y }, { x: RIB.x1, y: RIB.y, duration: tB - tA, ease: "none", immediateRender: false }, tA);
    tl.fromTo(CN, { attr: { x: 70 } }, { attr: { x: -110 }, duration: tB - tA, ease: "none", immediateRender: false }, tA);
    on(cur, tA - 0.1, t6, { in: 0.2 });
    regs.forEach((r, k) => tl.set(CN, { textContent: (k + 1) + " of " + F("g1_regencies") + " regencies" }, tOf(r.normal)));
    say(g, RIB.x0, RIB.y - 70, "when each regency's rains usually begin: the study's dates", "rib-lab cy", "start", tA + 0.2, t6);
    say(g, RIB.x0, RIB.y - 44, F("seasons") + " seasons, " + F("first_season") + " to " + F("last_season"), "rib-soft", "start", tSe - 0.2, t6);
    void tJ;
    CRED1(t5 + 0.4, t6, "The study's dates, from CHIRPS rain with BMKG's rule · regency outlines: HDX COD-AB (BPS), CC BY-IGO · " + CREDREL);
    reliefOff(t6 + 0.3);
  }
  {
    // reach.6: the 45 seasons on a board: July to September warmth (NOAA PSL's traditional index) across, days late up; the line
    // rises; its axes named and ticked; this season's July to September marked beyond every season on the board
    const t6 = at("reach.6", -0.3), t7 = at("reach.7", -0.3), tL = word("reach.6", "later", -0.2), tAc = word("reach.6", "Across", -0.2), tN = word("reach.6", "nearly", -0.2);
    const M = D.mech, xr = [-1.6, 2.6], yr = [-80, 70], BW = 7.2, BH = 5.0, BX = 0.6;
    const XB = (v) => BX + ((v - xr[0]) / (xr[1] - xr[0])) * BW - BW / 2, YB = (v) => ((v - yr[0]) / (yr[1] - yr[0])) * BH;
    shot(t6, t7 + 0.2, { tx: 0.6, ty: 2.3, tz: 0, dist: 17.2, az: -8, el: 6, shiftX: 0.05, shiftY: -0.08 }, { fin: 0.6, fout: 0.5 });
    move(t6, t7 - t6, { az: 4, dist: 15.6 });
    const P = addU({ kind: "scatter", pts: M.seasons.map((s) => [s[0], s[1]]), xr, yr, w: BW, h: BH, x: BX, y: 0, z: 0, k: 0, line: [M.slope, M.intercept], lineK: 0, color: 0xffb547, size: 0.09, on: 1 }, t6, t7 + 0.2);
    tl.to(P, { k: 1, duration: 1.8, ease: "none" }, t6 + 0.5);
    tl.to(P, { lineK: 1, duration: 1.4, ease: "power2.inOut" }, tL);
    [-1, 0, 1, 2].forEach((v) => lab((v > 0 ? "+" : v < 0 ? "−" : "") + Math.abs(v), XB(v), 0, 0, t6 + 0.7, t7, "lab34 soft", { w: 80, dy: 6 }));
    lab("July to September warmth: °C, NOAA's traditional index", BX, 0, 0, t6 + 0.7, t7, "lab34 soft small", { w: 700, dy: 56 });
    [-40, 0, 40].forEach((v) => lab((v > 0 ? "+" : v < 0 ? "−" : "") + Math.abs(v), BX - BW / 2, YB(v), 0, t6 + 0.8, t7, "lab34 soft side-r", { w: 70, dx: -84, dy: -20 }));
    lab("days later than usual", BX - BW / 2, BH, 0, t6 + 0.8, t7, "lab34 soft side-r", { w: 330, dx: -344, dy: -16 });
    // the line, labelled at its right end
    const yEnd = M.slope * xr[1] + M.intercept;
    lab("<b>about " + Math.round(F("slope")) + " days later</b><em>for each +1 °C</em>", BX + BW / 2, YB(yEnd), 0, tAc + 0.4, t7, "lab34 hot side", { w: 210, dx: 14, dy: -26 });
    // 2026's July to September, beyond every season on the board
    const x26 = XB(F("trad_jas_2026"));
    addU({ kind: "bars", bars: [{ x: x26, z: 0.12, w: 0.035, d: 0.035, h: BH, style: "rkAmber", grow: 0 }] }, t6, t7 + 0.2).bars.forEach((b) => tl.to(b, { grow: 1, duration: 0.8, ease: "power2.out" }, tN + 0.6));
    lab("<small>2026</small>" + sgn(F("trad_jas_2026"), 2) + " °C<em>July to September, NOAA CPC</em>", x26, BH * 0.42, 0.12, tN + 0.8, t7, "val hot side", { w: 230, dx: 12, dy: -40 });
    const m = scene(t6, t7, "cut");
    const c = counter1(m, "cy sm", "0 of " + F("g1_regencies"), "regencies with the same pattern", LX, 230); on(c, tN - 0.1, t7, { in: 0.3, y: 10 });
    roll(c.querySelector(".cnt-n"), Math.round(F("g1_share") * F("g1_regencies")), tN, 1.0, (v) => Math.round(v) + " of " + F("g1_regencies"));
    note(m, "Per degree of July to September warmth, not of one week's " + sgn(F("weekly_v"), 1) + " °C.", LX, 400, 360, tAc + 0.8, t7);
    CRED1(t6 + 0.4, t7, "The study's dates from CHIRPS rain · the board: NOAA PSL, Niño 3.4 (traditional), July to September · 2026: NOAA CPC's traditional index");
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
    const mlab = (t1) => ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"].forEach((c, i) => lab(c, xs(i), 0, 0.75, word("harvest.2", "every", -0.2) + i * 0.03, t1, "lab34 soft", { w: 84, dy: 6 }));
    // harvest.1: the question; harvest.2: the answer first, then 2024 against 2023 over two windows: the calendar year, January to
    // December, and the crop year, October to September (October to December 2023 join on the left for it)
    const tAns = word("harvest.2", "BPS", -0.2), t24 = word("harvest.2", "January", -0.2), tTn = word("harvest.2", "about", -0.2);
    const tCal = word("harvest.2", "calendar", -0.3), tCrop = word("harvest.2", "crop", -0.3), tOc = word("harvest.2", "October", -0.1);
    move(c0, t2 - c0, { az: -12, dist: 20 });
    move(t2, tCrop - 0.4 - t2, { az: 2, dist: 19.4 });
    const m1 = scene(c0, t3, "cut");
    kinPart(m1, "harvest.1", 0, 99, { x: LX, y: 190, w: 760, size: 70, em: ["less", "later"], out: t2 + 0.2 });
    kinPart(m1, "harvest.2", 0, 4, { x: LX, y: 190, w: 760, size: 70, em: ["later,", "less."], out: tAns + 0.6 });
    mlab(t5);
    // which year is which, on the floor in front of the months
    lab("<small>Rice harvested each month</small>2023", (xs(0) + xs(11)) / 2, 0, 1.5, tAns + 0.7, t24 + 0.1, "lab34 soft", { w: 520, dy: 44 });
    lab("<small>Rice harvested each month</small>2024 (amber) against 2023", (xs(0) + xs(11)) / 2, 0, 1.5, t24 + 0.1, tCrop, "lab34 soft", { w: 620, dy: 44 });
    lab("<small>Rice harvested each month</small>October 2023 to December 2024", (xs(-3) + xs(11)) / 2, 0, 1.5, tCrop, t3, "lab34 soft", { w: 620, dy: 44 });
    setYear("2024", t24 + 0.1, 0, 4, "rkAmber");
    const top23 = Math.max(...H["2023"]) * K, BY = top23 + 0.5, BK = top23 + 2.05;
    const ja = lab("<small>January to April 2024</small><b>0%</b><em>against 2023</em>", (xs(0) + xs(3)) / 2, top23, 0, t24 + 0.2, tCal + 0.1, "val", { w: 320, dy: -150 });
    roll(ja.querySelector("b"), Math.abs(F("f24_janapr")) * 100, t24 + 0.3, 1.1, (v) => "−" + v.toFixed(2) + "%");
    tl.set(ja.querySelector("em"), { textContent: "about " + F("loss_janapr_2024_mt").toFixed(1) + " million tonnes of grain" }, tTn);
    // the calendar year: May to December join 2024; a bracket over January to December
    setYear("2024", tCal + 0.1, 4, 12, "rkAmber");
    const BC = bracket3(xs(0) - 0.42, xs(11) + 0.42, BY, 0, tCal + 0.3, t3);
    const cl = lab("<small>Calendar year</small><b>0%</b><em>2024 against 2023</em>", xs(10.2), BY, 0, tCal + 0.3, t3, "val cy", { w: 250, dy: -122 });
    roll(cl.querySelector("b"), Math.abs(F("f24_year")) * 100, tCal + 0.4, 1.0, (v) => "−" + v.toFixed(2) + "%");
    // the crop year: October to December 2023 join on the left; a bracket over October 2023 to September 2024
    tl.to(U, { tx: -0.9, dist: 23.5, az: -2, shiftX: 0.14, duration: 1.3, ease: "sine.inOut" }, tCrop - 0.4);
    const PB = addU({ kind: "bars", bars: [9, 10, 11].map((mo, k) => ({ x: xs(k - 3), z: 0, w: 0.72, d: 0.72, h: H["2023"][mo] * K, style: "rkSteel", grow: 0 })) }, tCrop - 0.2, t3 + 0.1);
    PB.bars.forEach((b, k) => tl.to(b, { grow: 1, duration: 0.7, ease: "power3.out" }, tCrop + k * 0.08));
    ["O", "N", "D"].forEach((c, k) => lab(c, xs(k - 3), 0, 0.75, tCrop + 0.1 + k * 0.05, t3, "lab34 soft", { w: 60, dy: 6 }));
    const BR = bracket3(xs(-3) - 0.42, xs(8) + 0.42, BK, 0, tCrop + 0.5, t3);
    const cy = lab("<small>Crop year</small><b>0%</b><em>October 2023 to September 2024</em>", xs(-3) - 0.42, BK, 0, tCrop + 0.5, t3, "val side-r", { w: 300, dx: -316, dy: -50 });
    roll(cy.querySelector("b"), Math.abs(F("cy24_fall")) * 100, tOc + 0.4, 1.0, (v) => "−" + v.toFixed(1) + "%");
    tl.to(PB.bars.concat(BC, BR), { grow: 0, duration: 0.35, ease: "power2.in" }, t3 - 0.35);
    CRED1(c0 + 0.4, t3, "BPS, rice production by month, tonnes of unhusked grain · crop year: BPS's months added up");
    // harvest.3: 2020 against 2019, faster
    const m3 = scene(t3, t4, "cut");
    tl.to(U, { tx: 0.9, dist: 20, az: -16, shiftX: 0.2, duration: 1.0, ease: "sine.inOut" }, t3);
    setYear("2019", t3 + 0.1, 0, 12, "rkSteel", 0.7);
    void m3;
    lab("<small>Rice harvested each month</small>2020 (amber) against 2019", (xs(0) + xs(11)) / 2, 0, 1.5, t3 + 0.2, t4, "lab34 soft", { w: 620, dy: 44 });
    setYear("2020", word("harvest.3", "January", -0.1), 0, 4, "rkAmber", 0.7);
    setYear("2020", word("harvest.3", "year", -0.4), 4, 12, "rkAmber", 0.7);
    const top19 = Math.max(...H["2019"]) * K, tF3 = word("harvest.3", "fell", -0.2), tY3 = word("harvest.3", "year", -0.2);
    const j3 = lab("<small>January to April 2020</small><b>0%</b><em>against 2019</em>", (xs(0) + xs(3)) / 2, top19, 0, tF3, tY3 + 0.1, "val", { w: 320, dy: -150 });
    roll(j3.querySelector("b"), Math.abs(F("f20_janapr")) * 100, tF3 + 0.1, 0.9, (v) => "−" + v.toFixed(1) + "%");
    lab("<small>The whole year 2020</small>" + sgn(F("f20_year") * 100, 2) + "%<em>flat</em>", (xs(4) + xs(11)) / 2, top19, 0, tY3, t4, "val cy", { w: 320, dy: -150 });
    CRED1(t3 + 0.2, t4, "BPS, rice production by month, tonnes of dry unhusked grain");
    // harvest.4: where the rice went. In most years March is the biggest month (2023's months); in 2024 April overtook it. The study's
    // own check, in weeks: the main harvest about a week later, against the two weeks it required. Over the crop year, the January to
    // April fall as an empty column, filling to the fifth that was made up
    const m4 = scene(t4, t5, "cut");
    const tMr = word("harvest.4", "March", -0.2), tAp = word("harvest.4", "April", -0.2), tCk = word("harvest.4", "check", -0.3);
    const tTw = word("harvest.4", "two", -0.2), tCy = word("harvest.4", "crop", -0.4), tFi = word("harvest.4", "fifth", -0.2);
    setYear("2023", t4 + 0.1, 0, 12, "rkSteel", 0.6);
    setYear("2024", tAp, 0, 12, "rkAmber", 0.9);
    kinPart(m4, "harvest.4", 0, 11, { x: LX, y: 190, w: 760, size: 64, em: ["later."], out: tMr - 0.2 });
    const hM = Math.max(H["2023"][2], H["2024"][2]) * K, hA = Math.max(H["2023"][3], H["2024"][3]) * K;
    lab("March", xs(2), hM, 0, tMr, tCy, "lab34 soft side-r", { w: 160, dx: -176, dy: -60 });
    lab("April<em>" + F("apr_mar_2024").toFixed(2) + " times March, 2024</em>", xs(3), hA, 0, tAp + 0.6, tCy, "lab34 hot side", { w: 300, dx: 16, dy: -70 });
    // the study's own check: how much later the main harvest came, in weeks, against what it required
    const g4 = layer(tCk - 0.1, t5 + 0.1), KW = 170, wy = 330;
    say(g4, LX, wy - 34, "The study's check: how much later the main harvest came", "rib-lab", "start", tCk);
    hb(g4, LX, wy, F("g2_shift_weeks") * KW, 34, "gas", tCk + 0.3, 0.8);
    say(g4, LX + F("g2_shift_weeks") * KW + 26, wy + 26, "about " + Math.round(F("g2_shift_weeks")) + " week", "rib-hot", "start", tCk + 0.9);
    const gh = block(g4, LX, wy + 62, F("g2_weeks_needed") * KW, 34, "ghost"); on(gh, tTw, null, { in: 0.4 });
    say(g4, LX + F("g2_weeks_needed") * KW + 26, wy + 88, Math.round(F("g2_weeks_needed")) + " weeks: what it required", "rib-soft", "start", tTw + 0.1);
    // over the crop year: the January to April fall, and the part of it made up
    tl.to(U, { tx: 2.2, dist: 22.5, az: -4, duration: 1.4, ease: "sine.inOut" }, tCy - 0.8);
    const FG = addU({ kind: "column", x: AX, z: 0, w: 1.1, d: 1.1, h: F("loss_janapr_2024_mt") * K, grow: 0, on: 1, color: 0xffb27a }, tCy - 0.5, t5 + 0.1);
    const FB = addU({ kind: "bars", bars: [{ x: AX, z: 0, w: 0.86, d: 0.86, h: F("loss_janapr_2024_mt") * F("cy24_made_up") * K, style: "rkAmber", grow: 0 }] }, tCy - 0.5, t5 + 0.1);
    tl.to(FG, { grow: 1, duration: 0.7, ease: "power2.out" }, tCy - 0.4); tl.to(FB.bars[0], { grow: 1, duration: 1.2, ease: "power1.inOut" }, tFi);
    lab("<small>January to April's fall, 2024</small>about " + F("loss_janapr_2024_mt").toFixed(1) + " million tonnes<em>filled: about " + Math.round(F("cy24_made_up") * 100) + "% made up over the crop year</em>", AX, F("loss_janapr_2024_mt") * K, 0, tCy, t5, "lab34", { w: 300, dx: -250, dy: -250 });
    CRED1(t4 + 0.2, t5, "BPS, rice production by month · the study's check of the 2023/24 harvest · crop year: BPS's months added up");
    // harvest.5: 1997/98, the only El Niño higher than this one on the official index: the fall in rice as a hundred blocks, ninety lit
    const tUn = word("harvest.5", "planted", -0.2), tOv = word("harvest.5", "Over", -0.2);
    shot(t5, t6 + 0.1, { tx: 0, ty: 0.9, tz: 0, dist: 19, az: -30, el: 36, shiftX: 0.22, shiftY: -0.02 }, { fin: 0.5, fout: 0.4 });
    move(t5, t6 - t5, { az: -12, el: 32, dist: 18 });
    const WF = addU({ kind: "waffle", n: 100, cols: 10, size: 0.5, gap: 0.1, x: 0, z: 0, show: 0, style: "rkSteel", paint: [{ from: 0, to: 90, k: 0, style: "rkAmber", lift: 0.12 }] }, t5, t6 + 0.1);
    tl.to(WF, { show: 100, duration: 1.4, ease: "none" }, t5 + 0.4);
    tl.to(WF.paint[0], { k: 1, duration: 1.4, ease: "none" }, tOv);
    const m5 = scene(t5, t6, "cut");
    kinPart(m5, "harvest.5", 0, 5, { x: LX, y: 190, w: 700, size: 64, em: ["less."], out: tUn });
    const c5 = lab("<small>1997/98: the fall in rice, as 100 blocks</small><b>over 0%</b><em>expected from less land planted with rice (lit)</em>", 0, 0.6, -3.2, tUn, t6, "val hot", { w: 460, dy: -160 });
    roll(c5.querySelector("b"), F("fao_share"), tOv, 1.4, (v) => "over " + Math.round(v) + "%");
    CRED1(t5 + 0.2, t6, "FAO and WFP, crop and food supply assessment for Indonesia, " + longDate(F("fao_date")));
    // harvest.6: September 2026 against September 2025, as BPS released it on 2 November 2026
    const tSp = word("harvest.6", "September", -0.2), t18 = word("harvest.6", "below", -0.4);
    shot(t6, t7 + 0.1, { tx: 0.2, ty: 2.0, tz: 0, dist: 15.5, az: -22, el: 12, shiftX: 0.1, shiftY: -0.04 }, { fin: 0.5, fout: 0.4 });
    move(t6, t7 - t6, { az: -6, dist: 14.8 });
    const SB = addU({ kind: "bars", bars: [{ x: -1.35, z: 0, w: 1.4, d: 1.4, h: F("sep25_mt") * 0.5, style: "rkSteel", grow: 0 }, { x: 1.45, z: 0, w: 1.4, d: 1.4, h: F("sep26_mt") * 0.5, style: "rkAmber", grow: 0 }] }, t6, t7 + 0.1);
    tl.to(SB.bars[0], { grow: 1, duration: 0.8, ease: "power3.out" }, t6 + 0.4); tl.to(SB.bars[1], { grow: 1, duration: 0.9, ease: "power3.out" }, tSp);
    lab("<small>September 2025</small>" + F("sep25_mt").toFixed(2) + " million tonnes<em>the biggest September since " + F("sep25_biggest_since") + "</em>", -1.35, F("sep25_mt") * 0.5, 0, t6 + 0.8, t7, "lab34", { w: 320, dy: -150 });
    const c6 = lab("<small>September 2026</small><b>" + F("sep26_mt").toFixed(2) + " million tonnes</b><em>&nbsp;</em>", 1.45, F("sep26_mt") * 0.5, 0, tSp + 0.6, t7, "lab34 hot", { w: 300, dy: -130 });
    roll(c6.querySelector("em"), F("sep26_fall"), t18 + 0.1, 0.9, (v) => "−" + Math.round(v) + "% on September 2025");
    // an average September, 2018 to 2025, as a dashed line across both
    const tAv = Math.min(t18 + 1.6, t7 - 2.2);
    dashLine(-2.5, 2.6, F("sep_avg_1825_mt") * 0.5, 0.85, tAv, t7 + 0.1);
    lab("<small>An average September</small>" + F("sep_avg_1825_mt").toFixed(2) + "<em>2018 to 2025</em>", 2.65, F("sep_avg_1825_mt") * 0.5, 0.85, tAv + 0.2, t7, "lab34 soft side", { w: 220, dx: 12, dy: -40 });
    const m6 = scene(t6, t7, "cut");
    note(m6, "About an average September: " + Math.abs(F("sep26_vs_avg")).toFixed(1) + "% below the 2018–2025 average.", LX, 200, 460, tAv + 0.3, t7);
    CRED1(t6 + 0.2, t7, "BPS, Berita Resmi Statistik of " + longDate(F("sep26_release")) + ": rice production, million tonnes of dry unhusked grain · an average September: BPS's monthly table, 2018 to 2025");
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
    lab("<small>January to April 2026</small>" + (F("scen_from") / 1e6).toFixed(1) + "<em>million tonnes</em>", -2.4, F("scen_from") / 1e6 * SK, 0, t7 + 1.0, t8, "lab34", { w: 290, dy: -150 });
    lab("<small>2027, if it falls as 2024 did</small>" + (F("scen_like24") / 1e6).toFixed(1) + "<em>million tonnes</em>", 0, F("scen_like24") / 1e6 * SK, 0, tSc + 1.0, t8, "lab34 hot", { w: 290, dy: -150 });
    lab("<small>As 2020 did</small>" + (F("scen_like20") / 1e6).toFixed(1) + "<em>million tonnes</em>", 2.4, F("scen_like20") / 1e6 * SK, 0, tSc + 1.4, t8, "lab34 hot", { w: 250, dy: -150 });
    const m7 = scene(t7, t8, "cut");
    note(m7, "<em>Arithmetic, not a forecast:</em> January to April 2026, cut as in 2024 or in 2020.", LX, 200, 460, tSc + 1.2, t8);
    CRED1(t7 + 0.2, t8, "BPS, rice production by month · the study's arithmetic (scenarios, not forecasts), million tonnes of dry unhusked grain");
    // harvest.8: the two tests set before the season (E-1b as amended on 8 November 2026). First April against March in 2027, as two
    // empty columns still to be measured; then January to April 2027 against 2025's (steel, BPS) with the gap marked (coral), and
    // May to December 2027 against 2025's bringing back at least half of it (amber). 2027's columns are outlines: nothing measured, the
    // gap's size drawn only to show the rule. Then the two due dates on a ribbon to February 2028
    const tWi = word("harvest.8", "Will", -0.2), tIf = word("harvest.8", "if", -0.2), tLe = word("harvest.8", "less", -0.2);
    const tMa = word("harvest.8", "May", -0.2), tHa = word("harvest.8", "half", -0.2), tAn = word("harvest.8", "answers", -0.3);
    move(t8, tWi + 0.4 - t8, { tx: -0.4, ty: 2.0, dist: 19, az: -4, el: 12, shiftX: 0.08, shiftY: -0.05 });
    tl.to(SC.bars, { grow: 0, duration: 0.6, ease: "power2.in" }, t8);
    const OLC = 0xdce6f0, ol = (x, y, h, t0, t1, color) => { const o = addU({ kind: "outline", x, y, z: 0, w: 1.4, h, d: 1.4, on: 0, color: color || OLC }, t0, t1);
      tl.to(o, { on: 1, duration: 0.5 }, t0); tl.to(o, { on: 0, duration: 0.4 }, t1 - 0.45); return o; };
    // test 1: April against March, 2027
    ol(-1.5, 0, 2.6, tWi, tIf + 0.2); ol(0.7, 0, 2.6, tWi + 0.15, tIf + 0.2);
    lab("<small>March " + year("e1a_needs") + "</small>to be measured", -1.5, 2.6, 0, tWi + 0.2, tIf, "lab34 soft small", { w: 200, dy: -110 });
    lab("<small>April " + year("e1a_needs") + "</small>to be measured", 0.7, 2.6, 0, tWi + 0.35, tIf, "lab34 soft small", { w: 200, dy: -110 });
    // test 2: the reference year's two windows, and 2027's
    const SK2 = 0.11, jaH = F("ref25_janapr_t") / 1e6 * SK2, mdH = F("ref25_maydec_t") / 1e6 * SK2, gp = 0.55, XJ = [-4.6, -2.2], XM = [1.4, 3.8];
    const R25 = addU({ kind: "bars", bars: [{ x: XJ[0], z: 0, w: 1.4, d: 1.4, h: jaH, style: "rkSteel", grow: 0 }, { x: XM[0], z: 0, w: 1.4, d: 1.4, h: mdH, style: "rkSteel", grow: 0 }] }, tIf, t9 + 0.1);
    tl.to(R25.bars[0], { grow: 1, duration: 0.8, ease: "power3.out" }, tIf + 0.2); tl.to(R25.bars[1], { grow: 1, duration: 0.8, ease: "power3.out" }, tMa);
    tl.to(R25.bars, { grow: 0, duration: 0.45, ease: "power2.in" }, tAn - 0.1);
    ol(XJ[1], 0, jaH - gp, tIf + 0.5, tAn + 0.4); ol(XJ[1], jaH - gp, gp, tLe, tAn + 0.4, 0xf26d5b);
    ol(XM[1], 0, mdH, tMa + 0.3, tAn + 0.4);
    const HB = addU({ kind: "bars", y: mdH, bars: [{ x: XM[1], z: 0, w: 1.4, d: 1.4, h: gp * F("e1b_pass_share"), style: "rkAmber", grow: 0 }] }, tHa - 0.2, t9 + 0.1);
    tl.to(HB.bars[0], { grow: 1, duration: 0.7, ease: "power2.out" }, tHa); tl.to(HB.bars[0], { grow: 0, duration: 0.4, ease: "power2.in" }, tAn - 0.1);
    lab("<small>January to April " + year("e1b_ref_year") + "</small>" + (F("ref25_janapr_t") / 1e6).toFixed(1) + "<em>million tonnes</em>", XJ[0], jaH, 0, tIf + 0.4, tAn, "lab34", { w: 220, dy: -150 });
    const lj = lab("<small>January to April " + year("e1b_needs") + "</small>to be measured<em>&nbsp;</em>", XJ[1], jaH, 0, tIf + 0.7, tAn, "lab34 soft small", { w: 220, dy: -150 });
    tl.set(lj.querySelector("em"), { textContent: "if less: the gap, in red" }, tLe + 0.2);
    lab("<small>May to December " + year("e1b_ref_year") + "</small>" + (F("ref25_maydec_t") / 1e6).toFixed(1) + "<em>million tonnes</em>", XM[0], mdH, 0, tMa + 0.2, tAn, "lab34", { w: 220, dy: -150 });
    const lm = lab("<small>May to December " + year("e1b_needs") + "</small>to be measured<em>&nbsp;</em>", XM[1], mdH + gp * F("e1b_pass_share"), 0, tMa + 0.5, tAn, "lab34 soft small", { w: 220, dy: -150 });
    tl.set(lm.querySelector("em"), { textContent: "at least half of the gap back, in amber" }, tHa + 0.3);
    // the two due dates, on a ribbon from January 2027 to March 2028
    const RIB = { x0: LX, x1: RX, y: 660 };                            // (higher than the other ribbons: the studio is empty under it)
    const g8 = layer(tAn - 0.1, t9), Y0 = Date.UTC(2027, 0, 1), Y1 = Date.UTC(2028, 3, 1), X = (y, mo) => RIB.x0 + ((Date.UTC(y, mo - 1, 1) - Y0) / (Y1 - Y0)) * (RIB.x1 - RIB.x0);
    svgEl("rect", { x: 0, y: 560, width: 1920, height: 520, fill: "url(#pp-low)" }, g8);
    svgEl("line", { x1: RIB.x0, x2: RIB.x1, y1: RIB.y, y2: RIB.y, class: "rib-track" }, g8);
    for (let k = 0; k < 15; k++) { const y = k < 12 ? 2027 : 2028, mo = (k % 12) + 1, xx = X(y, mo); svgEl("line", { x1: xx, x2: xx, y1: RIB.y - 7, y2: RIB.y + 7, class: "rib-tick" }, g8);
      if (mo % 2 === 1) T(g8, xx + 8, RIB.y + 30, MON[mo - 1].slice(0, 3) + (mo === 1 ? " " + y : ""), "rib-mo"); }
    const pin = (ym, txt, t) => { const [y, mo] = ym.split("-").map(Number), xx = (X(y, mo) + X(mo === 12 ? y + 1 : y, mo === 12 ? 1 : mo + 1)) / 2, p = svgEl("g", {}, g8);
      svgEl("line", { x1: xx, x2: xx, y1: RIB.y, y2: RIB.y - 108, class: "mark" }, p); svgEl("circle", { cx: xx, cy: RIB.y, r: 8, class: "rib-dot" }, p);
      const a = xx > 1400 ? "end" : "start", dx = xx > 1400 ? -12 : 12; T(p, xx + dx, RIB.y - 112, monthYear(ym), "rib-hot", a); T(p, xx + dx, RIB.y - 84, txt, "rib-soft", a); tl.fromTo(p, { autoAlpha: 0, y: -20 }, { autoAlpha: 1, y: 0, duration: 0.4, ease: "back.out(1.6)" }, t); };
    pin(F("e1a_when"), "Will April " + year("e1a_needs") + " beat March?", word("harvest.8", "June", -0.3));
    pin(F("e1b_when"), "May to December: at least half of the gap back?", word("harvest.8", "February", -0.3));
    CRED1(t8 + 0.2, tAn, "The study's checks, set before the 2026/27 season (the second in tonnes since " + longDate(F("e1b_amended")) + ") · " + year("e1b_ref_year") + ": BPS, production by month · the gap drawn to show the rule, not measured");
    CRED1(tAn, t9, "The study's checks, scored on BPS's first releases with April " + year("e1a_needs") + " and with December " + year("e1b_needs") + " measured");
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
    place("one block: 1% of the zones", RCOL[0].lon, RCOL[0].lat, tZo + 1.0, tBy, { w: 300, alt: WZ + 0.05, dx: -350, cls: "rt" });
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
    note(m, "A season zone: <em>" + F("bmkg_zom_term") + "</em> in BMKG's words.", LX, 200, 460, tZo, tLt + 2.4);
    CRED1(c0 + 0.4, tBy - 0.2, "BMKG, season outlooks of " + longDate(F("bmkg_late_date")) + " and " + longDate(F("bmkg_when_date")) + ", in BMKG's words · " + CREDREL);
    CRED1(tBy - 0.2, t4, "BMKG, Analisis Dinamika Atmosfer Dasarian III Oktober 2026 (" + longDate("2026-11-03") + "), in BMKG's words · " + CREDREL);
    waffleOff(0, tJv - 0.6); waffleOff(2, tJv - 0.6);
    tl.to(RL, { hotK: 0, duration: 0.5 }, t4 - 0.4);
  }
  // the study's outlook on a ribbon from September 2026 to April 2027: each regency lights cyan on its usual date, amber on the outlook's;
  // the typical regency's two dates with the outlook's 80% range under them; five of the biggest rice regencies pinned with theirs;
  // the latest season since 1981 and the date the outlook is checked, on the same ribbon
  {
    const t4 = at("rains.4", -0.3), t5 = at("rains.5", -0.3), t6 = at("rains.6", -0.3), tE = END("rains") + 0.1;
    const tOu = word("rains.4", "outlook", -0.2), tTy = word("rains.4", "typical", -0.3), tUs = word("rains.4", "usually", -0.2), tCo = word("rains.4", "come", -0.2);
    const tPa = word("rains.5", "past", -0.2), tTe = word("rains.5", "test,", -0.3), tCk = word("rains.5", "checked", -0.2);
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
    svgEl("rect", { x: 0, y: 600, width: 1920, height: 480, fill: "url(#pp-low)" }, g);
    svgEl("line", { x1: RIB.x0, x2: RIB.x1, y1: RIB.y, y2: RIB.y, class: "rib-track" }, g);
    for (let k = 0; k < 8; k++) { const y = k < 4 ? 2026 : 2027, mo = ((8 + k) % 12) + 1, xx = X(Date.UTC(y, mo - 1, 1));
      svgEl("line", { x1: xx, x2: xx, y1: RIB.y - 7, y2: RIB.y + 7, class: "rib-tick" }, g); T(g, xx + 8, RIB.y + 30, MON[mo - 1].slice(0, 3) + (mo === 1 ? " 2027" : mo === 9 ? " 2026" : ""), "rib-mo"); }
    svgEl("circle", { cx: 0, cy: 0, r: 8, class: "rib-dot" }, cur); g.appendChild(cur);
    tl.fromTo(cur, { x: RIB.x0, y: RIB.y }, { x: RIB.x1, y: RIB.y, duration: tB - tA, ease: "none", immediateRender: false }, tA);
    for (let k = 0; k <= 32; k++) { const tt = tA + (k / 32) * (tB - tA), dd = new Date(d0 + (k / 32) * (d1 - d0)); tl.set(CT, { textContent: dd.getUTCDate() + " " + MON[dd.getUTCMonth()].slice(0, 3) + " " + dd.getUTCFullYear() }, tt); }
    on(cur, tA - 0.1, tB + 0.6, { in: 0.2 });
    // how far the rain record runs (a short mark on the ribbon, its words to its left, clear of the dates)
    const xr = X(ms(F("rain_through")));
    const rr = svgEl("g", {}, g); svgEl("line", { x1: xr, x2: xr, y1: RIB.y + 12, y2: RIB.y - 34, class: "mark" }, rr); T(rr, xr - 10, RIB.y - 36, "rain measured up to " + longDate(F("rain_through")), "rib-soft", "end");
    on(rr, tOf(F("rain_through")), t6, { in: 0.3 });
    // the typical regency's two dates, the delay between them, and the outlook's 80% range on the track
    const xa = X(ms(F("typ_normal"))), xb = X(ms(F("typ_expected"))), xl = X(ms(F("typ_lo"))), xh = X(ms(F("typ_hi")));
    // the delay rolls on its arrow as it is said; the two dates come with "usually"
    const tAb = word("rains.4", "about", -0.2), t52 = word("rains.4", "52", -0.3), tSv = word("rains.4", "seven", -0.1);
    const tw = svgEl("g", {}, g);
    svgEl("rect", { x: xa - 4, y: RIB.y - 10, width: 8, height: 20, rx: 3, class: "rib-block" }, tw); svgEl("rect", { x: xb - 4, y: RIB.y - 10, width: 8, height: 20, rx: 3, class: "rib-block hot" }, tw);
    svgEl("path", { d: "M" + (xa + 8) + " " + (RIB.y - 40) + "H" + (xb - 8) + "M" + (xb - 20) + " " + (RIB.y - 49) + "L" + (xb - 8) + " " + (RIB.y - 40) + "L" + (xb - 20) + " " + (RIB.y - 31), class: "rib-arrow" }, tw);
    const dl = T(tw, (xa + xb) / 2, RIB.y - 56, "about 0 days", "rib-hot", "middle");
    roll(dl, F("outlook_later"), t52, 1.0, (v) => "about " + Math.round(v) + " days");
    tl.set(dl, { textContent: "about " + Math.round(F("outlook_later")) + " days: " + F("outlook_weeks") + " weeks" }, tSv);
    on(tw, tAb, t6, { in: 0.35, y: -8 });
    const dt = svgEl("g", {}, g);
    T(dt, xa - 8, RIB.y - 92, "usually about " + dayMonth(F("typ_normal")), "rib-lab cy", "end"); T(dt, xb + 8, RIB.y - 92, "the outlook: about " + dayMonth(F("typ_expected")), "rib-lab", "start");
    on(dt, tUs, t6, { in: 0.35, y: -8 });
    const mid = svgEl("g", {}, g); T(mid, (xa + xb) / 2, RIB.y - 126, "the middle of the " + F("outlook_regencies") + " regencies: half later, half sooner", "rib-soft", "middle");
    on(mid, tTy + 0.3, t5 + 0.2, { in: 0.35 });
    const rg = svgEl("g", {}, g);
    svgEl("rect", { x: xl, y: RIB.y - 13, width: xh - xl, height: 26, rx: 8, class: "rib-range" }, rg);
    T(rg, xh + 12, RIB.y - 52, "the outlook's 80% range, if its line holds:", "rib-soft", "start");
    T(rg, xh + 12, RIB.y - 20, "about " + F("typ_lo_days") + " to " + F("typ_hi_days") + " days late", "rib-hot", "start");
    on(rg, tCk - 0.2, t6, { in: 0.4 });
    // the latest season since 1981, on the same ribbon: the outlook lies past it
    const xL = X(ms(F("typ_normal")) + Math.round(F("latest_median_days")) * 864e5), lt = svgEl("g", {}, g);
    svgEl("rect", { x: xL - 4, y: RIB.y - 10, width: 8, height: 20, rx: 3, class: "rib-block ghost" }, lt);
    T(lt, xL, RIB.y - 126, "the latest since " + F("first_season") + ": " + F("latest_median_season") + "/" + String(F("latest_median_season") + 1).slice(2) + ", about " + Math.round(F("latest_median_days")) + " days", "rib-soft", "middle");
    on(lt, t5 + 0.3, t6, { in: 0.35 });
    // when it is checked
    const xc = X(ms(F("g10_by"))), ck = svgEl("g", {}, g);
    svgEl("line", { x1: xc, x2: xc, y1: RIB.y + 12, y2: RIB.y - 122, class: "mark" }, ck); T(ck, xc - 10, RIB.y - 126, "checked against the real rains by " + longDate(F("g10_by")), "rib-soft", "end");
    on(ck, tCk, t6, { in: 0.35 });
    // five of Java's biggest rice regencies, each pinned as the cursor reaches its outlook date: usually, then the outlook
    const PIN = [["3215", "rt"], ["3212", ""], ["3301", ""], ["3321", ""], ["3524", ""]];
    const shortD = (iso) => dayMonth(iso).replace(/ (\w{3})\w*$/, " $1");
    PIN.forEach(([c, cls]) => { const r = REG[c];
      place("<small>" + r.n + "</small>usually " + shortD(r.normal) + "<em>outlook " + shortD(r.central) + "</em>", r.lon, r.lat, Math.min(tOf(r.central), t5 - 0.4), t6, { w: 210, cls: cls + " pin", dx: cls ? -228 : 18 }); });
    const m = scene(t4, t6, "cut");
    note(m, "openstudy.id's outlook, <em>a research test</em>, issued " + longDate(F("outlook_issued")) + ". BMKG's is the official forecast.", LX, 170, 460, t4 + 0.3, t5);
    note(m, "Built on September estimates that came in lower: NOAA's official index for July to September, estimated " + sgn(F("out_est_roni"), 2) + " °C, measured " + sgn(F("roni_2026"), 2) + " °C.", LX, 170, 460, tPa, t6);
    CRED1(t4 + 0.2, t6, "The study's outlook of " + longDate(F("outlook_issued")) + ", from CHIRPS rain and NOAA's indices (estimated to " + longDate(F("out_est_through")) + ") · regency outlines: HDX COD-AB (BPS) · " + CREDREL);
    // In short, over the map with the outlook's dates glowing
    tl.to(RL, { camLon: JAVA.camLon - 1.4, tgtLon: JAVA.tgtLon - 1.0, camAlt: JAVA.camAlt + 0.5, duration: tE - t6, ease: "sine.inOut" }, t6);
    inShort("rains.6", { em: ["late", "seven", "test,"], w: 820 });
    CRED1(t6 + 0.2, tE - 0.1, "BMKG · the study's outlook (a research test) · " + CREDREL);
    reliefOff(tE + 0.2);
    tl.set(HJ, { k: 0, n: 0 }, tE + 0.25); tl.set(RL, { litK: 0, litN: 0 }, tE + 0.25);
    void tTe;
  }

  // ═════════════ 6 · will rice cost more? (over West Java's rice belt at dusk: the mill's prices as blocks; world and wholesale rice
  // as two lines on one scale from zero; no retail prices) ═════════════
  {
    const c0 = START("prices") + 0.3, t2 = at("prices.2", -0.3), t3 = at("prices.3", -0.3), t4 = at("prices.4", -0.3), t5 = at("prices.5", -0.3), tE = END("prices") + 0.1;
    const P = D.prices, m0 = P.mill_prev, m1 = F("mill_date"), A = P.mill[m0], B = P.mill[m1];
    // the world under the prices: West Java's rice plain at dusk, drifting east; dark fall-offs behind the words and the charts
    const BELT = { camLon: 107.2, camLat: -11.0, camAlt: 3.3, tgtLon: 107.4, tgtLat: -6.6, tgtAlt: 0, fov: 34, shiftX: -0.06, shiftY: 0.04 };
    reliefOn(c0 - 0.2, Object.assign({}, BELT, { night: 0.42, borders: 0.28 }), { fin: 0.9 });
    tl.to(RL, { camLon: BELT.camLon + 1.8, tgtLon: BELT.tgtLon + 1.6, camAlt: BELT.camAlt + 0.4, duration: tE - c0, ease: "sine.inOut" }, c0);
    reliefOff(tE + 0.2);
    panel(c0, tE, 980);
    svgEl("rect", { x: 620, y: 0, width: 1300, height: 1080, fill: "url(#pp-right)" }, layer(c0, tE, "cut"));
    // the mill: premium and medium, a year apart, as solid blocks on one scale; each rise pinned over its pair
    const g2 = layer(c0, t3 + 0.2), base = 760, KP = 0.032, bw = 150, gx = (i) => 1000 + i * 190;
    pan(g2, c0, t3 + 0.2, 1380, 600, 1.05, -30);
    const tPr = word("prices.2", "premium", -0.2), tMd = word("prices.2", "medium", -0.2), tBg = word("prices.2", "That", -0.2);
    [[A[0], "steel", 0], [B[0], "warm", 1], [A[1], "steel", 2.25], [B[1], "gas", 3.25]].forEach(([v, cls, i], k) => {
      const t = k === 0 ? t2 + 0.3 : k === 2 ? t2 + 0.5 : k < 2 ? tPr + 0.3 : tMd + 0.3; vb(g2, gx(i), base, bw, v * KP, cls, t, 0.8);
      say(g2, gx(i) + bw / 2, base - v * KP - 26, "Rp " + nf(v), "tick-s" + (k % 2 ? " hot" : ""), "middle", t + 0.5); });
    say(g2, gx(0.5) + bw / 2, base + 40, "Premium", "rib-lab", "middle", t2 + 0.4); say(g2, gx(2.75) + bw / 2, base + 40, "Medium", "rib-lab", "middle", t2 + 0.6);
    say(g2, gx(0) + bw / 2, base + 72, monthYear(m0), "tick-s", "middle", t2 + 0.4); say(g2, gx(1) + bw / 2, base + 72, monthYear(m1), "tick-s hot", "middle", tPr + 0.3);
    const pPr = say(g2, gx(0.5) + bw / 2, base - B[0] * KP - 72, "+0.0%", "big-v hot", "middle", tPr + 0.5);
    roll(pPr, F("mill_premium_yoy"), tPr + 0.6, 0.9, (v) => "+" + v.toFixed(1) + "%");
    const pMd = say(g2, gx(2.75) + bw / 2, base - B[1] * KP - 72, "+0.0%", "big-v hot", "middle", tMd + 0.5);
    roll(pMd, F("mill_medium_yoy"), tMd + 0.6, 0.8, (v) => "+" + v.toFixed(1) + "%");
    const m2 = scene(c0, t3, "cut");
    kinPart(m2, "prices.1", 0, 99, { x: LX, y: 190, w: 760, size: 70, em: ["cost", "more?"], out: t2 + 0.6 });
    note(m2, "<em>At the mill</em>, rupiah a kilogram: the price as rice leaves the mill, before wholesale and shops.", LX, 220, 440, t2 + 0.6, tBg);
    const cb = counter1(m2, "sm", "Rp 0", "more for a " + F("bag_kg") + "-kilogram bag of premium rice at the mill, than a year before", LX, 300); cb.style.maxWidth = "520px";
    on(cb, tBg, t3, { in: 0.3, y: 10 }); roll(cb.querySelector(".cnt-n"), Math.round(F("bag_rise_rp") / 100) * 100, tBg + 0.3, 1.1, (v) => "about Rp " + nf(Math.round(v / 100) * 100));
    CRED1(c0 + 0.4, t3, "BPS, Berita Resmi Statistik (" + longDate("2026-10-01") + "): rice prices at the mill · a bag's rise: the study's arithmetic · " + CREDREL);
    // abroad: world rice in rupiah and Indonesia's wholesale price, January 2021 to September 2026, on one scale from zero; blocks at
    // their ends stand on the same zero, so the share reads true
    const g3 = layer(t3, tE), M = P.months, n = M.length, X0 = 700, X1 = 1280, YB = 760, KY = 0.027, px = (i) => X0 + (i / (n - 1)) * (X1 - X0), py = (v) => YB - v * KY;
    pan(g3, t3, tE, 1100, 560, 1.04, -30);
    [5000, 10000, 15000].forEach((v) => { svgEl("line", { x1: X0, x2: X1, y1: py(v), y2: py(v), class: "grid" }, g3); T(g3, X0 - 12, py(v) + 7, "Rp " + nf(v), "tick-s", "end"); });
    svgEl("line", { x1: X0, x2: X1 + 180, y1: YB, y2: YB, class: "axis" }, g3); T(g3, X0 - 12, YB + 7, "Rp 0", "tick-s", "end");
    [2021, 2022, 2023, 2024, 2025, 2026].forEach((y) => { const i = M.findIndex((r) => r[0] === y + "-01"); if (i >= 0) T(g3, px(i), YB + 34, String(y), "tick-s", "middle"); });
    const LA = svgEl("path", { d: "M" + M.map((r, i) => px(i).toFixed(1) + " " + py(r[2]).toFixed(1)).join("L"), class: "line-b" }, g3);
    const LB = svgEl("path", { d: "M" + M.map((r, i) => px(i).toFixed(1) + " " + py(r[1]).toFixed(1)).join("L"), class: "line-a" }, g3);
    draw(LA, t3 + 0.3, 2.2, "power1.inOut"); draw(LB, t3 + 0.5, 2.2, "power1.inOut");
    const last = M[n - 1];
    // each line named at its right end
    say(g3, X1 - 6, py(last[2]) - 18, "wholesale rice, Indonesia", "rib-cy", "end", t3 + 2.4);
    say(g3, X1 - 6, Math.max(...M.slice(-30).map((r) => py(r[1]))) + 34, "world rice in rupiah, before shipping and duty", "rib-hot", "end", t3 + 2.6);
    // India's export ban and its lifting, each labelled on its own side of its line
    const iBan = M.findIndex((r) => r[0] === P.ban.slice(0, 7)), iLift = M.findIndex((r) => r[0] === P.lift.slice(0, 7));
    [[iBan, "India bans exports, " + longDate(P.ban), "end", -8], [iLift, "India lifts the ban, " + longDate(P.lift), "start", 8]].forEach(([i, txt, an, dx], k) => { const q = svgEl("g", {}, g3);
      svgEl("line", { x1: px(i), x2: px(i), y1: YB, y2: 288, class: "mark" }, q); T(q, px(i) + dx, 296, txt, "tick-s", an); on(q, t3 + 1.6 + k * 0.3, t5, { in: 0.3 }); });
    // the two prices now, as blocks from the same zero; the world one about 57% of the wholesale one
    const tGap = word("prices.3", "Yet", -0.2), xe = X1 + 170;
    vb(g3, X1 + 30, YB, 50, last[2] * KY, "cy", tGap, 0.8); vb(g3, X1 + 100, YB, 50, last[1] * KY, "warm", tGap + 0.3, 0.8);
    say(g3, X1 + 55, py(last[2]) - 22, "Rp " + nf(last[2]), "tick-s", "middle", tGap + 0.5);
    say(g3, xe, py(last[1]) - 6, "Rp " + nf(last[1]), "tick-s hot", "start", tGap + 0.8);
    const sh = say(g3, xe, py(last[1]) + 62, "about 0%", "big-v hot", "start", tGap + 0.5);
    roll(sh, F("world_share") * 100, tGap + 0.6, 0.9, (v) => "about " + Math.round(v) + "%");
    say(g3, xe, py(last[1]) + 98, "of the wholesale price", "tick-s", "start", tGap + 0.7);
    const m3 = scene(t3, t5, "cut");
    const cw = counter1(m3, "", "+0%", "world rice in dollars, " + monthYear(last[0]) + " against a year earlier", LX, 270); cw.style.maxWidth = "460px";
    on(cw, word("prices.3", "cost", -0.2), tGap, { in: 0.3, y: 10 }); roll(cw.querySelector(".cnt-n"), F("world_yoy") * 100, word("prices.3", "cost", -0.1), 0.9, (v) => "+" + Math.round(v) + "%");
    note(m3, "Even after its rise, world rice cost far less than rice in Indonesia, before shipping and duty.", LX, 270, 440, tGap + 1.2, t4);
    note(m3, "“Did not hold”: the split failed the study's checks, so none is shown.", LX, 270, 440, word("prices.4", "split", -0.3), t5);
    CRED1(t3 + 0.2, t5, "World Bank Commodity Price Data, Thai white rice 5% (CC BY 4.0), at ECB reference rates · BPS, wholesale rice prices · " + CREDREL);
    inShort("prices.5", { em: ["more", "cannot"], w: 420, size: 50, panel: 800 });
    CRED1(t5 + 0.2, tE - 0.1, "BPS · World Bank (CC BY 4.0) at ECB rates · " + CREDREL);
    void t4;
  }

  // ═════════════ 7 · can the government soften the blow? (the studio: Bulog's rice as blocks; imports; then the pumps on Java) ═════════════
  {
    const c0 = START("buffers") + 0.3, t2 = at("buffers.2", -0.3), t3 = at("buffers.3", -0.3), t4 = at("buffers.4", -0.3), t6 = at("buffers.6", -0.3), tE = END("buffers") + 0.1;
    const tNb = word("buffers.1", "Nobody", -0.15), tBut = word("buffers.1", "But", -0.15), t23 = word("buffers.2", "September", -0.3), t26 = word("buffers.2", "October", -0.3);
    const tTw = word("buffers.2", "two", -0.3), tJu = word("buffers.2", "June", -0.3);
    const n23 = Math.round(F("bulog_2023") * 10), n26 = Math.round(F("bulog_oct") * 10), XA = -3.3, XB = 3.0, WCOLS = 6;
    // Bulog's rice, a block for each 100,000 tonnes: late September 2023 against early October 2026
    shot(c0, t3 + 0.1, { tx: 0.0, ty: 1.0, tz: -1.4, dist: 19.5, az: -18, el: 30, shiftX: 0.12, shiftY: -0.06 }, { fin: 0.8, fout: 0.45 });
    move(c0, t2 - c0, { az: -10, dist: 18.2 }); move(t2, t3 - t2, { az: 0, el: 26, dist: 17.8 });
    const WA = addU({ kind: "waffle", n: n23, cols: WCOLS, size: 0.56, gap: 0.1, x: XA, z: 0, show: 0, style: "rkSteel" }, c0, t3 + 0.1);
    const WB = addU({ kind: "waffle", n: n26, cols: WCOLS, size: 0.56, gap: 0.1, x: XB, z: 0, show: 0, style: "rkAmber" }, c0, t3 + 0.1);
    tl.to(WA, { show: n23, duration: 0.9, ease: "none" }, tBut);
    tl.to(WB, { show: n26, duration: 1.6, ease: "none" }, t26 + 0.2);
    lab("<small>Bulog, " + longDate(F("bulog_2023_date")) + "</small>" + F("bulog_2023").toFixed(1) + " million tonnes<em>one block: 100,000 tonnes</em>", XA, 0.6, -1.2, t23, t3, "lab34", { w: 340, dy: -150 });
    lab("<small>Bulog, " + longDate(F("bulog_oct_date")) + "</small>about " + F("bulog_oct").toFixed(1) + " million tonnes", XB, 0.6, -2.9, t26 + 0.6, t3, "lab34 hot", { w: 360, dy: -130 });
    const m = scene(c0, t3, "cut");
    kinPart(m, "buffers.1", 0, 6, { x: LX, y: 190, w: 760, size: 66, em: ["soften"], out: tNb - 0.05 });
    kinPart(m, "buffers.1", 6, 10, { x: LX, y: 190, w: 760, size: 66, em: ["Nobody"], out: t23 - 0.2 });
    const c = lab("<b>0 times</b><em>as much rice in store</em>", (XA + XB) / 2, 0.2, -0.6, tTw - 0.1, t3, "val hot", { w: 240, dy: -40 });
    roll(c.querySelector("b"), F("stock_times"), tTw, 1.0, (v) => v.toFixed(1) + " times");
    void tJu;
    CRED1(c0 + 0.4, t3, "Bulog's stock: Investortrust (" + longDate(F("bulog_2023_date")) + "); National Food Agency (" + longDate(F("bulog_oct_pub")) + ") · the minister: Metro TV (" + longDate("2026-06-24") + ")");
    // imports by year (BPS), and none planned for eating in 2026; ships pass behind
    const I = D.imports, YS = Object.keys(I), KI = 0.75, xs = (i) => -3.6 + i * 1.35, tNo = word("buffers.3", "government", -0.2);
    shot(t3, t4 + 0.1, { tx: 0, ty: 2.0, tz: 0, dist: 17.5, az: -18, el: 12, shiftX: 0.1, shiftY: -0.04 }, { fin: 0.5, fout: 0.45 });
    move(t3, t4 - t3, { az: -4, dist: 16.2 });
    const IB = addU({ kind: "bars", bars: YS.map((y, i) => ({ x: xs(i), z: 0, w: 1.0, d: 1.0, h: Math.max(0.05, I[y] * KI), style: y === "2023" || y === "2024" ? "rkAmber" : "rkSteel", grow: 0 })) }, t3, t4 + 0.1);
    IB.bars.forEach((b, i) => tl.to(b, { grow: 1, duration: 0.8, ease: "power3.out" }, t3 + 0.4 + i * 0.12));
    YS.forEach((y, i) => { lab(y, xs(i), 0, 0.8, t3 + 0.6 + i * 0.12, t4, "lab34 soft", { w: 120, dy: 8 }); lab(I[y].toFixed(2), xs(i), I[y] * KI, 0, t3 + 0.9 + i * 0.12, t4, "val" + (y === "2023" || y === "2024" ? " hot" : ""), { w: 140, dy: -60 }); });
    const OL = addU({ kind: "outline", x: xs(YS.length), y: 0, z: 0, w: 1.0, h: 1.2, d: 1.0, on: 0, color: 0x9fe6c8 }, t3, t4 + 0.1);
    tl.to(OL, { on: 1, duration: 0.6 }, tNo);
    lab("2026", xs(YS.length), 0, 0.8, tNo, t4, "lab34 soft", { w: 120, dy: 8 });
    lab("none planned<em>for eating, the government says</em>", xs(YS.length), 1.2, 0, tNo + 0.3, t4, "lab34 soft", { w: 380, dy: -120 });
    lab("Rice imported each year, million tonnes", (xs(0) + xs(YS.length)) / 2, Math.max(...YS.map((y) => I[y])) * KI + 1.1, 0, t3 + 0.4, t4, "lab34 soft small", { w: 600 });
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
    void tWh; void tRs;
    CRED1(t4 + 0.2, t6, "Ministry of Agriculture (" + longDate("2025-02-28") + ") · the President's staff office, via Kontan (" + longDate("2024-08-05") + ") · " + CREDREL);
    reliefOff(t6 + 0.3);
    tl.set(RL, { hotK: 0, hot: [] }, t6 + 0.35);
    // In short, over the rice in store
    shot(t6, tE, { tx: 1.0, ty: 1.0, tz: -1.4, dist: 22, az: 6, el: 30, shiftX: 0.16, shiftY: 0.02 }, { fin: 0.6, fout: 0.45 });
    move(t6, tE - t6, { az: -2, dist: 21.4 });
    const WC = addU({ kind: "waffle", n: n23, cols: WCOLS, size: 0.56, gap: 0.1, x: -1.3, z: 0, show: n23, style: "rkSteel" }, t6, tE);
    const WD = addU({ kind: "waffle", n: n26, cols: WCOLS, size: 0.56, gap: 0.1, x: 3.0, z: 0, show: n26, style: "rkAmber" }, t6, tE);
    void WC; void WD;
    inShort("buffers.6", { em: ["far", "more", "never"], w: 800 });
    CRED1(t6 + 0.2, tE - 0.1, "Bulog, via Investortrust and the National Food Agency · Ministry of Agriculture · the President's staff office, via Kontan");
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
    note(m, F("e3_n") + " provinces, with their rain-fed shares of " + F("rainfed_year") + ".", LX, 200, 460, tPr, t4);
    kinPart(m, "who.4", widx("who.4", "a"), 99, { x: LX, y: 190, w: 760, size: 58, em: ["rice", "sell."], out: t5 });
    CRED1(c0 + 0.4, t3, "Ministry of Agriculture (" + longDate("2025-02-28") + "): rain-fed rice fields · " + CREDREL);
    CRED1(t3, t5, "BPS, rice production by province, 2023 and 2024 · province outlines: geoBoundaries, © OpenStreetMap contributors (ODbL) · " + CREDREL);
    tl.to(RL, { camLon: INDO.camLon + 1.5, duration: t5 - t4, ease: "sine.inOut" }, t4);
    // who.5 stays on the world: Java at dusk, the farmers' line over it
    tl.to(HP, { k: 0, duration: 0.6 }, t5 - 0.2);
    tl.to(RL, Object.assign({}, JAVA, { camAlt: 6.4, camLat: -16.0, camLon: JAVA.camLon - 1.4, tgtLon: JAVA.tgtLon - 1.2, night: 0.42, duration: 2.4, ease: "sine.inOut" }), t5 - 0.1);
    tl.to(RL, { camLon: JAVA.camLon + 0.2, tgtLon: JAVA.tgtLon + 0.2, duration: t6 - t5 - 2.3, ease: "sine.inOut" }, t5 + 2.3);
    reliefOff(t6 + 0.3);
    // who.5: farmers' terms of trade through 2024 above that year's harvest, month by month: the peak in February, the thinnest month
    svgEl("rect", { x: 620, y: 0, width: 1300, height: 1080, fill: "url(#pp-right)" }, layer(t5, t6 + 0.1, "cut"));
    const g5 = layer(t5, t6 + 0.1), N = D.ntp24, H = D.harvest.months["2024"], X0 = 880, X1 = 1760, px = (i) => X0 + (i / 11) * (X1 - X0), lo = 98, hi = 124, py = (v) => 520 - ((v - lo) / (hi - lo)) * 330;
    pan(g5, t5, t6 + 0.1, 1300, 560, 1.07, -40);
    const tFb = word("who.5", "peaked", -0.3), tHv = word("who.5", "harvested", -0.4), tLt = word("who.5", "late", -0.3);
    H.forEach((v, i) => { vb(g5, px(i) - 22, 768, 44, v * 22, i === 1 ? "warm" : "steel", t5 + 0.3 + i * 0.05, 0.6); if (i % 2 === 0) say(g5, px(i), 800, MON[i].slice(0, 3), "tick-s", "middle", t5 + 0.4); });
    say(g5, X0 - 34, 758, "rice harvested each month, 2024", "rib-soft", "end", t5 + 0.6);
    const ln = svgEl("path", { d: "M" + N.map((v, i) => px(i).toFixed(1) + " " + py(v).toFixed(1)).join("L"), class: "ntp-line" }, g5);
    draw(ln, t5 + 0.6, 1.8, "power1.inOut");
    say(g5, X0 - 30, py(hi) - 48, "farmers' terms of trade, food crops: what they get against what they pay", "rib-lab", "start", t5 + 0.6);
    say(g5, X0 - 30, py(hi) - 20, "above 100: better than in 2018", "rib-soft", "start", t5 + 0.8);
    const pk = svgEl("circle", { cx: px(1), cy: py(N[1]), r: 9, class: "rib-dot" }, g5); on(pk, tFb, null, { in: 0.3 });
    say(g5, px(1) + 18, py(N[1]) - 14, N[1].toFixed(2) + ", February 2024", "rib-hot", "start", tFb + 0.1);
    say(g5, X0 - 34, 708, "February: about " + (F("feb_2024_t") / 1e6).toFixed(1) + " million tonnes", "tick-s hot", "end", tHv);
    const mk = svgEl("circle", { cx: px(4), cy: py(N[4]), r: 8, class: "rib-dot cy" }, g5); on(mk, tLt, null, { in: 0.3 });
    say(g5, px(4) + 16, py(N[4]) + 30, N[4].toFixed(2) + ", May 2024", "rib-cy", "start", tLt + 0.1);
    CRED1(t5 + 0.2, t6, "BPS, farmers' terms of trade for food crops (2018 = 100), and rice production by month, 2024 · " + CREDREL);
    // who.6 and who.7: farm families who buy more rice than they sell, as two hundreds of blocks
    const tL = word("who.6", "about", -0.15), tNl = word("who.6", "almost", -0.15), WX = [-3.0, 3.0];
    shot(t6, t8 + 0.1, { tx: 0, ty: 0.4, tz: -1.5, dist: 20.5, az: 0, el: 34, shiftX: 0.1, shiftY: -0.05 }, { fin: 0.6, fout: 0.45 });
    move(t6, t8 - t6, { dist: 19.6 });
    const NA = addU({ kind: "waffle", n: 100, cols: 10, size: 0.42, gap: 0.08, x: WX[0], z: 0, show: 0, style: "rkSteel", paint: [{ from: 0, to: F("net_land"), k: 0, style: "rkAmber", lift: 0.08 }] }, t6, t8 + 0.1);
    const NB = addU({ kind: "waffle", n: 100, cols: 10, size: 0.42, gap: 0.08, x: WX[1], z: 0, show: 0, style: "rkSteel", paint: [{ from: 0, to: F("net_landless"), k: 0, style: "rkAmber", lift: 0.08 }] }, t6, t8 + 0.1);
    tl.to([NA, NB], { show: 100, duration: 1.2, ease: "none" }, t6 + 0.3);
    tl.to(NA.paint[0], { k: 1, duration: 0.8, ease: "none" }, tL); tl.to(NB.paint[0], { k: 1, duration: 0.8, ease: "none" }, tNl);
    lab("<small>Farm families with land</small>about " + F("net_land") + "%", WX[0], 0.3, -3.0, tL + 0.8, t7, "lab34 hot", { w: 340, dy: -110 });
    lab("<small>Without land</small>almost " + F("net_landless") + "%", WX[1], 0.3, -3.0, tNl + 0.8, t7, "lab34 hot", { w: 300, dy: -110 });
    lab("Buy more rice than they sell (lit) · one block: 1% of families", 0, 0.3, -3.0, t6 + 0.5, t7, "lab34 soft small", { w: 640, dy: -190 });
    const m6 = scene(t6, t8, "cut");
    kinPart(m6, "who.7", 0, 99, { x: LX, y: 190, w: 700, size: 64, em: ["cost,"], out: t8 });
    CRED1(t6 + 0.2, t8, "Dartanto (2010), from the 2005 national household survey (SUSENAS)");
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
      const A0 = -1.6, A1 = 5.2, alongAt = (t) => A0 + ((A1 - A0) * (t - tA)) / (tB - tA + 0.6);
      tl.set(ST, { lon0: 109, lat0: -7, heading: -12, alt: 693, size: 0.012, swathKm: 250, veil: 0.5, from: alongAt(tA + 0.4), frame: 0, paint: 0, beam: 0 }, tA - 0.02);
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
      label3d("space", "<small>Radar satellite</small>Sentinel-1", { lon: p0.lon, lat: p0.lat, alt: 693, dx: 110, dy: -96 }, tN, tCr, { cls: "place nodot", w: 260 });
      const A = V.d3().anchors[V.d3().anchors.length - 1];
      tl.fromTo(A, { lon: p0.lon, lat: p0.lat }, { lon: p1.lon, lat: p1.lat, duration: tCr - tN, ease: "none", immediateRender: false }, tN); }
    const m = scene(c0, tCr, "cut");
    kinPart(m, "space.1", 0, 99, { x: LX, y: 190, w: 760, size: 70, em: ["watch"], out: t2 + 0.3 });
    CRED1(c0 + 0.4, tCr, "Earth: NASA Blue Marble, Black Marble · the satellite: an illustration, not to scale · rain from space against rain gauges: Ramadhan et al. 2022");
    // the clouds: how many ordinary satellite pictures were clear enough to use, month by month, over six of Java's rice regencies
    const CL = D.radar.cloud, KC = 6.0, xs = (i) => -5.5 + i;
    shot(tCr, t4 + 0.1, { tx: 1.2, ty: 1.9, tz: 0, dist: 19.5, az: -18, el: 13, shiftX: 0.2, shiftY: -0.07 }, { fin: 0.6, fout: 0.45 });
    move(tCr, t3 - tCr, { az: -6, dist: 18.2 });
    const wet = (mo) => mo === 12 || mo <= 3, dry = (mo) => mo >= 6 && mo <= 9;
    const CB = addU({ kind: "bars", bars: CL.map(([mo, u]) => ({ x: xs(mo - 1), z: 0, w: 0.72, d: 0.72, h: Math.max(0.05, u * KC), style: wet(mo) ? "rkCoral" : dry(mo) ? "rkBlue" : "rkSteel", grow: 0 })) }, tCr, t3 + 0.1);
    CB.bars.forEach((b, i) => tl.to(b, { grow: 1, duration: 0.7, ease: "power3.out" }, tCr + 0.3 + i * 0.05));
    ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"].forEach((c, i) => lab(c, xs(i), 0, 0.75, tCr + 0.4 + i * 0.03, t3, "lab34 soft", { w: 84, dy: 6 }));
    lab("Ordinary satellite pictures clear enough to use (under " + F("cloud_max") + "% cloud), each month", xs(5.5), 0, 1.5, tCr + 0.3, t3, "lab34 soft", { w: 760, dy: 34 });
    const hiW = Math.max(...CL.filter(([mo]) => wet(mo)).map(([, u]) => u)) * KC, hiD = Math.max(...CL.filter(([mo]) => dry(mo)).map(([, u]) => u)) * KC;
    const cw = lab("<small>December to March</small><b>0%</b>", xs(1), hiW, 0, word("space.2", "only", -0.2), t3, "val", { w: 260, dy: -110 });
    roll(cw.querySelector("b"), F("cloud_wet") * 100, word("space.2", "only", -0.1), 0.8, (v) => Math.round(v) + "%");
    lab("<small>June to September</small>" + Math.round(F("cloud_dry") * 100) + "%", xs(6.5), hiD, 0, word("space.2", "clear", -0.3), t3, "val cy", { w: 260, dy: -110 });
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
    lab("Rice area the study's radar found (lit), against BPS's count (the glass)", rx(1), 0, 1.6, tFd, t4, "lab34 soft", { w: 720, dy: 34 });
    CRED1(t3 + 0.2, t4, "The study's radar test: Copernicus Sentinel-1 (via Microsoft Planetary Computer), " + F("radar_regencies") + " regencies · BPS harvested area · elsewhere in Asia: Nelson et al. 2014");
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

    // the lost satellite, then newer ones: the pass again
    const along2 = pass(tLost, t6 + 0.2, { lon1: 105 });
    { const tN = tLost + 1.0, h = (-12 * Math.PI) / 180, pos = (t) => { const a = along2(t); return { lon: 109 + a * Math.sin(h), lat: -7 + a * Math.cos(h) }; }, p0 = pos(tN), p1 = pos(t5);
      label3d("space", "<small>Sentinel-1B</small>lost " + (F("s1b_text").match(/\d{1,2} [A-Z][a-z]+ \d{4}/) || ["?"])[0] + "; one satellite left", { lon: p0.lon, lat: p0.lat, alt: 693, dx: 110, dy: -96 }, tN, tGr, { cls: "place nodot", w: 340 });
      const A = V.d3().anchors[V.d3().anchors.length - 1];
      tl.fromTo(A, { lon: p0.lon, lat: p0.lat }, { lon: p1.lon, lat: p1.lat, duration: t6 - tN, ease: "none", immediateRender: false }, tN);
      const tNw = word("space.5", "newer", -0.3);
      label3d("space", "<small>Newer satellites</small>Sentinel-1C and 1D (ESA)", { lon: pos(tNw).lon, lat: pos(tNw).lat, alt: 693, dx: 110, dy: -20 }, tNw, t6, { cls: "place nodot", w: 340 });
      const A2 = V.d3().anchors[V.d3().anchors.length - 1];
      tl.fromTo(A2, { lon: pos(tNw).lon, lat: pos(tNw).lat }, { lon: pos(t6).lon, lat: pos(t6).lat, duration: t6 - tNw, ease: "none", immediateRender: false }, tNw); }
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
    shot(c0, tE, { tx: 0.6, ty: 2.4, tz: 0, dist: 15.8, az: -14, el: 6, shiftX: 0.2, shiftY: -0.1 }, { fin: 0.8, fout: 0.45 });
    move(c0, tRg - c0, { az: 4, dist: 14.8 });
    const s0 = DC.trend[0], s1 = DC.trend[1], sl = (s1[1] - s0[1]) / (s1[0] - s0[0]);
    const P = addU({ kind: "scatter", pts: DC.seasons.map((s) => [s[0], s[1]]), xr: [1979, 2027], yr: [-50, 40], w: 7.2, h: 4.6, x: 0.6, y: 0, z: 0, k: 0, line: [sl, s0[1] - sl * s0[0]], lineK: 0, color: 0x9fc4ff, size: 0.08, on: 1 }, c0, tRg + 0.4);
    tl.to(P, { k: 1, duration: 2.4, ease: "none" }, c0 + 0.6);
    tl.to(P, { lineK: 1, duration: 1.4, ease: "power2.inOut" }, tSw);
    const dxr = [1979, 2027], dyr = [-50, 40], DW = 7.2, DH = 4.6, DX = 0.6;
    const XD = (v) => DX + ((v - dxr[0]) / (dxr[1] - dxr[0])) * DW - DW / 2, YD = (v) => ((v - dyr[0]) / (dyr[1] - dyr[0])) * DH;
    [1981, 1990, 2000, 2010, 2025].forEach((y) => lab(String(y), XD(y), 0, 0, c0 + 0.7, tRg, "lab34 soft small", { w: 80, dy: 6 }));
    [-40, 0, 40].forEach((v) => lab(v === 0 ? "usual 0" : (v > 0 ? "+" : "−") + Math.abs(v), DX - DW / 2, YD(v), 0, v > 0 ? t2 - 0.2 : c0 + 0.8, tRg, "lab34 soft small side-r", { w: 120, dx: -132, dy: -16 }));
    lab("days later than usual, El Niño and the Dipole taken out", DX - DW / 2, DH, 0, t2 - 0.1, tRg, "lab34 soft small side", { w: 620, dx: 0, dy: -44 });
    // the trend's 95% range on a ruler of days a decade: earlier to the left, later to the right, no change at zero
    const KD = 0.42, X0 = 0.4, zx = (v) => X0 + v * KD, lo = DC.ci[0], hi = DC.ci[1];
    move(tRg - 0.2, tE - tRg, { tx: 0.2, ty: 1.4, dist: 13.5, az: -8, el: 18 });
    const RB = addU({ kind: "bars", bars: [{ x: zx(lo), y: 0.9, z: 0, h: (hi - lo) * KD, t: 0.5, d: 1.0, style: "rkBlue", grow: 0, axis: "x" },
      { x: zx(DC.nodip.ci[0]), y: 0.15, z: 0, h: (DC.nodip.ci[1] - DC.nodip.ci[0]) * KD, t: 0.32, d: 0.8, style: "rkSteel", grow: 0, axis: "x" },
      { x: zx(0), y: 0, z: 0, w: 0.07, h: 2.2, d: 1.8, style: "rkAmber", grow: 0 }] }, tRg - 0.2, tE);
    tl.to(RB.bars[2], { grow: 1, duration: 0.6 }, tRg);
    tl.to(RB.bars[0], { grow: 1, duration: 1.0, ease: "power2.out" }, tRg + 0.3);
    tl.to(RB.bars[1], { grow: 1, duration: 1.0, ease: "power2.out" }, tLo);
    lab("<small>days a decade</small>no change", zx(0), 2.4, 0, tRg + 0.2, tE, "lab34", { w: 220, dy: -78 });
    lab("later →", zx(0), 2.4, 0, tRg + 0.4, tE, "lab34 soft side", { w: 160, dx: 120, dy: -44 });
    lab("<small>The trend</small>about " + Math.round(Math.abs(DC.value)) + " days a decade earlier", zx(DC.value), 1.4, 0, tRg + 0.8, tWo, "val cy", { w: 420, dx: -380, dy: -240 });
    lab("<small>Its 95% range, from</small>about " + Math.abs(lo).toFixed(1) + " earlier", zx(lo), 1.15, 0.5, tRg + 1.2, tE, "lab34 cy side-r", { w: 240, dx: -252, dy: -30 });
    lab("to almost zero", zx(hi), 1.4, 0.5, tAz, tE, "lab34 cy side-r", { w: 220, dx: -262, dy: -92 });
    lab("<small>With the Indian Ocean left out</small>no trend", zx((DC.nodip.ci[0] + DC.nodip.ci[1]) / 2) + 0.9, 0, 0.4, tLo + 0.6, tE, "lab34 soft", { w: 300, dy: 14 });
    const m = scene(c0, tE, "cut");
    kinPart(m, "decades.1", widx("decades.1", "are"), 99, { x: LX, y: 190, w: 760, size: 64, em: ["later"], out: t2 });
    kinPart(m, "decades.2", 0, 1, { x: LX, y: 190, w: 400, size: 120, em: ["No."], out: tRg });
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
    // each line set big as it is said, its opening words as well (no heading repeating them)
    kinPart(m, "you.2", 0, 99, { x: LX, y: 190, w: 720, size: 50, em: ["buy", "late", "smaller,", "10.5"], out: t3 });
    // you.2: what premium rice costs at the mill now, against a year before, as the prices chapter showed it
    { const tPm = word("you.2", "premium", -0.3), P = D.prices, mA = P.mill[P.mill_prev][0], mB = P.mill[F("mill_date")][0];
      const gy = layer(tPm - 0.2, t3 + 0.1), KPy = 0.024, by = 760, gxy = (i) => 1300 + i * 200;
      svgEl("rect", { x: 700, y: 0, width: 1220, height: 1080, fill: "url(#pp-right)" }, gy);
      say(gy, gxy(0), by - mB * KPy - 150, "Premium rice at the mill, rupiah a kilogram", "rib-lab", "start", tPm + 0.1);
      vb(gy, gxy(0), by, 150, mA * KPy, "steel", tPm + 0.1, 0.7); vb(gy, gxy(1), by, 150, mB * KPy, "warm", tPm + 0.4, 0.8);
      say(gy, gxy(0) + 75, by - mA * KPy - 26, "Rp " + nf(mA), "tick-s", "middle", tPm + 0.6); say(gy, gxy(1) + 75, by - mB * KPy - 26, "Rp " + nf(mB), "tick-s hot", "middle", tPm + 0.9);
      say(gy, gxy(0) + 75, by + 36, monthYear(P.mill_prev), "tick-s", "middle", tPm + 0.3); say(gy, gxy(1) + 75, by + 36, monthYear(F("mill_date")), "tick-s hot", "middle", tPm + 0.6);
      const pv = say(gy, gxy(0.5) + 75, by - mB * KPy - 74, "+0.0%", "big-v hot", "middle", tPm + 0.8);
      roll(pv, F("mill_premium_yoy"), tPm + 0.9, 0.9, (v) => "+" + v.toFixed(1) + "%"); }
    kinPart(m, "you.3", 0, 99, { x: LX, y: 190, w: 720, size: 50, em: ["rain-fed", "official"], out: t4 });
    note(m, "BMKG's outlook: <em>" + F("bmkg_outlook_title") + "</em> (" + longDate(F("bmkg_when_date")) + "), at " + F("bmkg_outlook_site") + ".", LX, 470, 600, word("you.3", "BMKG's", 0.4), t4);
    kinPart(m, "you.4", 0, 99, { x: LX, y: 190, w: 720, size: 50, em: ["cannot", "2027", "abroad."], out: cE + 0.1 });
    CRED1(c0 + 0.4, t3, "Java's rice regencies, lit at the outlook's dates (a research test) · rice at the mill: BPS (" + longDate("2026-10-01") + ") · " + CREDREL);
    CRED1(t3, cE, "Java's rice regencies, lit at the outlook's dates (a research test) · BMKG · " + CREDREL);
    // the close: the question from the start, and its answer
    const mc = scene(k0, k4, "cut");
    kinPart(mc, "close.1", widx("close.1", "will"), 99, { x: LX, y: 200, w: 760, size: 64, em: ["shrink,", "late?"], out: k2 });
    // close.2: the answer; then why this season may not follow it: this El Niño against the last on NOAA's official index, as two
    // columns of light seen low and straight on; then the hopeful fact: Bulog's rice, late September 2023 against early October 2026
    const tTh = word("close.2", "This", -0.3), tHo = word("close.2", "hopeful", -0.6), tTwo = word("close.2", "two", -0.2);
    kinPart(mc, "close.2", 0, widx("close.2", "This"), { x: LX, y: 200, w: 760, size: 76, em: ["later,", "less."], out: tTh });
    kinPart(mc, "close.2", widx("close.2", "This"), widx("close.2", "so"), { x: LX, y: 200, w: 760, size: 64, em: ["stronger,"], out: tHo - 0.1 });
    kinPart(mc, "close.2", widx("close.2", "hopeful") - 1, widx("close.2", "Bulog"), { x: LX, y: 200, w: 760, size: 64, em: ["hopeful"], out: k3 });
    reliefOff(tTh + 0.3);
    shot(tTh, k3 + 0.1, { tx: 1.2, ty: 1.7, tz: 0, dist: 15.5, az: 0, el: 5, shiftX: 0.2, shiftY: -0.04 }, { fin: 0.5, fout: 0.45 });
    const X2 = [-0.2, 2.6], C2 = addU({ kind: "bars", bars: [{ x: X2[0], z: 0, w: 1.3, d: 1.3, h: F("roni_2023") * 1.45, style: "rkSteel", grow: 0, laser: true, zap: 0 },
      { x: X2[1], z: 0, w: 1.3, d: 1.3, h: F("roni_2026") * 1.45, style: "rkAmber", grow: 0, laser: true, zap: 0 }] }, tTh, tHo + 0.5);
    C2.bars.forEach((b, i) => { tl.to(b, { grow: 1, duration: 0.9, ease: "power3.out" }, tTh + 0.3 + i * 0.35); zap3(b, tTh + 0.3 + i * 0.35, 0.9); });
    tl.to(C2.bars, { grow: 0, duration: 0.4, ease: "power2.in" }, tHo);
    ["2023", "2026"].forEach((y, i) => { lab(y, X2[i], 0, 1.1, tTh + 0.5 + i * 0.35, tHo + 0.2, "lab34", { w: 150, dy: 10 });
      lab(sgn(F("roni_" + y), 2), X2[i], F("roni_" + y) * 1.45, 0, tTh + 1.0 + i * 0.35, tHo + 0.2, "val" + (i ? " hot" : ""), { w: 150, dy: -64 }); });
    note(mc, "NOAA's official index, July to September, °C", LX, 380, 500, tTh + 0.5, tHo);
    // the hopeful fact: the rice Bulog held, a block for each 100,000 tonnes
    move(tHo - 0.2, 1.4, { tx: 0.8, ty: 1.0, tz: -1.4, dist: 20.5, el: 28, az: -6, shiftX: 0.14, shiftY: -0.06 });
    const n23 = Math.round(F("bulog_2023") * 10), n26 = Math.round(F("bulog_oct") * 10);
    const WA2 = addU({ kind: "waffle", n: n23, cols: 6, size: 0.56, gap: 0.1, x: -2.3, z: 0, show: 0, style: "rkSteel" }, tHo, k3 + 0.1);
    const WB2 = addU({ kind: "waffle", n: n26, cols: 6, size: 0.56, gap: 0.1, x: 3.7, z: 0, show: 0, style: "rkAmber" }, tHo, k3 + 0.1);
    tl.to(WA2, { show: n23, duration: 0.6, ease: "none" }, tHo + 0.4); tl.to(WB2, { show: n26, duration: 1.2, ease: "none" }, tHo + 0.8);
    lab("<small>Bulog, " + longDate(F("bulog_2023_date")) + "</small>" + F("bulog_2023").toFixed(1) + " million tonnes<em>one block: 100,000 tonnes</em>", -2.3, 0.6, -1.2, tHo + 0.6, k3, "lab34", { w: 340, dy: -150 });
    lab("<small>Bulog, " + longDate(F("bulog_oct_date")) + "</small>about " + F("bulog_oct").toFixed(1) + " million tonnes", 3.7, 0.6, -2.9, tHo + 1.0, k3, "lab34 hot", { w: 340, dy: -130 });
    const s2 = lab("<b>0 times</b><em>the rice in store</em>", 0.45, 0.2, -0.6, tTwo - 0.1, k3, "val hot", { w: 240, dy: -40 });
    roll(s2.querySelector("b"), F("stock_times"), tTwo, 1.0, (v) => v.toFixed(1) + " times");
    // back to Java for close.3
    reliefOn(k3 - 0.3, Object.assign({}, JAVA, { camLon: JAVA.camLon + 1.4, tgtLon: JAVA.tgtLon + 1.2, night: 0.42, lightsK: 0.12 }), { fin: 0.6 });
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
    CRED1(k0 + 0.2, tTh, "The study's outlook (a research test) and record · regency outlines: HDX COD-AB (BPS) · " + CREDREL);
    CRED1(tTh, tHo, "NOAA Climate Prediction Center: the relative Oceanic Niño Index, July to September 2023 and 2026");
    CRED1(tHo, k3, "Bulog's stock: Investortrust (" + longDate(F("bulog_2023_date")) + "); National Food Agency (" + longDate(F("bulog_oct_pub")) + ")");
    CRED1(k3, k4 - 0.1, "The study's outlook (a research test) and record · regency outlines: HDX COD-AB (BPS) · " + CREDREL);
    reliefOff(k4 + 0.6);
    V.nosub("close.4");
    V.endCard(k4, { asof: false, credits: D.credits });
    on(box(V.$("#end"), "asof-end", ASOF, 116, 730, 1700), k4 + 2.0, null, { y: 8 });
  }

  V.finish();
})();
