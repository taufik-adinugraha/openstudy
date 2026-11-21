/**
 * The words of the case's main page, in plain language, beside the site-wide glossary (glossary.js, which ops/glossary
 * manages and this file never edits) and the case's own (glossary_case.js). An entry is shown only when the page uses
 * one of its names; an entry here replaces a shared or case entry of the same term. No definition uses another term
 * that needs defining.
 */
import { CASE_GLOSSARY } from "./glossary_case.js";

const MAIN = {
  "real growth": { term: "real growth", names: ["real growth", "price rises are taken out"], plain: "Growth after price rises are taken out: the change in how much is produced, not in its rupiah value." },
  "base year": { term: "base year", names: ["base year", "2010's prices", "2010 prices"], plain: "The year whose prices are used to value every other year's output. BPS values output at 2010's prices; a 2025 base is being prepared." },
  "chain-linking": { term: "chain-linking", names: ["chain-linking", "chain-linked"], plain: "Measuring each year's growth at the previous year's prices and joining the years together, so the prices used never grow old. The UN's rules recommend it." },
  "seasonal adjustment": { term: "seasonal adjustment", names: ["seasonal adjustment", "adjusted for the seasons", "seasonally adjusted"], plain: "Taking out the regular pattern of the year, such as harvests, Ramadan and the end-of-year rush, so that a quarter can be compared with the one before it." },
  annualised: { term: "annual rate (annualised)", names: ["annual rates", "annualised"], plain: "A quarter's growth stretched to a yearly rate: what growth over a whole year would be if every quarter grew as fast." },
  GDI: { term: "GDI (gross domestic income)", names: ["GDI", "real income"], plain: "What the year's output can buy once the prices Indonesia gets for its exports are set against what it pays for imports. When export prices fall, real income grows more slowly than output." },
  GNI: { term: "GNI (gross national income)", names: ["GNI", "national income"], plain: "Income that Indonesians receive: output, less the profits and interest paid to owners abroad, plus what Indonesians earn from abroad." },
  "statistical discrepancy": { term: "statistical discrepancy", names: ["statistical discrepancy", "discrepancy"], plain: "The gap between GDP added up by industry and GDP added up by spending. BPS publishes it as its own line, so the spending parts plus the gap equal the official total." },
  inventories: { term: "inventories", names: ["inventories"], plain: "Goods made or bought but not yet used or sold: raw materials, unsold products and goods waiting to ship. A rise in stocks counts as spending in GDP." },
  rebasing: { term: "rebasing", names: ["rebasing", "rebased"], plain: "Moving the price year used to measure growth to a newer one. It re-weights the whole history at once, so past growth rates change." },
  "commodity boom": { term: "commodity boom", names: ["commodity boom"], plain: "Years when the prices of the raw materials Indonesia exports, such as coal, palm oil and metals, were unusually high." },
  ICOR: { term: "investment per point of growth (ICOR)", names: ["investment per point of growth", "ICOR"], plain: "How much a country invests, as a share of its output, for each point of growth it gets. More investment per point means each rupiah invested buys less growth." },
  "independent record": { term: "independent record", names: ["independent record", "independent records"], plain: "A count kept by someone other than the statistics office, such as cars sold, electricity delivered or what trading partners say they bought, used as evidence for or against the official figure." },
  PMI: { term: "PMI", names: ["PMI"], plain: "A monthly survey asking factory managers whether orders and output went up or down; above 50 means more said up. Bank Indonesia runs a version of its own, the Prompt Manufacturing Index." },
  "as partners record it": { term: "trade as partners record it", names: ["as partners record it", "partners record"], plain: "Checking a country's exports against what its trading partners record as imports from it. Different customs offices keep the two records, one in each country." },
  tenth: { term: "a tenth of the people", names: ["tenth of the people", "poorest tenth", "richest tenth"], plain: "People ranked by how much they spend and split into ten equal groups, from the poorest tenth to the richest tenth." },
  "labour share": { term: "workers' share of GDP", names: ["workers' share"], plain: "The part of GDP paid to workers as wages and benefits; the rest goes to owners as profit, rent and interest." },
  "poverty line": { term: "poverty line", names: ["poverty line", "poverty lines"], plain: "The spending below which a person counts as poor. BPS sets Indonesia's line from the cost of basic food and other needs; the World Bank's international lines are fixed dollar amounts a day." },
  smelter: { term: "smelter", names: ["smelter", "smelters"], plain: "A plant that heats ore to extract the metal, here nickel. Indonesia's nickel smelters sit in industrial parks, many with their own coal power plants." },
  "middle class": { term: "middle class", names: ["middle class"], plain: "Here, LPEM FEB UI's measure: people whose spending makes it unlikely, less than a 10% chance, that they will fall into poverty or near-poverty." },
  "private demand": { term: "spending at home (private demand)", names: ["private demand", "spending at home"], plain: "What households spend plus what businesses and households invest: the largest part of GDP, and the part most of the other records can see." },
  "first release": { term: "first release", names: ["first release", "first releases", "first estimate"], plain: "The first figure BPS publishes for a quarter, about five weeks after it ends. Later releases may revise it." },
  "heat detection": { term: "heat detection", names: ["heat detection", "heat detections"], plain: "A spot a satellite sees as hotter than the ground around it. Over a smelter park it marks furnaces and power plants as well as any fires." },
  regency: { term: "regency", names: ["regency", "regencies"], plain: "A kabupaten: the level of local government below the province, beside cities (kota). Where this page says \"your district\" it means your regency or city." },
  // Shared entries whose second sentence belongs to another study: said here as this page uses the word. The shared
  // file (glossary.js) is the whole site's and is not edited from this case; an entry here replaces it on these pages.
  GRDP: { term: "GRDP / PDRB", names: ["GRDP", "PDRB"], plain: "Gross regional domestic product (PDRB in Indonesian): the economic output of one province, regency or city. It counts where output is made, not who receives the income. BPS publishes it for provinces every quarter; the regency and city figures used here are yearly." },
  "standard deviation": { term: "standard deviation", names: ["standard deviation"], plain: "The usual distance of values from their average: a measure of spread, not of level. Here it shows how much yearly growth swings: smaller means steadier." },
  coverage: { term: "coverage", names: ["coverage"], plain: "How much of a thing a record or a check reaches: for example, the share of GDP that a check pairs with another record." },
  percentile: { term: "percentile", names: ["percentile"], plain: "The value below which a given share of cases fall. The 90th percentile is the level that only 10% of cases exceed." },
  VIIRS: { term: "VIIRS", names: ["VIIRS"], plain: "An instrument on NASA and NOAA satellites that images the Earth in visible and infrared light: at night it records artificial light, and it detects the heat of fires and furnaces by day and night." },
  composite: { term: "composite", names: ["composite"], plain: "Something assembled from several parts. Here, a year of night-time satellite passes combined into one yearly picture of light." },
  SNA: { term: "SNA (System of National Accounts)", names: ["SNA", "System of National Accounts", "rulebook"], plain: "The UN's rulebook for measuring GDP. The edition in use dates from 2008; a revised one was adopted in 2025." },
  "informal work": { term: "informal work", names: ["informal"], plain: "By BPS's count: people working on their own account, with only temporary or unpaid help, as casual labourers or as unpaid family workers." },
};

const esc = (s) => s.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
const uses = (text, name) => new RegExp(`(?<![A-Za-z])${esc(name)}(?![A-Za-z])`, name === name.toLowerCase() ? "i" : "").test(text);

// Shared entries whose sense is not the page's: "gain" there is a model's gain over another; here it is pay rising.
const NOT_THIS_SENSE = new Set(["gain"]);

/** The case's and this page's terms the text uses, overriding shared entries of the same term, sorted by term. */
export function mainGlossaryFor(text, shared) {
  const mine = Object.values(MAIN).filter((e) => e.names.some((n) => uses(text, n))).map(({ term, plain, names }) => ({ term, plain, names }));
  const caseOnes = Object.entries(CASE_GLOSSARY).filter(([k]) => uses(text, k))
    .filter(([, v]) => !mine.some((m) => m.term.toLowerCase() === v.term.toLowerCase())).map(([k, v]) => ({ ...v, names: [k] }));
  const own = [...mine, ...caseOnes];
  // a shared entry is replaced when its term is one of ours, or one of the names ours go by
  const taken = new Set(own.flatMap((g) => [g.term, ...g.names].map((x) => String(x).toLowerCase())));
  const rest = shared.filter((g) => !taken.has(String(g.term).toLowerCase()) && !NOT_THIS_SENSE.has(String(g.term).toLowerCase()));
  return [...own.map(({ term, plain }) => ({ term, plain })), ...rest].sort((a, b) => a.term.localeCompare(b.term));
}
