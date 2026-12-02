  // ═════════════ 3 · sold and bought, and with whom ═════════════
  // Both ships at their berths in 2025, the clock tower's year; at each customs gate the passing container's HS chapter shows on the
  // gate's plate (BPS's plaque; what an HS chapter is, on screen). Each deck counted from above: the leaving deck's three largest
  // groups open on their cargo and light warm white (16 + 12 + 10 = 38), the arriving deck's light blue (16 + 15 + 13 = 44). The two
  // fuel blocks lift off and meet over the quay: the sold one opens into a heap of raw coal and a smaller gas tank, the bought one
  // into a large tank of refined fuel with a petrol and a diesel pump on its side, beside a smaller tank of crude. The camera rises to
  // the real Earth: lanes to the partners as wide as their shares, the year running 2002 to 2025, China's lane thickening, the two
  // small decks beside it counting; the lanes of what is bought drawn for 2025. In short: back to both decks from above, lit.
  {
    const c0 = BEG("today"), d1 = at("today.1s"), d2 = at("today.2"), d3 = at("today.3"), d4 = at("today.4"), d5 = at("today.5"), d6 = at("today.6"), cEnd = END("today");
    chapKick("today", d1 + 2.2);
    tl.to(QS.gate, { on: 0, duration: 0.3 }, at("hook.7s", -0.3));
    // today.1s: both ships side by side; the tower reads 2025; at the gates each container's chapter shows on a plate as it passes
    paint("L", 0, 100, { dark: 0, tone: 0, open: 0, cargo: CG.none }, c0 + 0.3, 1.0);
    paint("R", 0, 100, { dark: 0, tone: 0, open: 0, cargo: CG.none }, c0 + 0.3, 1.0);
    tl.to(U, { night: 0.6, duration: 1.5 }, c0);
    camU(c0 - 0.2, 2.6, { tx: 0, ty: 1.2, tz: -1.6, dist: 25, az: 0, el: 11, shiftX: 0, shiftY: 0.02 }, "power2.inOut");
    camU(c0 + 2.6, d2 - c0 - 2.8, { dist: 22.5, az: 5, el: 12 }, "sine.inOut");
    const clk = label3d("studio", "", { x: CLK[0], y: CLK[1] + CLKF, z: CLK[2] + 0.27, dx: -42, dy: -15 }, c0 + 0.6, d2, { cls: "clockyr", w: 84 }); steps(clk, [F("year")], [c0 + 0.6]);
    tl.to(QS.gate, { on: 1, duration: 0.6 }, c0 + 0.5);
    // the gates' plates: the chapter of each container as it passes (the leaving side's three largest, the arriving side's), one at a
    // time, as each truck reaches its gate (the trucks pass every 5/3 s: gate.run runs with the timeline)
    const codesX = [1, 2, 3].map((k) => F("x_top" + k + "_ch")), codesM = [1, 2, 3].map((k) => F("m_top" + k + "_ch"));
    ["L", "R"].forEach((sd) => { const pl = label3d("studio", "", { x: GATEX[sd], y: QT + 1.85, z: LANEZ + 0.95, dx: -30, dy: -18 }, d1 - 0.2, d2 - 0.3, { cls: "hsplate", w: 60 });
      const vals = [], times = []; for (let t = 0; t < TOTAL; t += 5 / 3) { const tt = t + (sd === "L" ? 0.83 : 0.83); if (tt < d1 - 0.2 || tt > d2) continue; vals.push((sd === "L" ? codesX : codesM)[vals.length % 3]); times.push(tt); }
      steps(pl, vals, times, d2 - 0.3); });
    board([F("page_bps")], { x: 0.95, y: QT + 0.75, z: -1.2, w: 4.4, h: 0.7, depth: 0.08, tilt: 4, bg: "#0E1A24", fg: "#DCE6EF" }, wx("today.1s", "BPS,", -0.1), d2 - 0.2);
    tag(scene(d1, d2, "cut"), "HS chapter", "a customs group of goods with a number (" + F("x_top1_ch") + " is fuels, " + F("x_top3_ch") + " is " + F("x_top3_say") + ")", LX, 250, d1 + 0.2, d2 - 0.3, { w: 590, cls: "plate t28" });
    tl.to(QS.gate, { on: 0, duration: 0.4 }, d2 - 0.2);
    // today.2: the leaving deck from above; its three largest groups open on their cargo and light warm white; the rest stay dim
    const XC = F("x_containers"), nCoal = Math.round(XC[0] * F("fuel_x_rest_pct") / 100);
    const XB = [[0, XC[0]], [XC[0], XC[0] + XC[1]], [XC[0] + XC[1], XC[0] + XC[1] + XC[2]]];
    const tF = wx("today.2", "fuels,", -0.2), tP = wx("today.2", "palm", -0.2), tI = wx("today.2", "iron", -0.2), tT = wx("today.2", "together", -0.1);
    camU(d2 - 0.6, 1.6, { tx: -SHX + 0.4, ty: 0.8, tz: SHZ - 0.4, dist: 15.5, az: -10, el: 58, shiftX: 0.15 }, "power2.inOut");
    tl.to(QS.shipL, { lights: 0.06, duration: 0.8 }, d2 - 0.4); tl.to(QS, { bloomK: 0.3, duration: 0.8 }, d2 - 0.4); tl.to(QS.shipL, { lights: 1, duration: 0.8 }, d3); tl.to(QS.shipR, { lights: 0.1, duration: 0.8 }, d3); tl.to(QS.shipR, { lights: 1, duration: 0.8 }, d4 - 0.2); tl.to(QS, { bloomK: 0.7, duration: 0.8 }, d4 - 0.2);      // (no glow over the tiles being counted)
    camU(d2 + 1.0, d3 - d2 - 1.4, { dist: 14.5, az: 4, el: 62 }, "sine.inOut");
    paint("L", 0, nCoal, { cargo: CG.coal, tone: 1, open: 1, pop: 1 }, tF, 0.7); paint("L", nCoal, XC[0], { cargo: CG.drums, tone: 1, open: 1, pop: 1 }, tF + 0.5, 0.4);
    paint("L", XB[1][0], XB[1][1], { cargo: CG.palm, tone: 1, open: 1, pop: 1 }, tP, 0.8);
    paint("L", XB[2][0], XB[2][1], { cargo: CG.coils, tone: 1, open: 1, pop: 1 }, tI, 0.7);
    // a block's label over its middle (the blocks are bands along the deck, one after another from the water side)
    const midS = (side) => (a, b) => { let x = 0, z = 0; for (let s = a; s < b; s++) { const p = slotW(side, s); x += p[0]; z += p[2]; } return [x / (b - a), DECKY + CHT + 0.15, z / (b - a)]; };
    const midL = midS("L");
    const pctX = (k) => p1(F("x_top" + k + "_pct")) + "%";
    // (each label off the bow, beside the deck, over no tile: a leader to its block's end)
    const endLab = (side, html, a, b, t, t1, w, dy) => { const L = side === "L"; let mx = L ? Infinity : -Infinity, mz = 0; for (let s = a; s < b; s++) { const p = slotW(side, s); mx = L ? Math.min(mx, p[0]) : Math.max(mx, p[0]); mz += p[2]; }
      const dx = L ? -(w + 110) : 110; return lab3(leader(dx, dy, L ? w + 2 : -2, 24) + plated(html, "plate"), mx + (L ? -0.35 : 0.35), DECKY + CHT, mz / (b - a), t, t1, "nmx t28 nw " + (L ? "right" : "left"), { w, dx, dy }); };
    endLab("L", "fuels <b>" + pctX(1) + "</b>", ...XB[0], tF + 0.4, d3 - 0.2, 230, 60);
    endLab("L", "palm oil and other<br>fats and oils <b>" + pctX(2) + "</b>", ...XB[1], tP + 0.4, d3 - 0.2, 320, -40);
    endLab("L", "iron and steel <b>" + pctX(3) + "</b>", ...XB[2], tI + 0.4, d3 - 0.2, 320, -110);
    tag(scene(tT, d3, "cut"), "", "<b>" + Math.round(F("x_three_pct")) + "% of exports</b>", LX, 150, tT, d3 - 0.2, { cls: "warm plate big38", w: 360 });
    // today.3: the camera crosses to the arriving deck; its three largest light blue
    const MC = F("m_containers"), MB = [[0, MC[0]], [MC[0], MC[0] + MC[1]], [MC[0] + MC[1], MC[0] + MC[1] + MC[2]]];
    const tF3 = wx("today.3", "fuels,", -0.2), tM3 = wx("today.3", "machinery,", -0.2), tE3 = wx("today.3", "electrical", -0.2), tT3 = wx("today.3", "together", -0.1);
    camU(d3 - 0.3, 1.8, { tx: SHX - 0.4, ty: 0.8, tz: SHZ - 0.4, dist: 15.5, az: 8, el: 58, shiftX: -0.15 }, "power2.inOut");
    camU(d3 + 1.5, d4 - d3 - 1.7, { dist: 14.5, az: -4, el: 62 }, "sine.inOut");
    paint("R", MB[0][0], MB[0][1], { cargo: CG.tanks, tone: 1, open: 1, pop: 1 }, tF3, 0.7);
    paint("R", MB[1][0], MB[1][1], { cargo: CG.machines, tone: 1, open: 1, pop: 1 }, tM3, 0.7);
    paint("R", MB[2][0], MB[2][1], { cargo: CG.screens, tone: 1, open: 1, pop: 1 }, tE3, 0.7);
    const midR = midS("R");
    const pctM = (k) => p1(F("m_top" + k + "_pct")) + "%";
    endLab("R", "fuels <b>" + pctM(1) + "</b>", ...MB[0], tF3 + 0.4, d4 - 0.2, 230, 60);
    endLab("R", "machinery <b>" + pctM(2) + "</b>", ...MB[1], tM3 + 0.4, d4 - 0.2, 270, -20);
    endLab("R", "electrical goods<br>and electronics <b>" + pctM(3) + "</b>", ...MB[2], tE3 + 0.4, d4 - 0.2, 330, -120);
    tag(scene(tT3, d4, "cut"), "", "<b>" + Math.round(F("m_three_pct")) + "% of imports</b>", LX, 150, tT3, d4 - 0.2, { cls: "blue plate big38", w: 360 });
    // today.4: the two fuel blocks lift off their decks and meet over the quay; the sold one opens into raw coal and a smaller gas tank,
    // the bought one into a large tank of refined fuel (a petrol and a diesel pump on its side) and a smaller tank of crude
    const tC4 = wx("today.4", "coal,", -0.6), tO4 = wx("today.4", "oil,", -0.5), tR4 = wx("today.4", "refined,", -0.2);
    // (from the south-west, over the arriving ship's bow: the blocks fly in from the decks; the tank farm and the warehouse far behind)
    camU(d4 - 0.4, 2.0, { tx: FUELP[0] + 0.25, ty: 0.8, tz: FUELP[2] + 0.2, dist: 6.6, az: -16, el: 21, shiftX: 0, shiftY: 0.03 }, "power2.inOut");
    camU(d4 + 1.8, d5 - d4 - 3.4, { dist: 6.3, az: -22, el: 20 }, "sine.inOut");
    tl.to(QS, { wdoor: 0, duration: 0.6 }, d4 - 0.4); tl.to(QS, { wdoor: 1, duration: 0.4 }, d5 + 0.6);
    // (the pumps on the refined tank's side toward the camera: the head places them; their names as "petrol" and "diesel" are said)
    { const R = 0.78 * FUELS, a0 = Math.atan2(0.95, -0.31), pp = (da) => [FUELP[0] + FUELS * 1.25 + Math.cos(a0 + da) * R, QT + 0.66 * FUELS, FUELP[2] + Math.sin(a0 + da) * R];
      lab3("petrol", ...pp(0.32), wx("today.4", "petrol,", -0.1), d5 - 0.4, "nm plate nw", { w: 110, dy: -34 });
      lab3("diesel", ...pp(-0.32), wx("today.4", "diesel", -0.1), d5 - 0.4, "nm plate nw", { w: 110, dy: -34 }); }
    paint("L", 0, XC[0], { vis: 0 }, d4 + 0.05, 0.05); paint("R", 0, MC[0], { vis: 0 }, d4 + 0.05, 0.05);
    tl.to(QS.fuel, { lift: 1, duration: 2.2, ease: "power1.inOut" }, d4 + 0.05);
    tl.to(QS.fuel, { openX: 1, duration: 1.0, ease: "power2.out" }, tC4);
    tl.to(QS.fuel, { openM: 1, duration: 1.0, ease: "power2.out" }, tO4);
    lab3("<small>sold</small><b>mainly coal, a raw fuel</b>", FUELP[0] - 1.9 * FUELS, QT + 1.25 * FUELS, FUELP[2], tC4 + 0.8, d5 - 0.4, "warm up plate nw", { w: 300, dy: -10 });
    lab3("<small>bought</small><b>mainly oil, most of it<br>already refined</b>", FUELP[0] + 1.6 * FUELS, QT + 1.5 * FUELS, FUELP[2], tR4, d5 - 0.4, "blue up plate nw", { w: 300, dy: -10 });
    // (the blocks back on their decks while the Earth is on screen, the fuel pieces gone)
    tl.set(QS.fuel, { lift: 0, openX: 0, openM: 0 }, d5 + 0.6); paint("L", 0, XC[0], { vis: 1 }, d5 + 0.6, 0.05); paint("R", 0, MC[0], { vis: 1 }, d5 + 0.6, 0.05);
    // today.5: the camera rises from the quay to the real Earth: the lanes to the partners, each as wide as its share; the years run
    // from 2002 to 2025 and China's lane thickens; the leaving deck's hundred beside it counts 5, then 24; the arriving deck's, 36
    const t24 = wx("today.5", "24", 0.1), tUp = end("today.4", 0.15), tSw = d5 + 0.05, tCh = wx("today.5", "China", -0.3), t02 = wx("today.5", "2002,", 0.2), t25 = wx("today.5", "2025.", 0.1), tAl = wx("today.5", "supplied", -0.4);
    camU(tUp, tSw - tUp + 0.1, { tx: 0, ty: 1.0, tz: 4, dist: 46, az: 0, el: 86 }, "power2.in");
    veilLight(tSw, { k: 0.8, in: 0.3, out: 0.5 });
    tl.set(U, { on: 0 }, tSw);
    tl.set(SP, { on: 1, rot: 0, chase: 0, lookR: 0, shiftX: 0.1, shiftY: 0, fov: 32, sunLon: 112, sunLat: 6, clouds: 0.4, camLon: D.home[0], camLat: D.home[1], camDist: 1.25 }, tSw);
    space(tSw + 0.05, 1.6, { camLon: 114, camLat: 11, camDist: 3.05 }, "power2.out");
    space(tSw + 1.8, t25 - tSw - 1.8, { camLon: 115.5, camLat: 11.3, camDist: 3.0 }, "sine.inOut");
    space(t25 + 0.2, d6 - t25 - 1.4, { camLon: 112, camLat: 11, camDist: 3.0 }, "sine.inOut");
    Object.assign(GS, { lanes: 0, buy: 0, year: F("china_x_first_year"), deck: 0, nX: 0, nM: 0 });
    tl.to(GS, { lanes: 1, duration: 1.4, ease: "power1.inOut" }, tSw + 0.5);
    const yX0 = F("china_x_first_year"), yX1 = F("year");
    tl.to(GS, { year: yX1, duration: t24 - t02 + 0.3, ease: "none" }, t02 - 0.2);
    tl.to(GS, { deck: 1, duration: 0.6 }, tCh);
    tl.to(GS, { nX: Math.round(F("china_x_first")), duration: 0.5, ease: "none" }, wx("today.5", "percent", -0.3, 1));
    tl.to(GS, { nX: Math.round(F("china_x_pct")), duration: t24 - t02, ease: "none" }, t02);
    tl.to(GS, { buy: 1, duration: 1.2, ease: "power1.inOut" }, tAl);
    tl.to(GS, { nM: Math.round(F("china_m_pct")), duration: 1.1, ease: "none" }, tAl + 0.3);
    const yr5 = box(scene(tCh - 0.3, d6, "cut"), "datestamp yr-big", "<small>Year</small>", LX, 690, 260); on(yr5, tCh - 0.2, d6 - 0.6);
    const ys = []; for (let y = yX0; y <= yX1; y++) ys.push(y);
    steps(el("div", "tk", yr5), ys, ys.map((y) => (t02 - 0.2) + ((y - yX0) / (yX1 - yX0)) * (t24 - t02 + 0.3)), d6);
    // the lanes' names, at their ends or where they leave the visible Earth (the United States and the European Union lie beyond it)
    const slerpLL = (a, b, f) => { const v = (lo, la) => [Math.cos(la * Math.PI / 180) * Math.cos(lo * Math.PI / 180), Math.cos(la * Math.PI / 180) * Math.sin(lo * Math.PI / 180), Math.sin(la * Math.PI / 180)];
      const A = v(...a), B = v(...b), w = Math.acos(Math.max(-1, Math.min(1, A[0] * B[0] + A[1] * B[1] + A[2] * B[2]))), s1 = Math.sin((1 - f) * w) / Math.sin(w), s2 = Math.sin(f * w) / Math.sin(w);
      const P = [0, 1, 2].map((k) => s1 * A[k] + s2 * B[k]); return [Math.atan2(P[1], P[0]) * 180 / Math.PI, Math.asin(P[2]) * 180 / Math.PI]; };
    const NAMES = Object.fromEntries(F("lane_keys").map((k, i) => [k, F("lanes")[i]]));
    const far = { usa: VIA.usa[2], eu: VIA.eu[3] };              // (where those two lanes still show on the Earth's near side)
    F("lane_keys").forEach((k) => { if (k === "china") return; const p = far[k] || D.laneEnds[k];
      globeLab(k === "asean" ? "other ASEAN countries" : k === "eu" ? "to the European Union" : NAMES[k], p[0], p[1], tSw + 1.2, d6 - 0.5, k === "eu" ? { cls: "nodot lanenm ends", w: 250, dx: -310, dy: -14, alt: 60 } : k === "asean" ? { cls: "nodot lanenm ends", w: 250, dx: -262, dy: -14, alt: 60 } : { cls: "nodot lanenm", w: 170, dx: -15, dy: -14, alt: 60 }); });
    globeLab("China", D.laneEnds.china[0], D.laneEnds.china[1], tSw + 1.2, d6 - 0.5, { cls: "nodot lanenm hi", w: 120, dx: -30, dy: -16, alt: 60 });
    // the two small decks beside the lane: which is which
    globeLab("sold", DECKLL[0], DECKLL[1], tCh + 0.4, d6 - 0.5, { cls: "nodot lanenm warmw", w: 90, dx: -107, dy: 42, alt: 400 });
    globeLab("bought", DECKLL[0], DECKLL[1], tAl + 0.2, d6 - 0.5, { cls: "nodot lanenm buyb", w: 90, dx: 21, dy: 42, alt: 400 });
    const pX = (v) => Math.round(v) + "%";
    tag(scene(tCh, d6, "cut"), "to China", pX(F("china_x_first")) + " of exports, " + yX0 + " → <b>" + pX(F("china_x_pct")) + "</b>, " + yX1, LX, 486, t02 + 0.2, d6 - 0.5, { cls: "warm", w: 330 });
    tag(scene(tAl, d6, "cut"), "from China", "<b>" + pX(F("china_m_pct")) + "</b> of imports, " + yX1, LX, 600, tAl + 0.6, d6 - 0.5, { cls: "blue", w: 330 });
    credit(tSw + 0.6, d6 - 0.3, F("page_bps"), { y: 814 }); credit(tSw + 0.6, d6 - 0.3, "by destination and by origin");
    // today.6, in short: back to the quay, both decks from above, the 38 and the 44 lit, the lane to China bright on the water beyond
    const tDn = d6 - 1.0;
    space(tDn, 0.95, { camLon: D.home[0], camLat: D.home[1], camDist: 1.06 }, "power2.in");
    veilLight(d6 - 0.05, { k: 0.8, in: 0.3, out: 0.5 });
    tl.set(SP, { on: 0 }, d6 - 0.05);
    // (from nearly straight above: the cranes' legs and booms stand beside the decks, not over them; the lane on the water in front)
    tl.set(U, { on: 1, tx: 0, ty: 0.8, tz: 4.0, dist: 38, az: 0, el: 87, shiftX: 0, shiftY: 0 }, d6 - 0.05);
    camU(d6, 1.6, { dist: 30.4, el: 84, az: 1.5, tz: 4.2 }, "power2.out");
    camU(d6 + 1.6, cEnd - d6 - 1.4, { az: -3.5, el: 80, dist: 29.4 }, "sine.inOut");
    tl.to([QS.shipL, QS.shipR], { lights: 0.12, duration: 0.6 }, d6); tl.to(QS, { bloomK: 0.34, duration: 0.6 }, d6); tl.to([QS.shipL, QS.shipR], { lights: 1, duration: 0.8 }, cEnd + 1.7); tl.to(QS, { bloomK: 0.7, duration: 0.8 }, cEnd + 1.7);      // (no glow over the lit tiles)
    inShort("today.6", cEnd + 0.2);
    tl.to(QS, { lane: 1, duration: 1.0 }, d6 + 0.6);
    lab3("<b>" + Math.round(F("x_three_pct")) + "% of exports</b>", -SHX, DECKY + CHT + 0.3, SHZ + 2.3, d6 + 0.9, cEnd - 0.2, "warm up plate big2 nw", { w: 240, dy: -10 });
    lab3("<b>" + Math.round(F("m_three_pct")) + "% of imports</b>", SHX, DECKY + CHT + 0.3, SHZ + 2.3, d6 + 0.9, cEnd - 0.2, "blue up plate big2 nw", { w: 240, dy: -10 });
    lab3("China", 0, 0.05, 8.35, d6 + 1.4, cEnd + 0.2, "nm plate nw t28", { w: 150, dy: -60 });
  }
