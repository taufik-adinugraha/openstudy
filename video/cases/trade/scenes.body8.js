  // ═════════════ 8 · Palm oil ═════════════
  // (DIRECTION.md section 3, chapter 8.) palm.1: a toll gate with two lanes by the tank farm; a drum of dark crude oil pays a tall stack
  // of coins, a drum of clear refined oil a short one (a coin half a percent of duty). palm.2: the refinery column lights; the answer
  // "yes". palm.3: the real Earth, Indonesia and Malaysia outlined and named, a hundred tanks by each over the open sea. palm.4: the
  // two hundreds side by side on the quay, the gate apart from them, no arrow. palm.5, in short: the hundreds, Indonesia's rise lit.
  {
    const c0 = BEG("palm"), p1t = at("palm.1"), p2t = at("palm.2"), p3t = at("palm.3"), p4t = at("palm.4"), p5t = at("palm.5"), cEnd = END("palm");
    const plaque = (lines, x, z, t0, t1, d, o) => { const w = 0.238 * d; return board(lines, Object.assign({ x, y: QT + 0.05 + w / 10.4, z, w, h: w / 5.2, depth: 0.05, tilt: 6, bg: "#0E1A24", fg: "#DCE6EF" }, o || {}), t0, t1); };
    chapKick("palm", p1t + 1.6);
    const RATE = 2;                                           // (two coins a percent: a coin half a percent of duty)
    // ── palm.1: from the smelter's side to the tank farm: the gate, two lanes, two drums ──
    tl.to(QS, { wdoor: 0, duration: 0.6 }, c0 - 0.4); tl.set(PQ.poles, { 2: 0, 3: 0 }, c0 - 0.5);      // (the warehouse's door dark; the two east poles out, they blasted the tanks)
    camU(c0 - 0.2, 2.6, { tx: TOLLP[0], ty: 1.15, tz: TOLLP[2] - 0.2, dist: 6.4, az: 12, el: 13, shiftX: 0, shiftY: 0 }, "power2.inOut");
    tl.set(QS.key, { x: TOLLP[0] - 1.8, y: QT + 3.4, z: TOLLP[2] + 1.7, d: 8, k: 0 }, c0); tl.to(QS.key, { k: 30, duration: 1.2 }, c0 + 2.0); tl.to(QS.key, { k: 22, duration: 1.0 }, p2t); tl.to(QS.key, { k: 0, duration: 0.4 }, p3t - 0.6);      // (one warm key on the gate and the coins)
    camU(c0 + 2.6, p2t - c0 - 3.0, { az: 18, dist: 6.1 }, "sine.inOut");
    tl.to(PQ, { toll: 1, duration: 1.0, ease: "power2.out" }, c0 + 0.6);
    lab3("crude palm oil<br><small>as it leaves the mill</small>", TOLLP[0] - 1.02, QT + 0.85, TOLLP[2] + 0.3, c0 + 1.6, p2t - 0.2, "up plate nw t28", { w: 300, dy: -8 });
    lab3("refined oil", TOLLP[0] + 1.02, QT + 0.85, TOLLP[2] + 0.3, wx("palm.1", "refined", -0.2), p2t - 0.2, "up plate nw t28", { w: 190, dy: -8 });
    const tHi = wx("palm.1", "higher", -0.1), tRe = wx("palm.1", "refined", -0.1);
    tl.to(PQ, { coinC: Math.round(F("duty_crude") * RATE), duration: 1.6, ease: "none" }, tHi); tl.to(PQ, { coinR: Math.round(F("duty_olein") * RATE), duration: 1.1, ease: "none" }, tRe);
    tag(scene(tHi, p2t, "cut"), "Export duty from " + F("duty_year"), "up to " + F("duty_crude") + "% on crude palm oil · " + F("duty_olein") + "% or less on refined", LX, 150, tHi + 0.4, p2t - 0.3, { w: 560, cls: "plate t28" });
    credit(tHi, p2t - 0.2, F("duty_src"));
    // ── palm.2: the refinery column lights behind the gate; the question's plaque; the answer ──
    tl.to(PQ, { ref: 1, duration: 1.4, ease: "sine.inOut" }, p2t - 0.3);
    camU(p2t - 0.3, 1.6, { tx: 7.8, ty: 1.9, tz: -5.6, dist: 9.4, az: 6, el: 10 }, "power2.inOut");
    plaque(["Did exports turn", "toward refined oil?"], 10.2, -4.6, p2t + 0.1, p3t + 0.1, 9.4, { rot: 6 });
    lab3('<span class="y">yes</span>', 10.2, QT + 0.5, -4.5, wx("palm.2", "Yes,", -0.1), p3t + 0.1, "lampans plate nw", { w: 110, dx: -55, dy: -56 });
    // ── palm.3: up to the real Earth: the two countries outlined and named; a hundred tanks by each, over the open sea ──
    const tSw = p3t + 0.05, tI = wx("palm.3", "and", -0.1), tMy = wx("palm.3", "Malaysia,", -0.2), tFl = wx("palm.3", "such", 0.0), tDn = p4t - 0.45;
    camU(p3t - 0.9, 1.0, { tx: 6, ty: 1.0, tz: -4, dist: 46, az: 0, el: 86 }, "power2.in");
    veilLight(tSw, { k: 0.8, in: 0.3, out: 0.5 });
    tl.set(U, { on: 0 }, tSw);
    tl.set(SP, { on: 1, rot: 0, chase: 0, lookR: 0, shiftX: 0, shiftY: 0, fov: 32, sunLon: 114, sunLat: 8, clouds: 0.04, camLon: 112, camLat: -2, camDist: 1.25 }, tSw);
    // (while the quay is out of sight: the rack, the strongbox and the lane go; the arriving berth's ship leaves for the fuel chapter)
    tl.set(NK, { rack: 0, sbox: 0, slots: 0, slane: 0, hats: 0, grey: 0 }, tSw + 0.4); paint("L", 0, 100, { tone: 0.22, dark: 0, open: 0, vis: 1, cargo: CG.none }, tSw + 0.4, 0.05); paint("R", 0, 100, { vis: 0 }, tSw + 0.4, 0.05);
    tl.set(QS, { clk: 1 }, tSw + 0.5); tl.set(QS.crane.L, { dx: CPARK.L }, tSw + 0.5); tl.set(QS.crane.R, { dx: 22 - CRX.R }, tSw + 0.5);      // (the arriving berth's crane away, east of the quay, for the fuel chapter)
    tl.set(GS, { dim: 0, drop: 0, stars: 1, earth: 1, rise: 0, nodes: 0, lift: 0, morph: 0, threads: 0, lanes: 0, buy: 0, deck: 0 }, tSw + 0.02);
    tl.set(QS.shipR, { x: 60 }, tSw + 0.5); tl.to(U, { night: 0.6, duration: 0.01 }, tSw + 0.5);
    space(tSw + 0.05, 1.8, { camLon: 118.0, camLat: 1.0, camDist: 4.0 }, "power2.out");
    space(tSw + 2.0, tDn - tSw - 3.0, { camLon: 116.0, camLat: 2.0, camDist: 3.8 }, "sine.inOut");
    Object.assign(CTRYB, { on: 0, tank: 0, tI: F("palm_tanks").IDN[0], tM: F("palm_tanks").MYS[0] });
    tl.to(CTRYB, { on: 1, duration: 1.0, ease: "sine.inOut" }, tSw + 0.5); tl.to(CTRYB, { tank: 1, duration: 0.9, ease: "power2.out" }, wx("palm.3", "39", -0.5));
    globeLab('<span style="color:#FFD08A">Indonesia</span>', 120, -2.5, tSw + 0.9, tDn, { cls: "nodot", w: 180, alt: 60, dx: -90, dy: 66 }); globeLab('<span style="color:#9CCBFF">Malaysia</span>', 103, 4.2, tSw + 0.9, tDn, { cls: "nodot", w: 160, alt: 60, dx: -4, dy: -20 }); globeLab('<span style="color:#9CCBFF">Malaysia</span>', 115.2, 5.0, tSw + 0.9, tDn, { cls: "nodot", w: 160, alt: 60, dx: -60, dy: -54 });
    tl.to(CTRYB, { tI: F("palm_tanks").IDN[1], duration: 1.2, ease: "none" }, tI - 0.4);
    tl.to(CTRYB, { tM: F("palm_tanks").MYS[1], duration: 1.0, ease: "none" }, tFl);
    const wY = (a, b) => a + "–" + b;
    tag(scene(tSw + 0.5, tDn, "cut"), "Refined oil", "share of palm oil exports, by weight · a tank is 1%", LX, 150, wx("palm.3", "Refined", 0.4), tDn - 0.3, { w: 460, cls: "t28" });
    const f2 = (v) => Math.round(v) + "%";
    // (each share with its own years over its own hundred: the two countries' counts move at different moments)
    const m3 = scene(tSw, tDn, "cut"), shr = (nm, v, a, b, x, t0, t1, cls) => tag(m3, "", "<b>" + nm + " " + f2(v) + "</b> <em>" + wY(a, b) + "</em>", x, 276, t0, t1, { cls: "t28 " + cls, w: 420 });
    const t39 = wx("palm.3", "39", 0);
    shr("Indonesia", F("palm_idn_before"), F("palm_w0_from"), F("palm_w0_to"), LX, t39, tI + 0.2, "warm"); shr("Indonesia", F("palm_idn_after"), F("palm_w1_from"), F("palm_w1_to"), LX, tI + 0.25, tDn, "warm");
    shr("Malaysia", F("palm_mys_before"), F("palm_w0_from"), F("palm_w0_to"), 1400, t39, tFl + 0.4, "mys"); shr("Malaysia", F("palm_mys_after"), F("palm_w1_from"), F("palm_w1_to"), 1400, tFl + 0.45, tDn, "mys");
    const MYD = "Malaysia lowered its own duty on crude palm oil in " + F("my_duty_when");
    tag(m3, "", MYD, 1400, 770, tMy + 0.2, tDn - 0.1, { cls: "t28", w: 460 });
    credit(tSw + 0.8, tDn - 0.2, "CEPII, BACI · Malaysia’s duty: US Trade Representative, 2014 · Earth: NASA Blue Marble");
    // ── palm.4: back to the quay: the two hundreds side by side, the gate apart, no arrow from it ──
    space(tDn - 0.2, 0.6, { camLon: 114, camLat: 0, camDist: 1.15 }, "power2.in");
    veilLight(tDn + 0.25, { k: 0.8, in: 0.3, out: 0.5 });
    tl.set(SP, { on: 0 }, tDn + 0.25); tl.set(CTRYB, { on: 0, tank: 0 }, tDn + 0.3);
    tl.set(U, { on: 1, tx: 13.4, ty: 2.0, tz: TWZ, dist: 34, az: -18, el: 55, shiftX: 0, shiftY: 0 }, tDn + 0.25);
    tl.set(PQ, { tw: 1, twM: 1, nI: F("palm_tanks").IDN[1], nM: F("palm_tanks").MYS[1], ref: 0, toll: 1 }, tDn + 0.25);
    camU(tDn + 0.3, 1.5, { tx: 12.2, ty: 2.1, tz: TWZ + 0.4, dist: 15, az: -6, el: 7 }, "power2.out");
    camU(tDn + 1.9, p5t - tDn - 2.4, { az: 1, dist: 13.9 }, "sine.inOut");
    tl.to(PQ, { join: 1, duration: 1.0, ease: "power2.inOut" }, p4t + 1.0);
    lab3("<small>Indonesia</small><b>" + F("palm_tanks").IDN[1] + "%</b>", TWX[0], QT + 4.2, TWZ, p4t + 0.6, p5t - 0.2, "warm up plate nw t28", { w: 200, dy: -8 });
    lab3("<small>Malaysia</small><b>" + F("palm_tanks").MYS[1] + "%</b>", TWX[1], QT + 4.2, TWZ, p4t + 0.6, p5t - 0.2, "up plate nw t28", { w: 200, dy: -8 });
    tag(scene(p4t, cEnd, "cut"), "", "after the change; not shown to be caused by it", LX, 560, wx("palm.4", "after", -0.2), cEnd - 0.4, { cls: "plate t28", w: 380 });
    lab3(MYD.replace(" on crude", "<br>on crude"), TWX[1], QT + 0.05, TWZ + 0.5, p4t + 0.8, cEnd - 0.4, "nm plate nw t28", { w: 520, dy: 8 });
    { const y = (n) => QT + 0.2 + Math.min(10, n / 10) * TWP, YM = (y(F("palm_tanks").IDN[1]) + y(F("palm_tanks").MYS[1])) / 2;
      lab3(leader(-130, -292, 130, 70) + plated("Indonesia still<br>below Malaysia", "plate"), (TWX[0] + TWX[1]) / 2, YM, TWZ + 0.3, p4t + 1.8, cEnd - 0.4, "t28 nw", { w: 260, dx: -130, dy: -292 }); }
    credit(p4t, cEnd - 0.2, "palm oil exports by weight: CEPII, BACI · Malaysia’s duty: US Trade Representative, 2014");
    // ── palm.5, in short: the two hundreds, Indonesia's rise marked in light. A slow hold ──
    inShort("palm.5", cEnd - 0.4);
    tl.to(PQ, { rise: 1, duration: 1.2, ease: "sine.inOut" }, p5t + 0.4);
    camU(p5t - 0.3, 2.0, { tx: 12.8, ty: 2.1, tz: TWZ, dist: 14.4, az: -4, el: 6 }, "power2.inOut");
    camU(p5t + 1.8, cEnd - p5t - 2.4, { az: 4, dist: 13.4 }, "sine.inOut");
    lab3("<small>Indonesia</small><b>" + F("palm_tanks").IDN[0] + "% → " + F("palm_tanks").IDN[1] + "%</b>", TWX[0], QT + 4.2, TWZ, p5t + 0.3, cEnd - 0.4, "warm up plate nw t28", { w: 260, dy: -8 });
    lab3("<small>Malaysia</small><b>" + F("palm_tanks").MYS[0] + "% → " + F("palm_tanks").MYS[1] + "%</b>", TWX[1], QT + 4.2, TWZ, p5t + 0.3, cEnd - 0.4, "up plate nw t28", { w: 260, dy: -8 });
    tl.to(PQ, { toll: 0, duration: 0.5 }, cEnd - 0.2); tl.to(PQ, { tw: 0, join: 0, rise: 0, duration: 0.5 }, cEnd + 0.3);
  }
