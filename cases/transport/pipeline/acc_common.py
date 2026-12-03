"""Access track (acc_): shared paths and every value the spec fixes for M-A, M-B, M-C, M-E and T-3..T-6, T-9.

Spec: cases/transport/spec/plan-2026-10.md (D-T1, D-T4..D-T10, M-A..M-E, checks table, amendment A1). Every number
below is copied from the spec or from amendment A1; the line cites where. Nothing here is tuned.

Runs on the research VM (2 vCPU, 3.7 GB). Heavy steps run under `flock ~/locks/heavy.lock`; the JVM heap is 2.2 GB.
"""
from __future__ import annotations

import datetime as _dt
import json
import math
import os
import time
from pathlib import Path

CASE = Path(__file__).resolve().parents[1]
DATA = CASE / "data"
RAW = DATA / "raw" / "acc"                      # this track's raw folder (D-T5, D-T6 inputs)
WORK = DATA / "acc"                             # this track's intermediate products
MEAS = DATA / "measurements"
CHECKS = DATA / "checks"
KOMUTER = DATA / "komuter" / "2023"
TOMTOM = DATA / "records" / "tomtom_2025.json"
JOB_CENTRES = DATA / "raw" / "osm" / "job_centres_nominatim.json"

# ---- inputs on disk (restored from the transit-equity archive or downloaded 2026-10-22) -----------------------------
TE = RAW / "te"                                                 # restored from gs://raw-data-open-study/cases/transit-equity/data
ADM4 = TE / "adm4.parquet"                                      # HDX COD-AB ADM4, CC BY-IGO, filtered to Jabodetabek
GHS_POP_TIF = TE / "raw" / "ghsl" / "ghs_pop_e2025_r10_c29.tif"  # GHS-POP E2025 R2023A, 100 m Mollweide (check grid)
GHS_NRES_TIF = TE / "raw" / "ghsl" / "ghs_nres_e2020_r10_c29.tif"  # GHS-BUILT-S NRES E2020 (jobs proxy, D-T6)
WORLDPOP_TIF = RAW / "worldpop" / "idn_pop_2025_CN_100m_R2025A_v1.tif"   # main grid (D-T6), national file
WORLDPOP_CLIP = RAW / "worldpop" / "worldpop_r2025a_2025_jabodetabek.tif"
OSM_JAVA = RAW / "osm" / "java-261020.osm.pbf"
OSM_CLIP = RAW / "osm" / "jabodetabek.osm.pbf"                  # osmium extract -s simple, /transit/ box
OSM_ROUTING = RAW / "osm" / "jabodetabek_routing.osm.pbf"        # tags-filtered routing subset (as /transit/)
RAIL_OVERPASS = RAW / "osm" / "rail_overpass_2026-10-22.json"
TJ_GTFS = RAW / "gtfs" / "transjakarta_2026-07-27.zip"           # served on 27 Jul 2026 (D-T4); never republished
RAIL_GTFS = WORK / "gtfs" / "rail_handencoded_2026-09.zip"
TJ_GTFS_MIKRO12 = WORK / "gtfs" / "transjakarta_mikrotrans12.zip"  # sensitivity copy, local only
RESEARCH_A3 = DATA / "research-2026-12-01" / "model-v2"         # the data check behind A3 (saved copies, manifest)

URLS = {
    "transjakarta_gtfs": "https://gtfs.transjakarta.co.id/files/file_gtfs.zip",
    "osm_java": "https://download.geofabrik.de/asia/indonesia/java-261020.osm.pbf",
    "worldpop": ("https://data.worldpop.org/GIS/Population/Global_2015_2030/R2025A/2025/IDN/v1/100m/constrained/"
                 "idn_pop_2025_CN_100m_R2025A_v1.tif"),
    "ghs_pop": ("https://jeodpp.jrc.ec.europa.eu/ftp/jrc-opendata/GHSL/GHS_POP_GLOBE_R2023A/"
                "GHS_POP_E2025_GLOBE_R2023A_54009_100/V1-0/tiles/GHS_POP_E2025_GLOBE_R2023A_54009_100_V1_0_R10_C29.zip"),
    "ghs_nres": ("https://jeodpp.jrc.ec.europa.eu/ftp/jrc-opendata/GHSL/GHS_BUILT_S_GLOBE_R2023A/"
                 "GHS_BUILT_S_NRES_E2020_GLOBE_R2023A_54009_100/V1-0/tiles/"
                 "GHS_BUILT_S_NRES_E2020_GLOBE_R2023A_54009_100_V1_0_R10_C29.zip"),
    "codab": "https://data.humdata.org/dataset/indonesia-administrative-boundary-polygons-lines-and-places-levels-0-4b",
    "overpass": "https://overpass-api.de/api/interpreter",
    "bps_komuter_2023": ("https://www.bps.go.id/id/publication/2024/03/28/33b6bef825944e576e7ea3ba/"
                         "statistik-komuter-jabodetabek-hasil-survei-komuter-jabodetabek-2023.html"),
    "tomtom": "https://www.tomtom.com/traffic-index/city/jakarta/",
}

# The /transit/ box (cases/transit-equity/pipeline/config.py BBOX): west, south, east, north
BBOX = (106.30, -6.95, 107.30, -5.85)
UTM = "EPSG:32748"           # metric CRS for distances (UTM 48S)
MOLLWEIDE = "ESRI:54009"

# ---- areas: BPS's 13 cities and regencies (Table 2 labels) and the COD-AB ADM2 codes -------------------------------
# adm4.parquet carries adm2_pcode "ID" + BPS code. Kepulauan Seribu (3101) is part of DKI but outside BPS's 13.
CITY_BY_PCODE = {
    "ID3171": "Jakarta Selatan", "ID3172": "Jakarta Timur", "ID3173": "Jakarta Pusat", "ID3174": "Jakarta Barat",
    "ID3175": "Jakarta Utara", "ID3201": "Bogor", "ID3216": "Bekasi", "ID3271": "Kota Bogor", "ID3275": "Kota Bekasi",
    "ID3276": "Kota Depok", "ID3603": "Tangerang", "ID3671": "Kota Tangerang", "ID3674": "Kota Tangerang Selatan",
    "ID3101": "Kepulauan Seribu",
}
CITIES13 = ["Jakarta Selatan", "Jakarta Timur", "Jakarta Pusat", "Jakarta Barat", "Jakarta Utara", "Bogor", "Bekasi",
            "Kota Bogor", "Kota Bekasi", "Kota Depok", "Tangerang", "Kota Tangerang", "Kota Tangerang Selatan"]
JAKARTA = {"Jakarta Selatan", "Jakarta Timur", "Jakarta Pusat", "Jakarta Barat", "Jakarta Utara", "Kepulauan Seribu"}
CITY_ID = {c: i + 1 for i, c in enumerate(CITIES13 + ["Kepulauan Seribu"])}      # raster codes, 0 = outside
ID_CITY = {v: k for k, v in CITY_ID.items()}

# ---- D-T4 / M-A ---------------------------------------------------------------------------------------------------
FREQUENT_MAX_HEADWAY_S = 600                     # "served at least every 10 minutes on one line or route"
FREQUENT_WINDOW_S = (7 * 3600, 9 * 3600)          # 07:00-09:00
SERVICE_DATE = _dt.date(2026, 9, 30)              # a Wednesday inside the bus feed's calendar (2004-2027), after
                                                  # LRT Jakarta's Manggarai fare start (24 Sep 2026)
SERVICE_WEEKDAY = "WEDNESDAY"                     # the TomTom hour-of-week profile is read on the same weekday
MIKROTRANS_HEADWAY_MAIN_S = 360                  # D-T4: placeholder 6 min, routed at 6 ...
MIKROTRANS_HEADWAY_SENS_S = 720                  # ... with 12 as a sensitivity
ACCESS_DISTANCES_M = (500, 1000)                 # M-A reports 500 m and 1 km

# ---- M-B public transport -----------------------------------------------------------------------------------------
WALK_KMH = 4.8
MAX_WALK_M = 1500
MAX_WALK_MIN = int(MAX_WALK_M / (WALK_KMH * 1000 / 60))   # 18.75 -> 18: R5 takes whole minutes; 18 keeps <= 1.5 km
PT_MAX_TIME_MIN = 240                            # longest trip searched; beyond it the trip counts as "no route"
JVM_HEAP = "2000M"

# ---- M-B trips ----------------------------------------------------------------------------------------------------
SEED = 20261020
PAIR_MIN_COMMUTERS = 1000
N_PER_PAIR = 50
DEPARTURE_HOURS = (7, 8)     # D-T7 "Departure: 07:00-08:00"; each (a) trip's hour drawn from Table 19 (see acc_trips.py)
FINDER_HOUR = 7              # (b) the finder: departures 07:00-08:00, D-T7's window read literally

# ---- A2, 28 Oct 2026, written after the first run failed T-5 and T-6 (spec, Amendments): M-B (a) only ----
A2_SEED = 20261028
A2_CANDIDATES = 2000         # candidate trips per pair, each drawn as in the first run
A2_DETOUR = 1.25             # road length / straight line: the first run's median over 6,699 routed trips (1.245)
A2_DIST_BANDS = [("<10", 0, 10), ("10-19", 10, 20), ("20-29", 20, 30), ("30-39", 30, 40), ("40-49", 40, 50),
                 ("50-59", 50, 60), ("60+", 60, 1e9)]        # BPS 2023 Table 15, one-way km
A2_IPF_ROUNDS = 100
A2_IPF_TOL_POINTS = 0.5
A2_HOUR_OF_T19 = {"00:00-05:59": 5, "06:00-06:59": 6, "07:00-07:59": 7, "08:00-08:59": 8, "09:00-11:59": 10,
                  "12:00-23:59": 12}     # each of Table 19's six columns, timed at this hour

# ---- D-T7 roads ---------------------------------------------------------------------------------------------------
K_MOTORBIKE = 1.25
K_RANGE = (1.0, 1.5)
END_MIN = {"motorbike": 5, "car": 10}

# ---- A1 costs ----------------------------------------------------------------------------------------------------
KM_PER_L = {"motorbike": {"main": 35.0, "low": 28.0, "high": 41.4},
            "car": {"main": 9.8, "low": 8.0, "high": 12.3}}
FUEL_RP_PER_L = {"pertalite": 10000, "pertamax": 15950}
QUEUE_L_PER_H = {"motorbike": 0.24, "car": 1.0}
QUEUE_L_PER_H_RANGE = {"car": (0.76, 1.89)}
PARKING_RP_PER_DAY = {"car": {"main": 25000, "low": 15000, "high": 37000, "free": 0},
                      "motorbike": {"main": 10000, "low": 5000, "high": 18000, "free": 0}}
TJ_FARE = 3500
TJ_FARE_BEFORE_7 = 2000
MIKROTRANS_FARE = 0
LRT_JAKARTA_FARE = 5000
LRT_JABODEBEK = {"base": 5000, "per_km_after_first": 700, "cap_peak": 20000, "cap_offpeak": 10000,
                 "peak_windows": ((6 * 60, 8 * 60 + 59), (16 * 60, 19 * 60 + 59))}
JAKLINGKO_CAP = {"rp": 10000, "minutes": 180}     # TransJakarta, MRT, LRT Jakarta; not KRL, not LRT Jabodebek
OJEK = {"per_km": (2550, 2800), "first_4km": (10200, 11200)}   # KP 667/2022 zone II, both ends of the band
MRT_STATIONS = ["Lebak Bulus", "Fatmawati", "Cipete Raya", "Haji Nawi", "Blok A", "Blok M", "ASEAN", "Senayan",
                "Istora", "Bendungan Hilir", "Setiabudi", "Dukuh Atas", "Bundaran HI"]
MRT_FARE_K = [  # Pergub DKI 34/2019 Lampiran A, Rp thousand, symmetric (research note cost-inputs.md section 4a)
    [3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 14],
    [4, 3, 4, 5, 6, 7, 7, 9, 9, 10, 11, 12, 13],
    [5, 4, 3, 3, 4, 5, 6, 7, 8, 9, 9, 10, 11],
    [6, 5, 3, 3, 3, 4, 5, 6, 7, 8, 8, 9, 10],
    [7, 6, 4, 3, 3, 3, 4, 5, 6, 7, 7, 8, 9],
    [8, 7, 5, 4, 3, 3, 3, 4, 5, 6, 6, 7, 8],
    [9, 7, 6, 5, 4, 3, 3, 3, 4, 5, 6, 7, 7],
    [10, 9, 7, 6, 5, 4, 3, 3, 3, 4, 4, 5, 6],
    [11, 9, 8, 7, 6, 5, 4, 3, 3, 3, 3, 4, 5],
    [12, 10, 9, 8, 7, 6, 5, 4, 3, 3, 3, 3, 4],
    [13, 11, 9, 8, 7, 6, 6, 4, 3, 3, 3, 3, 4],
    [14, 12, 10, 9, 8, 7, 7, 5, 4, 3, 3, 3, 3],
    [14, 13, 11, 10, 9, 8, 7, 6, 5, 4, 4, 3, 3],
]
# Tolls, golongan I, A1 / cost-inputs.md section 3 (BPJT tables of 5 and 10 Nov 2025). Open roads: once per entry.
TOLL_OPEN = {"dalam_kota": 11000, "jorr": 17000, "jagorawi": 7500, "jakarta_tangerang": 8500, "sedyatmo": 8500,
             "depok_antasari": 13500}
WAGE_2026 = {  # A1, monthly minimum wage 2026 (Rp)
    "Jakarta Selatan": 5729876, "Jakarta Timur": 5729876, "Jakarta Pusat": 5729876, "Jakarta Barat": 5729876,
    "Jakarta Utara": 5729876, "Kepulauan Seribu": 5729876,
    "Kota Bekasi": 5999443, "Bekasi": 5938885, "Kota Depok": 5522662, "Kota Bogor": 5437203, "Bogor": 5161769,
    "Tangerang": 5210377, "Kota Tangerang": 5399405.69, "Kota Tangerang Selatan": 5247870,
}
HOURS_PER_MONTH = 173
WORK_DAYS = 250
TRIPS_PER_DAY = 2
COMMUTERS_CROSSING = 4414974          # BPS 2023 Table 1
WB_THRESHOLD = 1.25                   # World Bank-style variant: delay beyond 1.25 x free-flow time

# ---- A3, 1 Dec 2026, written before the third run (spec, Amendments): M-B (a), M-C, M-E again ---------------------
# An ojek ride to and from a stop at both ends of a trip; Bodetabek's four OSM-mapped bus services. Everything else is
# A2's (trips, hours, road speeds, k, ends, fuel, tolls, fares, parking, Table 27's weights). Each value cites A3.
A3_RUN = "third-run-2026-12-01"
A3_WORK = WORK / "a3"                             # the third run's intermediate products
A3_CHECKS = CHECKS / A3_RUN                       # its records, beside first-run-2026-10-22/ and second-run-2026-10-28/
OSM_CLIP_DATE = "2026-10-20T20:23:47Z"            # the model's OSM extract (D-T5); the bus relations are read from it
OJEK_WAIT_MIN = 5                                 # "after a wait of 5 minutes"
OJEK_WAIT_SENS_MIN = (2, 10)                      # "the wait at 2 and 10 minutes"
OJEK_MAX_KM = 3.0                                 # "Longest ride: 3 km by road"
OJEK_MAX_KM_SENS = 5.0                            # "the longest ride at 5 km"
OJEK_FARE_SCORED = 0                              # index into OJEK: the low end of KP 667/2022's band is scored ...
OJEK_FARE_BESIDE = 1                              # ... and the high end reported beside it
BUS_SERVICES = ("Trans Tangerang", "Trans Depok", "Trans Wibawa Mukti", "BisKita Trans Pakuan")

# ---- A4, 3 Dec 2026, written before the fourth run (spec, Amendments): A3's set-up, but each ojek ride counts as its
# fare in minutes as well as its time (fare / the home city's 2026 minimum wage per hour). Everything else is A3's.
A4_RUN = "fourth-run-2026-12-03"
A4_WORK = WORK / "a4"
A4_CHECKS = CHECKS / A4_RUN
A4_VARIANTS = {"main": 1.0, "half": 0.5, "twice": 2.0, "fastest": None}   # x the wage; None: the fare has no weight (A3's rule)
BUS_RELATIONS = {  # OSM route relations of the four services (research note 2026-12-01, analysis/osm_routes_all.csv)
    17772209: "Trans Tangerang", 17772230: "Trans Tangerang", 17776265: "Trans Tangerang", 17776488: "Trans Tangerang",
    17770414: "Trans Tangerang", 17770465: "Trans Tangerang", 17777726: "Trans Tangerang", 17777595: "Trans Tangerang",
    18350459: "Trans Depok", 18350573: "Trans Depok", 18792283: "Trans Depok", 18792327: "Trans Depok",
    18793470: "Trans Wibawa Mukti", 18793609: "Trans Wibawa Mukti", 20237323: "BisKita Trans Pakuan",
}
BUS_HEADWAY_PUBLISHED_MIN = {"Trans Wibawa Mukti": 12}   # Kabupaten Bekasi's published figure
KAB_BOGOR_EBUS_HEADWAY_MIN = 30                   # A3 sets it, but that bus has no OSM route: no modelled route uses it
BUS_HEADWAY_ASSUMED_MIN = 20                      # "Every other route runs every 20 minutes, an assumption"
BUS_HEADWAY_ASSUMED_SENS_MIN = (10, 30)           # "the assumed bus frequencies at 10 and 30 minutes"
BUS_STOP_SPACING_M = 500                          # "A route with no mapped stops gets one every 500 m along it"
BUS_SERVICE_HOURS = ("04:00:00", "22:00:00")      # "each route runs at every hour the trips use" (05:00-12:59, <= 240 min)
BUS_FARE_RP = {"BisKita Trans Pakuan": 4000,      # Kota Bogor, 2 Jan 2026: "tarif yang sama sebesar Rp 4.000"
               "Trans Tangerang": 2000,           # Kota Tangerang, 7 Jun 2023: "jarak jauh dekat hanya Rp2 ribu"
               "Trans Depok": None,               # none found (a Jan 2026 headline: the Rp 0 fare would end) -> TJ_FARE
               "Trans Wibawa Mukti": None}        # none found -> TJ_FARE ("TransJakarta's flat fare ... an assumption")
# How fast the four services run between stops, as the owner settled it ("A3, settled on 1 December 2026"): Trans Wibawa
# Mukti's published 40 km both ways in 163 minutes, 14.7 km/h, for all four, along the mapped path.
BUS_RUNNING_SPEED = {"rule": "kmh", "kmh": 14.7}
# The two runs reported beside it as bounds (the same note): the high bound at the model's own car road speed at each
# hour along the bus path, no time at stops (D-T7); the low bound at the median speed of TransJakarta's own buses that
# run in mixed traffic in the 27 July 2026 timetable, measured stop to stop (acc_a3_buses.tj_mixed_traffic_speed).
BUS_RUNNING_SPEED_BOUNDS = {"fast": {"rule": "dt7"}, "slow": {"rule": "tj_mixed_traffic"}}
TJ_NOT_MIXED_TRAFFIC = ("BRT", "Mikrotrans")    # route_desc left out: busway corridors; minibuses (not buses)


def log(*a) -> None:
    print(time.strftime("%Y-%m-%d %H:%M:%S"), *a, flush=True)


def utc_now() -> str:
    return _dt.datetime.now(_dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def haversine_m(lat1, lon1, lat2, lon2):
    """Great-circle distance in metres; works on numpy arrays."""
    import numpy as np
    p = np.pi / 180
    a = (0.5 - np.cos((lat2 - lat1) * p) / 2
         + np.cos(lat1 * p) * np.cos(lat2 * p) * (1 - np.cos((lon2 - lon1) * p)) / 2)
    return 12742000 * np.arcsin(np.sqrt(np.clip(a, 0, 1)))


def write_json(path: Path, obj) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(obj, indent=1, ensure_ascii=False, default=_default))
    os.replace(tmp, path)


def _default(o):
    import numpy as np
    if isinstance(o, (np.integer,)):
        return int(o)
    if isinstance(o, (np.floating,)):
        return None if not math.isfinite(float(o)) else float(o)
    if isinstance(o, (np.ndarray,)):
        return o.tolist()
    if isinstance(o, (_dt.date, _dt.datetime)):
        return o.isoformat()
    if isinstance(o, Path):
        return str(o)
    raise TypeError(type(o))


def komuter(table: int) -> dict:
    return json.loads((KOMUTER / f"table_{table}.json").read_text())


def komuter_rows(table: int) -> dict:
    """label -> row dict for a BPS 2023 commuter table (section '' or 'all')."""
    d = komuter(table)
    out = {}
    for r in d["rows"]:
        if r.get("section", "") in ("", "all"):
            out[r["label"]] = r
    return out
