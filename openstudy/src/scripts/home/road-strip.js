// A road on a turntable: a smooth way through points on the ground, and strips that follow it (open-path.js, open-fork.js).
//   const { at, strip, curve } = way([[x, z], ...], edge)       nothing of a strip leaves the circle of radius edge
//   at(s)                       s from 0 to 1 along the way: { p: the place, d: its direction, a: the turn of a thing that faces along it, n: across it }
//   strip(rows, from, to, K)    a surface with the outline rows, each [how far from the middle, height], from one place on the way to another
import * as THREE from "three";
import { mix } from "./road-look.js";

export function way(points, edge = Infinity) {
  const curve = new THREE.CatmullRomCurve3(points.map(([x, z]) => new THREE.Vector3(x, 0, z)), false, "catmullrom", 0.5);
  const at = (s) => { const p = curve.getPointAt(s), d = curve.getTangentAt(s); return { p, d, a: Math.atan2(-d.z, d.x), n: new THREE.Vector3(-d.z, 0, d.x) }; };       // for a way from left to right, n points to the reader's side
  function strip(rows, from = 0, to = 1, K = 150) {
    const p = [], idx = [], M = rows.length;
    for (let i = 0; i <= K; i++) { const { p: c, n } = at(mix(from, to, i / K)); for (const [off, y] of rows) { let x = c.x + n.x * off, z = c.z + n.z * off; const r = Math.hypot(x, z); if (r > edge) { x *= edge / r; z *= edge / r; } p.push(x, y, z); } }
    for (let i = 0; i < K; i++) for (let j = 0; j < M - 1; j++) { const a = i * M + j, b = a + M; idx.push(a, a + 1, b, b, a + 1, b + 1); }
    const g = new THREE.BufferGeometry(); g.setAttribute("position", new THREE.Float32BufferAttribute(p, 3)); g.setIndex(idx); g.computeVertexNormals(); return g;
  }
  return { at, strip, curve };
}
