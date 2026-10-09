/**
 * This case's own words, in plain language, beside the site-wide glossary (glossary.js, which ops/glossary
 * manages and this file never edits). An entry here with the same key as a shared one replaces it on this
 * case's pages: NO2 is described as the satellite sees it rather than as a ground monitor does, and rank
 * correlation as the checks here use it. Rendered only when the page uses the term.
 */
export const CASE_GLOSSARY = {
  NO2: { term: "NO2 (nitrogen dioxide)", plain: "A gas made when fuel burns hot: in power plants, smelters, engines and fires. A satellite measures how much of it sits in the air above each patch of ground. It lasts only hours, so it stays close to where it was made." },
  TROPOMI: { term: "TROPOMI", plain: "The instrument on the European Sentinel-5P satellite that measures NO2 and other gases, passing over Indonesia once a day. The monthly means used here are processed and published by KNMI's TEMIS service." },
  TEMIS: { term: "TEMIS", plain: "A service of the Royal Netherlands Meteorological Institute (KNMI) that publishes monthly maps of NO2 measured by TROPOMI. Every NO2 value here comes from those maps." },
  "excess NO2": { term: "excess NO2", plain: "How much more NO2 the satellite measured over a source than in a ring of land and sea around it, tens of kilometres out. It shows that a source adds NO2 to the air. It is not a measure of the source's emissions, which also depend on wind, sunlight and how long the gas lasts." },
  "captive power": { term: "captive power (captive coal)", plain: "Power plants built to supply one industrial site, such as a nickel smelter park, rather than the public grid. ESDM's statistics count their capacity; how much they actually generate is not published." },
  "captive coal": { term: "captive power (captive coal)", plain: "Power plants built to supply one industrial site, such as a nickel smelter park, rather than the public grid. ESDM's statistics count their capacity; how much they actually generate is not published." },
  IUPTLS: { term: "IUPTLS", plain: "Izin Usaha Penyediaan Tenaga Listrik untuk Kepentingan Sendiri: the licence to generate electricity for one's own use. Captive plants hold it, and ESDM's statistics list their capacity with the non-PLN plants." },
  "non-PLN": { term: "non-PLN", plain: "Power plants not owned by PLN, the state electricity company: independent producers that sell to PLN, and captive plants that serve their owners' own sites. ESDM's statistics give their capacity separately from PLN's." },
  PLN: { term: "PLN", plain: "Perusahaan Listrik Negara, Indonesia's state electricity company. It runs the public grid and owns many of the plants that serve homes." },
  ESDM: { term: "ESDM", plain: "Kementerian Energi dan Sumber Daya Mineral, Indonesia's Ministry of Energy and Mineral Resources. Its yearly electricity statistics give installed capacity by province, plant type and owner, and the share of households with electricity." },
  pillar: { term: "pillar", plain: "One of the three measures each province gets here: clean power built, fossil burning, and access. Each averages a few indicators, scaled from 0 to 100 across the provinces." },
  "rank correlation": { term: "rank correlation", plain: "Whether two measures put the same things in the same order: 1 means the same order, 0 no relation, and −1 the reverse order. Only the order counts, not the size of the values." },
  "nickel park": { term: "nickel park", plain: "An industrial estate where nickel ore is smelted and refined, usually with its own coal power plants. Those studied here are Morowali (IMIP) and Konawe in Sulawesi, and Weda Bay (IWIP) and Obi in North Maluku." },
  smelter: { term: "smelter", plain: "A plant that extracts metal from ore with heat. Nickel smelters use a great deal of electricity, often from their own coal plants." },
  capacity: { term: "capacity", plain: "How much electricity a plant can produce running flat out, in megawatts (MW). It says nothing about how much the plant actually runs." },
  "electrification ratio": { term: "electrification ratio", plain: "The share of households with electricity, as ESDM reports it for each province." },
  "Climate TRACE": { term: "Climate TRACE", plain: "An open register of large emission sources worldwide. This study uses only where each plant is, its capacity and its owners. Its figures for each plant's output are modelled, not measured, and are not used as evidence here." },
  CREA: { term: "CREA", plain: "The Centre for Research on Energy and Clean Air, an independent research organisation. Its report on NOx hotspots in Indonesia estimated emissions at large sources from the same satellite, by a different method." },
  NOx: { term: "NOx", plain: "Nitrogen oxides: NO2 together with nitric oxide (NO), the form most NO2 is first emitted in. Emission estimates are usually given as NOx." },
  CELIOS: { term: "CELIOS", plain: "The Center of Economic and Law Studies, a research institute in Jakarta. With Greenpeace it publishes readiness scores for each province's energy transition, built from village records." },
  "TZ-SAM": { term: "TZ-SAM", plain: "TransitionZero's Solar Asset Mapper: a public map of solar farms drawn from satellite images. It cannot see panels on rooftops." },
  flaring: { term: "flaring (flared gas)", plain: "Burning off gas at oil and gas fields instead of using or selling it. The World Bank estimates the volume flared at each site from satellite measurements of the flames." },
  exposure: { term: "exposure", plain: "How much a province's economy leans on mining and coal. It is shown beside the three measures and never mixed into them." },
  "principal components": { term: "principal components", plain: "A standard way to find the weights under which several scores vary together most. It was one of the other ways of weighing the three measures that were tested." },
  fingerprint: { term: "fingerprint (freeze)", plain: "A code computed from every file of the analysis and its data. If any file changes, the code changes, so anyone can see whether the rules or the data moved after the checks ran." },
  "coal mine capacity": { term: "coal mine capacity", plain: "How much coal the operating mines in a province can produce in a year, in million tonnes, as Global Energy Monitor's tracker lists it." },
};

// Aliases, not copies: the wording a page actually uses points at one definition, which renders once.
const ALIAS = { smelters: "smelter", "nickel parks": "nickel park", pillars: "pillar", "flared gas": "flaring",
  "gas flared": "flaring", fingerprints: "fingerprint", fingerprinted: "fingerprint", "rank correlations": "rank correlation" };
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
 * keeps its capitals when matched ("PLN" is not "pln" in a class name); a lowercase key matches any case.
 * A shared entry with the same name as a case entry is dropped, so a term is defined once.
 */
export function caseGlossaryFor(text, shared, ...rendered) {
  const hay = `${proseOf(text)} ${stringsOf(rendered).join(" ")}`.replace(/\s+/g, " ");
  const esc = (s) => s.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
  // a key that starts lowercase also matches at the start of a sentence ("Excess NO2 over each park")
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
