// The turntable of "Where the satellites are" (/learn/orbits/): the Earth, and one satellite that passes over it strip after strip while
// the Earth turns beneath.
//   opening(canvas, { data: { earth: <a loaded picture of the whole Earth>, strips: firstStrips(...), place: [lat, lon] }, still, onMove, onLost })
// TRUE: the Earth's face (NASA's Blue Marble); the satellite's orbit, the width of its strips, how far the Earth turns between two laps, and
// so where every strip lies (data/first-strips.js, Sentinel-2B); Himawari stands over 140.7° east and turns with the Earth. NOT TRUE, and
// the page says so: the satellites' sizes, their heights and the speed.
import * as THREE from "three";
import { stage } from "./open-stage.js";
import { lit as glowing, one } from "./road-stops.js";
import { MINT, Pile, clamp, lacquer, lin, mix, satin, smooth } from "./road-look.js";
import { EARTH, RAD, ball, craft, foot, globe, orbit, over, rod, shine } from "./space.js";
import { SEES, edges, vec } from "../../data/first-strips.js";
import { LESSON_COLOUR as HUE } from "../../data/lessons.js";

const LONG = 5.2, SIZE = 7.7, AT = [0, 7.05, 0], LAP = 1.6, FLIES = 6.15, STANDS = 7.25;       // LAP: seconds for one lap, in truth about 100 minutes
export const PIN = "#FFC857", STILL = "#B9A6FF";
const HIMAWARI = 140.7 * RAD, ALONG = 56, FACES = -90 * RAD - 0.2;       // FACES: where it crosses the equator heading south, seen from the table: a little to the left of the middle

// ── the strips, all of a full round of the pattern, in the order they are flown; along each, ALONG steps ──
function ribbons(strips, first) {
  const P = [], N = [], U = [], I = [], r = EARTH + 0.022;
  for (let l = 0; l < strips.laps; l++) { let was = null; for (let i = 0; i <= ALONG; i++) {
    for (const [x, y, z] of edges(strips, first + l + mix(...SEES, i / ALONG))) { let u = Math.atan2(-z, x) / (2 * Math.PI) + 0.5; if (was !== null) u -= Math.round(u - was); was = u; P.push(x * r, y * r, z * r); N.push(x, y, z); U.push(u, Math.asin(y) / Math.PI + 0.5); }
    if (i) { const k = 2 * (l * (ALONG + 1) + i); I.push(k - 2, k - 1, k, k, k - 1, k + 1); }
  } }
  const g = new THREE.BufferGeometry(); g.setAttribute("position", new THREE.Float32BufferAttribute(P, 3)); g.setAttribute("normal", new THREE.Float32BufferAttribute(N, 3)); g.setAttribute("uv", new THREE.Float32BufferAttribute(U, 2)); g.setIndex(I); return g;
}
const part = (g) => { const h = new THREE.BufferGeometry(); for (const k in g.attributes) h.setAttribute(k, g.attributes[k]); h.setIndex(g.index); return h; };      // the same strips, to be shown from another to another

const stand = ({ earth: picture, strips, place }) => ({ size: SIZE, rim: MINT, top: "#25525C", tilt: 0.3, long: LONG, build({ env, group }) {
  const first = Math.floor(strips.over) - 14, turn0 = FACES - (strips.at(Math.floor(strips.over) + 0.5)[1] + (Math.floor(strips.over) + 0.5) * (strips.turn / RAD)) * RAD;       // first: a day before it comes to the place
  const pad = new THREE.Group(); group.add(pad); foot(env, pad, 3.1, HUE.orbits);
  const space = new THREE.Group(); space.position.set(...AT); space.rotation.x = -0.2; group.add(space); const { earth, air } = globe(env, picture); space.add(earth, air);
  const map = earth.material.map; if (map) map.wrapS = THREE.RepeatWrapping; earth.material.color.set("#C3CCD1");
  // what it has passed over: the same picture in full light, a wash of colour over it, and the newest strip brighter still
  const all = ribbons(strips, first), wash = part(all), fresh = part(all), show = (g, m) => { const x = new THREE.Mesh(g, m); x.frustumCulled = false; earth.add(x); return x; };
  show(all, glowing(satin(map ? "#FFFFFF" : HUE.orbits, { map, roughness: 0.55 }), 0.85)).receiveShadow = true;
  const veil = (k) => new THREE.MeshBasicMaterial({ color: lin(HUE.orbits), transparent: true, opacity: k, depthWrite: false, toneMapped: false, polygonOffset: true, polygonOffsetFactor: -1 }), a = show(wash, veil(0.34)), b = show(fresh, veil(0.55)); a.renderOrder = 1; b.renderOrder = 2;
  // the place: a pin that lights up when the strip has taken it in, with a ring that runs out from it
  const spot = new THREE.Group(), up = new THREE.Vector3(...vec(...place)); spot.position.copy(up).multiplyScalar(EARTH); spot.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), up); earth.add(spot);
  const needle = new Pile().add(rod([0, 0, 0], [0, 0.62, 0], 0.035), "#F6E9C4").add(ball(0.17, 0, 0.72, 0, 20), PIN); one(spot, needle.geometry(), shine(env, 0.55), 0, 0, 0);
  const ring = new THREE.Mesh(new THREE.TorusGeometry(0.4, 0.035, 8, 48).rotateX(Math.PI / 2), new THREE.MeshBasicMaterial({ color: lin(PIN), transparent: true, depthWrite: false, toneMapped: false })); ring.position.y = 0.06; spot.add(ring);

  const metal = shine(env, 0.16, { roughness: 0.24 }), node = turn0 + (strips.at(0)[1] + 90) * RAD, low = orbit(space, FLIES, strips.tilt, node, metal, craft({ wings: [1] }), 0.95, HUE.orbits), high = orbit(space, STANDS, 0, 0, metal, craft({ wings: [1], dish: true }), 0.8, STILL);
  const line = one(high.spin, rod([EARTH, 0, 0], [STANDS - 0.4, 0, 0], 0.02), new THREE.MeshBasicMaterial({ color: lin(STILL), transparent: true, opacity: 0.7, depthWrite: false, toneMapped: false }), 0, 0, 0); line.castShadow = line.receiveShadow = false;
  // what its camera takes in at this moment: a thin fan of light from the satellite to the two edges of the strip
  const fan = new THREE.BufferGeometry(); fan.setAttribute("position", new THREE.Float32BufferAttribute(new Float32Array(9), 3)); const beam = new THREE.Mesh(fan, new THREE.MeshBasicMaterial({ color: lin("#8FF5E4"), transparent: true, opacity: 0.55, side: THREE.DoubleSide, depthWrite: false, toneMapped: false })); beam.frustumCulled = false; earth.add(beam);
  const A = all.attributes.position.array, eye = new THREE.Vector3();
  const points = [[0, AT[1] + 6.35, 0], [-STANDS - 0.2, AT[1], 0], [STANDS + 0.2, AT[1], 0], [-4.4, AT[1] + 4.6, 0], [4.4, AT[1] + 4.6, 0]].map((p) => new THREE.Vector3(...p));
  return { points, set(t, clock) {
    const q = t / LONG, came = smooth(q, 0.1, 0.7), quiet = t >= LONG && !clock, lap = strips.over + (quiet ? 0.035 : (clock - 5) / LAP), gone = lap - first, seen = mix(0, gone, came);      // quiet: the one picture shown when nothing may move
    space.scale.setScalar(0.8 + 0.2 * smooth(q, 0, 0.35)); earth.rotation.y = turn0 + strips.turn * lap;
    const steps = (x) => 6 * ALONG * Math.floor(x) + 6 * Math.floor(ALONG * clamp((x % 1 - SEES[0]) / (SEES[1] - SEES[0]))), to = Math.min(all.index.count, steps(seen)), f = lap - Math.floor(lap), sees = f > SEES[0] && f < SEES[1];
    all.setDrawRange(0, to); wash.setDrawRange(0, to); const from = 6 * ALONG * Math.floor(seen); fresh.setDrawRange(from % all.index.count, Math.max(0, to - from)); b.visible = to > from;
    low.spin.rotation.y = (2 * f - 0.5) * Math.PI; high.spin.rotation.y = HIMAWARI + earth.rotation.y; for (const [i, r] of [low, high].entries()) { r.light.material.opacity = smooth(q, 0.1 + 0.1 * i, 0.4 + 0.1 * i); r.it.scale.setScalar(r.size * Math.max(1e-3, over(clamp((q - 0.14 - 0.12 * i) / 0.2)))); } line.material.opacity = 0.7 * smooth(q, 0.4, 0.6);
    beam.visible = sees && q > 0.4; if (beam.visible) { const l = Math.floor(gone) % strips.laps, i = clamp(Math.round(((f - SEES[0]) / (SEES[1] - SEES[0])) * ALONG), 0, ALONG), k = 6 * (l * (ALONG + 1) + i), F = fan.attributes.position; eye.set(...vec(...strips.at(lap))).multiplyScalar(FLIES - 0.45); F.setXYZ(0, eye.x, eye.y, eye.z); F.setXYZ(1, A[k], A[k + 1], A[k + 2]); F.setXYZ(2, A[k + 3], A[k + 4], A[k + 5]); F.needsUpdate = true; }
    const past = (((lap - strips.over) % strips.laps) + strips.laps) % strips.laps, since = quiet ? 0.5 : past * LAP; ring.visible = lap >= strips.over && since < 2.4; ring.scale.setScalar(1 + 1.1 * since); ring.material.opacity = clamp(1 - since / 2.4); spot.scale.setScalar(Math.max(1e-3, over(clamp((q - 0.5) / 0.2))));
  } };
} });
export const opening = (canvas, { data, ...o }) => stage(canvas, { ...o, ...stand(data) });
