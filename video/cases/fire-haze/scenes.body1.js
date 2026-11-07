  // ═════════════ 2 · how bad was 2026? (one world, not slides: restyled 7 November 2026) ═════════════
  reliefOff(END("hook") + 0.3);
  {
  // One world instead of slides. No subtitles on the picture and no headline strip: the voice carries the words. NASA's
  // photograph of the smoke opens it, the question set big as it is said. The camera goes through the photograph to the
  // satellite's pass, then down to one relief map that carries the rest: the counts stand on the map, 2015 and 2026 stand in
  // the Java Sea as two columns, a date ribbon along the bottom carries the season's days. The camera never stops.
  const RIB = { x0: LX, x1: RX, y: 836, days: 92 }, DX = (RIB.x1 - RIB.x0) / RIB.days;        // 1 August to 31 October
  const dOf = (iso) => { const [yy, mm, dd] = iso.split("-").map(Number); return Math.round((Date.UTC(yy, mm - 1, dd) - Date.UTC(yy, 7, 1)) / 86400000); };
  const TA = at("season.1", -2.6), T2 = at("season.2", -0.3), TM = word("season.2", "marks", -0.2), TEND = END("season") + 0.1;
  const PCT = Math.round((100 * F("y2026")) / F("y2015"));                                       // as the voice works it out
  const CRED = (t0, t1, text) => src(t0, t1, text, { x: LX, anchor: "start", y: 914 });

  // ── the 2026 season in NASA's daily satellite pictures, and the question ──
  // A real clip: the season's smoke day by day (D.gibs: 73 of the 77 days from 1 August to 16 October; NASA has no picture for
  // four). The renderer extracts the clip's frames and lays each over the <video>, so the camera push sits on a wrapper around it,
  // and the date stamp always names the picture on screen.
  {
    const m = scene(TA, T2 + 0.9), G = D.gibs, n = G.days.length;
    const C = V.footage("clip-smoke-2026", m, 0, 0, 1920, 1080, { wrap: true, cls: "photowrap" }), kb = C.wrap;   // (clips.json: from 2.6 s before season.1)
    tl.fromTo(kb, { scale: 1.0, x: 0, y: 0 }, { scale: 1.08, x: -40, y: -10, duration: T2 - 0.2 - TA, ease: "none" }, TA);
    tl.to(kb, { scale: 1.5, x: -150, y: -40, duration: 1.1, ease: "power2.in" }, T2 - 0.2);      // through the picture, to space
    const vg = box(m, "vig photoveil", "", 0, 0, 1920); vg.style.height = "1080px";
    const st = box(m, "datestamp photostamp", "", LX, 812, 600);
    G.days.forEach((d, k) => tl.set(st, { textContent: longDate(d) }, C.start + k / G.fps));
    on(st, TA + 0.1, T2 + 0.4, { in: 0.3 });
    kinetic(m, "season.1", { x: LX, y: 300, w: 1180, size: 108, em: ["worst", "since", "2015."] });
    on(box(m, "pcredit photocredit", "NASA's satellite pictures, one a day, " + dayMonth(G.days[0]) + " to " + longDate(G.days[n - 1]) + " (VIIRS on Suomi NPP; no picture on " + (ND - n) + " of the " + ND + " days) · NASA Worldview", LX, 896, 1500), TA + 0.3, T2 + 0.4, { in: 0.35 });
  }

  // ── satellites see heat: the pass at night, its marks appearing where the instrument's strip has passed ──
  {
    const tP0 = T2, tP1 = TM, dP = tP1 - tP0, A0 = -3.6, A1 = 3.6, tOn = tP0 + 0.5, alongAt = (t) => A0 + ((A1 - A0) * (t - tP0)) / (dP + 0.6);
    tl.set(ST, { lon0: 108, lat0: -1, heading: -12, alt: 824, size: 0.0007, swathKm: 3000, veil: 0.2, from: alongAt(tOn), frame: 0, paint: 0 }, tP0);
    tl.set(SP, { rot: 0, chase: 0, lookLon: 110, lookLat: -1, lookR: 1, camLon: 116, camLat: -26, camDist: 1.7, shiftX: 0.04, shiftY: -0.06, fov: 40, sunLon: 292, sunLat: -3, clouds: 0.22, cloudShift: 0.014, land: 0.6 }, tP0);
    tl.set(ST, { moon: 1 }, tP0);
    tl.set(SP.drape, { tex: "t-fires-day", k: 1, gain: 2.6, swath: 1 }, tP0 - 0.02);
    tl.set(SP.drape, { k: 0, swath: 0 }, tP1 + 0.35); tl.set(SP, { land: 0 }, tP1 + 0.35); tl.set(ST, { moon: 0 }, tP1 + 0.35);
    tl.fromTo(SP, { on: 0 }, { on: 1, duration: 0.9, ease: "sine.out", immediateRender: false }, tP0);
    tl.set(ST, { on: 1 }, tP0);
    tl.fromTo(ST, { along: A0 }, { along: A1, duration: dP + 0.6, ease: "none", immediateRender: false }, tP0);
    tl.fromTo(ST, { beam: 0 }, { beam: 1, duration: 0.5, ease: "power1.out", immediateRender: false }, tOn);
    tl.to(SP, { camLon: 106, camLat: -21, camDist: 1.5, shiftX: 0.1, duration: dP, ease: "sine.inOut" }, tP0);   // closing in as it scans
    tl.to(SP, { on: 0, duration: 0.5, ease: "sine.in" }, tP1 - 0.25);
    tl.set(ST, { on: 0 }, tP1 + 0.3);
    // the satellite named beside it, the label riding along its track (heading −12°: north by a little west)
    { const tTw = word("season.2", "twice", -0.2), h = (-12 * Math.PI) / 180, pos = (t) => { const a = alongAt(t); return { lon: 108 + a * Math.sin(h), lat: -1 + a * Math.cos(h) }; };
      const p0 = pos(tTw), p1 = pos(tP1 - 0.1);
      label3d("space", "<small>Satellite</small>Suomi NPP", { lon: p0.lon, lat: p0.lat, alt: 824, dx: 26, dy: -26 }, tTw, tP1 - 0.1, { cls: "place", w: 260 });
      const A = V.d3().anchors[V.d3().anchors.length - 1];
      tl.fromTo(A, { lon: p0.lon, lat: p0.lat }, { lon: p1.lon, lat: p1.lat, duration: tP1 - 0.1 - tTw, ease: "none", immediateRender: false }, tTw); }
    label3d("space", "<small>Fire detections</small>" + longDate(D.fday.date), { lon: 102.5, lat: -4.2, alt: 30, dx: -318, dy: -18 }, word("season.2", "marks", -1.6), tP1 + 0.1, { cls: "place rt", w: 300 });
    CRED(tP0 + 0.6, tP1 + 0.2, "Earth: NASA Blue Marble, Black Marble · fire detections: NASA FIRMS, " + longDate(D.fday.date) + " · 3D model: NASA/Brian E. Kumanchik; NASA/Christian A. Lopez, NASA 3D Resources");
  }

  // ── down to the map; one mark named; the window lit along the ribbon ──
  const rb = layer(at("season.3", 0.1), at("season.6", -0.2));
  const CUR = svgEl("g", { class: "rib-cur" }, rb), CURT = T(CUR, 0, -22, "", "rib-curt", "middle");
  svgEl("circle", { cx: 0, cy: 0, r: 8, class: "rib-dot" }, CUR);
  tl.set(CUR, { x: RIB.x0, y: RIB.y, autoAlpha: 0 }, 0);
  {
    const tE = word("season.2", "Each", -0.2), t3 = at("season.3", -0.3), t1A = word("season.3", "1", -0.2), t16 = word("season.3", "16", -0.2), t4 = at("season.4", -0.3);
    reliefOn(TM, Object.assign({}, DUSK, WEST, { borders: 0.35, camAlt: 22, camLat: -26 }));
    tl.to(RL, { camAlt: WEST.camAlt, camLat: WEST.camLat, duration: t3 - TM + 0.4, ease: "power2.out" }, TM);
    tl.to(RL, { camLon: WEST.camLon + 1.4, tgtLon: WEST.tgtLon + 0.8, duration: t4 - t3, ease: "sine.inOut" }, t3);
    tl.set(RL.sparks, { pts: SEA.y26.pts, n: 0, fallN: 120, h: 0.25, size: 0.2, color: FIRE, k: 1.3 }, TM);
    tl.to(RL.sparks, { n: SEA.y26.start[21] + 120, duration: t4 - TM - 0.4, ease: "none" }, TM + 0.2);
    const p = SEA.y26.pts.slice(0, SEA.y26.start[21]).find((q) => q[0] > 111.5 && q[0] < 114 && q[1] > -3 && q[1] < -1) || [113, -2];
    place("<small>Each mark</small>a fire detection<br><em>hot ground about 375 m across, not one whole fire</em>", p[0], p[1], tE, t3 + 1.2, { w: 380 });
    // the ribbon: the months, then the window of the count as it is said
    svgEl("line", { x1: RIB.x0, x2: RIB.x1, y1: RIB.y, y2: RIB.y, class: "rib-track" }, rb);
    [["August", 0], ["September", 31], ["October", 61]].forEach(([mo, d]) => {
      svgEl("line", { x1: RIB.x0 + d * DX, x2: RIB.x0 + d * DX, y1: RIB.y - 7, y2: RIB.y + 7, class: "rib-tick" }, rb);
      T(rb, RIB.x0 + d * DX + 8, RIB.y + 30, mo, "rib-mo", "start");
    });
    const win = svgEl("rect", { x: RIB.x0, y: RIB.y - 3, width: ND * DX, height: 6, rx: 3, class: "rib-win" }, rb);
    V.origin(win, RIB.x0 + " " + RIB.y);
    tl.fromTo(win, { scaleX: 0 }, { scaleX: 1, duration: t16 - t1A + 0.5, ease: "power2.inOut" }, t1A);
    say(rb, RIB.x0, RIB.y - 20, md(SEA.from), "rib-lab", "start", t1A, t4);
    say(rb, RIB.x0 + ND * DX, RIB.y - 20, md(SEA.to), "rib-lab", "end", t16, t4);
    CRED(TM + 0.4, t4, "Fire detections: NASA FIRMS, VIIRS on Suomi NPP, cleaned by the study · relief: NASA Blue Marble on ETOPO 2022");
  }

  // a season replayed: every square with fire detections that day falls on the map, day by day; the ribbon's cursor carries the date
  const runSeason = (yr, t0, t1, num, o) => { o = o || {};
    const Y = SEA["y" + yr.slice(2)], dt = (t1 - t0) / ND, fall = o.fallN || 260, [m0, d0] = SEA.from.split("-").map(Number);
    tl.set(RL.sparks, { pts: Y.pts, n: 0, fallN: fall, h: o.h || 0.55, size: o.size || 0.09, color: o.color || FIRE, k: o.k || 1.55 }, t0 - 0.02);
    let run = 0;
    for (let d = 0; d < ND; d++) {
      tl.to(RL.sparks, { n: Y.start[d + 1] + fall, duration: dt, ease: "none" }, t0 + d * dt);
      run += Y.daily[d];
      if (num) tl.set(num, { textContent: nf(run) }, t0 + (d + 1) * dt - 0.01);
      const day = new Date(Date.UTC(Number(yr), m0 - 1, d0 + d));
      tl.set(CURT, { textContent: day.getUTCDate() + " " + MON[day.getUTCMonth()].slice(0, 3) + " " + yr }, t0 + d * dt);
    }
    tl.fromTo(CUR, { x: RIB.x0 + 0.5 * DX }, { x: RIB.x0 + (ND - 0.5) * DX, duration: t1 - t0, ease: "none", immediateRender: false }, t0);
    tl.to(CUR, { autoAlpha: 1, duration: 0.2 }, t0 - 0.15);
    tl.to(CUR, { autoAlpha: 0, duration: 0.3 }, t1 + (o.hold || 0.5));
  };
  const counter = (parent, cls, cap, x, y) => { const b = box(parent, "cnt " + cls, '<div class="cnt-n">0</div><div class="cnt-c">' + cap + "</div>", x, y, 760); return [b, b.querySelector(".cnt-n")]; };

  // ── 2026, then 2015, counted as they fall; then the two seasons stand in the sea ──
  {
    const t4 = at("season.4", -0.3), t26b = word("season.4", "304,013", -0.15), t15a = word("season.4", "2015", -0.4), t15b = word("season.4", "428,952", -0.15);
    const tS = word("season.4", "So", -0.3), tD = word("season.4", "That's", -0.2), tF = word("season.4", "four", -0.2), tWk = word("season.4", "weeks", 0.4), t5 = at("season.5", -0.3);
    const mc = scene(t4 - 0.2, tS + 0.6, "cut");
    const [c26, n26] = counter(mc, "c26", "fire detections, 2026", LX, 462);
    const [c15, n15] = counter(mc, "c15", "fire detections, 2015", LX, 612);
    on(c26, t4 - 0.1, null, { in: 0.3, y: 10 });
    runSeason("2026", t4 + 0.1, t26b, n26, { fallN: 220, h: 0.55 });
    tl.to(c26, { opacity: 0.6, duration: 0.4 }, t15a);
    // "over western Indonesia, from Sumatra to Kalimantan": the camera eases in, travels west to east over the season's fires
    { const tSu = word("season.4", "Sumatra", -0.35), tKa = word("season.4", "Kalimantan", -0.35);
      tl.to(RL, { camAlt: 12.4, duration: tSu - t26b - 0.2, ease: "sine.inOut" }, t26b + 0.2);
      tl.to(RL, { camLon: 102.8, tgtLon: 103.0, tgtLat: -0.9, duration: tKa - tSu, ease: "sine.inOut" }, tSu);
      tl.to(RL, { camLon: 113.2, tgtLon: 113.4, tgtLat: -0.4, duration: 1.3, ease: "sine.inOut" }, tKa);
      tl.to(RL, { camLon: WEST.camLon, tgtLon: WEST.tgtLon, tgtLat: WEST.tgtLat, camAlt: WEST.camAlt, duration: 1.4, ease: "sine.inOut" }, t15a - 0.2);
      place("Sumatra", 101.6, -1.2, tSu + 0.3, t15a - 0.1, { w: 220 }); place("Kalimantan", 113.6, -0.2, tKa + 0.4, t15a - 0.1, { w: 260 }); }
    on(c15, t15a - 0.1, null, { in: 0.3, y: 10 });
    runSeason("2015", t15a + 0.1, t15b, n15, { fallN: 260, h: 0.55, color: FIRE15 });
    // "So 2026 had about 71 percent of 2015's count": the two seasons rise as columns in the Java Sea, the camera closing in
    const H15 = 3.6, cA = { lon: 107.15, lat: -4.75, h: H15, w: 0.6, color: FIRE15, grow: 0, laser: true, zap: 0 },
      cB = { lon: 108.45, lat: -4.75, h: (H15 * F("y2026")) / F("y2015"), w: 0.6, color: FIRE, grow: 0, laser: true, zap: 0 };
    tl.set(RL, { columns: [cA, cB] }, tS - 0.05);
    tl.to(RL.sparks, { k: 0.28, duration: 0.6 }, tS);
    tl.to(RL, { camLon: 107.9, camLat: -12.6, camAlt: 7.4, tgtLon: 107.8, tgtLat: -3.9, duration: 2.6, ease: "sine.inOut" }, tS);
    tl.to(cA, { grow: 1, duration: 1.0, ease: "power3.out" }, tS + 0.2); zap3(cA, tS + 0.2, 1.0);
    tl.to(cB, { grow: 1, duration: 1.0, ease: "power3.out" }, tS + 0.8); zap3(cB, tS + 0.8, 1.0);
    place("2015<br><b>" + nf(F("y2015")) + "</b>", cA.lon, cA.lat, tS + 0.7, tD + 0.2, { alt: cA.h + 0.05, w: 220, dx: -236, dy: -10 });
    place("2026<br><b>about " + PCT + "% of 2015</b>", cB.lon, cB.lat, word("season.4", "71", -0.2), tD + 0.2, { alt: cB.h + 0.05, w: 300 });
    // "about four thousand new marks of heat every day, for eleven weeks": the columns go, the season runs again with the days and weeks
    tl.to([cA, cB], { grow: 0, duration: 0.6, ease: "power2.in" }, tD);
    tl.to(RL, { camLon: WEST.camLon + 0.8, camLat: WEST.camLat, camAlt: WEST.camAlt - 0.4, tgtLon: WEST.tgtLon, tgtLat: WEST.tgtLat, duration: 2.0, ease: "sine.inOut" }, tD);
    const per = Math.round(F("y2026") / ND / 1000) * 1000, md2 = scene(tF - 0.1, t5 + 0.3);
    on(box(md2, "cnt c26", '<div class="cnt-n">about ' + nf(per) + '</div><div class="cnt-c">new fire detections a day</div>', LX, 612, 760), tF - 0.1, null, { in: 0.3, y: 10 });
    runSeason("2026", tF, tWk, null, { fallN: 200, h: 0.5, hold: 0.9 });
    for (let k = 1; k <= ND / 7; k++) {
      const x = RIB.x0 + 7 * k * DX, tk = svgEl("line", { x1: x, x2: x, y1: RIB.y - 12, y2: RIB.y + 12, class: "rib-wk" }, rb);
      on(tk, tF + ((7 * k) / ND) * (tWk - tF) - 0.05, t5 + 0.6, { in: 0.15 });
    }
  }

  // ── West Kalimantan past its own 2015; the worst week came early ──
  {
    const t0 = at("season.5", -0.3), tN = word("season.5", "West", -0.3), tP = word("season.5", "passed", -0.2), tW = word("season.5", "worst", -0.3), tE = word("season.5", "eleven", -0.2);
    tl.to(RL.sparks, { k: 0.18, duration: 0.5 }, t0);
    tl.set(RL, { hot: ["61", "-"], hotK: 0, hotLift: 0 }, t0);      // (a one-code list is unwrapped by the tween: the GDP video's "-")
    tl.to(RL, { hotK: 1, hotLift: 0.12, duration: 0.8, ease: "sine.out" }, tN);
    tl.to(RL, { camLon: 108.4, camLat: -12.6, camAlt: 7.2, tgtLon: 110.4, tgtLat: 0.1, duration: 2.6, ease: "sine.inOut" }, tN - 0.4);
    const [wl, wa] = D.centres["61"], top = Math.max(F("wkal_2015"), F("wkal_2026")), HW = 2.4;
    const w15 = { lon: wl - 0.42, lat: wa, h: (HW * F("wkal_2015")) / top, w: 0.4, color: FIRE15, grow: 0, laser: true, zap: 0 },
      w26 = { lon: wl + 0.42, lat: wa, h: (HW * F("wkal_2026")) / top, w: 0.4, color: FIRE, grow: 0, laser: true, zap: 0 };
    tl.set(RL, { columns: [w15, w26] }, tN - 0.05);
    tl.to(w15, { grow: 1, duration: 0.9, ease: "power3.out" }, tN + 0.7); zap3(w15, tN + 0.7, 0.9);
    tl.to(w26, { grow: 1, duration: 0.9, ease: "power3.out" }, tP); zap3(w26, tP, 0.9);
    place("<small>West Kalimantan</small>2015: " + nf(F("wkal_2015")), w15.lon, w15.lat, tN + 0.9, tW - 0.1, { alt: w15.h + 0.05, w: 300, dx: -316, dy: -10 });
    place("2026: <b>" + nf(F("wkal_2026")) + "</b>", w26.lon, w26.lat, tP + 0.4, tW - 0.1, { alt: w26.h + 0.05, w: 240 });
    // the worst week: its fires flare on the map as the camera pulls back; on the ribbon, 2026's week and 2015's, eleven days apart
    tl.to(RL, { hotK: 0, hotLift: 0, duration: 0.6 }, tW);
    tl.to([w15, w26], { grow: 0, duration: 0.6, ease: "power2.in" }, tW);
    tl.to(RL, { camLon: WEST.camLon - 0.6, camLat: WEST.camLat, camAlt: WEST.camAlt, tgtLon: WEST.tgtLon, tgtLat: WEST.tgtLat, duration: 2.4, ease: "sine.inOut" }, tW);
    const T6 = at("season.6", -0.3);
    tl.to(RL, { camLon: WEST.camLon + 0.9, camAlt: WEST.camAlt - 0.9, tgtLat: WEST.tgtLat - 0.4, duration: T6 - 0.6 - (tW + 2.4), ease: "sine.inOut" }, tW + 2.4);   // never still
    tl.to(RL, { camAlt: 26, camLat: -36, duration: 1.0, ease: "power2.in" }, T6 - 0.6);            // up and away, to the globe
    const p26 = SEA.peak["2026"], p15 = SEA.peak["2015"], a26 = dOf(p26.from), a15 = dOf(p15.from), Y = SEA.y26;
    const wk = Y.pts.slice(Y.start[a26], Y.start[a26 + 7]);
    tl.set(RL.sparks, { pts: wk, n: 0, fallN: 160, h: 0.6, size: 0.12, color: FIRE, k: 1.7 }, tW + 0.25);
    tl.to(RL.sparks, { n: wk.length + 160, duration: 1.8, ease: "power1.out" }, tW + 0.3);
    const x26 = RIB.x0 + (a26 + 3.5) * DX, x15 = RIB.x0 + (a15 + 3.5) * DX;
    const r26 = svgEl("rect", { x: RIB.x0 + a26 * DX, y: RIB.y - 11, width: 7 * DX, height: 22, rx: 6, class: "rib-w26" }, rb);
    const r15 = svgEl("rect", { x: RIB.x0 + a15 * DX, y: RIB.y - 11, width: 7 * DX, height: 22, rx: 6, class: "rib-w15" }, rb);
    on(r26, tW + 0.3, null, { in: 0.3 }); say(rb, x26, RIB.y - 24, "2026", "rib-hot", "middle", tW + 0.4);
    on(r15, tE - 0.1, null, { in: 0.3 }); say(rb, x15, RIB.y - 24, "2015", "rib-gold", "middle", tE);
    const ar = svgEl("path", { d: "M" + (x15 - 10) + " " + (RIB.y - 62) + "H" + (x26 + 14) + "M" + (x26 + 26) + " " + (RIB.y - 71) + "L" + (x26 + 12) + " " + (RIB.y - 62) + "L" + (x26 + 26) + " " + (RIB.y - 53), class: "rib-arrow" }, rb);
    on(ar, tE + 0.3, null, { in: 0.35 });
    say(rb, (x15 + x26) / 2, RIB.y - 76, (a15 - a26) + " days earlier", "rib-hot", "middle", tE + 0.35);
    CRED(t0, T6, "Fire detections: NASA FIRMS, VIIRS on Suomi NPP, cleaned by the study · relief: NASA Blue Marble on ETOPO 2022");
    reliefOff(T6 + 0.3);
  }

  // ── El Niño on the globe: the warm water and the rain pushed east, named where they are; no headline, no key panel ──
  {
    const t0 = at("season.6", -0.3), t7 = at("season.7", -0.3), tS = word("season.7", "past", -0.35), tW = word("season.6", "warming", -0.2), tP = word("season.6", "pushes", -0.3), t33 = word("season.7", "more", -0.2);
    tl.set(SP, { rot: 0, lookR: 0, shiftX: 0.0, shiftY: -0.04, fov: 30, sunLat: 2, clouds: 0.5, chase: 0, camLat: 2, camDist: 5.4 }, t0);
    tl.set(SP.drape, { tex: "t-sst", k: 0, gain: 1.25, swath: 0 }, t0 - 0.02);
    tl.set(SP.storm, { lon: 121, lat: -1, r: 13, k: 0.9 }, t0 - 0.02);
    tl.fromTo(SP, { on: 0 }, { on: 1, duration: 0.8, ease: "sine.out", immediateRender: false }, t0);
    tl.fromTo(SP, { camLon: 148, sunLon: 168 }, { camLon: 176, sunLon: 190, duration: t7 - t0, ease: "sine.inOut", immediateRender: false }, t0);
    tl.to(SP, { camLon: 206, camLat: 0, camDist: 4.6, shiftY: -0.07, sunLon: 214, duration: tS - t7, ease: "sine.inOut" }, t7);
    tl.fromTo(SP.regions[0], { k: 0 }, { k: 1, duration: 0.9, ease: "power2.out", immediateRender: false }, tW);
    tl.to(SP.drape, { k: 1, duration: 1.3, ease: "sine.inOut" }, tW);
    tl.to(SP, { clouds: 0.16, duration: 1.3 }, tW);
    tl.to(SP.storm, { lon: 176, r: 15, duration: 2.8, ease: "power1.inOut" }, tP);
    tl.to(SP, { on: 0, duration: 0.4, ease: "sine.in" }, tS - 0.4);
    tl.set(SP.storm, { k: 0 }, tS + 0.05); tl.set(SP.drape, { k: 0 }, tS + 0.05); tl.set(SP.regions[0], { k: 0 }, tS + 0.05); tl.set(SP, { clouds: 0.5 }, tS + 0.05);
    label3d("space", "Indonesia", { lon: 113, lat: 2, alt: 40, dx: 18, dy: -18 }, t0 + 0.5, t7 - 0.05, { cls: "place side", w: 220 });
    label3d("space", "Rain clouds", { lon: 121, lat: 9, alt: 60, dx: -30, dy: -40 }, t0 + 0.9, tP + 3.2, { cls: "place", w: 220 });
    { const A = V.d3().anchors[V.d3().anchors.length - 1]; tl.to(A, { lon: 176, duration: 2.8, ease: "power1.inOut" }, tP); }
    label3d("space", "<small>El Niño</small>the equator's water warmer than normal", { lon: 228, lat: 15, alt: 30, dx: 14, dy: -46 }, tW + 0.6, t7 - 0.1, { cls: "place", w: 340 });
    label3d("space", "<small>Niño 3.4</small>where El Niño is measured", { lon: 215, lat: -5, dx: -250, dy: 18 }, word("season.6", "warming", 0.9), t33 - 0.1, { w: 330, cls: "promise" });
    label3d("space", "<small>Week of " + dayMonth(F("nino_wk_d")) + " " + F("nino_wk_d").slice(0, 4) + "</small>+" + F("nino_wk_v").toFixed(1) + " °C<em>on the traditional weekly index, as NOAA's table stood on " + longDate(F("nino_read_d")) + "</em>", { lon: 215, lat: 7, dx: -190, dy: -170 }, t33, tS - 0.1, { w: 400, cls: "promise" });
    CRED(t0, tS, "NOAA Climate Prediction Center: weekly Niño 3.4 · sea surface against its " + D.sst.base + " normal: NOAA OISST v2.1 (NCEI), " + dayMonth(D.sst.from) + " to " + dayMonth(D.sst.to) + " 2026 · Earth: NASA Blue Marble");
    // the two rulers, as solid columns of light in the studio, each held against the mark it is measured by; their names on them
    const t1 = at("season.8", -0.3), K = 1.5, X1 = -2.1, X2 = 2.1, tN = word("season.7", "NOAA's", -0.25), tJ = word("season.7", "July", -0.2), tBh = word("season.7", "behind", -0.3);
    shot(tS, t1, { tx: 0, ty: 2.75, tz: 0, dist: 20.5, az: -18, el: 11, shiftX: 0.0, shiftY: -0.1 }, { fin: 0.5, fout: 0.4 });   // (lifted: room below for the names)
    move(tS, t1 - tS, { az: -2, dist: 19.2 });
    const TR = [X1, X2].map((x) => addU({ kind: "column", x, z: 0, w: 2.1, d: 2.1, h: 3.6 * K, grow: 0, on: 1, color: 0x9fb4cc }, tS, t1 + 0.1));
    const B = addU({ kind: "bars", bars: [{ x: X1, z: 0, w: 1.6, d: 1.6, h: F("nino_wk_v") * K, style: "rkAmber", grow: 0 }, { x: X2, z: 0, w: 1.6, d: 1.6, h: F("roni_2026") * K, style: "rkBlue", grow: 0 }] }, tS, t1 + 0.1);
    const REF = addU({ kind: "bars", bars: [{ x: X1 - 1.45, y: F("nino_prev_v") * K - 0.03, z: 0, h: 2.9, t: 0.06, d: 2.7, style: "rkSteel", grow: 0, axis: "x" },
      { x: X2 - 1.45, y: F("roni_1997") * K - 0.03, z: 0, h: 2.9, t: 0.06, d: 2.7, style: "rkSteel", grow: 0, axis: "x" }] }, tS, t1 + 0.1);
    tl.to(TR[0], { grow: 1, duration: 0.6, ease: "power2.out" }, tS + 0.1);
    tl.to(REF.bars[0], { grow: 1, duration: 0.6, ease: "power2.out" }, word("season.7", "that", -0.15));
    tl.to(B.bars[0], { grow: 1, duration: 1.5, ease: "power2.out" }, tS + 0.4);
    tl.to(TR[1], { grow: 1, duration: 0.6, ease: "power2.out" }, tN);
    tl.to(B.bars[1], { grow: 1, duration: 1.2, ease: "power2.out" }, tJ);
    tl.to(REF.bars[1], { grow: 1, duration: 0.6, ease: "power2.out" }, tBh);
    lab("The traditional weekly index<em>early October 2026, as NOAA's table stood on " + longDate(F("nino_read_d")) + "</em>", X1, 0, 1.3, tS + 0.3, t1 - 0.05, "lab34", { w: 420, dy: 22 });
    lab("+" + F("nino_wk_v").toFixed(1) + " °C", X1, F("nino_wk_v") * K, 0, tS + 1.7, t1 - 0.05, "amberword", { w: 240, dy: -96 });
    lab("its 2015 high", X1 - 1.5, F("nino_prev_v") * K, 0, word("season.7", "2015", -0.2), t1 - 0.05, "side-r reflab", { w: 300, dx: -312, dy: -22 });
    lab("NOAA's official index<em>July to September 2026; it allows for the whole tropical ocean's warming</em>", X2, 0, 1.3, tN, t1 - 0.05, "lab34", { w: 440, dy: 22 });
    lab("+" + F("roni_2026").toFixed(2) + " °C", X2 - 0.85, F("roni_2026") * K, 0, tJ + 1.0, t1 - 0.05, "side-r cyword", { w: 240, dx: -284, dy: 8 });
    lab("1997: +" + F("roni_1997").toFixed(2) + " °C", X2 + 1.5, F("roni_1997") * K, 0, tBh + 0.2, t1 - 0.05, "side reflab", { w: 300, dx: 12, dy: -22 });
    src(tS, t1, "NOAA Climate Prediction Center: weekly Niño 3.4 and the relative Oceanic Niño Index", { x: LX, anchor: "start", y: 1006 });   // (below the columns' names)
  }

  // ── in short: the season again as its two columns in the Java Sea, the line set big over the moving map ──
  {
    const t0 = at("season.8", -0.3), tEnd = END("season") + 0.1;
    reliefOn(t0, Object.assign({}, DUSK, WEST, { borders: 0.35, camLon: 104.2, tgtLon: 104.6, camAlt: WEST.camAlt + 1.0 }));        // the columns right of the words
    tl.to(RL, { camLon: 105.0, tgtLon: 105.2, camAlt: WEST.camAlt - 0.2, duration: tEnd - t0, ease: "sine.inOut" }, t0);
    tl.set(RL.sparks, { pts: SEA.y26.pts, n: SEA.y26.pts.length + 260, fallN: 260, h: 0.5, size: 0.09, color: FIRE, k: 0.7 }, t0 - 0.04);
    const H15 = 3.6, sA = { lon: 107.15, lat: -4.75, h: H15, w: 0.6, color: FIRE15, grow: 0, laser: true, zap: 0 }, sB = { lon: 108.45, lat: -4.75, h: (H15 * F("y2026")) / F("y2015"), w: 0.6, color: FIRE, grow: 0, laser: true, zap: 0 };
    tl.set(RL, { columns: [sA, sB] }, t0 - 0.04);
    tl.to(sA, { grow: 1, duration: 0.9, ease: "power3.out" }, t0 + 0.5); tl.to(sB, { grow: 1, duration: 0.9, ease: "power3.out" }, t0 + 0.8);
    place("2015", sA.lon, sA.lat, t0 + 1.0, tEnd - 0.2, { alt: sA.h + 0.05, w: 120, dx: -136, dy: -10 });
    place("2026", sB.lon, sB.lat, t0 + 1.2, tEnd - 0.2, { alt: sB.h + 0.05, w: 120 });
    const vg = layer(t0, tEnd); svgEl("rect", { x: 0, y: 0, width: 1100, height: 1080, fill: "url(#pp-panel)" }, vg);
    inShort("season.8", { em: ["worst", "fire", "season"], w: 860 });
    CRED(t0, tEnd - 0.2, "Fire detections, 1 August to 16 October: NASA FIRMS, VIIRS on Suomi NPP · NOAA CPC");
    reliefOff(tEnd - 0.05);
  }
  }

  // ═════════════ 3 · why peat burns ═════════════
  {
    // peatland in 3D: a block of swamp forest cut open, its peat in layers over grey clay, the water up at the surface; the camera comes
    // round it, and on "peat" the layers light up. peat.2: the same ground long before, a little peat under standing water; dead leaves
    // drop in and it piles up, layer on layer, as the line is said; on "water" the soaked peat shows
    const t0 = at("peat.1", -0.5), t2 = at("peat.2", -0.3), t1 = at("peat.3", -0.3), tP = word("peat.1", "peat", -0.15), tWa = word("peat.2", "water", -0.3);
    burnRnd(408);
    const P = peatU({ wet: 0.3 }, t0, t1 + 0.1), m = scene(t0, t1);
    shot(t0, t1, { tx: 0.5, ty: 2.4, tz: 0, dist: 25, az: -36, el: 23, shiftX: 0.21, shiftY: 0.04 }, { fin: 0.7, fout: 0.45 });
    move(t0, t2 - t0 - 0.3, { az: -20, el: 17, dist: 23 });
    tl.to(P, { hl: 1, duration: 0.5, ease: "sine.out" }, tP);
    tl.to(P, { hl: 0.3, duration: 0.55 }, tP + 0.75);              // (done before peat.2 resets it)
    spot("Peat", -4.3, 1.75, 2.22, tP, t2 - 0.25, { w: 200 });
    spot("Swamp forest", 3.6, 5.2, 0.4, t0 + 1.4, t2 - 0.25, { w: 280, cls: "rt", dx: -298 });     // (pointing left: the camera's turn carries it toward the right edge)
    // peat.2, after a short dip: the same ground long before
    tl.to(U, { on: 0, duration: 0.22, ease: "sine.in" }, t2 - 0.22);
    tl.set(P, { build: 0.3, pond: 0.16, fall: 1, hl: 0, wet: 0.35 }, t2);
    tl.set(U, { tx: -0.3, ty: 2.1, dist: 21, az: -8, el: 10, shiftX: 0.21, shiftY: 0.03 }, t2);
    tl.to(U, { on: 1, duration: 0.3, ease: "sine.out" }, t2);
    tl.to(P, { build: 1, duration: t1 - t2 - 0.5, ease: "sine.inOut" }, t2 + 0.2);
    move(t2 + 0.3, t1 - t2 - 0.6, { az: -16, el: 13, dist: 21.5, ty: 2.4 });
    tl.to(P, { wet: 1, duration: 0.6 }, tWa);
    ask(m, "Why does it burn so hard, and for so long?", "Much of it burns on peat.", LX, 140, t0 + 0.2, word("peat.1", "Much", -0.3), null, { w: 700, cls: "hot" });
    tag(m, "Peat", "Soil made of dead plants that never rotted, because they lay under water", LX, 400, word("peat.2", "dead", -0.3), null, { w: 600, cls: "amber" });
    src(t0, t1, "Illustration");
  }
  {
    // how much land: the peat squares light up on the map
    const t0 = at("peat.3", -0.3), tS = word("peat.3", "Picture", -0.3);
    reliefOn(t0, Object.assign({}, DUSK, WEST, { borders: 0.3, dim: 0.45 }));
    tl.set(RL.sparks, { k: 0, n: 0 }, t0 - 0.05);
    tl.set(RL.overlay, { a: "t-peat", b: "t-peat", box: D.peat_box, k: 0, wipe: 1, dark: 0.15, rep: 0 }, t0 - 0.05);
    tl.to(RL.overlay, { k: 1.3, duration: 1.2, ease: "sine.inOut" }, word("peat.3", "covers", -0.2));
    tl.fromTo(RL, { camAlt: 13 }, { camAlt: 12.2, duration: tS - t0, ease: "sine.inOut", immediateRender: false }, t0);
    tl.to(RL.overlay, { k: 0, duration: 0.4 }, tS - 0.2); reliefOff(tS + 0.2);
    const m = scene(t0, tS);
    hero(m, LX, 170, pc(F("peat_land_lo")) + " to " + pc(F("peat_land_hi")) + "%", { pre: "Peat's share of the land in this study", sub: "the range: three different peat maps", size: 110, color: "hot", w: 760 }, word("peat.3", "12", -0.3), null);
    src(t0, tS, "Lit: every square with any peat, " + F("peat_cells") + " of " + nf(F("land_cells")) + "; peat fills only part of most of them · PEATGRIDS (Widyastuti et al. 2025), CC BY 4.0 · relief: ETOPO 2022");
  }
  {
    // seven equal pieces; a hundred sparks fall one by one: about half on the one piece of peat
    const tS = word("peat.3", "Picture", -0.3), t1 = at("peat.5", -0.3), g = layer(tS, t1, "push"), m = scene(tS, t1, "push"), tF = word("peat.3", "one", -0.3), tD = word("peat.4", "drop", -0.1), tE = word("peat.4", "other", 0.6), tH = word("peat.4", "46", -0.2);
    tag(m, "", "The land in this study, cut into seven equal pieces", LX, 104, tS + 0.1, null, { w: 1100 });
    for (let i = 0; i < 7; i++) on(block(g, pieceX(i), PY, PW, PH, "earth", { depth: PD }), tS + 0.2 + i * 0.14, null, { y: 18, in: 0.4 });
    on(block(g, pieceX(0), PY, PW, PH, "peat", { depth: PD }), tF, null, { in: 0.4 });
    say(g, pieceX(0) + PW / 2, PY + PH / 2 + 12, "Peat", "lbl2 ink", "middle", tF + 0.1);
    const NP = Math.round(((F("peat_det_lo") + F("peat_det_hi")) / 2) * 100), order = []; for (let i = 0; i < 100; i++) order.push(i < NP ? 1 : 0);   // the middle of the three peat maps' range
    for (let i = 99; i > 0; i--) { const j = Math.floor(rnd() * (i + 1)), tt = order[i]; order[i] = order[j]; order[j] = tt; }
    const yL = 742, xR0 = 470, cL = T(g, pieceX(0), yL, "0", "big-c hot"), cR = T(g, xR0, yL, "0", "big-c soft");
    on(cL, tD, null, { in: 0.3 }); on(cR, tD, null, { in: 0.3 });
    say(g, pieceX(0), yL + 42, "on the one piece of peat", "small-c", "start", tD + 0.1); say(g, xR0, yL + 42, "on the other six pieces", "small-c", "start", tD + 0.1);
    // the sparks pile up on the piece they land on, so the height of each pile is its share: 8 to a row
    let nL = 0, nR = 0; const fill = [0, 0, 0, 0, 0, 0, 0], sp = 26, per = 8, slot = (pi) => { const k = fill[pi]++; return [pieceX(pi) + PD / 2 + 6 + (k % per) * sp + 6, PY - PD / 2 - 14 - Math.floor(k / per) * sp]; };
    order.forEach((isPeat, i) => { const t = tD + (i / 100) * (tE - tD), pi = isPeat ? 0 : 1 + (nR % 6), [x, y] = slot(pi), c = svgEl("circle", { cx: x.toFixed(1), cy: y.toFixed(1), r: 10, class: "sparkdot" }, g);
      tl.fromTo(c, { autoAlpha: 0, y: -(y - 350) }, { autoAlpha: 1, y: 0, duration: 0.36, ease: "power2.in" }, t);
      if (isPeat) { nL++; tl.set(cL, { textContent: String(nL) }, t + 0.36); } else { nR++; tl.set(cR, { textContent: String(nR) }, t + 0.36); } });
    hero(m, LX, 150, pc(F("peat_det_lo")) + " to " + pc(F("peat_det_hi")) + " percent", { pre: "Fire detections since 2012, on that one piece of peat", sub: "on " + pc(F("peat_land_lo")) + " to " + pc(F("peat_land_hi")) + "% of the land", size: 84, color: "hot", w: 760 }, tH, null);
    tag(m, "", "The other six pieces share the rest", 950, 230, word("peat.4", "other", -0.2), null, { w: 800 });
    tag(m, "", "<em>Drawn at " + NP + "%. Three peat maps give " + pc(F("peat_det_lo")) + " to " + pc(F("peat_det_hi")) + "%</em>", 880, 720, tH + 0.4, null, { w: 920 });
    src(tS, t1, "The study's own count: NASA FIRMS · three peat maps: the Forestry Ministry's peat units, Global Forest Watch, PEATGRIDS");
  }
  {
    // drained, in 3D: on "canals" a canal is dug across the block and the camera turns to look along it; on "lower" the water drops,
    // lowest at the canal; on "dry" the top dries pale; on "burn" fire smoulders under the surface, the camera low by the cut, and
    // creeps; smoke seeps up, "out of sight". peat.6: a staff at the canal's edge, and the law's line 0.4 m below the surface
    const t0 = at("peat.5", -0.3), t1 = at("peat.7", -0.3), tC = word("peat.5", "canals", -0.2), tL = word("peat.5", "lower", -0.2), tD = word("peat.5", "dry", -0.25),
      tB = word("peat.5", "burn", -0.2), tO = word("peat.5", "out", -0.1), tWk = word("peat.5", "weeks", -0.2), tR = at("peat.6", -0.2), tLaw = word("peat.6", "law", -0.2),
      tN = word("peat.6", "0.4", -0.3), tWt = word("peat.6", "water", -0.2), m = scene(t0, t1, "push");
    burnRnd(408 + 24);
    const P = peatU({ wet: 0.45 }, t0, t1 + 0.1), top = PEAT0.h, LW = PEAT0.cx - PEAT0.cw / 2 - 0.16;
    panel(t0, t1);
    shot(t0, t1, { tx: 0.6, ty: 2.3, tz: 0, dist: 23.5, az: -26, el: 20, shiftX: 0.21, shiftY: 0.03 }, { fin: 0.6, fout: 0.45 });
    move(t0, tC - t0 - 0.1, { az: -18, dist: 22.5 });
    tl.to(P, { canal: 1, duration: 1.1, ease: "power2.inOut" }, tC);
    move(tC, 1.7, { az: 10, el: 25, tx: 1.1, dist: 20.5 });
    tl.to(P, { table: 0.8, drop: 1.6, wet: 1, duration: 1.6, ease: "power2.inOut" }, tL);
    tl.to(P, { dry: 1, duration: 1.0, ease: "sine.out" }, tD);
    move(tL + 1.7, Math.max(0.6, tB - tL - 1.2), { tx: -1.0, ty: 2.3, dist: 16.5, az: -10, el: 7 });
    tl.to(P, { fire: 1, duration: 1.0, ease: "power2.out" }, tB);
    tl.fromTo(P, { fx: -2.8 }, { fx: -0.9, duration: tR - tB, ease: "none", immediateRender: false }, tB);
    tl.to(P, { smoke: 0.9, duration: 1.2 }, tO);
    move(tWk - 0.5, tR - tWk + 0.3, { ty: 2.9, el: 14, dist: 18, az: -16 });
    spot("Canal", PEAT0.cx + 0.6, top + 0.05, 2.2, tC + 0.8, tL + 1.6, { w: 200 });
    spot("Water table", -4.3, top - 0.84, 2.22, tL + 1.5, tR - 0.1, { w: 260 });
    spot("Dry peat", -4.3, top - 0.3, 2.22, tD + 0.5, tR - 0.1, { w: 220 });
    spot("Fire, under the surface", -1.9, top - 0.45, 2.22, tB + 0.6, tR - 0.1, { w: 340, cls: "hotspot" });
    // peat.6: the law, on a staff at the canal's edge
    tl.to(P, { fire: 0.3, smoke: 0.15, duration: 1.2 }, tR);
    move(tR, 1.8, { tx: 0.9, ty: 2.3, dist: 13.5, az: 4, el: 7 });
    tl.to(P, { staff: 1, duration: 0.7, ease: "power2.out" }, tLaw);
    tl.to(P, { law: 1, duration: 0.5 }, tN);
    spot(F("wt_limit").toFixed(1) + " m below the surface", LW + 0.08, top - F("wt_limit"), 2.25, tN + 0.2, t1 - 0.1, { w: 330 });
    spot("The water: deeper than that", LW + 0.08, top - 1.53, 2.25, tWt, t1 - 0.1, { w: 360 });
    headline(m, "Normally, peat is *too wet* for fire to spread underground", LX, 124, { w: 680, size: 48, accent: "#7FD4F0", step: 0.05 }, t0 + 0.2, tR);
    tag(m, "", "Canals drain it, and the water drops", LX, 320, tC, tR, { w: 660 });
    tag(m, "", "Dry peat can burn underground, out of sight, for weeks or even months", LX, 420, tD, tR, { w: 660, cls: "amber" });
    src(t0, tR, "Illustration · NASA Science, 2026 · Nikonovas et al. 2020");
    tag(m, "", "Since 2014, Indonesian law on planted peat", LX, 120, tR + 0.1, null, { w: 720 });
    hero(m, LX, 190, F("wt_limit").toFixed(1) + " metres", { pre: "Water deeper than this below the surface", sub: "counts as damaged peat", size: 96, color: "cy", w: 720 }, word("peat.6", "0.4", -0.4), null);
    means(m, "About knee deep", LX, 470, word("peat.6", "knee", -0.3), null, { w: 660, kicker: "That's" });
    src(tR, t1, "Illustration · Government Regulation 71/2014");
  }
  {
    const { t0, t1 } = inShort("peat.7", { em: ["but", "wet,"], w: 830 });
    const tK = word("peat.7", "Kept", -0.35), g = layer(t0, tK + 0.15, "cut"), x0 = 1040, w = 104, y = 420, h = 92;
    for (let i = 0; i < 7; i++) on(block(g, x0 + i * (w + 8), y, w, h, i ? "earth" : "peat", { depth: 12 }), t0 + 0.3 + i * 0.05, null, { in: 0.3 });
    { const NP = Math.round(((F("peat_det_lo") + F("peat_det_hi")) / 2) * 100), fill = [0, 0, 0, 0, 0, 0, 0]; for (let i = 0; i < 100; i++) { const pi = i < NP ? 0 : 1 + ((i - NP) % 6), k = fill[pi]++, cx = x0 + pi * (w + 8) + 12 + (k % 8) * 12, cy = y - 22 - Math.floor(k / 8) * 12; on(svgEl("circle", { cx, cy, r: 4.8, class: "sparkdot" }, g), t0 + 0.7 + i * 0.012, null, { in: 0.2 }); } }
    say(g, x0, y + h + 44, pc(F("peat_land_lo")) + " to " + pc(F("peat_land_hi")) + "% of the land", "small-c", "start", t0 + 0.6); say(g, x0, y + h + 78, pc(F("peat_det_lo")) + " to " + pc(F("peat_det_hi")) + "% of the fire detections", "small-c", "start", t0 + 1.1);
    // "Kept wet": the drained block again, its water rising back to the surface and the top wet again
    const P = peatU({ canal: 1, table: 0.8, drop: 1.6, dry: 1, wet: 0.8 }, tK, t1 + 0.1);
    shot(tK, t1, { tx: 0.7, ty: 2.4, tz: 0, dist: 23, az: -22, el: 18, shiftX: 0.22, shiftY: 0.03 }, { fin: 0.6, fout: 0.5 });
    move(tK, t1 - tK, { az: -9, dist: 22 });
    tl.to(P, { table: 0.02, drop: 0.12, dry: 0, duration: 2.4, ease: "power2.inOut" }, tK + 0.4);
  }
