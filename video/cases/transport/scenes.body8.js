  // ═════════════ 8 · the jams ═════════════
  // Two copies of the road side by side: on the empty half a car runs to the towers and its timer stops; on the full half the
  // same car is still on its way, and arrives when its timer has run 60% further (lit bars, TomTom's city-centre average). Dusk:
  // over the road a week stands as seven rows of twenty-four short columns, each as tall as that hour's delay; the weekday
  // columns at six in the evening tower, amber; on the road everything brakes. One motorbike in the queue; above it a year as 250
  // tiles; from each a thin slice lifts and stacks into a column of hour blocks, up to 100. One day's tile comes forward; a clock
  // fills 24 minutes. The column is weighed in two stacks: tall glass (time, at the minimum wage), small solid (fuel). A frosted
  // ring closes round the column: rough. In short: the two roads and their bars, the column inside its ring; no lamp lights.
  // Exhaust rises from the queue into the dusk; the camera rises with it over the towers.
  {
    const c0 = BEG("jams"), t1 = at("jams.1"), t2 = at("jams.2"), t3 = at("jams.3"), t4 = at("jams.4"), t5 = at("jams.5");
    const t6 = at("jams.6"), t7 = at("jams.7"), t8 = at("jams.8"), cEnd = END("jams");
    chapKick("jams", t1 + 0.4);
    const north = (v) => v.lane < 5, south = (v) => v.lane >= 5;
    // ── jams.1 · two halves of the road: the north half empties, the south half stays full; a car on each runs to the towers ──
    trafOff(c0 + 0.4, north);
    const tEmpty = wx("jams.1", "empty", -0.3), tTT = wx("jams.1", "TomTom,", -0.3), tStart = t1 + 0.3, RUN = 4.2, SLOW = RUN * (1 + F("tt_center") / 100);
    const CE = veh("car", "amber", 1.0, laneC(2), c0, t3, { s: 1.25 }), CF = veh("car", "amber", 1.0, laneC(7), c0, t3, { s: 1.25 });
    vSet(CE, tStart - 0.2); vSet(CF, tStart - 0.2);
    tl.to(CE, { x: 33.5, duration: RUN, ease: "power1.inOut" }, tStart); tl.to(CF, { x: 33.5, duration: SLOW, ease: "power1.inOut" }, tStart);
    trafDrive(c0 + 0.2, t2 - c0, 2.6, south, "none");
    // their timers: two lit bars at the finish that grow while their cars run (to scale: the full road's ends 60% taller)
    const KT = 0.55, TB = cols3({ vals: [RUN, SLOW], x: 36.2, dx: 0, z: 0, w: 0.7, K: KT, style: "rkSteel" }, c0, t8 - 0.3);
    tl.set(TB.P.bars[0], { z: laneC(2) }, 0); tl.set(TB.P.bars[1], { z: laneC(7) }, 0);
    tl.set(TB.P.bars[1], { style: "amber" }, 0);                                // (stage C, the motion designer's S13: the deeper amber, not a glowing slab)
    tl.set(TB.P.bars, { grow: 1 }, tStart); tl.to(TB.P.bars[0], { h: RUN * KT, duration: RUN, ease: "none" }, tStart); tl.to(TB.P.bars[1], { h: SLOW * KT, duration: SLOW, ease: "none" }, tStart);
    // (the panel's M16: the two timer bars stood as a white pillar in the jam cost's shot; away from jams.3, back for the In short)
    tl.to(TB.P.bars, { grow: 0, duration: 0.4, ease: "power2.in" }, t3 - 0.2); tl.to(TB.P.bars, { grow: 1, duration: 0.5, ease: "power2.out" }, t7 - 0.3);
    lab3("empty roads", 36.2, 0.2, laneC(2) - 1.0, tStart + 0.6, t2 + 0.4, "nmx up plate", { w: 170, dy: -6 });
    lab3("<b>+" + Math.round(F("tt_center")) + "%</b><em>a trip in the centre, 2025 average</em>", 36.2, SLOW * KT + 0.15, laneC(7), tStart + SLOW, t2 + 0.3, "amber up plate", { w: 280, dy: -8 });
    camU(c0 + 0.1, tStart - c0, { tx: 6, ty: 0.8, tz: 0, dist: 16, az: -24, el: 24 }, "power2.inOut");
    camU(tStart, SLOW + 0.4, { tx: 31, ty: 1.2, tz: 0.5, dist: 17, az: -26, el: 22 }, "sine.inOut");                                   // running with the slower car
    credit(t1 + 0.3, t3 - 0.2, "TomTom Traffic Index 2025, TomTom International BV · city-centre zone · " + F("tt_edition"));
    // ── jams.2 · dusk: over the road a week as seven rows of twenty-four columns, each as tall as that hour's delay; weekdays at six
    //    in the evening tower, amber; on the road everything brakes ──
    const tSix = wx("jams.2", "six", -0.3), tTw = wx("jams.2", "twice", -0.3), HPK = +F("tt_pm_hour");
    const hourSay = (h) => (h === 0 ? "midnight" : h < 12 ? h + " am" : h === 12 ? "noon" : h - 12 + " pm");
    tl.to(U, { night: 0.62, duration: 1.6, ease: "sine.inOut" }, t2 - 0.6);
    const WX = (h) => 21.0 + h * 0.62, WZ = (d) => -7.0 - d * 0.75, KW = 0.016;
    const WEEK = addU({ kind: "bars", x: 0, y: 0, z: 0, bars: D.week.map(([d, h, c]) => ({ x: WX(h), z: WZ(d), w: 0.46, d: 0.5, h: Math.max(0.02, c * KW),
      style: h === HPK && d < 5 ? "rkAmber" : "slate", grow: 0 })) }, t2 - 0.6, t3 + 0.6);
    D.week.forEach(([d, h], k) => tl.to(WEEK.bars[k], { grow: 1, duration: 0.4, ease: "power2.out" }, t2 - 0.4 + h * 0.06 + d * 0.04));
    tl.to(WEEK.bars, { grow: 0, duration: 0.4, ease: "power2.in" }, t3 + 0.1);
    ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"].forEach((s, d) => lab3(s, WX(0) - 0.6, 0, WZ(d), t2, tTw + 0.3, "nmx small", { w: 70, dx: -76, dy: -12 }));
    // (stage C, the panel's M15: the hours on plates, "6 pm" no longer amber on amber; the camera keeps them above the source strip)
    [0, 6, 12, HPK].forEach((h) => lab3(hourSay(h), WX(h), 0, WZ(6) - 0.7, t2 + 0.2, tTw + 0.3, "nmx plate nw" + (h === HPK ? " amber" : ""), { w: 110, dx: -55, dy: -44 }));   // (along the far edge: clear of the strip)
    lab3("weekdays, " + hourSay(HPK) + "<b>" + p1(F("tt_pm_kmh")) + " km/h</b><em>" + Math.round(F("tt_pm")) + "% longer than on empty roads</em>", WX(HPK), F("tt_pm") * KW + 0.3, WZ(2), tSix + 0.5, t3 - 0.1, "amber up plate", { w: 300, dy: -8 });
    trafOn(t2 - 0.4, north); trafDrive(t2 - 0.4, 1.6, 1.4, north, "power2.out");
    camU(t2 - 0.4, tTw - t2 + 0.6, { tx: WX(13), ty: 1.0, tz: WZ(1.6), dist: 18, az: -12, el: 36 }, "power2.inOut");
    camU(tTw + 0.3, t3 - tTw, { tx: 26, ty: 0.4, tz: 1.0, dist: 9, az: -34, el: 10 }, "power2.inOut");                                   // down into the queue
    // ── jams.3 · one motorbike in the queue; above it a year as 250 tiles (working days); from each a slice lifts and stacks into a
    //    column of hour blocks, up to 100 ──
    const tYear = wx("jams.3", "year", -0.3), tHours = wx("jams.3", "hours", -0.2), WD = F("working_days");
    // (one of the queue's own motorbikes, in the north half's last lane, nearest the middle of the road)
    const MQv = TRAF.filter((v) => v.lane === 4 && v.kind === "moto").sort((a, b) => Math.abs(a.x0 + 1.4 - 26) - Math.abs(b.x0 + 1.4 - 26))[0];
    const MQX = MQv.x0 + 1.4;
    const SPM = spot(MQX + 0.6, 0.3, laneC(4), t3 - 0.3, t6, { size: 2.8, color: 0xfff1d6, seed: 160 }); tl.to(SPM, { on: 0.9, duration: 0.4 }, t3);
    const YX = (k) => 22.6 + (k % 25) * 0.34, YZ = (k) => -6.9 - Math.floor(k / 25) * 0.34;
    const TILES = addU({ kind: "bars", x: 0, y: 0, z: 0, bars: Array.from({ length: WD }, (_, k) => ({ x: YX(k), z: YZ(k), w: 0.27, d: 0.27, h: 0.05, style: "rkSteel", grow: 0 })) }, t3 - 0.3, t6 + 0.4);
    tl.to(TILES.bars, { grow: 1, duration: 0.2, stagger: 1.2 / WD }, t3 + 0.2);
    lab3("a year: " + WD + " working days", YX(12), 0.1, YZ(WD - 1) - 0.4, t3 + 0.9, t5 - 0.1, "nmx up plate small", { w: 280, dy: -6 });
    const COLX = YX(24) + 1.8, COLZ = YZ(125);
    const HRS = addU({ kind: "stack", x: COLX, z: COLZ, n: F("jam_hours"), size: 0.62, blockH: 0.045, gap: 0.012, show: 0, style: "amber" }, t3, cEnd + 0.6);
    tl.to(HRS, { show: F("jam_hours"), duration: tHours - tYear + 1.6, ease: "power1.inOut" }, tYear - 0.4);
    tl.to(TILES.bars, { h: 0.025, duration: 0.25, stagger: (tHours - tYear + 1.4) / WD }, tYear - 0.3);
    const HTOP = F("jam_hours") * 0.057;
    lab3("about <b>" + Math.round(F("jam_hours")) + " hours</b> a year<em>in the model · by motorbike · by car: " + Math.round(F("jam_hours_car")) + "</em>", COLX, HTOP + 0.2, COLZ, tHours + 0.6, t4, "amber up plate", { w: 300, dy: -8 });
    camU(t3 - 0.1, tYear - t3 + 0.3, { tx: MQX, ty: 0.6, tz: -3, dist: 13, az: -24, el: 26 }, "power2.inOut");
    camU(tYear + 0.3, t4 - tYear - 0.3, { tx: COLX - 2.5, ty: 3.2, tz: COLZ, dist: 20, az: -14, el: 16 }, "sine.inOut");               // craning up the column
    credit(t3, t7 - 0.3, "The hours: the study’s time model (TomTom’s hourly delays on each commuter trip’s roads, " + WD + " working days)");
    // ── jams.4 · one day's tile comes forward; a clock on it fills a wedge of 24 minutes ──
    const tDay = wx("jams.4", "every", -0.4), K1 = 60;
    const DAY = block3(YX(0), 0, YZ(0) + 1.1, 0.6, 0.6, 0.08, "rkSteel", t4 - 0.3, t5 + 0.4);
    tl.to(DAY.bars[0], { grow: 1, duration: 0.3 }, t4 - 0.1); tl.to(DAY, { y: 0.6, duration: 0.6, ease: "power2.out" }, t4); tl.to(DAY.bars[0], { grow: 0, duration: 0.3 }, t5 - 0.4);
    // (stage C, the panel's M15: the clock and its words on a dark card to the left of the column, not on the amber)
    const gK = layer(t4 - 0.2, t5 + 0.2, "cut");
    svgEl("rect", { x: 230, y: 370, width: 340, height: 420, rx: 22, class: "vg-card" }, gK);
    const CK = clockFace(gK, 400, 520, 92);
    CK.set(0, 0, 0); tl.fromTo(CK.g, { opacity: 0 }, { opacity: 1, duration: 0.35, immediateRender: false }, t4);
    CK.ring(F("jam_min_day") / K1, t4 + 0.3, 1.6); CK.run(0, F("jam_min_day") / K1, t4 + 0.3, 1.6);
    T(gK, 400, 690, "about " + Math.round(F("jam_min_day")) + " minutes", "clk-t", "middle"); T(gK, 400, 728, "every working day", "clk-l", "middle");
    T(gK, 400, 762, "in the model", "clk-l2", "middle");
    camU(t4 - 0.2, t5 - t4 + 0.2, { tx: YX(0) + 0.6, ty: 0.7, tz: YZ(0) + 1.1, dist: 7.5, az: -26, el: 22 }, "power2.inOut");
    // ── jams.5 · the column of hours weighed in two stacks: tall glass (the time, at the minimum wage), small solid (fuel) ──
    // (stage C, the panel's M16: the price stood beside the solid column of hours and read as a stack of cash. Now the two money
    //  stacks stand a clear step west of the hours (the towers out of the shot, the year's tiles gone), the glass one filled with
    //  pale glass, its label on it; the hours keep their own label)
    const tTime = wx("jams.5", "time,", -0.3), tFuel5 = wx("jams.5", "fuel", -0.3), KM = 1.15, GX5 = COLX - 2.5, SX5 = COLX - 3.9;
    tl.to(TILES.bars, { grow: 0, duration: 0.4, ease: "power2.in" }, t5 - 0.4);
    const RT = F("jam_rp_time") / 1e6, RF = F("jam_rp_fuel") / 1e6;
    const GLS = addU({ kind: "outline", x: GX5, y: 0, z: COLZ, w: 0.9, h: RT * KM, d: 0.9, on: 0, color: 0xe4ebf2 }, t5 - 0.2, cEnd + 0.6);
    // (pale glass: a band of glass from the floor to its height, densest low, a bright line round its top)
    const GLC = addU({ kind: "bars", x: 0, y: 0, z: 0, bars: [{ x: GX5, z: COLZ, w: 0.86, d: 0.86, h: 0.002, style: "rkSteel", grow: 0, band: [0.002, RT * KM] }] }, t5 - 0.2, cEnd + 0.6);
    tl.to(GLS, { on: 0.9, duration: 0.6 }, tTime); tl.to(GLC.bars[0], { grow: 1, duration: 0.9, ease: "power2.out" }, tTime);
    const SOL = block3(SX5, 0, COLZ, 0.9, 0.9, RF * KM, "amber", t5 - 0.2, cEnd + 0.6); tl.to(SOL.bars[0], { grow: 1, duration: 0.6, ease: "power2.out" }, tFuel5);
    // (the statistician's S11: whose money: a commuter's who rides or drives, as the page words it)
    lab3("time, valued at the minimum wage<b>Rp " + p1(RT) + " million</b> a year<em>for a commuter who rides or drives</em>", GX5, RT * KM + 0.2, COLZ, tTime + 0.6, t6 + 0.2, "up plate nw", { w: 380, dy: -6 });
    lab3("fuel burned in queues<b>Rp " + p1(RF) + " million</b>", SX5, RF * KM + 0.2, COLZ, tFuel5 + 0.5, t6 + 0.2, "amber up plate nw", { w: 250, dx: -250, dy: -6 });
    lab3("about <b>" + Math.round(F("jam_hours")) + " hours</b> a year<em>in the model</em>", COLX, HTOP + 0.2, COLZ, t5 - 0.2, t7 - 0.2, "amber up plate nw", { w: 230, dy: -8 });
    tag(scene(tTime, t6 + 0.2, "cut"), "", "<b>" + Math.round(F("jam_time_pct")) + "%</b> is time, not money paid out", LX, 112, tTime + 0.6, t6, { cls: "plate", w: 480 });
    camU(t5 - 0.2, tFuel5 - t5 + 0.2, { tx: GX5 + 0.5, ty: 3.1, tz: COLZ, dist: 18.5, az: -8, el: 12 }, "power2.inOut");
    camU(tFuel5, t6 - tFuel5, { tx: GX5 - 0.1, ty: 3.0, tz: COLZ, dist: 19, az: -14, el: 13 }, "sine.inOut");
    // ── jams.6 · a frosted ring closes round the column of hours: from the same model, rough ──
    const tRough6 = wx("jams.6", "rough", -0.3);
    // (the kit's ring adds its own y to the item's, so half of the height is given)
    const FRJ = model("zonering", { x: COLX, y: HTOP * 0.275, z: COLZ, r: 0.95, color: 0xe6eef6, k: 0, on: 1, drop: 0 }, t6 - 0.2, cEnd + 0.6);
    const FRJh = spot(COLX, HTOP * 0.55, COLZ + 0.6, t6 - 0.2, cEnd + 0.6, { size: 8, color: 0xe6eef6, seed: 161 });
    tl.to(FRJ, { k: 1, duration: 0.9, ease: "power2.inOut" }, wx("jams.6", "failed", -0.4)); tl.to(FRJh, { on: 0.45, duration: 0.6 }, wx("jams.6", "failed", -0.2));
    lab3("from the same model: <b>rough</b>", COLX, HTOP * 0.55, COLZ, tRough6, t8, "nmx plate", { w: 260, dx: 60, dy: -10 });
    camU(t6 - 0.2, t7 - t6, { tx: COLX - 0.6, ty: HTOP * 0.56, tz: COLZ, dist: 19, az: -16, el: 20 }, "sine.inOut");
    // ── jams.7 · In short: the two roads and their bars, the column of 100 hours inside its ring; no lamp lights ──
    inShort("jams.7", t8 - 0.3);
    camU(t7 - 0.3, 2.0, { tx: 31, ty: 1.4, tz: -3.0, dist: 27, az: -26, el: 18 }, "power2.inOut");
    camU(t7 + 1.75, t8 - t7 - 2.1, { az: -20, dist: 26.5 }, "sine.inOut");
    // (stage C, the editor's S8: "+60%" has its place, and the white bar its name)
    lab3("<b>+" + Math.round(F("tt_center")) + "%</b> in the centre", 36.2, SLOW * KT + 0.15, laneC(7), t7 + 0.4, t8 - 0.3, "amber up plate nmx nw", { w: 200, dy: -8 });
    lab3("empty roads", 36.2, RUN * KT + 0.15, laneC(2), t7 + 0.5, t8 - 0.3, "up plate nmx nw", { w: 150, dy: -8 });
    lab3("about <b>" + Math.round(F("jam_hours")) + " hours</b> a year", COLX, HTOP * 0.85, COLZ, t7 + 0.6, t8 - 0.3, "amber plate nmx", { w: 230, dx: -260, dy: -10 });
    // ── jams.8 · exhaust rises from the queue into the dusk; the camera rises with it over the towers ──
    const tExh = wx("jams.8", "exhaust", -0.6);
    [FRJ].forEach((R) => tl.to(R, { k: 0, duration: 0.3 }, t8)); tl.to(FRJh, { on: 0, duration: 0.3 }, t8);
    tl.to(GLS, { on: 0, duration: 0.4 }, t8); tl.to([SOL.bars[0], GLC.bars[0]], { grow: 0, duration: 0.4 }, t8); tl.to(HRS, { show: 0, duration: 0.5 }, t8);
    const PL = [6, 14, 22, 30].map((x, k) => addU({ kind: "gas", mode: "plume", color: "grey", n: 520, x: 0, z: 0, src: [x, 0.4, (k % 2 ? 2 : -2)], run: 3, rise: 7.5, spread: 3.6, dir: 0.4,
      size: 3.2, t: 0, on: 0, alpha: 0.12, life: 1, seed: 170 + k }, t8 - 0.4, cEnd + 1.2));
    PL.forEach((g) => { clock(g, t8 - 0.4, cEnd + 1.2); tl.to(g, { on: 1, duration: 1.2 }, tExh); tl.to(g, { on: 0, duration: 0.8 }, cEnd + 0.3); });
    camU(t8 - 0.2, cEnd - t8 + 1.2, { tx: 26, ty: 6.5, tz: 0, dist: 24, az: -18, el: 16 }, "sine.inOut");
    trafOff(cEnd + 0.4); tl.to(U, { night: 0.45, duration: 0.6 }, cEnd + 0.6);
  }
