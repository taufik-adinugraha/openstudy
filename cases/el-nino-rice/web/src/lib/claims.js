// What the page may say about each result, written from the claim tables: the spec's "Claims the page may make"
// (spec/revamp-2026-10.md, frozen in 788f095) for the new checks, and the case's earlier pages for G-K0 to G-K10.
// A result comes from data/revamp/checks.json; with no result a function returns "" and the page says nothing in its
// place. Where a result could mislead, the page shows the spec's honest explanations first (meta.json).
//
// Always, about national supply: never "shortage", "crisis" or "failure". Always name the El Niño index wherever a value
// appears. Prices: world and domestic side by side, with no split into causes. Wording may be made plainer later; what
// a result allows may not change.
import { f, int, word, cap } from "./fmt-page.js";

const MON = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"];
const ym = (s) => `${MON[Number(String(s).slice(5, 7)) - 1]} ${String(s).slice(0, 4)}`;

// ── outcome pills: always an icon and a word ───────────────────────────────────────────────────────────────────────
export const PILL = {
  pass: { cls: "agree", word: "Passed", icon: "✓" },
  fail: { cls: "differ", word: "Failed", icon: "✕" },
  disclosed: { cls: "unsure", word: "Cannot tell", icon: "?" },
  inconclusive: { cls: "unsure", word: "Cannot tell", icon: "?" },
  pending: { cls: "pending", word: "Waiting for data", icon: "…" },
  not_run: { cls: "unsure", word: "Not run", icon: "–" },
};
export const pill = (status) => PILL[status] ?? PILL.pending;
// the new checks are named by their outcome, not by pass or fail, because "fail" says nothing about rice or farmers
export const OUTCOME_PILL = {
  "No sign": { cls: "differ", word: "No clear sign", icon: "≠" },
  "Rain-fed provinces lost more": { cls: "agree", word: "Lost more", icon: "✓" },
  inconclusive: { cls: "unsure", word: "Cannot tell", icon: "?" },
  Earlier: { cls: "differ", word: "Earlier", icon: "↙" },
  "Later over the decades": { cls: "agree", word: "Later", icon: "↗" },
};
export const outcomePill = (c) => (c ? OUTCOME_PILL[c.outcome] ?? (String(c.outcome).startsWith("no trend") ? { cls: "unsure", word: "No trend detectable", icon: "~" } : pill(c.status)) : PILL.pending);
// The verdict a non-specialist can read beside every result (the owner, 8 October and 6 November 2026: say what is good and
// what is bad, with the reason): Good when the check passed, Failed when it did not, Mixed when it cannot tell, and no
// verdict yet for a check still waiting for its data or never run. The reason is the result sentence beside it.
export const VERDICT = {
  pass: { cls: "good", word: "Good" }, fail: { cls: "bad", word: "Failed" }, disclosed: { cls: "mixed", word: "Mixed" },
  inconclusive: { cls: "mixed", word: "Mixed" },
};
// null for a check still waiting for its data or never run: its pill already says so, and a verdict would double it
export const verdict = (c) => (c && VERDICT[c.status]) || null;

// ── 3. Less rice, or later rice? ───────────────────────────────────────────────────────────────────────────────────
// E-1a: did the peak move? Before 2027's figures exist the page shows the scenarios and the check, with its date.
export function peak2027(c) {
  if (!c) return "";
  if (c.status === "pass") return "In 2027 the harvest peaked in April, as after the late seasons of 2020 and 2024.";
  if (c.status === "fail") return "In 2027 the harvest peaked in March, despite the late rains.";
  return "";
}
// E-1b: later, or less?
export function laterOrLess2027(c) {
  if (!c) return "";
  if (c.status === "pass") return "Later, not much less.";
  if (c.status === "fail") return "Less, not only later.";
  if (c.status === "inconclusive") return "January–April did not fall, so there is nothing to compare.";
  return "";
}

// ── 7. Who loses? E-3 (2024), by its outcome ──────────────────────────────────────────────────────────────────────
export function rainfedProvinces(c, shareYear) {
  if (!c || !c.outcome) return "";
  const yr = shareYear ? ` (rain-fed shares from ${shareYear})` : "";
  const facts = `Across ${word(c.n)} provinces${yr}, the rank correlation between how much of a province's rice land relies on rain and how its `
    + `January–April 2024 harvest changed was ${c.rho > 0 ? "+" : ""}${f(c.rho, 2)}; "lost more" needed ${f(c.rho_mark, 1)} or below.`;
  if (c.outcome === "Rain-fed provinces lost more") return `Provinces that rely more on rain lost more in 2024. ${facts}`;
  if (c.outcome === "No sign") return `No clear sign that provinces relying more on rain lost more in 2024. ${facts}`;
  return `Inconclusive: whether provinces relying more on rain lost more in 2024 cannot be told. ${facts}`;
}

// ── 9. Decades: E-4 by its outcome, always with the interval ──────────────────────────────────────────────────────
export function decades(c, from, to) {
  if (!c || !c.ci) return "";
  const lab = (y) => `${y}/${String(y + 1).slice(2)}`;
  const span = `over the seasons ${lab(from)} to ${lab(to)}`;
  const iv = (a, b, dir) => `${f(Math.abs(a), 2)} to ${f(Math.abs(b), 2)} days a decade ${dir}`;
  if (c.outcome === "Earlier") {
    return `Earlier over the decades: with El Niño and the Indian Ocean Dipole held fixed, Java's rains came about ${f(Math.abs(c.value), 1)} days `
      + `a decade earlier ${span} (95% interval: ${iv(c.ci[1], c.ci[0], "earlier")}).`;
  }
  if (c.outcome === "Later over the decades") {
    return `Later over the decades: with El Niño and the Indian Ocean Dipole held fixed, Java's rains came about ${f(c.value, 1)} days `
      + `a decade later ${span} (95% interval: ${iv(c.ci[0], c.ci[1], "later")}).`;
  }
  return `No trend detectable beyond ±${f(c.half_width, 1)} days a decade: with El Niño and the Indian Ocean Dipole held fixed, the trend ${span} `
    + `was ${f(c.value, 2)} days a decade (95% interval ${f(c.ci[0], 2)} to ${f(c.ci[1], 2)}).`;
}
// the sensitivities the spec reports but which decide nothing, said plainly
export function decadesOthers(c) {
  if (!c) return [];
  const out = [];
  const say = (x) => (x.value < 0 ? `${f(Math.abs(x.value), 2)} days a decade earlier` : `${f(x.value, 2)} days a decade later`);
  const iv = (x) => `${f(x.ci[0], 2)} to ${x.ci[1] > 0 ? "+" : ""}${f(x.ci[1], 2)}`;
  if (c.traditional) out.push(`With NOAA's traditional index in place of the relative one: ${say(c.traditional)} (interval ${iv(c.traditional)}).`);
  if (c.without_dipole) out.push(`Leaving the Dipole out: ${say(c.without_dipole)} (interval ${iv(c.without_dipole)}): no trend detectable.`);
  return out;
}

// ── 4. G-R10, the daily watch's check: not run (the spec's Amendment 1) ─────────────────────────────────────────────
export function watchEnded(c, said) {
  if (!c) return "";
  return `Each day a program read the newest rain from space and logged the first date it gave for the start of the rains in each of Java's ${int(c.units)} regencies and cities, `
    + `to be scored against the final rain data. It stopped after ${said(c.last_run)}, before Java's rains began, with ${word(c.calls)} ${c.calls === 1 ? "date" : "dates"} logged; `
    + `the check needs ${int(c.min_regencies)}, so it cannot be scored.`;
}

// ── the earlier checks, one plain line each, from their records ───────────────────────────────────────────────────
export function earlier(id, c, { pct, said }) {
  if (!c) return "";
  switch (id) {
    case "G-K0": return "Cannot be run as written: we found no public archive of BMKG's observed onsets by season zone for past seasons."
      + (c.normal_within_one_dasarian != null ? ` As a side check, not counted: our rain record, under BMKG's rule, puts the usual start within ten days of BMKG's usual start in ${pct(c.normal_within_one_dasarian)} of ${int(c.zones)} Java and Bali zones.` : "");
    case "G-K1": return `Over ${int(c.seasons)} seasons, the warmer the Pacific in July–September (NOAA PSL's traditional index), the later the rains: a rank correlation of ${f(c.rho, 2)}, where ${f(c.rho_needed, 1)} was needed; it held in ${pct(c.regency_share)} of ${int(c.regencies)} regencies.`;
    case "G-K2": return `In 2023/24 the typical regency's main harvest came about ${c.median_shift_weeks < 1.5 ? "a week" : `${f(c.median_shift_weeks, 1)} weeks`} later than usual, in ${int(c.later_count)} of ${int(c.regencies)} regencies: short of the ${word(c.weeks_needed)} weeks the check required, and no later where the rains were later.`;
    case "G-K3a": return `Within a year, regencies whose rains came later did not lose more harvested area. The test compares regencies with each other, so it cannot see a fall across all of Java at once.`;
    case "G-K3b": return `Whether rain-fed regencies lose more than irrigated ones cannot be told: the data could only have detected a difference of ${f(c.mde_pct, 1)} points or more.`;
    case "G-K4": return `Our harvest forecast did worse than simply taking the average of the last ${word(c.climatology_years)} years (skill ${f(c.skill, 2)}; ${f(c.skill_needed, 1)} was needed). So no forecast is issued, and the page shows scenarios instead.`;
    case "G-K5": return `A model of rice prices from the world price did not hold: it stayed within ±${pct(c.band)} in ${word(c.months_within)} of ${word(c.test_months)} test months. How much of a price change comes from abroad cannot be told.`;
    case "G-K6": return `The rice crop was worth more than usual in ${c.event_year} in ${word(c.rose)} of ${word(c.measured)} provinces, whether mostly irrigated or mostly rain-fed; the check expected rain-fed provinces to lose.`;
    case "G-K7": return "Not yet run: it needs each regency's fertilizer quota before the season, which is available only on request.";
    case "G-K8": return "Set for this season's dry-season crop. Where the pumps went, regency by regency, has not been made public, so it may not be able to run.";
    case "G-K9": return "Set for 2026/27: whether reserves and market sales softened the price rise. It needs this season's prices and harvest.";
    case "G-K10": return `Set on ${said(c.added)}, before any regency's rains began: it scores our onset outlook once every regency's rains are dated${c.score_by ? `, by ${said(c.score_by)} at the latest` : ""}.`;
    default: return "";
  }
}
export const NAME = {
  "G-K0": "Our rain record against BMKG's dates", "G-K1": "El Niño delays Java's rains", "G-K2": "The 2023/24 harvest came later",
  "G-K3a": "Later rains, less harvested area", "G-K3b": "Rain-fed regencies lose more", "G-K4": "The harvest forecast beats the average",
  "G-K5": "World prices explain the price rise", "G-K6": "Rain-fed farmers' crop is worth less", "G-K7": "The effect survives other causes",
  "G-K8": "Pumps soften the dry season", "G-K9": "Reserves soften the price rise", "G-K10": "This season's onset outlook",
  "E-1a": "Does the 2027 harvest peak move to April?", "E-1b": "2027: later, or less?", "E-3_2024": "Did rain-fed provinces lose more in 2024?",
  "E-3_2027": "Do rain-fed provinces lose more in 2027?", "E-4": "Are Java's rains drifting over the decades?", "G-R10": "Rain dates called early hold up",
};
export const scoreWhen = (c) => (c?.expected ? `expected in ${ym(c.expected)}` : "");
export { cap, ym };
