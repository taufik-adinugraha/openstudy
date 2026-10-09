// The page's data block (#rg-data), read once and unpacked for the scripts that look things up in it: the opening
// map, the explorer, the card and the dot strips. The block is packed at build time (lib/regions.js `pack`): province
// names and the plain notes are written once and referred to by number, labels are joined with "|", and colour bins
// are one digit each. Nothing here computes a value; it only unpacks what the build wrote.
let cache = null;

export function regencyData() {
  if (cache) return cache;
  let D = { rows: [], provs: [], notes: [], states: [] };
  try { D = JSON.parse(document.getElementById("rg-data")?.textContent || "{}"); } catch { /* the page still reads without it */ }
  const notes = D.notes ?? [], provs = D.provs ?? [];
  const split = (s) => (s == null ? null : String(s).split("|"));
  const rows = (D.rows ?? []).map((r) => ({
    c: r.c, n: r.n, p: provs[r.p] ?? "", k: r.k,
    v: r.v, l: split(r.l), b: String(r.b ?? "").split("").map(Number),
    x: (r.x ?? []).map((i) => (i < 0 ? "" : notes[i] ?? "")),
    q: (r.q ?? []).map((i) => notes[i] ?? ""),
    m: r.m ? Object.fromEntries(Object.entries(r.m).map(([w, s]) => [w, split(s)])) : undefined,
    s: r.s,
    d: r.d ? Object.fromEntries(Object.entries(r.d).map(([k, i]) => [k, notes[i] ?? ""])) : {},
  }));
  const by = new Map(rows.map((r) => [r.c, r]));
  // the pickers' options are "name, province"; this finds a regency's code from one
  const byLabel = new Map(rows.map((r) => [`${r.n}, ${r.p}`.toLowerCase(), r.c]));
  cache = { rows, by, byLabel, states: D.states ?? [] };
  return cache;
}

// A regency's code from what a reader typed: an exact pick from the list, or (with `loose`) the first name that
// starts with or contains the text.
export function findCode(q, loose = false) {
  const { byLabel, rows } = regencyData();
  const t = String(q ?? "").trim().toLowerCase();
  if (!t) return null;
  if (byLabel.has(t)) return byLabel.get(t);
  if (!loose) return null;
  const lab = (r) => `${r.n}, ${r.p}`.toLowerCase();
  return (rows.find((r) => lab(r).startsWith(t)) ?? rows.find((r) => lab(r).includes(t)))?.c ?? null;
}
