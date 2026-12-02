  // ═════════════ 9 · Fuel and rice ═════════════
  // (DIRECTION.md section 3, chapter 9; bought.3 and bought.6 are cut.) bought.1: an oil tanker ties up, blue-lit; the bill as a column
  // of coins rises and falls as the years run. bought.2: seventeen year tiles, a price tag or a tanker on each, the larger lit; then
  // two tankers drawn to length. bought.4: a ship of rice sacks; lit bars, one a year; the sacks pile high in 2024. bought.5s, in
  // short: the two tankers and the rice bars. No lamp lights in this chapter.
  {
    const c0 = BEG("bought"), b1 = at("bought.1"), b2 = at("bought.2"), b4 = at("bought.4"), b5 = at("bought.5s"), cEnd = END("bought");
    chapKick("bought", b1 + 1.6);
    // ── bought.1: the arriving berth: the tanker ties up; the bill of coins ──
    tl.to(QS, { wdoor: 0, duration: 0.3 }, c0); tl.set(PQ.poles, { 2: 0, 3: 0 }, c0);
    camU(c0 - 0.2, 2.6, { tx: 5.4, ty: 1.5, tz: 0.4, dist: 12, az: 10, el: 15, shiftX: 0, shiftY: 0 }, "power2.inOut");
    camU(c0 + 2.5, b2 - c0 - 2.8, { az: 4, dist: 11.7 }, "sine.inOut");
    tl.set(PQ, { billOn: 1, bill: 0 }, c0 + 0.4);
    tl.to(PQ, { tkA: 1, duration: 2.2, ease: "power2.out" }, b1 - 0.6);
    const BY = F("oil_bill_by_year"), BYR = Object.keys(BY).map(Number), tB0 = b1 + 0.6, step = 0.34;
    tl.to(PQ, { bill: BY[BYR[0]] / 1000, duration: 0.6, ease: "power2.out" }, tB0 - 0.5);
    BYR.slice(1).forEach((y, k) => tl.to(PQ, { bill: BY[y] / 1000, duration: 0.3, ease: "power1.inOut" }, tB0 + 0.2 + (k + 1) * step));
    const yrB = box(scene(b1, b2, "cut"), "datestamp yr-big", "<small>Year</small>", LX, 430, 300); on(yrB, b1 + 0.3, b2 - 0.3);
    steps(el("div", "tk", yrB), BYR, BYR.map((y, k) => (k ? tB0 + 0.2 + k * step : tB0)), b2 - 0.3);
    tag(scene(b1, b2, "cut"), "The oil bill", "crude oil and oil products bought from abroad<br><em>a coin: US$1 billion, in each year’s dollars</em>", LX, 150, b1 + 0.8, b2 - 0.3, { cls: "plate t28 blk", w: 640 });
    tag(scene(b1 + 2, b2, "cut"), "", "oil and gas: bought more than sold in every year since " + F("oilgas_deficit_since") + " (BPS)", LX, 310, b1 + 3.0, b2 - 0.3, { cls: "plate t28", w: 640 });
    credit(b1 + 0.5, b2 - 0.2, F("page_bps") + " · oil and gas trade by value", { x: RX, anchor: "end" });
    // ── bought.2: the seventeen tiles; then the two tankers ──
    const tBut = wx("bought.2", "But", -0.25);
    tl.to(PQ, { billOn: 0, duration: 0.01 }, b2 + 0.4); tl.to(PQ, { tkA: 0, duration: 0.8, ease: "power2.in" }, b2 - 0.4);
    camU(b2 - 0.6, 1.9, { tx: TLX0 + 4 * TLP - 0.1, ty: 0.7, tz: TLZ - 0.5, dist: 11.4, az: 0, el: 32 }, "power2.inOut");
    camU(b2 + 1.4, tBut - b2 - 1.8, { az: 2, dist: 11.2 }, "sine.inOut");
    tl.to(PQ, { tilesOn: 1, duration: 0.7, ease: "power2.out" }, b2 - 0.5); tl.to(PQ, { tiles: 17, duration: 4.6, ease: "none" }, b2 + 0.1);
    const YR = Array.from({ length: F("tr2b_n_years") }, (_, k) => F("tr2b_y0") + k);
    YR.forEach((y, k) => lab3(String(y), TLX0 + (k % 9) * TLP, QT + 0.1, TLZ - (k < 9 ? TLR : 0) + 0.5, b2 + 0.1 + (k + 0.4) * 0.26, tBut - 0.3, "nm t28", { w: 90, dy: -2 }));
    tag(scene(b2, tBut, "cut"), "What moved the bill that year", "price tag: a change in prices · tanker: a change in the amount bought", LX, 150, b2 + 0.4, tBut - 0.3, { w: 640, cls: "plate t28" });
    credit(b2 + 0.4, tBut - 0.2, F("page_bps") + " · oil and gas trade");
    tl.to(PQ, { tilesOn: 0, duration: 0.7, ease: "power2.in" }, tBut);
    tl.to(PQ, { tkA: 1, tkB: 1, duration: 1.8, ease: "power2.out" }, tBut + 0.3);
    // (square to the line the two lie on, so both are the same distance away: their lengths on screen are in proportion)
    camU(tBut - 0.2, 2.2, { tx: (TKX[0] + TKX[1] + TK1) / 2, ty: 0.9, tz: TKZ, dist: 15.2, az: 0, el: 20, shiftX: 0, shiftY: 0 }, "power2.inOut");
    camU(tBut + 2.2, b4 - tBut - 3.0, { dist: 14.6, el: 23 }, "sine.inOut");
    lab3("<small>" + F("whole_from") + "</small><b>" + Math.round(F("kt_from") / 1000) + " million tonnes</b>", TKX[0] + TK0 / 2, QT + 1.5, TKZ, wx("bought.2", "35", -0.2), b4 - 0.3, "up plate nw t28", { w: 280, dy: -8 });
    lab3("<small>" + F("whole_to") + "</small><b>" + Math.round(F("kt_to") / 1000) + " million tonnes</b>", TKX[1] + TK1 / 2, QT + 1.5, TKZ, wx("bought.2", "55", -0.2), b4 - 0.3, "up plate nw t28", { w: 280, dy: -8 });
    tag(scene(tBut, b4, "cut"), "", F("whole_from") + " to " + F("whole_to") + ": more bought added US$" + p1(F("whole_v") / 1000) + " billion; prices took US$" + p1(-F("whole_p") / 1000) + " billion off<br>the bill itself: US$" + p1(BY[F("whole_from")] / 1000) + " → " + p1(BY[F("whole_to")] / 1000) + " billion; the two effects overlap by US$" + p1(-F("whole_rem") / 1000) + " billion", LX, 714, wx("bought.2", "grew:", 0.4), b4 - 0.3, { w: 1280, cls: "plate t28 nobal" });
    credit(tBut + 0.2, b4 - 0.2, F("page_bps") + " · oil and gas trade by weight", { x: RX, anchor: "end" });
    // ── bought.4: a ship of rice sacks at the same berth; the lit bars; the sacks on the quay ──
    tl.to(PQ, { tkA: 0, tkB: 0, duration: 0.8, ease: "power2.in" }, b4 - 0.6);
    tl.to(QS.shipR, { lights: 0.35, duration: 0.2 }, b4 - 0.6);
    tl.set(QS.shipR, { x: 22 }, b4 - 0.3); tl.to(QS.shipR, { x: 0, duration: 1.4, ease: "power2.out" }, b4 - 0.2);
    paint("R", 0, 100, { vis: 1, dark: 0, tone: 0.5, open: 1, cargo: CG.sacks }, b4 - 0.3, 0.02);
    camU(b4 - 0.6, 1.8, { tx: 11.2, ty: 1.3, tz: -1.0, dist: 12.4, az: -10, el: 25, shiftX: 0, shiftY: -0.1 }, "power2.inOut");
    camU(b4 + 1.3, b5 - b4 - 1.8, { az: 4, dist: 12 }, "sine.inOut");
    const RB = F("rice_by_year"), RY = Object.keys(RB).map(Number), RH = 2.5 / F("rice_peak"), tGrow = b4 + 0.6;
    const rbar = addU({ kind: "bars", x: 0, y: QT, z: 0, bars: RY.map((y, k) => ({ x: RICEX0 + k * RICEP, z: RICEZ, w: 0.5, d: 0.5, h: RB[y] * RH, style: "rkCoral", grow: 0 })) }, b4 - 0.3, cEnd + 0.4);
    const t24 = wx("bought.4", "2024,", -0.6), t25 = wx("bought.4", "2025", -0.4);
    RY.forEach((y, k) => tl.to(rbar.bars[k], { grow: 1, duration: 0.7, ease: "power2.out" }, F("rice_base_years").includes(y) ? tGrow + k * 0.3 : y === F("rice_peak_year") ? t24 - 0.2 : y === F("rice_last_year") ? t25 - 0.2 : t24 - 1.0));
    lab3("<small>" + RY[0] + "–" + F("rice_base_years")[3] + "</small><b>about " + p1(F("rice_base") / 1e6) + " million tonnes a year</b>", RICEX0 + 1.1, QT + 0.7, RICEZ, tGrow + 1.4, t25 + 0.3, "up plate nw t28", { w: 440, dy: -10 });
    lab3("<small>" + (F("rice_base_years")[3] + 1) + "</small><b>" + p1(F("rice_2023") / 1e6) + "</b>", RICEX0 + 4 * RICEP, QT + F("rice_2023") * RH + 0.15, RICEZ, t24 - 0.6, b5 - 0.2, "warm up plate nw t28", { w: 130, dy: -8 });
    lab3("<small>" + F("rice_peak_year") + "</small><b>" + p1(F("rice_peak") / 1e6) + " million tonnes</b>", RICEX0 + 5 * RICEP, QT + F("rice_peak") * RH + 0.15, RICEZ, t24 + 0.1, b5 - 0.2, "warm up plate nw t28", { w: 290, dy: -8 });
    lab3("<small>" + F("rice_last_year") + "</small><b>" + (F("rice_last") / 1e6).toFixed(2) + "</b>", RICEX0 + 6 * RICEP, QT + F("rice_last") * RH + 0.15, RICEZ, t25 + 0.1, b5 - 0.2, "warm up plate nw t28", { w: 130, dy: -8 });
    tl.to(PQ, { sacks: F("rice_base") / 1e5, duration: 0.8, ease: "none" }, tGrow); tl.to(PQ, { sacks: F("rice_2023") / 1e5, duration: 0.6 }, t24 - 1.0); tl.to(PQ, { sacks: F("rice_peak") / 1e5, duration: 1.2, ease: "none" }, t24 - 0.2); tl.to(PQ, { sacks: F("rice_last") / 1e5, duration: 1.0, ease: "power1.in" }, t25 - 0.2);
    RY.forEach((y, k) => lab3("’" + String(y).slice(2), RICEX0 + k * RICEP, QT + 0.1, RICEZ + 0.38, b4 + 0.9, b5 - 0.2, "nm t28", { w: 70, dy: 2 }));
    credit(b4 + 0.4, b5 - 0.2, F("page_bps") + " · rice imports, by weight", { x: RX, anchor: "end" });
    // ── bought.5s, in short: the two tankers and the rice bars; a slow circle, then a hold ──
    inShort("bought.5s", cEnd + 0.2);
    tl.to(QS.shipR, { x: 60, duration: 1.0, ease: "power2.in" }, b5 - 0.5); paint("R", 0, 100, { vis: 0 }, b5 - 0.2, 0.05);
    tl.to(PQ, { tkA: 1, tkB: 1, duration: 1.4, ease: "power2.out" }, b5 - 0.2);
    camU(b5 - 0.4, 2.2, { tx: 7.9, ty: 1.3, tz: 0.8, dist: 18.5, az: -6, el: 19, shiftY: 0 }, "power2.inOut");
    camU(b5 + 2.0, cEnd - b5 - 2.2, { az: 5, dist: 16.6 }, "sine.inOut");
    tl.to(PQ, { tkA: 0, tkB: 0, sacks: 0, duration: 0.4 }, cEnd + 0.6); tl.to(PQ, { tilesOn: 0, duration: 0.1 }, cEnd);
  }
