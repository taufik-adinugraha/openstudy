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
    // satellites see heat: a pass over the islands, the real Earth below
    const tP0 = at("season.2", -0.3), tP1 = word("season.2", "marks", -0.2), dP = tP1 - tP0, A0 = -3.6, A1 = 3.6, tOn = tP0 + 0.5, alongAt = (t) => A0 + ((A1 - A0) * (t - tP0)) / (dP + 0.6);
    tl.set(ST, { lon0: 108, lat0: -1, heading: -12, alt: 824, size: 0.0007, swathKm: 3000, veil: 0.2, from: alongAt(tOn), frame: 0, paint: 0 }, tP0);
    tl.set(SP, { rot: 0, chase: 0, lookLon: 110, lookLat: -1, lookR: 1, camLon: 113, camLat: -24, camDist: 1.62, shiftX: 0.12, shiftY: -0.1, fov: 40, sunLon: 100, sunLat: -3, clouds: 0.22, cloudShift: 0.014 }, tP0);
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
    src(tP0, tP1 + 0.2, "Earth: NASA Blue Marble · 3D model: NASA/Brian E. Kumanchik; NASA/Christian A. Lopez, NASA 3D Resources", { x: LX, anchor: "start", y: 852 });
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
    means(m, "About 4,000 new marks of heat every day, for eleven weeks", LX, 372, tD, null, { w: 780, kicker: "That's" });
    dd.forEach((v, i) => { const r = svgEl("rect", { x: x0 + i * bw, y: base - (v / mx) * H, width: bw - 2, height: (v / mx) * H, class: "yrbar hot2", fill: "#C7743E" }, g); V.origin(r, (x0 + i * bw) + " " + base); tl.fromTo(r, { scaleY: 0 }, { scaleY: 1, duration: 0.4, ease: "power2.out" }, tD + 0.2 + i * 0.012); });
    const yA = base - (avg / mx) * H, al = svgEl("line", { x1: x0 - 6, x2: x0 + dd.length * bw + 8, y1: yA, y2: yA, class: "dashline" }, g); on(al, tD + 1.2, null, { in: 0.4 });
    say(g, x0 + dd.length * bw + 16, yA + 8, "the average day", "small-c", "start", tD + 1.3);
    // fifteen seasons
    const ys = Object.keys(SEA.years), Vmax = Math.max(...Object.values(SEA.years)), X0 = 1010, W = 790, BASE = 780, HH = 540, bw2 = W / ys.length - 13;
    tag(m, "", "Fire detections, 1 August to 16 October, each year", X0, 110, tS + 0.1, null, { w: 800, cls: "small-tag" });
    svgEl("line", { x1: X0 - 8, x2: X0 + W, y1: BASE, y2: BASE, class: "ax" }, g);
    ys.forEach((y, i) => { const v = SEA.years[y], h = (v / Vmax) * HH, x = X0 + i * (W / ys.length), hot = y === "2015" || y === "2026";
      const r = vb(g, x, BASE, bw2, h, hot ? "fire" : "land", tS + 0.3 + i * 0.05, 0.7, { depth: 7 });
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
    tl.to(HP, { k: 0, duration: 0.5 }, t1 - 0.5);
    tl.to(RL, { camLon: 108.6, camLat: -12.5, camAlt: 7.5, tgtLon: 110.6, tgtLat: 0.0, duration: 2.6, ease: "sine.inOut" }, tN);
    place("<small>West Kalimantan</small>2015: " + nf(F("wkal_2015")) + "<br><b>2026: " + nf(F("wkal_2026")) + "</b>", D.centres["61"][0], D.centres["61"][1], tN + 0.7, tW - 0.1, { w: 300 });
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
    // El Niño: the globe turns to the Pacific, the patch where it's measured outlined on the equator; then two rulers, each named
    const t0 = at("season.6", -0.3), t7 = at("season.7", -0.3), t1 = at("season.8", -0.3);
    tl.set(SP, { rot: 0, lookR: 0, shiftX: 0.24, shiftY: -0.05, fov: 30, sunLat: 2, clouds: 0.55, chase: 0, camLat: 2, camDist: 5.4 }, t0);
    tl.fromTo(SP, { on: 0 }, { on: 1, duration: 0.6, ease: "sine.out", immediateRender: false }, t0);
    tl.fromTo(SP, { camLon: 148, sunLon: 168 }, { camLon: 205, sunLon: 215, duration: t7 - t0 + 2, ease: "sine.inOut", immediateRender: false }, t0);
    tl.fromTo(SP.regions[0], { k: 0 }, { k: 1, duration: 0.9, ease: "power2.out", immediateRender: false }, word("season.6", "warming", -0.2));
    tl.to(SP, { on: 0, duration: 0.5, ease: "sine.in" }, t1 + 0.1);
    label3d("space", "<small>Niño 3.4</small>where El Niño is measured", { lon: 215, lat: 7, dx: -180, dy: -118 }, word("season.6", "warming", 0.3), t1, { w: 360, cls: "promise" });
    const m = scene(t0, t7);
    tag(m, "El Niño", "A warming of the Pacific along the equator", LX, 170, word("season.6", "El", -0.2), null, { w: 680, cls: "amber" });
    tag(m, "", "It pushes rain away from Indonesia", LX, 330, word("season.6", "pushes", -0.3), null, { w: 680 });
    src(t0, t1, "NOAA Climate Prediction Center: weekly Niño 3.4 and the relative Oceanic Niño Index · Earth: NASA Blue Marble", { x: LX, anchor: "start" });
    const m2 = scene(t7, t1), g2 = layer(t7, t1);
    headline(m2, "How strong? *It depends on the ruler*", LX, 110, { size: 50, w: 880, accent: HOT, step: 0.05 }, t7 + 0.1, null);
    const base = 650, Hh = 340, K = Hh / 3.6;
    const ruler = (x, name, sub, v, ref, refLab, t, cls) => {
      on(block(g2, x, base - Hh, 70, Hh, "track", { depth: 4 }), t - 0.4, null, { in: 0.3 });
      vb(g2, x, base, 70, v * K, cls, t, 1.1, { depth: 4 });
      const yr = base - ref * K, ln = svgEl("line", { x1: x - 14, x2: x + 96, y1: yr, y2: yr, class: "therm-ref" }, g2); on(ln, t + 0.7, null, { in: 0.3 });
      say(g2, x + 106, yr + (cls === "fire" ? 30 : -14), refLab, "therm-reflab", "start", t + 0.8);
      say(g2, x + 106, base - v * K + (cls === "fire" ? -6 : 56), "+" + (v < 2 ? v.toFixed(2) : v.toFixed(1)) + " °C", "therm-num" + (cls === "fire" ? " hot" : ""), "start", t + 0.9);
      say(g2, x, base + 42, name, "therm-lab", "start", t - 0.3); say(g2, x, base + 74, sub, "therm-sub", "start", t - 0.2);
    };
    ruler(LX, "The traditional weekly index", "2026's highest week, early October", F("nino_wk_v"), F("nino_prev_v"), "its 2015 high", word("season.7", "traditional", -0.1), "fire");
    ruler(LX + 370, "NOAA's official index", "July to September 2026", F("roni_2026"), F("roni_1997"), "1997: +" + F("roni_1997").toFixed(2) + " °C", word("season.7", "NOAA's", -0.1), "cy");
    tag(m2, "", "<em>It allows for the warming of the whole tropical ocean</em>", LX + 370, 196, word("season.7", "allows", -0.2), null, { w: 400 });
    means(m2, "On either ruler, a strong El Niño", LX, 766, word("season.7", "behind", -0.1), null, { w: 700, kicker: "" });
  }
  {
    const { t0, t1 } = inShort("season.8", { em: ["worst", "fire", "season"], w: 860 });
    const g = layer(t0, t1, "cut"), base = 690, HH = 430, x = [1230, 1490], val = [F("y2015"), F("y2026")];
    svgEl("line", { x1: 1200, x2: 1720, y1: base, y2: base, class: "ax" }, g);
    val.forEach((v, i) => { const h = (v / val[0]) * HH; vb(g, x[i], base, 150, h, i ? "fire" : "land", t0 + 0.4 + i * 0.3, 0.8, { depth: 14 }); say(g, x[i] + 75, base + 42, i ? "2026" : "2015", "heap-lab" + (i ? " hot" : ""), "middle", t0 + 0.5 + i * 0.3); say(g, x[i] + 82, base - h - 28, nf(v), "yr-num", "middle", t0 + 1.0 + i * 0.3); });
    src(t0, t1, "Fire detections, 1 August to 16 October: NASA FIRMS, VIIRS on Suomi NPP · NOAA CPC");
  }

  // ═════════════ 3 · why peat burns ═════════════
  {
    // the cut-away, with what peat is
    const t0 = at("peat.1", -0.5), t1 = at("peat.3", -0.3), g = layer(t0, t1), S1 = peatSection(g, {}), m = scene(t0, t1);
    tl.fromTo(S1.g, { autoAlpha: 0, y: 40 }, { autoAlpha: 1, y: 0, duration: 0.7, ease: "power3.out" }, t0);
    ask(m, "Why does it burn so hard, and for so long?", "Much of it burns on peat.", LX, 140, t0 + 0.2, word("peat.1", "Much", -0.3), null, { w: 700, cls: "hot" });
    callout(S1.X + 480, S1.G + 200, LX + 620, 560, "<small>Peat</small>Soil made of dead plants that never rotted, because they lay under water", word("peat.2", "dead", -0.3), t1, { dir: -1, w: 590 });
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
    // the canal cuts in, the water drops, the fire creeps under the surface; then the law's line, on a ruler
    const t0 = at("peat.5", -0.3), t1 = at("peat.7", -0.3), g = layer(t0, t1, "push"), Sc = peatSection(g, { x: 860, y: 230, w: 960, h: 540 }), m = scene(t0, t1, "push");
    const tC = word("peat.5", "canals", -0.2), tD = word("peat.5", "lower", -0.2), tF = word("peat.5", "dry", -0.3), tR = at("peat.6", -0.2);
    tl.fromTo(Sc.canal, { autoAlpha: 0, scaleY: 0, transformOrigin: "50% 0%" }, { autoAlpha: 1, scaleY: 1, duration: 0.7, ease: "power2.out" }, tC);
    tl.to(Sc.wat, { y: 120, duration: 1.6, ease: "power2.inOut" }, tD);
    tl.fromTo(Sc.glow, { autoAlpha: 0, attr: { rx: 20, ry: 12 } }, { autoAlpha: 1, attr: { rx: 120, ry: 34 }, duration: 3.0, ease: "power1.inOut" }, tF);
    tl.to(Sc.glow, { attr: { cx: Sc.X + Sc.W * 0.42 }, duration: 3.6, ease: "sine.inOut" }, tF + 0.6);
    wisp(Sc, Sc.X + Sc.W * 0.32, tF + 0.6, 8);
    const rg = svgEl("g", {}, g), rx = Sc.X + Sc.W * 0.84, ry = Sc.G + 8;
    headline(m, "Normally, peat is *too wet* for fire to spread underground", LX, 124, { w: 680, size: 48, accent: "#7FD4F0", step: 0.05 }, t0 + 0.2, tR);
    tag(m, "", "Canals drain it, and the water drops", LX, 320, tC, tR, { w: 660 });
    tag(m, "", "Dry peat can burn underground, out of sight, for weeks or even months", LX, 420, tF, tR, { w: 660, cls: "amber" });
    src(t0, tR, "Illustration · NASA Science, 2026 · Nikonovas et al. 2020");
    svgEl("rect", { x: rx - 14, y: ry - 18, width: 28, height: 250, rx: 5, class: "ruler" }, rg);
    for (let i = 0; i <= 10; i++) svgEl("line", { x1: rx - 14, x2: rx - (i % 5 ? 2 : -8), y1: ry + i * 20, y2: ry + i * 20, class: "ruler-tick" }, rg);
    svgEl("line", { x1: rx - 130, x2: rx + 70, y1: ry + 80, y2: ry + 80, class: "rule-line" }, rg);
    T(rg, rx + 24, ry + 68, F("wt_limit").toFixed(1) + " m", "rule-num", "start");
    tl.fromTo(rg, { autoAlpha: 0 }, { autoAlpha: 1, duration: 0.5 }, tR);
    tag(m, "", "Since 2014, Indonesian law on planted peat", LX, 120, tR + 0.1, null, { w: 720 });
    hero(m, LX, 190, F("wt_limit").toFixed(1) + " metres", { pre: "Water deeper than this below the surface", sub: "counts as damaged peat", size: 96, color: "cy", w: 720 }, word("peat.6", "0.4", -0.4), null);
    means(m, "About knee deep", LX, 470, word("peat.6", "knee", -0.3), null, { w: 660, kicker: "That's" });
    src(tR, t1, "Illustration · Government Regulation 71/2014");
  }
  {
    const { t0, t1 } = inShort("peat.7", { em: ["but", "wet,"], w: 830 });
    const g = layer(t0, t1, "cut"), x0 = 1040, w = 104, y = 420, h = 92;
    for (let i = 0; i < 7; i++) on(block(g, x0 + i * (w + 8), y, w, h, i ? "earth" : "peat", { depth: 12 }), t0 + 0.3 + i * 0.05, null, { in: 0.3 });
    { const NP = Math.round(((F("peat_det_lo") + F("peat_det_hi")) / 2) * 100), fill = [0, 0, 0, 0, 0, 0, 0]; for (let i = 0; i < 100; i++) { const pi = i < NP ? 0 : 1 + ((i - NP) % 6), k = fill[pi]++, cx = x0 + pi * (w + 8) + 12 + (k % 8) * 12, cy = y - 22 - Math.floor(k / 8) * 12; on(svgEl("circle", { cx, cy, r: 4.8, class: "sparkdot" }, g), t0 + 0.7 + i * 0.012, null, { in: 0.2 }); } }
    say(g, x0, y + h + 44, pc(F("peat_land_lo")) + " to " + pc(F("peat_land_hi")) + "% of the land", "small-c", "start", t0 + 0.6); say(g, x0, y + h + 78, pc(F("peat_det_lo")) + " to " + pc(F("peat_det_hi")) + "% of the fire detections", "small-c", "start", t0 + 1.1);
  }
