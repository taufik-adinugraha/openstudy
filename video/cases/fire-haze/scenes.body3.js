  // ═════════════ 6 · didn't they fix this after 2015? ═════════════
  {
    // the answer, over the peat on the map; the work: each province's dams and wells as a column of light (totals only); the counters
    const t0 = at("stop.1", -0.5), t1 = at("stop.3", -0.3), t2 = at("stop.2", -0.3);
    reliefOn(t0, Object.assign({}, DUSK, WEST, { borders: 0.4, dim: 0.42 }));
    tl.set(RL.overlay, { a: "t-peat", b: "t-peat", box: D.peat_box, k: 0.55, wipe: 1, dark: 0.1, rep: 0 }, t0 - 0.05);
    tl.set(RL.sparks, { k: 0, n: 0 }, t0 - 0.05);
    const cols = Object.entries(D.works).map(([code, w]) => { const n = w.wells + w.blocks + w.infill, [lon, lat] = D.centres[code]; return { lon, lat, h: n * 0.00016, w: 0.36, color: 0x7fd8ff, grow: 0, laser: true, zap: 0, n, code, name: w.name }; }).sort((a, b) => b.n - a.n);
    tl.set(RL, { columns: cols }, t2 - 0.04);
    const tW = word("stop.2", "30,084", -0.5);
    cols.forEach((cl, i) => { const t = tW + i * 0.15; tl.to(cl, { grow: 1, duration: 1.2, ease: "power3.out" }, t); zap3(cl, t, 1.2); });
    const nAll = cols.reduce((a, c) => a + c.n, 0), tLab = tW + 1.2;
    place("<small>" + cols[0].name + "</small>" + nf(cols[0].n) + " works<br><b>about " + Math.round((cols[0].n / F("works")) * 100) + "% of them all</b>", cols[0].lon, cols[0].lat, tLab, t1, { alt: cols[0].h, w: 320 });
    place("<small>" + cols[1].name + "</small>" + nf(cols[1].n) + " works", cols[1].lon, cols[1].lat, tLab + 0.3, t1, { alt: cols[1].h, w: 240, dx: 26, dy: -40 });
    void nAll;
    tl.to(RL.overlay, { k: 0, duration: 0.5 }, t1 - 0.5); reliefOff(t1 + 0.15);
    const m = scene(t0, t2);
    ask(m, "Didn't they fix this after 2015?", "Not fixed.", LX, 150, t0 + 0.2, word("stop.1", "Not", -0.3), null, { cls: "hot", w: 800 });
    tag(m, "", "Peat holds so much of the fire that Indonesia set out to keep it wet", LX, 350, word("stop.1", "Since", -0.2), null, { w: 720 });
    const m2 = scene(t2, t1);
    tag(m2, "New rules", "No draining or burning peat. No new permits on it", LX, 120, t2 + 0.1, null, { w: 700, cls: "amber" });
    hero(m2, LX, 262, F("works"), { pre: "works built to rewet peat, 2015 to 2024", size: 100, color: "cy", w: 620 }, word("stop.2", "30,084", -0.5), null);
    const BY = D.built3; tag(m2, "", "<em>Most in " + BY.from + " to " + BY.to + ": about " + BY.per_day + " a day</em>", LX, 438, word("stop.2", "30,084", 0.4), null, { w: 490 });
    [["wells", "deep wells", "17,488"], ["blocks", "canal blocks", "12,412"]].forEach(([k, lb, w], i) => { const b = box(m2, "kpi", '<span class="num"></span><small>' + lb + "</small>", LX, 500 + i * 142, 310); V.count(b.querySelector(".num"), F(k), word("stop.2", w, -0.5), 1.0); on(b, word("stop.2", w, -0.6), null, { y: 10 }); });
    src(t0, t1, "Works: the peat agency's records (PRIMS; BRGM, now BPGMN), totals by province · peat: PEATGRIDS, CC BY 4.0 · PP 57/2016; Inpres 5/2019");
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
    spot("A canal block", PEAT0.cx + 0.62, top + 0.12, 1.9, tDm + 0.6, tDp - 0.3, { w: 260 });
    spot("A deep well", PEAT0.wx + 0.25, top + 0.55, 2.2, tDp + 0.9, t1 - 0.2, { w: 240 });
    tag(m, "A canal block", "A small dam that holds water in a drainage canal", LX, 130, t0 + 0.2, null, { w: 660 });
    tag(m, "A deep well", "Brings water up to wet the peat and fight fires", LX, 280, word("stop.3", "deep", -0.2), null, { w: 660 });
    hero(m, LX, 470, F("villages"), { pre: "villages in a peat-care programme", sub: "they plan their land and watch for fire", size: 92, w: 640 }, word("stop.3", "1,055", -0.5), null);
    src(t0, t1, "Illustration · villages: the peat agency's records (PRIMS), total");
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
  }
  {
    // the fair test: two columns of ground, dried to the same depth; 2015's embers, then 2026's, about half
    const t0 = at("stop.4", -0.3), t1 = at("stop.6", -0.3), t5 = at("stop.5", -0.3), tB2 = word("stop.5", "But", -0.25), tTw = word("stop.5", "twice", -0.25), tTo = word("stop.5", "totals", -0.25), g = layer(t5, t1, "push"), m = scene(t0, t1, "push"), per = pc(F("pr2")), tot = Math.round((F("pr2_det26") / F("pr2_det15")) * 100), XA = 1010, XB = 1420, W = 300, base = 800, H = 180, dH = 96, tD = t5 + 0.1, tM = word("stop.4", "measured", -0.2), tDry = t5 + 0.15;
    [XA, XB].forEach((x, i) => { on(block(g, x, base - H, W, H, "peat", { depth: 16 }), tD + i * 0.15, null, { y: 16, in: 0.4 });
      const dry = svgEl("rect", { x, y: base - H, width: W, height: dH, fill: "#B08A52" }, g); V.origin(dry, x + " " + (base - H)); tl.fromTo(dry, { scaleY: 0 }, { scaleY: 1, duration: 0.5, ease: "power2.out" }, tDry);
      T(g, x + W / 2, base - H + dH / 2 + 8, "dried this deep", "small-c", "middle").style.setProperty("fill", "#1F1408"); say(g, x + W / 2, base - 26, i ? "2026" : "2015", "heap-lab", "middle", tD + i * 0.15); });
    tag(m, "Did it make a difference?", "The fair test: squares with peat, on days just as dry", LX, 130, t0 + 0.2, null, { w: 760, cls: "amber" });
    tag(m, "", "<em>Dryness here: how deep the drying has reached into the ground, worked out from the weather (the Drought Code), not measured in the peat</em>", LX, 270, tM, null, { w: 720 });
    hundredEmbers(g, XA + 15, 300, 30, 100, "pale", word("stop.5", "2015", -0.4));
    hundredEmbers(g, XB + 15, 300, 30, per, "", word("stop.5", "52", -0.5), 0.02);
    say(g, XA + W / 2, emberTop(300, 30, 100) - 26, "2015: 100", "heap-lab", "middle", word("stop.5", "2015", 0.2)); say(g, XB + W / 2, emberTop(300, 30, per) - 26, "2026: about " + per, "heap-lab hot", "middle", word("stop.5", "52", -0.2), tTo);
    say(g, (XA + XB + W) / 2, 222, "per square with peat, per day that dry", "heap-sub", "middle", word("stop.5", "each", -0.2), tTo); say(g, (XA + XB + W) / 2, 222, "in total, those squares, 1 August to 16 October", "heap-sub", "middle", tTo + 0.1);
    hero(m, LX, 400, "about " + per + "%", { pre: "Fire detections, 2026 as a share of 2015's", sub: "at the same dryness, for each square with peat, each day", size: 110, color: "hot", w: 720 }, word("stop.5", "52", -0.1), tB2);
    // but that dry nearly twice as often: the squares-times-days, to scale; and the 2026 embers fill up to its total
    tag(m, "But", "Peat was that dry nearly twice as often in 2026", LX, 384, tB2 + 0.05, null, { w: 720, cls: "amber" });
    { const KD = 560 / F("pr2_cd26"), xB0 = LX + 86, yA = 496, yB = 566; say(g, LX, yA + 34, "2015", "heap-lab", "start", tB2 + 0.2); say(g, LX, yB + 34, "2026", "heap-lab hot", "start", tTw);
      hb(g, xB0, yA, KD * F("pr2_cd15"), 44, "land", tB2 + 0.2, 0.7, { sparks: 2 }); hb(g, xB0, yB, KD * F("pr2_cd26"), 44, "fire", tTw, 0.8, { sparks: 2 });
      say(g, xB0 + KD * F("pr2_cd15") + 22, yA + 32, nf(F("pr2_cd15")), "land-num", "start", tB2 + 0.8); say(g, xB0 + KD * F("pr2_cd26") - 12, yB + 32, nf(F("pr2_cd26")), "land-num ink-d", "end", tTw + 0.7);
      say(g, LX, yB + 86, "each one: a square with peat, on a day that dry, 1 August to 16 October", "heap-sub", "start", tB2 + 0.5); }
    hundredEmbers(g, XB + 15, 300, 30, tot, "", tTo, 0.02, per);
    say(g, XB + W / 2, emberTop(300, 30, tot) - 26, "2026: about " + tot, "heap-lab hot", "middle", tTo + 0.7);
    means(m, "The two totals came out about level<em>" + nf(F("pr2_det15")) + " and " + nf(F("pr2_det26")) + " fire detections. Over each whole record so far: " + nf(F("pr1_det15")) + " and " + nf(F("pr1_det26")) + "</em>", LX, 678, word("stop.5", "level", -0.4), null, { w: 760, kicker: "So, in those squares, on those days" });
    src(t0, t1, "The study's own count: fire from NASA FIRMS; dryness from Copernicus (ERA5), CC BY 4.0 · embers: one for each fire detection in every hundred");
  }
  {
    // the islands: Sumatra's drop larger than Kalimantan's; West Kalimantan's range spans 2015's level
    const t0 = at("stop.6", -0.3), t1 = at("stop.7", -0.3), g = layer(t0, t1, "push"), m = scene(t0, t1, "push"), x0 = 860, K = 430, y0 = 220;
    const rows = [["Sumatra's peat: about " + pc(D.islands.sumatra[0]) + "%", D.islands.sumatra, word("stop.6", "Sumatra's", -0.2)], ["Kalimantan's peat: about " + pc(D.islands.kalimantan[0]) + "%", D.islands.kalimantan, word("stop.6", "Kalimantan's", -0.2)], ["West Kalimantan's peat: no clear drop", D.islands.wkal, word("stop.6", "West", -0.2)]];
    say(g, x0 + K, y0 - 66, "2015's level: 100", "therm-reflab", "middle", t0 + 0.4);
    rows.forEach(([name, [v, lo, hi], t], i) => { const y = y0 + i * 170, flat = i === 2;
      say(g, x0, y - 12, name, "heap-lab" + (flat ? "" : " hot"), "start", t);
      hb(g, x0, y + 8, K * v, 44, flat ? "land" : "fire", t + 0.05, 0.8, { sparks: 2 });
      { const ci = svgEl("path", { d: "M" + (x0 + K * lo) + " " + (y + 30) + "H" + (x0 + K * hi) + "M" + (x0 + K * lo) + " " + (y + 18) + "V" + (y + 42) + "M" + (x0 + K * hi) + " " + (y + 18) + "V" + (y + 42), class: "ci" }, g); on(ci, t + 0.8, null, { in: 0.3 }); }
      const ref = svgEl("line", { x1: x0 + K, x2: x0 + K, y1: y - 4, y2: y + 66, class: "dashline" }, g); on(ref, t0 + 0.3 + i * 0.1, null, { in: 0.3 }); });
    headline(m, "The drop was *larger on Sumatra's* peat", LX, 150, { w: 660, size: 54, accent: "#FF9A4A", step: 0.05 }, t0 + 0.1, null);
    tag(m, "", "<em>Fire detections in squares with peat, 2026, as a percentage of 2015's at the same dryness. The thin lines: how far each figure could plausibly be off (the 95% range). West Kalimantan's line runs past 2015's level on both sides</em>", LX, 340, t0 + 0.8, null, { w: 640 });
    src(t0, t1, "The study's own count: fire from NASA FIRMS; dryness from Copernicus (ERA5), CC BY 4.0");
  }
  {
    // fires took off later: a stopwatch gains two weeks
    const t0 = at("stop.7", -0.3), t1 = at("stop.8", -0.3), g = layer(t0, t1, "push"), m = scene(t0, t1, "push"), cx = 1390, cy = 440, R = 230, tT = word("stop.7", "two", -0.3), ang = (F("pr4_lag") / 30) * 2 * Math.PI;
    svgEl("circle", { cx, cy, r: R, class: "watch" }, g); svgEl("rect", { x: cx - 20, y: cy - R - 44, width: 40, height: 34, rx: 6, class: "watch" }, g);
    for (let i = 0; i < 30; i++) { const a = (i / 30) * 2 * Math.PI; svgEl("line", { x1: cx + Math.sin(a) * (R - (i % 7 ? 12 : 26)), y1: cy - Math.cos(a) * (R - (i % 7 ? 12 : 26)), x2: cx + Math.sin(a) * (R - 3), y2: cy - Math.cos(a) * (R - 3), class: "dial-tick" }, g); }
    const arc = svgEl("path", { d: "M" + cx + " " + (cy - R + 26) + "A" + (R - 26) + " " + (R - 26) + " 0 0 1 " + (cx + (R - 26) * Math.sin(ang)) + " " + (cy - (R - 26) * Math.cos(ang)), class: "watch-arc" }, g);
    draw(arc, tT, 1.2);
    const hand = svgEl("line", { x1: cx, y1: cy, x2: cx, y2: cy - R + 40, class: "watch-hand" }, g); V.origin(hand, cx + " " + cy);
    tl.fromTo(hand, { rotation: 0 }, { rotation: (ang * 180) / Math.PI, duration: 1.2, ease: "power2.inOut" }, tT);
    say(g, cx, cy + R + 66, "at least two weeks longer", "gap-lab", "middle", tT + 0.6);
    headline(m, "Fires took *longer* to take off once the ground dried", LX, 150, { w: 680, size: 54, accent: "#7FD8FF", step: 0.05 }, t0 + 0.1, null);
    tag(m, "", "Southern Sumatra and Kalimantan, against 2015", LX, 340, word("stop.7", "southern", -0.2), null, { w: 680 });
    tag(m, "", "In two of the three later drought seasons", LX, 430, word("stop.7", "two", -0.2, 2), null, { w: 680, cls: "amber" });
    src(t0, t1, "The study's own count: fire from NASA FIRMS; dryness from Copernicus (ERA5), CC BY 4.0");
  }
  {
    // did the rewetting do it? near the works, more fire in 2019, drawn to the measured ratio; the reason left open
    const t0 = at("stop.8", -0.3), t1 = at("stop.9", -0.3), g = layer(t0, t1, "push"), m = scene(t0, t1, "push"), base = 730, x0 = 1000, hC = 190, hN = hC * F("pr3"), tP = word("stop.8", "Places", -0.2), tS = word("stop.8", "similar", -0.2);
    svgEl("line", { x1: x0 - 40, x2: x0 + 700, y1: base, y2: base, class: "ax" }, g);
    vb(g, x0, base, 240, hN, "fire", tP, 0.9); vb(g, x0 + 400, base, 240, hC, "land", tS, 0.9);
    { const cx = x0 + 120, yL = base - hC * F("pr3_lo"), yH = base - hC * D.pr3_hi, ci = svgEl("path", { d: "M" + cx + " " + yL + "V" + yH + "M" + (cx - 14) + " " + yL + "H" + (cx + 14) + "M" + (cx - 14) + " " + yH + "H" + (cx + 14), class: "ci" }, g); on(ci, tP + 0.9, null, { in: 0.3 }); }
    say(g, x0 + 120, base + 42, "near dams and wells", "pin-lab", "middle", tP + 0.3); say(g, x0 + 520, base + 42, "similar drained peat", "pin-lab", "middle", tS + 0.3);
    const tM = word("stop.8", "They", -0.2);
    say(g, x0 + 128, base - hC * D.pr3_hi - 34, "more fire", "gap-lab hot", "middle", tM);
    say(g, x0 + 320, base + 88, "2019's fire per square kilometre; the thin line: how far it could be off", "heap-sub", "middle", tP + 0.6);
    headline(m, "But did the rewetting *do it?*", LX, 130, { w: 680, size: 58, accent: HOT, step: 0.05 }, t0 + 0.1, null);
    tag(m, "Did the fires stay away from them?", "Not clearly, in this comparison", LX, 300, tP, null, { w: 680, cls: "amber" });
    tag(m, "", "More fire near the works in 2019, for reasons this comparison cannot separate", LX, 420, word("stop.8", "They", -0.2), null, { w: 680 });
    means(m, "It does not show the works cause fire. Matching can't rule out differences it didn't measure", LX, 560, word("stop.8", "reasons", -0.2), null, { w: 680, kicker: "So" });
    const q = T(g, x0 + 520, 320, "?", "dial-q", "middle"); on(q, t0 + 0.5, null, { in: 0.35 });
    src(t0, t1, "The study's own count · works: PRIMS · canals: Dadap et al. 2021 (CC BY 3.0) · fire: NASA FIRMS");
  }
  {
    // the other comparisons
    const t0 = at("stop.9", -0.3), t1 = at("stop.10", -0.3), m = scene(t0, t1, "push");
    headline(m, "Other comparisons: *mixed*", LX, 130, { w: 1400, size: 62, accent: "#7FD8FF", step: 0.05 }, t0 + 0.1, null);
    const g = layer(t0, t1, "push"), base = 620, Kk = 2.8, tA = word("stop.9", "Another", -0.2), tN = word("stop.9", "no", -0.2), tV = word("stop.9", "villages", -0.2), keep = 100 - F("salmayenti_pct");
    const pair = (x, title, sub0, t, a, b, hollow) => { tag(m, "", title, x, 258, t, null, { w: 500 }); [[a, 0], [b, 1]].forEach(([v, i]) => { const h = v * Kk, X = x + i * 170; if (hollow) on(block(g, X, base - h, 140, h, "track hollow", { depth: depthOf(140) }), t + 0.1, null, { in: 0.4 }); else vb(g, X, base, 140, h, i ? "land" : "fire", t + 0.1 + i * 0.25, 0.7); }); return sub0; };
    pair(LX, "Another study of the same works, 2019", "", tA, keep, 100);
    say(g, LX + 70, base + 38, "near them", "small-c", "middle", tA + 0.3); say(g, LX + 240, base + 38, "matched peat", "small-c", "middle", tA + 0.5);
    say(g, LX, base + 86, F("salmayenti_pct") + "% fewer hotspots near them", "heap-lab hot", "start", word("stop.9", "22", -0.2));
    pair(LX + 590, "The same study, 2023", "", tN, 100, 100, true);
    say(g, LX + 660, base + 38, "near them", "small-c", "middle", tN + 0.2); say(g, LX + 830, base + 38, "matched peat", "small-c", "middle", tN + 0.3);
    say(g, LX + 590, base + 86, "No clear effect", "heap-lab", "start", tN + 0.2);
    pair(LX + 1180, "Peat-care villages, drought seasons", "", tV, 100, 100, true);
    say(g, LX + 1250, base + 38, "joined", "small-c", "middle", tV + 0.2); say(g, LX + 1420, base + 38, "similar", "small-c", "middle", tV + 0.3);
    say(g, LX + 1180, base + 86, "No clear drop", "heap-lab", "start", tV + 0.2);
    tag(m, "", "<em>Hollow bars: no clear difference. For 2019, this study and the comparison before it disagree. Villages season by season: about a quarter fewer fire detections in 2023 alone, no clear change in 2019 or 2026</em>", LX, 748, tV + 0.8, null, { w: 1500 });
    src(t0, t1, "Salmayenti et al. 2026 · the study's own comparison");
  }
  {
    // the works' condition: 24 tiles; the agency that built them
    const t0 = at("stop.10", -0.3), t1 = at("stop.11", -0.3), g = layer(t0, t1, "push"), m = scene(t0, t1, "push"), Cn = D.condition, tot = Cn.good + Cn.lightly_damaged + Cn.heavily_damaged, nG = Math.round((24 * Cn.good) / tot), nH = Math.round((24 * Cn.heavily_damaged) / tot), nL = 24 - nG - nH;
    for (let i = 0; i < 24; i++) { const cls = i < nG ? "good" : i < nG + nL ? "light" : "heavy", x = 1000 + (i % 8) * 98, y = 180 + Math.floor(i / 8) * 98, r = svgEl("rect", { x, y, width: 86, height: 86, rx: 12, class: "tile " + cls }, g); tl.fromTo(r, { autoAlpha: 0, scale: 0.4, transformOrigin: (x + 43) + "px " + (y + 43) + "px" }, { autoAlpha: 1, scale: 1, duration: 0.3 }, t0 + 0.2 + i * 0.03); }
    say(g, 1000, 510, "in good repair", "tile-lab good", "start", word("stop.10", String(Math.round(100 * Cn.good / tot)), -0.2)); say(g, 1290, 510, "lightly damaged", "tile-lab light", "start", word("stop.10", String(Math.round(100 * Cn.good / tot)), 0.4)); say(g, 1590, 510, "badly damaged", "tile-lab heavy", "start", word("stop.10", String(Math.round(100 * Cn.heavily_damaged / tot)), -0.2));
    headline(m, "Of the works recorded: *" + Math.round(100 * Cn.good / tot) + "% in good repair*", LX, 140, { w: 760, size: 52, accent: "#7FD8FF", step: 0.05 }, t0 + 0.1, null);
    tag(m, "", Math.round(100 * Cn.heavily_damaged / tot) + "% badly damaged", LX, 340, word("stop.10", String(Math.round(100 * Cn.heavily_damaged / tot)), -0.2), null, { w: 700, cls: "coral" });
    tag(m, "", "<em>These records count the works and their condition, not how wet the peat stayed</em>", LX, 420, word("stop.10", String(Math.round(100 * Cn.heavily_damaged / tot)), 0.6), null, { w: 700 });
    const tA = word("stop.10", "agency", -0.3), bar = svgEl("line", { x1: 1000, x2: 1770, y1: 660, y2: 660, class: "tline" }, g); on(bar, tA, null, { in: 0.3 });
    [[1160, String(F("brgm_end")), "The agency that built them ended its term", word("stop.10", String(F("brgm_end")), -0.4)], [1520, F("bpgmn_d").slice(0, 4), "A new peat and mangrove agency gets its head", word("stop.10", "new", -0.2)]].forEach(([x, y, txt, t], i) => { on(svgEl("circle", { cx: x, cy: 660, r: 8, class: "wpin-dot" }, g), t, null, { in: 0.3 }); say(g, x, 640, y, "wpin-d", "middle", t); const b = box(m, "pic-tag small-tag", txt, x - 150, 684, 300); b.style.textAlign = "center"; on(b, t + 0.1, null, { y: 8 }); void i; });
    src(t0, t1, "The peat agency's records (PRIMS): works whose condition was recorded · DPR research centre; detikNews");
  }
  {
    const { t0, t1 } = inShort("stop.11", { em: ["52", "open", "question."], w: 860 });
    const g = layer(t0, t1, "cut"), per = pc(F("pr2"));
    hundredEmbers(g, 1110, 300, 27, 100, "pale", t0 + 0.3, 0.006); hundredEmbers(g, 1450, 300, 27, per, "", t0 + 0.8, 0.012);
    say(g, 1232, 588, "2015", "heap-lab", "middle", t0 + 0.4); say(g, 1572, 588, "2026", "heap-lab hot", "middle", t0 + 0.9); say(g, 1402, 630, "per square with peat, per day that dry", "heap-sub", "middle", t0 + 1.0);
    const q = T(g, 1402, 762, "?", "dial-q", "middle"); on(q, word("stop.11", "What", -0.1), null, { in: 0.35 });
  }

  // ═════════════ 7 · after the fire ═════════════
  {
    // burned peat, in 3D: black ground and charred stumps; on "Slowly" low green comes back, slowly; on "fire" it burns again, smoke rising
    const t0 = at("after.1", -0.5), t1 = at("after.2", -0.3), tS = word("after.1", "Slowly", -0.3), tF = word("after.1", "fire", -0.2), m = scene(t0, t1, "push");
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
    ask(m, "Does burned land recover?", "Slowly, by other researchers' measures, and the fire keeps returning to the same places.", LX, 150, t0 + 0.2, word("after.1", "Slowly", -0.3), null, { w: 780, cls: "hot" });
    tag(m, "", "<em>The same places here: squares about 28 km across</em>", LX, 700, word("after.1", "same", -0.2), null, { w: 780 });
    src(t0, t1, "Illustration");
  }
  {
    // the land as a grid of squares, the real ones; the 143 that burned most in 2015 and 2019 light up; a hundred of 2026's fire detections fall
    const t0 = at("after.2", -0.3), t1 = at("after.4", -0.3), t3 = at("after.3", -0.3), g = layer(t0, t1, "push"), m = scene(t0, t1, "push"), SQ = D.squares, Sc = 40, X0 = 850, Y0 = 118, px = (lon) => X0 + (lon - 95) * Sc, py = (lat) => Y0 + (6.5 - lat) * Sc, sz = 0.25 * Sc - 1, tG = t0 + 0.3, tL = word("after.2", "143", -0.3), tO = word("after.2", String(Math.round(100 * F("repeat_cells") / F("land_cells"))), -0.3);
    const land = svgEl("g", {}, g); SQ.land.forEach(([lat, lon]) => svgEl("rect", { x: px(lon - 0.125), y: py(lat + 0.125), width: sz, height: sz, class: "square" }, land));
    tl.fromTo(land, { autoAlpha: 0 }, { autoAlpha: 1, duration: 0.7 }, tG);
    SQ.top.forEach(([lat, lon], i) => { const r = svgEl("rect", { x: px(lon - 0.125), y: py(lat + 0.125), width: sz, height: sz, class: "square lit" }, g); on(r, tL + (i / SQ.top.length) * 1.4, null, { in: 0.25 }); });
    tag(m, "", "The land as a grid of squares", LX, 130, tG, null, { w: 660 });
    tag(m, "", "<em>Each about 28 km across</em>", LX, 190, word("after.2", "28", -0.3), null, { w: 660 });
    hero(m, LX, 260, F("repeat_cells"), { sub: "squares burned most in 2015 and 2019", size: 104, color: "hot", w: 660 }, tL, null);
    means(m, "About " + Math.round(100 * F("repeat_cells") / F("land_cells")) + "% of the squares", LX, 494, tO, t3, { w: 660 });
    // the hundred sparks, each at a place 2026 burned, as many inside the lit squares as the record has
    const tD = word("after.3", "59", -0.6), tE = word("after.3", "squares", 0.2), cI = T(g, LX, 640, "0", "big-c hot"), cO = T(g, LX + 470, 640, "0", "big-c soft");
    on(cI, t3 + 0.2, null, { in: 0.3 }); on(cO, t3 + 0.2, null, { in: 0.3 });
    say(g, LX, 680, "percent inside the lit squares", "small-c", "start", t3 + 0.3); say(g, LX + 470, 680, "percent outside them", "small-c", "start", t3 + 0.3);
    let nI = 0, nO = 0;
    SQ.hundred.forEach(([lat, lon, inn], i) => { const t = tD + (i / 100) * (tE - tD), x = px(lon) + (rnd() - 0.5) * 6, y = py(lat) + (rnd() - 0.5) * 6, c = svgEl("circle", { cx: x.toFixed(1), cy: y.toFixed(1), r: 5, class: "sparkdot hot" }, g);
      tl.fromTo(c, { autoAlpha: 0, y: -60 }, { autoAlpha: 1, y: 0, duration: 0.3, ease: "power2.in" }, t);
      if (inn) { nI++; tl.set(cI, { textContent: String(nI) }, t + 0.3); } else { nO++; tl.set(cO, { textContent: String(nO) }, t + 0.3); } });
    means(m, pc(F("repeat_share")) + "% back in those same squares", LX, 494, word("after.3", "squares", -0.3), null, { w: 660, kicker: "In 2026" });
    src(t0, t1, "The study's squares, a quarter of a degree each · NASA FIRMS, VIIRS on Suomi NPP · each spark: a place 2026 burned, in proportion to its fire detections");
  }
  {
    // the wood: the old forest against nine years of regrowth; sixty years on a ruler
    const t0 = at("after.4", -0.3), t1 = at("after.5", -0.3), g = layer(t0, t1, "push"), m = scene(t0, t1, "push"), base = 560, Hh = 410, t10 = word("after.4", "10", -0.3), tR = word("after.4", "Recovery", -0.2);
    vb(g, 1020, base, 170, Hh, "peat", t0 + 0.3, 0.9); vb(g, 1330, base, 170, Hh * F("woody_lo") / 100, "good", t10, 0.6);
    const rg = block(g, 1330, base - Hh * F("woody_hi") / 100, 170, Hh * (F("woody_hi") - F("woody_lo")) / 100, "range", { depth: depthOf(170) }); on(rg, t10 + 0.6, null, { in: 0.3 });
    say(g, 1105, base + 40, "the old forest", "pin-lab", "middle", t0 + 0.4); say(g, 1415, base + 40, "9 years after one fire", "pin-lab", "middle", t10);
    say(g, 1415, base - Hh * F("woody_hi") / 100 - 34, F("woody_lo") + " to " + F("woody_hi") + "%", "mid amber", "middle", t10 + 0.5);
    const x0 = 960, W = 810, y = 700, ln = svgEl("line", { x1: x0, x2: x0 + W, y1: y, y2: y, class: "tline" }, g); draw(ln, tR, 0.9, "power1.inOut");
    [0, 10, 20, 30, 40, 50, 60].forEach((v) => { const x = x0 + (v / F("woody_years")) * W, tick = svgEl("line", { x1: x, x2: x, y1: y - 10, y2: y + 10, class: "tline" }, g); on(tick, tR + (v / 60) * 0.8, null, { in: 0.2 }); on(T(g, x, y + 38, String(v), "yr-lab", "middle"), tR + (v / 60) * 0.8, null, { in: 0.2 }); });
    on(svgEl("circle", { cx: x0 + (9 / F("woody_years")) * W, cy: y, r: 9, class: "wpin-dot" }, g), tR, null, { in: 0.3 }); say(g, x0 + (9 / F("woody_years")) * W, y - 26, "9 years", "wpin-d", "middle", tR + 0.1);
    say(g, x0 + W, y - 26, "at least " + F("woody_years") + " years", "gap-lab", "end", word("after.4", "60", -0.2));
    say(g, x0, y + 82, "years after a fire", "small-c", "start", tR + 0.3);
    headline(m, "Nine years on: *" + F("woody_lo") + " to " + F("woody_hi") + "% of the wood*", LX, 150, { w: 720, size: 52, accent: "#8FE0A8", step: 0.05 }, t0 + 0.1, null);
    tag(m, "One study, a thesis", "Recovery takes " + F("woody_years") + " years or more<em>An extrapolation, from plots nine years after fire</em>", LX, 340, tR, null, { w: 700 });
    tag(m, "", "and centuries after repeated fire", LX, 490, word("after.4", "centuries", -0.2), null, { w: 700, cls: "amber" });
    src(t0, t1, "Illustration · Hoscilo 2009, peat-swamp forest after fire");
  }
  {
    // it burns again: 100 tiles of burned land, 28 flaring a second time; then the study's own maps
    const t0 = at("after.5", -0.3), t6 = at("after.6", -0.3), t1 = at("after.7", -0.3), g = layer(t0, t6, "push"), m = scene(t0, t6, "push"), n2 = pc(F("reburn_share"));
    for (let i = 0; i < 100; i++) { const x = 1000 + (i % 10) * 80, y = 140 + Math.floor(i / 10) * 66, again = i >= 100 - n2, r = svgEl("rect", { x, y, width: 68, height: 54, rx: 8, class: "tile burned" }, g);
      tl.fromTo(r, { autoAlpha: 0 }, { autoAlpha: 1, duration: 0.2 }, t0 + 0.2 + i * 0.008);
      if (again) { const f = svgEl("rect", { x, y, width: 68, height: 54, rx: 8, class: "tile again" }, g); tl.fromTo(f, { autoAlpha: 0 }, { autoAlpha: 1, duration: 0.3 }, word("after.5", "more", -0.4) + (i - (100 - n2)) * 0.02); } }
    hero(m, LX, 190, "about " + n2 + "%", { pre: "of the land that burned in Indonesia, 2019 to 2024,", sub: "burned more than once", size: 110, color: "hot", w: 720 }, word("after.5", "28", -0.3), null);
    tag(m, "", "<em>Another study, of peat from 2001 to 2018, found burned land burns about as often as other land</em>", LX, 640, word("after.5", "once", 0.4), null, { w: 720 });
    src(t0, t6, "Gaveau, Descals and Salim 2026, burned area 2019 to 2024 from Sentinel-2, CC BY 4.0 · Vetrita and Cochrane 2020 · one tile: a hundredth of it");
    const g2 = layer(t6, t1, "push"), m2 = scene(t6, t1, "push"), x0 = 980, K = 10.5, tM = t6 + 0.5, tP = word("after.6", "published", -0.2);
    tag(m2, "", "Years between fires on the same patch of peat", x0, 130, tM, null, { w: 760 });
    [["Kalimantan's peat", F("fri_kal"), F("fri_kal_pub"), 230], ["Sumatra's peat", F("fri_sum"), F("fri_sum_pub"), 490]].forEach(([nm, a, b, y]) => {
      say(g2, x0, y - 26, nm, "land-name", "start", tM);
      hb(g2, x0, y, a * K, 44, "steel", tM + 0.1, 0.8, { sparks: 2 }); hb(g2, x0, y + 70, b * K, 44, "gas", tP, 0.8, { sparks: 2 });
      say(g2, x0 + a * K + 24, y + 32, Math.round(a) + ", the study's maps", "land-num", "start", tM + 0.7); say(g2, x0 + b * K + 24, y + 102, Math.round(b) + ", published", "land-num fire", "start", tP + 0.7); });
    say(g2, x0, 700, "Not close enough to rely on", "gap-lab hot", "start", tP + 1.0);
    headline(m2, "The study's own maps *didn't match closely enough*", LX, 150, { w: 760, size: 52, accent: HOT, step: 0.05 }, t6 + 0.1, null);
    tag(m2, "", "So it draws no conclusions of its own about recovery", LX, 370, word("after.6", "So", -0.2), null, { w: 720, cls: "amber" });
    src(t6, t1, "The study's own maps, against published counts");
  }
  {
    const { t0, t1 } = inShort("after.7", { em: ["same", "places,", "decades."], w: 820 });
    const g = layer(t0, t1, "cut"), SQ = D.squares, Sc = 28, X0 = 1110, Y0 = 280, px = (lon) => X0 + (lon - 95) * Sc, py = (lat) => Y0 + (6.5 - lat) * Sc, sz = 0.25 * Sc - 0.6, land = svgEl("g", {}, g);
    SQ.land.forEach(([lat, lon]) => svgEl("rect", { x: px(lon - 0.125), y: py(lat + 0.125), width: sz, height: sz, class: "square" }, land)); on(land, t0 + 0.3, null, { in: 0.5 });
    const lit = svgEl("g", {}, g); SQ.top.forEach(([lat, lon]) => svgEl("rect", { x: px(lon - 0.125), y: py(lat + 0.125), width: sz, height: sz, class: "square lit" }, lit)); on(lit, t0 + 0.8, null, { in: 0.5 });
    say(g, 1110, 690, "The same places: squares about 28 km across", "small-c", "start", t0 + 0.9);
  }

  // ═════════════ 8 · so, can the haze be stopped? ═════════════
  {
    // the questions come back, over the Earth, each with its plain answer and the reason
    const t0 = at("close.1", -0.4), t1 = at("close.6", -0.3), m = scene(t0, t1);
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
    // the hopeful fact: two heaps at the same dryness
    const t0 = at("close.6", -0.3), t1 = at("close.7", -0.3), g = layer(t0, t1), m = scene(t0, t1), per = pc(F("pr2"));
    hundredEmbers(g, 960, 300, 36, 100, "pale", t0 + 0.4, 0.008); hundredEmbers(g, 1410, 300, 36, per, "", word("close.6", "52", -0.8), 0.016);
    say(g, 1122, emberTop(300, 36, 100) - 36, "2015: 100", "heap-lab", "middle", t0 + 0.6); say(g, 1572, emberTop(300, 36, per) - 36, "2026: about " + per, "heap-lab hot", "middle", word("close.6", "52", -0.5));
    say(g, 1340, 690, "fire detections in squares with peat, same dryness, per square, per day", "heap-sub", "middle", t0 + 0.9);
    headline(m, "One hopeful fact: peat as dry as in 2015 had *about " + per + "% as many fire detections*", LX, 170, { w: 680, size: 50, accent: "#FFB547", step: 0.05 }, t0 + 0.1, null);
    tag(m, "", "What made the difference is still open", LX, 520, word("close.6", "What", -0.2), null, { w: 660, cls: "amber" });
    src(t0, t1, "The study's own count: fire from NASA FIRMS; dryness from Copernicus (ERA5), CC BY 4.0");
  }
  {
    // what the record can miss
    const t0 = at("close.7", -0.3), t1 = at("close.8", -0.3), g = layer(t0, t1, "push"), m = scene(t0, t1, "push");
    headline(m, "What the record *can miss*", LX, 140, { w: 900, size: 62, accent: HOT, step: 0.05 }, t0 + 0.1, null);
    const lim = [["Small fires", "small"], ["Fires under thick cloud, smoke or underground. So read every count, and the drop too, as what the satellites saw", "cloud"], ["The 2026 season: counted to " + longDate(F("as_of")), "season"], ["Papua: not in this study", "Papua"], ["The air itself: this study counts fire, not the smoke people breathe", "Papua"]];
    lim.forEach(([txt, w], i) => on(box(m, "limit", "<i>✕</i>" + txt, LX, 262 + [0, 78, 200, 278, 356][i], 960), word("close.7", w, -0.2) + (i === 4 ? 0.9 : 0), null, { y: 12 }));
    const fr = box(m, "photo hero-photo", "", 1160, 236, 650); fr.style.height = "470px"; const img = el("img", "", fr); img.src = "assets/nasa-smoke.jpg"; tl.set(fr, { autoAlpha: 1 }, t0 + 0.1);
    tl.fromTo(img, { scale: 1.3, xPercent: -6, yPercent: 4 }, { scale: 1.45, xPercent: -4, yPercent: 3, duration: t1 - t0 + 0.5, ease: "none" }, t0);
    tag(m, "", "<em>Smoke over Borneo, 1 September 2026. NASA Earth Observatory image by Lauren Dauphin</em>", 1160, 716, t0 + 0.4, null, { w: 650 });
    src(t0, t1, "NASA, September 2026 · the study's limits");
  }
  {
    // on the website: your province's seasons (Central Kalimantan as the example), and the seven cities whose smoke is traced
    const t0 = at("close.8", -0.3), t1 = at("close.9", -0.4);
    reliefOn(t0, Object.assign({}, DUSK, WEST, { borders: 0.5, dim: 0.42 }));
    tl.set(RL.overlay, { k: 0 }, t0 - 0.05); tl.set(RL.sparks, { k: 0, n: 0 }, t0 - 0.05);
    tl.set(HP, { fill: { "62": lin(255, 150, 80, 0.7) }, k: 0, key: "ck" }, t0 - 0.05);
    tl.to(HP, { k: 1, duration: 0.8 }, at("close.8", 0.6));
    const mk = D.cities.map(([k, lon, lat]) => ({ lon, lat, on: 0, h: 0.9, size: 1, pulse: 0 }));
    tl.set(RL, { markers: mk }, t0 - 0.04);
    mk.forEach((x, i) => tl.to(x, { on: 1, duration: 0.5 }, word("close.8", "smoke", -0.4) + i * 0.12));
    tl.to(RL, { on: 0, duration: 0.8, ease: "sine.in" }, t1 + 0.2);
        svgEl("rect", { x: LX - 40, y: 110, width: 900, height: 730, rx: 24, fill: "url(#pp-panel)" }, layer(t0 + 0.1, t1));
    const m = scene(t0, t1), g = layer(at("close.8", 0.4), t1), K = D.ck, ys = Object.keys(K.seasons), mx = Math.max(...Object.values(K.seasons));
    on(box(m, "prov-card", "<small>Your province, on " + D.url.written + "</small><b>" + K.name + "</b>", LX, 150, 720), at("close.8", 0.2), null, { y: 12 });
    ys.forEach((y, i) => { const h = (K.seasons[y] / mx) * 220, x = LX + 10 + i * 46, r = vb(g, x, 560, 32, h, y === "2015" || y === "2026" ? "fire" : "land", word("close.8", "seasons", -0.3) + i * 0.04, 0.6); void r; if (i % 2 === 0) T(g, x + 16, 590, "’" + y.slice(2), "yr-lab", "middle"); });
    say(g, LX + 10, 290, "fire detections, 1 August to 16 October, each year", "heap-sub", "start", word("close.8", "seasons", -0.3));
    const w = K.works;
    on(box(m, "pnote", "<b>" + nf(w.wells) + "</b> deep wells · <b>" + nf(w.blocks) + "</b> canal blocks", LX, 616, 720), word("close.8", "rewetting", -0.3), null, { y: 10 });
    on(box(m, "pnote", "Also: a next-day fire-risk map of past seasons <em class='pn-em'>(a chance of fire in each square, not a warning)</em> and where the smoke over <b>" + F("cities") + " cities</b> came from: " + D.cities.map((c) => c[0]).join(", "), LX, 670, 800), word("close.8", "Replay", -0.2), null, { y: 10 });
    src(t0, t1, "Fire detections: NASA FIRMS · works: the peat agency's records (PRIMS), totals · cities: the study's smoke tracing");
  }
  {
    V.nosub("close.9");
    V.endCard(at("close.9", -0.4), { asof: false, credits: D.credits });
    on(box(V.$("#end"), "asof-end", ASOF, 116, 730, 1700), at("close.9", 1.6), null, { y: 8 });
  }
