  // ═════════════ 2 · the turns in world trade ═════════════
  // The leaving ship through the decades, its hundred containers dark, then lit and opened by cargo as the World Bank's series counts
  // them: 1962's rubber bales, the oil drums that push them off by 1982 (a price tag on a drum swelling, then shrinking in 1986), the
  // factory crates that come down the belts of sheds rising behind the quay by 2000. The quay's clock tower carries the year. Then
  // the log ramp of the glimpse in an older light: the barrier drops, the plywood mill rises, its one press becomes eight; two trays:
  // the mill's coins against the taller stacks taken from the government and the log producers, the gap they leave. In short: the
  // deck from above in four bands, one for each time, the log ramp's barrier behind.
  const lr = (shares, total) => { const s = shares.reduce((a, b) => a + b, 0), raw = shares.map((v) => (v * total) / s), out = raw.map(Math.floor);
    raw.map((v, i) => [v - out[i], i]).sort((a, b) => b[0] - a[0]).slice(0, total - out.reduce((a, b) => a + b, 0)).forEach(([, i]) => out[i]++); return out; };
  const GRP = ["agri", "fuel", "food", "ores", "manuf"], CARGO_OF = { agri: CG.rubber, fuel: CG.drums, food: CG.sacks, ores: CG.ore, manuf: CG.crates };
  const WC = F("wdi_containers");
  // the deck in a year's blocks (bow to stern: farm raw materials, fuel, food, ores, manufactures), each block lit and opened on its cargo
  const deckYear = (year, t, d, o) => { let s0 = 0; const lay = [];
    GRP.forEach((g) => { const n = WC[String(year)][g]; if (n > 0) lay.push(paint("L", s0, s0 + n, { cargo: CARGO_OF[g], tone: 1, open: 1, dark: 0 }, t, d * n / 100, o)); s0 += n; });
    return lay; };
  // the middle of a block of slots on the leaving deck (over its containers)
  const blockMid = (from, to) => { let x = 0, z = 0; for (let s = from; s < to; s++) { const p = slotW("L", s); x += p[0]; z += p[2]; } return [x / (to - from), DECKY + CHT + 0.05, z / (to - from)]; };
  // a block's label beside it, not on it: off the hull on the water if the block lies on the water side (rows 0-4), else over the
  // quay's edge (rows 5-9); [x, y, z, dy]
  const beside = (from, to) => { let x = 0, r = 0; for (let s = from; s < to; s++) { x += slotW("L", s)[0]; r += Math.floor(s / 10); } x /= to - from; r /= to - from;
    return r < 4.5 ? [x, 0.55, SHZ + 1.88, -16] : [x, QT + 0.05, SHZ - 2.25, -62]; };          // (water side: on the hull's side under the block)
  const labBeside = (html, from, to, t0, t1, cls, w) => { const [x, y, z, dy] = beside(from, to);
    if (z < SHZ) return lab3(html, x, y, z, t0, t1, cls, { w, dy });
    // (a block on the water side: the label stands off the bow at the left, over no cargo, a leader to the block's end)
    let mx = Infinity, mz = 0; for (let s = from; s < to; s++) { const p = slotW("L", s); mx = Math.min(mx, p[0]); mz += p[2]; }
    const W = w + 60, DX = -(W + 90), DY = -40;
    return lab3(leader(DX, DY, W - 16, 44) + plated(html, "plate"), mx - 0.35, DECKY + CHT, mz / (to - from), t0, t1, cls.replace("up ", "").replace(" plate", "") + " nw left plb0", { w: W, dx: DX, dy: DY }); };
  // the clock tower's year (one figure shown at a time, running from one year to the next)
  const CLKP = [CLK[0], CLK[1] + CLKF, CLK[2] + 0.27];
  const yearsOn = (parent, segs, tEnd) => { const vals = [], times = [];
    segs.forEach(([y0, y1, t0, t1]) => { for (let y = y0; y <= y1; y++) { if (vals.length && vals[vals.length - 1] === y) continue; vals.push(y); times.push(y1 === y0 ? t0 : t0 + ((y - y0) / (y1 - y0)) * (t1 - t0)); } });
    return steps(parent, vals, times, tEnd); };
  {
    const c0 = BEG("history"), h1 = at("history.1"), h2 = at("history.2"), h3 = at("history.3"), h4 = at("history.4"), h5 = at("history.5"), h6 = at("history.6"), h8 = at("history.8s"), cEnd = END("history");
    // history.1: the leaving ship at its berth, its hundred containers dark; the tower reads 1962; the camera circles the deck from above
    camU(c0 - 0.2, 2.6, { tx: -8.4, ty: 0.9, tz: 1.0, dist: 17.5, az: 18, el: 40, shiftX: 0, shiftY: 0.02 }, "power2.inOut");
    camU(c0 + 2.4, h2 - c0 - 2.4, { tx: -9.4, tz: 1.4, dist: 16.5, az: -8, el: 46 }, "sine.inOut");      // (the mast's lamps out of the top right, where the mark is)
    tl.to(U, { night: 0.55, duration: 2 }, c0);
    paint("L", 0, 100, { dark: 1, tone: 0, open: 0, cargo: CG.none }, c0 + 0.2, 1.2);
    tl.to(QS, { clock: 1, duration: 0.6 }, h1 - 0.4);
    const clk = label3d("studio", "", { x: CLKP[0], y: CLKP[1], z: CLKP[2], dx: -42, dy: -15 }, h1 - 0.3, cEnd, { cls: "clockyr", w: 84 });
    // ("Yes, more than once.": the tower's year flicks forward through the turns the chapter tells, and back to 1962)
    const tYes = wx("history.1", "Yes,", 0.05), FL = [F("fuel_peak_year"), F("manuf_peak_year"), F("year"), F("wdi_first_year")];
    yearsOn(clk, [[F("wdi_first_year"), F("wdi_first_year"), h1 - 0.3, h1 - 0.3], ...FL.map((y, k) => [y, y, tYes + 0.15 + k * 0.3, tYes + 0.15 + k * 0.3]),
      [F("wdi_first_year"), F("crude_y1"), wx("history.3", "From", 0), wxEnd("history.3", "1974,")],
      [F("crude_y1"), F("fuel_peak_year"), wx("history.3", "By", 0), wxEnd("history.3", "1982,")], [F("fuel_peak_year"), F("oil_fall_year"), h4 - 0.2, wxEnd("history.4", "1986,")],
      [F("oil_fall_year"), F("manuf_peak_year"), wx("history.4", "By", 0), wxEnd("history.4", "2000,")]], h5 - 0.4);
    // history.2: the hundred light by cargo in 1962; the rubber block the largest; one small crate on the quay, too small for a container
    const tFarm = wx("history.2", "farm", -0.2), tRub = wx("history.2", "rubber,", 0.2), tWB = wx("history.2", "World", -0.2), y62 = String(F("wdi_first_year"));
    let s0 = 0; const B62 = {}; GRP.forEach((g) => { B62[g] = [s0, s0 + WC[y62][g]]; s0 += WC[y62][g]; });
    paint("L", B62.agri[0], B62.agri[1], { cargo: CG.rubber, tone: 1, open: 1, dark: 0, pop: 1 }, tFarm, 1.4);
    ["fuel", "food", "ores"].forEach((g, k) => paint("L", B62[g][0], B62[g][1], { cargo: CARGO_OF[g], tone: 1, open: 1, dark: 0, pop: 1 }, tRub + k * 0.35, 0.9));
    // (the deck views sit a little high, so a label beside a block on the water side stays clear of the subtitles)
    camU(h2 + 0.4, tWB - h2, { tx: blockMid(...B62.agri)[0], tz: 1.6, dist: 12.5, az: -30, el: 38, shiftY: 0.01 }, "sine.inOut");
    camU(tWB, h3 - tWB, { tx: -9.6, tz: 1.0, dist: 15, az: -14, el: 36, shiftY: 0.02 }, "sine.inOut");
    labBeside("<small>farm raw materials</small><b>" + Math.round(F("x1962_agri")) + "% of exports, " + y62 + "</b>", ...B62.agri, tFarm + 1.0, h3 - 0.2, "warm up plate", 300);
    tl.to(QS, { crate: 1, duration: 0.5, ease: "back.out(1.6)" }, tRub - 0.3);
    lab3("<small>manufactures</small><b>" + p1(F("x1962_manuf")) + "%</b>", CRATE[0], QT + 0.34, CRATE[2], tRub, h3 - 0.2, "warm up plate", { w: 170, dy: -50 });
    board(["World Bank", "World Development Indicators"], { x: -10.0, y: QT + 0.55, z: -1.55, w: 3.2, h: 0.62, depth: 0.08, tilt: 8, bg: "#0E1A24", fg: "#DCE6EF" }, tWB, h3 + 0.2);
    tl.to(QS, { crate: 0, duration: 0.4 }, h3 + 0.2);
    // history.3: the counter runs to 1974; a price tag on an oil drum swells; drums roll onto the deck and push the bales off; 1982
    const tPr = wx("history.3", "price", -0.2), tSev = wx("history.3", "times.", 0), tBy = wx("history.3", "By", -0.1), tPc = wx("history.3", "percent", -0.6);
    tl.to(QS, { pdrum: 1, duration: 0.6, ease: "back.out(1.5)" }, h3 + 0.2);
    // (the price's words beside the tag; the tag itself, on its stick from the drum's lid, is 0.135 long at US$1.70 and swells to 1.0
    //  at US$12.60: its length in proportion to the price, sevenfold; 1986's fall shrinks it by the same rule, US$25 to US$13)
    const tagHTML = '<div class="ptg"><div class="ptg-a">US$' + F("crude_p0").toFixed(2) + " a barrel, " + F("crude_y0") + '<span class="ptg-a2"> → US$' + F("crude_p1").toFixed(2) + ", " + F("crude_y1") + "</span></div>" +
      '<div class="ptg-b">US$' + F("oil_fall_p0") + " → US$" + F("oil_fall_p1") + " a barrel, " + F("oil_fall_year") + "</div></div>";
    const pt = label3d("studio", tagHTML, { x: DRUM[0] + 0.4, y: DRUM[1] + 1.95, z: DRUM[2], dx: -165, dy: -44 }, h3 + 0.6, wx("history.4", "turned", 0), { cls: "pricetag", w: 330 });
    const ptA = pt.querySelector(".ptg-a"), ptA2 = pt.querySelector(".ptg-a2"), ptB = pt.querySelector(".ptg-b");
    tl.set(ptB, { display: "none" }, h3 + 0.5); tl.set(ptA2, { display: "none" }, h3 + 0.5);
    const TAGL = 2.5;                                       // the tag's size factor at US$12.60 (its length 1.0)
    tl.set(QS, { ptag: TAGL * F("crude_p0") / F("crude_p1") }, h3 + 0.5);
    tl.to(QS, { ptag: TAGL, duration: 1.8, ease: "power1.inOut" }, tPr);
    tl.set(ptA2, { display: "inline" }, tPr + 1.6);
    camU(h3, tBy - h3, { tx: -9.6, ty: 0.9, tz: 0.2, dist: 12.5, az: -12, el: 22, shiftY: -0.07 }, "sine.inOut");
    const y82 = String(F("fuel_peak_year"));
    paint("L", WC[y82].agri, WC[y82].agri + WC[y82].fuel, { cargo: CG.drums, tone: 1, open: 1, dark: 0 }, tSev - 0.6, 3.4, { rev: true });
    let s82 = WC[y82].agri + WC[y82].fuel;
    ["food", "ores", "manuf"].forEach((g) => { paint("L", s82, s82 + WC[y82][g], { cargo: CARGO_OF[g], tone: 1, open: 1, dark: 0 }, tBy + 0.2, 0.6); s82 += WC[y82][g]; });
    camU(tBy, h4 - tBy, { tx: -9.4, ty: 0.8, tz: 1.6, dist: 17, az: -6, el: 58, shiftY: -0.022 }, "power1.inOut");
    labBeside("<small>fuel</small><b>" + Math.round(F("fuel_peak")) + "% of exports, " + y82 + "</b>", WC[y82].agri, WC[y82].agri + WC[y82].fuel, tPc, h4 + 0.2, "warm up plate", 280);
    // history.4: 1986: the tag shrinks; drums roll back off; factory sheds rise and light behind the quay and crates come down their
    // belts; by 2000 the factory crates are the largest block
    const tFell = wx("history.4", "fell", -0.2), tFac = wx("history.4", "factories.", -0.6), tB2 = wx("history.4", "By", -0.1), tPc2 = wx("history.4", "percent", -0.6);
    tl.set(ptA, { display: "none" }, tFell - 0.05); tl.set(ptB, { display: "block" }, tFell - 0.05);
    tl.to(QS, { ptag: TAGL * F("oil_fall_p1") / F("oil_fall_p0"), duration: 1.1, ease: "power2.inOut" }, tFell);
    tl.to(QS, { pdrum: 0, duration: 0.5 }, wx("history.4", "turned", 0));
    deckYear(F("oil_fall_year"), tFell + 0.3, 2.4, { rev: false });
    tl.to(QS.sheds, { on: 1, duration: 1.4, ease: "power2.out" }, tFac);
    camU(h4, tFac + 0.4 - h4, { tx: -13.2, ty: 0.9, tz: -2.2, dist: 13.5, az: 24, el: 24, shiftY: 0.02 }, "power2.inOut");
    camU(tFac + 0.6, tB2 - tFac - 0.4, { tx: -14.6, tz: -3.0, dist: 11, az: 14, el: 20 }, "sine.inOut");
    camU(tB2 + 0.1, h5 - tB2 - 0.1, { tx: -9.4, ty: 0.8, tz: 1.4, dist: 16.5, az: -10, el: 52, shiftY: -0.04 }, "power2.inOut");
    deckYear(F("manuf_peak_year"), tB2 + 0.3, 2.2);
    const y00 = String(F("manuf_peak_year")), c00 = 100 - WC[y00].manuf;
    labBeside("<small>manufactured goods</small><b>" + Math.round(F("manuf_peak")) + "% of exports, " + y00 + "</b>", c00, 100, tPc2, h5 - 0.3, "warm up plate", 300);
    tl.to(QS.sheds, { on: 0, duration: 0.6 }, h5 - 0.4);
    // history.5: back to the log ramp, in an older light; logs roll toward the ship; the barrier drops; the plywood mill rises
    const tBan = wx("history.5", "banned", -0.1), tPly = wx("history.5", "plywood", -0.4);
    oldOn(h5 - 0.6, 0.8, 0.9);
    tl.set(QS.logs, { on: 1, ship: 1, barrier: 0 }, h5 - 0.55);
    tl.set(PQ.poles, { 0: 0 }, h5 - 0.4); tl.set(PQ.poles, { 0: 1 }, cEnd + 1.2);      // (the floodlight pole west of the ramp: history.6's camera went through it)
    camU(h5 - 0.6, 1.2, { tx: RAMPX + 0.8, ty: 1.0, tz: -1.8, dist: 12.5, az: 40, el: 14, shiftX: 0, shiftY: 0 }, "power2.inOut");
    camU(h5 + 0.6, tPly - h5 - 0.4, { tx: RAMPX - 0.2, tz: -3.4, dist: 11.5, az: -28, el: 16 }, "sine.inOut");
    camU(tPly + 0.2, h6 - tPly - 0.6, { tx: RAMPX + 0.2, ty: 1.2, tz: -6.0, dist: 12, az: -36, el: 18 }, "sine.inOut");
    tl.to(QS.logs, { barrier: 1, duration: 0.55, ease: "power2.in" }, tBan);
    lab3("<small>log exports banned</small><b>early " + F("logs_decade") + "</b>", RAMPX - 0.4, QT + 1.55, -2.6, tBan + 0.4, tPly + 1.2, "up plate", { w: 260, dy: -8 });
    tl.to(QS.mill, { on: 1, presses: 1, duration: 1.2, ease: "power2.out" }, tPly);
    lab3("<small>processing at home, an earlier try</small><b>logs into plywood</b>", MILL[0], QT + 2.5, MILL[2], tPly + 0.6, h6 + 2.2, "up plate", { w: 500, dy: 36 });
    // history.6: one press becomes eight; plywood sheets stack and load. Then the two studies, on a plain beam
    const t8x = wx("history.6", "eightfold.", -0.4), tTwo = wx("history.6", "two", -0.1), tOne = wx("history.6", "One", -0.1), tOth = wx("history.6", "other", -0.2), tNet = wx("history.6", "net", -0.2), tInc = wx("history.6", "income", -0.2);
    camU(h6 - 0.5, 1.3, { tx: PRESSX + 0.93, ty: 0.9, tz: -8.7, dist: 6.0, az: -12, el: 30, shiftX: 0, shiftY: 0.02 }, "power2.inOut");      // (the presses, clear of the ramp)
    tl.to(QS.mill, { presses: 8, duration: 1.4, ease: "none" }, t8x);
    tl.to(QS.mill, { sheets: 1, duration: 2.4, ease: "none" }, t8x + 0.4); tl.to(QS.mill, { load: 1, duration: 2.0, ease: "none" }, t8x + 1.6);
    lab3("<small>plywood capacity</small><b>" + F("plywood_times") + " times</b>", PRESSX + 0.93, QT + 1.25, -9.0, t8x + 0.6, tTwo + 1.6, "up plate", { w: 200, dy: -14 });
    // (the two studies: a plain beam, a covered load on each tray, the same size: no amount is drawn. The first study's finding
    //  (earnings) comes over the loading plywood; the beam is the second study's, and comes with "the other")
    const TMX = (TRAY[0][0] + TRAY[1][0]) / 2;
    camU(tTwo + 1.7, tOne - tTwo - 1.8, { tx: PRESSX + 0.4, ty: 0.9, tz: -5.2, dist: 10.5, az: -22, el: 22, shiftX: 0.17, shiftY: 0 }, "power2.inOut");
    camU(tOne - 0.05, tOth - tOne - 0.7, { dist: 9.7, az: -16 }, "sine.inOut");
    camU(tOth - 0.7, 1.4, { tx: TMX, ty: 0.95, tz: -2.2, dist: 7.6, az: 8, el: 16, shiftX: 0.17, shiftY: 0 }, "power2.inOut");
    camU(tOth + 0.75, h8 - tOth - 1.35, { dist: 6.9, az: -7, el: 15 }, "sine.inOut");
    tl.to(QS.trays, { on: 1, load: 1, duration: 0.6, ease: "back.out(1.3)" }, tOth - 0.4);
    const m6s = scene(tOne, h8, "cut"), cited = "as cited in Kurniadi and others, " + F("loss_article_year");
    tag(m6s, "one study", "wood export earnings " + F("log_earn_pct") + "% lower than without a ban<em>" + cited + "</em>", LX, 170, tOne + 0.2, h8 - 0.3, { cls: "plate t28", w: 640 });
    tag(m6s, "the other", F("log_net_loss") + " for Indonesia<em>" + cited + "</em>", LX, 350, tNet - 0.3, h8 - 0.3, { cls: "plate t28", w: 640 });
    lab3("the industry<br>earned", TRAY[0][0], QT + 0.46, TRAY[0][2] + 0.6, tOth + 0.9, h8 - 0.3, "nm plate nw t28", { w: 220, dy: 6 });
    lab3("government and log<br>producers lost", TRAY[1][0] + 0.1, QT + 0.34, TRAY[1][2] + 0.6, tOth + 0.9, h8 - 0.3, "nm plate nw t28", { w: 310, dy: 6 });
    tl.to(QS.trays, { tip: 1, duration: 1.6, ease: "sine.inOut" }, tInc + 0.2);
    tag(m6s, "", "amounts not given in the article · not to scale", LX, 520, tNet + 0.2, h8 - 0.3, { cls: "t28", w: 640 });
    tl.to(QS.trays, { on: 0, load: 0, duration: 0.4 }, h8 - 0.2);
    tl.to(QS.mill, { on: 0, duration: 0.6 }, h8 - 0.2);
    // history.8s, in short: the leaving ship from above, its deck in four bands, one for each time (rubber, oil, factories, a mix: the
    // latest year's groups); the log ramp's barrier behind. A slow circle, then a hold
    inShort("history.8s", cEnd + 0.2); tag(scene(h8, cEnd + 0.2, "cut"), "", "four periods, not shares", LX, 156, h8 + 1.2, cEnd, { cls: "t28", w: 500 });
    oldOff(h8 - 0.4, 0.8);
    const yL = String(F("wdi_years") && Object.keys(F("wdi_years")).map(Number).sort((a, b) => b - a)[0]);
    const mix = lr(GRP.map((g) => WC[yL][g]), 25);
    paint("L", 0, 25, { cargo: CG.rubber, tone: 1, open: 1, dark: 0 }, h8 - 0.2, 0.8);
    paint("L", 25, 50, { cargo: CG.drums, tone: 1, open: 1, dark: 0 }, h8 - 0.2, 0.8);
    paint("L", 50, 75, { cargo: CG.crates, tone: 1, open: 1, dark: 0 }, h8 - 0.2, 0.8);
    { let s = 75; GRP.forEach((g, k) => { const n = mix[k]; for (let q = 0; q < n; q++) { paint("L", s, s + 1, { cargo: CARGO_OF[g], tone: 1, open: 1, dark: 0 }, h8 - 0.2, 0.05); s++; } }); }
    tl.to(DK.L, { gap: 1, duration: 0.8, ease: "sine.inOut" }, h8 - 0.2); tl.to(DK.L, { gap: 0, duration: 0.5 }, cEnd + 0.3);
    camU(h8 - 0.6, 1.6, { tx: -11.5, ty: 0.9, tz: 1.0, dist: 21, az: -10, el: 65, shiftX: 0, shiftY: -0.08 }, "power2.inOut");
    camU(h8 + 1.0, cEnd - h8 - 1.2, { az: -4, el: 64, dist: 20.6 }, "sine.inOut");
    tl.set(QS.logs, { on: 1, ship: 0, barrier: 1 }, h8 - 0.6);
    [["rubber,", 0, 25, "rubber"], ["oil,", 25, 50, "oil"], ["factories,", 50, 75, "factories"], ["mix.", 75, 100, "a mix"]].forEach(([w, a, b, txt]) =>
      lab3(txt, ...blockMid(a, b), wx("history.8s", w, -0.2), cEnd - 0.2, "nmx plate nw", { w: Math.round(txt.length * 13 + 50), dy: -12 }));
    tl.set(QS.logs, { on: 0, barrier: 0 }, cEnd + 0.4);
  }
