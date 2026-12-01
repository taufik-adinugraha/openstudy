/**
 * The words of the trade case's main page, in plain language, beside the site-wide glossary (glossary.js, which
 * ops/glossary manages and this file never edits). An entry is shown only when the page uses one of its names; an entry
 * here replaces a shared entry of the same term. No definition uses another term that needs defining.
 */
const MAIN = {
  hilirisasi: { term: "hilirisasi (downstreaming)", names: ["hilirisasi", "downstreaming"], plain: "Processing a raw material at home before selling it abroad: ore into metal, crude palm oil into cooking oil, logs into plywood. In Indonesia it usually means the rules that stop or tax the export of the raw material so that the processing is done in the country." },
  bps: { term: "BPS", names: ["BPS"], plain: "Badan Pusat Statistik, Statistics Indonesia: the government's statistics agency. Its trade figures come from customs declarations." },
  hs: { term: "HS code", names: ["HS code", "HS codes", "HS chapter", "chapter"], plain: "The Harmonized System: the list of numbered product groups that customs offices around the world use. The first two digits are the chapter (27 is fuels, 72 is iron and steel); more digits name a narrower product." },
  fob: { term: "FOB", names: ["FOB"], plain: "Free on board: the value of goods at the port they leave from, before shipping and insurance. Exports are counted this way." },
  cif: { term: "CIF", names: ["CIF"], plain: "Cost, insurance and freight: the value of goods at the port they arrive at, shipping and insurance included. Imports are counted this way, so the same shipment is worth a little more as an import than as an export." },
  baci: { term: "BACI", names: ["BACI", "CEPII"], plain: "A set of world trade records made by CEPII, a French research institute. It takes what every country reports and reconciles the exporter's and the importer's figure for each flow into one. This page uses it only for shares, never for dollar amounts." },
  pagerank: { term: "PageRank", names: ["PageRank"], plain: "A way of ranking the points of a network. Here an economy ranks high when economies that rank high themselves buy from it, so the rank counts to whom goods are sold as well as how much." },
  tradegroup: { term: "trading group", names: ["trading group", "trading groups"], plain: "A set of economies that trade more with each other than their size alone would suggest, found by a sorting method. It is a pattern in the records, not a bloc, an agreement or a policy." },
  bec: { term: "Broad Economic Categories (BEC)", names: ["Broad Economic Categories", "BEC"], plain: "The United Nations' way of sorting traded goods by what they are used for: raw materials, goods processed for further use, and finished goods." },
  smelter: { term: "smelter", names: ["smelter", "smelters"], plain: "A plant that turns ore into metal using heat or acid." },
  npi: { term: "nickel pig iron (NPI)", names: ["nickel pig iron", "NPI"], plain: "A low-grade mix of iron and nickel made in a furnace from nickel ore, used to make stainless steel." },
  ferronickel: { term: "ferronickel", names: ["ferronickel"], plain: "An iron-nickel alloy with more nickel in it than nickel pig iron. Indonesia's customs records count the two together." },
  matte: { term: "nickel matte", names: ["matte"], plain: "A half-finished nickel product that can be refined into pure nickel or into battery materials." },
  mhp: { term: "MHP", names: ["MHP", "mixed hydroxide precipitate"], plain: "Mixed hydroxide precipitate: a nickel and cobalt paste made by dissolving ore in acid. It is a raw material for electric-car batteries." },
  stainless: { term: "stainless steel", names: ["stainless steel"], plain: "Steel that does not rust because it holds chromium and, usually, nickel." },
  sulphate: { term: "nickel sulphate", names: ["nickel sulphate"], plain: "A nickel salt used to make the cathode, the part of a battery that holds the charge." },
  cpo: { term: "crude palm oil", names: ["crude palm oil", "CPO"], plain: "Palm oil as it leaves the mill, before refining into cooking oil and other products." },
  biodiesel: { term: "biodiesel and B20 to B50", names: ["biodiesel", "B20", "B30", "B35", "B40", "B50"], plain: "A fuel made from palm oil and blended into diesel. The number after the B is the percentage of biodiesel in the blend the government requires: B40 is 40% biodiesel and 60% diesel from crude oil." },
  migas: { term: "oil and gas (migas)", names: ["oil and gas", "migas"], plain: "BPS's three groups of crude oil, oil products such as petrol and diesel, and natural gas. Coal is not part of it." },
  esdm: { term: "ESDM", names: ["ESDM", "energy ministry"], plain: "Kementerian Energi dan Sumber Daya Mineral, Indonesia's ministry of energy and mineral resources." },
  gapki: { term: "GAPKI", names: ["GAPKI"], plain: "The Indonesian palm oil association, an industry body. Its figures are not official statistics." },
  usgs: { term: "USGS", names: ["USGS", "US Geological Survey"], plain: "The United States Geological Survey, a US government agency that publishes how much of each mineral every country mines." },
  kementan: { term: "Kementan", names: ["Kementan", "agriculture ministry"], plain: "Kementerian Pertanian, Indonesia's ministry of agriculture." },
  sakernas: { term: "labour force survey (Sakernas)", names: ["labour survey", "labour force survey", "Sakernas"], plain: "BPS's survey of households, which asks who works and in what kind of business. This page uses its August rounds." },
  wto: { term: "WTO", names: ["WTO"], plain: "The World Trade Organization, where countries agree trade rules and bring disputes about them." },
  imf: { term: "IMF", names: ["IMF"], plain: "The International Monetary Fund, which lends to countries in a payments crisis and reviews its members' economies." },
  voc: { term: "VOC", names: ["VOC"], plain: "The Dutch East India Company (Verenigde Oost-Indische Compagnie), the trading company that ruled much of the archipelago's trade from 1602 to 1799." },
  pci: { term: "product complexity", names: ["product complexity", "complex product", "complex products", "PCI"], plain: "A score for how hard a product is to make, worked out from which countries export it. Products that only countries with many different industries export score high. It is built from trade in goods alone." },
  competitive: { term: "exports competitively", names: ["exports competitively", "export competitively"], plain: "A country exports a product competitively when the product takes a larger share of its exports than it takes of the world's. Economists call this a revealed comparative advantage of 1 or more." },
  density: { term: "nearness (density)", names: ["nearness", "density"], plain: "How close a product is to what a country already exports competitively: products that the same countries tend to export count as near each other. It describes what is already made, not what would pay." },
  muv: { term: "constant dollars", names: ["constant dollars"], plain: "Dollar values with world price rises taken out, so that two years can be compared. This page uses the World Bank's index of the prices of manufactured goods." },
  unit: { term: "unit value", names: ["unit value", "unit values"], plain: "The value of a group of goods divided by its weight: dollars per tonne. It moves with prices, and also when the mix of goods in the group changes." },
  surplus: { term: "trade surplus and deficit", names: ["surplus", "deficit"], plain: "A surplus is when a country sells more abroad than it buys; a deficit is the reverse." },
  kemenperin: { term: "Kemenperin", names: ["Kemenperin", "industry ministry", "Ministry of Industry"], plain: "Kementerian Perindustrian, Indonesia's ministry of industry." },
  bkpm: { term: "BKPM", names: ["BKPM"], plain: "Badan Koordinasi Penanaman Modal, Indonesia's investment board. Its head is the minister of investment." },
  bapanas: { term: "Bapanas", names: ["Bapanas"], plain: "Badan Pangan Nasional, Indonesia's National Food Agency." },
  kpu: { term: "KPU", names: ["KPU"], plain: "Komisi Pemilihan Umum, Indonesia's election commission, which runs the candidates' debates." },
  ticket: { term: "ticket (1, 2 or 3)", names: ["ticket 1", "ticket 2", "ticket 3", "tickets"], plain: "A pair of candidates for president and vice-president in the 2024 election, known by its number on the ballot paper." },
  hpal: { term: "HPAL", names: ["HPAL"], plain: "High-pressure acid leaching: dissolving nickel ore in acid under heat and pressure. It is how MHP, the paste used for batteries, is made." },
  imip: { term: "IMIP", names: ["IMIP"], plain: "Indonesia Morowali Industrial Park, an industrial park of nickel smelters at Morowali in Central Sulawesi." },
  iwip: { term: "IWIP", names: ["IWIP"], plain: "Indonesia Weda Bay Industrial Park, an industrial park of nickel smelters at Weda Bay in North Maluku." },
  rkab: { term: "RKAB", names: ["RKAB"], plain: "Rencana Kerja dan Anggaran Biaya: a mine's yearly work plan and budget, which the energy ministry approves and which sets how much it may dig." },
  window: { term: "three-year window", names: ["three-year window", "three-year windows"], plain: "Three years taken together, so that one unusual year does not decide a comparison." },
};

const esc = (s) => s.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
const uses = (text, name) => new RegExp(`(?<![A-Za-z])${esc(name)}(?![A-Za-z])`, name === name.toLowerCase() ? "i" : "").test(text);

/** This page's terms the text uses, overriding shared entries of the same term, sorted by term. */
export function mainGlossaryFor(text, shared) {
  const own = Object.values(MAIN).filter((e) => e.names.some((n) => uses(text, n)));
  const taken = new Set(own.flatMap((g) => [g.term, ...g.names].map((x) => String(x).toLowerCase())));
  const rest = shared.filter((g) => !taken.has(String(g.term).toLowerCase()));
  return [...own.map(({ term, plain }) => ({ term, plain })), ...rest].sort((a, b) => a.term.localeCompare(b.term));
}
