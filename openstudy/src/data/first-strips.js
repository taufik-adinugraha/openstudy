// The strips the opening of "Where the satellites are" lays on the Earth (/learn/orbits/, scripts/home/open-strips.js): where Sentinel-2B's
// camera looks, lap after lap, from the satellite's own orbit (data/orbits.json) and the true width of its strip.
//   firstStrips({ tle1, tle2, swath, place: [lat, lon] })
//     { days, laps, tilt, half, over, at(lap) }
// The pattern closes: after `laps` laps, `days` days, the satellite is back over its first track (scripts/learn/orbit-math.js). A lap
// begins where it crosses the equator heading north; tilt: how far the orbit leans from the equator; half: half the strip's width, seen
// from the Earth's centre (radians). at(lap): the place under it, in degrees; turn: how far
// the Earth turns in one lap (radians). over: the first lap, with its fraction, on which the place lies in the strip.
import { epochMs, meanOrbit, repeatCycle } from "../scripts/learn/orbit-math.js";

const RAD = Math.PI / 180, R = 6371;
export const vec = (lat, lon) => { const c = Math.cos(lat * RAD); return [c * Math.cos(lon * RAD), Math.sin(lat * RAD), -c * Math.sin(lon * RAD)]; };       // as the globe in space.js has it: y to the north pole
// the part of a lap on which it looks at a sunlit Earth: heading south, from the far north to 56° south, where its land pictures end
export const SEES = [0.25, 0.658];

export function firstStrips({ tle1, tle2, swath, place }) {
  const m = meanOrbit(tle1, tle2), { days, orbits: laps } = repeatCycle(m), tilt = m.incDeg * RAD, turn = (360 * days) / laps, half = swath / 2 / R;
  const n = epochMs(tle1) / 86400000 + 2440587.5 - 2451545, stars = 280.46061837 + 360.98564736629 * n, since = (parseFloat(tle2.slice(34, 42)) + parseFloat(tle2.slice(43, 51))) % 360;       // how far the Earth had turned, and how far along its lap the satellite was
  const node = m.raanDeg - stars + (since / 360) * turn;
  const at = (lap) => { const u = 2 * Math.PI * (lap - Math.floor(lap)); return [Math.asin(Math.sin(tilt) * Math.sin(u)) / RAD, ((((node - turn * lap + Math.atan2(Math.cos(tilt) * Math.sin(u), Math.cos(u)) / RAD) % 360) + 540) % 360) - 180]; };
  const p = vec(...place), near = (lap) => vec(...at(lap)).reduce((a, v, i) => a + v * p[i], 0); let over = null;
  for (let l = 0; l < laps && over === null; l++) { let best = -2, w = 0; for (let f = SEES[0]; f < SEES[1]; f += 0.0005) { const c = near(l + f); if (c > best) { best = c; w = l + f; } } if (Math.acos(best) < 0.92 * half) over = w; }
  return { days, laps, tilt, turn: turn * RAD, half, over, at };
}
// the two edges of its strip at that point of a lap, as directions from the Earth's centre
export function edges({ at, half }, lap) {
  const a = vec(...at(lap)), b = vec(...at(lap + 1e-4)), n = [b[1] * a[2] - b[2] * a[1], b[2] * a[0] - b[0] * a[2], b[0] * a[1] - b[1] * a[0]], l = Math.hypot(...n), c = Math.cos(half), s = Math.sin(half) / l;
  return [-1, 1].map((side) => a.map((v, i) => c * v + side * s * n[i]));
}
