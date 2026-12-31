// The four fields of the CV (/cv/) in the order they came, along one short road on a turntable (open-stage.js). The home page's car drives
// it from left to right; as it passes, the year the field began is painted on the road and its thing rises beside it:
//   physics     a nanocluster of cubic silicon carbide, the material of the doctoral work: 35 atoms in their true arrangement, trembling
//   telkom      a sensor on a mast in a field, with its solar panel, sending its readings by radio
//   quickcount  a ballot box; papers drop in and the tally on its front grows, five strokes to a bundle
//   bati        a chip; signals run along its lines into the core
//   opening(canvas, { data: [{ key, year, colour }, ...], still, onMove, onLost })       in the order of the road
// TRUE: the order, the years, the crystal's arrangement (zincblende). NOT TRUE, and the page says so: the road's lengths, which are not to scale.
import * as THREE from "three";
import { stage } from "./open-stage.js";
import { lit as glowing, label, many, one, place } from "./road-stops.js";
import { makeCar } from "./road-car.js";
import { MINT, Pile, clamp, lacquer, lin, mix, rand, roundBox, satin, smooth } from "./road-look.js";
import { ball, foot, over, rod, shine } from "./space.js";

const LONG = 5.6, SIZE = 13.2, WIDE = 2.5, EDGE = 12.1, CAR = 0.68, BIG = 1.24, BACK = [5.3, 4.4, 4.4, 5.3], STOPS = [0.232, 0.402, 0.572, 0.735], END = 0.842, START = 0.13;
const WAY = new THREE.CatmullRomCurve3([[-13.6, -2], [-12.4, 0.2], [-10.2, 3.4], [-5.6, 6.6], [0, 7.9], [5.6, 6.6], [10.2, 3.4], [12.4, 0.2], [13.6, -2]].map(([x, z]) => new THREE.Vector3(x, 0, z)), false, "catmullrom", 0.5);
const at = (s) => { const p = WAY.getPointAt(s), d = WAY.getTangentAt(s); return { p, d, a: Math.atan2(-d.z, d.x), n: new THREE.Vector3(-d.z, 0, d.x) }; };       // n points to the reader's side

// a strip that follows the road: across its width it has the outline of rows [how far from the middle, height]. Nothing of it leaves the table
function strip(rows, from = 0, to = 1, K = 150) {
  const p = [], idx = [], M = rows.length;
  for (let i = 0; i <= K; i++) { const { p: c, n } = at(mix(from, to, i / K)); for (const [off, y] of rows) { let x = c.x + n.x * off, z = c.z + n.z * off; const r = Math.hypot(x, z); if (r > EDGE) { x *= EDGE / r; z *= EDGE / r; } p.push(x, y, z); } }
  for (let i = 0; i < K; i++) for (let j = 0; j < M - 1; j++) { const a = i * M + j, b = a + M; idx.push(a, a + 1, b, b, a + 1, b + 1); }
  const g = new THREE.BufferGeometry(); g.setAttribute("position", new THREE.Float32BufferAttribute(p, 3)); g.setIndex(idx); g.computeVertexNormals(); return g;
}

// ── the four things, each about 4.4 wide and up to 5 high on its foot; each gives what moves it ──
const THING = {
  physics({ env, g, hue }) {
    // silicon at the corners and faces of a cube, carbon a quarter of the way along the diagonal: all atoms within one cube's length of a silicon atom
    const a = 1.86, K = [-1, -0.5, 0, 0.5, 1], all = K.flatMap((x) => K.flatMap((y) => K.map((z) => [x, y, z]))).filter(([x, y, z]) => Number.isInteger(x + y + z)), Si = all.filter((q) => Math.hypot(...q) < 1.01), C = all.map((q) => q.map((e) => e + 0.25)).filter((q) => Math.hypot(...q) < 0.9);
    const up = new THREE.Group(); up.position.y = 2.75; g.add(up); const turn = new THREE.Group(); turn.rotation.z = 0.24; up.add(turn); const v = (q) => q.map((e) => e * a), wire = new Pile();
    for (const s of Si) for (const c of C) if (Math.hypot(s[0] - c[0], s[1] - c[1], s[2] - c[2]) < 0.45) wire.add(rod(v(s), v(c), 0.066), "#9CCFCB"); one(turn, wire.geometry(), shine(env, 0.16), 0, 0, 0);
    const big = many(turn, ball(0.35, 0, 0, 0, 22), glowing(lacquer(env, hue), 0.16), Si.length), small = many(turn, ball(0.23, 0, 0, 0, 18), glowing(lacquer(env, "#F2F7F4"), 0.16), C.length), R = rand(3), own = [...Si, ...C].map(() => [R() * 6.3, R() * 6.3, R() * 6.3, 5 + 3 * R()]);
    one(g, new THREE.CylinderGeometry(0.07, 0.1, 1.1, 14).translate(0, 0.55, 0), lacquer(env, "#9DBFC4"), 0, 0, 0);
    const move = (m, list, from, by, clock) => { list.forEach((q, i) => { const [x, y, z] = v(q), [e, f, h, w] = own[from + i]; place(m, i, x + by * Math.sin(w * clock + e), y + by * Math.sin(w * 1.13 * clock + f), z + by * Math.sin(w * 0.91 * clock + h), 1); }); m.instanceMatrix.needsUpdate = true; };
    return (clock) => { turn.rotation.y = 0.36 + 0.22 * clock; move(big, Si, 0, 0.035, clock); move(small, C, Si.length, 0.055, clock); };
  },
  telkom({ env, g, hue }) {
    const p = new Pile(), steel = "#B9CDD2"; p.add(new THREE.CylinderGeometry(0.085, 0.12, 4.2, 18).translate(0, 2.1, 0), steel).box({ y: 2.0, z: 0.2, w: 1.05, h: 1.3, d: 0.62, r: 0.16, seg: 3, c: "#F4FAF9" }).box({ y: 2.86, z: 0.2, w: 1.2, h: 0.12, d: 0.78, r: 0.05, c: hue });
    p.add(rod([0, 4.2, 0], [0, 4.86, 0], 0.045), steel).add(rod([0, 3.62, 0], [-1.0, 3.72, 0.1], 0.055), steel).add(rod([0.44, 1.4, 0.2], [0.72, 0.14, 0.5], 0.035), "#16262C");
    one(g, p.geometry(), shine(env), 0, 0, 0); const lamp = one(g, ball(0.13, 0, 0, 0, 18), glowing(satin(hue), 1), 0, 2.42, 0.53), head = one(g, ball(0.17, 0, 0, 0, 20), glowing(satin(hue), 1), 0, 4.95, 0); lamp.castShadow = head.castShadow = false;
    // the solar panel, turned up to the sky
    const s = new Pile().box({ w: 1.55, h: 0.09, d: 1.15, r: 0.04, c: "#E3ECEE" }); for (let i = 0; i < 3; i++) for (let j = 0; j < 2; j++) s.box({ x: (i - 1) * 0.49, z: (j - 0.5) * 0.52, y: 0.05, w: 0.45, h: 0.07, d: 0.48, r: 0.025, seg: 1, c: "#2456B8" }); const sun = one(g, s.geometry(), shine(env, 0.12), -1.25, 3.74, 0.12); sun.rotation.set(0.72, 0, 0.12);
    // young plants, two short rows
    const leaf = new Pile(); for (let k = 0; k < 5; k++) leaf.add(new THREE.SphereGeometry(1, 10, 8).scale(0.09, 0.3, 0.035).translate(0, 0.3, 0).rotateZ(0.66).rotateY(k * 1.257), k % 2 ? "#58C98E" : "#7BDDA6"); const plants = [[-1.5, 0.95], [-0.75, 1.35], [0.85, 1.4], [1.55, 0.9], [1.65, -0.35], [-1.7, -0.3]], m = many(g, leaf.geometry(), shine(env, 0.2, { roughness: 0.36, side: THREE.DoubleSide }), plants.length); plants.forEach(([x, z], i) => place(m, i, x, 0, z, 1.05, 1.1, i));
    // its message: rings that leave the aerial and thin out
    const rings = [0, 1, 2].map(() => { const r = one(g, new THREE.TorusGeometry(1, 0.035, 8, 90).rotateX(Math.PI / 2), new THREE.MeshBasicMaterial({ color: lin(hue), transparent: true, depthWrite: false, toneMapped: false }), 0, 4.95, 0); r.castShadow = r.receiveShadow = false; return r; });
    return (clock) => { rings.forEach((r, i) => { const k = (clock / 2.7 + i / 3 + 0.14) % 1, w = 0.25 + 1.75 * k; r.scale.set(w, 1, w); r.material.opacity = 0.95 * (1 - k) ** 1.4 * smooth(k, 0, 0.12); }); const b = 0.72 + 0.28 * Math.cos((clock / 2.7) * 6 * Math.PI); lamp.scale.setScalar(b); head.scale.setScalar(0.8 + 0.2 * b); };
  },
  quickcount({ env, g, hue }) {
    const W = 3.2, H = 2.5, D = 2.3, T = 0.34; one(g, roundBox(W, H, D, 0.2, 4), glowing(lacquer(env, hue), 0.1), 0, H / 2, 0); one(g, roundBox(W + 0.22, T, D + 0.22, 0.14, 4), lacquer(env, "#F4FAF9", { roughness: 0.2 }), 0, H + T / 2 - 0.04, 0);
    one(g, roundBox(1.75, 0.07, 0.3, 0.03, 2), satin("#0B1F27"), 0, H + T - 0.055, 0).castShadow = false; const lock = one(g, roundBox(0.42, 0.42, 0.2, 0.08, 3), lacquer(env, "#F3B63E"), 0, H - 0.1, D / 2 + 0.12); lock.castShadow = false;
    // the tally on its front: four strokes and one across them, three times
    one(g, roundBox(2.72, 1.42, 0.12, 0.09, 3), lacquer(env, "#FFF8EC", { roughness: 0.24 }), 0, 1.06, D / 2 + 0.02).castShadow = false; const N = 15, bar = many(g, roundBox(0.075, 0.86, 0.06, 0.028, 2), satin("#17343D"), N, false), X = (i) => (Math.floor(i / 5) - 1) * 0.86 + ((i % 5) - 1.5) * 0.17;
    const sheet = new Pile().box({ y: -0.55, w: 1.3, h: 1.1, d: 0.035, r: 0.015, seg: 1, c: "#FFFFFF" }); for (const [y, w] of [[0.3, 0.8], [0.08, 0.92], [-0.14, 0.62]]) sheet.box({ x: (w - 0.92) / 2, y, z: 0.02, w, h: 0.07, d: 0.02, r: 0.008, seg: 1, c: "#8FA6AC" }); const paper = [0, 1].map(() => { const h = new THREE.Group(); g.add(h); one(h, sheet.geometry(), shine(env, 0.25, { clearcoat: 0.3 }), 0, 0, 0); return h; });
    const PACE = 1.05; let was = -1;
    return (clock) => {
      const c = clock / PACE + 7.42; paper.forEach((o, i) => { const k = ((c + i) % 2) / 2, y = mix(H + 3.0, H - 0.75, k ** 1.7); o.position.set(0, y, 0); o.rotation.set(0.1 * Math.sin(5 * k + i) * (1 - k), 0.5 * (1 - k) ** 2 * (i ? -1 : 1), 0.2 * Math.sin(6 * k) * (1 - k)); o.scale.setScalar(Math.max(1e-3, smooth(k, 0, 0.16))); o.visible = k < 0.985; });
      const n = Math.floor(c) % (N + 3); if (n === was) return; was = n; for (let i = 0; i < N; i++) { const on = i < n ? 1 : 1e-3, across = i % 5 === 4; place(bar, i, across ? (Math.floor(i / 5) - 1) * 0.86 : X(i), 1.06, D / 2 + 0.1, on, on * (across ? 1.02 : 1), 0, across ? 0.98 : 0, across ? Math.PI / 2 : 0); } bar.instanceMatrix.needsUpdate = true;
    };
  },
  bati({ env, g, hue }) {
    const b = new THREE.Group(), S = 3.7; b.position.set(0, 0.16, 0.35); b.rotation.x = -0.24; g.add(b); const mid = S / 2 + 0.34;
    one(b, roundBox(S, S, 0.42, 0.2, 4), lacquer(env, "#12303B", { envMapIntensity: 1.05 }), 0, mid, 0); const pins = new Pile(), gold = "#F3B63E"; for (let i = 0; i < 7; i++) { const u = (i - 3) * 0.46; for (const s of [-1, 1]) pins.box({ x: s * (S / 2 + 0.13), y: mid + u - 0.1, w: 0.42, h: 0.2, d: 0.16, r: 0.05, c: gold }).box({ x: u, y: mid + s * (S / 2 + 0.13) - 0.21, w: 0.2, h: 0.42, d: 0.16, r: 0.05, c: gold }); } one(b, pins.geometry(), shine(env, 0.12), 0, 0, 0);
    // the lines: from a pin straight in, then aslant to the core
    const line = new Pile(), paths = [], q = 0.84; for (let side = 0; side < 4; side++) for (const i of [-2, -1, 0, 1, 2]) { const u = i * 0.46, w = i * 0.3, turn = ([x, y]) => (side === 0 ? [x, y] : side === 1 ? [-y, x] : side === 2 ? [-x, -y] : [y, -x]); const P = [[S / 2 - 0.12, u], [q + 0.42 + Math.abs(u - w), u], [q + 0.42, w], [q - 0.05, w]].map(turn).map(([x, y]) => [x, y + mid, 0.235]); paths.push(P); for (let k = 0; k < 3; k++) if (Math.hypot(P[k + 1][0] - P[k][0], P[k + 1][1] - P[k][1]) > 0.02) line.add(rod(P[k], P[k + 1], 0.03), hue); }
    one(b, line.geometry(), shine(env, 0.34), 0, 0, 0).castShadow = false; const core = glowing(lacquer(env, hue), 0.22); one(b, roundBox(2 * q, 2 * q, 0.34, 0.17, 4), core, 0, mid, 0.26);
    // a star with four points on the core
    const star = new THREE.Shape(), r0 = 0.58; star.moveTo(0, r0); for (const [x, y] of [[r0, 0], [0, -r0], [-r0, 0], [0, r0]]) star.quadraticCurveTo(0, 0, x, y); const sg = new THREE.ExtrudeGeometry(star, { depth: 0.05, bevelEnabled: true, bevelSize: 0.035, bevelThickness: 0.035, bevelSegments: 3, curveSegments: 14 }), s = one(b, sg, glowing(lacquer(env, "#FFFFFF"), 0.4), 0, mid, 0.43); s.castShadow = false;
    const dots = many(b, ball(0.085, 0, 0, 0, 12), new THREE.MeshBasicMaterial({ color: lin("#F1ECFF"), toneMapped: false }), paths.length, false), R = rand(11), off = paths.map(() => R()), len = paths.map((P) => P.slice(1).map((e, k) => Math.hypot(e[0] - P[k][0], e[1] - P[k][1])));
    return (clock) => { paths.forEach((P, i) => { const k = (clock / 2.4 + off[i]) % 1, L = len[i], whole = L[0] + L[1] + L[2]; let d = clamp(k / 0.62) * whole, j = 0; while (j < 2 && d > L[j]) d -= L[j++]; const f = L[j] ? d / L[j] : 0, on = k < 0.62 ? 1 : 1e-3; place(dots, i, mix(P[j][0], P[j + 1][0], f), mix(P[j][1], P[j + 1][1], f), 0.27, on); }); dots.instanceMatrix.needsUpdate = true; const p = 1 + 0.05 * Math.sin(clock * 2.6); s.scale.set(p, p, 1); };
  },
};

export const stand = (fields) => ({ size: SIZE, rim: MINT, top: "#25525C", tilt: 0.34, long: LONG, build({ env, flare, group }) {
  // the road: a dark strip with round shoulders, white edges and dashes, and a line of light along its near side in the colour of each field
  const h = WIDE / 2, y = 0.13; one(group, strip([[-h, 0], [-h, y - 0.06], [-h + 0.05, y], [h - 0.05, y], [h, y - 0.06], [h, 0]]), satin("#16323B", { roughness: 0.42, envMap: env, envMapIntensity: 0.5 }), 0, 0, 0).castShadow = false;
  const paint = new Pile(), flat = (off, w, a, b, k) => strip([[off - w / 2, y + 0.012], [off + w / 2, y + 0.012]], a, b, k); for (const s of [-1, 1]) paint.add(flat(s * (h - 0.2), 0.07, 0, 1, 150), "#CFE4E2"); const gap = 0.056; for (let s = 0.02; s < 0.985; s += 0.034) if (!STOPS.some((c) => Math.abs(c - s - 0.009) < gap)) paint.add(flat(0, 0.1, s, s + 0.018, 6), "#CFE4E2"); one(group, paint.geometry(), glowing(satin("#FFFFFF", { vertexColors: true }), 0.5), 0, 0, 0).castShadow = false;
  const cuts = [0, ...STOPS.slice(1).map((s, i) => (s + STOPS[i]) / 2), 1], lines = fields.map(({ colour }, i) => { const g = strip([[h + 0.05, 0.02], [h + 0.16, 0.05], [h + 0.27, 0.02]], cuts[i], cuts[i + 1], 60), m = one(group, g, glowing(satin(colour), 1.15), 0, 0, 0); m.castShadow = false; return m; });
  const things = fields.map(({ key, year, colour }, i) => {
    const { p, a } = at(STOPS[i]), g = new THREE.Group(); g.position.set(p.x * 1.02, 0, p.z - BACK[i]); g.rotation.y = a * 0.55; group.add(g); g.scale.setScalar(BIG); foot(env, g, 2.1, colour); const up = new THREE.Group(); up.position.y = 0.22; g.add(up);
    const t = label(String(year), 2.9, 1.06), lie = new THREE.Group(); lie.position.set(p.x, y + 0.02, p.z); lie.rotation.y = a; t.rotation.x = -Math.PI / 2; t.scale.y = 1.62; t.renderOrder = 1; lie.add(t); group.add(lie); return { up, t, go: THING[key]({ env, g: up, hue: colour }), s: STOPS[i] };
  });
  const car = makeCar({ env, flare }); car.group.scale.setScalar(CAR); group.add(car.group); const whole = WAY.getLength();
  const points = things.flatMap(({ up }) => { const { x, z } = up.parent.position; return [[x - 2, 6.6, z], [x + 2, 6.6, z]]; }).map((p) => new THREE.Vector3(...p));
  return { points, set(t, clock, { yaw, eye }) {
    const q = t / LONG, e = clamp(q / 0.86), go = mix(START, END, 0.55 * e * e * (3 - 2 * e) + 0.45 * e);
    const { p, a } = at(go); car.group.position.set(p.x, y, p.z); car.group.rotation.y = a; car.set({ roll: ((go - START) * whole) / CAR, gauge: 0, lamps: 0.7, spill: 0.3, glow: 1.4, face: eye, turn: yaw });
    lines.forEach((m, i) => { const k = clamp((go - cuts[i]) / (cuts[i + 1] - cuts[i])); m.geometry.setDrawRange(0, q >= 1 ? Infinity : 12 * Math.round(60 * k)); m.visible = q >= 1 || k > 0; });
    things.forEach(({ up, t: year, go: play, s: c }) => { const k = clamp((go - c + 0.05) / 0.13); up.visible = k > 0; up.scale.setScalar(Math.max(1e-3, over(q >= 1 ? 1 : k))); year.material.opacity = 0.94 * (q >= 1 ? 1 : smooth(go, c + 0.02, c + 0.07)); play(clock); });
  } };
} });
export const opening = (canvas, { data, ...o }) => stage(canvas, { ...o, ...stand(data) });
