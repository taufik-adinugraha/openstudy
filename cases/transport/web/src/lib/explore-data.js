// The dashboard's data ("Explore the data"), assembled at build time from the case's records in data/revamp/. Every
// figure a tool shows is read here from a record or computed from one; nothing is typed. The result is written into the
// page once as JSON (components/ExploreDashboard.astro) and each tool's script (lib/explore-*.js) reads its own part.
// The band edges of the cost wording are the plan's own (spec/plan-2026-10.md, W-5), as in pages/index.astro.

const sh = (a, b) => (b ? (100 * a) / b : null);
const r2 = (v) => (v == null || !isFinite(v) ? null : Math.round(v * 100) / 100);
const sum = (xs) => xs.reduce((a, b) => a + (b ?? 0), 0);

// the plan's fixed bands for the cost wording (W-5): 50% or more, 20% to 50%, below 20%
export const COST_BANDS = [50, 20];
export const costWord = (v) => (v >= COST_BANDS[0] ? "competitive on cost" : v >= COST_BANDS[1] ? "competitive on cost for some trips" : "not competitive on cost");

// BPS's bands, in the tables' own order, with the words a reader meets. A list of keys is summed into one band.
const BANDS = {
  mode: ["27", [["private", "Own motorbike or car"], ["public", "Public transport, ojek and taxis included"], [["active", "other"], "Walking, cycling or other"]]],
  leave: ["19", [["00:00-05:59", "Before 6 am"], ["06:00-06:59", "6 to 7 am"], ["07:00-07:59", "7 to 8 am"], ["08:00-08:59", "8 to 9 am"], ["09:00-11:59", "9 am to noon"], ["12:00-23:59", "Noon or later"]]],
  far: ["15", [["<10", "Under 10 km"], ["10-19", "10 to 19 km"], ["20-29", "20 to 29 km"], [["30-39", "40-49", "50-59", "60+"], "30 km or more"]]],
  long: ["20", [["<30", "Under 30 minutes"], ["30-59", "30 to 59 minutes"], ["60-89", "60 to 89 minutes"], ["90-119", "90 to 119 minutes"], ["120+", "2 hours or more"]]],
  pay: ["35", [["<5000", "Under Rp 5,000"], ["5000-9999", "Rp 5,000 to 9,999"], ["10000-14999", "Rp 10,000 to 14,999"], ["15000-24999", "Rp 15,000 to 24,999"], ["25000+", "Rp 25,000 or more"]]],
};
const MONTH = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"];

function city(CM, FL, AC) {
  const T = CM.tables ?? {}, cities = CM.cities ?? [];
  if (!cities.length || !T["27"]) return null;
  // the shares of a set of BPS rows, summed first: one city, Jakarta's five, Bodetabek's eight, or the region's own row
  const profile = (names) => Object.fromEntries(Object.entries(BANDS).map(([q, [t, bands]]) => {
    const rows = names.map((n) => T[t]?.rows?.[n]).filter(Boolean);
    const tot = sum(rows.map((r) => r.total));
    return [q, bands.map(([k]) => r2(sh(sum(rows.map((r) => sum([].concat(k).map((x) => r[x])))), tot)))];
  }));
  const AROW = Object.fromEntries((AC.rows ?? []).map((r) => [r.area, r]));
  const FU = FL.units ?? [];
  const fi = Object.fromEntries(FU.map((u, i) => [u.bps, i]));
  const head = (names) => { const rows = names.map((n) => T["1"]?.rows?.[n]).filter(Boolean); return { commuters: sum(rows.map((r) => r.commuters)), cpct: r2(sh(sum(rows.map((r) => r.commuters)), sum(rows.map((r) => r.total)))) }; };
  const units = cities.map((c) => {
    const i = fi[c.bps], u = FU[i] ?? null, a = AROW[c.bps] ?? null;
    const dest = u ? (FL.pairs ?? []).filter((p) => p[0] === i).sort((x, y) => y[2] - x[2]).map(([, j, n]) => [FU[j].say, n, r2(sh(n, u.out)), j]) : [];
    return { bps: c.bps, say: c.say, jakarta: !!c.jakarta, ...head([c.bps]), x: u?.x ?? null, y: u?.y ?? null, p: profile([c.bps]),
      dest, outside: u ? [u.outside, r2(sh(u.outside, u.out))] : null, w500: a?.w500 ?? null, w1k: a?.w1k ?? null };
  });
  const group = (say, names, area) => ({ say, ...head(names), p: profile(names), w500: AROW[area]?.w500 ?? null, w1k: AROW[area]?.w1k ?? null });
  const jk = cities.filter((c) => c.jakarta).map((c) => c.bps), bd = cities.filter((c) => !c.jakarta).map((c) => c.bps);
  const seribu = AROW["Kepulauan Seribu"] ?? null;
  return { survey: CM.survey, source: CM.source, url: CM.url, units,
    labels: Object.fromEntries(Object.entries(BANDS).map(([q, [, bands]]) => [q, bands.map(([, lab]) => lab)])),
    cmp: { jakarta: group("Jakarta", jk, "Jakarta"), bodetabek: group("Bodetabek", bd, "Bodetabek"), region: group("Greater Jakarta", ["Jabodetabek"], "Jabodetabek") },
    seribu: seribu ? { say: seribu.say, population: seribu.population, w500: seribu.w500, w1k: seribu.w1k } : null,
    service: AC.service_date ?? null,
    // Jakarta's reach is a minimum: these TransJakarta stops are served only by minibuses whose timetable gives no frequency
    stops: AC.transjakarta_stops?.mikrotrans_only_stops != null ? { served: AC.transjakarta_stops.stops_served, mikro: AC.transjakarta_stops.mikrotrans_only_stops } : null };
}

function riders(RD) {
  const C = RD.w1?.counts ?? {}, DM = RD.dki_monthly ?? {};
  if (!C.krl) return null;
  // a monthly table's name as a reader would say it: the record's own source line, less its variable number and unit
  const plain = (t) => (t ? String(t).replace(/\s*\([^)]*\)/g, "").replace(/,\s*variable\s*\d+/i, "") : null);
  const mKrl = plain(C.krl?.["2025"]?.source), mDki = plain(C.transjakarta?.["2025"]?.source);
  const SYS = [["krl", "KRL", "k-1", RD.krl_monthly, mKrl], ["transjakarta", "TransJakarta", "k-2", DM.transjakarta, mDki],
    ["mrt", "MRT", "k-3", DM.mrt_jakarta, mDki], ["lrt_jakarta", "LRT Jakarta", "k-4", DM.lrt_jakarta, mDki],
    ["lrt_jabodebek", "LRT Jabodebek", "k-mute", null, null], ["airport_train", "Airport train", "k-mute", null, null]];
  return { sources: { krl: mKrl, dki: mDki }, sys: SYS.filter(([k]) => C[k]).map(([k, say, cls, monthly, msrc]) => {
    const c19 = C[k]["2019"] ?? {}, c25 = C[k]["2025"] ?? {};
    const ran = Array.isArray(c19.months_running) ? c19.months_running : null;         // the months of 2019 the system ran, where not all twelve
    const yearly = {};
    if (k === "krl") for (const [y, v] of Object.entries(RD.krl_yearly ?? {})) yearly[y] = [v, mKrl ?? ""];
    else {
      // a calendar year is summed from the monthly table only where all twelve months are in it
      const by = {};
      for (const [m, v] of monthly ?? []) (by[m.slice(0, 4)] ??= []).push(v);
      for (const [y, vs] of Object.entries(by)) if (vs.length === 12) yearly[y] = [sum(vs), `${msrc}, the twelve months added`];
      if (c19.riders != null) yearly["2019"] = [c19.riders, c19.source ?? ""];
      if (c25.riders != null) yearly["2025"] = [c25.riders, c25.source ?? ""];
    }
    const n19 = ran ? ran.length : 12;
    return { k, say, cls, monthly: monthly ?? null, msrc: msrc ?? null, y2019: c19.riders ?? null, months2019: n19,
      ran2019: ran ? [MONTH[Number(ran[0]) - 1], MONTH[Number(ran[ran.length - 1]) - 1]] : null, note2019: c19.note ?? null,
      base: c19.riders ? c19.riders / n19 : null,                                    // an average month of 2019, over the months it ran
      yearly: Object.entries(yearly).map(([y, [v, s]]) => [Number(y), v, s]).sort((a, b) => a[0] - b[0]) };
  }) };
}

function share(W2, FX) {
  if (!W2?.series) return null;
  const wc = W2.what_it_counts ?? null;
  const SCHED = ["transjakarta", "krl", "mrt", "lrt_jakarta", "lrt_jabodebek", "railink"], HAIL = ["ojek_online", "taxi_bajaj", "ask"];
  const SAY = { transjakarta: "TransJakarta", krl: "KRL", mrt: "MRT", lrt_jakarta: "LRT Jakarta", lrt_jabodebek: "LRT Jabodebek", railink: "Airport train", bus_angkot: "Regular buses and angkot",
    ojek_online: "Online ojek", taxi_bajaj: "Taxis and three-wheeled bajaj", ask: "Ride-hailing cars", kapal: "Boats", bus_sekolah: "School buses" };
  const t25 = FX.dki_share_target_2025_lkip ?? null, t35 = FX.dki_share_targets_2023_2025_lkip ?? null;
  // the transport agency's own yearly targets, each from a verified fact; a year with no fact is not drawn
  const own = [];
  for (const y of [2023, 2024]) if (t35?.values?.[`target_${y}_pct`] != null) own.push({ y, pct: t35.values[`target_${y}_pct`], source: t35.source, note: null });
  if (t25?.values?.target_2025_pct != null) own.push({ y: 2025, pct: t25.values.target_2025_pct, source: t25.source,
    note: t35?.values?.target_2025_first_pct != null ? `raised during 2025 from ${t35.values.target_2025_first_pct}%` : null });
  const trips = wc?.trips_by_mode_per_day ?? {};
  const sched = sum(SCHED.map((k) => trips[k]));
  return { series: Object.entries(W2.series).map(([y, s]) => [Number(y), s.pct, s.where === "chart" ? "read from the agency's printed chart" : "the agency's yearly report", s.source]),
    path: Object.entries(W2.path ?? {}).map(([y, v]) => [Number(y), v]), target: W2.target, latest: [W2.latest_year, W2.latest_pct, W2.path_pct_at_latest_year], own,
    counts: wc ? { year: W2.latest_year, modes: Object.entries(trips).sort((a, b) => b[1] - a[1]).map(([k, v]) => [SAY[k] ?? k, v, SCHED.includes(k) ? "s" : HAIL.includes(k) ? "h" : "o"]),
      publicTrips: wc.public_trips_per_day, all: wc.all_trips_per_day, sched, schedPct: r2(sh(sched, wc.all_trips_per_day)), allPct: r2(sh(wc.public_trips_per_day, wc.all_trips_per_day)),
      source: wc.source, area: wc.area } : null };
}

function clock(JM, FX) {
  const TT = JM.tomtom ?? {};
  if (!TT.week?.center) return null;
  const DAYS = ["MONDAY", "TUESDAY", "WEDNESDAY", "THURSDAY", "FRIDAY", "SATURDAY", "SUNDAY"];
  const area = (k, say) => {
    const c = Array(168).fill(null), v = Array(168).fill(null);
    for (const [d, h, cc, vv] of TT.week[k] ?? []) { const i = DAYS.indexOf(d) * 24 + h; c[i] = cc; v[i] = vv; }
    const cur = TT.current?.[k] ?? {};
    const road = (r) => (cur[r] ? { base: cur[r].base?.c, kmh: cur[r].base?.v, free: cur[r].base?.fv, am: cur[r].am?.c, amH: Number(cur[r].am?.time), pm: cur[r].pm?.c, pmH: Number(cur[r].pm?.time) } : null);
    return { say, c, v, roads: [["All roads", road("all")], ["Highways", road("highways")], ["Other roads", road("nonHighways")]].filter(([, r]) => r) };
  };
  return { areas: { center: area("center", "the city centre (TomTom's zone)"), metro: area("metro", "the metro area") }, steps: [15, 30, 50, 75, 100], credit: TT.credit, edition: TT.edition, url: TT.url,
    year: FX.tomtom_2025_edition_release?.values?.data_year ?? null };
}

function jam(JC, TC, CM) {
  const t9 = JC.t9 ?? {}, me = JC.me ?? {};
  if (!t9.delay_hours_a_year) return null;
  const say = Object.fromEntries((CM.cities ?? []).map((c) => [c.bps, c.say]));
  const T5 = TC.t5 ?? {};
  return { hours: t9.delay_hours_a_year, days: JC.year?.working_days ?? null, trips: JC.year?.trips_a_day ?? null,
    wage: Object.entries(me.value_of_an_hour?.minimum_wage_rp_by_home ?? {}).map(([bps, v]) => [bps, say[bps] ?? bps, v]),
    mean: { total: t9.value, time: t9.time_only, fuel: t9.value != null && t9.time_only != null ? t9.value - t9.time_only : null }, byMode: t9.by_mode ?? {},
    // the fuel burned in a queued hour and the hours in a working month, where the export carries them
    inputs: JC.inputs ?? null, wageYear: JC.wage_year ?? null,
    t5: T5.status === "fail" ? { model: T5.value?.["<30"], bps: T5.bps_2023_table20_pct?.["<30"] } : null };
}

function cost(TC) {
  const mc = TC.mc ?? {}, s = mc.sensitivity_W5_pct ?? {}, car = mc.car_variants_daily_rp_weighted_median ?? {}, T6 = TC.t6 ?? {};
  if (TC.w5?.share_pct == null) return null;
  const med = mc.daily_cost_rp_weighted_median ?? {}, park = TC.rules?.parking_main_rp_per_day ?? {};
  const pv = T6.parking_variants_not_judged ?? {};
  const pvOf = (k) => Object.entries(pv).find(([key]) => key.startsWith(k)) ?? null;
  const carOf = (k) => { const e = Object.entries(car).find(([key]) => key.startsWith(k)); return e ? e[1] : null; };
  // what a day's parking costs in each case, for both vehicles, and how far a motorbike goes on a litre in the main case
  const pk = TC.rules?.parking_variants_rp_per_day ?? null, kmMain = TC.rules?.km_per_l?.motorbike?.main ?? null;
  // without the exported prices only the main case's are known; another case then prints no price, never the car's alone
  const P = (c) => ({ mb: pk?.motorbike?.[c] ?? (c === "main" ? park.motorbike ?? null : null), carPark: pk?.car?.[c] ?? (c === "main" ? park.car ?? null : null) });
  const V = [
    { k: "main", group: "Parking at work", say: "Paid, the main case", ...P("main"), share: TC.w5.share_pct, car: med.car ?? null, bands: T6.value ?? null },
    s.parking_low != null && { k: "parking_low", group: "Parking at work", say: "Cheaper parking", ...P("low"), share: s.parking_low, car: carOf("parking_low"), bands: pvOf("parking_low")?.[1] ?? null },
    s.parking_high != null && { k: "parking_high", group: "Parking at work", say: "Dearer parking", ...P("high"), share: s.parking_high, car: carOf("parking_high"), bands: null },
    s.parking_free != null && { k: "parking_free", group: "Parking at work", say: "Free parking", ...P("free"), share: s.parking_free, car: carOf("parking_free"), bands: pvOf("parking_free")?.[1] ?? null },
    ...Object.entries(s).filter(([k]) => k.startsWith("km_per_l_")).map(([k, v]) => ({ k, group: "The motorbike's fuel use", say: `${k.slice(9)} km a litre`, kml: Number(k.slice(9)), share: v, car: null, bands: null })),
  ].filter(Boolean);
  return { variants: V, kmMain, bands: COST_BANDS, words: [costWord(COST_BANDS[0]), costWord(COST_BANDS[1]), costWord(0)], median: { pt: med.public_transport ?? null, mb: med.motorbike ?? null, car: med.car ?? null },
    noroute: TC.w4?.ratio_distribution?.shares_pct?.["no public-transport route"] ?? null, walkKm: TC.rules?.max_walk_km ?? null,
    t6: T6.status === "fail" ? { model: T6.value, bps: T6.bps_2023_table35_pct } : null };
}

// why a Lebaran year stands outside the total, in the article's words (the check's own note: 2020's baseline falls
// inside the pandemic restrictions); a year with no ratio had no valid day (the record's "skipped")
const APART = { 2020: "during the pandemic restrictions" };

function air(AR) {
  const a10 = AR.t10 ?? {}, a11 = AR.t11 ?? {}, a12 = AR.t12 ?? {};
  if (a11.value == null) return null;
  const iv = (o, n) => (o && o.ratio != null ? { v: o.ratio, lo: o.ci?.[0] ?? null, hi: o.ci?.[1] ?? null, n: n ?? o.n_sundays ?? o.valid_event_days ?? o.n_event_days ?? null } : null);
  const years = [...new Set([...Object.keys(a10.per_year ?? {}), ...Object.keys(a10.apart ?? {}), ...Object.keys(a10.control_per_year ?? {})])].sort();
  return { window: AR.window ?? {},
    sunday: { years: Object.entries(a11.by_year_descriptive ?? {}).map(([y, o]) => [Number(y), iv(o)]), all: { v: a11.value, lo: a11.ci?.[0], hi: a11.ci?.[1], n: a11.n_sundays },
      control: iv(a11.control), same: a12.sunday ? { n: a12.sunday.event_days_with_pm25, no2: iv(a12.sunday.no2), pm25: iv(a12.sunday.pm25) } : null },
    lebaran: { failed: a10.status === "fail", years: years.map((y) => { const j = iv(a10.per_year?.[y] ?? a10.apart?.[y]); return [Number(y), j, iv(a10.control_per_year?.[y]), a10.per_year?.[y] ? null : !j ? "no usable day over Jakarta" : APART[y] ?? "not in the total"]; }),
      controlFailed: a10.criteria?.["control_at_least_0.90"] === false,
      pooled: iv(a10.pooled), control: iv(a10.control_pooled), pooledYears: a10.pooled?.years ?? [] } };
}

// R: the records as pages/index.astro reads them. FX: the outside facts by id.
export function exploreData({ WJ = {}, CM = {}, FL = {}, RD = {}, AC = {}, TC = {}, JM = {}, JC = {}, AR = {}, FX = {} }) {
  return { city: city(CM, FL, AC), riders: riders(RD), share: share(WJ["W-2"], FX), clock: clock(JM, FX), jam: jam(JC, TC, CM), cost: cost(TC), air: air(AR) };
}
