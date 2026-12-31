// What the page may say about each result, written from the claim table of spec/revamp-2026-10.md ("Claims the page may
// make", frozen in 435d46a) for the new checks A-1 to A-4, and from the case's published records for the earlier gates
// (G-E1 to G-E6) and Air across ASEAN's checks. A result comes from data/revamp/checks.json; with no result a function
// returns "" and the page shows the check as waiting for data. Where a result could mislead, the page shows the spec's
// honest explanations first (meta.json).
//
// Always: name the monitor (the US Embassy's Central monitor); name the scale wherever a category word appears; never
// call an app or an agency wrong. Wording may be made plainer later; what a result allows may not change.
import { f, int, word, join } from "./fmt-page.js";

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
// the new checks are named by their outcome, because "failed" says nothing about the air
export const OUTCOME_PILL = {
  Cleaner: { cls: "agree", word: "Cleaner", icon: "↘" },
  Dirtier: { cls: "differ", word: "Dirtier", icon: "↗" },
  "no clear trend": { cls: "unsure", word: "No clear trend", icon: "~" },
  "Still air makes bad days": { cls: "agree", word: "Still air makes bad days", icon: "✓" },
  "Still air matters, less than expected": { cls: "unsure", word: "Less than expected", icon: "≈" },
  "No clear link": { cls: "differ", word: "No clear link", icon: "≠" },
  "The measures lowered NO2": { cls: "agree", word: "Lowered NO2", icon: "↘" },
  "no clear drop beyond the weather": { cls: "differ", word: "No clear drop", icon: "≠" },
  Pass: { cls: "agree", word: "Matched", icon: "✓" },
  "reads high": { cls: "differ", word: "Reads high", icon: "↗" },
  "reads low": { cls: "differ", word: "Reads low", icon: "↘" },
};
export const outcomePill = (c) => (c?.outcome ? OUTCOME_PILL[c.outcome] ?? pill(c.status) : pill(c?.status));

export const NAME = {
  "A-1": "Is Jakarta's air getting cleaner?", "A-2": "Does still air make bad days?",
  "A-3": "Did the August 2023 measures lower pollution?", "A-4": "Does the satellite estimate match the monitor?",
  "G-E1": "The 24-hour forecast beats \"same as now\" by 15% or more", "G-E2": "It beats \"same as now\" at every horizon",
  "G-E3": "It catches unhealthy hours a day ahead", "G-E4": "Three or more stations report at least 80% of the time",
  "G-E5": "Its 80% ranges hold the measured value about 80% of the time", "G-E6": "Weather, not just recent readings, drives it",
};

const iv = (c) => (Array.isArray(c?.interval) && c.interval.length === 2 && c.interval.every((v) => v != null) ? c.interval : null);
// an observed-to-predicted ratio said as a reader would: 1.074 -> "7% above", 0.849 -> "15% below"
export const vsPred = (v) => (Math.abs(v - 1) < 0.005 ? "level with" : `${f(Math.abs(v - 1) * 100, 0)}% ${v > 1 ? "above" : "below"}`);

// ── A-1: is it getting cleaner? (Central's monthly means, 2017-2024) ─────────────────────────────────────────────────
export function a1(c) {
  if (!c) return "";
  if (c.status === "not_run") {
    const n = c.counts?.valid_months, of = c.counts?.months_in_window, few = c.counts?.calendar_months_valid_in_fewer_than_5_years ?? [];
    return `The test needs at least 72 months that count, with each calendar month counting in at least five years.${n != null ? ` The US Embassy's Central monitor has ${int(n)}${of ? ` of ${int(of)}` : ""} months that count in 2017–2024` : ""}${few.length ? `${n != null ? ", and" : " There,"} ${word(few.length)} of the twelve calendar months count in fewer than five years` : ""}${n != null || few.length ? ": the record has too many gaps for the test." : ""}`;
  }
  const I = iv(c);
  if (c.outcome === "Cleaner" && c.value != null)
    return `Over 2017–2024 the US Embassy's Central monitor's PM2.5 fell by about ${f(Math.abs(c.value), 1)} µg/m³ a year${I ? ` (95% interval: ${f(Math.abs(I[1]), 1)} to ${f(Math.abs(I[0]), 1)} µg/m³ a year)` : ""}.`;
  if (c.outcome === "Dirtier" && c.value != null)
    return `Over 2017–2024 the US Embassy's Central monitor's PM2.5 rose by about ${f(c.value, 1)} µg/m³ a year${I ? ` (95% interval: ${f(I[0], 1)} to ${f(I[1], 1)})` : ""}.`;
  if (c.outcome === "no clear trend" && c.half_width != null)
    return `No clear trend over 2017–2024 at the US Embassy's Central monitor; a change smaller than ±${f(c.half_width, 1)} µg/m³ a year cannot be seen in this record.`;
  return "";
}

// ── A-2: does still air make bad days? ─────────────────────────────────────────────────────────────────────────────
export function a2(c) {
  if (!c) return "";
  if (c.status === "not_run") {
    const d = c.counts?.days, b = c.counts?.days_above_55;
    return `The check needs at least 300 dry, rain-free days and 30 of them above 55 µg/m³${d != null ? `; the record has ${int(d)} and ${int(b ?? 0)}` : ""}.`;
  }
  const I = iv(c), R = c.value;
  if (c.outcome === "Still air makes bad days" && R != null)
    return `On dry days with the least room to mix, days above Indonesia's daily standard were ${f(R, 1)} times as common as on days with the most, at the US Embassy's Central monitor${I ? ` (95% interval: ${f(I[0], 1)} to ${f(I[1], 1)})` : ""}.`;
  if (c.outcome === "Still air matters, less than expected")
    return `On dry days with the least room to mix, days above Indonesia's daily standard were more common than on days with the most, but less than twice as common${R != null ? ` (${f(R, 1)} times${I ? `; 95% interval: ${f(I[0], 1)} to ${f(I[1], 1)}` : ""})` : ""}.`;
  if (c.outcome === "No clear link") return "No clear link between mixing depth and bad days at the US Embassy's Central monitor.";
  return "";
}

// A-2's variants, which the spec reports beside the check and which decide nothing
const A2V = [["all_dry_season_days_rain_or_not", "counting every dry-season day, rain or not", "every dry-season day, rain or not"],
  ["depth_at_06_utc_alone", "taking the mixing depth at 13:00 alone", "the mixing depth at 13:00 alone"],
  ["us_24_hour_standard_35", "counting days above the US daily standard instead of Indonesia's", "days above the US daily standard instead"]];
const a2Rows = (c) => A2V.map(([k, plain, short]) => ({ plain, short, x: c?.reported?.[k] })).filter((r) => r.x && r.x.R != null);
// in the story: what the variants show, in words
export function a2Variants(c) {
  const xs = a2Rows(c);
  if (!xs.length) return "";
  const none = xs.every((r) => r.x.outcome_if_it_decided === "No clear link");
  const list = xs.map((r) => r.plain);
  const said = list.length > 1 ? `${list.slice(0, -1).join("; ")}; or ${list[list.length - 1]}` : list[0];
  return none ? `The ${word(xs.length)} variants set down beside the check, which decide nothing, do not show the link: ${said}.`
    : `Set down beside the check, deciding nothing: ${xs.map((r) => `${r.plain}, ${r.x.outcome_if_it_decided ? r.x.outcome_if_it_decided.toLowerCase() : `${f(r.x.R, 1)} times`}`).join("; ")}.`;
}
// in the list of checks: the same variants with their numbers
export function a2Reported(c) {
  const xs = a2Rows(c);
  if (!xs.length) return "";
  return `Beside it, deciding nothing: ${xs.map((r) => `${r.short}, ${f(r.x.R, 2)} times${Array.isArray(r.x.interval) ? ` (95% interval ${f(r.x.interval[0], 2)} to ${f(r.x.interval[1], 2)})` : ""}`).join("; ")}.`;
}

// ── A-3: did the August 2023 measures lower pollution? ─────────────────────────────────────────────────────────────
export function a3(c) {
  if (!c) return "";
  if (c.status === "not_run") return "Too few clear-sky days of satellite NO2 in the window, or too few days to fit the weather model.";
  const I = iv(c);
  if (c.outcome === "The measures lowered NO2" && c.value != null)
    return `From 21 August to 21 October 2023, NO2 over Jakarta was ${f((1 - c.value) * 100, 0)}% below what the weather predicted${I ? ` (95% interval: ${f((1 - I[1]) * 100, 0)}% to ${f((1 - I[0]) * 100, 0)}% below)` : ""}.`;
  if (c.outcome === "no clear drop beyond the weather")
    return `No clear drop in NO2 over Jakarta beyond what the weather explains${c.value != null ? `: from 21 August to 21 October 2023 it was ${vsPred(c.value)} what the weather predicted${I ? `, and the 95% interval runs from ${vsPred(I[0])} to ${vsPred(I[1])}` : ""}` : ""}.`;
  return "";
}
// A-3 in one sentence, for the opening and the close
export function a3Short(c) {
  if (c?.outcome === "The measures lowered NO2" && c.value != null)
    return `From 21 August to 21 October 2023, NO2 over Jakarta was ${f((1 - c.value) * 100, 0)}% below what the weather predicted.`;
  if (c?.outcome === "no clear drop beyond the weather") return "No clear drop in NO2 over Jakarta beyond what the weather explains.";
  return "";
}
// A-3's fine-dust line, reported beside it: run by the same method, or why it could not be
export function a3Pm25(c) {
  const p = c?.reported?.central_pm25_21_aug_21_oct_2023;
  if (!p) return "";
  if (p.status === "not_run" && p.valid_window_days != null)
    return `Fine dust could not be tested the same way: the US Embassy's Central monitor counted only ${word(p.valid_window_days)} days in those weeks, and the test needs at least 15.`;
  if (p.ratio != null)
    return `Fine dust at the US Embassy's Central monitor, reported beside it and deciding nothing: ${vsPred(p.ratio)} what the weather predicted.`;
  return "";
}

// ── A-4: does the satellite estimate match the monitor? ────────────────────────────────────────────────────────────
export function a4(c) {
  if (!c) return "";
  if (c.status === "not_run") {
    const ys = c.counts?.monitor_years_that_count;
    return Array.isArray(ys) ? `Only ${word(ys.length)} of the years 2017–2023 have enough measured days at the US Embassy's Central monitor to count (${join(ys.map(String))}); the check needs five.`
      : "The satellite files could not be obtained without an account by the end of 2026.";
  }
  const n = c.counts?.years_within_20pct, of = c.counts?.years_that_count;
  if (c.outcome === "Pass") return `The satellite estimate matched the US Embassy's Central monitor within 20% in ${word(n)} of ${word(of)} years.`;
  if ((c.outcome === "reads high" || c.outcome === "reads low") && c.value != null)
    return `The satellite estimate read ${f(Math.abs(c.value - 1) * 100, 0)}% ${c.outcome === "reads high" ? "high" : "low"} against the US Embassy's Central monitor (the median of the years that count${of != null ? `, ${word(of)} of them` : ""}).`;
  return "";
}

// A-1's same test on Jakarta South's record (the spec's Amendment 1): reported beside Central's, deciding nothing
export function a1South(c) {
  const s = c?.reported?.jakarta_south_jan_2017_dec_2024;
  if (!s) return "";
  if (s.outcome_if_it_decided && s.slope != null) {
    const I = Array.isArray(s.interval) ? s.interval : null;
    return `The same test on Jakarta South's monthly means, reported beside it and deciding nothing: ${s.outcome_if_it_decided === "no clear trend" ? "no clear trend" : s.outcome_if_it_decided.toLowerCase()}, a slope of ${f(s.slope, 1)} µg/m³ a year${I ? ` (95% interval ${f(I[0], 1)} to ${f(I[1], 1)})` : ""}.`;
  }
  const n = s.counts?.valid_months, of = s.counts?.months_in_window;
  return n != null ? `The same test on Jakarta South's monthly means, reported beside it, cannot run either: ${int(n)}${of ? ` of ${int(of)}` : ""} months count.` : "";
}

// A-1 over the longer window, 2016 to April 2025, reported beside it: shown when the test's own rule rules it out too
export function a1Wider(c) {
  const w = c?.reported?.with_2016_and_jan_apr_2025?.counts;
  const n = w?.valid_months, of = w?.months_in_window, few = w?.calendar_months_valid_in_fewer_than_5_years ?? [];
  if (n == null || (n >= 72 && !few.length)) return "";
  return `Adding 2016 and January to April 2025 does not change that: ${int(n)}${of ? ` of ${int(of)}` : ""} months would count${few.length ? `, and ${word(few.length)} calendar months would still count in fewer than five years` : ""}.`;
}

export const NEW = { "A-1": a1, "A-2": a2, "A-3": a3, "A-4": a4 };
export const WHEN = {
  "A-1": "It needs the embassy's monthly record for 2017–2024.",
  "A-2": "It needs the mixing depth and the rainfall of those days from ERA5.",
  "A-3": "It needs the daily satellite record of NO2 over Jakarta for 2023 and past weather for the same days.",
  "A-4": "It needs Washington University's yearly satellite files and at least five years of the embassy's record that count.",
};

// ── the earlier gates (the 2026 forecast) ──────────────────────────────────────────────────────────────────────────
export function earlier(id, g, pct) {
  if (!g) return "";
  switch (id) {
    case "G-E1": return `A day ahead, its typical error was ${f(g.model_mae, 2)} µg/m³ against ${f(g.persistence_mae, 2)} for "same as now": ${f(g.skill * 100, 1)}% smaller, where ${pct(g.mark)} was needed.`;
    case "G-E2": return `It did better than "same as now" at all ${word(g.horizons)} horizons, from an hour to three days ahead; the smallest gain was ${f(g.weakest_skill * 100, 1)}%, an hour ahead.`;
    case "G-E3": return `A day ahead it caught ${f(g.recall * 100, 1)}% of the hours at or above 55.5 µg/m³; ${pct(g.recall_mark)} was needed.`;
    case "G-E4": return `No open station reported at least 80% of the hours in the last 90 days of the record; ${word(g.mark)} were needed.`;
    case "G-E5": return `Its "80% ranges" held the measured value ${f(g.coverage * 100, 1)}% of the time, a day ahead; ${pct(g.lo)} to ${pct(g.hi)} was needed.`;
    case "G-E6": return "No wind and no mixing-height term was among its eight strongest inputs: the station and its recent readings carried it.";
    default: return "";
  }
}

// ── Air across ASEAN: its checks, named by its own records ─────────────────────────────────────────────────────────
export const aseanPill = (c) => pill(c.status);
// its findings as its records word them, except G-A5, said without "the fifth of days" (the same groups and ratio)
export const aseanFinding = (c) => (c.id === "G-A5" && c.status === "fail" && c.top_over_bottom != null && c.top_over_bottom <= 1
  ? `Being unlike Thailand did not mark out worse days: on the days least like the Thai training data, the typical error was ${f(c.top_over_bottom, 2)} times that on the days most like it.`
  : c.finding);
export { join };
