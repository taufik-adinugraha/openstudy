  // ═════════════ 1 · the question ═════════════
  // Greater Jakarta in relief before dawn, its lights where people live coming on from the west; the four questions type into a
  // frosted search box (two lights pull out side by side on one road, a road of tail lights stands still under a clock's hand).
  // The premise: the thirteen tiles outlined and named, lines of light from where people live to where they work or study. The
  // dive to one street, which becomes the road: the hundred houses, the towers, the gantry of five dark lamps, named one by one,
  // "set before measuring". Three glimpses that hold back their key (the station, its gates and a bar past its 2019 outline, the
  // staircase rising into the dark; the hundred setting off, the motorbikes in, a handful of bus and train lights, most lights
  // not moved; a Sunday road, a veil and motes over the skyline, one thinning). The promise: the search box over the map, the
  // five lamps under it, a pin on one tile.
  {
    const tBox = at("hook.5", 0.15);
    const JX = 106.84, JY = -6.30;                                         // where the camera looks: Greater Jakarta's middle
    // (the camera looks a little west of the middle, so the city sits right of the search box and the two roads show)
    reliefOn(0, { camLon: JX - 0.2, camLat: -7.05, camAlt: 0.34, tgtLon: JX - 0.16, tgtLat: -6.22, fov: 34, night: 0.86, lightsK: 0.8, sweepLon: 106.0 }, 1.4);
    camR(0.2, tBox, { camLon: JX - 0.16, camLat: -6.98, camAlt: 0.30, tgtLon: JX - 0.13, tgtLat: -6.24 }, "sine.inOut");
    tl.to(RL, { sweepLon: 108.6, duration: 9.0, ease: "sine.inOut" }, 1.4);           // the first windows light, west to east
    tl.to(RL, { night: 0.8, duration: 6, ease: "sine.inOut" }, 6);
    const mq = scene(0, tBox + 0.4, "cut");
    on(box(mq, "madeline", MADE, LX, 96, 900), 0.5, tBox);
    searchAsk(mq, ["hook.1", "hook.2", "hook.3", "hook.4"], { x: LX, y: 170, w: 1080, size: 34, label: "What people ask", out: tBox });
    // hook.2: on one road into the city, a motorbike's light and a bus's lights pull out side by side
    const tMo = wx("hook.2", "motorbike?", -0.9), D0 = UN["Kota Depok"], S0 = UN["Jakarta Selatan"], BK = UN["Kota Bekasi"], EJ0 = UN["Jakarta Timur"];
    const A2 = arc("h2-moto", BK.lon, BK.lat - 0.005, EJ0.lon, EJ0.lat - 0.005, { lift: 0.008, r: 0.003, color: 0xffb547 });
    const B2 = arc("h2-bus", BK.lon, BK.lat + 0.005, EJ0.lon, EJ0.lat + 0.005, { lift: 0.008, r: 0.0034, color: 0x35c6e0 });
    tl.to(A2, { k: 1, duration: 1.6, ease: "power1.inOut" }, tMo); tl.to(B2, { k: 1, duration: 2.1, ease: "power1.inOut" }, tMo + 0.15);
    tl.to([A2, B2], { k: 0, duration: 0.5 }, at("hook.4", 0.4));
    // hook.4: a road of tail lights into the city, standing still, and a clock's hand sweeping over it
    const tJam = wx("hook.4", "jams", -0.4), B1 = UN["Bekasi"], E1 = UN["Kota Bekasi"];
    const J4 = arc("h4-jam", B1.lon, B1.lat + 0.02, E1.lon + 0.01, E1.lat + 0.01, { lift: 0.006, r: 0.004, color: 0xff9a3c });
    tl.to(J4, { k: 1, duration: 0.6, ease: "power2.out" }, tJam);
    tl.to(J4, { k: 0, duration: 0.5 }, tBox + 0.2);
    const g4 = layer(tJam - 0.1, tBox, "cut"), K4 = clockFace(g4, 1640, 640, 54, tJam, tBox);
    K4.set(5, 0, 0); K4.run(5, 6, tJam + 0.2, 1.8);
    tl.fromTo(K4.g, { opacity: 0 }, { opacity: 1, duration: 0.3 }, tJam);

    // ── hook.5 · the premise: the thirteen tiles outlined and named; on "4.4" lines of light from where people live to where
    //    they work or study, each as wide as the number who make the trip; the camera rises to hold all thirteen ──
    const t5 = at("hook.5"), tCity = wx("hook.5", "cities", -0.2), t44 = wx("hook.5", "4.4", -0.1), t6 = at("hook.6");
    camR(tBox, t44 - tBox, { camLon: JX + 0.02, camLat: -7.24, camAlt: 0.62, tgtLon: JX, tgtLat: -6.40, fov: 34 }, "power2.inOut");
    camR(t44, t6 - t44 + 0.2, { camLon: JX + 0.04, camLat: -7.2, camAlt: 0.72, tgtLon: JX + 0.01, tgtLat: -6.41 }, "sine.inOut");
    tl.to(RL, { borders: 1, duration: 0.8, ease: "power2.out" }, tCity);
    tl.to(RL, { night: 0.6, duration: 3, ease: "sine.inOut" }, t5);
    D.units.forEach((u, i) => unitName(u.code, tCity + 0.05 * i, t6 + 0.4));
    const FLW = D.flows.filter((f) => f.n >= 30000), NMAX = D.flows[0].n;
    FLW.forEach((f, i) => { const d = Math.hypot(f.lon1 - f.lon0, f.lat1 - f.lat0);
      const A = arc("flow-" + i, f.lon0, f.lat0, f.lon1, f.lat1, { lift: d * 0.16, r: 0.0009 + 0.0034 * Math.sqrt(f.n / NMAX), color: i === 0 ? 0x9fe9ff : 0x3aa8c4 });
      tl.to(A, { k: 1, duration: 1.1, ease: "power2.out" }, t44 + 0.25 + i * 0.07);
      tl.to(A, { k: 0, duration: 0.6 }, t6 + 0.2); });
    const m5 = scene(t44 - 0.2, t6 + 0.4, "cut");
    tag(m5, "Commuters, every day", "<b>" + (F("commuters") / 1e6).toFixed(1) + " million</b><em>cross into another city or regency for work or school · BPS, " + F("survey_year") + "</em>",
      LX, 112, t44 + 0.2, t6 + 0.2, { cls: "big plate", w: 560 });
    credit(tCity + 0.3, t6 + 0.2, "Commuters: " + D.credits.bps + " · " + D.credits.map);
    // the widest line: Depok to South Jakarta, named once it is drawn
    place("<small>the largest flow</small>" + F("largest_from") + " to " + F("largest_to"), (FLW[0].lon0 + FLW[0].lon1) / 2, (FLW[0].lat0 + FLW[0].lat1) / 2,
      t44 + 1.6, t6 + 0.2, { cls: "plate tl", w: 300, dx: 120, dy: 24, alt: 0.012 });

    // ── hook.6 · the dive to one street, which becomes the road on the studio floor: the hundred houses, the highway, the towers;
    //    the gantry rises with five dark lamps, each named as it is said; a sealed card under it, "set before measuring" ──
    const tDive = t6 + 0.1, tCut = t6 + 1.45, t7 = at("hook.7", 0.3);
    camR(tDive, tCut - tDive, { camLon: S0.lon + 0.01, camLat: S0.lat - 0.02, camAlt: 0.012, tgtLon: S0.lon + 0.01, tgtLat: S0.lat + 0.0005 }, "power2.in");
    reliefOff(tCut + 0.05, 0.3);
    veilLight(tCut, { k: 0.75, in: 0.3, out: 0.55 });
    studioOn(tCut, { tx: 6, ty: 0, tz: 0.4, dist: 32, az: -6, el: 84, night: 0.45 }, 0.35);
    VROWS.forEach((it) => tl.set(it, { lit: 1 }, tCut));
    HUN.forEach((v) => { home(v, tCut - 0.05); vSet(v.it, tCut - 0.04); });
    const tAny = wx("hook.6", "any:", 0), tRid = wx("hook.6", "riders,", -0.15), tSh = wx("hook.6", "share", -0.1), tWk = wx("hook.6", "walk,", -0.35);
    const tSp = wx("hook.6", "speed", -0.1), tCo = wx("hook.6", "cost.", -0.1);
    camU(tCut + 0.1, tAny - tCut - 0.3, { tx: 9, ty: 1.0, tz: 0.6, dist: 48, az: -26, el: 30 }, "power2.inOut");           // the whole street: houses, gantry, towers
    camU(tAny - 0.15, tCo - tAny + 0.7, CAMG, "sine.inOut");                                                            // the gantry, its lamps left to right
    gantryRise(tAny - 0.9, 1.2);
    LAMP.forEach((L, i) => tl.to(L.W, { on: WK, duration: 0.6 }, tAny + 0.2 + i * 0.12));                  // the lamps, waiting to light
    [tRid, tSh, tWk, tSp, tCo].forEach((t, i) => lampName(i, t, t7 - 0.35));
    const CARD = board(["SET BEFORE MEASURING"], { x: GX + 0.26, y: GH + 0.27, z: 0, w: 4.6, h: 0.36, depth: 0.06, rot: 90, tilt: 0, bg: "#0E1A24", fg: "#9FE9FF", drop: 0.9 }, tCo + 0.5, t7);
    credit(tCut + 0.6, t7 - 0.25, "The five tests and their wordings: the study's plan, written before any result (October 2026)");
    studioOff(t7, 0.3);
    gantrySet(t7);

    // ── hook.7 · the glimpse of chapters 3 and 4: a train and a bus pull into the station; beads of light pass its gates; a lit bar
    //    rises past its glass outline of 2019; on "asks for more" a staircase of light rises behind into the dark, toward a far
    //    platform; the shot leaves before any share is shown ──
    const t8 = at("hook.8", 0.3), tAsk = wx("hook.7", "asks", -0.2), tMore7 = wx("hook.7", "riders", -0.3);
    studioOn(t7 + 0.05, { tx: 6.0, ty: 1.0, tz: 8.6, dist: 17, az: 14, el: 16, night: 0.45 }, 0.32);
    veilLight(t7 + 0.1, { k: 0.4, in: 0.2, out: 0.45 });
    stationOn(t7 - 0.02, 0.01); stationSigns(t7 + 0.2, t8);
    camU(t7 + 0.1, tAsk - t7 - 0.1, { tx: 9.5, ty: 1.2, tz: 8.8, dist: 18, az: 6, el: 15 }, "sine.inOut");
    camU(tAsk, t8 - 0.3 - tAsk, { tx: 26, ty: 2.6, tz: 10.0, dist: 34, az: -8, el: 11 }, "power2.inOut");                     // up and on to the stairs
    const TR7 = train(30, RAILZ, 4, "cyan", t7, t8, { pant: true, rot: 180 });
    vSet(TR7, t7); tl.to(TR7, { x: bayX(1) - STDX / 2 + 0.15, duration: 3.2, ease: "power2.out" }, t7 + 0.1);
    const BU7 = veh("bus", "teal", -8, BUSZ, t7, t8, { s: 1.5 }); vSet(BU7, t7); tl.to(BU7, { x: bayX(0) - 0.1, duration: 2.8, ease: "power2.out" }, t7 + 0.4);
    [0, 1, 2].forEach((k) => beads([[bayX(k) - 0.05, 0.4, STZ + 1.3], [bayX(k) - 0.05, 0.4, STZ + 0.35], [bayX(k) - 0.05, 0.4, STZ - 0.8]], "cyan", t7 + 1.6 + k * 0.3, tAsk, { n: 6, speed: 0.6 }));
    // the bar past its outline: boardings, 2019 as glass, then the lit bar for 2025 (to the same scale as riders.4)
    const KB = 3.2 / F("b2025"), BX7 = bayX(5) + 2.6, BZ7 = STZ - 0.2;
    const OUT7 = addU({ kind: "outline", x: BX7, y: 0, z: BZ7, w: 0.9, h: F("b2019") * KB, d: 0.9, on: 0, color: 0x9fe9ff }, t7, t8);
    tl.to(OUT7, { on: 0.9, duration: 0.5 }, t7 + 1.0);
    const BAR7 = cols3({ vals: [F("b2025")], x: BX7, dx: 0, z: BZ7, w: 0.8, K: KB, style: "cyan", laser: true }, t7, t8);
    BAR7.rise(0, tMore7, 1.4);
    stairsUp(tAsk + 0.2, 1.6);
    const STG = spot(STAIRTOP[0], STAIRTOP[1] + 0.2, STAIRTOP[2], tAsk, t8, { size: 5, color: 0xbff4ff, seed: 61 });
    tl.to(STG, { on: 0.9, duration: 0.8 }, tAsk + 1.6);
    studioOff(t8, 0.3);
    stairsDown(t8 + 0.02); stationOff(t8 + 0.02, 0.01);

    // ── hook.8 · the glimpse of chapter 6: the hundred houses; the motorbikes leave and reach the towers; behind them a handful of
    //    bus and train lights arrive; most of the houses' lights have not moved; the camera pushes in on one still house ──
    const t9 = at("hook.9", 0.3), tMoto8 = wx("hook.8", "motorbike", -0.3), tFew = wx("hook.8", "Few", -0.2), tMost = wx("hook.8", "most", -0.3);
    studioOn(t8 + 0.05, { tx: -9, ty: 0.6, tz: 0.6, dist: 27, az: -6, el: 32, night: 0.45 }, 0.32);
    veilLight(t8 + 0.1, { k: 0.4, in: 0.2, out: 0.45 });
    // (B1 fix: in the widest shot the motorbikes were specks; the camera now comes in low and rides with them to the towers)
    camU(tMoto8 - 0.3, 0.9, { tx: -8, ty: 0.4, tz: 1.6, dist: 12.5, az: -24, el: 17 }, "power2.inOut");
    camU(tMoto8 + 0.6, tFew - tMoto8 + 0.2, { tx: 29, ty: 0.5, tz: 0.8, dist: 13.5, az: -16, el: 18 }, "sine.inOut");    // with the motorbikes, to the towers
    const STILLH = HOUSES[3 * HCOLS + 15];
    camU(tMost - 0.4, 1.6, { tx: -9, ty: 0.6, tz: 0.6, dist: 26, az: -4, el: 30 }, "power2.inOut");                     // back: most lights have not moved
    camU(tMost + 1.25, t9 - 0.4 - tMost - 1.25, { tx: STILLH.door[0], ty: 0.35, tz: STILLH.door[2], dist: 6.5, az: -14, el: 14 }, "sine.inOut");
    const OWN8 = HUN.filter((v) => v.col === "amber"), REST8 = HUN.filter((v) => v.col !== "amber");
    REST8.forEach((v) => vOff(v.it, t8 + 0.02, 0.01));
    OWN8.forEach((v, k) => { const t = tMoto8 + (19 - v.H.c) * 0.05 + v.H.r * 0.03, z1 = laneZ(v.H.r);
      tl.to(v.it, { z: z1, duration: 0.25 }, t); tl.to(v.it, { x: TOWX - 5 - (k % 4) * 0.6, z: laneC((k * 3) % NL) * 0.9, duration: 2.6 + (19 - v.H.c) * 0.03, ease: "power1.inOut" }, t + 0.2); });
    // the bus and train trips of the same hundred: a teal light at every door; three arrive with the motorbikes, thirty-six well
    // after; sixty-one never move (the split the race of chapter 6 draws: F race_* and w4)
    const NFAST = Math.round(F("w4_pct")), NNONE = Math.round(F("w4_noroute")), NSLOW = HN - NFAST - NNONE;
    const ordT = Array.from({ length: HN }, (_, i) => i), rT = V.rng(77);
    for (let i = HN - 1; i > 0; i--) { const j = Math.floor(rT() * (i + 1)); [ordT[i], ordT[j]] = [ordT[j], ordT[i]]; }
    if (ordT.slice(0, NFAST + NSLOW).includes(STILLH.i)) { const a = ordT.indexOf(STILLH.i), b = HN - 1; [ordT[a], ordT[b]] = [ordT[b], ordT[a]]; }
    const TL8 = HOUSES.map((H) => addU({ kind: "lights", n: 1, w: 0, d: 0, x: H.door[0], y: 0.2, z: H.door[2] + 0.2, size: 3.0, color: 0x35c6e0, k: 1, t: 0, on: 0, seed: 5 + H.i }, t8, t9));
    TL8.forEach((L, i) => tl.to(L, { on: 0.95, duration: 0.4 }, t8 + 0.4 + (i % 10) * 0.02));
    ordT.forEach((h, k) => { const L = TL8[h], H = HOUSES[h]; if (k >= NFAST + NSLOW) return;
      const t = k < NFAST ? tMoto8 + 0.4 + k * 0.2 : tFew + 0.6 + (k - NFAST) * 0.06, d = k < NFAST ? 2.8 : 3.4;
      tl.to(L, { z: laneZ(H.r) + 0.2, duration: 0.25 }, t); tl.to(L, { x: TOWX - 4.5, z: laneC(k % NL) * 0.8, duration: d, ease: "power1.inOut" }, t + 0.2); });
    studioOff(t9, 0.3);
    OWN8.forEach((v) => home(v, t9 + 0.02)); HUN.forEach((v) => vOff(v.it, t9 + 0.02, 0.01));

    // ── hook.9 · the glimpse of chapter 9: the road on a Sunday, almost empty; over the skyline a thin veil and a drift of fine
    //    motes; one of the two thins, the other hangs as it was; neither is named ──
    const t10 = at("hook.10", 0.3), tLow = wx("hook.9", "lower.", -0.3), tAno = wx("hook.9", "Another", 0);
    studioOn(t9 + 0.05, { tx: TOWX - 4, ty: 3.2, tz: 1.0, dist: 24, az: -32, el: 6, night: 0.5 }, 0.32);
    veilLight(t9 + 0.1, { k: 0.4, in: 0.2, out: 0.45 });
    camU(t9 + 0.1, t10 - 0.4 - t9, { tx: TOWX - 2, ty: 3.6, dist: 22, az: -22, el: 8 }, "sine.inOut");
    const SUN9 = [veh("car", "amber", 22, laneC(3), t9, t10), veh("moto", "amber", 28, laneC(6), t9, t10), veh("bus", "teal", 16, laneC(8), t9, t10, { s: 1.4 })];
    SUN9.forEach((v, k) => { vSet(v, t9); tl.to(v, { x: "+=9", duration: t10 - t9, ease: "none" }, t9); });
    tl.set(VEIL, { on: 0 }, t9); tl.to(VEIL, { on: 1, duration: 1.0 }, t9 + 0.3); tl.to(VEIL, { on: 0.28, duration: 1.4, ease: "sine.inOut" }, tLow);
    tl.to(MOTES, { on: 0.9, duration: 1.0 }, t9 + 0.5);                                            // (the motes hang as they were)
    studioOff(t10, 0.3);
    tl.set([VEIL, ...MOTES], { on: 0 }, t10 + 0.02);

    // ── hook.10 · the promise: the search box over the map with the five lamps in a row under it, still dark; on "your own city's
    //    commute" a pin of light drops on one tile and its outline lights ──
    const tEnd = at("hook.10", 0) - 0.2, tCom = wx("hook.10", "commute.", -0.5), tOut10 = BEG("commute") + 2.4;
    reliefOn(t10 + 0.05, { camLon: JX, camLat: -7.15, camAlt: 0.66, tgtLon: JX, tgtLat: -6.33, fov: 34, night: 0.7, lightsK: 1, borders: 0.7 }, 0.4);
    veilLight(t10 + 0.1, { k: 0.4, in: 0.2, out: 0.45 });
    const m10 = scene(t10, tOut10, "cut");
    recapAsk(m10, ["hook.1", "hook.2", "hook.3", "hook.4"], { x: LX, y: 150, w: 940, size: 28, label: "What people ask", t: t10 + 0.1, out: tOut10 - 0.3 });
    const LR = box(m10, "lamprow", LAMPN.map((n) => '<span class="lmp"><i></i>' + n + "</span>").join(""), LX, 548, 1100);
    on(LR, t10 + 0.9, tOut10 - 0.3, { y: 10, in: 0.4 });
    const PC = UN["Kota Bekasi"], PIN = mk(PC.lon, PC.lat, { h: 0.05, size: 0.3 });
    tl.to(PIN, { on: 1, duration: 0.5, ease: "power2.out" }, tCom); tl.fromTo(PIN, { pulse: 0 }, { pulse: 3, duration: 3, ease: "none", immediateRender: false }, tCom);
    tl.set(RL, { hot: ["Kota Bekasi", "-"] }, tCom - 0.05); tl.to(RL, { hotK: 0.6, duration: 0.5 }, tCom);
    tl.to(PIN, { on: 0, duration: 0.5 }, tOut10); tl.to(RL, { hotK: 0, duration: 0.5 }, tOut10);
  }
