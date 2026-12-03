  // ═════════════ 10 · the answer ═════════════
  // The map at dawn and the search box with the title question in it. The road and its gantry: the five lamps light one by one
  // with the voice, teal, amber, amber, amber, half teal. The first three shine clear; the frosted rings on speed and cost pulse:
  // rough. The hundred on the road together; a dotted line starts from one door and fades before it arrives: no single trip; at
  // the roadside the ojek and the local bus in grey outline. The good news: the light warms; TransJakarta's buses pull in one
  // after another and the gate counter spins; a glass column for 2019 and a lit bar for 2025 (+57%, 150 million more). The
  // yearly bars again: a light steps up them from 2020, each higher than the last, through the glass line of 2019 at 2024. The
  // map: a pin drops on one city, then a second, then a third: when they leave, how far, by what. The end card.
  {
    const c0 = BEG("close"), t1 = at("close.1"), t2 = at("close.2"), t3 = at("close.3"), t4 = at("close.4"), t5 = at("close.5");
    const t6 = at("close.6"), t7 = at("close.7"), t8 = at("close.8");
    const JX = 106.84;
    // ── close.1 · the map at dawn; the search box with the title question ──
    studioOff(c0 + 0.5, 0.4); veilLight(c0 + 0.45, { k: 0.55, in: 0.3, out: 0.6 });
    reliefOn(c0 + 0.45, { camLon: JX - 0.16, camLat: -6.98, camAlt: 0.30, tgtLon: JX - 0.13, tgtLat: -6.24, fov: 34, night: 0.66, lightsK: 0.9 }, 0.7);
    camR(c0 + 0.5, t2 - c0, { camLon: JX - 0.1, camLat: -6.94, camAlt: 0.34, tgtLon: JX - 0.1, tgtLat: -6.26 }, "sine.inOut");
    const m1 = scene(c0 + 0.4, t2 + 0.2, "cut");
    recapAsk(m1, ["hook.1"], { x: LX, y: 170, w: 1080, size: 34, label: "What people ask", t: c0 + 0.7, out: t2 }).classList.add("solo");
    // ── close.2 · the road and its gantry: the five lamps light one by one with the voice ──
    const tCut2 = t2 - 0.2;
    reliefOff(tCut2 + 0.05, 0.35); veilLight(tCut2, { k: 0.55, in: 0.3, out: 0.55 });
    lampsDark(tCut2 - 0.1);
    studioOn(tCut2, { tx: GX + 2, ty: 3.0, tz: 0.4, dist: 24, az: 72, el: 6, night: 0.45 }, 0.4);
    camU(tCut2 + 0.1, t3 - tCut2 + 0.2, Object.assign({}, CAMG, { dist: 17, el: 4, ty: GH - 1.0 }), "sine.inOut");
    const tL = [wx("close.2", "riders,", -0.1), wx("close.2", "share", -0.1), wx("close.2", "stops", -0.1), wx("close.2", "speed,", -0.1), wx("close.2", "cost,", -0.1)];
    tL.forEach((t, i) => { lampLit(i, t); lampName(i, t - 0.1, t4 - 0.2); });
    const ANS = ["yes", "no", "no", "no", "for some trips"];
    tL.forEach((t, i) => lab3("<b>" + ANS[i] + "</b>", GX + 0.3, GH + 0.6, GZ[i], t + 0.3, t4 - 0.2, (i === 0 || i === 4 ? "teal" : "amber") + " up plate nmx", { w: 170, dy: -6 }));
    // (stage C, the panel's A2: "rough" under both frosted lamps wherever they show, under their names here)
    [3, 4].forEach((i) => roughLab(i, tL[i] + 0.4, t4 - 0.2, { dy: 60 }));
    // ── close.3 · the first three shine clear; the frosted rings on speed and cost pulse: rough ──
    const tRough = wx("close.3", "rough.", -0.2), tMod = wx("close.3", "models", -0.2);
    FROST.forEach((f, k) => { [[0, 0.8], [0.45, 0.25], [0.9, 0.8], [1.4, FROSTK]].forEach(([dt, v]) => tl.to(f.halo, { on: v, duration: 0.3, ease: "sine.inOut" }, tMod + dt + k * 0.1)); });
    camU(t3 + 0.1, t4 - t3, { az: 56, dist: 16.5 }, "sine.inOut");
    // ── close.4 · the hundred on the road together; a dotted line starts from one door and fades before it arrives; the ojek and
    //    the local bus in grey outline at the roadside ──
    const tWhich = wx("close.4", "which", -0.2), tFoot = wx("close.4", "angkot,", -0.3), tLocal = wx("close.4", "local", -0.3);
    HUN.forEach((v) => { inSlot(v, t4 - 0.4); vOn(v.it, t4 - 0.3 + (v.slot % 10) * 0.02, 0.3); });
    camU(t4 - 0.3, tWhich - t4 + 0.4, { tx: -4, ty: 0.4, tz: 0.8, dist: 32, az: -6, el: 44 }, "power2.inOut");
    const H4 = HOUSES[2 * HCOLS + 12], L4 = laneZ(2), ND4 = 18, X41 = H4.door[0] + 9;
    const DOT4 = addU({ kind: "bars", x: 0, y: 0, z: 0, bars: Array.from({ length: ND4 }, (_, k) => bx(H4.door[0] + 0.3 + (X41 - H4.door[0] - 0.3) * k / (ND4 - 1), 0.01, L4, 0.14, 0.03, 0.14, "rkSteel")) }, t4, t5);
    tl.to(DOT4.bars, { grow: 1, duration: 0.2, stagger: 1.6 / ND4 }, tWhich);
    tl.to(DOT4.bars, { grow: 0, duration: 0.6, stagger: 0.03 }, tWhich + 1.5);
    lab3("no single trip", X41, 0.4, L4, tWhich + 1.2, tFoot, "nmx up plate", { w: 200, dy: -8 });
    const OJ4 = veh("van", "grey", 2.4, 6.1, t4, t5 + 0.2, { s: 1.3 }), LB4 = [0, 1, 2, 3].map((k) => veh("bus", "teal", 4.6 + k * 1.35, 6.1, t4, t5 + 0.2, { s: 1.05 }));
    if (F("n_bus_services") !== 4) throw new Error("the models no longer have four local bus services");
    vOn(OJ4, tFoot - 0.2); LB4.forEach((v, k) => vOn(v, tLocal - 0.4 + k * 0.15));
    const O4a = addU({ kind: "outline", x: 2.4, y: 0, z: 6.1, w: 1.3, h: 0.8, d: 0.6, on: 0, color: 0xb4c3d2 }, t4, t5 + 0.2);
    tl.to(O4a, { on: 0.9, duration: 0.4 }, tFoot);
    lab3("angkot<em>not in the models</em>", 2.4, 1.0, 6.1, tFoot + 0.3, t5 - 0.1, "nmx up plate grey nw", { w: 260, dy: -8 });
    lab3("four local bus services<em>in the models</em>", 6.6, 1.0, 6.1, tLocal + 0.2, t5 - 0.1, "teal nmx up plate nw", { w: 400, dy: -8 });
    camU(tFoot - 0.6, t5 - tFoot + 0.4, { tx: 4.6, ty: 0.5, tz: 5.0, dist: 12.5, az: -10, el: 26 }, "power2.inOut");
    tag(scene(t4 + 0.1, t5, "cut"), "What this cannot tell", "which is faster or cheaper for any one person’s trip", LX, 112, t4 + 0.3, t5 - 0.2, { cls: "plate", w: 600 });
    // ── close.5 · the good news: the light warms; TransJakarta's buses pull in one after another; the gate counter spins; a glass
    //    column for 2019, a lit bar for 2025 ──
    const tGood = wx("close.5", "good", -0.2), tTJ = wx("close.5", "TransJakarta", -0.2), tAbout = wx("close.5", "million", -0.8);
    HUN.forEach((v) => vOff(v.it, t5 - 0.3, 0.3));
    tl.to(U, { night: 0.28, duration: 1.4, ease: "sine.inOut" }, t5);
    const WARM = spot(bayX(0) + 2, 2.2, STZ + 2.4, t5, t6, { size: 8, color: 0xffd9a0, seed: 190 }); tl.to(WARM, { on: 0.22, duration: 1.2 }, t5 + 0.2);
    stationOn(t5 - 0.2, 0.6); stationSigns(t5, t6 + 0.2, [0, 1]);
    const BUS5 = [0, 1, 2].map((k) => veh("bus", "teal", -12 - k * 4, BUSZ, t5, t6, { s: 1.7 }));
    BUS5.forEach((b, k) => { vSet(b, tTJ - 0.6 + k * 1.3); tl.to(b, { x: bayX(0) - 0.05, duration: 1.2, ease: "power2.out" }, tTJ - 0.5 + k * 1.3);
      if (k < 2) tl.to(b, { x: 14, duration: 1.2, ease: "power2.in" }, tTJ + 0.9 + k * 1.3); });
    const K5 = 5.4 / F("b2025"), X19 = bayX(0) - STDX / 2 - 2.4, X25 = X19 + 1.1, Z5 = STZ + 1.35;
    const G5 = addU({ kind: "outline", x: X19, y: 0, z: Z5, w: 0.72, h: F("b_transjakarta_2019") * K5, d: 0.72, on: 0, color: 0x9fe9ff }, t5, t6 + 0.3);
    tl.to(G5, { on: 0.95, duration: 0.5 }, tTJ + 0.6);
    // (stage C, the editor's S13: 2025 a solid lit bar, 2019 the glass, as in riders.4: the laser column read as glass)
    const B5 = cols3({ vals: [F("b_transjakarta_2025")], x: X25, dx: 0, z: Z5, w: 0.7, K: K5, style: "cyan" }, t5, t6 + 0.3);
    B5.rise(0, tTJ + 1.2, 1.2);
    lab3("2019<br><b>" + Math.round(F("b_transjakarta_2019") / 1e6) + " million</b><em>boardings</em>", X19, F("b_transjakarta_2019") * K5 + 0.15, Z5, tTJ + 0.9, t6 + 0.2, "teal up plate nmx", { w: 170, dx: -190, dy: -6 });
    lab3("2025<br><b>" + Math.round(F("b_transjakarta_2025") / 1e6) + " million</b>", X25, F("b_transjakarta_2025") * K5 + 0.15, Z5, tTJ + 1.9, t6 + 0.2, "teal up plate nmx", { w: 170, dx: 10, dy: -6 });
    lab3("<b>+" + Math.round(F("tj_more_pct")) + "%</b> · " + Math.round(F("tj_more_n") / 1e6) + " million more", X25, F("b_transjakarta_2019") * K5 + (F("b_transjakarta_2025") - F("b_transjakarta_2019")) * K5 / 2, Z5,
      tAbout, t6 + 0.2, "teal plate", { w: 280, dx: 40, dy: -100 });
    // (the motion designer's S17: the unit in the counter itself, not floating over the sign)
    const C5 = lab3("", bayX(0), 1.0, STZ + 0.35, tTJ + 0.4, tAbout - 0.1, "count big plate nw", { w: 320, dy: -10 });
    const n19 = Math.round(F("b_transjakarta_2019") / 1e6), n25 = Math.round(F("b_transjakarta_2025") / 1e6);
    for (let i = 0; i <= 24; i++) { tl.set(C5, { innerHTML: '<span class="pl">' + nf(Math.round(n19 + (n25 - n19) * i / 24)) + " <small>million boardings a year</small></span>" }, tTJ + 0.5 + 2.4 * i / 24); if (i % 2 === 0) gateGlow(0, tTJ + 0.5 + 2.4 * i / 24, 0.8); }
    tag(scene(tGood - 0.2, t6, "cut"), "The good news", "TransJakarta, 2025 against 2019", LX, 112, tGood, t6 - 0.2, { cls: "plate", w: 460 });
    camU(t5 - 0.3, tTJ - t5 + 0.6, { tx: bayX(0) - 1.2, ty: 1.2, tz: STZ, dist: 15, az: -26, el: 18 }, "power2.inOut");
    camU(tTJ + 0.4, t6 - tTJ - 0.3, { tx: (X19 + bayX(0)) / 2, ty: 1.6, tz: STZ + 0.8, dist: 12.5, az: -14, el: 14 }, "sine.inOut");
    credit(t5 + 0.2, t6 - 0.2, "TransJakarta’s boardings: BPS and BPS Jakarta, as the study collected them");
    // ── close.6 · the yearly bars again: a light steps up them from 2020, each higher than the last; a glass line at the 2019 level;
    //    at 2024 the bars rise through it ──
    const tRisen = wx("close.6", "risen", -0.3), t2024 = wx("close.6", "2024,", -0.2), tPass = wx("close.6", "passed", -0.2);
    stationOff(t6 - 0.3, 0.4); tl.to(U, { night: 0.45, duration: 1.0 }, t6);
    const YRS = [2019, 2020, 2021, 2022, 2023, 2024, 2025], BXc = (i) => SX0 + i * SDX + SDX / 2, BZ6 = SZ + 2.3, SH = YRS.map((y) => F("share_y" + y));
    const YB6 = cols3({ vals: SH, x: BXc(0), dx: SDX, z: BZ6, w: 0.62, K: KS, style: "cyan" }, t6 - 0.3, t7 + 0.4);
    YRS.forEach((_, i) => YB6.rise(i, t6 - 0.1 + i * 0.08, 0.5));
    YRS.forEach((y, i) => lab3(String(y), BXc(i), 0, BZ6 + 0.5, t6, t7 - 0.1, "nmx small", { w: 80, dy: 6 }));
    const L19 = addU({ kind: "bars", x: 0, y: 0, z: 0, bars: [bx(BXc(0) - 0.45, SH[0] * KS - 0.012, BZ6, BXc(6) - BXc(0) + 0.9, 0.024, 0.8, "rkSteel")] }, t6, t7 + 0.4);
    tl.to(L19.bars, { grow: 1, duration: 0.8, ease: "power2.out" }, t6 + 0.5);
    // (stage C, the panel's M19: at the line's west end, inside the frame)
    lab3("the 2019 level", BXc(1.5), SH[0] * KS, BZ6, t6 + 0.9, t7 - 0.1, "nmx plate nw", { w: 170, dx: -85, dy: -50 });          // (over the line where 2020 and 2021 stand below it: in frame all along)
    const STEPL = block3(BXc(1), SH[1] * KS, BZ6, 0.3, 0.3, 0.3, "rkSteel", t6, t7 + 0.4, { laser: true });
    tl.to(STEPL.bars[0], { grow: 1, zap: 0.8, duration: 0.3 }, tRisen - 0.2);
    for (let i = 2; i <= 6; i++) { const t = tRisen + (i - 2) * ((t2024 - tRisen + 0.4) / 4); tl.to(STEPL, { x: BXc(i), y: SH[i] * KS, duration: 0.35, ease: "power2.out" }, t); }
    [5, 6].forEach((i) => lab3("<b>" + p1(SH[i]) + "%</b>", BXc(i), SH[i] * KS + 0.15, BZ6, tPass + (i - 5) * 0.4, t7 - 0.1, "teal up plate nmx", { w: 100, dy: -6 }));
    lab3("<b>" + p1(SH[0]) + "%</b>", BXc(0), SH[0] * KS + 0.15, BZ6, t6 + 0.8, t7 - 0.1, "up plate nmx", { w: 100, dy: -6 });
    camU(t6 - 0.3, 1.8, { tx: BXc(1.5), ty: 0.6, tz: BZ6, dist: 12, az: -6, el: 12 }, "power2.inOut");
    camU(t6 + 1.6, t7 - t6 - 1.6, { tx: BXc(4.2), ty: 0.9, dist: 13, az: 4, el: 17 }, "sine.inOut");                              // along the bars, lifting
    credit(t6, t7 - 0.2, "Share of trips inside Jakarta: Dinas Perhubungan DKI Jakarta");
    // ── close.7 · the map: a pin drops on one city with what the look-up gives, then hops to a second and a third ──
    const tLook = wx("close.7", "look", -0.3), tWhen = wx("close.7", "when", -0.2);
    studioOff(t7 + 0.1, 0.4); veilLight(t7 + 0.05, { k: 0.5, in: 0.25, out: 0.5 });
    reliefOn(t7 + 0.05, { camLon: JX - 0.05, camLat: -7.0, camAlt: 0.5, tgtLon: JX - 0.05, tgtLat: -6.38, fov: 34, night: 0.5, lightsK: 0.8, borders: 0.8 }, 0.5);
    camR(t7 + 0.1, END("close") - t7, { camLon: JX - 0.02, camAlt: 0.48 }, "sine.inOut");
    // (stage C, the Indonesian reader's S13: one place per pin, the third a regency, so those who live in one see it too)
    const CITIES = ["Kota Depok", "Kota Bekasi", "Bogor"].map((c) => UN[c]);
    CITIES.forEach((u, k) => { const P = mk(u.lon, u.lat, { h: 0.05, size: 0.32 }), t = tLook + k * 1.55;
      tl.fromTo(P, { on: 0 }, { on: 1, duration: 0.4, ease: "power2.in", immediateRender: false }, t); tl.fromTo(P, { pulse: 0 }, { pulse: 2, duration: 2, ease: "none", immediateRender: false }, t);
      tl.set(RL, { hot: [u.code, "-"] }, t - 0.02); tl.to(RL, { hotK: 0.14, duration: 0.3 }, t);
      if (k < 2) tl.to(P, { on: 0, duration: 0.3 }, t + 1.3); else tl.to(P, { on: 0, duration: 0.5 }, t8 - 0.3);
      place("<b>" + u.say + "</b><em>when they leave · how far · by what</em>", u.lon, u.lat, t + 0.2, k < 2 ? t + 1.2 : t8 - 0.3, { cls: "plate tl nw", w: 420, dx: 24, dy: -64, alt: 0.01 }); });
    tl.to(RL, { hotK: 0, duration: 0.4 }, t8 - 0.4);
    credit(t7 + 0.2, t8 - 0.3, "On the site: Your city’s commute, from " + D.credits.bps);
    // ── close.8 · the end card: the address, the Made line, every source shown, BPS's notice ──
    reliefOff(at("close.8", -0.4), 0.5); V.nosub("close.8");
    const em = V.endCard(at("close.8", -0.5), { tagline: "", asof: false, credits: '<span class="bpsn">' + D.bpsNotice + "</span>" + D.endCredits });
    tl.to(SUBSCRIM, { autoAlpha: 0, duration: 0.4 }, at("close.8", -0.5));
    on(box(em, "asof-end made", MADE, 116, 640, 1700), at("close.8", 0.6), null, { y: 8 });
  }
