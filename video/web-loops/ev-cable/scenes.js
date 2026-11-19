/* ev-cable: two silent web loops from one render, for the electric-car pages:
 *   0 to 10 s   the HERO loop for the page's opening picture (cases/energy-transition/web, ChargeHero: three bands of the grid's
 *               mix run into one cable and on into a car whose battery fills), 16:9, encoded at 1280 x 720;
 *   10 to 18 s  the CARD loop for the home page's case card (openstudy/public/tiles/electric-car.*), framed close on the car being
 *               charged for a 5:3 crop of the middle of the frame (1800 x 1080, encoded at 800 x 480).
 * render-all.sh cuts the render at frame 300 (10 s) into the two clips.
 *
 * Both are cut from the electric-car video's own 3D studio (video/cases/electric-car/scenes.js):
 *   - the hook's grid scene ("no exhaust pipe; but the grid: a hundred units ... the camera runs along the cable", line hook.6, 25.6
 *     to 39.2 s of that video): a hundred cubes, one for each percent of the electricity on Indonesia's public grid, a cable from
 *     them to the car, and units of power running along it into the car;
 *   - the car with its battery sign from the cable chapter (line cable.3, from 106.4 s): the "drive" model, white, the sign over
 *     its roof filling.
 * Changed for the web, and nothing else: no words, numbers, subtitles or brand mark; the layout mirrored so it reads like the
 * page (the sources on the left, the car on the right, its battery filling left to right); the cubes painted in the page's three
 * groups, from the page's own record (V.D.grid, read by visuals.py), in the colours nearest the page's: coal amber, gas and oil
 * slate grey (the page's own gas colour is olive, which the studio does not have), clean sources green; and every motion repeats
 * exactly within each part, so each clip loops without a seam: the camera sways on a cosine, the units run whole laps (or a whole
 * number of the gaps between them), the battery sign fills, steps away when full and comes back empty. Each part opens on the sign
 * partly full (its poster). Deterministic only: no clock, no Math.random, no callbacks.
 */
(function () {
  const V = window.V, tl = V.tl, D = V.D;
  const D3 = V.d3(), U = D3.studio;
  const G = D.grid;                                      // the page's record: coal, other (gas and oil), clean, year
  const H0 = 0, HP = 10, C0 = 10, CP = 8;                // the hero: 0 to 10 s; the card: 10 to 18 s
  if (Math.abs(V.S.total - (C0 + CP)) > 1e-6) throw new Error("story.json total must be " + (C0 + CP) + " s");

  // ── the grid: a hundred cubes, one for each percent of the electricity, filled column by column from the cable's end: coal,
  //    then gas and oil, then clean sources (the hook scene's cubes, in the page's three groups) ──
  const nC = Math.round(G.coal * 100), nK = Math.round(G.clean * 100), nG = 100 - nC - nK, paint = [];
  for (let r = 0; r < 10; r++) {
    // a cell's place in the order of filling: the column nearest the cable first (c = 9), front row first (r = 0)
    const kind = (c) => { const rank = (9 - c) * 10 + r; return rank < nC ? "coal" : rank < nC + nG ? "gas" : "clean"; };
    let a = 0; while (a < 10 && kind(a) === "clean") a++;              // columns 0 .. a-1: clean
    let b = a; while (b < 10 && kind(b) === "gas") b++;                 // columns a .. b-1: gas and oil; b .. 9: coal
    if (a > 0) paint.push({ from: r * 10, to: r * 10 + a, style: "green", k: 1 });
    if (b > a) paint.push({ from: r * 10 + a, to: r * 10 + b, style: "slate", k: 1 });
  }
  V.addU({ kind: "waffle", n: 100, cols: 10, size: 0.5, gap: 0.09, x: -9.5, z: -1.2, show: 100, style: "amber", paint }, 0, null);

  // ── the cable, and the units of power running along it into the car (8 units; one lap takes 1 / speed = 5 s) ──
  V.addU({ kind: "wire", a: [-2.0, 0.75, 0.4], b: [-7.2, 0.1, -0.2], sag: 0.05, on: 1 }, 0, null);
  const FL = V.addU({ kind: "flow", pts: [[-7.2, 0.12, -0.2], [-5.4, 0.1, 0.1], [-3.6, 0.3, 0.3], [-2.0, 0.75, 0.4]], color: "cyan", n: 8, speed: 0.2, t: 0, on: 1 }, 0, null);

  // ── the car (the cable chapter's), white, with its battery sign over the roof ──
  const CAR = V.addU({ kind: "model", name: "drive", x: 0, z: 0, rot: 0, scale: 1, on: 1, drop: 0, paint: 0xeef3f8, t: 0, roll: 0, gauge: 1, charge: 0 }, 0, null);

  // A part's opening state is set a hundredth of a second before it starts (never before 0): frame 300 then shows the card's first
  // state even if the renderer's time for it lands a hair under 10 s, while frame 299 (9.967 s) is still the hero's.
  const early = (t0) => Math.max(0, t0 - 0.01);
  // one lap of the battery sign inside a loop of P seconds that starts at t0: it fills in FILL s (from IN, across the loop's end),
  // stays full 0.6 s, steps away (0.5 s), is emptied while away, and comes back empty (0.5 s) at IN. Returns the charge it opens on.
  const charging = (t0, P, FILL, IN) => {
    const F0 = (P - IN) / FILL, full = FILL - (P - IN);                  // the charge at the loop's start; when it is full
    tl.set(CAR, { charge: F0, gauge: 1 }, early(t0));
    tl.fromTo(CAR, { charge: F0 }, { charge: 1, duration: full, ease: "none", immediateRender: false }, t0);
    tl.fromTo(CAR, { gauge: 1 }, { gauge: 0, duration: 0.5, ease: "power2.in", immediateRender: false }, t0 + full + 0.6);
    tl.set(CAR, { charge: 0 }, t0 + full + 1.2);
    tl.fromTo(CAR, { gauge: 0 }, { gauge: 1, duration: 0.5, ease: "power2.out", immediateRender: false }, t0 + IN - 0.5);
    tl.fromTo(CAR, { charge: 0 }, { charge: F0, duration: P - IN, ease: "none", immediateRender: false }, t0 + IN);
    if (!(full + 1.2 < IN - 0.5)) throw new Error("the battery sign's lap does not fit in " + P + " s");
    return F0;
  };
  // the camera: set at t0, swaying from az0 to az1 and back over P (a cosine: the same place and pace at both ends)
  const sway = (t0, P, cam, az0, az1) => {
    tl.set(U, Object.assign({ on: 1, fov: 30, az: az0 }, cam), early(t0));
    tl.fromTo(U, { az: az0 }, { az: az1, duration: P / 2, ease: "sine.inOut", immediateRender: false }, t0);
    tl.fromTo(U, { az: az1 }, { az: az0, duration: P / 2, ease: "sine.inOut", immediateRender: false }, t0 + P / 2);
  };

  // ═════ the hero, 0 to 10 s: in front of the car, looking along the cable to the cubes ═════
  sway(H0, HP, { tx: -5.0, ty: 0.8, tz: -0.8, dist: 18, el: 20, shiftX: 0, shiftY: -0.08 }, 20, 32);
  tl.fromTo(FL, { t: 0 }, { t: 10, duration: HP, ease: "none", immediateRender: false }, H0);     // two whole laps in 10 s
  charging(H0, HP, 7.6, 7.0);                                                                     // opens 40% full

  // ═════ the card, 10 to 18 s: close on the car being charged, the cable and the cubes coming in from the left ═════
  sway(C0, CP, { tx: -0.5, ty: 1.15, tz: 0, dist: 9.8, el: 13, shiftX: -0.03, shiftY: -0.03 }, 27, 33);
  tl.fromTo(FL, { t: 0 }, { t: 7.5, duration: CP, ease: "none", immediateRender: false }, C0);    // 1.5 laps: 12 whole gaps of 8
  charging(C0, CP, 6.1, 4.9);                                                                     // opens 51% full

  V.finish();
})();
