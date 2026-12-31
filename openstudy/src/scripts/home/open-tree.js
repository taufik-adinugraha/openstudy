// A decision tree and what it does, on a turntable (open-stage.js), for the lesson on trees (/learn/trees/). In front lies the plane with
// its points, blue and orange; behind stands the tree. Its questions are asked one after another, and each cuts one box of the plane in
// two. Then a pearl falls through the tree, a point whose colour is asked for: it lands in the box at the end of its way, which lifts.
//   opening(canvas, { data: firstTree(), still, onMove, onLost })                     the tree and the points: data/first-tree.js
import * as THREE from "three";
import { stage } from "./open-stage.js";
import { label, lit as glowing, many, one, place } from "./road-stops.js";
import { INK, clamp, lacquer, lin, mix, roundBox, satin, smooth } from "./road-look.js";
import { LESSON_COLOUR } from "../../data/lessons.js";

const LONG = 6.4, SIZE = 11.4, WIDE = 11.6, THICK = 0.36, GAP = 0.1, LEAN = 0.2, BACK = -4.9, STEP = 2.2, LOW = 3.5, HUE = LESSON_COLOUR.trees;
const calm = lin("#6FBC4C"), lively = lin("#C6FA98"), BLUE = lin("#2C7BD6"), ORANGE = lin("#F08A32"), EVEN = lin("#5E7480");
export const tint = (share, C = new THREE.Color()) => C.copy(EVEN).lerp(share > 0.5 ? ORANGE : BLUE, Math.abs(share - 0.5) ** 0.7 * 2 ** 0.7);
const over = (x) => { const c = 1.35; return x >= 1 ? 1 : 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2; };       // comes up a little too far, then settles
const UP = new THREE.Vector3(0, 1, 0);

export const stand = ({ points, nodes, leaves }) => ({ size: SIZE, rim: HUE, top: "#25525C", tilt: 0.45, long: LONG, build({ env, group }) {
  const asked = Math.max(...nodes.map((n) => n.asked)), start = (n) => 0.2 + (0.68 * (n - 1)) / asked, C = new THREE.Color();
  // ── the plane: a board that leans towards the reader, a slab for each box, a bead for each point ──
  const b = new THREE.Group(); b.position.set(0, 1.62, 2.7); b.rotation.x = LEAN; group.add(b); one(b, roundBox(WIDE + 0.7, 0.36, WIDE + 0.7, 0.16, 4), lacquer(env, "#0E2A33", { envMapIntensity: 0.9 }), 0, -0.19, 0); one(group, roundBox(8.4, 1.2, 4.6, 0.2, 3), lacquer(env, INK), 0, 0.6, 0.6);
  const at = (v) => (v - 0.5) * WIDE, slabs = leaves.map((l) => {
    const [w, d] = l.box.map(([a, z]) => (z - a) * WIDE - 2 * GAP), m = one(b, roundBox(w, THICK, d, 0.13, 4), glowing(lacquer(env, "#FFFFFF", { roughness: 0.2 }), 0.2), 0, THICK / 2, 0);
    return { l, m, w, d, lift: 0, was: -1 };
  });
  const beads = many(b, new THREE.SphereGeometry(0.15, 12, 8), glowing(lacquer(env, "#FFFFFF"), 0.3), points.length), light = [lin("#A6D4FF"), lin("#FFC68F")]; points.forEach((p, i) => beads.setColorAt(i, light[p[2]])); beads.castShadow = false;
  // ── the tree: a tablet for each question, a cube in its box's colour for each guess, on thin posts ──
  const tree = new THREE.Group(); tree.position.z = BACK; group.add(tree); const deep = Math.max(...nodes.map((n) => n.depth)), X = [], Y = nodes.map((n) => LOW + (deep - n.depth) * STEP); leaves.forEach((l, i) => { X[l.node] = (i - (leaves.length - 1) / 2) * 2.85; }); for (let k = nodes.length - 1; k >= 0; k--) if (nodes[k].asked) X[k] = (X[nodes[k].left] + X[nodes[k].right]) / 2;
  one(tree, roundBox(13.6, 0.3, 1.7, 0.14, 3), lacquer(env, "#1B444F"), 0, 0.15, 0); one(tree, roundBox(13.2, 0.07, 0.07, 0.03, 1), glowing(satin(HUE), 1), 0, 0.14, 0.86).castShadow = false;
  const metal = glowing(lacquer(env, "#CFE7E4", { roughness: 0.18 }), 0.12), bar = (r) => new THREE.CylinderGeometry(r, r, 1, 12).translate(0, 0.5, 0), arm = bar(0.085), post = bar(0.045), tablet = roundBox(3.5, 1.25, 0.6, 0.26, 4), cube = roundBox(1.15, 1.15, 1.15, 0.2, 4);
  const parts = nodes.map((n, k) => {
    const g = new THREE.Group(); g.position.set(X[k], Y[k], 0); tree.add(g); const it = { n, k, g, on: 0, arms: [] };
    if (n.asked) { it.m = one(g, tablet, glowing(lacquer(env, HUE), 0.16), 0, 0, 0); const words = label(n.says, 3.1, 0.84, "#08241C"); words.position.z = 0.312; g.add(words); for (const c of [n.left, n.right]) { const d = new THREE.Vector3(X[c] - X[k], Y[c] - Y[k], 0), a = one(tree, arm, metal, X[k], Y[k], 0); a.quaternion.setFromUnitVectors(UP, d.clone().normalize()); it.arms.push([a, d.length()]); } }
    else { it.m = one(g, cube, glowing(lacquer(env, "#FFFFFF"), 0.24), 0, 0, 0); it.m.material.color.copy(tint(n.share)); it.post = one(tree, post, metal, X[k], 0.2, 0); it.post.scale.y = Y[k] - 0.2; }
    return it;
  });
  // ── the pearl's ways, one after another: over the tree, from question to question, and in a bow to a point's place on the plane ──
  b.updateMatrix(); const FALL = 0.5, BOW = 0.8, REST = 1.5, ways = leaves.map((l, i) => {
    const [x, y] = points[l.point], stops = l.path.map((k) => new THREE.Vector3(X[k], Y[k], BACK + (nodes[k].asked ? 0.42 : 0.7))); stops.unshift(stops[0].clone().add(new THREE.Vector3(0, 2, 0)));
    return { i, l, stops, end: new THREE.Vector3(at(x), THICK + 0.62, -at(y)).applyMatrix4(b.matrix), time: (stops.length - 1) * FALL + BOW + REST };
  }).sort((a, c) => nodes[c.l.node].share - nodes[a.l.node].share || a.i - c.i), whole = ways.reduce((s, w) => s + w.time, 0);
  const pearl = one(group, new THREE.SphereGeometry(0.3, 24, 16), glowing(lacquer(env, "#FFF4C8"), 0.95), 0, 0, 0); pearl.castShadow = false;
  let before = 0, began = null, fell = -1;
  return { points: [[X[0] - 1.8, Y[0] + 1.4], [X[0] + 1.8, Y[0] + 1.4], [-6.4, LOW + (deep - 1) * STEP + 0.6], [6.4, LOW + (deep - 2) * STEP + 0.6]].map(([x, y]) => new THREE.Vector3(x, y, BACK)), set(t, clock) {
    const q = t / LONG, now = clock === 0, dt = clamp(clock - before, 0, 0.1); before = clock; const came = (n) => (n ? smooth(q, start(n) + 0.05, start(n) + 0.15) : 1);
    // where the pearl is, which nodes it has passed and which box it is in
    let passed = [], inside = -1; pearl.visible = q >= 0.97;
    if (pearl.visible) {
      if (began === null) began = clock - (now ? 1.8 : 0); let s = (clock - began) % whole, w = 0; while (s >= ways[w].time) s -= ways[w++].time; const { stops, l, i, end } = ways[w], n = stops.length - 1, k = Math.min(n, Math.floor(s / FALL)), f = s / FALL - k;
      if (k < n) { pearl.position.lerpVectors(stops[k], stops[k + 1], smooth(f, 0, 0.8)); passed = l.path.slice(0, k + (f > 0.7 ? 1 : 0)); }
      else { const u = clamp((s - n * FALL) / BOW), e = smooth(u, 0, 1); pearl.position.lerpVectors(stops[n], end, e); pearl.position.y += 7 * u * (1 - u); passed = l.path; if (u > 0.9) inside = i; }
      if (s < 0.15) pearl.scale.setScalar(Math.max(0.01, s / 0.15)); else pearl.scale.setScalar(clamp((ways[w].time - s) / 0.15, 0.01, 1));
    } else began = null;
    const ease = (v, goal, pace) => (now ? goal : goal > v ? Math.min(1, v + dt * pace) : Math.max(0, v - dt * pace));
    for (const p of parts) {
      const at0 = p.n.asked ? start(p.n.asked) : start(p.n.from) + 0.06, k = clamp((q - at0) / 0.12); p.g.visible = k > 0; p.g.scale.setScalar(Math.max(1e-3, over(k))); p.on = ease(p.on, passed.includes(p.k) ? 1 : 0, 5);
      if (p.n.asked) { p.m.material.color.copy(calm).lerp(lively, p.on); for (const [a, l] of p.arms) { const s = smooth(q, at0 + 0.03, at0 + 0.1); a.visible = s > 0; a.scale.y = Math.max(1e-3, s * l); } } else { p.post.visible = k > 0; p.g.position.z = 0.35 * p.on; }
    }
    let moved = fell !== q && q < 0.24; fell = q;
    slabs.forEach((s, i) => {
      s.lift = ease(s.lift, inside === i ? 1 : 0, 3.4); const y = 0.55 * smooth(s.lift, 0, 1); if (y !== s.was) { s.was = y; moved = true; } s.m.position.y = THICK / 2 + y;
      // before a question is asked, the boxes on both sides of its cut are one: no gap between them, one colour
      const side = ([a, z], [ca, cz]) => { const lo = at(a) + GAP * came(ca), hi = at(z) - GAP * came(cz); return [(lo + hi) / 2, hi - lo]; }, [cx, w] = side(s.l.box[0], s.l.cut[0]), [cy, d] = side(s.l.box[1], s.l.cut[1]); s.m.position.x = cx; s.m.position.z = -cy; s.m.scale.set(w / s.w, 1, d / s.d);
      let col = null; for (const k of s.l.path) { const e = came(nodes[k].from); if (!col) col = tint(nodes[k].share); else if (e > 0) col.lerp(tint(nodes[k].share, C), e); } s.m.material.color.copy(col);
    });
    if (moved || now) { points.forEach(([x, y, , l], i) => { const e = clamp((q - 0.1 * x - 0.01) / 0.1), f = 1 - (1 - e) ** 2; place(beads, i, at(x), THICK + 0.07 + slabs[l].was + 3 * (1 - f), -at(y), e > 0 ? 1 : 0); }); beads.instanceMatrix.needsUpdate = true; }
  } };
} });
export const opening = (canvas, { data, ...o }) => stage(canvas, { ...o, ...stand(data) });
