  // ═════════════ 3 · riders ═════════════
  // The station beside the road: six bays, each with a gate; the first lamp flickers above. A bead of light passes a gate onto a
  // bus (1), steps off and passes a second gate onto a train (2): one trip, two boardings. The six systems pull in, each on its
  // name. Glass columns for 2019 and lit bars for 2025 stand at each bay, then slide together into two: the part above the glass
  // glows (+34%); three bays carry when their line opened. The glowing part lifts off and comes apart by system: TransJakarta's
  // piece far the largest, the KRL's a sliver; the bus gate's counter spins, the KRL's turns slowly. In short: the first lamp
  // lights teal. The camera lifts to the staircase in the dark, its far platform glowing 60%.
  {
    const c0 = BEG("riders"), t1 = at("riders.1"), t2 = at("riders.2"), t3 = at("riders.3"), t4 = at("riders.4"), t5 = at("riders.5");
    const t6 = at("riders.6"), t7 = at("riders.7"), cEnd = END("riders");
    const NAME = { krl: "KRL", transjakarta: "TransJakarta", mrt: "MRT", lrt_jakarta: "LRT Jakarta", lrt_jabodebek: "LRT Jabodebek", airport_train: "KA Bandara" };
    // bays: TransJakarta at the west end, on its busway; the trains along the rail line
    const BAY = { transjakarta: 0, krl: 1, mrt: 2, lrt_jakarta: 3, lrt_jabodebek: 4, airport_train: 5 };
    const ORD = Object.keys(BAY).sort((a, b) => BAY[a] - BAY[b]);
    // the hundred leave the picture; the studio turns from the gantry to the station
    HUN.forEach((v) => vOff(v.it, c0 + 0.6, 0.4));
    chapKick("riders", t1 + 0.4);
    stationOn(c0 + 0.3, 0.9); stationSigns(c0 + 0.7, cEnd + 0.4);
    camU(c0 + 0.2, t1 - c0 + 0.3, { tx: bayX(2), ty: 0.8, tz: STZ - 0.6, dist: 22, az: -36, el: 18 }, "power2.inOut");
    camU(t1 + 0.6, t2 - t1, { tx: bayX(1.2), ty: 0.7, tz: STZ - 0.4, dist: 16, az: -28, el: 16 }, "sine.inOut");     // along the platform
    lampPoint(0, t1 - 0.6, t1 + 1.6);                                            // (B1 fix: the neutral pointer, no colour before its answer)
    // ── the six vehicles: each pulls in on its name in riders.3 (the KRL's pantographs up; the MRT up out of a tunnel mouth; the
    //    airport train under a small sign); the bus on its busway ──
    const VE = {
      transjakarta: veh("bus", "teal", -9, BUSZ, c0, cEnd, { s: 1.7 }),
      krl: train(40, RAILZ, 2, "cyan", c0, cEnd, { pant: true, rot: 180, len: 1.5 }),
      mrt: train(bayX(2) - STDX / 2 + 0.15, RAILZ, 2, "cyan", c0, cEnd, { rot: 180, len: 1.5 }),
      lrt_jakarta: train(40, RAILZ, 1, "cyan", c0, cEnd, { rot: 180, len: 1.8 }),
      lrt_jabodebek: train(40, RAILZ, 2, "cyan", c0, cEnd, { rot: 180, len: 1.4 }),
      airport_train: train(40, RAILZ, 2, "cyan", c0, cEnd, { rot: 180, len: 1.5 }),
    };
    const MOUTH = addU({ kind: "bars", x: 0, y: 0, z: 0, bars: [bx(bayX(2) - STDX / 2 + 0.05, 0, RAILZ, 3.3, 0.02, 1.0, "base")] }, c0, cEnd);
    const tName = { krl: wx("riders.3", "KRL,", -0.2), transjakarta: wx("riders.3", "TransJakarta,", -0.2), mrt: wx("riders.3", "MRT,", -0.2),
      lrt_jakarta: wx("riders.3", "light-rail", -0.2), lrt_jabodebek: wx("riders.3", "LRT.", -0.4), airport_train: wx("riders.3", "airport", -0.2) };
    // ── riders.1 · (B1 fix: the yes acted out) a bus and a train pull in; beads of light pass the two gates onto them, each gate
    //    glowing as a bead passes; on "Yes." both glow. (Stage C, the statistician's M8: no digits here: a count of the animation's
    //    beads read as data; the counters first come in riders.2, where a boarding is defined) ──
    const NOSE = (i) => bayX(i) - STDX / 2 + 0.15;                     // (a train comes in from the east, nose first: its cars trail east)
    vSet(VE.transjakarta, t1 + 0.1); tl.fromTo(VE.transjakarta, { x: -9 }, { x: bayX(0) - 0.05, duration: 1.6, ease: "power2.out", immediateRender: false }, t1 + 0.1);
    vSet(VE.krl, t1 - 0.1); tl.fromTo(VE.krl, { x: 40 }, { x: NOSE(1), duration: 1.8, ease: "power2.out", immediateRender: false }, t1 - 0.1);
    {
      const tYes1 = wx("riders.1", "Yes.", 0), tOn = t1 + 1.5, tOff = t2 - 0.9, N = 4, SPD = 0.5, FG = 0.95 / 2.1;
      [0, 1].forEach((g) => {
        const x = bayX(g) - 0.05;
        beads([[x, 0.4, STZ + 1.3], [x, 0.4, STZ + 0.35], [x, 0.4, STZ - 0.8]], "cyan", tOn + g * 0.13, tOff, { n: N, speed: SPD });
        // the times a bead passes the gate (the kit's flow: bead i at (t x speed + i/n) mod 1 of its path, t from tOn - 0.05)
        const ts = []; for (let q = -N; q < 200; q++) { const t = tOn + g * 0.13 - 0.05 + (FG + q / N) / SPD; if (t < tOn + g * 0.13 + 0.2) continue; if (t > tOff + 0.3) break; ts.push(t); }
        ts.forEach((t) => gateGlow(g, t, Math.abs(t - tYes1) < 0.45 ? 1 : 0.7));
        tl.to(GGLOW[g], { on: 0.9, duration: 0.15 }, tYes1); tl.to(GGLOW[g], { on: 0, duration: 0.4 }, t2 - 0.4);
      });
    }
    ["lrt_jakarta", "lrt_jabodebek", "airport_train"].forEach((s) => { vSet(VE[s], tName[s] - 0.9);
      tl.fromTo(VE[s], { x: 40 }, { x: NOSE(BAY[s]), duration: 1.4, ease: "power2.out", immediateRender: false }, tName[s] - 0.9); });
    vSet(VE.mrt, tName.mrt - 0.6); tl.fromTo(VE.mrt, { y: -1.0 }, { y: 0, duration: 1.0, ease: "power2.out", immediateRender: false }, tName.mrt - 0.5);
    tl.to(MOUTH.bars, { grow: 1, duration: 0.3 }, tName.mrt - 0.8);
    // the names, each with its gloss, as it is said
    const GLOSS = { krl: "electric commuter train", transjakarta: "Jakarta's bus company", mrt: "metro", lrt_jakarta: "light rail", lrt_jabodebek: "light rail", airport_train: "the airport train" };
    ORD.forEach((s) => lab3("<b>" + NAME[s] + "</b>" + (GLOSS[s] ? "<em>" + GLOSS[s] + "</em>" : ""), bayX(BAY[s]), 1.95, STZ - 0.9, tName[s] + 0.15, t4 + 0.4, "nmx teal up", { w: 220, dy: -8 }));
    camU(t3 - 0.3, t4 - t3, { tx: bayX(4), ty: 1.0, tz: STZ - 0.6, dist: 19, az: -18, el: 17 }, "sine.inOut");     // bay to bay
    // ── riders.2 · one bead passes a gate onto the bus (1), steps off, passes a second gate onto a train (2) ──
    const tB1 = wx("riders.2", "boarding", -0.3), tGet = wx("riders.2", "getting", -0.1), tCh = wx("riders.2", "change", -0.2), tTw = wx("riders.2", "twice.", -0.2);
    const BEAD = spot(bayX(0), 0.42, STZ + 1.2, t2, t3 + 0.3, { size: 1.6, color: 0xbff4ff, seed: 71 });
    tl.to(BEAD, { on: 1, duration: 0.3 }, tB1);
    tl.to(BEAD, { z: STZ + 0.35, duration: 0.6, ease: "sine.inOut" }, tGet);
    tl.to(BEAD, { z: RAILZ + 0.25, duration: 0.7, ease: "sine.inOut" }, tGet + 0.6);
    const CN0 = lab3("1", bayX(0), 0.95, STZ + 0.35, tGet + 0.55, t3 + 0.2, "count plate", { w: 70, dy: -10 });
    tl.to(BEAD, { z: STZ - 0.1, duration: 0.5, ease: "sine.inOut" }, tCh - 0.9);
    tl.to(BEAD, { x: bayX(1), duration: 0.8, ease: "sine.inOut" }, tCh - 0.4);
    tl.to(BEAD, { z: STZ + 0.35, duration: 0.3 }, tCh + 0.4);
    tl.to(BEAD, { z: RAILZ + 0.3, duration: 0.6, ease: "sine.inOut" }, tCh + 0.7);
    const CN1 = lab3("2", bayX(1), 0.95, STZ + 0.35, tCh + 0.6, t3 + 0.2, "count plate", { w: 70, dy: -10 });
    tl.to(BEAD, { on: 0, duration: 0.4 }, t3);
    const m2 = scene(t2, t3 + 0.4, "cut");
    tag(m2, "Boardings", "one trip, two boardings", LX, 112, tTw - 0.4, t3 + 0.2, { cls: "plate", w: 460 });
    camU(t2 - 0.1, t3 - t2 - 0.2, { tx: bayX(0.5), ty: 0.6, tz: STZ - 0.4, dist: 12, az: -16, el: 24 }, "sine.inOut");

    // ── riders.4 · at each bay a glass column for 2019 and a lit bar growing for 2025 (to one scale); then the six pairs slide
    //    together into two, 2019 and 2025, the part above the glass glowing; three bays say when their line opened ──
    const K = 5.4 / F("b2025"), BZ = STZ + 1.55, B19 = (s) => F("b_" + s + "_2019"), B25 = (s) => F("b_" + s + "_2025");
    const tIn25 = wx("riders.4", "2025,", -0.1), tMore = wx("riders.4", "boardings", -0.2), tLast = wx("riders.4", "last", -0.2);
    const GL = {}, LB = {};
    ORD.forEach((s, k) => { const x = bayX(BAY[s]);
      GL[s] = addU({ kind: "outline", x: x - 0.42, y: 0, z: BZ, w: 0.6, h: Math.max(0.004, B19(s) * K), d: 0.6, on: 0, color: 0x9fe9ff }, t4 - 0.2, cEnd);
      tl.to(GL[s], { on: 0.9, duration: 0.4 }, t4 + 0.1 + k * 0.08);
      LB[s] = block3(x + 0.4, 0, BZ, 0.6, 0.6, Math.max(0.006, B25(s) * K), "cyan", t4 - 0.2, cEnd, { laser: false });
      tl.to(LB[s].bars[0], { grow: 1, duration: 0.8, ease: "power2.out" }, tIn25 + 0.2 + k * 0.1); });
    camU(t4 - 0.2, tMore - t4 + 0.4, { tx: bayX(2.5), ty: 1.4, tz: BZ - 1.0, dist: 22, az: -10, el: 17 }, "sine.inOut");
    tag(scene(tIn25 + 0.3, tMore + 1.0, "cut"), "Boardings, by system", "glass: 2019 · lit: 2025", LX, 112, tIn25 + 0.4, tMore + 0.8, { cls: "plate", w: 420 });
    // (stage C, the Indonesian reader's S1: the record counts the MRT and LRT Jakarta from their first month running in 2019, so
    //  "counted from"; LRT Jabodebek opened in August 2023. The motion designer's S5: staggered, on plates, clear of the signs)
    [["mrt", "mrt_opened", "counted from"], ["lrt_jakarta", "lrtj_opened", "counted from"], ["lrt_jabodebek", "lrtb_opened", "opened"]].forEach(([s, f, w], k) =>
      lab3(w + "<b>" + F(f) + "</b>", bayX(BAY[s]), Math.max(B25(s), B19(s)) * K + 0.25, BZ, tIn25 + 0.9, tMore + 0.5, "nmx up small plate", { w: 220, dy: k === 1 ? -104 : -6 }));
    // the slide: the six 2025 bars stack, TransJakarta at the bottom, into one column at the station's west end; the six glass
    // columns stack into one beside it; the part of the 2025 column above the 2019 glass is its own glowing piece
    const SXb = bayX(0) - STDX / 2 - 1.3, SXa = SXb - 1.0, SZt = BZ - 0.2, tSl = tMore + 0.2;
    let y25 = 0, y19 = 0;
    ["transjakarta", "krl", "mrt", "lrt_jabodebek", "airport_train", "lrt_jakarta"].forEach((s, k) => {
      tl.to(LB[s], { x: SXb, z: SZt, y: y25, duration: 1.0, ease: "power2.inOut" }, tSl + k * 0.07); y25 += B25(s) * K;
      tl.to(GL[s], { x: SXa, z: SZt, y: y19, duration: 1.0, ease: "power2.inOut" }, tSl + k * 0.07); y19 += B19(s) * K; });
    const G19 = addU({ kind: "outline", x: SXa, y: 0, z: SZt, w: 0.66, h: F("b2019") * K, d: 0.66, on: 0, color: 0x9fe9ff }, t4, cEnd);
    tl.to(G19, { on: 0.95, duration: 0.4 }, tSl + 1.3); ORD.forEach((s) => tl.to(GL[s], { on: 0, duration: 0.4 }, tSl + 1.3));
    const TOP = block3(SXb, F("b2019") * K, SZt, 0.66, 0.66, (F("b2025") - F("b2019")) * K, "cyan", t4, cEnd, { laser: true });
    tl.set(TOP.bars[0], { grow: 1 }, tLast); zap3(TOP.bars[0], tLast, 1.0);
    lab3("2019<b>" + Math.round(F("b2019") / 1e6) + " million</b><em>boardings</em>", SXa, F("b2019") * K + 0.15, SZt, tSl + 1.2, t5, "teal up plate", { w: 190, dx: -210, dy: -6 });
    lab3("2025<b>" + Math.round(F("b2025") / 1e6) + " million</b>", SXb, F("b2025") * K + 0.15, SZt, tSl + 1.4, t5, "teal up plate", { w: 190, dx: 24, dy: -6 });
    lab3("<b>+" + Math.round(F("w1_more_pct")) + "%</b>", SXb, F("b2019") * K + (F("b2025") - F("b2019")) * K / 2, SZt, tLast + 0.3, t5 + 0.6, "teal plate", { w: 110, dx: 26, dy: -20 });
    camU(tMore + 0.5, t5 - tMore - 0.4, { tx: SXb - 0.5, ty: 2.9, tz: SZt, dist: 15, az: 22, el: 12 }, "sine.inOut");      // craning up the tall bar
    credit(t4 + 0.3, t6 - 0.3, "Boardings: BPS, BPS Jakarta and the operators (KAI Commuter, MRT Jakarta, LRT Jabodebek, Railink), as the study collected them");

    // ── riders.5 · the glowing part lifts off and comes apart by system: TransJakarta's far the largest, the KRL's a sliver; the
    //    bus gate's counter spins, the KRL's turns slowly ──
    const tTJ = wx("riders.5", "TransJakarta.", -0.3), tKRL = wx("riders.5", "KRL", -0.2);
    const RISE = ["transjakarta", "lrt_jabodebek", "mrt", "krl", "lrt_jakarta", "airport_train"];
    tl.to(TOP, { y: F("b2025") * K + 0.6, duration: 0.7, ease: "power2.out" }, t5 + 0.1);
    tl.to(TOP.bars[0], { grow: 0, duration: 0.3 }, t5 + 0.8);
    let xr = SXa - 1.5;
    const PCS = RISE.map((s, k) => { const h = Math.max(0.006, (B25(s) - B19(s)) * K), x = xr; xr -= 0.72;
      const it = block3(x, F("b2025") * K + 0.6, SZt, 0.6, 0.6, h, "cyan", t5, cEnd, { laser: s === "transjakarta" });       // (stage C: teal, not blue)
      tl.set(it.bars[0], { grow: 1 }, t5 + 0.78); tl.to(it, { y: 0, duration: 0.9, ease: "power2.inOut" }, t5 + 0.9 + k * 0.05); return { s, it, x, h }; });
    lab3("TransJakarta<b>" + Math.round(F("tj_share_of_rise")) + "% of the rise</b>", PCS[0].x, PCS[0].h + 0.2, SZt, tTJ + 0.4, t6 - 0.1, "teal up plate", { w: 250, dy: -6 });
    lab3("KRL <b>+" + p1(F("krl_more_pct")) + "%</b>", PCS[3].x, PCS[3].h + 0.15, SZt + 0.2, tKRL + 0.4, t6 - 0.1, "teal up plate nmx", { w: 160, dx: 10, dy: -30 });
    // (stage C, the statistician's S3 and the editor's S9: the row of pieces named)
    lab3("the rise, system by system", (PCS[1].x + PCS[5].x) / 2, 0.05, SZt + 0.5, t5 + 1.4, t6 - 0.1, "nmx small plate nw", { w: 300, dy: 12 });
    camU(t5 - 0.1, t6 - t5 - 0.3, { tx: SXa + 0.4, ty: 1.4, tz: SZt - 0.6, dist: 19, az: 12, el: 14 }, "sine.inOut");
    // the gate counters: the bus gate's spins, the KRL's turns slowly (whole millions of boardings in 2025, counted up)
    // (each counter glows as it counts: B1 fix)
    // (stage C, the statistician's M8: the counters here carry their unit: millions more boardings, 2025 against 2019)
    const cnt = (g, nMax, t0, d, steps) => { const L = lab3("", bayX(g), 1.0, STZ + 0.35, t0 - 0.1, t6, "count big plate nw", { w: 220, dy: -10 });
      for (let i = 0; i <= steps; i++) { tl.set(L, { innerHTML: '<span class="pl">+' + nf(Math.round(nMax * i / steps)) + " <small>million</small></span>" }, t0 + d * i / steps); if (i % 2 === 0 || steps < 10) gateGlow(g, t0 + d * i / steps, 0.8); }
      tl.to(GGLOW[g], { on: 0, duration: 0.4 }, t6 - 0.3); return L; };
    cnt(0, F("b_transjakarta_2025") / 1e6 - F("b_transjakarta_2019") / 1e6, tTJ, 1.6, 24);
    cnt(1, F("b_krl_2025") / 1e6 - F("b_krl_2019") / 1e6, tKRL, 1.6, 6);
    lab3("<small>more boardings a year,<br>2025 against 2019</small>", bayX(0.5), 1.0, STZ + 0.35, tTJ + 0.2, t6, "nmx plate", { w: 300, dy: -96 });

    // ── riders.6 · In short: the station, its six vehicles, the two columns; the first lamp lights teal ("riders: yes") ──
    inShort("riders.6", t7 - 0.2);
    const tYes = wx("riders.6", "yes.", -0.1);
    // (stage C, the panel's M4: the first lamp to light was seen edge-on, a teal dot. Now the gantry three-quarter on, its lamps
    //  facing the camera, the station and the two columns in the lower half)
    camU(t6 - 0.3, 2.0, { tx: 7.6, ty: 2.7, tz: 5.6, dist: 31.5, az: 50, el: 15 }, "power2.inOut");
    camU(t6 + 1.75, t7 - t6 - 2.1, { az: 46, dist: 31 }, "sine.inOut");
    PCS.forEach((P) => tl.to(P.it.bars[0], { grow: 0, duration: 0.4, ease: "power2.in" }, t6 - 0.2));          // (the pieces were told in riders.5)
    lampLit(0, tYes);
    lab3("riders: <b>yes</b>", GX + 0.3, GH + 0.5, GZ[0], tYes + 0.2, cEnd + 0.6, "teal up plate nmx lamp", { w: 200, dy: -6 });
    // (the statistician's S3: the unit in full, and the +34% kept)
    lab3("2019: <b>" + Math.round(F("b2019") / 1e6) + " million</b>", SXa, F("b2019") * K + 0.15, SZt, t6 + 0.6, t7 - 0.2, "teal up nmx plate nw", { w: 230, dx: -236, dy: -6 });
    lab3("2025: <b>" + Math.round(F("b2025") / 1e6) + " million</b><em>boardings a year</em>", SXb, F("b2025") * K + 0.15, SZt, t6 + 0.7, t7 - 0.2, "teal up nmx plate nw", { w: 230, dx: 14, dy: -6 });
    lab3("<b>+" + Math.round(F("w1_more_pct")) + "%</b>", SXb, F("b2019") * K + (F("b2025") - F("b2019")) * K / 2, SZt, t6 + 0.8, t7 - 0.2, "teal plate nmx", { w: 110, dx: 26, dy: -20 });
    // ── riders.7 · the camera lifts from the station to the staircase in the dark beyond it; its far platform glows, 60% ──
    const tAskR = wx("riders.7", "target", -0.3);
    camU(t7 - 0.1, cEnd - t7 + 0.6, { tx: STAIRTOP[0] - 6.5, ty: 2.6, tz: SZ, dist: 31, az: -24, el: 12 }, "power2.inOut");
    stairsUp(t7 + 0.2, 1.6);
    const STG = spot(STAIRTOP[0], STAIRTOP[1] + 0.25, STAIRTOP[2], t7, cEnd + 1.5, { size: 6, color: 0xbff4ff, seed: 62 });
    tl.to(STG, { on: 1, duration: 0.8 }, tAskR);
    lab3("<b>" + F("target_pct") + "%</b>", STAIRTOP[0], STAIRTOP[1] + 0.3, STAIRTOP[2], tAskR + 0.4, cEnd + 1.5, "teal up big2", { w: 140, dy: -10 });
  }
