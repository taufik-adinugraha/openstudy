  // ═════════════ 2 · how strong is this El Niño? (the globe with NOAA's measured warmth; the indices as columns of light) ═════════════
  {
    const c0 = START("strength") + 0.3, t2 = at("strength.2", -0.3), t3 = at("strength.3", -0.3), t4 = at("strength.4", -0.3);
    const tW = word("strength.1", "warming", -0.2), tMv = word("strength.1", "moves", -0.2), tPv = word("strength.3", "previous", -0.2), tRd = word("strength.3", "read", -0.1);
    globeOn(c0, { camLon: 158, camLat: 2, camDist: 3.45, sunLon: 172, clouds: 0.5, shiftX: 0.3 }, { fin: 0.9 });
    tl.set(SP.drape, { tex: "t-sst26r", k: 0 }, c0 - 0.02); tl.set(SP.regions[0], { k: 0 }, c0 - 0.02);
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
    gpl("<small>Niño 3.4</small>where El Niño is measured", 215, -5, word("strength.2", "called", -0.2), tRd - 0.2, { w: 330, dx: -250, dy: 22 });
    // strength.3: the traditional weekly index, so the sea against its old normal: the latest weeks, then 2015's peak week. The count
    // rolls on the box it measures
    tl.to(SP.drape, { k: 0.08, duration: 0.4 }, t3 + 0.1); tl.set(SP.drape, { tex: "t-sst26" }, t3 + 0.52); tl.to(SP.drape, { k: 1, duration: 0.6 }, t3 + 0.54);
    const v1 = gpl("<small>Traditional weekly index</small><b>+0.0 °C</b><em>weeks centred on " + dayMonth(F("weekly_d_before")) + " and " + longDate(F("weekly_d")) + "</em>",
      215, -5, tRd - 0.1, tPv + 0.3, { w: 380, dx: -260, dy: 22, cls: "bigv" });
    roll(v1.querySelector("b"), F("weekly_v"), tRd, 1.0, (v) => "+" + v.toFixed(1) + " °C");
    tl.to(SP.drape, { k: 0.08, duration: 0.45, ease: "sine.in" }, tPv - 0.1);
    tl.set(SP.drape, { tex: "t-sst15" }, tPv + 0.36);
    tl.to(SP.drape, { k: 1, duration: 0.6, ease: "sine.out" }, tPv + 0.38);
    gpl("<small>The previous high</small><b>" + sgn(F("weekly_prev"), 1) + " °C</b>",
      215, -5, tPv + 0.4, t4, { w: 380, dx: -260, dy: 22, cls: "bigv gold" });
    const m = scene(c0, t4 + 0.1, "cut");
    kinPart(m, "strength.1", 0, 6, { x: LX, y: 190, w: 760, size: 74, em: ["strong"], out: t2 });
    const st = STAMP(m, LX, 780, 760); st.textContent = "Week of " + longDate(D.sst["2026"].centre); on(st, tW, t4, { in: 0.35, y: 8 });
    tl.set(st, { textContent: "Week of " + longDate(D.sst["2015"].centre) }, tPv + 0.36);
    seaKey(tW + 0.4, t3 + 0.5, "rel"); seaKey(t3 + 0.4, t4 + 0.1, "norm");
    CRED1(c0 + 0.4, t3 + 0.4, "Earth: NASA Blue Marble · " + SSTR("2026"));
    CRED1(t3 + 0.4, tPv + 0.3, "NOAA Climate Prediction Center, weekly Niño 3.4 (read " + longDate(F("weekly_read")) + ") · " + SSTC("2026"));
    CRED1(tPv + 0.3, t4, "NOAA Climate Prediction Center, weekly Niño 3.4 · " + SSTC("2015"));
    globeOff(t4 + 0.2);
    tl.set(SP.regions[0], { k: 0 }, t4 + 0.3);
  }
  // the official index: July to September, then August to October, as four columns of light seen low and straight on, so they stand
  // on one floor line and their heights compare true; a dashed line at 1997's height
  const OFF = { x: [-3.3, -1.1, 1.1, 3.3], y: ["1997", "2015", "2023", "2026"], K: 1.45 };
  {
    const t4 = at("strength.4", -0.3), t5 = at("strength.5", -0.3), t1 = end("strength.5", 0.35);
    const t97 = word("strength.4", "only", -0.2);
    shot(t4, t1, { tx: 0, ty: 2.1, tz: 0, dist: 18.5, az: 0, el: 5, shiftX: 0.2, shiftY: -0.05 }, { fin: 0.6, fout: 0.4 });
    move(t4, t1 - t4, { dist: 17.6 });
    const B = addU({ kind: "bars", bars: OFF.y.map((y, i) => ({ x: OFF.x[i], z: 0, w: 1.3, d: 1.3, h: D.enso.rel[y] * OFF.K, style: y === "2026" ? "rkAmber" : "rkSteel", grow: 0, laser: true, zap: 0 })) }, t4, t1 + 0.05);
    B.bars.forEach((b, i) => { tl.to(b, { grow: 1, duration: 1.0, ease: "power3.out" }, t4 + 0.5 + i * 0.22); zap3(b, t4 + 0.5 + i * 0.22, 1.0); });
    zap3(B.bars[0], t97 + 0.3, 0.9);
    OFF.y.forEach((y, i) => lab(y, OFF.x[i], 0, 1.1, t4 + 0.7 + i * 0.22, t1, "lab34", { w: 150, dy: 10 }));
    OFF.y.forEach((y, i) => lab(sgn(D.enso.rel[y], 2), OFF.x[i], D.enso.rel[y] * OFF.K, 0, word("strength.4", "degrees", -0.4) + (y === "2026" ? 0 : 0.5), t5 + 0.2, "val" + (y === "2026" ? " hot" : ""), { w: 150, dy: -64 }));
    const L = dashLine(-4.3, 4.3, D.enso.rel["1997"] * OFF.K, 0.75, t97 + 0.2, t1 + 0.05, OFF.x.map((x) => [x - 0.75, x + 0.75]));
    // August to October: each column grows to its next three-month value, and the line with 1997's
    B.bars.forEach((b, i) => tl.to(b, { h: D.enso.rel_aso[OFF.y[i]] * OFF.K, duration: 1.0, ease: "power2.inOut" }, t5 + 0.3 + i * 0.05));
    L.bars.forEach((b) => tl.to(b, { y: D.enso.rel_aso["1997"] * OFF.K - 0.02, duration: 1.0, ease: "power2.inOut" }, t5 + 0.3));
    OFF.y.forEach((y, i) => lab(sgn(D.enso.rel_aso[y], 2), OFF.x[i], D.enso.rel_aso[y] * OFF.K, 0, t5 + 1.0, t1, "val" + (y === "2026" ? " hot" : ""), { w: 150, dy: -64 }));
    // what the columns measure, on the floor in front of them
    lab("NOAA's official index: July to September, °C", 0, D.enso.rel_aso["1997"] * OFF.K + 1.25, 0, t4 + 0.5, t5 + 0.25, "lab34 soft small", { w: 620 });
    lab("NOAA's official index: August to October, °C", 0, D.enso.rel_aso["1997"] * OFF.K + 1.25, 0, t5 + 0.3, t1, "lab34 soft small", { w: 620 });
    const m = scene(t4, t1, "cut");
    note(m, "Three-month averages. The " + sgn(F("weekly_v"), 1) + " °C was one week's value, in late October.", LX, 200, 480, t4 + 0.9, t1);
    CRED1(t4 + 0.4, t1, "NOAA Climate Prediction Center: the relative Oceanic Niño Index, three-month seasons, 1950 to 2026");
  }
  {
    // why they disagree, on the globe: December 1997's sea against its old normal, then October 2026's, warm nearly everywhere (the
    // whole tropics have warmed); then the same week against the whole tropics' average, as the official index counts it: the
    // Pacific's equator stays warm, the rest falls back. Then, in the studio, August to October 2026 on both indices and NOAA's +2.5 °C
    const t6 = at("strength.6", -0.3), tWr = word("strength.6", "warmer", -0.4), tTr = word("strength.6", "traditional", -0.3), tOut = word("strength.6", "takes", -0.2);
    const t7 = at("strength.7", -0.3), t8 = at("strength.8", -0.3), tSt = word("strength.7", "yet", 0.15);   // (the sea against the tropics rests into strength.7's "not yet")
    globeOn(t6, { camLon: 178, camLat: -6, camDist: 3.55, sunLon: 190, clouds: 0.35, shiftX: 0.26 }, { fin: 0.5 });
    tl.set(SP.drape, { tex: "t-sst97", k: 0 }, t6 - 0.02);
    tl.to(SP.drape, { k: 1, duration: 0.6 }, t6 + 0.1);
    tl.to(SP, { camLon: 168, camDist: 3.75, duration: tOut - t6, ease: "sine.inOut" }, t6);
    tl.to(SP, { camLon: 204, camDist: 3.6, shiftX: 0.12, duration: Math.max(0.6, tSt - tOut), ease: "sine.inOut" }, tOut - 0.3);
    tl.to(SP.drape, { k: 0.08, duration: 0.4 }, tWr - 0.2); tl.set(SP.drape, { tex: "t-sst26" }, tWr + 0.22); tl.to(SP.drape, { k: 1, duration: 0.6 }, tWr + 0.24);
    tl.to(SP.drape, { k: 0.08, duration: 0.45 }, tOut - 0.1); tl.set(SP.drape, { tex: "t-sst26r" }, tOut + 0.37); tl.to(SP.drape, { k: 1, duration: 0.7 }, tOut + 0.39);
    tl.to(SP.regions[0], { k: 0.6, duration: 0.6 }, tOut + 0.6);
    gpl("<small>Against the whole tropics</small>the Pacific's equator stays warm", 207, 6, tOut + 0.9, tSt, { w: 330, dx: -165, dy: -124, cls: "mid nodot" });
    const m0 = scene(t6, tSt, "cut");
    kinPart(m0, "strength.6", 0, 3, { x: LX, y: 190, w: 760, size: 74, em: ["disagree?"], out: tTr });
    const s0 = STAMP(m0, LX, 780, 760); s0.textContent = "Week of " + longDate(D.sst["1997"].centre); on(s0, t6 + 0.3, tSt, { in: 0.3, y: 8 });
    tl.set(s0, { textContent: "Week of " + longDate(D.sst["2026"].centre) }, tWr + 0.22);
    seaKey(t6 + 0.3, tOut + 0.4, "norm"); seaKey(tOut + 0.3, tSt + 0.1, "rel");
    CRED1(t6 + 0.2, tWr + 0.2, "Earth: NASA Blue Marble · " + SSTC("1997"));
    CRED1(tWr + 0.2, tOut + 0.4, "Earth: NASA Blue Marble · " + SSTC("2026"));
    CRED1(tOut + 0.4, tSt, "Earth: NASA Blue Marble · " + SSTR("2026"));
    globeOff(tSt + 0.3);
    tl.set(SP.regions[0], { k: 0 }, tSt + 0.4);
    // strength.7: August to October 2026 as one column: the traditional index as glass, the official one solid inside it; the glass
    // goes as NOAA's +2.5 °C comes in, with its chance that October to December passes it
    const K = 1.6, tr = F("trad_aso_2026"), rl = F("roni_aso_2026"), tCh = word("strength.7", "83", -0.3);
    shot(tSt, t8 + 0.05, { tx: 0, ty: 2.6, tz: 0, dist: 15.5, az: -6, el: 6, shiftX: 0.14, shiftY: -0.02 }, { fin: 0.5, fout: 0.4 });
    move(tSt, t8 - tSt, { az: 4, dist: 15.0 });
    const G = addU({ kind: "column", x: 0, z: 0, w: 2.0, d: 2.0, h: tr * K, grow: 0, on: 1, color: 0xdce6f0 }, tSt, t8 + 0.05);
    const Bs = addU({ kind: "bars", bars: [{ x: 0, z: 0, w: 1.5, d: 1.5, h: rl * K, style: "rkAmber", grow: 0, laser: true, zap: 0 }] }, tSt, t8 + 0.05);
    tl.to(G, { grow: 1, duration: 0.8, ease: "power2.out" }, tSt + 0.2);
    tl.to(Bs.bars[0], { grow: 1, duration: 0.9, ease: "power2.out" }, tSt + 0.4); zap3(Bs.bars[0], tSt + 0.4, 0.9);
    tl.to(G, { on: 0, duration: 0.6 }, tCh - 0.3);
    lab("<small>Traditional index</small>" + sgn(tr, 2) + " °C<em>counts the whole tropics' warming</em>", 0, tr * K, 0, tSt + 0.5, tCh - 0.2, "val side-r", { w: 330, dx: -490, dy: -60 });
    lab("<small>Official index</small>" + sgn(rl, 2) + " °C", 0, rl * K, 0, tSt + 0.8, t8, "val hot side", { w: 260, dx: 158, dy: -40 });
    lab("August to October 2026", 0, 0, 1.5, tSt + 0.5, t8, "lab34 soft", { w: 380, dy: 14 });
    dashLine(-2.0, 2.0, F("noaa_threshold") * K, 0.4, tCh - 0.1, t8 + 0.05);
    lab("+" + F("noaa_threshold").toFixed(1) + " °C<em>stronger than every El Niño since " + F("roni_first") + "</em>", 2.05, F("noaa_threshold") * K, 0.4, tCh + 0.2, t8, "val side", { w: 260, dx: 14, dy: -34 });
    const ch = lab("<b>0%</b><em>NOAA's chance, on " + longDate(F("noaa_date")) + ", that October to December passes it</em>", -1.1, (rl + F("noaa_threshold")) / 2 * K, 0, tCh - 0.1, t8, "val side-r", { w: 330, dx: -350, dy: -40 });
    roll(ch.querySelector("b"), F("noaa_chance"), tCh, 1.1, (v) => Math.round(v) + "%");
    CRED1(tSt + 0.2, t8, "NOAA Climate Prediction Center: the traditional and the relative Oceanic Niño Index, August to October 2026 · ENSO diagnostic discussion of " + longDate(F("noaa_date")));
  }
  {
    // the Indian Ocean: the globe turns west; the Dipole's two boxes light on the sea against the whole tropics' average (the box off
    // Sumatra and Java the cooler); the In short over the turning Earth
    const t8 = at("strength.8", -0.3), t9 = at("strength.9", -0.3), tE = END("strength") + 0.1;
    const tS = word("strength.8", "Sumatra", -0.3), tPo = word("strength.8", "positive", -0.2), tBu = word("strength.8", "Australia's", -0.2);
    globeOn(t8, { camLon: 74, camLat: -6, camDist: 3.3, sunLon: 86, clouds: 0.45, shiftX: 0.26 }, { fin: 0.7 });
    tl.set(SP.drape, { tex: "t-sst26r", k: 0.85 }, t8 - 0.02);
    tl.to(SP, { camLon: 88, camLat: -4, camDist: 2.95, sunLon: 98, duration: t9 - t8, ease: "sine.inOut" }, t8);
    tl.to(SP.regions[2], { k: 1, duration: 0.8 }, tS);
    tl.to(SP.regions[1], { k: 1, duration: 0.8 }, tPo);
    gpl("<small>Off Sumatra and Java</small>cooler than the tropics' average this week", 89, -5, tS + 0.3, t9, { w: 320, dx: -334, dy: -30, cls: "rt nodot" });
    gpl("<small>The western Indian Ocean</small>warmer than off Sumatra and Java", 60, 13, tPo + 0.2, t9, { w: 340, dx: -170, dy: -96, cls: "mid nodot" });
    const m = scene(t8, t9, "cut");
    kinPart(m, "strength.8", 0, 5, { x: LX, y: 190, w: 700, size: 64, em: ["Indian"], out: t9 });
    note(m, "Not yet a positive Dipole: on " + longDate(F("iod_date")) + ", the Bureau called it neutral.", LX, 380, 460, tBu, t9);
    seaKey(t8 + 0.3, tE, "rel");
    CRED1(t8 + 0.3, t9, "Earth: NASA Blue Marble · " + SSTR("2026") + " · Dipole boxes: NOAA PSL · Bureau of Meteorology");
    tl.to(SP, { camLon: 150, camLat: 0, camDist: 3.7, sunLon: 164, shiftX: 0.42, duration: tE - t9, ease: "sine.inOut" }, t9);
    tl.to([SP.regions[1], SP.regions[2]], { k: 0, duration: 0.6 }, t9);
    inShort("strength.9", { em: ["highest", "second", "83"], w: 860, size: 50, y: 190 });
    CRED1(t9 + 0.2, tE - 0.1, "Earth: NASA Blue Marble · " + SSTR("2026") + " · NOAA Climate Prediction Center");
    globeOff(tE + 0.2);
  }

  // ═════════════ 3 · from the Pacific to the paddy (the globe, then Java in relief: the rule, the regencies, the seasons) ═════════════
  {
    const c0 = START("reach") + 0.3, t2 = at("reach.2", -0.3), t3 = at("reach.3", -0.3), tEl = word("reach.2", "El", -0.2), tDr = word("reach.2", "drift", -0.3);
    globeOn(c0, { camLon: 196, camLat: 1, camDist: 3.3, sunLon: 206, clouds: 0.45, shiftX: 0.22 }, { fin: 0.8 });
    tl.set(SP.drape, { tex: "t-sst26r", k: 0.75 }, c0 - 0.02);
    tl.to(SP, { camLon: 150, camLat: -2, camDist: 3.45, sunLon: 162, duration: t2 - c0 + 1.5, ease: "sine.inOut" }, c0);
    tl.to(SP, { camLon: 166, camDist: 3.75, shiftX: 0.1, sunLon: 176, duration: t3 - t2 - 2.0, ease: "sine.inOut" }, t2 + 1.5);
    tl.set(SP.storm, { lon: 116, lat: -2, r: 13, k: 0 }, c0);
    tl.to(SP.storm, { k: 1, duration: 1.0 }, word("reach.2", "rains", -0.4));
    tl.to(SP.storm, { lon: 170, r: 16, duration: 3.2, ease: "power1.inOut" }, tDr);
    tl.to(SP.drape, { k: 1, duration: 1.0 }, tEl);
    gpl("<small>Normally</small>rising air and rain over Indonesia", 116, 9, word("reach.2", "Normally", -0.1), tDr, { w: 320 });
    gpl("<small>In an El Niño year</small>the rain drifts east with the warm water", 156, 8, tDr + 0.6, t3, { w: 340, dx: -358, cls: "rt" });
    gpl("Indonesia dries", 110, -4, word("reach.2", "dries", -0.3), t3, { w: 240, cls: "rt", dx: -260 });
    const m = scene(c0, t3, "cut");
    kinPart(m, "reach.1", widx("reach.1", "how"), 99, { x: LX, y: 190, w: 760, size: 70, em: ["rice", "field"], out: t2 + 1.0 });
    seaKey(c0 + 0.6, t3 + 0.1, "rel");
    CRED1(c0 + 0.4, t3, "Earth: NASA Blue Marble · " + SSTR("2026") + " · rain clouds drawn to show where the rain goes");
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
    svgEl("rect", { x: 0, y: 600, width: 1920, height: 480, fill: "url(#pp-low)" }, g);
    on(svgEl("line", { x1: RIB.x0, x2: RIB.x1, y1: RIB.y, y2: RIB.y, class: "rib-track" }, g), t3 + 0.3, null, { in: 0.4 });
    for (let k = 0; k < 9; k++) { const y = k < 4 ? 2026 : 2027, mo = ((8 + k) % 12) + 1, xx = X(y, mo, 1), tk = svgEl("g", {}, g);
      svgEl("line", { x1: xx, x2: xx, y1: RIB.y - 7, y2: RIB.y + 7, class: "rib-tick" }, tk); T(tk, xx + 8, RIB.y + 30, MON[mo - 1].slice(0, 3), "rib-mo"); on(tk, t3 + 0.35 + k * 0.04, null, { in: 0.3 }); }
    // the usual planting window (late October to early December, years without El Niño or La Niña) and the usual biggest month, March
    const pA = X(2026, 10, 21), pB = X(2026, 12, 10), hA = X(2027, 3, 1), hB = X(2027, 4, 1), sh = X(2026, 11, 1) - X(2026, 9, 1);
    const plant = svgEl("g", {}, g), harv = svgEl("g", {}, g);
    // where they were, left dim behind as they move
    const ghost = svgEl("g", { opacity: 0.32 }, g);
    svgEl("rect", { x: pA, y: RIB.y - 11, width: pB - pA, height: 22, rx: 6, class: "rib-block" }, ghost); svgEl("rect", { x: hA, y: RIB.y - 11, width: hB - hA, height: 22, rx: 6, class: "rib-block hot" }, ghost);
    on(ghost, tDl + 0.2, null, { in: 0.3 });
    svgEl("rect", { x: pA, y: RIB.y - 11, width: pB - pA, height: 22, rx: 6, class: "rib-block" }, plant);
    svgEl("rect", { x: hA, y: RIB.y - 11, width: hB - hA, height: 22, rx: 6, class: "rib-block hot" }, harv);
    on(plant, tPl, null, { in: 0.35, y: -10 }); on(harv, tHv, null, { in: 0.35, y: -10 });
    say(g, (pA + pB) / 2, RIB.y - 26, "planting, in ordinary years", "rib-cy", "middle", tPl + 0.1);
    say(g, (hA + hB) / 2, RIB.y - 26, "the biggest harvest", "rib-hot", "middle", tHv + 0.1);
    tl.to([plant, harv], { x: sh, duration: 1.4, ease: "power2.inOut" }, tDl + 0.2);
    const ar = svgEl("path", { d: "M" + (pA + 4) + " " + (RIB.y - 70) + "H" + (pA + sh - 6) + "M" + (pA + sh - 18) + " " + (RIB.y - 79) + "L" + (pA + sh - 6) + " " + (RIB.y - 70) + "L" + (pA + sh - 18) + " " + (RIB.y - 61), class: "rib-arrow" }, g);
    on(ar, tDl + 0.6, null, { in: 0.3 }); say(g, pA + sh / 2, RIB.y - 86, "up to two months later", "rib-hot", "middle", tDl + 0.8);
    CRED1(t3 + 0.4, t4, "Planting in ordinary years (without El Niño or La Niña): Naylor et al. 2007, PNAS · the biggest month, March in most years: BPS, monthly harvests 2018 to 2026 · " + CREDREL);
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
    place("<small>" + ex.name + "</small>a rice regency (district) on Java<em>its " + ex.season + "/" + String(ex.season + 1).slice(2) + " season</em>", R0.lon, R0.lat, t4 + 0.8, t5, { w: 320 });
    const S = ex.stretches, n = S.length, g = layer(t4 + 0.2, t5 + 0.1), x0 = LX + 40, bw = 76, gap = 22, base = 800, Hk = 1.35, mx = Math.max(...S.map((s) => s.mm));
    svgEl("rect", { x: 0, y: 470, width: 1920, height: 610, fill: "url(#pp-low)" }, g);
    const bars = S.map((s, i) => vb(g, x0 + i * (bw + gap), base, bw, s.mm * Hk, "steel", tDa + i * 0.06, 0.6));
    [0, 1, 2].forEach((k) => { const i = ex.onset_index + k, b = block(g, x0 + i * (bw + gap), base - S[i].mm * Hk, bw, S[i].mm * Hk, "cy"); on(b, tTw + 0.1 + k * 0.15, null, { in: 0.3 }); });
    S.forEach((s, i) => { if (i % 2 === 0) say(g, x0 + i * (bw + gap) + bw / 2, base + 30, s.label, "tick-s", "middle", tDa + i * 0.06); });
    const thr = svgEl("line", { x1: x0 - 20, x2: x0 + n * (bw + gap), y1: base - O.rule.mm * Hk, y2: base - O.rule.mm * Hk, class: "thr" }, g);
    on(thr, tMm, null, { in: 0.4 }); say(g, x0 - 20, base - O.rule.mm * Hk - 14, O.rule.mm + " mm in ten days", "rib-lab", "start", tMm + 0.1);
    // the false starts: past 50 mm, but the next two are not; then the start, three in a row
    ex.false_starts.forEach((i, k) => { const b = bars[i]; tl.to(b, { opacity: 0.35, duration: 0.25, yoyo: true, repeat: 1 }, tMm + 0.5 + k * 0.4); });
    // the false start: two stretches over the line, then one short of it (its rain written on it), so the rains have not begun
    const f0 = ex.false_starts[0], f1 = ex.false_starts[ex.false_starts.length - 1] + 1, fa = x0 + f0 * (bw + gap), fb = x0 + f1 * (bw + gap) + bw;
    const fTop = base - Math.max(...ex.false_starts.map((i) => S[i].mm)) * Hk - 26;
    const fs = svgEl("g", {}, g);
    svgEl("path", { d: "M" + fa + " " + (fTop + 12) + "V" + fTop + "H" + fb + "V" + (fTop + 12), class: "rib-arrow soft" }, fs);
    T(fs, (fa + fb) / 2, fTop - 14, "a false start: the next stretch fell short", "rib-soft", "middle");
    T(fs, x0 + f1 * (bw + gap) + bw / 2, base - 18, Math.round(S[f1].mm) + " mm", "in-bar", "middle");
    on(fs, tMm + 0.7, null, { in: 0.35, y: -8 });
    const i0 = ex.onset_index, xa = x0 + i0 * (bw + gap), xb = x0 + (i0 + 3) * (bw + gap) - gap;
    const br = svgEl("path", { d: "M" + xa + " " + (base - mx * Hk - 26) + "V" + (base - mx * Hk - 40) + "H" + xb + "V" + (base - mx * Hk - 26), class: "rib-arrow" }, g);
    on(br, tTw + 0.5, null, { in: 0.3 });
    say(g, (xa + xb) / 2, base - mx * Hk - 84, "three stretches in a row over the line", "rib-soft", "middle", tTw + 0.5);
    say(g, (xa + xb) / 2, base - mx * Hk - 56, "the rains begin: " + longDate(ex.onset_date), "rib-cy", "middle", tTw + 0.7);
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
    svgEl("rect", { x: 0, y: 600, width: 1920, height: 480, fill: "url(#pp-low)" }, g);
    svgEl("line", { x1: RIB.x0, x2: RIB.x1, y1: RIB.y, y2: RIB.y, class: "rib-track" }, g);
    [[2026, 9], [2026, 10], [2026, 11], [2026, 12], [2027, 1]].forEach(([y, mo]) => { const xx = X(Date.UTC(y, mo - 1, 1)); if (xx < RIB.x0) return;
      svgEl("line", { x1: xx, x2: xx, y1: RIB.y - 7, y2: RIB.y + 7, class: "rib-tick" }, g); T(g, xx + 8, RIB.y + 30, MON[mo - 1].slice(0, 3), "rib-mo"); });
    const cur = svgEl("g", {}, g); svgEl("circle", { cx: 0, cy: 0, r: 8, class: "rib-dot cy" }, cur);
    const CN = T(cur, 0, -24, "", "rib-curt", "middle");
    tl.fromTo(cur, { x: RIB.x0, y: RIB.y }, { x: RIB.x1, y: RIB.y, duration: tB - tA, ease: "none", immediateRender: false }, tA);
    tl.fromTo(CN, { attr: { x: 70 } }, { attr: { x: -110 }, duration: tB - tA, ease: "none", immediateRender: false }, tA);
    on(cur, tA - 0.1, t6, { in: 0.2 });
    regs.forEach((r, k) => tl.set(CN, { textContent: (k + 1) + " of " + F("g1_regencies") + " regencies" }, tOf(r.normal)));
    say(g, RIB.x0, RIB.y - 70, "when each regency's rains usually begin: the study's dates", "rib-lab cy", "start", tA + 0.2, t6);
    say(g, RIB.x0, RIB.y - 44, F("seasons") + " seasons, " + F("first_season") + " to " + F("last_season"), "rib-soft", "start", tSe - 0.2, t6);
    void tJ;
    CRED1(t5 + 0.4, t6, "The study's dates, from CHIRPS rain with BMKG's rule · regency outlines: HDX COD-AB (BPS), CC BY-IGO · " + CREDREL);
    reliefOff(t6 + 0.3);
  }
  {
    // reach.6: the 45 seasons on a board: July to September warmth (NOAA PSL's traditional index) across, days late up; the line
    // rises; its axes named and ticked; this season's July to September marked beyond every season on the board
    const t6 = at("reach.6", -0.3), t7 = at("reach.7", -0.3), tL = word("reach.6", "later", -0.2), tAc = word("reach.6", "Across", -0.2), tN = word("reach.6", "nearly", -0.2);
    const M = D.mech, xr = [-1.6, 2.6], yr = [-80, 70], BW = 7.2, BH = 5.0, BX = 0.6;
    const XB = (v) => BX + ((v - xr[0]) / (xr[1] - xr[0])) * BW - BW / 2, YB = (v) => ((v - yr[0]) / (yr[1] - yr[0])) * BH;
    shot(t6, t7 + 0.2, { tx: 0.6, ty: 2.3, tz: 0, dist: 17.2, az: -8, el: 6, shiftX: 0.05, shiftY: -0.08 }, { fin: 0.6, fout: 0.5 });
    move(t6, t7 - t6, { az: 4, dist: 15.6 });
    const P = addU({ kind: "scatter", pts: M.seasons.map((s) => [s[0], s[1]]), xr, yr, w: BW, h: BH, x: BX, y: 0, z: 0, k: 0, line: [M.slope, M.intercept], lineK: 0, color: 0xffb547, size: 0.09, on: 1 }, t6, t7 + 0.2);
    tl.to(P, { k: 1, duration: 1.8, ease: "none" }, t6 + 0.5);
    tl.to(P, { lineK: 1, duration: 1.4, ease: "power2.inOut" }, tL);
    [-1, 0, 1, 2].forEach((v) => lab((v > 0 ? "+" : v < 0 ? "−" : "") + Math.abs(v), XB(v), 0, 0, t6 + 0.7, t7, "lab34 soft", { w: 80, dy: 6 }));
    lab("July to September warmth: °C, NOAA's traditional index", BX, 0, 0, t6 + 0.7, t7, "lab34 soft small", { w: 700, dy: 56 });
    [-40, 0, 40].forEach((v) => lab((v > 0 ? "+" : v < 0 ? "−" : "") + Math.abs(v), BX - BW / 2, YB(v), 0, t6 + 0.8, t7, "lab34 soft side-r", { w: 70, dx: -84, dy: -20 }));
    lab("days later than usual", BX - BW / 2, BH, 0, t6 + 0.8, t7, "lab34 soft side-r", { w: 330, dx: -344, dy: -16 });
    // the line, labelled at its right end
    const yEnd = M.slope * xr[1] + M.intercept;
    lab("<b>about " + Math.round(F("slope")) + " days later</b><em>for each +1 °C</em>", BX + BW / 2, YB(yEnd), 0, tAc + 0.4, t7, "lab34 hot side", { w: 210, dx: 14, dy: -26 });
    // 2026's July to September, beyond every season on the board
    const x26 = XB(F("trad_jas_2026"));
    addU({ kind: "bars", bars: [{ x: x26, z: 0.12, w: 0.035, d: 0.035, h: BH, style: "rkAmber", grow: 0 }] }, t6, t7 + 0.2).bars.forEach((b) => tl.to(b, { grow: 1, duration: 0.8, ease: "power2.out" }, tN + 0.6));
    lab("<small>2026</small>" + sgn(F("trad_jas_2026"), 2) + " °C<em>July to September, NOAA CPC</em>", x26, BH * 0.42, 0.12, tN + 0.8, t7, "val hot side", { w: 230, dx: 12, dy: -40 });
    const m = scene(t6, t7, "cut");
    const c = counter1(m, "cy sm", "0 of " + F("g1_regencies"), "regencies with the same pattern", LX, 230); on(c, tN - 0.1, t7, { in: 0.3, y: 10 });
    roll(c.querySelector(".cnt-n"), Math.round(F("g1_share") * F("g1_regencies")), tN, 1.0, (v) => Math.round(v) + " of " + F("g1_regencies"));
    note(m, "Per degree of July to September warmth, not of one week's " + sgn(F("weekly_v"), 1) + " °C.", LX, 400, 360, tAc + 0.8, t7);
    CRED1(t6 + 0.4, t7, "The study's dates from CHIRPS rain · the board: NOAA PSL, Niño 3.4 (traditional), July to September · 2026: NOAA CPC's traditional index");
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
