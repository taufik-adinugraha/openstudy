// Things of space for the turntables that show the Earth from outside: the Learn page (open-lessons.js), where the satellites are
// (open-strips.js) and what they see (open-signals.js).
//   globe(env, picture)              { earth, air }: the Earth, radius EARTH, its face a picture of the whole Earth (longitude across,
//                                    latitude up), and the glow of its air. A place at longitude L faces the reader at a turn of -90° - L
//   air(r)                           that glow alone, around a ball of radius r
//   craft({ wings, radar, dish })    a satellite: x points up from the Earth, z along its way, y across it
//   orbit(parent, r, tilt, node, material, geometry, size, colour)      { spin, light, it, size }: a ring of light with a satellite on it
//   foot(env, g, r, hue)             a round foot with a line of light
import * as THREE from "three";
import { lit as glowing, one } from "./road-stops.js";
import { Pile, lacquer, lin, satin } from "./road-look.js";

export const EARTH = 5, RAD = Math.PI / 180;
export const ball = (r, x = 0, y = 0, z = 0, n = 26) => new THREE.SphereGeometry(r, n, Math.round(n * 0.7)).translate(x, y, z);
const UP = new THREE.Vector3(0, 1, 0); export const rod = (a, b, r) => { const A = new THREE.Vector3(...a), d = new THREE.Vector3(...b).sub(A), l = d.length(); return new THREE.CylinderGeometry(r, r, l, 10).translate(0, l / 2, 0).applyQuaternion(new THREE.Quaternion().setFromUnitVectors(UP, d.normalize())).translate(...a); };
export const over = (x) => { const c = 1.35; return x >= 1 ? 1 : 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2; };       // comes up a little too far, then settles
export const shine = (env, k = 0.14, o = {}) => glowing(lacquer(env, "#FFFFFF", { vertexColors: true, roughness: 0.2, ...o }), k);

// ── the Earth ──
export function globe(env, picture) {
  const g = new THREE.SphereGeometry(EARTH, 96, 64), map = picture ? new THREE.Texture(picture) : null; if (map) { map.colorSpace = THREE.SRGBColorSpace; map.anisotropy = 8; map.needsUpdate = true; }
  const earth = new THREE.Mesh(g, glowing(lacquer(env, map ? "#FFFFFF" : "#1C4E8C", { map, roughness: 0.5, clearcoat: 0.45, clearcoatRoughness: 0.2, envMapIntensity: 0.55 }), 0.55)); earth.castShadow = true;
  return { earth, air: air(EARTH) };
}
// the air around a ball of radius r: a glow that starts at its edge and thins outwards
export function air(r, k = 1.13) {
  const edge = Math.sqrt(1 - 1 / (k * k)); return new THREE.Mesh(new THREE.SphereGeometry(r * k, 64, 48), new THREE.ShaderMaterial({ side: THREE.BackSide, transparent: true, depthWrite: false, uniforms: { c: { value: lin("#6FB8FF") } },
    vertexShader: "varying vec3 n, p; void main(){ vec4 q = modelViewMatrix * vec4(position, 1.0); n = normalMatrix * normal; p = q.xyz; gl_Position = projectionMatrix * q; }",
    fragmentShader: `varying vec3 n, p; uniform vec3 c; void main(){ float d = clamp(-dot(normalize(n), normalize(-p)) / ${edge.toFixed(4)}, 0.0, 1.0); gl_FragColor = vec4(c, 0.62 * d * d * d); \n#include <colorspace_fragment>\n }` }));
}
// ── a satellite: x points up from the Earth, z along its way, y across it. wings: its solar panels, to either side or one ──
export function craft({ wings, radar = false, dish = false }) {
  const p = new Pile(), gold = "#F3B63E", cell = "#1D47A6", line = "#A9C4F2", silver = "#D5DEE2";
  p.box({ y: -0.36, w: 0.76, h: 0.72, d: 0.98, r: 0.09, seg: 3, c: gold }).box({ y: -0.3, w: 0.8, h: 0.6, d: 0.2, r: 0.04, c: silver }).box({ x: -0.42, y: -0.22, z: 0.24, w: 0.16, h: 0.44, d: 0.36, r: 0.05, c: "#16262C" });
  if (radar) p.box({ x: -0.5, y: -0.24, w: 0.1, h: 0.48, d: 2.5, r: 0.04, c: silver }); else p.add(new THREE.CylinderGeometry(0.17, 0.2, 0.34, 20).rotateZ(Math.PI / 2).translate(-0.5, 0, -0.22), "#16262C");
  if (dish) p.add(new THREE.LatheGeometry([[0, 0], [0.2, 0.03], [0.36, 0.12], [0.46, 0.24], [0.44, 0.25], [0.34, 0.15], [0.19, 0.06], [0, 0.03]].map(([x, y]) => new THREE.Vector2(x, y)), 26).rotateZ(Math.PI / 2).translate(-0.42, 0.05, 0.62), "#F4F8F8");
  for (const s of wings) {
    p.add(new THREE.CylinderGeometry(0.045, 0.045, 0.4, 8).translate(0, s * 0.52, 0), silver); const y = (a, h) => (s > 0 ? a : -a - h), turn = 0.35;
    p.box({ y: y(0.66, 1.62), a: turn, w: 0.05, h: 1.62, d: 0.92, r: 0.02, seg: 1, c: silver }); for (let i = 0; i < 4; i++) for (const e of [-0.22, 0.22]) p.box({ x: e * Math.sin(turn), z: e * Math.cos(turn), y: y(0.7 + 0.395 * i, 0.36), a: turn, w: 0.075, h: 0.36, d: 0.4, r: 0.02, seg: 1, c: cell });
    p.box({ y: y(1.45, 0.02), a: turn, w: 0.08, h: 0.02, d: 0.9, r: 0.01, seg: 1, c: line });
  }
  return p.geometry();
}
// ── an orbit: a ring of light, brightest just behind the satellite. The ring turns with it, so the light trails it ──
export function orbit(parent, r, tilt, node, material, geometry, size, colour) {
  const plane = new THREE.Group(), spin = new THREE.Group(); plane.rotation.order = "YXZ"; plane.rotation.set(0, node, tilt); parent.add(plane); plane.add(spin);
  const g = new THREE.TorusGeometry(r, 0.052, 8, 260).rotateX(Math.PI / 2), P = g.attributes.position, c = [], hue = lin(colour), near = lin("#D9FFF6"), C = new THREE.Color();
  for (let i = 0; i < P.count; i++) { const behind = (Math.atan2(P.getZ(i), P.getX(i)) + 2 * Math.PI) % (2 * Math.PI), a = Math.exp(-1.25 * behind); C.copy(hue).lerp(near, 0.8 * a * a); c.push(C.r, C.g, C.b, 0.26 + 0.74 * a); }
  g.setAttribute("color", new THREE.Float32BufferAttribute(c, 4)); const light = new THREE.Mesh(g, new THREE.MeshBasicMaterial({ vertexColors: true, transparent: true, depthWrite: false, toneMapped: false })); spin.add(light);
  const it = one(spin, geometry, material, r, 0, 0); return { spin, light, it, size };
}
// ── a round foot, a line of light around it ──
export const foot = (env, g, r, hue) => { one(g, new THREE.LatheGeometry([[0, 0.3], [r - 0.1, 0.3], [r - 0.03, 0.27], [r, 0.2], [r, 0]].reverse().map(([x, y]) => new THREE.Vector2(x, y)), 72), lacquer(env, "#1B444F", { envMapIntensity: 1.05 }), 0, 0, 0); one(g, new THREE.TorusGeometry(r + 0.01, 0.045, 8, 96).rotateX(Math.PI / 2), glowing(satin(hue), 1), 0, 0.1, 0).castShadow = false; };
