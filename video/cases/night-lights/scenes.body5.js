  // ═════════════ 9 · one night a year ═════════════
  const NY = D.nyepi;
  const BALI = { night: 0.9, lightsK: 0, lightsMix: 1, exag: 6, camLon: 115.4, camLat: -12.2, camAlt: 3.05, tgtLon: 115.7, tgtLat: -8.35, tgtAlt: 0, fov: 34, shiftX: 0.12, shiftY: 0.04, borders: 0.12 };
  {
    // Bali on an ordinary night, tagged so, then on Nyepi: as the line says it almost vanishes, its lights go out, west to east, while
    // East Java and Lombok keep theirs (grey: cloud that night)
    const t0 = V.chap("nyepi").start + 0.3, t1 = at("nyepi.4", -0.3), tW = word("nyepi.1", "vanishes.", -0.3);
    reliefOn(t0, Object.assign({}, NIGHT, BALI));
    tl.set(RL.overlay, { a: "t-nyepi-before", b: "t-nyepi-during", box: NY.box, k: 1, wipe: 0, dark: 0, rep: 1 }, t0 - 0.05);
    tl.to(RL.overlay, { wipe: 1, duration: 2.2, ease: "power1.inOut" }, tW);
    tl.to(RL, { camLon: 115.5, camAlt: 3.0, duration: t1 - t0, ease: "sine.inOut" }, t0);
    tl.to(RL, { dim: 0.25, duration: 0.6 }, at("nyepi.3", -0.3));
    reliefOff(t1 + 0.1);
    const mL = scene(t0, t1);
    locator(mL, 115.2, -8.4, "Bali", t0 + 0.6, t1, 1490, 110);
    cloudKey(mL, t0 + 0.8, at("nyepi.3", -0.3));
    const m = scene(t0, at("nyepi.3", -0.3));
    askK(m, "nyepi.1", [0, 9], [9, 12], { y: 150, w: 820, size: 66, asize: 90, qem: ["Nyepi"], aem: ["vanishes"], cls: "hot", out: at("nyepi.2", -0.3) });
    const b0 = box(m, "datebox", "<small>Bali at night</small>an ordinary night, " + NY.year, LX, 420), b1 = box(m, "datebox", "<small>Bali at night</small>Nyepi, " + NY.year, LX, 420);
    gsap.set([b0, b1], { autoAlpha: 0 }); tl.set(b0, { autoAlpha: 1 }, t0 + 0.3); tl.set(b0, { autoAlpha: 0 }, tW + 1.1); tl.set(b1, { autoAlpha: 1 }, tW + 1.1);
    place("<small>Bali</small>its lights go out", 115.15, -8.4, tW + 0.4, at("nyepi.3", -0.3), { w: 260, dy: -70 });
    gloss(m, "Nyepi", "Bali's Hindu day of silence", LX, 150, word("nyepi.2", "day", -0.2), null, { w: 560 });
    // from space, Bali's light falls to 5 to 9% of an ordinary night's: of a hundred lights, more than ninety go out
    const t3 = at("nyepi.3", -0.3), m3 = scene(t3, t1), g3 = layer(t3, t1), lo = pc(F("nyepi_min")), hi = pc(F("nyepi_max"));
    svgEl("rect", { x: 0, y: 60, width: 1040, height: 840, fill: "url(#g-panel)" }, g3);
    const H = hundred(g3, LX, 330, { kind: "light", step: 38, acc: OPEN.nyepi, t0: t3 + 0.2, st: 0.003 });
    H.light(H.first(100), t3 + 0.3, 0.002);
    H.dim(H.range(hi, 100), word("nyepi.3", "falls", -0.2), 0.012);
    H.light(H.range(lo, hi), word("nyepi.3", "9", -0.2), 0.05, 0.45);
    hero(m3, LX, 120, lo + "% to " + hi + "%", { sub: "of an ordinary night's light: Bali on Nyepi, seen from space", size: 96, color: "hot", w: 760 }, word("nyepi.3", "5", -0.4), null);
    say(g3, LX + 410, 400, "more than " + Math.floor(F("nyepi_out") * 10) * 10 + "%", "big-c hot", "start", word("nyepi.3", "90", -0.3));
    say(g3, LX + 410, 454, "of its light goes out", "small-c", "start", word("nyepi.3", "90", -0.2));
    say(g3, LX, 742, "Each light: 1% of an ordinary night's light", "u-key", "start", t3 + 0.4);
    say(g3, LX, 778, "Dimmer ones: the range, " + lo + "% to " + hi + "%", "u-key", "start", word("nyepi.3", "9", 0));
    src(t0, t1, "Bali at night: NASA Black Marble, daily, " + NY.year + " and two nights before · the study's measurements of Nyepi nights · relief: ETOPO 2022");
  }
  {
    // every year clear enough to see it: Bali's light on Nyepi night against an ordinary night (the outline: 100%)
    const t0 = at("nyepi.4", -0.3), t1 = at("nyepi.5", -0.3), HB = 5.2, GX = 2.3, yrs = Object.keys(NY.by_year).sort();
    const BR = addU({ kind: "bars", x: 0, z: 0, bars: yrs.map((y, i) => ({ x: (i - 2) * GX, z: 0, w: 1.3, d: 1.3, h: NY.by_year[y] * HB, style: "amber", grow: 0 })) }, t0, t1);
    const OUT = yrs.map((y, i) => addU({ kind: "outline", x: (i - 2) * GX, y: 0, z: 0, w: 1.42, h: HB, d: 1.42, on: 0, color: 0x9fe9ff }, t0, t1));
    const tB = word("nyepi.4", "five", -0.5);
    tl.to(OUT, { on: 1, duration: 0.5, stagger: 0.08 }, t0 + 0.3);
    BR.bars.forEach((b, i) => tl.to(b, { grow: 1, duration: 0.8, ease: "power2.out" }, tB + i * 0.22));
    shot(t0, t1, { tx: 0, ty: 2.1, tz: 0, dist: 21, az: -10, el: 12, fov: 30, shiftX: 0.12 }, { az: 6 });
    yrs.forEach((y, i) => lab(y, (i - 2) * GX, 0, 1.2, word("nyepi.4", i === 0 ? "2014" : "five", -0.2) + i * 0.1, t1, "node-c tag", { w: 90, dx: -30, dy: 22 }));
    const m = scene(t0, t1);
    tag(m, "Every year clear enough to see it", F("nyepi_years") + " times, " + F("nyepi_first") + " to " + F("nyepi_last"), LX, 130, word("nyepi.4", "five", -0.3), null, { w: 520 });
    tag(m, "", "<em>Bali's light on Nyepi night. The outline: an ordinary night's light, 100%</em>", LX, 300, t0 + 0.8, null, { w: 480 });
    src(t0, t1, "The study's measurements of Nyepi nights, NASA Black Marble (daily), against two nights before");
  }
  {
    // across the straits, Lombok and East Java stay lit: the darkness is Bali's own
    const t0 = at("nyepi.5", -0.3), t1 = at("nyepi.6", -0.3);
    reliefOn(t0, Object.assign({}, NIGHT, BALI));
    tl.set(RL.overlay, { a: "t-nyepi-during", b: "t-nyepi-during", box: NY.box, k: 1, wipe: 1, dark: 0, rep: 1 }, t0 - 0.05);
    tl.to(RL, { camLat: -12.0, camAlt: 2.95, duration: t1 - t0, ease: "sine.inOut" }, t0);
    place("<small>Lombok</small>grey here: cloud that night", 116.3, -8.62, word("nyepi.5", "Lombok", -0.1), t1, { w: 260, dy: 40 });
    place("<small>East Java</small>stays lit", 114.25, -8.3, word("nyepi.5", "East", -0.2), t1, { w: 200, left: true });
    place("<small>Bali</small>dark: its own, not the weather's", 115.15, -8.45, word("nyepi.5", "Bali's", -0.3), t1, { w: 300, dy: -60 });
    const m = scene(t0, t1);
    tag(m, "Nyepi night, " + NY.year, "across the straits, East Java stays lit", LX, 130, t0 + 0.3, null, { w: 560 });
    tag(m, "Lombok", "seen clearly on Nyepi in " + F("ny_lombok_years") + ": it stayed lit", LX, 300, word("nyepi.5", "Lombok", 0.2), null, { w: 560 });
    cloudKey(m, t0 + 0.6, t1);
    src(t0, t1, "NASA Black Marble, daily, " + NY.year + " · the study's Nyepi checks · relief: ETOPO 2022");
  }
  {
    // the power stays on: as the lights go out, Bali's light seen from space falls to 5 to 9% of an ordinary night; as the
    // electricity does not, the island's peak electricity use falls only about 35%, by PLN, the state power company, on an
    // average Nyepi; under it, PLN's forecast for one Nyepi against that year's highest peak
    const t0 = at("nyepi.6", -0.3), t1 = at("nyepi.7", -0.3), tL = word("nyepi.6", "lights", -0.2), tE = word("nyepi.6", "electricity", -0.1), W = 760;
    tl.to(RL, { dim: 0.55, duration: 0.6 }, t0);
    tl.to(RL.overlay, { k: 0, duration: 0.4 }, t1 - 0.4);
    reliefOff(t1 + 0.1);
    const m = scene(t0, t1), g = layer(t0, t1), X = LX, lo = F("nyepi_min"), hi = F("nyepi_max"), left = 1 - F("pln_peak_drop_pct") / 100;
    svgEl("rect", { x: 0, y: 60, width: 1120, height: 840, fill: "url(#g-panel)" }, g);
    const bar = (y, v, cls, t, d, label, val, vt) => {
      say(g, X, y - 16, label, "sh-lab", "start", t0 + 0.2);
      on(block(g, X, y, W, 44, "track", { depth: 6 }), t0 + 0.2, null, { in: 0.3 });
      const r = svgEl("rect", { x: X, y, width: W, height: 44, rx: 4, class: "dropbar " + cls }, g); V.origin(r, X + " " + (y + 22));
      tl.fromTo(r, { autoAlpha: 0 }, { autoAlpha: 1, duration: 0.3 }, t0 + 0.2);
      tl.fromTo(r, { scaleX: 1 }, { scaleX: v, duration: d, ease: "power2.inOut", immediateRender: false }, t);
      say(g, X + W * v + 18, y + 34, val, "sh-val " + cls, "start", vt);
      return r;
    };
    bar(200, hi, "amber", tL, 1.2, "Bali's light, seen from space", pc(lo) + "% to " + pc(hi) + "% of an ordinary night", tL + 1.0);
    bar(360, left, "cy", tE, 0.9, "Bali's peak electricity use, on an average Nyepi (PLN)", "down about " + F("pln_peak_drop_pct") + "%", tE + 0.7);
    tag(m, "PLN, the state power company", "For Nyepi " + F("pln_nyepi_year") + " it expected a peak of " + nf(F("pln_nyepi_mw")) + " MW, against " + nf(F("pln_year_mw")) + " MW at the year's highest by then",
      LX, 450, t0 + 0.6, null, { w: 760, cls: "small-tag" });
    tag(m, "", F("nusa_penida_text"), LX, 572, t0 + 1.0, null, { w: 800, cls: "small-tag" });     // the one island where it is switched off (same article)
    src(t0, t1, "PLN, via detikBali (" + F("pln_article_date") + ") · the study's measurements of Nyepi nights");
  }
  {
    const { t0, t1, m } = inShort("nyepi.7", { em: ["holy", "dark,", "power", "still"], w: 860 });
    // Bali in relief again, an ordinary night giving way to Nyepi's, west to east, behind the words
    reliefOn(t0, Object.assign({}, NIGHT, BALI, { shiftX: 0.26 }));
    tl.set(RL.overlay, { a: "t-nyepi-before", b: "t-nyepi-during", box: NY.box, k: 1, wipe: 0, dark: 0, rep: 1 }, t0 - 0.05);
    tl.to(RL.overlay, { wipe: 1, duration: 2.4, ease: "power1.inOut" }, t0 + 1.2);
    tl.to(RL, { camLon: BALI.camLon + 0.35, camAlt: BALI.camAlt - 0.2, duration: t1 - t0 + 0.4, ease: "sine.inOut" }, t0);
    tl.set(RL.overlay, { k: 0 }, t1 + 0.3);
    reliefOff(t1 + 0.05);
    svgEl("rect", { x: 0, y: 0, width: 1160, height: 1080, fill: "url(#g-panel)" }, layer0(t0, t1, "cut"));
    cloudKey(m, t0 + 0.8, t1 - 0.05);
    src(t0, t1, "NASA Black Marble, daily, " + NY.year + " · grey: no clear view that night · relief: ETOPO 2022");
  }

  // ═════════════ 10 · where to see the stars ═════════════
  {
    // the 2025 sky map: often closer than you think
    const t0 = V.chap("find").start + 0.3, t1 = at("find.4", -0.3), MP = D.sky.maps;
    reliefOn(t0, Object.assign({}, NIGHT, WIDE, { night: 1, lightsK: 0.12, exag: 6, shiftX: 0.2, borders: 0.25 }));
    tl.set(RL.overlay, { a: "t-sky-2025", b: "t-sky-2025", box: MP.box, k: 0, wipe: 0, dark: 0.6, rep: 0 }, t0 - 0.05);
    tl.to(RL.overlay, { k: 1, duration: 1.0 }, t0 + 0.3);
    tl.to(RL, { camLon: 119.0, duration: t1 - t0, ease: "sine.inOut" }, t0);
    tl.to(RL, { dim: 0.35, duration: 0.6 }, at("find.2", -0.3));
    const m = scene(t0, at("find.2", -0.3));
    askK(m, "find.1", [4, 12], [12, 14], { y: 170, w: 860, size: 72, asize: 96, qem: ["Milky", "Way"], aem: ["nearby"], cls: "cy" });
    on(skyKey(m, 1180, 520, 660), t0 + 0.8, null, { y: 10 });
    // from home, at least faintly; clearly, within about 7 km
    svgEl("rect", { x: 0, y: 60, width: 1040, height: 840, fill: "url(#g-panel)" }, layer(at("find.2", -0.3), t1));
    const t2 = at("find.2", -0.3), m2 = scene(t2, at("find.3", -0.3)), g2 = layer(t2, at("find.3", -0.3)), nS = pc(F("mw_see")), nH = F("mw_median_share");
    const A = hundred(g2, LX, 400, { kind: "dot", step: 34, acc: OPEN.find, t0: t2 + 0.2, st: 0.003 });
    A.light(A.first(nS), word("find.2", "68", -0.2), 0.012);
    hero(m2, LX, 120, nS + "%", { sub: "can still see it from home, at least faintly", size: 84, color: "violet", w: 380 }, word("find.2", "68", -0.4), null);
    const B = hundred(g2, LX + 430, 400, { kind: "dot", step: 34, acc: OPEN.find, t0: word("find.2", "clearly,", -0.6), st: 0.003 });
    B.light(B.first(nH), word("find.2", "50", -0.2), 0.012);
    hero(m2, LX + 430, 120, Math.round(F("mw_median_km")) + " km", { pre: "Within about", sub: "a sky where it shows clearly, for " + nH + "% of Indonesians", size: 84, color: "cy", w: 420 }, word("find.2", "within", -0.4), null);
    say(g2, LX, 790, "Each dot: 1% of Indonesians", "u-key", "start", t2 + 0.4);
    // the ring of seven kilometres: a small town at night under its own glow; a line of seven kilometres runs out from it and
    // draws the ring round it; as the camera draws back past the ring (and widens, so more of the sky is in view), the town's glow
    // falls away and the Milky Way shows, arching from beyond the ring over the town. The camera keeps the town clear of the source
    // line and the subtitles; each label has its own place: the town's above it, the distance under the line, "out here" above the
    // ring, on a leader down to the point where the line meets the ring
    const tR = word("find.2", "To", -0.4), t3 = at("find.3", -0.3), tOut = word("find.2", "have", -0.2), tLn = word("find.2", "within", -0.4), R7 = 10, DIR = -12;
    tl.to(RL, { on: 0, duration: 0.45, ease: "sine.in" }, tR - 0.45);
    tl.to(RL, { on: 1, duration: 0.6, ease: "sine.out" }, t3 - 0.05);
    const SKY7 = addU({ kind: "skydome", r: 90, ratio: 5, mw: 1, keep: 1, t: 0, on: 1, size: 2.4, band: [-0.355, -0.881, -0.312] }, tR, t3 - 0.05);
    const TOWN7 = addU({ kind: "village", n: 12, cols: 4, gap: 1.35, x: 0, z: 0, seed: 17, lit: 1, kits: [], outK: 0, t: 0 }, tR, t3 - 0.05);
    const LINE7 = addU({ kind: "bars", x: 0, y: 0, z: 0, rot: DIR, bars: [{ x: 0, z: 0, axis: "x", t: 0.12, d: 0.12, y: 0.04, h: R7, style: "cyan", laser: true, zap: 0, grow: 0 }] }, tR, t3 - 0.05);
    const RING7 = [-0.16, 0, 0.16].map((d) => addU({ kind: "model", name: "zonering", x: 0, y: 0.06, z: 0, r: R7 + d, rot: -90 - DIR, k: 0, on: 1 }, tR, t3 - 0.05));
    tick([SKY7, TOWN7], tR, t3);
    tl.to(SKY7, { ratio: 0.8, duration: 2.4, ease: "sine.inOut" }, tOut);
    tl.to(LINE7.bars[0], { grow: 1, duration: 0.9, ease: "power2.out" }, tLn); zap3(LINE7.bars[0], tLn, 0.9);
    tl.to(RING7, { k: 1, duration: 1.2, ease: "power1.inOut" }, tLn + 0.5);
    shot(tR, t3 - 0.05, { tx: 0, ty: 0.6, tz: 0, dist: 19, az: -24, el: 15, fov: 36, shiftX: 0.24, shiftY: 0.06, night: 1 });
    tl.to(U, { az: -20, duration: Math.max(0.5, tOut - tR), ease: "sine.inOut" }, tR);                     // a slow turn round the town as it is named
    tl.to(U, { dist: 30, el: 13, fov: 50, az: DIR + 4, ty: 0.3, shiftY: 0.11, duration: 2.4, ease: "sine.inOut" }, tOut);
    tl.to(U, { az: DIR + 7, duration: Math.max(0.5, t3 - 0.05 - tOut - 2.4), ease: "sine.inOut" }, tOut + 2.4);
    const rad = (DIR * Math.PI) / 180, ex = Math.cos(rad), ez = -Math.sin(rad);
    lab("a town at night", 0, 2.2, 0, tR + 0.8, t3 - 0.3, "node-c tag amber", { w: 220, dy: -40 });
    lab("about " + Math.round(F("mw_median_km")) + " km", 0.62 * R7 * ex, 0.2, 0.62 * R7 * ez, word("find.2", "7", -0.2), t3 - 0.3, "node-c tag", { w: 170, dy: 14 });
    lab(lead(-420, -240, 410) + "out here, the Milky Way shows clearly", R7 * ex, 0.2, R7 * ez, tLn + 1.6, t3 - 0.3, "node-c tag", { w: 410, dx: -420, dy: -240 });
    // a truly dark sky is further: within 100 km for about 45%
    const m3 = scene(t3, t1), g3 = layer(t3, t1), nD = pc(F("dark_within_100"));
    gloss(m3, "A truly dark sky", "almost untouched by artificial light", LX, 120, word("find.3", "truly", -0.2), null, { w: 560 });
    const C = hundred(g3, LX, 400, { kind: "dot", step: 34, acc: OPEN.find, t0: t3 + 0.3, st: 0.003 });
    C.light(C.first(nD), word("find.3", "45", -0.2), 0.012);
    hero(m3, LX + 430, 400, "about " + nD + "%", { sub: "of Indonesians have one within " + F("dark_km") + " km", size: 84, color: "cy", w: 520 }, word("find.3", "45", -0.4), null);
    say(g3, LX, 790, "Each dot: 1% of Indonesians", "u-key", "start", t3 + 0.4);
    src(t0, tR, "The study's sky map, " + F("map_last") + ", and where people live (BPS) · relief: ETOPO 2022");
    src(tR, t3, "The study's sky map, " + F("map_last") + ", and where people live (BPS) · a town, its glow and the ring: illustration, not to scale");
    src(t3, t1, "The study's sky map, " + F("map_last") + ", and where people live (BPS) · relief: ETOPO 2022");
  }
  {
    // two journeys on Java to the nearest truly dark sky: from central Jakarta, west; from Yogyakarta, all the way east
    const t0 = at("find.4", -0.3), t1 = at("find.6", -0.3), C = D.find.cities, tB = at("find.5", -0.3);
    tl.to(RL, { dim: 0, duration: 0.5 }, t0);
    tl.to(RL, { camLon: 110.3, camLat: -16.2, camAlt: 6.6, tgtLon: 110.3, tgtLat: -7.3, shiftX: 0.0, shiftY: 0.08, exag: 2, duration: 2.2, ease: "sine.inOut" }, t0);
    const AJ = { lon0: C[0].lon, lat0: C[0].lat, lon1: C[0].tlon, lat1: C[0].tlat, lift: 0.06, r: 0.03, k: 0, color: 0x7fe9ff };
    const AY = { lon0: C[1].lon, lat0: C[1].lat, lon1: C[1].tlon, lat1: C[1].tlat, lift: 0.1, r: 0.03, k: 0, color: 0x7fe9ff };
    RL.arcs.push(AJ, AY);
    tl.to(AJ, { k: 1, duration: 1.4, ease: "power1.inOut" }, word("find.4", "140", -0.6));
    tl.to(AY, { k: 1, duration: 1.8, ease: "power1.inOut" }, word("find.4", "450", -0.6));
    tl.to([AJ, AY], { k: 0, duration: 0.6 }, tB);
    const km = (v) => Math.round(v / 10) * 10, kmL = (html, lon, lat, ta, tb, v, tv, o) => { const e = place(html + "<b class='kmv'></b><b> km</b>", lon, lat, ta, tb, o); V.count(e.querySelector(".kmv"), km(v), tv, 1.0); return e; };
    place("<small>Central Jakarta</small>", C[0].lon, C[0].lat, word("find.4", "Jakarta,", -0.2), tB, { w: 220, dy: -64 });
    kmL("<small>" + F("jkt_dark_in") + "</small>about ", C[0].tlon, C[0].tlat, word("find.4", "Pandeglang,", -0.4), tB, F("jkt_dark_km"), word("find.4", "140", -0.5), { w: 230, dy: 22 });
    place("<small>Yogyakarta</small>", C[1].lon, C[1].lat, word("find.4", "Yogyakarta,", -0.2), tB, { w: 220, left: true, dy: 16 });
    kmL("<small>" + F("yog_dark_in") + "</small>about ", C[1].tlon, C[1].tlat, word("find.4", "Situbondo,", -0.4), tB, F("yog_dark_km"), word("find.4", "450", -0.5), { w: 230, left: true, dy: -80 });
    // Bali and Madura: no truly dark sky on either island (everywhere else dimmed, the two islands left as they are)
    const isBM = new Set(D.find.nodark), restR = D.regs.filter((r) => !isBM.has(r.id) || !/^(Bali|Jawa Timur)$/.test(r.prov || "")).map((r) => r.id);
    const fillN = {}; restR.forEach((id) => (fillN[id] = [4, 9, 18, 1]));
    heatSet(tB, fillN, restR, "nodark-dim");
    tl.to(RL, { camLon: 114.6, camLat: -12.6, camAlt: 4.0, tgtLon: 114.5, tgtLat: -7.8, shiftX: 0.12, shiftY: 0, exag: 6, duration: 2.0, ease: "sine.inOut" }, tB);
    tl.to(RL.heat, { k: 1, duration: 1.2 }, word("find.5", "Madura,", -0.4));
    tl.to(RL, { on: 0, duration: 0.6, ease: "sine.in" }, t1 - 0.6);
    tl.to(RL.overlay, { k: 0, duration: 0.5 }, t1 - 0.5); tl.to(RL.heat, { k: 0, duration: 0.5 }, t1 - 0.5);
    place("<small>Bali</small>no truly dark sky", 115.15, -8.4, word("find.5", "Bali", -0.2), t1, { w: 240 });
    place("<small>Madura</small>no truly dark sky", 113.3, -7.05, word("find.5", "Madura,", -0.2), t1, { w: 240, left: true });
    const m = scene(t0, tB);
    tag(m, "The nearest truly dark sky", "in a straight line, on the same island", LX, 130, t0 + 0.3, null, { w: 560 });
    src(t0, t1, "The study's sky map, " + F("map_last") + " · distances in a straight line · relief: ETOPO 2022");
  }
  {
    // the darkest nights: the clearest in the dry season, and near a new moon
    const t0 = at("find.6", -0.3), t1 = at("find.7", -0.3), g = layer(t0, t1), m = scene(t0, t1), MS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"];
    const cm = MON.indexOf(F("clearest_month")), X0 = LX, Y0 = 300, CW = 112;
    tag(m, "The clearest nights", "in the dry season: clearest of all for most people, " + F("clearest_month"), LX, 120, word("find.6", "clearest", -0.2), null, { w: 900 });
    const CL = MON.map((mo) => D.clear[mo] || 0), cMax = Math.max(...CL);
    MS.forEach((mo, i) => { const r = svgEl("rect", { x: X0 + i * (CW + 8), y: Y0, width: CW, height: 64, rx: 10, class: "mcell" + (i === cm ? " on" : "") }, g); on(r, t0 + 0.2 + i * 0.03, null, { in: 0.25 });
      const sh = svgEl("rect", { x: X0 + i * (CW + 8), y: Y0, width: CW, height: 64, rx: 10, class: "mcell-sh" }, g); tl.fromTo(sh, { opacity: 0 }, { opacity: 0.06 + 0.94 * Math.sqrt(CL[i] / cMax), duration: 0.4 }, word("find.6", "dry", -0.3) + i * 0.04);
      say(g, X0 + i * (CW + 8) + CW / 2, Y0 + 42, mo, "mcell-t" + (i === cm ? " on" : ""), "middle", t0 + 0.2 + i * 0.03); });
    say(g, X0, Y0 + 100, "Shaded by how many people find that month the clearest, at their nearest truly dark sky", "u-key", "start", word("find.6", "dry", 0.2));
    tag(m, "The darkest", "near a new moon", LX, 470, word("find.6", "darkest", -0.2), null, { w: 600 });
    [0.0, 0.25, 0.5, 0.75].forEach((ph, i) => {
      const cx = X0 + 60 + i * 200, cy = 660, R = 48, mg = svgEl("g", {}, g);
      svgEl("circle", { cx, cy, r: R, class: "moon-dk" }, mg);
      const lit = ph === 0 ? "" : ph === 0.5 ? "M" + cx + " " + (cy - R) + "A" + R + " " + R + " 0 1 1 " + cx + " " + (cy + R) + "A" + R + " " + R + " 0 1 1 " + cx + " " + (cy - R) + "Z"
        : "M" + cx + " " + (cy - R) + "A" + R + " " + R + " 0 0 " + (ph < 0.5 ? 1 : 0) + " " + cx + " " + (cy + R) + "A" + (R * 0.05) + " " + R + " 0 0 " + (ph < 0.5 ? 1 : 0) + " " + cx + " " + (cy - R) + "Z";
      if (lit) svgEl("path", { d: lit, fill: "url(#g-moon)" }, mg);
      if (ph === 0) svgEl("circle", { cx, cy, r: R + 10, class: "moon-ring" }, mg);
      on(mg, word("find.6", "darkest", 0) + i * 0.12, null, { in: 0.3 });
      say(g, cx, cy + R + 40, ["new moon", "first quarter", "full moon", "last quarter"][i], "tick-s" + (ph === 0 ? " cy-t" : ""), "middle", word("find.6", "new", -0.2) + i * 0.08);
    });
    src(t0, t1, "The study's count of clear nights, NASA Black Marble · the Moon's phases: U.S. Naval Observatory; NASA");
  }
  {
    const { t0, t1 } = inShort("find.7", { em: ["often", "near.", "long", "trip."], w: 840 });
    // the sky map over the islands again, drifting behind the words
    reliefOn(t0, Object.assign({}, NIGHT, WIDE, { night: 1, lightsK: 0.12, exag: 6, shiftX: 0.22, borders: 0.25, camLon: WIDE.camLon - 2.0 }));
    tl.set(RL.overlay, { a: "t-sky-2025", b: "t-sky-2025", box: D.sky.maps.box, k: 1, wipe: 0, dark: 0.6, rep: 0 }, t0 - 0.05);
    tl.to(RL, { camLon: WIDE.camLon + 0.8, camAlt: WIDE.camAlt - 1.0, duration: t1 - t0 + 0.4, ease: "sine.inOut" }, t0);
    tl.set(RL.overlay, { k: 0 }, t1 + 0.3);
    reliefOff(t1 + 0.05);
    svgEl("rect", { x: 0, y: 0, width: 1160, height: 1080, fill: "url(#g-panel)" }, layer0(t0, t1, "cut"));
  }
