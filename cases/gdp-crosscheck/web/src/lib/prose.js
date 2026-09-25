// Sentences built from the records, shared by the three pages so they say the same thing.
// Every number, outcome word and direction comes from a record: the outcome from `c.outcome`,
// "inside/beyond" from |m| against the registered margin, "could be chance" from p against alpha,
// "above/below" and "faster/slower" from signs. Nothing here states a result by itself.

import { f, sg, pv } from "./charts.js";
import { fitName, join, dir, word, Word } from "./view.js";
import S from "../data/summary.json";
import M from "../data/meta.json";

export const W = S.windows;
export const verdict = (o, who = "the check") => ({ agrees: `${who} agrees`, disagrees: `${who} disagrees`,
  inconclusive: `${who} is inconclusive` }[o]);
export const says = (o) => ({ agrees: "agree", disagrees: "disagree", inconclusive: "be inconclusive" }[o]);
export const outcomeWord = (o) => M.outcome_words[o].label.toLowerCase();

/** "The gap, −0.41 points, is inside the ±1.0-point margin but too steady to be chance (p < 0.001): …" */
export function gapSentence(c, alpha = 0.05, who = "the check") {
  const t = c.test, inside = Math.abs(t.m) <= c.margin_pp, isChance = t.p >= alpha;
  return `The gap, ${sg(t.m, 2)} points, is ${inside ? "inside" : "beyond"} the ±${f(c.margin_pp, 1)}-point margin `
    + `${inside === isChance ? "and" : "but"} ${isChance ? "could be chance" : "is too steady to be chance"} (${pv(t.p)}): `
    + `${verdict(c.outcome, who)}.`;
}

/** Official average, fitted-line average and the gap, for one sector check or clause. */
export function sectorFinding(c, what, alpha = 0.05, who = "the check") {
  const t = c.test;
  return `Official growth in ${what} averaged ${f(t.official_mean, 1)}% a year from ${t.first} to ${t.last}; `
    + `${fitName(c)} gives ${f(t.fitted_mean, 1)}%. ` + gapSentence(c, alpha, who);
}

/** The sensitivities, deciding nothing, as one sentence. */
export function sensSentence(list, registered) {
  if (!list || !list.length) return "";
  const parts = list.map((s) => `${s.what}: ${outcomeWord(s.outcome_if_it_decided)}`);
  const same = list.every((s) => s.outcome_if_it_decided === registered);
  return `What the rule would say under checks that decide nothing — ${parts.join("; ")}.`
    + (same ? " The outcome is the same under all of them." : "");
}

/** "nickel ore tonnes grew 44.8% a year, official metal-ore growth 11.6%, the 2014–2019 fitted line −4.1%" */
export function triple(c, evidence, official) {
  const t = c.test;
  return `${evidence} ${dir(t.indicator_mean, "grew", "fell", "held")} ${f(Math.abs(t.indicator_mean), 1)}% a year on average, `
    + `official ${official} growth averaged ${f(t.official_mean, 1)}%, and ${fitName(c)} gives ${f(t.fitted_mean, 1)}%`;
}

/** The coal part's result under the three ways of computing p (only the first decides). */
export function coalNote(coal) {
  const s = coal.sensitivities, reg = outcomeWord(coal.outcome);
  const depends = s.normal_p.outcome_if_it_decided !== coal.outcome || s.iid_t.outcome_if_it_decided !== coal.outcome;
  return `The coal part ${coal.outcome === "inconclusive" ? "is inconclusive" : reg} with Student's t, fixed before the run `
    + `(${pv(coal.test.p)}). With an ordinary t test its p is ${f(s.iid_t.p, 3)} and it would ${says(s.iid_t.outcome_if_it_decided)}; `
    + `with the normal distribution its ${pv(s.normal_p.p)} and it would ${says(s.normal_p.outcome_if_it_decided)}`
    + (depends ? `, so coal's "${reg}" depends on that choice.` : ".");
}

export const countOf = (n, noun) => `${word(n)} ${noun}${n === 1 ? "" : "s"}`;
export { word, Word, join, dir };
