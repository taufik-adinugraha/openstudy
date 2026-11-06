  // ═════════════ style test: how bad was 2026? ═════════════
  // One world instead of slides. No subtitles on the picture and no headline strip: the voice carries the words. NASA's
  // photograph of the smoke opens it, the question set big as it is said. The camera goes through the photograph to the
  // satellite's pass, then down to one relief map that carries the rest: the counts stand on the map, 2015 and 2026 stand in
  // the Java Sea as two columns, a date ribbon along the bottom carries the season's days. The camera never stops.
  const RIB = { x0: LX, x1: RX, y: 836, days: 92 }, DX = (RIB.x1 - RIB.x0) / RIB.days;        // 1 August to 31 October
  const dOf = (iso) => { const [yy, mm, dd] = iso.split("-").map(Number); return Math.round((Date.UTC(yy, mm - 1, dd) - Date.UTC(yy, 7, 1)) / 86400000); };
  const TA = at("season.1", -2.6), T2 = at("season.2", -0.3), TM = word("season.2", "marks", -0.2), TEND = S.total;
  const PCT = Math.round((100 * F("y2026")) / F("y2015"));                                       // as the voice works it out
  const CRED = (t0, t1, text) => src(t0, t1, text, { x: LX, anchor: "start", y: 914 });

  // ── the photograph and the question ──
  {
    const m = scene(TA, T2 + 0.9);
    const ph = image(m, "assets/nasa-smoke.jpg", -60, -140, 2040, 1360, "bleed photobleed");
    tl.fromTo(ph, { scale: 1.0, x: 0, y: 0 }, { scale: 1.1, x: -60, y: -16, duration: T2 - 0.2 - TA, ease: "none" }, TA);
    tl.to(ph, { scale: 1.5, x: -150, y: -40, duration: 1.1, ease: "power2.in" }, T2 - 0.2);      // through the photograph, to space
    const vg = box(m, "vig photoveil", "", 0, 0, 1920); vg.style.height = "1080px";
    kinetic(m, "season.1", { x: LX, y: 300, w: 1180, size: 108, em: ["worst", "since", "2015."] });
    on(box(m, "pcredit photocredit", "Smoke over Borneo, 1 September 2026 · NASA Earth Observatory image by Lauren Dauphin", LX, 896, 1500), TA + 0.3, T2 + 0.4, { in: 0.35 });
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
  const rb = layer(at("season.3", 0.1), TEND - 1.0);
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
    tl.to(RL, { camLon: WEST.camLon + 0.9, camAlt: WEST.camAlt - 0.9, tgtLat: WEST.tgtLat - 0.4, duration: TEND - (tW + 2.4), ease: "sine.inOut" }, tW + 2.4);   // never still: a slow drift to the end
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
    CRED(t0, TEND - 0.3, "Fire detections: NASA FIRMS, VIIRS on Suomi NPP, cleaned by the study · relief: NASA Blue Marble on ETOPO 2022");
    reliefOff(TEND - 0.1);
  }
