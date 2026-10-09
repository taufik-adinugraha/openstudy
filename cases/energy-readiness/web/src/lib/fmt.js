// Formatting only. Every value comes from the case's records; nothing here computes a result. The first block is
// shared with the other cases; the second adds what this case prints (rank correlations, times, ordinals).
const MINUS = "−";
export const f = (v, d = 1) => (v == null || !isFinite(v) ? "—" : (Math.abs(v) < 0.5 * 10 ** -d ? "" : v < 0 ? MINUS : "") + Math.abs(v).toFixed(d));
export const sg = (v, d = 2) => {
  if (v == null || !isFinite(v)) return "—";
  const s = Math.abs(v).toFixed(d);
  if (Number(s) === 0) return s;
  return (v < 0 ? MINUS : "+") + s;
};
export const pc = (v, d = 0) => (v == null || !isFinite(v) ? "—" : `${(v * 100).toFixed(d)}%`.replace(/^-/, MINUS));
export const n = (v) => (v == null ? "—" : Number(v).toLocaleString("en-US"));
const WORDS = ["no", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten", "eleven", "twelve"];
export const word = (k) => WORDS[k] ?? n(k);
export const Word = (k) => { const w = word(k); return w[0].toUpperCase() + w.slice(1); };
export const of = (k, total) => (k === total && total > 1 ? `all ${word(total)}` : k === 0 ? `none of the ${word(total)}` : `${word(k)} of ${word(total)}`);
export const join = (xs) => (xs.length <= 1 ? (xs[0] ?? "") : `${xs.slice(0, -1).join(", ")} and ${xs[xs.length - 1]}`);
export const cap = (s) => (s ? s[0].toUpperCase() + s.slice(1) : s);
const MONTHS = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"];
export const dlabel = (iso) => (iso ? `${Number(iso.slice(8, 10))} ${MONTHS[Number(iso.slice(5, 7)) - 1]} ${iso.slice(0, 4)}` : "—");
export const dshort = (iso) => (iso ? `${Number(iso.slice(8, 10))} ${MONTHS[Number(iso.slice(5, 7)) - 1].slice(0, 3)}` : "—");
export const mshort = (iso) => MONTHS[Number(iso.slice(5, 7)) - 1].slice(0, 3);
export const dir = (v, up, down) => (v >= 0 ? up : down);

// ── this case ──────────────────────────────────────────────────────────────────────────────────────
// A whole number with thousands separators and a true minus sign: 22,113 and −125.
export const int = (v) => {
  if (v == null || !isFinite(v)) return "—";
  const r = Math.round(v);
  return (r < 0 ? MINUS : "") + Math.abs(r).toLocaleString("en-US");
};
// A number with thousands separators and a fixed count of decimals: 1,078.9
export const num = (v, d = 1) => (v == null || !isFinite(v) ? "—" : (v < 0 ? MINUS : "") + Math.abs(v).toLocaleString("en-US", { minimumFractionDigits: d, maximumFractionDigits: d }));
export const mw = (v) => (v == null || !isFinite(v) ? "—" : `${int(v)} MW`);
// A whole number with its sign: +5,490, −126, 0.
export const sint = (v) => (v == null || !isFinite(v) ? "—" : Math.round(v) > 0 ? `+${int(v)}` : int(v));
// A percentage change with its sign: −6.4%.
export const spc = (v, d = 0) => (v == null || !isFinite(v) ? "—" : `${v > 0 ? "+" : ""}${pc(v, d)}`);
// An interval: "−0.16 to 0.86".
export const ci = (lo, hi, d = 2) => `${f(lo, d)} to ${f(hi, d)}`;
// A ratio as a whole number of times: 6.2 -> "six", 14.1 -> "14".
export const times = (v) => word(Math.round(v));
// A rank correlation, to two decimals as the fixed verdicts print it.
export const rho = (v) => f(v, 2);
export const pp = (v, d = 1) => (v == null || !isFinite(v) ? "—" : `${f(v, d)} percentage points`);
// "2026-08" -> "August 2026"; "2026-08" -> "Aug 2026"
export const mlabel = (ym) => (ym ? `${MONTHS[Number(ym.slice(5, 7)) - 1]} ${ym.slice(0, 4)}` : "—");
export const mlabelShort = (ym) => (ym ? `${MONTHS[Number(ym.slice(5, 7)) - 1].slice(0, 3)} ${ym.slice(0, 4)}` : "—");
// "2026-10-09T01:58:47Z" -> "9 October 2026, 01:58 UTC"; "2026-10-08T22:57Z" -> "8 October 2026, 22:57 UTC"
export const tlabel = (iso) => (iso ? `${dlabel(iso.slice(0, 10))}, ${iso.slice(11, 16)} UTC` : "—");
// The NO2 unit as the hero record writes it ("10^13 molecules per cm2"), set for reading.
export const unit = (s) => String(s || "").replace(/10\^13/, "10¹³").replace(/\bcm2\b/, "cm²");
// A number quoted inside a registered rule's own text ("1,000 MW or more"), so a page can restate a rule
// without typing its figures. Returns null when the rule no longer says it, and the caller then leaves the
// clause out rather than print something the record does not hold.
export const ruleFig = (text, rx) => (String(text || "").match(rx) || [])[1] ?? null;
// An ordinal for a percentile or a position named in a rule: 5 -> "5th", 95 -> "95th", 1 -> "1st".
export const nth = (k) => { const n = Math.round(k), t = n % 100; return `${n}${t >= 11 && t <= 13 ? "th" : ["th", "st", "nd", "rd"][n % 10] ?? "th"}`; };
