/**
 * One definition per term, for the whole site.
 *
 * Written for someone who knows their own subject and not this vocabulary — an economist
 * who studies food security has no reason to know what backscatter is, and asking her to
 * learn it before she can read a claim about rice is the wrong way round.
 *
 * Rules for entries, so they stay useful:
 *   - one or two sentences, no formulae, no other jargon inside a definition
 *   - say what it is FOR, not just what it is
 *   - where a term is routinely misread, say what it does not mean
 *
 * Articles render only the terms they actually use (see glossaryFor), so this file is the
 * single source of truth and no page can drift from it.
 */

export const GLOSSARY = {
  // ── instruments and data sources ────────────────────────────────────────
  "Sentinel-1": {
    term: "Sentinel-1",
    plain: "Europe's radar satellites. Radar makes its own signal, so it sees through cloud and at night, which matters in the cloudy tropics.",
  },
  "Sentinel-5P": {
    term: "Sentinel-5P",
    plain: "A European satellite that measures gases in the atmosphere rather than surfaces — used for air quality rather than land.",
  },
  "Black Marble": {
    term: "Black Marble",
    plain: "NASA's processed night-lights product: how much light each patch of ground emits at night, cleaned of moonlight and cloud. Used as an indirect signal of economic activity.",
  },
  VIIRS: {
    term: "VIIRS",
    plain: "An instrument on NASA and NOAA satellites that images the Earth in visible and infrared light: at night it records artificial light, and it detects the heat of fires by day and night. Different copies of the instrument are not interchangeable, which is why the satellite and the year matter.",
  },
  radar: {
    term: "radar",
    plain: "Instead of photographing reflected sunlight, the satellite sends its own microwave pulse and listens for the echo. It works through cloud and at night; it does not see colour.",
  },
  backscatter: {
    term: "backscatter",
    plain: "How much of a radar pulse bounces back. Smooth wet surfaces return little, rough vegetation returns more — which is how flooded rice fields can be told from dry ones.",
  },
  InSAR: {
    term: "InSAR",
    plain: "Comparing radar images of the same place taken weeks apart, precisely enough to measure ground that has sunk by millimetres.",
  },
  GDELT: {
    term: "GDELT",
    plain: "A public archive of news coverage worldwide, machine-read for who and what is mentioned. It records what was reported, not what happened.",
  },
  ERA5: {
    term: "ERA5",
    plain: "A reconstructed record of past weather — a model reconciled with observations to give a consistent history of wind, rain and temperature.",
  },
  GTFS: {
    term: "GTFS",
    plain: "The standard file format transport operators publish timetables in. It says when a bus is scheduled, not when it arrives.",
  },
  FWI: {
    term: "Fire Weather Index",
    plain: "A long-established weather-based measure of how easily fires start and spread. Any new fire model has to beat it to be worth having.",
  },

  // ── what a radar measurement actually is ────────────────────────────────
  VV: {
    term: "VV and VH",
    plain: "Two ways the radar listens. VV sends and receives the same way up and responds mostly to how wet and smooth the ground is — a flooded field goes dark. VH listens the other way up and responds to structure, so it rises as a canopy grows. Reading the two together is how a flooded paddy can be told from a growing crop.",
  },
  "γ⁰": {
    term: "γ⁰ (gamma nought)",
    plain: "The standardised strength of the returned radar signal, corrected for terrain so a hillside is comparable with a plain. It is what \"how bright the radar sees this field\" means numerically.",
  },
  look: {
    term: "a look",
    plain: "One pass of the satellite over a place. More looks means change is sampled more often; too few and a short-lived stage can happen entirely between two looks and never be seen.",
    // "a look" is ordinary English ("deserve a look", "take a look"), and so is the verb
    // "looks". Only these phrases mean a satellite pass.
    match: ["radar looks", "satellite looks", "fewer looks", "more looks", "between looks",
            "surviving looks", "looks removed"],
  },
  revisit: {
    term: "revisit",
    plain: "How many days pass between looks at the same place. It sets the finest thing the method can detect: a stage shorter than the revisit can fall entirely between two looks.",
  },
  "C-band": {
    term: "C-band and X-band",
    plain: "Radar wavelengths. C-band (Sentinel-1) penetrates a canopy further and suits whole-field crop monitoring; X-band is shorter, sees finer structure, and behaves differently over the same crop or forest — which is why results from the two are not interchangeable.",
  },
  "incidence angle": {
    term: "incidence angle",
    plain: "How steeply the radar looks down at the ground. The same field returns a different value at a different angle, so passes from different orbits cannot be compared until this is corrected.",
  },
  F1: {
    term: "F1 score",
    plain: "One number combining precision and recall, for when a model must both find the real cases and avoid false alarms. It hides which of the two is weak, so it is reported alongside them rather than instead.",
  },

  // ── models ──────────────────────────────────────────────────────────────
  "gradient boosting": {
    term: "gradient boosting",
    plain: "A machine-learning method that builds many small, deliberately weak rules and adds them up. Strong at prediction; it does not explain why, and it cannot see anything absent from its inputs.",
  },
  "random forest": {
    term: "random forest",
    plain: "A machine-learning method that averages many decision trees grown on different slices of the data, which makes it steadier than any single tree.",
  },
  "quantile regression": {
    term: "quantile regression",
    plain: "Instead of predicting one number, it predicts a range — for example the 10th and 90th percentile — so the uncertainty is part of the answer.",
  },
  "small-area estimation": {
    term: "small-area estimation",
    plain: "Producing estimates for places too small for the survey to measure directly, by borrowing strength from similar places. The estimate is always less certain than the survey it came from.",
  },
  nowcast: {
    term: "nowcast",
    plain: "An estimate of what a statistic is doing right now, before the official figure is published. It is a forecast of the present, not the future.",
  },
  deseason: {
    term: "deseasonalise",
    plain: "Removing the regular yearly pattern — the monsoon, the harvest, Ramadan — so what is left is the change that is not just the calendar.",
  },
  elasticity: {
    term: "elasticity",
    plain: "How much one thing moves when another moves by one percent. An elasticity near zero means the two barely track each other.",
  },

  // ── how a model is judged ───────────────────────────────────────────────
  baseline: {
    term: "baseline",
    plain: "The reference a result is compared against. For a model it is the dumbest sensible answer, used as the thing to beat — for example \"this year looks like last year\"; a model that cannot beat its baseline has added nothing, however good its score looks alone. For a measurement it is the normal level a change is measured from.",
  },
  "hold-out": {
    term: "hold-out",
    plain: "Data deliberately kept away from the model while it learns, then used to test it. Without one, a model is graded on the answers it was shown.",
  },
  "cross-validation": {
    term: "cross-validation",
    plain: "Testing repeatedly, each time holding back a different slice of the data, so the score does not depend on one lucky split.",
  },
  "leave-one-province-out": {
    term: "leave-one-province-out",
    plain: "A strict test: the model never sees the province it is being scored on. Neighbouring places resemble each other, so an ordinary random split quietly lets the answer leak in and flatters the model.",
  },
  fold: {
    term: "fold",
    plain: "One slice of the data in a repeated test: the model is fitted on the other slices and scored on this one.",
  },
  leakage: {
    term: "leakage",
    plain: "When information the model should not have had reaches it during training — a neighbour, a later date, the answer itself. It produces good scores and useless predictions.",
  },
  "R²": {
    term: "R² (r-squared)",
    plain: "How much of the variation the model accounts for. 1 is perfect, 0 is no better than guessing the average, and below 0 is worse than guessing the average — which does happen.",
  },
  RMSE: {
    term: "RMSE",
    plain: "Typical size of the error, in the units of the thing being measured, with big misses weighted heavily.",
  },
  MAE: {
    term: "MAE",
    plain: "Average size of the error, in the units of the thing being measured, treating all misses alike.",
  },
  AUC: {
    term: "AUC",
    plain: "For yes/no predictions: the chance the model ranks a real case above a non-case. 0.5 is a coin toss. It flatters models when the thing being predicted is rare.",
  },
  ROC: {
    term: "ROC",
    plain: "The curve behind AUC, trading off catching real cases against raising false alarms.",
  },
  precision: {
    term: "precision",
    plain: "In scoring a model that flags cases: of the cases it flagged, how many were real. It can always be raised by flagging fewer things, which is why it is never reported alone. In everyday use the word just means how exact a figure is.",
  },
  recall: {
    term: "recall",
    plain: "Of the real cases, how many the model found. Precision and recall pull against each other.",
  },
  Brier: {
    term: "Brier score",
    plain: "Scores a probability rather than a yes/no — it rewards being confident when right and punishes being confident when wrong. Lower is better.",
  },
  Spearman: {
    term: "Spearman correlation",
    plain: "Whether two lists put things in the same order, ignoring the actual values. Useful when the ranking matters more than the number.",
  },
  residual: {
    term: "residual",
    plain: "What the model got wrong at one place or time — the observed value minus the predicted one. Patterns in the residuals show what the model cannot see.",
  },
  intercept: {
    term: "intercept",
    plain: "The part of a prediction that is the same for everything, before any input is considered. A model whose prediction is mostly intercept is close to a fixed number.",
  },

  // ── inequality and economics ────────────────────────────────────────────
  Gini: {
    term: "Gini coefficient",
    plain: "One number for how unequally something is spread: 0 is everyone equal, 1 is one person holding it all.",
  },
  Palma: {
    term: "Palma ratio",
    plain: "What the richest tenth has, divided by what the poorest 40% has. More sensitive to the two ends than the Gini.",
  },
  Pareto: {
    term: "Pareto front",
    plain: "The set of options where you cannot improve one goal without giving up another — cheaper but less efficient, or the reverse. It is a menu of trade-offs, not a single best answer.",
  },
  exergy: {
    term: "exergy",
    plain: "The useful part of energy — how much work it could actually do, given the surrounding temperature. Efficiency measured this way exposes waste that ordinary efficiency hides.",
  },
  isentropic: {
    term: "isentropic efficiency",
    plain: "How close a real compressor comes to the ideal, lossless one. The shortfall is effort lost to heat and friction rather than spent on compression.",
  },

  // ── statistics a reader meets in passing ────────────────────────────────
  calibration: {
    term: "calibration",
    plain: "Adjusting a model's output so it lines up with a trusted measurement. It can genuinely fix a scale error — or quietly force agreement and teach you nothing, which is why the before-and-after is always published here.",
  },
  percentile: {
    term: "percentile",
    plain: "The value below which a given share of cases fall. The 90th percentile is the level only one case in ten exceeds.",
  },
  median: {
    term: "median",
    plain: "The middle value: half are higher, half lower. Unlike an average, one extreme case cannot drag it.",
  },
  interquartile: {
    term: "interquartile range",
    plain: "The span covering the middle half of the cases, ignoring the extremes at both ends.",
  },
  "confidence interval": {
    term: "confidence interval",
    plain: "A range the true value is likely to sit in, given how much data there is. A wide interval is not a failure — it is the honest width of what the data supports.",
  },
  bootstrap: {
    term: "bootstrap",
    plain: "Re-drawing the same data thousands of times to see how much an answer wobbles. It turns one estimate into a range without assuming the shape of the errors.",
  },
  autocorrelation: {
    term: "autocorrelation",
    plain: "When nearby measurements resemble each other — yesterday's weather, the next village. It makes ordinary statistics overconfident, because near-duplicates are counted as independent evidence.",
  },
  sensitivity: {
    term: "sensitivity (analysis)",
    plain: "Changing an assumption on purpose to see how much the answer moves. If a conclusion depends on a choice nobody can justify, this is what exposes it.",
  },
  log1p: {
    term: "log transform",
    plain: "Compressing a scale so that large values stop dominating. It helps a model fit, and it also drags predictions toward the middle — which matters when the extremes are the thing you cared about.",
  },

  // ── remote sensing, in passing ──────────────────────────────────────────
  composite: {
    term: "composite",
    plain: "Something assembled from several parts. A composite image is built from several satellite passes over the same place, each pixel taken from the passes that saw it clearly (its latest clear view, say, or the middle value of its clear views); a composite index combines several indicators into one number. Composites built by different rules are not comparable, even from the same inputs.",
  },
  raster: {
    term: "raster",
    plain: "A grid of cells covering the ground, each holding one measurement. The cell size sets the finest thing the data can possibly show.",
  },
  orbit: {
    term: "orbit (ascending/descending)",
    plain: "Whether the satellite passed heading north or south. It looks from a different angle each way, so the two are processed separately and combined only deliberately.",
    // "from orbit" is ordinary English, and a numbered orbit is a relative orbit.
    match: ["ascending and descending", "ascending orbit", "descending orbit", "ascending pass",
            "descending pass", "orbits normalised", "orbit direction"],
  },
  "sun-synchronous": {
    term: "sun-synchronous orbit",
    plain: "An orbit tilted just enough that the Earth's bulge swings it round once a year, keeping pace with the sun. A satellite on it passes over any one place at about the same local time on every pass, so the light is alike from one picture to the next.",
    match: ["sun-synchronous"],
  },
  geostationary: {
    term: "geostationary orbit",
    plain: "An orbit over the equator so high that one lap takes exactly as long as one turn of the Earth (measured against the stars, 23 hours 56 minutes). A satellite there stays above the same spot and watches the same half of the planet all the time, from so far away that it sees far less detail than a low satellite.",
    match: ["geostationary"],
  },
  dB: {
    term: "decibel (dB)",
    plain: "A ratio on a compressed scale, used for radar strength. Because it is compressed, averaging decibels is not the same as averaging the underlying signal — and doing it the wrong way biases whole regions.",
  },

  // ── how a satellite picture is made (the satellite atlas, /learn/satellites/) ──
  reflectance: {
    term: "reflectance",
    plain: "The share of the sunlight falling on a surface that it sends back, from 0 (none) to 1 (all). Satellites store it as whole numbers, and each product says how to turn them back into reflectance.",
  },
  band: {
    term: "band",
    plain: "One range of wavelengths that an instrument records on its own, such as blue, red or near-infrared light. Each band gives every pixel one number.",
    // "band" is ordinary English (a confidence band, a band of provinces): only these count.
    match: ["for each band", "spectral band", "spectral bands", "colour band", "colour bands", "imagery bands"],
  },
  "near-infrared": {
    term: "near-infrared",
    plain: "Light just beyond red, invisible to the eye. Healthy leaves reflect it strongly, which is why it is used to map plants.",
    match: ["near-infrared", "near infrared"],
  },
  "false colour": {
    term: "false colour",
    plain: "A picture that shows light we cannot see, such as near-infrared, in a colour we can. In the usual false-colour picture, plants look red.",
    match: ["false colour", "false-colour"],
  },
  "top of the atmosphere": {
    term: "top of the atmosphere",
    plain: "What a satellite records before any correction: the sunlight reflected by the ground, plus the light that air and haze scatter back on the way.",
    match: ["top of the atmosphere", "top-of-atmosphere"],
  },
  "atmospheric correction": {
    term: "atmospheric correction",
    plain: "The step that estimates the light scattered by air and haze and takes it out, to give reflectance at the ground. It rests on an estimate of the haze, so it is wrong where that estimate is.",
  },
  swath: {
    term: "swath",
    plain: "The width of the strip of ground a satellite records on one pass. A wide swath sees each place more often, usually in less detail.",
  },
  nadir: {
    term: "nadir",
    plain: "The point on the ground directly below a satellite. A scanning instrument's pixels are smallest there and grow towards the edges of its swath.",
  },
  "bow-tie effect": {
    term: "bow-tie effect",
    plain: "At the edges of a scanning instrument's swath, each sweep covers a longer strip than it does below the satellite, so neighbouring sweeps overlap, in a shape like a bow tie. VIIRS deletes the overlapping rows before it sends its data down.",
    match: ["bow-tie", "bow tie"],
  },
  "full disk": {
    term: "full disk",
    plain: "The whole face of the Earth as a geostationary satellite sees it, from one edge to the other.",
    match: ["full disk", "full-disk"],
  },
  limb: {
    term: "limb",
    plain: "The edge of the Earth's disk as a satellite sees it. Near it the ground is seen almost edge-on, so pixels stretch and the view passes through far more air.",
    // "limb" also means a part of a legal test: only these count.
    match: ["the limb", "Earth's limb"],
  },
  reprojection: {
    term: "reprojection",
    plain: "Moving pixels from an instrument's own geometry onto a map grid. It cannot add detail: where pixels are larger than the map's cells, the same value is repeated.",
    match: ["reprojection", "reprojected"],
  },
  mosaic: {
    term: "mosaic",
    plain: "A picture stitched together from several passes, each pixel taken from a pass that saw it clearly. Neighbouring pixels can come from different days.",
  },
  altimetry: {
    term: "altimeter, altimetry",
    plain: "Measuring height by timing a radar or laser pulse to the surface straight below and back: the height of the sea, of ice or of lakes.",
    match: ["altimeter", "altimeters", "altimetry"],
  },
  "morning orbit": {
    term: "morning or afternoon orbit",
    plain: "A sun-synchronous orbit named for the local time at which it crosses the equator in daylight. Weather agencies spread their satellites over early-morning, mid-morning and afternoon orbits, so that together they see the world several times a day.",
    match: ["morning orbit", "afternoon orbit", "mid-morning orbit", "early-morning orbit"],
  },
  "L-band": {
    term: "L-band, S-band and P-band",
    plain: "Radar wavelengths longer than C-band. The longer the wave, the deeper it passes into a forest canopy and the soil: L-band sees through much of a canopy and P-band reaches the trunks, while the shorter C-band and X-band mostly see the top.",
    match: ["L-band", "S-band", "P-band"],
  },
  "radio occultation": {
    term: "radio occultation",
    plain: "Measuring how much GPS and other navigation signals bend as they pass edge-on through the air, which gives the air's temperature and humidity at different heights.",
    match: ["radio occultation", "radio-occultation"],
  },
  CubeSat: {
    term: "CubeSat",
    plain: "A small satellite built from standard cube-shaped units; a 6U CubeSat is six units.",
  },
  "ground track": {
    term: "ground track",
    plain: "The line on the ground directly below a satellite's path. When it repeats, the satellite flies over exactly the same places again.",
    match: ["ground track", "ground tracks"],
  },
  "radar power": {
    term: "power (of a radar echo)",
    plain: "How strong the echo is, on an ordinary scale where twice the number means twice the energy. Radar pictures are often shown in decibels instead, which turn its huge range into small steps.",
    // "power" is ordinary English (purchasing power, power plants): only these count.
    match: ["echo power", "linear power", "power of the echo", "averages the power", "average the power"],
  },
  "nm, µm and GHz": {
    term: "nm, µm and GHz",
    plain: "Units for the waves an instrument records. Light is given by its wavelength, in nanometres (nm, millionths of a millimetre) or micrometres (µm, thousandths of a millimetre); radar and microwave signals by their frequency, in gigahertz (GHz): the higher the frequency, the shorter the wave.",
    // µm alone also measures particles (PM2.5), and "nm" is a common name in code: only these count.
    match: ["GHz", "MHz", "nanometres", "micrometres"],
  },

  // ── Indonesian institutions and surveys ─────────────────────────────────
  BPS: {
    term: "BPS",
    plain: "Badan Pusat Statistik, Indonesia's national statistics agency. Several cases here compare their results with its published figures.",
  },
  BMKG: {
    term: "BMKG",
    plain: "Indonesia's meteorology, climatology and geophysics agency — the official source for weather and earthquakes.",
  },
  BNPB: {
    term: "BNPB",
    plain: "Indonesia's national disaster management agency, which acts on flood, fire and earthquake information.",
  },
  Susenas: {
    term: "Susenas",
    plain: "Indonesia's national socio-economic household survey. It is what the official poverty rate is measured from, and its sample size sets the smallest area that figure can honestly describe.",
  },
  KSA: {
    term: "KSA",
    plain: "BPS's area sampling framework for rice — field observers reporting crop stage on sampled plots. It is the official harvest figure a satellite estimate has to answer to.",
  },
  GRDP: {
    term: "GRDP / PDRB",
    plain: "Gross regional domestic product: the economic output of one province or regency. Published annually, long after the year it describes, which is why a faster estimate is wanted.",
  },

  // ── terms the checker found in published prose, undefined ───────────────
  Bayesian: {
    term: "Bayesian",
    plain: "An approach that starts from what was already believed and updates it with new evidence, ending with a range of plausible answers rather than a single number.",
  },
  ensemble: {
    term: "ensemble",
    plain: "Running the same model many times with slightly different starting points, and reading the spread of results as the uncertainty.",
  },
  coherence: {
    term: "coherence",
    plain: "How closely two signals agree. In radar it is how stable an echo stays between two passes: high coherence means the ground has not changed much, which is what makes measuring millimetres of movement possible, and vegetation destroys it.",
  },
  speckle: {
    term: "speckle",
    plain: "The grainy noise in every radar image, as strong as the signal itself in a single pixel. It is why radar measurements are averaged over an area before they mean anything.",
  },
  zonal: {
    term: "zonal statistics",
    plain: "Summarising a grid of measurements inside a boundary — the average brightness within one regency, say. The boundary version matters: districts split over time, so the same name can mean different areas in different years.",
  },
  pemekaran: {
    term: "pemekaran",
    plain: "The splitting of an Indonesian district or province into new ones. It means a place's boundary changed, so a rise in any total may be an administrative event rather than a real one.",
  },
  Podes: {
    term: "Podes",
    plain: "Indonesia's village potential census — a periodic count of facilities and conditions in every village. It reaches below the level household surveys can describe.",
  },
  NDVI: {
    term: "NDVI",
    plain: "A greenness index from satellite imagery, high where leaves are dense. It saturates: beyond a certain thickness of canopy it stops distinguishing more growth.",
  },
  "fixed effects": {
    term: "fixed effects",
    plain: "Letting every place or year have its own baseline level, so the model compares within a place over time rather than between places. It removes differences it cannot see, and also removes the ability to say anything about them.",
  },

  // ── the eleven ops/assistant gaps found, September 2026 ─────────────────
  // A reader asked the assistant what RADD meant. It refused, correctly — the word was
  // nowhere in this file — and in refusing it pointed at a real hole: the forest case
  // used the acronym in published prose and never said what it stood for. Running the
  // check properly surfaced ten more of the same kind. Every one is an acronym a reader
  // meets on a written-for-anyone page, which is the page written for the person least
  // likely to already know it.
  RADD: {
    term: "RADD",
    plain: "Radar for Detecting Deforestation — a forest-loss alert built from radar rather than ordinary photography, so it keeps working through cloud and smoke, which is when forest is most often cleared. Alerts are published weekly.",
  },
  CAMS: {
    term: "CAMS",
    plain: "The Copernicus Atmosphere Monitoring Service, Europe's public service for the composition of the air. Where no ground sensor exists, what it offers is a model's estimate rather than a measurement — a different kind of number, and one worth labelling as such.",
  },
  EAC4: {
    term: "EAC4",
    plain: "CAMS's reanalysis of atmospheric composition: a physics model run over past years and pulled towards whatever observations existed at the time, producing a complete gridded record where real measurements are patchy. Complete is not the same as measured.",
  },
  FIRMS: {
    term: "FIRMS",
    plain: "NASA's Fire Information for Resource Management System, a near-real-time feed of hotspots detected from orbit. It records where a satellite saw heat — not what was burning, and not who lit it.",
  },
  DAAC: {
    term: "ORNL DAAC",
    plain: "One of NASA's subject archives, run at Oak Ridge National Laboratory, holding biogeochemical and land data. A citation ending in a DAAC is naming the archive that stores a dataset, not the instrument that produced it.",
  },
  HDX: {
    term: "HDX",
    plain: "The Humanitarian Data Exchange, run by the UN's humanitarian affairs office, where agencies publish datasets for a crisis or a country. It stores and versions other people's data rather than producing any of its own.",
  },
  "COD-AB": {
    term: "COD-AB",
    plain: "Common Operational Dataset – Administrative Boundaries: the boundary set humanitarian agencies agree to share for a country so that everybody's maps line up. It is chosen so figures can be compared, which is not always the same as being the most current boundary.",
  },
  KRL: {
    term: "KRL",
    plain: "Kereta Rel Listrik, Greater Jakarta's electric commuter rail. The oldest and by far the longest of the region's rail networks, reaching well past the city into Bogor, Bekasi and Tangerang, and the only one most commuters can actually reach.",
  },
  MRT: {
    term: "MRT",
    plain: "Jakarta's metro, opened in 2019. Newer and far shorter than the commuter rail, so the number of people living near it is small next to the size of the region.",
  },
  LRT: {
    term: "LRT",
    plain: "Light rail — two separate short systems in Greater Jakarta, one run by the city and one by the national operator. Smaller again in reach than the metro.",
  },
  PDNS: {
    term: "PDNS",
    plain: "Pusat Data Nasional Sementara, Indonesia's interim national data centre, which was hit by a ransomware attack in June 2024.",
  },

  // ── ADDED FROM READER TESTING, 2026-09-05 ──────────────────────────────
  // Each term below was named by a reader persona as a word they did not know, in at least
  // two of three runs. That bar exists because a single run's list of unknown terms shared
  // no words at all with the next run's: the count reproduced, the list did not, so only
  // what recurs is acted on.
  //
  // "regency" is the one that matters and the one this file made hardest to see. kabupaten
  // was already defined, IN TERMS OF the word regency, while regency itself had no entry —
  // the glossary explained the Indonesian word to a reader who could not look up the
  // English one, on four plain pages that use it throughout.
  regency: {
    term: "regency",
    plain: "The English name for a kabupaten: the administrative level below a province, and the level Indonesia publishes most official statistics at. A regency is not a city — cities are counted separately here, and on several of these cases they behave differently enough to be reported on their own.",
  },
  "average precision": {
    term: "average precision",
    plain: "One number for how well a ranking puts the rare thing near the top, across every cut-off at once. It is the measure to ask for when what is being predicted is uncommon — a fire, a harvest week — because a score that can be earned by answering \"no\" to everything will not survive it.",
  },
  IGS14: {
    term: "IGS14",
    plain: "The global reference frame that satellite positions are measured against. Ground movement only means something relative to a frame: a place can be sinking against IGS14 while looking perfectly still against a nearby marker that is sinking with it.",
  },
  "affine transformation": {
    term: "affine transformation",
    plain: "A fixed stretch and shift applied to a whole set of coordinates at once — the same correction everywhere, with no bending. It lines one survey up with another, and by construction it cannot absorb an error that varies from place to place.",
  },
  // ── Indonesian administrative units ─────────────────────────────────────
  kabupaten: {
    term: "kabupaten",
    plain: "An Indonesian regency — the administrative level below a province, and the level most official statistics are published at.",
  },
  kecamatan: {
    term: "kecamatan",
    plain: "An Indonesian sub-district, below a regency. Official poverty figures are not published at this level, which is why estimating them there is both useful and risky.",
  },
  concession: {
    term: "concession",
    plain: "In land use, a licensed area a company may operate in — for palm, timber or mining. Who holds which concession is often not public, which limits what can be attributed to whom.",
  },

  // ── terms the articles use and nothing defined, found by ops/glossary undefined ──
  //
  // Written from how each one is actually used in the article that uses it, not from the
  // term alone. Several are this site's own coinages rather than field vocabulary — a
  // reader will not find "alert budget" or "receptor-day" in a textbook, which is exactly
  // why leaving them undefined was the worse option.
  "cell-day": {
    term: "cell-day",
    plain: "One grid square on one day — a unit for scoring a daily forecast made on a grid. Almost none of them contain the event being predicted, which is why plain accuracy is a useless measure.",
  },
  "alert budget": {
    term: "alert budget",
    plain: "How many places you are willing to send someone to check. Fixing it in advance asks a fairer question than \u201chow accurate is the model\u201d: out of the alerts a team can actually act on, how many are real.",
  },
  "receptor-day": {
    term: "receptor-day",
    plain: "One place on one day, taken as the point smoke arrived at. Trajectories are run backwards from it to ask where that air had been, so the count of receptor-days is the number of separate arrival events tested.",
  },
  "episode days": {
    term: "episode days",
    plain: "The days a haze episode was actually running, as opposed to every day in the calendar. Scoring only these avoids flattering a method with the many quiet days it would get right by saying nothing happened.",
  },
  // The whole phrase: a bare "half-width" is also half a confidence interval.
  "ensemble half-width": {
    term: "ensemble half-width",
    plain: "How far apart a bundle of trajectories has spread by a given travel time \u2014 the distance from their own centre. It is the honest error bar on \u201cthe smoke came from there\u201d, and it grows with travel time.",
  },
  "day lead": {
    term: "lead time",
    plain: "How far ahead a warning is issued. A one-day lead is a far easier problem than a seven-day lead, so a skill figure means nothing until you know which one it was measured at.",
  },
  "day-of-year": {
    term: "day-of-year climatology",
    plain: "A baseline that predicts each date from what usually happens on that date \u2014 the average of past years, with no knowledge of this year at all. Beating it is the minimum a forecasting model has to do to be worth running.",
  },
  "fire-occurrence": {
    term: "fire occurrence",
    plain: "Whether a fire started in a place on a day \u2014 a yes-or-no event, not an area burned or an amount of smoke. Predicting occurrence and predicting severity are different problems with different baselines.",
  },
  "station-hours": {
    term: "station-hour",
    plain: "One monitoring station for one hour, the unit air-quality forecasts are scored on. A large count of station-hours can come from a handful of stations over a long period, so the count alone does not tell you how many places were covered.",
  },
  "co-located": {
    term: "co-located",
    plain: "Two instruments placed close enough together to be measuring the same air, so their readings can be compared directly. Without it, a disagreement between sensors cannot be told apart from a real difference between places.",
  },
  "absolute error": {
    term: "mean absolute error",
    plain: "The average size of the mistakes, ignoring whether each was too high or too low. It is in the same units as the thing being predicted, which makes it easier to judge than a squared measure.",
  },
  "asset index": {
    term: "asset index",
    plain: "A score built from what a household owns \u2014 roof material, a motorbike, a fridge. It is a stand-in for wealth that a survey can collect quickly, and it is not the same thing as income or spending.",
  },
  "wealth index": {
    term: "wealth index",
    plain: "The same idea as an asset index, as published by the DHS household surveys. Models predict it far better than they predict what people actually spend, which is the distinction most satellite-poverty claims blur.",
  },
  "poverty headcount": {
    term: "poverty headcount",
    plain: "The share of people below the poverty line \u2014 a count of who falls short, not a measure of how far short they fall. Two districts with the same headcount can have very different depths of poverty.",
  },
  "monetary headcount": {
    term: "monetary headcount",
    plain: "A poverty count defined by money \u2014 spending or income against a line \u2014 rather than by assets. It is the harder thing to see from orbit, because a satellite sees what a place looks like, not what its households can afford.",
  },
  "nominal poverty": {
    term: "nominal poverty line",
    plain: "The poverty line in plain rupiah, before adjusting for prices differing between places. Two regencies on the same nominal line are not equally poor if one is far more expensive to live in.",
  },
  "price level": {
    term: "price level",
    plain: "How expensive it is to live in a place, relative to elsewhere. Ignoring it makes remote areas look richer than they are, because the same money buys less there.",
  },
  "explained variance": {
    term: "explained variance",
    plain: "How much of the variation in the thing being predicted the model accounts for. It depends on what is being predicted: the same inputs can explain much of one measure and little of another, so the figure means little without its target.",
  },
  "feature families": {
    term: "feature family",
    plain: "A group of inputs of the same kind \u2014 all the measures from one satellite product, say, or all the land-cover measures. Grouping them shows whether a model leans on one source or genuinely combines several.",
  },
  "rank correlation": {
    term: "rank correlation",
    plain: "Agreement about order rather than about values \u2014 whether two measures put the same places at the top, regardless of the numbers attached. Useful when the units are not comparable and only the ranking is being claimed.",
  },
  "cross-section": {
    term: "cross-section",
    plain: "A comparison across places at one moment in time, as opposed to following the same place as it changes. The two answer different questions, and a relationship visible across places often weakens within one.",
  },
  "log lights": {
    term: "log lights",
    plain: "Night-light brightness on a logarithmic scale, so a doubling counts the same whether it starts from dim or bright. It is what makes the relationship with economic output roughly a straight line.",
  },
  "cumulative-opportunity": {
    term: "cumulative-opportunity measure",
    plain: "A count of what you can reach within a time limit \u2014 jobs within a set travel time, say. It is a count inside a boundary, so it says nothing about how much better the near destinations are than the far ones.",
  },
  "population-weighted": {
    term: "population-weighted",
    plain: "An average in which places count in proportion to how many people live there, rather than every area counting equally. Without it, an empty district can pull a regional figure as hard as a crowded one.",
  },
  "land subsidence": {
    term: "land subsidence",
    plain: "Ground sinking, usually because water has been pumped out from under it. It is measured against a fixed reference, and confusing it with rising sea level is the most common way its consequences get double-counted.",
  },
  "elevation model": {
    term: "digital elevation model",
    plain: "A grid of ground heights. Every one has a vertical resolution, so a place can appear to stop sinking simply because the change has become smaller than the model can round to.",
  },
  "low-ground share": {
    term: "low-ground share",
    plain: "The fraction of a neighbourhood lying below a chosen height. It is a measure of exposure to flooding, not of how fast the ground is sinking; the two need not go together.",
  },
  "per-municipality": {
    term: "per-municipality",
    plain: "Reported one figure per municipality rather than per neighbourhood. A municipal average hides most of the local variation that matters for exposure.",
  },
  "primary-forest": {
    term: "primary forest",
    plain: "Forest that has not been cleared and regrown, as marked by a fixed baseline map. Alerts here are only raised inside that mask, so clearing outside it is invisible to the system by design.",
  },
  "oil-palm": {
    term: "oil palm",
    plain: "The plantation crop that replaced much of Indonesia's lowland forest. Mapping its extent is contested: published maps disagree with each other by more than the change being measured in some years.",
  },
  "detection domain": {
    term: "detection domain",
    plain: "The area a system can actually see \u2014 where its alerts are possible at all. A skill figure computed inside it says nothing about what happens beyond it, and the fraction of the subject lying outside is the first thing to ask for.",
  },
  "size floor": {
    term: "size floor",
    plain: "The smallest clearing a system will report. It flatters accuracy quietly: excluding small events removes most of the hard cases, so part of any headline skill is the floor rather than the method.",
  },
  "linkage check": {
    term: "linkage check",
    plain: "A test of whether two records really refer to the same thing \u2014 an alert and a mill, a row and a place. Weak linkage produces confident findings about relationships that were never established.",
  },
  "catchment share": {
    term: "catchment share",
    plain: "The proportion of something falling within a mill's plausible sourcing radius. Filtered and unfiltered versions of the same figure can differ enormously, so which one is being quoted matters.",
  },
  "double-cropping": {
    term: "double-cropping",
    plain: "Growing two rice harvests on the same field in one year. Detectors trained on the seasonal rise and fall of the canopy see double-cropped fields far more easily than single-cropped ones, which biases where they work.",
  },
  "canopy swing": {
    term: "canopy swing",
    plain: "How much the crop canopy rises and falls through a season, as radar sees it. A large swing is what makes a harvest detectable; a flat one hides it, whatever the field is actually doing.",
  },
  "late bias": {
    term: "late bias",
    plain: "A detector that reports events consistently later than they happened. It is more tractable than random error, because an offset that always runs the same way can be corrected once it is measured.",
  },
  "economic complexity": {
    term: "economic complexity",
    plain: "A ranking of economies by how many distinct and rare things they export, used as a predictor of future growth. It describes what a country already makes, and does not by itself say what it should make next.",
  },
  "complexity rank": {
    term: "complexity rank",
    plain: "A country's position in the economic-complexity ordering. A rank moves when other countries move, so a change in it is not evidence that anything changed at home.",
  },
  "product space": {
    term: "product space",
    plain: "A map of which products tend to be exported by the same countries, used to argue which industries a country could plausibly move into next. Nearness in it is a statistical regularity, not a plan.",
  },
  "world crawl": {
    term: "world crawl",
    plain: "GDELT's global sweep of news for a period \u2014 the denominator everything else is measured against. When the crawl itself shrinks, a story can appear to fade while nothing about its coverage changed.",
  },
  "state wire": {
    term: "state wire",
    plain: "A state-owned news agency's feed. It is tracked separately because its volume responds to official attention rather than to reader interest, and mixing it into a total blurs the distinction.",
  },
  "event layer": {
    term: "event layer",
    plain: "GDELT's extracted list of who-did-what-to-whom, derived automatically from news text. It is a layer of inference over the articles, so its errors are not the same as errors in the reporting underneath.",
  },
  "machine-translated": {
    term: "machine-translated",
    plain: "Text rendered into English by software before analysis. Tone and sentiment measured downstream of translation inherit whatever the translation flattened, which matters most for the languages it handles worst.",
  },
  // ── economic complexity, the vocabulary of the trade case ───────────────────────
  //
  // Found by asking why that article rendered nine terms when haze renders forty-two. The
  // answer was not that it is plainer: ECI appears twelve times, the Atlas twenty-three,
  // RCA five, and none of them was defined. The compound check could not see them — two
  // are acronyms and one is a proper name — which is a real limit of that check, not a
  // sign there was nothing to find.
  ECI: {
    term: "ECI (Economic Complexity Index)",
    plain: "A single score ranking each country by how many distinct and hard-to-make things it exports. It is built from trade data alone \u2014 it knows nothing about schools, institutions or wages \u2014 and a country's position moves when other countries move.",
  },
  RCA: {
    term: "RCA (revealed comparative advantage)",
    plain: "Whether a country exports more of a product than its size would suggest \u2014 its share of that product against the world's. Above 1 means it is a relative specialist. It says nothing about profit, or about whether the specialising is a good idea.",
  },
  Atlas: {
    term: "Atlas of Economic Complexity",
    plain: "Harvard's published rankings and product maps, the reference version of these measures. Comparing against it is how a rebuilt index is checked; agreeing with it is not independent evidence that the method is right.",
  },
  "standard deviation": {
    term: "standard deviation",
    plain: "The usual distance of values from their average \u2014 a measure of spread rather than of level. Two rankings with the same mean can differ enormously in how far apart the places are.",
  },
  "export basket": {
    term: "export basket",
    plain: "The mix of products a country actually sells abroad, taken as a whole rather than one commodity at a time. Complexity measures are statements about the basket, so a single large export can move the score without the basket having changed much.",
  },
  Herfindahl: {
    term: "Herfindahl index",
    plain: "A concentration measure: the sum of squared shares. High means a few products or partners dominate, which is the thing a diversification argument is trying to reduce.",
  },
  peat: {
    term: "peatland",
    plain: "Waterlogged ground made of partly decayed plants, holding enormous amounts of carbon. Drained peat burns underground for weeks and is very hard to extinguish.",
  },

  // ── El Niño and the rice harvest, the vocabulary of the el-nino-rice case ───────────
  "El Niño": {
    term: "El Niño",
    plain: "A warming of the sea surface across the central and eastern tropical Pacific that returns every few years and shifts rainfall and temperature around the world. Over much of Southeast Asia it tends to bring a drier, longer dry season and later rains; it does not mean every place dries out equally.",
  },
  "Niño 3.4": {
    term: "Niño 3.4",
    plain: "The traditional gauge of El Niño: how much warmer or cooler than normal the sea surface is over one box of the central Pacific, in degrees; the bigger the positive number, the stronger the El Niño. Since February 2026 NOAA's official index has been the relative one (RONI), which takes out the warming of the whole tropical ocean, so a traditional reading can look stronger than the official one.",
  },
  ONI: {
    term: "ONI",
    plain: "NOAA's Oceanic Niño Index: the Niño 3.4 reading averaged over three months, which agencies used to declare an El Niño or La Niña until NOAA replaced it with the relative index (RONI) in February 2026.",
  },
  dasarian: {
    term: "dasarian",
    plain: "BMKG's ten-day period: the first ten days of a month, the second ten, and the rest of the month. BMKG dates the start of the rains in dasarian, so being one dasarian off means being about ten days off.",
  },
  "rainy-season onset": {
    term: "rainy-season onset",
    plain: "The date the rainy season starts (the onset): the start of the season, not of one storm. Each weather agency has its own rule, usually a run of wet days or wet ten-day periods, so that a single early shower does not count.",
  },
  CHIRPS: {
    term: "CHIRPS",
    plain: "A rainfall record built from satellite images of cloud tops blended with rain gauges, every five days over more than four decades at a few kilometres' detail. It is less reliable over steep mountains and where few gauges report.",
  },
  paddy: {
    term: "paddy",
    plain: "A flooded rice field, and the word for unhusked rice grain. A paddy map shows where rice grows, so rainfall can be averaged over the fields rather than over forest and town.",
  },
  "harvested area": {
    term: "harvested area",
    plain: "The land harvested in a period, counted once per crop, so a field cropped twice a year counts twice. It is not the amount of rice: a poor crop on the same land still counts in full.",
  },
  "placebo test": {
    term: "placebo test",
    plain: "Running the same analysis where the effect should not exist, for example giving earlier years the pattern of a later event. If it still finds an effect, the method is picking up something else.",
  },
  "permutation test": {
    term: "permutation test",
    plain: "A way to ask whether a result could be luck: shuffle the thing being tested many times, rerun the analysis on each shuffle, and count how often chance does as well as the real data.",
  },
  "Conley errors": {
    term: "Conley errors",
    plain: "A measure of uncertainty that allows neighbouring places to share weather, rivers and markets. Treating nearby regencies as independent would make a result look more certain than it is.",
  },
  "minimum detectable effect": {
    term: "minimum detectable effect",
    plain: "The smallest true effect a study had a fair chance of finding with the data it had. A real effect smaller than that can easily come out as 'no effect'.",
  },
  "pre-registration": {
    term: "pre-registration",
    plain: "Writing down the checks and what counts as passing before the results exist, and keeping that record public, so a pass mark cannot be moved after the answer is known.",
  },
  "import parity": {
    term: "import parity",
    plain: "What rice would cost if bought on the world market: the world price turned into rupiah. A domestic price far above it means the home market is held apart from the world one.",
  },
  "season zone": {
    term: "season zone",
    plain: "An area BMKG treats as sharing one pattern of rainy and dry seasons (zona musim). BMKG publishes each zone's normal start date and its forecasts, not a measured start date for each year.",
  },
  "leave-one-year-out": {
    term: "leave-one-year-out",
    plain: "Testing a prediction on each year in turn after fitting it to all the other years, so no year helps to predict itself.",
  },
  "skill score": {
    term: "skill score",
    plain: "How much better a prediction does than a simple benchmark, as a share of the benchmark's error. Zero means no better; below zero means worse than the benchmark. Used loosely, \"skill\" means real predictive ability, measured on cases the model did not see.",
  },
  climatology: {
    term: "climatology",
    plain: "The benchmark of assuming this year will look like the recent average. A forecast that cannot beat it has added nothing.",
  },
  detrended: {
    term: "detrended",
    plain: "With the slow drift over decades taken out, so a long-term change is not mistaken for a year-to-year effect.",
  },
  ENSO: {
    term: "ENSO",
    plain: "The El Niño–Southern Oscillation: the Pacific's swing between El Niño, neutral years and La Niña, its cool opposite. An ENSO-neutral year is one with neither.",
  },
  "Holm adjustment": {
    term: "Holm adjustment",
    plain: "A correction for testing several things at once: each extra test raises the chance that one passes by luck, so the bar each must clear is raised to match.",
  },
  OISST: {
    term: "OISST",
    plain: "NOAA's weekly record of sea-surface temperature from satellites, ships and buoys, which the weekly Niño 3.4 readings come from.",
  },
  NOAA: {
    term: "NOAA",
    plain: "The United States' ocean and atmosphere agency. It publishes the standard El Niño indices and much of the world's satellite climate data.",
  },
  anomaly: {
    term: "anomaly",
    plain: "The difference between a value and its normal for that place and time of year: how many days later than usual the rains started, say, or how much warmer than usual the sea is.",
  },
  "80% range": {
    term: "80% range",
    plain: "The span a value should fall inside eight times in ten if the method's assumptions hold. When they are stretched, for instance by a season unlike any on record, it will miss more often.",
  },
  "central estimate": {
    term: "central estimate",
    plain: "The middle of an estimated range: the single most likely value under the method's assumptions, not a promise.",
  },
  backtest: {
    term: "backtest",
    plain: "Testing a forecasting method on past periods as if it had been run at the time, using only what was known then.",
  },
  pentad: {
    term: "pentad",
    plain: "A five-day period. Rainfall records such as CHIRPS are published in pentads, six to a month; two pentads make a ten-day period.",
  },
  censored: {
    term: "censored",
    plain: "Known only to lie past a limit. A season whose rains had not started by the end of the search window is recorded at the window's end and flagged, rather than dropped or guessed.",
  },
  extrapolation: {
    term: "extrapolation",
    plain: "Using a pattern beyond the range of the data it was fitted on. The further out it goes, the less the past can say about whether the pattern still holds.",
  },
  PIHPS: {
    term: "PIHPS",
    plain: "Bank Indonesia's daily survey of food prices in markets across the country. Its terms do not allow the series to be republished, so these pages show only what a model made of it.",
  },
  // ── rainy seasons, radar planting and the agencies behind them (Rice Season Watch) ──
  RONI: {
    term: "RONI",
    plain: "The relative Oceanic Niño Index: how much warmer the central Pacific is than the tropical oceans as a whole, so that every ocean warming together is not mistaken for El Niño. It is NOAA's official El Niño index, in place of the classic ONI.",
  },
  PAGASA: {
    term: "PAGASA",
    plain: "The Philippine weather agency. Each year it declares when the rainy season has started over the western Philippines, using rainfall and wind at a set of stations.",
  },
  TMD: {
    term: "TMD",
    plain: "The Thai Meteorological Department, Thailand's weather agency. Each year it announces the start of the rainy season for upper Thailand.",
  },
  OAE: {
    term: "OAE",
    plain: "Thailand's Office of Agricultural Economics. Among its crop statistics is the share of each province's rice planted in each month.",
  },
  PSA: {
    term: "PSA",
    plain: "The Philippine Statistics Authority, the national statistics office. It reports rice area harvested by province and quarter, not planting dates.",
  },
  NSO: {
    term: "NSO",
    plain: "Viet Nam's national statistics office (formerly the General Statistics Office). It reports rice area, yield and production by province and season.",
  },
  "Nam Bộ": {
    term: "Nam Bộ",
    plain: "Southern Viet Nam: the South East and the Mekong Delta together. Its weather station declares when the region's rainy season has started.",
  },
  "summer-autumn crop": {
    term: "summer-autumn crop",
    plain: "In the Mekong Delta, the rice crop (vụ Hè Thu) sown around the end of the dry season, often with river and canal water, and harvested in the middle of the year.",
  },
  "winter-spring crop": {
    term: "winter-spring crop",
    plain: "The Mekong Delta's main rice crop (vụ Đông Xuân), sown towards the end of the year after the floods and harvested in spring. It is usually the largest and highest-yielding crop.",
  },
  "major rice": {
    term: "major rice",
    plain: "Thailand's main rice crop (na pi), grown in the rainy season. Where fields are irrigated its planting does not have to wait for the rains. The second crop (na prang) grows in the dry season, mostly on irrigated land.",
  },
  "cropping intensity": {
    term: "cropping intensity",
    plain: "How many rice crops a field carries in a year: one, two or three. Official statistics estimate it as the area sown in all seasons divided by the area of the main season.",
  },
  "preliminary rainfall": {
    term: "preliminary rainfall",
    plain: "The first version of a rainfall estimate, released within days from few rain gauges. It is replaced weeks later by the final version, which can differ.",
  },
  provisional: {
    term: "provisional",
    plain: "Not final yet: a figure or a date that rests partly on early data and may change when the final data arrive.",
  },
  "first call": {
    term: "first call",
    plain: "The first date a daily check gives for the start of the rains in a place, using early rain data. It is saved with the time, so it can be compared with the final data later.",
  },
  "cell share": {
    term: "cell share",
    plain: "The share of a district's rainfall grid cells that meet a rule on the same day. It stands in for rules that require a share of weather stations to meet them, since gridded rain has no stations.",
  },
  "area mean": {
    term: "area mean",
    plain: "Rainfall averaged over a whole district and treated as if it were one station. Averaging makes light rain look more common, since some part of a district is almost always wet.",
  },
  "terrain-corrected": {
    term: "terrain-corrected",
    plain: "Radar backscatter adjusted for the slope of the ground and the angle of view, so that values from different passes and places can be compared.",
  },
  "relative orbit": {
    term: "relative orbit",
    plain: "One of the repeating tracks a radar satellite flies. Images from the same track see the ground from the same angle, so they are compared with each other and not mixed with other tracks.",
  },
  prominence: {
    term: "prominence",
    plain: "How far a dip in a curve stands below the lower of the two rises around it. It separates a real dip, such as a field being flooded for planting, from small wiggles.",
  },
  "running median": {
    term: "running median",
    plain: "Each value replaced by the middle one of itself and its neighbours. It removes single spikes without moving the real turns in a series.",
  },
  CNN: {
    term: "CNN",
    plain: "A convolutional neural network: a model that learns to recognise shapes by sliding small learned filters along a sequence or an image. It is only as good as the kind of data it was trained on.",
  },
  "Pearson correlation": {
    term: "Pearson correlation",
    plain: "How closely two series rise and fall together along a straight line. Unlike a rank correlation it uses the values themselves, so a few large values can dominate it.",
  },
  crosswalk: {
    term: "crosswalk",
    plain: "A table that maps old units to new ones when boundaries change, so a series can be carried across the change without mixing areas.",
  },
  geoBoundaries: {
    term: "geoBoundaries",
    plain: "An open database of administrative boundaries for every country. Each layer keeps its own source and licence.",
  },
  "pass mark": {
    term: "pass mark",
    plain: "The value a result had to reach, written down before the data were compared, so that the verdict cannot be adjusted afterwards.",
  },
  "pilot area": {
    term: "pilot area",
    plain: "A small area chosen to try a method before using it more widely. Results there show whether the method works in that place, not across a whole region.",
  },
  "viewing track": {
    term: "viewing track",
    plain: "One of the fixed paths a satellite flies over a place. Images from the same track see the ground from the same angle; most places are crossed by more than one track.",
  },
  DJF: {
    term: "DJF, JAS",
    plain: "Three-month seasons named by their months' first letters: DJF is December, January and February; JAS is July, August and September. Pacific indices are averaged over such seasons.",
  },
  "Sentinel-1A": {
    term: "Sentinel-1A, 1C and 1D",
    plain: "The individual Sentinel-1 radar satellites. Sentinel-1A, the oldest, has stopped; 1C and 1D carry on. Each passes over the same place on a fixed cycle, so the number flying decides how often a place is seen.",
  },

  // ── air across ASEAN: ground monitors, a chemistry model, and how an estimate is scored ─────
  "PM2.5": {
    term: "PM2.5",
    plain: "Fine particles in the air, small enough to be breathed deep into the lungs; the name gives their largest size in micrometres. It is reported as a mass per cubic metre of air, averaged over an hour or a day.",
  },
  "µg/m³": {
    term: "µg/m³",
    plain: "Micrograms per cubic metre: the mass of particles in a cubic metre of air, the usual unit for fine-particle pollution.",
  },
  NO2: {
    term: "NO2",
    plain: "Nitrogen dioxide, a gas that comes mostly from vehicle exhausts and burning fuel. It is measured by some monitors and not others, so it is often missing where particles are measured.",
  },
  "GEOS-CF": {
    term: "GEOS-CF",
    plain: "NASA's global model of atmospheric chemistry. It computes air pollution from emissions, weather and chemistry instead of measuring it, so it has a number for every place, including places with no monitor — but that number is an estimate, not a measurement.",
  },
  replay: {
    term: "replay",
    plain: "A model run that re-creates past days using the best available record of the weather, instead of forecasting them. It is published some time after the days it covers.",
  },
  "physics model": {
    term: "physics model",
    plain: "A model that computes a quantity from physical laws and its inputs — emissions, winds, chemistry — rather than learning it from measurements. Its errors come from the inputs and the simplifications, and they can be steady in one place and different in another.",
  },
  "reference monitor": {
    term: "reference monitor",
    plain: "A government-grade air monitor, calibrated and maintained to a standard. Its readings are treated as the ground truth that models and cheaper sensors are judged against.",
  },
  "low-cost sensor": {
    term: "low-cost sensor",
    plain: "An inexpensive air sensor that estimates particles from how they scatter light. It tends to read high in humid air, so its readings are usually corrected against a reference monitor nearby.",
  },
  OpenAQ: {
    term: "OpenAQ",
    plain: "An open platform that gathers air-quality measurements from governments and other networks worldwide and serves them in one format. Each network's own terms still apply to its data.",
  },
  AirNow: {
    term: "AirNow",
    plain: "The US government's air-quality data service. Abroad, it publishes the readings of monitors at US embassies and consulates, which in some cities are the only reference monitors.",
  },
  Air4Thai: {
    term: "Air4Thai",
    plain: "Thailand's national air-quality network and website, run by the Pollution Control Department.",
  },
  "NASA POWER": {
    term: "NASA POWER",
    plain: "A NASA service that gives daily weather — rain, wind, temperature, humidity, sunshine — at any point on Earth, taken from a weather model's reconstruction of the past.",
  },
  "station-day": {
    term: "station-day",
    plain: "One monitor on one day: the unit in which these scores are counted. A city with many monitors contributes many station-days for each calendar day.",
  },
  "boundary layer": {
    term: "boundary layer",
    plain: "The lowest layer of the atmosphere, stirred by the heat of the ground. Pollution released at the surface is diluted through it, so a shallow layer, as on still nights, means dirtier air.",
  },
  "aerosol optical depth": {
    term: "aerosol optical depth",
    plain: "How much the particles in a column of air dim sunlight passing through it. It is a sign of how hazy the whole column is, not a measure of the air people breathe at the ground.",
  },
  "least squares": {
    term: "least squares",
    plain: "Fitting a straight-line relationship by making the squared misses as small as possible. Simple and transparent; it cannot bend where the real relationship bends.",
  },
  LightGBM: {
    term: "LightGBM",
    plain: "A widely used software library for gradient boosting: many small decision trees, each correcting the errors of the ones before.",
  },
  "out-of-fold": {
    term: "out-of-fold",
    plain: "Estimated by a model that never saw that case: the data are split into groups, and each group is predicted by a model fitted on the others. It is how a model is scored on its own training data without grading it on answers it was shown.",
  },
  "conformal adjustment": {
    term: "conformal adjustment",
    plain: "A correction that widens or narrows a model's uncertainty range until, on cases the model was not fitted on, it holds the share it promises. It makes the range honest on average, not on every day.",
  },
  coverage: {
    term: "coverage",
    plain: "Used in two senses. For a stated range, the share of cases in which the measured value fell inside it: a range should cover about the share it promises, and much less means it is overconfident. For data, how much of a place or a period the measurements actually reach.",
  },
  "critical success index": {
    term: "critical success index",
    plain: "A score for warnings of events such as unhealthy days: hits divided by hits, misses and false alarms together. It ignores the days correctly left unflagged, so a warning cannot look good simply because most days are clean.",
  },
  "hit rate": {
    term: "hit rate",
    plain: "The share of real events that a warning caught.",
  },
  "false-alarm ratio": {
    term: "false-alarm ratio",
    plain: "The share of warnings that turned out to be wrong.",
  },
  "unlike-training score": {
    term: "unlike-training score",
    plain: "How far a day's conditions are from anything in a model's training data, measured as the average distance to the most similar training days. A high score is a warning that the model is being used beyond what it learned from.",
  },
  "nearest neighbours": {
    term: "nearest neighbours",
    plain: "The cases in a set that are most similar to a given one, judged by distance across their measured features.",
  },
  "burning season": {
    term: "burning season",
    plain: "The dry months when crop residue and forest are burned, and smoke spreads across whole regions. Where and when it peaks differs from one place to the next.",
  },

  aerosol: {
    term: "aerosol",
    plain: "Tiny particles or droplets suspended in the air, such as smoke, dust, sea salt and sulfate. Fine-particle pollution is the part of them small enough to breathe deep into the lungs.",
  },
  pooled: {
    term: "pooled",
    plain: "Counted over all the groups together, as one set, rather than group by group and then averaged. A pooled figure is dominated by the groups with the most cases.",
  },
  gain: {
    term: "gain",
    plain: "How much a model improves on a comparison model, usually as the share of the comparison's error it removes.",
  },
  commit: {
    term: "commit",
    plain: "A saved, dated version of a set of files in a version-control history. Its short code identifies exactly what the files contained at that moment.",
  },
};

/**
 * Drop the parts of an .astro source that are definitively not prose.
 *
 * Callers hand this the whole source, and it was matching terms out of the stylesheet
 * and out of HTML attributes. Sixteen definitions across ten pages were for terms the
 * reader never meets:
 *
 *   "baseline"  from `align-items: baseline` — any page with a flex row, so most
 *   "a look"    from `class="look"`
 *   "F1 score"  from an "F1" inside markup rather than text
 *
 * A glossary that defines terms the reader never met is worse than a missing one: on a
 * plain-language page it reintroduces exactly the jargon the page was written to avoid.
 *
 * A further nine came from property names inside interpolations — `{pooled.precision}`
 * and `{pooled.recall}` put both words in the rice article's glossary, on the one page
 * written specifically to state those two ideas without naming them.
 *
 * So brace groups are dropped too, but only those holding no markup. The distinction
 * matters: `{cond && (<p>…</p>)}` is a paragraph wrapped in braces, and a blanket
 * brace-strip deletes the paragraph along with the condition. Angle brackets are what
 * separates the two, which is why this runs before tags are removed.
 *
 * <script> is deliberately kept. fire-haze/index.astro builds real panel prose in a
 * template literal, and its only mentions of "Brier score" and "ERA5" live there;
 * stripping scripts silently removed two definitions a reader does need. Learned by
 * measuring the two variants against the rendered pages, not by reasoning about them.
 *
 * The honest limit: what a reader sees is the rendered page, and this only ever sees
 * the source. ops/review checks the rendered output against MUST_DEFINE, which is the
 * half of the problem source-scanning cannot reach.
 */
function proseOf(text) {
  let s = String(text)
    // A DEVELOPER'S NOTE IS NOT PROSE A READER MEETS. This was found by a reader asking
    // why GDELT — a news-event database belonging to another case entirely — was defined
    // on the rice page. Its only mention there is inside a /* … */ comment in an inline
    // <script>, explaining why external links open in a new tab and citing "one GDELT
    // link" as the inconsistency that prompted the rule. <script> is deliberately kept
    // (see below), so the note's text reached the matcher and the glossary offered a
    // reader a definition for a word that appears nowhere on the page.
    //
    // Block comments are stripped everywhere; line comments only where "//" opens a line,
    // because "https://" is a "//" in the middle of one and stripping to end-of-line
    // would eat the rest of every sentence containing a URL.
    // The lookbehind matters. rice-security/index.astro contains the live path
    // `web/public/data/*`, and a bare /\/\*/ treats that as a comment opener and
    // swallows the 205 characters up to the next */ — real prose, deleted from the
    // haystack, so a term mentioned in it would silently lose its definition. A genuine
    // opener is always preceded by whitespace, a brace or the start of a line.
    // A GLOBAL /* … */ STRIP CANNOT BE USED HERE, and using one deleted 68% of a page.
    // fire-haze/plain.astro has a comment opening inside its markup and another closing
    // inside its stylesheet; a non-greedy global match paired those two and removed the
    // 26,000 characters between them — every word of the article. The page's glossary
    // silently went from four terms to none, and two other cases lost terms too.
    //
    // So comments are removed only where they cannot span markup: Astro's own {/* … */},
    // which is a single well-formed node, and C-style comments INSIDE a script block,
    // rewritten in place. <script> itself has to survive — fire-haze builds real reader
    // prose in a template literal there, and stripping scripts loses two definitions.
    .replace(/\{\/\*[\s\S]*?\*\/\}/g, " ")                 // Astro comments
    .replace(/<script([^>]*)>([\s\S]*?)<\/script>/gi,
             (_m, attrs, code) =>
               `<script${attrs}>${code.replace(/\/\*[\s\S]*?\*\//g, " ")
                                      .replace(/^[ \t]*\/\/.*$/gm, " ")}</script>`)
    .replace(/^[ \t]*\/\/.*$/gm, " ")                     // whole-line JS comments
    .replace(/<!--[\s\S]*?-->/g, " ")                    // HTML comments
    .replace(/<style[^>]*>[\s\S]*?<\/style>/gi, " ");    // CSS declarations
  // Innermost-first, so nesting unwraps; three passes covers every page here and the
  // loop stops as soon as a pass changes nothing.
  for (let i = 0; i < 3; i++) {
    const next = s.replace(/\{[^{}<>]*\}/g, " ");        // a brace group with no markup is code
    if (next === s) break;
    s = next;
  }
  return s
    .replace(/<[^>]+>/g, " ")                            // tags, and every attribute with them
    .replace(/\s+/g, " ");
}

/** Every string inside the records a page renders, so prose built from them is scanned too. */
function stringsOf(x, out = []) {
  if (typeof x === "string") out.push(x);
  else if (Array.isArray(x)) for (const v of x) stringsOf(v, out);
  else if (x && typeof x === "object") for (const v of Object.values(x)) stringsOf(v, out);
  return out;
}

/**
 * Terms this text actually uses, in the order they are defined.
 *
 * `rendered` is the prose a page builds from its JSON records (sentences, rule texts,
 * labels): a term a reader meets only in record-built prose was invisible to a scan of
 * the source, so the page could use it without defining it. Pass the prose-bearing parts
 * of the records, not whole data files: every string passed is treated as read.
 */
export function glossaryFor(text, ...rendered) {
  const hay = (proseOf(text) + " " + stringsOf(rendered).join(" "))
    .replace(/\s+/g, " ")
    // NOTHING MATCHES INSIDE A HASH. A commit id is a run of hex digits, and "ec955aa"
    // put a definition of the decibel on a page about GDP. Seven or more hex characters
    // with at least one digit and one letter among them is a hash, not a word.
    .replace(/(?<![\w-])(?=[0-9a-f]*\d)(?=[0-9a-f]*[a-f])[0-9a-f]{7,64}(?![\w-])/gi, " ");
  const esc = (s) => s.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
  // One name, one test. Four rules, each from a definition a reader was shown for a word
  // the page did not use in that sense:
  //   - A COMPOUND THAT CHANGES THE WORD IS ONE WORD. "fold" is not in "four-fold" or
  //     "19-fold" (a multiplier), and "F1 score" is not in the check code "G-F1". Only
  //     those two kinds of prefix, a number and a one- or two-letter code, join a word:
  //     a general rule also dropped "90th-percentile", "threshold-sensitivity" and
  //     "Sentinel-1-era", where the definition is exactly what the reader needs.
  //   - A NAME WITH A CAPITAL IN IT KEEPS ITS CAPITALS. "MAE" is not the Thai "Mae" of
  //     Mae Klong, "FIRMS" is not "firms", and "DJF" is not a variable called djf. A
  //     lowercase name still matches at the start of a sentence.
  //   - Not \b, which fails after a superscript, so "R²" never matched: a name must not
  //     be glued to a letter or a digit on either side.
  //   - An entry with `match` lists the only phrases that count as using it; its key and
  //     term are then its identity, not evidence (see "a look").
  const CODE = /(?:^|[^A-Za-z0-9])[A-Z]{1,2}-$/;
  const NUMBER = new RegExp("(?:^|[^A-Za-z0-9])(?:\\d[\\d.,]*|one|two|three|four|five|six|"
    + "seven|eight|nine|ten|eleven|twelve|fifteen|twenty|thirty|fifty|hundred|thousand)-$", "i");
  const found = (n) => {
    const s = String(n);
    const rx = new RegExp(`(?<![A-Za-z${/^\d/.test(s) ? "0-9." : ""}])${esc(s)}(?![A-Za-z0-9])`,
                          s === s.toLowerCase() ? "gi" : "g");
    for (const m of hay.matchAll(rx)) {
      const lead = hay.slice(Math.max(0, m.index - 16), m.index);
      if (!CODE.test(lead) && !NUMBER.test(lead)) return true;
    }
    return false;
  };
  // UNIQUE BY IDENTITY FIRST. An entry reachable under two keys — "rank correlation" and
  // "rank-correlation" pointing at one object — appears twice in Object.values, so the
  // aliases added for the reader's spelling put the same definition on the page twice.
  const entries = [...new Set(Object.values(GLOSSARY))];
  return entries.filter((e) => {
    if (e.match) return e.match.some(found);
    const keys = Object.keys(GLOSSARY).filter((k) => GLOSSARY[k] === e);
    // Word boundaries, or "fold" matches "folder" and "manifold" and every article
    // ends up claiming every term.
    return [e.term, ...keys].some(found);
  });
}

/**
 * Terms that must be defined if a reader meets them.
 *
 * ops/review reads this and fails a case whose PUBLISHED prose uses one of these while
 * GLOSSARY does not define it. It reads the rendered page rather than the source,
 * because source scanning flags variable names — "F1" appeared in nine articles as
 * `const F1 = fig1()` and in none of them as a word a reader sees.
 *
 * Add a term here the moment it enters an article; the checker then insists on a
 * definition rather than trusting anyone to remember.
 */
export const WATCHLIST = [
  "speckle", "coherence", "multi-look", "incidence angle", "pemekaran", "zonal",
  "heteroskedastic", "collinearity", "regularisation", "hyperparameter", "SHAP",
  "confusion matrix", "specificity", "p-value", "OLS", "fixed effects",
  "difference-in-differences", "propensity", "Fay-Herriot", "Podes", "PMTiles",
  "kriging", "variogram", "endmember", "NDVI", "albedo", "aerosol optical depth",
  "reanalysis", "Monte Carlo", "prior distribution", "posterior distribution",
];

// ALIASES, NOT COPIES. A second entry with the same `term` renders a second <dt> with
// identical text — the first draft of the new terms did exactly that, and /haze/article/
// listed "cross-validation" and "rank correlation" twice each. glossaryFor compares
// entries by IDENTITY when it collects a term's keys, so pointing a spelling at the
// existing object makes it match the reader's wording and still render once.
GLOSSARY["cross-validated"] = GLOSSARY["cross-validation"];
GLOSSARY["rank-correlation"] = GLOSSARY["rank correlation"];
GLOSSARY["held-out"] = GLOSSARY["hold-out"];
GLOSSARY["economic complexity index"] = GLOSSARY.ECI;
GLOSSARY["revealed comparative advantage"] = GLOSSARY.RCA;

GLOSSARY.onset = GLOSSARY["rainy-season onset"];
GLOSSARY["rain onset"] = GLOSSARY["rainy-season onset"];
GLOSSARY.LOYO = GLOSSARY["leave-one-year-out"];
GLOSSARY["import-parity"] = GLOSSARY["import parity"];

GLOSSARY.skill = GLOSSARY["skill score"];
GLOSSARY["boosted trees"] = GLOSSARY["gradient boosting"];
GLOSSARY["boosted-tree"] = GLOSSARY["gradient boosting"];
GLOSSARY.OLS = GLOSSARY["least squares"];
GLOSSARY.AOD = GLOSSARY["aerosol optical depth"];
GLOSSARY["out of fold"] = GLOSSARY["out-of-fold"];
GLOSSARY.CSI = GLOSSARY["critical success index"];
GLOSSARY["reference monitors"] = GLOSSARY["reference monitor"];
GLOSSARY["low-cost sensors"] = GLOSSARY["low-cost sensor"];
GLOSSARY["station-days"] = GLOSSARY["station-day"];
GLOSSARY["80% ranges"] = GLOSSARY["80% range"];
GLOSSARY["boundary-layer"] = GLOSSARY["boundary layer"];
GLOSSARY["log scale"] = GLOSSARY.log1p;
GLOSSARY.aerosols = GLOSSARY.aerosol;

GLOSSARY["relative ONI"] = GLOSSARY.RONI;
GLOSSARY["Nam Bo"] = GLOSSARY["Nam Bộ"];
GLOSSARY["he thu"] = GLOSSARY["summer-autumn crop"];
GLOSSARY["dong xuan"] = GLOSSARY["winter-spring crop"];
GLOSSARY["na pi"] = GLOSSARY["major rice"];
GLOSSARY["preliminary CHIRPS"] = GLOSSARY["preliminary rainfall"];
GLOSSARY["cell-share"] = GLOSSARY["cell share"];
GLOSSARY["first calls"] = GLOSSARY["first call"];
GLOSSARY["convolutional neural network"] = GLOSSARY.CNN;
GLOSSARY["provisional onset"] = GLOSSARY.provisional;
GLOSSARY["preliminary rain"] = GLOSSARY["preliminary rainfall"];
GLOSSARY.permutation = GLOSSARY["permutation test"];
GLOSSARY["Pearson r"] = GLOSSARY["Pearson correlation"];
GLOSSARY.JAS = GLOSSARY.DJF;
GLOSSARY["Sentinel-1C"] = GLOSSARY["Sentinel-1A"];
GLOSSARY["Sentinel-1D"] = GLOSSARY["Sentinel-1A"];
GLOSSARY["viewing tracks"] = GLOSSARY["viewing track"];
// Spellings a capital-sensitive match would otherwise miss: the census is written PODES as
// often as Podes, and the smoke case says "the ensemble's half-width".
GLOSSARY.PODES = GLOSSARY.Podes;
GLOSSARY["ensemble's half-width"] = GLOSSARY["ensemble half-width"];

export const TERM_COUNT = Object.keys(GLOSSARY).length;
