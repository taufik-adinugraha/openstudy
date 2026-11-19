/* Is your night getting brighter? The night-lights video, third build, on the kit's engine. Every picture is cued to a line of
 * the recorded narration or a word in it (V.at, V.word); every number on screen comes from figures.json (V.F), and the pictures'
 * data from the case's records through visuals.py (V.D). Deterministic only: no clock, no Math.random, no callbacks while
 * seeking. Pictures stay between y 100 and 820; the left margin is x 110; the top right is the brand's.
 * Word rules: "where no light is seen" for the people count (dark from space is not the same as no electricity); brighter is not
 * richer; shares are percentages, shown as 100 things with that many lit; health is a link, not proof.
 */
(function () {
  const V = window.V, S = V.S, tl = V.tl, D = V.D, $ = V.$;
  const { at, end, word, F, nf, scene, layer: layer0, box, T, svgEl, el, on, off, win, fade, pop, grow, draw, callout, image, kinetic, addU, label3d, laserBar, COL, gmod, zap3 } = V;
  const LX = 110, RX = 1810, END = (c) => V.chap(c).end;
  const D3 = V.d3(), U = D3.studio, SP = D3.space, ST = D3.sat, RL = D3.relief;
  const rnd = V.rng(20261106);
  const pc = (x) => Math.round(x * 100);
  const MON = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"];

  // ── grounds and openers: each chapter its own night ──
  V.atmosphere({
    hook: { base: ["#02040B", "#060E20"], a: "#13305E", b: "#3A2410", motes: "star" },
    seen: { base: ["#02060E", "#071428"], a: "#0E4A6A", b: "#14244A", motes: "star" },
    brighter: { base: ["#0A0806", "#161210"], a: "#5A3A12", b: "#2A2448", motes: "dust" },
    dark: { base: ["#030409", "#090C16"], a: "#1A2246", b: "#121A30", motes: "dust" },
    nopeople: { base: ["#0B0605", "#1A0E0A"], a: "#6A2E10", b: "#142A44", motes: "ember" },
    stars: { base: ["#05030E", "#0E0A22"], a: "#3A1E6A", b: "#122A5A", motes: "star" },
    harm: { base: ["#030C0E", "#08181C"], a: "#0E5A52", b: "#2A1E48", motes: "dust" },
    rules: { base: ["#07080D", "#12141E"], a: "#4A3A18", b: "#1A2A48", motes: "dust" },
    nyepi: { base: ["#020306", "#070A12"], a: "#3A2410", b: "#0C1A30", motes: "star" },
    find: { base: ["#02050E", "#081430"], a: "#1A3C78", b: "#2E1A5A", motes: "star" },
    close: { base: ["#02040B", "#060E20"], a: "#5A3A16", b: "#164A72", motes: "star" },
  });
  const OPEN = { seen: "#7FE9FF", brighter: "#FFB547", dark: "#9FB2FF", nopeople: "#FF8A3D", stars: "#C9A6FF", harm: "#5BF0B0", rules: "#FFD27A", nyepi: "#FFB547", find: "#9FE9FF", close: "#4FD8C0" };
  // restyled 7 November 2026, as the fire video: one moving world, not slides. No chapter card: each chapter opens on its own picture
  // (from V.chap(id).start + 0.3) with its question set big over it; no headline strips; numbers as counts; notes quiet; 2D pictures drift
  V.openers(OPEN, { skip: Object.keys(OPEN) });
  // every 2D layer drifts while it is on (scale 1 to 1.035), so no picture is ever quite still
  const layer = (t0, t1, how) => { const g = layer0(t0, t1, how); if (t1 != null && t1 - t0 > 1.5 && how !== "zoom") V.drift(g, t0, t1); return g; };   // (a "zoom" layer scales already)
  // no headline strips: the voice carries the words
  const headline = () => document.createElement("div");
  // a number as a count, not a card: a small kicker (o.pre), the number, what it counts (o.sub)
  const HUE = { hot: "", blue: "blue", steel: "steel", cy: "cy", violet: "violet", good: "good" };
  const hero = (parent, x, y, value, o, t0, t1) => { o = o || {};
    const b = box(parent, "cnt " + (HUE[o.color] == null ? "" : HUE[o.color]), (o.pre ? '<div class="cnt-k">' + o.pre + "</div>" : "") + '<div class="cnt-n">' + value + "</div>" + (o.sub ? '<div class="cnt-c">' + o.sub + "</div>" : ""), x, y, o.w || 760);
    b.style.maxWidth = (o.w || 760) + "px"; on(b, t0, t1, { in: 0.3, y: 10 }); return b; };
  // part of a line set big, each word rising as it is said (words i0 to i1 - 1); those words get no subtitle as well
  const kkey = (s) => s.toLowerCase().replace(/[^a-z0-9]/g, "");
  const kinPart = (parent, id, i0, i1, o) => {
    const b = box(parent, "kin quote " + (o.cls || ""), "", o.x == null ? LX : o.x, o.y == null ? 200 : o.y, o.w || 860); b.style.fontSize = (o.size || 70) + "px";
    const em = new Set((o.em || []).map(kkey)), ws = V.L[id].words.slice(i0, i1);
    ws.forEach((w) => { const sp = el("span", em.has(kkey(w[0])) ? "em" : "", b); sp.textContent = w[0] + " ";
      tl.fromTo(sp, { autoAlpha: 0, y: 26 }, { autoAlpha: 1, y: 0, duration: 0.32, ease: "power3.out" }, w[1] - 0.06); });
    tl.set(b, { autoAlpha: 1 }, ws[0][1] - 0.1);
    if (o.out != null) off(b, o.out, 0.45);
    V.nosubWords(id, i0, i1);
    return b; };
  // a chapter's question and its plain answer, set big one after the other (word ranges of the line)
  const askK = (parent, id, q, a, o) => { o = o || {};
    const W = V.L[id].words, tA = W[a[0]][1];
    kinPart(parent, id, q[0], q[1], { x: o.x, y: o.y, w: o.w, size: o.size || 76, em: o.qem || [], out: tA - 0.2 });
    return kinPart(parent, id, a[0], a[1], { x: o.x, y: o.y, w: o.w, size: o.asize || 76, em: o.aem || [], cls: "ans " + (o.cls || ""), out: o.out }); };
  // In short, over the night map: Indonesia's lights, the camera drifting west to east behind the words
  const shortWorld = (t0, t1) => {
    reliefOn(t0, Object.assign({}, NIGHT, WIDE, { shiftX: 0.22, borders: 0.18, camLon: WIDE.camLon - 2.2 }));
    tl.to(RL, { camLon: WIDE.camLon + 0.6, camAlt: WIDE.camAlt - 1.2, duration: t1 - t0 + 0.4, ease: "sine.inOut" }, t0);
    reliefOff(t1 + 0.05);
    svgEl("rect", { x: 0, y: 0, width: 1160, height: 1080, fill: "url(#g-panel)" }, layer0(t0, t1, "cut")); };

  // ── words on screen ──
  // where a figure comes from, small, at the bottom right of a picture (o.x / o.anchor to move it)
  const src = (t0, t1, text, o) => { o = o || {}; const g = gmod(); tl.fromTo(g, { autoAlpha: 0 }, { autoAlpha: 1, duration: 0.35 }, t0); tl.to(g, { autoAlpha: 0, duration: 0.35 }, t1 - 0.35); T(g, o.x == null ? RX : o.x, o.y || 852, text, "credit-svg", o.anchor || "end"); return g; };
  const tag = (parent, kicker, html, x, y, t0, t1, o) => { o = o || {};
    const b = box(parent, "pic-tag " + (o.cls || ""), (kicker ? "<small>" + kicker + "</small>" : "") + html, x, y, o.w); if (o.right) b.style.textAlign = "right"; on(b, t0, t1, { y: 12 }); return b; };
  // what a number means, in daily terms, under a small kicker
  const means = (parent, html, x, y, t, t1, o) => tag(parent, o && o.kicker != null ? o.kicker : "That means", html, x, y, t, t1, Object.assign({ w: 720, cls: "means" }, o));
  // a word that needs explaining, explained where it is first said
  const gloss = (parent, term, html, x, y, t, t1, o) => tag(parent, term, html, x, y, t, t1, Object.assign({ w: 640, cls: "gloss" }, o));
  // the last word of a section: what it comes to, said and shown word by word, left to rest before the next chapter
  const inShort = (id, o) => { o = o || {};
    const ch = V.L[id].chapter, t0 = at(id, -0.3), t1 = END(ch) + 0.1, m = scene(t0, t1, "cut");
    const b = kinetic(m, id, { x: LX, y: o.y == null ? 250 : o.y, w: o.w || 860, size: o.size || 64, em: o.em || [], cls: "short" });
    b.style.setProperty("--accent", o.accent || OPEN[ch]);
    b.children[1].textContent = "short ";                 // "In short:" stands above the sentence as its kicker
    const first = b.children[2]; first.textContent = first.textContent[0].toUpperCase() + first.textContent.slice(1);
    b.insertBefore(document.createElement("br"), b.children[2]);
    return { t0, t1, m };
  };
  // an svg text that comes in at t (and out at t1)
  const say = (g, x, y, text, cls, anchor, t, t1) => { const e = T(g, x, y, text, cls, anchor); on(e, t, t1, { y: 8, in: 0.35 }); return e; };
  // a dark wash behind words laid over a bright picture: it fades out inside its own area, so it never reads as a box
  const wash = (g, x, y, w, h) => svgEl("rect", { x, y, width: w, height: h, rx: 40, fill: "url(#g-wash)" }, g);
  // an SVG drawn inside an HTML scene, so it sits over a photograph there (a scene's HTML covers the charts layer below it)
  const overlay = (parent) => { const b = box(parent, "ovl photo-ovl", "", 0, 0, 1920); b.style.height = "1080px"; return svgEl("svg", { viewBox: "0 0 1920 1080", width: 1920, height: 1080, class: "ovl-svg" }, b); };

  // ── the search box of the opening, and a question coming back in it with its plain answer ──
  const curly = (s) => s.replace(/'/g, "’");
  const LENS = (stroke) => '<svg viewBox="0 0 24 24" fill="none" stroke="' + stroke + '" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="11" cy="11" r="7"/><path d="M20 20l-3.5-3.5"/></svg>';
  const ask = (parent, q, a, x, y, t, tA, t1, o) => { o = o || {};
    on(box(parent, "ask-q", LENS("#9fdbe8") + "<span>" + curly(q) + "</span>", x, y), t, t1, { y: 10, in: 0.35 });
    return on(box(parent, "ask-a " + (o.cls || "good"), a, x, y + 84, o.w || 1100), tA, t1, { y: 14, in: 0.4 }); };
  const blink = (e, t0, t1) => { for (let t = t0, v = 1; t < t1 - 0.05; t += 0.53, v = 1 - v) tl.set(e, { opacity: v }, t); };
  function searchAsk(parent, ids, o) {
    const k = (o.size || 42) / 42, u = (n) => n * k, tOut = o.out;
    ids.forEach((id) => V.nosub(id));
    const sayIt = (id) => curly(V.L[id].words.map((w) => w[0]).join(" "));
    const b = box(parent, "sask", "", o.x, o.y, o.w);
    b.style.setProperty("--k", k.toFixed(4));
    el("div", "sask-lab", b, "<i></i><span>" + (o.label || "") + "</span>");
    const bar = el("div", "sask-bar", b, LENS("#9fdbe8")), q = el("div", "sask-q", bar);
    const tIn = Math.max(0, at(ids[0]) - 0.7);
    tl.fromTo(b, { autoAlpha: 0, y: u(18) }, { autoAlpha: 1, y: 0, duration: 0.5, ease: "power3.out" }, tIn);
    const chars = [], ws = V.L[ids[0]].words;
    ws.forEach((w, j) => {
      const s = curly(w[0]), d = Math.max(0.12, w[2] - w[1]);
      [...s].forEach((ch, i) => chars.push([ch, w[1] + (d * i) / s.length]));
      if (j < ws.length - 1) chars.push([" ", w[2]]);
    });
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
  // the as-of line: when the video was made, and the span of its data (video.json asof), on the opening and the end card
  const ASOF = "Made " + V.month(D.asof.made) + " · data " + D.asof.data_from + " to " + D.asof.data_to;
  const BM0 = D.pics.bm[0], BM1 = D.pics.bm[1];                         // the years of the two yearly night-light pictures

  // ── gradients and filters the pictures share ──
  const DEFS = $("#fx defs");
  const grad = (id, stops, o) => { o = o || {};
    const g = svgEl(o.radial ? "radialGradient" : "linearGradient", o.radial ? { id } : { id, x1: 0, y1: 0, x2: o.x2 == null ? 0 : o.x2, y2: o.y2 == null ? 1 : o.y2 }, DEFS);
    stops.forEach(([off0, c, a]) => svgEl("stop", { offset: off0, "stop-color": c, "stop-opacity": a == null ? 1 : a }, g)); };
  grad("g-wash", [[0, "#03060C", 0.5], [0.6, "#03060C", 0.32], [1, "#03060C", 0]], { radial: true });
  grad("g-panel", [[0, "#04070E", 0.86], [0.75, "#04070E", 0.72], [1, "#04070E", 0]], { x2: 1, y2: 0 });
  grad("g-panelR", [[0, "#04070E", 0], [0.25, "#04070E", 0.72], [1, "#04070E", 0.86]], { x2: 1, y2: 0 });
  grad("g-lamp", [[0, "#FFF4D6"], [0.4, "#FFD27A"], [1, "#FFB547", 0]], { radial: true });
  grad("g-house", [[0, "#3A4D66"], [1, "#223246"]]);
  grad("g-roof", [[0, "#8A4E36"], [1, "#5A2E20"]]);
  grad("g-moon", [[0, "#F4F1E6"], [1, "#B8B4A6"]], { radial: true });
  grad("g-coin", [[0, "#FFF4C4"], [0.55, "#FFCB4D"], [1, "#B9821A"]], { radial: true });
  grad("g-spec", [[0, "#6A2CC8"], [0.17, "#3A5CFF"], [0.33, "#22C8E8"], [0.5, "#3AD86A"], [0.67, "#F2E23A"], [0.83, "#FF9A2A"], [1, "#E8322A"]], { x2: 1, y2: 0 });
  const poly = (pts) => "M" + pts.map((p) => p[0].toFixed(1) + " " + p[1].toFixed(1)).join("L") + "Z";

  // ── a hundred things, ten to a row, each one percent: a share drawn as the sum it is. One rule for every one of them (the
  //    review panel, 2026-11-06): the share the line counts is bright, in the chapter's colour, filled from the top left; the rest
  //    are dim outlines. People are dots, homes are houses, stars are stars ──
  // kind: "dot" (a person), "house" (a home), "star", "flame", "sq" (a piece of land, a regency, a share of differences), "light"
  // (a lamp seen from above), "moth" (an insect). o.acc: the bright colour; o.accOf(i): a cell's own (a second tone).
  // Returns { cells, light(list, t, step, a), dim(list, t, step), first(k), range(a, b), part(i, f, t) (a cell lit in part) }
  const GLYPH = {
    dot: (g, s) => svgEl("circle", { cx: 0, cy: 0, r: s * 0.3 }, g),
    sq: (g, s) => svgEl("rect", { x: -s * 0.38, y: -s * 0.38, width: s * 0.76, height: s * 0.76, rx: s * 0.1 }, g),
    house: (g, s) => svgEl("path", { d: "M" + -s * 0.36 + " " + s * 0.34 + "V" + -s * 0.04 + "L0 " + -s * 0.38 + "L" + s * 0.36 + " " + -s * 0.04 + "V" + s * 0.34 + "Z" }, g),
    star: (g, s) => { const r = s * 0.42, k = s * 0.11; return svgEl("path", { d: "M0 " + -r + "Q" + k + " " + -k + " " + r + " 0Q" + k + " " + k + " 0 " + r + "Q" + -k + " " + k + " " + -r + " 0Q" + -k + " " + -k + " 0 " + -r + "Z" }, g); },
    flame: (g, s) => svgEl("path", { d: "M0 " + -s * 0.42 + "C" + s * 0.3 + " " + -s * 0.1 + " " + s * 0.32 + " " + s * 0.16 + " 0 " + s * 0.36 + "C" + -s * 0.32 + " " + s * 0.16 + " " + -s * 0.3 + " " + -s * 0.1 + " 0 " + -s * 0.42 + "Z" }, g),
    light: (g, s) => svgEl("circle", { cx: 0, cy: 0, r: s * 0.24 }, g),
    moth: (g, s) => svgEl("path", { d: "M0 " + -s * 0.06 + "C" + -s * 0.2 + " " + -s * 0.42 + " " + -s * 0.46 + " " + -s * 0.3 + " " + -s * 0.38 + " " + -s * 0.02 + "C" + -s * 0.44 + " " + s * 0.22 + " " + -s * 0.2 + " " + s * 0.36 + " 0 " + s * 0.1 +
      "C" + s * 0.2 + " " + s * 0.36 + " " + s * 0.44 + " " + s * 0.22 + " " + s * 0.38 + " " + -s * 0.02 + "C" + s * 0.46 + " " + -s * 0.3 + " " + s * 0.2 + " " + -s * 0.42 + " 0 " + -s * 0.06 + "Z" }, g),
  };
  let partN = 0;
  const hundred = (g, x0, y0, o) => {
    o = o || {}; const n = o.n || 100, cols = o.cols || 10, s = o.step || 44, kind = o.kind || "dot", cells = [];
    for (let i = 0; i < n; i++) {
      const cx = x0 + (i % cols) * s + s / 2, cy = y0 + Math.floor(i / cols) * s + s / 2;
      const c = svgEl("g", { transform: "translate(" + cx.toFixed(1) + " " + cy.toFixed(1) + ")" }, g);
      const kd = o.kindOf ? o.kindOf(i) : kind;
      GLYPH[kd](c, s).setAttribute("class", "u-base " + kd);
      const lit = GLYPH[kd](c, s); lit.setAttribute("class", "u-lit " + kd); lit.style.fill = (o.accOf && o.accOf(i)) || o.acc || "#FFB547"; lit.style.opacity = 0;
      c.lit = lit; c.s = s; cells.push(c);
    }
    if (o.t0 != null) cells.forEach((c, i) => tl.fromTo(c, { autoAlpha: 0, scale: 0.4, transformOrigin: "50% 50%" }, { autoAlpha: 1, scale: 1, duration: 0.25 }, o.t0 + i * (o.st == null ? 0.008 : o.st)));
    const light = (list, t, step, a) => list.forEach((i, j) => tl.to(cells[i].lit, { opacity: a == null ? 1 : a, duration: 0.25 }, t + j * (step || 0)));
    const dim = (list, t, step) => list.forEach((i, j) => tl.to(cells[i].lit, { opacity: 0, duration: 0.3 }, t + j * (step || 0)));
    // a cell lit in part (a fraction f of it, from the left): for a share like 0.5%
    const part = (i, f, t) => { const c = cells[i], id = "u-part" + partN++;
      svgEl("rect", { x: -c.s / 2, y: -c.s / 2, width: c.s * f, height: c.s }, svgEl("clipPath", { id }, c)); c.lit.setAttribute("clip-path", "url(#" + id + ")");
      tl.to(c.lit, { opacity: 1, duration: 0.25 }, t); };
    const range = (a, b) => Array.from({ length: Math.max(0, b - a) }, (_, i) => a + i);
    return { cells, light, dim, part, range, first: (k) => range(0, k), w: cols * s, h: Math.ceil(n / cols) * s };
  };
  // each thing's meaning, under the grid
  const key1 = (g, x, y, text, t, t1, cls) => say(g, x, y, text, "u-key " + (cls || ""), "start", t, t1);

  // ── bars as solid blocks lit from the upper left: the front face is the figure, true to the scale ──
  const FACE = { amber: ["#FFD998", "#FFB547", "#C47C1C", "#FFE8BF", "#99601A"], cy: ["#8AE6F6", "#35C6E0", "#1A7F99", "#BDF2FB", "#12677D"], blue: ["#B8CCFF", "#7F9CFF", "#4A63C8", "#D4E0FF", "#3A4FA0"],
    steel: ["#C8D3E0", "#8FA0B4", "#566577", "#E2E9F1", "#465465"], violet: ["#DCC8FF", "#B48CFF", "#7A52C8", "#EADDFF", "#5E3EA0"], coral: ["#FFAB9C", "#F26D5B", "#AD3D2C", "#FFCABF", "#8E3020"],
    good: ["#9FF5D2", "#5BF0B0", "#2A9A6E", "#C7F9E3", "#1F8A62"] };
  { const fl = svgEl("filter", { id: "f-floor", x: "-5%", y: "-100%", width: "110%", height: "300%" }, DEFS); svgEl("feGaussianBlur", { stdDeviation: 7 }, fl); }
  Object.keys(FACE).forEach((k) => { const lg = svgEl("linearGradient", { id: "face-" + k, x1: 0, x2: 0, y1: 0, y2: 1 }, DEFS); [0, 1, 2].forEach((i) => svgEl("stop", { offset: i * 50 + "%", "stop-color": FACE[k][i] }, lg)); });
  const block = (g, x, y, w, h, cls, o) => { o = o || {};
    const Dp = o.depth == null ? Math.max(6, Math.min(16, Math.round(h * 0.26))) : o.depth, tone = FACE[cls], b = svgEl("g", { class: "block " + cls }, g);
    if (tone) svgEl("rect", { x: x + 4, y: y + h - 3, width: w + Dp, height: Math.min(22, Math.max(8, h * 0.3)), rx: 4, class: "b-floor", filter: "url(#f-floor)" }, b);
    const top = svgEl("path", { d: "M" + x + " " + y + "L" + (x + Dp) + " " + (y - Dp) + "H" + (x + w + Dp) + "L" + (x + w) + " " + y + "Z", class: "b-top" }, b);
    const side = svgEl("path", { d: "M" + (x + w) + " " + y + "L" + (x + w + Dp) + " " + (y - Dp) + "V" + (y + h - Dp) + "L" + (x + w) + " " + (y + h) + "Z", class: "b-side" }, b);
    const front = svgEl("rect", { x, y, width: w, height: h, class: "b-front" }, b);
    if (tone) { front.setAttribute("fill", "url(#face-" + cls + ")"); top.setAttribute("fill", tone[3]); side.setAttribute("fill", tone[4]); svgEl("rect", { x, y, width: w, height: Math.max(1.5, h * 0.03), class: "b-edge" }, b); }
    return b; };
  // a horizontal bar shot out like a laser (o.plain: it just grows); a vertical one rises from its base
  const hb = (g, x0, y, w, h, cls, t, d, o) => { o = o || {}; w = Math.max(2, w); const r = block(g, x0, y, w, h, cls, o);
    if (o.plain) grow(r, x0, y + h / 2, t, d || 0.9); else laserBar(r, x0, y, w, h, t, d || 0.9, { sparks: o.sparks }); return r; };
  const vb = (g, x, base, w, h, cls, t, d, o) => { const r = block(g, x, base - h, w, h, cls, o); grow(r, x, base, t, d || 0.9, "y"); return r; };
  // a share against the whole: a track (100%) and a fill to the value, with the value at its end
  const share = (g, x, y, w, v, cls, t, o) => { o = o || {}; const h = o.h || 34;
    on(block(g, x, y, w, h, "track", { depth: 6 }), t - 0.3, null, { in: 0.3 });
    const r = hb(g, x, y, Math.max(3, w * v), h, cls, t, o.d || 0.9, { depth: 6, plain: o.plain, sparks: 3 });
    if (o.text) say(g, x + Math.max(3, w * v) + 18, y + h * 0.78, o.text, "sh-val " + cls, "start", t + 0.6);
    if (o.label) say(g, x, y - 14, o.label, "sh-lab", "start", t - 0.3);
    return r; };

  // ── the 3D worlds ──
  // Indonesia in relief, at night: the ground dark, NASA's Black Marble lights on, the borders faint
  const NIGHT = { night: 0.92, lightsK: 1, sweepLon: 200, dim: 0, glow: 0, lift: 0, exag: 14, borders: 0.2, hotK: 0, hotLift: 0, litK: 0, lowK: 0, fog: 0.007, lightsMix: 1 };
  const WIDE = { camLon: 118.25, camLat: -22, camAlt: 17, tgtLon: 118.25, tgtLat: -2.4, tgtAlt: 0, fov: 36, shiftX: 0, shiftY: 0.07 };
  const JAVA = ["31", "32", "33", "34", "35", "36"];
  const REGMAP = { vb: D.map.vb, list: D.regs.map((r) => ({ code: r.id, d: r.d })) };
  ST.moon = 0; U.night = 0; U.water = 0; SP.land = 1.7;                                // (numbers the stage reads that the kit's defaults leave out)
  Object.assign(RL, { lightsMix: 1, map: D.map, hot: [], rings: [], arcs: [], columns: [], markers: [],
    overlay: { a: "t-sky-2025", b: "t-sky-2025", box: D.sky.maps.box, k: 0, wipe: 0, dark: 0.6, rep: 0 },
    heat: { map: REGMAP, fill: {}, order: [], n: 0, k: 0, mode: 1, key: "" } });
  const rest = (o) => Object.assign({ hot: [], hotK: 0 }, o);
  const reliefOn = (t0, cfg) => { tl.set(RL, rest(cfg), Math.max(0, t0 - 0.05)); tl.fromTo(RL, { on: 0 }, { on: 1, duration: 0.7, ease: "sine.out", immediateRender: false }, t0); };
  const reliefOff = (t) => tl.to(RL, { on: 0, duration: 0.5, ease: "sine.in" }, t - 0.5);
  const heatSet = (t, fill, order, key, o) => tl.set(RL.heat, Object.assign({ fill, order, key, n: order.length, k: 0, mode: 1 }, o || {}), t);
  // a label pinned to a place on the relief (a dot there, the words beside it)
  const place = (html, lon, lat, t0, t1, o) => { o = o || {}; const w = o.w || 320;
    return label3d("relief", html, { lon, lat, alt: o.alt == null ? 0.1 : o.alt, dx: o.left ? -w - 22 : o.dx == null ? 22 : o.dx, dy: o.dy == null ? -20 : o.dy }, t0, t1, { cls: "place side" + (o.left ? " left" : "") + (o.cls ? " " + o.cls : ""), w }); };
  // a studio shot: the camera fitted before it fades in, drifting from cam0 to cam1, out at t1
  const shot = (t0, t1, cam0, cam1, o) => { o = o || {};
    const fi = o.fin == null ? 0.7 : o.fin, fo = o.fout == null ? 0.6 : o.fout;
    tl.set(U, Object.assign({ tx: 0, ty: 1, tz: 0, dist: 20, az: 0, el: 16, fov: 30, shiftX: 0, shiftY: 0, night: 0, water: 0 }, cam0), Math.max(0, t0 - 0.02));
    tl.fromTo(U, { on: 0 }, { on: 1, duration: fi, ease: "sine.out", immediateRender: false }, t0);
    if (cam1) tl.to(U, Object.assign({}, cam1, { duration: Math.max(0.5, t1 - t0 - fo), ease: "sine.inOut" }), t0);
    tl.to(U, { on: 0, duration: fo, ease: "sine.in" }, t1 - fo);
  };
  // a label on a point in the studio (its box w wide, centred on the point unless dx says otherwise)
  const lab = (html, x, y, z, t0, t1, cls, o) => { o = o || {}; const w = o.w || 300;
    return label3d("studio", html, { x, y, z, dx: o.dx == null ? -w / 2 : o.dx, dy: o.dy == null ? -96 : o.dy }, t0, t1, { cls: cls || "", w }); };
  // a leader line inside a 3D label, from the point it is kept on to the label's words (its box sits dx, dy from the point)
  const lead = (dx, dy, w) => '<svg class="ldr" width="1" height="1"><line x1="' + -dx + '" y1="' + -dy + '" x2="' + (dx < 0 ? (w || 0) + 8 : -8) + '" y2="18"/><circle cx="' + -dx + '" cy="' + -dy + '" r="5"/></svg>';
  const tick = (items, t0, t1) => tl.fromTo(items, { t: 0 }, { t: t1 - t0, duration: t1 - t0, ease: "none", immediateRender: false }, t0);
  // the space world: the real Earth, Indonesia on the night side
  const spaceOn = (t0, cfg) => { tl.set(SP, Object.assign({ rot: 0, chase: 0, lookR: 0, shiftX: 0, shiftY: 0, fov: 30, sunLat: 4, clouds: 0.3, cloudShift: 0, land: 1.7 }, cfg), Math.max(0, t0 - 0.05));
    tl.fromTo(SP, { on: 0 }, { on: 1, duration: 0.9, ease: "sine.out", immediateRender: false }, t0); };
  const spaceOff = (t) => tl.to(SP, { on: 0, duration: 0.6, ease: "sine.in" }, t - 0.6);

  // the Nyepi pictures keep the page's grey (land with no clear view that night): a key wherever they show
  const cloudKey = (parent, t0, t1) => on(box(parent, "key-k cloud-key", '<span><i class="kd cloud"></i>grey: cloud, no clear view that night</span>', 1290, 772, 520), t0, t1, { y: 8 });
  // ── maps ──
  // a small map of Indonesia with a dot on the place a close view shows, so a viewer knows where they are
  const locator = (parent, lon, lat, label, t0, t1, x, y) => {
    const [W0, S0, E0, N0] = [95, -11.5, 141.5, 6.5], vbx = D.map.vb, px = ((lon - W0) / (E0 - W0)) * vbx[2], py = ((N0 - lat) / (N0 - S0)) * vbx[3];
    const svg = '<svg viewBox="0 0 ' + vbx[2] + " " + vbx[3] + '">' + D.map.provinces.map((p) => '<path d="' + p.d + '"/>').join("") +
      '<circle class="lc-ring" cx="' + px.toFixed(1) + '" cy="' + py.toFixed(1) + '" r="44"/><circle class="lc-dot" cx="' + px.toFixed(1) + '" cy="' + py.toFixed(1) + '" r="17"/></svg>';
    const b = box(parent, "locator", svg + "<span>" + label + "</span>", x == null ? 1490 : x, y == null ? 600 : y, 320);
    on(b, t0, t1, { y: 8 }); return b;
  };
  // the sky maps' key: the map's seven colours in three levels, all in one unit (the glow towns add, as a percentage of the
  // natural sky's own): under 8% not yet counted as polluted; 8% to about 400% polluted; over that, the Milky Way is gone
  const skyKey = (parent, x, y, w) => {
    const C = D.sky.maps.colours, lo = pc(F("level_polluted")), hi = Math.round(F("level_mw")) * 100;
    const sw = (cs) => '<i style="background:linear-gradient(90deg,' + cs.join(",") + ')"></i>';
    const rows = [[C.slice(0, 2), "under " + lo + "%", "natural, or not yet counted as polluted"], [C.slice(2, 5), lo + "% to about " + hi + "%", "polluted"],
      [C.slice(5), "over about " + hi + "%", "the Milky Way can no longer be seen"]].map(([cs, rg, nm]) => "<span>" + sw(cs) + "<b>" + rg + "</b>" + nm + "</span>");
    return box(parent, "skykey", "<em>Glow added by towns, as a share of the natural sky's own</em>" + rows.join(""), x, y, w || 640);
  };

  // ═════════════ 1 · the question ═════════════
  const NIGHTSUN = (lon) => lon + 160;                                   // the sun on the far side, a little to the east: night over that
                                                                         // longitude, the air at the eastern edge catching its light (a thin rim)
  {
    // the real Earth at night turning to Indonesia, its lights like embers; the questions people ask, typed into a search box
    const tGo = at("hook.5", -0.3), t1 = at("hook.6", -0.3);
    spaceOn(0.0, { shiftX: 0.24, fov: 30, sunLat: 4, clouds: 0.38, lookLon: 118, lookLat: -2, camLat: 4, camDist: 4.4 });
    tl.fromTo(SP, { camLon: 150, camLat: 6, camDist: 4.4, sunLon: NIGHTSUN(150), cloudShift: 0 }, { camLon: 118, camLat: -2, camDist: 3.2, sunLon: NIGHTSUN(118), cloudShift: 0.01, duration: tGo, ease: "sine.inOut", immediateRender: false }, 0);
    tl.to(SP, { camLon: 112, camDist: 2.9, cloudShift: 0.016, duration: t1 - tGo, ease: "sine.inOut" }, tGo);
    spaceOff(t1 + 0.2);
    T(layer0(0, tGo, "cut"), LX, 870, ASOF + " · Earth at night: NASA Blue Marble and Black Marble", "credit-svg");     // (above the subtitles)
    const mQ = scene(0, tGo + 0.1);
    searchAsk(mQ, ["hook.1", "hook.2", "hook.3", "hook.4"], { x: LX, y: 170, w: 1180, size: 38, label: "What people ask", out: tGo });
    gloss(mQ, "Milky Way", "Bima Sakti, in Indonesian", 1380, 640, word("hook.3", "Milky", 0.2), tGo - 0.3, { w: 420 });
    // the premise, over the turning globe
    const m = scene(tGo, t1);
    kinetic(m, "hook.5", { x: LX, y: 230, w: 800, size: 62, em: ["light", "space"], out: t1 - 0.05 });
    src(tGo, t1, "Earth at night: NASA Black Marble · NASA Blue Marble");
  }
  {
    // teaser 1, electricity: a hundred people, each 1% of Indonesians; the 17 who live where the satellite sees no light, bright
    const t0 = at("hook.6", -0.3), t1 = at("hook.7", -0.3), g = layer(t0, t1), m = scene(t0, t1);
    kinetic(m, "hook.6", { x: LX, y: 210, w: 780, size: 52, cls: "tease-k", em: ["17", "percent", "no", "light", "Not", "always."], out: t1 - 0.05 });
    const n = pc(F("dark_share")), H = hundred(g, 1150, 196, { kind: "dot", step: 54, acc: OPEN.dark, t0: t0 + 0.2, st: 0.006 });
    H.light(H.first(n), word("hook.6", "sees", -0.2), 0.05);
    key1(g, 1150, 760, "Each dot: 1% of Indonesians", t0 + 0.6);
    key1(g, 1150, 798, n + " where the satellite sees no light", word("hook.6", "sees", 0.6), null, "blue");
    const q = T(g, 1775, 360, "?", "qmark-s", "middle"); on(q, word("hook.6", "Not", -0.1), null, { in: 0.35 });
    src(t0, t1, "People where no light is seen: the study's count, from NASA Black Marble and BPS");
  }
  {
    // teaser 2, money: Java at night, the yearly picture of 2018 turning into 2025's; money, with a question mark
    const t0 = at("hook.7", -0.3), t1 = at("hook.8", -0.3), tB = word("hook.7", "brighter", -0.2), tM = word("hook.7", "money", -0.2);
    reliefOn(t0, Object.assign({}, NIGHT, { lightsMix: 0, lightsK: 0.45, exag: 6, camLon: 108.2, camLat: -12.6, camAlt: 5.6, tgtLon: 110.6, tgtLat: -6.9, tgtAlt: 0, fov: 36, shiftX: 0.2, shiftY: 0.04, borders: 0.15 }));
    tl.to(RL, { lightsMix: 1, duration: 2.4, ease: "power1.inOut" }, tB);
    tl.to(RL, { camLon: 109.4, camAlt: 5.0, duration: t1 - t0, ease: "sine.inOut" }, t0);
    reliefOff(t1 + 0.2);
    const m = scene(t0, t1), g = layer(t0, t1);
    kinetic(m, "hook.7", { x: LX, y: 230, w: 720, size: 56, cls: "tease-k", em: ["brighter", "money"], out: t1 - 0.05 });
    const yA = box(m, "datebox", "<small>Java at night, the yearly picture</small>" + BM0, 1290, 130), yB = box(m, "datebox", "<small>Java at night, the yearly picture</small>" + BM1, 1290, 130);
    gsap.set([yA, yB], { autoAlpha: 0 }); tl.set(yA, { autoAlpha: 1 }, t0 + 0.4); tl.set(yA, { autoAlpha: 0 }, tB + 1.2); tl.set(yB, { autoAlpha: 1 }, tB + 1.2);
    const c = svgEl("g", { transform: "translate(1560 330)" }, g);
    svgEl("circle", { cx: 0, cy: 0, r: 58, class: "coin-big" }, c); T(c, 0, 18, "Rp", "coin-t", "middle");
    T(c, 98, 34, "?", "qmark-s", "middle");
    pop(c, tM, { from: 0.4 });
    src(t0, t1, "NASA Black Marble, yearly pictures " + BM0 + " and " + BM1 + " · relief: ETOPO 2022");
  }
  {
    // teaser 3, the Milky Way: the sky over Mount Rinjani, and the same sky under the glow of distant towns
    const t0 = at("hook.8", -0.3), t1 = at("hook.9", -0.3), tF = word("hook.8", "fading", -0.3), LV = D.sky.levels;
    const m = scene(t0, t1, "push");
    kinetic(m, "hook.8", { x: LX, y: 190, w: 760, size: 50, cls: "tease-k", em: ["Milky", "Way", "long", "trip,"], out: t1 - 0.05 });
    const fr = box(m, "photo skyphoto", "", 960, 160, 850); fr.style.height = "564px";
    on(fr, t0 + 0.2, null, { in: 0.6 });
    [LV[0], LV[4]].forEach((lv, i) => { const im = el("img", "", fr); im.src = lv.src; if (i) { gsap.set(im, { opacity: 0 }); tl.to(im, { opacity: 1, duration: 3.2, ease: "power1.inOut" }, tF); } });
    tl.fromTo(fr.querySelectorAll("img"), { scale: 1.02 }, { scale: 1.1, duration: t1 - t0, ease: "none" }, t0);
    tag(m, "", "<em>The sky over Mount Rinjani, Lombok</em>", 960, 740, t0 + 0.4, null, { w: 850 });
    src(t0, t1, D.sky.credit);
  }
  {
    // teaser 4, Nyepi: Bali at night between its neighbours, as on any night; what it does on Nyepi is held back
    const t0 = at("hook.9", -0.3), t1 = at("hook.10", -0.3), NY = D.nyepi;
    reliefOn(t0, Object.assign({}, NIGHT, { night: 0.9, lightsK: 0, exag: 6, camLon: 114.6, camLat: -11.0, camAlt: 2.0, tgtLon: 115.3, tgtLat: -8.4, tgtAlt: 0, fov: 34, shiftX: 0.24, shiftY: 0.04, borders: 0.12 }));
    tl.set(RL.overlay, { a: "t-nyepi-before", b: "t-nyepi-before", box: NY.box, k: 1, wipe: 0, dark: 0, rep: 1 }, t0 - 0.05);
    tl.to(RL, { camLon: 114.7, camLat: -10.9, camAlt: 1.9, duration: t1 - t0, ease: "sine.inOut" }, t0);
    tl.set(RL.overlay, { k: 0 }, t1 + 0.25);
    reliefOff(t1 + 0.2);
    const m = scene(t0, t1);
    kinetic(m, "hook.9", { x: LX, y: 230, w: 700, size: 54, cls: "tease-k", em: ["Nyepi,", "silence,", "something"], out: t1 - 0.05 });
    place("<small>Bali</small>an ordinary night", 115.15, -8.4, word("hook.9", "Bali's", 0), t1, { w: 260 });
    gloss(m, "Nyepi", "Bali's Hindu day of silence", LX, 640, word("hook.9", "day", 0.2), null, { w: 640 });
    cloudKey(m, t0 + 0.8, t1 - 0.05);
    src(t0, t1, "Bali at night: NASA Black Marble, daily, " + NY.year + " · relief: ETOPO 2022");
  }
  {
    // the promise: each question will get a plain answer, and the reason
    const t0 = at("hook.10", -0.3), t1 = END("hook") + 0.1;
    spaceOn(t0, { camLon: 124, camLat: -1, camDist: 3.1, lookLon: 118, lookLat: -2, sunLon: NIGHTSUN(118), shiftX: 0.26, clouds: 0.38 });
    tl.to(SP, { camLon: 116, cloudShift: 0.006, duration: t1 - t0, ease: "sine.inOut" }, t0);
    spaceOff(t1 + 0.4);
    const m = scene(t0, null, "cut"), Q = ["Does everyone in Indonesia have electricity?", "Is Indonesia getting brighter because people are getting richer?", "Where can I still see the Milky Way?", "What does Bali look like from space on Nyepi?"];
    // the questions come back in the opening's search box, each lit in turn as the voice promises an answer for each
    svgEl("rect", { x: 0, y: 0, width: 1240, height: 1080, fill: "url(#g-panel)" }, layer0(t0, t1 + 0.3, "cut"));
    const k = 34 / 42, b = box(m, "sask", "", LX, 220, 940), tE = word("hook.10", "each", -0.2); b.style.setProperty("--k", k.toFixed(4));
    el("div", "sask-lab", b, "<i></i><span>What people ask</span>");
    const bar = el("div", "sask-bar", b, LENS("#9fdbe8")), caret = el("i", "sask-caret", el("div", "sask-q", bar)); blink(caret, t0, t1);
    const pnl = el("div", "sask-panel", b), hl = el("div", "sask-hl", pnl), RH = 102 * k, PAD = 15 * k;
    gsap.set(pnl, { height: 3 * k + 2 * PAD + Q.length * RH });
    tl.fromTo(pnl, { autoAlpha: 0, y: -10 * k }, { autoAlpha: 1, y: 0, duration: 0.35, ease: "power2.out" }, t0 + 0.25);
    Q.forEach((q, i) => { const r = el("div", "sask-row", pnl, LENS("#7d93a8") + "<span></span>"); r.lastChild.textContent = curly(q); r.style.top = (PAD + i * RH).toFixed(2) + "px";
      tl.fromTo(r, { autoAlpha: 0, y: -14 * k }, { autoAlpha: 1, y: 0, duration: 0.4, ease: "power2.out" }, at("hook.10") + i * 0.3); });
    tl.fromTo(b, { autoAlpha: 0, y: 18 }, { autoAlpha: 1, y: 0, duration: 0.5, ease: "power3.out" }, t0 + 0.1);
    tl.fromTo(hl, { autoAlpha: 0 }, { autoAlpha: 1, duration: 0.25 }, tE);
    [1, 2, 3].forEach((i) => tl.to(hl, { y: i * RH, duration: 0.3, ease: "power2.inOut" }, tE + i * 0.45));
    tl.to(b, { autoAlpha: 0, y: -24, duration: 0.45, ease: "power2.in" }, t1 - 0.1);
  }

  // ═════════════ 2 · seen from space ═════════════
  // a hundred sparks of light on a grid of the land (pieces STP wide from X0, Y0): nJ of them on Java's first jl pieces, the rest
  // one each on other pieces; [x, y, on Java], in the order they fall
  const sparkDrops = (X0, Y0, STP, jl, nJ) => {
    const jw = Math.floor(jl), jf = jl - jw, slots = [], rnJ = V.rng(77);
    for (let p = 0; p <= jw; p++) for (let k = 0; k < 9; k++) { const fx = (k % 3) + 0.5, fy = Math.floor(k / 3) + 0.5, sw = (p < jw ? 1 : jf) * (STP - 6);
      const x = X0 + p * STP + 3 + (fx / 3) * sw, y = Y0 + 3 + (fy / 3) * (STP - 6); if (p === jw && fx / 3 > 1) continue; slots.push([x, y]); }
    const others = []; for (let i = jw + 1; i < 100; i++) others.push(i);
    for (let i = others.length - 1; i > 0; i--) { const j = Math.floor(rnJ() * (i + 1)); [others[i], others[j]] = [others[j], others[i]]; }
    const drops = [];
    for (let i = 0; i < nJ; i++) drops.push([slots[i][0], slots[i][1], 1]);
    for (let i = 0; i < 100 - nJ; i++) { const p = others[i]; drops.push([X0 + (p % 10) * STP + STP / 2, Y0 + Math.floor(p / 10) * STP + STP / 2, 0]); }
    for (let i = drops.length - 1; i > 0; i--) { const j = Math.floor(rnJ() * (i + 1)); [drops[i], drops[j]] = [drops[j], drops[i]]; }
    return drops;
  };
  {
    // a satellite passes over Indonesia at half past one at night, its strip of view sweeping the islands: the camera rides beside
    // it (lit softly, as by the moon), then rises until the strip it has read lies across Java
    const tP0 = at("seen.1", -1.8), tP1 = at("seen.2", -0.3), dP = tP1 - tP0, tOn = tP0 + 1.6;
    const TRK = { lon0: 111.5, lat0: -4.4, heading: 192, alt: 828 };
    tl.set(ST, Object.assign({ size: 0.0056, swathKm: 3000, veil: 0, paint: 0, from: -90, frame: 0, moon: 1 }, TRK), tP0 - 0.02);
    tl.set(ST, { on: 1 }, tP0);
    tl.fromTo(ST, { along: -9 }, { along: 8, duration: dP + 0.6, ease: "none", immediateRender: false }, tP0);
    tl.fromTo(ST, { beam: 0 }, { beam: 1, duration: 0.5, ease: "power1.out", immediateRender: false }, tOn);
    spaceOn(tP0, { camLon: 112, camLat: -14, camDist: 2.2, lookLon: 112, lookLat: -4, sunLon: NIGHTSUN(112), shiftX: 0.3, fov: 34, clouds: 0.3, cDist: 0.07, cAz: -140, cEl: 26, lF: 0, lU: 0.002, lS: 0.004 });
    // its trail: points of light left along the track as it passes, fading behind it (each placed where the satellite is when
    // it shows: along runs from -9 to 8 degrees, evenly, over the pass)
    { const RAD = Math.PI / 180, la0 = TRK.lat0 * RAD, lo0 = TRK.lon0 * RAD, hd = TRK.heading * RAD, dur = dP + 0.6;
      for (let a = -8.6; a <= 7.9; a += 0.16) {
        const d = a * RAD, la = Math.asin(Math.sin(la0) * Math.cos(d) + Math.cos(la0) * Math.sin(d) * Math.cos(hd));
        const lo = lo0 + Math.atan2(Math.sin(hd) * Math.sin(d) * Math.cos(la0), Math.cos(d) - Math.sin(la0) * Math.sin(la));
        const tp = tP0 + ((a + 9) / 17) * dur;
        // a point needs room to fade in (0.35 s) before its fade-out starts (0.4 s before tP1): one placed later than that
        // fades in after its fade-out has already run, and stays on screen for the rest of the video
        if (tp < tOn || tp > tP1 - 0.85) continue;
        label3d("space", "", { lon: lo / RAD, lat: la / RAD, alt: TRK.alt, dx: -5, dy: -5 }, tp + 0.05, Math.min(tP1, tp + 1.6), { cls: "sat-label trail", w: 10 });
      } }
    tl.fromTo(SP, { chase: 0 }, { chase: 1, duration: 2.6, ease: "power2.inOut", immediateRender: false }, tP0);
    tl.to(SP, { fov: 40, clouds: 0.22, duration: 2.6, ease: "power2.inOut" }, tP0);
    tl.to(SP, { cAz: -112, cEl: 22, duration: dP * 0.6, ease: "sine.inOut" }, tP0 + 1.0);
    tl.set(SP, { camLon: 110.5, camLat: -15.5, camDist: 1.5, lookLon: 112, lookLat: -3.5, lookR: 0.9 }, tP0 + 2.7);
    tl.to(SP, { chase: 0, fov: 38, shiftX: 0.3, duration: dP * 0.38, ease: "sine.inOut" }, tP0 + dP * 0.62);
    tl.to(ST, { beam: 0.6, duration: dP * 0.38, ease: "sine.inOut" }, tP0 + dP * 0.62);
    spaceOff(tP1 + 0.1);
    tl.set(ST, { on: 0, beam: 0 }, tP1 + 0.3);
    const m = scene(at("seen.1", -0.2), tP1);
    askK(m, "seen.1", [0, 7], [7, 9], { y: 150, w: 900, size: 64, asize: 70, qem: ["see"], cls: "cy" });
    const clk = box(m, "clock-k", "<small>They pass at about</small>" + F("pass_time") + "<span>at night</span>", LX, 380, 560);
    on(clk, word("seen.1", "half", -0.3), null, { x: -24, in: 0.45 });
    src(tP0, tP1, "Earth at night: NASA Blue Marble and Black Marble · the satellite: Suomi NPP and NOAA-20 carry the night-light instrument (VIIRS)");
  }
  {
    // the night's pictures cleaned of moonlight and cloud: the moon and the cloud drift off, and the lights come up, west to east
    const t0 = at("seen.2", -0.3), t1 = word("seen.3", "It", -0.2), tC = word("seen.2", "cleans", -0.1), tM = word("seen.2", "maps", -0.6);
    reliefOn(t0, Object.assign({}, NIGHT, WIDE, { sweepLon: 94, lightsK: 1 }));
    tl.to(RL, { sweepLon: 142, duration: 3.0, ease: "power1.inOut" }, tM);
    const g = layer(t0, tM + 1.2, "cut");
    const moon = svgEl("circle", { cx: 1560, cy: 230, r: 64, fill: "url(#g-moon)", class: "moon2d" }, g);
    const glowM = svgEl("circle", { cx: 1560, cy: 230, r: 220, class: "moonglow" }, g);
    const clouds = [[520, 360, 320, 90], [880, 470, 380, 110], [1240, 380, 300, 80], [1460, 520, 360, 100], [700, 560, 300, 70]].map(([x, y, rx, ry]) => svgEl("ellipse", { cx: x, cy: y, rx, ry, class: "cloud2d" }, g));
    tl.fromTo([moon, glowM], { opacity: 0.95 }, { opacity: 0, duration: 1.2, ease: "power1.in" }, tC + 0.4);
    clouds.forEach((c, i) => tl.fromTo(c, { opacity: 0.55, x: 0 }, { opacity: 0, x: 140 + i * 30, duration: 1.6, ease: "power1.in" }, tC + 0.7 + i * 0.12));
    const m = scene(t0, word("seen.3", "Java", -0.2));
    tag(m, "", "Moonlight and cloud, taken out", LX, 140, tC, null, { w: 640 });
    tag(m, "Black Marble", "NASA's maps of the lights at night", LX, 250, word("seen.2", "Black", -0.2), null, { w: 640, cls: "amber" });
    src(t0, word("seen.3", "Java", -0.2), "NASA Black Marble (Román et al. 2018), " + BM1 + " · relief: ETOPO 2022");
    // Java glows end to end
    const tJ = word("seen.3", "Java", -0.4);
    tl.to(RL, { camLon: 110.2, camLat: -14.5, camAlt: 6.0, tgtLon: 110.2, tgtLat: -6.9, tgtAlt: 0.2, shiftX: 0.18, shiftY: 0.08, duration: 2.4, ease: "sine.inOut" }, tJ);
    tl.set(RL, { hot: JAVA }, tJ);
    tl.to(RL, { hotK: 0.12, borders: 0.5, duration: 0.8 }, word("seen.3", "glows", -0.2));
    reliefOff(t1 + 0.3);
    place("Java", 110.0, -7.35, word("seen.3", "glows", -0.1), t1, { w: 320, cls: "bigname" });
    src(tJ, t1, "NASA Black Marble (Román et al. 2018), " + BM1 + " · relief: ETOPO 2022");
  }
  {
    // the sum, built in steps: the land cut into a hundred equal pieces, Java about 7 of them (the outlines' own areas); then a
    // hundred sparks of light fall where the light is: about 60 on Java's pieces, the rest on the other 93
    const t0 = word("seen.3", "It", -0.2), t1 = at("seen.5", -0.3), tS = word("seen.4", "about", -0.1), tE = word("seen.4", "That", -0.2), tR = word("seen.4", "nine", -0.4);
    const g = layer(t0, t1, "zoom"), m = scene(t0, t1, "zoom");
    const X0 = 1040, Y0 = 170, STP = 56, jl = F("java_land") * 100, jw = Math.floor(jl), jf = jl - jw, nJ = pc(F("java_light_land")), jr = Math.round(jl);
    tag(m, "", "Indonesia's land, cut into 100 equal pieces", X0, 108, t0 + 0.1, null, { w: 640, cls: "small-tag" });
    for (let i = 0; i < 100; i++) {
      const x = X0 + (i % 10) * STP, y = Y0 + Math.floor(i / 10) * STP, c = svgEl("rect", { x: x + 3, y: y + 3, width: STP - 6, height: STP - 6, rx: 6, class: "piece" }, g);
      tl.fromTo(c, { autoAlpha: 0, scale: 0.5, transformOrigin: "50% 50%" }, { autoAlpha: 1, scale: 1, duration: 0.25 }, t0 + 0.2 + i * 0.006);
    }
    // Java's pieces: the first seven and half of the eighth
    for (let i = 0; i <= jw; i++) {
      const part = i < jw ? 1 : jf; if (part <= 0) continue;
      const x = X0 + i * STP, cid = "jv" + i;
      svgEl("rect", { x: x + 3, y: Y0 + 3, width: (STP - 6) * part, height: STP - 6 }, svgEl("clipPath", { id: cid }, DEFS));
      const r = svgEl("rect", { x: x + 3, y: Y0 + 3, width: STP - 6, height: STP - 6, rx: 6, class: "piece java", "clip-path": "url(#" + cid + ")" }, g);
      on(r, word("seen.3", "7", -0.2) + i * 0.08, null, { in: 0.3 });
    }
    hero(m, LX, 150, "about " + jr + "%", { pre: "Java", sub: "of Indonesia's land: about " + jr + " of the 100 pieces", size: 120, color: "steel", w: 820 }, word("seen.3", "7", -0.3), tS - 0.2);
    // the sparks: where the light is, a hundred of them, 61 on Java's pieces
    const drops = sparkDrops(X0, Y0, STP, jl, nJ);
    tag(m, "Where the light is", "a hundred sparks of it fall on the land", LX, 150, tS - 0.1, null, { w: 760 });
    const cJ = T(g, LX, 380, "0", "big-c hot"), cO = T(g, LX + 330, 380, "0", "big-c soft");
    on(cJ, tS, null, { in: 0.3 }); on(cO, tS, null, { in: 0.3 });
    say(g, LX, 436, "fall on Java's pieces", "small-c", "start", tS + 0.1);
    say(g, LX + 330, 436, "on all the other pieces", "small-c", "start", tS + 0.1);
    let nj = 0, no = 0; const dT = (tE - 0.3 - tS) / 100;
    drops.forEach(([x, y, j], i) => { const t = tS + 0.2 + i * dT, c = svgEl("circle", { cx: x.toFixed(1), cy: y.toFixed(1), r: j ? 6 : 7, class: "sparkdot" + (j ? "" : " far") }, g);
      tl.fromTo(c, { autoAlpha: 0, y: -(y - 60) }, { autoAlpha: 1, y: 0, duration: 0.34, ease: "power2.in" }, t);
      if (j) { nj++; tl.set(cJ, { textContent: String(nj) }, t + 0.34); } else { no++; tl.set(cO, { textContent: String(no) }, t + 0.34); } });
    // the division, shown
    const eq = box(m, "eqn", "<b>" + nJ + "%</b> of the light <i>÷</i> <b>" + jr + "%</b> of the land <i>≈</i> <em>" + Math.round(F("java_times_land")) + " times</em>", LX, 500, 860);
    on(eq, tE, null, { y: 12 });
    means(m, "Java sends up about " + Math.round(F("java_times_land")) + " times the light its share of the land would suggest", LX, 590, tR, null, { w: 800 });
    src(t0, t1, "The study's own count, NASA Black Marble, " + BM1 + ": land from the regency outlines (equal-area); light, each regency's mean radiance times its land");
  }
  {
    const { t0, t1 } = inShort("seen.5", { em: ["every", "night,", "Java."], w: 860 });
    shortWorld(t0, t1);
  }

  // ── colours painted on the regencies (sRGB to the stage's linear light) ──
  const lin = (r, g, b, a) => [r, g, b].map((c) => { const x = c / 255; return Math.round(255 * (x <= 0.04045 ? x / 12.92 : Math.pow((x + 0.055) / 1.055, 2.4))); }).concat([a]);
  const WARM = (g) => { const k = Math.min(1, Math.max(0, g / 15)); return lin(255, Math.round(168 + 74 * k), Math.round(64 + 160 * k), 0.82); };   // brighter: amber to white
  const VIOL = lin(150, 112, 255, 0.78);                                                                                                         // dimmer: violet
  const DARKC = (v, k) => lin(80, 130, 255, (k == null ? 1 : k) * (0.12 + 0.72 * Math.min(1, Math.max(0, v / 0.6))));                          // where no light is seen: blue

  // ═════════════ 3 · getting brighter ═════════════
  {
    // yes, almost everywhere: Indonesia at night
    const t0 = V.chap("brighter").start + 0.3, t1 = at("brighter.3", -0.3);
    reliefOn(t0, Object.assign({}, NIGHT, WIDE, { lightsMix: 0, shiftX: 0.16 }));
    tl.to(RL, { camLon: 119.4, duration: t1 - t0, ease: "sine.inOut" }, t0);
    reliefOff(t1 + 0.2);
    const m = scene(t0, at("brighter.2", -0.3));
    askK(m, "brighter.1", [0, 5], [5, 9], { y: 170, w: 900, qem: ["brighter"], cls: "hot" });
    // the record, month by month: each month from the first to the latest, a square that lights as the study reads it
    const t2 = at("brighter.2", -0.3), m2 = scene(t2, t1), g2 = layer(t2, t1);
    wash(g2, 30, 90, 980, 760);
    tag(m2, "The study's record", "NASA's Black Marble maps, month by month: each square a month, brighter where Indonesia's light was more", LX, 120, t2 + 0.1, null, { w: 820 });
    const [y0, m0] = F("first_month").split("-").map(Number), [y1, m1] = F("latest_month").split("-").map(Number), nMo = (y1 - y0) * 12 + (m1 - m0) + 1;
    const MV = D.monthly.map((x) => x[1]), mLo = Math.min(...MV), mHi = Math.max(...MV);
    if (MV.length !== nMo) throw new Error("the national series and the record's months differ");
    const CX = LX + 84, CY = 290, CS = 34, tA = word("brighter.2", "month", -0.2), tZ = word("brighter.2", "Since", -0.2);
    for (let yy = y0; yy <= y1; yy++) say(g2, LX, CY + (yy - y0) * (CS + 4) + 26, String(yy), "cal-yr", "start", t2 + 0.3);
    const mon = box(m2, "cal-mon", "<small>reading</small><span></span>", CX + 12 * (CS + 4) + 24, CY, 320), monT = mon.lastChild; on(mon, tA, tZ + 0.5, { in: 0.25 });
    for (let i = 0; i < nMo; i++) {
      const k = m0 - 1 + i, yy = y0 + Math.floor(k / 12), mm = k % 12, t = tA + (i / nMo) * (tZ - tA - 0.2);
      const c = svgEl("rect", { x: CX + mm * (CS + 4), y: CY + (yy - y0) * (CS + 4), width: CS, height: CS, rx: 5, class: "cal-cell" }, g2);
      const lit = svgEl("rect", { x: CX + mm * (CS + 4), y: CY + (yy - y0) * (CS + 4), width: CS, height: CS, rx: 5, class: "cal-lit" }, g2);
      on(c, t2 + 0.3 + i * 0.004, null, { in: 0.2 }); tl.fromTo(lit, { opacity: 0 }, { opacity: 0.14 + 0.86 * Math.pow((MV[i] - mLo) / (mHi - mLo), 1.4), duration: 0.15 }, t);
      tl.set(monT, { textContent: MON[mm] + " " + yy }, t);
    }
    // then the yearly pictures, 2018 giving way to 2025, and the rate
    tl.to(RL, { lightsMix: 1, duration: 3.0, ease: "power1.inOut" }, tZ);
    const yA = box(m2, "datebox", "<small>Night lights, the yearly picture</small>" + BM0, 1430, 120), yB = box(m2, "datebox", "<small>Night lights, the yearly picture</small>" + BM1, 1430, 120);
    gsap.set([yA, yB], { autoAlpha: 0 }); tl.set(yA, { autoAlpha: 1 }, tZ - 0.6); tl.set(yA, { autoAlpha: 0 }, tZ + 1.6); tl.set(yB, { autoAlpha: 1 }, tZ + 1.6);
    hero(m2, LX, 652, "+" + Math.round(F("national_pct")) + "%", { sub: "a year on average: Indonesia's light at night, since " + MON[m0 - 1] + " " + y0, size: 110, color: "hot", w: 760 }, word("brighter.2", "6", -0.4), null);
    src(t0, t1, "NASA Black Marble (Román et al. 2018), monthly and yearly, via the study · relief: ETOPO 2022");
  }
  {
    // at this pace the light doubles in about eleven years: a year's light as a bar, each year about 6% taller than the last
    const t0 = at("brighter.3", -0.3), t1 = at("brighter.4", -0.3), g = layer(t0, t1, "push"), m = scene(t0, t1, "push");
    const r = F("national_pct") / 100, dy = F("double_years"), N = Math.round(dy), X0 = 980, BASE = 760, H0 = 196, BW = 46, GAP = 14;
    svgEl("line", { x1: X0 - 10, x2: X0 + (N + 1) * (BW + GAP), y1: BASE, y2: BASE, class: "ax" }, g);
    for (let n = 0; n <= N; n++) { const h = H0 * Math.exp(r * n); vb(g, X0 + n * (BW + GAP), BASE, BW, h, "amber", t0 + 0.3 + n * 0.16, 0.6, { depth: 8 }); }
    const yL = BASE - 2 * H0, ln = svgEl("line", { x1: X0 - 10, x2: X0 + (N + 1) * (BW + GAP), y1: yL, y2: yL, class: "dashline" }, g); on(ln, word("brighter.3", "doubles", -0.2), null, { in: 0.4 });
    say(g, X0 - 10, yL - 18, "twice the light", "small-c hot", "start", word("brighter.3", "doubles", 0));
    say(g, X0 + BW / 2, BASE + 34, "today", "tick-s", "middle", t0 + 0.4);
    say(g, X0 + N * (BW + GAP) + BW / 2, BASE + 34, "year " + N, "tick-s", "middle", t0 + 0.4 + N * 0.16);
    hero(m, LX, 200, "about " + Math.round(dy) + " years", { pre: "At this pace", sub: "for the light to double", size: 104, color: "hot", w: 760 }, word("brighter.3", "eleven", -0.4), null);
    tag(m, "", "<em>Each bar: a year's light, about " + Math.round(F("national_pct")) + "% more than the year before</em>", LX, 470, t0 + 0.6, null, { w: 720 });
    src(t0, t1, "Our arithmetic on the study's yearly rate");
  }
  {
    // 376 regencies and cities seen clearly enough: painted where they brightened (amber to white) and where they dimmed (violet);
    // 88 of every hundred brightened, as a hundred squares
    const t0 = at("brighter.4", -0.3), t1 = at("brighter.5", -0.3), tP = word("brighter.4", "regencies", -0.3), tN = word("brighter.4", "88", -0.4);
    reliefOn(t0, Object.assign({}, NIGHT, WIDE, { lightsK: 0.45, shiftX: 0.2, dim: 0.2 }));
    const wo = D.regs.filter((r) => r.wo && r.g != null), up = wo.filter((r) => r.g > 0), down = wo.filter((r) => r.g <= 0);
    const order = [];
    { const a = up.map((r) => r.id); for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(rnd() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; } order.push(...a, ...down.map((r) => r.id)); }
    const fill = {}; up.forEach((r) => (fill[r.id] = WARM(r.g))); down.forEach((r) => (fill[r.id] = VIOL));
    heatSet(t0, fill, order, "growth", { n: 0 });
    tl.to(RL.heat, { k: 1, duration: 0.4 }, tP);
    tl.fromTo(RL.heat, { n: 0 }, { n: up.length, duration: 3.6, ease: "none", immediateRender: false }, tP);
    tl.to(RL.heat, { n: order.length, duration: 0.8, ease: "none" }, tP + 3.8);
    tl.to(RL, { camLon: 119.6, duration: t1 - t0, ease: "sine.inOut" }, t0);
    tl.to(RL.heat, { k: 0, duration: 0.4 }, t1 - 0.4);
    reliefOff(t1 + 0.2);
    const m = scene(t0, t1), g = layer(t0, t1), nUp = pc(F("growth_up"));
    svgEl("rect", { x: 0, y: 60, width: 1040, height: 840, fill: "url(#g-panel)" }, g);
    hero(m, LX, 110, String(F("growth_n")), { sub: "of the " + F("regencies") + " regencies and cities, seen clearly enough to tell", size: 90, color: "steel", w: 620 }, word("brighter.4", "376", -0.3), null);
    gloss(m, "Regencies and cities", "the areas each province is divided into (kabupaten and kota)", LX, 318, word("brighter.4", "areas", -0.2), null, { w: 640 });
    const H = hundred(g, LX, 450, { kind: "sq", step: 32, acc: OPEN.brighter, t0: tN - 0.9, st: 0.004 });
    H.light(H.first(nUp), tN, 0.012);
    say(g, LX + 350, 510, nUp + "%", "big-c hot", "start", tN + 0.3);
    say(g, LX + 350, 566, "got brighter", "small-c", "start", tN + 0.4);
    say(g, LX + 350, 612, "the rest did not", "small-c", "start", tN + 1.2);
    const mk = box(m, "key-k map-key", '<span><i class="kd warm"></i>got brighter: the whiter, the faster</span><span><i class="kd viol"></i>got dimmer</span>' +
      '<span><i class="kd none"></i>no colour: not seen clearly enough</span>', 1240, 650, 560);
    on(mk, tP + 0.6, null, { y: 10 });
    say(g, LX, 800, "Each square: 1% of the " + F("growth_n"), "u-key", "start", tN);
    src(t0, t1, "The study's own analysis: regencies seen clearly enough · NASA Black Marble · regency outlines: geoBoundaries");
  }
  {
    // people or money? One board at a time, at full width. Each regency or city seen clearly enough is a dot, and stays that dot
    // through every state: first only how fast its light grew (its height on the board); then the dots spread sideways by how fast
    // their people grew, then by how fast their economy grew, and no slope appears either way. Then the same regencies, and every
    // other one, by the size of the economy against brightness: there they fall along a line; and back to the shapeless cloud as the
    // line says that faster growth does not show. A regency off a board's scale sits on its edge; Central Halmahera is named.
    // Beside the board, how much of the differences each explains, as a hundred squares.
    const t0 = at("brighter.5", -0.3), t7 = at("brighter.7", -0.3), t8 = at("brighter.8", -0.3), t1 = at("brighter.9", -0.3), g = layer(t0, t1), m = scene(t0, t1);
    const P = D.scatter.pts, LV = D.scatter.level, PAIR = D.scatter.pair, HI = D.scatter.fastest, n = P.length;
    const BX = 700, BY = 150, BW = 1110, BH = 600, EDGE = 9, AMB = "#FFB547", CYN = "#7FE9FF";
    const scl = (r, a0, a1) => (v) => a0 + ((v - r[0]) / (r[1] - r[0])) * (a1 - a0);
    const pad = (a, k) => { const s2 = a.slice().sort((u, v) => u - v), lo = s2[Math.floor(s2.length * 0.01)], hi = s2[Math.floor(s2.length * 0.99)], d = (hi - lo) * k; return [lo - d, hi + d]; };
    const inX = (x) => Math.min(BX + BW - EDGE, Math.max(BX + EDGE, x)), inY = (y) => Math.min(BY + BH - EDGE, Math.max(BY + EDGE, y));
    const YG = scl([-16, 26], BY + BH, BY), XPOP = scl([-0.5, 3], BX, BX + BW), XGDP = scl([-1, 14], BX, BX + BW);
    const XSZ = scl(pad(LV.map((q) => q[1]), 0.06), BX, BX + BW), YBR = scl(pad(LV.map((q) => q[0]), 0.06), BY + BH, BY);
    // when each state begins
    const tArr = word("brighter.5", "more", -0.2), tPop = word("brighter.6", "regency", -0.2), tGdp = word("brighter.7", "Economic", -0.1);
    const tLv = word("brighter.8", "Bigger", -0.1), tBk = word("brighter.8", "But", -0.2), tHT = word("brighter.7", "Central", -0.2);
    const show = (e, list) => { gsap.set(e, { autoAlpha: 0 }); return win(e, list, { in: 0.4, out: 0.35 }); };
    const GROW = [[t0 + 0.3, tLv + 0.2], [tBk + 0.5, t1]];                                  // while the board shows how fast things grew
    // the board, its lines of no change, and what each direction means
    on(svgEl("rect", { x: BX, y: BY, width: BW, height: BH, rx: 14, class: "brd" }, g), t0 + 0.1, null, { in: 0.5 });
    const zh = svgEl("g", {}, g);
    svgEl("line", { x1: BX, x2: BX + BW, y1: YG(0), y2: YG(0), class: "brd-zero" }, zh); T(zh, BX + BW - 16, YG(0) - 12, "no change", "brd-z", "end");
    show(zh, GROW);
    show(svgEl("line", { x1: XPOP(0), x2: XPOP(0), y1: BY, y2: BY + BH, class: "brd-zero" }, g), [[tPop, tGdp + 0.2]]);
    show(svgEl("line", { x1: XGDP(0), x2: XGDP(0), y1: BY, y2: BY + BH, class: "brd-zero" }, g), [[tGdp + 0.3, tLv + 0.2], [tBk + 0.5, t1]]);
    const dots = svgEl("g", {}, g), front = svgEl("g", {}, g);
    show(T(front, BX + 18, BY + 42, "↑ light grew faster", "brd-ax", "start"), GROW);
    show(T(front, BX + 18, BY + 42, "↑ brighter", "brd-ax cy-t", "start"), [[tLv + 0.5, tBk + 0.1]]);
    show(T(front, BX + BW - 18, BY + BH - 22, "population grew faster →", "brd-ax", "end"), [[tPop, tGdp + 0.2]]);
    show(T(front, BX + BW - 18, BY + BH - 22, "economy grew faster →", "brd-ax", "end"), [[tGdp + 0.3, tLv + 0.2], [tBk + 0.5, t1]]);
    show(T(front, BX + BW - 18, BY + BH - 22, "bigger economy →", "brd-ax cy-t", "end"), [[tLv + 0.5, tBk + 0.1]]);
    show(T(g, BX, BY + BH + 36, "Each dot: one regency or city seen clearly enough (" + n + "). A dot on the edge is off the scale", "u-key", "start"), [[tArr + 0.4, tLv + 0.2], [tBk + 0.5, t1]]);
    show(T(g, BX, BY + BH + 36, "Each dot: one regency or city, " + LV.length + " in all, in " + D.scatter.level_year + ". A dot on the edge is off the scale", "u-key", "start"), [[tLv + 0.5, tBk + 0.1]]);
    // the dots: each arrives at its height in a loose column, then moves with the states, the fastest-brightening first
    const rank = new Array(n); P.map((q, i) => i).sort((u, v) => P[v][2] - P[u][2]).forEach((i, k) => (rank[i] = k / n));
    const jit = V.rng(376), used = new Set();
    P.forEach((q, i) => {
      const y0 = inY(YG(q[2])), xs = BX + BW / 2 + (jit() - 0.5) * 150, xp = inX(XPOP(q[0])), xg = inX(XGDP(q[1])), j = PAIR[i];
      const e = svgEl("circle", { cx: xs.toFixed(1), cy: y0.toFixed(1), r: i === HI ? 7 : 5, class: "brd-dot" }, dots);
      tl.fromTo(e, { autoAlpha: 0 }, { autoAlpha: 1, duration: 0.2 }, tArr + (i / n) * 1.6);
      tl.fromTo(e, { x: 0 }, { x: xp - xs, duration: 0.8, ease: "power2.inOut", immediateRender: false }, tPop + rank[i] * 1.0);
      tl.fromTo(e, { x: xp - xs }, { x: xg - xs, duration: 0.8, ease: "power2.inOut", immediateRender: false }, tGdp + rank[i] * 0.7);
      if (j >= 0) {                                                                       // the same regency, by the size of its economy and its brightness
        used.add(j);
        const xl = inX(XSZ(LV[j][1])), yl = inY(YBR(LV[j][0]));
        tl.fromTo(e, { x: xg - xs, y: 0, fill: AMB }, { x: xl - xs, y: yl - y0, fill: CYN, duration: 1.0, ease: "power2.inOut", immediateRender: false }, tLv + rank[i] * 0.5);
        tl.fromTo(e, { x: xl - xs, y: yl - y0, fill: CYN }, { x: xg - xs, y: 0, fill: AMB, duration: 0.9, ease: "power2.inOut", immediateRender: false }, tBk + rank[i] * 0.4);
      } else { tl.to(e, { autoAlpha: 0, duration: 0.3 }, tLv); tl.to(e, { autoAlpha: 1, duration: 0.3 }, tBk + 0.9); }
    });
    // the regencies and cities not seen clearly enough to measure growth: they join for the picture of size against brightness
    const more = LV.map((q, j) => j).filter((j) => !used.has(j));
    more.forEach((j, k) => { const e = svgEl("circle", { cx: inX(XSZ(LV[j][1])).toFixed(1), cy: inY(YBR(LV[j][0])).toFixed(1), r: 5, class: "brd-dot cy" }, dots);
      gsap.set(e, { autoAlpha: 0 }); tl.to(e, { autoAlpha: 1, duration: 0.3 }, tLv + 0.9 + (k / more.length) * 0.6); tl.to(e, { autoAlpha: 0, duration: 0.3 }, tBk); });
    // Central Halmahera, off the scale both ways: its economy and its light, each in the last year against the first
    { const hx = inX(XGDP(P[HI][1])), hy = inY(YG(P[HI][2])), hg = svgEl("g", {}, front), HTW = [[tHT, t8 + 0.1], [tBk + 1.3, t1]];
      svgEl("circle", { cx: hx, cy: hy, r: 9, class: "brd-dot hl" }, hg);
      const ring = svgEl("circle", { cx: hx, cy: hy, r: 9, class: "brd-ring" }, hg);
      [tHT, tHT + 0.7].forEach((t) => tl.fromTo(ring, { attr: { r: 9 }, opacity: 0.9 }, { attr: { r: 40 }, opacity: 0, duration: 0.7, ease: "power2.out", immediateRender: false }, t));
      T(hg, hx - 26, hy + 50, "Central Halmahera", "brd-hl", "end");
      show(hg, HTW);
      show(T(front, hx - 26, hy + 88, "economy about " + Math.round(F("halteng_gdp_times")) + " times, light about " + Math.round(F("halteng_times")) + " times, " + F("halteng_y0") + " to " + F("halteng_y1"), "brd-hl sub", "end"),
        [[word("brighter.7", "economy", -0.2), t8 + 0.1], [tBk + 1.5, t1]]); }
    // beside the board: what is compared, and how much of the differences it explains (a hundred squares, that many bright)
    const say0 = (kick, title, cls, list) => { const b = box(m, "pic-tag " + cls, "<small>" + kick + "</small>" + title, LX, 130, 540); show(b, list); return b; };
    say0(n + " regencies and cities", "How fast each one's light grew", "amber", [[t0 + 0.2, tPop + 0.1]]);
    say0("More people?", "Population growth against light growth", "amber", [[tPop + 0.1, t7 + 0.1]]);
    say0("A growing economy?", "Economic growth against light growth", "amber", [[t7 + 0.1, t8 + 0.1], [tBk + 0.3, t1]]);
    say0("A bigger economy", "Size of the economy against brightness", "", [[t8 + 0.1, tBk + 0.3]]);
    const GX = LX, GY = 350;
    const result = (v, what, cy, tIn, tLit, list, extra) => {
      const rg = svgEl("g", {}, g), H = hundred(rg, GX, GY, { kind: "sq", step: 22, acc: cy ? CYN : OPEN.brighter, t0: tIn, st: 0.002 });
      const whole = Math.floor(v * 100 + 1e-9), fr = v * 100 - whole;
      H.light(H.first(whole), tLit, 0.01); if (fr > 0.05) H.part(whole, fr, tLit + whole * 0.01);
      say(rg, GX + 246, GY + 72, (v < 0.01 ? (v * 100).toFixed(1) : Math.round(v * 100)) + "%", "big-c " + (cy ? "cy-t" : "hot"), "start", tLit + 0.2);
      ["of the differences in", what, "explained"].forEach((tx, k) => say(rg, GX + 246, GY + 116 + k * 34, tx, "small-c", "start", tLit + 0.3));
      say(rg, GX, GY + 256, "Each square: 1% of the differences", "u-key", "start", tIn + 0.3);
      if (extra) say(rg, GX, GY + 304, extra[0], "small-c hot", "start", extra[1]);
      show(rg, list); return rg;
    };
    result(F("r2_pop"), "how fast the light grew", false, word("brighter.6", "almost", -0.4), word("brighter.6", "none", -0.2), [[word("brighter.6", "almost", -0.4), t7 + 0.1]]);
    result(F("r2_gdp"), "how fast the light grew", false, word("brighter.7", "almost", -0.4), word("brighter.7", "none", -0.2), [[word("brighter.7", "almost", -0.4), t8 + 0.1], [tBk + 0.6, t1]],
      ["without Central Halmahera: " + (F("r2_gdp_wo_ht") * 100).toFixed(1) + "%", word("brighter.7", "exception", -0.2)]);
    result(F("lv_2025"), "brightness", true, word("brighter.8", "roughly", -0.4), word("brighter.8", "size", -0.2), [[word("brighter.8", "roughly", -0.4), tBk + 0.3]]);
    src(t0, t1, "The study's own analysis: regencies and cities seen clearly enough · light, NASA Black Marble · people and the economy, BPS");
  }
  {
    // what the satellite measures: how much light goes up from each square, not why
    const t0 = at("brighter.9", -0.3), t1 = at("brighter.10", -0.3);
    const PX = addU({ kind: "pixels", x: 0, z: 0, cols: 16, rows: 10, cell: 0.9, level: 0.04, patch: [0.45, 0.45, 0.95, 0.24], tone: "amber", sweep: 0, on: 1 }, t0, t1);
    tl.to(PX, { sweep: 1, duration: 2.2, ease: "none" }, t0 + 0.3);
    shot(t0, t1, { tx: 0, ty: 0, tz: 0.6, dist: 27, az: 0, el: 50, shiftX: 0.24, shiftY: 0.0 }, { az: 6 });
    const m = scene(t0, t1);
    kinPart(m, "brighter.9", 8, 17, { y: 170, w: 760, size: 64, em: ["much", "why"] });     // (the spoken words, not a headline)
    tag(m, "", "<em>Each square: how bright one patch of ground is at night</em>", LX, 420, t0 + 1.2, null, { w: 700 });
    // one bright square: what could make it bright? Each cause one this video meets
    [["more homes?", -250, -150], ["industry?", 70, -150], ["gas flares?", -250, 80], ["lamp boats?", 70, 80]].forEach(([c, dx, dy], i) =>
      lab(c, 0.45, 0.2, 0.45, word("brighter.9", "say.", -0.1) + i * 0.3, t1, "node-c tag why", { w: 150, dx, dy }));
    src(t0, t1, "Illustration of the satellite's squares");
  }
  {
    const { t0, t1 } = inShort("brighter.10", { em: ["yes,", "neither"], w: 860 });
    shortWorld(t0, t1);
  }

  // ═════════════ 4 · dark from space ═════════════
  {
    // officially, almost every home has electricity: a village at night, every window lit; one home with a solar lamp kit, its lamp
    // fading out (the kits: 338,569 homes in 2024, 0.39% of all, by the energy ministry's own count)
    const t0 = V.chap("dark").start + 0.3, t1 = at("dark.3", -0.3), tK = at("dark.2", -0.3);
    const KITS = [52];
    const VIL = addU({ kind: "village", n: 56, cols: 7, gap: 2.6, x: 0, z: 0, seed: 7, lit: 0, kits: KITS, outK: 0, t: 0 }, t0, t1);
    tl.to(VIL, { lit: 1, duration: 1.4, ease: "power1.out" }, t0 + 0.3);
    tick([VIL], t0, t1);
    tl.to(VIL, { outK: 1, duration: 3.0, ease: "none" }, word("dark.2", "most", -0.5));
    const KX = 0, KZ = (7 - 3.5) * 2.6;                                     // house 52: the front row's middle (kit houses stand square)
    shot(t0, t1, { tx: 0, ty: 0.4, tz: 0.6, dist: 32, az: -22, el: 36, shiftX: 0.2, shiftY: 0.04, night: 1 });
    tl.to(U, { az: -12, dist: 29, duration: tK - t0, ease: "sine.inOut" }, t0);
    tl.to(U, { tx: KX - 0.5, ty: 0.85, tz: KZ, dist: 8.2, az: -10, el: 20, shiftX: 0.18, duration: 2.4, ease: "power2.inOut" }, tK);
    tl.to(U, { az: 2, duration: t1 - tK - 2.4 - 0.6, ease: "sine.inOut" }, tK + 2.4);
    const m = scene(t0, tK);
    askK(m, "dark.1", [0, 6], [6, 8], { y: 150, w: 760, size: 66, asize: 84, qem: ["electricity"], aem: ["Not"], cls: "hot", out: word("dark.1", "Officially,", -0.25) });
    hero(m, LX, 410, F("elec_ratio").toFixed(2) + "%", { pre: "Officially", sub: "of homes had electricity, by the energy ministry's count, " + F("elec_asof").split(" (")[0], size: 110, color: "hot", w: 700 }, word("dark.1", "99.83", -0.4), null);
    const m2 = scene(tK, t1);
    tag(m2, "Solar lamp kits", "handed out from " + F("kits_years").replace("-", " to "), LX, 150, tK + 0.3, null, { w: 640, cls: "amber" });
    tag(m2, "", "The ministry estimates most no longer work", LX, 290, word("dark.2", "most", -0.2), null, { w: 640 });
    lab(lead(-420, -130, 360) + "a solar lamp kit: its lamp fading", KX + 0.82, 1.55, KZ + 0.1, tK + 2.2, t1, "node-c tag amber", { w: 360, dx: -420, dy: -130 });
    tag(m2, "", "<b>" + nf(F("kit_households")) + "</b> homes still relied on one in the third quarter of 2024; <b>" + F("kit_pct").toFixed(2) + "%</b> of all homes at the end of the year", LX, 420, word("dark.2", "340,000", -0.3), null, { w: 640, cls: "kit-size" });
    src(t0, t1, "Ministry of Energy and Mineral Resources (ESDM): electrification, end of 2024; solar lamp kits, performance report 2024 · illustration");
  }
  {
    // from space: the regencies tinted by how many of their people live where no light is seen; 17 of every hundred
    const t0 = at("dark.3", -0.3), t1 = at("dark.5", -0.3), tD4 = at("dark.4", -0.3), tO = word("dark.3", "picture", -0.3);
    reliefOn(t0, Object.assign({}, NIGHT, WIDE, { night: 0.94, lightsK: 0.95, shiftX: 0.2, borders: 0.22 }));
    const fill = {}; D.regs.forEach((r) => (fill[r.id] = DARKC(r.dark || 0)));
    const ord = D.regs.slice().sort((a, b) => (b.dark || 0) - (a.dark || 0)).map((r) => r.id);
    heatSet(t0, fill, ord, "dark", { n: 0 });
    tl.to(RL.heat, { k: 1, duration: 0.5 }, tO);
    tl.fromTo(RL.heat, { n: 0 }, { n: ord.length, duration: 2.6, ease: "power1.inOut", immediateRender: false }, tO);
    tl.to(RL, { camLon: 119.0, duration: t1 - t0, ease: "sine.inOut" }, t0);
    tl.to(RL, { dim: 0.72, duration: 0.6 }, tD4); tl.to(RL.heat, { k: 0.3, duration: 0.6 }, tD4);
    svgEl("rect", { x: 0, y: 60, width: 1000, height: 840, fill: "url(#g-panel)" }, layer(t0, t1));
    const m = scene(t0, tD4), g = layer(t0, tD4), n = pc(F("dark_share"));
    hero(m, LX, 120, n + "%", { sub: "of Indonesians, about " + Math.round(F("dark_people") / 1e6) + " million people, live where no light is seen at night", size: 120, color: "blue", w: 700 }, word("dark.3", "17", -0.4), null);
    const H = hundred(g, LX, 430, { kind: "dot", step: 36, acc: OPEN.dark, t0: t0 + 0.4, st: 0.004 });
    H.light(H.first(n), word("dark.3", "17", -0.1), 0.05);
    say(g, LX, 812, "Each dot: 1% of Indonesians", "u-key", "start", t0 + 0.6);
    const key = box(m, "key-k", '<i class="kd"></i>share of a regency\'s people living where no light is seen<span>faint: a few · bright blue: almost all</span>', 1180, 690, 620);
    on(key, tO + 0.6, null, { y: 10 });
    src(t0, t1, "The study's count: light, NASA Black Marble " + F("dark_year") + "; people, BPS " + F("dark_year") + " placed with Google's map of buildings · relief: ETOPO 2022");
    // the teaser paid: dark from space is not the same as no electricity
    const m4 = scene(tD4, t1);
    kinetic(m4, "dark.4", { x: LX, y: 280, w: 1200, size: 76, em: ["Not", "always.", "not", "same"], out: t1 - 0.05 });
  }
  {
    // these people, province by province: a column each, Java's six brighter; 39 of every hundred of them live on Java. Then the
    // ground beside the satellite's record of it
    const t0 = at("dark.5", -0.3), tV = word("dark.5", "Their", -0.3), t1 = at("dark.6", -0.3);
    tl.to(RL, { dim: 0.15, duration: 0.5 }, t0);
    tl.to(RL.heat, { k: 0.45, duration: 0.5 }, t0);
    const PP = D.dark.people_by_province, HC = 0.42 / 1e6;
    const cols = PP.map((p) => ({ lon: p.lon, lat: p.lat, h: p.people * HC, w: 0.4, color: p.java ? 0x9fc2ff : 0x3f6fd0, grow: 0, laser: true, zap: 0 }));
    RL.columns.push(...cols);
    cols.forEach((c, i) => { const tc = t0 + 0.4 + (PP[i].java ? 0.9 : 0.12 * (i % 6)); tl.to(c, { grow: 1, duration: 1.0, ease: "power2.out" }, tc); zap3(c, tc, 1.0); });
    tl.to(cols, { grow: 0, duration: 0.5, ease: "power2.in" }, tV - 0.6);
    tl.to(RL, { camLon: 111.2, camLat: -17.5, camAlt: 8.5, tgtLon: 110.6, tgtLat: -6.8, tgtAlt: 0.3, duration: 2.6, ease: "sine.inOut" }, word("dark.5", "Java,", -0.6));
    tl.to(RL.heat, { k: 0, duration: 0.4 }, tV - 0.4);
    reliefOff(tV + 0.1);
    svgEl("rect", { x: 0, y: 60, width: 1000, height: 840, fill: "url(#g-panel)" }, layer(t0, tV + 0.2));
    const m = scene(t0, t1), g = layer(t0, t1), nJ = pc(F("java_dark_share"));
    const H = hundred(g, LX, 330, { kind: "dot", step: 36, acc: OPEN.dark, t0: t0 + 0.2, st: 0.004 });
    H.light(H.first(nJ), word("dark.5", "39", -0.2), 0.01);
    hero(m, LX, 120, nJ + "%", { sub: "of the people where no light is seen live on Java", size: 96, color: "blue", w: 700 }, word("dark.5", "39", -0.3), null);
    say(g, LX, 712, "Each dot: 1% of the people where no light is seen", "u-key", "start", t0 + 0.6);
    tag(m, "Java", "at least " + F("java_elec_min").toFixed(2) + "% of homes in every province lit mainly by electricity (BPS, " + F("dark_year") + ")", LX, 740, word("dark.5", "nearly", -0.2), tV, { w: 760, cls: "small-tag" });
    src(t0, tV, "The study's count, by province · BPS household survey, " + F("dark_year") + " · relief: ETOPO 2022");
    // the ground and the satellite's record, side by side: faint village lights on the left; on the right the same squares of
    // ground as the satellite records them, at nothing
    const VIL = addU({ kind: "village", n: 12, cols: 4, gap: 2.2, x: -4.4, z: 0, seed: 23, lit: 0.32, kits: [], outK: 0, t: 0 }, tV, t1);
    const PX = addU({ kind: "pixels", x: 5.4, z: 0, cols: 4, rows: 3, cell: 2.2, level: 0, tone: "amber", sweep: 0, on: 1, alpha: 0.3, lineW: 0.05 }, tV, t1);
    tick([VIL], tV, t1);
    tl.to(PX, { sweep: 1, duration: 1.6, ease: "none" }, word("dark.5", "faint", -0.3));
    shot(tV, t1, { tx: 1.9, ty: 0.3, tz: 0.4, dist: 28, az: 0, el: 34, shiftX: 0.16, night: 1 }, { az: 3 });
    lab("On the ground: lights too faint, too few, or already off", -4.4, 0.2, -3.6, tV + 0.4, t1, "node-c tag", { w: 600, dy: -60 });
    lab("The satellite's record at " + F("pass_time") + ": no light seen", 5.4, 0.2, -3.6, word("dark.5", "faint", 0.6), t1, "node-c tag", { w: 440, dy: -60 });
    src(tV, t1, "Illustration");
  }
  {
    // where the darkness is deepest: the Papua highlands in relief at night; 79 of every hundred people there live where no light is
    // seen, and 21 of every hundred homes are on PLN's grid
    const t0 = at("dark.6", -0.3), t1 = at("dark.8", -0.3), tP = word("dark.6", "Papua", -0.3), HL = D.dark.highlands;
    reliefOn(t0, Object.assign({}, NIGHT, { night: 0.88, lightsK: 0.9, exag: 12, camLon: 126, camLat: -18, camAlt: 13, tgtLon: 127, tgtLat: -4.5, tgtAlt: 0, fov: 36, shiftX: 0.2, shiftY: 0.05, borders: 0.2 }));
    tl.to(RL, { camLon: HL.lon - 1.6, camLat: HL.lat - 5.0, camAlt: 6.4, tgtLon: HL.lon - 0.5, tgtLat: HL.lat, tgtAlt: 0.1, duration: 3.0, ease: "power2.inOut" }, t0 + 0.4);
    tl.set(RL.overlay, { a: "t-hl-outline", b: "t-hl-outline", box: D.hl_outline.box, k: 0, wipe: 0, dark: 0, rep: 0 }, t0);
    tl.to(RL.overlay, { k: 1, duration: 0.8 }, tP);
    tl.to(RL, { camLon: HL.lon - 1.9, duration: t1 - t0 - 3.4, ease: "sine.inOut" }, t0 + 3.4);
    tl.to(RL.overlay, { k: 0, duration: 0.5 }, at("dark.7", -0.3));
    // the three regencies with the fewest homes with electricity, shaded (dark.7)
    const fill3 = {}; D.dark.low3.forEach((r) => (fill3[r.id] = lin(255, 196, 106, 0.5)));
    heatSet(t0, fill3, D.dark.low3.map((r) => r.id), "low3", { mode: 0 });
    tl.to(RL.heat, { k: 1, duration: 0.6 }, word("dark.7", "Dogiyai,", -0.3));
    tl.to(RL.heat, { k: 0, duration: 0.4 }, t1 - 0.4);
    reliefOff(t1 + 0.2);
    place("<small>" + F("hl_name") + "</small>the highland province", HL.lon, HL.lat, tP, at("dark.7", -0.3), { w: 300 });
    locator(scene(t0, t1), HL.lon, HL.lat, "the Papua highlands", t0 + 0.5, t1, 1490, 110);
    const m = scene(t0, at("dark.7", -0.3)), g = layer(t0, at("dark.7", -0.3)), nD = pc(F("hl_dark")), nP = Math.round(F("hl_pln")), nE = Math.round(F("hl_elec"));
    tag(m, "Where the darkness is deepest", "it does mean little or no power from the grid", LX, 130, word("dark.6", "little", -0.3), word("dark.6", "Papua", -0.3), { w: 760, cls: "blue big-tag" });
    hero(m, LX, 140, nD + "%", { sub: "of people live where no light is seen", size: 84, color: "blue", w: 380 }, word("dark.6", "79", -0.4), null);
    hero(m, LX + 430, 140, nP + "%", { sub: "of homes lit mainly by PLN's power; " + nE + "% by any electricity", size: 84, color: "hot", w: 380 }, word("dark.6", "21", -0.4), null);
    const ACC2 = "#5866A6";
    const A = hundred(g, LX, 330, { kind: "dot", step: 34, acc: OPEN.dark, t0: word("dark.6", "79", -0.6), st: 0.004 });
    A.light(A.first(nD), word("dark.6", "79", -0.2), 0.012);
    const B = hundred(g, LX + 430, 330, { kind: "house", step: 34, acc: ACC2, t0: word("dark.6", "69", -0.6), st: 0.004 });
    B.light(B.first(nE), word("dark.6", "69", -0.2), 0.01);
    B.first(nP).forEach((i, j) => tl.to(B.cells[i].lit, { fill: OPEN.dark, duration: 0.3 }, word("dark.6", "21", -0.2) + j * 0.03));
    say(g, LX, 702, "Each dot: 1% of the people", "u-key", "start", word("dark.6", "79", 0));
    say(g, LX + 430, 702, "Each home: 1% of homes", "u-key", "start", word("dark.6", "69", 0));
    const k2 = box(m, "key-k hl-key", '<span><i class="kd hk1"></i>lit mainly by PLN: ' + nP + '%</span><span><i class="kd hk2"></i>by any electricity: ' + nE + "%</span>", LX + 430, 728, 640);
    on(k2, word("dark.6", "69", 0.2), null, { y: 8 });
    gloss(m, "PLN", "the state power company", 1180, 640, word("dark.6", "PLN,", -0.2), null, { w: 420 });
    src(t0, at("dark.7", -0.3), "The study's count, " + F("dark_year") + " · homes' main source of lighting, PLN or any electricity: BPS household survey, " + F("dark_year") + " · relief: ETOPO 2022");
    // the three regencies with the fewest homes with any electricity
    const t7 = at("dark.7", -0.3), m7 = scene(t7, t1), g7 = layer(t7, t1);
    tag(m7, "The fewest homes lit by electricity, counting every source", "", LX, 130, t7 + 0.2, null, { w: 760 });
    D.dark.low3.forEach((r, i) => {
      const nm = F("low" + (i + 1)), v = F("low" + (i + 1) + "_pct"), tn = word("dark.7", ["Dogiyai,", "Pegunungan", "Intan"][i], -0.2);
      place("<small>" + nm + " · " + r.prov + "</small>", r.lon, r.lat, tn, t1, { w: 300, dy: [-34, 10, -70][i], left: nm === F("low2") });
      say(g7, LX, 262 + i * 150, nm, "lbl2 ink", "start", tn);
      share(g7, LX, 282 + i * 150, 520, v / 100, "amber", word("dark.7", "Counting", -0.1) + i * 0.3, { text: Math.round(v) + "%", plain: true });
    });
    say(g7, LX, 728, "of their homes lit mainly by electricity (BPS, " + F("dark_year") + ")", "small-c", "start", word("dark.7", "Counting", 0.4));
    say(g7, LX, 764, "any source: PLN, other suppliers, solar", "small-c", "start", word("dark.7", "Counting", 0.4));
    src(t7, t1, "BPS household survey, " + F("dark_year") + " · relief: ETOPO 2022");
  }
  {
    // province by province: the share of people where no light is seen, against the share of homes not on PLN's grid
    const t0 = at("dark.8", -0.3), t1 = at("dark.9", -0.3);
    const PV = D.dark.provinces, pts = PV.map((p) => [p.dark * 100, p.nopln]), xr = [0, 85], yr = [0, 85];
    const SC = addU({ kind: "scatter", pts, xr, yr, x: 0, y: 0, z: 0, w: 7.4, h: 4.6, color: 0x8fb8ff, size: 0.085, k: 0, on: 0 }, t0, t1);
    tl.to(SC, { on: 1, duration: 0.6, ease: "power2.out" }, t0 + 0.1);
    tl.to(SC, { k: 1, duration: 1.8, ease: "power1.inOut" }, t0 + 0.5);
    shot(t0, t1, { tx: 0.2, ty: 2.3, tz: 0, dist: 17.5, az: -8, el: 6, shiftX: 0.14, shiftY: -0.08 }, { az: 6 });
    const X = (v) => ((v - xr[0]) / (xr[1] - xr[0])) * 7.4 - 3.7, Y = (v) => ((v - yr[0]) / (yr[1] - yr[0])) * 4.6;
    [0, 40, 80].forEach((v) => {
      lab(v + "%", X(v), 0, 0, t0 + 0.6, t1, "node-c tag axl", { w: 70, dx: -35, dy: 6 });
      if (v) lab(v + "%", -3.7, Y(v), 0, t0 + 0.6, t1, "node-c tag axl", { w: 70, dx: -80, dy: -16 });
    });
    lab("people where no light is seen →", 3.7, 0, 0, t0 + 0.6, t1, "node-c tag axl", { w: 400, dx: -400, dy: 44 });
    lab("↑ homes not lit mainly by PLN", -3.7, 4.6, 0, t0 + 0.6, t1, "node-c tag axl", { w: 360, dx: -10, dy: -34 });
    const m = scene(t0, t1);
    tag(m, "Province by province", "the darker from space, the fewer homes lit mainly by PLN", LX, 130, t0 + 0.3, null, { w: 520 });
    tag(m, "", "<em>Each dot: one province. Homes from the national household survey (BPS)</em>", LX, 330, t0 + 0.9, null, { w: 500 });
    src(t0, t1, "The study's count, " + F("dark_year") + " · BPS household survey, " + F("dark_year"));
  }
  {
    // the count rests on a map of where people live: three maps, three counts, as three hundred-dot grids side by side
    const t0 = at("dark.9", -0.3), t1 = at("dark.10", -0.3), g = layer(t0, t1), m = scene(t0, t1);
    const V3 = [["The study's map", "BPS counts, placed on buildings", F("dark_share"), t0 + 0.8], ["Europe's population map", "from the European Commission", F("dark_ghs"), word("dark.9", "13", -0.3)],
      ["Meta's population map", "from Meta and Columbia University", F("dark_hrsl"), word("dark.9", "20", -0.3)]];
    tag(m, "To count people", "you need a map of where they live", LX, 120, t0 + 0.3, null, { w: 760 });
    V3.forEach(([nm, by, v, t], i) => {
      const x = LX + i * 580, n = pc(v), H = hundred(g, x, 420, { kind: "dot", step: 34, acc: OPEN.dark, t0: t - 0.5, st: 0.002 });
      H.light(H.first(n), t, 0.03);
      say(g, x, 330, nm, "lbl2 ink", "start", t - 0.5); say(g, x, 368, by, "tick-s", "start", t - 0.5);
      say(g, x + 360, 470, n + "%", "big-c " + (i ? "soft" : "hot"), "start", t + 0.3);
    });
    say(g, LX, 800, "Each dot: 1% of Indonesians; bright: where no light is seen", "u-key", "start", t0 + 1.0);
    src(t0, t1, "The study's count with three population maps: BPS with Google Open Buildings; GHS-POP (European Commission); HRSL (Meta and CIESIN, Columbia University)");
  }
  {
    const { t0, t1 } = inShort("dark.10", { em: ["counted", "faint", "little"], w: 860, size: 58 });
    shortWorld(t0, t1);
  }

  // ═════════════ 5 · light not from homes ═════════════
  {
    // gas flares on an oil and gas field at night, the flat ground running to the horizon under the sky: the nearest catches and roars,
    // two more burn further off; of every hundred units of light seen over Indonesia, five are flames like these
    const t0 = V.chap("nopeople").start + 0.3, t1 = at("nopeople.3", -0.3), tF = word("nopeople.2", "flares,", -0.3), tN = word("nopeople.2", "5", -0.4);
    const SKY = addU({ kind: "skydome", r: 90, ratio: 0.9, mw: 0.5, keep: 1, t: 0, on: 1, size: 2.2, band: [0.75, -0.55, 0.1] }, t0, t1);
    const FL = addU({ kind: "model", name: "flare", x: 0, y: 0, z: 0, rot: -20, scale: 1, on: 1, fire: 0, t: 0 }, t0, t1);
    const FAR = [[-3.5, -24, 1.0, 1.1], [7.5, -15, 0.9, 2.3]].map(([x, z, sc, s2]) => addU({ kind: "model", name: "flare", x, y: 0, z, rot: 30, scale: sc, on: 1, fire: 0, t: s2 }, t0, t1));
    tick([SKY, FL, ...FAR], t0, t1);
    tl.to(FL, { fire: 1, duration: 1.2, ease: "power2.out" }, word("nopeople.1", "No.", -0.3));
    tl.to(FAR, { fire: 1, duration: 1.2, ease: "power2.out", stagger: 0.5 }, word("nopeople.1", "No.", 0.6));
    shot(t0, t1, { tx: 0, ty: 9.6, tz: 0, dist: 13, az: -28, el: 2, shiftX: 0.2, shiftY: 0.08, night: 1 });
    tl.to(U, { ty: 5.2, tz: -8, dist: 30, el: 5, az: -12, duration: at("nopeople.2", 1.5) - t0, ease: "power2.inOut" }, t0);
    tl.to(U, { az: 2, duration: t1 - at("nopeople.2", 1.5) - 0.6, ease: "sine.inOut" }, at("nopeople.2", 1.5));
    const m = scene(t0, at("nopeople.2", -0.3));
    askK(m, "nopeople.1", [0, 7], [7, 8], { y: 170, w: 760, size: 72, asize: 110, qem: ["homes"], aem: ["No"], cls: "hot" });
    const m2 = scene(at("nopeople.2", -0.3), t1), g2 = layer(at("nopeople.2", -0.3), t1), nF = pc(F("flare_share"));
    gloss(m2, "Gas flares", "burning off unwanted gas at oil and gas fields", LX, 120, tF, null, { w: 640 });
    const H = hundred(g2, LX, 330, { kind: "light", kindOf: (i) => (i < nF ? "flame" : "light"), step: 38, acc: OPEN.nopeople, t0: tN - 1.0, st: 0.004 });
    H.light(H.first(nF), tN, 0.12);
    say(g2, LX + 410, 360, "about " + nF + "%", "big-c hot", "start", tN + 0.2);
    say(g2, LX + 410, 414, "of the light seen", "small-c", "start", tN + 0.3);
    say(g2, LX + 410, 446, "over Indonesia:", "small-c", "start", tN + 0.3);
    say(g2, LX + 410, 478, "flames, not lamps", "small-c hot", "start", word("nopeople.2", "flames,", -0.2));
    say(g2, LX, 740, "Each: 1% of the light seen at night; bright: flames", "u-key", "start", tN);
    src(at("nopeople.2", -0.3), t1, "Gas flares' share of the light: the study's count, NASA Black Marble " + BM1 + ", flare sites from Elvidge & Zhizhin (2021) · illustration");
  }
  {
    // Weda Bay at night, the yearly picture of 2018 and then 2025's: the nickel park's lights come up on Central Halmahera
    const t0 = at("nopeople.3", -0.3), t1 = at("nopeople.4", -0.3), WB = D.weda, tW = word("nopeople.3", "faster", -0.3);
    reliefOn(t0, Object.assign({}, NIGHT, { night: 0.8, lightsK: 0.55, lightsMix: 0, exag: 10, camLon: WB.lon - 0.05, camLat: WB.lat - 1.9, camAlt: 1.8, tgtLon: WB.lon + 0.05, tgtLat: WB.lat + 0.05, tgtAlt: 0, fov: 34, shiftX: 0.16, shiftY: 0.04, borders: 0.3 }));
    tl.set(RL.overlay, { a: "t-bm-wb-2018", b: "t-bm-wb-2025", box: WB.box, k: 0, wipe: 0, dark: 0, rep: 1 }, t0 - 0.05);
    tl.to(RL.overlay, { k: 1, duration: 0.6 }, t0 + 0.4);
    tl.to(RL.overlay, { wipe: 1, duration: 2.0, ease: "power1.inOut" }, tW);
    tl.to(RL, { camLat: WB.lat - 1.6, camAlt: 1.55, camLon: WB.lon + 0.1, duration: t1 - t0, ease: "sine.inOut" }, t0);
    tl.to(RL.overlay, { k: 0, duration: 0.4 }, t1 - 0.4);
    reliefOff(t1 + 0.1);
    locator(scene(t0, t1), WB.lon, WB.lat, "Halmahera, North Maluku", t0 + 0.5, t1);
    const m = scene(t0, t1);
    const y18 = box(m, "datebox", "<small>Night lights over Weda Bay</small>" + D.pics.weda[0], LX, 120), y25 = box(m, "datebox", "<small>Night lights over Weda Bay</small>" + D.pics.weda[1], LX, 120);
    gsap.set([y18, y25], { autoAlpha: 0 }); tl.set(y18, { autoAlpha: 1 }, t0 + 0.3); tl.set(y18, { autoAlpha: 0 }, tW + 1.0); tl.set(y25, { autoAlpha: 1 }, tW + 1.0);
    hero(m, LX, 260, "about " + Math.round(F("halteng_times")) + " times", { pre: "Central Halmahera", sub: "as bright in " + F("halteng_y1") + " as in " + F("halteng_y0") + ": no regency's light grew faster", size: 100, color: "hot", w: 700 }, word("nopeople.3", "Central", -0.3), null);
    place("<small>Weda Bay nickel industrial park</small>", WB.lon, WB.lat, word("nopeople.3", "Weda", -0.2), t1, { w: 360 });
    src(t0, t1, "NASA Black Marble, yearly pictures " + D.pics.weda[0] + " and " + D.pics.weda[1] + " · the study's yearly light · Weda Bay park: IWIP · relief: ETOPO 2022");
  }
  {
    // boats that fish with lamps: one boat, somewhere else each night; on dark-moon nights the Java Sea holds more than a thousand
    const t0 = at("nopeople.4", -0.3), t1 = at("nopeople.5", -0.3), tC = word("nopeople.4", "dark-moon", -0.3);
    const SEA = addU({ kind: "model", name: "water", x: 0, z: 0, w: 140, d: 100, t: 0, on: 1, lampK: 1, lx: 0, ly: 0.6, lz: 0, moon: 0 }, t0, t1);
    const BOAT = addU({ kind: "model", name: "lampboat", x: 0, y: 0, z: 0, rot: 20, scale: 0.6, on: 1, glow: 1, t: 0 }, t0, tC);
    tick([SEA, BOAT], t0, t1);
    const spots = [[0, 0], [-5, 3], [5, -2], [-3, -5], [6, 3]], tN0 = t0 + 0.4, dN = (tC - tN0) / spots.length;
    spots.forEach(([x, z], i) => { const tn = tN0 + i * dN; tl.set(BOAT, { x, z }, tn); tl.set(SEA, { lx: x, lz: z }, tn); tl.fromTo(BOAT, { on: 0.2 }, { on: 1, duration: Math.min(0.15, dN * 0.4), immediateRender: false }, tn); });
    tl.set(SEA, { lampK: 0 }, tC);
    const FLEET = addU({ kind: "lights", n: F("boats_dark_moon"), w: 76, d: 44, x: 0, y: 0.06, z: -4, seed: 23, size: 1.5, color: 0xffd9a0, k: 0, t: 0, on: 1 }, tC, t1);
    tick([FLEET], tC, t1);
    tl.to(FLEET, { k: 1, duration: 2.2, ease: "power1.inOut" }, word("nopeople.4", "counted", -0.6));
    shot(t0, t1, { tx: 0, ty: 0.3, tz: 0, dist: 21, az: 0, el: 52, shiftX: 0.16, shiftY: 0.02, night: 1 });
    tl.to(U, { az: 6, duration: tC - t0, ease: "sine.inOut" }, t0);
    tl.to(U, { ty: 0, tz: -4, dist: 62, el: 42, az: 0, shiftY: -0.03, duration: 2.4, ease: "power2.inOut" }, tC);
    const m = scene(t0, tC), m2 = scene(tC, t1);
    tag(m, "One lamp-fishing boat", "somewhere else each night", LX, 150, t0 + 0.3, null, { w: 560, cls: "amber" });
    hero(m2, LX, 130, nf(F("boats_dark_moon")), { pre: "Dark-moon nights", sub: "lit fishing boats counted in the Java Sea (average, " + F("boats_text").match(/Over (\d{4})-(\d{4})/).slice(1).join(" to ") + ")", size: 110, color: "hot", w: 640, cls: "backed" }, word("nopeople.4", "thousand", -0.4), null);
    tag(m2, "", "<em>Each light here: one boat; their places are drawn, not mapped</em>", LX, 470, word("nopeople.4", "thousand", 0.4), null, { w: 600 });
    src(t0, t1, "Boats: Lumban-Gaol et al. (2019), from satellite data · illustration");
  }
  {
    const { t0, t1 } = inShort("nopeople.5", { em: ["not", "always", "gas", "flames."], w: 860 });
    shortWorld(t0, t1);
  }

  // ═════════════ 6 · the lost Milky Way ═════════════
  {
    // where did it go? Of every hundred Indonesians, about 32 can no longer see it from home
    const t0 = V.chap("stars").start + 0.3, t1 = at("stars.2", -0.3), g = layer(t0, t1), m = scene(t0, t1), n = pc(F("mw_lost_last"));
    askK(m, "stars.1", [0, 6], [6, 19], { y: 170, w: 900, size: 72, asize: 54, qem: ["Milky", "Way"], aem: ["32", "gone"], cls: "violet" });
    const H = hundred(g, 1180, 200, { kind: "dot", step: 52, acc: OPEN.stars, t0: t0 + 0.3, st: 0.004 });
    H.light(H.first(n), word("stars.1", "32", -0.1), 0.03);
    say(g, 1180, 750, "Each dot: 1% of Indonesians", "u-key", "start", t0 + 0.6);
    say(g, 1180, 788, n + " no longer see the Milky Way from home", "u-key violet-t", "start", word("stars.1", "gone", -0.2));
    src(t0, t1, "The study's sky map, " + F("map_last") + ", from NASA Black Marble, calibrated on the world atlas of the night sky (Falchi et al. 2016)");
  }
  {
    // light that goes up does not vanish: the air sends it back down, and the sky glows over the town
    const t0 = at("stars.2", -0.3), t1 = at("stars.3", -0.3), tB = word("stars.2", "scatters", -0.2);
    const SKY = addU({ kind: "skydome", r: 90, ratio: 0, mw: 1, keep: 1, t: 0, on: 1, size: 2.4, band: [0.75, -0.55, 0.1] }, t0, t1);
    const TOWN = addU({ kind: "village", n: 30, cols: 6, gap: 2.4, x: 0, z: -2, seed: 17, lit: 1, kits: [], outK: 0, t: 0 }, t0, t1);
    const LAMPS = [[-4.2, 3.4], [0.4, 3.6], [5.0, 3.4]].map(([x, z]) => addU({ kind: "model", name: "streetlamp", x, y: 0, z, rot: 180, scale: 1, on: 1, shield: 0, warm: 0.25, lit: 1 }, t0, t1));
    const PH = LAMPS.map((L, i) => addU({ kind: "photons", n: 260, seed: 40 + i, src: [L.x, 4.1, L.z - 1.0], speed: 3.2, period: 4.2, cone: 0.6, size: 0.24, scatter: 0, t: 0, on: 0 }, t0, t1));
    tick([SKY, TOWN, ...PH], t0, t1);
    tl.to(PH, { on: 1, duration: 0.6, stagger: 0.15 }, word("stars.2", "shines", -0.2));
    tl.to(PH, { scatter: 0.75, duration: 1.4, ease: "power1.inOut" }, tB);
    tl.to(SKY, { ratio: 4.5, mw: 0.25, duration: 3.4, ease: "power1.inOut" }, tB + 0.6);
    shot(t0, t1, { tx: 0, ty: 4.5, tz: -2, dist: 24, az: 0, el: -6, fov: 34, shiftY: -0.14, night: 1 }, { ty: 5.3, el: -8, dist: 23 });
    const m = scene(t0, t1);
    gloss(m, "Skyglow", "the sky lit by light that the air sends back down", LX, 140, word("stars.2", "skyglow.", -0.4), null, { w: 620 });
    src(t0, t1, "Illustration");
  }
  {
    // the sky over Mount Rinjani with no artificial light; then the glow of distant towns added in the measured steps, against the
    // natural sky's own glow: at 8% the sky counts as polluted; at about four times, the Milky Way is gone
    const t0 = at("stars.3", -0.3), t1 = at("stars.6", -0.3), LV = D.sky.levels;
    const tS = [t0, word("stars.4", "8", -0.3), word("stars.5", "four", -0.4), word("stars.5", "four", 0.3), word("stars.5", "times", 0.4)];
    const m = scene(t0, t1, "zoom"), fr = box(m, "photo fullsky", "", 0, 0, 1920); fr.style.height = "1080px";
    tl.set(fr, { autoAlpha: 1 }, t0 - 0.01);
    const ims = LV.slice(0, 5).map((lv, i) => { const im = el("img", "", fr); im.src = lv.src; if (i) gsap.set(im, { opacity: 0 }); return im; });
    ims.forEach((im, i) => { if (i) tl.to(im, { opacity: 1, duration: i === 1 ? 1.2 : 0.6, ease: "power1.inOut" }, tS[i]); });
    tl.fromTo(ims, { scale: 1.0 }, { scale: 1.08, duration: t1 - t0, ease: "none" }, t0);
    const g = overlay(m);
    tag(m, "Lombok", "The night sky over Mount Rinjani, photographed in " + F("rinjani_photo_year"), LX, 120, word("stars.3", "Rinjani,", -0.2), word("stars.3", "Now", -0.2), { w: 600 });
    // the glow added, against the natural sky's own: one block is the natural sky; the bar is what towns add
    const MX = LX, MY = 700, U1 = 110, nat = svgEl("g", {}, g);
    on(nat, word("stars.3", "Now", -0.2), null, { in: 0.4 });
    block(nat, MX, MY, U1, 34, "cy", { depth: 6 }); T(nat, MX, MY - 16, "the natural sky's own glow", "sh-lab", "start");
    on(T(g, MX, MY + 76, "glow added by distant towns", "sh-lab amber-t", "start"), word("stars.3", "add", -0.1), null, { in: 0.4 });
    const bar = svgEl("rect", { x: MX, y: MY + 88, width: U1 * LV[4].ratio, height: 34, rx: 4, class: "glowbar" }, g);
    V.origin(bar, MX + " " + (MY + 105));
    tl.fromTo(bar, { scaleX: 0 }, { scaleX: LV[1].ratio / LV[4].ratio, duration: 1.2, ease: "power2.out" }, tS[1]);
    tl.to(bar, { scaleX: LV[2].ratio / LV[4].ratio, duration: 0.6 }, tS[2]);
    tl.to(bar, { scaleX: LV[3].ratio / LV[4].ratio, duration: 0.6 }, tS[3]);
    tl.to(bar, { scaleX: 1, duration: 0.9, ease: "power2.out" }, tS[4]);
    for (let k = 1; k <= 3; k++) { const x = MX + U1 * (k + 1), tk = svgEl("line", { x1: x, x2: x, y1: MY + 82, y2: MY + 128, class: "glowtick" }, g); on(tk, tS[2], null, { in: 0.3 }); }
    const LT = MX + U1 * LV[4].ratio + 46, lv1 = box(m, "lvl-tag", "<b>" + pc(F("level_polluted")) + "%</b> of the natural sky's glow: <em>counts as polluted</em>", LT, MY + 84, 700);
    on(lv1, tS[1] + 0.6, tS[2], { y: 8 });
    const lv4 = box(m, "lvl-tag", "<b>about " + Math.round(F("level_mw")) + " times</b> the natural sky: <em>the Milky Way is gone</em>", LT, MY + 84, 700);
    on(lv4, word("stars.5", "Milky", -0.3), null, { y: 8 });
    const pcr = box(m, "pcred photo-cred", D.sky.credit, 110, 836, 1700); pcr.style.textAlign = "right";   // (over the photo: the charts layer is under it)
  }
  {
    // the night sky's brightness over Indonesia: the study's map for 2014, made the same way as the world atlas, then 2025
    const t0 = at("stars.6", -0.3), t1 = at("stars.8", -0.3), tW = word("stars.7", "2025.", -0.4), MP = D.sky.maps;
    reliefOn(t0, Object.assign({}, NIGHT, WIDE, { night: 1, lightsK: 0.12, exag: 12, shiftX: 0.18, borders: 0.25 }));
    tl.set(RL.overlay, { a: "t-sky-2014", b: "t-sky-2025", box: MP.box, k: 0, wipe: 0, dark: 0.6, rep: 0 }, t0 - 0.05);
    tl.to(RL.overlay, { k: 1, duration: 1.0 }, word("stars.6", "atlas", -0.3));
    tl.to(RL.overlay, { wipe: 1, duration: 2.4, ease: "power1.inOut" }, tW);
    tl.to(RL, { camLon: 119.2, duration: t1 - t0, ease: "sine.inOut" }, t0);
    svgEl("rect", { x: 0, y: 60, width: 1000, height: 840, fill: "url(#g-panel)" }, layer(t0, t1));
    const m = scene(t0, t1), g = layer(t0, at("stars.7", -0.3)), nA = Math.round(F("atlas_polluted"));
    const y14 = box(m, "datebox", "<small>The study's model of the night sky</small>" + F("map_first"), 1180, 120), y25 = box(m, "datebox", "<small>The study's model of the night sky</small>" + F("map_last"), 1180, 120);
    gsap.set([y14, y25], { autoAlpha: 0 }); tl.set(y14, { autoAlpha: 1 }, word("stars.6", "atlas", 0)); tl.set(y14, { autoAlpha: 0 }, tW + 1.2); tl.set(y25, { autoAlpha: 1 }, tW + 1.2);
    on(skyKey(m, 1180, 520, 660), word("stars.6", "atlas", 0.4), null, { y: 10 });
    hero(m, LX, 110, nA + "%", { pre: "A world atlas, " + F("atlas_year"), sub: "of Indonesians under polluted skies", size: 100, color: "violet", w: 660 }, word("stars.6", "83", -0.4), at("stars.7", -0.3));
    const H = hundred(g, LX, 400, { kind: "dot", step: 36, acc: OPEN.stars, t0: word("stars.6", "83", -0.8), st: 0.004 });
    H.light(H.first(nA), word("stars.6", "83", -0.2), 0.01);
    say(g, LX, 784, "Each dot: 1% of Indonesians", "u-key", "start", word("stars.6", "83", 0));
    // the study's own maps, 2014 and 2025: who cannot see the Milky Way from home
    const t7 = at("stars.7", -0.3), g7 = layer(t7, t1), nF = pc(F("mw_lost_first")), nL = pc(F("mw_lost_last"));
    tag(m, "The study's maps", "who cannot see the Milky Way from home", LX, 120, t7 + 0.2, null, { w: 640, cls: "violet" });
    [[F("map_first"), nF, LX, word("stars.7", "20", -0.3, 3)], [F("map_last"), nL, LX + 400, word("stars.7", "32", -0.3)]].forEach(([yr, n, x, t]) => {
      const A = hundred(g7, x, 330, { kind: "dot", step: 34, acc: OPEN.stars, t0: t7 + 0.4, st: 0.003 });
      A.light(A.first(n), t, 0.02);
      say(g7, x, 312, String(yr), "lbl2 ink", "start", t7 + 0.4);
      say(g7, x, 714, n + "% cannot see it", "small-c violet-t", "start", t + 0.2);
    });
    say(g7, LX, 760, "Each dot: 1% of Indonesians", "u-key", "start", t7 + 0.6);
    src(t0, t1, "Skies: the study's model, calibrated on the world atlas of the night sky (Falchi et al. 2016), from NASA Black Marble " + F("map_first") + " and " + F("map_last"));
  }
  {
    // measured on the ground: Timau's sky nearly as dark as nature makes it, Bosscha's several times brighter; on the study's map,
    // two flat bars on one scale (the natural sky is one unit)
    const t0 = at("stars.8", -0.3), t1 = at("stars.9", -0.3), STS = D.sky.sites, HK = 0.5;
    const tT = word("stars.8", "Timau,", -0.3), tB = word("stars.8", "Bosscha", -0.3);
    tl.set(RL.overlay, { a: "t-sky-2025", b: "t-sky-2025", wipe: 0 }, t0);
    tl.to(RL.overlay, { k: 0.55, duration: 0.8 }, t0);
    tl.to(RL, { camLon: 115.8, camLat: -22.5, camAlt: 13, tgtLon: 115.8, tgtLat: -8.4, tgtAlt: 0.3, shiftX: 0.0, shiftY: 0.13, duration: 2.4, ease: "sine.inOut" }, t0);
    tl.to(RL, { camLon: 115.5, duration: t1 - t0 - 2.4, ease: "sine.inOut" }, t0 + 2.4);
    tl.to(RL.overlay, { k: 0, duration: 0.6 }, t1 - 0.6);
    reliefOff(t1 + 0.1);
    place("<small>Mount Timau, East Nusa Tenggara</small>", STS.Timau.lon, STS.Timau.lat, tT, t1, { w: 380, left: true, dy: -30 });
    place("<small>Bosscha Observatory, near Bandung</small>", STS.Bosscha.lon, STS.Bosscha.lat, tB, t1, { w: 340, dy: -30 });
    const m = scene(t0, t1), g = layer(t0, t1);
    tag(m, "Measured on the ground, and on the study's map", "which sky is darker", LX, 120, t0 + 0.4, null, { w: 640 });
    // the two skies on the study's map, as flat bars on one scale: the natural sky is one unit
    const BX = 1060, BW = 44, ys = [236, 360, 484], tM = word("stars.8", "more", -0.2);
    say(g, BX, 186, "How bright the night sky is, against the natural sky", "sh-lab", "start", tT);
    [["Mount Timau, on the study's map", F("timau_times"), tT + 0.3, "nearly as dark as nature makes it", "cy"],
     ["Bosscha Observatory, on the study's map", F("bosscha_times"), tB + 0.3, "about " + Math.round(F("bosscha_times")) + " times the natural sky", "amber"]].forEach(([nm, v, t, val, cls], i) => {
      say(g, BX, ys[i] - 12, nm, "lbl2 ink", "start", t - 0.3);
      hb(g, BX, ys[i], BW * v, 36, cls, t, 0.9, { depth: 6, plain: true });
      say(g, BX, ys[i] + 74, val, "sh-val " + (cls === "cy" ? "cy" : "amber"), "start", t + 0.6);
    });
    // the observatory's own meters (Herdiwijaya et al. 2020): a range, its darkest reading solid, its brightest the faint end
    const lo = F("bosscha_meter_lo"), hi = F("bosscha_meter_hi");
    say(g, BX, ys[2] - 12, "Bosscha, on the observatory's own meters", "lbl2 ink", "start", tM - 0.3);
    on(svgEl("rect", { x: BX, y: ys[2], width: BW * hi, height: 36, rx: 4, class: "meter-range" }, g), tM + 0.5, null, { in: 0.5 });
    hb(g, BX, ys[2], BW * lo, 36, "amber", tM, 0.9, { depth: 6, plain: true });
    say(g, BX, ys[2] + 74, "about " + Math.round(lo) + " to " + Math.round(hi) + " times", "sh-val amber", "start", tM + 0.6);
    const nx = BX + BW, nt = svgEl("line", { x1: nx, x2: nx, y1: 214, y2: 576, class: "glowtick nat" }, g); on(nt, tT + 0.8, null, { in: 0.4 });
    say(g, nx, 608, "the natural sky", "tick-s", "middle", tT + 0.8);
    src(t0, t1, "The study's sky map, " + F("map_last") + " · ground: Timau, Priyatikanto et al. (2023); Bosscha, Herdiwijaya et al. (2020) · relief: ETOPO 2022");
  }
  {
    // the sky losing its stars: Orion high; people's star counts show skies brightening by 9.6% a year; at that pace a child's sky at
    // 18 holds about 40% of the stars it held at birth
    const t0 = at("stars.9", -0.3), t1 = at("stars.11", -0.3), tA = word("stars.10", "child", -0.2), tE = word("stars.10", "born.", 0.2);
    const SKY = addU({ kind: "skydome", r: 90, ratio: 0.25, mw: 0.9, keep: 1, orion: [0, 33, 1], oBright: 1.35, lines: 0, belt: 0, t: 0, on: 1, size: 2.6, band: [0.95, 0.15, 0.27] }, t0, t1);
    tick([SKY], t0, t1);
    tl.to(SKY, { lines: 1, duration: 1.0 }, t0 + 0.8);
    tl.to(SKY, { keep: F("stars_left") / 100, ratio: 1.6, mw: 0.35, duration: tE - tA, ease: "power1.inOut" }, tA);
    shot(t0, t1, { tx: 0, ty: 30, tz: -50, dist: 57.5, az: 0, el: -29.6, fov: 40, shiftX: 0.2, night: 1 }, { az: 3 });
    const m = scene(t0, at("stars.10", -0.3));
    hero(m, LX, 140, "+" + F("stars_pct") + "%", { pre: "Skies brightening", sub: "a year, by star counts sent in by people, mostly in Europe and North America", size: 110, color: "hot", w: 680 }, word("stars.9", "9.6", -0.4), null);
    const t2 = at("stars.10", -0.3), m2 = scene(t2, t1), g2 = layer(t2, t1), nL = Math.round(F("stars_left"));
    const H = hundred(g2, LX, 300, { kind: "star", step: 42, acc: OPEN.stars, t0: t2 + 0.2, st: 0.003 });
    H.light(H.first(100), t2 + 0.3, 0.002);
    H.dim(H.range(nL, 100), tA + 0.4, 0.035);
    tag(m2, "At " + F("stars_age"), "a child there would see only about " + nL + "% of the stars they could see at birth", LX, 120, word("stars.10", "18,", -0.3), null, { w: 760 });
    say(g2, LX, 760, "Each star: 1% of the stars seen at birth", "u-key", "start", t2 + 0.4);
    src(t0, t1, "Star counts: Kyba et al. (2023), 2011 to 2022 · illustration");
  }
  {
    const { t0, t1 } = inShort("stars.11", { em: ["no", "longer", "growing."], w: 860 });
    shortWorld(t0, t1);
  }

  // ═════════════ 7 · what the light does ═════════════
  // a sea turtle, seen from above: a domed shell with its plates, a head, four flippers
  const turtle = (g, x, y, s, lit) => {
    const o = svgEl("g", { transform: "translate(" + x + " " + y + ")", class: "turtle" + (lit ? " lit" : "") }, g), t = svgEl("g", { transform: "scale(" + s + ")" }, o);
    [[-17, -12, -38, -26], [17, -12, 38, -26], [-15, 14, -30, 26], [15, 14, 30, 26]].forEach(([x0, y0, x1, y1]) => svgEl("path", { d: "M" + x0 + " " + y0 + "Q" + (x1 * 0.9) + " " + (y0 - 2) + " " + x1 + " " + y1 + "Q" + (x0 * 1.1) + " " + (y1 * 0.6) + " " + x0 + " " + (y0 + 6) + "Z", class: "t-fl" }, t));
    svgEl("ellipse", { cx: 0, cy: -28, rx: 8, ry: 9, class: "t-hd" }, t);
    svgEl("ellipse", { cx: 0, cy: 0, rx: 20, ry: 25, class: "t-sh" }, t);
    svgEl("path", { d: "M0 -16L9 -6L6 8L0 14L-6 8L-9 -6Z M0 -16V-24 M9 -6L18 -10 M-9 -6L-18 -10 M6 8L15 14 M-6 8L-15 14", class: "t-pl" }, t);
    return o;
  };
  {
    // a beach at night under a glowing sky: hatchlings leave their nests for the sea, then turn toward the lamp behind the beach
    const t0 = V.chap("harm").start + 0.3, t1 = at("harm.3", -0.3), tL = word("harm.2", "lights", -0.3), tH = at("harm.2", 0.2);
    const SKY = addU({ kind: "skydome", r: 90, ratio: 2.6, mw: 0.3, keep: 1, t: 0, on: 1, size: 2.2, band: [0.75, -0.55, 0.1] }, t0, t1);
    const SAND = addU({ kind: "model", name: "sand", x: 0, y: 0, z: 0, w: 44, d: 14, on: 1, t: 0 }, t0, t1);
    const SEA = addU({ kind: "model", name: "water", x: 0, z: 37, w: 120, d: 60, t: 0, on: 1, lampK: 0, moon: 0.6 }, t0, t1);
    const HOUSES = addU({ kind: "village", n: 5, cols: 5, gap: 3.4, x: 1, z: -9.5, seed: 29, lit: 1, kits: [], outK: 0, t: 0 }, t0, t1);
    addU({ kind: "model", name: "streetlamp", x: 2.2, y: 0, z: -6.2, rot: 0, scale: 1, on: 1, shield: 0, warm: 0.2, lit: 1 }, t0, t1);
    const HT = addU({ kind: "hatchlings", n: 27, nests: [[-5.2, 1.6], [-1.0, 2.2], [3.4, 1.2]], shore: 6.9, lx: 2.2, lz: -5.2, lure: 0, t: 0, on: 1, seed: 3, size: 4.2 }, t0, t1);
    tick([SKY, SAND, SEA, HOUSES], t0, t1);
    tl.fromTo(HT, { t: 0 }, { t: t1 - tH, duration: t1 - tH, ease: "none", immediateRender: false }, tH);
    tl.to(HT, { lure: 1, duration: 1.0, ease: "power1.inOut" }, tL);
    shot(t0, t1, { tx: -0.6, ty: 0.5, tz: 3.6, dist: 12, az: 24, el: 12, fov: 36, shiftX: 0.16, shiftY: 0.04, night: 1 }, { az: 16, dist: 11, el: 13 });
    const m = scene(t0, at("harm.2", -0.3));
    askK(m, "harm.1", [0, 5], [5, 9], { y: 170, w: 760, size: 76, qem: ["harm"], aem: ["wildlife"], cls: "good" });
    tag(m, "For people", "a link, not proof", LX, 430, word("harm.1", "For", -0.2), null, { w: 600, cls: "amber big-tag" });
    // six of the world's seven species of sea turtle live in Indonesian waters
    const t2 = at("harm.2", -0.3), m2 = scene(t2, t1), g2 = layer(t2, t1);
    for (let i = 0; i < F("turtle_world"); i++) { const lit = i < F("turtle_species"), tt = turtle(g2, LX + 40 + i * 92, 210, 1.25, lit); pop(tt, word("harm.2", lit ? "Six" : "seven", -0.2) + (lit ? i * 0.1 : 0), { from: 0.3 }); }
    say(g2, LX, 312, F("turtle_species") + " of the world's " + F("turtle_world") + " sea turtle species", "lbl2 ink", "start", word("harm.2", "species", -0.2));
    say(g2, LX, 348, "live in Indonesian waters", "lbl2", "start", word("harm.2", "species", 0));
    tag(m2, "", "Turtles avoid nesting on lit beaches; hatchlings die when lights draw them away from the sea", LX, 420, word("harm.2", "Turtles", -0.2), null, { w: 640, cls: "small-tag" });
    src(t0, t1, "Turtles: Indonesia's marine affairs and fisheries ministry (KKP); the Convention on Migratory Species · illustration");
  }
  {
    // insects round a bare street lamp; about 33 of every hundred die before morning
    const t0 = at("harm.3", -0.3), t1 = at("harm.4", -0.3), n = F("insects_pct");
    const SKY = addU({ kind: "skydome", r: 90, ratio: 1.2, mw: 0.5, keep: 1, t: 0, on: 1, size: 2.2, band: [0.75, -0.55, 0.1] }, t0, t1);
    addU({ kind: "model", name: "streetlamp", x: 0, y: 0, z: 0, rot: 0, scale: 1, on: 1, shield: 0, warm: 0.1, lit: 1 }, t0, t1);
    const SW = addU({ kind: "swarm", n: 360, c: [0, 4.06, 1.0], t: 0, fallen: 0, on: 1, seed: 21 }, t0, t1);
    tick([SKY, SW], t0, t1);
    tl.to(SW, { fallen: n / 100, duration: 2.4, ease: "power1.in" }, word("harm.3", "die", -0.4));
    shot(t0, t1, { tx: 0, ty: 3.6, tz: 1.0, dist: 10, az: 24, el: 4, fov: 32, shiftX: 0.16, night: 1 }, { az: 10, ty: 3.0, dist: 11, el: 8 });
    const m = scene(t0, t1), g = layer(t0, t1);
    const H = hundred(g, LX, 320, { kind: "moth", step: 36, acc: OPEN.harm, t0: t0 + 0.3, st: 0.004 });
    H.light(H.first(n), word("harm.3", "die", -0.2), 0.03);
    hero(m, LX, 120, "about " + n + "%", { sub: "of the insects drawn to a lamp die before morning (a rough estimate)", size: 84, color: "hot", w: 680 }, word("harm.3", "33", -0.4), null);
    say(g, LX, 720, "Each moth: 1% of the insects at a lamp; bright: the ones that die", "u-key", "start", t0 + 0.6);
    src(t0, t1, "Insects: Owens et al. (2020), from earlier work, among it Eisenbeis (2006) · illustration");
  }
  {
    // two meadows at night, one under a street lamp: 62% fewer visits from the moths and other night-flying pollinators
    const t0 = at("harm.4", -0.3), t1 = at("harm.5", -0.3), n = F("pollination_pct");
    const SKY = addU({ kind: "skydome", r: 90, ratio: 0.8, mw: 0.6, keep: 1, t: 0, on: 1, size: 2.2, band: [0.75, -0.55, 0.1] }, t0, t1);
    const LIT = addU({ kind: "meadow", n: 240, w: 6, d: 4.2, x: -4.2, z: 0, seed: 13, nm: 13, moths: 1 - n / 100, t: 0, on: 1 }, t0, t1);
    const DRK = addU({ kind: "meadow", n: 240, w: 6, d: 4.2, x: 4.2, z: 0, seed: 14, nm: 13, moths: 1, t: 0, on: 1 }, t0, t1);
    addU({ kind: "model", name: "streetlamp", x: -4.2, y: 0, z: -2.6, rot: 0, scale: 1, on: 1, shield: 0.6, warm: 0.1, lit: 1 }, t0, t1);
    tick([SKY, LIT, DRK], t0, t1);
    shot(t0, t1, { tx: 0, ty: 1.8, tz: 0, dist: 17, az: 0, el: 16, fov: 30, shiftX: 0.18, shiftY: 0.04, night: 1 }, { az: 5, dist: 16 });
    lab("under a street lamp", -4.2, 0, 2.2, at("harm.4", 1.6), t1, "node-c tag amber", { w: 260, dy: 14 });
    lab("dark", 4.2, 0, 2.2, at("harm.4", 1.8), t1, "node-c tag", { w: 120, dy: 14 });
    const m = scene(t0, t1), g = layer(t0, t1);
    const H = hundred(g, LX, 330, { kind: "moth", step: 36, acc: OPEN.harm, t0: t0 + 0.3, st: 0.004 });
    H.light(H.first(n), word("harm.4", "fewer", -0.4), 0.012);
    hero(m, LX, 120, n + "% fewer", { pre: "In Switzerland", sub: "visits from night-flying pollinators to meadows under street lamps", size: 84, color: "good", w: 700 }, word("harm.4", "62", -0.4), null);
    say(g, LX, 730, "Each moth: 1% of the visits to a dark meadow", "u-key", "start", t0 + 0.6);
    say(g, LX, 762, "bright: the visits lost under street lamps", "u-key", "start", word("harm.4", "fewer", 0));
    src(t0, t1, "Pollinators: Knop et al. (2017), an experiment in the Bernese Prealps · illustration");
  }
  {
    // for people: a city at night; bright light outdoors at night is linked with a slightly higher risk of breast cancer, a link,
    // not proof (the risk for the women with the most outdoor light, against those with the least)
    const t0 = at("harm.5", -0.3), t1 = at("harm.6", -0.3);
    spaceOn(t0, { camLon: 112, camLat: -14, camDist: 1.9, lookLon: 110, lookLat: -7, lookR: 0.6, sunLon: NIGHTSUN(110), shiftX: 0.26, clouds: 0.25 });
    tl.to(SP, { camLon: 109, cloudShift: 0.004, duration: t1 - t0, ease: "sine.inOut" }, t0);
    spaceOff(t1 + 0.1);
    const m = scene(t0, t1), g = layer(t0, t1), BASE = 640, HK = 300;
    wash(g, 40, 90, 900, 760);
    tag(m, "For people", "bright light outdoors at night is linked with a slightly higher risk of breast cancer", LX, 120, word("harm.5", "bright", -0.3), null, { w: 760 });
    vb(g, LX + 30, BASE, 120, HK, "steel", word("harm.5", "slightly", -0.6), 0.7, { depth: 10 });
    vb(g, LX + 260, BASE, 120, HK * F("health_rr"), "amber", word("harm.5", "higher", -0.2), 0.8, { depth: 10 });
    say(g, LX + 90, BASE + 36, "the least light", "tick-s", "middle", word("harm.5", "slightly", -0.4));
    say(g, LX + 320, BASE + 36, "the most light", "tick-s", "middle", word("harm.5", "higher", 0));
    say(g, LX + 440, BASE - HK * F("health_rr") + 26, "about " + F("health_more_pct") + "% higher risk", "small-c hot", "start", word("harm.5", "risk", 0));
    // the range the review gives it (95% confidence): from 6% to 18% higher, as a bar across the top of the second block
    const eb = svgEl("g", { class: "errbar" }, g), ex = LX + 320, lo = BASE - HK * (1 + F("health_lo") / 100), hi = BASE - HK * (1 + F("health_hi") / 100);
    svgEl("line", { x1: ex, x2: ex, y1: lo, y2: hi }, eb); svgEl("line", { x1: ex - 22, x2: ex + 22, y1: lo, y2: lo }, eb); svgEl("line", { x1: ex - 22, x2: ex + 22, y1: hi, y2: hi }, eb);
    on(eb, word("harm.5", "risk", 0.4), null, { in: 0.4 });
    say(g, LX + 440, BASE - HK * F("health_rr") + 62, "likely between " + F("health_lo") + "% and " + F("health_hi") + "% higher", "small-c", "start", word("harm.5", "risk", 0.5));
    say(g, LX + 30, BASE + 74, "Risk of breast cancer, women with the least and the most outdoor light at night", "u-key", "start", word("harm.5", "higher", 0.3));
    tag(m, "", "A link, not proof", LX + 440, BASE - 130, word("harm.5", "link,", -0.2), null, { w: 360, cls: "amber big-tag" });
    src(t0, t1, "Health: Lai et al. (2021), a review of 14 studies · Java at night: NASA Black Marble");
  }
  {
    const { t0, t1 } = inShort("harm.6", { em: ["turtles,", "insects", "pollinators.", "link,"], w: 860 });
    shortWorld(t0, t1);
  }

  // ═════════════ 8 · rules for the night ═════════════
  {
    // is anything protecting the night sky? Indonesia at night from orbit: no national rule
    const t0 = V.chap("rules").start + 0.3, t1 = at("rules.2", -0.3);
    spaceOn(t0, { camLon: 124, camLat: -1, camDist: 3.1, lookLon: 118, lookLat: -2, sunLon: NIGHTSUN(118), shiftX: 0.24, clouds: 0.35 });
    tl.to(SP, { camLon: 116, cloudShift: 0.006, duration: t1 - t0, ease: "sine.inOut" }, t0);
    spaceOff(t1 + 0.2);
    const m = scene(t0, t1);
    askK(m, "rules.1", [0, 6], [6, 16], { y: 150, w: 900, size: 72, asize: 58, qem: ["protecting"], aem: ["no", "national"], cls: "hot" });
    gloss(m, "Light pollution", "polusi cahaya, in Indonesian", LX, 380, word("rules.1", "light", -0.2), null, { w: 600 });
    src(t0, t1, "Bosscha Observatory's head, 2023 (detikJabar); none found since · Earth at night: NASA Black Marble");
  }
  {
    // the Bosscha Observatory on its hill: since 2016 the lamps round it must be shielded; then one night in 2024 a venue's
    // searchlights sweep the sky while the telescope is out
    const t0 = at("rules.2", -0.3), t1 = at("rules.4", -0.3), tS = word("rules.2", "shielded,", -0.5), tL = word("rules.3", "searchlights", -0.4);
    const SKY = addU({ kind: "skydome", r: 90, ratio: 2.2, mw: 0.3, keep: 1, t: 0, on: 1, size: 2.2, band: [0.75, -0.55, 0.1] }, t0, t1);
    addU({ kind: "model", name: "hill", x: 0, y: 0, z: 0, r: 14, h: 3.2, seed: 9, on: 1 }, t0, t1);
    const OBS = addU({ kind: "model", name: "observatory", x: 0, y: 3.05, z: 0, rot: 0, scale: 0.8, big: 0, az: 0.9, open: 0, glow: 1, on: 1 }, t0, t1);
    const TOWN = addU({ kind: "village", n: 40, cols: 10, gap: 2.4, x: 1, z: 18, seed: 31, lit: 1, kits: [], outK: 0, t: 0 }, t0, t1);
    const LAMPS = [[-5.6, 2.2], [5.4, -2.6], [2.4, 5.4], [-3.4, -5.0]].map(([x, z]) => addU({ kind: "model", name: "streetlamp", x, y: 2.05, z, rot: (Math.atan2(-x, -z) * 180) / Math.PI, scale: 0.7, on: 1, shield: 0, warm: 0.2, lit: 1 }, t0, t1));
    const SL = addU({ kind: "model", name: "searchlight", x: -6, y: 0, z: -9, rot: 0, scale: 1.2, on: 0, t: 0 }, t0, t1);
    tick([SKY, TOWN, SL], t0, t1);
    tl.to(LAMPS, { shield: 1, warm: 0.7, duration: 1.0, ease: "power2.inOut", stagger: 0.15 }, tS);
    tl.to(OBS, { open: 1, duration: 1.2, ease: "power1.inOut" }, at("rules.3", -0.4));
    tl.to(SL, { on: 1, duration: 0.6 }, tL);
    tl.to(SKY, { ratio: 3.6, duration: 1.2 }, tL);
    shot(t0, t1, { tx: 0, ty: 3.6, tz: 2, dist: 31, az: -24, el: 10, fov: 32, shiftX: 0.16, shiftY: 0.02, night: 1 });
    tl.to(U, { az: -6, dist: 17, ty: 4.2, tz: 0.5, el: 12, duration: tS - t0 + 1.2, ease: "sine.inOut" }, t0);
    tl.to(U, { az: 14, dist: 28, tx: -2.5, ty: 7.5, tz: 0, el: 5, duration: 2.4, ease: "sine.inOut" }, at("rules.3", -0.4));
    tl.to(U, { az: 20, duration: t1 - at("rules.3", 2.0) - 0.6, ease: "sine.inOut" }, at("rules.3", 2.0));
    lab(lead(-330, -170, 300) + "the telescope, looking out", 0, 4.7, 0, at("rules.3", 2.2), t1, "node-c tag", { w: 300, dx: -330, dy: -170 });
    lab("Bosscha Observatory", 0, 5.4, 0, at("rules.2", 0.6), at("rules.3", -0.3), "node-c tag", { w: 260, dx: 60, dy: -40 });
    const m = scene(t0, at("rules.3", -0.3));
    tag(m, "West Java's rule, " + F("wj_enacted"), "around the Bosscha Observatory, near Bandung: outdoor lamps shielded, searchlights banned", LX, 130, at("rules.2", 0.2), null, { w: 640 });
    gloss(m, "Shielded", "covered, so the light points down and not into the sky", LX, 360, word("rules.2", "shielded,", -0.2), null, { w: 600 });
    const m3 = scene(at("rules.3", -0.3), t1);
    tag(m3, F("searchlight_night"), "searchlights from one entertainment venue ruined almost all of that night's data from the telescope", LX, 130, word("rules.3", "2024,", -0.3), null, { w: 640, cls: "amber" });
    src(t0, t1, "West Java Regional Regulation 2/2016 · detikJabar, 18 July 2024 · illustration");
  }
  {
    // Mount Timau under a far darker sky: a new telescope with a 3.8-metre mirror; around it, a dark-sky park, still a plan
    const t0 = at("rules.4", -0.3), t1 = at("rules.5", -0.3), tP = word("rules.4", "dark-sky", -0.3);
    const SKY = addU({ kind: "skydome", r: 90, ratio: 0.03, mw: 1, keep: 1, t: 0, on: 1, size: 2.6, band: [0.6, -0.6, 0.5] }, t0, t1);
    addU({ kind: "model", name: "hill", x: 0, y: 0, z: 0, r: 15, h: 6.2, seed: 13, color: 0x2a332a, on: 1 }, t0, t1);
    const OBS = addU({ kind: "model", name: "observatory", x: 0, y: 6.1, z: 0, rot: 0, scale: 0.8, big: 1, az: 2.2, open: 0, glow: 0.6, on: 1 }, t0, t1);
    const RING = [16.4, 16.56, 16.72, 16.88, 17.04].map((r) => addU({ kind: "model", name: "zonering", x: 0, y: 0.06, z: 0, r, k: 0, on: 1 }, t0, t1));
    tick([SKY], t0, t1);
    tl.to(OBS, { open: 1, duration: 1.4, ease: "power1.inOut" }, word("rules.4", "telescope", -0.3));
    tl.to(RING, { k: 1, duration: 1.6, ease: "power1.inOut" }, tP);
    shot(t0, t1, { tx: 0, ty: 7.4, tz: 0, dist: 30, az: 40, el: 4, fov: 32, shiftX: 0.18, shiftY: 0.1, night: 1 });
    tl.to(U, { az: 18, dist: 27, el: 7, duration: tP - t0, ease: "sine.inOut" }, t0);
    tl.to(U, { ty: 2, dist: 74, el: 30, az: 6, shiftX: 0.2, shiftY: -0.06, duration: 2.2, ease: "sine.inOut" }, tP - 0.2);
    lab("Timau national observatory, East Nusa Tenggara", 0, 9.4, 0, t0 + 0.6, tP, "node-c tag", { w: 460, dy: -50 });
    lab("the planned dark-sky park", 0, 0, 17, tP + 1.6, t1, "node-c tag", { w: 300, dx: -140, dy: 14 });
    const m = scene(t0, t1);
    hero(m, LX, 120, F("timau_mirror").toFixed(1) + " m", { pre: "Its mirror", sub: "a new telescope: first test images on " + F("timau_first_light"), size: 104, color: "cy", w: 680 }, word("rules.4", "3.8-metre", -0.3), null);
    // the mirror drawn to scale beside a car (about 4.5 m long), so its size can be seen
    const g = layer(t0, t1), PXM = 30, mr = (F("timau_mirror") / 2) * PXM, sc = svgEl("g", { class: "scale-k" }, g), cy0 = 400, CX = LX + 6 + mr;
    svgEl("circle", { cx: CX, cy: cy0, r: mr, class: "mirror" }, sc); svgEl("circle", { cx: CX, cy: cy0, r: mr * 0.16, class: "mirror-c" }, sc);
    const cx0 = CX + mr + 40, cw = 4.5 * PXM, ch = 1.45 * PXM, cb = cy0 + mr;
    svgEl("path", { d: "M" + cx0 + " " + (cb - 9) + "V" + (cb - ch * 0.55) + "Q" + (cx0 + 4) + " " + (cb - ch * 0.62) + " " + (cx0 + cw * 0.2) + " " + (cb - ch * 0.62) + "L" + (cx0 + cw * 0.32) + " " + (cb - ch) + "H" + (cx0 + cw * 0.7) + "L" + (cx0 + cw * 0.84) + " " + (cb - ch * 0.62) +
      "Q" + (cx0 + cw) + " " + (cb - ch * 0.6) + " " + (cx0 + cw) + " " + (cb - ch * 0.4) + "V" + (cb - 9) + "Z", class: "car" }, sc);
    [0.22, 0.78].forEach((f) => svgEl("circle", { cx: cx0 + cw * f, cy: cb - 7, r: 8, class: "car-w" }, sc));
    on(sc, word("rules.4", "3.8-metre", 0.4), null, { in: 0.5 });
    say(g, CX, cb + 34, "the mirror", "tick-s", "middle", word("rules.4", "3.8-metre", 0.6));
    say(g, cx0 + cw / 2, cb + 34, "a car, for scale", "tick-s", "middle", word("rules.4", "3.8-metre", 0.6));
    gloss(m, "A dark-sky park", "an area where outdoor lights are limited, to keep the sky dark: announced here in " + F("timau_park").match(/\d{4}/)[0] + ", still a plan", LX, 530, tP, null, { w: 640 });
    src(t0, t1, "ITB; CNN Indonesia; Cabinet Secretariat, 10 July 2018; detikInet, 12 November 2019; Wibowo (2025), in BRIN's book · illustration");
  }
  {
    // other countries write rules into law: Slovenia, France, Chile, pinned on the real Earth
    const t0 = at("rules.5", -0.3), t1 = at("rules.6", -0.3), tC = word("rules.5", "Chile", -1.0);
    spaceOn(t0, { camLon: 60, camLat: 20, camDist: 3.4, lookLon: 60, lookLat: 20, sunLon: -120, shiftX: 0.16, clouds: 0.3 });
    tl.to(SP, { camLon: 12, camLat: 40, camDist: 2.5, lookLon: 12, lookLat: 40, sunLon: -168, cloudShift: 0.006, duration: 3.0, ease: "sine.inOut" }, t0);
    tl.to(SP, { camLon: 6, duration: Math.max(0.5, tC - t0 - 3.0), ease: "sine.inOut" }, t0 + 3.0);
    tl.to(SP, { camLon: -74, camLat: -34, camDist: 1.85, lookLon: -69, lookLat: -33, lookR: 0.95, shiftX: 0.08, sunLon: 110, duration: 1.7, ease: "sine.inOut" }, tC);
    spaceOff(t1 + 0.1);
    const pin = (html, lon, lat, ta, tb, o) => label3d("space", html, { lon, lat, alt: 10, dx: o && o.left ? -352 : 22, dy: -20 }, ta, tb, { cls: "place side" + (o && o.left ? " left" : ""), w: 330 });
    pin("<small>Slovenia, since " + F("slovenia_year") + "</small>no lamps that send light upwards", 14.8, 46.1, word("rules.5", "Slovenia", -0.2), tC);
    pin("<small>France</small>shop windows off by " + F("france_rule").match(/by (\d+) a\.m\./)[1] + " in the morning", 2.4, 46.6, word("rules.5", "France", -0.2), tC, { left: true });
    pin("<small>Chile</small>outdoor lighting limited across the whole country", -70.7, -33.4, tC + 1.4, t1);
    const m = scene(t0, t1);
    tag(m, "Other countries", "rules on light at night, written into law", LX, 130, at("rules.5", 0.2), null, { w: 560 });
    src(t0, t1, "Slovenia's 2007 decree; France's 2018 order; Chile's standard DS 1/2022 · Earth: NASA Blue Marble and Black Marble");
  }
  {
    // what those rules ask of a lamp: point it down, keep it warm-coloured, switch it off when no one needs it; the sky darkens
    const t0 = at("rules.6", -0.3), t1 = at("rules.7", -0.3), tA = word("rules.6", "point", -0.3), tW = word("rules.6", "warm-coloured,", -0.3), tO = word("rules.6", "switch", -0.3);
    const SKY = addU({ kind: "skydome", r: 90, ratio: 2.4, mw: 0.3, keep: 1, t: 0, on: 1, size: 2.4, band: [0.75, -0.55, 0.1] }, t0, t1);
    const L = addU({ kind: "model", name: "streetlamp", x: 0, y: 0, z: 0, rot: 0, scale: 1, on: 1, shield: 0, warm: 0, lit: 1 }, t0, t1);
    const PH = addU({ kind: "photons", n: 240, seed: 61, src: [0, 4.1, 1.0], speed: 3.2, period: 4.2, cone: 0.6, size: 0.24, scatter: 0.5, t: 0, on: 1 }, t0, t1);
    const HS = addU({ kind: "village", n: 6, cols: 6, gap: 3, x: 0, z: -5, seed: 41, lit: 1, kits: [], outK: 0, t: 0 }, t0, t1);
    tick([SKY, PH, HS], t0, t1);
    tl.to(L, { shield: 1, duration: 1.0, ease: "power2.inOut" }, tA); tl.to(PH, { on: 0, duration: 0.8 }, tA + 0.3); tl.to(SKY, { ratio: 1.2, mw: 0.6, duration: 1.4 }, tA + 0.3);
    tl.to(L, { warm: 1, duration: 0.9 }, tW);
    tl.to(L, { lit: 0, duration: 0.5 }, tO + 0.4); tl.to(SKY, { ratio: 0.3, mw: 1, duration: 1.6 }, tO + 0.5);
    shot(t0, t1, { tx: 0, ty: 3.4, tz: 0.6, dist: 11, az: 28, el: 6, fov: 34, shiftX: 0.18, night: 1 }, { az: 12 });
    const m = scene(t0, t1);
    tag(m, "Three things", "the rules ask of a lamp", LX, 120, at("rules.6", 0.2), null, { w: 560 });
    [["Point it down", "", tA], ["Keep it warm-coloured", "with less blue in it", tW], ["Switch it off", "when no one needs it", tO]].forEach(([h, s2, t], i) =>
      on(box(m, "step-k", "<b>" + (i + 1) + "</b>" + h + (s2 ? "<span>" + s2 + "</span>" : ""), LX, 270 + i * 150, 620), t, null, { x: -20 }));
    src(t0, t1, "Slovenia, France, Chile; the American Medical Association (2016) on warmer light · illustration");
  }
  {
    // 278 places certified for protecting their night sky; none of them in Southeast Asia
    const t0 = at("rules.7", -0.3), t1 = at("rules.8", -0.3), tN = word("rules.7", "None", -0.3);
    spaceOn(t0, { camLon: 120, camLat: 8, camDist: 3.3, lookLon: 112, lookLat: 6, sunLon: NIGHTSUN(112), shiftX: 0.2, clouds: 0.3 });
    tl.to(SP, { camLon: 114, duration: t1 - t0, ease: "sine.inOut" }, t0);
    spaceOff(tN + 0.7);
    const m = scene(t0, t1), g = layer(t0, tN), n = F("darksky_places"), rD = V.rng(278);
    hero(m, LX, 120, n, { sub: "places around the world certified for protecting their night sky", size: 120, color: "cy", w: 640 }, word("rules.7", "278", -0.4), null);
    void rD;
    for (let i = 0; i < n; i++) { const c = svgEl("circle", { cx: LX + 10 + (i % 25) * 24, cy: 430 + Math.floor(i / 25) * 24, r: 6, class: "dsp" }, g); tl.fromTo(c, { autoAlpha: 0 }, { autoAlpha: 1, duration: 0.2 }, word("rules.7", "278", -0.2) + i * 0.006); }
    say(g, LX, 430 + 12 * 24 + 16, "Each dot: one certified place", "u-key", "start", word("rules.7", "278", 0.4));
    hero(m, LX, 440, String(F("darksky_sea")), { pre: "In Southeast Asia", size: 120, color: "hot", w: 640 }, tN + 0.2, null);
    // Southeast Asia's eleven countries, outlined; the neighbours faint
    const gm = layer(tN, t1), mp = svgEl("g", {}, svgEl("g", { transform: "translate(1150 210) scale(1.02)" }, gm));
    D.sea.countries.forEach((c) => svgEl("path", { d: c.d, class: "sea-c" + (c.sea ? " in" : "") }, mp));
    on(mp, tN, null, { in: 0.7 });
    say(gm, 1150 + 0.5 * 640 * 1.02, 210 + 490, "Southeast Asia: no certified place", "sh-lab amber-t", "middle", tN + 0.6);
    src(t0, t1, "DarkSky International's directory, October 2026 · Earth: NASA Blue Marble and Black Marble · Southeast Asia's countries: Natural Earth");
  }
  {
    const { t0, t1 } = inShort("rules.8", { em: ["down,", "warm", "off.", "plan."], w: 860, size: 58 });
    shortWorld(t0, t1);
  }

  // ═════════════ 9 · one night a year ═════════════
  const NY = D.nyepi;
  const BALI = { night: 0.9, lightsK: 0, lightsMix: 1, exag: 6, camLon: 115.4, camLat: -12.2, camAlt: 3.05, tgtLon: 115.7, tgtLat: -8.35, tgtAlt: 0, fov: 34, shiftX: 0.12, shiftY: 0.04, borders: 0.12 };
  {
    // Bali on an ordinary night, tagged so, then on Nyepi: as the line says it almost vanishes, its lights go out, west to east, while
    // East Java and Lombok keep theirs (grey: cloud that night)
    const t0 = V.chap("nyepi").start + 0.3, t1 = at("nyepi.4", -0.3), tW = word("nyepi.1", "vanishes.", -0.3);
    reliefOn(t0, Object.assign({}, NIGHT, BALI));
    tl.set(RL.overlay, { a: "t-nyepi-before", b: "t-nyepi-during", box: NY.box, k: 1, wipe: 0, dark: 0, rep: 1 }, t0 - 0.05);
    tl.to(RL.overlay, { wipe: 1, duration: 2.2, ease: "power1.inOut" }, tW);
    tl.to(RL, { camLon: 115.5, camAlt: 3.0, duration: t1 - t0, ease: "sine.inOut" }, t0);
    tl.to(RL, { dim: 0.25, duration: 0.6 }, at("nyepi.3", -0.3));
    reliefOff(t1 + 0.1);
    const mL = scene(t0, t1);
    locator(mL, 115.2, -8.4, "Bali", t0 + 0.6, t1, 1490, 110);
    cloudKey(mL, t0 + 0.8, at("nyepi.3", -0.3));
    const m = scene(t0, at("nyepi.3", -0.3));
    askK(m, "nyepi.1", [0, 9], [9, 12], { y: 150, w: 820, size: 66, asize: 90, qem: ["Nyepi"], aem: ["vanishes"], cls: "hot", out: at("nyepi.2", -0.3) });
    const b0 = box(m, "datebox", "<small>Bali at night</small>an ordinary night, " + NY.year, LX, 420), b1 = box(m, "datebox", "<small>Bali at night</small>Nyepi, " + NY.year, LX, 420);
    gsap.set([b0, b1], { autoAlpha: 0 }); tl.set(b0, { autoAlpha: 1 }, t0 + 0.3); tl.set(b0, { autoAlpha: 0 }, tW + 1.1); tl.set(b1, { autoAlpha: 1 }, tW + 1.1);
    place("<small>Bali</small>its lights go out", 115.15, -8.4, tW + 0.4, at("nyepi.3", -0.3), { w: 260, dy: -70 });
    gloss(m, "Nyepi", "Bali's Hindu day of silence", LX, 150, word("nyepi.2", "day", -0.2), null, { w: 560 });
    // from space, Bali's light falls to 5 to 9% of an ordinary night's: of a hundred lights, more than ninety go out
    const t3 = at("nyepi.3", -0.3), m3 = scene(t3, t1), g3 = layer(t3, t1), lo = pc(F("nyepi_min")), hi = pc(F("nyepi_max"));
    svgEl("rect", { x: 0, y: 60, width: 1040, height: 840, fill: "url(#g-panel)" }, g3);
    const H = hundred(g3, LX, 330, { kind: "light", step: 38, acc: OPEN.nyepi, t0: t3 + 0.2, st: 0.003 });
    H.light(H.first(100), t3 + 0.3, 0.002);
    H.dim(H.range(hi, 100), word("nyepi.3", "falls", -0.2), 0.012);
    H.light(H.range(lo, hi), word("nyepi.3", "9", -0.2), 0.05, 0.45);
    hero(m3, LX, 120, lo + "% to " + hi + "%", { sub: "of an ordinary night's light: Bali on Nyepi, seen from space", size: 96, color: "hot", w: 760 }, word("nyepi.3", "5", -0.4), null);
    say(g3, LX + 410, 400, "more than " + Math.floor(F("nyepi_out") * 10) * 10 + "%", "big-c hot", "start", word("nyepi.3", "90", -0.3));
    say(g3, LX + 410, 454, "of its light goes out", "small-c", "start", word("nyepi.3", "90", -0.2));
    say(g3, LX, 742, "Each light: 1% of an ordinary night's light", "u-key", "start", t3 + 0.4);
    say(g3, LX, 778, "Dimmer ones: the range, " + lo + "% to " + hi + "%", "u-key", "start", word("nyepi.3", "9", 0));
    src(t0, t1, "Bali at night: NASA Black Marble, daily, " + NY.year + " and two nights before · the study's measurements of Nyepi nights · relief: ETOPO 2022");
  }
  {
    // every year clear enough to see it: Bali's light on Nyepi night against an ordinary night (the outline: 100%)
    const t0 = at("nyepi.4", -0.3), t1 = at("nyepi.5", -0.3), HB = 5.2, GX = 2.3, yrs = Object.keys(NY.by_year).sort();
    const BR = addU({ kind: "bars", x: 0, z: 0, bars: yrs.map((y, i) => ({ x: (i - 2) * GX, z: 0, w: 1.3, d: 1.3, h: NY.by_year[y] * HB, style: "amber", grow: 0 })) }, t0, t1);
    const OUT = yrs.map((y, i) => addU({ kind: "outline", x: (i - 2) * GX, y: 0, z: 0, w: 1.42, h: HB, d: 1.42, on: 0, color: 0x9fe9ff }, t0, t1));
    const tB = word("nyepi.4", "five", -0.5);
    tl.to(OUT, { on: 1, duration: 0.5, stagger: 0.08 }, t0 + 0.3);
    BR.bars.forEach((b, i) => tl.to(b, { grow: 1, duration: 0.8, ease: "power2.out" }, tB + i * 0.22));
    shot(t0, t1, { tx: 0, ty: 2.1, tz: 0, dist: 21, az: -10, el: 12, fov: 30, shiftX: 0.12 }, { az: 6 });
    yrs.forEach((y, i) => lab(y, (i - 2) * GX, 0, 1.2, word("nyepi.4", i === 0 ? "2014" : "five", -0.2) + i * 0.1, t1, "node-c tag", { w: 90, dx: -30, dy: 22 }));
    const m = scene(t0, t1);
    tag(m, "Every year clear enough to see it", F("nyepi_years") + " times, " + F("nyepi_first") + " to " + F("nyepi_last"), LX, 130, word("nyepi.4", "five", -0.3), null, { w: 520 });
    tag(m, "", "<em>Bali's light on Nyepi night. The outline: an ordinary night's light, 100%</em>", LX, 300, t0 + 0.8, null, { w: 480 });
    src(t0, t1, "The study's measurements of Nyepi nights, NASA Black Marble (daily), against two nights before");
  }
  {
    // across the straits, Lombok and East Java stay lit: the darkness is Bali's own
    const t0 = at("nyepi.5", -0.3), t1 = at("nyepi.6", -0.3);
    reliefOn(t0, Object.assign({}, NIGHT, BALI));
    tl.set(RL.overlay, { a: "t-nyepi-during", b: "t-nyepi-during", box: NY.box, k: 1, wipe: 1, dark: 0, rep: 1 }, t0 - 0.05);
    tl.to(RL, { camLat: -12.0, camAlt: 2.95, duration: t1 - t0, ease: "sine.inOut" }, t0);
    place("<small>Lombok</small>grey here: cloud that night", 116.3, -8.62, word("nyepi.5", "Lombok", -0.1), t1, { w: 260, dy: 40 });
    place("<small>East Java</small>stays lit", 114.25, -8.3, word("nyepi.5", "East", -0.2), t1, { w: 200, left: true });
    place("<small>Bali</small>dark: its own, not the weather's", 115.15, -8.45, word("nyepi.5", "Bali's", -0.3), t1, { w: 300, dy: -60 });
    const m = scene(t0, t1);
    tag(m, "Nyepi night, " + NY.year, "across the straits, East Java stays lit", LX, 130, t0 + 0.3, null, { w: 560 });
    tag(m, "Lombok", "seen clearly on Nyepi in " + F("ny_lombok_years") + ": it stayed lit", LX, 300, word("nyepi.5", "Lombok", 0.2), null, { w: 560 });
    cloudKey(m, t0 + 0.6, t1);
    src(t0, t1, "NASA Black Marble, daily, " + NY.year + " · the study's Nyepi checks · relief: ETOPO 2022");
  }
  {
    // the power stays on: as the lights go out, Bali's light seen from space falls to 5 to 9% of an ordinary night; as the
    // electricity does not, the island's peak electricity use falls only about 35%, by PLN, the state power company, on an
    // average Nyepi; under it, PLN's forecast for one Nyepi against that year's highest peak
    const t0 = at("nyepi.6", -0.3), t1 = at("nyepi.7", -0.3), tL = word("nyepi.6", "lights", -0.2), tE = word("nyepi.6", "electricity", -0.1), W = 760;
    tl.to(RL, { dim: 0.55, duration: 0.6 }, t0);
    tl.to(RL.overlay, { k: 0, duration: 0.4 }, t1 - 0.4);
    reliefOff(t1 + 0.1);
    const m = scene(t0, t1), g = layer(t0, t1), X = LX, lo = F("nyepi_min"), hi = F("nyepi_max"), left = 1 - F("pln_peak_drop_pct") / 100;
    svgEl("rect", { x: 0, y: 60, width: 1120, height: 840, fill: "url(#g-panel)" }, g);
    const bar = (y, v, cls, t, d, label, val, vt) => {
      say(g, X, y - 16, label, "sh-lab", "start", t0 + 0.2);
      on(block(g, X, y, W, 44, "track", { depth: 6 }), t0 + 0.2, null, { in: 0.3 });
      const r = svgEl("rect", { x: X, y, width: W, height: 44, rx: 4, class: "dropbar " + cls }, g); V.origin(r, X + " " + (y + 22));
      tl.fromTo(r, { autoAlpha: 0 }, { autoAlpha: 1, duration: 0.3 }, t0 + 0.2);
      tl.fromTo(r, { scaleX: 1 }, { scaleX: v, duration: d, ease: "power2.inOut", immediateRender: false }, t);
      say(g, X + W * v + 18, y + 34, val, "sh-val " + cls, "start", vt);
      return r;
    };
    bar(200, hi, "amber", tL, 1.2, "Bali's light, seen from space", pc(lo) + "% to " + pc(hi) + "% of an ordinary night", tL + 1.0);
    bar(360, left, "cy", tE, 0.9, "Bali's peak electricity use, on an average Nyepi (PLN)", "down about " + F("pln_peak_drop_pct") + "%", tE + 0.7);
    tag(m, "PLN, the state power company", "For Nyepi " + F("pln_nyepi_year") + " it expected a peak of " + nf(F("pln_nyepi_mw")) + " MW, against " + nf(F("pln_year_mw")) + " MW at the year's highest by then",
      LX, 450, t0 + 0.6, null, { w: 760, cls: "small-tag" });
    tag(m, "", F("nusa_penida_text"), LX, 572, t0 + 1.0, null, { w: 800, cls: "small-tag" });     // the one island where it is switched off (same article)
    src(t0, t1, "PLN, via detikBali (" + F("pln_article_date") + ") · the study's measurements of Nyepi nights");
  }
  {
    const { t0, t1, m } = inShort("nyepi.7", { em: ["holy", "dark,", "power", "still"], w: 860 });
    // Bali in relief again, an ordinary night giving way to Nyepi's, west to east, behind the words
    reliefOn(t0, Object.assign({}, NIGHT, BALI, { shiftX: 0.26 }));
    tl.set(RL.overlay, { a: "t-nyepi-before", b: "t-nyepi-during", box: NY.box, k: 1, wipe: 0, dark: 0, rep: 1 }, t0 - 0.05);
    tl.to(RL.overlay, { wipe: 1, duration: 2.4, ease: "power1.inOut" }, t0 + 1.2);
    tl.to(RL, { camLon: BALI.camLon + 0.35, camAlt: BALI.camAlt - 0.2, duration: t1 - t0 + 0.4, ease: "sine.inOut" }, t0);
    tl.set(RL.overlay, { k: 0 }, t1 + 0.3);
    reliefOff(t1 + 0.05);
    svgEl("rect", { x: 0, y: 0, width: 1160, height: 1080, fill: "url(#g-panel)" }, layer0(t0, t1, "cut"));
    cloudKey(m, t0 + 0.8, t1 - 0.05);
    src(t0, t1, "NASA Black Marble, daily, " + NY.year + " · grey: no clear view that night · relief: ETOPO 2022");
  }

  // ═════════════ 10 · where to see the stars ═════════════
  {
    // the 2025 sky map: often closer than you think
    const t0 = V.chap("find").start + 0.3, t1 = at("find.4", -0.3), MP = D.sky.maps;
    reliefOn(t0, Object.assign({}, NIGHT, WIDE, { night: 1, lightsK: 0.12, exag: 6, shiftX: 0.2, borders: 0.25 }));
    tl.set(RL.overlay, { a: "t-sky-2025", b: "t-sky-2025", box: MP.box, k: 0, wipe: 0, dark: 0.6, rep: 0 }, t0 - 0.05);
    tl.to(RL.overlay, { k: 1, duration: 1.0 }, t0 + 0.3);
    tl.to(RL, { camLon: 119.0, duration: t1 - t0, ease: "sine.inOut" }, t0);
    tl.to(RL, { dim: 0.35, duration: 0.6 }, at("find.2", -0.3));
    const m = scene(t0, at("find.2", -0.3));
    askK(m, "find.1", [4, 12], [12, 14], { y: 170, w: 860, size: 72, asize: 96, qem: ["Milky", "Way"], aem: ["nearby"], cls: "cy" });
    on(skyKey(m, 1180, 520, 660), t0 + 0.8, null, { y: 10 });
    // from home, at least faintly; clearly, within about 7 km
    svgEl("rect", { x: 0, y: 60, width: 1040, height: 840, fill: "url(#g-panel)" }, layer(at("find.2", -0.3), t1));
    const t2 = at("find.2", -0.3), m2 = scene(t2, at("find.3", -0.3)), g2 = layer(t2, at("find.3", -0.3)), nS = pc(F("mw_see")), nH = F("mw_median_share");
    const A = hundred(g2, LX, 400, { kind: "dot", step: 34, acc: OPEN.find, t0: t2 + 0.2, st: 0.003 });
    A.light(A.first(nS), word("find.2", "68", -0.2), 0.012);
    hero(m2, LX, 120, nS + "%", { sub: "can still see it from home, at least faintly", size: 84, color: "violet", w: 380 }, word("find.2", "68", -0.4), null);
    const B = hundred(g2, LX + 430, 400, { kind: "dot", step: 34, acc: OPEN.find, t0: word("find.2", "clearly,", -0.6), st: 0.003 });
    B.light(B.first(nH), word("find.2", "50", -0.2), 0.012);
    hero(m2, LX + 430, 120, Math.round(F("mw_median_km")) + " km", { pre: "Within about", sub: "a sky where it shows clearly, for " + nH + "% of Indonesians", size: 84, color: "cy", w: 420 }, word("find.2", "within", -0.4), null);
    say(g2, LX, 790, "Each dot: 1% of Indonesians", "u-key", "start", t2 + 0.4);
    // the ring of seven kilometres: a small town at night under its own glow; a line of seven kilometres runs out from it and
    // draws the ring round it; as the camera draws back past the ring (and widens, so more of the sky is in view), the town's glow
    // falls away and the Milky Way shows, arching from beyond the ring over the town. The camera keeps the town clear of the source
    // line and the subtitles; each label has its own place: the town's above it, the distance under the line, "out here" above the
    // ring, on a leader down to the point where the line meets the ring
    const tR = word("find.2", "To", -0.4), t3 = at("find.3", -0.3), tOut = word("find.2", "have", -0.2), tLn = word("find.2", "within", -0.4), R7 = 10, DIR = -12;
    tl.to(RL, { on: 0, duration: 0.45, ease: "sine.in" }, tR - 0.45);
    tl.to(RL, { on: 1, duration: 0.6, ease: "sine.out" }, t3 - 0.05);
    const SKY7 = addU({ kind: "skydome", r: 90, ratio: 5, mw: 1, keep: 1, t: 0, on: 1, size: 2.4, band: [-0.355, -0.881, -0.312] }, tR, t3 - 0.05);
    const TOWN7 = addU({ kind: "village", n: 12, cols: 4, gap: 1.35, x: 0, z: 0, seed: 17, lit: 1, kits: [], outK: 0, t: 0 }, tR, t3 - 0.05);
    const LINE7 = addU({ kind: "bars", x: 0, y: 0, z: 0, rot: DIR, bars: [{ x: 0, z: 0, axis: "x", t: 0.12, d: 0.12, y: 0.04, h: R7, style: "cyan", laser: true, zap: 0, grow: 0 }] }, tR, t3 - 0.05);
    const RING7 = [-0.16, 0, 0.16].map((d) => addU({ kind: "model", name: "zonering", x: 0, y: 0.06, z: 0, r: R7 + d, rot: -90 - DIR, k: 0, on: 1 }, tR, t3 - 0.05));
    tick([SKY7, TOWN7], tR, t3);
    tl.to(SKY7, { ratio: 0.8, duration: 2.4, ease: "sine.inOut" }, tOut);
    tl.to(LINE7.bars[0], { grow: 1, duration: 0.9, ease: "power2.out" }, tLn); zap3(LINE7.bars[0], tLn, 0.9);
    tl.to(RING7, { k: 1, duration: 1.2, ease: "power1.inOut" }, tLn + 0.5);
    shot(tR, t3 - 0.05, { tx: 0, ty: 0.6, tz: 0, dist: 19, az: -24, el: 15, fov: 36, shiftX: 0.24, shiftY: 0.06, night: 1 });
    tl.to(U, { az: -20, duration: Math.max(0.5, tOut - tR), ease: "sine.inOut" }, tR);                     // a slow turn round the town as it is named
    tl.to(U, { dist: 30, el: 13, fov: 50, az: DIR + 4, ty: 0.3, shiftY: 0.11, duration: 2.4, ease: "sine.inOut" }, tOut);
    tl.to(U, { az: DIR + 7, duration: Math.max(0.5, t3 - 0.05 - tOut - 2.4), ease: "sine.inOut" }, tOut + 2.4);
    const rad = (DIR * Math.PI) / 180, ex = Math.cos(rad), ez = -Math.sin(rad);
    lab("a town at night", 0, 2.2, 0, tR + 0.8, t3 - 0.3, "node-c tag amber", { w: 220, dy: -40 });
    lab("about " + Math.round(F("mw_median_km")) + " km", 0.62 * R7 * ex, 0.2, 0.62 * R7 * ez, word("find.2", "7", -0.2), t3 - 0.3, "node-c tag", { w: 170, dy: 14 });
    lab(lead(-420, -240, 410) + "out here, the Milky Way shows clearly", R7 * ex, 0.2, R7 * ez, tLn + 1.6, t3 - 0.3, "node-c tag", { w: 410, dx: -420, dy: -240 });
    // a truly dark sky is further: within 100 km for about 45%
    const m3 = scene(t3, t1), g3 = layer(t3, t1), nD = pc(F("dark_within_100"));
    gloss(m3, "A truly dark sky", "almost untouched by artificial light", LX, 120, word("find.3", "truly", -0.2), null, { w: 560 });
    const C = hundred(g3, LX, 400, { kind: "dot", step: 34, acc: OPEN.find, t0: t3 + 0.3, st: 0.003 });
    C.light(C.first(nD), word("find.3", "45", -0.2), 0.012);
    hero(m3, LX + 430, 400, "about " + nD + "%", { sub: "of Indonesians have one within " + F("dark_km") + " km", size: 84, color: "cy", w: 520 }, word("find.3", "45", -0.4), null);
    say(g3, LX, 790, "Each dot: 1% of Indonesians", "u-key", "start", t3 + 0.4);
    src(t0, tR, "The study's sky map, " + F("map_last") + ", and where people live (BPS) · relief: ETOPO 2022");
    src(tR, t3, "The study's sky map, " + F("map_last") + ", and where people live (BPS) · a town, its glow and the ring: illustration, not to scale");
    src(t3, t1, "The study's sky map, " + F("map_last") + ", and where people live (BPS) · relief: ETOPO 2022");
  }
  {
    // two journeys on Java to the nearest truly dark sky: from central Jakarta, west; from Yogyakarta, all the way east
    const t0 = at("find.4", -0.3), t1 = at("find.6", -0.3), C = D.find.cities, tB = at("find.5", -0.3);
    tl.to(RL, { dim: 0, duration: 0.5 }, t0);
    tl.to(RL, { camLon: 110.3, camLat: -16.2, camAlt: 6.6, tgtLon: 110.3, tgtLat: -7.3, shiftX: 0.0, shiftY: 0.08, exag: 2, duration: 2.2, ease: "sine.inOut" }, t0);
    const AJ = { lon0: C[0].lon, lat0: C[0].lat, lon1: C[0].tlon, lat1: C[0].tlat, lift: 0.06, r: 0.03, k: 0, color: 0x7fe9ff };
    const AY = { lon0: C[1].lon, lat0: C[1].lat, lon1: C[1].tlon, lat1: C[1].tlat, lift: 0.1, r: 0.03, k: 0, color: 0x7fe9ff };
    RL.arcs.push(AJ, AY);
    tl.to(AJ, { k: 1, duration: 1.4, ease: "power1.inOut" }, word("find.4", "140", -0.6));
    tl.to(AY, { k: 1, duration: 1.8, ease: "power1.inOut" }, word("find.4", "450", -0.6));
    tl.to([AJ, AY], { k: 0, duration: 0.6 }, tB);
    const km = (v) => Math.round(v / 10) * 10, kmL = (html, lon, lat, ta, tb, v, tv, o) => { const e = place(html + "<b class='kmv'></b><b> km</b>", lon, lat, ta, tb, o); V.count(e.querySelector(".kmv"), km(v), tv, 1.0); return e; };
    place("<small>Central Jakarta</small>", C[0].lon, C[0].lat, word("find.4", "Jakarta,", -0.2), tB, { w: 220, dy: -64 });
    kmL("<small>" + F("jkt_dark_in") + "</small>about ", C[0].tlon, C[0].tlat, word("find.4", "Pandeglang,", -0.4), tB, F("jkt_dark_km"), word("find.4", "140", -0.5), { w: 230, dy: 22 });
    place("<small>Yogyakarta</small>", C[1].lon, C[1].lat, word("find.4", "Yogyakarta,", -0.2), tB, { w: 220, left: true, dy: 16 });
    kmL("<small>" + F("yog_dark_in") + "</small>about ", C[1].tlon, C[1].tlat, word("find.4", "Situbondo,", -0.4), tB, F("yog_dark_km"), word("find.4", "450", -0.5), { w: 230, left: true, dy: -80 });
    // Bali and Madura: no truly dark sky on either island (everywhere else dimmed, the two islands left as they are)
    const isBM = new Set(D.find.nodark), restR = D.regs.filter((r) => !isBM.has(r.id) || !/^(Bali|Jawa Timur)$/.test(r.prov || "")).map((r) => r.id);
    const fillN = {}; restR.forEach((id) => (fillN[id] = [4, 9, 18, 1]));
    heatSet(tB, fillN, restR, "nodark-dim");
    tl.to(RL, { camLon: 114.6, camLat: -12.6, camAlt: 4.0, tgtLon: 114.5, tgtLat: -7.8, shiftX: 0.12, shiftY: 0, exag: 6, duration: 2.0, ease: "sine.inOut" }, tB);
    tl.to(RL.heat, { k: 1, duration: 1.2 }, word("find.5", "Madura,", -0.4));
    tl.to(RL, { on: 0, duration: 0.6, ease: "sine.in" }, t1 - 0.6);
    tl.to(RL.overlay, { k: 0, duration: 0.5 }, t1 - 0.5); tl.to(RL.heat, { k: 0, duration: 0.5 }, t1 - 0.5);
    place("<small>Bali</small>no truly dark sky", 115.15, -8.4, word("find.5", "Bali", -0.2), t1, { w: 240 });
    place("<small>Madura</small>no truly dark sky", 113.3, -7.05, word("find.5", "Madura,", -0.2), t1, { w: 240, left: true });
    const m = scene(t0, tB);
    tag(m, "The nearest truly dark sky", "in a straight line, on the same island", LX, 130, t0 + 0.3, null, { w: 560 });
    src(t0, t1, "The study's sky map, " + F("map_last") + " · distances in a straight line · relief: ETOPO 2022");
  }
  {
    // the darkest nights: the clearest in the dry season, and near a new moon
    const t0 = at("find.6", -0.3), t1 = at("find.7", -0.3), g = layer(t0, t1), m = scene(t0, t1), MS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"];
    const cm = MON.indexOf(F("clearest_month")), X0 = LX, Y0 = 300, CW = 112;
    tag(m, "The clearest nights", "in the dry season: clearest of all for most people, " + F("clearest_month"), LX, 120, word("find.6", "clearest", -0.2), null, { w: 900 });
    const CL = MON.map((mo) => D.clear[mo] || 0), cMax = Math.max(...CL);
    MS.forEach((mo, i) => { const r = svgEl("rect", { x: X0 + i * (CW + 8), y: Y0, width: CW, height: 64, rx: 10, class: "mcell" + (i === cm ? " on" : "") }, g); on(r, t0 + 0.2 + i * 0.03, null, { in: 0.25 });
      const sh = svgEl("rect", { x: X0 + i * (CW + 8), y: Y0, width: CW, height: 64, rx: 10, class: "mcell-sh" }, g); tl.fromTo(sh, { opacity: 0 }, { opacity: 0.06 + 0.94 * Math.sqrt(CL[i] / cMax), duration: 0.4 }, word("find.6", "dry", -0.3) + i * 0.04);
      say(g, X0 + i * (CW + 8) + CW / 2, Y0 + 42, mo, "mcell-t" + (i === cm ? " on" : ""), "middle", t0 + 0.2 + i * 0.03); });
    say(g, X0, Y0 + 100, "Shaded by how many people find that month the clearest, at their nearest truly dark sky", "u-key", "start", word("find.6", "dry", 0.2));
    tag(m, "The darkest", "near a new moon", LX, 470, word("find.6", "darkest", -0.2), null, { w: 600 });
    [0.0, 0.25, 0.5, 0.75].forEach((ph, i) => {
      const cx = X0 + 60 + i * 200, cy = 660, R = 48, mg = svgEl("g", {}, g);
      svgEl("circle", { cx, cy, r: R, class: "moon-dk" }, mg);
      const lit = ph === 0 ? "" : ph === 0.5 ? "M" + cx + " " + (cy - R) + "A" + R + " " + R + " 0 1 1 " + cx + " " + (cy + R) + "A" + R + " " + R + " 0 1 1 " + cx + " " + (cy - R) + "Z"
        : "M" + cx + " " + (cy - R) + "A" + R + " " + R + " 0 0 " + (ph < 0.5 ? 1 : 0) + " " + cx + " " + (cy + R) + "A" + (R * 0.05) + " " + R + " 0 0 " + (ph < 0.5 ? 1 : 0) + " " + cx + " " + (cy - R) + "Z";
      if (lit) svgEl("path", { d: lit, fill: "url(#g-moon)" }, mg);
      if (ph === 0) svgEl("circle", { cx, cy, r: R + 10, class: "moon-ring" }, mg);
      on(mg, word("find.6", "darkest", 0) + i * 0.12, null, { in: 0.3 });
      say(g, cx, cy + R + 40, ["new moon", "first quarter", "full moon", "last quarter"][i], "tick-s" + (ph === 0 ? " cy-t" : ""), "middle", word("find.6", "new", -0.2) + i * 0.08);
    });
    src(t0, t1, "The study's count of clear nights, NASA Black Marble · the Moon's phases: U.S. Naval Observatory; NASA");
  }
  {
    const { t0, t1 } = inShort("find.7", { em: ["often", "near.", "long", "trip."], w: 840 });
    // the sky map over the islands again, drifting behind the words
    reliefOn(t0, Object.assign({}, NIGHT, WIDE, { night: 1, lightsK: 0.12, exag: 6, shiftX: 0.22, borders: 0.25, camLon: WIDE.camLon - 2.0 }));
    tl.set(RL.overlay, { a: "t-sky-2025", b: "t-sky-2025", box: D.sky.maps.box, k: 1, wipe: 0, dark: 0.6, rep: 0 }, t0 - 0.05);
    tl.to(RL, { camLon: WIDE.camLon + 0.8, camAlt: WIDE.camAlt - 1.0, duration: t1 - t0 + 0.4, ease: "sine.inOut" }, t0);
    tl.set(RL.overlay, { k: 0 }, t1 + 0.3);
    reliefOff(t1 + 0.05);
    svgEl("rect", { x: 0, y: 0, width: 1160, height: 1080, fill: "url(#g-panel)" }, layer0(t0, t1, "cut"));
  }

  // ═════════════ 11 · so, is your night getting brighter? ═════════════
  {
    // the questions come back, each with its plain answer and the reason, over Indonesia at night
    const t0 = V.chap("close").start + 0.3, t1 = at("close.6", -0.3);
    spaceOn(t0, { camLon: 128, camLat: 0, camDist: 3.6, lookLon: 118, lookLat: -2, sunLon: NIGHTSUN(118), shiftX: 0.3, clouds: 0.3 });
    tl.to(SP, { camLon: 117, camLat: -3, camDist: 3.1, cloudShift: 0.008, duration: t1 - t0, ease: "sine.inOut" }, t0);
    spaceOff(t1 + 0.2);
    const m = scene(t0, t1), g = layer(t0, t1);
    svgEl("rect", { x: 0, y: 60, width: 1180, height: 820, fill: "url(#g-panel)" }, g);
    // the three middle answers, each as its line is spoken (close.2 to close.4, back in the narration since 19 November 2026)
    const rows = [
      { q: "Is your night getting brighter?", a: "In most places, yes.", cls: "hot", tq: at("close.1", -0.2), ta: word("close.1", "yes:", -0.3), tw: word("close.1", "light", -0.2), why: "About " + Math.round(F("national_pct")) + "% more light a year, while the stars fade" },
      { q: "Does everyone have electricity?", a: "Not quite.", cls: "blue", tq: at("close.2", -0.2), ta: word("close.2", "Not", -0.2), tw: word("close.2", "In", -0.2), why: Math.round(F("hl_pln")) + "% of homes lit mainly by PLN in Papua's highlands; " + pc(F("dark_share")) + "% where no light is seen, faint lights on Java" },
      { q: "Is Indonesia brighter because people are richer?", a: "Not as far as the light can show.", cls: "hot", tq: at("close.3", -0.2), ta: word("close.3", "Not", -0.2), tw: word("close.3", "Bigger", -0.2), why: "Bigger economies are brighter; nickel aside, faster-growing ones did not brighten faster" },
      { q: "Where can you still see the Milky Way?", a: "From home, for about " + pc(F("mw_see")) + "%.", cls: "cy", tq: at("close.4", -0.2), ta: word("close.4", "From", -0.2), tw: word("close.4", "at", -0.2), why: "Clearly, within about " + Math.round(F("mw_median_km")) + " km for " + F("mw_median_share") + "%; a truly dark sky is often much further" },
      { q: "What does Bali look like on Nyepi?", a: "It almost vanishes.", cls: "hot", tq: at("close.5", -0.2), ta: word("close.5", "It", -0.2) },
    ];
    const Y = [92, 238, 384, 530, 676], made = [];
    rows.forEach((r, i) => {
      const y = Y[i], a = box(m, "ask-q small", LENS("#9fdbe8") + "<span>" + curly(r.q) + "</span>", LX, y), b = box(m, "ask-a small " + r.cls, r.a, LX, y + 54, 1000);
      on(a, r.tq, null, { y: 8, in: 0.3 }); on(b, r.ta, null, { y: 10, in: 0.35 }); const set = [a, b];
      if (r.why) { const c = box(m, "ask-why", r.why, LX, y + 110, 1100); on(c, r.tw, null, { y: 8, in: 0.35 }); set.push(c); }
      made.push(set);
    });
    tl.to(made.slice(0, 4).flat(), { autoAlpha: 0.55, duration: 0.3 }, at("close.5", -0.2));      // the spoken Nyepi line stands out
    tl.to(made.flat(), { autoAlpha: 1, duration: 0.4 }, end("close.5", 0.15));
    src(t0, t1, "The study's own records: NASA Black Marble, BPS, the study's sky map · Earth at night: NASA Black Marble");
  }
  {
    // one hopeful fact: the dark can come back in a single night; Bali on an ordinary night and on Nyepi, the power on
    const t0 = at("close.6", -0.3), t1 = at("close.7", -0.3), m = scene(t0, t1), tN = word("close.6", "Nyepi,", -0.3);
    kinPart(m, "close.6", 0, 12, { y: 140, w: 820, size: 60, em: ["hopeful", "back"] });
    [[NY.map_before, "an ordinary night", t0 + 0.6], [NY.map_during, "Nyepi", tN]].forEach(([s2, l, t], i) => {
      const fr = box(m, "photo nyp", "", 1060, 150 + i * 330, 750); fr.style.height = "300px";
      const im = el("img", "", fr); im.src = s2; on(fr, t, null, { in: 0.5 });
      on(box(m, "nyp-tag", "Bali, " + l + ", " + NY.year, 1076, 162 + i * 330), t + 0.2, null, { in: 0.3 });
    });
    tag(m, "On Nyepi", "Bali's light falls to " + pc(F("nyepi_min")) + "% to " + pc(F("nyepi_max")) + "% of an ordinary night, and its power stays on", LX, 480, tN, null, { w: 760, cls: "amber" });
    { const g = layer(t0, t1), tF = word("close.6", "falls", -0.2), y = 740, W = 760, hi = F("nyepi_max");          // the fall itself, as it is said (its foot level with the photo's)
      say(g, LX, y - 16, "Bali's light, seen from space (100%: an ordinary night)", "sh-lab", "start", tF - 0.5);
      on(block(g, LX, y, W, 40, "track", { depth: 6 }), tF - 0.5, null, { in: 0.3 });
      const r = svgEl("rect", { x: LX, y, width: W, height: 40, rx: 4, class: "dropbar amber" }, g); V.origin(r, LX + " " + (y + 20));
      tl.fromTo(r, { autoAlpha: 0 }, { autoAlpha: 1, duration: 0.3 }, tF - 0.5);
      tl.fromTo(r, { scaleX: 1 }, { scaleX: hi, duration: 1.2, ease: "power2.inOut", immediateRender: false }, tF);
      say(g, LX + W * hi + 18, y + 31, pc(F("nyepi_min")) + "% to " + pc(hi) + "%", "sh-val amber", "start", tF + 1.0); }
    src(t0, t1, "NASA Black Marble, daily, " + NY.year + " (grey: no clear view that night) · PLN, via detikBali");
  }
  {
    // what the record can miss; the blue light of white LEDs, on the band of colours the satellite sees
    const t0 = at("close.7", -0.3), t1 = at("close.8", -0.3), m = scene(t0, t1, "push"), g = layer(t0, t1, "push");
    kinPart(m, "close.7", 0, 5, { y: 120, w: 900, size: 66, em: ["miss"] });
    const lim = [["Lights already off when the satellites pass, at about " + F("pass_time") + " at night", "lights"], ["Lamps too faint to show", "lamps"], ["The blue light of white LEDs", "blue"], ["Nights under cloud", "nights"]];
    lim.forEach(([txt, w], i) => on(box(m, "limit", "<i>✕</i>" + txt, LX, [240, 346, 424, 502][i], 840), word("close.7", w, -0.2), null, { y: 12 }));
    const [y0, m0] = F("first_month").split("-").map(Number), [y1, m1] = F("latest_month").split("-").map(Number);
    tag(m, "The monthly record", MON[m0 - 1] + " " + y0 + " to " + MON[m1 - 1] + " " + y1, LX, 610, word("close.7", "monthly", -0.2), null, { w: 760, cls: "amber" });
    // the colours of light: the satellite sees from about 500 nanometres (the record's own figure) into the near infrared; the blue below
    // it, where white LEDs shine most, it misses
    const X0 = 1040, W = 760, NM = (n) => X0 + ((n - 380) / (900 - 380)) * W, YS = 420, tB = word("close.7", "blue", -0.3), sp = svgEl("g", {}, g);
    const N5 = +F("stars_text").match(/bluer than (\d+) nanometres/)[1];
    on(sp, tB, null, { in: 0.5 });
    svgEl("rect", { x: X0, y: YS, width: NM(700) - X0, height: 54, rx: 6, fill: "url(#g-spec)" }, sp);
    svgEl("rect", { x: NM(700), y: YS, width: NM(900) - NM(700), height: 54, rx: 6, class: "spec-ir" }, sp);
    svgEl("rect", { x: X0, y: YS - 6, width: NM(N5) - X0, height: 66, rx: 8, class: "spec-miss" }, sp);
    const br = svgEl("path", { d: "M" + NM(N5) + " " + (YS - 18) + "V" + (YS - 34) + "H" + NM(900) + "V" + (YS - 18), class: "spec-br" }, sp);
    T(sp, (NM(N5) + NM(900)) / 2, YS - 48, "what the satellite sees", "spec-l", "middle");
    T(sp, X0, YS + 96, "the blue light of white LEDs,", "spec-l hot", "start"); T(sp, X0, YS + 128, "which the satellite misses", "spec-l hot", "start");
    void br;
    src(t0, t1, "The study's limits · star counts and the satellites' blind spot: Kyba et al. (2023)");
  }
  {
    // on the website: your own regency
    const t0 = at("close.8", -0.3), t1 = at("close.9", -0.4), m = scene(t0, t1);
    reliefOn(t0, Object.assign({}, NIGHT, WIDE, { shiftX: 0.22, lightsK: 0.9 }));
    tl.to(RL, { camLon: 119.4, duration: t1 - t0, ease: "sine.inOut" }, t0);
    reliefOff(t1 + 0.2);
    const g = layer(t0, t1);
    svgEl("rect", { x: 0, y: 60, width: 1100, height: 820, fill: "url(#g-panel)" }, g);
    tag(m, "On openstudy.id/nightlights", "find your own regency", LX, 130, word("close.8", "find", -0.3), null, { w: 760, cls: "big-tag" });
    const bar = box(m, "ask-q", LENS("#9fdbe8") + "<span>Your regency or city</span>", LX, 290);
    on(bar, word("close.8", "regency:", -0.2), null, { y: 10 });
    [["How many of its people live where no light is seen", "how"], ["How bright its sky is", "bright"], ["The nearest place to see the Milky Way", "nearest"]].forEach(([s2, w], i) =>
      on(box(m, "find-row", "<i>" + (i + 1) + "</i>" + s2, LX, 410 + i * 100, 900), word("close.8", w, -0.2), null, { x: -16 }));
    src(t0, t1, "NASA Black Marble · relief: ETOPO 2022");
  }
  {
    V.nosub("close.9");
    V.endCard(at("close.9", -0.4), { asof: false, credits: D.credits });
    on(box(V.$("#end"), "asof-end", ASOF, 116, 730, 1700), at("close.9", 1.6), null, { y: 8 });
  }

  V.finish();
})();
