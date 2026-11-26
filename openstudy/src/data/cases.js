// One entry per case: the question it answers, who for, and the answer in plain words.
//
// This is the site's case register, and it exists because the same three sentences were
// needed by two pages. They lived in index.astro, so /work/ could not reach them and
// drifted: while the front page was being rewritten around questions, /work/ still
// carried "Precision 0.90, recall 0.39" as a heading. Adding an eleventh case now means
// one entry here, not an edit to each page plus remembering the second one.
//
// `question` must match the h1 of the case's own plain-language page, so a reader who
// clicks a question lands on the same sentence they clicked.
//
// `dir` is load-bearing and cannot be derived: the URL slug and the repository
// directory disagree for almost every case (haze -> fire-haze, trade -> trade-complexity).
// An unmapped slug used to fall through to the technical dashboard silently, which is
// worse than a broken link because nothing looks wrong.

import { existsSync } from "node:fs";
import W from "./work.json";
// GDP and El Niño answer from the records their October 2026 main pages read (committed, written by each case's
// pipeline/revamp_export.py), so the sentences cannot drift from the pages.
import GDPR from "../../../cases/gdp-crosscheck/web/src/data/revamp/checks.json";
import ELR from "../../../cases/el-nino-rice/web/src/data/revamp/series.json";

const NUMWORD = ["no", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten"];
const numWord = (n) => NUMWORD[n] ?? String(n);
// GDP, as its page says it: the method check (G-M1), the eight cross-checks and real pay since the middle year (G-W1)
const gdpAnswer = () => {
  const m1 = GDPR["G-M1"], w1 = GDPR["G-W1"];
  const cross = ["G-G1", "G-G2", "G-G3", "G-G4", "G-G5", "G-G6", "G-G7", "G-G8"].map((id) => GDPR[id]).filter(Boolean);
  const agree = cross.filter((c) => c.outcome === "agrees").length;
  const method = m1.outcome === "agrees" ? "come out about the same"
    : m1.outcome === "inconclusive" ? `stay within ${m1.thresholds.disagree_each_pp === 0.5 ? "half a point" : `${m1.thresholds.disagree_each_pp} points`}`
    : `differ by up to ${m1.max_abs_gap_pp.toFixed(2)} points`;
  const years = Object.keys(w1.windows).map((k) => +k.slice(0, 4));
  const mid = years.find((y) => y !== Math.min(...years));
  const pay = w1.windows[Object.keys(w1.windows).find((k) => +k.slice(0, 4) === mid)].real_wage_change_pct < 0 ? "slipped" : "risen";
  return `A fair guide to the measured economy as a whole: redone the world-standard way, the figures ${method}, and `
    + `${numWord(agree)} of ${numWord(cross.length)} other records move with them. Not a guide to pay: since ${mid}, real pay has ${pay}.`;
};
// El Niño, as its page's opening says it: the last late season, 2024's January-April against the whole year
// (8 November 2026, after the video's reviewer panel: the crop year, October to September, is the study's unit, and the rest of
// the 2023/24 crop year made up only about a fifth of January–April 2024's shortfall; "mostly later" rested on the calendar year)
const elninoAnswer = () => {
  const f24 = ELR.national.falls["2024"];
  const cy = f24.crop_year_change != null && f24.rest_of_crop_year_made_up_share != null;
  return `If this season follows the last one, partly later, partly less. In ${f24.season + 1} the January–April harvest fell by `
    + `${Math.round(Math.abs(f24.jan_apr_change) * 100)}%${cy
      ? `; counted over the crop year, October to September, the fall was ${(Math.abs(f24.crop_year_change) * 100).toFixed(1)}%, and the rest of that `
        + `crop year made up only about ${Math.round(f24.rest_of_crop_year_made_up_share * 100)}% of the January–April shortfall.`
      : `, but the whole year by under ${Math.ceil(Math.abs(f24.whole_year_change) * 100)}%: the rice came later, not much less.`}`;
};
// The electric car, as its main page asks and answers it (November 2026, re-centred from "Is Indonesia's electricity getting
// cleaner?"): the ICCT's life-cycle comparison, and coal's share of the electricity on the grid that charges it.
// (6 November 2026, after the review: the answer first, as the main page now opens, and each range at its full width:
// the low end is a car the Brio's size with its making scaled up, efficiency.json chain.scaled_making)
const carAnswer = () => {
  const coal = Math.round(CAR.grid.coal_share * 100);
  const ss = Math.round(CAR_EFF.chain.scaled_making.frozen), wul = Math.round(CAR.stress.frozen.pct_less);
  return `Cleaner than petrol, yes. Clean, no. On the ICCT's factors, over its life: ${CAR.icct.base_lo}–${CAR.icct.net_hi}% less climate-warming gas than a petrol car if the grid improves, `
    + `${ss}–${wul}% less if it stays as it was in ${CAR.grid.year}, when ${coal}% of the electricity came from coal.`;
};
// Air quality, as its October 2026 main page opens: whether anyone can check the app's number against an open
// reference-grade monitor (the OpenAQ inventory the page reads, exported to web/src/data/revamp/monitors.json)
import AIRQ from "../../../cases/air-quality/web/src/data/revamp/monitors.json";
const MONTH = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"];
const airAnswer = () => {
  const c = AIRQ.counts, last = AIRQ.last_reference;
  const when = `${MONTH[+last.slice(5, 7) - 1]} ${last.slice(0, 4)}`;
  return c.reporting_reference === 0
    ? `It depends on the app, and you cannot check it: no reference-grade monitor around Jakarta has published its readings `
      + `as open data since ${when}. ${capWord(numWord(c.reporting_lowcost))} low-cost sensors still do.`
    : `${capWord(numWord(c.reporting_reference))} reference-grade monitors around Jakarta publish open readings, and ${numWord(c.reporting_lowcost)} low-cost sensors.`;
};
const capWord = (w) => w.charAt(0).toUpperCase() + w.slice(1);
// The fire case, as its main page opens: 2026's season against the record (season.json) and what differed from 2015 on
// the land that holds peat (PR-2 in results.json), both written by the case's pipeline
import HZS from "../../../cases/fire-haze/web/src/data/season.json";
import HZR from "../../../cases/fire-haze/web/src/data/results.json";
const hazeAnswer = () => {
  const by = HZS.season_by_year, ranked = Object.keys(by).sort((a, b) => by[b] - by[a]);
  const rank = ranked.indexOf("2026") + 1;
  const most = rank === 1 ? "the most fire detections on record"
    : rank === 2 && ranked[0] === "2015" ? "the most fire detections since 2015"
    : `fewer fire detections than ${numWord(rank - 1)} earlier seasons since ${Object.keys(by)[0]}`;
  const pr2 = Array.isArray(HZR.checks) ? HZR.checks.find((c) => c.id === "PR-2") : HZR.checks["PR-2"];
  // (6 November 2026, after the review: say what differed from the base year, in the words the page and video use, but
  // only while the record bears them out: dry days nearly twice as often, detections about level)
  const u = pr2?.by_unit?.["all peat"], base = pr2?.metric?.base ?? 2015;
  const days = u ? u.cell_days_2026 / u.cell_days_2015 : NaN, dets = u ? u.detections_2026 / u.detections_2015 : NaN;
  const peat = pr2?.status !== "pass" || !u ? ""
    : days >= 1.6 && days < 2 && Math.abs(dets - 1) <= 0.1
      ? ` One thing differed from ${base}: the land that holds peat was past the dryness mark nearly twice as often, and had about the same number of fire detections.`
      : ` On each day the land that holds peat was past the dryness mark, 2026 had about ${Math.round(pr2.value * 100)}% as many fire detections as ${base}.`;
  return `${rank <= 2 ? "Not so far: " : ""}2026 had ${most}.${peat}`;
};
// Transport, in the fixed wordings its spec set for "winning" (riders, the share of trips, reach), with the latest
// official share; the case's pipeline/w12.py and revamp_export.py write them to web/src/data/revamp/w.json
import TRW from "../../../cases/transport/web/src/data/revamp/w.json";
const transportAnswer = () => {
  const H = TRW.headline_parts, s = TRW["W-2"];
  return `${capWord(H.riders)}, but ${H.share}: ${s.latest_pct}% of trips in Jakarta in ${s.latest_year}. `
    + `${capWord(H.reach_jakarta)} live near a frequent bus or train.`;
};
// Forest, as its October 2026 main page opens: last year's old-growth loss, the low it has risen from since the peak,
// and how far below the peak it is (the 30 m pass's series, exported to web/src/data/revamp/series.json)
import FORS from "../../../cases/forest-watch/web/src/data/revamp/series.json";
const forestAnswer = () => {
  const ys = FORS.years, v = FORS.old_growth_ha, last = v.length - 1;
  const peak = v.indexOf(Math.max(...v));
  const low = peak + v.slice(peak).indexOf(Math.min(...v.slice(peak)));
  return `Yes: about ${n(Math.round(v[last] / 1000) * 1000)} hectares of old-growth forest in ${ys[last]}`
    + `${low < last && v[last] > v[low] ? `, rising again since ${ys[low]}` : ""}, though `
    + `${Math.round((1 - v[last] / v[peak]) * 100)}% less than at the ${ys[peak]} peak.`;
};
// Night lights, in its main page's own short-answer words
// (the owner, 6 November 2026: "in most places", "on average", and the share of the regencies seen clearly enough, as the
// corrected video and the main page say it; the share comes from revamp.json's growth record)
const nightAnswer = () => `In most places, yes. Indonesia's light at night has grown by about `
  + `${NIGHT.change.national_pct.toFixed(0)}% a year on average since ${NIGHT.firstMonth.slice(0, 4)}, and about `
  + `${Math.round(NIGHT_RV.growth.share_brightening * 100)}% of the ${NIGHT_RV.growth.regencies.toLocaleString("en-US")} regencies and cities `
  + `the satellite saw clearly enough got brighter.`;
// Rice Season Watch: the question and the two-sentence answer are assembled by the case's pipeline from
// its check records (wording.answer, exported to web/src/data/checks.json), so they cannot drift from its pages.
import RICEASEAN from "../../../cases/rice-asean/web/src/data/checks.json";
// Air across ASEAN: the registered question and the answer are exported by the case's pipeline from its records
// (web/src/data/summary.json), so the counts and outcome words cannot drift from its pages.
import AIRASEAN from "../../../cases/air-asean/web/src/data/summary.json";
// Energy Transition, Measured: the question and the answer are composed by the case's exporter from ESDM's books, the
// handbook and the check records (summary.question, summary.lead.answer), so the figures cannot drift from its pages.
import CAR from "../../../cases/energy-transition/web/src/data/car.json";
import CAR_EFF from "../../../cases/energy-transition/web/src/data/efficiency.json";
// Night lights, as its main page's short answer says it (plain.json: the national change and the regencies it grew in)
import NIGHT from "../../../cases/nightlights-pulse/web/src/data/plain.json";
import NIGHT_RV from "../../../cases/nightlights-pulse/web/src/data/revamp.json";
// Ready for the Energy Transition?: the question and the answer are composed by the case's exporter from its check
// records and the figures added after the results (summary.question, summary.lead.answer), so they cannot drift.

const n = (x) => x.toLocaleString("en-US");
const pc = (x) => `${Math.round(x * 100)}%`;

// Some cases have an ops/work extract, so their answers carry real figures pulled from
// the record; the GDP case imports its own published summary instead. The others have no
// extract yet and their answers are prose — stated here rather than left implicit, so nobody
// mistakes a written sentence for a measured one. (No count here: a count in a comment goes
// stale the day a case is added.)
export const CASES = [
  {
    slug: "jakarta", dir: "jakarta-sinking",
    question: "Everyone says Jakarta is sinking. Is your neighbourhood?",
    audience: "If you live there",
    answer: `${W.jakarta.already_below} neighbourhoods are already below the line, and `
      + `${n(W.jakarta.already_below_pop)} people live in them. A quarter of the city is `
      + "rising. Find yours on the map.",
    // no /work/ deep section, so its methods link goes to its own technical article
    methods: "/jakarta/article/",
    // Whether this could run in daily operations, and what stops it. Stated once,
    // because a judgement written into ten templates drifts.
    operational: {
      verdict: "deployable with limits",
      scope: "the map of which neighbourhoods sit below the line — not flood prediction",
      blocker: "The check set in advance that failed is the one that would matter most for planning: ranking neighbourhoods by how fast they are sinking does not predict where floods have actually been recorded. One further check is still unresolved.",
      needs: "Nothing for the descriptive map, which is a measurement rather than a forecast. Ranking flood risk with it needs the failed check to pass first.",
    },
    dash: "The map",
  },
  {
    slug: "transit", dir: "transit-equity",
    question: "How much of the city can you reach from home in an hour?",
    audience: "If you plan where buses and trains go",
    answer: `${n(W.transit.pop_zero_jobs)} people can reach almost no workplaces at `
      + `all. The trains barely reach them: ${pc(W.transit.rail_dki_share_of_gain)} of `
      + `what rail adds lands inside Jakarta, which holds `
      + `${pc(W.transit.dki_share_of_pop)} of the region's people.`,
    methods: "/transit/article/",
    // Whether this could run in daily operations, and what stops it. Stated once,
    // because a judgement written into ten templates drifts.
    operational: {
      verdict: "feasibility only",
      scope: "none of it yet",
      blocker: "Two of four checks failed, on the timetable and on the network. The comparison with an outside routing service was not run: it needs paid Google Routes queries, which were not used.",
      needs: "The two failed checks passing, and a comparison with an outside routing service. Timetable files change without notice, so daily use would also need a check that notices when they change.",
    },
  },
  {
    // The fire case: the fire-and-haze case until 6 November 2026, when the owner split it (it measures the fires, not the haze
    // itself) and moved it from /haze to /fire. /haze is the haze case since 7 November 2026.
    slug: "fire", dir: "fire-haze",
    question: "The fires keep coming back. Can they be stopped?",
    audience: "If the haze reaches you",
    answer: hazeAnswer(),
    methods: "/fire/article/",
    // Whether this could run in daily operations, and what stops it. Stated once,
    // because a judgement written into ten templates drifts.
    operational: {
      verdict: "deployable with limits",
      scope: "next-day ignition risk. NOT attribution — where the smoke came from must not be used to name a province.",
      blocker: "The attribution check failed: the modelled direction agrees with where the smoke actually came from on fewer days than the bar set in advance required. A second check, replaying past seasons for severity, also failed.",
      needs: "A data feed that updates every day. Today the data is loaded a whole season at a time, and a fault in that loading once lost three years of data before it was noticed.",
    },
    dash: "Explore the data",
  },
  {
    // The haze case: the smoke itself and the illness it adds (ISPA), split from the fire case on 6 November 2026. Its plan was
    // frozen before any result; the checks that rest on laptop data ran on 7 November, the rest run in December, when the
    // satellite smoke products and the health counts arrive. Registered so the site's gates read it; not listed yet.
    slug: "haze", dir: "haze-health",
    question: "The smoke is back. How many people does it make sick?",
    audience: "If you breathe the haze",
    answer: "Not known yet: the checks that answer it run in December, when the satellite and health data for the 2026 season arrive.",
    methods: "/haze/article/",
    operational: {
      verdict: "feasibility only",
      scope: "none until the December checks are scored",
      blocker: "Most checks wait for data that arrive in December: the satellite smoke products for October 2026 and the national health counts.",
      needs: "The December scoring, in the order the plan sets, and the health ministry's counts by age.",
    },
  },
  {
    slug: "poverty", dir: "poverty-map",
    question: "Can a satellite tell you which districts are poor?",
    audience: "If you decide where aid goes",
    answer: "Between provinces, yes. Within one, no — and the usual way of checking "
      + "such a map makes it look much more accurate than it is.",
    methods: "/poverty/article/",
    // Whether this could run in daily operations, and what stops it. Stated once,
    // because a judgement written into ten templates drifts.
    operational: {
      verdict: "feasibility only",
      scope: "none — the model's own map is deliberately not published",
      blocker: "The deciding check failed — skill measured by holding out one whole province at a time. A random split of the same rows scores far higher, and that gap is the flattery a non-spatial split buys rather than skill.",
      needs: "Skill measured the way the map would be used: predicting a province the model has never seen. Until then the page shows the official figures and no map of its own.",
    },
  },
  {
    slug: "rice", dir: "rice-security",
    question: "Indonesia counts its rice harvest two months late. Can a satellite do better?",
    audience: "If you buy, mill or store rice",
    answer: "It can tell you when the harvest lands, weeks early. It cannot tell you "
      + `how much: halve how often the satellite looks and `
      + `${pc(1 - W.rice.thinning.ladder[1].cycles_vs_full)} of the harvests disappear. `
      + "The limit is how often it looks, not how finely it sees.",
    methods: "/rice/article/",
    // Whether this could run in daily operations, and what stops it. Stated once,
    // because a judgement written into ten templates drifts.
    operational: {
      verdict: "feasibility only",
      scope: "none of it",
      blocker: "All five checks failed, including both deciding ones. The one that decides it asks whether the detector works on a season it has not seen; running it on new radar every week would put that question to the test in public, every week. The reconciliation that looks strongest appears only after fitting to the same official statistics it is meant to predict.",
      needs: "A better model. Collecting the data faster would not help.",
    },
  },
  {
    slug: "forest", dir: "forest-watch",
    question: "Is Indonesia's forest still disappearing?",
    audience: "If you care about Indonesia's forest",
    answer: forestAnswer(),
    methods: "/forest/article/",
    // Whether this could run in daily operations, and what stops it. Stated once,
    // because a judgement written into ten templates drifts.
    operational: {
      verdict: "feasibility only",
      scope: "none — a study over a fixed window, not a live service",
      blocker: "Both checks on the radar alerts failed: they missed more than a quarter of 2025's old-growth loss, and much of what they flagged does not show as loss in the yearly map.",
      needs: "Alerts that catch most of the clearing and agree with the yearly map, and someone responsible for acting on them.",
    },
    dash: "Explore the data",
  },
  {
    slug: "nightlights", dir: "nightlights-pulse",
    question: "Is your night getting brighter?",
    audience: "If you care about the night sky",
    answer: nightAnswer(),
    methods: "/nightlights/article/",
    // Whether this could run in daily operations, and what stops it. Stated once,
    // because a judgement written into ten templates drifts.
    operational: {
      verdict: "feasibility only",
      scope: "none of it",
      blocker: "The check on years the model had not seen failed: the mapping beats simply assuming last year's growth in fewer provinces than the bar set in advance required. It was also scored on a single year rather than the several-year rolling test set out in advance.",
      needs: "A mapping that beats simply assuming last year's growth. Getting the data is not the problem here.",
    },
  },
  {
    slug: "airquality", dir: "air-quality",
    question: "Your air app says the air is fine. Who measured it?",
    audience: "If you breathe Jakarta's air",
    answer: airAnswer(),
    methods: "/airquality/article/",
    // Whether this could run in daily operations, and what stops it. Stated once,
    // because a judgement written into ten templates drifts.
    operational: {
      verdict: "blocked by inputs",
      scope: "none — a study over a fixed window, not a live service",
      blocker: "No reference-grade monitor around Jakarta publishes open readings, so neither an app's number nor a forecast can be checked as it happens. The earlier forecast also failed four of its six checks, the decisive one on data coverage.",
      needs: "Reference-grade monitors whose hourly readings are published as open data. That is a network and data-policy problem, not a modelling one.",
    },
  },
  {
    slug: "gdp", dir: "gdp-crosscheck",
    question: "Is Indonesia's 5% growth real?",
    audience: "If you rely on official growth figures",
    answer: gdpAnswer(),
    methods: "/gdp/article/",
    // Whether this could run in daily operations, and what stops it. Stated once,
    // because a judgement written into ten templates drifts.
    operational: {
      verdict: "feasibility only",
      scope: "none — a one-off check of the official figures, not a monitor",
      blocker: "This is a study, not a product. Several checks rest on annual data with only a few test years. The two quarterly indicators barely follow their sectors even in the years they were fitted on. Services have no separate measure at all.",
      needs: "Separate quarterly measures for services, and indicators that follow their sectors in the fitted years.",
    },
  },
  {
    slug: "trade", dir: "trade-complexity",
    question: "What could Indonesia make next?",
    audience: "If you plan an industry",
    answer: "The shortlist is bananas and T-shirts. Of 400 candidate products, the ones "
      + "within reach and worth learning number two.",
    methods: "/trade/article/",
    // Whether this could run in daily operations, and what stops it. Stated once,
    // because a judgement written into ten templates drifts.
    operational: {
      verdict: "feasibility only",
      scope: "none of it",
      blocker: "The export reconciliation against UN Comtrade failed, and so did the nickel capital-goods test.",
      needs: "The export figures agreeing with UN Comtrade within the tolerance first. Trade statistics are revised for years after publication, so daily use would also need a rule for handling revisions.",
    },
  },
  {
    slug: "narrative", dir: "global-narrative",
    question: "Who in the world is actually paying attention to Indonesia?",
    audience: "If you work on Indonesia's image abroad",
    answer: "Its neighbours, and very nearly nobody else.",
    methods: "/narrative/article/",
    // Whether this could run in daily operations, and what stops it. Stated once,
    // because a judgement written into ten templates drifts.
    operational: {
      verdict: "unproven",
      scope: "none yet — and nothing here has failed",
      blocker: "No check failed, but two of four have not run. A check that has not run has not passed, so it cannot be called deployable either way.",
      needs: "The two outstanding checks run. Its news sources are already updated almost as events happen, so of every case here this is the one whose readiness is a question of evidence rather than engineering.",
    },
  },
  {
    slug: "elnino", dir: "el-nino-rice",
    question: "El Niño is back. Will Indonesia's rice harvest shrink, or just arrive late?",
    audience: "If you follow rice stocks, imports or the planting season",
    answer: elninoAnswer(),
    methods: "/elnino/article/",
    // Whether this could run in daily operations, and what stops it. Stated once,
    // because a judgement written into ten templates drifts.
    operational: {
      verdict: "feasibility only",
      scope: "Not yet. The rain dates are published so they can be checked against this season's real rains. Do not plan on them.",
      blocker: "There is no harvest forecast: tested on past years, ours did worse than a simple average of recent years. The rain dates extend a straight line past every season on record, so they are untested.",
      needs: "BMKG's actual start dates for each season zone, harvest figures from before BPS changed its method, and regency harvests in tonnes rather than area.",
    },
    dash: "Waiting for the rain",
  },
  {
    slug: "riceasean", dir: "rice-asean",
    question: RICEASEAN.question,
    audience: "If you follow the rice season in Southeast Asia",
    // Assembled by the case's pipeline from its check records and season monitor (wording.answer_card), so the
    // dates, counts and places cannot drift from the pages.
    // "(BMKG's in Cambodia)" is the frozen wording's shorthand; spelled out here, where it
    // meets a reader with no context. If the wording changes, this simply stops applying.
    answer: RICEASEAN.answer_card.replace("(BMKG's in Cambodia)",
      "(Cambodia publishes no rule of its own, so Indonesia's BMKG rule is used there)"),
    methods: "/riceasean/article/",
    // Whether this could run in daily operations, and what stops it. Stated once,
    // because a judgement written into ten templates drifts.
    operational: {
      verdict: "feasibility only",
      scope: "No. This is not a forecast. The dashboard is a snapshot of the rains up to the date printed on it and changes only when the page is updated. The daily early dates for Java have not yet been compared with the final rain data.",
      blocker: "Our dates come from rainfall-only versions of the agencies' criteria and fall weeks before the agencies' own announcements, so they are not the official dates. The daily dates for Java rest on preliminary rain from few gauges and are untested until the final rain arrives. Official planting and harvest figures come as totals for whole provinces, and the radar's planting marks did not follow them closely enough to pass. Since Sentinel-1A stopped, Karawang is seen by one radar satellite.",
      needs: "The early-date check scored at the end of Java's season, the agencies' own station records, and planting dates for districts or villages, not whole provinces.",
    },
    dash: "Rice Season Watch",
  },
  {
    slug: "airasean", dir: "air-asean",
    question: AIRASEAN.question,
    audience: "If you work with air-quality data in Southeast Asia",
    // Assembled by the case's exporter from its check records and the figures added after the results
    // (summary.answer_card), so the counts and the outcome words cannot drift from the pages.
    answer: AIRASEAN.answer_card,
    methods: "/airasean/article/",
    // Whether this could run in daily operations, and what stops it. Stated once,
    // because a judgement written into ten templates drifts.
    operational: {
      verdict: "feasibility only",
      scope: "Not as a live service. The dashboard shows past daily estimates up to the last day of GEOS-CF's public replay, which runs weeks behind the present.",
      blocker: "Outside Thailand the uncertainty ranges held the measured value far less often than they promised, and both corrections caught fewer days above Thailand's 24-hour standard than GEOS-CF itself. Most of the cities it was scored in have a single monitor, and the estimates can be no newer than GEOS-CF's replay.",
      needs: "Uncertainty ranges calibrated on places unlike Thailand, GEOS-CF's daily forecasts in place of the replay (checked the same way), and scoring against more reference monitors outside Thailand.",
    },
    dash: `Estimates to ${AIRASEAN.freshness.last_estimate_label}`,
  },
  {
    slug: "electric-car", dir: "energy-transition",
    question: "How clean is your electric car, really?",
    audience: "If you drive an electric car, or wonder about getting one",
    answer: carAnswer(),
    methods: "/electric-car/article/",
    // Whether this could run in daily operations, and what stops it. Stated once,
    // because a judgement written into ten templates drifts.
    operational: {
      verdict: "deployable with limits",
      scope: "Year by year, for where coal and clean power capacity grow by province, and for the NO2 over the large coal sites and nickel parks. NOT a ranking of provinces, NOT a measure of any one plant's output from month to month, and not night lights in place of electricity use.",
      blocker: "Three checks failed: no single ranking of provinces held when the scores were weighed differently, a reported cut in output at Suralaya from late August 2023 did not show in that September's NO2, and the growth in night lights did not follow the growth in electricity sold. ESDM's yearly books list capacity by province, not by plant, and show far less coal in Southeast Sulawesi than the plant register puts at the Konawe nickel park; the output of plants built for their owners' own use is published only as a national total.",
      needs: "ESDM's plant list with each plant's capacity, owner and start date; the output of plants for own use by province or plant; and NO2 from one consistent satellite processing for comparisons between years.",
    },
    dash: "Explore the data",
  },
  {
    slug: "transport", dir: "transport",
    question: "Is public transport winning in Greater Jakarta?",
    audience: "If you commute in Greater Jakarta",
    answer: transportAnswer(),
    methods: "/transport/article/",
    // Whether this could run in daily operations, and what stops it. Stated once,
    // because a judgement written into ten templates drifts.
    operational: {
      verdict: "feasibility only",
      scope: "The yearly record of riders, of the official shares and of who lives near a frequent bus or train, read when the agencies publish. Not trip times or costs, and not a trip planner.",
      blocker: "The time and cost models failed their checks against what commuters told BPS, so no comparison of a single trip by bus, train, motorbike or car can be offered. The official public-transport shares count different things and publish no method, and the train timetables are entered by hand.",
      needs: "Trip times and costs that match the commuter survey, which takes real trip lengths and what commuters pay to park; official train timetables; and a published method and definition for the official shares.",
    },
    dash: "Explore the data",
  },
];

export const BY_SLUG = Object.fromEntries(CASES.map((c) => [c.slug, c]));

// Which cases the site lists, in the order the front page shows them. From October 2026 each case is rebuilt around the
// questions people ask (research, a plan frozen before any result, then one main page, its article and its video); the
// owner, 2026-10-27: "let's hide the cases not yet revamped". A case joins this list when its rebuild is published. The
// others stay in CASES above, complete but unlisted, because ops/gates, ops/stack, ops/assistant and ops/deposit parse
// every slug/dir pair in this file, and the video tools read it too.
// 19 November 2026, the owner: "let's start from the 4 revamped cases first, hide the others": only the four studies whose
// pages and videos went through the November source audit are listed; GDP, air quality, forest and transport wait.
const SHOWN = ["nightlights", "elnino", "electric-car", "fire", "forest", "gdp"];   // forest listed with its video, GDP on the owner's word, 26 Nov 2026
export const LISTED = SHOWN.map((s) => BY_SLUG[s]);
export const isListed = (slug) => SHOWN.includes(slug);

// Cases whose dashboard and plain-language page are one main page at /<slug>/: the story first, then the tools under
// "Explore the data" (#explore). Their old /<slug>/plain/ address forwards to the main page.
const MERGED = new Set(["electric-car", "gdp", "elnino", "nightlights", "airquality", "forest", "transport", "fire"]);

/** The plain-language URL for a case, or null if it has no such page yet. A merged case tells it on its main page. */
export const plainUrl = (slug) => (BY_SLUG[slug] ? (MERGED.has(slug) ? `/${slug}/` : `/${slug}/plain/`) : null);

/** The interactive dashboard, and what to call the link — a map for some cases. A merged case's tools sit under the story. */
export const dashUrl = (slug) => (MERGED.has(slug) ? `/${slug}/#explore` : `/${slug}/`);
export const dashLabel = (slug) => BY_SLUG[slug]?.dash ?? "Dashboard";

/** Where "how it was checked" should go for this case. */
// `methods` pointed haze, poverty and rice at /work/#<slug> — the three in-page deep
// sections on the index — rather than at their technical articles, which all exist and
// return 200. So "How it was checked →" scrolled the reader down the SAME page instead
// of taking them to the methods, and on /work/ itself it was a link to nowhere: the
// audit found it as a page linking to itself. The deep sections are still there and
// still reachable by scrolling; this label now goes where it says it goes.
export const methodsUrl = (slug) => BY_SLUG[slug]?.methods ?? `/${slug}/article/`;

/**
 * The case's card art, or null if it has none.
 *
 * Read off the filesystem rather than hand-listed, because a hand-kept list of which
 * cases have art would drift the moment one is added. All ten are now purpose-drawn
 * SVGs animated with the phenomenon they measure — nightlights and poverty were the
 * last two stills and are drawn by openstudy/tools/make_tiles.py from those cases' own
 * published data. `animated` is still reported rather than assumed, because the next
 * case added may arrive with a photograph and the pages should degrade rather than lie.
 *
 * Both pages had their own copy of this and they returned different shapes — one a
 * string, one an object — which is how /work/ ended up passing an object straight into
 * a src attribute.
 */
export const tileFor = (slug) => {
  // A card can also be a short silent loop cut from the study's video (19 November 2026, the owner: "change animation in
  // electric car as car"): <slug>.webm and <slug>.mp4 with a still <slug>-poster.webp, which readers who ask for less
  // motion see instead. The pages play it muted and looping; the still is also the video's poster.
  const has = (f) => existsSync(new URL(`../../public/tiles/${f}`, import.meta.url));
  if (has(`${slug}.webm`) && has(`${slug}.mp4`) && has(`${slug}-poster.webp`))
    return { src: `/tiles/${slug}-poster.webp`, animated: true,
             video: { webm: `/tiles/${slug}.webm`, mp4: `/tiles/${slug}.mp4` } };
  for (const ext of ["svg", "jpg"]) {
    if (existsSync(new URL(`../../public/tiles/${slug}.${ext}`, import.meta.url)))
      return { src: `/tiles/${slug}.${ext}`, animated: ext === "svg" };
  }
  return null;
};

// There was an ANIMATED count here, exported so copy could say "eight of the ten
// move". Nothing consumes it now that all ten do, and an unused export that encodes a
// fact about the tiles is exactly the kind of thing that goes quietly wrong: it would
// keep computing a correct number that no page reads. `tileFor().animated` remains,
// because it is derived per call and cannot drift.

/**
 * A count as an English word, for sentences that start with one.
 *
 * "10 are answered here" reads as a stray figure; "Ten" reads as prose. This was a
 * lookup table covering 1-12, which silently degraded to the numeral at 13 — fine, but
 * only by luck. It now covers any count and falls back to the numeral explicitly, so a
 * site with thirty cases still reads correctly.
 */
const WORDS = ["zero", "one", "two", "three", "four", "five", "six", "seven", "eight",
               "nine", "ten", "eleven", "twelve", "thirteen", "fourteen", "fifteen",
               "sixteen", "seventeen", "eighteen", "nineteen", "twenty"];
export const word = (n) => WORDS[n] ?? String(n);
export const Word = (n) => {
  const w = word(n);
  return w[0].toUpperCase() + w.slice(1);
};
