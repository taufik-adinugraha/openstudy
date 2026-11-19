/**
 * The words of the case's main page, in plain language, beside the site-wide glossary (glossary.js, which ops/glossary
 * manages and this file never edits). An entry is shown only when the page uses one of its names; an entry here replaces
 * a shared entry of the same term. No definition uses another term that needs defining.
 */
const MAIN = {
  "relative index": { term: "relative index (NOAA's official index)", names: ["relative index", "official index", "official relative index"], plain: "Niño 3.4's warmth minus the warming of the whole tropical ocean, so that oceans warming everywhere at once is not counted as El Niño. It is now NOAA's official El Niño index." },
  "traditional index": { term: "traditional index", names: ["traditional index", "traditional weekly", "traditional measure"], plain: "Niño 3.4's warmth against its own normal, the way El Niño used to be measured. Because it still contains the general warming of the oceans, it now reads higher than the relative index." },
  "Indian Ocean Dipole": { term: "Indian Ocean Dipole", names: ["Indian Ocean Dipole", "Dipole"], plain: "The difference in sea temperature between the western and the eastern Indian Ocean. In a positive Dipole the sea off Sumatra and Java is cooler than usual, and Indonesia tends to be drier." },
  "Walker circulation": { term: "Walker circulation", names: ["Walker circulation"], plain: "The great loop of air along the equator: rising and raining over Indonesia and the warm western Pacific, sinking dry over the cool eastern Pacific. El Niño weakens it." },
  onset: { term: "start of the rains (monsoon onset)", names: ["onset", "start of the rains", "rains begin", "rains began"], plain: "The day the rainy season begins, dated by BMKG's rule on ten-day rain totals (chapter 2 gives it), so that one early storm does not count. Planting waits for it." },
  ZOM: { term: "season zone (ZOM)", names: ["season zone", "season zones", "ZOM"], plain: "An area BMKG treats as having one rainy season and one dry season. A zone is not a regency: one zone can cover several regencies, and one regency several zones." },
  "crop year": { term: "crop year", names: ["crop year"], plain: "October to September: from the planting of the main crop as the rains begin to the end of the dry-season crop." },
  grain: { term: "grain (dry unhusked rice)", names: ["tonnes of grain", "million tonnes of grain"], plain: "Rice still in its husk, dried: the unit BPS counts production in (gabah kering giling). Milling it leaves a little over half its weight as rice." },
  scenario: { term: "scenario", names: ["scenario", "scenarios"], plain: "Arithmetic of the form \"if this season repeats that one\", not a forecast. It shows a size, not a likelihood." },
  Bulog: { term: "Bulog", names: ["Bulog"], plain: "The state food logistics company. It buys rice from farmers and mills, holds the government's reserve, and sells it at capped prices when prices rise." },
  "government rice reserve": { term: "government rice reserve", names: ["government rice reserve", "government's rice reserve", "government reserve"], plain: "The rice the government owns and Bulog stores, to release when prices rise or harvests fail (cadangan beras pemerintah). It is smaller than the national stock, which also counts rice held by households and traders." },
  "mill-gate price": { term: "mill-gate price", names: ["mill-gate", "at the mill"], plain: "The price of milled rice as it leaves the mill, before traders and shops add their margins." },
  "wholesale price": { term: "wholesale price", names: ["wholesale"], plain: "The price at which traders sell rice in bulk to shops and other traders." },
  "retail ceiling": { term: "retail ceiling (HET)", names: ["retail ceiling", "ceiling price", "ceiling"], plain: "The highest price at which shops may sell rice, set by the National Food Agency for each region." },
  "floor price": { term: "floor price (HPP)", names: ["floor price"], plain: "The price at which Bulog must buy unhusked rice from farmers, which keeps farm prices from falling below it." },
  "terms of trade": { term: "farmers' terms of trade (NTP)", names: ["terms of trade"], plain: "BPS's index of the prices farmers receive divided by the prices they pay, set to 100 in 2018. Above 100, their prices have risen faster than their costs since then. It measures prices, not how much a farmer had to sell." },
  "net buyer": { term: "net buyer", names: ["net buyer", "net buyers", "eat more rice than they grow"], plain: "A household that eats more rice than it grows over a year, even if it farms some, so it has to buy the rest. A higher rice price hurts it." },
  "rain-fed": { term: "rain-fed rice field", names: ["rain-fed"], plain: "A rice field with no irrigation: it can be planted only once the rain has soaked the soil (sawah tadah hujan)." },
  "95% interval": { term: "95% interval", names: ["95% interval", "interval"], plain: "The range a measured value is likely to lie in, given how much data there is. If it lies entirely on one side of zero, the direction is clear; if it straddles zero, the direction cannot be told." },
  IMERG: { term: "IMERG", names: ["IMERG"], plain: "NASA's rain estimates from satellites, every half hour, available within hours." },
  "area sampling frame": { term: "area sampling frame (KSA)", names: ["area sampling frame"], plain: "BPS's way of measuring harvested rice since 2018: field officers visit the same sample plots every month and record what stage the crop is at." },
  "eye estimate": { term: "eye estimate", names: ["eye estimates", "eye estimate"], plain: "The method BPS used for harvested area before 2018: local officials' judgement of the area harvested, which overstated it." },
  Priangan: { term: "Priangan", names: ["Priangan"], plain: "The highlands of West Java around Bandung (Preanger in older writing)." },
  "self-sufficiency": { term: "self-sufficiency (swasembada)", names: ["self-sufficiency", "self-sufficient"], plain: "Producing at least as much rice as the country eats. The government's three tests for it are set out on this page." },
};

const esc = (s) => s.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
const uses = (text, name) => new RegExp(`(?<![A-Za-z])${esc(name)}(?![A-Za-z])`, name === name.toLowerCase() ? "i" : "").test(text);

/** This page's terms the text uses, overriding shared entries of the same term, sorted by term. */
export function mainGlossaryFor(text, shared) {
  const own = Object.values(MAIN).filter((e) => e.names.some((n) => uses(text, n)));
  // a shared entry is replaced when its term is one of ours, or one of the names ours go by
  const taken = new Set(own.flatMap((g) => [g.term, ...g.names].map((x) => String(x).toLowerCase())));
  const rest = shared.filter((g) => !taken.has(String(g.term).toLowerCase()));
  return [...own.map(({ term, plain }) => ({ term, plain })), ...rest].sort((a, b) => a.term.localeCompare(b.term));
}
