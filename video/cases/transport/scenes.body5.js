  // ═════════════ 5 · a stop within a walk ═════════════
  // The road sinks back into the map (place is the point). The study's rail stations fall as points of light and the lines
  // between them draw (the study's own timetable; the bus stops' places are not on this machine, so only the trains' are
  // drawn). Down to one stop on the road: a bus comes, a clock's hand turns, the next bus comes before ten minutes; paths of
  // light spread along the streets from the stop and end at a 500 m walk; the houses along them light. Up over Jakarta: a
  // hundred houses stand on its tiles and 24 light, a lit bar beside them; out over Bodetabek, BO · DE · TA · BEK: a hundred,
  // and 1 lights. A dashed outline rises above Jakarta's bar: a minimum (Mikrotrans). Over the boundary: the rail lines stay
  // lit, the cities and regencies around are greyed: not in the count. A stop of any kind: Jakarta's tiles fill, 92 of the
  // hundred light; two plaques the same size. In short: the two hundreds from above; the third lamp lights amber in the row of
  // five. Then down to one house's door: a motorbike stands there; a bus stop glows far down the street.
  {
    const c0 = BEG("reach"), t1 = at("reach.1"), t2 = at("reach.2"), t3 = at("reach.3"), t4 = at("reach.4"), t5 = at("reach.5");
    const t6 = at("reach.6"), t7 = at("reach.7"), t8 = at("reach.8"), cEnd = END("reach");
    const JX = 106.84, JY = -6.24;
    chapKick("reach", t1 + 0.4);
    // ── the lead: the road sinks back into the map ──
    const tSink = c0 + 0.9;
    camU(c0 + 0.1, 0.9, { ty: 1.0, dist: 26, el: 40 }, "power2.in");
    studioOff(tSink + 0.05, 0.4); veilLight(tSink, { k: 0.6, in: 0.3, out: 0.55 });
    reliefOn(tSink, { camLon: JX + 0.02, camLat: -6.58, camAlt: 0.30, tgtLon: JX, tgtLat: -6.24, fov: 34, night: 0.62, lightsK: 0.55, borders: 0.8 }, 0.5);
    // ── reach.1 · the study's rail stations as points of light, the lines between them drawn; the camera sweeps outward ──
    const tFew = wx("reach.1", "Few", 0);
    tl.set(SPK, { pts: D.rail.stations, n: 0, k: 1, fallN: 10, h: 0.03, size: 0.03, color: 0xbff4ff }, tSink - 0.05);
    tl.to(SPK, { n: D.rail.stations.length, duration: 2.6, ease: "none" }, t1 - 0.6);
    const RAILA = [];
    D.rail.lines.forEach((L, li) => L.pts.slice(1).forEach((p, k) => { const q = L.pts[k];
      const A = arc("rail-" + li + "-" + k, q[0], q[1], p[0], p[1], { lift: 0.002, r: 0.0011, color: 0x7fe9ff }); RAILA.push(A);
      tl.to(A, { k: 1, duration: 0.35, ease: "none" }, t1 - 0.4 + k * 0.05 + li * 0.08); }));
    camR(t1 - 0.4, t2 - t1 + 0.2, { camLon: JX + 0.05, camLat: -6.95, camAlt: 0.52, tgtLon: JX, tgtLat: -6.38 }, "sine.inOut");      // from the centre outward
    credit(t1, t2 - 0.2, "Rail stations and lines: the study’s timetable of the region’s trains, September 2026 · map: geoBoundaries, EOxCloudless 2016, GHS-POP 2025");
    tag(scene(t1 + 0.4, t2, "cut"), "Stations", "the region’s train stations", LX, 112, t1 + 0.5, t2 - 0.2, { cls: "plate", w: 420 });
    // ── reach.2 · down to one stop on the road: a bus comes, a clock's hand turns, the next bus comes before ten minutes; paths of
    //    light along the streets from the stop end at a 500 m walk; the houses along them light ──
    const tDive = t2 - 0.6, tCut = t2 + 0.5, tFreq = wx("reach.2", "frequent", -0.1), tWhere = wx("reach.2", "where", -0.2), tTen = wx("reach.2", "ten", -0.4);
    camR(tDive, tCut - tDive, { camLon: JX - 0.02, camLat: -6.27, camAlt: 0.012, tgtLon: JX - 0.02, tgtLat: -6.262 }, "power2.in");
    tl.to(SPK, { k: 0, duration: 0.4 }, tCut - 0.3); RAILA.forEach((A) => tl.to(A, { k: 0, duration: 0.3 }, tCut - 0.3));
    reliefOff(tCut + 0.05, 0.3); veilLight(tCut, { k: 0.7, in: 0.3, out: 0.5 });
    const SX2 = -4.6, SZ2 = laneZ(4) + 0.55, LZ4 = laneZ(4);
    studioOn(tCut, { tx: SX2, ty: 0.6, tz: SZ2, dist: 9.5, az: -20, el: 16, night: 0.45 }, 0.35);
    const STP = addU({ kind: "bars", x: SX2, y: 0, z: SZ2, bars: [bx(-0.04, 0, 0.3, 0.08, 1.2, 0.08, "steelLit"), bx(-0.5, 1.12, 0, 1.0, 0.07, 0.7, "slate"),
      bx(-0.45, 0, -0.3, 0.9, 0.06, 0.06, "steelLit"), bx(-0.22, 1.25, 0.32, 0.44, 0.22, 0.04, "cyan")] }, tCut - 0.1, t3 + 0.6);
    vSet(STP, tCut - 0.05);
    const STGL = spot(SX2, 1.4, SZ2 + 0.35, tCut, t3 + 0.6, { size: 3.0, color: 0x7fe9ff, seed: 95 }); tl.to(STGL, { on: 0.85, duration: 0.4 }, tCut + 0.2);
    // two buses on the busway: the first stops and leaves; the next comes before the hand reaches ten minutes
    const BA = veh("bus", "teal", -12, BUSZ, tCut, t3 + 0.4, { s: 1.6 }), BB = veh("bus", "teal", -14, BUSZ, tCut, t3 + 0.4, { s: 1.6 });
    vSet(BA, tCut); tl.to(BA, { x: SX2 + 0.4, duration: 1.4, ease: "power2.out" }, tCut + 0.1); tl.to(BA, { x: 6, duration: 1.4, ease: "power2.in" }, tFreq + 0.2);
    vSet(BB, tFreq + 1.6); tl.fromTo(BB, { x: -14 }, { x: SX2 + 0.4, duration: 1.6, ease: "power2.out", immediateRender: false }, tWhere + 0.6);
    const gC = layer(tFreq - 0.2, tWhere + 3.2, "cut"), CK = clockFace(gC, 1660, 560, 62);
    CK.set(7, 0, 0); CK.ring(F("headway_min") / 60, tFreq + 0.1, 0.6); CK.run(7, 7 + (F("headway_min") - 2) / 60, tFreq + 0.3, tWhere + 2.2 - tFreq - 0.3);
    tl.fromTo(CK.g, { opacity: 0 }, { opacity: 1, duration: 0.4, immediateRender: false }, tFreq - 0.1);
    T(gC, 1660, 690, "within ten minutes", "clk-l", "middle");
    tag(scene(tFreq, t3, "cut"), "A frequent stop", "one line or route, every " + F("headway_min") + " minutes or less,<br>7 to 9 in the morning", LX, 112, tFreq + 0.1, t3 - 0.2, { cls: "plate", w: 520 });
    // the paths of light: west along the stop's street, north along the cross street, west into two lanes; together a 500 m walk
    const PW8 = 8.0, XC = -1.6, pathsBars = [bx(SX2 - 0.1 - PW8, 0.012, LZ4, PW8, 0.025, 0.14, "cyan"), bx(SX2 + 0.1, 0.012, LZ4, XC - SX2 - 0.1, 0.025, 0.14, "cyan")];
    const PATH = addU({ kind: "bars", x: 0, y: 0, z: 0, bars: pathsBars }, tCut, t3 + 0.6);
    const NORTH = addU({ kind: "bars", x: XC, y: 0, z: LZ4, rot: 90, bars: [bx(0, 0.012, 0, LZ4 - laneZ(2), 0.025, 0.14, "cyan")] }, tCut, t3 + 0.6);
    const LANES = addU({ kind: "bars", x: 0, y: 0, z: 0, bars: [bx(XC - (PW8 - (XC - SX2) - (LZ4 - laneZ(3))), 0.012, laneZ(3), PW8 - (XC - SX2) - (LZ4 - laneZ(3)), 0.025, 0.14, "cyan"),
      bx(XC - (PW8 - (XC - SX2) - (LZ4 - laneZ(2))), 0.012, laneZ(2), PW8 - (XC - SX2) - (LZ4 - laneZ(2)), 0.025, 0.14, "cyan")] }, tCut, t3 + 0.6);
    const tPath = tTen - 0.6;
    tl.to(PATH.bars, { grow: 1, duration: 1.2, ease: "power1.out" }, tPath); tl.to(NORTH.bars, { grow: 1, duration: 0.9, ease: "power1.out" }, tPath + 0.4);
    tl.to(LANES.bars, { grow: 1, duration: 0.9, ease: "power1.out", stagger: 0.3 }, tPath + 1.1);
    // the houses along them: a door within one lane's width of a path lights its window
    const onPath = (H) => (H.r === 4 && H.door[0] > SX2 - PW8 - 0.2) || (H.r === 3 && H.door[0] > XC - (PW8 - (XC - SX2) - (LZ4 - laneZ(3))) - 0.2) ||
      (H.r === 2 && H.door[0] > XC - (PW8 - (XC - SX2) - (LZ4 - laneZ(2))) - 0.2);
    HOUSES.filter(onPath).forEach((H, k) => { const L = spot(H.win[0], H.win[1], H.win[2] + 0.05, tCut, t3 + 0.6, { size: 1.6, color: 0xffd9a0, seed: 120 + k });
      tl.to(L, { on: 1, duration: 0.3 }, tPath + 1.4 + k * 0.05); });
    lab3("<b>" + F("walk_m") + " m</b> walk", SX2 - PW8 - 0.1, 0.1, LZ4, tPath + 1.4, t3 + 0.2, "teal up plate nmx", { w: 160, dy: -10 });
    camU(tCut + 0.1, tWhere - tCut, { tx: SX2 - 0.5, ty: 0.7, tz: SZ2, dist: 10.5, az: -12, el: 18 }, "sine.inOut");
    camU(tWhere, t3 - tWhere - 0.3, { tx: SX2 - 1.5, ty: 0.3, tz: laneZ(3), dist: 15, az: -8, el: 48 }, "power2.inOut");               // up, to see the paths
    // ── reach.3 · back up over Jakarta: a hundred houses on its tiles, 24 light, a lit bar beside them; out over Bodetabek: a
    //    hundred, 1 lights ──
    const tUp = t3 - 0.25, tJ = wx("reach.3", "Jakarta,", 0), tBdt = wx("reach.3", "Bodetabek,", -0.2), tB12 = wx("reach.3", "percent.", -0.6);
    studioOff(tUp + 0.05, 0.3); veilLight(tUp, { k: 0.6, in: 0.25, out: 0.5 });
    reliefOn(tUp, { camLon: JX, camLat: -6.36, camAlt: 0.20, tgtLon: JX, tgtLat: -6.235, fov: 34, night: 0.55, lightsK: 0.45, borders: 0.8 }, 0.4);
    // the two hundreds as small columns on the map (a block of ten by ten, about a kilometre apart), each house dim until it
    // lights; Jakarta's lit in a seeded order (the 24 of reach.3 and reach.7 are among the 92 of reach.6)
    const KR = 0.0016, CW = 0.0048, SP = 0.0085;
    const block = (lon0, lat0) => Array.from({ length: 100 }, (_, k) => [lon0 + ((k % 10) - 4.5) * SP, lat0 + (Math.floor(k / 10) - 4.5) * SP]);
    const BJ = block(106.83, -6.205), BB0 = block(106.795, -6.49);
    const ordJ = Array.from({ length: 100 }, (_, i) => i), rJ = V.rng(55);
    for (let i = 99; i > 0; i--) { const j = Math.floor(rJ() * (i + 1)); [ordJ[i], ordJ[j]] = [ordJ[j], ordJ[i]]; }
    const COLS = RL.columns, NJ = Math.round(F("reach_jkt")), NB = Math.round(F("reach_bdt")), N92 = Math.round(F("tj_cover_agency"));
    const dimJ = BJ.map(([lon, lat]) => ({ lon, lat, h: 0.0028, w: CW, color: 0x6b7585, grow: 0 }));
    const litJ = ordJ.map((k) => ({ lon: BJ[k][0], lat: BJ[k][1], h: 0.0085, w: CW * 1.05, color: 0x35c6e0, grow: 0 }));
    const dimB = BB0.map(([lon, lat]) => ({ lon, lat, h: 0.0028, w: CW, color: 0x6b7585, grow: 0 }));
    const litB = [{ lon: BB0[44][0], lat: BB0[44][1], h: 0.0085, w: CW * 1.05, color: 0x35c6e0, grow: 0 }];
    const BIGJ = { lon: 106.83 + 6 * SP, lat: -6.205, h: F("reach_jkt") * KR, w: 0.011, color: 0x35c6e0, grow: 0, ghost: F("reach_jkt") * KR * 1.5, ghostK: 0, ghostColor: 0x9fe9ff };
    const BIGB = { lon: 106.795 + 6 * SP, lat: -6.49, h: F("reach_bdt") * KR, w: 0.011, color: 0x35c6e0, grow: 0, ghost: F("reach_jkt") * KR, ghostK: 0, ghostColor: 0x9fe9ff };
    const MYCOLS = [...dimJ, ...litJ, ...dimB, ...litB, BIGJ, BIGB]; RCOLS.push(...MYCOLS);        // (every column on the map is made once, grow 0)
    tl.to(dimJ, { grow: 1, duration: 0.3, stagger: 0.006 }, tUp + 0.3);
    tl.to(litJ.slice(0, NJ), { grow: 1, duration: 0.3, stagger: 0.04 }, tJ + 0.5);
    tl.to(BIGJ, { grow: 1, duration: 0.8, ease: "power2.out" }, tJ + 1.3);
    camR(tUp + 0.1, tBdt - tUp - 0.4, { camLon: JX + 0.02, camLat: -6.31, camAlt: 0.15, tgtLon: 106.85, tgtLat: -6.215 }, "sine.inOut");
    place("Jakarta<br><b>" + p1(F("reach_jkt")) + "%</b>", BIGJ.lon, BIGJ.lat, tJ + 1.6, tBdt - 0.2, { cls: "plate mid tl tealv", w: 190, dx: 26, dy: -60, alt: 0.03 });
    tag(scene(tJ, t5, "cut"), "Within a " + F("walk_m") + " m walk of a frequent stop", "of every hundred residents", LX, 112, tJ + 0.3, t4 - 0.3, { cls: "plate", w: 600 });
    // out over Bodetabek, its four names lighting their letters again
    camR(tBdt - 0.4, tB12 - tBdt + 1.0, { camLon: 106.83, camLat: -6.6, camAlt: 0.22, tgtLon: 106.81, tgtLat: -6.46 }, "sine.inOut");
    const BDTB = { Bogor: ["<b>Bo</b>gor", 0.1], "Kota Depok": ["<b>De</b>pok", 0], Tangerang: ["<b>Ta</b>ngerang", 0], Bekasi: ["<b>Bek</b>asi", 0] };
    Object.entries(BDTB).forEach(([c, [h, dl]]) => unitName(c, tBdt + 0.1, (c === "Tangerang" || c === "Bekasi") ? tBdt + 1.4 : t4 - 0.1, { html: h, cls: "bdtb", dlat: dl }));
    tl.to(dimB, { grow: 1, duration: 0.3, stagger: 0.006 }, tBdt + 0.2);
    tl.to(litB, { grow: 1, duration: 0.4 }, tB12); tl.to(BIGB, { grow: 1, duration: 0.6 }, tB12 + 0.3); tl.to(BIGB, { ghostK: 1, duration: 0.5 }, tB12 + 0.9);
    place("Bodetabek<br><b>" + p1(F("reach_bdt")) + "%</b><em>dashed: Jakarta’s height</em>", BIGB.lon, BIGB.lat, tB12 + 0.6, t4 + 0.6, { cls: "plate mid tl tealv", w: 230, dx: 26, dy: -60, alt: 0.03 });
    credit(t3, t5 - 0.2, "A " + F("walk_m") + " m walk of a frequent stop: the study’s count, WorldPop 2025, TransJakarta’s timetable (July 2026), the rail timetables, OpenStreetMap");
    // ── reach.4 · back over Jakarta: a dashed outline rises above its bar: a minimum (Mikrotrans's stops could not be counted) ──
    const tMin = wx("reach.4", "minimum.", -0.2), tMik = wx("reach.4", "Mikrotrans,", -0.2), tNone = wx("reach.4", "none", -0.2);
    camR(t4 - 0.3, tMik - t4 + 0.2, { camLon: 106.86, camLat: -6.33, camAlt: 0.21, tgtLon: 106.855, tgtLat: -6.215 }, "sine.inOut");
    tl.to(BIGJ, { ghostK: 1, duration: 0.6 }, tMin);
    place("<b>a minimum</b>", BIGJ.lon, BIGJ.lat, tMin + 0.4, t5 + 0.2, { cls: "plate tl", w: 170, dx: 26, dy: -8, alt: 0.06 });
    tag(scene(tMik - 0.2, t5 + 0.3, "cut"), "Mikrotrans", "TransJakarta’s neighbourhood minibuses: their timetable<br>gives no real frequency, so their stops are not counted<em><b>" +
      nf(F("mikro_stops")) + "</b> of TransJakarta’s " + nf(F("tj_stops")) + " stops are served only by Mikrotrans</em>", LX, 112, tMik, t5, { cls: "plate", w: 680 });
    camR(tMik + 0.3, t5 - tMik, { camLon: 106.85, camLat: -6.36, camAlt: 0.22, tgtLon: 106.855, tgtLat: -6.235 }, "sine.inOut");
    // ── reach.5 · over the boundary: the rail lines stay lit; the cities and regencies around are greyed: their own buses and the
    //    angkot are not in the count ──
    const tOut = wx("reach.5", "Outside", 0), tTrn = wx("reach.5", "trains", -0.2), tSur = wx("reach.5", "surrounding", -0.2), tAng = wx("reach.5", "angkot,", -0.2);
    const BDTBC = D.units.filter((u) => !u.jakarta).map((u) => u.code), JKC = D.units.filter((u) => u.jakarta).map((u) => u.code);
    camR(t5 - 0.2, t6 - t5 + 0.2, { camLon: 106.86, camLat: -6.95, camAlt: 0.5, tgtLon: 106.84, tgtLat: -6.36 }, "sine.inOut");
    tl.set(RL, { hot: [...JKC, "-"] }, tOut - 0.05); tl.to(RL, { hotK: 0.1, duration: 0.5 }, tOut);
    RAILA.forEach((A, k) => tl.to(A, { k: 1, duration: 0.4 }, tTrn + (k % 20) * 0.02));
    heatOn(tSur, "r5-grey", Object.fromEntries(BDTBC.map((c) => [c, [150, 160, 172, 0.3]])), 0.45);
    place("not in the count<em>the cities’ and regencies’ own buses, and angkot</em>", 106.62, -6.62, tSur + 0.4, t6, { cls: "plate grey tl", w: 360, dx: 0, dy: 0, alt: 0.01 });
    tag(scene(tAng - 0.2, t6 + 0.2, "cut"), "Angkot", "a shared minibus", LX, 112, tAng, t6, { cls: "plate", w: 380 });
    tl.to(RL, { hotK: 0, duration: 0.4 }, t6 - 0.2); heatOff(t6 - 0.2);
    // ── reach.6 · a stop of any kind: Jakarta's tiles fill with light; of the hundred, 92 light; two plaques the same size; the camera
    //    pulls up and back ──
    const tAny = wx("reach.6", "any", -0.2), tSays = wx("reach.6", "says", -0.1), tStudy = wx("reach.6", "study's", -0.2), tAgr = wx("reach.6", "agrees.", -0.2);
    RAILA.forEach((A) => tl.to(A, { k: 0, duration: 0.4 }, t6));                                // (an arc's k is how much of it is drawn)
    camR(t6 - 0.2, t7 - t6, { camLon: 106.84, camLat: -6.38, camAlt: 0.24, tgtLon: 106.845, tgtLat: -6.22 }, "sine.inOut");
    heatOn(tSays, "r6-tj", Object.fromEntries(JKC.map((c) => [c, [80, 200, 230, 0.32]])), 0.5);
    tl.to(litJ.slice(NJ, N92), { grow: 1, duration: 0.25, stagger: 0.025 }, tSays + 0.3);
    tl.to(BIGJ, { ghostK: 0, duration: 0.3 }, t6);
    tag(scene(tSays - 0.2, t7, "cut"), "Within 500 m of any TransJakarta stop", "<span class='krow'>Jakarta’s transport agency <b>" + p1(F("tj_cover_agency")) + "%</b></span>" +
      "<span class='krow'>the study’s own count <b>" + p1(F("tj_cover_study")) + "%</b></span>", LX, 112, tSays + 0.3, t7 - 0.2, { cls: "plate key", w: 560 });
    place("<b>" + N92 + "</b> of the hundred", BJ[4][0], BJ[4][1] - 0.05, tSays + 1.4, t7 - 0.2, { cls: "plate tl", w: 200, dx: -100, dy: 20, alt: 0.005 });
    credit(t6 + 0.2, t7 - 0.2, "92.4%: Dinas Perhubungan DKI Jakarta, Busworld Southeast Asia 2026 slides · the study’s count: within 500 m in a straight line, TransJakarta’s timetable (July 2026)");
    // ── reach.7 · In short: the two hundreds from above; 24 lit in Jakarta, 1 around it; the third lamp lights amber in the row of
    //    five (the gantry's lamps, shown over the map) ──
    inShort("reach.7", t8 - 0.3);
    const tFewP = wx("reach.7", "people.", -0.4);
    heatOff(t7 - 0.4, 0.5); tl.to(litJ.slice(NJ, N92), { grow: 0, duration: 0.4 }, t7 - 0.3);
    camR(t7 - 0.3, 2.0, { camLon: 106.72, camLat: -6.53, camAlt: 0.74, tgtLon: 106.72, tgtLat: -6.37 }, "power2.inOut");   // (the blocks right of the row of lamps)
    camR(t7 + 1.75, t8 - t7 - 2.1, { camAlt: 0.72, camLon: 106.715 }, "sine.inOut");
    place("Jakarta<br><b>" + p1(F("reach_jkt")) + "%</b>", BIGJ.lon, BIGJ.lat, t7 + 0.8, t8 - 0.2, { cls: "plate mid tl tealv", w: 190, dx: 26, dy: -40, alt: 0.03 });
    place("Bodetabek<br><b>" + p1(F("reach_bdt")) + "%</b>", BIGB.lon, BIGB.lat, t7 + 1.0, t8 - 0.2, { cls: "plate mid tl tealv", w: 220, dx: 26, dy: -40, alt: 0.03 });
    const mR = scene(t7 - 0.2, t8 - 0.2, "cut");
    const LR7 = box(mR, "lamprow plate", LAMPN.map((n, i) => '<span class="lmp l' + i + '"><i></i>' + n + "</span>").join(""), LX, 182, 1240);
    on(LR7, t7 + 0.3, t8 - 0.4, { y: 8, in: 0.4 });
    [0, 1].forEach((i) => LR7.querySelector(".l" + i).classList.add(LANS[i]));
    const L2 = LR7.querySelector(".l2"); tl.set(L2, { attr: { class: "lmp l2 amber" } }, tFewP);
    tag(mR, "", "a stop within a walk: <b>few people</b>", LX, 246, tFewP + 0.3, t8 - 0.4, { cls: "ans plate amberans", w: 520 });
    lampLit(2, tFewP);                                                                     // (the gantry's own lamp, seen again in reach.8)
    // ── reach.8 · down from the map to one house's door on the road: a motorbike stands at the door; a bus stop glows far down
    //    the street ──
    const tCut8 = t8 + 0.5, H8 = HOUSES[4 * HCOLS + 6];
    camR(t8 - 0.3, tCut8 - t8 + 0.3, { camLon: 106.70, camLat: -6.235, camAlt: 0.012, tgtLon: 106.70, tgtLat: -6.227 }, "power2.in");
    tl.to(MYCOLS, { grow: 0, duration: 0.3 }, tCut8 - 0.3);
    reliefOff(tCut8 + 0.05, 0.3); veilLight(tCut8, { k: 0.7, in: 0.3, out: 0.5 });
    studioOn(tCut8, { tx: H8.door[0] + 1.5, ty: 0.5, tz: laneZ(4), dist: 7, az: -70, el: 10, night: 0.45 }, 0.35);
    const M8 = veh("moto", "amber", H8.door[0] + 0.1, H8.door[2] + 0.25, tCut8 - 0.1, cEnd + 0.8, { s: 1.4 }); vSet(M8, tCut8 - 0.05);
    const STP8 = addU({ kind: "bars", x: -5.2, y: 0, z: laneZ(4) + 0.55, bars: [bx(-0.04, 0, 0.3, 0.08, 1.2, 0.08, "steelLit"), bx(-0.5, 1.12, 0, 1.0, 0.07, 0.7, "slate"),
      bx(-0.45, 0, -0.3, 0.9, 0.06, 0.06, "steelLit"), bx(-0.22, 1.25, 0.32, 0.44, 0.22, 0.04, "cyan")] }, tCut8 - 0.1, cEnd + 0.8);
    vSet(STP8, tCut8 - 0.05);
    const SG8 = spot(-5.2, 1.4, laneZ(4) + 0.9, tCut8, cEnd + 0.8, { size: 3.4, color: 0x7fe9ff, seed: 97 }); tl.to(SG8, { on: 0.9, duration: 0.5 }, tCut8 + 0.4);
    const W8 = spot(H8.win[0], H8.win[1], H8.win[2] + 0.05, tCut8, cEnd + 0.8, { size: 1.5, color: 0xffd9a0, seed: 98 }); tl.to(W8, { on: 1, duration: 0.4 }, tCut8 + 0.2);
    camU(tCut8 + 0.2, cEnd - tCut8 + 0.6, { tx: H8.door[0] + 3.5, ty: 0.6, tz: laneZ(4), dist: 8, az: -76, el: 9 }, "sine.inOut");
  }
