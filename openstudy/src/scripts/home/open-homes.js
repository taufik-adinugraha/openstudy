// Light at night on a turntable (open-stage.js): a hundred small homes, each about one percent of the people. The windows light up in
// those that stand where the satellite sees light at night; the ones where it sees none stay dark, in front. The palms and the lamps are
// only there to look at.
//   opening(canvas, { data: { lit, dark }, still, onMove, onLost })
import * as THREE from "three";
import { stage } from "./open-stage.js";
import { lit as glowing, many, palm, place } from "./road-stops.js";
import { AMBER, Pile, lacquer, lin, rand, satin, smooth } from "./road-look.js";

const LONG = 4.4, ROW = 20, STEP = 1.06, DEEP = 2.7, PALMS = [[-6.6, -9.4, 0.72, 2.6], [-1.9, -10.4, 0.84, 1.2], [2.6, -10.3, 0.7, 0.2], [7.4, -9.0, 0.78, 5.6]], LAMPS = [-5.8, -3.1, -0.4, 2.3];
const bare = (pile) => { const g = pile.geometry(); g.deleteAttribute("color"); return g; };

export const stand = ({ lit, dark }) => ({ size: 12.9, rim: AMBER, top: "#2B4F5C", tilt: 0.34, long: LONG, build({ env, flare, group }) {
  const n = lit + dark, R = rand(2025), C = new THREE.Color(), X = (i) => ((i % ROW) - (ROW - 1) / 2) * STEP + (i % ROW < ROW / 2 ? -0.3 : 0.3), Z = (i) => (Math.floor(i / ROW) - 2) * DEEP + 0.9;       // five rows of twenty, a street down the middle
  const walls = many(group, bare(new Pile().box({ w: 0.86, h: 1.12, d: 0.92, r: 0.08, seg: 2 })), lacquer(env, "#FFFFFF", { roughness: 0.3, envMapIntensity: 0.75 }), n);
  const roofs = many(group, bare(new Pile().box({ y: 1.07, w: 1.02, h: 0.52, d: 1.12, r: 0.1, seg: 2, top: [0.14, 0.5] })), lacquer(env, "#FFFFFF", { roughness: 0.24, envMapIntensity: 0.9 }), n);
  const pane = new Pile(); for (const x of [-0.19, 0.19]) for (const z of [0.455, -0.455]) pane.box({ x, y: 0.36, z, w: 0.25, h: 0.5, d: 0.05, r: 0.03, seg: 1 }); for (const x of [-0.425, 0.425]) pane.box({ x, y: 0.36, z: 0, w: 0.05, h: 0.5, d: 0.4, r: 0.03, seg: 1 });
  const panes = many(group, bare(pane), glowing(satin("#FFFFFF", { roughness: 0.25 }), 1.15), n, false), OFF = lin("#16323A"), ON = ["#FFB545", "#FFC667", "#FFA636"].map(lin), when = [];
  for (let i = 0; i < n; i++) {
    const a = (R() - 0.5) * 0.16, on = i < lit; for (const m of [walls, roofs, panes]) place(m, i, X(i), 0.01, Z(i), 1, 1, a); when.push(on ? 0.86 * R() : 9);
    walls.setColorAt(i, C.set(on ? "#F7F1E6" : "#6C8993")); roofs.setColorAt(i, C.set(on ? ["#D98B68", "#CF7E5C", "#E09B78"][Math.floor(3 * R())] : "#46636D")); panes.setColorAt(i, OFF);
  }
  // the light of the town on the ground, over the homes that are lit
  const pool = new THREE.Mesh(new THREE.PlaneGeometry(26, 17).rotateX(-Math.PI / 2), new THREE.MeshBasicMaterial({ map: flare, color: lin("#FF9E3C"), transparent: true, opacity: 0, depthWrite: false, blending: THREE.AdditiveBlending })); pool.position.set(0, 0.05, -1.2); group.add(pool);
  const poles = many(group, new THREE.CylinderGeometry(0.035, 0.05, 2.3, 10).translate(0, 1.15, 0), satin("#4E808B", { roughness: 0.35 }), LAMPS.length), balls = many(group, new THREE.SphereGeometry(0.16, 20, 14).translate(0, 2.35, 0), new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: 0.1, emissive: lin("#FFC873"), emissiveIntensity: 1.5 }), LAMPS.length, false);
  LAMPS.forEach((z, i) => { place(poles, i, 0, 0, z, 1); place(balls, i, 0, 0, z, 1); });
  const palms = many(group, palm(), lacquer(env, "#FFFFFF", { vertexColors: true, roughness: 0.3, envMapIntensity: 0.7, side: THREE.DoubleSide }), PALMS.length); PALMS.forEach(([x, z, s, a], i) => place(palms, i, x, 0, z, s, s, a));
  return { points: PALMS.map(([x, z, s]) => new THREE.Vector3(x, 7.6 * s, z)), set(t) {
    const k = t / LONG; for (let i = 0; i < lit; i++) panes.setColorAt(i, C.copy(OFF).lerp(ON[i % 3], smooth(k, 0.06 + when[i], 0.12 + when[i]))); panes.instanceColor.needsUpdate = true; pool.material.opacity = 0.34 * smooth(k, 0.05, 1);
  } };
} });
export const opening = (canvas, { data, ...o }) => stage(canvas, { ...o, ...stand(data) });
