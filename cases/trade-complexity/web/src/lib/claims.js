// What each check's outcome allows the page to say, in the wording the plan fixed before any check was computed
// (spec/revamp-2026-10.md, "Claims the page may make"). Each function takes a check's exported record and returns the
// sentence for the outcome that record holds; the figures are read from the record, never typed. The marks below are
// the plan's own pass marks, which a sentence sometimes has to name.
import { f, int, pct, word, join } from "./fmt-page.js";

const p1 = (v) => pct(v, 1), p0 = (v) => pct(v, 0);
export const MARKS = { r_ladder: 3.3, battery_share: 20, jobs_rise: 100000, quarters_needed: 40, wdi_gate: 3, palm_duty_year: 2011,
  stage_move: 10, share_points: 2, concentrated: 200 / 3, no_import_share: 5 };
// plain names for the HS chapters the story names (labels only; BPS's own chapter names are in the Explore tool)
export const CHAPTER_SAY = { "27": "fuels such as coal, oil and gas", "15": "palm oil and other fats and oils", "72": "iron and steel", "85": "electrical goods and electronics",
  "84": "machinery", "87": "vehicles and parts", "71": "gold and jewellery", "75": "nickel", "39": "plastics", "64": "footwear", "26": "ores",
  "38": "chemical products", "40": "rubber", "48": "paper", "29": "organic chemicals", "10": "cereals", "23": "animal feed", "73": "articles of iron and steel",
  "62": "woven clothing", "61": "knitted clothing", "03": "fish and shrimp", "47": "wood pulp", "44": "wood", "74": "copper", "76": "aluminium", "31": "fertilisers", "17": "sugar", "12": "oil seeds" };
// marks on the history chart: the years of four turns told in the chapter
// the same chapters, short enough for a chart's row label
export const CHAPTER_SHORT = { "27": "Mineral fuels", "15": "Palm oil, other fats", "72": "Iron and steel", "85": "Electrical, electronics", "84": "Machinery",
  "87": "Vehicles and parts", "71": "Gold, jewellery", "39": "Plastics", "38": "Chemical products", "29": "Organic chemicals", "73": "Iron, steel articles", "26": "Ores", "64": "Footwear", "40": "Rubber", "10": "Cereals", "23": "Animal feed" };
export const HISTORY_MARKS = [{ x: 1973, label: "oil boom" }, { x: 1986, label: "oil crash" }, { x: 1998, label: "crisis", dy: 14 }, { x: 2014, label: "ore ban" }];

const is = (status, re) => re.test(String(status ?? ""));

// ── stages and the two records ──────────────────────────────────────────────────────────────────────────────────
export const yn1a = (s, a) => (is(s, /^Moved toward processed/) ? "Yes." : is(s, /^Moved toward raw/) ? "No: toward raw goods." : is(s, /^No clear change/) ? "No clear change."
  : a?.delta != null ? `A small shift toward ${a.delta < 0 ? "raw" : "processed"} goods, not clear.` : "A small shift, not clear.");
export function say1a(a) {
  const base = `By the UN's Broad Economic Categories, processed and finished goods were ${p1(a.S_before)} of Indonesia's exports in 2000–2002 and ${p1(a.S_after)} in 2022–2024`;
  if (is(a.status, /^Moved toward/) || is(a.status, /^No clear change/)) return `${base}.`;
  return `${base}: ${f(Math.abs(a.delta), 1)} points ${a.delta < 0 ? "lower" : "higher"}, short of the ${MARKS.stage_move} points set beforehand for calling it a move either way.`;
}
export function say1b(b, c) {
  const head = `CEPII's reconciled records put Indonesia's exports about ${p0(c.excess_pct)} above BPS's in 2022–2024`;
  return is(b.status, /agree/) ? `${head}, but split them among partners and products within ${MARKS.share_points} points of BPS in ${b.n_agree} of ${b.n_pairs} comparisons.`
    : `${head}, and differ by more than ${MARKS.share_points} points in ${b.n_pairs - b.n_agree} of ${b.n_pairs} comparisons.`;
}
export function say1c(c) {
  const d = c.by_destination, h = c.by_chapter;
  if (is(c.status, /^Spread/)) return `The difference is spread: the three destinations with the largest gaps (${join(d.top3.map(([n]) => n))}) hold ${p1(d.share)} of it, and the three product chapters with the largest hold ${p1(h.share)}, both short of the ${p0(MARKS.concentrated)} set beforehand for calling it concentrated.`;
  return `The records differ most for ${join(d.top3.map(([n]) => n))} among destinations (${p1(d.share)} of the difference) and for three product chapters (${p1(h.share)}).`;
}
export function sayM1(m, yrs) {
  const avg = (w) => (w.years.length > 1 ? "on average " : "");
  return `China bought ${p1(m.exports.first.mean_pct)} of what Indonesia sold ${avg(m.exports.first)}in ${yrs(m.exports.first.years)} and ${p1(m.exports.last.mean_pct)} ${avg(m.exports.last)}in ${yrs(m.exports.last.years)}. It supplied ${p1(m.imports.first.mean_pct)} of what Indonesia bought ${avg(m.imports.first)}in ${yrs(m.imports.first.years)}, the earliest years BPS's books give, and ${p1(m.imports.last.mean_pct)} ${avg(m.imports.last)}in ${yrs(m.imports.last.years)}.`;
}

// ── fuel ────────────────────────────────────────────────────────────────────────────────────────────────────────
export const yn2a = (s) => (is(s, /^Biodiesel replaced/) ? "Yes." : is(s, /^Only in some/) ? "Only in some years." : "No.");
export function say2a(a, counted, not) {
  const n = a.years.length;
  if (is(a.status, /^Biodiesel replaced/)) return `in ${a.n} of the ${n} years when the blend rose, diesel imports fell by at least half the rise in biodiesel.`;
  if (is(a.status, /^Only in some/)) return `only in ${a.n} of the ${n} years when the blend rose (${join(counted.map(String))}) did diesel imports fall by at least half the rise in biodiesel; in ${join(not.map(String))} they did not.`;
  return `diesel imports did not fall with the blend steps: in ${n - a.n} of the ${n} years (${join(not.map(String))}) they fell by less than half the rise in biodiesel, or rose.`;
}
export const yn2b = (s) => (is(s, /price story/) ? "Year to year, prices more than volumes." : is(s, /volume story/) ? "Year to year, volumes more than prices." : "Prices and volumes both.");
// the same sum made once between the first and the last year the check reads (the export makes it from the same tables)
export function say2bWhole(w) {
  const bn = (v) => `US$${f(Math.abs(v) / 1e3, 1)} billion`, part = (v) => (v >= 0 ? `added ${bn(v)} to` : `took ${bn(v)} off`);
  return `Over the whole period the amount bought grew: ${f(w.kt_from / 1e3, 1)} million tonnes of crude oil and oil products in ${w.from}, ${f(w.kt_to / 1e3, 1)} million in ${w.to}. Split once between those two years by the same sum, volumes ${part(w.V)} the bill and prices ${part(w.P)} it.`;
}
export function say2b(b) {
  if (is(b.status, /price story/)) return `in ${b.n_price} of ${b.n_years} years, prices moved the oil-and-gas import bill more than volumes did`;
  if (is(b.status, /volume story/)) return `volumes moved the oil-and-gas import bill more than prices in ${b.n_volume} of ${b.n_years} years`;
  return `prices led in ${b.n_price} years, volumes in ${b.n_volume}`;
}
export function say2c(o, months, what, kt) {
  const share = p1(100 * o.share_of_base);
  return is(o.status, /^Consistent/)
    ? `BPS recorded ${kt(o.recorded_t)} on these lines in ${months}, ${share} of the average for the same months in 2023 and 2024. That is within the ${MARKS.no_import_share}% set beforehand for calling the record consistent with the statement.`
    : `The record shows ${kt(o.recorded_t)} on these lines in ${months}, ${share} of the average for the same months in 2023 and 2024.`;
}

// ── palm oil ────────────────────────────────────────────────────────────────────────────────────────────────────
export const yn3a = (s) => (is(s, /^Shifted toward refined/) ? "Yes: the mix turned toward refined oil after the duty change, and Malaysia's did not." : is(s, /^Malaysia shifted more/) ? "No: Malaysia shifted more." : is(s, /^No clear difference/) ? "No clear difference from Malaysia." : "Some, not clear.");
export function say3a(p) {
  const w = p.windows;
  // the plan's sentence with the two changes spelt out: its "Z points more than Malaysia's share" is the gap between the changes
  if (is(p.status, /^Shifted toward refined/)) return `after the ${MARKS.palm_duty_year} duty change, refined oil rose from ${p1(w.IDN.before)} to ${p1(w.IDN.after)} of Indonesia's palm oil exports, a rise of ${f(p.delta_idn, 1)} points. Malaysia's share went from ${p1(w.MYS.before)} to ${p1(w.MYS.after)}, a ${p.delta_mys < 0 ? "fall" : "rise"} of ${f(Math.abs(p.delta_mys), 1)} points. The gap between the two changes is ${f(p.D, 1)} points.${w.IDN.after < w.MYS.after ? " Indonesia's share was still below Malaysia's." : ""}`;
  return `after the ${MARKS.palm_duty_year} duty change, refined oil went from ${p1(w.IDN.before)} to ${p1(w.IDN.after)} of Indonesia's palm oil exports and from ${p1(w.MYS.before)} to ${p1(w.MYS.after)} of Malaysia's.`;
}

// ── nickel ──────────────────────────────────────────────────────────────────────────────────────────────────────
export const yn4a = (s) => (is(s, /^Volume-led/) ? "Mostly more nickel." : is(s, /^Led by value/) ? "Mostly more value per tonne." : "Both.");
export function say4a(a) {
  if (is(a.status, /^Volume-led/)) return `counted in nickel, ${p0(100 * a.share)} of the export rise from 2017–2019 to 2023–2025 came from shipping more nickel.`;
  if (is(a.status, /^Led by value/)) return `most of the export rise from 2017–2019 to 2023–2025 came from more value per tonne of nickel, world prices and processing together; ${p0(100 * a.share)} came from shipping more nickel.`;
  return `the export rise from 2017–2019 to 2023–2025 came from both: ${p0(100 * a.share)} from shipping more nickel, the rest from more value per tonne.`;
}
export const yn4b = (s, short = []) => (is(s, /^Processing beat/) ? "Yes." : is(s, /^Above the ore/) ? `Yes, but less than ${f(MARKS.r_ladder, 1)} times in ${join(short.map(String))}.` : "Not in every year.");
// The caveat that goes wherever the ratio's fall is stated: the outcome stands as computed, on an ore count that is
// not shown to be on one basis. The figure is the export's, from the check's own values.
export const caveat4b = (b) => {
  const o = b?.ore_count, ys = b?.years ?? [];
  if (!o) return "";
  return `Whether it reached ${f(MARKS.r_ladder, 1)} times depends on the energy ministry's count of ore processed at home, which is not on one clear basis: with the minister's own ${f(o.minister_2023_mt, 0)} million tonnes for ${ys[0]}, the ${ys[0]} multiple is ${f(o.R_2023_at_minister, 2)}, and with ore growing as the nickel mined did, the ${ys[ys.length - 1]} multiple is ${f(o.R_2025_at_mined_growth, 2)}.`;
};
export function say4b(b, years, short) {
  const each = join(years.map((y) => `${f(b.R[y], 1)} times in ${y}`));
  const span = `${years[0]}–${years[years.length - 1]}`;
  const head = "after paying for imported coal, coke, sulphur, ore and other inputs, nickel exports were";
  if (is(b.status, /^Processing beat/)) return `${head} worth at least ${f(Math.min(...years.map((y) => b.R[y])), 1)} times what the same ore would have fetched raw, every year ${span}.`;
  if (is(b.status, /^Above the ore/)) return `${head} above what the same ore would have fetched raw in every year ${span}, but less than ${f(MARKS.r_ladder, 1)} times in ${join(short.map(String))}: ${each}.`;
  return `${head} below what the same ore would have fetched raw in ${join(years.filter((y) => b.R[y] < 1).map(String))}: ${each}.`;
}
export const yn4c = (s) => (is(s, /^The battery side has grown/) ? "Yes." : is(s, /^Rising/) ? "Rising, but still small." : is(s, /^A fifth/) ? "It is large, but not rising every year." : "No.");
export function say4c(c, years) {
  const last = years[years.length - 1], sh = p1(100 * c.share[last]);
  if (is(c.status, /^The battery side has grown/)) return `battery materials and cells were ${sh} of nickel-chain exports in ${last}, up every year since ${years[0]}.`;
  if (is(c.status, /^Rising/)) return `battery materials and cells rose every year since ${years[0]}, to ${sh} of nickel-chain exports in ${last}, under the ${MARKS.battery_share}% set beforehand.`;
  return `battery materials and cells were ${sh} of nickel-chain exports in ${last}: ${join(years.map((y) => `${p1(100 * c.share[y])} in ${y}`))}.`;
}
export const yn7b = (s) => (is(s, /^The survey shows/) ? "Yes." : is(s, /^A smaller rise/) ? "Fewer than the parks report." : "No.");
export function say7b(j) {
  if (is(j.status, /^The survey shows/)) return `BPS's labour survey shows manufacturing jobs in the three nickel provinces rising from ${int(j.sum_2014)} (2014) to ${int(j.sum_2025)} (2025).`;
  if (is(j.status, /^A smaller rise/)) return `BPS's labour survey shows a rise of ${int(j.rise)} manufacturing jobs in the three nickel provinces, fewer than the parks' own counts.`;
  return "BPS's labour survey shows no rise in manufacturing jobs in the three nickel provinces.";
}
// The lines that answer "did hilirisasi pay off?": the two checks' own allowed sentences, the check that was not run,
// and what no check counts. No "yes" or "no" is given, because no check's allowed wording says the policy paid off.
// Only the joining words are the page's own.
export function paid(b, j, a7) {
  if (!b?.R || j?.rise == null) return { yn: "" };
  const ys = b.years, short = ys.filter((y) => b.R[y] < MARKS.r_ladder);
  const head = "The records answer part of it, for nickel only.";
  const earn = `${say4b(b, ys, short).replace(/^a/, "A")}${short.length ? ` ${caveat4b(b)}` : ""}`;
  const rest = `${is(a7?.status, /^Not run/) ? "Whether the profits stayed in Indonesia could not be tested, and costs" : "Costs"} paid inside Indonesia, taxes forgone, pollution and health are not counted here.`;
  return { yn: `${head} ${earn} ${say7b(j)} ${rest}` };
}

// ── what next ───────────────────────────────────────────────────────────────────────────────────────────────────
export const yn8a = (s) => (is(s, /^Spread/) ? "Complex new exports have spread beyond metal." : is(s, /^A few/) ? "The records show a few complex new exports beyond metal, and no more." : "The records show no complex new export beyond metal.");
export const say8a = (t) => `${word(t.n)} complex ${t.n === 1 ? "product" : "products"} outside ores and metals became new exports since 2009`;
export function say8b(t) {
  const a = p0(t.overlap_years), b = p0(t.overlap_classifications);
  if (is(t.status, /^Stable/)) return `The list of the 50 products nearest to what Indonesia already exports competitively is stable: ${a} of it is the same in 2020–2022 and 2022–2024, and ${b} is the same when the products are sorted by a second classification.`;
  if (is(t.status, /^Unstable/)) return `The list of nearest products is not stable (${a} the same between years, ${b} between classifications), so it is shown only as a band of examples.`;
  return `The list of nearest products is partly stable: ${a} the same between years, ${b} between classifications.`;
}

// ── "How sure we are" ───────────────────────────────────────────────────────────────────────────────────────────
export const pill = (status) => (is(status, /^Not run/) ? { kind: "notrun", cls: "pending", word: "Not run", icon: "–" }
  : is(status, /^Pending/) ? { kind: "pending", cls: "pending", word: "Waiting", icon: "…" }
  : is(status, /^Measured/) ? { kind: "measured", cls: "unsure", word: "Measured", icon: "≈" }
  : { kind: "scored", cls: "agree", word: "Scored", icon: "✓" });
export const outcome = (status) => (is(status, /^diesel:/)
  ? `Outcome for diesel: “${String(status).match(/^diesel: ([^;]*)/)[1].toLowerCase()}”. For rice: “${String(status).match(/rice: ([^;]*)/)[1].toLowerCase()}”. Corn was not run.`
  : `Outcome: “${String(status).toLowerCase().replace(/baci/g, "BACI").replace(/bps/g, "BPS").replace(/malaysia/g, "Malaysia")}”.`);
const REASON = {
  "TR-3b": "It is scored once, on the palm oil association's 2026 figures, in early 2027.",
  "TR-5a": "Not run: our figures did not reproduce the World Bank's, so no result is given.",
  "TR-5b": "Not run: it needs the United Nations' country-by-country records, and no written permission to republish them was given.",
  "TR-6a": "Not run: a production figure it needs was not found in a saved publication, so the ministry's ratios are quoted as published.",
  "TR-7a": `Not run: it needed ${MARKS.quarters_needed} complete quarters of matching records and had fewer.`,
};
export const reason = (id, status) => REASON[id] ?? (is(status, /^Measured/) ? "Reported as a measurement, with no pass mark." : "");

// the answers side by side, for "The answer"
export function five(o) {
  const out = [];
  if (o.N4a?.share != null) out.push({ k: "Nickel: volume or price", a: yn4a(o.N4a.status), x: `${p0(100 * o.N4a.share)} of the export rise came from shipping more nickel` });
  if (o.N4b?.R) out.push({ k: "Nickel: against the ore", a: yn4b(o.N4b.status, o.SHORT_YEARS), x: `${join(o.RY.map((y) => `${f(o.N4b.R[y], 1)} times in ${y}`))}; the ore count behind ${o.RY[o.RY.length - 1]} is uncertain` });
  if (o.N4c?.share) out.push({ k: "Batteries", a: yn4c(o.N4c.status), x: `${p1(100 * o.N4c.share[o.BY[o.BY.length - 1]])} of nickel-chain exports in ${o.BY[o.BY.length - 1]}` });
  if (o.N7b?.rise != null) out.push({ k: "Jobs", a: yn7b(o.N7b.status), x: `${int(o.N7b.sum_2014)} to ${int(o.N7b.sum_2025)} in the labour survey` });
  if (o.N7a?.status) out.push({ k: "Profits abroad", a: "Not tested.", x: `${o.N7a.n_quarters} quarters of matching records, where the check needed ${MARKS.quarters_needed}` });
  if (o.P3?.D != null) out.push({ k: "Palm oil", a: is(o.P3.status, /^Shifted toward refined/) ? "The mix turned toward refined oil." : yn3a(o.P3.status), x: `refined oil from ${p1(o.P3.windows.IDN.before)} to ${p1(o.P3.windows.IDN.after)} of palm oil exports after the ${MARKS.palm_duty_year} duty change` });
  if (o.F2b?.n_price != null) out.push({ k: "The fuel bill", a: yn2b(o.F2b.status), x: `prices led in ${o.F2b.n_price} of ${o.F2b.n_years} years; over the whole period the amount bought grew` });
  if (o.F2a?.n != null) out.push({ k: "Biodiesel", a: yn2a(o.F2a.status), x: `diesel imports fell enough in ${o.F2a.n} of the ${o.F2a.years.length} years the blend rose` });
  if (o.A1?.status) out.push({ k: "Raw or processed", a: yn1a(o.A1.status, o.A1), x: `processed and finished goods ${p1(o.A1.S_before)} then ${p1(o.A1.S_after)} of exports` });
  if (o.T8a?.n != null) out.push({ k: "Beyond metal", a: `${word(o.T8a.n)[0].toUpperCase()}${word(o.T8a.n).slice(1)} complex new exports.`, x: "outside ores and metals, since 2009" });
  return out;
}
