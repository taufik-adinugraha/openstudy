/* The pictures, cued to the narration. Every scene starts and ends on a line (V.at, V.end) or a spoken word (V.word), so
 * the screen follows the voice; every figure comes from figures.json (V.F). Deterministic only: no clock, no Math.random
 * (V.rng is seeded), no callbacks while seeking.
 * Layout: pictures between y 100 and 820 (the subtitles own the band below); the left margin is x 110; a lone block is
 * centred; nothing in the top right for the first seconds of a chapter if a link card will go there.
 */
(function () {
  const V = window.V, S = V.S, tl = V.tl;
  const { at, end, word, F, nf, scene, layer, box, T, svgEl } = V;
  const LX = 110, END = (c) => V.chap(c).end;

  // the ground: each chapter its own atmosphere, mixed from the theme; a chapter can have its own, e.g.
  //   V.atmosphere({ hook: { base: ["#02040B", "#060E20"], a: "#13305E", b: "#0A1A36", motes: "star" } });
  // then chapter openers instead of title cards
  V.atmosphere();
  V.openers();
  const D3 = V.d3();                                            // the 3D stage's numbers, all at rest

  // ── 1 the question: asked big, word by word; the questions people ask, as bubbles; the answer; a teaser ──
  {
    const t1 = at("hook.2") - 0.1, m = scene(0, t1, "cut");
    V.kinetic(m, "hook.1", { x: LX, y: 170, size: 92, em: ["start"] });
    const q0 = end("hook.1") - 0.3;
    V.bubble(m, "With the pictures?", 150, 560, q0, null, { size: 40 });
    V.bubble(m, "With the music?", 760, 650, q0 + 0.35, null, { size: 40, dk: true });
    V.bubble(m, "With the data?", 1720, 560, q0 + 0.7, null, { size: 40, rt: true });
  }
  {
    V.nosub("hook.2");
    const m = scene(at("hook.2") - 0.2, at("hook.3") + 0.2, "zoom");
    V.headline(m, "It starts with the *words.*", LX, 330, { size: 124, line: "hook.2" }, at("hook.2"), null);
  }
  {
    // the teaser's glimpse: a row of frames, a lens passing over them (the payoff, in chapter 4, says what it is)
    const t0 = at("hook.3"), t1 = END("hook"), g = layer(t0 - 0.1, t1, "rise");
    const x0 = 300, step = 170, y = 430;
    const frames = [];
    for (let i = 0; i < 8; i++) frames.push(svgEl("rect", { x: x0 + i * step, y, width: 150, height: 84, rx: 8, class: "frame-r" }, g));
    const lens = svgEl("circle", { cx: x0 - 40, cy: y + 42, r: 64, class: "lens" }, g);
    tl.fromTo(lens, { attr: { cx: x0 + 75 } }, { attr: { cx: x0 + 7 * step + 75 }, duration: Math.max(1, end("hook.3") - t0), ease: "sine.inOut" }, t0);
    frames.forEach((f, i) => tl.to(f, { attr: { class: "frame-r lit" }, duration: 0.01 }, t0 + (i / 7) * Math.max(1, end("hook.3") - t0)));
  }

  // ── 2 the words: the method as a headline; the length as a big number beside a page filling with lines ──
  {
    const t1 = at("words.2") - 0.15, m = scene(at("words.1") - 0.3, t1, "rise");
    V.headline(m, "Written first, *read aloud* before anything is drawn", LX, 220, { size: 84, w: 1500, line: "words.1" }, at("words.1"), null);
    // a voice as a waveform, drawn as it is read
    const g = layer(at("words.1"), t1, "cut"), rnd = V.rng(7);
    let d = "M110 640";
    for (let x = 110; x <= 1810; x += 6) d += "L" + x + " " + (640 + Math.sin(x / 23) * (18 + 44 * rnd()) * Math.sin(((x - 110) / 1700) * Math.PI)).toFixed(1);
    V.draw(svgEl("path", { d, class: "wave" }, g), word("words.1", "read"), end("words.1") - word("words.1", "read"), "none");
  }
  {
    const t0 = at("words.2") - 0.15, t1 = END("words"), m = scene(t0, t1, "push");
    V.hero(m, LX, 250, Math.round(F("F02") / 100) * 100, { pre: "About", unit: "words", sub: "in a video of about " + nf(F("F01")) + " minutes" }, word("words.2", "holds"), null);
    // a page filling with lines, one after another
    const g = layer(t0, t1, "push");
    for (let i = 0; i < 12; i++) {
      const w = 520 - (i % 4) * 60 - (i === 11 ? 220 : 0), r = svgEl("rect", { x: 1180, y: 250 + i * 40, width: w, height: 14, rx: 7, class: "line-r" }, g);
      V.grow(r, 1180, 257 + i * 40, word("words.2", "holds") + 0.1 + i * 0.12, 0.35);
    }
  }

  // ── 3 the pictures: the kit's own figures as bars shot out like lasers, each on its spoken word; then standing in 3D ──
  {
    const t0 = at("pictures.1") - 0.2, t1 = at("pictures.2") - 0.1, g = layer(t0, t1, "rise");
    // each bar fires as its name is said (the names, not the numbers: a changed figure changes the spoken number)
    const rows = [["Sound effects", F("F03"), word("pictures.1", "sound", -0.3), "hot"], ["Colour themes", F("F04"), word("pictures.1", "colour", -0.3), "cy"],
      ["3D worlds", F("F05"), word("pictures.1", "worlds", -0.3), "bad"]];
    const x0 = 560, k = 1100 / 20;
    rows.forEach(([name, v, t, cls], i) => {
      const y = 290 + i * 150, w = v * k;
      T(g, x0 - 36, y + 40, name, "title", "end");
      const r = svgEl("rect", { x: x0, y, width: w, height: 58, rx: 8, class: "bar " + cls }, g);
      V.laserBar(r, x0, y, w, 58, t, 0.7);
      const val = T(g, x0 + w + 24, y + 42, nf(v), "val");
      tl.fromTo(val, { autoAlpha: 0 }, { autoAlpha: 1, duration: 0.3 }, t + 0.65);
    });
  }
  {
    // the same three figures standing up in the studio, the camera circling them
    const t0 = at("pictures.2") - 0.3, t1 = END("pictures") - 0.1;
    tl.set(D3.studio, { tx: 0, ty: 1.5, tz: 0, dist: 15, el: 16, fov: 30, shiftX: 0, shiftY: -0.04 }, t0);     // the bars between y 150 and 780
    tl.fromTo(D3.studio, { on: 0 }, { on: 1, duration: 0.5, ease: "power1.out" }, t0);
    tl.fromTo(D3.studio, { az: -30 }, { az: 24, duration: t1 - t0, ease: "sine.inOut" }, t0);
    tl.to(D3.studio, { on: 0, duration: 0.45, ease: "power1.in" }, t1 - 0.45);
    const H = (v) => 0.16 * v;
    const item = V.addU({ kind: "bars", x: 0, z: 0, bars: [
      { x: -3.2, z: 0, w: 1.7, d: 1.7, h: H(F("F03")), style: "rkAmber", grow: 0 },
      { x: 0, z: 0, w: 1.7, d: 1.7, h: H(F("F04")), style: "cyan", grow: 0 },
      { x: 3.2, z: 0, w: 1.7, d: 1.7, h: H(F("F05")), style: "rkCoral", grow: 0 }] }, t0, t1);
    item.bars.forEach((b, i) => tl.to(b, { grow: 1, duration: 0.9, ease: "power2.out" }, t0 + 0.3 + i * 0.25));
    [["Sound effects", F("F03"), -3.2, "amber"], ["Colour themes", F("F04"), 0, ""], ["3D worlds", F("F05"), 3.2, "coral"]].forEach(([name, v, x, cls], i) =>
      V.label3d("studio", "<small>" + name + "</small>" + nf(v), { x, y: H(v) + 0.5, z: 0, dx: -150, dy: -86 }, t0 + 0.9 + i * 0.25, t1 - 0.2, { cls }));
  }

  // ── 4 the checks: one row each, then the payoff: a lens over every frame, and a pointer saying what it is ──
  {
    const t0 = at("checks.1") - 0.2, t1 = at("checks.2") - 0.1, m = scene(t0, t1, "rise");
    V.tally(m, [
      { kind: "pass", text: "Layout: nothing overlaps or runs off the frame", t: word("checks.1", "layout") },
      { kind: "pass", text: "Timing: each word lights up as it is said", t: word("checks.1", "timing") },
      { kind: "pass", text: "Frames: no single frame flashes", t: word("checks.1", "every") },
    ], 410, 250, t0 + 0.2, null, { w: 1100 });
  }
  {
    const t0 = at("checks.2") - 0.1, t1 = END("checks"), g = layer(t0, t1, "rise");
    const cols = 4, gx = 1000, gy = 230, fw = 170, fh = 96, gap = 22, n = 12, span = end("checks.2") - word("checks.2", "look");
    const cells = [];
    for (let i = 0; i < n; i++) cells.push(svgEl("rect", { x: gx + (i % cols) * (fw + gap), y: gy + Math.floor(i / cols) * (fh + gap), width: fw, height: fh, rx: 8, class: "frame-r" }, g));
    const lens = svgEl("circle", { cx: gx + fw / 2, cy: gy + fh / 2, r: 70, class: "lens" }, g);
    for (let i = 0; i < n; i++) {
      const t = word("checks.2", "look") + (i / n) * span, cx = gx + (i % cols) * (fw + gap) + fw / 2, cy = gy + Math.floor(i / cols) * (fh + gap) + fh / 2;
      tl.to(lens, { attr: { cx, cy }, duration: Math.max(0.08, span / n - 0.05), ease: "power1.inOut" }, t);
      tl.to(cells[i], { attr: { class: "frame-r lit" }, duration: 0.01 }, t + 0.1);
    }
    V.callout(gx, gy + fh / 2, 900, gy + fh / 2, "<small>The most useful check</small>Look at every frame", word("checks.2", "simplest"), t1, { dir: -1, w: 620, cls: "cy" });
  }

  // ── 5 the close: the end card ──
  V.endCard(at("close.1") - 0.3);

  V.finish();
})();
