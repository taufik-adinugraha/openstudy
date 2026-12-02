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
    camU(c2 - 0.6, 1.8, { tx: 0, ty: 0.8, tz: 3.8, dist: 31, az: 0, el: 86, shiftX: 0, shiftY: 0 }, "power2.inOut");
    camU(c2 + 1.2, c3 - c2 - 1.7, { dist: 30, az: 1.5, el: 84 }, "sine.inOut");
    const kinds = [[CG.coal, CG.palm, CG.coils], [CG.tanks, CG.machines, CG.screens]];
    XB.forEach((b, k) => paint("L", b[0], b[1], { cargo: kinds[0][k], tone: 1, open: 1, dark: 0 }, [tFu, tPa, tSt][k], 0.5));
    MB.forEach((b, k) => paint("R", b[0], b[1], { cargo: kinds[1][k], tone: 1, open: 1, dark: 0 }, tBu + 0.3 + k * 0.55, 0.5));
    const midS = (side) => (a, b) => { let x = 0, z = 0; for (let s = a; s < b; s++) { const p = slotW(side, s); x += p[0]; z += p[2]; } return [x / (b - a), DECKY + CHT + 0.15, z / (b - a)]; };
    ["fuels", "palm oil", "steel"].forEach((nm, k) => lab3(nm, -SHX + (k - 1) * 2.4, 0.1, SHZ + 2.3, [tFu, tPa, tSt][k] + 0.3, c3 - 0.3, "warm nmx plate nw", { w: 130, dy: -14 }));
    ["fuels", "machines", "electronics"].forEach((nm, k) => lab3(nm, SHX + (k - 1) * 2.4, 0.1, SHZ + 2.3, tBu + 0.6 + k * 0.55, c3 - 0.3, "blue nmx plate nw", { w: 150, dy: -14 }));
    lab3("<b>" + Math.round(F("x_three_pct")) + "% of exports</b>", -SHX, 0.1, SHZ + 3.5, tSt + 0.4, c3 - 0.3, "warm up plate nw", { w: 220, dy: 0 });
    lab3("<b>" + Math.round(F("m_three_pct")) + "% of imports</b>", SHX, 0.1, SHZ + 3.5, tBu + 2.0, c3 - 0.3, "blue up plate nw", { w: 220, dy: 0 });
    tl.to(QS, { lane: 1, duration: 1.0 }, tCh - 0.4); tl.to(QS, { lane: 0, duration: 0.8 }, c3 + 0.2);
    lab3("China", 0, 0.05, 8.35, tCh, c3 - 0.2, "nm plate nw", { w: 120, dy: 4 });
    credit(c2 + 0.3, c3 - 0.2, F("page_bps") + " · customs records");
    // ── close.3: the mast, the question's plaque, the lamps as they were left; the balance and the rack behind ──
    // (the balance, the rack of hats back while the camera is above the decks; the lamps keep their light)
    tl.set(NK, { bal: 1, tilt: 0.24 * Math.log(F("r_2025")) / Math.log(4), oreL: 1, oreK: F("ore_mt_2025") / F("ore_mt_2023"), prodR: 1, yp: 0, rack: 1, hats: F("jobs_hats")[1], grey: 0 }, c2 + 2.4);
    const WB3 = { tx: 0.5, ty: 3.0, tz: -2.4, dist: 21, az: 2, el: 9, shiftX: 0, shiftY: 0 };
    camU(c3 - 0.4, 2.2, WB3, "power2.inOut");
    camU(c3 + 1.9, c4 - c3 - 2.4, { az: -2, dist: 19 }, "sine.inOut");
    const two = (t) => { const k = t.lastIndexOf(" ", Math.ceil(t.length * 0.62)); return [t.slice(0, k), t.slice(k + 1)]; };
    board([...two(F("page_wtw")), ...two(F("page_paid"))], { x: 1.6, y: QT + 1.0, z: -3.0, w: 4.3, h: 1.9, depth: 0.05, tilt: 4, bg: "#0E1A24", fg: "#DCE6EF" }, c3 + 0.4, c4 + 0.2);
    board(["This study does not say", "whether hilirisasi is", "good policy."], { x: 1.4, y: QT + 3.45, z: -3.2, w: 3.4, h: 1.35, depth: 0.05, tilt: 4, bg: "#0E1A24", fg: "#DCE6EF" }, wx("close.4", "So", -0.1), c5 - 0.2);
    const L3 = [["mostly more nickel", "w"], ["worth more than the ore: <span class=\"y\">yes</span><br>by how much: <span class=\"fr\">uncertain</span>", null], ["batteries: <span class=\"y\">yes</span>", null], ["jobs in the survey: <span class=\"y\">yes</span>", null]];
    const dy3 = [-18, -26, -18, -18];
    L3.forEach((L, i) => lab3(i === 0 ? '<span class="w">' + L[0] + "</span>" : L[0], ...LAMPP(i), c3 + 1.2 + i * 0.3, c4 + 3, "lampans plate nw", { w: [260, 320, 190, 260][i], dx: 34, dy: dy3[i] }));
    // ── close.4: the fifth lamp dark; four grey outlines named as they are said ──
    lab3('profits: <span class="g">not tested</span>', ...LAMPP(4), c4 + 0.4, c5 - 0.2, "lampans plate nw", { w: 230, dx: -280, dy: -18 });
    camU(c4 - 0.2, 2.2, { tx: 0.8, ty: 2.9, tz: -2.2, dist: 17, az: -6, el: 8 }, "power2.inOut");
    camU(c4 + 2.2, c5 - c4 - 2.8, { az: -2, dist: 16.6 }, "sine.inOut");
    const N4 = [["costs paid<br>inside<br>Indonesia", "Costs"], ["taxes<br>forgone", "taxes"], ["pollution", "pollution"], ["health", "health"]];
    N4.forEach(([nm, w], k) => { const t = wx("close.4", w === "Costs" ? "Costs" : w, -0.1); tl.to(PQ.out4, { [k]: 1, duration: 0.6 }, t); lab3("<b>" + nm + "</b>", -0.2 + k * 1.45, QT + 1.15, -2.4, t, c5 - 0.2, "nm plate nw", { w: 150, dy: [-118, -84, -50, -50][k] }); });
    lab3("not counted here", 2.0, QT + 2.35, -2.4, wx("close.4", "counted.", -0.1), c5 - 0.2, "up plate nw", { w: 190, dy: -8 });
    // ── close.5: the hopeful fact: 39, then 84 of a hundred tanks, the light warming; the drums roll to the ship ──
    const WH = F("palm_tanks").IDN, tW = wx("close.5", "39", -0.2), tR = wx("close.5", "84", -0.4);
    tl.set(NK, { bal: 0, rack: 0 }, c5 + 0.4); tl.set(PQ.poles, { 2: 0, 3: 0 }, c4 + 2); tl.set(QS.crane.R, { dx: 22 - CRX.R }, c4 + 2); [0, 1, 2, 3].forEach((k) => tl.set(PQ.out4, { [k]: 0 }, c5 + 0.6));
    tl.set(PQ, { tw: 1, twM: 0, nI: WH[0], rise: 0 }, c5 - 0.1); tl.to(PQ, { tw: 1, duration: 0.5 }, c5);
    camU(c5 - 0.3, 2.0, { tx: 11.4, ty: 2.5, tz: TWZ + 0.4, dist: 11.5, az: -8, el: 7, shiftX: 0, shiftY: 0 }, "power2.inOut");
    camU(c5 + 1.8, c6 - c5 - 2.4, { az: -3, dist: 11.2 }, "sine.inOut");
    tl.to(PQ, { warm: 1, duration: 2.4, ease: "sine.inOut" }, c5 + 0.6); tl.to(PQ, { warm: 0, duration: 0.6 }, c6 - 0.3);      // (the light warms on the tanks)
    tl.to(PQ, { nI: WH[2], duration: 2.0, ease: "none" }, tR); tl.to(PQ, { rise: 1, duration: 1.5 }, tR);
    run(PQ, "roll", tR, c6);
    lab3("<small>" + F("palm_w0_from") + "–" + F("palm_w0_to") + "</small><b>" + WH[0] + "%</b>", TWX[0] - 1.1, QT + 4.2, TWZ, tW, tR + 0.2, "up plate nw", { w: 130, dy: -8 });
    lab3("<small>" + F("palm_last_from") + "–" + F("palm_last_to") + "</small><b>" + WH[2] + "%</b>", TWX[0] + 1.0, QT + 4.2, TWZ, tR + 0.6, c6 - 0.2, "warm up plate nw", { w: 130, dy: -8 });
    tag(scene(c5, c6, "cut"), "refined oil", "share of palm oil exports, by weight", LX, 150, c5 + 1.0, c6 - 0.3, { w: 460 });
    credit(tW, c6 - 0.2, "palm oil exports by weight: CEPII, BACI", { x: RX, anchor: "end" });
    // ── close.6: from the Earth: the look-up ──
    const tUp = c6 - 0.9, tS6 = c6 + 0.1;
    camU(tUp, tS6 - tUp + 0.1, { tx: 4, ty: 1.0, tz: -4, dist: 46, az: 0, el: 86 }, "power2.in");
    veilLight(tS6, { k: 0.8, in: 0.3, out: 0.5 });
    tl.set(U, { on: 0 }, tS6);
    tl.set(SP, { on: 1, rot: 0, chase: 0, lookR: 0, shiftX: 0, shiftY: 0, fov: 32, sunLon: 116, sunLat: 6, clouds: 0.4, camLon: 114, camLat: 4, camDist: 2.2 }, tS6);
    Object.assign(GS, { year: F("year"), nX: 0, nM: 0 }); tl.set(GS, { dim: 0, drop: 0, stars: 1, earth: 1, rise: 0, nodes: 0, lift: 0, morph: 0, threads: 0, lanes: 0, buy: 0, deck: 0, nX: 0, nM: 0 }, tS6 + 0.02);
    globeLab("a product group", DECKLL[0], DECKLL[1], tS6 + 1.0, c7 - 0.4, { cls: "nodot lanenm warmw", w: 190, dx: -190, dy: 42, alt: 400 });
    space(tS6 + 0.05, 1.4, { camLon: 118, camLat: 16, camDist: 2.45 }, "power2.out");
    tl.to(GS, { deck: 1, duration: 0.5 }, tS6 + 0.4); tl.to(GS, { nX: XC[0], duration: 0.8 }, tS6 + 0.8); tl.to(GS, { lanes: 1, duration: 0.8 }, wx("close.6", "partner,", -0.1)); tl.to(GS, { buy: 1, duration: 0.8 }, wx("close.6", "follow", -0.1));
    tag(scene(c6 + 0.3, c7 + 1, "cut"), "On the site", "any product group · any partner · the nickel chain by month · a claim beside the record", LX, 640, c6 + 0.5, c7 + 0.2, { w: 620 });
    credit(tS6 + 0.6, c7 - 0.5, "Earth: NASA Blue Marble · " + F("page_bps") + " · exports by destination, imports by origin");
    const mo = box(scene(c6 + 1, c7 + 1, "cut"), "months", "", LX, 760, 720); for (let k = 0; k < 12; k++) { const d = el("i", "", mo); tl.to(d, { opacity: 1, duration: 0.1 }, wx("close.6", "month,", -0.4) + k * 0.06); }
    const tgc = box(scene(c6 + 2, c7 + 1, "cut"), "droptag", '<svg viewBox="0 0 40 52" aria-hidden="true"><path d="M2 2 H38 V36 L28 50 H12 L2 36 Z" fill="#E6E0D2" stroke="#9AA6B4" stroke-width="1.5"/><circle cx="20" cy="40" r="3" fill="#2a3340"/></svg>', 1500, 480, 60);
    tl.fromTo(tgc, { autoAlpha: 0, y: -60, rotation: -10 }, { autoAlpha: 1, y: 60, rotation: 6, duration: 0.7, ease: "power2.in", immediateRender: false }, wx("close.6", "claim", -0.1));
    tl.to(tgc, { autoAlpha: 0, duration: 0.3 }, c7 + 0.2);
    // ── close.7: the end card ──
    tl.set(SP, { on: 0 }, c7 - 0.35); tl.set(GS, { deck: 0, lanes: 0, buy: 0 }, c7 - 0.3);
    const eC = V.endCard(c7 - 0.4, { tagline: "", asof: false, credits: '<span class="bpsn">' + D.bpsNotice + "</span>" + D.endCredits });
    tl.to(SUBSCRIM, { autoAlpha: 0, duration: 0.4 }, c7 - 0.4); V.nosub("close.7");
    on(box(eC, "asof-end made", MADE, 116, 640, 1700), c7 + 0.6, null, { y: 8 });
  }
