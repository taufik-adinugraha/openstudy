// How /learn/orbits/ words the satellite data: shared by the page's build (the owners
// table) and its script (the selected card), so both say the same thing the same way.
// Formatting only. Every value comes from src/data/satellites.js: its structured fields
// and the reader lines an editor wrote (statusLabel, statusLine, endLine, accessLine,
// orbitLine). A line the data does not have is left out, never filled in.

import { ACCESS } from "../../data/satellites.js";

const MONTHS = ["January", "February", "March", "April", "May", "June", "July", "August",
  "September", "October", "November", "December"];
const cap = (s) => (s ? s[0].toUpperCase() + s.slice(1) : s);

// A spacecraft's instruments: its `parts`, or the spacecraft itself when it has one.
export const partsOf = (s) => (s ? s.parts ?? [s] : []);

// "2016-11-02" -> "2 November 2016"; "2028-02" -> "February 2028"; "2028" stays.
export function dateText(s) {
  if (typeof s !== "string") return s ?? "";
  let m;
  if ((m = s.match(/^(\d{4})-(\d{2})-(\d{2})$/))) return `${+m[3]} ${MONTHS[+m[2] - 1]} ${m[1]}`;
  if ((m = s.match(/^(\d{4})-(\d{2})$/))) return `${MONTHS[+m[2] - 1]} ${m[1]}`;
  return s;
}

// Data access in plain words: the editor's line when there is one ("Free account at NASA
// Earthdata"), otherwise the words for the access level ("Free account").
export function accessText(p) {
  if (!p) return null;
  return p.accessLine || ACCESS[p.access] || null;
}

// "Extended mission: Approved to September 2026." -- the label, then the editor's line.
export function statusText(p) {
  if (!p) return null;
  const label = p.statusLabel ? cap(p.statusLabel) : null;
  if (label && p.statusLine) return `${label}. ${p.statusLine}`;
  return p.statusLine || label || null;
}

// Big distances in words: 1,500,000 -> "1.5 million".
export function kmText(km) {
  if (typeof km !== "number") return null;
  return km >= 1e6 ? `${(km / 1e6).toLocaleString("en-GB", { maximumFractionDigits: 1 })} million`
    : Math.round(km).toLocaleString("en-GB");
}

// Why a listed satellite is not on the globe, from its orbit: the editor's orbit line when
// there is one, otherwise its regime and distance.
export function awayText(p) {
  if (!p) return null;
  if (p.orbitLine) return p.orbitLine;
  if (p.regime === "l1" && typeof p.altKm === "number") return `it works about ${kmText(p.altKm)} km away, toward the Sun`;
  if (p.noCatalogue) return "it has no catalogue number to look its orbit up by";
  return null;
}
