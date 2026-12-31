// The checks of all the studies as an abacus on a turntable (open-stage.js), for the page on how results are checked (/standards/). A rod
// for each study, a bead for each check, in the colour of how it came out. They slide in from the right, study after study.
// Where each bead stands is in data/abacus.js.
//   const o = opening(canvas, { data: { names, counts, colours }, still, onMove, onLost });
//   o.pick(k)    only the beads of this outcome stay lit; o.pick(-1) lights them all
// names: of the studies; counts: a study's checks by outcome; colours: of the outcomes.
import * as THREE from "three";
import { stage } from "./open-stage.js";
import { lit as glowing, many, one, place } from "./road-stops.js";
import { MINT, clamp, lacquer, lin, roundBox, satin, smooth } from "./road-look.js";
import { EDGE, PANEL, abacus } from "../../data/abacus.js";

const LONG = 5.0, OFF = lin("#24424B"), DEEP = 1.5;
// a study's name on the board, its end at the rod
function words(text, w, h) {
  const c = document.createElement("canvas"); c.width = 640; c.height = Math.round((640 * h) / w); const x = c.getContext("2d");
  x.fillStyle = "#E6F3F1"; x.font = `600 ${Math.round(c.height * 0.66)}px "IBM Plex Sans", "Helvetica Neue", Arial, sans-serif`; x.textAlign = "right"; x.textBaseline = "middle"; x.fillText(text, 636, c.height * 0.53, 632);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ map: t, transparent: true, depthWrite: false }));
}
export const stand = ({ names, counts, colours }) => { const A = abacus(counts), picked = { k: -1, now: false }; return { size: A.size, rim: MINT, top: "#25525C", tilt: 0.2, long: LONG, pick(k, now) { picked.k = k; picked.now = now; }, build({ env, group }) {
  const { W, H, left, right, pitch, r, rows } = A, C = new THREE.Color(), g = new THREE.Group(); g.rotation.x = -0.07; g.position.y = 0.05; group.add(g);
  // the frame: two bars, the board with the names, the end post and the feet
  const wood = lacquer(env, "#1B444F", { envMapIntensity: 1.05 }), bar = roundBox(W, EDGE, DEEP, 0.22, 4), mid = left - PANEL / 2;
  one(g, bar, wood, 0, EDGE / 2, 0); one(g, bar, wood, 0, H - EDGE / 2, 0); one(g, roundBox(EDGE, H, DEEP, 0.22, 4), wood, right + EDGE / 2, H / 2, 0);
  one(g, roundBox(PANEL, H, DEEP * 0.82, 0.24, 4), lacquer(env, "#12323B", { roughness: 0.2, envMapIntensity: 0.7 }), mid, H / 2, 0);
  for (const s of [-1, 1]) one(g, roundBox(1.5, 0.34, 3.2, 0.15, 3), wood, s * (W / 2 - 1.5), 0.12, 0);
  const light = one(g, roundBox(right - left, 0.07, 0.07, 0.03, 1), glowing(satin(MINT), 0.9), (left + right) / 2, H - EDGE - 0.02, DEEP / 2 - 0.12); light.castShadow = false;
  const rods = many(g, new THREE.CylinderGeometry(0.075, 0.075, right - left + 0.3, 14).rotateZ(Math.PI / 2), lacquer(env, "#9DBFC4", { roughness: 0.18 }), rows.length); rows.forEach((row, i) => place(rods, i, (left + right) / 2, row.y, 0, 1));
  names.forEach((t, i) => { const m = words(t, PANEL - 0.7, 1.12); m.position.set(mid + 0.02, rows[i].y, DEEP * 0.41 + 0.012); g.add(m); });
  // a bead: two cones with round shoulders, the hole along the rod
  const h = pitch * 0.485, bead = new THREE.LatheGeometry([[0.08, -h], [0.5 * r, -h], [0.62 * r, -0.93 * h], [0.95 * r, -0.24 * h], [r, -0.08 * h], [r, 0.08 * h], [0.95 * r, 0.24 * h], [0.62 * r, 0.93 * h], [0.5 * r, h], [0.08, h]].map(([x, y]) => new THREE.Vector2(x, y)), 36).rotateZ(-Math.PI / 2);
  const all = rows.flatMap((row, i) => row.beads.map((b, j) => ({ ...b, y: row.y, i, j, from: right - 0.2 - pitch / 2 - (row.beads.length - 1 - j) * pitch, on: 1 }))), beads = many(g, bead, glowing(lacquer(env, "#FFFFFF"), 0.12), all.length), tint = colours.map(lin), n = rows.length, most = Math.max(...rows.map((x) => x.beads.length));
  let was = -1, before = 0;
  const act = { points: [[-W / 2, H, 0], [W / 2, H, 0]].map((p) => new THREE.Vector3(...p)), set(t, clock) {
    const q = t / LONG, dt = clamp(clock - before, 0, 0.1); before = clock; let moving = q !== was; was = q;
    for (const b of all) { const goal = picked.k < 0 || picked.k === b.o ? 1 : 0; if (b.on !== goal) { moving = true; b.on = picked.now ? goal : goal > b.on ? Math.min(1, b.on + dt * 3) : Math.max(0, b.on - dt * 3); } }
    if (!moving) return;
    all.forEach((b, k) => { const a = 0.04 + (0.3 * b.i) / n + (0.42 * b.j) / most, s = smooth(q, a, a + 0.2), e = smooth(b.on, 0, 1); place(beads, k, b.from + (b.x - b.from) * s, b.y, 0, 1); beads.setColorAt(k, C.copy(OFF).lerp(tint[b.o], e)); });
    beads.instanceMatrix.needsUpdate = true; beads.instanceColor.needsUpdate = true;
  } };
  act.set(0, 0); return act;
} }; };
export function opening(canvas, { data, ...o }) { const s = stand(data), it = stage(canvas, { ...o, ...s }); return { ...it, pick(k) { s.pick(k, !!o.still || it.info().paused); it.redraw(); } }; }
