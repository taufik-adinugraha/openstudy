// The satellite atlas's list: one entry per satellite or instrument in the inventory
// (src/data/satellites.js), whatever list it sits in. Shared by the atlas page's build and its
// script, and by the Learn hub's card, so all three count the same entries the same way.
//
// ONE ENTRY PER ID. An instrument riding on a spacecraft (ECOSTRESS on the space station,
// Sentinel-5A on Metop-SGA1) is its own entry, carrying the spacecraft's catalogue number so
// its orbit can be looked up; an instrument listed both as a part and among the upcoming is
// counted once, as the part.
//
// Grouping only: every fact still comes from the inventory's own fields and lines.

import { SATELLITES, ORDER, NOT_DRAWN, RETIRED, UPCOMING } from "../../data/satellites.js";
import ORBITS from "../../data/orbits.json";
import { meanOrbit, isSunSync, SUN_RATE } from "./orbit-math.js";

export function atlasEntries() {
  const out = [], seen = new Set();
  for (const norad of ORDER) {
    const s = SATELLITES[norad];
    for (const p of s.parts ?? [s]) {
      if (seen.has(p.id)) continue;
      seen.add(p.id);
      out.push({ ...p, norad, hostName: s.parts && p.name !== s.name ? s.name : null });
    }
  }
  for (const x of [...NOT_DRAWN, ...RETIRED, ...UPCOMING]) {
    if (seen.has(x.id)) continue;
    seen.add(x.id);
    out.push({ ...x, norad: null, hostName: x.host && x.host !== x.name ? x.host : null });
  }
  return out;
}

// The three lists, in the words a page uses for them.
export const LISTS = {
  operating: { label: "Operating", short: "Operating" },
  upcoming: { label: "Launched, data not yet public", short: "Data not yet public" },
  retired: { label: "No longer sending data", short: "No longer sending data" },
};

// ── orbit kind ──
// From the element set where there is one: a low orbit is sun-synchronous when its tilt is within
// a degree of the tilt that makes the plane keep pace with the sun at its height, whether or not it
// still holds that pace exactly. One that has slipped (Terra and Aqua no longer correct their
// orbits) is "drifting": its equator crossing time creeps through the day. Satellites with no
// element set (no longer sending data, or not yet catalogued) are read from the inventory's regime,
// or, for the lists that carry none, from its own orbit line.
export const ORBIT_KINDS = {
  sso: "Sun-synchronous",
  low: "Other low orbits",
  geo: "Geostationary",
  other: "Farther out",
};
// The words on a tile: one satellite, one orbit.
export const ORBIT_TAG = { sso: "Sun-synchronous", low: "Low orbit", geo: "Geostationary", other: "Far from Earth" };
const TLE = Object.fromEntries(ORBITS.sats.map((s) => [s.id, s]));
const DEG = Math.PI / 180;
export function meanOf(e) {
  const t = e.norad != null ? TLE[e.norad] : null;
  return t ? meanOrbit(t.tle1, t.tle2) : null;
}
// The tilt (degrees) at which this orbit's plane would turn exactly with the sun, or null when
// no tilt can (too high an orbit).
export function sunSyncTilt(m) {
  const sunRad = (SUN_RATE * DEG) / 86400;
  const c = Math.cos(m.incDeg * DEG) * (sunRad / m.nodeRad);
  return Math.abs(c) <= 1 ? Math.acos(c) / DEG : null;
}
export function orbitKind(e) {
  const s = e.norad != null ? SATELLITES[e.norad] : null;
  const regime = s?.regime ?? e.regime;
  if (s?.geostationary || regime === "geostationary") return "geo";
  if (regime === "l1" || regime === "highly elliptical") return "other";
  const m = meanOf(e);
  if (m) {
    const want = sunSyncTilt(m);
    return want !== null && Math.abs(m.incDeg - want) <= 1 ? "sso" : "low";
  }
  if (regime === "sun-synchronous") return "sso";
  if (regime) return "low";
  const t = e.orbitLine ?? "";
  if (/sun-synchronous/i.test(t) && !/not sun-synchronous/i.test(t)) return "sso";
  if (typeof e.lonDeg === "number" || /geostationary|over the equator at/i.test(t)) return "geo";
  if (/space station|km up|near-polar orbit/i.test(t)) return "low";
  return "other";
}
// A sun-synchronous orbit whose crossing time no longer holds (from its element set).
export const isDrifting = (e) => { const m = meanOf(e); return orbitKind(e) === "sso" && !!m && !isSunSync(m); };

// ── who owns it ──
// By country or group, read from the owner line's lead clause: "NASA, with instruments
// from Japan and Canada" is NASA's; "NASA and JAXA, jointly" is both. A satellite can sit
// in more than one group.
export const OWNER_GROUPS = [
  ["us", "United States", /\bNASA\b|\bNOAA\b|\bUSGS\b|U\.S\.|\bUS\b|United States/],
  ["europe", "Europe", /\bESA\b|EUMETSAT|European|Copernicus|\bCNES\b|France|\bDLR\b|\bGFZ\b|Germany|Ital|\bASI\b|\bUK\b|Netherlands|Belgium|Sweden|Denmark|LATMOS|Spain/],
  ["china", "China", /China|Chinese|\bCMA\b|NSOAS|CNSA|CBAS/],
  ["japan", "Japan", /JAXA|Japan/],
  ["india", "India", /ISRO|India/],
  ["korea", "South Korea", /Korea/],
  ["russia", "Russia", /Roscosmos|Russia/],
  ["canada", "Canada", /Canad/],
];
export const OTHER_OWNER = ["other", "Others"];
// Owners named in a lead clause that belong to none of the groups above.
const OTHERS = /Taiwan|Brazil|INPE|Argentina|CONAE|Israel|Carbon Mapper|MethaneSAT/;
export function leadOwner(owner) {
  const t = String(owner ?? "");
  const cut = t.search(/, with |; |: /);
  return (cut > 0 ? t.slice(0, cut) : t).trim();
}
export function ownerGroups(owner) {
  const lead = leadOwner(owner);
  const g = OWNER_GROUPS.filter(([, , rx]) => rx.test(lead)).map(([k]) => k);
  if (!g.length || OTHERS.test(lead)) g.push(OTHER_OWNER[0]);
  return g;
}
export const OWNER_LABEL = Object.fromEntries([...OWNER_GROUPS.map(([k, l]) => [k, l]), OTHER_OWNER]);

// The year a satellite was launched, as a number (every entry has a launch date).
export const launchYear = (e) => (e.launched ? +String(e.launched).slice(0, 4) : null);
