/**
 * The fire study's own words, in plain language, beside the site-wide glossary (glossary.js, a copy of shared/glossary.js
 * that ops/glossary manages and this file never edits). Written on 6 November 2026, when the page's word list was found to
 * miss five words the page relies on and to carry three entries written for other studies; "square-day" came with the
 * hopeful fact's new wording the same day.
 *
 * An entry here with the same key or term as a shared one replaces it on this case's pages: VIIRS is described as this
 * study uses it (fire, not night lights), and oil palm and concession are cut to their definitions. DROP names shared
 * entries this page only meets in their everyday sense ("a satellite looks", "replay a map"), so they are not listed.
 * No figure from the study's records is written here: a definition that needs one (the dryness mark) points to the page,
 * which reads it from the record. Rendered only when the page uses the term.
 */
export const CASE_GLOSSARY = {
  "Drought Code": { term: "Drought Code", plain: "A standard gauge of how deep the dryness has reached into the ground, worked out each day from the weather, not measured in the soil itself: the higher the reading, the drier. This study counts a square of land as dry on a day when its reading is at or above a fixed mark, set before the checks ran." },
  "fire detection": { term: "fire detection", plain: "One mark a satellite makes where a patch of ground about 375 metres across is hotter than the ground around it. It is a hot spot, not a whole fire: one large fire makes many marks, and fire under thick smoke, cloud or forest canopy can make none." },
  "square-day": { term: "square-day", plain: "One square of land on one day. Counting square-days adds every square over every day: ten squares that are each dry for three days make thirty dry square-days." },
  "canal block": { term: "canal block", plain: "A small dam across a drainage canal that holds the water in, to keep the peat around it wet." },
  "peat-care village": { term: "peat-care village", plain: "A village that joined the peat agency's programme for villages on peat, to plan its land and watch for fire." },
  "production forest": { term: "state production forest", plain: "State forest that the Forestry Ministry's maps set aside for timber, or for conversion to other uses: permanent, limited and convertible production forest. The public maps do not show which parts are under forest-use permits." },
  VIIRS: { term: "VIIRS", plain: "An instrument on NASA and NOAA weather satellites. This study uses the one on Suomi NPP: passing over Indonesia twice a day, in the early afternoon and the early morning, it marks every patch of ground hotter than the ground around it." },
  "oil palm": { term: "oil palm", plain: "The palm grown for palm oil, in large plantations and on small farms. The maps used here show where it is planted, not who holds the land." },
  concession: { term: "concession", plain: "A licensed area a company may operate in, for palm, timber or mining." },
};

// Aliases, not copies: the wording a page actually uses points at one definition, which renders once.
const ALIAS = { "fire detections": "fire detection", "square-days": "square-day", "canal blocks": "canal block", "peat-care villages": "peat-care village",
  "peat-care programme": "peat-care village", "state production forest": "production forest", "oil-palm": "oil palm",
  concessions: "concession" };
for (const [a, k] of Object.entries(ALIAS)) CASE_GLOSSARY[a] = CASE_GLOSSARY[k];

// Shared entries this page meets only in their everyday sense, by term.
export const DROP = ["a look", "replay"];

// A developer's note or a variable name is not prose a reader meets: code is stripped before matching, as the
// shared glossary does (comments, styles, scripts, brace expressions, tags).
function proseOf(text) {
  let s = String(text)
    .replace(/\{\/\*[\s\S]*?\*\/\}/g, " ")
    .replace(/<script[^>]*>[\s\S]*?<\/script>/gi, " ")
    .replace(/<style[^>]*>[\s\S]*?<\/style>/gi, " ")
    .replace(/<!--[\s\S]*?-->/g, " ")
    .replace(/^[ \t]*\/\/.*$/gm, " ");
  for (let i = 0; i < 3; i++) {
    const next = s.replace(/\{[^{}<>]*\}/g, " ");
    if (next === s) break;
    s = next;
  }
  return s.replace(/<[^>]+>/g, " ").replace(/\s+/g, " ");
}
function stringsOf(x, out = []) {
  if (typeof x === "string") out.push(x);
  else if (Array.isArray(x)) for (const v of x) stringsOf(v, out);
  else if (x && typeof x === "object") for (const v of Object.values(x)) stringsOf(v, out);
  return out;
}

/**
 * The case terms a page uses, beside the shared ones it uses (less DROP), sorted by term. `text` is the page's own source
 * (code is stripped); `rendered` are the strings the page builds from its records. A key with a capital in it keeps its
 * capitals when matched ("Drought Code"); a lowercase key matches any case. A shared entry with the same name as a case
 * entry is dropped, so a term is defined once.
 */
export function caseGlossaryFor(text, shared, ...rendered) {
  const hay = `${proseOf(text)} ${stringsOf(rendered).join(" ")}`.replace(/\s+/g, " ");
  const esc = (s) => s.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
  // a key that starts lowercase also matches at the start of a sentence ("Fire detections from …")
  const has = (k) => {
    const ci = k === k.toLowerCase();
    const body = !ci && /^[a-z]/.test(k) ? `[${k[0]}${k[0].toUpperCase()}]${esc(k.slice(1))}` : esc(k);
    return new RegExp(`(?<![A-Za-z0-9])${body}(?![A-Za-z0-9])`, ci ? "i" : "").test(hay);
  };
  const seen = new Set();
  const mine = [];
  for (const [k, v] of Object.entries(CASE_GLOSSARY)) {
    if (has(k) && !seen.has(v.term)) { seen.add(v.term); mine.push(v); }
  }
  const over = new Set([...Object.keys(CASE_GLOSSARY).map((k) => k.toLowerCase()), ...DROP]);
  for (const v of Object.values(CASE_GLOSSARY)) over.add(v.term.toLowerCase());
  const rest = shared.filter((g) => !over.has(String(g.term).toLowerCase()) && !over.has(String(g.term).split(" ")[0].toLowerCase()));
  return [...mine, ...rest].sort((a, b) => a.term.localeCompare(b.term));
}
