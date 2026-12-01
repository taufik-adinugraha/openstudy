  // ═════════════ 4 · the share of trips ═════════════
  // The staircase of light (ten yearly steps from Jakarta's 2019 share to the master plan's 60% at the end of 2029, to scale) is
  // the chapter's object. The second lamp takes the neutral pointer; the camera looks up the stairs. The master plan's plaque at
  // their foot; on a platform at the top a hundred bays fill, 60 with teal. Jakarta's transport agency's plaque; a lit bar for
  // each year beside the steps, 2019 to 2025. A light walks up the steps to 2025, where equal steps stand at 44.7%; a glass
  // column drops beside the 2025 bar and the gap between their tops glows. The agency's own 2025 target: a thin line just under
  // the bar's top, which turns teal, "met". The 2025 bar opens into Jakarta's hundred trips: 24 light; the twelve kinds pass in a
  // row; of the 24, the 12 trains and TransJakarta pulse teal, 10 ojek, ride-hailing cars and taxis pale, 2 others dim. In
  // short: the staircase, the bars, the glass column; the second lamp lights amber; a teal flag on the 2025 bar. Then one house,
  // a stop far down the street, a dotted walk that stops short; the third lamp's pointer.
  {
    const c0 = BEG("share"), t1 = at("share.1"), t2 = at("share.2"), t3 = at("share.3"), t4 = at("share.4"), t5 = at("share.5");
    const t6 = at("share.6"), t7 = at("share.7"), t8 = at("share.8"), t9 = at("share.9"), cEnd = END("share");
    chapKick("share", t1 + 0.4);
    // ── the lead: the camera turns from the stairs to the gantry; the second lamp takes the pointer ──
    camU(c0 + 0.1, 2.0, { tx: GX + 0.5, ty: 3.2, tz: 1.0, dist: 17, az: 66, el: 8 }, "power2.inOut");
    lampPoint(1, c0 + 1.7, t1 + 0.6);
    lampName(1, c0 + 1.5, t1 + 0.7);
    // ── share.1 · the staircase along the road; the camera looks up the stairs from the bottom ──
    const tNo = wx("share.1", "No.", 0);
    camU(t1 + 0.4, t2 - t1 - 0.2, { tx: SX0 + 6, ty: 2.4, tz: SZ, dist: 16, az: -42, el: 7 }, "power2.inOut");
    // ── share.2 · the master plan's plaque at the foot; on a platform at the top a hundred bays fill, 60 with teal ──
    const tPlan = wx("share.2", "master", -0.2), t2029 = wx("share.2", "2029,", -0.2), t60 = wx("share.2", "carry", 0);
    board(["GREATER JAKARTA TRANSPORT MASTER PLAN, " + F("plan_year")], { x: SX0 - 0.6, y: 0.32, z: SZ + 1.9, w: 4.4, h: 0.5, rot: -10, tilt: 20, bg: "#0E1A24", fg: "#9FE9FF", drop: 1.0 }, tPlan, t3 + 0.2);
    // the region's hundred trips at the end of 2029: a hundred bays on the floor before the top of the stairs, 60 of them teal
    const PCX = SX0 + 10.6 * SDX, PCZ = SZ + 4.0, PY = STEPS[10] * KS;
    const BAYS = addU({ kind: "waffle", n: 100, cols: 10, x: PCX, z: PCZ, size: 0.27, gap: 0.07, show: 0, style: "dim", paint: [{ from: 0, to: F("target_pct"), style: "cyan", k: 0 }] }, c0, t3 + 0.6);
    tl.to(BAYS, { show: 100, duration: 1.0, ease: "none" }, t2029 - 0.2);
    tl.to(BAYS.paint[0], { k: 1, duration: 1.4, ease: "none" }, t60 - 0.2);
    tl.to(BAYS, { show: 0, duration: 0.5, ease: "none" }, t3 + 0.05);
    lab3("<b>" + F("target_pct") + "%</b> of the region’s trips<em>by public transport, end of " + F("target_year") + "</em>", PCX, 0.5, PCZ - 2.0, t60 + 0.6, t3 + 0.2, "teal up plate", { w: 320, dy: -6 });
    const STG2 = spot(STAIRTOP[0], STAIRTOP[1] + 0.25, STAIRTOP[2], t2 - 0.5, t3 + 0.3, { size: 6, color: 0xbff4ff, seed: 63 }); tl.to(STG2, { on: 0.9, duration: 0.6 }, t2029);
    camU(tPlan - 0.4, t2029 - tPlan + 0.4, { tx: 28, ty: 1.0, tz: 11, dist: 20, az: -26, el: 8 }, "sine.inOut");                  // the plaque at the foot, the stairs climbing
    camU(t2029 + 0.1, t3 - t2029 - 0.3, { tx: 36, ty: 1.5, tz: 13, dist: 20, az: -60, el: 14 }, "power2.inOut");                // the top, and the bays before it
    credit(tPlan, t3 - 0.2, "Target: Greater Jakarta transport master plan (RITJ, Perpres 55/" + F("plan_year") + "), via BPTJ and the transport ministry");
    // ── share.3 · the agency's plaque; a lit bar for each year beside the steps, 2019 to 2025 (the same scale as the steps) ──
    const YRS = [2019, 2020, 2021, 2022, 2023, 2024, 2025], BZ = SZ + 2.3, BXc = (i) => SX0 + i * SDX + SDX / 2;
    const SH = YRS.map((y) => F("share_y" + y));
    const tAg = wx("share.3", "agency", -0.3), tEach = wx("share.3", "each", -0.2), t25 = wx("share.3", "2025,", 0);
    // (stage C, the Indonesian reader's S3: the name people know, Dishub, on the plaque; the plaque under the bars, inside the frame)
    const PLQ = board(["JAKARTA’S TRANSPORT AGENCY (DISHUB) · TRIPS INSIDE JAKARTA"], { x: SX0 + 4.3, y: 0.32, z: BZ + 1.6, w: 6.8, h: 0.5, rot: 0, tilt: 22, bg: "#0E1A24", fg: "#9FE9FF", drop: 1.0 }, tAg, t6 + 0.2);
    tl.to(PLQ, { on: 0, duration: 0.4 }, at("share.5", -0.3));                     // (stage C: off before the camera pulls back, clear of the strip)
    const YB = cols3({ vals: SH, x: BXc(0), dx: SDX, z: BZ, w: 0.62, K: KS, style: "cyan" }, c0, cEnd + 0.6);
    const tStand0 = wx("share.4", "stand", -0.2);
    YRS.forEach((y, i) => { const t = tEach + i * ((t25 - tEach) / 6); YB.rise(i, t, 0.6);
      lab3("<small>" + y + "</small>" + p1(SH[i]) + "%", BXc(i), SH[i] * KS + 0.12, BZ, t + 0.3, i >= 5 ? tStand0 + 0.5 : t6 + 0.3, "nmx teal up", { w: 110, dy: -4 }); });
    camU(t3 - 0.2, 1.6, { tx: BXc(1.6), ty: 1.2, tz: BZ, dist: 13.5, az: -8, el: 10 }, "power2.inOut");
    // (stage C, the panel's M6: the travel stops a bar earlier, so the plaque and the 2019 bar stay inside the frame)
    camU(t3 + 1.5, t4 - t3 - 1.4, { tx: BXc(3.9), ty: 1.6, tz: BZ - 0.4, dist: 14.5, az: 4, el: 10 }, "sine.inOut");                  // along the bars
    credit(t3 + 0.4, t5 - 0.1, "Share of trips inside Jakarta: Dinas Perhubungan DKI Jakarta (performance report 2025; its 2019 figure from its Busworld 2026 slides)");
    // ── share.4 · a light walks up the steps from 2019, the same rise each year; at 2025 it stands at 44.7%; a glass column drops
    //    from that step to the floor beside the 2025 bar, and the gap between their tops glows ──
    const tEq = wx("share.4", "equal", -0.2), tStand = wx("share.4", "stand", -0.2), tBy = wx("share.4", "by", 0);
    camU(t4 - 0.2, 1.4, { tx: BXc(3.5), ty: 2.0, tz: SZ + 1.2, dist: 19, az: 0, el: 6 }, "power2.inOut");                          // side-on
    // (a small block of light, not a spot: the kit's lights keep the height they are made with, a block's height moves)
    const WALK = block3(BXc(0), STEPS[0] * KS, SZ + 0.7, 0.28, 0.28, 0.28, "rkSteel", t4, t8, { laser: true });
    tl.to(WALK.bars[0], { grow: 1, zap: 0.8, duration: 0.3 }, tEq - 0.2);
    for (let i = 1; i <= 6; i++) { const t = tEq + (i - 1) * ((tStand - tEq) / 6);
      tl.to(WALK, { x: BXc(i), duration: 0.3, ease: "sine.inOut" }, t); tl.to(WALK, { y: STEPS[i] * KS, duration: 0.3, ease: "power2.out" }, t); }
    tl.to(WALK.bars[0], { grow: 0, duration: 0.3 }, t8 - 0.4);
    const P25 = F("share_path"), L25 = F("share_latest");
    lab3("2025 on equal steps<b>" + p1(P25) + "%</b>", BXc(6), P25 * KS + 0.3, SZ, tStand + 0.2, t5 + 0.2, "teal up plate", { w: 250, dy: -10 });
    // (stage C, the panel's M6: the 2025 bar's own label leaves the glass column for its left side, on a plate)
    const tOwn0 = wx("share.5", "own", -0.2);
    lab3("<small>2025</small>" + p1(L25) + "%", BXc(6) - 0.32, L25 * KS * 0.55, BZ, tStand + 0.5, tOwn0 + 1.3, "nmx teal plate nw", { w: 120, dx: -136, dy: -26 });
    const GC = addU({ kind: "outline", x: BXc(6) + 0.66, y: 0, z: BZ, w: 0.6, h: P25 * KS, d: 0.6, on: 0, color: 0x9fe9ff }, t4, cEnd + 0.6);
    tl.fromTo(GC, { y: 2.2, on: 0 }, { y: 0, on: 0.95, duration: 0.8, ease: "power2.out", immediateRender: false }, tStand + 0.4);
    const GAP = addU({ kind: "bars", x: BXc(6), y: 0, z: BZ, bars: [{ x: 0, z: 0, w: 0.64, d: 0.64, h: L25 * KS, style: "cyan", grow: 0, band: [L25 * KS, P25 * KS] }] }, t4, cEnd + 0.6);
    tl.to(GAP.bars[0], { grow: 1, duration: 0.9, ease: "power2.out" }, tBy - 0.1);
    lab3("the gap<b>" + Math.round(P25 - L25) + " points</b>", BXc(6) + 1.0, (P25 + L25) / 2 * KS, BZ, tBy + 0.5, t5 - 0.1, "teal plate", { w: 170, dx: 30, dy: -24 });
    // ── share.5 · on "the region's target" the platform's label lights; on "the agency's own target" a thin line crosses the 2025
    //    bar just under its top, the bar's top above it, and the line turns teal: met ──
    const tReg = wx("share.5", "region's", -0.2), tOwn = wx("share.5", "own", -0.2), tMet = wx("share.5", "met", -0.1);
    camU(t5 - 0.2, tOwn - t5 - 0.1, { tx: SX0 + 7, ty: 3.0, tz: SZ + 0.6, dist: 22, az: -12, el: 8 }, "sine.inOut");
    lab3("<b>" + F("target_pct") + "%</b> the region’s target", PCX, PY + 0.3, SZ - 1.6, tReg, tOwn + 0.4, "teal up plate", { w: 260, dy: -6 });
    // (stage C, the panel's A14: pulled back, so the 2025 bar, its glass column and the target line fill at most half the frame)
    camU(tOwn - 0.3, 1.5, { tx: BXc(6) + 0.2, ty: L25 * KS * 0.9, tz: BZ, dist: 14.5, az: -8, el: 13 }, "power2.inOut");
    camU(tOwn + 1.3, t6 - tOwn - 1.3, { dist: 14.0, az: -6 }, "sine.inOut");                 // in on the bar's top
    const AT = F("agency_target_2025"), AR = F("agency_real_2025");
    const TL = addU({ kind: "bars", x: 0, y: 0, z: 0, bars: [bx(BXc(6) - 0.48, AT * KS - 0.012, BZ, 0.96, 0.024, 0.78, "rkSteel")] }, t5, cEnd + 0.6);
    tl.to(TL.bars, { grow: 1, duration: 0.5, ease: "power2.out" }, tOwn + 1.1);
    tl.set(TL.bars[0], { style: "cyan" }, tMet);
    // (the panel's M6 and the editor's S10: the target's card to the right of the glass column, tied to the line by a leader)
    lab3(leader(150, -30, 0, 22) + "the agency’s 2025 target: <b>" + AT.toFixed(2) + "%</b>", BXc(6) + 0.48, AT * KS, BZ, tOwn + 1.3, t6 + 0.2, "nmx plate nw tl", { w: 330, dx: 150, dy: -30 });
    lab3("2025<b>" + AR.toFixed(2) + "%</b>", BXc(6) - 0.32, AR * KS * 0.55, BZ, tOwn + 1.4, t6 + 0.2, "teal plate nw", { w: 130, dx: -146, dy: -40 });
    lab3("<b>met</b>", BXc(6) + 0.48, AT * KS, BZ, tMet + 0.1, t6 + 0.2, "teal plate", { w: 90, dx: 150, dy: 24 });
    credit(t5, t6 - 0.2, "The agency’s own 2025 target: Dinas Perhubungan DKI Jakarta, LKIP 2025, Table 3.3");
    // ── share.6 · the 2025 bar opens into Jakarta's hundred trips: 24 of the hundred light; the twelve kinds pass in a row ──
    const tTw = wx("share.6", "Twelve", -0.1), tOnl = wx("share.6", "online", -0.1), tRide = wx("share.6", "ride-hailing", -0.1), tTaxi = wx("share.6", "taxis.", -0.1);
    const NS = F("hund_sched"), NA = F("hund_app"), NO = F("hund_other"), NLIT = NS + NA + NO;
    if (NLIT !== Math.round(L25)) throw new Error("the hundred's lit trips no longer match the share");
    const HX0 = SX0 + 8.6, HZ0b = BZ + 1.9, HD = 0.42;
    const HUNJ = addU({ kind: "bars", x: 0, y: 0, z: 0, bars: Array.from({ length: 100 }, (_, k) => { const r = Math.floor(k / 10), c = k % 10;
      return { x: HX0 + c * HD, z: HZ0b + r * HD, w: 0.3, d: 0.3, h: 0.22, style: "dim", grow: 0 }; }) }, t6 - 0.3, cEnd + 0.6);
    tl.to(HUNJ.bars, { grow: 1, duration: 0.3, ease: "back.out(1.5)", stagger: 0.008 }, t6 + 0.2);
    // (the lit 24: in the hundred's first rows; the groups set in share.7)
    for (let k = 0; k < NLIT; k++) tl.set(HUNJ.bars[k], { style: "cyan" }, t6 + 0.5 + k * 0.03);
    tag(scene(t6 + 0.2, t7 + 0.2, "cut"), "Jakarta’s trips, 2025", "of every hundred, <b>" + NLIT + "</b> by public transport<em>as the agency counts them</em>", LX, 112, t6 + 0.6, t7, { cls: "plate", w: 470 });
    camU(t6 - 0.2, tTw - t6 + 0.2, { tx: HX0 + 1.0, ty: 0.6, tz: HZ0b + 2.2, dist: 13, az: -28, el: 40 }, "power2.inOut");
    // the twelve kinds: small models in a row, driving in from the east to stand along the hundred's south side
    const RZ = HZ0b + 10 * HD + 1.3, RX = (j) => SX0 + 4.2 + j * 1.05;
    // (stage C, the motion designer's S14: one meaning for blue, none: the ojek, taxis and ride-hailing cars in a pale teal)
    const KINDS = [["transjakarta", "bus", "cyan"], ["krl", "train", "cyan"], ["mrt", "train", "cyan"], ["lrt_jakarta", "train", "cyan"], ["lrt_jabodebek", "train", "cyan"],
      ["railink", "train", "cyan"], ["bus_angkot", "bus", "slate"], ["ojek_online", "ojek", "carCyan"], ["taxi_bajaj", "car", "carCyan"], ["ask", "car", "carCyan"],
      ["kapal", "boat", "slate"], ["bus_sekolah", "bus", "slate"]];
    const MOD = KINDS.map(([k, kind, sty], j) => { const tIn = tTw + j * 0.14;
      const bars = kind === "train" ? [bx(-0.42, 0.06, 0, 0.84, 0.3, 0.3, sty), bx(-0.38, 0.22, 0, 0.76, 0.07, 0.31, "dim")]
        : kind === "boat" ? [bx(-0.4, 0, 0, 0.8, 0.14, 0.34, sty), bx(-0.18, 0.14, 0, 0.36, 0.16, 0.24, "steelLit")] : VEH[kind](sty, kind === "bus" ? 0.8 : 1.0);
      if (k === "ojek_online" || k === "ask") bars.push(bx(-0.04, kind === "car" ? 0.5 : 0.42, 0, 0.08, 0.12, 0.08, "rkSteel"));           // the app's pin
      const it = addU({ kind: "bars", x: RX(j) + 9, y: 0, z: RZ, rot: 180, bars }, tIn - 0.1, cEnd + 0.6);
      vOn(it, tIn); tl.to(it, { x: RX(j), duration: 1.0, ease: "power2.out" }, tIn); return it; });
    camU(tTw + 0.1, t7 - tTw - 0.2, { tx: RX(5.5), ty: 0.5, tz: RZ - 1.2, dist: 16.5, az: -6, el: 30 }, "sine.inOut");
    lab3("<b>" + F("n_kinds") + " kinds</b> counted", RX(2.5), 0.7, RZ, tTw + 0.4, t7 + 0.2, "nmx up plate", { w: 200, dy: -40 });
    // (the motion designer's S9: names at the standard size; the Indonesian reader's S9: the bajaj glossed)
    [[7, "online ojek", tOnl, -6], [9, "ride-hailing car", tRide, -6], [8, "taxi, bajaj<em>bajaj: a three-wheeled taxi</em>", tTaxi, -62]].forEach(([j, n, t, dy]) =>
      lab3(n, RX(j), 0.6, RZ, t + 0.2, t7 + 0.2, "nmx up plate nw", { w: j === 8 ? 290 : Math.round(n.length * 11 + 40), dy }));
    // ── share.7 · of the 24 lit: the 12 trains and TransJakarta pulse teal; 10 ojek, ride-hailing cars and taxis glow paler; 2 other
    //    buses and boats stay dim; the camera looks down on the hundred ──
    const tTr = wx("share.7", "Trains", 0), tTJ7 = wx("share.7", "TransJakarta", 0);
    for (let k = NS; k < NS + NA; k++) tl.set(HUNJ.bars[k], { style: "rkSteel" }, tTr + 0.3);
    for (let k = NS + NA; k < NLIT; k++) tl.set(HUNJ.bars[k], { style: "slate" }, tTr + 0.3);
    tl.to(HUNJ.bars.slice(0, NS), { h: 0.42, duration: 0.35, ease: "power2.out", yoyo: true, repeat: 3 }, tTJ7);
    camU(t7 - 0.1, t8 - t7 - 0.1, { tx: HX0 + 1.9, ty: 0.2, tz: HZ0b + 1.9, dist: 11.5, az: -10, el: 62 }, "sine.inOut");
    lab3("trains and TransJakarta<b>" + p1(F("sched_share") * 100) + "%</b><em>of trips inside Jakarta</em>", HX0 + 1.0, 0.5, HZ0b, tTJ7 + 0.3, t8 - 0.1, "teal up plate", { w: 300, dx: -320, dy: -10 });
    // (the motion designer's S9: beside the grid, each tied to its group by a leader, at the standard size)
    lab3(leader(250, -40, 0, 20) + "ojek, ride-hailing cars, taxis <b>" + NA + "</b>", HX0 + 9 * HD, 0.25, HZ0b + 1 * HD, tTr + 0.8, t8 - 0.1, "nmx plate nw tl", { w: 360, dx: 250, dy: -40 });
    lab3(leader(140, 30, 0, 20) + "other buses, boats <b>" + NO + "</b>", HX0 + 3 * HD, 0.25, HZ0b + 2 * HD, tTr + 1.2, t8 - 0.1, "nmx plate nw tl", { w: 260, dx: 140, dy: 30 });
    credit(t6 + 0.2, t8 - 0.2, "Trips a day inside Jakarta by twelve kinds of transport: Dinas Perhubungan DKI Jakarta, LKIP 2025");
    // ── share.8 · In short: the staircase, the yearly bars and the glass column at 2025; the second lamp lights amber; a teal flag
    //    on the 2025 bar: its own target met ──
    inShort("share.8", t9 - 0.2);
    const tNo8 = wx("share.8", "no.", -0.1);
    MOD.forEach((it) => vOff(it, t8 - 0.3, 0.3)); tl.to(HUNJ.bars, { grow: 0, duration: 0.3, ease: "power2.in" }, t8 - 0.3);
    camU(t8 - 0.3, 2.0, { tx: 25, ty: 2.2, tz: 8, dist: 26, az: 44, el: 7 }, "power2.inOut");
    camU(t8 + 1.75, t9 - t8 - 2.0, { az: 40, dist: 25.5 }, "sine.inOut");
    lampLit(1, tNo8);
    lab3("share of trips: <b>no</b><em>behind the path to " + F("target_pct") + "%</em>", GX + 0.3, GH + 0.6, GZ[1], tNo8 + 0.2, t9 + 0.3, "amber up plate nmx", { w: 250, dy: -6 });
    lab3("own 2025 target: <b>met</b>", BXc(6), L25 * KS + 0.15, BZ, t8 + 1.0, t9 - 0.1, "teal up plate nmx", { w: 230, dx: 10, dy: -6 });
    // (stage C, the statistician's S4: the In short's bars carry the figures the voice says)
    lab3("2025: <b>" + p1(L25) + "%</b><em>inside Jakarta</em>", BXc(6), L25 * KS * 0.55, BZ, t8 + 1.2, t9 - 0.1, "teal plate nmx nw", { w: 190, dx: -210, dy: -20 });
    lab3("equal steps: <b>" + p1(P25) + "%</b>", BXc(6) + 0.66, P25 * KS + 0.1, BZ, t8 + 1.4, t9 - 0.1, "up plate nmx nw", { w: 230, dx: 10, dy: -6 });
    // ── share.9 · one house, and a bus stop far down the street; a dotted walk draws from the door and stops short; the third lamp
    //    takes the pointer as the camera rises along the dotted line ──
    // (stage C, the panel's M7: the stop was half out of the frame and the walk not seen. Now a view along the lane: the house at the
    //  left third, the stop at the right third, the dotted walk from the door stopping short, the label over the gap)
    const H9 = HOUSES[4 * HCOLS + 6], LZ = laneZ(4), SX9 = -13.0, tFar = wx("share.9", "far.", -0.2), tThird = wx("share.9", "third", -0.2);
    const STOP = addU({ kind: "bars", x: SX9, y: 0, z: LZ + 0.55, bars: [bx(-0.04, 0, 0.3, 0.08, 1.2, 0.08, "steelLit"), bx(-0.5, 1.12, 0, 1.0, 0.07, 0.7, "slate"),
      bx(-0.45, 0, -0.3, 0.9, 0.06, 0.06, "steelLit"), bx(-0.22, 1.25, 0.32, 0.44, 0.22, 0.04, "cyan")] }, t9 - 0.6, cEnd + 0.8);
    vOn(STOP, t9 - 0.4, 0.4);
    const STG9 = spot(SX9, 1.4, LZ + 0.9, t9 - 0.4, cEnd + 0.8, { size: 3.2, color: 0x7fe9ff, seed: 93 }); tl.to(STG9, { on: 0.8, duration: 0.5 }, t9 - 0.2);
    const ND = 18, DX0 = H9.door[0] + 0.3, DX1 = DX0 + (SX9 - DX0) * 0.55;
    const DOTS = addU({ kind: "bars", x: 0, y: 0, z: 0, bars: Array.from({ length: ND }, (_, k) => bx(DX0 + (DX1 - DX0) * k / (ND - 1), 0.01, LZ, 0.14, 0.03, 0.14, "rkSteel")) }, t9 - 0.3, cEnd + 0.8);
    tl.to(DOTS.bars, { grow: 1, duration: 0.2, stagger: (tFar - t9 + 0.4) / ND }, t9 + 0.2);
    const DOOR9 = spot(H9.win[0], H9.win[1], H9.win[2] + 0.05, t9 - 0.3, cEnd + 0.8, { size: 1.4, color: 0xffd9a0, seed: 94 }); tl.to(DOOR9, { on: 1, duration: 0.4 }, t9);
    const MX9 = (DX0 + SX9) / 2;
    VROWS.forEach((it) => { tl.to(it, { lit: 0.25, duration: 0.5 }, t9 - 0.5); tl.to(it, { lit: 1, duration: 0.5 }, cEnd + 0.6); });   // (one house lit: the rest dim)
    camU(t9 - 0.6, tFar - t9 + 0.6, { tx: MX9, ty: 0.7, tz: LZ, dist: 14, az: 0, el: 14 }, "power2.inOut");
    camU(tFar, tThird - tFar - 0.3, { tx: MX9, ty: 1.2, tz: LZ, dist: 15, az: 4, el: 24 }, "sine.inOut");       // rising along the line
    camU(tThird - 0.3, 1.8, { tx: GX + 0.5, ty: 3.2, tz: -1.0, dist: 17, az: 66, el: 8 }, "power2.inOut");                         // on to the gantry
    lampName(2, tThird + 0.6, cEnd + 1.2);
    lab3("stop too far<em>the main reason for " + p1(F("far_pct")) + "% of commuters<br>who would not switch (BPS)</em>", (DX1 + SX9) / 2, 0.25, LZ, tFar + 0.2, tThird - 0.3, "nmx up plate", { w: 330, dy: -40 });
    lampPoint(2, tThird + 0.1, cEnd + 1.0);
    credit(t9 + 0.3, cEnd + 0.4, "Reasons for not switching: " + D.credits.bps + ", Table 33");
    stairsDown(t9 - 0.3); tl.to(YB.P.bars, { grow: 0, duration: 0.4, ease: "power2.in" }, t9 - 0.3); tl.to([GC], { on: 0, duration: 0.4 }, t9 - 0.3);
    tl.to([GAP.bars[0], TL.bars[0]], { grow: 0, duration: 0.4, ease: "power2.in" }, t9 - 0.3);
  }
