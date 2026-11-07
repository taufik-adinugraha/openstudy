  // ═════════════ 7 · can the government soften the blow? (the studio: Bulog's rice as blocks; imports; then the pumps on Java) ═════════════
  {
    const c0 = START("buffers") + 0.3, t2 = at("buffers.2", -0.3), t3 = at("buffers.3", -0.3), t4 = at("buffers.4", -0.3), t6 = at("buffers.6", -0.3), tE = END("buffers") + 0.1;
    const tNb = word("buffers.1", "Nobody", -0.15), tBut = word("buffers.1", "But", -0.15), t23 = word("buffers.2", "September", -0.3), t26 = word("buffers.2", "October", -0.3);
    const tTw = word("buffers.2", "two", -0.3), tJu = word("buffers.2", "June", -0.3);
    const n23 = Math.round(F("bulog_2023") * 10), n26 = Math.round(F("bulog_oct") * 10), XA = -2.7, XB = 2.4, WCOLS = 6;
    // Bulog's rice, a block for each 100,000 tonnes: late September 2023 against early October 2026
    shot(c0, t3 + 0.1, { tx: 0.6, ty: 1.0, tz: -0.6, dist: 18.5, az: -24, el: 30, shiftX: 0.12, shiftY: 0.0 }, { fin: 0.8, fout: 0.45 });
    move(c0, t2 - c0, { az: -14, dist: 16.6 }); move(t2, t3 - t2, { az: 2, el: 26, dist: 16.2 });
    const WA = addU({ kind: "waffle", n: n23, cols: WCOLS, size: 0.56, gap: 0.1, x: XA, z: 0, show: 0, style: "rkSteel" }, c0, t3 + 0.1);
    const WB = addU({ kind: "waffle", n: n26, cols: WCOLS, size: 0.56, gap: 0.1, x: XB, z: 0, show: 0, style: "rkAmber" }, c0, t3 + 0.1);
    tl.to(WA, { show: n23, duration: 0.9, ease: "none" }, tBut);
    tl.to(WB, { show: n26, duration: 1.6, ease: "none" }, t26 + 0.2);
    lab("<small>Bulog, " + longDate(F("bulog_2023_date")) + "</small>" + F("bulog_2023").toFixed(1) + " million tonnes", XA, 0.6, -1.2, t23, t3, "lab34", { w: 340, dy: -130 });
    lab("<small>Bulog, " + longDate(F("bulog_oct_date")) + "</small>about " + F("bulog_oct").toFixed(1) + " million tonnes", XB, 0.6, -2.9, t26 + 0.6, t3, "lab34 hot", { w: 360, dy: -130 });
    const m = scene(c0, t3, "cut");
    kinPart(m, "buffers.1", 0, 6, { x: LX, y: 190, w: 760, size: 66, em: ["soften"], out: tNb - 0.05 });
    kinPart(m, "buffers.1", 6, 10, { x: LX, y: 190, w: 760, size: 66, em: ["Nobody"], out: t23 - 0.2 });
    qk(m, "Rice held by Bulog · one block: 100,000 tonnes", LX, 190, 720, t23, t3);
    const c = counter1(m, "", "0 times", "as much rice in store, early October 2026 against late September 2023", LX, 250); c.style.maxWidth = "560px";
    on(c, tTw - 0.1, t3, { in: 0.3, y: 10 }); roll(c.querySelector(".cnt-n"), F("stock_times"), tTw, 1.0, (v) => v.toFixed(1) + " times");
    note(m, "The agriculture minister, " + monthYear(F("stock_to_may_date")) + ": the rice in stock would last until <em>May 2027</em>.", LX, 400, 420, tJu, t3);
    CRED1(c0 + 0.4, t3, "Bulog's stock: Investortrust (" + longDate(F("bulog_2023_date")) + "); Fortune Indonesia (" + longDate(F("bulog_oct_date")) + ") · the minister: Metro TV (" + longDate("2026-06-24") + ")");
    // imports by year (BPS), and none planned for eating in 2026; ships pass behind
    const I = D.imports, YS = Object.keys(I), KI = 0.75, xs = (i) => -3.6 + i * 1.35, tNo = word("buffers.3", "government", -0.2);
    shot(t3, t4 + 0.1, { tx: 0, ty: 2.0, tz: 0, dist: 17.5, az: -18, el: 12, shiftX: 0.22, shiftY: -0.04 }, { fin: 0.5, fout: 0.45 });
    move(t3, t4 - t3, { az: -4, dist: 16.2 });
    const IB = addU({ kind: "bars", bars: YS.map((y, i) => ({ x: xs(i), z: 0, w: 1.0, d: 1.0, h: Math.max(0.05, I[y] * KI), style: y === "2023" || y === "2024" ? "rkAmber" : "rkSteel", grow: 0 })) }, t3, t4 + 0.1);
    IB.bars.forEach((b, i) => tl.to(b, { grow: 1, duration: 0.8, ease: "power3.out" }, t3 + 0.4 + i * 0.12));
    YS.forEach((y, i) => { lab(y, xs(i), 0, 0.8, t3 + 0.6 + i * 0.12, t4, "lab34 soft", { w: 120, dy: 8 }); lab(I[y].toFixed(2), xs(i), I[y] * KI, 0, t3 + 0.9 + i * 0.12, t4, "val" + (y === "2023" || y === "2024" ? " hot" : ""), { w: 140, dy: -60 }); });
    const OL = addU({ kind: "outline", x: xs(YS.length), y: 0, z: 0, w: 1.0, h: 1.2, d: 1.0, on: 0, color: 0x9fe6c8 }, t3, t4 + 0.1);
    tl.to(OL, { on: 1, duration: 0.6 }, tNo);
    lab("2026", xs(YS.length), 0, 0.8, tNo, t4, "lab34 soft", { w: 120, dy: 8 });
    lab("none planned for eating", xs(YS.length), 1.3, 0, tNo + 0.3, t4, "lab34 soft side-r", { w: 260, dx: -250, dy: -70 });
    const SH = addU({ kind: "ships", lanes: [[[-12, 0, -6], [-2, 0, -7.5], [12, 0, -6]], [[12, 0, -9], [0, 0, -10.5], [-12, 0, -9]]], per: 2, speed: 0.05, t: 0, on: 0, scale: 0.3 }, t3, t4 + 0.1);
    tl.to(SH, { on: 1, duration: 0.6 }, t3 + 0.3); tl.fromTo(SH, { t: 0 }, { t: t4 - t3, duration: t4 - t3, ease: "none", immediateRender: false }, t3);
    const m3 = scene(t3, t4, "cut");
    qk(m3, "Rice imported each year, million tonnes", LX, 190, 700, t3 + 0.3, t4);
    CRED1(t3 + 0.2, t4, "BPS, rice imports by year · CNBC Indonesia (" + longDate("2025-01-16") + ") · the government on 2026: Metro TV");
    // the pumps: on Java, where the President's staff office found some in highlands with almost no rice fields
    const tKs = word("buffers.4", "staff", -0.3), tWh = word("buffers.5", "Where", -0.2), tRs = word("buffers.5", "Whether", -0.2, 2);
    const R0 = REG["3323"];
    reliefOn(t4, Object.assign({}, JAVA, { camLon: 110.2, tgtLon: 110.2, camAlt: 4.4, borders: 0.35 }));
    tl.to(RL, { camLon: R0.lon + 0.3, camLat: -11.9, camAlt: 2.6, tgtLon: R0.lon, tgtLat: R0.lat, duration: tKs - t4 + 1.0, ease: "sine.inOut" }, t4);
    tl.to(RL, { camLon: R0.lon + 1.4, camAlt: 3.4, duration: t6 - tKs - 1.0, ease: "sine.inOut" }, tKs + 1.0);
    tl.set(RL, { hot: ["3323", "-"], hotK: 0, hotLift: 0 }, t4);
    tl.to(RL, { hotK: 1, hotLift: 0.05, duration: 0.7 }, tKs);
    place("<small>Temanggung</small>highlands with almost no rice fields", R0.lon, R0.lat, tKs + 0.3, t6, { w: 300 });
    const m4 = scene(t4, t6, "cut");
    const cpn = counter1(m4, "cy", "0", "water pumps handed out in 2024, by the agriculture ministry's report", LX, 190); cpn.style.maxWidth = "600px";
    on(cpn, word("buffers.4", "reports", -0.3), t6, { in: 0.3, y: 10 }); roll(cpn.querySelector(".cnt-n"), F("pumps"), word("buffers.4", "reports", -0.2), 1.4, (v) => nf(v));
    on(counter1(m4, "cy sm", nf(F("pumps_ha")) + " ha", "of fields they irrigate, by the same report", LX, 350), word("buffers.4", "irrigate", -0.3), t6, { in: 0.3, y: 10 });
    note(m4, "Where they all went has not been made public.", LX, 490, 560, tWh, t6);
    note(m4, "Whether the reserves softened prices: checked once this season is over.", LX, 545, 560, tRs, t6);
    CRED1(t4 + 0.2, t6, "Ministry of Agriculture (" + longDate("2025-02-28") + ") · the President's staff office, via Kontan (" + longDate("2024-08-05") + ") · " + CREDREL);
    reliefOff(t6 + 0.3);
    tl.set(RL, { hotK: 0, hot: [] }, t6 + 0.35);
    // In short, over the rice in store
    shot(t6, tE, { tx: 1.0, ty: 1.0, tz: -0.6, dist: 21, az: 10, el: 30, shiftX: 0.23, shiftY: 0.0 }, { fin: 0.6, fout: 0.45 });
    move(t6, tE - t6, { az: 0, dist: 20 });
    const WC = addU({ kind: "waffle", n: n23, cols: WCOLS, size: 0.56, gap: 0.1, x: XA + 1.4, z: 0, show: n23, style: "rkSteel" }, t6, tE);
    const WD = addU({ kind: "waffle", n: n26, cols: WCOLS, size: 0.56, gap: 0.1, x: XB + 0.6, z: 0, show: n26, style: "rkAmber" }, t6, tE);
    void WC; void WD;
    inShort("buffers.6", { em: ["far", "more", "never"], w: 800 });
    CRED1(t6 + 0.2, tE - 0.1, "Bulog, via Investortrust and Fortune Indonesia · Ministry of Agriculture · the President's staff office, via Kontan");
  }

  // ═════════════ 8 · who loses? (Indonesia in relief: rain-fed fields, Java against the rest; the farmers' prices; who buys rice) ═════════════
  {
    const c0 = START("who") + 0.3, t2 = at("who.2", -0.3), t3 = at("who.3", -0.3), t4 = at("who.4", -0.3), t5 = at("who.5", -0.3), t6 = at("who.6", -0.3), t7 = at("who.7", -0.3), t8 = at("who.8", -0.3), tE = END("who") + 0.1;
    const ZV = { camLon: 110.2, camLat: -12.6, camAlt: 4.6, tgtLon: 110.2, tgtLat: -4.6, tgtAlt: 0, fov: 34, shiftX: 0.16, shiftY: 0.02 };
    const rf = Math.round(F("rainfed_share") * 100), tRf = word("who.2", "They", -0.2), tJ = word("who.3", "Java:", -0.2), tRest = word("who.3", "rest", -0.3), tPr = word("who.3", "provinces", -0.2);
    reliefOn(c0, Object.assign({}, INDO, { borders: 0.25 }), { fin: 0.9 });
    tl.to(RL, Object.assign({}, ZV, { duration: 2.6, ease: "sine.inOut" }), t2 - 0.2);
    tl.to(RL, { camLon: ZV.camLon + 0.9, camAlt: ZV.camAlt - 0.3, duration: t3 - t2 - 2.4, ease: "sine.inOut" }, t2 + 2.4);
    waffle(0, 100, t2 + 0.6, 0.01);
    waffle(1, rf, tRf, 0.02);
    place("<small>Rain-fed</small>" + rf + "% of Indonesia's rice fields: no irrigation, planted only once the rain has soaked the soil", RCOL[109].lon + 0.25, RCOL[109].lat, tRf + 0.6, t3, { w: 360, alt: WZ + 0.05 });
    waffleOff(0, t3 + 0.2); waffleOff(1, t3 + 0.2);
    // 2024: Java's six provinces lost, the rest of Indonesia grew
    const JV = ["31", "32", "33", "34", "35", "36"];
    D.provs.list.forEach((p) => { HP.fill[p.code] = JV.includes(p.code) ? lin(242, 109, 91, 0.82) : lin(127, 216, 255, 0.42); });
    tl.set(HP, { n: 0, k: 0, key: "hp-2024" }, t3);
    tl.set(RL, { heat: HP }, t3);
    tl.to(RL, Object.assign({}, INDO, { camLon: INDO.camLon - 3, duration: 2.4, ease: "sine.inOut" }), t3);
    tl.to(RL, { camLon: INDO.camLon - 1, camAlt: INDO.camAlt - 1.5, duration: t4 - t3 - 2.4, ease: "sine.inOut" }, t3 + 2.4);
    tl.set(HP, { order: JV.concat(D.provs.list.map((p) => p.code).filter((c) => !JV.includes(c))) }, t3);
    tl.to(HP, { k: 1, duration: 0.6 }, tJ - 0.2);
    tl.to(HP, { n: 6, duration: 0.6, ease: "none" }, tJ - 0.2);
    tl.to(HP, { n: 34, duration: 0.8, ease: "none" }, tRest);
    const cj = D.provs.centres["32"], ck = D.provs.centres["62"];
    place("<small>Java, 2024</small><b>" + sgn(D.java_vs_rest.java * 100, 1) + "%</b><em>against 2023</em>", cj[0], cj[1], tJ + 0.4, t4, { w: 220, dy: -110 });
    place("<small>The rest of Indonesia</small><b>" + sgn(D.java_vs_rest.rest * 100, 1) + "%</b>", ck[0], ck[1], tRest + 0.4, t4, { w: 280 });
    const m = scene(c0, t5, "cut");
    kinPart(m, "who.1", 0, 99, { x: LX, y: 190, w: 760, size: 70, em: ["loses"], out: t2 + 0.6 });
    note(m, "Provinces that rely more on rain did not clearly lose more from January to April 2024 (" + F("e3_n") + " provinces; rain-fed shares of " + F("rainfed_year") + ").", LX, 190, 560, tPr, t4);
    kinPart(m, "who.4", widx("who.4", "a"), 99, { x: LX, y: 190, w: 760, size: 58, em: ["rice", "sell."], out: t5 });
    CRED1(c0 + 0.4, t3, "Ministry of Agriculture (" + longDate("2025-02-28") + "): rain-fed rice fields · " + CREDREL);
    CRED1(t3, t5, "BPS, rice production by province, 2023 and 2024 · province outlines: geoBoundaries, © OpenStreetMap contributors (ODbL) · " + CREDREL);
    tl.to(RL, { camLon: INDO.camLon + 1.5, duration: t5 - t4, ease: "sine.inOut" }, t4);
    reliefOff(t5 + 0.3);
    tl.set(HP, { k: 0 }, t5 + 0.35);
    // who.5: farmers' terms of trade through 2024 above that year's harvest, month by month: the peak in February, the thinnest month
    const g5 = layer(t5, t6 + 0.1), N = D.ntp24, H = D.harvest.months["2024"], X0 = 880, X1 = 1760, px = (i) => X0 + (i / 11) * (X1 - X0), lo = 98, hi = 124, py = (v) => 520 - ((v - lo) / (hi - lo)) * 330;
    pan(g5, t5, t6 + 0.1, 1300, 560, 1.07, -40);
    const tFb = word("who.5", "peaked", -0.3), tHv = word("who.5", "harvested", -0.4), tLt = word("who.5", "late", -0.3);
    H.forEach((v, i) => { vb(g5, px(i) - 22, 800, 44, v * 22, i === 1 ? "warm" : "steel", t5 + 0.3 + i * 0.05, 0.6); if (i % 2 === 0) say(g5, px(i), 836, MON[i].slice(0, 3), "tick-s", "middle", t5 + 0.4); });
    say(g5, X0 - 34, 790, "rice harvested each month, 2024", "rib-soft", "end", t5 + 0.6);
    const ln = svgEl("path", { d: "M" + N.map((v, i) => px(i).toFixed(1) + " " + py(v).toFixed(1)).join("L"), class: "ntp-line" }, g5);
    draw(ln, t5 + 0.6, 1.8, "power1.inOut");
    say(g5, X0 - 30, py(hi) - 20, "farmers' terms of trade, food crops (2018 = 100)", "rib-lab", "start", t5 + 0.6);
    const pk = svgEl("circle", { cx: px(1), cy: py(N[1]), r: 9, class: "rib-dot" }, g5); on(pk, tFb, null, { in: 0.3 });
    say(g5, px(1) + 18, py(N[1]) - 14, N[1].toFixed(2) + ", February 2024", "rib-hot", "start", tFb + 0.1);
    say(g5, X0 - 34, 740, "February: about " + (F("feb_2024_t") / 1e6).toFixed(1) + " million tonnes", "tick-s hot", "end", tHv);
    const mk = svgEl("circle", { cx: px(4), cy: py(N[4]), r: 8, class: "rib-dot cy" }, g5); on(mk, tLt, null, { in: 0.3 });
    say(g5, px(4) + 16, py(N[4]) + 30, N[4].toFixed(2) + ", May 2024", "rib-cy", "start", tLt + 0.1);
    const m5 = scene(t5, t6, "cut");
    qk(m5, "The late harvest of 2024", LX, 190, 640, t5 + 0.3, t6);
    note(m5, "Farmers' terms of trade: what farmers get for their crop against what they pay. Above 100, better than in 2018.", LX, 240, 600, t5 + 0.8, t6);
    CRED1(t5 + 0.2, t6, "BPS, farmers' terms of trade for food crops, and rice production by month, 2024");
    // who.6 and who.7: farm families who buy more rice than they sell, as two hundreds of blocks
    const tL = word("who.6", "with", -0.2), tNl = word("who.6", "without", -0.2), WX = [-2.9, 2.9];
    shot(t6, t8 + 0.1, { tx: 0.6, ty: 0.4, tz: 0.4, dist: 20, az: -16, el: 36, shiftX: 0.1, shiftY: 0.06 }, { fin: 0.6, fout: 0.45 });
    move(t6, t8 - t6, { az: -2, dist: 17.6 });
    const NA = addU({ kind: "waffle", n: 100, cols: 10, size: 0.42, gap: 0.08, x: WX[0], z: 0, show: 0, style: "rkSteel", paint: [{ from: 0, to: F("net_land"), k: 0, style: "rkAmber", lift: 0.08 }] }, t6, t8 + 0.1);
    const NB = addU({ kind: "waffle", n: 100, cols: 10, size: 0.42, gap: 0.08, x: WX[1], z: 0, show: 0, style: "rkSteel", paint: [{ from: 0, to: F("net_landless"), k: 0, style: "rkAmber", lift: 0.08 }] }, t6, t8 + 0.1);
    tl.to([NA, NB], { show: 100, duration: 1.2, ease: "none" }, t6 + 0.3);
    tl.to(NA.paint[0], { k: 1, duration: 1.2, ease: "none" }, tL); tl.to(NB.paint[0], { k: 1, duration: 1.2, ease: "none" }, tNl);
    lab("<small>Farm families with land</small>about " + F("net_land") + "%", WX[0], 0.3, -2.9, tL + 0.2, t7 + 0.2, "lab34 hot", { w: 340, dy: -120 });
    lab("<small>Without land</small>almost " + F("net_landless") + "%", WX[1], 0.3, -2.9, tNl + 0.2, t7 + 0.2, "lab34 hot", { w: 300, dy: -120 });
    const m6 = scene(t6, t8, "cut");
    qk(m6, "Buy more rice than they sell · one block: 1%", LX, 190, 700, t6 + 0.3, t7);
    note(m6, "From the 2003 Agricultural Census, the latest such count found (Dartanto, 2010).", LX, 240, 560, word("who.6", "census", -0.3), t7);
    kinPart(m6, "who.7", 0, 99, { x: LX, y: 190, w: 700, size: 64, em: ["cost,"], out: t8 });
    CRED1(t6 + 0.2, t8, "Dartanto (2010), Economics and Finance in Indonesia, from the 2003 Agricultural Census");
    // In short: Java's provinces again, over the moving map
    reliefOn(t8, Object.assign({}, INDO, { camLon: INDO.camLon - 4.5, tgtLon: INDO.tgtLon - 3.0, borders: 0.25 }));
    tl.set(HP, { n: 6, k: 1 }, t8 - 0.05);
    tl.to(RL, { camLon: INDO.camLon - 2.5, duration: tE - t8, ease: "sine.inOut" }, t8);
    inShort("who.8", { em: ["Java,", "cost,"], w: 820 });
    CRED1(t8 + 0.2, tE - 0.1, "BPS · Dartanto (2010) · " + CREDREL);
    reliefOff(tE + 0.2);
    tl.set(HP, { k: 0, n: 0 }, tE + 0.25); tl.set(RL, { heat: HJ }, tE + 0.25);
  }

  // ═════════════ 9 · watching from space (a radar satellite's pass over Java; the clouds; what the radar found) ═════════════
  {
    const c0 = START("space") + 0.3, t2 = at("space.2", -0.3), t3 = at("space.3", -0.3), t4 = at("space.4", -0.3), t5 = at("space.5", -0.3), t6 = at("space.6", -0.3), tE = END("space") + 0.1;
    const tCr = word("space.2", "crop", -0.3), tLost = word("space.4", "One", -0.2), tGr = word("space.4", "And", -0.2);
    // a pass over Java at dusk: the satellite (an illustration), its beam and its strip
    const pass = (tA, tB, o) => { o = o || {};
      const A0 = -6, A1 = 6, alongAt = (t) => A0 + ((A1 - A0) * (t - tA)) / (tB - tA + 0.6);
      tl.set(ST, { lon0: 109, lat0: -7, heading: -12, alt: 693, size: 0.0026, swathKm: 250, veil: 0.25, from: alongAt(tA + 0.4), frame: 0, paint: 0, beam: 0 }, tA - 0.02);
      tl.set(SP, { rot: 0, chase: 0, lookLon: 110, lookLat: -7, lookR: 1, camLon: 116, camLat: -28, camDist: 1.62, shiftX: 0.12, shiftY: -0.04, fov: 40, sunLon: 120, sunLat: -3, clouds: 0.62, cloudShift: 0.01, land: 0 }, tA - 0.02);
      tl.set(SP.drape, { k: 0 }, tA - 0.02);
      tl.fromTo(SP, { on: 0 }, { on: 1, duration: 0.8, ease: "sine.out", immediateRender: false }, tA);
      tl.set(ST, { on: 1 }, tA);
      tl.fromTo(ST, { along: A0 }, { along: A1, duration: tB - tA + 0.6, ease: "none", immediateRender: false }, tA);
      tl.fromTo(ST, { beam: 0 }, { beam: 1, duration: 0.5, ease: "power1.out", immediateRender: false }, tA + 0.4);
      tl.to(SP, { camLon: o.lon1 || 107, camLat: -24, camDist: 1.5, duration: tB - tA, ease: "sine.inOut" }, tA);
      tl.to(SP, { on: 0, duration: 0.5, ease: "sine.in" }, tB - 0.5);
      tl.set(ST, { on: 0 }, tB + 0.05);
      return alongAt; };
    const along1 = pass(c0, tCr + 0.2);
    { const tN = c0 + 1.2, h = (-12 * Math.PI) / 180, pos = (t) => { const a = along1(t); return { lon: 109 + a * Math.sin(h), lat: -7 + a * Math.cos(h) }; }, p0 = pos(tN), p1 = pos(tCr);
      label3d("space", "<small>Radar satellite</small>Sentinel-1", { lon: p0.lon, lat: p0.lat, alt: 693, dx: 26, dy: -26 }, tN, tCr, { cls: "place", w: 260 });
      const A = V.d3().anchors[V.d3().anchors.length - 1];
      tl.fromTo(A, { lon: p0.lon, lat: p0.lat }, { lon: p1.lon, lat: p1.lat, duration: tCr - tN, ease: "none", immediateRender: false }, tN); }
    const m = scene(c0, tCr, "cut");
    kinPart(m, "space.1", 0, 99, { x: LX, y: 190, w: 760, size: 70, em: ["watch"], out: t2 + 0.3 });
    note(m, "<em>The rain, yes, month by month:</em> rain measured from space agrees fairly well with rain gauges over Indonesia, month by month (Ramadhan et al., 2022).", LX, 190, 600, word("space.2", "rain", 0.3), tCr);
    CRED1(c0 + 0.4, tCr, "Earth: NASA Blue Marble, Black Marble · the satellite: an illustration, not to scale");
    // the clouds: how many ordinary satellite pictures were clear enough to use, month by month, over six of Java's rice regencies
    const CL = D.radar.cloud, KC = 6.0, xs = (i) => -5.5 + i;
    shot(tCr, t4 + 0.1, { tx: 1.2, ty: 1.9, tz: 0, dist: 19.5, az: -18, el: 13, shiftX: 0.2, shiftY: -0.07 }, { fin: 0.6, fout: 0.45 });
    move(tCr, t3 - tCr, { az: -6, dist: 18.2 });
    const wet = (mo) => mo === 12 || mo <= 3, dry = (mo) => mo >= 6 && mo <= 9;
    const CB = addU({ kind: "bars", bars: CL.map(([mo, u]) => ({ x: xs(mo - 1), z: 0, w: 0.72, d: 0.72, h: Math.max(0.05, u * KC), style: wet(mo) ? "rkCoral" : dry(mo) ? "rkBlue" : "rkSteel", grow: 0 })) }, tCr, t3 + 0.1);
    CB.bars.forEach((b, i) => tl.to(b, { grow: 1, duration: 0.7, ease: "power3.out" }, tCr + 0.3 + i * 0.05));
    ["J", "F", "M", "A", "M", "J", "J", "A", "S", "O", "N", "D"].forEach((c, i) => lab(c, xs(i), 0, 0.75, tCr + 0.4 + i * 0.03, t3, "lab34 soft", { w: 60, dy: 6 }));
    const m2 = scene(tCr, t3, "cut");
    qk(m2, "Ordinary satellite pictures clear enough to use (under " + F("cloud_max") + "% cloud)", LX, 190, 640, tCr + 0.3, t3);
    const cw = counter1(m2, "bad", "0%", "December to March", LX, 270); on(cw, word("space.2", "only", -0.2), t3, { in: 0.3, y: 10 });
    roll(cw.querySelector(".cnt-n"), F("cloud_wet") * 100, word("space.2", "only", -0.1), 0.8, (v) => Math.round(v) + "%");
    on(counter1(m2, "cy sm", Math.round(F("cloud_dry") * 100) + "%", "June to September", LX, 430), word("space.2", "clear", -0.3), t3, { in: 0.3, y: 10 });
    CRED1(tCr + 0.2, t3, "Copernicus Sentinel-2 scene counts (Earth Search), " + D.radar.years[0].year + " to " + D.radar.years[D.radar.years.length - 1].year + ": the study's arithmetic");
    // what the radar found: BPS's rice area as a glass column, the radar's share of it solid, year by year
    const RY = D.radar.years, KR = 4.2, rx = (i) => -2.6 + i * 2.6, tFd = word("space.3", "found", -0.2);
    move(t3, t4 - t3, { az: 4, dist: 17.4, tx: 0.4 });
    tl.to(CB.bars, { grow: 0, duration: 0.4, ease: "power2.in" }, t3 - 0.1);
    RY.forEach((r, i) => { const G = addU({ kind: "column", x: rx(i), z: 0, w: 1.4, d: 1.4, h: KR, grow: 0, on: 1, color: 0xdce6f0 }, t3, t4 + 0.1); tl.to(G, { grow: 1, duration: 0.7, ease: "power2.out" }, t3 + 0.4 + i * 0.15); });
    const RB = addU({ kind: "bars", bars: RY.map((r, i) => ({ x: rx(i), z: 0, w: 1.1, d: 1.1, h: r.found_share * KR, style: "rkAmber", grow: 0 })) }, t3, t4 + 0.1);
    RB.bars.forEach((b, i) => tl.to(b, { grow: 1, duration: 0.9, ease: "power2.out" }, tFd + i * 0.2));
    RY.forEach((r, i) => { lab(String(r.year), rx(i), 0, 1.0, t3 + 0.6, t4, "lab34 soft", { w: 120, dy: 8 }); lab(Math.round(r.found_share * 100) + "%", rx(i), r.found_share * KR, 0, tFd + 0.4 + i * 0.2, t4, "val hot", { w: 120, dy: -60 }); });
    lab("BPS's rice area: 100%", rx(1), KR, 0, t3 + 1.0, t4, "lab34 soft", { w: 300, dy: -96 });
    const m3 = scene(t3, t4, "cut");
    note(m3, "Elsewhere in Asia, radar mapped rice at 13 sites in six countries with " + F("riice_lo") + " to " + F("riice_hi") + "% accuracy (Nelson et al., 2014).", LX, 190, 560, word("space.3", "Asia", -0.2), t4);
    qk(m3, "Rice area the study's radar found, against BPS's count", LX, 330, 560, tFd, t4);
    CRED1(t3 + 0.2, t4, "The study's radar test: Copernicus Sentinel-1 (via Microsoft Planetary Computer), " + F("radar_regencies") + " regencies · BPS harvested area");
    // three reasons: one 100-metre cell holds many small fields, planted on different days; one of the two satellites lost; no ground examples
    const tCe = word("space.4", "cells,", -0.3);
    shot(t4, tLost + 0.2, { tx: 0, ty: 0.6, tz: 0, dist: 12.5, az: -30, el: 38, shiftX: 0.22, shiftY: 0.04 }, { fin: 0.5, fout: 0.4 });
    move(t4, tLost - t4, { az: -12, el: 32, dist: 11.6 });
    const FW = addU({ kind: "waffle", n: 25, cols: 5, size: 0.62, gap: 0.08, x: 0, z: 0, show: 0, style: "green",
      paint: [{ from: 0, to: 25, k: 0, style: "rkBlue" }, { from: 9, to: 25, k: 0, style: "rkAmber" }] }, t4, tLost + 0.2);
    tl.to(FW, { show: 25, duration: 0.8, ease: "none" }, t4 + 0.4);
    tl.to(FW.paint[0], { k: 0.36, duration: 0.01 }, tCe + 0.9); tl.to(FW.paint[1], { k: 0.5, duration: 0.01 }, tCe + 1.4);
    const OC = addU({ kind: "outline", x: 0, y: 0, z: 0, w: 3.75, h: 0.9, d: 3.75, on: 0, color: 0x7fe9ff }, t4, tLost + 0.2);
    tl.to(OC, { on: 1, duration: 0.5 }, t4 + 0.8);
    lab("<small>One cell of the radar's map</small>" + F("radar_cell") + " metres across", 0, 1.0, -1.9, tCe, tLost, "lab34 cy", { w: 360, dy: -110 });
    spot("small fields, planted on different days: flooded, green, ripening", 1.95, 0.3, 0, tCe + 1.4, tLost, { w: 320 });
    const m4 = scene(t4, tLost, "cut");
    qk(m4, "Three reasons", LX, 190, 600, t4 + 0.2, tLost);
    // the lost satellite, then newer ones: the pass again
    const along2 = pass(tLost, t6 + 0.2, { lon1: 105 });
    { const tN = tLost + 1.0, h = (-12 * Math.PI) / 180, pos = (t) => { const a = along2(t); return { lon: 109 + a * Math.sin(h), lat: -7 + a * Math.cos(h) }; }, p0 = pos(tN), p1 = pos(t5);
      label3d("space", "<small>Sentinel-1B</small>lost " + (F("s1b_text").match(/\d{1,2} [A-Z][a-z]+ \d{4}/) || ["?"])[0] + "; one satellite left", { lon: p0.lon, lat: p0.lat, alt: 693, dx: 26, dy: -26 }, tN, tGr, { cls: "place", w: 340 });
      const A = V.d3().anchors[V.d3().anchors.length - 1];
      tl.fromTo(A, { lon: p0.lon, lat: p0.lat }, { lon: p1.lon, lat: p1.lat, duration: t5 - tN, ease: "none", immediateRender: false }, tN); }
    const m5 = scene(tLost, t6, "cut");
    panel(tLost, t6, 1000);
    note(m5, "Each place seen half as often.", LX, 190, 560, word("space.4", "half", -0.3), t5);
    note(m5, "No examples from the ground to learn from.", LX, 236, 560, tGr, t5);
    note(m5, "Since 2025, Sentinel-1C and 1D fly in tandem (ESA).", LX, 190, 560, word("space.5", "newer", -0.3), t6);
    note(m5, "<em>Even then:</em> a satellite sees area and timing, not tonnes.", LX, 236, 560, word("space.5", "Even", -0.2), t6);
    CRED1(tLost + 0.2, t6, "ESA (Sentinel-1B, Sentinel-1C and 1D) · Earth: NASA Blue Marble, Black Marble · the satellite: an illustration, not to scale");
    // In short, over the Earth from space
    globeOn(t6, { camLon: 128, camLat: -6, camDist: 3.2, sunLon: 136, clouds: 0.6, shiftX: 0.32 }, { fin: 0.7 });
    tl.set(SP, { lookR: 0 }, t6 - 0.02);
    tl.to(SP, { camLon: 116, camDist: 2.9, duration: tE - t6, ease: "sine.inOut" }, t6);
    inShort("space.6", { em: ["rain", "crop."], w: 820 });
    CRED1(t6 + 0.2, tE - 0.1, "Earth: NASA Blue Marble · Ramadhan et al. 2022 · the study's radar test");
    globeOff(tE + 0.2);
    void t2; void t5;
  }

  // ═════════════ 10 · over the decades (the studio: the 45 seasons, the trend, and the range it lies in) ═════════════
  {
    const c0 = START("decades") + 0.3, t2 = at("decades.2", -0.3), t3 = at("decades.3", -0.3), tE = END("decades") + 0.1, DC = D.decades;
    const tNo = word("decades.2", "No.", -0.15), tSw = word("decades.2", "With", -0.2), tRg = word("decades.2", "range,", -0.4), tAz = word("decades.2", "almost", -0.2);
    const tWo = word("decades.3", "Worked", -0.2), tLo = word("decades.3", "left", -0.3), tSo = word("decades.3", "So", -0.15);
    shot(c0, tE, { tx: 0.6, ty: 2.6, tz: 0, dist: 15.5, az: -14, el: 6, shiftX: 0.2, shiftY: 0.0 }, { fin: 0.8, fout: 0.45 });
    move(c0, tRg - c0, { az: 4, dist: 14.8 });
    const s0 = DC.trend[0], s1 = DC.trend[1], sl = (s1[1] - s0[1]) / (s1[0] - s0[0]);
    const P = addU({ kind: "scatter", pts: DC.seasons.map((s) => [s[0], s[1]]), xr: [1979, 2027], yr: [-50, 40], w: 7.2, h: 4.6, x: 0.6, y: 0, z: 0, k: 0, line: [sl, s0[1] - sl * s0[0]], lineK: 0, color: 0x9fc4ff, size: 0.08, on: 1 }, c0, tRg + 0.4);
    tl.to(P, { k: 1, duration: 2.4, ease: "none" }, c0 + 0.6);
    tl.to(P, { lineK: 1, duration: 1.4, ease: "power2.inOut" }, tSw);
    lab("<small>Across</small>" + DC.seasons[0][0] + " to " + DC.seasons[DC.seasons.length - 1][0], 0.6, -0.15, 0, c0 + 0.8, tRg, "lab34 soft", { w: 360, dy: 22 });
    lab("<small>Up</small>days later than usual, El Niño and the Dipole taken out", 4.2, 4.7, 0, c0 + 0.9, tRg, "lab34 soft side-r", { w: 420, dx: -420, dy: -80 });
    // the trend's 95% range on a ruler of days a decade: earlier to the left, later to the right, no change at zero
    const KD = 0.42, X0 = 0.4, zx = (v) => X0 + v * KD, lo = DC.ci[0], hi = DC.ci[1];
    move(tRg - 0.2, tE - tRg, { tx: 0.2, ty: 1.4, dist: 13.5, az: -8, el: 18 });
    const RB = addU({ kind: "bars", bars: [{ x: zx(lo), y: 0.9, z: 0, h: (hi - lo) * KD, t: 0.5, d: 1.0, style: "rkBlue", grow: 0, axis: "x" },
      { x: zx(DC.nodip.ci[0]), y: 0.15, z: 0, h: (DC.nodip.ci[1] - DC.nodip.ci[0]) * KD, t: 0.32, d: 0.8, style: "rkSteel", grow: 0, axis: "x" },
      { x: zx(0), y: 0, z: 0, w: 0.07, h: 2.2, d: 1.8, style: "rkAmber", grow: 0 }] }, tRg - 0.2, tE);
    tl.to(RB.bars[2], { grow: 1, duration: 0.6 }, tRg);
    tl.to(RB.bars[0], { grow: 1, duration: 1.0, ease: "power2.out" }, tRg + 0.3);
    tl.to(RB.bars[1], { grow: 1, duration: 1.0, ease: "power2.out" }, tLo);
    lab("no change", zx(0), 2.4, 0, tRg + 0.2, tE, "lab34", { w: 200, dy: -56 });
    lab("← earlier", zx(-9.6), 1.2, 0, tRg + 0.4, tE, "lab34 soft", { w: 180, dy: -40 }); lab("later →", zx(4.2), 1.2, 0, tRg + 0.4, tE, "lab34 soft", { w: 160, dy: -40 });
    lab("about " + Math.abs(DC.value).toFixed(1) + " days a decade earlier", zx(DC.value), 1.4, 0, tRg + 0.8, tWo, "val cy", { w: 300, dx: -150, dy: -110 });
    lab(sgn(lo, 2), zx(lo), 0.9, 0.5, tRg + 1.2, tE, "lab34 cy", { w: 120, dx: -130, dy: -20 });
    lab(sgn(hi, 2) + "<em>almost zero</em>", zx(hi), 0.9, 0.5, tAz, tE, "lab34 cy", { w: 200, dx: 12, dy: -30 });
    lab("<small>With the Indian Ocean left out</small>" + sgn(DC.nodip.ci[0], 2) + " to " + sgn(DC.nodip.ci[1], 2) + ": no trend", zx((DC.nodip.ci[0] + DC.nodip.ci[1]) / 2), 0.15, 0.4, tLo + 0.6, tE, "lab34 soft", { w: 380, dx: -190, dy: 24 });
    const m = scene(c0, tE, "cut");
    kinPart(m, "decades.1", widx("decades.1", "are"), 99, { x: LX, y: 190, w: 760, size: 64, em: ["later"], out: t2 });
    kinPart(m, "decades.2", 0, 1, { x: LX, y: 190, w: 400, size: 120, em: ["No."], out: tRg });
    qk(m, "The trend's 95% range, days a decade", LX, 190, 640, tRg, tWo - 0.1);
    note(m, F("e4_detect_text"), LX, 240, 520, tRg + 1.0, tWo - 0.1);
    note(m, "Worked out slightly differently, the range reaches zero.", LX, 240, 520, tWo, tSo);
    kinPart(m, "decades.3", widx("decades.3", "So"), 99, { x: LX, y: 190, w: 700, size: 60, em: ["nothing"] });
    CRED1(c0 + 0.4, tE - 0.1, "The study's dates from CHIRPS rain, " + F("oj_first") + " to " + F("oj_last") + ", with NOAA's relative index and NOAA PSL's Dipole index held fixed");
    void tNo; void t3;
  }

  // ═════════════ 11-12 · what it means for you; the close (Java at dusk, the outlook's dates glowing; the end card) ═════════════
  {
    const c0 = START("you") + 0.3, t2 = at("you.2", -0.3), t3 = at("you.3", -0.3), t4 = at("you.4", -0.3), cE = END("you");
    const k0 = at("close.1", -0.3), k2 = at("close.2", -0.3), k3 = at("close.3", -0.3), k4 = at("close.4", -0.4);
    D.java.order_central.forEach((c) => { HJ.fill[c] = lin(255, 150, 60, 0.7); });
    reliefOn(c0, Object.assign({}, JAVA, { camLon: JAVA.camLon - 2.6, tgtLon: JAVA.tgtLon - 2.0, camAlt: JAVA.camAlt + 1.2, night: 0.42, lightsK: 0.12 }), { fin: 0.9 });
    tl.set(HJ, { order: D.java.order_central, n: D.java.order_central.length, k: 0, key: "hj-you" }, c0 - 0.05);
    tl.set(RL, { heat: HJ }, c0 - 0.05);
    tl.to(HJ, { k: 0.8, duration: 1.2 }, c0 + 0.4);
    tl.to(RL, { camLon: JAVA.camLon + 1.4, tgtLon: JAVA.tgtLon + 1.2, camAlt: JAVA.camAlt, duration: k3 - c0, ease: "sine.inOut" }, c0);
    const m = scene(c0, cE + 0.1, "cut");
    panel(c0, k3, 1160);
    kinPart(m, "you.1", 0, 99, { x: LX, y: 190, w: 760, size: 66, em: ["you?"], out: t2 });
    qk(m, "If you buy rice", LX, 190, 700, t2, t3);
    kinPart(m, "you.2", widx("you.2", "last"), 99, { x: LX, y: 240, w: 720, size: 50, em: ["smaller", "later,"], out: t3 });
    qk(m, "If you farm rain-fed land", LX, 190, 700, t3, t4);
    kinPart(m, "you.3", widx("you.3", "planting"), 99, { x: LX, y: 240, w: 720, size: 50, em: ["rain,", "official"], out: t4 });
    qk(m, "What this cannot tell you", LX, 190, 700, t4, cE + 0.1);
    kinPart(m, "you.4", widx("you.4", "how"), 99, { x: LX, y: 240, w: 720, size: 50, em: ["2027", "abroad."], out: cE + 0.1 });
    CRED1(c0 + 0.4, cE, "Java's rice regencies, lit at the outlook's dates (a research test) · BMKG · " + CREDREL);
    // the close: the question from the start, and its answer
    const mc = scene(k0, k4, "cut");
    kinPart(mc, "close.1", widx("close.1", "will"), 99, { x: LX, y: 200, w: 760, size: 64, em: ["shrink,", "late?"], out: k2 });
    kinPart(mc, "close.2", widx("close.2", "mostly"), widx("close.2", "Last", 2), { x: LX, y: 200, w: 760, size: 84, em: ["later,", "less."], out: k3 });
    note(mc, "Last time: by December " + (F("f24_season") + 1) + ", about " + Math.round(F("f24_back") * 100) + "% of the January to April fall was made up.", LX, 420, 600, word("close.2", "Last", -0.2, 2), k3);
    note(mc, "The tests set for 2027 start to tell in " + monthYear(F("e1a_when")) + ".", LX, 490, 600, word("close.2", "tests", -0.3), k3);
    // close.3: on the website, a regency's own page: when its rains usually start, the outlook's date, its rice land outside irrigation
    const R = REG["3212"];
    tl.to(RL, { camLon: R.lon + 0.4, camLat: -11.6, camAlt: 2.6, tgtLon: R.lon, tgtLat: R.lat, duration: 2.0, ease: "sine.inOut" }, k3 - 0.2);
    tl.to(RL, { camLon: R.lon + 1.1, duration: k4 - k3 - 1.6, ease: "sine.inOut" }, k3 + 1.8);
    tl.set(RL, { hot: ["3212", "-"], hotK: 0, hotLift: 0 }, k3);
    tl.to(HJ, { k: 0.3, duration: 0.8 }, k3);
    tl.to(RL, { hotK: 1, hotLift: 0.05, duration: 0.6 }, k3 + 0.4);
    place("<small>" + R.n + ", on the website</small>rains usually start about " + dayMonth(R.normal) + "<em>the outlook: about " + longDate(R.central) + " · " +
      Math.round(R.rainfed * 100) + "% of its rice land outside an irrigation scheme</em>", R.lon, R.lat, word("close.3", "find", -0.2), k4, { w: 400, dy: -190 });
    panel(k0, k3, 1100);
    CRED1(k0 + 0.2, k4 - 0.1, "The study's outlook (a research test) and record · regency outlines: HDX COD-AB (BPS) · " + CREDREL);
    reliefOff(k4 + 0.6);
    V.nosub("close.4");
    V.endCard(k4, { asof: false, credits: D.credits });
    on(box(V.$("#end"), "asof-end", ASOF, 116, 730, 1700), k4 + 2.0, null, { y: 8 });
  }
