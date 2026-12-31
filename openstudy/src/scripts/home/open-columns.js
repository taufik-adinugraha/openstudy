// The growth of the economy on a turntable (open-stage.js): a polished column for each year, as tall as that year's growth, on a step
// from which a year of falling output hangs down in red. The line of light runs at the five percent that the study asks about.
//   opening(canvas, { data: [[year, growth in percent], ...], still, onMove, onLost })
import * as THREE from "three";
import { stage } from "./open-stage.js";
import { label, lit as glowing, one } from "./road-stops.js";
import { MINT, lacquer, roundBox, satin, smooth } from "./road-look.js";

const LONG = 3.8, FIVE = 5, WIDE = 21.6, TALL = 7.2;

export const stand = (years) => ({ size: 12.7, rim: "#4AA8FF", top: "#24435C", tilt: 0.24, long: LONG, build({ env, group }) {
  const n = years.length, step = Math.min(1.45, WIDE / n), w = step * 0.7, up = TALL / Math.max(...years.map((y) => y[1])), foot = Math.max(0, -Math.min(...years.map((y) => y[1]))) * up + 0.8, X = (i) => (i - (n - 1) / 2) * step, half = (n * step) / 2;
  one(group, roundBox(n * step + 0.9, foot, 2.7, 0.18, 3), lacquer(env, "#15364C", { roughness: 0.2 }), 0, foot / 2, -0.8);        // its front face is at z = 0.55
  const blue = lacquer(env, "#3E8FE6"), last = lacquer(env, "#8FCBFF"), red = lacquer(env, "#FF5F4C"), cols = years.map(([y, v], i) => {
    const h = Math.max(0.08, Math.abs(v) * up), fall = v < 0, m = one(group, roundBox(w, h, fall ? 0.5 : w, Math.min(0.12, h / 2.2), 3).translate(0, fall ? -h / 2 : h / 2, 0), glowing(fall ? red : i === n - 1 ? last : blue, 0.16), X(i), fall ? foot - 0.02 : foot - 0.01, fall ? 0.72 : -0.12);
    const l = label(String(y), step * 0.88, step * 0.32, i === n - 1 ? "#FFFFFF" : "#BFD3DD"); l.position.set(X(i), foot - 0.42, fall ? 0.985 : 0.565); group.add(l); return m;
  });
  const line = one(group, new THREE.CylinderGeometry(0.045, 0.045, 2 * half + 0.3, 14).rotateZ(Math.PI / 2), glowing(satin(MINT), 1.1), 0, foot + FIVE * up, w / 2 + 0.02), five = label(`${FIVE}%`, 1.3, 0.62, "#7FF0DC"); line.castShadow = false; five.position.set(half + 0.35, foot + FIVE * up + 0.52, w / 2 + 0.05); group.add(five);
  return { points: [-1, 1].map((s) => new THREE.Vector3(s * half, foot + TALL, 0)), set(t) {
    const k = t / LONG; cols.forEach((m, i) => { const a = (0.7 * i) / n; m.scale.y = Math.max(1e-3, smooth(k, a, a + 0.24)); }); const s = smooth(k, 0.72, 1); line.scale.x = Math.max(1e-3, s); five.material.opacity = smooth(k, 0.9, 1);
  } };
} });
export const opening = (canvas, { data, ...o }) => stage(canvas, { ...o, ...stand(data) });
