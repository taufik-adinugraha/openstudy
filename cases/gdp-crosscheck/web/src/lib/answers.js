// The case's short answers, said the same way on the main page and in the technical article: the title question and
// the four the video opens on, each built from the records, then the closing answer, what the headline is not a guide
// to, and the good news the story ends on. Nothing here goes beyond what a result allows (claims.js): where a result
// is missing, its sentence is left out or says so.
import { f, pc, word, join, cap, span } from "./fmt.js";
import * as CL from "./claims.js";

const GG = ["G-G1", "G-G2", "G-G3", "G-G4", "G-G5", "G-G6", "G-G7", "G-G8"];
// the cross-checks that move with the official figures, or part company, by the record each is checked against
const AGREE_REC = { "G-G3": "electricity delivered", "G-G2": "port cargo", "G-G6": "the household survey" };
const DIFFER_REC = { "G-G4": "nickel-ore tonnes", "G-G7": "trading partners' records" };
// the tested years of the trade check that its own record does not count as completely reported
const lateYears = (c) => (c?.detail?.series ?? []).filter((r) => r.role === "tested" && !(c.detail.complete_test_years ?? []).includes(r.year)).map((r) => String(r.year));

/**
 * R: a check's record by id (data/revamp/checks.json); MS: measures.json; SR: series.json; F: an outside fact by id
 * (data/revamp/context.json), or null when it has not passed its word-for-word check; cover: the share of GDP the
 * industry checks pair with a record (summary.json context.covered_share).
 *
 * The owner, 20 November 2026, after the source audit: soften "a fair guide to the measured economy as a whole", a
 * judgement the checks do not reach. The answers now say what the tests show and how far they reach.
 */
export function answers({ R, MS, SR, F, cover }) {
  const V = (id, k) => F(id)?.values?.[k] ?? null;
  const M1 = R("G-M1"), S0 = R("G-S0"), W1 = R("G-W1"), RG2 = R("G-R2");
  const NC = CL.crossCount(R, GG), nGG = GG.filter((id) => R(id)).length;
  const halfPt = M1.thresholds.disagree_each_pp === 0.5 ? "half a point" : `${f(M1.thresholds.disagree_each_pp, 1)} points`;
  const gated = S0.status !== "pass";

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
  const real = `What we could test ${fits ? "mostly fits it" : "gives a mixed answer"}: redone the world-standard way it stays within ${halfPt} of the official figure, `
    + `though not equally close in every year, and ${word(NC.agrees)} of ${word(nGG)} checks against other records of the same activity agree with it`
    + `${NC.disagrees ? `, ${word(NC.disagrees)} do not` : ""}. ${partial}`
    + "The headline is not a guide to your pay, your district or your savings.";
  const five = `Households add about the same to growth every year, ${f(Math.min(...HH), 1)} to ${f(Math.max(...HH), 1)} points outside the pandemic, and each `
    + `point of growth takes more investment than it did: about ${f(I13["2022-25"].icor, 1)}% of GDP in ${span("2022-25")}, against `
    + `${f(I13["2001-07"].icor, 1)}% in ${span("2001-07")}.`;
  const check = "Partly. BPS's own published tables are enough to redo its growth the world-standard way, and other records of the same activity can be "
    + `set beside it: of ${word(nGG)} such checks, ${CL.countWords(NC)}. But BPS publishes most of those records too, and the broadest test, built from records BPS does not `
    + `produce, ${gated ? "is too weak to settle it." : `says: ${CL.isItReal(R)}`}`;
  const pay = CL.pay(R, SR.wages);
  const nickel = `${RG2.status !== "pass" ? "Little of it shows up in what local households spend. " : ""}${CL.nickel(R)}`;

  // the closing answer: the method, then the records that move with it and those that do not, then the broadest test
  const agree = Object.keys(AGREE_REC).filter((id) => R(id)?.outcome === "agrees").map((id) => AGREE_REC[id]);
  const lateYrs = lateYears(R("G-G7"));
  const differ = Object.keys(DIFFER_REC).filter((id) => R(id)?.outcome === "disagrees")
    .map((id) => (id === "G-G7" && lateYrs.length ? `${DIFFER_REC[id]}, still incomplete for ${join(lateYrs)},` : DIFFER_REC[id]));
  const parts = [agree.length && `${join(agree)} move with it`, differ.length && `${join(differ)} do not`,
    gated && "the broadest test cannot settle it"].filter(Boolean);
  const records = parts.length ? ` ${cap(parts.length > 1 ? `${parts.slice(0, -1).join("; ")}; and ${parts[parts.length - 1]}` : parts[0])}.` : "";
  const close = `Redone the world-standard way, it stays within ${halfPt} of the official figure, though not equally close in every year.${records} `
    + `So what we could test ${fits ? "mostly fits the headline" : "gives a mixed answer on the headline"} for the measured economy as a whole.`
    + `${partial ? ` ${partial.trim()}` : ""}`;
  const lps = V("lps_5bn", "share_of_money_pct"), tier = V("lps_5bn", "tier_above_rp_billion");
  const misuse = `The headline is not a guide to your pay, your district or your savings. Real pay has ${slipped ? "slipped" : "risen"} since ${MID}`
    + `${RG2.status !== "pass" ? "; output in the nickel regencies has far outrun what households there spend" : ""}`
    + `${lps != null ? `; and ${f(lps, 1)}% of the money in banks sits in accounts above Rp${tier} billion` : ""}.`;

  // The hopeful fact, the last line of the answer: BPS's own tables are enough to redo its growth the world-standard
  // way (the story does it), and the new base year, once published, would answer the reason the IMF gave for the C it
  // gives the coverage of the national accounts. It says nothing of what grade comes next.
  const reb = F("imf_rebasing")?.claim ?? "";
  const base = reb.match(/base year, (\d{4})/)?.[1], when = reb.match(/expected in ((?:early|mid|late) \d{4})/)?.[1];
  const silver = F("imf_c_rating") && F("imf_rebasing")
    ? "BPS's own published tables are enough to redo its growth the world-standard way, chain-linked, and the new base year"
      + `${base && when ? `, ${base}, with first figures expected in ${when},` : ""} would answer the reason the IMF gave for the C it gives the coverage of the national accounts.`
    : "";

  return { real, five, check, pay, nickel, close, misuse, silver, MID, slipped };
}

// The registered honest explanations are written for specialists; both pages say the same things in plain words.
const PLAIN = [
  [/^(\d+) categories hide price shifts inside industries/, (_, n) => `Working with only ${word(+n)} broad industries hides price shifts inside them`],
  [/^The SNA permits fixed bases;/, "The UN's rulebook allows a fixed base year;"],
  [/^Sakernas wages/, "Wages in the labour force survey"],
  [/includes capital income and mining rents/, "also counts income that goes to owners, including mining profits"],
  [/^The smelters' value added belongs largely/, "The income the smelters make goes largely"],
  [/\(PPP-adjusted, (\d{4}) prices\)/, (_, y) => `(adjusted for price differences between places, at ${y} prices)`],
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
