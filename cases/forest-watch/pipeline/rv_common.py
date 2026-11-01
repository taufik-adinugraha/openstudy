"""Shared constants and helpers for the October 2026 revamp (spec/revamp-2026-10.md, frozen in 43bd4bd).

Every number below that decides a result is copied from the spec; nothing here may change after a result is seen
(changes go under the spec's Amendments first). Runs on the research VM: raw tiles live under data/raw/ (the old
case's, restored from the backup bucket) and data/raw/revamp/ (this revamp's own downloads); the fire-haze case's
copies of Descals 2024, the Sentinel-2 burned area and MapBiomas are read in place. Derived tables go to
data/revamp/, check records to data/checks/.
"""
from __future__ import annotations

import hashlib
import json
import math
import os
import time
from datetime import date, datetime, timezone
from pathlib import Path

CASE = Path(__file__).resolve().parents[1]
REPO = CASE.parents[1]
DATA = CASE / "data"
RAW = DATA / "raw"                               # the old case's tiles: tcl30, primary, peat, palm, radd
RAWV = RAW / "revamp"                            # this revamp's downloads
OUT = DATA / "revamp"                            # derived tables (sufficient statistics, never results)
CHECKS = DATA / "checks"
INPUTS = CASE / "pipeline" / "inputs"            # small transcribed tables, in git, each with its source

FIRE_HAZE = REPO / "cases" / "fire-haze" / "data"
DESCALS_EXTENT_ZIP = FIRE_HAZE / "raw/oilpalm/13379129/GlobalOilPalm_OP-extent.zip"
DESCALS_YOP_ZIP = FIRE_HAZE / "raw/oilpalm/13379129/GlobalOilPalm_OP-YoP.zip"
TTM_ZIP = FIRE_HAZE / "raw/shared/s2_burned_area/zenodo_19104282/IDN_BurnedAreaAnnual_{y}_TTM.zip"
FH_CELLS = FIRE_HAZE / "season-2026-scan/gcs/cell_static.parquet"
ADM2_GEOJSON = REPO / "cases/nightlights-pulse/data/boundaries/geoBoundaries-IDN-ADM2.geojson"
ADM1_PARQUET = DATA / "adm1.parquet"             # the old case's geoBoundaries ADM1, 34 provinces

# ── grid (spec: "Definitions, fixed now") ───────────────────────────────────────────────────────────────────────
TILES = ("00N_090E", "00N_100E", "00N_110E", "00N_120E", "00N_130E", "00N_140E",
         "10N_090E", "10N_100E", "10N_110E", "10N_120E", "10N_130E", "10N_140E",
         "10S_110E", "10S_120E", "10S_130E")
TILE_DEG = 10
PX = 0.00025                                     # UMD/GFW 30 m grid
NPX = 40_000                                     # pixels per tile edge
PX10 = 0.0001                                    # RADD 10 m grid
BLOCK = 2_000                                    # 0.5 degrees: 50 driver cells, 250 distance blocks, 10 hero cells
DIST_BLOCK = 8                                   # 0.002-degree distance blocks (KF-3)
HERO_CELL = 200                                  # 0.05-degree cells (M-5, M-6)
CELL = 1_000                                     # 0.25-degree cells (intervals)
DRV_PX = 40                                      # 0.01-degree driver cells (C3-2)
KM_PER_DEG = 111.32                              # KF-3: "111.32 km per degree in both directions"

YEARS = tuple(range(2001, 2026))
SEED = 20261028
N_BOOT = 2000

# ── places (spec: "Boundaries") ─────────────────────────────────────────────────────────────────────────────────
ISLANDS = {
    "Sumatra": ("Aceh", "North Sumatra", "West Sumatra", "Riau", "Riau Islands", "Jambi", "Bengkulu",
                "South Sumatra", "Bangka-Belitung Islands", "Lampung"),
    "Java": ("Banten", "Jakarta Special Capital Region", "West Java", "Central Java", "Special Region of Yogyakarta",
             "East Java"),
    "Bali and Nusa Tenggara": ("Bali", "West Nusa Tenggara", "East Nusa Tenggara"),
    "Kalimantan": ("West Kalimantan", "Central Kalimantan", "South Kalimantan", "East Kalimantan",
                   "North Kalimantan"),
    "Sulawesi": ("North Sulawesi", "Gorontalo", "Central Sulawesi", "West Sulawesi", "South Sulawesi",
                 "Southeast Sulawesi"),
    "Maluku": ("Maluku", "North Maluku"),
    "Papua": ("Papua", "West Papua"),
}
EAST = ISLANDS["Sulawesi"] + ISLANDS["Maluku"] + ISLANDS["Papua"]
NICKEL = ("Central Sulawesi", "Southeast Sulawesi", "South Sulawesi", "North Maluku")
COAL = ("East Kalimantan", "South Kalimantan")

# F-1 and F-3 (spec tables). Regency names as the 2020 geoBoundaries ADM2 file spells them.
F1_UNITS = {
    "Merauke": dict(regencies=("Merauke",), start=2024, before=(2019, 2023), after=(2024, 2025),
                    control=("Boven Digoel", "Mappi", "Asmat")),
    "Gunung Mas": dict(regencies=("Gunung Mas",), start=2020, before=(2017, 2019), after=(2021, 2025),
                       control="CK-other", exclude=("Kapuas", "Pulang Pisau")),
    "Kapuas and Pulang Pisau": dict(regencies=("Kapuas", "Pulang Pisau"), start=2020, before=(2017, 2019),
                                    after=(2021, 2025), control="CK-other", exclude=("Gunung Mas",)),
    "Humbang Hasundutan": dict(regencies=("Humbang Hasundutan",), start=2020, before=(2017, 2019),
                               after=(2021, 2025), control="NS-other",
                               exclude=("Tapanuli Utara", "Tapanuli Tengah", "Pakpak Bharat")),
}
F1_CONTROL_PROVINCE = {"CK-other": "Central Kalimantan", "NS-other": "North Sumatra"}
F1_PAPUA = "Papua"                               # the pre-2022 province: F-1's reported variant and F-3's Merauke control

# ── windows and marks (spec: "Checks") ──────────────────────────────────────────────────────────────────────────
L3 = dict(before=(2011, 2015), after=(2021, 2025), min_rise_pts=5.0, min_east_keep=0.75)
C32 = dict(before=(2016, 2020), after=(2021, 2025), min_ratio=1.5, min_mean_ha=100.0)
KF3 = dict(loss_years=(2015, 2016), standing_through=2016, forest_end=2014, bands_km=(1.0, 2.0, 5.0),
           block_forest_min=0.5, a_rr=3.0, a_lb=2.0, b_rr=0.5, b_ub=0.75, min_burned_ha=10_000.0)
KF4 = dict(burn_year=2019, before_year=2018, after_year=2025, statement=0.80, well_below_ub=0.60)
F1 = dict(rose_ratio=2.0, rose_excess_ha=500.0, none_ratio=1.25, none_excess_ha=100.0)
F3 = dict(rose=0.15, fell=-0.15, none=0.05)
L4 = dict(window=(date(2024, 10, 1), date(2026, 3, 31)), mark=0.75)
L5 = dict(window=(date(2025, 1, 1), date(2025, 9, 30)), loss_years=(2024, 2025), mark=0.85,
          not_yet=(date(2025, 10, 1), date(2025, 12, 31)))
M6_FROM = date(2026, 1, 1)
RADD_VERSION = "v20260823"
RADD_EPOCH = date(2014, 12, 31)                 # date_conf = confidence * 10000 + days since 2014-12-31
RADD_HIGH = 3

# MapBiomas Indonesia Collection 5 groups (the fire-haze case's, spec KF-4)
MB_GROUPS = {
    "forest": (3, 5, 6, 49, 76),
    "shrub_fern": (10, 11, 12, 13, 29, 32, 50, 66),
    "oil_palm": (35,),
    "pulpwood": (9,),
    "farm": (14, 15, 18, 19, 20, 21, 36, 39, 40, 41, 46, 47, 48, 62),
    "other": (22, 23, 24, 25, 30, 75, 80, 92),
}
MB_WATER_NODATA = (0, 26, 27, 31, 33)

# ── downloads (spec: "Operations: data, once") ──────────────────────────────────────────────────────────────────
GLAD_FIRE_URL = "https://glad.umd.edu/users/Alexandra/Fire_GFL_data/2001-25/SEA-AUS_fire_forest_loss_2001-25.tif"
SIMS = dict(url="https://zenodo.org/api/records/19485190/files/drivers_forest_loss_1km_2001_2025_v1_3.tif/content",
            name="drivers_forest_loss_1km_2001_2025_v1_3.tif", bytes=301_865_971,
            md5="37dc18d5cdf384e8b751036617de9ded")
# The drivers map's legend in the order its paper lists the classes. C3-2 needs the hard-commodities code, which the
# spec says is read from the file's own metadata before any loss is summed: rv_pass.py writes what the file says to
# data/revamp/pass_inputs.json and refuses to run until SIMS_CONFIRMED is set here after reading it.
SIMS_CODES = {1: "permanent agriculture", 2: "hard commodities", 3: "shifting cultivation", 4: "logging",
              5: "wildfires", 6: "settlements and infrastructure", 7: "other natural disturbances"}
SIMS_CLASS_BAND = 1
# Read 28 October 2026: the file has no legend, so the codes are those of the producer's catalog entry, checked
# against the file's own bands (spec Amendment 4).
SIMS_CONFIRMED = True
MB_LULC = ("https://storage.googleapis.com/mapbiomas-public/initiatives/indonesia/lulc/collection_5/coverage/"
           "coverage-indonesia_classification_{y}.tif")
MB_LIST = ("https://storage.googleapis.com/storage/v1/b/mapbiomas-public/o?prefix={p}"
           "&fields=items(name,size,md5Hash,updated),nextPageToken")
BUCKET_OLD = ":gcs:raw-data-open-study/cases/forest-watch/data"

# ── WGS84 ellipsoid, for exact pixel areas ──────────────────────────────────────────────────────────────────────
_A = 6378137.0
_F = 1 / 298.257223563
_E2 = _F * (2 - _F)
_E = math.sqrt(_E2)


def _q(phi):
    import numpy as np
    s = np.sin(phi)
    return (1 - _E2) * (s / (1 - _E2 * s * s) - (1 / (2 * _E)) * np.log((1 - _E * s) / (1 + _E * s)))


def row_areas_ha(lat_top: float, dlat: float, nrows: int, dlon: float):
    """Exact ellipsoidal area (ha) of one pixel in each row of a north-up geographic grid."""
    import numpy as np
    edges = np.radians(lat_top - dlat * np.arange(nrows + 1, dtype="float64"))
    qs = _q(edges)
    return np.abs(qs[:-1] - qs[1:]) * (_A * _A / 2) * np.radians(dlon) / 10_000.0


def tile_origin(tile: str) -> tuple[float, float]:
    """'10S_120E' -> (west, north) in degrees."""
    ns, ew = tile.split("_")
    lat = int(ns[:-1]) * (1 if ns[-1] == "N" else -1)
    lon = int(ew[:-1]) * (1 if ew[-1] == "E" else -1)
    return float(lon), float(lat)


def radd_day(d: date) -> int:
    return (d - RADD_EPOCH).days


def utc_now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def log(*a) -> None:
    print(time.strftime("%H:%M:%S"), *a, flush=True)


def md5_file(p: Path) -> str:
    h = hashlib.md5()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 22), b""):
            h.update(chunk)
    return h.hexdigest()


def code_hashes() -> dict:
    here = Path(__file__).resolve().parent
    return {f"cases/forest-watch/pipeline/{p.name}": md5_file(p) for p in sorted(here.glob("rv_*.py"))}


def _clean(o):
    """Strict JSON: numpy scalars to Python, NaN and infinities to null."""
    if isinstance(o, dict):
        return {str(k): _clean(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)):
        return [_clean(v) for v in o]
    if hasattr(o, "item") and not isinstance(o, (str, bytes)):
        try:
            o = o.item()
        except (ValueError, AttributeError):
            pass
    if isinstance(o, float) and not math.isfinite(o):
        return None
    return o


def write_json(path: Path, obj) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(_clean(obj), indent=1, allow_nan=False, default=str))
    os.replace(tmp, path)


def province_names() -> list[str]:
    """The 34 provinces in a fixed order; index + 1 is the raster id (0 = outside every province)."""
    names = [p for isl in ISLANDS.values() for p in isl]
    assert len(names) == 34 and len(set(names)) == 34
    return names


def island_of(province: str) -> str:
    for isl, provs in ISLANDS.items():
        if province in provs:
            return isl
    raise KeyError(province)
