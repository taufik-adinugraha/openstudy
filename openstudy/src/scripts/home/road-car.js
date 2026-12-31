// The electric car of the road (road.js): one smooth lacquered body, a dark glass canopy, lamps drawn as a line of light.
//
//   const car = makeCar({ env, flare });   car.group; car.set({ roll, charge, gauge, lamps, glow, face })
//
// The nose is +x, the wheels stand on y = 0, about 4 m long. roll is the distance driven; charge 0..1 fills the battery's five
// cells, gauge 0..1 shows the battery, lamps 0..1 lights them and spill 0..1 is their red light on the ground behind it, glow is how strongly the lacquer mirrors its surroundings,
// face is the camera's place, so the battery turns to it (turn: how far what the car stands on is itself turned).
import * as THREE from "three";
import { MINT, Pile, clamp, lacquer, loft, roundBox, satin, smooth } from "./road-look.js";

const R = 0.37, AX = 1.27, AZ = 0.79, W = 0.96, X0 = -2.02, X1 = 2.08, XM = (X0 + X1) / 2, XL = (X1 - X0) / 2, SQ = 4.4;
// the body's outline at k (0 the tail, 1 the nose): its shoulders fall towards the nose, and both ends are drawn in round
const line = (x, keys) => { let i = 0; while (i < keys.length - 2 && x > keys[i + 1][0]) i++; const [a, b] = [keys[i], keys[i + 1]]; return a[1] + (b[1] - a[1]) * smooth(x, a[0], b[0]); };
function body(s) {                                            // s -1..1 along the length
  const x = XM + XL * s, a = Math.abs(s), end = (1 - a ** 5.5) ** (1 / 5.5), top = line(x, [[-2.02, 0.93], [-1.2, 0.985], [0.6, 0.93], [2.08, 0.72]]), bot = 0.29, yc = 0.6;
  return { x, w: W * (1 - a ** 6.5) ** (1 / 6.5), y0: yc - (yc - bot) * end, y1: yc + (top - yc) * end, n: SQ };
}
const surf = (y, z, sign) => {                                // where the body's skin is at this height and side: found by halving
  let a = 0, b = 1; for (let i = 0; i < 26; i++) { const m = (a + b) / 2, c = body(m * sign), yc = (c.y0 + c.y1) / 2, hh = (c.y1 - c.y0) / 2; if (Math.abs(z / Math.max(c.w, 1e-6)) ** SQ + Math.abs((y - yc) / Math.max(hh, 1e-6)) ** SQ < 1) a = m; else b = m; }
  return XM + XL * a * sign;
};

export function makeCar({ env, flare, color = MINT }) {
  const group = new THREE.Group(), part = (geo, mat, x = 0, y = 0, z = 0, g = group) => { const m = new THREE.Mesh(geo, mat); m.position.set(x, y, z); m.castShadow = true; g.add(m); return m; };
  const paint = lacquer(env, color), glass = lacquer(env, "#0C2A32", { roughness: 0.08 }), white = lacquer(env, "#F4FAF9", { roughness: 0.2 }), dark = satin("#12333B", { roughness: 0.42, envMap: env });
  // doors and sills are drawn on the lacquer; the wheels' arches are cut out of it
  paint.onBeforeCompile = (s) => {
    s.vertexShader = s.vertexShader.replace("#include <common>", "#include <common>\nvarying vec3 vO;").replace("#include <begin_vertex>", "#include <begin_vertex>\nvO = position;");
    s.fragmentShader = s.fragmentShader.replace("#include <common>", "#include <common>\nvarying vec3 vO; float gloss = 1.0;").replace("#include <lights_physical_fragment>", "#include <lights_physical_fragment>\nmaterial.clearcoat *= gloss; material.specularColor *= gloss; material.roughness = mix(0.8, material.roughness, gloss);").replace("#include <color_fragment>", `#include <color_fragment>
      { float side = smoothstep(0.55, 0.72, abs(vO.z)), px = fwidth(vO.x) + 1e-4, py = fwidth(vO.y) + 1e-4;
        float ay = vO.y - ${R}; ay *= vO.x > 0.0 && ay > 0.0 ? 1.17 : 1.0; float arch = length(vec2(abs(vO.x) - ${AX}, ay)); if (abs(vO.z) > 0.4 && arch < 0.45) discard;
        float up = smoothstep(0.40, 0.42, vO.y), seam = 0.0;
        for (int i = 0; i < 3; i++) { float x = i == 0 ? 0.60 : i == 1 ? -0.24 : -0.98; seam = max(seam, 1.0 - smoothstep(0.005, 0.005 + px, abs(vO.x - x - (i == 2 ? (0.9 - vO.y) * 0.55 : 0.0)))); }
        diffuseColor.rgb *= 1.0 - 0.62 * seam * side * up * step(vO.y, 0.95);
        float grip = smoothstep(0.012 + py, 0.012, abs(vO.y - 0.80)) * step(abs(abs(vO.x - 0.03) - 0.42), 0.09); diffuseColor.rgb *= 1.0 - 0.5 * grip * side;
        gloss = smoothstep(0.375 - py, 0.375 + py, vO.y) * mix(1.0, smoothstep(0.485, 0.485 + px, arch), side); diffuseColor.rgb = mix(vec3(0.012, 0.045, 0.055), diffuseColor.rgb, gloss); }`);
  };
  part(loft((k) => body(Math.sin((k - 0.5) * Math.PI)), 72, 64), paint);
  const roof = new THREE.SplineCurve([[-1.78, 0.84], [-1.42, 1.16], [-0.85, 1.42], [-0.2, 1.485], [0.32, 1.40], [0.8, 1.14], [1.26, 0.8]].map((p) => new THREE.Vector2(...p)));
  part(loft((k) => { const p = roof.getPoint(k), a = Math.abs(2 * k - 1); return { x: p.x, w: 0.79 * (1 - Math.min(0.9999, a) ** 3) ** (1 / 3), y0: 0.76, y1: Math.max(0.761, p.y), n: 2.7 }; }, 48, 40, true), glass);

  // the lines of light at the front and the rear lie on the skin; the plate and a dark lip under the rear one
  const along = (y, z1, sign, r, mat, out = 0) => { const pts = []; for (let i = 0; i <= 20; i++) { const z = z1 * (i / 10 - 1); pts.push(new THREE.Vector3(surf(y, z, sign) + out * sign, y, z)); } return part(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), 40, r, 10), mat); };
  const lampM = satin("#F4FFFD", { emissive: lin2("#CFFFF4"), emissiveIntensity: 0.7, roughness: 0.2, envMap: env }), tailM = satin("#E23B2E", { emissive: lin2("#FF3A22"), emissiveIntensity: 0.35, roughness: 0.2, envMap: env });
  along(0.64, 0.72, 1, 0.024, lampM); along(0.755, 0.74, -1, 0.026, tailM); along(0.45, 0.62, -1, 0.05, dark, -0.02); along(0.42, 0.6, 1, 0.05, dark, -0.02);
  const plate = part(roundBox(0.03, 0.12, 0.46, 0.012, 1), white, surf(0.6, 0, -1) - 0.004, 0.6, 0); plate.castShadow = false;
  for (const s of [1, -1]) { const m = part(new THREE.SphereGeometry(1, 20, 14), paint2(env, color), 0.66, 1.0, 0.97 * s); m.scale.set(0.1, 0.065, 0.13); }

  // the wheels: a round tyre, a polished white disc with five windows, a mint cap
  const prof = [[0.20, -0.115], [0.31, -0.12], [0.352, -0.105], [R, -0.06], [R, 0.06], [0.352, 0.105], [0.31, 0.12], [0.25, 0.108]].map((p) => new THREE.Vector2(...p));
  const tyre = new THREE.LatheGeometry(prof, 44).rotateX(Math.PI / 2), disc = new THREE.LatheGeometry([[0, 0.125], [0.09, 0.122], [0.2, 0.108], [0.25, 0.09], [0.256, 0.06]].reverse().map((p) => new THREE.Vector2(...p)), 40).rotateX(Math.PI / 2);
  const black = new Pile().add(tyre); for (let k = 0; k < 5; k++) { const a = (k / 5) * 2 * Math.PI; black.add(new THREE.CylinderGeometry(0.042, 0.042, 0.02, 18).rotateX(Math.PI / 2).translate(Math.cos(a) * 0.155, Math.sin(a) * 0.155, 0.112)); }
  const wheel = black.geometry(), cap = new THREE.SphereGeometry(0.042, 16, 10);
  const well = new THREE.CylinderGeometry(0.455, 0.455, 1.8, 30, 1, true, Math.PI - 1.72, 3.44).rotateX(Math.PI / 2), wellM = new THREE.MeshBasicMaterial({ color: 0x061418, side: THREE.BackSide }), spins = [];
  // (the front ones are lower: the hood falls towards the nose, and nothing dark may come through it)
  for (const x of [AX, -AX]) { const m = part(well, wellM, x, R, 0); m.castShadow = false; if (x > 0) m.scale.y = 0.78; const mid = part(new THREE.PlaneGeometry(1.2, 0.9), new THREE.MeshBasicMaterial({ color: 0x061418, side: THREE.DoubleSide }), x, x > 0 ? 0.5 : 0.6, 0); mid.castShadow = false; mid.scale.set(0.75, x > 0 ? 0.4 : 0.6, 1); }
  for (const x of [AX, -AX]) for (const s of [1, -1]) {
    const w = new THREE.Group(), spin = new THREE.Group(); w.position.set(x, R, AZ * s); if (s < 0) w.rotation.y = Math.PI; w.add(spin); group.add(w); spins.push([spin, s]);
    part(wheel, dark, 0, 0, 0, spin); part(disc, white, 0, 0, 0, spin); part(cap, paint2(env, color), 0, 0, 0.12, spin).scale.z = 0.5;
  }

  // the dark where the car stands, and the light of its lamps
  const c = document.createElement("canvas"); c.width = 128; c.height = 64; const g2 = c.getContext("2d"), im = g2.createImageData(128, 64);
  for (let j = 0; j < 64; j++) for (let i = 0; i < 128; i++) { const x = Math.abs((i - 63.5) / 63.5), z = Math.abs((j - 31.5) / 31.5), k = 1 - smooth((x ** 3 + z ** 3) ** (1 / 3), 0.5, 1); im.data.set([1, 9, 12, 255 * k * k * 0.92], 4 * (j * 128 + i)); }
  g2.putImageData(im, 0, 0);
  const under = part(new THREE.PlaneGeometry(4.75, 2.5).rotateX(-Math.PI / 2), new THREE.MeshBasicMaterial({ map: new THREE.CanvasTexture(c), transparent: true, depthWrite: false, opacity: 0.8 }), 0.02, 0.012, 0); under.castShadow = false; under.renderOrder = 2;
  const soft = (color2) => new THREE.MeshBasicMaterial({ map: flare, color: color2, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending });
  const tails = [0.6, 0, -0.6].map((z) => { const m = part(new THREE.PlaneGeometry(1.5, 1.2).rotateY(-Math.PI / 2), soft(0xff3a22), X0 - 0.14, 0.755, z); m.castShadow = false; m.renderOrder = 6; return m; });
  const pool = part(new THREE.PlaneGeometry(4.6, 3.6).rotateX(-Math.PI / 2), soft(0xff3a22), -3.4, 0.03, 0); pool.castShadow = false; pool.renderOrder = 3;

  // the battery over the roof: a clear case, five polished cells
  const gauge = new THREE.Group(); gauge.position.set(-0.1, 2.28, 0); group.add(gauge);
  const cells = []; for (let i = 0; i < 5; i++) cells.push(part(roundBox(0.24, 0.46, 0.26, 0.07, 3), lacquer(env, MINT, { emissive: lin2(MINT), emissiveIntensity: 0.35 }), (i - 2) * 0.285, 0, 0, gauge));
  const shell = part(roundBox(1.58, 0.66, 0.42, 0.17, 4), new THREE.MeshPhysicalMaterial({ color: 0xffffff, roughness: 0.05, clearcoat: 1, clearcoatRoughness: 0.02, envMap: env, transparent: true, opacity: 0.2, depthWrite: false }), 0, 0, 0, gauge); shell.castShadow = false; shell.renderOrder = 7;
  part(roundBox(0.12, 0.26, 0.2, 0.05, 2), white, 0.85, 0, 0, gauge);
  const rim = new THREE.Shape(), a = 0.79, b = 0.33, q = 0.17; rim.moveTo(-a + q, -b); rim.lineTo(a - q, -b); rim.absarc(a - q, -b + q, q, -Math.PI / 2, 0); rim.lineTo(a, b - q); rim.absarc(a - q, b - q, q, 0, Math.PI / 2); rim.lineTo(-a + q, b); rim.absarc(-a + q, b - q, q, Math.PI / 2, Math.PI); rim.lineTo(-a, -b + q); rim.absarc(-a + q, -b + q, q, Math.PI, 1.5 * Math.PI);
  const rp = rim.getSpacedPoints(90).slice(0, -1).map((p) => new THREE.Vector3(p.x, p.y, 0)); part(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(rp, true), 120, 0.036, 10, true), white, 0, 0, 0, gauge);

  const here = new THREE.Vector3(), shiny = []; group.traverse((o) => { if (o.material?.envMap && !shiny.includes(o.material)) shiny.push(o.material); });
  return {
    group,
    port: new THREE.Vector3(1.42, 0.74, 0.9),                 // where the cable goes in: the front wing, on the side the reader sees
    nose: [new THREE.Vector3(1.93, 0.68, 0), new THREE.Vector3(2.42, 0.74, 0)],        // or the nose, seen from the front: the socket, and a point before it that the cable passes
    set({ roll = 0, charge = 0, gauge: g = 0, lamps = 1, spill = 1, glow = 1, face, turn = 0 }) {
      for (const [w, s] of spins) w.rotation.z = (-roll / R) * s;
      for (const m of shiny) m.envMapIntensity = glow;
      lampM.emissiveIntensity = 0.55 + 1.9 * lamps; tailM.emissiveIntensity = 0.3 + 1.7 * lamps;
      for (const t of tails) t.material.opacity = 0.45 * lamps; pool.material.opacity = 0.2 * lamps * spill;
      gauge.visible = g > 0.01; const k = 1 - (1 - clamp(g)) ** 3; gauge.scale.setScalar(Math.max(0.001, k));
      cells.forEach((m, i) => { const t = clamp(charge * 5 - i), e = t < 1 ? 1 - (1 - t) ** 3 : 1; m.visible = t > 0.01; m.scale.setScalar(0.3 + 0.7 * e); });
      if (face && gauge.visible) { group.getWorldPosition(here); gauge.rotation.y = Math.atan2(face.x - here.x, face.z - here.z) - group.rotation.y - turn; }
    },
  };
}
function lin2(hex) { return new THREE.Color(hex); }
let P2 = null; const paint2 = (env, color) => (P2 && P2.envMap === env ? P2 : (P2 = lacquer(env, color)));        // the plain lacquer, without the body's lines
