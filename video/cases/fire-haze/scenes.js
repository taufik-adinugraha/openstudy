/* The fires keep coming back. Can they be stopped? The pictures, cued to the narration: every scene starts and ends on a
 * line (V.at, V.end) or a spoken word (V.word), so the screen follows the voice; every figure comes from figures.json (V.F) or the
 * case's records through visuals.py (V.D). Deterministic only: no clock, no Math.random, no callbacks while seeking. Pictures stay
 * between y 100 and 820; the left margin is x 110. On-screen source lines say where each figure comes from.
 * Word rules: "fire detections" for a count; satellites show where land burned, not who lit the fire; land counts are totals for the
 * whole study; El Niño's index named wherever a value is shown; dams, wells, villages not shown to be the reason.
 */
(function () {
  const V = window.V, S = V.S, tl = V.tl, D = V.D, $ = V.$;
  const { at, end, word, F, nf, dec, scene, layer, box, T, svgEl, el, on, off, win, fade, pop, grow, draw, headline, hero, callout, label, image, kinetic, addU, label3d, laserBar, COL, rgba, mix, gmod, zap3 } = V;
  const LX = 110, RX = 1810, END = (c) => V.chap(c).end;
  const D3 = V.d3(), U = D3.studio, SP = D3.space, ST = D3.sat, RL = D3.relief;
  const rnd = V.rng(20261105);
  const pc = (x) => Math.round(x * 100);
  const MON = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"];
  const dayMonth = (iso) => { const [, m, d] = iso.split("-").map(Number); return d + " " + MON[m - 1]; };
  const longDate = (iso) => dayMonth(iso) + " " + iso.slice(0, 4);
  const md = (s) => { const [m, d] = s.split("-").map(Number); return d + " " + MON[m - 1]; };

  // ── grounds and openers ──
  V.atmosphere({
    hook: { base: ["#02040B", "#08101E"], a: "#13305E", b: "#5A2A12", motes: "star" },
    season: { base: ["#07060A", "#170E0A"], a: "#5A2A12", b: "#123A4A", motes: "ember" },
    peat: { base: ["#0A0805", "#1B140A"], a: "#4A3A14", b: "#3A1E10", motes: "ember" },
    ahead: { base: ["#0D0906", "#20160C"], a: "#6A4416", b: "#2A2A3A", motes: "haze" },
    who: { base: ["#03050C", "#0A1222"], a: "#173A6A", b: "#4A2410", motes: "dust" },
    stop: { base: ["#04080D", "#0E1822"], a: "#1E4A6A", b: "#2A3A2A", motes: "dust" },
    after: { base: ["#060A08", "#121C16"], a: "#2A5A3A", b: "#3A3A2A", motes: "dust" },
    close: { base: ["#02040B", "#060E20"], a: "#5A3A16", b: "#164A72", motes: "star" },
  });
  const OPEN = { season: "#FF9A4A", peat: "#E0B060", ahead: "#FFB547", who: "#7FE9FF", stop: "#7FD8FF", after: "#8FE0A8", close: "#FFD27A" };
  V.openers(OPEN, { skip: ["season", "peat", "ahead", "who", "stop", "after", "close"] });          // restyled chapters open on their own pictures, not a card (2: the season's smoke from space; 3: the block of peat)
  const FIRE = 0xff8a3d, FIRE15 = 0xffc06a, HOT = "#FFB27A";

  // ── helpers ──
  // where a figure comes from, small, at the bottom right of a picture
  const src = (t0, t1, text, o) => { o = o || {}; const g = gmod(); tl.fromTo(g, { autoAlpha: 0 }, { autoAlpha: 1, duration: 0.35 }, t0); tl.to(g, { autoAlpha: 0, duration: 0.35 }, t1 - 0.35); T(g, o.x == null ? RX : o.x, o.y || 852, text, "credit-svg", o.anchor || "end"); return g; };
  const tag = (parent, kicker, html, x, y, t0, t1, o) => { o = o || {};
    const b = box(parent, "pic-tag " + (o.cls || ""), (kicker ? "<small>" + kicker + "</small>" : "") + html, x, y, o.w); if (o.right) b.style.textAlign = "right"; on(b, t0, t1, { y: 12 }); return b; };
  // the last word of a section: what it comes to, in plain words, said and shown word by word, and left to rest before the next chapter
  const inShort = (id, o) => { o = o || {};
    const ch = V.L[id].chapter, t0 = at(id, -0.3), t1 = END(ch) + 0.1, m = scene(t0, t1, "cut");
    const b = kinetic(m, id, { x: LX, y: o.y == null ? 250 : o.y, w: o.w || 880, size: o.size || 66, em: o.em || [], cls: "short" });
    b.style.setProperty("--accent", o.accent || OPEN[ch]);
    b.children[1].textContent = "short ";
    const first = b.children[2]; first.textContent = first.textContent[0].toUpperCase() + first.textContent.slice(1);
    b.insertBefore(document.createElement("br"), b.children[2]);
    return { t0, t1, m };
  };
  // an svg text that comes in at t (and out at t1)
  const say = (g, x, y, text, cls, anchor, t, t1) => { const e = T(g, x, y, text, cls, anchor); on(e, t, t1, { y: 8, in: 0.35 }); return e; };
  // a bar as a solid block, lit from the upper left: the front face is the figure, true to the scale; the depth runs back and up
  const FACE = { cy: ["#8AE6F6", "#35C6E0", "#1A7F99", "#BDF2FB", "#12677D"], gas: ["#FFD998", "#FFB547", "#C47C1C", "#FFE8BF", "#99601A"], steel: ["#C8D3E0", "#8FA0B4", "#566577", "#E2E9F1", "#465465"], bad: ["#FFAB9C", "#F26D5B", "#AD3D2C", "#FFCABF", "#8E3020"],
    fire: ["#FFC79A", "#FF8A3D", "#B4541C", "#FFDDBF", "#8E4214"], land: ["#B9C6D3", "#8496A8", "#55667A", "#D8E1EA", "#445364"], peat: ["#8C6638", "#5E4020", "#3A2610", "#A98752", "#2A1A0A"], earth: ["#5F7D5C", "#465F47", "#2F4531", "#7D9A78", "#233525"], good: ["#9FF5D2", "#5BF0B0", "#2A9A6E", "#C7F9E3", "#1F8A62"] };
  const DEFS = $("#fx defs");
  const fl0 = svgEl("filter", { id: "f-floor", x: "-5%", y: "-100%", width: "110%", height: "300%" }, DEFS); svgEl("feGaussianBlur", { stdDeviation: 7 }, fl0);
  Object.keys(FACE).forEach((k) => { const lg = svgEl("linearGradient", { id: "face-" + k, x1: 0, x2: 0, y1: 0, y2: 1 }, DEFS); [0, 1, 2].forEach((i) => svgEl("stop", { offset: i * 50 + "%", "stop-color": FACE[k][i] }, lg)); });
  const block = (g, x, y, w, h, cls, o) => { o = o || {};
    const Dp = o.depth == null ? Math.max(6, Math.min(16, Math.round(h * 0.26))) : o.depth, tone = FACE[cls], b = svgEl("g", { class: "block " + cls }, g);
    if (tone || o.tone) svgEl("rect", { x: x + 4, y: y + h - 3, width: w + Dp, height: Math.min(22, Math.max(8, h * 0.3)), rx: 4, class: "b-floor", filter: "url(#f-floor)" }, b);
    const top = svgEl("path", { d: "M" + x + " " + y + "L" + (x + Dp) + " " + (y - Dp) + "H" + (x + w + Dp) + "L" + (x + w) + " " + y + "Z", class: "b-top" }, b);
    const side = svgEl("path", { d: "M" + (x + w) + " " + y + "L" + (x + w + Dp) + " " + (y - Dp) + "V" + (y + h - Dp) + "L" + (x + w) + " " + (y + h) + "Z", class: "b-side" }, b);
    const front = svgEl("rect", { x, y, width: w, height: h, class: "b-front" }, b);
    if (tone) { front.setAttribute("fill", "url(#face-" + cls + ")"); top.setAttribute("fill", tone[3]); side.setAttribute("fill", tone[4]); svgEl("rect", { x, y, width: w, height: Math.max(1.5, h * 0.03), class: "b-edge" }, b); }
    if (o.tone) { front.setAttribute("fill", o.tone[0]); top.setAttribute("fill", o.tone[1]); side.setAttribute("fill", o.tone[2]); }
    return b; };
  // a horizontal bar on a shared scale, shot out like a laser (o.plain: it just grows); a vertical one rises from its base
  const hb = (g, x0, y, w, h, cls, t, d, o) => { o = o || {}; w = Math.max(2, w); const r = block(g, x0, y, w, h, cls, o);
    if (o.plain) grow(r, x0, y + h / 2, t, d || 0.9); else laserBar(r, x0, y, w, h, t, d || 0.9, { sparks: o.sparks }); return r; };
  // (the electric-car video's rule for a bar's depth, by its thickness across: so an upright bar w wide is as deep as a lying bar w
  //  tall; the owner, 2026-11-06: "why the bar chart in fire haze not the same as in electric car?")
  const depthOf = (thick) => Math.max(6, Math.min(16, Math.round(thick * 0.26)));
  const vb = (g, x, base, w, h, cls, t, d, o) => { const r = block(g, x, base - h, w, h, cls, Object.assign({ depth: depthOf(w) }, o)); grow(r, x, base, t, d || 0.9, "y"); return r; };

  // ── the studio, as in the electric-car video: a shot fitted before it fades in, then moved in steps; a label on a point ──
  const shot = (t0, t1, cam0, o) => { o = o || {};
    const fi = o.fin == null ? 0.6 : o.fin, fo = o.fout == null ? 0.45 : o.fout;
    tl.set(U, Object.assign({ tx: 0, ty: 1, tz: 0, dist: 20, az: 0, el: 16, fov: 30, shiftX: 0, shiftY: 0 }, cam0), t0);
    tl.fromTo(U, { on: 0 }, { on: 1, duration: fi, ease: "sine.out", immediateRender: false }, t0);
    tl.to(U, { on: 0, duration: fo, ease: "sine.in" }, t1 - fo); };
  const move = (t, d, cam, ease) => tl.to(U, Object.assign({}, cam, { duration: d, ease: ease || "sine.inOut" }), t);
  const lab = (html, x, y, z, t0, t1, cls, o) => { o = o || {}; const w = o.w || 300;
    return label3d("studio", html, { x, y, z, dx: o.dx == null ? -w / 2 : o.dx, dy: o.dy == null ? -96 : o.dy }, t0, t1 == null ? null : Math.max(t1, t0 + 1.0), { cls: cls || "", w }); };
  // a dark fall-off behind the words on the left, over a 3D picture that runs behind them
  const panel = (t0, t1) => svgEl("rect", { x: 0, y: 0, width: 1160, height: 1080, fill: "url(#pp-panel)" }, layer(t0, t1, "cut"));
  const spot = (html, x, y, z, t0, t1, o) => lab(html, x, y, z, t0, t1, "place side " + ((o && o.cls) || ""), Object.assign({ w: 320, dx: 18, dy: -18 }, o));
  // a block of peatland cut open (the kit's "peat" kind), shown from t0 to t1 with its clock running; its numbers are tweened to act
  // the lines out. Depths are metres below the surface; a metre is one unit
  const PEAT0 = { w: 10, d: 4.4, h: 3, base: 0.55, build: 1, on: 1, table: 0, drop: 0, wet: 0.25, pond: 0, fall: 0, canal: 0, cx: 1.6, cw: 1, cd: 2, dam: 0, well: 0,
    wx: -2.6, spray: 0, dry: 0, fire: 0, fx0: -2.8, fx: -2.8, smoke: 0, law: 0, lawD: F("wt_limit"), staff: 0, hl: 0, trees: 1, burn: 0, regrow: 0, t: 0, seed: 5 };
  const peatU = (o, t0, t1) => { const it = addU(Object.assign({ kind: "peat" }, PEAT0, o), t0, t1);
    tl.fromTo(it, { t: 0 }, { t: t1 - t0, duration: t1 - t0, ease: "none", immediateRender: false }, t0); return it; };
  // (a 2D picture redrawn in 3D still takes its random draws, so every later scene keeps the layout it was checked with)
  const burnRnd = (n) => { for (let i = 0; i < n; i++) rnd(); };

  // ── gradients the drawings use ──
  const grad = (id, stops, o) => { o = o || {};
    const g = svgEl(o.radial ? "radialGradient" : "linearGradient", o.radial ? { id } : { id, x1: 0, y1: 0, x2: o.x2 == null ? 0 : o.x2, y2: o.y2 == null ? 1 : o.y2 }, DEFS);
    stops.forEach(([off0, c, a]) => svgEl("stop", { offset: off0, "stop-color": c, "stop-opacity": a == null ? 1 : a }, g)); };
  grad("g-scrim", [[0, "#02050A", 0], [0.42, "#02050A", 0.72], [1, "#02050A", 0.86]]);
  grad("a-earth", [[0, "#C86A3C"], [1, "#6E2C16"]]);
  grad("a-coin", [[0, "#FFF4C4"], [0.55, "#FFCB4D"], [1, "#B9821A"]], { radial: true });
  grad("a-ember", [[0, "#FFF4C2"], [0.34, "#FFC15A"], [0.72, "#F06A1E"], [1, "#B2401A"]], { radial: true });
  grad("a-ash", [[0, "#3A414C"], [1, "#20252D"]], { radial: true });
  grad("p-sky", [[0, "#1A2A3A"], [1, "#3A3222"]]);
  grad("p-peat", [[0, "#5A3A1C"], [0.5, "#43290F"], [1, "#2A1808"]]);
  grad("p-water", [[0, "#3FA8D8", 0.22], [1, "#1A5878", 0.36]]);
  grad("p-glow", [[0, "#FFE2A0", 0.95], [0.35, "#FF8A3D", 0.75], [1, "#C2361A", 0]], { radial: true });
  grad("p-leaf", [[0, "#3E6A3A"], [1, "#1E3A1E"]]);
  grad("pp-panel", [[0, "#060A12", 0.88], [0.72, "#060A12", 0.74], [1, "#060A12", 0]], { x2: 1, y2: 0 });
  const poly = (pts) => "M" + pts.map((p) => p[0].toFixed(1) + " " + p[1].toFixed(1)).join("L") + "Z";
  // an ember: lit, it glows; unlit, it's a dark lump of the same size
  const ember = (g, x, y, r, lit) => { const e = svgEl("g", {}, g);
    if (lit) { svgEl("circle", { cx: x, cy: y, r: r * 1.5, fill: "#FF8A3D", opacity: 0.22, filter: "url(#f-glow)" }, e); svgEl("circle", { cx: x, cy: y, r, fill: "url(#a-ember)" }, e); }
    else svgEl("circle", { cx: x, cy: y, r, fill: "url(#a-ash)", stroke: "rgba(228,235,242,0.28)", "stroke-width": 1.5 }, e);
    return e; };
  // a heap of n embers rising from a line at (cx, y)
  const heap = (g, cx, y, n, t, R0) => { R0 = R0 || 190; for (let i = 0; i < n; i++) { const a = rnd() * Math.PI, r = Math.sqrt(rnd()) * R0, x = cx + Math.cos(a) * r * (rnd() < 0.5 ? -1 : 1), yy = y - 12 - Math.abs(Math.sin(a)) * r * 0.95 * (1 - Math.abs(x - cx) / (R0 + 25));
    const e = svgEl("circle", { cx: x.toFixed(1), cy: yy.toFixed(1), r: (4.5 + rnd() * 4.5).toFixed(1), class: "ember-dot" }, g); tl.fromTo(e, { autoAlpha: 0, y: -40 }, { autoAlpha: 1, y: 0, duration: 0.35 }, t + (i / n) * 1.2); } };
  // a hundred embers in ten rows, some lit, for a share of 100
  const emberTop = (y0, step, n) => y0 + (9 - Math.floor((n - 1) / 10)) * step;
    const scrim = (t0, t1) => svgEl("rect", { x: 0, y: 800, width: 1920, height: 280, fill: "url(#g-scrim)" }, layer(t0, t1, "cut"));
  const hundredEmbers = (g, x0, y0, step, n, cls, t, st, from) => { const i0 = from || 0; for (let i = i0; i < n; i++) { const e = svgEl("circle", { cx: x0 + (i % 10) * step, cy: y0 + (9 - Math.floor(i / 10)) * step, r: step * 0.34, class: "ember-dot " + (cls || "") }, g); tl.fromTo(e, { autoAlpha: 0, scale: 0.2, transformOrigin: "50% 50%" }, { autoAlpha: 1, scale: 1, duration: 0.25 }, t + (i - i0) * (st || 0.012)); } };
  // a small school: walls, a roof, a door
  const school = (g, x, y, s, cls) => { const b = svgEl("g", {}, g); svgEl("path", { d: "M" + x + " " + (y + s * 0.42) + "L" + (x + s / 2) + " " + y + "L" + (x + s) + " " + (y + s * 0.42) + "Z", fill: cls || "#FFD27A" }, b); svgEl("rect", { x: x + s * 0.1, y: y + s * 0.42, width: s * 0.8, height: s * 0.5, fill: "#8FA3B8" }, b); svgEl("rect", { x: x + s * 0.42, y: y + s * 0.62, width: s * 0.16, height: s * 0.3, fill: "#1A2432" }, b); return b; };

  // ── the search box of the opening, and a question coming back in it ──
  const curly = (s) => s.replace(/'/g, "’");
  const LENS = (stroke) => '<svg viewBox="0 0 24 24" fill="none" stroke="' + stroke + '" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="11" cy="11" r="7"/><path d="M20 20l-3.5-3.5"/></svg>';
  const ask = (parent, q, a, x, y, t, tA, t1, o) => { o = o || {};
    on(box(parent, "ask-q", LENS("#9fdbe8") + "<span>" + curly(q) + "</span>", x, y), t, t1, { y: 10, in: 0.35 });
    on(box(parent, "ask-a " + (o.cls || "good"), a, x, y + 84, o.w || 1100), tA, t1, { y: 14, in: 0.4 }); };
  const means = (parent, html, x, y, t, t1, o) => tag(parent, o && o.kicker != null ? o.kicker : "That means", html, x, y, t, t1, Object.assign({ w: 720, cls: "means" }, o));
  const blink = (e, t0, t1) => { for (let t = t0, v = 1; t < t1 - 0.05; t += 0.53, v = 1 - v) tl.set(e, { opacity: v }, t); };
  function searchAsk(parent, ids, o) {
    const k = (o.size || 42) / 42, u = (n) => n * k, tOut = o.out;
    ids.forEach((id) => V.nosub(id));
    const lineOf = (id) => V.L[id], sayIt = (id) => curly(lineOf(id).words.map((w) => w[0]).join(" "));
    const b = box(parent, "sask", "", o.x, o.y, o.w);
    b.style.setProperty("--k", k.toFixed(4));
    el("div", "sask-lab", b, "<i></i><span>" + (o.label || "") + "</span>");
    const bar = el("div", "sask-bar", b, LENS("#9fdbe8")), q = el("div", "sask-q", bar);
    const tIn = Math.max(0, at(ids[0]) - 0.7);
    tl.fromTo(b, { autoAlpha: 0, y: u(18) }, { autoAlpha: 1, y: 0, duration: 0.5, ease: "power3.out" }, tIn);
    const chars = [], ws = lineOf(ids[0]).words;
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
  // beside the hopeful fact (stop.5, stop.10): it is one year against one year; counted over whole years, 2014 (before the works) and
  // 2019 sit at about the same share of 2015's (data/checks/PR-1.json, peat.per_year, through make_figures.py)
  const ONEYEAR = "One year against one year. Counted over whole years: 2014, before the works, " + pc(F("pr1_share14")) + "% of 2015; 2019, " + pc(F("pr1_share19")) + "%.";
  const ASOF = "Made " + V.month(D.asof.made) + " · data " + D.asof.data_from + " to " + D.asof.data_to;

  // ── western Indonesia in relief, from the south: Sumatra on the left, Kalimantan on the right (the study area, 95–119°E) ──
  const WEST = { camLon: 107.8, camLat: -19.6, camAlt: 13.6, tgtLon: 108.1, tgtLat: -0.6, tgtAlt: 0, fov: 36, shiftX: 0.07, shiftY: 0.05 };
  const KALI = { camLon: 113.4, camLat: -11.0, camAlt: 6.8, tgtLon: 113.2, tgtLat: -1.4, tgtAlt: 0, fov: 36, shiftX: 0.16, shiftY: 0.04 };
  const DUSK = { night: 0.38, lightsK: 0.05, sweepLon: 200, dim: 0.3, glow: 0, lift: 0, exag: 7, borders: 0, hotK: 0, hotLift: 0, litK: 0, lowK: 0, fog: 0.006, lightsMix: 1 };
  const NIGHT = { night: 0.82, lightsK: 0.55, sweepLon: 200, dim: 0.5, glow: 0, lift: 0, exag: 7, borders: 0, hotK: 0, hotLift: 0, litK: 0, lowK: 0, fog: 0.006, lightsMix: 1 };
  const HP = { map: { vb: D.map.vb, list: D.map.provinces.map((p) => ({ code: p.code, d: p.d })) }, fill: {}, order: ["61", "62"], n: 2, k: 0, mode: 0, key: "", stroke: [230, 200, 160, 0], strokeW: 1.2 };
  SP.regions = [{ box: [190, -5, 240, 5], k: 0, color: 0xffd27a }];
  // a picture laid on the globe (the sea's warmth against normal; the season's fire detections) and a cluster of rain clouds
  SP.drape = { tex: "t-sst", k: 0, gain: 1.25, swath: 0 }; SP.land = 0; ST.moon = 0;      // (every number tweened is there from the start)
  SP.storm = { lon: 122, lat: -1, r: 13, k: 0, seed: 3.1 };
  Object.assign(RL, { map: D.map, heat: HP, hot: [], rings: [], arcs: [], overlay: { a: "t-peat", b: "t-peat", box: D.peat_box, k: 0, wipe: 1, dark: 0.15, rep: 0 }, sparks: { pts: [], n: 0, fallN: 30, h: 0.3, size: 0.01, color: FIRE, k: 0 } });
  const lin = (r, g, b, a) => [r, g, b].map((c) => { const x = c / 255; return Math.round(255 * (x <= 0.04045 ? x / 12.92 : Math.pow((x + 0.055) / 1.055, 2.4))); }).concat([a]);
  const rest = (o) => Object.assign({ columns: [], markers: [] }, o);
  const place = (html, lon, lat, t0, t1, o) => { o = o || {}; const w = o.w || 300; return label3d("relief", html, { lon, lat, alt: o.alt == null ? 0.1 : o.alt, dx: o.dx == null ? 18 : o.dx, dy: o.dy == null ? -18 : o.dy }, t0, t1, { cls: "place side " + (o.cls || ""), w }); };
  const reliefOn = (t0, cfg) => { tl.set(RL, rest(cfg), t0 - 0.05); tl.fromTo(RL, { on: 0 }, { on: 1, duration: 0.7, ease: "sine.out", immediateRender: false }, t0); };
  const reliefOff = (t) => tl.to(RL, { on: 0, duration: 0.5, ease: "sine.in" }, t - 0.5);
  // the season replayed: every square with fire detections that day falls onto the map as a spark, day by day from 1 August to
  // 16 October; a date and a running count add each day's detections (the record's own daily sums)
  const SEA = D.season, ND = SEA.y26.daily.length;
  const replay = (yr, t0, t1, o) => { o = o || {};
    const Y = SEA["y" + yr.slice(2)], dt = (t1 - t0) / ND;
    tl.set(RL.sparks, { pts: Y.pts, n: 0, fallN: o.fallN || 260, h: o.h || 0.55, size: o.size || 0.014, color: o.color || FIRE, k: o.k || 1 }, t0 - 0.02);
    for (let d = 0; d < ND; d++) tl.to(RL.sparks, { n: Y.start[d + 1] + (o.fallN || 260), duration: dt, ease: "none" }, t0 + d * dt);
    if (o.clock) {
      const ck = box(o.clock, "dayclock", "", o.cx || LX, o.cy || 600, 560), dl = el("div", "dc-d", ck), nm = el("div", "dc-n", ck); el("div", "dc-c", ck, "fire detections, " + yr);
      let run = 0; const [m0, d0] = SEA.from.split("-").map(Number);
      for (let d = 0; d < ND; d++) { run += Y.daily[d]; const day = new Date(Date.UTC(Number(yr), m0 - 1, d0 + d));
        tl.set(dl, { textContent: day.getUTCDate() + " " + MON[day.getUTCMonth()] + " " + yr }, t0 + d * dt);
        tl.set(nm, { textContent: nf(run) }, t0 + (d + 1) * dt - 0.01); }
      on(ck, t0 - 0.2, o.out, { in: 0.35 });
      return ck;
    } };
  // the peat cut-away, drawn when needed: a living swamp forest on old plant matter, the water high; a canal can cut in, the water can
  // drop, a fire can creep under the surface
  let cutN = 0;
  const peatSection = (parent, o) => { o = o || {};
    const X = o.x == null ? 860 : o.x, Y = o.y == null ? 260 : o.y, W = o.w || 960, H = o.h || 500, G = Y + 140, g = svgEl("g", {}, parent), cid = "pclip-" + ++cutN;
    svgEl("rect", { x: X, y: Y, width: W, height: H, rx: 22 }, svgEl("clipPath", { id: cid }, DEFS));
    const k = svgEl("g", { "clip-path": "url(#" + cid + ")" }, g);
    svgEl("rect", { x: X, y: Y, width: W, height: G - Y + 4, fill: "url(#p-sky)" }, k);
    svgEl("rect", { x: X, y: G, width: W, height: H - (G - Y), fill: "url(#p-peat)" }, k);
    for (let i = 0; i < 90; i++) { const x = X + rnd() * W, y = G + 14 + rnd() * (H - (G - Y) - 30), l = 18 + rnd() * 46, a = (rnd() - 0.5) * 0.9;
      svgEl("path", { d: "M" + x.toFixed(1) + " " + y.toFixed(1) + "l" + (l * Math.cos(a)).toFixed(1) + " " + (l * Math.sin(a)).toFixed(1), class: "fibre" }, k); }
    const canal = svgEl("path", { d: "M" + (X + W * 0.55) + " " + (G - 1) + "h120l-26 170h-68z", class: "canal-cut" }, k);
    const water = svgEl("rect", { x: X, y: G + 8, width: W, height: H, fill: "url(#p-water)" }, k);
    const wline = svgEl("line", { x1: X, x2: X + W, y1: G + 8, y2: G + 8, class: "wline" }, k);
    const wlab = T(k, X + 18, G + 34, "the water line", "wlab");
    const trees = svgEl("g", {}, k);
    for (let i = 0; i < 16; i++) { const x = X + 20 + i * (W - 40) / 15 + (rnd() - 0.5) * 30, h = 62 + rnd() * 40, r = 22 + rnd() * 12, t = svgEl("g", { transform: "translate(" + x.toFixed(1) + " " + G + ")" }, trees);
      svgEl("path", { d: "M-3 0V" + (-h) + "H3V0Z", fill: "#2A1C10" }, t);
      [[0, -h, r], [-r * 0.6, -h + r * 0.5, r * 0.75], [r * 0.6, -h + r * 0.45, r * 0.7]].forEach(([cx, cy, rr]) => svgEl("circle", { cx, cy, r: rr, fill: "url(#p-leaf)" }, t)); }
    const glow = svgEl("ellipse", { cx: X + W * 0.3, cy: G + 54, rx: 40, ry: 22, fill: "url(#p-glow)" }, k);
    const smoke = svgEl("g", {}, k);
    gsap.set([canal, glow], { autoAlpha: 0 });
    svgEl("rect", { x: X, y: Y, width: W, height: H, rx: 22, class: "pframe" }, g);
    return { g, k, water, wline, wlab, wat: [water, wline, wlab], trees, canal, glow, smoke, X, Y, W, H, G }; };
  const wisp = (Sc, x, t, n) => { for (let i = 0; i < (n || 6); i++) V.puff(Sc.smoke, x + (rnd() - 0.5) * 60, Sc.G, x + (rnd() - 0.5) * 140, Sc.G - 90 - rnd() * 60, t + i * 0.45, { r0: 6, r1: 34, d: 2.6, a: 0.55 }); };
  // seven equal pieces of land, one of them peat
  const PX0 = 110, PW = 224, PGAP = 14, PY = 570, PH = 100, PD = 22;
  const pieceX = (i) => PX0 + i * (PW + PGAP);
  const pieces = (g, t, o) => { o = o || {}; const out = []; for (let i = 0; i < 7; i++) { const b = block(g, pieceX(i), PY, PW, PH, i ? "earth" : "peat", { depth: PD }); on(b, t + (o.step == null ? 0.16 : o.step) * i, null, { y: 18, in: 0.4 }); out.push(b); } return out; };

  // ═════════════ 1 · the question ═════════════
  {
    // the Earth turns to Sumatra and Borneo, a haze drifting west over them; the questions over it
    const tGo = at("hook.5", -0.3);
    tl.set(SP, { rot: 0, lookR: 0, shiftX: 0.31, shiftY: 0, fov: 30, sunLat: 2, clouds: 0.62, chase: 0 }, 0);
    tl.fromTo(SP, { on: 0 }, { on: 1, duration: 1.0, ease: "power1.out" }, 0);
    tl.fromTo(SP, { camLon: 82, camLat: -6, camDist: 4.2, sunLon: 96, cloudShift: 0 }, { camLon: 108, camLat: -1, camDist: 3.05, sunLon: 118, cloudShift: 0.008, duration: tGo, ease: "sine.inOut" }, 0);
    tl.to(SP, { on: 0, duration: 0.8, ease: "sine.in" }, tGo - 0.5);
    T(layer(0, tGo, "cut"), LX, 870, ASOF + " · Earth: NASA Blue Marble", "credit-svg");
    const hz = scene(3.2, tGo + 0.1, "cut");
    [[1230, 380, 560, 320, 0.8], [1120, 470, 520, 270, 0.7], [1290, 480, 500, 290, 0.62]].forEach(([x, y, w, h, a], i) => { const b = box(hz, "hazeveil", "", x, y, w); b.style.height = h + "px"; tl.fromTo(b, { x: 90 + i * 30, opacity: 0 }, { x: -110, opacity: a, duration: tGo - 3.2, ease: "sine.out" }, 3.2); });
    const m = scene(0, tGo + 0.1);
    searchAsk(m, ["hook.1", "hook.2", "hook.3"], { x: LX, y: 170, w: 740, size: 36, label: "What people ask", out: at("hook.4", -0.2) });
    kinetic(m, "hook.4", { x: LX, y: 250, w: 680, size: 70, em: ["back", "stopped?"], out: tGo + 0.1 });
  }
  // ── from here the opening is one moving world, not slides (restyled 7 November 2026). NASA's photograph fills the frame; one
  //    relief map then carries the schools, the bill, the fifteen years and the warnings; the questions about the dams and the dry
  //    peat are asked of blocks of peat in 3D; the map comes back for the promise. No headline or tag strips and no subtitles: the
  //    voice carries the words, and each label is pinned to what it names.
  //    (A relief column keeps the colour and the light it was first drawn with, so an index means one thing all through the
  //    video: 0 is 2015's gold and 1 is 2026's orange, both columns of light, as chapter 2 draws them; 2 to 14 the other years'
  //    steel light; 15 to 114 the bill's hundred plain blocks; 115 and 116 its lit ones.)
  // the restyle's own helpers, for every restyled chapter: a stamp at the lower left, a count, a rolling number, a credit line,
  // part of a line set big
  const STAMP = (parent, x, y) => box(parent, "datestamp", "", x, y, 760);
  const counter1 = (parent, cls, num, cap, x, y) => box(parent, "cnt " + cls, '<div class="cnt-n">' + num + '</div><div class="cnt-c">' + cap + "</div>", x, y, 860);
  // a number rolling up to its value in steps, eased, written as the narration writes it
  const roll = (numEl, value, t0, d, fmt) => { const n = 24; for (let k = 1; k <= n; k++) { const e = 1 - Math.pow(1 - k / n, 3); tl.set(numEl, { textContent: fmt(k === n ? value : Math.round(value * e)) }, t0 + ((k - 1) / (n - 1)) * d); } };
  const CRED1 = (t0, t1, text) => src(t0, t1, text, { x: LX, anchor: "start", y: 870 });     // (above the subtitles)
  // part of a line set big, each word rising as it is said (words i0 to i1 - 1)
  const kkey = (s) => s.toLowerCase().replace(/[^a-z0-9]/g, "");
  const kinPart = (parent, id, i0, i1, o) => {
    const b = box(parent, "kin " + (o.cls || ""), "", o.x, o.y, o.w); if (o.size) b.style.fontSize = o.size + "px";
    const em = new Set((o.em || []).map(kkey)), ws = V.L[id].words.slice(i0, i1);
    ws.forEach((w) => { const sp = el("span", em.has(kkey(w[0])) ? "em" : "", b); sp.textContent = w[0] + " ";
      tl.fromTo(sp, { autoAlpha: 0, y: 26 }, { autoAlpha: 1, y: 0, duration: 0.32, ease: "power3.out" }, w[1] - 0.06); });
    tl.set(b, { autoAlpha: 1 }, ws[0][1] - 0.1);
    if (o.out != null) off(b, o.out, 0.45);
    V.nosubWords(id, i0, i1);                                       // (words set big are not subtitled as well)
    return b; };
  {
  const STEEL = 0x9fb4cc, PLAIN = 0x6c7a89, Y0 = 2012, Y1 = 2026, YRS = [];
  for (let y = Y0; y <= Y1; y++) YRS.push(y);
  const yMax = Math.max(...YRS.map((y) => F("y" + y)));
  const YCOL = YRS.map((y, i) => ({ y, lon: 106.5 + i * 0.44, lat: -4.85, h: (3.0 * F("y" + y)) / yMax, w: 0.26, color: y === 2015 ? FIRE15 : y === 2026 ? FIRE : STEEL, grow: 0, laser: true, zap: 0 }));
  const ycol = (y) => YCOL[y - Y0];
  const WS = 0.2, WZ = 0.15, WAF = [];
  for (let i = 0; i < 100; i++) WAF.push({ lon: 108.75 + (i % 10) * WS, lat: -5.75 + Math.floor(i / 10) * WS, h: WZ, w: WZ, color: PLAIN, grow: 0 });
  const GDP = F("cost_2015_gdp");                                   // 1.9: one block lit whole, the next nine tenths of the way up
  const LIT = [{ lon: WAF[0].lon, lat: WAF[0].lat, h: WZ * 1.03, w: WZ * 1.1, color: FIRE, grow: 0 },
    { lon: WAF[1].lon, lat: WAF[1].lat, h: WZ * (GDP - 1), w: WZ * 1.1, color: FIRE, grow: 0 }];
  const HOOKCOLS = [ycol(2015), ycol(2026)].concat(YCOL.filter((c) => c.y !== 2015 && c.y !== 2026), WAF, LIT);

  {
    // NASA's photograph of the smoke over Borneo, 1 September 2026, filling the frame on a slow push; NASA's words set big over the
    // dark sea at its lower left, then "2026 was one of those years." The camera goes on through the picture, down to the map
    const tP = at("hook.5", -0.3), t1 = at("hook.6", -0.3), m = scene(tP - 0.3, null, "cut");
    const kb = box(m, "kbwrap photowrap", "", 0, 0, 1920); kb.style.height = "1080px";
    const img = el("img", "bleed", kb); img.src = "assets/nasa-smoke.jpg"; img.style.width = "100%"; img.style.height = "100%";
    tl.fromTo(kb, { autoAlpha: 0 }, { autoAlpha: 1, duration: 0.7, ease: "sine.out" }, tP - 0.3);       // in as the globe fades
    tl.fromTo(kb, { scale: 1.04, x: 30, y: 0 }, { scale: 1.14, x: -50, y: -16, duration: t1 - 0.2 - (tP - 0.3), ease: "none" }, tP - 0.3);
    tl.to(kb, { scale: 1.55, x: -260, y: -70, duration: 1.1, ease: "power2.in" }, t1 - 0.2);            // through the picture
    tl.to(m, { autoAlpha: 0, duration: 0.5, ease: "sine.in" }, t1 + 0.4);
    const vg = box(m, "vig photoveil", "", 0, 0, 1920); vg.style.height = "1080px";
    const t26 = word("hook.5", "2026", -0.25);
    on(box(m, "qkick", "NASA, on Indonesia's worst drought years", LX, 452, 900), word("hook.5", "NASA", -0.2), t26 - 0.1, { in: 0.35, y: 8 });
    kinPart(m, "hook.5", 7, 25, { x: LX, y: 500, w: 1020, size: 62, cls: "quote", em: ["blankets", "weeks", "millions"], out: t26 - 0.1 });
    kinPart(m, "hook.5", 25, 31, { x: LX, y: 540, w: 1240, size: 112, cls: "quote", em: ["2026"], out: t1 + 0.3 });
    on(box(m, "pcredit photocredit", "Smoke over Borneo, 1 September 2026 · red dots: NASA's own fire detections · NASA Earth Observatory image by Lauren Dauphin, MODIS data from NASA EOSDIS LANCE and GIBS/Worldview", LX, 868, 1700), tP + 0.4, t1 + 0.1, { in: 0.35 });
  }
  {
    // the schools, on the map: the provinces where schools sent pupils home light up, and most of the schools were in West
    // Kalimantan. Then the bill: 2015's season falls onto the same map, and its cost stands in the Java Sea as a hundred blocks,
    // everything Indonesia produced that year, 1.9 of them lit
    const t0 = at("hook.6", -0.3), t1 = at("hook.7", -0.3);
    const tS = word("hook.6", "12,874", -0.3), tPu = word("hook.6", "1.43", -0.3), tWB = word("hook.6", "World", -0.3), t15 = word("hook.6", "2015", -0.3);
    const tC = word("hook.6", "221", -0.3), t19 = word("hook.6", "1.9", -0.2), tEv = word("hook.6", "everything", -0.2);
    const VSCH = { camLon: 109.4, camLat: -16.2, camAlt: 11.2, tgtLon: 109.8, tgtLat: -0.4, tgtAlt: 0, fov: 36, shiftX: 0.1, shiftY: 0.1 };
    reliefOn(t0 + 0.3, Object.assign({}, DUSK, VSCH, { camAlt: 21, camLat: -27, borders: 0.3, columns: HOOKCOLS, hot: ["61", "62", "63", "64", "65", "15"], hotK: 0, hotLift: 0 }));
    tl.to(RL, { camAlt: VSCH.camAlt, camLat: VSCH.camLat, duration: 2.4, ease: "power2.out" }, t0 + 0.3);
    tl.to(RL, { camLon: 110.3, tgtLon: 110.6, camAlt: 10.2, duration: tWB - t0 - 2.7, ease: "sine.inOut" }, t0 + 2.7);     // easing in on West Kalimantan
    tl.to(RL, { hotK: 1, hotLift: 0.1, duration: 0.8, ease: "sine.out" }, tS);
    const mA = scene(t0, tWB + 0.4, "cut");
    const st = STAMP(mA, LX, 812); st.textContent = "By 1 September 2026"; on(st, t0 + 0.8, tWB, { in: 0.35, y: 8 });
    const cA = counter1(mA, "", "0", "schools sent pupils home to learn", LX, 150), nA = cA.querySelector(".cnt-n");
    on(cA, tS - 0.1, tWB, { in: 0.3, y: 10 }); roll(nA, F("schools_2026"), tS - 0.1, 1.4, nf);
    on(counter1(mA, "", "about " + F("pupils_2026_m") + " million", "pupils", LX, 330), tPu, tWB, { in: 0.3, y: 10 });
    place("<small>West Kalimantan</small>" + nf(F("schools_wkal_2026")) + " of the schools", D.centres["61"][0], D.centres["61"][1], tS + 1.2, tWB, { w: 340 });
    CRED1(t0 + 0.8, tWB, "Schools learning from home by 1 September 2026: InfoPublik, 4 September 2026 · their provinces: InfoPublik, 2 September 2026 · relief: NASA Blue Marble on ETOPO 2022");
    // 2015: its season falls onto the same map; then the bill
    tl.to(RL, { hotK: 0, hotLift: 0, duration: 0.6 }, tWB);
    tl.to(RL, { camLon: WEST.camLon, camLat: WEST.camLat, camAlt: WEST.camAlt, tgtLon: WEST.tgtLon, tgtLat: WEST.tgtLat, shiftX: 0.1, shiftY: 0.05, duration: 2.2, ease: "sine.inOut" }, tWB);
    tl.set(RL.sparks, { pts: SEA.y15.pts, n: 0, fallN: 700, h: 0.6, size: 0.09, color: FIRE15, k: 1.3 }, t15 - 0.05);
    tl.to(RL.sparks, { n: SEA.y15.pts.length + 700, duration: 2.6, ease: "power1.inOut" }, t15);
    const mB = scene(tWB, t1 + 0.2, "cut");
    const s15 = STAMP(mB, LX, 812); s15.textContent = "2015 · " + md(SEA.from) + " to " + md(SEA.to); on(s15, t15 - 0.1, tC + 0.6, { in: 0.35, y: 8 });
    on(counter1(mB, "c15", "Rp " + F("cost_2015_tn") + " trillion", "the 2015 fires' cost, at least: the World Bank's estimate", LX, 150), tC, t1, { in: 0.3, y: 10 });
    // down to the Java Sea, where a hundred blocks drop in: everything Indonesia produced in 2015, one percent each
    tl.to(RL.sparks, { k: 0.35, duration: 0.8 }, tC);
    tl.to(RL, { camLon: 109.65, camLat: -8.4, camAlt: 2.5, tgtLon: 109.65, tgtLat: -4.8, shiftX: 0.16, shiftY: 0.08, duration: 2.6, ease: "sine.inOut" }, tC - 0.2);
    tl.to(RL, { camLon: 110.25, camAlt: 2.3, duration: t1 - (tC + 2.4), ease: "sine.inOut" }, tC + 2.4);
    WAF.forEach((c, i) => tl.to(c, { grow: 1, duration: 0.35, ease: "power2.out" }, tC + 0.9 + i * 0.012));
    tl.to(LIT[0], { grow: 1, duration: 0.5, ease: "power2.out" }, t19);
    tl.to(LIT[1], { grow: 1, duration: 0.5, ease: "power2.out" }, t19 + 0.35);
    place("<small>The 2015 fires' cost</small><b>" + GDP + " percent</b>", LIT[0].lon, LIT[0].lat, t19 + 0.5, t1, { alt: WZ + 0.03, w: 320, dx: -342, dy: -10, cls: "rt" });
    place("<small>Everything Indonesia produced in 2015</small>a hundred blocks, one percent each", (WAF[94].lon + WAF[95].lon) / 2, WAF[95].lat, tEv, t1, { alt: WZ + 0.03, w: 520, dx: -260, dy: -96, cls: "mid nodot" });
    CRED1(tWB + 0.4, t1, "World Bank, 2016: the 2015 fires cost at least Rp " + F("cost_2015_tn") + " trillion, " + GDP + "% of Indonesia's 2015 GDP · 2015's fire detections: NASA FIRMS, VIIRS on Suomi NPP");
  }
  {
    // "Haze is the smoke from these fires": the blocks go, the camera rises over western Indonesia and 2026's season falls onto it
    // day by day, the date running; then the fifteen seasons the study counted stand in the Java Sea as columns of light
    const t0 = at("hook.7", -0.3), t1 = at("hook.8", -0.3), tIt = word("hook.7", "It", -0.3), tF = word("hook.7", "fifteen", -0.3);
    tl.to(WAF.concat(LIT), { grow: 0, duration: 0.5, ease: "power2.in" }, t0 - 0.2);
    tl.to(RL, { camLon: WEST.camLon, camLat: WEST.camLat, camAlt: WEST.camAlt, tgtLon: WEST.tgtLon, tgtLat: WEST.tgtLat, shiftX: 0.0, shiftY: 0.04, duration: 2.4, ease: "sine.inOut" }, t0);
    tl.to(RL, { camLon: WEST.camLon + 1.2, camAlt: WEST.camAlt - 0.6, duration: tF - t0 - 2.7, ease: "sine.inOut" }, t0 + 2.4);
    const m = scene(t0, t1 + 0.2, "cut");
    const d0 = t0 + 0.5, dt = (tIt - d0) / ND, [m0, dd0] = SEA.from.split("-").map(Number);
    tl.to(RL.sparks, { k: 0, duration: 0.4 }, t0 - 0.2);
    tl.set(RL.sparks, { pts: SEA.y26.pts, n: 0, fallN: 400, h: 0.55, size: 0.09, color: FIRE, k: 1.4 }, d0 - 0.02);
    const ds = STAMP(m, LX, 812);
    for (let d = 0; d < ND; d++) {
      tl.to(RL.sparks, { n: SEA.y26.start[d + 1] + 400, duration: dt, ease: "none" }, d0 + d * dt);
      const day = new Date(Date.UTC(2026, m0 - 1, dd0 + d));
      tl.set(ds, { textContent: day.getUTCDate() + " " + MON[day.getUTCMonth()] + " 2026" }, d0 + d * dt);
    }
    on(ds, d0 - 0.1, tF, { in: 0.3, y: 8 });
    [[1150, 300, 620, 300, 0.5], [1320, 420, 560, 260, 0.42]].forEach(([x, y, w, h, a], i) => { const v = box(m, "hazeveil", "", x, y, w); v.style.height = h + "px";
      tl.fromTo(v, { x: 120 + i * 40, opacity: 0 }, { x: -140, opacity: a, duration: tIt - t0, ease: "sine.inOut" }, t0 + 0.4); tl.to(v, { opacity: 0, duration: 0.8 }, tIt); });
    // fifteen seasons, 2012 to 2026, rising west to east in the Java Sea
    tl.to(RL.sparks, { k: 0.3, duration: 0.8 }, tF);
    tl.to(RL, { camLon: 109.6, camLat: -12.6, camAlt: 5.6, tgtLon: 109.6, tgtLat: -3.4, shiftX: 0.0, shiftY: 0.06, duration: 2.4, ease: "sine.inOut" }, tF - 0.3);
    tl.to(RL, { camLon: 109.95, camAlt: 5.3, duration: t1 - (tF + 2.1), ease: "sine.inOut" }, tF + 2.1);
    YCOL.forEach((c, i) => { const t = tF + 0.3 + i * 0.09; tl.to(c, { grow: 1, duration: 0.8, ease: "power3.out" }, t); zap3(c, t, 0.8); });
    [Y0, 2015, Y1].forEach((y) => { const c = ycol(y); place(String(y), c.lon, c.lat, tF + 0.7 + (y - Y0) * 0.09, t1, { alt: c.h + 0.06, w: 120, dx: -60, dy: -54, cls: "mid nodot" }); });
    const sY = STAMP(m, LX, 812); sY.style.width = "1300px"; sY.textContent = "Fire detections each year, " + md(SEA.from) + " to " + md(SEA.to) + ", " + Y0 + " to " + Y1; on(sY, tF + 0.9, t1, { in: 0.35, y: 8 });
    CRED1(t0 + 0.6, t1, "Fire detections: NASA FIRMS, VIIRS on Suomi NPP, cleaned by the study, " + Y0 + " to " + Y1 + " · relief: NASA Blue Marble on ETOPO 2022");
  }
  {
    // the warnings came months early; but which week would the fires start? The year runs along a ribbon under the map, March to
    // October: the first warning's pin; the worst week far to the right, its fires falling onto the map; then a question mark
    // searching the season's weeks
    const t0 = at("hook.8", -0.3), t1 = at("hook.9", -0.3);
    const tWn = word("hook.8", "warnings", -0.2), tMo = word("hook.8", "months", -0.2), tWo = word("hook.8", "worst", -0.2), tWh = word("hook.8", "which", -0.3);
    tl.to(YCOL, { grow: 0, duration: 0.6, ease: "power2.in" }, t0 - 0.1);
    tl.to(RL.sparks, { k: 0, duration: 0.6 }, t0 - 0.1);
    tl.to(RL, { camLon: WEST.camLon - 0.4, camLat: WEST.camLat + 0.6, camAlt: WEST.camAlt - 0.8, tgtLon: WEST.tgtLon, tgtLat: WEST.tgtLat, shiftX: 0, shiftY: -0.02, duration: 2.6, ease: "sine.inOut" }, t0);
    tl.to(RL, { camLon: WEST.camLon + 0.8, camAlt: WEST.camAlt - 1.4, duration: t1 - t0 - 3.1, ease: "sine.inOut" }, t0 + 2.6);      // (ends where the dive begins)
    const g = layer(t0 + 0.1, t1 + 0.3), RY = 796, M0 = Date.UTC(2026, 2, 1), M1 = Date.UTC(2026, 10, 1), DAYW = ((RX - LX) * 86400000) / (M1 - M0);
    const X = (iso) => { const [yy, mm, dd] = iso.split("-").map(Number); return LX + ((Date.UTC(yy, mm - 1, dd) - M0) / (M1 - M0)) * (RX - LX); };
    on(svgEl("line", { x1: LX, x2: RX, y1: RY, y2: RY, class: "rib-track" }, g), t0 + 0.2, null, { in: 0.4 });
    MON.slice(2, 10).forEach((mo, i) => { const xx = X("2026-" + String(i + 3).padStart(2, "0") + "-01"), tk = svgEl("g", {}, g);
      svgEl("line", { x1: xx, x2: xx, y1: RY - 7, y2: RY + 7, class: "rib-tick" }, tk); T(tk, xx + 8, RY + 30, mo, "rib-mo"); on(tk, t0 + 0.25 + i * 0.05, null, { in: 0.3 }); });
    const wF = F("cpc26_d").split(" / ")[0], xa = X(wF), wk = SEA.peak["2026"], xb = X(wk.from), xc = X(wk.to) + DAYW;
    const pn = svgEl("g", {}, g); svgEl("line", { x1: xa, x2: xa, y1: RY, y2: RY - 118, class: "wpin" }, pn); svgEl("circle", { cx: xa, cy: RY, r: 7, class: "wpin-dot" }, pn);
    T(pn, xa + 12, RY - 98, dayMonth(wF), "wpin-d"); T(pn, xa + 12, RY - 70, "the first warning", "wpin-t");
    tl.fromTo(pn, { autoAlpha: 0, y: -24 }, { autoAlpha: 1, y: 0, duration: 0.4, ease: "back.out(1.6)" }, tWn);
    const ar = svgEl("path", { d: "M" + (xa + 12) + " " + (RY - 26) + "H" + (xb - 10) + "M" + (xb - 22) + " " + (RY - 34) + "L" + (xb - 10) + " " + (RY - 26) + "L" + (xb - 22) + " " + (RY - 18), class: "rib-arrow" }, g);
    draw(ar, tMo, 0.9, "power1.inOut");
    const lM = say(g, (xa + xb) / 2, RY - 40, "months ahead", "rib-hot", "middle", tMo + 0.5);
    const wr = svgEl("rect", { x: xb, y: RY - 11, width: xc - xb, height: 22, rx: 6, class: "rib-w26" }, g); on(wr, tWo, null, { in: 0.3 });
    const lW = say(g, (xb + xc) / 2, RY - 40, "the worst week", "rib-hot", "middle", tWo + 0.1);
    // the worst week's fires fall onto the map
    const Y = SEA.y26, a26 = Math.round((Date.UTC(2026, Number(wk.from.slice(5, 7)) - 1, Number(wk.from.slice(8, 10))) - Date.UTC(2026, Number(SEA.from.slice(0, 2)) - 1, Number(SEA.from.slice(3, 5)))) / 86400000);
    const wkPts = Y.pts.slice(Y.start[a26], Y.start[a26 + 7]);
    tl.set(RL.sparks, { pts: wkPts, n: 0, fallN: 160, h: 0.6, size: 0.12, color: FIRE, k: 1.7 }, tWo - 0.02);
    tl.to(RL.sparks, { n: wkPts.length + 160, duration: 1.8, ease: "power1.out" }, tWo);
    // "which week?": the season's weeks marked above the ribbon, a question mark searching them
    tl.to([lM, lW], { autoAlpha: 0, duration: 0.3 }, tWh - 0.4);
    tl.to(RL.sparks, { k: 0.35, duration: 0.6 }, tWh);
    const s0 = X("2026-" + SEA.from), DW = 7 * DAYW, nW = Math.ceil(ND / 7), cx = (i) => s0 + i * DW, cells = svgEl("g", {}, g);
    for (let i = 0; i < nW; i++) svgEl("rect", { x: cx(i) + 1.5, y: RY - 62, width: DW - 3, height: 18, rx: 4, class: "daycell" }, cells);
    on(cells, tWh - 0.3, null, { in: 0.3 });
    const hl = svgEl("rect", { x: cx(2), y: RY - 66, width: DW, height: 26, rx: 6, class: "wk26" }, g), q = T(g, cx(2) + DW / 2, RY - 82, "?", "rib-q", "middle");
    on(hl, tWh + 0.1, null, { in: 0.2 }); on(q, tWh + 0.1, null, { in: 0.3 });
    [5, 3, 8, 6].forEach((i, k) => { const t = tWh + 0.55 + k * 0.42; tl.to(hl, { attr: { x: cx(i) }, duration: 0.26, ease: "power2.inOut" }, t); tl.to(q, { attr: { x: cx(i) + DW / 2 }, duration: 0.26, ease: "power2.inOut" }, t); });
    CRED1(t0 + 0.4, t1, "The first warning: the US Climate Prediction Center's El Niño Watch, " + longDate(wF) + " · the worst week: the study's record, NASA FIRMS");
  }
  {
    // down from the map into the ground: a block of peat with a canal; a canal block rises in it on "dams", a well is drilled on
    // "wells"; on "fires" fire smoulders under the far side, the question pinned over it. Then, "as dry as in 2015", the block
    // sinks and two of the same ground rise, 2015's and 2026's, dried to the same depth; both burn, 2026's less; how much is held back
    const t0 = at("hook.9", -0.3), t1 = at("hook.10", -0.3), tEnd = at("hook.11", -0.3);
    const tDm = word("hook.9", "dams", -0.2), tWl = word("hook.9", "wells", -0.2), tF = word("hook.9", "fires", -0.3), tDid = word("hook.9", "Did", -0.1);
    tl.to(RL, { camAlt: 3.4, camLat: -5.4, tgtLat: -0.2, duration: 1.0, ease: "power2.in" }, t0 - 0.5);
    reliefOff(t0 + 0.5);
    burnRnd(104);
    const P = peatU({ canal: 1, table: 0.7, drop: 1.4, dry: 0.6, wet: 0.7, fx0: -4.1, fx: -4.1 }, t0, t1 + 1.2);
    shot(t0, tEnd, { tx: 0.2, ty: 2.2, tz: 0, dist: 21.5, az: -20, el: 20, shiftX: 0.0, shiftY: 0.04 }, { fin: 0.7, fout: 0.5 });
    move(t0, t1 - t0, { az: -9, dist: 19.6 });
    tl.to(P, { dam: 1, duration: 0.8, ease: "back.out(1.3)" }, tDm);
    tl.to(P, { well: 1, duration: 0.8, ease: "power2.out" }, tWl);
    tl.to(P, { spray: 0.8, duration: 0.4 }, tWl + 0.8);
    tl.to(P, { fire: 1, fx: -3.3, smoke: 0.8, duration: 1.2, ease: "power2.out" }, tF);
    spot("A dam<em>boards across a canal</em>", 2.17, 3.1, 1.88, tDm + 0.4, t1, { w: 300 });
    spot("A well", -2.6, 3.7, 2.2, tWl + 0.5, t1, { w: 200 });
    lab("?", -3.3, 4.7, 1.6, tDid, t1, "qmark", { w: 120, dx: -60, dy: -70 });
    // as dry as 2015
    const tDy = word("hook.10", "dry", -0.3), tBn = word("hook.10", "burn", -0.3), tMs = word("hook.10", "measured", -0.2);
    burnRnd(4 * (100 + Math.round(F("pr2") * 100)));               // (the two heaps of embers this picture was before)
    tl.to(P, { on: 0, duration: 0.7, ease: "power2.in" }, t1 - 0.2);
    const blk = { w: 4.2, d: 3.2, h: 3, cx: 0, cw: 0.01, n: 7, wet: 0.5, lawD: 1.0, on: 0 };
    const PA = peatU(Object.assign({ x: -2.55, seed: 7 }, blk), t1, tEnd + 0.1), PB = peatU(Object.assign({ x: 2.55, seed: 9 }, blk), t1, tEnd + 0.1);
    tl.to(PA, { on: 1, duration: 0.9, ease: "power2.out" }, t1 + 0.35); tl.to(PB, { on: 1, duration: 0.9, ease: "power2.out" }, t1 + 0.5);
    move(t1, 1.4, { tx: 0, ty: 2.6, dist: 24, az: -12, el: 14, shiftY: -0.02 });     // (lifted: the subtitles sit under it)
    move(t1 + 1.4, tEnd - t1 - 1.4, { az: -4, dist: 23 });
    [PA, PB].forEach((Q) => tl.to(Q, { table: 1.2, drop: 1.2, dry: 1, wet: 1, duration: 1.4, ease: "power2.inOut" }, tDy));
    tl.to(PA, { fire: 1, fx0: -1.6, fx: 1.4, smoke: 1, duration: 1.6, ease: "power2.out" }, tBn);
    tl.to(PB, { fire: F("pr2"), fx0: -1.6, fx: -1.6 + 3.0 * F("pr2"), smoke: F("pr2"), duration: 1.6, ease: "power2.out" }, tBn + 0.15);
    lab("2015", -2.55, 6.3, 0, t1 + 0.9, tEnd, "lab34", { w: 160, dy: -40 });
    lab("2026", 2.55, 6.3, 0, t1 + 1.0, tEnd, "lab34 hot", { w: 160, dy: -40 });
    lab("just as dry as in 2015", 0, 0.2, 1.7, tDy + 0.6, tEnd, "lab34", { w: 440, dy: 24 });
    lab("?", 2.55, 5.0, 0.4, tMs, tEnd, "qmark", { w: 120, dx: -60, dy: -70 });
  }
  {
    // the promise: the map again, 2026's fires on it; the questions of the opening come back in their search box, each lit in turn
    const t0 = at("hook.11", -0.3), t1 = END("hook") + 0.1, tE = word("hook.11", "each", -0.2);
    reliefOn(t0 - 0.3, Object.assign({}, DUSK, WEST, { borders: 0.35, dim: 0.4, camAlt: WEST.camAlt + 3, camLon: WEST.camLon + 2.2, shiftX: 0.2 }));
    tl.to(RL, { camAlt: WEST.camAlt + 0.6, camLon: WEST.camLon + 0.9, duration: t1 - t0 + 0.5, ease: "sine.out" }, t0);
    tl.set(RL.sparks, { pts: SEA.y26.pts, n: SEA.y26.pts.length + 300, fallN: 300, h: 0.5, size: 0.09, color: FIRE, k: 0.55 }, t0 - 0.04);
    panel(t0, t1 + 0.3);
    const m = scene(t0, null, "cut"), Q = ["Why is the air smoky again?", "Didn't they fix this after 2015?", "Can't anyone see it coming?", "Can they be stopped?"];
    const k = 36 / 42, b = box(m, "sask", "", LX, 260, 760); b.style.setProperty("--k", k.toFixed(4));
    el("div", "sask-lab", b, "<i></i><span>What people ask</span>");
    const bar = el("div", "sask-bar", b, LENS("#9fdbe8")), caret = el("i", "sask-caret", el("div", "sask-q", bar));
    blink(caret, t0, t1);
    const pnl = el("div", "sask-panel", b), hl = el("div", "sask-hl", pnl), RH = 102 * k, PAD = 15 * k;
    gsap.set(pnl, { height: 3 * k + 2 * PAD + Q.length * RH });
    tl.fromTo(pnl, { autoAlpha: 0, y: -10 * k }, { autoAlpha: 1, y: 0, duration: 0.35, ease: "power2.out" }, t0 + 0.25);
    Q.forEach((q, i) => { const r = el("div", "sask-row", pnl, LENS("#7d93a8") + "<span></span>"); r.lastChild.textContent = curly(q); r.style.top = (PAD + i * RH).toFixed(2) + "px";
      tl.fromTo(r, { autoAlpha: 0, y: -14 * k }, { autoAlpha: 1, y: 0, duration: 0.4, ease: "power2.out" }, t0 + 0.35 + i * 0.35); });
    tl.fromTo(b, { autoAlpha: 0, y: 18 }, { autoAlpha: 1, y: 0, duration: 0.5, ease: "power3.out" }, t0 + 0.1);
    tl.fromTo(hl, { autoAlpha: 0 }, { autoAlpha: 1, duration: 0.25 }, tE);
    [1, 2, 3].forEach((i) => tl.to(hl, { y: i * RH, duration: 0.3, ease: "power2.inOut" }, tE + i * 0.45));
    tl.to(b, { autoAlpha: 0, y: -24, duration: 0.45, ease: "power2.in" }, t1 - 0.1);
  }
  }

  // ═════════════ 2 · how bad was 2026? (one world, not slides: restyled 7 November 2026) ═════════════
  reliefOff(END("hook") + 0.3);
  {
  // One world instead of slides. No subtitles on the picture and no headline strip: the voice carries the words. NASA's
  // photograph of the smoke opens it, the question set big as it is said. The camera goes through the photograph to the
  // satellite's pass, then down to one relief map that carries the rest: the counts stand on the map, 2015 and 2026 stand in
  // the Java Sea as two columns, a date ribbon along the bottom carries the season's days. The camera never stops.
  const RIB = { x0: LX, x1: RX, y: 796, days: 92 }, DX = (RIB.x1 - RIB.x0) / RIB.days;        // 1 August to 31 October
  const dOf = (iso) => { const [yy, mm, dd] = iso.split("-").map(Number); return Math.round((Date.UTC(yy, mm - 1, dd) - Date.UTC(yy, 7, 1)) / 86400000); };
  const TA = at("season.1", -2.6), T2 = at("season.2", -0.3), TM = word("season.2", "marks", -0.2), TEND = END("season") + 0.1;
  const PCT = Math.round((100 * F("y2026")) / F("y2015"));                                       // as the voice works it out
  const CRED = (t0, t1, text) => src(t0, t1, text, { x: LX, anchor: "start", y: 870 });     // (above the subtitles)

  // ── the 2026 season in NASA's daily satellite pictures, and the question ──
  // A real clip: the season's smoke day by day (D.gibs: 73 of the 77 days from 1 August to 16 October; NASA has no picture for
  // four). The renderer extracts the clip's frames and lays each over the <video>, so the camera push sits on a wrapper around it,
  // and the date stamp always names the picture on screen.
  {
    const m = scene(TA, T2 + 0.9), G = D.gibs, n = G.days.length;
    const C = V.footage("clip-smoke-2026", m, 0, 0, 1920, 1080, { wrap: true, cls: "photowrap" }), kb = C.wrap;   // (clips.json: from 2.6 s before season.1)
    tl.fromTo(kb, { scale: 1.0, x: 0, y: 0 }, { scale: 1.08, x: -40, y: -10, duration: T2 - 0.2 - TA, ease: "none" }, TA);
    tl.to(kb, { scale: 1.5, x: -150, y: -40, duration: 1.1, ease: "power2.in" }, T2 - 0.2);      // through the picture, to space
    const vg = box(m, "vig photoveil", "", 0, 0, 1920); vg.style.height = "1080px";
    const st = box(m, "datestamp photostamp", "", LX, 812, 600);
    G.days.forEach((d, k) => tl.set(st, { textContent: longDate(d) }, C.start + k / G.fps));
    on(st, TA + 0.1, T2 + 0.4, { in: 0.3 });
    kinetic(m, "season.1", { x: LX, y: 300, w: 1180, size: 108, em: ["worst", "since", "2015."] });
    on(box(m, "pcredit photocredit", "NASA's satellite pictures, one a day, " + dayMonth(G.days[0]) + " to " + longDate(G.days[n - 1]) + " (VIIRS on Suomi NPP; no picture on " + (ND - n) + " of the " + ND + " days) · NASA Worldview", LX, 868, 1500), TA + 0.3, T2 + 0.4, { in: 0.35 });
  }

  // ── satellites see heat: the pass at night, its marks appearing where the instrument's strip has passed ──
  {
    const tP0 = T2, tP1 = TM, dP = tP1 - tP0, A0 = -3.6, A1 = 3.6, tOn = tP0 + 0.5, alongAt = (t) => A0 + ((A1 - A0) * (t - tP0)) / (dP + 0.6);
    tl.set(ST, { lon0: 108, lat0: -1, heading: -12, alt: 824, size: 0.0007, swathKm: 3000, veil: 0.2, from: alongAt(tOn), frame: 0, paint: 0 }, tP0);
    tl.set(SP, { rot: 0, chase: 0, lookLon: 110, lookLat: -1, lookR: 1, camLon: 116, camLat: -26, camDist: 1.7, shiftX: 0.04, shiftY: -0.06, fov: 40, sunLon: 292, sunLat: -3, clouds: 0.22, cloudShift: 0.014, land: 0.6 }, tP0);
    tl.set(ST, { moon: 1 }, tP0);
    tl.set(SP.drape, { tex: "t-fires-day", k: 1, gain: 2.6, swath: 1 }, tP0 - 0.02);
    tl.set(SP.drape, { k: 0, swath: 0 }, tP1 + 0.35); tl.set(SP, { land: 0 }, tP1 + 0.35); tl.set(ST, { moon: 0 }, tP1 + 0.35);
    tl.fromTo(SP, { on: 0 }, { on: 1, duration: 0.9, ease: "sine.out", immediateRender: false }, tP0);
    tl.set(ST, { on: 1 }, tP0);
    tl.fromTo(ST, { along: A0 }, { along: A1, duration: dP + 0.6, ease: "none", immediateRender: false }, tP0);
    tl.fromTo(ST, { beam: 0 }, { beam: 1, duration: 0.5, ease: "power1.out", immediateRender: false }, tOn);
    tl.to(SP, { camLon: 106, camLat: -21, camDist: 1.5, shiftX: 0.1, duration: dP, ease: "sine.inOut" }, tP0);   // closing in as it scans
    tl.to(SP, { on: 0, duration: 0.5, ease: "sine.in" }, tP1 - 0.25);
    tl.set(ST, { on: 0 }, tP1 + 0.3);
    // the satellite named beside it, the label riding along its track (heading −12°: north by a little west)
    { const tTw = word("season.2", "twice", -0.2), h = (-12 * Math.PI) / 180, pos = (t) => { const a = alongAt(t); return { lon: 108 + a * Math.sin(h), lat: -1 + a * Math.cos(h) }; };
      const p0 = pos(tTw), p1 = pos(tP1 - 0.1);
      label3d("space", "<small>Satellite</small>Suomi NPP", { lon: p0.lon, lat: p0.lat, alt: 824, dx: 26, dy: -26 }, tTw, tP1 - 0.1, { cls: "place", w: 260 });
      const A = V.d3().anchors[V.d3().anchors.length - 1];
      tl.fromTo(A, { lon: p0.lon, lat: p0.lat }, { lon: p1.lon, lat: p1.lat, duration: tP1 - 0.1 - tTw, ease: "none", immediateRender: false }, tTw); }
    label3d("space", "<small>Fire detections</small>" + longDate(D.fday.date), { lon: 102.5, lat: -4.2, alt: 30, dx: -318, dy: -18 }, word("season.2", "marks", -1.6), tP1 + 0.1, { cls: "place rt", w: 300 });
    CRED(tP0 + 0.6, tP1 + 0.2, "Earth: NASA Blue Marble, Black Marble · fire detections: NASA FIRMS, " + longDate(D.fday.date) + " · 3D model: NASA/Brian E. Kumanchik; NASA/Christian A. Lopez, NASA 3D Resources");
  }

  // ── down to the map; one mark named; the window lit along the ribbon ──
  const rb = layer(at("season.3", 0.1), at("season.6", -0.2));
  const CUR = svgEl("g", { class: "rib-cur" }, rb), CURT = T(CUR, 0, -22, "", "rib-curt", "middle");
  svgEl("circle", { cx: 0, cy: 0, r: 8, class: "rib-dot" }, CUR);
  tl.set(CUR, { x: RIB.x0, y: RIB.y, autoAlpha: 0 }, 0);
  {
    const tE = word("season.2", "Each", -0.2), t3 = at("season.3", -0.3), t1A = word("season.3", "1", -0.2), t16 = word("season.3", "16", -0.2), t4 = at("season.4", -0.3);
    reliefOn(TM, Object.assign({}, DUSK, WEST, { borders: 0.35, camAlt: 22, camLat: -26 }));
    tl.to(RL, { camAlt: WEST.camAlt, camLat: WEST.camLat, duration: t3 - TM + 0.4, ease: "power2.out" }, TM);
    tl.to(RL, { camLon: WEST.camLon + 1.4, tgtLon: WEST.tgtLon + 0.8, duration: t4 - t3, ease: "sine.inOut" }, t3);
    tl.set(RL.sparks, { pts: SEA.y26.pts, n: 0, fallN: 120, h: 0.25, size: 0.2, color: FIRE, k: 1.3 }, TM);
    tl.to(RL.sparks, { n: SEA.y26.start[21] + 120, duration: t4 - TM - 0.4, ease: "none" }, TM + 0.2);
    const p = SEA.y26.pts.slice(0, SEA.y26.start[21]).find((q) => q[0] > 111.5 && q[0] < 114 && q[1] > -3 && q[1] < -1) || [113, -2];
    place("<small>Each mark</small>a fire detection<br><em>hot ground about 375 m across, not one whole fire</em>", p[0], p[1], tE, t3 + 1.2, { w: 380 });
    // the ribbon: the months, then the window of the count as it is said
    svgEl("line", { x1: RIB.x0, x2: RIB.x1, y1: RIB.y, y2: RIB.y, class: "rib-track" }, rb);
    [["August", 0], ["September", 31], ["October", 61]].forEach(([mo, d]) => {
      svgEl("line", { x1: RIB.x0 + d * DX, x2: RIB.x0 + d * DX, y1: RIB.y - 7, y2: RIB.y + 7, class: "rib-tick" }, rb);
      T(rb, RIB.x0 + d * DX + 8, RIB.y + 30, mo, "rib-mo", "start");
    });
    const win = svgEl("rect", { x: RIB.x0, y: RIB.y - 3, width: ND * DX, height: 6, rx: 3, class: "rib-win" }, rb);
    V.origin(win, RIB.x0 + " " + RIB.y);
    tl.fromTo(win, { scaleX: 0 }, { scaleX: 1, duration: t16 - t1A + 0.5, ease: "power2.inOut" }, t1A);
    say(rb, RIB.x0, RIB.y - 20, md(SEA.from), "rib-lab", "start", t1A, t4);
    say(rb, RIB.x0 + ND * DX, RIB.y - 20, md(SEA.to), "rib-lab", "end", t16, t4);
    CRED(TM + 0.4, t4, "Fire detections: NASA FIRMS, VIIRS on Suomi NPP, cleaned by the study · relief: NASA Blue Marble on ETOPO 2022");
  }

  // a season replayed: every square with fire detections that day falls on the map, day by day; the ribbon's cursor carries the date
  const runSeason = (yr, t0, t1, num, o) => { o = o || {};
    const Y = SEA["y" + yr.slice(2)], dt = (t1 - t0) / ND, fall = o.fallN || 260, [m0, d0] = SEA.from.split("-").map(Number);
    tl.set(RL.sparks, { pts: Y.pts, n: 0, fallN: fall, h: o.h || 0.55, size: o.size || 0.09, color: o.color || FIRE, k: o.k || 1.55 }, t0 - 0.02);
    let run = 0;
    for (let d = 0; d < ND; d++) {
      tl.to(RL.sparks, { n: Y.start[d + 1] + fall, duration: dt, ease: "none" }, t0 + d * dt);
      run += Y.daily[d];
      if (num) tl.set(num, { textContent: nf(run) }, t0 + (d + 1) * dt - 0.01);
      const day = new Date(Date.UTC(Number(yr), m0 - 1, d0 + d));
      tl.set(CURT, { textContent: day.getUTCDate() + " " + MON[day.getUTCMonth()].slice(0, 3) + " " + yr }, t0 + d * dt);
    }
    tl.fromTo(CUR, { x: RIB.x0 + 0.5 * DX }, { x: RIB.x0 + (ND - 0.5) * DX, duration: t1 - t0, ease: "none", immediateRender: false }, t0);
    tl.to(CUR, { autoAlpha: 1, duration: 0.2 }, t0 - 0.15);
    tl.to(CUR, { autoAlpha: 0, duration: 0.3 }, t1 + (o.hold || 0.5));
  };
  const counter = (parent, cls, cap, x, y) => { const b = box(parent, "cnt " + cls, '<div class="cnt-n">0</div><div class="cnt-c">' + cap + "</div>", x, y, 760); return [b, b.querySelector(".cnt-n")]; };

  // ── 2026, then 2015, counted as they fall; then the two seasons stand in the sea ──
  {
    const t4 = at("season.4", -0.3), t26b = word("season.4", "304,013", -0.15), t15a = word("season.4", "2015", -0.4), t15b = word("season.4", "428,952", -0.15);
    const tS = word("season.4", "So", -0.3), tD = word("season.4", "That's", -0.2), tF = word("season.4", "four", -0.2), tWk = word("season.4", "weeks", 0.4), t5 = at("season.5", -0.3);
    const mc = scene(t4 - 0.2, tS + 0.6, "cut");
    const [c26, n26] = counter(mc, "c26", "fire detections, 2026", LX, 462);
    const [c15, n15] = counter(mc, "c15", "fire detections, 2015", LX, 612);
    on(c26, t4 - 0.1, null, { in: 0.3, y: 10 });
    runSeason("2026", t4 + 0.1, t26b, n26, { fallN: 220, h: 0.55 });
    tl.to(c26, { opacity: 0.6, duration: 0.4 }, t15a);
    // "over western Indonesia, from Sumatra to Kalimantan": the camera eases in, travels west to east over the season's fires
    { const tSu = word("season.4", "Sumatra", -0.35), tKa = word("season.4", "Kalimantan", -0.35);
      tl.to(RL, { camAlt: 12.4, duration: tSu - t26b - 0.2, ease: "sine.inOut" }, t26b + 0.2);
      tl.to(RL, { camLon: 102.8, tgtLon: 103.0, tgtLat: -0.9, duration: tKa - tSu, ease: "sine.inOut" }, tSu);
      tl.to(RL, { camLon: 113.2, tgtLon: 113.4, tgtLat: -0.4, duration: 1.3, ease: "sine.inOut" }, tKa);
      tl.to(RL, { camLon: WEST.camLon, tgtLon: WEST.tgtLon, tgtLat: WEST.tgtLat, camAlt: WEST.camAlt, duration: 1.4, ease: "sine.inOut" }, t15a - 0.2);
      place("Sumatra", 101.6, -1.2, tSu + 0.3, t15a - 0.1, { w: 220 }); place("Kalimantan", 113.6, -0.2, tKa + 0.4, t15a - 0.1, { w: 260 }); }
    on(c15, t15a - 0.1, null, { in: 0.3, y: 10 });
    runSeason("2015", t15a + 0.1, t15b, n15, { fallN: 260, h: 0.55, color: FIRE15 });
    // "So 2026 had about 71 percent of 2015's count": the two seasons rise as columns in the Java Sea, the camera closing in
    const H15 = 3.6, cA = { lon: 107.15, lat: -4.75, h: H15, w: 0.6, color: FIRE15, grow: 0, laser: true, zap: 0 },
      cB = { lon: 108.45, lat: -4.75, h: (H15 * F("y2026")) / F("y2015"), w: 0.6, color: FIRE, grow: 0, laser: true, zap: 0 };
    tl.set(RL, { columns: [cA, cB] }, tS - 0.05);
    tl.to(RL.sparks, { k: 0.28, duration: 0.6 }, tS);
    tl.to(RL, { camLon: 107.9, camLat: -12.6, camAlt: 7.4, tgtLon: 107.8, tgtLat: -3.9, duration: 2.6, ease: "sine.inOut" }, tS);
    tl.to(cA, { grow: 1, duration: 1.0, ease: "power3.out" }, tS + 0.2); zap3(cA, tS + 0.2, 1.0);
    tl.to(cB, { grow: 1, duration: 1.0, ease: "power3.out" }, tS + 0.8); zap3(cB, tS + 0.8, 1.0);
    place("2015<br><b>" + nf(F("y2015")) + "</b>", cA.lon, cA.lat, tS + 0.7, tD + 0.2, { alt: cA.h + 0.05, w: 220, dx: -236, dy: -10 });
    place("2026<br><b>about " + PCT + "% of 2015</b>", cB.lon, cB.lat, word("season.4", "71", -0.2), tD + 0.2, { alt: cB.h + 0.05, w: 300 });
    // "about four thousand new marks of heat every day, for eleven weeks": the columns go, the season runs again with the days and weeks
    tl.to([cA, cB], { grow: 0, duration: 0.6, ease: "power2.in" }, tD);
    tl.to(RL, { camLon: WEST.camLon + 0.8, camLat: WEST.camLat, camAlt: WEST.camAlt - 0.4, tgtLon: WEST.tgtLon, tgtLat: WEST.tgtLat, duration: 2.0, ease: "sine.inOut" }, tD);
    const per = Math.round(F("y2026") / ND / 1000) * 1000, md2 = scene(tF - 0.1, t5 + 0.3);
    on(box(md2, "cnt c26", '<div class="cnt-n">about ' + nf(per) + '</div><div class="cnt-c">new fire detections a day</div>', LX, 612, 760), tF - 0.1, null, { in: 0.3, y: 10 });
    runSeason("2026", tF, tWk, null, { fallN: 200, h: 0.5, hold: 0.9 });
    for (let k = 1; k <= ND / 7; k++) {
      const x = RIB.x0 + 7 * k * DX, tk = svgEl("line", { x1: x, x2: x, y1: RIB.y - 12, y2: RIB.y + 12, class: "rib-wk" }, rb);
      on(tk, tF + ((7 * k) / ND) * (tWk - tF) - 0.05, t5 + 0.6, { in: 0.15 });
    }
  }

  // ── West Kalimantan past its own 2015; the worst week came early ──
  {
    const t0 = at("season.5", -0.3), tN = word("season.5", "West", -0.3), tP = word("season.5", "passed", -0.2), tW = word("season.5", "worst", -0.3), tE = word("season.5", "eleven", -0.2);
    tl.to(RL.sparks, { k: 0.18, duration: 0.5 }, t0);
    tl.set(RL, { hot: ["61", "-"], hotK: 0, hotLift: 0 }, t0);      // (a one-code list is unwrapped by the tween: the GDP video's "-")
    tl.to(RL, { hotK: 1, hotLift: 0.12, duration: 0.8, ease: "sine.out" }, tN);
    tl.to(RL, { camLon: 108.4, camLat: -12.6, camAlt: 7.2, tgtLon: 110.4, tgtLat: 0.1, duration: 2.6, ease: "sine.inOut" }, tN - 0.4);
    const [wl, wa] = D.centres["61"], top = Math.max(F("wkal_2015"), F("wkal_2026")), HW = 2.4;
    const w15 = { lon: wl - 0.42, lat: wa, h: (HW * F("wkal_2015")) / top, w: 0.4, color: FIRE15, grow: 0, laser: true, zap: 0 },
      w26 = { lon: wl + 0.42, lat: wa, h: (HW * F("wkal_2026")) / top, w: 0.4, color: FIRE, grow: 0, laser: true, zap: 0 };
    tl.set(RL, { columns: [w15, w26] }, tN - 0.05);
    tl.to(w15, { grow: 1, duration: 0.9, ease: "power3.out" }, tN + 0.7); zap3(w15, tN + 0.7, 0.9);
    tl.to(w26, { grow: 1, duration: 0.9, ease: "power3.out" }, tP); zap3(w26, tP, 0.9);
    place("<small>West Kalimantan</small>2015: " + nf(F("wkal_2015")), w15.lon, w15.lat, tN + 0.9, tW - 0.1, { alt: w15.h + 0.05, w: 300, dx: -316, dy: -10 });
    place("2026: <b>" + nf(F("wkal_2026")) + "</b>", w26.lon, w26.lat, tP + 0.4, tW - 0.1, { alt: w26.h + 0.05, w: 240 });
    // the worst week: its fires flare on the map as the camera pulls back; on the ribbon, 2026's week and 2015's, eleven days apart
    tl.to(RL, { hotK: 0, hotLift: 0, duration: 0.6 }, tW);
    tl.to([w15, w26], { grow: 0, duration: 0.6, ease: "power2.in" }, tW);
    tl.to(RL, { camLon: WEST.camLon - 0.6, camLat: WEST.camLat, camAlt: WEST.camAlt, tgtLon: WEST.tgtLon, tgtLat: WEST.tgtLat, duration: 2.4, ease: "sine.inOut" }, tW);
    const T6 = at("season.6", -0.3);
    tl.to(RL, { camLon: WEST.camLon + 0.9, camAlt: WEST.camAlt - 0.9, tgtLat: WEST.tgtLat - 0.4, duration: T6 - 0.6 - (tW + 2.4), ease: "sine.inOut" }, tW + 2.4);   // never still
    tl.to(RL, { camAlt: 26, camLat: -36, duration: 1.0, ease: "power2.in" }, T6 - 0.6);            // up and away, to the globe
    const p26 = SEA.peak["2026"], p15 = SEA.peak["2015"], a26 = dOf(p26.from), a15 = dOf(p15.from), Y = SEA.y26;
    const wk = Y.pts.slice(Y.start[a26], Y.start[a26 + 7]);
    tl.set(RL.sparks, { pts: wk, n: 0, fallN: 160, h: 0.6, size: 0.12, color: FIRE, k: 1.7 }, tW + 0.25);
    tl.to(RL.sparks, { n: wk.length + 160, duration: 1.8, ease: "power1.out" }, tW + 0.3);
    const x26 = RIB.x0 + (a26 + 3.5) * DX, x15 = RIB.x0 + (a15 + 3.5) * DX;
    const r26 = svgEl("rect", { x: RIB.x0 + a26 * DX, y: RIB.y - 11, width: 7 * DX, height: 22, rx: 6, class: "rib-w26" }, rb);
    const r15 = svgEl("rect", { x: RIB.x0 + a15 * DX, y: RIB.y - 11, width: 7 * DX, height: 22, rx: 6, class: "rib-w15" }, rb);
    on(r26, tW + 0.3, null, { in: 0.3 }); say(rb, x26, RIB.y - 24, "2026", "rib-hot", "middle", tW + 0.4);
    on(r15, tE - 0.1, null, { in: 0.3 }); say(rb, x15, RIB.y - 24, "2015", "rib-gold", "middle", tE);
    const ar = svgEl("path", { d: "M" + (x15 - 10) + " " + (RIB.y - 62) + "H" + (x26 + 14) + "M" + (x26 + 26) + " " + (RIB.y - 71) + "L" + (x26 + 12) + " " + (RIB.y - 62) + "L" + (x26 + 26) + " " + (RIB.y - 53), class: "rib-arrow" }, rb);
    on(ar, tE + 0.3, null, { in: 0.35 });
    say(rb, (x15 + x26) / 2, RIB.y - 76, (a15 - a26) + " days earlier", "rib-hot", "middle", tE + 0.35);
    CRED(t0, T6, "Fire detections: NASA FIRMS, VIIRS on Suomi NPP, cleaned by the study · relief: NASA Blue Marble on ETOPO 2022");
    reliefOff(T6 + 0.3);
  }

  // ── El Niño on the globe: the warm water and the rain pushed east, named where they are; no headline, no key panel ──
  {
    const t0 = at("season.6", -0.3), t7 = at("season.7", -0.3), tS = word("season.7", "past", -0.35), tW = word("season.6", "warming", -0.2), tP = word("season.6", "pushes", -0.3), t33 = word("season.7", "more", -0.2);
    tl.set(SP, { rot: 0, lookR: 0, shiftX: 0.0, shiftY: -0.04, fov: 30, sunLat: 2, clouds: 0.5, chase: 0, camLat: 2, camDist: 5.4 }, t0);
    tl.set(SP.drape, { tex: "t-sst", k: 0, gain: 1.25, swath: 0 }, t0 - 0.02);
    tl.set(SP.storm, { lon: 121, lat: -1, r: 13, k: 0.9 }, t0 - 0.02);
    tl.fromTo(SP, { on: 0 }, { on: 1, duration: 0.8, ease: "sine.out", immediateRender: false }, t0);
    tl.fromTo(SP, { camLon: 148, sunLon: 168 }, { camLon: 176, sunLon: 190, duration: t7 - t0, ease: "sine.inOut", immediateRender: false }, t0);
    tl.to(SP, { camLon: 206, camLat: 0, camDist: 4.6, shiftY: -0.07, sunLon: 214, duration: tS - t7, ease: "sine.inOut" }, t7);
    tl.fromTo(SP.regions[0], { k: 0 }, { k: 1, duration: 0.9, ease: "power2.out", immediateRender: false }, tW);
    tl.to(SP.drape, { k: 1, duration: 1.3, ease: "sine.inOut" }, tW);
    tl.to(SP, { clouds: 0.16, duration: 1.3 }, tW);
    tl.to(SP.storm, { lon: 176, r: 15, duration: 2.8, ease: "power1.inOut" }, tP);
    tl.to(SP, { on: 0, duration: 0.4, ease: "sine.in" }, tS - 0.4);
    tl.set(SP.storm, { k: 0 }, tS + 0.05); tl.set(SP.drape, { k: 0 }, tS + 0.05); tl.set(SP.regions[0], { k: 0 }, tS + 0.05); tl.set(SP, { clouds: 0.5 }, tS + 0.05);
    label3d("space", "Indonesia", { lon: 113, lat: 2, alt: 40, dx: 18, dy: -18 }, t0 + 0.5, t7 - 0.05, { cls: "place side", w: 220 });
    label3d("space", "Rain clouds", { lon: 121, lat: 9, alt: 60, dx: -30, dy: -40 }, t0 + 0.9, tP + 3.2, { cls: "place", w: 220 });
    { const A = V.d3().anchors[V.d3().anchors.length - 1]; tl.to(A, { lon: 176, duration: 2.8, ease: "power1.inOut" }, tP); }
    label3d("space", "<small>El Niño</small>the equator's water warmer than normal", { lon: 228, lat: 15, alt: 30, dx: 14, dy: -46 }, tW + 0.6, t7 - 0.1, { cls: "place", w: 340 });
    label3d("space", "<small>Niño 3.4</small>where El Niño is measured", { lon: 215, lat: -5, dx: -250, dy: 18 }, word("season.6", "warming", 0.9), t33 - 0.1, { w: 330, cls: "promise" });
    label3d("space", "<small>Week of " + dayMonth(F("nino_wk_d")) + " " + F("nino_wk_d").slice(0, 4) + "</small>+" + F("nino_wk_v").toFixed(1) + " °C<em>on the traditional weekly index, as NOAA's table stood on " + longDate(F("nino_read_d")) + "</em>", { lon: 215, lat: 7, dx: -190, dy: -170 }, t33, tS - 0.1, { w: 400, cls: "promise" });
    CRED(t0, tS, "NOAA Climate Prediction Center: weekly Niño 3.4 · sea surface against its " + D.sst.base + " normal: NOAA OISST v2.1 (NCEI), " + dayMonth(D.sst.from) + " to " + dayMonth(D.sst.to) + " 2026 · Earth: NASA Blue Marble");
    // the two rulers, as solid columns of light in the studio, each held against the mark it is measured by; their names on them
    const t1 = at("season.8", -0.3), K = 1.5, X1 = -2.1, X2 = 2.1, tN = word("season.7", "NOAA's", -0.25), tJ = word("season.7", "July", -0.2), tBh = word("season.7", "behind", -0.3);
    shot(tS, t1, { tx: 0, ty: 2.75, tz: 0, dist: 20.5, az: -18, el: 11, shiftX: 0.0, shiftY: -0.1 }, { fin: 0.5, fout: 0.4 });   // (lifted: room below for the names)
    move(tS, t1 - tS, { az: -2, dist: 19.2 });
    const TR = [X1, X2].map((x) => addU({ kind: "column", x, z: 0, w: 2.1, d: 2.1, h: 3.6 * K, grow: 0, on: 1, color: 0x9fb4cc }, tS, t1 + 0.1));
    const B = addU({ kind: "bars", bars: [{ x: X1, z: 0, w: 1.6, d: 1.6, h: F("nino_wk_v") * K, style: "rkAmber", grow: 0 }, { x: X2, z: 0, w: 1.6, d: 1.6, h: F("roni_2026") * K, style: "rkBlue", grow: 0 }] }, tS, t1 + 0.1);
    const REF = addU({ kind: "bars", bars: [{ x: X1 - 1.45, y: F("nino_prev_v") * K - 0.03, z: 0, h: 2.9, t: 0.06, d: 2.7, style: "rkSteel", grow: 0, axis: "x" },
      { x: X2 - 1.45, y: F("roni_1997") * K - 0.03, z: 0, h: 2.9, t: 0.06, d: 2.7, style: "rkSteel", grow: 0, axis: "x" }] }, tS, t1 + 0.1);
    tl.to(TR[0], { grow: 1, duration: 0.6, ease: "power2.out" }, tS + 0.1);
    tl.to(REF.bars[0], { grow: 1, duration: 0.6, ease: "power2.out" }, word("season.7", "that", -0.15));
    tl.to(B.bars[0], { grow: 1, duration: 1.5, ease: "power2.out" }, tS + 0.4);
    tl.to(TR[1], { grow: 1, duration: 0.6, ease: "power2.out" }, tN);
    tl.to(B.bars[1], { grow: 1, duration: 1.2, ease: "power2.out" }, tJ);
    tl.to(REF.bars[1], { grow: 1, duration: 0.6, ease: "power2.out" }, tBh);
    lab("The traditional weekly index<em>early October 2026, as NOAA's table stood on " + longDate(F("nino_read_d")) + "</em>", X1, 0, 1.3, tS + 0.3, t1 - 0.05, "lab34", { w: 470, dy: 8 });
    lab("+" + F("nino_wk_v").toFixed(1) + " °C", X1, F("nino_wk_v") * K, 0, tS + 1.7, t1 - 0.05, "amberword", { w: 240, dy: -96 });
    lab("its 2015 high", X1 - 1.5, F("nino_prev_v") * K, 0, word("season.7", "2015", -0.2), t1 - 0.05, "side-r reflab", { w: 300, dx: -312, dy: -22 });
    lab("NOAA's official index<em>July to September 2026; it allows for the whole tropical ocean's warming</em>", X2, 0, 1.3, tN, t1 - 0.05, "lab34", { w: 440, dy: 22 });
    lab("+" + F("roni_2026").toFixed(2) + " °C", X2 - 0.85, F("roni_2026") * K, 0, tJ + 1.0, t1 - 0.05, "side-r cyword", { w: 240, dx: -284, dy: 8 });
    lab("1997: +" + F("roni_1997").toFixed(2) + " °C", X2 + 1.5, F("roni_1997") * K, 0, tBh + 0.2, t1 - 0.05, "side reflab", { w: 300, dx: 12, dy: -22 });
    src(tS, t1, "NOAA Climate Prediction Center: weekly Niño 3.4 and the relative Oceanic Niño Index", { y: 132 });   // (top right: the columns' names and the subtitles share the bottom)
  }

  // ── in short: the season again as its two columns in the Java Sea, the line set big over the moving map ──
  {
    const t0 = at("season.8", -0.3), tEnd = END("season") + 0.1;
    reliefOn(t0, Object.assign({}, DUSK, WEST, { borders: 0.35, camLon: 104.2, tgtLon: 104.6, camAlt: WEST.camAlt + 1.0 }));        // the columns right of the words
    tl.to(RL, { camLon: 105.0, tgtLon: 105.2, camAlt: WEST.camAlt - 0.2, duration: tEnd - t0, ease: "sine.inOut" }, t0);
    tl.set(RL.sparks, { pts: SEA.y26.pts, n: SEA.y26.pts.length + 260, fallN: 260, h: 0.5, size: 0.09, color: FIRE, k: 0.7 }, t0 - 0.04);
    const H15 = 3.6, sA = { lon: 107.15, lat: -4.75, h: H15, w: 0.6, color: FIRE15, grow: 0, laser: true, zap: 0 }, sB = { lon: 108.45, lat: -4.75, h: (H15 * F("y2026")) / F("y2015"), w: 0.6, color: FIRE, grow: 0, laser: true, zap: 0 };
    tl.set(RL, { columns: [sA, sB] }, t0 - 0.04);
    tl.to(sA, { grow: 1, duration: 0.9, ease: "power3.out" }, t0 + 0.5); tl.to(sB, { grow: 1, duration: 0.9, ease: "power3.out" }, t0 + 0.8);
    place("2015", sA.lon, sA.lat, t0 + 1.0, tEnd - 0.2, { alt: sA.h + 0.05, w: 120, dx: -136, dy: -10 });
    place("2026", sB.lon, sB.lat, t0 + 1.2, tEnd - 0.2, { alt: sB.h + 0.05, w: 120 });
    const vg = layer(t0, tEnd); svgEl("rect", { x: 0, y: 0, width: 1100, height: 1080, fill: "url(#pp-panel)" }, vg);
    inShort("season.8", { em: ["worst", "fire", "season"], w: 860 });
    CRED(t0, tEnd - 0.2, "Fire detections, 1 August to 16 October: NASA FIRMS, VIIRS on Suomi NPP · NOAA CPC");
    reliefOff(tEnd - 0.05);
  }
  }

  // ═════════════ 3 · why peat burns (one world, not slides: restyled 7 November 2026) ═════════════
  // No chapter card: the block of peat comes up in the chapter's lead and the question is set big over it. No headline, tag or
  // number cards: the voice carries the words; each label is pinned to what it names; counts as in chapter 2
  {
    // peatland in 3D: a block of swamp forest cut open, its peat in layers over grey clay, the water up at the surface; the camera comes
    // round it, and on "peat" the layers light up. peat.2: the same ground long before, a little peat under standing water; dead leaves
    // drop in and it piles up, layer on layer, as the line is said; on "water" the soaked peat shows
    const t0 = END("season") + 0.3, t2 = at("peat.2", -0.3), t1 = at("peat.3", -0.3), tP = word("peat.1", "peat", -0.15), tWa = word("peat.2", "swamps", -0.3), tM = word("peat.1", "Much", -0.25), tDe = word("peat.2", "dead", -0.3);
    burnRnd(408);
    const P = peatU({ wet: 0.3 }, t0, t1 + 0.1), m = scene(t0, t1);
    shot(t0, t1, { tx: 0.5, ty: 2.4, tz: 0, dist: 26.5, az: -44, el: 25, shiftX: 0.21, shiftY: 0.04 }, { fin: 1.0, fout: 0.45 });
    move(t0, t2 - t0 - 0.3, { az: -20, el: 17, dist: 23 });
    tl.to(P, { hl: 1, duration: 0.5, ease: "sine.out" }, tP);
    tl.to(P, { hl: 0.3, duration: 0.55 }, tP + 0.75);              // (done before peat.2 resets it)
    spot("Peat", -4.3, 1.75, 2.22, tP, t2 - 0.25, { w: 200 });
    spot("Swamp forest", 3.6, 5.2, 0.4, t0 + 1.4, t2 - 0.25, { w: 280, cls: "rt", dx: -298 });     // (pointing left: the camera's turn carries it toward the right edge)
    // peat.2, after a short dip: the same ground long before
    tl.to(U, { on: 0, duration: 0.22, ease: "sine.in" }, t2 - 0.22);
    tl.set(P, { build: 0.3, pond: 0.16, fall: 1, hl: 0, wet: 0.35 }, t2);
    tl.set(U, { tx: -0.3, ty: 2.1, dist: 21, az: -8, el: 10, shiftX: 0.04, shiftY: 0.03 }, t2);
    tl.to(U, { on: 1, duration: 0.3, ease: "sine.out" }, t2);
    tl.to(P, { build: 1, duration: t1 - t2 - 0.5, ease: "sine.inOut" }, t2 + 0.2);
    move(t2 + 0.3, t1 - t2 - 0.6, { az: -16, el: 13, dist: 21.5, ty: 2.4 });
    tl.to(P, { wet: 1, duration: 0.6 }, tWa);
    panel(t0, t2);
    kinPart(m, "peat.1", 0, 11, { x: LX, y: 250, w: 780, size: 66, cls: "quote", em: ["hard", "long"], out: tM });
    kinPart(m, "peat.1", 11, 16, { x: LX, y: 330, w: 780, size: 66, cls: "quote", em: ["peat"], out: t2 - 0.1 });
    spot("Dead plants<em>only partly rotted, built up in swamps</em>", -4.3, 1.15, 2.22, tDe, t1 - 0.2, { w: 360 });
    src(t0, t1, "Illustration");
  }
  {
    // how much land: the peat squares light up on the map
    const t0 = at("peat.3", -0.3), tS = word("peat.3", "Picture", -0.3);
    reliefOn(t0, Object.assign({}, DUSK, WEST, { borders: 0.3, dim: 0.45 }));
    tl.set(RL.sparks, { k: 0, n: 0 }, t0 - 0.05);
    tl.set(RL.overlay, { a: "t-peat", b: "t-peat", box: D.peat_box, k: 0, wipe: 1, dark: 0.15, rep: 0 }, t0 - 0.05);
    tl.to(RL.overlay, { k: 1.3, duration: 1.2, ease: "sine.inOut" }, word("peat.3", "covers", -0.2));
    tl.fromTo(RL, { camAlt: 13.4, camLon: WEST.camLon - 0.8 }, { camAlt: 12.2, camLon: WEST.camLon + 0.6, duration: tS - t0, ease: "sine.inOut", immediateRender: false }, t0);
    tl.to(RL.overlay, { k: 0, duration: 0.4 }, tS - 0.2); reliefOff(tS + 0.2);
    const m = scene(t0, tS);
    on(counter1(m, "", pc(F("peat_land_lo")) + " to " + pc(F("peat_land_hi")) + "%", "of the land in this study is peat: the range of three peat maps", LX, 150), word("peat.3", "12", -0.3), tS - 0.1, { in: 0.3, y: 10 });
    src(t0, tS, "Lit: every square with any peat, " + F("peat_cells") + " of " + nf(F("land_cells")) + "; peat fills only part of most of them · PEATGRIDS, version 1.0 (Widyastuti et al. 2024), CC BY 4.0 · relief: ETOPO 2022");
  }
  {
    // seven equal pieces; a hundred sparks fall one by one: about half on the one piece of peat
    const tS = word("peat.3", "Picture", -0.3), t1 = at("peat.5", -0.3), g = layer(tS, t1, "push"), m = scene(tS, t1, "push"), tF = word("peat.3", "one", -0.3), tD = word("peat.4", "drop", -0.1), tE = word("peat.4", "other", 0.6), tH = word("peat.4", "46", -0.2);
    gsap.set(g, { y: -110 });                                     // (the picture higher in the frame, now it has no number card above it)
    V.drift(g, tS, t1, 960, 420);
    say(g, LX, PY + PH + PD + 34, "The land in this study, in seven equal pieces", "small-c", "start", tS + 0.3);
    for (let i = 0; i < 7; i++) on(block(g, pieceX(i), PY, PW, PH, "earth", { depth: PD }), tS + 0.2 + i * 0.14, null, { y: 18, in: 0.4 });
    on(block(g, pieceX(0), PY, PW, PH, "peat", { depth: PD }), tF, null, { in: 0.4 });
    say(g, pieceX(0) + PW / 2, PY + PH / 2 + 12, "Peat", "lbl2 ink", "middle", tF + 0.1);
    const NP = Math.round(((F("peat_det_lo") + F("peat_det_hi")) / 2) * 100), order = []; for (let i = 0; i < 100; i++) order.push(i < NP ? 1 : 0);   // the middle of the three peat maps' range
    for (let i = 99; i > 0; i--) { const j = Math.floor(rnd() * (i + 1)), tt = order[i]; order[i] = order[j]; order[j] = tt; }
    const yL = 828, xR0 = 470, cL = T(g, pieceX(0), yL, "0", "big-c hot"), cR = T(g, xR0, yL, "0", "big-c soft");
    on(cL, tD, null, { in: 0.3 }); on(cR, tD, null, { in: 0.3 });
    say(g, pieceX(0), yL + 42, "on the one piece of peat", "small-c", "start", tD + 0.1); say(g, xR0, yL + 42, "on the other six pieces", "small-c", "start", tD + 0.1);
    // the sparks pile up on the piece they land on, so the height of each pile is its share: 8 to a row
    let nL = 0, nR = 0; const fill = [0, 0, 0, 0, 0, 0, 0], sp = 26, per = 8, slot = (pi) => { const k = fill[pi]++; return [pieceX(pi) + PD / 2 + 6 + (k % per) * sp + 6, PY - PD / 2 - 14 - Math.floor(k / per) * sp]; };
    order.forEach((isPeat, i) => { const t = tD + (i / 100) * (tE - tD), pi = isPeat ? 0 : 1 + (nR % 6), [x, y] = slot(pi), c = svgEl("circle", { cx: x.toFixed(1), cy: y.toFixed(1), r: 10, class: "sparkdot" }, g);
      tl.fromTo(c, { autoAlpha: 0, y: -(y - 350) }, { autoAlpha: 1, y: 0, duration: 0.36, ease: "power2.in" }, t);
      if (isPeat) { nL++; tl.set(cL, { textContent: String(nL) }, t + 0.36); } else { nR++; tl.set(cR, { textContent: String(nR) }, t + 0.36); } });
    const topOf = (n) => PY - PD / 2 - 14 - Math.floor((n - 1) / per) * sp;                 // the top of a pile of n
    say(g, pieceX(0), topOf(NP) - 74, pc(F("peat_det_lo")) + " to " + pc(F("peat_det_hi")) + " percent", "gap-lab hot", "start", tH);
    say(g, pieceX(0), topOf(NP) - 40, "of the fire detections since 2012", "small-c", "start", tH + 0.2);
    say(g, pieceX(1) + 36, topOf(Math.ceil((100 - NP) / 6)) - 40, "The other six pieces share the rest", "small-c", "start", word("peat.4", "other", -0.2));
    say(g, 960, yL + 84, "Drawn at " + NP + "%. Three peat maps give " + pc(F("peat_det_lo")) + " to " + pc(F("peat_det_hi")) + "%", "small-c", "start", tH + 0.4);
    src(tS, t1, "The study's own count: NASA FIRMS · three peat maps: the Forestry Ministry's peat units, Global Forest Watch, PEATGRIDS");
  }
  {
    // drained, in 3D: on "canals" a canal is dug across the block and the camera turns to look along it; on "lower" the water drops,
    // lowest at the canal; on "dry" the top dries pale; on "burn" fire smoulders under the surface, the camera low by the cut, and
    // creeps; smoke seeps up, "out of sight". peat.6: a staff at the canal's edge, and the law's line 0.4 m below the surface
    const t0 = at("peat.5", -0.3), t1 = at("peat.7", -0.3), tC = word("peat.5", "canals", -0.2), tL = word("peat.5", "lower", -0.2), tD = word("peat.5", "dry", -0.25),
      tB = word("peat.5", "burn", -0.2), tO = word("peat.5", "out", -0.1), tWk = word("peat.5", "weeks", -0.2), tR = at("peat.6", -0.2), tLaw = word("peat.6", "law", -0.2),
      tN = word("peat.6", "0.4", -0.3), tWt = word("peat.6", "water", -0.2), m = scene(t0, t1, "push");
    burnRnd(408 + 24);
    const P = peatU({ wet: 0.45 }, t0, t1 + 0.1), top = PEAT0.h, LW = PEAT0.cx - PEAT0.cw / 2 - 0.16;
    shot(t0, t1, { tx: 0.6, ty: 2.3, tz: 0, dist: 23.5, az: -26, el: 20, shiftX: 0.04, shiftY: 0.03 }, { fin: 0.6, fout: 0.45 });
    move(t0, tC - t0 - 0.1, { az: -18, dist: 22.5 });
    tl.to(P, { canal: 1, duration: 1.1, ease: "power2.inOut" }, tC);
    move(tC, 1.7, { az: 10, el: 25, tx: 1.1, dist: 20.5 });
    tl.to(P, { table: 0.8, drop: 1.6, wet: 1, duration: 1.6, ease: "power2.inOut" }, tL);
    tl.to(P, { dry: 1, duration: 1.0, ease: "sine.out" }, tD);
    move(tL + 1.7, Math.max(0.6, tB - tL - 1.2), { tx: -1.0, ty: 2.3, dist: 16.5, az: -10, el: 7 });
    tl.to(P, { fire: 1, duration: 1.0, ease: "power2.out" }, tB);
    tl.fromTo(P, { fx: -2.8 }, { fx: -0.9, duration: tR - tB, ease: "none", immediateRender: false }, tB);
    tl.to(P, { smoke: 0.9, duration: 1.2 }, tO);
    move(tWk - 0.5, tR - tWk + 0.3, { ty: 2.9, el: 14, dist: 18, az: -16 });
    spot("Canal", PEAT0.cx + 0.6, top + 0.05, 2.2, tC + 0.8, tL + 1.6, { w: 200 });
    spot("Water table", -4.3, top - 0.84, 2.22, tL + 1.5, tR - 0.1, { w: 260 });
    spot("Dry peat", -4.3, top - 0.3, 2.22, tD + 0.5, tR - 0.1, { w: 220 });
    spot("Fire, under the surface<em>out of sight, for weeks or even months</em>", -1.9, top - 0.45, 2.22, tB + 0.6, tR - 0.1, { w: 380, cls: "hotspot" });
    // peat.6: the law, on a staff at the canal's edge
    tl.to(P, { fire: 0.3, smoke: 0.15, duration: 1.2 }, tR);
    move(tR, 1.8, { tx: 0.9, ty: 2.3, dist: 13.5, az: 4, el: 7 });
    tl.to(P, { staff: 1, duration: 0.7, ease: "power2.out" }, tLaw);
    tl.to(P, { law: 1, duration: 0.5 }, tN);
    spot("<small>The law, since 2014</small>" + F("wt_limit").toFixed(1) + " m below the surface<em>about knee deep</em>", LW + 0.08, top - F("wt_limit"), 2.25, tN + 0.2, t1 - 0.1, { w: 360 });
    spot("The water: deeper than that<em>counted as damaged peat</em>", LW + 0.08, top - 1.53, 2.25, tWt, t1 - 0.1, { w: 440 });
    src(t0, tR, "Illustration · NASA Science, 2026 · Nikonovas et al. 2020");
    src(tR, t1, "Illustration · Government Regulation 71/2014");
  }
  {
    const { t0, t1 } = inShort("peat.7", { em: ["but", "wet,"], w: 830 });
    const tK = word("peat.7", "Kept", -0.35);
    // the drained block, dry and smouldering, behind the words; "Kept wet": its water rises back to the surface and the fire goes out
    panel(t0, t1);
    const P = peatU({ canal: 1, table: 0.8, drop: 1.6, dry: 1, wet: 0.8, fire: 0.8, fx0: -2.8, fx: -1.4, smoke: 0.6 }, t0, t1 + 0.1);
    shot(t0, t1, { tx: 0.7, ty: 2.4, tz: 0, dist: 23, az: -28, el: 18, shiftX: 0.22, shiftY: 0.03 }, { fin: 0.7, fout: 0.5 });
    move(t0, t1 - t0, { az: -9, dist: 21.5 });
    tl.to(P, { table: 0.02, drop: 0.12, dry: 0, fire: 0, smoke: 0, duration: 2.4, ease: "power2.inOut" }, tK + 0.4);
  }

  // ═════════════ 4 · can a bad season be seen coming? (restyled 7 November 2026: no card, no headlines or tag strips) ═════════════
  // The map of western Indonesia comes up in the chapter's lead and stays under the year's line: the question set big over it, then the
  // warnings dropping on the line while the season's fires fall onto the map behind the cursor. The tests keep their charts, drifting,
  // with labels beside what they name; their results as counts
  {
    // 2026 on one line, March to October. A cursor carries the date along it: each warning drops on the line as the cursor reaches its
    // day, and the season's daily fire detections are drawn only behind the cursor, from 1 August, so the warnings are seen to come
    // while nothing burns yet; then an arrow measures from the first warning to the worst week
    const t0 = at("ahead.1", -0.5), t1 = at("ahead.5", -0.3), g = layer(t0, t1), m = scene(t0, t1), tMap = V.chap("ahead").start + 0.3;
    reliefOn(tMap, Object.assign({}, DUSK, WEST, { borders: 0.25, dim: 0.55, camAlt: WEST.camAlt + 1.6, shiftY: -0.12 }));
    tl.to(RL, { camLon: WEST.camLon + 2.0, camAlt: WEST.camAlt + 0.4, duration: t1 - tMap, ease: "sine.inOut" }, tMap);
    tl.set(RL.sparks, { pts: SEA.y26.pts, n: 0, fallN: 200, h: 0.5, size: 0.09, color: FIRE, k: 1.2 }, tMap);
    reliefOff(t1 + 0.1);
    panel(t0, at("ahead.2", -0.1));
    kinPart(m, "ahead.1", 0, 8, { x: LX, y: 170, w: 900, size: 70, cls: "quote", em: ["coming"], out: word("ahead.1", "The", -0.3) });
    kinPart(m, "ahead.1", 8, 18, { x: LX, y: 170, w: 900, size: 70, cls: "quote", em: ["yes", "not"], out: at("ahead.2", -0.25) });
    const x0 = LX, x1 = RX, y = 700, m0 = Date.UTC(2026, 2, 1), m1 = Date.UTC(2026, 10, 1);
    const X = (iso) => { const [yy, mm, dd] = iso.split("-").map(Number); return x0 + ((Date.UTC(yy, mm - 1, dd) - m0) / (m1 - m0)) * (x1 - x0); };
    svgEl("line", { x1: x0, x2: x1, y1: y, y2: y, class: "tline" }, g);
    ["Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct"].forEach((mo, i) => { const xx = X("2026-" + String(i + 3).padStart(2, "0") + "-01"); svgEl("line", { x1: xx, x2: xx, y1: y - 8, y2: y + 8, class: "tline" }, g); T(g, xx + 6, y + 34, mo, "mstrip-t"); });
    const W = [[F("cpc26_d"), "A US forecast: El Niño Watch, " + F("cpc26_pct") + "% chance", "ahead.2", "first", 300], [F("bmkg26_d"), "BMKG, Indonesia's weather agency: a weak to moderate El Niño", "ahead.3", "On", 180], [F("bmkg_cab_d"), "BMKG: El Niño already strong", "ahead.3", "By", 400], [F("asmc26_d").split(" / ")[2], "The region's haze centre: top alert, Level " + F("asmc26_top"), "ahead.3", "and", 490]];
    // the cursor's course: 1 March as the warnings are named, then each warning's day as it drops, then on to 16 October
    const K = [[word("ahead.2", "warnings", -0.2), "2026-03-01"]].concat(W.map(([iso, , lid, w]) => [word(lid, w, -0.2), iso]), [[end("ahead.3", 0.1), "2026-10-16"]]);
    const ms = (iso) => Date.UTC(...iso.split("-").map((v, i) => Number(v) - (i === 1 ? 1 : 0)));
    const tOf = (q) => { for (let i = 1; i < K.length; i++) { const a = ms(K[i - 1][1]), b = ms(K[i][1]); if (q <= b) return K[i - 1][0] + ((K[i][0] - K[i - 1][0]) * (q - a)) / (b - a); } return K[K.length - 1][0]; };
    W.forEach(([iso, txt, lid, w, h], i) => { const x = X(iso), t = word(lid, w, -0.2), left = i >= 2, pn = svgEl("g", {}, g);
      svgEl("line", { x1: x, x2: x, y1: y, y2: y - h, class: "wpin" }, pn); svgEl("circle", { cx: x, cy: y, r: 7, class: "wpin-dot" }, pn);
      T(pn, left ? x - 10 : x + 10, y - h + 6, dayMonth(iso), "wpin-d", left ? "end" : "start"); T(pn, left ? x - 10 : x + 10, y - h + 34, txt, "wpin-t", left ? "end" : "start");
      tl.fromTo(pn, { autoAlpha: 0, y: -24 }, { autoAlpha: 1, y: 0, duration: 0.4, ease: "back.out(1.6)" }, t); });
    // the fire ridge, 1 August to 16 October 2026 (the record's daily sums), drawn only behind the cursor
    const dd = SEA.y26.daily, mx = Math.max(...dd), xs = (i) => X("2026-08-01") + (i / (dd.length - 1)) * (X("2026-10-16") - X("2026-08-01")), top = dd.map((v, i) => xs(i).toFixed(1) + " " + (y - 6 - (v / mx) * 300).toFixed(1));
    const xAug = X("2026-08-01"), cid = "ahead-ridge-clip", cr = svgEl("rect", { x: xAug - 3, y: y - 346, width: 0, height: 346 }, svgEl("clipPath", { id: cid }, DEFS));
    svgEl("path", { d: "M" + xs(0) + " " + (y - 6) + "L" + top.join("L") + "L" + xs(dd.length - 1) + " " + (y - 6) + "Z", class: "ridge", "clip-path": "url(#" + cid + ")" }, g);
    const tAug = tOf(ms("2026-08-01")), tAnd = K[4][0], tEnd = K[5][0];
    tl.fromTo(cr, { attr: { width: 0 } }, { attr: { width: X(K[4][1]) - xAug + 3 }, duration: tAnd - tAug, ease: "none", immediateRender: false }, tAug);
    tl.to(cr, { attr: { width: X("2026-10-16") - xAug + 8 }, duration: tEnd - tAnd, ease: "none" }, tAnd);
    // and on the map, each day's fire detections fall as the cursor passes that day
    { const [mA, dA] = SEA.from.split("-").map(Number); for (let d = 0; d < ND; d++) { const q0 = Date.UTC(2026, mA - 1, dA + d), a = tOf(q0), b = tOf(q0 + 86400000);
        tl.to(RL.sparks, { n: SEA.y26.start[d + 1] + 200, duration: Math.max(0.02, b - a), ease: "none" }, a); } }
    say(g, RX, y - 330, "fire detections each day, 2026", "ridge-lab", "end", tAnd + 0.6);
    // the cursor: a line and a date flag, moving at the pace the voice tells the year
    const curW = svgEl("g", {}, g), cur = svgEl("g", {}, curW);
    svgEl("line", { x1: 0, x2: 0, y1: y + 8, y2: y - 128, class: "cursor-l" }, cur);   // (short: it marks the day, and passes under the warnings' labels) svgEl("circle", { cx: 0, cy: y, r: 6, class: "cursor-d" }, cur);
    svgEl("rect", { x: -70, y: y + 46, width: 140, height: 36, rx: 18, class: "cursor-f" }, cur);
    const ct = T(cur, 0, y + 71, "1 March", "cursor-t", "middle");
    gsap.set(cur, { x: X(K[0][1]) });
    on(curW, K[0][0] - 0.35, end("ahead.3", 0.5), { in: 0.35 });
    for (let i = 1; i < K.length; i++) tl.fromTo(cur, { x: X(K[i - 1][1]) }, { x: X(K[i][1]), duration: K[i][0] - K[i - 1][0], ease: "none", immediateRender: false }, K[i - 1][0]);
    for (let q = ms("2026-03-02"); q <= ms("2026-10-16"); q += 86400000) { const d = new Date(q); tl.set(ct, { textContent: d.getUTCDate() + " " + MON[d.getUTCMonth()] }, tOf(q)); }
    // the arrow: first warning to worst week
    const tA = at("ahead.4", -0.2), wk = SEA.peak["2026"], xa = X(F("cpc26_d")), xb = X(wk.from), wr = svgEl("rect", { x: xb, y: y - 330, width: X(wk.to) - xb + 4, height: 324, rx: 4, fill: "rgba(255,138,61,0.22)", stroke: "#FFB27A", "stroke-width": 2 }, g);
    tl.fromTo(wr, { autoAlpha: 0 }, { autoAlpha: 1, duration: 0.4 }, word("ahead.4", "worst", -0.3)); say(g, xb + 2, y - 352, "worst week", "ridge-lab", "start", word("ahead.4", "worst", -0.2));
    const ar = svgEl("path", { d: "M" + xa + " " + (y + 66) + "H" + (xb - 8), class: "gap-line" }, g), arH = svgEl("path", { d: "M" + (xb - 24) + " " + (y + 54) + "L" + (xb - 6) + " " + (y + 66) + "L" + (xb - 24) + " " + (y + 78), fill: "none", stroke: "#FFE7C2", "stroke-width": 3 }, g);
    draw(ar, tA, 1.0, "power1.inOut"); on(arH, tA + 0.95, null, { in: 0.2 });
    say(g, (xa + xb) / 2, y + 112, "more than five months", "gap-lab", "middle", word("ahead.4", "five", -0.3));
    say(g, (xa + xb) / 2, y + 146, "by the calendar; the first warnings were about El Niño, not fire", "small-c", "middle", tA + 0.8);
    CRED1(t0, t1, "NOAA CPC · BMKG · ASEAN Specialised Meteorological Centre, as quoted with their dates · fire: NASA FIRMS · relief: NASA Blue Marble on ETOPO 2022");
  }
  {
    // fifteen seasons, two orders: where the 1 July forecasts put them (left), where they came out by how much land had fire (right).
    // ahead.5: the forecast archive as a strip of seasons, live and re-run; then the columns built one season at a time, worst first,
    // each thread drawn as it is matched, 2012 left out. ahead.6: 2012 lit on the left at "sixth"; beside the right column, a patch of
    // the study's squares lighting day by day (what "how much land had fire each day" counts); 2012's thread sent across on
    // "third-worst"; the verdict at full size
    const t0 = at("ahead.5", -0.3), t1 = at("ahead.7", -0.3), g = layer(t0, t1, "push"), m = scene(t0, t1, "push"), xL = 1040, xR = 1560, y0 = 190, dy = 40, tO = word("ahead.5", "They", -0.2);
    const t12 = word("ahead.6", "2012", -0.2), tSx = word("ahead.6", "sixth", -0.2), tTh = word("ahead.6", "though", -0.2), tTw = word("ahead.6", "third", -0.2), tV = word("ahead.6", "season", 0.0);
    say(g, xL - 20, y0 - 50, "1 July forecast", "rk-head", "middle", t0 + 0.2); say(g, xR + 20, y0 - 50, "how much land had fire", "rk-head", "middle", t0 + 0.2);
    const rows = D.ranks.slice().sort((a, b) => a[2] - b[2]);                // worst first, by how the season came out
    const nth = (q) => q + ([11, 12, 13].includes(q % 100) ? "th" : ["th", "st", "nd", "rd"][q % 10] || "th");
    let k = 0;
    rows.forEach(([yr, p, o]) => { const yl = y0 + (p - 1) * dy, yr2 = y0 + (o - 1) * dy, hot = yr === 2012;
      const ln = svgEl("path", { d: "M" + (xL + 60) + " " + yl + "C" + (xL + xR) / 2 + " " + yl + " " + (xL + xR) / 2 + " " + yr2 + " " + (xR - 60) + " " + yr2, class: "rk-line" + (hot ? " hot" : "") }, g);
      const a = T(g, xL + 40, yl + 8, String(yr), "rk-yr" + (hot ? " hot" : ""), "end"), b = T(g, xR - 40, yr2 + 8, String(yr), "rk-yr" + (hot ? " hot" : ""));
      if (hot) {                                                             // 2012: lit on "2012", its miss sent across on "third-worst"
        pop(a, t12, { from: 1.6 }); say(g, xL - 24, yl + 8, nth(F("an1_2012_pred")), "rk-yr hot", "end", tSx);
        V.draw(ln, tTw, 0.7, "power1.inOut"); on(b, tTw + 0.55, null, { in: 0.3 }); say(g, xR + 30, yr2 + 8, nth(F("an1_2012_out")), "rk-yr hot", "start", tTw + 0.7);
        return; }
      const t = tO + 0.1 + k * 0.3; k++;
      tl.fromTo([a, b], { autoAlpha: 0 }, { autoAlpha: 1, duration: 0.25 }, t); V.draw(ln, t + 0.05, 0.45); });
    V.drift(g, t0, t1, 1300, 420);
    // the archive: fifteen seasons, live forecasts since 2017, re-forecasts run later before that
    { const tLv = word("ahead.5", "live", -0.2), tBf = word("ahead.5", "before", -0.2), live0 = F("reforecast_to") + 1, YS = D.ranks.map((r) => r[0]).sort((a, b) => a - b), cx = (i) => LX + i * 46;
      YS.forEach((yr, i) => { const c = svgEl("rect", { x: cx(i), y: 264, width: 40, height: 34, rx: 6, class: "daycell" }, g); on(c, tLv - 0.3 + i * 0.02, null, { in: 0.25 });
        const lit = svgEl("rect", { x: cx(i), y: 264, width: 40, height: 34, rx: 6, class: yr >= live0 ? "arch live" : "arch rerun" }, g); on(lit, (yr >= live0 ? tLv : tBf) + (i % 10) * 0.04, null, { in: 0.3 });
        on(T(g, cx(i) + 20, 322, "’" + String(yr).slice(2), "yr-lab" + (yr === live0 ? " hot" : ""), "middle"), tLv - 0.3 + i * 0.02, null, { in: 0.25 }); });
      const iL = YS.indexOf(live0);
      say(g, cx(iL), 252, "live forecasts, since " + live0, "small-c", "start", tLv + 0.1);
      say(g, LX, 356, "before that: re-forecasts, run later", "small-c", "start", tBf + 0.1); }
    on(counter1(m, "", F("an1_rho").toFixed(2), "how closely the forecasts' order matched the real one: 1 is the exact order", LX, 410), word("ahead.5", "nearly", -0.1), at("ahead.6", -0.2), { in: 0.3, y: 10 });
    say(g, xR + 20, y0 + 15 * dy + 24, "squares with fire each day, not the count", "small-c", "middle", at("ahead.6", -0.1));
    tag(m, "", "<span class='xmark'>✕</span>That one miss failed the test<em>The test was set before it ran</em>", LX, 722, tV, null, { w: 760, cls: "verdict" });
    // what the right-hand order counts: a patch of the study's squares (8 x 8, Central and South Kalimantan) lighting day by day over
    // the eight days before 2026's worst week, with the count of squares with fire each day
    { const P = D.patch, cs = 22, PX = 1636, PY = 236, sq = (k2) => [PX + (k2 % 8) * cs, PY + (7 - Math.floor(k2 / 8)) * cs], dt = (tTw - 0.5 - tTh) / P.days.length, pg = svgEl("g", {}, g);
      P.present.forEach((k2) => { const [x, y] = sq(k2); svgEl("rect", { x, y, width: cs - 3, height: cs - 3, rx: 3, class: "pcell" }, pg); });
      const nt = T(pg, PX, PY + 8 * cs + 30, "", "patch-n", "start"), dtx = T(pg, PX, PY - 14, "", "patch-d", "start");
      P.days.forEach((d, i) => { const dg = svgEl("g", {}, pg), ta = tTh + 0.25 + i * dt; d.lit.forEach((k2) => { const [x, y] = sq(k2); svgEl("rect", { x, y, width: cs - 3, height: cs - 3, rx: 3, class: "pcell lit" }, dg); });
        gsap.set(dg, { autoAlpha: 0 }); tl.set(dg, { autoAlpha: 1 }, ta); if (i < P.days.length - 1) tl.set(dg, { autoAlpha: 0 }, ta + dt);
        tl.set(nt, { textContent: d.lit.length + " squares with fire" }, ta); tl.set(dtx, { textContent: dayMonth(d.date) + " 2026" }, ta); });
      on(pg, tTh, tTw - 0.1, { in: 0.3, out: 0.35 }); }
    src(t0, t1, "Seasonal dryness forecasts: Copernicus Emergency Management Service (CC BY 4.0) · the study's own ranking · squares with fire: NASA FIRMS");
  }
  {
    // each step held: forecast, dryness, fire; within a season, no signal a week better than the calendar
    const t0 = at("ahead.7", -0.3), t1 = at("ahead.9", -0.3), m = scene(t0, t1, "push"), tW = at("ahead.8", -0.2), g = layer(t0, tW, "push"), tA = word("ahead.7", "drier", -0.2), tB = word("ahead.7", "matched", -0.2), Y0 = 300;
    V.drift(g, t0, tW, 960, 420);
    // 1 the forecast: the fifteen seasons' two orders, small
    { const G1 = svgEl("g", {}, g), xL = 170, xR = 520, y0 = Y0, dy = 20; D.ranks.forEach(([yr, p, o]) => svgEl("path", { d: "M" + xL + " " + (y0 + (p - 1) * dy) + "C" + (xL + xR) / 2 + " " + (y0 + (p - 1) * dy) + " " + (xL + xR) / 2 + " " + (y0 + (o - 1) * dy) + " " + xR + " " + (y0 + (o - 1) * dy), class: "rk-line" }, G1)); on(G1, t0 + 0.4, null, { in: 0.5 }); say(g, (xL + xR) / 2, Y0 + 330, "The forecast", "heap-lab", "middle", t0 + 0.5); }
    // 2 how dry the ground got: a block of peat, dried from the top
    { const x = 780, w = 340, H = 240, y = Y0 + 20; on(block(g, x, y, w, H, "peat", { depth: 16 }), tA - 0.2, null, { y: 14, in: 0.4 }); const dry = svgEl("rect", { x, y, width: w, height: H * 0.55, fill: "#B08A52" }, g); V.origin(dry, x + " " + y); tl.fromTo(dry, { scaleY: 0 }, { scaleY: 1, duration: 0.8, ease: "power2.out" }, tA); say(g, x + w / 2, Y0 + 330, "How dry the ground got", "heap-lab", "middle", tA); }
    // 3 how much burned: a heap of embers
    heap(g, 1520, Y0 + 262, 90, tB, 200); say(g, 1520, Y0 + 330, "How much burned", "heap-lab", "middle", tB);
    [[640, tA], [1230, tB]].forEach(([x, t]) => { const a = svgEl("path", { d: "M" + (x - 56) + " " + (Y0 + 130) + "H" + (x + 56) + "M" + (x + 40) + " " + (Y0 + 116) + "L" + (x + 58) + " " + (Y0 + 130) + "L" + (x + 40) + " " + (Y0 + 144), class: "chain-arrow" }, g); on(a, t - 0.1, null, { in: 0.3 }); const ck = T(g, x, Y0 + 104, "✓", "ok-mark", "middle"); on(ck, t + 0.3, null, { in: 0.3 }); });
    // within a season (data/checks/AN-3.json): one province's season, chosen by rule in visuals.py. Its daily fire detections draw; the
    // day its fires took off; the calendar's date and the best signal's date, each measured from it; the signal's gap folded over onto
    // the calendar's, the difference lit, and a week's ruler laid against it
    on(box(m, "qkick", "Within a season · the calendar: simply guessing each province's usual date", LX, 196, 1400), tW + 0.2, t1 - 0.1, { in: 0.35, y: 8 });
    { const A = D.an3, rg = layer(tW, t1), n = A.daily.length, cx0 = LX, cw = 1700, px = cw / (n - 1), xd = (iso) => cx0 + px * Math.round((Date.parse(iso) - Date.parse(A.from)) / 86400000), base = 540, H = 200, mxA = Math.max(...A.daily);
      const xO = xd(A.onset), xC = xd(A.calendar), xS = xd(A.signal), xF = xO + (xO - xS);
      const tR = tW + 0.3, tF = word("ahead.8", "fires", -0.2), tDt = word("ahead.8", "dated", -0.2), tSt = word("ahead.8", "start", -0.2), tLe = word("ahead.8", "least", -0.2), tWk = word("ahead.8", "week", -0.2), tCa = word("ahead.8", "calendar", -0.2);
      say(rg, LX, 282, "One province as an example: " + A.province + ", fire detections each day, " + dayMonth(A.from) + " to " + longDate(A.to), "small-c", "start", tW + 0.4);
      svgEl("line", { x1: cx0, x2: cx0 + cw, y1: base, y2: base, class: "tline" }, rg);
      ["Aug", "Sep", "Oct"].forEach((mo, i) => T(rg, xd(A.from.slice(0, 5) + String(8 + i).padStart(2, "0") + "-01") + 6, base + 32, mo, "mstrip-t"));
      const ptsA = A.daily.map((v, i) => (cx0 + i * px).toFixed(1) + " " + (base - 4 - (v / mxA) * H).toFixed(1)), rid = "an3-clip", rr = svgEl("rect", { x: cx0 - 2, y: base - H - 12, width: 0, height: H + 14 }, svgEl("clipPath", { id: rid }, DEFS));
      svgEl("path", { d: "M" + cx0 + " " + (base - 4) + "L" + ptsA.join("L") + "L" + (cx0 + cw) + " " + (base - 4) + "Z", class: "ridge", "clip-path": "url(#" + rid + ")" }, rg);
      tl.fromTo(rr, { attr: { width: 0 } }, { attr: { width: cw + 6 }, duration: 2.4, ease: "none", immediateRender: false }, tR);
      // the take-off: the first day its seven-day count passed its own usual high (the record's rule)
      const tk = svgEl("path", { d: "M" + xO + " " + (base - H - 20) + "V" + (base + 176), class: "tko" }, rg); V.draw(tk, tF, 0.5, "power1.out");
      say(rg, xO + 12, base - H - 2, "Fires took off: " + dayMonth(A.onset), "tko-lab", "start", tF + 0.2);
      // the calendar's date and the best signal's date, each a gap from the take-off
      const yC = base + 82, yS = base + 146;
      pop(svgEl("circle", { cx: xC, cy: base, r: 8, class: "wpin-dot" }, rg), tDt, { from: 0.3 }); say(rg, xC, base + 32, dayMonth(A.calendar), "wpin-d", "middle", tDt + 0.1);
      V.draw(svgEl("path", { d: "M" + xO + " " + yC + "H" + xC + "M" + xO + " " + (yC - 10) + "V" + (yC + 10) + "M" + xC + " " + (yC - 10) + "V" + (yC + 10), class: "brk" }, rg), tDt + 0.1, 0.6);
      say(rg, (xO + xC) / 2, yC - 12, "the calendar: " + A.err_cal + " days late", "brk-lab", "middle", tDt + 0.4);
      pop(svgEl("circle", { cx: xS, cy: base, r: 8, class: "sig-dot" }, rg), tSt, { from: 0.3 }); say(rg, xS + 12, base + 32, dayMonth(A.signal), "wpin-d sig", "start", tSt + 0.1);
      const sb = svgEl("g", {}, rg); svgEl("path", { d: "M" + xO + " " + yS + "H" + xS + "M" + xO + " " + (yS - 10) + "V" + (yS + 10) + "M" + xS + " " + (yS - 10) + "V" + (yS + 10), class: "brk sig" }, sb);
      on(sb, tSt + 0.1, null, { in: 0.35 }); V.origin(sb, xO + " " + yS);
      const sl = say(rg, (xO + xS) / 2, yS - 12, "the best signal: " + A.err_sig + " days early", "brk-lab sig", "middle", tSt + 0.4);
      // folded over onto the calendar's side: the difference is what the signal gained; a week is what it had to gain
      tl.to(sb, { scaleX: -1, duration: 0.5, ease: "power2.inOut" }, tLe); tl.to(sl, { attr: { x: (xO + xF) / 2 }, duration: 0.5, ease: "power2.inOut" }, tLe);
      const dbox = svgEl("rect", { x: Math.min(xF, xC), y: yC + 14, width: Math.abs(xC - xF), height: yS - yC - 28, rx: 4, class: "gain" }, rg); on(dbox, tLe + 0.5, null, { in: 0.3 });
      say(rg, Math.max(xF, xC) + 14, (yC + yS) / 2 + 9, (A.err_cal - A.err_sig) + " days better", "gap-lab hot", "start", tLe + 0.6);
      const wkR = block(rg, xF, yS + 22, F("an3_days") * px, 16, "", { tone: ["#FFE7C2", "#FFF4DE", "#C9B48E"], depth: 6 }); grow(wkR, xF, yS + 30, tWk, 0.5);
      say(rg, xF + F("an3_days") * px + 18, yS + 37, "a week: what it had to gain", "therm-reflab", "start", tWk + 0.3);
      on(counter1(m, "c15", "about " + F("an3_gain").toFixed(1) + " days", "better than the calendar, over " + F("an3_n") + " province-seasons: not a week", LX, 740), tCa, t1 - 0.1, { in: 0.3, y: 10 }); }
    src(t0, t1, "The study's own tests: forecasts and dryness from Copernicus (CC BY 4.0); fire from NASA FIRMS");
  }
  {
    const { t0, t1 } = inShort("ahead.9", { em: ["coming.", "not", "yet."], w: 840 });
    // the map again, 2026's season on it, drifting behind the words
    reliefOn(t0, Object.assign({}, DUSK, WEST, { borders: 0.3, dim: 0.35, camLon: WEST.camLon + 2.4, shiftX: 0.2 }));
    tl.to(RL, { camLon: WEST.camLon + 0.8, camAlt: WEST.camAlt - 0.6, duration: t1 - t0, ease: "sine.inOut" }, t0);
    tl.set(RL.sparks, { pts: SEA.y26.pts, n: SEA.y26.pts.length + 300, fallN: 300, h: 0.5, size: 0.09, color: FIRE, k: 0.7 }, t0 - 0.04);
    panel(t0, t1);
    reliefOff(t1);
  }

  // ═════════════ 5 · who is burning? (restyled 7 November 2026: no card, no headlines; caveats as quiet notes) ═════════════
  {
    // Central Kalimantan at night, 2026's fire on it: the question people ask most
    const t0 = V.chap("who").start + 0.3, t1 = at("who.2", -0.3);
    reliefOn(t0, Object.assign({}, NIGHT, KALI, { borders: 0.25, dim: 0.62, shiftX: 0.24 }));
    tl.set(RL.overlay, { k: 0 }, t0 - 0.05);
    tl.set(RL.sparks, { pts: SEA.y26.pts, n: SEA.y26.pts.length + 300, fallN: 300, h: 0.4, size: 0.05, color: FIRE, k: 0.6 }, t0 - 0.04);   // (close up, a full-size carpet reads as a lattice)
    tl.fromTo(RL, { camAlt: 7.9, camLon: KALI.camLon - 0.8 }, { camAlt: 6.6, camLon: KALI.camLon + 0.4, duration: t1 - t0 + 0.6, ease: "sine.inOut", immediateRender: false }, t0);
    reliefOff(t1 + 0.15);
    svgEl("rect", { x: 0, y: 0, width: 1160, height: 1080, fill: "url(#pp-panel)" }, layer(t0, t1));
    const m = scene(t0, t1);
    kinPart(m, "who.1", 6, 9, { x: LX, y: 200, w: 820, size: 96, cls: "quote", em: ["burning"], out: word("who.1", "Satellites", -0.25) });
    kinPart(m, "who.1", 9, 22, { x: LX, y: 200, w: 820, size: 62, cls: "quote", em: ["where", "who"], out: t1 - 0.05 });
    src(t0, t1, "2026's fire detections: NASA FIRMS · night lights: NASA Black Marble · relief: ETOPO 2022");
  }
  {
    // good at where: a burned patch and the detections' rings; then ten patches, nine with a mark close by
    const t0 = at("who.2", -0.3), t1 = at("who.3", -0.3), g = layer(t0, t1, "push"), m = scene(t0, t1, "push"), cx = 1320, cy = 480;
    const pts = []; for (let i = 0; i < 26; i++) { const a = (i / 26) * 2 * Math.PI, r = 250 + 70 * Math.sin(3 * a) + 40 * Math.cos(5 * a + 1) + (rnd() - 0.5) * 30; pts.push([cx + Math.cos(a) * r * 1.25, cy + Math.sin(a) * r * 0.8]); }
    const patch = svgEl("path", { d: poly(pts), class: "burn" }, g);
    tl.fromTo(patch, { autoAlpha: 0, scale: 0.9, transformOrigin: cx + "px " + cy + "px" }, { autoAlpha: 1, scale: 1, duration: 0.6 }, t0 + 0.1);
    for (let i = 0; i < 46; i++) { const a = rnd() * 2 * Math.PI, rr = Math.sqrt(rnd()) * 230, x = cx + Math.cos(a) * rr * 1.25, y = cy + Math.sin(a) * rr * 0.78, r = svgEl("circle", { cx: x, cy: y, r: 62, class: "kmring" }, g), d = svgEl("circle", { cx: x, cy: y, r: 5, class: "ember-dot" }, g);
      tl.fromTo(d, { autoAlpha: 0 }, { autoAlpha: 1, duration: 0.2 }, word("who.2", "burned", -0.2) + i * 0.03);
      tl.fromTo(r, { autoAlpha: 0, attr: { r: 6 } }, { autoAlpha: 1, attr: { r: 62 }, duration: 0.5, ease: "power2.out" }, word("who.2", "kilometre", -0.3) + i * 0.02); }
    V.drift(g, t0, t1, cx, cy);
    on(counter1(m, "", pc(F("pp4a")) + "%", "of the land that burned in 2019 lay within a kilometre of a fire detection", LX, 300), word("who.2", "88", -0.3), t1 - 0.05, { in: 0.3, y: 10 });
    say(g, cx, 818, "Illustration of one burned area; the " + pc(F("pp4a")) + "% is the study's count over all of 2019's burned land", "credit-svg", "middle", t0 + 0.5);
    src(t0, t1, "Burned area 2019: Gaveau et al. 2021 (Sentinel-2), CC BY 4.0 · fire detections: NASA FIRMS");
  }
  {
    // canals and roads through peat: their one-kilometre bands cover most of the peat; the fire starts fall inside; the pull, on a dial
    const t0 = at("who.3", -0.3), t1 = at("who.5", -0.3), g = layer(t0, t1, "push"), m = scene(t0, t1, "push"), x0 = 940, y0 = 150, W = 880, H = 640, tB = word("who.4", "71", -0.6), tD = word("who.4", "84", -0.3);
    // the board in 3D: the peat, then its canals and roads drawn on (on "canals"), then their one-kilometre bands (on "71"); the fires'
    // starts rise from it as columns of light on "84": the same 40 the 2D illustration had (the same draws), 34 of them within a
    // kilometre; the camera comes down low among them, then back up over the bands
    say(g, LX, 760, "Illustration, to scale. Pale bands: within a kilometre", "small-c", "start", tB + 0.2); say(g, LX, 794, "Columns of light: where fires started", "small-c", "start", tD + 0.4);
    const CB = [[[960, 240], [1160, 220], [1360, 280], [1800, 230]], [[1000, 150], [1040, 340], [1020, 580], [1080, 790]], [[960, 530], [1200, 550], [1500, 480], [1800, 570]], [[1500, 150], [1460, 340], [1540, 580], [1480, 790]], [[1180, 150], [1250, 300], [1240, 430], [1300, 530]]], PTS = CB.flatMap((q) => Array.from({ length: 61 }, (_, i) => V.bez(q, i / 60))), far = (x, y) => Math.min(...PTS.map(([a, b]) => Math.hypot(x - a, y - b)));
    const starts = []; for (let i = 0; i < 40; i++) { const near = i % 20 < 17; let x, y; do { x = 960 + rnd() * 840; y = 170 + rnd() * 600; } while (near ? far(x, y) > 70 : far(x, y) < 84); starts.push([x, y]); }   // 34 of 40 inside the bands: 85 of every 100
    const BW = 8.8, BH = 6.4, toB = ([x, y]) => [((x - x0) / W - 0.5) * BW, ((y - y0) / H - 0.5) * BH], tCn = word("who.3", "canals", -0.2);
    const B1 = addU({ kind: "photo", a: "t-board-0", b: "t-board-a", wipe: 0, x: 0, y: 0.13, z: BH / 2 + 0.14, w: BW, h: BH, tilt: 90, on: 1, bright: 1.05 }, t0, tB);
    const B2 = addU({ kind: "photo", a: "t-board-a", b: "t-board-b", wipe: 0, x: 0, y: 0.13, z: BH / 2 + 0.14, w: BW, h: BH, tilt: 90, on: 1, bright: 1.05 }, tB, t1 + 0.1);
    tl.to(B1, { wipe: 1, duration: 1.4, ease: "power1.inOut" }, tCn);
    tl.to(B2, { wipe: 1, duration: 1.2, ease: "power1.inOut" }, tB + 0.05);
    const STs = addU({ kind: "bars", bars: starts.map((q) => { const [x, z] = toB(q); return { x, z, w: 0.09, d: 0.09, h: 0.85, style: "rkAmber", grow: 0, laser: true, zap: 0 }; }) }, t0, t1 + 0.1);
    STs.bars.forEach((b, i) => { const t = tD + i * 0.035; tl.to(b, { grow: 1, duration: 0.5, ease: "power2.out" }, t); zap3(b, t, 0.5); });
    shot(t0, t1, { tx: 0, ty: 0, tz: 0.2, dist: 19, az: -14, el: 56, shiftX: 0.2, shiftY: 0.0 }, { fin: 0.6, fout: 0.45 });
    move(t0, tCn + 1.6 - t0, { az: -6, el: 50, dist: 18 });
    move(tD - 0.3, 2.6, { az: 22, el: 24, dist: 19.5, ty: 0.5 });
    move(tB - 0.2, Math.max(1, t1 - tB - 0.4), { az: 6, el: 50, dist: 19.5, ty: 0 });
    tag(m, "", "<span class='s-canal'>Canals</span> and <span class='s-road'>roads</span> on the peat", LX, 150, t0 + 0.3, null, { w: 720 });
    const HG = 92, Y1 = 330, Y2 = 540, KK = 640;
    tag(m, "", "Burned peat, in fires that started within a kilometre of one", LX, Y1 - 44, tD, null, { w: 760, cls: "small-tag" });
    hb(g, LX, Y1, KK * F("pp3_s_lo"), HG - 34, "fire", tD + 0.1, 0.9); hb(g, LX + KK * F("pp3_s_lo"), Y1, KK * (F("pp3_s_hi") - F("pp3_s_lo")), HG - 34, "range coral", tD + 0.9, 0.3, { plain: true });
    say(g, LX + KK * F("pp3_s_hi") + 24, Y1 + 42, pc(F("pp3_s_lo")) + " to " + pc(F("pp3_s_hi")) + "%", "mid amber", "start", tD + 0.8);
    tag(m, "", "All peat within a kilometre of one, burned or not", LX, Y2 - 44, tB + 0.2, null, { w: 760, cls: "small-tag" });
    hb(g, LX, Y2, KK * F("pp3_a"), HG - 34, "land", tB + 0.3, 0.9);
    say(g, LX + KK * F("pp3_a") + 24, Y2 + 42, pc(F("pp3_a")) + "%", "mid", "start", tB + 1.0);
    tag(m, "", "It lies that close anyway", LX, Y2 + 80, word("who.4", "lies", -0.2), null, { w: 700 });
    tag(m, "", "<span class='xmark'>✕</span>This test failed its mark", LX, Y2 + 132, word("who.4", "close", -0.1), null, { w: 700, cls: "verdict" });   // (the voice leaves it out: said on screen)
    src(t0, t1, "Illustration · canals: Dadap et al. 2021, 2017 imagery (CC BY 3.0) · roads: © OpenStreetMap, ODbL, October 2026 · both used for every season · starts: Global Fire Atlas (Andela et al.), CC BY 4.0, and first detections");
  }
  {
    // two ways of placing one fire's start: two pins about 1.2 km apart
    const t0 = at("who.5", -0.3), t1 = at("who.6", -0.3), g = layer(t0, t1, "push"), m = scene(t0, t1, "push"), y = 530, xa = 1110, k = 340;
    svgEl("rect", { x: 930, y: 210, width: 880, height: 530, rx: 20, class: "burn soft" }, g);
    const dx = k * F("pp4b_km"), p1 = svgEl("g", { transform: "translate(" + xa + " " + y + ") scale(1.7)" }, g), p2 = svgEl("g", { transform: "translate(" + (xa + dx) + " " + y + ") scale(1.7)" }, g);
    [p1, p2].forEach((p, i) => { svgEl("path", { d: "M0 0C-16 -22 -22 -34 -22 -46A22 22 0 0 1 22 -46C22 -34 16 -22 0 0Z", class: i ? "pin-b" : "pin-a" }, p); pop(p, word("who.5", "two", -0.1) + i * 0.4, { from: 0.3 }); });
    const gap = svgEl("path", { d: "M" + xa + " " + (y + 26) + "H" + (xa + dx), class: "gap-line" }, g); draw(gap, word("who.5", "1.2", -0.4), 0.6);
    say(g, xa + dx / 2, y + 70, "about " + F("pp4b_km").toFixed(1) + " km", "gap-lab", "middle", word("who.5", "1.2", -0.2));
    say(g, xa, y - 112, "a published fire atlas", "pin-lab", "middle", word("who.5", "two", 0.2)); say(g, xa + dx, y - 112, "the first satellite detection", "pin-lab", "middle", word("who.5", "two", 0.5));
    V.drift(g, t0, t1, xa + dx / 2, y);
    say(g, xa + dx / 2, y + 112, "a start here: the first time a fire was seen, not when it was lit", "small-c", "middle", word("who.5", "So", -0.2));
    src(t0, t1, "Global Fire Atlas (Andela et al.), CC BY 4.0, against first detections, NASA FIRMS · illustration; the distance is to scale");
  }
  {
    // production forest: its share of the land; an even share of the fire would match it; it held more. Then the other kinds of land, then the stamp
    const t0 = at("who.6", -0.3), t8 = at("who.7", -0.3), t1 = at("who.9", -0.3), g = layer(t0, t8, "push"), m = scene(t0, t8, "push"), X0 = LX, KK = 3000, H1 = 74, Y1 = 380, Y2 = 590;
    const tC = word("who.6", "covers", -0.3), tI = word("who.6", "If", -0.2), tH = word("who.6", "held", -0.2);
    V.drift(g, t0, t8, 960, 500);
    kinPart(m, "who.6", 0, 5, { x: LX, y: 150, w: 1200, size: 66, cls: "quote", em: ["land"], out: tH + 1.6 });
    on(box(m, "note", "State production forest: land the state sets aside for timber, or to convert. “Hardest” among the kinds on the forestry and oil-palm maps. <em>The extra fire is on its peat: on other soil it held less than its share.</em>", LX, 744, 1500), word("who.6", "state", 0.2), t8 - 0.05, { in: 0.35, y: 8 });
    [Y1, Y2].forEach((y) => on(block(g, X0, y, 1500, H1, "track"), t0 + 0.3, null, { in: 0.4 }));
    tag(m, "", "Its share of the land in the study", X0, Y1 - 44, t0 + 0.4, null, { w: 760, cls: "small-tag" });
    hb(g, X0, Y1, KK * F("prod_land"), H1, "land", tC + 0.1, 0.9);
    say(g, X0 + KK * F("prod_land") + 36, Y1 + 52, pc(F("prod_land")) + "%", "huge", "start", tC + 0.8);
    tag(m, "", "Its share of the fire detections", X0, Y2 - 44, t0 + 0.5, null, { w: 760, cls: "small-tag" });
    const dashX = X0 + KK * F("prod_land");
    on(block(g, X0, Y2, KK * F("prod_land"), H1, "track"), tI, tH + 0.5, { in: 0.4 });
    hb(g, X0, Y2, KK * F("prod_fire"), H1, "fire", tH, 1.0);
    const dl = svgEl("line", { x1: dashX, x2: dashX, y1: Y2 - 30, y2: Y2 + H1 + 28, class: "dashline" }, g); on(dl, tI + 0.1, null, { in: 0.3 });
    say(g, dashX + 12, Y2 + H1 + 46, "if fire fell evenly: " + pc(F("prod_land")) + "%", "therm-reflab", "start", tI + 0.3);
    say(g, X0 + KK * F("prod_fire") + 36, Y2 + 52, pc(F("prod_fire")) + "%", "huge amber", "start", word("who.6", "40", -0.1));
    src(t0, t8, "Fire detections 2012–2026: NASA FIRMS · state forest: Kementerian Kehutanan, SIGAP (June 2026) · totals for the whole study");
    // the other kinds: pairs of bars, grey for land, ember for fire detections
    const g2 = layer(t8, t1, "push"), m2 = scene(t8, t1, "push"), kinds = [["palm_big", "Looks like large oil-palm plantations", "oil"], ["palm_small", "Looks like small oil-palm farms", "small"], ["cons", "Conservation and protection forest", "conservation"]], K2 = 2100, xx = 900, yy0 = 190, dy = 190;
    V.drift(g2, t8, t1, 1400, 400);
    tag(m2, "", "<i class='k-land'></i> share of the land &nbsp; <i class='k-fire'></i> share of the fire detections", xx, 92, t8 + 0.3, null, { w: 900, cls: "small-tag" });
    on(box(m2, "note", "On its own peat, conservation and protection forest held about " + Math.round(D.land_peat.cons_peat[1]) + " times its share of the land", xx, 760, 900), word("who.7", "conservation", -0.2), at("who.8", -0.2), { in: 0.35, y: 8 });
    kinds.forEach(([k, name, w], i) => { const y = yy0 + i * dy, t = word("who.7", w, -0.3);
      say(g2, xx, y - 26, name, "land-name", "start", t);
      hb(g2, xx, y, K2 * F(k + "_land"), 34, "land", t + 0.05, 0.7, { sparks: 2 }); hb(g2, xx, y + 54, K2 * F(k + "_fire"), 34, "fire", t + 0.45, 0.7, { sparks: 2 });
      say(g2, xx + K2 * F(k + "_land") + 20, y + 26, pc(F(k + "_land")) + "%", "land-num", "start", t + 0.6); say(g2, xx + K2 * F(k + "_fire") + 20, y + 80, pc(F(k + "_fire")) + "%", "land-num fire", "start", t + 1.0); });
    const tP = at("who.8", -0.2);
    on(box(m2, "note", "And state forest can hold companies' permits: the public maps can't separate them", LX, 300, 700), tP + 0.4, null, { in: 0.35, y: 8 });
    tag(m2, "", "More fire blames no one. Less fire clears no one", LX, 690, word("who.8", "whose", -0.2), null, { w: 700, cls: "amber" });
    const st = box(m2, "stamp-where", "where fire fell<br><small>not on whose land</small>", LX + 30, 420, 620);
    tl.fromTo(st, { autoAlpha: 0, scale: 1.6, rotation: -10 }, { autoAlpha: 1, scale: 1, rotation: -6, duration: 0.35, ease: "back.out(1.6)" }, word("who.8", "So", -0.1));
    src(t8, t1, "Fire detections 2012–2026: NASA FIRMS · oil palm: Descals et al. 2021 and 2024, CC BY 4.0 · state forest: SIGAP · totals for the whole study");
  }
  {
    const { t0, t1 } = inShort("who.9", { em: ["where", "kind", "Not", "who"], w: 840, accent: "#7FE9FF" });
    // the night map of Kalimantan again, 2026's fire on it, drifting behind the words
    reliefOn(t0, Object.assign({}, NIGHT, KALI, { borders: 0.25, dim: 0.5, shiftX: 0.26, camLon: KALI.camLon + 1.0 }));
    tl.to(RL, { camLon: KALI.camLon - 0.4, camAlt: KALI.camAlt - 0.5, duration: t1 - t0, ease: "sine.inOut" }, t0);
    tl.set(RL.sparks, { pts: SEA.y26.pts, n: SEA.y26.pts.length + 300, fallN: 300, h: 0.4, size: 0.05, color: FIRE, k: 0.6 }, t0 - 0.04);
    panel(t0, t1);
    reliefOff(t1);
  }

  // ═════════════ 6 · didn't they fix this after 2015? (restyled 7 November 2026: no card, no headlines; counts and quiet notes) ═════════════
  {
    // the answer, over the peat on the map; the work: each province's dams and wells as a column of light (totals only); the counters
    const t0 = V.chap("stop").start + 0.3, t1 = at("stop.3", -0.3), t2 = at("stop.2", -0.3);
    reliefOn(t0, Object.assign({}, DUSK, WEST, { borders: 0.4, dim: 0.42 }));
    tl.fromTo(RL, { camLon: WEST.camLon - 1.2, camAlt: WEST.camAlt + 0.8 }, { camLon: WEST.camLon + 1.0, camAlt: WEST.camAlt - 0.4, duration: t1 - t0, ease: "sine.inOut", immediateRender: false }, t0);
    panel(t0, t1);
    tl.set(RL.overlay, { a: "t-peat", b: "t-peat", box: D.peat_box, k: 0.55, wipe: 1, dark: 0.1, rep: 0 }, t0 - 0.05);
    tl.set(RL.sparks, { k: 0, n: 0 }, t0 - 0.05);
    const cols = Object.entries(D.works).map(([code, w]) => { const n = w.wells + w.blocks + w.infill, [lon, lat] = D.centres[code]; return { lon, lat, h: n * 0.00016, w: 0.36, color: 0x7fd8ff, grow: 0, laser: true, zap: 0, n, code, name: w.name }; }).sort((a, b) => b.n - a.n);
    tl.set(RL, { columns: cols }, t2 - 0.04);
    const tW = word("stop.2", "30,084", -0.5);
    cols.forEach((cl, i) => { const t = tW + i * 0.15; tl.to(cl, { grow: 1, duration: 1.2, ease: "power3.out" }, t); zap3(cl, t, 1.2); });
    const nAll = cols.reduce((a, c) => a + c.n, 0), tLab = tW + 1.2;
    place("<small>" + cols[0].name + "</small>" + nf(cols[0].n) + " works<br><b>about " + Math.round((cols[0].n / F("works")) * 100) + "% of them all</b>", cols[0].lon, cols[0].lat, tLab, t1, { alt: cols[0].h, w: 300, dx: -316, cls: "rt" });
    place("<small>" + cols[1].name + "</small>" + nf(cols[1].n) + " works", cols[1].lon, cols[1].lat, tLab + 0.3, t1, { alt: cols[1].h, w: 240, dx: 26, dy: -40 });
    void nAll;
    tl.to(RL.overlay, { k: 0, duration: 0.5 }, t1 - 0.5); reliefOff(t1 + 0.15);
    const m = scene(t0, t2);
    kinPart(m, "stop.1", 0, 6, { x: LX, y: 200, w: 820, size: 76, cls: "quote", em: ["2015"], out: word("stop.1", "Not", -0.3) });
    kinPart(m, "stop.1", 6, 8, { x: LX, y: 200, w: 820, size: 104, cls: "quote", em: ["Not"], out: t2 - 0.1 });
    const m2 = scene(t2, t1);
    on(box(m2, "qkick", "Rules tightened", LX, 170, 900), t2 + 0.1, word("stop.2", "2015", -0.1), { in: 0.35, y: 8 });
    // what the rules stopped, acted out: each appears as it is named, and is struck through
    { const gi = layer(t2, word("stop.2", "2015", -0.1)), Y = 236, tC = word("stop.2", "clearing", -0.3), tD = word("stop.2", "drains", -0.3), tB = word("stop.2", "burning", -0.3), tP = word("stop.2", "permits", -0.3);
      const icon = (x, t, label, draw0) => { const o = svgEl("g", {}, gi), q = svgEl("g", { transform: "translate(" + x + " " + Y + ") scale(1.2)" }, o); draw0(q);
        T(o, x + 84, Y + 180, label, "lbl2 ink", "middle"); on(o, t, null, { y: 12, in: 0.35 });
        const st = svgEl("path", { d: "M-6 8L146 118", class: "strike" }, q); V.draw(st, t + 0.5, 0.3, "power2.out"); return q; };
      // clearing: trees on the peat, one felled
      icon(LX, tC, "Clearing peat", (q) => { svgEl("rect", { x: 0, y: 84, width: 140, height: 30, rx: 5, fill: "url(#p-peat)" }, q); svgEl("rect", { x: 0, y: 78, width: 140, height: 9, rx: 3, fill: "#3E6A3A" }, q);
        svgEl("rect", { x: 31, y: 44, width: 8, height: 36, fill: "#5A3B22" }, q); svgEl("circle", { cx: 35, cy: 36, r: 21, fill: "#4C8A46" }, q);
        const tr = svgEl("g", {}, q); svgEl("rect", { x: 92, y: 44, width: 8, height: 36, fill: "#5A3B22" }, tr); svgEl("circle", { cx: 96, cy: 36, r: 21, fill: "#4C8A46" }, tr);
        V.origin(tr, "96 80"); tl.to(tr, { rotation: 76, duration: 0.45, ease: "power2.in" }, tC + 0.35); });
      // draining: peat cut by a canal, its water dropping
      icon(LX + 220, tD, "Draining peat", (q) => { svgEl("rect", { x: 0, y: 34, width: 140, height: 80, rx: 6, fill: "url(#p-peat)" }, q); svgEl("rect", { x: 0, y: 28, width: 140, height: 9, rx: 3, fill: "#3E6A3A" }, q);
        svgEl("path", { d: "M50 28H90L80 96H60Z", fill: "#140D07" }, q);
        const wv = svgEl("rect", { x: 60, y: 50, width: 20, height: 46, fill: "#3FA8D8", opacity: 0.9 }, q); tl.fromTo(wv, { attr: { y: 50, height: 46 } }, { attr: { y: 82, height: 14 }, duration: 1.1, ease: "power2.inOut" }, tD + 0.3);
        svgEl("path", { d: "M112 50V84M103 75L112 86L121 75", fill: "none", stroke: "#7FD4F0", "stroke-width": 3.5, "stroke-linecap": "round", "stroke-linejoin": "round" }, q); });
      // burning: a fire on the peat, flickering
      icon(LX + 440, tB, "Burning peat", (q) => { svgEl("rect", { x: 8, y: 94, width: 124, height: 20, rx: 5, fill: "url(#p-peat)" }, q);
        const fl = svgEl("g", {}, q); svgEl("path", { d: "M70 8C88 34 106 46 102 72C100 92 86 100 70 100C54 100 40 92 38 72C36 56 48 46 54 30C59 44 65 46 70 8Z", fill: "url(#a-ember)", filter: "url(#f-glow)" }, fl);
        svgEl("path", { d: "M70 46C78 60 86 68 84 80C82 92 76 98 70 98C64 98 58 92 56 80C55 72 60 66 63 58C66 66 68 64 70 46Z", fill: "#FFF1C8", opacity: 0.85 }, fl);
        V.origin(fl, "70 100"); [0, 1, 2, 3].forEach((i) => tl.to(fl, { scaleY: i % 2 ? 1 : 1.08, scaleX: i % 2 ? 1 : 0.96, duration: 0.45, ease: "sine.inOut" }, tB + 0.35 + i * 0.45)); });
      // new permits: a permit with its stamp
      icon(LX + 660, tP, "New permits", (q) => { svgEl("path", { d: "M26 6H94L116 28V116H26Z", fill: "#E9E3D3" }, q); svgEl("path", { d: "M94 6V28H116Z", fill: "#C9BFA6" }, q);
        [40, 54, 68].forEach((y) => svgEl("line", { x1: 38, x2: 104, y1: y, y2: y, stroke: "#9A927F", "stroke-width": 3, "stroke-linecap": "round" }, q));
        svgEl("circle", { cx: 84, cy: 90, r: 26, fill: "none", stroke: "#C8483A", "stroke-width": 4 }, q); T(q, 84, 96, "NEW", "stamp-t", "middle"); }); }
    { const c0 = counter1(m2, "cy", "0", "works built to rewet peat, 2015 to 2024", LX, 236); on(c0, word("stop.2", "30,084", -0.5), null, { in: 0.3, y: 10 }); roll(c0.querySelector(".cnt-n"), F("works"), word("stop.2", "30,084", -0.5), 1.0, nf); }
    const BY = D.built3; on(box(m2, "note", "Most in " + BY.from + " to " + BY.to + ": about " + BY.per_day + " a day", LX, 372, 600), word("stop.2", "30,084", 0.4), null, { in: 0.35, y: 8 });
    [["wells", "deep wells", "17,488"], ["blocks", "canal blocks", "12,412"]].forEach(([k, lb, w], i) => { const c = counter1(m2, "cy", "0", lb, LX, 470 + i * 150); on(c, word("stop.2", w, -0.6), null, { in: 0.3, y: 10 }); roll(c.querySelector(".cnt-n"), F(k), word("stop.2", w, -0.5), 1.0, nf); });
    src(t0, t1, "Works: the peat agency's records (PRIMS; BRGM, now BPGMN), totals by province · peat: PEATGRIDS, CC BY 4.0 · PP 71/2014; PP 57/2016; Inpres 5/2019");
  }
  {
    // what the works are, in 3D: drained peat; on "dam" a canal block of boards rises in the canal, and on "holds" the water climbs behind
    // it, the top wet again; on "deep" a well is drilled and its pump sprays on "wet"; then the whole block, for the villages
    const t0 = at("stop.3", -0.3), t1 = at("stop.4", -0.3), tDm = word("stop.3", "dam", -0.3), tH = word("stop.3", "holds", -0.2), tDp = word("stop.3", "deep", -0.3),
      tWt = word("stop.3", "wet", -0.3), tV = word("stop.3", "1,055", -0.5), m = scene(t0, t1);
    burnRnd(408);
    const P = peatU({ canal: 1, table: 0.8, drop: 1.6, dry: 0.7, wet: 0.8 }, t0, t1 + 0.1), top = PEAT0.h;
    panel(t0, t1);
    shot(t0, t1, { tx: 1.5, ty: 2.1, tz: 0.4, dist: 16.5, az: 16, el: 15, shiftX: 0.22, shiftY: 0.02 }, { fin: 0.6, fout: 0.45 });
    tl.to(P, { dam: 1, duration: 0.9, ease: "back.out(1.3)" }, tDm);
    tl.to(P, { drop: 0.15, table: 0.3, dry: 0.15, duration: 2.2, ease: "power2.inOut" }, tH);
    move(tH + 1.0, Math.max(0.8, tDp - tH - 0.8), { tx: -1.5, ty: 2.4, tz: 0, dist: 16, az: -18, el: 15 });
    tl.to(P, { well: 1, duration: 1.0, ease: "power2.out" }, tDp);
    tl.to(P, { spray: 1, duration: 0.5 }, tWt);
    tl.to(P, { table: 0.1, dry: 0, duration: 1.6 }, tWt + 0.3);
    move(tV - 0.4, Math.max(1, t1 - tV), { tx: 0.3, ty: 2.3, dist: 21.5, az: -10, el: 19 });
    spot("A canal block<em>a small dam that holds water in a drainage canal</em>", PEAT0.cx + 0.62, top + 0.12, 1.9, tDm + 0.6, tDp - 0.3, { w: 380 });
    spot("A deep well<em>brings water up to wet the peat and fight fires</em>", PEAT0.wx + 0.25, top + 0.55, 2.2, tDp + 0.9, t1 - 0.2, { w: 380 });
    on(counter1(m, "", nf(F("villages")), "villages joined a peat-care programme, to plan their land and watch for fire", LX, 420), word("stop.3", "1,055", -0.5), null, { in: 0.3, y: 10 });
    on(box(m, "note", F("villages_papua") + " of them in Papua, outside this study", LX, 570, 640), word("stop.3", "1,055", 0.6), null, { in: 0.35, y: 8 });
    src(t0, t1, "Illustration · villages: the peat agency's records (PRIMS), total and by province");
  }
  {
    // the fair test, in 3D: two blocks of the same peat, 2015's and 2026's; on "dry" the water drops and the top dries in both, to the
    // same depth; on "deep" a dashed line marks that depth on both
    const t0 = at("stop.4", -0.3), t1 = at("stop.5", -0.3), tDy = word("stop.4", "dry", -0.3), tDp = word("stop.4", "deep", -0.3);
    const blk = { w: 4.2, d: 3.2, h: 3, cx: 0, cw: 0.01, n: 7, wet: 0.5, lawD: 1.0 };
    const PA = peatU(Object.assign({ x: -2.55, seed: 7 }, blk), t0, t1 + 0.1), PB = peatU(Object.assign({ x: 2.55, seed: 9 }, blk), t0, t1 + 0.1);
    shot(t0, t1, { tx: 0, ty: 2.6, tz: 0, dist: 26, az: -12, el: 14, shiftX: 0.19, shiftY: 0.02 }, { fin: 0.6, fout: 0.4 });
    move(t0, t1 - t0, { az: -3, dist: 25 });
    [PA, PB].forEach((P) => { tl.to(P, { table: 1.2, drop: 1.2, dry: 1, wet: 1, duration: 1.5, ease: "power2.inOut" }, tDy); tl.to(P, { law: 1, duration: 0.5 }, tDp); });
    lab("2015", -2.55, 6.3, 0, t0 + 0.4, t1 - 0.05, "lab34", { w: 160, dy: -40 });
    lab("2026", 2.55, 6.3, 0, t0 + 0.6, t1 - 0.05, "lab34 hot", { w: 160, dy: -40 });
    lab("The same depth, dried", -2.55 - 2.15, 3 - 1.0, 1.62, tDp + 0.3, t1 - 0.05, "side-r reflab", { w: 320, dx: -332, dy: -22 });
    kinPart(scene(t0, t1, "cut"), "stop.4", 0, 5, { x: LX, y: 150, w: 760, size: 72, cls: "quote", em: ["difference"], out: word("stop.4", "The", -0.2) });
  }
  {
    // the fair test: two columns of ground, dried to the same depth; 2015's embers, then 2026's, about half
    const t0 = at("stop.4", -0.3), t1 = at("stop.6", -0.3), t5 = at("stop.5", -0.3), tB2 = word("stop.5", "But", -0.25), tTw = word("stop.5", "twice", -0.25), tTo = word("stop.5", "totals", -0.25), g = layer(t5, t1, "push"), m = scene(t0, t1, "push"), per = pc(F("pr2")), tot = Math.round((F("pr2_det26") / F("pr2_det15")) * 100), XA = 1010, XB = 1420, W = 300, base = 800, H = 180, dH = 96, tD = t5 + 0.1, tM = word("stop.4", "level", -0.2), tDry = t5 + 0.15;
    [XA, XB].forEach((x, i) => { on(block(g, x, base - H, W, H, "peat", { depth: 16 }), tD + i * 0.15, null, { y: 16, in: 0.4 });
      const dry = svgEl("rect", { x, y: base - H, width: W, height: dH, fill: "#B08A52" }, g); V.origin(dry, x + " " + (base - H)); tl.fromTo(dry, { scaleY: 0 }, { scaleY: 1, duration: 0.5, ease: "power2.out" }, tDry);
      T(g, x + W / 2, base - H + dH / 2 + 8, "dried this deep", "small-c", "middle").style.setProperty("fill", "#1F1408"); say(g, x + W / 2, base - 26, i ? "2026" : "2015", "heap-lab", "middle", tD + i * 0.15); });
    on(box(m, "qkick", "The fair test: squares with peat, on equally dry days", LX, 140, 1500), word("stop.4", "The", -0.2), tB2, { in: 0.35, y: 8 });
    on(box(m, "note", "The dryness mark: " + F("dc_mark") + " or more on the Drought Code, a weather-based score of how deep the drying has reached. The same mark in 2015 and 2026; not measured in the peat", LX, 192, 760), tM, t5, { in: 0.35, y: 8 });
    hundredEmbers(g, XA + 15, 300, 30, 100, "pale", word("stop.5", "2015", -0.4));
    hundredEmbers(g, XB + 15, 300, 30, per, "", word("stop.5", "52", -0.5), 0.02);
    say(g, XA + W / 2, emberTop(300, 30, 100) - 26, "2015: 100", "heap-lab", "middle", word("stop.5", "2015", 0.2)); say(g, XB + W / 2, emberTop(300, 30, per) - 26, "2026: about " + per, "heap-lab hot", "middle", word("stop.5", "52", -0.2), tTo);
    say(g, (XA + XB + W) / 2, 222, "per square with peat, per day that dry", "heap-sub", "middle", word("stop.5", "each", -0.2), tTo); say(g, (XA + XB + W) / 2, 222, "in total, those squares, 1 August to 16 October", "heap-sub", "middle", tTo + 0.1);
    on(counter1(m, "", "about " + per + "%", "of 2015's fire detections: 2026, past the same dryness mark, for each square with peat, each day", LX, 400), word("stop.5", "52", -0.1), tB2, { in: 0.3, y: 10 });
    on(box(m, "note", ONEYEAR, LX, 560, 720), word("stop.5", "detections", 0.3), tB2, { in: 0.35, y: 8 });
    // but that dry nearly twice as often: the squares-times-days, to scale; and the 2026 embers fill up to its total
    on(box(m, "qkick", "But: peat was that dry nearly twice as often in 2026", LX, 410, 900), tB2 + 0.05, null, { in: 0.35, y: 8 });
    { const KD = 560 / F("pr2_cd26"), xB0 = LX + 86, yA = 496, yB = 566; say(g, LX, yA + 34, "2015", "heap-lab", "start", tB2 + 0.2); say(g, LX, yB + 34, "2026", "heap-lab hot", "start", tTw);
      hb(g, xB0, yA, KD * F("pr2_cd15"), 44, "land", tB2 + 0.2, 0.7, { sparks: 2 }); hb(g, xB0, yB, KD * F("pr2_cd26"), 44, "fire", tTw, 0.8, { sparks: 2 });
      say(g, xB0 + KD * F("pr2_cd15") + 22, yA + 32, nf(F("pr2_cd15")), "land-num", "start", tB2 + 0.8); say(g, xB0 + KD * F("pr2_cd26") - 12, yB + 32, nf(F("pr2_cd26")), "land-num ink-d", "end", tTw + 0.7);
      say(g, LX, yB + 86, "each one: a square with peat, on a day that dry, 1 August to 16 October", "heap-sub", "start", tB2 + 0.5); }
    hundredEmbers(g, XB + 15, 300, 30, tot, "", tTo, 0.02, per);
    say(g, XB + W / 2, emberTop(300, 30, tot) - 26, "2026: about " + tot, "heap-lab hot", "middle", tTo + 0.7);
    on(counter1(m, "c15", "about level", "in those squares, on those days: " + nf(F("pr2_det15")) + " and " + nf(F("pr2_det26")), LX, 668), word("stop.5", "level", -0.4), null, { in: 0.3, y: 10 });
    on(box(m, "note", "Over each whole record so far: " + nf(F("pr1_det15")) + " and " + nf(F("pr1_det26")) + " fire detections", LX, 796, 860), word("stop.5", "level", 0.2), null, { in: 0.35, y: 8 });
    src(t0, t1, "The study's own count: fire from NASA FIRMS; dryness from Copernicus (ERA5), CC BY 4.0 · embers: one for each fire detection in every hundred");
  }
  {
    // the islands: Sumatra's drop larger than Kalimantan's; West Kalimantan's range spans 2015's level
    const t0 = at("stop.6", -0.3), t1 = at("stop.7", -0.3), g = layer(t0, t1, "push"), m = scene(t0, t1, "push"), x0 = 860, K = 430, y0 = 220;
    const rows = [["Southern Sumatra's peat: about " + pc(D.islands.sumatra[0]) + "%", D.islands.sumatra, word("stop.6", "Sumatra's", -0.2)], ["Kalimantan's peat: about " + pc(D.islands.kalimantan[0]) + "%", D.islands.kalimantan, word("stop.6", "Kalimantan's", -0.2)], ["West Kalimantan's peat: no clear drop", D.islands.wkal, word("stop.6", "West", -0.2)]];
    say(g, x0 + K, y0 - 66, "2015's level: 100", "therm-reflab", "middle", t0 + 0.4);
    rows.forEach(([name, [v, lo, hi], t], i) => { const y = y0 + i * 170, flat = i === 2;
      say(g, x0, y - 12, name, "heap-lab" + (flat ? "" : " hot"), "start", t);
      hb(g, x0, y + 8, K * v, 44, flat ? "land" : "fire", t + 0.05, 0.8, { sparks: 2 });
      { const ci = svgEl("path", { d: "M" + (x0 + K * lo) + " " + (y + 30) + "H" + (x0 + K * hi) + "M" + (x0 + K * lo) + " " + (y + 18) + "V" + (y + 42) + "M" + (x0 + K * hi) + " " + (y + 18) + "V" + (y + 42), class: "ci" }, g); on(ci, t + 0.8, null, { in: 0.3 }); }
      const ref = svgEl("line", { x1: x0 + K, x2: x0 + K, y1: y - 4, y2: y + 66, class: "dashline" }, g); on(ref, t0 + 0.3 + i * 0.1, null, { in: 0.3 }); });
    V.drift(g, t0, t1, x0 + K, 420);
    on(box(m, "note", "Fire detections in squares with peat, 2026, as a percentage of 2015's, past the same dryness mark. <em>The thin lines: how far each figure could plausibly be off (the 95% range). West Kalimantan's line runs past 2015's level on both sides.</em>", LX, 300, 620), t0 + 0.8, null, { in: 0.35, y: 8 });
    src(t0, t1, "The study's own count: fire from NASA FIRMS; dryness from Copernicus (ERA5), CC BY 4.0");
  }
  {
    // did the rewetting do it? near the works, more fire in 2019, drawn to the measured ratio; the reason left open
    const t0 = at("stop.7", -0.3), t1 = at("stop.8", -0.3), g = layer(t0, t1, "push"), m = scene(t0, t1, "push"), base = 730, x0 = 1000, hC = 190, hN = hC * F("pr3"), tP = word("stop.7", "Places", -0.2), tS = word("stop.7", "similar", -0.2);
    svgEl("line", { x1: x0 - 40, x2: x0 + 700, y1: base, y2: base, class: "ax" }, g);
    vb(g, x0, base, 240, hN, "fire", tP, 0.9); vb(g, x0 + 400, base, 240, hC, "land", tS, 0.9);
    { const cx = x0 + 120, yL = base - hC * F("pr3_lo"), yH = base - hC * D.pr3_hi, ci = svgEl("path", { d: "M" + cx + " " + yL + "V" + yH + "M" + (cx - 14) + " " + yL + "H" + (cx + 14) + "M" + (cx - 14) + " " + yH + "H" + (cx + 14), class: "ci" }, g); on(ci, tP + 0.9, null, { in: 0.3 }); }
    say(g, x0 + 120, base + 42, "near dams and wells", "pin-lab", "middle", tP + 0.3); say(g, x0 + 520, base + 42, "similar drained peat", "pin-lab", "middle", tS + 0.3);
    const tM = word("stop.7", "They", -0.2);
    say(g, x0 + 128, base - hC * D.pr3_hi - 34, "more fire", "gap-lab hot", "middle", tM);
    say(g, x0 + 320, base + 88, "2019's fire per square kilometre; the thin line: how far it could be off", "heap-sub", "middle", tP + 0.6);
    V.drift(g, t0, t1, x0 + 320, base - 100);
    kinPart(m, "stop.7", 0, 6, { x: LX, y: 170, w: 760, size: 72, cls: "quote", em: ["do"], out: tP + 1.2 });
    on(box(m, "qkick", "Did the fires stay away from them? Not clearly, in this comparison", LX, 296, 760), tP + 0.2, null, { in: 0.35, y: 8 });
    on(box(m, "note", "More fire near the works in 2019, for reasons this comparison cannot separate. <em>It does not show the works cause fire: matching can't rule out differences it didn't measure.</em>", LX, 410, 680), word("stop.7", "reasons", -0.2), null, { in: 0.35, y: 8 });
    const q = T(g, x0 + 520, 320, "?", "dial-q", "middle"); on(q, t0 + 0.5, null, { in: 0.35 });
    src(t0, t1, "The study's own count · works: PRIMS · canals: Dadap et al. 2021 (CC BY 3.0) · fire: NASA FIRMS");
  }
  {
    // the other comparisons
    const t0 = at("stop.8", -0.3), t1 = at("stop.9", -0.3), m = scene(t0, t1, "push");
    const g = layer(t0, t1, "push"), base = 620, Kk = 2.8, tA = word("stop.8", "Another", -0.2), tN = word("stop.8", "no", -0.2), tV = word("stop.8", "villages", -0.2), keep = 100 - F("salmayenti_pct");
    const pair = (x, title, sub0, t, a, b, hollow) => { tag(m, "", title, x, 258, t, null, { w: 500 }); [[a, 0], [b, 1]].forEach(([v, i]) => { const h = v * Kk, X = x + i * 170; if (hollow) on(block(g, X, base - h, 140, h, "track hollow", { depth: depthOf(140) }), t + 0.1, null, { in: 0.4 }); else vb(g, X, base, 140, h, i ? "land" : "fire", t + 0.1 + i * 0.25, 0.7); }); return sub0; };
    pair(LX, "Another study of the same works, 2019", "", tA, keep, 100);
    say(g, LX + 70, base + 38, "near them", "small-c", "middle", tA + 0.3); say(g, LX + 240, base + 38, "matched peat", "small-c", "middle", tA + 0.5);
    say(g, LX, base + 86, F("salmayenti_pct") + "% fewer hotspots near them", "heap-lab hot", "start", word("stop.8", "22", -0.2));
    pair(LX + 590, "The same study, 2023", "", tN, 100, 100, true);
    say(g, LX + 660, base + 38, "near them", "small-c", "middle", tN + 0.2); say(g, LX + 830, base + 38, "matched peat", "small-c", "middle", tN + 0.3);
    say(g, LX + 590, base + 86, "No clear effect", "heap-lab", "start", tN + 0.2);
    pair(LX + 1180, "Peat-care villages, drought seasons", "", tV, 100, 100, true);
    say(g, LX + 1250, base + 38, "joined", "small-c", "middle", tV + 0.2); say(g, LX + 1420, base + 38, "similar", "small-c", "middle", tV + 0.3);
    say(g, LX + 1180, base + 86, "No clear drop", "heap-lab", "start", tV + 0.2);
    V.drift(g, t0, t1, 960, 500);
    on(box(m, "note", "Hollow bars: no clear difference. <em>For 2019, this study and the comparison before it disagree.</em>", LX, 760, 1000), tV + 0.8, null, { in: 0.35, y: 8 });
    // the villages, drought season by drought season, each as the voice goes on (data/checks/PR-5.json)
    [["2019: no clear change", "did", 1], ["2023 alone: about " + Math.round((1 - F("pr5_r23")) * 100) + "% fewer", "fewer", 2], ["2026: no clear change", "similar", 1]].forEach(([txt, w, nth], i) =>
      say(g, LX + 1180, 744 + i * 32, txt, "small-c" + (i === 1 ? " hotc" : ""), "start", word("stop.8", w, -0.2, nth)));
    src(t0, t1, "Salmayenti et al. 2026 · the study's own comparison");
  }
  {
    // the works' condition: 24 tiles; the agency that built them
    const t0 = at("stop.9", -0.3), t1 = at("stop.10", -0.3), g = layer(t0, t1, "push"), m = scene(t0, t1, "push"), Cn = D.condition, tot = Cn.good + Cn.lightly_damaged + Cn.heavily_damaged, nG = Math.round((24 * Cn.good) / tot), nH = Math.round((24 * Cn.heavily_damaged) / tot), nL = 24 - nG - nH;
    for (let i = 0; i < 24; i++) { const cls = i < nG ? "good" : i < nG + nL ? "light" : "heavy", x = 1000 + (i % 8) * 98, y = 180 + Math.floor(i / 8) * 98, r = svgEl("rect", { x, y, width: 86, height: 86, rx: 12, class: "tile " + cls }, g); tl.fromTo(r, { autoAlpha: 0, scale: 0.4, transformOrigin: (x + 43) + "px " + (y + 43) + "px" }, { autoAlpha: 1, scale: 1, duration: 0.3 }, t0 + 0.2 + i * 0.03); }
    say(g, 1000, 510, "in good repair", "tile-lab good", "start", word("stop.9", String(Math.round(100 * Cn.good / tot)), -0.2)); say(g, 1290, 510, "lightly damaged", "tile-lab light", "start", word("stop.9", String(Math.round(100 * Cn.good / tot)), 0.4)); say(g, 1590, 510, "badly damaged", "tile-lab heavy", "start", word("stop.9", String(Math.round(100 * Cn.heavily_damaged / tot)), -0.2));
    V.drift(g, t0, t1, 1380, 420);
    on(counter1(m, "cy", Math.round(100 * Cn.good / tot) + "%", "of the works whose condition was recorded: in good repair", LX, 180), word("stop.9", String(Math.round(100 * Cn.good / tot)), -0.3), null, { in: 0.3, y: 10 });
    on(counter1(m, "bad", Math.round(100 * Cn.heavily_damaged / tot) + "%", "badly damaged", LX, 340), word("stop.9", String(Math.round(100 * Cn.heavily_damaged / tot)), -0.2), null, { in: 0.3, y: 10 });
    on(box(m, "note", "These records count the works and their condition, not how wet the peat stayed", LX, 490, 700), word("stop.9", String(Math.round(100 * Cn.heavily_damaged / tot)), 0.6), null, { in: 0.35, y: 8 });
    const tA = word("stop.9", "agency", -0.3), bar = svgEl("line", { x1: 1000, x2: 1770, y1: 660, y2: 660, class: "tline" }, g); on(bar, tA, null, { in: 0.3 });
    [[1160, String(F("brgm_end")), "The agency that built them ended its term", word("stop.9", String(F("brgm_end")), -0.4)], [1520, F("bpgmn_d").slice(0, 4), "A new peat and mangrove agency gets its head", word("stop.9", "new", -0.2)]].forEach(([x, y, txt, t], i) => { on(svgEl("circle", { cx: x, cy: 660, r: 8, class: "wpin-dot" }, g), t, null, { in: 0.3 }); say(g, x, 640, y, "wpin-d", "middle", t); const b = box(m, "pic-tag small-tag", txt, x - 150, 684, 300); b.style.textAlign = "center"; on(b, t + 0.1, null, { y: 8 }); void i; });
    src(t0, t1, "The peat agency's records (PRIMS): works whose condition was recorded · DPR research centre; detikNews");
  }
  {
    const { t0, t1, m } = inShort("stop.10", { em: ["52", "open", "question."], w: 860 });
    // the two blocks of the opening again, dried to the same depth and burning, 2026's at about half; the question pinned over them
    panel(t0, t1);
    const blk = { w: 4.2, d: 3.2, h: 3, cx: 0, cw: 0.01, n: 7, wet: 1, lawD: 1.0, table: 1.2, drop: 1.2, dry: 1, on: 0 };
    const PA = peatU(Object.assign({ x: -2.55, seed: 7 }, blk), t0, t1 + 0.1), PB = peatU(Object.assign({ x: 2.55, seed: 9 }, blk), t0, t1 + 0.1);
    tl.to(PA, { on: 1, duration: 0.9, ease: "power2.out" }, t0 + 0.2); tl.to(PB, { on: 1, duration: 0.9, ease: "power2.out" }, t0 + 0.35);
    tl.to(PA, { fire: 1, fx0: -1.6, fx: 1.4, smoke: 1, duration: 1.6, ease: "power2.out" }, t0 + 1.0);
    tl.to(PB, { fire: F("pr2"), fx0: -1.6, fx: -1.6 + 3.0 * F("pr2"), smoke: F("pr2"), duration: 1.6, ease: "power2.out" }, t0 + 1.15);
    shot(t0, t1, { tx: 0, ty: 2.6, tz: 0, dist: 24, az: -14, el: 14, shiftX: 0.2, shiftY: 0.02 }, { fin: 0.6, fout: 0.45 });
    move(t0, t1 - t0, { az: -4, dist: 23 });
    lab("2015", -2.55, 6.3, 0, t0 + 0.9, t1 - 0.05, "lab34", { w: 160, dy: -40 });
    lab("2026: about " + pc(F("pr2")) + "%", 2.55, 6.3, 0, word("stop.10", "52", -0.2), t1 - 0.05, "lab34 hot", { w: 300, dy: -40 });
    lab("?", 2.55, 4.4, 0.4, word("stop.10", "What", -0.1), t1 - 0.05, "qmark", { w: 120, dx: -60, dy: -70 });
    on(box(m, "note", ONEYEAR, LX, 700, 860), word("stop.10", "52", 0.4), null, { in: 0.35, y: 8 });
  }

  // ═════════════ 7 · after the fire (restyled 7 November 2026: no card, no headlines; counts and quiet notes) ═════════════
  {
    // burned peat, in 3D: black ground and charred stumps; on "Slowly" low green comes back, slowly; on "fire" it burns again, smoke rising
    const t0 = V.chap("after").start + 0.3, t1 = at("after.2", -0.3), tS = word("after.1", "Slowly", -0.3), tF = word("after.1", "fire", -0.2), m = scene(t0, t1, "cut");
    burnRnd(82);
    const P = peatU({ burn: 1, trees: 0, table: 0.55, dry: 0.5, wet: 0.35, fx0: 0.4, fx: 0.4 }, t0, t1 + 0.1);
    shot(t0, t1, { tx: 0.4, ty: 2.1, tz: 0, dist: 23, az: -30, el: 24, shiftX: 0.21, shiftY: 0.03 }, { fin: 0.7, fout: 0.45 });
    move(t0, tF - t0, { az: -15, el: 19, dist: 21.5 });
    tl.to(P, { regrow: 0.65, duration: tF - tS - 0.2, ease: "sine.inOut" }, tS);
    tl.to(P, { fire: 0.9, fx: 1.8, smoke: 0.85, duration: 1.4, ease: "power2.out" }, tF);
    tl.to(P, { regrow: 0.25, duration: 1.6 }, tF + 0.6);
    move(tF, t1 - tF, { az: -6, el: 14, dist: 20 });
    spot("Burned peat", -3.9, 3.05, 1.4, t0 + 0.9, tS + 1.2, { w: 260 });
    spot("Green coming back", 2.6, 3.4, 1.0, tS + 1.4, tF - 0.1, { w: 300, cls: "greenspot" });
    spot("Burning again", 0.6, 2.55, 2.22, tF + 0.8, t1 - 0.1, { w: 280, cls: "hotspot" });
    panel(t0, t1);
    kinPart(m, "after.1", 0, 5, { x: LX, y: 200, w: 800, size: 80, cls: "quote", em: ["recover"], out: tS });
    kinPart(m, "after.1", 5, 19, { x: LX, y: 200, w: 800, size: 60, cls: "quote", em: ["Slowly", "returning"], out: t1 - 0.05 });
    on(box(m, "note", "The same places here: squares about 28 km across", LX, 700, 780), word("after.1", "same", -0.2), null, { in: 0.35, y: 8 });
    src(t0, t1, "Illustration");
  }
  {
    // the land as a grid of squares, the real ones; the 143 that burned most in 2015 and 2019 light up; a hundred of 2026's fire detections fall
    const t0 = at("after.2", -0.3), t1 = at("after.4", -0.3), t3 = at("after.3", -0.3), g = layer(t0, t1, "push"), m = scene(t0, t1, "push"), SQ = D.squares, Sc = 40, X0 = 850, Y0 = 118, px = (lon) => X0 + (lon - 95) * Sc, py = (lat) => Y0 + (6.5 - lat) * Sc, sz = 0.25 * Sc - 1, tG = t0 + 0.3, tL = word("after.2", "143", -0.3), tO = word("after.2", String(Math.round(100 * F("repeat_cells") / F("land_cells"))), -0.3);
    const land = svgEl("g", {}, g); SQ.land.forEach(([lat, lon]) => svgEl("rect", { x: px(lon - 0.125), y: py(lat + 0.125), width: sz, height: sz, class: "square" }, land));
    tl.fromTo(land, { autoAlpha: 0 }, { autoAlpha: 1, duration: 0.7 }, tG);
    SQ.top.forEach(([lat, lon], i) => { const r = svgEl("rect", { x: px(lon - 0.125), y: py(lat + 0.125), width: sz, height: sz, class: "square lit" }, g); on(r, tL + (i / SQ.top.length) * 1.4, null, { in: 0.25 }); });
    V.drift(g, t0, t1, 1330, 470);
    on(box(m, "qkick", "The land as a grid of squares, each about 28 km across", LX, 160, 700), tG, null, { in: 0.35, y: 8 });
    on(counter1(m, "", nf(F("repeat_cells")), "squares burned most in 2015 and 2019", LX, 260), tL, t3, { in: 0.3, y: 10 });
    on(box(m, "note", "About " + Math.round(100 * F("repeat_cells") / F("land_cells")) + "% of the squares", LX, 400, 660), tO, t3, { in: 0.35, y: 8 });
    // the hundred sparks, each at a place 2026 burned, as many inside the lit squares as the record has
    const tD = word("after.3", "59", -0.6), tE = word("after.3", "squares", 0.2), cI = T(g, LX, 640, "0", "big-c hot"), cO = T(g, LX + 470, 640, "0", "big-c soft");
    on(cI, t3 + 0.2, null, { in: 0.3 }); on(cO, t3 + 0.2, null, { in: 0.3 });
    say(g, LX, 680, "percent inside the lit squares", "small-c", "start", t3 + 0.3); say(g, LX + 470, 680, "percent outside them", "small-c", "start", t3 + 0.3);
    let nI = 0, nO = 0;
    SQ.hundred.forEach(([lat, lon, inn], i) => { const t = tD + (i / 100) * (tE - tD), x = px(lon) + (rnd() - 0.5) * 6, y = py(lat) + (rnd() - 0.5) * 6, c = svgEl("circle", { cx: x.toFixed(1), cy: y.toFixed(1), r: 5, class: "sparkdot hot" }, g);
      tl.fromTo(c, { autoAlpha: 0, y: -60 }, { autoAlpha: 1, y: 0, duration: 0.3, ease: "power2.in" }, t);
      if (inn) { nI++; tl.set(cI, { textContent: String(nI) }, t + 0.3); } else { nO++; tl.set(cO, { textContent: String(nO) }, t + 0.3); } });
    on(counter1(m, "", pc(F("repeat_share")) + "%", "of 2026's fire detections landed back in those same squares", LX, 260), word("after.3", "squares", -0.3), null, { in: 0.3, y: 10 });
    src(t0, t1, "The study's squares, a quarter of a degree each · NASA FIRMS, VIIRS on Suomi NPP · each spark: a place 2026 burned, in proportion to its fire detections");
  }
  {
    // the wood: the old forest; one fire; regrowth year by year, a counter under it and a marker running along a sixty-year ruler; then
    // 10 to 15 percent of the old wood, and the ruler run out to sixty years and more (FI-6). The study's own recovery checks, set aside,
    // in a small line (FI-5)
    const t0 = at("after.4", -0.3), t1 = at("after.5", -0.3), g = layer(t0, t1, "push"), m = scene(t0, t1, "push"), base = 560, Hh = 410;
    const tF = word("after.4", "fire", -0.3), tS = word("after.4", "one", -0.3), tO = word("after.4", "only", -0.2), t10 = word("after.4", "10", -0.3), tR = word("after.4", "recovery", -0.2), t60 = word("after.4", "60", -0.3);
    vb(g, 1020, base, 170, Hh, "peat", t0 + 0.3, 0.9); say(g, 1105, base + 40, "the old forest", "pin-lab", "middle", t0 + 0.4);
    // one fire, where the forest stood: a flare, and burned ground left
    const fl = svgEl("ellipse", { cx: 1415, cy: base - 40, rx: 96, ry: 70, fill: "url(#p-glow)" }, g); V.origin(fl, "1415 " + base);
    tl.fromTo(fl, { autoAlpha: 0, scale: 0.3 }, { autoAlpha: 1, scale: 1.15, duration: 0.45, ease: "power2.out" }, tF); tl.to(fl, { autoAlpha: 0, duration: 0.7 }, tF + 0.7);
    on(svgEl("rect", { x: 1330, y: base - 6, width: 170, height: 6, rx: 2, fill: "#2A221C" }, g), tF + 0.4, null, { in: 0.4 });
    // regrowth, year by year
    const hLo = Hh * F("woody_lo") / 100, reg = block(g, 1330, base - hLo, 170, hLo, "good", { depth: depthOf(170) }); V.origin(reg, "1330 " + base);
    tl.fromTo(reg, { scaleY: 0 }, { scaleY: 1, duration: tO - tS, ease: "none" }, tS);
    const yc = say(g, 1415, base + 40, "year 1", "pin-lab", "middle", tS);
    for (let k = 2; k <= 9; k++) tl.set(yc, { textContent: "year " + k }, tS + ((tO - tS) * (k - 1)) / 8);
    tl.set(yc, { textContent: "9 years after one fire" }, t10);
    const rg = block(g, 1330, base - Hh * F("woody_hi") / 100, 170, Hh * (F("woody_hi") - F("woody_lo")) / 100, "range", { depth: depthOf(170) }); on(rg, t10 + 0.6, null, { in: 0.3 });
    say(g, 1415, base - Hh * F("woody_hi") / 100 - 34, F("woody_lo") + " to " + F("woody_hi") + "%", "mid amber", "middle", t10 + 0.5);
    // the ruler of years: drawn at the start; the marker runs from the fire to nine years with the counter; then out to sixty and more
    const x0 = 960, W = 810, y = 700, XR = (v) => x0 + (v / F("woody_years")) * W, ln = svgEl("line", { x1: x0, x2: x0 + W, y1: y, y2: y, class: "tline" }, g); draw(ln, t0 + 0.5, 0.9, "power1.inOut");
    [0, 10, 20, 30, 40, 50, 60].forEach((v) => { const x = XR(v), tick = svgEl("line", { x1: x, x2: x, y1: y - 10, y2: y + 10, class: "tline" }, g); on(tick, t0 + 0.5 + (v / 60) * 0.8, null, { in: 0.2 }); on(T(g, x, y + 38, String(v), "yr-lab", "middle"), t0 + 0.5 + (v / 60) * 0.8, null, { in: 0.2 }); });
    say(g, x0, y + 82, "years after a fire", "small-c", "start", t0 + 0.9);
    const mk = svgEl("circle", { cx: XR(0), cy: y, r: 9, class: "wpin-dot" }, g); on(mk, tS - 0.3, null, { in: 0.3 });
    tl.fromTo(mk, { attr: { cx: XR(0) } }, { attr: { cx: XR(9) }, duration: tO - tS, ease: "none", immediateRender: false }, tS);
    say(g, XR(9), y - 26, "9 years", "wpin-d", "middle", tO);
    const run = svgEl("rect", { x: XR(9), y: y - 7, width: XR(F("woody_years")) - XR(9), height: 14, rx: 7, class: "runout" }, g); V.origin(run, XR(9) + " " + y);
    tl.fromTo(run, { scaleX: 0 }, { scaleX: 1, duration: 1.0, ease: "power2.out" }, t60);
    say(g, x0 + W, y - 26, "at least " + F("woody_years") + " years", "gap-lab", "end", t60 + 0.3);
    V.drift(g, t0, t1, 1360, 520);
    on(counter1(m, "good", F("woody_lo") + " to " + F("woody_hi") + "%", "of its original wood, nine years after a single fire", LX, 180), t10, null, { in: 0.3, y: 10 });
    on(counter1(m, "", F("woody_years") + " years or more", "to recover: one thesis's estimate, by extrapolation", LX, 350), tR, null, { in: 0.3, y: 10 });
    on(box(m, "note", "<em>and centuries after repeated fire</em>", LX, 548, 700), word("after.4", "centuries", -0.2), null, { in: 0.35, y: 8 });
    on(box(m, "note", "The study's own recovery checks were set aside", LX, 640, 700), tS, null, { in: 0.35, y: 8 });
    src(t0, t1, "Illustration · Hoscilo 2009, peat-swamp forest after fire");
  }
  {
    // it burns again: 100 tiles of the land that burned; each burns once and cools, in a wave, on "the land that burned"; then 28 flare
    // again, one by one, on "more than once"
    const t0 = at("after.5", -0.3), t6 = at("after.6", -0.3), g = layer(t0, t6, "push"), m = scene(t0, t6, "push"), n2 = pc(F("reburn_share")), tW = word("after.5", "land", -0.2, 2), tM = word("after.5", "more", -0.4);
    for (let i = 0; i < 100; i++) { const c = i % 10, r = Math.floor(i / 10), x = 1000 + c * 80, y = 140 + r * 66, again = i >= 100 - n2, tw = tW + (r + c) * 0.1;
      on(svgEl("rect", { x, y, width: 68, height: 54, rx: 8, class: "tile plain" }, g), t0 + 0.2 + i * 0.008, null, { in: 0.2 });
      on(svgEl("rect", { x, y, width: 68, height: 54, rx: 8, class: "tile burned" }, g), tw + 0.3, null, { in: 0.5 });
      on(svgEl("rect", { x, y, width: 68, height: 54, rx: 8, class: "tile again" }, g), tw, tw + 0.9, { in: 0.25, out: 0.55 });
      if (again) { const f = svgEl("rect", { x, y, width: 68, height: 54, rx: 8, class: "tile again" }, g); on(f, tM + (i - (100 - n2)) * 0.05, null, { in: 0.25 }); } }
    V.drift(g, t0, t6, 1400, 470);
    on(counter1(m, "", "about " + n2 + "%", "of the land that burned in Indonesia, 2019 to 2024, burned more than once", LX, 250), word("after.5", "28", -0.3), null, { in: 0.3, y: 10 });
    on(box(m, "note", "Another study, of peat from 2001 to 2018, found burned land burns about as often as other land", LX, 420, 720), word("after.5", "once", 0.4), null, { in: 0.35, y: 8 });
    src(t0, t6, "Gaveau, Descals and Salim 2026, burned area 2019 to 2024 from Sentinel-2, CC BY 4.0 · Vetrita and Cochrane 2020 · one tile: a hundredth of it");
  }
  {
    const { t0, t1 } = inShort("after.6", { em: ["same", "places,", "decades."], w: 820 });
    const g = layer(t0, t1, "cut"), SQ = D.squares, Sc = 28, X0 = 1110, Y0 = 280, px = (lon) => X0 + (lon - 95) * Sc, py = (lat) => Y0 + (6.5 - lat) * Sc, sz = 0.25 * Sc - 0.6, land = svgEl("g", {}, g);
    SQ.land.forEach(([lat, lon]) => svgEl("rect", { x: px(lon - 0.125), y: py(lat + 0.125), width: sz, height: sz, class: "square" }, land)); on(land, t0 + 0.3, null, { in: 0.5 });
    const lit = svgEl("g", {}, g); SQ.top.forEach(([lat, lon]) => svgEl("rect", { x: px(lon - 0.125), y: py(lat + 0.125), width: sz, height: sz, class: "square lit" }, lit)); on(lit, t0 + 0.8, null, { in: 0.5 });
    say(g, 1110, 690, "The same places: squares about 28 km across", "small-c", "start", t0 + 0.9);
    V.drift(g, t0, t1, 1450, 480);
  }

  // ═════════════ 8 · so, can the haze be stopped? (restyled 7 November 2026: no card; the questions come back over the Earth) ═════════════
  {
    // the questions come back, over the Earth, each with its plain answer and the reason
    const t0 = V.chap("close").start + 0.3, t1 = at("close.6", -0.3), m = scene(t0, t1);
    tl.set(SP, { rot: 0, lookR: 0, chase: 0, shiftX: 0.42, shiftY: 0, fov: 30, sunLat: 2, clouds: 0.7 }, t0);
    tl.fromTo(SP, { on: 0 }, { on: 1, duration: 1.0, ease: "sine.out", immediateRender: false }, t0);
    tl.fromTo(SP, { camLon: 126, camLat: -2, camDist: 3.5, sunLon: 118, cloudShift: 0 }, { camLon: 132, camLat: 0, camDist: 3.3, sunLon: 124, cloudShift: 0.02, duration: t1 - t0, ease: "sine.inOut", immediateRender: false }, t0);
    // the season's fire detections, glowing on the islands (1 August to 16 October 2026), fading in under the questions
    tl.set(SP.drape, { tex: "t-fires", k: 0, gain: 1.6 }, t0 - 0.02);
    tl.to(SP.drape, { k: 1, duration: 1.6, ease: "sine.inOut" }, t0 + 0.6);
    tl.set(SP.drape, { k: 0 }, t1 + 0.05);
    label3d("space", "<small>Fire detections</small>1 August to 16 October 2026", { lon: 100.5, lat: -1.5, alt: 30, dx: -338, dy: -18 }, t0 + 1.4, at("close.2", -0.4), { cls: "place rt", w: 320 });
    scrim(t0, t1);
    tl.to(SP, { on: 0, duration: 0.7, ease: "sine.in" }, t1 - 0.7);
    const rows = [
      { q: "So, can the fires be stopped?", a: "Not so far.", cls: "hot", tq: at("close.1", -0.2), ta: word("close.1", "Not", -0.2) },
      { q: "Why is the air smoky again?", a: "A strong El Niño dried the peat", cls: "hot", tq: at("close.2", -0.2), ta: word("close.2", "strong", -0.3), tw: word("close.2", "and", -0.2), why: "And peat holds " + pc(F("peat_det_lo")) + " to " + pc(F("peat_det_hi")) + "% of the fire detections" },
      { q: "Didn't they fix this after 2015?", a: "Not fixed.", cls: "bad", tq: at("close.3", -0.2), ta: word("close.3", "Not", -0.2), tw: word("close.3", "2026", -0.2), why: "2026 had the most fire detections since then" },
      { q: "Can't anyone see it coming?", a: "The dry year, yes.", cls: "good", tq: at("close.4", -0.2), ta: word("close.4", "dry", -0.28), tw: word("close.4", "Which", -0.2), why: "Which week a province's fires will take off: not yet" },
      { q: "Who is burning?", a: "Satellites cannot say.", cls: "soft", tq: at("close.5", -0.2), ta: word("close.5", "Satellites", -0.2), tw: word("close.5", "They", -0.2), why: "They show where, not who" },
    ];
    const Y5 = [92, 208, 352, 496, 640], made = [];
    rows.forEach((r, i) => { const y = Y5[i], a = box(m, "ask-q small", LENS("#9fdbe8") + "<span>" + curly(r.q) + "</span>", LX, y), b = box(m, "ask-a small " + r.cls, r.a, LX, y + 52, i ? 1000 : 420);
      on(a, r.tq, null, { y: 8, in: 0.3 }); on(b, r.ta, null, { y: 10, in: 0.35 }); const set = [a, b];
      if (i === 0) { gsap.set(b, { scale: 2.4, transformOrigin: "0% 0%" }); tl.to(b, { scale: 1, duration: 0.55, ease: "power2.inOut" }, at("close.2", -0.55)); }
      if (r.why) { const c = box(m, "ask-why", r.why, LX, y + 108, 1000); on(c, r.tw, null, { y: 8, in: 0.35 }); set.push(c); }
      made.push(set); if (i) tl.to(made[i - 1], { autoAlpha: 0.55, duration: 0.3 }, r.tq); });
    tl.to(made.flat(), { autoAlpha: 1, duration: 0.4 }, end("close.5", 0.15));
    src(t0, t1, "NASA FIRMS (VIIRS on Suomi NPP); NOAA CPC; the study's own tests · Earth: NASA Blue Marble", { x: LX, anchor: "start", y: 806 });
  }
  {
    // the hopeful fact, as the voice now says it: the land that holds peat (its 471 squares, lit on the study's map); how often it was
    // past the dryness mark, 2015's bar copied twice onto 2026's row ("nearly twice as often"); the fire detections there, nearly level
    // ("about the same number"); then one year against one year, 2015 and 2026 lit among the fifteen seasons; what made the
    // difference: still open. Counts: data/checks/PR-2.json, "all peat", through make_figures.py
    const t0 = at("close.6", -0.3), t1 = at("close.7", -0.3), g = layer(t0, t1), m = scene(t0, t1);
    const tL = word("close.6", "land", -0.3), tHo = word("close.6", "holds", -0.2), tPa = word("close.6", "passed", -0.25), tNe = word("close.6", "nearly", -0.2),
      tTw = word("close.6", "twice", -0.1), tAn = word("close.6", "and", -0.15), tSa = word("close.6", "same", -0.2), tY = word("close.6", "year", -0.46),
      tAg = word("close.6", "against", -0.2), tWh = word("close.6", "what", -0.2);
    V.drift(g, t0, t1, 960, 420);
    kinPart(m, "close.6", 0, 3, { x: LX, y: 110, w: 760, size: 64, cls: "quote", em: ["hopeful"], out: tY - 0.2 });
    // the land that holds peat: the study's squares of land, those with any peat in them lit
    tag(m, "The land that holds peat", F("peat_cells") + " of the study's " + nf(F("land_cells")) + " squares<em>Each about 28 km across, with some peat in it</em>", LX, 236, tL, tY + 0.1, { w: 700 });
    const SQ = D.squares, Sc = 21, MX = LX, MY = 392, sq = (lat, lon) => [MX + (lon - 95.25) * Sc, MY + (5.5 - lat) * Sc], sz = 0.25 * Sc - 0.8, gm = svgEl("g", {}, g);
    const land = svgEl("g", {}, gm); SQ.land.forEach(([la, lo]) => { const [x, y] = sq(la, lo); svgEl("rect", { x: x.toFixed(1), y: y.toFixed(1), width: sz, height: sz, class: "square" }, land); });
    const pt = svgEl("g", {}, gm); SQ.peat.forEach(([la, lo]) => { const [x, y] = sq(la, lo); svgEl("rect", { x: x.toFixed(1), y: y.toFixed(1), width: sz, height: sz, class: "square peat" }, pt); });
    on(land, tL, null, { in: 0.5 }); on(pt, tHo, null, { in: 0.6 });
    say(g, MX, MY + 352, "Lit: the squares with peat", "small-c", "start", tHo + 0.2, tY);
    tl.to(gm, { autoAlpha: 0, duration: 0.4, ease: "power1.in" }, tY - 0.4);
    // how often past the dryness mark: square-days, to scale; 2015's bar copied twice onto 2026's row
    const XB = 990, BW = 600, KA = BW / F("pr2_cd26"), wA = KA * F("pr2_cd15"), yA = 252, yB = 320, BH = 46;
    tag(m, "Past the dryness mark", "Square-days, 1 August to 16 October<em>One for each square with peat, on each day that dry</em>", 900, 108, tPa, null, { w: 900, cls: "amber" });
    say(g, 900, yA + 34, "2015", "heap-lab", "start", tPa + 0.05); say(g, 900, yB + 34, "2026", "heap-lab hot", "start", tNe);
    hb(g, XB, yA, wA, BH, "land", tPa + 0.1, 0.8, { sparks: 2 }); hb(g, XB, yB, BW, BH, "fire", tNe, 0.9, { sparks: 2 });
    say(g, XB + wA + 24, yA + 34, nf(F("pr2_cd15")), "heap-lab", "start", tPa + 0.7); say(g, XB + 2 * wA + 22, yB + 34, nf(F("pr2_cd26")), "heap-lab hot", "start", tNe + 0.8);
    [0, 1].forEach((i) => { const r = svgEl("rect", { x: XB + i * wA, y: yB - 5, width: wA, height: BH + 10, rx: 6, class: "dbl" }, g);
      tl.fromTo(r, { autoAlpha: 0, y: yA - yB }, { autoAlpha: 1, y: 0, duration: 0.45, ease: "power2.out" }, tTw + i * 0.35); });
    say(g, XB + wA / 2, yB + BH + 34, "2015's", "therm-reflab", "middle", tTw + 0.2); say(g, XB + 1.5 * wA, yB + BH + 34, "2015's again", "therm-reflab", "middle", tTw + 0.55);
    say(g, XB, yB + BH + 82, "nearly twice as often", "gap-lab hot", "start", tTw + 0.7);
    // the fire detections on those squares, on those days: about the same
    const KB = BW / F("pr2_det15"), yC = 576, yD = 644;
    tag(m, "Fire detections", "On those squares, on those days", 900, 484, tAn, null, { w: 900, cls: "amber" });
    say(g, 900, yC + 34, "2015", "heap-lab", "start", tAn + 0.05); say(g, 900, yD + 34, "2026", "heap-lab hot", "start", tSa);
    hb(g, XB, yC, BW, BH, "land", tAn + 0.1, 0.8, { sparks: 2 }); hb(g, XB, yD, KB * F("pr2_det26"), BH, "fire", tSa, 0.8, { sparks: 2 });
    say(g, XB + BW + 24, yC + 34, nf(F("pr2_det15")), "heap-lab", "start", tAn + 0.7); say(g, XB + BW + 24, yD + 34, nf(F("pr2_det26")), "heap-lab hot", "start", tSa + 0.7);
    const lv = svgEl("line", { x1: XB + BW, x2: XB + BW, y1: yC - 12, y2: yD + BH + 12, class: "dashline" }, g); on(lv, tSa + 0.6, null, { in: 0.3 });
    say(g, XB, yD + BH + 52, "about the same number", "gap-lab hot", "start", tSa + 0.8);
    // one year against one year: the fifteen seasons, 2015 and 2026 lit, an arc between them
    tag(m, "", "One year against one year", LX, 252, tY + 0.15, null, { w: 700, cls: "amber" });
    const YS = Object.keys(SEA.years), TW = 38, TS = 45, TY = 470, tx = (i) => LX + i * TS;
    YS.forEach((yr, i) => { const hot = yr === "2015" || yr === "2026", c = svgEl("rect", { x: tx(i), y: TY, width: TW, height: 40, rx: 6, class: "daycell" }, g);
      on(c, tY + 0.1 + i * 0.03, null, { in: 0.25 });
      on(T(g, tx(i) + TW / 2, TY + 70, "’" + yr.slice(2), "yr-lab" + (hot ? " hot" : ""), "middle"), tY + 0.1 + i * 0.03, null, { in: 0.25 });
      if (hot) { const h = svgEl("rect", { x: tx(i) - 3, y: TY - 3, width: TW + 6, height: 46, rx: 8, class: yr === "2015" ? "wk15" : "wk26" }, g); on(h, tY + 0.6, null, { in: 0.3 }); } });
    { const i5 = YS.indexOf("2015"), i6 = YS.indexOf("2026"), xa = tx(i5) + TW / 2, xb = tx(i6) + TW / 2, arc = svgEl("path", { d: "M" + xa + " " + (TY - 10) + "C" + xa + " " + (TY - 92) + " " + xb + " " + (TY - 92) + " " + xb + " " + (TY - 10), class: "gap-line" }, g);
      draw(arc, tAg, 0.7, "power1.inOut"); say(g, (xa + xb) / 2, TY - 82, "against", "therm-reflab", "middle", tAg + 0.3); }
    // what made the difference: still open
    tag(m, "", "What made the difference is still open", LX, 600, tWh, null, { w: 560, cls: "amber" });
    const q = T(g, 760, 700, "?", "dial-q", "middle"); on(q, tWh + 0.3, null, { in: 0.35 });
    src(t0, t1, "The study's own count: fire from NASA FIRMS; dryness from Copernicus (ERA5), CC BY 4.0 · peat: PEATGRIDS, version 1.0 (Widyastuti et al. 2024), CC BY 4.0");
  }
  {
    // what the record can miss
    const t0 = at("close.7", -0.3), t1 = at("close.8", -0.3), g = layer(t0, t1, "push"), m = scene(t0, t1, "cut");
    { const kb = box(m, "kbwrap photowrap", "", 0, 0, 1920); kb.style.height = "1080px"; const im = el("img", "bleed", kb); im.src = "assets/nasa-smoke.jpg"; im.style.width = "100%"; im.style.height = "100%";
      tl.fromTo(kb, { scale: 1.12, x: 60, y: 10 }, { scale: 1.22, x: -40, y: -10, duration: t1 - t0 + 0.4, ease: "none" }, t0);
      tl.fromTo(kb, { autoAlpha: 0 }, { autoAlpha: 1, duration: 0.6, ease: "sine.out" }, t0);
      const vg = box(m, "vig photoveil", "", 0, 0, 1920); vg.style.height = "1080px"; vg.style.background = "linear-gradient(90deg, rgba(5,7,11,0.9) 0%, rgba(5,7,11,0.78) 48%, rgba(5,7,11,0.2) 80%), linear-gradient(0deg, rgba(5,7,11,0.7) 0%, rgba(5,7,11,0) 30%)"; }
    kinPart(m, "close.7", 0, 5, { x: LX, y: 140, w: 960, size: 66, cls: "quote", em: ["miss"] });
    const lim = [["Small fires", "small"], ["Fires under thick cloud, smoke or underground. So read every count, and the difference too, as what the satellites saw", "cloud"], ["The 2026 season: counted to " + longDate(F("as_of")), "season"], ["Papua: not in this study", "Papua"], ["The air itself: this study counts fire, not the smoke people breathe", "Papua"]];
    lim.forEach(([txt, w], i) => on(box(m, "limit", "<i>✕</i>" + txt, LX, 262 + [0, 78, 200, 278, 356][i], 960), word("close.7", w, -0.2) + (i === 4 ? 0.9 : 0), null, { y: 12 }));
    on(box(m, "pcredit photocredit", "Smoke over Borneo, 1 September 2026 · NASA Earth Observatory image by Lauren Dauphin", LX, 868, 1500), t0 + 0.4, null, { in: 0.35 });
    src(t0, t1, "NASA, September 2026 · the study's limits");
  }
  {
    // on the website: your province's seasons (Central Kalimantan as the example) and its rewetting; then each other tool as it is
    // named: one day of the next-day fire-risk map wiping in over the islands, and the fires of the day it was for; then air parcels
    // running back from Singapore on its smokiest traced day, and the seven cities whose smoke the site traces (FI-6)
    const t0 = at("close.8", -0.3), t1 = at("close.9", -0.4), tRp = word("close.8", "Replay", -0.2), tPs = word("close.8", "past", -0.2), tAn = word("close.8", "and", -0.2, 2),
      tTr = word("close.8", "trace", -0.2), tSv = word("close.8", "seven", -0.2), RK = D.risk, TR = D.trace;
    reliefOn(t0, Object.assign({}, DUSK, WEST, { borders: 0.5, dim: 0.42 }));
    tl.set(RL.overlay, { a: "t-none", b: "t-risk", box: RK.box, k: 0, wipe: 0, dark: 0.45, rep: 0 }, t0 - 0.05); tl.set(RL.sparks, { pts: RK.pts, k: 0, n: 0, fallN: 500, h: 0.6, size: 0.26, color: 0xff7a2e }, t0 - 0.05);   // (a point's size is in screen pixels x 300 / depth: at this height 0.26 is about 3 px)
    tl.set(HP, { fill: { "62": lin(255, 150, 80, 0.7) }, k: 0, key: "ck" }, t0 - 0.05);
    tl.to(HP, { k: 1, duration: 0.8 }, at("close.8", 0.6)); tl.to(HP, { k: 0, duration: 0.6 }, tRp);
    // the camera draws back so both islands sit to the right of the panel
    tl.to(RL, { camAlt: 19.5, camLat: -24.5, shiftX: 0.25, duration: 1.6, ease: "sine.inOut" }, tRp - 0.1);
    // the risk map: worked out on the day, for the next day; then that next day's fire detections fall onto it
    // (the map's light added at a third of its strength: its palest squares stay pink, not white, and the fires show on them)
    tl.to(RL.overlay, { k: 0.34, duration: 0.4 }, tRp + 0.2); tl.to(RL.overlay, { wipe: 1, duration: 2.2, ease: "power1.inOut" }, tRp + 0.3);
    tl.to(RL.overlay, { k: 0.15, duration: 0.6 }, tPs - 0.15);                // (the map dims as the fires fall, so they show on it)
    tl.set(RL.sparks, { k: 1 }, tPs - 0.05); tl.to(RL.sparks, { n: RK.pts.length + 500, duration: 1.1, ease: "none" }, tPs);
    tl.to(RL.overlay, { k: 0, duration: 0.5 }, tAn - 0.35); tl.to(RL.sparks, { k: 0, duration: 0.45 }, tAn - 0.35);
    // the smoke traced back: Singapore's air, parcel by parcel, 72 hours back along the winds
    tl.set(RL.sparks, { pts: TR.pts, n: 0, fallN: TR.parcels * TR.per_step, h: 0.05, size: 0.2, color: 0xbff4ff, k: 1 }, tTr - 0.05);
    tl.to(RL.sparks, { n: TR.pts.length + TR.parcels * TR.per_step, duration: 2.3, ease: "none" }, tTr + 0.1);
    const mk = D.cities.map(([k, lon, lat]) => ({ lon, lat, on: 0, h: 0.9, size: 1, pulse: 0 }));
    tl.set(RL, { markers: mk }, t0 - 0.04);
    mk.forEach((x, i) => { if (D.cities[i][0] === TR.city) { tl.to(x, { on: 1, duration: 0.5 }, tTr); tl.fromTo(x, { pulse: 0 }, { pulse: 1, duration: 1.2, ease: "sine.inOut", immediateRender: false }, tTr + 0.3); }
      else tl.to(x, { on: 1, duration: 0.5 }, tSv + i * 0.12); });
    place(TR.city, TR.lon, TR.lat, tTr + 0.3, t1 - 0.1, { w: 220 });
    tl.to(RL, { on: 0, duration: 0.8, ease: "sine.in" }, t1 + 0.2);
    svgEl("rect", { x: LX - 40, y: 110, width: 900, height: 730, rx: 24, fill: "url(#pp-panel)" }, layer(t0 + 0.1, t1));
    const m = scene(t0, t1), g = layer(at("close.8", 0.4), t1), K = D.ck, ys = Object.keys(K.seasons), mx = Math.max(...Object.values(K.seasons));
    on(box(m, "prov-card", "<small>Your province, on " + D.url.written + "</small><b>" + K.name + "</b>", LX, 150, 720), at("close.8", 0.2), null, { y: 12 });
    ys.forEach((y, i) => { const h = (K.seasons[y] / mx) * 220, x = LX + 10 + i * 46, r = vb(g, x, 560, 32, h, y === "2015" || y === "2026" ? "fire" : "land", word("close.8", "seasons", -0.3) + i * 0.04, 0.6); void r; if (i % 2 === 0) T(g, x + 16, 590, "’" + y.slice(2), "yr-lab", "middle"); });
    say(g, LX + 10, 290, "fire detections, 1 August to 16 October, each year", "heap-sub", "start", word("close.8", "seasons", -0.3));
    const w = K.works;
    on(box(m, "pnote", "<b>" + nf(w.wells) + "</b> deep wells · <b>" + nf(w.blocks) + "</b> canal blocks", LX, 616, 720), word("close.8", "rewetting", -0.3), null, { y: 10 });
    const said = (iso) => longDate(iso);
    on(box(m, "pnote", "<b>Replay</b> a next-day fire-risk map of past seasons <em class='pn-em'>(a chance of fire in each square, not a warning). Here: worked out on " + said(RK.day) + ", for the next day; the dots are that day's fires</em>", LX, 670, 800), tRp, tAn + 0.1, { y: 10 });
    on(box(m, "pnote", "<b>Trace</b> where the smoke over <b>" + F("cities") + " cities</b> came from: " + D.cities.map((c) => c[0]).join(", ") + ". <em class='pn-em'>Here: " + TR.city + ", " + said(TR.day) + ", its air followed " + TR.hours + " hours back</em>", LX, 670, 800), tAn + 0.15, null, { y: 10 });
    src(t0, t1, "Fire detections: NASA FIRMS · works: the peat agency's records (PRIMS), totals · fire-risk map and smoke tracing: the study's own, the tracing along ERA5 winds (Copernicus, CC BY 4.0)");
  }
  {
    V.nosub("close.9");
    V.endCard(at("close.9", -0.4), { asof: false, credits: D.credits });
    on(box(V.$("#end"), "asof-end", ASOF, 116, 730, 1700), at("close.9", 1.6), null, { y: 8 });
  }

  V.finish();
})();
