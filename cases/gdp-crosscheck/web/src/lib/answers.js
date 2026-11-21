// The case's short answers, said the same way on the main page and in the technical article: the title question and
// the four the video opens on, each built from the records, then the closing answer, what the headline is not a guide
// to, and the good news the story ends on. Nothing here goes beyond what a result allows (claims.js): where a result
// is missing, its sentence is left out or says so.
import { f, pc, word, join, cap, span } from "./fmt.js";
import * as CL from "./claims.js";

const GG = ["G-G1", "G-G2", "G-G3", "G-G4", "G-G5", "G-G6", "G-G7", "G-G8"];
// the cross-checks that move with the official figures, or do not, by the record each is checked against
const AGREE_REC = { "G-G3": "electricity delivered", "G-G2": "port cargo", "G-G6": "the household survey" };
const DIFFER_REC = { "G-G4": "nickel-ore tonnes", "G-G7": "trading partners' records" };
// the tested years of the trade check that its own record does not count as completely reported
const lateYears = (c) => (c?.detail?.series ?? []).filter((r) => r.role === "tested" && !(c.detail.complete_test_years ?? []).includes(r.year)).map((r) => String(r.year));

/**
 * R: a check's record by id (data/revamp/checks.json); MS: measures.json; SR: series.json; F: an outside fact by id
 * (data/revamp/context.json), or null when it has not passed its word-for-word check; cover: the share of GDP the
 * industry checks pair with a record (summary.json context.covered_share), and coverBy: the same by check
 * (context.covered_share_by_check); weak: the agreeing checks the record marks as weak tests (summary.json
 * lead.weak_agreements); infoLast: the last year of the checks that carry most information (summary.json info_last).
 *
 * The owner, 20 November 2026, after the source audit: soften "a fair guide to the measured economy as a whole", a
 * judgement the checks do not reach. The answers now say what the tests show and how far they reach. The same day the
 * owner approved the video's wording for the weak tests, pay, the nickel money and deposits; the pages follow it.
 */
export function answers({ R, MS, SR, F, cover, coverBy, weak, infoLast }) {
  const V = (id, k) => F(id)?.values?.[k] ?? null;
  const M1 = R("G-M1"), S0 = R("G-S0"), W1 = R("G-W1"), RG2 = R("G-R2");
  const NC = CL.crossCount(R, GG), nGG = GG.filter((id) => R(id)).length;
  const WEAK = CL.weakAgreeing(R, weak), nWeak = WEAK.length;
  const halfPt = M1.thresholds.disagree_each_pp === 0.5 ? "half a percentage point" : `${f(M1.thresholds.disagree_each_pp, 1)} percentage points`;
  const gated = S0.status !== "pass";
  const PF = CL.payFacts(SR.wages);

  // the pay windows as the spec reports them: the whole span, and the two halves either side of its midpoint
  const WKEYS = Object.keys(W1.windows), WY0 = Math.min(...WKEYS.map((k) => +k.slice(0, 4)));
  const MID = WKEYS.map((k) => +k.slice(0, 4)).find((y) => y !== WY0);
  const late = W1.windows[WKEYS.find((k) => +k.slice(0, 4) === MID)];
  const slipped = late.real_wage_change_pct < 0;

  const I13 = MS["M-13"].by_period;
  const HH = SR.contributions.filter((c) => c.year < 2020 || c.year > 2021).map((c) => c.household + c.npish);

  // what the tests show, said only as far as the records allow: "mostly fits" needs the method check not to disagree and
  // more of the cross-checks to agree than not; the reach of the test follows it
  const fits = M1.outcome !== "disagrees" && NC.agrees > NC.disagrees;
  const partial = cover != null ? `The test is partial: the industry checks cover ${pc(cover)} of GDP, and most of their records come from BPS too. ` : "";
  // the same reach, split by what each industry check found (the closing answer): shares from the record, by check
  const SECTOR = { "G-G1": "manufacturing", "G-G2": "sea transport", "G-G3": "electricity", "G-G4": "mining" };
  const FOUND = { agrees: ["where the check agrees", "where the checks agree"], disagrees: ["where the check disagrees", "where the checks disagree"],
    inconclusive: ["where the check cannot tell", "where the checks cannot tell"] };
  const byOut = {};
  for (const [id, v] of Object.entries(coverBy ?? {}).sort((a, b) => b[1] - a[1])) {
    const o = R(id)?.outcome;
    if (SECTOR[id] && FOUND[o]) (byOut[o] ??= []).push({ name: SECTOR[id], v });
  }
  const split = Object.entries(byOut).map(([o, xs]) => ({ o, xs, v: xs.reduce((s, x) => s + x.v, 0) })).sort((a, b) => b.v - a.v)
    .map(({ o, xs, v }) => `${join(xs.map((x) => x.name))} ${pc(v, v < 0.02 ? 1 : 0)}, ${FOUND[o][xs.length > 1 ? 1 : 0]}`);
  const partialSplit = cover != null && split.length
    ? `The test is partial: the industry checks reach ${pc(cover)} of GDP (${split.join("; ")}), and most of their records come from BPS too.` : partial.trim();

  const weakSaid = nWeak > 0 && NC.agrees > 0 ? `, though ${nWeak >= NC.agrees ? "all" : word(nWeak)} of the ${word(NC.agrees)} are weak tests` : "";
  const real = `What we could test ${fits ? "mostly fits it" : "gives a mixed answer"}: redone the way the UN's rulebook recommends, growth stays within ${halfPt} of the official figure, `
    + `though not equally close in every year, and ${NC.agrees > NC.disagrees ? "more" : NC.agrees < NC.disagrees ? "fewer" : "as many"} checks against other records of the same activity agree with it `
    + `${NC.agrees === NC.disagrees ? "as do not" : "than do not"}, ${word(NC.agrees)} against ${word(NC.disagrees)}${weakSaid}. ${partial}`
    + "The headline is not a guide to your pay, your district or your savings.";
  // what the records show of the steady 5%, without calling it the cause; every period's investment figure, not two
  const IK = ["2001-07", "2013-19", "2022-25"].filter((k) => I13[k]), i0 = I13[IK[0]];
  const more = IK.slice(1).every((k) => I13[k].icor > i0.icor);
  const five = "These records show what the growth figure is made of, not what holds it there. "
    + `Households add about the same to growth every year, ${f(Math.min(...HH), 1)} to ${f(Math.max(...HH), 1)} points outside the pandemic, and each `
    + `point of growth ${more ? `has come with more investment than in ${span(IK[0])}` : "has come with this much investment"}: about ${f(i0.icor, 1)}% of GDP then, `
    + `${join(IK.slice(1).map((k) => `${f(I13[k].icor, 1)}% in ${span(k)}`))}.`;
  const check = "Partly. BPS's own published tables are enough to redo its growth the way the UN's rulebook recommends, and other records of the same activity can be "
    + `set beside it: of ${word(nGG)} such checks, ${CL.countWords(NC, nWeak)}. But BPS publishes most of those records too, and the broadest test, built from records BPS does not `
    + `produce, ${gated ? "is too weak to settle it." : `says: ${CL.isItReal(R)}`}`;
  const pay = CL.pay(R, SR.wages);
  const nickel = `${RG2.status !== "pass" ? "These records do not trace the money. They show that little of the boom reaches what local households spend. " : ""}${CL.nickel(R)}`;

  // the closing answer: the method; the record that moves with it; the records that do not contradict it but are weak
  // tests; those that do not move with it; the broadest test; then how far the informative checks reach in time
  const agreeIds = Object.keys(AGREE_REC).filter((id) => R(id)?.outcome === "agrees");
  const strong = agreeIds.filter((id) => !WEAK.includes(id)).map((id) => AGREE_REC[id]), soft = agreeIds.filter((id) => WEAK.includes(id)).map((id) => AGREE_REC[id]);
  const lateYrs = lateYears(R("G-G7"));
  const differ = Object.keys(DIFFER_REC).filter((id) => R(id)?.outcome === "disagrees")
    .map((id) => (id === "G-G7" && lateYrs.length ? `${DIFFER_REC[id]}, still incomplete for ${join(lateYrs)},` : DIFFER_REC[id]));
  const parts = [strong.length && `${join(strong)} ${strong.length > 1 ? "move" : "moves"} with it`,
    soft.length && `${join(soft)} ${soft.length > 1 ? "do" : "does"} not contradict it, but ${soft.length === 1 ? "that is a weak test" : soft.length === 2 ? "both are weak tests" : "all are weak tests"}`,
    differ.length && `${join(differ)} ${differ.length > 1 ? "do" : "does"} not move with it`,
    gated && "the broadest test cannot settle it"].filter(Boolean);
  const records = parts.length ? ` ${cap(parts.length > 1 ? `${parts.slice(0, -1).join("; ")}; and ${parts[parts.length - 1]}` : parts[0])}.` : "";
  const reach = infoLast != null ? ` The checks that carry most information end in ${infoLast}, so the quarters argued over in 2025 and 2026 are covered only by weak tests.` : "";
  const close = `Redone the way the UN's rulebook recommends, it stays within ${halfPt} of the official figure, though not equally close in every year.${records} `
    + `So what we could test ${fits ? "mostly fits the headline" : "gives a mixed answer on the headline"} for the measured economy as a whole.`
    + `${partialSplit ? ` ${partialSplit}` : ""}${reach}`;
  const lps = V("lps_5bn", "share_of_money_pct"), tier = V("lps_5bn", "tier_above_rp_billion");
  // pay since the year of the jump, as the video says it; the window's own halves if the series has no such year
  const paySaid = PF && PF.share >= 0.5
    ? `Employees' pay after inflation has ${PF.paySince < 0 ? "fallen" : PF.paySince < 3 ? "barely risen" : `risen ${f(PF.paySince, 0)}%`} since ${PF.year}`
    : `Real pay has ${slipped ? "slipped" : "risen"} since ${MID}`;
  const misuse = `The headline is not a guide to your pay, your district or your savings. ${paySaid}`
    + `${RG2.status !== "pass" ? `; in the ${word(RG2.nickel.regencies.length)} nickel regencies taken together, output per person has grown far faster than what households spend` : ""}`
    + `${lps != null ? `; and ${f(lps, 1)}% of the money in banks sits in accounts above Rp${tier} billion${F("lps_scope") ? ", which are not only people's savings" : ""}` : ""}.`;

  // The hopeful fact, the last line of the answer, in three short sentences: BPS's own tables are enough to redo its
  // growth the way the UN's rulebook recommends (the story does it); a new base year is being prepared; and the old
  // one is the reason the IMF gave for its C. It says nothing of what grade comes next.
  const reb = F("imf_rebasing")?.claim ?? "";
  const base = reb.match(/base year, (\d{4})/)?.[1], when = reb.match(/expected in ((?:early|mid|late) \d{4})/)?.[1];
  const old = F("imf_c_rating")?.claim.match(/base year is still (\d{4})/)?.[1];
  const silver = F("imf_c_rating") && F("imf_rebasing")
    ? "BPS's own published tables are enough for anyone to redo its growth the way the UN's rulebook recommends. "
      + `And a new base year${base && when ? `, ${base},` : ""} is being prepared${base && when ? `, with first figures expected in ${when}` : ""}. `
      + `The old base year${old ? `, ${old},` : ""} is the reason the IMF gave for the C it gives${F("imf_scale") ? ", on its scale from A to D," : ""} ${F("imf_scale") ? "to " : ""}the coverage of the national accounts.`
    : "";

  return { real, five, check, pay, nickel, close, misuse, silver, MID, slipped, fits, nWeak, PF };
}

// The registered honest explanations are written for specialists; both pages say the same things in plain words.
const PLAIN = [
  [/^(\d+) categories hide price shifts inside industries/, (_, n) => `Working with only ${word(+n)} broad industries hides price shifts inside them`],
  [/^The SNA permits fixed bases;/, "The UN's rulebook allows a fixed base year;"],
  [/^Sakernas wages/, "Wages in the labour force survey"],
  [/includes capital income and mining rents/, "also counts income that goes to owners, including mining profits"],
  // offered as a possible reason, as the video does: the records measure output and household spending, not where income goes
  [/^The smelters' value added belongs largely to companies based elsewhere\. Their profits, and part of their workers' pay, leave the regency\.$/,
    "Output is counted where things are made, not where the income goes. Where smelters belong to companies based elsewhere, their profits, and part of their workers' pay, leave the regency. These records do not trace the money."],
  [/^The smelters' value added belongs largely/, "Where smelters belong to companies based elsewhere, the income they make goes largely"],
  [/^The spending measure has its own method \(PPP-adjusted, (\d{4}) prices\)\.$/, (_, y) => `Spending here is BPS's adjusted spending per person, the figure used in the Human Development Index: at ${y} prices and adjusted for price differences between places.`],
  [/\(PPP-adjusted, (\d{4}) prices\)/, (_, y) => `(adjusted for price differences between places, at ${y} prices)`],
  [/^Migrant workers' spending is counted where they live\.$/, "Workers who come from elsewhere may be counted, and may spend, where their homes are."],
  [/^GRDP counts where output is made/, "A region's output figure (its GRDP) counts where output is made"],
  [/^The proxies follow private demand imperfectly/, "The records follow spending at home imperfectly"],
  [/A gap can come from the proxies, not from GDP/, "A gap can come from the records, not from GDP"],
  [/without either being wrong/, "even when both are measured correctly"],
];
export const plainer = (t) => PLAIN.reduce((x, [re, to]) => x.replace(re, to), String(t));

// The questions as the video asks them, in its order after the title question.
export const QUESTIONS = {
  real: "Is it real?",
  five: "Why is Indonesia's growth always about 5%?",
  check: "Can anyone check the official figures?",
  pay: "The economy grows every year. Why has pay not grown with it?",
  nickel: "Who gets the money from the nickel boom?",
};
