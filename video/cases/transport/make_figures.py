#!/usr/bin/env python3
"""figures.json for the transport video ("Is public transport winning in Greater Jakarta?", 30 November 2026): every figure
the narration says or the pictures show, read from the transport study's records, each with its source. Nothing is typed.

The records (written by the study's export, cases/transport/pipeline/revamp_export.py):
  cases/transport/web/src/data/revamp/meta.json       the question and the data window
  cases/transport/web/src/data/revamp/flows.json      BPS 2023 commuter flows between the thirteen survey units
  cases/transport/web/src/data/revamp/commute.json    BPS 2023 commuter survey tables (19, 27, 33 ...) and the 2019 modes
  cases/transport/web/src/data/revamp/w.json          the five parts of "winning" (W-1 to W-5) and their wordings
  cases/transport/web/src/data/revamp/access.json     stops within a walk (W-3), the TransJakarta stop counts, T-3
  cases/transport/web/src/data/revamp/timecost.json   the time and cost models (W-4, W-5, T-5, T-6)
  cases/transport/web/src/data/revamp/jams.json       TomTom's 2025 city-centre figures
  cases/transport/web/src/data/revamp/jamcost.json    the jams' hours and cost (T-9)
  cases/transport/web/src/data/revamp/air.json        Sunday and Lebaran NO2, fine dust (T-10 to T-12)
  cases/transport/web/src/data/revamp/context.json    verified outside facts, each quoted from a saved copy
  cases/transport/web/src/data/commute map: data/records/commute_map.json (the map's frame and each unit's lon/lat)

Figures that are shown arithmetic say their formula in "key" (the direction's section 2 shows the same sums).

    python3 video/cases/transport/make_figures.py
"""
import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
CASE = "cases/transport"
RV = f"{CASE}/web/src/data/revamp"
MT, FL, CM, WW, AC, TC, JM, JC, AIR, CX = (f"{RV}/{n}.json" for n in
                                         ("meta", "flows", "commute", "w", "access", "timecost", "jams", "jamcost", "air", "context"))
MAP = f"{CASE}/data/records/commute_map.json"

BPS23 = "BPS, Statistik Komuter Jabodetabek 2023 (survey of October 2023, released 28 March 2024)"
BPS19 = "BPS, Statistik Komuter Jabodetabek 2019 (released 4 December 2019)"
STUDY = "the transport study's own analysis (cases/transport/spec/plan-2026-10.md), from the records named"
MODEL = "the study's time and cost model (6,700 commuter trips drawn from BPS's 2023 flows)"
DISHUB = "Dinas Perhubungan DKI Jakarta, LKIP 2025 (Jakarta's transport agency)"
TOMTOM = "TomTom Traffic Index 2025 (TomTom International BV), city-centre zone"
AIRS = "Copernicus Sentinel-5P TROPOMI NO2 with ERA5 weather; US Embassy PM2.5 via OpenAQ; the study's weather-adjusted ratios"

_cache = {}


def load(src):
    if src not in _cache:
        _cache[src] = json.loads((ROOT / src).read_text())
    return _cache[src]


def resolve(doc, key):
    """A record value by its path: dots between names, [n] for a list item, [field=value] for the item whose field is value."""
    cur = doc
    for part in re.findall(r"[^.\[\]]+|\[[^\]]+\]", key):
        if part.startswith("[") and "=" in part:
            field, _, value = part[1:-1].partition("=")
            cur = next(x for x in cur if str(x.get(field)) == value.strip("'\""))
        elif part.startswith("["):
            cur = cur[int(part[1:-1])]
        elif isinstance(cur, list) and part.isdigit():
            cur = cur[int(part)]
        else:
            cur = cur[part]
    return cur


def fact(fid):
    return next(x for x in load(CX)["facts"] if x["id"] == fid)


FIGS = []


def add(fid, value, label, source, record=None, key=None, **extra):
    assert fid not in {f["id"] for f in FIGS}, f"{fid} twice"
    if isinstance(value, float):
        value = round(value, 6)
    row = {"id": fid, "value": value, "label": label, "source": source}
    if record:
        row["record"] = record
    if key:
        row["key"] = key
    row.update(extra)
    FIGS.append(row)
    return value


def rec(fid, src, key, label, source, **extra):
    return add(fid, resolve(load(src), key), label, f"{source} ({src.split('/')[-1]}: {key})", src, key, **extra)


def ratio(fid, a, b, label, source, key, scale=100.0, digits=4):
    """Shown arithmetic: a / b (times scale)."""
    return add(fid, round(a / b * scale, digits), label, source, key=key)


# ── the question, the window ──
rec("title", MT, "question", "The study's question", "the study's page")
rec("data_from", MT, "window.from", "First month of the study's data window", "the study's page")
rec("data_to", MT, "window.to", "Last month of the study's data window", "the study's page")

# ── hook and the morning: BPS's 2023 commuter survey ──
C = rec("commuters", FL, "totals.commuters", "Commuters in Greater Jakarta (cross a city or regency line every day)", BPS23 + ", Table 1")
rec("survey", CM, "survey", "When BPS ran its commuter survey", BPS23)
add("survey_year", int(str(resolve(load(CM), "survey"))[-4:]), "The survey's year", BPS23, CM, "survey (its year)")
T19 = resolve(load(CM), "tables.19.rows.Jabodetabek")
add("leave_b6", T19["00:00-05:59"], "Commuters who leave home before 6 am", BPS23 + ", Table 19", CM, "tables.19.rows.Jabodetabek.00:00-05:59")
add("leave_6_7", T19["06:00-06:59"], "Commuters who leave home 6 to 7 am", BPS23 + ", Table 19", CM, "tables.19.rows.Jabodetabek.06:00-06:59")
ratio("before7_pct", T19["00:00-05:59"] + T19["06:00-06:59"], T19["total"], "Share of commuters who have left home by seven",
      BPS23 + ", Table 19", "(00:00-05:59 + 06:00-06:59) / total, Jabodetabek")
T27 = resolve(load(CM), "tables.27.rows.Jabodetabek")
for k in ("private", "public", "active", "other", "total"):
    add(f"mode_{k}", T27[k], f"Commuters by main mode going: {k}", BPS23 + ", Table 27", CM, f"tables.27.rows.Jabodetabek.{k}")
ratio("private_pct", T27["private"], T27["total"], "Share who ride their own motorbike or drive their own car", BPS23 + ", Table 27", "private / total")
ratio("public_pct", T27["public"], T27["total"], "Share by public transport (BPS counts taxis and ojek in it)", BPS23 + ", Table 27", "public / total")
ratio("active_pct", T27["active"], T27["total"], "Share walking or cycling", BPS23 + ", Table 27", "active / total")
Y19 = resolve(load(CM), "y2019_modes.total")
ratio("moto_2019_pct", Y19["motorbike"], Y19["total"], "Share of commuters by motorbike, 2019", BPS19 + ", Table 27", "y2019_modes.total.motorbike / total")
ratio("car_2019_pct", Y19["car"], Y19["total"], "Share of commuters by car, 2019", BPS19 + ", Table 27", "y2019_modes.total.car / total")
add("moto_2019_largest", max((v, k) for k, v in Y19.items() if k not in ("total", "section", "label"))[1],
    "The mode most commuters rode in 2019", BPS19, CM, "y2019_modes.total (the largest column)")
rec("into_jakarta", FL, "totals.into_jakarta_from_bodetabek", "Commuters into Jakarta from the cities and regencies around it", BPS23 + ", Table 2")
L = resolve(load(FL), "largest")
U = resolve(load(FL), "units")
add("largest_from", U[L[0]]["say"], "The largest single flow: from", BPS23 + ", Table 2", FL, f"units[{L[0]}].say (largest[0])")
add("largest_to", U[L[1]]["say"], "The largest single flow: to", BPS23 + ", Table 2", FL, f"units[{L[1]}].say (largest[1])")
add("largest_n", L[2], "The largest single flow: commuters", BPS23 + ", Table 2", FL, "largest[2]")
add("n_units", len(U), "Cities and regencies in BPS's commuter survey", BPS23, FL, "units (count)")
rec("dot", FL, "dot", "Commuters a dot of light stands for (the page's map)", "the study's page")
T33 = resolve(load(CM), "tables.33.rows.Jabodetabek")
ratio("far_pct", T33["far_to_reach"], T33["total"], "Share of commuters who use no public transport and would not switch, giving 'too far to reach' as the main reason",
      BPS23 + ", Table 33", "far_to_reach / total")
add("far_rank", 1 + sorted((v for k, v in T33.items() if k != "total"), reverse=True).index(T33["far_to_reach"]),
    "Rank of 'too far to reach' among the eight reasons", BPS23 + ", Table 33", CM, "tables.33.rows.Jabodetabek (rank)")

# ── W: the five tests ──
W = load(WW)
add("n_tests", len([k for k in W if re.fullmatch(r"W-\d", k)]), "Tests of winning set before measuring", STUDY, WW, "W-1 .. W-5 (count)")
for i in range(1, 6):
    rec(f"w{i}_wording", WW, f"W-{i}.wording" if i != 3 else "headline_parts.reach_jakarta", f"W-{i}'s wording", STUDY)
rec("w3b_wording", WW, "headline_parts.reach_bodetabek", "W-3's wording, Bodetabek", STUDY)

# ── riders (W-1) ──
CN = resolve(W, "W-1.counts")
add("n_systems", len(CN), "Train and bus systems counted", STUDY, WW, "W-1.counts (count)")
rec("b2019", WW, "W-1.total_2019", "Boardings on the six systems, 2019", "BPS and the operators, as the study collected them")
rec("b2025", WW, "W-1.total_2025", "Boardings on the six systems, 2025", "BPS and the operators, as the study collected them")
R1 = rec("w1_ratio", WW, "W-1.ratio", "Boardings 2025 / 2019", STUDY)
add("w1_more_pct", round((R1 - 1) * 100, 2), "More boardings in 2025 than in 2019, percent", STUDY, WW, "(W-1.ratio - 1) x 100")
for s in CN:
    for y in ("2019", "2025"):
        add(f"b_{s}_{y}", CN[s][y]["riders"], f"Boardings, {s}, {y}", CN[s][y]["source"], WW, f"W-1.counts.{s}.{y}.riders")
rise = resolve(W, "W-1.total_2025") - resolve(W, "W-1.total_2019")
ratio("tj_share_of_rise", CN["transjakarta"]["2025"]["riders"] - CN["transjakarta"]["2019"]["riders"], rise,
      "TransJakarta's part of the rise in boardings", STUDY, "(transjakarta 2025 - 2019) / (total 2025 - total 2019)")
for s, r in resolve(W, "W-1.by_system_ratio").items():
    if r is not None:
        add(f"ratio_{s}", r, f"Boardings 2025 / 2019, {s}", STUDY, WW, f"W-1.by_system_ratio.{s}")
add("krl_more_pct", round((resolve(W, "W-1.by_system_ratio.krl") - 1) * 100, 2), "KRL: more boardings in 2025 than in 2019, percent",
    STUDY, WW, "(W-1.by_system_ratio.krl - 1) x 100")
add("tj_more_n", CN["transjakarta"]["2025"]["riders"] - CN["transjakarta"]["2019"]["riders"], "TransJakarta: more boardings in 2025 than 2019",
    "BPS (TransJakarta's counts)", WW, "W-1.counts.transjakarta.2025 - 2019")
add("tj_more_pct", round((resolve(W, "W-1.by_system_ratio.transjakarta") - 1) * 100, 2), "TransJakarta: more boardings, percent",
    STUDY, WW, "(W-1.by_system_ratio.transjakarta - 1) x 100")
MONTHS = ("January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December")
add("mrt_opened", f"{MONTHS[int(CN['mrt']['2019']['months_running'][0]) - 1]} 2019", "When the MRT opened (its first month running in 2019)",
    CN["mrt"]["2019"]["source"], WW, "W-1.counts.mrt.2019.months_running[0]")
add("lrtj_opened", f"{MONTHS[int(CN['lrt_jakarta']['2019']['months_running'][0]) - 1]} 2019", "When LRT Jakarta opened (its first month running in 2019)",
    CN["lrt_jakarta"]["2019"]["source"], WW, "W-1.counts.lrt_jakarta.2019.months_running[0]")
F = fact("lrt_jabodebek_opened_2023")
add("lrtb_opened", f"{MONTHS[int(F['as_of'][5:7]) - 1]} {F['as_of'][:4]}", "When LRT Jabodebek opened", F["source"], CX, "lrt_jabodebek_opened_2023.as_of")

# ── the share of trips (W-2) ──
rec("target_pct", WW, "W-2.target.pct", "The master plan's target share of trips by public transport", "Perpres 55/2018 (RITJ), via BPTJ/Kemenhub")
rec("target_year", WW, "W-2.target.year", "The target's year (end of)", "Perpres 55/2018 (RITJ), via BPTJ/Kemenhub")
rec("share_latest", WW, "W-2.latest_pct", "Jakarta's public-transport share of trips, 2025", DISHUB)
rec("share_latest_year", WW, "W-2.latest_year", "The latest year of Jakarta's share", DISHUB)
rec("share_2019", WW, "W-2.start_pct", "Jakarta's public-transport share of trips, 2019", "Dinas Perhubungan DKI Jakarta (Busworld 2026 slide)")
rec("share_path", WW, "W-2.path_pct_at_latest_year", "Where equal yearly steps from 2019 to 60% would stand in 2025", STUDY)
for y, v in resolve(W, "W-2.series").items():
    add(f"share_y{y}", v["pct"], f"Jakarta's public-transport share of trips, {y}", v["source"], WW, f"W-2.series.{y}.pct")
F = fact("dki_share_target_2025_lkip")
add("agency_target_2025", F["values"]["target_2025_pct"], "Jakarta's transport agency's own target for 2025", F["source"], CX, "dki_share_target_2025_lkip.values.target_2025_pct")
add("agency_real_2025", F["values"]["realised_2025_pct"], "The agency's result for 2025", F["source"], CX, "dki_share_target_2025_lkip.values.realised_2025_pct")
add("n_kinds", len(resolve(W, "W-2.what_it_counts.trips_by_mode_per_day")), "Kinds of transport the share counts", DISHUB, WW,
    "W-2.what_it_counts.trips_by_mode_per_day (count)")
rec("sched_share", WW, "W-2.what_it_counts.scheduled_systems_share_of_all_trips", "Trains and TransJakarta's share of all trips inside Jakarta", DISHUB)

# ── a stop within a walk (W-3) ──
rec("reach_jkt", AC, "w3.Jakarta.within_500m_walk_of_frequent_stop_pct", "Jakarta residents within a 500 m walk of a frequent stop", STUDY + "; WorldPop 2025, TransJakarta GTFS, the rail timetables")
rec("reach_bdt", AC, "w3.Bodetabek.within_500m_walk_of_frequent_stop_pct", "Bodetabek residents within a 500 m walk of a frequent stop", STUDY + "; WorldPop 2025, TransJakarta GTFS, the rail timetables")
WKEY = next(k for k in resolve(load(AC), "w3.Jakarta") if re.fullmatch(r"within_\d+m_walk_of_frequent_stop_pct", k))
assert resolve(load(AC), f"w3.Jakarta.{WKEY}") == resolve(load(AC), "w3.Jakarta.within_500m_walk_of_frequent_stop_pct")
add("walk_m", int(re.search(r"within_(\d+)m_walk", WKEY).group(1)), "The test's walk, metres", STUDY, AC,
    "w3.Jakarta.within_<N>m_walk_of_frequent_stop_pct (the key's own number)")
add("headway_min", int(re.search(r"headway <= (\d+) min", resolve(load(AC), "frequent")).group(1)), "A frequent stop: a line every N minutes or less", STUDY, AC, "frequent")
rec("tj_stops", AC, "transjakarta_stops.stops_served", "TransJakarta stops served", "TransJakarta GTFS (July 2026)")
rec("mikro_stops", AC, "transjakarta_stops.mikrotrans_only_stops", "TransJakarta stops served only by Mikrotrans", "TransJakarta GTFS (July 2026)")
F = fact("transjakarta_coverage_92_4")
add("tj_cover_agency", F["values"]["share_within_500m_pct"], "Jakarta residents within 500 m of a TransJakarta stop (Jakarta's transport agency)", F["source"], CX,
    "transjakarta_coverage_92_4.values.share_within_500m_pct")
rec("tj_cover_study", AC, "t3.value", "Jakarta residents within 500 m of any TransJakarta stop (the study's count)", STUDY, verdict=resolve(load(AC), "t3.status"))
add("T-3", resolve(load(AC), "t3.status"), "The check of the agency's 92.4%", STUDY, AC, "t3.status", verdict=resolve(load(AC), "t3.status"))

# ── as fast as a motorbike? (W-4) and cheaper? (W-5) ──
rec("w4_pct", TC, "w4.share_pct", "Trips where the bus or train takes at most 1.5 times the motorbike's time", MODEL)
rec("w4_noroute", TC, "w4.ratio_distribution.shares_pct.no public-transport route", "Trips with no bus or train within reach (a 1.5 km walk, or a 3 km ojek ride), in the model", MODEL)
rec("max_walk_km", TC, "rules.max_walk_km", "The model's longest walk to or from a stop, km", MODEL)
rec("ojek_max_km", TC, "rules.ojek_max_km", "The model's longest ojek ride to or from a stop, km by road", MODEL)
rec("n_bus_services", TC, "rules.bodetabek_bus_services", "Local bus services outside Jakarta in the model, the ones OpenStreetMap maps", MODEL)
rec("bus_names", TC, "rules.bus_service_names", "The four local bus services' names", MODEL)
rec("w4_fastest", TC, "ways.fastest.w4", "Trips within 1.5 times the motorbike's time if an ojek is ridden whenever it is faster", MODEL)
rec("w4_fastest_wording", TC, "ways.fastest.w4_wording", "The plan's wording for that share", MODEL)
rec("w5_twice", TC, "ways.twice.w5", "Trips where the bus or train costs no more, with an hour valued at twice the minimum wage", MODEL)
rec("w5_twice_wording", TC, "ways.twice.w5_wording", "The plan's wording for that share", MODEL)
PLAN = f"{CASE}/spec/plan-2026-10.md"
K = float(re.search(r"W-4\. Time\.\*\*\n- \*\*Measure:\*\*.*?takes at most ([\d.]+)\s+times as long as a motorbike", (ROOT / PLAN).read_text(), re.S).group(1))
SH = resolve(load(TC), "w4.ratio_distribution.shares_pct")
assert abs(sum(v for b, v in SH.items() if b[0].isdigit() and float(b.split("-")[1]) <= K) - resolve(load(TC), "w4.share_pct")) < 0.02, \
    "W-4's share is no longer the bins up to the plan's multiple"
add("w4_k", K, "The test's multiple of the motorbike's time (the plan's W-4)", STUDY, PLAN, "W-4 Measure: 'takes at most <k> times as long as a motorbike'")
rec("w4_p50", TC, "mb.ratio_pt_over_motorbike_quantiles_routable.p50", "Bus or train time over motorbike time, the typical routable trip", MODEL)
for b, v in resolve(load(TC), "w4.ratio_distribution.shares_pct").items():
    add("race_" + re.sub(r"[^a-z0-9]+", "_", b.lower()).strip("_"), v, f"Trips by the bus or train's multiple of the motorbike's time: {b}", MODEL, TC,
        f"w4.ratio_distribution.shares_pct.{b}")
add("T-5", resolve(load(TC), "t5.status"), "The time model's test against BPS's time bands", STUDY, TC, "t5.status", verdict=resolve(load(TC), "t5.status"))
rec("t5_model_lt30", TC, "t5.value.<30", "Model: share of commutes under 30 minutes", MODEL)
rec("t5_bps_lt30", TC, "t5.bps_2023_table20_pct.<30", "BPS: share of commutes under 30 minutes", BPS23 + ", Table 20")
rec("w5_pct", TC, "w5.share_pct", "Trips where the bus or train costs no more than the motorbike", MODEL)
rec("routable_pct", TC, "mb.public_transport_route_found_pct_weighted", "Trips where the model finds a bus or train", MODEL)
ratio("w5_routable_pct", resolve(load(TC), "w5.share_pct"), resolve(load(TC), "mb.public_transport_route_found_pct_weighted"),
      "Where the model finds a bus or train: share where it costs no more", MODEL, "w5.share_pct / mb.public_transport_route_found_pct_weighted")
rec("w5_free_parking", TC, "mc.sensitivity_W5_pct.parking_free", "Trips where the bus or train costs no more, with free parking", MODEL)
rec("parking_rp", TC, "rules.parking_main_rp_per_day.motorbike", "Motorbike parking at work in the model, Rp a day", MODEL)
add("T-6", resolve(load(TC), "t6.status"), "The cost model's test against BPS's cost bands", STUDY, TC, "t6.status", verdict=resolve(load(TC), "t6.status"))
rec("t6_model_lt10k", TC, "t6.value.share_lt_10000_pct", "Model: share of commutes under Rp 10,000 a day", MODEL)
rec("t6_bps_lt10k", TC, "t6.bps_2023_table35_pct.share_lt_10000_pct", "BPS: share of commutes under Rp 10,000 a day", BPS23 + ", Table 35")

# ── the jams ──
rec("tt_center", JM, "tomtom.current.center.all.base.c", "Extra travel time over empty roads, city centre, 2025 average (%)", TOMTOM)
rec("tt_pm_hour", JM, "tomtom.current.center.all.pm.time", "The evening peak hour", TOMTOM)
rec("tt_pm", JM, "tomtom.current.center.all.pm.c", "Extra travel time at the evening peak, city centre (%)", TOMTOM)
rec("tt_pm_kmh", JM, "tomtom.current.center.all.pm.v", "Average speed at the evening peak, city centre (km/h)", TOMTOM)
rec("tt_edition", JM, "tomtom.edition", "TomTom's edition", TOMTOM)
H = rec("jam_hours", JC, "t9.delay_hours_a_year.motorbike", "Hours a year lost in jams, commuter by motorbike", MODEL)
rec("jam_hours_car", JC, "t9.delay_hours_a_year.car", "Hours a year lost in jams, commuter by car", MODEL)
WD = rec("working_days", JC, "year.working_days", "Working days a year in the model", MODEL)
add("jam_min_day", round(H * 60 / WD, 2), "Minutes lost in jams every working day", MODEL, JC, "t9.delay_hours_a_year.motorbike x 60 / year.working_days")
rec("jam_rp", JC, "t9.value", "What the jams cost a commuter who rides or drives, Rp a year (time at the minimum wage, plus fuel)", MODEL)
rec("jam_rp_time", JC, "t9.time_only", "Of which time valued at the minimum wage, Rp a year", MODEL)
add("jam_rp_fuel", resolve(load(JC), "t9.value") - resolve(load(JC), "t9.time_only"), "Of which fuel burned in queues, Rp a year", MODEL, JC, "t9.value - t9.time_only")
add("T-9", resolve(load(JC), "t9.status"), "The jam cost's check", STUDY, JC, "t9.status", verdict=resolve(load(JC), "t9.status"))

# ── the air ──
A = load(AIR)
rec("no2_sun", AIR, "t11.value", "NO2 over Jakarta on Sundays / a midweek day with the same weather", AIRS, verdict=A["t11"]["status"])
add("no2_sun_pct", round((1 - A["t11"]["value"]) * 100, 2), "NO2 lower on Sundays over Jakarta, percent", AIRS, AIR, "(1 - t11.value) x 100")
rec("no2_sundays", AIR, "t11.n_sundays", "Sundays in the comparison", AIRS)
yrs = sorted(int(y) for y in A["t11"]["by_year_descriptive"])
add("no2_y0", yrs[0], "First year of the Sunday comparison", AIRS, AIR, "t11.by_year_descriptive (first key)")
add("no2_y1", yrs[-1], "Last year of the Sunday comparison", AIRS, AIR, "t11.by_year_descriptive (last key)")
add("no2_ctl_pct", round((1 - A["t11"]["control"]["ratio"]) * 100, 2), "NO2 lower on Sundays over the plants west of Jakarta, percent", AIRS, AIR, "(1 - t11.control.ratio) x 100")
add("T-11", A["t11"]["status"], "Sunday NO2 test", STUDY, AIR, "t11.status", verdict=A["t11"]["status"])
add("T-10", A["t10"]["status"], "The Lebaran test", STUDY, AIR, "t10.status", verdict=A["t10"]["status"])
add("t10_ctl_ok", A["t10"]["criteria"]["control_at_least_0.90"], "The Lebaran test's control box held (at least 0.90)", STUDY, AIR, "t10.criteria.control_at_least_0.90")
rec("pm_sun", AIR, "t12.sunday.pm25.ratio", "PM2.5 on Sundays / midweek with the same weather", AIRS)
rec("pm_lo", AIR, "t12.sunday.pm25.ci[0]", "PM2.5 Sunday ratio, lower bound", AIRS)
rec("pm_hi", AIR, "t12.sunday.pm25.ci[1]", "PM2.5 Sunday ratio, upper bound", AIRS)
F = fact("air_itb_2026_bodetabek_38_51")
add("itb_pct", F["values"]["bodetabek_share_pct"], "Share of Jakarta's fine dust from the cities around it (ITB, 2026)", F["source"], CX, "air_itb_2026_bodetabek_38_51.values.bodetabek_share_pct")

# ── stage B2 (30 November 2026): the labels and counts chapters 4 to 10 show ──
F = fact("ritj_target_60_by_2029")
add("plan_year", int(re.search(r"set in (\d{4})", F["as_of"]).group(1)), "The year the master plan set the 60% target", F["source"], CX,
    "ritj_target_60_by_2029.as_of ('target set in <year>')")
MODES = resolve(W, "W-2.what_it_counts.trips_by_mode_per_day")
ALLT = rec("all_trips", WW, "W-2.what_it_counts.all_trips_per_day", "All trips a day inside Jakarta, 2025", DISHUB)
for k, v in MODES.items():
    add("mode_" + k, v, f"Trips a day inside Jakarta, 2025: {k}", DISHUB, WW, f"W-2.what_it_counts.trips_by_mode_per_day.{k}")
# Jakarta's hundred trips: round(23.63) = 24 lit, split by the agency's twelve kinds into three groups by the largest remainder
GROUPS = {"sched": ("transjakarta", "krl", "mrt", "lrt_jakarta", "lrt_jabodebek", "railink"), "app": ("ojek_online", "taxi_bajaj", "ask"),
          "other": ("bus_angkot", "kapal", "bus_sekolah")}
assert sorted(sum(GROUPS.values(), ())) == sorted(MODES)
N24 = round(resolve(W, "W-2.latest_pct"))
sh = {g: sum(MODES[k] for k in ks) / ALLT * 100 for g, ks in GROUPS.items()}
cnt = {g: int(v) for g, v in sh.items()}
for g in sorted(sh, key=lambda g: -(sh[g] - int(sh[g])))[: N24 - sum(cnt.values())]:
    cnt[g] += 1
assert sum(cnt.values()) == N24
for g in GROUPS:
    add(f"hund_{g}", cnt[g], f"Of Jakarta's hundred trips, lit as {g} ({', '.join(GROUPS[g])})", DISHUB, WW,
        f"round(latest_pct) = {N24} split by trips_by_mode_per_day, largest remainder; {g} = {sh[g]:.3f}%")
# the two failed checks' bands (the model against BPS)
for b, v in resolve(load(TC), "t5.value").items():
    s = re.sub(r"[^0-9a-z]+", "_", b.replace("<", "lt").replace("+", "plus")).strip("_")
    add(f"t5m_{s}", v, f"Model: share of commutes in the band {b} minutes", MODEL, TC, f"t5.value.{b}")
    add(f"t5b_{s}", resolve(load(TC), f"t5.bps_2023_table20_pct.{b}"), f"BPS: share of commutes in the band {b} minutes", BPS23 + ", Table 20", TC, f"t5.bps_2023_table20_pct.{b}")
for b, v in resolve(load(TC), "t6.bands_model_pct").items():
    s = re.sub(r"[^0-9a-z]+", "_", b.replace("<", "lt").replace("+", "plus")).strip("_")
    add(f"t6m_{s}", v, f"Model: share of commutes costing Rp {b} a day", MODEL, TC, f"t6.bands_model_pct.{b}")
    add(f"t6b_{s}", resolve(load(TC), f"t6.bands_bps_pct.{b}"), f"BPS: share of commutes costing Rp {b} a day", BPS23 + ", Table 35", TC, f"t6.bands_bps_pct.{b}")
add("t5_bands", list(resolve(load(TC), "t5.value")), "The time test's five bands (minutes)", MODEL, TC, "t5.value (keys)")
add("t6_bands", list(resolve(load(TC), "t6.bands_model_pct")), "The cost test's five bands (rupiah a day)", MODEL, TC, "t6.bands_model_pct (keys)")
add("t6_lt_rp", int(re.search(r"share_lt_(\d+)_pct", next(k for k in resolve(load(TC), "t6.value") if k.startswith("share_lt_"))).group(1)),
    "The cost test's cheap end: under this many rupiah a day", MODEL, TC, "t6.value.share_lt_<N>_pct (the key's own number)")
F = fact("jutpi_ojol_station_access_2018")
add("ojek_station_lo", min(F["values"]["east_line_pct"], F["values"]["west_line_pct"]), "Riders reaching edge-of-region stations by online ojek, 2018 (lower of the East and West lines)",
    F["source"], CX, "jutpi_ojol_station_access_2018.values (east, west: lower)")
add("ojek_station_hi", max(F["values"]["east_line_pct"], F["values"]["west_line_pct"]), "Riders reaching edge-of-region stations by online ojek, 2018 (higher of the East and West lines)",
    F["source"], CX, "jutpi_ojol_station_access_2018.values (east, west: higher)")
add("ojek_station_year", int(F["as_of"]), "The year of JICA's station survey", F["source"], CX, "jutpi_ojol_station_access_2018.as_of")
ratio("jam_time_pct", resolve(load(JC), "t9.time_only"), resolve(load(JC), "t9.value"), "Share of the jams' cost that is time, not money paid out", MODEL,
      "t9.time_only / t9.value")
rec("no2_ctl", AIR, "t11.control.ratio", "NO2 over the plants west of Jakarta on Sundays / midweek with the same weather", AIRS)
rec("t10_jkt", AIR, "t10.pooled.ratio", "NO2 over Jakarta at Lebaran / the weather-predicted level", AIRS)
rec("t10_ctl", AIR, "t10.control_pooled.ratio", "NO2 over the plants at Lebaran / the weather-predicted level", AIRS)
add("t10_ctl_mark", float(re.search(r"control_at_least_([0-9.]+)", next(k for k in A["t10"]["criteria"] if k.startswith("control_at_least"))).group(1)),
    "The Lebaran test's mark for the plants (at least this, or the test fails)", STUDY, AIR, "t10.criteria.control_at_least_<mark>")
rec("pm_sundays", AIR, "t12.sunday.event_days_with_pm25", "Sundays with fine-dust readings in the comparison", AIRS)
GL = (ROOT / f"{CASE}/web/src/data/glossary_main.js").read_text()
add("s5p_time", re.search(r"once a day, around ([0-9:]+ in the afternoon)", GL).group(1), "When Sentinel-5P passes over Jakarta",
    "the study's word list (glossary_main.js: satellite)", f"{CASE}/web/src/data/glossary_main.js", "satellite.plain ('once a day, around <time>')")
PG = (ROOT / f"{CASE}/web/src/pages/index.astro").read_text()
add("pm_monitors", ("one", "two", "three", "four").index(re.search(r"fine dust comes from only (\w+) monitors", PG).group(1)) + 1,
    "Fine-dust monitors (the US Embassy's)", "the study's page (index.astro: 'fine dust comes from only <n> monitors')", f"{CASE}/web/src/pages/index.astro", "How sure we are")

# ── stage C (1 December 2026): what the panel's fixes show ──
F = fact("jutpi_ojol_station_access_2018")
add("ojek_station_south", F["values"]["south_line_pct"], "Riders reaching edge-of-region stations by online ojek, 2018: the South line", F["source"], CX,
    "jutpi_ojol_station_access_2018.values.south_line_pct")
add("jica_src", f"{F['source']} ({F['page'].split(',')[0]})", "JICA's station-access survey: the source as the fact names it", F["source"], CX,
    "jutpi_ojol_station_access_2018.source, .page")
F = fact("air_itb_2026_bodetabek_38_51")
add("itb_src", F["source"], "ITB's fine-dust study: the source as the fact names it", F["source"], CX, "air_itb_2026_bodetabek_38_51.source")
add("pm_first", A["window"]["pm25_first"], "First day of the US Embassy's fine-dust readings in the study", AIRS, AIR, "window.pm25_first")
add("pm_last", A["window"]["pm25_last"], "Last day of the US Embassy's fine-dust readings in the study", AIRS, AIR, "window.pm25_last")
rec("model_trips", TC, "mb.trips", "Commuter trips the model times", MODEL)
rec("model_commuters", TC, "mb.commuters_represented", "Commuters the model's trips stand for (weighted by BPS's 2023 survey)", MODEL)
# the Sunday road (air.3): it thins as TomTom's city-centre congestion does at the hour the satellite passes, Sunday against
# midweek (Tuesday to Thursday); an illustration's count, read from the record, not a figure of the study
HR = int(re.match(r"(\d+):\d+ in the afternoon", resolve({x["id"]: x for x in FIGS}, "s5p_time.value")).group(1)) + 12
JW = resolve(load(JM), "tomtom.week.center")
SUNC = next(c for d, h, c, v in JW if d == "SUNDAY" and h == HR)
MIDC = [c for d, h, c, v in JW if d in ("TUESDAY", "WEDNESDAY", "THURSDAY") and h == HR]
add("sun_traffic_ratio", round(SUNC / (sum(MIDC) / len(MIDC)), 4), "Sunday's congestion against midweek's, city centre, at the satellite's hour (the Sunday road's thinning)",
    TOMTOM, JM, f"tomtom.week.center: SUNDAY {HR}:00 c / mean(TUESDAY, WEDNESDAY, THURSDAY {HR}:00 c)")
MK = re.search(r'mikrotrans: \{[^}]*plain: "([^"]+)"', GL).group(1)
add("mikro_free", bool(re.match(r"TransJakarta's free minibuses", MK)), "Mikrotrans rides are free (the study's word list)",
    "the study's word list (glossary_main.js: mikrotrans)", f"{CASE}/web/src/data/glossary_main.js", "mikrotrans.plain ('TransJakarta's free minibuses ...')")

# ── the map: the thirteen units, their points and the frame (for the pictures) ──
add("map_frame", resolve(load(MAP), "frame"), "The commuter map's frame (lon/lat box and pixels)", "geoBoundaries (CC BY 3.0 IGO); the study's map", MAP, "frame")

out = {"note": "Written by make_figures.py from the transport study's records; do not edit by hand.", "figures": FIGS}
(HERE / "figures.json").write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n")
print(f"figures.json: {len(FIGS)} figures")
