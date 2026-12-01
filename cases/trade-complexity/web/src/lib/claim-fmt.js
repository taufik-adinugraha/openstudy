// How a claim's figure and the record beside it are said, for the claims chapter and its cards. Every value is read
// from data/revamp/claims.json (the claims record, through the export); nothing here is typed or judged.
import { f, int, pct } from "./fmt-page.js";

export const MATCH = "matches the records";
const esc = (s) => String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");
export const usd = (v, d = 1) => (Math.abs(v) >= 1e9 ? `US$${f(v / 1e9, d)} billion` : Math.abs(v) >= 1e6 ? `US$${f(v / 1e6, 1)} million` : `US$${int(v)}`);
const QUAL = { "more than": "more than ", "at least": "at least ", about: "about " };
const when = (g) => (g.year ? ` for ${g.year}` : g.years?.length > 1 ? ` a year, for ${g.years[0]}–${g.years[g.years.length - 1]}` : "");
// the claim's figure in words: a floor stays a floor ("more than US$30.0 billion"), a range is left to the quote
export function figSaid(g) {
  if (g.unit === "times") return `${g.value} times`;
  if (g.qualifier === "range") return `a range${when(g)}`;
  // the figure as the claim writes it (9.73 stays 9.73), in its own unit
  if (g.usd != null) return `${QUAL[g.qualifier] ?? ""}${g.currency === "USD" && g.value != null && g.unit ? `US$${g.value} ${g.unit}` : usd(g.usd)}${when(g)}`;
  if (g.currency === "IDR" && g.value != null) return `${QUAL[g.qualifier] ?? ""}Rp${int(g.value)} ${g.unit}${when(g)}`;
  return "";
}
export const countSaid = (k) => `<b>${esc(usd(k.value_usd, 2))}</b> ${esc(k.name)}${k.year ? `, ${k.year}` : ""}`;
export const countShort = (k) => `${usd(k.value_usd, 2).replace(" billion", " bn")} (${k.name}${k.year ? `, ${k.year}` : ""})`;
// the count a match was made on, and what that count holds (the claims rule as widened on 1 December 2026); the same
// words for every claim, whoever made it
export const matchedSaid = (g) => (g.matched_by ? `Matches BPS's count of ${g.matched_by.name}${g.matched_by.year ? ` for ${g.matched_by.year}` : ""}${g.matched_by.value_usd != null ? `, ${usd(g.matched_by.value_usd, 2)}` : ""}${g.matched_by.holds ? `. That count holds ${String(g.matched_by.holds).replace(/\.$/, "")}` : ""}.` : "");
const span = (m) => (m.year ? `, ${m.year}` : m.years?.length > 1 ? `, average of ${m.years[0]}–${m.years[m.years.length - 1]}` : "");
export const matchedShort = (g) => (g.matched_by ? `${g.matched_by.value_usd != null ? `${usd(g.matched_by.value_usd, 2).replace(" billion", " bn")}: ` : ""}BPS's total for ${g.matched_by.name}${span(g.matched_by)}${g.matched_by.holds ? ` (${g.matched_by.holds})` : ""}` : "");
// a ratio claim's record: the ratio made again on the count it matched, or a plain line when none matched
export function ratioShort(g) {
  const r = g.ratio, m = g.matched_by, hit = m && r.recomputed.find((k) => k.name === m.name && k.value != null);
  return hit ? `${f(hit.value, 1)} times, ${r.start_year} to ${r.end_year}, on BPS's total for ${m.name}${m.holds ? ` (${m.holds})` : ""}` : (() => { const k = r.recomputed.find((x) => x.value != null); return k ? `${f(k.value, 1)} times, ${r.start_year} to ${r.end_year}, on ${k.name}` : `${r.start_year} to ${r.end_year}, made again from BPS's counts`; })();
}
// a record set beside a claim, by its unit
export function besideSaid(b) {
  const v = b.value, u = b.unit;
  const val = u === "US$" ? usd(v, 2) : u === "share" ? pct(100 * v, 1) : u === "tonnes" ? `${f(v / 1e6, 2)} million tonnes` : u === "people" ? int(v)
    : u === "times" ? `${f(v, 1)} times` : u === "US$ per tonne" ? `US$${int(v)} a tonne` : `${f(v, 1)} ${u ?? ""}`;
  return `<b>${esc(val)}</b> ${esc(b.name)}${b.year && !String(b.name).includes(String(b.year)) ? `, ${b.year}` : ""}${b.src ? ` <span class="cite">${esc(b.src)}</span>` : ""}`;
}
// who wrote the sentence that holds a figure: the speaker, or the outlet or release that is named
// (a sentence written by an outlet or a release is given to that outlet or release, never to the official)
const up = (x) => (/^(the|a) /.test(x) ? x[0].toUpperCase() + x.slice(1) : x);   // a name such as detikFinance keeps its own spelling
const own = (c) => /\(release\)/.test(c.who);   // the entry is the release itself: nothing is reported through another
export const whoSaid = (c, g) => (g.by && !own(c) ?`${up(g.by)}, reporting ${c.who}` : `${c.who}${c.reported_by ? ` (as reported by ${c.reported_by})` : ""}`);
export const whoParts = (c, g) => (g.by && !own(c) ?{ b: up(g.by), rest: `, reporting ${c.who}` } : { b: c.who, rest: c.reported_by ? ` (as reported by ${c.reported_by})` : "" });
const t = (s) => { const m = String(s ?? "").match(/(\d{1,2})? ?([A-Z][a-z]+) (\d{4})/); return m ? Date.parse(`${m[1] ?? 1} ${m[2]} ${m[3]}`) || 0 : 0; };
export const byDate = (a, b) => t(a.date) - t(b.date);
