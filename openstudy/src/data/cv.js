/**
 * The career, as data, so that the page cannot contradict itself: every date, institution and claim on /cv/ is read from here. The dates
 * are the owner's own, confirmed directly.
 */

// The site's own counts are read from the register, as the front page reads them: typed here
// they said "ten cases, 42 checks, 19 failed" long after the site had grown. Only the listed
// cases are counted (LISTED); the gate record's tallies count unlisted cases too, so the checks
// are described without a number.
import { LISTED, Word, word } from "./cases.js";

export const ME = {
  name: "Taufik Adi Nugraha",
  role: "Computational physicist turned data scientist",
  email: "taufik.adi@openstudy.id",
  // No ORCID anywhere on the site now, at his request — the record has no works
  // attached, so the identifier resolved to an empty page. Worth restoring everywhere
  // once the Nature Communications paper is claimed on it.
  github: "https://github.com/taufik-adinugraha",
  country: "Indonesia",
  city: "Jakarta",
  linkedin: null,
};

/** The spine of the whole page, stated once. */
export const THESIS =
  "Every job in this record has been the same job: build the thing that measures " +
  "something nobody has measured yet, then check it against reality hard enough to " +
  "find out where it breaks.";

/**
 * Eras. `key` is the column id in the transfer matrix, `tone` picks the accent.
 * `span` is [startYear, endYear] as decimals so a March start lands where March is.
 */
export const ERAS = [
  {
    key: "physics",
    tone: "teal",
    label: "Physics",
    years: "2005 – 2021",
    span: [2005.6, 2021.99],
    where: "Bandung · Osaka · Düsseldorf",
    headline: "Sixteen years computing what could not be measured directly",
    body:
      "Materials for renewable energy and semiconductors, from first principles — " +
      "density functional theory and molecular dynamics, on supercomputers, at the " +
      "scale of individual atoms and their electrons. The method came first: the MSc " +
      "thesis at Osaka was ab initio g-tensor calculations. The doctoral work at Max " +
      "Planck put that method to two problems — point defects at 3C-SiC/SiO₂ " +
      "interfaces in silicon-carbide nanofibre solar cells, and why the bandgap of " +
      "semiconductor nanoclusters shifts so much more sharply with temperature than a " +
      "bulk semiconductor does. Both are part of the thesis; the nanocluster half is " +
      "what Nature Communications published.\n\n" +
      "Underneath, they were the same exercise: compute a spectrum from theory, put it " +
      "beside the one the laboratory measured, and account for the difference. That is " +
      "the habit everything after this is built on. Both stints were also funded by " +
      "somebody else's selection — a Japanese Government (MEXT) scholarship at Osaka, " +
      "and a salaried appointment as wissenschaftlicher Mitarbeiter at Max Planck.",
  },
  {
    key: "telkom",
    tone: "amber",
    label: "IoT",
    years: "2022 – 2024",
    span: [2022.0, 2024.99],
    where: "Telkom Indonesia · Jakarta",
    headline: "From simulated atoms to instrumented fields",
    body:
      "Head of Data in the IoT division of Indonesia's national telecommunications " +
      "company. LoRaWAN networks for asset tracking; sensors for agriculture and " +
      "livestock; computer vision on camera feeds for crowd analytics, traffic and " +
      "vehicle detection, and chicken-farm monitoring; inference pushed onto NVIDIA " +
      "Jetson hardware at the edge where there is no bandwidth to send video home. " +
      "Also the unglamorous, useful kind of analytics: the Google Maps API turned into " +
      "a way of finding which businesses were plausible customers for any of it.",
  },
  {
    key: "quickcount",
    tone: "coral",
    label: "Elections",
    years: "2024",
    span: [2024.0, 2024.92],
    where: "KedaiKOPI · freelance, alongside the Telkom role",
    headline: "The one that could not be re-run",
    body:
      "A quick-count platform, built solo, for a Jakarta survey institute that " +
      "publishes projected results to national media within hours of the polls " +
      "closing. Indonesian voting runs through the morning and closes in the early " +
      "afternoon, and counting at each station starts immediately — so the whole thing " +
      "happens between lunchtime and the evening bulletins, in one afternoon. " +
      "Thousands of polling stations — tempat pemungutan suara — reporting by " +
      "WhatsApp and SMS from staff in the field; validation on arrival, because a " +
      "mistyped tally is indistinguishable from a real swing until you check it; a live " +
      "dashboard; and a feed to the newsrooms. Used across the legislative election, " +
      "regional elections and the presidential election. No second attempt, no quiet " +
      "correction the next day, and a result the whole country can check against " +
      "the official count within days.\n\n" +
      "The scale of the engagement is worth stating exactly, which is why the row on " +
      "the timeline above is drawn broken rather than solid: two projects of about two " +
      "months each, four months of work in total and all of it inside 2024, part-time " +
      "and taken on while the Telkom job was still running. That is the interesting part rather than a " +
      "caveat — what it carried on those afternoons is out of all proportion to the " +
      "time there was to build it.",
  },
  {
    key: "bati",
    tone: "iris",
    label: "AI systems",
    years: "2024 – now",
    span: [2024.95, 2026.89],
    where: "Bati Labs · FMV",
    headline: "Systems that have to be right in front of the person deciding",
    body:
      "Advanced analytics and AI to lift merchant performance: a recommendation " +
      "engine, semantic search, and a diagnostic engine that pinpoints what is going " +
      "wrong and says what to do about it, each tested A/B. Bati Clever holds customer " +
      "conversations on WhatsApp for lenders, personalised at scale from one control " +
      "plane. Internally, an MCP server for context engineering with dashboards over " +
      "every process — now used directly by senior management and business staff to " +
      "interrogate the company's own data by asking — and DevOS, a development platform " +
      "where agents propose and engineers approve, with one shared context for every " +
      "coding agent. And agentic environments where several agents cooperate to watch " +
      "for problems and resolve them.\n\n" +
      "Since June 2026, at FMV, the HPE Toolkit for the Ministry of Forestry (Kemenhut) " +
      "and Palladium: the monthly export benchmark price, the Harga Patokan Ekspor, for " +
      "17 forestry products, end to end. Scheduled feeds from SILK, BPS and UN Comtrade " +
      "and the companies' own price forms come in; nine screening rules and a chained " +
      "Törnqvist index turn them into a proposal in which every figure traces back to " +
      "its transactions; analysts, reviewers and administrators approve, hold or return " +
      "it; and BPS benchmarks, fairness tests across the price corridor and forecasts " +
      "keep watch over it.\n\n" +
      "Alongside that, and still at the research stage: quantitative trading on the US " +
      "market. Machine-learning and deep-learning models are tried against one another " +
      "inside a system that runs end to end on its own and retrains as new data arrives, " +
      "and it has been paper-traded. It is labelled research here for the same reason " +
      "everything else on this site carries its status — a system tested forward on paper " +
      "but never on money is a hypothesis with good tooling, and calling it anything " +
      "else would be the one claim on this page that could not be checked.",
  },
];

/**
 * `url` is set only on rows a reader can go and verify — the projects and the clients,
 * not the universities, whose homepages say nothing about this work.
 *
 * Roles, for the timeline. Overlaps are real and are drawn as overlaps.
 *
 * INSTITUTIONS ARE NAMED AS THEY NAME THEMSELVES, not in English translation, and
 * with the legal form where they carry one. So "Max-Planck-Institut für Eisenforschung
 * GmbH", never "Max Planck Institute for Iron Research". Osaka is the exception and
 * stays in English, because "The
 * University of Osaka" IS the university's own official English name and the
 * alternative is Japanese script that most readers of this page cannot parse.
 *
 * The institute name is given as it stood during the post and as it appears on the
 * paper: "Max-Planck-Institut für Eisenforschung". It was renamed, and the current
 * legal entity per its own imprint is "Max-Planck-Institut für Nachhaltige Materialien
 * GmbH" — still a GmbH, HRB 2533 at the Amtsgericht Düsseldorf, sole shareholder
 * MPG e.V. Both names are therefore correct for different purposes and the row carries
 * both, so a reader who looks it up and finds a different name is not left wondering.
 */
export const ROLES = [
  { era: "physics", org: "Institut Teknologi Bandung", what: "BSc, Physics", span: [2005.6, 2009.6], note: "Bandung" },
  { era: "physics", org: "Versatile Silicon Technologies", what: "Computer Engineer", span: [2010.1, 2010.5], note: "computer clustering, parallel computing" },
  { era: "physics", org: "Institut Teknologi Bandung", what: "Research Assistant", span: [2010.6, 2011.7], note: "Computational Materials Design group · Li-polymer battery" },
  { era: "physics", org: "The University of Osaka", what: "MSc, Physics", span: [2011.8, 2013.6], note: "Japanese Government (MEXT) scholarship via the International Physics Course · nuclear and particle physics · MSc thesis on ab initio g-tensor calculations · ISIR Nanoscience and Nanotechnology Center" },
  { era: "physics", org: "Max-Planck-Institut für Eisenforschung GmbH", what: "Computational Physicist", span: [2014.2, 2021.99], note: "Wissenschaftlicher Mitarbeiter, Atomistic Modelling group, Düsseldorf · doctoral research on semiconductor nanoclusters, and on point defects at 3C-SiC/SiO₂ interfaces for silicon-carbide nanofibre solar cells · the affiliation on the Nature Communications paper · the institute is now Max-Planck-Institut für Nachhaltige Materialien GmbH" },
  { era: "telkom", org: "Telkom Indonesia", what: "Data Scientist → Head of Data, IoT", span: [2022.0, 2024.99], note: "January 2022 to December 2024 · Jakarta · LoRaWAN networks for asset tracking · agriculture and livestock sensors · computer vision for crowd analytics, traffic and vehicle detection, farm monitoring · NVIDIA Jetson edge inference · Maps API for commercial prospecting" },
  { era: "quickcount", org: "KedaiKOPI", url: "https://kedaikopi.co/", what: "Quick-count platform — freelance, part-time",
    span: [2024.0, 2024.92],
    // ALL IN 2024, and drawn as two short segments rather than one bar. He first
    // recalled a late-2023 start, then corrected himself and asked me to check the
    // dates, which I did: PKPU No. 3/2022 set pileg and pilpres together on Wednesday
    // 14 February 2024, and pilkada on Wednesday 27 November 2024 (confirmed against
    // Kompas, Tempo and Detik). Two projects of about two months each — four months of
    // work in total — one running into February, one into November. A single bar
    // labelled 2023-2024 claimed a two-year engagement, which is the exact misreading
    // he wanted gone.
    segments: [[2024.0, 2024.17], [2024.75, 2024.92]],
    worked: "~4 months of work",
    note: "Built solo · two projects of about two months each, four months of work in total · pileg and pilpres on 14 February 2024, pilkada on 27 November 2024 · thousands of polling stations reporting by WhatsApp and SMS, validated on arrival (with OCR), live dashboard and a feed to national media the same afternoon" },
  { era: "bati", org: "Bati Labs", url: "https://batilabs.ai", what: "AI Expert & Lead Developer", span: [2024.95, 2026.89], note: "From December 2024 · batilabs.ai: recommendation engine, semantic search and a diagnostic engine for e-commerce merchants, tested A/B · Bati Clever: customer conversations on WhatsApp for lenders · DevOS: agents propose, engineers approve · MCP server for context engineering, used directly by senior management · multi-agent monitoring and resolution · quantitative trading research on US equities, ML and deep learning, self-retraining, paper-traded · AWS, GCP, Azure" },
  { era: "bati", org: "dakwah-lens.id", url: "https://dakwah-lens.id", what: "Community project", span: [2025.6, 2026.89], note: "Non-profit media monitoring and generative AI · 27 news outlets and 4 social platforms · every citation retrieved from a verified corpus, never generated · Dakwah-Lens Learn (dakwah-lens.id/belajar): Qur'anic Arabic word by word, every ayah recited by a real imam" },
  { era: "bati", org: "openstudy.id", url: "/", what: "Independent public-data studies", span: [2026.2, 2026.89], note: `${Word(LISTED.length)} public-data cases · checks written before the analyses ran`,
    // SCREEN ONLY. On the site this clause is the whole argument: the checks were
    // written first, some of them failed, and every failure is published. On a
    // printed CV, read cold by somebody deciding whether to reply, "N failed" is a
    // number without the context that makes it a credential — and the page it points
    // to is one click away from the address in the header.
    noteScreen: "every failure published" },
  // FMV from June 2026 (his SKALA tender CV of 19 November 2026; the hpe repository's first commit is 14 June 2026).
  { era: "bati", org: "FMV", url: "https://wearefmv.id", what: "Solution Architect & Lead Developer", span: [2026.42, 2026.89], note: "From June 2026 · PT Fusi Multi Visi Indonesia · HPE Toolkit for the Ministry of Forestry (Kemenhut) and Palladium: the monthly Harga Patokan Ekspor (export benchmark price) for 17 forestry products · feeds from SILK, BPS and UN Comtrade, companies' price forms by token link · nine screening rules and a chained Törnqvist index, every figure traced to its transactions · analyst, reviewer and administrator roles · BPS benchmarks, corridor fairness tests, Holt-Winters, ARIMA and Prophet projections" },
  // Live on production since 29 September 2026 (the project's README: "all 21 lessons live on production since 29 Sep 2026").
  { era: "bati", org: "Kiko & Teman", url: "https://kids.openstudy.id", what: "Learning games for primary pupils", span: [2026.74, 2026.89], note: "School handouts turned into voiced mini-games, plus a Montessori module · live since September 2026" },
  // Badi: the personal-ai repository's first commit is 4 November 2026.
  { era: "bati", org: "Badi", what: "Personal AI agent", span: [2026.84, 2026.89], note: "Self-hosted and always on, built on the Claude Agent SDK, on Telegram and the web: memory, schedules, email, calendar and spending, with approval before anything risky" },
];

/*
 * THE TERM IS "ELECTION-DAY", never "election-night".
 * The first draft used "election-night", which is an American import: US polls close in
 * the evening and the count runs overnight, which is where the phrase comes from.
 * Indonesian polls close in the EARLY AFTERNOON and station-level counting begins at
 * once, so a quick count is a same-afternoon job and no night is involved. The author
 * caught it and chose "election-day", which is the right label — neutral, standard, and
 * it carries no assumption about when the counting happens. The afternoon mechanic is
 * kept as prose in the era body, where it is a concrete fact rather than a label.
 */

/**
 * The transfer matrix — the actual argument of this page.
 *
 * Rows are capabilities, and a row is lit in every era that used it. The point is not
 * that the list is long. It is that the rows which start in the physics column do not
 * stop there: simulation, high-performance computing and above all the habit of
 * checking a computed answer against a measured one carry straight across into
 * telecommunications, an election day and a merchant's dashboard. A career that looks
 * like four unrelated jobs is one skill applied in four places.
 *
 * `since` is the era the capability was first used in earnest, and is what the page
 * uses to order the rows: earliest first, so the transfer reads left-to-right.
 */
export const CAPABILITIES = [
  {
    name: "Model against measurement",
    // Leads the matrix. This is the whole argument of the page, so its position is
    // asserted here rather than left to a sort order that could reshuffle it.
    lead: true,
    since: "physics",
    eras: ["physics", "telkom", "quickcount", "bati"],
    note:
      "Computed EPR spectra against laboratory spectra; sensor counts against hand " +
      "counts; a sample of polling stations against the official tally; and on this " +
      "site, checks written down before the analysis ran, with every failure published.",
  },
  {
    name: "Simulation from first principles",
    since: "physics",
    eras: ["physics"],
    note: "Density functional theory and molecular dynamics for semiconductors and renewable-energy materials.",
  },
  {
    name: "High-performance and parallel computing",
    since: "physics",
    eras: ["physics", "bati"],
    note: "Cluster building and parallel computing from 2010; then years of supercomputer workloads; now distributed pipelines.",
  },
  {
    name: "Statistics and machine learning",
    since: "physics",
    eras: ["physics", "telkom", "quickcount", "bati"],
    note: "Statistical analysis and machine-learning methods from the physics work onward: forecasting (Holt-Winters, ARIMA, Prophet), a chained Törnqvist price index with screening rules for a ministry's export benchmark prices, classification, imbalanced-class problems, and the evaluation that decides whether any of it is real — including deep-learning models on financial time series, in a research system that retrains as new data arrives and is judged out of sample or not at all.",
  },
  {
    name: "Computer vision",
    since: "physics",
    eras: ["physics", "telkom", "quickcount", "bati"],
    note: "Interpreting atomic microscopy images in the physics work; crowd analytics, traffic and vehicle detection, livestock monitoring, segmentation models on edge hardware at Telkom; OCR to read the surat suara — the ballot forms — during the quick count; and image embeddings in the AI systems since.",
  },
  {
    name: "IoT, sensors and edge inference",
    since: "telkom",
    eras: ["telkom"],
    note: "LoRaWAN for tracking, purpose-built agricultural and farm sensors, NVIDIA Jetson for inference without bandwidth.",
  },
  {
    name: "Geospatial analysis",
    since: "telkom",
    eras: ["telkom", "quickcount", "bati"],
    note: "Maps APIs for commercial prospecting; polling stations across an archipelago; and satellite imagery for this site's studies — Sentinel, VIIRS and Landsat for land subsidence, night lights, fires, air quality and forest loss.",
  },
  {
    name: "Real-time ingestion under deadline",
    since: "telkom",
    eras: ["telkom", "quickcount", "bati"],
    note: "Sensor and IoT streams arriving continuously at Telkom, and thousands of field reports by WhatsApp and SMS validated as they arrive on an election day that cannot be re-run.",
  },
  {
    name: "Full-stack applications and dashboards",
    since: "telkom",
    eras: ["telkom", "quickcount", "bati"],
    note: "Built end to end — ingestion, validation, API, interface — because the interesting problems are rarely only the model: Next.js, React, TypeScript, Payload CMS and Astro in front; Python, FastAPI and Celery behind; PostgreSQL, ClickHouse, Redis, pgvector and Qdrant underneath.",
  },
  {
    name: "Data engineering and cloud",
    since: "physics",
    eras: ["physics", "telkom", "quickcount", "bati"],
    note: "Supercomputer allocations for the physics work, with cloud services where the queue could not supply what was needed; then AWS, GCP and Azure.",
  },
  {
    name: "LLM systems, retrieval and agents",
    since: "telkom",
    eras: ["telkom", "bati"],
    note: "Semantic search, a diagnostic engine, an MCP server for context engineering, and multi-agent environments that monitor and resolve; agents on the Claude Agent SDK that act on their own and ask before anything risky; hybrid search whose every citation is retrieved from a verified corpus, never generated.",
  },
];

/**
 * Publications, labelled precisely. `kind` is load-bearing: a conference contribution is not a journal paper. None of the conference items
 * carries a DOI or a Crossref record.
 */
export const PUBS = [
  {
    kind: "journal",
    authors: "F. Münzer, S. Lorenz, J. Yang, T. A. Nugraha, E. Scalise, T. Hyeon, S. Wippermann, G. Bacher",
    title: "Exciton-driven change of phonon modes causes strong temperature dependent bandgap shift in nanoclusters",
    venue: "Nature Communications 11, 4127",
    year: 2020,
    doi: "10.1038/s41467-020-17563-0",
    // Author position alone misleads on a collaboration paper. This is a combined
    // experiment-and-theory study — optical spectroscopy at Duisburg-Essen, synthesis
    // at IBS/Seoul, the first-principles half at Max Planck — and the contribution
    // statement reads verbatim: "S.W. conceived and designed the DFT calculations,
    // T.A.N. and E.S. conducted the DFT calculations." So he is first-named of the two
    // who performed them. Note the ceiling on the claim: Wippermann CONCEIVED and
    // DESIGNED the calculations, so "led the theory" would overreach. "First-named of
    // the authors who carried them out" is exact, and it is the stronger honest claim
    // than "fourth author of eight".
    mine: "First-named of the two authors who carried out the DFT calculations — the first-principles half of a combined experiment-and-theory study. Part of the doctoral research.",
    quote: "S.W. conceived and designed the DFT calculations, T.A.N. and E.S. conducted the DFT calculations.",
    cited: 51,
  },
  {
    kind: "correction",
    authors: "F. Münzer, S. Lorenz, J. Yang, T. A. Nugraha, E. Scalise, T. Hyeon, S. Wippermann, G. Bacher",
    title: "Author Correction: Exciton-driven change of phonon modes causes strong temperature dependent bandgap shift in nanoclusters",
    venue: "Nature Communications",
    year: 2025,
    doi: "10.1038/s41467-025-58988-9",
  },
  {
    kind: "conference",
    authors: "T. A. Nugraha, M. Rohrmüller, U. Gerstmann, S. Greulich-Weber, A. Stellhorn, J. L. Cantin, H. J. von Bardeleben, W. G. Schmidt, S. Wippermann",
    title: "Investigation of 3C-SiC/SiO₂ interfacial point defects from ab initio g-tensor calculations and electron paramagnetic resonance measurements",
    year: 2017,
  },
  {
    kind: "conference",
    authors: "T. A. Nugraha, U. Gerstmann, W. G. Schmidt, S. Wippermann",
    title: "Ab initio electron paramagnetic resonance study of 3C-SiC/SiO₂ interfaces in SiC-nanofiber based solar cells",
    year: 2016,
  },
  {
    kind: "conference",
    authors: "T. A. Nugraha, S. Wippermann",
    title: "Understanding 3C-SiC/SiO₂ interfaces in SiC-nanofiber based solar cells from ab initio theory",
    year: 2015,
  },
];

/**
 * Public code — three, chosen by the author over a longer list.
 *
 * An earlier draft listed twelve repositories scraped from the GitHub API, including
 * preprocessing utilities and one-off notebooks. He cut it to these three, and he was
 * right: a list of twelve makes a reader assess the weakest, while three that each
 * carry a real system make the point about range on their own.
 */
export const REPOS = [
  {
    name: "openstudy",
    lang: "Astro · Python",
    what: `openstudy.id: ${word(LISTED.length)} public-data cases with their pipelines, models and evaluation.`,
  },
  {
    // Labelled "TypeScript" at first, from the GitHub `language` field. That field
    // reports the plurality language by BYTES, which answers a different question: the
    // real split here is TypeScript 56% / Python 43%, and the tree is an `api/`
    // service beside a `web/` front end with docker-compose and Alembic migrations. A
    // reader asking "backend?" got no answer from the old label. Same trap in the
    // other direction on ai-quran, which GitHub reports as CSS because a vendored
    // theme outweighs the Django application.
    name: "dakwah-lens",
    lang: "Python · TypeScript",
    what: "Media monitoring and generative AI for Indonesian Islamic educators, non-profit. Python API and a TypeScript front end, containerised, with a migrated relational store.",
  },
  {
    name: "ai-quran",
    lang: "Python · Django",
    what: "Speech recognition for Qur'an recitation, on a DeepSpeech model trained on roughly 600 hours from about 40 reciters.",
    // The date is the point and it is checkable on the repository: first commit
    // September 2021, last February 2022. OpenAI released Whisper in September 2022.
    // Doing this with DeepSpeech, in Django, on self-collected recitation audio, a
    // year before a general speech model made it a weekend project.
    note: "Begun September 2021 — a year before Whisper was released and made this class of thing a weekend project. It was not one in 2021.",
  },
];

/** dakwah-lens.id, as the site itself reports. Checked 2026-09-03. */
export const DAKWAH = {
  outlets: 27,
  platforms: 4,
  signals: 79336,
  window: "30 days",
  corpus: "Qur'an, Bukhari, Muslim, Riyad as-Salihin",
};
