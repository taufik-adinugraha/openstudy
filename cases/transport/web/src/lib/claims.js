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
  "T-1": "The commuter table, copied", "T-2": "The rider counts, imported", "T-3": "TransJakarta's 92% claim",
  "T-4": "Rail or busway within 500 m", "T-5": "The time model against the survey", "T-6": "The cost model against the survey",
  "T-7": "Dishub's speeds, evening against morning", "T-8": "Hours lost", "T-9": "What the jams cost a commuter",
  "T-10": "Lebaran NO2", "T-11": "Sunday NO2", "T-12": "PM2.5 on the same days", "T-13": "The 2020 restrictions, replicated",
};

export const pill = (status) => (status === "pass" ? { cls: "agree", word: "Passed", icon: "✓" }
  : status === "fail" ? { cls: "differ", word: "Failed", icon: "✕" }
  : status === "retired" ? { cls: "pending", word: "Retired", icon: "–" }
  : { cls: "pending", word: "Waiting", icon: "…" });

// One sentence per check. A = the export's checks.json; X = the other exports, for the parts a check reports beside its value.
export function sentence(id, A, X = {}) {
  const c = A[id];
  if (!c) return "";
  const v = c.value;
  switch (id) {
    case "T-1":
      return `BPS's 2023 table of who commutes from where to where was copied without error: every row adds up to its printed total, and a second copy, by the coordinating ministry for maritime affairs with UNOPS, agrees within ${f(c.parts?.second_transcription_largest_difference_points, 3)} points in every cell.`;
    case "T-2":
      return `The rider counts on this page match what the operators published: KRL in 2025 within ${pct(v.krl_2025 * 100, 2)}, the MRT within ${pct(v.mrt_2025 * 100, 1)}, and TransJakarta's first quarter of 2026 exactly. A check on the import, not a finding.`;
    case "T-3":
      return `${pct(v, 1)} of Jakarta's residents live within 500 m, in a straight line, of a TransJakarta stop. That is within the 5 points the check allowed of the operator's own figure, so the operator's claim stands on its own stop list.`;
    case "T-4": {
      const a = X.access?.t4?.by_area_worldpop ?? {};
      return `${pct(v, 1)} of Greater Jakarta's residents live within 500 m, in a straight line, of a rail station or a busway stop (Jakarta ${pct(a.jakarta, 1)}, Bodetabek ${pct(a.bodetabek, 1)}). The check expected 20% to 30%, around BPTJ's figure, whose definition is not published; ours came out well below.`;
    }
    case "T-5": {
      const b = X.timecost?.t5?.bps_2023_table20_pct ?? {};
      return `The time model's one-way commute times did not match BPS's survey within 7 points in every band: under 30 minutes it has ${pct(v["<30"], 1)} of trips against BPS's ${pct(b["<30"], 1)}, and 30 to 59 minutes ${pct(v["30-59"], 1)} against ${pct(b["30-59"], 1)}. Its comparison of bus or train with the motorbike is shown with that failure beside it.`;
    }
    case "T-6": {
      const b = X.timecost?.t6?.bps_2023_table35_pct ?? {};
      return `The cost model's daily costs did not match BPS's survey: Rp 25,000 or more came within the 5 points (${pct(v.share_ge_25000_pct, 1)} against ${pct(b.share_ge_25000_pct, 1)}), but under Rp 10,000 it has ${pct(v.share_lt_10000_pct, 1)} against BPS's ${pct(b.share_lt_10000_pct, 1)}. Its comparison of costs is shown with that failure beside it.`;
    }
    case "T-7": {
      const t7 = X.jams?.t7 ?? {};
      return `In Dishub's 2019 speeds on 41 corridors, the evening peak was slower than the morning in ${pct(v * 100, 1)} of corridor-months, short of the 75% this sanity check expected (average ${f(t7.mean_morning_kmh, 1)} km/h in the morning, ${f(t7.mean_evening_kmh, 1)} in the evening).`;
    }
    case "T-8":
      return "Retired before any result: hours lost would only restate TomTom's own figure, because the road speeds come from TomTom.";
    case "T-9":
      return `The jams cost a commuter who rides or drives across a city line Rp ${f(v / 1e6, 1)} million a year in time and fuel, inside the range of Rp 2 million to Rp 10 million set beforehand from TomTom's hours lost and Jakarta's minimum wage.`;
    case "T-10": {
      const t = X.air?.t10 ?? {};
      return `Over Lebaran, NO2 over Jakarta was ${r2(v)} of the level the weather predicted (95% interval ${ci(c.ci)}), and below 0.90 in ${t.criteria?.years_below_0_90 ?? t.criteria?.["years_below_0.90"]} of the 6 years. But over the Suralaya–Cilegon power plants, the control, it fell too, to ${r2(t.control_pooled?.ratio)}, where the check required 0.90 or more. So the drop cannot be put on traffic.`;
    }
    case "T-11": {
      const t = X.air?.t11 ?? {};
      return `On Sundays NO2 over Jakarta was ${r2(v)} of the Tuesday-to-Thursday level with the same weather (95% interval ${ci(c.ci)}), ${lower(v)}, on ${int(t.n_sundays)} Sundays from 2019 to 2026. Older satellite data had found no clear Sunday dip in Jakarta, so this test could have failed.`;
    }
    case "T-12": {
      const s = X.air?.t12?.sunday ?? {};
      return `On the same Sundays, fine dust (PM2.5) at the US Embassy's monitors was ${lower(s.pm25?.ratio)} than the weather predicted, against ${f((1 - s.no2?.ratio) * 100, 0)}% for NO2: its fall less than half of NO2's, as the check required. Too few Lebaran days had PM2.5 measured to test them.`;
    }
    case "T-13": {
      const t = X.air?.t13 ?? {};
      return `During the 2020 restrictions NO2 over Jakarta was ${r2(t.no2?.ratio)} of the weather-predicted level of the same weeks in 2019, a fall as large as published. But PM2.5 at the US Embassy came out at ${r2(t.pm25?.ratio)} (95% interval ${ci(t.pm25?.ci)}), not flat or higher as published, so the replication fails on PM2.5.`;
    }
    default:
      return "";
  }
}

// W-4 and W-5 never appear without their checks' failures beside them
export const besideT5 = (t5) => (t5?.status === "fail" ? "The time model behind this failed its check against the commuter survey." : "");
export const besideT6 = (t6) => (t6?.status === "fail" ? "The cost model behind this failed its check against the commuter survey." : "");
export { MINUS };
