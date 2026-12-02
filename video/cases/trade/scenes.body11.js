  // ═════════════ 11 · The answer ═════════════
  // (DIRECTION.md section 3, chapter 11.) close.1: the quay at dusk and the search box with the title question. close.2: both decks
  // from above, the 38 and the 44 lit and named, the lane to China. close.3: the mast and the plaque of the question with the page's
  // words; the lamps as they were left; the balance and the rack behind; no lamp for the question itself. close.4: the fifth lamp
  // dark; four grey outlines named as they are said. close.5: the hopeful fact: 39, then 84 clear tanks of a hundred. close.6: the
  // look-up, from the Earth. close.7: the end card. Nothing cheers.
  {
    const c0 = BEG("close"), c1 = at("close.1"), c2 = at("close.2"), c3 = at("close.3"), c4 = at("close.4"), c5 = at("close.5"), c6 = at("close.6"), c7 = at("close.7"), cEnd = END("close");
    const plaque = (lines, x, z, t0, t1, d, o) => { const w = 0.238 * d; return board(lines, Object.assign({ x, y: QT + 0.05 + w / 10.4, z, w, h: w / 5.2, depth: 0.05, tilt: 6, bg: "#0E1A24", fg: "#DCE6EF" }, o || {}), t0, t1); };
    chapKick("close", c1 + 1.6);
    const XC = F("x_containers"), MC = F("m_containers");
    // ── close.1: the quay at dusk, both ships lit; the search box ──
    tl.set(QS.shipL, { x: 0 }, c0 - 0.5); tl.set(QS.shipR, { x: 0 }, c0 - 0.4); tl.set(QS.crane.R, { dx: 22 - CRX.R }, c0 - 0.2); tl.set(QS.crane.L, { dx: 26 - CRX.L }, c0 - 0.2); tl.to(QS, { wdoor: 0, duration: 0.3 }, c0); paint("R", 0, 100, { vis: 1, dark: 0, tone: 0.2, open: 0, cargo: CG.none }, c0 - 0.4, 0.05); paint("L", 0, 100, { vis: 1, dark: 0, tone: 0.2, open: 0, cargo: CG.none }, c0 - 0.4, 0.05);
    tl.set(PQ, { shed: 0 }, c0 + 0.2);
    camU(c0 - 0.2, 2.6, { tx: 0.6, ty: 1.6, tz: -0.6, dist: 27, az: 2, el: 8.5, shiftX: 0.27, shiftY: -0.04 }, "power2.inOut");
    camU(c0 + 2.6, c2 - c0 - 2.8, { az: -2, dist: 26, shiftX: 0.27 }, "sine.inOut");
    tl.to(U, { night: 0.62, duration: 0.8 }, c0);
    const mq = scene(c1 - 0.4, c2 - 0.1, "cut"), bq = box(mq, "sask recap", "", LX, 130, 1090);
    bq.style.setProperty("--k", (29 / 42).toFixed(4));
    el("div", "sask-lab", bq, "<i></i><span>What people ask</span>");
    el("div", "sask-q", el("div", "sask-bar", bq, LENS("#d8d0c2"))).textContent = curly(F("title"));
    tl.fromTo(bq, { autoAlpha: 0, y: 18 }, { autoAlpha: 1, y: 0, duration: 0.5, ease: "power3.out" }, c1 - 0.3); tl.to(bq, { autoAlpha: 0, duration: 0.4 }, c2 - 0.5);
    // ── close.2: both decks from above, lit and named, the lane to China ──
    const XB = [[0, XC[0]], [XC[0], XC[0] + XC[1]], [XC[0] + XC[1], XC[0] + XC[1] + XC[2]]], MB = [[0, MC[0]], [MC[0], MC[0] + MC[1]], [MC[0] + MC[1], MC[0] + MC[1] + MC[2]]];
    const tFu = wx("close.2", "fuels,", -0.2, 1), tPa = wx("close.2", "palm", -0.2), tSt = wx("close.2", "steel.", -0.2), tBu = wx("close.2", "buys", -0.3), tCh = wx("close.2", "China", -0.2);
    tl.to([QS.shipL, QS.shipR], { lights: 0.12, duration: 0.6 }, c2 - 0.2); tl.to(QS, { bloomK: 0.34, duration: 0.6 }, c2 - 0.2); tl.to(QS, { bloomK: 0.7, duration: 0.8 }, c3 - 0.2);
    camU(c2 - 0.6, 1.8, { tx: 0, ty: 0.8, tz: 5.5, dist: 30.2, az: 0, el: 87, shiftX: 0, shiftY: 0 }, "power2.inOut");
    camU(c2 + 1.2, c3 - c2 - 1.7, { dist: 29.4, az: 0, tz: 5.2 }, "sine.inOut");
    const kinds = [[CG.coal, CG.palm, CG.coils], [CG.tanks, CG.machines, CG.screens]];
    XB.forEach((b, k) => paint("L", b[0], b[1], { cargo: kinds[0][k], tone: 1, open: 1, dark: 0 }, [tFu, tPa, tSt][k], 0.5));
    MB.forEach((b, k) => paint("R", b[0], b[1], { cargo: kinds[1][k], tone: 1, open: 1, dark: 0 }, tBu + 0.3 + k * 0.55, 0.5));
    const midS = (side) => (a, b) => { let x = 0, z = 0; for (let s = a; s < b; s++) { const p = slotW(side, s); x += p[0]; z += p[2]; } return [x / (b - a), DECKY + CHT + 0.15, z / (b - a)]; };
    // (each name under the ship, a line from it to its own block)
    const pickS = (b, bay) => { let best = b[0]; for (let q = b[0]; q < b[1]; q++) if (Math.abs(q % 10 - bay) < Math.abs(best % 10 - bay)) best = q; return best; };
    const nmB = (side, nm, b, bay, t, w, cls) => { const P = slotW(side, pickS(b, bay)), dy = (SHZ + 2.85 - P[2]) * 66; lab3(leader(-w / 2, dy, w / 2, 6), P[0], DECKY + CHT + 0.1, P[2], t, c3 - 0.3, "nmx nw", { w, dx: -w / 2, dy }); lab3("<span class=\"pl\">" + nm + "</span>", P[0], 0.1, SHZ + 3.0, t, c3 - 0.3, cls + " nmx nw t28", { w: { fuels: 108, "palm oil": 140, steel: 106, machines: 158, electronics: 190 }[nm], dy: 0 }); };
    ["fuels", "palm oil", "steel"].forEach((nm, k) => nmB("L", nm, XB[k], [1, 5, 8][k], [tFu, tPa, tSt][k] + 0.3, 130, "warm plb"));
    ["fuels", "machines", "electronics"].forEach((nm, k) => nmB("R", nm, MB[k], [8, 5, 1][k], tBu + 0.6 + k * 0.55, 136, "blue plb"));
    lab3("<b>" + Math.round(F("x_three_pct")) + "% of exports</b>", -SHX, 0.1, SHZ + 4.7, tSt + 0.4, c3 - 0.3, "warm up plate nw t28", { w: 300, dy: 0 });
    lab3("<b>" + Math.round(F("m_three_pct")) + "% of imports</b>", SHX, 0.1, SHZ + 4.7, tBu + 2.0, c3 - 0.3, "blue up plate nw t28", { w: 300, dy: 0 });
    tl.to(QS, { lane: 1, duration: 1.0 }, tCh - 0.4); tl.to(QS, { lane: 0, duration: 0.8 }, c3 + 0.2);
    lab3("China", 0, 0.05, 8.35, tCh, c3 - 0.2, "nm plate nw t28", { w: 150, dy: 4 });
    credit(c2 + 0.3, c3 - 0.2, F("page_bps") + " · customs records");
    // ── close.3: the mast, the question's plaque, the lamps as they were left; the balance and the rack behind ──
    // (the balance, the rack of hats back while the camera is above the decks; the lamps keep their light)
    tl.set(NK, { bal: 1, tilt: 0.24 * Math.log(F("r_2025")) / Math.log(4), oreL: 1, oreK: F("ore_mt_2025") / F("ore_mt_2023"), prodR: 1, yp: 0, rack: 1, hats: F("jobs_hats")[1], grey: 0 }, c2 + 2.4);
    tl.to(QS.shipR, { x: 7, duration: 2.0, ease: "sine.inOut" }, c3 - 0.5); tl.to(QS.shipL, { x: -5, duration: 2.0, ease: "sine.inOut" }, c3 - 0.5); tl.set(QS, { clk: 0 }, c3 + 0.9);      // (both ships draw off along the quay: neither bridge stands before the balance or the rack)
    tl.to([QS.shipL, QS.shipR], { lights: 0.35, duration: 1.0 }, c3 + 0.2);                // (their lamps low: no flare beside the mast)
    // (a small board to one side keeps the question and its scope once they have been said; no word on it is being said while it stands)
    tl.to(PQ, { sign: 1, duration: 0.9, ease: "power2.out" }, wx("close.3", "After", 0)); tl.to(PQ, { sign2: 1, duration: 0.5 }, wx("close.4", "So", -0.1)); tl.to(PQ, { sign: 0, duration: 0.4 }, c5 - 0.2);      // (then the study's own limit, to the line's end)
    // (each lamp's words as the line reaches what it answers)
    const L3 = ['<span class="w">mostly more nickel</span>', 'worth more than the ore: <span class="y">yes</span><br>by how much: <span class="fr">uncertain</span>', 'batteries: <span class="y">yes</span>', 'jobs in the survey: <span class="y">yes</span>'];
    const tL3 = [wx("close.3", "answer", 0.1), wx("close.3", "worth", -0.1), wx("close.3", "Factory", -0.9), wx("close.3", "jobs", -0.1)];
    L3.forEach((h, i) => { const w = [300, 420, 240, 340][i]; lab3(h, ...LAMPP(i), tL3[i], c4 + 3, "lampans right plate nw t28", { w, dx: -(w + [52, 70, 52, 52][i]), dy: [-22, -34, -22, -22][i] }); });
    // (down the mast, lamp by lamp, as each answer is said; then west, the rack of hats behind)
    camU(c3 - 0.4, 2.2, { tx: 1.4, ty: 4.5, tz: -2.2, dist: 14.6, az: 4, el: 5, shiftX: 0, shiftY: 0 }, "power2.inOut");
    camU(c3 + 1.9, tL3[1] - c3 - 2.4, { dist: 13.8 }, "sine.inOut");
    camU(tL3[1] - 0.6, 2.4, { tx: 1.0, ty: 3.9, dist: 14.4, az: 0 }, "sine.inOut");
    camU(tL3[2] - 0.8, 2.6, { tx: -1.2, ty: 3.35, dist: 14.8, az: -6 }, "sine.inOut");
    camU(tL3[2] + 1.9, c4 - tL3[2] - 2.4, { tx: -2.0, dist: 14.2 }, "sine.inOut");
    tag(scene(tL3[3], c5, "cut"), "", "all manufacturing, not only nickel plants · " + F("jobs_y0") + " to " + F("jobs_y1"), 1330, 736, tL3[3] + 0.4, c4 + 3, { cls: "plate t28", w: 500 });
    // ── close.4: the fifth lamp dark; four grey outlines named as they are said ──
    lab3('profits: <span class="g">not tested</span>', ...LAMPP(4), c4 + 0.4, c5 - 0.2, "lampans right plate nw t28", { w: 300, dx: -352, dy: -22 });
    camU(c4 - 0.2, 2.2, { tx: 0.8, ty: 2.75, tz: -2.2, dist: 17.2, az: -3, el: 6 }, "power2.inOut");
    camU(c4 + 2.2, c5 - c4 - 2.8, { az: 5, tx: 1.1, dist: 15.4 }, "sine.inOut");
    const N4 = [["costs paid<br>inside Indonesia", "Costs"], ["taxes<br>forgone", "taxes"], ["pollution", "pollution"], ["health", "health"]];
    N4.forEach(([nm, w], k) => { const t = wx("close.4", w === "Costs" ? "Costs" : w, -0.1); tl.to(PQ.out4, { [k]: 1, duration: 0.6 }, t); lab3("<b>" + nm + "</b>", -0.1 + k * 1.95, QT + 0.55, -2.1, t, c5 - 0.2, "nm plate nw t28", { w: w === "Costs" ? 290 : 190, dy: 28 }); });
    lab3("not counted here", 2.8, QT + 1.3, -2.4, wx("close.4", "counted.", -0.1), c5 - 0.2, "up plate nw t28", { w: 270, dy: -8 });
    // ── close.5: the hopeful fact: 39, then 84 of a hundred tanks, the light warming; the drums roll to the ship ──
    const WH = F("palm_tanks").IDN, tW = wx("close.5", "39", -0.2), tR = wx("close.5", "84", -0.4);
    tl.set(NK, { bal: 0, rack: 0 }, c5 + 0.4); tl.set(PQ.poles, { 2: 0, 3: 0 }, c4 + 2); tl.set(QS.crane.R, { dx: 22 - CRX.R }, c4 + 2); [0, 1, 2, 3].forEach((k) => tl.set(PQ.out4, { [k]: 0 }, c5 + 0.6));
    tl.set(PQ, { twM: 0, nI: WH[0], rise: 0 }, c5 - 0.1); tl.to(PQ, { tw: 1, duration: 0.6 }, c5 + 0.2); tl.set(PQ, { sign2: 0 }, c5 + 0.4);
    // (the arriving ship leaves; the leaving ship draws along the quay to the tanks: the refined drums roll to it)
    tl.to(QS.shipR, { x: 60, duration: 2.0, ease: "power1.in" }, c5 - 1.0); tl.to(QS.shipL, { x: 1, duration: 2.6, ease: "sine.inOut" }, c5 - 0.2); tl.to(QS.shipL, { lights: 0.3, duration: 1.0 }, c5);
    camU(c5 - 0.3, 2.0, { tx: 10.0, ty: 2.7, tz: -4.6, dist: 13, az: 2, el: 7, shiftX: 0, shiftY: 0 }, "power2.inOut");
    camU(c5 + 1.8, c6 - c5 - 2.4, { az: -6, dist: 12.9 }, "sine.inOut");
    tl.to(PQ, { warm: 0.22, duration: 2.4, ease: "sine.inOut" }, c5 + 0.6); tl.to(PQ, { warm: 0, duration: 0.6 }, c6 - 0.3);      // (the light warms on the tanks)
    tl.to(PQ, { nI: WH[2], duration: 2.0, ease: "none" }, tR); tl.to(PQ, { rise: 1, duration: 1.5 }, tR);
    run(PQ, "roll", tR, c6);
    lab3("<small>" + F("palm_w0_from") + "–" + F("palm_w0_to") + "</small><b>" + WH[0] + "%</b>", TWX[0] - 1.1, QT + 4.2, TWZ, tW, tR + 0.2, "up plate nw t28", { w: 190, dy: -8 });
    lab3("<small>" + F("palm_last_from") + "–" + F("palm_last_to") + "</small><b>" + WH[2] + "%</b>", TWX[0] + 1.0, QT + 4.2, TWZ, tR + 0.6, c6 - 0.2, "warm up plate nw t28", { w: 190, dy: -8 });
    tag(scene(c5, c6, "cut"), "refined oil", "share of palm oil exports, by weight", LX, 150, c5 + 1.0, c6 - 0.3, { w: 520, cls: "t28" });
    credit(tW, c6 - 0.2, "palm oil exports by weight: CEPII, BACI", { x: RX, anchor: "end" });
    // ── close.6: from the Earth: the look-up ──
    const tUp = c6 - 0.9, tS6 = c6 + 0.1;
    camU(tUp, tS6 - tUp + 0.1, { tx: 4, ty: 1.0, tz: -4, dist: 46, az: 0, el: 86 }, "power2.in");
    veilLight(tS6, { k: 0.8, in: 0.3, out: 0.5 });
    tl.set(U, { on: 0 }, tS6);
    tl.set(SP, { on: 1, rot: 0, chase: 0, lookR: 0, shiftX: 0.29, shiftY: 0, fov: 32, sunLon: 116, sunLat: 6, clouds: 0.4, camLon: 114, camLat: 4, camDist: 2.2 }, tS6);
    Object.assign(GS, { year: F("year"), nX: 0, nM: 0 }); tl.set(GS, { dim: 0, drop: 0, stars: 1, earth: 1, rise: 0, nodes: 0, lift: 0, morph: 0, threads: 0, lanes: 0, buy: 0, deck: 0, nX: 0, nM: 0 }, tS6 + 0.02);
    space(tS6 + 0.05, 1.6, { camLon: 116, camLat: 13, camDist: 3.3 }, "power2.out"); space(tS6 + 1.8, c7 - tS6 - 2.2, { camLon: 118, camDist: 3.25 }, "sine.inOut");
    // (the Earth at the right, shiftX 0.29; the dark space at the left for the rest)
    // (the sold deck, one product group lit; one partner's lane; the nickel products month by month; a tag beside the last month's bar)
    tl.set(GS, { only: 1, thin: 0.22, hN: 0 }, tS6 + 0.02); tl.to(GS, { hDeck: 1, duration: 0.5 }, tS6 + 0.3); tl.to(GS, { hN: XC[0], duration: 0.6, ease: "none" }, wx("close.6", "product", -0.2));
    tl.to(GS, { lanes: 1, duration: 0.8 }, wx("close.6", "partner,", -0.2)); tl.to(GS, { buy: 1, duration: 0.8 }, wx("close.6", "partner,", 0.1));
    const tMo = wx("close.6", "nickel", -0.2), tCl = wx("close.6", "claim", -0.2), NM = F("nickel_months"), LM = NM[NM.length - 1];
    tl.to(GS, { hBars: 1, duration: 1.5, ease: "none" }, tMo); tl.to(GS, { hTag: 1, duration: 0.6, ease: "power2.in" }, tCl);
    const m6 = scene(tS6, c7 + 0.6, "cut"), t6 = (html, x, y, t, w) => on(box(m6, "pic-tag h6", html, x, y, w), t, c7 - 0.3, { y: 8, in: 0.35 });
    t6("<small>any product group</small>here fuels, " + p1(F("x_top1_pct")) + "% of exports", 94, 128, wx("close.6", "product", -0.1), 560);
    globeLab("<b style=\"color:#F3E9D6\">any partner</b><em>here China</em>", D.laneEnds.china[0], D.laneEnds.china[1], wx("close.6", "partner,", 0), c7 - 0.3, { cls: "nodot", w: 220, dx: 24, dy: -30, alt: 60 });
    t6("<small>nickel products without ore, by month</small>" + ym(NM[0].m) + " to " + ym(LM.m) + ", US$", 94, 806, tMo + 0.2, 620);
    t6("<small>beside the record</small>" + ym(LM.m) + ":<br>US$" + (LM.usd / 1e9).toFixed(2) + " billion", 640, 440, tCl + 0.5, 260);
    credit(tS6 + 0.6, c7 - 0.5, "Earth: NASA Blue Marble · " + F("page_bps") + " · customs records", { x: RX, anchor: "end" });
    // ── close.7: the end card ──
    tl.set(SP, { on: 0 }, c7 - 0.35); tl.set(GS, { deck: 0, lanes: 0, buy: 0, hDeck: 0, hBars: 0, hTag: 0 }, c7 - 0.3);
    const eC = V.endCard(c7 - 0.4, { tagline: "", asof: false, credits: '<span class="bpsn">' + D.bpsNotice + "</span>" + D.endCredits });
    tl.to(SUBSCRIM, { autoAlpha: 0, duration: 0.4 }, c7 - 0.4); V.nosub("close.7");
    on(box(eC, "asof-end made", MADE, 116, 640, 1700), c7 + 0.6, null, { y: 8 });
    on(box(eC, "asof-end made", "not covered: who owns the smelters, foreign workers, state revenue, other minerals", 116, 690, 1700), c7 + 0.9, null, { y: 8 });
  }
