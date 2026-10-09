/**
 * This case's own words, in plain language, beside the site-wide glossary (glossary.js, which ops/glossary
 * manages and this file never edits). An entry here with the same key as a shared one replaces it on this
 * case's pages: Podes and the regency are described as this index uses them, and rank correlation as its checks
 * read it. Rendered only when the page uses the term.
 */
export const CASE_GLOSSARY = {
  Podes: { term: "Podes (the village census)", plain: "Potensi Desa, BPS's census of every village in Indonesia: a full round three times a decade, as in 2021 and 2024, with update rounds in between such as 2025. It records what each village has, from street lighting and training centres to how its people earn a living. BPS prints the results by regency in a free book for each province; this index reads those books, not the village records themselves." },
  desa: { term: "desa", plain: "A self-governing village with an elected head, a village council and its own budget, funded mostly by the national village fund (Dana Desa) and its regency. Desa is a status in law, not a word for rural: most desa are rural, but some lie in towns, and all of Kota Banda Aceh's villages are desa. Local names include nagari (West Sumatra), gampong (Aceh), kampung (Papua) and kalurahan (DI Yogyakarta, where kalurahan are desa, not kelurahan). Most of Indonesia's villages are desa." },
  kelurahan: { term: "kelurahan", plain: "An administrative village, mostly in towns and cities: part of the city or regency administration, headed by a civil servant (the lurah) appointed by the mayor or regent, with no budget of its own beyond what the city or regency allots it. Measures that count desa only do not apply to it." },
  regency: { term: "regency and city (kabupaten and kota)", plain: "The level of local government below a province. A regency (kabupaten) is mostly rural; a city (kota) is urban. Outside Jakarta both have an elected head and their own budget; Jakarta's five cities and Kepulauan Seribu are administrative units of the province, with an appointed head and no budget of their own. All are scored here." },
  "audit opinion": { term: "audit opinion (WTP)", plain: "BPK, Indonesia's Audit Board, gives every regional government's yearly accounts an opinion. The cleanest is WTP (wajar tanpa pengecualian, unqualified): the accounts are fair in all material respects. A qualified opinion (WDP) or a disclaimer (TMP) says the accounts could not be fully confirmed; it is not a finding of corruption. An opinion says the books are in order, not that money was well spent." },
  "KKP-E": { term: "KKP-E (food and energy security credit)", plain: "Kredit Ketahanan Pangan dan Energi: an interest-subsidised government credit for farmers, livestock keepers and growers of biofuel crops, stopped from the 2016 budget year, when it was folded into the People's Business Credit (KUR) for agriculture. The census still asks whether residents received it in the past year, so answers since then more likely mean old loans or other credit reported under this name." },
  "PJU-TS": { term: "PJU-TS (government solar street lights)", plain: "Penerangan Jalan Umum Tenaga Surya: solar-powered street lights installed by the energy ministry, ESDM, a central-government programme. Units are allocated by the ministry, many on proposals from members of parliament and from local governments, for places without PLN power or to cut lighting bills, so the counts show where the programme went, not what a regency or its villages chose. This index counts them by regency and divides by the number of villages; it never shows where a light stands." },
  "Indeks Desa": { term: "Indeks Desa (the village index)", plain: "The Ministry of Villages' yearly survey of every desa. A village team answers the questions; the answers are turned into a score from 1 to 5 item by item, then checked by the kecamatan and the regency. Street lighting and electricity service are among the items: the top electricity score needs more than half of a desa's homes to have power. It is a different source from BPS's census, and one check compares the two." },
  "rank correlation": { term: "rank correlation (Spearman's ρ)", plain: "Whether two lists put the same places in the same order: 1 means the same order, 0 no relation, and −1 the reverse order. Only the order counts, not the size of the values." },
  ETRI: { term: "ETRI (CELIOS's Energy Transition Readiness Index)", plain: "A readiness index by CELIOS, the Center of Economic and Law Studies in Jakarta, built from BPS's village microdata with its own weights; the 2026 edition is with Greenpeace. This index has the same aim but uses only free published tables, so the two are compared by the order they give, never by their scores." },
  CELIOS: { term: "CELIOS", plain: "The Center of Economic and Law Studies, a research institute in Jakarta. It publishes the Energy Transition Readiness Index (ETRI) for provinces and regencies." },
  part: { term: "part (of readiness)", plain: "One of the three things each regency gets a score on: clean-energy initiatives, economic resilience and government capacity. Each part averages a few measures, and the parts are always shown side by side, never added up." },
  score: { term: "score (0 to 100)", plain: "Where a regency stands on one measure or part among all regencies in both census years: 0 at or below the low cap, 100 at or above the high cap. It places a regency among the others; it is not a grade." },
  capped: { term: "cap (capped)", plain: "Before scaling, a value beyond a low or a high percentile of all regencies' values, pooled over both census years, is set to that percentile: the low cap and the high cap. A few extreme regencies then do not squeeze everyone else into a narrow band. The page states which percentiles." },
  percentile: { term: "percentile", plain: "The value below which a given share of regencies fall: the 95th percentile is higher than 95 in every 100 regencies' values." },
  "top fifth": { term: "high on one part, low on another", plain: "In the top fifth of all scored regencies on one part and in the bottom half on another. A count of these was added after the checks, to help read them: shown, not tested. Half of all regencies are in the bottom half of each part by construction, so low here means low among the others, not a failing." },
  "principal component": { term: "principal component", plain: "A standard statistical way to choose weights for combining several measures, from how they vary together. It was one of the other ways of weighing the parts that check 3 tried." },
  fingerprint: { term: "fingerprint", plain: "A code computed from every file of the analysis and its data. If any file changes, the code changes, so anyone can see whether the rules or the data moved after the checks ran." },
  "shown, not tested": { term: "shown, not tested", plain: "A figure added after the checks had run, to help read their results. No check or pass mark was set for it in advance, so it shows a pattern without testing it." },
  "energy transition": { term: "energy transition", plain: "The shift from coal, oil and gas to clean energy such as solar, wind and water power, in how electricity is made and used." },
  "corruption incident": { term: "corruption incident (in the census)", plain: "BPS's village census asks whether an incident of each kind of crime, corruption among them, happened in the village in the past year. The answer is the village's own report; it is not a prosecution or a court finding, and it does not name who was involved. Almost every regency reports none, so one report moves a regency's measure a long way." },
  coverage: { term: "coverage", plain: "Which regencies and cities have data for a census year or a measure. A regency without a readable census book for a year has no score for it, even on measures that come from other sources." },
  BPS: { term: "BPS", plain: "Badan Pusat Statistik, Statistics Indonesia: the government's statistics agency. It runs the village census and publishes regional statistics through its web API." },
  BPK: { term: "BPK", plain: "Badan Pemeriksa Keuangan, Indonesia's Audit Board. It audits the accounts of every regional government each year." },
  ESDM: { term: "ESDM", plain: "Kementerian Energi dan Sumber Daya Mineral, Indonesia's Ministry of Energy and Mineral Resources." },
  Kemendesa: { term: "Kemendesa", plain: "Kementerian Desa dan Pembangunan Daerah Tertinggal, Indonesia's Ministry of Villages and Development of Disadvantaged Regions. It runs the Indeks Desa survey." },
  kecamatan: { term: "kecamatan", plain: "An administrative district of a regency, headed by an appointed camat, with no council or budget of its own." },
  "UPT/SPT": { term: "UPT/SPT (transmigration units)", plain: "Settlements of the government's transmigration programme that are not yet villages; the census counts them beside desa." },
  PMK: { term: "PMK", plain: "Peraturan Menteri Keuangan, a regulation of the Minister of Finance." },
  LTSHE: { term: "LTSHE", plain: "Lampu Tenaga Surya Hemat Energi: solar-lamp kits given to households without grid power." },
  SKTM: { term: "SKTM", plain: "Surat Keterangan Tidak Mampu: a letter from the village certifying that a household is poor, used to claim free services." },
  "COD-AB": { term: "COD-AB", plain: "Common operational datasets of administrative boundaries, published on the UN's Humanitarian Data Exchange (HDX): here, Indonesia's regency and province outlines from BPS and the national mapping agency, BIG." },
  "renewable energy": { term: "renewable energy (in a village)", plain: "In BPS's 2025 update round, a village counts if it reported any activity using new or renewable energy in the past year (solar, wind, micro-hydro, biogas, biomass, tidal or ocean-current power), one of the climate activities the census asks about. It says nothing about how much, or who uses it: a single solar street light can count, and in some regencies every village answered yes." },
};

// Aliases, not copies: the wording a page actually uses points at one definition, which renders once.
const ALIAS = { PODES: "Podes", "village census": "Podes", "Potensi Desa": "Podes", regencies: "regency", kabupaten: "regency",
  WTP: "audit opinion", "audit opinions": "audit opinion", "clean audit opinions": "audit opinion", "rank correlations": "rank correlation",
  "Spearman": "rank correlation", parts: "part", scores: "score", caps: "capped", percentiles: "percentile",
  "bottom half": "top fifth", "principal components": "principal component", fingerprints: "fingerprint", fingerprinted: "fingerprint",
  "solar street lights": "PJU-TS", "Indeks Desa's": "Indeks Desa", "renewable use": "renewable energy",
  cap: "capped", "high on one part": "top fifth", "corruption incidents": "corruption incident", "Ministry of Villages": "Kemendesa" };
for (const [a, k] of Object.entries(ALIAS)) CASE_GLOSSARY[a] = CASE_GLOSSARY[k];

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
 * The case terms a page uses, beside the shared ones it uses, sorted by term. `text` is the page's own source
 * (code is stripped); `rendered` are the records whose strings the page prints. A key with a capital in it
 * keeps its capitals when matched ("BPS" is not "bps" in a class name); a lowercase key matches any case.
 * A shared entry with the same name as a case entry is dropped, so a term is defined once.
 */
export function caseGlossaryFor(text, shared, ...rendered) {
  const hay = `${proseOf(text)} ${stringsOf(rendered).join(" ")}`.replace(/\s+/g, " ");
  const esc = (s) => s.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
  // a key that starts lowercase also matches at the start of a sentence ("Desa with an up-to-date …")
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
  const over = new Set(Object.keys(CASE_GLOSSARY).map((k) => k.toLowerCase()));
  for (const v of Object.values(CASE_GLOSSARY)) over.add(v.term.toLowerCase());
  const rest = shared.filter((g) => !over.has(String(g.term).toLowerCase()) && !over.has(String(g.term).split(" ")[0].toLowerCase()));
  return [...mine, ...rest].sort((a, b) => a.term.localeCompare(b.term));
}
