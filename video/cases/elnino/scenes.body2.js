  // ═════════════ 4 · less rice, or later rice? (the studio: the year's harvest month by month as columns) ═════════════
  {
    const c0 = START("harvest") + 0.3, tE = END("harvest") + 0.1, H = D.harvest.months, K = 0.42, xs = (i) => -5.06 + 0.92 * i, AX = 6.5;
    const t2 = at("harvest.2", -0.3), t3 = at("harvest.3", -0.3), t4 = at("harvest.4", -0.3), t5 = at("harvest.5", -0.3), t6 = at("harvest.6", -0.3);
    const t7 = at("harvest.7", -0.3), t8 = at("harvest.8", -0.3), t9 = at("harvest.9", -0.3);
    // the twelve months, from 2023; each year is the same twelve columns, changing height and colour
    shot(c0, t5 + 0.1, { tx: 0.9, ty: 2.6, tz: 0, dist: 21, az: -20, el: 13, shiftX: 0.2, shiftY: -0.09 }, { fin: 0.8, fout: 0.45 });
    const MB = addU({ kind: "bars", bars: H["2023"].map((v, i) => ({ x: xs(i), z: 0, w: 0.72, d: 0.72, h: v * K, style: "rkSteel", grow: 0 })) }, c0, t5 + 0.1);
    MB.bars.forEach((b, i) => tl.to(b, { grow: 1, duration: 0.8, ease: "power3.out" }, c0 + 0.4 + i * 0.06));
    const setYear = (y, t, from, to, style, d) => MB.bars.slice(from, to).forEach((b, k) => { const i = from + k;
      tl.set(b, { style }, t + k * 0.03); tl.to(b, { h: H[y][i] * K, duration: d || 0.9, ease: "power2.inOut" }, t + k * 0.03); });
    const mlab = (t1) => ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"].forEach((c, i) => lab(c, xs(i), 0, 0.75, word("harvest.2", "every", -0.2) + i * 0.03, t1, "lab34 soft", { w: 84, dy: 6 }));
    // harvest.1: the question; harvest.2: the answer first, then 2024 against 2023 over two windows: the calendar year, January to
    // December, and the crop year, October to September (October to December 2023 join on the left for it)
    const tAns = word("harvest.2", "BPS", -0.2), t24 = word("harvest.2", "January", -0.2), tTn = word("harvest.2", "about", -0.2);
    const tCal = word("harvest.2", "calendar", -0.3), tCrop = word("harvest.2", "crop", -0.3), tOc = word("harvest.2", "October", -0.1);
    move(c0, t2 - c0, { az: -12, dist: 20 });
    move(t2, tCrop - 0.4 - t2, { az: 2, dist: 19.4 });
    const m1 = scene(c0, t3, "cut");
    kinPart(m1, "harvest.1", 0, 99, { x: LX, y: 190, w: 760, size: 70, em: ["less", "later"], out: t2 + 0.2 });
    kinPart(m1, "harvest.2", 0, 4, { x: LX, y: 190, w: 760, size: 70, em: ["later,", "less."], out: tAns + 0.6 });
    mlab(t5);
    // which year is which, on the floor in front of the months
    lab("<small>Rice harvested each month</small>2023", (xs(0) + xs(11)) / 2, 0, 1.5, tAns + 0.7, t24 + 0.1, "lab34 soft", { w: 520, dy: 44 });
    lab("<small>Rice harvested each month</small>2024 (amber) against 2023", (xs(0) + xs(11)) / 2, 0, 1.5, t24 + 0.1, tCrop, "lab34 soft", { w: 620, dy: 44 });
    lab("<small>Rice harvested each month</small>October 2023 to December 2024", (xs(-3) + xs(11)) / 2, 0, 1.5, tCrop, t3, "lab34 soft", { w: 620, dy: 44 });
    setYear("2024", t24 + 0.1, 0, 4, "rkAmber");
    const top23 = Math.max(...H["2023"]) * K, BY = top23 + 0.5, BK = top23 + 2.05;
    const ja = lab("<small>January to April 2024</small><b>0%</b><em>against 2023</em>", (xs(0) + xs(3)) / 2, top23, 0, t24 + 0.2, tCal + 0.1, "val", { w: 320, dy: -150 });
    roll(ja.querySelector("b"), Math.abs(F("f24_janapr")) * 100, t24 + 0.3, 1.1, (v) => "−" + v.toFixed(2) + "%");
    tl.set(ja.querySelector("em"), { textContent: "about " + F("loss_janapr_2024_mt").toFixed(1) + " million tonnes of grain" }, tTn);
    // the calendar year: May to December join 2024; a bracket over January to December
    setYear("2024", tCal + 0.1, 4, 12, "rkAmber");
    const BC = bracket3(xs(0) - 0.42, xs(11) + 0.42, BY, 0, tCal + 0.3, t3);
    const cl = lab("<small>Calendar year</small><b>0%</b><em>2024 against 2023</em>", xs(10.2), BY, 0, tCal + 0.3, t3, "val cy", { w: 250, dy: -122 });
    roll(cl.querySelector("b"), Math.abs(F("f24_year")) * 100, tCal + 0.4, 1.0, (v) => "−" + v.toFixed(2) + "%");
    // the crop year: October to December 2023 join on the left; a bracket over October 2023 to September 2024
    tl.to(U, { tx: -0.9, dist: 23.5, az: -2, shiftX: 0.14, duration: 1.3, ease: "sine.inOut" }, tCrop - 0.4);
    const PB = addU({ kind: "bars", bars: [9, 10, 11].map((mo, k) => ({ x: xs(k - 3), z: 0, w: 0.72, d: 0.72, h: H["2023"][mo] * K, style: "rkSteel", grow: 0 })) }, tCrop - 0.2, t3 + 0.1);
    PB.bars.forEach((b, k) => tl.to(b, { grow: 1, duration: 0.7, ease: "power3.out" }, tCrop + k * 0.08));
    ["O", "N", "D"].forEach((c, k) => lab(c, xs(k - 3), 0, 0.75, tCrop + 0.1 + k * 0.05, t3, "lab34 soft", { w: 60, dy: 6 }));
    const BR = bracket3(xs(-3) - 0.42, xs(8) + 0.42, BK, 0, tCrop + 0.5, t3);
    const cy = lab("<small>Crop year</small><b>0%</b><em>October 2023 to September 2024</em>", xs(-3) - 0.42, BK, 0, tCrop + 0.5, t3, "val side-r", { w: 300, dx: -316, dy: -50 });
    roll(cy.querySelector("b"), Math.abs(F("cy24_fall")) * 100, tOc + 0.4, 1.0, (v) => "−" + v.toFixed(1) + "%");
    tl.to(PB.bars.concat(BC, BR), { grow: 0, duration: 0.35, ease: "power2.in" }, t3 - 0.35);
    CRED1(c0 + 0.4, t3, "BPS, rice production by month, tonnes of unhusked grain · crop year: BPS's months added up");
    // harvest.3: 2020 against 2019, faster
    const m3 = scene(t3, t4, "cut");
    tl.to(U, { tx: 0.9, dist: 20, az: -16, shiftX: 0.2, duration: 1.0, ease: "sine.inOut" }, t3);
    setYear("2019", t3 + 0.1, 0, 12, "rkSteel", 0.7);
    void m3;
    lab("<small>Rice harvested each month</small>2020 (amber) against 2019", (xs(0) + xs(11)) / 2, 0, 1.5, t3 + 0.2, t4, "lab34 soft", { w: 620, dy: 44 });
    setYear("2020", word("harvest.3", "January", -0.1), 0, 4, "rkAmber", 0.7);
    setYear("2020", word("harvest.3", "year", -0.4), 4, 12, "rkAmber", 0.7);
    const top19 = Math.max(...H["2019"]) * K, tF3 = word("harvest.3", "fell", -0.2), tY3 = word("harvest.3", "year", -0.2);
    const j3 = lab("<small>January to April 2020</small><b>0%</b><em>against 2019</em>", (xs(0) + xs(3)) / 2, top19, 0, tF3, tY3 + 0.1, "val", { w: 320, dy: -150 });
    roll(j3.querySelector("b"), Math.abs(F("f20_janapr")) * 100, tF3 + 0.1, 0.9, (v) => "−" + v.toFixed(1) + "%");
    lab("<small>The whole year 2020</small>" + sgn(F("f20_year") * 100, 2) + "%<em>flat</em>", (xs(4) + xs(11)) / 2, top19, 0, tY3, t4, "val cy", { w: 320, dy: -150 });
    CRED1(t3 + 0.2, t4, "BPS, rice production by month, tonnes of dry unhusked grain");
    // harvest.4: where the rice went. In most years March is the biggest month (2023's months); in 2024 April overtook it. The study's
    // own check, in weeks: the main harvest about a week later, against the two weeks it required. Over the crop year, the January to
    // April fall as an empty column, filling to the fifth that was made up
    const m4 = scene(t4, t5, "cut");
    const tMr = word("harvest.4", "March", -0.2), tAp = word("harvest.4", "April", -0.2), tCk = word("harvest.4", "check", -0.3);
    const tTw = word("harvest.4", "two", -0.2), tCy = word("harvest.4", "crop", -0.4), tFi = word("harvest.4", "fifth", -0.2);
    setYear("2023", t4 + 0.1, 0, 12, "rkSteel", 0.6);
    setYear("2024", tAp, 0, 12, "rkAmber", 0.9);
    kinPart(m4, "harvest.4", 0, 11, { x: LX, y: 190, w: 760, size: 64, em: ["later."], out: tMr - 0.2 });
    const hM = Math.max(H["2023"][2], H["2024"][2]) * K, hA = Math.max(H["2023"][3], H["2024"][3]) * K;
    lab("March", xs(2), hM, 0, tMr, tCy, "lab34 soft side-r", { w: 160, dx: -176, dy: -60 });
    lab("April<em>" + F("apr_mar_2024").toFixed(2) + " times March, 2024</em>", xs(3), hA, 0, tAp + 0.6, tCy, "lab34 hot side", { w: 300, dx: 16, dy: -70 });
    // the study's own check: how much later the main harvest came, in weeks, against what it required
    const g4 = layer(tCk - 0.1, t5 + 0.1), KW = 170, wy = 330;
    say(g4, LX, wy - 34, "The study's check: how much later the main harvest came", "rib-lab", "start", tCk);
    hb(g4, LX, wy, F("g2_shift_weeks") * KW, 34, "gas", tCk + 0.3, 0.8);
    say(g4, LX + F("g2_shift_weeks") * KW + 26, wy + 26, "about " + Math.round(F("g2_shift_weeks")) + " week", "rib-hot", "start", tCk + 0.9);
    const gh = block(g4, LX, wy + 62, F("g2_weeks_needed") * KW, 34, "ghost"); on(gh, tTw, null, { in: 0.4 });
    say(g4, LX + F("g2_weeks_needed") * KW + 26, wy + 88, Math.round(F("g2_weeks_needed")) + " weeks: what it required", "rib-soft", "start", tTw + 0.1);
    // over the crop year: the January to April fall, and the part of it made up
    tl.to(U, { tx: 2.2, dist: 22.5, az: -4, duration: 1.4, ease: "sine.inOut" }, tCy - 0.8);
    const FG = addU({ kind: "column", x: AX, z: 0, w: 1.1, d: 1.1, h: F("loss_janapr_2024_mt") * K, grow: 0, on: 1, color: 0xffb27a }, tCy - 0.5, t5 + 0.1);
    const FB = addU({ kind: "bars", bars: [{ x: AX, z: 0, w: 0.86, d: 0.86, h: F("loss_janapr_2024_mt") * F("cy24_made_up") * K, style: "rkAmber", grow: 0 }] }, tCy - 0.5, t5 + 0.1);
    tl.to(FG, { grow: 1, duration: 0.7, ease: "power2.out" }, tCy - 0.4); tl.to(FB.bars[0], { grow: 1, duration: 1.2, ease: "power1.inOut" }, tFi);
    lab("<small>January to April's fall, 2024</small>about " + F("loss_janapr_2024_mt").toFixed(1) + " million tonnes<em>filled: about " + Math.round(F("cy24_made_up") * 100) + "% made up over the crop year</em>", AX, F("loss_janapr_2024_mt") * K, 0, tCy, t5, "lab34", { w: 300, dx: -250, dy: -250 });
    CRED1(t4 + 0.2, t5, "BPS, rice production by month · the study's check of the 2023/24 harvest · crop year: BPS's months added up");
    // harvest.5: 1997/98, the only El Niño higher than this one on the official index: the fall in rice as a hundred blocks, ninety lit
    const tUn = word("harvest.5", "planted", -0.2), tOv = word("harvest.5", "Over", -0.2);
    shot(t5, t6 + 0.1, { tx: 0, ty: 0.9, tz: 0, dist: 19, az: -30, el: 36, shiftX: 0.22, shiftY: -0.02 }, { fin: 0.5, fout: 0.4 });
    move(t5, t6 - t5, { az: -12, el: 32, dist: 18 });
    const WF = addU({ kind: "waffle", n: 100, cols: 10, size: 0.5, gap: 0.1, x: 0, z: 0, show: 0, style: "rkSteel", paint: [{ from: 0, to: 90, k: 0, style: "rkAmber", lift: 0.12 }] }, t5, t6 + 0.1);
    tl.to(WF, { show: 100, duration: 1.4, ease: "none" }, t5 + 0.4);
    tl.to(WF.paint[0], { k: 1, duration: 1.4, ease: "none" }, tOv);
    const m5 = scene(t5, t6, "cut");
    kinPart(m5, "harvest.5", 0, 5, { x: LX, y: 190, w: 700, size: 64, em: ["less."], out: tUn });
    const c5 = lab("<small>1997/98: the fall in rice, as 100 blocks</small><b>over 0%</b><em>expected from less land planted with rice (lit)</em>", 0, 0.6, -3.2, tUn, t6, "val hot", { w: 460, dy: -160 });
    roll(c5.querySelector("b"), F("fao_share"), tOv, 1.4, (v) => "over " + Math.round(v) + "%");
    CRED1(t5 + 0.2, t6, "FAO and WFP, crop and food supply assessment for Indonesia, " + longDate(F("fao_date")));
    // harvest.6: September 2026 against September 2025, as BPS released it on 2 November 2026
    const tSp = word("harvest.6", "September", -0.2), t18 = word("harvest.6", "below", -0.4);
    shot(t6, t7 + 0.1, { tx: 0.2, ty: 2.0, tz: 0, dist: 15.5, az: -22, el: 12, shiftX: 0.1, shiftY: -0.04 }, { fin: 0.5, fout: 0.4 });
    move(t6, t7 - t6, { az: -6, dist: 14.8 });
    const SB = addU({ kind: "bars", bars: [{ x: -1.35, z: 0, w: 1.4, d: 1.4, h: F("sep25_mt") * 0.5, style: "rkSteel", grow: 0 }, { x: 1.45, z: 0, w: 1.4, d: 1.4, h: F("sep26_mt") * 0.5, style: "rkAmber", grow: 0 }] }, t6, t7 + 0.1);
    tl.to(SB.bars[0], { grow: 1, duration: 0.8, ease: "power3.out" }, t6 + 0.4); tl.to(SB.bars[1], { grow: 1, duration: 0.9, ease: "power3.out" }, tSp);
    lab("<small>September 2025</small>" + F("sep25_mt").toFixed(2) + " million tonnes<em>the biggest September since " + F("sep25_biggest_since") + "</em>", -1.35, F("sep25_mt") * 0.5, 0, t6 + 0.8, t7, "lab34", { w: 320, dy: -150 });
    const c6 = lab("<small>September 2026</small><b>" + F("sep26_mt").toFixed(2) + " million tonnes</b><em>&nbsp;</em>", 1.45, F("sep26_mt") * 0.5, 0, tSp + 0.6, t7, "lab34 hot", { w: 300, dy: -130 });
    roll(c6.querySelector("em"), F("sep26_fall"), t18 + 0.1, 0.9, (v) => "−" + Math.round(v) + "% on September 2025");
    // an average September, 2018 to 2025, as a dashed line across both
    const tAv = Math.min(t18 + 1.6, t7 - 2.2);
    dashLine(-2.5, 2.6, F("sep_avg_1825_mt") * 0.5, 0.85, tAv, t7 + 0.1);
    lab("<small>An average September</small>" + F("sep_avg_1825_mt").toFixed(2) + "<em>2018 to 2025</em>", 2.65, F("sep_avg_1825_mt") * 0.5, 0.85, tAv + 0.2, t7, "lab34 soft side", { w: 220, dx: 12, dy: -40 });
    const m6 = scene(t6, t7, "cut");
    note(m6, "About an average September: " + Math.abs(F("sep26_vs_avg")).toFixed(1) + "% below the 2018–2025 average.", LX, 200, 460, tAv + 0.3, t7);
    CRED1(t6 + 0.2, t7, "BPS, Berita Resmi Statistik of " + longDate(F("sep26_release")) + ": rice production, million tonnes of dry unhusked grain · an average September: BPS's monthly table, 2018 to 2025");
    // harvest.7: no forecast (the study's lost to a three-year average); a scenario instead: January to April 2027 if it fell as 2024's
    // did, or as 2020's, against January to April 2026
    const tSc = word("harvest.7", "scenario", -0.3), t20 = word("harvest.7", "against", -0.2), SK = 0.13;
    shot(t7, t9 + 0.1, { tx: 0.2, ty: 2.2, tz: 0, dist: 17.5, az: -20, el: 12, shiftX: 0.22, shiftY: -0.03 }, { fin: 0.5, fout: 0.5 });
    move(t7, t8 - t7, { az: -6, dist: 15.8 });
    const SC = addU({ kind: "bars", bars: [{ x: -2.4, z: 0, w: 1.4, d: 1.4, h: F("scen_from") / 1e6 * SK, style: "rkSteel", grow: 0 },
      { x: 0, z: 0, w: 1.4, d: 1.4, h: F("scen_like24") / 1e6 * SK, style: "rkAmber", grow: 0 }, { x: 2.4, z: 0, w: 1.4, d: 1.4, h: F("scen_like20") / 1e6 * SK, style: "rkAmber", grow: 0 }] }, t7, t9 + 0.1);
    tl.to(SC.bars[0], { grow: 1, duration: 0.9, ease: "power3.out" }, t7 + 0.5);
    tl.to(SC.bars[1], { grow: 1, duration: 0.9, ease: "power3.out" }, tSc + 0.6);
    tl.to(SC.bars[2], { grow: 1, duration: 0.9, ease: "power3.out" }, tSc + 1.0);
    lab("<small>January to April 2026</small>" + (F("scen_from") / 1e6).toFixed(1) + "<em>million tonnes</em>", -2.4, F("scen_from") / 1e6 * SK, 0, t7 + 1.0, t8, "lab34", { w: 290, dy: -150 });
    lab("<small>2027, if it falls as 2024 did</small>" + (F("scen_like24") / 1e6).toFixed(1) + "<em>million tonnes</em>", 0, F("scen_like24") / 1e6 * SK, 0, tSc + 1.0, t8, "lab34 hot", { w: 290, dy: -150 });
    lab("<small>As 2020 did</small>" + (F("scen_like20") / 1e6).toFixed(1) + "<em>million tonnes</em>", 2.4, F("scen_like20") / 1e6 * SK, 0, tSc + 1.4, t8, "lab34 hot", { w: 250, dy: -150 });
    const m7 = scene(t7, t8, "cut");
    note(m7, "<em>Arithmetic, not a forecast:</em> January to April 2026, cut as in 2024 or in 2020.", LX, 200, 460, tSc + 1.2, t8);
    CRED1(t7 + 0.2, t8, "BPS, rice production by month · the study's arithmetic (scenarios, not forecasts), million tonnes of dry unhusked grain");
    // harvest.8: the two tests set before the season (E-1b as amended on 8 November 2026). First April against March in 2027, as two
    // empty columns still to be measured; then January to April 2027 against 2025's (steel, BPS) with the gap marked (coral), and
    // May to December 2027 against 2025's bringing back at least half of it (amber). 2027's columns are outlines: nothing measured, the
    // gap's size drawn only to show the rule. Then the two due dates on a ribbon to February 2028
    const tWi = word("harvest.8", "Will", -0.2), tIf = word("harvest.8", "if", -0.2), tLe = word("harvest.8", "less", -0.2);
    const tMa = word("harvest.8", "May", -0.2), tHa = word("harvest.8", "half", -0.2), tAn = word("harvest.8", "answers", -0.3);
    move(t8, tWi + 0.4 - t8, { tx: -0.4, ty: 2.0, dist: 19, az: -4, el: 12, shiftX: 0.08, shiftY: -0.05 });
    tl.to(SC.bars, { grow: 0, duration: 0.6, ease: "power2.in" }, t8);
    const OLC = 0xdce6f0, ol = (x, y, h, t0, t1, color) => { const o = addU({ kind: "outline", x, y, z: 0, w: 1.4, h, d: 1.4, on: 0, color: color || OLC }, t0, t1);
      tl.to(o, { on: 1, duration: 0.5 }, t0); tl.to(o, { on: 0, duration: 0.4 }, t1 - 0.45); return o; };
    // test 1: April against March, 2027
    ol(-1.5, 0, 2.6, tWi, tIf + 0.2); ol(0.7, 0, 2.6, tWi + 0.15, tIf + 0.2);
    lab("<small>March " + year("e1a_needs") + "</small>to be measured", -1.5, 2.6, 0, tWi + 0.2, tIf, "lab34 soft small", { w: 200, dy: -110 });
    lab("<small>April " + year("e1a_needs") + "</small>to be measured", 0.7, 2.6, 0, tWi + 0.35, tIf, "lab34 soft small", { w: 200, dy: -110 });
    // test 2: the reference year's two windows, and 2027's
    const SK2 = 0.11, jaH = F("ref25_janapr_t") / 1e6 * SK2, mdH = F("ref25_maydec_t") / 1e6 * SK2, gp = 0.55, XJ = [-4.6, -2.2], XM = [1.4, 3.8];
    const R25 = addU({ kind: "bars", bars: [{ x: XJ[0], z: 0, w: 1.4, d: 1.4, h: jaH, style: "rkSteel", grow: 0 }, { x: XM[0], z: 0, w: 1.4, d: 1.4, h: mdH, style: "rkSteel", grow: 0 }] }, tIf, t9 + 0.1);
    tl.to(R25.bars[0], { grow: 1, duration: 0.8, ease: "power3.out" }, tIf + 0.2); tl.to(R25.bars[1], { grow: 1, duration: 0.8, ease: "power3.out" }, tMa);
    tl.to(R25.bars, { grow: 0, duration: 0.45, ease: "power2.in" }, tAn - 0.1);
    ol(XJ[1], 0, jaH - gp, tIf + 0.5, tAn + 0.4); ol(XJ[1], jaH - gp, gp, tLe, tAn + 0.4, 0xf26d5b);
    ol(XM[1], 0, mdH, tMa + 0.3, tAn + 0.4);
    const HB = addU({ kind: "bars", y: mdH, bars: [{ x: XM[1], z: 0, w: 1.4, d: 1.4, h: gp * F("e1b_pass_share"), style: "rkAmber", grow: 0 }] }, tHa - 0.2, t9 + 0.1);
    tl.to(HB.bars[0], { grow: 1, duration: 0.7, ease: "power2.out" }, tHa); tl.to(HB.bars[0], { grow: 0, duration: 0.4, ease: "power2.in" }, tAn - 0.1);
    lab("<small>January to April " + year("e1b_ref_year") + "</small>" + (F("ref25_janapr_t") / 1e6).toFixed(1) + "<em>million tonnes</em>", XJ[0], jaH, 0, tIf + 0.4, tAn, "lab34", { w: 220, dy: -150 });
    const lj = lab("<small>January to April " + year("e1b_needs") + "</small>to be measured<em>&nbsp;</em>", XJ[1], jaH, 0, tIf + 0.7, tAn, "lab34 soft small", { w: 220, dy: -150 });
    tl.set(lj.querySelector("em"), { textContent: "if less: the gap, in red" }, tLe + 0.2);
    lab("<small>May to December " + year("e1b_ref_year") + "</small>" + (F("ref25_maydec_t") / 1e6).toFixed(1) + "<em>million tonnes</em>", XM[0], mdH, 0, tMa + 0.2, tAn, "lab34", { w: 220, dy: -150 });
    const lm = lab("<small>May to December " + year("e1b_needs") + "</small>to be measured<em>&nbsp;</em>", XM[1], mdH + gp * F("e1b_pass_share"), 0, tMa + 0.5, tAn, "lab34 soft small", { w: 220, dy: -150 });
    tl.set(lm.querySelector("em"), { textContent: "at least half of the gap back, in amber" }, tHa + 0.3);
    // the two due dates, on a ribbon from January 2027 to March 2028
    const RIB = { x0: LX, x1: RX, y: 660 };                            // (higher than the other ribbons: the studio is empty under it)
    const g8 = layer(tAn - 0.1, t9), Y0 = Date.UTC(2027, 0, 1), Y1 = Date.UTC(2028, 3, 1), X = (y, mo) => RIB.x0 + ((Date.UTC(y, mo - 1, 1) - Y0) / (Y1 - Y0)) * (RIB.x1 - RIB.x0);
    svgEl("rect", { x: 0, y: 560, width: 1920, height: 520, fill: "url(#pp-low)" }, g8);
    svgEl("line", { x1: RIB.x0, x2: RIB.x1, y1: RIB.y, y2: RIB.y, class: "rib-track" }, g8);
    for (let k = 0; k < 15; k++) { const y = k < 12 ? 2027 : 2028, mo = (k % 12) + 1, xx = X(y, mo); svgEl("line", { x1: xx, x2: xx, y1: RIB.y - 7, y2: RIB.y + 7, class: "rib-tick" }, g8);
      if (mo % 2 === 1) T(g8, xx + 8, RIB.y + 30, MON[mo - 1].slice(0, 3) + (mo === 1 ? " " + y : ""), "rib-mo"); }
    const pin = (ym, txt, t) => { const [y, mo] = ym.split("-").map(Number), xx = (X(y, mo) + X(mo === 12 ? y + 1 : y, mo === 12 ? 1 : mo + 1)) / 2, p = svgEl("g", {}, g8);
      svgEl("line", { x1: xx, x2: xx, y1: RIB.y, y2: RIB.y - 108, class: "mark" }, p); svgEl("circle", { cx: xx, cy: RIB.y, r: 8, class: "rib-dot" }, p);
      const a = xx > 1400 ? "end" : "start", dx = xx > 1400 ? -12 : 12; T(p, xx + dx, RIB.y - 112, monthYear(ym), "rib-hot", a); T(p, xx + dx, RIB.y - 84, txt, "rib-soft", a); tl.fromTo(p, { autoAlpha: 0, y: -20 }, { autoAlpha: 1, y: 0, duration: 0.4, ease: "back.out(1.6)" }, t); };
    pin(F("e1a_when"), "Will April " + year("e1a_needs") + " beat March?", word("harvest.8", "June", -0.3));
    pin(F("e1b_when"), "May to December: at least half of the gap back?", word("harvest.8", "February", -0.3));
    CRED1(t8 + 0.2, tAn, "The study's checks, set before the 2026/27 season (the second in tonnes since " + longDate(F("e1b_amended")) + ") · " + year("e1b_ref_year") + ": BPS, production by month · the gap drawn to show the rule, not measured");
    CRED1(tAn, t9, "The study's checks, scored on BPS's first releases with April " + year("e1a_needs") + " and with December " + year("e1b_needs") + " measured");
    // In short: the twelve months of 2024 again
    shot(t9, tE, { tx: 0.9, ty: 2.0, tz: 0, dist: 20.5, az: 14, el: 13, shiftX: 0.24, shiftY: 0.02 }, { fin: 0.5, fout: 0.45 });
    move(t9, tE - t9, { az: 2, dist: 19.5 });
    const MS = addU({ kind: "bars", bars: H["2024"].map((v, i) => ({ x: xs(i), z: 0, w: 0.72, d: 0.72, h: v * K, style: "rkAmber", grow: 0 })) }, t9, tE);
    MS.bars.forEach((b, i) => tl.to(b, { grow: 1, duration: 0.7, ease: "power3.out" }, t9 + 0.2 + i * 0.05));
    inShort("harvest.9", { em: ["later,", "less,"], w: 820 });
    CRED1(t9 + 0.2, tE - 0.1, "BPS, rice production by month, 2024, tonnes of dry unhusked grain");
  }

  // ═════════════ 5 · when will the rain come? (Indonesia in relief: BMKG's zones as a hundred blocks; Java's regencies on a ribbon) ═════════════
  {
    const c0 = START("rains") + 0.3, t2 = at("rains.2", -0.3), t3 = at("rains.3", -0.3), t4 = at("rains.4", -0.3);
    const tZo = word("rains.2", "zone,", -0.2), tLt = word("rains.2", "late", -0.2), tMo = word("rains.3", "most", -0.2), tBy = word("rains.3", "By", -0.2), tJv = word("rains.3", "Java,", -0.2);
    const zl = Math.round((100 * F("bmkg_late")) / F("bmkg_zones")), zb = Math.round((100 * F("bmkg_begun")) / F("bmkg_zones"));
    const ZV = { camLon: 110.2, camLat: -12.6, camAlt: 4.6, tgtLon: 110.2, tgtLat: -4.6, tgtAlt: 0, fov: 34, shiftX: 0.16, shiftY: 0.02 };
    reliefOn(c0, Object.assign({}, INDO, { borders: 0.25 }), { fin: 0.9 });
    tl.to(RL, { camLon: INDO.camLon - 2, camAlt: INDO.camAlt - 1.5, duration: t2 - c0, ease: "sine.inOut" }, c0);
    tl.to(RL, Object.assign({}, ZV, { duration: 2.6, ease: "sine.inOut" }), tZo - 0.4);
    tl.to(RL, { camLon: ZV.camLon + 0.8, camAlt: ZV.camAlt - 0.3, duration: tJv - tZo - 2.4, ease: "sine.inOut" }, tZo + 2.2);
    waffle(0, 100, tZo + 0.4, 0.01);
    waffle(1, zl, tLt + 0.1, 0.016);
    place("<small>BMKG, " + longDate(F("bmkg_late_date")) + "</small>rains expected late in " + nf(F("bmkg_late")) + " of " + nf(F("bmkg_zones")) + " zones", RCOL[100 + 9].lon + 0.25, RCOL[100 + 9].lat, tLt + 0.8, tBy, { w: 320, alt: WZ + 0.05 });
    place("one block: 1% of the zones", RCOL[0].lon, RCOL[0].lat, tZo + 1.0, tBy, { w: 300, alt: WZ + 0.05, dx: -350, cls: "rt" });
    // 2 October: most of the country in November or December; by 31 October only 59 zones had begun
    place("<small>BMKG, " + longDate(F("bmkg_when_date")) + "</small>most zones expected in November (" + F("bmkg_nov") + ") or December (" + F("bmkg_dec") + ")", RCOL[100 + 9].lon + 0.25, RCOL[100 + 9].lat, tMo, tBy, { w: 340, alt: WZ + 0.05, dy: -120 });
    waffleOff(1, tBy - 0.2);
    waffle(2, zb, tBy + 0.5, 0.06);
    place("<small>BMKG, " + longDate(F("bmkg_begun_date")) + "</small>" + F("bmkg_begun") + " of " + nf(F("bmkg_zones")) + " zones in the rainy season", RCOL[200 + 7].lon + 0.25, RCOL[200].lat, tBy + 1.0, tJv - 0.4, { w: 320, alt: WZ + 0.05, cls: "cyspot" });
    // on Java, only a small part of Bogor
    tl.to(RL, { camLon: 106.9, camLat: -11.2, camAlt: 2.9, tgtLon: 106.8, tgtLat: -6.6, shiftX: 0.16, shiftY: 0.0, duration: 2.0, ease: "sine.inOut" }, tJv - 0.6);
    tl.set(RL, { hot: ["3201", "-"], hotK: 0, hotLift: 0 }, tJv - 0.6);
    tl.to(RL, { hotK: 1, hotLift: 0.05, duration: 0.6 }, tJv + 0.4);
    place("<small>On Java</small>only a small part of Bogor (BMKG)", REG["3201"].lon, REG["3201"].lat, tJv + 0.6, t4, { w: 300, cls: "cyspot" });
    const m = scene(c0, t4, "cut");
    kinPart(m, "rains.1", 0, 99, { x: LX, y: 190, w: 760, size: 70, em: ["your", "regency?"], out: t2 + 0.6 });
    note(m, "A season zone: <em>" + F("bmkg_zom_term") + "</em> in BMKG's words.", LX, 200, 460, tZo, tLt + 2.4);
    CRED1(c0 + 0.4, tBy - 0.2, "BMKG, season outlooks of " + longDate(F("bmkg_late_date")) + " and " + longDate(F("bmkg_when_date")) + ", in BMKG's words · " + CREDREL);
    CRED1(tBy - 0.2, t4, "BMKG, Analisis Dinamika Atmosfer Dasarian III Oktober 2026 (" + longDate("2026-11-03") + "), in BMKG's words · " + CREDREL);
    waffleOff(0, tJv - 0.6); waffleOff(2, tJv - 0.6);
    tl.to(RL, { hotK: 0, duration: 0.5 }, t4 - 0.4);
  }
  // the study's outlook on a ribbon from September 2026 to April 2027: each regency lights cyan on its usual date, amber on the outlook's;
  // the typical regency's two dates with the outlook's 80% range under them; five of the biggest rice regencies pinned with theirs;
  // the latest season since 1981 and the date the outlook is checked, on the same ribbon
  {
    const t4 = at("rains.4", -0.3), t5 = at("rains.5", -0.3), t6 = at("rains.6", -0.3), tE = END("rains") + 0.1;
    const tOu = word("rains.4", "outlook", -0.2), tTy = word("rains.4", "typical", -0.3), tUs = word("rains.4", "usually", -0.2), tCo = word("rains.4", "come", -0.2);
    const tPa = word("rains.5", "past", -0.2), tTe = word("rains.5", "test,", -0.3), tCk = word("rains.5", "checked", -0.2);
    tl.to(RL, Object.assign({}, JAVA, { shiftY: -0.04, duration: 2.2, ease: "sine.inOut" }), t4);
    tl.to(RL, { camLon: JAVA.camLon + 1.2, tgtLon: JAVA.tgtLon + 1.0, duration: t6 - t4 - 2.2, ease: "sine.inOut" }, t4 + 2.2);
    const d0 = Date.UTC(2026, 8, 1), d1 = Date.UTC(2027, 4, 1), X = (ms) => RIB.x0 + ((ms - d0) / (d1 - d0)) * (RIB.x1 - RIB.x0);
    const ms = (iso) => { const [y, mo, d] = iso.split("-").map(Number); return Date.UTC(y, mo - 1, d); };
    const tA = tOu + 0.4, tB = tCo + 0.4, tOf = (iso) => tA + ((ms(iso) - d0) / (d1 - d0)) * (tB - tA);
    tl.set(RL, { litOrder: D.java.order_normal, litN: 0, litK: 0 }, t4);
    tl.to(RL, { litK: 0.85, duration: 0.4 }, tA);
    D.java.order_normal.forEach((c, k) => tl.set(RL, { litN: k + 1 }, tOf(REG[c].normal)));
    D.java.order_central.forEach((c) => { HJ.fill[c] = lin(255, 150, 60, 0.7); });
    tl.set(HJ, { order: D.java.order_central, n: 0, k: 0, key: "hj-out" }, t4);
    tl.set(RL, { heat: HJ }, t4);
    tl.to(HJ, { k: 1, duration: 0.4 }, tA);
    D.java.order_central.forEach((c, k) => tl.set(HJ, { n: k + 1 }, tOf(REG[c].central)));
    tl.to(RL, { litK: 0.25, duration: 0.8 }, tB);
    const g = layer(t4 + 0.1, tE), cur = svgEl("g", {}, g), CT = T(cur, 0, -22, "", "rib-curt", "middle");
    svgEl("rect", { x: 0, y: 600, width: 1920, height: 480, fill: "url(#pp-low)" }, g);
    svgEl("line", { x1: RIB.x0, x2: RIB.x1, y1: RIB.y, y2: RIB.y, class: "rib-track" }, g);
    for (let k = 0; k < 8; k++) { const y = k < 4 ? 2026 : 2027, mo = ((8 + k) % 12) + 1, xx = X(Date.UTC(y, mo - 1, 1));
      svgEl("line", { x1: xx, x2: xx, y1: RIB.y - 7, y2: RIB.y + 7, class: "rib-tick" }, g); T(g, xx + 8, RIB.y + 30, MON[mo - 1].slice(0, 3) + (mo === 1 ? " 2027" : mo === 9 ? " 2026" : ""), "rib-mo"); }
    svgEl("circle", { cx: 0, cy: 0, r: 8, class: "rib-dot" }, cur); g.appendChild(cur);
    tl.fromTo(cur, { x: RIB.x0, y: RIB.y }, { x: RIB.x1, y: RIB.y, duration: tB - tA, ease: "none", immediateRender: false }, tA);
    for (let k = 0; k <= 32; k++) { const tt = tA + (k / 32) * (tB - tA), dd = new Date(d0 + (k / 32) * (d1 - d0)); tl.set(CT, { textContent: dd.getUTCDate() + " " + MON[dd.getUTCMonth()].slice(0, 3) + " " + dd.getUTCFullYear() }, tt); }
    on(cur, tA - 0.1, tB + 0.6, { in: 0.2 });
    // how far the rain record runs (a short mark on the ribbon, its words to its left, clear of the dates)
    const xr = X(ms(F("rain_through")));
    const rr = svgEl("g", {}, g); svgEl("line", { x1: xr, x2: xr, y1: RIB.y + 12, y2: RIB.y - 34, class: "mark" }, rr); T(rr, xr - 10, RIB.y - 36, "rain measured up to " + longDate(F("rain_through")), "rib-soft", "end");
    on(rr, tOf(F("rain_through")), t6, { in: 0.3 });
    // the typical regency's two dates, the delay between them, and the outlook's 80% range on the track
    const xa = X(ms(F("typ_normal"))), xb = X(ms(F("typ_expected"))), xl = X(ms(F("typ_lo"))), xh = X(ms(F("typ_hi")));
    // the delay rolls on its arrow as it is said; the two dates come with "usually"
    const tAb = word("rains.4", "about", -0.2), t52 = word("rains.4", "52", -0.3), tSv = word("rains.4", "seven", -0.1);
    const tw = svgEl("g", {}, g);
    svgEl("rect", { x: xa - 4, y: RIB.y - 10, width: 8, height: 20, rx: 3, class: "rib-block" }, tw); svgEl("rect", { x: xb - 4, y: RIB.y - 10, width: 8, height: 20, rx: 3, class: "rib-block hot" }, tw);
    svgEl("path", { d: "M" + (xa + 8) + " " + (RIB.y - 40) + "H" + (xb - 8) + "M" + (xb - 20) + " " + (RIB.y - 49) + "L" + (xb - 8) + " " + (RIB.y - 40) + "L" + (xb - 20) + " " + (RIB.y - 31), class: "rib-arrow" }, tw);
    const dl = T(tw, (xa + xb) / 2, RIB.y - 56, "about 0 days", "rib-hot", "middle");
    roll(dl, F("outlook_later"), t52, 1.0, (v) => "about " + Math.round(v) + " days");
    tl.set(dl, { textContent: "about " + Math.round(F("outlook_later")) + " days: " + F("outlook_weeks") + " weeks" }, tSv);
    on(tw, tAb, t6, { in: 0.35, y: -8 });
    const dt = svgEl("g", {}, g);
    T(dt, xa - 8, RIB.y - 92, "usually about " + dayMonth(F("typ_normal")), "rib-lab cy", "end"); T(dt, xb + 8, RIB.y - 92, "the outlook: about " + dayMonth(F("typ_expected")), "rib-lab", "start");
    on(dt, tUs, t6, { in: 0.35, y: -8 });
    const mid = svgEl("g", {}, g); T(mid, (xa + xb) / 2, RIB.y - 126, "the middle of the " + F("outlook_regencies") + " regencies: half later, half sooner", "rib-soft", "middle");
    on(mid, tTy + 0.3, t5 + 0.2, { in: 0.35 });
    const rg = svgEl("g", {}, g);
    svgEl("rect", { x: xl, y: RIB.y - 13, width: xh - xl, height: 26, rx: 8, class: "rib-range" }, rg);
    T(rg, xh + 12, RIB.y - 52, "the outlook's 80% range, if its line holds:", "rib-soft", "start");
    T(rg, xh + 12, RIB.y - 20, "about " + F("typ_lo_days") + " to " + F("typ_hi_days") + " days late", "rib-hot", "start");
    on(rg, tCk - 0.2, t6, { in: 0.4 });
    // the latest season since 1981, on the same ribbon: the outlook lies past it
    const xL = X(ms(F("typ_normal")) + Math.round(F("latest_median_days")) * 864e5), lt = svgEl("g", {}, g);
    svgEl("rect", { x: xL - 4, y: RIB.y - 10, width: 8, height: 20, rx: 3, class: "rib-block ghost" }, lt);
    T(lt, xL, RIB.y - 126, "the latest since " + F("first_season") + ": " + F("latest_median_season") + "/" + String(F("latest_median_season") + 1).slice(2) + ", about " + Math.round(F("latest_median_days")) + " days", "rib-soft", "middle");
    on(lt, t5 + 0.3, t6, { in: 0.35 });
    // when it is checked
    const xc = X(ms(F("g10_by"))), ck = svgEl("g", {}, g);
    svgEl("line", { x1: xc, x2: xc, y1: RIB.y + 12, y2: RIB.y - 122, class: "mark" }, ck); T(ck, xc - 10, RIB.y - 126, "checked against the real rains by " + longDate(F("g10_by")), "rib-soft", "end");
    on(ck, tCk, t6, { in: 0.35 });
    // five of Java's biggest rice regencies, each pinned as the cursor reaches its outlook date: usually, then the outlook
    const PIN = [["3215", "rt"], ["3212", ""], ["3301", ""], ["3321", ""], ["3524", ""]];
    const shortD = (iso) => dayMonth(iso).replace(/ (\w{3})\w*$/, " $1");
    PIN.forEach(([c, cls]) => { const r = REG[c];
      place("<small>" + r.n + "</small>usually " + shortD(r.normal) + "<em>outlook " + shortD(r.central) + "</em>", r.lon, r.lat, Math.min(tOf(r.central), t5 - 0.4), t6, { w: 210, cls: cls + " pin", dx: cls ? -228 : 18 }); });
    const m = scene(t4, t6, "cut");
    note(m, "openstudy.id's outlook, <em>a research test</em>, issued " + longDate(F("outlook_issued")) + ". BMKG's is the official forecast.", LX, 170, 460, t4 + 0.3, t5);
    note(m, "Built on September estimates that came in lower: NOAA's official index for July to September, estimated " + sgn(F("out_est_roni"), 2) + " °C, measured " + sgn(F("roni_2026"), 2) + " °C.", LX, 170, 460, tPa, t6);
    CRED1(t4 + 0.2, t6, "The study's outlook of " + longDate(F("outlook_issued")) + ", from CHIRPS rain and NOAA's indices (estimated to " + longDate(F("out_est_through")) + ") · regency outlines: HDX COD-AB (BPS) · " + CREDREL);
    // In short, over the map with the outlook's dates glowing
    tl.to(RL, { camLon: JAVA.camLon - 1.4, tgtLon: JAVA.tgtLon - 1.0, camAlt: JAVA.camAlt + 0.5, duration: tE - t6, ease: "sine.inOut" }, t6);
    inShort("rains.6", { em: ["late", "seven", "test,"], w: 820 });
    CRED1(t6 + 0.2, tE - 0.1, "BMKG · the study's outlook (a research test) · " + CREDREL);
    reliefOff(tE + 0.2);
    tl.set(HJ, { k: 0, n: 0 }, tE + 0.25); tl.set(RL, { litK: 0, litN: 0 }, tE + 0.25);
    void tTe;
  }

  // ═════════════ 6 · will rice cost more? (over West Java's rice belt at dusk: the mill's prices as blocks; world and wholesale rice
  // as two lines on one scale from zero; no retail prices) ═════════════
  {
    const c0 = START("prices") + 0.3, t2 = at("prices.2", -0.3), t3 = at("prices.3", -0.3), t4 = at("prices.4", -0.3), t5 = at("prices.5", -0.3), tE = END("prices") + 0.1;
    const P = D.prices, m0 = P.mill_prev, m1 = F("mill_date"), A = P.mill[m0], B = P.mill[m1];
    // the world under the prices: West Java's rice plain at dusk, drifting east; dark fall-offs behind the words and the charts
    const BELT = { camLon: 107.2, camLat: -11.0, camAlt: 3.3, tgtLon: 107.4, tgtLat: -6.6, tgtAlt: 0, fov: 34, shiftX: -0.06, shiftY: 0.04 };
    reliefOn(c0 - 0.2, Object.assign({}, BELT, { night: 0.42, borders: 0.28 }), { fin: 0.9 });
    tl.to(RL, { camLon: BELT.camLon + 1.8, tgtLon: BELT.tgtLon + 1.6, camAlt: BELT.camAlt + 0.4, duration: tE - c0, ease: "sine.inOut" }, c0);
    reliefOff(tE + 0.2);
    panel(c0, tE, 980);
    svgEl("rect", { x: 620, y: 0, width: 1300, height: 1080, fill: "url(#pp-right)" }, layer(c0, tE, "cut"));
    // the mill: premium and medium, a year apart, as solid blocks on one scale; each rise pinned over its pair
    const g2 = layer(c0, t3 + 0.2), base = 760, KP = 0.032, bw = 150, gx = (i) => 1000 + i * 190;
    pan(g2, c0, t3 + 0.2, 1380, 600, 1.05, -30);
    const tPr = word("prices.2", "premium", -0.2), tMd = word("prices.2", "medium", -0.2), tBg = word("prices.2", "That", -0.2);
    [[A[0], "steel", 0], [B[0], "warm", 1], [A[1], "steel", 2.25], [B[1], "gas", 3.25]].forEach(([v, cls, i], k) => {
      const t = k === 0 ? t2 + 0.3 : k === 2 ? t2 + 0.5 : k < 2 ? tPr + 0.3 : tMd + 0.3; vb(g2, gx(i), base, bw, v * KP, cls, t, 0.8);
      say(g2, gx(i) + bw / 2, base - v * KP - 26, "Rp " + nf(v), "tick-s" + (k % 2 ? " hot" : ""), "middle", t + 0.5); });
    say(g2, gx(0.5) + bw / 2, base + 40, "Premium", "rib-lab", "middle", t2 + 0.4); say(g2, gx(2.75) + bw / 2, base + 40, "Medium", "rib-lab", "middle", t2 + 0.6);
    say(g2, gx(0) + bw / 2, base + 72, monthYear(m0), "tick-s", "middle", t2 + 0.4); say(g2, gx(1) + bw / 2, base + 72, monthYear(m1), "tick-s hot", "middle", tPr + 0.3);
    const pPr = say(g2, gx(0.5) + bw / 2, base - B[0] * KP - 72, "+0.0%", "big-v hot", "middle", tPr + 0.5);
    roll(pPr, F("mill_premium_yoy"), tPr + 0.6, 0.9, (v) => "+" + v.toFixed(1) + "%");
    const pMd = say(g2, gx(2.75) + bw / 2, base - B[1] * KP - 72, "+0.0%", "big-v hot", "middle", tMd + 0.5);
    roll(pMd, F("mill_medium_yoy"), tMd + 0.6, 0.8, (v) => "+" + v.toFixed(1) + "%");
    const m2 = scene(c0, t3, "cut");
    kinPart(m2, "prices.1", 0, 99, { x: LX, y: 190, w: 760, size: 70, em: ["cost", "more?"], out: t2 + 0.6 });
    note(m2, "<em>At the mill</em>, rupiah a kilogram: the price as rice leaves the mill, before wholesale and shops.", LX, 220, 440, t2 + 0.6, tBg);
    const cb = counter1(m2, "sm", "Rp 0", "more for a " + F("bag_kg") + "-kilogram bag of premium rice at the mill, than a year before", LX, 300); cb.style.maxWidth = "520px";
    on(cb, tBg, t3, { in: 0.3, y: 10 }); roll(cb.querySelector(".cnt-n"), Math.round(F("bag_rise_rp") / 100) * 100, tBg + 0.3, 1.1, (v) => "about Rp " + nf(Math.round(v / 100) * 100));
    CRED1(c0 + 0.4, t3, "BPS, Berita Resmi Statistik (" + longDate("2026-10-01") + "): rice prices at the mill · a bag's rise: the study's arithmetic · " + CREDREL);
    // abroad: world rice in rupiah and Indonesia's wholesale price, January 2021 to September 2026, on one scale from zero; blocks at
    // their ends stand on the same zero, so the share reads true
    const g3 = layer(t3, tE), M = P.months, n = M.length, X0 = 700, X1 = 1280, YB = 760, KY = 0.027, px = (i) => X0 + (i / (n - 1)) * (X1 - X0), py = (v) => YB - v * KY;
    pan(g3, t3, tE, 1100, 560, 1.04, -30);
    [5000, 10000, 15000].forEach((v) => { svgEl("line", { x1: X0, x2: X1, y1: py(v), y2: py(v), class: "grid" }, g3); T(g3, X0 - 12, py(v) + 7, "Rp " + nf(v), "tick-s", "end"); });
    svgEl("line", { x1: X0, x2: X1 + 180, y1: YB, y2: YB, class: "axis" }, g3); T(g3, X0 - 12, YB + 7, "Rp 0", "tick-s", "end");
    [2021, 2022, 2023, 2024, 2025, 2026].forEach((y) => { const i = M.findIndex((r) => r[0] === y + "-01"); if (i >= 0) T(g3, px(i), YB + 34, String(y), "tick-s", "middle"); });
    const LA = svgEl("path", { d: "M" + M.map((r, i) => px(i).toFixed(1) + " " + py(r[2]).toFixed(1)).join("L"), class: "line-b" }, g3);
    const LB = svgEl("path", { d: "M" + M.map((r, i) => px(i).toFixed(1) + " " + py(r[1]).toFixed(1)).join("L"), class: "line-a" }, g3);
    draw(LA, t3 + 0.3, 2.2, "power1.inOut"); draw(LB, t3 + 0.5, 2.2, "power1.inOut");
    const last = M[n - 1];
    // each line named at its right end
    say(g3, X1 - 6, py(last[2]) - 18, "wholesale rice, Indonesia", "rib-cy", "end", t3 + 2.4);
    say(g3, X1 - 6, Math.max(...M.slice(-30).map((r) => py(r[1]))) + 34, "world rice in rupiah, before shipping and duty", "rib-hot", "end", t3 + 2.6);
    // India's export ban and its lifting, each labelled on its own side of its line
    const iBan = M.findIndex((r) => r[0] === P.ban.slice(0, 7)), iLift = M.findIndex((r) => r[0] === P.lift.slice(0, 7));
    [[iBan, "India bans exports, " + longDate(P.ban), "end", -8], [iLift, "India lifts the ban, " + longDate(P.lift), "start", 8]].forEach(([i, txt, an, dx], k) => { const q = svgEl("g", {}, g3);
      svgEl("line", { x1: px(i), x2: px(i), y1: YB, y2: 288, class: "mark" }, q); T(q, px(i) + dx, 296, txt, "tick-s", an); on(q, t3 + 1.6 + k * 0.3, t5, { in: 0.3 }); });
    // the two prices now, as blocks from the same zero; the world one about 57% of the wholesale one
    const tGap = word("prices.3", "Yet", -0.2), xe = X1 + 170;
    vb(g3, X1 + 30, YB, 50, last[2] * KY, "cy", tGap, 0.8); vb(g3, X1 + 100, YB, 50, last[1] * KY, "warm", tGap + 0.3, 0.8);
    say(g3, X1 + 55, py(last[2]) - 22, "Rp " + nf(last[2]), "tick-s", "middle", tGap + 0.5);
    say(g3, xe, py(last[1]) - 6, "Rp " + nf(last[1]), "tick-s hot", "start", tGap + 0.8);
    const sh = say(g3, xe, py(last[1]) + 62, "about 0%", "big-v hot", "start", tGap + 0.5);
    roll(sh, F("world_share") * 100, tGap + 0.6, 0.9, (v) => "about " + Math.round(v) + "%");
    say(g3, xe, py(last[1]) + 98, "of the wholesale price", "tick-s", "start", tGap + 0.7);
    const m3 = scene(t3, t5, "cut");
    const cw = counter1(m3, "", "+0%", "world rice in dollars, " + monthYear(last[0]) + " against a year earlier", LX, 270); cw.style.maxWidth = "460px";
    on(cw, word("prices.3", "cost", -0.2), tGap, { in: 0.3, y: 10 }); roll(cw.querySelector(".cnt-n"), F("world_yoy") * 100, word("prices.3", "cost", -0.1), 0.9, (v) => "+" + Math.round(v) + "%");
    note(m3, "Even after its rise, world rice cost far less than rice in Indonesia, before shipping and duty.", LX, 270, 440, tGap + 1.2, t4);
    note(m3, "“Did not hold”: the split failed the study's checks, so none is shown.", LX, 270, 440, word("prices.4", "split", -0.3), t5);
    CRED1(t3 + 0.2, t5, "World Bank Commodity Price Data, Thai white rice 5% (CC BY 4.0), at ECB reference rates · BPS, wholesale rice prices · " + CREDREL);
    inShort("prices.5", { em: ["more", "cannot"], w: 420, size: 50, panel: 800 });
    CRED1(t5 + 0.2, tE - 0.1, "BPS · World Bank (CC BY 4.0) at ECB rates · " + CREDREL);
    void t4;
  }
