// Formatting only. No figure lives here: every value arrives from src/data/*.json, which
// pipeline/export_web.py writes from the case's records. Nothing in this file is prose, so
// the site's typed-figure audit (which reads pages/) loses nothing by it living outside.

const MONTHS = ["January", "February", "March", "April", "May", "June", "July", "August",
  "September", "October", "November", "December"];

/** "2026-11-15" -> "15 November" (or "15 Nov" when short; with the year when asked). */
export function day(iso, { short = false, year = false } = {}) {
  if (!iso) return "";
  const [y, m, d] = String(iso).slice(0, 10).split("-").map(Number);
  const mon = short ? MONTHS[m - 1].slice(0, 3) : MONTHS[m - 1];
  return `${d} ${mon}${year ? ` ${y}` : ""}`;
}

/** Days since 1 August of the season's start year: the pages' common time axis. */
export function seasonDay(iso, startYear) {
  const t = Date.UTC(...String(iso).slice(0, 10).split("-").map((v, i) => (i === 1 ? Number(v) - 1 : Number(v))));
  return Math.round((t - Date.UTC(startYear, 7, 1)) / 86400000);
}

export const month = (m) => MONTHS[m - 1];

export const pct = (x, d = 0) => `${(x * 100).toFixed(d)}%`;
/** Signed percentage from a share: 0.1137 -> "+11.4%". Typographic minus. */
export const spct = (x, d = 1) => `${x > 0 ? "+" : x < 0 ? "−" : ""}${Math.abs(x * 100).toFixed(d)}%`;
/** Signed number already in its unit: -0.4 -> "−0.40". */
export const sgn = (x, d = 2) => `${x > 0 ? "+" : x < 0 ? "−" : ""}${Math.abs(x).toFixed(d)}`;
export const fix = (x, d = 2) => (x < 0 ? "−" : "") + Math.abs(x).toFixed(d);
export const n = (x) => Math.round(x).toLocaleString("en-US");
/** Tonnes -> "24.4 Mt". */
export const mt = (t, d = 1) => `${(t / 1e6).toFixed(d)} Mt`;

/** Status words and marks. Colour is never the only carrier: each has a glyph and a word. */
export const STATUS = {
  pass: { word: "Passed", glyph: "✓", cls: "pass" },
  fail: { word: "Failed", glyph: "✕", cls: "fail" },
  pending: { word: "Pending", glyph: "○", cls: "pending" },
  disclosed: { word: "Inconclusive, disclosed", glyph: "◐", cls: "disclosed" },
};

/** Nice ticks for a numeric domain. */
export function ticks(lo, hi, count = 5) {
  const span = hi - lo;
  const step0 = span / count;
  const mag = 10 ** Math.floor(Math.log10(step0));
  const step = [1, 2, 2.5, 5, 10].map((k) => k * mag).find((s) => span / s <= count) ?? 10 * mag;
  const out = [];
  for (let v = Math.ceil(lo / step) * step; v <= hi + 1e-9; v += step) out.push(+v.toFixed(10));
  return out;
}

export const scale = (d0, d1, r0, r1) => (v) => r0 + ((v - d0) / (d1 - d0)) * (r1 - r0);

/** The map's delay bin for a regency's central estimate, from the exported breaks. */
export const binOf = (later, breaks) => breaks.filter((b) => later >= b).length;

const WORDS = ["zero", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten",
  "eleven", "twelve"];
/** A small count as a word, for sentences; larger counts stay numerals. */
export const word = (k) => WORDS[k] ?? String(k);

/** An ISO UTC timestamp's calendar date in Western Indonesian Time (UTC+7). */
export const wib = (iso) => new Date(Date.parse(iso) + 7 * 3600e3).toISOString().slice(0, 10);

const SEASON3 = ["DJF", "JFM", "FMA", "MAM", "AMJ", "MJJ", "JJA", "JAS", "ASO", "SON", "OND", "NDJ"];
/** NOAA's three-month season code -> "June to August" (the middle month is the code's index + 1). */
export function seasonName(code) {
  const i = SEASON3.indexOf(code);
  if (i < 0) return code;
  const m = (k) => MONTHS[(k + 12) % 12];
  return `${m(i - 1)} to ${m(i + 1)}`;
}
