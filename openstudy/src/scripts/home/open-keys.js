// Who holds what (/rights/), as keys on a rail on a turntable (open-stage.js): one key for each kind of thing in the page's list, in the
// colour of who holds it, with its name on the plate under it.
//   opening(canvas, { data: [{ word, colour }, ...], still, onMove, onLost })       from left to right; word: one short word
import * as THREE from "three";
import { stage } from "./open-stage.js";
import { lit as glowing, label, one } from "./road-stops.js";
import { MINT, Pile, clamp, lacquer, roundBox, satin } from "./road-look.js";
import { ball, over, rod } from "./space.js";

const LONG = 3.8, SIZE = 8.8, RAIL = 6.9, APART = 3.05;

// a key that hangs from y = 0: its ring, its shaft and its teeth, 5 long
function key() {
  const k = new Pile(), R = 0.92, r = 0.24, mid = -(R - r) - 0.02, end = mid - R - 3.05;
  k.add(new THREE.TorusGeometry(R, r, 20, 56).translate(0, mid, 0)).add(new THREE.CylinderGeometry(0.2, 0.2, -end + mid - R + 0.2, 24).translate(0, (end + mid - R) / 2, 0)).add(ball(0.2, 0, end - 0.09, 0, 18));
  for (const [y, s] of [[mid - R - 0.16, 1], [mid - R - 0.48, 0.8]]) k.add(new THREE.TorusGeometry(0.22 * s + 0.06, 0.09, 12, 30).rotateX(Math.PI / 2).translate(0, y, 0));
  for (const [y, w, h] of [[end + 0.02, 0.95, 0.34], [end + 0.5, 0.62, 0.26], [end + 0.9, 0.95, 0.3]]) k.box({ x: 0.12 + w / 2, y, w, h, d: 0.26, r: 0.07, seg: 3 });
  const g = k.geometry(); g.deleteAttribute("color"); return g;
}

export const stand = (keys) => ({ size: SIZE, rim: MINT, top: "#25525C", tilt: 0.24, long: LONG, build({ env, group }) {
  const n = keys.length, X = (i) => (i - (n - 1) / 2) * APART, w = X(n - 1) + 1.75, steel = lacquer(env, "#C6D8DC", { roughness: 0.12 }), geo = key();
  // the rail, its two posts and their feet
  const rack = new Pile().add(rod([-w, RAIL, 0], [w, RAIL, 0], 0.15)); for (const s of [-1, 1]) rack.add(rod([s * w, 0.1, 0], [s * w, RAIL, 0], 0.15)).add(ball(0.24, s * w, RAIL, 0, 20)).add(new THREE.CylinderGeometry(0.72, 0.8, 0.2, 40).translate(s * w, 0.1, 0));
  for (let i = 0; i < n; i++) rack.add(new THREE.TorusGeometry(0.19, 0.065, 12, 30, Math.PI * 1.5).rotateZ(Math.PI * 0.75).rotateY(Math.PI / 2).translate(X(i), RAIL - 0.33, 0)); const rg = rack.geometry(); rg.deleteAttribute("color"); one(group, rg, steel, 0, 0, 0);
  const all = keys.map(({ word, colour }, i) => {
    const hang = new THREE.Group(); hang.position.set(X(i), RAIL - 0.44, 0); group.add(hang); one(hang, geo, glowing(lacquer(env, colour, { roughness: 0.1, metalness: 0.15 }), 0.2), 0, 0, 0);
    // the plate with its name, leaning back towards the reader
    const plate = new THREE.Group(); plate.position.set(X(i), 0.02, 2.35); plate.rotation.x = -0.62; group.add(plate); one(plate, roundBox(2.62, 0.96, 0.18, 0.08, 3), lacquer(env, "#0F2A33"), 0, 0.48, 0); one(plate, roundBox(2.62, 0.09, 0.2, 0.04, 2), glowing(satin(colour), 1), 0, 0.05, 0.02).castShadow = false;
    const name = label(word, 2.4, 0.56); name.position.set(0, 0.54, 0.105); name.renderOrder = 1; plate.add(name); return { hang, i };
  });
  return { points: [-1, 1].map((s) => new THREE.Vector3(s * (w + 0.2), RAIL + 0.3, 0)), set(t, clock) {
    const q = t / LONG; for (const { hang, i } of all) { const k = clamp((q - 0.06 - 0.12 * i) / 0.34), calm = clamp((q - 0.4 - 0.12 * i) / 0.5); hang.visible = k > 0; hang.scale.setScalar(Math.max(1e-3, over(k))); hang.rotation.z = (0.05 + 0.2 * (1 - calm)) * Math.sin(clock * 1.9 + 1.7 * i); hang.rotation.y = 0.32 + 0.24 * Math.sin(clock * 0.8 + 1.1 * i); }
  } };
} });
export const opening = (canvas, { data, ...o }) => stage(canvas, { ...o, ...stand(data) });
