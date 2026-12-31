// The opening of the forest study (/forest/): the stumps of its stop on the road, on the turntable (open-stage.js). A stump for every
// 10,000 hectares of old-growth forest lost: on the right those of the peak year, on the left those of the last year, whose trees
// fall one by one. The trees behind them are only there to look at.
//   opening(canvas, { data: { then: { year, n }, now: { year, n } }, still, onMove, onLost })
import * as THREE from "three";
import { stage } from "./open-stage.js";
import { forest } from "./road-stops.js";

const SIZE = 11.6, LONG = 5.6;

export const stand = (data) => ({ size: SIZE, rim: "#3FCB8C", top: "#46573F", tilt: 0.46, long: LONG, build({ env, group }) {
  const wood = forest({ env }, data, { round: SIZE }); group.add(wood.group);
  return { points: [-4, 0, 4].map((x) => new THREE.Vector3(x, 7.0, -9.4)), set(t) { wood.set(t / LONG); } };
} });
export const opening = (canvas, { data, ...o }) => stage(canvas, { ...o, ...stand(data) });
