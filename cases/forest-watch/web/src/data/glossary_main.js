/**
 * The words of the forest case's main page and article, in plain language, beside the site-wide glossary (glossary.js,
 * which ops/glossary manages and this file never edits). An entry is shown only when the page uses one of its names; an
 * entry here replaces a shared entry of the same term. No definition uses another term that needs defining.
 */
const MAIN = {
  oldgrowth: { term: "old-growth forest", names: ["old-growth forest", "old-growth"], plain: "This page's one measure of forest: land on the University of Maryland's map of mature humid tropical forest in 2001, minus what has been cleared since. Most of it is what Indonesia's forestry ministry calls natural forest, primary and secondary together. Savanna woodland and dry monsoon forest are not on the map." },
  tcl: { term: "tree cover loss", names: ["tree cover loss"], plain: "Every 30 m square where trees taller than 5 m lost at least half their cover in a year, for any reason: clearing, fire, storms, and the harvest of a plantation. It is not the same as deforestation, and in Indonesia it runs several times higher." },
  net: { term: "net and gross deforestation (the ministry's)", names: ["net deforestation", "gross deforestation", "net figure"], plain: "The forestry ministry's own measures from its land-cover maps. Gross: forest that became non-forest in the year. Net: gross minus land that became forest again, new pulpwood plantations included. It maps patches of 6.25 ha and more." },
  natural: { term: "natural forest", names: ["natural forest"], plain: "Forest that grew by itself, primary or secondary, as against planted forest such as pulpwood. Auriga Nusantara's figures count all of it." },
  estate: { term: "forest estate (kawasan hutan)", names: ["forest estate", "kawasan hutan"], plain: "Land the state designates to stay forest, whatever grows on it today. It is a legal status, not a land cover. The rest of the land is for other uses (APL), managed by regional governments and land-rights holders." },
  driver: { term: "driver map", names: ["driver map", "main driver", "drivers map"], plain: "A world map from WRI and Google DeepMind that gives each square kilometre one main cause of its tree cover loss: permanent farming, mining and energy, shifting cultivation, logging, wildfire, settlements, or other natural disturbance. Small causes inside a square are not seen." },
  hard: { term: "mining and energy (in the driver map)", names: ["mining and energy", "hard commodities"], plain: "The driver map's class for loss caused by mines and energy infrastructure, such as dams and power plants. Smelter parks may fall under settlements and infrastructure instead." },
  pitch: { term: "football pitch", names: ["football pitch", "football pitches"], plain: "The comparisons use one standard pitch for international matches, inside the sizes the rules of the game allow." },
  hectare: { term: "hectare (ha)", names: ["hectare", "hectares"], plain: "A square 100 metres on each side. A million hectares is a square 100 km on each side." },
  b50: { term: "B40, B50", names: ["B50", "B40"], plain: "Indonesia's biodiesel mandates. The number is the share of diesel that must be biodiesel made from palm oil: 40 in every 100 litres under B40, 50 under B50." },
  mature: { term: "mature palms", names: ["mature palms", "mature hectare", "mature area", "immature"], plain: "Oil palms old enough to bear fruit, about three years after planting. Statistics count planted area as mature, immature (young) or damaged; only mature palms yield oil." },
  yieldw: { term: "yield (palm oil per mature hectare)", names: ["yield", "yields"], plain: "Tonnes of crude palm oil produced in a year for each hectare of mature palms. It falls in dry years and as palms age, and rises with replanting and better care." },
  food: { term: "food estate", names: ["food estate", "food estates", "food-estate"], plain: "Government programs since 2020 to open large farm areas for rice, cassava, sugarcane and other crops, in Central Kalimantan, North Sumatra, Merauke in South Papua and elsewhere. No open map of their boundaries exists." },
  moratorium: { term: "moratorium", names: ["moratorium"], plain: "The 2011 presidential instruction, made permanent in 2019, that stops new licences for plantations, logging and similar uses in primary natural forest and peatland, on a map revised every six months. It has exceptions, such as land for food crops." },
  pledge: { term: "zero-deforestation pledge", names: ["zero-deforestation", "pledges", "pledge"], plain: "A company's promise not to buy from, or produce on, land cleared of forest or drained peat. Most palm oil companies made one in 2013–2014. They bind the company, not the government." },
  rspo: { term: "certification (RSPO)", names: ["certification", "certified"], plain: "The Roundtable on Sustainable Palm Oil's label for plantations that meet its rules, which since 2018 include no clearing of forest." },
  karhutla: { term: "karhutla", names: ["karhutla"], plain: "Kebakaran hutan dan lahan: forest and land fires, the Indonesian name for the fires of the dry season." },
  firecaused: { term: "loss caused by fire", names: ["caused by fire", "killed by fire", "fire-killed", "fire caused"], plain: "Old-growth forest whose trees were killed by fire, as the University of Maryland's fire map marks it. Burning trees that were already cut down counts as clearing, not fire." },
  matched: { term: "similar forest nearby", names: ["similar forest", "matched"], plain: "To compare fairly, forest that burned is set against forest in the same quarter-degree square (about 28 km), on the same soil (peat or not) and at the same distance from the forest edge." },
  ci95: { term: "95% interval", names: ["95% interval", "interval"], plain: "The range a measured value is likely to lie in, given how much data there is. If it lies entirely on one side of the line that matters, the answer is clear; if it straddles the line, it cannot be told." },
  neighbours: { term: "the neighbours' trend", names: ["neighbours' trend", "neighbouring regencies", "neighbours"], plain: "How the regencies around a program area changed over the same years. Clearing in a program regency counts as risen only if it rose much more than theirs, so a dry year that raised loss everywhere is not read as the program's doing." },
  alert: { term: "alert (radar alert)", names: ["alert", "alerts", "radar alerts"], plain: "A flag that the forest canopy in a small square seems to have been disturbed, raised days or weeks after a satellite pass. Alerts are meant for acting quickly, not for counting area or trends." },
  highconf: { term: "high-confidence alert", names: ["high-confidence"], plain: "A radar alert that later images, within 90 days, have confirmed." },
  RADD: { term: "RADD", names: ["RADD"], plain: "Radar alerts for forest disturbance from Wageningen University, made from Sentinel-1 images, which see through cloud and smoke. They cover primary humid tropical forest, in Indonesia from January 2020, in 10 m squares." },
  yearlymap: { term: "the yearly map", names: ["yearly map"], plain: "The University of Maryland's map of tree cover loss, one map a year, made from Landsat images. It is the record this page measures forest loss with." },
  cell: { term: "square of about 5.5 km", names: ["5.5 km"], plain: "The maps on this page add up hectares in squares of 0.05 degrees, about 5.5 km on a side, so no single field or parcel is shown." },
  mapbiomas: { term: "MapBiomas Indonesia", names: ["MapBiomas"], plain: "Yearly land-cover maps of Indonesia since 1990, from a network of organisations led by Auriga Nusantara, published under CC BY-SA." },
  glad: { term: "GLAD", names: ["GLAD"], plain: "The Global Land Analysis and Discovery lab at the University of Maryland, which makes the yearly loss map, the 2001 primary forest map and the map of loss caused by fire." },
  trase: { term: "Trase, TheTreeMap", names: ["Trase", "TheTreeMap"], plain: "TheTreeMap (Nusantara Atlas) maps Indonesia's clearing for plantations from satellite images; Trase publishes its yearly tables under CC BY 4.0." },
  auriga: { term: "Auriga Nusantara", names: ["Auriga"], plain: "An Indonesian environmental organisation that publishes a yearly count of natural forest loss and maps where it falls." },
  eudr: { term: "EU deforestation regulation", names: ["deforestation regulation", "EUDR"], plain: "A European Union law that bars selling palm oil, cocoa, coffee, soy, cattle, wood and rubber in the EU if they come from land deforested after 2020." },
  smallholder: { term: "smallholder", names: ["smallholder", "smallholders", "smallholdings"], plain: "A family farm, usually a few hectares, as against a company's estate." },
  pulpwood: { term: "pulpwood", names: ["pulpwood"], plain: "Fast-growing trees, mostly acacia and eucalyptus, planted to be cut for paper pulp. Indonesia's ministry counts these plantations as forest; most other records do not." },
  shifting: { term: "shifting cultivation", names: ["shifting cultivation"], plain: "Farming that clears a plot, crops it for a few years and lets the forest grow back while another plot is cleared." },
  inpres: { term: "presidential instruction (Inpres)", names: ["presidential instruction"], plain: "An instruction from the President to ministers and officials, binding on government but not a law." },
  mt: { term: "Mt (million tonnes)", names: ["Mt", "million tonnes"], plain: "A million tonnes." },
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
