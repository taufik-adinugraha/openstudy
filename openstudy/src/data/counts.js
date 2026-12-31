// What the glossy objects count, and how that is said: the cubes, sheaves, flames and stumps of the road (pages/index.astro), of the
// plates of the Questions page (pages/work.astro), which has homes and columns too, and of the openings of the studies' own pages
// (shared/components/Opening.astro). One place, so the two cannot disagree. Each
// takes the study's own record and returns
//   data   what the scene draws (scripts/home/road-charge.js, road-stops.js)
//   said   the line over the key, beside the picture; list: the same where there is no picture (the road page as a list)
//   parts  the key: [the swatch's CSS, the number, its words]
const N = (v) => v.toLocaleString("en-US");
const day = (md) => new Date(`2026-${md}T00:00:00Z`).toLocaleDateString("en-GB", { day: "numeric", month: "long", timeZone: "UTC" });

// whole percents of the electricity on the public grid that add to a hundred, as the electric car study's opening counts them
export function cubes({ coal_share, clean_share, year }) {
  const coal = Math.round(coal_share * 100), clean = Math.round(clean_share * 100), gas = 100 - coal - clean;
  return { data: { coal, gas, clean }, said: `Each cube is one percent of the electricity on Indonesia's public grid in ${year}, by what made it:`, list: `Electricity on Indonesia's public grid in ${year}, in percent:`,
    parts: [["background:#D9A746", coal, "coal"], ["background:#7C8FA6", gas, "gas and oil"], ["background:#5ABE86", clean, "clean sources"]] };
}
// the January-April harvest of the year before the fall; what was missing from the next one, and how much of that the rest of the
// crop year made up (el-nino-rice, revamp/series.json, national.falls)
export function sheaves(fall) {
  const short = Math.round(-fall.jan_apr_change * 100), late = Math.round(-fall.jan_apr_change * fall.rest_of_crop_year_made_up_share * 100), came = 100 - short, lost = short - late;
  return { data: { came, late, lost }, said: `Each sheaf is one percent of the January–April harvest of ${fall.season}. In ${fall.season + 1}:`, list: `The January–April harvest of ${fall.season + 1}, in percent of the one in ${fall.season}:`,
    parts: [["background:#F0B73C", came, "came in"], ["background:#22CDB3", late, "made up in the rest of the crop year"], ["box-shadow:inset 0 0 0 1.5px #8FA39B", lost, "not made up"]] };
}
// the fire detections of each season on record (fire-haze, season.json)
export function flames({ season_by_year, season_window: w }) {
  const data = Object.entries(season_by_year).sort(), most = data.reduce((x, y) => (y[1] > x[1] ? y : x)), last = data[data.length - 1], when = `over western Indonesia from ${day(w.from)} to ${day(w.to)}`, css = "background:linear-gradient(#F0401C, #FFC53A)";
  return { data, said: `Each flame is one year, ${data[0][0]} to ${last[0]}, as tall as its number of fire detections ${when}:`, list: `Fire detections ${when}:`,
    parts: most === last ? [[css, N(most[1]), `in ${most[0]}, the most`]] : [[css, N(most[1]), `in ${most[0]}, the most`], [css, N(last[1]), `in ${last[0]}`]] };
}
// the old-growth forest lost in the peak year and in the last one, a stump for every UNIT hectares (forest-watch, revamp/series.json)
const UNIT = 10000;
export function stumps({ years, old_growth_ha: ha }) {
  const cut = (i) => ({ year: years[i], n: Math.round(ha[i] / UNIT) }), then = cut(ha.indexOf(Math.max(...ha))), now = cut(ha.length - 1);
  return { data: { then, now }, said: `Each stump is ${N(UNIT)} hectares of old-growth forest lost in a year:`, list: `Old-growth forest lost in a year, in units of ${N(UNIT)} hectares:`,
    parts: [["background:#FFD9A0", now.n, `in ${now.year}`], ["background:#A98F6C", then.n, `in ${then.year}, the most since ${years[0]}`]] };
}
// the people who live where the satellite sees light at night, and those where it sees none (nightlights-pulse, revamp.json, people_dark)
export function homes({ year, share }) {
  const dark = Math.round(share * 100), lit = 100 - dark;
  return { data: { lit, dark }, said: `Each home is about one percent of Indonesians in ${year}, by whether the satellite sees light at night where they live:`, list: `Indonesians in ${year}, in percent, by whether the satellite sees light at night where they live:`,
    parts: [["background:#FFB545", lit, "where it sees light"], ["background:#6C8993", dark, "where it sees none"]] };
}
// the official growth of each year (gdp-crosscheck, revamp/series.json, contributions)
export function columns(rows) {
  const data = rows.map((r) => [r.year, r.gdp_growth]).sort((a, b) => a[0] - b[0]), P = (v) => `${v < 0 ? "−" : ""}${Math.abs(v).toFixed(1)}%`, last = data[data.length - 1], low = data.reduce((a, b) => (b[1] < a[1] ? b : a)), falls = data.filter((d) => d[1] < 0).length;
  return { data, said: `Each column is one year, ${data[0][0]} to ${last[0]}, as tall as the economy's official growth that year. The line is at 5%:`, list: "The economy's official growth in a year:",
    parts: [["background:#8FCBFF", P(last[1]), `in ${last[0]}`], ["background:#FF5F4C", P(low[1]), `in ${low[0]}, ${falls === 1 ? "the only fall" : "the lowest"}`]] };
}
