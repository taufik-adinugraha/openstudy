// "Open" and "study", as a thing: an open book on a turntable (open-stage.js), for the About page (/about/). On its pages stands one
// small thing for each listed study, over a paragraph with a heading in the study's colour; they rise when the book has opened.
//   opening(canvas, { data: [study, ...], still, onMove, onLost })       the studies by their address: nightlights, elnino, ...
// A study without a thing of its own (THING) gets a polished cube in its colour. The writing is only there to look at.
import * as THREE from "three";
import { stage } from "./open-stage.js";
import { lit as glowing, one, tree } from "./road-stops.js";
import { makeCar } from "./road-car.js";
import { AMBER, MINT, Pile, clamp, lacquer, lin, mix, roundBox, satin, smooth } from "./road-look.js";
import { COLOUR } from "../../data/topics.js";

const LONG = 4.8, WIDE = 10.4, DEEP = 13.4, COVER = 0.24;
const top = (u) => 0.62 + 0.95 * (1 - Math.exp(-7 * u)) - 0.42 * u;       // how high the page lies, from the fold (0) to its outer edge (1)
const ball = (rx, ry, rz, x, y, z, n = 12) => new THREE.SphereGeometry(1, n, Math.round(n * 0.7)).scale(rx, ry, rz).translate(x, y, z);

// ── half a book: the block of its pages, s = -1 the left one, 1 the right one ──
function pages(s) {
  const p = [], c = [], idx = [], K = 44, z = DEEP / 2, X = (u) => s * u * WIDE, quad = (list, col) => { const b = p.length / 3, t = lin(col); for (const v of list) { p.push(...v); c.push(t.r, t.g, t.b); } return b; };
  const face = (a, b, d, e) => { if (s > 0) idx.push(a, b, d, a, d, e); else idx.push(a, d, b, a, e, d); };
  const b0 = quad(Array.from({ length: 2 * (K + 1) }, (_, i) => { const u = (i >> 1) / K; return [X(u), top(u), i & 1 ? -z : z]; }), "#F6F0E2"); for (let i = 0; i < K; i++) { const a = b0 + 2 * i; face(a, a + 2, a + 3, a + 1); }
  // its cut edges: sheet upon sheet
  const S = 9, tone = ["#E9DFCB", "#CDBFA5"], y = (u, j) => mix(COVER, top(u), j / S);
  for (let j = 0; j < S; j++) {
    for (const [zz, f] of [[z, 1], [-z, -1]]) { const b = quad(Array.from({ length: 2 * (K + 1) }, (_, i) => { const u = (i >> 1) / K; return [X(u), y(u, i & 1 ? j + 1 : j), zz]; }), tone[j % 2]); for (let i = 0; i < K; i++) { const a = b + 2 * i; if (f > 0) face(a, a + 2, a + 3, a + 1); else face(a, a + 1, a + 3, a + 2); } }
    const b = quad([[X(1), y(1, j), z], [X(1), y(1, j), -z], [X(1), y(1, j + 1), -z], [X(1), y(1, j + 1), z]], tone[j % 2]); face(b, b + 1, b + 2, b + 3);
  }
  const g = new THREE.BufferGeometry(); g.setAttribute("position", new THREE.Float32BufferAttribute(p, 3)); g.setAttribute("color", new THREE.Float32BufferAttribute(c, 3)); g.setIndex(idx); g.computeVertexNormals(); return g;
}
// lines of writing that lie on the page: [from u, to u, z, thickness, colour]
function writing(s, lines) {
  const p = [], c = [], idx = [], K = 16; for (const [a, b, z, h, col] of lines) { const t = lin(col), n = p.length / 3; for (let i = 0; i <= K; i++) { const u = mix(a, b, i / K); for (const d of [h / 2, -h / 2]) { p.push(s * u * WIDE, top(u) + 0.012, z + d); c.push(t.r, t.g, t.b); } if (i < K) { const q = n + 2 * i; if (s > 0) idx.push(q, q + 2, q + 3, q, q + 3, q + 1); else idx.push(q, q + 3, q + 2, q, q + 1, q + 3); } } }
  const g = new THREE.BufferGeometry(); g.setAttribute("position", new THREE.Float32BufferAttribute(p, 3)); g.setAttribute("color", new THREE.Float32BufferAttribute(c, 3)); g.setIndex(idx); g.computeVertexNormals(); return g;
}

// ── the things, each about 2.7 wide and at most 3.8 high ──
const shine = (env, k = 0.12, o = {}) => glowing(lacquer(env, "#FFFFFF", { vertexColors: true, roughness: 0.2, ...o }), k);
const THING = {
  nightlights({ env, g }) {                                    // three homes with light in their windows
    const walls = new Pile(), panes = new Pile(); for (const [x, z, a, h] of [[-0.72, 0.1, 0.12, 1.5], [0.66, -0.35, -0.1, 1.95], [0.5, 0.95, -0.22, 1.05]]) {
      const w = 1.12, at = (dx, dz) => ({ x: x + dx * Math.cos(a) + dz * Math.sin(a), z: z - dx * Math.sin(a) + dz * Math.cos(a), a });
      walls.box({ ...at(0, 0), y: 0, w, h, d: w, r: 0.09, c: "#F4ECDD" }).box({ ...at(0, 0), y: h - 0.05, w: 1.34, h: 0.62, d: 1.36, r: 0.1, c: "#D98B68", top: [0.12, 0.6] });
      for (const dx of [-0.25, 0.25]) for (let y = 0.34; y < h - 0.5; y += 0.62) panes.box({ ...at(dx, w / 2 + 0.005), y, w: 0.28, h: 0.4, d: 0.05, r: 0.03, seg: 1, c: "#FFC25C" });
    }
    one(g, walls.geometry(), shine(env, 0.08), 0, 0, 0); one(g, panes.geometry(), glowing(satin("#FFFFFF", { vertexColors: true, roughness: 0.3 }), 1.2), 0, 0, 0).castShadow = false;
  },
  elnino({ env, g }) {                                         // three sheaves of rice
    const body = new THREE.LatheGeometry([[0, 0], [0.31, 0], [0.24, 0.2], [0.155, 0.46], [0.15, 0.56], [0.23, 0.78], [0.35, 1.02], [0.33, 1.14], [0.18, 1.22], [0, 1.24]].map(([r, y]) => new THREE.Vector2(r, y)), 22), P = body.attributes.position; for (let i = 0; i < P.count; i++) { const k = 1 + 0.17 * Math.cos(11 * Math.atan2(P.getZ(i), P.getX(i))); P.setX(i, P.getX(i) * k); P.setZ(i, P.getZ(i) * k); } body.computeVertexNormals();
    const sheaf = new Pile().add(body, "#E9B53C").add(new THREE.TorusGeometry(0.17, 0.045, 6, 18).rotateX(Math.PI / 2).translate(0, 0.51, 0), "#C9543C"); for (let k = 0; k < 13; k++) sheaf.add(ball(0.06, 0.2, 0.06, 0, 0, 0, 8).rotateZ(0.5 + 0.25 * (k % 2)).translate(0.44 - 0.07 * (k % 2), 0.92 + 0.13 * (k % 2), 0).rotateY((k / 13) * 6.283), "#FFD567");
    const geo = sheaf.geometry(), m = shine(env, 0.16); for (const [x, z, s] of [[-0.75, 0.35, 1.75], [0.2, -0.65, 2.15], [0.85, 0.65, 1.55]]) one(g, geo, m, x, 0, z, x * 3).scale.setScalar(s);
  },
  "electric-car"({ env, flare, g }) { const car = makeCar({ env, flare }); car.group.scale.setScalar(0.72); car.group.rotation.y = -0.62; g.add(car.group); return (clock, { yaw, eye }) => car.set({ charge: 1, gauge: 0, lamps: 0.45, spill: 0, glow: 1.3, face: eye, turn: yaw }); },
  fire({ env, g }) {                                           // a flame of three tongues, pale at the foot and red at the tips
    const RAMP = [["#FFF3B8", 0], ["#FFC53A", 0.22], ["#FF8420", 0.55], ["#F0401C", 1]].map(([c, t]) => [lin(c), t]), C = new THREE.Color(), hot = (t) => { let i = 0; while (i < RAMP.length - 2 && t > RAMP[i + 1][1]) i++; return C.copy(RAMP[i][0]).lerp(RAMP[i + 1][0], clamp((t - RAMP[i][1]) / (RAMP[i + 1][1] - RAMP[i][1]))); };
    const parts = [[3.3, 0.95, 0, 0, 0.24], [2.1, 0.62, -0.72, 0.3, -0.2], [1.7, 0.56, 0.72, 0.36, 0.22]].map(([h, r, x, z, bend]) => {
      const K = 22, q = new THREE.LatheGeometry(Array.from({ length: K + 1 }, (_, i) => { const t = i / K; return new THREE.Vector2(Math.max(1e-3, r * 2.35 * Math.sqrt(t) * (1 - t) ** 0.95), t * h); }), 26), p = q.attributes.position, c = []; for (let i = 0; i < p.count; i++) { const t = p.getY(i) / h; p.setX(i, p.getX(i) + bend * Math.sin(t * 4.2) * t); hot(t); c.push(C.r, C.g, C.b); }
      q.computeVertexNormals(); q.setAttribute("color", new THREE.Float32BufferAttribute(c, 3)); const m = one(g, q, shine(env, 0.8, { envMapIntensity: 0.7 }), x, 0, z); m.castShadow = false; return m;
    });
    return (clock) => parts.forEach((m, i) => { m.scale.y = 1 + 0.05 * Math.sin(clock * 6.3 + i * 2.1) + 0.03 * Math.sin(clock * 11 + i); m.rotation.z = 0.035 * Math.sin(clock * 4 + i * 1.3); });
  },
  forest({ env, g }) {                                         // a tree, and the stump of another
    one(g, tree(1.6), shine(env, 0.1), -0.35, 0, -0.1).scale.setScalar(0.8); g.children[0].material.color = lin("#35B886");
    const stump = new Pile().add(new THREE.CylinderGeometry(0.4, 0.5, 0.58, 26).translate(0, 0.29, 0), "#8A6848").add(new THREE.CylinderGeometry(0.395, 0.395, 0.04, 26).translate(0, 0.6, 0), "#FFD9A0").add(new THREE.TorusGeometry(0.22, 0.024, 6, 26).rotateX(Math.PI / 2).translate(0, 0.622, 0), "#C08A52"); one(g, stump.geometry(), shine(env, 0.14), 0.95, 0, 0.75);
  },
  gdp({ env, g }) {                                            // five columns, one of them small and red
    const m = shine(env, 0.14), H = [2.0, 2.3, 0.62, 2.5, 2.8]; H.forEach((h, i) => { const q = new Pile().box({ w: 0.46, h, d: 0.46, r: 0.1, seg: 3, c: i === 2 ? "#FF5F4C" : i === 4 ? "#8FCBFF" : "#3E8FE6" }); one(g, q.geometry(), m, (i - 2) * 0.58, 0, 0); });
  },
};
const cube = (slug) => ({ env, g }) => { one(g, roundBox(1.7, 1.7, 1.7, 0.22, 4), glowing(lacquer(env, COLOUR[slug] ?? MINT), 0.12), 0, 0.85, 0, 0.5); };

export const stand = (studies) => ({ size: 13.4, rim: MINT, top: "#25525C", tilt: 0.52, long: LONG, build({ env, flare, group }) {
  const paper = glowing(satin("#FFFFFF", { vertexColors: true, roughness: 0.62 }), 0.13), ink = satin("#FFFFFF", { vertexColors: true, roughness: 0.7 }), cover = lacquer(env, "#168A79"), cols = Math.max(3, Math.ceil(studies.length / 2)), size = Math.min(1, 3.2 / cols), halves = [], things = [];
  for (const s of [-1, 1]) {
    const half = new THREE.Group(); half.position.y = 0.02; group.add(half); halves.push(half);
    one(half, roundBox(WIDE + 0.55, COVER, DEEP + 0.8, 0.1, 3), cover, (s * (WIDE + 0.55)) / 2, COVER / 2, 0); one(half, pages(s), paper, 0, 0, 0);
    // a column for each study: its thing, its heading, its lines
    const lines = [], mine = s < 0 ? studies.slice(0, cols) : studies.slice(cols);
    for (let i = 0; i < cols; i++) {
      const slug = mine[i], w = 0.9 / cols, a = 0.055 + (s < 0 ? cols - 1 - i : i) * w, b = a + w * 0.84, ends = [1, 0.94, 1, 0.9, 0.97, 0.52], L = (z, h, col, k) => lines.push(s > 0 ? [a, mix(a, b, k), z, h, col] : [mix(b, a, k), b, z, h, col]);       // both pages are read from the left
      L(1.35, 0.3, slug ? COLOUR[slug] ?? MINT : "#B9C4C1", 0.62); ends.forEach((k, j) => L(2.15 + 0.66 * j, 0.15, "#A3B0AE", k)); if (!slug) { [0, 1, 2, 3, 4, 5].forEach((j) => L(-5 + 0.95 * j, 0.15, "#A3B0AE", ends[j])); continue; }
      const u = (a + b) / 2, spot = new THREE.Group(); spot.position.set(s * u * WIDE, top(u) + 0.01, -2.1); if (slug === "electric-car") spot.rotation.z = s * Math.atan((6.65 * Math.exp(-7 * u) - 0.42) / WIDE);        // its wheels follow the page
      half.add(spot); const go = (THING[slug] ?? cube(slug))({ env, flare, g: spot }); things.push({ spot, go, n: things.length });
    }
    one(half, writing(s, lines), ink, 0, 0, 0).castShadow = false;
  }
  // the ribbon that keeps the place: along the fold, over the edge and onto the table
  const way = [[-DEEP / 2 + 0.2, top(0) + 0.05], [DEEP / 2 - 0.4, top(0) + 0.05], [DEEP / 2 + 0.28, top(0) - 0.02], [DEEP / 2 + 0.62, 0.3], [DEEP / 2 + 0.8, 0.08], [DEEP / 2 + 2.1, 0.05]], path = new THREE.CatmullRomCurve3(way.map(([z, y], i) => new THREE.Vector3(i > 3 ? 0.16 * (i - 3) : 0, y, z)), false, "centripetal").getPoints(60), rp = [], ri = [];
  path.forEach((v, i) => { rp.push(v.x - 0.2, v.y, v.z, v.x + 0.2, v.y, v.z); if (i) { const q = 2 * i; ri.push(q - 2, q, q + 1, q - 2, q + 1, q - 1); } }); const rg = new THREE.BufferGeometry(); rg.setAttribute("position", new THREE.Float32BufferAttribute(rp, 3)); rg.setIndex(ri); rg.computeVertexNormals(); one(group, rg, glowing(lacquer(env, AMBER, { side: THREE.DoubleSide }), 0.12), 0, 0, 0);
  const over = (x) => { const c = 1.35; return x >= 1 ? 1 : 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2; };       // comes up a little too far, then settles
  return { points: [-0.8, 0.8].map((x) => new THREE.Vector3(x * WIDE, 5.2, -2.1)), set(t, clock, view) {
    const q = t / LONG, open = 0.62 * (1 - smooth(q, 0, 0.36)); halves[0].rotation.z = -open; halves[1].rotation.z = open;
    for (const { spot, go, n } of things) { const a = 0.3 + (0.5 * n) / things.length, k = clamp((q - a) / 0.2); spot.visible = k > 0; spot.scale.setScalar(size * Math.max(1e-3, over(k))); go?.(clock, view); }
  } };
} });
export const opening = (canvas, { data, ...o }) => stage(canvas, { ...o, ...stand(data) });
