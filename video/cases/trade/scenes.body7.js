  // ═════════════ 7 · Nickel: batteries, jobs and profits ═════════════
  // (DIRECTION.md section 3, chapter 7; with CUT 2 gain.2 is gone, and gain.1 takes its label.) gain.1: the smelter's second line
  // again, drums of paste, bags of nickel sulphate, plates of nickel metal and trays of battery cells coming down it; "MHP exported,
  // 2025: 99.9% to China"; on the leaving deck a hundred containers of nickel products, the clock tower running 2022 to 2025 as
  // 7, then 10, 19 and 24 of them light; at the line's end the third lamp lights teal. gain.3: the relief map again, the three
  // provinces lit and named; BPS's survey on a plaque. gain.4: the long rack of hard hats, one for every thousand workers: the first
  // row 130, then 426; a few grey outlines; an empty row of pegs; the fourth lamp lights teal. gain.5: the strongbox, shut, its lane
  // leading away; forty slots, ten lit; the fifth lamp stays dark; a container through the customs gate, its plate read. gain.6, in
  // short: the battery containers, the rack, the shut strongbox, the lamps. Nothing cheers a teal lamp.
  {
    const c0 = BEG("gain"), g1 = at("gain.1"), g3 = at("gain.3"), g4 = at("gain.4"), g5 = at("gain.5"), g6 = at("gain.6"), cEnd = END("gain"), e1 = end("gain.1");
    chapKick("gain", g1 + 1.6);
    const YB = F("batt_y0"), YB1 = F("batt_y1"), LIT = F("batt_lit"), HATS = F("jobs_hats");
    // the lamps' words from the earlier chapters go; the lamps keep their light
    // ── gain.1: line 2 carries the battery things; the leaving deck's hundred, the year running, the battery containers lighting;
    //    the third lamp at the line's end ──
    tl.set(NK, { l2batt: 1 }, c0 + 0.5);
    camU(c0 + 0.2, g1 - c0 + 0.2, { tx: 1.3, ty: 0.9, tz: -11.4, dist: 5.8, az: -10, el: 28, shiftX: 0, shiftY: 0 }, "power2.inOut");
    lab3("<small>MHP exported, " + YB1 + "</small><b>" + p1(F("mhp_china_pct")) + "% to China (BPS)</b>", 1.6, QT + 1.0, L2Z, g1 + 0.3, wx("gain.1", "Battery", -0.4), "up plate nw t28", { w: 340, dy: -10 });
    lab3("paste · nickel sulphate · nickel metal · battery cells", 1.0, QT + 0.3, L2Z + 0.55, g1 + 0.6, wx("gain.1", "Battery", -0.4), "nm plate nw t28", { w: 660, dy: 8 });   // (under the belt)
    // (a new count: the leaving deck is cleared, then refilled with a hundred plain closed containers of nickel products; the battery
    //  materials and cells then light as one block, 7, 10, 19 and 24 of them)
    const tBt = wx("gain.1", "Battery", -0.3), tY = [0, 1, 2, 3].map((k) => tBt + 1.95 + k * 0.9);
    paint("L", 0, 100, { lift: 1, vis: 0 }, tBt - 0.2, 0.8);
    paint("L", 0, 100, { lift: 0, vis: 1, tone: 0, open: 0, dark: 0.45, cargo: CG.none }, tBt + 0.7, 1.0);     // (plain, unlit: the lit ones stand out)
    // (the deck's lit cells, the clock tower and the mast in one picture, the lamp's words to its left, clear of the brand mark)
    tl.set(PQ.poles, { 1: 0 }, tBt - 0.3); tl.set(PQ.poles, { 1: 1 }, g4 + 8);      // (its pole crossed the count's words)
    tl.to(QS, { bloomK: 0.36, duration: 0.6 }, tBt - 0.6); tl.to(QS.shipL, { lights: 0.25, duration: 0.6 }, tBt - 0.6); tl.to(QS, { bloomK: 0.7, duration: 0.4 }, g3 + 1.0); tl.to(QS.shipL, { lights: 1, duration: 0.4 }, g3 + 1.0);      // (no glow over the containers being counted)
    camU(tBt - 0.6, 0.75, { tx: -3.6, ty: 1.5, tz: -6.5, dist: 7.4, az: -8, el: 36 }, "power1.in");      // (west of the mast: straight back, the camera went through its lamps)
    camU(tBt + 0.15, 0.95, { tx: -6.4, ty: 2.2, tz: 0.4, dist: 19, az: 6, el: 30 }, "power1.out");
    camU(tBt + 1.1, e1 - tBt - 0.9, { az: 3, dist: 18.6 }, "sine.inOut");
    tl.to(QS, { clock: 1, duration: 0.4 }, tBt - 0.6);
    const tUp = e1 + 0.25;                                // (the camera rises to the relief map: the clock's year goes with the quay)
    const clk = label3d("studio", "", { x: CLKP[0], y: CLKP[1], z: CLKP[2], dx: -42, dy: -15 }, tBt - 0.4, tUp, { cls: "clockyr", w: 84 });
    const yrsB = []; for (let y = YB; y <= YB1; y++) yrsB.push(y);
    steps(clk, yrsB, tY, tUp);
    LIT.forEach((n, k) => paint("L", k ? LIT[k - 1] : 0, n, { tone: 1, dark: 0, open: 0, pop: 1 }, tY[k], 0.4));
    tag(scene(tY[0] + 0.2, e1 + 0.4, "cut"), "battery materials and cells", Math.round(F("batt_" + YB) * 100) + "% → <b>" + Math.round(F("batt_" + YB1) * 100) + "%</b> of nickel products exported", LX, 150, tY[3] + 0.4, e1 + 0.3, { w: 640, cls: "t28" });
    credit(tBt, e1, F("page_bps") + " · customs records", { x: RX, anchor: "end" });   // (off the lit containers)
    tl.to(QS.lamps[2], { lit: 1, duration: 0.6, ease: "sine.out" }, e1 - 0.6);
    lab3('batteries: <span class="y">yes</span>', ...LAMPP(2), e1 - 0.3, e1 + 1.1, "lampans plate nw t28", { w: 250, dx: -290, dy: -18 });

    // ── gain.3: the relief map again, the three nickel provinces lit and named; BPS's labour survey on a plaque ──
    const tSwR = g3 + 0.3, tDn = g4 - 0.4;
    camU(tUp, tSwR - tUp + 0.1, { tx: -5.0, ty: 1.0, tz: -2.0, dist: 46, az: 0, el: 86 }, "power2.in");
    veilLight(tSwR, { k: 0.8, in: 0.3, out: 0.5 });
    tl.set(U, { on: 0 }, tSwR);
    // (while the map is up and the quay out of sight, the nickel chapters' things go: the balance and its scale, the inputs, the
    //  barge; the arriving berth's crane back at its parking place; the warehouse's door lit again, the clock's face dark)
    const tClr = tSwR + 0.35;
    tl.set(NK, { bal: 0, scale: 0, mark: 0, markW: 0, one: 0, brA: 0, brB: 0, ring: 0, oreL: 0, prodR: 0, inputs: 0, yp: 0 }, tClr);
    tl.set(QS.barge, { k: 0 }, tClr); tl.set(QS.crane.R, { dx: 22 - CRX.R }, tClr);
     tl.set(QS, { wdoor: 1, clock: 0 }, tClr);
    tl.set(RL, { on: 1, camLon: 124.6, camLat: -5.6, camAlt: 26, tgtLon: 124.8, tgtLat: -2.6, tgtAlt: 0, fov: 34, exag: 10, borders: 0.32, night: 0, lightsK: 0, dim: 0.04, glow: 0, lift: 0,
      hotK: 0, hotLift: 0, litK: 0, lowK: 0, fog: 0.006, shiftX: 0, shiftY: 0 }, tSwR);
    camR(tSwR + 0.05, 2.3, { camLon: 124.6, camLat: -14, camAlt: 7.6, tgtLon: 125.0, tgtLat: -3.0 }, "power2.out");
    camR(tSwR + 2.4, tDn - tSwR - 3.3, { camLon: 125.2, camLat: -13.8, camAlt: 7.4 }, "sine.inOut");
    const tBPS = wx("gain.3", "BPS's", -0.2), tMan = wx("gain.3", "manufacturing", -0.2), tProv = wx("gain.3", "provinces:", -0.4);
    label3d("relief", plated("BPS · labour force survey, " + F("survey_rounds"), "plate"), { lon: 128.4, lat: -4.9, alt: 0.05, dx: -200, dy: -24 }, tBPS, tDn - 0.4, { cls: "mapplaque plate nw", w: 400 });   // (on the Banda Sea, in the picture)
    tag(scene(tMan - 0.1, tDn, "cut"), "", "people whose main work is in manufacturing, " + F("jobs_y0") + " → " + F("jobs_y1"), LX, 150, tMan, tDn - 0.4, { w: 620, cls: "plate t28" });
    tl.to(RL.heat, { k: 0.16, duration: 0.9, ease: "sine.inOut" }, tProv);     // (a soft warm light on the three, the outlines still read)
    D.nickelProv.forEach((p, i) => { const J = F("jobs_prov")[p.name], w = Math.max(330, Math.round(p.name.length * 16 + 40)), t = wx("gain.3", p.name.split(" ")[0], -0.15);
      label3d("relief", plated(p.name + "<br><b>" + nf(J[0]) + " → " + nf(J[1]) + "</b>", "plate"), { lon: p.at[0], lat: p.at[1], alt: 0.3, dx: i === 0 ? -w - 40 : i === 1 ? 70 : 60, dy: i === 1 ? -20 : -36 }, t, tDn - 0.4, { cls: "provnm plate nw t28", w }); });
    credit(tSwR + 0.8, tDn - 0.2, "BPS · labour force survey · relief: NASA Blue Marble, ETOPO 2022 · province outlines: geoBoundaries, © OpenStreetMap contributors");
    camR(tDn - 0.95, 0.9, { camLon: 124.6, camLat: -5.6, camAlt: 26, tgtLon: 124.8, tgtLat: -2.6 }, "power2.in");
    veilLight(tDn, { k: 0.8, in: 0.3, out: 0.5 });
    tl.set(RL, { on: 0 }, tDn); tl.to(RL.heat, { k: 0, duration: 0.3 }, tDn + 0.1);

    // ── gain.4: the rack of hard hats along the west yard, one for every thousand workers: the first row holds 130 (2014); hats drop
    //    onto the rows below until there are 426 (2025); a few at the end grey outlines; an empty row of pegs; the fourth lamp ──
    tl.set(NK, { rack: 1, hats: HATS[0] }, tDn - 0.1);
    const RYP = (r) => QT + [1.62, 1.31, 1.0, 0.69, 0.38][r];
    // (from the south-west, looking along the rack: the first row full, receding toward the mast; as the hats drop the camera travels
    //  east along it to the last ones, the grey outlines and the empty row; then back, the mast in the picture for the fourth lamp)
    // (close enough that a hat reads as a hard hat, dome and brim: from the rack's west end along it, then along it to the east part)
    tl.set(U, { on: 1, tx: -15.35, ty: 2.12, tz: RACK.z, dist: 26, az: -14, el: 62, shiftX: 0, shiftY: 0 }, tDn);
    camU(tDn + 0.05, 1.3, { dist: 1.55, az: -16, el: 9 }, "power2.out");     // (the first hats close: dome, brim, ridge; then back along the row)
    camU(tDn + 1.75, 1.2, { tx: -13.5, ty: 1.7, dist: 3.6, az: -40, el: 9 }, "power2.inOut");
    const t426 = wx("gain.4", "426", -0.35), tNot = wx("gain.4", "Not", -0.1), tWork = wx("gain.4", "workers", -0.2), tL4 = end("gain.4", -0.8);
    lab3("<small>" + F("jobs_y0") + "</small><b>" + nf(F("jobs_0")) + "</b>", -13.9, RYP(0) + 0.18, RACK.z + 0.1, wx("gain.4", "130", -0.2), tNot - 0.2, "warm up plate nw t28", { w: 180, dy: -12 });
    tl.to(NK, { hats: HATS[1], duration: 2.8, ease: "none" }, t426);
    camU(t426 - 0.3, tNot - t426 + 0.1, { tx: -7.9, ty: 1.3, dist: 3.6, az: -36, el: 8 }, "sine.inOut");
    const lastX = RACK.x0 + 0.06 + (129 - ((HATS[1] - 1) % 130)) * (RACK.x1 - RACK.x0 - 0.12) / 129;    // (row 3 fills from the east end)
    lab3("<small>" + F("jobs_y1") + "</small><b>" + nf(F("jobs_1")) + "</b>", lastX, RYP(3) + 0.12, RACK.z + 0.1, t426 + 2.0, tWork + 1.0, "warm up plate nw t28", { w: 180, dx: -200, dy: -30 });
    tl.to(NK, { grey: 1, duration: 0.6 }, tNot);
    lab3(F("page_plant"), lastX, RYP(3) - 0.12, RACK.z + 0.1, tNot + 0.3, tWork + 1.0, "nm plate nw t28", { w: 560, dx: -580, dy: 6 });
    camU(tNot + 0.2, tWork - tNot + 1.2, { tx: -7.7, dist: 3.9, az: -32 }, "sine.inOut");
    lab3("workers in company dormitories may be missed", -7.4, RYP(4) + 0.12, RACK.z + 0.1, tWork, tL4 + 0.4, "nm plate nw t28", { w: 620, dy: -8 });   // (clear of the credit)
    // (back from the rack, its east part in the picture and the mast beyond it, the lamps' lenses toward the camera: the fourth lamp
    //  lights with the rack still in view)
    camU(tWork + 1.0, tL4 + 0.4 - tWork - 1.0, { tx: -5.5, ty: 2.95, tz: -2.4, dist: 14.6, az: -27, el: 5, shiftX: -0.08 }, "sine.inOut");
    // (the leaving ship is out while the rack and the mast are the picture; it comes back to its berth at the end of gain.5)
    tl.set(QS, { clk: 0 }, tDn - 0.2);                   // (the clock tower stood in front of the rack; back for chapter 8)
    tl.set(QS.shipL, { x: -42 }, tDn - 0.2); tl.to(QS.shipL, { x: 0, duration: 2.6, ease: "power2.out" }, g6 - 3.2);
    tl.to(QS.lamps[3], { lit: 1, duration: 0.6, ease: "sine.out" }, tL4);
    lab3('jobs in the survey: <span class="y">yes</span>', ...LAMPP(3), end("gain.4", -0.5), g5 - 0.2, "lampans plate nw t28", { w: 330, dx: -370, dy: -18 });
    credit(tDn + 0.2, g5 - 0.2, "BPS · labour force survey (Sakernas), " + F("survey_rounds"));
    credit(g5 + 0.3, g6 - 3.1, F("seki_src").replace("SEKI table", "SEKI, table") + " · " + F("page_bps") + " · customs records");   // (gain.5's own records)
    credit(g6 + 0.2, cEnd - 0.2, F("page_bps") + " · customs records · labour force survey (Sakernas), " + F("survey_rounds"));

    // ── gain.5: the strongbox, shut, its lane leading away to the sea; forty small slots, ten lit; the fifth lamp stays dark; behind,
    //    a container passes the customs gate and its plate is read; the strongbox is not opened ──
    tl.to(NK, { sbox: 1, duration: 0.9, ease: "power2.out" }, g5 - 0.6);
    const tTr = wx("gain.5", "Trade", -0.3);
    camU(g5 - 0.4, 1.8, { tx: 1.15, ty: 0.95, tz: -4.4, dist: 5.2, az: -10, el: 8, shiftX: 0 }, "power2.inOut");      // (first the box and its board of forty slots)
    camU(g5 + 1.5, tTr - g5 - 1.9, { az: 4, dist: 4.7 }, "sine.inOut");
    camU(tTr - 0.5, 1.7, { tx: -0.3, ty: 2.5, tz: -3.4, dist: 19, az: -2, el: 8, shiftX: 0 }, "power2.inOut");     // (the box, its board of forty slots, the mast's lamps whole,
    camU(tTr + 1.3, g6 - tTr - 2.0, { az: 1, dist: 18.4 }, "sine.inOut");                                  //  the fifth the subject, the gate)                                   //  forty slots, the fifth lamp, the gate)
    tl.to(NK, { slane: 1, duration: 1.2 }, g5 + 0.6);
    tl.to(QS.lamps[4], { warm: 0.6, duration: 0.6 }, wx("gain.5", "cannot", -0.2));
    lab3('profits paid abroad: <span class="g">not tested</span>', ...LAMPP(4), tTr + 0.5, g6 + 0.5, "lampans plate nw t28", { w: 400, dx: 40, dy: -20 });
    const tQ = wx("gain.5", "quarters", -0.4);
    tl.to(NK, { slots: F("q_had"), duration: 1.6, ease: "none" }, tQ);
    lab3("<small>the test needed " + F("q_needed") + " quarters of matching records</small><b>it had " + F("q_had") + "</b>", SBOX[0] + 1.55, QT + 1.05, SBOX[2] + 0.55, tQ + 0.4, tTr - 0.4, "up plate nw t28", { w: 640, dx: -320, dy: -30 });
    tl.to(QS.gate, { on: 1, duration: 0.6 }, tTr - 0.4);
    const C75 = Object.keys(F("counts_2025")).find((k) => F("counts_2025")[k] === F("ch75_2025")).replace(/\D/g, "");
    label3d("studio", "customs group " + C75 + ": nickel", { x: GATEX.L, y: QT + 1.85, z: LANEZ + 0.95, dx: -190, dy: -22 }, tTr + 1.2, g6 - 0.2, { cls: "hsplate t28", w: 380 });
    lab3("customs count what crosses the border", GATEX.L, QT + 2.3, LANEZ, tTr + 1.4, g6 - 0.2, "nm plate nw t28", { w: 520, dx: -400, dy: -40 });
    tl.to(QS.gate, { on: 0, duration: 0.5 }, g6 - 0.2);

    // ── gain.6, in short: the battery containers lit on the deck, the rack of hats, the shut strongbox; on the mast the third and
    //    fourth lamps teal, the fifth dark. A slow circle, then a hold ──
    tl.to(QS, { bloomK: 0.36, duration: 0.6 }, g6 - 0.2); tl.to(QS, { bloomK: 0.7, duration: 0.6 }, cEnd + 2.6); tl.to(QS.shipL, { lights: 0.25, duration: 0.6 }, g6 - 0.2); tl.to(QS.shipL, { lights: 1, duration: 0.6 }, cEnd + 2.6);
    inShort("gain.6", cEnd + 0.4);
    camU(g6 - 0.6, 2.2, { tx: -6.5, ty: 1.8, tz: -1.5, dist: 25, az: 16, el: 20 }, "power2.inOut");      // (from the south-east: the mast in front of the
    camU(g6 + 1.8, 7.0, { tx: -6.5, ty: 1.8, tz: -1.7, az: 14, dist: 23, el: 18 }, "sine.inOut");                                     //  parked crane, the deck, the rack and the box;
                                                                                                           //  the circle a little closer)
    tl.to(NK, { slane: 0.4, duration: 1.0 }, g6);
  }
