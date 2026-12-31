// What the page may say about each result, written from the claim table of spec/revamp-2026-10.md ("Claims the page
// may make", frozen in 2c1d064 with its dated amendments). A result comes from data/revamp/checks.json; with no result
// a function returns "" and the page leaves the sentence out. Where a result could mislead, the page shows the spec's
// honest explanations first (meta.json). Wording may be made plainer later; what a result allows may not change.
//
// Always: every hectare figure names its record and what it counts; clearing is described by land status and land use,
// never by who did it; the programs are measured, not judged (never "failed", "destroyed" or "illegal" in our voice);
// "planted after a fire" never becomes "burned in order to plant"; alerts are never summed into yearly totals;
// measurements (L-1, L-2, C3-1, KF-1, M-1 to M-6) are stated as measurements, never in a check's words.
import { f, int, word, join } from "./fmt-page.js";

export const pct = (v, d = 1) => (v == null ? "—" : `${f(v * 100, d)}%`);
const signedPct = (r, d = 0) => { const v = (r - 1) * 100; return `${v > 0 ? "+" : v < 0 ? "−" : ""}${f(Math.abs(v), d)}%`; };
// a ratio said as a reader would: 4.91 -> "4.9 times", 0.595 -> "0.60 times"
export const times = (r) => (r == null ? "—" : `${r >= 1 ? f(r, 1) : f(r, 2)} times`);
const span = (a, b) => (a === b ? `${a}` : `${a}–${b}`);
// a ratio of after to before, said as a change in percent: 0.672 -> "33% below", 1.016 -> "2% above"; from double up, in times
export const change = (r) => (r == null ? "—" : r >= 2 ? `${f(r, 1)} times` : r >= 1.005 ? `${f((r - 1) * 100, 0)}% above` : r <= 0.995 ? `${f((1 - r) * 100, 0)}% below` : "level with");
// hectares or tonnes said for reading: to the hundred, or to the thousand from 100,000 up
const about = (v) => int(Math.abs(v) >= 1e5 ? Math.round(v / 1000) * 1000 : Math.abs(v) >= 1000 ? Math.round(v / 100) * 100 : Math.round(v / 10) * 10);

// ── outcome pills: always an icon and a word ─────────────────────────────────────────────────────────────────────
export const OUTCOME = {
  // L-3
  "Moved east": { cls: "differ", word: "Moved east", icon: "→" },
  "Its share rose because the west fell": { cls: "unsure", word: "Share rose as the west fell", icon: "≈" },
  "no clear shift east": { cls: "unsure", word: "No clear shift east", icon: "~" },
  // C3-2
  "Nickel country is the new mining frontier": { cls: "differ", word: "New frontier", icon: "↗" },
  "Rising, but no faster than coal country": { cls: "unsure", word: "Rising, no faster", icon: "≈" },
  "No clear rise in nickel country": { cls: "agree", word: "No clear rise", icon: "~" },
  // KF-3a, KF-3b
  "Fire opened the way": { cls: "differ", word: "Fire opened the way", icon: "↗" },
  "Planted more often than forest that did not burn": { cls: "unsure", word: "Planted more often", icon: "↗" },
  "Planted less often than forest that did not burn": { cls: "agree", word: "Planted less often", icon: "↘" },
  "No clear difference": { cls: "agree", word: "No clear difference", icon: "=" },
  "Most planting followed direct clearing": { cls: "agree", word: "Planting followed clearing", icon: "✓" },
  "Planted less often than forest cleared without fire": { cls: "agree", word: "Planted less often", icon: "↘" },
  "Planted more often than forest cleared without fire": { cls: "differ", word: "Planted more often", icon: "↗" },
  "As often as forest cleared without fire": { cls: "unsure", word: "As often", icon: "=" },
  // KF-4
  "Consistent with the statement": { cls: "agree", word: "Consistent", icon: "✓" },
  "Above it": { cls: "differ", word: "Above it", icon: "↗" },
  "Well below": { cls: "differ", word: "Well below", icon: "↘" },
  "Below, but not far": { cls: "unsure", word: "Below, not far", icon: "↘" },
  // P-1
  "B50 fits without new land, with exports near recent levels": { cls: "agree", word: "Fits", icon: "✓" },
  "Needs new land or lower exports": { cls: "differ", word: "Needs land or lower exports", icon: "!" },
  "Depends on yields": { cls: "unsure", word: "Depends on yields", icon: "?" },
  // F-1, F-3
  "Clearing rose": { cls: "differ", word: "Clearing rose", icon: "↗" },
  "Clearing fell, against the neighbours": { cls: "agree", word: "Clearing fell", icon: "↘" },
  "No measurable change": { cls: "unsure", word: "No measurable change", icon: "=" },
  "Some rise, not clear": { cls: "unsure", word: "Some rise, not clear", icon: "~" },
  Rose: { cls: "agree", word: "Rose", icon: "↗" },
  Fell: { cls: "differ", word: "Fell", icon: "↘" },
  "A small change, not clear": { cls: "unsure", word: "Not clear", icon: "~" },
  // C7-2
  "No clear link to lose": { cls: "unsure", word: "No clear link", icon: "~" },
  "No longer follows the price": { cls: "agree", word: "No longer follows", icon: "≠" },
  "Weaker, but not clearly": { cls: "unsure", word: "Weaker, not clearly", icon: "~" },
  "Still follows the price": { cls: "differ", word: "Still follows", icon: "=" },
  // L-4, L-5
  "Catches most of it": { cls: "agree", word: "Catches most", icon: "✓" },
  "Misses more than a quarter": { cls: "differ", word: "Misses more than 25%", icon: "✕" },
  "Mostly right": { cls: "agree", word: "Mostly right", icon: "✓" },
  "More than 15% not confirmed by the yearly map": { cls: "differ", word: "Many not in the yearly map", icon: "✕" },
};
export const NOT_RUN = { cls: "pending", word: "Not run", icon: "–" };
export const pill = (c) => (c?.status ? OUTCOME[c.status] ?? { cls: "unsure", word: c.status, icon: "·" } : NOT_RUN);

// the checks' names, as questions
export const NAME = {
  "L-3": "Has clearing moved east?", "C3-2": "Is nickel the new frontier for clearing?",
  "KF-3a": "Was forest killed by the 2015–16 fires planted more often than forest that did not burn?",
  "KF-3b": "Or as often as forest cleared without fire?", "KF-4": "BNPB's “80% of burned land turns into plantation land”",
  "P-1": "Can a full year of B50 be supplied from today's planted area?", "F-1": "Did clearing rise in the food-estate regencies?",
  "F-3": "Did rice output rise in the food-estate regencies?", "C7-2": "Does palm clearing still follow the palm oil price?",
  "L-4": "Do radar alerts catch the year's clearing?", "L-5": "Are the alerts right?",
  "P-2": "Do plantations hold forest-like carbon?", "C3-3": "Where does clearing fall by land status?",
  "C7-1": "Did the moratorium slow clearing, to 2025?",
};

// ── L-3: has clearing moved east? ────────────────────────────────────────────────────────────────────────────────
export function l3(c) {
  const v = c?.value;
  if (!v) return "";
  const X = pct(v.share_2011_2015), Y = pct(v.share_2021_2025);
  if (c.status === "Moved east") return `Sulawesi, Maluku and Papua's share of old-growth loss rose from ${X} in 2011–2015 to ${Y} in 2021–2025, and their own clearing held up.`;
  if (c.status === "Its share rose because the west fell") {
    const m = c.mark, when = m ? [` of ${span(...m.before)}`, ` of ${span(...m.after)}`] : ["", ""];
    return `A larger share of the clearing is now in the east (Sulawesi, Maluku and Papua): ${X} of the old-growth loss${when[0]}, ${Y}${when[1]}. The share rose because Sumatra and Kalimantan cleared less; the east itself lost ${pct(1 - v.east_kept, 0)} less than before.`;
  }
  if (c.status === "no clear shift east") return `No clear shift east: ${X}, then ${Y}.`;
  return "";
}

// ── C3-2: nickel ────────────────────────────────────────────────────────────────────────────────────────────────
export function c32(c) {
  const v = c?.value;
  if (!v) return "";
  if (c.status === "Nickel country is the new mining frontier") return `Clearing for mines and energy in nickel country grew ${times(v.nickel.R)} between 2016–2020 and 2021–2025, faster than in coal country (${times(v.coal.R)}).`;
  if (c.status === "Rising, but no faster than coal country") return `It grew ${times(v.nickel.R)}, about as fast as or slower than coal country (${times(v.coal.R)}).`;
  if (c.status === "No clear rise in nickel country") {
    // the registered outcome is "no clear rise"; the sentence says what was measured against the mark that names it
    const m = c.mark, P = c.reported?.by_province ?? {};
    const top = (m?.nickel ?? []).filter((p) => P[p]).reduce((a, p) => (a == null || P[p].R > P[a].R ? p : a), null);
    const first = v.nickel.R > 1
      ? `Clearing for mines in nickel country grew by ${pct(v.nickel.R - 1, 0)}${m ? ` between ${span(...m.before)} and ${span(...m.after)}, just short of the ${pct(m.min_ratio - 1, 0)} set beforehand to call it a new frontier, so the test scores it as no clear rise` : ""}.`
      : "Clearing for mines in nickel country did not grow.";
    const coal = v.coal?.R != null ? ` In coal country it ${v.coal.R < 1 ? `fell by ${pct(1 - v.coal.R, 0)}` : `grew by ${pct(v.coal.R - 1, 0)}`}${top && P[top].R >= 2 ? `; in ${top} alone it was ${f(P[top].R, 1)} times its earlier rate` : ""}.` : "";
    return `${first}${coal}`;
  }
  return "";
}
// the check's own numbers, said beside the claim: the measured ratio against the mark, and coal country's
export function c32Numbers(c) {
  const v = c?.value, m = c?.mark;
  if (!v || !m) return "";
  return `In the 1 km squares whose main cause is mining or energy, old-growth loss in nickel country went from about ${about(v.nickel.mean_2016_2020)} ha a year in ${span(...m.before)} to about ${about(v.nickel.mean_2021_2025)} ha a year in ${span(...m.after)}, ${f(v.nickel.R, 2)} times; the test asked for at least ${f(m.min_ratio, 1)} times. In coal country it went from about ${about(v.coal.mean_2016_2020)} to about ${about(v.coal.mean_2021_2025)} ha a year, ${f(v.coal.R, 2)} times.`;
}
// the size of it: nickel country's mining squares against all the old-growth forest Indonesia lost in the same years
export function c32Share(c, nationalHaAYear) {
  const v = c?.value;
  if (!v || !nationalHaAYear) return "";
  return `Those squares are about ${pct(v.nickel.mean_2021_2025 / nationalHaAYear, 1)} of the old-growth forest Indonesia lost in those years.`;
}

// ── KF-3: what forest killed by fire became ─────────────────────────────────────────────────────────────────────
export function kf3a(c) {
  if (!c?.status || c.value == null) return "";
  const lead = "Old-growth forest killed by the 2015–16 fires was planted with oil palm by 2021";
  if (c.status === "Fire opened the way") return `${lead} ${f(c.value, 1)} times as often as similar forest nearby that did not burn.`;
  if (c.status === "Planted more often than forest that did not burn") return `${lead} ${f(c.value, 1)} times as often as similar forest nearby that did not burn: more, but not three times.`;
  if (c.status === "No clear difference") return `${lead} about as often as similar forest nearby that did not burn (${f(c.value, 2)} times${Array.isArray(c.ci) ? `; the 95% range runs from ${f(c.ci[0], 2)} to ${f(c.ci[1], 2)}, so no clear difference` : ""}).`;
  if (c.status === "Planted less often than forest that did not burn") return `${lead} less often than similar forest nearby that did not burn.`;
  return "";
}
export function kf3b(c) {
  if (!c?.status || c.value == null) return "";
  if (c.status === "Most planting followed direct clearing") return `but only about ${pct(c.value, 0)} as often as forest cleared without fire.`;
  if (c.status === "Planted less often than forest cleared without fire") return "less often than forest cleared without fire.";
  if (c.status === "As often as forest cleared without fire") return "about as often as forest cleared without fire.";
  if (c.status === "Planted more often than forest cleared without fire") return "more often than forest cleared without fire.";
  return "";
}
// the two results as one sentence, the KF-3b clause joined to KF-3a's
export function kf3(a, b) {
  const A = kf3a(a), B = kf3b(b);
  if (!A) return "";
  if (!B) return A;
  return `${A.replace(/\.$/, "")}, ${a.status === "Fire opened the way" ? B : B.replace(/^but /, "and ")}`;
}
export const ci = (c, d = 2) => (Array.isArray(c?.ci) ? `${f(c.ci[0], d)}–${f(c.ci[1], d)}` : "");

// ── KF-4: BNPB's 80% ────────────────────────────────────────────────────────────────────────────────────────────
const KF4_READING = { "Consistent with the statement": "consistent with the statement", "Above it": "above it",
  "Below, but not far": "below it, but not far", "Well below": "well below" };
export function kf4(c) {
  if (c?.value == null || !Array.isArray(c.ci)) return "";
  const r = KF4_READING[c.status], m = c.mark ?? {}, R = c.reported ?? {};
  const first = `Of natural land (forest, shrub and fern in ${m.before_year ?? ""}) that burned in ${m.burn_year ?? ""}, ${pct(c.value)} (${pct(c.ci[0])}–${pct(c.ci[1])}) was plantation or farmland by ${m.after_year ?? ""}`;
  // the statement spoke of burned land, so the record's two wider readings are said beside the one the test was set on
  const said = c.status === "Well below" && m.statement != null ? `well below the ${pct(m.statement, 0)} in the statement` : r;
  if (R.forest_in_2018 == null || R.all_land_burned_2019 == null) return `${first}${said ? `: ${said}` : ""}.`;
  const wider = ` Of land that was forest in ${m.before_year}, ${pct(R.forest_in_2018)}; of all land that burned, counting land that was already farmed, ${pct(R.all_land_burned_2019)}.`;
  const all = [c.value, R.forest_in_2018, R.all_land_burned_2019];
  const close = m.statement == null ? "" : c.status === "Well below" && all.every((x) => x < (m.well_below_upper ?? m.statement))
    ? ` All three are well below the ${pct(m.statement, 0)} in the statement.` : said ? ` The first, the one the test was set on, is ${said}.` : "";
  return `${first}.${wider}${close}`;
}
// the three readings as a range, for a chart title: "Between 10% and 38%"
export function kf4Range(c) {
  const R = c?.reported ?? {};
  const all = [c?.value, R.forest_in_2018, R.all_land_burned_2019].filter((x) => x != null);
  return all.length > 1 ? `Between ${pct(Math.min(...all), 0)} and ${pct(Math.max(...all), 0)}` : c?.value != null ? `About ${pct(c.value, 0)}` : "";
}

// ── P-1: B50 ────────────────────────────────────────────────────────────────────────────────────────────────────
const mt = (t) => `${f(t / 1e6, 1)} million tonnes`;
const mha = (h) => `${f(h / 1e6, 2)} million ha`;
export function p1(c) {
  const v = c?.value, d = c?.detail;
  if (!v || !d) return "";
  const A = v.a_flat, B = v.b_trend, T = c.inputs?.trend_line, Y = c.year;
  const trend = T ? `${T.from}–${T.to}` : "";
  if (c.status === "Needs new land or lower exports") return `A full year of B50 in ${Y} needs new land or lower exports: demand of ${mt(d.demand_t)} of palm oil against ${mt(A.supply_t)} from today's planted area at ${T?.to}'s yield, or ${mt(B.supply_t)} if yields keep falling on their ${trend} trend. The gap, ${f(A.gap_t / 1e6, 1)} to ${f(B.gap_t / 1e6, 1)} million tonnes, is the output of about ${f(A.land_ha / 1e6, 2)} to ${mha(B.land_ha)} of mature palms.`;
  if (c.status === "B50 fits without new land, with exports near recent levels") return `A full year of B50 fits on today's planted area, even if yields keep falling on their trend: supply of ${mt(B.supply_t)} against demand of ${mt(d.demand_t)}. ${p1Spare(c)}`;
  if (c.status === "Depends on yields") return `Whether a full year of B50 fits depends on yields: at 2024's yield supply is ${mt(A.supply_t)}, on the falling trend ${mt(B.supply_t)}, against demand of ${mt(d.demand_t)}.`;
  return "";
}

// what is left over, on both readings of "exports near recent levels": the test's cut, and exports at their full average
export function p1Spare(c) {
  const v = c?.value, d = c?.detail, I = c?.inputs, X = c?.reported?.exports_no_cut;
  if (!v || !d || v.a_flat.gap_t > 0) return "";
  const yrs = d.export_years?.length ? `${span(d.export_years[0], d.export_years[d.export_years.length - 1])} ` : "";
  const cut = `That leaves ${f(-v.b_trend.gap_t / 1e6, 1)} to ${f(-v.a_flat.gap_t / 1e6, 1)} million tonnes of palm oil to spare with exports at ${I?.export_share != null ? pct(I.export_share, 0) : "a part"} of their ${yrs}average`;
  if (!X) return `${cut}.`;
  const full = X.a_flat <= 0 && X.b_trend <= 0 ? `${f(-X.b_trend / 1e6, 1)} to ${f(-X.a_flat / 1e6, 1)} million tonnes to spare`
    : X.a_flat > 0 && X.b_trend > 0 ? `a gap of ${f(X.a_flat / 1e6, 1)} to ${f(X.b_trend / 1e6, 1)} million tonnes` : `between ${f(-X.a_flat / 1e6, 1)} million tonnes to spare and a gap of ${f(X.b_trend / 1e6, 1)} million tonnes`;
  return `${cut}; with exports at the full average, ${full}.`;
}
// the assumption that carries the surplus: every palm still young in the base year bears by the test's year
export function p1Young(c) {
  const v = c?.value, d = c?.detail, T = c?.inputs?.trend_line;
  if (!v || !d?.bps_2024 || !d.supply_base_t || !T) return "";
  const add = v.a_flat.supply_t - d.supply_base_t;
  return `Supply counts every palm that was still young in ${T.to}, ${mha(d.bps_2024.immature_ha)} beside ${mha(d.bps_2024.mature_ha)} of mature palms, as bearing by ${c.year} at the yield of mature palms. That step adds ${mt(add)} to ${T.to}'s ${mt(d.supply_base_t)}${v.a_flat.gap_t < 0 && add > -v.a_flat.gap_t ? ", more than the whole amount to spare: if the young palms bear later or less, the surplus shrinks or goes" : ""}.`;
}

// P-1 was amended after its first result (the spec's Amendment 5). Both pages say so in these words; the first result
// stays in the record (reported.as_registered) and is shown beside the amended one.
const lower = (s) => (s ? s.charAt(0).toLowerCase() + s.slice(1) : "");
export function p1Amended(c, when, figure) {
  const r = c?.reported?.as_registered;
  if (!r?.status || !when) return "";
  return `This check was amended on ${when}, after its first result, to count the same products on both sides and to use the energy ministry's ${figure ? `${figure} ` : "newer "}figure; as first registered it said “${lower(r.status)}”.`;
}
// a gap in tonnes said as a reader would: a gap, or what is to spare
export const gapSaid = (g, d = 1) => (g > 0 ? `a gap of ${f(g / 1e6, d)} million tonnes` : `${f(-g / 1e6, d)} million tonnes to spare`);
// the first result, in the words its outcome allowed
export function p1First(c) {
  const r = c?.reported?.as_registered, v = r?.value;
  if (!v) return "";
  return `As first registered, with supply counted as crude palm oil only and biodiesel at ${f(r.biodiesel_t / 1e6, 1)} million tonnes: demand of ${mt(r.demand_t)} against supply of ${mt(v.a_flat.supply_t)} at ${c.inputs?.trend_line?.to}'s yield or ${mt(v.b_trend.supply_t)} on the trend, a gap of ${f(v.a_flat.gap_t / 1e6, 2)} to ${f(v.b_trend.gap_t / 1e6, 2)} million tonnes, the output of about ${f(v.a_flat.land_ha / 1e6, 2)} to ${mha(v.b_trend.land_ha)} of mature palms: “${lower(r.status)}”.`;
}

// ── F-1, F-3: food estates ──────────────────────────────────────────────────────────────────────────────────────
// Each unit's comparison group, in the words of the spec's unit tables ("F-1's units", "F-3's units"). None of them is
// "the neighbours": Merauke's is the rest of South Papua, the others' the rest of their province, and Humbang
// Hasundutan's leaves out the regencies next to it that the program also names.
const F1_GROUP = {
  Merauke: (s) => ({ long: `the other ${word(s.control.length)} regencies of South Papua (${join(s.control)})`, short: "the rest of South Papua" }),
  "Gunung Mas": () => ({ long: "the rest of Central Kalimantan, without Kapuas and Pulang Pisau", short: "the rest of Central Kalimantan" }),
  "Kapuas and Pulang Pisau": () => ({ long: "the rest of Central Kalimantan, without Gunung Mas", short: "the rest of Central Kalimantan" }),
  "Humbang Hasundutan": () => ({ long: "the rest of North Sumatra, without the three other regencies named in the program (North Tapanuli, Central Tapanuli and Pakpak Bharat)", short: "the rest of North Sumatra" }),
};
export const f1Group = (u, s) => F1_GROUP[u?.unit]?.(s ?? { control: [] }) ?? { long: "the comparison regencies", short: "the comparison regencies" };
const F3_GROUP = {
  Merauke: (u) => ({ long: `${word(u.control.length)} other regencies of Papua with rice records, as the province was before 2022 (${join(u.control)})`, short: `those ${word(u.control.length)} regencies` }),
  "Kapuas and Pulang Pisau": (u) => ({ long: `the rest of Central Kalimantan${u.control.includes("Gunung Mas") ? ", a group that includes Gunung Mas, itself a program regency" : ""}`, short: "the rest of Central Kalimantan" }),
};
export const f3Group = (u) => F3_GROUP[u?.unit]?.(u) ?? { long: "the comparison regencies", short: "the comparison regencies" };
// old-growth loss alone, reported beside the test: true where it ran above the group's trend by the test's own bounds
// for "no measurable change" (the ratio and the hectares), while tree cover loss did not
export const f1OldGrowthUp = (u, mark) => { const o = u?.reported?.old_growth; return !!(o && mark && o.excess_ha >= mark.none_excess_ha && o.r_unit >= mark.none_ratio * o.r_control); };
const yearsOf = (s, a, b) => s.years.map((y, i) => ({ y, v: s.unit_ha[i] })).filter((d) => d.y >= a && d.y <= b);
export function f1(u, s, mark) {
  const v = u?.value;
  if (!v || !s) return "";
  const after = span(...s.after), before = span(...s.before), G = f1Group(u, s), og = u.reported?.old_growth;
  if (u.status === "Clearing rose") {
    const yrs = s.unit_ha ? yearsOf(s, ...s.after) : [];
    const each = yrs.length > 1 && yrs.length <= 3 ? ` (${join(yrs.map((d) => `${int(d.v)} ha in ${d.y}`))})` : "";
    const top = yrs.length ? Math.max(...yrs.map((d) => d.v)) : null;
    const higher = top != null ? s.years.map((y, i) => ({ y, v: s.unit_ha[i] })).filter((d) => d.y < s.before[0] && d.v > top) : [];
    return `In ${u.unit}, tree cover loss, a wider count than old-growth forest, was ${times(v.r_unit)} its ${before} average in ${after}${each}; in ${G.long} it was ${change(v.r_control)} their ${before} average. That is about ${about(v.excess_ha)} ha more than that group's trend predicts${og?.excess_ha > 0 ? `; counting old-growth forest only, about ${about(og.excess_ha)} ha more` : ""}.`
      + (higher.length ? ` ${u.unit}'s tree cover loss was higher still in ${join(higher.map((d) => String(d.y)))} (${join(higher.map((d) => int(d.v)))} ha).` : "");
  }
  if (u.status === "No measurable change") {
    // the registered outcome is "no measurable change": it means "did not rise by the rule". The sentences say what the
    // numbers show, a fall as a fall, and the old-growth count where it points the other way.
    const far = mark ? Math.abs(v.excess_ha) >= mark.rose_excess_ha : false;
    const size = !far ? ` That is about the same: ${about(Math.abs(v.excess_ha))} ha ${v.excess_ha < 0 ? "less" : "more"} than that group's trend predicts.`
      : v.excess_ha < 0 ? ` It fell more than the group's: about ${about(-v.excess_ha)} ha less than the group's trend predicts. The test calls it a fall only when the ratio is at most ${pct(1 / mark.rose_ratio, 0)} of the group's, so it is scored as no measurable change.`
        : ` That is about ${about(v.excess_ha)} ha more than the group's trend predicts, short of the ${f(mark.rose_ratio, 0)} times the group's ratio the test asked for.`;
    const old = f1OldGrowthUp(u, mark) ? ` Old-growth forest loss alone, reported beside the test, points the other way: it was ${change(og.r_unit)} its earlier level while the group's was ${change(og.r_control)}, about ${about(og.excess_ha)} ha more than the group's trend predicts.` : "";
    return `${u.unit}: no rise at regency scale. Tree cover loss in ${after} was ${change(v.r_unit)} its ${before} average; in ${G.long}, ${change(v.r_control)}.${size}${old}`;
  }
  if (u.status === "Some rise, not clear") return `In ${u.unit}, tree cover loss in ${after} was ${change(v.r_unit)} its ${before} average; in ${G.long}, ${change(v.r_control)}: some rise, not clear.`;
  if (u.status === "Clearing fell, against the neighbours") return `In ${u.unit}, tree cover loss in ${after} was ${change(v.r_unit)} its ${before} average; in ${G.long}, ${change(v.r_control)}: it fell against that group.`;
  return "";
}
// one clause for the short answers: what rose, against which group
export function f1Short(u, s) {
  const v = u?.value;
  if (!v || !s || u.status !== "Clearing rose") return "";
  return `In ${u.unit}, tree cover loss in ${span(...s.after)} was ${times(v.r_unit)} its ${span(...s.before)} average, while in ${f1Group(u, s).short} it ${v.r_control < 1 ? "fell" : "rose less"}.`;
}
const mean = (xs) => xs.reduce((a, b) => a + b, 0) / xs.length;
const win = (s, k, [a, b]) => mean(s.years.map((y, i) => ({ y, v: s[k][i] })).filter((d) => d.y >= a && d.y <= b).map((d) => d.v));
// the tonnes behind a rice test's two ratios, from the yearly series the record's ratios were computed on
export function f3Tonnes(s) {
  if (!s?.unit_t || !s?.control_t) return null;
  return { unit: [win(s, "unit_t", s.before), win(s, "unit_t", s.after)], control: [win(s, "control_t", s.before), win(s, "control_t", s.after)] };
}
export function f3(u, s) {
  const v = u?.value;
  if (!v || !s) return "";
  const X = signedPct(v.r_unit), Y = signedPct(v.r_control), G = f3Group(u), T = f3Tonnes(s);
  const a1 = s.after[0] === s.after[1] ? "" : " a year", b1 = s.before[0] === s.before[1] ? "" : " a year";
  const went = (r) => (r >= 1 ? "rose" : "fell");
  const end = u.status === "No measurable change" ? ": no measurable change against that group" : u.status === "A small change, not clear" ? ": a small change against that group, not clear" : "";
  if (!["Rose", "Fell", "No measurable change", "A small change, not clear"].includes(u.status)) return "";
  if (!T) return `Rice output in ${u.unit} changed ${X} (${span(...s.after)} against ${span(...s.before)}); in ${G.long}, ${Y}${end}.`;
  return `Rice output in ${u.unit} ${went(v.r_unit)} from about ${about(T.unit[0])} t${b1} in ${span(...s.before)} to about ${about(T.unit[1])} t${a1} in ${span(...s.after)} (${X}). In ${G.long}, it ${went(v.r_control)} from about ${about(T.control[0])} t to about ${about(T.control[1])} t (${Y})${end}.`;
}
// one clause for the short answers
export function f3Short(u, s) {
  const T = f3Tonnes(s);
  if (!u?.value || !T) return "";
  return `Rice output in ${u.unit} ${u.value.r_unit >= 1.9 && u.value.r_unit < 2.1 ? "nearly doubled" : u.value.r_unit >= 1 ? "rose" : "fell"}, from about ${about(T.unit[0])} t${s.before[0] === s.before[1] ? "" : " a year"} in ${span(...s.before)} to about ${about(T.unit[1])} t${s.after[0] === s.after[1] ? "" : " a year"} in ${span(...s.after)}.`;
}

// ── C7-2: price ─────────────────────────────────────────────────────────────────────────────────────────────────
export function c72(c) {
  if (!c?.status) return "";
  if (c.status === "No longer follows the price") return "Since 2016, palm clearing no longer follows the palm oil price as it did in 2001–2015.";
  if (c.status === "Weaker, but not clearly") return "Since 2016 the link between palm clearing and the palm oil price is weaker, but not clearly.";
  if (c.status === "Still follows the price") return "Palm clearing still follows the palm oil price as it did in 2001–2015.";
  if (c.status === "No clear link to lose") return "There was no clear link between palm clearing and the price even before 2016.";
  return "";
}

// ── L-4, L-5: alerts ────────────────────────────────────────────────────────────────────────────────────────────
export function l4(c) {
  if (c?.value == null) return "";
  if (c.status === "Catches most of it") return `Radar alerts flagged ${pct(c.value)} of 2025's old-growth loss within three months either side of that year.`;
  if (c.status === "Misses more than a quarter") return `Radar alerts flagged ${pct(c.value)} of 2025's old-growth loss.`;
  return "";
}
export function l5(c) {
  if (c?.value == null) return "";
  if (c.status === "Mostly right") return `${pct(c.value)} of high-confidence alert area in January–September 2025 shows as loss in the yearly map.`;
  if (c.status === "More than 15% not confirmed by the yearly map") return `Of the area radar flagged with high confidence in January–September 2025, ${pct(c.value)} shows as loss in the yearly map. The rest is not all false alarms: an alert can be real disturbance that the yearly map does not count as loss, such as a logging road or forest partly cleared.`;
  return "";
}

// ── the measurements, stated as measurements ──────────────────────────────────────────────────────────────────
export function l1(m) {
  if (m?.value == null) return "";
  return `The average of 2023–2025 was ${pct(m.value)} above the average of 2020–2022.`;
}
export function l2(m) {
  if (m?.agree == null) return "";
  return `From one year to the next, the ministry's net figure and the satellite count moved the same way in ${word(m.agree)} of ${word(m.steps)} steps between ${m.pairs?.[0]?.from} and ${m.pairs?.[m.pairs.length - 1]?.to}.`;
}
export function c31(m) {
  const n = m?.Indonesia;
  if (!n) return "";
  const k = m.Kalimantan;
  return `Big oil palm and pulpwood plantations took about ${pct(n.mean_2008_2012, 0)} of the old-growth forest cleared in 2008–2012, and about ${pct(n.mean_2020_2024, 0)} in 2020–2024${k ? ` (in Kalimantan, ${pct(k.mean_2008_2012, 0)} and ${pct(k.mean_2020_2024, 0)})` : ""}.`;
}

// The honest explanations were registered with the spec, and the article shows them as registered. Where a registered
// sentence says more than its source does, the main page gives the sentence the source supports instead (source audit,
// November 2026). Keyed by the registered sentence, so a sentence the spec does not hold changes nothing. A sentence
// given as "" had no source that could be found, and the main page leaves it out.
const SOURCED = {
  "GAPKI's and BPS's production differ by about 2.7 Mt, and area estimates by up to 5 million ha.":
    "GAPKI's and BPS's figures for 2024's crude palm oil differ by about 2.7 Mt.",
  "The 2023–24 El Niño lowered yields, which steepens the trend.": "",
  "Replanting takes land out of production for about three years; it is ignored here, which flatters supply. Other feedstocks, such as used cooking oil, are ignored too.":
    "Replanting takes land out of production for a time; it is ignored here, which makes supply look larger than it is. Other feedstocks, such as used cooking oil, are ignored too.",
  "GLAD's fire map is calibrated for South and Southeast Asia and Australia together, not for Indonesia. Its least certain area is Sumatra, where land cleared and then burned may be mapped as fire-caused. That would raise the burned group's planting.":
    "GLAD's fire map is calibrated for South and Southeast Asia and Australia together, not for Indonesia. Its makers name Sumatra as a place where land cleared and then burned can be mapped as fire-caused. That would raise the burned group's planting.",
  "UMD's map has its own errors (13% false loss and 12% missed loss overall).":
    "UMD's map has its own errors: in its makers' check of the original map, published in 2013, 13% of mapped loss worldwide was false and 12% of real loss was missed.",
  "RADD does not cover mangroves, and an earlier alert on a pixel blocks a new one.":
    "RADD does not cover mangroves. A pixel's alert keeps the date its disturbance was first detected, and an alert not confirmed within 90 days is removed.",
  "Merauke's savanna and wetland are mostly below 30% canopy, so their clearing is largely outside tree cover loss.":
    "Tree cover loss counts only land that had at least 30% tree canopy in 2000, so clearing of open savanna and wetland is outside it.",
};
// The same sentences in plainer words, for the main page: names spelled out, no accuracy jargon, and the comparison
// groups called what they are. Keyed by the sentence the page would otherwise show; the meaning does not change.
const PLAIN = {
  "UMD's detection of small clearings improved over 2011–2025.": "The University of Maryland's detection of small clearings improved over 2011–2025.",
  "The map gives one dominant driver per 1 km cell, so small mines in mixed cells are missed.": "The map gives one main cause per square kilometre, so small mines in mixed squares are missed.",
  "The class has low producer's accuracy, which means undercounting.": "The map misses much of the loss that mines cause, so this count is too low.",
  "GLAD's fire map is calibrated for South and Southeast Asia and Australia together, not for Indonesia. Its makers name Sumatra as a place where land cleared and then burned can be mapped as fire-caused. That would raise the burned group's planting.":
    "The University of Maryland's fire map is calibrated for South and Southeast Asia and Australia together, not for Indonesia. Its makers name Sumatra as a place where land cleared and then burned can be mapped as fire-caused. That would raise the burned group's planting.",
  "Descals's 2021 map misses palms younger than about three years and some smallholdings. Pulpwood is not in it.": "The 2021 oil palm map (Descals et al.) misses palms younger than about three years and some smallholdings. Pulpwood is not in it.",
  "MapBiomas's classes are about 75–77% accurate, and shrub is confused with young plantation.": "The land-cover map's classes (MapBiomas Indonesia) are about 75–77% accurate, and shrub is confused with young plantation.",
  "The program's own roads can reach the control regencies.": "The program's own roads can reach the comparison regencies.",
  "UMD's map has its own errors: in its makers' check of the original map, published in 2013, 13% of mapped loss worldwide was false and 12% of real loss was missed.":
    "The University of Maryland's yearly map has its own errors: in its makers' check of the original map, published in 2013, 13% of mapped loss worldwide was false and 12% of real loss was missed.",
  "An unconfirmed alert can be real disturbance that the yearly map does not count as loss: partial clearing, logging roads, flooding.":
    "An alert the yearly map does not show can be real disturbance that the map does not count as loss: partial clearing, logging roads, flooding.",
};
export const sourced = (list) => (list ?? []).map((t) => SOURCED[t] ?? t).filter(Boolean);
// what the main page shows: the sourced sentences, in plain words
export const plain = (list) => sourced(list).map((t) => PLAIN[t] ?? t);
// the registered sentences no source was found for
export const unsourced = (list) => (list ?? []).filter((t) => SOURCED[t] === "");
// the registered sentences the article shows as written and then puts right, each with what its source supports
export const amended = (list) => (list ?? []).filter((t) => SOURCED[t]).map((t) => SOURCED[t]);

// what a check that has not run waits for, in the spec's words
export const WAITS = {
  "P-2": "It needs an open map of above-ground biomass whose terms allow any use; none was obtained.",
  "C3-3": "It needs a copy of the forest-estate map that can be downloaded without an account; that map has no licence.",
  "C7-1": "It needs a licensed copy of the 2011 moratorium map; none was found.",
};
