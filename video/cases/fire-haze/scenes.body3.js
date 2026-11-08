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
    on(counter1(m, "", F("woody_years") + " years or more", "to recover, by one study (a thesis): an extrapolation, from plots nine years after fire", LX, 350), tR, null, { in: 0.3, y: 10 });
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
    src(t0, t1, "The study's own count: fire from NASA FIRMS; dryness from Copernicus (ERA5), CC BY 4.0 · peat: PEATGRIDS (Widyastuti et al. 2025), CC BY 4.0");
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
