// The turntable of "What satellites see" (/learn/satellites/): three satellites, each reading its own picture row by row, from north to south.
// Left a camera (Sentinel-2C over Mount Batur), right a radar (Sentinel-1D over Manado), in the middle Himawari-9 with the face of the
// Earth it always looks at.
//   opening(canvas, { data: { camera, radar, disk }, still, onMove, onLost })       three loaded pictures, public/learn/atlas/, or null
// TRUE: the three pictures, which are the page's own (data/atlas-demos.json); each satellite's shape in outline (one wing or two, the radar's
// long antenna); north at the top; the radar looks to the side, west of its own path, and sends its own pulse, which comes back, while the
// two others only take in light from below; Himawari's face of the Earth is laid on a ball as seen from 5.6 Earth radii above the ground.
// NOT TRUE, and the page says so: the sizes, the heights and the movement.
import * as THREE from "three";
import { stage } from "./open-stage.js";
import { lit as glowing, one } from "./road-stops.js";
import { INK, Pile, clamp, lacquer, lin, mix, satin, smooth } from "./road-look.js";
import { air, craft, foot, over, shine } from "./space.js";
import { LESSON_COLOUR as HUE } from "../../data/lessons.js";

export const SEEN = { camera: "#5FE0A8", radar: "#FF9A5A", disk: "#8CC8FF" };
const LONG = 5.6, SIZE = 7.1, FROM = 1.5, READS = 3.9, REST = 2.6;      // the first reading begins FROM seconds in; one reading and the pause after it, in seconds
const N = 18, W = 3.6, LEAN = 0.5, LOW = 0.36;                          // a picture is N by N pieces, W wide, and leans back
const BALL = 2.3, FACE = 0.7, HIGH = 3.25, FAR = 6.61;                 // the ball that wears Himawari's picture, how far it looks up, how high it stands; FAR: Himawari's distance from the Earth's middle, in Earth radii

// ── a picture of N by N pieces of polished glass, laid row by row from the top ──
function pieces() {
  const P = [], M = [], U = [], I = [], s = W / N, g = s * 0.035, d = 0.1;
  for (let j = 0; j < N; j++) for (let i = 0; i < N; i++) {
    const x0 = -W / 2 + i * s + g, x1 = x0 + s - 2 * g, y1 = W - j * s - g, y0 = y1 - s + 2 * g, u = (x) => x / W + 0.5, v = (y) => y / W;
    for (const [n, q] of [[[0, 0, 1], [[x0, y0, d], [x1, y0, d], [x1, y1, d], [x0, y1, d]]], [[0, 1, 0], [[x0, y1, d], [x1, y1, d], [x1, y1, 0], [x0, y1, 0]]], [[0, -1, 0], [[x0, y0, 0], [x1, y0, 0], [x1, y0, d], [x0, y0, d]]], [[1, 0, 0], [[x1, y0, d], [x1, y0, 0], [x1, y1, 0], [x1, y1, d]]], [[-1, 0, 0], [[x0, y0, 0], [x0, y0, d], [x0, y1, d], [x0, y1, 0]]]]) {
      const b = P.length / 3; for (const [x, y, z] of q) { P.push(x, y, z); M.push(...n); U.push(u(x), v(y)); } I.push(b, b + 1, b + 2, b, b + 2, b + 3);
    }
  }
  return solid(P, M, U, I);
}
const solid = (P, M, U, I) => { const g = new THREE.BufferGeometry(); g.setAttribute("position", new THREE.Float32BufferAttribute(P, 3)); g.setAttribute("normal", new THREE.Float32BufferAttribute(M, 3)); g.setAttribute("uv", new THREE.Float32BufferAttribute(U, 2)); g.setIndex(I); return g; };
// ── the face of the Earth a satellite FAR away sees: a point of its picture, X to the east and Y to the north (1: the Earth's edge), on the ball ──
const EDGE = Math.asin(1 / FAR), ROWS = 60, ACROSS = 60;
function onBall(X, Y) { const r = Math.min(1, Math.hypot(X, Y)), a = r * EDGE, t = FAR * Math.cos(a) - Math.sqrt(Math.max(0, 1 - (FAR * Math.sin(a)) ** 2)), s = t * Math.sin(a); return [r ? (X / Math.hypot(X, Y)) * s : 0, r ? (Y / Math.hypot(X, Y)) * s : 0, FAR - t * Math.cos(a)]; }
function face() {
  const P = [], M = [], U = [], I = [], k = 0.4915;                       // k: how much of the picture's width the Earth's half takes
  for (let j = 0; j <= ROWS; j++) { const Y = 1 - (2 * j) / ROWS, half = Math.sqrt(Math.max(0, 1 - Y * Y)); for (let i = 0; i <= ACROSS; i++) { const X = half * Math.sin((i / ACROSS - 0.5) * Math.PI), p = onBall(X, Y); P.push(...p.map((c) => c * BALL)); M.push(...p); U.push(0.5 + k * X, 0.5 + k * Y); } }
  for (let j = 0; j < ROWS; j++) for (let i = 0; i < ACROSS; i++) { const a = j * (ACROSS + 1) + i, b = a + ACROSS + 1; I.push(a, b, b + 1, a, b + 1, a + 1); }
  return solid(P, M, U, I);
}
const worn = (picture, colour) => { if (!picture) return { map: null, colour }; const map = new THREE.Texture(picture); map.colorSpace = THREE.SRGBColorSpace; map.anisotropy = 8; map.needsUpdate = true; return { map, colour: "#FFFFFF" }; };

// ── what passes between a satellite and the row it reads: a thin fan of light, waves that run along it, and the row itself, lit ──
const WAVES = 3;
function beam(parent, n, colour, own) {
  const count = n * (3 + 6 * (WAVES + 1)), g = new THREE.BufferGeometry(), at = new THREE.Float32BufferAttribute(new Float32Array(3 * count), 3), tint = new THREE.Float32BufferAttribute(new Float32Array(4 * count), 4); g.setAttribute("position", at); g.setAttribute("color", tint);
  const m = new THREE.Mesh(g, new THREE.MeshBasicMaterial({ vertexColors: true, transparent: true, side: THREE.DoubleSide, depthWrite: false, toneMapped: false })); m.frustumCulled = false; m.renderOrder = 3; parent.add(m);
  const c = lin(colour), hot = c.clone().lerp(lin("#FFFFFF"), 0.55), p = new THREE.Vector3(); let k = 0;
  const put = (eye, to, s, col, a) => { p.lerpVectors(eye, to, s); at.setXYZ(k, p.x, p.y, p.z); tint.setXYZW(k++, col.r, col.g, col.b, a); };
  return { m, set(eye, row, clock, on) {
    m.visible = on > 0.01; if (!m.visible) return; k = 0;
    for (let i = 0; i < n; i++) {
      const a = row[i], b = row[i + 1]; put(eye, a, 0.05, c, 0.34 * on); put(eye, a, 1, c, 0.1 * on); put(eye, b, 1, c, 0.1 * on);
      for (let w = 0; w <= WAVES; w++) { const u = (clock * 0.42 + w / WAVES) % 1, s = w === WAVES ? 1 : own ? (u < 0.5 ? 2 * u : 2 - 2 * u) : 1 - u, e = w === WAVES ? 0.97 : Math.max(0.06, s - 0.028), l = (w === WAVES ? 1 : 0.8 * smooth(s, 0.06, 0.25)) * on, h = w === WAVES ? hot : c; put(eye, a, e, h, l); put(eye, a, s, h, l); put(eye, b, s, h, l); put(eye, a, e, h, l); put(eye, b, s, h, l); put(eye, b, e, h, l); }
    }
    at.needsUpdate = tint.needsUpdate = true;
  } };
}

const stand = ({ camera, radar, disk }) => ({ size: SIZE, rim: HUE.satellites, top: "#25525C", tilt: 0.3, long: LONG, build({ env, group }) {
  const metal = shine(env, 0.16, { roughness: 0.24 }), X = new THREE.Vector3(1, 0, 0), out = [];
  // a satellite: up is away from the Earth, its wings lie to the left and right
  const fly = (g, eye, up, size, what) => { const s = one(g, craft(what), metal, ...eye), u = up.clone().normalize(); s.quaternion.setFromRotationMatrix(new THREE.Matrix4().makeBasis(u, X, new THREE.Vector3().crossVectors(u, X))); return { s, size, eye: new THREE.Vector3(...eye), at: new THREE.Vector3(...eye) }; };

  const board = (x, turn, picture, hue, { eye, own, wings, r }) => {
    const g = new THREE.Group(); g.position.set(x, 0, 1.7); g.rotation.y = turn; group.add(g); foot(env, g, 1.5, hue);
    const p = new THREE.Group(); p.position.set(0, LOW, 0.62); p.rotation.x = -LEAN; g.add(p);
    one(p, new Pile().box({ y: -0.16, z: -0.12, w: W + 0.32, h: W + 0.32, d: 0.24, r: 0.09, seg: 3 }).geometry(), lacquer(env, INK, { envMapIntensity: 1.1 }), 0, 0, 0); one(p, new Pile().box({ y: 0, z: 0, w: W, h: W, d: 0.02, r: 0.01, seg: 1 }).geometry(), satin("#0A2028"), 0, 0, 0.005);
    const { map, colour } = worn(picture, hue), glass = one(p, pieces(), glowing(lacquer(env, colour, { map, roughness: 0.24, envMapIntensity: 0.7 }), own ? 0.5 : 0.62), 0, 0, 0.01), ray = beam(g, 1, hue, own);
    const row = (f) => { const y = W * (1 - f), z = 0.17, c = Math.cos(LEAN), s = Math.sin(LEAN); return [-1, 1].map((e) => new THREE.Vector3((e * W) / 2, LOW + y * c + z * s, 0.62 - y * s + z * c)); };
    out.push({ g, glass, all: N * N, each: 30, ray, row, ...fly(g, eye, new THREE.Vector3(0, 0.97, 0.24), r, { wings, radar: own }) });
  };
  board(-4.3, 0.36, camera, SEEN.camera, { eye: [-0.1, 5.6, 0.75], own: false, wings: [-1], r: 0.86 });
  board(4.3, -0.36, radar, SEEN.radar, { eye: [0.75, 5.6, 0.75], own: true, wings: [-1, 1], r: 0.74 });

  { const g = new THREE.Group(); g.position.set(0, 0, -0.9); group.add(g); foot(env, g, 1.5, SEEN.disk); one(g, new THREE.CylinderGeometry(0.2, 0.34, 0.8, 28), lacquer(env, INK, { envMapIntensity: 1.1 }), 0, 0.62, 0);
    const p = new THREE.Group(); p.position.y = HIGH; p.rotation.x = -FACE; g.add(p); const rim = 1 / FAR;
    one(p, new THREE.SphereGeometry(BALL * 0.985, 64, 44), lacquer(env, "#0E2A35", { envMapIntensity: 0.8 }), 0, 0, 0); p.add(air(BALL, 1.1)); one(p, new THREE.TorusGeometry(BALL * Math.sqrt(1 - rim * rim) + 0.05, 0.07, 12, 120), lacquer(env, "#C9D6DA", { envMapIntensity: 1 }), 0, 0, BALL * rim - 0.05);
    const { map, colour } = worn(disk, SEEN.disk), glass = one(p, face(), glowing(lacquer(env, colour, { map, roughness: 0.4, clearcoat: 0.6, clearcoatRoughness: 0.15, envMapIntensity: 0.5 }), 0.6), 0, 0, 0), n = 16, ray = beam(g, n, SEEN.disk, false), c = Math.cos(FACE), s = Math.sin(FACE);
    const row = (f) => { const Y = 0.985 - 1.97 * f, half = Math.sqrt(1 - Y * Y); return Array.from({ length: n + 1 }, (_, i) => { const [x, y, z] = onBall(half * Math.sin((i / n - 0.5) * Math.PI), Y).map((q) => q * BALL * 1.012); return new THREE.Vector3(x, HIGH + y * c + z * s, -y * s + z * c); }); };
    out.push({ g, glass, all: ROWS * ACROSS, each: 6, ray, row, ...fly(g, [-0.35, HIGH + 4.55, 3.7], new THREE.Vector3(0, 0.77, 0.64), 0.92, { wings: [1], dish: true }) }); }

  const points = [[-6.3, 6.3, 1.7], [6.6, 6.3, 1.7], [0, 8.7, 2.8], [-1.6, 8.2, 2.8], [2, 8.2, 2.8]].map((p) => new THREE.Vector3(...p)); let began = 0;
  return { points, set(t, clock) {
    const quiet = t >= LONG && !clock; if (t < LONG) began = clock;        // quiet: the one picture shown when nothing may move
    const since = clock - began, u = (since - REST) % (READS + REST);
    for (const [i, o] of out.entries()) {
      const lag = [0, 0.3, 0.15][i], first = clamp((t - FROM - lag) / (LONG - 0.35 - FROM)), again = t >= LONG && since >= REST, f = quiet ? [0.42, 0.42, 0.5][i] : t < LONG ? first : again ? clamp((u - lag) / READS) : 1;      // f: how far down it reads
      const seen = t < LONG ? first : 1, back = t < LONG ? f : quiet ? f : again && u < READS + lag ? f : 1 - smooth((again ? u - READS : since) / REST, 0.1, 0.9), on = quiet ? 1 : smooth(f, 0, 0.05) * (1 - smooth(f, 0.96, 1));
      o.g.scale.setScalar(Math.max(1e-3, over(clamp((t / LONG - 0.02 - 0.05 * i) / 0.17)))); o.s.scale.setScalar(o.size * Math.max(1e-3, over(clamp((t / LONG - 0.1 - 0.05 * i) / 0.17))));
      o.at.copy(o.eye); o.at.z += 0.55 * (back - 0.5); o.at.y += 0.05 * Math.sin(clock * 0.9 + 2 * i); o.s.position.copy(o.at);
      o.glass.geometry.setDrawRange(0, o.each * Math.floor(o.all * seen + 1e-6)); o.ray.set(o.at, o.row(mix(0.01, 0.99, f)), clock, on);
    }
  } };
} });
export const opening = (canvas, { data, ...o }) => stage(canvas, { ...o, ...stand(data) });
