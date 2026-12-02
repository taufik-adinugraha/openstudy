  // ═════════════ 10 · The numbers in the debate ═════════════
  // (DIRECTION.md section 3, chapter 10; said.6 is cut.) The gauging shed at the quay's west end. said.1: tags in five equal groups
  // under equal plaques (drawn as equal bundles: their sizes are not shown), the camera passing at one speed. said.2: one wire, in
  // order of date; the gauge with its 5% margin of light. said.3: the 27 that could be scored come forward: 18 take a teal clip with
  // the name of the count, 9 a white one, "record beside, no verdict". said.4: two teal-clipped tags, billions apart; the gates.
  // said.5: three counting gates and their bars, 2025. said.7, in short: the wire of 27 and the gates behind. Nothing marks who is on
  // which tag; no group has the light, the centre or the last word.
  {
    const c0 = BEG("said"), d1 = at("said.1"), d2 = at("said.2"), d3 = at("said.3"), d4 = at("said.4"), d5 = at("said.5"), d7 = at("said.7"), cEnd = END("said");
    const plaque = (lines, x, z, t0, t1, d, o) => { const w = 0.238 * d; return board(lines, Object.assign({ x, y: QT + 0.05 + w / 10.4, z, w, h: w / 5.2, depth: 0.05, tilt: 6, bg: "#0E1A24", fg: "#DCE6EF" }, o || {}), t0, t1); };
    chapKick("said", d1 + 1.6);
    // the shed, where the camera turns to after the rice (the same turn bought.6 would have made)
    tl.set(PQ, { shed: 1, grp: 1, wire: 0, jt: -1, rows: 0, gauge: 0, gz: 0, duo: 0, big: 0, turn: 0 }, c0 - 0.6);
    tl.set(QS.gate, { on: 0 }, c0); tl.set(QS.tags, { on: 0 }, c0);
    tl.set(QS.shipL, { x: -40 }, c0 - 0.3); paint("L", 0, 100, { vis: 0 }, c0 - 0.3, 0.02); tl.set(PQ.poles, { 0: 0, 1: 0 }, c0 - 0.3); tl.set(QS.crane.R, { dx: 22 - CRX.R }, c0 - 0.1); tl.set(QS.crane.L, { dx: 26 - CRX.L }, c0 - 0.1);   // (the leaving ship, its lamps and both cranes away; the poles at the shed out)
    // ── said.1: into the shed; along the five groups at one speed, the angle turning as the camera goes; then all five, whole and equal ──
    camU(c0 - 0.4, 2.6, { tx: SH.cx - 0.6, ty: 2.2, tz: -4.0, dist: 12.5, az: -16, el: 7, shiftX: 0, shiftY: 0 }, "power2.inOut");
    camU(c0 + 2.2, 3.5, { tx: GRX[0] + 0.75, ty: 2.28, tz: GRZ, dist: 5.4, az: 20, el: 5 }, "sine.inOut");
    const tPan = wx("said.1", "from", -0.5), tPan1 = wx("said.1", "companies.", -0.05);
    camU(tPan, tPan1 - tPan, { tx: GRX[4] - 0.75, az: -20 }, "none");
    camU(tPan1, 0.8, { tx: SH.cx, ty: 2.1, tz: GRZ, dist: 8.6, az: 0, el: 3 }, "power2.inOut");
    tag(scene(d1, d2, "cut"), F("n_claims") + " claims", "each checked against a saved copy of its source · five groups, drawn the same size", LX, 770, wx("said.1", "hundred", 0.1), d2 - 0.1, { cls: "plate t28", w: 1120 });
    // ── said.2: the boards go; the tags hang on one wire that folds back through the shed, in order of date; then the rule, at the gauge ──
    tl.to(PQ, { wire: 1, duration: 2.8, ease: "none" }, d2 + 0.1); tl.to(PQ, { grp: 0, duration: 1.1, ease: "power2.in" }, d2 + 0.25);
    camU(d2 + 0.1, 2.6, { tx: SH.cx + 0.1, ty: 2.5, tz: -5.2, dist: 8.9, az: 20, el: 4 }, "sine.inOut");
    camU(d2 + 2.7, 1.5, { az: 12, dist: 8.5 }, "sine.inOut");
    const CD = F("claims_dates");
    lab3(CD[0], -21.45, QT + 3.1, -6.6, d2 + 2.6, d2 + 4.3, "up plate nw t28", { w: 340, dx: -10, dy: -14 });
    lab3(CD[CD.length - 1], -15.05, QT + 1.72, -4.9, d2 + 2.8, d2 + 4.3, "up plate nw t28", { w: 280, dx: -160, dy: 28 });
    const tFig = wx("said.2", "figure", -0.5), tIn = wx("said.2", "within", -0.5);
    tl.to(PQ, { gauge: 1, duration: 0.6 }, tFig - 0.2);
    camU(tFig - 0.5, 1.6, { tx: GGP[0] + 0.1, ty: 2.02, tz: GGP[2], dist: 3.3, az: -17, el: 6 }, "power2.inOut");
    camU(tFig + 1.2, d3 - tFig - 1.4, { az: 11, dist: 3.0, el: 4 }, "sine.inOut");
    tl.to(PQ, { gz: 1, duration: 1.5, ease: "none" }, tIn);
    lab3("<small>the slot</small><b>a BPS count for the same year</b>", GGP[0] - 0.17 * GGS, QT + 1.95, GGP[2] + 0.1, tIn + 0.2, d3 - 0.2, "up plate nw t28", { w: 480, dx: -600, dy: -20 });
    lab3("<b>" + F("claims_rule_pct") + "%</b> either side", GGP[0] + 0.17 * GGS, QT + 1.3, GGP[2] + 0.1, wx("said.2", "5", -0.2), d3 - 0.2, "up plate nw t28", { w: 260, dx: 90, dy: -20 });
    credit(d2 + 0.4, d3 + 0.2, F("page_bps") + " · exports by HS code");
    // ── said.3: the 27 that could be scored, one after another through the gauge: the first three one at a time, then an even rhythm; a clip on each ──
    tl.to(PQ, { gz: 2, duration: 0.5 }, d3 - 0.1); tl.to(PQ, { rows: 1, duration: 0.2 }, d3 - 0.1);
    const tJ = d3 + 0.35; tl.fromTo(PQ, { jt: 0 }, { jt: JTOTAL, duration: JTOTAL, ease: "none", immediateRender: false }, tJ);
    camU(d3 - 0.05, 2.9, { tx: GGP[0] - 0.7, ty: 2.0, tz: GGP[2], dist: 4.6, az: 12, el: 5 }, "sine.inOut");
    tl.to(PQ, { wup: 1, duration: 1.4, ease: "sine.inOut" }, tJ + 3 * JT0 - 0.2);
    camU(tJ + 3 * JT0 - 0.35, 1.7, { tx: -18.5, ty: 1.72, tz: -3.3, dist: 8.2, az: 13, el: 5 }, "power2.inOut");
    camU(tJ + 3 * JT0 + 1.4, d4 - tJ - 3 * JT0 - 1.8, { az: -7, dist: 7.9 }, "sine.inOut");
    tag(scene(d3, d4, "cut"), "", F("claims_entries") + " figures in " + F("n_claims") + " claims: " + F("claims_nickel") + " are nickel export values; " + F("claims_scored") + " name their year or years and can be scored", 1270, 704, d3 + 3.4, d4 - 0.2, { cls: "plate t28", w: 540 });
    // (two legends, the same size and weight)
    const m3 = scene(d3 + 2, d4, "cut"), leg = (cls, txt, x, t) => on(box(m3, "leg27 " + cls, "<i></i>" + txt, x, 770, 500), t, d4 - 0.1, { y: 10, in: 0.35 });
    leg("teal", F("n_match") + " match a BPS count", LX, wx("said.3", "match.", 0.1)); leg("wht", F("n_beside") + " · record beside, no verdict", LX + 620, wx("said.3", "record", -0.1));
    credit(d3 + 0.3, d4 - 0.1, F("page_bps") + " · exports by HS code");
    // ── said.4: the two matching figures for 2025 come forward, billions apart; then the two gates ──
    const tGate = wx("said.4", "counted", -0.3);
    tl.to(PQ, { duo: 1, duration: 1.2, ease: "none" }, d4 + 0.1);
    camU(d4 - 0.1, 1.6, { tx: SH.cx, ty: 2.15, tz: -2.35, dist: 4.9, az: -15, el: 5 }, "power2.inOut");
    camU(d4 + 1.5, tGate - d4 - 1.7, { az: 2, dist: 4.7 }, "sine.inOut");
    const bn = (v) => p1(v / 1e9).replace(/\.0$/, "");     // (as each was quoted: no decimal added)
    F("tags_duo").forEach((k, q) => lab3("<b>US$" + bn(F("tags_27")[k].usd) + " billion</b>", SH.cx - 0.85 + q * 1.75, QT + 2.02, -2.28, d4 + 1.2 + q * 0.2, tGate - 0.1, "big2 plate nw", { w: 260, dy: -18 }));
    lab3("<small>2025</small>nickel exports, as quoted".replace("2025", F("year")), SH.cx, QT + 1.2, -2.3, d4 + 1.0, tGate - 0.1, "up plate nw t28", { w: 400, dy: -16 });
    tl.to(PQ, { gates: 1, duration: 1.0, ease: "power2.out" }, tGate - 0.4);
    camU(tGate - 0.2, 1.8, { tx: -12.0, ty: 1.4, tz: -2.6, dist: 9.0, az: -2, el: 12 }, "sine.inOut");
    tl.to(PQ, { big: 1, duration: 1.6, ease: "sine.inOut" }, tGate - 0.1); tl.set(PQ, { duo: 0 }, tGate + 2.2);      // (the two tags go from the shed to their gates in one move)
    // ── said.5: 2025: the gates, the goods through them, the bars on one scale ──
    const CHV = F("ch75_2025") / 1e9, CNV = F("chain_2025") / 1e9, C3V = F("chain72_2025") / 1e9;
    tl.to(PQ, { fill: 0.4, duration: 0.8 }, d5 - 0.5); tl.to(PQ, { fill: 1, duration: 0.8 }, d7 - 0.6);
    camU(d5 - 0.3, 2.0, { tx: -11.6, ty: 1.7, tz: -2.2, dist: 12.8, az: -13, el: 13 }, "power2.inOut");
    camU(d5 + 1.8, wx("said.5", "chain,", -0.5) - d5 - 1.8, { az: -8, dist: 12.5 }, "sine.inOut");
    run(PQ, "flow", d5, d7 + 2);
    tl.to(PQ, { gateF: 1, duration: 0.3 }, d5 + 0.2);
    tl.to(QS, { clock: 1, duration: 0.4 }, d5 - 0.3);
    const clk = label3d("studio", "", { x: CLK[0], y: CLK[1] + CLKF, z: CLK[2] + 0.27, dx: -42, dy: -15 }, d5 + 0.1, wx("said.5", "34.6", -0.2), { cls: "clockyr", w: 84 }); steps(clk, [F("year")], [d5 + 0.1]);
    const t97 = wx("said.5", "9.7", -0.6), t34 = wx("said.5", "34.6", -0.6), t38 = end("said.5", 0.4);
    const gb = [["bar1", GBX[0], CHV, t97], ["bar2", GBX[1], CNV, t34]].map(([k, x, v, t]) => { const b = addU({ kind: "bars", x: 0, y: QT, z: 0, bars: [{ x, z: GBZ, w: GBW, d: GBW, h: v * GBH, style: "rkCoral", grow: 0 }] }, d5 - 0.2, cEnd + 0.4); tl.to(b.bars[0], { grow: 1, duration: 1.1, ease: "power2.out" }, t); return b; });
    lab3("<small>nickel and nickel articles</small><b>US$" + p1(CHV) + " billion</b>", GBX[0], QT + Math.max(1.95, CHV * GBH + 0.2), GBZ, t97 + 0.7, d7 - 0.2, "warm up plate nw t28", { w: 340, dx: -230, dy: -8 });
    lab3("<small>the whole nickel chain, with ore</small><b>US$" + p1(CNV) + " billion</b>", GBX[1], QT + CNV * GBH + 0.2, GBZ, t34 + 0.7, d7 - 0.2, "warm up plate nw t28", { w: 440, dx: -330, dy: -8 });
    tl.to(PQ, { third: 1, duration: 0.8 }, t34 + 0.8);
    lab3("<small>with all iron and steel</small><b>US$" + p1(C3V) + " billion</b>", GBX[2], QT + C3V * GBH + 0.2, GBZ, t34 + 1.1, d7 - 0.2, "up plate nw t28", { w: 320, dy: -8 });
    tl.to(QS, { clk: 0, duration: 0.3 }, t34 + 0.1); tl.set(QS, { clk: 1 }, cEnd);      // (the tower goes as the third bar comes: its label stood across it)
    tag(scene(t34, d7, "cut"), "", F("match_all_steel") + " of the " + F("n_match") + " match only with all iron and steel counted in", LX, 150, t34 + 0.9, d7 - 0.2, { cls: "plate t28", w: 480 });
    // (the plaque stands on the quay, left of the gates; it goes as the two tags come)
    const tB3 = wx("said.5", "chain,", -0.1);
    plaque(["BPS, exports", "by HS code"], -15.35, -0.8, d5 + 1.5, tB3 - 0.2, 11.6, { rot: -10 });
    // the clips turn (CUT 6): said.4's two tags, the two figures for 2025 that match, hang one at each of the gates whose count they match; the
    // clip turns; a short name under the gate. The third gate has no tag
    camU(tB3 - 0.3, 1.7, { tx: -10.9, ty: 1.35, tz: -1.8, dist: 11.8, az: -5, el: 9 }, "power2.inOut");
    tl.to(PQ, { turn: 1, duration: 0.9, ease: "power2.inOut" }, tB3 + 1.1);
    ["matches: nickel<br>and nickel articles", "matches: the nickel<br>chain, with ore"].forEach((nm, g) => lab3(nm, GTX[g], QT + 0.02, GTZ + 1.75, tB3 + 1.4 + g * 0.15, d7 - 0.15, "hold3 plate nw", { w: 330, dy: 4 }));
    credit(d5, d7 + 0.2, F("page_bps") + " · exports by HS code, " + F("year"), { x: RX, anchor: "end" });
    // ── said.7, in short: the wire of 27, the gates behind ──
    inShort("said.7", cEnd + 0.2);
    tl.to(PQ, { big: 0, duration: 0.8, ease: "power2.inOut" }, d7 - 0.3); tl.to(QS, { clock: 0, duration: 0.4 }, d7 - 0.2);
    gb.forEach((b) => tl.to(b.bars[0], { grow: 0, duration: 0.5 }, d7 - 0.4)); tl.to(PQ, { gateF: 0, duration: 0.3 }, d7 - 0.5);
    camU(d7 - 0.6, 2.2, { tx: -17.2, ty: 2.3, tz: -3.0, dist: 11.6, az: 8, el: 6 }, "power2.inOut");
    camU(d7 + 1.8, cEnd - d7 - 2.0, { az: -2, dist: 10.2 }, "sine.inOut");
    tag(scene(d7, cEnd + 0.2, "cut"), "", "every claim, with who said it and when: openstudy.id/trade", LX, 156, wx("said.7", "18", -0.2), cEnd, { w: 560, cls: "plate t28" });
    tl.to(PQ, { shed: 0, gates: 0, gateF: 0, third: 0, rows: 0, wire: 0, wup: 0, gauge: 0, duration: 0.5 }, cEnd + 0.9); tl.set(PQ.poles, { 0: 1, 1: 1, 2: 1, 3: 1 }, cEnd + 1.4);
  }
