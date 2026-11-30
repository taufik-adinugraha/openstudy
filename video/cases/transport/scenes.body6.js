  // ═════════════ 6 · as fast as a motorbike? ═════════════
  // The road from above under a plaque, "the study's model"; the fourth lamp takes the pointer. One trip on two lanes: a
  // motorbike from the door to the towers; a bead of light that walks to the stop (footprints of light), waits while a clock
  // turns, rides a bus, changes to a train and walks the last stretch: door to door. Then the race: all hundred set off twice;
  // a dial counts in the motorbike's own time; at 1x every motorbike is in, at 1.5x 3 buses and trains (3%). The camera flies
  // back to the houses: 61 never left, a ring round each door (no bus or train within a 1.5 km walk, in the model). At one of
  // them an ojek, a station just beyond the ring and a local bus, all grey and outlined: not in the model. The dial runs on: by
  // 2x 14, by 3x 34, 5 more after. Two rows of lit bars, the model's times and BPS's in five bands, the first band short; a
  // frosted ring over the dial, rough; the hundred dim together. In short: the fourth lamp lights amber inside its frosted ring.
  {
    const c0 = BEG("time"), t1 = at("time.1"), t2 = at("time.2"), t3 = at("time.3"), t4 = at("time.4"), t5 = at("time.5");
    const t6 = at("time.6"), t7 = at("time.7"), t8 = at("time.8"), cEnd = END("time");
    chapKick("time", t1 + 0.4);
    // ── the lead and time.1 · the road from above; a plaque, "the study's model"; the fourth lamp takes the pointer ──
    camU(c0 + 0.1, t1 - c0 + 0.6, { tx: 7, ty: 0.5, tz: 0.5, dist: 50, az: -4, el: 46 }, "power2.inOut");
    const MODELB = board(["THE STUDY’S MODEL"], { x: -3.2, y: 0.35, z: 7.2, w: 3.6, h: 0.55, rot: 0, tilt: 30, bg: "#101624", fg: "#DCE6EF", drop: 1.0 }, t1 - 0.2, t3 - 0.2);
    lampPoint(3, wx("time.1", "No,", -0.3), t2 + 0.4);
    lampName(3, wx("time.1", "No,", -0.6), t2 + 0.6);
    camU(t1 + 0.7, t2 - t1, { tx: 9, dist: 46, az: 4, el: 40 }, "sine.inOut");
    // ── time.2 · one trip, twice: a motorbike from the door to the towers; a bead that walks to the stop (footprints of light),
    //    waits while a clock turns, rides a bus, changes to a train and walks the last stretch ──
    const H2 = HOUSES[2 * HCOLS + 15], L2z = laneZ(2), tMo = wx("time.2", "motorbike", -0.1), tDoor = wx("time.2", "door", -0.2);
    const tWalk = wx("time.2", "walk", -0.4), tWait = wx("time.2", "wait", -0.5), tCh = wx("time.2", "changes.", -0.4);
    const M2 = veh("moto", "amber", H2.door[0], H2.door[2], t2 - 0.3, t3 + 0.2, { s: 1.3 }); vSet(M2, t2 - 0.2);
    tl.to(M2, { z: L2z, duration: 0.3 }, tMo); tl.to(M2, { x: EXITX, duration: 0.7, ease: "power1.in" }, tMo + 0.25);
    tl.to(M2, { x: TOWX - 3.0, z: -1.5, duration: 1.9, ease: "power1.out" }, tMo + 0.95);
    // (the bead floats a little above the ground, so it shows over the bus's and the train's roofs as it rides)
    const BD = spot(H2.door[0] + 0.2, 0.95, H2.door[2] + 0.1, t2 - 0.3, t3 + 0.2, { size: 2.4, color: 0xbff4ff, seed: 140 });
    tl.to(BD, { on: 1, duration: 0.3 }, tDoor - 0.3);
    // the walk to the stop: along the lane to the cross street, then to the stop by the busway (footprints appear behind it)
    const SXs = -0.4, SZs = BUSZ - 0.7, W1 = [H2.door[0] + 0.2, L2z], W2 = [-1.4, L2z], W3 = [SXs, SZs];
    tl.to(BD, { z: L2z, duration: 0.3 }, tDoor); tl.to(BD, { x: W2[0], duration: 1.1, ease: "none" }, tDoor + 0.3); tl.to(BD, { x: SXs, z: SZs, duration: 0.6, ease: "none" }, tDoor + 1.4);
    const NF = 14, FP = addU({ kind: "bars", x: 0, y: 0, z: 0, bars: Array.from({ length: NF }, (_, k) => { const u = k / (NF - 1), x = u < 0.7 ? W1[0] + (W2[0] - W1[0]) * (u / 0.7) : W2[0] + (SXs - W2[0]) * ((u - 0.7) / 0.3);
      const z = u < 0.7 ? L2z : L2z + (SZs - L2z) * ((u - 0.7) / 0.3); return bx(x - 0.05, 0.01, z + (k % 2 ? 0.08 : -0.08), 0.1, 0.02, 0.07, "rkSteel"); }) }, tDoor, t3 + 0.2);
    FP.bars.forEach((b, k) => tl.to(b, { grow: 1, duration: 0.15 }, tDoor + 0.2 + k * (1.8 / NF)));
    const STP2 = addU({ kind: "bars", x: SXs, y: 0, z: SZs - 0.1, bars: [bx(-0.04, 0, -0.3, 0.08, 1.2, 0.08, "steelLit"), bx(-0.5, 1.12, 0, 1.0, 0.07, 0.7, "slate"), bx(-0.22, 1.25, -0.32, 0.44, 0.22, 0.04, "cyan")] }, t2, t3 + 0.2);
    vSet(STP2, t2 + 0.1);
    // the wait: a clock in the corner turns; the bus comes, the bead rides it east; at the change it steps across to a train
    const gW = layer(tWait - 0.4, tCh + 0.6, "cut"), KW = clockFace(gW, 1660, 560, 56);
    KW.set(7, 10, 0); KW.run(7, 7 + 7 / 60, tWait - 0.2, 1.4); tl.fromTo(KW.g, { opacity: 0 }, { opacity: 1, duration: 0.3, immediateRender: false }, tWait - 0.4);
    T(gW, 1660, 680, "the wait", "clk-l", "middle");
    const BU2 = veh("bus", "teal", -9, BUSZ, t2, t3 + 0.2, { s: 1.4 }); vSet(BU2, tWait - 0.6);
    tl.fromTo(BU2, { x: -9 }, { x: SXs, duration: 1.1, ease: "power2.out", immediateRender: false }, tWait - 0.4);
    const XCH = 9.5;
    tl.to(BU2, { x: XCH, duration: 1.0, ease: "power1.inOut" }, tWait + 0.8); tl.to(BD, { x: XCH, z: BUSZ, duration: 1.0, ease: "power1.inOut" }, tWait + 0.8);
    const TR2 = train(XCH + 1.2, RAILZ, 2, "cyan", t2, t3 + 0.2, { pant: true }); vSet(TR2, tCh - 0.6);
    tl.to(BD, { x: XCH + 1.0, z: RAILZ, duration: 0.4 }, tCh); tl.to(TR2, { x: TOWX - 7, duration: 1.0, ease: "power1.inOut" }, tCh + 0.45);
    tl.to(BD, { x: TOWX - 8.2, duration: 1.0, ease: "power1.inOut" }, tCh + 0.45);
    tl.to(BD, { x: TOWX - 3.0, z: 1.5, duration: 0.6 }, tCh + 1.5);
    tag(scene(tDoor - 0.2, t3, "cut"), "Door to door", "the whole trip: the walk to the stop, the wait, the changes", LX, 112, tDoor, t3 - 0.2, { cls: "plate", w: 620 });
    camU(t2 - 0.2, tMo - t2 + 0.3, { tx: H2.door[0] + 2, ty: 0.5, tz: L2z, dist: 11, az: -30, el: 22 }, "power2.inOut");
    camU(tMo + 0.2, 3.0, { tx: 33, ty: 0.5, tz: 0, dist: 17, az: -20, el: 30 }, "sine.inOut");                                // beside the motorbike
    camU(tDoor - 0.3, tWait - tDoor + 0.2, { tx: -2.5, ty: 0.5, tz: (L2z + SZs) / 2, dist: 11, az: -22, el: 26 }, "power2.inOut"); // back to the bead
    camU(tWait + 0.3, tCh + 1.8 - tWait, { tx: 14, ty: 0.8, tz: 6.5, dist: 25, az: -4, el: 24 }, "sine.inOut");
    // ── the race (time.3, then on in time.6): all hundred set off twice; the dial counts in the motorbike's own time ──
    const RACE = [F("race_0_1_0"), F("race_1_0_1_5"), F("race_1_5_2_0"), F("race_2_0_3_0"), F("race_3_0_inf")];
    const N15 = Math.round(RACE[0] + RACE[1]), N2 = Math.round(RACE[0] + RACE[1] + RACE[2]), N3 = Math.round(RACE[0] + RACE[1] + RACE[2] + RACE[3]);
    const NIN = Math.round(F("routable_pct")), NNO = HN - NIN;
    if (N15 !== Math.round(F("w4_pct")) || NNO !== Math.round(F("w4_noroute"))) throw new Error("the race's counts no longer match the record");
    const tGo = t3 + 0.25, tOneHalf = wx("time.3", "one", -0.4);
    // the dial's segments: [n0, n1, t0, t1] (n: multiples of the motorbike's time); held still between them
    const SEG = [[0, 1, tGo, tGo + 1.8], [1, 1.5, tOneHalf, tOneHalf + 1.3], [1.5, 2, t6 + 0.2, t6 + 1.5], [2, 3, t6 + 1.9, t6 + 3.4], [3, 3.6, t6 + 3.7, t6 + 4.6]];
    const dialT = (n) => { for (const [a, b, ta, tb] of SEG) if (n <= b + 1e-9) return n < a ? ta : ta + (tb - ta) * (n - a) / (b - a); return SEG[SEG.length - 1][3]; };
    // each trip's multiple m: 3 within 1.5x, 11 more by 2x, 20 more by 3x, 5 after; the rest never move. A seeded order of houses
    const ordR = Array.from({ length: HN }, (_, i) => i), rR = V.rng(79);
    for (let i = HN - 1; i > 0; i--) { const j = Math.floor(rR() * (i + 1)); [ordR[i], ordR[j]] = [ordR[j], ordR[i]]; }
    const mOf = (k) => k < N15 ? 1.15 + 0.3 * k / N15 : k < N2 ? 1.55 + 0.4 * (k - N15) / (N2 - N15) : k < N3 ? 2.05 + 0.9 * (k - N2) / (N3 - N2) : k < NIN ? 3.1 + 0.45 * (k - N3) / (NIN - N3) : null;
    // a move along a path of legs [[x, z], ...] as the dial runs from 0 to m (breakpoints at the legs' ends and the dial's)
    const moveAlong = (it, pts, m, y) => { const segL = pts.slice(1).map((p, i) => Math.hypot(p[0] - pts[i][0], p[1] - pts[i][1])), L = segL.reduce((a, b) => a + b, 0);
      const cum = [0]; segL.forEach((l) => cum.push(cum[cum.length - 1] + l / L));
      const posAt = (f) => { for (let i = 0; i < segL.length; i++) if (f <= cum[i + 1] + 1e-9) { const u = (f - cum[i]) / (cum[i + 1] - cum[i] || 1); return [pts[i][0] + (pts[i + 1][0] - pts[i][0]) * u, pts[i][1] + (pts[i + 1][1] - pts[i][1]) * u]; } return pts[pts.length - 1]; };
      const ns = [...new Set([0, ...cum.map((c) => c * m), ...SEG.flatMap(([a, b]) => [a, b]).filter((n) => n < m), m])].sort((a, b) => a - b);
      for (let i = 0; i < ns.length - 1; i++) { const ta = dialT(ns[i]), tb = dialT(ns[i + 1]); if (tb - ta < 0.005) continue;
        const [x, z] = posAt(ns[i + 1] / m); const o = { x, z, duration: tb - ta, ease: "none" }; if (y != null) o.y = y; tl.to(it, o, ta); } };
    const FINM = (k) => [30.2 + Math.floor(k / 10) * 0.6, laneC(k % 10) * 0.92], FINP = (k) => [36.6 + Math.floor(k / 10) * 0.62, laneC(k % 10) * 0.92];
    const RM = HOUSES.map((H, k) => veh("moto", "amber", H.door[0], H.door[2], t3 - 0.4, cEnd + 0.6));
    RM.forEach((v, k) => { vSet(v, t3 - 0.3); const H = HOUSES[k]; moveAlong(v, [[H.door[0], H.door[2]], [H.door[0], laneZ(H.r)], [EXITX, laneZ(H.r)], FINM(k)], 1); });
    const PT = HOUSES.map((H) => addU({ kind: "lights", n: 1, w: 0, d: 0, x: H.door[0] + 0.25, y: 0.25, z: H.door[2] + 0.2, size: 2.6, color: 0x35c6e0, k: 1, t: 0, on: 0, seed: 200 + H.i }, t3 - 0.4, cEnd + 0.6));
    tl.to(PT, { on: 0.55, duration: 0.4 }, t3 - 0.2);
    const ARR = [];
    ordR.forEach((h, k) => { const m = mOf(k); if (m == null) return; const H = HOUSES[h], slot = ARR.length; ARR.push({ h, k, m });
      moveAlong(PT[h], [[H.door[0] + 0.25, H.door[2] + 0.2], [H.door[0] + 0.25, laneZ(H.r)], [EXITX, laneZ(H.r) + 0.3], FINP(slot)], m);
      tl.to(PT[h], { on: 1, duration: 0.25 }, dialT(m)); });
    // the dial (over the road, top right): a needle over 0 .. 3.6 multiples, marks at 1x, 1.5x, 2x, 3x; the count of buses and
    // trains in under it
    const gD = layer(t3 - 0.2, t8 - 0.2, "cut"), DX = 1630, DY = 270, DR = 120, ang = (n) => -135 + n * (270 / 3.6);
    const dg = svgEl("g", { transform: `translate(${DX},${DY})` }, gD);
    svgEl("circle", { cx: 0, cy: 0, r: DR + 18, class: "dial-bg" }, dg);
    svgEl("path", { d: `M ${(DR * Math.sin(-135 * Math.PI / 180)).toFixed(1)} ${(-DR * Math.cos(-135 * Math.PI / 180)).toFixed(1)} A ${DR} ${DR} 0 1 1 ${(DR * Math.sin(135 * Math.PI / 180)).toFixed(1)} ${(-DR * Math.cos(135 * Math.PI / 180)).toFixed(1)}`, class: "dial-arc" }, dg);
    [[1, "1×"], [F("w4_k"), "1.5×"], [2, "2×"], [3, "3×"]].forEach(([n, s]) => { const a = ang(n) * Math.PI / 180;
      svgEl("line", { x1: (DR - 14) * Math.sin(a), y1: -(DR - 14) * Math.cos(a), x2: (DR + 6) * Math.sin(a), y2: -(DR + 6) * Math.cos(a), class: "dial-tk" + (n === F("w4_k") ? " k" : "") }, dg);
      T(dg, (DR - 40) * Math.sin(a), -(DR - 40) * Math.cos(a) + 9, s, "dial-l" + (n === F("w4_k") ? " k" : ""), "middle"); });
    const ND = svgEl("line", { x1: 0, y1: 14, x2: 0, y2: -(DR - 22), class: "dial-n" }, dg); svgEl("circle", { cx: 0, cy: 0, r: 8, class: "dial-hub" }, dg);
    V.origin(ND, "0 0"); tl.set(ND, { rotation: ang(0) }, 0);
    SEG.forEach(([a, b, ta, tb]) => tl.fromTo(ND, { rotation: ang(a) }, { rotation: ang(b), duration: tb - ta, ease: "none", immediateRender: false }, ta));
    T(dg, 0, DR + 62, "the motorbike’s time", "dial-cap", "middle");
    tl.fromTo(dg, { opacity: 0 }, { opacity: 1, duration: 0.4, immediateRender: false }, t3 - 0.1);
    const CNT = T(dg, 0, 66, "", "dial-c", "middle");
    [[tGo + 1.85, "every motorbike in"], [dialT(F("w4_k")) + 0.05, "bus or train in: " + N15], [dialT(2) + 0.05, "bus or train in: " + N2], [dialT(3) + 0.05, "bus or train in: " + N3],
      [dialT(3.6) + 0.05, "bus or train in: " + NIN]].forEach(([t, s]) => tl.set(CNT, { textContent: s }, t));
    const CAMF = { tx: 31.5, ty: 0.5, tz: 0, dist: 20, az: 50, el: 32 };
    camU(t3 - 0.3, 2.0, CAMF, "power2.inOut");                                                                                         // at the finish, looking back
    lab3("<b>" + Math.round(F("w4_pct")) + "%</b><em>within " + F("w4_k") + " times<br>the motorbike’s time</em>", FINP(1)[0], 0.5, FINP(1)[1], tOneHalf + 1.6, t4 - 0.1, "teal up plate", { w: 220, dy: -16 });
    credit(t3, t7 - 0.1, "The race: the study’s model of " + "6,700 commuter trips drawn from BPS’s 2023 flows, timed door to door by motorbike and by bus or train");
    // ── time.4 · back to the houses: 61 never left; a ring round each door: no bus or train within a 1.5 km walk, in the model ──
    const tRing = wx("time.4", "finds", -0.3);
    camU(t4 - 0.3, 2.2, { tx: -12, ty: 0.4, tz: 0.6, dist: 24, az: -10, el: 40 }, "power2.inOut");
    const STILL = ordR.slice(NIN);
    const RINGS6 = STILL.map((h, k) => { const H = HOUSES[h]; return model("zonering", { x: H.door[0] + 0.25, y: 0.03, z: H.door[2] + 0.15, r: 0.62, color: 0xa8b6c8, k: 0, on: 1, drop: 0 }, t4 - 0.2, cEnd + 0.6); });
    RINGS6.forEach((R, k) => tl.to(R, { k: 1, duration: 0.6, ease: "power1.inOut" }, tRing + (k % 20) * 0.04));
    lab3("no bus or train within a <b>" + F("max_walk_km") + " km</b> walk, in the model: <b>" + Math.round(F("w4_noroute")) + "%</b>", -12, 1.4, -6.2, tRing + 0.9, t5 + 0.4, "nmx up plate", { w: 560, dy: -6 });
    // ── time.5 · at one of the 61: an ojek pulls up, a station glows just beyond the ring, a local bus passes at the end of the
    //    street; all three grey, outlined: not in the model ──
    const H5 = HOUSES[STILL.find((h) => HOUSES[h].r === 4 && HOUSES[h].c > 3 && HOUSES[h].c < 11) ?? STILL.find((h) => HOUSES[h].r === 4)], L5 = laneZ(4);
    const tOj = wx("time.5", "ojek", -0.3), tSta = wx("time.5", "station,", -0.4), tLoc = wx("time.5", "local", -0.4), tLim = wx("time.5", "limit", -0.2);
    camU(t5 - 0.2, tOj - t5, { tx: H5.door[0] + 1.4, ty: 0.4, tz: L5 + 0.3, dist: 12, az: -14, el: 34 }, "power2.inOut");
    camU(tOj, t6 - tOj, { tx: H5.door[0] + 1.6, az: 14, el: 32, dist: 12.5 }, "sine.inOut");                                         // circling the house
    const OJ = veh("ojek", "grey", H5.door[0] - 3.5, L5, t5, t6 + 0.2, { s: 1.4 }); vSet(OJ, tOj - 0.1);
    tl.to(OJ, { x: H5.door[0] + 0.5, duration: 1.0, ease: "power2.out" }, tOj);
    const OO = addU({ kind: "outline", x: H5.door[0] + 0.5, y: 0, z: L5, w: 1.0, h: 0.75, d: 0.5, on: 0, color: 0xb4c3d2 }, tOj, t6 + 0.2); tl.to(OO, { on: 0.9, duration: 0.4 }, tOj + 0.9);
    const SXt = H5.door[0] + 2.6, SZt = L5 + 0.85;
    const STA = addU({ kind: "bars", x: SXt, y: 0, z: SZt, bars: [bx(-0.9, 0, 0, 1.8, 0.16, 0.7, "steelLit"), bx(-0.7, 0.16, -0.25, 0.05, 0.7, 0.05, "steelLit"), bx(0.65, 0.16, -0.25, 0.05, 0.7, 0.05, "steelLit"), bx(-0.75, 0.86, -0.25, 1.5, 0.22, 0.06, "slate")] }, tSta - 0.2, t6 + 0.2);
    vOn(STA, tSta);
    const SO = addU({ kind: "outline", x: SXt, y: 0, z: SZt, w: 2.1, h: 1.2, d: 1.0, on: 0, color: 0xb4c3d2 }, tSta, t6 + 0.2); tl.to(SO, { on: 0.9, duration: 0.4 }, tSta + 0.3);
    const LB = veh("bus", "grey", H5.door[0] - 6, L5 + 1.7, t5, t6 + 0.2, { s: 1.0 }); vSet(LB, tLoc - 0.1);
    tl.to(LB, { x: H5.door[0] + 6, duration: 2.4, ease: "none" }, tLoc);
    lab3("not in the model", H5.door[0] + 1.2, 1.4, L5, tSta + 0.6, t6, "nmx up plate grey", { w: 220, dy: -6 });
    tag(scene(tLim - 0.2, t6 + 0.2, "cut"), "A limit of the model", F("ojek_station_year") + ": " + Math.round(F("ojek_station_lo")) + " to " + Math.round(F("ojek_station_hi")) + "% of riders at stations on the region’s edge<br>arrived by online ojek (JICA)",
      LX, 112, tOj + 0.2, t6, { cls: "plate", w: 640 });
    // ── time.6 · the dial runs on: by 2x 14 are in, by 3x 34, 5 more after; the 39 line up at the towers by their motorbikes ──
    const tTyp = wx("time.6", "typically", -0.3);
    camU(t6 - 0.3, 2.0, CAMF, "power2.inOut");
    tag(scene(tTyp - 0.2, t7, "cut"), "Where the model finds a trip", "typically <b>" + p1(F("w4_p50")) + " times</b> the motorbike’s time", LX, 112, tTyp + 0.1, t7 - 0.2, { cls: "plate", w: 520 });
    // ── time.7 · two rows of lit bars: the model's commute times and BPS's, in five bands; the first band short; a frosted ring
    //    closes over the dial; on "no one's own trip" the hundred dim together ──
    const BANDS = F("t5_bands").map((b, i) => [bandId(b), bandSay(b, i === 0 ? " min" : "")]);
    // (each band a pair side by side: the model's bar, white, then BPS's, blue; read from the south, over the road)
    const KB7 = 0.075, BX7 = (i) => 18.6 + i * 2.4, BZm = -8.4, BZb = -8.4;
    const MB = cols3({ vals: BANDS.map(([b]) => F("t5m_" + b)), x: BX7(0) - 0.47, dx: 2.4, z: BZm, w: 0.8, K: KB7, style: "rkSteel" }, t7 - 0.3, t8 + 0.4);
    const BB = cols3({ vals: BANDS.map(([b]) => F("t5b_" + b)), x: BX7(0) + 0.47, dx: 2.4, z: BZb, w: 0.8, K: KB7, style: "rkBlue" }, t7 - 0.3, t8 + 0.4);
    const tSet = wx("time.7", "set", -0.2), tShort = wx("time.7", "short", -0.3), tRough = wx("time.7", "rough,", -0.2), tOwn = wx("time.7", "one's", -0.3);
    BANDS.forEach((_, i) => { MB.rise(i, tSet + i * 0.12, 0.7); BB.rise(i, tSet + 0.3 + i * 0.12, 0.7); });
    const tB7 = tRough - 0.3;
    BANDS.forEach(([b, s], i) => lab3(s, BX7(i), 0.05, BZm + 0.7, tSet + 0.4, tB7, "nmx small", { w: 150, dy: 6 }));
    tag(scene(tSet, tB7 + 0.2, "cut"), "Time to work, share of commutes", "<span class='krow'><i class='sw white'></i>the model</span><span class='krow'><i class='sw' style='background:#6AA8EC'></i>BPS’s survey</span>",
      LX, 112, tSet + 0.3, tB7, { cls: "plate key", w: 460 });
    lab3("<b>" + p1(F("t5m_lt30")) + "%</b>", BX7(0) - 0.47, F("t5m_lt30") * KB7 + 0.1, BZm, tShort + 0.2, tB7, "up plate nmx", { w: 100, dx: -104, dy: -4 });
    lab3("<b>" + p1(F("t5b_lt30")) + "%</b>", BX7(0) + 0.47, F("t5b_lt30") * KB7 + 0.1, BZb, tShort + 0.4, tB7, "up plate nmx", { w: 100, dx: 6, dy: -4 });
    camU(t7 - 0.3, 2.0, { tx: BX7(2), ty: 1.2, tz: BZm, dist: 15, az: -4, el: 12 }, "power2.inOut");                                   // from the south, over the road
    tl.to(MB.P.bars.concat(BB.P.bars), { grow: 0, duration: 0.4, ease: "power2.in" }, tB7 + 0.2);
    // the frosted ring over the dial, "rough"
    const FR = svgEl("circle", { cx: 0, cy: 0, r: DR + 30, class: "frost-ring", "stroke-dasharray": "0 1000" }, dg);
    const FRL = T(dg, -(DR + 44), 10, "rough", "frost-l", "end");
    tl.set(FRL, { opacity: 0 }, 0);
    tl.to(FR, { attr: { "stroke-dasharray": `${(2 * Math.PI * (DR + 30)).toFixed(0)} 1000` }, duration: 0.9, ease: "power2.inOut" }, tRough - 0.3);
    tl.to(FRL, { opacity: 1, duration: 0.4 }, tRough + 0.3);
    camU(tRough - 0.4, t8 - tRough + 0.2, { tx: 31, ty: 0.6, tz: 0, dist: 15, az: 62, el: 30 }, "power2.inOut");                      // back to the hundred
    tl.to(PT, { on: 0.3, duration: 0.6 }, tOwn);
    tag(scene(tOwn - 0.2, t8, "cut"), "", "no one’s own trip", LX, 112, tOwn, t8 - 0.2, { cls: "plate", w: 380 });
    credit(t7, t8 - 0.2, "Trips by time to work: the model against " + D.credits.bps + ", Table 20 (each band had to be within 7 points)");
    // ── time.8 · In short: the 3 arrived, the 61 at home inside their rings; the fourth lamp lights amber inside its frosted ring ──
    inShort("time.8", cEnd - 0.2);
    const tNo8 = wx("time.8", "no,", -0.1), tFail8 = wx("time.8", "failed", -0.1);
    tl.to(PT, { on: 0.55, duration: 0.4 }, t8 - 0.4);
    camU(t8 - 0.3, 2.0, { tx: 4, ty: 2.6, tz: -2, dist: 26, az: 80, el: 14 }, "power2.inOut");
    camU(t8 + 1.75, cEnd - t8 - 2.2, { az: 76, dist: 25.5 }, "sine.inOut");
    lampLit(3, tNo8); frostOn(3, tFail8);
    lab3("speed: <b>no</b><em>by a model that failed its test</em>", GX + 0.3, GH + 0.6, GZ[3], tNo8 + 0.2, cEnd + 0.6, "amber up plate nmx", { w: 260, dy: -6 });
    lab3("<b>rough</b>", GX + 0.3, LC - 0.95, GZ[3], tFail8 + 0.6, cEnd + 0.6, "nmx plate", { w: 100, dy: 4 });
    lab3("<b>" + Math.round(F("w4_noroute")) + "</b> at home", -10, 1.2, -6.2, t8 + 0.6, cEnd - 0.2, "nmx up plate", { w: 170, dy: -6 });
    tag(scene(t8 + 0.4, cEnd - 0.2, "cut"), "", "<b>" + Math.round(F("w4_pct")) + "</b> of the hundred within " + F("w4_k") + " times the motorbike’s time", LX, 168, t8 + 1.0, cEnd - 0.4, { cls: "plate", w: 560 });
    // the race ends with the chapter: its pieces go as the next begins
    tl.to(PT, { on: 0, duration: 0.4 }, cEnd + 0.2); RM.forEach((v) => vOff(v, cEnd + 0.2, 0.3)); RINGS6.forEach((R) => tl.to(R, { k: 0, duration: 0.3 }, cEnd + 0.2));
  }
