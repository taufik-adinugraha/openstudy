  // ═════════════ 2 · how bad was 2026? ═════════════
  reliefOff(END("hook") + 0.3);
  {
    const t0 = at("season.1", -0.5), t1 = at("season.2", -0.3);
    reliefOn(t0, Object.assign({}, DUSK, WEST, { borders: 0.35, dim: 0.42 }));
    tl.set(RL.sparks, { k: 0, n: 0 }, t0 - 0.05);
    tl.fromTo(RL, { camAlt: 14.6, camLon: 106.6 }, { camAlt: 13.6, camLon: 107.8, duration: t1 - t0 + 0.2, ease: "sine.inOut", immediateRender: false }, t0);
    reliefOff(t1 + 0.15);
    const m = scene(t0, t1);
    ask(m, "How bad was 2026?", "The worst since 2015.", LX, 150, t0 + 0.15, word("season.1", "worst", -0.3), null, { cls: "hot" });
  }
  {
    // satellites see heat: a pass over the islands at night, the real Earth below; the busiest day's fire detections of 2026 appear
    // where its instrument's strip has passed
    const tP0 = at("season.2", -0.3), tP1 = word("season.2", "marks", -0.2), dP = tP1 - tP0, A0 = -3.6, A1 = 3.6, tOn = tP0 + 0.5, alongAt = (t) => A0 + ((A1 - A0) * (t - tP0)) / (dP + 0.6);
    tl.set(ST, { lon0: 108, lat0: -1, heading: -12, alt: 824, size: 0.0007, swathKm: 3000, veil: 0.2, from: alongAt(tOn), frame: 0, paint: 0 }, tP0);
    tl.set(SP, { rot: 0, chase: 0, lookLon: 110, lookLat: -1, lookR: 1, camLon: 113, camLat: -24, camDist: 1.62, shiftX: 0.12, shiftY: -0.1, fov: 40, sunLon: 292, sunLat: -3, clouds: 0.22, cloudShift: 0.014, land: 0.6 }, tP0);
    tl.set(ST, { moon: 1 }, tP0);
    tl.set(SP.drape, { tex: "t-fires-day", k: 1, gain: 2.6, swath: 1 }, tP0 - 0.02);
    tl.set(SP.drape, { k: 0, swath: 0 }, tP1 + 0.35); tl.set(SP, { land: 0 }, tP1 + 0.35); tl.set(ST, { moon: 0 }, tP1 + 0.35);
    label3d("space", "<small>Fire detections</small>" + longDate(D.fday.date), { lon: 102.5, lat: -4.2, alt: 30, dx: -318, dy: -18 }, tP0 + 2.6, tP1 + 0.1, { cls: "place rt", w: 300 });
    tl.fromTo(SP, { on: 0 }, { on: 1, duration: 0.7, ease: "sine.out", immediateRender: false }, tP0);
    tl.set(ST, { on: 1 }, tP0);
    tl.fromTo(ST, { along: A0 }, { along: A1, duration: dP + 0.6, ease: "none", immediateRender: false }, tP0);
    tl.fromTo(ST, { beam: 0 }, { beam: 1, duration: 0.5, ease: "power1.out", immediateRender: false }, tOn);
    tl.to(SP, { camLon: 107, camLat: -22, duration: dP, ease: "sine.inOut" }, tP0);
    tl.to(SP, { on: 0, duration: 0.5, ease: "sine.in" }, tP1 - 0.25);
    tl.set(ST, { on: 0 }, tP1 + 0.3);
    scrim(tP0, tP1 + 0.2);
    const m = scene(tP0, tP1 + 0.2);
    headline(m, "Satellites don't see flames. They see *heat*", LX, 118, { size: 54, w: 900, accent: HOT, step: 0.05 }, tP0 + 0.2, null);
    tag(m, "Twice a day", "An instrument on a NASA weather satellite", LX, 300, word("season.2", "twice", -0.2), null, { w: 700, cls: "amber" });
    const pic = image(m, "assets/media/snpp.jpg", 1230, 92, 590, 472, "snpp-pic"); on(pic, tP0 + 0.5, null, { in: 0.6 }); tl.fromTo(pic, { scale: 1 }, { scale: 1.05, duration: dP, ease: "none" }, tP0 + 0.5);
    tag(m, "", "Suomi NPP<em>and its instrument, VIIRS</em>", 1420, 556, tP0 + 0.9, null, { w: 400 });
    src(tP0, tP1 + 0.2, "Earth: NASA Blue Marble, Black Marble · fire detections: NASA FIRMS, " + longDate(D.fday.date) + " · 3D model: NASA/Brian E. Kumanchik; NASA/Christian A. Lopez, NASA 3D Resources", { x: LX, anchor: "start", y: 852 });
  }
  {
    // the first week's marks fall on the relief; the same days each year; 2026 replayed; 2015 replayed
    const tM = word("season.2", "marks", -0.2), tE = word("season.2", "Each", -0.2), t3 = at("season.3", -0.3), t3e = word("season.3", "so", -0.3);
    reliefOn(tM, Object.assign({}, DUSK, WEST, { borders: 0.35 }));
    tl.fromTo(RL, { camAlt: 14.2 }, { camAlt: 13.6, duration: t3 - tM, ease: "sine.inOut", immediateRender: false }, tM);
    tl.set(RL.sparks, { pts: SEA.y26.pts, n: 0, fallN: 120, h: 0.25, size: 0.2, color: FIRE, k: 1.3 }, tM);
    tl.to(RL.sparks, { n: SEA.y26.start[21] + 120, duration: t3 - tM - 0.4, ease: "none" }, tM + 0.2);
    const mE = scene(tE - 0.1, t3); headline(mE, "Each mark: *a fire detection*", LX, 150, { w: 760, size: 58, accent: "#FF9A4A", step: 0.05 }, tE, null);
    tag(mE, "", "<em>A hot patch of land about 375 metres across, not one whole fire</em>", LX, 240, tE + 0.5, null, { w: 760 });
    src(tM, t3, "NASA FIRMS, VIIRS on Suomi NPP, cleaned by the study");
    // the window: the same days every year, lit on a strip of months
    const g = layer(t3, t3e + 0.2), m = scene(t3, t3e + 0.2);
    tag(m, "", "Counted over the same days every year", LX, 150, t3 + 0.2, null, { w: 900 });
    const x0 = LX, w = 900, y = 300, months = ["Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"], mw = w / months.length;
    months.forEach((mo, i) => { svgEl("rect", { x: x0 + i * mw + 2, y, width: mw - 4, height: 46, rx: 6, class: "mstrip" }, g); T(g, x0 + i * mw + mw / 2, y + 31, mo, "mstrip-t", "middle"); });
    const a = x0 + 2 * mw, b = x0 + 4 * mw + mw * (16 / 31), lit = svgEl("rect", { x: a, y: y - 8, width: b - a, height: 62, rx: 10, class: "mstrip-lit" }, g);
    V.origin(lit, a + " " + (y + 23)); tl.fromTo(lit, { scaleX: 0 }, { scaleX: 1, duration: 0.9, ease: "power2.inOut" }, word("season.3", "1", -0.2));
    say(g, a, y + 98, md(SEA.from) + " to " + md(SEA.to), "mstrip-lab", "start", word("season.3", "1", 0.2));
    // the replays, each count reaching its total as it is said
    const t26a = t3e, t26b = word("season.4", "304,013", -0.15), t15a = word("season.4", "2015", -0.4), t15b = word("season.4", "428,952", -0.15), tS = word("season.4", "So", -0.3), mc = scene(t26a - 0.2, tS, "cut");
    replay("2026", t26a, t26b, { clock: mc, cx: LX, cy: 180, out: t26b + 0.2, fallN: 220, h: 0.55 });
    // "over western Indonesia, from Sumatra to Kalimantan": the camera eases in, then travels west to east over the season's fires, the
    // two islands named as it passes; back to the whole region for 2015's replay
    { const tSu = word("season.4", "Sumatra", -0.35), tKa = word("season.4", "Kalimantan", -0.35);
      tl.to(RL, { camAlt: 12.6, duration: tSu - t26b - 0.2, ease: "sine.inOut" }, t26b + 0.2);
      tl.to(RL, { camLon: 102.8, tgtLon: 103.0, tgtLat: -0.9, duration: tKa - tSu, ease: "sine.inOut" }, tSu);
      tl.to(RL, { camLon: 113.2, tgtLon: 113.4, tgtLat: -0.4, duration: 1.3, ease: "sine.inOut" }, tKa);
      tl.to(RL, { camLon: WEST.camLon, tgtLon: WEST.tgtLon, tgtLat: WEST.tgtLat, camAlt: WEST.camAlt, duration: 1.2, ease: "sine.inOut" }, t15a - 0.1);
      place("Sumatra", 101.6, -1.2, tSu + 0.3, t15a - 0.1, { w: 220 }); place("Kalimantan", 113.6, -0.2, tKa + 0.4, t15a - 0.1, { w: 260 }); }
    replay("2015", t15a, t15b, { clock: mc, cx: LX, cy: 420, out: tS, fallN: 260, h: 0.55, color: FIRE15 });
    const k = box(mc, "dayclock dc-hold", '<div class="dc-n">' + nf(F("y2026")) + '</div><div class="dc-c">fire detections, 2026, over western Indonesia</div>', LX, 216, 760);
    on(k, t26b + 0.15, tS, { in: 0.2 }); tl.to(k, { opacity: 0.6, duration: 0.4 }, t15a);
    src(t26a, tS, "NASA FIRMS, VIIRS on Suomi NPP, cleaned by the study: each spark is a square of land with fire detections that day");
  }
  {
    // for every ten in 2015, about seven in 2026; about four thousand a day; fifteen seasons as columns
    const tS = word("season.4", "So", -0.3), t1 = at("season.5", -0.3), g = layer(tS, t1, "push"), m = scene(tS, t1, "push"), tV = word("season.4", String(Math.round(100 * F("y2026") / F("y2015"))), -0.25), tD = word("season.4", "That's", -0.2);
    tl.to(RL, { dim: 0.78, duration: 0.5 }, tS - 0.1); tl.to(RL.sparks, { k: 0.3, duration: 0.5 }, tS - 0.1);
    tag(m, "", "2026 had about " + Math.round(100 * F("y2026") / F("y2015")) + "% of 2015's fire detections", LX, 110, tS + 0.1, null, { w: 760 });
    [["2015", 214, 10, "#C9D6E3"], ["2026", 302, 7, HOT]].forEach(([yr, y, n, c], row) => {
      say(g, LX, y + 11, yr, "lbl2 ink", "start", tS + 0.2 + row * 0.2).style.setProperty("fill", c);
      for (let i = 0; i < 10; i++) { const x = LX + 104 + i * 62;
        if (row) on(ember(g, x, y, 22, false), tS + 0.4 + i * 0.03, null, { in: 0.25 });
        if (i < n) on(ember(g, x, y, 22, true), (row ? tV : tS + 0.3) + i * 0.08, null, { in: 0.25 }); } });
    const dd = SEA.y26.daily, x0 = LX, bw = 9, base = 790, H = 250, mx = Math.max(...dd), avg = F("y2026") / dd.length;
    means(m, "About 4,000 new marks of heat every day, for eleven weeks", LX, 372, tD, null, { w: 880, kicker: "That's" });
    { const tF4 = word("season.4", "four", -0.2), per = Math.round(F("y2026") / dd.length / 1000) * 1000, nDot = per / 100;
      for (let i = 0; i < nDot; i++) { const c = svgEl("circle", { cx: x0 + 6 + (i % 10) * 12, cy: 512 - Math.floor(i / 10) * 12, r: 4.6, class: "sparkdot" }, g);
        tl.fromTo(c, { autoAlpha: 0, y: -70 }, { autoAlpha: 1, y: 0, duration: 0.3, ease: "power2.in" }, tF4 + i * 0.012); }
      say(g, x0 + 136, 512, "one day: about " + nf(per) + " · a dot: 100", "small-c", "start", tF4 + 0.4); }
    const tE = word("season.4", "every", -0.1), dE = 2.2 / dd.length;
    dd.forEach((v, i) => { const r = block(g, x0 + i * bw, base - (v / mx) * H, bw - 2, (v / mx) * H, "fire", { depth: depthOf(bw - 2) }); V.origin(r, (x0 + i * bw) + " " + base); tl.fromTo(r, { scaleY: 0 }, { scaleY: 1, duration: 0.3, ease: "power2.out" }, tE + i * dE); });
    for (let k = 0; k <= 11; k++) on(svgEl("line", { x1: x0 + 7 * k * bw - 1, x2: x0 + 7 * k * bw - 1, y1: base + 4, y2: base + 16, class: "tline" }, g), tE + 7 * k * dE, null, { in: 0.2 });
    const yA = base - (avg / mx) * H, al = svgEl("line", { x1: x0 - 6, x2: x0 + dd.length * bw + 8, y1: yA, y2: yA, class: "dashline" }, g); on(al, tE + 2.4, null, { in: 0.4 });
    say(g, x0 + dd.length * bw + 16, yA + 8, "the average day", "small-c", "start", tE + 2.5);
    // fifteen seasons
    const ys = Object.keys(SEA.years), Vmax = Math.max(...Object.values(SEA.years)), X0 = 1010, W = 790, BASE = 780, HH = 540, bw2 = W / ys.length - 13;
    tag(m, "", "Fire detections, 1 August to 16 October, each year", X0, 110, tS + 0.1, null, { w: 800, cls: "small-tag" });
    svgEl("line", { x1: X0 - 8, x2: X0 + W, y1: BASE, y2: BASE, class: "ax" }, g);
    ys.forEach((y, i) => { const v = SEA.years[y], h = (v / Vmax) * HH, x = X0 + i * (W / ys.length), hot = y === "2015" || y === "2026";
      const r = vb(g, x, BASE, bw2, h, hot ? "fire" : "land", tS + 0.3 + i * 0.05, 0.7);
      void r;
      if (hot || i % 2 === 0) T(g, x + bw2 / 2, BASE + 30, "’" + y.slice(2), "yr-lab" + (hot ? " hot" : ""), "middle");
      if (hot) say(g, x + bw2 / 2 + 3, BASE - h - 24, nf(v), "yr-num", "middle", tS + 0.8 + i * 0.05); });
    src(tS, t1, "NASA FIRMS, VIIRS on Suomi NPP, cleaned by the study");
  }
  {
    // West Kalimantan past its own 2015; the worst week came early
    const t0 = at("season.5", -0.3), tW = word("season.5", "worst", -0.3), t1 = at("season.6", -0.3), tN = word("season.5", "West", -0.3);
    tl.to(RL.sparks, { k: 0, duration: 0.4 }, t0); tl.to(RL, { dim: 0.42, duration: 0.5 }, t0);
    tl.set(HP, { fill: { "61": lin(255, 140, 70, 0.75) }, k: 0, key: "wkal" }, t0);
    tl.to(HP, { k: 1, duration: 0.8, ease: "sine.out" }, tN);
    tl.to(HP, { k: 0, duration: 0.5 }, tW);                       // the province lit while it is named; gone before the worst week
    tl.to(RL, { camLon: 108.6, camLat: -12.5, camAlt: 7.5, tgtLon: 110.6, tgtLat: 0.0, duration: 2.6, ease: "sine.inOut" }, tN);
    // the label beside the lit province, over the sea to its west, not on the orange (2026's figure is orange too)
    label3d("relief", "<small>West Kalimantan</small>2015: " + nf(F("wkal_2015")) + "<br><b>2026: " + nf(F("wkal_2026")) + "</b>", { lon: 108.9, lat: -0.2, alt: 0.1, dx: -318, dy: -18 }, tN + 0.7, tW - 0.1, { cls: "place side rt", w: 300 });
    reliefOff(t1 + 0.15);
    const m = scene(t0, t1), g = layer(tW, t1), x0 = LX, y = 480, wk = 9;
    headline(m, "West Kalimantan passed *its own 2015 count*", LX, 118, { size: 50, w: 900, accent: HOT, step: 0.04 }, word("season.5", "passed", -0.3), tW);
    headline(m, "The worst week came *early*", LX, 118, { size: 56, w: 900, accent: HOT, step: 0.05 }, tW + 0.1, null);
    const w26 = SEA.peak["2026"], w15 = SEA.peak["2015"], dOf = (iso) => { const [yy, mm, dd] = iso.split("-").map(Number); return Math.round((Date.UTC(yy, mm - 1, dd) - Date.UTC(yy, 7, 1)) / 86400000); };
    svgEl("rect", { x: x0 - 30, y: y - 104, width: 92 * wk + 60, height: 320, rx: 18, fill: "rgba(6,10,18,0.66)" }, g);
    ["Aug", "Sep", "Oct"].forEach((mo, i) => T(g, x0 + [0, 31, 61][i] * wk, y - 18, mo, "mstrip-t"));
    for (let d = 0; d < 92; d++) { svgEl("rect", { x: x0 + d * wk, y, width: wk - 2, height: 34, rx: 2, class: "daycell" }, g); svgEl("rect", { x: x0 + d * wk, y: y + 94, width: wk - 2, height: 34, rx: 2, class: "daycell" }, g); }
    const xa = x0 + dOf(w26.from) * wk - 2, xb = x0 + dOf(w15.from) * wk - 2, tE = word("season.5", "eleven", -0.2);
    const r26 = svgEl("rect", { x: xa, y: y - 6, width: 7 * wk - 2, height: 46, rx: 6, class: "wk26" }, g), r15 = svgEl("rect", { x: xb, y: y + 88, width: 7 * wk - 2, height: 46, rx: 6, class: "wk15" }, g);
    tl.fromTo(r26, { autoAlpha: 0 }, { autoAlpha: 1, duration: 0.3 }, tW + 0.3);
    tl.fromTo(r15, { autoAlpha: 0 }, { autoAlpha: 1, duration: 0.3 }, tE);
    say(g, x0, y - 62, "2026's worst week: " + dayMonth(w26.from) + " to " + dayMonth(w26.to), "wk-lab hot", "start", tW + 0.5);
    say(g, x0, y + 176, "2015's worst week: " + dayMonth(w15.from) + " to " + dayMonth(w15.to), "wk-lab", "start", tE);
    const ln = svgEl("path", { d: "M" + xb + " " + (y + 64) + "H" + (xa + 8) + "M" + (xa + 20) + " " + (y + 54) + "L" + (xa + 6) + " " + (y + 64) + "L" + (xa + 20) + " " + (y + 74), class: "gap-line" }, g); on(ln, tE + 0.2, null, { in: 0.35 });
    say(g, xb + 14, y + 72, "11 days earlier in the year", "wk-lab hot", "start", tE + 0.3);
    src(t0, t1, "NASA FIRMS, VIIRS on Suomi NPP, cleaned by the study");
  }
  {
    // El Niño on the globe: the Pacific turns into view with the rain clouds still over Indonesia; on "warming" the sea's warmth against
    // normal fades in (NOAA OISST v2.1, the 7 days centred on the weekly index's peak), the tongue of warm water along the equator,
    // Niño 3.4 outlined on top; on "pushes" the rain clouds drift east, away from Indonesia. season.7: the camera closes in on the box,
    // and the week's value is put on it
    const t0 = at("season.6", -0.3), t7 = at("season.7", -0.3), tS = word("season.7", "past", -0.35), tW = word("season.6", "warming", -0.2), tP = word("season.6", "pushes", -0.3), t33 = word("season.7", "more", -0.2);
    tl.set(SP, { rot: 0, lookR: 0, shiftX: 0.24, shiftY: -0.04, fov: 30, sunLat: 2, clouds: 0.5, chase: 0, camLat: 2, camDist: 5.4 }, t0);
    tl.set(SP.drape, { tex: "t-sst", k: 0, gain: 1.25 }, t0 - 0.02);
    tl.set(SP.storm, { lon: 121, lat: -1, r: 13, k: 0.9 }, t0 - 0.02);
    tl.fromTo(SP, { on: 0 }, { on: 1, duration: 0.6, ease: "sine.out", immediateRender: false }, t0);
    tl.fromTo(SP, { camLon: 148, sunLon: 168 }, { camLon: 176, sunLon: 190, duration: t7 - t0, ease: "sine.inOut", immediateRender: false }, t0);   // (a short turn: Indonesia stays well inside the globe while it is named)
    tl.to(SP, { camLon: 206, camLat: 0, camDist: 4.6, shiftY: -0.07, sunLon: 214, duration: tS - t7, ease: "sine.inOut" }, t7);
    tl.fromTo(SP.regions[0], { k: 0 }, { k: 1, duration: 0.9, ease: "power2.out", immediateRender: false }, tW);
    tl.to(SP.drape, { k: 1, duration: 1.3, ease: "sine.inOut" }, tW);
    tl.to(SP, { clouds: 0.16, duration: 1.3 }, tW);
    tl.to(SP.storm, { lon: 176, r: 15, duration: 2.8, ease: "power1.inOut" }, tP);
    tl.to(SP, { on: 0, duration: 0.4, ease: "sine.in" }, tS - 0.4);
    tl.set(SP.storm, { k: 0 }, tS + 0.05); tl.set(SP.drape, { k: 0 }, tS + 0.05); tl.set(SP.regions[0], { k: 0 }, tS + 0.05); tl.set(SP, { clouds: 0.5 }, tS + 0.05);
    label3d("space", "Indonesia", { lon: 113, lat: 2, alt: 40, dx: 18, dy: -18 }, t0 + 0.5, t7 - 0.05, { cls: "place side", w: 220 });   // (kept while the word is said)
    label3d("space", "Rain clouds", { lon: 121, lat: 9, alt: 60, dx: -30, dy: -40 }, t0 + 0.9, tP + 3.2, { cls: "place", w: 220 });
    { const A = V.d3().anchors[V.d3().anchors.length - 1]; tl.to(A, { lon: 176, duration: 2.8, ease: "power1.inOut" }, tP); }
    label3d("space", "<small>Niño 3.4</small>where El Niño is measured", { lon: 215, lat: -5, dx: -250, dy: 18 }, word("season.6", "warming", 0.3), t33 - 0.1, { w: 360, cls: "promise" });
    label3d("space", "<small>Week of " + dayMonth(F("nino_wk_d")) + " " + F("nino_wk_d").slice(0, 4) + "</small>+" + F("nino_wk_v").toFixed(1) + " °C<em>on the traditional weekly index</em>", { lon: 215, lat: 7, dx: -190, dy: -150 }, t33, tS - 0.1, { w: 380, cls: "promise" });
    const m = scene(t0, t7);
    tag(m, "El Niño", "A warming of the Pacific along the equator", LX, 170, word("season.6", "El", -0.2), null, { w: 680, cls: "amber" });
    tag(m, "", "It pushes rain away from Indonesia", LX, 330, word("season.6", "pushes", -0.3), null, { w: 680 });
    // the key: the ramp as the globe shows it, over the ocean's blue
    { const g = layer(tW + 0.3, t33 - 0.3), K0 = D.sst, oc = [29, 79, 138], X0 = LX, KY = 590, KW = 560, KH = 24, lim = K0.lim, [a0, a1, e0, e1] = K0.alpha;
      const hex = (h) => [1, 3, 5].map((i) => parseInt(h.slice(i, i + 2), 16)), at3 = (v) => { const xs = K0.stops.map((q) => q[0]); let i = 0; while (i < xs.length - 2 && v > xs[i + 1]) i++; const f = (v - xs[i]) / (xs[i + 1] - xs[i]), A = hex(K0.stops[i][1]), B = hex(K0.stops[i + 1][1]); return A.map((c, j) => c + (B[j] - c) * f); };
      const lg = svgEl("linearGradient", { id: "sst-key", x1: 0, x2: 1, y1: 0, y2: 0 }, DEFS);
      for (let i = 0; i <= 32; i++) { const v = -lim + (2 * lim * i) / 32, tt = Math.min(1, Math.max(0, (Math.abs(v) - e0) / (e1 - e0))), a = a0 + a1 * tt * tt * (3 - 2 * tt), c = at3(v).map((x, j) => Math.round(oc[j] + (x - oc[j]) * a));
        svgEl("stop", { offset: (100 * i) / 32 + "%", "stop-color": "rgb(" + c.join(",") + ")" }, lg); }
      T(g, X0, KY - 22, "Sea surface against normal, week of " + dayMonth(F("nino_wk_d")) + " " + F("nino_wk_d").slice(0, 4), "key-t");
      svgEl("rect", { x: X0, y: KY, width: KW, height: KH, rx: 5, fill: "url(#sst-key)", stroke: "rgba(228,235,242,0.35)", "stroke-width": 1 }, g);
      [[-lim, "−" + lim], [0, "0"], [lim, "+" + lim + " °C"]].forEach(([v, s0]) => T(g, X0 + ((v + lim) / (2 * lim)) * KW, KY + KH + 30, s0, "key-n", v < 0 ? "start" : v > 0 ? "end" : "middle"));
      T(g, X0, KY + KH + 62, "colder", "key-n cold", "start"); T(g, X0 + KW, KY + KH + 62, "warmer", "key-n warm", "end");
      T(g, X0, KY + KH + 96, "Normal: the " + K0.base + " average", "key-s");
      on(g, tW + 0.3, null, { in: 0.5 }); }
    src(t0, tS, "NOAA Climate Prediction Center: weekly Niño 3.4 · sea surface: NOAA OISST v2.1 (NCEI), " + dayMonth(D.sst.from) + " to " + dayMonth(D.sst.to) + " 2026 · Earth: NASA Blue Marble", { x: LX, anchor: "start" });
    // the two rulers, as solid bars in the studio: a glass track for each scale, the bar rising in it, a plate at the mark it is held against
    const t1 = at("season.8", -0.3), K = 1.5, X1 = -2.1, X2 = 2.1, tN = word("season.7", "NOAA's", -0.25), tJ = word("season.7", "July", -0.2), tBh = word("season.7", "behind", -0.3);
    shot(tS, t1, { tx: 0, ty: 2.75, tz: 0, dist: 20.5, az: -15, el: 11, shiftX: 0.1, shiftY: 0.02 }, { fin: 0.5, fout: 0.4 });
    move(tS, t1 - tS, { az: -5, dist: 19.6 });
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
    lab("The traditional weekly index<em>2026's highest week, early October</em>", X1, 0, 1.3, tS + 0.3, t1 - 0.05, "lab34", { w: 400, dy: 22 });
    lab("+" + F("nino_wk_v").toFixed(1) + " °C", X1, F("nino_wk_v") * K, 0, tS + 1.7, t1 - 0.05, "amberword", { w: 240, dy: -96 });
    lab("its 2015 high", X1 - 1.5, F("nino_prev_v") * K, 0, word("season.7", "2015", -0.2), t1 - 0.05, "side-r reflab", { w: 300, dx: -312, dy: -22 });
    lab("NOAA's official index<em>July to September 2026</em>", X2, 0, 1.3, tN, t1 - 0.05, "lab34", { w: 400, dy: 22 });
    lab("+" + F("roni_2026").toFixed(2) + " °C", X2 - 0.85, F("roni_2026") * K, 0, tJ + 1.0, t1 - 0.05, "side-r cyword", { w: 240, dx: -284, dy: 8 });   // (below 1997's plate, clear of it)
    lab("1997: +" + F("roni_1997").toFixed(2) + " °C", X2 + 1.5, F("roni_1997") * K, 0, tBh + 0.2, t1 - 0.05, "side reflab", { w: 300, dx: 12, dy: -22 });
    const m2 = scene(t7, t1);
    headline(m2, "How strong? *It depends on the ruler*", LX, 110, { size: 50, w: 880, accent: HOT, step: 0.05 }, t7 + 0.1, null);
    tag(m2, "", "<em>As NOAA's weekly table stood on " + longDate(F("nino_read_d")) + "</em>", LX, 250, t33, null, { w: 640 });   // (NOAA revises its latest weeks: the value is the one that stood then)
    tag(m2, "", "<em>NOAA's official index allows for the warming of the whole tropical ocean</em>", LX, 470, word("season.7", "allows", -0.2), null, { w: 560 });
    means(m2, "On either ruler, a strong El Niño", LX, 700, word("season.7", "behind", -0.1), null, { w: 640, kicker: "" });
    src(tS, t1, "NOAA Climate Prediction Center: weekly Niño 3.4 and the relative Oceanic Niño Index", { x: LX, anchor: "start" });
  }
  {
    const { t0, t1 } = inShort("season.8", { em: ["worst", "fire", "season"], w: 860 });
    const g = layer(t0, t1, "cut"), base = 690, HH = 430, x = [1230, 1490], val = [F("y2015"), F("y2026")];
    svgEl("line", { x1: 1200, x2: 1720, y1: base, y2: base, class: "ax" }, g);
    val.forEach((v, i) => { const h = (v / val[0]) * HH; vb(g, x[i], base, 150, h, i ? "fire" : "land", t0 + 0.4 + i * 0.3, 0.8); say(g, x[i] + 75, base + 42, i ? "2026" : "2015", "heap-lab" + (i ? " hot" : ""), "middle", t0 + 0.5 + i * 0.3); say(g, x[i] + 82, base - h - 28, nf(v), "yr-num", "middle", t0 + 1.0 + i * 0.3); });
    src(t0, t1, "Fire detections, 1 August to 16 October: NASA FIRMS, VIIRS on Suomi NPP · NOAA CPC");
  }

  // ═════════════ 3 · why peat burns ═════════════
  {
    // peatland in 3D: a block of swamp forest cut open, its peat in layers over grey clay, the water up at the surface; the camera comes
    // round it, and on "peat" the layers light up. peat.2: the same ground long before, a little peat under standing water; dead leaves
    // drop in and it piles up, layer on layer, as the line is said; on "water" the soaked peat shows
    const t0 = at("peat.1", -0.5), t2 = at("peat.2", -0.3), t1 = at("peat.3", -0.3), tP = word("peat.1", "peat", -0.15), tWa = word("peat.2", "water", -0.3);
    burnRnd(408);
    const P = peatU({ wet: 0.3 }, t0, t1 + 0.1), m = scene(t0, t1);
    shot(t0, t1, { tx: 0.5, ty: 2.4, tz: 0, dist: 25, az: -36, el: 23, shiftX: 0.21, shiftY: 0.04 }, { fin: 0.7, fout: 0.45 });
    move(t0, t2 - t0 - 0.3, { az: -20, el: 17, dist: 23 });
    tl.to(P, { hl: 1, duration: 0.5, ease: "sine.out" }, tP);
    tl.to(P, { hl: 0.3, duration: 0.55 }, tP + 0.75);              // (done before peat.2 resets it)
    spot("Peat", -4.3, 1.75, 2.22, tP, t2 - 0.25, { w: 200 });
    spot("Swamp forest", 3.6, 5.2, 0.4, t0 + 1.4, t2 - 0.25, { w: 280, cls: "rt", dx: -298 });     // (pointing left: the camera's turn carries it toward the right edge)
    // peat.2, after a short dip: the same ground long before
    tl.to(U, { on: 0, duration: 0.22, ease: "sine.in" }, t2 - 0.22);
    tl.set(P, { build: 0.3, pond: 0.16, fall: 1, hl: 0, wet: 0.35 }, t2);
    tl.set(U, { tx: -0.3, ty: 2.1, dist: 21, az: -8, el: 10, shiftX: 0.21, shiftY: 0.03 }, t2);
    tl.to(U, { on: 1, duration: 0.3, ease: "sine.out" }, t2);
    tl.to(P, { build: 1, duration: t1 - t2 - 0.5, ease: "sine.inOut" }, t2 + 0.2);
    move(t2 + 0.3, t1 - t2 - 0.6, { az: -16, el: 13, dist: 21.5, ty: 2.4 });
    tl.to(P, { wet: 1, duration: 0.6 }, tWa);
    ask(m, "Why does it burn so hard, and for so long?", "Much of it burns on peat.", LX, 140, t0 + 0.2, word("peat.1", "Much", -0.3), null, { w: 700, cls: "hot" });
    tag(m, "Peat", "Soil made of dead plants that never rotted, because they lay under water", LX, 400, word("peat.2", "dead", -0.3), null, { w: 600, cls: "amber" });
    src(t0, t1, "Illustration");
  }
  {
    // how much land: the peat squares light up on the map
    const t0 = at("peat.3", -0.3), tS = word("peat.3", "Picture", -0.3);
    reliefOn(t0, Object.assign({}, DUSK, WEST, { borders: 0.3, dim: 0.45 }));
    tl.set(RL.sparks, { k: 0, n: 0 }, t0 - 0.05);
    tl.set(RL.overlay, { a: "t-peat", b: "t-peat", box: D.peat_box, k: 0, wipe: 1, dark: 0.15, rep: 0 }, t0 - 0.05);
    tl.to(RL.overlay, { k: 1.3, duration: 1.2, ease: "sine.inOut" }, word("peat.3", "covers", -0.2));
    tl.fromTo(RL, { camAlt: 13 }, { camAlt: 12.2, duration: tS - t0, ease: "sine.inOut", immediateRender: false }, t0);
    tl.to(RL.overlay, { k: 0, duration: 0.4 }, tS - 0.2); reliefOff(tS + 0.2);
    const m = scene(t0, tS);
    hero(m, LX, 170, pc(F("peat_land_lo")) + " to " + pc(F("peat_land_hi")) + "%", { pre: "Peat's share of the land in this study", sub: "the range: three different peat maps", size: 110, color: "hot", w: 760 }, word("peat.3", "12", -0.3), null);
    src(t0, tS, "Lit: every square with any peat, " + F("peat_cells") + " of " + nf(F("land_cells")) + "; peat fills only part of most of them · PEATGRIDS (Widyastuti et al. 2025), CC BY 4.0 · relief: ETOPO 2022");
  }
  {
    // seven equal pieces; a hundred sparks fall one by one: about half on the one piece of peat
    const tS = word("peat.3", "Picture", -0.3), t1 = at("peat.5", -0.3), g = layer(tS, t1, "push"), m = scene(tS, t1, "push"), tF = word("peat.3", "one", -0.3), tD = word("peat.4", "drop", -0.1), tE = word("peat.4", "other", 0.6), tH = word("peat.4", "46", -0.2);
    tag(m, "", "The land in this study, cut into seven equal pieces", LX, 104, tS + 0.1, null, { w: 1100 });
    for (let i = 0; i < 7; i++) on(block(g, pieceX(i), PY, PW, PH, "earth", { depth: PD }), tS + 0.2 + i * 0.14, null, { y: 18, in: 0.4 });
    on(block(g, pieceX(0), PY, PW, PH, "peat", { depth: PD }), tF, null, { in: 0.4 });
    say(g, pieceX(0) + PW / 2, PY + PH / 2 + 12, "Peat", "lbl2 ink", "middle", tF + 0.1);
    const NP = Math.round(((F("peat_det_lo") + F("peat_det_hi")) / 2) * 100), order = []; for (let i = 0; i < 100; i++) order.push(i < NP ? 1 : 0);   // the middle of the three peat maps' range
    for (let i = 99; i > 0; i--) { const j = Math.floor(rnd() * (i + 1)), tt = order[i]; order[i] = order[j]; order[j] = tt; }
    const yL = 742, xR0 = 470, cL = T(g, pieceX(0), yL, "0", "big-c hot"), cR = T(g, xR0, yL, "0", "big-c soft");
    on(cL, tD, null, { in: 0.3 }); on(cR, tD, null, { in: 0.3 });
    say(g, pieceX(0), yL + 42, "on the one piece of peat", "small-c", "start", tD + 0.1); say(g, xR0, yL + 42, "on the other six pieces", "small-c", "start", tD + 0.1);
    // the sparks pile up on the piece they land on, so the height of each pile is its share: 8 to a row
    let nL = 0, nR = 0; const fill = [0, 0, 0, 0, 0, 0, 0], sp = 26, per = 8, slot = (pi) => { const k = fill[pi]++; return [pieceX(pi) + PD / 2 + 6 + (k % per) * sp + 6, PY - PD / 2 - 14 - Math.floor(k / per) * sp]; };
    order.forEach((isPeat, i) => { const t = tD + (i / 100) * (tE - tD), pi = isPeat ? 0 : 1 + (nR % 6), [x, y] = slot(pi), c = svgEl("circle", { cx: x.toFixed(1), cy: y.toFixed(1), r: 10, class: "sparkdot" }, g);
      tl.fromTo(c, { autoAlpha: 0, y: -(y - 350) }, { autoAlpha: 1, y: 0, duration: 0.36, ease: "power2.in" }, t);
      if (isPeat) { nL++; tl.set(cL, { textContent: String(nL) }, t + 0.36); } else { nR++; tl.set(cR, { textContent: String(nR) }, t + 0.36); } });
    hero(m, LX, 150, pc(F("peat_det_lo")) + " to " + pc(F("peat_det_hi")) + " percent", { pre: "Fire detections since 2012, on that one piece of peat", sub: "on " + pc(F("peat_land_lo")) + " to " + pc(F("peat_land_hi")) + "% of the land", size: 84, color: "hot", w: 760 }, tH, null);
    tag(m, "", "The other six pieces share the rest", 950, 230, word("peat.4", "other", -0.2), null, { w: 800 });
    tag(m, "", "<em>Drawn at " + NP + "%. Three peat maps give " + pc(F("peat_det_lo")) + " to " + pc(F("peat_det_hi")) + "%</em>", 880, 720, tH + 0.4, null, { w: 920 });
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
    panel(t0, t1);
    shot(t0, t1, { tx: 0.6, ty: 2.3, tz: 0, dist: 23.5, az: -26, el: 20, shiftX: 0.21, shiftY: 0.03 }, { fin: 0.6, fout: 0.45 });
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
    spot("Fire, under the surface", -1.9, top - 0.45, 2.22, tB + 0.6, tR - 0.1, { w: 340, cls: "hotspot" });
    // peat.6: the law, on a staff at the canal's edge
    tl.to(P, { fire: 0.3, smoke: 0.15, duration: 1.2 }, tR);
    move(tR, 1.8, { tx: 0.9, ty: 2.3, dist: 13.5, az: 4, el: 7 });
    tl.to(P, { staff: 1, duration: 0.7, ease: "power2.out" }, tLaw);
    tl.to(P, { law: 1, duration: 0.5 }, tN);
    spot(F("wt_limit").toFixed(1) + " m below the surface", LW + 0.08, top - F("wt_limit"), 2.25, tN + 0.2, t1 - 0.1, { w: 330 });
    spot("The water: deeper than that", LW + 0.08, top - 1.53, 2.25, tWt, t1 - 0.1, { w: 360 });
    headline(m, "Normally, peat is *too wet* for fire to spread underground", LX, 124, { w: 680, size: 48, accent: "#7FD4F0", step: 0.05 }, t0 + 0.2, tR);
    tag(m, "", "Canals drain it, and the water drops", LX, 320, tC, tR, { w: 660 });
    tag(m, "", "Dry peat can burn underground, out of sight, for weeks or even months", LX, 420, tD, tR, { w: 660, cls: "amber" });
    src(t0, tR, "Illustration · NASA Science, 2026 · Nikonovas et al. 2020");
    tag(m, "", "Since 2014, Indonesian law on planted peat", LX, 120, tR + 0.1, null, { w: 720 });
    hero(m, LX, 190, F("wt_limit").toFixed(1) + " metres", { pre: "Water deeper than this below the surface", sub: "counts as damaged peat", size: 96, color: "cy", w: 720 }, word("peat.6", "0.4", -0.4), null);
    means(m, "About knee deep", LX, 470, word("peat.6", "knee", -0.3), null, { w: 660, kicker: "That's" });
    src(tR, t1, "Illustration · Government Regulation 71/2014");
  }
  {
    const { t0, t1 } = inShort("peat.7", { em: ["but", "wet,"], w: 830 });
    const tK = word("peat.7", "Kept", -0.35), g = layer(t0, tK + 0.15, "cut"), x0 = 1040, w = 104, y = 420, h = 92;
    for (let i = 0; i < 7; i++) on(block(g, x0 + i * (w + 8), y, w, h, i ? "earth" : "peat", { depth: 12 }), t0 + 0.3 + i * 0.05, null, { in: 0.3 });
    { const NP = Math.round(((F("peat_det_lo") + F("peat_det_hi")) / 2) * 100), fill = [0, 0, 0, 0, 0, 0, 0]; for (let i = 0; i < 100; i++) { const pi = i < NP ? 0 : 1 + ((i - NP) % 6), k = fill[pi]++, cx = x0 + pi * (w + 8) + 12 + (k % 8) * 12, cy = y - 22 - Math.floor(k / 8) * 12; on(svgEl("circle", { cx, cy, r: 4.8, class: "sparkdot" }, g), t0 + 0.7 + i * 0.012, null, { in: 0.2 }); } }
    say(g, x0, y + h + 44, pc(F("peat_land_lo")) + " to " + pc(F("peat_land_hi")) + "% of the land", "small-c", "start", t0 + 0.6); say(g, x0, y + h + 78, pc(F("peat_det_lo")) + " to " + pc(F("peat_det_hi")) + "% of the fire detections", "small-c", "start", t0 + 1.1);
    // "Kept wet": the drained block again, its water rising back to the surface and the top wet again
    const P = peatU({ canal: 1, table: 0.8, drop: 1.6, dry: 1, wet: 0.8 }, tK, t1 + 0.1);
    shot(tK, t1, { tx: 0.7, ty: 2.4, tz: 0, dist: 23, az: -22, el: 18, shiftX: 0.22, shiftY: 0.03 }, { fin: 0.6, fout: 0.5 });
    move(tK, t1 - tK, { az: -9, dist: 22 });
    tl.to(P, { table: 0.02, drop: 0.12, dry: 0, duration: 2.4, ease: "power2.inOut" }, tK + 0.4);
  }
