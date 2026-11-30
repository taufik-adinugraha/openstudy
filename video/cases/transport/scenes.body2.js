  // ═════════════ 2 · one morning ═════════════
  // Dawn over the map: a clock at 5:00, BPS's survey named. One light crosses from Depok into South Jakarta, the line it crosses
  // glowing (a commuter); a light inside one tile stays dim (not counted); Bogor city and Bogor regency light (regency). The clock
  // runs to seven, the lights of the commute stream into Jakarta (each 2,500 people, as the page's map draws them), a ring round
  // the clock fills. The camera drops to the road: the hundred houses' vehicles roll out, 79 amber, then 20 teal and 1 grey, and
  // form up in ten rows under the gantry (the In short). One motorbike to the front: 2019's split; the first lamp flickers.
  {
    const c0 = BEG("commute"), t1 = at("commute.1"), t2 = at("commute.2"), t3 = at("commute.3"), t4 = at("commute.4"), t5 = at("commute.5");
    const t6 = at("commute.6"), t7 = at("commute.7"), cEnd = END("commute");
    const JX = 106.84;
    chapKick("commute", t1 + 0.4);
    // ── commute.1 · dawn over the relief map; a clock at 5:00; BPS's survey; windows light across the tiles; a slow circle ──
    camR(c0 + 0.2, t2 - c0, { camLon: JX + 0.22, camLat: -7.12, camAlt: 0.62, tgtLon: JX, tgtLat: -6.34 }, "sine.inOut");
    tl.to(RL, { night: 0.42, borders: 0.85, duration: 5, ease: "sine.inOut" }, c0 + 0.4);
    const gK = layer(t1 - 0.4, t4 - 0.2, "cut"), CK = clockFace(gK, 1680, 560, 62);
    CK.set(5, 0, 0); tl.fromTo(CK.g, { opacity: 0 }, { opacity: 1, duration: 0.5, immediateRender: false }, t1 - 0.3);
    const CKT = T(gK, 1680, 682, "5:00", "clk-t", "middle");
    const m1 = scene(t1, t3 - 0.1, "cut");
    tag(m1, "BPS · Statistics Indonesia", "commuter survey, " + F("survey"), LX, 112, wx("commute.1", "BPS,", -0.1), t2 + 0.2, { cls: "plate", w: 520 });
    credit(t1 + 0.3, t4 - 0.3, D.credits.bps + " · " + D.credits.map);
    // ── commute.2 · a commuter: one light from a house in Depok into South Jakarta, the line it crosses glowing; a light inside
    //    one tile stays dim (not counted); on "A regency" Bogor city and Bogor regency light ──
    const DP = UN["Kota Depok"], SJ = UN["Jakarta Selatan"], EJ = UN["Jakarta Timur"], tCr = wx("commute.2", "crosses", -0.2), tReg = wx("commute.2", "regency", -0.3, 2);
    camR(t2, tReg - t2 - 0.2, { camLon: SJ.lon + 0.52, camLat: -6.62, camAlt: 0.30, tgtLon: SJ.lon - 0.02, tgtLat: -6.33 }, "sine.inOut");
    const C2 = arc("c2-one", DP.lon - 0.02, DP.lat - 0.03, SJ.lon - 0.01, SJ.lat + 0.02, { lift: 0.01, r: 0.0026, color: 0xbff4ff });
    tl.to(C2, { k: 1, duration: 1.6, ease: "power1.inOut" }, tCr);
    // (B1 fix: a light, translucent highlight, the map and its lights showing through; the borders of the two glow faintly)
    tl.set(RL, { hot: ["Kota Depok", "Jakarta Selatan"] }, tCr - 0.05); tl.to(RL, { hotK: 0.1, duration: 0.5 }, tCr + 1.0);
    heatOn(tCr + 1.0, "c2-cross", { "Kota Depok": [215, 236, 248, 0.34], "Jakarta Selatan": [215, 236, 248, 0.34] }, 0.5);
    const C2b = arc("c2-in", EJ.lon - 0.03, EJ.lat + 0.03, EJ.lon + 0.025, EJ.lat - 0.01, { lift: 0.006, r: 0.0018, color: 0x8a99ad });
    tl.to(C2b, { k: 1, duration: 1.0 }, wx("commute.2", "work", -0.2));
    const m2 = scene(t2, t3 + 0.2, "cut");
    tag(m2, "A commuter", "crosses into another city or regency, every day", LX, 112, tCr + 0.2, tReg - 0.2, { cls: "plate", w: 600 });
    place("not counted", EJ.lon + 0.03, EJ.lat - 0.01, wx("commute.2", "school.", -0.4), tReg, { cls: "plate grey tl", w: 200, dx: 16, alt: 0.006 });
    tl.to([C2, C2b], { k: 0, duration: 0.5 }, tReg - 0.2); tl.to(RL, { hotK: 0, duration: 0.3 }, tReg - 0.2); heatOff(tReg - 0.2, 0.3);
    const BC = UN["Kota Bogor"], BR = UN["Bogor"];
    camR(tReg - 0.2, t3 - tReg + 0.4, { camLon: BC.lon + 0.06, camLat: -7.18, camAlt: 0.38, tgtLon: BC.lon - 0.02, tgtLat: -6.56 }, "sine.inOut");
    // (B1 fix: the regency was an opaque ochre wash; now a light warm glow over the regency and a paler, brighter one over the
    //  city, so the satellite map and the lights show through and the two read apart; their borders glow faintly)
    tl.set(RL, { hot: ["Kota Bogor", "Bogor"] }, tReg + 0.15); tl.to(RL, { hotK: 0.08, duration: 0.5 }, tReg + 0.2);
    heatOn(tReg + 0.2, "c2-bogor", { Bogor: [255, 222, 168, 0.13], "Kota Bogor": [205, 242, 255, 0.42] }, 0.5);
    place("Bogor <b>city</b>", BC.lon, BC.lat, tReg + 0.3, t3 + 0.1, { cls: "plate mid", w: 180, dx: -90, dy: -40, alt: 0.006 });
    place("Bogor <b>regency</b>", BR.lon - 0.12, BR.lat - 0.04, tReg + 0.5, t3 + 0.1, { cls: "plate mid", w: 220, dx: -110, dy: -40, alt: 0.006 });
    tag(m2, "Regency (kabupaten)", "a district at the same level as a city", LX, 112, tReg + 0.25, t3 + 0.1, { cls: "plate", w: 560 });
    tl.to(RL, { hotK: 0, duration: 0.4 }, t3 - 0.1); heatOff(t3 - 0.1);
    // ── commute.3 · the clock runs from 5:00 to 7:00; the lights of the commute stream into Jakarta, each 2,500 people; a ring
    //    round the clock fills to 52%; the four names around Jakarta light their letters, BO · DE · TA · BEK ──
    const tSev = wx("commute.3", "seven", -0.3), tLeft = wx("commute.3", "left", 0), JK = D.units.filter((u) => u.jakarta).map((u) => u.code);
    camR(t3 - 0.2, t4 - t3, { camLon: JX + 0.06, camLat: -7.1, camAlt: 0.58, tgtLon: JX, tgtLat: -6.3 }, "sine.inOut");
    CK.run(5, 7, tSev, 3.2); CK.ring(F("before7_pct") / 100, tSev + 0.4, 2.8);
    [["5:00", 0], ["5:30", 0.8], ["6:00", 1.6], ["6:30", 2.4], ["7:00", 3.2]].forEach(([s, d]) => tl.set(CKT, { textContent: s }, tSev + d));
    const CKL = T(gK, 1680, 722, Math.round(F("before7_pct")) + "% have left home", "clk-l", "middle");
    tl.set(CKL, { opacity: 0 }, 0); tl.to(CKL, { opacity: 1, duration: 0.4 }, tLeft);
    // the stream: each of the flows from the cities and regencies around Jakarta into Jakarta, as lights of 2,500 people (the
    // page's own dot) spread along its line; they light in order of how far along they are, so the lights run in
    const IN = D.flows.filter((f) => !UN[f.from].jakarta && UN[f.to].jakarta), rS = V.rng(23), P = [];
    IN.forEach((f) => { const m = Math.round(f.n / F("dot")), dx = f.lon1 - f.lon0, dy = f.lat1 - f.lat0, L = Math.hypot(dx, dy);
      for (let j = 0; j < m; j++) { const u = (j + 0.5) / m, side = (rS() - 0.5) * 0.012;
        P.push([u + rS() * 0.18, f.lon0 + dx * u - (dy / L) * side, f.lat0 + dy * u + (dx / L) * side]); } });
    const NIN = IN.reduce((a, f) => a + f.n, 0);
    if (Math.abs(NIN - F("into_jakarta")) > 1) throw new Error("the flows into Jakarta no longer add up to the record's total");
    SPK.pts = P.sort((a, b) => a[0] - b[0]).map((p) => [p[1], p[2]]);
    tl.set(SPK, { n: 0, k: 1 }, t3 - 0.1); tl.to(SPK, { n: SPK.pts.length, duration: 3.6, ease: "none" }, tSev + 0.1);
    tl.to(SPK, { k: 0, duration: 0.5 }, t4 + 0.6);
    // (the lines they run along, faint, and the city's own lights dimmed, so the stream stands out)
    IN.filter((f) => f.n >= 20000).forEach((f, i) => { const A = arc("c3-" + i, f.lon0, f.lat0, f.lon1, f.lat1, { lift: 0.004, r: 0.0011, color: 0x3aa8c4 });
      tl.to(A, { k: 1, duration: 0.8 }, tSev - 0.2 + i * 0.04); tl.to(A, { k: 0, duration: 0.5 }, t4 + 0.4); });
    tl.to(RL, { lightsK: 0.45, duration: 0.8 }, tSev - 0.4); tl.to(RL, { lightsK: 1, duration: 0.8 }, t4);
    const m3 = scene(t3, t4 + 0.4, "cut");
    tag(m3, "Into Jakarta from around it", "<b>" + (F("into_jakarta") / 1e6).toFixed(1) + " million</b> a day<em>each light: " + nf(F("dot")) + " people</em>", LX, 112, tSev + 0.6, t4 + 0.2, { cls: "plate", w: 520 });
    const BDTB = { Bogor: ["<b>Bo</b>gor", 0.1], "Kota Depok": ["<b>De</b>pok", 0], Tangerang: ["<b>Ta</b>ngerang", 0], Bekasi: ["<b>Bek</b>asi", 0] };
    Object.entries(BDTB).forEach(([c, [h, dl]]) => unitName(c, tSev + 0.8, t4 + 0.3, { html: h, cls: "bdtb", dlat: dl }));
    JK.forEach((c, i) => unitName(c, tSev + 0.5 + i * 0.05, t4 + 0.3, { cls: "dim" }));

    // ── commute.4 · the camera drops to the road: the hundred houses' doors open and 79 vehicles roll out, amber, and form up
    //    under the gantry ──
    const tDrop = t4 - 0.1, tCut = t4 + 1.0, t79 = wx("commute.4", "79", -0.2);
    camR(tDrop, tCut - tDrop, { camLon: DP.lon, camLat: DP.lat - 0.03, camAlt: 0.015, tgtLon: DP.lon, tgtLat: DP.lat + 0.001 }, "power2.in");
    tl.to(gK, { opacity: 0, duration: 0.4 }, tDrop);
    reliefOff(tCut + 0.05, 0.3);
    veilLight(tCut, { k: 0.7, in: 0.3, out: 0.5 });
    studioOn(tCut, { tx: -12, ty: 0, tz: 0.6, dist: 26, az: 4, el: 82, night: 0.45 }, 0.35);
    VROWS.forEach((it) => tl.set(it, { lit: 1 }, tCut));
    HUN.forEach((v) => { home(v, tCut - 0.06); vSet(v.it, tCut - 0.05); });
    gantrySet(tCut - 0.05);
    camU(tCut + 0.1, t79 - tCut, { tx: -9, ty: 0.4, tz: 0.8, dist: 22, az: -18, el: 34 }, "power2.inOut");
    camU(t79 + 0.1, t5 - t79 + 1.0, { tx: 2.5, ty: 0.4, tz: 0.4, dist: 24, az: -10, el: 32 }, "sine.inOut");
    const OWN = HUN.filter((v) => v.col === "amber"), PUB = HUN.filter((v) => v.col !== "amber");
    // (east first, so no vehicle drives through one still at its door)
    OWN.slice().sort((a, b) => b.H.c - a.H.c || a.H.r - b.H.r).forEach((v, k) => leave(v, t79 + 0.15 + k * 0.03, 2.6 + (19 - v.H.c) * 0.04));
    const tFormed = t79 + 0.15 + OWN.length * 0.03 + 2.6;
    lab3("own motorbike or car<b>" + Math.round(F("private_pct")) + "%</b>", slotX(6), 0.4, laneC(0) - 1.0, t79 + 1.6, t6 - 0.2, "amber up plate", { w: 300, dy: -10 });
    // ── commute.5 · twenty more roll out in teal (buses, taxis, ojek with an app pin), a train passes on the line beside the road;
    //    one bicycle last, grey ──
    const tPT = wx("commute.5", "public", -0.3), tOj = wx("commute.5", "ojek,", -0.2), tBk = wx("commute.5", "taxi.", 0);
    PUB.filter((v) => v.col === "teal").sort((a, b) => b.H.c - a.H.c || a.H.r - b.H.r).forEach((v, k) => leave(v, Math.max(tPT, tFormed - 0.6) + k * 0.06, 2.4 + (19 - v.H.c) * 0.04));
    const BIKE = PUB.find((v) => v.col === "grey"); leave(BIKE, tBk - 0.6, 3.0);
    const TR5 = train(-14, RAILZ, 5, "cyan", t5, t6 + 0.4, { pant: true }); vSet(TR5, t5);
    tl.fromTo(TR5, { x: -14 }, { x: 30, duration: t6 - t5 + 0.4, ease: "none", immediateRender: false }, t5);
    lab3("public transport<b>" + p1(F("public_pct")) + "%</b><em>taxis and ojek included</em>", slotX(1), 0.4, laneC(0) - 1.0, tPT + 1.4, t6 - 0.2, "teal up plate", { w: 300, dy: -10 });
    const m5 = scene(tOj - 0.3, t6, "cut");
    tag(m5, "Ojek", "a motorbike taxi", LX, 112, tOj - 0.1, t6 - 0.2, { cls: "plate", w: 380 });
    credit(t4 + 1.4, t6 - 0.3, "Main way to work or school, " + F("survey_year") + ": " + D.credits.bps + ", Table 27 · each colour's vehicles are illustration");
    // ── commute.6 · In short: the hundred from above, in ten rows: 79 amber, 20 teal, 1 grey; a slow circle, then a hold ──
    inShort("commute.6", t7 - 0.2);
    camU(t6 - 0.3, 2.2, { tx: slotX(4.5), ty: 0, tz: 0.6, dist: 25, az: -8, el: 58 }, "power2.inOut");
    camU(t6 + 1.95, t7 - t6 - 2.4, { az: 8, el: 56, dist: 24.5 }, "sine.inOut");
    lab3("<b>" + Math.round(F("private_pct")) + "</b>own motorbike or car", slotX(5.5), 0.2, laneC(0) - 1.1, t6 + 2.1, t7 - 0.3, "amber up plate", { w: 300, dy: -6 });
    lab3("<b>" + Math.round(F("public_pct")) + "</b>public transport", slotX(1), 0.2, laneC(0) - 1.1, t6 + 2.3, t7 - 0.3, "teal up plate", { w: 220, dy: -6 });
    lab3("<b>" + (HN - Math.round(F("private_pct")) - Math.round(F("public_pct"))) + "</b>walking, cycling or other", BIKE.sx, 0.2, BIKE.sz + 0.9, t6 + 2.5, t7 - 0.3, "grey plate", { w: 300, dx: 30, dy: -120 });
    // ── commute.7 · one amber motorbike rolls to the front, its headlight brightening; 2019's split, motorbike against car; on
    //    "the first test" the camera turns to the gantry and the first lamp flickers ──
    const tTwo = wx("commute.7", "Two", 0), tVeh = wx("commute.7", "vehicle", -0.2), tBut = wx("commute.7", "But", -0.2), tFirst = tBut + 1.5;
    const MO = OWN.filter((v) => v.kind === "moto").sort((a, b) => b.sx - a.sx || Math.abs(a.sz) - Math.abs(b.sz))[0];
    camU(t7 - 0.2, tBut - t7 + 0.1, { tx: MO.sx + 1.6, ty: 0.4, tz: MO.sz, dist: 9, az: -58, el: 14 }, "power2.inOut");
    tl.to(MO.it, { x: MO.sx + 2.2, duration: 1.6, ease: "power2.inOut" }, tTwo);
    const HL = spot(MO.sx + 2.2 + 0.32, 0.22, MO.sz, tTwo, cEnd, { size: 2.6, color: 0xfff1d6, seed: 9 });
    tl.to(HL, { on: 1, duration: 0.6 }, tTwo + 1.5);
    board(["2019: THE LAST COUNT THAT SEPARATES THEM"], { x: MO.sx + 3.0, y: 0.05, z: MO.sz - 1.5, w: 4.2, h: 0.42, rot: -58, tilt: 14, bg: "#1A160C", fg: "#FFC46A", drop: 1.2 }, tVeh, tBut + 0.4);
    lab3("motorbike <b>" + Math.round(F("moto_2019_pct")) + "%</b> · car <b>" + Math.round(F("car_2019_pct")) + "%</b><em>of commuters, BPS, 2019</em>", MO.sx + 3.0, 0.8, MO.sz - 1.5,
      tVeh + 0.5, tBut + 0.4, "amber up plate nmx", { w: 330, dy: -12 });
    credit(tVeh, tBut + 0.3, "Main mode, 2019: BPS, Statistik Komuter Jabodetabek 2019, Table 27");
    camU(tBut, 1.5, CAMG, "power2.inOut");
    lampPoint(0, tFirst + 0.1, cEnd + 0.9);                                      // (B1 fix: a neutral white light, not teal)
    lampName(0, tFirst - 0.2, cEnd + 1.0);
  }
