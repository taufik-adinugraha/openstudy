  // ═════════════ 7 · can the government soften the blow? (the studio: Bulog's rice as blocks; imports; then the pumps on Java) ═════════════
  {
    const c0 = START("buffers") + 0.3, t2 = at("buffers.2", -0.3), t3 = at("buffers.3", -0.3), t4 = at("buffers.4", -0.3), t6 = at("buffers.6", -0.3), tE = END("buffers") + 0.1;
    const tNb = word("buffers.1", "Nobody", -0.15), tBut = word("buffers.1", "But", -0.15), t23 = word("buffers.2", "September", -0.3), t26 = word("buffers.2", "October", -0.3);
    const tTw = word("buffers.2", "two", -0.3), tJu = word("buffers.2", "June", -0.3);
    const n23 = Math.round(F("bulog_2023") * 10), n26 = Math.round(F("bulog_oct") * 10), XA = -3.3, XB = 3.0, WCOLS = 6;
    // Bulog's rice, a block for each 100,000 tonnes: late September 2023 against early October 2026
    shot(c0, t3 + 0.1, { tx: 0.0, ty: 1.0, tz: -1.4, dist: 19.5, az: -18, el: 30, shiftX: 0.12, shiftY: -0.06 }, { fin: 0.8, fout: 0.45 });
    move(c0, t2 - c0, { az: -10, dist: 18.2 }); move(t2, t3 - t2, { az: 0, el: 26, dist: 17.8 });
    const WA = addU({ kind: "waffle", n: n23, cols: WCOLS, size: 0.56, gap: 0.1, x: XA, z: 0, show: 0, style: "rkSteel" }, c0, t3 + 0.1);
    const WB = addU({ kind: "waffle", n: n26, cols: WCOLS, size: 0.56, gap: 0.1, x: XB, z: 0, show: 0, style: "rkAmber" }, c0, t3 + 0.1);
    tl.to(WA, { show: n23, duration: 0.9, ease: "none" }, tBut);
    tl.to(WB, { show: n26, duration: 1.6, ease: "none" }, t26 + 0.2);
    lab("<small>Bulog, " + longDate(F("bulog_2023_date")) + "</small>" + F("bulog_2023").toFixed(1) + " million tonnes<em>one block: 100,000 tonnes</em>", XA, 0.6, -1.2, t23, t3, "lab34", { w: 340, dy: -150 });
    lab("<small>Bulog, " + longDate(F("bulog_oct_date")) + "</small>about " + F("bulog_oct").toFixed(1) + " million tonnes", XB, 0.6, -2.9, t26 + 0.6, t3, "lab34 hot", { w: 360, dy: -130 });
    const m = scene(c0, t3, "cut");
    kinPart(m, "buffers.1", 0, 6, { x: LX, y: 190, w: 760, size: 66, em: ["soften"], out: tNb - 0.05 });
    kinPart(m, "buffers.1", 6, 10, { x: LX, y: 190, w: 760, size: 66, em: ["Nobody"], out: t23 - 0.2 });
    const c = lab("<b>0 times</b><em>as much rice in store</em>", (XA + XB) / 2, 0.2, -0.6, tTw - 0.1, t3, "val hot", { w: 240, dy: -40 });
    roll(c.querySelector("b"), F("stock_times"), tTw, 1.0, (v) => v.toFixed(1) + " times");
    void tJu;
    CRED1(c0 + 0.4, t3, "Bulog's stock: Investortrust (" + longDate(F("bulog_2023_date")) + "); National Food Agency (" + longDate(F("bulog_oct_pub")) + ") · the minister: Metro TV (" + longDate("2026-06-24") + ")");
    // imports by year (BPS), and none planned for eating in 2026; ships pass behind
    const I = D.imports, YS = Object.keys(I), KI = 0.75, xs = (i) => -3.6 + i * 1.35, tNo = word("buffers.3", "government", -0.2);
    shot(t3, t4 + 0.1, { tx: 0, ty: 2.0, tz: 0, dist: 17.5, az: -18, el: 12, shiftX: 0.1, shiftY: -0.04 }, { fin: 0.5, fout: 0.45 });
    move(t3, t4 - t3, { az: -4, dist: 16.2 });
    const IB = addU({ kind: "bars", bars: YS.map((y, i) => ({ x: xs(i), z: 0, w: 1.0, d: 1.0, h: Math.max(0.05, I[y] * KI), style: y === "2023" || y === "2024" ? "rkAmber" : "rkSteel", grow: 0 })) }, t3, t4 + 0.1);
    IB.bars.forEach((b, i) => tl.to(b, { grow: 1, duration: 0.8, ease: "power3.out" }, t3 + 0.4 + i * 0.12));
    YS.forEach((y, i) => { lab(y, xs(i), 0, 0.8, t3 + 0.6 + i * 0.12, t4, "lab34 soft", { w: 120, dy: 8 }); lab(I[y].toFixed(2), xs(i), I[y] * KI, 0, t3 + 0.9 + i * 0.12, t4, "val" + (y === "2023" || y === "2024" ? " hot" : ""), { w: 140, dy: -60 }); });
    const OL = addU({ kind: "outline", x: xs(YS.length), y: 0, z: 0, w: 1.0, h: 1.2, d: 1.0, on: 0, color: 0x9fe6c8 }, t3, t4 + 0.1);
    tl.to(OL, { on: 1, duration: 0.6 }, tNo);
    lab("2026", xs(YS.length), 0, 0.8, tNo, t4, "lab34 soft", { w: 120, dy: 8 });
    lab("none planned<em>for eating, the government says</em>", xs(YS.length), 1.2, 0, tNo + 0.3, t4, "lab34 soft", { w: 380, dy: -120 });
    lab("Rice imported each year, million tonnes", (xs(0) + xs(YS.length)) / 2, Math.max(...YS.map((y) => I[y])) * KI + 1.1, 0, t3 + 0.4, t4, "lab34 soft small", { w: 600 });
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
    void tWh; void tRs;
    CRED1(t4 + 0.2, t6, "Ministry of Agriculture (" + longDate("2025-02-28") + ") · the President's staff office, via Kontan (" + longDate("2024-08-05") + ") · " + CREDREL);
    reliefOff(t6 + 0.3);
    tl.set(RL, { hotK: 0, hot: [] }, t6 + 0.35);
    // In short, over the rice in store
    shot(t6, tE, { tx: 1.0, ty: 1.0, tz: -1.4, dist: 22, az: 6, el: 30, shiftX: 0.16, shiftY: 0.02 }, { fin: 0.6, fout: 0.45 });
    move(t6, tE - t6, { az: -2, dist: 21.4 });
    const WC = addU({ kind: "waffle", n: n23, cols: WCOLS, size: 0.56, gap: 0.1, x: -1.3, z: 0, show: n23, style: "rkSteel" }, t6, tE);
    const WD = addU({ kind: "waffle", n: n26, cols: WCOLS, size: 0.56, gap: 0.1, x: 3.0, z: 0, show: n26, style: "rkAmber" }, t6, tE);
    void WC; void WD;
    inShort("buffers.6", { em: ["far", "more", "never"], w: 800 });
    CRED1(t6 + 0.2, tE - 0.1, "Bulog, via Investortrust and the National Food Agency · Ministry of Agriculture · the President's staff office, via Kontan");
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
    note(m, F("e3_n") + " provinces, with their rain-fed shares of " + F("rainfed_year") + ".", LX, 200, 460, tPr, t4);
    kinPart(m, "who.4", widx("who.4", "a"), 99, { x: LX, y: 190, w: 760, size: 58, em: ["rice", "sell."], out: t5 });
    CRED1(c0 + 0.4, t3, "Ministry of Agriculture (" + longDate("2025-02-28") + "): rain-fed rice fields · " + CREDREL);
    CRED1(t3, t5, "BPS, rice production by province, 2023 and 2024 · province outlines: geoBoundaries, © OpenStreetMap contributors (ODbL) · " + CREDREL);
    tl.to(RL, { camLon: INDO.camLon + 1.5, duration: t5 - t4, ease: "sine.inOut" }, t4);
    // who.5 stays on the world: Java at dusk, the farmers' line over it
    tl.to(HP, { k: 0, duration: 0.6 }, t5 - 0.2);
    tl.to(RL, Object.assign({}, JAVA, { camAlt: 6.4, camLat: -16.0, camLon: JAVA.camLon - 1.4, tgtLon: JAVA.tgtLon - 1.2, night: 0.42, duration: 2.4, ease: "sine.inOut" }), t5 - 0.1);
    tl.to(RL, { camLon: JAVA.camLon + 0.2, tgtLon: JAVA.tgtLon + 0.2, duration: t6 - t5 - 2.3, ease: "sine.inOut" }, t5 + 2.3);
    reliefOff(t6 + 0.3);
    // who.5: farmers' terms of trade through 2024 above that year's harvest, month by month: the peak in February, the thinnest month
    svgEl("rect", { x: 620, y: 0, width: 1300, height: 1080, fill: "url(#pp-right)" }, layer(t5, t6 + 0.1, "cut"));
    const g5 = layer(t5, t6 + 0.1), N = D.ntp24, H = D.harvest.months["2024"], X0 = 880, X1 = 1760, px = (i) => X0 + (i / 11) * (X1 - X0), lo = 98, hi = 124, py = (v) => 520 - ((v - lo) / (hi - lo)) * 330;
    pan(g5, t5, t6 + 0.1, 1300, 560, 1.07, -40);
    const tFb = word("who.5", "peaked", -0.3), tHv = word("who.5", "harvested", -0.4), tLt = word("who.5", "late", -0.3);
    H.forEach((v, i) => { vb(g5, px(i) - 22, 768, 44, v * 22, i === 1 ? "warm" : "steel", t5 + 0.3 + i * 0.05, 0.6); if (i % 2 === 0) say(g5, px(i), 800, MON[i].slice(0, 3), "tick-s", "middle", t5 + 0.4); });
    say(g5, X0 - 34, 758, "rice harvested each month, 2024", "rib-soft", "end", t5 + 0.6);
    const ln = svgEl("path", { d: "M" + N.map((v, i) => px(i).toFixed(1) + " " + py(v).toFixed(1)).join("L"), class: "ntp-line" }, g5);
    draw(ln, t5 + 0.6, 1.8, "power1.inOut");
    say(g5, X0 - 30, py(hi) - 48, "farmers' terms of trade, food crops: what they get against what they pay", "rib-lab", "start", t5 + 0.6);
    say(g5, X0 - 30, py(hi) - 20, "above 100: better than in 2018", "rib-soft", "start", t5 + 0.8);
    const pk = svgEl("circle", { cx: px(1), cy: py(N[1]), r: 9, class: "rib-dot" }, g5); on(pk, tFb, null, { in: 0.3 });
    say(g5, px(1) + 18, py(N[1]) - 14, N[1].toFixed(2) + ", February 2024", "rib-hot", "start", tFb + 0.1);
    say(g5, X0 - 34, 708, "February: about " + (F("feb_2024_t") / 1e6).toFixed(1) + " million tonnes", "tick-s hot", "end", tHv);
    const mk = svgEl("circle", { cx: px(4), cy: py(N[4]), r: 8, class: "rib-dot cy" }, g5); on(mk, tLt, null, { in: 0.3 });
    say(g5, px(4) + 16, py(N[4]) + 30, N[4].toFixed(2) + ", May 2024", "rib-cy", "start", tLt + 0.1);
    CRED1(t5 + 0.2, t6, "BPS, farmers' terms of trade for food crops (2018 = 100), and rice production by month, 2024 · " + CREDREL);
    // who.6 and who.7: farm families who buy more rice than they sell, as two hundreds of blocks
    const tL = word("who.6", "about", -0.15), tNl = word("who.6", "almost", -0.15), WX = [-3.0, 3.0];
    shot(t6, t8 + 0.1, { tx: 0, ty: 0.4, tz: -1.5, dist: 20.5, az: 0, el: 34, shiftX: 0.1, shiftY: -0.05 }, { fin: 0.6, fout: 0.45 });
    move(t6, t8 - t6, { dist: 19.6 });
    const NA = addU({ kind: "waffle", n: 100, cols: 10, size: 0.42, gap: 0.08, x: WX[0], z: 0, show: 0, style: "rkSteel", paint: [{ from: 0, to: F("net_land"), k: 0, style: "rkAmber", lift: 0.08 }] }, t6, t8 + 0.1);
    const NB = addU({ kind: "waffle", n: 100, cols: 10, size: 0.42, gap: 0.08, x: WX[1], z: 0, show: 0, style: "rkSteel", paint: [{ from: 0, to: F("net_landless"), k: 0, style: "rkAmber", lift: 0.08 }] }, t6, t8 + 0.1);
    tl.to([NA, NB], { show: 100, duration: 1.2, ease: "none" }, t6 + 0.3);
    tl.to(NA.paint[0], { k: 1, duration: 0.8, ease: "none" }, tL); tl.to(NB.paint[0], { k: 1, duration: 0.8, ease: "none" }, tNl);
    lab("<small>Farm families with land</small>about " + F("net_land") + "%", WX[0], 0.3, -3.0, tL + 0.8, t7, "lab34 hot", { w: 340, dy: -110 });
    lab("<small>Without land</small>almost " + F("net_landless") + "%", WX[1], 0.3, -3.0, tNl + 0.8, t7, "lab34 hot", { w: 300, dy: -110 });
    lab("Buy more rice than they sell (lit) · one block: 1% of families", 0, 0.3, -3.0, t6 + 0.5, t7, "lab34 soft small", { w: 640, dy: -190 });
    const m6 = scene(t6, t8, "cut");
    kinPart(m6, "who.7", 0, 99, { x: LX, y: 190, w: 700, size: 64, em: ["cost,"], out: t8 });
    CRED1(t6 + 0.2, t8, "Dartanto (2010), from the 2005 national household survey (SUSENAS)");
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
      const A0 = -1.6, A1 = 5.2, alongAt = (t) => A0 + ((A1 - A0) * (t - tA)) / (tB - tA + 0.6);
      tl.set(ST, { lon0: 109, lat0: -7, heading: -12, alt: 693, size: 0.012, swathKm: 250, veil: 0.5, from: alongAt(tA + 0.4), frame: 0, paint: 0, beam: 0 }, tA - 0.02);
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
      label3d("space", "<small>Radar satellite</small>Sentinel-1", { lon: p0.lon, lat: p0.lat, alt: 693, dx: 110, dy: -96 }, tN, tCr, { cls: "place nodot", w: 260 });
      const A = V.d3().anchors[V.d3().anchors.length - 1];
      tl.fromTo(A, { lon: p0.lon, lat: p0.lat }, { lon: p1.lon, lat: p1.lat, duration: tCr - tN, ease: "none", immediateRender: false }, tN); }
    const m = scene(c0, tCr, "cut");
    kinPart(m, "space.1", 0, 99, { x: LX, y: 190, w: 760, size: 70, em: ["watch"], out: t2 + 0.3 });
    CRED1(c0 + 0.4, tCr, "Earth: NASA Blue Marble, Black Marble · the satellite: an illustration, not to scale · rain from space against rain gauges: Ramadhan et al. 2022");
    // the clouds: how many ordinary satellite pictures were clear enough to use, month by month, over six of Java's rice regencies
    const CL = D.radar.cloud, KC = 6.0, xs = (i) => -5.5 + i;
    shot(tCr, t4 + 0.1, { tx: 1.2, ty: 1.9, tz: 0, dist: 19.5, az: -18, el: 13, shiftX: 0.2, shiftY: -0.07 }, { fin: 0.6, fout: 0.45 });
    move(tCr, t3 - tCr, { az: -6, dist: 18.2 });
    const wet = (mo) => mo === 12 || mo <= 3, dry = (mo) => mo >= 6 && mo <= 9;
    const CB = addU({ kind: "bars", bars: CL.map(([mo, u]) => ({ x: xs(mo - 1), z: 0, w: 0.72, d: 0.72, h: Math.max(0.05, u * KC), style: wet(mo) ? "rkCoral" : dry(mo) ? "rkBlue" : "rkSteel", grow: 0 })) }, tCr, t3 + 0.1);
    CB.bars.forEach((b, i) => tl.to(b, { grow: 1, duration: 0.7, ease: "power3.out" }, tCr + 0.3 + i * 0.05));
    ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"].forEach((c, i) => lab(c, xs(i), 0, 0.75, tCr + 0.4 + i * 0.03, t3, "lab34 soft", { w: 84, dy: 6 }));
    lab("Ordinary satellite pictures clear enough to use (under " + F("cloud_max") + "% cloud), each month", xs(5.5), 0, 1.5, tCr + 0.3, t3, "lab34 soft", { w: 760, dy: 34 });
    const hiW = Math.max(...CL.filter(([mo]) => wet(mo)).map(([, u]) => u)) * KC, hiD = Math.max(...CL.filter(([mo]) => dry(mo)).map(([, u]) => u)) * KC;
    const cw = lab("<small>December to March</small><b>0%</b>", xs(1), hiW, 0, word("space.2", "only", -0.2), t3, "val", { w: 260, dy: -110 });
    roll(cw.querySelector("b"), F("cloud_wet") * 100, word("space.2", "only", -0.1), 0.8, (v) => Math.round(v) + "%");
    lab("<small>June to September</small>" + Math.round(F("cloud_dry") * 100) + "%", xs(6.5), hiD, 0, word("space.2", "clear", -0.3), t3, "val cy", { w: 260, dy: -110 });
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
    lab("Rice area the study's radar found (lit), against BPS's count (the glass)", rx(1), 0, 1.6, tFd, t4, "lab34 soft", { w: 720, dy: 34 });
    CRED1(t3 + 0.2, t4, "The study's radar test: Copernicus Sentinel-1 (via Microsoft Planetary Computer), " + F("radar_regencies") + " regencies · BPS harvested area · elsewhere in Asia: Nelson et al. 2014");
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

    // the lost satellite, then newer ones: the pass again
    const along2 = pass(tLost, t6 + 0.2, { lon1: 105 });
    { const tN = tLost + 1.0, h = (-12 * Math.PI) / 180, pos = (t) => { const a = along2(t); return { lon: 109 + a * Math.sin(h), lat: -7 + a * Math.cos(h) }; }, p0 = pos(tN), p1 = pos(t5);
      label3d("space", "<small>Sentinel-1B</small>lost " + (F("s1b_text").match(/\d{1,2} [A-Z][a-z]+ \d{4}/) || ["?"])[0] + "; one satellite left", { lon: p0.lon, lat: p0.lat, alt: 693, dx: 110, dy: -96 }, tN, tGr, { cls: "place nodot", w: 340 });
      const A = V.d3().anchors[V.d3().anchors.length - 1];
      tl.fromTo(A, { lon: p0.lon, lat: p0.lat }, { lon: p1.lon, lat: p1.lat, duration: t6 - tN, ease: "none", immediateRender: false }, tN);
      const tNw = word("space.5", "newer", -0.3);
      label3d("space", "<small>Newer satellites</small>Sentinel-1C and 1D (ESA)", { lon: pos(tNw).lon, lat: pos(tNw).lat, alt: 693, dx: 110, dy: -20 }, tNw, t6, { cls: "place nodot", w: 340 });
      const A2 = V.d3().anchors[V.d3().anchors.length - 1];
      tl.fromTo(A2, { lon: pos(tNw).lon, lat: pos(tNw).lat }, { lon: pos(t6).lon, lat: pos(t6).lat, duration: t6 - tNw, ease: "none", immediateRender: false }, tNw); }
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
    shot(c0, tE, { tx: 0.6, ty: 2.4, tz: 0, dist: 15.8, az: -14, el: 6, shiftX: 0.2, shiftY: -0.1 }, { fin: 0.8, fout: 0.45 });
    move(c0, tRg - c0, { az: 4, dist: 14.8 });
    const s0 = DC.trend[0], s1 = DC.trend[1], sl = (s1[1] - s0[1]) / (s1[0] - s0[0]);
    const P = addU({ kind: "scatter", pts: DC.seasons.map((s) => [s[0], s[1]]), xr: [1979, 2027], yr: [-50, 40], w: 7.2, h: 4.6, x: 0.6, y: 0, z: 0, k: 0, line: [sl, s0[1] - sl * s0[0]], lineK: 0, color: 0x9fc4ff, size: 0.08, on: 1 }, c0, tRg + 0.4);
    tl.to(P, { k: 1, duration: 2.4, ease: "none" }, c0 + 0.6);
    tl.to(P, { lineK: 1, duration: 1.4, ease: "power2.inOut" }, tSw);
    const dxr = [1979, 2027], dyr = [-50, 40], DW = 7.2, DH = 4.6, DX = 0.6;
    const XD = (v) => DX + ((v - dxr[0]) / (dxr[1] - dxr[0])) * DW - DW / 2, YD = (v) => ((v - dyr[0]) / (dyr[1] - dyr[0])) * DH;
    [1981, 1990, 2000, 2010, 2025].forEach((y) => lab(String(y), XD(y), 0, 0, c0 + 0.7, tRg, "lab34 soft small", { w: 80, dy: 6 }));
    [-40, 0, 40].forEach((v) => lab(v === 0 ? "usual 0" : (v > 0 ? "+" : "−") + Math.abs(v), DX - DW / 2, YD(v), 0, v > 0 ? t2 - 0.2 : c0 + 0.8, tRg, "lab34 soft small side-r", { w: 120, dx: -132, dy: -16 }));
    lab("days later than usual, El Niño and the Dipole taken out", DX - DW / 2, DH, 0, t2 - 0.1, tRg, "lab34 soft small side", { w: 620, dx: 0, dy: -44 });
    // the trend's 95% range on a ruler of days a decade: earlier to the left, later to the right, no change at zero
    const KD = 0.42, X0 = 0.4, zx = (v) => X0 + v * KD, lo = DC.ci[0], hi = DC.ci[1];
    move(tRg - 0.2, tE - tRg, { tx: 0.2, ty: 1.4, dist: 13.5, az: -8, el: 18 });
    const RB = addU({ kind: "bars", bars: [{ x: zx(lo), y: 0.9, z: 0, h: (hi - lo) * KD, t: 0.5, d: 1.0, style: "rkBlue", grow: 0, axis: "x" },
      { x: zx(DC.nodip.ci[0]), y: 0.15, z: 0, h: (DC.nodip.ci[1] - DC.nodip.ci[0]) * KD, t: 0.32, d: 0.8, style: "rkSteel", grow: 0, axis: "x" },
      { x: zx(0), y: 0, z: 0, w: 0.07, h: 2.2, d: 1.8, style: "rkAmber", grow: 0 }] }, tRg - 0.2, tE);
    tl.to(RB.bars[2], { grow: 1, duration: 0.6 }, tRg);
    tl.to(RB.bars[0], { grow: 1, duration: 1.0, ease: "power2.out" }, tRg + 0.3);
    tl.to(RB.bars[1], { grow: 1, duration: 1.0, ease: "power2.out" }, tLo);
    lab("<small>days a decade</small>no change", zx(0), 2.4, 0, tRg + 0.2, tE, "lab34", { w: 220, dy: -78 });
    lab("later →", zx(0), 2.4, 0, tRg + 0.4, tE, "lab34 soft side", { w: 160, dx: 120, dy: -44 });
    lab("<small>The trend</small>about " + Math.round(Math.abs(DC.value)) + " days a decade earlier", zx(DC.value), 1.4, 0, tRg + 0.8, tWo, "val cy", { w: 420, dx: -380, dy: -240 });
    lab("<small>Its 95% range, from</small>about " + Math.abs(lo).toFixed(1) + " earlier", zx(lo), 1.15, 0.5, tRg + 1.2, tE, "lab34 cy side-r", { w: 240, dx: -252, dy: -30 });
    lab("to almost zero", zx(hi), 1.4, 0.5, tAz, tE, "lab34 cy side-r", { w: 220, dx: -262, dy: -92 });
    lab("<small>With the Indian Ocean left out</small>no trend", zx((DC.nodip.ci[0] + DC.nodip.ci[1]) / 2) + 0.9, 0, 0.4, tLo + 0.6, tE, "lab34 soft", { w: 300, dy: 14 });
    const m = scene(c0, tE, "cut");
    kinPart(m, "decades.1", widx("decades.1", "are"), 99, { x: LX, y: 190, w: 760, size: 64, em: ["later"], out: t2 });
    kinPart(m, "decades.2", 0, 1, { x: LX, y: 190, w: 400, size: 120, em: ["No."], out: tRg });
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
    // each line set big as it is said, its opening words as well (no heading repeating them)
    kinPart(m, "you.2", 0, 99, { x: LX, y: 190, w: 720, size: 50, em: ["buy", "late", "smaller,", "10.5"], out: t3 });
    // you.2: what premium rice costs at the mill now, against a year before, as the prices chapter showed it
    { const tPm = word("you.2", "premium", -0.3), P = D.prices, mA = P.mill[P.mill_prev][0], mB = P.mill[F("mill_date")][0];
      const gy = layer(tPm - 0.2, t3 + 0.1), KPy = 0.024, by = 760, gxy = (i) => 1300 + i * 200;
      svgEl("rect", { x: 700, y: 0, width: 1220, height: 1080, fill: "url(#pp-right)" }, gy);
      say(gy, gxy(0), by - mB * KPy - 150, "Premium rice at the mill, rupiah a kilogram", "rib-lab", "start", tPm + 0.1);
      vb(gy, gxy(0), by, 150, mA * KPy, "steel", tPm + 0.1, 0.7); vb(gy, gxy(1), by, 150, mB * KPy, "warm", tPm + 0.4, 0.8);
      say(gy, gxy(0) + 75, by - mA * KPy - 26, "Rp " + nf(mA), "tick-s", "middle", tPm + 0.6); say(gy, gxy(1) + 75, by - mB * KPy - 26, "Rp " + nf(mB), "tick-s hot", "middle", tPm + 0.9);
      say(gy, gxy(0) + 75, by + 36, monthYear(P.mill_prev), "tick-s", "middle", tPm + 0.3); say(gy, gxy(1) + 75, by + 36, monthYear(F("mill_date")), "tick-s hot", "middle", tPm + 0.6);
      const pv = say(gy, gxy(0.5) + 75, by - mB * KPy - 74, "+0.0%", "big-v hot", "middle", tPm + 0.8);
      roll(pv, F("mill_premium_yoy"), tPm + 0.9, 0.9, (v) => "+" + v.toFixed(1) + "%"); }
    kinPart(m, "you.3", 0, 99, { x: LX, y: 190, w: 720, size: 50, em: ["rain-fed", "official"], out: t4 });
    note(m, "BMKG's outlook: <em>" + F("bmkg_outlook_title") + "</em> (" + longDate(F("bmkg_when_date")) + "), at " + F("bmkg_outlook_site") + ".", LX, 470, 600, word("you.3", "BMKG's", 0.4), t4);
    kinPart(m, "you.4", 0, 99, { x: LX, y: 190, w: 720, size: 50, em: ["cannot", "2027", "abroad."], out: cE + 0.1 });
    CRED1(c0 + 0.4, t3, "Java's rice regencies, lit at the outlook's dates (a research test) · rice at the mill: BPS (" + longDate("2026-10-01") + ") · " + CREDREL);
    CRED1(t3, cE, "Java's rice regencies, lit at the outlook's dates (a research test) · BMKG · " + CREDREL);
    // the close: the question from the start, and its answer
    const mc = scene(k0, k4, "cut");
    kinPart(mc, "close.1", widx("close.1", "will"), 99, { x: LX, y: 200, w: 760, size: 64, em: ["shrink,", "late?"], out: k2 });
    // close.2: the answer; then why this season may not follow it: this El Niño against the last on NOAA's official index, as two
    // columns of light seen low and straight on; then the hopeful fact: Bulog's rice, late September 2023 against early October 2026
    const tTh = word("close.2", "This", -0.3), tHo = word("close.2", "hopeful", -0.6), tTwo = word("close.2", "two", -0.2);
    kinPart(mc, "close.2", 0, widx("close.2", "This"), { x: LX, y: 200, w: 760, size: 76, em: ["later,", "less."], out: tTh });
    kinPart(mc, "close.2", widx("close.2", "This"), widx("close.2", "so"), { x: LX, y: 200, w: 760, size: 64, em: ["stronger,"], out: tHo - 0.1 });
    kinPart(mc, "close.2", widx("close.2", "hopeful") - 1, widx("close.2", "Bulog"), { x: LX, y: 200, w: 760, size: 64, em: ["hopeful"], out: k3 });
    reliefOff(tTh + 0.3);
    shot(tTh, k3 + 0.1, { tx: 1.2, ty: 1.7, tz: 0, dist: 15.5, az: 0, el: 5, shiftX: 0.2, shiftY: -0.04 }, { fin: 0.5, fout: 0.45 });
    const X2 = [-0.2, 2.6], C2 = addU({ kind: "bars", bars: [{ x: X2[0], z: 0, w: 1.3, d: 1.3, h: F("roni_2023") * 1.45, style: "rkSteel", grow: 0, laser: true, zap: 0 },
      { x: X2[1], z: 0, w: 1.3, d: 1.3, h: F("roni_2026") * 1.45, style: "rkAmber", grow: 0, laser: true, zap: 0 }] }, tTh, tHo + 0.5);
    C2.bars.forEach((b, i) => { tl.to(b, { grow: 1, duration: 0.9, ease: "power3.out" }, tTh + 0.3 + i * 0.35); zap3(b, tTh + 0.3 + i * 0.35, 0.9); });
    tl.to(C2.bars, { grow: 0, duration: 0.4, ease: "power2.in" }, tHo);
    ["2023", "2026"].forEach((y, i) => { lab(y, X2[i], 0, 1.1, tTh + 0.5 + i * 0.35, tHo + 0.2, "lab34", { w: 150, dy: 10 });
      lab(sgn(F("roni_" + y), 2), X2[i], F("roni_" + y) * 1.45, 0, tTh + 1.0 + i * 0.35, tHo + 0.2, "val" + (i ? " hot" : ""), { w: 150, dy: -64 }); });
    note(mc, "NOAA's official index, July to September, °C", LX, 380, 500, tTh + 0.5, tHo);
    // the hopeful fact: the rice Bulog held, a block for each 100,000 tonnes
    move(tHo - 0.2, 1.4, { tx: 0.8, ty: 1.0, tz: -1.4, dist: 20.5, el: 28, az: -6, shiftX: 0.14, shiftY: -0.06 });
    const n23 = Math.round(F("bulog_2023") * 10), n26 = Math.round(F("bulog_oct") * 10);
    const WA2 = addU({ kind: "waffle", n: n23, cols: 6, size: 0.56, gap: 0.1, x: -2.3, z: 0, show: 0, style: "rkSteel" }, tHo, k3 + 0.1);
    const WB2 = addU({ kind: "waffle", n: n26, cols: 6, size: 0.56, gap: 0.1, x: 3.7, z: 0, show: 0, style: "rkAmber" }, tHo, k3 + 0.1);
    tl.to(WA2, { show: n23, duration: 0.6, ease: "none" }, tHo + 0.4); tl.to(WB2, { show: n26, duration: 1.2, ease: "none" }, tHo + 0.8);
    lab("<small>Bulog, " + longDate(F("bulog_2023_date")) + "</small>" + F("bulog_2023").toFixed(1) + " million tonnes<em>one block: 100,000 tonnes</em>", -2.3, 0.6, -1.2, tHo + 0.6, k3, "lab34", { w: 340, dy: -150 });
    lab("<small>Bulog, " + longDate(F("bulog_oct_date")) + "</small>about " + F("bulog_oct").toFixed(1) + " million tonnes", 3.7, 0.6, -2.9, tHo + 1.0, k3, "lab34 hot", { w: 340, dy: -130 });
    const s2 = lab("<b>0 times</b><em>the rice in store</em>", 0.45, 0.2, -0.6, tTwo - 0.1, k3, "val hot", { w: 240, dy: -40 });
    roll(s2.querySelector("b"), F("stock_times"), tTwo, 1.0, (v) => v.toFixed(1) + " times");
    // back to Java for close.3
    reliefOn(k3 - 0.3, Object.assign({}, JAVA, { camLon: JAVA.camLon + 1.4, tgtLon: JAVA.tgtLon + 1.2, night: 0.42, lightsK: 0.12 }), { fin: 0.6 });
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
    CRED1(k0 + 0.2, tTh, "The study's outlook (a research test) and record · regency outlines: HDX COD-AB (BPS) · " + CREDREL);
    CRED1(tTh, tHo, "NOAA Climate Prediction Center: the relative Oceanic Niño Index, July to September 2023 and 2026");
    CRED1(tHo, k3, "Bulog's stock: Investortrust (" + longDate(F("bulog_2023_date")) + "); National Food Agency (" + longDate(F("bulog_oct_pub")) + ")");
    CRED1(k3, k4 - 0.1, "The study's outlook (a research test) and record · regency outlines: HDX COD-AB (BPS) · " + CREDREL);
    reliefOff(k4 + 0.6);
    V.nosub("close.4");
    V.endCard(k4, { asof: false, credits: D.credits });
    on(box(V.$("#end"), "asof-end", ASOF, 116, 730, 1700), k4 + 2.0, null, { y: 8 });
  }
