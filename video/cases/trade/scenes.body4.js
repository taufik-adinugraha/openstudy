  // ═════════════ 4 · the trade network ═════════════
  // One unbroken flight (DIRECTION.md section 3, chapter 4). From today.6's rest the camera rises along the lane to China to the real
  // Earth of today.5. On "network" the lanes lift off as threads of light and the sixty economies' lights rise from their places on
  // the Earth; the Earth dims and falls away; the lights drift to the places the page's seeded layout gives them and stop. From
  // there the network stands in the studio (the camera hands over with the same view, so nothing jumps): sixty points of light in
  // dark space, 380 threads, a point's size its PageRank in the year on the counter, Indonesia warm white. The counter spins back to
  // 1995 and runs forward with the voice while the camera flies through the middle; Indonesia's rank rides beside it; a glass ring
  // holds its 1995-1997 size. The groups take their colours one after another (violet with Indonesia, rose, pale sky, sand) inside
  // a soft glow round each member; between the two windows the colours change at one even pace and Indonesia's own threads change
  // width with their shares (Japan thins, China widens). A hundred pulses of nickel leave Indonesia, 72 down the thread to China; China's lithium-ion cells leave its far
  // side as hollow rings, a dark gap between the streams. In short: the whole network turning; then the dive into Indonesia's light,
  // the quay opening beneath, over the ore heap. No teal, no amber: these results have no pass mark. It is not a map: the points
  // stand where the page's layout puts them, in the studio, and the tag of graph.1 says so on screen.
  {
    const c0 = BEG("graph"), g1 = at("graph.1"), g2 = at("graph.2"), g3 = at("graph.3"), g4 = at("graph.4"), g5 = at("graph.5"), g6 = at("graph.6"), cEnd = END("graph");
    const NP3 = (i) => { const p = nodeP(i); return [p[0], NETY + p[1], p[2]]; };
    const RANK = F("rank_by_year"), P10 = F("partners10m_by_year");
    Object.keys(RANK).forEach((y) => { if (NODES[IDN].xr[+y - Y0] !== RANK[y]) throw new Error("the page's rank for Indonesia differs from TR-N1 in " + y); });
    const ord = (n) => n + (n % 100 >= 11 && n % 100 <= 13 ? "th" : ["th", "st", "nd", "rd"][n % 10] || "th");
    const rad = (i, y) => KR * Math.sqrt(scoreAt(i, y) || NODES[i].xs.find((v) => v != null));
    const top10 = (y) => NODES.map((n, i) => [n.xr[y - Y0], i]).filter(([r]) => r != null && r <= 10).map(([, i]) => i);
    const byName = (nm) => { const i = NODES.findIndex((n) => n.name === nm); if (i < 0) throw new Error("no point named " + nm); return i; };
    const tD = end("graph.6", 1.0), tQ = tD + 1.25;        // the dive into Indonesia's light, and the quay beneath it
    const netTag = (kicker, html, t0, t1, o) => tag(scene(t0 - 0.05, t1 + 0.4, "cut"), kicker, html, LX, (o && o.y) || 150, t0, t1, { w: (o && o.w) || 640, cls: "net" });

    // ── where things will be seen. The camera's moves in the network are recorded as they are made (camN), so that the names can be
    //    laid out, after the chapter's last move, where each point will be on the frame at every moment its name shows. The camera
    //    is placed as the kit's studio places it (studio3d.js, apply: az, el and dist round the target, fov 30, shiftX and shiftY in
    //    frames), and each move runs from where the camera was when it began, as GSAP runs it ──
    const TAN = Math.tan(15 * Math.PI / 180), CT = [];
    const camN = (t, d, cam, ease) => { CT.push({ t, d: Math.max(0.3, d), cam, ease: ease || "sine.inOut" }); camU(t, d, cam, ease); };
    const EZ = { "sine.inOut": (k) => 0.5 - Math.cos(Math.PI * k) / 2, "power2.inOut": (k) => (k < 0.5 ? 4 * k * k * k : 1 - Math.pow(2 - 2 * k, 3) / 2),
      "power2.in": (k) => k * k * k, "power2.out": (k) => 1 - Math.pow(1 - k, 3) };
    let CAM0 = null, CS = null;
    const camAt = (t) => {
      if (!CS) { const L = CT.slice().sort((a, b) => a.t - b.t), from = [];
        const run = (tt, n) => { const s = Object.assign({}, CAM0);
          for (let j = 0; j < n; j++) { const e = L[j]; if (tt <= e.t) continue; const q = (EZ[e.ease] || EZ["sine.inOut"])(Math.min(1, (tt - e.t) / e.d));
            Object.keys(e.cam).forEach((p) => { s[p] = from[j][p] + (e.cam[p] - from[j][p]) * q; }); }
          return s; };
        L.forEach((e, j) => { from[j] = run(e.t, j); }); CS = { run: (tt) => run(tt, L.length), memo: new Map() }; }
      const k = Math.round(t * 20); if (!CS.memo.has(k)) CS.memo.set(k, CS.run(k / 20)); return CS.memo.get(k); };
    const proj = (c, P) => { const az = c.az * Math.PI / 180, el = c.el * Math.PI / 180, d = c.dist;
      const e = [c.tx + d * Math.cos(el) * Math.sin(az), c.ty + d * Math.sin(el), c.tz + d * Math.cos(el) * Math.cos(az)];
      const f = [c.tx - e[0], c.ty - e[1], c.tz - e[2]], fl = Math.hypot(f[0], f[1], f[2]); f[0] /= fl; f[1] /= fl; f[2] /= fl;
      const rl = Math.hypot(f[2], f[0]) || 1, r = [-f[2] / rl, 0, f[0] / rl], u = [-r[2] * f[1], r[2] * f[0] - r[0] * f[2], r[0] * f[1]];
      const v = [P[0] - e[0], P[1] - e[1], P[2] - e[2]], z = v[0] * f[0] + v[1] * f[1] + v[2] * f[2];
      const X = v[0] * r[0] + v[2] * r[2], Y = v[0] * u[0] + v[1] * u[1] + v[2] * u[2];
      return { x: 960 + (540 * X) / (z * TAN) + (c.shiftX || 0) * 1920, y: 540 - (540 * Y) / (z * TAN) + (c.shiftY || 0) * 1080, z }; };
    // a camera that holds a set of points inside a box of the frame, looking at their middle from az and el: the nearest that fits
    // (the box's middle made the frame's by shiftX and shiftY)
    const fitCam = (ids, az, el, bx, year, qn) => { let ps = ids.map(NP3), m = [0, 1, 2].map((k) => ps.reduce((s, p) => s + p[k], 0) / ps.length);
      if (qn) { const ds = ids.map((i, k) => [Math.hypot(ps[k][0] - m[0], ps[k][1] - m[1], ps[k][2] - m[2]), i]).sort((a, b) => a[0] - b[0]);
        ids = ds.slice(0, Math.max(2, Math.round(ds.length * qn))).map(([, i]) => i); }
      const sx = ((bx[0] + bx[2]) / 2 - 960) / 1920, sy = ((bx[1] + bx[3]) / 2 - 540) / 1080;
      let lo = 0.4, hi = 14;
      for (let it = 0; it < 32; it++) { const d = (lo + hi) / 2, c = { tx: m[0], ty: m[1], tz: m[2], az, el, dist: d, shiftX: sx, shiftY: sy };
        const ok = ids.every((i) => { const q = proj(c, NP3(i)); if (q.z <= 0.1) return false; const rp = (rad(i, year) * 540) / (q.z * TAN);
          return q.x - rp >= bx[0] && q.x + rp <= bx[2] && q.y - rp >= bx[1] && q.y + rp <= bx[3]; });
        if (ok) hi = d; else lo = d; }
      return { tx: m[0], ty: m[1], tz: m[2], az, el, dist: hi * 1.04, shiftX: sx, shiftY: sy }; };

    // ── the names on the points. Each name takes, in turn (Indonesia, China, the names the lines say, then the others), the first
    //    of twelve places round its point that stays clear, through its whole time on screen, of the names already placed, of the
    //    plates that stand where they are put (the rank, the held ranks, the gap), of the tags, the counter and its note, the credit,
    //    the subtitles and the brand; with none clear, the least covered. A name shown over several shots glides to its next place
    //    while the camera moves ──
    const ZONES = [[100, 60, 790, 345], [100, 596, 560, 722], [100, 740, 830, 806], [70, 812, 430, 864], [0, 852, 1920, 1080], [1600, 0, 1920, 92]];
    const FIX = [], REQ = []; let KEY = 0;
    const nm = (i, segs, o) => { o = o || {}; const key = ++KEY, w = Math.round((i === IDN ? 11.4 : 10.6) * NODES[i].name.length + 22);
      segs.forEach(([t0, t1, year]) => { if (t1 - t0 > 0.5) REQ.push({ i, t0, t1, year: year || 2024, key, cls: o.cls || "", pri: o.pri == null ? 3 : o.pri, w, h: 29 }); }); };
    const fixAt = (i, t0, t1, ox, oy, w, h) => FIX.push({ i, t0, t1, ox, oy, w, h });
    const fixP = (P, t0, t1, ox, oy, w, h) => FIX.push({ P, t0, t1, ox, oy, w, h });
    const cover = (a, b) => Math.max(0, Math.min(a[2], b[2]) - Math.max(a[0], b[0]) + 10) * Math.max(0, Math.min(a[3], b[3]) - Math.max(a[1], b[1]) + 6);
    const rectAt = (q, t, ox, oy) => { const p = proj(camAt(t), q.P || NP3(q.i)); if (p.z < 0.08) return null; ox = ox == null ? q.ox : ox; oy = oy == null ? q.oy : oy;
      return [p.x + ox - q.w / 2, p.y + oy - q.h / 2, p.x + ox + q.w / 2, p.y + oy + q.h / 2]; };
    const layNames = () => {
      const placed = FIX.slice();
      REQ.slice().sort((a, b) => a.pri - b.pri || a.t0 - b.t0).forEach((q) => {
        const n = Math.max(3, Math.min(9, Math.ceil((q.t1 - q.t0) / 0.8))), ts = [];
        for (let k = 0; k < n; k++) ts.push(q.t0 + 0.3 + ((q.t1 - q.t0 - 0.5) * k) / (n - 1));
        const pm = proj(camAt((q.t0 + q.t1) / 2), NP3(q.i)), g = Math.min(90, (rad(q.i, q.year) * 540 * 1.05) / (Math.max(0.08, pm.z) * TAN)) + 9, W2 = q.w / 2, H2 = q.h / 2, gd = g * 0.72;
        const CAND = [[g + W2, -H2 * 0.6], [-(g + W2), -H2 * 0.6], [gd + W2, -(gd + H2)], [-(gd + W2), -(gd + H2)], [gd + W2, gd + H2], [-(gd + W2), gd + H2],
          [0, -(g + H2)], [0, g + H2], [g + W2, -(g + q.h * 1.6)], [-(g + W2), -(g + q.h * 1.6)], [g + W2, g + q.h * 1.6], [-(g + W2), g + q.h * 1.6]];
        let best = CAND[0], bestS = Infinity;
        CAND.forEach(([ox, oy], ci) => { let s = ci * 0.5;
          ts.forEach((t) => { const R = rectAt(q, t, ox, oy); if (!R) return;
            if (R[0] < 24 || R[2] > 1896 || R[1] < 24) s += 4000;
            ZONES.forEach((Z) => { s += cover(R, Z); });
            placed.forEach((o) => { if (t < o.t0 || t > o.t1) return; const B = rectAt(o, t); if (B) s += 2 * cover(R, B); }); });
          if (s < bestS) { bestS = s; best = [ox, oy]; } });
        q.ox = best[0]; q.oy = best[1]; placed.push(q); });
      // one plate for each name (its box 240 wide, the name centred in it), gliding to its next place between its windows
      const byKey = new Map(); REQ.forEach((q) => { if (!byKey.has(q.key)) byKey.set(q.key, []); byKey.get(q.key).push(q); });
      byKey.forEach((segs) => { segs.sort((a, b) => a.t0 - b.t0); const s0 = segs[0], P = NP3(s0.i);
        label3d("studio", plated(NODES[s0.i].name, "plate"), { x: P[0], y: P[1], z: P[2], dx: s0.ox - s0.w / 2 - 3, dy: s0.oy - s0.h / 2 }, s0.t0, segs[segs.length - 1].t1,
          { cls: "netnm plate nw" + (s0.i === IDN ? " idn" : "") + (s0.cls ? " " + s0.cls : ""), w: s0.w + 6 });
        const A = D3.anchors[D3.anchors.length - 1];
        for (let k = 1; k < segs.length; k++) tl.to(A, { dx: segs[k].ox - s0.w / 2 - 3, dy: segs[k].oy - segs[k].h / 2, duration: 0.8, ease: "sine.inOut" }, segs[k].t0 - 0.4); }); };

    // ── the lead: from today.6's rest the camera rises along the lane to China; the real Earth of today.5, with its lanes ──
    const tSw0 = c0 + 1.5, LON1 = 101, LAT1 = 15, DIST1 = 4.6, A0 = LON1 + 90;
    chapKick("graph", g1 + 1.6);
    camU(c0 + 0.05, tSw0 - c0, { tx: 0, ty: 0.8, tz: 9, dist: 50, el: 87, az: 0 }, "power2.in");
    veilLight(tSw0, { k: 0.8, in: 0.3, out: 0.5 });
    tl.set(U, { on: 0 }, tSw0); tl.set(QS, { lane: 0 }, tSw0);
    tl.set(GS, { lanes: 1, buy: 1, year: F("year"), deck: 0, rise: 0, nodes: 0, lift: 0, morph: 0, threads: 0, dim: 0, drop: 0, stars: 1, earth: 1 }, tSw0);
    tl.set(SP, { on: 1, rot: 0, chase: 0, lookR: 0, shiftX: 0, shiftY: 0, fov: 30, sunLon: 112, sunLat: 6, clouds: 0.4, camLon: D.home[0], camLat: D.home[1], camDist: 1.25 }, tSw0);
    space(tSw0 + 0.05, g1 - tSw0 + 0.6, { camLon: 114, camLat: 10, camDist: 2.6 }, "power2.out");
    // ── graph.1: on "network" the lanes lift off as threads and the economies' lights rise; the Earth dims and falls away; the lights
    //    drift to the layout's places and stop: the only time a point moves ──
    const tNet = wx("graph.1", "network:", -0.1), tEv = wx("graph.1", "every", -0.2, 1), tWh = wx("graph.1", "Where", -0.2), tAb = wx("graph.1", "About", -0.1), tChi = wx("graph.1", "China.", -0.3);
    tl.to(GS, { rise: 1, duration: 1.4, ease: "power1.in" }, tNet);
    tl.to(GS, { nodes: 1, duration: 0.9 }, tNet + 0.1); tl.to(GS, { lift: 1, duration: 1.6, ease: "power2.out" }, tNet + 0.1);
    tl.to(GS, { dim: 1, stars: 0, duration: 1.4, ease: "sine.inOut" }, tNet + 0.9);
    tl.to(GS, { drop: 4.5, duration: 2.2, ease: "power2.in" }, tNet + 1.4);
    tl.to(GS, { morph: 1, duration: 3.4, ease: "sine.inOut" }, tNet + 1.1);
    tl.to(GS, { threads: 1, duration: 2.2, ease: "sine.inOut" }, tNet + 1.9);
    tl.to(GS, { bloomK: 0.26, bloomT: 0.97, duration: 2.4, ease: "sine.inOut" }, tNet + 1.0);      // (the space world's bloom at the network's by the hand-over)
    tl.set(GS, { earth: 0 }, tNet + 3.7);
    const tSW = tNet + 4.7;                                // the hand-over to the studio: the same view
    space(tNet + 0.5, tSW - tNet - 0.5, { camLon: LON1, camLat: LAT1, camDist: DIST1 }, "sine.inOut");
    tl.set(SP, { on: 0 }, tSW); tl.set(GS, { nodes: 0 }, tSW + 0.05);
    CAM0 = { tx: 0, ty: NETY, tz: 0, az: A0, el: LAT1, dist: DIST1, shiftX: 0, shiftY: 0 };
    tl.set(U, Object.assign({ on: 1, fov: 30 }, CAM0), tSW);
    tl.set(NS, { show: 1, year: 2024, threads: 1, threadK: 1, all: 1, nodes: 1, idn: 1 }, tSW);
    tl.set(QS, { show: 0 }, tSW); tl.set([SKY, SEA], { on: 0 }, tSW); tl.set(GS, { bloomK: 0.62, bloomT: 0.9 }, tSW + 0.3);
    // (closer: the nearest 72 percent of the points held in the frame right of the words, the far ones free to leave it)
    camN(tSW + 0.05, g2 - tSW + 0.2, fitCam(NODES.map((_, i) => i), A0 + 16, 16, [620, 60, 1860, 850], Y1, 0.72), "sine.inOut");
    netTag("Network", "each point an economy, each thread the trade between two", tEv, tWh - 0.3, { w: 560 });
    netTag("The " + F("net_shown") + " largest trading economies", "of more than " + F("econ_floor100") + " · placed by who trades with whom, not by the map<em>threads: trade in " + F("net_links_window").replace("-", "–") + "</em>", tWh, g2 - 0.4, { w: 640 });
    tl.to(NS, { vflash: 0.75, duration: 0.9, ease: "sine.inOut" }, tAb + 0.6); tl.to(NS, { vflash: 0, duration: 1.4, ease: "sine.inOut" }, tChi + 0.9);
    // names: Indonesia and China, which the line names, and, quieter, the three highest-ranked others of the last year
    const r24 = NODES.map((n, i) => [n.xr[Y1 - Y0], i]).filter(([r, i]) => r != null && i !== IDN && i !== CHN).sort((a, b) => a[0] - b[0]).slice(0, 3).map(([, i]) => i);
    nm(CHN, [[tSW + 0.4, g2 + 0.2, Y1]], { pri: 1 });
    r24.forEach((i, k) => nm(i, [[tSW + 0.5, g2 + 0.2, Y1]], { cls: "dim", pri: 3 + k / 10 }));
    credit(tNet + 0.4, tQ, "CEPII, BACI · " + Y0 + "–" + Y1);

    // ── graph.2: the counter, large and low in the frame, spins back to 1995; the points take their 1995 sizes and the threads fall to
    //    a faint trace. Then the years run forward with the voice while the camera flies through the middle, between the largest
    //    points, and ends beside Indonesia; its rank rides beside it. "24th": a glass ring at its 1995-1997 size; "25th": its point
    //    at its 2022-2024 size inside it. Then the buyers of at least US$10 million, and the rank by export value ──
    const tPR = wx("graph.2", "PageRank", -0.3), tOf = wx("graph.2", "Of", -0.1), t24 = wx("graph.2", "24th", -0.1), t25 = wx("graph.2", "25th", -0.1), tR2 = end("graph.2", -0.5);
    const tR1 = t25 - 0.2;
    tl.to(NS, { year: Y0, duration: 1.4, ease: "power2.inOut" }, g2 + 0.1); tl.to(NS, { threadK: 0.15, duration: 0.9 }, g2 + 0.1);
    tl.to(NS, { year: 2023, duration: tR1 - tOf, ease: "none" }, tOf); tl.to(NS, { year: Y1, duration: tR2 - tR1, ease: "none" }, tR1);
    tl.to(NS, { threadK: 1, duration: tR2 - tOf, ease: "none" }, tOf);
    const timeOf = (y) => (y <= Y0 ? tOf : y <= 2023 ? tOf + ((y - Y0) / (2023 - Y0)) * (tR1 - tOf) : tR1 + ((y - 2023) / (Y1 - 2023)) * (tR2 - tR1));
    // the counter: 2024 spinning back to 1995, then running to 2024; then the windows of the groups
    const yrb = box(scene(g2 - 0.1, tQ + 0.3, "cut"), "datestamp yr-big netyr", "<small>Year</small>", LX, 616, 420); on(yrb, g2, tQ - 0.1);
    const yrk = el("div", "tk", yrb), back = [], backT = [];
    for (let y = Y1; y >= Y0; y--) { back.push(y); backT.push(g2 + 0.1 + ((Y1 - y) / (Y1 - Y0)) * 1.4); }
    const fwd = [], fwdT = []; for (let y = Y0 + 1; y <= Y1; y++) { fwd.push(y); fwdT.push(timeOf(y - 0.5)); }
    const W0 = F("grp_w0_from") + "–" + F("grp_w0_to"), W1 = F("grp_w1_from") + "–" + F("grp_w1_to");
    const tIn22 = wx("graph.4", "In", -0.1, 2);
    steps(yrk, back.concat(fwd, [W0, W1]), backT.concat(fwdT, [g3 + 0.2, tIn22]), tQ + 0.3);
    netTag("PageRank", "higher when large, well-connected economies buy from you", tPR, tOf - 0.3, { w: 560 });
    // the flight: up a little as the counter spins back, then through the middle, between the largest points, to Indonesia
    const C3 = NP3(CHN), US3 = NP3(IX.USA), DE3 = NP3(IX.DEU), JP3 = NP3(IX.JPN), ID3 = NP3(IDN);
    const mid3 = [(C3[0] + US3[0] + DE3[0] + JP3[0]) / 4, (C3[1] + US3[1] + DE3[1] + JP3[1]) / 4, (C3[2] + US3[2] + DE3[2] + JP3[2]) / 4];
    camN(g2 + 0.1, tOf - g2 - 0.1, { tx: 0, ty: NETY, tz: 0, az: A0 + 26, el: 22, dist: 4.4, shiftX: 0.08, shiftY: 0 }, "sine.inOut");
    camN(tOf, (t24 - tOf) * 0.55, { tx: mid3[0], ty: mid3[1], tz: mid3[2], dist: 1.9, az: A0 + 70, el: 12, shiftX: 0, shiftY: 0 }, "sine.inOut");
    camN(tOf + (t24 - tOf) * 0.55, t25 - tOf - (t24 - tOf) * 0.55, { tx: ID3[0], ty: ID3[1], tz: ID3[2], dist: 0.95, az: A0 + 118, el: 9 }, "sine.inOut");
    camN(t25, tR2 - t25 + 0.6, { dist: 1.05, az: A0 + 128, el: 10 }, "sine.inOut");
    // names: the ten highest-ranked of each year, quiet, as the years run (the higher the rank, the earlier each is placed)
    NODES.forEach((n, i) => { if (i === IDN) return; let a = null;
      for (let y = Y0; y <= Y1 + 1; y++) { const r = y <= Y1 ? n.xr[y - Y0] : null, inTop = r != null && r <= 10;
        if (inTop && a == null) a = y;
        if (!inTop && a != null) { const t0 = Math.max(tOf, timeOf(a - 0.5)), t1 = Math.min(tR2 + 0.4, timeOf(y - 0.5)), bestR = Math.min(...n.xr.slice(a - Y0, y - Y0).filter((v) => v != null));
          nm(i, [[t0, t1, Math.min(y - 1, Y1)]], { cls: "dim", pri: 4 + bestR / 100 }); a = null; } } });
    // Indonesia's rank, riding beside it with the year
    const rp = label3d("studio", "<small>rank</small>", { x: ID3[0], y: ID3[1], z: ID3[2], dx: 30, dy: 16 }, tOf, tR2 + 0.5, { cls: "rankpl", w: 130 });
    fixAt(IDN, tOf, tR2 + 0.5, 95, 42, 86, 54);
    const rkk = el("div", "rk", rp), rv = [], rt = []; for (let y = Y0; y <= Y1; y++) { rv.push(ord(RANK[String(y)])); rt.push(y === Y0 ? tOf : timeOf(y - 0.5)); }
    steps(rkk, rv, rt, tR2 + 0.5);
    // the rays: one for each economy that bought at least US$10 million from Indonesia that year
    tl.to(NS, { rays: 1, duration: 0.6 }, tOf + 0.2); tl.to(NS, { rayYear: Y0, duration: 0.01 }, tOf - 0.05);
    tl.to(NS, { rayYear: 2023, duration: tR1 - tOf, ease: "none" }, tOf); tl.to(NS, { rayYear: Y1, duration: tR2 - tR1, ease: "none" }, tR1);
    tl.to(NS, { rays: 0, duration: 0.6 }, g3 - 0.2);
    netTag("Buyers of at least US$10 million a year", Math.round(F("partners10m_w0")) + " → " + Math.round(F("partners10m_w1")) + " <em>in each year's dollars; one short ray each</em>", tOf + 0.5, t24 - 0.3, { w: 560 });
    // the glass ring and the two held plates (left of Indonesia's point)
    tl.set(NS, { ringYear: (F("rank_w0_from") + F("rank_w0_to")) / 2 }, g2);
    tl.to(NS, { ring: 1, duration: 0.6 }, t24); tl.to(NS, { ring: 0, duration: 0.5 }, g3 + 0.2);
    const held = (txt, sub, t0, t1, dy) => { fixAt(IDN, t0, t1, -118, dy + 32, 156, 64);
      return label3d("studio", plated("<b>" + txt + "</b><small>" + sub + "</small>", "plate"), { x: ID3[0], y: ID3[1], z: ID3[2], dx: -212, dy }, t0, t1, { cls: "heldpl plate nw", w: 170 }); };
    held("about " + ord(F("rank_w0_round")), F("rank_w0_from") + "–" + F("rank_w0_to"), t24 + 0.2, g3 + 0.2, -86);
    held("about " + ord(F("rank_w1_round")), F("rank_w1_from") + "–" + F("rank_w1_to"), t25 + 0.2, g3 + 0.2, -16);
    netTag("Rank and size of trade", "the rank goes together with the size of trade: by export value alone, " + ord(Math.round(F("value_rank_w0"))) + " → about " + ord(Math.round(F("value_rank_w1"))), tR1 + 0.8, g3 - 0.3, { w: 560 });

    // ── graph.3: the camera rises out of the network into a slow circle; the counter reads the first window; colour washes through the
    //    points one group after another, a soft glow of the group's colour round each member; threads inside a group brighten,
    //    between groups dim ──
    const tTG = wx("graph.3", "trading", -0.2), tThey = wx("graph.3", "They", -0.2), tSug = wxEnd("graph.3", "suggest.");
    tl.to(NS, { year: (F("grp_w0_from") + F("grp_w0_to")) / 2, duration: 1.5, ease: "sine.inOut" }, g3);
    camN(g3 - 0.3, 2.0, { tx: 0, ty: NETY, tz: 0, dist: 4.9, az: A0 + 150, el: 24 }, "power2.inOut");
    camN(g3 + 1.7, g4 - g3 - 1.5, { az: A0 + 142, el: 30, dist: 4.8 }, "sine.inOut");     // (toward graph.4's view: from above Indonesia's fan of partners)
    tl.to(NS, { wash: 4, duration: tSug - tTG + 0.4, ease: "none" }, tTG);
    tl.to(NS, { glow: 1, duration: 1.2 }, tTG + 0.2); tl.to(NS, { inter: 1, duration: 1.6 }, tTG + 0.6);
    netTag("Trading group", "economies that trade more with each other than their size alone would suggest", tTG, tThey - 0.3, { w: 600 });
    netTag("Not a bloc, an agreement or a policy", "found by the Louvain method", tThey, g4 + 3.2, { w: 560 });
    tag(scene(g3, tIn22 + 0.4, "cut"), "", W0 + ": this grouping changes with the method's setting", LX, 752, g3 + 1.2, tIn22 - 0.1, { cls: "yrnote", w: 620 });
    // names: those DIRECTION.md names for each group, in the group's colour as it takes it (gone before the camera comes down)
    const named = { rose: ["DEU", "GBR", "FRA"], violet: ["JPN", "CHN", "KOR"], sky: ["USA", "CAN", "MEX"], sand: ["ZAF"] };
    Object.entries(named).forEach(([c, isos]) => { const tw = tTG + WASH[c] * ((tSug - tTG + 0.4) / 4);
      isos.forEach((iso) => nm(IX[iso], [[tw + 0.2, g4 - 0.2, 2001]], { cls: c, pri: iso === "CHN" ? 1 : 2 })); });

    // ── graph.4: the camera comes down to Indonesia's group, its partners held in the frame right of the words; its five largest
    //    threads inside the group, each as wide as its share of Indonesia's trade (Japan the widest) and lit above the rest; on "In
    //    2022 to 2024" the counter turns, the points take their sizes and colours for those years at one even pace, the violet group
    //    gathers its new members, and the threads change: Japan thins, China becomes the widest. The group's three largest are named ──
    const tJp = wx("graph.4", "Japan.", -0.2), tCn = wx("graph.4", "China,", -0.2);
    const P0 = F("partners_in_w0").map((p) => IX[p.iso3]).filter((i) => i != null), P1 = F("partners_in_w1").map((p) => IX[p.iso3]).filter((i) => i != null);
    const G3 = F("grp_w1_three").map(byName), G4 = [IDN].concat(P0, P1, G3).filter((i, k, a) => a.indexOf(i) === k);
    const BOX4 = [860, 150, 1800, 790];
    // (from above the fan of Indonesia's partners: in the page's layout they all lie on one side of it, Japan and China close
    //  together; from here Japan's thread runs down to the right and China's down to the left, each with its share on it)
    camN(g4 - 0.4, 1.8, fitCam(G4, A0 + 140, 46, BOX4, 2001), "power2.inOut");
    camN(g4 + 1.5, g5 - g4 - 1.9, fitCam(G4, A0 + 134, 50, BOX4, 2023), "sine.inOut");
    // each of the two threads named, with its share of Indonesia's trade, on the thread (Japan's on its right, China's on its
    // left): the number runs from the first window's share to the second's together with the widths, over the same 1.8 s
    // (shareWin's tween, linear), a figure every 0.1 s
    { const sh = (iso, w) => (F(w ? "partners_in_w1" : "partners_in_w0").find((p) => p.iso3 === iso) || { share: null }).share;
      const nameOf = (iso) => F("partners_in_w1").concat(F("partners_in_w0")).find((p) => p.iso3 === iso).name;
      [["JPN", 1], ["CHN", -1]].forEach(([iso, side]) => { const B = NP3(IX[iso]), M = [lerp(ID3[0], B[0], 0.56), lerp(ID3[1], B[1], 0.56), lerp(ID3[2], B[2], 0.56)];
        const s0 = sh(iso, 0), s1 = sh(iso, 1), w = 150, vals = [], times = [];
        for (let k = 0; k <= 18; k++) { vals.push(p1(lerp(s0, s1, k / 18)) + "%"); times.push(k === 0 ? g4 + 0.9 : tIn22 + k * 0.1); }
        const e = label3d("studio", plated('<span class="snm">' + nameOf(iso) + '</span> <span class="sv"></span>', "plate"), { x: M[0], y: M[1], z: M[2], dx: side > 0 ? 18 : -18 - w, dy: -14 }, g4 + 0.9, g5 - 0.3, { cls: "sharepl plate nw" + (side > 0 ? "" : " rt"), w });
        steps(e.querySelector(".sv"), vals, times, g5 - 0.3);
        fixP(M, g4 + 0.9, g5 - 0.3, side > 0 ? 18 + w / 2 : -18 - w / 2, 0, w, 30); }); }
    tl.to(NS, { share: 1, duration: 0.9 }, g4 + 0.3); tl.to(NS, { dimOthers: 0.72, glowK: 0.55, duration: 0.9 }, g4 + 0.3);
    const pct = (v) => p1(v) + "%";
    netTag("Japan", pct(F("japan_w0_pct")) + " of Indonesia’s trade, both ways <em>" + W0 + "</em>", tJp, tIn22 - 0.2, { w: 520 });
    tl.to(NS, { year: (F("grp_w1_from") + F("grp_w1_to")) / 2, win: 1, shareWin: 1, duration: 1.8, ease: "none" }, tIn22);
    netTag(F("grp_w1_three").join(" · "), "the group’s three largest", tCn, g5 + 0.4, { w: 520 });
    netTag("China", pct(F("partner1_w1_pct")) + " of Indonesia’s trade, both ways <em>" + W1 + "</em>", tCn + 0.4, g5 + 0.4, { w: 520, y: 262 });
    tag(scene(tIn22, g5 + 1.0, "cut"), "", W1 + ": the same three largest at every setting · groups are found separately in each window", LX, 752, tIn22 + 0.6, g5 + 0.8, { cls: "yrnote", w: 700 });
    // names: the first window's five partners; the second's; the group's three largest from "China" (one plate for a name in both)
    G4.filter((i) => i !== IDN).forEach((i) => { const in0 = P0.includes(i), in1 = P1.includes(i) || G3.includes(i);
      const t0 = in0 ? g4 + 0.6 : P1.includes(i) ? tIn22 + 1.0 : tCn + 0.2, t1 = in1 ? g5 - 0.3 : tIn22 + 1.0;
      nm(i, [[t0, t1, in1 ? 2023 : 2001]], { pri: i === CHN ? 1 : G3.includes(i) ? 2 : 3 }); });

    // ── graph.5: the camera drops to Indonesia's point until it fills a third of the frame: inside its light the quay in miniature, the
    //    furnace glowing; a hundred pulses of nickel run out along its threads, 72 down the one to China, and the camera rides with them.
    //    On "Where that nickel goes next" they sink into China's point; from its far side China's lithium-ion cells leave as hollow
    //    rings (fainter ones for stainless steel from China, Taiwan and India), a dark gap between the two streams ──
    const tCar = wx("graph.5", "carries", -0.2), t72 = wx("graph.5", "percent", -0.6, 1), tWhr = wx("graph.5", "Where", -0.2), tTr = wx("graph.5", "trade", -0.2);
    camN(g5 - 0.6, 1.4, { tx: ID3[0], ty: ID3[1], tz: ID3[2], dist: 0.34, az: A0 + 170, el: 8, shiftX: 0, shiftY: 0 }, "power2.inOut");
    tl.to(NS, { mini: 1, duration: 0.8 }, g5 - 0.3); tl.to(NS, { share: 0, dimOthers: 0.78, dimIdn: 0.85, glowK: 0.3, duration: 0.6 }, g5 - 0.3);
    tl.to(NS, { nkK: 1, duration: 0.2 }, tCar); tl.fromTo(NS, { nk: 0 }, { nk: 13, duration: 13, ease: "none", immediateRender: false }, tCar);
    const MIDIC = [(ID3[0] + C3[0]) / 2, (ID3[1] + C3[1]) / 2, (ID3[2] + C3[2]) / 2];      // (between Indonesia and China: both in the frame)
    camN(t72 - 0.2, 2.6, { tx: MIDIC[0], ty: MIDIC[1], tz: MIDIC[2], dist: 1.45, az: A0 + 150, el: 10 }, "sine.inOut");
    camN(t72 + 2.4, tWhr - t72 - 2.2, { dist: 1.75, az: A0 + 142, el: 12 }, "sine.inOut");
    tl.to(NS, { mini: 0, duration: 0.6 }, t72 + 0.6);
    tl.to(NS, { stream: 1, streamW: 1, duration: 1.0 }, tWhr - 0.4);
    netTag("Nickel ore and nickel products", F("n3_y0") + "–" + F("n3_y1") + ": <b>" + Math.round(F("n3_china")) + "% to China</b>", t72, tWhr - 0.3, { w: 560 });
    tl.to(NS, { cellsK: 1, duration: 0.8 }, tWhr); tl.fromTo(NS, { cells: 0 }, { cells: 14, duration: 14, ease: "none", immediateRender: false }, tWhr);
    tl.to(NS, { steel: 0.55, duration: 0.8 }, tTr - 0.4);
    // (round to where the gap between the two streams lies clear on the right of China, then a slow drift)
    camN(tWhr - 0.1, tTr - tWhr + 0.3, { tx: C3[0] + 0.05, ty: C3[1] - 0.05, tz: C3[2] - 0.02, dist: 2.3, az: A0 + 196, el: 24 }, "sine.inOut");
    camN(tTr + 0.25, g6 - tTr - 0.5, { az: A0 + 204, el: 25, dist: 2.35 }, "sine.inOut");
    const cellTo = F("n3_stage2").find((s) => s.from === "CHN" && s.good === "lithium-ion cells").to;
    netTag("China’s lithium-ion cells", "largest buyers, " + cellTo[0].name + " and " + cellTo[1].name + " <em>all cells, with nickel in them or not</em>", tWhr + 0.2, g6 + 0.2, { w: 560 });
    // (the rings leave China 0.3 units out along the way to each buyer: the dark gap; the plate stands on its middle)
    const CBV = (() => { const v = [0, 0, 0]; cellTo.forEach((t) => { const b = IX[t.iso3]; if (b == null) return; const B = NP3(b), d = [B[0] - C3[0], B[1] - C3[1], B[2] - C3[2]], l = Math.hypot(...d); v[0] += d[0] / l; v[1] += d[1] / l; v[2] += d[2] / l; });
      const l = Math.hypot(...v); return v.map((x) => x / l); })();
    const GAPP = [C3[0] + CBV[0] * 0.16, C3[1] + CBV[1] * 0.16, C3[2] + CBV[2] * 0.16];
    // (the plate stands in the clear space right of the gap, a short leader from the gap's middle to it)
    label3d("studio", leader(58, 30, 0, 14) + plated("trade records cannot follow<br>Indonesia’s nickel past here", "plate"), { x: GAPP[0], y: GAPP[1], z: GAPP[2], dx: 58, dy: 30 }, tTr, g6 + 0.2, { cls: "gappl left plate nw", w: 290 });
    fixP(GAPP, tTr, g6 + 0.2, 58 + 145, 30 + 31, 300, 62);
    // the fan of the other buyers with no thread from Indonesia, when its pulses leave (the head's order: interleaved in proportion)
    { const links = new Set(PAIRS.map(([a, b]) => Math.min(a, b) + "-" + Math.max(a, b))), seq = [];
      F("n3_dests").forEach((d, di) => { for (let q = 0; q < d.pulses; q++) seq.push({ d, di, key: (q + 0.5) / d.pulses }); });
      seq.sort((a, b) => a.key - b.key || a.di - b.di);
      const fq = seq.map((e, q) => [e, q]).filter(([e]) => { const j = e.d.iso3 != null ? IX[e.d.iso3] : undefined; return j == null || !links.has(Math.min(IDN, j) + "-" + Math.max(IDN, j)); }).map(([, q]) => q);
      if (fq.length) { const FP = [ID3[0] + FANDIR[0] * 0.36, ID3[1] + FANDIR[1] * 0.36, ID3[2] + FANDIR[2] * 0.36], f0 = tCar + fq[0] * 0.096 - 0.2, f1 = tCar + fq[fq.length - 1] * 0.096 + 1.6;
        label3d("studio", plated("other buyers", "plate"), { x: FP[0], y: FP[1], z: FP[2], dx: -120, dy: -14 }, f0, f1, { cls: "netnm plate nw dim", w: 240 }); fixP(FP, f0, f1, 0, 0, 140, 29); } }
    // names: where the rest of the nickel goes, as the camera pulls back to ride with the stream; then the buyers of China's cells
    const ND = F("n3_dests").filter((d) => d.iso3 && d.iso3 !== "CHN" && IX[d.iso3] != null && d.pulses >= 3).map((d) => IX[d.iso3]);
    const CB = cellTo.map((t) => IX[t.iso3]).filter((i) => i != null);
    ND.forEach((i) => nm(i, [[t72 + 0.4, CB.includes(i) ? g6 + 0.3 : tWhr + 0.2, 2023]], { pri: 2 }));
    CB.filter((i) => !ND.includes(i)).forEach((i) => nm(i, [[tWhr + 0.5, g6 + 0.3, 2023]], { pri: 2 }));

    // ── graph.6, in short: the camera draws back until the whole network turns slowly in frame: Indonesia lit with its glass ring and
    //    the two rank plates; the violet shell with China the largest point in it; the warm stream on the thread to China. Nothing new
    //    enters. Then, after the second of rest, the dive along Indonesia's light into its point; the quay opens beneath, over the ore ──
    const tTh = wx("graph.6", "That", -0.2);
    inShort("graph.6", tD + 0.2);
    tl.to(NS, { nkK: 0, cellsK: 0, steel: 0, dimOthers: 0, dimIdn: 0, streamS: 0.055, glowK: 1, duration: 0.8 }, g6 - 0.2);
    tl.to(NS, { ring: 1, duration: 0.8 }, g6 + 0.6);
    camN(g6 - 0.3, 2.2, { tx: 0, ty: NETY, tz: 0, dist: 5.0, az: A0 + 200, el: 18 }, "power2.inOut");
    camN(g6 + 1.9, tD - g6 - 1.9, { az: A0 + 214, dist: 5.1, el: 17 }, "sine.inOut");
    held("about " + ord(F("rank_w0_round")), F("rank_w0_from") + "–" + F("rank_w0_to"), g6 + 0.9, tD, -86);
    held("about " + ord(F("rank_w1_round")), F("rank_w1_from") + "–" + F("rank_w1_to"), g6 + 0.9, tD, -16);
    netTag("The shape of trade", "a rank or a group describes the shape of trade · it does not say why the shape changed, and it does not judge a policy", tTh, tD - 0.1, { w: 600 });
    // Indonesia's name through the chapter (hidden while the camera is inside its light), and China's from the stream to the end
    nm(IDN, [[tSW + 0.3, g2 + 0.1, Y1], [g2 + 0.1, g3 + 0.3, Y1], [g3 + 0.3, g4 - 0.3, 2001], [g4 - 0.3, g5 - 0.5, 2023]], { pri: 0 });
    nm(IDN, [[t72 + 0.4, g6 - 0.2, 2023], [g6 - 0.2, tD + 0.3, 2023]], { pri: 0 });
    nm(CHN, [[t72 - 0.2, g6 - 0.2, 2023], [g6 - 0.2, tD + 0.3, 2023]], { pri: 1 });
    // the dive: along Indonesia's light into its point, which fills the frame; the quay opens beneath it, the camera over the ore heap
    camN(tD, tQ - tD, { tx: ID3[0], ty: ID3[1], tz: ID3[2], dist: 0.05, el: 12 }, "power2.in");
    layNames();
    tl.to(NS, { idnGlow: 1.0, duration: tQ - tD, ease: "power2.in" }, tD);
    veilLight(tQ, { cls: "warm", k: 0.92, in: 0.35, out: 0.7 });
    tl.set(NS, { show: 0, idnGlow: 0 }, tQ); tl.set(QS, { show: 1 }, tQ); tl.set([SKY, SEA], { on: 1 }, tQ);
    tl.set(U, { tx: HEAP[0], ty: 0.8, tz: HEAP[2] + 1.6, dist: 36, az: 4, el: 86, fov: 30, shiftX: 0, shiftY: 0, night: 0.6 }, tQ);
    camU(tQ + 0.05, at("ore.1", -0.2) - tQ, { dist: 14.5, az: -16, el: 34 }, "power2.out");
  }
