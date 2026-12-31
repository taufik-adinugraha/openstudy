// What stands at the electric car's stop: a hundred polished cubes, one for each percent of the electricity on the public grid, a
// charger, and the cable that runs from them to the car. Drawn twice from this one file: on the road (road.js) and as the
// opening of the study's own page (open-car.js).
//
//   const c = charge({ env, grid: { coal, gas, clean }, port, wall, post, look });     c.group; c.set({ wall, plug, charge, clock })
//
// port: where the cable goes into the car, and out a point before it that the cable passes (then a plug is drawn); wall, post: where the cubes and the charger stand; look: the point both turn to; all in
// metres on the ground of whatever the group is put in. cube is a cube's size, hand the side of the charger (1 its left, -1 its
// right, as the reader sees it from the front) that the cable leaves from; inside, it goes up through the charger. In set(), wall 0..1 lands the cubes, plug 0..1 lays the
// cable, charge 0..1 lets the light run along it, and clock is the seconds that move it.
import * as THREE from "three";
import { CLEAN, COAL, GAS, INK, MINT, VIOLET, clamp, lacquer, lin, roundBox, smooth } from "./road-look.js";

export function charge({ env, grid, port, out, wall: W0, post: C, look, cube: s = 0.62, hand = 1, inside = false }) {
  const group = new THREE.Group(), Y = new THREE.Vector3(0, 1, 0), ink = lacquer(env, INK, { envMapIntensity: 1.3 }), shell = lacquer(env, "#F4FAF9", { roughness: 0.22, envMapIntensity: 1.2 });
  const face = Math.atan2(look.x - W0.x, look.z - W0.z), q = s + 0.06;
  const m = new THREE.InstancedMesh(roundBox(s, s, s, 0.15 * (s / 0.62), 3), lacquer(env, "#FFFFFF"), 100), c = new THREE.Color();
  m.material.onBeforeCompile = (f) => { f.fragmentShader = f.fragmentShader.replace("#include <emissivemap_fragment>", "#include <emissivemap_fragment>\n totalEmissiveRadiance = diffuseColor.rgb * 0.26;"); };        // (a little light of its own, so that its colour reads in the dark)
  for (let i = 0; i < 100; i++) m.setColorAt(i, c.set(i < grid.coal ? COAL : i < grid.coal + grid.gas ? GAS : CLEAN));
  m.frustumCulled = false; m.castShadow = true; m.receiveShadow = true; m.position.set(W0.x, 0.24 + s / 2, W0.z); m.rotation.y = face; group.add(m);
  const put = (geo, mat, x, y, z, g = group) => { const o = new THREE.Mesh(geo, mat); o.position.set(x, y, z); o.castShadow = o.receiveShadow = true; g.add(o); return o; };
  put(roundBox(10 * q + 0.7, 0.5, 1.5, 0.12, 3), shell, W0.x, -0.01, W0.z).rotation.y = face; put(roundBox(10 * q + 0.86, 0.2, 1.66, 0.09, 2), ink, W0.x, -0.06, W0.z).rotation.y = face;
  const ch = new THREE.Group(); ch.position.copy(C); ch.rotation.y = Math.atan2(look.x - C.x, look.z - C.z); group.add(ch);
  put(roundBox(1.1, 0.16, 0.9, 0.07, 3), ink, 0, 0.08, 0, ch); put(roundBox(0.82, 2.05, 0.5, 0.2, 5), shell, 0, 1.14, 0, ch); put(roundBox(0.56, 0.74, 0.06, 0.028, 3), ink, 0, 1.56, 0.245, ch).castShadow = false;
  const led = new THREE.MeshStandardMaterial({ color: lin("#BFFFF0"), emissive: lin(MINT), emissiveIntensity: 1.2, roughness: 0.3 }); for (let k = 0; k < 3; k++) put(roundBox(0.3, 0.07, 0.03, 0.014, 1), led, 0, 1.42 + k * 0.14, 0.285, ch).castShadow = false;
  put(roundBox(0.84, 0.07, 0.52, 0.03, 2), lacquer(env, VIOLET), 0, 0.72, 0, ch);
  const side = new THREE.Vector3(0.42 * hand, 1.05, 0.06).applyAxisAngle(Y, ch.rotation.y).add(C), mid = side.clone().lerp(out ?? port, 0.5); mid.y = 0.12;
  const foot = new THREE.Vector3(W0.x, 0.1, W0.z).lerp(new THREE.Vector3(C.x, 0.1, C.z), 0.14), low = foot.clone().lerp(C, 0.55); low.y = 0.09;
  const up = inside ? [new THREE.Vector3(0, 0.12, -0.2), new THREE.Vector3(0, 0.6, -0.02)].map((v) => v.applyAxisAngle(Y, ch.rotation.y).add(C)) : [new THREE.Vector3(C.x, 0.1, C.z).lerp(side, 0.6).setY(0.2)];
  const line = new THREE.CatmullRomCurve3([foot, low, ...up, side, mid, ...(out ? [out] : []), port], false, "centripetal");
  const cable = put(new THREE.TubeGeometry(line, 140, 0.055, 12), lacquer(env, VIOLET), 0, 0, 0), full = cable.geometry.index.count;
  const flow = new THREE.InstancedMesh(new THREE.SphereGeometry(0.095, 16, 12), new THREE.MeshStandardMaterial({ color: lin("#D9FFF6"), emissive: lin("#7DFFE4"), emissiveIntensity: 0.9, roughness: 0.15 }), 9); flow.frustumCulled = false; group.add(flow);

  let grip = null; if (out) {                                  // a plug in the socket, where the socket is in the reader's sight
    const way = out.clone().sub(port).normalize(); grip = new THREE.Group(); grip.position.copy(port); grip.quaternion.setFromUnitVectors(Y, way); group.add(grip);
    put(new THREE.CylinderGeometry(0.115, 0.125, 0.1, 28), ink, 0, 0, 0, grip); put(new THREE.CapsuleGeometry(0.085, 0.2, 8, 20), shell, 0, 0.17, 0, grip); put(new THREE.TorusGeometry(0.086, 0.018, 8, 28).rotateX(Math.PI / 2), lacquer(env, VIOLET), 0, 0.2, 0, grip);
  }

  const dummy = new THREE.Object3D(); let landed;
  const land = (k) => {                                        // the cubes land from the bottom row up, each with a small settle
    if (landed === k) return; landed = k;
    for (let i = 0; i < 100; i++) {
      const col = i % 10, row = Math.floor(i / 10), t = clamp((k * 1.3 - i / 100) / 0.3), e = 1 - (1 - t) ** 3, dip = -0.07 * Math.sin(Math.PI * clamp((t - 0.72) / 0.28)) * (row ? 1 : 0.4);
      dummy.position.set((col - 4.5) * q, row * q + (1 - e) * 3.2 + dip * 0.4, 0); dummy.scale.setScalar(Math.max(0.0001, smooth(t, 0, 0.25))); dummy.updateMatrix(); m.setMatrixAt(i, dummy.matrix);
    }
    m.instanceMatrix.needsUpdate = true;
  };
  return { group, height: 0.24 + 10 * q, set({ wall = 1, plug = 1, charge: run = 1, clock = 0 }) {
    land(wall); cable.visible = plug > 0.01; if (grip) { grip.visible = plug > 0.7; grip.scale.setScalar(Math.max(0.001, smooth(plug, 0.7, 1))); } cable.geometry.setDrawRange(0, Math.floor((full * smooth(plug, 0, 0.9)) / 72) * 72); flow.visible = plug > 0.95; if (!flow.visible) return;
    for (let i = 0; i < 9; i++) { line.getPointAt((i / 9 + clock * 0.14) % 1, dummy.position); dummy.scale.setScalar(smooth(run, 0, 0.12)); dummy.updateMatrix(); flow.setMatrixAt(i, dummy.matrix); } flow.instanceMatrix.needsUpdate = true;
  } };
}
