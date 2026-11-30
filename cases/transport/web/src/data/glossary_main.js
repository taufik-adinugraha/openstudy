/**
 * The words of the transport case's main page, in plain language, beside the site-wide glossary (glossary.js, which
 * ops/glossary manages and this file never edits). An entry is shown only when the page uses one of its names; an entry
 * here replaces a shared entry of the same term. No definition uses another term that needs defining.
 */
const MAIN = {
  jabodetabek: { term: "Greater Jakarta (Jabodetabek)", names: ["Jabodetabek", "Greater Jakarta"], plain: "Jakarta with the cities and regencies around it: Bogor, Depok, Tangerang and Bekasi. About 33 million people live there, by the population map this page uses." },
  bodetabek: { term: "Bodetabek", names: ["Bodetabek"], plain: "The cities and regencies around Jakarta: Bogor, Depok, Tangerang and Bekasi, without Jakarta itself." },
  regency: { term: "regency (kabupaten)", names: ["regency", "regencies"], plain: "A kabupaten: a local government at the same level as a city (kota), usually covering a wider area around or beside it. Bogor, Bekasi and Tangerang each have a city and a separate regency of the same name." },
  commuter: { term: "commuter (in BPS's survey)", names: ["commuter", "commuters"], plain: "In Statistics Indonesia's survey, a resident aged 5 or over who crosses a city or regency line every day to work or study. Someone who lives and works in the same city is not counted, however long the trip." },
  bps: { term: "BPS", names: ["BPS"], plain: "Badan Pusat Statistik, Statistics Indonesia: the government's statistics agency. BPS Jakarta is its office for the province." },
  krl: { term: "KRL (Commuter Line)", names: ["KRL", "Commuter Line"], plain: "The electric commuter trains of Greater Jakarta, run by KAI Commuter, a part of the national railway company." },
  mrt: { term: "MRT", names: ["MRT"], plain: "Jakarta's metro, a fast underground and elevated line from Lebak Bulus to Bundaran HI, opened in 2019." },
  lrt: { term: "LRT", names: ["LRT Jakarta", "LRT Jabodebek", "LRT"], plain: "Light rail: smaller trains on their own track. LRT Jakarta runs inside Jakarta; LRT Jabodebek, driverless, links Jakarta with Bekasi and Cibubur." },
  transjakarta: { term: "TransJakarta", names: ["TransJakarta"], plain: "Jakarta's city-owned bus company: busway buses in their own lanes, buses on ordinary roads, and the Mikrotrans minibuses." },
  busway: { term: "busway", names: ["busway", "BRT"], plain: "A bus line with its own lanes and raised stations, so its buses avoid most of the traffic. TransJakarta's main corridors are busways." },
  mikrotrans: { term: "Mikrotrans", names: ["Mikrotrans", "minibus", "minibuses"], plain: "TransJakarta's free minibuses on neighbourhood routes, which used to be angkot. Their timetable file gives every route the same frequency, not a real timetable, so this page cannot say how often they come and never counts their stops as frequent." },
  angkot: { term: "angkot", names: ["angkot"], plain: "Shared minibuses that run fixed routes and stop anywhere on request." },
  ojek: { term: "ojek", names: ["ojek", "online ojek", "ojol"], plain: "A motorbike taxi: the passenger rides on the back. Most are booked through apps now (ojek online, or ojol)." },
  ridehailing: { term: "ride-hailing car", names: ["ride-hailing", "ASK"], plain: "A car with a driver booked through an app. Jakarta's transport agency counts them as ASK, angkutan sewa khusus." },
  bajaj: { term: "bajaj", names: ["bajaj"], plain: "A three-wheeled motor taxi." },
  airport: { term: "airport train", names: ["airport train", "Railink"], plain: "The train between Jakarta and Soekarno-Hatta airport, run by Railink until it passed to KAI Commuter." },
  boarding: { term: "boarding", names: ["boarding", "boardings"], plain: "One person getting on one vehicle. A trip with a change of train or bus is two boardings, so counting boardings counts more than trips." },
  frequent: { term: "frequent stop", names: ["frequent stop", "frequent stops", "frequent bus or train", "served at least every 10 minutes"], plain: "On this page, a station or bus stop where a train or bus on a single line or route comes at least every 10 minutes between 7 and 9 in the morning, by the published timetables." },
  doortodoor: { term: "door to door", names: ["door to door", "door-to-door"], plain: "The whole trip, from leaving home to arriving at work: walking to the stop, waiting, riding, changing and walking at the end, or parking at both ends for a motorbike or car." },
  share: { term: "share of trips (modal share)", names: ["share of trips", "modal share"], plain: "Of all the trips people make, the part made by one way of travelling. It depends on what counts as public transport, and on whose trips are counted." },
  ritj: { term: "the master plan (RITJ)", names: ["master plan", "RITJ"], plain: "Rencana Induk Transportasi Jabodetabek, the government's 2018 transport plan for Greater Jakarta, with targets for the end of 2029." },
  bptj: { term: "BPTJ", names: ["BPTJ"], plain: "Badan Pengelola Transportasi Jabodetabek, the transport ministry's body for Greater Jakarta's transport, which reported on the master plan. Not the same body as BPJT, the toll-road regulator." },
  dishub: { term: "Dishub (Jakarta's transport agency)", names: ["Dishub", "transport agency"], plain: "Dinas Perhubungan, the Jakarta government's transport agency. It publishes Jakarta's own public-transport share each year." },
  jica: { term: "JICA", names: ["JICA", "JUTPI"], plain: "The Japan International Cooperation Agency, whose household surveys with the Indonesian government (JUTPI) counted every trip in Greater Jakarta." },
  gtfs: { term: "timetable file (GTFS)", names: ["timetable file", "GTFS"], plain: "The standard file in which a transit operator publishes its routes, stops and how often each runs. TransJakarta publishes one; the train timetables on this page were entered by hand from the operators' schedules." },
  osm: { term: "OpenStreetMap", names: ["OpenStreetMap"], plain: "A free map of the world's streets and paths made by volunteers, used here for the walk to a stop and the drive to work." },
  popmap: { term: "population map", names: ["population map", "WorldPop", "GHS-POP"], plain: "An estimate of how many people live in each 100 m square, from censuses and satellite pictures of buildings. Two separately made ones are used: WorldPop (the main one) and the European Commission's GHS-POP (the check)." },
  tomtom: { term: "congestion level (TomTom)", names: ["TomTom", "congestion level"], plain: "How much longer a trip takes than on empty roads, from the GPS traces of TomTom's navigation users. 50% means a trip of 20 minutes on empty roads takes 30." },
  freeflow: { term: "empty roads (free flow)", names: ["empty roads", "free flow", "free-flow"], plain: "Driving speed when traffic does not slow anyone down, typically at night." },
  bpjt: { term: "BPJT", names: ["BPJT"], plain: "Badan Pengatur Jalan Tol, the government's toll-road regulator, which publishes each toll road's tariff. Not the same body as BPTJ." },
  psbb: { term: "PSBB", names: ["PSBB"], plain: "Pembatasan Sosial Berskala Besar, the large-scale restrictions on movement and work during the 2020 pandemic." },
  toll: { term: "toll road", names: ["toll road", "toll roads", "inner-city toll"], plain: "A motorway that charges for each trip. By law, toll roads are for vehicles with four or more wheels; a motorbike may use one only where it has a lane of its own, physically separate from the rest." },
  vc: { term: "volume-to-capacity ratio", names: ["volume-to-capacity"], plain: "Traffic on a road divided by what it is built to carry. Near 1, the road is full and speeds collapse." },
  minwage: { term: "minimum wage", names: ["minimum wage"], plain: "The lowest monthly pay allowed in a province (UMP) or in a city or regency (UMK), set each year by the province's governor. Here it values an hour lost in traffic." },
  carpool: { term: "3-in-1 carpool rule", names: ["three-in-one", "3-in-1", "carpool"], plain: "A rule, in force on some central Jakarta roads from 1992 to 2016, that cars at the peaks carry at least three people." },
  no2: { term: "NO2 (nitrogen dioxide)", names: ["NO2", "nitrogen dioxide"], plain: "A gas from burning fuel, above all in vehicle engines, power plants and factories. Satellites can see it in the air above a city once a day." },
  pm25: { term: "PM2.5 (fine dust)", names: ["PM2.5", "fine dust"], plain: "Particles small enough to be breathed deep into the lungs, measured in micrograms in each cubic metre of air. They come from exhaust, burning, dust, industry and the air drifting in from elsewhere." },
  weatheradjust: { term: "what the weather predicted", names: ["what the weather predicted", "the weather predicted", "weather-predicted", "the weather predicts"], plain: "The level a pollutant would have had on a day given that day's wind, sunshine, rain and how much room the air had to mix, from a model fitted to the months around it. A drop below it is one the weather does not explain." },
  control: { term: "control (the Suralaya–Cilegon box)", names: ["control box", "the control", "Suralaya–Cilegon", "comparison area"], plain: "An area west of Jakarta over coal plants and heavy industry, whose NO2 does not come from Jakarta's traffic. It also holds a ferry port and part of Cilegon city. If NO2 falls there too, a fall over Jakarta cannot be blamed on Jakarta's traffic alone." },
  lebaran: { term: "Lebaran", names: ["Lebaran", "Idul Fitri"], plain: "The holiday at the end of Ramadan, when millions leave Greater Jakarta to visit family and the city's roads empty for days." },
  interval: { term: "95% interval", names: ["95% interval"], plain: "The range the true value is likely to lie in, given how many days there are to go on. A range that stays below 1 points to a real fall." },
  satellite: { term: "satellite NO2 (Sentinel-5P)", names: ["Sentinel-5P", "TROPOMI", "satellite"], plain: "The European Sentinel-5P satellite's instrument measures NO2 in the whole depth of the air once a day, around 1:30 in the afternoon. Clouds hide many days in the wet season." },
  embassy: { term: "US Embassy monitors", names: ["US Embassy"], plain: "Two reference-grade fine-dust monitors the US Embassy ran in Central and South Jakarta, whose hourly readings are kept in an open archive until they stopped in 2025." },
  model: { term: "the time and cost models", names: ["time model", "cost model"], plain: "This study's calculation of door-to-door time and daily cost for commuter trips between Greater Jakarta's cities, by bus or train, motorbike and car. Both were tested against what commuters told BPS, and both failed." },
  satudata: { term: "Satu Data Jakarta", names: ["Satu Data Jakarta"], plain: "The Jakarta government's open-data portal, where its agencies publish their tables." },
  ccby: { term: "CC BY 4.0, CC0, ODbL", names: ["CC BY 4.0", "CC0", "ODbL"], plain: "Open licences: CC BY lets anyone reuse the data if they name the source; CC0 asks for nothing; ODbL, OpenStreetMap's, also asks that shared changes stay open." },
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
