  // ═════════════ 4 · can a bad season be seen coming? ═════════════
  {
    // 2026 on one line, March to October. A cursor carries the date along it: each warning drops on the line as the cursor reaches its
    // day, and the season's daily fire detections are drawn only behind the cursor, from 1 August, so the warnings are seen to come
    // while nothing burns yet; then an arrow measures from the first warning to the worst week
    const t0 = at("ahead.1", -0.5), t1 = at("ahead.5", -0.3), g = layer(t0, t1), m = scene(t0, t1);
    const x0 = LX, x1 = RX, y = 700, m0 = Date.UTC(2026, 2, 1), m1 = Date.UTC(2026, 10, 1);
    const X = (iso) => { const [yy, mm, dd] = iso.split("-").map(Number); return x0 + ((Date.UTC(yy, mm - 1, dd) - m0) / (m1 - m0)) * (x1 - x0); };
    svgEl("line", { x1: x0, x2: x1, y1: y, y2: y, class: "tline" }, g);
    ["Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct"].forEach((mo, i) => { const xx = X("2026-" + String(i + 3).padStart(2, "0") + "-01"); svgEl("line", { x1: xx, x2: xx, y1: y - 8, y2: y + 8, class: "tline" }, g); T(g, xx + 6, y + 34, mo, "mstrip-t"); });
    ask(m, "Can a bad season be seen coming?", "The dry year, yes. The fires themselves, not well enough.", LX, 110, t0 + 0.2, word("ahead.1", "The", -0.3), at("ahead.2", -0.2), { w: 1180, cls: "hot" });
    const W = [[F("cpc26_d"), "A US forecast: El Niño Watch, " + F("cpc26_pct") + "% chance", "ahead.2", "first", 300], [F("bmkg26_d"), "BMKG, Indonesia's weather agency: a weak to moderate El Niño", "ahead.3", "On", 180], [F("bmkg_cab_d"), "BMKG: El Niño already strong", "ahead.3", "By", 400], [F("asmc26_d").split(" / ")[2], "The region's haze centre: top alert, Level " + F("asmc26_top"), "ahead.3", "and", 490]];
    // the cursor's course: 1 March as the warnings are named, then each warning's day as it drops, then on to 16 October
    const K = [[word("ahead.2", "warnings", -0.2), "2026-03-01"]].concat(W.map(([iso, , lid, w]) => [word(lid, w, -0.2), iso]), [[end("ahead.3", 0.1), "2026-10-16"]]);
    const ms = (iso) => Date.UTC(...iso.split("-").map((v, i) => Number(v) - (i === 1 ? 1 : 0)));
    const tOf = (q) => { for (let i = 1; i < K.length; i++) { const a = ms(K[i - 1][1]), b = ms(K[i][1]); if (q <= b) return K[i - 1][0] + ((K[i][0] - K[i - 1][0]) * (q - a)) / (b - a); } return K[K.length - 1][0]; };
    W.forEach(([iso, txt, lid, w, h], i) => { const x = X(iso), t = word(lid, w, -0.2), left = i >= 2, pn = svgEl("g", {}, g);
      svgEl("line", { x1: x, x2: x, y1: y, y2: y - h, class: "wpin" }, pn); svgEl("circle", { cx: x, cy: y, r: 7, class: "wpin-dot" }, pn);
      T(pn, left ? x - 10 : x + 10, y - h + 6, dayMonth(iso), "wpin-d", left ? "end" : "start"); T(pn, left ? x - 10 : x + 10, y - h + 34, txt, "wpin-t", left ? "end" : "start");
      tl.fromTo(pn, { autoAlpha: 0, y: -24 }, { autoAlpha: 1, y: 0, duration: 0.4, ease: "back.out(1.6)" }, t); });
    // the fire ridge, 1 August to 16 October 2026 (the record's daily sums), drawn only behind the cursor
    const dd = SEA.y26.daily, mx = Math.max(...dd), xs = (i) => X("2026-08-01") + (i / (dd.length - 1)) * (X("2026-10-16") - X("2026-08-01")), top = dd.map((v, i) => xs(i).toFixed(1) + " " + (y - 6 - (v / mx) * 300).toFixed(1));
    const xAug = X("2026-08-01"), cid = "ahead-ridge-clip", cr = svgEl("rect", { x: xAug - 3, y: y - 346, width: 0, height: 346 }, svgEl("clipPath", { id: cid }, DEFS));
    svgEl("path", { d: "M" + xs(0) + " " + (y - 6) + "L" + top.join("L") + "L" + xs(dd.length - 1) + " " + (y - 6) + "Z", class: "ridge", "clip-path": "url(#" + cid + ")" }, g);
    const tAug = tOf(ms("2026-08-01")), tAnd = K[4][0], tEnd = K[5][0];
    tl.fromTo(cr, { attr: { width: 0 } }, { attr: { width: X(K[4][1]) - xAug + 3 }, duration: tAnd - tAug, ease: "none", immediateRender: false }, tAug);
    tl.to(cr, { attr: { width: X("2026-10-16") - xAug + 8 }, duration: tEnd - tAnd, ease: "none" }, tAnd);
    say(g, RX, y - 330, "fire detections each day, 2026", "ridge-lab", "end", tAnd + 0.6);
    // the cursor: a line and a date flag, moving at the pace the voice tells the year
    const curW = svgEl("g", {}, g), cur = svgEl("g", {}, curW);
    svgEl("line", { x1: 0, x2: 0, y1: y + 8, y2: y - 128, class: "cursor-l" }, cur);   // (short: it marks the day, and passes under the warnings' labels) svgEl("circle", { cx: 0, cy: y, r: 6, class: "cursor-d" }, cur);
    svgEl("rect", { x: -70, y: y + 46, width: 140, height: 36, rx: 18, class: "cursor-f" }, cur);
    const ct = T(cur, 0, y + 71, "1 March", "cursor-t", "middle");
    gsap.set(cur, { x: X(K[0][1]) });
    on(curW, K[0][0] - 0.35, end("ahead.3", 0.5), { in: 0.35 });
    for (let i = 1; i < K.length; i++) tl.fromTo(cur, { x: X(K[i - 1][1]) }, { x: X(K[i][1]), duration: K[i][0] - K[i - 1][0], ease: "none", immediateRender: false }, K[i - 1][0]);
    for (let q = ms("2026-03-02"); q <= ms("2026-10-16"); q += 86400000) { const d = new Date(q); tl.set(ct, { textContent: d.getUTCDate() + " " + MON[d.getUTCMonth()] }, tOf(q)); }
    headline(m, "The warnings came *early*", LX, 118, { w: 900, size: 56, accent: "#FFB547", step: 0.05 }, at("ahead.2", 0.0), null);
    // the arrow: first warning to worst week
    const tA = at("ahead.4", -0.2), wk = SEA.peak["2026"], xa = X(F("cpc26_d")), xb = X(wk.from), wr = svgEl("rect", { x: xb, y: y - 330, width: X(wk.to) - xb + 4, height: 324, rx: 4, fill: "rgba(255,138,61,0.22)", stroke: "#FFB27A", "stroke-width": 2 }, g);
    tl.fromTo(wr, { autoAlpha: 0 }, { autoAlpha: 1, duration: 0.4 }, word("ahead.4", "worst", -0.3)); say(g, xb + 2, y - 352, "worst week", "ridge-lab", "start", word("ahead.4", "worst", -0.2));
    const ar = svgEl("path", { d: "M" + xa + " " + (y + 66) + "H" + (xb - 8), class: "gap-line" }, g), arH = svgEl("path", { d: "M" + (xb - 24) + " " + (y + 54) + "L" + (xb - 6) + " " + (y + 66) + "L" + (xb - 24) + " " + (y + 78), fill: "none", stroke: "#FFE7C2", "stroke-width": 3 }, g);
    draw(ar, tA, 1.0, "power1.inOut"); on(arH, tA + 0.95, null, { in: 0.2 });
    say(g, (xa + xb) / 2, y + 112, "more than five months", "gap-lab", "middle", word("ahead.4", "five", -0.3));
    tag(m, "", "<em>By the calendar. The first warnings were about El Niño, not fire. Testing the forecasts comes next</em>", LX, 204, tA, null, { w: 700 });
    src(t0, t1, "NOAA CPC · BMKG · ASEAN Specialised Meteorological Centre, as quoted with their dates · fire: NASA FIRMS");
  }
  {
    // fifteen seasons, two orders: where the 1 July forecasts put them (left), where they came out by how much land had fire (right).
    // ahead.5: the forecast archive as a strip of seasons, live and re-run; then the columns built one season at a time, worst first,
    // each thread drawn as it is matched, 2012 left out. ahead.6: 2012 lit on the left at "sixth"; beside the right column, a patch of
    // the study's squares lighting day by day (what "how much land had fire each day" counts); 2012's thread sent across on
    // "third-worst"; the verdict at full size
    const t0 = at("ahead.5", -0.3), t1 = at("ahead.7", -0.3), g = layer(t0, t1, "push"), m = scene(t0, t1, "push"), xL = 1040, xR = 1560, y0 = 190, dy = 40, tO = word("ahead.5", "They", -0.2);
    const t12 = word("ahead.6", "2012", -0.2), tSx = word("ahead.6", "sixth", -0.2), tTh = word("ahead.6", "though", -0.2), tTw = word("ahead.6", "third", -0.2), tV = word("ahead.6", "season", 0.0);
    say(g, xL - 20, y0 - 50, "1 July forecast", "rk-head", "middle", t0 + 0.2); say(g, xR + 20, y0 - 50, "how much land had fire", "rk-head", "middle", t0 + 0.2);
    const rows = D.ranks.slice().sort((a, b) => a[2] - b[2]);                // worst first, by how the season came out
    const nth = (q) => q + ([11, 12, 13].includes(q % 100) ? "th" : ["th", "st", "nd", "rd"][q % 10] || "th");
    let k = 0;
    rows.forEach(([yr, p, o]) => { const yl = y0 + (p - 1) * dy, yr2 = y0 + (o - 1) * dy, hot = yr === 2012;
      const ln = svgEl("path", { d: "M" + (xL + 60) + " " + yl + "C" + (xL + xR) / 2 + " " + yl + " " + (xL + xR) / 2 + " " + yr2 + " " + (xR - 60) + " " + yr2, class: "rk-line" + (hot ? " hot" : "") }, g);
      const a = T(g, xL + 40, yl + 8, String(yr), "rk-yr" + (hot ? " hot" : ""), "end"), b = T(g, xR - 40, yr2 + 8, String(yr), "rk-yr" + (hot ? " hot" : ""));
      if (hot) {                                                             // 2012: lit on "2012", its miss sent across on "third-worst"
        pop(a, t12, { from: 1.6 }); say(g, xL - 24, yl + 8, nth(F("an1_2012_pred")), "rk-yr hot", "end", tSx);
        V.draw(ln, tTw, 0.7, "power1.inOut"); on(b, tTw + 0.55, null, { in: 0.3 }); say(g, xR + 30, yr2 + 8, nth(F("an1_2012_out")), "rk-yr hot", "start", tTw + 0.7);
        return; }
      const t = tO + 0.1 + k * 0.3; k++;
      tl.fromTo([a, b], { autoAlpha: 0 }, { autoAlpha: 1, duration: 0.25 }, t); V.draw(ln, t + 0.05, 0.45); });
    headline(m, "The 1 July forecasts, *put to the test*", LX, 118, { w: 760, size: 54, accent: HOT, step: 0.05 }, t0 + 0.1, null);
    // the archive: fifteen seasons, live forecasts since 2017, re-forecasts run later before that
    { const tLv = word("ahead.5", "live", -0.2), tBf = word("ahead.5", "before", -0.2), live0 = F("reforecast_to") + 1, YS = D.ranks.map((r) => r[0]).sort((a, b) => a - b), cx = (i) => LX + i * 46;
      YS.forEach((yr, i) => { const c = svgEl("rect", { x: cx(i), y: 264, width: 40, height: 34, rx: 6, class: "daycell" }, g); on(c, tLv - 0.3 + i * 0.02, null, { in: 0.25 });
        const lit = svgEl("rect", { x: cx(i), y: 264, width: 40, height: 34, rx: 6, class: yr >= live0 ? "arch live" : "arch rerun" }, g); on(lit, (yr >= live0 ? tLv : tBf) + (i % 10) * 0.04, null, { in: 0.3 });
        on(T(g, cx(i) + 20, 322, "’" + String(yr).slice(2), "yr-lab" + (yr === live0 ? " hot" : ""), "middle"), tLv - 0.3 + i * 0.02, null, { in: 0.25 }); });
      const iL = YS.indexOf(live0);
      say(g, cx(iL), 252, "live forecasts, since " + live0, "small-c", "start", tLv + 0.1);
      say(g, LX, 356, "before that: re-forecasts, run later", "small-c", "start", tBf + 0.1); }
    tag(m, "Forecasts that start on 1 July", "Fifteen seasons in nearly the right order", LX, 392, tO, null, { w: 760, cls: "amber" });
    tag(m, "", "<em>Rank correlation " + F("an1_rho").toFixed(2) + " (1 is the exact order)</em>", LX, 478, word("ahead.5", "nearly", -0.1), null, { w: 700 });
    means(m, "The forecast's order and the real one nearly match", LX, 536, word("ahead.5", "That", -0.2, 3), at("ahead.6", -0.2), { w: 760 });
    tag(m, "But 2012", "The forecasts ranked it sixth. By how much land had fire each day, it was the third-worst season<em>That's squares with fire each day, not the total count of fire detections</em>", LX, 536, at("ahead.6", -0.1), null, { w: 760, cls: "coral" });
    tag(m, "", "<span class='xmark'>✕</span>That one miss failed the test<em>The test was set before it ran</em>", LX, 722, tV, null, { w: 760, cls: "verdict" });
    // what the right-hand order counts: a patch of the study's squares (8 x 8, Central and South Kalimantan) lighting day by day over
    // the eight days before 2026's worst week, with the count of squares with fire each day
    { const P = D.patch, cs = 22, PX = 1636, PY = 236, sq = (k2) => [PX + (k2 % 8) * cs, PY + (7 - Math.floor(k2 / 8)) * cs], dt = (tTw - 0.5 - tTh) / P.days.length, pg = svgEl("g", {}, g);
      P.present.forEach((k2) => { const [x, y] = sq(k2); svgEl("rect", { x, y, width: cs - 3, height: cs - 3, rx: 3, class: "pcell" }, pg); });
      const nt = T(pg, PX, PY + 8 * cs + 30, "", "patch-n", "start"), dtx = T(pg, PX, PY - 14, "", "patch-d", "start");
      P.days.forEach((d, i) => { const dg = svgEl("g", {}, pg), ta = tTh + 0.25 + i * dt; d.lit.forEach((k2) => { const [x, y] = sq(k2); svgEl("rect", { x, y, width: cs - 3, height: cs - 3, rx: 3, class: "pcell lit" }, dg); });
        gsap.set(dg, { autoAlpha: 0 }); tl.set(dg, { autoAlpha: 1 }, ta); if (i < P.days.length - 1) tl.set(dg, { autoAlpha: 0 }, ta + dt);
        tl.set(nt, { textContent: d.lit.length + " squares with fire" }, ta); tl.set(dtx, { textContent: dayMonth(d.date) + " 2026" }, ta); });
      on(pg, tTh, tTw - 0.1, { in: 0.3, out: 0.35 }); }
    src(t0, t1, "Seasonal dryness forecasts: Copernicus Emergency Management Service (CC BY 4.0) · the study's own ranking · squares with fire: NASA FIRMS");
  }
  {
    // each step held: forecast, dryness, fire; within a season, no signal a week better than the calendar
    const t0 = at("ahead.7", -0.3), t1 = at("ahead.9", -0.3), m = scene(t0, t1, "push"), tW = at("ahead.8", -0.2), g = layer(t0, tW, "push"), tA = word("ahead.7", "drier", -0.2), tB = word("ahead.7", "matched", -0.2), Y0 = 300;
    headline(m, "Each step held up *on its own*", LX, 130, { w: 1400, size: 58, accent: "#8FE0A8", step: 0.05 }, t0 + 0.1, tW);
    // 1 the forecast: the fifteen seasons' two orders, small
    { const G1 = svgEl("g", {}, g), xL = 170, xR = 520, y0 = Y0, dy = 20; D.ranks.forEach(([yr, p, o]) => svgEl("path", { d: "M" + xL + " " + (y0 + (p - 1) * dy) + "C" + (xL + xR) / 2 + " " + (y0 + (p - 1) * dy) + " " + (xL + xR) / 2 + " " + (y0 + (o - 1) * dy) + " " + xR + " " + (y0 + (o - 1) * dy), class: "rk-line" }, G1)); on(G1, t0 + 0.4, null, { in: 0.5 }); say(g, (xL + xR) / 2, Y0 + 330, "The forecast", "heap-lab", "middle", t0 + 0.5); }
    // 2 how dry the ground got: a block of peat, dried from the top
    { const x = 780, w = 340, H = 240, y = Y0 + 20; on(block(g, x, y, w, H, "peat", { depth: 16 }), tA - 0.2, null, { y: 14, in: 0.4 }); const dry = svgEl("rect", { x, y, width: w, height: H * 0.55, fill: "#B08A52" }, g); V.origin(dry, x + " " + y); tl.fromTo(dry, { scaleY: 0 }, { scaleY: 1, duration: 0.8, ease: "power2.out" }, tA); say(g, x + w / 2, Y0 + 330, "How dry the ground got", "heap-lab", "middle", tA); }
    // 3 how much burned: a heap of embers
    heap(g, 1520, Y0 + 262, 90, tB, 200); say(g, 1520, Y0 + 330, "How much burned", "heap-lab", "middle", tB);
    [[640, tA], [1230, tB]].forEach(([x, t]) => { const a = svgEl("path", { d: "M" + (x - 56) + " " + (Y0 + 130) + "H" + (x + 56) + "M" + (x + 40) + " " + (Y0 + 116) + "L" + (x + 58) + " " + (Y0 + 130) + "L" + (x + 40) + " " + (Y0 + 144), class: "chain-arrow" }, g); on(a, t - 0.1, null, { in: 0.3 }); const ck = T(g, x, Y0 + 104, "✓", "ok-mark", "middle"); on(ck, t + 0.3, null, { in: 0.3 }); });
    // within a season (data/checks/AN-3.json): one province's season, chosen by rule in visuals.py. Its daily fire detections draw; the
    // day its fires took off; the calendar's date and the best signal's date, each measured from it; the signal's gap folded over onto
    // the calendar's, the difference lit, and a week's ruler laid against it
    tag(m, "Within a season", "No signal both rose reliably ahead of a province's fires and dated their start at least a week better than the calendar<em>The calendar: simply guessing each province's usual date</em>", LX, 110, tW + 0.2, null, { w: 1400, cls: "amber" });
    { const A = D.an3, rg = layer(tW, t1), n = A.daily.length, cx0 = LX, cw = 1700, px = cw / (n - 1), xd = (iso) => cx0 + px * Math.round((Date.parse(iso) - Date.parse(A.from)) / 86400000), base = 540, H = 200, mxA = Math.max(...A.daily);
      const xO = xd(A.onset), xC = xd(A.calendar), xS = xd(A.signal), xF = xO + (xO - xS);
      const tR = tW + 0.3, tF = word("ahead.8", "fires", -0.2), tDt = word("ahead.8", "dated", -0.2), tSt = word("ahead.8", "start", -0.2), tLe = word("ahead.8", "least", -0.2), tWk = word("ahead.8", "week", -0.2), tCa = word("ahead.8", "calendar", -0.2);
      say(rg, LX, 282, "One province as an example: " + A.province + ", fire detections each day, " + dayMonth(A.from) + " to " + longDate(A.to), "small-c", "start", tW + 0.4);
      svgEl("line", { x1: cx0, x2: cx0 + cw, y1: base, y2: base, class: "tline" }, rg);
      ["Aug", "Sep", "Oct"].forEach((mo, i) => T(rg, xd(A.from.slice(0, 5) + String(8 + i).padStart(2, "0") + "-01") + 6, base + 32, mo, "mstrip-t"));
      const ptsA = A.daily.map((v, i) => (cx0 + i * px).toFixed(1) + " " + (base - 4 - (v / mxA) * H).toFixed(1)), rid = "an3-clip", rr = svgEl("rect", { x: cx0 - 2, y: base - H - 12, width: 0, height: H + 14 }, svgEl("clipPath", { id: rid }, DEFS));
      svgEl("path", { d: "M" + cx0 + " " + (base - 4) + "L" + ptsA.join("L") + "L" + (cx0 + cw) + " " + (base - 4) + "Z", class: "ridge", "clip-path": "url(#" + rid + ")" }, rg);
      tl.fromTo(rr, { attr: { width: 0 } }, { attr: { width: cw + 6 }, duration: 2.4, ease: "none", immediateRender: false }, tR);
      // the take-off: the first day its seven-day count passed its own usual high (the record's rule)
      const tk = svgEl("path", { d: "M" + xO + " " + (base - H - 20) + "V" + (base + 176), class: "tko" }, rg); V.draw(tk, tF, 0.5, "power1.out");
      say(rg, xO + 12, base - H - 2, "Fires took off: " + dayMonth(A.onset), "tko-lab", "start", tF + 0.2);
      // the calendar's date and the best signal's date, each a gap from the take-off
      const yC = base + 82, yS = base + 146;
      pop(svgEl("circle", { cx: xC, cy: base, r: 8, class: "wpin-dot" }, rg), tDt, { from: 0.3 }); say(rg, xC, base + 32, dayMonth(A.calendar), "wpin-d", "middle", tDt + 0.1);
      V.draw(svgEl("path", { d: "M" + xO + " " + yC + "H" + xC + "M" + xO + " " + (yC - 10) + "V" + (yC + 10) + "M" + xC + " " + (yC - 10) + "V" + (yC + 10), class: "brk" }, rg), tDt + 0.1, 0.6);
      say(rg, (xO + xC) / 2, yC - 12, "the calendar: " + A.err_cal + " days late", "brk-lab", "middle", tDt + 0.4);
      pop(svgEl("circle", { cx: xS, cy: base, r: 8, class: "sig-dot" }, rg), tSt, { from: 0.3 }); say(rg, xS + 12, base + 32, dayMonth(A.signal), "wpin-d sig", "start", tSt + 0.1);
      const sb = svgEl("g", {}, rg); svgEl("path", { d: "M" + xO + " " + yS + "H" + xS + "M" + xO + " " + (yS - 10) + "V" + (yS + 10) + "M" + xS + " " + (yS - 10) + "V" + (yS + 10), class: "brk sig" }, sb);
      on(sb, tSt + 0.1, null, { in: 0.35 }); V.origin(sb, xO + " " + yS);
      const sl = say(rg, (xO + xS) / 2, yS - 12, "the best signal: " + A.err_sig + " days early", "brk-lab sig", "middle", tSt + 0.4);
      // folded over onto the calendar's side: the difference is what the signal gained; a week is what it had to gain
      tl.to(sb, { scaleX: -1, duration: 0.5, ease: "power2.inOut" }, tLe); tl.to(sl, { attr: { x: (xO + xF) / 2 }, duration: 0.5, ease: "power2.inOut" }, tLe);
      const dbox = svgEl("rect", { x: Math.min(xF, xC), y: yC + 14, width: Math.abs(xC - xF), height: yS - yC - 28, rx: 4, class: "gain" }, rg); on(dbox, tLe + 0.5, null, { in: 0.3 });
      say(rg, Math.max(xF, xC) + 14, (yC + yS) / 2 + 9, (A.err_cal - A.err_sig) + " days better", "gap-lab hot", "start", tLe + 0.6);
      const wkR = block(rg, xF, yS + 22, F("an3_days") * px, 16, "", { tone: ["#FFE7C2", "#FFF4DE", "#C9B48E"], depth: 6 }); grow(wkR, xF, yS + 30, tWk, 0.5);
      say(rg, xF + F("an3_days") * px + 18, yS + 37, "a week: what it had to gain", "therm-reflab", "start", tWk + 0.3);
      tag(m, "", "Over " + F("an3_n") + " province-seasons, the best signal was about " + F("an3_gain").toFixed(1) + " days better than the calendar. Not a week", LX, 754, tCa, null, { w: 1600, cls: "amber" }); }
    src(t0, t1, "The study's own tests: forecasts and dryness from Copernicus (CC BY 4.0); fire from NASA FIRMS");
  }
  {
    const { t0, t1 } = inShort("ahead.9", { em: ["coming.", "not", "yet."], w: 840 });
    const g = layer(t0, t1, "cut"), x0 = 1130, y0 = 330, tY = word("ahead.9", "dry", -0.1), tN = word("ahead.9", "not", -0.1);
    on(block(g, x0, y0, 150, 110, "peat", { depth: 12 }), tY, null, { y: 12, in: 0.4 }); on(svgEl("rect", { x: x0, y: y0, width: 150, height: 56, fill: "#B08A52" }, g), tY + 0.2, null, { in: 0.4 });
    { const ck = T(g, x0 + 200, y0 + 70, "✓", "ok-mark", "middle"); on(ck, tY + 0.4, null, { in: 0.3 }); } say(g, x0 + 240, y0 + 66, "A dry year", "lbl3", "start", tY + 0.3);
    const yW = 560, cellW = 19; for (let d = 0; d < 7; d++) on(svgEl("rect", { x: x0 + d * cellW + 8, y: yW, width: cellW - 3, height: 70, rx: 3, class: "daycell" }, g), tN - 0.5 + d * 0.04, null, { in: 0.25 });
    { const ck = T(g, x0 + 200, yW + 48, "✕", "ok-mark", "middle"); ck.style.setProperty("fill", "#F26D5B"); on(ck, tN + 0.2, null, { in: 0.3 }); } say(g, x0 + 240, yW + 46, "Which week", "lbl3", "start", tN);
  }

  // ═════════════ 5 · who is burning? ═════════════
  {
    // Central Kalimantan at night, 2026's fire on it: the question people ask most
    const t0 = at("who.1", -0.5), t1 = at("who.2", -0.3);
    reliefOn(t0, Object.assign({}, NIGHT, KALI, { borders: 0.25, dim: 0.62, shiftX: 0.24 }));
    tl.set(RL.overlay, { k: 0 }, t0 - 0.05);
    tl.set(RL.sparks, { pts: SEA.y26.pts, n: SEA.y26.pts.length + 300, fallN: 300, h: 0.4, size: 0.012, color: FIRE, k: 0.85 }, t0 - 0.04);
    tl.fromTo(RL, { camAlt: 7.6 }, { camAlt: 6.6, duration: t1 - t0 + 0.6, ease: "sine.inOut", immediateRender: false }, t0);
    reliefOff(t1 + 0.15);
    svgEl("rect", { x: 0, y: 0, width: 1160, height: 1080, fill: "url(#pp-panel)" }, layer(t0, t1));
    const m = scene(t0, t1);
    ask(m, "Who is burning?", "Satellites cannot say.", LX, 150, word("who.1", "who", -0.2), word("who.1", "Satellites", -0.2), null, { cls: "hot", w: 800 });
    tag(m, "", "They show where land burned, not who lit the fire", LX, 340, word("who.1", "They", -0.2), null, { w: 720 });
    src(t0, t1, "2026's fire detections: NASA FIRMS · night lights: NASA Black Marble · relief: ETOPO 2022");
  }
  {
    // good at where: a burned patch and the detections' rings; then ten patches, nine with a mark close by
    const t0 = at("who.2", -0.3), t1 = at("who.3", -0.3), g = layer(t0, t1, "push"), m = scene(t0, t1, "push"), cx = 1320, cy = 480;
    const pts = []; for (let i = 0; i < 26; i++) { const a = (i / 26) * 2 * Math.PI, r = 250 + 70 * Math.sin(3 * a) + 40 * Math.cos(5 * a + 1) + (rnd() - 0.5) * 30; pts.push([cx + Math.cos(a) * r * 1.25, cy + Math.sin(a) * r * 0.8]); }
    const patch = svgEl("path", { d: poly(pts), class: "burn" }, g);
    tl.fromTo(patch, { autoAlpha: 0, scale: 0.9, transformOrigin: cx + "px " + cy + "px" }, { autoAlpha: 1, scale: 1, duration: 0.6 }, t0 + 0.1);
    for (let i = 0; i < 46; i++) { const a = rnd() * 2 * Math.PI, rr = Math.sqrt(rnd()) * 230, x = cx + Math.cos(a) * rr * 1.25, y = cy + Math.sin(a) * rr * 0.78, r = svgEl("circle", { cx: x, cy: y, r: 62, class: "kmring" }, g), d = svgEl("circle", { cx: x, cy: y, r: 5, class: "ember-dot" }, g);
      tl.fromTo(d, { autoAlpha: 0 }, { autoAlpha: 1, duration: 0.2 }, word("who.2", "burned", -0.2) + i * 0.03);
      tl.fromTo(r, { autoAlpha: 0, attr: { r: 6 } }, { autoAlpha: 1, attr: { r: 62 }, duration: 0.5, ease: "power2.out" }, word("who.2", "kilometre", -0.3) + i * 0.02); }
    hero(m, LX, 210, pc(F("pp4a")) + "%", { pre: "of the land that burned in 2019", sub: "lay within a kilometre of a fire detection", w: 620, color: "cy", size: 130 }, word("who.2", "88", -0.3), null);
    say(g, cx, 818, "Illustration of one burned area; the " + pc(F("pp4a")) + "% is the study's count over all of 2019's burned land", "credit-svg", "middle", t0 + 0.5);
    src(t0, t1, "Burned area 2019: Gaveau et al. 2021 (Sentinel-2), CC BY 4.0 · fire detections: NASA FIRMS");
  }
  {
    // canals and roads through peat: their one-kilometre bands cover most of the peat; the fire starts fall inside; the pull, on a dial
    const t0 = at("who.3", -0.3), t1 = at("who.5", -0.3), g = layer(t0, t1, "push"), m = scene(t0, t1, "push"), x0 = 940, y0 = 150, W = 880, H = 640, tB = word("who.4", "71", -0.6), tD = word("who.4", "84", -0.3);
    // the board in 3D: the peat, then its canals and roads drawn on (on "canals"), then their one-kilometre bands (on "71"); the fires'
    // starts rise from it as columns of light on "84": the same 40 the 2D illustration had (the same draws), 34 of them within a
    // kilometre; the camera comes down low among them, then back up over the bands
    say(g, LX, 760, "Illustration, to scale. Pale bands: within a kilometre", "small-c", "start", tB + 0.2); say(g, LX, 794, "Columns of light: where fires started", "small-c", "start", tD + 0.4);
    const CB = [[[960, 240], [1160, 220], [1360, 280], [1800, 230]], [[1000, 150], [1040, 340], [1020, 580], [1080, 790]], [[960, 530], [1200, 550], [1500, 480], [1800, 570]], [[1500, 150], [1460, 340], [1540, 580], [1480, 790]], [[1180, 150], [1250, 300], [1240, 430], [1300, 530]]], PTS = CB.flatMap((q) => Array.from({ length: 61 }, (_, i) => V.bez(q, i / 60))), far = (x, y) => Math.min(...PTS.map(([a, b]) => Math.hypot(x - a, y - b)));
    const starts = []; for (let i = 0; i < 40; i++) { const near = i % 20 < 17; let x, y; do { x = 960 + rnd() * 840; y = 170 + rnd() * 600; } while (near ? far(x, y) > 70 : far(x, y) < 84); starts.push([x, y]); }   // 34 of 40 inside the bands: 85 of every 100
    const BW = 8.8, BH = 6.4, toB = ([x, y]) => [((x - x0) / W - 0.5) * BW, ((y - y0) / H - 0.5) * BH], tCn = word("who.3", "canals", -0.2);
    const B1 = addU({ kind: "photo", a: "t-board-0", b: "t-board-a", wipe: 0, x: 0, y: 0.13, z: BH / 2 + 0.14, w: BW, h: BH, tilt: 90, on: 1, bright: 1.05 }, t0, tB);
    const B2 = addU({ kind: "photo", a: "t-board-a", b: "t-board-b", wipe: 0, x: 0, y: 0.13, z: BH / 2 + 0.14, w: BW, h: BH, tilt: 90, on: 1, bright: 1.05 }, tB, t1 + 0.1);
    tl.to(B1, { wipe: 1, duration: 1.4, ease: "power1.inOut" }, tCn);
    tl.to(B2, { wipe: 1, duration: 1.2, ease: "power1.inOut" }, tB + 0.05);
    const STs = addU({ kind: "bars", bars: starts.map((q) => { const [x, z] = toB(q); return { x, z, w: 0.09, d: 0.09, h: 0.85, style: "rkAmber", grow: 0, laser: true, zap: 0 }; }) }, t0, t1 + 0.1);
    STs.bars.forEach((b, i) => { const t = tD + i * 0.035; tl.to(b, { grow: 1, duration: 0.5, ease: "power2.out" }, t); zap3(b, t, 0.5); });
    shot(t0, t1, { tx: 0, ty: 0, tz: 0.2, dist: 19, az: -14, el: 56, shiftX: 0.2, shiftY: 0.0 }, { fin: 0.6, fout: 0.45 });
    move(t0, tCn + 1.6 - t0, { az: -6, el: 50, dist: 18 });
    move(tD - 0.3, 2.6, { az: 22, el: 24, dist: 19.5, ty: 0.5 });
    move(tB - 0.2, Math.max(1, t1 - tB - 0.4), { az: 6, el: 50, dist: 19.5, ty: 0 });
    tag(m, "", "<span class='s-canal'>Canals</span> and <span class='s-road'>roads</span> on the peat", LX, 150, t0 + 0.3, null, { w: 720 });
    const HG = 92, Y1 = 330, Y2 = 540, KK = 640;
    tag(m, "", "Burned peat, in fires that started within a kilometre of one", LX, Y1 - 44, tD, null, { w: 760, cls: "small-tag" });
    hb(g, LX, Y1, KK * F("pp3_s_lo"), HG - 34, "fire", tD + 0.1, 0.9); hb(g, LX + KK * F("pp3_s_lo"), Y1, KK * (F("pp3_s_hi") - F("pp3_s_lo")), HG - 34, "range coral", tD + 0.9, 0.3, { plain: true });
    say(g, LX + KK * F("pp3_s_hi") + 24, Y1 + 42, pc(F("pp3_s_lo")) + " to " + pc(F("pp3_s_hi")) + "%", "mid amber", "start", tD + 0.8);
    tag(m, "", "All peat within a kilometre of one, burned or not", LX, Y2 - 44, tB + 0.2, null, { w: 760, cls: "small-tag" });
    hb(g, LX, Y2, KK * F("pp3_a"), HG - 34, "land", tB + 0.3, 0.9);
    say(g, LX + KK * F("pp3_a") + 24, Y2 + 42, pc(F("pp3_a")) + "%", "mid", "start", tB + 1.0);
    tag(m, "", "It lies that close anyway", LX, Y2 + 80, word("who.4", "lies", -0.2), null, { w: 700 });
    tag(m, "", "<span class='xmark'>✕</span>This test failed its mark", LX, Y2 + 132, word("who.4", "close", -0.1), null, { w: 700, cls: "verdict" });   // (the voice leaves it out: said on screen)
    src(t0, t1, "Illustration · canals: Dadap et al. 2021, 2017 imagery (CC BY 3.0) · roads: © OpenStreetMap, ODbL, October 2026 · both used for every season · starts: Global Fire Atlas (Andela et al.), CC BY 4.0, and first detections");
  }
  {
    // two ways of placing one fire's start: two pins about 1.2 km apart
    const t0 = at("who.5", -0.3), t1 = at("who.6", -0.3), g = layer(t0, t1, "push"), m = scene(t0, t1, "push"), y = 530, xa = 1110, k = 340;
    svgEl("rect", { x: 930, y: 210, width: 880, height: 530, rx: 20, class: "burn soft" }, g);
    const dx = k * F("pp4b_km"), p1 = svgEl("g", { transform: "translate(" + xa + " " + y + ") scale(1.7)" }, g), p2 = svgEl("g", { transform: "translate(" + (xa + dx) + " " + y + ") scale(1.7)" }, g);
    [p1, p2].forEach((p, i) => { svgEl("path", { d: "M0 0C-16 -22 -22 -34 -22 -46A22 22 0 0 1 22 -46C22 -34 16 -22 0 0Z", class: i ? "pin-b" : "pin-a" }, p); pop(p, word("who.5", "two", -0.1) + i * 0.4, { from: 0.3 }); });
    const gap = svgEl("path", { d: "M" + xa + " " + (y + 26) + "H" + (xa + dx), class: "gap-line" }, g); draw(gap, word("who.5", "1.2", -0.4), 0.6);
    say(g, xa + dx / 2, y + 70, "about " + F("pp4b_km").toFixed(1) + " km", "gap-lab", "middle", word("who.5", "1.2", -0.2));
    say(g, xa, y - 112, "a published fire atlas", "pin-lab", "middle", word("who.5", "two", 0.2)); say(g, xa + dx, y - 112, "the first satellite detection", "pin-lab", "middle", word("who.5", "two", 0.5));
    headline(m, "Two ways of placing one fire's start", LX, 150, { w: 700, size: 56, step: 0.05 }, t0 + 0.2, null);
    tag(m, "", "So where a fire began is known only roughly<em>A start here: the first time a fire was seen, not when it was lit</em>", LX, 380, word("who.5", "So", -0.2), null, { w: 680, cls: "amber" });
    src(t0, t1, "Global Fire Atlas (Andela et al.), CC BY 4.0, against first detections, NASA FIRMS · illustration; the distance is to scale");
  }
  {
    // production forest: its share of the land; an even share of the fire would match it; it held more. Then the other kinds of land, then the stamp
    const t0 = at("who.6", -0.3), t8 = at("who.7", -0.3), t1 = at("who.9", -0.3), g = layer(t0, t8, "push"), m = scene(t0, t8, "push"), X0 = LX, KK = 3000, H1 = 74, Y1 = 380, Y2 = 590;
    const tC = word("who.6", "covers", -0.3), tI = word("who.6", "If", -0.2), tH = word("who.6", "held", -0.2);
    on(box(m, "q-chip", LENS("#9fdbe8") + "<span>On what kind of land?</span>", LX, 100), t0 + 0.15, null, { y: 10, in: 0.35 });
    headline(m, "Fire fell hardest on *state production forest*", LX, 176, { w: 1500, size: 52, accent: "#FF9A4A", step: 0.05 }, word("who.6", "Fire", -0.2), null);
    tag(m, "", "<em>Land the state sets aside for timber, or to convert. \"Hardest\" among the kinds on the forestry and oil-palm maps. The extra fire is on its peat: on other soil it held less than its share</em>", LX, 250, word("who.6", "state", 0.2), null, { w: 1500 });
    [Y1, Y2].forEach((y) => on(block(g, X0, y, 1500, H1, "track"), t0 + 0.3, null, { in: 0.4 }));
    tag(m, "", "Its share of the land in the study", X0, Y1 - 44, t0 + 0.4, null, { w: 760, cls: "small-tag" });
    hb(g, X0, Y1, KK * F("prod_land"), H1, "land", tC + 0.1, 0.9);
    say(g, X0 + KK * F("prod_land") + 36, Y1 + 52, pc(F("prod_land")) + "%", "huge", "start", tC + 0.8);
    tag(m, "", "Its share of the fire detections", X0, Y2 - 44, t0 + 0.5, null, { w: 760, cls: "small-tag" });
    const dashX = X0 + KK * F("prod_land");
    on(block(g, X0, Y2, KK * F("prod_land"), H1, "track"), tI, tH + 0.5, { in: 0.4 });
    hb(g, X0, Y2, KK * F("prod_fire"), H1, "fire", tH, 1.0);
    const dl = svgEl("line", { x1: dashX, x2: dashX, y1: Y2 - 30, y2: Y2 + H1 + 28, class: "dashline" }, g); on(dl, tI + 0.1, null, { in: 0.3 });
    say(g, dashX + 12, Y2 + H1 + 46, "if fire fell evenly: " + pc(F("prod_land")) + "%", "therm-reflab", "start", tI + 0.3);
    say(g, X0 + KK * F("prod_fire") + 36, Y2 + 52, pc(F("prod_fire")) + "%", "huge amber", "start", word("who.6", "40", -0.1));
    src(t0, t8, "Fire detections 2012–2026: NASA FIRMS · state forest: Kementerian Kehutanan, SIGAP (June 2026) · totals for the whole study");
    // the other kinds: pairs of bars, grey for land, ember for fire detections
    const g2 = layer(t8, t1, "push"), m2 = scene(t8, t1, "push"), kinds = [["palm_big", "Looks like large oil-palm plantations", "oil"], ["palm_small", "Looks like small oil-palm farms", "small"], ["cons", "Conservation and protection forest", "conservation"]], K2 = 2100, xx = 900, yy0 = 190, dy = 190;
    headline(m2, "Less fire than *their share of the land*", LX, 118, { w: 680, size: 52, accent: "#8FE0A8", step: 0.05 }, t8 + 0.2, at("who.8", -0.2));
    tag(m2, "", "<i class='k-land'></i> share of the land &nbsp; <i class='k-fire'></i> share of the fire detections", LX, 300, t8 + 0.3, at("who.8", -0.2), { w: 700, cls: "small-tag" });
    tag(m2, "", "<em>On its own peat, conservation and protection forest held about " + Math.round(D.land_peat.cons_peat[1]) + " times its share of the land</em>", LX, 350, word("who.7", "conservation", -0.2), at("who.8", -0.2), { w: 700 });
    kinds.forEach(([k, name, w], i) => { const y = yy0 + i * dy, t = word("who.7", w, -0.3);
      say(g2, xx, y - 26, name, "land-name", "start", t);
      hb(g2, xx, y, K2 * F(k + "_land"), 34, "land", t + 0.05, 0.7, { sparks: 2 }); hb(g2, xx, y + 54, K2 * F(k + "_fire"), 34, "fire", t + 0.45, 0.7, { sparks: 2 });
      say(g2, xx + K2 * F(k + "_land") + 20, y + 26, pc(F(k + "_land")) + "%", "land-num", "start", t + 0.6); say(g2, xx + K2 * F(k + "_fire") + 20, y + 80, pc(F(k + "_fire")) + "%", "land-num fire", "start", t + 1.0); });
    const tP = at("who.8", -0.2);
    headline(m2, "The maps show where palm grows, *not who holds a permit*", LX, 118, { w: 680, size: 46, accent: HOT, step: 0.05 }, tP + 0.1, null);
    tag(m2, "", "<em>And state forest can hold companies' permits: the public maps can't separate them</em>", LX, 268, tP + 0.4, null, { w: 680 });
    tag(m2, "", "More fire blames no one. Less fire clears no one", LX, 690, word("who.8", "whose", -0.2), null, { w: 700, cls: "amber" });
    const st = box(m2, "stamp-where", "where fire fell<br><small>not on whose land</small>", LX + 30, 420, 620);
    tl.fromTo(st, { autoAlpha: 0, scale: 1.6, rotation: -10 }, { autoAlpha: 1, scale: 1, rotation: -6, duration: 0.35, ease: "back.out(1.6)" }, word("who.8", "So", -0.1));
    src(t8, t1, "Fire detections 2012–2026: NASA FIRMS · oil palm: Descals et al. 2021 and 2024, CC BY 4.0 · state forest: SIGAP · totals for the whole study");
  }
  {
    const { t0, t1, m } = inShort("who.9", { em: ["where", "kind", "Not", "who"], w: 840, accent: "#7FE9FF" });
    const g = layer(t0, t1, "cut");
    const lab = (y, txt, ok, t, draw0) => { const ic = svgEl("g", {}, g); draw0(ic, 1120, y - 12); on(ic, t, null, { in: 0.3 }); const i = T(g, 1200, y, ok ? "✓" : "✕", "ok-mark", "middle"); if (!ok) i.style.setProperty("fill", "#F26D5B"); on(i, t, null, { in: 0.3 }); say(g, 1246, y - 2, txt, "lbl3", "start", t); };
    lab(350, "Where fire falls", true, word("who.9", "where", -0.1), (q, x, y) => { svgEl("circle", { cx: x, cy: y, r: 30, class: "kmring" }, q); svgEl("circle", { cx: x, cy: y, r: 7, class: "ember-dot" }, q); });
    lab(450, "What kind of land", true, word("who.9", "kind", -0.1), (q, x, y) => { block(q, x - 30, y - 18, 56, 36, "earth", { depth: 8 }); });
    lab(550, "Who lit it", false, word("who.9", "Not", -0.1), (q, x, y) => { svgEl("path", { d: "M" + x + " " + (y + 28) + "C" + (x - 13) + " " + (y + 8) + " " + (x - 18) + " " + (y - 2) + " " + (x - 18) + " " + (y - 12) + "A18 18 0 0 1 " + (x + 18) + " " + (y - 12) + "C" + (x + 18) + " " + (y - 2) + " " + (x + 13) + " " + (y + 8) + " " + x + " " + (y + 28) + "Z", fill: "none", stroke: "#8DA2B6", "stroke-width": 3, "stroke-dasharray": "5 5" }, q); });
    void m;
  }
