// A small neural network and what it learns, on a turntable (open-stage.js), for the lesson on networks (/learn/networks/). In front lies
// the plane with its points, blue and orange; over it the network's guess as a surface, high and orange where it says orange, low and
// blue where it says blue. It is almost flat before the network has learned, and rises to a hill as it does. Behind stands the network:
// each tablet shows where on the plane it fires, as in the lesson's lab, and the thicker a rod, the more it counts. Then a pearl comes
// down on one place after another: the place's x and y run through the network, and the pearl takes the colour of the answer.
//   opening(canvas, { data: firstNet(), still, onMove, onLost })                     the network and the points: data/first-net.js
import * as THREE from "three";
import { stage } from "./open-stage.js";
import { label, lit as glowing, many, one, place } from "./road-stops.js";
import { INK, clamp, lacquer, lin, mix, roundBox, satin, smooth } from "./road-look.js";
import { over, tint } from "./two-colours.js";
import { LESSON_COLOUR } from "../../data/lessons.js";
import { answer } from "../../data/first-net.js";

const LONG = 7, SIZE = 11.4, WIDE = 11.6, FOOT = 0.4, HIGH = 2.5, LEAN = 0.2, BACK = -4.9, N = 44, PIC = 32, HUE = LESSON_COLOUR.networks;
const calm = lin("#7A66CC"), lively = lin("#E4DBFF"), UP = new THREE.Vector3(0, 1, 0), at = (v) => (v - 0.5) * WIDE;
// a colour for each step from blue to orange, for the surface (as light) and for the tablets' pictures (as bytes)
const STEPS = 96, RAMP = Array.from({ length: STEPS + 1 }, (_, i) => tint(i / STEPS)), BYTES = RAMP.map((c) => { const s = c.clone().convertLinearToSRGB(); return [s.r, s.g, s.b].map((v) => Math.round(255 * v)); }), step = (p) => Math.round(clamp(p) * STEPS);

// ── the surface: a solid with the plane's outline whose top is as high as the network's answer ──
function hill(material) {
  const M = N + 1, top = M * M, all = top + 8 * M, pos = new Float32Array(3 * all), nor = new Float32Array(3 * all), col = new Float32Array(3 * all), idx = [], P = new Float32Array(top), d = WIDE / N;
  for (let j = 0; j < M; j++) for (let i = 0; i < M; i++) { const k = 3 * (j * M + i); pos[k] = at(i / N); pos[k + 2] = -at(j / N); if (i < N && j < N) { const a = j * M + i; idx.push(a, a + 1, a + M, a + 1, a + M + 1, a + M); } }
  // its four sides: front, right, back, left, each a strip from the ground to the edge of the top
  const side = [[(i) => [i, 0], [0, 1]], [(i) => [N, i], [1, 0]], [(i) => [N - i, N], [0, -1]], [(i) => [0, N - i], [-1, 0]]], edge = [];
  side.forEach(([on, [nx, nz]], s) => { for (let i = 0; i < M; i++) { const [a, b] = on(i), low = top + 2 * (s * M + i); edge.push([b * M + a, low]); for (const k of [low, low + 1]) { pos[3 * k] = at(a / N); pos[3 * k + 2] = -at(b / N); nor[3 * k] = nx; nor[3 * k + 2] = nz; } if (i < N) idx.push(low, low + 2, low + 1, low + 2, low + 3, low + 1); } });
  const g = new THREE.BufferGeometry(), put = (name, a) => g.setAttribute(name, new THREE.BufferAttribute(a, 3)); put("position", pos); put("normal", nor); put("color", col); g.setIndex(idx); const mesh = new THREE.Mesh(g, material); mesh.castShadow = mesh.receiveShadow = true; mesh.frustumCulled = false;
  return { mesh, shape(w, middle) {
    for (let j = 0; j < M; j++) for (let i = 0; i < M; i++) { const k = j * M + i, p = (P[k] = answer(w, middle, i / N, j / N)), c = RAMP[step(p)]; pos[3 * k + 1] = FOOT + HIGH * p; col[3 * k] = c.r; col[3 * k + 1] = c.g; col[3 * k + 2] = c.b; }
    for (let j = 0; j < M; j++) for (let i = 0; i < M; i++) { const i0 = Math.max(0, i - 1), i1 = Math.min(N, i + 1), j0 = Math.max(0, j - 1), j1 = Math.min(N, j + 1), x = (-HIGH * (P[j * M + i1] - P[j * M + i0])) / ((i1 - i0) * d), z = (HIGH * (P[j1 * M + i] - P[j0 * M + i])) / ((j1 - j0) * d), l = Math.hypot(x, 1, z), k = 3 * (j * M + i); nor[k] = x / l; nor[k + 1] = 1 / l; nor[k + 2] = z / l; }
    for (const [t, low] of edge) { pos[3 * low + 4] = pos[3 * t + 1]; for (let q = 0; q < 3; q++) { col[3 * low + q] = 0.22 * col[3 * t + q]; col[3 * low + 3 + q] = 0.8 * col[3 * t + q]; } }
    for (const a of ["position", "normal", "color"]) g.attributes[a].needsUpdate = true;
  } };
}
// ── a tablet's picture: for every spot on the plane, how strongly its neuron fires ──
function picture(size) { const t = new THREE.DataTexture(new Uint8Array(4 * PIC * PIC).fill(255), PIC, PIC); t.colorSpace = THREE.SRGBColorSpace; t.magFilter = t.minFilter = THREE.LinearFilter; const g = new THREE.PlaneGeometry(size, size); return { t, g, set(i, j, v) { const c = BYTES[step(v)], k = 4 * (j * PIC + i); t.image.data[k] = c[0]; t.image.data[k + 1] = c[1]; t.image.data[k + 2] = c[2]; } }; }

export const stand = ({ points, middle: K, nets }) => ({ size: SIZE, rim: HUE, top: "#25525C", tilt: 0.45, long: LONG, build({ env, group }) {
  const b = new THREE.Group(); b.position.set(0, 1.62, 2.7); b.rotation.x = LEAN; group.add(b); one(b, roundBox(WIDE + 0.7, 0.36, WIDE + 0.7, 0.16, 4), lacquer(env, "#0E2A33", { envMapIntensity: 0.9 }), 0, -0.19, 0); one(group, roundBox(8.4, 1.2, 4.6, 0.2, 3), lacquer(env, INK), 0, 0.6, 0.6);
  const surface = hill(glowing(lacquer(env, "#FFFFFF", { vertexColors: true, roughness: 0.2 }), 0.22)); b.add(surface.mesh);
  const beads = many(b, new THREE.SphereGeometry(0.15, 12, 8), glowing(lacquer(env, "#FFFFFF"), 0.3), points.length), light = [lin("#A6D4FF"), lin("#FFC68F")]; points.forEach((p, i) => beads.setColorAt(i, light[p[2]])); beads.castShadow = false;
  // ── the network: x and y, the neurons in the middle, the answer ──
  const net = new THREE.Group(); net.position.z = BACK; group.add(net); one(net, roundBox(13.6, 0.3, 1.7, 0.14, 3), lacquer(env, "#1B444F"), 0, 0.15, 0); one(net, roundBox(13.2, 0.07, 0.07, 0.03, 1), glowing(satin(HUE), 1), 0, 0.14, 0.86).castShadow = false;
  const metal = glowing(lacquer(env, "#CFE7E4", { roughness: 0.18 }), 0.12), bar = new THREE.CylinderGeometry(1, 1, 1, 14).translate(0, 0.5, 0), MID = 8.1, spot = new THREE.SphereGeometry(0.16, 16, 12), white = glowing(satin("#FFFDF0"), 1.2);
  const LIST = [[-5.3, MID + 1.75, 2, 0], [-5.3, MID - 1.75, 2, 0], ...Array.from({ length: K }, (_, i) => [0, MID + ((K - 1) / 2 - i) * 2.5, 2, 1]), [5.3, MID, 3, 2]], start = [0.03, 0.12, 0.24];
  const tablets = LIST.map(([x, y, size, layer], i) => {
    const g = new THREE.Group(); g.position.set(x, y, 0); net.add(g); const m = one(g, roundBox(size + 0.36, size + 0.36, 0.55, 0.24, 4), glowing(lacquer(env, HUE), 0.18), 0, 0, 0), pic = picture(size); const face = one(g, pic.g, glowing(lacquer(env, "#FFFFFF", { map: pic.t, roughness: 0.3 }), 0.4), 0, 0, 0.285); face.castShadow = false;
    const dot = one(g, spot, white, 0, 0, 0.36); dot.castShadow = false; dot.visible = false; if (layer !== 1) { const words = label(["x", "y", "answer"][Math.min(i, 2)], layer ? 3 : 1.6, 0.9); words.position.set(0, size / 2 + 0.72, 0.2); g.add(words); }
    return { g, m, pic, dot, size, layer, x, y, on: 0, k: layer === 1 ? (i - 2) * 0.05 : 0 };
  });
  for (const [x, y] of [[-5.3, MID + 1.75], [0, LIST[2][1]], [5.3, MID]]) { const p = one(net, bar, metal, x, 0.2, -0.12); p.scale.set(0.1, y - 0.2, 0.1); }
  const [inX, inY] = tablets, mids = tablets.slice(2, 2 + K), last = tablets.at(-1), end = nets.at(-1), big = (list) => Math.max(...list.map(Math.abs)), most = [big(end.slice(0, 2 * K)), big(end.slice(3 * K, 4 * K))];
  const rods = [...mids.flatMap((to, j) => [inX, inY].map((from, i) => ({ from, to, w: 2 * j + i, most: most[0] }))), ...mids.map((from, j) => ({ from, to: last, w: 3 * K + j, most: most[1] }))].map((r) => {
    const a = new THREE.Vector3(r.from.x + r.from.size / 2, r.from.y, 0), d = new THREE.Vector3(r.to.x - r.to.size / 2, r.to.y, 0).sub(a), m = one(net, bar, metal, a.x, a.y, 0); m.quaternion.setFromUnitVectors(UP, d.clone().normalize()); return { ...r, m, a, d, long: d.length() };
  }), sparks = many(net, new THREE.SphereGeometry(0.17, 14, 10), white, rods.length, false);
  // ── the places the pearl comes down on, one after another: points the finished network gets right ──
  const near = ([tx, ty, c]) => points.filter((p) => p[2] === c && answer(end, K, p[0], p[1]) > 0.5 === !!c).reduce((a, p) => (Math.hypot(p[0] - tx, p[1] - ty) < Math.hypot(a[0] - tx, a[1] - ty) ? p : a)), ways = [[0.5, 0.5, 1], [0.12, 0.8, 0], [0.62, 0.36, 1], [0.88, 0.3, 0]].map(near), TURN = 3.8;
  const pearl = one(b, new THREE.SphereGeometry(0.34, 26, 18), glowing(lacquer(env, "#FFFFFF"), 0.75), 0, 0, 0), plainly = lin("#FFF4C8"), said = [lin("#4FA3FF"), lin("#FFA04D")]; pearl.castShadow = false;
  const w = new Float32Array(nets[0].length), mid = new Float32Array(K); let before = 0, began = null, shown = -1;
  const learn = (q) => { const f = clamp((q - 0.3) / 0.62) * (nets.length - 1), i = Math.min(nets.length - 2, Math.floor(f)); for (let k = 0; k < w.length; k++) w[k] = mix(nets[i][k], nets[i + 1][k], f - i); return f; };
  for (let j = 0; j < PIC; j++) for (let i = 0; i < PIC; i++) { inX.pic.set(i, j, (i + 0.5) / PIC); inY.pic.set(i, j, (j + 0.5) / PIC); } inX.pic.t.needsUpdate = inY.pic.t.needsUpdate = true;
  return { points: [[-6.5, MID + 3.6], [6.9, MID + 3.4], [-1.5, LIST[2][1] + 1.5], [1.5, LIST[2][1] + 1.5]].map(([x, y]) => new THREE.Vector3(x, y, BACK)), set(t, clock) {
    const q = t / LONG, now = clock === 0, dt = clamp(clock - before, 0, 0.1); before = clock; const f = learn(q);
    if (f !== shown) {          // it has learned something since the last picture
      shown = f; surface.shape(w, K); for (let j = 0; j < PIC; j++) for (let i = 0; i < PIC; i++) { const p = answer(w, K, (i + 0.5) / PIC, (j + 0.5) / PIC, mid); mids.forEach((n, k) => n.pic.set(i, j, 0.5 + 0.5 * mid[k])); last.pic.set(i, j, p); } for (const n of [...mids, last]) n.pic.t.needsUpdate = true;
      for (const r of rods) { const s = 0.035 + 0.15 * Math.min(1, Math.abs(w[r.w]) / r.most); r.m.scale.x = r.m.scale.z = s; }
    }
    points.forEach(([x, y], i) => { const e = clamp((q - 0.16 * x - 0.02) / 0.1), k = 1 - (1 - e) ** 2; place(beads, i, at(x), FOOT + HIGH * answer(w, K, x, y) + 0.08 + 3 * (1 - k), -at(y), e > 0 ? 1 : 0); }); beads.instanceMatrix.needsUpdate = true;
    surface.mesh.visible = q > 0.01; surface.mesh.scale.y = Math.max(0.02, smooth(q, 0.01, 0.14));
    // the pearl: down on its place, its x and y through the network, its answer
    let s = -1, way = null; if (q >= 0.98) { if (began === null) began = clock - (now ? 2.5 : 0); const c = (clock - began) % (TURN * ways.length); way = ways[Math.floor(c / TURN)]; s = c % TURN; } else began = null;
    const go = [clamp((s - 0.75) / 0.55), clamp((s - 1.45) / 0.55)], shine = s < 0 ? [0, 0, 0] : [s > 0.55 ? 1 : 0, s > 1.25 ? 1 : 0, s > 1.95 ? 1 : 0]; pearl.visible = s >= 0;
    if (way) { const [x, y] = way, down = smooth(s, 0, 0.6), p = answer(w, K, x, y, mid); pearl.position.set(at(x), FOOT + HIGH * p + 0.36 + 5 * (1 - down) ** 2, -at(y)); pearl.scale.setScalar(Math.max(0.01, Math.min(1, s / 0.15, (TURN - s) / 0.2))); pearl.material.color.copy(plainly).lerp(said[p > 0.5 ? 1 : 0], smooth(s, 1.95, 2.25)); }
    tablets.forEach((n) => { const k = clamp((q - start[n.layer] - n.k) / 0.12); n.g.visible = k > 0; n.g.scale.setScalar(Math.max(1e-3, over(k))); const goal = shine[n.layer] && s < TURN - 0.3 ? 1 : 0; n.on = now ? goal : goal > n.on ? Math.min(1, n.on + dt * 5) : Math.max(0, n.on - dt * 5); n.m.material.color.copy(calm).lerp(lively, n.on); n.dot.visible = n.on > 0.05; if (way && n.dot.visible) { n.dot.position.x = (way[0] - 0.5) * n.size; n.dot.position.y = (way[1] - 0.5) * n.size; n.dot.scale.setScalar(n.on); } });
    rods.forEach((r, i) => { const k = smooth(q, start[r.to.layer] + 0.04, start[r.to.layer] + 0.16), u = go[r.from.layer]; r.m.visible = k > 0; r.m.scale.y = Math.max(1e-3, k * r.long); place(sparks, i, r.a.x + r.d.x * u, r.a.y + r.d.y * u, 0.12, u > 0 && u < 1 ? 1 : 0); }); sparks.instanceMatrix.needsUpdate = true;
  } };
} });
export const opening = (canvas, { data, ...o }) => stage(canvas, { ...o, ...stand(data) });
