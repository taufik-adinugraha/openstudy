// What the page may say about each result, written from the claim table of spec/revamp-2026-10.md ("Claims the page
// may make"). A result comes from data/revamp/checks.json under its check's id; with no result a function returns ""
// and the page says nothing in its place. Where a check disagrees, the page shows its honest explanations first
// (meta.json, registered before any check ran). Never on any page, about an official figure: "wrong", "false",
// "inflated", "fake", "manipulated", "cooked" or "rekayasa". Wording may be made plainer later; what a result
// allows may not change.
import { f, int, pts, join, word, cap, qsaid } from "./fmt.js";

const has = (r) => r && ["pass", "fail", "inconclusive"].includes(r.status);
// "half a point" when the margin is 0.5, else the number
const margin = (v) => (v === 0.5 ? "half a point" : pts(v, 1));

// Does the method matter? G-M1 (chain-linked against official growth).
export function methodMatters(R) {
  const c = R("G-M1");
  if (!has(c)) return "";
  const t = c.thresholds;
  if (c.outcome === "agrees") return "Measured the world-standard way, growth comes out about the same.";
  if (c.outcome === "disagrees") {
    const ys = c.years_beyond_0_5_pp?.length ? c.years_beyond_0_5_pp : [c.year_of_max];
    return `Measured the world-standard way, growth differs by up to ${pts(c.max_abs_gap_pp, 2)}, in ${join(ys.map(String))}.`;
  }
  // inconclusive: the claim table's words, then what they rest on
  const dir = c.by_year.find((b) => b.year === c.year_of_max)?.gap < 0 ? "lower" : "higher";
  return `Measured the world-standard way, growth comes out within ${margin(t.disagree_each_pp)} of the official figure, `
    + `but not in every year within the closer margin of ${pts(t.agree_each_pp, 1)}: in ${c.year_of_max} it was `
    + `${pts(c.max_abs_gap_pp, 2)} ${dir}. In every other year the two differ by at most ${pts(c.max_abs_gap_other_years_pp, 2)}.`;
}

// Seasonally adjusted figures: G-M2 is a gate. Passed: the adjusted series is shown. Failed: not shown.
export function seasonal(R, last4) {
  const c = R("G-M2");
  if (!has(c)) return "";
  if (c.status !== "pass") return "BPS publishes no seasonally adjusted series, and ours failed its own quality tests, so it is not shown.";
  const qs = last4.map((q) => `${f(q.qoq_sa_annualised_pct, 1)}%`);
  return `Adjusted for the seasons, so that each quarter can be compared with the one before, growth ran at annual rates of `
    + `${join(qs)} over the last four quarters, from ${qsaid(last4[0].q)} to ${qsaid(last4[last4.length - 1].q)}. `
    + "The adjustment passed every one of its quality tests. BPS publishes no such series, so this one is ours.";
}

// Inventories and the discrepancy: G-M3.
export function inventories(R) {
  const c = R("G-M3");
  if (!has(c)) return "";
  const win = `from ${qsaid(c.window[0])} to ${qsaid(c.window[c.window.length - 1])}`;
  if (c.outcome === "disagrees") return `Recent growth leans on inventories and the statistical discrepancy more than the 2011–2019 record would lead us to expect (${win}).`;
  if (c.outcome === "inconclusive") return `Over the debated year, ${win}, inventories and the statistical discrepancy were higher than usual, but not clearly.`;
  const add = c.value < 0 ? `together they took ${pts(c.value, 2)} off growth` : `together they added ${pts(c.value, 2)} to growth`;
  return `Over the debated year, ${win}, inventories and the statistical discrepancy stayed within their usual range: ${add}. `
    + `In the 2011–2019 record, nine in ten four-quarter averages added ${pts(c.p90, 2)} or less.`;
}

// Is it real? G-S1 against the index of other records, which first had to pass the gate G-S0.
export function isItReal(R) {
  const g = R("G-S0"), s = R("G-S1");
  if (!has(s)) return "";
  if ((g && g.status !== "pass") || s.outcome === "inconclusive") return "The other evidence cannot settle it.";
  if (s.outcome === "agrees") return "The other evidence agrees with official growth of spending at home, 2022–2025.";
  return s.years_outside?.length ? `Official growth and the other evidence part company in ${join(s.years_outside.map(String))}.` : "";
}

// Too steady? G-S2 (excess smoothness against the index), also behind the gate.
export function tooSteady(R) {
  const g = R("G-S0"), s = R("G-S2");
  if (!has(s)) return "";
  if ((g && g.status !== "pass") || s.outcome === "inconclusive") return "Whether official growth has become too steady against the evidence, we cannot tell.";
  if (s.outcome === "disagrees") return "Official growth is steadier against the evidence than it was before 2013.";
  return "Official growth moves with the evidence as it did before 2013.";
}

// Provinces: G-S3 by its outcome; until it runs, as for G-G5.
export function provincesCheck(R) {
  const s = R("G-S3"), g = R("G-G5");
  const c = has(s) ? s : g;
  if (!has(c)) return "";
  if (c.outcome === "agrees") return "Provinces that grew faster in the official figures also grew faster on the other records.";
  if (c.outcome === "disagrees") return "Provinces' official growth does not rank them as the other records do.";
  return "Whether provinces that grew faster officially also grew faster on the other records cannot be decided: provinces "
    + "whose electricity use grew faster tended only weakly to grow faster in the official figures, too weakly to agree and not "
    + "weakly enough to disagree.";
}

// Did pay keep up? G-W1. The owner's sentence (26 October 2026) is used only while G-W1 says "kept up" and the
// records still bear out each of its parts; it is built from the records so that no figure in it is typed.
export function pay(R, wages) {
  const c = R("G-W1");
  if (!has(c)) return "";
  const W = c.windows, keys = Object.keys(W), y00 = Math.min(...keys.map((k) => +k.slice(0, 4))), yEnd = Math.max(...keys.map((k) => +k.slice(5)));
  const all = W[keys.find((k) => +k.slice(0, 4) === y00 && +k.slice(5) === yEnd)];
  const a = W[keys.find((k) => +k.slice(0, 4) === y00 && +k.slice(5) !== yEnd)], b = W[keys.find((k) => +k.slice(0, 4) !== y00)];
  if (c.outcome === "kept up" && all && a && b) {
    const yrs = wages.map((w) => w.year);
    const y0 = yrs[0], y1 = yrs[yrs.length - 1];
    const mid = Object.keys(W).map((k) => +k.slice(0, 4)).find((y) => y !== y0);   // the windows either side of the midpoint
    // the biggest single-year rise in real pay before the midpoint, and its part of that period's gain
    const rises = wages.filter((w) => w.year > y0 && w.year <= mid).map((w) => {
      const prev = wages.find((p) => p.year === w.year - 1);
      return { year: w.year, d: Math.log(w.real_wage_index / prev.real_wage_index) };
    }).sort((p, q) => q.d - p.d);
    const jump = rises[0];
    const ok = a.real_wage_change_pct >= all.real_wage_change_pct && b.real_wage_change_pct < 0
      && b.output_per_worker_change_pct > 0 && jump && jump.d > 0.5 * a.real_wage_log_change;
    if (ok) {
      return `Over ${y0}–${y1} real pay kept pace with output per worker, but all of the gain came before ${mid}, much of it `
        + `in one jump in ${jump.year}. Since ${mid} real pay has slipped while output per worker rose ${f(b.output_per_worker_change_pct, 0)}%.`;
    }
    return `Over ${y0}–${y1} real pay kept up with output per worker.`;
  }
  if (c.outcome === "partly") return `Over ${y00}–${yEnd} real pay partly kept up with output per worker.`;
  if (c.outcome === "fell behind") return `Over ${y00}–${yEnd} real pay fell behind output per worker.`;
  return "Output per worker barely grew, so whether pay kept up cannot be told.";
}

// Are poorer provinces catching up? G-R1, with the run without mining provinces beside it (not decisive).
export function catchUp(R) {
  const c = R("G-R1");
  if (!has(c)) return "";
  if (c.status !== "pass") return "There is no clear catch-up: poorer provinces did not grow reliably faster than richer ones.";
  const wm = c.without_mining;
  const tail = wm && wm.p >= 0.05
    ? ` Leave out the ${word(c.n - wm.n)} provinces where mining was ${c.mining_cut_pct === 25 ? "a quarter" : `${c.mining_cut_pct}%`} or more of output in 2010, and there is no clear catch-up.`
    : "";
  return `Yes, slowly: poorer provinces have grown a little faster than richer ones since 2010.${tail}`;
}

// Did the nickel boom reach households? G-R2. The page shows the honest explanations before this.
export function nickel(R) {
  const c = R("G-R2");
  if (!has(c)) return "";
  const n = c.nickel;
  if (c.status === "pass") return "Household spending grew with output.";
  if (c.outcome === "inconclusive") return "Output per person barely grew, so whether it reached households cannot be told.";
  return `Output per person grew far faster than household spending: from ${c.years[0]} to ${c.years[1]} it rose `
    + `${int(n.grdp_pc_growth_pct)}% in the nickel regencies, while spending per person rose ${f(n.spend_pc_growth_pct, 1)}%.`;
}

// The eight cross-checks: the outcome in words, and one plain sentence of what each found.
export const OUTCOME = {
  agrees: { cls: "agree", word: "Agrees", icon: "✓" },
  disagrees: { cls: "differ", word: "Disagrees", icon: "≠" },
  inconclusive: { cls: "unsure", word: "Cannot tell", icon: "?" },
  passes: { cls: "agree", word: "Passed", icon: "✓" },
  fails: { cls: "differ", word: "Failed", icon: "✕" },
  "not run": { cls: "pending", word: "To come", icon: "…" },
  "kept up": { cls: "agree", word: "Kept up", icon: "✓" },
  partly: { cls: "unsure", word: "Partly", icon: "~" },
  "fell behind": { cls: "differ", word: "Fell behind", icon: "≠" },
  yes: { cls: "agree", word: "Yes, slowly", icon: "✓" },
  "did not": { cls: "differ", word: "Did not reach", icon: "≠" },
};
export const outcomeOf = (r) => (r ? OUTCOME[r.outcome] ?? (r.status === "pass" ? OUTCOME.passes : r.status === "fail" ? OUTCOME.fails : OUTCOME.inconclusive) : OUTCOME["not run"]);

// `full` is the check's full record (data/checks.json), where the page has it: the mining sentence reads the tested
// years' growth of the tonnes and of the official figure from it, so that the gap is never said without them.
export function crossFinding(id, c, full) {
  if (!has(c)) return "";
  const o = c.outcome;
  switch (id) {
    case "G-G1": {
      const side = c.gap_pp < 0 ? "below" : "above";
      return o === "agrees" ? "Manufacturing outside oil and gas moved with the factory production index as it used to."
        : o === "disagrees" ? `Manufacturing outside oil and gas ran ${pts(c.gap_pp, 1)} a year ${side} what the factory production index implied, beyond the margin set in advance.`
        : Math.abs(c.gap_pp) <= c.margin_pp && c.p < 0.05
          ? `Manufacturing outside oil and gas ran ${pts(c.gap_pp, 1)} a year ${side} what the factory production index implied: inside the margin of ${pts(c.margin_pp, 1)} set in advance, but too steady to be chance, so the rule cannot decide.`
          : `Manufacturing outside oil and gas ran ${pts(c.gap_pp, 1)} a year ${side} what the factory production index implied; the rule cannot decide.`;
    }
    case "G-G2": return o === "agrees" ? "Sea transport moved with cargo at the five main ports as it used to." : "Sea transport and port cargo parted company.";
    case "G-G3": return o === "agrees" ? "Electricity and gas moved with electricity delivered to customers as it used to." : "Electricity and gas parted company with electricity delivered.";
    case "G-G4": {
      const cl = c.clauses ?? {};
      const mo = c.gap_pp?.metal_ores ?? 0;
      const coalSaid = `Coal mining ${cl.coal === "agrees" ? "moved with coal tonnes" : "parted company with coal tonnes"}.`;
      const ore = full?.clauses?.metal_ores;
      if (o === "disagrees" && ore?.test && ore?.fit) {
        // the tested years' own growth rates, then what the rule compared: a line fitted on a few earlier years
        const t = ore.test, yrs = t.first === t.last ? t.first : `${t.first}–${t.last}`;
        const unrelated = ore.fit.r2 < (ore.descriptors?.weak_r2_below ?? 0.1);
        return `${coalSaid} Metal-ore mining and nickel-ore tonnes did not move together: in ${yrs} nickel-ore tonnes ${t.indicator_mean >= 0 ? "grew" : "fell"} about ${f(Math.abs(t.indicator_mean), 0)}% a year `
          + `and official metal-ore mining ${t.official_mean >= 0 ? "grew" : "fell"} about ${f(Math.abs(t.official_mean), 0)}%. The rule fixed in advance counts that as disagreeing. `
          + `It compares official growth with a line fitted on ${word(ore.fit.n_train)} earlier years${unrelated ? ", in which the two series were unrelated," : ""} `
          + `and official growth was ${pts(Math.abs(t.m), 0)} a year ${t.m > 0 ? "above" : "below"} that line, against a margin of ${pts(ore.margin_pp, 0)}. The check does not say which series moved unusually.`;
      }
      return o === "disagrees" ? `${coalSaid} Metal-ore mining and nickel-ore tonnes did not move together: official growth was ${pts(Math.abs(mo), 0)} a year ${mo > 0 ? "above" : "below"} the line fitted on earlier years, against a margin of ${pts(c.margin_pp?.metal_ores, 0)}.`
        : o === "agrees" ? "Mining moved with coal and nickel-ore tonnes as it used to." : "Mining against tonnes mined cannot be decided.";
    }
    case "G-G5": return o === "agrees" ? "Provinces whose electricity use grew faster also grew faster officially." : o === "disagrees" ? "Provinces' electricity use and official growth rank them differently." : "Provinces whose electricity use grew faster tended only weakly to grow faster officially: too weakly to agree, not weakly enough to disagree.";
    case "G-G6": return o === "agrees" ? `In ${c.n_in_band === c.n_provinces ? "all " : ""}${c.n_in_band}${c.n_in_band === c.n_provinces ? "" : ` of ${c.n_provinces}`} provinces checked, household spending in the accounts grew against the household survey as it usually did.` : "Household spending in the accounts and in the household survey parted company.";
    case "G-G7": {
      const ys = (c.years_outside ?? []).map(String);
      const below = ys.length && ys.every((y) => c.ratio_by_year[y] < c.band.lo);
      if (o === "disagrees") {
        // the registered reading (all reports received), then the same partners every year, which decides nothing
        const d = c.detail ?? {};
        const rows = ys.map((y) => (d.series ?? []).find((r) => String(r.year) === y));
        const same = (d.sensitivity_list ?? []).find((s) => /to those partners/.test(s.what));
        const panel = rows.every((r) => r?.ratio_panel_matched != null) && same && d.panel_size
          ? ` Counting only the ${d.panel_size} partners that reported in every year, against Indonesia's exports to those partners, the ratio was ${join(rows.map((r) => f(r.ratio_panel_matched, 2)))}`
            + `${same.outcome_if_it_decided === "agrees" ? ", and the same rule would agree" : same.outcome_if_it_decided === "disagrees" ? ", and the same rule would still disagree" : ", and the same rule could not tell"}. The rule fixed in advance uses all reports, so the check disagrees.`
          : "";
        return `On all the reports received so far, what partners record as imports from Indonesia was ${join(ys.map((y) => f(c.ratio_by_year[y], 2)))} times Indonesia's own export records in ${join(ys)}, `
          + `${below ? "below" : "outside"} the range of ${f(c.band.lo, 2)}–${f(c.band.hi, 2)} it kept in ${c.band.years[0]}–${c.band.years[1]}.${panel}`;
      }
      return o === "agrees" ? "Partners' records of imports from Indonesia kept their usual ratio to Indonesia's export records." : "Partners' records against Indonesia's own cannot be decided.";
    }
    case "G-G8": return o === "agrees" ? `Official growth did not become much steadier than factory output and port cargo over time.${full?.weak_text ? ` ${full.weak_text}` : ""}` : o === "disagrees" ? "Official growth became much steadier than its evidence." : "Whether official growth became steadier than its evidence cannot be decided.";
    default: return "";
  }
}

// The standfirst's count of the eight cross-checks, from their outcomes.
export function crossCount(R, ids) {
  const n = { agrees: 0, disagrees: 0, inconclusive: 0 };
  for (const id of ids) { const c = R(id); if (has(c) && c.outcome in n) n[c.outcome] += 1; }
  return n;
}
export const countWords = (n) => `${word(n.agrees)} agree, ${word(n.disagrees)} do not and ${word(n.inconclusive)} cannot tell`;

// The reasons a record and the official figure can part company, as the page lists them: the registered reasons, except
// that the trade check's last one is said from the record. As registered it describes a reading with a fixed set of
// partners; the check itself uses every report received, so the page gives how many partners had reported instead.
export function crossReasons(id, c, registered) {
  const why = [...(registered ?? [])];
  if (id !== "G-G7" || !has(c)) return why;
  const d = c.detail ?? {}, late = (d.series ?? []).filter((r) => r.role === "tested" && !(d.complete_test_years ?? []).includes(r.year));
  const i = why.findIndex((t) => /^Partners report late/.test(t));
  if (i < 0 || !late.length || !d.band) return why;
  why[i] = `Partners report late: ${join(late.map((r, k) => `${r.reporters_all}${k ? "" : " had reported"} for ${r.year}`))}, against at least ${d.reporters_band_min} in every year of ${d.band.years[0]}–${d.band.years[1]}.`;
  return why;
}
export { cap };
