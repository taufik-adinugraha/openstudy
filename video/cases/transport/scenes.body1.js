  // ═════════════ 1 · the question ═════════════
  // Greater Jakarta in relief before dawn, its lights where people live coming on from the west; the four questions type into a
  // frosted search box (two lights pull out side by side on one road, a road of tail lights stands still under a clock's hand).
  // The premise: the thirteen tiles outlined and named, lines of light from where people live to where they work or study. The
  // dive to one street, which becomes the road: the hundred houses, the towers, the gantry of five dark lamps, named one by one,
  // "set before measuring". Three glimpses that hold back their key (the station, its gates and a bar past its 2019 outline, the
  // staircase rising into the dark; the hundred setting off, the motorbikes in, a handful of bus and train lights, most lights
  // not moved; a Sunday road, a veil and motes over the skyline, one thinning). The promise: the search box over the map, the
  // five lamps under it, a pin on one tile.
  {
    const tBox = at("hook.5", 0.15);
    const JX = 106.84, JY = -6.30;                                         // where the camera looks: Greater Jakarta's middle
    // (the camera looks a little west of the middle, so the city sits right of the search box and the two roads show)
    reliefOn(0, { camLon: JX - 0.2, camLat: -7.05, camAlt: 0.34, tgtLon: JX - 0.16, tgtLat: -6.22, fov: 34, night: 0.86, lightsK: 0.8, sweepLon: 106.0 }, 1.4);
    camR(0.2, tBox, { camLon: JX - 0.16, camLat: -6.98, camAlt: 0.30, tgtLon: JX - 0.13, tgtLat: -6.24 }, "sine.inOut");
    tl.to(RL, { sweepLon: 108.6, duration: 9.0, ease: "sine.inOut" }, 1.4);           // the first windows light, west to east
    tl.to(RL, { night: 0.8, duration: 6, ease: "sine.inOut" }, 6);
    const mq = scene(0, tBox + 0.4, "cut");
    on(box(mq, "madeline", MADE, LX, 96, 900), 0.5, tBox);
    searchAsk(mq, ["hook.1", "hook.2", "hook.3", "hook.4"], { x: LX, y: 170, w: 1080, size: 34, label: "What people ask", out: tBox });
    // (stage C, the panel's M20: the three suggestions were a 90 px streak and a small clock over a still map. Each now has its own
    //  picture in the right half, about 330 px tall, cleared before the next: two headlights pulling out side by side; a coin
    //  dropping at a fare gate and a pump's counter running; a queue of tail lights under a sweeping clock. Drawn, not data: no
    //  number in them)
    const S0 = UN["Jakarta Selatan"];
    const VX = 1300, VY = 206, VW = 440, VH = 330, VPX = VX + VW / 2, VPY = VY + VH * 0.42, BOT = VY + VH;
    const vign = (t0, t1, id) => { const g = layer(t0, t1, "zoom"), defs = svgEl("defs", {}, g);
      const cp = svgEl("clipPath", { id: "vgc-" + id }, defs); svgEl("rect", { x: VX, y: VY, width: VW, height: VH, rx: 28 }, cp);
      svgEl("rect", { x: VX - 6, y: VY - 6, width: VW + 12, height: VH + 12, rx: 32, class: "vg-halo" }, g);
      const inner = svgEl("g", { "clip-path": "url(#vgc-" + id + ")" }, g);
      return { g, defs, inner, id, rim: () => svgEl("rect", { x: VX, y: VY, width: VW, height: VH, rx: 28, class: "vg-rim" }, g) }; };
    const stops = (el0, ss) => ss.forEach(([o, c, a]) => svgEl("stop", { offset: o, "stop-color": c, "stop-opacity": a == null ? 1 : a }, el0));
    const lgrad = (v, k, ss, x2, y2) => { const id = v.id + "-" + k; stops(svgEl("linearGradient", { id, x1: 0, y1: 0, x2: x2 == null ? 0 : x2, y2: y2 == null ? 1 : y2 }, v.defs), ss); return "url(#" + id + ")"; };
    const rgrad = (v, k, ss) => { const id = v.id + "-" + k; stops(svgEl("radialGradient", { id }, v.defs), ss); return "url(#" + id + ")"; };
    const glow = (v, k, col) => rgrad(v, k, [[0, col, 0.85], [0.35, col, 0.32], [1, col, 0]]);
    // a night street in one-point perspective: the sky with the city's glow, a far skyline, a road of three lanes running to the
    // vanishing point; laneAt(f, u): where lane f (0 left .. 1 right) is at depth u (0 the vanishing point .. 1 the near edge)
    const laneAt = (f, u) => [VPX - 16 + 32 * f + ((VX - 70 + (VW + 140) * f) - (VPX - 16 + 32 * f)) * u, VPY + (BOT - VPY) * u];
    const street = (v) => {
      svgEl("rect", { x: VX, y: VY, width: VW, height: VH, fill: lgrad(v, "sky", [[0, "#04080f"], [0.4, "#111c30"], [0.42, "#0a0f17"], [1, "#0a0f17"]]) }, v.inner);
      svgEl("ellipse", { cx: VPX, cy: VPY, rx: 240, ry: 46, fill: rgrad(v, "cg", [[0, "#ffd49a", 0.3], [1, "#ffd49a", 0]]) }, v.inner);
      [[-196, 44, 26], [-160, 70, 22], [-128, 34, 20], [-96, 88, 26], [-62, 52, 18], [-30, 30, 16], [36, 40, 18], [70, 96, 24], [104, 58, 20], [140, 76, 26], [178, 40, 22], [206, 60, 18]]
        .forEach(([dx, h, w], k) => { svgEl("rect", { x: VPX + dx - w / 2, y: VPY - h, width: w, height: h, fill: "#0e1727" }, v.inner);
          if (k % 3 !== 1) svgEl("rect", { x: VPX + dx - 3, y: VPY - h + 10 + (k % 4) * 7, width: 5, height: 4, fill: "#ffe3b0", opacity: 0.55 }, v.inner); });
      const [a0, a1] = [laneAt(0, 0), laneAt(1, 0)], [b0, b1] = [laneAt(0, 1), laneAt(1, 1)];
      svgEl("polygon", { points: `${a0[0]},${a0[1]} ${a1[0]},${a1[1]} ${b1[0]},${b1[1]} ${b0[0]},${b0[1]}`, fill: lgrad(v, "road", [[0, "#0d121a"], [1, "#2b323d"]]) }, v.inner);
      [0, 1].forEach((f) => { const p = laneAt(f, 0), q = laneAt(f, 1); svgEl("line", { x1: p[0], y1: p[1], x2: q[0], y2: q[1], class: "vg-edge" }, v.inner); });
      [1 / 3, 2 / 3].forEach((f) => { const p = laneAt(f, 0.02), q = laneAt(f, 1); svgEl("line", { x1: p[0], y1: p[1], x2: q[0], y2: q[1], class: "vg-lane" }, v.inner); }); };
    // a moving thing on the street: a group drawn round its foot (0, 0) at full size, put at lane f and depth u, scaled with u
    // (its transform attribute, tweened as a string: GSAP's x/y/scale on these groups did not show)
    const atLane = (f, u) => { const [x, y] = laneAt(f, u); return { attr: { transform: `translate(${x.toFixed(1)} ${y.toFixed(1)}) scale(${u.toFixed(3)})` } }; };
    // hook.2 · two headlights pulling out side by side: a motorbike's single lamp (amber) and a bus's pair (teal), coming on
    const t2a = at("hook.2", 0.05), t3a = at("hook.3", -0.12), tGo2 = wx("hook.2", "bus", -0.1);
    const V2 = vign(t2a, t3a, "v2"); street(V2);
    const MOTO = svgEl("g", {}, V2.inner), BUS = svgEl("g", {}, V2.inner);
    svgEl("ellipse", { cx: 0, cy: 6, rx: 60, ry: 12, fill: glow(V2, "mp", "#ffcf7a") }, MOTO);
    svgEl("rect", { x: -9, y: -40, width: 18, height: 40, rx: 8, fill: "#151b24" }, MOTO);                             // the front wheel
    svgEl("path", { d: "M -21 -34 L 21 -34 L 17 -86 L -17 -86 Z", fill: "#1d2633" }, MOTO);                              // the apron
    svgEl("path", { d: "M -21 -34 L -27 -62 L -18 -84 L -17 -86 Z M 21 -34 L 27 -62 L 18 -84 L 17 -86 Z", fill: "#e9a23b" }, MOTO);   // the body panel's sides
    svgEl("rect", { x: -34, y: -98, width: 68, height: 6, rx: 3, fill: "#6f7c8c" }, MOTO);                               // the handlebar
    svgEl("circle", { cx: 0, cy: -78, r: 60, fill: glow(V2, "mg", "#ffd68a") }, MOTO);
    svgEl("circle", { cx: 0, cy: -78, r: 9, fill: "#fff6e2" }, MOTO);
    svgEl("ellipse", { cx: 0, cy: 8, rx: 150, ry: 16, fill: glow(V2, "bp", "#9fe9ff") }, BUS);
    svgEl("rect", { x: -78, y: -214, width: 156, height: 214, rx: 14, fill: "#1a2431" }, BUS);
    svgEl("rect", { x: -68, y: -200, width: 136, height: 84, rx: 8, fill: lgrad(V2, "ws", [[0, "#1f6f82"], [1, "#0d2a35"]]) }, BUS);     // the windscreen
    svgEl("rect", { x: -50, y: -210, width: 100, height: 9, rx: 3, fill: "#5fe3fb" }, BUS);                               // its sign
    svgEl("rect", { x: -78, y: -20, width: 156, height: 20, rx: 6, fill: "#10161f" }, BUS);
    [-52, 52].forEach((dx, k) => { svgEl("circle", { cx: dx, cy: -42, r: 54, fill: glow(V2, "bh" + k, "#c9f6ff") }, BUS); svgEl("circle", { cx: dx, cy: -42, r: 10, fill: "#f2fdff" }, BUS); });
    // (the two start side by side by the far end, at a stop; on "bus" they pull out together and come on)
    tl.set(MOTO, atLane(0.5, 0.2), 0); tl.set(BUS, atLane(0.83, 0.2), 0);
    tl.to(MOTO, Object.assign(atLane(0.5, 0.96), { duration: t3a - 0.3 - tGo2, ease: "power2.in" }), tGo2);
    tl.to(BUS, Object.assign(atLane(0.83, 0.9), { duration: t3a - 0.3 - tGo2, ease: "power2.in" }), tGo2);
    V2.rim();
    // hook.3 · a coin drops at a fare gate; beside it a fuel pump's counter runs (its segments, no digits)
    const t4a = at("hook.4", -0.12);
    const V3 = vign(t3a, t4a, "v3");
    svgEl("rect", { x: VX, y: VY, width: VW, height: VH, fill: lgrad(V3, "bg", [[0, "#070c15"], [0.62, "#121b2b"], [0.63, "#0e141d"], [1, "#1c232e"]]) }, V3.inner);
    svgEl("ellipse", { cx: VX + 130, cy: VY + 268, rx: 120, ry: 22, fill: glow(V3, "fp", "#7fe9ff") }, V3.inner);
    svgEl("ellipse", { cx: VX + 318, cy: VY + 270, rx: 110, ry: 22, fill: glow(V3, "pp", "#ffc46a") }, V3.inner);
    // the fare gate: a cabinet seen a little from above, its reader lit teal, a glass flap that opens as the coin goes in
    const FGx = VX + 92, FGy = VY + 262;
    svgEl("path", { d: `M ${FGx} ${FGy} L ${FGx} ${FGy - 120} L ${FGx + 70} ${FGy - 120} L ${FGx + 70} ${FGy} Z`, fill: "#2a3646" }, V3.inner);
    svgEl("path", { d: `M ${FGx} ${FGy - 120} L ${FGx + 22} ${FGy - 138} L ${FGx + 92} ${FGy - 138} L ${FGx + 70} ${FGy - 120} Z`, fill: "#3b4a5e" }, V3.inner);
    svgEl("path", { d: `M ${FGx + 70} ${FGy} L ${FGx + 70} ${FGy - 120} L ${FGx + 92} ${FGy - 138} L ${FGx + 92} ${FGy - 18} Z`, fill: "#1c2633" }, V3.inner);
    svgEl("rect", { x: FGx + 30, y: FGy - 133, width: 34, height: 6, rx: 2, fill: "#0b1118" }, V3.inner);                 // the slot
    const READ = svgEl("rect", { x: FGx + 12, y: FGy - 104, width: 46, height: 26, rx: 5, fill: "#35c6e0" }, V3.inner);
    const RFL = svgEl("circle", { cx: FGx + 35, cy: FGy - 91, r: 70, fill: glow(V3, "rf", "#7fe9ff"), opacity: 0 }, V3.inner);
    const FLAP = svgEl("rect", { x: FGx + 92, y: FGy - 96, width: 66, height: 58, rx: 6, fill: "#7fe9ff", opacity: 0.32, stroke: "#bff4ff", "stroke-width": 2 }, V3.inner);
    V.origin(FLAP, `${FGx + 92} ${FGy - 67}`);
    const COIN = svgEl("ellipse", { cx: FGx + 47, cy: FGy - 250, rx: 15, ry: 15, fill: "#f2c14e", stroke: "#a9781c", "stroke-width": 3 }, V3.inner);
    const tCoin = t3a + 0.1;
    tl.fromTo(COIN, { attr: { cy: FGy - 250 } }, { attr: { cy: FGy - 136 }, duration: 0.42, ease: "power2.in", immediateRender: false }, tCoin);
    [[0, 15], [0.12, 4], [0.24, 14], [0.36, 3]].forEach(([dt, ry]) => tl.to(COIN, { attr: { ry }, duration: 0.12, ease: "none" }, tCoin + dt));
    tl.to(COIN, { attr: { ry: 2 }, opacity: 0, duration: 0.12 }, tCoin + 0.42);
    tl.fromTo(RFL, { opacity: 0 }, { opacity: 1, duration: 0.1, immediateRender: false }, tCoin + 0.45); tl.to(RFL, { opacity: 0.35, duration: 0.5 }, tCoin + 0.6);
    tl.fromTo(FLAP, { scaleX: 1 }, { scaleX: 0.12, duration: 0.35, ease: "power2.out", immediateRender: false }, tCoin + 0.5);
    // the fuel pump: a tall body, its display lit amber, a hose to the nozzle in its holster; the display's segments run
    const PX = VX + 280, PY = VY + 266;
    svgEl("path", { d: `M ${PX} ${PY} L ${PX} ${PY - 176} Q ${PX} ${PY - 192} ${PX + 16} ${PY - 192} L ${PX + 76} ${PY - 192} Q ${PX + 92} ${PY - 192} ${PX + 92} ${PY - 176} L ${PX + 92} ${PY} Z`, fill: "#2a3646" }, V3.inner);
    svgEl("rect", { x: PX + 10, y: PY - 176, width: 72, height: 46, rx: 6, fill: "#1a1206" }, V3.inner);
    svgEl("circle", { cx: PX + 46, cy: PY - 153, r: 64, fill: glow(V3, "dg", "#ffb547"), opacity: 0.55 }, V3.inner);
    const SEG = Array.from({ length: 6 }, (_, k) => svgEl("rect", { x: PX + 16 + k * 10.5, y: PY - 166, width: 8, height: 26, rx: 2, fill: "#ffb547", opacity: 0.18 }, V3.inner));
    svgEl("rect", { x: PX + 92, y: PY - 120, width: 16, height: 40, rx: 4, fill: "#1c2633" }, V3.inner);
    svgEl("path", { d: `M ${PX + 100} ${PY - 80} C ${PX + 136} ${PY - 40}, ${PX + 130} ${PY + 6}, ${PX + 96} ${PY - 6}`, fill: "none", stroke: "#111821", "stroke-width": 7, "stroke-linecap": "round" }, V3.inner);
    for (let q = 0, t = t3a + 0.15; t < t4a - 0.05; q++, t += 0.085) SEG.forEach((s, k) => tl.set(s, { opacity: k <= q % 7 ? 0.95 : 0.18 }, t));
    V3.rim();
    // hook.4 · a queue of tail lights standing still, and a clock's hand sweeping over it
    const tJam = wx("hook.4", "jams", -0.4);
    const V4 = vign(t4a, tBox, "v4"); street(V4);
    const QUEUE = [[0.18, 0.95], [0.5, 0.93], [0.82, 0.97], [0.17, 0.72], [0.5, 0.7], [0.83, 0.74], [0.17, 0.55], [0.5, 0.53], [0.82, 0.57], [0.17, 0.42], [0.5, 0.41], [0.82, 0.44],
      [0.17, 0.32], [0.5, 0.31], [0.83, 0.34], [0.17, 0.24], [0.5, 0.24], [0.83, 0.26], [0.17, 0.18], [0.5, 0.17], [0.83, 0.19]];
    const TLS = [];
    QUEUE.forEach(([f, u], k) => { const g = svgEl("g", {}, V4.inner), w = 64 + (k % 3 === 1 ? 26 : 0);
      svgEl("rect", { x: -w / 2, y: -66, width: w, height: 58, rx: 10, fill: "#151d29" }, g);
      [-1, 1].forEach((s) => { svgEl("circle", { cx: s * (w / 2 - 9), cy: -26, r: 26, fill: glow(V4, "tl" + k + s, "#ffb547") }, g);
        TLS.push(svgEl("rect", { x: s * (w / 2 - 9) - 7, y: -30, width: 14, height: 8, rx: 3, fill: "#ffcf7a" }, g)); });
      tl.set(g, atLane(f, u), 0); });
    // (back to front, so the near ones cover the far ones)
    [...V4.inner.children].slice(-QUEUE.length).reverse().forEach((g) => V4.inner.appendChild(g));
    TLS.forEach((r, k) => tl.fromTo(r, { opacity: 0.75 }, { opacity: 1, duration: 0.5, ease: "sine.inOut", yoyo: true, repeat: 3, immediateRender: false }, t4a + 0.2 + (k % 5) * 0.11));
    const K4 = clockFace(V4.g, VX + VW - 70, VY + 72, 42);
    K4.set(5, 0, 0); K4.run(5, 6.5, tJam - 0.2, tBox - tJam - 0.2);
    V4.rim();

    // ── hook.5 · the premise: the thirteen tiles outlined and named; on "4.4" lines of light from where people live to where
    //    they work or study, each as wide as the number who make the trip; the camera rises to hold all thirteen ──
    const t5 = at("hook.5"), tCity = wx("hook.5", "cities", -0.2), t44 = wx("hook.5", "4.4", -0.1), t6 = at("hook.6");
    camR(tBox, t44 - tBox, { camLon: JX + 0.02, camLat: -7.24, camAlt: 0.62, tgtLon: JX, tgtLat: -6.40, fov: 34 }, "power2.inOut");
    camR(t44, t6 - t44 + 0.2, { camLon: JX + 0.04, camLat: -7.2, camAlt: 0.72, tgtLon: JX + 0.01, tgtLat: -6.41 }, "sine.inOut");
    tl.to(RL, { borders: 1, duration: 0.8, ease: "power2.out" }, tCity);
    tl.to(RL, { night: 0.6, duration: 3, ease: "sine.inOut" }, t5);
    D.units.forEach((u, i) => unitName(u.code, tCity + 0.05 * i, t6 + 0.4));
    // (stage C, the panel's M18: every line looked the same width and the brightest knot was in the east. Now each line's width is
    //  in proportion to its commuters, on a wide scale (linear, not square root), and its light too, so the largest, Depok to South
    //  Jakarta, is plainly the widest; it brightens again when its name comes, and the name is tied to it by a leader)
    const FLW = D.flows.filter((f) => f.n >= 30000), NMAX = D.flows[0].n;
    if (FLW[0].n !== NMAX || FLW[0].n !== F("largest_n")) throw new Error("the largest flow is no longer the first");
    const mixC = (a, b, t) => [16, 8, 0].reduce((c, s) => c + (Math.round(((a >> s) & 255) + (((b >> s) & 255) - ((a >> s) & 255)) * t) << s), 0);
    FLW.forEach((f, i) => { const d = Math.hypot(f.lon1 - f.lon0, f.lat1 - f.lat0), u = f.n / NMAX;
      const A = arc("flow-" + i, f.lon0, f.lat0, f.lon1, f.lat1, { lift: d * 0.16, r: 0.0075 * u, color: i === 0 ? 0x9fe9ff : mixC(0x123c4a, 0x47b8d4, u) });
      tl.to(A, { k: 1, duration: 1.1, ease: "power2.out" }, t44 + 0.25 + i * 0.07);
      tl.to(A, { k: 0, duration: 0.6 }, t6 + 0.2); });
    const F0 = FLW[0], d0 = Math.hypot(F0.lon1 - F0.lon0, F0.lat1 - F0.lat0), tLarge = t44 + 1.6;
    const HI = arc("flow-hi", F0.lon0, F0.lat0, F0.lon1, F0.lat1, { lift: d0 * 0.16, r: 0.0075 * 0.62, color: 0xe2fbff });
    tl.to(HI, { k: 1, duration: 0.7, ease: "power2.out" }, tLarge - 0.2); tl.to(HI, { k: 0, duration: 0.6 }, t6 + 0.2);
    const m5 = scene(t44 - 0.2, t6 + 0.4, "cut");
    tag(m5, "Commuters, every day", "<b>" + (F("commuters") / 1e6).toFixed(1) + " million</b><em>cross into another city or regency (kota or kabupaten) for work or school · BPS, " + F("survey_year") + "</em>",
      LX, 112, t44 + 0.2, t6 + 0.2, { cls: "big plate", w: 600 });
    credit(tCity + 0.3, t6 + 0.2, "Commuters: " + D.credits.bps + " · " + D.credits.map);
    // the widest line: Depok to South Jakarta, named once it is drawn, the name tied to the line's top by a leader
    const LDX = 200, LDY = 130;
    place(leader(LDX, LDY, 0, 26) + "<small>the largest flow</small>" + F("largest_from") + " to " + F("largest_to"), (F0.lon0 + F0.lon1) / 2, (F0.lat0 + F0.lat1) / 2,
      tLarge, t6 + 0.2, { cls: "plate tl nw", w: 330, dx: LDX, dy: LDY, alt: 0.04 + d0 * 0.08 });

    // ── hook.6 · the dive to one street, which becomes the road on the studio floor: the hundred houses, the highway, the towers;
    //    the gantry rises with five dark lamps, each named as it is said; a sealed card under it, "set before measuring" ──
    const tDive = t6 + 0.1, tCut = t6 + 1.45, t7 = at("hook.7", 0.3);
    camR(tDive, tCut - tDive, { camLon: S0.lon + 0.01, camLat: S0.lat - 0.02, camAlt: 0.012, tgtLon: S0.lon + 0.01, tgtLat: S0.lat + 0.0005 }, "power2.in");
    reliefOff(tCut + 0.05, 0.3);
    veilLight(tCut, { k: 0.75, in: 0.3, out: 0.55 });
    studioOn(tCut, { tx: 6, ty: 0, tz: 0.4, dist: 32, az: -6, el: 84, night: 0.45 }, 0.35);
    VROWS.forEach((it) => tl.set(it, { lit: 1 }, tCut));
    HUN.forEach((v) => { home(v, tCut - 0.05); vSet(v.it, tCut - 0.04); });
    const tAny = wx("hook.6", "any:", 0), tRid = wx("hook.6", "riders,", -0.15), tSh = wx("hook.6", "share", -0.1), tWk = wx("hook.6", "walk,", -0.35);
    const tSp = wx("hook.6", "speed", -0.1), tCo = wx("hook.6", "cost.", -0.1);
    camU(tCut + 0.1, tAny - tCut - 0.3, { tx: 9, ty: 1.0, tz: 0.6, dist: 48, az: -26, el: 30 }, "power2.inOut");           // the whole street: houses, gantry, towers
    camU(tAny - 0.15, tCo - tAny + 0.7, CAMG, "sine.inOut");                                                            // the gantry, its lamps left to right
    gantryRise(tAny - 0.9, 1.2);
    LAMP.forEach((L, i) => tl.to(L.W, { on: WK, duration: 0.6 }, tAny + 0.2 + i * 0.12));                  // the lamps, waiting to light
    [tRid, tSh, tWk, tSp, tCo].forEach((t, i) => lampName(i, t, t7 - 0.35));
    // (1 Dec, the owner: the sign on the beam was hidden behind the lamps: now a plate above the beam, over the middle lamp)
    lab3("set before measuring", GX + 0.3, GH + 0.95, GZ[2], tCo + 0.5, t7 - 0.2, "nm kick plate nw", { w: 380, dy: -6 });
    credit(tCut + 0.6, t7 - 0.25, "The five tests and their wordings: the study's plan, written before any result (October 2026)");
    studioOff(t7, 0.3);
    gantrySet(t7);

    // ── hook.7 · the glimpse of chapters 3 and 4: a train and a bus pull into the station; beads of light pass its gates; a lit bar
    //    rises past its glass outline of 2019; on "asks for more" a staircase of light rises behind into the dark, toward a far
    //    platform; the shot leaves before any share is shown ──
    const t8 = at("hook.8", 0.3), tAsk = wx("hook.7", "asks", -0.2), tMore7 = wx("hook.7", "riders", -0.3);
    studioOn(t7 + 0.05, { tx: 6.0, ty: 1.0, tz: 8.6, dist: 17, az: 14, el: 16, night: 0.45 }, 0.32);
    veilLight(t7 + 0.1, { k: 0.4, in: 0.2, out: 0.45 });
    stationOn(t7 - 0.02, 0.01); stationSigns(t7 + 0.2, t8);
    camU(t7 + 0.1, tAsk - t7 - 0.1, { tx: 9.5, ty: 1.2, tz: 8.8, dist: 18, az: 6, el: 15 }, "sine.inOut");
    camU(tAsk, t8 - 0.3 - tAsk, { tx: 26, ty: 2.6, tz: 10.0, dist: 34, az: -8, el: 11 }, "power2.inOut");                     // up and on to the stairs
    const TR7 = train(30, RAILZ, 4, "cyan", t7, t8, { pant: true, rot: 180 });
    vSet(TR7, t7); tl.to(TR7, { x: bayX(1) - STDX / 2 + 0.15, duration: 3.2, ease: "power2.out" }, t7 + 0.1);
    const BU7 = veh("bus", "teal", -8, BUSZ, t7, t8, { s: 1.5 }); vSet(BU7, t7); tl.to(BU7, { x: bayX(0) - 0.1, duration: 2.8, ease: "power2.out" }, t7 + 0.4);
    [0, 1, 2].forEach((k) => beads([[bayX(k) - 0.05, 0.4, STZ + 1.3], [bayX(k) - 0.05, 0.4, STZ + 0.35], [bayX(k) - 0.05, 0.4, STZ - 0.8]], "cyan", t7 + 1.6 + k * 0.3, tAsk, { n: 6, speed: 0.6 }));
    // the bar past its outline: boardings, 2019 as glass, then the lit bar for 2025 (to the same scale as riders.4)
    const KB = 3.2 / F("b2025"), BX7 = bayX(5) + 2.6, BZ7 = STZ - 0.2;
    const OUT7 = addU({ kind: "outline", x: BX7, y: 0, z: BZ7, w: 0.9, h: F("b2019") * KB, d: 0.9, on: 0, color: 0x9fe9ff }, t7, t8);
    tl.to(OUT7, { on: 0.9, duration: 0.5 }, t7 + 1.0);
    const BAR7 = cols3({ vals: [F("b2025")], x: BX7, dx: 0, z: BZ7, w: 0.8, K: KB, style: "cyan", laser: true }, t7, t8);
    BAR7.rise(0, tMore7, 1.4);
    stairsUp(tAsk + 0.2, 1.6);
    const STG = spot(STAIRTOP[0], STAIRTOP[1] + 0.2, STAIRTOP[2], tAsk, t8, { size: 5, color: 0xbff4ff, seed: 61 });
    tl.to(STG, { on: 0.9, duration: 0.8 }, tAsk + 1.6);
    studioOff(t8, 0.3);
    stairsDown(t8 + 0.02); stationOff(t8 + 0.02, 0.01);

    // ── hook.8 · the glimpse of chapter 6: the hundred houses; the motorbikes leave and reach the towers; behind them a handful of
    //    bus and train lights arrive; most of the houses' lights have not moved; the camera pushes in on one still house ──
    const t9 = at("hook.9", 0.3), tMoto8 = wx("hook.8", "motorbike", -0.3), tOj8 = wx("hook.8", "ojek", -0.3), tFew = wx("hook.8", "Few", -0.2), tMost = tFew + 1.3;
    studioOn(t8 + 0.05, { tx: -9, ty: 0.6, tz: 0.6, dist: 27, az: -6, el: 32, night: 0.45 }, 0.32);
    veilLight(t8 + 0.1, { k: 0.4, in: 0.2, out: 0.45 });
    // (B1 fix: in the widest shot the motorbikes were specks; the camera now comes in low and rides with them to the towers)
    camU(tMoto8 - 0.3, 0.9, { tx: -8, ty: 0.4, tz: 1.6, dist: 12.5, az: -24, el: 17 }, "power2.inOut");
    camU(tMoto8 + 0.6, tOj8 - tMoto8 - 0.8, { tx: 29, ty: 0.5, tz: 0.8, dist: 13.5, az: -16, el: 18 }, "sine.inOut");    // with the motorbikes, to the towers
    const STILLH = HOUSES[3 * HCOLS + 15];
    camU(tMost - 0.4, 1.6, { tx: -9, ty: 0.6, tz: 0.6, dist: 26, az: -4, el: 30 }, "power2.inOut");                     // back: most lights have not moved
    camU(tMost + 1.25, t9 - 0.4 - tMost - 1.25, { tx: STILLH.door[0], ty: 0.35, tz: STILLH.door[2], dist: 6.5, az: -14, el: 14 }, "sine.inOut");
    const OWN8 = HUN.filter((v) => v.col === "amber"), REST8 = HUN.filter((v) => v.col !== "amber");
    REST8.forEach((v) => vOff(v.it, t8 + 0.02, 0.01));
    OWN8.forEach((v, k) => { const t = tMoto8 + (19 - v.H.c) * 0.05 + v.H.r * 0.03, z1 = laneZ(v.H.r);
      tl.to(v.it, { z: z1, duration: 0.25 }, t); tl.to(v.it, { x: TOWX - 5 - (k % 4) * 0.6, z: laneC((k * 3) % NL) * 0.9, duration: 2.6 + (19 - v.H.c) * 0.03, ease: "power1.inOut" }, t + 0.2); });
    // the bus and train trips of the same hundred: a teal light at every door; eight arrive with the motorbikes, fifty-three well
    // after; thirty-nine never move (the split the race of chapter 6 draws: F race_* and w4)
    const NFAST = Math.round(F("w4_pct")), NNONE = Math.round(F("w4_noroute")), NSLOW = HN - NFAST - NNONE;
    const ordT = Array.from({ length: HN }, (_, i) => i), rT = V.rng(77);
    for (let i = HN - 1; i > 0; i--) { const j = Math.floor(rT() * (i + 1)); [ordT[i], ordT[j]] = [ordT[j], ordT[i]]; }
    // (an ojek at one of the doors, on "ojek": it waits there and leaves with that door's light)
    if (ordT.slice(0, NFAST + NSLOW).includes(STILLH.i)) { const a = ordT.indexOf(STILLH.i), b = HN - 1; [ordT[a], ordT[b]] = [ordT[b], ordT[a]]; }
    const HO8 = HOUSES[ordT.slice(NFAST, NFAST + NSLOW).find((h) => HOUSES[h].r === 4 && HOUSES[h].c > 2 && HOUSES[h].c < 17) ?? ordT[NFAST]], kO8 = ordT.indexOf(HO8.i);
    const OJ8 = veh("ojek", "teal", HO8.door[0] - 3.2, laneZ(HO8.r), t8, t9, { s: 1.4 }); vSet(OJ8, tOj8 - 0.2);
    tl.to(OJ8, { x: HO8.door[0] + 0.1, duration: 0.9, ease: "power2.out" }, tOj8);
    tl.to(OJ8, { x: HO8.door[0] + 8, duration: 1.6, ease: "power1.in" }, tFew + 0.5);
    camU(tOj8 - 0.15, 1.1, { tx: HO8.door[0] + 0.4, ty: 0.4, tz: laneZ(HO8.r), dist: 9, az: -18, el: 20 }, "power2.inOut");
    camU(tOj8 + 1.0, tFew - tOj8 - 0.1, { az: -10, dist: 8.6 }, "sine.inOut");
    const TL8 = HOUSES.map((H) => addU({ kind: "lights", n: 1, w: 0, d: 0, x: H.door[0], y: 0.2, z: H.door[2] + 0.2, size: 3.0, color: 0x35c6e0, k: 1, t: 0, on: 0, seed: 5 + H.i }, t8, t9));
    TL8.forEach((L, i) => tl.to(L, { on: 0.95, duration: 0.4 }, t8 + 0.4 + (i % 10) * 0.02));
    ordT.forEach((h, k) => { const L = TL8[h], H = HOUSES[h]; if (k >= NFAST + NSLOW) return;
      const t = k < NFAST ? tMoto8 + 0.4 + k * 0.2 : tFew + 0.6 + (k - NFAST) * 0.03, d = k < NFAST ? 2.8 : 3.4;
      tl.to(L, { z: laneZ(H.r) + 0.2, duration: 0.25 }, t); tl.to(L, { x: TOWX - 4.5, z: laneC(k % NL) * 0.8, duration: d, ease: "power1.inOut" }, t + 0.2); });
    studioOff(t9, 0.3);
    OWN8.forEach((v) => home(v, t9 + 0.02)); HUN.forEach((v) => vOff(v.it, t9 + 0.02, 0.01));

    // ── hook.9 · the glimpse of chapter 9: the road on a Sunday, almost empty; over the skyline a thin veil and a drift of fine
    //    motes; one of the two thins, the other hangs as it was; neither is named ──
    const t10 = at("hook.10", 0.3), tLow = wx("hook.9", "lower.", -0.3), tAno = wx("hook.9", "Another", 0);
    studioOn(t9 + 0.05, { tx: TOWX - 4, ty: 3.2, tz: 1.0, dist: 24, az: -32, el: 6, night: 0.5 }, 0.32);
    veilLight(t9 + 0.1, { k: 0.4, in: 0.2, out: 0.45 });
    camU(t9 + 0.1, t10 - 0.4 - t9, { tx: TOWX - 2, ty: 3.6, dist: 22, az: -22, el: 8 }, "sine.inOut");
    const SUN9 = [veh("car", "amber", 22, laneC(3), t9, t10), veh("moto", "amber", 28, laneC(6), t9, t10), veh("bus", "teal", 16, laneC(8), t9, t10, { s: 1.4 })];
    SUN9.forEach((v, k) => { vSet(v, t9); tl.to(v, { x: "+=9", duration: t10 - t9, ease: "none" }, t9); });
    tl.set(VEIL, { on: 0 }, t9); tl.to(VEIL, { on: 1, duration: 1.0 }, t9 + 0.3); tl.to(VEIL, { on: 0.28, duration: 1.4, ease: "sine.inOut" }, tLow);
    tl.to(MOTES, { on: 0.9, duration: 1.0 }, t9 + 0.5);                                            // (the motes hang as they were)
    studioOff(t10, 0.3);
    tl.set([VEIL, ...MOTES], { on: 0 }, t10 + 0.02);

    // ── hook.10 · the promise: the search box over the map with the five lamps in a row under it, still dark; on "your own city's
    //    commute" a pin of light drops on one tile and its outline lights ──
    const tEnd = at("hook.10", 0) - 0.2, tCom = wx("hook.10", "commute.", -0.5), tOut10 = BEG("commute") + 2.4;
    reliefOn(t10 + 0.05, { camLon: JX, camLat: -7.15, camAlt: 0.66, tgtLon: JX, tgtLat: -6.33, fov: 34, night: 0.7, lightsK: 1, borders: 0.7 }, 0.4);
    veilLight(t10 + 0.1, { k: 0.4, in: 0.2, out: 0.45 });
    const m10 = scene(t10, tOut10, "cut");
    recapAsk(m10, ["hook.1", "hook.2", "hook.3", "hook.4"], { x: LX, y: 150, w: 940, size: 28, label: "What people ask", t: t10 + 0.1, out: tOut10 - 0.3 });
    const LR = box(m10, "lamprow plate", LAMPN.map((n) => '<span class="lmp"><i></i>' + n + "</span>").join(""), LX, 548, 1100);   // (on a dark plate: clear of the lights)
    on(LR, t10 + 0.9, tOut10 - 0.3, { y: 10, in: 0.4 });
    const PC = UN["Kota Bekasi"], PIN = mk(PC.lon, PC.lat, { h: 0.05, size: 0.3 });
    tl.to(PIN, { on: 1, duration: 0.5, ease: "power2.out" }, tCom); tl.fromTo(PIN, { pulse: 0 }, { pulse: 3, duration: 3, ease: "none", immediateRender: false }, tCom);
    tl.set(RL, { hot: ["Kota Bekasi", "-"] }, tCom - 0.05); tl.to(RL, { hotK: 0.6, duration: 0.5 }, tCom);
    tl.to(PIN, { on: 0, duration: 0.5 }, tOut10); tl.to(RL, { hotK: 0, duration: 0.5 }, tOut10);
  }
