  // ═════════════ 6 · Nickel: against the ore ═════════════
  // (DIRECTION.md section 3, chapter 6.) The balance on the quay. net.1: its pans empty, the second lamp flickers (white: no
  // colour before its answer), the camera looks up at the beam. net.2: the year 2023 (on the balance's own plate: the clock tower
  // is out of this picture); the nickel products stack on the right pan; a crane lifts off them a pallet of the barge's coal,
  // coke, sulphur and ore ("less imported inputs"); the same ore set down raw on the left pan; the beam settles toward the products.
  // net.3: the scale behind the balance, its ticks small heaps of ore; the glass marker slides to 3.3; the industry ministry's
  // plaque, one ingot and one scoop of ore with their price tags. net.4: three lit bars, one a year, measured against the ore's
  // value (the glass line at 1), the marker across all three; the balance moves through the years. net.5: the 2025 pan of ore;
  // the energy ministry's plaque; the two pairs (ore processed, nickel mined); the frosted ring closes round the 2025 bar; three
  // smelter outlines with a question mark of light. net.6: the two glass brackets, side-on. net.7, in short: the balance, the bars,
  // the marker and the brackets; the second lamp teal inside the frosted ring. No bar changes colour.
  {
    const c0 = BEG("net"), n1 = at("net.1"), n2 = at("net.2"), n3 = at("net.3"), n4 = at("net.4"), n5 = at("net.5"), n6 = at("net.6"), n7 = at("net.7"), cEnd = END("net");
    chapKick("net", n1 + 1.6);
    // (every plaque the same size in the frame as in chapter 5: its world size follows the distance d of the camera that reads it)
    const plaque = (lines, x, z, t0, t1, d, o) => { const w = 0.238 * d; return board(lines, Object.assign({ x, y: QT + 0.05 + w / 10.4, z, w, h: w / 5.2, depth: 0.05, tilt: 6, bg: "#0E1A24", fg: "#DCE6EF" }, o || {}), t0, t1); };
    const PLX = 2.3, PLZ = -4.7;                      // (the industry ministry's plaque, then the energy ministry's, west of the balance)
    const tiltOf = (r) => 0.24 * Math.log(r) / Math.log(4);       // the beam's tip: more the more the products outweigh the ore
    const YRS = F("r_years"), R = Object.fromEntries(YRS.map((y) => [y, F("r_" + y)])), ORE = Object.fromEntries(YRS.map((y) => [y, F("ore_mt_" + y)]));
    const LP = [BALC[0] - BALW, BALC[2]], RP = [BALC[0] + BALW, BALC[2]];   // the two pans, as seen from the quay
    const WIDE = { tx: 6.0, ty: 3.0, tz: -3.8, dist: 24, az: 4, el: 10, shiftX: 0, shiftY: 0 };   // the mast, the balance and the bars in one picture
    const tGone = at("gain.1") - 0.3; tl.set(NK, { p5a: 0, p5b: 0 }, tGone);                // (the bars and pairs go while the camera is on the smelter's lines, out of their sight)
    credit(n2 + 0.3, cEnd - 0.3, "BPS · ESDM, the energy ministry · US Geological Survey");      // (short: it ends left of the bars' feet)

    // ── net.1: the balance, its pans empty; the second lamp flickers; the camera looks up at the beam ──
    [0.15, 0.55, 0.8, 1.3].forEach((dt, k) => tl.to(QS.lamps[1], { white: k % 2 ? 0 : 0.55, duration: 0.12 }, n1 + dt));
    tl.to(QS.lamps[1], { white: 0, duration: 0.3 }, n1 + 1.7);
    tl.set(QS.key, { x: BALC[0] - 2.6, y: QT + 5.2, z: BALC[2] + 3.6, d: 13, k: 0 }, n1 - 0.2); tl.to(QS.key, { k: 60, duration: 1.4 }, n1 + 1.2); tl.to(QS.key, { k: 30, duration: 1.0 }, n2 + 0.4); tl.to(QS.key, { k: 0, duration: 0.8 }, n3 - 0.2);      // (one warm key on the beam and its pans)
    tag(scene(n1, n2, "cut"), "", '<span class="yesw">yes</span>, in every year tested', LX, 150, wx("net.1", "Yes,", -0.1), n2 - 0.3, { cls: "plate t28", w: 440 });
    camU(n1 + 1.9, 2.4, { tx: BALC[0], ty: 3.1, tz: BALC[2], dist: 7.6, az: 10, el: -3 }, "sine.inOut");
    camU(n1 + 4.4, n2 - n1 - 4.6, { az: -4, dist: 7.2 }, "sine.inOut");

    // ── net.2: 2023; the products on the right pan; the crane lifts off the inputs; the same ore on the left pan, raw ──
    tl.to(NK, { yp: 1, duration: 0.4, ease: "back.out(1.4)" }, n2 - 0.1);
    const yr = label3d("studio", "", { x: BALC[0], y: QT + 1.35, z: BALC[2] + 0.11, dx: -42, dy: -15 }, n2 + 0.1, cEnd, { cls: "clockyr", w: 84 });
    steps(yr, YRS, [n2 + 0.1, wx("net.4", "3.7", -0.15), wx("net.4", "2.3", -0.15)], cEnd);
    const tEx = wx("net.2", "exports", -0.3), tSub = wx("net.2", "subtract", -0.1), tSame = wx("net.2", "same", -0.3), tPr = wx("net.2", "price", -0.2);
    // (low cameras: the pans and the beam stand against the sky above the tank farm's roofs)
    camU(n2 - 0.4, 1.6, { tx: LP[0] + 0.6, ty: 2.1, tz: BALC[2], dist: 7.0, az: 10, el: -4 }, "power2.inOut");
    // (the right pan through the crane's portal, from the south: its legs frame the pan, none crosses it)
    camU(tEx - 0.6, tSub - tEx + 1.4, { tx: RP[0], ty: 2.3, dist: 9.8, az: 0, el: -3 }, "sine.inOut");
    tl.to(NK, { prodR: 1, pallet: 1, duration: 1.6, ease: "none" }, tEx);
    tl.to(NK, { tilt: 0.34, duration: 1.6, ease: "sine.inOut" }, tEx + 0.2);
    lab3("exports of nickel products", RP[0], QT + 1.95, RP[1], tEx + 0.6, tSame - 0.3, "warm up plate nw t28", { w: 420, dy: -10 });
    // the crane of the arriving berth runs along its rails from the quay's east end to the right pan, lowers onto the pallet, lifts it off
    const CRR = QS.crane.R, dxPan = RP[0] - CRX.R, panTop = (t) => BALH + 0.12 - BALW * Math.sin(t) - 1.25 + 0.3;
    tl.set(CRR, { legs: 0 }, n1 + 3.0); tl.set(CRR, { legs: 1 }, n3 + 1.5);      // (its legs away while it works, its arm alone over the pan; back out of sight)
    tl.to(CRR, { dx: dxPan, duration: 3.0, ease: "sine.inOut" }, n2 + 1.2);
    tl.to(CRR, { tz: BALC[2], duration: 1.4, ease: "sine.inOut" }, n2 + 3.4);
    tl.to(CRR, { hy: panTop(0.34), duration: 0.8, ease: "power2.inOut" }, tSub - 0.55);
    tl.set(NK, { held: 1 }, tSub + 0.3);
    tl.to(CRR, { hy: 3.3, duration: 1.3, ease: "power2.inOut" }, tSub + 0.35);
    // (then it carries the load away at once, back to the quay's east end, clear of every picture of the scale and the bars)
    tl.to(CRR, { dx: CREAST - CRX.R, duration: 2.6, ease: "sine.inOut" }, tSub + 1.75); tl.to(CRR, { tz: LANEZ, hy: 2.5, duration: 1.6, ease: "sine.inOut" }, tSub + 2.2);
    tl.to(NK, { pallet: 0, duration: 0.4 }, tSub + 3.9); tl.set(NK, { held: 0 }, tSub + 4.4);
    tl.to(NK, { tilt: 0.3, duration: 1.0, ease: "sine.inOut" }, tSub + 0.6);
    // (the label rides on the load the crane lifts off, and goes with it)
    lab3("less imported inputs", RP[0], QT + 3.3 + 0.42, RP[1], tSub + 1.3, tSub + 3.9, "up plate nw t28", { w: 320, dy: -10 });
    { const A = D3.anchors[D3.anchors.length - 1];
      tl.fromTo(A, { x: RP[0] }, { x: CREAST, duration: 2.6, ease: "sine.inOut", immediateRender: false }, tSub + 1.75);
      tl.fromTo(A, { y: QT + 3.3 + 0.42, z: RP[1] }, { y: QT + 2.5 + 0.42, z: LANEZ, duration: 1.6, ease: "sine.inOut", immediateRender: false }, tSub + 2.2); }
    camU(tSub + 1.5, tSame - tSub - 2.5, { tx: 9.6, ty: 2.5, tz: -5.0, dist: 15, az: 6, el: 4, shiftX: 0.1 }, "sine.inOut");   // (back: the crane drives off with the load)
    camU(tSame - 0.9, 2.2, { tx: LP[0] + 0.6, ty: 2.1, dist: 8.6, az: 8, el: -4 }, "sine.inOut");
    tl.to(NK, { oreL: 1, duration: 1.0, ease: "back.out(1.3)" }, tSame);
    tl.to(NK, { tilt: tiltOf(R[YRS[0]]), duration: 1.4, ease: "sine.inOut" }, tSame + 0.5);
    lab3("the same ore, sold raw, at the " + F("r_ore_window").replace("-", "–") + " export price", LP[0], QT + 1.95, LP[1], tSame + 0.7, n3 - 0.3, "up plate nw t28", { w: 760, dy: -10 });
    // (what the sum leaves out, from the sum to the chapter's end, in the sky at the top left: under the ministry's plate in net.3, under "In short" in net.7)
    { const tI2 = wx("net.3", "industry", -0.3); [[tSub + 2.4, tI2 + 0.3, 104], [tI2 + 0.3, n4 + 0.1, 286], [n4 + 0.1, n7 - 0.2, 104], [n7 - 0.2, cEnd, 158]].forEach(([t0, t1, y]) =>
        tag(scene(t0 - 0.05, t1 + 0.4, "cut"), "", "not subtracted: Indonesian coal burned by smelters; profits paid abroad", LX, y, t0, t1, { cls: "plate t28", w: 420 })); }
    tag(scene(tPr, n3, "cut"), "In constant dollars", "each year’s dollars adjusted by a World Bank price index, so the years compare", 1290, 150, wx("net.2", "before", -0.2), n3 - 0.3, { w: 560, cls: "plate t28" });
    camU(tPr, n3 - tPr - 0.3, { tx: BALC[0], ty: 2.4, dist: 9.6, az: 4, el: -3 }, "sine.inOut");

    // ── net.3: the scale; the glass marker slides to 3.3; the industry ministry's plaque, one ingot and one scoop of ore, priced ──
    tl.to(NK, { scale: 1, duration: 0.9, ease: "power2.out" }, n3 - 0.6);
    // (the glass marker slides up the scale to 3.3, its words riding with it)
    const tMk = wx("net.3", "beforehand:", -0.4);
    tl.to(NK, { mark: 1, duration: 2.0, ease: "power2.inOut" }, tMk);
    camU(n3 - 0.4, 1.8, { tx: SCALEP[0] + 0.05, ty: 2.5, tz: NBZ + 0.3, dist: 6.4, az: -6, el: 4, shiftX: 0.03 }, "power2.inOut");
    lab3("<small>the mark, set beforehand</small><b>" + p1(F("r_mark")) + " times</b>", SCALEP[0] - 0.3, QT + 0.1, NBZ, tMk + 0.1, n4 + 0.6, "right plate nw t28", { w: 340, dx: -372, dy: -30 });
    { const A = D3.anchors[D3.anchors.length - 1]; tl.fromTo(A, { y: QT + 0.1 }, { y: QT + KB * F("r_mark"), duration: 2.0, ease: "power2.inOut", immediateRender: false }, tMk); }
    tl.set(QS.shipR, { x: 60 }, n1 + 4.0); tl.set(QS.shipR, { x: 0 }, tGone);      // (the arriving ship away, behind the camera: net.3 to net.5 moved through its bridge)
    tl.to(NK, { inpOn: 0, duration: 0.4 }, n3 + 2.0); tl.to(NK, { inpOn: 1, duration: 0.4 }, n7 - 0.6);    // (the quay's heaps of inputs out of this picture)
    const tInd = wx("net.3", "industry", -0.3);
    tag(scene(tInd, n4, "cut"), "Kemenperin, the industry ministry", "its spokesman’s example, as reported by " + F("kem_outlet") + ", " + F("kem_date"), LX, 104, tInd, n4 - 0.2, { cls: "plate t28", w: 480 });
    tl.to(NK, { ingot: 1, duration: 0.7, ease: "back.out(1.4)" }, tInd + 0.5);
    camU(tInd - 0.6, 1.8, { tx: PLX + 1.5, ty: 1.0, tz: -4.4, dist: 5.6, az: 0, el: 12, shiftX: 0.06 }, "power2.inOut");
    // (one grey ingot and one scoop of ore, each with its price tag: the ore's price 1, the pig iron's 3.3 times it)
    lab3("<small>price</small><b>" + p1(F("kem_npi")) + "</b>", 3.58, QT + 0.02, -4.1, tInd + 0.9, n4 - 0.2, "nm plate nw t28", { w: 110, dx: -55, dy: 10 });
    lab3("<small>price</small><b>1</b>", 4.42, QT + 0.02, -4.1, tInd + 1.0, n4 - 0.2, "nm plate nw t28", { w: 110, dx: -55, dy: 10 });
    lab3("<small>nickel pig iron</small><b>" + p1(F("kem_npi")) + " times the ore’s price · before any cost</b>", 4.0, QT + 1.05, -4.5, wx("net.3", "nickel", -0.2), n4 - 0.2, "up plate nw t28", { w: 620, dy: -30 });
    tl.to(NK, { ingot: 0, duration: 0.5 }, n4 + 0.4);

    // ── net.4: three lit bars, one a year, against the ore's value; the glass line at 1; the marker across all three ──
    const bars4 = addU({ kind: "bars", x: 0, y: QT, z: 0, bars: YRS.map((y, k) => ({ x: NBX[k], z: NBZ, w: 0.62, d: 0.62, h: KB * R[y], style: "rkCoral", grow: 0 })) }, n4 - 0.5, tGone);
    // (the bars stand east of the balance, behind it: from the south-west the beam crosses none; the warehouse's dark wall and the sky
    //  behind them)
    camU(n4 - 0.5, 1.8, { tx: NBX[1] + 0.2, ty: 2.1, tz: NBZ + 0.4, dist: 10.9, az: -6, el: 3, shiftX: 0 }, "power2.inOut");
    camU(n4 + 1.4, n5 - n4 - 1.8, { az: -9, dist: 10.7 }, "sine.inOut");
    // (the marker named from here to the chapter's end, so "above the mark" and "below it" point at something)
    lab3(p1(F("r_mark")) + ": the mark", NBX[2] + 0.5, QT + KB * F("r_mark"), NBZ, n4 + 1.3, cEnd + 0.4, "nm left plate nw t28", { w: 200, dx: 14, dy: -8 });
    tl.to(NK, { one: 1, duration: 0.6 }, n4 + 0.2); tl.to(NK, { markW: 1, duration: 1.0, ease: "sine.inOut" }, n4 + 0.4);
    lab3("1: the ore’s own value", NBX[2] + 0.5, QT + KB, NBZ, n4 + 0.5, n5 + 0.4, "nm left plate nw t28", { w: 330, dx: 14, dy: -8 });
    YRS.forEach((y, k) => { const t = wx("net.4", p1(R[y]), -0.15);
      tl.to(bars4.bars[k], { grow: 1, duration: 1.2, ease: "power2.out" }, t);
      lab3("<small>" + y + "</small><b>" + p1(R[y]) + " times</b>", NBX[k], QT + KB * R[y] + 0.25, NBZ, t + 0.5, n7 - 0.3, "warm up plate nw t28", { w: 150, dy: -10 });
      if (k > 0) { tl.to(NK, { tilt: tiltOf(R[y]), oreK: ORE[y] / ORE[YRS[0]], duration: 1.2, ease: "sine.inOut" }, t); } });

    // ── net.5: the 2025 pan of ore; the energy ministry's plaque; the two pairs; the frosted ring; the three smelter outlines ──
    const tEn = wx("net.5", "energy", -0.4), tRose = wx("net.5", "rose", -0.3), tMin = wx("net.5", "mined", -0.3), tCould = wx("net.5", "could", -0.3), tThree = wx("net.5", "three", -0.3);
    camU(n5 - 0.3, 1.8, { tx: LP[0], ty: 2.0, tz: LP[1], dist: 4.8, az: -22, el: 4 }, "power2.inOut");     // (low: the heap against the sky)
    lab3("<small>2025</small><b>the ore processed at home</b>", LP[0], QT + 1.95, LP[1], n5 + 0.6, tEn + 1.2, "up plate nw t28", { w: 420, dy: -10 });
    tag(scene(tEn, n6, "cut"), "ESDM, the energy ministry", "ore processed at home", LX, 246, tEn, tCould - 0.2, { cls: "plate t28", w: 480 });
    camU(tEn - 0.3, 2.0, { tx: PLX + 1.6, ty: 1.25, tz: -4.6, dist: 7.2, az: 0, el: 11 }, "power2.inOut");
    // (beside the plaque, two small pairs: the glass column of the earlier count, a lit bar of the later; the columns are the quay's own)
    const PAIRS5 = [[P5X[0], ORE[YRS[1]], ORE[YRS[2]]], [P5X[1], 1, 1 + F("oc_mined_rise")]], HP = 0.9, PZ = P5Z;
    PAIRS5.forEach(([x, a, b], k) => { const g = addU({ kind: "bars", x: 0, y: QT, z: 0, bars: [{ x: x + 0.29, z: PZ, w: 0.5, d: 0.5, h: HP * (b / a), style: "rkCoral", grow: 0 }] }, tRose - 0.2, tGone);
      const t = k ? tMin : tRose; tl.to(NK, { [k ? "p5b" : "p5a"]: 1, duration: 0.5 }, t); tl.to(g.bars[0], { grow: 1, duration: 1.0, ease: "power2.out" }, t + 0.3); });
    lab3("<small>ore processed, million tonnes, " + YRS[1] + " → " + YRS[2] + "</small><b>" + Math.round(ORE[YRS[1]]) + " → " + Math.round(ORE[YRS[2]]) + ", +" + Math.round(F("oc_O_rise") * 100) + "%</b>", PAIRS5[0][0], QT + HP * (ORE[YRS[2]] / ORE[YRS[1]]) + 0.3, PZ, tRose + 0.6, tCould - 0.2, "up plate nw t28", { w: 520, dx: -190, dy: -12 });
    lab3("<small>nickel mined, " + YRS[1] + " → " + YRS[2] + " (" + YRS[2] + " estimated)</small><b>+" + p1(F("oc_mined_rise") * 100) + "%</b>", PAIRS5[1][0], QT + HP * (1 + F("oc_mined_rise")) + 0.3, PZ, tMin + 0.6, tCould - 0.2, "up plate nw t28", { w: 520, dx: 10, dy: -12 });
    camU(tCould - 0.6, 2.0, { tx: NBX[1] - 0.2, ty: 2.15, tz: NBZ + 0.2, dist: 10.4, az: -2, el: 4 }, "power2.inOut");   // (the bars, the ring, the outlines at their feet)
    tl.to(NK, { ring: 1, duration: 1.2, ease: "power2.inOut" }, tCould);
    lab3("ore count uncertain", NBX[2] + 0.62, QT + KB * R[YRS[2]] * 0.62, NBZ, tCould + 0.8, n7 - 0.3, "nm left plate nw t28", { w: 310, dx: 20, dy: -20 });
    tl.to(NK, { sm: 1, duration: 0.8 }, tThree);
    // (the three smelter outlines stand at the bars' feet, one for each year; the question mark of light between the last two)
    const qx = (NBX[1] + NBX[2]) / 2;
    const q = label3d("studio", "?", { x: NBX[2] + 0.72, y: QT + 0.42, z: NBZ + 0.78, dx: 14, dy: -36 }, tThree + 0.3, n6 + 0.4, { cls: "qlight", w: 80 });
    lab3("the same smelters counted?", NBX[2] + 0.72, QT + 0.42, NBZ + 0.78, tThree + 0.5, n6 + 0.4, "nm left plate nw t28", { w: 410, dx: 112, dy: -20 });

    // ── net.6: the two glass brackets, side-on: 2025 up to 3.6, above the marker; 2023 down to 3.1, below it ──
    camU(n6 - 0.5, 1.8, { tx: NBX[1], ty: 2.3, tz: NBZ, dist: 9.9, az: -4, el: 2 }, "power2.inOut");    // (side-on: both brackets cross the marker)
    camU(n6 + 1.4, n7 - n6 - 1.8, { az: -11, dist: 9.6 }, "sine.inOut");
    tl.to(NK, { sm: 0, duration: 0.5 }, n6 + 0.4);
    const tA = wx("net.6", "3.6", -0.9), tB = wx("net.6", "3.1", -0.9);
    tl.to(NK, { brA: 1, duration: 1.4, ease: "power2.inOut" }, tA);
    lab3("if ore grew as nickel mined did: <b>" + p1(F("oc_R_2025_at_mined_growth")) + "</b>", NBX[2] + 0.5, QT + KB * F("oc_R_2025_at_mined_growth"), NBZ, tA + 1.0, n7 - 0.3, "brk left plate nw t28", { w: 480, dx: 24, dy: -64 });
    tl.to(NK, { brB: 1, duration: 1.4, ease: "power2.inOut" }, tB);
    lab3("with the energy minister’s figure<br>for what smelters needed in " + YRS[0] + ",<br>" + Math.round(F("oc_minister_2023_mt")) + " million tonnes: <b>" + p1(F("oc_R_2023_at_minister")) + "</b>", NBX[0] - 0.55, QT + KB * F("oc_R_2023_at_minister"), NBZ, tB + 1.0, n7 - 0.3, "brk right plate nw t28", { w: 480, dx: -500, dy: 10 });

    // ── net.7, in short: the balance, the three bars, the marker, the brackets; the second lamp teal inside the frosted ring ──
    inShort("net.7", cEnd + 0.4); tl.set(NK, { yp: 0 }, cEnd);      // (no blank year plate after its year)
    camU(n7 - 0.6, 2.4, { tx: 7.1, ty: 4.2, tz: -4.2, dist: 24, az: 12, el: 6, shiftX: 0, shiftY: 0 }, "power2.inOut");      // (the lamp at the left, the bars at the right, as near as both fit)
    camU(n7 + 2.0, cEnd - n7 - 2.0, { az: 19, dist: 23.2 }, "sine.inOut");
    tl.to(QS.lamps[1], { lit: 1, frost: 1, duration: 0.7, ease: "sine.out" }, n7 + 0.8);
    lab3('worth more than the ore: <span class="y">yes</span><br>' + p1(F("r_mark")) + ' times every year: <span class="fr">uncertain</span>', ...LAMPP(1), n7 + 1.1, cEnd + 0.4, "lampans plate nw t28", { w: 440, dx: 44, dy: -34 });
  }
