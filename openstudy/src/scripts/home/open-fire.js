// The opening of the fire study (/fire/): the row of flames of its stop on the road, on the turntable (open-stage.js). A flame for each
// fire season, as tall as its count of fire detections; the season with the most and the last one burn brighter. The burnt trees
// behind them are only there to look at.
//   opening(canvas, { data: [[year, detections], ...], still, onMove, onLost })
import * as THREE from "three";
import { stage } from "./open-stage.js";
import { fire } from "./road-stops.js";

const LONG = 3.6;

export const stand = (data) => ({ size: 12.7, rim: "#FF6B35", top: "#4A342D", tilt: 0.23, long: LONG, build({ env, flare, group }) {
  const row = fire({ env, glow: flare }, data, { alone: true }); row.group.position.z = -1.6; group.add(row.group);
  return { points: [-6.4, 6.4].map((x) => new THREE.Vector3(x, 9.3, -1.6)), set(t, clock) { row.set(t / LONG, clock); } };
} });
export const opening = (canvas, { data, ...o }) => stage(canvas, { ...o, ...stand(data) });
