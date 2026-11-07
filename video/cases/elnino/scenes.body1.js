  // ═════════════ 2 · how strong is this El Niño? (the globe with NOAA's measured warmth; the indices as columns of light) ═════════════
  {
    const c0 = START("strength") + 0.3, t2 = at("strength.2", -0.3), t3 = at("strength.3", -0.3), t4 = at("strength.4", -0.3);
    const tW = word("strength.1", "warming", -0.2), tMv = word("strength.1", "moves", -0.2), tPv = word("strength.3", "previous", -0.2);
    globeOn(c0, { camLon: 158, camLat: 2, camDist: 3.45, sunLon: 172, clouds: 0.5, shiftX: 0.3 }, { fin: 0.9 });
    tl.set(SP.drape, { tex: "t-sst26", k: 0 }, c0 - 0.02); tl.set(SP.regions[0], { k: 0 }, c0 - 0.02);
    tl.to(SP, { camLon: 172, camLat: 1, camDist: 3.25, sunLon: 186, duration: t2 - c0, ease: "sine.inOut" }, c0);
    tl.to(SP, { camLon: 214, camLat: 3, camDist: 3.35, sunLon: 222, shiftX: 0.18, duration: 3.0, ease: "sine.inOut" }, t2);
    tl.to(SP, { camLon: 219, camDist: 3.2, duration: t4 - t2 - 3.0, ease: "sine.inOut" }, t2 + 3.0);
    tl.to(SP.drape, { k: 1, duration: 1.6, ease: "sine.inOut" }, tW);
    tl.set(SP.storm, { lon: 122, lat: -2, r: 13, k: 0 }, c0);
    tl.to(SP.storm, { k: 0.9, duration: 0.8 }, word("strength.1", "comes", -0.4));
    tl.to(SP.storm, { lon: 168, r: 15, duration: 2.8, ease: "power1.inOut" }, tMv);
    tl.to(SP.storm, { k: 0, duration: 0.8 }, t2 + 0.6);
    gpl("Indonesia", 114, 3, c0 + 0.6, t2 + 0.4, { w: 220 });
    gpl("<small>El Niño</small>the Pacific along the equator, warmer than normal", 178, 8, tW + 0.6, t2 + 0.2, { w: 360, dx: -180, dy: -110, cls: "mid nodot" });
    // where it is measured: the Niño 3.4 box lights on the sea
    tl.to(SP.regions[0], { k: 0.6, duration: 0.9, ease: "power2.out" }, word("strength.2", "patch", -0.2));
    gpl("<small>Niño 3.4</small>where El Niño is measured", 215, -5, word("strength.2", "called", -0.2), t4, { w: 330, dx: -250, dy: 22 });
    // the weekly index: the latest weeks, then 2015's peak week, each as NOAA's satellites and buoys measured the sea
    const m = scene(c0, t4 + 0.1, "cut");
    kinPart(m, "strength.1", 0, 6, { x: LX, y: 190, w: 760, size: 74, em: ["strong"], out: t2 });
    const st = STAMP(m, LX, 780, 760); st.textContent = "Week of " + longDate(D.sst["2026"].centre); on(st, tW, t4, { in: 0.35, y: 8 });
    qk(m, "NOAA's traditional weekly index", LX, 200, 760, t3 + 0.2, t4);
    const cv = counter1(m, "", "+0.0 °C", "weeks centred on " + dayMonth(F("weekly_d_before")) + " and " + longDate(F("weekly_d")), LX, 250); cv.style.maxWidth = "600px";
    on(cv, word("strength.3", "patch", -0.2), t4, { in: 0.3, y: 10 }); roll(cv.querySelector(".cnt-n"), F("weekly_v"), word("strength.3", "read", -0.1), 1.0, (v) => "+" + v.toFixed(1) + " °C");
    note(m, "The highest since that weekly record began, in " + F("weekly_first").slice(0, 4) + ".", LX, 400, 560, word("strength.3", "highest", -0.2), t4);
    tl.to(SP.drape, { k: 0.08, duration: 0.45, ease: "sine.in" }, tPv - 0.1);
    tl.set(SP.drape, { tex: "t-sst15" }, tPv + 0.36);
    tl.to(SP.drape, { k: 1, duration: 0.6, ease: "sine.out" }, tPv + 0.38);
    tl.set(st, { textContent: "Week of " + longDate(D.sst["2015"].centre) }, tPv + 0.36);
    const cp = counter1(m, "gold sm", sgn(F("weekly_prev"), 1) + " °C", "the previous high: week of " + longDate(F("weekly_prev_d")), LX, 470); cp.style.maxWidth = "600px";
    on(cp, tPv + 0.4, t4, { in: 0.3, y: 10 });
    CRED1(c0 + 0.4, t3, "Earth: NASA Blue Marble · " + SSTC("2026"));
    CRED1(t3, tPv + 0.3, "NOAA Climate Prediction Center, weekly Niño 3.4 (read " + longDate(F("weekly_read")) + ") · " + SSTC("2026"));
    CRED1(tPv + 0.3, t4, "NOAA Climate Prediction Center, weekly Niño 3.4 · " + SSTC("2015"));
    globeOff(t4 + 0.2);
    tl.set(SP.regions[0], { k: 0 }, t4 + 0.3);
  }
  // the official index: July to September, then August to October, as four columns of light; why the two indices disagree
  const OFF = { x: [-3.3, -1.1, 1.1, 3.3], y: ["1997", "2015", "2023", "2026"], K: 1.45 };
  {
    const t4 = at("strength.4", -0.3), t5 = at("strength.5", -0.3), t6 = at("strength.6", -0.3), t1 = end("strength.5", 0.35);
    const t97 = word("strength.4", "only", -0.2);
    shot(t4, t1, { tx: 0, ty: 2.7, tz: 0, dist: 18.5, az: -24, el: 14, shiftX: 0.2, shiftY: -0.13 }, { fin: 0.6, fout: 0.4 });
    move(t4, t5 - t4, { az: -12, el: 10, dist: 17.2 });
    move(t5, t1 - t5, { az: -4, dist: 16.6 });
    const B = addU({ kind: "bars", bars: OFF.y.map((y, i) => ({ x: OFF.x[i], z: 0, w: 1.3, d: 1.3, h: D.enso.rel[y] * OFF.K, style: y === "2026" ? "rkAmber" : "rkSteel", grow: 0, laser: true, zap: 0 })) }, t4, t1 + 0.05);
    B.bars.forEach((b, i) => { tl.to(b, { grow: 1, duration: 1.0, ease: "power3.out" }, t4 + 0.5 + i * 0.22); zap3(b, t4 + 0.5 + i * 0.22, 1.0); });
    zap3(B.bars[0], t97 + 0.3, 0.9);
    OFF.y.forEach((y, i) => lab(y, OFF.x[i], 0, 1.1, t4 + 0.7 + i * 0.22, t1, "lab34", { w: 150, dy: 10 }));
    OFF.y.forEach((y, i) => lab(sgn(D.enso.rel[y], 2), OFF.x[i], D.enso.rel[y] * OFF.K, 0, word("strength.4", "degrees", -0.4) + (y === "2026" ? 0 : 0.5), t5 + 0.2, "val" + (y === "2026" ? " hot" : ""), { w: 150, dy: -64 }));
    // August to October: each column grows to its next three-month value
    B.bars.forEach((b, i) => tl.to(b, { h: D.enso.rel_aso[OFF.y[i]] * OFF.K, duration: 1.0, ease: "power2.inOut" }, t5 + 0.3 + i * 0.05));
    OFF.y.forEach((y, i) => lab(sgn(D.enso.rel_aso[y], 2), OFF.x[i], D.enso.rel_aso[y] * OFF.K, 0, t5 + 1.0, t1, "val" + (y === "2026" ? " hot" : ""), { w: 150, dy: -64 }));
    const m = scene(t4, t1, "cut");
    qk(m, "NOAA's official index · July to September", LX, 200, 760, t4 + 0.4, t5 + 0.2);
    qk(m, "NOAA's official index · August to October", LX, 200, 760, t5 + 0.3, t1);
    note(m, "Since " + F("roni_first") + ", only <em>1997</em> stood higher at this point of the season.", LX, 252, 600, t97, t1);
    CRED1(t4 + 0.4, t1, "NOAA Climate Prediction Center: the relative Oceanic Niño Index, three-month seasons, 1950 to 2026");
    void t6;
  }
  {
    // why they disagree: the whole tropical ocean has warmed. December 1997's warmth against normal, then October 2026's: warm water
    // everywhere, not only on the equator. Then the two indices for July to September 2026 as one column: the traditional one counts
    // that warming (the glass), the official one takes it out (the solid part)
    const t6 = at("strength.6", -0.3), tWr = word("strength.6", "warmer", -0.4), tTr = word("strength.6", "traditional", -0.3), tOut = word("strength.6", "takes", -0.2);
    const t7 = at("strength.7", -0.3), t8 = at("strength.8", -0.3);
    globeOn(t6, { camLon: 178, camLat: -6, camDist: 3.55, sunLon: 190, clouds: 0.35, shiftX: 0.26 }, { fin: 0.5 });
    tl.set(SP.drape, { tex: "t-sst97", k: 0 }, t6 - 0.02);
    tl.to(SP.drape, { k: 1, duration: 0.6 }, t6 + 0.1);
    tl.to(SP, { camLon: 168, camDist: 3.75, duration: tTr - t6, ease: "sine.inOut" }, t6);
    tl.to(SP.drape, { k: 0.08, duration: 0.4 }, tWr - 0.2); tl.set(SP.drape, { tex: "t-sst26" }, tWr + 0.22); tl.to(SP.drape, { k: 1, duration: 0.6 }, tWr + 0.24);
    const m0 = scene(t6, tTr, "cut");
    kinPart(m0, "strength.6", 0, 3, { x: LX, y: 190, w: 760, size: 74, em: ["disagree?"], out: tTr });
    const s0 = STAMP(m0, LX, 780, 760); s0.textContent = "Week of " + longDate(D.sst["1997"].centre); on(s0, t6 + 0.3, tTr, { in: 0.3, y: 8 });
    tl.set(s0, { textContent: "Week of " + longDate(D.sst["2026"].centre) }, tWr + 0.22);
    CRED1(t6 + 0.2, tWr + 0.2, "Earth: NASA Blue Marble · " + SSTC("1997"));
    CRED1(tWr + 0.2, tTr, "Earth: NASA Blue Marble · " + SSTC("2026"));
    globeOff(tTr + 0.3);
    // the studio: one column for July to September 2026
    const K = 1.6, tr = D.enso.trad["2026"], rl = D.enso.rel["2026"];
    shot(tTr, t8 + 0.05, { tx: 0.3, ty: 2.2, tz: 0, dist: 15.5, az: -26, el: 12, shiftX: 0.22, shiftY: 0.02 }, { fin: 0.5, fout: 0.4 });
    move(tTr, t7 - tTr, { az: -12, dist: 14.8 });
    const G = addU({ kind: "column", x: 0, z: 0, w: 2.0, d: 2.0, h: tr * K, grow: 0, on: 1, color: 0xffb27a }, tTr, t7 + 0.05);
    const Bs = addU({ kind: "bars", bars: [{ x: 0, z: 0, w: 1.55, d: 1.55, h: rl * K, style: "rkBlue", grow: 0 }] }, tTr, t8 + 0.05);
    tl.to(G, { grow: 1, duration: 0.9, ease: "power2.out" }, tTr + 0.2);
    tl.to(Bs.bars[0], { grow: 1, duration: 1.0, ease: "power2.out" }, tTr + 0.6);
    lab("<small>Traditional index</small>" + sgn(tr, 2) + " °C", 0, tr * K, 0, tTr + 0.5, tOut + 0.4, "val hot", { w: 320, dx: 60, dy: -40 });
    spot("the warming of the whole tropical ocean, counted as El Niño", 1.05, (tr + rl) / 2 * K, 0, word("strength.6", "counts", -0.2), tOut + 0.6, { w: 330 });
    tl.to(G, { h: rl * K + 0.02, duration: 1.0, ease: "power2.inOut" }, tOut + 0.2);
    tl.to(G, { on: 0, duration: 0.6 }, tOut + 1.0);
    lab("<small>Official, relative index</small>" + sgn(rl, 2) + " °C", 0, rl * K, 0, tOut + 0.6, t7, "val cy", { w: 340, dx: 150, dy: -40 });
    lab("July to September 2026", 0, 0, 1.3, tTr + 0.6, t7, "lab34 soft", { w: 360, dy: 12 });
    const m1 = scene(tTr, t7, "cut");
    note(m1, F("relative_text"), LX, 200, 560, tOut, t7);
    CRED1(tTr + 0.2, t7, "NOAA Climate Prediction Center: the traditional and the relative Oceanic Niño Index, July to September 2026");
    // NOAA's chance: October to December passing +2.5 °C, stronger than any El Niño since 1950
    const tCh = word("strength.7", "83", -0.3), tPs = word("strength.7", "pass", -0.2);
    move(t7, t8 - t7, { az: -2, el: 9, dist: 16.5, ty: 2.6 });
    const TH = addU({ kind: "bars", bars: [{ x: -2.0, y: F("noaa_threshold") * K - 0.03, z: 0, h: 4.0, t: 0.06, d: 2.6, style: "rkSteel", grow: 0, axis: "x" }] }, t7, t8 + 0.05);
    tl.to(TH.bars[0], { grow: 1, duration: 0.8, ease: "power2.out" }, tPs);
    lab("+" + F("noaa_threshold").toFixed(1) + " °C<em>stronger than any El Niño since " + F("roni_first") + "</em>", 0, F("noaa_threshold") * K, 0, tPs + 0.3, t8, "val", { w: 420, dy: -110 });
    lab(sgn(rl, 2) + " °C<em>July to September 2026</em>", 0, rl * K, 0, t7 + 0.3, t8, "val cy", { w: 300, dx: 60, dy: -40 });
    const m2 = scene(t7, t8, "cut");
    qk(m2, "On the official index: not yet", LX, 200, 760, t7 + 0.2, t8);
    const c = counter1(m2, "", "0%", "NOAA's chance, on " + longDate(F("noaa_date")) + ", that October to December 2026 passes it", LX, 250); c.style.maxWidth = "620px";
    on(c, tCh - 0.1, t8, { in: 0.3, y: 10 }); roll(c.querySelector(".cnt-n"), F("noaa_chance"), tCh, 1.1, (v) => Math.round(v) + "%");
    CRED1(t7 + 0.2, t8, "NOAA Climate Prediction Center, ENSO diagnostic discussion of " + longDate(F("noaa_date")));
  }
  {
    // the Indian Ocean: the globe turns west; the Dipole's two boxes light; the In short over the turning Earth
    const t8 = at("strength.8", -0.3), t9 = at("strength.9", -0.3), tE = END("strength") + 0.1;
    const tS = word("strength.8", "Sumatra", -0.3), tPo = word("strength.8", "positive", -0.2), tBu = word("strength.8", "Australia's", -0.2);
    globeOn(t8, { camLon: 74, camLat: -6, camDist: 3.3, sunLon: 86, clouds: 0.45, shiftX: 0.26 }, { fin: 0.7 });
    tl.set(SP.drape, { tex: "t-sst26", k: 0.85 }, t8 - 0.02);
    tl.to(SP, { camLon: 88, camLat: -4, camDist: 2.95, sunLon: 98, duration: t9 - t8, ease: "sine.inOut" }, t8);
    tl.to(SP.regions[2], { k: 1, duration: 0.8 }, tS);
    tl.to(SP.regions[1], { k: 1, duration: 0.8 }, tPo);
    gpl("<small>Off Sumatra and Java</small>in a positive Dipole, cooler than normal", 100, -10, tS + 0.3, t9, { w: 330, dx: -348, cls: "rt" });
    gpl("<small>The western Indian Ocean</small>warmer", 70, 10, tPo + 0.2, t9, { w: 300, dx: -320, cls: "rt" });
    const m = scene(t8, t9, "cut");
    kinPart(m, "strength.8", 0, 5, { x: LX, y: 190, w: 700, size: 64, em: ["Indian"], out: t9 });
    note(m, "Australia's Bureau of Meteorology, " + longDate(F("iod_date")) + ": the Dipole neutral, its weekly values above the positive threshold for " + F("iod_weeks") + " weeks in a row; a positive Dipole expected to develop.", LX, 380, 560, tBu, t9);
    CRED1(t8 + 0.3, t9, "Earth: NASA Blue Marble · " + SSTC("2026") + " · Dipole boxes: NOAA PSL · Bureau of Meteorology");
    tl.to(SP, { camLon: 150, camLat: 0, camDist: 3.6, sunLon: 164, shiftX: 0.34, duration: tE - t9, ease: "sine.inOut" }, t9);
    tl.to([SP.regions[1], SP.regions[2]], { k: 0, duration: 0.6 }, t9);
    inShort("strength.9", { em: ["strongest", "record;", "second"], w: 860 });
    CRED1(t9 + 0.2, tE - 0.1, "Earth: NASA Blue Marble · " + SSTC("2026") + " · NOAA Climate Prediction Center");
    globeOff(tE + 0.2);
  }

  // ═════════════ 3 · from the Pacific to the paddy (the globe, then Java in relief: the rule, the regencies, the seasons) ═════════════
  {
    const c0 = START("reach") + 0.3, t2 = at("reach.2", -0.3), t3 = at("reach.3", -0.3), tEl = word("reach.2", "El", -0.2), tDr = word("reach.2", "drift", -0.3);
    globeOn(c0, { camLon: 196, camLat: 1, camDist: 3.3, sunLon: 206, clouds: 0.45, shiftX: 0.22 }, { fin: 0.8 });
    tl.set(SP.drape, { tex: "t-sst26", k: 0.75 }, c0 - 0.02);
    tl.to(SP, { camLon: 150, camLat: -2, camDist: 3.45, sunLon: 162, duration: t2 - c0 + 1.5, ease: "sine.inOut" }, c0);
    tl.to(SP, { camLon: 140, camDist: 3.25, duration: t3 - t2 - 1.5, ease: "sine.inOut" }, t2 + 1.5);
    tl.set(SP.storm, { lon: 116, lat: -2, r: 13, k: 0 }, c0);
    tl.to(SP.storm, { k: 1, duration: 1.0 }, word("reach.2", "rains", -0.4));
    tl.to(SP.storm, { lon: 170, r: 16, duration: 3.2, ease: "power1.inOut" }, tDr);
    tl.to(SP.drape, { k: 1, duration: 1.0 }, tEl);
    gpl("<small>Normally</small>rising air and rain over Indonesia", 116, 9, word("reach.2", "Normally", -0.1), tDr, { w: 320 });
    gpl("<small>In an El Niño year</small>the rain drifts east with the warm water", 156, 8, tDr + 0.6, t3, { w: 340, dx: -358, cls: "rt" });
    gpl("Indonesia dries", 110, -4, word("reach.2", "dries", -0.3), t3, { w: 240, cls: "rt", dx: -260 });
    const m = scene(c0, t3, "cut");
    kinPart(m, "reach.1", widx("reach.1", "how"), 99, { x: LX, y: 190, w: 760, size: 70, em: ["rice", "field"], out: t2 + 1.0 });
    CRED1(c0 + 0.4, t3, "Earth: NASA Blue Marble · " + SSTC("2026") + " · rain clouds drawn to show where the rain goes");
    tl.to(SP, { camDist: 2.2, camLat: -10, duration: 0.8, ease: "power2.in" }, t3 - 0.5);
    globeOff(t3 + 0.3);
    tl.set(SP.storm, { k: 0 }, t3 + 0.4);
  }
  // Java at dusk, from the south; a ribbon of months along the bottom
  const RIB = { x0: LX, x1: RX, y: 796 };
  {
    // reach.3: planting waits for the rains, the harvest waits for planting; El Niño can push both two months later
    const t3 = at("reach.3", -0.3), t4 = at("reach.4", -0.3), tPl = word("reach.3", "planting", -0.2), tHv = word("reach.3", "harvest", -0.2), tDl = word("reach.3", "delay", -0.2);
    reliefOn(t3, Object.assign({}, JAVA, { camAlt: 9, camLat: -19, borders: 0.3 }));
    tl.to(RL, { camAlt: JAVA.camAlt, camLat: JAVA.camLat, duration: 2.4, ease: "power2.out" }, t3);
    tl.to(RL, { camLon: JAVA.camLon - 1.0, tgtLon: JAVA.tgtLon - 0.8, duration: t4 - t3 - 2.4, ease: "sine.inOut" }, t3 + 2.4);
    const g = layer(t3 + 0.2, t4 + 0.2), M0 = Date.UTC(2026, 8, 1), M1 = Date.UTC(2027, 5, 1), X = (y, mo, d) => RIB.x0 + ((Date.UTC(y, mo - 1, d) - M0) / (M1 - M0)) * (RIB.x1 - RIB.x0);
    svgEl("rect", { x: 0, y: 690, width: 1920, height: 200, fill: "url(#pp-low)" }, g);
    on(svgEl("line", { x1: RIB.x0, x2: RIB.x1, y1: RIB.y, y2: RIB.y, class: "rib-track" }, g), t3 + 0.3, null, { in: 0.4 });
    for (let k = 0; k < 9; k++) { const y = k < 4 ? 2026 : 2027, mo = ((8 + k) % 12) + 1, xx = X(y, mo, 1), tk = svgEl("g", {}, g);
      svgEl("line", { x1: xx, x2: xx, y1: RIB.y - 7, y2: RIB.y + 7, class: "rib-tick" }, tk); T(tk, xx + 8, RIB.y + 30, MON[mo - 1].slice(0, 3), "rib-mo"); on(tk, t3 + 0.35 + k * 0.04, null, { in: 0.3 }); }
    // the usual planting window (late October to early December, years without El Niño or La Niña) and the usual biggest month, March
    const pA = X(2026, 10, 21), pB = X(2026, 12, 10), hA = X(2027, 3, 1), hB = X(2027, 4, 1), sh = X(2026, 11, 1) - X(2026, 9, 1);
    const plant = svgEl("g", {}, g), harv = svgEl("g", {}, g);
    svgEl("rect", { x: pA, y: RIB.y - 11, width: pB - pA, height: 22, rx: 6, class: "rib-block" }, plant); T(plant, (pA + pB) / 2, RIB.y - 26, "planting", "rib-cy", "middle");
    svgEl("rect", { x: hA, y: RIB.y - 11, width: hB - hA, height: 22, rx: 6, class: "rib-block hot" }, harv); T(harv, (hA + hB) / 2, RIB.y - 26, "harvest", "rib-hot", "middle");
    on(plant, tPl, null, { in: 0.35, y: -10 }); on(harv, tHv, null, { in: 0.35, y: -10 });
    tl.to([plant, harv], { x: sh, duration: 1.4, ease: "power2.inOut" }, tDl + 0.2);
    const ar = svgEl("path", { d: "M" + (pA + 4) + " " + (RIB.y - 70) + "H" + (pA + sh - 6) + "M" + (pA + sh - 18) + " " + (RIB.y - 79) + "L" + (pA + sh - 6) + " " + (RIB.y - 70) + "L" + (pA + sh - 18) + " " + (RIB.y - 61), class: "rib-arrow" }, g);
    on(ar, tDl + 0.6, null, { in: 0.3 }); say(g, pA + sh / 2, RIB.y - 86, "up to two months later", "rib-hot", "middle", tDl + 0.8);
    const m = scene(t3, t4, "cut");
    note(m, "In years without El Niño or La Niña, Java's main rice crop is planted between late October and early December (Naylor et al., 2007). In most years, March brings the biggest harvest (BPS).", LX, 170, 620, tPl + 0.3, t4);
    CRED1(t3 + 0.4, t4, "Naylor et al. 2007, PNAS · BPS, monthly harvests 2018 to 2026 · " + CREDREL);
  }
  {
    // reach.4: BMKG's rule, acted out on one regency's season: Indramayu, 2020/21, the rain in each ten-day stretch from the study's
    // record; the false starts light and fall back; the start of the rains when three stretches in a row pass 50 mm
    const t4 = at("reach.4", -0.3), t5 = at("reach.5", -0.3), O = D.onset, ex = O.example, R0 = REG[ex.code];
    const tDa = word("reach.4", "first", -0.2), tMm = word("reach.4", "millimetres", -0.6), tTw = word("reach.4", "followed", -0.1);
    tl.to(RL, { camLon: R0.lon + 0.2, camLat: -11.6, camAlt: 2.8, tgtLon: R0.lon, tgtLat: R0.lat, shiftX: 0.16, shiftY: -0.08, duration: 2.2, ease: "sine.inOut" }, t4);
    tl.to(RL, { camLon: R0.lon + 0.9, camAlt: 2.6, duration: t5 - t4 - 2.2, ease: "sine.inOut" }, t4 + 2.2);
    tl.set(RL, { hot: [ex.code, "-"], hotK: 0, hotLift: 0 }, t4);
    tl.to(RL, { hotK: 1, hotLift: 0.06, duration: 0.7 }, t4 + 0.6);
    tl.to(RL, { hotK: 0, hotLift: 0, duration: 0.5 }, t5 - 0.2);
    place("<small>" + ex.name + "</small>the " + ex.season + "/" + String(ex.season + 1).slice(2) + " season", R0.lon, R0.lat, t4 + 0.8, t5, { w: 280 });
    const S = ex.stretches, n = S.length, g = layer(t4 + 0.2, t5 + 0.1), x0 = LX + 40, bw = 76, gap = 22, base = 800, Hk = 1.35, mx = Math.max(...S.map((s) => s.mm));
    svgEl("rect", { x: 0, y: 470, width: 1920, height: 420, fill: "url(#pp-low)" }, g);
    const bars = S.map((s, i) => vb(g, x0 + i * (bw + gap), base, bw, s.mm * Hk, "steel", tDa + i * 0.06, 0.6));
    [0, 1, 2].forEach((k) => { const i = ex.onset_index + k, b = block(g, x0 + i * (bw + gap), base - S[i].mm * Hk, bw, S[i].mm * Hk, "cy"); on(b, tTw + 0.1 + k * 0.15, null, { in: 0.3 }); });
    S.forEach((s, i) => { if (i % 2 === 0) say(g, x0 + i * (bw + gap) + bw / 2, base + 30, s.label, "tick-s", "middle", tDa + i * 0.06); });
    const thr = svgEl("line", { x1: x0 - 20, x2: x0 + n * (bw + gap), y1: base - O.rule.mm * Hk, y2: base - O.rule.mm * Hk, class: "thr" }, g);
    on(thr, tMm, null, { in: 0.4 }); say(g, x0 - 20, base - O.rule.mm * Hk - 14, O.rule.mm + " mm in ten days", "rib-lab", "start", tMm + 0.1);
    // the false starts: past 50 mm, but the next two are not; then the start, three in a row
    ex.false_starts.forEach((i, k) => { const b = bars[i]; tl.to(b, { opacity: 0.35, duration: 0.25, yoyo: true, repeat: 1 }, tMm + 0.5 + k * 0.4); });
    const i0 = ex.onset_index, xa = x0 + i0 * (bw + gap), xb = x0 + (i0 + 3) * (bw + gap) - gap;
    const br = svgEl("path", { d: "M" + xa + " " + (base - mx * Hk - 26) + "V" + (base - mx * Hk - 40) + "H" + xb + "V" + (base - mx * Hk - 26), class: "rib-arrow" }, g);
    on(br, tTw + 0.5, null, { in: 0.3 }); say(g, (xa + xb) / 2, base - mx * Hk - 56, "the rains begin: " + longDate(ex.onset_date), "rib-cy", "middle", tTw + 0.6);
    void mx;
    const m = scene(t4, t5, "cut");
    qk(m, "A dasarian: a ten-day stretch", LX, 170, 700, word("reach.4", "dasarian", -0.3), t5);
    CRED1(t4 + 0.4, t5, "The rule: BMKG · the rain: CHIRPS (Climate Hazards Center, UC Santa Barbara), the study's record · " + CREDREL);
  }
  {
    // reach.5: every rice regency of Java lights as its rains usually begin; the study's counts stand beside them
    const t5 = at("reach.5", -0.3), t6 = at("reach.6", -0.3), tJ = word("reach.5", "Java's", -0.2), tSe = word("reach.5", "seasons", -0.3);
    tl.to(RL, Object.assign({}, JAVA, { duration: 2.0, ease: "sine.inOut" }), t5);
    tl.to(RL, { camLon: JAVA.camLon + 0.9, tgtLon: JAVA.tgtLon + 0.8, duration: t6 - t5 - 2.0, ease: "sine.inOut" }, t5 + 2.0);
    tl.set(RL, { litOrder: D.java.order_normal, litN: 0 }, t5);
    tl.to(RL, { litK: 0.9, duration: 0.5 }, tJ - 0.2);
    const regs = D.java.order_normal.map((c) => REG[c]), d0 = Date.UTC(2026, 8, 15), d1 = Date.UTC(2027, 0, 5), tA = tJ, tB = t6 - 1.0;
    const tOf = (iso) => { const [y, mo, d] = iso.split("-").map(Number); return tA + ((Date.UTC(y, mo - 1, d) - d0) / (d1 - d0)) * (tB - tA); };
    regs.forEach((r, k) => tl.set(RL, { litN: k + 1 }, tOf(r.normal)));
    const g = layer(t5, t6 + 0.1), X = (ms) => RIB.x0 + ((ms - d0) / (d1 - d0)) * (RIB.x1 - RIB.x0);
    svgEl("rect", { x: 0, y: 690, width: 1920, height: 200, fill: "url(#pp-low)" }, g);
    svgEl("line", { x1: RIB.x0, x2: RIB.x1, y1: RIB.y, y2: RIB.y, class: "rib-track" }, g);
    [[2026, 9], [2026, 10], [2026, 11], [2026, 12], [2027, 1]].forEach(([y, mo]) => { const xx = X(Date.UTC(y, mo - 1, 1)); if (xx < RIB.x0) return;
      svgEl("line", { x1: xx, x2: xx, y1: RIB.y - 7, y2: RIB.y + 7, class: "rib-tick" }, g); T(g, xx + 8, RIB.y + 30, MON[mo - 1].slice(0, 3), "rib-mo"); });
    const cur = svgEl("g", {}, g); svgEl("circle", { cx: 0, cy: 0, r: 8, class: "rib-dot cy" }, cur);
    tl.fromTo(cur, { x: RIB.x0, y: RIB.y }, { x: RIB.x1, y: RIB.y, duration: tB - tA, ease: "none", immediateRender: false }, tA);
    on(cur, tA - 0.1, t6, { in: 0.2 });
    say(g, RIB.x0, RIB.y - 22, "when each regency's rains usually begin", "rib-lab cy", "start", tA + 0.2, t6);
    const m = scene(t5, t6, "cut");
    on(counter1(m, "cy sm", String(F("g1_regencies")), "rice regencies on Java: districts, each its own map shape", LX, 170), tJ, t6, { in: 0.3, y: 10 });
    on(counter1(m, "gold sm", String(F("seasons")), "seasons dated, " + F("first_season") + " to " + F("last_season"), LX, 330), tSe - 0.2, t6, { in: 0.3, y: 10 });
    CRED1(t5 + 0.4, t6, "The study's dates, from CHIRPS rain with BMKG's rule · regency outlines: HDX COD-AB (BPS), CC BY-IGO · " + CREDREL);
    reliefOff(t6 + 0.3);
  }
  {
    // reach.6: the 45 seasons on a board: July to September warmth (NOAA's traditional index) across, days late up; the line rises
    const t6 = at("reach.6", -0.3), t7 = at("reach.7", -0.3), tL = word("reach.6", "later", -0.2), tAc = word("reach.6", "Across", -0.2), tN = word("reach.6", "nearly", -0.2);
    const M = D.mech;
    shot(t6, t7 + 0.2, { tx: 0.6, ty: 2.6, tz: 0, dist: 16.5, az: -16, el: 6, shiftX: 0.14, shiftY: 0.0 }, { fin: 0.6, fout: 0.5 });
    move(t6, t7 - t6, { az: 6, dist: 14.6 });
    const P = addU({ kind: "scatter", pts: M.seasons.map((s) => [s[0], s[1]]), xr: [-1.6, 2.2], yr: [-80, 60], w: 7.2, h: 5.0, x: 0.6, y: 0, z: 0, k: 0, line: [M.slope, M.intercept], lineK: 0, color: 0xffb547, size: 0.09, on: 1 }, t6, t7 + 0.2);
    tl.to(P, { k: 1, duration: 1.8, ease: "none" }, t6 + 0.5);
    tl.to(P, { lineK: 1, duration: 1.4, ease: "power2.inOut" }, tL);
    lab("<small>Across</small>NOAA's traditional index, July to September, °C", 0.6, -0.15, 0, t6 + 0.6, t7, "lab34 soft", { w: 600, dy: 22 });
    lab("<small>Up</small>days later than usual", -3.2, 5.1, 0, t6 + 0.7, t7, "lab34 soft", { w: 320, dx: -10, dy: -60 });
    spot("about " + Math.round(F("slope")) + " days later for each degree", 2.4, 3.6, 0, tAc + 0.4, t7, { w: 300, cls: "rt", dx: -318, dy: -60 });
    const m = scene(t6, t7, "cut");
    qk(m, F("seasons") + " seasons, " + F("first_season") + " to " + F("last_season"), LX, 200, 600, t6 + 0.4, t7);
    const c = counter1(m, "cy sm", "0 of " + F("g1_regencies"), "regencies with the same pattern", LX, 250); on(c, tN - 0.1, t7, { in: 0.3, y: 10 });
    roll(c.querySelector(".cnt-n"), Math.round(F("g1_share") * F("g1_regencies")), tN, 1.0, (v) => Math.round(v) + " of " + F("g1_regencies"));
    CRED1(t6 + 0.4, t7, "The study's dates from CHIRPS rain · NOAA PSL, Niño 3.4 (traditional), July to September");
  }
  {
    // the In short, over Java with its regencies lit
    const t7 = at("reach.7", -0.3), tE = END("reach") + 0.1;
    reliefOn(t7, Object.assign({}, JAVA, { camLon: JAVA.camLon - 2.2, tgtLon: JAVA.tgtLon - 1.6, camAlt: JAVA.camAlt + 0.6, litOrder: D.java.order_normal, litN: D.java.order_normal.length, litK: 0.85 }));
    tl.to(RL, { camLon: JAVA.camLon - 0.9, tgtLon: JAVA.tgtLon - 0.4, duration: tE - t7, ease: "sine.inOut" }, t7);
    inShort("reach.7", { em: ["later", "nearly", "every"], w: 820 });
    CRED1(t7 + 0.3, tE - 0.1, "The study's dates, CHIRPS rain · NOAA PSL · " + CREDREL);
    reliefOff(tE + 0.2);
    tl.set(RL, { litK: 0, litN: 0 }, tE + 0.25);
  }
