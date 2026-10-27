// The words around each check's fixed sentence: what it needed (its pass mark as the code reads it), what it
// found, and the context added after the results (summary.json `after`, which decides nothing). Strings only,
// composed from the records; the fixed sentences themselves (checks.json `verdict`, `plain`) are never edited.
// The plain-page versions name no statistic.
import { f, pc, int, rho, spc, ci, word, of, join } from "./fmt.js";

const lc = (s) => String(s ?? "").replace(/^([A-Z])(?=[a-z])/, (m) => m.toLowerCase());

// Check 8's five alternative orders, named from the pillars' own names (article.json `pillars`).
export function altName(key, P) {
  return ({
    pca: "pillar weights from principal components",
    without_A: `${lc(P?.A?.name)} left out`,
    without_B: `${lc(P?.B?.name)} left out`,
    without_C: `${lc(P?.C?.name)} left out`,
    rank_scaling: "ranks in place of the 0–100 scaling",
  })[key] ?? key;
}
function altPlain(key, P) {
  return ({
    pca: "when the scores were weighted by a standard statistical method",
    without_A: `when ${lc(P?.A?.name)} was left out`,
    without_B: `when ${lc(P?.B?.name)} was left out`,
    without_C: `when ${lc(P?.C?.name)} was left out`,
    rank_scaling: "when ranks replaced the 0 to 100 scaling",
  })[key] ?? "";
}

const weakestLevel = (c) => Math.min(...Object.values(c.numbers.levels ?? {}).map((v) => v.rho).filter((v) => v != null));
const weakestAlt = (c) => Math.min(...Object.values(c.numbers.rho ?? {}).filter((v) => v != null));

// What the check needed, as the code reads its pass mark.
export function needed(c, th = {}) {
  switch (c.id) {
    case "G-T1": return `${pc(th.share)} of the sources at ${f(th.excess_ratio, 2)} times their countryside or more`;
    case "G-T2": case "G-T3": return `${rho(th.rho)} or more`;
    case "G-T4": return `${word(th.parks_up)} of the ${word(th.of)} parks higher`;
    case "G-T5": return `a fall of ${pc(th.drop)} or more`;
    case "G-T6": return `${rho(th.rho_levels)} or more in every year, and ${rho(th.rho_growth)} or more for growth`;
    case "G-T7": return `${pc(th.share)} of the known farms found`;
    case "G-T8": return `${rho(th.rho)} or more for every alternative`;
    default: return "";
  }
}

// What it found.
export function found(c) {
  const n = c.numbers ?? {};
  switch (c.id) {
    case "G-T1": return n.n_seen === n.n_with_data ? `all ${n.n_with_data} seen` : `${n.n_seen} of ${n.n_with_data} seen`;
    case "G-T2": return `${rho(n.rho)} across ${n.n_sources} sources`;
    case "G-T3": return `${rho(n.rho)} across ${n.n_matched} places`;
    case "G-T4": return `${of(n.parks_higher, n.of)} parks higher`;
    case "G-T5": return `a change of ${spc(n.change, 1)}`;
    case "G-T6": return `weakest year ${rho(weakestLevel(c))}, growth ${rho(n.growth_rho)}`;
    case "G-T7": return `${of(n.found, n.known)} found`;
    case "G-T8": return `weakest ${rho(weakestAlt(c))}`;
    default: return "";
  }
}

// The year a park's excess NO2 peaked, when that was not the last full year (from sources.json).
export function peaks(SRC, parkIds) {
  const out = [];
  for (const id of parkIds) {
    const s = SRC.find((x) => x.id === id);
    const e = Object.entries(s?.excess_by_year ?? {}).filter(([, v]) => v != null).sort((a, b) => a[0].localeCompare(b[0]));
    if (e.length < 2) continue;
    const [py, pv] = e.reduce((m, x) => (x[1] > m[1] ? x : m));
    const [ly, lv] = e[e.length - 1];
    if (py !== ly) out.push({ name: s.name, year: py, peak: pv, lastYear: ly, last: lv });
  }
  return out;
}

// Context added after the results, for the dashboard and the article: plain sentences, no markup.
export function context(c, S, { P, SRC } = {}) {
  const A = S.after ?? {};
  const n = c.numbers ?? {};
  switch (c.id) {
    case "G-T1": {
      const g = A.g_t1_null;
      if (!g) return [];
      return [`The bar was low: at ${g.points} points on land far from any plant or listed source, the same ratio has a median of ${f(g.null_3x3.median, 2)}, and ${pc(g.null_3x3.share_at_least_mark)} of them clear ${f(g.pass_mark, 2)}. The lowest of the sources was ${f(g.sources_3x3.min, 2)}, or ${f(g.sources_centre.min, 2)} with the centre cell alone.`];
    }
    case "G-T2": {
      const g = A.g_t2;
      if (!g) return [];
      return [`It passed narrowly. Resampling the ${g.bootstrap.n} sources gives a 95% interval of ${ci(g.bootstrap.lo, g.bootstrap.hi)}, and leaving out one source at a time gives ${ci(g.leave_one_out.min, g.leave_one_out.max)}; across the ${g.n_plants_only} power plants without the parks it is ${rho(g.rho_plants_only)}. The countryside around the sources on Java holds more NO2 than elsewhere (medians ${int(g.ring_median_java)} and ${int(g.ring_median_elsewhere)}), which lowers their excess. Check 3 is the stronger evidence that the NO2 measure works.`];
    }
    case "G-T3":
      return ["CREA's figure for each place covers every emitter there, not one plant; the table names them."];
    case "G-T4": {
      const out = ["NO2 over a park comes from its power plants and smelters together."];
      for (const p of peaks(SRC ?? [], (n.parks ?? []).map((x) => x.park_id))) {
        out.push(`At ${p.name} the excess peaked in ${p.year} (${int(p.peak)}) and was ${int(p.last)} in ${p.lastYear}.`);
      }
      return out;
    }
    case "G-T5": {
      const g = A.g_t5_noise;
      if (!g) return [];
      return [`The check could hardly pass. For other months at the same complex, the same comparison moves by ${pc(g.median_abs_change)} in a typical month, and ${pc(g.share_drop_at_least_mark)} of them fall by ${pc(g.pass_mark)} or more; the reported cut was at most ${pc(g.cut_share_of_capacity)} of the complex's capacity.`];
    }
    case "G-T6": {
      const g = A.g_t6;
      if (!g) return [];
      const yrs = (n.years ?? []).map((y) => Math.round(y));
      const jumps = (g.bps_2015_2017_jumps ?? []).map((j) => `${j.name} ×${f(j.ratio_2017_to_2015, 2)}`);
      return [`Levels passed easily: the weakest year gave ${rho(g.levels_weakest)}, against ${rho(g.pass_marks?.rho_levels)} needed. Growth failed: ${rho(g.growth.rho)} (95% interval ${ci(g.growth.lo, g.growth.hi)}), against ${rho(g.pass_marks?.rho_growth)} needed, and ${rho(g.growth_jakarta_banten_merged)} with Jakarta and Banten merged.${jumps.length && yrs.length > 1 ? ` BPS's electricity figures jump between ${yrs[0]} and ${yrs[1]} in some provinces (${join(jumps)}).` : ""}`];
    }
    case "G-T7": {
      const g = A.g_t7_bound;
      if (!g) return [];
      return [`It is a small test: ${g.found} of ${g.known} found is consistent with a true share as low as ${pc(g.lower_95_one_sided)} (one-sided 95%).`];
    }
    case "G-T8": {
      const w = S.meta?.pca_weights ?? {};
      const k = n.weakest;
      return [`It failed because the order moved most with ${altName(k, P)} (${rho(n.rho?.[k])}). The principal-components weights put almost no weight on ${lc(P?.A?.name)} (${pc(w.A)}) and split the rest between ${lc(P?.C?.name)} (${pc(w.C)}) and the reverse of ${lc(P?.B?.name)} (${pc(w.notB)}).`];
    }
    default: return [];
  }
}

// The same, for the plain page: the result against what was needed, and one line of context. No statistic named.
export function plainLine(c, th = {}, S, { P, SRC } = {}) {
  const A = S.after ?? {};
  const n = c.numbers ?? {};
  const order = (v) => `an agreement in order of ${rho(v)}, where 1 means the same order`;
  switch (c.id) {
    case "G-T1": {
      const g = A.g_t1_null;
      return `Result: ${n.n_seen === n.n_with_data ? `all ${n.n_with_data}` : `${n.n_seen} of ${n.n_with_data}`} stood out, where ${pc(th.share)} had to.${g ? ` The bar was low, though: land far from any plant clears it ${pc(g.null_3x3.share_at_least_mark)} of the time.` : ""}`;
    }
    case "G-T2":
      return `Result: ${order(n.rho)} (${rho(th.rho)} needed). It passed narrowly: the link rests mostly on the nickel industrial parks, and among the power plants alone it is weak. Check 3 is the stronger evidence.`;
    case "G-T3":
      return `Result: ${order(n.rho)} (${rho(th.rho)} needed), across ${n.n_matched} places in both lists. CREA estimates whole places, with every emitter there, not single plants.`;
    case "G-T4": {
      const pk = peaks(SRC ?? [], (n.parks ?? []).map((x) => x.park_id)).map((p) => ` At ${p.name} it peaked in ${p.year}.`).join("");
      return `Result: ${of(n.parks_higher, n.of)} parks higher (${word(th.parks_up)} needed). NO2 over a park comes from its power plants and smelters together.${pk}`;
    }
    case "G-T5": {
      const g = A.g_t5_noise;
      return `Result: a change of ${spc(n.change, 0)}, where a fall of ${pc(th.drop)} was needed.${g ? ` The NO2 there moves by about ${pc(g.median_abs_change)} in a typical month anyway, and the reported cut was at most ${pc(g.cut_share_of_capacity)} of the complex's capacity, so it could hardly show.` : ""}`;
    }
    case "G-T6":
      return `Brighter provinces do use more electricity; growth does not match. Result: an agreement in order of at least ${rho(weakestLevel(c))} in every year (${rho(th.rho_levels)} needed), but ${rho(n.growth_rho)} for growth (${rho(th.rho_growth)} needed).`;
    case "G-T7": {
      const g = A.g_t7_bound;
      return `Result: ${of(n.found, n.known)} found (${pc(th.share)} needed).${g ? ` With only ${word(n.known)} farms to check, it is a small test.` : ""}`;
    }
    case "G-T8":
      return `Result: an agreement in order with the equal-weight order as low as ${rho(weakestAlt(c))} (${rho(th.rho)} needed for every way tried). The order changed most ${altPlain(n.weakest, P)}.`;
    default: return "";
  }
}
