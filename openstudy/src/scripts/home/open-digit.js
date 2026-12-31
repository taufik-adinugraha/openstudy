// A network reading a written digit, on a turntable (open-stage.js), for the lesson on pictures (/learn/cnn/). In front of the reader a
// pen writes a digit on a board of 28 by 28 squares, the squares the network is given. Behind it stand its filters' screens: the lower
// row shows where the eight first filters fire, the two upper rows the sixteen that read those. At the front stand ten blocks, one for
// each digit, and each is as high as the network is sure of it. It is the lesson's own network, run on every stroke of the pen.
//   opening(canvas, { data: firstDigits(loadModel(MODEL)), still, onMove, onLost })                                data/first-digit.js
import * as THREE from "three";
import { stage } from "./open-stage.js";
import { label, lit as glowing, many, one, place } from "./road-stops.js";
import { INK, MINT, Pile, clamp, lacquer, lin, mix, roundBox, satin, smooth } from "./road-look.js";
import { over } from "./two-colours.js";
import { LESSON_COLOUR } from "../../data/lessons.js";
import { forward, makeActs } from "../learn/cnn.js";

const LONG = 6.6, SIZE = 11.4, HUE = LESSON_COLOUR.cnn, N = 28, D = 0.3, HALF = (N * D) / 2, LEAN = 0.9;
const BOARD = [0, 1.15, 4.1], ARC = 16, STEP = 2.12 / ARC, WALL = -4.7, ROWS = [7.15, 9.35, 11.3], KEYS = 7.5, KEY = 1.3, RISE = 1.75;
const CLEAR = 0.55, WRITE = 2.2, TURN = 6.6, SENT = CLEAR + WRITE + 0.15;                 // one digit after another: the old one goes, the pen writes, the answer travels
const at = (i) => (i + 0.5) * D - HALF, bow = (a, b, u, h) => [mix(a[0], b[0], u), mix(a[1], b[1], u) + h * 4 * u * (1 - u), mix(a[2], b[2], u)];
// a screen's light for each step from nothing to the strongest answer
const RAMP = Array.from({ length: 65 }, (_, i) => { const t = (i / 64) ** 0.72, c = lin("#12323C").lerp(lin(HUE), clamp(t / 0.66)).lerp(lin("#FFF3E2"), clamp((t - 0.66) / 0.34)).convertLinearToSRGB(); return [c.r, c.g, c.b].map((v) => Math.round(255 * v)); });

function screen(n, size) {
  const t = new THREE.DataTexture(new Uint8Array(4 * n * n).fill(255), n, n), v = new THREE.PlaneGeometry(size, size); t.colorSpace = THREE.SRGBColorSpace; t.magFilter = THREE.NearestFilter; t.minFilter = THREE.LinearMipmapLinearFilter; t.generateMipmaps = true;
  return { t, v, show(values, from, most) { const d = t.image.data; for (let r = 0; r < n; r++) for (let c = 0; c < n; c++) { const q = RAMP[Math.round(64 * clamp(values[from + r * n + c] / most))], k = 4 * ((n - 1 - r) * n + c); d[k] = q[0]; d[k + 1] = q[1]; d[k + 2] = q[2]; } t.needsUpdate = true; } };
}
const largest = (a) => { let m = 0; for (const v of a) if (v > m) m = v; return m; };

export const stand = ({ M, list }) => ({ size: SIZE, rim: HUE, top: "#25525C", tilt: 0.4, long: LONG, build({ env, group }) {
  const metal = glowing(lacquer(env, "#CFE7E4", { roughness: 0.18 }), 0.12), bar = new THREE.CylinderGeometry(1, 1, 1, 14).translate(0, 0.5, 0), X = new Float32Array(784), A = makeActs();
  // ── the board and its squares, on a slope; the pen ──
  const b = new THREE.Group(); b.position.set(...BOARD); b.rotation.x = -LEAN; group.add(b); one(b, roundBox(2 * HALF + 0.8, 2 * HALF + 0.8, 0.5, 0.2, 4), lacquer(env, "#0E2A33", { envMapIntensity: 0.9 }), 0, HALF, -0.27);
  one(group, new Pile().box({ z: -1.1, w: 6.4, h: 3.8, d: 3.2, r: 0.24, seg: 3, top: [0.96, 0.7], c: "#FFFFFF" }).geometry(), lacquer(env, INK), 0, 0, 0);
  const squares = many(b, roundBox(D * 0.9, D * 0.9, 0.24, 0.05, 1), glowing(lacquer(env, "#FFFFFF"), 0.24), N * N), blank = lin("#1C4450"), inked = lin("#FBF6EA"), C = new THREE.Color();
  const pen = new THREE.Group(); b.add(pen); { const p = new Pile(), long = 4.3; p.add(new THREE.CylinderGeometry(0.2, 0.035, 0.62, 22).translate(0, 0.31, 0), "#F4F8F8").add(new THREE.CylinderGeometry(0.27, 0.2, 0.3, 26).translate(0, 0.77, 0), "#D9A35F").add(new THREE.CylinderGeometry(0.27, 0.27, long - 0.92, 26).translate(0, 0.92 + (long - 0.92) / 2, 0), HUE).add(new THREE.SphereGeometry(0.27, 26, 12, 0, 2 * Math.PI, 0, Math.PI / 2).translate(0, long, 0), HUE);
    const m = one(pen, p.geometry(), glowing(lacquer(env, "#FFFFFF", { vertexColors: true }), 0.16), 0, 0, 0); m.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), new THREE.Vector3(0.5, 0.12, 0.86).normalize()); }
  const REST = [HALF + 0.75, 2.2, 0.5];
  // ── the screens: eight columns on an arc, a first filter below and two of the second ones above it ──
  const face = (pic, k) => glowing(lacquer(env, "#FFFFFF", { map: pic.t, roughness: 0.3 }), k), calm = lin("#C96F3C"), lively = lin("#FFE2CB"), frame = [roundBox(2.0, 2.0, 0.46, 0.2, 3), roundBox(1.84, 1.84, 0.46, 0.2, 3)];
  const screens = []; for (let i = 0; i < 8; i++) {
    const a = (i - 3.5) * STEP, x = ARC * Math.sin(a), z = WALL + ARC * (1 - Math.cos(a)), post = one(group, bar, metal, x, 0.1, z - 0.3); post.scale.set(0.1, ROWS[2] - 0.1, 0.1); one(group, new THREE.CylinderGeometry(0.62, 0.7, 0.2, 32).translate(0, 0.1, 0), lacquer(env, "#1B444F"), x, 0, z - 0.3);
    ROWS.forEach((y, r) => { const n = r ? 14 : 28, size = r ? 1.52 : 1.68, g = new THREE.Group(), pic = screen(n, size); g.position.set(x, y, z); g.rotation.y = -a; group.add(g); const m = one(g, frame[r ? 1 : 0], glowing(lacquer(env, HUE), 0.16), 0, 0, 0); one(g, pic.v, face(pic, 0.55), 0, 0, 0.24).castShadow = false; screens.push({ g, m, pic, r, i, f: r ? (r - 1) * 8 + i : i, on: 0, at: [x, y, z + 0.4] }); });
  }
  // ── the ten answers ──
  one(group, roundBox(10 * KEY + 0.6, 0.6, 1.9, 0.22, 4), lacquer(env, "#1B444F", { envMapIntensity: 1.05 }), 0, 0.3, KEYS); one(group, roundBox(10 * KEY, 0.08, 0.08, 0.035, 1), glowing(satin(MINT), 1), 0, 0.3, KEYS + 0.94).castShadow = false;
  const cube = roundBox(1.12, 1.12, 1.12, 0.17, 4), idle = lin("#BFD6D5"), won = lin(MINT);
  const keys = Array.from({ length: 10 }, (_, d) => { const g = new THREE.Group(), x = (d - 4.5) * KEY; g.position.set(x, 0, KEYS); group.add(g); const m = one(g, cube, glowing(lacquer(env, "#FFFFFF"), 0.2), 0, 0.6, 0), rod = one(g, bar, metal, 0, 0.4, 0), t = label(String(d), 0.95, 0.95, "#0B2B33"); t.position.z = 0.575; m.add(t); rod.scale.set(0.24, 0.2, 0.24); return { g, m, rod, x, up: 0, lit: 0 }; });
  const sparks = many(group, new THREE.SphereGeometry(0.15, 14, 10), glowing(satin("#FFF1DC"), 1.3), 40, false), hide = (i) => place(sparks, i, 0, -9, 0, 0);

  // ── one moment: digit k, written so far, still there so much ──
  let seen = "", before = 0, began = null; const share = new Float32Array(10);
  function read(k, p) {
    const { ink, when } = list[k]; let n = 0; for (let i = 0; i < 784; i++) { const v = when[i] <= p ? ink[i] : 0; X[i] = v; if (v) n++; } const key = `${k} ${n}`; if (key === seen) return; seen = key;
    if (n) forward(M, X, A); else { A.c1.fill(0); A.c2.fill(0); } share.set(A.prob); if (!n) share.fill(0);
    const m1 = Math.max(largest(A.c1), 1.6), m2 = Math.max(largest(A.c2), 4); for (const s of screens) s.pic.show(s.r ? A.c2 : A.c1, s.f * (s.r ? 196 : 784), s.r ? m2 : m1);
  }
  const top = (d) => 0.6 + 0.56 + RISE * keys[d].up;
  return { points: [0, 7].flatMap((i) => { const a = (i - 3.5) * STEP; return [new THREE.Vector3(ARC * Math.sin(a) * 1.07, ROWS[2] + 1, WALL + ARC * (1 - Math.cos(a)))]; }), set(t, clock) {
    const q = t / LONG, now = clock === 0, dt = clamp(clock - before, 0, 0.1); before = clock;
    // where it stands: the first digit is written as the turntable comes round, then they follow one another
    let k = 0, s; if (t < LONG) { began = null; s = CLEAR + Math.max(0, t - 2); } else { began ??= clock; const c = clock - began + CLEAR + LONG - 2; k = Math.floor(c / TURN) % list.length; s = c % TURN; }
    const old = s < CLEAR, stay = old ? 1 - smooth(s, 0.05, CLEAR) : 1, which = old ? (k + list.length - 1) % list.length : k, p = old ? 1 : clamp((s - CLEAR) / WRITE) * 1.0001 - (s <= CLEAR ? 1 : 0); read(which, p);
    // the squares, once the board is up
    const grown = smooth(q, 0.02, 0.2); b.scale.setScalar(Math.max(0.01, over(grown))); for (let i = 0; i < 784; i++) { const c = i % N, r = Math.floor(i / N), v = X[i] * stay; place(squares, i, at(c), 2 * HALF - at(r) - HALF, 0.02 + 0.2 * v, 1); squares.setColorAt(i, C.copy(blank).lerp(inked, v)); } squares.instanceMatrix.needsUpdate = squares.instanceColor.needsUpdate = true;
    // the pen: from its rest to where the digit begins, along the digit, and back
    const way = list[k].path, go = clamp((s - CLEAR) / WRITE), f = go * (way.length - 1), i = Math.min(way.length - 2, Math.floor(f)), tip = [0, 1].map((c) => mix(way[i][c], way[i + 1][c], f - i)), away = go < 1 ? 1 - smooth(s, 0.08, CLEAR) : smooth(s, CLEAR + WRITE, CLEAR + WRITE + 0.7), on = [tip[0] * D - HALF, 2 * HALF - tip[1] * D, 0.36];
    pen.visible = q > 0.1; pen.scale.setScalar(Math.max(0.01, smooth(q, 0.1, 0.26))); pen.position.set(mix(on[0], REST[0], away), mix(on[1], REST[1], away), mix(on[2], REST[2], away) + 1.6 * away * (1 - away) * 2);
    // what travels: from the drawing to the first screens, from those to the second, from those to the answer
    const u = s - SENT, best = A.best, busy = !old && t > 0, part = (from, long, late = 0) => clamp((u - from - late) / long); let e = 0;
    const heart = [0, BOARD[1] + HALF * Math.cos(LEAN), BOARD[2] - HALF * Math.sin(LEAN) + 0.4], goal = [keys[best].x, top(best) + 0.1, KEYS];
    for (const c of screens) {
      const a = c.r === 0 ? part(0, 0.6, c.i * 0.04) : 0, d = c.r ? part(0.85, 0.5, c.i * 0.04 + (c.r - 1) * 0.08) : 0, h = c.r ? part(1.75, 0.95, c.i * 0.05 + (c.r - 1) * 0.12) : 0, below = c.r ? screens[3 * c.i] : null;
      if (c.r === 0) busy && a > 0 && a < 1 ? place(sparks, e++, ...bow(heart, c.at, a, 0.6), 1) : hide(e++); else { busy && d > 0 && d < 1 ? place(sparks, e++, ...bow(below.at, c.at, d, 0), 1) : hide(e++); busy && h > 0 && h < 1 ? place(sparks, e++, ...bow(c.at, goal, h, 1.4), 1) : hide(e++); }
      const lively_ = busy && (c.r === 0 ? a >= 1 && u < 2.2 : d >= 1 && u < 3) ? 1 : 0; c.on = now ? 0 : c.on + (lively_ - c.on) * (1 - Math.exp(-dt * 7)); c.m.material.color.copy(calm).lerp(lively, c.on);
      const came = clamp((q - 0.16 - 0.02 * c.i - 0.07 * c.r) / 0.12); c.g.visible = came > 0; c.g.scale.setScalar(Math.max(1e-3, over(came))); c.g.children[1].material.color.setScalar(0.35 + 0.65 * stay);
    }
    sparks.instanceMatrix.needsUpdate = true;
    // the blocks: each as high as the network is sure, the surest in light
    keys.forEach((y, d) => { const sure = old ? 0 : share[d], ease = now ? 1 : 1 - Math.exp(-dt * 8), came = clamp((q - 0.1 - 0.02 * d) / 0.12); y.up += (sure - y.up) * ease; y.lit += ((sure > 0 && d === best ? smooth(sure, 0.2, 0.7) : 0) - y.lit) * ease; y.m.position.y = 0.6 + 0.56 + RISE * y.up; y.rod.scale.y = 0.2 + RISE * y.up; y.m.material.color.copy(idle).lerp(won, y.lit); y.g.visible = came > 0; y.g.scale.setScalar(Math.max(1e-3, over(came))); });
  } };
} });
export const opening = (canvas, { data, ...o }) => stage(canvas, { ...o, ...stand(data) });
