// Formatting only. Every value comes from a record the pipeline wrote; nothing here computes a result.
const MINUS = "−";
export const f = (v, d = 1) => (v == null || !isFinite(v) ? "—" : (Math.abs(v) < 0.5 * 10 ** -d ? "" : v < 0 ? MINUS : "") + Math.abs(v).toFixed(d));
export const pc = (v, d = 0) => (v == null || !isFinite(v) ? "—" : `${(v * 100).toFixed(d)}%`.replace(/^-/, MINUS));
// a percentage already on the 0-100 scale: 99.83 -> "99.83%"
export const pct = (v, d = 0) => (v == null || !isFinite(v) ? "—" : `${f(v, d)}%`);
export const int = (v) => {
  if (v == null || !isFinite(v)) return "—";
  const r = Math.round(v);
  return (r < 0 ? MINUS : "") + Math.abs(r).toLocaleString("en-US");
};
// a signed percentage a year: +6.2% a year
export const spct = (v, d = 1) => (v == null || !isFinite(v) ? "—" : `${v > 0 ? "+" : ""}${f(v, d)}%`);
// millions, said: 47.9 million
export const mil = (v, d = 1) => (v == null || !isFinite(v) ? "—" : `${f(v / 1e6, d)} million`);
const WORDS = ["no", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten", "eleven", "twelve", "thirteen", "fourteen",
  "fifteen", "sixteen", "seventeen", "eighteen", "nineteen", "twenty", "twenty-one", "twenty-two", "twenty-three", "twenty-four", "twenty-five",
  "twenty-six", "twenty-seven", "twenty-eight", "twenty-nine", "thirty"];
export const word = (k) => WORDS[k] ?? int(k);
export const Word = (k) => { const w = word(k); return w[0].toUpperCase() + w.slice(1); };
// "a, b or c"
export const joinOr = (xs) => (xs.length <= 1 ? (xs[0] ?? "") : `${xs.slice(0, -1).join(", ")} or ${xs[xs.length - 1]}`);
export const join = (xs) => (xs.length <= 1 ? (xs[0] ?? "") : `${xs.slice(0, -1).join(", ")} and ${xs[xs.length - 1]}`);
export const cap = (s) => (s ? s[0].toUpperCase() + s.slice(1) : s);
export const MONTHS = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"];
// "2026-07" -> "July 2026"
export const mlabel = (ym) => (ym ? `${MONTHS[Number(ym.slice(5, 7)) - 1]} ${ym.slice(0, 4)}` : "—");
// "13 July 2024" -> "2024"
export const yearIn = (s) => (String(s ?? "").match(/\b(?:19|20)\d\d\b/) ?? [""])[0];
// A share said as "one in six", "two in five", "eight in ten": the nearest of a few plain fractions, never more than it is
// by over a point and a half (a share that fits none is said as a percentage).
const FRACS = [[1, 2], [1, 3], [2, 3], [1, 4], [3, 4], [1, 5], [2, 5], [3, 5], [4, 5], [1, 6], [1, 8], [1, 10], [3, 10], [7, 10], [8, 10], [9, 10]];
export const inN = (v) => {
  const best = FRACS.map(([a, b]) => ({ a, b, e: Math.abs(v - a / b) })).sort((x, y) => x.e - y.e || x.b - y.b)[0];
  return best.e <= 0.015 ? `${word(best.a)} in ${word(best.b)}` : pc(v);
};
// Regency names as BPS writes them, said for a reader: "Kota Jakarta Pusat" -> "Central Jakarta", "Kep. Seribu" ->
// "Thousand Islands"; other names are kept as written ("Pandeglang"). Only names the page states in sentences are here.
const SAID = { "Kota Jakarta Pusat": "Central Jakarta", "Kep. Seribu": "the Thousand Islands", "Halmahera Tengah": "Central Halmahera",
  "Papua Pegunungan": "Highland Papua" };
export const place = (s) => SAID[s] ?? String(s ?? "").replace(/^Kota /, "");
