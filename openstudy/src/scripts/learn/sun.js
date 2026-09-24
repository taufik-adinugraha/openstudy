// Where the sun is, as a unit vector in the same inertial frame SGP4 positions use.
//
// The low-precision formula from the Astronomical Almanac: good to about 0.01 degrees
// for decades either side of 2000, which on a globe 700 pixels across is far below a
// single pixel. satellite.js 7 ships a sun function, but it also ships a WebAssembly
// build with worker threads that Vite cannot bundle for a browser; 5.0 is pure
// JavaScript and has no sun, so these ten lines stand in for it.

const DEG = Math.PI / 180;

export function sunEci(ms) {
  const n = ms / 86400000 + 2440587.5 - 2451545.0;          // days since J2000.0
  const L = (280.46 + 0.9856474 * n) * DEG;                 // mean longitude
  const g = (357.528 + 0.9856003 * n) * DEG;                // mean anomaly
  const lam = L + (1.915 * Math.sin(g) + 0.02 * Math.sin(2 * g)) * DEG;   // ecliptic longitude
  const eps = (23.439 - 0.0000004 * n) * DEG;               // obliquity of the ecliptic
  return { x: Math.cos(lam), y: Math.cos(eps) * Math.sin(lam), z: Math.sin(eps) * Math.sin(lam) };
}
