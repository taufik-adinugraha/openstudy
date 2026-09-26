// Formatting only. Every value comes from a record export_web.py wrote; nothing here computes a result.
const MINUS = "−";
export const f = (v, d = 1) => (v == null || !isFinite(v) ? "—" : (Math.abs(v) < 0.5 * 10 ** -d ? "" : v < 0 ? MINUS : "") + Math.abs(v).toFixed(d));
export const sg = (v, d = 2) => {
  if (v == null || !isFinite(v)) return "—";
  const s = Math.abs(v).toFixed(d);
  if (Number(s) === 0) return s;
  return (v < 0 ? MINUS : "+") + s;
};
export const pc = (v, d = 0) => (v == null || !isFinite(v) ? "—" : `${(v * 100).toFixed(d)}%`);
export const n = (v) => (v == null ? "—" : Number(v).toLocaleString("en-US"));
const WORDS = ["no", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten", "eleven", "twelve"];
export const word = (k) => WORDS[k] ?? n(k);
export const Word = (k) => { const w = word(k); return w[0].toUpperCase() + w.slice(1); };
export const of = (k, total) => (k === total && total > 1 ? `all ${word(total)}` : k === 0 ? `none of the ${word(total)}` : `${word(k)} of ${word(total)}`);
export const join = (xs) => (xs.length <= 1 ? (xs[0] ?? "") : `${xs.slice(0, -1).join(", ")} and ${xs[xs.length - 1]}`);
export const cap = (s) => (s ? s[0].toUpperCase() + s.slice(1) : s);
export const UG = "µg/m³";
const MONTHS = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"];
export const dlabel = (iso) => (iso ? `${Number(iso.slice(8, 10))} ${MONTHS[Number(iso.slice(5, 7)) - 1]} ${iso.slice(0, 4)}` : "—");
export const dshort = (iso) => (iso ? `${Number(iso.slice(8, 10))} ${MONTHS[Number(iso.slice(5, 7)) - 1].slice(0, 3)}` : "—");
export const mshort = (iso) => MONTHS[Number(iso.slice(5, 7)) - 1].slice(0, 3);
export const dir = (v, up, down) => (v >= 0 ? up : down);
