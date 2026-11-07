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
    const mlab = (t1) => ["J", "F", "M", "A", "M", "J", "J", "A", "S", "O", "N", "D"].forEach((c, i) => lab(c, xs(i), 0, 0.75, word("harvest.2", "every", -0.2) + i * 0.03, t1, "lab34 soft", { w: 60, dy: 6 }));
    // harvest.1: the question; harvest.2: the answer first, then 2024 against 2023
    const tAns = word("harvest.2", "BPS", -0.2), t24 = word("harvest.2", "January", -0.2), tTn = word("harvest.2", "about", -0.2), tYr = word("harvest.2", "But", -0.1);
    const tMo = word("harvest.2", "about", -0.2, 2), tPc = word("harvest.2", "about", -0.2, 3);
    move(c0, t2 - c0, { az: -12, dist: 20 });
    move(t2, t3 - t2, { az: 2, dist: 19.4 });
    const m1 = scene(c0, t3, "cut");
    kinPart(m1, "harvest.1", 0, 99, { x: LX, y: 190, w: 760, size: 70, em: ["less", "later"], out: t2 + 0.2 });
    kinPart(m1, "harvest.2", 0, 4, { x: LX, y: 190, w: 760, size: 70, em: ["later,", "less."], out: tAns + 0.6 });
    mlab(t5);
    qk(m1, "Rice harvested each month, 2023", LX, 190, 760, tAns + 0.7, t24);
    qk(m1, "2024, after the late rains of 2023, against 2023", LX, 190, 760, t24, t3);
    setYear("2024", t24 + 0.1, 0, 4, "rkAmber");
    const ca = counter1(m1, "", "0%", "January to April 2024", LX, 240); on(ca, t24 + 0.2, t3, { in: 0.3, y: 10 });
    roll(ca.querySelector(".cnt-n"), Math.abs(F("f24_janapr")) * 100, t24 + 0.3, 1.1, (v) => "−" + v.toFixed(2) + "%");
    on(box(m1, "note", "about <b>" + F("loss_janapr_2024_mt").toFixed(1) + " million tonnes</b> of grain", LX, 360, 600), tTn, t3, { in: 0.35, y: 8 });
    setYear("2024", tYr + 0.1, 4, 12, "rkAmber");
    const cy = counter1(m1, "cy", "0%", "the whole year 2024", LX, 430); on(cy, tYr, t3, { in: 0.3, y: 10 });
    roll(cy.querySelector(".cnt-n"), Math.abs(F("f24_year")) * 100, tYr + 0.1, 1.0, (v) => "−" + v.toFixed(2) + "%");
    on(box(m1, "note", "about <b>" + F("loss_year_2024_mt").toFixed(2) + " million tonnes</b>: about " + Math.round(F("loss_year_month_share") * 100) + "% of one average month's harvest that year", LX, 550, 600), tMo, t3, { in: 0.35, y: 8 });
    // one average month of 2024, beside the year, and the year's loss in it
    tl.to(U, { tx: 2.2, dist: 22.5, az: -6, duration: 1.4, ease: "sine.inOut" }, tMo - 0.4);
    const AV = addU({ kind: "column", x: AX, z: 0, w: 1.1, d: 1.1, h: F("avg_month_2024_mt") * K, grow: 0, on: 1, color: 0xdce6f0 }, tMo, t3 + 0.1);
    const LS = addU({ kind: "bars", bars: [{ x: AX, z: 0, w: 0.86, d: 0.86, h: F("loss_year_2024_mt") * K, style: "rkCoral", grow: 0 }] }, tMo, t3 + 0.1);
    tl.to(AV, { grow: 1, duration: 0.8, ease: "power2.out" }, tMo + 0.1); tl.to(LS.bars[0], { grow: 1, duration: 0.8, ease: "power2.out" }, tPc);
    lab("<small>One average month, 2024</small>about " + F("avg_month_2024_mt").toFixed(1) + " million tonnes<em>coral: the year's loss, about " + Math.round(F("loss_year_month_share") * 100) + "% of it</em>", AX, F("avg_month_2024_mt") * K, 0, tMo + 0.5, t3, "lab34", { w: 280, dx: -240, dy: -150 });
    CRED1(c0 + 0.4, t3, "BPS, rice production by month, tonnes of dry unhusked grain (GKG) · BPS national totals, 2023 and 2024");
    // harvest.3: 2020 against 2019, faster
    const m3 = scene(t3, t4, "cut");
    tl.to(U, { tx: 0.9, dist: 20, az: -16, duration: 1.0, ease: "sine.inOut" }, t3);
    setYear("2019", t3 + 0.1, 0, 12, "rkSteel", 0.7);
    qk(m3, "2020, after the late rains of 2019, against 2019", LX, 190, 760, t3 + 0.2, t4);
    setYear("2020", word("harvest.3", "January", -0.1), 0, 4, "rkAmber", 0.7);
    setYear("2020", word("harvest.3", "year", -0.4), 4, 12, "rkAmber", 0.7);
    const c3 = counter1(m3, "", "0%", "January to April 2020", LX, 240); on(c3, word("harvest.3", "fell", -0.2), t4, { in: 0.3, y: 10 });
    roll(c3.querySelector(".cnt-n"), Math.abs(F("f20_janapr")) * 100, word("harvest.3", "fell", -0.1), 0.9, (v) => "−" + v.toFixed(1) + "%");
    on(counter1(m3, "cy", sgn(F("f20_year") * 100, 2) + "%", "the whole year 2020: flat", LX, 430), word("harvest.3", "year", -0.2), t4, { in: 0.3, y: 10 });
    CRED1(t3 + 0.2, t4, "BPS, rice production by month, tonnes of dry unhusked grain");
    // harvest.4: where the rice went: back to 2024; in most years March is the biggest month; in 2024, April. Then the January to
    // April fall as an empty column, filling to what May to December made up
    const m4 = scene(t4, t5, "cut");
    const tMr = word("harvest.4", "March", -0.2), tAp = word("harvest.4", "April", -0.2), tDe = word("harvest.4", "December", -0.2);
    setYear("2023", t4 + 0.1, 0, 12, "rkSteel", 0.6);
    setYear("2024", tMr - 0.4, 0, 12, "rkAmber", 0.8);
    kinPart(m4, "harvest.4", 0, 9, { x: LX, y: 190, w: 760, size: 64, em: ["later."], out: tMr - 0.2 });
    lab("March", xs(2), H["2024"][2] * K, 0, tMr, tDe, "lab34 soft", { w: 160, dy: -60 });
    lab("April<em>" + F("apr_mar_2024").toFixed(2) + " times March, 2024</em>", xs(3), H["2024"][3] * K, 0, tAp + 0.2, tDe, "lab34 hot", { w: 300, dx: 30, dy: -70 });
    tl.to(U, { tx: 2.2, dist: 22.5, az: -4, duration: 1.4, ease: "sine.inOut" }, tDe - 0.6);
    const FG = addU({ kind: "column", x: AX, z: 0, w: 1.1, d: 1.1, h: F("loss_janapr_2024_mt") * K, grow: 0, on: 1, color: 0xffb27a }, tDe - 0.3, t5 + 0.1);
    const FB = addU({ kind: "bars", bars: [{ x: AX, z: 0, w: 0.86, d: 0.86, h: F("loss_janapr_2024_mt") * F("f24_back") * K, style: "rkAmber", grow: 0 }] }, tDe - 0.3, t5 + 0.1);
    tl.to(FG, { grow: 1, duration: 0.7, ease: "power2.out" }, tDe - 0.2); tl.to(FB.bars[0], { grow: 1, duration: 1.6, ease: "power1.inOut" }, tDe + 0.6);
    lab("<small>January to April's fall, 2024</small>about " + F("loss_janapr_2024_mt").toFixed(1) + " million tonnes<em>filled: about " + Math.round(F("f24_back") * 100) + "% made up, May to December</em>", AX, F("loss_janapr_2024_mt") * K, 0, tDe, t5, "lab34", { w: 300, dx: -260, dy: -170 });
    CRED1(t4 + 0.2, t5, "BPS, rice production by month, 2023 and 2024, tonnes of dry unhusked grain");
    // harvest.5: 1997/98, the only El Niño higher than this one on the official index: the fall in rice as a hundred blocks, ninety lit
    const tUn = word("harvest.5", "unplanted", -0.2), tOv = word("harvest.5", "Over", -0.2);
    shot(t5, t6 + 0.1, { tx: 0, ty: 0.9, tz: 0, dist: 19, az: -30, el: 36, shiftX: 0.22, shiftY: -0.02 }, { fin: 0.5, fout: 0.4 });
    move(t5, t6 - t5, { az: -12, el: 32, dist: 18 });
    const WF = addU({ kind: "waffle", n: 100, cols: 10, size: 0.5, gap: 0.1, x: 0, z: 0, show: 0, style: "rkSteel", paint: [{ from: 0, to: 90, k: 0, style: "rkAmber", lift: 0.12 }] }, t5, t6 + 0.1);
    tl.to(WF, { show: 100, duration: 1.4, ease: "none" }, t5 + 0.4);
    tl.to(WF.paint[0], { k: 1, duration: 1.4, ease: "none" }, tOv);
    const m5 = scene(t5, t6, "cut");
    kinPart(m5, "harvest.5", 0, 5, { x: LX, y: 190, w: 700, size: 64, em: ["less."], out: tUn });
    qk(m5, "1997/98: the fall in rice, as 100 blocks", LX, 190, 700, tUn, t6);
    const c5 = counter1(m5, "", "over 0%", "from fields left unplanted after the late rains", LX, 240); on(c5, tOv - 0.1, t6, { in: 0.3, y: 10 });
    roll(c5.querySelector(".cnt-n"), F("fao_share"), tOv, 1.4, (v) => "over " + Math.round(v) + "%");
    CRED1(t5 + 0.2, t6, "FAO and WFP, crop and food supply assessment for Indonesia, " + longDate("1998-04-17"));
    // harvest.6: September 2026 against September 2025, as BPS released it on 2 November 2026
    const tSp = word("harvest.6", "September", -0.2), t18 = word("harvest.6", "below", -0.4);
    shot(t6, t7 + 0.1, { tx: 0.2, ty: 2.0, tz: 0, dist: 15.5, az: -22, el: 12, shiftX: 0.22, shiftY: -0.04 }, { fin: 0.5, fout: 0.4 });
    move(t6, t7 - t6, { az: -6, dist: 14.8 });
    const SB = addU({ kind: "bars", bars: [{ x: -1.0, z: 0, w: 1.4, d: 1.4, h: F("sep25_mt") * 0.5, style: "rkSteel", grow: 0 }, { x: 1.2, z: 0, w: 1.4, d: 1.4, h: F("sep26_mt") * 0.5, style: "rkAmber", grow: 0 }] }, t6, t7 + 0.1);
    tl.to(SB.bars[0], { grow: 1, duration: 0.8, ease: "power3.out" }, t6 + 0.4); tl.to(SB.bars[1], { grow: 1, duration: 0.9, ease: "power3.out" }, tSp);
    lab("<small>September 2025</small>" + F("sep25_mt").toFixed(2) + " Mt", -1.0, F("sep25_mt") * 0.5, 0, t6 + 0.8, t7, "lab34", { w: 260, dy: -90 });
    lab("<small>September 2026</small>" + F("sep26_mt").toFixed(2) + " Mt", 1.2, F("sep26_mt") * 0.5, 0, tSp + 0.6, t7, "lab34 hot", { w: 260, dy: -90 });
    const m6 = scene(t6, t7, "cut");
    qk(m6, "BPS, " + longDate(F("sep26_release")) + ": September measured", LX, 190, 760, t6 + 0.3, t7);
    const c6 = counter1(m6, "", "0%", "September 2026 against September 2025", LX, 240); on(c6, t18, t7, { in: 0.3, y: 10 });
    roll(c6.querySelector(".cnt-n"), F("sep26_fall"), t18 + 0.1, 0.9, (v) => "−" + Math.round(v) + "%");
    CRED1(t6 + 0.2, t7, "BPS, Berita Resmi Statistik of " + longDate(F("sep26_release")) + ": rice production, million tonnes of dry unhusked grain");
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
    lab("<small>January to April 2026</small>" + (F("scen_from") / 1e6).toFixed(1) + " Mt", -2.4, F("scen_from") / 1e6 * SK, 0, t7 + 1.0, t8, "lab34", { w: 280, dy: -90 });
    lab("<small>2027, if it falls as 2024 did</small>" + (F("scen_like24") / 1e6).toFixed(1) + " Mt", 0, F("scen_like24") / 1e6 * SK, 0, tSc + 1.0, t8, "lab34 hot", { w: 280, dy: -90 });
    lab("<small>As 2020 did</small>" + (F("scen_like20") / 1e6).toFixed(1) + " Mt", 2.4, F("scen_like20") / 1e6 * SK, 0, tSc + 1.4, t8, "lab34 hot", { w: 240, dy: -90 });
    const m7 = scene(t7, t8, "cut");
    note(m7, "No forecast: tested on past years, the study's harvest forecast did worse than the average of the " + F("g4_years") + " years before.", LX, 190, 560, word("harvest.7", "forecast", -0.3), t8);
    note(m7, "<em>Arithmetic, not a forecast:</em> January to April 2026, cut by 2024's fall or by 2020's.", LX, 330, 560, tSc + 1.2, t8);
    CRED1(t7 + 0.2, t8, "BPS, rice production by month · the study's arithmetic (scenarios, not forecasts), million tonnes of dry unhusked grain");
    // harvest.8: the two tests set before the season, as two dates on a ribbon through 2027
    const RIB = { x0: LX, x1: RX, y: 660 };                            // (higher than the other ribbons: the studio is empty under it)
    const g8 = layer(t8 + 0.1, t9), Y0 = Date.UTC(2027, 0, 1), Y1 = Date.UTC(2028, 0, 1), X = (y, mo) => RIB.x0 + ((Date.UTC(y, mo - 1, 1) - Y0) / (Y1 - Y0)) * (RIB.x1 - RIB.x0);
    move(t8, t9 - t8, { az: 6, dist: 18 });
    tl.to(SC.bars, { grow: 0, duration: 0.6, ease: "power2.in" }, t8);
    svgEl("rect", { x: 0, y: 640, width: 1920, height: 250, fill: "url(#pp-low)" }, g8);
    svgEl("line", { x1: RIB.x0, x2: RIB.x1, y1: RIB.y, y2: RIB.y, class: "rib-track" }, g8);
    for (let mo = 1; mo <= 12; mo++) { const xx = X(2027, mo); svgEl("line", { x1: xx, x2: xx, y1: RIB.y - 7, y2: RIB.y + 7, class: "rib-tick" }, g8); if (mo % 2 === 1) T(g8, xx + 8, RIB.y + 30, MON[mo - 1].slice(0, 3), "rib-mo"); }
    T(g8, RIB.x0, RIB.y - 22, "2027", "rib-mo");
    const pin = (ym, txt, t) => { const [y, mo] = ym.split("-").map(Number), xx = X(y, mo) + (X(y, mo + 1 > 12 ? 1 : mo + 1) - X(y, mo)) / 2, p = svgEl("g", {}, g8);
      svgEl("line", { x1: xx, x2: xx, y1: RIB.y, y2: RIB.y - 108, class: "mark" }, p); svgEl("circle", { cx: xx, cy: RIB.y, r: 8, class: "rib-dot" }, p);
      const a = xx > 1400 ? "end" : "start", dx = xx > 1400 ? -12 : 12; T(p, xx + dx, RIB.y - 112, monthYear(ym), "rib-hot", a); T(p, xx + dx, RIB.y - 84, txt, "rib-soft", a); tl.fromTo(p, { autoAlpha: 0, y: -20 }, { autoAlpha: 1, y: 0, duration: 0.4, ease: "back.out(1.6)" }, t); };
    pin(F("e1a_when"), "Will April 2027 beat March?", word("harvest.8", "Will", -0.2));
    pin(F("e1b_when"), "The crop year: later, or less?", word("harvest.8", "crop", -0.2));
    const m8 = scene(t8, t9, "cut");
    qk(m8, "Two tests, set before this season", LX, 190, 760, t8 + 0.2, t9);
    note(m8, "Later, not much less: the crop year, October to September, falls by <em>less than half as much</em> as January to April.", LX, 240, 560, word("harvest.8", "That", -0.2), t9);
    CRED1(t8 + 0.2, t9, "The study's checks, set before the 2026/27 season (its plan, October 2026), scored on BPS's releases");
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
    place("one block: 1% of the zones", RCOL[0].lon, RCOL[0].lat, tZo + 1.0, tBy, { w: 300, alt: WZ + 0.05, dx: -318, cls: "rt" });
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
    qk(m, "A season zone: an area with a clear rainy and dry season", LX, 190, 760, tZo, tLt + 2.4);
    note(m, "BMKG's zones are not regencies: a regency can hold several zones, and a zone several regencies.", LX, 236, 560, tZo + 1.0, tLt + 2.4);
    CRED1(c0 + 0.4, tBy - 0.2, "BMKG, season outlooks of " + longDate(F("bmkg_late_date")) + " and " + longDate(F("bmkg_when_date")) + ", in BMKG's words · " + CREDREL);
    CRED1(tBy - 0.2, t4, "BMKG, Analisis Dinamika Atmosfer Dasarian III Oktober 2026 (" + longDate("2026-11-03") + "), in BMKG's words · " + CREDREL);
    waffleOff(0, tJv - 0.6); waffleOff(2, tJv - 0.6);
    tl.to(RL, { hotK: 0, duration: 0.5 }, t4 - 0.4);
  }
  // the study's outlook on a ribbon from September 2026 to April 2027: each regency lights cyan on its usual date, amber on the outlook's
  {
    const t4 = at("rains.4", -0.3), t5 = at("rains.5", -0.3), t6 = at("rains.6", -0.3), tE = END("rains") + 0.1;
    const tOu = word("rains.4", "outlook", -0.2), tTy = word("rains.4", "typical", -0.3), tUs = word("rains.4", "usually", -0.2), tCo = word("rains.4", "come", -0.2);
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
    svgEl("rect", { x: 0, y: 690, width: 1920, height: 200, fill: "url(#pp-low)" }, g);
    svgEl("line", { x1: RIB.x0, x2: RIB.x1, y1: RIB.y, y2: RIB.y, class: "rib-track" }, g);
    for (let k = 0; k < 8; k++) { const y = k < 4 ? 2026 : 2027, mo = ((8 + k) % 12) + 1, xx = X(Date.UTC(y, mo - 1, 1));
      svgEl("line", { x1: xx, x2: xx, y1: RIB.y - 7, y2: RIB.y + 7, class: "rib-tick" }, g); T(g, xx + 8, RIB.y + 30, MON[mo - 1].slice(0, 3) + (mo === 1 ? " 2027" : mo === 9 ? " 2026" : ""), "rib-mo"); }
    svgEl("circle", { cx: 0, cy: 0, r: 8, class: "rib-dot" }, cur); g.appendChild(cur);
    tl.fromTo(cur, { x: RIB.x0, y: RIB.y }, { x: RIB.x1, y: RIB.y, duration: tB - tA, ease: "none", immediateRender: false }, tA);
    for (let k = 0; k <= 32; k++) { const tt = tA + (k / 32) * (tB - tA), dd = new Date(d0 + (k / 32) * (d1 - d0)); tl.set(CT, { textContent: dd.getUTCDate() + " " + MON[dd.getUTCMonth()].slice(0, 3) + " " + dd.getUTCFullYear() }, tt); }
    on(cur, tA - 0.1, tB + 0.6, { in: 0.2 });
    const xr = X(ms(F("rain_through")));
    const rr = svgEl("g", {}, g); svgEl("line", { x1: xr, x2: xr, y1: RIB.y + 12, y2: RIB.y - 130, class: "mark" }, rr); T(rr, xr + 8, RIB.y - 136, "the rain record ends: " + longDate(F("rain_through")), "rib-soft");
    on(rr, tOf(F("rain_through")), t6, { in: 0.3 });
    // the typical regency's two dates
    const xa = X(ms(F("typ_normal"))), xb = X(ms(F("typ_expected")));
    const tw = svgEl("g", {}, g);
    svgEl("rect", { x: xa - 4, y: RIB.y - 10, width: 8, height: 20, rx: 3, class: "rib-block" }, tw); svgEl("rect", { x: xb - 4, y: RIB.y - 10, width: 8, height: 20, rx: 3, class: "rib-block hot" }, tw);
    const ar = svgEl("path", { d: "M" + (xa + 8) + " " + (RIB.y - 40) + "H" + (xb - 8) + "M" + (xb - 20) + " " + (RIB.y - 49) + "L" + (xb - 8) + " " + (RIB.y - 40) + "L" + (xb - 20) + " " + (RIB.y - 31), class: "rib-arrow" }, tw);
    void ar; T(tw, (xa + xb) / 2, RIB.y - 56, "about " + F("outlook_weeks") + " weeks", "rib-hot", "middle");
    T(tw, xa, RIB.y - 86, "the typical regency, usually: about " + dayMonth(F("typ_normal")), "rib-lab cy", "end"); T(tw, xb + 6, RIB.y - 86, "expected: about " + dayMonth(F("typ_expected")), "rib-lab", "start");
    on(tw, tUs, t6, { in: 0.35, y: -8 });
    const m = scene(t4, t6, "cut");
    qk(m, "The study's outlook, issued " + longDate(F("outlook_issued")), LX, 170, 760, t4 + 0.3, t6);
    const c4 = counter1(m, "", "0 days", "later than usual, for the typical one of " + F("outlook_regencies") + " rice regencies", LX, 216); on(c4, tTy, t5, { in: 0.3, y: 10 });
    roll(c4.querySelector(".cnt-n"), F("outlook_later"), tTy + 0.1, 1.0, (v) => "about " + Math.round(v) + " days");
    note(m, "<em>Later than in any season since " + F("first_season") + ":</em> the latest, " + F("latest_median_season") + "/" + String(F("latest_median_season") + 1).slice(2) + ", was about " + Math.round(F("latest_median_days")) + " days.", LX, 216, 600, t5 + 0.2, t6);
    note(m, "A research test, not BMKG's forecast; checked against the real rains by " + longDate(F("g10_by")) + ".", LX, 330, 600, word("rains.5", "test", -0.2), t6);
    CRED1(t4 + 0.2, t6, "The study's outlook of " + longDate(F("outlook_issued")) + ", from CHIRPS rain and NOAA's indices · regency outlines: HDX COD-AB (BPS) · " + CREDREL);
    // In short, over the map with the outlook's dates glowing
    tl.to(RL, { camLon: JAVA.camLon - 1.4, tgtLon: JAVA.tgtLon - 1.0, camAlt: JAVA.camAlt + 0.5, duration: tE - t6, ease: "sine.inOut" }, t6);
    inShort("rains.6", { em: ["late", "seven", "test,"], w: 820 });
    CRED1(t6 + 0.2, tE - 0.1, "BMKG · the study's outlook (a research test) · " + CREDREL);
    reliefOff(tE + 0.2);
    tl.set(HJ, { k: 0, n: 0 }, tE + 0.25); tl.set(RL, { litK: 0, litN: 0 }, tE + 0.25);
  }

  // ═════════════ 6 · will rice cost more? (prices as blocks and lines that drift; no retail prices) ═════════════
  {
    const c0 = START("prices") + 0.3, t2 = at("prices.2", -0.3), t3 = at("prices.3", -0.3), t4 = at("prices.4", -0.3), t5 = at("prices.5", -0.3), tE = END("prices") + 0.1;
    const P = D.prices, m0 = P.mill_prev, m1 = F("mill_date"), A = P.mill[m0], B = P.mill[m1];
    // the mill: premium and medium, a year apart, as solid blocks on one scale
    const g2 = layer(c0, t3 + 0.2), base = 760, KP = 0.032, bw = 150, gx = (i) => 1000 + i * 190;
    pan(g2, c0, t3 + 0.2, 1380, 600, 1.06, -40);
    const tPr = word("prices.2", "premium", -0.2), tMd = word("prices.2", "medium", -0.2), tBg = word("prices.2", "That", -0.2);
    [[A[0], "steel", 0], [B[0], "warm", 1], [A[1], "steel", 2.25], [B[1], "gas", 3.25]].forEach(([v, cls, i], k) => {
      const t = k === 0 ? t2 + 0.3 : k === 2 ? t2 + 0.5 : k < 2 ? tPr + 0.3 : tMd + 0.3; vb(g2, gx(i), base, bw, v * KP, cls, t, 0.8);
      say(g2, gx(i) + bw / 2, base - v * KP - 26, "Rp " + nf(v), "tick-s" + (k % 2 ? " hot" : ""), "middle", t + 0.5); });
    say(g2, gx(0.5) + bw / 2, base + 40, "Premium", "rib-lab", "middle", t2 + 0.4); say(g2, gx(2.75) + bw / 2, base + 40, "Medium", "rib-lab", "middle", t2 + 0.6);
    say(g2, gx(0) + bw / 2, base + 72, monthYear(m0), "tick-s", "middle", t2 + 0.4); say(g2, gx(1) + bw / 2, base + 72, monthYear(m1), "tick-s hot", "middle", tPr + 0.3);
    const m2 = scene(c0, t3, "cut");
    kinPart(m2, "prices.1", 0, 99, { x: LX, y: 190, w: 760, size: 70, em: ["cost", "more?"], out: t2 + 0.6 });
    qk(m2, "Rice at the mill, rupiah a kilogram", LX, 190, 700, t2 + 0.6, t3);
    const cp = counter1(m2, "", "+0%", "premium rice, " + monthYear(m1) + ", against a year earlier", LX, 240); on(cp, tPr, t3, { in: 0.3, y: 10 });
    roll(cp.querySelector(".cnt-n"), F("mill_premium_yoy"), tPr + 0.1, 0.9, (v) => "+" + v.toFixed(1) + "%");
    const cm = counter1(m2, "gold sm", "+0%", "medium rice", LX, 400); on(cm, tMd, t3, { in: 0.3, y: 10 });
    roll(cm.querySelector(".cnt-n"), F("mill_medium_yoy"), tMd + 0.1, 0.8, (v) => "+" + v.toFixed(1) + "%");
    const cb = counter1(m2, "sm", "Rp 0", "more for a " + F("bag_kg") + "-kilogram bag of premium rice at the mill, than a year before", LX, 540); cb.style.maxWidth = "620px";
    on(cb, tBg, t3, { in: 0.3, y: 10 }); roll(cb.querySelector(".cnt-n"), Math.round(F("bag_rise_rp") / 100) * 100, tBg + 0.3, 1.1, (v) => "about Rp " + nf(Math.round(v / 100) * 100));
    CRED1(c0 + 0.4, t3, "BPS, Berita Resmi Statistik 96/10/Th. XXIX (" + longDate("2026-10-01") + "): rice prices at the mill · a bag's rise: the study's arithmetic");
    // abroad: world rice in rupiah and Indonesia's wholesale price, January 2021 to September 2026, as two lines with blocks at their ends
    const g3 = layer(t3, tE), M = P.months, n = M.length, X0 = 840, X1 = 1650, YB = 760, KY = 0.034, px = (i) => X0 + (i / (n - 1)) * (X1 - X0), py = (v) => YB - (v - 4000) * KY;
    pan(g3, t3, tE, 1250, 560, 1.06, -46);
    [6000, 9000, 12000, 15000].forEach((v) => { svgEl("line", { x1: X0, x2: X1, y1: py(v), y2: py(v), class: "grid" }, g3); T(g3, X0 - 12, py(v) + 7, "Rp " + nf(v), "tick-s", "end"); });
    [2021, 2022, 2023, 2024, 2025, 2026].forEach((y) => { const i = M.findIndex((r) => r[0] === y + "-01"); if (i >= 0) T(g3, px(i), YB + 34, String(y), "tick-s", "middle"); });
    const LA = svgEl("path", { d: "M" + M.map((r, i) => px(i).toFixed(1) + " " + py(r[2]).toFixed(1)).join("L"), class: "line-b" }, g3);
    const LB = svgEl("path", { d: "M" + M.map((r, i) => px(i).toFixed(1) + " " + py(r[1]).toFixed(1)).join("L"), class: "line-a" }, g3);
    draw(LA, t3 + 0.3, 2.2, "power1.inOut"); draw(LB, t3 + 0.5, 2.2, "power1.inOut");
    say(g3, X0, py(M[0][2]) - 18, "wholesale rice in Indonesia", "rib-cy", "start", t3 + 0.8);
    say(g3, X0, py(M[0][1]) + 34, "world rice in rupiah, before shipping and duty", "rib-hot", "start", t3 + 1.0);
    const iBan = M.findIndex((r) => r[0] === P.ban.slice(0, 7)), iLift = M.findIndex((r) => r[0] === P.lift.slice(0, 7));
    [[iBan, "India bans exports, " + longDate(P.ban)], [iLift, "India lifts the ban, " + longDate(P.lift)]].forEach(([i, txt], k) => { const q = svgEl("g", {}, g3);
      svgEl("line", { x1: px(i), x2: px(i), y1: YB, y2: py(16200) + k * 26, class: "mark" }, q); T(q, px(i) - 8, py(16200) - 8 + k * 26, txt, "tick-s", "end"); on(q, t3 + 1.6 + k * 0.3, t5, { in: 0.3 }); });
    const tGap = word("prices.3", "Yet", -0.2), last = M[n - 1];
    const ea = vb(g3, X1 + 30, YB, 50, (last[2] - 4000) * KY, "cy", tGap, 0.8), eb = vb(g3, X1 + 100, YB, 50, (last[1] - 4000) * KY, "warm", tGap + 0.3, 0.8);
    void ea; void eb;
    say(g3, X1 + 55, py(last[2]) - 22, "Rp " + nf(last[2]), "tick-s", "middle", tGap + 0.5); say(g3, X1 + 125, py(last[1]) - 22, "Rp " + nf(last[1]), "tick-s hot", "middle", tGap + 0.8);
    const m3 = scene(t3, t5, "cut");
    qk(m3, "Rupiah a kilogram, " + monthYear(M[0][0]) + " to " + monthYear(last[0]), LX, 190, 700, t3 + 0.3, t5);
    const cw = counter1(m3, "", "+0%", "world rice in dollars, " + monthYear(last[0]) + " against a year earlier", LX, 270); cw.style.maxWidth = "560px";
    on(cw, word("prices.3", "cost", -0.2), t4, { in: 0.3, y: 10 }); roll(cw.querySelector(".cnt-n"), F("world_yoy") * 100, word("prices.3", "cost", -0.1), 0.9, (v) => "+" + Math.round(v) + "%");
    const cr = counter1(m3, "cy", "0%", "of Indonesia's wholesale price: world rice in rupiah, before shipping and duty", LX, 450); cr.style.maxWidth = "560px";
    on(cr, tGap + 0.4, t5, { in: 0.3, y: 10 }); roll(cr.querySelector(".cnt-n"), F("world_share") * 100, tGap + 0.5, 0.9, (v) => "about " + Math.round(v) + "%");
    note(m3, "The study tried to split a price rise into a part from abroad and a part from home. The split did not hold, so it is not shown.", LX, 620, 560, word("prices.4", "split", -0.3), t5);
    CRED1(t3 + 0.2, t5, "World Bank Commodity Price Data, Thai white rice 5% (CC BY 4.0), at ECB reference rates · BPS, wholesale rice prices");
    inShort("prices.5", { em: ["more", "cannot"], w: 540, size: 50, panel: 800 });
    CRED1(t5 + 0.2, tE - 0.1, "BPS · World Bank (CC BY 4.0) at ECB rates");
    void t4;
  }
