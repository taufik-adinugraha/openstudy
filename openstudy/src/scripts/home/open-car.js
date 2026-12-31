// The opening of the electric car study (/electric-car/): the glossy car, the charger and the hundred cubes of its stop on the road,
// on the turntable (open-stage.js). The cubes land, the cable is laid into the car's nose, and the battery fills.
//   opening(canvas, { data: { coal, gas, clean }, still, onMove, onLost })
import * as THREE from "three";
import { stage } from "./open-stage.js";
import { makeCar } from "./road-car.js";
import { charge } from "./road-charge.js";
import { VIOLET, clamp } from "./road-look.js";

const CAR = { x: -1.05, z: 1.95, a: -0.36, size: 1.2 }, CUBES = new THREE.Vector3(-0.1, 0, -2.45), POST = new THREE.Vector3(3.2, 0, 0.55), LOOK = new THREE.Vector3(0.4, 0, 14);

export const stand = (data) => ({ rim: VIOLET, long: 5.15, build({ env, flare, group }) {
  const car = makeCar({ env, flare }); car.group.position.set(CAR.x, 0, CAR.z); car.group.rotation.y = CAR.a; car.group.scale.setScalar(CAR.size); car.group.updateMatrix(); group.add(car.group);
  const [port, out] = car.nose.map((p) => p.clone().applyMatrix4(car.group.matrix)), stop = charge({ env, grid: data, port, out, wall: CUBES, post: POST, look: LOOK, cube: 0.45, hand: -1, inside: true }); group.add(stop.group);
  return { points: [-1, 1].map((s) => new THREE.Vector3(s * 2.7, stop.height + 0.05, 0).add(CUBES)), set(t, clock, { yaw, eye }) {
    const wall = clamp(t / 1.9), plug = clamp((t - 1.9) / 0.7), full = clamp((t - 2.53) / 2.6);
    car.set({ charge: full, gauge: plug, lamps: 0.45, spill: 0, glow: 1.4, face: eye, turn: yaw }); stop.set({ wall, plug, charge: full, clock });
  } };
} });
export const opening = (canvas, { data, ...o }) => stage(canvas, { ...o, ...stand(data) });
