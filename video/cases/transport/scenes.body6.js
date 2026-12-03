  // ═════════════ 6 · as fast as a motorbike? ═════════════
  // The road from above under a plaque, "the study's model"; the fourth lamp takes the pointer. One trip on two lanes: a
  // motorbike from the door to the towers; a bead of light that walks to the stop (footprints of light), waits while a clock
  // turns, rides a bus, changes to a train and walks the last stretch: door to door. Then the race: all hundred set off twice;
  // a dial counts in the motorbike's own time; at 1x every motorbike is in, at 1.5x 8 buses and trains (8%). The camera flies
  // back to the houses: 39 never left, a ring round each door (no bus or train within reach, in the model). At one of them an
  // angkot, grey and outlined: not in the model; four local buses, lit: in it. The dial runs on: by 2x 26, by 3x 54, 7 more after.
  // An ojek at a door, a clock and a coin; then the race again with an ojek whenever it is faster, 21 ringed. Two rows of lit bars, the model's times and BPS's in five bands, the first band short; a
  // frosted ring over the dial, rough; the hundred dim together. In short: the fourth lamp lights amber inside its frosted ring.
  {
    const c0 = BEG("time"), t1 = at("time.1"), t2 = at("time.2"), t3 = at("time.3"), t4 = at("time.4"), t5 = at("time.5");
    const t6 = at("time.6"), t7 = at("time.7"), t8 = at("time.8"), cEnd = END("time");
    chapKick("time", t1 + 0.4);
    // ── the lead and time.1 · the road from above; a plaque, "the study's model"; the fourth lamp takes the pointer ──
    // (stage C, the panel's M10 and the viewer's M7: what the model is, on a card at the standard size; a closer three-quarter
    //  view, the houses left, the towers right)
    camU(c0 + 0.1, t1 - c0 + 0.6, { tx: 13, ty: 0.8, tz: 1.0, dist: 38, az: -26, el: 24 }, "power2.inOut");
    tag(scene(t1 + 0.3, t2 + 0.2, "cut"), "The study’s model", "the bus and train timetables and the roads,<br>run over " + nf(F("model_trips")) + " commuter trips from BPS’s survey", LX, 112, t1 + 0.5, t2, { cls: "plate", w: 560 });
    lampPoint(3, wx("time.1", "No,", -0.3), t2 + 0.4);
    lampName(3, wx("time.1", "No,", -0.6), t2 + 0.6);
    camU(t1 + 0.7, t2 - t1, { tx: 12, dist: 36, az: -20, el: 22 }, "sine.inOut");
    // ── time.2 · one trip, twice: a motorbike from the door to the towers; a bead that walks to the stop (footprints of light),
    //    waits while a clock turns, rides a bus, changes to a train and walks the last stretch ──
    const H2 = HOUSES[2 * HCOLS + 15], L2z = laneZ(2), tMo = wx("time.2", "motorbike", -0.1), tDoor = wx("time.2", "door", -0.2);
    const tWalk = wx("time.2", "way", -0.4), tWait = wx("time.2", "wait", -0.5), tCh = wx("time.2", "changes.", -0.4);
    const M2 = veh("moto", "amber", H2.door[0], H2.door[2], t2 - 0.3, t3 + 0.2, { s: 1.3 }); vSet(M2, t2 - 0.2);
    tl.to(M2, { z: L2z, duration: 0.3 }, tMo); tl.to(M2, { x: EXITX, duration: 0.6, ease: "none" }, tMo + 0.25);
    tl.to(M2, { x: TOWX - 3.0, z: -1.5, duration: 1.5, ease: "power1.inOut" }, tMo + 0.85);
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
    tag(scene(tDoor - 0.2, t3, "cut"), "Door to door", "the whole trip: the way to the stop, the wait, the changes", LX, 112, tDoor, t3 - 0.2, { cls: "plate", w: 620 });
    camU(t2 - 0.2, tMo - t2 + 0.3, { tx: H2.door[0] + 2, ty: 0.5, tz: L2z, dist: 11, az: -30, el: 22 }, "power2.inOut");
    // (closer, riding along with it: the C list's thin band)
    camU(tMo + 0.2, 0.6, { tx: EXITX + 0.4, ty: 0.5, tz: L2z - 0.2, dist: 9, az: -24, el: 20 }, "sine.inOut");
    camU(tMo + 0.85, 1.5, { tx: TOWX - 2.6, ty: 0.5, tz: -1.4, dist: 9.5, az: -24, el: 20 }, "power1.inOut");
    camU(tDoor - 0.6, 1.1, { tx: H2.door[0] + 3, ty: 0.5, tz: L2z + 0.4, dist: 10.5, az: -24, el: 27 }, "power2.inOut"); // back to the bead, then along with it
    camU(tDoor + 0.55, tWait - tDoor - 0.6, { tx: -2.5, ty: 0.5, tz: (L2z + SZs) / 2, dist: 11, az: -22, el: 26 }, "sine.inOut");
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
    // (the arrivals line up from the middle lanes outward, so the first three stand in the middle, in sight)
    const LORD = [4, 5, 3, 6, 2, 7, 1, 8, 0, 9];
    const FINM = (k) => [30.2 + Math.floor(k / 10) * 0.6, laneC(k % 10) * 0.92], FINP = (k) => [36.6 + Math.floor(k / 10) * 0.62, laneC(LORD[k % 10]) * 0.92];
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
    // (stage C, the panel's M11: "1x" collided with "1.5x" and the needle crossed the count. The marks' words now stand outside the
    //  arc, the count under the dial, a caption over it; the dial shows only while it counts (time.3, time.6) and for its frosted ring)
    const gD = layer(t3 - 0.2, t8 - 0.2, "cut"), DX = 1636, DY = 318, DR = 112, ang = (n) => -135 + n * (270 / 3.6);
    const dg = svgEl("g", { transform: `translate(${DX},${DY})` }, gD);
    svgEl("circle", { cx: 0, cy: 0, r: DR + 50, class: "dial-bg" }, dg);
    svgEl("path", { d: `M ${(DR * Math.sin(-135 * Math.PI / 180)).toFixed(1)} ${(-DR * Math.cos(-135 * Math.PI / 180)).toFixed(1)} A ${DR} ${DR} 0 1 1 ${(DR * Math.sin(135 * Math.PI / 180)).toFixed(1)} ${(-DR * Math.cos(135 * Math.PI / 180)).toFixed(1)}`, class: "dial-arc" }, dg);
    [[1, "1×"], [F("w4_k"), "1.5×"], [2, "2×"], [3, "3×"]].forEach(([n, s]) => { const a = ang(n) * Math.PI / 180;
      svgEl("line", { x1: (DR - 14) * Math.sin(a), y1: -(DR - 14) * Math.cos(a), x2: (DR + 6) * Math.sin(a), y2: -(DR + 6) * Math.cos(a), class: "dial-tk" + (n === F("w4_k") ? " k" : "") }, dg);
      T(dg, (DR + 30) * Math.sin(a), -(DR + 30) * Math.cos(a) + 9, s, "dial-l" + (n === F("w4_k") ? " k" : ""), "middle"); });
    const ND = svgEl("line", { x1: 0, y1: 14, x2: 0, y2: -(DR - 22), class: "dial-n" }, dg); svgEl("circle", { cx: 0, cy: 0, r: 8, class: "dial-hub" }, dg);
    V.origin(ND, "0 0"); tl.set(ND, { rotation: ang(0) }, 0);
    SEG.forEach(([a, b, ta, tb]) => tl.fromTo(ND, { rotation: ang(a) }, { rotation: ang(b), duration: tb - ta, ease: "none", immediateRender: false }, ta));
    T(dg, 0, -(DR + 64), "trip time, in motorbike trips", "dial-cap", "middle");
    tl.fromTo(dg, { opacity: 0 }, { opacity: 1, duration: 0.4, immediateRender: false }, t3 - 0.1);
    svgEl("rect", { x: -150, y: DR + 66, width: 300, height: 44, rx: 12, class: "dial-cbg" }, dg);
    const CNT = T(dg, 0, DR + 96, "", "dial-c", "middle");
    [[tGo + 1.85, "every motorbike in"], [dialT(F("w4_k")) + 0.05, "bus or train in: " + N15 + " of 100"], [dialT(2) + 0.05, "bus or train in: " + N2 + " of 100"], [dialT(3) + 0.05, "bus or train in: " + N3 + " of 100"],
      [dialT(3.6) + 0.05, "bus or train in: " + NIN + " of 100"]].forEach(([t, s]) => tl.set(CNT, { textContent: s }, t));
    // (the panel's M11: the camera on the other side of the finish, the towers behind the pack, not in front of it)
    const CAMF = { tx: 34.2, ty: 0.9, tz: 0.4, dist: 19.5, az: -44, el: 25 };
    camU(t3 - 0.3, 2.0, CAMF, "power2.inOut");                                                                                         // at the finish, looking back
    // the three that keep up: teal vehicles where their lights arrive, each with a ring that pulses; "3%" on a solid card
    ARR.slice(0, N15).forEach(({ m }, j) => { const [x, z] = FINP(j), ta = dialT(m);
      const B = veh("bus", "teal", x + 0.5, z, t3, cEnd + 0.6, { s: 1.0 }); vOn(B, ta + 0.05, 0.3);
      const R = model("zonering", { x: x + 0.5, y: 0.03, z, r: 0.62, color: 0x7fe9ff, k: 0, on: 1, drop: 0 }, t3, t4 + 0.3);
      tl.to(R, { k: 1, duration: 0.5 }, ta + 0.1); tl.fromTo(R, { on: 1 }, { on: 0.55, duration: 0.45, ease: "sine.inOut", yoyo: true, repeat: 5, immediateRender: false }, ta + 0.6);
      tl.to(R, { k: 0, duration: 0.3 }, t4); });
    lab3("<b>" + Math.round(F("w4_pct")) + "%</b><em>within " + F("w4_k") + " times<br>the motorbike’s time, in the model</em>", FINP(0)[0] + 0.5, 0.9, FINP(0)[1], tOneHalf + 1.6, t4 - 0.1, "teal up plate solid", { w: 260, dy: -26 });
    credit(t3, t5 - 0.1, "The race: the study’s model of " + nf(F("model_trips")) + " commuter trips drawn from BPS’s 2023 flows, timed door to door by motorbike and by bus or train");
    // ── time.4 · back to the houses: 61 never left; a ring round each door: no bus or train within a 1.5 km walk, in the model ──
    const tRing = wx("time.4", "finds", -0.3);
    camU(t4 - 0.3, 2.2, { tx: -12, ty: 0.4, tz: 2.6, dist: 25, az: -10, el: 44 }, "power2.inOut");              // (the houses above the source strip)
    const STILL = ordR.slice(NIN);
    const RINGS6 = STILL.map((h, k) => { const H = HOUSES[h]; return model("zonering", { x: H.door[0] + 0.25, y: 0.03, z: H.door[2] + 0.15, r: 0.62, color: 0xa8b6c8, k: 0, on: 1, drop: 0 }, t4 - 0.2, cEnd + 0.6); });
    RINGS6.forEach((R, k) => tl.to(R, { k: 1, duration: 0.6, ease: "power1.inOut" }, tRing + (k % 20) * 0.04));
    lab3("no bus or train within reach, in the model: <b>" + Math.round(F("w4_noroute")) + "%</b><em>a walk of " + F("max_walk_km") + " km, or an ojek ride of " + F("ojek_max_km") + " km</em>", -12, 1.4, -6.2, tRing + 0.9, t5 + 0.4, "nmx up plate nw", { w: 620, dy: 46 });
    // ── time.5 · at one of the 39: an angkot pulls up, grey, outlined: not in the model; then four local buses, lit, pass one after
    //    another: the four services in the model, their names on a card ──
    const H5 = HOUSES[STILL.find((h) => HOUSES[h].r === 4 && HOUSES[h].c > 3 && HOUSES[h].c < 11) ?? STILL.find((h) => HOUSES[h].r === 4)], L5 = laneZ(4);
    const tAng = wx("time.5", "angkot,", -0.4), tFour = wx("time.5", "four", -0.4), tOSM = wx("time.5", "OpenStreetMap", -0.3), tLim = wx("time.5", "limit", -0.2);
    if (F("n_bus_services") !== 4 || F("bus_names").length !== 4) throw new Error("the model no longer has four local bus services");
    camU(t5 - 0.2, tAng - t5, { tx: H5.door[0] + 1.4, ty: 0.4, tz: L5 + 0.5, dist: 12, az: -14, el: 34 }, "power2.inOut");
    camU(tAng, t6 - tAng, { tx: H5.door[0] + 1.6, az: 14, el: 30, dist: 12.5 }, "sine.inOut");                                      // circling the house
    const AK = veh("van", "grey", H5.door[0] - 3.5, L5, t5, t6 + 0.2, { s: 1.5 }); vSet(AK, tAng - 0.1);
    tl.to(AK, { x: H5.door[0] + 0.4, duration: 1.0, ease: "power2.out" }, tAng);
    const AO = addU({ kind: "outline", x: H5.door[0] + 0.4, y: 0, z: L5, w: 1.5, h: 0.9, d: 0.75, on: 0, color: 0xb4c3d2 }, tAng, t6 + 0.2); tl.to(AO, { on: 0.9, duration: 0.4 }, tAng + 0.9);
    lab3("<b>angkot</b>, a shared minibus<em>not in the model</em>", H5.door[0] + 0.4, 1.0, L5, tAng + 0.6, t6, "nmx up plate grey", { w: 300, dy: -6 });
    const LB5 = [0, 1, 2, 3].map((k) => { const v = veh("bus", "teal", H5.door[0] - 7, L5 + 1.7, t5, t6 + 0.2, { s: 1.1 }); vSet(v, tFour + k * 0.28 - 0.1);
      tl.to(v, { x: H5.door[0] + 4.6 - k * 1.5, duration: 1.7, ease: "power2.out" }, tFour + k * 0.28); return v; });
    lab3("<b>four</b> local bus services<em>in the model</em>", H5.door[0] + 2.4, 0.85, L5 + 1.7, tFour + 1.5, t6, "teal nmx plate nw", { w: 300, dy: 150 });
    tag(scene(tLim - 0.2, t6 + 0.2, "cut"), "A limit of the model", F("bus_names").slice(0, 2).join(" · ") + "<br>" + F("bus_names").slice(2).join(" · ") + "<br>the local bus services OpenStreetMap maps", LX, 112, tOSM, t6, { cls: "plate", w: 820 });
    credit(t5 + 0.3, t6 - 0.1, "Local bus routes outside Jakarta: © OpenStreetMap contributors, read by the study");
    // ── time.6 · the dial runs on: by 2x 14 are in, by 3x 34, 5 more after; the 39 line up at the towers by their motorbikes ──
    const tTyp = wx("time.6", "typically", -0.3);
    camU(t6 - 0.3, 2.0, CAMF, "power2.inOut");
    const tTakes = wx("time.6", "It", -0.2), tSaved = wx("time.6", "saved", -0.4), tFare6 = wx("time.6", "fare.", -0.4), tIf = wx("time.6", "If", -0.2), t21 = wx("time.6", Math.round(F("w4_fastest")) + "", -0.3), tAns = wx("time.6", "answer", -0.2);
    tag(scene(tTyp - 0.2, tTakes + 0.3, "cut"), "Where the model finds a trip", "typically <b>" + p1(F("w4_p50")) + " times</b> the motorbike’s time", LX, 112, tTyp + 0.1, tTakes - 0.1, { cls: "plate", w: 520 });
    // an ojek at a door on "ojek": a clock for the time it saves, a coin for its fare; the model takes it only where the first is worth the second
    const HO = HOUSES[ordR.slice(N2, N3).find((h) => HOUSES[h].r === 4) ?? ordR[N2]], LO = laneZ(HO.r);
    const OJ6 = veh("ojek", "teal", HO.door[0] - 4, LO, t6, t7 + 0.2, { s: 1.5 }); vSet(OJ6, tTakes);
    tl.to(OJ6, { x: HO.door[0] + 0.2, duration: 1.0, ease: "power2.out" }, tTakes + 0.1);
    tl.to(OJ6, { x: HO.door[0] + 7, duration: 1.5, ease: "power1.in" }, tIf - 0.9);
    camU(tTakes, 1.3, { tx: HO.door[0] + 0.6, ty: 0.5, tz: LO, dist: 10.5, az: -12, el: 22 }, "power2.inOut");
    camU(tTakes + 1.3, tIf - tTakes - 1.5, { az: 4, dist: 10 }, "sine.inOut");
    const gO = layer(tSaved - 0.1, tIf + 0.2, "cut"), KO = clockFace(gO, 560, 730, 60);
    KO.set(7, 0, 0); KO.run(7, 7 + 15 / 60, tSaved, 1.0); tl.fromTo(KO.g, { opacity: 0 }, { opacity: 1, duration: 0.3, immediateRender: false }, tSaved - 0.1);
    T(gO, 560, 856, "the time saved", "clk-l", "middle");
    const CO6 = addU({ kind: "flow", pts: [[HO.door[0] + 2.2, 2.4, LO], [HO.door[0] + 2.2, 1.7, LO], [HO.door[0] + 2.2, 1.0, LO]], color: "amber", bead: "coin", n: 1, speed: 1.6, stopAt: 0.999, t: 0, on: 0 }, tFare6 - 0.2, tIf + 0.2);
    tl.fromTo(CO6, { t: 0 }, { t: 0.62, duration: 0.6, ease: "power2.in", immediateRender: false }, tFare6 - 0.1); tl.set(CO6, { on: 1 }, tFare6 - 0.1);
    lab3("the fare", HO.door[0] + 2.2, 0.5, LO, tFare6 + 0.3, tIf, "amber plate nmx nw", { w: 130, dy: 30 });
    tl.to(dg, { opacity: 0, duration: 0.4 }, tTakes - 0.2);
    // then the same race with an ojek whenever it is faster: back at the finish, the next thirteen lights brighten inside rings, 21 in all
    const NFST = Math.round(F("w4_fastest"));
    if (!(NFST > N15 && NFST <= NIN)) throw new Error("the fastest way's share no longer lies between the two");
    camU(tIf - 0.2, 1.8, CAMF, "power2.inOut");
    camU(tIf + 1.7, t7 - tIf - 2.2, { dist: 17.8, az: -40 }, "sine.inOut");
    // (thirteen more buses line up behind the eight, in the pale teal of "what if")
    for (let k = N15; k < NFST; k++) { const j = k - N15, v = veh("bus", "carCyan", FINP(0)[0] + 0.5 + 1.4 * (1 + Math.floor(j / 8)), laneC(LORD[j % 8]) * 0.92, tIf, t7 + 0.4, { s: 1.0 });
      vOn(v, t21 + j * 0.06, 0.3); vOff(v, t7 - 0.1, 0.3); }
    tag(scene(tIf - 0.2, t7, "cut"), "An ojek whenever it is faster", "<b>" + NFST + "%</b> within " + F("w4_k") + " times the motorbike’s time, not " + Math.round(F("w4_pct")) + "%", LX, 112, t21 + 0.2, t7 - 0.2, { cls: "plate", w: 640 });
    tag(scene(tAns - 0.2, t7, "cut"), "", "the answer would become: <b>for some trips</b>", LX, 224, tAns + 0.4, t7 - 0.2, { cls: "plate", w: 560 });
    // ── time.7 · two rows of lit bars: the model's commute times and BPS's, in five bands; the first band short; a frosted ring
    //    closes over the dial; on "no one's own trip" the hundred dim together ──
    const BANDS = F("t5_bands").map((b, i) => [bandId(b), bandSay(b, i === 0 ? " min" : "")]);
    // (each band a pair side by side: the model's bar, white, then BPS's, blue; read from the south, over the road)
    const KB7 = 0.075, BX7 = (i) => 18.6 + i * 2.4, BZm = -8.4, BZb = -8.4;
    // (stage C, the panel's M12: the model's bars in the frosted grey of "rough", the survey's in a calm slate, never blue; the first
    //  band's two values labelled and the gap between them glowing on the model's bar; the other bands dimmed)
    const MB = cols3({ vals: BANDS.map(([b]) => F("t5m_" + b)), x: BX7(0) - 0.47, dx: 2.4, z: BZm, w: 0.8, K: KB7, style: "rkSteel" }, t7 - 0.3, t8 + 0.4);
    const BB = cols3({ vals: BANDS.map(([b]) => F("t5b_" + b)), x: BX7(0) + 0.47, dx: 2.4, z: BZb, w: 0.8, K: KB7, style: "slate" }, t7 - 0.3, t8 + 0.4);
    if (!(F("t5m_lt30") < F("t5b_lt30"))) throw new Error("the time test's first band no longer runs short");
    const GAP7 = addU({ kind: "bars", x: 0, y: 0, z: 0, bars: [{ x: BX7(0) - 0.47, z: BZm, w: 0.82, d: 0.82, h: F("t5m_lt30") * KB7, style: "rkSteel", grow: 0, band: [F("t5m_lt30") * KB7, F("t5b_lt30") * KB7] }] }, t7 - 0.3, t8 + 0.4);
    const tSet = wx("time.7", "set", -0.2), tShort = wx("time.7", "short", -0.3), tRough = wx("time.7", "rough,", -0.2), tOwn = wx("time.7", "one's", -0.3);
    BANDS.forEach((_, i) => { MB.rise(i, tSet + i * 0.12, 0.7); BB.rise(i, tSet + 0.3 + i * 0.12, 0.7); });
    const tB7 = tRough - 0.3;
    BANDS.forEach(([b, s], i) => lab3(s, BX7(i), 0.05, BZm + 0.7, tSet + 0.4, tB7, "nmx small", { w: 150, dy: 6 }));
    tag(scene(tSet, tB7 + 0.2, "cut"), "Time to work, share of commutes", "<span class='krow'><i class='sw white'></i>the model</span><span class='krow'><i class='sw slate'></i>BPS’s survey</span>",
      LX, 112, tSet + 0.3, tB7, { cls: "plate key", w: 460 });
    tl.set(GAP7.bars[0], { grow: 1 }, tShort); tl.set(MB.P.bars[0], { grow: 0 }, tShort);
    for (let i = 1; i < BANDS.length; i++) { tl.set(MB.P.bars[i], { style: "dim" }, tShort + 0.1); tl.set(BB.P.bars[i], { style: "dim" }, tShort + 0.1); }
    lab3("the model <b>" + p1(F("t5m_lt30")) + "%</b>", BX7(0) - 0.47, F("t5m_lt30") * KB7, BZm, tShort + 0.2, tB7, "plate nmx nw", { w: 190, dx: -206, dy: 6 });
    lab3("BPS <b>" + p1(F("t5b_lt30")) + "%</b>", BX7(0) + 0.47, F("t5b_lt30") * KB7 + 0.1, BZb, tShort + 0.4, tB7, "up plate nmx nw", { w: 140, dx: 6, dy: -4 });
    lab3("the gap", BX7(0) - 0.47, F("t5b_lt30") * KB7, BZm, tShort + 0.6, tB7, "plate nmx nw", { w: 110, dx: -126, dy: -46 });
    camU(t7 - 0.3, 2.0, { tx: BX7(2), ty: 1.2, tz: BZm, dist: 15, az: -4, el: 12 }, "power2.inOut");                                   // from the south, over the road
    tl.to(MB.P.bars.concat(BB.P.bars, GAP7.bars), { grow: 0, duration: 0.4, ease: "power2.in" }, tB7 + 0.2);
    // the frosted ring over the dial, "rough"
    const FR = svgEl("circle", { cx: 0, cy: 0, r: DR + 30, class: "frost-ring", "stroke-dasharray": "0 1000" }, dg);
    const FRL = T(dg, -(DR + 44), 10, "rough", "frost-l", "end");
    tl.set(FRL, { opacity: 0 }, 0);
    tl.to(FR, { attr: { "stroke-dasharray": `${(2 * Math.PI * (DR + 30)).toFixed(0)} 1000` }, duration: 0.9, ease: "power2.inOut" }, tRough - 0.3);
    tl.to(FRL, { opacity: 1, duration: 0.4 }, tRough + 0.3);
    // (the panel's S11: the dial only while it counts and for its frosted ring; not over time.4, time.5 or the bars of time.7)
    tl.to(dg, { opacity: 0, duration: 0.4 }, t4 + 0.1); tl.to(dg, { opacity: 1, duration: 0.4 }, t6 - 0.3);
    tl.to(dg, { opacity: 1, duration: 0.4 }, tRough - 0.6);
    camU(tRough - 0.4, t8 - tRough + 0.2, Object.assign({}, CAMF, { dist: 17 }), "power2.inOut");                      // back to the hundred
    tl.to(PT, { on: 0.3, duration: 0.6 }, tOwn);
    tag(scene(tOwn - 0.2, t8, "cut"), "", "no one’s own trip", LX, 112, tOwn, t8 - 0.2, { cls: "plate", w: 380 });
    credit(t7, t8 - 0.2, "Trips by time to work: the model against " + D.credits.bps + ", Table 20 (each band had to be within 7 points)");
    // ── time.8 · In short: the 3 arrived, the 61 at home inside their rings; the fourth lamp lights amber inside its frosted ring ──
    inShort("time.8", cEnd - 0.2);
    const tNo8 = wx("time.8", "no,", -0.1), tFail8 = wx("time.8", "failed", -0.1);
    tl.to(PT, { on: 0.55, duration: 0.4 }, t8 - 0.4);
    // (stage C: lower and level with the lamps, so the gantry stands in the middle of the frame and "rough" clear of the subtitles)
    camU(t8 - 0.3, 2.0, { tx: 5, ty: 3.0, tz: -1.5, dist: 25, az: 78, el: 5 }, "power2.inOut");
    camU(t8 + 1.75, cEnd - t8 - 2.2, { az: 74, dist: 24.5 }, "sine.inOut");
    lampLit(3, tNo8); frostOn(3, tFail8);
    lab3("speed: <b>no</b><em>by a model that failed its test</em>", GX + 0.3, GH + 0.6, GZ[3], tNo8 + 0.2, cEnd + 0.6, "amber up plate nmx", { w: 260, dy: -6 });
    roughLab(3, tFail8 + 0.6, cEnd + 0.6);
    // (stage C, the panel's M2 and every reviewer: the 61 with its condition, time.4's own words; of the hundred)
    // (on cards under the In short: the gantry fills the middle of the frame, the houses and their rings beyond it)
    const m8 = scene(t8 + 0.4, cEnd - 0.2, "cut");
    tag(m8, "", "<b>" + Math.round(F("w4_pct")) + "</b> of the hundred within " + F("w4_k") + " times the motorbike’s time", LX, 160, t8 + 1.0, cEnd - 0.4, { cls: "plate nw", w: 900 });
    tag(m8, "", "<b>" + Math.round(F("w4_noroute")) + "</b> of the hundred: no bus or train within reach, in the model", LX, 222, t8 + 1.4, cEnd - 0.4, { cls: "plate nw", w: 900 });
    // the race ends with the chapter: its pieces go as the next begins
    tl.to(PT, { on: 0, duration: 0.4 }, cEnd + 0.2); RM.forEach((v) => vOff(v, cEnd + 0.2, 0.3)); RINGS6.forEach((R) => tl.to(R, { k: 0, duration: 0.3 }, cEnd + 0.2));
  }
