/* How clean is your electric car, really? The pictures, cued to the narration: every scene starts and ends on a line (V.at,
 * V.end) or a spoken word (V.word), so the screen follows the voice; every figure comes from figures.json (V.F).
 * Deterministic only: no clock, no Math.random, no callbacks while seeking. Pictures stay between y 100 and 820; the left
 * margin is x 110. On-screen source lines say where each figure comes from.
 */
(function () {
  const V = window.V, S = V.S, tl = V.tl, D = V.D, $ = V.$;
  const { at, end, word, F, nf, dec, scene, layer, box, T, svgEl, el, on, off, win, fade, pop, grow, draw, headline, hero, callout, label, image, kinetic, addU, label3d, laserBar, COL, rgba, mix, gmod } = V;
  const LX = 110, RX = 1810, END = (c) => V.chap(c).end;
  const D3 = V.d3(), U = D3.studio, SP = D3.space, ST = D3.sat;
  const key = (s) => s.toLowerCase().replace(/[^a-z0-9.%]/g, "");
  // is this word in this line (a line may lose a sentence when the narration is trimmed: its picture goes with it)
  const has = (id, w) => !!V.L[id] && V.L[id].words.some((x) => key(x[0]).startsWith(key(w)));
  const rp = (n) => nf(n);
  const before = (id, w, n, plus) => { const ws = V.L[id].words, i = ws.findIndex((x) => key(x[0]).startsWith(key(w))); return ws[Math.max(0, i - n)][1] + (plus || 0); };
  const round = (x, d) => Number(x).toFixed(d || 0);
  const r1 = (x) => Number(x).toFixed(1);

  // ── grounds and openers ──
  V.atmosphere({
    hook: { base: ["#02040B", "#060E20"], a: "#13305E", b: "#0A1A36", motes: "star" },
    cable: { base: ["#0A0D14", "#141015"], a: "#3A2A12", b: "#0E1E3A", motes: "spark" },
    twins: { base: ["#050B18", "#0A1430"], a: "#123A66", b: "#0B1E40", motes: "streak" },
    heat: { base: ["#140806", "#1B0C0A"], a: "#5A1F10", b: "#2B1210", motes: "ember" },
    plant: { base: ["#0B0C10", "#14141A"], a: "#2A2A33", b: "#3A2410", motes: "haze" },
    cleaner: { base: ["#04110E", "#071A16"], a: "#0E4A3A", b: "#0A2A2E", motes: "dust" },
    bill: { base: ["#0A0F1E", "#101528"], a: "#223A78", b: "#3A2A5A", motes: "spark" },
    house: { base: ["#0B0E1C", "#121228"], a: "#2B2F66", b: "#1A2A55", motes: "dust" },
    roof: { base: ["#071226", "#0C1C34"], a: "#1E5A88", b: "#6A4A14", motes: "ray" },
    battery: { base: ["#07141A", "#0A1C22"], a: "#0F4A5A", b: "#123A48", motes: "spark" },
    street: { base: ["#0B0F14", "#10161C"], a: "#27455A", b: "#3A3A44", motes: "haze" },
    close: { base: ["#030A12", "#06141E"], a: "#0E4A5A", b: "#1A3A66", motes: "star" },
  });
  const OPEN = { cable: "#E0A030", twins: "#35C6E0", heat: "#F26D5B", plant: "#9AA6B6", cleaner: "#5BF0B0", bill: "#7E9BFF", house: "#A79BFF", roof: "#FFD27A", battery: "#35C6E0", street: "#8FB8CC", close: "#4FD8C0" };
  V.openers(OPEN);

  // ── helpers ──
  // where a figure comes from, small, at the bottom right of a picture
  const src = (t0, t1, text, o) => { o = o || {}; const g = gmod(); tl.fromTo(g, { autoAlpha: 0 }, { autoAlpha: 1, duration: 0.35 }, t0); tl.to(g, { autoAlpha: 0, duration: 0.35 }, t1 - 0.35); T(g, o.x == null ? RX : o.x, o.y || 852, text, "credit-svg", o.anchor || "end"); return g; };
  // a studio shot: the camera fitted before it fades in, drifting from cam0 to cam1, out at t1
  const shot = (t0, t1, cam0, cam1, o) => {
    o = o || {};
    const fi = o.fin == null ? 0.7 : o.fin, fo = o.fout == null ? 0.6 : o.fout;
    tl.set(U, Object.assign({ tx: 0, ty: 1, tz: 0, dist: 20, az: 0, el: 16, fov: 30, shiftX: 0, shiftY: 0 }, cam0), t0);
    tl.fromTo(U, { on: 0 }, { on: 1, duration: fi, ease: "sine.out", immediateRender: false }, t0);
    if (cam1) tl.to(U, Object.assign({}, cam1, { duration: t1 - t0, ease: "sine.inOut" }), t0);
    tl.to(U, { on: 0, duration: fo, ease: "sine.in" }, t1 - fo);
  };
  // a label on a point in the studio, centred on it (its html box is w wide)
  const lab = (html, x, y, z, t0, t1, cls, o) => { o = o || {}; const w = o.w || 300;
    return label3d("studio", html, { x, y, z, dx: o.dx == null ? -w / 2 : o.dx, dy: o.dy == null ? -96 : o.dy }, t0, t1, { cls: cls || "", w }); };
  const model = (name, o, t0, t1) => addU(Object.assign({ kind: "model", name, on: 0, drop: 2 }, o), t0, t1);
  const growIn = (it, t, d) => tl.to(it, { on: 1, duration: d || 0.7, ease: "back.out(1.4)" }, t);
  // a cut-out photo of a car: name is brio, wuling, nevera, civic or atto1
  const ASP = { brio: 1000 / 547, wuling: 1000 / 680, nevera: 1000 / 409, civic: 1000 / 451, atto1: 1805 / 1105 };
  const car = (parent, name, x, y, w, t0, t1, o) => { o = o || {};
    const i = image(parent, "assets/media/photo-" + name + "-cut.png", x, y, w, w / ASP[name], "car-pic" + (name === "nevera" ? " bright" : ""));
    on(i, t0, t1, { x: o.from == null ? 70 : o.from, in: o.in || 0.7, ease: "power3.out" }); return i; };
  const logo = (parent, name, x, y, w, h, t0, t1) => { const i = image(parent, "assets/media/logo-" + name + ".svg", x, y, w, h, "logo-pic" + (name === "wuling" ? " mono" : "")); on(i, t0, t1, { y: 8 }); return i; };
  const tag = (parent, kicker, html, x, y, t0, t1, o) => { o = o || {};
    const b = box(parent, "pic-tag " + (o.cls || ""), (kicker ? "<small>" + kicker + "</small>" : "") + html, x, y, o.w); if (o.right) b.style.textAlign = "right"; on(b, t0, t1, { y: 12 }); return b; };
  // the last word of a section: what it comes to, in plain words, said and shown word by word, and left to rest before the next
  // chapter (the owner, 2026-11-05: "before moving to another section ... brief conclusion in plain language")
  const inShort = (id, o) => { o = o || {};
    const ch = V.L[id].chapter, t0 = at(id, -0.3), t1 = END(ch) + 0.1, m = scene(t0, t1, "cut");
    const b = kinetic(m, id, { x: LX, y: o.y == null ? 250 : o.y, w: o.w || 880, size: o.size || 66, em: o.em || [], cls: "short" });
    b.style.setProperty("--accent", o.accent || OPEN[ch]);
    b.children[1].textContent = "short ";                  // "In short:" stands above the sentence as its kicker
    const first = b.children[2]; first.textContent = first.textContent[0].toUpperCase() + first.textContent.slice(1);
    b.insertBefore(document.createElement("br"), b.children[2]);
    return { t0, t1, m };
  };
  // an svg text that comes in at t (and out at t1)
  const say = (g, x, y, text, cls, anchor, t, t1) => { const e = T(g, x, y, text, cls, anchor); on(e, t, t1, { y: 8, in: 0.35 }); return e; };
  // a bar as a solid block, lit from the upper left: the front face is the figure, true to the scale, and the depth runs back and
  // up to the right, so no length changes (the owner, 2026-11-05: "these bars doesnt look 3D")
  const FACE = { cy: ["#8AE6F6", "#35C6E0", "#1A7F99", "#BDF2FB", "#12677D"], gas: ["#FFD998", "#FFB547", "#C47C1C", "#FFE8BF", "#99601A"], steel: ["#C8D3E0", "#8FA0B4", "#566577", "#E2E9F1", "#465465"], bad: ["#FFAB9C", "#F26D5B", "#AD3D2C", "#FFCABF", "#8E3020"] };
  { const defs = $("#fx defs"), fl = svgEl("filter", { id: "f-floor", x: "-5%", y: "-100%", width: "110%", height: "300%" }, defs); svgEl("feGaussianBlur", { stdDeviation: 7 }, fl);
    Object.keys(FACE).forEach((k) => { const lg = svgEl("linearGradient", { id: "face-" + k, x1: 0, x2: 0, y1: 0, y2: 1 }, defs); [0, 1, 2].forEach((i) => svgEl("stop", { offset: i * 50 + "%", "stop-color": FACE[k][i] }, lg)); }); [["gas", "#8A5A18", "#FFD08A", "#7A4C14"], ["cy", "#14708A", "#9BEAF7", "#0E5365"]].forEach(([k, a, b, c]) => { const lg = svgEl("linearGradient", { id: "pipe-" + k, x1: 0, x2: 0, y1: 0, y2: 1 }, defs); [a, b, c].forEach((col, i) => svgEl("stop", { offset: (i === 1 ? 35 : i * 50) + "%", "stop-color": col }, lg)); }); }
  const block = (g, x, y, w, h, cls, o) => { o = o || {};
    const D = o.depth == null ? Math.max(6, Math.min(16, Math.round(h * 0.26))) : o.depth, tone = FACE[cls], b = svgEl("g", { class: "block " + cls }, g);
    if (tone || o.tone) svgEl("rect", { x: x + 4, y: y + h - 3, width: w + D, height: Math.min(22, Math.max(8, h * 0.3)), rx: 4, class: "b-floor", filter: "url(#f-floor)" }, b);
    const top = svgEl("path", { d: "M" + x + " " + y + "L" + (x + D) + " " + (y - D) + "H" + (x + w + D) + "L" + (x + w) + " " + y + "Z", class: "b-top" }, b);
    const side = svgEl("path", { d: "M" + (x + w) + " " + y + "L" + (x + w + D) + " " + (y - D) + "V" + (y + h - D) + "L" + (x + w) + " " + (y + h) + "Z", class: "b-side" }, b);
    const front = svgEl("rect", { x, y, width: w, height: h, class: "b-front" }, b);
    if (tone) { front.setAttribute("fill", "url(#face-" + cls + ")"); top.setAttribute("fill", tone[3]); side.setAttribute("fill", tone[4]); svgEl("rect", { x, y, width: w, height: Math.max(1.5, h * 0.03), class: "b-edge" }, b); }
    if (o.tone) { front.setAttribute("fill", o.tone[0]); top.setAttribute("fill", o.tone[1]); side.setAttribute("fill", o.tone[2]); }
    return b; };
  // a horizontal bar on a shared scale, shot out like a laser (o.plain: it just grows)
  const hb = (g, x0, y, w, h, cls, t, d, o) => { o = o || {}; w = Math.max(2, w); const r = block(g, x0, y, w, h, cls, o);
    if (o.plain) grow(r, x0, y + h / 2, t, d || 0.9); else laserBar(r, x0, y, w, h, t, d || 0.9, { sparks: o.sparks }); return r; };

  // ── the search box of the opening ──
  const curly = (s) => s.replace(/'/g, "’");
  const LENS = (stroke) => '<svg viewBox="0 0 24 24" fill="none" stroke="' + stroke + '" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="11" cy="11" r="7"/><path d="M20 20l-3.5-3.5"/></svg>';
  // one of the viewer's questions comes back in that search bar, and gets a plain answer (the owner, 2026-11-05: yes or no first, then the reason)
  const ask = (parent, q, a, x, y, t, tA, t1, o) => { o = o || {};
    on(box(parent, "ask-q", LENS("#9fdbe8") + "<span>" + curly(q) + "</span>", x, y), t, t1, { y: 10, in: 0.35 });
    on(box(parent, "ask-a " + (o.cls || "good"), a, x, y + 84, o.w || 1100), tA, t1, { y: 14, in: 0.4 }); };
  // what a number means, in daily terms, under a small kicker
  const means = (parent, html, x, y, t, t1, o) => tag(parent, o && o.kicker != null ? o.kicker : "That means", html, x, y, t, t1, Object.assign({ w: 720, cls: "means" }, o));
  // small solid things to count with, lit from the upper left like the blocks
  const TONE = { cy: ["#BDF2FB", "#35C6E0", "#12677D"], gas: ["#FFE8BF", "#FFB547", "#99601A"], coal: ["#858D9C", "#4C5461", "#262B34"], lump: ["#5E6573", "#343A45", "#191D25"], bad: ["#FFCABF", "#F26D5B", "#8E3020"], good: ["#C7F9E3", "#5BF0B0", "#1F8A62"], dim: ["#6E7A8A", "#465162", "#2A3340"] };
  const poly = (p, pts, fill) => svgEl("polygon", { points: pts.map((q) => q[0].toFixed(1) + "," + q[1].toFixed(1)).join(" "), fill }, p);
  const THING = {
    phone(g, x, y, s, c) { const w = s * 0.52, d = s * 0.09;
      poly(g, [[x + w, y], [x + w + d, y - d], [x + w + d, y + s - d], [x + w, y + s]], "#0C1119"); poly(g, [[x, y], [x + d, y - d], [x + w + d, y - d], [x + w, y]], "#3A4656");
      svgEl("rect", { x, y, width: w, height: s, rx: s * 0.07, fill: "#18202C", stroke: "#8C9BB0", "stroke-width": 2 }, g);
      svgEl("rect", { x: x + s * 0.035, y: y + s * 0.09, width: w - s * 0.07, height: s * 0.8, rx: s * 0.015, fill: c[1] }, g);
      svgEl("rect", { x: x + w * 0.37, y: y + s * 0.035, width: w * 0.26, height: s * 0.025, rx: s * 0.012, fill: "#8C9BB0" }, g);
      poly(g, [[x + w * 0.58, y + s * 0.24], [x + w * 0.26, y + s * 0.54], [x + w * 0.46, y + s * 0.54], [x + w * 0.4, y + s * 0.78], [x + w * 0.74, y + s * 0.46], [x + w * 0.54, y + s * 0.46]], "#FFFFFF"); return w + d; },
    can(g, x, y, s, c) { const w = s * 0.66, d = s * 0.15, t = y + s * 0.22;
      poly(g, [[x + w, t], [x + w + d, t - d], [x + w + d, y + s - d], [x + w, y + s]], c[2]); poly(g, [[x, t], [x + d, t - d], [x + w + d, t - d], [x + w, t]], c[0]);
      svgEl("rect", { x, y: t, width: w, height: y + s - t, rx: s * 0.03, fill: c[1] }, g);
      svgEl("path", { d: "M" + (x + w * 0.1) + " " + (t - d * 0.3) + "V" + (t - s * 0.2) + "H" + (x + w * 0.56) + "V" + (t - d * 0.6), fill: "none", stroke: c[0], "stroke-width": s * 0.05, "stroke-linejoin": "round" }, g);
      svgEl("rect", { x: x + w * 0.72, y: t - d - s * 0.07, width: w * 0.26, height: s * 0.09, rx: 2, fill: c[2] }, g);
      svgEl("path", { d: "M" + (x + w * 0.14) + " " + (t + s * 0.1) + "L" + (x + w * 0.86) + " " + (y + s * 0.9) + "M" + (x + w * 0.86) + " " + (t + s * 0.1) + "L" + (x + w * 0.14) + " " + (y + s * 0.9), fill: "none", stroke: c[2], "stroke-width": s * 0.045, opacity: 0.65 }, g); return w + d; },
    lump(g, x, y, s, c, i) { const k = [1, 0.9, 1.06, 0.94][i % 4], f = i % 2 ? -1 : 1, X = (u) => x + s / 2 + f * (u - 0.5) * s * k, Y = (v) => y + s - (1 - v) * s * k;
      poly(g, [[X(0.12), Y(0.42)], [X(0.4), Y(0.08)], [X(0.72), Y(0.16)], [X(0.58), Y(0.5)]], c[0]);
      poly(g, [[X(0.72), Y(0.16)], [X(0.96), Y(0.5)], [X(0.82), Y(0.86)], [X(0.58), Y(0.5)]], c[2]);
      poly(g, [[X(0.12), Y(0.42)], [X(0.58), Y(0.5)], [X(0.82), Y(0.86)], [X(0.3), Y(0.94)], [X(0), Y(0.68)]], c[1]); return s; },
    plate(g, x, y, s, c) { const r = s / 2, cx = x + r, cy = y + s * 0.66;
      svgEl("ellipse", { cx, cy: cy + s * 0.04, rx: r, ry: s * 0.24, fill: "#6F7A89" }, g); svgEl("ellipse", { cx, cy, rx: r, ry: s * 0.24, fill: "#F2F5F8" }, g); svgEl("ellipse", { cx, cy, rx: r * 0.78, ry: s * 0.18, fill: "#D9E0E8" }, g);
      svgEl("path", { d: "M" + (cx - r * 0.56) + " " + cy + "Q" + (cx - r * 0.1) + " " + (cy - s * 0.56) + " " + (cx + r * 0.3) + " " + cy + "Q" + (cx - r * 0.1) + " " + (cy + s * 0.13) + " " + (cx - r * 0.56) + " " + cy + "Z", fill: "#F7EEDA" }, g);
      svgEl("ellipse", { cx: cx + r * 0.46, cy: cy + s * 0.02, rx: r * 0.22, ry: s * 0.075, fill: c[1] }, g); svgEl("ellipse", { cx: cx + r * 0.3, cy: cy - s * 0.09, rx: r * 0.16, ry: s * 0.05, fill: "#4FA85C" }, g); return s; },
  };
  const things = (g, kind, x, y, s, n, a, toneA, toneB, t0, t1, o) => { o = o || {}; const gap = o.gap == null ? s * 0.16 : o.gap, step = o.step || 0.14; let px = x;
    for (let i = 0; i < n; i++) { const gi = svgEl("g", {}, g); px += THING[kind](gi, px, y, s, TONE[i < a ? toneA : toneB], i) + gap; on(gi, t0 + i * step, t1, { y: 10, in: 0.25 }); } };
  const blink = (e, t0, t1) => { for (let t = t0, v = 1; t < t1 - 0.05; t += 0.53, v = 1 - v) tl.set(e, { opacity: v }, t); };
  function searchAsk(parent, ids, o) {
    const k = (o.size || 42) / 42, u = (n) => n * k, tOut = o.out;
    ids.forEach((id) => V.nosub(id));
    const lineOf = (id) => V.L[id], sayIt = (id) => curly(lineOf(id).words.map((w) => w[0]).join(" "));
    const b = box(parent, "sask", "", o.x, o.y, o.w);
    b.style.setProperty("--k", k.toFixed(4));
    el("div", "sask-lab", b, "<i></i><span>" + (o.label || "Four questions") + "</span>");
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

  // the as-of line: when the video was made, the span of its data (a model year and a month, so written out here)
  const ASOF = "Made " + V.month(D.asof.made) + " · data " + D.asof.data_from + " to " + D.asof.data_to;

  // ═════════════ 1 · the question ═════════════
  {
    // the Earth turns until Indonesia comes round; the questions over it
    const tGo = at("hook.5", -0.3);
    tl.set(SP, { rot: 0, lookR: 0, shiftX: 0.21, shiftY: 0, fov: 30, sunLat: 6, clouds: 0.8, chase: 0 }, 0);
    tl.fromTo(SP, { on: 0 }, { on: 1, duration: 1.0, ease: "power1.out" }, 0);
    tl.fromTo(SP, { camLon: 184, camLat: 15, camDist: 4.5, sunLon: 234, cloudShift: 0 }, { camLon: 121, camLat: 0, camDist: 3.2, sunLon: 171, cloudShift: 0.014, duration: tGo, ease: "sine.inOut" }, 0);
    tl.to(SP, { on: 0, duration: 0.8, ease: "sine.in" }, tGo - 0.5);
    T(layer(0, tGo, "cut"), LX, 1000, ASOF + " · Earth: NASA Blue Marble", "credit-svg");
    searchAsk(scene(0, tGo + 0.1), ["hook.1", "hook.2", "hook.3", "hook.4"], { x: LX, y: 170, w: 1000, out: tGo });
  }
  {
    // why people ask: a hundred new cars, one for each percent of those sold; 13 lit, then 17 (the owner, 2026-11-06: percent, shown)
    const t0 = at("hook.5", -0.3), t1 = at("hook.6", -0.3), nA = Math.round(F("share_2025")), nB = Math.round(F("share_2026"));
    const LOT = addU({ kind: "waffle", shape: "car", n: 100, cols: 10, size: 1.0, stepX: 1.22, stepZ: 0.8, show: 0, style: "carGrey",
      paint: [{ from: 0, to: nA, style: "carCyan", k: 0, lift: 0.1 }, { from: nA, to: nB, style: "carCyan", k: 0, lift: 0.1 }] }, t0, t1 + 0.1);
    shot(t0, t1, { tx: 0, ty: 0.2, tz: 0, dist: 24, az: -14, el: 50, fov: 30, shiftX: 0.17, shiftY: 0.02 }, { az: -4, el: 46 });
    tl.fromTo(LOT, { show: 0 }, { show: 100, duration: 1.8, ease: "none", immediateRender: false }, t0 + 0.2);
    const tA = word("hook.5", String(nA), -0.5), tB = word("hook.5", String(nB), -0.4);
    tl.to(LOT.paint[0], { k: 1, duration: 0.9 }, tA);
    tl.to(LOT.paint[1], { k: 1, duration: 0.4 }, tB);
    const m = scene(t0, t1);
    hero(m, LX, 200, nA + "%", { pre: F("sales_year"), sub: "of new cars sold in Indonesia were electric", size: 130, color: "accent", w: 620 }, tA - 0.2, null);
    hero(m, LX, 520, nB + "%", { pre: "Jan to Sep 2026", size: 130, color: "accent", w: 520 }, tB - 0.2, null);
    src(t0, t1, "Gaikindo figures, reported by Jawa Pos · each car: 1% of the new cars sold");
  }
  {
    // no exhaust pipe; but the grid: a hundred units, the coal ones on the left. Then the camera runs along the cable, away from the car
    const t0 = at("hook.6", -0.3), t1 = word("hook.7", "On", -0.3);
    const CAR = model("ev", { x: 0, z: 0, rot: 180, scale: 1.0, on: 1, drop: 0, paint: 0x9fb2c4 }, t0, t1 + 0.1);
    void CAR;
    const nC = Math.round(F("grid_coal") * 100), tU = word("hook.6", String(nC), -0.3), CY = [];
    for (let r = 0; r < 10; r++) { const k = Math.floor(nC / 10) + (r < nC % 10 ? 1 : 0); CY.push({ from: r * 10 + k, to: r * 10 + 10, style: "cyan", k: 1 }); }
    const W3 = addU({ kind: "waffle", n: 100, cols: 10, size: 0.5, gap: 0.09, x: 9.5, z: -1.2, show: 0, style: "slate", paint: CY }, t0, t1 + 0.1);
    addU({ kind: "wire", a: [2.0, 0.75, 0.4], b: [7.2, 0.1, -0.2], sag: 0.05, on: 1 }, t0, t1 + 0.1);
    const FL = addU({ kind: "flow", pts: [[7.2, 0.12, -0.2], [5.4, 0.1, 0.1], [3.6, 0.3, 0.3], [2.0, 0.75, 0.4]], color: "cyan", n: 8, speed: 0.22, t: 0, on: 0 }, t0, t1 + 0.1);
    tl.fromTo(FL, { t: 0 }, { t: t1 - t0, duration: t1 - t0, ease: "none", immediateRender: false }, t0);
    tl.set(U, { tx: 0.6, ty: 1, tz: 0, dist: 13, az: 54, el: 12, fov: 30, shiftX: 0.1, shiftY: 0.05 }, t0);
    tl.fromTo(U, { on: 0 }, { on: 1, duration: 0.6, immediateRender: false }, t0);
    tl.to(U, { tx: 6.0, dist: 22, az: 24, el: 15, shiftX: 0.0, duration: 2.4, ease: "sine.inOut" }, tU - 1.4);
    tl.to(U, { tx: 6.6, ty: 1.0, dist: 20, az: 8, el: 30, shiftX: 0.0, duration: t1 - tU - 1.2, ease: "sine.inOut" }, tU + 1.0);
    tl.to(U, { on: 0, duration: 0.5, ease: "sine.in" }, t1 - 0.5);
    tl.to(W3, { show: 100, duration: 1.4, ease: "none" }, tU);
    tl.to(FL, { on: 1, duration: 0.4 }, tU + 0.6);
    lab(nC + "% coal", 8.0, 0.5, -4.1, tU + 1.2, word("hook.7", "follow", 0.5), "coalword", { dy: -40, w: 170 });
    lab((100 - nC) + "% everything else", 12.1, 0.5, -4.1, tU + 1.4, word("hook.7", "follow", 0.5), "cyword2", { dy: -40, w: 300 });
    const m = scene(t0, t1);
    headline(m, "No *exhaust pipe*", LX, 130, { size: 76, accent: COL.accent, step: 0.05 }, word("hook.6", "exhaust", -0.2), word("hook.6", "But", -0.1));
    headline(m, nC + "% of the electricity on the public grid: *coal*", LX, 130, { size: 60, w: 1200, accent: COL.hot, step: 0.04 }, tU, word("hook.7", "follow", 0.5));
    src(tU, word("hook.7", "follow", 0.5), "Indonesia's public grid, " + F("grid_year") + " · ESDM, Handbook of Energy and Economic Statistics · each cube: 1% of the electricity");
    headline(m, "Follow the cable back, and *ask for proof*", LX, 130, { size: 66, w: 1100, accent: COL.accent, step: 0.05 }, word("hook.7", "follow", 0.6), t1);
    void END;
  }
  {
    // the two cars, the answer held back
    const t0 = word("hook.7", "On", -0.3), t1 = at("hook.8", -0.3), tB = word("hook.7", "Bugatti", -0.5), tC = word("hook.7", "Civic", -0.8), tQ = word("hook.7", "One", -0.2, 2);
    const m = scene(t0, t1);
    tag(m, "", "One US government list of cars", LX, 118, t0 + 0.2, null, { cls: "steel" });
    const y = 330;
    car(m, "nevera", 110, y, 720, tB, null, { from: -70 });
    car(m, "civic", 1090, y - 12, 720, tC, null);
    tag(m, "The hungriest electric car", "Bugatti Rimac Nevera R<em>the US list's name; sold as the Rimac Nevera R</em>", LX, 650, tB + 0.3, null, { w: 760 });
    tag(m, "The thriftiest petrol-only car", "Honda Civic", 1090, 650, tC + 0.3, null, { cls: "amber", w: 700 });
    const q = box(m, "qmark", "?", 860, 340, 200); pop(q, tQ + 0.4, { ease: "back.out(2)" });
    headline(m, "One of them uses *less energy* for every kilometre", LX, 180, { size: 58, w: 1700, accent: COL.hot, step: 0.05 }, tQ, null);
    src(t0, t1, "fueleconomy.gov, model year " + F("list_year") + "; TechCrunch · Photos, background removed: Matti Blume, Mr.choppers, CC BY-SA, via Wikimedia Commons");
  }
  {
    // socket and pump: per unit, then the bill; proportional bars, the numbers held back until the chapter on the bill
    const t0 = at("hook.8", -0.3), t1 = at("hook.9", -0.3), tY = word("hook.8", "Yet", -0.2), HK = 1 / 300;
    const B1 = addU({ kind: "bars", bars: [{ x: -2, z: 0, w: 1.9, d: 1.9, h: F("rp_socket") * HK, style: "rkBlue", grow: 0 }, { x: 2, z: 0, w: 1.9, d: 1.9, h: F("rp_pertalite") * HK, style: "rkAmber", grow: 0 }] }, t0, t1 + 0.1);
    const BK = 1 / 15000;
    const B2 = addU({ kind: "bars", x: 20, bars: [{ x: -2, z: 0, w: 1.9, d: 1.9, h: F("home_100") * BK, style: "rkBlue", grow: 0 }, { x: 2, z: 0, w: 1.9, d: 1.9, h: F("pertalite_100") * BK, style: "rkAmber", grow: 0 }] }, t0, t1 + 0.1);
    tl.set(U, { tx: 0, ty: 2.2, tz: 0, dist: 19, az: -6, el: 8, fov: 30, shiftX: 0, shiftY: 0.03 }, t0);
    tl.fromTo(U, { on: 0 }, { on: 1, duration: 0.5, immediateRender: false }, t0);
    tl.to(B1.bars, { grow: 1, duration: 1.0, ease: "power2.out", stagger: 0.25 }, t0 + 0.5);
    tl.to(U, { tx: 20, az: 6, duration: 1.3, ease: "sine.inOut" }, tY - 0.3);
    tl.to(B2.bars, { grow: 1, duration: 1.0, ease: "power2.out", stagger: 0.2 }, tY + 0.4);
    tl.to(U, { on: 0, duration: 0.35, ease: "sine.in" }, t1 - 0.35);
    lab("Your socket", -2, F("rp_socket") * HK, 0, t0 + 1, tY, "promise", { dy: -60 });
    lab("Pertalite", 2, F("rp_pertalite") * HK, 0, t0 + 1.2, tY, "promise", { dy: -60 });
    lab("Small electric car", 18, F("home_100") * BK, 0, tY + 1, t1 - 0.1, "promise", { dy: -60, w: 340 });
    lab("Small petrol car", 22, F("pertalite_100") * BK, 0, tY + 1.2, t1 - 0.1, "promise", { dy: -60, w: 340 });
    const m = scene(t0, t1);
    tag(m, "", "The same unit of energy", LX, 120, t0 + 0.4, tY, {});
    tag(m, "", "The bill for the same trip", LX, 120, tY + 0.3, null, {});
    const q = box(m, "qmark", "?", 1620, 200, 170); q.style.fontSize = "150px"; pop(q, tY + 1.6, { ease: "back.out(2)" });
    src(t0, t1, "Tariff list via Kompas TV; pump prices via Okezone, November 2026; US EPA; ICCT; our sum", { y: 892 });
  }
  {
    // the house: a connection too small for the cable that comes with the car
    const t0 = at("hook.9", -0.3), t1 = at("hook.10", -0.3);
    model("house", { x: -3.2, z: 0, rot: 20, scale: 1.6, on: 1, drop: 0, panels: 0 }, t0, t1 + 0.1);
    model("charger", { x: 0.9, z: 0.6, rot: -20, scale: 1.1, on: 1, drop: 0 }, t0, t1 + 0.1);
    model("ev", { x: 4.4, z: 0.8, rot: -14, scale: 0.9, on: 1, drop: 0, paint: 0x9fb2c4 }, t0, t1 + 0.1);
    addU({ kind: "wire", a: [-1.2, 1.2, 0.7], b: [0.7, 1.0, 0.6], sag: 0.3, on: 1 }, t0, t1 + 0.1);
    const X = model("cross", { x: -0.15, y: 0.95, z: 0.8, scale: 0.8, on: 0, drop: 0 }, t0, t1 + 0.1);
    shot(t0, t1, { tx: 0.6, ty: 1.2, tz: 0, dist: 17, az: 14, el: 14, fov: 30, shiftX: 0, shiftY: 0.09 }, { az: -6, dist: 16 }, { fin: 0.45, fout: 0.35 });
    const tC = word("hook.9", "connection", -0.1);
    growIn(X, tC, 0.5);
    const m = scene(t0, t1);
    logo(m, "pln", LX, 110, 60, 80, t0 + 0.3, null);
    tag(m, "PLN's household customers", "Most have a connection too small", LX + 80, 110, t0 + 0.4, null, { w: 760 });
    src(t0, t1, "CNBC Indonesia, figures reported " + F("va_as_of") + "; ICCT; Wuling; Titantek", { y: 892 });
  }
  {
    // the promise: each of the four questions, in a row, gets a plain yes or no
    const t0 = at("hook.10", -0.3), t1 = END("hook") + 0.1;
    const CR = model("ev", { x: -8.4, z: 0.2, rot: -18, scale: 0.72, on: 0, paint: 0x9fb2c4 }, t0, t1);
    const PL = model("plant", { x: -2.6, z: 0, rot: -8, scale: 0.72, on: 0, smoke: 1, smokeH: 0.5, t: 0 }, t0, t1);
    const BL = addU({ kind: "stack", n: 7, x: 3.1, z: 0, size: 1.3, blockH: 0.26, gap: 0.05, style: "amber", show: 0 }, t0, t1);
    const HS = model("house", { x: 8.8, z: 0, rot: 16, scale: 1.2, on: 0, panels: 0 }, t0, t1);
    tl.fromTo(PL, { t: 0 }, { t: t1 - t0, duration: t1 - t0, ease: "none", immediateRender: false }, t0);
    shot(t0, t1, { tx: 0.2, ty: 1.4, tz: 0, dist: 28, az: -6, el: 13, fov: 30, shiftX: 0, shiftY: 0.0 }, { az: 6, dist: 27 }, { fin: 0.5, fout: 0.3 });
    const T4 = [0, 1, 2, 3].map((i) => t0 + 0.3 + i * 0.55);
    growIn(CR, T4[0]); growIn(PL, T4[1]); tl.to(BL, { show: 7, duration: 0.9, ease: "none" }, T4[2]); growIn(HS, T4[3]);
    lab("Really clean?", -8.4, 1.6, 0.2, T4[0] + 0.2, t1 - 0.1, "promise", { w: 320 });
    lab("Just coal?", -2.6, 3.1, 0, T4[1] + 0.2, t1 - 0.1, "promise", { w: 320 });
    lab("Save money?", 3.1, 2.2, 0, T4[2] + 0.2, t1 - 0.1, "promise", { w: 320 });
    lab("Charge at home?", 8.8, 3.3, 0, T4[3] + 0.2, t1 - 0.1, "promise", { w: 340 });
    headline(scene(t0, t1), "A plain *yes or no* for each, and the reason", LX, 130, { size: 66, w: 1500, accent: COL.accent, step: 0.05 }, word("hook.10", "plain", -0.3), null);
  }

  // ═════════════ 2 · the other end of the cable ═════════════
  {
    // three bands, as thick as their shares of the grid, run together into one cable and on into a car
    const t0 = at("cable.1", -0.5), t1 = at("cable.3", -0.3), g = layer(t0, t1, "push"), m = scene(t0, t1, "push");
    const TH = 330, X0 = 110, XS = 620, XE = 1090, top = 300;
    const th = { coal: TH * F("grid_coal"), gas: TH * F("grid_other"), clean: TH * F("grid_clean") };
    const y0 = { coal: 330, gas: 590, clean: 716 };
    const y1 = { coal: top + th.coal / 2, gas: top + th.coal + th.gas / 2, clean: top + th.coal + th.gas + th.clean / 2 };
    const bandD = (k) => "M" + X0 + " " + y0[k] + "H" + XS + "C" + (XS + 230) + " " + y0[k] + " " + (XE - 230) + " " + y1[k] + " " + XE + " " + y1[k];
    const tC = word("cable.1", "66", -0.3), tG = at("cable.2", -0.1), tH = word("cable.2", "Hydro", -0.3), tS0 = word("cable.1", "socket", -0.3);
    const lay = (k, cls, t, d) => {
      const u = svgEl("path", { d: bandD(k), class: cls, "stroke-width": th[k], transform: "translate(0 12)", style: "filter: brightness(0.55)" }, g); draw(u, t, d, "power1.inOut");
      const p = svgEl("path", { d: bandD(k), class: cls, "stroke-width": th[k] }, g); draw(p, t, d, "power1.inOut");
      const f = svgEl("path", { d: "M" + XS + " " + y0[k] + "C" + (XS + 230) + " " + y0[k] + " " + (XE - 230) + " " + y1[k] + " " + XE + " " + y1[k], class: "band-flow", "stroke-width": 4, "stroke-dasharray": "90 126" }, g);
      tl.fromTo(f, { autoAlpha: 0 }, { autoAlpha: 1, duration: 0.5 }, t + d);
      tl.fromTo(f, { strokeDashoffset: 0 }, { strokeDashoffset: -216 * Math.ceil((t1 - t - d) / 1.4), duration: t1 - t - d, ease: "none" }, t + d);
    };
    lay("coal", "band-coal", tC, 1.6); lay("gas", "band-gas", tG, 1.3); lay("clean", "band-clean", tH, 1.1);
    tag(m, "", "Indonesia's public grid, " + F("grid_year"), LX, 120, t0 + 0.2, null, {});
    logo(m, "pln", LX, 172, 40, 54, tC + 1.0, null);
    tag(m, "", "PLN, the state power company, and the power it buys", LX + 54, 178, tC + 1.0, null, { w: 900, cls: "small-tag" });
    // the labels stand on the bands' straight first stretch
    say(g, 138, 342, Math.round(F("grid_coal") * 100) + "%", "huge", "start", tC + 0.7);
    say(g, 300, 340, "Coal", "mid", "start", tC + 0.8);
    say(g, 138, 606, Math.round(F("grid_other") * 100) + "%", "mid", "start", tG + 0.5);
    say(g, 240, 603, "Gas and a little oil", "lbl2 ink", "start", tG + 0.6);
    const c1 = say(g, 138, 726, Math.round(F("grid_clean") * 100) + "%", "lbl2 ink", "start", tH + 0.4), c2 = say(g, 204, 726, "Hydro, geothermal, other clean sources", "lbl2 ink", "start", tH + 0.5);
    [c1, c2].forEach((c) => c.style.setProperty("fill", "#04231A"));
    // the three become one: a socket's plate, a cable, the car
    const plate = svgEl("rect", { x: XE - 2, y: top - 14, width: 48, height: TH + 28, rx: 12, fill: "#1A2432", stroke: "#3A4A5E", "stroke-width": 2 }, g);
    on(plate, tS0, null, { in: 0.4 });
    const cableD = "M" + (XE + 46) + " " + (top + TH / 2) + "C" + (XE + 120) + " " + (top + TH / 2) + " " + (XE + 90) + " 640 1290 610";
    draw(svgEl("path", { d: cableD, class: "cable" }, g), tS0 + 0.1, 0.8, "power1.inOut");
    const cg = svgEl("path", { d: cableD, class: "cable-glow" }, g);
    tl.fromTo(cg, { autoAlpha: 0 }, { autoAlpha: 1, duration: 0.3 }, tC + 1.6);
    tl.fromTo(cg, { strokeDashoffset: 0 }, { strokeDashoffset: -44 * Math.ceil((t1 - tC - 1.6) / 0.5), duration: t1 - tC - 1.6, ease: "none" }, tC + 1.6);
    car(m, "wuling", 1240, 370, 570, tS0, null);
    src(t0, t1, "ESDM, Handbook of Energy and Economic Statistics of Indonesia · Photo, background removed: Andra Febrian, CC BY-SA 4.0");
  }
  {
    // the car and its use: the number the rest of the chapter rests on
    const t0 = at("cable.3", -0.3), t1 = at("cable.4", -0.3), m = scene(t0, t1, "push");
    car(m, "wuling", 900, 230, 880, t0 + 0.1, null);
    logo(m, "wuling", LX, 200, 90, 80, t0 + 0.3, null);
    tag(m, "A small electric car", "Wuling Air EV", LX + 110, 206, t0 + 0.3, null, {});
    const tN = word("cable.3", "estimates", -0.1);
    hero(m, LX, 330, F("wuling_kwh").toFixed(1), { unit: "kWh", sub: "for every 100 km, on the estimate of the International Council on Clean Transportation (ICCT)", color: "accent", size: 170, w: 740 }, tN, null);
    tag(m, "kWh: the unit on your electricity bill", "One of them carries this car about 7 km", LX, 690, word("cable.3", "unit", -0.3), null, { w: 760, cls: "means" });
    src(t0, t1, "ICCT, 2023");
  }
  {
    // a year of driving: a heap of coal and a heap of petrol, each cube ten of its own unit
    const t0 = at("cable.4", -0.3), t1 = at("cable.5", -0.3);
    const nC = Math.round(F("coal_kg") / 10), nP = Math.round(F("litres") / 100) * 10;
    const COAL = addU({ kind: "waffle", n: nC, cols: 10, size: 0.68, gap: 0.1, x: -6.6, z: -2.2, show: 0, style: "slate" }, t0, t1);
    const PET = addU({ kind: "waffle", n: nP, cols: 10, size: 0.68, gap: 0.1, x: 6.6, z: -2.2, show: 0, style: "amber" }, t0, t1);
    const PW = addU({ kind: "photo", a: "t-wuling", cut: true, x: -6.6, z: 3.6, w: 3.9, h: 2.65, tilt: 22, on: 0, bright: 1.1 }, t0, t1);
    const PB = addU({ kind: "photo", a: "t-brio", cut: true, x: 6.6, z: 3.6, w: 4.8, h: 2.63, tilt: 22, on: 0, bright: 1.1 }, t0, t1);
    shot(t0, t1, { tx: 0, ty: 0.6, tz: -0.4, dist: 30, az: -8, el: 36, fov: 30, shiftY: 0.0 }, { az: 6, dist: 29 });
    const tW = word("cable.4", "power", -0.3), tB = word("cable.4", "Honda", -0.3), dW = 3.2;
    tl.to(PW, { on: 1, duration: 0.6 }, t0 + 0.3); tl.fromTo(COAL, { show: 0 }, { show: nC, duration: dW, ease: "none", immediateRender: false }, tW);
    tl.to(PB, { on: 1, duration: 0.6 }, tB - 0.2); tl.fromTo(PET, { show: 0 }, { show: nP, duration: dW, ease: "none", immediateRender: false }, tB + 0.3);
    lab("<small>Burned to charge the Wuling</small>about " + nf(F("coal_kg")) + " kg of coal<em>one cube: 10 kilos · nearly 2½ kilos a day, a small bag of rice</em>", -6.6, 0.9, -5.6, tW + 0.6, t1 - 0.1, "lab34", { w: 700, dy: -128 });
    lab("<small>Burned by the Brio</small>about " + nf(Math.round(F("litres") / 100) * 100) + " litres of petrol<em>one cube: 10 litres · nearly 3 litres a day</em>", 6.6, 0.9, -5.6, tB + 0.9, t1 - 0.1, "amber lab34", { w: 700, dy: -128 });
    const m = scene(t0, t1);
    tag(m, "A year's driving", nf(F("km_year")) + " km, the council's assumption", LX, 110, t0 + 0.3, null, { w: 1000 });
    hero(m, LX, 300, F("km_day") + " km", { unit: "a day", color: "accent", size: 150, w: 1100 }, word("cable.4", "about", -0.3), tW - 0.1);
    src(t0, t1, "ICCT, 2023; ESDM, Handbook; our sum at " + F("grid_year") + "'s grid mix · Photos: Andra Febrian, Wilzz99, CC BY-SA 4.0");
  }
  {
    // the coal question, answered where the coal is shown: three units on the grid, two of them coal
    const { t0, t1 } = inShort("cable.5", { y: 270, w: 800, size: 68, em: ["Mostly,", "yes."], accent: "#FFB547" });
    addU({ kind: "waffle", n: 3, cols: 3, size: 2.4, gap: 0.35, x: 0, z: 0, show: 3, style: "slate", paint: [{ from: 2, to: 3, style: "cyan", k: 1 }] }, t0, t1);
    shot(t0, t1, { tx: 0, ty: 1.2, tz: 0, dist: 21, az: -16, el: 22, fov: 30, shiftX: 0.24, shiftY: 0.02 }, { az: -6 }, { fin: 0.5, fout: 0.35 });
    lab("Coal", -1.4, 2.6, 0, t0 + 0.5, t1 - 0.1, "coalword", { dy: -66 });
    lab("Everything else", 3.1, 2.6, 0, t0 + 0.7, t1 - 0.1, "cyword2", { dy: -66, w: 230 });
    src(t0, t1, "ESDM, Handbook of Energy and Economic Statistics of Indonesia");
  }

  // ═════════════ 3 · one model, built both ways ═════════════
  {
    // one currency
    const mC = V.mod(); V.enter(mC, at("twins.1", -0.4), "cut"); V.exit(mC, at("twins.2", -0.3));
    V.kinetic(mC, "twins.1", { x: LX, y: 230, w: 1560, size: 76, em: ["rupiah", "dollars.", "energy,", "kilowatt-hours."] });
  }
  {
    // the Brio takes 4.8 times the Wuling's energy; but it is the bigger car
    const t0 = at("twins.2", -0.3), t1 = at("twins.3", -0.3), m = scene(t0, t1), g = layer(t0, t1);
    const tN = word("twins.2", "Brio", -0.3), tS = word("twins.2", "smaller", -0.4), tP = word("twins.2", "power", -0.3);
    hero(m, LX, 110, F("mj_gap").toFixed(1) + "×", { color: "hot", size: 130, w: 310 }, tN, null);
    tag(m, "The Brio's energy for every kilometre", "against the Wuling's, on the council's figures", 440, 136, tN + 0.2, null, { w: 900, cls: "amber" });
    tag(m, "", "But that's not a fair race", 440, 232, word("twins.2", "fair", -0.4), null, { w: 900, cls: "means" });
    const ground = 690, wB = 680, wW = 490;
    car(m, "brio", LX, ground - wB / ASP.brio, wB, t0 + 0.2, null, { from: -70 });
    car(m, "wuling", 1170, ground - wW / ASP.wuling, wW, t0 + 0.4, null);
    tag(m, "", "Honda Brio", LX, ground + 10, t0 + 0.6, null, { cls: "amber" });
    tag(m, "", "Wuling Air EV", 1170, ground + 10, t0 + 0.8, null, {});
    const K = 7.2, yB = ground + 66;
    void tP;
    hb(g, LX, yB, F("brio_kw") * K, 44, "gas", tS, 0.8, { sparks: 3 });
    hb(g, 1170, yB, F("air_kw") * K, 44, "cy", tS + 0.15, 0.8, { sparks: 3 });
    say(g, LX + F("brio_kw") * K + 28, yB + 32, "Power: " + F("brio_kw") + " kW", "val", "start", tS + 0.6);
    say(g, 1170 + F("air_kw") * K + 28, yB + 32, "Power: " + F("air_kw") + " kW", "val", "start", tS + 0.7);
    src(t0, t1, "ICCT, 2023 · Photos, background removed: Wilzz99, Andra Febrian, CC BY-SA 4.0");
  }
  {
    // a fairer test: the same car, in two paints
    const t0 = at("twins.3", -0.3), t1 = at("twins.4", -0.3);
    const P = model("ev", { paint: 0xe0a13a, x: -3.8, z: 0, rot: 14, scale: 0.92, on: 0, drop: 3 }, t0, t1);
    const E = model("ev", { paint: 0x3fb4cf, x: 3.8, z: 0, rot: 14, scale: 0.92, on: 0, drop: 3 }, t0, t1);
    shot(t0, t1, { tx: 0, ty: 1.5, tz: 0, dist: 19, az: 30, el: 17, shiftY: 0.09 }, { az: 16, dist: 18.5 });
    growIn(P, t0 + 0.4); growIn(E, t0 + 0.7);
    lab("Petrol", -3.8, 1.5, 0, t0 + 0.9, t1 - 0.1, "amberword", { dy: -80 });
    lab("Electric", 3.8, 1.5, 0, t0 + 1.1, t1 - 0.1, "cyword", { dy: -80 });
    const m = scene(t0, t1);
    headline(m, "One model, *built both ways*", LX, 120, { size: 78, w: 1500, accent: COL.accent, step: 0.05 }, t0 + 0.3, null);
    tag(m, "US Environmental Protection Agency", "Official energy figures, in the same units<em>" + F("twins") + " such models: call them twins</em>", LX, 226, word("twins.3", "records", -0.2), null, { w: 1100 });
    src(t0, t1, "fueleconomy.gov, US Department of Energy and EPA", { x: LX, anchor: "start" });
  }
  {
    // the twins: every pair, a dot for each version on one scale
    const t0 = at("twins.4", -0.3), t1 = at("twins.6", -0.5), g = layer(t0, t1, "push"), m = scene(t0, t1, "push");
    const TW = D.twins, X0 = 390, PX = 8.1, xOf = (v) => X0 + v * PX, Y0 = 158, RH = 25.2, yOf = (i) => Y0 + i * RH;
    say(g, LX, 146, "kWh for every 100 km", "head", "start", t0 + 0.3);
    [0, 25, 50, 75, 100].forEach((v) => { const l = svgEl("line", { x1: xOf(v), x2: xOf(v), y1: 132, y2: yOf(TW.length - 1) + 12, class: "gridl" }, g); on(l, t0 + 0.2, null); say(g, xOf(v), 146, String(v), "row", "middle", t0 + 0.3); });
    const tR = at("twins.4", 0.2), tS = word("twins.4", "hungriest", -0.3), tM = word("twins.5", "3.6", -0.2), tL = tM + 1.6, tT = word("twins.5", "That", -0.1), iM = TW.reduce((b, t, i) => (Math.abs(t.x - F("twin_median")) < Math.abs(TW[b].x - F("twin_median")) ? i : b), 0), iL = TW.length - 1;
    const step = Math.min(0.2, 4.6 / TW.length);
    TW.forEach((t, i) => {
      const ti = tR + i * step, y = yOf(i) + 8;
      const nm = T(g, LX, y + 7, t.name, "row"); on(nm, ti, null, { in: 0.25 });
      const ln = svgEl("line", { x1: xOf(t.ev), x2: xOf(t.pet), y1: y, y2: y, class: "dumb" }, g); on(ln, ti + 0.05, null, { in: 0.25 });
      const de = svgEl("circle", { cx: xOf(t.ev), cy: y, r: 8, class: "dot-ev" }, g), dp = svgEl("circle", { cx: xOf(t.pet), cy: y, r: 8, class: "dot-pet" }, g);
      on(de, ti, null, { in: 0.2 }); on(dp, ti + 0.1, null, { in: 0.2 });
      if (i === iM || i === iL) {
        const tt = i === iM ? tM : tL;
        tl.to(nm, { attr: { class: "row lit" }, duration: 0.01 }, tt); tl.to(ln, { attr: { class: "dumb lit" }, duration: 0.01 }, tt);
        say(g, xOf(t.pet) + 18, y + 8, r1(t.x) + "×", "val", "start", tt + 0.1);
      }
    });
    // which version is which
    say(g, xOf(TW[0].ev), 118, "electric: hungriest", "head cy", "middle", tS);
    say(g, xOf(TW[0].pet) - 20, 118, "petrol: thriftiest", "head amber", "middle", word("twins.4", "thriftiest", -0.2));
    // the result
    const HX = 1370, tA = at("twins.5", -0.1);
    tag(m, "In all " + F("twins") + " twins", "the petrol version used more energy", HX, 132, tA, null, { w: 450 });
    hero(m, HX, 262, r1(F("twin_median")) + "×", { sub: "in the typical pair", color: "hot", size: 104, w: 240 }, tM, null);
    hero(m, HX + 262, 284, r1(F("twin_min")) + "×", { sub: "at the lowest", color: "accent", size: 62, w: 190 }, tL, null);
    // what 3.6 times means: the same energy, how far each twin goes
    tag(m, "That means", "On the same energy", HX, 468, tT, null, { w: 450, cls: "means" });
    const KM = 1.14, kmP = 100 * KM, kmE = F("twin_km") * KM;
    hb(g, HX, 586, kmP, 44, "gas", tT + 0.3, 0.6, { sparks: 2 }); say(g, HX + kmP + 28, 618, "petrol twin: 100 km", "lbl2 ink", "start", tT + 0.7);
    hb(g, HX, 668, kmE, 44, "cy", tT + 0.9, 0.9, { sparks: 3 }); say(g, HX, 752, "electric twin: about " + F("twin_km") + " km", "lbl2 ink", "start", tT + 1.5);
    src(t0, t1, "fueleconomy.gov, model years " + F("twin_first_year") + " on, each model's latest shared year · two name pairs matched by hand");
  }
  {
    // the two ends of the list, at the plug
    const t0 = at("twins.6", -0.5), t1 = at("twins.7", -0.3), m = scene(t0, t1, "push"), g = layer(t0, t1, "push");
    const tB = word("twins.6", "Bugatti", -0.4), tC = word("twins.6", "Civic", -0.3), tP = word("twins.6", "plug", -0.3), tBb = word("twins.6", "about", -0.2), tCb = word("twins.6", "kilometres", -0.2), K = 15, X0 = 800, B = F("hungriest_kwh"), H = F("thriftiest_kwh");
    tag(m, "Model year " + F("list_year") + ": both ends of the list", "kWh for every 100 km, at the plug", LX, 118, t0 + 0.2, null, { w: 900 });
    car(m, "nevera", 110, 230, 610, tB - 0.5, null, { from: -70 });
    car(m, "civic", 110, 482, 540, tC - 0.5, null, { from: -70 });
    tag(m, "", "Bugatti Rimac Nevera R <span class='sm'>sold as the Rimac Nevera R</span>", X0, 248, tB, null, { w: 1000 });
    tag(m, "", "Honda Civic", X0, 534, tC, null, {});
    hb(g, X0, 318, B * K, 64, "cy", tBb, 1.0);
    hb(g, X0, 604, H * K, 64, "gas", tCb, 0.8);
    say(g, X0 + B * K + 32, 368, String(Math.round(B)), "huge cy", "start", tBb + 0.9);
    say(g, X0 + H * K + 32, 654, String(Math.round(H)), "huge amber", "start", tCb + 0.7);
    headline(m, "At the plug or the pump, the *Bugatti* uses less", LX, 760, { size: 58, w: 1500, accent: COL.accent, step: 0.05 }, tP, null);
    src(t0, t1, "fueleconomy.gov, label figures · Photos, background removed: Matti Blume, Mr.choppers, CC BY-SA, via Wikimedia Commons");
  }
  {
    const { t0, t1 } = inShort("twins.7", { y: 270, w: 880, em: ["far", "less", "energy,"] });
    const g = layer(t0, t1, "cut"), X0 = 1120, K = 180, tA = t0 + 0.5, tB = t0 + 1.0;
    say(g, X0, 320, "Energy for the same trip, typical pair", "head", "start", tA - 0.2);
    say(g, X0, 384, "Petrol twin: about " + r1(F("twin_median")) + " units", "lbl2 ink", "start", tA);
    hb(g, X0, 416, F("twin_median") * K, 72, "gas", tA, 0.8, { plain: true });
    say(g, X0, 554, "Electric twin: 1 unit", "lbl2 ink", "start", tB);
    hb(g, X0, 586, K, 72, "cy", tB, 0.5, { plain: true });
    src(t0, t1, "fueleconomy.gov: the " + F("twins") + " twins");
  }

  // ═════════════ 4 · where the petrol's energy goes ═════════════
  {
    // a hundred cubes of a petrol car's fuel energy: what reaches the wheels lifts out; the rest turns to heat
    const t0 = at("heat.1", -0.5), t1 = at("heat.4", -0.4);
    const nC = Math.round(F("wheels_city") * 100), nB = Math.round(F("wheels_city") * F("brakes_city") * 100);
    const LS = [{ from: 0, to: nC, style: "cyan", k: 0, lift: 0.5 }, { from: nC, to: 100, style: "coral", k: 0 }, { from: 0, to: nB, style: "amber", k: 0, lift: 0.5 }];
    const W = addU({ kind: "waffle", n: 100, cols: 10, size: 0.86, gap: 0.12, x: 0, z: 0, show: 0, style: "slate", paint: LS }, t0, t1);
    const HT = addU({ kind: "gas", mode: "field", color: "amber", n: 340, x: 0, z: 0, box: [9.4, 4.6, 9.4], size: 0.34, alpha: 0.65, t: 0, on: 0, seed: 11 }, t0, t1);
    shot(t0, t1, { tx: 0.4, ty: 0.6, tz: 3.8, dist: 30, az: -4, el: 30, fov: 30, shiftX: 0.22, shiftY: -0.02 }, { az: 3, el: 29 });
    tl.fromTo(W, { show: 0 }, { show: 100, duration: 2.0, ease: "none", immediateRender: false }, t0 + 0.6);
    tl.fromTo(HT, { t: 0 }, { t: t1 - t0, duration: t1 - t0, ease: "none", immediateRender: false }, t0);
    const tCity = word("heat.1", "percent", -0.5), tRest = at("heat.2", -0.1), tBr = at("heat.3", -0.2), tHB = word("heat.3", String(Math.round(F("brakes_city") * 100)), -0.3);
    tl.to(LS[0], { k: 1, duration: 0.8, ease: "none" }, tCity);
    tl.to(LS[1], { k: 1, duration: 1.0, ease: "none" }, tRest);
    tl.to(HT, { on: 1, duration: 0.9 }, tRest + 0.2);
    tl.to(LS[2], { k: 1, duration: 0.8, ease: "none" }, tHB);
    // in front of the cubes, a petrol car on a road shows each step as it is said: its wheels turning as the energy that
    // reached them lifts out; heat shimmering off its bonnet with the rest; then it brakes to a stop, its discs glowing hot,
    // heat rising off them; an electric car rolls in behind it and stops, its energy running back into its battery (the
    // owner, 2026-11-06: "when you say some activity like braking, can you show animation as well?")
    const RZ = 8.4, PX = 3.0, SC = 1.15, V0 = 4.2, tBrk = word("heat.3", "brakes", -0.2), DB = 1.6;   // road line, car place, size, speed, braking
    const RUN = V0 * (tBrk - t0), STOP = RUN + (V0 * DB) / 2;
    const ROAD = model("road", { x: 1.0, z: RZ, len: 19, w: 3.3, on: 1, drop: 0, roll: 0 }, t0, t1);
    const PC = model("drive", { x: PX, z: RZ, scale: SC, on: 1, drop: 0, paint: 0x9aa5b4, t: 0, roll: 0, push: 0, bonnet: 0, brake: 0, pitch: 0, heat: 0 }, t0, t1);
    [[ROAD, 1], [PC, SC]].forEach(([o, s]) => {
      tl.fromTo(o, { roll: 0 }, { roll: RUN / s, duration: tBrk - t0, ease: "none", immediateRender: false }, t0);
      tl.to(o, { roll: STOP / s, duration: DB, ease: "power1.out" }, tBrk);                // an even stop: the speed falls to nothing
    });
    tl.fromTo(PC, { t: 0 }, { t: t1 - t0, duration: t1 - t0, ease: "none", immediateRender: false }, t0);
    tl.to(PC, { push: 1, duration: 0.6 }, tCity + 0.3);                                    // the energy that reached the wheels
    const FW = addU({ kind: "flow", pts: [[2.2, 1.5, 3.9], [5.6, 1.5, 6.6], [5.3, 0.7, 9.3], [PX + 1.25 * SC, 0.42, RZ + 1.0]], color: "cyan", n: 10, speed: 0.45, t: 0, on: 0 }, tCity, tRest + 1.9);
    tl.fromTo(FW, { t: 0 }, { t: tRest + 1.9 - tCity, duration: tRest + 1.9 - tCity, ease: "none", immediateRender: false }, tCity);
    tl.to(FW, { on: 1, duration: 0.5 }, tCity + 0.4); tl.to(FW, { on: 0, duration: 0.6 }, tRest + 1.2);
    tl.to(PC, { bonnet: 0.65, duration: 1.0 }, tRest + 0.3);                               // the rest, as heat
    tl.to(PC, { bonnet: 1, duration: 0.6 }, word("heat.2", "bonnet", -1.0));
    tl.to(PC, { push: 0, bonnet: 0, duration: 0.4 }, tBrk);
    tl.to(PC, { brake: 1, duration: 0.7, ease: "power2.out" }, tBrk + 0.15);
    tl.to(PC, { pitch: 1.6, duration: DB * 0.8, ease: "sine.inOut" }, tBrk);
    tl.to(PC, { pitch: 0, duration: 0.5, ease: "back.out(2)" }, tBrk + DB);
    tl.to(PC, { heat: 1, duration: 0.8 }, tBrk + 0.5);
    tl.to(PC, { brake: 0.72, heat: 0.75, duration: 3.0 }, word("heat.3", "Electric", -1.0));
    const tE = word("heat.3", "Electric", -0.35), DE = 1.9, V1 = 4.2, EX1 = PX - 4.9 * SC, EX0 = EX1 - (V1 * DE) / 2 - V1 * 0.35;
    const EV = model("drive", { x: EX0, z: RZ, scale: SC, on: 0, drop: 0, paint: 0xeef3f8, xray: 0.82, batt: 1, charge: 0.34, t: 0, roll: 0, regen: 0 }, tE - 0.05, t1);
    tl.to(EV, { on: 1, duration: 0.35, ease: "power2.out" }, tE);
    tl.to(EV, { x: EX0 + V1 * 0.35, roll: (V1 * 0.35) / SC, duration: 0.35, ease: "none" }, tE);
    tl.to(EV, { x: EX1, roll: (V1 * 0.35 + (V1 * DE) / 2) / SC, duration: DE, ease: "power1.out" }, tE + 0.35);
    tl.to(EV, { regen: 1, duration: 0.3 }, tE + 0.3);
    tl.to(EV, { charge: 0.5, duration: DE, ease: "power1.out" }, tE + 0.35);
    tl.to(EV, { regen: 0, duration: 0.5 }, tE + 0.35 + DE);
    tl.fromTo(EV, { t: 0 }, { t: t1 - tE, duration: t1 - tE, ease: "none", immediateRender: false }, tE);
    // "like a bicycle dynamo": under its words, a bicycle wheel turning a bottle dynamo pressed to its tyre, whose lamp lights up
    { const tDy = word("heat.3", "like", -0.3), tLit = word("heat.3", "dynamo", -0.25), gD = layer(tDy, t1), CX = 146, CY = 794, RR = 30;
      const P = (r, a) => [CX + r * Math.cos((a * Math.PI) / 180), CY - r * Math.sin((a * Math.PI) / 180)];
      const defs = $("#fx defs");
      if (!$("#dyn-beam")) { const lg = svgEl("linearGradient", { id: "dyn-beam", x1: 0, x2: 1, y1: 0, y2: 0 }, defs); [[0, "#FFF1C4", 0.85], [1, "#FFF1C4", 0]].forEach(([o, c, a]) => svgEl("stop", { offset: o, "stop-color": c, "stop-opacity": a }, lg));
        const rg = svgEl("radialGradient", { id: "dyn-glow" }, defs); [[0, "#FFF6D8", 0.95], [1, "#FFD27A", 0]].forEach(([o, c, a]) => svgEl("stop", { offset: o, "stop-color": c, "stop-opacity": a }, rg)); }
      const LX0 = CX + 28, LY0 = CY - 58, beam = svgEl("polygon", { points: [[LX0 + 19, LY0 - 4], [LX0 + 19, LY0 + 5], [420, LY0 + 22], [420, LY0 - 20]].map((q) => q.join(",")).join(" "), fill: "url(#dyn-beam)", opacity: 0 }, gD);
      svgEl("path", { d: "M" + CX + " " + CY + "L" + (LX0 - 4) + " " + (LY0 + 2) + "L" + (LX0 - 2) + " " + (LY0 - 10), fill: "none", stroke: "#6B7686", "stroke-width": 4.5, "stroke-linecap": "round", "stroke-linejoin": "round" }, gD);
      svgEl("circle", { cx: CX, cy: CY, r: RR, fill: "none", stroke: "#3A414C", "stroke-width": 7 }, gD);
      svgEl("path", { d: "M" + P(RR + 3.6, 160).join(" ") + "A" + (RR + 3.6) + " " + (RR + 3.6) + " 0 0 1 " + P(RR + 3.6, 95).join(" "), fill: "none", stroke: "#7C8796", "stroke-width": 1.6 }, gD);
      const wh = svgEl("g", {}, gD);
      svgEl("circle", { cx: CX, cy: CY, r: RR - 6, fill: "none", stroke: "#C9D1DC", "stroke-width": 2.5 }, wh);
      for (let i = 0; i < 16; i++) { const a = P(4.5, i * 22.5), b = P(RR - 7, i * 22.5 + (i % 2 ? 8 : -8)); svgEl("line", { x1: a[0], y1: a[1], x2: b[0], y2: b[1], stroke: "#9AA6B6", "stroke-width": 1.3 }, wh); }
      svgEl("circle", { cx: P(RR - 6, 0)[0], cy: P(RR - 6, 0)[1], r: 2.5, fill: "#E6EDF3" }, wh);
      svgEl("circle", { cx: CX, cy: CY, r: 5, fill: "#C9D1DC" }, gD); svgEl("circle", { cx: CX, cy: CY, r: 2, fill: "#5B6575" }, gD);
      const dm = P(RR + 13, 50);
      svgEl("rect", { x: dm[0] - 10, y: dm[1] - 4, width: 20, height: 8, rx: 3.5, fill: "#D5DCE6", stroke: "#6B7686", "stroke-width": 1, transform: "rotate(-50 " + dm[0].toFixed(1) + " " + dm[1].toFixed(1) + ")" }, gD);
      svgEl("circle", { cx: P(RR + 3, 50)[0], cy: P(RR + 3, 50)[1], r: 2.6, fill: "#8C949C" }, gD);
      svgEl("path", { d: "M" + P(RR + 23, 50).join(" ") + "Q" + (LX0 + 6) + " " + (LY0 + 14) + " " + (LX0 + 6) + " " + (LY0 + 6), fill: "none", stroke: "#2A2F37", "stroke-width": 1.5 }, gD);
      svgEl("rect", { x: LX0, y: LY0 - 6, width: 18, height: 11, rx: 4, fill: "#D5DCE6", stroke: "#6B7686", "stroke-width": 1 }, gD);
      const glow = svgEl("circle", { cx: LX0 + 19, cy: LY0, r: 16, fill: "url(#dyn-glow)", opacity: 0 }, gD), lens = svgEl("circle", { cx: LX0 + 19, cy: LY0, r: 4, fill: "#5B6575" }, gD);
      V.origin(wh, CX + " " + CY);
      tl.fromTo(wh, { rotation: 0 }, { rotation: 288 * (t1 - tDy), duration: t1 - tDy, ease: "none", immediateRender: false }, tDy);
      tl.to([beam, glow], { opacity: 1, duration: 0.4 }, tLit); tl.to(lens, { fill: "#FFF6D8", duration: 0.25 }, tLit); }
    const m = scene(t0, t1);
    tag(m, "Why such a gap? Mostly heat", "A typical petrol car: 100 units of fuel energy", LX, 118, t0 + 0.3, null, { w: 640 });
    hero(m, LX, 290, Math.round(F("wheels_city") * 100) + "%", { pre: "US city test", sub: "reached the wheels", color: "accent", size: 140, w: 600 }, tCity, tRest - 0.1);
    tag(m, "", "Each cube: 1% of the fuel's energy", LX, 530, tCity + 0.8, tRest - 0.1, { w: 700, cls: "means" });
    tag(m, "", "The heat you feel off the bonnet", LX, 660, word("heat.2", "bonnet", -0.8), tBr, { w: 640, cls: "means" });
    headline(m, "The rest: mostly lost in the engine, *primarily as heat*", LX, 300, { size: 62, w: 640, accent: COL.bad, step: 0.05 }, tRest, tBr);
    hero(m, LX, 290, Math.round(F("brakes_city") * 100) + "%", { pre: "US city test, at the brakes", sub: "of what reached a petrol car's wheels came off as heat", color: "hot", size: 140, w: 620 }, tHB, null);
    tag(m, "Electric cars", "recover some of it, like a bicycle dynamo", LX, 640, word("heat.3", "Electric", -0.2), null, { w: 620 });
    const c1 = src(t0, tRest, "EPA test records, by the method of Oak Ridge National Laboratory, a US government lab · median car", { x: LX, anchor: "start" }), c2 = src(tRest, tBr, "US government guide, fueleconomy.gov, Where the Energy Goes", { x: LX, anchor: "start" });
    void c1; void c2;
    src(tBr, t1, "EPA test records, by the method of Oak Ridge National Laboratory · median car", { x: LX, anchor: "start" });
  }
  {
    // what pushed the car along: four bars, each out of a hundred
    const t0 = at("heat.5", -0.3), t1 = at("heat.6", -0.4), m = scene(t0, t1, "push"), g = layer(t0, t1, "push"), X0 = 460, K = 12.2, H = 62;
    const tC = word("heat.5", "town", -0.3), tP = word("heat.5", "petrol", -0.2), tE = word("heat.5", "electric", -0.2), tH = word("heat.5", "So", -0.2, 2);
    headline(m, "Only the energy that *pushed the car along*, against air and tyres", LX, 106, { size: 50, w: 1560, accent: COL.accent, step: 0.04 }, t0 + 0.1, null);
    say(g, X0, 214, "Percent of its energy", "head", "start", t0 + 0.8);
    const row = (y, name, v, cls, nc, t) => { on(block(g, X0, y, 100 * K, H, "track"), t - 0.2, null, { in: 0.3 }); say(g, 420, y + 42, name, "lbl2 ink", "end", t); hb(g, X0, y, v * K, H, cls, t, 0.8); say(g, X0 + v * K + 30, y + 48, v + "%", "mid " + nc, "start", t + 0.7); };
    say(g, LX, 336, "US city test", "title", "start", tC);
    row(236, "Petrol", F("job_p_city"), "gas", "amber", tP);
    row(326, "Electric", F("job_e_city"), "cy", "cy", tE);
    say(g, LX, 606, "US highway test", "title", "start", tH);
    row(506, "Petrol", F("job_p_hwy"), "gas", "amber", tH + 0.7);
    row(596, "Electric", F("job_e_hwy"), "cy", "cy", tH + 1.4);
    means(m, "In town, 5 times as much of an electric car's energy goes into moving it. On the highway, nearly 3 times", LX, 700, tH, null, { w: 1560 });
    src(t0, t1, "EPA test records and fueleconomy.gov, by the method of Oak Ridge National Laboratory · median car in each group");
  }
  {
    // a day's driving: the Brio's loss against the Wuling's whole day, on one scale
    const t0 = at("heat.6", -0.4), t1 = at("heat.7", -0.3), m = scene(t0, t1, "push"), g = layer(t0, t1, "push"), X0 = 520, K = 46;
    const L = F("day_lost"), Wd = F("day_wuling"), tB = word("heat.6", "Brio", -0.3), tW = word("heat.6", "That", -0.2), tD = word("heat.6", "Wuling", 0);
    tag(m, "A day's driving", F("km_day") + " km: ICCT's " + nf(F("km_year")) + " km a year, by the day", LX, 118, t0 + 0.2, null, { w: 900 });
    car(m, "brio", 110, 200, 370, t0 + 0.3, null, { from: -60 });
    car(m, "wuling", 150, 470, 290, tW - 0.5, null, { from: -60 });
    tag(m, "", "A Brio would lose, with " + Math.round(F("wheels_city") * 100) + "% reaching the wheels", X0, 208, tB, null, { cls: "coral", w: 900 });
    hb(g, X0, 276, L * K, 66, "bad", tB + 0.2, 1.3);
    say(g, X0 + L * K + 30, 326, "about " + Math.round(L) + " kWh", "mid coral", "start", tB + 1.3);
    tag(m, "", "The Wuling's whole day takes", X0, 478, tW, null, { w: 800 });
    hb(g, X0, 546, Wd * K, 66, "cy", tW + 0.2, 0.8);
    say(g, X0 + Wd * K + 30, 596, "about " + Math.round(Wd) + " kWh", "mid cy", "start", tW + 0.9);
    // the Wuling's day, laid along the Brio's loss
    const n = Math.floor(F("day_times")), yY = 360;
    for (let i = 0; i < n + 1; i++) {
      const w = i < n ? Wd * K : (F("day_times") - n) * Wd * K, r = block(g, X0 + i * Wd * K + 2, yY, w - 4, 26, "cy", { depth: 7 });
      on(r, tD + i * 0.28, null, { x: -20, in: 0.3 });
      say(g, X0 + i * Wd * K + 2, yY + 56, "day " + (i + 1), "row", "start", tD + i * 0.28);
    }
    hero(m, 1470, 372, r1(F("day_times")), { unit: "days", sub: "of the Wuling's driving", color: "accent", size: 92, w: 340 }, tD + 0.2, null);
    say(g, X0, 668, "Electricity counted at the socket. Back at a coal plant, where about " + F("to_socket") + "% reaches the socket: about one day", "row", "start", tD + 0.9);
    src(t0, t1, "ICCT; US EPA; our sum · Photos, background removed: Wilzz99, Andra Febrian, CC BY-SA 4.0");
  }
  {
    // in the heat, with the AC on: two sources, not one test, so no shared scale
    const t0 = at("heat.4", -0.4), t1 = at("heat.5", -0.3), m = scene(t0, t1, "push");
    const tA = word("heat.4", "costs", -0.2), tE = word("heat.4", "electric", -0.4), tP = word("heat.4", "petrol", -0.3), tL = word("heat.4", "electric", -0.3, 2);
    // until the figures come in: two cars on a hot day, the electric one where its figure will be and the petrol one where
    // its figure will be; the sun on them, heat shimmering over their roofs, and cool air circling in both cabins once the
    // air conditioning is named (the owner, 2026-11-06)
    { const tOff = tE + 0.1, tAC = word("heat.4", "air", -0.1), CS = 1.1;
      const SUNa = model("sun", { x: 2.6, y: 6.3, z: -7, scale: 1.0, on: 1, drop: 0, t: 0 }, t0, tOff);
      const CARS = [[-3.7, 0xeef3f8, { batt: 1, charge: 0.8 }], [4.0, 0x9aa5b4, {}]].map(([x, paint, o]) => model("drive", Object.assign({ x, z: 0, rot: -12, scale: CS, on: 1, drop: 0, paint, t: 0, xray: 0.6, cool: 0 }, o), t0, tOff));
      const HZ = CARS.map((c) => model("shimmer", { x: c.x - 0.3, y: 1.62 * CS, z: 0, n: 5, w: 3.0, h: 1.9, cw: 0.55, color: 0xffb080, on: 1, drop: 0, k: 0.75, t: 0 }, t0, tOff));
      tl.fromTo([SUNa, ...CARS, ...HZ], { t: 0 }, { t: tOff - t0, duration: tOff - t0, ease: "none", immediateRender: false }, t0);
      tl.to(CARS, { cool: 1, duration: 0.8 }, tAC);
      shot(t0, tOff, { tx: 0.3, ty: 1.9, tz: 0, dist: 21, az: -3, el: 11, fov: 30, shiftX: 0.04, shiftY: 0.07 }, { az: 4 }, { fin: 0.6, fout: 0.5 });
      lab("<small>Electric car</small>", -3.7, 3.75 * CS, 0, tAC, tOff - 0.4, "", { w: 240, dy: -40 });
      lab("<small>Petrol car</small>", 4.0, 3.75 * CS, 0, tAC + 0.2, tOff - 0.4, "amber", { w: 240, dy: -40 }); }
    headline(m, "And the *air conditioning?*", LX, 112, { size: 72, accent: COL.hot, step: 0.05 }, t0 + 0.1, null);
    tag(m, "It costs both cars", "Two sources, not one test: they can't say which loses more", LX, 200, tA, null, { cls: "amber", w: 1200 });
    hero(m, LX, 310, F("aaa_pct") + "%", { pre: "Electric cars", sub: "less efficient at " + F("hot_c") + "° with the AC on, against " + F("cool_c") + "°. Lab test of " + F("aaa_cars") + " cars by AAA, the American motoring club, " + F("aaa_year"), color: "accent", size: 150, w: 780 }, tE, null);
    hero(m, 980, 310, "Over " + F("ac_petrol") + "%", { pre: "Petrol cars", sub: "less economy under very hot conditions. The US government's guide", color: "hot", size: 150, w: 800 }, tP, null);
    tag(m, "", "On electric cars, the guide says, the percentage can be larger", 980, 660, tL, null, { w: 800 });
    src(t0, t1, "AAA, Electric Vehicle Range Testing, 2019 · US DOE, Fuel Economy in Hot Weather");
  }
  {
    const { t0, t1 } = inShort("heat.7", { y: 270, w: 800, size: 72, em: ["heat.", "moves", "the", "car."], accent: "#F26D5B" });
    const g = layer(t0, t1, "cut"), X0 = 1090, K = 6.9, H = 70, tA = word("heat.7", "petrol", -0.1), tB = word("heat.7", "Electricity", -0.1);
    say(g, X0, 320, "Percent of the energy, on the US city test", "head", "start", t0 + 0.3);
    const row = (y, name, v, cls, t) => { const tr = block(g, X0, y, 100 * K, H, "track"); on(tr, t - 0.2, null, { in: 0.3 }); hb(g, X0, y, v * K, H, cls, t, 0.7, { plain: true }); say(g, X0, y - 30, name + ": " + v + "% pushes the car along", "lbl2 ink", "start", t); };
    row(400, "Petrol", F("job_p_city"), "gas", tA);
    row(570, "Electric", F("job_e_city"), "cy", tB);
    src(t0, t1, "EPA test records and fueleconomy.gov, by the method of Oak Ridge National Laboratory · median car in each group");
  }

  // ═════════════ 5 · back at the power station ═════════════
  {
    // from the socket back along the wires to the plant
    const t0 = at("plant.1", -0.4), t1 = at("plant.3", -0.3), PX = -8, PY = -0.4, CX = 9.4, EX = 13;
    const PL = model("plant", { x: PX, z: 0, rot: -6, scale: 1.15, on: 1, drop: 0, smoke: 1, smokeH: 0.7, t: 0 }, t0, t1);
    model("pylon", { x: PY, z: 0, on: 1, drop: 0 }, t0, t1);
    model("charger", { x: CX, z: 0.3, rot: -10, on: 1, drop: 0 }, t0, t1);
    model("ev", { x: EX, z: 0.6, rot: 22, scale: 0.82, on: 1, drop: 0, paint: 0x8496a8 }, t0, t1);
    const FL = [{ pts: [[PX + 1.6, 2.4, 0], [PX + 4.0, 3.9, 0], [PY - 0.95, 3.5, 0]], color: "amber", n: 6 }, { pts: [[PY + 0.95, 3.5, 0], [PY + 4.6, 2.9, 0.2], [CX, 1.2, 0.3]], color: "cyan", n: 6 },
      { pts: [[CX + 0.4, 0.9, 0.3], [CX + 1.2, 0.35, 0.6], [EX - 1.5, 0.7, 0.7]], color: "cyan", n: 4 }].map((f) => addU(Object.assign({ kind: "flow", t: 0, on: 1, speed: 0.34 }, f), t0, t1));
    tl.fromTo([PL, ...FL], { t: 0 }, { t: t1 - t0, duration: t1 - t0, ease: "none", immediateRender: false }, t0);
    // the coal burning: from "burns", heat pours up off the plant's roofs (the amber dots this video uses for heat) while only
    // the thin line of power goes on to the wires (the owner, 2026-11-06)
    { const tBu = word("plant.2", "burns", -0.4);
      const HP = [[-0.3, 2.75, 23], [0.9, 2.75, 29], [2.2, 1.45, 31]].map(([x, y, seed]) => addU({ kind: "gas", mode: "plume", color: "amber", n: 230, x: PX, z: 0,
        src: [x, y, 0.2], run: 0.7, rise: 3.2, spread: 2.4, size: 0.78, life: 1, alpha: 0.38, t: 0, on: 0, seed }, t0, t1));
      tl.fromTo(HP, { t: 0 }, { t: 2 * (t1 - t0), duration: t1 - t0, ease: "none", immediateRender: false }, t0);
      tl.to(HP, { on: 1, duration: 1.2 }, tBu); tl.to(HP, { on: 0.15, duration: 1.4 }, word("plant.2", "reach", -1.1)); }   // (faint in the wide shot: it ran behind the bar's label)
    const tS = word("plant.1", "socket", -0.3, 2), tR = word("plant.2", "reach", -0.5);
    tl.set(U, { tx: EX - 1.8, ty: 1.2, tz: 0, dist: 16, az: -14, el: 11, fov: 30, shiftX: 0.16, shiftY: 0.03 }, t0);
    tl.fromTo(U, { on: 0 }, { on: 1, duration: 0.7, immediateRender: false }, t0);
    tl.to(U, { tx: PX + 1.8, ty: 2.1, dist: 21, az: 8, el: 11, shiftX: 0.2, shiftY: -0.03, duration: at("plant.2", 0.8) - tS, ease: "sine.inOut" }, tS);
    tl.to(U, { tx: 2.6, ty: 2.4, dist: 46, az: -2, el: 10, shiftX: 0, shiftY: 0.09, duration: 2.6, ease: "sine.inOut" }, tR - 0.6);
    tl.to(U, { on: 0, duration: 0.5, ease: "sine.in" }, t1 - 0.5);
    const m = scene(t0, t1);
    hero(m, LX, 470, Math.round(F("socket_pct") * 100) + "%", { pre: "At the socket", sub: "of the energy of its petrol twin: the " + r1(F("twin_median")) + " times, turned round", color: "accent", size: 150, w: 660 }, t0 + 0.4, tS + 0.6);
    headline(m, "An engine loses most of what it burns. *So does a coal plant*", LX, 130, { size: 58, w: 760, accent: COL.hot, step: 0.04 }, at("plant.2", -0.1), tR - 0.3);
    hero(m, LX, 118, F("to_socket") + "%", { pre: "On official figures", sub: "of the heat in the coal reaches your socket", color: "accent", size: 118, w: 1300 }, tR, null);
    // the coal's heat as a bar of 100, the part that reaches your socket lit
    const gS = layer(t0, t1), tB4 = tR + 0.8, BK = 6, BY = 360;
    hb(gS, LX, BY, 100 * BK, 44, "track", tB4, 0.5, { plain: true });
    hb(gS, LX, BY, F("to_socket") * BK, 44, "cy", tB4 + 0.4, 0.8);
    say(gS, LX + 100 * BK, BY + 84, "100%: the heat in the coal", "row", "end", tB4 + 0.2);
    say(gS, LX, BY + 84, F("to_socket") + "% at your socket", "lbl2 ink", "start", tB4 + 1.1);
    src(t0, tS + 0.6, "fueleconomy.gov, US-listed models: the " + F("twins") + " twins, typical pair");
    src(at("plant.2", -0.1), t1, "PLN Statistics 2024 and ESDM's Handbook: coal plants, then the wires", { x: LX, anchor: "start" });
  }
  {
    // the fuel burned to go a hundred kilometres, all in one unit
    const t0 = at("plant.3", -0.3), tBG = at("plant.6", -0.3), m = scene(t0, tBG, "push"), g = layer(t0, tBG, "push"), X0 = 700, K = 13.2, H = 52;
    const tA = t0 + 0.8, tB = word("plant.3", "Brio's", -0.2), tW = word("plant.3", "Wuling", -0.2), tS = word("plant.4", "size", -0.8), tR = word("plant.4", "Official", -0.2), tC = at("plant.5", -0.1);
    tag(m, "Any fuel's energy, in kilowatt-hours, on ESDM's figures", "Fuel burned to go 100 km", LX, 108, tA - 0.6, null, { w: 1100 });
    headline(m, "Count what's *burned at the very start*", LX, 300, { size: 72, w: 1500, accent: COL.hot, step: 0.05 }, t0 + 0.2, word("plant.3", "petrol", -0.3));
    { const g0 = layer(t0, tB - 0.1), tPt = word("plant.3", "petrol", -0.2), tFu = word("plant.3", "fuel", -0.2), tKw = word("plant.3", "kilowatt", -0.3);
      things(g0, "can", 300, 300, 150, 1, 1, "gas", "gas", tPt, null); say(g0, 372, 510, "Petrol in the tank", "lbl2 ink", "middle", tPt);
      things(g0, "lump", 760, 330, 120, 3, 0, "gas", "coal", tFu, null, { gap: 14 }); say(g0, 960, 510, "Fuel at the power station", "lbl2 ink", "middle", tFu);
      say(g0, 1500, 430, "kWh", "huge cy", "middle", tKw).style.fontSize = "120px"; say(g0, 1500, 510, "One currency", "lbl2 ink", "middle", tKw); }
    const EFF_TYP = D.typical, rows = { brio: 196, wul: 336, size: 464, coal: 636 };
    const lbl = (y, a, b, t) => { say(g, 340, y + 24, a, "lbl2 ink", "start", t); if (b) say(g, 340, y + 56, b, "row", "start", t + 0.1); };
    car(m, "brio", 110, rows.brio - 20, 210, tB - 0.2, null, { from: -50 });
    lbl(rows.brio, "Honda Brio", "its petrol", tB); hb(g, X0, rows.brio, F("fuel_brio") * K, H, "gas", tB + 0.1, 1.0);
    say(g, X0 + F("fuel_brio") * K + 28, rows.brio + 42, String(Math.round(F("fuel_brio"))), "mid amber", "start", tB + 1.0);
    car(m, "wuling", 130, rows.wul - 30, 170, tW - 0.2, null, { from: -50 });
    lbl(rows.wul, "Wuling Air EV", F("grid_year") + " grid", tW); hb(g, X0, rows.wul, F("fuel_w_grid") * K, H, "cy", tW + 0.1, 0.9);
    say(g, X0 + F("fuel_w_grid") * K + 28, rows.wul + 42, String(Math.round(F("fuel_w_grid"))), "mid cy", "start", tW + 0.9);
    say(g, X0 + F("fuel_w_grid") * K + 110, rows.wul + 38, "about " + Math.round(F("w_grid_of")) + "% of the Brio's", "lbl2 ink", "start", word("plant.3", String(Math.round(F("w_grid_of"))), -0.5));
    const gh = image(m, "assets/media/photo-brio-cut.png", 110, rows.size - 20, 210, 210 / ASP.brio, "ghost-car"); on(gh, tS - 0.2, null, { x: -50, in: 0.6 });
    lbl(rows.size, "Electric, the Brio's size", F("grid_year") + " grid, from the US twins' " + r1(F("twin_median")), tS); hb(g, X0, rows.size, F("fuel_s_grid") * K, H, "cy", tS + 0.1, 0.9);
    const lo = F("fuel_brio") * (1 - F("end_less")), hi = F("fuel_brio") * (1 + F("end_more")), yw = rows.size + H / 2, wg = svgEl("g", {}, g);
    svgEl("path", { d: "M" + (X0 + lo * K) + " " + yw + "H" + (X0 + hi * K) + "M" + (X0 + lo * K) + " " + (yw - 16) + "v32M" + (X0 + hi * K) + " " + (yw - 16) + "v32", class: "whisk" }, wg);
    on(wg, tR, null, { in: 0.5 });
    const vS = say(g, X0 + lo * K - 14, rows.size + 40, String(Math.round(F("fuel_s_grid"))), "mid", "end", tS + 0.9); vS.style.setProperty("fill", "#04232B");
    say(g, X0, rows.size + 88, "about " + Math.round(F("s_grid_of")) + "% of the Brio's", "lbl2 ink", "start", tS + 1.4);
    say(g, X0 + 620, rows.size + 76, "Official plant figures:", "row", "start", tR + 0.3);
    say(g, X0 + 620, rows.size + 102, Math.round(F("s_end_of")) + "% to " + Math.round(100 + F("end_more") * 100) + "% of the Brio's", "row lit", "start", tR + 0.3);
    const gh2 = image(m, "assets/media/photo-brio-cut.png", 110, rows.coal - 20, 210, 210 / ASP.brio, "ghost-car coal"); on(gh2, tC - 0.2, null, { x: -50, in: 0.6 });
    lbl(rows.coal, "The same car", "every unit from coal", tC); hb(g, X0, rows.coal, F("fuel_s_coal") * K, H, "steel", tC + 0.1, 0.9);
    say(g, X0 + F("fuel_s_coal") * K + 28, rows.coal + 42, String(Math.round(F("fuel_s_coal"))), "mid", "start", tC + 0.9);
    say(g, X0, rows.coal + H + 40, "About level: " + Math.round(F("socket_pct") * 100) + "% of the energy at the socket, but only " + F("to_socket") + "% of the coal's gets there", "lbl2 ink", "start", word("plant.5", "Why", -0.2));
    say(g, X0, rows.coal + H + 114, "That Bugatti on the 2024 grid: about " + Math.round(F("bug_fuel")) + ", over twice the Civic's " + Math.round(F("civic_fuel")), "lbl2 ink", "start", word("plant.5", "Bugatti", -0.3));
    say(g, X0, rows.coal + H + 80, "With typical versions, not the hungriest: " + Math.round((1 - EFF_TYP.grid) * 100) + "% of the Brio's on the 2024 grid, " + Math.round((1 - EFF_TYP.coal) * 100) + "% on all coal", "row", "start", word("plant.5", "cancel", -0.2));
    src(t0, tBG, "ICCT, 2023; PLN Statistics 2024; ESDM's Handbook; our sum · petrol at ESDM's " + dec(F("kwh_l_esdm"), 2) + " kWh a litre; at the US label's " + dec(F("kwh_l"), 2) + ", the Brio-size car is at " + Math.round((1 - F("s_grid_less_epa")) * 100) + "% of the Brio's");
  }
  {
    // what's left of the lead, and the two things it comes from
    const { t0, t1 } = inShort("plant.6", { y: 96, w: 1660, size: 56, em: ["yes,", "lead.", String(Math.round(F("grid_not_coal") * 100)), "small."], accent: "#FFB547" });
    const g = layer(t0, t1, "cut");
    src(t0, t1, "ESDM's Handbook; ICCT, 2023; fueleconomy.gov; our sum");
    const tG = word("plant.6", String(Math.round(F("grid_not_coal") * 100)), -0.2), tS = word("plant.6", "small", -0.2), X = LX, Y = 450, W = 780, c = F("grid_coal"), o = F("grid_other"), cl = F("grid_clean");
    const tr = block(g, X, Y, W, 60, "track"); on(tr, tG - 0.2, null, { in: 0.3 });
    hb(g, X, Y, W * c - 3, 60, "steel", tG, 0.8, { plain: true });
    hb(g, X + W * c + 3, Y, W * o - 3, 60, "gas", tG + 0.4, 0.4, { plain: true });
    hb(g, X + W * (c + o) + 3, Y, W * cl - 3, 60, "cy", tG + 0.6, 0.3, { plain: true });
    say(g, X, Y + 100, Math.round(c * 100) + "% coal", "lbl2", "start", tG + 0.5);
    say(g, X + W * c + 3, Y + 100, Math.round(o * 100) + "% gas, oil", "lbl2 ink", "start", tG + 0.7);
    say(g, X + W * (c + o) + 3, Y + 134, Math.round(cl * 100) + "% clean", "lbl2 ink", "start", tG + 0.9);
    say(g, X, Y + 200, "On this test, stacked against the electric car. With typical versions, a car", "row", "start", tS);
    say(g, X, Y + 230, "the Brio's size on all coal burns about " + Math.round((1 - D.typical.coal) * 100) + "% of the Brio's fuel", "row", "start", tS);
    const gd = 720, m2 = scene(t0, t1, "cut");
    car(m2, "brio", 1040, gd - 430 / ASP.brio, 430, tS, null);
    car(m2, "wuling", 1500, gd - 310 / ASP.wuling, 310, tS + 0.2, null);
  }

  // ═════════════ 6 · so is it actually cleaner? ═════════════
  {
    // what the climate sum adds
    const t0 = at("cleaner.1", -0.4), t1 = word("cleaner.2", "small", -0.7);
    const PL = model("plant", { x: -9, z: 0, rot: -8, scale: 0.86, on: 0, smoke: 1, smokeH: 0.6, t: 0 }, t0, t1);
    const CR = model("ev", { x: -2.9, z: 0.2, rot: -18, scale: 0.72, on: 0, paint: 0x9fb2c4 }, t0, t1);
    const CL = model("cell", { x: 2.8, z: 0.2, rot: -18, scale: 1.4, on: 0 }, t0, t1);
    const FLR = model("flare", { x: 9.6, z: -1.0, rot: 110, h: 3.4, scale: 0.72, on: 0, t: 0 }, t0, t1);
    tl.fromTo([PL, FLR], { t: 0 }, { t: t1 - t0, duration: t1 - t0, ease: "none", immediateRender: false }, t0);
    shot(t0, t1, { tx: 0.6, ty: 1.6, tz: 0, dist: 30, az: -6, el: 13, shiftY: 0.06 }, { az: 6, dist: 29 });
    const tF = word("cleaner.1", "gives", -0.5), tC = word("cleaner.1", "making", -0.2), tB = word("cleaner.1", "making", -0.2, 2), tR = word("cleaner.1", "refining", -0.2);
    growIn(PL, tF); growIn(CR, tC); growIn(CL, tB); growIn(FLR, tR);
    headline(scene(t0, t1), "Fuel burned isn't *the climate sum*", LX, 112, { size: 66, w: 1500, accent: COL.good, step: 0.05 }, t0 + 0.1, null);
    lab("What each fuel gives off", -9, 4.1, 0, tF + 0.2, t1 - 0.1, "promise", { w: 300, dy: -130 });
    lab("Making the car", -2.9, 1.5, 0.2, tC + 0.2, t1 - 0.1, "promise", { w: 300 });
    lab("Making the battery", 2.8, 1.4, 0.2, tB + 0.2, t1 - 0.1, "promise", { w: 300 });
    lab("Refining the petrol", 9.6, 3.6, -1.0, tR + 0.2, t1 - 0.1, "promise", { w: 300, dy: -226 });
  }
  {
    // over a whole life: the council's sum for small cars sold in Indonesia in 2023
    const t0 = word("cleaner.2", "small", -0.7), t1 = at("cleaner.3", -0.3), HK = 0.024, tP = word("cleaner.2", "petrol", -0.3), tE = word("cleaner.2", "electric", -0.3);
    const B = addU({ kind: "bars", bars: [{ x: -3.2, z: 0, w: 3, d: 3, h: F("g_petrol") * HK, style: "rkAmber", grow: 0 }, { x: 3.2, z: 0, w: 3, d: 3, h: F("g_ev_lo") * HK, style: "rkBlue", grow: 0, band: [F("g_ev_lo") * HK, F("g_ev_hi") * HK] }] }, t0, t1);
    shot(t0, t1, { tx: 0, ty: 3.2, tz: 0, dist: 25, az: -20, el: 10, shiftX: 0.16, shiftY: 0.0 }, { az: -6, dist: 24 });
    tl.to(B.bars[0], { grow: 1, duration: 1.2, ease: "power2.out" }, tP);
    tl.to(B.bars[1], { grow: 1, duration: 1.2, ease: "power2.out" }, tE);
    lab("<small>Small petrol car</small>" + F("g_petrol") + " g", -3.2, F("g_petrol") * HK, 0, tP + 0.7, t1 - 0.1, "amber", { dy: -96 });
    lab("<small>Small electric car</small>" + F("g_ev_lo") + " to " + F("g_ev_hi") + " g", 3.2, F("g_ev_hi") * HK, 0, tE + 0.7, t1 - 0.1, "", { dy: -96, w: 340 });
    const m = scene(t0, t1);
    tag(m, "The whole life, cars sold in Indonesia in " + F("icct_year"), "Climate-warming gas for every kilometre", LX, 118, t0 + 0.3, null, { w: 560 });
    means(m, "The electric car: about " + Math.round(F("ev_lo_of")) + " to " + Math.round(F("ev_hi_of")) + "% of the petrol car's", LX, 300, word("cleaner.2", String(Math.round(F("ev_lo_of"))), -0.3), null, { w: 500 });
    src(t0, t1, "International Council on Clean Transportation (ICCT), 2023 · our division", { x: LX, anchor: "start" });
  }
  {
    // cleaner, yes; but on a grid that gets cleaner over the car's life
    const t0 = at("cleaner.3", -0.3), t1 = at("cleaner.4", -0.3), m = scene(t0, t1, "push"), g = layer(t0, t1, "push"), X0 = LX, W = 1700, Y = 590;
    headline(m, "Is it cleaner? *Yes*", LX, 130, { size: 76, w: 1600, accent: COL.good, step: 0.05 }, word("cleaner.3", "Yes", -0.6), null);
    tag(m, "", "But that assumes the grid gets cleaner over the " + F("life_years") + " years a car stays on the road", LX, 240, word("cleaner.3", "But", -0.2), null, { w: 1500 });
    const defs = $("#fx defs"), lg = svgEl("linearGradient", { id: "life-grad", x1: 0, x2: 1, y1: 0, y2: 0 }, defs);
    svgEl("stop", { offset: "0%", "stop-color": "#5B6575" }, lg); svgEl("stop", { offset: "100%", "stop-color": "#2FB884" }, lg);
    const r = block(g, X0, Y, W, 26, "life", { depth: 10, tone: ["url(#life-grad)", "#8FB8AE", "#1F5C4A"] }); grow(r, X0, Y + 13, word("cleaner.3", "grid", 0), 2.6, "x");
    say(g, X0, Y + 72, "The day it's sold", "lbl2", "start", t0 + 0.5);
    say(g, X0 + W, Y + 72, F("life_years") + " years on the road", "lbl2 ink", "end", word("cleaner.3", "years", -0.4));
    const c = car(m, "wuling", X0, Y - 210, 300, t0 + 0.3, null, { from: 0 });
    tl.to(c, { x: W - 300, duration: t1 - word("cleaner.3", "grid", 0) - 0.2, ease: "none" }, word("cleaner.3", "grid", 0));
    src(t0, t1, "ICCT, 2023");
  }
  {
    // the grid held still: each car's whole-life gas as a share of the Brio's, the Brio's bar at 100 (the owner, 2026-11-06: "down to XX%")
    const t0 = at("cleaner.4", -0.3), t1 = at("cleaner.5", -0.3), m = scene(t0, t1, "push"), g = layer(t0, t1, "push"), X0 = 640, K = 8.4, H = 56;
    const tH = word("cleaner.4", "Hold", -0.1), tW = word("cleaner.4", "Wuling", -0.2), tS = word("cleaner.4", "Brio's", -0.2), tC = word("cleaner.4", "coal", -0.2), tB = word("cleaner.4", String(Math.round(F("s_coal_of"))), -0.2);
    tag(m, "Our sum, on the council's figures for each fuel", "Climate-warming gas over the car's life, as a share of the Brio's", LX, 100, tH, null, { w: 1300, cls: "green" });
    const row = (y, name, sub, v, cls, nc, t, text, tL) => { tL = tL == null ? t : tL; say(g, LX, y + 26, name, "lbl2 ink", "start", tL); say(g, LX, y + 54, sub, "row", "start", tL + 0.1); hb(g, X0, y, v * K, H, cls, t, 0.9); say(g, X0 + v * K + 30, y + 42, text, "mid " + nc, "start", t + 0.9); };
    row(196, "Honda Brio", "petrol", 100, "gas", "amber", tH + 0.3, "100%");
    row(296, "Wuling Air EV", F("grid_year") + "'s grid, held still", F("w_frozen_of"), "cy", "cy", tW, Math.round(F("w_frozen_of")) + "%", tH + 0.6);
    { const y2 = 396, tL2 = tH + 0.9; say(g, LX, y2 + 26, "A car the Brio's size", "lbl2 ink", "start", tL2); say(g, LX, y2 + 54, F("grid_year") + "'s grid, held still; estimated from US twins", "row", "start", tL2 + 0.1);
      hb(g, X0, y2, F("s_frozen_of") * K, H, "cy", tS, 0.8);
      const rg2 = block(g, X0 + F("s_frozen_of") * K, y2, (F("s_frozen_hi") - F("s_frozen_of")) * K, H, "range"); on(rg2, tS + 0.8, null, { in: 0.3 });
      say(g, X0 + F("s_frozen_hi") * K + 30, y2 + 42, Math.round(F("s_frozen_of")) + " to " + Math.round(F("s_frozen_hi")) + "%", "mid cy", "start", tS + 0.9); }
    row(496, "Wuling Air EV", "every unit from coal", F("w_coal_of"), "steel", "", tC, Math.round(F("w_coal_of")) + "%");
    const y4 = 596; say(g, LX, y4 + 26, "A car the Brio's size", "lbl2 ink", "start", tB); say(g, LX, y4 + 54, "every unit from coal; estimated from US twins", "row", "start", tB + 0.1);
    hb(g, X0, y4, F("s_coal_of") * K, H, "steel", tB, 0.6);
    const rg = block(g, X0 + F("s_coal_of") * K, y4, (F("s_coal_hi") - F("s_coal_of")) * K, H, "range"); on(rg, tB + 0.6, null, { in: 0.4 });
    say(g, X0 + F("s_coal_hi") * K + 30, y4 + 42, Math.round(F("s_coal_of")) + " to " + Math.round(F("s_coal_hi")) + "%", "mid", "start", tB + 0.7);
    tag(m, "At Indonesia's own emission limits for coal plants, which aren't measurements", "That all-coal car comes to " + (100 - F("cap_less")) + " to " + (100 + F("cap_more")) + "% of the Brio's", LX, 708, word("cleaner.4", "close", -0.1), null, { w: 1660, cls: "coral" });
    src(t0, t1, "ICCT, 2023; ESDM's Handbook and caps, via Kontan; our sum · the limits cover the plant, not mining or shipping the coal · the high ends scale up making the car with its energy");
  }
  {
    // does the battery cancel it out?
    const t0 = at("cleaner.5", -0.3), t1 = at("cleaner.6", -0.3), tB = word("cleaner.5", "grams", -0.5), X0 = 110, K = 2.9;
    const CL = model("cell", { x: 0, z: 0, rot: -24, scale: 2.3, on: 0 }, t0, t1);
    shot(t0, t1, { tx: 0, ty: 1.2, tz: 0, dist: 16, az: -14, el: 16, shiftX: 0.3, shiftY: -0.03 }, { az: 4 });
    growIn(CL, t0 + 0.2);
    const m = scene(t0, t1), g = layer(t0, t1);
    ask(m, "Does the battery cancel the saving?", "No: it's already counted.", LX, 106, t0 + 0.1, word("cleaner.5", "No", -0.2), null, { cls: "good", w: 900 });
    hero(m, LX, 296, String(F("batt_g")) + " g", { pre: "Making it, small car", sub: "of climate-warming gas for every kilometre", color: "accent", size: 110, w: 660 }, tB, null);
    const Y = 610;
    say(g, X0, Y - 26, "The small petrol car's whole " + F("g_petrol") + " g, on the same scale: the battery is about " + Math.round(F("batt_of")) + "% of it", "row", "start", tB + 0.6);
    hb(g, X0, Y, F("g_petrol") * K, 44, "gas", tB + 0.7, 0.9, { sparks: 2 });
    hb(g, X0, Y + 62, F("batt_g") * K, 44, "cy", tB + 1.5, 0.4, { plain: true });
    say(g, X0, Y + 150, "The council's figure is for LFP batteries made in China", "row", "start", tB + 1.9);
    src(t0, t1, "ICCT, 2023");
  }
  {
    // the lead shrinks with a dirtier grid and a bigger car
    const { t0, t1 } = inShort("cleaner.6", { y: 220, w: 880, size: 60, em: ["cleaner", "than", "petrol.", "lead.", "size."] });
    const g = layer(t0, t1, "cut"), X0 = 1090, K = 15, H = 46, tA = word("cleaner.6", "dirtier", -0.2);
    say(g, X0, 280, "How much less gas than the Brio", "head", "start", tA - 0.2);
    [["Small car, 2024 grid", F("frozen_w") + "%", F("frozen_w"), F("frozen_w"), "cy"], ["Small car, all coal", F("coal_w") + "%", F("coal_w"), F("coal_w"), "steel"], ["Brio's size, 2024 grid", F("scaled_frozen") + " to " + F("frozen_s") + "%", F("scaled_frozen"), F("frozen_s"), "cy"], ["Brio's size, all coal", F("scaled_coal") + " to " + F("coal_s") + "%", F("scaled_coal"), F("coal_s"), "steel"]].forEach(([n, v, lo, hi, cls], i) => {
      const y = 350 + i * 108, t = tA + i * 0.28;
      say(g, X0, y - 24, n + ": " + v, "lbl2 ink", "start", t);
      hb(g, X0, y, lo * K, H, cls, t, 0.5, { plain: true });
      if (hi > lo) on(block(g, X0 + lo * K, y, (hi - lo) * K, H, "range"), t + 0.5, null, { in: 0.3 });     // a range stays a range, as in the chart before it
    });
    src(t0, t1, "ICCT, 2023; ESDM's Handbook; our sum · on the council's figures for each fuel");
  }

  // ═════════════ 7 · what it costs to fill up ═════════════
  {
    // the bill as stacks of money: one block is Rp 10,000; each car beside its stack
    const t0 = at("bill.1", -0.3), t1 = at("bill.2", -0.3), BK = 10000, BH = 0.42, GP = 0.05, m = scene(t0, t1);
    const tV = word("bill.1", "home", -0.3), tW = word("bill.1", "Wuling", -0.2), tP = word("bill.1", "Brio", -0.2), tM = word("bill.1", "Pertalite", 0.3);
    const XS = [-8.4, -0.4, 7.6], VAL = [F("home_100"), F("pertalite_100"), F("pertamax_100")], TS = [tW, tP, tM], SX = 2.7;
    const stacks = VAL.map((v, i) => addU({ kind: "stack", n: v / BK, x: XS[i] + SX, z: 0, size: 2.2, blockH: BH, gap: GP, style: i ? "amber" : "cyan", show: 0 }, t0, t1));
    const PH = [["t-wuling", 3.7, 2.52], ["t-brio", 4.4, 2.41], ["t-brio", 4.4, 2.41]].map(([a, w, h], i) => addU({ kind: "photo", a, cut: true, x: XS[i] - 1.2, z: 0.7, w, h, tilt: 8, on: 0, bright: 1.1 }, t0, t1));
    shot(t0, t1, { tx: 0, ty: 2.5, tz: 0, dist: 31, az: -8, el: 12, shiftY: 0.05 }, { az: 4, dist: 30 }, { fout: 0.3 });
    stacks.forEach((st, i) => { tl.to(PH[i], { on: 1, duration: 0.5 }, TS[i] - 0.2); tl.to(st, { show: st.n, duration: Math.min(1.3, 0.2 * st.n + 0.3), ease: "none" }, TS[i]); });
    const top = (v) => (v / BK) * (BH + GP);
    lab("<small>Wuling, at home</small>Rp " + nf(VAL[0]), XS[0] + SX, top(VAL[0]), 0, tW + 0.5, t1 - 0.05, "lab34", { w: 300, dy: -92 });
    lab("<small>Honda Brio, on Pertalite</small>Rp " + nf(VAL[1]) + "<em>about " + r1(F("km_l")) + " km a litre</em>", XS[1] + SX, top(VAL[1]), 0, tP + 0.7, t1 - 0.05, "amber lab34", { w: 420, dy: -116 });
    lab("<small>Honda Brio, on Pertamax</small>Rp " + nf(VAL[2]), XS[2] + SX, top(VAL[2]), 0, tM + 0.9, t1 - 0.05, "amber lab34", { w: 350, dy: -92 });
    ask(m, "Will it really save me money?", "To run it, yes.", LX, 108, t0 + 0.1, word("bill.1", "To", -0.2), null, { cls: "good", w: 700 });
    tag(m, "The bill", "To go 100 km: one block is Rp " + nf(BK), 1000, 108, tV, null, { w: 760 });
    means(m, "The money that takes the Brio 100 km takes the Wuling about " + F("same_money_km") + " km", LX, 760, word("bill.1", "That", -0.1), null, { w: 1400 });
    tag(m, "Home connections are sized in volt-amperes (VA)", "Here, on a " + nf(F("va_small")) + " VA connection", 1000, 196, tV, null, { w: 760 });
    src(t0, t1, "ICCT, 2023; tariff list via Kompas TV; pump prices via Okezone, November 2026; our sum · energy only · Photos: Andra Febrian, Wilzz99, CC BY-SA 4.0");
  }
  {
    // the odd part: per unit the socket costs more; the saving is all in using less
    const t0 = at("bill.2", -0.3), t1 = at("bill.3", -0.3), m = scene(t0, t1, "push"), g = layer(t0, t1, "push"), X0 = 110, K = 0.62, H = 76;
    const tO = word("bill.2", "odd", -0.3), tU = word("bill.2", "energy", -0.2), tP = word("bill.2", "Pertalite", -0.3), tS = word("bill.2", "saving", -0.3), tY = word("bill.2", "year", -1.4);
    headline(m, "Unit for unit, *your socket costs more*", LX, 104, { size: 64, w: 1500, accent: COL.hot, step: 0.05 }, tO, null);
    say(g, X0, 212, "Rupiah for one kilowatt-hour of energy", "head", "start", tU);
    tag(m, "", "From your socket", X0, 226, tU, null, {});
    hb(g, X0, 290, F("rp_socket") * K, H, "cy", tU + 0.1, 1.0); say(g, X0 + F("rp_socket") * K + 30, 346, "Rp " + nf(F("rp_socket")), "mid cy", "start", tU + 1.0);
    tag(m, "", "As Pertalite, at Rp " + nf(F("pump_pertalite")) + " a litre", X0, 376, tP, null, { cls: "amber", w: 900 });
    const rpP = Math.round(F("rp_pertalite") / 100) * 100;
    hb(g, X0, 440, F("rp_pertalite") * K, H, "gas", tP + 0.1, 1.0); say(g, X0 + F("rp_pertalite") * K + 30, 496, "about Rp " + nf(rpP), "mid amber", "start", tP + 1.0);
    tag(m, "", "The whole saving comes from using less of it", X0, 562, tS, null, { w: 1000 });
    hero(m, LX, 610, "Rp " + r1(F("saved_year")) + " million", { sub: "saved in a year's " + nf(F("km_year")) + " km, against Pertalite", color: "good", size: 92, w: 860 }, tY, null);
    const tD = word("bill.2", "every", -0.5);
    means(m, "About Rp " + nf(F("saved_day")) + " every day: a simple lunch", 1190, 628, tD, null, { w: 640 });
    things(g, "plate", 1010, 590, 160, 1, 1, "gas", "gas", tD + 0.2, null);
    src(t0, t1, "Tariff list via Kompas TV; pump prices via Okezone, November 2026; US EPA's energy per litre; ICCT; our sum");
  }
  {
    // two things shrink it
    const t0 = at("bill.3", -0.3), t1 = at("bill.4", -0.3), m = scene(t0, t1, "push"), g = layer(t0, t1, "push"), X0 = 110, K = 1500 / F("pertalite_100"), Y = 520, H = 84;
    const tA = word("bill.3", "connection", -0.5), tB = word("bill.3", "small", -0.5), tC = word("bill.3", "size", -0.6), tD = word("bill.3", String(Math.round(F("s_big_of"))), -0.3);
    headline(m, "Two things *shrink that*", LX, 300, { size: 76, accent: COL.hot, step: 0.05 }, t0 + 0.1, tC - 0.2);
    tag(m, "One", "The " + nf(F("va_rec")) + " VA connection PLN recommends comes with a higher rate<em>PLN's home-charging package: " + F("night_pct") + "% off from " + F("night_from") + " to " + F("night_to") + ", until " + F("night_until") + "</em>", LX, 112, tA, null, { w: 840, cls: "amber" });
    tag(m, "Two", "The Wuling is small", 1040, 112, tB, null, { w: 700, cls: "amber" });
    car(m, "wuling", 1040, 190, 280, word("bill.3", "Wuling", -0.2), tC - 0.2);
    tag(m, "", "To go 100 km", LX, 330, tC - 0.2, null, {});
    tag(m, "", "Honda Brio, on Pertalite", X0, Y + H + 14, tC, null, { cls: "amber" });
    { const rl = svgEl("rect", { x: X0, y: Y + H, width: F("pertalite_100") * K, height: 6, rx: 3, class: "bar gas" }, g); on(rl, tC - 0.2, null, { in: 0.3 }); }
    hb(g, X0, Y, F("pertalite_100") * K, H, "track", tC - 0.2, 0.6, { plain: true });
    say(g, X0 + F("pertalite_100") * K, Y + H + 52, "Rp " + nf(F("pertalite_100")), "mid amber", "end", tC);
    hb(g, X0, Y, F("s_home") * K, H, "cy", tC + 0.1, 1.0);
    const rb = block(g, X0 + F("s_home") * K, Y, (F("s_big") - F("s_home")) * K, H, "range"); on(rb, tC + 0.9, null, { in: 0.3 });
    tag(m, "A car the Brio's size, estimated from US twins", "Rp " + nf(F("s_home")) + " to " + nf(F("s_big")), X0, Y - 92, tC + 0.5, null, { w: 900 });
    const pc = "<b class='big-pc'>" + Math.round(F("s_home_pct") * 100) + "% to " + Math.round(F("s_big_pct") * 100) + "%</b> of Pertalite's cost";
    tag(m, "", pc, X0 + F("s_big") * K + 44, Y + 18, tC + 1.0, null, { w: 760 });
    means(m, "At the higher rate: about " + Math.round(F("s_big_of")) + "% of the bill at the pump", X0, 690, tD, null, { w: 1200 });
    src(t0, t1, "ICCT, 2023; fueleconomy.gov; tariff list via Kompas TV; pump prices via Okezone, November 2026; Liputan6; our sum");
  }
  {
    // all of that is energy only: the two list prices, and what the sums leave out
    const t0 = at("bill.4", -0.3), t1 = at("bill.5", -0.3), m = scene(t0, t1, "push"), tP = word("bill.4", "listed", -0.3), tC = word("bill.4", "cheapest", -0.3), gd = 500;
    tag(m, "All of this is energy only", "It leaves out the car itself", LX, 110, t0 + 0.2, null, { w: 800 });
    car(m, "wuling", LX, gd - 370 / ASP.wuling, 370, t0 + 0.2, null, { from: -60 });
    car(m, "brio", 1000, gd - 460 / ASP.brio, 460, tC, null);
    hero(m, LX, gd + 16, "Rp " + F("air_price") + " million", { pre: "Wuling Air EV, listed from about", color: "accent", size: 84, w: 820 }, tP, null);
    hero(m, 1000, gd + 16, "Rp " + Math.round(F("brio_price")) + " million", { pre: "Honda Brio, listed from about", color: "hot", size: 84, w: 800 }, tC, null);
    means(m, "About Rp " + F("price_gap") + " million more up front: about 6 years of that saving, for this pair<em>A BYD Atto 1, from Rp " + F("atto_lo_m") + " million, with a Brio-size car's saving: about 4½ to 5 years. Not counted: tax (Jakarta waives it for electric cars), insurance, servicing, a new battery, resale. Wuling's Aira EV, a different model: from Rp " + F("aira_lo_m") + " million, below the Brio; the council's figures don't cover it</em>", LX, 672, word("bill.4", "That's", -0.1), null, { w: 1500 });
    src(t0, t1, "Otosia, October 2026: Air EV Lite · Honda Indonesia, November 2026: Brio Satya S M/T, on the road in Jakarta · Photos: Andra Febrian, Wilzz99, CC BY-SA 4.0");
  }
  {
    const { t0, t1 } = inShort("bill.5", { y: 250, w: 800, size: 62, em: ["cheaper", "dearer", "Aira,"] });
    const g = layer(t0, t1, "cut"), X0 = 1000, KR = 680 / F("pertalite_100"), KB = 680 / F("air_price"), H = 42, tR = t0 + 0.4, tB = word("bill.5", "dearer", -0.2), tA = word("bill.5", "Aira", -0.2);
    const rw = (y, txt, w, cls, t) => { say(g, X0, y - 22, txt, "lbl2 ink", "start", t); hb(g, X0, y, w, H, cls, t, 0.5, { plain: true }); };
    say(g, X0, 138, "To run: 100 km", "head", "start", tR - 0.1);
    rw(198, "Wuling, at home: Rp " + nf(F("home_100")), F("home_100") * KR, "cy", tR);
    rw(296, "Brio, on Pertalite: Rp " + nf(F("pertalite_100")), F("pertalite_100") * KR, "gas", tR + 0.3);
    say(g, X0, 410, "To buy: listed from about", "head", "start", tB - 0.1);
    rw(470, "Wuling Air EV: Rp " + F("air_price") + " million", F("air_price") * KB, "cy", tB);
    rw(568, "Honda Brio: Rp " + Math.round(F("brio_price")) + " million", F("brio_price") * KB, "gas", tB + 0.3);
    rw(666, "Wuling Aira EV, a different model: Rp " + F("aira_lo_m") + " million", F("aira_lo_m") * KB, "cy", tA);
    src(t0, t1, "ICCT; Kompas TV; Okezone; Otosia; Honda Indonesia; our sum · energy only");
  }

  // ═════════════ 8 · can your house take it? ═════════════
  {
    const t0 = at("house.1", -0.5), t1 = at("house.2", -0.3);
    model("house", { x: 0, z: 0, rot: 22, scale: 1.8, on: 1, drop: 0, panels: 0 }, t0, t1);
    shot(t0, t1, { tx: 0, ty: 1.3, tz: 0, dist: 20, az: 24, el: 14, shiftX: 0.26, shiftY: 0.0 }, { az: 8, dist: 19 }, { fin: 0.5, fout: 0.35 });
    const m = scene(t0, t1);
    kinetic(m, "house.1", { x: LX, y: 240, w: 840, size: 80, em: ["plug", "not", "yet."] });
  }
  {
    // the connections PLN's household customers have, and what the cable needs
    const t0 = at("house.2", -0.3), t1 = at("house.3", -0.3), m = scene(t0, t1, "push"), g = layer(t0, t1, "push");
    const R = D.va_rows, X0 = 110, BW = 158, GAP = 34, YB = 730, K = 12, xOf = (i) => X0 + i * (BW + GAP), tB = at("house.2", 0.1), tP = word("house.2", "percent", -0.6), tC = word("house.2", "cable", -0.3);
    svgEl("line", { x1: X0 - 8, x2: xOf(4) + BW + 8, y1: YB, y2: YB, class: "ax" }, g);
    tag(m, "PLN's household customers", "Millions, by the size of their connection", LX, 112, t0 + 0.2, null, { w: 760 });
    R.forEach((r, i) => {
      const h = r[1] * K, x = xOf(i), cl = i < 3 ? "gas" : "cy", b = block(g, x, YB - h, BW, h, cl, { depth: 16 });
      V.origin(b, (x + BW / 2) + " " + YB); tl.fromTo(b, { scaleY: 0 }, { scaleY: 1, duration: 0.8, ease: "power3.out" }, tB + i * 0.18);
      say(g, x + BW / 2 + 8, YB - h - 30, r1(r[1]), "val", "middle", tB + i * 0.18 + 0.5);
      say(g, x + BW / 2, YB + 40, r[0], "lbl2 ink", "middle", tB + i * 0.18);
    });
    const xL = xOf(3) - GAP / 2, ln = svgEl("line", { x1: xL, x2: xL, y1: 300, y2: YB + 56, class: "zero" }, g); on(ln, tC, null, { in: 0.4 });
    tag(m, "The slow cable that comes with the car", "needs at least " + nf(F("cable_w")) + " VA", xL + 16, 290, tC + 0.2, null, { w: 490 });
    hero(m, 1190, 196, Math.round(F("upto1300") * 100) + "%", { sub: "of all PLN homes, not only car owners, are on " + nf(F("va1300")) + " VA or less", color: "hot", size: 118, w: 620 }, tP, null);
    // a connection as the pipe into the house: as wide as its volt-amperes
    const tPi = word("house.2", "Think", -0.2), PX = 1190, PL = 300, PY = 534, pK = 0.05, pipe = (y, va, cl, txt, t) => { const h = va * pK, p = svgEl("g", {}, g);
      svgEl("rect", { x: PX, y, width: PL, height: h, fill: "url(#pipe-" + cl + ")" }, p); svgEl("ellipse", { cx: PX + PL, cy: y + h / 2, rx: h * 0.2, ry: h / 2, fill: cl === "gas" ? "#7A4C14" : "#0E5365" }, p); svgEl("ellipse", { cx: PX, cy: y + h / 2, rx: h * 0.2, ry: h / 2, fill: "#0A0E14", stroke: cl === "gas" ? "#FFD08A" : "#9BEAF7", "stroke-width": 3 }, p); on(p, t, null, { x: -16, in: 0.4 });
      say(g, PX + PL + 44, y + h / 2 + 9, txt, "lbl2 ink", "start", t + 0.1); };
    means(m, "Think of the water pipe into your house: for " + Math.round(F("upto1300") * 100) + "% of homes, it's too narrow", 1190, 436, tPi, null, { kicker: "", w: 640 });
    pipe(PY, F("va1300"), "gas", nf(F("va1300")) + " VA", tPi + 0.3); pipe(PY + 86, F("cable_w"), "cy", nf(F("cable_w")) + " VA: the cable", tPi + 0.7);
    src(t0, t1, "CNBC Indonesia, figures reported " + F("va_as_of") + "; Wuling; ICCT; Titantek");
  }
  {
    // what PLN recommends, who has it, what moving up costs
    const t0 = at("house.3", -0.3), t1 = at("house.4", -0.3), m = scene(t0, t1, "push"), g = layer(t0, t1, "push");
    const tR = word("house.3", "recommends", -0.4), tI = tR + 1.0, tC = word("house.3", "homes", -0.6), tM = word("house.3", "Moving", -0.2);
    logo(m, "pln", LX, 118, 44, 60, tR, null);
    hero(m, LX, 190, nf(F("va_rec")) + " VA", { pre: "PLN recommends at least", color: "hot", size: 110, w: 860 }, tR, null);
    tag(m, "", "One installer's size for a " + F("wall_kw") + " kW wall charger", LX, 390, tI, null, { w: 800 });
    hero(m, LX, 510, "Rp " + r1(F("upgrade_m")) + " million", { pre: "Moving from " + nf(F("va1300")) + " to " + nf(F("va_rec")) + " VA, normally", sub: "about eleven months of the saving at that connection's higher rate: about Rp " + r1((F("pertalite_100") - F("big_100")) * F("km_year") / 100 / 1e6) + " million a year", color: "accent", size: 92, w: 900 }, tM, null);
    const N = 1000, COLS = 40, ST = 17, GX = 1110, GY = 250, nLit = Math.round(F("r3_share") * 1000), R = V.rng(20261104), lit = new Set();
    while (lit.size < nLit) lit.add(Math.floor(R() * N));
    tag(m, "PLN's household customers, " + F("r3_year") + " · each dot: 0.1%", "about " + dec(F("r3_share") * 100, 1) + "% are on " + nf(F("r3_va")) + " VA or more", GX, 116, tC, null, { w: 700 });
    for (let i = 0; i < N; i++) { const c = svgEl("circle", { cx: GX + (i % COLS) * ST, cy: GY + Math.floor(i / COLS) * ST, r: lit.has(i) ? 7 : 5.5, class: lit.has(i) ? "unit-lit" : "unit-dim" }, g); if (lit.has(i)) on(c, tC + 1.0, null, { in: 0.4 }); }
    const dots = g.querySelectorAll(".unit-dim"); on(dots, tC - 0.1, null, { in: 0.5 });
    src(t0, t1, "Kompas; Titantek; PLN Statistics 2025, table 14; detikFinance");
  }
  {
    // how long it takes
    const t0 = at("house.4", -0.3), t1 = at("house.5", -0.3), m = scene(t0, t1, "push"), g = layer(t0, t1, "push"), X0 = 470, K = 50;
    const tA = word("house.4", "slow", -0.8), tW = word("house.4", "Wuling", -0.8), Y1 = 270, Y2 = 540, H = 84, xOf = (h) => X0 + h * K;
    tag(m, "How long does it take?", "On the slow cable that comes with the car", LX, 112, t0 + 0.1, null, { w: 900 });
    [0, 6, 12, 18, 24].forEach((h) => { const l = svgEl("line", { x1: xOf(h), x2: xOf(h), y1: 228, y2: 650, class: "gridl" }, g); on(l, t0 + 0.3, null); say(g, xOf(h), 696, h + " h", "tick strong", "middle", t0 + 0.4); });
    car(m, "atto1", LX, Y1 - 60, 320, tA - 0.4, null, { from: -50 });
    tag(m, "", "A full BYD Atto 1", X0, Y1 - 58, tA, null, {});
    hb(g, X0, Y1, F("atto_lo") * K, H, "cy", tA + 0.1, 1.3);
    const rA = block(g, xOf(F("atto_lo")), Y1, (F("atto_hi") - F("atto_lo")) * K, H, "range"); on(rA, tA + 1.3, null, { in: 0.3 });
    say(g, X0, Y1 + H + 36, "so it may not finish overnight", "lbl2 ink", "start", word("house.4", "overnight", -0.8));
    say(g, xOf(F("atto_hi")) + 30, Y1 + 58, F("atto_lo") + " to " + F("atto_hi") + " hours", "mid cy", "start", tA + 1.4);
    car(m, "wuling", 140, Y2 - 70, 240, tW - 0.4, null, { from: -50 });
    tag(m, "", "A day's " + F("km_day") + " km in the Wuling", X0, Y2 - 58, tW, null, {});
    hb(g, X0, Y2, F("portable_hours") * K, H, "gas", tW + 0.1, 0.8);
    say(g, xOf(F("portable_hours")) + 30, Y2 + 58, "about 2½ hours", "mid amber", "start", tW + 0.8);
    say(g, 1010, Y2 + 56, "plug in after dinner, done before you sleep", "lbl2 ink", "start", word("house.4", "plug", -0.2));
    // the Wuling plugged in: beside those words, a battery sign with a charging bolt, filling from "plug" to "done" (the owner, 2026-11-06)
    { const tPl = word("house.4", "plug", -0.25), tDn = word("house.4", "done", -0.1), BX = 1590, BY = 566, BW = 168, BH = 60, bt = svgEl("g", {}, g);
      const k = BH / 40, cx = BX + BW / 2, cy = BY + BH / 2, I = 7;
      svgEl("rect", { x: BX, y: BY, width: BW, height: BH, rx: 11, fill: "#0B141D", stroke: "#9FDBE8", "stroke-width": 3 }, bt);
      svgEl("rect", { x: BX + BW + 2, y: BY + BH * 0.28, width: 10, height: BH * 0.44, rx: 3, fill: "#9FDBE8" }, bt);
      const fl = svgEl("rect", { x: BX + I, y: BY + I, width: 16, height: BH - 2 * I, rx: 6, fill: "url(#face-cy)" }, bt);
      const bolt = svgEl("polygon", { points: [[5, -16], [-10, 3], [0, 3], [-5, 16], [11, -4], [1, -4]].map(([x, y]) => (cx + x * k).toFixed(1) + "," + (cy + y * k).toFixed(1)).join(" "), fill: "#FFFFFF", stroke: "#0B141D", "stroke-width": 2 }, bt);
      on(bt, tPl - 0.2, null, { y: 8, in: 0.35 });
      tl.fromTo(fl, { attr: { width: 16 } }, { attr: { width: BW - 2 * I }, duration: tDn - tPl, ease: "power1.inOut", immediateRender: false }, tPl);
      tl.fromTo(bolt, { opacity: 0.35 }, { opacity: 1, duration: 0.28, repeat: 4, yoyo: true, ease: "sine.inOut", immediateRender: false }, tPl); }     // (an even repeat: it ends lit)
    say(g, 1010, Y2 + 90, "on " + nf(F("cable_w")) + " VA, with other big appliances off", "row", "start", word("house.4", "plug", -0.2));
    tag(m, "No bigger connection?", "A public charger: about Rp " + nf(F("public_100")) + " to go 100 km, plus a service fee", LX, 736, word("house.4", "hours", 0.2, 2), null, { w: 1500, cls: "means" });
    src(t0, t1, "detikOto: one reviewer's reckoning · ICCT; our sum at the cable's 2.2 kW; PLN; ESDM · Photos: User3204, Andra Febrian, CC BY-SA 4.0");
  }
  {
    // the pipe, once more: as wide as its volt-amperes
    const { t0, t1 } = inShort("house.5", { y: 250, w: 860, size: 68, em: ["bigger", "connection"], accent: "#A79BFF" });
    const g = layer(t0, t1, "cut"), PX = 1120, PL = 380, pK = 0.05, tA = t0 + 0.5, m2 = scene(t0, t1, "cut");
    const pipe = (y, va, cl, txt, t) => { const h = va * pK, p = svgEl("g", {}, g);
      svgEl("rect", { x: PX, y, width: PL, height: h, fill: "url(#pipe-" + cl + ")" }, p); svgEl("ellipse", { cx: PX + PL, cy: y + h / 2, rx: h * 0.2, ry: h / 2, fill: cl === "gas" ? "#7A4C14" : "#0E5365" }, p); svgEl("ellipse", { cx: PX, cy: y + h / 2, rx: h * 0.2, ry: h / 2, fill: "#0A0E14", stroke: cl === "gas" ? "#FFD08A" : "#9BEAF7", "stroke-width": 3 }, p); on(p, t, null, { x: -16, in: 0.4 });
      say(g, PX + PL + 44, y + h / 2 + 9, txt, "lbl2 ink", "start", t + 0.1); };
    tag(m2, Math.round(F("upto1300") * 100) + "% of homes", "are on " + nf(F("va1300")) + " VA or less", PX, 268, tA - 0.2, null, { w: 640 });
    pipe(400, F("va1300"), "gas", nf(F("va1300")) + " VA", tA);
    pipe(510, F("cable_w"), "cy", nf(F("cable_w")) + " VA: the cable", tA + 0.4);
    src(t0, t1, "CNBC Indonesia; Wuling; ICCT; Titantek");
  }

  // ═════════════ 9 · what about the panels on your roof? ═════════════
  {
    const t0 = at("roof.1", -0.4), t1 = at("roof.2", -0.3), n = Math.round(F("panels"));
    const SUN = model("sun", { x: 9.2, y: 6.2, z: -3, scale: 1.0, on: 0, drop: 0, t: 0 }, t0, t1);
    tl.fromTo(SUN, { t: 0 }, { t: t1 - t0, duration: t1 - t0, ease: "none", immediateRender: false }, t0);
    model("house", { x: 6.3, z: -1.6, rot: 16, scale: 1.7, on: 1, drop: 0, panels: 0 }, t0, t1);
    const PN = []; for (let i = 0; i < n; i++) PN.push(model("solar", { x: 3.0 + i * 1.9, z: 2.6, rot: -6, scale: 1.1, on: 0, drop: 1.6 }, t0, t1));
    shot(t0, t1, { tx: 5.8, ty: 2.1, tz: 0, dist: 25, az: -14, el: 13, shiftX: 0.2, shiftY: 0.02 }, { az: 2, dist: 24 });
    const tP = word("roof.1", "four", -0.3), tI = word("roof.1", "installer's", -1.6), tA = word("roof.1", "Another", -0.2), tTh = word("roof.1", "That's", -0.2);
    tl.to(SUN, { on: 1, duration: 0.7 }, t0 + 0.3);
    PN.forEach((p, i) => growIn(p, tP + i * 0.2, 0.5));
    const m = scene(t0, t1);
    ask(m, "Can my own panels do it?", "On paper, yes.", LX, 110, t0 + 0.2, word("roof.1", "paper", -0.3), tP - 0.2, { cls: "good", w: 640 });
    tag(m, "A day's driving, on paper", "about " + n + " panels", LX, 130, tP - 0.1, null, { w: 600 });
    means(m, "About " + Math.round(F("roof_lo_of")) + " to " + Math.round(F("viva_hi_of")) + "% of the Wuling's price", LX, 620, tTh, null, { kicker: "That's", w: 760 });
    { const gR = layer(t0, t1), RY = 742, RK = 6;                         // the Wuling's price as a bar of 100, the panels' share lit
      hb(gR, LX, RY, 100 * RK, 30, "track", tTh + 0.2, 0.5, { plain: true });
      hb(gR, LX, RY, F("roof_lo_of") * RK, 30, "cy", tTh + 0.5, 0.5);
      const rr = block(gR, LX + F("roof_lo_of") * RK, RY, (F("viva_hi_of") - F("roof_lo_of")) * RK, 30, "range"); on(rr, tTh + 1.0, null, { in: 0.4 });
      say(gR, LX + 100 * RK, RY + 64, "The Wuling's price: 100%", "row", "end", tTh + 0.3); }
    hero(m, LX, 270, "Rp " + Math.round(F("roof_lo")) + " to " + Math.round(F("roof_hi")) + " million", { pre: "At one installer's price", color: "accent", size: 66, w: 700 }, tI, null);
    hero(m, LX, 450, "Rp " + F("viva_lo") + " to " + F("viva_hi") + " million", { pre: "Another estimate", color: "hot", size: 66, w: 700 }, tA, null);
    src(t0, t1, "World Bank; Suryaqua; PT ICA; VIVA; our sum", { x: LX, anchor: "start" });
  }
  {
    // the catch is the clock: one day, midnight to midnight
    const t0 = at("roof.2", -0.3), t1 = at("roof.3", -0.3), m = scene(t0, t1, "push"), g = layer(t0, t1, "push");
    const X0 = 110, K = 1700 / 24, Y = 560, H = 86, xOf = (h) => X0 + h * K, tC = word("roof.2", "clock", -0.3), tP = word("roof.2", "Panels", -0.2), tD = word("roof.2", "So", -0.3), tN = tD + 1.2; void tN;
    const hFrom = parseFloat(D.solar.hours_from), hTo = parseFloat(D.solar.hours_to);
    headline(m, "The catch is *the clock*", LX, 108, { size: 72, accent: COL.hot, step: 0.05 }, tC, null);
    const dayBg = block(g, X0, Y, 24 * K, H, "day", { tone: ["#0D1B38", "#1B2C52", "#070F22"] }); on(dayBg, t0 + 0.2, null);
    const lit = block(g, xOf(6), Y, 12 * K, H, "day", { tone: ["#274468", "#3D608A", "#16304E"] }); on(lit, t0 + 0.3, null);
    const arc = svgEl("path", { d: "M" + xOf(6) + " " + Y + "Q" + xOf(12) + " " + (Y - 500) + " " + xOf(18) + " " + Y, class: "sun-arc" }, g); draw(arc, t0 + 0.4, 2.2, "sine.inOut");
    const sun = svgEl("circle", { cx: xOf(6), cy: Y, r: 26, fill: "#FFD27A", filter: "url(#f-glow)" }, g);
    const sq = (k) => { const a = xOf(6), b = xOf(12), c = xOf(18), u = 1 - k; return [u * u * a + 2 * u * k * b + k * k * c, u * u * Y + 2 * u * k * (Y - 500) + k * k * Y]; };
    on(sun, t0 + 0.4, null, { in: 0.4 });
    for (let i = 0; i < 20; i++) { const p = sq((i + 1) / 20); tl.to(sun, { attr: { cx: p[0].toFixed(1), cy: p[1].toFixed(1) }, duration: (t1 - t0 - 0.8) / 20, ease: "none" }, t0 + 0.4 + (i * (t1 - t0 - 0.8)) / 20); }
    const pb = block(g, xOf(hFrom), Y, (hTo - hFrom) * K, H, "gas"); grow(pb, xOf(hFrom), Y + H / 2, tP, 0.9, "x");
    // the band as a row of panels (faint cell lines), and a glint that runs along it under the sun from 9 to 3: the sun moving
    // over the panels (the owner, 2026-11-06). The sun's x moves evenly with time along its arc, so the glint follows it in one tween
    { const gc = V.clip(svgEl("g", {}, g), [xOf(hFrom), Y, (hTo - hFrom) * K, H], 0), tCl = tP + 0.9, sunAt = (h) => t0 + 0.4 + ((h - 6) / 12) * (t1 - t0 - 0.8);
      for (let x = xOf(hFrom) + K / 2; x < xOf(hTo) - 2; x += K / 2) svgEl("line", { x1: x, x2: x, y1: Y, y2: Y + H, stroke: "#8A5A18", "stroke-width": 1.5, opacity: 0.45 }, gc);
      svgEl("line", { x1: xOf(hFrom), x2: xOf(hTo), y1: Y + H / 2, y2: Y + H / 2, stroke: "#8A5A18", "stroke-width": 1.5, opacity: 0.45 }, gc);
      const gl = svgEl("ellipse", { cx: xOf(hFrom), cy: Y + H / 2, rx: 70, ry: 60, fill: "url(#roof-glint)", opacity: 0 }, gc);
      if (!$("#roof-glint")) { const rg = svgEl("radialGradient", { id: "roof-glint" }, $("#fx defs")); [[0, 0.95], [0.45, 0.5], [1, 0]].forEach(([o, a]) => svgEl("stop", { offset: o, "stop-color": "#FFF7DD", "stop-opacity": a }, rg)); }
      on(gc, tCl, null, { in: 0.4 });
      const a9 = Math.max(tCl, sunAt(hFrom)), a3 = sunAt(hTo);
      tl.fromTo(gl, { attr: { cx: xOf(6 + (12 * (a9 - t0 - 0.4)) / (t1 - t0 - 0.8)) } }, { attr: { cx: xOf(hTo) }, duration: a3 - a9, ease: "none", immediateRender: false }, a9);
      tl.to(gl, { opacity: 1, duration: 0.4 }, a9); tl.to(gl, { opacity: 0, duration: 0.5 }, a3 - 0.3);
      g.insertBefore(gc, pb.nextSibling); }
    say(g, xOf((hFrom + hTo) / 2), Y + 56, "Panels productive", "lbl2 ink", "middle", tP + 0.8).style.setProperty("fill", "#2A1A00");
    [[0, "midnight"], [6, "6 am"], [hFrom, "9 am"], [12, "noon"], [hTo, "3 pm"], [18, "6 pm"], [24, "midnight"]].forEach(([h, t], i) => say(g, xOf(h), Y + H + 40, t, "tick strong", i === 0 ? "start" : i === 6 ? "end" : "middle", t0 + 0.4));
    tag(m, "", "From about 9 to 3, by one installer's reckoning", xOf(hFrom) - 70, Y - 76, tP + 0.3, tD - 0.2, { w: 620 });
    say(g, xOf(21), Y + 56, "Night", "lbl2", "middle", t0 + 0.5); say(g, xOf(3), Y + 56, "Night", "lbl2", "middle", t0 + 0.5);
    tag(m, "", "If your car is out by day, the sun and the car miss each other", LX, 250, tD + 0.2, null, { w: 440, cls: "means" });
    src(t0, t1, "One installer's reckoning");
  }
  {
    // no credit for what goes back
    const t0 = at("roof.3", -0.3), t1 = at("roof.4", -0.3);
    model("house", { x: -3.6, z: 0, rot: 18, scale: 1.5, on: 1, drop: 0, panels: 1 }, t0, t1);
    model("pylon", { x: 5.4, z: -0.4, on: 1, drop: 0 }, t0, t1);
    const FL = addU({ kind: "flow", pts: [[-1.9, 1.9, 0.2], [0.8, 2.6, 0], [4.45, 3.4, -0.4]], color: "amber", n: 7, speed: 0.4, t: 0, on: 1 }, t0, t1);
        tl.fromTo(FL, { t: 0 }, { t: t1 - t0, duration: t1 - t0, ease: "none", immediateRender: false }, t0);
    shot(t0, t1, { tx: 0.8, ty: 1.9, tz: 0, dist: 19, az: -10, el: 12, shiftY: 0.05 }, { az: 4 }, { fin: 0.5, fout: 0.35 });
    lab("Rp 0 on your bill", 0.9, 2.7, 0.4, word("roof.3", "isn't", -0.2), t1 - 0.05, "promise", { w: 360, dy: -118 });
    const m = scene(t0, t1);
    tag(m, "Since " + F("rule_year"), "Power your panels send to the grid isn't counted on your bill<em>New applications: January or July only, within a quota</em>", LX, 112, t0 + 0.2, null, { w: 1000, cls: "amber" });
    tag(m, "", "So spare power at noon can't pay for charging at night", LX, 300, word("roof.3", "spare", -0.3), null, { w: 760, cls: "means" });
    src(t0, t1, "ESDM Regulation 2/2024; Bloomberg Technoz");
  }
  {
    // at night, a battery; then the conclusion over the same house
    const t0 = at("roof.4", -0.3), t1 = END("roof") + 0.1, tC = at("roof.5", -0.3);
    const SUN = model("sun", { x: 5.2, y: 5.6, z: -3, scale: 0.9, on: 0, drop: 0, t: 0 }, t0, t1);
    tl.fromTo(SUN, { t: 0 }, { t: t1 - t0, duration: t1 - t0, ease: "none", immediateRender: false }, t0);
    tl.to(SUN, { on: 1, duration: 0.8 }, word("roof.5", "daylight", -0.6));
    model("house", { x: 0, z: -1, rot: 16, scale: 1.6, on: 1, drop: 0, panels: 1 }, t0, t1);
    model("ev", { x: 3.6, z: 1.8, rot: -16, scale: 0.72, on: 1, drop: 0, paint: 0x9fb2c4 }, t0, t1);
    const tB = word("roof.4", "battery", -0.3);
    const CL = model("cell", { x: 7.8, z: 1.4, rot: -18, scale: 1.7, on: 0 }, t0, t1);
    shot(t0, t1, { tx: 3.8, ty: 1.8, tz: 0, dist: 25, az: -10, el: 13, shiftX: 0.22, shiftY: 0.02 }, { az: 2 }, { fin: 0.5, fout: 0.35 });
    growIn(CL, tB);
    const m = scene(t0, tC);
    hero(m, LX, 240, "Rp " + Math.round(F("batt_lo")) + " to " + Math.round(F("batt_hi")) + " million", { pre: "A battery: a power bank for the house", sub: "more, to store one day's driving", color: "accent", size: 66, w: 880 }, tB, null);
    src(t0, tC, "Builder.id; our sum");
    inShort("roof.5", { y: 190, w: 780, size: 60, em: ["home", "daylight.", "grid"], accent: "#FFD27A" });
  }

  // ═════════════ 10 · what's in the battery? ═════════════
  {
    const t0 = at("battery.1", -0.4), t1 = at("battery.2", -0.3);
    const RING = addU({ kind: "donut", x: 0, y: 3.3, z: 0, r: 2.5, w: 0.86, h: 0.7, share: F("ni_share"), k: 0, tilt: 8, rot: -14, on: 0, style: "amber" }, t0, t1);
    shot(t0, t1, { tx: 0, ty: 3.2, tz: 0, dist: 17, az: -22, el: 9, shiftX: 0.2 }, { az: 4, dist: 16 });
    tl.to(RING, { on: 1, duration: 0.7, ease: "back.out(1.4)" }, t0 + 0.1);
    const tN = word("battery.1", "mined", -0.5), tQ = word("battery.1", "your", -0.5), tU = word("battery.1", "Some", -0.2);
    tl.to(RING, { k: 1, duration: 1.5, ease: "power3.out" }, tN);
    const m = scene(t0, t1);
    tag(m, "", "Some electric-car batteries use nickel", LX, 110, tU, null, { w: 760 });
    hero(m, LX, 170, Math.round(F("ni_share") * 100) + "%", { pre: F("ni_year"), sub: "of the world's nickel, mined in Indonesia", color: "hot", size: 150, w: 640 }, tN, null);
    headline(m, "Is it in *your car?*", LX, 540, { size: 76, accent: COL.accent, step: 0.05 }, tQ, null);
    src(t0, t1, "US Geological Survey");
  }
  {
    // an LFP cell: lithium, iron, phosphate; no nickel
    const t0 = at("battery.2", -0.3), t1 = at("battery.3", -0.3), tN = word("battery.2", "percent", -0.6), tA = word("battery.2", "best", -0.3), tL = word("battery.2", "Their", -0.3), tI = tL + 1.0, BAT = addU({ kind: "battery", x: 2.6, z: -1.6, rot: -24, on: 0, open: 0, ghost: 0, gone: 0, ghostX: -3.6 }, t0, t1);
    const PA = addU({ kind: "photo", a: "t-atto", cut: true, x: -2.4, z: 2.8, w: 3.9, h: 2.39, rot: -8, tilt: 20, on: 0, bright: 1.1 }, t0, t1);
    shot(t0, t1, { tx: 0.9, ty: 1.2, tz: 0, dist: 24, az: -18, el: 20, shiftX: 0.25, shiftY: 0.02 }, { az: 2, dist: 23 });
    tl.to(BAT, { on: 1, duration: 0.7 }, t0 + 0.2);
    tl.to(PA, { on: 1, duration: 0.7 }, tA - 0.2);
    tl.to(BAT, { open: 1, duration: 1.4, ease: "power2.inOut" }, tL);
    tl.to(BAT, { ghost: 1, duration: 0.5 }, tL + 0.6);
    tl.to(BAT, { gone: 1, duration: 1.4, ease: "power1.in" }, tI + 0.2);
    lab("Lithium", 1.4, 2.2, -1.6, tL + 1.0, t1 - 0.1, "chem", { dy: -56, w: 110 });
    lab("Iron", 2.6, 2.2, -1.6, tL + 1.2, t1 - 0.1, "chem", { dy: -56, w: 56 });
    lab("Phosphate", 3.8, 2.2, -1.6, tL + 1.4, t1 - 0.1, "chem", { dy: -56, w: 124 });
    lab("Nickel: none", -0.69, 1.9, -3.06, tL + 0.9, tI + 1.5, "chem coalword", { dy: -60, w: 260 });
    const m = scene(t0, t1);
    ask(m, "Is it in my car?", "More likely not.", LX, 102, t0 + 0.1, t0 + 0.3, null, { cls: "good", w: 620 });
    hero(m, LX, 262, Math.round(F("lfp_share") * 100) + "%", { pre: "At least", sub: "of the electric cars sold here in " + F("ev_year") + " have no nickel", color: "accent", size: 100, w: 620 }, tN, null);
    tag(m, "The " + F("ev_year") + " best-seller", F("best_brand") + " " + F("best_model"), 940, 420, tA, null, { w: 300 });
    logo(m, "byd", 1190, 438, 120, 40, tA + 0.2, null);
    tag(m, "LFP", "lithium iron phosphate: iron instead of nickel", 1384, 250, tL, null, { w: 430 });
    src(t0, t1, "Gaikindo via KatadataOTO; CnEVPost; detikOto; DENZA · Photo, background removed: User3204, CC BY-SA 4.0");
  }
  {
    // so where did the nickel go?
    const t0 = at("battery.3", -0.3), t1 = at("battery.4", -0.3), m = scene(t0, t1, "push"), g = layer(t0, t1, "push"), X0 = 110, K = 16.4, Y1 = 330, Y2 = 560, H = 84, xOf = (v) => X0 + v * K;
    const tS = word("battery.3", "stainless", -0.3), tE = word("battery.3", "electric", -0.3);
    headline(m, "So where did *the nickel* go?", LX, 110, { size: 72, accent: COL.hot, step: 0.05 }, t0 + 0.1, null);
    say(g, X0, 250, "Two estimates, percent of Indonesia's nickel", "head", "start", t0 + 0.6);
    const rowR = (y, name, lo, hi, cls, nc, t) => { tag(m, "", name, X0, y - 60, t, null, { w: 700 }); on(block(g, X0, y, 100 * K, H, "track"), t - 0.2, null, { in: 0.3 }); hb(g, X0, y, lo * K, H, cls === "amber" ? "gas" : "cy", t + 0.1, 0.8, { plain: true }); const r = block(g, xOf(lo), y, (hi - lo) * K, H, "range " + cls); on(r, t + 0.8, null, { in: 0.3 }); say(g, xOf(hi) + 32, y + 58, lo + " to " + hi + "%", "mid " + nc, "start", t + 0.8); };
    rowR(Y1, "Stainless steel", F("stain_lo"), F("stain_hi"), "amber", "amber", tS);
    rowR(Y2, "Electric-car batteries", F("batt_ni_lo"), F("batt_ni_hi"), "", "cy", tE);
    means(m, "Far more of it ends up in things like kitchen sinks than in car batteries", X0, 700, word("battery.3", "far", -0.3), null, { w: 1500 });
    src(t0, t1, "CREA; CORE Indonesia, reported by Bisnis");
  }
  {
    // the ring once more: most of the world's nickel, and most likely none of it in your car
    const { t0, t1, m } = inShort("battery.4", { y: 210, w: 840, size: 64, em: ["have", "none."] });
    tag(m, "", "At least " + Math.round(F("lfp_share") * 100) + "% of the electric cars sold here in " + F("ev_year") + " have no nickel<em>" + "2026's sales, led by the Jaecoo J5 EV: battery not checked</em>", LX, 650, word("battery.4", "have", 0), null, { w: 860 });
    const RING = addU({ kind: "donut", x: 0, y: 3.3, z: 0, r: 2.5, w: 0.86, h: 0.7, share: F("ni_share"), k: 1, tilt: 8, rot: -14, on: 0, style: "amber" }, t0, t1);
    shot(t0, t1, { tx: 0, ty: 3.2, tz: 0, dist: 21, az: -22, el: 9, shiftX: 0.23, shiftY: 0.07 }, { az: 4, dist: 20.5 }, { fin: 0.5, fout: 0.35 });
    tl.to(RING, { on: 1, duration: 0.7, ease: "back.out(1.4)" }, t0 + 0.1);
    lab("<small>Mined in Indonesia, " + F("ni_year") + "</small>" + Math.round(F("ni_share") * 100) + "%", 0, 3.3, 0, t0 + 0.7, t1 - 0.05, "amber lab34", { w: 170, dy: -46 });
    src(t0, t1, "US Geological Survey; Gaikindo via KatadataOTO; CnEVPost; detikOto; DENZA; Jawa Pos", { x: LX, anchor: "start" });
  }

  const months3 = (window.__3dNo2 || {}).months || [];

  // ═════════════ 12 · the air on your street ═════════════
  {
    // the question; no exhaust, so start with a day with fewer exhausts: Sundays
    const t0 = at("street.1", -0.4), t1 = at("street.2", -0.3), m = scene(t0, t1, "push"), g = layer(t0, t1, "push");
    const tS = word("street.1", "Sundays", -0.3);
    on(box(m, "ask-q", LENS("#9fdbe8") + "<span>" + curly("Will it clean the air on my street?") + "</span>", LX, 110), t0 + 0.1, null, { y: 10, in: 0.35 });
    const days = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"], W = 225, GX = LX, Y = 470, H = 170;
    days.forEach((d, i) => {
      const x = GX + i * (W + 20), r = block(g, x, Y, W, H, "day", { depth: 16, tone: ["#1A222C", "#2C3642", "#10161E"] }); on(r, word("street.1", "exhaust", -0.4) + i * 0.05, null, { in: 0.4 });
      const tx = say(g, x + W / 2, Y + H / 2 + 14, d, "mid", "middle", word("street.1", "exhaust", -0.4) + i * 0.05);
      if (i === 6) { const lit = block(g, x, Y, W, H, "cy", { depth: 16 }); g.insertBefore(lit, tx); on(lit, tS, null, { in: 0.4 }); tl.set(tx, { fill: "#04232B" }, tS); }
    });
    tag(m, "No exhaust, so start with a day with fewer exhausts", "Jakarta's Sundays, when traffic thins out", LX, 348, word("street.1", "start", -0.3), null, { w: 1500 });
  }
  {
    // how the gas is measured: a satellite passes over Java, the real Earth below
    const tP0 = at("street.2", -0.3), tP1 = word("street.2", "weather", -0.35), dP = tP1 - tP0, A0 = -3.6, A1 = 3.6, tOn = tP0 + 0.5, alongAt = (t) => A0 + ((A1 - A0) * (t - tP0)) / (dP + 0.6);
    tl.set(ST, { lon0: 106.8, lat0: -6.2, heading: -12, alt: 824, size: 0.0034, swathKm: 2600, veil: 0.45, from: alongAt(tOn), frame: Math.max(0, months3.length - 1) }, tP0);
    tl.set(SP, { rot: 0, lookR: 0, shiftX: 0.14, shiftY: -0.14, fov: 40, sunLon: 99, sunLat: -8, clouds: 0.22, cloudShift: 0.014 }, tP0);
    tl.fromTo(SP, { on: 0 }, { on: 1, duration: 0.7, ease: "sine.out", immediateRender: false }, tP0);
    tl.set(ST, { on: 1 }, tP0);
    tl.fromTo(ST, { along: A0 }, { along: A1, duration: dP + 0.6, ease: "none", immediateRender: false }, tP0);
    tl.fromTo(ST, { beam: 0 }, { beam: 1, duration: 0.5, ease: "power1.out", immediateRender: false }, tOn);
    tl.fromTo(ST, { paint: 0 }, { paint: 1, duration: 0.3, immediateRender: false }, tOn);
    tl.set(SP, { chase: 1, cDist: 0.05, cAz: -138, cEl: 30, lF: 0, lU: 0.002, lS: 0.004 }, tP0);
    tl.to(SP, { cAz: -112, duration: dP, ease: "sine.inOut" }, tP0);
    tl.to(SP, { on: 0, duration: 0.5, ease: "sine.in" }, tP1 - 0.25);
    tl.set(SP, { chase: 0 }, tP1 + 0.3);
    tl.set(ST, { on: 0 }, tP1 + 0.3);
    const m = scene(tP0, tP1 + 0.2);
    tag(m, "Sentinel-5P", "a satellite that measures gases in the air", LX, 110, tP0 + 0.3, word("street.2", "gas", -0.2), { w: 700 });
    tag(m, "Nitrogen dioxide", "a gas from burning fuel", LX, 110, word("street.2", "gas", -0.2), null, { w: 700, cls: "amber" });
    src(tP0, tP1 + 0.2, "Earth: NASA Blue Marble · nitrogen dioxide: Copernicus Sentinel-5P, processed by KNMI", { y: 118 });
  }
  {
    // Sunday against midweek days with the same weather
    const t0 = word("street.2", "weather", -0.35), t1 = at("street.3", -0.3), m = scene(t0, t1, "push"), g = layer(t0, t1, "push"), MID = 1370, K = 24, xOf = (v) => MID + v * K, ST2 = D.street;
    const tN = word("street.2", "about", -0.3), tD = word("street.2", "Fine", -0.2), tT = word("street.2", "too", -0.2);
    tag(m, "Jakarta, Sundays against midweek days with the same weather", "How much lower", LX, 112, t0 + 0.2, null, { w: 1300 });
    const z = svgEl("line", { x1: MID, x2: MID, y1: 230, y2: 720, class: "zero" }, g); on(z, t0 + 0.4, null);
    say(g, MID, 214, "no change", "head", "middle", t0 + 0.4);
    const Y1 = 290, Y2 = 556, H = 84;
    tag(m, "", "Nitrogen dioxide over the city", LX, Y1 - 50, t0 + 0.5, null, { w: 760 });
    const b = block(g, xOf(-F("no2_sun")), Y1, F("no2_sun") * K, H, "cy"); grow(b, MID, Y1 + H / 2, tN + 0.1, 1.0, "x");
    const cLo = (ST2.no2_ci[0] - 1) * 100, cHi = (ST2.no2_ci[1] - 1) * 100, yw = Y1 + H / 2, wg = svgEl("g", {}, g);
    svgEl("path", { d: "M" + xOf(cLo) + " " + yw + "H" + xOf(cHi) + "M" + xOf(cLo) + " " + (yw - 16) + "v32M" + xOf(cHi) + " " + (yw - 16) + "v32", class: "whisk" }, wg); on(wg, tN + 1.1, null, { in: 0.4 });
    say(g, xOf(cLo) - 22, Y1 + 58, "about " + F("no2_sun") + "% lower", "mid cy", "end", tN + 0.9);
    tag(m, "", "Fine dust (PM2.5)", LX, Y2 - 50, tD, null, { w: 460 });
    const rg = block(g, xOf(-F("pm_lo")), Y2 + 18, (F("pm_lo") + F("pm_hi")) * K, H - 36, "range amber"); grow(rg, MID, Y2 + H / 2, tD + 0.2, 1.0, "x");
    const dot = svgEl("circle", { cx: xOf(-F("pm_sun")), cy: Y2 + H / 2, r: 15, class: "dot-pet" }, g); on(dot, tD + 0.8, null, { in: 0.3 });
    say(g, xOf(-F("pm_lo")) - 26, Y2 + 58, "about " + F("pm_sun") + "% lower", "mid amber", "end", tD + 0.9);
    tag(m, "", "The range runs from " + F("pm_lo") + "% lower to " + F("pm_hi") + "% higher: too little to tell from no change", LX, Y2 + 112, tT, null, { w: 1100, cls: "amber" });
    tag(m, "", "And that's all traffic, trucks and motorbikes too, not electric cars", LX, 760, word("street.2", "all", -0.3), null, { w: 1300 });
    tag(m, "", "<em>A satellite sees the whole column of air over the city, not what you breathe at street level</em>", 1430, 270, tN + 1.2, null, { w: 390 });
    tag(m, "", "<em>The Suralaya and Cilegon plants, same Sundays: about 8% lower. It may not all be traffic</em>", 1430, 670, word("street.2", "all", -0.3), null, { w: 390 });
    src(t0, t1, "Copernicus Sentinel-5P over Jakarta; US Embassy monitors; openstudy.id transport study");
  }
  {
    // the cars on Jakarta's roads: none electric sold in 2019; in 2026, at most 16 of every 100, counted generously
    const t0 = at("street.3", -0.4), t1 = at("street.4", -0.3), nJ = Math.round(F("ev_jk_upper") * 100);
    const LOT = addU({ kind: "waffle", shape: "car", n: 100, cols: 10, size: 1.0, stepX: 1.22, stepZ: 0.8, show: 0, style: "carGrey",
      paint: [{ from: 0, to: nJ, style: "carCyan", k: 0, lift: 0.1 }] }, t0, t1 + 0.1);
    shot(t0, t1, { tx: 0, ty: 0.2, tz: 0, dist: 24, az: 14, el: 50, fov: 30, shiftX: 0.17, shiftY: 0.02 }, { az: 4, el: 46 });
    tl.fromTo(LOT, { show: 0 }, { show: 100, duration: 1.6, ease: "none", immediateRender: false }, t0 + 0.2);
    const tN = word("street.3", "none", -0.3), tM = word("street.3", String(nJ), -0.5), tG = word("street.3", "generously", -0.4);
    tl.to(LOT.paint[0], { k: 1, duration: 1.0 }, tM);
    const m = scene(t0, t1);
    tag(m, "Then follow the sales", "Jakarta's registered cars: each car here, 1% of them", LX, 110, t0 + 0.2, null, { w: 640 });
    hero(m, LX, 260, "none", { pre: F("ev_first_year") + ": electric cars sold", size: 96, color: "steel", w: 620 }, tN, tM - 0.2);
    hero(m, LX, 260, "at most " + nJ + "%", { pre: F("ev_jk_year"), sub: "of the cars registered in Jakarta were electric", size: 104, color: "accent", w: 640 }, tM - 0.2, null);
    tag(m, "", "Counted generously: no official count exists", LX, 560, tG, null, { w: 640, cls: "means" });
    src(t0, t1, "Gaikindo wholesales; Bapenda DKI and Korlantas, as reported; BPS DKI; our upper bound, doubled for cars off the road");
  }
  {
    // where road traffic's gas comes from, in Jakarta's own count (2018): trucks most, cars little
    const t0 = at("street.4", -0.3), t1 = at("street.5", -0.3), m = scene(t0, t1, "push"), g = layer(t0, t1, "push"), X0 = LX, Y = 420, H = 96, K = 17;
    const tC = word("street.4", "cars", -0.3), tT = word("street.4", "Trucks", -0.3);
    tag(m, "Jakarta's own count of where this gas comes from, made for " + F("inv_year"), "Road traffic's nitrogen oxides, by vehicle", LX, 112, t0 + 0.2, null, { w: 1300 });
    const parts = [["Trucks", F("trucks_road"), "gas", tT], ["Motorbikes", F("moto_road"), "steel", t0 + 0.9], ["Buses", F("bus_road"), "steel", t0 + 1.2], ["Cars", F("cars_road") * 100, "cy", tC]];
    hb(g, X0, Y, 100 * K, H, "track", t0 + 0.5, 0.5, { plain: true });       // the whole of road traffic's share, filled as each vehicle is named
    let x = X0;
    parts.forEach(([name, v, cls, t]) => { hb(g, x, Y, v * K - 4, H, cls, t, 0.6, { plain: true }); say(g, x, Y + H + 44, name, "lbl2 ink", "start", t + 0.2); say(g, x, Y + H + 98, Math.round(v) + "%", "mid", "start", t + 0.3); x += v * K; });
    tag(m, "", "<em>Cars: our subtraction, 100% less the shares the report prints for trucks, motorbikes and buses</em>", LX, 760, tC + 0.6, null, { w: 1300 });
    src(t0, t1, "DLH DKI Jakarta with Vital Strategies, emission inventory report 2020 (data for 2018) · our subtraction");
  }
  {
    // the size of the fall, on one scale: every car electric (about 4%, 17 at most) against what the satellite could tell apart (27 to 72%)
    const t0 = at("street.5", -0.3), t1 = at("street.6", -0.3), m = scene(t0, t1, "push"), g = layer(t0, t1, "push"), X0 = LX, K = 15, H = 76, Y1 = 330, Y2 = 600;
    const tE = word("street.5", "every", -0.3), tF = word("street.5", "fall", -0.3), tMo = word("street.5", "most", -0.3), tS = word("street.5", "satellite", -0.3);
    tag(m, "How far the nitrogen dioxide over the city would fall", "As a share of what is there now", LX, 112, tE, null, { w: 1300 });
    tag(m, "", "If every car in Jakarta were electric", LX, Y1 - 56, tE + 0.2, null, { w: 900 });
    hb(g, X0, Y1, F("allcars_inv") * K, H, "cy", tF, 0.6);
    const rg = block(g, X0 + F("allcars_inv") * K, Y1, (F("allcars_gen") - F("allcars_inv")) * K, H, "range"); on(rg, tMo, null, { in: 0.4 });
    say(g, X0 + F("allcars_gen") * K + 30, Y1 + 50, "about " + Math.round(F("allcars_inv")) + "%, " + Math.round(F("allcars_gen")) + "% at the very most", "mid cy", "start", tF + 0.5);
    tag(m, "", "A fall the satellite could tell apart from the usual swings, year to year", LX, Y2 - 56, tS, null, { w: 1300 });
    hb(g, X0, Y2, F("c2_lo") * K, H, "gas", tS + 0.2, 0.8);
    const big = block(g, X0 + F("c2_lo") * K, Y2, (F("c2_hi") - F("c2_lo")) * K, H, "range amber"); on(big, tS + 0.9, null, { in: 0.4 });
    say(g, X0 + F("c2_hi") * K + 30, Y2 + 50, "at least " + Math.round(F("c2_lo")) + "%, up to " + Math.round(F("c2_hi")) + "%", "mid amber", "start", tS + 1.0);
    src(t0, t1, "The air study on openstudy.id: Jakarta's emission count (2018); Sentinel-5P nitrogen dioxide, 2019 to 2026, adjusted for weather; the range: by the reading");
  }
  {
    // what an electric car still puts into the air: dust from brakes, tyres and the road
    const t0 = at("street.6", -0.3), t1 = at("street.7", -0.3), m = scene(t0, t1, "push"), g = layer(t0, t1, "push"), X0 = LX, K = 12, H = 64;
    const tB = word("street.6", "brakes", -0.3), tO = word("street.6", "OECD", -0.3), tL = word("street.6", String(F("nonex_lo")), -0.3);
    // an electric car driving, big while the line names what it still gives off, fine dust from its brakes, then its tyres,
    // then the road, each on its word; then it eases to the lower right and the bars come in (the owner, 2026-11-06)
    { const SR = model("road", { x: 0, z: 0, len: 15, w: 3.2, on: 1, drop: 0, roll: 0 }, t0, t1), V2 = 5.0;
      const SE = model("drive", { x: 0.4, z: 0, scale: 1, on: 1, drop: 0, paint: 0xeef3f8, t: 0, roll: 0, dustB: 0, dustT: 0, dustR: 0, gauge: 1, charge: 0.75 }, t0, t1);
      tl.fromTo(SR, { roll: 0 }, { roll: V2 * (t1 - t0), duration: t1 - t0, ease: "none", immediateRender: false }, t0);
      tl.fromTo(SE, { roll: 0, t: 0 }, { roll: V2 * (t1 - t0), t: t1 - t0, duration: t1 - t0, ease: "none", immediateRender: false }, t0);
      shot(t0, t1, { tx: 0.2, ty: 0.9, tz: 0, dist: 12.5, az: 12, el: 10, fov: 30, shiftX: 0.05, shiftY: 0.05 }, null);
      const tMv = word("street.6", "road", 0.25);
      tl.to(U, { tx: 0.4, dist: 21, az: 8, el: 10, shiftX: 0.34, shiftY: 0.15, duration: 1.1, ease: "sine.inOut" }, tMv);
      [["dustB", "brakes"], ["dustT", "tyres"], ["dustR", "road"]].forEach(([k, w]) => tl.to(SE, { [k]: 1, duration: 0.5 }, word("street.6", w, -0.25))); }
    tag(m, "Dust from brakes, tyres and the road", "PM10, for each kilometre driven", LX, 112, tB, null, { w: 1000 });
    say(g, X0, 320, "Petrol car", "lbl2 ink", "start", tO);
    hb(g, X0, 340, 100 * K, H, "gas", tO + 0.1, 0.7, { plain: true });
    say(g, X0 + 100 * K + 24, 384, "100", "mid amber", "start", tO + 0.7);
    say(g, X0, 480, "Electric car", "lbl2 ink", "start", tL);
    hb(g, X0, 500, (100 - F("nonex_hi")) * K, H, "cy", tL, 0.7, { plain: true });
    const rr = block(g, X0 + (100 - F("nonex_hi")) * K, 500, (F("nonex_hi") - F("nonex_lo")) * K, H, "range"); on(rr, tL + 0.7, null, { in: 0.3 });
    say(g, X0 + (100 - F("nonex_lo")) * K + 24, 544, (100 - F("nonex_hi")) + " to " + (100 - F("nonex_lo")), "mid cy", "start", tL + 0.8);
    hero(m, LX, 680, F("nonex_lo") + " to " + F("nonex_hi") + "% less", { sub: "an OECD review, 2020, against petrol and diesel cars", color: "accent", size: 72, w: 1200 }, tL + 0.4, null);
    src(t0, t1, "OECD (2020), Non-exhaust Particulate Emissions from Road Transport, p. 9");
  }
  {
    // fewer exhausts, less of the gas; electric cars too few yet to show; trucks put out most of it
    const { t0, t1, m } = inShort("street.7", { y: 250, w: 840, size: 62, em: ["less", "too", "few", "trucks"], accent: "#7FD4F0" });
    const g = layer(t0, t1, "cut"), X = 1120, W = 200, H = 150, Y1 = 300, tA = t0 + 0.5, tQ = word("street.7", "But", -0.2), tT = word("street.7", "trucks", -0.2);
    const lit = block(g, X, Y1, W, H, "cy", { depth: 16 }); on(lit, tA, null, { in: 0.4 });
    const tx = say(g, X + W / 2, Y1 + H / 2 + 14, "Sun", "mid", "middle", tA); tl.set(tx, { fill: "#04232B" }, tA);
    tag(m, "", "about " + F("no2_sun") + "% less of that gas", X + W + 44, Y1 + 34, tA + 0.2, null, { w: 400 });
    tag(m, "Electric cars", "at most " + Math.round(F("ev_jk_upper") * 100) + "% of Jakarta's cars: too few yet to show", X, Y1 + 240, tQ + 0.1, null, { w: 640 });
    tag(m, "Trucks", Math.round(F("trucks_road")) + "% of road traffic's nitrogen oxides", X, Y1 + 350, tT + 0.1, null, { w: 640 });
    src(t0, t1, "Copernicus Sentinel-5P over Jakarta; openstudy.id transport and air studies; DLH DKI Jakarta with Vital Strategies");
  }

  // ═════════════ 13 · so, how clean is it? ═════════════
  {
    // the four questions come back, over the Earth, each with its plain answer and the reason
    const t0 = at("close.1", -0.4), t1 = at("close.6", -0.3), m = scene(t0, t1);
    tl.set(SP, { rot: 0, lookR: 0, chase: 0, shiftX: 0.42, shiftY: 0, fov: 30, sunLat: 6, clouds: 0.7 }, t0);
    tl.fromTo(SP, { on: 0 }, { on: 1, duration: 1.0, ease: "sine.out", immediateRender: false }, t0);
    tl.fromTo(SP, { camLon: 110, camLat: -2, camDist: 3.5, sunLon: 100, cloudShift: 0 }, { camLon: 128, camLat: 0, camDist: 3.3, sunLon: 118, cloudShift: 0.02, duration: t1 - t0, ease: "sine.inOut", immediateRender: false }, t0);
    tl.to(SP, { on: 0, duration: 0.7, ease: "sine.in" }, t1 - 0.7);
    const rows = [
      { q: "Is an electric car really clean?", a: "Cleaner than petrol, yes. Clean, no.", cls: "good", tq: at("close.1", -0.2), ta: word("close.1", "Cleaner", -0.2), tw: at("close.2", -0.1),
        why: "Over its whole life: about " + Math.round(F("ev_lo_of")) + " to " + Math.round(F("ev_hi_of")) + "% of a petrol car's climate-warming gas if the grid improves, " + Math.round(F("w_frozen_of")) + " to " + Math.round(F("s_frozen_of")) + "% if it doesn't" },
      { q: "Doesn't it just run on coal?", a: "Mostly, yes.", cls: "hot", tq: at("close.3", -0.2), ta: word("close.3", "Mostly", -0.2), tw: word("close.3", String(Math.round(F("grid_coal") * 100)), -0.2), why: Math.round(F("grid_coal") * 100) + "% of the public grid's electricity, " + F("grid_year") },
      { q: "Will it really save me money?", a: "To run, yes.", cls: "good", tq: at("close.4", -0.2), ta: word("close.4", "To", -0.2), tw: word("close.4", "bill", -0.2),
        why: "A car the Brio's size: about " + Math.round(F("s_home_of")) + " to " + Math.round(F("s_big_of")) + "% of the bill at the pump. To buy, this Wuling takes about 6 years of that saving to catch up with the cheapest Brio" },
      { q: "Can my house even charge one?", a: "In " + Math.round(F("upto1300") * 100) + "% of homes, not yet.", cls: "bad", tq: at("close.5", -0.2), ta: word("close.5", "In", -0.2), tw: word("close.5", "not", 0.1), why: "A bigger connection first" },
    ];
    const Y4 = [96, 295, 463, 662], made = [];
    rows.forEach((r, i) => { const y = Y4[i], a = box(m, "ask-q small", LENS("#9fdbe8") + "<span>" + curly(r.q) + "</span>", LX, y), b = box(m, "ask-a small " + r.cls, r.a, LX, y + 56, 1100), c = box(m, "ask-why", r.why, LX, y + 116, 1000);
      on(a, r.tq, null, { y: 8, in: 0.3 }); on(b, r.ta, null, { y: 10, in: 0.35 }); on(c, r.tw, null, { y: 8, in: 0.35 }); made.push([a, b, c]);
      if (i) tl.to(made[i - 1], { autoAlpha: 0.55, duration: 0.3 }, r.tq); });
    tl.to(made.flat(), { autoAlpha: 1, duration: 0.4 }, end("close.5", 0.15));
    src(t0, t1, "fueleconomy.gov; PLN; ESDM; ICCT; Kompas TV; Okezone; CNBC Indonesia; our sums · Earth: NASA Blue Marble", { x: LX, anchor: "start" });
  }
  {
    // what would make it cleaner
    const t0 = at("close.6", -0.3), t1 = at("close.7", -0.3), tQ = word("close.6", "grid", -0.3), tR = word("close.6", "renewable", -0.5), TT = [];
    [[3.4, -2.4, 0.9], [6.2, -3.0, 1.0], [9.0, -2.2, 0.85]].forEach(([x, z, s], i) => TT.push(model("turbine", { x, z, rot: -14, scale: s, on: 1, drop: 0, t: i * 0.4 }, t0, t1)));
    [0, 1, 2].forEach((i) => model("solar", { x: 3.4 + i * 2.0, z: 2.2, rot: -8, scale: 1.1, on: 1, drop: 0 }, t0, t1));
    model("ev", { x: 9.6, z: 2.6, rot: -18, scale: 0.66, on: 1, drop: 0, paint: 0x4fd8c0 }, t0, t1);
    tl.fromTo(TT, { t: 0 }, { t: (t1 - t0) * 1.2, duration: t1 - t0, ease: "none", immediateRender: false }, t0);
    shot(t0, t1, { tx: 6.4, ty: 2.3, tz: 0, dist: 25, az: -14, el: 12, shiftX: 0.2, shiftY: 0.03 }, { az: 4, dist: 24 });
    const m = scene(t0, t1);
    headline(m, "What would make it *cleaner?*", LX, 120, { size: 68, w: 760, accent: COL.good, step: 0.05 }, t0 + 0.1, null);
    tag(m, "In these sums", "a cleaner grid, and a smaller car", LX, 330, tQ, null, { w: 640, cls: "green" });
    hero(m, LX, 470, F("renew_lo") + " to " + F("renew_hi") + "%", { pre: "If cars sold in " + F("renew_year") + " ran fully on renewable power", sub: "the cut against petrol, on the council's figures", color: "good", size: 92, w: 760 }, tR, null);
    src(t0, t1, "ICCT, 2023", { x: LX, anchor: "start" });
  }
  {
    // the website, then the end card
    const t0 = at("close.7", -0.3), t1 = at("close.8", -0.2), m = scene(t0, t1, "push"), tS = word("close.7", "sums", -0.5);
    const pic = image(m, "assets/media/site-shot.jpg", 860, 190, 950, 533, "site-shot"); on(pic, t0 + 0.1, null, { x: 60, in: 0.6 });
    headline(m, "On the website, *do your own sums*", LX, 280, { size: 72, w: 720, accent: COL.accent, step: 0.05 }, t0 + 0.2, null);
    const extra = []; if (has("close.7", "province")) extra.push(["Find your province", word("close.7", "province", -0.3)]); if (has("close.7", "satellite")) extra.push(["Play the satellite map", word("close.7", "satellite", -0.3)]);
    extra.forEach(([txt, t], i) => tag(m, "", txt, LX, 490 + i * 56, t, null, { w: 700 }));
    void tS;
    V.nosub("close.8");
    V.endCard(at("close.8", -0.2), { asof: false });
    const af = box(V.$("#end"), "asof-end", ASOF, 116, 730, 1700); on(af, at("close.8", 1.6), null, { y: 8 });
  }
  // <<TAIL>>
  V.finish();
})();
