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
    tl.set(PQ, { shed: 1, wire: 0, fwd: 0, clips: 0, duo: 0 }, c0 - 0.6);
    tl.set(QS.gate, { on: 0 }, c0); tl.set(QS.tags, { on: 0 }, c0);
    tl.set(QS.shipL, { x: -40 }, c0 - 0.3); paint("L", 0, 100, { vis: 0 }, c0 - 0.3, 0.02); tl.set(PQ.poles, { 0: 0, 1: 0 }, c0 - 0.3); tl.set(QS.crane.R, { dx: CREAST - CRX.R }, c0 - 0.1);   // (the leaving ship and its lamps away; the poles at the shed out)
    camU(c0 - 0.4, 2.4, { tx: -20.05, ty: 2.4, tz: -3.2, dist: 6.9, az: 0, el: 5, shiftX: 0, shiftY: 0 }, "power2.inOut");
    camU(d1 + 0.2, d2 - d1 - 0.6, { tx: -14.97 }, "none");                 // (one speed along the five groups)
    // the five plaques, one size, each split on two or three lines
    // (the boards all alike; the words over them in one size, centred)
    F("claims_groups").forEach((g, k) => { board([" "], { x: -20.05 + k * 1.27, y: 3.45, z: -3.1, w: 1.22, h: 0.52, depth: 0.05, tilt: 0, rot: 0, bg: "#0E1A24", fg: "#DCE6EF" }, d1 - 0.1, d2);
      lab3('<span class="plq">' + g + "</span>", -20.05 + k * 1.27, 3.45, -3.05, d1, d2 - 0.1, "plqtxt", { w: 330, dx: -165, dy: 0 }); });
    tag(scene(d1, d2, "cut"), F("n_claims") + " claims", "each checked against a saved copy of its source · five groups, drawn the same size", LX, 690, wx("said.1", "hundred", 0.1), d2 - 0.3, { w: 560 });
    // ── said.2: one wire, in order of date; the gauge ──
    tl.to(PQ, { wire: 1, duration: 2.6, ease: "sine.inOut" }, d2 + 0.2);
    camU(d2 - 0.2, 2.0, { tx: -17.4, ty: 2.15, tz: -3.2, dist: 7.4, az: 0, el: 4 }, "power2.inOut");
    camU(d2 + 2.2, d3 - d2 - 2.8, { az: 2, dist: 7.2 }, "sine.inOut");
    lab3("<b>within " + F("claims_rule_pct") + "%</b>", SH.x1 - 0.5, QT + 2.95, -3.0, d2 + 2.8, d3 - 0.1, "up plate nw", { w: 190, dy: -8 });
    tag(scene(d2 + 1, d3, "cut"), "Matches the records", "within " + F("claims_rule_pct") + "% of a BPS count for the same year", LX, 150, wx("said.2", "figure", -0.2), d3 - 0.3, { w: 560 });
    credit(d2 + 0.4, d3 + 0.2, F("page_bps") + " · exports by HS code");
    // ── said.3: the 27 come forward; teal clips with the count's name, white ones beside ──
    tl.to(PQ, { fwd: 1, duration: 2.2, ease: "power2.out" }, d3 + 0.1);
    camU(d3 - 0.1, 1.8, { tx: -17.4, ty: 1.82, tz: -3.0, dist: 6.9, az: 0, el: 4 }, "power2.inOut");
    camU(d3 + 1.9, d4 - d3 - 2.4, { az: -1.5, dist: 6.8 }, "sine.inOut");
    tl.to(PQ, { clips: 27, duration: 6.0, ease: "none" }, wx("said.3", "18", -0.4));
    const tagRow = (k) => [-19.9 + (k % 9) * 0.62, QT + [2.75, 1.9, 1.05][Math.floor(k / 9)] - 0.2, -3.15];
    const T27 = F("tags_27"), short = (s) => s.replace(/(January|February|March|April|May|June|July|August|September|October|November|December)/, (m) => m.slice(0, 3));
    T27.forEach((t, k) => { const P = tagRow(k), tt = wx("said.3", "18", -0.4) + (k + 0.2) * 6.0 / 27;
      lab3(short(t.date).replace(/ (\d{4})$/, "<br>$1"), P[0], P[1] - 0.24, P[2] + 0.02, d3 + 1.4 + k * 0.03, d4 + 0.1, "tagdate", { w: 100, dy: -14 });
      lab3(t.match ? t.count : "record beside,<br>no verdict", P[0], P[1] - 0.52, P[2] + 0.02, tt, d4 + 0.1, t.match ? "tagnm teal" : "tagnm", { w: 168, dy: -4 }); });
    tag(scene(d3, d4, "cut"), F("n_scored") + " figures that could be scored", "teal: within " + F("claims_rule_pct") + "% of the count named", LX, 46, wx("said.3", "27", -0.3), d4 - 0.3, { w: 900 });
    // ── said.4: two teal-clipped tags held side by side; behind them the two gates ──
    const tTwo = wx("said.4", "differ", -0.3), tGate = wx("said.4", "counted", -0.3);
    tl.to(PQ, { fwd: 0, clips: 0, duration: 0.8, ease: "power2.inOut" }, d4 + 0.2);
    tl.to(PQ, { duo: 1, duration: 0.8, ease: "back.out(1.4)" }, d4 + 0.5);
    camU(d4 - 0.1, 1.6, { tx: -16.9, ty: 2.1, tz: -2.6, dist: 5.8, az: 2, el: 5 }, "power2.inOut");
    const S25 = F("scored_2025_usd");
    const bn = (v) => p1(v / 1e9).replace(/\.0$/, "");     // (as each was quoted: no decimal added)
    lab3("<b>US$" + bn(S25[0]) + " billion</b>", -17.6, QT + 0.75, -2.3, d4 + 1.2, tGate + 0.6, "up plate nw", { w: 190, dy: 0 });
    lab3("<b>US$" + bn(S25[1]) + " billion</b>", -16.2, QT + 0.75, -2.3, d4 + 1.4, tGate + 0.6, "up plate nw", { w: 190, dy: 0 });
    tl.to(PQ, { gates: 1, duration: 1.0, ease: "power2.out" }, tGate - 0.4);
    camU(tGate - 0.2, 1.8, { tx: -12.0, ty: 1.4, tz: -2.6, dist: 9.0, az: -2, el: 12 }, "sine.inOut");
    tl.to(PQ, { duo: 0, duration: 0.5 }, tGate + 1.6);
    // ── said.5: 2025: the gates, the goods through them, the bars on one scale ──
    const CHV = F("ch75_2025") / 1e9, CNV = F("chain_2025") / 1e9, C3V = F("chain72_2025") / 1e9;
    camU(d5 - 0.3, 2.0, { tx: -10.2, ty: 1.7, tz: -2.2, dist: 11.8, az: -13, el: 13 }, "power2.inOut");
    camU(d5 + 1.8, d7 - d5 - 2.6, { az: -11, dist: 11.5 }, "sine.inOut");
    run(PQ, "flow", d5, d7 + 2);
    tl.to(PQ, { gateF: 1, duration: 0.3 }, d5 + 0.2);
    tl.set(QS.crane.L, { dx: 26 - CRX.L }, d3 + 2);                        // (the leaving berth's crane away from behind the gates)
    tl.to(QS, { clock: 1, duration: 0.4 }, d5 - 0.3);
    const clk = label3d("studio", "", { x: CLK[0], y: CLK[1] + CLKF, z: CLK[2] + 0.27, dx: -42, dy: -15 }, d5 + 0.1, d7 - 0.1, { cls: "clockyr", w: 84 }); steps(clk, [F("year")], [d5 + 0.1]);
    const t97 = wx("said.5", "9.7", -0.6), t34 = wx("said.5", "34.6", -0.6), t38 = end("said.5", 0.4);
    const gb = [["bar1", GBX[0], CHV, t97], ["bar2", GBX[1], CNV, t34]].map(([k, x, v, t]) => { const b = addU({ kind: "bars", x: 0, y: QT, z: 0, bars: [{ x, z: GBZ, w: GBW, d: GBW, h: v * GBH, style: "rkCoral", grow: 0 }] }, d5 - 0.2, cEnd + 0.4); tl.to(b.bars[0], { grow: 1, duration: 1.1, ease: "power2.out" }, t); return b; });
    lab3("<small>nickel and nickel articles</small><b>US$" + p1(CHV) + " billion</b>", GBX[0], QT + Math.max(1.95, CHV * GBH + 0.2), GBZ, t97 + 0.7, d7 - 0.2, "warm up plate nw", { w: 250, dy: -8 });
    lab3("<small>the whole nickel chain</small><b>US$" + p1(CNV) + " billion</b>", GBX[1], QT + CNV * GBH + 0.2, GBZ, t34 + 0.7, d7 - 0.2, "warm up plate nw", { w: 250, dy: -8 });
    tl.to(PQ, { third: 1, duration: 0.8 }, t34 + 0.8);
    lab3("<small>with all iron and steel</small><b>US$" + p1(C3V) + " billion</b>", GBX[2], QT + C3V * GBH + 0.2, GBZ, t34 + 1.1, d7 - 0.2, "up plate nw", { w: 240, dy: -8 });
    plaque(["BPS, exports", "by HS code"], -12.4, -4.2, d5 + 0.4, d7 - 0.4, 13.8, { y: 4.2, rot: 0, tilt: 0 });
    credit(d5, d7 + 0.2, F("page_bps") + " · exports by HS code, " + F("year"));
    // ── said.7, in short: the wire of 27, the gates behind ──
    inShort("said.7", cEnd + 0.2);
    tl.to(PQ, { fwd: 1, duration: 1.2, ease: "power2.out" }, d7 - 0.6); tl.to(QS, { clock: 0, duration: 0.4 }, d7 - 0.2);
    gb.forEach((b) => tl.to(b.bars[0], { grow: 0, duration: 0.5 }, d7 - 0.4)); tl.to(PQ, { gateF: 0, clips: 27, duration: 0.3 }, d7 - 0.5);
    camU(d7 - 0.6, 2.2, { tx: -16.4, ty: 1.9, tz: -3.0, dist: 11, az: 2, el: 6 }, "power2.inOut");
    camU(d7 + 1.8, cEnd - d7 - 2.0, { az: 0 }, "sine.inOut");
    tag(scene(d7, cEnd + 0.2, "cut"), F("n_match") + " of " + F("n_scored"), "every claim, with who said it and when: openstudy.id/trade", LX, 150, wx("said.7", "18", -0.2), cEnd, { w: 560 });
    tl.to(PQ, { shed: 0, gates: 0, gateF: 0, third: 0, fwd: 0, clips: 0, duration: 0.5 }, cEnd + 0.9); tl.set(PQ.poles, { 0: 1, 1: 1, 2: 1, 3: 1 }, cEnd + 1.4);
  }
