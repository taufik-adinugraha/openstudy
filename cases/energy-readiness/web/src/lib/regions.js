// Every regency and city as the pages draw it: its three part scores in each census year and its renewable use in
// 2025, each with the colour bin, the printed label and, where a value is missing, the plain reason the records
// give for it. Built at build time from regencies.json and summary.json; the scripts on the page only look these up.
// Nothing here computes a result: values are the records', rounded for printing.
import { pc, num, join } from "./fmt.js";
import { PARTS, TABLE_IND, IND_DEC } from "./defs.js";
import { binOf } from "./maps.js";

export const WAVES = ["2021", "2024"];
// The explorer's seven views, in a fixed order: each part in each census year, then renewable use in 2025.
export const STATES = [
  ...WAVES.flatMap((w) => PARTS.map((k) => ({ id: `${k}${w.slice(2)}`, part: k, wave: w }))),
  { id: "R25", part: "R", wave: "2025" },
];

// The census years' indicator codes, in the parts' order.
export const indicatorCodes = (S) => PARTS.flatMap((k) => S.parts[k].indicators);

// Why a regency has no value for a whole wave, from the coverage record; "" when the record does not say.
export function waveNote(province, wave, S) {
  const cov = S.after?.coverage?.[wave];
  if (!cov) return "";
  if ((cov.missing_books ?? []).includes(province)) return `BPS's publications hold no ${wave} census book for ${province}`;
  if ((cov.unreadable_books ?? []).includes(province)) return `${province}'s ${wave} census book prints its tables as images`;
  return "";
}

// The tables check 1 left out for a province in a wave, as [{what, inds}].
export function leftOutFor(province, wave, S) {
  return (S.after?.left_out ?? []).filter((r) => String(r.wave) === String(wave) && r.provinces.includes(province))
    .map((r) => ({ what: r.what, inds: TABLE_IND[r.table] ?? [] }));
}

// A part score (0 to 100) as the pages print it: rounded once, from the record's value, and never across a band
// edge, so a regency shaded "under 20" never reads "20" and a score below 100 never reads "100". edges: the bands'
// lower edges (hero.json `edges`) and the top of the scale.
export const scoreFmt = (edges) => (v) => {
  if (v == null || !isFinite(v)) return "";
  let r = Math.round(v);
  for (const e of edges) if (v < e && r >= e) r = e - 1;
  return String(r);
};

// Where a part's measures differ between the census years, the plain sentence that says so, or "".
// d: regencies.json `measures_differ[part]` ({only_2021: [...], only_2024: [...]}).
export function differNote(d, S) {
  if (!d) return "";
  const nm = (k) => S.indicators[k].name.replace(/^([A-Z])(?=[a-z])/, (m) => m.toLowerCase());
  const bits = [];
  const [w0, w1] = WAVES;
  if ((d.only_2021 ?? []).length) bits.push(`without ${join(d.only_2021.map(nm))} in ${w1}`);
  if ((d.only_2024 ?? []).length) bits.push(`without ${join(d.only_2024.map(nm))} in ${w0}`);
  return bits.length ? `Not comparable with ${w0}: measured ${bits.join(" and ")}.` : "";
}

// An indicator's value as the card prints it, without its unit.
export const indLabel = (code, v) => (v == null || !isFinite(v) ? "" : num(v, IND_DEC[code] ?? 1));
// The value with its unit: "2.3% of villages", "0.08 lights per village", "2 of 2".
export const withUnit = (label, unit) => (label === "" ? "" : /^%/.test(unit) ? `${label}${unit}` : `${label} ${unit}`);

// The plain notes for one regency's card: missing books, tables left out, and measures that do not apply.
export function cardNotes(r, S, minInd) {
  const out = [];
  const P = S.parts;
  for (const w of WAVES) {
    const parts = r.parts?.[w];
    if (!parts) {
      const why = waveNote(r.province_name, w, S);
      out.push(why ? `No ${w} scores: ${why}.` : `No ${w} scores.`);
      continue;
    }
    for (const lo of leftOutFor(r.province_name, w, S)) {
      if (!lo.inds.length) continue;
      out.push(`In ${w}, BPS's table on ${lo.what} is left out for ${r.province_name}: its provincial census book does not add up to the national book (check 1).`);
    }
    const unread = Object.entries(S.after?.coverage?.[w]?.measures_unread ?? {})
      .filter(([, provs]) => provs.includes(r.province_name)).map(([k]) => k);
    if (unread.length) {
      const names = unread.map((k) => S.indicators[k].name.replace(/^([A-Z])(?=[a-z])/, (m) => m.toLowerCase()));
      out.push(`In ${w}, ${r.province_name}'s census book does not give the figures for ${join(names)} in a form that could be read.`);
    }
    const thin = PARTS.filter((k) => parts[k] == null);
    if (thin.length) out.push(`In ${w}, ${join(thin.map((k) => P[k].name.toLowerCase()))} ${thin.length > 1 ? "have" : "has"} no score here: a part needs at least ${minInd} of its measures.`);
  }
  if (r.city && WAVES.some((w) => r.measures?.[w] && r.measures[w].C1 == null)) {
    out.push(`${S.indicators.C1.name} counts desa and the few transmigration settlements, not kelurahan; a city's villages are mostly kelurahan, so for a city it often does not apply, and its government capacity rests on the other two measures.`);
  }
  // a reported corruption incident: the village's own report to the census, and what one report does to the measure
  const inc = WAVES.filter((w) => r.measures?.[w]?.C2 != null && r.measures[w].C2 < 100);
  if (inc.length) {
    const caps = S.after?.c2?.caps;
    const scale = caps ? ` Almost every regency reports none, so this measure runs from 0 at ${pc(caps[0])} of villages to 100 at ${pc(caps[1])}: one report can move it most of the way to 0.` : "";
    out.push(`In ${join(inc)}, at least one of its villages reported a corruption incident to BPS's census. It is the village's report, not a court finding, and it does not say who was involved.${scale}`);
  }
  if (r.renewables_2025 == null) {
    const why = waveNote(r.province_name, "2025", S);
    out.push(`No figure for renewable use in 2025${why ? `: ${why}` : ""}.`);
  }
  return out;
}

// One row per regency for the page's data block, with the card's notes. `full` adds the measures and scaled values
// the dashboard's card shows.
// edges: the score bins (hero.json `edges`); rbr: the renewable-use bins, in per cent.
export function rgRows(R, S, { edges, rbr, full = true, minInd = "two" }) {
  const IC = indicatorCodes(S);
  const sc = scoreFmt([...edges, 100]);
  return R.map((r) => {
    const v = [], l = [], b = [], x = [];
    for (const st of STATES) {
      if (st.part === "R") {
        const val = r.renewables_2025 == null ? null : r.renewables_2025 * 100;
        v.push(val == null ? null : +val.toFixed(2));
        l.push(val == null ? "" : pc(r.renewables_2025, 1));
        b.push(binOf(val, rbr));
        x.push(val == null ? (waveNote(r.province_name, "2025", S) || "no figure") : "");
        continue;
      }
      const val = r.parts?.[st.wave]?.[st.part] ?? null;
      v.push(val);
      l.push(sc(val));
      b.push(binOf(val, edges));
      x.push(val != null ? "" : r.parts?.[st.wave] ? `fewer than ${minInd} of its measures` : (waveNote(r.province_name, st.wave, S) || "no data"));
    }
    const row = { c: r.code, n: r.name, p: r.province_name, k: r.city ? 1 : 0, v, l, b, x, q: cardNotes(r, S, minInd) };
    const dn = Object.fromEntries(PARTS.map((k) => [k, differNote(r.measures_differ?.[k], S)]).filter(([, t]) => t));
    if (Object.keys(dn).length) row.d = dn;
    if (full) {
      row.m = Object.fromEntries(WAVES.map((w) => [w, r.measures?.[w] ? IC.map((c) => indLabel(c, r.measures[w][c])) : null]));
      row.s = Object.fromEntries(WAVES.map((w) => [w, r.scaled?.[w] ? IC.map((c) => (r.scaled[w][c] == null ? null : Math.round(r.scaled[w][c]))) : null]));
    }
    return row;
  });
}

// The data block as safe inline JSON.
export const jsonBlock = (x) => JSON.stringify(x).replace(/</g, "\\u003c");

// The rows packed for the page (lib/rgdata.js unpacks them): province names and notes written once and referred to
// by number, labels joined with "|", colour bins one digit each.
export function pack(rows, states) {
  const provs = [], notes = [];
  const pi = new Map(), ni = new Map();
  const idx = (map, list, s) => { if (!map.has(s)) { map.set(s, list.length); list.push(s); } return map.get(s); };
  const out = rows.map((r) => {
    const o = { c: r.c, n: r.n, p: idx(pi, provs, r.p), k: r.k, v: r.v, l: r.l.join("|"), b: r.b.join(""),
      x: r.x.map((t) => (t ? idx(ni, notes, t) : -1)), q: (r.q ?? []).map((t) => idx(ni, notes, t)) };
    if (r.d) o.d = Object.fromEntries(Object.entries(r.d).map(([k, t]) => [k, idx(ni, notes, t)]));
    if (r.m) o.m = Object.fromEntries(Object.entries(r.m).map(([w, a]) => [w, a == null ? null : a.join("|")]));
    if (r.s) o.s = r.s;
    return o;
  });
  return { states, provs, notes, rows: out };
}
