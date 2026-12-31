// The list of corrections (/errata/), as a sheet on a writing board on a turntable (open-stage.js). A pencil rules its lines, then waits at
// the first empty one. Each correction on record is a lit knob at the head of a line; with none, the sheet is empty, as the page says.
//   opening(canvas, { data: [colour, ...], still, onMove, onLost })       a colour for each correction, the newest first
import * as THREE from "three";
import { stage } from "./open-stage.js";
import { lit as glowing, one } from "./road-stops.js";
import { AMBER, MINT, Pile, clamp, lacquer, mix, roundBox, satin, smooth } from "./road-look.js";
import { ball, rod, shine } from "./space.js";

const LONG = 5.2, SIZE = 8.2, ROWS = 7, W = 7.4, H = 8.6, LEAN = -0.52, TOP = 2.35, STEP = 0.96, LEFT = -2.35, FULL = 5.1;

// a pencil whose point is at 0 and which goes up along y
function pencil() {
  const p = new Pile(), wood = new THREE.CylinderGeometry(0.3, 0.3, 3.5, 6, 1).toNonIndexed().translate(0, 2.61, 0); wood.computeVertexNormals();       // six flat sides
  p.add(new THREE.CylinderGeometry(0.09, 0.012, 0.24, 14).translate(0, 0.12, 0), "#1B2B31").add(new THREE.CylinderGeometry(0.29, 0.09, 0.62, 20).translate(0, 0.55, 0), "#F2D3A4").add(wood, AMBER);
  p.add(new THREE.CylinderGeometry(0.315, 0.315, 0.42, 28).translate(0, 4.55, 0), "#C6D8DC"); for (const y of [4.43, 4.67]) p.add(new THREE.TorusGeometry(0.315, 0.035, 8, 28).rotateX(Math.PI / 2).translate(0, y, 0), "#8FA6AC"); p.add(new THREE.CylinderGeometry(0.28, 0.29, 0.42, 24).translate(0, 4.96, 0), "#FF8F84").add(ball(0.28, 0, 5.12, 0, 20), "#FF8F84");
  return p.geometry();
}

export const stand = (marks) => ({ size: SIZE, rim: MINT, top: "#25525C", tilt: 0.3, long: LONG, build({ env, group }) {
  const board = new THREE.Group(); board.position.set(0, 0.42, 1.1); board.rotation.x = LEAN; group.add(board); const mid = H / 2 + 0.1, y = (i) => mid + TOP - i * STEP, face = 0.36;
  one(board, roundBox(W + 0.9, H + 0.8, 0.4, 0.18, 4), lacquer(env, "#168A79"), 0, mid, 0); one(board, roundBox(W, H - 0.1, 0.1, 0.05, 2), glowing(satin("#F6F0E2", { roughness: 0.6 }), 0.14), 0, mid - 0.1, 0.24);
  one(board, roundBox(2.5, 0.62, 0.4, 0.14, 4), lacquer(env, "#C6D8DC", { roughness: 0.12 }), 0, mid + H / 2 + 0.02, 0.34); one(board, new THREE.TorusGeometry(0.4, 0.09, 12, 40), lacquer(env, "#C6D8DC"), 0, mid + H / 2 + 0.56, 0.28);
  one(board, roundBox(3.4, 0.3, 0.05, 0.02, 1), satin("#22A08D"), LEFT + 1.2, mid + TOP + 0.92, 0.3).castShadow = false;                       // the sheet's heading
  // what holds it up: a ledge under it and a leg behind it
  const hold = new Pile().box({ y: 0, z: 1.25, w: W + 1.3, h: 0.42, d: 0.7, r: 0.12, seg: 3, c: "#1F6F66" }); for (const s of [-1, 1]) hold.add(rod([s * 2.4, 0.1, -5.9], [s * 1.6, 6.6, -2.75], 0.13), "#C6D8DC"); one(group, hold.geometry(), shine(env, 0.06), 0, 0, 0);
  const ink = satin("#8FA6AC"), rows = Array.from({ length: ROWS }, (_, i) => {
    const line = one(board, roundBox(1, 0.06, 0.03, 0.012, 1), marks[i] ? satin("#44616A") : ink, 0, y(i), 0.305); line.castShadow = false;
    const ring = one(board, new THREE.TorusGeometry(0.2, 0.045, 10, 30), marks[i] ? glowing(satin(marks[i]), 0.8) : ink, LEFT - 0.55, y(i) + 0.12, 0.31); ring.castShadow = false; const knob = marks[i] ? one(board, ball(0.2, 0, 0, 0, 20), glowing(lacquer(env, marks[i]), 0.4), LEFT - 0.55, y(i) + 0.12, face) : null; return { line, ring, knob };
  });
  // the pencil lies to the right and towards the reader
  const pen = new THREE.Group(); board.add(pen); const dir = new THREE.Vector3(0.8, 0.4, 0.52).normalize(); pen.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), dir); one(pen, pencil(), shine(env, 0.12, { side: THREE.DoubleSide }), 0, 0, 0);
  const free = Math.min(ROWS - 1, marks.length), end = 0.8;
  return { points: [new THREE.Vector3(-W / 2, 8.6, -3.4), new THREE.Vector3(W / 2, 8.6, -3.4), new THREE.Vector3(2.6, 11.2, -0.8)], set(t, clock) {
    const q = t / LONG, at = clamp(q / end) * ROWS, i = Math.min(ROWS - 1, Math.floor(at)), k = q >= end ? 1 : at - i, draw = clamp(k / 0.72);
    rows.forEach(({ line, ring, knob }, j) => { const l = j < i ? 1 : j === i ? draw : 0; line.visible = l > 0; line.scale.x = Math.max(1e-3, FULL * l); line.position.x = LEFT + (FULL * l) / 2; const r = smooth(j < i ? 1 : j === i ? k : 0, 0, 0.3); ring.visible = r > 0; ring.scale.setScalar(Math.max(1e-3, r)); if (knob) { knob.visible = r > 0; knob.scale.setScalar(Math.max(1e-3, r)); } });
    // along the line, up and back to the next; at the end, to the first empty line, where it waits
    const back = smooth(k, 0.72, 1), x = LEFT + FULL * (draw - (i < ROWS - 1 ? back : 0)), Y = y(i) + 0.05 - (i < ROWS - 1 ? STEP * back : 0), lift = i < ROWS - 1 ? 0.5 * Math.sin(Math.PI * back) : 0, home = smooth(q, end, 0.97), wait = home * (0.42 + 0.1 * Math.sin(clock * 1.6));
    pen.position.set(mix(x, LEFT + 0.25, home), mix(Y, y(free) + 0.12, home), face + lift + 1.2 * Math.sin(Math.PI * home) + wait);
  } };
} });
export const opening = (canvas, { data, ...o }) => stage(canvas, { ...o, ...stand(data) });
