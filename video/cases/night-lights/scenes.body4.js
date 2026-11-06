  // ═════════════ 7 · what the light does ═════════════
  // a sea turtle, seen from above: a domed shell with its plates, a head, four flippers
  const turtle = (g, x, y, s, lit) => {
    const o = svgEl("g", { transform: "translate(" + x + " " + y + ")", class: "turtle" + (lit ? " lit" : "") }, g), t = svgEl("g", { transform: "scale(" + s + ")" }, o);
    [[-17, -12, -38, -26], [17, -12, 38, -26], [-15, 14, -30, 26], [15, 14, 30, 26]].forEach(([x0, y0, x1, y1]) => svgEl("path", { d: "M" + x0 + " " + y0 + "Q" + (x1 * 0.9) + " " + (y0 - 2) + " " + x1 + " " + y1 + "Q" + (x0 * 1.1) + " " + (y1 * 0.6) + " " + x0 + " " + (y0 + 6) + "Z", class: "t-fl" }, t));
    svgEl("ellipse", { cx: 0, cy: -28, rx: 8, ry: 9, class: "t-hd" }, t);
    svgEl("ellipse", { cx: 0, cy: 0, rx: 20, ry: 25, class: "t-sh" }, t);
    svgEl("path", { d: "M0 -16L9 -6L6 8L0 14L-6 8L-9 -6Z M0 -16V-24 M9 -6L18 -10 M-9 -6L-18 -10 M6 8L15 14 M-6 8L-15 14", class: "t-pl" }, t);
    return o;
  };
  {
    // a beach at night under a glowing sky: hatchlings leave their nests for the sea, then turn toward the lamp behind the beach
    const t0 = at("harm.1", -0.6), t1 = at("harm.3", -0.3), tL = word("harm.2", "lights", -0.3), tH = at("harm.2", 0.2);
    const SKY = addU({ kind: "skydome", r: 90, ratio: 2.6, mw: 0.3, keep: 1, t: 0, on: 1, size: 2.2, band: [0.75, -0.55, 0.1] }, t0, t1);
    const SAND = addU({ kind: "model", name: "sand", x: 0, y: 0, z: 0, w: 44, d: 14, on: 1, t: 0 }, t0, t1);
    const SEA = addU({ kind: "model", name: "water", x: 0, z: 37, w: 120, d: 60, t: 0, on: 1, lampK: 0, moon: 0.6 }, t0, t1);
    const HOUSES = addU({ kind: "village", n: 5, cols: 5, gap: 3.4, x: 1, z: -9.5, seed: 29, lit: 1, kits: [], outK: 0, t: 0 }, t0, t1);
    addU({ kind: "model", name: "streetlamp", x: 2.2, y: 0, z: -6.2, rot: 0, scale: 1, on: 1, shield: 0, warm: 0.2, lit: 1 }, t0, t1);
    const HT = addU({ kind: "hatchlings", n: 27, nests: [[-5.2, 1.6], [-1.0, 2.2], [3.4, 1.2]], shore: 6.9, lx: 2.2, lz: -5.2, lure: 0, t: 0, on: 1, seed: 3, size: 4.2 }, t0, t1);
    tick([SKY, SAND, SEA, HOUSES], t0, t1);
    tl.fromTo(HT, { t: 0 }, { t: t1 - tH, duration: t1 - tH, ease: "none", immediateRender: false }, tH);
    tl.to(HT, { lure: 1, duration: 1.0, ease: "power1.inOut" }, tL);
    shot(t0, t1, { tx: -0.6, ty: 0.5, tz: 3.6, dist: 12, az: 24, el: 12, fov: 36, shiftX: 0.16, shiftY: 0.04, night: 1 }, { az: 16, dist: 11, el: 13 });
    const m = scene(t0, at("harm.2", -0.3));
    ask(m, "Does the light do harm?", "To wildlife, it can.", LX, 150, t0 + 0.3, word("harm.1", "To", -0.2), null, { cls: "good", w: 700 });
    tag(m, "For people", "a link, not proof", LX, 430, word("harm.1", "For", -0.2), null, { w: 600, cls: "amber big-tag" });
    // six of the world's seven species of sea turtle live in Indonesian waters
    const t2 = at("harm.2", -0.3), m2 = scene(t2, t1), g2 = layer(t2, t1);
    for (let i = 0; i < F("turtle_world"); i++) { const lit = i < F("turtle_species"), tt = turtle(g2, LX + 40 + i * 92, 210, 1.25, lit); pop(tt, word("harm.2", lit ? "Six" : "seven", -0.2) + (lit ? i * 0.1 : 0), { from: 0.3 }); }
    say(g2, LX, 312, F("turtle_species") + " of the world's " + F("turtle_world") + " sea turtle species", "lbl2 ink", "start", word("harm.2", "species", -0.2));
    say(g2, LX, 348, "live in Indonesian waters", "lbl2", "start", word("harm.2", "species", 0));
    tag(m2, "", "Turtles avoid nesting on lit beaches; hatchlings die when lights draw them away from the sea", LX, 420, word("harm.2", "Turtles", -0.2), null, { w: 640, cls: "small-tag" });
    src(t0, t1, "Turtles: Indonesia's marine affairs and fisheries ministry (KKP); the Convention on Migratory Species · illustration");
  }
  {
    // insects round a bare street lamp; about 33 of every hundred die before morning
    const t0 = at("harm.3", -0.3), t1 = at("harm.4", -0.3), n = F("insects_pct");
    const SKY = addU({ kind: "skydome", r: 90, ratio: 1.2, mw: 0.5, keep: 1, t: 0, on: 1, size: 2.2, band: [0.75, -0.55, 0.1] }, t0, t1);
    addU({ kind: "model", name: "streetlamp", x: 0, y: 0, z: 0, rot: 0, scale: 1, on: 1, shield: 0, warm: 0.1, lit: 1 }, t0, t1);
    const SW = addU({ kind: "swarm", n: 360, c: [0, 4.06, 1.0], t: 0, fallen: 0, on: 1, seed: 21 }, t0, t1);
    tick([SKY, SW], t0, t1);
    tl.to(SW, { fallen: n / 100, duration: 2.4, ease: "power1.in" }, word("harm.3", "die", -0.4));
    shot(t0, t1, { tx: 0, ty: 3.6, tz: 1.0, dist: 10, az: 24, el: 4, fov: 32, shiftX: 0.16, night: 1 }, { az: 10, ty: 3.0, dist: 11, el: 8 });
    const m = scene(t0, t1), g = layer(t0, t1);
    const H = hundred(g, LX, 320, { kind: "moth", step: 36, acc: OPEN.harm, t0: t0 + 0.3, st: 0.004 });
    H.light(H.first(n), word("harm.3", "die", -0.2), 0.03);
    hero(m, LX, 120, "about " + n + "%", { sub: "of the insects drawn to a lamp die before morning (a rough estimate)", size: 84, color: "hot", w: 680 }, word("harm.3", "33", -0.4), null);
    say(g, LX, 720, "Each moth: 1% of the insects at a lamp; bright: the ones that die", "u-key", "start", t0 + 0.6);
    src(t0, t1, "Insects: Owens et al. (2020) · illustration");
  }
  {
    // two meadows at night, one under a street lamp: 62% fewer visits from the moths and other night-flying pollinators
    const t0 = at("harm.4", -0.3), t1 = at("harm.5", -0.3), n = F("pollination_pct");
    const SKY = addU({ kind: "skydome", r: 90, ratio: 0.8, mw: 0.6, keep: 1, t: 0, on: 1, size: 2.2, band: [0.75, -0.55, 0.1] }, t0, t1);
    const LIT = addU({ kind: "meadow", n: 240, w: 6, d: 4.2, x: -4.2, z: 0, seed: 13, nm: 13, moths: 1 - n / 100, t: 0, on: 1 }, t0, t1);
    const DRK = addU({ kind: "meadow", n: 240, w: 6, d: 4.2, x: 4.2, z: 0, seed: 14, nm: 13, moths: 1, t: 0, on: 1 }, t0, t1);
    addU({ kind: "model", name: "streetlamp", x: -4.2, y: 0, z: -2.6, rot: 0, scale: 1, on: 1, shield: 0.6, warm: 0.1, lit: 1 }, t0, t1);
    tick([SKY, LIT, DRK], t0, t1);
    shot(t0, t1, { tx: 0, ty: 1.8, tz: 0, dist: 17, az: 0, el: 16, fov: 30, shiftX: 0.18, shiftY: 0.04, night: 1 }, { az: 5, dist: 16 });
    lab("under a street lamp", -4.2, 0, 2.2, at("harm.4", 1.6), t1, "node-c tag amber", { w: 260, dy: 14 });
    lab("dark", 4.2, 0, 2.2, at("harm.4", 1.8), t1, "node-c tag", { w: 120, dy: 14 });
    const m = scene(t0, t1), g = layer(t0, t1);
    const H = hundred(g, LX, 330, { kind: "moth", step: 36, acc: OPEN.harm, t0: t0 + 0.3, st: 0.004 });
    H.light(H.first(n), word("harm.4", "fewer", -0.4), 0.012);
    hero(m, LX, 120, n + "% fewer", { pre: "In Switzerland", sub: "visits from night-flying pollinators to meadows under street lamps", size: 84, color: "good", w: 700 }, word("harm.4", "62", -0.4), null);
    say(g, LX, 730, "Each moth: 1% of the visits to a dark meadow", "u-key", "start", t0 + 0.6);
    say(g, LX, 762, "bright: the visits lost under street lamps", "u-key", "start", word("harm.4", "fewer", 0));
    src(t0, t1, "Pollinators: Knop et al. (2017), an experiment in the Bernese Prealps · illustration");
  }
  {
    // for people: a city at night; bright light outdoors at night is linked with a slightly higher risk of breast cancer, a link,
    // not proof (the risk for the women with the most outdoor light, against those with the least)
    const t0 = at("harm.5", -0.3), t1 = at("harm.6", -0.3);
    spaceOn(t0, { camLon: 112, camLat: -14, camDist: 1.9, lookLon: 110, lookLat: -7, lookR: 0.6, sunLon: NIGHTSUN(110), shiftX: 0.26, clouds: 0.25 });
    tl.to(SP, { camLon: 109, cloudShift: 0.004, duration: t1 - t0, ease: "sine.inOut" }, t0);
    spaceOff(t1 + 0.1);
    const m = scene(t0, t1), g = layer(t0, t1), BASE = 640, HK = 300;
    wash(g, 40, 90, 900, 760);
    tag(m, "For people", "bright light outdoors at night is linked with a slightly higher risk of breast cancer", LX, 120, word("harm.5", "bright", -0.3), null, { w: 760 });
    vb(g, LX + 30, BASE, 120, HK, "steel", word("harm.5", "slightly", -0.6), 0.7, { depth: 10 });
    vb(g, LX + 260, BASE, 120, HK * F("health_rr"), "amber", word("harm.5", "higher", -0.2), 0.8, { depth: 10 });
    say(g, LX + 90, BASE + 36, "the least light", "tick-s", "middle", word("harm.5", "slightly", -0.4));
    say(g, LX + 320, BASE + 36, "the most light", "tick-s", "middle", word("harm.5", "higher", 0));
    say(g, LX + 440, BASE - HK * F("health_rr") + 26, "about " + F("health_more_pct") + "% higher risk", "small-c hot", "start", word("harm.5", "risk", 0));
    // the range the review gives it (95% confidence): from 6% to 18% higher, as a bar across the top of the second block
    const eb = svgEl("g", { class: "errbar" }, g), ex = LX + 320, lo = BASE - HK * (1 + F("health_lo") / 100), hi = BASE - HK * (1 + F("health_hi") / 100);
    svgEl("line", { x1: ex, x2: ex, y1: lo, y2: hi }, eb); svgEl("line", { x1: ex - 22, x2: ex + 22, y1: lo, y2: lo }, eb); svgEl("line", { x1: ex - 22, x2: ex + 22, y1: hi, y2: hi }, eb);
    on(eb, word("harm.5", "risk", 0.4), null, { in: 0.4 });
    say(g, LX + 440, BASE - HK * F("health_rr") + 62, "likely between " + F("health_lo") + "% and " + F("health_hi") + "% higher", "small-c", "start", word("harm.5", "risk", 0.5));
    say(g, LX + 30, BASE + 74, "Risk of breast cancer, women with the least and the most outdoor light at night", "u-key", "start", word("harm.5", "higher", 0.3));
    tag(m, "", "A link, not proof", LX + 440, BASE - 130, word("harm.5", "link,", -0.2), null, { w: 360, cls: "amber big-tag" });
    src(t0, t1, "Health: Lai et al. (2021), a review of 14 studies · Java at night: NASA Black Marble");
  }
  {
    const { t0, t1 } = inShort("harm.6", { em: ["turtles,", "insects", "pollinators.", "link,"], w: 860 });
    const g = layer(t0, t1, "cut");
    turtle(g, 1250, 300, 1.1, true); say(g, 1310, 312, F("turtle_species") + " of " + F("turtle_world") + " species in Indonesian waters", "small-c", "start", t0 + 0.4);
    say(g, 1220, 412, F("insects_pct") + "%", "big-c hot", "start", t0 + 0.7); say(g, 1390, 404, "of insects at a lamp die", "small-c", "start", t0 + 0.7);
    say(g, 1220, 512, F("pollination_pct") + "%", "big-c good-t", "start", t0 + 1.0); say(g, 1390, 504, "fewer pollinator visits", "small-c", "start", t0 + 1.0);
  }

  // ═════════════ 8 · rules for the night ═════════════
  {
    // is anything protecting the night sky? Indonesia at night from orbit: no national rule
    const t0 = at("rules.1", -0.3), t1 = at("rules.2", -0.3);
    spaceOn(t0, { camLon: 124, camLat: -1, camDist: 3.1, lookLon: 118, lookLat: -2, sunLon: NIGHTSUN(118), shiftX: 0.24, clouds: 0.35 });
    tl.to(SP, { camLon: 116, cloudShift: 0.006, duration: t1 - t0, ease: "sine.inOut" }, t0);
    spaceOff(t1 + 0.2);
    const m = scene(t0, t1);
    ask(m, "Is anything protecting the night sky?", "In Indonesia, no national rule", LX, 160, t0 + 0.2, word("rules.1", "no", -0.2), null, { cls: "hot", w: 1150 });
    gloss(m, "Light pollution", "polusi cahaya, in Indonesian", LX, 380, word("rules.1", "light", -0.2), null, { w: 600 });
    src(t0, t1, "Bosscha Observatory's head, 2023 (detikJabar); none found since · Earth at night: NASA Black Marble");
  }
  {
    // the Bosscha Observatory on its hill: since 2016 the lamps round it must be shielded; then one night in 2024 a venue's
    // searchlights sweep the sky while the telescope is out
    const t0 = at("rules.2", -0.3), t1 = at("rules.4", -0.3), tS = word("rules.2", "shielded,", -0.5), tL = word("rules.3", "searchlights", -0.4);
    const SKY = addU({ kind: "skydome", r: 90, ratio: 2.2, mw: 0.3, keep: 1, t: 0, on: 1, size: 2.2, band: [0.75, -0.55, 0.1] }, t0, t1);
    addU({ kind: "model", name: "hill", x: 0, y: 0, z: 0, r: 14, h: 3.2, seed: 9, on: 1 }, t0, t1);
    const OBS = addU({ kind: "model", name: "observatory", x: 0, y: 3.05, z: 0, rot: 0, scale: 0.8, big: 0, az: 0.9, open: 0, glow: 1, on: 1 }, t0, t1);
    const TOWN = addU({ kind: "village", n: 40, cols: 10, gap: 2.4, x: 1, z: 18, seed: 31, lit: 1, kits: [], outK: 0, t: 0 }, t0, t1);
    const LAMPS = [[-5.6, 2.2], [5.4, -2.6], [2.4, 5.4], [-3.4, -5.0]].map(([x, z]) => addU({ kind: "model", name: "streetlamp", x, y: 2.05, z, rot: (Math.atan2(-x, -z) * 180) / Math.PI, scale: 0.7, on: 1, shield: 0, warm: 0.2, lit: 1 }, t0, t1));
    const SL = addU({ kind: "model", name: "searchlight", x: -6, y: 0, z: -9, rot: 0, scale: 1.2, on: 0, t: 0 }, t0, t1);
    tick([SKY, TOWN, SL], t0, t1);
    tl.to(LAMPS, { shield: 1, warm: 0.7, duration: 1.0, ease: "power2.inOut", stagger: 0.15 }, tS);
    tl.to(OBS, { open: 1, duration: 1.2, ease: "power1.inOut" }, at("rules.3", -0.4));
    tl.to(SL, { on: 1, duration: 0.6 }, tL);
    tl.to(SKY, { ratio: 3.6, duration: 1.2 }, tL);
    shot(t0, t1, { tx: 0, ty: 3.6, tz: 2, dist: 31, az: -24, el: 10, fov: 32, shiftX: 0.16, shiftY: 0.02, night: 1 });
    tl.to(U, { az: -6, dist: 17, ty: 4.2, tz: 0.5, el: 12, duration: tS - t0 + 1.2, ease: "sine.inOut" }, t0);
    tl.to(U, { az: 14, dist: 28, tx: -2.5, ty: 7.5, tz: 0, el: 5, duration: 2.4, ease: "sine.inOut" }, at("rules.3", -0.4));
    tl.to(U, { az: 20, duration: t1 - at("rules.3", 2.0) - 0.6, ease: "sine.inOut" }, at("rules.3", 2.0));
    lab(lead(-330, -170, 300) + "the telescope, looking out", 0, 4.7, 0, at("rules.3", 2.2), t1, "node-c tag", { w: 300, dx: -330, dy: -170 });
    lab("Bosscha Observatory", 0, 5.4, 0, at("rules.2", 0.6), at("rules.3", -0.3), "node-c tag", { w: 260, dx: 60, dy: -40 });
    const m = scene(t0, at("rules.3", -0.3));
    tag(m, "West Java's rule, " + F("wj_enacted"), "around the Bosscha Observatory, near Bandung: outdoor lamps shielded, searchlights banned", LX, 130, at("rules.2", 0.2), null, { w: 640 });
    gloss(m, "Shielded", "covered, so the light points down and not into the sky", LX, 360, word("rules.2", "shielded,", -0.2), null, { w: 600 });
    const m3 = scene(at("rules.3", -0.3), t1);
    tag(m3, F("searchlight_night"), "searchlights from one entertainment venue ruined almost all of that night's data from the telescope", LX, 130, word("rules.3", "2024,", -0.3), null, { w: 640, cls: "amber" });
    src(t0, t1, "West Java Regional Regulation 2/2016 · detikJabar, 18 July 2024 · illustration");
  }
  {
    // Mount Timau under a far darker sky: a new telescope with a 3.8-metre mirror; around it, a dark-sky park, still a plan
    const t0 = at("rules.4", -0.3), t1 = at("rules.5", -0.3), tP = word("rules.4", "dark-sky", -0.3);
    const SKY = addU({ kind: "skydome", r: 90, ratio: 0.03, mw: 1, keep: 1, t: 0, on: 1, size: 2.6, band: [0.6, -0.6, 0.5] }, t0, t1);
    addU({ kind: "model", name: "hill", x: 0, y: 0, z: 0, r: 15, h: 6.2, seed: 13, color: 0x2a332a, on: 1 }, t0, t1);
    const OBS = addU({ kind: "model", name: "observatory", x: 0, y: 6.1, z: 0, rot: 0, scale: 0.8, big: 1, az: 2.2, open: 0, glow: 0.6, on: 1 }, t0, t1);
    const RING = [16.4, 16.56, 16.72, 16.88, 17.04].map((r) => addU({ kind: "model", name: "zonering", x: 0, y: 0.06, z: 0, r, k: 0, on: 1 }, t0, t1));
    tick([SKY], t0, t1);
    tl.to(OBS, { open: 1, duration: 1.4, ease: "power1.inOut" }, word("rules.4", "telescope", -0.3));
    tl.to(RING, { k: 1, duration: 1.6, ease: "power1.inOut" }, tP);
    shot(t0, t1, { tx: 0, ty: 7.4, tz: 0, dist: 30, az: 40, el: 4, fov: 32, shiftX: 0.18, shiftY: 0.1, night: 1 });
    tl.to(U, { az: 18, dist: 27, el: 7, duration: tP - t0, ease: "sine.inOut" }, t0);
    tl.to(U, { ty: 2, dist: 74, el: 30, az: 6, shiftX: 0.2, shiftY: -0.06, duration: 2.2, ease: "sine.inOut" }, tP - 0.2);
    lab("Timau national observatory, East Nusa Tenggara", 0, 9.4, 0, t0 + 0.6, tP, "node-c tag", { w: 460, dy: -50 });
    lab("the planned dark-sky park", 0, 0, 17, tP + 1.6, t1, "node-c tag", { w: 300, dx: -140, dy: 14 });
    const m = scene(t0, t1);
    hero(m, LX, 120, F("timau_mirror").toFixed(1) + " m", { pre: "Its mirror", sub: "a new telescope: first test images on " + F("timau_first_light"), size: 104, color: "cy", w: 680 }, word("rules.4", "3.8-metre", -0.3), null);
    // the mirror drawn to scale beside a car (about 4.5 m long), so its size can be seen
    const g = layer(t0, t1), PXM = 30, mr = (F("timau_mirror") / 2) * PXM, sc = svgEl("g", { class: "scale-k" }, g), cy0 = 400, CX = LX + 6 + mr;
    svgEl("circle", { cx: CX, cy: cy0, r: mr, class: "mirror" }, sc); svgEl("circle", { cx: CX, cy: cy0, r: mr * 0.16, class: "mirror-c" }, sc);
    const cx0 = CX + mr + 40, cw = 4.5 * PXM, ch = 1.45 * PXM, cb = cy0 + mr;
    svgEl("path", { d: "M" + cx0 + " " + (cb - 9) + "V" + (cb - ch * 0.55) + "Q" + (cx0 + 4) + " " + (cb - ch * 0.62) + " " + (cx0 + cw * 0.2) + " " + (cb - ch * 0.62) + "L" + (cx0 + cw * 0.32) + " " + (cb - ch) + "H" + (cx0 + cw * 0.7) + "L" + (cx0 + cw * 0.84) + " " + (cb - ch * 0.62) +
      "Q" + (cx0 + cw) + " " + (cb - ch * 0.6) + " " + (cx0 + cw) + " " + (cb - ch * 0.4) + "V" + (cb - 9) + "Z", class: "car" }, sc);
    [0.22, 0.78].forEach((f) => svgEl("circle", { cx: cx0 + cw * f, cy: cb - 7, r: 8, class: "car-w" }, sc));
    on(sc, word("rules.4", "3.8-metre", 0.4), null, { in: 0.5 });
    say(g, CX, cb + 34, "the mirror", "tick-s", "middle", word("rules.4", "3.8-metre", 0.6));
    say(g, cx0 + cw / 2, cb + 34, "a car, for scale", "tick-s", "middle", word("rules.4", "3.8-metre", 0.6));
    gloss(m, "A dark-sky park", "an area where outdoor lights are limited, to keep the sky dark: planned here since " + F("timau_park").match(/\d{4}/)[0], LX, 530, tP, null, { w: 640 });
    src(t0, t1, "ITB; CNN Indonesia; detikInet, 12 November 2019; Wibowo (2025), in BRIN's book · illustration");
  }
  {
    // other countries write rules into law: Slovenia, France, Chile, pinned on the real Earth
    const t0 = at("rules.5", -0.3), t1 = at("rules.6", -0.3), tC = word("rules.5", "Chile", -1.0);
    spaceOn(t0, { camLon: 60, camLat: 20, camDist: 3.4, lookLon: 60, lookLat: 20, sunLon: -120, shiftX: 0.16, clouds: 0.3 });
    tl.to(SP, { camLon: 12, camLat: 40, camDist: 2.5, lookLon: 12, lookLat: 40, sunLon: -168, cloudShift: 0.006, duration: 3.0, ease: "sine.inOut" }, t0);
    tl.to(SP, { camLon: 6, duration: Math.max(0.5, tC - t0 - 3.0), ease: "sine.inOut" }, t0 + 3.0);
    tl.to(SP, { camLon: -74, camLat: -34, camDist: 1.85, lookLon: -69, lookLat: -33, lookR: 0.95, shiftX: 0.08, sunLon: 110, duration: 1.7, ease: "sine.inOut" }, tC);
    spaceOff(t1 + 0.1);
    const pin = (html, lon, lat, ta, tb, o) => label3d("space", html, { lon, lat, alt: 10, dx: o && o.left ? -352 : 22, dy: -20 }, ta, tb, { cls: "place side" + (o && o.left ? " left" : ""), w: 330 });
    pin("<small>Slovenia, since " + F("slovenia_year") + "</small>no lamps that send light upwards", 14.8, 46.1, word("rules.5", "Slovenia", -0.2), tC);
    pin("<small>France</small>shop windows off by " + F("france_rule").match(/by (\d+) a\.m\./)[1] + " in the morning", 2.4, 46.6, word("rules.5", "France", -0.2), tC, { left: true });
    pin("<small>Chile</small>outdoor lighting limited across the whole country", -70.7, -33.4, tC + 1.4, t1);
    const m = scene(t0, t1);
    tag(m, "Other countries", "rules on light at night, written into law", LX, 130, at("rules.5", 0.2), null, { w: 560 });
    src(t0, t1, "Slovenia's 2007 decree; France's 2018 order; Chile's standard DS 1/2022 · Earth: NASA Blue Marble and Black Marble");
  }
  {
    // what those rules ask of a lamp: point it down, keep it warm-coloured, switch it off when no one needs it; the sky darkens
    const t0 = at("rules.6", -0.3), t1 = at("rules.7", -0.3), tA = word("rules.6", "point", -0.3), tW = word("rules.6", "warm-coloured,", -0.3), tO = word("rules.6", "switch", -0.3);
    const SKY = addU({ kind: "skydome", r: 90, ratio: 2.4, mw: 0.3, keep: 1, t: 0, on: 1, size: 2.4, band: [0.75, -0.55, 0.1] }, t0, t1);
    const L = addU({ kind: "model", name: "streetlamp", x: 0, y: 0, z: 0, rot: 0, scale: 1, on: 1, shield: 0, warm: 0, lit: 1 }, t0, t1);
    const PH = addU({ kind: "photons", n: 240, seed: 61, src: [0, 4.1, 1.0], speed: 3.2, period: 4.2, cone: 0.6, size: 0.24, scatter: 0.5, t: 0, on: 1 }, t0, t1);
    const HS = addU({ kind: "village", n: 6, cols: 6, gap: 3, x: 0, z: -5, seed: 41, lit: 1, kits: [], outK: 0, t: 0 }, t0, t1);
    tick([SKY, PH, HS], t0, t1);
    tl.to(L, { shield: 1, duration: 1.0, ease: "power2.inOut" }, tA); tl.to(PH, { on: 0, duration: 0.8 }, tA + 0.3); tl.to(SKY, { ratio: 1.2, mw: 0.6, duration: 1.4 }, tA + 0.3);
    tl.to(L, { warm: 1, duration: 0.9 }, tW);
    tl.to(L, { lit: 0, duration: 0.5 }, tO + 0.4); tl.to(SKY, { ratio: 0.3, mw: 1, duration: 1.6 }, tO + 0.5);
    shot(t0, t1, { tx: 0, ty: 3.4, tz: 0.6, dist: 11, az: 28, el: 6, fov: 34, shiftX: 0.18, night: 1 }, { az: 12 });
    const m = scene(t0, t1);
    tag(m, "Three things", "the rules ask of a lamp", LX, 120, at("rules.6", 0.2), null, { w: 560 });
    [["Point it down", "", tA], ["Keep it warm-coloured", "with less blue in it", tW], ["Switch it off", "when no one needs it", tO]].forEach(([h, s2, t], i) =>
      on(box(m, "step-k", "<b>" + (i + 1) + "</b>" + h + (s2 ? "<span>" + s2 + "</span>" : ""), LX, 270 + i * 150, 620), t, null, { x: -20 }));
    src(t0, t1, "Slovenia, France, Chile; the American Medical Association (2016) on warmer light · illustration");
  }
  {
    // 278 places certified for protecting their night sky; none of them in Southeast Asia
    const t0 = at("rules.7", -0.3), t1 = at("rules.8", -0.3), tN = word("rules.7", "None", -0.3);
    spaceOn(t0, { camLon: 120, camLat: 8, camDist: 3.3, lookLon: 112, lookLat: 6, sunLon: NIGHTSUN(112), shiftX: 0.2, clouds: 0.3 });
    tl.to(SP, { camLon: 114, duration: t1 - t0, ease: "sine.inOut" }, t0);
    spaceOff(tN + 0.7);
    const m = scene(t0, t1), g = layer(t0, tN), n = F("darksky_places"), rD = V.rng(278);
    hero(m, LX, 120, n, { sub: "places around the world certified for protecting their night sky", size: 120, color: "cy", w: 640 }, word("rules.7", "278", -0.4), null);
    void rD;
    for (let i = 0; i < n; i++) { const c = svgEl("circle", { cx: LX + 10 + (i % 25) * 24, cy: 430 + Math.floor(i / 25) * 24, r: 6, class: "dsp" }, g); tl.fromTo(c, { autoAlpha: 0 }, { autoAlpha: 1, duration: 0.2 }, word("rules.7", "278", -0.2) + i * 0.006); }
    say(g, LX, 430 + 12 * 24 + 16, "Each dot: one certified place", "u-key", "start", word("rules.7", "278", 0.4));
    hero(m, LX, 440, String(F("darksky_sea")), { pre: "In Southeast Asia", size: 120, color: "hot", w: 640 }, tN + 0.2, null);
    // Southeast Asia's eleven countries, outlined; the neighbours faint
    const gm = layer(tN, t1), mp = svgEl("g", {}, svgEl("g", { transform: "translate(1150 210) scale(1.02)" }, gm));
    D.sea.countries.forEach((c) => svgEl("path", { d: c.d, class: "sea-c" + (c.sea ? " in" : "") }, mp));
    on(mp, tN, null, { in: 0.7 });
    say(gm, 1150 + 0.5 * 640 * 1.02, 210 + 490, "Southeast Asia: no certified place", "sh-lab amber-t", "middle", tN + 0.6);
    src(t0, t1, "DarkSky International's directory, October 2026 · Earth: NASA Blue Marble and Black Marble · Southeast Asia's countries: Natural Earth");
  }
  {
    const { t0, t1 } = inShort("rules.8", { em: ["down,", "warm", "off.", "plan."], w: 860, size: 58 });
    const m = layer(t0, t1, "cut");
    ["Point it down", "Keep it warm", "Switch it off"].forEach((s2, i) => say(m, 1260, 300 + i * 70, (i + 1) + "  " + s2, "lbl3", "start", t0 + 0.4 + i * 0.25));
    say(m, 1260, 560, "Indonesia: rules round one observatory;", "small-c", "start", t0 + 1.4);
    say(m, 1260, 596, "a dark-sky park, still a plan", "small-c", "start", t0 + 1.4);
  }
