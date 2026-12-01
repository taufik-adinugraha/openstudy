  // ═════════════ 9 · the air ═════════════
  // Over the skyline the two layers of hook.9 again: the gas, a smooth sheet over the road and the towers' lower floors, and
  // the fine dust; the camera rises through both, on into orbit: the real Earth, Java below; Sentinel-5P passes, its strip
  // sweeping western Java, once a day (place and instrument: the only orbit in the video). Back on the road: a weekday, the road
  // full and the sheet thick; a Sunday, the road thin and the sheet thinner; two lit bars, midweek and Sunday (26% lower). The
  // map: west along the coast to the plants and industry at Suralaya and Cilegon; a column over each place, its midweek level
  // dashed: Jakarta 26% lower, the plants 8% lower; no line joins them. Lebaran: streams of light leave Greater Jakarta; both
  // columns fall; the test card: failed. On a roof in the city a monitor; the dust as thick on a Sunday; the monitor's bar inside
  // a wide glass bracket. Dust drifts in from the city's edges. In short: the city from above on a Sunday, the sheet thinned,
  // the dust as it was, the amber card beside it. No lamp lights.
  {
    const c0 = BEG("air"), t1 = at("air.1"), t2 = at("air.2"), t3 = at("air.3"), t4 = at("air.4"), t5 = at("air.5");
    const t6 = at("air.6"), t7 = at("air.7"), t8 = at("air.8"), cEnd = END("air");
    chapKick("air", t1 + 0.4);
    const globeLab = (html, lon, lat, t0, t1x, o) => { o = o || {}; const w = o.w || 300;
      return label3d("space", plated(html, o.cls), { lon, lat, alt: 0.01, dx: o.dx == null ? 16 : o.dx, dy: o.dy == null ? -18 : o.dy }, t0, t1x, { cls: "place " + (o.cls || ""), w }); };
    // ── air.1 · over the skyline the two layers; the camera rises through both ──
    const tYes = wx("air.1", "yes.", -0.2), tDust = wx("air.1", "dust,", -0.3);
    tl.set(VEIL, { on: 0 }, c0); tl.to(VEIL, { on: 1, duration: 1.2 }, c0 + 0.4); tl.to(MOTES, { on: 0.9, duration: 1.2 }, c0 + 0.6);
    camU(c0 + 0.1, t1 - c0 + 0.2, { tx: TOWX - 4, ty: 1.4, tz: 1.0, dist: 22, az: -30, el: 6 }, "power2.inOut");
    camU(t1 + 0.4, t2 - t1 - 0.2, { tx: TOWX - 3, ty: 7.5, tz: 0.5, dist: 20, az: -24, el: 16 }, "power1.in");                           // rising through both
    // ── air.2 · orbit: the real Earth, Java below; Sentinel-5P passes, its strip sweeping western Java ──
    const tUp = t2 - 0.55, tNO2 = wx("air.2", "dioxide,", -0.3), tS5 = wx("air.2", "Sentinel-5P", -0.3), tOnce = wx("air.2", "once", -0.2);
    veilLight(tUp, { k: 0.6, in: 0.45, out: 0.7 }); studioOff(tUp + 0.05, 0.4);
    tl.set([VEIL, ...MOTES], { on: 0 }, tUp + 0.1);
    spaceOn(tUp, { lookLon: 107.0, lookLat: -6.7, lookR: 1, camLon: 108.2, camLat: -16.5, camDist: 1.45, clouds: 0.4, sunLon: 108, sunLat: -2 }, 0.6);
    tl.to(SP, { camLon: 107.4, camLat: -14.5, camDist: 1.33, lookLat: -6.5, duration: t3 - tUp - 0.4, ease: "sine.inOut" }, tUp + 0.2);
    // (stage C, the panel's M17: the craft was under the source strip, blown out, then gone. It now flies through the upper middle of
    //  the frame for most of the line, with its strip behind it, lit softly so its panels show)
    tl.set(SAT, { lon0: 110.2, lat0: -14.5, heading: 349, alt: 824, size: 0.0072, swathKm: 2600, veil: 0.12, paint: 0, from: 0, frame: 0, beam: 0, along: 0, moon: 0.55 }, tUp - 0.05);
    tl.set(SAT, { on: 1 }, tUp + 0.1); tl.set(SAT, { on: 0 }, t3 + 0.2);
    tl.fromTo(SAT, { along: 0 }, { along: 8.4, duration: t3 + 0.2 - tUp, ease: "none", immediateRender: false }, tUp);
    tl.to(SAT, { beam: 1, duration: 0.6 }, tS5);
    globeLab("<b>Jakarta</b>", 106.85, -6.2, tUp + 0.8, t3, { cls: "nodot plate", w: 150, dx: -75, dy: -46 });
    tag(scene(tNO2 - 0.2, t3 + 0.2, "cut"), "NO2: nitrogen dioxide", "a gas from burning fuel", LX, 112, tNO2, t3, { cls: "plate", w: 460 });
    globeLab("<small>Sentinel-5P</small>once a day, around " + F("s5p_time"), 109.4, -9.0, tS5 + 0.4, t3, { cls: "nodot plate", w: 330, dx: 20, dy: -150 });
    credit(tUp + 0.4, t3 - 0.1, "Earth: NASA Blue Marble · the satellite and its strip: a drawing · Contains modified Copernicus Sentinel data, Sentinel-5P TROPOMI");
    // ── air.3 · back on the road: a weekday, full, the sheet thick; a Sunday, thin, the sheet thinner; two lit bars ──
    const tSun = wx("air.3", "Sundays,", -0.2), tLow3 = wx("air.3", "lower", -0.3), tMid = wx("air.3", "midweek", -0.3), t26 = wx("air.3", "26", -0.1);
    const tDown = t3 - 0.1;
    veilLight(tDown + 0.1, { k: 0.55, in: 0.3, out: 0.55 }); spaceOff(tDown + 0.2, 0.3);
    studioOn(tDown + 0.1, { tx: TOWX - 7, ty: 1.6, tz: 1.0, dist: 24, az: -26, el: 12, night: 0.45 }, 0.4);
    tl.set(VEIL, { on: 1 }, tDown); tl.set(MOTES, { on: 0.9 }, tDown);
    trafOn(tDown + 0.1); trafDrive(tDown + 0.1, tSun - tDown + 0.6, 3, null, "none");
    // the Sunday: the road thins as the line begins, by TomTom's Sunday congestion against midweek at the satellite's hour (the
    // statistician's S12: not a hand-set one in six); the sheet thins a beat later, on "26", by the record's own ratio
    const NKEEP = Math.round(TRAF.length * F("sun_traffic_ratio")), KORD = TRAF.map((_, k) => k).sort((a, b) => ((a * 37) % 50) - ((b * 37) % 50));
    const KEEPS = new Set(KORD.slice(0, NKEEP));
    TRAF.forEach((v, k) => { if (!KEEPS.has(k)) vOff(v.it, tSun + 0.1 + (k % 10) * 0.05, 0.3); });
    TRAF.forEach((v, k) => { if (KEEPS.has(k)) tl.to(v.it, { x: "+=3.5", duration: t4 - tSun, ease: "none" }, tSun + 0.3); });
    tl.to(VEIL, { on: F("no2_sun"), duration: 1.4, ease: "sine.inOut" }, t26);
    // (the panel's S14: one meaning for blue, none: Sunday's bar in teal, the lit answer "for one gas, yes")
    const KA = 3.2, AB = cols3({ vals: [1, F("no2_sun")], x: TOWX - 9.5, dx: 1.3, z: 9.6, w: 0.9, K: KA, style: (i) => (i ? "cyan" : "rkSteel") }, t3, t4 + 0.4);
    AB.rise(0, tMid - 0.2, 0.8); AB.rise(1, tLow3, 0.9);
    lab3("a midweek day<em>with the same weather</em>", TOWX - 9.5, KA + 0.15, 9.6, tMid + 0.2, t4, "nmx up plate", { w: 220, dx: -230, dy: -8 });
    lab3("Sunday<b>" + Math.round(F("no2_sun_pct")) + "% lower</b>", TOWX - 8.2, F("no2_sun") * KA + 0.15, 9.6, tLow3 + 0.4, t4, "up plate", { w: 190, dx: 10, dy: -8 });
    // (the statistician's S13: the Sundays with a reading)
    tag(scene(tSun - 0.2, t4, "cut"), "NO2 over Jakarta", F("no2_sundays") + " Sundays with a reading, " + F("no2_y0") + " to " + F("no2_y1"), LX, 112, tSun, t4 - 0.2, { cls: "plate", w: 520 });
    // (the panel's M17: the bars' floor above the source strip)
    camU(tDown + 0.2, t4 - tDown - 0.3, { tx: TOWX - 8, ty: 1.2, tz: 5.6, dist: 21, az: -18, el: 18 }, "sine.inOut");
    credit(t3 + 0.3, t4 - 0.2, "NO2: Copernicus Sentinel-5P TROPOMI (Contains modified Copernicus Sentinel data) · weather: ERA5 · the study’s weather-adjusted ratio");
    // ── air.4 · the map: west along the coast to the plants and industry at Suralaya and Cilegon; a column over each place, its
    //    midweek level dashed: Jakarta 26% lower, the plants 8% lower; no line joins them; the camera holds both ──
    const PB = D.boxes.plants, PLON = (PB[0] + PB[2]) / 2, PLAT = (PB[1] + PB[3]) / 2, JLON = 106.84, JLAT = -6.21, KN = 0.06;
    const tAlso = wx("air.4", "also", -0.2), tPlants = wx("air.4", "plants", -0.3), tSingle = wx("air.4", "single", -0.3);
    const CJ = { lon: JLON, lat: JLAT, h: KN * F("no2_sun"), w: 0.032, color: 0x8fdcec, grow: 0, ghost: KN, ghostK: 0, ghostColor: 0xe4ebf2 };
    const CP = { lon: PLON, lat: PLAT, h: KN * F("no2_ctl"), w: 0.032, color: 0x8fdcec, grow: 0, ghost: KN, ghostK: 0, ghostColor: 0xe4ebf2 };
    RCOLS.push(CJ, CP);
    const tMap = t4 - 0.3;
    veilLight(tMap + 0.1, { k: 0.55, in: 0.3, out: 0.55 }); studioOff(tMap + 0.15, 0.3); trafOff(tMap + 0.2); tl.set([VEIL, ...MOTES], { on: 0 }, tMap + 0.4);
    reliefOn(tMap + 0.1, { camLon: JLON - 0.05, camLat: -6.5, camAlt: 0.55, tgtLon: JLON - 0.1, tgtLat: -6.2, fov: 34, night: 0.1, lightsK: 0.15, borders: 0.5 }, 0.5);
    tl.to([CJ], { grow: 1, ghostK: 1, duration: 0.7 }, tMap + 0.5);
    camR(tMap + 0.2, tPlants - tMap, { camLon: 106.45, camLat: -6.72, camAlt: 1.12, tgtLon: 106.45, tgtLat: -6.12 }, "sine.inOut");     // west along the coast
    tl.to([CP], { grow: 1, ghostK: 1, duration: 0.7 }, tPlants);
    const PMK = mk(PLON, PLAT, { h: 0.06, size: 0.6 }); tl.to(PMK, { on: 1, duration: 0.5 }, tPlants - 0.2); tl.to(PMK, { on: 0, duration: 0.4 }, t6 - 0.4);
    place("power plants and industry<em>Suralaya and Cilegon</em>", PLON, PLAT, tPlants + 0.2, t5 + 0.3, { cls: "plate tl", w: 280, dx: -300, dy: -70, alt: 0.01 });
    place("Jakarta<br><b>" + Math.round(F("no2_sun_pct")) + "% lower</b><em>on Sundays</em>", JLON, JLAT, tAlso - 0.4, t5 + 0.3, { cls: "plate mid tl tealv", w: 190, dx: 24, dy: -96, alt: 0.01 });
    place("<b>" + Math.round(F("no2_ctl_pct")) + "% lower</b><em>on Sundays</em>", PLON, PLAT, tPlants + 0.8, t5 + 0.3, { cls: "plate mid tl tealv", w: 160, dx: 24, dy: -96, alt: 0.01 });
    tag(scene(tSingle - 0.2, t5 + 0.2, "cut"), "", "a Sunday cannot single out traffic", LX, 112, tSingle, t5, { cls: "plate", w: 470 });
    credit(t4, t6 - 0.3, "NO2: Copernicus Sentinel-5P TROPOMI (Contains modified Copernicus Sentinel data) · map: geoBoundaries, EOxCloudless 2016");
    // ── air.5 · Lebaran: streams of light leave Greater Jakarta along the roads out; both columns fall; the test card: failed ──
    const tLeb = wx("air.5", "Lebaran,", -0.2), tLeave = wx("air.5", "leave", -0.4), tFailA = wx("air.5", "failed:", -0.2), tToo = wx("air.5", "plants", -0.3);
    camR(t5 - 0.3, t6 - t5 + 0.1, { camLon: 106.5, camLat: -6.8, camAlt: 1.2, tgtLon: 106.5, tgtLat: -6.16 }, "sine.inOut");
    // (stage C, the Indonesian reader's S12: mudik does not leave in a star. Three streams along the roads out, drawn as illustration:
    //  the widest east along the north coast (the Trans-Java toll road), one west to the ferry at Merak, one south-east toward Bandung)
    const ROUTES5 = [[[JLON, JLAT], [107.0, -6.25], [107.15, -6.3], [107.38, -6.32], 0.0034], [[JLON, JLAT], [106.63, -6.18], [106.35, -6.12], [106.15, -6.11], [105.99, -5.94], 0.0024],
      [[JLON, JLAT], [106.95, -6.36], [107.12, -6.5], [107.38, -6.62], 0.002]];
    const OUT = ROUTES5.flatMap((R, ri) => { const pts = R.slice(0, -1), r = R[R.length - 1];
      return pts.slice(1).map((q, k) => ({ A: arc("leb-" + ri + "-" + k, pts[k][0], pts[k][1], q[0], q[1], { lift: 0.004, r, color: 0xffe2b0 }), ri, k })); });
    OUT.forEach(({ A, ri, k }) => { tl.to(A, { k: 1, duration: 0.7, ease: "none" }, tLeave + ri * 0.2 + k * 0.6); tl.to(A, { k: 0, duration: 0.5 }, t6 - 0.4); });
    tl.to(RL, { lightsK: 0.05, duration: 1.2 }, tLeave + 0.6);
    tl.to(CJ, { h: KN * F("t10_jkt"), duration: 0.9, ease: "power2.inOut" }, tLeave + 0.8);
    tl.to(CP, { h: KN * F("t10_ctl"), duration: 0.9, ease: "power2.inOut" }, tToo);
    tag(scene(tLeb - 0.2, t6, "cut"), "Lebaran", "the holiday at the end of Ramadan", LX, 112, tLeb, tFailA - 0.3, { cls: "plate", w: 470 });
    const CARD = tag(scene(tFailA - 0.3, cEnd + 0.4, "cut"), "", "the Lebaran test: <b>failed</b><em>NO2 fell over the plants too</em>", LX, 112, tFailA, null, { cls: "ans plate amberans", w: 460 });
    tl.to(CARD, { autoAlpha: 0, duration: 0.3 }, t6 - 0.2); tl.to(CARD, { autoAlpha: 1, duration: 0.4 }, t8 + 0.3);
    // ── air.6 · on a roof in the city: a monitor; the dust drifting; a weekday, then a Sunday: as thick; its bar inside a wide
    //    glass bracket: no clear change ──
    const tGround = wx("air.6", "ground,", -0.3), tEmb = wx("air.6", "Embassy's", -0.3), tSun6 = wx("air.6", "Sundays,", -0.2), tNo6 = wx("air.6", "no", -0.2);
    reliefOff(t6 - 0.05, 0.4); tl.to(RCOLS.slice(-2), { grow: 0, ghostK: 0, duration: 0.3 }, t6 - 0.4);
    veilLight(t6, { k: 0.55, in: 0.3, out: 0.55 });
    const RT = TW[4], RX6 = TOWX + RT[0], RZ6 = RT[1], RH = RT[3], PBX = RX6 - 2.6, PBZ = RZ6 + 0.8;          // a lower tower's roof; the bar on the floor beside it
    // (stage C, the panel's M17: the camera tilted, so the monitor and its beam are whole)
    studioOn(t6, { tx: RX6, ty: RH + 0.9, tz: RZ6, dist: 11, az: -30, el: 14, night: 0.45 }, 0.4);
    tl.set(MOTES, { on: 0.9 }, t6); tl.set(VEIL, { on: 0.6 }, t6);
    const MON = addU({ kind: "bars", x: RX6, y: RH, z: RZ6, bars: [bx(-0.35, 0, 0, 0.7, 0.5, 0.5, "steelLit"), bx(-0.05, 0.5, 0, 0.1, 0.35, 0.1, "steelLit"), bx(-0.2, 0.85, 0, 0.4, 0.06, 0.25, "slate")] }, t6, t7 + 0.6);
    vOn(MON, t6 + 0.4);
    const BEAM = spot(RX6, RH + 1.0, RZ6, t6, t8, { size: 5.5, color: 0xdfe8f2, seed: 180 }); tl.to(BEAM, { on: 0.6, duration: 0.6 }, t6 + 0.6);
    const KP = 2.2, PMB = addU({ kind: "bars", x: PBX, y: 0, z: PBZ, bars: [{ x: 0, z: 0, w: 0.6, d: 0.6, h: F("pm_sun") * KP, style: "rkSteel", grow: 0 }] }, t6, t8 + 0.3);
    const BRK6 = addU({ kind: "outline", x: PBX, y: F("pm_lo") * KP, z: PBZ, w: 0.9, h: (F("pm_hi") - F("pm_lo")) * KP, d: 0.9, on: 0, color: 0xbfe0ff }, t6, t8 + 0.3);
    const MIDW = addU({ kind: "bars", x: 0, y: 0, z: 0, bars: [bx(PBX - 0.4, KP - 0.01, PBZ, 0.8, 0.02, 0.8, "rkSteel")] }, t6, t8 + 0.3);
    tl.to(PMB.bars[0], { grow: 1, duration: 0.8 }, tSun6); tl.to(BRK6, { on: 0.95, duration: 0.6 }, tNo6 - 0.2); tl.to(MIDW.bars, { grow: 1, duration: 0.4 }, tSun6);
    // (the Indonesian reader's M2: the monitors stopped in 2025; their readings' window on the plaque, from the record)
    lab3("US Embassy<em>" + ["", "one monitor", "two monitors", "three monitors"][F("pm_monitors")] + " · readings " + ym(F("pm_first")) + " to " + ym(F("pm_last")) + "</em>", RX6, RH + 0.2, RZ6, tEmb, t7 + 0.2,
      "nmx plate nw", { w: 470, dx: 34, dy: -12 });                            // (right of the monitor: clear of the bar's labels)
    tag(scene(t6, t7 + 0.2, "cut"), "PM2.5", "fine dust", LX, 112, wx("air.6", "particles", -0.2), t7, { cls: "plate", w: 300 });
    const DAYL = lab3("a weekday", PBX, KP + 0.3, PBZ, tGround, t7, "nmx up plate", { w: 300, dx: -320, dy: -150 });
    tl.set(DAYL, { innerHTML: '<span class="pl">Sunday against a midweek day</span>' }, tSun6);
    lab3("from " + Math.round((1 - F("pm_lo")) * 100) + "% lower to " + Math.round((F("pm_hi") - 1) * 100) + "% higher<b>no clear change</b>", PBX, F("pm_hi") * KP, PBZ, tNo6 + 0.3, t7 + 0.2, "up plate", { w: 300, dx: 40, dy: -40 });
    camU(t6 + 0.1, t7 - t6, { tx: (RX6 + PBX) / 2, ty: 3.2, tz: PBZ, dist: 15.5, az: -18, el: 13 }, "sine.inOut");
    credit(t6 + 0.3, t7 - 0.1, "Fine dust: the US Embassy’s monitors (U.S. Department of State), via OpenAQ · readings " + ym(F("pm_first")) + " to " + ym(F("pm_last")) + " · " + F("pm_sundays") + " Sundays with readings · weather: ERA5");
    // ── air.7 · the camera pulls up; dust drifts in over the city's edges: from chimneys, burning fields and the cities round it ──
    const tSrc = wx("air.7", "sources", -0.3), tOut7 = wx("air.7", "outside", -0.3);
    camU(t7 - 0.2, t8 - t7 + 0.2, { tx: TOWX - 2, ty: 2.4, tz: 0, dist: 34, az: -22, el: 34 }, "power2.inOut");
    // (dust drifting in on the wind: fine plumes from the chimneys and the cities to the west, from the burning fields to the east)
    const DFL = [[TOWX - 20, 3.6, -10.5, 1], [TOWX - 18, 2.2, 12.5, 1], [TOWX + 16, 0.6, 9.5, -1]].map(([x, y, z, dir], k) => {
      const it = addU({ kind: "gas", mode: "plume", color: "grey", n: 900, x: 0, z: 0, src: [x, y, z], run: 19, rise: 1.4, spread: 2.6, dir, size: 0.42, t: 0, on: 0, alpha: 0.55, life: 1, seed: 185 + k }, t7 - 0.2, cEnd + 0.4);
      clock(it, t7 - 2.2, cEnd + 0.4); tl.to(it, { on: 1, duration: 0.8 }, tSrc + k * 0.25); tl.to(it, { on: 0, duration: 0.5 }, t8 + 0.4); return it; });
    const CHIM = addU({ kind: "bars", x: TOWX - 20.5, y: 0, z: -10.5, bars: [{ x: 0, z: 0, w: 0.5, d: 0.5, h: 3.6, style: "slate", grow: 0 }, { x: 1.0, z: 0.3, w: 0.4, d: 0.4, h: 2.8, style: "slate", grow: 0 }] }, t7 - 0.2, t8 + 0.6);
    vOn(CHIM, tSrc - 0.2, 0.5);
    const FIRE = addU({ kind: "lights", n: 26, w: 4, d: 3, x: TOWX + 16, y: 0.15, z: 9.5, size: 0.9, color: 0xffa64d, k: 1, t: 0, on: 0, seed: 181 }, t7 - 0.2, t8 + 0.6);
    clock(FIRE, t7 - 0.2, t8 + 0.6); tl.to(FIRE, { on: 0.8, duration: 0.5 }, tSrc + 0.3); tl.to(FIRE, { on: 0, duration: 0.4 }, t8 + 0.2);
    const TOWN = addU({ kind: "bars", x: TOWX - 18, y: 0, z: 12.5, bars: [[0, 0, 1.6], [1.0, 0.4, 2.2], [-0.9, 0.6, 1.3], [0.4, -0.8, 1.8]].map(([dx, dz, h]) => ({ x: dx, z: dz, w: 0.8, d: 0.8, h, style: "slate", grow: 0 })) }, t7 - 0.2, t8 + 0.6);
    vOn(TOWN, tSrc + 0.5, 0.5);
    [CHIM, TOWN].forEach((it) => tl.to(it.bars, { grow: 0, duration: 0.4 }, t8 + 0.2));
    tag(scene(tOut7 - 0.2, t8, "cut"), "ITB, 2026", Math.round(F("itb_pct") * 10) / 10 + "% of Jakarta’s fine dust would come from the cities around it,<br>even if Jakarta emitted none", LX, 112, tOut7, t8 - 0.2, { cls: "plate", w: 720 });
    // (stage C, the editor's S7: the outside figure with its own source strip)
    credit(tOut7, t8 - 0.1, "Fine dust from the cities around Jakarta: " + F("itb_src"));
    // ── air.8 · In short: the city from above on a Sunday: the sheet thinned, the dust as it was, the amber card beside it ──
    inShort("air.8", cEnd - 0.2);
    tl.to(VEIL, { on: F("no2_sun") * 0.45, duration: 1.0 }, t8);
    [MON, PMB, MIDW].forEach((it) => tl.to(it.bars, { grow: 0, duration: 0.3 }, t7 + 0.2)); tl.to(BRK6, { on: 0, duration: 0.3 }, t7 + 0.2); tl.to(BEAM, { on: 0, duration: 0.3 }, t7 + 0.2);
    camU(t8 - 0.2, 2.0, { tx: TOWX - 1, ty: 1.0, tz: 0.5, dist: 30, az: -14, el: 58 }, "power2.inOut");
    camU(t8 + 1.8, cEnd - t8 - 2.1, { az: -8, dist: 29.5 }, "sine.inOut");
    tl.set(CARD, { y: 66 }, t8 + 0.2);                                                       // (under the In-short kicker)
    tag(scene(t8 + 0.4, cEnd - 0.1, "cut"), "On Sundays", "<span class='krow'>NO2 over Jakarta: <b>" + Math.round(F("no2_sun_pct")) + "% lower</b></span><span class='krow'>fine dust: <b>no clear change</b></span>",
      LX, 320, t8 + 1.0, cEnd - 0.3, { cls: "plate key", w: 460 });
    tl.to([VEIL, ...MOTES], { on: 0, duration: 0.6 }, cEnd + 0.3);
  }
