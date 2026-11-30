  // ═════════════ 7 · cheaper? ═════════════
  // By the towers stand a fare gate, a fuel pump and a parking gate with its barrier; the fifth lamp takes the pointer. Two
  // trays: coins drop onto the first as a bead taps through the fare gate there and back; onto the second as a motorbike fills
  // at the pump and passes the parking barrier. The hundred trips as a block: 30 teal (no dearer by bus or train), 61 dark (no
  // bus or train in the model: counted as not cheaper). The 61 slide away; of the 39, 30 are lit, a lit bar of 77% beside them.
  // The parking gate: paid, coins drop; then free, the barrier stays up, no coin; lit trips go dark until 14 are left. Two rows
  // of lit bars, the model's daily costs and BPS's; the cheapest bands short; a frosted ring round the trays, rough. In short:
  // the block, 30 lit; the fifth lamp lights half teal inside its frosted ring. Then the motorbikes, cars and buses merge onto
  // the one road, and their brake lights come on down its length.
  {
    const c0 = BEG("cost"), t1 = at("cost.1"), t2 = at("cost.2"), t3 = at("cost.3"), t4 = at("cost.4"), t5 = at("cost.5");
    const t6 = at("cost.6"), t7 = at("cost.7"), t8 = at("cost.8"), cEnd = END("cost");
    chapKick("cost", t1 + 0.4);
    // ── the three things, north of the road by the towers: a fare gate, a fuel pump, a parking gate with its barrier ──
    const ZQ = -7.6, FGX = 28.2, PMX = 32.0, PGX = 35.4;
    const FG = addU({ kind: "bars", x: FGX, y: 0, z: ZQ, bars: [bx(-0.6, 0, 0, 0.1, 0.95, 0.5, "steelLit"), bx(0.5, 0, 0, 0.1, 0.95, 0.5, "steelLit"), bx(-0.5, 0.55, 0, 1.0, 0.05, 0.05, "rkSteel"),
      bx(-0.62, 0.95, 0, 0.14, 0.2, 0.52, "cyan")] }, c0, cEnd + 0.6);
    const PM = addU({ kind: "bars", x: PMX, y: 0, z: ZQ, bars: [bx(-0.35, 0, 0, 0.7, 1.4, 0.5, "slate"), bx(-0.25, 0.95, 0.26, 0.5, 0.28, 0.02, "rkAmber"), bx(0.35, 0.6, 0, 0.18, 0.06, 0.08, "dim"),
      bx(-0.45, 1.4, 0, 0.9, 0.12, 0.6, "steelLit")] }, c0, cEnd + 0.6);
    const PG = addU({ kind: "bars", x: PGX, y: 0, z: ZQ, bars: [bx(-0.25, 0, 0, 0.5, 0.95, 0.4, "slate"), bx(-0.18, 0.95, 0.21, 0.36, 0.14, 0.02, "rkSteel")] }, c0, cEnd + 0.6);
    const ARM = addU({ kind: "bars", x: PGX, y: 0, z: ZQ, bars: [bx(0.25, 0.72, 0, 2.2, 0.08, 0.08, "rkSteel")] }, c0, cEnd + 0.6);
    [FG, PM, PG, ARM].forEach((it, k) => vOn(it, c0 + 0.6 + k * 0.12, 0.5));
    lab3("fare gate", FGX, 0, ZQ - 0.6, t1, wx("cost.2", "fuel", -0.4), "nmx small", { w: 140, dy: 6 }); lab3("fuel pump", PMX, 0, ZQ - 0.6, t1 + 0.15, t3, "nmx small", { w: 140, dy: 6 });
    lab3("parking gate", PGX + 0.3, 0, ZQ - 0.6, t1 + 0.3, t3, "nmx small", { w: 160, dx: -170, dy: 6 });
    camU(c0 + 0.2, t1 - c0 + 0.4, { tx: GX + 0.5, ty: 3.0, tz: -2.0, dist: 17, az: 70, el: 9 }, "power2.inOut");
    lampPoint(4, c0 + 1.6, t1 + 1.0); lampName(4, c0 + 1.4, t1 + 1.4);
    camU(t1 + 0.6, t2 - t1 - 0.4, { tx: 33.0, ty: 0.8, tz: ZQ, dist: 14.5, az: -6, el: 16 }, "power2.inOut");                         // moving in
    // ── cost.2 · two trays: coins drop as a bead taps through the fare gate there and back; and as a motorbike fills at the pump and
    //    passes the parking barrier ──
    const tFare = wx("cost.2", "fares", -0.3), tFuel = wx("cost.2", "fuel", -0.4), tPark = wx("cost.2", "parking", -0.1);
    const TZ = ZQ - 1.6, TRA = 28.6, TRB = 34.0;
    const TRAYS = addU({ kind: "bars", x: 0, y: 0, z: 0, bars: [bx(TRA - 0.7, 0, TZ, 1.4, 0.05, 1.0, "slate"), bx(TRB - 0.7, 0, TZ, 1.4, 0.05, 1.0, "slate")] }, t2 - 0.3, cEnd + 0.6);
    vOn(TRAYS, t2 - 0.2);
    const CA = addU({ kind: "stack", x: TRA, z: TZ, n: 2, size: 0.42, blockH: 0.06, gap: 0.02, show: 0, style: "amber" }, t2 - 0.2, cEnd + 0.6);
    const CB = addU({ kind: "stack", x: TRB, z: TZ, n: 5, size: 0.42, blockH: 0.06, gap: 0.02, show: 0, style: "amber" }, t2 - 0.2, cEnd + 0.6);
    const BF = spot(FGX - 1.2, 0.32, ZQ + 0.05, t2, t3, { size: 1.8, color: 0xbff4ff, seed: 150 });
    tl.to(BF, { on: 1, duration: 0.2 }, tFare - 0.4); tl.to(BF, { x: FGX + 1.2, duration: 0.6, ease: "sine.inOut" }, tFare - 0.2);
    tl.to(BF, { x: FGX - 1.2, duration: 0.6, ease: "sine.inOut" }, tFare + 0.6); tl.to(BF, { on: 0, duration: 0.3 }, tFare + 1.3);
    tl.to(CA, { show: 1, duration: 0.35 }, tFare + 0.1); tl.to(CA, { show: 2, duration: 0.35 }, tFare + 0.9);
    const MB2 = veh("moto", "amber", PMX - 3.5, ZQ + 0.75, t2, t3 + 0.2, { s: 1.3 }); vSet(MB2, tFuel - 0.8);
    tl.to(MB2, { x: PMX + 0.1, duration: 0.7, ease: "power2.out" }, tFuel - 0.7);
    tl.to(CB, { show: 3, duration: 0.6, ease: "none" }, tFuel + 0.1);
    tl.to(ARM, { y: 0.9, duration: 0.4, ease: "power2.out" }, tPark - 0.1); tl.to(MB2, { x: PGX + 3.4, duration: 0.9, ease: "power1.in" }, tPark);
    tl.to(CB, { show: 5, duration: 0.45, ease: "none" }, tPark + 0.1); tl.to(ARM, { y: 0, duration: 0.4, ease: "power2.in" }, tPark + 1.0);
    lab3("a day’s fares", TRA, 0.5, TZ, tFare + 0.6, t3 + 0.1, "teal up plate nmx", { w: 180, dy: -6 });
    lab3("a day’s fuel and parking", TRB, 0.5, TZ, tPark + 0.4, t3 + 0.1, "amber up plate nmx", { w: 280, dy: -6 });
    camU(t2 - 0.2, tFuel - t2 + 0.2, { tx: 30.0, ty: 0.6, tz: ZQ - 0.6, dist: 9.5, az: -8, el: 20 }, "sine.inOut");
    camU(tFuel, t3 - tFuel - 0.2, { tx: 33.4, ty: 0.6, tz: ZQ - 0.6, dist: 10, az: 6, el: 20 }, "sine.inOut");
    credit(t2, t6 - 0.1, "The costs: the study’s model of a day’s fares by bus or train, and a day’s fuel and parking for a motorbike (" + nf(F("parking_rp")) + " rupiah a day to park at work)");
    // ── cost.3 · the hundred trips as a block: 30 teal (no dearer by bus or train); 61 dark (no bus or train in the model, counted
    //    as not cheaper); 9 dim slate (dearer) ──
    const NW5 = Math.round(F("w5_pct")), NNR = Math.round(F("w4_noroute")), NRT = HN - NNR, NW5R = Math.round(F("w5_free_parking"));
    const BKX = 21.0, BKZ = -8.4, BKD = 0.46, cell = (k) => [BKX + (k % 10) * BKD, BKZ - Math.floor(k / 10) * BKD];
    const BLK = addU({ kind: "bars", x: 0, y: 0, z: 0, bars: Array.from({ length: HN }, (_, k) => ({ x: cell(k)[0], z: cell(k)[1], w: 0.34, d: 0.34, h: 0.26,
      style: k < NW5 ? "cyan" : k < NRT ? "slate" : "dim", grow: 0 })) }, t3 - 0.3, cEnd + 0.6);
    const tAll = wx("cost.3", "all", -0.2), tBut = wx("cost.3", "But", -0.1), tNC = wx("cost.3", "not", -0.2);
    tl.to(BLK.bars, { grow: 1, duration: 0.3, ease: "back.out(1.4)", stagger: 0.008 }, tAll);
    tl.set(BLK.bars.slice(0, NW5), { h: 0.26 }, 0); tl.to(BLK.bars.slice(0, NW5), { h: 0.42, duration: 0.4, ease: "power2.out" }, tAll + 2.0);
    lab3("bus or train costs no more<b>" + NW5 + "%</b>", cell(4)[0], 0.5, cell(0)[1] + 0.3, tAll + 2.2, t4 + 0.2, "teal up plate", { w: 300, dy: -8 });
    lab3("no bus or train in the model<b>counted as not cheaper</b>", cell(95)[0], 0.3, cell(95)[1] - 0.3, tNC, t4 + 0.6, "up plate grey", { w: 300, dy: -8 });
    camU(t3 - 0.3, tBut - t3, { tx: cell(55)[0], ty: 0.2, tz: cell(45)[1], dist: 12, az: -4, el: 60 }, "power2.inOut");                // down on the block
    camU(tBut, t4 - tBut, { tx: cell(55)[0], az: 8, el: 40, dist: 12.5 }, "sine.inOut");                                                // then tilting
    // ── cost.4 · the 61 slide away; of the 39 left, 30 lit; a lit bar beside them: 77% ──
    const tWh = wx("cost.4", "Where", 0), t77 = wx("cost.4", "costs", 0);
    tl.to(BLK.bars.slice(NRT), { x: "+=7.5", duration: 1.1, ease: "power2.inOut", stagger: 0.004 }, tWh);
    tl.to(BLK.bars.slice(NRT), { grow: 0.35, duration: 0.6 }, tWh + 0.9); tl.to(BLK.bars.slice(NRT), { grow: 0, duration: 0.4 }, t6 - 0.4);
    const B77 = cols3({ vals: [F("w5_routable_pct")], x: BKX + 10 * BKD + 0.4, dx: 0, z: BKZ - 1.8 * BKD, w: 0.7, K: 0.03, style: "cyan" }, t4, cEnd + 0.6);
    B77.rise(0, t77, 0.9);
    lab3("where the model finds a bus or train<b>" + Math.round(F("w5_routable_pct")) + "%</b>", BKX + 10 * BKD + 0.4, F("w5_routable_pct") * 0.03 + 0.1, BKZ - 1.8 * BKD, t77 + 0.6, t5 + 1.0, "teal up plate", { w: 320, dy: -6 });
    camU(t4 - 0.1, t5 - t4, { tx: cell(14)[0] + 0.8, ty: 0.8, tz: cell(14)[1], dist: 9.5, az: -16, el: 28 }, "power2.inOut");
    // ── cost.5 · the parking gate: paid, the barrier lifts and coins drop; then free, the barrier stays up and no coin drops; in the
    //    block, lit trips go dark until 14 are left ──
    const tTurn = wx("cost.5", "turns", -0.2), tPays = wx("cost.5", "pays", -0.3), tFree = wx("cost.5", "free", -0.3), tFewer = wx("cost.5", "fewer", -0.2);
    camU(tTurn - 0.3, tFree - tTurn + 0.2, { tx: (PGX + cell(9)[0]) / 2 + 1, ty: 0.6, tz: ZQ - 0.6, dist: 13, az: -2, el: 22 }, "power2.inOut");
    const MB5 = veh("moto", "amber", PGX - 3.2, ZQ + 0.75, t5, t6, { s: 1.3 }), MB6 = veh("moto", "amber", PGX - 3.2, ZQ + 0.75, t5, t6, { s: 1.3 });
    vSet(MB5, tPays - 0.8); tl.to(MB5, { x: PGX - 0.6, duration: 0.6, ease: "power2.out" }, tPays - 0.7);
    tl.to(ARM, { y: 0.9, duration: 0.4 }, tPays); tl.to(MB5, { x: PGX + 3.4, duration: 0.8, ease: "power1.in" }, tPays + 0.3);
    const CP = addU({ kind: "stack", x: PGX + 0.4, z: ZQ - 1.1, n: 1, size: 0.42, blockH: 0.06, gap: 0.02, show: 0, style: "amber" }, t5, t6);
    tl.to(CP, { show: 1, duration: 0.35 }, tPays + 0.4); tl.to(ARM, { y: 0, duration: 0.4 }, tPays + 1.2);
    lab3(nf(F("parking_rp")) + " rupiah a day<em>in the model</em>", PGX + 0.4, 0.4, ZQ - 1.1, tPays + 0.6, tFree, "amber up plate nmx", { w: 230, dy: -6 });
    tl.to(ARM, { y: 0.9, duration: 0.4 }, tFree - 0.2);                                                       // free: it stays up, no coin
    vSet(MB6, tFree); tl.to(MB6, { x: PGX + 3.4, duration: 1.4, ease: "power1.inOut" }, tFree + 0.1);
    lab3("free parking", PGX + 0.4, 1.4, ZQ, tFree + 0.3, tFree + 0.7, "nmx up plate", { w: 170, dy: -6 });
    tl.to(B77.P.bars[0], { grow: 0, duration: 0.4 }, tFree);
    camU(tFree + 0.4, t6 - tFree - 0.4, { tx: cell(14)[0] + 1.4, ty: 0.4, tz: cell(14)[1] + 0.4, dist: 11, az: 8, el: 34 }, "power2.inOut");
    for (let k = NW5 - 1, q = 0; k >= NW5R; k--, q++) tl.set(BLK.bars[k], { style: "slate", h: 0.26 }, tFewer + q * 0.06);
    lab3("with free parking<b>about " + NW5R + "%</b>", cell(4)[0], 0.5, cell(0)[1] + 0.3, tFewer + 1.2, t6, "teal up plate", { w: 260, dy: -8 });
    // ── cost.6 · two rows of lit bars, the model's daily costs and BPS's; the cheapest bands far the shorter; a frosted ring closes
    //    round the trays: rough ──
    const CBN = F("t6_bands").map((b) => [bandId(b), bandSay(b)]);
    // (each band a pair side by side: the model's bar, white, then BPS's, blue; south of the rail line, read from the south)
    const KC = 0.07, CX6 = (i) => 22.4 + i * 2.5, CZm = 10.0, CZb = 10.0;
    const CMB = cols3({ vals: CBN.map(([b]) => F("t6m_" + b)), x: CX6(0) - 0.47, dx: 2.5, z: CZm, w: 0.8, K: KC, style: "rkSteel" }, t6 - 0.3, t7 + 0.4);
    const CBB = cols3({ vals: CBN.map(([b]) => F("t6b_" + b)), x: CX6(0) + 0.47, dx: 2.5, z: CZb, w: 0.8, K: KC, style: "rkBlue" }, t6 - 0.3, t7 + 0.4);
    const tSet6 = wx("cost.6", "set", -0.2), tCheap = wx("cost.6", "cheap", -0.4), tFail6 = wx("cost.6", "failed", -0.2);
    CBN.forEach((_, i) => { CMB.rise(i, tSet6 - 0.6 + i * 0.1, 0.7); CBB.rise(i, tSet6 - 0.3 + i * 0.1, 0.7); });
    const tB6 = wx("cost.6", "commutes.", 0);
    CBN.forEach(([b, s], i) => lab3(s, CX6(i), 0.05, CZm + 0.7, tSet6, tB6, "nmx small", { w: 190, dy: 6 }));
    tag(scene(tSet6 - 0.3, tB6 + 0.2, "cut"), "A day’s cost, rupiah, share of commutes", "<span class='krow'><i class='sw white'></i>the model</span><span class='krow'><i class='sw' style='background:#6AA8EC'></i>BPS’s survey</span>",
      LX, 112, tSet6, tB6, { cls: "plate key", w: 520 });
    const tHas = wx("cost.6", "has", -0.1);
    lab3("under " + nf(F("t6_lt_rp")) + " rupiah a day<b>" + Math.round(F("t6_model_lt10k")) + "% against " + Math.round(F("t6_bps_lt10k")) + "%</b>", (CX6(0) + CX6(1)) / 2, F("t6b_" + CBN[1][0]) * KC + 0.5, CZb,
      tHas, tB6 + 0.5, "up plate", { w: 300, dy: -6 });
    camU(t6 - 0.3, 2.0, { tx: CX6(2), ty: 1.2, tz: CZm, dist: 15.5, az: -4, el: 12 }, "power2.inOut");
    tl.to(CMB.P.bars.concat(CBB.P.bars), { grow: 0, duration: 0.4, ease: "power2.in" }, tB6 + 0.6);
    const FRT = model("zonering", { x: (TRA + TRB) / 2, y: 0.06, z: TZ, r: 3.6, color: 0xe6eef6, k: 0, on: 1, drop: 0 }, t6, cEnd + 0.6);
    const FRH = spot((TRA + TRB) / 2, 0.6, TZ, t6, cEnd + 0.6, { size: 9, color: 0xe6eef6, seed: 151 });
    camU(tB6 + 0.3, t7 - tB6 - 0.3, { tx: (TRA + TRB) / 2, ty: 0.6, tz: TZ, dist: 13, az: -4, el: 34 }, "power2.inOut");                           // to the trays
    tl.to(FRT, { k: 1, duration: 0.8, ease: "power2.inOut" }, tB6 + 0.6); tl.to(FRH, { on: 0.4, duration: 0.6 }, tB6 + 0.8);
    lab3("rough", (TRA + TRB) / 2, 0.3, TZ - 3.4, tB6 + 0.8, t7 - 0.2, "nmx up plate", { w: 110, dy: -4 });
    credit(t6, t7 - 0.2, "Daily cost of the commute: the model against " + D.credits.bps + ", Table 35 (the cheapest and dearest shares had to be within 5 points)");
    // ── cost.7 · In short: the block with its 30 lit and the 39 beside it; the fifth lamp lights half teal inside its frosted ring ──
    inShort("cost.7", t8 - 0.3);
    const tSome = wx("cost.7", "some", -0.2), tFail7 = wx("cost.7", "failed", -0.1);
    for (let k = NW5R; k < NW5; k++) tl.set(BLK.bars[k], { style: "cyan", h: 0.42 }, t7 - 0.3);
    camU(t7 - 0.3, 2.0, { tx: 21, ty: 2.0, tz: -6, dist: 24, az: 116, el: 8 }, "power2.inOut");                                       // (north of the towers)
    camU(t7 + 1.75, t8 - t7 - 2.1, { az: 112, dist: 23.5 }, "sine.inOut");
    lampLit(4, tSome); frostOn(4, tFail7);
    lab3("cost: <b>for some trips</b><em>by a model that failed its test</em>", GX + 0.3, GH + 0.6, GZ[4], tSome + 0.2, cEnd + 0.6, "teal up plate nmx", { w: 280, dy: -6 });
    lab3("<b>rough</b>", GX + 0.3, LC - 0.95, GZ[4], tFail7 + 0.6, cEnd + 0.4, "nmx plate", { w: 100, dy: 4 });
    lab3("<b>" + NW5 + "</b> of all trips", cell(4)[0], 0.5, cell(0)[1] + 0.3, t7 + 0.8, t8 - 0.3, "teal up plate nmx", { w: 200, dy: -8 });
    lab3("<b>" + Math.round(F("w5_routable_pct")) + "%</b> of the " + NRT + " with a bus or train", cell(15)[0], 0.3, cell(29)[1] - 0.2, t7 + 1.0, t8 - 0.3, "teal up plate nmx", { w: 300, dy: -6 });
    tag(scene(t7 + 0.4, t8 - 0.2, "cut"), "Not counted", "buying or servicing the motorbike; an ojek to the station", LX, 168, t7 + 1.2, t8 - 0.4, { cls: "plate", w: 600 });
    // ── cost.8 · the camera pulls back from the towers; motorbikes, cars and buses merge onto the one road; brake lights come on
    //    down its length ──
    const tShare8 = wx("cost.8", "share", -0.2), tJam = wx("cost.8", "jams?", -0.4);
    [FG, PM, PG, ARM, TRAYS, BLK].forEach((it) => tl.to(it.bars, { grow: 0, duration: 0.4, ease: "power2.in" }, t8 + 0.2));
    tl.to([CA, CB], { show: 0, duration: 0.3 }, t8 + 0.2); tl.to(FRT, { k: 0, duration: 0.3 }, t8 + 0.2); tl.to(FRH, { on: 0, duration: 0.3 }, t8 + 0.2);
    trafOn(t8 - 0.1); trafDrive(t8 - 0.1, cEnd - t8 + 0.15, 6.5, null, "power2.out");
    camU(t8 - 0.2, cEnd - t8 + 1.0, { tx: 18, ty: 0.6, tz: 0, dist: 30, az: -24, el: 22 }, "sine.inOut");
    const BRK = addU({ kind: "lights", n: 90, w: 36, d: 9.4, x: 21, y: 0.2, z: 0, size: 0.55, color: 0xffa64d, k: 0, t: 0, on: 0, seed: 77 }, t8, cEnd + 1.2);
    tl.to(BRK, { on: 0, duration: 0.6 }, cEnd + 0.4);
    tl.set(BRK, { on: 1 }, tShare8); tl.to(BRK, { k: 1, duration: 1.4, ease: "none" }, tJam);
  }
