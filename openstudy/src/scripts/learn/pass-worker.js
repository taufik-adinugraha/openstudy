// Passes over a place, worked out off the page's main thread for /learn/orbits/.
//
// The same calculation as passes.js -- one-minute steps over sixteen days, a pass found
// from rise to set and its peak re-scanned every five seconds, "records" meaning the place
// falls inside the strip as the satellite goes abeam (and in daylight, for an instrument
// that needs it) -- but one satellite at a time, each sent back the moment it is done, so
// the page can show the first ones while the rest are still running. The page caches what
// comes back, per satellite, and asks only for what it does not have.
//
// A newer job replaces an older one: the loop yields between satellites, reads the newest
// job number, and drops the stale one.
//
// The page sends everything a satellite needs ({ id, tle1, tle2, span, daylightOnly }), so
// this worker never loads the satellite inventory.

import { twoline2satrec, propagate, gstime, eciToEcf } from "satellite.js";
import { sunEci } from "./sun.js";
import { inStrip } from "./strip.js";

const R = 6371;
const BOX = { w: 95, s: -11, e: 141, n: 6 };           // Indonesia, generously (as passes.js)
const deg = Math.PI / 180;
const unit = (v) => { const m = Math.hypot(v[0], v[1], v[2]); return [v[0] / m, v[1] / m, v[2] / m]; };
const dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
const cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
const toVec = ([la, lo]) => [Math.cos(la * deg) * Math.cos(lo * deg), Math.cos(la * deg) * Math.sin(lo * deg), Math.sin(la * deg)];

const sunCache = new Map();
function sunAt(ms) {
  const key = Math.floor(ms / 600000);
  let v = sunCache.get(key);
  if (!v) {
    if (sunCache.size > 20000) sunCache.clear();
    const f = eciToEcf(sunEci(ms), gstime(new Date(ms)));
    v = unit([f.x, f.y, f.z]); sunCache.set(key, v);
  }
  return v;
}

function onePlace(sat, { target, startMs, lookDays, passDays }) {
  let rec;
  try { rec = twoline2satrec(sat.tle1, sat.tle2); } catch (e) { return { passes: [], looks: [], visits: [] }; }
  const J = toVec(target), JR = [J[0] * R, J[1] * R, J[2] * R];
  const EAST = unit(cross([0, 0, 1], J)), NORTH = cross(J, EAST);
  const look = (ms) => {
    const pv = propagate(rec, new Date(ms));
    if (!pv || !pv.position || typeof pv.position === "boolean") return null;
    const f = eciToEcf(pv.position, gstime(new Date(ms)));
    const d = [f.x - JR[0], f.y - JR[1], f.z - JR[2]], km = Math.hypot(d[0], d[1], d[2]);
    const sub = unit([f.x, f.y, f.z]);
    return { el: Math.asin(dot(d, J) / km) / deg, km, az: ((Math.atan2(dot(d, EAST), dot(d, NORTH)) / deg) + 360) % 360,
      groundKm: Math.acos(Math.max(-1, Math.min(1, dot(sub, J)))) * R };
  };
  // One-minute steps find a pass, not its peak: near the zenith a low satellite crosses
  // some 32 degrees of sky a minute, so the top is re-scanned every 5 s.
  const refine = (t) => {
    let best = null;
    for (let dt = -90000; dt <= 90000; dt += 5000) { const l = look(t + dt); if (l && (!best || l.el > best.el)) best = { ...l, t: t + dt }; }
    return best;
  };
  const passes = [], looks = [], visits = [];
  let prev = null, ahead = null, vis = null, inBox = [];
  const steps = lookDays * 1440;
  for (let k = 0; k < steps; k++) {
    const ms = startMs + k * 60000;
    const pv = propagate(rec, new Date(ms));
    if (!pv || !pv.position || typeof pv.position === "boolean") { prev = null; continue; }
    const f = eciToEcf(pv.position, gstime(new Date(ms)));
    const p = unit([f.x, f.y, f.z]);
    // above the place's horizon: each pass from rise to set
    const d = [f.x - JR[0], f.y - JR[1], f.z - JR[2]], km = Math.hypot(d[0], d[1], d[2]);
    const el = Math.asin(dot(d, J) / km) / deg;
    if (el > 0) {
      if (!vis) vis = { rise: ms, peakT: ms, peakEl: el };
      else if (el > vis.peakEl) { vis.peakT = ms; vis.peakEl = el; }
    } else if (vis) {
      const top = refine(vis.peakT);
      if (top) visits.push({ rise: vis.rise, set: ms, peak: top.t, el: top.el, km: top.km, az: top.az, groundKm: top.groundKm, north: pv.velocity.z > 0 });
      vis = null;
    }
    // crossings of Indonesia, for the week of crossing times
    if (k < passDays * 1440) {
      const lat = Math.asin(p[2]) / deg, lon = Math.atan2(p[1], p[0]) / deg;
      if (lon >= BOX.w && lon <= BOX.e && lat >= BOX.s && lat <= BOX.n) inBox.push([ms, lon, pv.velocity.z]);
      else if (inBox.length) {
        const [m, lo, vz] = inBox[inBox.length >> 1], t = new Date(m);
        passes.push({ lst: (((t.getUTCHours() + t.getUTCMinutes() / 60 + lo / 15) % 24) + 24) % 24, south: vz < 0, ms: m });
        inBox = [];
      }
    }
    // does this pass put the place inside the strip?
    if (prev && sat.span) {
      let fw = [p[0] - prev[0], p[1] - prev[1], p[2] - prev[2]];
      const al = dot(fw, p); fw = unit([fw[0] - al * p[0], fw[1] - al * p[1], fw[2] - al * p[2]]);
      const now = dot(J, fw) > 0;
      if (ahead === true && !now && dot(J, p) > 0.75) {          // just went abeam, same side of Earth
        const off = Math.asin(Math.max(-1, Math.min(1, dot(J, cross(fw, p))))) * R;
        if (inStrip(sat.span, off) && (!sat.daylightOnly || dot(J, sunAt(ms)) > 0)) looks.push(ms);
      }
      ahead = now;
    }
    prev = p;
  }
  for (const v of visits) v.records = looks.some((t) => t >= v.rise - 60000 && t <= v.set + 60000);
  return { passes, looks, visits };
}

let current = 0;
self.onmessage = (e) => {
  const m = e.data || {};
  if (m.type === "cancel") { current = 0; return; }
  if (m.type !== "run") return;
  current = m.job;
  const job = m.job, sats = m.sats.slice();
  let i = 0;
  const next = () => {
    if (job !== current) return;
    if (i >= sats.length) { self.postMessage({ type: "done", job }); return; }
    const s = sats[i++];
    const res = onePlace(s, m);
    self.postMessage({ type: "sat", job, id: s.id, res, k: i, n: sats.length });
    setTimeout(next, 0);                            // let a newer job in
  };
  setTimeout(next, 0);
};
