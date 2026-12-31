// What the site is built with, as a stack on a turntable (open-stage.js), for the page /stack/. A drum on the lowest step for each data
// source, a cube for each package, a ball for each modelling tool, a screen in its study's colour for each site, and the server on top.
// Where each stands is in data/layers.js. The sparks that climb from the data to the pages are only there to look at.
//   const o = opening(canvas, { data: { steps: [[uses, ...], ...], colours: [...] }, still, onMove, onLost });
//   o.pick(bit)    only the pieces that this study uses stay lit; o.pick(0) lights them all
// uses is a number whose bits say which studies use the piece. steps: sources, packages, tools, sites; colours: of the sites.
import * as THREE from "three";
import { stage } from "./open-stage.js";
import { lit as glowing, many, one, place } from "./road-stops.js";
import { AMBER, MINT, Pile, VIOLET, clamp, lacquer, lin, rand, roundBox, satin, smooth } from "./road-look.js";
import { SERVER, SIZE, STEPS, ring } from "../../data/layers.js";

const LONG = 5.2, BLUE = "#3E8FE6", OFF = lin("#2B4A53"), TINT = [MINT, BLUE, VIOLET, AMBER], SPARKS = 14;
const drum = () => new THREE.LatheGeometry([[0, 0], [0.45, 0], [0.5, 0.05], [0.5, 0.29], [0.455, 0.325], [0.5, 0.36], [0.5, 0.6], [0.455, 0.635], [0.5, 0.67], [0.5, 0.9], [0.45, 0.96], [0, 0.97]].map(([x, y]) => new THREE.Vector2(x, y)), 30);
const step = (r, h) => new THREE.LatheGeometry([[0, 0], [r, 0], [r, h - 0.13], [r - 0.045, h - 0.04], [r - 0.14, h], [0, h]].map(([x, y]) => new THREE.Vector2(x, y)), 120);

export const stand = ({ steps, colours }) => { const picked = { bit: 0, now: false }; return { size: SIZE, rim: MINT, top: "#25525C", tilt: 0.5, long: LONG, pick(bit, now) { picked.bit = bit; picked.now = now; }, build({ env, group }) {
  const coat = (o) => glowing(lacquer(env, "#FFFFFF", o), 0.1), C = new THREE.Color(), R = rand(5), floors = [group], risers = [];
  // the steps: each comes up out of the one below it
  for (let k = 1; k < STEPS.length; k++) {
    const h = STEPS[k].y - STEPS[k - 1].y, g = new THREE.Group(); group.add(g); floors.push(g);
    g.position.y = STEPS[k].y; const body = one(g, step(STEPS[k].r, h), lacquer(env, "#1B444F", { envMapIntensity: 0.9 }), 0, -h, 0);
    const line = one(g, new THREE.TorusGeometry(STEPS[k].r + 0.01, 0.05, 10, 160).rotateX(Math.PI / 2), glowing(satin(TINT[k]), 1), 0, -0.34, 0); line.castShadow = false; risers.push({ g, body, line, h, k });
  }
  // the pieces
  const shape = [drum(), roundBox(0.88, 0.88, 0.88, 0.13, 3).translate(0, 0.44, 0), new THREE.SphereGeometry(0.62, 36, 24).translate(0, 0.62, 0), roundBox(1.42, 1.3, 0.2, 0.07, 3).translate(0, 0.65, 0)];
  const sets = steps.map((uses, k) => {
    const spots = ring(k, uses.length), mesh = many(floors[k], shape[k], k === 3 ? lacquer(env, "#16353E") : coat(), uses.length), face = k === 3 ? many(floors[k], roundBox(1.2, 1.06, 0.235, 0.04, 2).translate(0, 0.66, 0), glowing(satin("#FFFFFF", { roughness: 0.3 }), 0.85), uses.length, false) : null;
    const base = uses.map((_, i) => (k === 3 ? lin(colours[i]) : lin(TINT[k]).offsetHSL(0, 0, (R() - 0.5) * 0.07)));
    return { k, uses, spots, mesh, face, base, on: uses.map(() => 1), turn: spots.map((p) => (k === 1 ? p.a + (R() - 0.5) * 0.3 : p.a)) };
  });
  // the server: a dark case with a row of lights on each side
  const top = floors[STEPS.length - 1], { w, h } = SERVER, box = new THREE.Group(); box.position.y = 0; top.add(box);
  one(box, roundBox(w, h, w, 0.16, 3), lacquer(env, "#1F4C59", { roughness: 0.12 }), 0, h / 2, 0);
  const rows = 5, slot = new Pile(), lamps = many(box, new THREE.SphereGeometry(0.07, 12, 8), glowing(satin("#FFFFFF"), 1.3), rows * 4, false), ON = lin("#7DFFD9"), DIM = lin("#1F6F66"), beat = [];
  for (let s = 0; s < 4; s++) for (let r = 0; r < rows; r++) {
    const a = (s * Math.PI) / 2, y = 0.5 + r * 0.6, out = w / 2 + 0.005; slot.box({ x: Math.sin(a) * out - 0.16 * Math.cos(a), y, z: Math.cos(a) * out + 0.16 * Math.sin(a), a, w: 1.25, h: 0.1, d: 0.05, r: 0.02, seg: 1 });
    place(lamps, s * rows + r, Math.sin(a) * out + 0.74 * Math.cos(a), y + 0.05, Math.cos(a) * out - 0.74 * Math.sin(a), 1); beat.push([1.3 + 2.4 * R(), 6.28 * R()]);
  }
  const slots = slot.geometry(); slots.deleteAttribute("color"); one(box, slots, glowing(satin("#8FD8E6"), 0.55), 0, 0, 0).castShadow = false;
  // the sparks
  const sparks = many(group, new THREE.SphereGeometry(0.085, 12, 8), glowing(satin("#FFFFFF"), 1.5), SPARKS, false), WARM = lin("#FFD27A"), COOL = lin("#8CFFE6"), way = Array.from({ length: SPARKS }, (_, i) => [(i / SPARKS) * 2 * Math.PI + 0.3 * R(), R()]);

  let was = -1, before = 0;
  const act = { points: [[0, SERVER.y + h, 0], [SERVER.w / 2, SERVER.y + h, 0], [-SERVER.w / 2, SERVER.y + h, 0]].map((p) => new THREE.Vector3(...p)), set(t, clock) {
    const q = t / LONG, dt = clamp(clock - before, 0, 0.1); before = clock; let moving = q !== was; was = q;
    for (const s of sets) s.uses.forEach((u, i) => { const goal = !picked.bit || u & picked.bit ? 1 : 0; if (s.on[i] !== goal) { moving = true; s.on[i] = picked.now ? goal : goal > s.on[i] ? Math.min(1, s.on[i] + dt * 2.6) : Math.max(0, s.on[i] - dt * 2.6); } });
    if (moving) {
      for (const { g, body, line, h, k } of risers) { const s = smooth(q, 0.2 * k - 0.04, 0.2 * k + 0.06); g.visible = s > 0.01; body.scale.y = s; line.position.y = (h - 0.34) * s - h; }
      for (const s of sets) {
        const n = s.uses.length, from = 0.02 + 0.2 * s.k + (s.k ? 0.05 : 0);
        for (let i = 0; i < n; i++) {
          const p = s.spots[i], a = from + 0.2 * (p.a / 6.284), up = smooth(q, a, a + 0.07), k = smooth(s.on[i], 0, 1); C.copy(OFF).lerp(s.base[i], k);
          place(s.mesh, i, p.x, 0, p.z, p.s * up, p.s * up * (s.k === 3 ? 1 : 0.5 + 0.5 * k), s.turn[i]); if (s.face) { place(s.face, i, p.x, 0, p.z, p.s * up, p.s * up, s.turn[i]); s.face.setColorAt(i, C); } else s.mesh.setColorAt(i, C);
        }
        for (const m of [s.mesh, s.face]) if (m) { m.instanceMatrix.needsUpdate = true; if (m.instanceColor) m.instanceColor.needsUpdate = true; }
      }
      box.scale.y = Math.max(1e-3, smooth(q, 0.8, 0.94));
    }
    beat.forEach(([f, o], i) => lamps.setColorAt(i, C.copy(DIM).lerp(ON, Math.sin(clock * f + o) > -0.35 ? 1 : 0))); lamps.instanceColor.needsUpdate = true;
    const show = smooth(q, 0.86, 1); way.forEach(([a, o], i) => { const u = (clock * 0.11 + o) % 1, r = 10.2 * (1 - u) + 0.5 * u, b = a + 0.9 * u, e = show * smooth(u, 0, 0.1) * (1 - smooth(u, 0.9, 1)); place(sparks, i, r * Math.sin(b), 1.5 + (SERVER.y + h - 0.6) * u ** 1.35, r * Math.cos(b), e); sparks.setColorAt(i, C.copy(COOL).lerp(WARM, u)); });
    sparks.instanceMatrix.needsUpdate = true; sparks.instanceColor.needsUpdate = true;
  } };
  act.set(0, 0); return act;
} }; };
export function opening(canvas, { data, ...o }) { const s = stand(data), it = stage(canvas, { ...o, ...s }); return { ...it, pick(bit) { s.pick(bit, !!o.still || it.info().paused); it.redraw(); } }; }
