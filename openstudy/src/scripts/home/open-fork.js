// A road with a fork for every decision, on a turntable (open-stage.js), for the page of decisions and corrections (/people/). The home
// page's car drives it from left to right. At each fork the road it takes lights up behind it, and the other one ends at a barrier.
//   opening(canvas, { data: [colour, ...], still, onMove, onLost })       one colour for each decision, in the page's order
// The order of the forks is the page's. The road's shape means nothing.
import * as THREE from "three";
import { stage } from "./open-stage.js";
import { lit as glowing, one } from "./road-stops.js";
import { makeCar } from "./road-car.js";
import { way } from "./road-strip.js";
import { MINT, Pile, clamp, lacquer, mix, satin, smooth } from "./road-look.js";
import { ball, over, shine } from "./space.js";

const LONG = 5.6, SIZE = 13.2, EDGE = 12.3, WIDE = 1.8, CAR = 0.58, BEND = 1.4, START = 0.045, END = 0.925;
const GREY = "#8FA6AC", FROM = 0.005, TO = 0.995;       // where the light along the road begins and ends

// a board with a point at its right end, w long: an arm of a signpost
function arrow(w, h) {
  const s = new THREE.Shape(); s.moveTo(0, -h / 2); for (const [x, y] of [[w - h * 0.6, -h / 2], [w, 0], [w - h * 0.6, h / 2], [0, h / 2]]) s.lineTo(x, y);
  return new THREE.ExtrudeGeometry(s, { depth: 0.12, bevelEnabled: true, bevelSize: 0.05, bevelThickness: 0.05, bevelSegments: 3 }).translate(0, 0, -0.06);
}

// a way that swings from side to side: between two bends it runs straight at 45 degrees, and each bend is an arc of radius BEND
function swings(xs, sides, gap) {
  const c = Math.SQRT1_2, wave = (gap - 2 * BEND * c + 2 * BEND * (1 - c)) / 2, pts = [], arc = (x, s) => { for (let k = -3; k <= 3; k++) { const a = (k / 3) * (Math.PI / 4); pts.push([x + BEND * Math.sin(a), s * (wave - BEND * (1 - Math.cos(a)))]); } };
  xs.forEach((x, i) => { arc(x, sides[i]); if (i < xs.length - 1) pts.push([(x + xs[i + 1]) / 2, 0]); }); return { pts, wave };
}

export const stand = (colours) => ({ size: SIZE, rim: MINT, top: "#25525C", tilt: 0.44, long: LONG, build({ env, flare, group }) {
  const n = colours.length, gap = Math.min(4.2, 16.6 / Math.max(1, n - 1)), X = (i) => (i - (n - 1) / 2) * gap - 2.6, side = (i) => (i % 2 ? -1 : 1), h = WIDE / 2, y = 0.14;
  const { pts, wave: WAVE } = swings([...colours, 0].map((_, i) => X(i)), [...colours, 0].map((_, i) => side(i)), gap), last = X(n);
  const main = way([[X(0) - gap * 0.75, -WAVE * 0.55], ...pts.slice(1, -3), [last + 1.2, side(n) * WAVE * 1.02], [last + 3, side(n) * WAVE]], EDGE), whole = main.curve.getLength();
  // where on the way each fork is
  const forks = colours.map((_, i) => { let best = 0, near = 1e9; for (let k = 0; k <= 400; k++) { const { p } = main.at(k / 400), d = Math.hypot(p.x - X(i), p.z - side(i) * WAVE); if (d < near) { near = d; best = k / 400; } } return best; });
  const tar = satin("#16323B", { roughness: 0.42, envMap: env, envMapIntensity: 0.5 }), old = satin("#1D3C45", { roughness: 0.6 }), white = glowing(satin("#FFFFFF", { vertexColors: true }), 0.45), slab = (t) => [[-h, 0], [-h, t - 0.06], [-h + 0.05, t], [h - 0.05, t], [h, t - 0.06], [h, 0]];

  const lines = new Pile(), dim = new Pile(), bars = new Pile();
  for (const s of [-1, 1]) lines.add(main.strip([[s * (h - 0.16) - 0.03, y + 0.012], [s * (h - 0.16) + 0.03, y + 0.012]], 0, 1, 160), "#CFE4E2");
  for (let s = 0.012; s < 0.985; s += 0.03) lines.add(main.strip([[-0.045, y + 0.012], [0.045, y + 0.012]], s, s + 0.015, 5), "#CFE4E2");
  const signs = colours.map((colour, i) => {
    // the road that was not taken goes on where the other one turns back
    const x = X(i), s = side(i), from = main.at(Math.max(0.01, forks[i] - 0.055)).p, gone = way([[from.x, from.z], [x - 0.1, s * (WAVE + 0.3)], [x + 1.5, s * (WAVE + 2.1)], [x + 2.4, s * (WAVE + 4.9)]], EDGE);
    one(group, gone.strip(slab(y - 0.05), 0, 1, 40), old, 0, 0, 0).castShadow = false; for (const e of [-1, 1]) dim.add(gone.strip([[e * (h - 0.16) - 0.025, y - 0.038], [e * (h - 0.16) + 0.025, y - 0.038]], 0.3, 1, 40), "#5E7C83");
    const { p, a } = gone.at(0.93), m = new THREE.Matrix4().makeRotationY(a + Math.PI / 2).setPosition(p.x, 0, p.z); const bar = new Pile(); for (const e of [-1, 1]) bar.box({ x: e * 0.82, w: 0.14, h: 1.05, d: 0.14, r: 0.05, c: "#DCE8E8" }).box({ x: e * 0.82, w: 0.42, h: 0.14, d: 0.6, r: 0.05, c: "#DCE8E8" }); for (let k = 0; k < 5; k++) bar.box({ x: (k - 2) * 0.42, y: 0.62, w: 0.42, h: 0.36, d: 0.13, r: 0.03, seg: 1, c: k % 2 ? "#F4FAF9" : "#FF6F5C" }); bars.add(bar.geometry(), "#FFFFFF", m); recolour(bars, bar);
    // the signpost between the two: the arm of the road that was taken has the study's colour
    const post = new THREE.Group(); post.position.set(x + 2.55, 0, s * (WAVE + 0.75)); group.add(post);
    one(post, new THREE.CylinderGeometry(0.09, 0.12, 3.5, 16).translate(0, 1.75, 0), lacquer(env, "#C6D8DC"), 0, 0, 0); one(post, ball(0.22, 0, 3.6, 0, 20), glowing(lacquer(env, colour), 0.35), 0, 0, 0);
    const taken = one(post, arrow(1.9, 0.62), glowing(lacquer(env, colour), 0.24), 0.02, 2.95, 0.12); taken.rotation.y = s * 0.3; const other = one(post, arrow(1.55, 0.5), lacquer(env, GREY, { roughness: 0.3 }), 0.02, 2.2, 0.12); other.rotation.y = -s * 0.95;
    return { post, taken, s: forks[i] };
  });
  one(group, main.strip(slab(y), 0, 1, 200), tar, 0, 0, 0).castShadow = false; one(group, lines.geometry(), white, 0, 0, 0).castShadow = false; one(group, dim.geometry(), satin("#FFFFFF", { vertexColors: true }), 0, 0, 0).castShadow = false; one(group, bars.geometry(), shine(env, 0.16), 0, 0, 0);
  // the light along the road that was taken
  const K = 220, glow = [-1, 1].map((e) => { const m = one(group, main.strip([[e * (h + 0.04), 0.03], [e * (h + 0.13), 0.07], [e * (h + 0.22), 0.03]], FROM, TO, K), glowing(satin(MINT, { side: THREE.DoubleSide }), 1.1), 0, 0, 0); m.castShadow = false; return m; });
  const car = makeCar({ env, flare }); car.group.scale.setScalar(CAR); group.add(car.group);
  const points = signs.flatMap(({ post }) => [[post.position.x, 3.9, post.position.z]]).concat([[10.8, 2, 0], [-10.8, 2, 0]]).map((p) => new THREE.Vector3(...p));
  return { points, set(t, clock, { yaw, eye }) {
    const q = t / LONG, e = clamp(q / 0.9), go = mix(START, END, 0.6 * e * e * (3 - 2 * e) + 0.4 * e), { p, a } = main.at(go);
    car.group.position.set(p.x, y, p.z); car.group.rotation.y = a; car.set({ roll: ((go - START) * whole) / CAR, gauge: 0, lamps: 0.7, spill: 0.3, glow: 1.4, face: eye, turn: yaw });
    const lit = q >= 1 ? 1 : clamp((go + 0.04 - FROM) / (TO - FROM)); for (const m of glow) m.geometry.setDrawRange(0, 12 * Math.round(K * lit));
    signs.forEach(({ post, taken, s }, i) => { const k = q >= 1 ? 1 : clamp((go - s + 0.09) / 0.1); post.visible = k > 0; post.scale.setScalar(Math.max(1e-3, over(k))); taken.rotation.y = side(i) * (0.3 + 0.05 * Math.sin(clock * 1.7 + i)); });
  } };
} });
// a pile put into another keeps its own colours
function recolour(into, from) { const at = into.c.length - from.c.length; for (let i = 0; i < from.c.length; i++) into.c[at + i] = from.c[i]; }
export const opening = (canvas, { data, ...o }) => stage(canvas, { ...o, ...stand(data) });
