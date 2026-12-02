  // ═════════════ 1 · the question ═════════════
  // The quay at dusk, almost dark, seen low from the water. The four questions type into a frosted search box: the leaving ship's
  // lights come on, warm white, and a crane lowers a container onto its deck; the arriving ship's lights come on, blue, and a crane
  // lifts one off; older ships pass in silhouette, a steamer, then a sailing ship; the furnace behind the berths glows once. The
  // premise: ore into the furnace and ingots out, a drum of dark oil into a still and clear bottles out ("hilirisasi: processing at
  // home before export"); both ships, the customs gates counting every container, two lit bars for 2025. Three glimpses that hold
  // back their key: the log ramp in an older light, its barrier dropping; the barrier across the ore loader, the bar of earnings
  // past its old height, a heap of ore and a price tag, a blue coal barge tying up; tags on a wire with figures in billions, small
  // teal clips closing on most of them. The promise: the search box again, one tag dropping into it.
  const run = (o, k, t0, t1) => tl.fromTo(o, { [k]: 0 }, { [k]: t1 - t0, duration: t1 - t0, ease: "none", immediateRender: false }, t0);
  const SKY = addU({ kind: "skydome", r: 90, ratio: 5, mw: 0.2, keep: 0.22, dawn: 0.7, dawnAz: 180, spin: 0, t: 0, on: 1, size: 2.0, seed: 31 }, 0, TOTAL);
  const SEA = addU({ kind: "model", name: "water", x: 0, y: 0, z: 17.5, w: 92, d: 35, on: 1, drop: 0, t: 0, lampK: 0.55, lx: 0, ly: 3.2, lz: -0.4, moon: 0.75 }, 0, TOTAL);
  clock(SKY, 0, TOTAL); clock(SEA, 0, TOTAL);
  run(QS.tags, "t", 0, TOTAL); run(QS.ore, "run", 0, TOTAL); run(QS.logs, "roll", 0, TOTAL); run(QS.gate, "run", 0, TOTAL); run(QS.sheds, "run", 0, TOTAL);
  run(NS, "flow", 0, TOTAL); run(GS, "flow", 0, TOTAL);
  // the slot each crane works in the opening (bay 4, row 2): empty on the leaving deck until the crane sets its container down
  const SLOT0 = 42, SLOTZ = slotW("L", SLOT0)[2];
  paint("L", SLOT0, SLOT0 + 1, { vis: 0 }, 0, 0);
  Object.assign(QS.crane.L, { tz: LANEZ, hy: 2.5, carry: 1, tone: 0 }); Object.assign(QS.crane.R, { tz: SLOTZ, hy: DECKY - QT, carry: 0, tone: 0 });
  // the camera's first place: out over the water, low, the quay across the frame at dusk (almost dark)
  Object.assign(U, { tx: 0.4, ty: 1.6, tz: 0.2, dist: 31, az: 3, el: 7.0, fov: 30, shiftX: 0.08, shiftY: 0.0, night: 0.82 });
  tl.fromTo(U, { on: 0 }, { on: 1, duration: 1.4, ease: "sine.out", immediateRender: false }, 0);
  {
    const tBox = at("hook.5", -0.3), m = scene(0, tBox + 0.4, "cut");
    const sb = searchAsk(m, ["hook.1", "hook.2", "hook.3", "hook.4"], { x: LX, y: 150, w: 1080, size: 33, label: "What people ask", out: tBox });
    camU(0.3, at("hook.5") - 0.6, { tx: 0.2, ty: 1.5, tz: -0.2, dist: 27, az: -2, el: 8.5, shiftY: 0.02 }, "sine.inOut");
    tl.to(U, { night: 0.62, duration: 9, ease: "sine.inOut" }, 1.0);
    // hook.1: the leaving ship's lights come on; its crane takes the container out over the deck and sets it down
    const t1 = at("hook.1", 0.1), tLand = t1 + 2.2;
    tl.to(QS.shipL, { lights: 1, duration: 1.2, ease: "sine.inOut" }, wx("hook.1", "Indonesia", -0.1));
    tl.to(QS.crane.L, { tz: SLOTZ, duration: 1.3, ease: "sine.inOut" }, t1);
    tl.to(QS.crane.L, { hy: DECKY - QT, duration: 0.9, ease: "power2.inOut" }, t1 + 1.3);
    tl.set(QS.crane.L, { carry: 0 }, tLand); paint("L", SLOT0, SLOT0 + 1, { vis: 1 }, tLand, 0);
    tl.to(QS.crane.L, { hy: 2.5, duration: 0.9, ease: "power2.inOut" }, tLand + 0.15);
    tl.to(QS.crane.L, { tz: LANEZ, duration: 1.3, ease: "sine.inOut" }, tLand + 1.05);
    // hook.2: the arriving ship's lights come on, blue; its crane lifts a container off the deck
    const t2 = wx("hook.2", "buy?", 0.05);
    tl.to(QS.shipR, { lights: 1, duration: 1.0, ease: "sine.inOut" }, at("hook.2", -0.15));
    tl.set(QS.crane.R, { carry: 1 }, t2); paint("R", SLOT0, SLOT0 + 1, { vis: 0 }, t2, 0);
    tl.to(QS.crane.R, { hy: 2.5, duration: 0.9, ease: "power2.inOut" }, t2 + 0.05);
    tl.to(QS.crane.R, { tz: LANEZ, duration: 1.3, ease: "sine.inOut" }, t2 + 0.9);
    // hook.3: a row of older ships passes in silhouette, a steamer, then a sailing ship
    tl.set(QS.olds, { on: 1 }, at("hook.3", -0.2));
    tl.fromTo(QS.olds, { k: 0.05 }, { k: 0.92, duration: at("hook.5") - at("hook.3", -0.2), ease: "none", immediateRender: false }, at("hook.3", -0.2));
    tl.set(QS.olds, { on: 0 }, at("hook.5", 0.1));
    // hook.4: the word stays bright in its row; behind the berths the furnace glows once
    const r4 = sb.rows[2], w4 = "hilirisasi";
    r4.lastChild.innerHTML = r4.lastChild.textContent.replace(w4, '<b class="hlw">' + w4 + "</b>");
    const hw = r4.querySelector(".hlw"), tH = wx("hook.4", "hilirisasi");
    tl.fromTo(hw, { color: "#e3eaf2", textShadow: "0 0 0px rgba(255,236,200,0)" }, { color: "#FFF1D6", textShadow: "0 0 18px rgba(255,226,170,0.85)", duration: 0.4, immediateRender: false }, tH);
    tl.to(QS, { flare: 1.1, duration: 0.35, ease: "power2.out" }, tH + 0.15); tl.to(QS, { flare: 0, duration: 1.3, ease: "sine.in" }, tH + 0.55);
  }
  // ── hook.5 · the premise: ore slides into the furnace and ingots come out; a drum of dark oil pours into a still, clear bottles come
  //    out. The label stays on the furnace: what the word means. The camera passes close to both ──
  {
    const t5 = at("hook.5"), tN = wx("hook.5", "nickel", -0.2), tMet = wx("hook.5", "metal,"), tCr = wx("hook.5", "crude", -0.3), tCo = wx("hook.5", "cooking"), t6 = at("hook.6");
    // (from the south: each chain reads left to right, the belt's ore into the furnace and the ingots out; then the drum pouring into
    //  the still and the bottles out)
    // (from the south-west, clear of the mast: the belt's ore at the left, the furnace, the ingots at the right)
    camU(at("hook.5", -0.6), 1.6, { tx: FURN[0] + 0.3, ty: 1.1, tz: FURN[2] + 0.6, dist: 9.6, az: -20, el: 16, shiftX: 0, shiftY: 0.03 }, "power2.inOut");
    camU(at("hook.5", 1.0), tCr - 0.4 - at("hook.5", 1.0), { tx: FURN[0] + 0.5, dist: 9.2, az: -15, el: 15 }, "sine.inOut");
    tl.to(QS.ore, { smelt: 1, duration: 0.6 }, t5 + 0.3);
    tl.to(QS, { furnace: 0.8, duration: 1.2, ease: "sine.inOut" }, tN);
    tl.to(QS.ore, { ingots: 1, duration: 1.5, ease: "none" }, tMet - 0.2);
    const lb = lab3("<b>hilirisasi</b>processing at home before export", FURN[0] + 0.1, QT + 2.55, FURN[2] + 0.2, t5 + 0.7, tCr - 0.15, "big2 plate nw", { w: 430, dx: -215, dy: -70 });
    // (inland of the mast, in two moves: straight across, the camera went through its lattice)
    camU(tCr - 0.35, 0.75, { tx: FURN[0] + 1.2, dist: 6.2, az: -12, el: 13 }, "power1.in");
    camU(tCr + 0.4, 1.0, { tx: STILL[0] - 0.1, ty: 1.05, tz: STILL[2] + 0.3, dist: 5.6, az: 6, el: 12, shiftX: 0 }, "power1.out");
    camU(tCr + 1.4, t6 - tCr - 1.0, { tx: STILL[0] + 0.05, dist: 5.3, az: 2 }, "sine.inOut");
    tl.set(QS.key, { x: STILL[0] - 1.1, y: QT + 3.0, z: STILL[2] + 2.6, d: 9, k: 0 }, tCr - 0.7); tl.to(QS.key, { k: 28, duration: 0.8 }, tCr - 0.2); tl.to(QS.key, { k: 0, duration: 0.6 }, t6 - 0.1);      // (the refinery lit as the furnace is)
    tl.to(QS.still, { on: 1, duration: 0.4 }, tCr - 0.6);
    tl.to(QS.still, { pour: 1, duration: 0.9, ease: "power2.inOut" }, wx("hook.5", "palm", -0.1));
    tl.to(QS.still, { bottles: 1, duration: 0.9, ease: "none" }, tCo - 0.8);
    tl.to(QS.still, { pour: 0, duration: 0.6, ease: "sine.inOut" }, tCo + 0.3);
    tl.to(QS, { furnace: 0.35, duration: 1.0 }, t6);
  }
  // ── hook.6 · the camera rises to hold both ships; at the customs gate of each berth every container passes and is counted; two lit
  //    bars rise at the berths: what was sold and what was bought in 2025 (BPS's customs records) ──
  {
    const t6 = at("hook.6"), tC = wx("hook.6", "customs", -0.2), tX = wx("hook.6", "billion", -0.4, 1), tM = wx("hook.6", "billion", -0.4, 2), t7 = at("hook.7s");
    camU(t6 - 0.5, 2.6, { tx: 0, ty: 0.9, tz: -1.8, dist: 32, az: 0, el: 27, shiftX: 0, shiftY: 0.03 }, "power2.inOut");
    camU(t6 + 2.1, t7 - t6 - 2.3, { az: -6, dist: 30.5, el: 25 }, "sine.inOut");
    tl.to(QS.gate, { on: 1, duration: 0.7, ease: "power2.out" }, tC);
    const Y = F("year"), KB = 4.0 / (F("exports_musd") / 1000), hX = KB * F("exports_musd") / 1000, hM = KB * F("imports_musd") / 1000;
    const bX = addU({ kind: "bars", x: BARS.L[0], y: QT, z: BARS.L[2], bars: [{ x: 0, z: 0, w: 1.0, d: 1.0, h: hX, style: "rkCoral", grow: 0 }] }, t6, t7 + 0.6);
    const bM = addU({ kind: "bars", x: BARS.R[0], y: QT, z: BARS.R[2], bars: [{ x: 0, z: 0, w: 1.0, d: 1.0, h: hM, style: "rkBlue", grow: 0 }] }, t6, t7 + 0.6);
    tl.to(bX.bars[0], { grow: 1, duration: 1.1, ease: "power2.out" }, tX); tl.to(bM.bars[0], { grow: 1, duration: 1.1, ease: "power2.out" }, tM);
    tl.to([bX.bars[0], bM.bars[0]], { grow: 0, duration: 0.5, ease: "power2.in" }, t7 - 0.2);
    lab3("<small>sold, " + Y + "</small><b>US$" + Math.round(F("exports_musd") / 1000) + " billion</b>", BARS.L[0], QT + hX + 0.25, BARS.L[2], tX + 0.6, t7 - 0.2, "warm up plate nw", { w: 300, dy: -16 });
    lab3("<small>bought</small><b>US$" + Math.round(F("imports_musd") / 1000) + " billion</b>", BARS.R[0], QT + hM + 0.25, BARS.R[2], tM + 0.6, t7 - 0.2, "blue up plate nw", { w: 300, dy: -16 });
    credit(tC, t7 - 0.1, F("page_bps") + " · customs records · imports include freight and insurance");
    on(box(scene(t6, t7, "cut"), "madeline", MADE, LX, 772, 900), t6 + 0.8, t7 - 0.1);
    lab3("counted at customs", GATEX.L, QT + 2.1, LANEZ, tC + 0.6, wx("hook.6", "dollars", 0.2), "nm plate nw t28", { w: 300, dy: -34 });
  }
  // ── hook.7s · the glimpse of chapter 2: the quay in an older light; a ramp of logs runs to a ship and a barrier drops across it. The
  //    shot leaves before anything is built behind it ──
  {
    const t7 = at("hook.7s"), tB = wx("hook.7s", "logs.", -0.1), t8 = at("hook.8");
    oldOn(t7 - 0.5, 0.8, 0.9); oldOff(t8 - 0.4, 0.6);
    tl.set(QS.logs, { on: 1, ship: 1 }, t7 - 0.55);
    // (while the camera is at the log ramp the cranes run along their rails to park toward the sterns: the decks stay clear from above)
    tl.to(QS.crane.L, { dx: CPARK.L, duration: 3.0, ease: "sine.inOut" }, t7); tl.to(QS.crane.R, { dx: CPARK.R, duration: 3.0, ease: "sine.inOut" }, t7);
    camU(t7 - 0.6, 1.0, { tx: RAMPX + 0.8, ty: 1.0, tz: -1.6, dist: 12.5, az: 38, el: 14, shiftX: 0, shiftY: 0 }, "power2.inOut");
    camU(t7 + 0.4, t8 - t7 - 1.0, { tx: RAMPX + 0.6, tz: -1.9, dist: 11, az: 28, el: 12 }, "sine.inOut");
    lab3("logs", RAMPX + 0.2, QT + 1.5, -2.6, t7 + 0.6, t8 - 0.5, "nm plate nw t28", { w: 110, dy: -14 });
    tl.to(QS.logs, { barrier: 1, duration: 0.55, ease: "power2.in" }, tB);
    tl.set(QS.logs, { on: 0, ship: 0, barrier: 0 }, t8 + 0.2);
  }
  // ── hook.8 · the glimpse of the nickel chapters: a barrier drops across the ore loader and the heap turns toward the smelter; a lit
  //    bar of earnings climbs past a glass outline of its old height, a heap of ore and a price tag at its foot, unlabelled; "after
  //    paying for imports", a blue coal barge ties up. The shot leaves before either question is answered ──
  {
    const t8 = at("hook.8"), tBan = wx("hook.8", "ban", -0.1), tE = wx("hook.8", "earned", -0.2), tQ = wx("hook.8", "Was"), tI = wx("hook.8", "after", -0.2), t9 = at("hook.9");
    tl.set(QS.ore, { smelt: 0, load: 1, ingots: 0 }, t8 - 0.6); tl.set(QS, { furnace: 0.3 }, t8 - 0.6);
    // (close: the barrier across the loader at the left, the bar, and at its foot the heap of ore and the price tag; then, on "after
    //  paying for imports", along the quay to the jetty between the sterns, where the barge ties up)
    // (the whole bar in the frame with its glass outline, so the rise to five times reads against the old height; the heap and the
    //  tag at its foot stay above the subtitles)
    camU(t8 - 0.7, 1.1, { tx: -10.2, ty: 2.2, tz: -5.4, dist: 13.0, az: -4, el: 11, shiftX: 0, shiftY: 0 }, "power2.inOut");
    camU(t8 + 0.5, tI - t8 - 0.9, { tx: -10.0, ty: 2.1, dist: 12.5, az: 0, el: 10 }, "sine.inOut");
    camU(tI - 0.5, 1.3, { tx: 0.2, ty: 0.7, tz: 1.8, dist: 10, az: 20, el: 38 }, "power2.inOut");      // (the mast's lamps out of the frame)
    camU(tI + 0.9, t9 - tI - 1.2, { dist: 9.6, az: 16, el: 37 }, "sine.inOut");
    tl.to(QS.ore, { barrier: 1, duration: 0.55, ease: "power2.in" }, tBan);
    tl.to(QS.ore, { load: 0, duration: 0.5 }, tBan + 0.4); tl.to(QS.ore, { smelt: 1, duration: 0.8 }, tBan + 1.0);
    tl.to(QS, { furnace: 0.7, duration: 1.0 }, tBan + 1.2);
    const h0 = 0.62, h1 = h0 * F("nickel_x_ratio");
    const eb = addU({ kind: "bars", x: H8[0], y: QT, z: H8[2], bars: [{ x: 0, z: 0, w: 0.8, d: 0.8, h: h0, style: "rkCoral", grow: 0 }] }, t8, t9 + 1.0);
    const ol = addU({ kind: "outline", x: H8[0], y: QT, z: H8[2], w: 0.92, h: h0, d: 0.92, on: 0, color: 0xdfe6ee }, t8, t9 + 1.0);
    tl.to(QS.h8, { on: 1, duration: 0.6, ease: "back.out(1.5)" }, tE - 0.8);
    tl.to(eb.bars[0], { grow: 1, duration: 0.5 }, tE - 0.5); tl.to(ol, { on: 1, duration: 0.5 }, tE - 0.3);
    tl.to(eb.bars[0], { h: h1, duration: 1.8, ease: "power2.inOut" }, tE + 0.2);
    lab3("nickel export earnings<br>in each year’s dollars", H8[0] + 0.62, QT + h1 * 0.72, H8[2] + 0.4, tE + 0.6, tI - 0.6, "nm plate nw t28 left", { w: 360, dx: 20, dy: -34 });
    // the two questions: a soft light falls on the heap of ore, then on the price tag (no words on either)
    const sO = spot(H8[0] - 0.75, QT + 0.6, H8[2] + 0.55, t8, t9, { size: 1.15, color: 0xe6eef6, seed: 21 }), sP = spot(H8[0] + 0.85, QT + 0.9, H8[2] + 0.55, t8, t9, { size: 1.15, color: 0xe6eef6, seed: 22 });
    tl.to(sO, { on: 0.4, duration: 0.3 }, wx("hook.8", "nickel,", -0.2)); tl.to(sO, { on: 0, duration: 0.5 }, wx("hook.8", "or", 0.1));
    tl.to(sP, { on: 0.4, duration: 0.3 }, wx("hook.8", "prices?", -0.2)); tl.to(sP, { on: 0, duration: 0.5 }, wx("hook.8", "And", 0.2));
    tl.to(QS.barge, { k: 1, duration: 2.4, ease: "power2.out" }, tI - 0.5);
    tl.to(eb.bars[0], { grow: 0, duration: 0.4 }, t9 + 0.5); tl.to(ol, { on: 0, duration: 0.3 }, t9 + 0.5); tl.to(QS.h8, { on: 0, duration: 0.4 }, t9 + 0.5);
    tl.to(QS.barge, { k: 0, duration: 0.01 }, t9 + 0.3);
    tl.to(QS.ore, { barrier: 0, smelt: 0, duration: 0.01 }, t9 + 0.3); tl.to(QS, { furnace: 0.3, duration: 0.8 }, t9);
  }
  // ── hook.9 · the glimpse of the claims: a line of identical cargo tags sways on a wire, each a figure in billions, none with a name;
  //    small teal clips close on most of them as "match" is said. The shot leaves before any gauge is shown ──
  const TAGXS = F("tags_h9").map((t, k) => lerp(TAGW.x0, TAGW.x1, (k + 0.5) / F("tags_h9").length));
  {
    const t9 = at("hook.9"), tF = wx("hook.9", "figures", -0.1), tMa = wx("hook.9", "match", -0.15), t10 = at("hook.10");
    tl.to(QS.tags, { on: 1, duration: 0.7, ease: "power2.out" }, t9 - 0.5);
    tl.set(PQ.poles, { 0: 0, 1: 0 }, t9 - 0.6); tl.set(PQ.poles, { 0: 1, 1: 1 }, END("hook") + 0.6);      // (the two floodlight poles at the wire out: they washed out its first tags)
    const TXM = (TAGW.x0 + TAGW.x1) / 2;
    camU(t9 - 0.85, 2.0, { tx: TXM, ty: TAGW.y - 0.42, tz: TAGW.z, dist: 6.9, az: 2, el: 9, shiftX: 0, shiftY: 0.02 }, "power2.inOut");
    camU(t9 + 1.2, t10 - t9 - 1.4, { dist: 6.7, az: -2, el: 10 }, "sine.inOut");
    F("tags_h9").forEach((t, k) => { const v = t.bn >= 10 ? p1(t.bn).replace(/\.0$/, "") : t.bn >= 1 ? p1(t.bn) : String(Math.round(t.bn * 100) / 100);
      lab3(v, TAGXS[k], TAGW.y - 0.375, TAGW.z + 0.03, tF - 0.2 + k * 0.03, t10 + 0.2, "tagnum", { w: 72, dy: -12 }); });
    tag(scene(tF, t10, "cut"), "Nickel exports, as quoted", "figures in US$ billion · no names", LX, 150, tF + 0.2, tMa + 1.2, { w: 520 });
    const tD9 = wx("hook.9", "differ", -0.1); tl.to(QS.tags, { lit: 1, duration: 0.4 }, tD9); tl.to(QS.tags, { lit: 0, duration: 0.4 }, wx("hook.9", "yet", 0.1));      // (two figures for one year, billions apart)
    tag(scene(tD9, t10, "cut"), "", "the lit figures: all for " + F("year"), LX, 236, tD9 + 0.2, wx("hook.9", "yet", 0.5), { w: 620, cls: "t28" });
    tl.to(QS.tags, { clips: F("tags_h9").filter((t) => t.match).length, duration: 1.0, ease: "none" }, tMa);
  }
  // ── hook.10 · the promise: the search box again over the quay at dusk, both ships lit; on "check a claim yourself" one tag drops
  //    from the wire into the box ──
  {
    const t10 = at("hook.10"), tCh = wx("hook.10", "check", -0.1), tEnd = END("hook");
    camU(t10 - 0.6, 1.4, { tx: 0.6, ty: 1.6, tz: -0.6, dist: 27, az: 2, el: 8.5, shiftX: 0.12, shiftY: -0.1 }, "power2.inOut");
    camU(t10 + 0.8, tEnd - t10 - 0.6, { dist: 26, az: -3, el: 9.5 }, "sine.inOut");
    const m = scene(t10 - 0.4, tEnd + 0.4, "cut");
    const rb = recapAsk(m, ["hook.1", "hook.2", "hook.3", "hook.4"], { x: LX, y: 150, w: 1000, size: 28, t: t10 - 0.3, out: tEnd + 0.3, label: "What people ask" });
    // the tag that drops: the last on the wire leaves it, and a tag falls into the search bar
    tl.set(QS.tags, { drop: 1 }, tCh);
    const tg = box(m, "droptag", '<svg viewBox="0 0 40 52" aria-hidden="true"><path d="M12 2 H28 L38 16 V50 H2 V16 Z" fill="#D0B07C" stroke="#8A7550" stroke-width="1.5"/><circle cx="20" cy="12" r="3" fill="#2a3340"/></svg>', LX + 960, 40, 44);
    tl.fromTo(tg, { autoAlpha: 0, y: 0, rotation: -12 }, { autoAlpha: 1, y: 70, rotation: 6, duration: 0.55, ease: "power2.in", immediateRender: false }, tCh);
    tl.to(tg, { y: 132, scale: 0.6, rotation: 0, duration: 0.35, ease: "power2.out" }, tCh + 0.55);
    tl.to(tg, { autoAlpha: 0, duration: 0.3 }, tEnd + 0.1);                    // (it stays in the box to the end of the line)
    tl.to(QS.tags, { on: 0, duration: 0.6 }, tEnd - 0.2);
    chapKick("history", at("history.1", 2.2));
  }
