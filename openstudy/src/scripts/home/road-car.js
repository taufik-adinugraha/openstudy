// The electric car of the road (road.js): the electric-car video's own white car, drawn by the same code (the video kit's
// studio3d.js, model "drive") without the parts the video needed for braking, heat and dust.
//
//   const car = makeCar(flareTexture);   car.group; car.set({ roll, charge, gauge, lamps, tail, face })
//
// The nose is +x, the wheels stand on y = 0, about 4 m long. roll is the distance driven; charge 0..1 fills the battery
// sign, gauge 0..1 shows it, lamps and tail 0..1 light the front and the rear, face is the camera's position, so the sign turns to it.
import * as THREE from "three";

const R = 0.36, AX = 1.25, AZ = 0.78, WHEELS = [[AX, AZ], [AX, -AZ], [-AX, AZ], [-AX, -AZ]];
const clamp01 = (x) => Math.max(0, Math.min(1, x));

// glass on a curved slope of the body: the curve from t0 to t1, a hair outside it, across w
function strip(p0, c, p1, t0, t1, w) {
  const q = new THREE.QuadraticBezierCurve(new THREE.Vector2(...p0), new THREE.Vector2(...c), new THREE.Vector2(...p1));
  const n = 14, pts = [], out = [];
  for (let i = 0; i <= n; i++) { const u = t0 + ((t1 - t0) * i) / n, d = q.getTangent(u); pts.push(q.getPoint(u)); out.push(new THREE.Vector2(d.y, -d.x)); }
  const s = new THREE.Shape();
  pts.forEach((p, i) => { const v = p.clone().addScaledVector(out[i], 0.018); if (i) s.lineTo(v.x, v.y); else s.moveTo(v.x, v.y); });
  for (let i = n; i >= 0; i--) { const v = pts[i].clone().addScaledVector(out[i], -0.03); s.lineTo(v.x, v.y); }
  return new THREE.ExtrudeGeometry(s, { depth: w, bevelEnabled: false }).translate(0, 0, -w / 2);
}

export function makeCar(flare) {
  const group = new THREE.Group(), body = new THREE.Group(); group.add(body);
  const part = (g, geo, mat, x = 0, y = 0, z = 0, rx = 0, ry = 0, rz = 0) => {
    const m = new THREE.Mesh(geo, mat); m.position.set(x, y, z); m.rotation.set(rx, ry, rz); g.add(m); return m;
  };
  const std = (o) => new THREE.MeshStandardMaterial(o);
  const paintM = std({ color: 0xeef3f8, roughness: 0.36, metalness: 0.42, envMapIntensity: 1.25 });
  const glassM = std({ color: 0x141e29, roughness: 0.3, metalness: 0.3, envMapIntensity: 0.6 });
  const lampM = std({ color: 0xdff6ff, emissive: 0x9fe8ff, emissiveIntensity: 0.6, roughness: 0.4 });
  const tailM = std({ color: 0x6a1410, emissive: 0xff2414, emissiveIntensity: 0.3, roughness: 0.4 });
  const alloy = std({ color: 0xc9d1dc, metalness: 0.55, roughness: 0.32, emissive: 0x262c35, emissiveIntensity: 0.45 });
  const rubber = std({ color: 0x1d2025, roughness: 0.9, metalness: 0.05 });

  // the body's side outline, with its wheel arches, across the car's width
  const sh = new THREE.Shape(), ar = 0.56;
  sh.moveTo(-1.95, 0.32); sh.lineTo(-AX - ar, 0.32); sh.absarc(-AX, 0.32, ar, Math.PI, 0, true); sh.lineTo(AX - ar, 0.32);
  sh.absarc(AX, 0.32, ar, Math.PI, 0, true); sh.lineTo(1.9, 0.32); sh.quadraticCurveTo(2.0, 0.34, 2.0, 0.5); sh.lineTo(1.98, 0.78);
  sh.quadraticCurveTo(1.92, 0.92, 1.6, 0.97); sh.lineTo(0.95, 1.02); sh.quadraticCurveTo(0.55, 1.42, 0.05, 1.47); sh.lineTo(-1.25, 1.47);
  sh.quadraticCurveTo(-1.75, 1.45, -1.9, 1.15); sh.lineTo(-1.98, 0.62); sh.quadraticCurveTo(-1.99, 0.34, -1.95, 0.32);
  part(body, new THREE.ExtrudeGeometry(sh, { depth: 1.5, bevelEnabled: true, bevelThickness: 0.12, bevelSize: 0.1, bevelSegments: 4, curveSegments: 14 }).translate(0, 0, -0.75), paintM);
  const gl = new THREE.Shape(); gl.moveTo(0.85, 1.06); gl.quadraticCurveTo(0.5, 1.36, 0.05, 1.4); gl.lineTo(-1.2, 1.4);
  gl.quadraticCurveTo(-1.6, 1.38, -1.72, 1.12); gl.lineTo(0.85, 1.06);
  part(body, new THREE.ExtrudeGeometry(gl, { depth: 1.8, bevelEnabled: false }).translate(0, 0, -0.9), glassM);
  part(body, strip([1.02, 1.09], [0.595, 1.516], [0.06, 1.57], 0.0, 0.8, 1.42), glassM);
  part(body, strip([-1.254, 1.57], [-1.813, 1.548], [-1.989, 1.195], 0.18, 0.92, 1.42), glassM);
  for (const z of [0.5, -0.5]) {
    part(body, new THREE.BoxGeometry(0.05, 0.13, 0.36), tailM, -2.08, 0.88, z);
    part(body, new THREE.BoxGeometry(0.05, 0.1, 0.3), lampM, 2.1, 0.66, z);
  }
  // what a reader driving behind it sees: a bar of light between the lamps, the plate, a dark bumper; and the doors from the side
  const trim = std({ color: 0x161c22, roughness: 0.7, metalness: 0.1 }), seam = std({ color: 0x4a565e, roughness: 0.8 });
  part(body, new THREE.BoxGeometry(0.04, 0.035, 0.66), tailM, -2.082, 0.92, 0);
  part(body, new THREE.BoxGeometry(0.05, 0.15, 1.5), trim, -2.05, 0.42, 0);
  part(body, new THREE.BoxGeometry(0.03, 0.12, 0.44), std({ color: 0xdfe6ea, emissive: 0xb9c6cc, emissiveIntensity: 0.22, roughness: 0.5 }), -2.09, 0.66, 0);
  part(body, new THREE.BoxGeometry(0.02, 0.012, 1.36), seam, -2.084, 0.785, 0);
  for (const s of [1, -1]) {
    part(body, new THREE.BoxGeometry(0.075, 0.34, 0.02), paintM, -0.38, 1.24, 0.9 * s);
    for (const x of [0.62, -0.38, -1.02]) part(body, new THREE.BoxGeometry(0.014, x < -1 ? 0.2 : 0.62, 0.012), seam, x, x < -1 ? 0.95 : 0.72, 0.868 * s);
    for (const x of [-0.2, -0.86]) part(body, new THREE.BoxGeometry(0.2, 0.03, 0.03), seam, x, 0.92, 0.875 * s);
    part(body, new THREE.BoxGeometry(1.34, 0.09, 0.03), trim, 0, 0.37, 0.868 * s);
    part(body, new THREE.BoxGeometry(0.16, 0.12, 0.2), trim, 0.74, 1.1, 0.98 * s);
  }

  // the wheels: tyre, rim and five spokes
  const tread = new THREE.CylinderGeometry(R, R, 0.24, 32, 1, true).rotateX(Math.PI / 2), wall = new THREE.RingGeometry(0.245, R, 32);
  const rim = new THREE.TorusGeometry(0.245, 0.022, 8, 32), spoke = new THREE.BoxGeometry(0.055, 0.19, 0.03).translate(0, 0.14, 0);
  const cap = new THREE.CylinderGeometry(0.05, 0.05, 0.05, 14).rotateX(Math.PI / 2), disc = new THREE.CylinderGeometry(0.205, 0.205, 0.03, 28).rotateX(Math.PI / 2);
  const discM = std({ color: 0x5c626b, metalness: 0.6, roughness: 0.4 }), spins = [];
  for (const [x, z] of WHEELS) {
    const s = Math.sign(z), w = new THREE.Group(), spin = new THREE.Group(); w.position.set(x, R, z); group.add(w); w.add(spin); spins.push(spin);
    part(spin, tread, rubber); part(spin, wall, rubber, 0, 0, 0.12 * s, 0, s < 0 ? Math.PI : 0); part(spin, wall, rubber, 0, 0, -0.12 * s, 0, s > 0 ? Math.PI : 0);
    part(spin, rim, alloy, 0, 0, 0.105 * s); part(spin, cap, alloy, 0, 0, 0.105 * s);
    for (let k = 0; k < 5; k++) part(spin, spoke, alloy, 0, 0, 0.105 * s, 0, 0, (k * 2 * Math.PI) / 5);
    part(w, disc, discM, 0, 0, 0.045 * s);
  }

  // the dark under the car, and the light of its lamps
  const soft = (color, blending) => new THREE.MeshBasicMaterial({ map: flare, color, transparent: true, depthWrite: false, blending });
  const shade = document.createElement("canvas"); shade.width = shade.height = 64;
  const sx = shade.getContext("2d"), sg = sx.createRadialGradient(32, 32, 4, 32, 32, 32);
  sg.addColorStop(0, "rgba(0,0,0,0.9)"); sg.addColorStop(0.55, "rgba(0,0,0,0.6)"); sg.addColorStop(1, "rgba(0,0,0,0)"); sx.fillStyle = sg; sx.fillRect(0, 0, 64, 64);
  const under = part(group, new THREE.PlaneGeometry(5.4, 3.0).rotateX(-Math.PI / 2), new THREE.MeshBasicMaterial({ map: new THREE.CanvasTexture(shade), transparent: true, depthWrite: false }), 0, 0.035, 0);
  under.renderOrder = 1;
  const tails = [0.5, -0.5].map((z) => { const m = part(group, new THREE.PlaneGeometry(1.5, 1.5).rotateY(-Math.PI / 2), soft(0xff2a18, THREE.AdditiveBlending), -2.16, 0.88, z); m.renderOrder = 6; return m; });
  const redPool = part(group, new THREE.PlaneGeometry(4.2, 3.2).rotateX(-Math.PI / 2), soft(0xff2a18, THREE.AdditiveBlending), -3.3, 0.05, 0); redPool.renderOrder = 2;

  // the battery sign over the roof, filled to its charge
  const gauge = new THREE.Group(); gauge.position.set(-0.1, 2.3, 0); group.add(gauge);
  const frameM = std({ color: 0xe6edf3, roughness: 0.35, metalness: 0.15, emissive: 0x8a98a8, emissiveIntensity: 0.55 });
  const GO = 1.5, GH = 0.62, TH = 0.07, GW = GO - 2 * TH - 0.06;
  for (const [x, y, w, h] of [[0, (GH - TH) / 2, GO, TH], [0, -(GH - TH) / 2, GO, TH], [-(GO - TH) / 2, 0, TH, GH], [(GO - TH) / 2, 0, TH, GH], [GO / 2 + 0.045, 0, 0.09, 0.24]])
    part(gauge, new THREE.BoxGeometry(w, h, 0.1), frameM, x, y, 0);
  part(gauge, new THREE.BoxGeometry(GO - 2 * TH, GH - 2 * TH, 0.04), std({ color: 0x0b141d, roughness: 0.6 }), 0, 0, -0.02);
  const fill = part(gauge, new THREE.BoxGeometry(1, GH - 2 * TH - 0.06, 0.07), std({ color: 0x8ff3ff, emissive: 0x27c8f0, emissiveIntensity: 1.1, roughness: 0.4 }));

  const here = new THREE.Vector3();
  return {
    group,
    port: new THREE.Vector3(1.5, 0.78, 0.9),                 // where the cable goes in: the front wing, on the driver's side
    set({ roll = 0, charge = 0, gauge: g = 0, lamps = 1, tail = 0.5, face }) {
      for (const w of spins) w.rotation.z = -roll / R;
      lampM.emissiveIntensity = 0.3 + 1.7 * lamps; tailM.emissiveIntensity = 0.25 + 1.9 * tail;
      for (const t of tails) t.material.opacity = 0.75 * tail;
      redPool.material.opacity = 0.16 * tail;
      gauge.visible = g > 0.01; gauge.scale.setScalar(Math.max(0.001, 1 - Math.pow(1 - clamp01(g), 3)));
      const fw = GW * clamp01(charge); fill.scale.x = Math.max(0.001, fw); fill.position.x = -GW / 2 + fw / 2; fill.visible = charge > 0.005;
      if (face && gauge.visible) { group.getWorldPosition(here); gauge.rotation.y = Math.atan2(face.x - here.x, face.z - here.z) - group.rotation.y; }
    },
  };
}
