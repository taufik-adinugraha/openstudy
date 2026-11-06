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
//
// On 6 November 2026 the review of that day (docs/review-2026-11-06/decisions.md, items 22, 26, 28 and 33) reworded what
// follows from it, and nothing else: the hopeful fact and the opening say what differed from 2015 (PR-2's own counts: the
// peat was past the dryness mark nearly twice as often, with about the same number of fire detections) and set 2015 beside
// the other dry seasons (PR-1's yearly counts, `dry_seasons`), and "the drop" became "the difference"; PR-4 says when the
// fires took off against when the peat reached the mark, as its record has it, not that fires started later; RE-G2's
// percentage is worked out from the unrounded years; and three plain forms of question 3 were made plainer. Every figure
// and the window come from results.json.
import { pc, int, f, word, join, MONTHS } from "./fmt.js";

// only an outcome the spec defines is said; a check that could not run says nothing (pipeline/revamp_results.py leaves it out)
const has = (r) => r && ["pass", "fail", "inconclusive"].includes(r.status);
const per100 = (v) => int(v * 100);
// from the unrounded years (37.6 against 28 is 34 percent; the whole years, 38 against 28, would say 36), and the years are
// printed to the same precision (yearsSaid), so the sum can be redone from the page
const longerBy = (u) => { const p = Math.round((u.fri_years / u.published_fri_years - 1) * 100); return p === 0 ? "about the same" : p > 0 ? `about ${p} percent longer` : `about ${-p} percent shorter`; };
const yearsSaid = (v) => f(v, Number.isInteger(v) ? 0 : 1);
const joined = (parts) => parts.map((p) => p.text).join(" ");
const num = (v) => typeof v === "number" && isFinite(v);
// PR-2's window and years, as pipeline/revamp_results.py reads them from the record's own statement of its metric
// (`metric`): "1 August to 16 October", 2026 against 2015. The window is empty when the record does not carry it.
const mdSaid = (md) => { const [m, d] = String(md ?? "").split("-").map(Number); return MONTHS[m - 1] && d ? `${d} ${MONTHS[m - 1]}` : ""; };
const windowOf = (b) => { const w = b?.metric?.window, a = mdSaid(w?.from), z = mdSaid(w?.to); return a && z ? `${a} to ${z}` : ""; };
const yearsOf = (b) => ({ yr: b?.metric?.year ?? 2026, base: b?.metric?.base ?? 2015 });
// two counts said in words only while their ratio sits in the band the words cover
const nearlyTwice = (a, b) => num(a) && num(b) && b > 0 && a / b >= 1.6 && a / b < 2;
const aboutLevel = (a, b) => num(a) && num(b) && b > 0 && Math.abs(a / b - 1) < 0.1;
// What differed from 2015, from PR-2's count over all the study's peat (the review of 6 November 2026, FI-1): the squares that
// hold peat were past the dryness mark nearly twice as often, and had about the same number of fire detections. Said only
// while PR-2 passed and its counts still read that way; otherwise null, and the sentences give the percentage instead.
function differed(R) {
  const b = R("PR-2"), u = b?.by_unit?.["all peat"];
  return has(b) && b.status === "pass" && u && nearlyTwice(u.cell_days_2026, u.cell_days_2015) && aboutLevel(u.detections_2026, u.detections_2015) ? u : null;
}
// PR-1's yearly counts divided out (`dry_seasons`, whole years: counts from the record, not a check): the listed season just
// before the base year and the first after it (never the year PR-2 compares), said only while the base year stands apart,
// every other listed season under 75 percent of its rate on the squares that hold peat
function apartPair(R, yr) {
  const ds = R("PR-1")?.dry_seasons, rows = ds?.peat?.seasons ?? [], base = ds?.base;
  if (!(num(base) && rows.some((r) => r.year === base))) return null;
  const others = rows.filter((r) => r.year !== base);
  if (!(others.length && others.every((r) => num(r.share_of_base) && r.share_of_base < 0.75))) return null;
  const pre = others.filter((r) => r.year < base).at(-1), post = others.find((r) => r.year > base && r.year !== yr);
  return pre && post ? { pre, post, base } : null;
}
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
    // 6 November 2026: the window and the mark named, "clearly fewer" gone, and "one year against one year" said with it
    const { yr, base } = yearsOf(b), w = windowOf(b), m = b.mark ?? {};
    const said = `${w ? `From ${w} ${yr}` : `In ${yr}`}, the squares that hold peat had about ${per100(b.value)} percent as many fire detections as in ${base} for each day past the dryness mark`;
    const met = num(m.ratio) && num(m.upper) && b.value <= m.ratio && num(b.hi) && b.hi < m.upper
      ? ` That met the mark set in advance: ${per100(m.ratio)} percent or fewer, and under ${per100(m.upper)} percent even at the top of its 95% range.` : "";
    if (b.status === "pass") out.push({ id: "PR-2", text: `${said}.${met} It is one year against one year.` });
    else out.push({ id: "PR-2", text: `${said}: not a clear difference.` });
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
    if (o.status === "pass") {
      const t = takeOff(o), m = o.mark ?? {};
      out.push({ id: "PR-4", text: t ? [t.before, t.after, t.moved, t.never, t.met].filter(Boolean).join(" ")
        : `The time from the peat reaching the dryness mark to the fires taking off grew${num(m.lag_days) && num(m.base) ? ` by at least ${daysSaid(m.lag_days)} against ${m.base}` : ""}, in enough of the later drought seasons to meet the mark set in advance.` });
    } else out.push({ id: "PR-4", text: "Fires take off about as quickly after the ground dries out as they did in 2015." });
  }
  return out;
}
export const whatWorks = (R) => joined(whatWorksParts(R));
// PR-4 as its record has it (the review of 6 November 2026, FI-10; until then the sentence said fires took longer to take off
// after the ground dried out, which a reader hears as "started later"): when the fires took off against when the peat reached
// the dryness mark, in the base year and in the latest season, for each province group whose peat reached the mark in both,
// largest first. Written for this outcome: in the base year each such group's fires took off before its peat reached the mark,
// and in the latest season after it; every other group's peat never reached the mark. `moved` is said only for the largest
// group, while its take-off moved by three days or fewer and its dryness came at least a week earlier; `met` only while every
// passing group met the mark in the same number of the later seasons. Null for any other outcome.
const doy = (iso) => { const [, m, d] = String(iso).split("-").map(Number); return Math.round((Date.UTC(2001, m - 1, d) - Date.UTC(2001, 0, 1)) / 86400000); };
const dayMonth = (a, b) => { const [ma, da] = [Number(a.slice(5, 7)), Number(a.slice(8, 10))], [mb, db] = [Number(b.slice(5, 7)), Number(b.slice(8, 10))];
  return ma === mb ? `${da} and ${db} ${MONTHS[ma - 1]}` : `${da} ${MONTHS[ma - 1]} and ${db} ${MONTHS[mb - 1]}`; };
function takeOff(o) {
  const m = o?.mark ?? {}, base = m.base, lag = m.lag_days;
  if (!(o && o.status === "pass" && num(base) && num(lag))) return null;
  const gs = Object.entries(o.groups ?? {}).map(([k, g]) => ({ name: k.split(": ")[1] ?? k, g })).sort((a, b) => (b.g.peat_cells ?? 0) - (a.g.peat_cells ?? 0));
  const yr = Math.max(...gs.flatMap((x) => Object.keys(x.g.seasons ?? {}).map(Number)));
  const s = (x, y) => x.g.seasons?.[y], ok = (v) => v && v.dryness_onset && v.fire_onset && num(v.lag_days);
  const both = gs.filter((x) => ok(s(x, base)) && ok(s(x, yr)));
  const never = gs.filter((x) => Object.values(x.g.seasons ?? {}).every((v) => v.dryness_onset == null));
  if (!(both.length && both.length + never.length === gs.length && both.every((x) => s(x, base).lag_days < 0 && s(x, yr).lag_days > 0))) return null;
  const days = (n) => `${n} day${n === 1 ? "" : "s"}`;
  const lags = (y, side) => both.map((x) => `${days(Math.abs(s(x, y).lag_days))} ${side} in ${x.name}`);
  const first = both[0], f0 = s(first, base), f1 = s(first, yr);
  const fireMoved = Math.abs(doy(f1.fire_onset) - doy(f0.fire_onset)), dryEarlier = doy(f0.dryness_onset) - doy(f1.dryness_onset);
  const passed = gs.filter((x) => x.g.group_passes === true);
  const later = passed.map((x) => Object.values(x.g[`lag_longer_than_${base}_days`] ?? {}));
  const hits = later.map((ds) => ds.filter((d) => num(d) && d >= lag).length);
  const same = passed.length && new Set(hits).size === 1 && hits[0] > 0 && new Set(later.map((ds) => ds.length)).size === 1;
  const reached = `took off before the peat reached the dryness mark: ${lags(base, "before").join(", ")}.`;
  return {
    start: "The fires also took off later against the dryness.",
    beforePlain: `In ${base} they ${reached}`,
    before: `In ${base} the fires ${reached}`,
    after: `In ${yr} they took off ${join(lags(yr, "after it"))}.`,
    moved: fireMoved <= 3 && dryEarlier >= 7 ? `In ${first.name} the date of take-off barely moved (${dayMonth(f0.fire_onset, f1.fire_onset)}); the dryness came ${dryEarlier} days earlier.` : "",
    never: never.length ? `In ${join(never.map((x) => x.name))} the peat never reached the mark in these seasons.` : "",
    met: same ? `In ${join(passed.map((x) => x.name))}, the time from dryness to take-off was at least ${daysSaid(lag)} longer than in ${base} in ${word(hits[0])} of the ${word(later[0].length)} later drought seasons, which met the mark set in advance.`
      : "That met the mark set in advance.",
  };
}
// PR-4 for the page's story: the take-off against the dryness, in four sentences (the review's FI-10 wording)
export function takeOffPlain(R) {
  const t = takeOff(R("PR-4"));
  return t ? [t.start, t.beforePlain, t.after, t.moved].filter(Boolean).join(" ") : "";
}

// The opening's answer to "can it be stopped?", from questions 1 and 2, as they read above: what differed in 2026 from 2015 on
// the peat (PR-2), and whether the rewetting works or the peat-care villages can be credited (PR-3, PR-5). `short` is the
// first sentence alone, for the picture at the top. Since 6 November 2026 it says what differed rather than "peat as dry as in
// 2015" (the review's FI-1: PR-2 counts every square-day past a mark, not equal dryness), and it no longer carries PR-4's
// "fires took longer to take off" (FI-10).
export function openingAnswer(R) {
  const b = R("PR-2"), w = R("PR-3"), v = R("PR-5");
  const sentences = [];
  let short = "";
  if (has(b)) {
    const { yr, base } = yearsOf(b);
    const asPct = `On each day the land that holds peat was past the dryness mark, ${yr} had about ${per100(b.value)} percent as many fire detections as ${base}`;
    if (b.status === "pass") {
      short = differed(R) ? `One thing differed from ${base}: the land that holds peat was past the dryness mark nearly twice as often, and had about the same number of fire detections.` : `${asPct}.`;
      sentences.push(short);
      const unproven = [has(w) && w.status !== "pass" ? "the dams and wells built to keep peat wet" : null,
        has(v) && v.status !== "pass" ? "the peat-care villages set up to watch for fire" : null].filter(Boolean);
      if (unproven.length) sentences.push(`This study could not show that ${unproven.join(", or ")}${unproven.length > 1 ? "," : ""} were the reason for the difference.`);
    } else sentences.push(`${asPct}: not a clear difference.`);
  }
  return { short, sentences };
}

// The one hopeful fact the story ends on (29 October 2026, the owner's rule of 27 October: one true hopeful fact from the
// case's own records, set up in the opening and landed in the close, never softening a result). It is PR-2 as the claim
// table allows it for 2026 alone, and nothing more: no cause is given for the difference, because PR-3 and PR-5 could not
// show one. Until 29 October this also carried PR-4 and AN-4a ("drought can be seen coming months ahead"); the table reserves
// "months ahead" for AN-1 and AN-2, which failed, so that line went (docs/fire-haze/decisions-pending.md).
// Since 6 November 2026 (the review's FI-1, approved that day) it says what differed, with PR-2's counts, and sets 2015 beside
// the seasons before and after it from PR-1's yearly counts, because 2015 stands apart.
// Returns { lead, body, short }: the fact with its counts, then what it means and what it does not show; `short` is the same
// fact in two sentences, for the page's short answers.
export function hope(R) {
  const b = R("PR-2");
  if (!(has(b) && b.status === "pass")) return null;
  const u = differed(R), { yr, base } = yearsOf(b), w = windowOf(b), unproven = unprovenOf(R);
  if (!u) {
    const lead = `One hopeful fact: on each day the land that holds peat was past the dryness mark, ${yr} had about ${per100(b.value)} percent as many fire detections as ${base}.`;
    return { lead, body: unproven.length ? `What made the difference is still open: this study could not show that ${unproven.join(" or ")} were the reason.` : "", short: lead };
  }
  const pair = apartPair(R, yr);
  const lead = `One hopeful fact: ${w ? `from ${w} ${yr}` : `in ${yr}`} the squares that hold peat were past the dryness mark nearly twice as often as in ${base}`
    + ` (${int(u.cell_days_2026)} square-days against ${int(u.cell_days_2015)}) and had about the same number of fire detections (${int(u.detections_2026)} against ${int(u.detections_2015)}).`;
  const body = [`That is about ${per100(b.value)} percent as many for each dry day.`,
    pair ? `It is one year against one year, and ${base} stands apart: counted the same way over each whole year, ${pair.pre.year} had ${per100(pair.pre.share_of_base)} percent of ${base}'s and ${pair.post.year} had ${per100(pair.post.share_of_base)} percent.`
      : "It is one year against one year.",
    `What made ${yr}'s difference is still open.`].join(" ");
  const short = `One hopeful fact: in ${yr} the land that holds peat was past the dryness mark nearly twice as often as in ${base}, and had about the same number of fire detections.`
    + " One year against one year, so what made the difference is still open.";
  return { lead, body, short };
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
// Questions 1 and 2: what differed in 2026 from 2015 on the peat (PR-2), and whether the rewetting or the villages can be
// credited (PR-3, PR-5). `notSoFar` while 2026 is one of the record's two biggest seasons, as the opening says.
export function stopShort(R, notSoFar) {
  const b = R("PR-2");
  if (!has(b)) return "";
  const { yr, base } = yearsOf(b), unproven = unprovenOf(R);
  const why = unproven.length ? `, but this study could not show that ${unproven.join(" or ")} were the reason for the difference` : "";
  const asPct = `On each day the land that holds peat was past the dryness mark, ${yr} had about ${per100(b.value)} percent as many fire detections as ${base}`;
  const s = b.status !== "pass" ? `${asPct}: not a clear difference.`
    : differed(R) ? `In ${yr} the land that holds peat was past the dryness mark nearly twice as often as in ${base}, and had about the same number of fire detections${why}.`
    : `${asPct}${why}.`;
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
  return `On Kalimantan's peat the maps put about ${yearsSaid(k.fri_years)} years between fires, against the published ${yearsSaid(k.published_fri_years)}, ${longerBy(k)}; on Sumatra's, ${yearsSaid(s.fri_years)} against ${yearsSaid(s.published_fri_years)}, ${longerBy(s)}.`;
}

// The checks, by the question each one serves, with a plain name for each (no codes on a page). Written on 22 October
// 2026; three names were made plainer on 28 October so that a "Failed" beside them reads true (AN-4b, PP-3, PP-4b). On
// 6 November PR-2's and PR-4's were reworded to say what they count, as their result sentences do (the review of that
// day, FI-1 and FI-10): PR-2 counts fire detections for each day the land that holds peat was past the dryness mark, not
// at the same dryness; PR-4 compares how long fires took to take off once the dryness mark was passed.
export const CHECK_GROUPS = [
  ["Seen months ahead?", [["AN-1", "Forecasts rank the coming season by 1 July"], ["AN-2", "A warning rule at 1 July catches the bad seasons"],
    ["AN-3", "Signals rise weeks before a province's fires take off"], ["AN-4a", "Forecasts see the drought coming"], ["AN-4b", "How dry it gets matches how much burns"]]],
  ["Can they be stopped?", [["PR-1", "Fewer fires at the same dryness since 2016"], ["PR-2", "Fewer fire detections on peat in 2026 than in 2015 for each day past the dryness mark"],
    ["PR-3", "Fewer fires near the dams and wells"], ["PR-4", "Fires take longer than in 2015 to take off after the dryness mark is passed"], ["PR-5", "Fewer fires in peat-care villages"]]],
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
    const nums = k && s ? `: on Kalimantan's peat they put about ${yearsSaid(k.fri_years)} years between fires, against the published ${yearsSaid(k.published_fri_years)}, ${longerBy(k)} (on Sumatra's, ${yearsSaid(s.fri_years)} against ${yearsSaid(s.published_fri_years)}, ${longerBy(s)})` : "";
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
    // the close and the short answers say it as the In short does (6 November 2026, the review's FI-7 and FI-14), not by the
    // warning rule that never fired
    board: "The dry year, yes. When a province's fires will take off, not yet.",
    yes: "The dry year, yes.",
    week: "Which week a province's fires will take off, not yet.",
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
    // the yardstick named (6 November 2026, the review's FI-15): AN-1 ranks the seasons by fire square-days, not by detections
    miss: `The test used a second yardstick, fixed in advance: on how many squares of land fire was seen, day by day. By that one, ${x.season} was the ${WORST[x.rank_outcome]} season, and the forecast had put it ${NTH[x.rank_predictor]}.`,
    missWhy: `The test asked that the ${word(m.worst)} worst seasons all land in the forecast's top ${word(m.top)}, so that one miss failed it.`,
    rule: `That level was never reached, not even in ${worst.season}. So the rule would have warned of none of the ${word(nBad)} worst seasons.`,
    ruleNever: `the warning level this study set in advance was never reached, not even in ${worst.season}.`,
    never: "The warning rule this study set in advance never fired.",
    missedSeason: x.season,
    worstSeason: worst.season,
  };
}
// AN-3 said plainly (6 November 2026, the review's FI-15, in place of "no signal both rose reliably ahead of a province's fires
// and dated their start at least a week better than the calendar alone"): how many signals were tried, that none beat the
// calendar by the mark, and by how much the best did. Written for a failed check with no signal passing, and said only while
// every signal has its figure and the best of them did beat the calendar, by less than the mark.
const daysSpoken = (d) => { const n = Math.round(d), h = Math.floor(d);
  if (Math.abs(d - n) <= 0.25) return n === 1 ? "a day" : `${word(n)} days`;
  if (Math.abs(d - h - 0.5) <= 0.25) return h === 0 ? "half a day" : h === 1 ? "a day and a half" : `${word(h)} and a half days`;
  return `${f(d, 1)} days`; };
export function withinPlain(R) {
  const r3 = R("AN-3"), mark = r3?.mark?.dating_days, sig = r3?.signals ?? [];
  if (!(has(r3) && r3.status === "fail" && num(mark) && sig.length && sig.every((s) => s.status !== "pass"))) return "";
  const rows = Object.values(r3.value ?? {}).map((v, i) => ({ name: sig[i]?.name, days: v?.mae_improvement_days })).filter((x) => x.name && num(x.days));
  if (rows.length !== sig.length) return "";
  const best = [...rows].sort((a, b) => b.days - a.days)[0];
  if (!(best && best.days > 0 && best.days < mark)) return "";
  return `Within a season, the study tried ${word(rows.length)} signals to tell a province its fires were about to take off.`
    + ` None beat a simple guess from the calendar (the usual date for that province) by ${daysSaid(mark)}. The best beat it by about ${daysSpoken(best.days)}.`;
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
// PR-2 in steps, while the check passed with the ratio close to a half. Rewritten on 6 November 2026 (the review's FI-1 and
// FI-12): a dry day is a square-day past the dryness mark, never "peat as dry as in 2015"; whole-year counts are always said to
// be whole years, apart from PR-2's window. `line` is the result; `day` the same ratio said as what a square that holds peat had
// on such a day; `noPeat` and `wholeYears` the squares without peat beside them (PR-1's yearly counts, said only while the two
// years' rates there round alike); `longer` why 2026 still came so close to 2015, written for an outcome where the dry
// square-days nearly doubled and the totals came out about level; `apart` the seasons either side of 2015. `firstWorks` is the
// first year of the rewetting records and `to` the fire record's last day, both from the page's records.
export function sameDrynessSteps(R, { firstWorks = null, to = null } = {}) {
  const b = R("PR-2");
  if (!(has(b) && b.status === "pass" && num(b.value) && Math.abs(b.value - 0.5) <= 0.05)) return null;
  const u = b.by_unit?.["all peat"], { yr, base } = yearsOf(b), w = windowOf(b), unproven = unprovenOf(R);
  const rated = u && num(u.rate_2015) && num(u.rate_2026);
  const ds = R("PR-1")?.dry_seasons, rowsOf = (k) => Object.fromEntries((ds?.[k]?.seasons ?? []).map((r) => [r.year, r]));
  const P = rowsOf("peat"), N = rowsOf("non_peat");
  const endSaid = mdSaid(String(to ?? b.data_notes?.snpp?.end ?? "").slice(5)), fromSaid = mdSaid(b.metric?.window?.from), toWin = mdSaid(b.metric?.window?.to);
  const r1 = (v) => f(v, 1), noGap = N[yr] && N[base] && r1(N[yr].rate) === r1(N[base].rate);
  const pair = apartPair(R, yr), before = pair && num(firstWorks) && pair.pre.year < firstWorks ? ", before the dams and wells in these records were built," : "";
  const whole15 = P[base]?.detections;
  return {
    // "for each day", not "on the days": the totals on those days came out about level (`longer`); the ratio is per dry day
    line: `${w ? `From ${w}, for` : "For"} each day a square that holds peat was past that mark, ${yr} had about ${per100(b.value)} percent as many fire detections as ${base}.`,
    day: rated ? `On each day a square that holds peat was that dry, it had about ${int(u.rate_2015)} fire detections on average in ${base}, and about ${int(u.rate_2026)} in ${yr}.` : "",
    noPeat: noGap ? `On the squares without peat there was no such gap: about ${r1(N[base].rate)} fire detections a dry day in both years.` : "",
    wholeYears: noGap && P[base] && P[yr] && endSaid && fromSaid
      ? `Those two are counted over each whole year (${yr} to ${endSaid}), not only from ${fromSaid}. Counted that way, the squares that hold peat had about ${int(P[base].rate)} a dry day in ${base} and about ${int(P[yr].rate)} in ${yr}. These are counts from the record, not a test set in advance.` : "",
    longer: differed(R)
      ? `So why did ${yr} still come so close to ${base}? Because the peat was that dry far more often: nearly twice as many dry days across the squares that hold peat.`
        + ` Fewer fire detections on each dry day, nearly twice as many dry days: the two totals came out about level, ${int(u.detections_2015)} in ${base} and ${int(u.detections_2026)} in ${yr}.`
        + (num(whole15) && whole15 > u.detections_2015 && toWin ? ` And ${base} did not stop on ${toWin}: by the end of that year its count had reached ${int(whole15)}.` : "")
      : "",
    apart: pair && endSaid
      ? `It is one year against one year, and ${base} stands apart. Counted the same way over each whole year (${yr} to ${endSaid}), ${pair.pre.year}${before} had ${per100(pair.pre.share_of_base)} percent of ${base}'s fire detections for each dry day, and ${pair.post.year} had ${per100(pair.post.share_of_base)} percent.`
      : "",
    inShort: `Land that holds peat had about ${per100(b.value)} percent as many fire detections in ${yr} as in ${base} for each day it was past the dryness mark.`
      + ` It is one year against one year${unproven.length ? ", and what made the difference is still open" : ""}.`,
    per100: per100(b.value),
    yr, base, window: w, endSaid,
  };
}
