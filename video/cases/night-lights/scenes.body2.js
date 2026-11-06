  // ── colours painted on the regencies (sRGB to the stage's linear light) ──
  const lin = (r, g, b, a) => [r, g, b].map((c) => { const x = c / 255; return Math.round(255 * (x <= 0.04045 ? x / 12.92 : Math.pow((x + 0.055) / 1.055, 2.4))); }).concat([a]);
  const WARM = (g) => { const k = Math.min(1, Math.max(0, g / 15)); return lin(255, Math.round(168 + 74 * k), Math.round(64 + 160 * k), 0.82); };   // brighter: amber to white
  const VIOL = lin(150, 112, 255, 0.78);                                                                                                         // dimmer: violet
  const DARKC = (v, k) => lin(80, 130, 255, (k == null ? 1 : k) * (0.12 + 0.72 * Math.min(1, Math.max(0, v / 0.6))));                          // where no light is seen: blue

  // ═════════════ 3 · getting brighter ═════════════
  {
    // yes, almost everywhere: Indonesia at night
    const t0 = at("brighter.1", -0.3), t1 = at("brighter.3", -0.3);
    reliefOn(t0, Object.assign({}, NIGHT, WIDE, { lightsMix: 0, shiftX: 0.16 }));
    tl.to(RL, { camLon: 119.4, duration: t1 - t0, ease: "sine.inOut" }, t0);
    reliefOff(t1 + 0.2);
    const m = scene(t0, at("brighter.2", -0.3));
    ask(m, "Is Indonesia getting brighter?", "Yes, in most places.", LX, 150, t0 + 0.15, word("brighter.1", "Yes,", -0.3), null, { cls: "hot", w: 900 });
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
    // the two years the line names, beside their rows of the calendar: the one full year it fell, and the one it held still
    const rowY = (yy) => CY + (yy - y0) * (CS + 4) + 26, sgn = (v) => (v < 0 ? "−" : "") + Math.abs(v).toFixed(1) + "%";
    say(g2, CX + 12 * (CS + 4) + 16, rowY(F("nat_dip_year")), "dipped: " + sgn(F("nat_dip_pct")) + " on the year before", "cal-note", "start", word("brighter.2", "dipped", -0.2));
    say(g2, CX + 12 * (CS + 4) + 16, rowY(F("nat_still_year")), "held still: " + sgn(F("nat_still_pct")), "cal-note", "start", word("brighter.2", "held", -0.2));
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
    // people or money? Three flat boards, each regency or city a dot: how fast its light grew against how fast its people, then
    // its economy, grew; then the size of each economy against how bright it is (both on log scales). A regency off a board's
    // scale is pinned to its edge with an arrow; Central Halmahera is named. Under each board, how much of the differences it
    // explains, as a hundred squares
    const t0 = at("brighter.5", -0.3), t1 = at("brighter.9", -0.3), t8 = at("brighter.8", -0.3), g = layer(t0, t1), m = scene(t0, t1);
    const P = D.scatter.pts, LV = D.scatter.level, PW = 500, PH = 290, PY = 238, GAP = 100;
    const pad = (a, k) => { const s2 = a.slice().sort((u, v) => u - v), lo = s2[Math.floor(s2.length * 0.01)], hi = s2[Math.floor(s2.length * 0.99)], d = (hi - lo) * k; return [lo - d, hi + d]; };
    const B = [
      { xr: [-0.5, 3], yr: [-16, 26], pts: P.map((p) => [p[0], p[2]]), hl: D.scatter.fastest, kick: "More people?", title: "Population growth and light growth",
        xl: "people, % a year", yl: "light, % a year", zero: true, t: t0 + 0.3, tk: word("brighter.5", "people,", 0), v: F("r2_pop"), tv: word("brighter.6", "none", -0.2) },
      { xr: [-1, 14], yr: [-16, 26], pts: P.map((p) => [p[1], p[2]]), hl: D.scatter.fastest, kick: "Economic growth?", title: "Economic growth and light growth",
        xl: "economy, % a year", yl: "light, % a year", zero: true, t: t0 + 0.6, tk: word("brighter.5", "people,", 0.5), v: F("r2_gdp"), tv: word("brighter.7", "explains", -0.2) },
      { xr: pad(LV.map((p) => p[1]), 0.06), yr: pad(LV.map((p) => p[0]), 0.06), pts: LV.map((p) => [p[1], p[0]]), hl: D.scatter.level_fastest, kick: "Bigger economies",
        title: "Size of the economy and brightness", xl: "size of the economy, log scale", yl: "brightness, log scale", zero: false, t: t8 + 0.2, tk: at("brighter.8", 0.3), v: F("lv_2025"), tv: word("brighter.8", "size", -0.2), cy: true },
    ];
    B.forEach((b, k) => {
      const X0 = LX + k * (PW + GAP), gb = svgEl("g", {}, g), X = (v) => X0 + ((v - b.xr[0]) / (b.xr[1] - b.xr[0])) * PW, Y = (v) => PY + PH - ((v - b.yr[0]) / (b.yr[1] - b.yr[0])) * PH;
      on(gb, b.t, null, { in: 0.5 });
      svgEl("rect", { x: X0, y: PY, width: PW, height: PH, rx: 12, class: "brd" }, gb);
      T(gb, X0, PY - 62, b.kick, "brd-k" + (b.cy ? " cy-t" : ""), "start"); T(gb, X0, PY - 22, b.title, "brd-t", "start");
      if (b.zero) {                                                                       // where nothing changed: no change
        svgEl("line", { x1: X(0), x2: X(0), y1: PY, y2: PY + PH, class: "brd-zero" }, gb); svgEl("line", { x1: X0, x2: X0 + PW, y1: Y(0), y2: Y(0), class: "brd-zero" }, gb);
        T(gb, X0 + PW - 10, Y(0) - 10, "no change", "brd-z", "end");
      }
      T(gb, X0 + PW - 12, PY + PH - 14, b.xl + " →", "brd-ax", "end"); T(gb, X0 + 14, PY + 30, "↑ " + b.yl, "brd-ax", "start");
      // the dots, arriving in the order given; off the scale: pinned to the edge, an arrow pointing the way it went
      const dots = svgEl("g", {}, gb), n = b.pts.length;
      b.pts.forEach(([x, y], i) => {
        const cx = Math.min(X0 + PW - 7, Math.max(X0 + 7, X(x))), cy = Math.min(PY + PH - 7, Math.max(PY + 7, Y(y))), out = cx !== X(x) || cy !== Y(y), isH = i === b.hl;
        let e;
        if (out) { const ax = X(x) > X0 + PW ? 1 : X(x) < X0 ? -1 : 0, ay = Y(y) < PY ? -1 : Y(y) > PY + PH ? 1 : 0, an = Math.atan2(ay, ax) * 180 / Math.PI;
          e = svgEl("path", { d: "M8 0L-5 -6L-5 6Z", transform: "translate(" + cx.toFixed(1) + " " + cy.toFixed(1) + ") rotate(" + an.toFixed(0) + ")", class: "brd-out" + (isH ? " hl" : "") + (b.cy ? " cy" : "") }, dots); }
        else e = svgEl("circle", { cx: cx.toFixed(1), cy: cy.toFixed(1), r: isH ? 6 : 3.6, class: "brd-dot" + (isH ? " hl" : "") + (b.cy ? " cy" : "") }, dots);
        tl.fromTo(e, { autoAlpha: 0 }, { autoAlpha: 1, duration: 0.2 }, b.tk + (i / n) * 1.6);
        if (isH && k) { const lx = Math.min(cx, X0 + PW - 12), ly = cy < PY + 40 ? cy + 34 : cy - 16, l = T(gb, lx - 4, ly, "Central Halmahera", "brd-hl", "end"); on(l, b.tk + 1.8, null, { in: 0.4 });
          if (k === 1) say(gb, lx - 4, ly + 28, "economy +" + Math.round(F("halteng_gdp")) + "% a year, light +" + Math.round(F("halteng_light_yr")) + "%", "brd-hl", "end", word("brighter.7", "soared.", -0.4)); }
      });
      // how much of the differences it explains: a hundred squares, that many bright (a part of one for 0.5%)
      const GX = X0, GY = PY + PH + 92, H = hundred(g, GX, GY, { kind: "sq", step: 16, acc: b.cy ? "#7FE9FF" : OPEN.brighter, t0: b.tv - 0.6, st: 0.002 });
      const whole = Math.floor(b.v * 100 + 1e-9), fr = b.v * 100 - whole;
      H.light(H.first(whole), b.tv, 0.01); if (fr > 0.05) H.part(whole, fr, b.tv + whole * 0.01);
      say(g, GX + 186, GY + 44, (b.v < 0.01 ? (b.v * 100).toFixed(1) : Math.round(b.v * 100)) + "%", "big-c " + (b.cy ? "cy-t" : "hot"), "start", b.tv + 0.2);
      say(g, GX + 186, GY + 86, "of the differences", "small-c", "start", b.tv + 0.3); say(g, GX + 186, GY + 118, "explained", "small-c", "start", b.tv + 0.3);
      if (k === 1) say(g, GX + 186, GY + 154, "without Central Halmahera: " + (F("r2_gdp_wo_ht") * 100).toFixed(1) + "%", "small-c hot", "start", word("brighter.7", "exception", -0.2));
    });
    // the dot key, under the boards
    say(g, LX, PY + PH + 50, "Each dot: one regency or city seen clearly enough (" + F("growth_n") + "); on the right, every regency and city. Each square: 1% of the differences", "u-key", "start", t0 + 1.2);
    src(t0, t1, "The study's own analysis: regencies and cities seen clearly enough · light, NASA Black Marble · people and the economy, BPS");
  }
  {
    // what the satellite measures: how much light goes up from each square, not why
    const t0 = at("brighter.9", -0.3), t1 = at("brighter.10", -0.3);
    const PX = addU({ kind: "pixels", x: 0, z: 0, cols: 16, rows: 10, cell: 0.9, level: 0.04, patch: [0.45, 0.45, 0.95, 0.24], tone: "amber", sweep: 0, on: 1 }, t0, t1);
    tl.to(PX, { sweep: 1, duration: 2.2, ease: "none" }, t0 + 0.3);
    shot(t0, t1, { tx: 0, ty: 0, tz: 0.6, dist: 27, az: 0, el: 50, shiftX: 0.24, shiftY: 0.0 }, { az: 6 });
    const m = scene(t0, t1);
    headline(m, "It measures *how much* light goes up, not *why*", LX, 140, { size: 60, w: 760, accent: COL.hot, step: 0.05 }, word("brighter.9", "measures", -0.3), null);
    tag(m, "", "<em>Each square: how bright one patch of ground is at night</em>", LX, 420, t0 + 1.2, null, { w: 700 });
    // one bright square: what could make it bright? Each cause one this video meets
    [["more homes?", -250, -150], ["industry?", 70, -150], ["gas flares?", -250, 80], ["lamp boats?", 70, 80]].forEach(([c, dx, dy], i) =>
      lab(c, 0.45, 0.2, 0.45, word("brighter.9", "say.", -0.1) + i * 0.3, t1, "node-c tag why", { w: 150, dx, dy }));
    src(t0, t1, "Illustration of the satellite's squares");
  }
  {
    const { t0, t1 } = inShort("brighter.10", { em: ["yes,", "neither"], w: 860 });
    const g = layer(t0, t1, "cut");
    [[F("r2_pop"), "Population growth explains", 1120], [F("r2_gdp"), "Economic growth explains", 1480]].forEach(([v, l, x], i) => {
      const H = hundred(g, x, 330, { kind: "sq", step: 28, acc: OPEN.brighter, t0: t0 + 0.4 + i * 0.3, st: 0.002 }), w = Math.floor(v * 100 + 1e-9);
      H.light(H.first(w), t0 + 0.9 + i * 0.3, 0.01); if (v * 100 - w > 0.05) H.part(w, v * 100 - w, t0 + 0.9 + i * 0.3 + w * 0.01);
      say(g, x, 300, l, "sh-lab", "start", t0 + 0.4 + i * 0.3);
      say(g, x, 650, (v < 0.01 ? (v * 100).toFixed(1) : Math.round(v * 100)) + "%", "sh-val hot", "start", t0 + 1.0 + i * 0.3); });
    say(g, 1120, 700, "of the differences in how fast the light grew", "small-c", "start", t0 + 1.2);
    say(g, 1120, 742, "economic growth, without Central Halmahera: " + (F("r2_gdp_wo_ht") * 100).toFixed(1) + "%", "small-c hot", "start", word("brighter.10", "except", -0.2));
  }

  // ═════════════ 4 · dark from space ═════════════
  {
    // officially, almost every home has electricity: a village at night, every window lit; one home with a solar lamp kit, its lamp
    // fading out (the kits: 338,569 homes in 2024, 0.39% of all, by the energy ministry's own count)
    const t0 = at("dark.1", -0.4), t1 = at("dark.3", -0.3), tK = at("dark.2", -0.3);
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
    ask(m, "Does everyone in Indonesia have electricity?", "Not quite.", LX, 130, t0 + 0.2, word("dark.1", "Not", -0.2), null, { cls: "hot", w: 700 });
    hero(m, LX, 410, F("elec_ratio").toFixed(2) + "%", { pre: "Officially", sub: "of homes have electricity, by the energy ministry's count, " + F("elec_asof").split(" (")[0], size: 110, color: "hot", w: 700 }, word("dark.1", "99.83", -0.4), null);
    const m2 = scene(tK, t1);
    tag(m2, "Solar lamp kits", "handed out from " + F("kits_years").replace("-", " to "), LX, 150, tK + 0.3, null, { w: 640, cls: "amber" });
    tag(m2, "", "The energy ministry says most no longer work", LX, 290, word("dark.2", "most", -0.2), null, { w: 640 });
    lab(lead(-420, -130, 360) + "a solar lamp kit: its lamp fading", KX + 0.82, 1.55, KZ + 0.1, tK + 2.2, t1, "node-c tag amber", { w: 360, dx: -420, dy: -130 });
    tag(m2, "", "<b>" + nf(F("kit_households")) + "</b> homes still relied on one in 2024: about <b>" + F("kit_pct").toFixed(2) + "%</b> of all homes", LX, 420, word("dark.2", "340,000", -0.3), null, { w: 640, cls: "kit-size" });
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
    tag(m, "Java", "at least " + F("java_elec_min").toFixed(2) + "% of homes in every province have electricity (BPS, " + F("dark_year") + ")", LX, 740, word("dark.5", "nearly", -0.2), tV, { w: 760, cls: "small-tag" });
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
    hero(m, LX + 430, 140, nP + "%", { sub: "of homes get it from PLN; " + nE + "% have any", size: 84, color: "hot", w: 380 }, word("dark.6", "21", -0.4), null);
    const ACC2 = "#5866A6";
    const A = hundred(g, LX, 330, { kind: "dot", step: 34, acc: OPEN.dark, t0: word("dark.6", "79", -0.6), st: 0.004 });
    A.light(A.first(nD), word("dark.6", "79", -0.2), 0.012);
    const B = hundred(g, LX + 430, 330, { kind: "house", step: 34, acc: ACC2, t0: word("dark.6", "69", -0.6), st: 0.004 });
    B.light(B.first(nE), word("dark.6", "69", -0.2), 0.01);
    B.first(nP).forEach((i, j) => tl.to(B.cells[i].lit, { fill: OPEN.dark, duration: 0.3 }, word("dark.6", "21", -0.2) + j * 0.03));
    say(g, LX, 702, "Each dot: 1% of the people", "u-key", "start", word("dark.6", "79", 0));
    say(g, LX + 430, 702, "Each home: 1% of homes", "u-key", "start", word("dark.6", "69", 0));
    const k2 = box(m, "key-k hl-key", '<span><i class="kd hk1"></i>on PLN\'s grid: ' + nP + '%</span><span><i class="kd hk2"></i>other sources: ' + nE + "% have any electricity</span>", LX + 430, 728, 640);
    on(k2, word("dark.6", "69", 0.2), null, { y: 8 });
    gloss(m, "PLN", "the state power company", 1180, 640, word("dark.6", "PLN,", -0.2), null, { w: 420 });
    src(t0, at("dark.7", -0.3), "The study's count, " + F("dark_year") + " · homes on PLN and with any electricity: BPS household survey, " + F("dark_year") + " · relief: ETOPO 2022");
    // the three regencies with the fewest homes with any electricity
    const t7 = at("dark.7", -0.3), m7 = scene(t7, t1), g7 = layer(t7, t1);
    tag(m7, "The fewest homes with electricity, counting every source", "", LX, 130, t7 + 0.2, null, { w: 760 });
    D.dark.low3.forEach((r, i) => {
      const nm = F("low" + (i + 1)), v = F("low" + (i + 1) + "_pct"), tn = word("dark.7", ["Dogiyai,", "Pegunungan", "Intan"][i], -0.2);
      place("<small>" + nm + " · " + r.prov + "</small>", r.lon, r.lat, tn, t1, { w: 300, dy: [-34, 10, -70][i], left: nm === F("low2") });
      say(g7, LX, 262 + i * 150, nm, "lbl2 ink", "start", tn);
      share(g7, LX, 282 + i * 150, 520, v / 100, "amber", word("dark.7", "Counting", -0.1) + i * 0.3, { text: Math.round(v) + "%", plain: true });
    });
    say(g7, LX, 728, "of their homes have electricity (BPS, " + F("dark_year") + ")", "small-c", "start", word("dark.7", "Counting", 0.4));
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
    lab("↑ homes not on PLN's grid", -3.7, 4.6, 0, t0 + 0.6, t1, "node-c tag axl", { w: 360, dx: -10, dy: -34 });
    const m = scene(t0, t1);
    tag(m, "Province by province", "the darker from space, the more homes off PLN's grid", LX, 130, t0 + 0.3, null, { w: 520 });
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
    const g = layer(t0, t1, "cut"), n = pc(F("dark_share"));
    const H = hundred(g, 1240, 260, { kind: "dot", step: 44, acc: OPEN.dark, t0: t0 + 0.3, st: 0.003 });
    H.light(H.first(n), t0 + 0.8, 0.02);
    say(g, 1240, 730, n + "% of people where no light is seen", "small-c", "start", t0 + 0.8);
  }
