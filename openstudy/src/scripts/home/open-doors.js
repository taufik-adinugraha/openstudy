// The ways to contribute (/contribute/), as doors on a turntable (open-stage.js): one for each way in the page's list (data/paths.js).
// The doors of the ways that are open swing wide and light falls out of them; the ones to ask about first stay ajar. Every path of light
// leads to the site's mark in the middle.
//   opening(canvas, { data: [{ colour, open }, ...], still, onMove, onLost })       from left to right
import * as THREE from "three";
import { stage } from "./open-stage.js";
import { lit as glowing, one } from "./road-stops.js";
import { MINT, Pile, clamp, lacquer, lin, mix, roundBox, satin, smooth } from "./road-look.js";
import { ball, foot, rod, shine } from "./space.js";

const LONG = 4.4, SIZE = 13.2, FAR = 10.3, BACK = 2.0, W = 2.6, H = 5.1, WIDE = 1.95, AJAR = 0.5;
// the site's mark (layouts/Page.astro), its middle at 0, 1 for ten of its own units
const MARK = [[11.6, 9.6], [6.2, 12.7], [6.2, 19.3], [11.6, 22.4], [20.4, 9.6], [25.8, 12.7], [25.8, 19.3], [20.4, 22.4]].map(([x, y]) => [(x - 16) / 10, (16 - y) / 10, 0]);

// a path of light on the table, from z = 0 (width a) to z = l (width b), fading as it goes
function beam(a, b, l, colour, k) {
  const g = new THREE.BufferGeometry(), c = lin(colour), p = [], col = [], idx = [], N = 14; for (let i = 0; i <= N; i++) { const t = i / N, w = mix(a, b, t) / 2, f = k * (1 - t) ** 1.25; for (const [x, e] of [[-w, 0], [-w * 0.72, 1], [w * 0.72, 1], [w, 0]]) { p.push(x, 0, t * l); col.push(c.r, c.g, c.b, f * e); } if (i < N) for (let j = 0; j < 3; j++) { const q = 4 * i + j; idx.push(q, q + 4, q + 1, q + 1, q + 4, q + 5); } }
  g.setAttribute("position", new THREE.Float32BufferAttribute(p, 3)); g.setAttribute("color", new THREE.Float32BufferAttribute(col, 4)); g.setIndex(idx); return g;
}

export const stand = (doors) => ({ size: SIZE, rim: MINT, top: "#25525C", tilt: 0.36, long: LONG, build({ env, group }) {
  const n = doors.length, step = Math.min(0.47, 2.35 / Math.max(1, n - 1)), frame = lacquer(env, "#E9F3F2", { roughness: 0.2 }), gold = lacquer(env, "#F3B63E");
  const post = new Pile(); for (const s of [-1, 1]) post.box({ x: s * (W / 2 + 0.2), w: 0.36, h: H + 0.28, d: 0.6, r: 0.09, seg: 3 }); post.box({ y: H + 0.08, w: W + 0.94, h: 0.4, d: 0.7, r: 0.1, seg: 3 }).box({ y: 0, w: W + 0.7, h: 0.12, d: 0.8, r: 0.05 }); const frames = post.geometry(); frames.deleteAttribute("color");
  const all = doors.map(({ colour, open }, i) => {       // the doors on the left have their hinges on the left, those on the right on the right
    const a = (i - (n - 1) / 2) * step, e = i < n / 2 ? 1 : -1, g = new THREE.Group(); g.position.set(FAR * Math.sin(a), 0, BACK - FAR * Math.cos(a)); g.rotation.y = -a; group.add(g); one(g, frames, frame, 0, 0, 0);
    const pale = "#" + lin(colour).lerp(lin("#FFFFFF"), 0.55).getHexString(), room = one(g, new THREE.PlaneGeometry(W + 0.1, H).translate(0, H / 2 + 0.06, -0.12), new THREE.MeshBasicMaterial({ color: lin(pale), toneMapped: false }), 0, 0, 0); room.castShadow = false;       // the light behind the door
    const leaf = new THREE.Group(); leaf.position.set(-e * W / 2, 0.12, 0.08); g.add(leaf); one(leaf, roundBox(W - 0.04, H - 0.1, 0.2, 0.07, 3), glowing(lacquer(env, colour), 0.14), e * W / 2, H / 2, 0);
    const panels = new Pile(); for (const f of [-1, 1]) for (const [y, h] of [[0.45, 1.55], [2.35, 2.25]]) panels.box({ x: e * W / 2, y, z: f * 0.1, w: W - 0.8, h, d: 0.09, r: 0.04, seg: 2 }); const pg = panels.geometry(); pg.deleteAttribute("color"); one(leaf, pg, glowing(lacquer(env, colour, { roughness: 0.1 }), 0.24), 0, 0, 0).castShadow = false;
    const knob = new Pile().add(ball(0.17, e * (W - 0.36), 2.15, 0.26, 18)).add(ball(0.17, e * (W - 0.36), 2.15, -0.26, 18)).geometry(); knob.deleteAttribute("color"); one(leaf, knob, gold, 0, 0, 0).castShadow = false;
    const m = new THREE.MeshBasicMaterial({ vertexColors: true, transparent: true, depthWrite: false, toneMapped: false }), ray = new THREE.Mesh(open ? beam(W, 1.5, FAR - 3.4, pale, 0.62) : beam(0.7, 1.7, 3.6, pale, 0.42), m); ray.position.set(open ? 0 : e * (W / 2 - 0.3), 0.03, 0.4); g.add(ray);
    return { leaf, ray, room, wide: e * (open ? WIDE : AJAR), i };
  });
  // the mark in the middle
  const mid = new THREE.Group(); mid.position.set(0, 0, BACK + 0.9); group.add(mid); foot(env, mid, 2.2, MINT); const mark = new THREE.Group(); mark.position.y = 1.98; mark.scale.setScalar(1.9); mid.add(mark); const line = new Pile(); MARK.forEach((p, i) => { line.add(ball(0.155, ...p, 18), MINT); if (i) line.add(rod(MARK[i - 1], p, 0.155), MINT); }); one(mark, line.geometry(), shine(env, 0.22), 0, 0, 0);
  const points = [0, n - 1].flatMap((i) => { const a = (i - (n - 1) / 2) * step; return [[FAR * Math.sin(a), H + 0.6, BACK - FAR * Math.cos(a)]]; }).concat([[0, H + 0.6, BACK - FAR]]).map((p) => new THREE.Vector3(...p));
  return { points, set(t, clock) {
    const q = t / LONG; for (const { leaf, ray, room, wide, i } of all) { const k = smooth(q, 0.05 + 0.1 * i, 0.4 + 0.1 * i); leaf.rotation.y = -wide * k * (1 + 0.012 * Math.sin(clock * 1.1 + i)); ray.scale.z = Math.max(1e-3, k); ray.material.opacity = k * (0.9 + 0.1 * Math.sin(clock * 1.4 + 1.3 * i)); room.visible = k > 0.01; }
    mark.rotation.y = 0.5 * Math.sin(clock * 0.7); mark.position.y = 1.98 + 0.05 * Math.sin(clock * 1.3); const up = clamp((q - 0.25) / 0.4); mark.scale.setScalar(Math.max(1e-3, 1.9 * smooth(up, 0, 1)));
  } };
} });
export const opening = (canvas, { data, ...o }) => stage(canvas, { ...o, ...stand(data) });
