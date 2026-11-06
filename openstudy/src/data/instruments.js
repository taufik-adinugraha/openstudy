// The instruments, and what each one is still open to.
//
// `gap` is the invitation. It is written from what the instrument actually found —
// a generic "get in touch" gets no replies, and a reader can tell the difference.
//
// `status` is not a boolean, because an instrument with a conclusion is not finished:
//
//   "seeking-author"  no conclusion yet. Open to a domain author, and to challenge.
//   "authored"        a domain author has written the conclusion. Still open to
//                     challenge — a better baseline, a broken evaluation, newer data.
//
// An authored instrument keeps `author` and `authoredAt`. Nothing here closes.

// Energy Transition, Measured: its question and finding come from the case's own exporter (summary.json), so the
// figures in them cannot drift from its pages.
import ENERGY from "../../../cases/energy-transition/web/src/data/summary.json";
import READINESS from "../../../cases/energy-readiness/web/src/data/summary.json";
import { isListed } from "./cases.js";

// Same origin: the instruments live at /forest, /rice and so on beneath this site.
// Set this to an absolute origin only when developing the site away from them.
export const BASE = "";

export const INSTRUMENTS = [
  {
    slug: "nightlights",
    title: "Nighttime-Lights Economic Pulse",
    line: "Can satellite lights stand in for regional economic activity in Indonesia?",
    found: "The nowcast is 99.5% intercept and 41% worse than carrying last year forward. The Gibson relationship holds for kota and inverts for kabupaten.",
    gap: "Someone who knows Indonesian regional economic statistics — why it inverts, whether BPS's GRDP methodology explains it, and what lights can honestly proxy in a country with this settlement pattern.",
    status: "seeking-author",
  },
  {
    slug: "airquality",
    title: "Jabodetabek Air Quality Nowcast",
    line: "How bad will the air be tomorrow, when almost nothing is measuring it?",
    found: "Only 2 of 24 registered public PM2.5 sensors still report. Two US diplomatic stations last published 3,580 days ago.",
    gap: "Someone who knows Indonesian air-quality monitoring — why the network collapsed, what BMKG's own record would add, and what a 24-hour forecast is actually useful for here.",
    status: "seeking-author",
  },
  {
    slug: "fire",
    title: "Fire & Haze Early Warning",
    line: "Can an ignition model beat the Fire Weather Index over Indonesian peat?",
    found: "It clears both climatology and the FWI at every lead. Two gates fail: transport direction, and the 2015/2019 anchor replay.",
    gap: "Someone who knows Indonesian fire management and peat hydrology — whether those failures matter operationally, what BNPB and KLHK act on, and whether those years are the right blind test.",
    status: "seeking-author",
  },
  {
    slug: "forest",
    title: "Forest & Commodity Watch",
    line: "Does a mill catchment tell you anything about who cleared the forest?",
    found: "Three-quarters of alerted hectares fall inside a mill sourcing catchment — but the base-rate test asks what that share would be by chance.",
    gap: "Someone who knows palm supply chains and Indonesian concession law — whether catchment proximity means anything for sourcing responsibility, and what ISPO and RSPO actually require.",
    status: "seeking-author",
  },
  {
    slug: "rice",
    title: "Java's Rice Harvest, from Radar",
    line: "Reading Java's harvest from radar, and checking it against the official count.",
    found: "Detected harvested area has an R² of −11.09 against BPS KSA before calibration, and 0.82 after.",
    gap: "Someone in agricultural statistics or rice agronomy — whether that calibration is legitimate or is fitting the answer, what KSA's own method assumes, and whether harvest-timing prediction is actionable.",
    status: "seeking-author",
  },
  {
    slug: "jakarta",
    title: "Jakarta Is Sinking",
    line: "How fast, where, and what the ground is doing about it.",
    found: "Vertical land motion across Java, with the fastest kelurahan named and an independent InSAR run as a check.",
    gap: "Someone in geodesy or hydrogeology — how much is groundwater extraction against natural compaction and load, what the coastal defence programme assumes, and which measurements would settle it.",
    status: "seeking-author",
  },
  {
    slug: "poverty",
    title: "Poverty Mapping from Space",
    line: "Downscaling poverty estimates below the level the survey supports.",
    found: "A gradient-boosted model with spatial cross-validation, taken down to kecamatan.",
    gap: "Someone who knows BPS poverty measurement — whether estimates at that resolution can responsibly be used for targeting, what Susenas sampling supports, and where a sub-district figure would do harm.",
    status: "seeking-author",
  },
  {
    slug: "transit",
    title: "The Hour",
    line: "What can you reach in an hour, and who cannot reach anything?",
    found: "Access routed on published timetables. Two hard gates fail: timetable sanity and network integrity.",
    gap: "Someone in Jabodetabek transport planning — whether scheduled-not-congested times are usable, what the missing angkot network does to the equity picture, and what planners would actually ask this.",
    status: "seeking-author",
  },
  {
    slug: "trade",
    title: "Indonesia in the Global Trade Network",
    line: "Where the economy sits in the product space, and where it is moving.",
    found: "Economic complexity computed from the bilateral trade record, tracked over time.",
    gap: "Someone in trade economics or industrial policy — what complexity does and does not predict for a commodity exporter, and whether the product-space frame fits Indonesia's actual position.",
    status: "seeking-author",
  },
  {
    slug: "narrative",
    title: "Indonesia in the Global Narrative",
    line: "What the world's press reported about Indonesia, against its own denominator.",
    found: "Every GDELT record touching Indonesia since 2017, counted against a share-of-everything baseline rather than in isolation.",
    gap: "Someone who studies Indonesian media — what GDELT's Anglophone and online bias does to that picture, whether machine-coded tone survives translation, and what a claim about national narrative can rest on.",
    status: "seeking-author",
  },
  {
    slug: "gdp",
    title: "GDP Cross-Check",
    line: "Does Indonesia's official GDP growth match evidence collected separately?",
    found: "Each sector's official growth checked against evidence gathered separately from the national accounts; services have no independent measure at all.",
    gap: "Someone who knows Indonesia's national accounts — what BPS's own methods imply for these checks, which independent indicators a statistician would trust, and how services could be measured from outside.",
    status: "seeking-author",
  },
  {
    slug: "elnino",
    title: "El Niño and Indonesia's Rice",
    line: "Will this El Niño shrink Indonesia's rice harvest, or only delay it?",
    found: "In the last El Niño the harvest in West and East Java came late and was not smaller where the rains came later; the harvest forecast did worse than an average of recent years.",
    gap: "Someone in agronomy or food policy — what a late harvest means for stocks and imports, what BMKG's own season forecasts add, and which figures would settle whether the harvest shrinks.",
    status: "seeking-author",
  },
  {
    slug: "riceasean",
    title: "Rice Season Watch",
    line: "When the rains start across Southeast Asia's rice regions, and whether planting follows.",
    found: "Start-of-rains dates from each agency's rule applied to rainfall alone, compared with the agencies' own announcements and with radar planting marks.",
    gap: "Someone who knows the region's rice calendars — how farmers actually time planting, where irrigation breaks the link with the rains, and what the agencies' station records would change.",
    status: "seeking-author",
  },
  {
    slug: "energy",
    title: "Energy Transition, Measured",
    line: ENERGY.question,
    found: ENERGY.lead.plain_open,
    gap: "Someone who knows Indonesia's power sector — which plants built for their owners' own use the ministry's books leave out, how the books reclassify plants between editions, and what a plant-by-plant list with start dates would change.",
    status: "seeking-author",
  },
  {
    slug: "readiness",
    title: READINESS.title,
    line: READINESS.question,
    found: READINESS.lead.answer,
    gap: "Someone who knows Indonesia's village statistics and regional energy programmes — what the village ministry's electricity score measures, why some provincial census books differ from the national one, and which parts of readiness a regional planner would act on.",
    status: "seeking-author",
  },
];

// Only the instruments of the listed cases are counted (isListed, data/cases.js). The others stay in INSTRUMENTS,
// as CASES keeps every case, and count again when their case is listed.
const SHOWN = INSTRUMENTS.filter((i) => isListed(i.slug));

export const SEEKING = SHOWN.filter((i) => i.status === "seeking-author");
export const AUTHORED = SHOWN.filter((i) => i.status === "authored");
export const OPEN_COUNT = SEEKING.length;

// Every instrument is open to challenge whatever its status, so this is simply the total.
export const CHALLENGEABLE = SHOWN.length;

/** "Ten of ten", "three of ten" — so prose never hardcodes a count that will change. */
export function seekingPhrase() {
  const n = SEEKING.length, t = SHOWN.length;
  if (n === 0) return `all ${t} have a conclusion`;
  if (n === t) return `none of the ${t} has a conclusion yet`;
  return `${n} of ${t} are still without one`;
}
