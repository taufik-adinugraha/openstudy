// What the lessons teach, on a turntable (open-stage.js), for the Learn page (/learn/). Behind: the Earth with three satellites on their
// orbits. In front, one small thing for each lesson on a model: a tree of questions, a neural network, a written digit as a network
// gets it, and the rows of a cross-validation.
//   opening(canvas, { data: { earth: <a loaded picture of the whole Earth> }, still, onMove, onLost })
// TRUE: the Earth's face (NASA's Blue Marble) and which way it turns; Himawari stands over 140.7° east, above the equator, and turns
// with the Earth. NOT TRUE, and the page says so: sizes, heights and speeds.
import * as THREE from "three";
import { stage } from "./open-stage.js";
import { lit as glowing, many, one, place } from "./road-stops.js";
import { INK, MINT, Pile, clamp, lacquer, lin, mix, roundBox, satin, smooth } from "./road-look.js";
import { RAD, ball, craft, foot, globe, orbit, over, rod, shine } from "./space.js";
import { DIGIT, LESSON_COLOUR as HUE } from "../../data/lessons.js";

const LONG = 5.2, SIZE = 13.2, AT = [0, 7.7, -3.4];
const FACING = (-90 - 117) * RAD, HIMAWARI = 140.7 * RAD, SPIN = 0.03;     // the turn that brings 117° east, Indonesia, to the reader

// ── the four small things, each about 4 wide and 4 high on its own round foot ──
const THING = {
  // seven balls: a question at each round one, an answer at each cube; a pearl falls through it, another way each time
  trees({ env, g }) {
    const p = new Pile(), y = [4.15, 2.75, 1.05], Q = [[0, y[0]], [-1, y[1]], [1, y[1]]], A = [-1.58, -0.52, 0.52, 1.58], hue = HUE.trees;
    p.add(ball(0.52, 0, y[0]), hue); for (const x of [-1, 1]) p.add(ball(0.43, x, y[1]), hue).add(rod([0, y[0], 0], [x, y[1], 0], 0.075), "#CFE7E4");
    A.forEach((x, i) => p.add(rod([i < 2 ? -1 : 1, y[1], 0], [x, y[2], 0], 0.065), "#CFE7E4").add(rod([x, 0.2, 0], [x, y[2], 0], 0.05), "#CFE7E4").box({ x, y: y[2] - 0.34, w: 0.68, h: 0.68, d: 0.68, r: 0.13, seg: 3, c: i % 3 ? "#F2F7F4" : "#2F7E63" }));
    one(g, p.geometry(), shine(env), 0, 0, 0); const pearl = one(g, ball(0.17, 0, 0, 0, 18), glowing(satin("#FFF4C2"), 1.6), 0, 0, 0); pearl.castShadow = false;
    return (clock) => { const c = clock / 2.6 + 0.24, k = Math.floor(c) % 4, i = [1, 2, 0, 3][k], f = (c % 1) * 2.5, way = [Q[0], Q[i < 2 ? 1 : 2], [A[i], y[2]]], n = Math.min(1, Math.floor(f)), s = smooth(clamp(f - n), 0, 1); pearl.position.set(mix(way[n][0], way[n + 1][0], s), mix(way[n][1], way[n + 1][1], s), 0.13); pearl.visible = f < 2; };
  },
  // three layers of neurons; the signal passes through them from left to right
  networks({ env, g }) {
    const L = [[-1.6, 3], [0, 4], [1.6, 2]].map(([x, n]) => Array.from({ length: n }, (_, i) => [x, 2.42 + (i - (n - 1) / 2) * 1.06, 0])), wire = new Pile(); L.slice(1).forEach((to, k) => { for (const a of L[k]) for (const b of to) wire.add(rod(a, b, 0.034), "#9FB6C9"); });
    for (const [x, y] of [L[0][0], L[1][0], L[2][0]]) wire.add(rod([x, 0.2, 0], [x, y, 0], 0.05), "#CFE7E4"); one(g, wire.geometry(), shine(env, 0.2), 0, 0, 0);
    const all = L.flatMap((l, k) => l.map((p) => [p, k])), m = many(g, ball(0.4), glowing(lacquer(env, "#FFFFFF"), 0.3), all.length), dim = lin("#4B3E93"), hue = lin(HUE.networks), hot = lin("#EFE9FF"), C = new THREE.Color(); all.forEach(([[x, y, z]], i) => place(m, i, x, y, z, 1));
    return (clock) => { all.forEach(([, k], i) => { const w = 0.5 + 0.5 * Math.cos(clock * 1.9 - k * 1.15 + 0.6), e = w * w; m.setColorAt(i, C.copy(dim).lerp(hue, clamp(e * 1.6)).lerp(hot, clamp(e * 1.6 - 0.9))); }); m.instanceColor.needsUpdate = true; };
  },
  // a written digit in squares, and the small window that slides over it, three squares by three
  cnn({ env, g }) {
    const N = DIGIT.length, d = 0.33, half = (N * d) / 2, at = (i) => (i + 0.5) * d - half, b = new THREE.Group(); b.position.set(0, 0.42, 0.25); b.rotation.x = -0.13; g.add(b);
    one(b, roundBox(N * d + 0.3, N * d + 0.3, 0.3, 0.12, 3), lacquer(env, "#0E2A33", { envMapIntensity: 0.9 }), 0, half, -0.14); const m = many(b, roundBox(d * 0.88, d * 0.88, 0.2, 0.05, 2), glowing(lacquer(env, "#FFFFFF"), 0.2), N * N), off = lin("#24505C"), hue = lin(HUE.cnn), C = new THREE.Color();
    DIGIT.flat().forEach((v, i) => { place(m, i, at(i % N), 2 * half - at(Math.floor(i / N)) - half, 0.05 + 0.13 * v, 1); m.setColorAt(i, C.copy(off).lerp(hue, v)); });
    const w = 3 * d, f = new Pile(), bar = 0.07; for (const s of [-1, 1]) f.box({ y: (s * w) / 2 - bar / 2, w: w + bar, h: bar, d: 0.16, r: 0.03, seg: 1 }).box({ x: (s * w) / 2, y: -w / 2, w: bar, h: w, d: 0.16, r: 0.03, seg: 1 }); const frame = one(b, f.geometry(), glowing(satin("#E9FFFA"), 1.1), 0, 0, 0.32); frame.castShadow = false;
    return (clock) => { const M = N - 2, c = clock / 0.26 + 4 * M + 5, row = Math.floor(c / M) % M, col = Math.floor(c) % M, s = smooth(c % 1, 0.55, 1), next = col === M - 1 ? 0 : col + 1, down = col === M - 1 ? (row + 1) % M : row; frame.position.x = at(1 + mix(col, next, s)); frame.position.y = half - at(1 + mix(row, down, s)); };
  },
  // five rounds of a cross-validation: in each, another fifth is kept for the test and stands up
  validation({ env, g }) {
    const b = new THREE.Group(), K = 5, dx = 0.79, dz = 0.76; b.position.set(0, 1.5, -0.1); b.rotation.x = 0.62; g.add(b); one(b, roundBox(4.25, 0.24, 4.1, 0.11, 3), lacquer(env, "#0E2A33", { envMapIntensity: 0.9 }), 0, -0.13, 0);
    one(g, roundBox(2.6, 2.1, 0.5, 0.14, 3), lacquer(env, INK), 0, 1.1, -0.85); const X = (i) => (i - 2) * dx, geo = roundBox(0.7, 0.4, 0.6, 0.1, 3), rest = many(b, geo, glowing(lacquer(env, "#8FB3B4"), 0.1), K * (K - 1)), test = many(b, geo, glowing(lacquer(env, HUE.validation), 0.3), K); let n = 0;
    for (let r = 0; r < K; r++) for (let i = 0; i < K; i++) if (i !== r) place(rest, n++, X(i), 0.2, X(r) * (dz / dx), 1);
    return (clock) => { const c = clock / 1.15 + 2; for (let r = 0; r < K; r++) { const d = Math.abs(((c - r + 7.5) % K) - 2.5), up = 1.7 + 1.1 * smooth(1 - d, 0, 0.6); place(test, r, X(r), 0.2 * up, X(r) * (dz / dx), 1, up); } test.instanceMatrix.needsUpdate = true; };
  },
};
const ORDER = ["trees", "networks", "cnn", "validation"], SPOT = [[-8, 4.3], [-3, 8.3], [2.75, 8.3], [8, 4.3]];

export const stand = ({ earth: picture }) => ({ size: SIZE, rim: MINT, top: "#25525C", tilt: 0.42, long: LONG, build({ env, group }) {
  const pad = new THREE.Group(); pad.position.set(AT[0], 0, AT[2]); group.add(pad); foot(env, pad, 3.1, HUE.orbits);
  // the Earth hangs over its foot, leaning so that the equator is turned to the reader
  const space = new THREE.Group(); space.position.set(...AT); space.rotation.x = -0.2; group.add(space); const { earth, air } = globe(env, picture); space.add(earth, air);
  const metal = shine(env, 0.16, { roughness: 0.24 }), rings = [
    orbit(space, 6.2, 98.2 * RAD, 35 * RAD, metal, craft({ wings: [1] }), 0.82, HUE.orbits),                      // over the poles, as the satellites that photograph the land are
    orbit(space, 6.75, 52 * RAD, 150 * RAD, metal, craft({ wings: [1, -1], radar: true }), 0.82, HUE.orbits),
    orbit(space, 7.7, 0, 0, metal, craft({ wings: [1], dish: true }), 0.88, HUE.orbits),                          // over the equator, turning with the Earth
  ], start = [1.45, 1.95], pace = [0.34, 0.27];
  const things = ORDER.map((k, i) => { const g = new THREE.Group(); g.position.set(SPOT[i][0], 0, SPOT[i][1]); g.rotation.y = -SPOT[i][0] * 0.035; group.add(g); foot(env, g, 2.35, HUE[k]); const up = new THREE.Group(); up.position.y = 0.22; g.add(up); return { up, go: THING[k]({ env, g: up }) }; });
  const points = [[0, AT[1] + 6.7, AT[2]], [-7.9, AT[1], AT[2]], [7.9, AT[1], AT[2]], [-4.6, AT[1] + 5.4, AT[2]], [4.6, AT[1] + 5.4, AT[2]]].map((p) => new THREE.Vector3(...p));
  return { points, set(t, clock) {
    const q = t / LONG, came = 1 - (1 - smooth(q, 0, 0.62)) ** 2; space.scale.setScalar(0.8 + 0.2 * smooth(q, 0, 0.4)); earth.rotation.y = FACING - 2.3 * (1 - came) + SPIN * clock;
    rings.forEach((r, i) => { r.spin.rotation.y = i < 2 ? start[i] + pace[i] * clock - 1.6 * (1 - came) : HIMAWARI + earth.rotation.y; r.light.material.opacity = smooth(q, 0.1 + 0.08 * i, 0.4 + 0.08 * i); r.it.scale.setScalar(r.size * Math.max(1e-3, over(clamp((q - 0.16 - 0.08 * i) / 0.2)))); });
    things.forEach(({ up, go }, i) => { const k = clamp((q - 0.36 - 0.13 * i) / 0.2); up.visible = k > 0; up.scale.setScalar(Math.max(1e-3, over(k))); go(clock); });
  } };
} });
export const opening = (canvas, { data, ...o }) => stage(canvas, { ...o, ...stand(data) });
