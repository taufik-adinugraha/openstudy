// A model put to the test, on a turntable (open-stage.js), for the lesson on validation (/learn/validation/). In front, on five steps,
// the same twenty rows of data five times over: in each turn the amber ones are kept for the test and the others are learned from.
// Behind, two columns: the typical miss the test reports, and the truth. After a while the board at the foot is turned over and the
// rows are dealt out another way, from the past to the future, and the first column moves: the shuffled test had reported far too little.
//   opening(canvas, { data: firstTest(), still, onMove, onLost })                     the tests and their results: data/first-test.js
import * as THREE from "three";
import { stage } from "./open-stage.js";
import { label, lit as glowing, many, one, place } from "./road-stops.js";
import { INK, clamp, lacquer, lin, mix, roundBox, satin, smooth } from "./road-look.js";
import { over } from "./two-colours.js";
import { LESSON_COLOUR } from "../../data/lessons.js";

const LONG = 6, SIZE = 11.4, HUE = LESSON_COLOUR.validation, AMBER = "#FFC247", STEP = 0.66, DEEP = 1.62, FRONT = 5.9, RISE = 0.46, TOP = 3.5, TALL = 5.5, WIDE = 1.35, STAY = 5.4, FLIP = 1.2;
const LOOK = [["#1F4A55", 0.3], ["#9CC0BF", 0.78], [AMBER, 1.6]].map(([c, h]) => ({ c: lin(c), h }));        // a row of data that is not used, learned from, tested on
// words on a board, sharp enough for a large one
function words(text, w, h, colour) {
  const c = document.createElement("canvas"); c.width = 768; c.height = Math.round((768 * h) / w); const x = c.getContext("2d"); x.fillStyle = colour; x.font = `600 ${Math.round(c.height * 0.74)}px "IBM Plex Sans", "Helvetica Neue", Arial, sans-serif`; x.textAlign = "center"; x.textBaseline = "middle"; x.fillText(text, 384, c.height * 0.54);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; return new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ map: t, transparent: true, depthWrite: false }));
}
// a column with a soft upper edge that can grow without the edge being stretched
function column(g, material, x, z) {
  const r = WIDE, e = 0.2, body = one(g, new THREE.CylinderGeometry(r, r, 1, 56, 1, true).translate(0, 0.5, 0), material, x, TOP, z), cap = one(g, new THREE.LatheGeometry([[r, -0.01], [r, 0], [r - 0.02, 0.09], [r - 0.07, 0.15], [r - e, e], [0, e]].map(([a, b]) => new THREE.Vector2(a, b)), 56), material, x, TOP, z);
  return (h) => { const k = Math.max(0.01, h - e); body.scale.y = k; cap.position.y = TOP + k; };
}

export const stand = ({ truth, tests }) => ({ size: SIZE, rim: HUE, top: "#25525C", tilt: 0.45, long: LONG, build({ env, group }) {
  const R = tests[0].rows.length, N = tests[0].rows[0].length, X = (i) => (i - (N - 1) / 2) * STEP, high = (r) => 0.45 + (R - 1 - r) * RISE, Z = (r) => FRONT - (R - 1 - r) * DEEP, high2 = (v) => (v / truth) * TALL;
  // ── the steps, the first turn at the back, and a thin light along each that says whose turn it is ──
  const lamps = Array.from({ length: R }, (_, r) => { one(group, roundBox(N * STEP + 0.7, high(r), DEEP - 0.04, 0.12, 3), lacquer(env, r % 2 ? "#143843" : "#17404B"), 0, high(r) / 2, Z(r)); const m = one(group, roundBox(N * STEP + 0.2, 0.07, 0.07, 0.03, 1), glowing(satin("#FFFFFF"), 0.9), 0, high(r) - 0.13, Z(r) + DEEP / 2 - 0.01); m.castShadow = false; return m; });
  const blocks = many(group, roundBox(STEP * 0.86, 1, 1.02, 0.13, 3).translate(0, 0.5, 0), glowing(lacquer(env, "#FFFFFF", { roughness: 0.18 }), 0.2), R * N), C = new THREE.Color();
  // ── the board that says how the rows are dealt out, a name on either side ──
  const board = new THREE.Group(); board.position.set(0, 0.86, FRONT + DEEP / 2 + 0.95); group.add(board); one(board, roundBox(7.2, 1.3, 0.34, 0.16, 4), lacquer(env, "#1E5564"), 0, 0, 0); for (const s of [-1, 1]) { one(group, roundBox(0.22, 1.1, 0.3, 0.08, 2), lacquer(env, "#CFE7E4"), s * 3.85, 0.55, board.position.z); const w = words(tests[s > 0 ? 0 : 1].name, 6.6, 1, "#F4FAF9"); w.position.z = s * 0.18; if (s < 0) w.rotation.x = Math.PI; board.add(w); }
  // ── the two columns on their foot ──
  const back = -5.1, at = [-2.75, 2.75]; one(group, roundBox(11.4, TOP, 3.3, 0.24, 4), lacquer(env, INK), 0, TOP / 2, back); one(group, roundBox(11, 0.07, 0.07, 0.03, 1), glowing(satin(HUE), 1), 0, TOP - 1.14, back + 1.66).castShadow = false;
  ["the test says", "the truth"].forEach((t, i) => { const w = words(t, 4.7, 0.86, i ? "#F4FAF9" : "#FFD27A"); w.position.set(at[i], TOP - 0.56, back + 1.67); group.add(w); });
  const grow = [column(group, glowing(lacquer(env, AMBER), 0.24), at[0], back), column(group, glowing(lacquer(env, "#F2F7F4"), 0.2), at[1], back)];
  const level = one(group, roundBox(1, 0.06, 0.06, 0.02, 1), glowing(satin("#F2F7F4"), 1), 0, TOP + TALL - 0.2, back + WIDE + 0.12), FROM = at[1] + 0.4, TO = at[0] - WIDE - 0.5; level.castShadow = false;
  const plates = [0, 1].map((i) => { const g = new THREE.Group(); group.add(g); one(g, roundBox(2.9, 1.3, 0.36, 0.2, 4), lacquer(env, i ? "#24505C" : "#4A3A14"), 0, 0, 0); const say = (v, back) => { const w = label(v.toFixed(2), 2.5, 1, i ? "#F4FAF9" : "#FFD27A"); w.position.z = back ? -0.19 : 0.19; if (back) w.rotation.x = Math.PI; g.add(w); }; if (i) say(truth); else { say(tests[0].says); say(tests[1].says, true); } return g; });
  let began = null, was = -1;
  return { points: [[-4.4, TOP + TALL + 1.8], [4.4, TOP + TALL + 1.8]].map(([x, y]) => new THREE.Vector3(x, y, back)), set(t, clock) {
    const q = t / LONG; if (q < 1) began = null; else if (began === null) began = clock; const s = began === null ? 0 : clock - began, n = Math.floor(s / STAY), u = s - n * STAY, f = began === null ? 0 : clamp((u - STAY + FLIP) / FLIP), m = n % 2 ? 1 - f : f;       // m: 0 the first test, 1 the second
    if (q < 1 || m !== was) {
      for (let r = 0; r < R; r++) for (let i = 0; i < N; i++) { const a = LOOK[tests[0].rows[r][i]], b = LOOK[tests[1].rows[r][i]], e = smooth(m, 0.55 * (i / N), 0.55 * (i / N) + 0.4), k = clamp((q - 0.02 - 0.3 * (i / N) - 0.035 * r) / 0.1), up = smooth(q, 0.42 + 0.05 * r, 0.52 + 0.05 * r), h0 = a === LOOK[2] ? mix(LOOK[1].h, a.h, up) : a.h, j = r * N + i; place(blocks, j, X(i), high(r) + 2.4 * (1 - k) ** 2, Z(r) - 0.02, k > 0 ? 1 : 0, mix(h0, b.h, e)); blocks.setColorAt(j, (a === LOOK[2] ? C.copy(LOOK[1].c).lerp(a.c, up) : C.copy(a.c)).lerp(b.c, e)); }
      blocks.instanceMatrix.needsUpdate = blocks.instanceColor.needsUpdate = true; was = q < 1 ? -1 : m;
    }
    board.rotation.x = -Math.PI * smooth(m, 0.1, 0.8); const g = [smooth(q, 0.62, 0.86), smooth(q, 0.72, 0.96)], tall = [mix(high2(tests[0].says), high2(tests[1].says), smooth(m, 0.2, 1)) * g[0], TALL * g[1]];
    grow.forEach((to, i) => to(tall[i])); plates.forEach((p, i) => { const k = over(clamp((q - 0.8 - 0.06 * i) / 0.12)); p.visible = q > 0.8 + 0.06 * i; p.scale.setScalar(Math.max(1e-3, k)); p.position.set(at[i], TOP + tall[i] + 0.95, back); }); plates[0].rotation.x = -Math.PI * smooth(m, 0.2, 0.9);
    const l = smooth(q, 0.93, 1); level.visible = l > 0; level.scale.x = Math.max(1e-3, l * (FROM - TO)); level.position.x = FROM - (l * (FROM - TO)) / 2; level.position.y = TOP + TALL - 0.03;
    const turn = began === null ? (q - 0.42) / 0.05 : u / 0.75; lamps.forEach((o, r) => { const on = clamp(1.5 - Math.abs(turn - r - 0.5)); o.material.color.copy(LOOK[0].c).lerp(LOOK[2].c, on); });
  } };
} });
export const opening = (canvas, { data, ...o }) => stage(canvas, { ...o, ...stand(data) });
