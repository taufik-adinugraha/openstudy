// What the page may say about each result, written from the claim table of spec/revamp-2026-10.md ("Claims the page
// may make", frozen in 43bd4bd with its dated amendments). A result comes from data/revamp/checks.json; with no result
// a function returns "" and the page leaves the sentence out. Where a result could mislead, the page shows the spec's
// honest explanations first (meta.json). Wording may be made plainer later; what a result allows may not change.
//
// Always: every hectare figure names its record and what it counts; clearing is described by land status and land use,
// never by who did it; the programs are measured, not judged (never "failed", "destroyed" or "illegal" in our voice);
// "planted after a fire" never becomes "burned in order to plant"; alerts are never summed into yearly totals;
// measurements (L-1, L-2, C3-1, KF-1, M-1 to M-6) are stated as measurements, never in a check's words.
import { f, int, word, aboutFrac } from "./fmt-page.js";

export const pct = (v, d = 1) => (v == null ? "—" : `${f(v * 100, d)}%`);
const signedPct = (r, d = 0) => { const v = (r - 1) * 100; return `${v > 0 ? "+" : v < 0 ? "−" : ""}${f(Math.abs(v), d)}%`; };
// a ratio said as a reader would: 4.91 -> "4.9 times", 0.595 -> "0.60 times"
export const times = (r) => (r == null ? "—" : `${r >= 1 ? f(r, 1) : f(r, 2)} times`);
const span = (a, b) => (a === b ? `${a}` : `${a}–${b}`);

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
  "Misses more than a quarter": { cls: "differ", word: "Misses over a quarter", icon: "✕" },
  "Mostly right": { cls: "agree", word: "Mostly right", icon: "✓" },
  "More than 15% not confirmed by the yearly map": { cls: "differ", word: "Many not confirmed", icon: "✕" },
};
export const NOT_RUN = { cls: "pending", word: "Not run", icon: "–" };
export const pill = (c) => (c?.status ? OUTCOME[c.status] ?? { cls: "unsure", word: c.status, icon: "·" } : NOT_RUN);

// the checks' names, as questions
export const NAME = {
  "L-3": "Has clearing moved east?", "C3-2": "Is nickel the new frontier for clearing?",
  "KF-3a": "Was forest killed by the 2015–16 fires planted more often than forest that did not burn?",
  "KF-3b": "Or as often as forest cleared without fire?", "KF-4": "BNPB's “80% of burned land becomes plantation”",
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
  if (c.status === "Its share rose because the west fell") return `The east's share rose from ${X} to ${Y}, because Sumatra and Kalimantan cleared less; the east's own clearing fell by ${pct(1 - v.east_kept, 0)}.`;
  if (c.status === "no clear shift east") return `No clear shift east: ${X}, then ${Y}.`;
  return "";
}

// ── C3-2: nickel ────────────────────────────────────────────────────────────────────────────────────────────────
export function c32(c) {
  const v = c?.value;
  if (!v) return "";
  if (c.status === "Nickel country is the new mining frontier") return `Clearing for mines and energy in nickel country grew ${times(v.nickel.R)} between 2016–2020 and 2021–2025, faster than in coal country (${times(v.coal.R)}).`;
  if (c.status === "Rising, but no faster than coal country") return `It grew ${times(v.nickel.R)}, about as fast as or slower than coal country (${times(v.coal.R)}).`;
  if (c.status === "No clear rise in nickel country") return "No clear rise in clearing for mines in nickel country.";
  return "";
}
// the check's own numbers, said beside the claim: the measured ratio against the mark, and coal country's
export function c32Numbers(c) {
  const v = c?.value, m = c?.mark;
  if (!v || !m) return "";
  return `In the 1 km cells whose main driver is mining or energy, old-growth loss in nickel country was ${f(v.nickel.R, 2)} times its ${span(...m.before)} yearly rate in ${span(...m.after)}; the check asked for at least ${f(m.min_ratio, 1)} times. In coal country it was ${f(v.coal.R, 2)} times.`;
}

// ── KF-3: what forest killed by fire became ─────────────────────────────────────────────────────────────────────
export function kf3a(c) {
  if (!c?.status || c.value == null) return "";
  const lead = "Old-growth forest killed by the 2015–16 fires was planted with oil palm by 2021";
  if (c.status === "Fire opened the way") return `${lead} ${f(c.value, 1)} times as often as similar forest nearby that did not burn.`;
  if (c.status === "Planted more often than forest that did not burn") return `${lead} ${f(c.value, 1)} times as often as similar forest nearby that did not burn: more, but not three times.`;
  if (c.status === "No clear difference") return `${lead} no more often than similar forest that did not burn.`;
  if (c.status === "Planted less often than forest that did not burn") return `${lead} less often than similar forest nearby that did not burn.`;
  return "";
}
export function kf3b(c) {
  if (!c?.status || c.value == null) return "";
  if (c.status === "Most planting followed direct clearing") return `but only about ${aboutFrac(c.value).replace(/^about /, "")} as often as forest cleared without fire.`;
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
  const r = KF4_READING[c.status];
  return `Of land under natural cover in ${c.mark?.before_year ?? ""} that burned in ${c.mark?.burn_year ?? ""}, ${pct(c.value)} (${pct(c.ci[0])}–${pct(c.ci[1])}) was plantation or farmland by ${c.mark?.after_year ?? ""}${r ? `: ${r}` : ""}.`;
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
  if (c.status === "B50 fits without new land, with exports near recent levels") return `A full year of B50 fits on today's planted area, with exports near recent levels, even if yields keep falling on their trend: supply of ${mt(B.supply_t)} against demand of ${mt(d.demand_t)}.`;
  if (c.status === "Depends on yields") return `Whether a full year of B50 fits depends on yields: at 2024's yield supply is ${mt(A.supply_t)}, on the falling trend ${mt(B.supply_t)}, against demand of ${mt(d.demand_t)}.`;
  return "";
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
export function f1(u, s) {
  const v = u?.value;
  if (!v || !s) return "";
  const after = span(...s.after), before = span(...s.before);
  if (u.status === "Clearing rose") return `In ${u.unit}, tree cover loss in ${after} was ${times(v.r_unit)} its ${before} average; in the neighbouring regencies, ${times(v.r_control)}. That is about ${int(Math.round(v.excess_ha / 100) * 100)} ha more than the neighbours' trend predicts.`;
  if (u.status === "No measurable change") return `${u.unit}: at regency scale, no change beyond the neighbours'.`;
  if (u.status === "Some rise, not clear") return `In ${u.unit}, tree cover loss in ${after} was ${times(v.r_unit)} its ${before} average; in the neighbouring regencies, ${times(v.r_control)}: some rise, not clear.`;
  if (u.status === "Clearing fell, against the neighbours") return `In ${u.unit}, tree cover loss in ${after} was ${times(v.r_unit)} its ${before} average; in the neighbouring regencies, ${times(v.r_control)}: it fell, against the neighbours.`;
  return "";
}
// the two ratios beside a "no measurable change", so the reader sees what was compared
export function f1Ratios(u, s) {
  const v = u?.value;
  if (!v || !s) return "";
  return `Tree cover loss in ${span(...s.after)} was ${times(v.r_unit)} its ${span(...s.before)} average, against ${times(v.r_control)} in the neighbouring regencies.`;
}
export function f3(u, s) {
  const v = u?.value;
  if (!v || !s) return "";
  const X = signedPct(v.r_unit), Y = signedPct(v.r_control);
  const when = `${span(...s.after)} against ${span(...s.before)}`;
  if (u.status === "Rose" || u.status === "Fell") return `Rice output in ${u.unit} changed ${X} against its neighbours' ${Y} (${when}).`;
  if (u.status === "No measurable change") return `Rice output in ${u.unit} changed ${X}, its neighbours' ${Y} (${when}): no measurable change.`;
  if (u.status === "A small change, not clear") return `Rice output in ${u.unit} changed ${X}, its neighbours' ${Y} (${when}): a small change, not clear.`;
  return "";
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
  if (c.status === "Misses more than a quarter") return `Radar alerts flagged only ${pct(c.value)} of 2025's old-growth loss.`;
  return "";
}
export function l5(c) {
  if (c?.value == null) return "";
  if (c.status === "Mostly right") return `${pct(c.value)} of high-confidence alert area in January–September 2025 shows as loss in the yearly map.`;
  if (c.status === "More than 15% not confirmed by the yearly map") return `Only ${pct(c.value)} of high-confidence alert area in January–September 2025 shows as loss in the yearly map.`;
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
    "Replanting takes land out of production for a time; it is ignored here, which flatters supply. Other feedstocks, such as used cooking oil, are ignored too.",
  "GLAD's fire map is calibrated for South and Southeast Asia and Australia together, not for Indonesia. Its least certain area is Sumatra, where land cleared and then burned may be mapped as fire-caused. That would raise the burned group's planting.":
    "GLAD's fire map is calibrated for South and Southeast Asia and Australia together, not for Indonesia. Its makers name Sumatra as a place where land cleared and then burned can be mapped as fire-caused. That would raise the burned group's planting.",
  "UMD's map has its own errors (13% false loss and 12% missed loss overall).":
    "UMD's map has its own errors: in its makers' check of the original map, published in 2013, 13% of mapped loss worldwide was false and 12% of real loss was missed.",
  "RADD does not cover mangroves, and an earlier alert on a pixel blocks a new one.":
    "RADD does not cover mangroves. A pixel's alert keeps the date its disturbance was first detected, and an alert not confirmed within 90 days is removed.",
  "Merauke's savanna and wetland are mostly below 30% canopy, so their clearing is largely outside tree cover loss.":
    "Tree cover loss counts only land that had at least 30% tree canopy in 2000, so clearing of open savanna and wetland is outside it.",
};
export const sourced = (list) => (list ?? []).map((t) => SOURCED[t] ?? t).filter(Boolean);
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
