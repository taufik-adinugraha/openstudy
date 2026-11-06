// What the page may say about each result, written on 22 October 2026 from the claim table in spec/revamp-2026-10.md,
// before any check had run. A result comes from results.json as { status: "pass" | "fail" | "inconclusive", value, lo, hi,
// ... } under its check's id. With no result, a function returns "" (or an empty list) and the page says nothing in its
// place. Wording may be made plainer later; what a result allows may not change.
//
// Each question also has a list form (…Parts: [{ id, text }]), so the page can show the direct answer first. Added on
// 28 October 2026, after the results: openingAnswer (the opening restates sentences below, nothing more) and, for
// question 3, a sentence for when neither link of the chain failed (AN-4a and AN-4b both passed).
//
// On 29 October 2026 the owner approved plainer wordings of eight result sentences (docs/fire-haze/decisions-pending.md,
// A1 to A8). Each is said only while its record still carries the outcome it was written for; otherwise the sentence of
// 22 October stands. Their figures are the records', and a pass mark they name is the check's `mark`, which
// pipeline/revamp_results.py reads from the record's own pass mark: none is typed here.
//
// On 5 November 2026 the main page was rewritten on the same rules as the electric-car page, and it now says eight of these
// results in plainer steps. Those are the functions at the end of this file, under "The plain forms". They change nothing
// above, so the technical article keeps its sentences; each returns nothing unless its record carries the outcome it was
// written for, and the page then says the sentence above instead.
import { pc, int, f, word, join } from "./fmt.js";

// only an outcome the spec defines is said; a check that could not run says nothing (pipeline/revamp_results.py leaves it out)
const has = (r) => r && ["pass", "fail", "inconclusive"].includes(r.status);
const per100 = (v) => int(v * 100);
// two amounts compared, said as a percentage (the owner, 2026-11-06)
const asMany = (n, of) => (n <= of ? `about ${per100(n / of)} percent as many` : `about ${per100(n / of - 1)} percent more`);
// from the years as shown (whole years), so the sum can be redone from the page
const longerBy = (u) => { const p = Math.round((Math.round(u.fri_years) / Math.round(u.published_fri_years) - 1) * 100); return p === 0 ? "about the same" : p > 0 ? `about ${p} percent longer` : `about ${-p} percent shorter`; };
const joined = (parts) => parts.map((p) => p.text).join(" ");
const num = (v) => typeof v === "number" && isFinite(v);
const NTH = ["", "first", "second", "third", "fourth", "fifth", "sixth", "seventh", "eighth", "ninth", "tenth", "eleventh", "twelfth",
  "thirteenth", "fourteenth", "fifteenth"];
const WORST = ["", "worst", "second-worst", "third-worst", "fourth-worst", "fifth-worst"];
// a distance from a pass mark, said: 1 -> "a kilometre", 2 -> "2 km"
const kmSaid = (d) => (d === 1 ? "a kilometre" : `${f(d, Number.isInteger(d) ? 0 : 1)} km`);
// days from a pass mark, said: 7 -> "a week", 14 -> "two weeks", 10 -> "ten days"
const daysSaid = (n) => (n === 7 ? "a week" : n % 7 === 0 ? `${word(n / 7)} weeks` : `${word(n)} days`);
// two readings of one measure (two sets of start points), said once when they round alike: "84 to 87%", "1.2"
const spanPc = (xs) => { const [lo, hi] = [Math.min(...xs), Math.max(...xs)].map((v) => Math.round(v * 100)); return lo === hi ? `${lo}%` : `${lo} to ${hi}%`; };
const spanF = (xs, d = 1) => { const [lo, hi] = [Math.min(...xs), Math.max(...xs)].map((v) => f(v, d)); return lo === hi ? lo : `${lo} to ${hi}`; };

// Question 1: can it be stopped? Same dryness, fewer fires (PR-1), and 2026 against 2015 (PR-2).
export function sameDrynessParts(R) {
  const a = R("PR-1"), b = R("PR-2");
  const out = [];
  if (has(a)) {
    if (a.status === "pass") out.push({ id: "PR-1", text: `At the same dryness, peat burned less after 2015 than before: for every 100 fire detections the earlier years would lead you to expect, there were about ${per100(a.value)} percent of that.` });
    else if (a.status === "inconclusive") out.push({ id: "PR-1", text: tooFewSeasons(a) || "There are too few seasons on record to tell whether, at the same dryness, peat burns less than it did before 2016." });
    else out.push({ id: "PR-1", text: `At the same dryness, there is no clear drop: for every 100 fire detections the earlier years would lead you to expect, there were about ${per100(a.value)} percent of that.` });
  }
  if (has(b)) {
    if (b.status === "pass") out.push({ id: "PR-2", text: `In 2026, peat at the same dryness had about ${per100(b.value)} percent as many detections as in 2015: clearly fewer.` });
    else out.push({ id: "PR-2", text: `In 2026, peat at the same dryness had about ${per100(b.value)} percent as many detections as in 2015, not a clear drop.` });
  }
  return out;
}
export const sameDryness = (R) => joined(sameDrynessParts(R));
// PR-1, said plainly (A6): what the inconclusive result is about. The fit on the seasons before 2016 did not hold up on its
// own years, so it cannot say what to expect after. Written for an inconclusive outcome; its estimate for the later seasons
// is never said, because its record marks that estimate unusable.
function tooFewSeasons(a) {
  const ys = Object.keys(a.value?.loyo_obs_over_exp_2012_2015 ?? {}).map(Number).filter(Number.isInteger).sort((x, y) => x - y);
  if (!(a.status === "inconclusive" && ys.length)) return "";
  const after = ys[ys.length - 1] + 1;
  return `Whether peat has burned less at the same dryness across the seasons since ${after} cannot be told yet: the ${word(ys.length)} seasons`
    + ` before ${after} were too few to say what to expect.`;
}

// Question 2: what works? Rewetting works (PR-3), peat-care villages (PR-5), a slower start (PR-4).
export function whatWorksParts(R) {
  const w = R("PR-3"), v = R("PR-5"), o = R("PR-4");
  const out = [];
  if (has(w)) {
    if (w.status === "pass") {
      let t = `In 2019, places within reach of the dams and wells had about ${pc(1 - w.v2019)} fewer fires than similar drained peat without them.`;
      if (w.status2026 === "pass") t += " The difference still held in 2026.";
      else if (w.status2026) t += " By 2026 the difference had faded.";
      out.push({ id: "PR-3", text: t });
    } else {
      // A8: the direction is said, never a cause, and only while the 2019 interval lies wholly above 1
      out.push({ id: "PR-3", text: "Places near the dams and wells did not clearly burn less in 2019 than similar drained peat without them"
        + (w.status === "fail" && num(w.lo) && w.lo > 1 ? "; they had more fire, for reasons this comparison cannot separate." : ".") });
    }
  }
  if (has(v)) {
    if (v.status === "pass") out.push({ id: "PR-5", text: `Peat-care villages had about ${pc(1 - v.value)} fewer fire detections after they joined, in the dry years, than similar villages.` });
    // A5: says what the villages joined; written for a failed check
    else out.push({ id: "PR-5", text: v.status === "fail" ? "In the drought seasons, villages did not clearly have fewer fire detections after they joined the peat-care programme than similar villages."
      : "In the drought seasons, peat-care villages did not clearly have fewer fire detections after they joined than similar villages." });
  }
  if (has(o)) {
    if (o.status === "pass") out.push({ id: "PR-4", text: laterTakeOff(o) || "Fires now take longer to take off after the ground dries out than they did in 2015." });
    else out.push({ id: "PR-4", text: "Fires take off about as quickly after the ground dries out as they did in 2015." });
  }
  return out;
}
export const whatWorks = (R) => joined(whatWorksParts(R));
// PR-4, said as the check found it (A7): where, and in how many of the later drought seasons, fires took off at least the
// mark's span later than in its base year. Written for this outcome: the check passed, every passing province group in the
// same number of the later seasons, and every other group's peat never dried to the onset level, so it had no lag to measure.
function laterTakeOff(o) {
  const m = o.mark ?? {}, lag = m.lag_days;
  if (!(o.status === "pass" && num(lag) && num(m.base))) return "";
  const gs = Object.entries(o.groups ?? {}).map(([k, g]) => ({ name: k.split(": ")[1] ?? k, g }));
  const passed = gs.filter((x) => x.g.group_passes === true), rest = gs.filter((x) => x.g.group_passes !== true);
  const later = passed.map((x) => Object.values(x.g[`lag_longer_than_${m.base}_days`] ?? {}));
  const hits = later.map((ds) => ds.filter((d) => num(d) && d >= lag).length);
  const neverDried = rest.every((x) => Object.values(x.g.seasons ?? {}).every((s) => s.dryness_onset == null));
  if (!(passed.length && new Set(hits).size === 1 && hits[0] > 0 && new Set(later.map((ds) => ds.length)).size === 1 && neverDried)) return "";
  return `In ${join(passed.map((x, i) => `${i ? "in " : ""}${x.name}`))}, fires took at least ${daysSaid(lag)} longer than in ${m.base} to take off`
    + ` after the ground dried out, in ${word(hits[0])} of the ${word(later[0].length)} later drought seasons`
    + `${rest.length ? `; in ${join(rest.map((x) => x.name))} the peat never dried that far` : ""}.`;
}

// The opening's answer to "can it be stopped?", from questions 1 and 2, as they read above: 2026 against 2015 at the same
// dryness (PR-2), a slower start once the ground dries (PR-4), and whether the rewetting works or the peat-care villages
// can be credited (PR-3, PR-5). `short` is the same answer in a few words, for the picture at the top.
export function openingAnswer(R) {
  const b = R("PR-2"), o = R("PR-4"), w = R("PR-3"), v = R("PR-5");
  const sentences = [];
  let short = "";
  if (has(b)) {
    const slower = has(o) && o.status === "pass" ? ", and fires took longer to take off once the ground dried out" : "";
    if (b.status === "pass") {
      sentences.push(`In 2026, peat as dry as in 2015 had about ${per100(b.value)} percent as many fire detections as then${slower}.`);
      short = `Yet at the same dryness, peat had about ${per100(b.value)} percent as many fire detections as in 2015.`;
      const unproven = [has(w) && w.status !== "pass" ? "the dams and wells built to keep peat wet" : null,
        has(v) && v.status !== "pass" ? "the peat-care villages set up to watch for fire" : null].filter(Boolean);
      if (unproven.length) sentences.push(`This study could not show that ${unproven.join(", or ")}${unproven.length > 1 ? "," : ""} were the reason for the drop.`);
    } else sentences.push(`At the same dryness, peat had about ${per100(b.value)} percent as many fire detections as in 2015, not a clear drop${slower}.`);
  }
  return { short, sentences };
}

// The one hopeful fact the story ends on (29 October 2026, the owner's rule of 27 October: one true hopeful fact from the
// case's own records, set up in the opening and landed in the close, never softening a result). It is PR-2 as the claim
// table allows it for 2026 alone, and nothing more: no cause is given for the drop, because PR-3 and PR-5 could not show
// one. Until 29 October this also carried PR-4 and AN-4a ("drought can be seen coming months ahead"); the table reserves
// "months ahead" for AN-1 and AN-2, which failed, so that line went (docs/fire-haze/decisions-pending.md).
// Returns { lead, body }: the fact in a few words, then its figure and what it does not show.
export function hope(R) {
  const b = R("PR-2"), w = R("PR-3"), v = R("PR-5");
  if (!(has(b) && b.status === "pass")) return null;
  const lead = `One hopeful fact: in 2026, peat as dry as in 2015 had about ${per100(b.value)} percent as many fire detections.`;
  const unproven = [has(w) && w.status !== "pass" ? "the dams and wells" : null, has(v) && v.status !== "pass" ? "the peat-care villages" : null].filter(Boolean);
  const body = (unproven.length ? `What made the difference is still open: this study could not show that ${unproven.join(" or ")} were the reason.` : "");
  return { lead, body };
}

// The short answers: for the glance box and the highlighted answer that opens each chapter (29 October 2026, after the
// results). Each is a sentence of this file as the claim table allows it; what is new is at most a lead of a few words or
// a connective, and docs/fire-haze/decisions-pending.md lists each for the owner's approval.
const lc = (s) => (s ? s.charAt(0).toLowerCase() + s.slice(1) : s);
const unprovenOf = (R) => [has(R("PR-3")) && R("PR-3").status !== "pass" ? "the dams and wells" : null,
  has(R("PR-5")) && R("PR-5").status !== "pass" ? "the peat-care villages" : null].filter(Boolean);
// Question 3: ranking the season (AN-1, with AN-2) and the lead within a season (AN-3), as their sentences say them
export function aheadShort(R) {
  const parts = seenAheadParts(R);
  return ["AN-1", "AN-3"].map((id) => parts.find((p) => p.id === id)?.text).filter(Boolean).join(" ");
}
// Question 4: after the fire (PP-4a), then where a fire began (PP-4b)
export function startShort(R) {
  const parts = pinpointParts(R), a = parts.find((p) => p.id === "PP-4a"), b = parts.find((p) => p.id === "PP-4b");
  if (!a || !b) return (a ?? b)?.text ?? "";
  // the plain PP-4b sentence carries its own "but", so the join says "Yet" rather than a second one
  return `${a.text} ${R("PP-4b").status === "pass" ? "And" : /\bbut\b/.test(b.text) ? "Yet" : "But"} ${lc(b.text)}`;
}
// Questions 1 and 2: 2026 against 2015 at the same dryness (PR-2), and whether the rewetting or the villages can be
// credited (PR-3, PR-5). `notSoFar` while 2026 is one of the record's two biggest seasons, as the opening says.
export function stopShort(R, notSoFar) {
  const b = R("PR-2");
  if (!has(b)) return "";
  const half = Math.abs(b.value - 0.5) <= 0.05, unproven = unprovenOf(R);
  const s = b.status === "pass"
    ? `In 2026, peat as dry as in 2015 had about ${per100(b.value)} percent as many fire detections`
      + `${unproven.length ? `, but this study could not show that ${unproven.join(" or ")} were the reason for the drop` : ""}.`
    : `In 2026, peat as dry as in 2015 had about ${per100(b.value)} percent as many fire detections, not a clear drop.`;
  return `${notSoFar ? "Not so far. " : ""}${s}`;
}
// Question 5: a failed gate (RE-G1, RE-G2) is said, and then nothing is claimed. With `topic`, the sentence names its
// question first, for where it does not follow the question itself.
export function afterShort(R, topic = false) {
  const g1 = R("RE-G1"), g2 = R("RE-G2");
  const lead = topic ? "Whether burned land recovers before it burns again, this study cannot say" : "This study cannot say";
  if (has(g1) && g1.status !== "pass") return `${lead}: its maps did not come close enough to a published count of burned land, so it draws no conclusions of its own about recovery.`;
  if (has(g2) && g2.status !== "pass") return `${lead}: its maps did not come close enough to a published count of how often peat burns, so it draws no conclusions of its own about recovery.`;
  return "";
}
// RE-G2's numbers, said plainly after afterShort (the same figures recovery() gives)
export function recoveryNums(R) {
  const g2 = R("RE-G2"), k = g2?.islands?.Kalimantan, s = g2?.islands?.Sumatra;
  if (!(has(g2) && g2.status !== "pass" && k && s)) return "";
  return `On Kalimantan's peat the maps put about ${int(k.fri_years)} years between fires, against the published ${int(k.published_fri_years)}, ${longerBy(k)}; on Sumatra's, ${int(s.fri_years)} against ${int(s.published_fri_years)}, ${longerBy(s)}.`;
}

// The checks, by the question each one serves, with a plain name for each (no codes on a page). Written on 22 October
// 2026; three names were made plainer on 28 October so that a "Failed" beside them reads true (AN-4b, PP-3, PP-4b).
export const CHECK_GROUPS = [
  ["Seen months ahead?", [["AN-1", "Forecasts rank the coming season by 1 July"], ["AN-2", "A warning rule at 1 July catches the bad seasons"],
    ["AN-3", "Signals rise weeks before a province's fires take off"], ["AN-4a", "Forecasts see the drought coming"], ["AN-4b", "How dry it gets matches how much burns"]]],
  ["Can they be stopped?", [["PR-1", "Fewer fires at the same dryness since 2016"], ["PR-2", "Less fire in 2026 than in 2015 at the same dryness"],
    ["PR-3", "Fewer fires near the dams and wells"], ["PR-4", "Fires take off later after the ground dries"], ["PR-5", "Fewer fires in peat-care villages"]]],
  ["Where fires start", [["PP-1", "A finer risk map catches more of tomorrow's fires"], ["PP-2", "A ten-minute satellite sees new fires first"],
    ["PP-3", "Fires that start near canals and roads burn more peat than the land would suggest"], ["PP-4a", "Satellite detections find most of the burned land"],
    ["PP-4b", "Two methods agree where fires started, to within a kilometre"]]],
  ["After the fire", [["RE-G1", "The burned-area maps match published totals"], ["RE-G2", "The re-burn record matches a published study"],
    ["RE-G3", "A second burned-area map is complete enough to use"], ["RE-P1", "Burned forest comes back less often on peat"],
    ["RE-P2", "Land burned again is less often forest"], ["RE-P3", "Peat already cleared rarely becomes forest"], ["RE-P4", "Peat burns again sooner"],
    ["RE-P5", "Land burned before is likelier to burn in 2026"], ["RE-P6", "Burning again waits for fuel to build up"], ["RE-P7", "Green again, but not forest"],
    ["RE-P8", "A second fire slows recovery"], ["RE-P9", "Regrowth stays short"]]],
  ["The record itself", [["C-1", "The record stays the same when the satellites change"]]],
];
export const CHECK_NAME = Object.fromEntries(CHECK_GROUPS.flatMap(([, xs]) => xs));

// The checks of the next-day fire-risk map and the smoke tracing, set in August 2026 when those were built; their records
// are web/public/data/stats.json. Plain names, written 29 October 2026 for the page's Explore part.
export const EARLIER_NAME = {
  "G-J1": "The fire record keeps out volcanoes and gas flares",
  "G-J2": "The next-day fire-risk forecast beats simple rules and the Fire Weather Index",
  "G-J3": "Smoke traced forward and backward agrees on its direction",
  "G-J4": "The traced smoke matches Singapore's measured haze",
  "G-J5": "Replayed blind, 2015 and 2019 rank among the worst seasons",
};

// Question 3: seen months ahead? Ranking the season (AN-1), the warning rule (AN-2), the lead within a season (AN-3),
// and which link failed (AN-4a forecast to drought, AN-4b drought to fire).
export function seenAheadParts(R) {
  const r1 = R("AN-1"), r2 = R("AN-2"), r3 = R("AN-3"), a = R("AN-4a"), b = R("AN-4b");
  const out = [];
  if (has(r1) && has(r2)) {
    if (r1.status === "pass" && r2.status === "pass") out.push({ id: "AN-1", text: `Forecasts that start by 1 July ranked the coming seasons well, and a fixed rule warned of ${r2.caught} of the ${r2.bad} worst seasons with ${r2.false_alarms === 0 ? "no false alarm" : `${r2.false_alarms} false alarm${r2.false_alarms > 1 ? "s" : ""}`}.` });
    else {
      out.push({ id: "AN-1", text: r1.status === "pass"
        ? "Forecasts that start by 1 July ranked the coming seasons well, but the warning rule set in advance missed bad seasons or raised false alarms too often to act on."
        : seasonsRanked(r1, r2) || "Forecasts that start months ahead could not reliably tell a bad season from an ordinary one." });
      // name the link that failed; "saw the drought coming" only when AN-4a passed
      const fa = has(a) && a.status === "fail", fb = has(b) && b.status === "fail";
      if (fa && fb) out.push({ id: "AN-4", text: "The forecasts missed how dry the ground would get, and how dry it got did not reliably match how much burned." });
      else if (fa) out.push({ id: "AN-4", text: "The forecasts missed how dry the ground would get." });
      else if (fb) out.push({ id: "AN-4", text: `${has(a) && a.status === "pass" ? "The forecasts saw the drought coming, but how" : "How"} dry it got did not reliably match how much burned.` });
      // added 28 October 2026: neither link failed, so the page says that both held
      else if (has(a) && has(b)) out.push({ id: "AN-4", text: "Yet each step held up on its own: starting in June, the forecasts told the drier seasons from the wetter ones, and how dry the ground got matched how much burned, season by season." });
    }
  }
  if (has(r3)) {
    const ok = (r3.signals ?? []).filter((s) => s.status === "pass");
    if (ok.length) out.push({ id: "AN-3", text: `Within a season, ${ok.map((s) => `${s.name} rose about ${int(s.median_lead_days)} days`).join(", and ")} before a province's fires took off.` });
    // A4, as corrected on 29 October: one signal dated the start better than the calendar, but by less than the mark, so
    // the sentence names the mark. True whenever every signal failed: a signal passes only if it does both.
    else out.push({ id: "AN-3", text: r3.status === "fail" && num(r3.mark?.dating_days)
      ? `Within a season, no signal both rose reliably ahead of a province's fires and dated their start at least ${daysSaid(r3.mark.dating_days)} better than the calendar alone.`
      : "Within a season, no signal gave a reliable warning before a province's fires took off." });
  }
  return out;
}
export const seenAhead = (R) => joined(seenAheadParts(R));
// AN-1 with AN-2, said plainly (A1): how near the 1 July forecasts came to the seasons' order, the worst season they put
// out of place, and the warning level that was never reached. Written for this outcome: AN-1 failed on its worst-seasons
// rule alone (its rank correlation met its mark; one of the worst seasons fell outside the forecast's top), and AN-2 warned
// of no season at all, bad or not.
function seasonsRanked(r1, r2) {
  const m = r1.mark ?? {}, rho = r1.value?.spearman_rho, ps = r1.per_season ?? [], ps2 = r2.per_season ?? [];
  if (!(r1.status === "fail" && r2.status === "fail" && num(rho) && num(m.rho) && rho >= m.rho && num(m.worst) && num(m.top))) return "";
  const missed = ps.filter((s) => s.rank_outcome <= m.worst && s.rank_predictor > m.top), x = missed[0];
  const worst = ps.find((s) => s.rank_outcome === 1), nBad = ps2.filter((s) => s.bad).length;
  const neverWarned = ps2.length > 0 && ps2.every((s) => s.warned === false) && r2.value?.bad_seasons_warned === 0 && r2.value?.false_alarms === 0;
  if (!(missed.length === 1 && NTH[x.rank_predictor] && WORST[x.rank_outcome] && worst && ps2.some((s) => s.season === worst.season)
    && nBad > 0 && neverWarned)) return "";
  return `Forecasts that start on 1 July put the ${int(ps.length)} seasons in nearly the right order (a rank correlation of ${f(rho, 2)}, where 1 is`
    + ` the exact order), but they ranked ${x.season} ${NTH[x.rank_predictor]}, though by the number of squares with fire each day it was the`
    + ` ${WORST[x.rank_outcome]} season. And the warning level set in advance was never reached, not even in ${worst.season}, so a fixed rule`
    + ` would have warned of none of the ${word(nBad)} worst seasons.`;
}

// Question 4: pinpointing. Before (PP-1), during (PP-2), where fires start (PP-3), after (PP-4a, PP-4b).
export function pinpointParts(R) {
  const p1 = R("PP-1"), p2 = R("PP-2"), p3 = R("PP-3"), p4a = R("PP-4a"), p4b = R("PP-4b");
  const out = [];
  if (has(p1)) out.push({ id: "PP-1", text: p1.status === "pass" ? "A finer risk map, about one kilometre across, caught more of the next day's fires than the coarse one, in every season it had never seen."
    : "A finer risk map, about one kilometre across, did not reliably beat the coarse one." });
  if (has(p2)) out.push({ id: "PP-2", text: p2.status === "pass" ? `A weather satellite that looks every ten minutes saw ${pc(p2.share_first)} of new fires first, typically about ${f(p2.median_lead_h, 0)} hours earlier.`
    : "The ten-minute weather satellite did not reliably see new fires earlier." });
  if (has(p3)) out.push({ id: "PP-3", text: p3.status === "pass" ? `Fires that burned peat started within a kilometre of a canal or road about ${f(p3.value, 1)} times as often as the land there would suggest.`
    : startsNearCanals(p3) || "Fires that burned peat were not clearly drawn to canals and roads." });
  if (has(p4a)) out.push({ id: "PP-4a", text: p4a.status === "pass" ? `${pc(p4a.value)} of the land that burned in 2019 lay within a kilometre of a satellite fire detection.`
    : `Only ${pc(p4a.value)} of the land that burned in 2019 lay within a kilometre of a satellite fire detection: the twice-daily satellites miss a real part of the burning.` });
  if (has(p4b)) out.push({ id: "PP-4b", text: p4b.status === "pass" ? "Two independent methods agree on where fires started, to about a kilometre."
    : startsApart(p4b) || "Two independent methods often disagree on where a fire started." });
  return out;
}
export const pinpoint = (R) => joined(pinpointParts(R));
// PP-3, said plainly (A2): most burned peat came from fires that started near a canal or road, but most peat lies that close
// anyway, so the pull fell short of the mark. Written for this outcome: the check failed with the enrichment above 1 and
// below its mark in both sets of start points, and most of the burned peat in both from fires that started that close.
function startsNearCanals(p3) {
  const m = p3.mark ?? {}, E = [p3.value?.E_1km_gfa, p3.value?.E_1km_viirs];
  const S = [p3.headline_share_S_1km?.gfa, p3.headline_share_S_1km?.viirs], A = p3.peat_land?.A?.["1km"];
  // the record's shares and enrichments are for the 1 km band, so the band the mark names must be that one
  if (!(p3.status === "fail" && m.km === 1 && num(m.E) && E.every((e) => num(e) && e > 1 && e < m.E) && S.every((s) => num(s) && s > 0.5) && num(A))) return "";
  return `Most burned peat, ${spanPc(S)}, burned in fires that started within ${kmSaid(m.km)} of a canal or road. But ${pc(A)} of all peat lies`
    + ` that close to one, so fires that started near canals and roads burned about ${spanF(E)} times as much peat as the land alone would suggest.`
    + ` The mark set in advance, ${f(m.E, 1)} times, could not have been met: with so much peat that close, the most possible was about ${f(1 / A, 1)}.`;
}
// PP-4b, said plainly (A3): two methods placed a fire's start close together, but not within the mark's distance. Written
// for this outcome: the check failed on its median alone, while the share within the wider distance met its mark.
function startsApart(p) {
  const m = p.mark ?? {}, med = p.value?.median_km, sh = p.value?.share_within_2km;
  // the record's share is the one within 2 km, so the wider distance the mark names must be that one
  if (!(p.status === "fail" && num(m.median_km) && num(m.share) && m.within_km === 2 && num(med) && num(sh)
    && Number(f(med, 1)) > m.median_km && sh >= m.share)) return "";
  return "Where two independent methods both found a fire (a global atlas of burned areas and the first satellite detection), they usually"
    + ` placed its start close together but not within ${kmSaid(m.median_km)}: about ${f(med, 1)} km apart on a typical fire, and within`
    + ` ${kmSaid(m.within_km)} for ${pc(sh)}.`;
}

// Question 5: recovery, only after its gates (RE-G1, RE-G2) pass. A gate that failed is said, and then nothing is claimed.
export function recovery(R) {
  const g1 = R("RE-G1"), g2 = R("RE-G2");
  const none = "So this page draws no conclusions of its own about recovery; what it says about recovery is other researchers' work.";
  if (has(g1) && g1.status !== "pass") return `Before measuring recovery, the study checked whether its maps reproduce a published count of burned land. They did not match closely enough. ${none}`;
  if (has(g2) && g2.status !== "pass") {
    const k = g2.islands?.Kalimantan, s = g2.islands?.Sumatra;
    const nums = k && s ? `: on Kalimantan's peat they put about ${int(k.fri_years)} years between fires, against the published ${int(k.published_fri_years)}, ${longerBy(k)} (on Sumatra's, ${int(s.fri_years)} against ${int(s.published_fri_years)}, ${longerBy(s)})` : "";
    return `Before measuring recovery, the study checked whether its maps reproduce a published count of how often peat burns. They did not match closely enough${nums}. ${none}`;
  }
  if (!(has(g1) && has(g2))) return "";
  const out = [];
  const p = (id) => R(id);
  if (has(p("RE-P1"))) out.push(p("RE-P1").status === "pass" ? `Forest that burned in 2015 came back as forest less often on peat: ${pc(p("RE-P1").peat)} against ${pc(p("RE-P1").mineral)} on mineral soil by 2025.` : "Forest that burned in 2015 did not come back much less often on peat than on mineral soil.");
  if (has(p("RE-P4"))) out.push(p("RE-P4").status === "pass" ? `Peat burned again within five years about ${f(p("RE-P4").value, 1)} times as often as mineral soil.` : "Peat did not clearly burn again sooner than mineral soil.");
  if (has(p("RE-P5"))) out.push(p("RE-P5").status === "pass" ? `Land that burned in 2015 or 2019 was about ${f(p("RE-P5").value, 1)} times as likely to burn in 2026 as land unburned since 2001.` : "Land that burned in 2015 or 2019 was not clearly more likely to burn again in 2026.");
  if (has(p("RE-P7"))) out.push(p("RE-P7").status === "pass" ? "Most peat that burned only in 2015 looked green again from space by 2024, yet few of those places had become forest." : "");
  if (has(p("RE-P9"))) out.push(p("RE-P9").status === "pass" ? `Where it grew back, the canopy on peat burned in 2015 stood at about ${pc(p("RE-P9").ratio_once)} of the height of unburned forest.` : "");
  return out.filter(Boolean).join(" ");
}

// ── The plain forms (5 November 2026). A result said in steps a reader can follow, each step no more than the sentence above
// it allows. Each is said only while its record still carries the outcome it was written for; otherwise it returns null (or
// "") and the page falls back to the sentence above. The word "percent" is for the running story; the sentences above keep "%".
const pcWord = (s) => String(s).replace(/%/g, " percent");

// Question 3, the plain answer first. "The dry year" stands on AN-4a alone (issued in June, the forecasts told the drier
// seasons from the wetter ones), so it is said only while AN-4a passed and the checks on the fires themselves did not. Never
// "months ahead": the claim table keeps those words for AN-1 and AN-2, and both failed.
export function seenPlain(R) {
  const a = R("AN-4a"), r1 = R("AN-1"), r2 = R("AN-2"), r3 = R("AN-3");
  if (!(has(a) && has(r1) && has(r2) && has(r3) && a.status === "pass" && r3.status !== "pass" && (r1.status !== "pass" || r2.status !== "pass"))) return null;
  return {
    lead: "The dry year, yes. The fires themselves, not well enough.",
    inShort: "A dry year can be seen coming. When a province's fires will take off, not yet.",
  };
}
// AN-1 with AN-2 in three steps, for the outcome seasonsRanked was written for; the rank correlation stays in that sentence.
export function seasonsSteps(R) {
  const r1 = R("AN-1"), r2 = R("AN-2");
  if (!(has(r1) && has(r2)) || !seasonsRanked(r1, r2)) return null;
  const m = r1.mark, ps = r1.per_season, ps2 = r2.per_season;
  const x = ps.find((s) => s.rank_outcome <= m.worst && s.rank_predictor > m.top), worst = ps.find((s) => s.rank_outcome === 1), nBad = ps2.filter((s) => s.bad).length;
  return {
    order: `They put the ${word(ps.length)} seasons in nearly the right order.`,
    miss: `But they ranked ${x.season} ${NTH[x.rank_predictor]}, though by how much land had fire each day, it was the ${WORST[x.rank_outcome]} season.`,
    missWhy: `The test asked that the ${word(m.worst)} worst seasons all land in the forecast's top ${word(m.top)}, so that one miss failed it.`,
    rule: `That level was never reached, not even in ${worst.season}. So the rule would have warned of none of the ${word(nBad)} worst seasons.`,
    ruleNever: `the warning level this study set in advance was never reached, not even in ${worst.season}.`,
    never: "The warning rule this study set in advance never fired.",
    missedSeason: x.season,
    worstSeason: worst.season,
  };
}
// AN-3's sentence says no signal met the mark; this adds how near the best came, in days better than the calendar. Written
// for a failed check with no signal passing, and said only while the best of them did beat the calendar, by less than the mark.
export function withinPlain(R) {
  const r3 = R("AN-3"), mark = r3?.mark?.dating_days;
  if (!(has(r3) && r3.status === "fail" && num(mark) && (r3.signals ?? []).every((s) => s.status !== "pass"))) return "";
  const rows = Object.values(r3.value ?? {}).map((v, i) => ({ name: r3.signals?.[i]?.name, days: v?.mae_improvement_days })).filter((x) => x.name && num(x.days));
  const best = rows.sort((a, b) => b.days - a.days)[0];
  if (!(best && best.days > 0 && best.days < mark)) return "";
  return `The best of them, ${best.name}, dated the start about ${f(best.days, 1)} days better than the calendar. The study looked for ${daysSaid(mark)}.`;
}
// PP-4a with what it means, while the check passed: the share, then the same share of ten hectares
export function foundPlain(R) {
  const a = R("PP-4a");
  if (!(has(a) && a.status === "pass" && num(a.value))) return null;
  const tens = Math.round(a.value * 10);
  return { share: a.value, tens, line: `${pcWord(pc(a.value))} of the land that burned in 2019 lay within a kilometre of a fire detection.`,
    meaning: "" };
}
// PP-3 in three steps, for the outcome startsNearCanals was written for
export function canalsSteps(R) {
  const p3 = R("PP-3");
  if (!(has(p3) && startsNearCanals(p3))) return null;
  const m = p3.mark, E = [p3.value.E_1km_gfa, p3.value.E_1km_viirs], S = [p3.headline_share_S_1km.gfa, p3.headline_share_S_1km.viirs], A = p3.peat_land.A["1km"];
  const perSq = (s) => (s / A) / ((1 - s) / (1 - A)), lo = perSq(Math.min(...S)), hi = perSq(Math.max(...S));   // burning started per km², near against further away
  const rs = p3.results ?? {}, AA = p3.peat_land?.A ?? {}, at = (b) => ["gfa", "viirs"].map((k) => rs[k]?.S?.[b]).filter(num).map((s) => (s / AA[b]) / ((1 - s) / (1 - AA[b])));
  const y15 = ["gfa", "viirs"].map((k) => rs[k]?.by_season?.find((x) => x.season === 2015)?.S_1km).filter(num).map(perSq), half = at("0.5km"), two = at("2km");
  const others = half.length === 2 && two.length === 2 ? ` At half a kilometre the same sum gives about ${f(Math.min(...half), 1)} to ${f(Math.max(...half), 1)}, at two kilometres about ${f((two[0] + two[1]) / 2, 0)}.` : "";
  return {
    most: `Most burned peat, ${pcWord(spanPc(S))}, burned in fires that started within ${kmSaid(m.km)} of a canal or road.`,
    close: `But ${pcWord(pc(A))} of all peat lies that close to one anyway.`,
    so: `So fires that started near canals and roads burned about ${spanF(E)} times as much peat as the land alone would suggest.`,
    ceiling: `With so much peat that close, the most it could have been is about ${f(1 / A, 1)}, if every fire had started near one.${S.every((s) => Math.abs((s - A) / (1 - A) - 0.5) < 0.1) ? " So the fires went about 50 percent of the way there." : ""} The study's target, set before its test, was ${f(m.E, 1)} times, so the check failed, and it could not have passed.`,
    perKm: num(lo) && Math.floor(lo) >= 1 ? `Put another way, a square kilometre near them started more burning than one further away: about ${word(Math.floor(lo))} to ${word(Math.ceil(hi))} times over all the years${y15.length === 2 && Math.max(...y15) < 2 ? ", but less than twice in 2015, the worst season" : ""}.${others} That's a sum worked out afterwards from the same numbers, not a test set in advance. Being near a canal or road is not proof of cause, and a fire's start here is the first time it was seen, not when it was lit.` : "",
    near: A, burned: [Math.min(...S), Math.max(...S)], top: 1 / A, e: E, perFrom: Math.floor(lo), perTo: Math.ceil(hi),
  };
}
// PP-4b plainly, for the outcome startsApart was written for
export function apartPlain(R) {
  const p = R("PP-4b");
  if (!(has(p) && startsApart(p))) return "";
  return `And two independent ways of placing a fire's start usually put it about ${f(p.value.median_km, 1)} kilometres apart. So where a fire began is known only roughly.`;
}
// PR-2 in steps, while the check passed with the ratio close to a half. `line` is the result; `day` the same ratio said as what
// a square of peat had on such a day; `longer` says why a drop at the same dryness did not halve the season: peat stayed that
// dry on more square-days, written for an outcome where those nearly doubled and the totals on that peat came out about level.
export function sameDrynessSteps(R) {
  const b = R("PR-2");
  if (!(has(b) && b.status === "pass" && num(b.value) && Math.abs(b.value - 0.5) <= 0.05)) return null;
  const u = b.by_unit?.["all peat"], unproven = unprovenOf(R);
  const rated = u && num(u.rate_2015) && num(u.rate_2026);
  const days = u && num(u.cell_days_2015) && num(u.cell_days_2026) ? u.cell_days_2026 / u.cell_days_2015 : null;
  const level = u && num(u.detections_2015) && num(u.detections_2026) ? u.detections_2026 / u.detections_2015 : null;
  const py = R("PR-1")?.peat?.per_year ?? [], w15 = py.find((r) => r.year === 2015)?.observed, w26 = py.find((r) => r.year === 2026)?.observed, whole = num(w15) && num(w26) ? [w15, w26] : null;
  return {
    line: `In 2026, peat as dry as in 2015 had about ${per100(b.value)} percent as many fire detections as in 2015, counted in the squares that hold peat.`,
    day: rated ? `On each day a square with peat was that dry, it had about ${int(u.rate_2015)} fire detections on average in 2015, and about ${int(u.rate_2026)} in 2026.` : "",
    longer: days >= 1.6 && days < 2 && level > 0.9 && level < 1.1
      ? `So why was 2026 still the most since 2015? One reason: peat was that dry far more often. Count one for each square with peat on each day it was that dry, from 1 August to 16 October: ${int(u.cell_days_2015)} in 2015, ${int(u.cell_days_2026)} in 2026, nearly twice as many.`
        + ` About ${per100(b.value)} percent of the fire detections each time, nearly twice as many times: in those squares, over those days, the two totals came out about level, ${int(u.detections_2015)} fire detections in 2015 and ${int(u.detections_2026)} in 2026.`
        + (whole ? ` Over each whole record so far, 2015 went on to ${int(whole[0])}, against ${int(whole[1])} in 2026, ${asMany(whole[1], whole[0])}.` : "")
      : "",
    inShort: `At the same dryness, peat had about ${per100(b.value)} percent as many fire detections as in 2015.${unproven.length ? " What did it is still an open question." : ""}`,
    per100: per100(b.value),
  };
}
