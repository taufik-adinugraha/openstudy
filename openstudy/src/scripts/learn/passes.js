// Two questions the globe raises and answers only slowly, computed from the same orbits:
//
//   1. At what local time does each satellite cross Indonesia?  One week of passes.
//   2. How often does each one actually record Jakarta?  Sixteen days, which is one full
//      repeat cycle for Landsat, so the slowest satellite completes its pattern.
//
// "Records Jakarta" means Jakarta falls inside the imaged strip as the satellite goes by
// -- off to the radar's own side, for side-looking radar (strip.js) -- and, for instruments
// that need sunlight, that Jakarta is in daylight at the time. It is where the instrument
// COULD look. Real missions also switch instruments on by plan, mostly over land, so a
// real archive can hold fewer scenes than this, never more.
//
// 3. When does each one pass over the pin at all -- rise, highest point, set -- how
//    high it climbs, and how far away it is at its closest? Visible is not recorded:
//    a satellite low on the horizon can be 3,000 km away and image nothing near you.
//
// One-minute steps, run in slices of a few milliseconds so the globe above keeps turning
// on a slow phone: 23,040 SGP4 evaluations per satellite for sixteen days. `ids` limits the
// run to the satellites asked about, so the cost follows what is shown.

import { twoline2satrec, propagate, gstime, eciToEcf } from "satellite.js";
import { sunEci } from "./sun.js";
import { stripSpan, inStrip } from "./strip.js";
import { SATELLITES } from "../../data/satellites.js";

const R = 6371;
const BOX = { w: 95, s: -11, e: 141, n: 6 };           // Indonesia, generously
const JAKARTA = [-6.2, 106.85];
const unit = (v) => { const m = Math.hypot(v[0], v[1], v[2]); return [v[0] / m, v[1] / m, v[2] / m]; };
const dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
const cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
const deg = Math.PI / 180;
const toVec = ([la, lo]) => [Math.cos(la * deg) * Math.cos(lo * deg), Math.cos(la * deg) * Math.sin(lo * deg), Math.sin(la * deg)];

function sunEcf(ms) {
  const f = eciToEcf(sunEci(ms), gstime(new Date(ms)));
  return unit([f.x, f.y, f.z]);
}

// `target` is any [lat, lon]: the sim's pin moves it. passDays: 0 skips the Indonesia
// crossing times, which do not depend on the target and need computing only once.
// Returns a cancel function, so a pin moved mid-calculation abandons the stale run.
export function computeLooks(orbits, { startMs, passDays = 7, lookDays = 16, target = JAKARTA, ids = null, onProgress, onDone }) {
  const J = toVec(target);
  let cancelled = false;
  const want = ids ? new Set([...ids].map(Number)) : null;
  const sats = orbits.sats
    .filter((s) => SATELLITES[s.id] && !SATELLITES[s.id].geostationary && (!want || want.has(s.id)))
    .map((s) => { try { return { id: s.id, meta: SATELLITES[s.id], span: stripSpan(SATELLITES[s.id]), rec: twoline2satrec(s.tle1, s.tle2),
      prev: null, inBox: [], passes: [], looks: [], ahead: null, visits: [], vis: null }; } catch (e) { return null; } })
    .filter(Boolean);
  // The pin's own frame, for passes over it: position on the ground, and east/north there.
  const JR = [J[0] * R, J[1] * R, J[2] * R];
  const EAST = unit(cross([0, 0, 1], J)), NORTH = cross(J, EAST);
  function look(s, ms) {
    // Elevation, slant range and azimuth of satellite s from the pin at time ms.
    const pv = propagate(s.rec, new Date(ms));
    if (!pv || !pv.position || typeof pv.position === "boolean") return null;
    const f = eciToEcf(pv.position, gstime(new Date(ms)));
    const d = [f.x - JR[0], f.y - JR[1], f.z - JR[2]], km = Math.hypot(d[0], d[1], d[2]);
    const el = Math.asin(dot(d, J) / km) / deg;
    const az = ((Math.atan2(dot(d, EAST), dot(d, NORTH)) / deg) + 360) % 360;
    const sub = unit([f.x, f.y, f.z]);
    return { el, km, az, groundKm: Math.acos(Math.max(-1, Math.min(1, dot(sub, J)))) * R };
  }
  // One-minute steps find a pass; they cannot find its peak. Near the zenith a satellite
  // 800 km up crosses some 32 degrees of sky a minute, so the top is re-scanned every 5 s.
  function refine(s, t) {
    let best = null;
    for (let dt = -90000; dt <= 90000; dt += 5000) {
      const l = look(s, t + dt); if (l && (!best || l.el > best.el)) best = { ...l, t: t + dt };
    }
    return best;
  }
  const steps = lookDays * 1440;
  const total = steps * sats.length;
  let si = 0, k = 0, done = 0;
  const sunCache = new Map();
  const sunAt = (m) => { const key = Math.floor(m / 600000); if (!sunCache.has(key)) sunCache.set(key, sunEcf(m)); return sunCache.get(key); };

  function slice() {
    if (cancelled) return;
    const t0 = performance.now();
    while (si < sats.length && performance.now() - t0 < 8) {
      const s = sats[si];
      for (let n = 0; n < 400 && k < steps; n++, k++) {
        const ms = startMs + k * 60000;
        const pv = propagate(s.rec, new Date(ms));
        if (!pv || !pv.position || typeof pv.position === "boolean") { s.prev = null; continue; }
        const f = eciToEcf(pv.position, gstime(new Date(ms)));
        const p = unit([f.x, f.y, f.z]);
        const lat = Math.asin(p[2]) / deg, lon = Math.atan2(p[1], p[0]) / deg;

        // 0. is it above the pin's horizon? Track each pass from rise to set.
        {
          const d = [f.x - JR[0], f.y - JR[1], f.z - JR[2]], km = Math.hypot(d[0], d[1], d[2]);
          const el = Math.asin(dot(d, J) / km) / deg;
          if (el > 0) {
            if (!s.vis) s.vis = { rise: ms, peakT: ms, peakEl: el };
            else if (el > s.vis.peakEl) { s.vis.peakT = ms; s.vis.peakEl = el; }
          } else if (s.vis) {
            const top = refine(s, s.vis.peakT);
            if (top) s.visits.push({ rise: s.vis.rise, set: ms, peak: top.t, el: top.el, km: top.km,
              az: top.az, groundKm: top.groundKm, north: pv.velocity.z > 0 });
            s.vis = null;
          }
        }

        // 1. passes over Indonesia, first week only
        if (k < passDays * 1440) {
          const inside = lon >= BOX.w && lon <= BOX.e && lat >= BOX.s && lat <= BOX.n;
          if (inside) s.inBox.push([ms, lon, pv.velocity.z]);
          else if (s.inBox.length) {
            const [m, lo, vz] = s.inBox[s.inBox.length >> 1];
            const d = new Date(m);
            const lst = (((d.getUTCHours() + d.getUTCMinutes() / 60 + lo / 15) % 24) + 24) % 24;
            s.passes.push({ lst, south: vz < 0, ms: m });
            s.inBox = [];
          }
        }

        // 2. does this pass put Jakarta inside the strip?
        if (s.prev && s.span) {
          let fw = [p[0] - s.prev[0], p[1] - s.prev[1], p[2] - s.prev[2]];
          const along = dot(fw, p); fw = unit([fw[0] - along * p[0], fw[1] - along * p[1], fw[2] - along * p[2]]);
          const ahead = dot(J, fw) > 0;
          if (s.ahead === true && !ahead && dot(J, p) > 0.75) {       // just went abeam, same side of Earth
            const right = cross(fw, p);
            const km = Math.asin(Math.max(-1, Math.min(1, dot(J, right)))) * R;
            const lit = !s.meta.daylightOnly || dot(J, sunAt(ms)) > 0;
            if (inStrip(s.span, km) && lit) s.looks.push(ms);
          }
          s.ahead = ahead;
        }
        s.prev = p;
      }
      if (k >= steps) { done += steps; si++; k = 0; }
    }
    onProgress?.(total ? (done + k) / total : 1);
    if (si < sats.length) setTimeout(slice, 0);
    else {
      // A pass "records" the pin when one of the looks found above falls inside it.
      for (const s of sats) for (const v of s.visits) v.records = s.looks.some((t) => t >= v.rise - 60000 && t <= v.set + 60000);
      onDone?.(Object.fromEntries(sats.map((s) => [s.id, { passes: s.passes, looks: s.looks, visits: s.visits }])));
    }
  }
  setTimeout(slice, 0);
  return () => { cancelled = true; };
}
