  // ═════════════ 7 · cheaper? ═════════════
  // By the towers stand a fare gate, a fuel pump and a parking gate with its barrier; the fifth lamp takes the pointer. A coin
  // drops at each payment and goes: at the fare gate as a bead taps through, there and back; at the pump as a motorbike fills; at
  // the parking barrier as it passes (one coin at a time, nothing to count: the two days' medians are not like for like). The
  // hundred trips as a block: 27 teal (no dearer by bus or train), 39 dark (no bus or train within reach in the model:
  // counted as not cheaper). The 39 slide away; of the 61, 27 are lit, a lit bar of 44% inside a glass column of the 61. The
  // parking gate: paid, a coin drops; then free, the barrier stays up, no coin; the 39 come back and lit trips go dark until 11
  // of the hundred are left; lit again, then ojeks and an hour at twice the price: 8 left. Two rows of lit bars, the model's daily costs and BPS's; the cheap end's gap glowing; a frosted ring
  // round the three things, rough. In short: the fifth lamp lights half teal inside its frosted ring, "rough" under speed and
  // cost; the block with its 30 lit of all 100 and 77% of the 39. Then the motorbikes, cars and buses merge onto the one road,
  // and their brake lights come on down its length.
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
    const PROPS = [FG, PM, PG, ARM];
    PROPS.forEach((it, k) => vOn(it, c0 + 0.6 + k * 0.12, 0.5));
    lab3("fare gate", FGX, 0, ZQ - 0.6, t1, wx("cost.2", "fuel", -0.4), "nmx plate nw", { w: 140, dy: 8 }); lab3("fuel pump", PMX, 0, ZQ - 0.6, t1 + 0.15, t3, "nmx plate nw", { w: 140, dy: 8 });
    lab3("parking gate", PGX + 0.3, 0, ZQ - 0.6, t1 + 0.3, t3, "nmx plate nw", { w: 170, dx: -140, dy: 8 });
    camU(c0 + 0.2, t1 - c0 + 0.4, { tx: GX + 0.5, ty: 3.0, tz: -2.0, dist: 17, az: 70, el: 9 }, "power2.inOut");
    lampPoint(4, c0 + 1.6, t1 + 1.0); lampName(4, c0 + 1.4, t1 + 1.4);
    // (stage C, the panel's M13: the three things across the middle of the frame, about 300 px tall, their names whole)
    camU(t1 + 0.4, 2.1, { tx: 32.9, ty: 0.8, tz: ZQ, dist: 12.6, az: -4, el: 11 }, "power2.inOut");                         // moving in (settled before the line ends)
    // ── cost.2 · a coin drops at each payment and goes: the fare gate as a bead taps through, there and back; the pump as a motorbike
    //    fills; the parking barrier as it passes. (Stage C, the panel's A5: no stacks: the two days' medians are not like for like
    //    (the fare's covers only trips with a fare; the motorbike's has the model's parking in it), and the line says the comparison,
    //    not its result: so nothing can be counted. Coins are discs: the kit's coin) ──
    const tFare = wx("cost.2", "fares", -0.3), tFuel = wx("cost.2", "fuel", -0.4), tPark = wx("cost.2", "parking", -0.1);
    const coinDrop = (x, z, y0, y1, t) => { const it = addU({ kind: "flow", pts: [[x, y0, z], [x, (y0 + y1) / 2, z], [x, y1, z]], color: "amber", bead: "coin", n: 1, speed: 1.6, stopAt: 0.999, t: 0, on: 0 }, t - 0.1, t + 1.3);
      // (the flow puts its bead at (t x speed) mod 1 of the path: t stops just short of one lap, so the coin rests where it lands)
      tl.fromTo(it, { t: 0 }, { t: 0.62, duration: 0.6, ease: "power2.in", immediateRender: false }, t); tl.set(it, { on: 1 }, t); tl.set(it, { on: 0 }, t + 1.05);
      const G = spot(x, y1 + 0.05, z + 0.3, t, t + 1.3, { size: 2.6, color: 0xffd27a, seed: Math.round(x * 10) }); tl.to(G, { on: 0.9, duration: 0.08 }, t + 0.6); tl.to(G, { on: 0, duration: 0.4 }, t + 0.7);
      return it; };
    const BF = spot(FGX - 1.2, 0.32, ZQ + 0.05, t2, t3, { size: 1.8, color: 0xbff4ff, seed: 150 });
    tl.to(BF, { on: 1, duration: 0.2 }, tFare - 0.4); tl.to(BF, { x: FGX + 1.2, duration: 0.6, ease: "sine.inOut" }, tFare - 0.2);
    tl.to(BF, { x: FGX - 1.2, duration: 0.6, ease: "sine.inOut" }, tFare + 0.6); tl.to(BF, { on: 0, duration: 0.3 }, tFare + 1.3);
    coinDrop(FGX - 0.55, ZQ, 2.2, 1.17, tFare - 0.5); coinDrop(FGX - 0.55, ZQ, 2.2, 1.17, tFare + 0.3);
    const MB2 = veh("moto", "amber", PMX - 3.5, ZQ + 0.75, t2, t3 + 0.2, { s: 1.3 }); vSet(MB2, tFuel - 0.8);
    tl.to(MB2, { x: PMX + 0.1, duration: 0.7, ease: "power2.out" }, tFuel - 0.7);
    coinDrop(PMX, ZQ, 2.5, 1.54, tFuel - 0.5);
    tl.to(ARM, { y: 0.9, duration: 0.4, ease: "power2.out" }, tPark - 0.1); tl.to(MB2, { x: PGX + 3.4, duration: 0.9, ease: "power1.in" }, tPark);
    coinDrop(PGX, ZQ, 2.1, 1.11, tPark - 0.5); tl.to(ARM, { y: 0, duration: 0.4, ease: "power2.in" }, tPark + 1.0);
    // "and any ojek to the stop": an ojek pulls up by the gate, a coin drops for it
    const tOj2 = wx("cost.2", "ojek", -0.3), OJ2 = veh("ojek", "teal", FGX - 4.5, ZQ + 1.5, t2, t3 + 0.2, { s: 1.3 }); vSet(OJ2, tOj2 - 0.4);
    tl.to(OJ2, { x: FGX + 1.7, duration: 0.8, ease: "power2.out" }, tOj2 - 0.3); coinDrop(FGX + 1.7, ZQ + 1.5, 2.2, 0.85, tOj2 + 0.5);
    lab3("a day’s fares<em>and any ojek to the stop</em>", FGX, 1.5, ZQ, tFare + 0.6, t3 + 0.1, "teal up plate nmx nw", { w: 260, dy: -40 });
    lab3("a day’s fuel and parking", (PMX + PGX) / 2, 1.7, ZQ, tPark + 0.2, t3 + 0.1, "amber up plate nmx nw", { w: 300, dy: -40 });
    camU(t2 - 0.2, tFuel - t2 + 0.2, { tx: 32.2, ty: 0.9, tz: ZQ - 0.4, dist: 13, az: -6, el: 13 }, "sine.inOut");
    camU(tFuel, t3 - tFuel - 0.2, { tx: 33.0, ty: 0.9, tz: ZQ - 0.4, dist: 13, az: 4, el: 13 }, "sine.inOut");
    credit(t2, t6 - 0.1, "The costs: the study’s model of a day’s fares by bus or train with any ojek to the stop, and a day’s fuel and parking for a motorbike (" + nf(F("parking_rp")) + " rupiah a day to park at work)");
    // ── cost.3 · the hundred trips as a block: 30 teal (no dearer by bus or train); 61 dark (no bus or train within a 1.5 km walk in
    //    the model, counted as not cheaper); 9 dim slate (dearer). (Stage C: the lit rows stand at the block's far side, so their
    //    label sits above the block and the 61's below it, clear of the source strip) ──
    const NW5 = Math.round(F("w5_pct")), NNR = Math.round(F("w4_noroute")), NRT = HN - NNR, NW5R = Math.round(F("w5_free_parking"));
    const BKX = 21.0, BKZ = -8.4, BKD = 0.46, cell = (k) => [BKX + (k % 10) * BKD, BKZ - (9 - Math.floor(k / 10)) * BKD];
    const BLK = addU({ kind: "bars", x: 0, y: 0, z: 0, bars: Array.from({ length: HN }, (_, k) => ({ x: cell(k)[0], z: cell(k)[1], w: 0.34, d: 0.34, h: 0.26,
      style: k < NW5 ? "cyan" : k < NRT ? "slate" : "dim", grow: 0 })) }, t3 - 0.3, cEnd + 0.6);
    const tAll = wx("cost.3", "all", -0.2), tBut = wx("cost.3", "But", -0.1), tNC = wx("cost.3", "not", -0.2);
    tl.to(BLK.bars, { grow: 1, duration: 0.3, ease: "back.out(1.4)", stagger: 0.008 }, tAll);
    tl.set(BLK.bars.slice(0, NW5), { h: 0.26 }, 0); tl.to(BLK.bars.slice(0, NW5), { h: 0.42, duration: 0.4, ease: "power2.out" }, tAll + 2.0);
    // (the statistician's S8: "in the model" with the model's figure at its first showing)
    lab3("bus or train costs no more, in the model: <b>" + NW5 + "%</b>", cell(4.5)[0], 0.5, cell(0)[1] - 0.3, tAll + 2.2, t4 + 0.2, "teal up plate nmx nw", { w: 470, dy: -10 });
    // (every reviewer: the 61 with the condition of time.4, the 1.5 km walk)
    // (beside the block, at the height of its dark rows: below it, the subtitles would hide it)
    lab3(leader(30, -22, 0, 34) + "<b>" + NNR + "</b>: no bus or train within reach,<br>in the model · <b>counted as not cheaper</b>", cell(79)[0] + 0.25, 0.2, cell(79)[1], tNC, t4 + 0.6,
      "plate grey nmx nw tl", { w: 480, dx: 30, dy: -22 });
    camU(t3 - 0.3, tBut - t3, { tx: cell(55)[0], ty: 0.2, tz: cell(45)[1], dist: 12.5, az: -4, el: 56 }, "power2.inOut");                // down on the block
    camU(tBut, t4 - tBut, { tx: cell(55)[0], az: 6, el: 44, dist: 13 }, "sine.inOut");                                                  // then tilting
    // ── cost.4 · the 61 slide away; of the 39 left, 30 lit; a lit bar beside them, 77%, inside a glass column of all 39 ──
    const tWh = wx("cost.4", "Where", 0), t77 = wx("cost.4", "costs", 0);
    tl.to(BLK.bars.slice(NRT), { x: "+=7.5", duration: 1.1, ease: "power2.inOut", stagger: 0.004 }, tWh);
    tl.to(BLK.bars.slice(NRT), { grow: 0.35, duration: 0.6 }, tWh + 0.9);
    const K77 = 0.026, X77 = BKX + 10 * BKD + 0.5, Z77 = cell(15)[1];
    const B77 = cols3({ vals: [F("w5_routable_pct")], x: X77, dx: 0, z: Z77, w: 0.7, K: K77, style: "cyan" }, t4, cEnd + 0.6);
    const G77 = addU({ kind: "outline", x: X77, y: 0, z: Z77, w: 0.8, h: 100 * K77, d: 0.8, on: 0, color: 0x9fe9ff }, t4, cEnd + 0.6);
    B77.rise(0, t77, 0.9); tl.to(G77, { on: 0.9, duration: 0.5 }, t77 - 0.3);
    // (the statistician's S10: the bar inside a glass column of all 39, so the 77% has its whole beside it)
    lab3("of the <b>" + NRT + "</b> where the model finds a bus or train: <b>" + Math.round(F("w5_routable_pct")) + "%</b><em>glass: all " + NRT + "</em>", X77, 100 * K77 + 0.12, Z77, t77 + 0.6, t5 + 1.0,
      "teal up plate nmx nw", { w: 560, dy: -6 });
    camU(t4 - 0.1, t5 - t4, { tx: cell(14)[0] + 1.4, ty: 1.0, tz: cell(14)[1] + 0.2, dist: 11, az: -10, el: 24 }, "power2.inOut");
    // ── cost.5 · the parking gate: paid, the barrier lifts and a coin drops; then free, the barrier stays up and no coin drops; the 61
    //    come back and lit trips go dark until 14 of the hundred are left ──
    const tTurn = wx("cost.5", "turns", -0.2), tPays = wx("cost.5", "pays", -0.3), tFree = wx("cost.5", "free", -0.3), tFewer = wx("cost.5", "fewer", -0.2);
    camU(tTurn - 0.3, tFree - tTurn + 0.2, { tx: PGX, ty: 0.9, tz: ZQ - 0.4, dist: 10, az: -4, el: 16 }, "power2.inOut");
    const MB5 = veh("moto", "amber", PGX - 3.2, ZQ + 0.75, t5, t6, { s: 1.3 }), MB6 = veh("moto", "amber", PGX - 3.2, ZQ + 0.75, t5, t6, { s: 1.3 });
    vSet(MB5, tPays - 0.8); tl.to(MB5, { x: PGX - 0.6, duration: 0.6, ease: "power2.out" }, tPays - 0.7);
    tl.to(ARM, { y: 0.9, duration: 0.4 }, tPays); tl.to(MB5, { x: PGX + 10, duration: 1.2, ease: "power1.in" }, tPays + 0.3);
    coinDrop(PGX, ZQ, 2.1, 1.11, tPays - 0.2); tl.to(ARM, { y: 0, duration: 0.4 }, tPays + 1.2);
    lab3(nf(F("parking_rp")) + " rupiah a day<em>in the model</em>", PGX, 1.6, ZQ, tPays + 0.6, tFree, "amber up plate nmx nw", { w: 240, dy: -10 });
    tl.to(ARM, { y: 0.9, duration: 0.4 }, tFree - 0.2);                                                       // free: it stays up, no coin
    vSet(MB6, tFree); tl.to(MB6, { x: PGX + 3.4, duration: 1.4, ease: "power1.inOut" }, tFree + 0.1);
    lab3("free parking", PGX, 1.6, ZQ, tFree + 0.3, tFewer + 0.4, "nmx up plate nw", { w: 170, dy: -10 });
    tl.to(B77.P.bars[0], { grow: 0, duration: 0.4 }, tFree); tl.to(G77, { on: 0, duration: 0.4 }, tFree);
    // (the statistician's S9: the 61 back in view, so the 14 read as 14 of all 100 trips)
    tl.to(BLK.bars.slice(NRT), { x: "-=7.5", grow: 1, duration: 0.9, ease: "power2.inOut", stagger: 0.003 }, tFree + 0.2);
    camU(tFree + 1.4, 1.6, { tx: cell(45)[0] + 0.5, ty: 0.3, tz: cell(45)[1] + 0.5, dist: 12.5, az: -4, el: 50 }, "power2.inOut");
    camU(tFree + 3.1, t6 - tFree - 3.3, { az: 4, dist: 12.2 }, "sine.inOut");
    for (let k = NW5 - 1, q = 0; k >= NW5R; k--, q++) tl.set(BLK.bars[k], { style: "slate", h: 0.26 }, tFewer + q * 0.06);
    const tAlso = wx("cost.5", "also", -0.2), tTw = wx("cost.5", "twice", -0.3), tRide = wx("cost.5", "ride", -0.4), NWT = Math.round(F("w5_twice"));
    lab3("with free parking, in the model: <b>about " + NW5R + "%</b> of all trips", cell(4.5)[0], 0.5, cell(0)[1] - 0.3, tFewer + 1.2, tAlso - 0.1, "teal up plate nmx nw", { w: 520, dy: -10 });
    // then the other turn: the 27 lit again; an hour at twice the price, ojeks ride past one after another, and lit trips go dark to 8
    for (let k = NW5R; k < NW5; k++) tl.set(BLK.bars[k], { style: "cyan", h: 0.42 }, tAlso + (k - NW5R) * 0.03);
    [0, 1, 2].forEach((q) => { const v = veh("ojek", "teal", cell(9)[0] + 1.2, cell(20 + q * 20)[1] + 0.3, t5, t6, { s: 1.5 }); vOn(v, tRide + 0.1 + q * 0.4, 0.3); coinDrop(cell(9)[0] + 1.9, cell(20 + q * 20)[1] + 0.3, 1.8, 0.6, tRide + 0.2 + q * 0.4); });
    for (let k = NW5 - 1, q = 0; k >= NWT; k--, q++) tl.set(BLK.bars[k], { style: "slate", h: 0.26 }, tRide + q * 0.06);
    lab3("with an hour at twice the minimum wage, in the model: <b>about " + NWT + "%</b> of all trips", cell(4.5)[0], 0.5, cell(0)[1] - 0.3, tRide + 0.6, t6, "teal up plate nmx nw", { w: 700, dy: -10 });
    // ── cost.6 · two rows of lit bars, the model's daily costs and BPS's; the cheap end, under 10,000 rupiah a day, far the shorter in
    //    the model, its gap glowing; the other bands dimmed; a frosted ring closes round the three things: rough. (Stage C, the
    //    panel's M12: the model's bars in the frosted grey of "rough", the survey's in a calm slate, never blue; the block and the
    //    three things away while the bars stand, so nothing is left behind them; the bars east of the gantry, so the legend is clear) ──
    const CBN = F("t6_bands").map((b) => [bandId(b), bandSay(b)]);
    const KC = 0.07, CX6 = (i) => 24.4 + i * 2.5, CZm = 10.0, CZb = 10.0;
    const CMB = cols3({ vals: CBN.map(([b]) => F("t6m_" + b)), x: CX6(0) - 0.47, dx: 2.5, z: CZm, w: 0.8, K: KC, style: "rkSteel" }, t6 - 0.3, t7 + 0.4);
    const CBB = cols3({ vals: CBN.map(([b]) => F("t6b_" + b)), x: CX6(0) + 0.47, dx: 2.5, z: CZb, w: 0.8, K: KC, style: "slate" }, t6 - 0.3, t7 + 0.4);
    // the cheap end: the bands under the test's cheap mark (their keys say where they end), the model's and BPS's summed, as the record's
    const CHEAP = CBN.map(([b], i) => i).filter((i) => { const k = F("t6_bands")[i]; return k.startsWith("<") ? +k.slice(1) <= F("t6_lt_rp") : !k.endsWith("+") && +k.split("-")[1] < F("t6_lt_rp"); });
    const sumM = CHEAP.reduce((a, i) => a + F("t6m_" + CBN[i][0]), 0), sumB = CHEAP.reduce((a, i) => a + F("t6b_" + CBN[i][0]), 0);
    if (Math.abs(sumM - F("t6_model_lt10k")) > 0.02 || Math.abs(sumB - F("t6_bps_lt10k")) > 0.02) throw new Error("the cost test's cheap bands no longer add up to the record's");
    const tSet6 = wx("cost.6", "set", -0.2), tCheap = wx("cost.6", "cheap", -0.4), tFail6 = wx("cost.6", "failed", -0.2);
    CBN.forEach((_, i) => { CMB.rise(i, tSet6 - 0.6 + i * 0.1, 0.7); CBB.rise(i, tSet6 - 0.3 + i * 0.1, 0.7); });
    const GAP6 = addU({ kind: "bars", x: 0, y: 0, z: 0, bars: CHEAP.map((i) => ({ x: CX6(i) - 0.47, z: CZm, w: 0.82, d: 0.82, h: F("t6m_" + CBN[i][0]) * KC, style: "rkSteel", grow: 0,
      band: [F("t6m_" + CBN[i][0]) * KC, F("t6b_" + CBN[i][0]) * KC] })) }, t6 - 0.3, t7 + 0.4);
    const tB6 = wx("cost.6", "commutes.", 0), tHas = wx("cost.6", "has", -0.1);
    CBN.forEach(([b, s], i) => lab3(s, CX6(i), 0.05, CZm + 0.7, tSet6, tB6, "nmx small", { w: 190, dy: 6 }));
    tag(scene(tSet6 - 0.3, tB6 + 0.2, "cut"), "A day’s cost, rupiah, share of commutes", "<span class='krow'><i class='sw white'></i>the model</span><span class='krow'><i class='sw slate'></i>BPS’s survey</span>",
      LX, 112, tSet6, tB6, { cls: "plate key", w: 520 });
    CHEAP.forEach((i) => { tl.set(GAP6.bars[CHEAP.indexOf(i)], { grow: 1 }, tHas); tl.set(CMB.P.bars[i], { grow: 0 }, tHas); });
    CBN.forEach((_, i) => { if (!CHEAP.includes(i)) { tl.set(CMB.P.bars[i], { style: "dim" }, tHas + 0.1); tl.set(CBB.P.bars[i], { style: "dim" }, tHas + 0.1); } });
    lab3("under " + nf(F("t6_lt_rp")) + " rupiah a day: the model <b>" + Math.round(F("t6_model_lt10k")) + "%</b>, BPS <b>" + Math.round(F("t6_bps_lt10k")) + "%</b>",
      (CX6(CHEAP[0]) + CX6(CHEAP[CHEAP.length - 1])) / 2, Math.max(...CHEAP.map((i) => F("t6b_" + CBN[i][0]))) * KC + 0.45, CZb, tHas, tB6 + 0.5, "up plate nmx nw", { w: 520, dy: -6 });
    camU(t6 - 0.3, 2.0, { tx: CX6(2), ty: 1.2, tz: CZm, dist: 15.5, az: -2, el: 12 }, "power2.inOut");
    tl.to(BLK.bars, { grow: 0, duration: 0.4, ease: "power2.in" }, t6 - 0.3); PROPS.forEach((it) => tl.to(it.bars, { grow: 0, duration: 0.4 }, t6 - 0.3));
    tl.to(CMB.P.bars.concat(CBB.P.bars, GAP6.bars), { grow: 0, duration: 0.4, ease: "power2.in" }, tB6 + 0.6);
    PROPS.forEach((it, k) => vOn(it, tB6 + 0.3 + k * 0.08, 0.4));
    const FRT = model("zonering", { x: (FGX + PGX + 1.1) / 2, y: 0.06, z: ZQ, r: 4.6, color: 0xe6eef6, k: 0, on: 1, drop: 0 }, t6, cEnd + 0.6);
    const FRH = spot((FGX + PGX + 1.1) / 2, 0.6, ZQ, t6, cEnd + 0.6, { size: 9, color: 0xe6eef6, seed: 151 });
    camU(tB6 + 0.3, t7 - tB6 - 0.3, { tx: (FGX + PGX + 1.1) / 2, ty: 0.6, tz: ZQ, dist: 15, az: -4, el: 34 }, "power2.inOut");                           // to the three things
    tl.to(FRT, { k: 1, duration: 0.8, ease: "power2.inOut" }, tB6 + 0.6); tl.to(FRH, { on: 0.35, duration: 0.6 }, tB6 + 0.8);
    lab3("rough", (FGX + PGX + 1.1) / 2, 0.3, ZQ + 4.6, tB6 + 0.8, t7 - 0.2, "nmx up plate", { w: 110, dy: -4 });
    credit(t6, t7 - 0.2, "Daily cost of the commute: the model against " + D.credits.bps + ", Table 35 (the cheapest and dearest shares had to be within 5 points)");
    // ── cost.7 · In short: the fifth lamp lights half teal inside its frosted ring; "rough" under speed and cost; the block with its
    //    30 lit of all 100, and 77% of the 39. (Stage C, the panel's M5 and M14: both figures whole, one above the block and one
    //    below it, the 61 back in the picture; the three things gone, so the block and the lamps are the picture) ──
    inShort("cost.7", t8 - 0.3);
    const tSome = wx("cost.7", "some", -0.2), tFail7 = wx("cost.7", "failed", -0.1);
    for (let k = NWT; k < NW5; k++) tl.set(BLK.bars[k], { style: "cyan", h: 0.42 }, t7 - 0.3);
    tl.to(BLK.bars, { grow: 1, duration: 0.4, ease: "power2.out" }, t7 - 0.3);
    PROPS.forEach((it) => tl.to(it.bars, { grow: 0, duration: 0.4 }, t7 - 0.3)); tl.to(FRT, { k: 0, duration: 0.3 }, t7 - 0.3); tl.to(FRH, { on: 0, duration: 0.3 }, t7 - 0.3);
    // (from the east, face on to the lamps: the gantry across the top, the block in the lower right, room for a figure above and below it)
    camU(t7 - 0.3, 2.0, { tx: 21, ty: 1.2, tz: -6.4, dist: 22, az: 95, el: 16 }, "power2.inOut");
    camU(t7 + 1.75, t8 - t7 - 2.1, { az: 99, dist: 21.6 }, "sine.inOut");
    lampLit(4, tSome); frostOn(4, tFail7);
    lab3("cost: <b>for some trips</b><em>by a model that failed its test</em>", GX + 0.3, GH + 0.6, GZ[4], tSome + 0.2, cEnd + 0.6, "teal up plate nmx", { w: 280, dy: -6 });
    roughLab(3, t7 - 0.1, cEnd + 0.4); roughLab(4, tFail7 + 0.6, cEnd + 0.4);
    lab3("<b>" + NW5 + "</b> of all 100 trips", cell(4.5)[0], 0.45, cell(4.5)[1], t7 + 0.8, t8 - 0.3, "teal up plate nmx nw", { w: 240, dy: -40 });
    lab3("<b>" + Math.round(F("w5_routable_pct")) + "%</b> of the " + NRT + " where the model finds a bus or train", cell(94.5)[0], 0.05, cell(94.5)[1], t7 + 1.0, t8 - 0.3, "teal plate nmx nw",
      { w: 540, dx: -190, dy: 92 });
    tag(scene(t7 + 0.4, t8 - 0.2, "cut"), "Not counted", "buying or servicing the motorbike; parking at the station", LX, 650, t7 + 1.2, t8 - 0.4, { cls: "plate", w: 600 });
    // ── cost.8 · the camera rises clear of the towers and pulls back; motorbikes, cars and buses merge onto the one road; brake lights
    //    come on down its length (stage C, the panel's M11: it began behind a tower) ──
    const tShare8 = wx("cost.8", "share", -0.2), tJam = wx("cost.8", "jams?", -0.4);
    [BLK].forEach((it) => tl.to(it.bars, { grow: 0, duration: 0.4, ease: "power2.in" }, t8 + 0.2));
    trafOn(t8 - 0.1); trafDrive(t8 - 0.1, cEnd - t8 + 0.15, 6.5, null, "power2.out");
    camU(t8 - 0.2, 1.4, { el: 46, dist: 30, ty: 1.5 }, "power2.inOut");
    camU(t8 + 1.2, cEnd - t8 - 0.2, { tx: 18, ty: 0.6, tz: 0, dist: 30, az: -24, el: 22 }, "sine.inOut");
    const BRK = addU({ kind: "lights", n: 90, w: 36, d: 9.4, x: 21, y: 0.2, z: 0, size: 0.55, color: 0xffa64d, k: 0, t: 0, on: 0, seed: 77 }, t8, cEnd + 1.2);
    tl.to(BRK, { on: 0, duration: 0.6 }, cEnd + 0.4);
    tl.set(BRK, { on: 1 }, tShare8); tl.to(BRK, { k: 1, duration: 1.4, ease: "none" }, tJam);
  }
