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
// The inventory's own regime: the orbit a satellite was put in and flies, as its agency
// describes it. (Whether it still holds its crossing time is a separate question, which the
// profile answers from the element set.) The lists that carry no regime are read from their
// own orbit line.
export const ORBIT_KINDS = {
  sso: "Sun-synchronous",
  low: "Other low orbits",
  geo: "Geostationary",
  other: "Farther out",
};
export function orbitKind(e) {
  const s = e.norad != null ? SATELLITES[e.norad] : null;
  const regime = s?.regime ?? e.regime;
  if (s?.geostationary || regime === "geostationary") return "geo";
  if (regime === "l1" || regime === "highly elliptical") return "other";
  if (regime === "sun-synchronous") return "sso";
  if (regime) return "low";
  const t = e.orbitLine ?? "";
  if (/sun-synchronous/i.test(t) && !/not sun-synchronous/i.test(t)) return "sso";
  if (typeof e.lonDeg === "number" || /geostationary|over the equator at/i.test(t)) return "geo";
  if (/space station|km up|near-polar orbit/i.test(t)) return "low";
  return "other";
}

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
