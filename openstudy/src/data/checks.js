// Every check with a pass mark in the listed studies, and how each came out, counted from the records that the studies' own pages read.
// Read by the page on how results are checked (/standards/) and by its glossy abacus (scripts/home/open-abacus.js), one bead a check.
//   pass    it met the mark set for it
//   fail    it did not
//   unsure  the data could not settle it either way
//   open    not scored: its data is still to come, it was not run, or it was set aside because a check it rests on had failed
// A listed study without a line in FROM stops the build. (gates.json is an old count over every study's directory: not used here.)
import { existsSync } from "node:fs";
import { LISTED, methodsUrl } from "./cases.js";
import LIGHTS from "../../../cases/nightlights-pulse/web/src/data/article.json";
import LIGHTS_NEW from "../../../cases/nightlights-pulse/web/src/data/revamp.json";
import LIGHTS_MATCH from "../../../cases/nightlights-pulse/web/src/data/ga4.json";
import RICE from "../../../cases/el-nino-rice/web/src/data/revamp/checks.json";
import CAR from "../../../cases/energy-transition/web/src/data/efficiency.json";
import CAR_AIR from "../../../cases/energy-transition/web/src/data/ev_air.json";
import PLANTS from "../../../cases/energy-transition/web/src/data/checks.json";
import FIRE from "../../../cases/fire-haze/web/src/data/results.json";
import FOREST from "../../../cases/forest-watch/web/src/data/revamp/checks.json";
import GROWTH from "../../../cases/gdp-crosscheck/web/src/data/revamp/checks.json";

export const OUTCOMES = ["pass", "fail", "unsure", "open"];
export const OUTCOME = {
  pass: { word: "passed", c: "#22CDB3" },
  fail: { word: "failed", c: "#FF5F4C" },
  unsure: { word: "cannot tell", c: "#FFB31A" },
  open: { word: "not scored", c: "#7C9BA5" },
};
// the words of the records, as the articles read them out
const WORD = {
  pass: "pass", passes: "pass", agrees: "pass", "kept up": "pass", yes: "pass",
  fail: "fail", fails: "fail", disagrees: "fail", "did not": "fail",
  inconclusive: "unsure", disclosed: "unsure",
  pending: "open", "not run": "open", not_run: "open",
};
const read = (w, id) => { const o = w === true ? "pass" : w === false ? "fail" : w == null ? "open" : WORD[w]; if (!o) throw new Error(`checks.js: the outcome "${w}" of ${id} has no line in WORD`); return o; };
const of = (o, get) => Object.entries(o).map(([id, x]) => [id, read(get(x), id)]);

const FROM = {
  // the seven of October 2026 and the four of August; of those, the third was never scored
  nightlights: () => [...LIGHTS_NEW.checks.map((c) => [c.id, read(c.verdict, c.id)]), ...of(LIGHTS.gates, (g) => g.pass), ["G-A3", "open"], ["G-A4", read(LIGHTS_MATCH.verdict, "G-A4")]],
  elnino: () => [...of(RICE.earlier, (c) => c.status), ...of(RICE.new, (c) => c.status), ["G-R10", read(RICE.watch.status, "G-R10")]],
  // the car's ten and the eight of its paper on power plants
  "electric-car": () => [...CAR.checks.map((c) => [c.id, read(c.pass, c.id)]), ["EA-1", read(CAR_AIR.results.EA1.pass, "EA-1")], ["EA-2", read(CAR_AIR.results.EA2.pass, "EA-2")], ...PLANTS.map((c) => [c.id, read(c.status, c.id)])],
  // the recovery checks rest on two others: while one of those has failed they are set aside, whether or not they ran
  fire: () => { const aside = ["RE-G1", "RE-G2"].some((id) => FIRE.checks[id].status === "fail"), later = [...FIRE.not_run, ...FIRE.waiting].map((x) => [x, "open"]);
    return [...of(FIRE.checks, (c) => c.status).map(([id, o]) => [id, aside && id.startsWith("RE-P") ? "open" : o]), ...later]; },
  // the four with a pass mark; the later tests end in words of their own
  forest: () => of(FOREST.earlier.gates, (c) => c.status),
  gdp: () => of(GROWTH, (c) => c.outcome),
};
const lost = LISTED.filter((c) => !FROM[c.slug]).map((c) => c.slug); if (lost.length) throw new Error(`checks.js: no checks for the listed study ${lost.join(", ")}`);

// where each study shows its checks: its article, at that section where it has one
const SECTION = { nightlights: "#checks", "electric-car": "#checks", fire: "#checks", forest: "#checks" };
export const CHECKS = LISTED.map(({ slug }) => { const all = FROM[slug]().sort((a, b) => OUTCOMES.indexOf(a[1]) - OUTCOMES.indexOf(b[1])); return { slug, all, n: OUTCOMES.map((o) => all.filter(([, x]) => x === o).length), href: `${methodsUrl(slug)}${SECTION[slug] ?? ""}` }; });
export const TOTAL = OUTCOMES.map((_, k) => CHECKS.reduce((l, c) => l + c.n[k], 0));
export const ALL = TOTAL.reduce((l, x) => l + x, 0);
// how many of the listed studies pin the exact version of every package (a lockfile)
export const PINNED = LISTED.filter((c) => existsSync(new URL(`../../../cases/${c.dir}/uv.lock`, import.meta.url))).length;
