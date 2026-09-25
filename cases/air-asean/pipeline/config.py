"""air-asean constants: can a model trained on Thailand's monitors estimate daily PM2.5 in other ASEAN cities?

Phase A builds the station-day table only. No model is trained here and no accuracy is computed.
The pre-registered checks and their pass marks are written by the orchestrator into this file (and
definitions.py) and committed BEFORE phase B produces any result; nothing below is a check.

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
