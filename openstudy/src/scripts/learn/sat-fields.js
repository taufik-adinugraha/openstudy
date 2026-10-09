// The reader fields of a satellite entry in src/data/satellites.js, read one way by the
// lesson's build and by its script: what it is (type), what it is for, its uses, the access
// badge, and the two facts that decide whether a pass records anything (tasked, daylight).
//
// EITHER SPELLING. reader.json writes snake_case (type_line, for_line, access_badge,
// daylight_only); the older generated fields are camelCase (daylightOnly). Both are read,
// and a field the data does not have yet comes back empty, never invented.
//
// Formatting and matching only: no fact lives here.

const pick = (p, ...keys) => {
  if (!p) return undefined;
  for (const k of keys) if (p[k] != null && p[k] !== "") return p[k];
  return undefined;
};

export const typeLine = (p) => pick(p, "type_line", "typeLine") ?? null;
export const forLine = (p) => pick(p, "for_line", "forLine") ?? null;
export function usesOf(p) {
  const u = pick(p, "uses");
  if (Array.isArray(u)) return u.filter((x) => typeof x === "string" && x.trim());
  return typeof u === "string" ? u.split(/\s*;\s*/).filter(Boolean) : [];
}
// Records only when someone asks it to point at a place (PRISMA, EnMAP and the like).
export const isTasked = (p) => !!pick(p, "tasked");
// An optical instrument: it needs daylight.
export const isDaylightOnly = (p) => !!pick(p, "daylight_only", "daylightOnly");
export const lookOf = (p) => pick(p, "look") ?? null;

// The four access badges, in the words the data uses; the level is the fallback while an
// entry has no badge of its own.
export const BADGES = {
  open: "Free, no account",
  registration: "Free, with an account",
  conditions: "Free, with conditions",
  partial: "Only some data free",
};
// A badge the data sets to null on purpose (no data out yet; or no source says the data are
// free) stays empty: the level is the fallback only where the field is missing altogether.
export function badgeOf(p) {
  if (!p) return null;
  if ("access_badge" in p || "accessBadge" in p) return p.access_badge ?? p.accessBadge ?? null;
  return BADGES[p.access] ?? null;
}
export function badgeLevel(p) {
  const t = badgeOf(p);
  return t ? Object.keys(BADGES).find((k) => BADGES[k] === t) ?? p?.access ?? null : null;
}
// The access line without a lead-in that only repeats the badge ("Free, no account: ...").
export function accessDetail(p) {
  const line = pick(p, "accessLine", "access_line");
  if (!line) return null;
  const cut = line.replace(/^(?:free|only some data free|partly free)[^:.;]{0,40}:\s*/i, "");
  return cut ? cut[0].toUpperCase() + cut.slice(1) : null;
}

// ── search by whole words ──
// "fire" finds a satellite whose uses say "fire, smoke and dust", and not one whose text
// says "fireball"; "flood" finds "flash-flood risk". A word matches itself and its plural.
// Names match more loosely: "sentinel-2" finds Sentinel-2A, 2B and 2C, "noaa 20" NOAA-20.
const fold = (t) => String(t ?? "").toLowerCase().normalize("NFKD").replace(/[̀-ͯ]/g, "");
export const wordsOf = (t) => fold(t).match(/[\p{L}\p{N}]+/gu) ?? [];
const squash = (t) => wordsOf(t).join("");
function forms(w) {
  const f = [w, `${w}s`, `${w}es`];
  if (w.endsWith("ies")) f.push(`${w.slice(0, -3)}y`);
  if (w.endsWith("es")) f.push(w.slice(0, -2));
  if (w.endsWith("s")) f.push(w.slice(0, -1));
  if (w.endsWith("y")) f.push(`${w.slice(0, -1)}ies`);
  return f;
}
export function searchIndex(names, texts) {
  const all = [...names, ...texts].filter(Boolean);
  return { names: names.filter(Boolean).map(squash), words: new Set(all.flatMap(wordsOf)),
    run: ` ${all.map((t) => wordsOf(t).join(" ")).join(" | ")} ` };
}
export function matchesQuery(ix, q) {
  const qw = wordsOf(q);
  if (!qw.length) return true;
  const sq = qw.join("");
  if (sq.length >= 2 && ix.names.some((n) => n.includes(sq))) return true;
  if (qw.length > 1 && ix.run.includes(` ${qw.join(" ")} `)) return true;
  return qw.every((w) => forms(w).some((f) => ix.words.has(f)));
}
