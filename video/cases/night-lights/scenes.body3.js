  // ═════════════ 5 · light not from homes ═════════════
  {
    // gas flares on an oil and gas field at night, the flat ground running to the horizon under the sky: the nearest catches and roars,
    // two more burn further off; of every hundred units of light seen over Indonesia, five are flames like these
    const t0 = at("nopeople.1", -0.3), t1 = at("nopeople.3", -0.3), tF = word("nopeople.2", "flares,", -0.3), tN = word("nopeople.2", "5", -0.4);
    const SKY = addU({ kind: "skydome", r: 90, ratio: 0.9, mw: 0.5, keep: 1, t: 0, on: 1, size: 2.2, band: [0.75, -0.55, 0.1] }, t0, t1);
    const FL = addU({ kind: "model", name: "flare", x: 0, y: 0, z: 0, rot: -20, scale: 1, on: 1, fire: 0, t: 0 }, t0, t1);
    const FAR = [[-3.5, -24, 1.0, 1.1], [7.5, -15, 0.9, 2.3]].map(([x, z, sc, s2]) => addU({ kind: "model", name: "flare", x, y: 0, z, rot: 30, scale: sc, on: 1, fire: 0, t: s2 }, t0, t1));
    tick([SKY, FL, ...FAR], t0, t1);
    tl.to(FL, { fire: 1, duration: 1.2, ease: "power2.out" }, word("nopeople.1", "No.", -0.3));
    tl.to(FAR, { fire: 1, duration: 1.2, ease: "power2.out", stagger: 0.5 }, word("nopeople.1", "No.", 0.6));
    shot(t0, t1, { tx: 0, ty: 9.6, tz: 0, dist: 13, az: -28, el: 2, shiftX: 0.2, shiftY: 0.08, night: 1 });
    tl.to(U, { ty: 5.2, tz: -8, dist: 30, el: 5, az: -12, duration: at("nopeople.2", 1.5) - t0, ease: "power2.inOut" }, t0);
    tl.to(U, { az: 2, duration: t1 - at("nopeople.2", 1.5) - 0.6, ease: "sine.inOut" }, at("nopeople.2", 1.5));
    const m = scene(t0, at("nopeople.2", -0.3));
    ask(m, "Is all that light from homes?", "No.", LX, 150, t0 + 0.15, word("nopeople.1", "No.", -0.2), null, { cls: "hot", w: 700 });
    const m2 = scene(at("nopeople.2", -0.3), t1), g2 = layer(at("nopeople.2", -0.3), t1), nF = pc(F("flare_share"));
    gloss(m2, "Gas flares", "burning off unwanted gas at oil and gas fields", LX, 120, tF, null, { w: 640 });
    const H = hundred(g2, LX, 330, { kind: "light", kindOf: (i) => (i < nF ? "flame" : "light"), step: 38, acc: OPEN.nopeople, t0: tN - 1.0, st: 0.004 });
    H.light(H.first(nF), tN, 0.12);
    say(g2, LX + 410, 360, "about " + nF + "%", "big-c hot", "start", tN + 0.2);
    say(g2, LX + 410, 414, "of the light seen", "small-c", "start", tN + 0.3);
    say(g2, LX + 410, 446, "over Indonesia:", "small-c", "start", tN + 0.3);
    say(g2, LX + 410, 478, "flames, not lamps", "small-c hot", "start", word("nopeople.2", "flames,", -0.2));
    say(g2, LX, 740, "Each: 1% of the light seen at night; bright: flames", "u-key", "start", tN);
    src(at("nopeople.2", -0.3), t1, "Gas flares' share of the light: the study's count, NASA Black Marble " + BM1 + ", flare sites from Elvidge & Zhizhin (2021) · illustration");
  }
  {
    // Weda Bay at night, the yearly picture of 2018 and then 2025's: the nickel park's lights come up on Central Halmahera
    const t0 = at("nopeople.3", -0.3), t1 = at("nopeople.4", -0.3), WB = D.weda, tW = word("nopeople.3", "faster", -0.3);
    reliefOn(t0, Object.assign({}, NIGHT, { night: 0.8, lightsK: 0.55, lightsMix: 0, exag: 10, camLon: WB.lon - 0.05, camLat: WB.lat - 1.9, camAlt: 1.8, tgtLon: WB.lon + 0.05, tgtLat: WB.lat + 0.05, tgtAlt: 0, fov: 34, shiftX: 0.16, shiftY: 0.04, borders: 0.3 }));
    tl.set(RL.overlay, { a: "t-bm-wb-2018", b: "t-bm-wb-2025", box: WB.box, k: 0, wipe: 0, dark: 0, rep: 1 }, t0 - 0.05);
    tl.to(RL.overlay, { k: 1, duration: 0.6 }, t0 + 0.4);
    tl.to(RL.overlay, { wipe: 1, duration: 2.0, ease: "power1.inOut" }, tW);
    tl.to(RL, { camLat: WB.lat - 1.6, camAlt: 1.55, camLon: WB.lon + 0.1, duration: t1 - t0, ease: "sine.inOut" }, t0);
    tl.to(RL.overlay, { k: 0, duration: 0.4 }, t1 - 0.4);
    reliefOff(t1 + 0.1);
    locator(scene(t0, t1), WB.lon, WB.lat, "Halmahera, North Maluku", t0 + 0.5, t1);
    const m = scene(t0, t1);
    const y18 = box(m, "datebox", "<small>Night lights over Weda Bay</small>" + D.pics.weda[0], LX, 120), y25 = box(m, "datebox", "<small>Night lights over Weda Bay</small>" + D.pics.weda[1], LX, 120);
    gsap.set([y18, y25], { autoAlpha: 0 }); tl.set(y18, { autoAlpha: 1 }, t0 + 0.3); tl.set(y18, { autoAlpha: 0 }, tW + 1.0); tl.set(y25, { autoAlpha: 1 }, tW + 1.0);
    hero(m, LX, 260, "about " + Math.round(F("halteng_times")) + " times", { pre: "Central Halmahera", sub: "as bright in " + F("halteng_y1") + " as in " + F("halteng_y0") + ": no regency's light grew faster", size: 100, color: "hot", w: 700 }, word("nopeople.3", "Central", -0.3), null);
    place("<small>Weda Bay nickel industrial park</small>", WB.lon, WB.lat, word("nopeople.3", "Weda", -0.2), t1, { w: 360 });
    src(t0, t1, "NASA Black Marble, yearly pictures " + D.pics.weda[0] + " and " + D.pics.weda[1] + " · the study's yearly light · Weda Bay park: IWIP · relief: ETOPO 2022");
  }
  {
    // boats that fish with lamps: one boat, somewhere else each night; on dark-moon nights the Java Sea holds more than a thousand
    const t0 = at("nopeople.4", -0.3), t1 = at("nopeople.5", -0.3), tC = word("nopeople.4", "dark-moon", -0.3);
    const SEA = addU({ kind: "model", name: "water", x: 0, z: 0, w: 140, d: 100, t: 0, on: 1, lampK: 1, lx: 0, ly: 0.6, lz: 0, moon: 0 }, t0, t1);
    const BOAT = addU({ kind: "model", name: "lampboat", x: 0, y: 0, z: 0, rot: 20, scale: 0.6, on: 1, glow: 1, t: 0 }, t0, tC);
    tick([SEA, BOAT], t0, t1);
    const spots = [[0, 0], [-5, 3], [5, -2], [-3, -5], [6, 3]], tN0 = t0 + 0.4, dN = (tC - tN0) / spots.length;
    spots.forEach(([x, z], i) => { const tn = tN0 + i * dN; tl.set(BOAT, { x, z }, tn); tl.set(SEA, { lx: x, lz: z }, tn); tl.fromTo(BOAT, { on: 0.2 }, { on: 1, duration: Math.min(0.15, dN * 0.4), immediateRender: false }, tn); });
    tl.set(SEA, { lampK: 0 }, tC);
    const FLEET = addU({ kind: "lights", n: F("boats_dark_moon"), w: 76, d: 44, x: 0, y: 0.06, z: -4, seed: 23, size: 1.5, color: 0xffd9a0, k: 0, t: 0, on: 1 }, tC, t1);
    tick([FLEET], tC, t1);
    tl.to(FLEET, { k: 1, duration: 2.2, ease: "power1.inOut" }, word("nopeople.4", "counted", -0.6));
    shot(t0, t1, { tx: 0, ty: 0.3, tz: 0, dist: 21, az: 0, el: 52, shiftX: 0.16, shiftY: 0.02, night: 1 });
    tl.to(U, { az: 6, duration: tC - t0, ease: "sine.inOut" }, t0);
    tl.to(U, { ty: 0, tz: -4, dist: 62, el: 42, az: 0, shiftY: -0.03, duration: 2.4, ease: "power2.inOut" }, tC);
    const m = scene(t0, tC), m2 = scene(tC, t1);
    tag(m, "One lamp-fishing boat", "somewhere else each night", LX, 150, t0 + 0.3, null, { w: 560, cls: "amber" });
    hero(m2, LX, 130, nf(F("boats_dark_moon")), { pre: "Dark-moon nights", sub: "lit fishing boats counted in the Java Sea (average, " + F("boats_text").match(/Over (\d{4})-(\d{4})/).slice(1).join(" to ") + ")", size: 110, color: "hot", w: 640, cls: "backed" }, word("nopeople.4", "thousand", -0.4), null);
    tag(m2, "", "<em>Each light here: one boat; their places are drawn, not mapped</em>", LX, 470, word("nopeople.4", "thousand", 0.4), null, { w: 600 });
    src(t0, t1, "Boats: Lumban-Gaol et al. (2019), from satellite data · illustration");
  }
  {
    const { t0, t1 } = inShort("nopeople.5", { em: ["not", "always", "gas", "flames."], w: 860 });
    const g = layer(t0, t1, "cut"), nF = pc(F("flare_share"));
    const H = hundred(g, 1240, 250, { kind: "light", kindOf: (i) => (i < nF ? "flame" : "light"), step: 44, acc: OPEN.nopeople, t0: t0 + 0.3, st: 0.003 });
    H.light(H.first(nF), t0 + 1.0, 0.1);
    say(g, 1240, 720, "about " + nF + "% of the light: flames", "small-c hot", "start", t0 + 1.2);
  }

  // ═════════════ 6 · the lost Milky Way ═════════════
  {
    // where did it go? Of every hundred Indonesians, about 32 can no longer see it from home
    const t0 = at("stars.1", -0.3), t1 = at("stars.2", -0.3), g = layer(t0, t1), m = scene(t0, t1), n = pc(F("mw_lost_last"));
    ask(m, "Where did the Milky Way go?", "Gone from the sky at home, for about " + n + "%", LX, 150, t0 + 0.15, word("stars.1", "For", -0.2), null, { cls: "violet small", w: 820 });
    const H = hundred(g, 1180, 200, { kind: "dot", step: 52, acc: OPEN.stars, t0: t0 + 0.3, st: 0.004 });
    H.light(H.first(n), word("stars.1", "32", -0.1), 0.03);
    say(g, 1180, 750, "Each dot: 1% of Indonesians", "u-key", "start", t0 + 0.6);
    say(g, 1180, 788, n + " no longer see the Milky Way from home", "u-key violet-t", "start", word("stars.1", "gone", -0.2));
    src(t0, t1, "The study's sky map, " + F("map_last") + ", from NASA Black Marble, calibrated on the world atlas of the night sky (Falchi et al. 2016)");
  }
  {
    // light that goes up does not vanish: the air sends it back down, and the sky glows over the town
    const t0 = at("stars.2", -0.3), t1 = at("stars.3", -0.3), tB = word("stars.2", "scatters", -0.2);
    const SKY = addU({ kind: "skydome", r: 90, ratio: 0, mw: 1, keep: 1, t: 0, on: 1, size: 2.4, band: [0.75, -0.55, 0.1] }, t0, t1);
    const TOWN = addU({ kind: "village", n: 30, cols: 6, gap: 2.4, x: 0, z: -2, seed: 17, lit: 1, kits: [], outK: 0, t: 0 }, t0, t1);
    const LAMPS = [[-4.2, 3.4], [0.4, 3.6], [5.0, 3.4]].map(([x, z]) => addU({ kind: "model", name: "streetlamp", x, y: 0, z, rot: 180, scale: 1, on: 1, shield: 0, warm: 0.25, lit: 1 }, t0, t1));
    const PH = LAMPS.map((L, i) => addU({ kind: "photons", n: 260, seed: 40 + i, src: [L.x, 4.1, L.z - 1.0], speed: 3.2, period: 4.2, cone: 0.6, size: 0.24, scatter: 0, t: 0, on: 0 }, t0, t1));
    tick([SKY, TOWN, ...PH], t0, t1);
    tl.to(PH, { on: 1, duration: 0.6, stagger: 0.15 }, word("stars.2", "shines", -0.2));
    tl.to(PH, { scatter: 0.75, duration: 1.4, ease: "power1.inOut" }, tB);
    tl.to(SKY, { ratio: 4.5, mw: 0.25, duration: 3.4, ease: "power1.inOut" }, tB + 0.6);
    shot(t0, t1, { tx: 0, ty: 4.5, tz: -2, dist: 24, az: 0, el: -6, fov: 34, shiftY: -0.14, night: 1 }, { ty: 5.3, el: -8, dist: 23 });
    const m = scene(t0, t1);
    gloss(m, "Skyglow", "the sky lit by light that the air sends back down", LX, 140, word("stars.2", "skyglow.", -0.4), null, { w: 620 });
    src(t0, t1, "Illustration");
  }
  {
    // the sky over Mount Rinjani with no artificial light; then the glow of distant towns added in the measured steps, against the
    // natural sky's own glow: at 8% the sky counts as polluted; at about four times, the Milky Way is gone
    const t0 = at("stars.3", -0.3), t1 = at("stars.6", -0.3), LV = D.sky.levels;
    const tS = [t0, word("stars.4", "8", -0.3), word("stars.5", "four", -0.4), word("stars.5", "four", 0.3), word("stars.5", "times", 0.4)];
    const m = scene(t0, t1, "zoom"), fr = box(m, "photo fullsky", "", 0, 0, 1920); fr.style.height = "1080px";
    tl.set(fr, { autoAlpha: 1 }, t0 - 0.01);
    const ims = LV.slice(0, 5).map((lv, i) => { const im = el("img", "", fr); im.src = lv.src; if (i) gsap.set(im, { opacity: 0 }); return im; });
    ims.forEach((im, i) => { if (i) tl.to(im, { opacity: 1, duration: i === 1 ? 1.2 : 0.6, ease: "power1.inOut" }, tS[i]); });
    tl.fromTo(ims, { scale: 1.0 }, { scale: 1.08, duration: t1 - t0, ease: "none" }, t0);
    const g = overlay(m);
    tag(m, "Lombok", "The night sky over Mount Rinjani, photographed in " + F("rinjani_photo_year"), LX, 120, word("stars.3", "Rinjani,", -0.2), word("stars.3", "Now", -0.2), { w: 600 });
    // the glow added, against the natural sky's own: one block is the natural sky; the bar is what towns add
    const MX = LX, MY = 700, U1 = 110, nat = svgEl("g", {}, g);
    on(nat, word("stars.3", "Now", -0.2), null, { in: 0.4 });
    block(nat, MX, MY, U1, 34, "cy", { depth: 6 }); T(nat, MX, MY - 16, "the natural sky's own glow", "sh-lab", "start");
    on(T(g, MX, MY + 76, "glow added by distant towns", "sh-lab amber-t", "start"), word("stars.3", "add", -0.1), null, { in: 0.4 });
    const bar = svgEl("rect", { x: MX, y: MY + 88, width: U1 * LV[4].ratio, height: 34, rx: 4, class: "glowbar" }, g);
    V.origin(bar, MX + " " + (MY + 105));
    tl.fromTo(bar, { scaleX: 0 }, { scaleX: LV[1].ratio / LV[4].ratio, duration: 1.2, ease: "power2.out" }, tS[1]);
    tl.to(bar, { scaleX: LV[2].ratio / LV[4].ratio, duration: 0.6 }, tS[2]);
    tl.to(bar, { scaleX: LV[3].ratio / LV[4].ratio, duration: 0.6 }, tS[3]);
    tl.to(bar, { scaleX: 1, duration: 0.9, ease: "power2.out" }, tS[4]);
    for (let k = 1; k <= 3; k++) { const x = MX + U1 * (k + 1), tk = svgEl("line", { x1: x, x2: x, y1: MY + 82, y2: MY + 128, class: "glowtick" }, g); on(tk, tS[2], null, { in: 0.3 }); }
    const LT = MX + U1 * LV[4].ratio + 46, lv1 = box(m, "lvl-tag", "<b>" + pc(F("level_polluted")) + "%</b> of the natural sky's glow: <em>counts as polluted</em>", LT, MY + 84, 700);
    on(lv1, tS[1] + 0.6, tS[2], { y: 8 });
    const lv4 = box(m, "lvl-tag", "<b>about " + Math.round(F("level_mw")) + " times</b> the natural sky: <em>the Milky Way is gone</em>", LT, MY + 84, 700);
    on(lv4, word("stars.5", "Milky", -0.3), null, { y: 8 });
    const pcr = box(m, "pcred photo-cred", D.sky.credit, 110, 836, 1700); pcr.style.textAlign = "right";   // (over the photo: the charts layer is under it)
  }
  {
    // the night sky's brightness over Indonesia: the study's map for 2014, made the same way as the world atlas, then 2025
    const t0 = at("stars.6", -0.3), t1 = at("stars.8", -0.3), tW = word("stars.7", "2025.", -0.4), MP = D.sky.maps;
    reliefOn(t0, Object.assign({}, NIGHT, WIDE, { night: 1, lightsK: 0.12, exag: 12, shiftX: 0.18, borders: 0.25 }));
    tl.set(RL.overlay, { a: "t-sky-2014", b: "t-sky-2025", box: MP.box, k: 0, wipe: 0, dark: 0.6, rep: 0 }, t0 - 0.05);
    tl.to(RL.overlay, { k: 1, duration: 1.0 }, word("stars.6", "atlas", -0.3));
    tl.to(RL.overlay, { wipe: 1, duration: 2.4, ease: "power1.inOut" }, tW);
    tl.to(RL, { camLon: 119.2, duration: t1 - t0, ease: "sine.inOut" }, t0);
    svgEl("rect", { x: 0, y: 60, width: 1000, height: 840, fill: "url(#g-panel)" }, layer(t0, t1));
    const m = scene(t0, t1), g = layer(t0, at("stars.7", -0.3)), nA = Math.round(F("atlas_polluted"));
    const y14 = box(m, "datebox", "<small>The study's model of the night sky</small>" + F("map_first"), 1180, 120), y25 = box(m, "datebox", "<small>The study's model of the night sky</small>" + F("map_last"), 1180, 120);
    gsap.set([y14, y25], { autoAlpha: 0 }); tl.set(y14, { autoAlpha: 1 }, word("stars.6", "atlas", 0)); tl.set(y14, { autoAlpha: 0 }, tW + 1.2); tl.set(y25, { autoAlpha: 1 }, tW + 1.2);
    on(skyKey(m, 1180, 520, 660), word("stars.6", "atlas", 0.4), null, { y: 10 });
    hero(m, LX, 110, nA + "%", { pre: "A world atlas, " + F("atlas_year"), sub: "of Indonesians under polluted skies", size: 100, color: "violet", w: 660 }, word("stars.6", "83", -0.4), at("stars.7", -0.3));
    const H = hundred(g, LX, 400, { kind: "dot", step: 36, acc: OPEN.stars, t0: word("stars.6", "83", -0.8), st: 0.004 });
    H.light(H.first(nA), word("stars.6", "83", -0.2), 0.01);
    say(g, LX, 784, "Each dot: 1% of Indonesians", "u-key", "start", word("stars.6", "83", 0));
    // the study's own maps, 2014 and 2025: who cannot see the Milky Way from home
    const t7 = at("stars.7", -0.3), g7 = layer(t7, t1), nF = pc(F("mw_lost_first")), nL = pc(F("mw_lost_last"));
    tag(m, "The study's maps", "who cannot see the Milky Way from home", LX, 120, t7 + 0.2, null, { w: 640, cls: "violet" });
    [[F("map_first"), nF, LX, word("stars.7", "20", -0.3, 3)], [F("map_last"), nL, LX + 400, word("stars.7", "32", -0.3)]].forEach(([yr, n, x, t]) => {
      const A = hundred(g7, x, 330, { kind: "dot", step: 34, acc: OPEN.stars, t0: t7 + 0.4, st: 0.003 });
      A.light(A.first(n), t, 0.02);
      say(g7, x, 312, String(yr), "lbl2 ink", "start", t7 + 0.4);
      say(g7, x, 714, n + "% cannot see it", "small-c violet-t", "start", t + 0.2);
    });
    say(g7, LX, 760, "Each dot: 1% of Indonesians", "u-key", "start", t7 + 0.6);
    src(t0, t1, "Skies: the study's model, calibrated on the world atlas of the night sky (Falchi et al. 2016), from NASA Black Marble " + F("map_first") + " and " + F("map_last"));
  }
  {
    // measured on the ground: Timau's sky nearly as dark as nature makes it, Bosscha's several times brighter; on the study's map,
    // two flat bars on one scale (the natural sky is one unit)
    const t0 = at("stars.8", -0.3), t1 = at("stars.9", -0.3), STS = D.sky.sites, HK = 0.5;
    const tT = word("stars.8", "Timau,", -0.3), tB = word("stars.8", "Bosscha", -0.3);
    tl.set(RL.overlay, { a: "t-sky-2025", b: "t-sky-2025", wipe: 0 }, t0);
    tl.to(RL.overlay, { k: 0.55, duration: 0.8 }, t0);
    tl.to(RL, { camLon: 115.8, camLat: -22.5, camAlt: 13, tgtLon: 115.8, tgtLat: -8.4, tgtAlt: 0.3, shiftX: 0.0, shiftY: 0.13, duration: 2.4, ease: "sine.inOut" }, t0);
    tl.to(RL, { camLon: 115.5, duration: t1 - t0 - 2.4, ease: "sine.inOut" }, t0 + 2.4);
    tl.to(RL.overlay, { k: 0, duration: 0.6 }, t1 - 0.6);
    reliefOff(t1 + 0.1);
    place("<small>Mount Timau, East Nusa Tenggara</small>", STS.Timau.lon, STS.Timau.lat, tT, t1, { w: 380, left: true, dy: -30 });
    place("<small>Bosscha Observatory, near Bandung</small>", STS.Bosscha.lon, STS.Bosscha.lat, tB, t1, { w: 340, dy: -30 });
    const m = scene(t0, t1), g = layer(t0, t1);
    tag(m, "Measured on the ground, and on the study's map", "which sky is darker", LX, 120, t0 + 0.4, null, { w: 640 });
    // the two skies on the study's map, as flat bars on one scale: the natural sky is one unit
    const BX = 1060, BW = 44, ys = [236, 360, 484], tM = word("stars.8", "more", -0.2);
    say(g, BX, 186, "How bright the night sky is, against the natural sky", "sh-lab", "start", tT);
    [["Mount Timau, on the study's map", F("timau_times"), tT + 0.3, "nearly as dark as nature makes it", "cy"],
     ["Bosscha Observatory, on the study's map", F("bosscha_times"), tB + 0.3, "about " + Math.round(F("bosscha_times")) + " times the natural sky", "amber"]].forEach(([nm, v, t, val, cls], i) => {
      say(g, BX, ys[i] - 12, nm, "lbl2 ink", "start", t - 0.3);
      hb(g, BX, ys[i], BW * v, 36, cls, t, 0.9, { depth: 6, plain: true });
      say(g, BX, ys[i] + 74, val, "sh-val " + (cls === "cy" ? "cy" : "amber"), "start", t + 0.6);
    });
    // the observatory's own meters (Herdiwijaya et al. 2020): a range, its darkest reading solid, its brightest the faint end
    const lo = F("bosscha_meter_lo"), hi = F("bosscha_meter_hi");
    say(g, BX, ys[2] - 12, "Bosscha, on the observatory's own meters", "lbl2 ink", "start", tM - 0.3);
    on(svgEl("rect", { x: BX, y: ys[2], width: BW * hi, height: 36, rx: 4, class: "meter-range" }, g), tM + 0.5, null, { in: 0.5 });
    hb(g, BX, ys[2], BW * lo, 36, "amber", tM, 0.9, { depth: 6, plain: true });
    say(g, BX, ys[2] + 74, "about " + Math.round(lo) + " to " + Math.round(hi) + " times", "sh-val amber", "start", tM + 0.6);
    const nx = BX + BW, nt = svgEl("line", { x1: nx, x2: nx, y1: 214, y2: 576, class: "glowtick nat" }, g); on(nt, tT + 0.8, null, { in: 0.4 });
    say(g, nx, 608, "the natural sky", "tick-s", "middle", tT + 0.8);
    src(t0, t1, "The study's sky map, " + F("map_last") + " · ground: Timau, Priyatikanto et al. (2023); Bosscha, Herdiwijaya et al. (2020) · relief: ETOPO 2022");
  }
  {
    // the sky losing its stars: Orion high; people's star counts show skies brightening by 9.6% a year; at that pace a child's sky at
    // 18 holds about 40% of the stars it held at birth
    const t0 = at("stars.9", -0.3), t1 = at("stars.11", -0.3), tA = word("stars.10", "child", -0.2), tE = word("stars.10", "born.", 0.2);
    const SKY = addU({ kind: "skydome", r: 90, ratio: 0.25, mw: 0.9, keep: 1, orion: [0, 33, 1], oBright: 1.35, lines: 0, belt: 0, t: 0, on: 1, size: 2.6, band: [0.95, 0.15, 0.27] }, t0, t1);
    tick([SKY], t0, t1);
    tl.to(SKY, { lines: 1, duration: 1.0 }, t0 + 0.8);
    tl.to(SKY, { keep: F("stars_left") / 100, ratio: 1.6, mw: 0.35, duration: tE - tA, ease: "power1.inOut" }, tA);
    shot(t0, t1, { tx: 0, ty: 30, tz: -50, dist: 57.5, az: 0, el: -29.6, fov: 40, shiftX: 0.2, night: 1 }, { az: 3 });
    const m = scene(t0, at("stars.10", -0.3));
    hero(m, LX, 140, "+" + F("stars_pct") + "%", { pre: "Skies brightening", sub: "a year, by star counts sent in by people, mostly in Europe and North America", size: 110, color: "hot", w: 680 }, word("stars.9", "9.6", -0.4), null);
    const t2 = at("stars.10", -0.3), m2 = scene(t2, t1), g2 = layer(t2, t1), nL = Math.round(F("stars_left"));
    const H = hundred(g2, LX, 300, { kind: "star", step: 42, acc: OPEN.stars, t0: t2 + 0.2, st: 0.003 });
    H.light(H.first(100), t2 + 0.3, 0.002);
    H.dim(H.range(nL, 100), tA + 0.4, 0.035);
    tag(m2, "At " + F("stars_age"), "a child there would see only about " + nL + "% of the stars they could see at birth", LX, 120, word("stars.10", "18,", -0.3), null, { w: 760 });
    say(g2, LX, 760, "Each star: 1% of the stars seen at birth", "u-key", "start", t2 + 0.4);
    src(t0, t1, "Star counts: Kyba et al. (2023), 2011 to 2022 · illustration");
  }
  {
    const { t0, t1 } = inShort("stars.11", { em: ["no", "longer", "growing."], w: 860 });
    const g = layer(t0, t1, "cut"), n = pc(F("mw_lost_last"));
    const H = hundred(g, 1240, 250, { kind: "dot", step: 44, acc: OPEN.stars, t0: t0 + 0.3, st: 0.003 });
    H.light(H.first(n), t0 + 0.8, 0.02);
    say(g, 1240, 720, n + "% can no longer see the Milky Way from home", "small-c violet-t", "start", t0 + 0.8);
  }
