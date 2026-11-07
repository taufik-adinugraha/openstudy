  // ═════════════ 1 · the question ═════════════
  const NIGHTSUN = (lon) => lon + 160;                                   // the sun on the far side, a little to the east: night over that
                                                                         // longitude, the air at the eastern edge catching its light (a thin rim)
  {
    // the real Earth at night turning to Indonesia, its lights like embers; the questions people ask, typed into a search box
    const tGo = at("hook.5", -0.3), t1 = at("hook.6", -0.3);
    spaceOn(0.0, { shiftX: 0.24, fov: 30, sunLat: 4, clouds: 0.38, lookLon: 118, lookLat: -2, camLat: 4, camDist: 4.4 });
    tl.fromTo(SP, { camLon: 150, camLat: 6, camDist: 4.4, sunLon: NIGHTSUN(150), cloudShift: 0 }, { camLon: 118, camLat: -2, camDist: 3.2, sunLon: NIGHTSUN(118), cloudShift: 0.01, duration: tGo, ease: "sine.inOut", immediateRender: false }, 0);
    tl.to(SP, { camLon: 112, camDist: 2.9, cloudShift: 0.016, duration: t1 - tGo, ease: "sine.inOut" }, tGo);
    spaceOff(t1 + 0.2);
    T(layer0(0, tGo, "cut"), LX, 870, ASOF + " · Earth at night: NASA Blue Marble and Black Marble", "credit-svg");     // (above the subtitles)
    const mQ = scene(0, tGo + 0.1);
    searchAsk(mQ, ["hook.1", "hook.2", "hook.3", "hook.4"], { x: LX, y: 170, w: 1180, size: 38, label: "What people ask", out: tGo });
    gloss(mQ, "Milky Way", "Bima Sakti, in Indonesian", 1380, 640, word("hook.3", "Milky", 0.2), tGo - 0.3, { w: 420 });
    // the premise, over the turning globe
    const m = scene(tGo, t1);
    kinetic(m, "hook.5", { x: LX, y: 230, w: 800, size: 62, em: ["light", "space"], out: t1 - 0.05 });
    src(tGo, t1, "Earth at night: NASA Black Marble · NASA Blue Marble");
  }
  {
    // teaser 1, electricity: a hundred people, each 1% of Indonesians; the 17 who live where the satellite sees no light, bright
    const t0 = at("hook.6", -0.3), t1 = at("hook.7", -0.3), g = layer(t0, t1), m = scene(t0, t1);
    kinetic(m, "hook.6", { x: LX, y: 210, w: 780, size: 52, cls: "tease-k", em: ["17", "percent", "no", "light", "Not", "always."], out: t1 - 0.05 });
    const n = pc(F("dark_share")), H = hundred(g, 1150, 196, { kind: "dot", step: 54, acc: OPEN.dark, t0: t0 + 0.2, st: 0.006 });
    H.light(H.first(n), word("hook.6", "sees", -0.2), 0.05);
    key1(g, 1150, 760, "Each dot: 1% of Indonesians", t0 + 0.6);
    key1(g, 1150, 798, n + " where the satellite sees no light", word("hook.6", "sees", 0.6), null, "blue");
    const q = T(g, 1775, 360, "?", "qmark-s", "middle"); on(q, word("hook.6", "Not", -0.1), null, { in: 0.35 });
    src(t0, t1, "People where no light is seen: the study's count, from NASA Black Marble and BPS");
  }
  {
    // teaser 2, money: Java at night, the yearly picture of 2018 turning into 2025's; money, with a question mark
    const t0 = at("hook.7", -0.3), t1 = at("hook.8", -0.3), tB = word("hook.7", "brighter", -0.2), tM = word("hook.7", "money", -0.2);
    reliefOn(t0, Object.assign({}, NIGHT, { lightsMix: 0, lightsK: 0.45, exag: 6, camLon: 108.2, camLat: -12.6, camAlt: 5.6, tgtLon: 110.6, tgtLat: -6.9, tgtAlt: 0, fov: 36, shiftX: 0.2, shiftY: 0.04, borders: 0.15 }));
    tl.to(RL, { lightsMix: 1, duration: 2.4, ease: "power1.inOut" }, tB);
    tl.to(RL, { camLon: 109.4, camAlt: 5.0, duration: t1 - t0, ease: "sine.inOut" }, t0);
    reliefOff(t1 + 0.2);
    const m = scene(t0, t1), g = layer(t0, t1);
    kinetic(m, "hook.7", { x: LX, y: 230, w: 720, size: 56, cls: "tease-k", em: ["brighter", "money"], out: t1 - 0.05 });
    const yA = box(m, "datebox", "<small>Java at night, the yearly picture</small>" + BM0, 1290, 130), yB = box(m, "datebox", "<small>Java at night, the yearly picture</small>" + BM1, 1290, 130);
    gsap.set([yA, yB], { autoAlpha: 0 }); tl.set(yA, { autoAlpha: 1 }, t0 + 0.4); tl.set(yA, { autoAlpha: 0 }, tB + 1.2); tl.set(yB, { autoAlpha: 1 }, tB + 1.2);
    const c = svgEl("g", { transform: "translate(1560 330)" }, g);
    svgEl("circle", { cx: 0, cy: 0, r: 58, class: "coin-big" }, c); T(c, 0, 18, "Rp", "coin-t", "middle");
    T(c, 98, 34, "?", "qmark-s", "middle");
    pop(c, tM, { from: 0.4 });
    src(t0, t1, "NASA Black Marble, yearly pictures " + BM0 + " and " + BM1 + " · relief: ETOPO 2022");
  }
  {
    // teaser 3, the Milky Way: the sky over Mount Rinjani, and the same sky under the glow of distant towns
    const t0 = at("hook.8", -0.3), t1 = at("hook.9", -0.3), tF = word("hook.8", "fading", -0.3), LV = D.sky.levels;
    const m = scene(t0, t1, "push");
    kinetic(m, "hook.8", { x: LX, y: 190, w: 760, size: 50, cls: "tease-k", em: ["Milky", "Way", "long", "trip,"], out: t1 - 0.05 });
    const fr = box(m, "photo skyphoto", "", 960, 160, 850); fr.style.height = "564px";
    on(fr, t0 + 0.2, null, { in: 0.6 });
    [LV[0], LV[4]].forEach((lv, i) => { const im = el("img", "", fr); im.src = lv.src; if (i) { gsap.set(im, { opacity: 0 }); tl.to(im, { opacity: 1, duration: 3.2, ease: "power1.inOut" }, tF); } });
    tl.fromTo(fr.querySelectorAll("img"), { scale: 1.02 }, { scale: 1.1, duration: t1 - t0, ease: "none" }, t0);
    tag(m, "", "<em>The sky over Mount Rinjani, Lombok</em>", 960, 740, t0 + 0.4, null, { w: 850 });
    src(t0, t1, D.sky.credit);
  }
  {
    // teaser 4, Nyepi: Bali at night between its neighbours, as on any night; what it does on Nyepi is held back
    const t0 = at("hook.9", -0.3), t1 = at("hook.10", -0.3), NY = D.nyepi;
    reliefOn(t0, Object.assign({}, NIGHT, { night: 0.9, lightsK: 0, exag: 6, camLon: 114.6, camLat: -11.0, camAlt: 2.0, tgtLon: 115.3, tgtLat: -8.4, tgtAlt: 0, fov: 34, shiftX: 0.24, shiftY: 0.04, borders: 0.12 }));
    tl.set(RL.overlay, { a: "t-nyepi-before", b: "t-nyepi-before", box: NY.box, k: 1, wipe: 0, dark: 0, rep: 1 }, t0 - 0.05);
    tl.to(RL, { camLon: 114.7, camLat: -10.9, camAlt: 1.9, duration: t1 - t0, ease: "sine.inOut" }, t0);
    tl.set(RL.overlay, { k: 0 }, t1 + 0.25);
    reliefOff(t1 + 0.2);
    const m = scene(t0, t1);
    kinetic(m, "hook.9", { x: LX, y: 230, w: 700, size: 54, cls: "tease-k", em: ["Nyepi,", "silence,", "something"], out: t1 - 0.05 });
    place("<small>Bali</small>an ordinary night", 115.15, -8.4, word("hook.9", "Bali's", 0), t1, { w: 260 });
    gloss(m, "Nyepi", "Bali's Hindu day of silence", LX, 640, word("hook.9", "day", 0.2), null, { w: 640 });
    cloudKey(m, t0 + 0.8, t1 - 0.05);
    src(t0, t1, "Bali at night: NASA Black Marble, daily, " + NY.year + " · relief: ETOPO 2022");
  }
  {
    // the promise: each question will get a plain answer, and the reason
    const t0 = at("hook.10", -0.3), t1 = END("hook") + 0.1;
    spaceOn(t0, { camLon: 124, camLat: -1, camDist: 3.1, lookLon: 118, lookLat: -2, sunLon: NIGHTSUN(118), shiftX: 0.26, clouds: 0.38 });
    tl.to(SP, { camLon: 116, cloudShift: 0.006, duration: t1 - t0, ease: "sine.inOut" }, t0);
    spaceOff(t1 + 0.4);
    const m = scene(t0, null, "cut"), Q = ["Does everyone in Indonesia have electricity?", "Is Indonesia getting brighter because people are getting richer?", "Where can I still see the Milky Way?", "What does Bali look like from space on Nyepi?"];
    // the questions come back in the opening's search box, each lit in turn as the voice promises an answer for each
    svgEl("rect", { x: 0, y: 0, width: 1240, height: 1080, fill: "url(#g-panel)" }, layer0(t0, t1 + 0.3, "cut"));
    const k = 34 / 42, b = box(m, "sask", "", LX, 220, 940), tE = word("hook.10", "each", -0.2); b.style.setProperty("--k", k.toFixed(4));
    el("div", "sask-lab", b, "<i></i><span>What people ask</span>");
    const bar = el("div", "sask-bar", b, LENS("#9fdbe8")), caret = el("i", "sask-caret", el("div", "sask-q", bar)); blink(caret, t0, t1);
    const pnl = el("div", "sask-panel", b), hl = el("div", "sask-hl", pnl), RH = 102 * k, PAD = 15 * k;
    gsap.set(pnl, { height: 3 * k + 2 * PAD + Q.length * RH });
    tl.fromTo(pnl, { autoAlpha: 0, y: -10 * k }, { autoAlpha: 1, y: 0, duration: 0.35, ease: "power2.out" }, t0 + 0.25);
    Q.forEach((q, i) => { const r = el("div", "sask-row", pnl, LENS("#7d93a8") + "<span></span>"); r.lastChild.textContent = curly(q); r.style.top = (PAD + i * RH).toFixed(2) + "px";
      tl.fromTo(r, { autoAlpha: 0, y: -14 * k }, { autoAlpha: 1, y: 0, duration: 0.4, ease: "power2.out" }, at("hook.10") + i * 0.3); });
    tl.fromTo(b, { autoAlpha: 0, y: 18 }, { autoAlpha: 1, y: 0, duration: 0.5, ease: "power3.out" }, t0 + 0.1);
    tl.fromTo(hl, { autoAlpha: 0 }, { autoAlpha: 1, duration: 0.25 }, tE);
    [1, 2, 3].forEach((i) => tl.to(hl, { y: i * RH, duration: 0.3, ease: "power2.inOut" }, tE + i * 0.45));
    tl.to(b, { autoAlpha: 0, y: -24, duration: 0.45, ease: "power2.in" }, t1 - 0.1);
  }

  // ═════════════ 2 · seen from space ═════════════
  // a hundred sparks of light on a grid of the land (pieces STP wide from X0, Y0): nJ of them on Java's first jl pieces, the rest
  // one each on other pieces; [x, y, on Java], in the order they fall
  const sparkDrops = (X0, Y0, STP, jl, nJ) => {
    const jw = Math.floor(jl), jf = jl - jw, slots = [], rnJ = V.rng(77);
    for (let p = 0; p <= jw; p++) for (let k = 0; k < 9; k++) { const fx = (k % 3) + 0.5, fy = Math.floor(k / 3) + 0.5, sw = (p < jw ? 1 : jf) * (STP - 6);
      const x = X0 + p * STP + 3 + (fx / 3) * sw, y = Y0 + 3 + (fy / 3) * (STP - 6); if (p === jw && fx / 3 > 1) continue; slots.push([x, y]); }
    const others = []; for (let i = jw + 1; i < 100; i++) others.push(i);
    for (let i = others.length - 1; i > 0; i--) { const j = Math.floor(rnJ() * (i + 1)); [others[i], others[j]] = [others[j], others[i]]; }
    const drops = [];
    for (let i = 0; i < nJ; i++) drops.push([slots[i][0], slots[i][1], 1]);
    for (let i = 0; i < 100 - nJ; i++) { const p = others[i]; drops.push([X0 + (p % 10) * STP + STP / 2, Y0 + Math.floor(p / 10) * STP + STP / 2, 0]); }
    for (let i = drops.length - 1; i > 0; i--) { const j = Math.floor(rnJ() * (i + 1)); [drops[i], drops[j]] = [drops[j], drops[i]]; }
    return drops;
  };
  {
    // a satellite passes over Indonesia at half past one at night, its strip of view sweeping the islands: the camera rides beside
    // it (lit softly, as by the moon), then rises until the strip it has read lies across Java
    const tP0 = at("seen.1", -1.8), tP1 = at("seen.2", -0.3), dP = tP1 - tP0, tOn = tP0 + 1.6;
    const TRK = { lon0: 111.5, lat0: -4.4, heading: 192, alt: 828 };
    tl.set(ST, Object.assign({ size: 0.0056, swathKm: 3000, veil: 0, paint: 0, from: -90, frame: 0, moon: 1 }, TRK), tP0 - 0.02);
    tl.set(ST, { on: 1 }, tP0);
    tl.fromTo(ST, { along: -9 }, { along: 8, duration: dP + 0.6, ease: "none", immediateRender: false }, tP0);
    tl.fromTo(ST, { beam: 0 }, { beam: 1, duration: 0.5, ease: "power1.out", immediateRender: false }, tOn);
    spaceOn(tP0, { camLon: 112, camLat: -14, camDist: 2.2, lookLon: 112, lookLat: -4, sunLon: NIGHTSUN(112), shiftX: 0.3, fov: 34, clouds: 0.3, cDist: 0.07, cAz: -140, cEl: 26, lF: 0, lU: 0.002, lS: 0.004 });
    // its trail: points of light left along the track as it passes, fading behind it (each placed where the satellite is when
    // it shows: along runs from -9 to 8 degrees, evenly, over the pass)
    { const RAD = Math.PI / 180, la0 = TRK.lat0 * RAD, lo0 = TRK.lon0 * RAD, hd = TRK.heading * RAD, dur = dP + 0.6;
      for (let a = -8.6; a <= 7.9; a += 0.16) {
        const d = a * RAD, la = Math.asin(Math.sin(la0) * Math.cos(d) + Math.cos(la0) * Math.sin(d) * Math.cos(hd));
        const lo = lo0 + Math.atan2(Math.sin(hd) * Math.sin(d) * Math.cos(la0), Math.cos(d) - Math.sin(la0) * Math.sin(la));
        const tp = tP0 + ((a + 9) / 17) * dur;
        // a point needs room to fade in (0.35 s) before its fade-out starts (0.4 s before tP1): one placed later than that
        // fades in after its fade-out has already run, and stays on screen for the rest of the video
        if (tp < tOn || tp > tP1 - 0.85) continue;
        label3d("space", "", { lon: lo / RAD, lat: la / RAD, alt: TRK.alt, dx: -5, dy: -5 }, tp + 0.05, Math.min(tP1, tp + 1.6), { cls: "sat-label trail", w: 10 });
      } }
    tl.fromTo(SP, { chase: 0 }, { chase: 1, duration: 2.6, ease: "power2.inOut", immediateRender: false }, tP0);
    tl.to(SP, { fov: 40, clouds: 0.22, duration: 2.6, ease: "power2.inOut" }, tP0);
    tl.to(SP, { cAz: -112, cEl: 22, duration: dP * 0.6, ease: "sine.inOut" }, tP0 + 1.0);
    tl.set(SP, { camLon: 110.5, camLat: -15.5, camDist: 1.5, lookLon: 112, lookLat: -3.5, lookR: 0.9 }, tP0 + 2.7);
    tl.to(SP, { chase: 0, fov: 38, shiftX: 0.3, duration: dP * 0.38, ease: "sine.inOut" }, tP0 + dP * 0.62);
    tl.to(ST, { beam: 0.6, duration: dP * 0.38, ease: "sine.inOut" }, tP0 + dP * 0.62);
    spaceOff(tP1 + 0.1);
    tl.set(ST, { on: 0, beam: 0 }, tP1 + 0.3);
    const m = scene(at("seen.1", -0.2), tP1);
    askK(m, "seen.1", [0, 7], [7, 9], { y: 150, w: 900, size: 64, asize: 70, qem: ["see"], cls: "cy" });
    const clk = box(m, "clock-k", "<small>They pass at about</small>" + F("pass_time") + "<span>at night</span>", LX, 380, 560);
    on(clk, word("seen.1", "half", -0.3), null, { x: -24, in: 0.45 });
    src(tP0, tP1, "Earth at night: NASA Blue Marble and Black Marble · the satellite: Suomi NPP and NOAA-20 carry the night-light instrument (VIIRS)");
  }
  {
    // the night's pictures cleaned of moonlight and cloud: the moon and the cloud drift off, and the lights come up, west to east
    const t0 = at("seen.2", -0.3), t1 = word("seen.3", "It", -0.2), tC = word("seen.2", "cleans", -0.1), tM = word("seen.2", "maps", -0.6);
    reliefOn(t0, Object.assign({}, NIGHT, WIDE, { sweepLon: 94, lightsK: 1 }));
    tl.to(RL, { sweepLon: 142, duration: 3.0, ease: "power1.inOut" }, tM);
    const g = layer(t0, tM + 1.2, "cut");
    const moon = svgEl("circle", { cx: 1560, cy: 230, r: 64, fill: "url(#g-moon)", class: "moon2d" }, g);
    const glowM = svgEl("circle", { cx: 1560, cy: 230, r: 220, class: "moonglow" }, g);
    const clouds = [[520, 360, 320, 90], [880, 470, 380, 110], [1240, 380, 300, 80], [1460, 520, 360, 100], [700, 560, 300, 70]].map(([x, y, rx, ry]) => svgEl("ellipse", { cx: x, cy: y, rx, ry, class: "cloud2d" }, g));
    tl.fromTo([moon, glowM], { opacity: 0.95 }, { opacity: 0, duration: 1.2, ease: "power1.in" }, tC + 0.4);
    clouds.forEach((c, i) => tl.fromTo(c, { opacity: 0.55, x: 0 }, { opacity: 0, x: 140 + i * 30, duration: 1.6, ease: "power1.in" }, tC + 0.7 + i * 0.12));
    const m = scene(t0, word("seen.3", "Java", -0.2));
    tag(m, "", "Moonlight and cloud, taken out", LX, 140, tC, null, { w: 640 });
    tag(m, "Black Marble", "NASA's maps of the lights at night", LX, 250, word("seen.2", "Black", -0.2), null, { w: 640, cls: "amber" });
    src(t0, word("seen.3", "Java", -0.2), "NASA Black Marble (Román et al. 2018), " + BM1 + " · relief: ETOPO 2022");
    // Java glows end to end
    const tJ = word("seen.3", "Java", -0.4);
    tl.to(RL, { camLon: 110.2, camLat: -14.5, camAlt: 6.0, tgtLon: 110.2, tgtLat: -6.9, tgtAlt: 0.2, shiftX: 0.18, shiftY: 0.08, duration: 2.4, ease: "sine.inOut" }, tJ);
    tl.set(RL, { hot: JAVA }, tJ);
    tl.to(RL, { hotK: 0.12, borders: 0.5, duration: 0.8 }, word("seen.3", "glows", -0.2));
    reliefOff(t1 + 0.3);
    place("Java", 110.0, -7.35, word("seen.3", "glows", -0.1), t1, { w: 320, cls: "bigname" });
    src(tJ, t1, "NASA Black Marble (Román et al. 2018), " + BM1 + " · relief: ETOPO 2022");
  }
  {
    // the sum, built in steps: the land cut into a hundred equal pieces, Java about 7 of them (the outlines' own areas); then a
    // hundred sparks of light fall where the light is: about 60 on Java's pieces, the rest on the other 93
    const t0 = word("seen.3", "It", -0.2), t1 = at("seen.5", -0.3), tS = word("seen.4", "about", -0.1), tE = word("seen.4", "That", -0.2), tR = word("seen.4", "nine", -0.4);
    const g = layer(t0, t1, "zoom"), m = scene(t0, t1, "zoom");
    const X0 = 1040, Y0 = 170, STP = 56, jl = F("java_land") * 100, jw = Math.floor(jl), jf = jl - jw, nJ = pc(F("java_light_land")), jr = Math.round(jl);
    tag(m, "", "Indonesia's land, cut into 100 equal pieces", X0, 108, t0 + 0.1, null, { w: 640, cls: "small-tag" });
    for (let i = 0; i < 100; i++) {
      const x = X0 + (i % 10) * STP, y = Y0 + Math.floor(i / 10) * STP, c = svgEl("rect", { x: x + 3, y: y + 3, width: STP - 6, height: STP - 6, rx: 6, class: "piece" }, g);
      tl.fromTo(c, { autoAlpha: 0, scale: 0.5, transformOrigin: "50% 50%" }, { autoAlpha: 1, scale: 1, duration: 0.25 }, t0 + 0.2 + i * 0.006);
    }
    // Java's pieces: the first seven and half of the eighth
    for (let i = 0; i <= jw; i++) {
      const part = i < jw ? 1 : jf; if (part <= 0) continue;
      const x = X0 + i * STP, cid = "jv" + i;
      svgEl("rect", { x: x + 3, y: Y0 + 3, width: (STP - 6) * part, height: STP - 6 }, svgEl("clipPath", { id: cid }, DEFS));
      const r = svgEl("rect", { x: x + 3, y: Y0 + 3, width: STP - 6, height: STP - 6, rx: 6, class: "piece java", "clip-path": "url(#" + cid + ")" }, g);
      on(r, word("seen.3", "7", -0.2) + i * 0.08, null, { in: 0.3 });
    }
    hero(m, LX, 150, "about " + jr + "%", { pre: "Java", sub: "of Indonesia's land: about " + jr + " of the 100 pieces", size: 120, color: "steel", w: 820 }, word("seen.3", "7", -0.3), tS - 0.2);
    // the sparks: where the light is, a hundred of them, 61 on Java's pieces
    const drops = sparkDrops(X0, Y0, STP, jl, nJ);
    tag(m, "Where the light is", "a hundred sparks of it fall on the land", LX, 150, tS - 0.1, null, { w: 760 });
    const cJ = T(g, LX, 380, "0", "big-c hot"), cO = T(g, LX + 330, 380, "0", "big-c soft");
    on(cJ, tS, null, { in: 0.3 }); on(cO, tS, null, { in: 0.3 });
    say(g, LX, 436, "fall on Java's pieces", "small-c", "start", tS + 0.1);
    say(g, LX + 330, 436, "on all the other pieces", "small-c", "start", tS + 0.1);
    let nj = 0, no = 0; const dT = (tE - 0.3 - tS) / 100;
    drops.forEach(([x, y, j], i) => { const t = tS + 0.2 + i * dT, c = svgEl("circle", { cx: x.toFixed(1), cy: y.toFixed(1), r: j ? 6 : 7, class: "sparkdot" + (j ? "" : " far") }, g);
      tl.fromTo(c, { autoAlpha: 0, y: -(y - 60) }, { autoAlpha: 1, y: 0, duration: 0.34, ease: "power2.in" }, t);
      if (j) { nj++; tl.set(cJ, { textContent: String(nj) }, t + 0.34); } else { no++; tl.set(cO, { textContent: String(no) }, t + 0.34); } });
    // the division, shown
    const eq = box(m, "eqn", "<b>" + nJ + "%</b> of the light <i>÷</i> <b>" + jr + "%</b> of the land <i>≈</i> <em>" + Math.round(F("java_times_land")) + " times</em>", LX, 500, 860);
    on(eq, tE, null, { y: 12 });
    means(m, "Java sends up about " + Math.round(F("java_times_land")) + " times the light its share of the land would suggest", LX, 590, tR, null, { w: 800 });
    src(t0, t1, "The study's own count, NASA Black Marble, " + BM1 + ": land from the regency outlines (equal-area); light, each regency's mean radiance times its land");
  }
  {
    const { t0, t1 } = inShort("seen.5", { em: ["every", "night,", "Java."], w: 860 });
    shortWorld(t0, t1);
  }
