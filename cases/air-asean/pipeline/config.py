"""air-asean constants: can a model trained on Thailand's monitors estimate daily PM2.5 in other ASEAN cities?

Phase A built the station-day table only (no model, no accuracy). The pre-registration (models,
checks and pass marks) is at the end of this file, written by the orchestrator after phase A and
committed BEFORE phase B fits any model or produces any result.

Sources and licences
  OpenAQ v3 (ground PM2.5, NO2)          CC BY 4.0; per-provider terms (Air4Thai/PCD, US State Dept AirNow, ...)
  NASA GEOS-CF v1 + v2 replay (zarr)     NASA GMAO, open, anonymous S3 (smce-geos-cf-public)
  NASA POWER daily point API             NASA LaRC, open
  NASA FIRMS VIIRS S-NPP 375 m           NASA, open (MAP_KEY)
  WorldPop R2025A 100 m constrained      CC BY 4.0
  GHSL GHS-BUILT-S R2023A E2020 3ss      European Commission JRC, CC BY 4.0
  ESA WorldCover v200 (2021)             CC BY 4.0
  Copernicus DEM GLO-30 / GLO-90         ESA / Airbus, free licence (anonymous AWS open data)
  Natural Earth 10 m admin-1 + coastline public domain
"""

from __future__ import annotations

import os
import shutil
from pathlib import Path

CASE_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = CASE_DIR / "data"
RAW_DIR = DATA_DIR / "raw"
REPO_ROOT = Path(__file__).resolve().parents[3]


def _load_env() -> None:
    """Repo-root .env into os.environ, never overriding and never printing a value."""
    env = REPO_ROOT / ".env"
    if env.exists():
        for line in env.read_text().splitlines():
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                k, _, v = line.partition("=")
                os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))


_load_env()

# ── time window ─────────────────────────────────────────────────────────────────────────────
START = "2018-01-01"            # GEOS-CF v1 replay begins 2018-01-01 00:30 UTC
END = "2026-09-24"              # last complete local day before the phase-A run (2026-09-25)

# ── domain ──────────────────────────────────────────────────────────────────────────────────
# OpenAQ inventory box: all ten ASEAN members (Myanmar's west edge to the Philippines' east edge).
ASEAN_BBOX = (92.0, -11.5, 141.5, 28.6)          # west, south, east, north
OPENAQ_BASE = "https://api.openaq.org/v3"
PM25_PARAM_ID = 2
NO2_PARAM_ID = 7

# ── ground-data rules ───────────────────────────────────────────────────────────────────────
MIN_HOURS = 18                  # a station-day counts only with >= 18 hourly values (local day)
PM25_VALID = (0.0, 1000.0)      # daily means outside this are dropped (sensor faults), counted
NO2_VALID_PPB = (0.0, 500.0)
COLOCATE_M = 1000               # a low-cost sensor enters the table only within 1 km of a reference monitor
DEDUP_M = 300                   # two records of the same network family closer than this are one station
# OpenAQ provider names folded into one network label. AirNow and the older "StateAir <city>"
# providers are the same US embassy/consulate monitors published twice.
NETWORK_FAMILY = {
    "AirNow": "AirNow",
    "StateAir Hanoi": "AirNow",
    "StateAir JakartaSouth": "AirNow",
    "StateAir JakartaCentral": "AirNow",
    "StateAir HoChiMinhCity": "AirNow",
    "Air4Thai": "Air4Thai (PCD)",
    "Hanoi Air Quality Monitoring Network": "Hanoi network",
    "Ho Chi Minh City": "AirNow",    # "US Diplomatic Post: Ho Chi Minh City"
    "Spartan": "SPARTAN",
    "SPARTAN Network": "SPARTAN",
    "Clean Air Catalyst": "Clean Air Catalyst",
}

# ── city clusters (the hold-out unit) ───────────────────────────────────────────────────────
# Metros are defined by a centre and a radius so a station is placed by where it is, never by
# OpenAQ's country or locality text (both are wrong for several stations). Bangkok is the six
# provinces of the Bangkok Metropolitan Region instead, because its monitors spread along them.
# Any other station takes its first-level admin unit (a Thai province, a Malaysian state, ...).
BANGKOK_BMR = {"Bangkok Metropolis", "Bangkok", "Nonthaburi", "Samut Prakan", "Pathum Thani",
               "Samut Sakhon", "Nakhon Pathom"}
METROS = {                       # name: (country, lat, lon, radius_km); a metro only takes its own country's stations
    "Hanoi": ("VN", 21.03, 105.85, 40),
    "Ho Chi Minh City": ("VN", 10.78, 106.70, 40),
    "Jakarta": ("ID", -6.20, 106.85, 50),       # Jabodetabek
    "Vientiane": ("LA", 17.97, 102.61, 30),
    "Yangon": ("MM", 16.84, 96.17, 30),
    "Metro Manila": ("PH", 14.60, 121.00, 30),
    "Kuala Lumpur": ("MY", 3.14, 101.69, 40),   # Klang Valley
    "Singapore": ("SG", 1.35, 103.82, 30),
    "Phnom Penh": ("KH", 11.56, 104.92, 30),
}
# National networks operate in one country only. When coordinates put one of their monitors in a
# neighbour, it is either the border drawn coarsely (the point is within BORDER_KM: the network's
# country wins) or a coordinate typo (farther: the station is dropped and listed).
NATIONAL_NETWORKS = {"Air4Thai (PCD)": "TH", "Hanoi network": "VN"}
BORDER_KM = 10                  # points this close to another country are re-tested on geoBoundaries ADM0
GB_ADM0 = {"THA": "TH", "LAO": "LA", "MYS": "MY", "KHM": "KH", "MMR": "MM", "VNM": "VN"}
GB_API = "https://www.geoboundaries.org/api/current/gbOpen/{iso3}/ADM0/"
TRAIN_COUNTRY = "TH"            # the model of the case question is trained on Thailand's monitors

# ── GEOS-CF ─────────────────────────────────────────────────────────────────────────────────
GCF_BUCKET = "https://smce-geos-cf-public.s3.amazonaws.com"
GCF_STORES = {
    "v1": {"store": "geos-cf-rpl.zarr", "t0": "2018-01-01T00:30:00"},
    "v2": {"store": "geos-cf-v2-rpl.zarr", "t0": "2025-08-04T09:30:00"},
}
GCF_GRID_DEG = 0.25             # 721 x 1440, lat from -90, lon from -180
GCF_SPATIAL_CHUNK = 50
# Harmonised feature name -> {version: store variable}. v2 dropped the 10 m fields and ships the
# lowest model level (t, u, v) instead; v2 folds sulfate/nitrate/ammonium into one AOD and the two
# sea-salt modes into one. The harmonised pair is recorded so phase B can see exactly what was
# joined across the 2025-08 seam.
GCF_VARS = {
    "pm25":       {"v1": "pm25_rh35_gcc", "v2": "pm25_rh35"},
    "no2":        {"v1": "no2", "v2": "no2"},
    "o3":         {"v1": "o3", "v2": "o3"},
    "co":         {"v1": "co", "v2": "co"},
    "zpbl":       {"v1": "zpbl", "v2": "zpbl"},
    "rh":         {"v1": "rh", "v2": "rh"},
    "temp":       {"v1": "t10m", "v2": "t"},
    "u":          {"v1": "u10m", "v2": "u"},
    "v":          {"v1": "v10m", "v2": "v"},
    "tprec":      {"v1": "tprec", "v2": "tprec"},
    "cldtt":      {"v1": "cldtt", "v2": "cldtt"},
    "tropcol_no2": {"v1": "tropcol_no2", "v2": "tropcol_no2"},
    "aod_bc":     {"v1": "aod550_bc", "v2": "aod550_bc"},
    "aod_oc":     {"v1": "aod550_oc", "v2": "aod550_oc"},
    "aod_dust":   {"v1": "aod550_dust", "v2": "aod550_dust"},
    "aod_sulf":   {"v1": "aod550_sulfate", "v2": "aod550_sna"},
    "aod_ssa":    {"v1": "aod550_sala", "v2": "aod550_ss"},
    "aod_ssc":    {"v1": "aod550_salc"},
}
GCF_MIN_HOURS = 20              # a model day needs >= 20 of its 24 hours
GCF_FILL_ABOVE = 1e14           # fill_value is 9.99999987e14
GCF_WORKERS = 6                 # concurrent chunk GETs

# ── NASA POWER ──────────────────────────────────────────────────────────────────────────────
POWER_URL = "https://power.larc.nasa.gov/api/temporal/daily/point"
POWER_PARAMS = ["PRECTOTCORR", "WS10M", "WD10M", "WS2M", "T2M", "RH2M", "PS", "ALLSKY_SFC_SW_DWN"]
POWER_CELL_DEG = (0.5, 0.625)   # MERRA-2 native grid: stations in one cell share one request

# ── FIRMS ───────────────────────────────────────────────────────────────────────────────────
FIRMS_BASE = "https://firms.modaps.eosdis.nasa.gov/api"
FIRMS_SP = "VIIRS_SNPP_SP"      # standard processing archive (carries the static-source `type`)
FIRMS_NRT = "VIIRS_SNPP_NRT"    # near real time after the archive ends (no `type` column)
FIRMS_WINDOW_DAYS = 5           # area API hard limit
FIRE_RINGS_KM = (25, 100, 300)
FIRE_BOX_PAD_DEG = 3.0          # fetch boxes = station clusters padded so the 300 km ring is inside
FIRMS_SLEEP_S = 1.0             # stays far under 5,000 transactions / 10 min

# ── static ──────────────────────────────────────────────────────────────────────────────────
WORLDPOP_URL = ("https://data.worldpop.org/GIS/Population/Global_2015_2030/R2025A/{year}/{iso3}/v1/"
                "100m/constrained/{iso3l}_pop_{year}_CN_100m_R2025A_v1.tif")
WORLDPOP_YEAR = 2020
GHSL_URL = ("https://jeodpp.jrc.ec.europa.eu/ftp/jrc-opendata/GHSL/GHS_BUILT_S_GLOBE_R2023A/"
            "GHS_BUILT_S_E2020_GLOBE_R2023A_4326_3ss/V1-0/tiles/"
            "GHS_BUILT_S_E2020_GLOBE_R2023A_4326_3ss_V1_0_R{r}_C{c}.zip")
WORLDCOVER_URL = ("https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/"
                  "ESA_WorldCover_10m_2021_v200_{tile}_Map.tif")
COPDEM30_URL = ("https://copernicus-dem-30m.s3.amazonaws.com/Copernicus_DSM_COG_10_{ns}{lat:02d}_00_"
                "{ew}{lon:03d}_00_DEM/Copernicus_DSM_COG_10_{ns}{lat:02d}_00_{ew}{lon:03d}_00_DEM.tif")
COPDEM90_URL = ("https://copernicus-dem-90m.s3.amazonaws.com/Copernicus_DSM_COG_30_{ns}{lat:02d}_00_"
                "{ew}{lon:03d}_00_DEM/Copernicus_DSM_COG_30_{ns}{lat:02d}_00_{ew}{lon:03d}_00_DEM.tif")
NE_ADMIN1_URL = "https://naciscdn.org/naturalearth/10m/cultural/ne_10m_admin_1_states_provinces.zip"
NE_COAST_URL = "https://naciscdn.org/naturalearth/10m/physical/ne_10m_coastline.zip"
STATIC_RADII_KM = (1, 5)

# ── coverage reporting (descriptive, not a check) ───────────────────────────────────────────
# A city is listed as "can be held out" when it keeps at least this many reference station-days
# with the GEOS-CF baseline present, spread over at least this many distinct calendar months.
# This is a statement about data volume only; the orchestrator writes the pass marks.
HOLDOUT_MIN_DAYS = 365
HOLDOUT_MIN_MONTHS = 10

# ── resource guard ──────────────────────────────────────────────────────────────────────────
MIN_FREE_DISK_MB = 3000


def disk_free_mb() -> int:
    return shutil.disk_usage(CASE_DIR).free // (1024 * 1024)


def guard_disk(log) -> bool:
    free = disk_free_mb()
    if free < MIN_FREE_DISK_MB:
        log(f"DISK GUARD: {free} MB free (< {MIN_FREE_DISK_MB}); stopping cleanly, rerun later")
        return False
    return True


# ══ THE PRE-REGISTRATION: models, checks and pass marks ══════════════════════════════════════
# Written 2026-09-25 (about 20:00 UTC) by the orchestrator under the owner's standing instruction
# ("you set pass marks and commit them before comparisons; I review later; changes after results
# are dated amendments") and the owner's design choice ("test several models and report the
# result"; CPU first, GPU later). Written after phase A built the station-day table and after
# reading only its coverage report, data dictionary and audit counts; before any model was fitted
# and before any ground value was compared with any predictor. Nothing below may change after a
# result; a change is a dated amendment recorded in the check's record and on the pages.
#
# The question: can a model trained ONLY on Thailand's reference monitors estimate daily PM2.5 in
# Southeast Asian cities it has never seen, better than the physics model it starts from, and say
# honestly how unsure it is?
#
# Data rules (every model and check)
#   target        reference-grade station-days (grade == "reference") with a valid PM2.5 day (>= 18
#                 hours) and GEOS-CF present (gcf_version != "none"); low-cost sensors are used only
#                 by G-A9. Units: ug/m3.
#   training      Thai reference station-days (in_train_country), every day available. No station
#                 outside Thailand is used to fit, tune or choose anything.
#   held-out      the eight cities that met the coverage rule in phase A (HOLDOUT_CITIES), every
#                 eligible station-day 2018-01-01 .. END. Cambodia has no reference monitor: Phnom
#                 Penh gets estimates only, never a score.
#   Thai folds    for anything estimated inside Thailand (the n_estimators choice, the conformal
#                 adjustment, the within-Thailand reference score): Thai hold-out units (a province;
#                 Bangkok's six BMR provinces are one unit) sorted by name, fold = rank mod 10.
#   weights       each Thai station-day weighs 1/sqrt(station-days of its hold-out unit), so Bangkok's
#                 99 stations do not decide the fit alone.
#   error         RMSE on the ug/m3 scale over a city's station-days; skill = 1 - RMSE_model / RMSE_M0.
#   seed          20260925 everywhere.
#
# The ladder (CPU round; image and sequence models are a later, GPU round, and are not claimed here)
#   M0  GEOS-CF raw: gcf_pm25 as the estimate. No learning.
#   M1  simple correction: OLS of log1p(pm25) on log1p(gcf_pm25), log(gcf_zpbl), gcf_rh, pw_ws10m,
#       log1p(pw_precip_mm), sin and cos of 2*pi*doy/365.25; estimate = expm1(fit).
#   M2  gradient-boosted trees (LightGBM) on log1p(pm25) with M2_FEATURES; M2_PARAMS fixed here;
#       n_estimators = the median best iteration over the ten Thai folds (early stopping, patience
#       100, at most 3000). Location identifiers are NOT features (no lat/lon, station, city,
#       country or network), and no year (no trend is carried into other places).
#   80% range  conformalised quantile regression: LightGBM at q = 0.10 and 0.90 with the same
#       features and parameters; the adjustment is the 80% quantile of max(lo - y, y - hi) in log1p
#       space over the Thai out-of-fold predictions; range = expm1([lo - adj, hi + adj]).
#   Unlike-training score  for each station-day, the mean distance to its 20 nearest neighbours in a
#       standardised copy of M2's non-date features, against a fixed 200,000-row sample of the Thai
#       training rows (standardised with the Thai means and SDs).
#   Chosen model  the dashboard shows the SIMPLEST rung whose G-A1-style outcome against M0 agrees
#       (M1 is judged by G-A1's rule too, and reported); if neither agrees, it shows GEOS-CF raw with
#       its measured error. If the fancier model loses, that is published.
HOLDOUT_CITIES = ("Hanoi", "Jakarta", "Singapore", "Ho Chi Minh City", "Yangon", "Vientiane",
                  "Metro Manila", "Kuala Lumpur")
UNSCORED_CITIES = ("Phnom Penh",)
SEED = 20260925
THAI_FOLDS = 10
M1_TERMS = ("log1p(gcf_pm25)", "log(gcf_zpbl)", "gcf_rh", "pw_ws10m", "log1p(pw_precip_mm)", "sin_doy", "cos_doy")
M2_FEATURES = {
    "geoscf": ("gcf_aod_bc", "gcf_aod_dust", "gcf_aod_oc", "gcf_aod_ssa", "gcf_aod_ssc", "gcf_aod_sulf",
               "gcf_aod_total", "gcf_cldtt", "gcf_co", "gcf_no2", "gcf_o3", "gcf_pm25", "gcf_rh", "gcf_temp",
               "gcf_tprec", "gcf_tropcol_no2", "gcf_u", "gcf_v", "gcf_wspd", "gcf_zpbl", "gcf_zpbl_max"),
    "power": ("pw_precip_mm", "pw_ws10m", "pw_wd10m", "pw_ws2m", "pw_t2m", "pw_rh2m", "pw_ps_kpa", "pw_swdown"),
    "fires": ("fire_n_25km", "fire_n_100km", "fire_n_300km", "fire_frp_100km", "fire_frp_300km"),
    "static": ("coast_km", "elev_m", "elev_std_5km", "elev_relief_25km",
               "lc_built_1km", "lc_tree_1km", "lc_crop_1km", "lc_grass_shrub_1km", "lc_water_1km", "lc_wetland_1km",
               "lc_bare_1km", "lc_built_5km", "lc_tree_5km", "lc_crop_5km", "lc_grass_shrub_5km", "lc_water_5km",
               "lc_wetland_5km", "lc_bare_5km", "pop_1km", "popdens_1km", "pop_5km", "popdens_5km",
               "built_frac_1km", "built_frac_5km"),
    "date": ("sin_doy", "cos_doy", "dow"),
}
M2_PARAMS = {"objective": "regression", "learning_rate": 0.05, "num_leaves": 31, "min_data_in_leaf": 100,
             "feature_fraction": 0.8, "bagging_fraction": 0.8, "bagging_freq": 1, "lambda_l2": 1.0,
             "seed": SEED, "deterministic": True, "num_threads": 2, "verbose": -1}
EARLY_STOP = {"patience": 100, "max_rounds": 3000}
OOD = {"k": 20, "reference_rows": 200_000}
EXCEED_UG = 37.5            # Thailand's 24-hour PM2.5 standard (2023) = WHO interim target 3
V1V2_OVERLAP = ("2025-08-05", "2025-11-30")
BEFORE_TRAINING = "2021-05-01"   # Air4Thai PM2.5 in OpenAQ starts 2021-04-29

GATES = [
    {"id": "G-A1", "name": "Beats the physics model in cities it has never seen",
     "threshold": {"agree_cities": 6, "agree_median_skill": 0.15, "disagree_cities_max": 4, "disagree_median_skill": 0.0},
     "rule": "M2 against M0 in the eight held-out cities: agrees if M2's RMSE is lower in at least 6 of 8 cities AND "
             "the median skill across cities is >= 0.15; disagrees if it is lower in 4 or fewer cities OR the median "
             "skill is <= 0; else inconclusive. M1 is judged by the same rule and reported beside it (it decides the "
             "chosen model, not this check). Beside it, deciding nothing: a month-block bootstrap interval of the "
             "median skill, and January-April skill in Hanoi, Vientiane and Yangon (the burning season)."},
    {"id": "G-A2", "name": "The trees earn their place over a simple correction",
     "threshold": {"agree_cities": 5, "agree_median_gain": 0.05, "disagree_cities": 5},
     "rule": "M2 against M1 in the eight held-out cities: agrees if M2's RMSE is lower in at least 5 of 8 cities AND "
             "the median of 1 - RMSE_M2/RMSE_M1 is >= 0.05; disagrees if M1's RMSE is lower in at least 5 of 8; else "
             "inconclusive."},
    {"id": "G-A3", "name": "Another country is not much harder than another Thai province",
     "threshold": {"agree_ratio": 0.7, "disagree_ratio": 0.4},
     "rule": "the median skill of M2 against M0 over the eight held-out cities, divided by the median skill over Thai "
             "hold-out units scored out of fold (the ten Thai folds; units with >= 365 eligible station-days): agrees "
             "if the ratio is >= 0.7; disagrees if < 0.4; else inconclusive; not testable if the Thai median skill "
             "is <= 0."},
    {"id": "G-A4", "name": "Its 80% ranges hold about 80% of days",
     "threshold": {"city_band": [0.70, 0.90], "agree_cities": 6, "pooled_band": [0.75, 0.85],
                   "disagree_cities_max": 3, "disagree_pooled": [0.65, 0.95]},
     "rule": "coverage = the share of a city's station-days whose ground value falls inside M2's 80% range. Agrees if "
             "at least 6 of 8 held-out cities have coverage in 0.70-0.90 AND pooled coverage (all held-out station-"
             "days, each city weighted equally) is in 0.75-0.85; disagrees if 3 or fewer cities are in 0.70-0.90 OR "
             "pooled coverage is below 0.65 or above 0.95; else inconclusive."},
    {"id": "G-A5", "name": "It is worse where the place is unlike Thailand, and says so",
     "threshold": {"agree_rank_rho": 0.9, "agree_top_over_bottom": 1.25},
     "rule": "held-out station-days in five equal bins (quintiles) of the unlike-training score; in each bin the median "
             "absolute error in log1p space. Agrees if the Spearman rho between bin order and that error is >= 0.9 AND "
             "the top bin's error is >= 1.25 times the bottom bin's; disagrees if the top bin's error is <= the "
             "bottom bin's; else inconclusive. Coverage of the 80% range per bin is shown beside it."},
    {"id": "G-A6", "name": "It works on days before its training data begins",
     "threshold": {"agree_median_drop": -0.10, "disagree_median_drop": -0.25, "min_days_each": 180},
     "rule": "in held-out cities with at least 180 eligible station-days both before and from 2021-05-01: skill of M2 "
             "against M0 before, minus skill from; agrees if the median across those cities is >= -0.10; disagrees if "
             "<= -0.25; else inconclusive; not testable with fewer than 3 such cities."},
    {"id": "G-A7", "name": "The switch to GEOS-CF's new version does not break it",
     "threshold": {"agree_ratio": 1.10, "disagree_ratio": 1.25},
     "rule": "station-days of the v1/v2 overlap (2025-08-05 to 2025-11-30) with both versions present: M2's Thai "
             "out-of-fold estimates computed once with every gcf_* input from v1 and once from v2 (the model is fitted "
             "on the default columns, which are v1 on those days); RMSE against the ground. Agrees if RMSE_v2 <= "
             "1.10 x RMSE_v1; disagrees if > 1.25 x; else inconclusive. The live estimates after 2026-01-02 use v2."},
    {"id": "G-A8", "name": "It catches unhealthy days better than the physics model",
     "threshold": {"exceed_ug": 37.5, "min_exceed_days": 30, "agree_pooled_gain": 0.05},
     "rule": "a day is unhealthy when ground PM2.5 > 37.5 ug/m3; an estimate flags it when it is > 37.5. Critical "
             "success index CSI = hits / (hits + misses + false alarms). Over held-out cities with at least 30 unhealthy "
             "station-days: agrees if M2's CSI is higher than M0's in a majority of them AND pooled M2 CSI - M0 CSI is "
             ">= 0.05; disagrees if pooled M2 CSI < M0 CSI; else inconclusive. Hit rate and false-alarm ratio shown."},
    {"id": "G-A9", "name": "A low-cost sensor correction learned in Bangkok works elsewhere",
     "threshold": {"min_pair_days": 60, "agree_share": 0.8, "disagree_share": 0.5},
     "rule": "per brand, OLS on Bangkok low-cost/reference pairs: log1p(partner_pm25) = a + b log1p(pm25) + c pw_rh2m. "
             "Applied unchanged to the same brand's sensors elsewhere with >= 60 paired days (Chiang Mai, Pai, Yala, "
             "Chiang Rai; Jakarta Marunda's Clarity, another country); for each, RMSE against its partner reference, "
             "corrected vs raw. Agrees if the correction lowers RMSE for at least 80% of the transfer sensors AND at "
             "Jakarta Marunda; disagrees if for fewer than 50% OR it raises RMSE at Jakarta Marunda; else inconclusive. "
             "Jakarta's partner is tagged reference by OpenAQ, not verified; stated beside it."},
    {"id": "G-A10", "name": "NO2 in Thai provinces the model has not seen",
     "threshold": {"agree_median_skill": 0.2, "disagree_median_skill": 0.0, "min_units": 10},
     "rule": "NO2 exists only in Thailand, so this is a within-Thailand test: LightGBM with M2's features and "
             "parameters on log1p(no2_ppb), scored out of fold over the ten Thai folds, against raw gcf_no2; skill "
             "per Thai hold-out unit with >= 365 NO2 station-days. Agrees if the median skill is >= 0.2; disagrees if "
             "<= 0.0; else inconclusive; not testable with fewer than 10 units."},
]
OUTCOME_STATUS = {"agrees": "pass", "disagrees": "fail", "inconclusive": "disclosed", "not_testable": "disclosed",
                  "pending": "pending"}

# ── seen before the checks were written (disclosed) ──────────────────────────────────────────
DISCLOSED = (
    "phase A's coverage report: station and station-day counts per country and year, the eight cities that meet "
    "the hold-out rule and their spans, missing-predictor shares and outage runs, low-cost pair counts",
    "the phase-A agent's descriptive statistics of GEOS-CF v1 cell-days (e.g. PM2.5 mean 35.5 ug/m3) and counts of "
    "physically odd values (GEOS-CF precipitation > 300 mm/day on 162 station-days; PM2.5 > 1000 on 2)",
    "that Air4Thai PM2.5 in OpenAQ starts on 2021-04-29, so Thai training data begins in 2021",
    "the hourly live feeds polled since 2026-09-25 (poll_live.py) and the site's earlier air-quality case",
    "the literature's general finding that machine-learning corrections of chemical-transport models lower error "
    "near their training monitors and less far from them",
)


def require_gates() -> None:
    """Refuse to fit or score anything until the pass marks are fixed (they are, above)."""
    missing = [g["id"] for g in GATES if not g.get("threshold")]
    if not GATES or missing:
        raise SystemExit(f"pass marks not fixed for {missing or 'any check'}")
