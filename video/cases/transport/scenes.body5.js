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
    // (stage C, the editor's S6: every line at half its light; only the stretches between two frequent stations of one line lit,
    //  by the study's own rule and timetable: D.rail.freq)
    const RAILA = [], RAILF = [];
    D.rail.lines.forEach((L, li) => L.pts.slice(1).forEach((p, k) => { const q = L.pts[k];
      const A = arc("rail-" + li + "-" + k, q[0], q[1], p[0], p[1], { lift: 0.002, r: 0.001, color: 0x2f6672 }); RAILA.push(A);
      tl.to(A, { k: 1, duration: 0.35, ease: "none" }, t1 - 0.4 + k * 0.05 + li * 0.08); }));
    D.rail.freq.forEach(([a0, b0, a1, b1], k) => { const A = arc("railf-" + k, a0, b0, a1, b1, { lift: 0.0022, r: 0.0017, color: 0xaef0ff }); RAILF.push(A);
      tl.to(A, { k: 1, duration: 0.3, ease: "none" }, tFew - 0.6 + (k % 30) * 0.025); });
    camR(t1 - 0.4, t2 - t1 + 0.2, { camLon: JX + 0.05, camLat: -6.95, camAlt: 0.52, tgtLon: JX, tgtLat: -6.38 }, "sine.inOut");      // from the centre outward
    credit(t1, t2 - 0.2, "Rail stations and lines: the study’s timetable of the region’s trains, September 2026 · map: geoBoundaries, EOxCloudless 2016, GHS-POP 2025");
    tag(scene(t1 + 0.4, t2, "cut"), "Stations", "every train station, frequent or not<em>lit: a line every " + F("headway_min") + " minutes or less, 7 to 9 in the morning</em>", LX, 112, t1 + 0.5, t2 - 0.2, { cls: "plate", w: 560 });
    // ── reach.2 · down to one stop on the road: a bus comes, a clock's hand turns, the next bus comes before ten minutes; paths of
    //    light along the streets from the stop end at a 500 m walk; the houses along them light ──
    const tDive = t2 - 0.6, tCut = t2 + 0.5, tFreq = wx("reach.2", "frequent", -0.1), tWhere = wx("reach.2", "where", -0.2), tTen = wx("reach.2", "ten", -0.4);
    camR(tDive, tCut - tDive, { camLon: JX - 0.02, camLat: -6.27, camAlt: 0.012, tgtLon: JX - 0.02, tgtLat: -6.262 }, "power2.in");
    tl.to(SPK, { k: 0, duration: 0.4 }, tCut - 0.3); RAILA.concat(RAILF).forEach((A) => tl.to(A, { k: 0, duration: 0.3 }, tCut - 0.3));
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
    // (stage C, the panel's M8: at this range the lights were a pale tan blur, the brightest picture in the video: darker and cooler
    //  under the grids, the lights low)
    reliefOn(tUp, { camLon: JX, camLat: -6.38, camAlt: 0.21, tgtLon: JX, tgtLat: -6.235, fov: 34, night: 0.7, lightsK: 0.14, dim: 0.35, borders: 0.8 }, 0.4);
    // the two hundreds on the map (a block of ten by ten, about a kilometre apart): small houses (a body and a ridge above it, the
    // ridge in a roof's warm grey: the panel's M8, not cubes); a house within the walk has its body lit teal. Jakarta's lit in a
    // seeded order (the 24 of reach.3 and reach.7 are among the 92 of reach.6)
    const KR = 0.0016, CW = 0.0048, SP = 0.0085, HB = 0.0026, ROOF = 0xa08470;
    const block = (lon0, lat0) => Array.from({ length: 100 }, (_, k) => [lon0 + ((k % 10) - 4.5) * SP, lat0 + (Math.floor(k / 10) - 4.5) * SP]);
    const BJ = block(106.83, -6.205), BB0 = block(106.795, -6.49);
    const ordJ = Array.from({ length: 100 }, (_, i) => i), rJ = V.rng(55);
    for (let i = 99; i > 0; i--) { const j = Math.floor(rJ() * (i + 1)); [ordJ[i], ordJ[j]] = [ordJ[j], ordJ[i]]; }
    const NJ = Math.round(F("reach_jkt")), NB = Math.round(F("reach_bdt")), N92 = Math.round(F("tj_cover_agency"));
    if (NB !== 1) throw new Error("Bodetabek's hundred no longer lights one");
    const body = ([lon, lat]) => ({ lon, lat, h: HB, w: CW, color: 0x5d6776, grow: 0 }), ridge = ([lon, lat]) => ({ lon, lat, h: HB * 1.45, w: CW * 0.72, color: ROOF, grow: 0 });
    const lit = ([lon, lat]) => ({ lon, lat, h: HB * 1.04, w: CW * 1.1, color: 0x35c6e0, grow: 0 });
    const dimJ = BJ.map(body).concat(BJ.map(ridge)), litJ = ordJ.map((k) => lit(BJ[k]));
    const dimB = BB0.map(body).concat(BB0.map(ridge)), litB = [lit(BB0[44])];
    const BIGJ = { lon: 106.83 + 6 * SP, lat: -6.205, h: F("reach_jkt") * KR, w: 0.011, color: 0x35c6e0, grow: 0 };
    const BIGB = { lon: 106.795 + 6 * SP, lat: -6.49, h: F("reach_bdt") * KR, w: 0.011, color: 0x35c6e0, grow: 0 };
    // (the statistician's S5: Jakarta's height over Bodetabek's bar, as a column of light: the kit's dashed outline drew a hair-thin
    //  solid line at this scale)
    const GHB = { lon: BIGB.lon, lat: BIGB.lat, h: F("reach_jkt") * KR, w: 0.0115, color: 0x9fe9ff, grow: 0, laser: true, zap: 0 };
    const MYCOLS = [...dimJ, ...litJ, ...dimB, ...litB, BIGJ, BIGB, GHB]; RCOLS.push(...MYCOLS);        // (every column on the map is made once, grow 0)
    tl.to(dimJ, { grow: 1, duration: 0.3, stagger: 0.003 }, tUp + 0.3);
    tl.to(litJ.slice(0, NJ), { grow: 1, duration: 0.3, stagger: 0.04 }, tJ + 0.5);
    tl.to(BIGJ, { grow: 1, duration: 0.8, ease: "power2.out" }, tJ + 1.3);
    camR(tUp + 0.1, tBdt - tUp - 0.4, { camLon: JX + 0.02, camLat: -6.37, camAlt: 0.2, tgtLon: 106.85, tgtLat: -6.21 }, "sine.inOut");
    place("Jakarta<br><b>" + p1(F("reach_jkt")) + "%</b>", BIGJ.lon, BIGJ.lat, tJ + 1.6, tBdt + 1.2, { cls: "plate mid tl tealv", w: 190, dx: 26, dy: -60, alt: 0.03 });
    tag(scene(tJ, t5, "cut"), "Within a " + F("walk_m") + " m walk of a frequent stop", "of every hundred residents", LX, 112, tJ + 0.3, t4 - 0.3, { cls: "plate", w: 600 });
    // out over Bodetabek, its four names lighting their letters again; the camera rises so both hundreds stay in the picture
    camR(tBdt - 0.4, tB12 - tBdt + 1.0, { camLon: 106.82, camLat: -6.84, camAlt: 0.3, tgtLon: 106.81, tgtLat: -6.47 }, "sine.inOut");
    const BDTB = { Bogor: ["<b>Bo</b>gor", 0.1], "Kota Depok": ["<b>De</b>pok", 0], Tangerang: ["<b>Ta</b>ngerang", 0], Bekasi: ["<b>Bek</b>asi", 0] };
    Object.entries(BDTB).forEach(([c, [h, dl]]) => unitName(c, tBdt + 0.1, (c === "Tangerang" || c === "Bekasi") ? tBdt + 1.4 : t4 - 0.1, { html: h, cls: "bdtb", dlat: dl }));
    tl.to(dimB, { grow: 1, duration: 0.3, stagger: 0.003 }, tBdt + 0.2);
    tl.to(litB, { grow: 1, duration: 0.4 }, tB12); tl.to(BIGB, { grow: 1, duration: 0.6 }, tB12 + 0.3); tl.to(GHB, { grow: 1, duration: 0.6 }, tB12 + 0.9);
    // (the editor's S14: the four lit syllables put together)
    place("<small>Bo·De·Ta·Bek</small>Bodetabek<br><b>" + p1(F("reach_bdt")) + "%</b><em>the column of light: Jakarta’s " + p1(F("reach_jkt")) + "%</em>", BIGB.lon, BIGB.lat, tB12 + 0.6, t4 + 0.6,
      { cls: "plate mid tl tealv nw", w: 330, dx: 30, dy: -70, alt: 0.012 });
    credit(t3, t5 - 0.2, "A " + F("walk_m") + " m walk of a frequent stop: the study’s count, WorldPop 2025, TransJakarta’s timetable (July 2026), the rail timetables, OpenStreetMap");
    // ── reach.4 · back over Jakarta: Mikrotrans, the neighbourhood minibuses, run their routes (grey); their stops open rings; an
    //    arrow rises from Jakarta's bar: a minimum (no level is drawn: no record says how much higher it would be) ──
    const tMin = wx("reach.4", "minimum.", -0.2), tMik = wx("reach.4", "Mikrotrans,", -0.2), tNone = wx("reach.4", "none", -0.2);
    camR(t4 - 0.3, tMik - t4 + 0.2, { camLon: 106.81, camLat: -6.42, camAlt: 0.25, tgtLon: 106.815, tgtLat: -6.228 }, "sine.inOut");
    tl.to(GHB, { grow: 0, duration: 0.4 }, t4 - 0.3);
    // (the statistician's M6: an arrow up out of the bar carries "a minimum"; no outline, so no height is implied)
    const ARX = 18, ARY = -132;
    place('<svg class="lead upar" aria-hidden="true"><line x1="' + -ARX + '" y1="' + -ARY + '" x2="' + -ARX + '" y2="' + (-ARY - 118) + '"/><path d="M ' + (-ARX - 11) + " " + (-ARY - 102) + " L " + -ARX + " " + (-ARY - 120) + " L " + (-ARX + 11) + " " + (-ARY - 102) + '"/></svg><b>a minimum</b>',
      BIGJ.lon, BIGJ.lat, tMin + 0.1, t5 + 0.2, { cls: "plate tl nw", w: 170, dx: ARX, dy: ARY, alt: F("reach_jkt") * KR + 0.002 });
    // the minibuses: short grey runs along side streets, their stops open grey rings (an illustration: the stops' places are not on
    // this machine; the count is in the card)
    const MKR = [[106.905, -6.262], [106.925, -6.248], [106.94, -6.226], [106.952, -6.205], [106.775, -6.262], [106.757, -6.247], [106.742, -6.228],
      [106.84, -6.283], [106.862, -6.292], [106.885, -6.284], [106.9, -6.3], [106.8, -6.29], [106.815, -6.3], [106.83, -6.275]];
    const MRG = MKR.map(([lon, lat]) => ring(lon, lat, 0.32, { color: 0xaab6c4 }));
    MRG.forEach((R, k) => { tl.to(R, { k: 1, duration: 0.4 }, tMik + 0.3 + k * 0.08); tl.to(R, { k: 0, duration: 0.4 }, t5 + 0.2); });
    const ROUTES = [[0, 1], [1, 2], [2, 3], [4, 5], [5, 6], [7, 8], [8, 9], [9, 10], [11, 12], [12, 13], [13, 7]];
    const MRA = ROUTES.map(([a, b], k) => arc("mikro-" + k, MKR[a][0], MKR[a][1], MKR[b][0], MKR[b][1], { lift: 0.0015, r: 0.0011, color: 0x8996a6 }));
    MRA.forEach((A, k) => { tl.to(A, { k: 1, duration: 1.1, ease: "power1.inOut" }, tMik + 0.6 + (k % 6) * 0.35); tl.to(A, { k: 0, duration: 0.4 }, t5 + 0.2); });
    // (the panel's M9 and the Indonesian reader's S7: the card in two lines, clear of the grid; "free" from the study's word list)
    tag(scene(tMik - 0.2, t5 + 0.3, "cut"), "Mikrotrans", (F("mikro_free") ? "free " : "") + "neighbourhood minibuses · frequency not known<em><b>" +
      nf(F("mikro_stops")) + "</b> of " + nf(F("tj_stops")) + " stops · drawn: grey runs and open rings</em>", LX, 112, tMik, t5, { cls: "plate", w: 600 });
    camR(tMik + 0.3, t5 - tMik, { camLon: 106.81, camLat: -6.43, camAlt: 0.26, tgtLon: 106.815, tgtLat: -6.235 }, "sine.inOut");
    // ── reach.5 · over the boundary: the rail lines stay lit; the cities and regencies around are greyed: their own buses and the
    //    angkot are not in the count; an angkot and a local bus drawn in grey outline beside the gloss ──
    const tOut = wx("reach.5", "Outside", 0), tTrn = wx("reach.5", "trains", -0.2), tSur = wx("reach.5", "surrounding", -0.2), tAng = wx("reach.5", "angkot,", -0.2);
    const BDTBC = D.units.filter((u) => !u.jakarta).map((u) => u.code), JKC = D.units.filter((u) => u.jakarta).map((u) => u.code);
    camR(t5 - 0.2, t6 - t5 + 0.2, { camLon: 106.86, camLat: -6.95, camAlt: 0.5, tgtLon: 106.84, tgtLat: -6.36 }, "sine.inOut");
    tl.set(RL, { hot: [...JKC, "-"] }, tOut - 0.05); tl.to(RL, { hotK: 0.1, duration: 0.5 }, tOut);
    RAILA.forEach((A, k) => tl.to(A, { k: 1, duration: 0.4 }, tTrn + (k % 20) * 0.02));
    RAILF.forEach((A, k) => tl.to(A, { k: 1, duration: 0.4 }, tTrn + 0.2 + (k % 20) * 0.02));
    heatOn(tSur, "r5-grey", Object.fromEntries(BDTBC.map((c) => [c, [150, 160, 172, 0.3]])), 0.45);
    place("not in the count<em>the cities’ and regencies’ own buses, and angkot</em>", 106.5, -6.36, tSur + 0.4, t6, { cls: "plate grey tl nw", w: 450, dx: -60, dy: -30, alt: 0.01 });
    const mA = scene(tAng - 0.2, t6 + 0.2, "cut");
    tag(mA, "Angkot", "a shared minibus", LX, 112, tAng, t6, { cls: "plate", w: 380 });
    // (the Indonesian reader's S8: an angkot, a short van with its side door open, and a local bus, in grey outline: not counted)
    const gA = layer(tAng, t6 + 0.2, "rise"), AX = LX, AY = 196;
    svgEl("rect", { x: AX - 16, y: AY, width: 470, height: 150, rx: 14, class: "vg-card" }, gA);
    const outl = (d) => svgEl("path", { d, class: "vg-grey" }, gA);
    outl(`M ${AX + 10} ${AY + 112} L ${AX + 10} ${AY + 62} Q ${AX + 12} ${AY + 46} ${AX + 30} ${AY + 44} L ${AX + 128} ${AY + 44} L ${AX + 156} ${AY + 72} L ${AX + 160} ${AY + 112} Z`);   // the angkot
    outl(`M ${AX + 38} ${AY + 56} L ${AX + 70} ${AY + 56} L ${AX + 70} ${AY + 78} L ${AX + 38} ${AY + 78} Z M ${AX + 124} ${AY + 52} L ${AX + 146} ${AY + 74} L ${AX + 124} ${AY + 74} Z`);
    outl(`M ${AX + 78} ${AY + 52} L ${AX + 104} ${AY + 52} L ${AX + 104} ${AY + 112} L ${AX + 78} ${AY + 112} Z`);              // its side door, open
    [AX + 40, AX + 132].forEach((cx) => svgEl("circle", { cx, cy: AY + 114, r: 13, class: "vg-grey" }, gA));
    outl(`M ${AX + 196} ${AY + 112} L ${AX + 196} ${AY + 36} Q ${AX + 196} ${AY + 26} ${AX + 206} ${AY + 26} L ${AX + 410} ${AY + 26} Q ${AX + 424} ${AY + 26} ${AX + 426} ${AY + 40} L ${AX + 430} ${AY + 112} Z`);   // the bus
    [0, 1, 2, 3, 4].forEach((k) => outl(`M ${AX + 210 + k * 40} ${AY + 40} L ${AX + 240 + k * 40} ${AY + 40} L ${AX + 240 + k * 40} ${AY + 70} L ${AX + 210 + k * 40} ${AY + 70} Z`));
    [AX + 236, AX + 386].forEach((cx) => svgEl("circle", { cx, cy: AY + 114, r: 14, class: "vg-grey" }, gA));
    T(gA, AX + 86, AY + 142, "angkot", "vg-cap", "middle"); T(gA, AX + 312, AY + 142, "a local bus", "vg-cap", "middle");
    tl.to(RL, { hotK: 0, duration: 0.4 }, t6 - 0.2); heatOff(t6 - 0.2);
    // ── reach.6 · a stop of any kind: Jakarta's tiles fill with light; of the hundred, 92 light; two plaques the same size; the camera
    //    pulls up and back; Jakarta's frequent-stop bar sinks while the 92 are lit (the statistician's S6) ──
    const tAny = wx("reach.6", "any", -0.2), tSays = wx("reach.6", "says", -0.1), tStudy = wx("reach.6", "study's", -0.2), tAgr = wx("reach.6", "agrees.", -0.2);
    RAILA.concat(RAILF).forEach((A) => tl.to(A, { k: 0, duration: 0.4 }, t6));                                // (an arc's k is how much of it is drawn)
    camR(t6 - 0.2, t7 - t6, { camLon: 106.84, camLat: -6.4, camAlt: 0.25, tgtLon: 106.84, tgtLat: -6.21 }, "sine.inOut");
    heatOn(tSays, "r6-tj", Object.fromEntries(JKC.map((c) => [c, [80, 200, 230, 0.3]])), 0.5);
    tl.to(litJ.slice(NJ, N92), { grow: 1, duration: 0.25, stagger: 0.025 }, tSays + 0.3);
    tl.to(BIGJ, { grow: 0, duration: 0.4 }, tSays);
    tl.to(dimB.concat(litB, [BIGB, GHB]), { grow: 0, duration: 0.4 }, t6 - 0.2);                  // (the motion designer's S10: no leftover grid under the subtitles)
    tag(scene(tSays - 0.2, t7, "cut"), "Within 500 m of any TransJakarta stop", "<span class='krow'>Jakarta’s transport agency (Dishub) <b>" + p1(F("tj_cover_agency")) + "%</b></span>" +
      "<span class='krow'>the study’s own count <b>" + p1(F("tj_cover_study")) + "%</b></span>", LX, 112, tSays + 0.3, t7 - 0.2, { cls: "plate key", w: 620 });
    // (the editor's S15: "92 of the hundred" tied to its grid by a leader)
    place(leader(70, 26, 0, 22) + "<b>" + N92 + "</b> of the hundred", BJ[9][0] + SP * 0.5, BJ[9][1], tSays + 1.4, t7 - 0.2, { cls: "plate tl nw", w: 220, dx: 70, dy: 26, alt: 0.004 });
    credit(t6 + 0.2, t7 - 0.2, "92.4%: Dinas Perhubungan DKI Jakarta, Busworld Southeast Asia 2026 slides · the study’s count: within 500 m in a straight line, TransJakarta’s timetable (July 2026)");
    // ── reach.7 · In short: the two hundreds from above; 24 lit in Jakarta, 1 around it; the third lamp lights amber in the row of
    //    five (the gantry's lamps, shown over the map) ──
    inShort("reach.7", t8 - 0.3);
    const tFewP = wx("reach.7", "people.", -0.4);
    heatOff(t7 - 0.4, 0.5); tl.to(litJ.slice(NJ, N92), { grow: 0, duration: 0.4 }, t7 - 0.3);
    tl.to(BIGJ, { grow: 1, duration: 0.5 }, t7 - 0.2); tl.to(dimB.concat(litB, [BIGB]), { grow: 1, duration: 0.4, stagger: 0.002 }, t7 - 0.2); tl.to(GHB, { grow: 1, duration: 0.5 }, t7 + 0.2);
    camR(t7 - 0.3, 2.0, { camLon: 106.75, camLat: -6.62, camAlt: 0.62, tgtLon: 106.76, tgtLat: -6.36 }, "power2.inOut");   // (the blocks right of the row of lamps, larger)
    camR(t7 + 1.75, t8 - t7 - 2.1, { camAlt: 0.6, camLon: 106.745 }, "sine.inOut");
    place("Jakarta<br><b>" + p1(F("reach_jkt")) + "%</b><em>a minimum</em>", BIGJ.lon, BIGJ.lat, t7 + 0.8, t8 - 0.2, { cls: "plate mid tl tealv", w: 190, dx: 26, dy: -40, alt: 0.03 });
    place("Bodetabek<br><b>" + p1(F("reach_bdt")) + "%</b><em>light: Jakarta’s height</em>", BIGB.lon, BIGB.lat, t7 + 1.0, t8 - 0.2, { cls: "plate mid tl tealv nw", w: 250, dx: 26, dy: -124, alt: 0.03 });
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
    studioOn(tCut8, { tx: H8.door[0] + 1.6, ty: 0.5, tz: laneZ(4), dist: 6.6, az: -34, el: 9, night: 0.45 }, 0.35);
    const M8 = veh("moto", "amber", H8.door[0] + 0.1, H8.door[2] + 0.25, tCut8 - 0.1, cEnd + 0.8, { s: 1.4 }); vSet(M8, tCut8 - 0.05);
    const STP8 = addU({ kind: "bars", x: -5.2, y: 0, z: laneZ(4) + 0.55, bars: [bx(-0.04, 0, 0.3, 0.08, 1.2, 0.08, "steelLit"), bx(-0.5, 1.12, 0, 1.0, 0.07, 0.7, "slate"),
      bx(-0.45, 0, -0.3, 0.9, 0.06, 0.06, "steelLit"), bx(-0.22, 1.25, 0.32, 0.44, 0.22, 0.04, "cyan")] }, tCut8 - 0.1, cEnd + 0.8);
    vSet(STP8, tCut8 - 0.05);
    const SG8 = spot(-5.2, 1.4, laneZ(4) + 0.9, tCut8, cEnd + 0.8, { size: 3.4, color: 0x7fe9ff, seed: 97 }); tl.to(SG8, { on: 0.9, duration: 0.5 }, tCut8 + 0.4);
    const W8 = spot(H8.win[0], H8.win[1], H8.win[2] + 0.05, tCut8, cEnd + 0.8, { size: 1.5, color: 0xffd9a0, seed: 98 }); tl.to(W8, { on: 1, duration: 0.4 }, tCut8 + 0.2);
    // (stage C, the panel's M1: the motorbike seen from its side, so its two wheels, body and handlebar read; the stop glows down the lane)
    camU(tCut8 + 0.2, cEnd - tCut8 + 0.6, { tx: H8.door[0] + 2.6, ty: 0.5, tz: laneZ(4), dist: 6.4, az: -4, el: 7 }, "sine.inOut");
  }
