/**
 * This case's own words, in plain language, beside the site-wide glossary (glossary.js, which
 * ops/glossary manages and this file never edits). An entry here with the same key as a shared one
 * replaces it on this case's pages: BPS and Susenas are described neutrally, as what is checked and
 * what it is checked against, and R² as this case uses it. Rendered only when the page uses the term.
 */
export const CASE_GLOSSARY = {
  BPS: { term: "BPS", plain: "Badan Pusat Statistik, Statistics Indonesia, the national statistics agency. It publishes the official growth figures checked here, and also most of the evidence they are checked against, from other surveys and records." },
  Susenas: { term: "Susenas", plain: "Indonesia's national household survey, run by BPS. Here it gives average spending per person in each province, asked each March." },
  "R²": { term: "R² (r-squared)", plain: "How much of the ups and downs in one series a fitted line explains, from 0 (none) to 1 (all). Here, a low value means the evidence barely followed the official figure even in the years the line was fitted on." },
  "percentage point": { term: "percentage point", plain: "The difference between two percentages. Growth of 5% against 4% is a gap of one percentage point (one point)." },
  "pass mark": { term: "pass mark (margin)", plain: "How far the official figure may sit from what the evidence implies and still count as agreeing. Each one was fixed before any comparison was made." },
  "value added": { term: "value added", plain: "What a sector produces minus what it buys from other sectors. GDP is the sum of every sector's value added." },
  "national accounts": { term: "national accounts", plain: "The official system of figures that includes GDP, how it splits by sector and by spending, and how each part grows." },
  indicator: { term: "indicator", plain: "A measure of activity collected separately from GDP, such as tonnes of cargo or electricity sold, used here as evidence of how a sector moved." },
  fingerprint: { term: "fingerprint (freeze)", plain: "A code computed from every file of the analysis and data. If any file changes, the code changes, so anyone can see whether the rules or data moved after the checks ran." },
  provisional: { term: "provisional", plain: "A figure BPS has published but may still revise (angka sementara)." },
  "fitted years": { term: "fitted years", plain: "The years used to work out how the official figure usually moves with its evidence. The check then looks at later years." },
  "year on year": { term: "year on year", plain: "Growth compared with the same quarter, or the same year, twelve months earlier. It is how BPS reports growth, and it removes the usual seasons." },
  CIF: { term: "CIF and FOB", plain: "Two ways to value the same goods. An importer usually records the price including freight and insurance (CIF); an exporter records it at its own border (FOB)." },
  "UN Comtrade": { term: "UN Comtrade", plain: "The United Nations' database of each country's own customs records of what it imported and exported." },
  "IMF PortWatch": { term: "IMF PortWatch", plain: "An International Monetary Fund service that counts ships calling at ports, and estimates their cargo, from the position signals ships broadcast." },
  Grasberg: { term: "Grasberg", plain: "A very large copper and gold mine in Papua. Its output is a large part of Indonesia's metal-ore mining." },
  "weak test": { term: "weak test", plain: "A check that could not have found much: its evidence barely followed the official figure even in the years it was fitted on, or its pass mark was very wide." },
  "Newey-West": { term: "Newey-West", plain: "A standard way of measuring how uncertain an average is when neighbouring quarters or years are alike, which ordinary formulas would treat as independent." },
};

/** The case terms a text uses (word-boundary match on the term's key), overriding shared entries. */
export function caseGlossaryFor(text, shared) {
  const esc = (s) => s.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
  const has = (k) => new RegExp(`(?<![A-Za-z])${esc(k)}(?![A-Za-z])`, "i").test(text);
  const mine = Object.entries(CASE_GLOSSARY).filter(([k]) => has(k)).map(([, v]) => v);
  const over = new Set(Object.keys(CASE_GLOSSARY).map((k) => k.toLowerCase()));
  const rest = shared.filter((g) => !over.has(String(g.term).toLowerCase()) && !over.has(String(g.term).split(" ")[0].toLowerCase()));
  return [...mine, ...rest].sort((a, b) => a.term.localeCompare(b.term));
}
