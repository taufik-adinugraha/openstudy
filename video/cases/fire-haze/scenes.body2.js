  // ═════════════ 4 · can a bad season be seen coming? ═════════════
  {
    // 2026 on one line, March to October: the season's daily fire detections rising behind it, the warnings dropping on it; an arrow from the first to the worst week
    const t0 = at("ahead.1", -0.5), t1 = at("ahead.5", -0.3), g = layer(t0, t1), m = scene(t0, t1);
    const x0 = LX, x1 = RX, y = 700, m0 = Date.UTC(2026, 2, 1), m1 = Date.UTC(2026, 10, 1);
    const X = (iso) => { const [yy, mm, dd] = iso.split("-").map(Number); return x0 + ((Date.UTC(yy, mm - 1, dd) - m0) / (m1 - m0)) * (x1 - x0); };
    svgEl("line", { x1: x0, x2: x1, y1: y, y2: y, class: "tline" }, g);
    ["Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct"].forEach((mo, i) => { const xx = X("2026-" + String(i + 3).padStart(2, "0") + "-01"); svgEl("line", { x1: xx, x2: xx, y1: y - 8, y2: y + 8, class: "tline" }, g); T(g, xx + 6, y + 34, mo, "mstrip-t"); });
    // the fire ridge, 1 August to 16 October 2026 (the record's daily sums)
    const dd = SEA.y26.daily, mx = Math.max(...dd), xs = (i) => X("2026-08-01") + (i / (dd.length - 1)) * (X("2026-10-16") - X("2026-08-01")), top = dd.map((v, i) => xs(i).toFixed(1) + " " + (y - 6 - (v / mx) * 300).toFixed(1));
    const ridge = svgEl("path", { d: "M" + xs(0) + " " + (y - 6) + "L" + top.join("L") + "L" + xs(dd.length - 1) + " " + (y - 6) + "Z", class: "ridge" }, g);
    tl.fromTo(ridge, { autoAlpha: 0 }, { autoAlpha: 1, duration: 1.0 }, t0 + 0.2);
    say(g, RX, y - 330, "fire detections each day, 2026", "ridge-lab", "end", t0 + 0.8);
    ask(m, "Can a bad season be seen coming?", "The dry year, yes. The fires themselves, not well enough.", LX, 110, t0 + 0.2, word("ahead.1", "The", -0.3), at("ahead.2", -0.2), { w: 1180, cls: "hot" });
    const W = [[F("cpc26_d"), "A US forecast: El Niño Watch, " + F("cpc26_pct") + "% chance", "ahead.2", "first", 300], [F("bmkg26_d"), "BMKG, Indonesia's weather agency: a weak to moderate El Niño", "ahead.3", "On", 180], [F("bmkg_cab_d"), "BMKG: El Niño already strong", "ahead.3", "By", 400], [F("asmc26_d").split(" / ")[2], "The region's haze centre: top alert, Level " + F("asmc26_top"), "ahead.3", "and", 490]];
    W.forEach(([iso, txt, lid, w, h], i) => { const x = X(iso), t = word(lid, w, -0.2), left = i >= 2, pn = svgEl("g", {}, g);
      svgEl("line", { x1: x, x2: x, y1: y, y2: y - h, class: "wpin" }, pn); svgEl("circle", { cx: x, cy: y, r: 7, class: "wpin-dot" }, pn);
      T(pn, left ? x - 10 : x + 10, y - h + 6, dayMonth(iso), "wpin-d", left ? "end" : "start"); T(pn, left ? x - 10 : x + 10, y - h + 34, txt, "wpin-t", left ? "end" : "start");
      tl.fromTo(pn, { autoAlpha: 0, y: -24 }, { autoAlpha: 1, y: 0, duration: 0.4, ease: "back.out(1.6)" }, t); });
    headline(m, "The warnings came *early*", LX, 118, { w: 900, size: 56, accent: "#FFB547", step: 0.05 }, at("ahead.2", 0.0), null);
    // the arrow: first warning to worst week
    const tA = at("ahead.4", -0.2), wk = SEA.peak["2026"], xa = X(F("cpc26_d")), xb = X(wk.from), wr = svgEl("rect", { x: xb, y: y - 330, width: X(wk.to) - xb + 4, height: 324, rx: 4, fill: "rgba(255,138,61,0.22)", stroke: "#FFB27A", "stroke-width": 2 }, g);
    tl.fromTo(wr, { autoAlpha: 0 }, { autoAlpha: 1, duration: 0.4 }, word("ahead.4", "worst", -0.3)); say(g, xb + 2, y - 352, "worst week", "ridge-lab", "start", word("ahead.4", "worst", -0.2));
    const ar = svgEl("path", { d: "M" + xa + " " + (y + 66) + "H" + (xb - 8), class: "gap-line" }, g), arH = svgEl("path", { d: "M" + (xb - 24) + " " + (y + 54) + "L" + (xb - 6) + " " + (y + 66) + "L" + (xb - 24) + " " + (y + 78), fill: "none", stroke: "#FFE7C2", "stroke-width": 3 }, g);
    draw(ar, tA, 1.0, "power1.inOut"); on(arH, tA + 0.95, null, { in: 0.2 });
    say(g, (xa + xb) / 2, y + 112, "more than five months", "gap-lab", "middle", word("ahead.4", "five", -0.3));
    tag(m, "", "<em>By the calendar. The first warnings were about El Niño, not fire. Testing the forecasts comes next</em>", LX, 204, tA, null, { w: 700 });
    src(t0, t1, "NOAA CPC · BMKG · ASEAN Specialised Meteorological Centre, as quoted with their dates · fire: NASA FIRMS");
  }
  {
    // fifteen seasons, two orders: where the 1 July forecasts put them, where they came out; 2012's thread crosses far
    const t0 = at("ahead.5", -0.3), t1 = at("ahead.7", -0.3), g = layer(t0, t1, "push"), m = scene(t0, t1, "push"), xL = 1040, xR = 1560, y0 = 190, dy = 40, tO = word("ahead.5", "They", -0.2);
    say(g, xL - 20, y0 - 50, "1 July forecast", "rk-head", "middle", t0 + 0.2); say(g, xR + 20, y0 - 50, "how much land had fire", "rk-head", "middle", t0 + 0.2);
    const rows = D.ranks.slice().sort((a, b) => a[1] - b[1]), hotT = at("ahead.6", -0.1);
    rows.forEach(([yr, p, o], i) => { const yl = y0 + (p - 1) * dy, yr2 = y0 + (o - 1) * dy, hot = yr === 2012;
      const ln = svgEl("path", { d: "M" + (xL + 60) + " " + yl + "C" + (xL + xR) / 2 + " " + yl + " " + (xL + xR) / 2 + " " + yr2 + " " + (xR - 60) + " " + yr2, class: "rk-line" }, g);
      V.draw(ln, tO + 0.2 + i * 0.08, 0.6);
      const a = T(g, xL + 40, yl + 8, String(yr), "rk-yr", "end"), b = T(g, xR - 40, yr2 + 8, String(yr), "rk-yr");
      tl.fromTo([a, b], { autoAlpha: 0 }, { autoAlpha: 1, duration: 0.3 }, t0 + 0.4 + i * 0.05);
      if (hot) { tl.to(ln, { stroke: "#FF8A3D", strokeWidth: 5, duration: 0.4 }, hotT); tl.to([a, b], { fill: "#FF9A4A", duration: 0.4 }, hotT); } });
    headline(m, "The 1 July forecasts, *put to the test*", LX, 118, { w: 760, size: 54, accent: HOT, step: 0.05 }, t0 + 0.1, null);
    tag(m, "", "<em>Live since " + (F("reforecast_to") + 1) + ". Before that, re-forecasts run later</em>", LX, 256, word("ahead.5", "live", -0.2), null, { w: 760 });
    tag(m, "Forecasts that start on 1 July", "Fifteen seasons in nearly the right order", LX, 320, tO, null, { w: 760, cls: "amber" });
    tag(m, "", "<em>Rank correlation " + F("an1_rho").toFixed(2) + " (1 is the exact order)</em>", LX, 430, word("ahead.5", "nearly", -0.1), null, { w: 700 });
    means(m, "The forecast's order and the real one nearly match", LX, 490, word("ahead.5", "That", -0.2, 3), at("ahead.6", -0.2), { w: 760 });
    tag(m, "But 2012", "The forecasts ranked it sixth. By how much land had fire each day, it was the third-worst season<em>That's squares with fire each day, not the total count of fire detections. That one miss failed the test set before it ran</em>", LX, 490, hotT, null, { w: 760, cls: "coral" });
    src(t0, t1, "Seasonal dryness forecasts: Copernicus Emergency Management Service (CC BY 4.0) · the study's own ranking");
  }
  {
    // the warning level set in advance: each season's 1 July forecast of September dryness on the peat, under the level fixed beforehand; none reaches it
    const t0 = at("ahead.7", -0.3), t1 = at("ahead.8", -0.3), g = layer(t0, t1, "push"), m = scene(t0, t1, "push"), yrs = Object.keys(D.warn.fc).sort(), x0 = 960, w = 850, base = 740, lineY = 210, K = (base - lineY) / D.warn.level, tW = word("ahead.7", "level", -0.3), tB = word("ahead.7", "That", -0.2), tS = word("ahead.7", "So", -0.2);
    const wl = svgEl("line", { x1: x0 - 20, x2: x0 + w, y1: lineY, y2: lineY, class: "warnline" }, g);
    V.origin(wl, (x0 - 20) + " " + lineY); tl.fromTo(wl, { scaleX: 0 }, { scaleX: 1, duration: 0.7, ease: "power2.out" }, tW);
    say(g, x0 + w, lineY - 16, "the warning level this study set in advance", "warn-lab", "end", tW + 0.3);
    yrs.forEach((yr, i) => { const x = x0 + i * (w / yrs.length) + 8, h = D.warn.fc[yr] * K, bad = D.bad[yr]; vb(g, x, base, 34, h, bad ? "fire" : "land", tB + i * 0.05, 0.8, { depth: 8 }); on(T(g, x + 17, base + 30, "’" + String(yr).slice(2), "yr-lab" + (bad ? " hot" : ""), "middle"), tB + i * 0.05, null, { in: 0.3 }); });
    const nBad = Object.values(D.bad).filter(Boolean).length;
    headline(m, "This study wrote down *its own rule*, in advance", LX, 118, { w: 760, size: 54, accent: "#FFB547", step: 0.05 }, t0 + 0.1, tS);
    headline(m, "It would have warned of *none of the " + ["", "", "", "", "", "five"][nBad] + " worst*", LX, 118, { w: 760, size: 54, accent: HOT, step: 0.05 }, tS + 0.05, null);
    tag(m, "", "<em>The study's own rule, written in October 2026 and tried on past seasons, not an agency's alarm. Bars: each season's 1 July forecast of how dry the peat would be in September. Orange: the five worst seasons. A simpler El Niño-only rule, reported beside it, caught " + D.enso.hits + " of the five, with " + D.enso.false_alarms + " false alarms</em>", LX, 330, word("ahead.7", "This", -0.1), null, { w: 720 });
    means(m, "A smoke alarm set too high to ring", LX, 506, word("ahead.7", "Think", -0.2), null, { w: 720, kicker: "Think of" });
    { const tT = word("ahead.7", "Think", -0.1), cx = 330, cy = 760, R0 = 150, P0 = (a, r) => [cx + r * Math.cos((a * Math.PI) / 180), cy + r * Math.sin((a * Math.PI) / 180)], arc = (a0, a1) => { const [x0, y0] = P0(a0, R0), [x1, y1] = P0(a1, R0); return "M" + x0 + " " + y0 + "A" + R0 + " " + R0 + " 0 0 1 " + x1 + " " + y1; }, d = svgEl("g", {}, g);
      svgEl("path", { d: arc(180, 360), class: "dial-track small" }, d); svgEl("path", { d: arc(318, 360), class: "dial-red small" }, d);
      const nd = svgEl("path", { d: "M" + (cx - 5) + " " + cy + "L" + cx + " " + (cy - R0 + 18) + "L" + (cx + 5) + " " + cy + "Z", class: "dial-needle" }, d); svgEl("circle", { cx, cy, r: 9, class: "dial-hub" }, d); V.origin(nd, cx + " " + cy);
      on(d, tT, null, { in: 0.35 }); tl.fromTo(nd, { rotation: -88 }, { rotation: 36, duration: 1.2, ease: "power2.out" }, tT + 0.2); }
    src(t0, t1, "Dryness forecasts: Copernicus Emergency Management Service (CC BY 4.0) · the warning level: the study's plan, set before the test");
  }
  {
    // each step held: forecast, dryness, fire; within a season, no signal a week better than the calendar
    const t0 = at("ahead.8", -0.3), t1 = at("ahead.10", -0.3), m = scene(t0, t1, "push"), tW = at("ahead.9", -0.2), g = layer(t0, tW, "push"), tA = word("ahead.8", "drier", -0.2), tB = word("ahead.8", "matched", -0.2), Y0 = 300;
    headline(m, "Each step held up *on its own*", LX, 130, { w: 1400, size: 58, accent: "#8FE0A8", step: 0.05 }, t0 + 0.1, tW);
    // 1 the forecast: the fifteen seasons' two orders, small
    { const G1 = svgEl("g", {}, g), xL = 170, xR = 520, y0 = Y0, dy = 20; D.ranks.forEach(([yr, p, o]) => svgEl("path", { d: "M" + xL + " " + (y0 + (p - 1) * dy) + "C" + (xL + xR) / 2 + " " + (y0 + (p - 1) * dy) + " " + (xL + xR) / 2 + " " + (y0 + (o - 1) * dy) + " " + xR + " " + (y0 + (o - 1) * dy), class: "rk-line" }, G1)); on(G1, t0 + 0.4, null, { in: 0.5 }); say(g, (xL + xR) / 2, Y0 + 330, "The forecast", "heap-lab", "middle", t0 + 0.5); }
    // 2 how dry the ground got: a block of peat, dried from the top
    { const x = 780, w = 340, H = 240, y = Y0 + 20; on(block(g, x, y, w, H, "peat", { depth: 16 }), tA - 0.2, null, { y: 14, in: 0.4 }); const dry = svgEl("rect", { x, y, width: w, height: H * 0.55, fill: "#B08A52" }, g); V.origin(dry, x + " " + y); tl.fromTo(dry, { scaleY: 0 }, { scaleY: 1, duration: 0.8, ease: "power2.out" }, tA); say(g, x + w / 2, Y0 + 330, "How dry the ground got", "heap-lab", "middle", tA); }
    // 3 how much burned: a heap of embers
    heap(g, 1520, Y0 + 262, 90, tB, 200); say(g, 1520, Y0 + 330, "How much burned", "heap-lab", "middle", tB);
    [[640, tA], [1230, tB]].forEach(([x, t]) => { const a = svgEl("path", { d: "M" + (x - 56) + " " + (Y0 + 130) + "H" + (x + 56) + "M" + (x + 40) + " " + (Y0 + 116) + "L" + (x + 58) + " " + (Y0 + 130) + "L" + (x + 40) + " " + (Y0 + 144), class: "chain-arrow" }, g); on(a, t - 0.1, null, { in: 0.3 }); const ck = T(g, x, Y0 + 104, "✓", "ok-mark", "middle"); on(ck, t + 0.3, null, { in: 0.3 }); });
    tag(m, "Within a season", "No signal both rose reliably ahead of a province's fires and dated their start at least a week better than the calendar<em>The calendar: simply guessing each province's usual date</em>", LX, 120, tW + 0.2, null, { w: 1400, cls: "amber" });
    means(m, "Nothing tested here can tell a province which week its fires will take off", LX, 336, word("ahead.9", "calendar", -0.3), null, { w: 1300 });
    const rg = layer(tW, t1), yT = 700, xT = LX, wT = 1700, wkW = (F("an3_days") / 77) * wT, dd = SEA.y26.daily, mx = Math.max(...dd), xs = (i) => xT + (i / (dd.length - 1)) * wT, top = dd.map((v, i) => xs(i).toFixed(1) + " " + (yT - 6 - (v / mx) * 190).toFixed(1)), ridge = svgEl("path", { d: "M" + xs(0) + " " + (yT - 6) + "L" + top.join("L") + "L" + xs(dd.length - 1) + " " + (yT - 6) + "Z", class: "ridge" }, rg);
    tl.fromTo(ridge, { autoAlpha: 0 }, { autoAlpha: 1, duration: 0.6 }, tW + 0.2);
    svgEl("rect", { x: xT, y: yT, width: wT, height: 14, rx: 7, class: "pbar-bg" }, rg);
    say(rg, xT + wT, yT + 56, "2026's fire detections each day, all provinces, 1 August to 16 October", "small-c", "end", tW + 0.3);
    const wb = svgEl("rect", { x: xT + 620, y: yT - 16, width: wkW, height: 46, rx: 8, class: "wk26" }, rg); on(wb, word("ahead.9", "week", -0.2), null, { in: 0.4 });
    say(rg, xT, yT + 56, "One week: what a signal had to beat", "wk-lab hot", "start", word("ahead.9", "week", -0.1));
    src(t0, t1, "The study's own tests: forecasts and dryness from Copernicus (CC BY 4.0); fire from NASA FIRMS");
  }
  {
    const { t0, t1 } = inShort("ahead.10", { em: ["coming.", "not", "yet."], w: 840 });
    const g = layer(t0, t1, "cut"), x0 = 1130, y0 = 330, tY = word("ahead.10", "dry", -0.1), tN = word("ahead.10", "not", -0.1);
    on(block(g, x0, y0, 150, 110, "peat", { depth: 12 }), tY, null, { y: 12, in: 0.4 }); on(svgEl("rect", { x: x0, y: y0, width: 150, height: 56, fill: "#B08A52" }, g), tY + 0.2, null, { in: 0.4 });
    { const ck = T(g, x0 + 200, y0 + 70, "✓", "ok-mark", "middle"); on(ck, tY + 0.4, null, { in: 0.3 }); } say(g, x0 + 240, y0 + 66, "A dry year", "lbl3", "start", tY + 0.3);
    const yW = 560, cellW = 19; for (let d = 0; d < 7; d++) on(svgEl("rect", { x: x0 + d * cellW + 8, y: yW, width: cellW - 3, height: 70, rx: 3, class: "daycell" }, g), tN - 0.5 + d * 0.04, null, { in: 0.25 });
    { const ck = T(g, x0 + 200, yW + 48, "✕", "ok-mark", "middle"); ck.style.setProperty("fill", "#F26D5B"); on(ck, tN + 0.2, null, { in: 0.3 }); } say(g, x0 + 240, yW + 46, "Which week", "lbl3", "start", tN);
  }

  // ═════════════ 5 · who is burning? ═════════════
  {
    // Central Kalimantan at night, 2026's fire on it: the question people ask most
    const t0 = at("who.1", -0.5), t1 = at("who.2", -0.3);
    reliefOn(t0, Object.assign({}, NIGHT, KALI, { borders: 0.25, dim: 0.62, shiftX: 0.24 }));
    tl.set(RL.overlay, { k: 0 }, t0 - 0.05);
    tl.set(RL.sparks, { pts: SEA.y26.pts, n: SEA.y26.pts.length + 300, fallN: 300, h: 0.4, size: 0.012, color: FIRE, k: 0.85 }, t0 - 0.04);
    tl.fromTo(RL, { camAlt: 7.6 }, { camAlt: 6.6, duration: t1 - t0 + 0.6, ease: "sine.inOut", immediateRender: false }, t0);
    reliefOff(t1 + 0.15);
    svgEl("rect", { x: 0, y: 0, width: 1160, height: 1080, fill: "url(#pp-panel)" }, layer(t0, t1));
    const m = scene(t0, t1);
    ask(m, "Who is burning?", "Satellites cannot say.", LX, 150, word("who.1", "who", -0.2), word("who.1", "Satellites", -0.2), null, { cls: "hot", w: 800 });
    tag(m, "", "They show where land burned, not who lit the fire", LX, 340, word("who.1", "They", -0.2), null, { w: 720 });
    src(t0, t1, "2026's fire detections: NASA FIRMS · night lights: NASA Black Marble · relief: ETOPO 2022");
  }
  {
    // good at where: a burned patch and the detections' rings; then ten patches, nine with a mark close by
    const t0 = at("who.2", -0.3), tS = word("who.2", "So", -0.3), t1 = at("who.3", -0.3), g = layer(t0, tS, "push"), m = scene(t0, tS, "push"), cx = 1320, cy = 480;
    const pts = []; for (let i = 0; i < 26; i++) { const a = (i / 26) * 2 * Math.PI, r = 250 + 70 * Math.sin(3 * a) + 40 * Math.cos(5 * a + 1) + (rnd() - 0.5) * 30; pts.push([cx + Math.cos(a) * r * 1.25, cy + Math.sin(a) * r * 0.8]); }
    const patch = svgEl("path", { d: poly(pts), class: "burn" }, g);
    tl.fromTo(patch, { autoAlpha: 0, scale: 0.9, transformOrigin: cx + "px " + cy + "px" }, { autoAlpha: 1, scale: 1, duration: 0.6 }, t0 + 0.1);
    for (let i = 0; i < 46; i++) { const a = rnd() * 2 * Math.PI, rr = Math.sqrt(rnd()) * 230, x = cx + Math.cos(a) * rr * 1.25, y = cy + Math.sin(a) * rr * 0.78, r = svgEl("circle", { cx: x, cy: y, r: 62, class: "kmring" }, g), d = svgEl("circle", { cx: x, cy: y, r: 5, class: "ember-dot" }, g);
      tl.fromTo(d, { autoAlpha: 0 }, { autoAlpha: 1, duration: 0.2 }, word("who.2", "burned", -0.2) + i * 0.03);
      tl.fromTo(r, { autoAlpha: 0, attr: { r: 6 } }, { autoAlpha: 1, attr: { r: 62 }, duration: 0.5, ease: "power2.out" }, word("who.2", "kilometre", -0.3) + i * 0.02); }
    hero(m, LX, 210, pc(F("pp4a")) + "%", { pre: "of the land that burned in 2019", sub: "lay within a kilometre of a fire detection", w: 620, color: "cy", size: 130 }, word("who.2", "88", -0.3), null);
    say(g, cx, 818, "Illustration of one burned area; the " + pc(F("pp4a")) + "% is the study's count over all of 2019's burned land", "credit-svg", "middle", t0 + 0.5);
    const g2 = layer(tS, t1, "push"), m2 = scene(tS, t1, "push"), tN = word("who.2", "nine", -0.3);
    means(m2, "Of every 10 hectares that burned, about 9 had a fire mark close by", LX, 200, tS + 0.1, null, { w: 680 });
    for (let i = 0; i < 10; i++) { const X0 = 960 + (i % 5) * 172, Y0 = 280 + Math.floor(i / 5) * 230, ps = []; for (let j = 0; j < 12; j++) { const a = (j / 12) * 2 * Math.PI, r = 58 + 14 * Math.sin(3 * a + i) + (rnd() - 0.5) * 12; ps.push([X0 + Math.cos(a) * r * 1.08, Y0 + Math.sin(a) * r * 0.88]); }
      on(svgEl("path", { d: poly(ps), class: "burn" }, g2), tS + 0.3 + i * 0.06, null, { in: 0.3 });
      if (i < 9) { const d = svgEl("circle", { cx: X0, cy: Y0, r: 8, class: "ember-dot" }, g2), rg = svgEl("circle", { cx: X0, cy: Y0, r: 42, class: "kmring" }, g2); on([d, rg], tN + i * 0.1, null, { in: 0.3 }); } }
    src(t0, t1, "Burned area 2019: Gaveau et al. 2021 (Sentinel-2), CC BY 4.0 · fire detections: NASA FIRMS");
  }
  {
    // canals and roads through peat: their one-kilometre bands cover most of the peat; the fire starts fall inside; the pull, on a dial
    const t0 = at("who.3", -0.3), t1 = at("who.5", -0.3), g = layer(t0, t1, "push"), m = scene(t0, t1, "push"), x0 = 940, y0 = 150, W = 880, H = 640, tB = word("who.4", "71", -0.6), tD = word("who.4", "84", -0.3);
    svgEl("rect", { x: x0, y: y0, width: W, height: H, rx: 20, class: "peatland" }, g);
    svgEl("rect", { x: x0, y: y0, width: W, height: H, rx: 20 }, svgEl("clipPath", { id: "peat-clip" }, DEFS));
    say(g, x0 + W - 18, y0 + H + 28, "Illustration to scale. Pale bands: within a kilometre, " + pc(F("pp3_a")) + " of every 100 parts. Dots: fires' starts", "small-c", "end", tB + 0.2);
    const cg = svgEl("g", { "clip-path": "url(#peat-clip)" }, g);
    const lines = ["M960 240C1160 220 1360 280 1800 230", "M1000 150C1040 340 1020 580 1080 790", "M960 530C1200 550 1500 480 1800 570", "M1500 150C1460 340 1540 580 1480 790", "M1180 150C1250 300 1240 430 1300 530"];
    const bands = lines.map((d) => svgEl("path", { d, class: "kmband" }, cg)), ls = lines.map((d, i) => svgEl("path", { d, class: i % 2 ? "road" : "canal2" }, cg));
    ls.forEach((l, i) => draw(l, word("who.3", "canals", -0.2) + i * 0.15, 0.9));
    bands.forEach((b) => tl.fromTo(b, { autoAlpha: 0 }, { autoAlpha: 1, duration: 0.6 }, tB));
    const CB = [[[960, 240], [1160, 220], [1360, 280], [1800, 230]], [[1000, 150], [1040, 340], [1020, 580], [1080, 790]], [[960, 530], [1200, 550], [1500, 480], [1800, 570]], [[1500, 150], [1460, 340], [1540, 580], [1480, 790]], [[1180, 150], [1250, 300], [1240, 430], [1300, 530]]], PTS = CB.flatMap((q) => Array.from({ length: 61 }, (_, i) => V.bez(q, i / 60))), far = (x, y) => Math.min(...PTS.map(([a, b]) => Math.hypot(x - a, y - b)));
    for (let i = 0; i < 40; i++) { const near = i % 20 < 17; let x, y; do { x = 960 + rnd() * 840; y = 170 + rnd() * 600; } while (near ? far(x, y) > 70 : far(x, y) < 84);    // 34 of 40 inside the bands: 85 of every 100
      const d = svgEl("circle", { cx: x.toFixed(1), cy: y.toFixed(1), r: 6, class: "start-dot" }, g); tl.fromTo(d, { autoAlpha: 0, y: -30 }, { autoAlpha: 1, y: 0, duration: 0.3 }, tD + i * 0.035); }
    tag(m, "", "<span class='s-canal'>Canals</span> and <span class='s-road'>roads</span> on the peat", LX, 150, t0 + 0.3, null, { w: 720 });
    const HG = 92, Y1 = 330, Y2 = 540, KK = 640;
    tag(m, "", "Burned peat, in fires that started within a kilometre of one", LX, Y1 - 44, tD, null, { w: 760, cls: "small-tag" });
    hb(g, LX, Y1, KK * F("pp3_s_lo"), HG - 34, "fire", tD + 0.1, 0.9, { depth: 10 }); hb(g, LX + KK * F("pp3_s_lo"), Y1, KK * (F("pp3_s_hi") - F("pp3_s_lo")), HG - 34, "range coral", tD + 0.9, 0.3, { depth: 10, plain: true });
    say(g, LX + KK * F("pp3_s_hi") + 24, Y1 + 42, pc(F("pp3_s_lo")) + " to " + pc(F("pp3_s_hi")) + "%", "mid amber", "start", tD + 0.8);
    tag(m, "", "All peat within a kilometre of one, burned or not", LX, Y2 - 44, tB + 0.2, null, { w: 760, cls: "small-tag" });
    hb(g, LX, Y2, KK * F("pp3_a"), HG - 34, "land", tB + 0.3, 0.9, { depth: 10 });
    say(g, LX + KK * F("pp3_a") + 24, Y2 + 42, pc(F("pp3_a")) + "%", "mid", "start", tB + 1.0);
    tag(m, "", "It lies that close anyway", LX, Y2 + 86, word("who.4", "anyway", -0.3), null, { w: 700 });
    src(t0, t1, "Illustration · canals: Dadap et al. 2021, 2017 imagery (CC BY 3.0) · roads: © OpenStreetMap, ODbL, October 2026 · both used for every season · starts: Global Fire Atlas (Andela et al.), CC BY 4.0, and first detections");
  }
  {
    // the peat as 100 equal squares, 71 of them near a canal or road. One fire mark on each: what the land alone would suggest. Marks hop from the far squares to the near ones
    // until the near ones hold about 86 (who.5); the rest hop too, which is the most it could be (who.6); they hop back, and one square of each kind is pulled out (who.7)
    const t0 = at("who.5", -0.3), t6 = at("who.6", -0.25), t7 = at("who.7", -0.25), t1 = at("who.8", -0.3), g = layer(t0, t1, "push"), m = scene(t0, t1, "push"), r2 = V.rng(20261106);
    const A = pc(F("pp3_a")), LO = pc(F("pp3_s_lo")), HI = pc(F("pp3_s_hi")), MID = Math.round(((F("pp3_s_lo") + F("pp3_s_hi")) / 2) * 100), E = F("pp3_e_lo").toFixed(1), TOP = (1 / F("pp3_a")).toFixed(1);
    const C = 58, TS = 50, GX = 1040, GY = 218, tile = (i) => [GX + Math.floor(i / 10) * C, GY + (i % 10) * C], ctr = (i) => { const [x, y] = tile(i); return [x + TS / 2, y + TS / 2]; };
    const mix2 = (a) => { for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(r2() * (i + 1)), x = a[i]; a[i] = a[j]; a[j] = x; } return a; };
    const nearI = mix2(Array.from({ length: A }, (_, i) => i)), farI = mix2(Array.from({ length: 100 - A }, (_, i) => A + i));
    for (let i = 0; i < 100; i++) { const [x, y] = tile(i), [cx, cy] = ctr(i); on(svgEl("rect", { x, y, width: TS, height: TS, rx: 8, class: "ptile " + (i < A ? "near" : "far") }, g), t0 + 0.1 + i * 0.004, null, { in: 0.25 }); if (i >= A) on(svgEl("circle", { cx, cy, r: 11, class: "phole" }, g), t0 + 0.5, null, { in: 0.25 }); }
    say(g, GX, 110, "The peat as 100 equal squares", "small-c", "start", t0 + 0.2);
    say(g, GX, 818, "One mark: 1 part in 100 of the burned peat, where its fire started", "heap-sub", "start", at("who.5", 0.3));
    const cN = T(g, GX + 112, 194, String(A), "big-c hot", "end"), cF = T(g, GX + 7 * C + 76, 194, String(100 - A), "big-c soft", "end"), tM0 = at("who.5", 0.2);
    on(cN, tM0, null, { in: 0.3 }); on(cF, tM0, null, { in: 0.3 });
    say(g, GX + 124, 190, "near a canal or road", "small-c", "start", tM0); say(g, GX + 7 * C + 84, 190, "further away", "small-c", "start", tM0);
    // one mark on every square; those of the far squares are the ones that hop
    const marks = {}; for (let i = 0; i < 100; i++) { const [cx, cy] = ctr(i), c = svgEl("circle", { cx, cy, r: 11, fill: "url(#a-ember)", class: "pmark" }, g); tl.fromTo(c, { autoAlpha: 0 }, { autoAlpha: 1, duration: 0.2 }, tM0 + i * 0.008); marks[i] = c; }
    const hop = (c, x0, y0, x1, y1, t, d) => { const yT = Math.max(GY + 6, Math.min(y0, y1) - 60); tl.fromTo(c, { attr: { cx: x0 } }, { attr: { cx: x1 }, duration: d, ease: "sine.inOut", immediateRender: false }, t); tl.fromTo(c, { attr: { cy: y0 } }, { attr: { cy: yT }, duration: d / 2, ease: "power2.out", immediateRender: false }, t); tl.fromTo(c, { attr: { cy: yT } }, { attr: { cy: y1 }, duration: d / 2, ease: "power2.in", immediateRender: false }, t + d / 2); };
    const land = (k) => { const [cx, cy] = ctr(nearI[k]); return [cx + 13, cy - 13]; }, across = (k, t, d) => { const [x0, y0] = ctr(farI[k]), [x1, y1] = land(k); hop(marks[farI[k]], x0, y0, x1, y1, t, d); tl.set(cN, { textContent: String(A + k + 1) }, t + d); tl.set(cF, { textContent: String(100 - A - k - 1) }, t + d); };
    // who.5: about 86 near
    const tH = word("who.5", "about", -0.1), N1 = MID - A; for (let k = 0; k < N1; k++) across(k, tH + k * 0.09, 0.6);
    headline(m, "About *" + E + " times* as much burned peat as the land alone would suggest", LX, 130, { w: 800, size: 52, accent: HOT, step: 0.05 }, t0 + 0.15, t6);
    tag(m, "The land alone", "A mark on every square: " + A + " near them, " + (100 - A) + " further away", LX, 330, at("who.5", 0.3), t6, { w: 840 });
    tag(m, "The burned peat", LO + " to " + HI + " from fires near them. Drawn here at " + MID, LX, 470, tH, t6, { w: 760, cls: "amber" });
    hero(m, LX, 590, MID + " ÷ " + A + " = about " + E, { size: 70, color: "hot", w: 780 }, word("who.5", "land", -0.3), t6);
    // who.6: the most it could be
    const tM = word("who.6", "most", -0.2), NF = 100 - A; for (let k = N1; k < NF; k++) across(k, tM + (k - N1) * 0.08, 0.6);
    const x1 = GX - 5, y1 = GY - 5, band = svgEl("path", { d: "M" + x1 + " " + y1 + "H" + (GX + 7 * C + TS + 5) + "V" + (GY + TS + 5) + "H" + (GX + 6 * C + TS + 5) + "V" + (GY + 9 * C + TS + 5) + "H" + x1 + "Z", class: "pband" }, g); on(band, word("who.6", "With", -0.1), t7, { in: 0.35 });
    headline(m, "The most it could have been: *about " + TOP + " times*", LX, 130, { w: 800, size: 52, accent: "#7FE9FF", step: 0.05 }, t6 + 0.1, t7);
    tag(m, "If every fire had started near them", "All 100 marks on those " + A + " squares, and none left to move", LX, 330, tM, t7, { w: 860, cls: "amber" });
    hero(m, LX, 490, "100 ÷ " + A + " = about " + TOP, { size: 70, color: "cy", w: 780 }, word("who.6", "1.4", -0.3), t7);
    tag(m, "", "That's about half way there<em>The study's target, set before its test, was " + F("pp3_mark").toFixed(1) + ": out of reach</em>", LX, 630, word("who.6", "1.4", 0.1), t7, { w: 780 });
    // who.7: they hop back; one square of each kind, side by side
    const tB = at("who.7", -0.1); for (let k = N1; k < NF; k++) { const [x1b, y1b] = land(k), [x0b, y0b] = ctr(farI[k]), t = tB + (k - N1) * 0.03; hop(marks[farI[k]], x1b, y1b, x0b, y0b, t, 0.5); tl.set(cN, { textContent: String(100 - (k - N1 + 1)) }, t + 0.5); tl.set(cF, { textContent: String(k - N1 + 1) }, t + 0.5); }
    const B = 190, YB = 284, XN = 170, XF = 530, tS = word("who.7", "square", -0.2), perN = MID / A, perF = (100 - MID) / (100 - A), tN1 = tS + 0.95, tF1 = tS + 1.75;
    headline(m, "Per square kilometre: about *2 to 3 times* as much burning", LX, 130, { w: 800, size: 52, accent: HOT, step: 0.05 }, t7 + 0.1, null);
    const pull = (x, i, tone, cls, t) => { const big = svgEl("g", {}, g), [cx, cy] = ctr(i), [tx, ty] = tile(i), mx = x + B / 2, my = YB + B / 2, ring = svgEl("rect", { x: tx - 3, y: ty - 3, width: TS + 6, height: TS + 6, rx: 10, class: "ppick" }, g);
      on(ring, t - 0.3, t + 1.1, { in: 0.2 }); block(big, x, YB, B, B, cls, tone ? { depth: 14, tone } : { depth: 14 }); V.origin(big, mx + " " + my);
      tl.fromTo(big, { autoAlpha: 0, x: cx - mx, y: cy - my, scale: TS / B }, { autoAlpha: 1, x: 0, y: 0, scale: 1, duration: 0.8, ease: "power3.inOut" }, t); return big; };
    const gN = pull(XN, nearI[0], ["#2B5563", "#43808F", "#1C3D49"], "near-big", tS), gF = pull(XF, farI[NF - 1], null, "peat", tS + 0.35), yE = YB + B / 2;
    const tThree = word("who.7", "three", -0.15), R = 30;
    // part of a mark, as a slice of its disc (so the area is the share), inside a dashed ring the size of a whole one
    const slice = (parent, cx, cy, fr) => { const w = svgEl("g", {}, parent), a = fr * 2 * Math.PI; svgEl("circle", { cx, cy, r: R + 5, class: "pring" }, w); svgEl("path", { d: "M" + cx + " " + cy + "L" + cx + " " + (cy - R) + "A" + R + " " + R + " 0 " + (fr > 0.5 ? 1 : 0) + " 1 " + (cx + R * Math.sin(a)).toFixed(1) + " " + (cy - R * Math.cos(a)).toFixed(1) + "Z", fill: "url(#a-ember)" }, w); return w; };
    on(ember(gN, XN + B * 0.28, yE, R, true), tN1, null, { in: 0.25 }); on(slice(gN, XN + B * 0.72, yE, perN - 1), tN1 + 0.2, null, { in: 0.25 });
    on(slice(gF, XF + B / 2, yE, perF), tF1, null, { in: 0.25 });
    say(g, XN + B / 2, YB + B + 44, "near them", "heap-lab", "middle", tS + 0.6); say(g, XF + B / 2, YB + B + 44, "further away", "heap-lab", "middle", tS + 0.95);
    say(g, XN + B / 2, YB + B + 86, MID + " marks ÷ " + A + " squares", "small-c", "middle", tN1); say(g, XF + B / 2, YB + B + 86, (100 - MID) + " marks ÷ " + (100 - A) + " squares", "small-c", "middle", tF1);
    say(g, XN + B / 2, YB + B + 140, "about " + perN.toFixed(1) + " each", "mid amber", "middle", tN1 + 0.2); say(g, XF + B / 2, YB + B + 140, "about " + perF.toFixed(1) + " each", "mid", "middle", tF1 + 0.2);
    { const gx = (XN + B + XF) / 2 + 6, tt = say(g, gx, yE + 16, "2 to 3×", "mid amber", "middle", tThree); void tt; }
    tag(m, "", "<em>Near means within a kilometre. At half a kilometre the same sum gives about " + D.pp3.half_km[0] + " to " + Math.round(D.pp3.half_km[1]) + ", at two about " + Math.round(D.pp3.two_km[0]) + ". Worked out afterwards, not a test set in advance. Being near is not proof of cause</em>", LX, 652, tThree + 0.6, null, { w: 790 });
    tag(m, "", "In 2015 alone, the worst season: about " + D.pp3.y2015[0] + " to " + D.pp3.y2015[1] + " times", LX, 752, word("who.7", "2015", -0.3), null, { w: 800, cls: "amber" });
    src(t0, t1, "The study's own count · canals: Dadap et al. 2021 (CC BY 3.0) · roads: © OpenStreetMap, ODbL · starts: Global Fire Atlas (Andela et al.), CC BY 4.0, and first detections");
  }
  {
    // two ways of placing one fire's start: two pins about 1.2 km apart
    const t0 = at("who.8", -0.3), t1 = at("who.9", -0.3), g = layer(t0, t1, "push"), m = scene(t0, t1, "push"), y = 530, xa = 1110, k = 340;
    svgEl("rect", { x: 930, y: 210, width: 880, height: 530, rx: 20, class: "burn soft" }, g);
    const dx = k * F("pp4b_km"), p1 = svgEl("g", { transform: "translate(" + xa + " " + y + ") scale(1.7)" }, g), p2 = svgEl("g", { transform: "translate(" + (xa + dx) + " " + y + ") scale(1.7)" }, g);
    [p1, p2].forEach((p, i) => { svgEl("path", { d: "M0 0C-16 -22 -22 -34 -22 -46A22 22 0 0 1 22 -46C22 -34 16 -22 0 0Z", class: i ? "pin-b" : "pin-a" }, p); pop(p, word("who.8", "two", -0.1) + i * 0.4, { from: 0.3 }); });
    const gap = svgEl("path", { d: "M" + xa + " " + (y + 26) + "H" + (xa + dx), class: "gap-line" }, g); draw(gap, word("who.8", "1.2", -0.4), 0.6);
    say(g, xa + dx / 2, y + 70, "about " + F("pp4b_km").toFixed(1) + " km", "gap-lab", "middle", word("who.8", "1.2", -0.2));
    say(g, xa, y - 112, "a published fire atlas", "pin-lab", "middle", word("who.8", "two", 0.2)); say(g, xa + dx, y - 112, "the first satellite detection", "pin-lab", "middle", word("who.8", "two", 0.5));
    headline(m, "Two ways of placing one fire's start", LX, 150, { w: 700, size: 56, step: 0.05 }, t0 + 0.2, null);
    tag(m, "", "So where a fire began is known only roughly<em>A start here: the first time a fire was seen, not when it was lit</em>", LX, 380, word("who.8", "So", -0.2), null, { w: 680, cls: "amber" });
    src(t0, t1, "Global Fire Atlas (Andela et al.), CC BY 4.0, against first detections, NASA FIRMS · illustration; the distance is to scale");
  }
  {
    // production forest: its share of the land; an even share of the fire would match it; it held more. Then the other kinds of land, then the stamp
    const t0 = at("who.9", -0.3), t8 = at("who.10", -0.3), t1 = at("who.12", -0.3), g = layer(t0, t8, "push"), m = scene(t0, t8, "push"), X0 = LX, KK = 3000, H1 = 74, Y1 = 380, Y2 = 590;
    const tC = word("who.9", "covers", -0.3), tI = word("who.9", "If", -0.2), tH = word("who.9", "held", -0.2);
    on(box(m, "q-chip", LENS("#9fdbe8") + "<span>On what kind of land?</span>", LX, 100), t0 + 0.15, null, { y: 10, in: 0.35 });
    headline(m, "Fire fell hardest on *state production forest*", LX, 176, { w: 1500, size: 52, accent: "#FF9A4A", step: 0.05 }, word("who.9", "Fire", -0.2), null);
    tag(m, "", "<em>Land the state sets aside for timber, or to convert. \"Hardest\" among the kinds on the forestry and oil-palm maps. The extra fire is on its peat: on other soil it held less than its share</em>", LX, 250, word("who.9", "state", 0.2), null, { w: 1500 });
    [Y1, Y2].forEach((y) => on(block(g, X0, y, 1500, H1, "track", { depth: 14 }), t0 + 0.3, null, { in: 0.4 }));
    tag(m, "", "Its share of the land in the study", X0, Y1 - 44, t0 + 0.4, null, { w: 760, cls: "small-tag" });
    hb(g, X0, Y1, KK * F("prod_land"), H1, "land", tC + 0.1, 0.9, { depth: 14 });
    say(g, X0 + KK * F("prod_land") + 36, Y1 + 52, pc(F("prod_land")) + "%", "huge", "start", tC + 0.8);
    tag(m, "", "Its share of the fire detections", X0, Y2 - 44, t0 + 0.5, null, { w: 760, cls: "small-tag" });
    const dashX = X0 + KK * F("prod_land");
    on(block(g, X0, Y2, KK * F("prod_land"), H1, "track", { depth: 14 }), tI, tH + 0.5, { in: 0.4 });
    hb(g, X0, Y2, KK * F("prod_fire"), H1, "fire", tH, 1.0, { depth: 14 });
    const dl = svgEl("line", { x1: dashX, x2: dashX, y1: Y2 - 30, y2: Y2 + H1 + 28, class: "dashline" }, g); on(dl, tI + 0.1, null, { in: 0.3 });
    say(g, dashX + 12, Y2 + H1 + 46, "if fire fell evenly: " + pc(F("prod_land")) + "%", "therm-reflab", "start", tI + 0.3);
    say(g, X0 + KK * F("prod_fire") + 36, Y2 + 52, pc(F("prod_fire")) + "%", "huge amber", "start", word("who.9", "40", -0.1));
    src(t0, t8, "Fire detections 2012–2026: NASA FIRMS · state forest: Kementerian Kehutanan, SIGAP (June 2026) · totals for the whole study");
    // the other kinds: pairs of bars, grey for land, ember for fire detections
    const g2 = layer(t8, t1, "push"), m2 = scene(t8, t1, "push"), kinds = [["palm_big", "Looks like large oil-palm plantations", "oil"], ["palm_small", "Looks like small oil-palm farms", "small"], ["cons", "Conservation and protection forest", "conservation"]], K2 = 2100, xx = 900, yy0 = 190, dy = 190;
    headline(m2, "Less fire than *their share of the land*", LX, 118, { w: 680, size: 52, accent: "#8FE0A8", step: 0.05 }, t8 + 0.2, at("who.11", -0.2));
    tag(m2, "", "<i class='k-land'></i> share of the land &nbsp; <i class='k-fire'></i> share of the fire detections", LX, 300, t8 + 0.3, at("who.11", -0.2), { w: 700, cls: "small-tag" });
    tag(m2, "", "<em>On its own peat, conservation and protection forest held about " + Math.round(D.land_peat.cons_peat[1]) + " times its share of the land</em>", LX, 350, word("who.10", "conservation", -0.2), at("who.11", -0.2), { w: 700 });
    kinds.forEach(([k, name, w], i) => { const y = yy0 + i * dy, t = word("who.10", w, -0.3);
      say(g2, xx, y - 26, name, "land-name", "start", t);
      hb(g2, xx, y, K2 * F(k + "_land"), 34, "land", t + 0.05, 0.7, { depth: 8, sparks: 2 }); hb(g2, xx, y + 54, K2 * F(k + "_fire"), 34, "fire", t + 0.45, 0.7, { depth: 8, sparks: 2 });
      say(g2, xx + K2 * F(k + "_land") + 20, y + 26, pc(F(k + "_land")) + "%", "land-num", "start", t + 0.6); say(g2, xx + K2 * F(k + "_fire") + 20, y + 80, pc(F(k + "_fire")) + "%", "land-num fire", "start", t + 1.0); });
    const tP = at("who.11", -0.2);
    headline(m2, "The maps show where palm grows, *not who holds a permit*", LX, 118, { w: 680, size: 46, accent: HOT, step: 0.05 }, tP + 0.1, null);
    tag(m2, "", "<em>And state forest can hold companies' permits: the public maps can't separate them</em>", LX, 268, tP + 0.4, null, { w: 680 });
    tag(m2, "", "More fire blames no one. Less fire clears no one", LX, 690, word("who.11", "whose", -0.2), null, { w: 700, cls: "amber" });
    const st = box(m2, "stamp-where", "where fire fell<br><small>not on whose land</small>", LX + 30, 420, 620);
    tl.fromTo(st, { autoAlpha: 0, scale: 1.6, rotation: -10 }, { autoAlpha: 1, scale: 1, rotation: -6, duration: 0.35, ease: "back.out(1.6)" }, word("who.11", "So", -0.1));
    src(t8, t1, "Fire detections 2012–2026: NASA FIRMS · oil palm: Descals et al. 2021 and 2024, CC BY 4.0 · state forest: SIGAP · totals for the whole study");
  }
  {
    const { t0, t1, m } = inShort("who.12", { em: ["where", "kind", "Not", "who"], w: 840, accent: "#7FE9FF" });
    const g = layer(t0, t1, "cut");
    const lab = (y, txt, ok, t, draw0) => { const ic = svgEl("g", {}, g); draw0(ic, 1120, y - 12); on(ic, t, null, { in: 0.3 }); const i = T(g, 1200, y, ok ? "✓" : "✕", "ok-mark", "middle"); if (!ok) i.style.setProperty("fill", "#F26D5B"); on(i, t, null, { in: 0.3 }); say(g, 1246, y - 2, txt, "lbl3", "start", t); };
    lab(350, "Where fire falls", true, word("who.12", "where", -0.1), (q, x, y) => { svgEl("circle", { cx: x, cy: y, r: 30, class: "kmring" }, q); svgEl("circle", { cx: x, cy: y, r: 7, class: "ember-dot" }, q); });
    lab(450, "What kind of land", true, word("who.12", "kind", -0.1), (q, x, y) => { block(q, x - 30, y - 18, 56, 36, "earth", { depth: 8 }); });
    lab(550, "Who lit it", false, word("who.12", "Not", -0.1), (q, x, y) => { svgEl("path", { d: "M" + x + " " + (y + 28) + "C" + (x - 13) + " " + (y + 8) + " " + (x - 18) + " " + (y - 2) + " " + (x - 18) + " " + (y - 12) + "A18 18 0 0 1 " + (x + 18) + " " + (y - 12) + "C" + (x + 18) + " " + (y - 2) + " " + (x + 13) + " " + (y + 8) + " " + x + " " + (y + 28) + "Z", fill: "none", stroke: "#8DA2B6", "stroke-width": 3, "stroke-dasharray": "5 5" }, q); });
    void m;
  }
