// What the page may say about each result, written from the claim table of spec/revamp-2026-10.md ("Claims the page
// may make"). A result comes from data/revamp/checks.json under its check's id; with no result a function returns ""
// and the page says nothing in its place. Where a check disagrees, the page shows its honest explanations first
// (meta.json, registered before any check ran). Never on any page, about an official figure: "wrong", "false",
// "inflated", "fake", "manipulated", "cooked" or "rekayasa". Wording may be made plainer later; what a result
// allows may not change.
import { f, int, pts, join, word, cap, qsaid } from "./fmt.js";

const has = (r) => r && ["pass", "fail", "inconclusive"].includes(r.status);
// "half a percentage point" when the margin is 0.5, else the number
const margin = (v) => (v === 0.5 ? "half a percentage point" : pts(v, 1));

// Does the method matter? G-M1 (chain-linked against official growth).
export function methodMatters(R) {
  const c = R("G-M1");
  if (!has(c)) return "";
  const t = c.thresholds;
  if (c.outcome === "agrees") return "Chain-linked, the way the UN's rulebook recommends, growth comes out about the same.";
  if (c.outcome === "disagrees") {
    const ys = c.years_beyond_0_5_pp?.length ? c.years_beyond_0_5_pp : [c.year_of_max];
    return `Chain-linked, the way the UN's rulebook recommends, growth differs by up to ${pts(c.max_abs_gap_pp, 2)}, in ${join(ys.map(String))}.`;
  }
  // inconclusive: the claim table's words, then what they rest on
  const dir = c.by_year.find((b) => b.year === c.year_of_max)?.gap < 0 ? "lower" : "higher";
  // which way the difference goes: the years in which the two differ at the two decimals shown, and the latest year
  const gaps = c.by_year.filter((b) => Math.abs(b.gap) >= 0.005), lower = gaps.filter((b) => b.gap < 0).length, last = c.by_year[c.by_year.length - 1];
  const way = gaps.length && lower !== gaps.length - lower
    ? ` In ${lower > gaps.length - lower ? lower : gaps.length - lower} of the ${gaps.length} years with a difference the chain-linked figure is the ${lower > gaps.length - lower ? "lower" : "higher"} one: `
      + `${f(last.chain, 2)}% against ${f(last.official, 2)}% in ${last.year}.`
    : "";
  return `Chain-linked, the way the UN's rulebook recommends, growth comes out within ${margin(t.disagree_each_pp)} of the official figure, `
    + `but not in every year within the closer margin of ${pts(t.agree_each_pp, 1)}: in ${c.year_of_max} it was `
    + `${pts(c.max_abs_gap_pp, 2)} ${dir}. In every other year the two differ by at most ${pts(c.max_abs_gap_other_years_pp, 2)}.${way}`;
}

// Seasonally adjusted figures: G-M2 is a gate. Passed: the adjusted series is shown. Failed: not shown.
export function seasonal(R, last4) {
  const c = R("G-M2");
  if (!has(c)) return "";
  if (c.status !== "pass") return "BPS publishes no seasonally adjusted series, and ours failed its own quality tests, so it is not shown.";
  const qs = last4.map((q) => `${f(q.qoq_sa_annualised_pct, 1)}%`);
  const end = last4[last4.length - 1];
  // BPS's headline for the same quarter stands beside the adjusted figure, so the two measures are not read as one
  const beside = end.yoy_pct != null
    ? ` It is a different measure from BPS's headline, which compares each quarter with the same quarter a year earlier and was ${f(end.yoy_pct, 2)}% for ${qsaid(end.q)}; `
      + "our figure for the latest quarter is estimated again each time a quarter is added."
    : "";
  return `Adjusted for the seasons, so that each quarter can be compared with the one before, growth ran at annual rates of `
    + `${join(qs)} in the four quarters from ${qsaid(last4[0].q)} to ${qsaid(end.q)}, the latest in these tables.${beside} `
    + "The adjustment passed every one of its quality tests. BPS publishes no such series, so this one is ours.";
}

// Inventories and the discrepancy: G-M3.
export function inventories(R) {
  const c = R("G-M3");
  if (!has(c)) return "";
  const win = `from ${qsaid(c.window[0])} to ${qsaid(c.window[c.window.length - 1])}`;
  const over = `Over the ${word(c.window.length)} quarters ${win}, the latest in these tables,`;
  if (c.outcome === "disagrees") return `Recent growth leans on inventories and the statistical discrepancy more than the 2011–2019 record would lead us to expect (${win}).`;
  if (c.outcome === "inconclusive") return `${over} inventories and the statistical discrepancy were higher than usual, but not clearly.`;
  const add = c.value < 0 ? `together they took ${pts(c.value, 2)} off growth` : `together they added ${pts(c.value, 2)} to growth`;
  // each quarter of the window from the check's own record, so that the average is not read as every quarter's figure
  const qs = c.window.map((q) => (c.quarterly ?? []).find((x) => x.q === q)).filter(Boolean);
  let each = "";
  if (qs.length === c.window.length && qs.length > 1) {
    const big = [...qs].sort((a, b) => Math.abs(b.pp) - Math.abs(a.pp))[0], rest = qs.filter((x) => x !== big);
    const restMean = rest.reduce((s, x) => s + x.pp, 0) / rest.length;
    const did = (v) => (v < 0 ? "took" : "added"), way = (v) => (v < 0 ? "off" : "to");
    const oneSide = rest.every((x) => (x.pp < 0) === (rest[0].pp < 0));
    const decides = (restMean < 0) !== (c.value < 0);   // without its largest quarter the average has the other sign
    each = ` ${decides ? "One quarter decides that average" : "Quarter by quarter"}: they ${did(big.pp)} ${pts(big.pp, 2)} ${way(big.pp)} growth in ${qsaid(big.q)} and `
      + (oneSide ? `${did(rest[0].pp)} ${join(rest.map((x) => f(Math.abs(x.pp), 2)))} points in the other ${word(rest.length)}.`
        : `averaged ${f(restMean, 2)} points in the other ${word(rest.length)}.`);
  }
  return `${over} inventories and the statistical discrepancy stayed within their usual range: averaged, ${add}.${each} `
    + `In the 2011–2019 record, 90% of four-quarter averages added ${pts(c.p90, 2)} or less.`;
}

// Is it real? G-S1 against the index of other records, which first had to pass the gate G-S0.
export function isItReal(R) {
  const g = R("G-S0"), s = R("G-S1");
  if (!has(s)) return "";
  if ((g && g.status !== "pass") || s.outcome === "inconclusive") return "The other evidence cannot settle it.";
  if (s.outcome === "agrees") return "The other evidence agrees with official growth of spending at home, 2022–2025.";
  return s.years_outside?.length ? `Official growth and the other evidence differ in ${join(s.years_outside.map(String))}.` : "";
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

// The single year that carries most of the rise in real pay, and what happened from that year on: the share of the
// whole rise that fell in it, and the change in pay and in output per worker from it to the last year. All from the
// yearly series the check itself uses (series.json wages, the export of data/revamp/who/wages.csv).
export function payFacts(wages) {
  if (!wages?.length) return null;
  const w0 = wages[0], w1 = wages[wages.length - 1];
  let jump = null;
  for (let i = 1; i < wages.length; i++) {
    const d = wages[i].real_wage_index - wages[i - 1].real_wage_index;
    if (!jump || d > jump.d) jump = { d, at: wages[i] };
  }
  const rise = w1.real_wage_index - w0.real_wage_index;
  if (!jump || !(rise > 0) || !(jump.d > 0)) return null;
  return { y0: w0.year, y1: w1.year, year: jump.at.year, share: jump.d / rise,
    paySince: (w1.real_wage_index / jump.at.real_wage_index - 1) * 100,
    outSince: (w1.output_per_worker_index / jump.at.output_per_worker_index - 1) * 100 };
}
// What stands beside the registered outcome wherever its badge is shown: the outcome is the rule's and is not changed.
export function payQualifier(R, wages) {
  const c = R("G-W1"), pf = payFacts(wages);
  if (!has(c) || c.outcome !== "kept up" || !pf || pf.share < 0.5) return "";
  return `kept up by the rule; ${f(pf.share * 100, 0)}% of the rise is one jump in the survey's figure for ${pf.year}`;
}

// Did pay keep up? G-W1. Said as the owner approved it for the video (20 November 2026): the rise over the whole
// window, then how much of it is one year's jump, then pay and output per worker since that year. Used only while
// G-W1 says "kept up" and the records still bear out each part; built from the records so that no figure is typed.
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
    const pf = payFacts(wages);
    if (ok && pf && pf.year === jump.year && pf.share >= 0.5) {
      const how = pf.share >= 0.85 ? "nearly all" : "most";
      return `From ${y0} to ${y1} employees' pay after inflation rose about as much as output per worker, ${f(all.real_wage_change_pct, 0)}% against `
        + `${f(all.output_per_worker_change_pct, 0)}%, but ${how} of that rise is one jump in the survey's figure for ${pf.year}. `
        + `From ${pf.year} to ${y1} pay ${pf.paySince >= 0 ? "rose" : "fell"} ${f(Math.abs(pf.paySince), 1)}% while output per worker rose ${f(pf.outSince, 0)}%.`
        + `${pf.paySince < 3 ? " These records show when pay stopped rising, not why." : ""}`;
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
    ? ` Leave out the ${word(c.n - wm.n)} provinces where mining was ${c.mining_cut_pct}% or more of output in 2010, and there is no clear catch-up.`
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
    + `${int(n.grdp_pc_growth_pct)}% in the ${word(n.regencies.length)} nickel regencies taken together, while spending per person rose ${f(n.spend_pc_growth_pct, 1)}%.`;
}

// The nickel finding is about the regencies where output per person more than doubled; where it grew little, household
// spending kept up. Said only while each regency's own record bears it out.
export function nickelSplit(R) {
  const c = R("G-R2");
  if (!has(c) || c.status === "pass") return "";
  const g = (x) => (Math.exp(x.dlog_grdp_pc) - 1) * 100;
  const big = c.nickel.regencies.filter((x) => g(x) > 100), small = c.nickel.regencies.filter((x) => g(x) <= 100);
  if (!big.length || !small.length || !small.every((x) => x.r >= 0.9) || !big.every((x) => x.r < 0.5)) return "";
  return `The gap is in the ${word(big.length)} regencies where output per person more than doubled. In ${join(small.map((x) => x.name))}, where output per person grew `
    + `${f(Math.min(...small.map(g)), 0)}% to ${f(Math.max(...small.map(g)), 0)}%, household spending per person grew about as much or more.`;
}

// An earlier run of BPS's first releases as long and as narrow as the one the page describes, if the record holds one:
// the latest such run that ended before the described run began.
export function earlierRun(FR, RUN) {
  const width = RUN.hi - RUN.lo + 1e-9;
  let best = null;
  for (let i = 0; i + RUN.n <= RUN.from_i; i++) {
    const w = FR.slice(i, i + RUN.n), v = w.map((q) => q.first);
    const lo = Math.min(...v), hi = Math.max(...v);
    if (hi - lo <= width) best = { from: `${w[0].y} Q${w[0].q}`, to: `${w[w.length - 1].y} Q${w[w.length - 1].q}`, lo, hi, n: RUN.n };
  }
  return best;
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
      if (o === "agrees") return "Manufacturing outside oil and gas moved with the factory production index as it used to.";
      if (o === "disagrees") return `Manufacturing outside oil and gas ran ${pts(c.gap_pp, 1)} a year ${side} what the factory production index implied, beyond the margin set in advance.`;
      const verdict = Math.abs(c.gap_pp) <= c.margin_pp && c.p < 0.05
        ? `That is inside the margin of ${pts(c.margin_pp, 1)} set in advance but too steady to be chance, so the rule cannot decide.` : "The rule cannot decide.";
      // The two growth rates themselves, in the tested years and in the fitted ones (the check's own record), so that
      // a gap from the rule's line is not read as a gap from the index. Where the index explained almost none of the
      // official figure's movement, the line is close to official growth's own earlier average, and the card says so.
      const t = full?.test, fit = (full?.series ?? []).filter((r) => r.role === "fitted" && r.official != null && r.indicator != null);
      if (t?.official_mean != null && t?.indicator_mean != null && fit.length && full?.descriptors?.weak && full?.fit?.train_periods) {
        const mean = (k) => fit.reduce((s, r) => s + r[k], 0) / fit.length;
        const ty = String(t.first).slice(0, 4), [y0, y1] = full.fit.train_periods;
        return `Since ${ty} official manufacturing outside oil and gas grew ${f(t.official_mean, 1)}% a year and the factory production index ${f(t.indicator_mean, 1)}%; `
          + `in ${y0}–${y1} they grew ${f(mean("official"), 1)}% and ${f(mean("indicator"), 1)}%. A weak test: in those earlier years the index explained almost none of the official figure's `
          + `movement, so the line the rule compares against is close to official growth's own earlier average. Official growth since ${ty} ran ${pts(c.gap_pp, 1)} a year ${side} that line. ${verdict}`;
      }
      return `Manufacturing outside oil and gas ran ${pts(c.gap_pp, 1)} a year ${side} the line the rule fitted on the factory production index. ${verdict}`;
    }
    case "G-G2": {
      if (o !== "agrees") return "Sea transport and port cargo did not move together.";
      const ty = String(full?.test?.first ?? "").slice(0, 4);
      return `${ty ? `Since ${ty} sea` : "Sea"} transport's growth has been, on average, within the margin of ${pts(c.margin_pp, 0)} of what cargo at the five main ports led the rule to expect.`
        + `${full?.descriptors?.weak ? " A weak test: in the earlier years port cargo explained almost none of sea transport's movement." : ""}`;
    }
    case "G-G3": {
      if (o !== "agrees") return "Electricity and gas did not move with electricity delivered.";
      const t = full?.test, span = full?.fit?.fitted_span;
      if (!t || !span) return "Electricity and gas moved with electricity delivered to customers as it used to.";
      return `Electricity and gas moved with electricity delivered to customers in ${t.first} to ${t.last}, as it did in ${span[0]}–${span[1]}.`
        + `${t.last_year < 2025 ? ` The record ends in ${t.last}, so this check does not reach the quarters argued over in 2025 and 2026.` : ""}`;
    }
    case "G-G4": {
      const cl = c.clauses ?? {};
      const mo = c.gap_pp?.metal_ores ?? 0;
      const ct = full?.clauses?.coal?.test, coalYrs = ct ? ` in ${ct.first === ct.last ? ct.first : `${ct.first}–${ct.last}`}` : "";
      const coalSaid = `Coal mining ${cl.coal === "agrees" ? "moved with coal tonnes" : "did not move with coal tonnes"}${coalYrs}.`;
      const ore = full?.clauses?.metal_ores;
      if (o === "disagrees" && ore?.test && ore?.fit) {
        // the tested years' own growth rates, then what the rule compared: a line fitted on a few earlier years
        const t = ore.test, yrs = t.first === t.last ? t.first : `${t.first}–${t.last}`;
        const unrelated = ore.fit.r2 < (ore.descriptors?.weak_r2_below ?? 0.1);
        const line = t.fitted_mean == null ? "" : t.fitted_mean < 0 ? `, a fall of about ${f(Math.abs(t.fitted_mean), 0)}% a year` : `, growth of about ${f(t.fitted_mean, 0)}% a year`;
        return `${coalSaid} Metal-ore mining and nickel-ore tonnes did not move together: in ${yrs} nickel-ore tonnes ${t.indicator_mean >= 0 ? "grew" : "fell"} about ${f(Math.abs(t.indicator_mean), 0)}% a year `
          + `and official metal-ore mining, which also counts ores such as copper and gold, ${t.official_mean >= 0 ? "grew" : "fell"} about ${f(Math.abs(t.official_mean), 0)}%. `
          + `The rule fixed in advance compares official growth with what the pattern of ${word(ore.fit.n_train)} earlier years gives${line}. `
          + `Official growth was ${pts(Math.abs(t.m), 0)} a year ${t.m > 0 ? "above" : "below"} that, against a margin of ${pts(ore.margin_pp, 0)}, so the check disagrees. `
          + `${unrelated ? "In those earlier years the two series were unrelated, so this is a weak test, and it" : "The check"} does not say which series moved unusually.`;
      }
      return o === "disagrees" ? `${coalSaid} Metal-ore mining and nickel-ore tonnes did not move together: official growth was ${pts(Math.abs(mo), 0)} a year ${mo > 0 ? "above" : "below"} the line fitted on earlier years, against a margin of ${pts(c.margin_pp?.metal_ores, 0)}.`
        : o === "agrees" ? "Mining moved with coal and nickel-ore tonnes as it used to." : "Mining against tonnes mined cannot be decided.";
    }
    case "G-G5": return o === "agrees" ? "Provinces whose electricity use grew faster also grew faster officially." : o === "disagrees" ? "Provinces' electricity use and official growth rank them differently." : "Provinces whose electricity use grew faster tended only weakly to grow faster officially: too weakly to agree, not weakly enough to disagree.";
    case "G-G6": {
      if (o !== "agrees") return "Household spending in the accounts and in the household survey did not move together.";
      const all = c.n_in_band === c.n_provinces;
      const lead = `In ${all ? "all " : ""}${c.n_in_band}${all ? "" : ` of ${c.n_provinces}`} provinces checked, the gap between household spending in the accounts and in the household survey stayed inside its usual range.`;
      // inside each province's own range, but the same way in most: counted from the check's own province records
      const P = full?.provinces ?? [], up = P.filter((p) => p.test_mean > p.train_mean).length, nat = full?.national, hw = full?.band_half_width;
      if (!full?.descriptors?.weak || !hw) return lead;
      const shift = P.length && up > P.length / 2
        ? `, and in ${up} of the ${P.length} the accounts grew faster against the survey than they used to.`
          + `${nat && full.band_years && full.test_years ? ` Nationally the accounts outgrew the survey by ${pts(nat.train_mean, 1)} a year in ${full.band_years[0]}–${full.band_years[1]} and by ${pts(nat.test_mean, 1)} since ${full.test_years[0]}.` : ""}`
        : ".";
      return `${lead} A weak test: the usual ranges are wide, from ${f(hw.min, 1)} to ${f(hw.max, 1)} points either side of each province's usual gap${shift}`;
    }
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
    case "G-G8": {
      if (o === "disagrees") return "Official growth became much steadier than its evidence.";
      if (o !== "agrees") return "Whether official growth became steadier than its evidence cannot be decided.";
      // what the rule measured: the swings of official growth set against the swings of its record, late period over base
      const m = full?.pairs?.manufacturing, s = full?.pairs?.sea_transport, floor = full?.ratio_floor;
      const yrs = (p) => p.years.join("–");
      const said = m && s && floor
        ? `Next to factory output, the swings in official manufacturing growth in ${yrs(m.periods.late)} were ${f(m.relative_to_base.late * 100, 0)}% of their size in ${yrs(m.periods.base)}`
          + `${m.relative_to_base.late < 1 ? ": steadier, but the rule fixed in advance counts only a fall below" : "; the rule fixed in advance counts only a fall below"} ${f(floor * 100, 0)}%. `
          + `Next to port cargo, the swings in sea transport were ${f(s.relative_to_base.late * 100, 0)}% of their earlier size. So the check agrees.`
        : "Official growth did not become twice as steady next to factory output and port cargo, which is all this test can see.";
      return `${said}${full?.weak_text ? ` ${full.weak_text}` : ""}`;
    }
    default: return "";
  }
}

// The standfirst's count of the eight cross-checks, from their outcomes.
export function crossCount(R, ids) {
  const n = { agrees: 0, disagrees: 0, inconclusive: 0 };
  for (const id of ids) { const c = R(id); if (has(c) && c.outcome in n) n[c.outcome] += 1; }
  return n;
}
// `weak` is how many of the agreeing checks the record marks as weak tests (summary.json lead.weak_agreements), so the
// count is never said without it.
export const countWords = (n, weak = 0) => {
  const w = weak > 0 && n.agrees > 0 ? (weak >= n.agrees ? `, ${n.agrees > 1 ? "all of them" : "it"} in ${n.agrees > 1 ? "weak tests" : "a weak test"}` : `, ${word(weak)} of them in weak tests`) : "";
  return `${word(n.agrees)} agree${w}; ${word(n.disagrees)} do not; and ${word(n.inconclusive)} cannot tell`;
};
// The agreeing checks the record marks as weak tests.
export const weakAgreeing = (R, ids) => (ids ?? []).filter((id) => has(R(id)) && R(id).outcome === "agrees");

// The reasons a record and the official figure can differ, as the page lists them: the registered reasons, except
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
