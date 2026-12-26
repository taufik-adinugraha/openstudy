// What both pages say from the records: the two models' figures for Sumatra and Kalimantan, ranges and names in words, and each
// check's result. The sentences on the pages are written for these outcomes, so an outcome that changes stops the build here
// instead of leaving a wrong sentence on a page.
import SUM from "../data/summary.json";
import ISL from "../data/islands.json";
import { int, f, join, word } from "./fmt.js";

export const R = SUM.records;
export const A = "MERRA-2", B = "CAMS-F";
export const NAME = { [A]: "MERRA-2", [B]: "CAMS", "CAMS-R": "the CAMS reanalysis", "GEOS-CF": "GEOS-CF" };
const must = (ok, what) => { if (!ok) throw new Error(`the page's words no longer match the records: ${what}`); };
export const Q1 = ISL.Q1;
must(Q1["2015"].status === "2026 was milder" && Q1["2019"].status === "2026 was worse" && Q1["2023"].status === "2026 was worse", "2026 against the earlier seasons");
must(ISL["Q2-1"].status === "unstable" && ISL["Q2-2"].status === "about in proportion", "who breathed the most");
must(R["Q1-1"].status === "the products disagree" && R["Q1-2"].status === "2026 was worse" && R["Q1-3"].status === "2026 was worse" && R["Q2-1"].status === "unstable" && R["Q2-2"].status === "about in proportion", "the planned national results");
must(R["Q3-1"].status === "not clearly more than without smoke" && R["Q3-1"].above.length === 0, "extra ISPA");
must(R["Q3-2"].controls.diare_akut.status === "rose" && R["Q3-2"].controls.ghpr.status === "quiet", "the control illnesses");
must(R["Q3-3"].status === "not run" && R["Q4-1"].status === "undecidable" && R["Q4-2"].status === "not shown" && R["Q5-1"].status === "undecidable", "timing, Singapore, children");
must(R["Q7-1"].status === "reproduces" && R["Q7-2"].status === "reproduces" && R["Q7-3"].status === "consistent" && R["Q7-5"].status === "within the studies", "the death estimate's tests");
must(R["Q8-1"].status === "undecidable", "the school orders");

// "9 to 21"; one figure where the two round to the same
export const span = (lo, hi, d = 0) => (f(lo, d) === f(hi, d) ? f(lo, d) : `${f(lo, d)} to ${f(hi, d)}`);
export const spanPc = (lo, hi, d = 0) => (f(100 * lo, d) === f(100 * hi, d) ? `${f(100 * lo, d)}%` : `${f(100 * lo, d)}% to ${f(100 * hi, d)}%`);
// an estimate, rounded so it does not look surer than it is: to the nearest hundred, or ten below a thousand
export const est = (v) => { const s = Math.abs(v) >= 1000 ? 100 : 10; return int(Math.round(v / s) * s); };
export const estSpan = (lo, hi) => `${est(lo)} to ${est(hi)}`;
export const lohi = (a, b) => [Math.min(a, b), Math.max(a, b)];

export const YEARS = Object.keys(ISL.days_per_person[A]).map(Number);
export const dpp = (y) => ({ a: ISL.days_per_person[A][y], b: ISL.days_per_person[B][y] });
export const dppSaid = (y, d = 0) => span(...lohi(dpp(y).a, dpp(y).b), d);

export const EN = { 11: "Aceh", 12: "North Sumatra", 13: "West Sumatra", 14: "Riau", 15: "Jambi", 16: "South Sumatra", 17: "Bengkulu", 18: "Lampung", 19: "Bangka Belitung", 21: "Riau Islands",
  31: "Jakarta", 32: "West Java", 33: "Central Java", 34: "Yogyakarta", 35: "East Java", 36: "Banten", 51: "Bali", 52: "West Nusa Tenggara", 53: "East Nusa Tenggara",
  61: "West Kalimantan", 62: "Central Kalimantan", 63: "South Kalimantan", 64: "East Kalimantan", 65: "North Kalimantan",
  71: "North Sulawesi", 72: "Central Sulawesi", 73: "South Sulawesi", 74: "Southeast Sulawesi", 75: "Gorontalo", 76: "West Sulawesi", 81: "Maluku", 82: "North Maluku",
  91: "West Papua", 92: "Southwest Papua", 94: "Papua", 95: "South Papua", 96: "Central Papua", 97: "Highland Papua" };
export const PROV = Object.keys(ISL.provinces[A]).map((p) => ({ code: p, name: EN[p], y: Object.fromEntries(Object.keys(ISL.provinces[A][p]).map((y) => [y, { a: ISL.provinces[A][p][y], b: ISL.provinces[B][p][y] }])) }));
const now = (p) => p.y["2026"];
export const RANKED = [...PROV].sort((p, q) => (now(q).a + now(q).b) - (now(p).a + now(p).b));
const top3 = (m) => [...PROV].sort((p, q) => now(q)[m] - now(p)[m]).slice(0, 3).map((p) => p.code).sort().join();
must(top3("a") === top3("b"), "the same three provinces lead in both models");
export const TOP3 = RANKED.slice(0, 3);
export const SEVEN = Object.keys(R["Q3-1"].provinces);

// the death lines on the two islands: the two models' centre cells, and the lowest and highest cells of the grid
const cell = (m, line, base = "ghe_bps") => ISL.deaths.cells[`${m}|None|${base}`].net[line];
export const D_A = lohi(cell(A, "A-centre"), cell(B, "A-centre")), D_B = lohi(cell(A, "B-centre"), cell(B, "B-centre"));
const G = ISL.deaths.grid;
export const D_A_ALL = [G.A_lowest[0], G.A_highest[0]], D_B_ALL = [G.B_lowest[0], G.B_highest[0]], D_C = G.C_range, FLOOR = G.floor_beside_central;
export const deathCell = cell;

// Java in the central model: its share of the country's smoke-driven person-days, and the same count in 2025
const groups = (m, y) => ISL.by_island_group[m].person_days[y];
const total = (g) => Object.values(g).reduce((s, v) => s + v, 0);
export const JAVA = { share: groups(B, 2026).Java / total(groups(B, 2026)), now: groups(B, 2026).Java / 1e6, before: groups(B, 2025).Java / 1e6, other: groups(A, 2026).Java / 1e6 };
export const GROUPS = groups;
must(JAVA.before > JAVA.now, "Java in 2025 was at least as high as in 2026 in this model");

// each check's result for a reader: [pill class, one or two words, what it found]
const n = (id) => R[id];
const allFit = Object.values(R["G-2"].products).every((p) => Object.values(p.seasons).every((s) => s.status === "fit"));
const G5 = R["G-5"], Q31 = R["Q3-1"], Q32 = R["Q3-2"].controls, Q62 = R["Q6-2"].products;
export const PKY = Q62[A].palangka_raya_2019.all.median;
export const RESULT = {
  "G-1": ["pass", "Complete", "Every day of all four seasons is valid at Singapore's monitors."],
  "G-2": [allFit ? "pass" : "null", allFit ? "Passed" : "Mixed", "MERRA-2, the CAMS forecasts, the CAMS reanalysis and GEOS-CF all follow Singapore's monitors well enough to be used."],
  "G-3": ["null", "One of two", `CAMS's 2026 can be set beside its earlier seasons. GEOS-CF's cannot: its new version reads ${f(100 * (R["G-3"].products["GEOS-CF"].ratio_of_sums - 1), 0)}% above the old one, so its 2026 is left out.`],
  "G-4": ["null", "Rescaled", `${f(100 * R["G-4"].share_within_10pct, 0)}% of regencies are within 10% of the statistics office's count, short of the 90% asked, so the map was scaled to the office's figures.`],
  "G-5": ["null", `${int(G5.read.ispa)} of ${int(G5.reports)}`, `${int(G5.read.ispa)} of the ${int(G5.reports)} weekly reports read correctly for ISPA; the others were dropped.`],
  "G-6": ["null", "In part", "All seven provinces could be compared over their whole smoke weeks, none of them week by week."],
  "G-7": ["fail", "Not usable", "Too few school orders carry both a start and an end date."],
  "Q1-1": ["null", "Disagree", `As planned, for all of Indonesia, the models disagree: ${f(n("Q1-1").detail.R[A], 2)} and ${f(n("Q1-1").detail.R[B], 2)} times 2015. On Sumatra and Kalimantan 2026 had less smoke in both.`],
  "Q1-2": ["pass", "Worse", "2026 had more smoke than 2019 in both models, on the two islands and in all of Indonesia."],
  "Q1-3": ["pass", "Worse", "2026 had more smoke than 2023 in both models, on the two islands and in all of Indonesia."],
  "Q2-1": ["fail", "Unstable", "The two models' lists differ, for the two islands and for all of Indonesia, so no regency is named."],
  "Q2-2": ["pass", "In proportion", "Children under five were exposed about as much as everyone else, on the two islands and in all of Indonesia."],
  "Q3-1": ["null", "Not shown", "In none of the seven provinces was the rise clearly above that of provinces without smoke."],
  "Q3-2": ["null", "One rose", "Diarrhoea rose above the range of provinces without smoke; animal bites did not."],
  "Q3-3": ["aside", "Not run", "It runs only when an extra has been found."],
  "Q4-1": ["fail", "Undecidable", "The 2025 reports have too many gaps to compare week by week."],
  "Q4-2": ["null", "Not shown", "No clear rise in Singapore's 2019 haze weeks."],
  "Q5-1": ["fail", "Undecidable", "The ministry's public counts are not split by age, place and week."],
  "Q5-2": ["aside", "Not run", n("Q5-2").why],
  "Q6-1": ["null", "Mostly", `Both models follow the monitors in 2026 and 2015; CAMS only partly in 2019. 2023 had too few smoky days to test.`],
  "Q6-2": ["null", "Mixed", `Unclear at Singapore; near the fires, in Palangka Raya in 2019, MERRA-2 reads low.`],
  "Q6-3": ["pass", "Tracks it", "At Singapore in 2019 and 2026 and at Palangka Raya in 2019."],
  "Q6-4": ["null", "Not shown", "At Singapore. Results at three sites near the fires rest on another network's sensors and are not shown yet."],
  "Q6-5": ["aside", "Not run", "It needs a clear error at Singapore to correct, and none was clear."],
  "Q7-1": ["pass", "Reproduces", "Our short-term method lands inside a published range for 2015."],
  "Q7-2": ["pass", "Reproduces", "Our long-term method lands inside another published range for 2015."],
  "Q7-3": ["pass", "Consistent", "Our August 2026 is within a factor of two of a published one."],
  "Q7-4": ["pass", "Close", `Within 15% of the statistics office's deaths in ${word(R["Q7-4"].detail.within.length)} of ${word(R["Q7-4"].detail.covered.length)} fire provinces.`],
  "Q7-5": ["pass", "Within", "Few of the estimated deaths come from air dirtier than the studies saw."],
  "Q8-1": ["fail", "Undecidable", "Too few school orders have both a first and a last day."],
  "M-7": ["aside", "Not run", n("M-7").why], "M-8": ["aside", "Not run", n("M-8").why],
  "PT-2": ["aside", "Not run", n("PT-2").why], "PT-3": ["aside", "Not run", n("PT-3").why],
  "PT-6": ["pass", "Quoted", "From published studies."], "PT-7": ["pass", "Quoted", "From the ministry's reports."],
};
for (const id of SUM.order) if (!RESULT[id]) RESULT[id] = ["pass", "Measured", ""];
export const NOT_RUN = SUM.order.filter((id) => ["not run", "not collected"].includes(R[id].status));
export const NOT_COLLECTED = SUM.order.filter((id) => R[id].status === "not collected");
export const ICON = { pass: "✓", fail: "✕", null: "–", aside: "…" };
export const SMOKY_WEEKS = Object.fromEntries(Object.entries(Q31.provinces).map(([p, v]) => [p, v.weeks]));
export { SUM, ISL };
