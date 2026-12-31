// The three stops after the charger, each built from its study's own numbers (road.js puts them beside the road and tells them
// how far their little play is, k 0..1):
//
//   rice(o, { came, late, lost })     a hundred polished sheaves in a flooded field, one for each percent of the January-April
//                                     harvest of the year before the fall. Those that did not come sink; those that the rest
//                                     of the crop year made up rise again, in mint
//   fire(o, [[year, detections], ...])   a flame for each fire season, as tall as its count of fire detections
//   forest(o, { then, now })          { year, n }: a stump for every 10,000 hectares of old-growth forest lost in that year. The
//                                     stumps of the peak year stand there already; the trees of the last year fall one by one
//
// On the turntable that opens a study's own page (open-rice.js, open-fire.js, open-forest.js) each stands alone, without the land
// around it: { alone: true } or, for the forest, { round: the table's radius }.
//
// o: { env, glow } what polished things mirror, and a soft round light. Each gives { group, set(k, clock) }; its front looks
// along +z, its ground lies at y = 0, and it is centred on x = 0.
import * as THREE from "three";
import { AMBER, CLEAN, INK, MINT, Pile, clamp, lacquer, lin, mix, rand, roundBox, satin, smooth } from "./road-look.js";

const M = new THREE.Matrix4(), Q = new THREE.Quaternion(), E = new THREE.Euler(), P = new THREE.Vector3(), S = new THREE.Vector3(), C = new THREE.Color();
export const place = (mesh, i, x, y, z, sx, sy = sx, a = 0, tilt = 0, dir = 0) => { E.set(tilt * Math.cos(dir), a, -tilt * Math.sin(dir), "XZY"); mesh.setMatrixAt(i, M.compose(P.set(x, y, z), Q.setFromEuler(E), S.set(Math.max(sx, 1e-4), Math.max(sy, 1e-4), Math.max(sx, 1e-4)))); };
// a polished thing with a little light of its own, so that its colour reads in the dark
export const lit = (mat, k) => { mat.onBeforeCompile = (f) => { f.fragmentShader = f.fragmentShader.replace("#include <emissivemap_fragment>", `#include <emissivemap_fragment>\n totalEmissiveRadiance = diffuseColor.rgb * ${k.toFixed(2)};`); }; mat.customProgramCacheKey = () => `lit-${k.toFixed(2)}`; return mat; };
export const many = (g, geo, mat, n, cast = true) => { const m = new THREE.InstancedMesh(geo, mat, n); m.frustumCulled = false; m.castShadow = cast; m.receiveShadow = true; g.add(m); return m; };
export const one = (g, geo, mat, x, y, z, a = 0) => { const m = new THREE.Mesh(geo, mat); m.position.set(x, y, z); m.rotation.y = a; m.castShadow = m.receiveShadow = true; g.add(m); return m; };
// words on a thing: a year on its foot
export function label(text, w, h, colour = "#F4FAF9") {
  const c = document.createElement("canvas"); c.width = 256; c.height = Math.round((256 * h) / w); const x = c.getContext("2d");
  x.fillStyle = colour; x.font = `600 ${Math.round(c.height * 0.86)}px "IBM Plex Sans", "Helvetica Neue", Arial, sans-serif`; x.textAlign = "center"; x.textBaseline = "middle"; x.fillText(text, 128, c.height * 0.54);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; return new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ map: t, transparent: true, depthWrite: false }));
}
const ball = (rx, ry, rz, x, y, z, n = 10) => new THREE.SphereGeometry(1, n, Math.round(n * 0.7)).scale(rx, ry, rz).translate(x, y, z);

// a coconut palm: a bent trunk, nine thick smooth leaves, three nuts
export function palm() {
  const P = new Pile(), bend = (y) => 0.02 * y * y, trunk = new THREE.CylinderGeometry(0.11, 0.2, 7, 10, 10, true).translate(0, 3.5, 0), tp = trunk.attributes.position;
  for (let i = 0; i < tp.count; i++) tp.setX(i, tp.getX(i) + bend(tp.getY(i))); trunk.computeVertexNormals(); P.add(trunk, "#D8CDBD");
  for (let k = 0; k < 9; k++) {
    const an = (k / 9) * Math.PI * 2 + (k % 2) * 0.16, up = k % 2 ? 0.95 : 0.5, len = 2.9 + (k % 3) * 0.25, p = [], idx = [], S = 12, C = 8;
    for (let i = 0; i <= S; i++) { const t = i / S, wd = 0.05 + 0.46 * Math.sin(Math.PI * Math.min(1, t * 0.95 + 0.05)) ** 0.8 * (1 - 0.35 * t), r = t * len, y = up * r * 0.6 - 0.235 * r * r;
      for (let j = 0; j < C; j++) { const a = (j / C) * 2 * Math.PI, z = Math.cos(a) * wd, h = Math.sin(a) * 0.06 * (1.1 - t) - 0.42 * z * z / Math.max(wd, 0.05); p.push(bend(7) + r * Math.cos(an) - z * Math.sin(an), 7 + y + h, r * Math.sin(an) + z * Math.cos(an)); } }
    for (let i = 0; i < S; i++) for (let j = 0; j < C; j++) { const a = i * C + j, b = i * C + ((j + 1) % C); idx.push(a, a + C, b, b, a + C, b + C); }
    const g = new THREE.BufferGeometry(); g.setAttribute("position", new THREE.Float32BufferAttribute(p, 3)); g.setIndex(idx); g.computeVertexNormals(); P.add(g, k % 2 ? "#86C9B6" : "#A3D7C6");
  }
  for (let k = 0; k < 3; k++) P.add(new THREE.SphereGeometry(0.17, 12, 8).translate(bend(7) + 0.2 * Math.cos(k * 2.1), 6.82, 0.2 * Math.sin(k * 2.1)), "#E9B56B");
  return P.geometry();
}

// ── rice ──
export function rice({ env }, { came, late, lost }, { alone = false } = {}) {
  const group = new THREE.Group(), GOLD = "#F0B73C", STEP = 1.6, SIDE = 10 * STEP + 1.5, n = came + late + lost;
  const water = lacquer(env, "#0F4450", { roughness: 0.07, envMapIntensity: 0.9 }), bank = satin("#2E6E5A", { roughness: 0.6 });
  const field = (x, z) => { one(group, roundBox(SIDE, 0.7, SIDE, 0.22, 2), water, x, -0.31, z); const b = new Pile(); for (const s of [-1, 0, 1]) b.box({ x: (s * SIDE) / 2, y: -0.2, z: 0, w: 0.42, h: 0.5, d: SIDE + 0.4, r: 0.14 }).box({ x: 0, y: -0.2, z: (s * SIDE) / 2, w: SIDE + 0.4, h: 0.5, d: 0.42, r: 0.14 }); const g = b.geometry(); g.deleteAttribute("color"); one(group, g, bank, x, 0, z); };
  field(0, 0); const beside = alone ? [] : [[0, -SIDE - 0.6], [SIDE + 0.6, 0], [SIDE + 0.6, -SIDE - 0.6], [SIDE + 0.6, SIDE + 0.6], [SIDE + 0.6, -2 * SIDE - 1.2]]; beside.forEach((p) => field(...p));
  // young rice in the fields around it
  const blade = new Pile(); for (let k = 0; k < 5; k++) { const a = k * 1.256, g = new THREE.ConeGeometry(0.035, 0.62, 4).translate(0, 0.31, 0); g.rotateZ(0.28 + 0.1 * (k % 2)); g.rotateY(a); blade.add(g); } const bg = blade.geometry(); bg.deleteAttribute("color");
  if (beside.length) { const young = many(group, bg, satin("#4FA57F", { roughness: 0.5 }), beside.length * 121, false); let j = 0; for (const [x, z] of beside) for (let a = 0; a < 11; a++) for (let b = 0; b < 11; b++) place(young, j++, x + (a - 5) * 1.42 + (a < 5.5 ? -0.12 : 0.12), 0.02, z + (b - 5) * 1.42, 1, 1 + 0.2 * Math.sin(a * 3 + b), a * 2 + b); }
  // a sheaf: fluted stalks drawn in by a band, and heavy ears that hang over
  const prof = [[0.0, 0], [0.31, 0.0], [0.24, 0.2], [0.155, 0.46], [0.15, 0.56], [0.23, 0.78], [0.35, 1.02], [0.33, 1.14], [0.18, 1.22], [0, 1.24]].map(([r, y]) => new THREE.Vector2(r, y)), body = new THREE.LatheGeometry(prof, 22), bp = body.attributes.position;
  for (let i = 0; i < bp.count; i++) { const x = bp.getX(i), z = bp.getZ(i), k = 1 + 0.17 * Math.cos(11 * Math.atan2(z, x)); bp.setX(i, x * k); bp.setZ(i, z * k); } body.computeVertexNormals();
  const sheaf = new Pile().add(body, "#EFE7D8").add(new THREE.TorusGeometry(0.17, 0.04, 5, 14).rotateX(Math.PI / 2).translate(0, 0.51, 0), "#FFFFFF"); for (let k = 0; k < 13; k++) { const a = (k / 13) * 6.283, g = ball(0.06, 0.2, 0.06, 0, 0, 0, 6).rotateZ(0.5 + 0.25 * (k % 2)).translate(0.44 - 0.07 * (k % 2), 0.92 + 0.13 * (k % 2), 0).rotateY(a); sheaf.add(g, "#FFFFFF"); }
  const all = many(group, sheaf.geometry(), lit(lacquer(env, "#FFFFFF", { vertexColors: true, roughness: 0.2 }), 0.2), n), stub = many(group, new THREE.CylinderGeometry(0.17, 0.2, 0.2, 14), satin("#8FA39B"), late + lost, false);
  // they stand ten to a row; the ones that did not come are those in front, where their gap is seen
  const X = (i) => (i % 10 - 4.5) * STEP + (i % 10 < 5 ? -0.12 : 0.12), Z = (i) => (4.5 - Math.floor(i / 10)) * STEP + (i < 50 ? 0.12 : -0.12), gone = late + lost;
  for (let i = 0; i < n; i++) { place(all, i, X(i), 0.02, Z(i), 1.12, 1.12, i * 1.7); all.setColorAt(i, C.set(GOLD)); if (i < gone) place(stub, i, X(i), 0.1, Z(i), 1); }
  return { group, set(k) {
    for (let i = 0; i < gone; i++) { const go = smooth(k, 0.12 + 0.028 * i, 0.24 + 0.028 * i), i2 = i - lost, back = i2 >= 0 ? smooth(k, 0.72 + 0.06 * i2, 0.86 + 0.06 * i2) : 0, s = back || 1 - go; place(all, i, X(i), mix(-0.5, 0.02, s), Z(i), 1.12 * Math.sqrt(s), 1.12 * s, i * 1.7); all.setColorAt(i, C.set(back ? MINT : GOLD)); }
    all.instanceMatrix.needsUpdate = all.instanceColor.needsUpdate = true;
  } };
}

// ── fire ──
export function fire({ env, glow }, seasons, { alone = false } = {}) {
  const group = new THREE.Group(), n = seasons.length, STEP = 1.6, TALL = 8.4, most = Math.max(...seasons.map((s) => s[1])), R = rand(77), named = new Set([seasons.reduce((a, b) => (b[1] > a[1] ? b : a))[0], seasons[n - 1][0]]);
  const X = (i) => (i - (n - 1) / 2) * STEP, Z = (i) => 0.011 * X(i) ** 2;               // a shallow bow towards the reader
  // a flame: three smooth tongues, pale at the foot and red at the tips
  const ramp = [["#FFF3B8", 0], ["#FFC53A", 0.22], ["#FF8420", 0.55], ["#F0401C", 1]].map(([c, t]) => [lin(c), t]), hot = (t) => { let i = 0; while (i < ramp.length - 2 && t > ramp[i + 1][1]) i++; return C.copy(ramp[i][0]).lerp(ramp[i + 1][0], clamp((t - ramp[i][1]) / (ramp[i + 1][1] - ramp[i][1]))); };
  const flame = new Pile(), tongue = (h, r, x, z, bend) => { const K = 14, g = new THREE.LatheGeometry(Array.from({ length: K + 1 }, (_, i) => { const t = i / K; return new THREE.Vector2(Math.max(1e-3, r * 2.35 * Math.sqrt(t) * (1 - t) ** 0.95), t * h); }), 18), p = g.attributes.position; for (let i = 0; i < p.count; i++) { const t = p.getY(i) / h; p.setX(i, p.getX(i) + x * (1 - 0.3 * t) + bend * Math.sin(t * 4.2) * t); p.setZ(i, p.getZ(i) + z); } g.computeVertexNormals(); const b = flame.p.length / 3; flame.add(g); for (let i = 0; i < p.count; i++) { hot(p.getY(i) / h); flame.c.splice(3 * (b + i), 3, C.r, C.g, C.b); } };
  tongue(1, 0.42, 0, 0, 0.10); tongue(0.62, 0.27, -0.27, 0.14, -0.10); tongue(0.5, 0.25, 0.28, 0.16, 0.12);
  const fires = many(group, flame.geometry(), lit(lacquer(env, "#FFFFFF", { vertexColors: true, roughness: 0.22, envMapIntensity: 0.7 }), 0.85), n, false), feet = many(group, roundBox(1.36, 0.62, 1.36, 0.13, 3), lacquer(env, "#FFFFFF", { roughness: 0.2, envMapIntensity: 0.8 }), n);
  seasons.forEach(([y], i) => { place(feet, i, X(i), 0.27, Z(i), 1); feet.setColorAt(i, C.set(named.has(y) ? "#6E3B22" : "#3A2A24")); fires.setColorAt(i, C.set(named.has(y) ? "#FFFFFF" : "#B08A78")); const l = label(String(y), 1.16, 0.42, named.has(y) ? "#FFD9A8" : "#C9D4D1"); l.position.set(X(i), 0.28, Z(i) + 0.69); group.add(l); });
  // what it stands on: dark peat, and the trunks that earlier fires left
  if (!alone) one(group, roundBox(n * STEP + 1.6, 0.4, 6.4, 0.18, 2), satin("#241C1A", { roughness: 0.75 }), 0, -0.22, 0.6);
  const snag = new Pile().add(new THREE.CylinderGeometry(0.05, 0.19, 4.6, 8).translate(0, 2.3, 0)); for (const [y, a, l] of [[2.6, 0.4, 1.2], [3.2, 2.7, 0.9], [3.7, 4.6, 0.7]]) snag.add(new THREE.CylinderGeometry(0.025, 0.06, l, 6).translate(0, l / 2, 0).rotateZ(-0.95).rotateY(a).translate(0, y, 0)); const sg = snag.geometry(); sg.deleteAttribute("color");
  const dead = many(group, sg, satin(alone ? "#5A4A44" : "#3B3431", { roughness: 0.6 }), alone ? 11 : 26); if (alone) for (let i = 0; i < 11; i++) { const a = -2.75 + 0.236 * i, r = 9.2 + 1.9 * R(), s = 0.5 + 0.35 * R(); place(dead, i, r * Math.cos(a), 0, r * Math.sin(a) + 2, s, s, R() * 6.28, 0.12 * R(), R() * 6.28); } else for (let i = 0; i < 26; i++) { const s = 0.7 + R() * 0.7; place(dead, i, (i / 25 - 0.5) * 46 + (R() - 0.5) * 2, -0.3, -6 - R() * 16, s, s, R() * 6.28, 0.12 * R(), R() * 6.28); }
  const light = new THREE.Mesh(new THREE.PlaneGeometry(alone ? 25 : 46, alone ? 20 : 26).rotateX(-Math.PI / 2), new THREE.MeshBasicMaterial({ map: glow, color: lin("#FF7A28"), transparent: true, opacity: 0, depthWrite: false, blending: THREE.AdditiveBlending })), sky = new THREE.Mesh(new THREE.PlaneGeometry(alone ? 27 : 52, alone ? 19 : 30), light.material.clone()); light.position.set(alone ? 0 : 1, 0.06, 1); sky.position.set(alone ? 0 : 1, alone ? 3.4 : 4, alone ? -2 : -5); group.add(sky, light);
  return { group, fires, set(k, clock = 0) {
    seasons.forEach(([, v], i) => { const up = smooth(k, (0.72 * i) / n, (0.72 * i) / n + 0.26), h = (TALL * v) / most, live = 1 + 0.045 * Math.sin(clock * 6.3 + i * 2.1) + 0.03 * Math.sin(clock * 11 + i); place(fires, i, X(i), 0.55, Z(i), (0.42 + 0.115 * h) * (0.4 + 0.6 * up) * (up > 0.001 ? 1 : 0), h * up * live, 0.25 * Math.sin(i * 5), 0.035 * Math.sin(clock * 4 + i * 1.3), 1.57); });
    fires.instanceMatrix.needsUpdate = true; light.material.opacity = 0.34 * k; sky.material.opacity = 0.16 * k;
  } };
}

// ── forest ──
// a tall rainforest tree: a straight trunk and a crown of four smooth cushions. The same one, matt, makes the forest around (road.js)
export function tree(fine = 1) {
  const t = new Pile().add(new THREE.CylinderGeometry(0.1, 0.19, 4, 9, 1, true).translate(0, 2, 0), "#B79B82"), g = "#FFFFFF";
  const N = (n) => Math.round(n * fine); return t.add(ball(1.0, 0.62, 1.0, 0, 4.35, 0, N(14)), g).add(ball(0.72, 0.5, 0.72, 0.52, 3.85, 0.22, N(12)), "#DDEBE2").add(ball(0.66, 0.46, 0.66, -0.55, 3.95, -0.12, N(12)), "#E8F2EB").add(ball(0.6, 0.42, 0.6, 0.02, 3.7, -0.56, N(12)), "#D3E4DA").geometry();
}
// round: the count stands on a round table of this radius instead of in two clearings: the last year's stumps on the left, the peak
// year's on the right, a path between them, and a rim of trees still standing behind
function ring(R0, now, then, boards) {
  for (let s = 1.75; s > 0.9; s -= 0.02) {
    const p = []; for (let j = -12; j <= 12; j++) for (let i = -14; i <= 14; i++) { const x = (i + (j & 1) / 2) * s, z = j * s * 0.88, r = Math.hypot(x, z); if (r < (z < 0 ? R0 - 3.1 : R0 - 1.15) && boards.every(([a, b]) => Math.abs(x - a) > 1.9 || z < b - 1.15)) p.push([x, z]); }
    for (let c = -8; c < 2; c += 0.1) { const L = p.filter(([x]) => x < c - 0.85), Q = p.filter(([x]) => x > c + 0.85); if (L.length < now || Q.length < then) continue;
      return [[L, now], [Q, then]].map(([all, n]) => { const cx = all.reduce((v, q) => v + q[0], 0) / all.length, cz = all.reduce((v, q) => v + q[1], 0) / all.length; return all.sort((a, b) => Math.hypot(a[0] - cx, a[1] - cz) - Math.hypot(b[0] - cx, b[1] - cz)).slice(0, n).sort((a, b) => b[1] - a[1]); }); }
  }
  throw new Error("the stumps do not fit on the table");
}
export function forest({ env }, { then, now }, { round = 0 } = {}) {
  const group = new THREE.Group(), STEP = 1.55, R = rand(2025), cols = (n) => (n > 50 ? 10 : 6), size = (n) => [cols(n) * STEP, Math.ceil(n / cols(n)) * STEP], [wa, da] = size(now.n), [wb, db] = size(then.n), GAP = 2.4, xa = -(wa + wb + GAP) / 2 + wa / 2, xb = (wa + wb + GAP) / 2 - wb / 2, front = 7;
  const spots = (n, x) => Array.from({ length: n }, (_, i) => { const c = i % cols(n), r = Math.floor(i / cols(n)); return [x + (c - (cols(n) - 1) / 2) * STEP + (R() - 0.5) * 0.4, front - (r + 0.5) * STEP + (R() - 0.5) * 0.4, R()]; }), signs = round ? [[-0.62, 1], [0.36, 1]].map(([a]) => [Math.sin(a) * (round - 1.35), Math.cos(a) * (round - 1.35), a]) : [], near = (p) => p.map(([x, z]) => [x + (R() - 0.5) * 0.22, z + (R() - 0.5) * 0.22, R()]), rr = round ? ring(round, now.n, then.n, signs) : null, A = rr ? near(rr[0]) : spots(now.n, xa), B = rr ? near(rr[1]) : spots(then.n, xb);
  // the two clearings, their stumps (cut wood, polished), and a board with the year before each
  const soil = satin("#4A4A3A", { roughness: 0.8 }); if (!round) one(group, roundBox(wa + 1, 0.4, da + 1, 0.18, 2), soil, xa, -0.16, front - da / 2); if (!round) one(group, roundBox(wb + 1, 0.4, db + 1, 0.18, 2), soil, xb, -0.16, front - db / 2);
  const stump = new Pile().add(new THREE.CylinderGeometry(0.29, 0.36, 0.42, 18).translate(0, 0.21, 0), "#8A6848").add(new THREE.CylinderGeometry(0.285, 0.285, 0.03, 18).translate(0, 0.43, 0), "#FFD9A0").add(new THREE.TorusGeometry(0.16, 0.018, 5, 18).rotateX(Math.PI / 2).translate(0, 0.447, 0), "#C08A52").geometry(), st = many(group, stump, lit(lacquer(env, "#FFFFFF", { vertexColors: true, roughness: 0.28 }), 0.14), now.n + then.n);
  [...A, ...B].forEach(([x, z, r], i) => { place(st, i, x, 0.02, z, 0.92 + 0.16 * r, 1, r * 6); st.setColorAt(i, C.set(i < now.n ? "#FFFFFF" : "#A9B4AE")); });
  for (const [y, x, hot, at] of [[now.year, xa, true, signs[0]], [then.year, xb, false, signs[1]]]) { const b = one(group, roundBox(2.6, 0.86, 0.4, 0.13, 3), lacquer(env, hot ? "#1E7A5E" : INK), x, 0.38, front + 1.7); b.rotation.x = -0.22; if (at) { b.position.set(at[0], 0.38, at[1]); b.rotation.set(-0.22, at[2] * 0.55, 0, "YXZ"); } b.add(label(String(y), 2.1, 0.74).translateZ(0.21)); }
  const trees = many(group, tree(), lit(lacquer(env, "#FFFFFF", { vertexColors: true, roughness: 0.2 }), 0.1), now.n); A.forEach((_, i) => trees.setColorAt(i, C.set(["#2FAE7E", "#279B73", "#3CBB86"][i % 3])));
  if (round) { const n = 17, still = many(group, tree(), lit(lacquer(env, "#FFFFFF", { vertexColors: true, roughness: 0.2 }), 0.1), n); for (let i = 0; i < n; i++) { const a = -Math.PI + 0.12 + ((Math.PI - 0.24) * i) / (n - 1), r = round - 1.5 - 0.5 * (i % 2), s = 1.05 + 0.4 * R(); place(still, i, r * Math.cos(a), 0.02, r * Math.sin(a), s, s, R() * 6.28); still.setColorAt(i, C.set(["#1F7F60", "#1A7358", "#268B69"][i % 3])); } }
  return { group, half: (wa + wb + GAP) / 2, front, back: Math.max(da, db) - front, set(k) {
    // the ones in front fall first; each tips over, then is gone
    A.forEach(([x, z, r], i) => { const t0 = 0.1 + (0.72 * i) / now.n, f = clamp((k - t0) / 0.13), out = 1 - smooth(k, t0 + 0.11, t0 + 0.18), s = (0.86 + 0.25 * r) * out; place(trees, i, x, 0.02, z, s, s, r * 6, 1.5 * f * f, 2.2 + 1.9 * r); }); trees.instanceMatrix.needsUpdate = true;
  } };
}
