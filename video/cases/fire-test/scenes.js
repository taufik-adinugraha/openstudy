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
  V.openers(OPEN);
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
  const place = (html, lon, lat, t0, t1, o) => { o = o || {}; const w = o.w || 300; return label3d("relief", html, { lon, lat, alt: o.alt == null ? 0.1 : o.alt, dx: o.dx == null ? 18 : o.dx, dy: o.dy == null ? -18 : o.dy }, t0, t1, { cls: "place side", w }); };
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

  // (style test: the opening chapter's scenes are left out; the test starts at 'How bad was 2026?')

  // ═════════════ style test: how bad was 2026? ═════════════
  // One world instead of slides. No subtitles on the picture and no headline strip: the voice carries the words. NASA's
  // photograph of the smoke opens it, the question set big as it is said. The camera goes through the photograph to the
  // satellite's pass, then down to one relief map that carries the rest: the counts stand on the map, 2015 and 2026 stand in
  // the Java Sea as two columns, a date ribbon along the bottom carries the season's days. The camera never stops.
  const RIB = { x0: LX, x1: RX, y: 836, days: 92 }, DX = (RIB.x1 - RIB.x0) / RIB.days;        // 1 August to 31 October
  const dOf = (iso) => { const [yy, mm, dd] = iso.split("-").map(Number); return Math.round((Date.UTC(yy, mm - 1, dd) - Date.UTC(yy, 7, 1)) / 86400000); };
  const TA = at("season.1", -2.6), T2 = at("season.2", -0.3), TM = word("season.2", "marks", -0.2), TEND = S.total;
  const PCT = Math.round((100 * F("y2026")) / F("y2015"));                                       // as the voice works it out
  const CRED = (t0, t1, text) => src(t0, t1, text, { x: LX, anchor: "start", y: 914 });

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
    on(box(m, "pcredit photocredit", "NASA's satellite pictures, one a day, " + dayMonth(G.days[0]) + " to " + longDate(G.days[n - 1]) + " (VIIRS on Suomi NPP; no picture on " + (ND - n) + " of the " + ND + " days) · NASA Worldview", LX, 896, 1500), TA + 0.3, T2 + 0.4, { in: 0.35 });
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
    lab("The traditional weekly index<em>early October 2026, as NOAA's table stood on " + longDate(F("nino_read_d")) + "</em>", X1, 0, 1.3, tS + 0.3, t1 - 0.05, "lab34", { w: 420, dy: 22 });
    lab("+" + F("nino_wk_v").toFixed(1) + " °C", X1, F("nino_wk_v") * K, 0, tS + 1.7, t1 - 0.05, "amberword", { w: 240, dy: -96 });
    lab("its 2015 high", X1 - 1.5, F("nino_prev_v") * K, 0, word("season.7", "2015", -0.2), t1 - 0.05, "side-r reflab", { w: 300, dx: -312, dy: -22 });
    lab("NOAA's official index<em>July to September 2026; it allows for the whole tropical ocean's warming</em>", X2, 0, 1.3, tN, t1 - 0.05, "lab34", { w: 440, dy: 22 });
    lab("+" + F("roni_2026").toFixed(2) + " °C", X2 - 0.85, F("roni_2026") * K, 0, tJ + 1.0, t1 - 0.05, "side-r cyword", { w: 240, dx: -284, dy: 8 });
    lab("1997: +" + F("roni_1997").toFixed(2) + " °C", X2 + 1.5, F("roni_1997") * K, 0, tBh + 0.2, t1 - 0.05, "side reflab", { w: 300, dx: 12, dy: -22 });
    src(tS, t1, "NOAA Climate Prediction Center: weekly Niño 3.4 and the relative Oceanic Niño Index", { x: LX, anchor: "start", y: 1006 });   // (below the columns' names)
  }

  // ── in short: the season again as its two columns in the Java Sea, the line set big over the moving map ──
  {
    const t0 = at("season.8", -0.3), tEnd = S.total;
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

  V.finish();
})();
