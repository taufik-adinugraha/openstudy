  // ═════════════ 11 · so, is your night getting brighter? ═════════════
  {
    // the questions come back, each with its plain answer and the reason, over Indonesia at night
    const t0 = at("close.1", -0.3), t1 = at("close.3", -0.3);
    spaceOn(t0, { camLon: 128, camLat: 0, camDist: 3.6, lookLon: 118, lookLat: -2, sunLon: NIGHTSUN(118), shiftX: 0.3, clouds: 0.3 });
    tl.to(SP, { camLon: 117, camLat: -3, camDist: 3.1, cloudShift: 0.008, duration: t1 - t0, ease: "sine.inOut" }, t0);
    spaceOff(t1 + 0.2);
    const m = scene(t0, t1), g = layer(t0, t1);
    svgEl("rect", { x: 0, y: 60, width: 1180, height: 820, fill: "url(#g-panel)" }, g);
    // the three middle answers, no longer spoken, come up as text in turn while the first line and the Nyepi line play
    const tMid = (k) => word("close.1", "light", 0.9) + k * 1.1;
    const rows = [
      { q: "Is your night getting brighter?", a: "In most places, yes.", cls: "hot", tq: at("close.1", -0.2), ta: word("close.1", "yes:", -0.3), tw: word("close.1", "light", -0.2), why: "About " + Math.round(F("national_pct")) + "% more light a year, while the stars fade" },
      { q: "Does everyone have electricity?", a: "Not quite.", cls: "blue", tq: tMid(0), ta: tMid(0) + 0.15, tw: tMid(0) + 0.3, why: Math.round(F("hl_pln")) + "% on PLN's grid in Papua's highlands; " + pc(F("dark_share")) + "% where no light is seen, faint lights on Java" },
      { q: "Is Indonesia brighter because people are richer?", a: "Not as far as the light can show.", cls: "hot", tq: tMid(1), ta: tMid(1) + 0.15, tw: tMid(1) + 0.3, why: "Bigger economies are brighter; nickel aside, faster-growing ones did not brighten faster" },
      { q: "Where can you still see the Milky Way?", a: "From home, for about " + pc(F("mw_see")) + "%.", cls: "cy", tq: tMid(2), ta: tMid(2) + 0.15, tw: tMid(2) + 0.3, why: "Clearly, within about " + Math.round(F("mw_median_km")) + " km for " + F("mw_median_share") + "%; a truly dark sky is often much further" },
      { q: "What does Bali look like on Nyepi?", a: "It almost vanishes.", cls: "hot", tq: at("close.2", -0.2), ta: word("close.2", "It", -0.2) },
    ];
    const Y = [92, 238, 384, 530, 676], made = [];
    rows.forEach((r, i) => {
      const y = Y[i], a = box(m, "ask-q small", LENS("#9fdbe8") + "<span>" + curly(r.q) + "</span>", LX, y), b = box(m, "ask-a small " + r.cls, r.a, LX, y + 54, 1000);
      on(a, r.tq, null, { y: 8, in: 0.3 }); on(b, r.ta, null, { y: 10, in: 0.35 }); const set = [a, b];
      if (r.why) { const c = box(m, "ask-why", r.why, LX, y + 110, 1100); on(c, r.tw, null, { y: 8, in: 0.35 }); set.push(c); }
      made.push(set);
    });
    tl.to(made.slice(0, 4).flat(), { autoAlpha: 0.55, duration: 0.3 }, at("close.2", -0.2));      // the spoken Nyepi line stands out
    tl.to(made.flat(), { autoAlpha: 1, duration: 0.4 }, end("close.2", 0.15));
    src(t0, t1, "The study's own records: NASA Black Marble, BPS, the study's sky map · Earth at night: NASA Black Marble");
  }
  {
    // one hopeful fact: the dark can come back in a single night; Bali on an ordinary night and on Nyepi, the power on
    const t0 = at("close.3", -0.3), t1 = at("close.4", -0.3), m = scene(t0, t1), tN = word("close.3", "Nyepi,", -0.3);
    headline(m, "One hopeful fact: *the dark can come back* in a single night", LX, 150, { size: 58, w: 760, accent: COL.hot, step: 0.05 }, t0 + 0.1, null);
    [[NY.map_before, "an ordinary night", t0 + 0.6], [NY.map_during, "Nyepi", tN]].forEach(([s2, l, t], i) => {
      const fr = box(m, "photo nyp", "", 1060, 150 + i * 330, 750); fr.style.height = "300px";
      const im = el("img", "", fr); im.src = s2; on(fr, t, null, { in: 0.5 });
      on(box(m, "nyp-tag", "Bali, " + l + ", " + NY.year, 1076, 162 + i * 330), t + 0.2, null, { in: 0.3 });
    });
    tag(m, "On Nyepi", "Bali's light falls to " + pc(F("nyepi_min")) + "% to " + pc(F("nyepi_max")) + "% of an ordinary night, and its power stays on", LX, 480, tN, null, { w: 760, cls: "amber" });
    { const g = layer(t0, t1), tF = word("close.3", "falls", -0.2), y = 740, W = 760, hi = F("nyepi_max");          // the fall itself, as it is said (its foot level with the photo's)
      say(g, LX, y - 16, "Bali's light, seen from space (100%: an ordinary night)", "sh-lab", "start", tF - 0.5);
      on(block(g, LX, y, W, 40, "track", { depth: 6 }), tF - 0.5, null, { in: 0.3 });
      const r = svgEl("rect", { x: LX, y, width: W, height: 40, rx: 4, class: "dropbar amber" }, g); V.origin(r, LX + " " + (y + 20));
      tl.fromTo(r, { autoAlpha: 0 }, { autoAlpha: 1, duration: 0.3 }, tF - 0.5);
      tl.fromTo(r, { scaleX: 1 }, { scaleX: hi, duration: 1.2, ease: "power2.inOut", immediateRender: false }, tF);
      say(g, LX + W * hi + 18, y + 31, pc(F("nyepi_min")) + "% to " + pc(hi) + "%", "sh-val amber", "start", tF + 1.0); }
    src(t0, t1, "NASA Black Marble, daily, " + NY.year + " (grey: no clear view that night) · PLN, via detikBali");
  }
  {
    // what the record can miss; the blue light of white LEDs, on the band of colours the satellite sees
    const t0 = at("close.4", -0.3), t1 = at("close.5", -0.3), m = scene(t0, t1, "push"), g = layer(t0, t1, "push");
    headline(m, "What the record *can miss*", LX, 120, { size: 62, w: 900, accent: COL.hot, step: 0.05 }, t0 + 0.1, null);
    const lim = [["Lights already off when the satellites pass, at about " + F("pass_time") + " at night", "lights"], ["Lamps too faint to show", "lamps"], ["The blue light of white LEDs", "blue"], ["Nights under cloud", "nights"]];
    lim.forEach(([txt, w], i) => on(box(m, "limit", "<i>✕</i>" + txt, LX, [240, 346, 424, 502][i], 840), word("close.4", w, -0.2), null, { y: 12 }));
    const [y0, m0] = F("first_month").split("-").map(Number), [y1, m1] = F("latest_month").split("-").map(Number);
    tag(m, "The monthly record", MON[m0 - 1] + " " + y0 + " to " + MON[m1 - 1] + " " + y1, LX, 610, word("close.4", "monthly", -0.2), null, { w: 760, cls: "amber" });
    // the colours of light: the satellite sees from about 500 nanometres (the record's own figure) into the near infrared; the blue below
    // it, where white LEDs shine most, it misses
    const X0 = 1040, W = 760, NM = (n) => X0 + ((n - 380) / (900 - 380)) * W, YS = 420, tB = word("close.4", "blue", -0.3), sp = svgEl("g", {}, g);
    const N5 = +F("stars_text").match(/bluer than (\d+) nanometres/)[1];
    on(sp, tB, null, { in: 0.5 });
    svgEl("rect", { x: X0, y: YS, width: NM(700) - X0, height: 54, rx: 6, fill: "url(#g-spec)" }, sp);
    svgEl("rect", { x: NM(700), y: YS, width: NM(900) - NM(700), height: 54, rx: 6, class: "spec-ir" }, sp);
    svgEl("rect", { x: X0, y: YS - 6, width: NM(N5) - X0, height: 66, rx: 8, class: "spec-miss" }, sp);
    const br = svgEl("path", { d: "M" + NM(N5) + " " + (YS - 18) + "V" + (YS - 34) + "H" + NM(900) + "V" + (YS - 18), class: "spec-br" }, sp);
    T(sp, (NM(N5) + NM(900)) / 2, YS - 48, "what the satellite sees", "spec-l", "middle");
    T(sp, X0, YS + 96, "the blue light of white LEDs,", "spec-l hot", "start"); T(sp, X0, YS + 128, "which the satellite misses", "spec-l hot", "start");
    void br;
    src(t0, t1, "The study's limits · star counts and the satellites' blind spot: Kyba et al. (2023)");
  }
  {
    // on the website: your own regency
    const t0 = at("close.5", -0.3), t1 = at("close.6", -0.4), m = scene(t0, t1);
    reliefOn(t0, Object.assign({}, NIGHT, WIDE, { shiftX: 0.22, lightsK: 0.9 }));
    tl.to(RL, { camLon: 119.4, duration: t1 - t0, ease: "sine.inOut" }, t0);
    reliefOff(t1 + 0.2);
    const g = layer(t0, t1);
    svgEl("rect", { x: 0, y: 60, width: 1100, height: 820, fill: "url(#g-panel)" }, g);
    tag(m, "On openstudy.id/nightlights", "find your own regency", LX, 130, word("close.5", "find", -0.3), null, { w: 760, cls: "big-tag" });
    const bar = box(m, "ask-q", LENS("#9fdbe8") + "<span>Your regency or city</span>", LX, 290);
    on(bar, word("close.5", "regency:", -0.2), null, { y: 10 });
    [["How many of its people live where no light is seen", "how"], ["How bright its sky is", "bright"], ["The nearest place to see the Milky Way", "nearest"]].forEach(([s2, w], i) =>
      on(box(m, "find-row", "<i>" + (i + 1) + "</i>" + s2, LX, 410 + i * 100, 900), word("close.5", w, -0.2), null, { x: -16 }));
    src(t0, t1, "NASA Black Marble · relief: ETOPO 2022");
  }
  {
    V.nosub("close.6");
    V.endCard(at("close.6", -0.4), { asof: false, credits: D.credits });
    on(box(V.$("#end"), "asof-end", ASOF, 116, 730, 1700), at("close.6", 1.6), null, { y: 8 });
  }
