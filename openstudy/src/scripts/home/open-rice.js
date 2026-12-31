// The opening of the El Niño and rice study (/elnino/): the field of its stop on the road, on the turntable (open-stage.js). A hundred
// sheaves, one for each percent of the January-April harvest of the year before the fall: those that did not come sink, and those
// that the rest of the crop year made up rise again, in mint. The palms are only there to look at.
//   opening(canvas, { data: { came, late, lost }, still, onMove, onLost })
import * as THREE from "three";
import { stage } from "./open-stage.js";
import { palm, rice } from "./road-stops.js";

const SIZE = 12.9, LONG = 5.4, PALMS = [[-10.7, -2.6, 0.84, 2.6], [-10.3, 0.9, 0.62, 3.6], [-2.2, -10.7, 0.78, 1.2], [1.6, -10.9, 0.96, 0.2], [10.8, -1.4, 0.7, 5.6]];

export const stand = (data) => ({ size: SIZE, rim: "#B9D95A", top: "#2F6A5C", tilt: 0.5, long: LONG, build({ env, group }) {
  const field = rice({ env }, data, { alone: true }); group.add(field.group);
  const m = new THREE.InstancedMesh(palm(), new THREE.MeshPhysicalMaterial({ vertexColors: true, roughness: 0.3, clearcoat: 0.7, clearcoatRoughness: 0.1, envMap: env, envMapIntensity: 0.7, side: THREE.DoubleSide }), PALMS.length), M = new THREE.Matrix4(), Q = new THREE.Quaternion(), Y = new THREE.Vector3(0, 1, 0);
  PALMS.forEach(([x, z, s, a], i) => m.setMatrixAt(i, M.compose(new THREE.Vector3(x, 0, z), Q.setFromAxisAngle(Y, a), new THREE.Vector3(s, s, s)))); m.castShadow = m.receiveShadow = true; m.frustumCulled = false; group.add(m);
  return { points: [new THREE.Vector3(1.6, 7.4, -10.9), new THREE.Vector3(-10.7, 6.5, -2.6)], set(t) { field.set(t / LONG); } };
} });
export const opening = (canvas, { data, ...o }) => stage(canvas, { ...o, ...stand(data) });
