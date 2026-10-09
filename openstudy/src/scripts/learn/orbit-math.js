// Orbit facts the lesson on /learn/orbits/ states in words, worked out from an element set
// instead of typed: whether an orbit is sun-synchronous, the local time it crosses the
// equator, and how many days it takes to come back over the same track.
//
// The orbit is turned only by the Earth's bulge (J2), with SGP4's own recovery of the mean
// motion from the element set. That is enough here: on the 2 October 2026 element sets it
// gives Landsat 8 and 9 sixteen days and 233 orbits, Sentinel-2 ten days and 143, Sentinel-1
// twelve days and 175 (the agencies' own figures), and the crossing times the inventory
// quotes for Terra, Aqua, Suomi NPP and Sentinel-5P to the minute.

const MU = 398600.4418, RE = 6378.137, J2 = 1.08262668e-3, WE = 7.2921158553e-5;
const DEG = Math.PI / 180;
// How far the sun moves east along the equator in a day, on average (degrees).
export const SUN_RATE = 360 / 365.2422;

export function epochMs(tle1) {
  const yy = +tle1.slice(18, 20), doy = parseFloat(tle1.slice(20, 32));
  return Date.UTC(yy < 57 ? 2000 + yy : 1900 + yy, 0, 1) + (doy - 1) * 86400000;
}

// Mean elements and how the orbit turns: `nodeRate` is how fast the orbit plane swings
// round (degrees a day); `nodalS` one lap from equator to equator (seconds).
export function meanOrbit(tle1, tle2) {
  const inc = parseFloat(tle2.slice(8, 16)) * DEG;
  const raan = parseFloat(tle2.slice(17, 25));
  const e = parseFloat("0." + tle2.slice(26, 33).trim());
  const nk = parseFloat(tle2.slice(52, 63)) * 2 * Math.PI / 86400;
  const ck2 = 0.5 * J2, beta = Math.sqrt(1 - e * e), x3 = 3 * Math.cos(inc) ** 2 - 1;
  const a1 = Math.cbrt(MU / (nk * nk)) / RE;
  const d1 = 1.5 * ck2 * x3 / (a1 * a1 * beta ** 3);
  const ao = a1 * (1 - d1 * (1 / 3 + d1 * (1 + (134 / 81) * d1)));
  const n0 = nk / (1 + 1.5 * ck2 * x3 / (ao * ao * beta ** 3));
  const a = Math.cbrt(MU / (n0 * n0)), k = (RE / (a * (1 - e * e))) ** 2, s2 = Math.sin(inc) ** 2;
  const dM = n0 * (1 + 1.5 * J2 * k * beta * (1 - 1.5 * s2));
  const dW = 0.75 * n0 * J2 * k * (4 - 5 * s2);
  const dO = -1.5 * n0 * J2 * k * Math.cos(inc);
  return { incDeg: inc / DEG, e, raanDeg: raan, aKm: a, epochMs: epochMs(tle1),
    nodalS: (2 * Math.PI) / (dM + dW), nodeRate: (dO / DEG) * 86400, nodeRad: dO };
}

// Sun-synchronous: the plane turns with the sun, so each pass over a place comes at the same
// local time. Within 2% of the sun's pace; Terra and Aqua, drifting since they stopped
// correcting their orbits, fall outside it.
export const isSunSync = (m) => !!m && Math.abs(m.nodeRate - SUN_RATE) < 0.02 * SUN_RATE;

// Local mean solar time (hours) at which the orbit crosses the equator heading north, at the
// element set's epoch. The southbound crossing is twelve hours away.
export function ascendingNodeTime(m) {
  const n = m.epochMs / 86400000 + 2440587.5 - 2451545.0;
  const sunRA = 280.46 + 0.9856474 * n;                       // the mean sun
  return ((((12 + (m.raanDeg - sunRA) / 15) % 24) + 24) % 24);
}
export const descendingNodeTime = (m) => (ascendingNodeTime(m) + 12) % 24;

// Days until the ground track repeats, and the orbits flown meanwhile: the first whole
// number of days within `maxDays` holding a whole number of laps (to `tol` of a lap).
export function repeatCycle(m, maxDays = 30, tol = 0.03) {
  const perDay = (2 * Math.PI / (WE - m.nodeRad)) / m.nodalS;
  for (let d = 1; d <= maxDays; d++) {
    const laps = perDay * d;
    if (Math.abs(laps - Math.round(laps)) < tol) return { days: d, orbits: Math.round(laps) };
  }
  return null;
}

// "10:30" from 10.5, rounded to `step` minutes.
export function clock(h, step = 5) {
  const m = Math.round((h * 60) / step) * step;
  const hh = Math.floor(m / 60) % 24, mm = m % 60;
  return `${String(hh).padStart(2, "0")}:${String(mm).padStart(2, "0")}`;
}

// A ratio in words for prose: "about a quarter", "more than half". Used where a sentence
// compares two computed lengths, so the words follow the numbers.
const FRACTIONS = [[1 / 10, "a tenth"], [1 / 8, "an eighth"], [1 / 6, "a sixth"], [1 / 5, "a fifth"],
  [1 / 4, "a quarter"], [1 / 3, "a third"], [1 / 2, "half"], [2 / 3, "two-thirds"], [3 / 4, "three-quarters"]];
export function fractionWords(x) {
  if (!(x > 0) || x >= 0.9) return null;
  let best = FRACTIONS[0];
  for (const f of FRACTIONS) if (Math.abs(f[0] - x) < Math.abs(best[0] - x)) best = f;
  if (Math.abs(best[0] - x) / best[0] <= 0.08) return `about ${best[1]}`;
  const below = [...FRACTIONS].reverse().find((f) => f[0] < x);
  return below ? `more than ${below[1]}` : `less than ${FRACTIONS[0][1]}`;
}
