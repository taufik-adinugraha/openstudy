// What each check allows the transport page to say, from its record's outcome and the spec's "why this mark"
// (cases/transport/spec/plan-2026-10.md). The spec has no claim table, so every sentence here states a check's result
// plainly; a failed check gives no claim beyond what it found, and never a reading of what a pass would have meant.
// Every number arrives from a record (data/revamp/checks.json and the measurement files); nothing here is typed.
import { f, int, pct } from "./fmt-page.js";

const MINUS = "−";
const r2 = (v) => f(v, 2);
const ci = (c) => (Array.isArray(c) && c.length === 2 ? `${f(c[0], 2)} to ${f(c[1], 2)}` : "");
// "0.74 of" a level, said as a fall: 0.742 -> "about 26% lower"
export const lower = (ratio, d = 0) => `${f((1 - ratio) * 100, d)}% lower`;

export const NAME = {
  "T-1": "The commuter table, copied", "T-2": "The rider counts, imported", "T-3": "The agency's 92.4% for TransJakarta",
  "T-4": "Rail or busway within 500 m", "T-5": "The time model against the survey", "T-6": "The cost model against the survey",
  "T-7": "The agency's speeds, evening against morning", "T-8": "Hours lost", "T-9": "What the jams cost a commuter",
  "T-10": "Lebaran NO2", "T-11": "Sunday NO2", "T-12": "Fine dust on the same kind of days", "T-13": "The 2020 restrictions, replicated",
};

// Each pass mark in a reader's words, for the story page (the article prints the plan's own line). The marks are the
// plan's, fixed before the checks ran (spec/plan-2026-10.md, "Checks"); only the wording is plainer.
export const MARK = {
  "T-1": "To pass: every row adds up to its printed total, and a second copy agrees within 0.1 point in every cell it covers.",
  "T-2": "To pass: the KRL's 2025 count within 0.5% of KAI Commuter's total, the MRT's within 3% of MRT Jakarta's, and TransJakarta's first quarter of 2026 equal to the transport agency's.",
  "T-3": "To pass: within 5 points of the 92.4% the transport agency gives.",
  "T-4": "To pass: between 20% and 30%.",
  "T-5": "To pass: each of the five time bands within 7 points of BPS's survey.",
  "T-6": "To pass: the share at Rp 25,000 or more a day within 5 points of BPS's 28.6%, and the share under Rp 10,000 within 5 points of its 22.9%.",
  "T-7": "To pass: the evening slower than the morning on at least 75% of the road-and-month pairs.",
  "T-9": "To pass: between Rp 2 million and Rp 10 million a year, in 2026 prices.",
  "T-10": "To pass: over the six years together, NO2 over Jakarta at most 0.80 of the level the weather predicted, with the top of its 95% interval below 0.95; below 0.90 in at least 4 of the 6 years; and at least 0.90 over the Suralaya–Cilegon plants.",
  "T-11": "To pass: at most 0.92 of the midweek level, with the top of its 95% interval below 0.97.",
  "T-12": "To pass: fine dust's fall less than half of NO2's. Not run where fewer than 10 of the days have a fine-dust reading.",
  "T-13": "To pass: NO2 from 10 April to 4 June 2020 at most 0.75 of the weather-predicted level of the same days of 2019, and fine dust at the US Embassy at least 0.90.",
};

// The plan's "why this mark" for two checks, said without the plan's own codes (the article's table)
export const WHY = {
  "T-2": "A check on our import of the counts, not a finding.",
  "T-8": "Hours lost would restate TomTom's own figure, because the model's road speeds come from TomTom.",
};

export const pill = (status) => (status === "pass" ? { cls: "agree", word: "Passed", icon: "✓" }
  : status === "fail" ? { cls: "differ", word: "Failed", icon: "✕" }
  : status === "retired" ? { cls: "pending", word: "Retired", icon: "–" }
  : { cls: "pending", word: "Waiting", icon: "…" });

// a 95% interval of a ratio said as a change: [0.846, 1.109] -> "from 15% lower to 11% higher"
const side = (r) => (r < 1 ? `${f((1 - r) * 100, 0)}% lower` : `${f((r - 1) * 100, 0)}% higher`);
export const range = (c) => (Array.isArray(c) && c.length === 2 ? `from ${side(c[0])} to ${side(c[1])}` : "");

// One sentence per check. A = the export's checks.json; X = the other exports, for the parts a check reports beside its
// value (X.facts: the verified outside facts by id, for a figure someone else published).
export function sentence(id, A, X = {}) {
  const c = A[id];
  if (!c) return "";
  const v = c.value;
  const FV = (fid, k) => X.facts?.[fid]?.values?.[k] ?? null;
  switch (id) {
    case "T-1":
      return `BPS's 2023 table of who commutes from where to where was copied without error: every row adds up to its printed total, and a second copy, by the coordinating ministry for maritime affairs with UNOPS, agrees within ${f(c.parts?.second_transcription_largest_difference_points, 3)} points in every cell.`;
    case "T-2":
      return `The rider counts on this page match what the operators published: KRL in 2025 within ${pct(v.krl_2025 * 100, 2)}, the MRT within ${pct(v.mrt_2025 * 100, 1)}, and TransJakarta's first quarter of 2026 exactly. A check on the import, not a finding.`;
    case "T-3": {
      const pub = FV("transjakarta_coverage_92_4", "share_within_500m_pct");
      return `${pct(v, 1)} of Jakarta's residents live within 500 m, in a straight line, of a TransJakarta stop. ${pub != null ? `Jakarta's transport agency gives ${pct(pub, 1)}; ours` : "That"} is within the 5 points the check allowed, so the agency's figure holds on TransJakarta's own list of stops.`;
    }
    case "T-4": {
      const a = X.access?.t4?.by_area_worldpop ?? {};
      const b = FV("bptj_coverage_25_18", "share_within_500m_pct");
      return `${pct(v, 1)} of Greater Jakarta's residents live within 500 m, in a straight line, of a rail station or a busway stop (Jakarta ${pct(a.jakarta, 1)}, Bodetabek ${pct(a.bodetabek, 1)}). We expected 20% to 30%${b != null ? `, around the ${pct(b, 2)} of residents that BPTJ said in May 2024 mass transit could serve within 500 m of its interchange points; which points it counted is not published` : ""}. Ours came out well below, so it is our expectation that missed, not a finding about BPTJ's figure.`;
    }
    case "T-5": {
      const b = X.timecost?.t5?.bps_2023_table20_pct ?? {};
      const d = X.timecost?.t5?.difference_points ?? {};
      const few = d["<30"] < 0 ? "too few" : "too many", many = d["30-59"] > 0 ? "too many" : "too few";
      return `The time model's one-way commute times did not match BPS's survey within 7 points in every band: it has ${few} trips under 30 minutes (${pct(v["<30"], 1)} against BPS's ${pct(b["<30"], 1)}) and ${many} of 30 to 59 minutes (${pct(v["30-59"], 1)} against ${pct(b["30-59"], 1)}). Its comparison of bus or train with the motorbike is shown with that failure beside it.`;
    }
    case "T-6": {
      const b = X.timecost?.t6?.bps_2023_table35_pct ?? {};
      return `The cost model's daily costs did not match BPS's survey: ${Math.abs(v.share_ge_25000_pct - b.share_ge_25000_pct) <= 5 ? "Rp 25,000 or more came within the 5 points" : `it has too ${v.share_ge_25000_pct > b.share_ge_25000_pct ? "many" : "few"} dear commutes, at Rp 25,000 or more a day`} (${pct(v.share_ge_25000_pct, 1)} against ${pct(b.share_ge_25000_pct, 1)}), ${Math.abs(v.share_ge_25000_pct - b.share_ge_25000_pct) <= 5 ? "but" : "and"} too few cheap ones: under Rp 10,000 a day, ${pct(v.share_lt_10000_pct, 2)} against BPS's ${pct(b.share_lt_10000_pct, 1)}. Its comparison of costs is shown with that failure beside it.`;
    }
    case "T-7": {
      const t7 = X.jams?.t7 ?? {};
      const mon = X.jams?.dishub_2019?.monthly_mean_kmh ?? [];
      const slower = mon.filter(([, a, b]) => a != null && b != null && b < a).length;
      return `In the transport agency's 2019 speeds on 41 main roads, the evening peak was slower than the morning on ${pct(v * 100, 1)} of the road-and-month pairs; we had expected at least 75%.${mon.length ? ` Averaged over the roads, the evening was the slower in ${slower} of the ${mon.length} months` : ""} (${f(t7.mean_morning_kmh, 1)} km/h in the morning over the year, ${f(t7.mean_evening_kmh, 1)} in the evening). The check was on our reading of the series, not on the agency's data.`;
    }
    case "T-8":
      return "Retired before any result: hours lost would only restate TomTom's own figure, because the road speeds come from TomTom.";
    case "T-9":
      return `The jams cost a commuter who rides or drives to another city or regency Rp ${f(v / 1e6, 1)} million a year in time and fuel, inside the range of Rp 2 million to Rp 10 million set beforehand from TomTom's hours lost and Jakarta's minimum wage. The range is wide, so the pass shows the figure is plausible, not that it is exact; and the delays behind it come from the same time model whose door-to-door times failed their check against the commuter survey.`;
    case "T-10": {
      const t = X.air?.t10 ?? {};
      return `Over Lebaran, from the day before Idul Fitri to three days after, NO2 over Jakarta was ${r2(v)} of the level the weather predicted (${lower(v)}; 95% interval ${ci(c.ci)}), and below 0.90 in ${t.criteria?.years_below_0_90 ?? t.criteria?.["years_below_0.90"]} of the 6 years. But over the Suralaya–Cilegon power plants and industry, the area watched for comparison, it fell too, to ${r2(t.control_pooled?.ratio)}, where the check required 0.90 or more. So the drop cannot be blamed on traffic alone.`;
    }
    case "T-11": {
      const t = X.air?.t11 ?? {};
      return `On Sundays NO2 over Jakarta was ${r2(v)} of the Tuesday-to-Thursday level with the same weather (95% interval ${ci(c.ci)}), ${lower(v)}, on ${int(t.n_sundays)} Sundays from 2019 to 2026.${t.control ? ` Over the Suralaya–Cilegon plants it was ${lower(t.control.ratio)} on ${int(t.control.n_sundays)} Sundays; this check set no mark for that area.` : ""} A 2020 study of satellite data for 2005 to 2017 did not list Jakarta among the cities with a significant weekly dip, so this test could have failed.`;
    }
    case "T-12": {
      const s = X.air?.t12?.sunday ?? {};
      return `On the ${int(s.pm25?.n_sundays)} Sundays that have both a satellite reading and a fine-dust reading, fine dust (PM2.5) at the US Embassy's monitors was ${lower(s.pm25?.ratio)} than the weather predicted, a change too small to tell from none (95% interval ${range(s.pm25?.ci)}), against ${lower(s.no2?.ratio)} for NO2 on those same Sundays. The check asked that fine dust's fall be less than half of NO2's, and on the estimates it is. Too few Lebaran days had PM2.5 measured to test them.`;
    }
    case "T-13": {
      const t = X.air?.t13 ?? {};
      const p1 = FV("air_psbb_benchrif", "omi_no2_change_pct"), p2 = FV("air_psbb_crea_tropomi", "tropomi_no2_change_pct");
      return `During the 2020 pandemic restrictions (PSBB), from 10 April to 4 June 2020, NO2 over Jakarta was ${r2(t.no2?.ratio)} of the weather-predicted level of the same weeks in 2019, a fall as large as ${p1 != null && p2 != null ? `the ${f(-p1, 0)}% and about ${f(-p2, 0)}% two published satellite studies found` : "published"}. But PM2.5 at the US Embassy came out at ${r2(t.pm25?.ratio)}, below the 0.90 the check required. Its 95% interval (${ci(t.pm25?.ci)}) is too wide to say whether fine dust fell or stayed flat, so the replication fails on PM2.5 without contradicting the published results.`;
    }
    default:
      return "";
  }
}

// W-4 and W-5 never appear without their checks' failures beside them
export const besideT5 = (t5) => (t5?.status === "fail" ? "The time model behind this failed its check against the commuter survey." : "");
export const besideT6 = (t6) => (t6?.status === "fail" ? "The cost model behind this failed its check against the commuter survey." : "");
export { MINUS };
