// Formatting for the main page only (after the GDP case's lib/fmt.js; the case's own lib/fmt.js serves the article and the
// older components and keeps its meanings). Every value comes from a record the pipeline wrote; nothing here computes a
// result.
const MINUS = "−";
export const f = (v, d = 1) => (v == null || !isFinite(v) ? "—" : (Math.abs(v) < 0.5 * 10 ** -d ? "" : v < 0 ? MINUS : "") + Math.abs(v).toFixed(d));
export const pc = (v, d = 0) => (v == null || !isFinite(v) ? "—" : `${(v * 100).toFixed(d)}%`.replace(/^-/, MINUS));
// a percentage already on the 0-100 scale: 5.11 -> "5.11%"
export const pct = (v, d = 1) => (v == null || !isFinite(v) ? "—" : `${f(v, d)}%`);
// a signed percentage: +6.2%, −1.5%
export const spct = (v, d = 1) => (v == null || !isFinite(v) ? "—" : `${v > 0 ? "+" : ""}${f(v, d)}%`);
// percentage points, said: "0.31 points", "1 point"
export const pts = (v, d = 1) => {
  if (v == null || !isFinite(v)) return "—";
  const s = f(Math.abs(v), d).replace(/(\.\d*?)0+$/, "$1").replace(/\.$/, "");
  return `${s} ${s === "1" ? "point" : "points"}`;
};
export const int = (v) => {
  if (v == null || !isFinite(v)) return "—";
  const r = Math.round(v);
  return (r < 0 ? MINUS : "") + Math.abs(r).toLocaleString("en-US");
};
const WORDS = ["no", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten", "eleven", "twelve",
  "thirteen", "fourteen", "fifteen", "sixteen", "seventeen", "eighteen", "nineteen", "twenty"];
export const word = (k) => WORDS[k] ?? int(k);
export const Word = (k) => { const w = word(k); return w[0].toUpperCase() + w.slice(1); };
export const join = (xs) => (xs.length <= 1 ? (xs[0] ?? "") : `${xs.slice(0, -1).join(", ")} and ${xs[xs.length - 1]}`);
export const cap = (s) => (s ? s[0].toUpperCase() + s.slice(1) : s);
export const MONTHS = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"];
// A share said as a plain fraction when one is close: "about a fifth" within a point, else "just over a fifth" or
// "just under a quarter" within three points (over is preferred, so a share is never made to sound bigger than it is);
// otherwise as a percentage.
const FRAC = [[1, 2, "half"], [1, 3, "a third"], [2, 3, "two-thirds"], [1, 4, "a quarter"], [3, 4, "three-quarters"],
  [1, 5, "a fifth"], [2, 5, "two-fifths"], [3, 5, "three-fifths"], [1, 10, "a tenth"]];
export const aboutFrac = (v, tol = 0.03) => {
  const c = FRAC.map(([a, b, w]) => ({ w, d: v - a / b }));
  const near = c.filter((x) => Math.abs(x.d) <= 0.01).sort((x, y) => Math.abs(x.d) - Math.abs(y.d))[0];
  if (near) return `about ${near.w}`;
  const over = c.filter((x) => x.d > 0 && x.d <= tol).sort((x, y) => x.d - y.d)[0];
  if (over) return `just over ${over.w}`;
  const under = c.filter((x) => x.d < 0 && -x.d <= tol).sort((x, y) => y.d - x.d)[0];
  return under ? `just under ${under.w}` : pc(v);
};
// "n times" said plainly: 1.97 -> "nearly doubled"; 2.46 -> "about 2.5 times"; 71.4 -> "about 71 times"
export const times = (k) => (k >= 10 ? `about ${int(k)} times` : k >= 2.05 ? `about ${f(k, 1)} times` : k >= 1.9 ? "about doubled" : `${f(k, 2)} times`);
// the decile said as a reader would: 1 -> "the poorest tenth", 10 -> "the richest tenth", 8 -> "the eighth tenth"
const ORD = ["", "first", "second", "third", "fourth", "fifth", "sixth", "seventh", "eighth", "ninth", "tenth"];
export const tenth = (d) => (d === 1 ? "the poorest tenth" : d === 10 ? "the richest tenth" : `the ${ORD[d]} tenth`);
// "2025 Q3" -> "the third quarter of 2025"
const QW = ["", "first", "second", "third", "fourth"];
export const qsaid = (s) => { const m = String(s).match(/(\d{4})\s*Q(\d)/); return m ? `the ${QW[+m[2]]} quarter of ${m[1]}` : s; };
// a period key "2013-19" or "2013-2019" said with an en dash: "2013–19"
export const span = (k) => String(k).replace("-", "–");
