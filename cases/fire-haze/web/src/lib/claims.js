// What the page may say about each result, written on 22 October 2026 from the claim table in spec/revamp-2026-10.md,
// before any check had run. A result comes from results.json as { status: "pass" | "fail" | "inconclusive", value, lo, hi,
// ... } under its check's id. With no result, a function returns "" (or an empty list) and the page says nothing in its
// place. Wording may be made plainer later; what a result allows may not change.
//
// Each question also has a list form (…Parts: [{ id, text }]), so the page can show the direct answer first. Added on
// 28 October 2026, after the results: openingAnswer (the opening restates sentences below, nothing more) and, for
// question 3, a sentence for when neither link of the chain failed (AN-4a and AN-4b both passed).
import { pc, int, f } from "./fmt.js";

// only an outcome the spec defines is said; a check that could not run says nothing (pipeline/revamp_results.py leaves it out)
const has = (r) => r && ["pass", "fail", "inconclusive"].includes(r.status);
const per100 = (v) => int(v * 100);
const joined = (parts) => parts.map((p) => p.text).join(" ");

// Question 1: can it be stopped? Same dryness, fewer fires (PR-1), and 2026 against 2015 (PR-2).
export function sameDrynessParts(R) {
  const a = R("PR-1"), b = R("PR-2");
  const out = [];
  if (has(a)) {
    if (a.status === "pass") out.push({ id: "PR-1", text: `At the same dryness, peat burned less after 2015 than before: for every 100 fire detections the earlier years would lead you to expect, there were about ${per100(a.value)}.` });
    else if (a.status === "inconclusive") out.push({ id: "PR-1", text: "There are too few seasons on record to tell whether, at the same dryness, peat burns less than it did before 2016." });
    else out.push({ id: "PR-1", text: `At the same dryness, there is no clear drop: for every 100 fire detections the earlier years would lead you to expect, there were about ${per100(a.value)}.` });
  }
  if (has(b)) {
    if (b.status === "pass") out.push({ id: "PR-2", text: `In 2026, peat at the same dryness had about ${per100(b.value)} detections for every 100 in 2015: clearly fewer.` });
    else out.push({ id: "PR-2", text: `In 2026, peat at the same dryness had about ${per100(b.value)} detections for every 100 in 2015, not a clear drop.` });
  }
  return out;
}
export const sameDryness = (R) => joined(sameDrynessParts(R));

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
    } else out.push({ id: "PR-3", text: "Places near the dams and wells did not clearly burn less in 2019 than similar drained peat without them." });
  }
  if (has(v)) {
    if (v.status === "pass") out.push({ id: "PR-5", text: `Peat-care villages had about ${pc(1 - v.value)} fewer fire detections after they joined, in the dry years, than similar villages.` });
    else out.push({ id: "PR-5", text: "Peat-care villages did not clearly have fewer fires after they joined than similar villages." });
  }
  if (has(o)) {
    if (o.status === "pass") out.push({ id: "PR-4", text: "Fires now take longer to take off after the ground dries out than they did in 2015." });
    else out.push({ id: "PR-4", text: "Fires take off about as quickly after the ground dries out as they did in 2015." });
  }
  return out;
}
export const whatWorks = (R) => joined(whatWorksParts(R));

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
      sentences.push(`Yet at the same dryness, peat had about ${per100(b.value)} fire detections for every 100 in 2015${slower}.`);
      short = Math.abs(b.value - 0.5) <= 0.05 ? "Yet at the same dryness, peat had about half as many fire detections as in 2015."
        : `Yet at the same dryness, peat had about ${per100(b.value)} fire detections for every 100 in 2015.`;
      const unproven = [has(w) && w.status !== "pass" ? "the dams and wells built to keep peat wet" : null,
        has(v) && v.status !== "pass" ? "the peat-care villages" : null].filter(Boolean);
      if (unproven.length) sentences.push(`This study could not show that ${unproven.join(", or ")}${unproven.length > 1 ? "," : ""} were the reason.`);
    } else sentences.push(`At the same dryness, peat had about ${per100(b.value)} fire detections for every 100 in 2015, not a clear drop${slower}.`);
  }
  return { short, sentences };
}

// What gives hope, said at the close: only results that passed, as their own sentences above allow (PR-2, PR-4, AN-4a),
// never a failed one turned round. `since` and `seasons` describe the forecast record AN-4a was scored on.
export function hope(R) {
  const b = R("PR-2"), o = R("PR-4"), a = R("AN-4a");
  const out = [];
  if (has(b) && b.status === "pass") out.push(`In 2026, the same dryness brought fewer fire detections than in 2015: peat as dry as then had about ${per100(b.value)} for every 100${has(o) && o.status === "pass" ? ", and fires took longer to take off once the ground dried out" : ""}.`);
  if (has(a) && a.status === "pass") {
    const n = a.by_start_month?.peat_belt?.["6"]?.n_seasons, y0 = Math.min(...(a.per_season ?? []).map((s) => s.season));
    out.push(`${out.length ? "And drought" : "Drought"} can be seen coming months ahead: forecasts issued in June told the drier seasons from the wetter ones${n && isFinite(y0) ? `, over ${int(n)} seasons since ${y0}` : ""}.`);
  }
  return out.join(" ");
}

// Question 3: seen months ahead? Ranking the season (AN-1), the warning rule (AN-2), the lead within a season (AN-3),
// and which link failed (AN-4a forecast to drought, AN-4b drought to fire).
export function seenAheadParts(R) {
  const r1 = R("AN-1"), r2 = R("AN-2"), r3 = R("AN-3"), a = R("AN-4a"), b = R("AN-4b");
  const out = [];
  if (has(r1) && has(r2)) {
    if (r1.status === "pass" && r2.status === "pass") out.push({ id: "AN-1", text: `Forecasts issued by 1 July ranked the coming seasons well, and a fixed rule warned of ${r2.caught} of the ${r2.bad} worst seasons with ${r2.false_alarms === 0 ? "no false alarm" : `${r2.false_alarms} false alarm${r2.false_alarms > 1 ? "s" : ""}`}.` });
    else {
      out.push({ id: "AN-1", text: r1.status === "pass"
        ? "Forecasts issued by 1 July ranked the coming seasons well, but the warning rule set in advance missed bad seasons or raised false alarms too often to act on."
        : "Forecasts issued months ahead could not reliably tell a bad season from an ordinary one." });
      // name the link that failed; "saw the drought coming" only when AN-4a passed
      const fa = has(a) && a.status === "fail", fb = has(b) && b.status === "fail";
      if (fa && fb) out.push({ id: "AN-4", text: "The forecasts missed how dry the ground would get, and how dry it got did not reliably match how much burned." });
      else if (fa) out.push({ id: "AN-4", text: "The forecasts missed how dry the ground would get." });
      else if (fb) out.push({ id: "AN-4", text: `${has(a) && a.status === "pass" ? "The forecasts saw the drought coming, but how" : "How"} dry it got did not reliably match how much burned.` });
      // added 28 October 2026: neither link failed, so the page says that both held
      else if (has(a) && has(b)) out.push({ id: "AN-4", text: "Yet each step held up on its own: issued in June, the forecasts told the drier seasons from the wetter ones, and how dry the ground got matched how much burned, season by season." });
    }
  }
  if (has(r3)) {
    const ok = (r3.signals ?? []).filter((s) => s.status === "pass");
    if (ok.length) out.push({ id: "AN-3", text: `Within a season, ${ok.map((s) => `${s.name} rose about ${int(s.median_lead_days)} days`).join(", and ")} before a province's fires took off.` });
    else out.push({ id: "AN-3", text: "Within a season, no signal gave a reliable warning before a province's fires took off." });
  }
  return out;
}
export const seenAhead = (R) => joined(seenAheadParts(R));

// Question 4: pinpointing. Before (PP-1), during (PP-2), where fires start (PP-3), after (PP-4a, PP-4b).
export function pinpointParts(R) {
  const p1 = R("PP-1"), p2 = R("PP-2"), p3 = R("PP-3"), p4a = R("PP-4a"), p4b = R("PP-4b");
  const out = [];
  if (has(p1)) out.push({ id: "PP-1", text: p1.status === "pass" ? "A finer risk map, about one kilometre across, caught more of the next day's fires than the coarse one, in every season it had never seen."
    : "A finer risk map, about one kilometre across, did not reliably beat the coarse one." });
  if (has(p2)) out.push({ id: "PP-2", text: p2.status === "pass" ? `A weather satellite that looks every ten minutes saw ${pc(p2.share_first)} of new fires first, typically about ${f(p2.median_lead_h, 0)} hours earlier.`
    : "The ten-minute weather satellite did not reliably see new fires earlier." });
  if (has(p3)) out.push({ id: "PP-3", text: p3.status === "pass" ? `Fires that burned peat started within a kilometre of a canal or road about ${f(p3.value, 1)} times as often as the land there would suggest.`
    : "Fires that burned peat were not clearly drawn to canals and roads." });
  if (has(p4a)) out.push({ id: "PP-4a", text: p4a.status === "pass" ? `${pc(p4a.value)} of the land that burned in 2019 lay within a kilometre of a satellite fire detection.`
    : `Only ${pc(p4a.value)} of the land that burned in 2019 lay within a kilometre of a satellite fire detection: the twice-daily satellites miss a real part of the burning.` });
  if (has(p4b)) out.push({ id: "PP-4b", text: p4b.status === "pass" ? "Two independent methods agree on where fires started, to about a kilometre."
    : "Two independent methods often disagree on where a fire started." });
  return out;
}
export const pinpoint = (R) => joined(pinpointParts(R));

// Question 5: recovery, only after its gates (RE-G1, RE-G2) pass. A gate that failed is said, and then nothing is claimed.
export function recovery(R) {
  const g1 = R("RE-G1"), g2 = R("RE-G2");
  const none = "So this page draws no conclusions of its own about recovery; what it says about recovery is other researchers' work.";
  if (has(g1) && g1.status !== "pass") return `Before measuring recovery, the study checked whether its maps reproduce a published count of burned land. They did not match closely enough. ${none}`;
  if (has(g2) && g2.status !== "pass") {
    const k = g2.islands?.Kalimantan, s = g2.islands?.Sumatra;
    const nums = k && s ? `: on Kalimantan's peat they put about ${int(k.fri_years)} years between fires, against the published ${int(k.published_fri_years)} (on Sumatra's, ${int(s.fri_years)} against ${int(s.published_fri_years)})` : "";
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
