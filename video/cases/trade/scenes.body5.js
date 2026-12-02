  // ═════════════ 5 · Nickel: more nickel, or higher prices? ═════════════
  // (DIRECTION.md section 3, chapter 5.) The dive of graph.6 ends over the ore heap. ore.1: the heap under the loader, the barrier
  // raised and ready over it ("the try this study tests"); the furnace's label of hook.5 again; the plaque of the question on the
  // smelter's wall, with the page's words; the mast's five dark lamps named as the camera passes, the sealed card under them.
  // ore.2: up to the relief map, the three nickel provinces outlined and named, nothing else marked; back down to the quay: the
  // barrier drops across the loader, the loader swings from the ship to the smelter. ore.3: the smelter's two lines (pig iron and a
  // stainless coil; MHP), ferronickel and matte as they pass. ore.4: the glass column of 2017-2019 and the lit bar of 2023-2025, the
  // heap and the price tag of the glimpse named, the heap lit. ore.5: nickel mined, the same style; the bar's rise split. ore.6, in
  // short: the split bar, the loaded ship, the first lamp lit white. ore.7: the barge unloads its inputs; the camera turns to the
  // balance standing on the quay. Numbers: figures.json. Every lamp lights only where the direction says; none answers the
  // question on the plaque.
  {
    const c0 = BEG("ore"), o1 = at("ore.1"), o2 = at("ore.2"), o3 = at("ore.3"), o4 = at("ore.4"), o5 = at("ore.5"), o6 = at("ore.6"), o7 = at("ore.7"), cEnd = END("ore");
    const tQ = end("graph.6", 1.0) + 1.25;                     // (the dive's light: the quay comes back under it; see body4)
    chapKick("ore", o1 + 1.6);
    run(NK, "lrun", 0, TOTAL);
    // (the quay as the nickel chapters find it, set under the dive's light: the decks plain and closed; the ore running to the ship)
    paint("L", 0, 100, { dark: 0, tone: 0.22, open: 0, cargo: CG.none }, tQ - 0.12, 0.05); paint("R", 0, 100, { dark: 0, tone: 0.22, open: 0, cargo: CG.none }, tQ - 0.12, 0.05);
    tl.set(QS.crane.L, { dx: 26 - CRX.L }, tQ - 0.1);            // (the leaving berth's crane away for the nickel chapters, under the dive's light: it crossed ore.1's camera)
    tl.to(QS.ore, { load: 1, duration: 0.05 }, tQ - 0.12); tl.to(QS, { furnace: 0.45, duration: 0.6 }, tQ);
    // (every plaque the same size in the frame, about 480 px wide, two lines of type of about 29 px: its world size follows the distance
    //  of the camera that reads it, d)
    const plaque = (lines, x, z, t0, t1, d, o) => { const w = 0.238 * d; return board(lines, Object.assign({ x, y: QT + 0.05 + w / 10.4, z, w, h: w / 5.2, depth: 0.05, tilt: 6, bg: "#0E1A24", fg: "#DCE6EF" }, o || {}), t0, t1); };

    // ── ore.1: the barrier raised over the loader; the furnace's word; the question's plaque; the mast's five lamps, named ──
    // (the heap's and the furnace's words go as the camera leaves them for the mast)
    lab3("<small>the step this study tests</small><b>ore into metal</b>", HEAP[0] + 0.85, QT + 1.75, HEAP[2] + 2.5, c0 + 0.8, o1 + 2.6, "up plate", { w: 260, dy: -10 });
    lab3("<b>hilirisasi</b>processing at home before export", FURN[0] + 0.1, QT + 2.55, FURN[2] + 0.2, o1 - 0.2, o1 + 2.6, "big2 plate nw", { w: 430, dx: -215, dy: -70 });
    // (the question's plaque high on the smelter's wall, over the kiln that stands in front of it)
    { const q = F("page_wtw"), k = q.lastIndexOf(" ", Math.ceil(q.length * 0.62));       // (the question only, on two lines, turned to the camera)
      plaque([q.slice(0, k), q.slice(k + 1)], SMELT[0] - 0.2, SMELT[2] + 2.25, o1 + 0.3, o2 + 0.6, 15, { y: QT + 1.75, rot: -30, tilt: 0 }); }
    // (from the south-west, the parked crane of the leaving berth out of the picture; then up over the cranes and down to the mast
    //  from the south-east, all five lamps and the card in the frame)
    tl.to(QS, { clock: 0, duration: 0.5 }, c0 + 0.4);             // (the clock tower's face dark until a year is read on it again)
    camU(o1 - 0.15, 2.6, { tx: -7.6, ty: 1.5, tz: -8.8, dist: 14, az: -30, el: 19, shiftX: 0, shiftY: 0 }, "sine.inOut");
    camU(o1 + 2.45, 1.2, { tx: -3.2, ty: 3.4, tz: -3.2, dist: 13, az: 0, el: 30 }, "power1.in");
    camU(o1 + 3.65, o2 - o1 - 3.95, { tx: -0.6, ty: 3.8, tz: -0.7, dist: 11, az: 16, el: 4 }, "power2.out");
    ["more nickel or higher prices", "after imported inputs", "batteries", "jobs", "profits"].forEach((nm, i) =>
      lab3(nm, ...LAMPP(i), o1 + 2.9 + i * 0.22, o2 - 0.15, "lampnm plate nw", { w: 300, dx: 36, dy: -16 }));
    tl.to(NK, { seal: 1, duration: 0.5, ease: "back.out(1.4)" }, o1 + 3.6);
    lab3("<b>five questions</b>set before any figure was computed", MAST[0], QT + 1.62, MAST[2] + 0.62, o1 + 3.8, o2 - 0.15, "lampnm plate nw", { w: 320, dx: 36, dy: -24 });

    // ── ore.2: up to the relief map: the three nickel provinces outlined in warm white and named, no mine, plant or company marked;
    //    then back down to the quay: the barrier drops across the loader; the loader swings from the ship to the smelter ──
    const tUp = o2 - 0.55, tSwR = o2 + 0.4, tDn = wx("ore.2", "may", -0.35);
    camU(tUp, tSwR - tUp + 0.1, { tx: -4.0, ty: 1.0, tz: -4.0, dist: 46, az: 0, el: 86 }, "power2.in");
    veilLight(tSwR, { k: 0.8, in: 0.3, out: 0.5 });
    tl.set(U, { on: 0 }, tSwR);
    tl.set(QS.crane.R, { dx: CREAST - CRX.R, carry: 0 }, tSwR + 0.4);      // (the arriving berth's crane to the quay's east end, out of sight)
    tl.set(RL, { on: 1, camLon: 124.4, camLat: -5.6, camAlt: 26, tgtLon: 124.6, tgtLat: -2.6, tgtAlt: 0, fov: 34, exag: 10, borders: 0.32, night: 0, lightsK: 0, dim: 0.04, glow: 0, lift: 0,
      hotK: 0, hotLift: 0, litK: 0, lowK: 0, fog: 0.006, shiftX: 0, shiftY: 0 }, tSwR);
    camR(tSwR + 0.05, 2.3, { camLon: 124.0, camLat: -14, camAlt: 7.5, tgtLon: 125.0, tgtLat: -3.0 }, "power2.out");
    camR(tSwR + 2.4, tDn - tSwR - 3.2, { camLon: 124.3, camLat: -13.6, camAlt: 7.3 }, "sine.inOut");
    tl.to(PRV, { outline: 1, duration: 0.3 }, tSwR + 1.1); tl.to(PRV, { draw: 1, duration: 1.5, ease: "none" }, tSwR + 1.1);
    D.nickelProv.forEach((p, i) => { const w = Math.round(p.name.length * 12 + 30);
      label3d("relief", plated(p.name, "plate"), { lon: p.at[0], lat: p.at[1], alt: 0.3, dx: -w / 2, dy: -16 }, tSwR + 2.3 + i * 0.2, tDn - 0.5, { cls: "provnm plate nw", w }); });
    tag(scene(tSwR + 1.6, tDn, "cut"), "The nickel provinces", "outlined; no mine or plant is marked: the records hold none", LX, 150, tSwR + 1.7, tDn - 0.5, { w: 560 });
    credit(tSwR + 0.8, tDn - 0.2, "relief: NASA Blue Marble, ETOPO 2022 · province outlines: geoBoundaries, © OpenStreetMap contributors");
    camR(tDn - 0.95, 0.9, { camLon: 124.4, camLat: -5.6, camAlt: 26, tgtLon: 124.6, tgtLat: -2.6 }, "power2.in");
    veilLight(tDn, { k: 0.8, in: 0.3, out: 0.5 });
    tl.set(RL, { on: 0 }, tDn);
    tl.set(U, { on: 1, tx: HEAP[0] + 0.85, ty: 1.2, tz: HEAP[2] + 3.2, dist: 40, az: 0, el: 86, shiftX: 0, shiftY: 0 }, tDn);
    camU(tDn + 0.05, 1.6, { dist: 10.5, az: -26, el: 18 }, "power2.out");
    const tBan = wx("ore.2", "ban.", -0.15);
    tl.to(QS.ore, { barrier: 1, duration: 0.5, ease: "power2.in" }, tBan);
    lab3("<small>" + F("ore_ban_month") + "</small><b>nickel ore exports stop</b>", HEAP[0] + 0.85, QT + 1.75, HEAP[2] + 2.5, tDn + 0.9, wx("ore.2", "goes", 0.1), "up plate", { w: 280, dy: -10 });   // (gone as the camera turns)
    tag(scene(tBan - 0.1, o3, "cut"), "The ore ban", F("ore_ban_rule"), LX, 150, tBan, o3 - 0.4, { w: 520 });
    const tGo = wx("ore.2", "goes", -0.25);
    tl.to(NK, { swing: 1, duration: 2.3, ease: "sine.inOut" }, tGo);
    tl.to(QS, { furnace: 0.6, duration: 1.2 }, tGo + 1.6);
    camU(tGo - 0.2, 2.6, { tx: -7.6, ty: 1.6, tz: -7.8, dist: 13.5, az: -20, el: 27 }, "sine.inOut");     // (west of the parked crane's legs)
    camU(tGo + 2.6, o3 - tGo - 3.4, { tx: -6.2, dist: 12.8, az: -26, el: 25 }, "sine.inOut");
    lab3("<small>smelter</small><b>a plant that turns ore into metal</b>", SMELT[0] - 0.4, QT + 2.5, SMELT[2] + 0.4, wx("ore.2", "plants", -0.2), o3 + 0.3, "up plate", { w: 330, dy: 0 });

    // ── ore.3: the smelter's two lines, the camera moving down them: line 1, ore into the furnace, grey ingots of pig iron out, a coil
    //    of stainless steel rolling off its end; line 2, ore into the pressure tank of acid, drums of paste out. Ferronickel and matte
    //    named as they pass on line 1 ──
    tl.to(NK, { lines: 1, duration: 1.0, ease: "power2.out" }, o3 - 1.0); tl.to(NK, { fsm: 1, duration: 0.8 }, o3 - 1.2);
    camU(o3 - 0.9, 0.85, { tx: -3.0, ty: 1.2, tz: -10.0, dist: 8.0, az: -8, el: 22, shiftX: 0, shiftY: 0 }, "power1.in");      // (inland of the mast: straight across, the camera went through it)
    camU(o3 - 0.05, 0.95, { tx: 0.4, ty: 0.9, tz: -10.8, dist: 7.6, az: 20, el: 22 }, "power1.out");   // (both lines; the furnace at the
    camU(o3 + 1.0, o4 - o3 - 1.8, { tx: 1.0, dist: 8.4, az: -6, el: 25 }, "sine.inOut");                                      //  left edge, its glow small)
    lab3("<small>nickel pig iron (NPI)</small><b>iron and nickel, for stainless steel</b>", 0.4, QT + 1.05, L1Z + 0.1, wx("ore.3", "nickel", -0.1, 1), o4 - 0.5, "up plate", { w: 330, dy: -10 });
    const tSt = wx("ore.3", "stainless", -0.25);
    tl.to(NK, { coil: 1, duration: 1.4, ease: "power1.out" }, tSt);
    lab3("stainless steel", LX1 + 0.92, QT + 0.62, L1Z, tSt + 1.0, o4 - 0.5, "nm plate nw", { w: 170, dy: -8 });
    lab3("<small>MHP</small><b>nickel paste for electric-car batteries</b>", 0.9, QT + 1.0, L2Z, wx("ore.3", "MHP,", -0.1), o4 - 0.5, "up plate", { w: 360, dy: -10 });
    // (ferronickel and matte ride line 1 with their names: each name's anchor goes along with its piece)
    const rider = (key, name, t0, d) => { tl.fromTo(NK, { [key]: 0 }, { [key]: 1, duration: d, ease: "none", immediateRender: false }, t0); tl.set(NK, { [key]: -1 }, t0 + d + 0.05);
      lab3(name, LX0 + 0.3, QT + 0.78, L1Z, t0 + 0.2, t0 + d - 0.1, "nm plate nw", { w: 140, dy: -10 }); const A = D3.anchors[D3.anchors.length - 1];
      tl.fromTo(A, { x: LX0 + 0.3 }, { x: LX1 - 0.2, duration: d, ease: "none", immediateRender: false }, t0); };
    rider("fn", "ferronickel", wx("ore.3", "low-grade", -0.3), 4.2);
    rider("mt", "matte", wx("ore.3", "nickel", -0.4, 2), 2.9);
    tl.to(QS, { furnace: 0.3, duration: 0.8 }, o3 - 1.0);             // (close by, a lower glow: the furnace walls and the tank not blown out)

    // ── ore.4: the glass column of 2017-2019 and, beside it, the lit bar of 2023-2025, five and a half times its height; at the bar's
    //    foot the heap and the price tag of the glimpse, now named; on "Mostly more nickel" the heap lights ──
    const H1 = HB0 * F("nickel_x_ratio"), W0 = F("x4a_w0_from") + "–" + F("x4a_w0_to"), W1 = F("x4a_w1_from") + "–" + F("x4a_w1_to");
    camU(o4 - 0.8, 1.8, { tx: -9.4, ty: 2.5, tz: -5.4, dist: 13.1, az: -28, el: 12, shiftX: 0, shiftY: 0 }, "power2.inOut");   // (from the south-west:
    camU(o4 + 1.2, o5 - o4 - 1.7, { az: -22, dist: 12.8, el: 11 }, "sine.inOut");                                        //  the clock tower and the crane out of the line of sight)
    tl.to(NK, { gcol: 1, duration: 0.8, ease: "power2.out" }, o4 + 0.1);
    lab3("<small>" + W0 + "</small><b>US$" + p1(F("x4a_v0") / 1e9) + " billion a year</b>", GC[0], QT + HB0 + 0.3, GC[2], o4 + 0.5, o6 - 0.4, "up plate", { w: 230, dy: -10 });
    const tE = wx("ore.4", "earned", -0.1), tSplit = wx("ore.5", "78", -0.25);
    const eb = addU({ kind: "bars", x: EB[0], y: QT, z: EB[2], bars: [{ x: 0, z: 0, w: 0.82, d: 0.82, h: H1, style: "rkCoral", grow: 0 }] }, o4, tSplit + 0.05);
    tl.to(eb.bars[0], { grow: 1, duration: 1.6, ease: "power2.out" }, tE);
    lab3("<small>" + W1 + "</small><b>US$" + p1(F("x4a_v1") / 1e9) + " billion a year</b>", EB[0], QT + H1 + 0.3, EB[2], wx("ore.4", "2023", -0.1), o6 - 0.4, "warm up plate", { w: 240, dy: -10 });
    lab3("<b>" + p1(F("nickel_x_ratio")) + " times</b>", EB[0] + 0.41, QT + H1 * 0.55, EB[2] + 0.41, wx("ore.4", "five", -0.05), wx("ore.5", "78", -0.35), "big2 plate nw", { w: 150, dx: 16, dy: -22 });   // (on the bar's side)
    const tMn = wx("ore.4", "More", -0.35);
    tl.to(QS.h8, { on: 1, duration: 0.6, ease: "back.out(1.5)" }, tMn);
    lab3("more nickel", H8[0] - 0.75, QT + 0.55, H8[2] + 0.55, tMn + 0.3, wx("ore.5", "78", -0.35), "nm plate nw", { w: 150, dy: -6 });
    lab3("higher prices", H8[0] + 0.85, QT + 1.55, H8[2] + 0.55, wx("ore.4", "higher", -0.1), wx("ore.5", "78", -0.35), "nm plate nw", { w: 160, dy: -8 });
    tl.to(NK, { heapLit: 1, duration: 0.5 }, wx("ore.4", "Mostly", -0.1));
    credit(o4 + 0.4, o5 - 0.1, F("page_bps") + " · customs records");

    // ── ore.5: nickel mined, a second pair in the same style (US Geological Survey); the earnings bar's rise splits in two: the larger
    //    part "more nickel shipped", the smaller "more value for each tonne" ──
    const HM = HB0 * F("x4a_q_ratio"), RISE = H1 - HB0, S1 = RISE * F("x4a_share"), S2 = RISE - S1;
    camU(o5 - 0.6, 1.7, { tx: -8.2, ty: 2.38, tz: -5.4, dist: 14.2, az: -30, el: 11 }, "power2.inOut");
    camU(o5 + 1.2, o6 - o5 - 1.9, { az: -26, dist: 13.9 }, "sine.inOut");
    tl.to(NK, { mcol: 1, duration: 0.8, ease: "power2.out" }, o5 + 0.05);
    const mb = addU({ kind: "bars", x: MB[0], y: QT, z: MB[2], bars: [{ x: 0, z: 0, w: 0.82, d: 0.82, h: HM, style: "rkCoral", grow: 0 }] }, o5, o7 + 0.6);
    tl.to(mb.bars[0], { grow: 1, duration: 1.4, ease: "power2.out" }, o5 + 0.4);
    lab3("<small>nickel mined</small><b>" + Math.round(F("x4a_q0") / 1000) + " thousand tonnes a year → " + p1(F("x4a_q1") / 1e6) + " million</b>", (MG[0] + MB[0]) / 2, QT + HM + 0.35, MB[2], o5 + 0.9, o6 - 0.4, "up plate", { w: 320, dy: -10 });
    lab3("<b>" + p1(F("x4a_q_ratio")) + " times</b>", MB[0] + 0.41, QT + HM * 0.55, MB[2] + 0.41, o5 + 1.4, o6 - 0.4, "big2 plate nw", { w: 150, dx: 16, dy: -22 });
    plaque(["US Geological", "Survey"], -11.9, -6.6, o5 + 0.7, o6 - 0.6, 14.5, { y: QT + 3.1, rot: -26 });    // (left of the pairs, turned to the camera in the south-west:
                                                                                                //  right of them a leg of the parked crane stood in front of it)
    tl.to(PQ, { upost: 1, duration: 0.4 }, o5 + 0.6); tl.to(PQ, { upost: 0, duration: 0.3 }, o6 - 0.6);      // (the plaque's two posts)
    // the split: three parts stand where the bar stood (its old height, then the rise in two), then part a little
    const part = (y, h, style) => addU({ kind: "bars", x: EB[0], y, z: EB[2], bars: [{ x: 0, z: 0, w: 0.82, d: 0.82, h, style, grow: 0 }] }, tSplit - 0.05, o7 + 0.6);
    const pB = part(QT, HB0, "rkCoral"), p1b = part(QT + HB0, S1, "rkCoral"), p2b = part(QT + HB0 + S1, S2, "rkSteel");
    tl.set(eb.bars[0], { grow: 0 }, tSplit); [pB, p1b, p2b].forEach((b) => tl.set(b.bars[0], { grow: 1 }, tSplit));
    tl.to(p1b, { y: QT + HB0 + 0.07, duration: 0.6, ease: "power2.out" }, tSplit + 0.1); tl.to(p2b, { y: QT + HB0 + S1 + 0.15, duration: 0.6, ease: "power2.out" }, tSplit + 0.1);
    lab3("<small>more nickel shipped</small><b>" + Math.round(F("x4a_share") * 100) + "%</b>", EB[0], QT + HB0 + S1 / 2, EB[2], wx("ore.5", "percent", -0.1, 1), o6 - 0.4, "warm right plate nw", { w: 210, dx: -262, dy: -84 });
    lab3("<small>more nickel shipped</small><b>" + Math.round(F("x4a_share") * 100) + "%</b>", EB[0], QT + HB0 + S1 / 2, EB[2], o6 - 0.3, o7 - 0.3, "warm right plate nw", { w: 210, dx: -262, dy: -24 });
    lab3("<small>more value for each tonne</small><b>world prices and more processing</b>", EB[0], QT + HB0 + S1 + S2 / 2 + 0.15, EB[2], wx("ore.5", "rest", -0.1), o7 - 0.3, "right plate nw", { w: 330, dx: -382, dy: -62 });
    // (the split: the glimpse's heap and tag go, so the earnings pair and the mined pair stand apart; the note on the mined pair)
    { const tS = wx("ore.5", "78", -0.35); tl.to(QS.h8, { on: 0, duration: 0.4 }, tS); tl.to(NK, { heapLit: 0, duration: 0.4 }, tS); }
    lab3("counted as nickel mined,<br>not the nickel in each shipment", MB[0] + 0.45, QT + 0.35, MB[2] + 0.41, wx("ore.5", "each", -0.2), o6 - 0.3, "nm plate nw", { w: 300, dx: 18, dy: -16 });
    credit(o5 + 0.2, o7 - 0.1, F("page_bps") + " · customs records · nickel mined: US Geological Survey", { x: RX, anchor: "end" });   // (right: the plaque stands low at the left)

    // ── ore.6, in short: the split bar and the loaded ship; the first lamp lights white, not teal: "mostly more nickel". A slow circle,
    //    then a hold. (Cued to the line's start and end, not its words: the take's word times run ahead of the voice) ──
    inShort("ore.6", o7 - 0.2);
    paint("L", 0, 100, { tone: 0.75, open: 0, cargo: CG.none, dark: 0 }, o6 - 1.0, 0.9);
    camU(o6 - 0.7, 2.0, { tx: -5.6, ty: 2.6, tz: -1.0, dist: 23, az: 0, el: 14 }, "power2.inOut");     // (from the south: nothing crosses the mast)
    camU(o6 + 1.5, 4.6, { az: -3, dist: 22.6 }, "sine.inOut");
    tl.to(QS.lamps[0], { white: 1, duration: 0.6, ease: "sine.out" }, o6 + 0.9);
    lab3('<span class="w">mostly more nickel</span>', ...LAMPP(0), o6 + 1.2, o7 - 0.2, "lampans plate nw", { w: 260, dx: 36, dy: -18 });

    // ── ore.7: at the smelter's own jetty the blue barge unloads coal, coke, yellow sulphur and a small heap of ore from abroad:
    //    "imported inputs". The camera turns to the balance standing on the quay ──
    tl.to(QS.barge, { k: 1, duration: 2.3, ease: "power2.out" }, o7 - 1.3);
    camU(o7 - 0.8, 1.8, { tx: 1.2, ty: 0.9, tz: 0.2, dist: 4.4, az: -35, el: 24, shiftX: 0, shiftY: 0 }, "power2.inOut");    // (from the water west of the
    camU(o7 + 1.2, wx("ore.7", "So", -0.4) - o7 - 1.2, { tz: -0.4, dist: 4.4, az: -28 }, "sine.inOut");                                 //  barge: it, and the quay behind)
    tl.to(NK, { bpl: 0.08, duration: 0.6 }, o7 - 1.0);                  // (close by, the barge's own lamp low: its house not a white glare)
    const tCoal = wx("ore.7", "coal,", -0.25);
    tl.to(NK, { inputs: 1, duration: 2.4, ease: "none" }, tCoal);
    lab3("imported inputs", INP[0], QT + 1.0, INP[2], tCoal + 2.0, cEnd - 0.4, "nm plate nw", { w: 180, dy: -8 });
    tl.to(NK, { bal: 1, duration: 1.3, ease: "power2.out" }, o7 + 1.2);        // (the balance rises out of sight, on the east apron)
    tl.to(QS.h8, { on: 0, duration: 0.4 }, o7 + 0.4); tl.to(NK, { gcol: 0, mcol: 0, heapLit: 0, duration: 0.4 }, o7 + 0.4);
    [mb, pB, p1b, p2b].forEach((b) => tl.to(b.bars[0], { grow: 0, duration: 0.4 }, o7 + 0.2));
    const tSo = wx("ore.7", "So", -0.3);
    // (the turn: the mast at the left, the balance at the right; the arriving berth's crane parked between them. The warehouse's lit
    //  door, behind the balance, dimmed for the nickel chapters: it read as a blank card)
    tl.to(QS, { wdoor: 0, duration: 0.6 }, tSo - 0.8);
    camU(tSo, cEnd - tSo + 1.0, { tx: 6.0, ty: 3.0, tz: -3.8, dist: 24, az: 4, el: 10 }, "sine.inOut");
  }
