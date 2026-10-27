"""Shared paths, constants and helpers for the "place" track of the fire-and-haze revamp (checks PR-3, PR-5, PP-3,
PP-4a, PP-4b in spec/revamp-2026-10.md). Imported by the place_*.py scripts; runs on the research VM.

Grids used by the track (all on WGS84 longitude/latitude):
- the case's 0.25 degree cells (util.snap_cell / util.cell_key) define the study area: Indonesian land cells from
  95E to 119E (amendment A1, 1,539 cells);
- "fine" pixels of 1 arc-second (about 30.9 m) carry the canal-and-road distance rasters (D-F11), in 1 degree tiles;
- PR-3's 0.5 km cells are 0.0045 degree squares (0.498 km north-south; 0.501 km x cos(latitude) east-west).
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

PIPE = Path(__file__).resolve().parent
CASE = PIPE.parent
DATA = CASE / "data"
SHARED = DATA / "raw" / "shared"
RAW = DATA / "raw" / "place"
WORK = DATA / "place_work"
CHECKS = DATA / "checks"
SCAN = DATA / "season-2026-scan"

sys.path.insert(0, str(PIPE))
import config  # noqa: E402
import util  # noqa: E402

SEED = 20261022
B = 2000
WEST, EAST = 95.0, 119.0
AOI = config.AOI                                   # (95, -9, 119, 6)
LIVE_END = pd.Timestamp("2026-10-16")              # last day of the live feed used by every check
PEAT_MIN_M = 0.05                                  # the case's peat rule (ingest_static.peat_to_grid)
FINE = 1.0 / 3600.0                                # 1 arc-second
LAT0, LON0 = -10.0, 94.0                           # origin for integer pixel keys
KEY_STRIDE = 100_000                               # fine key = ilat * KEY_STRIDE + ilon (ilon < 90,000)
CELL05 = 0.0045                                    # PR-3 cell size in degrees
WEBM_R = 6378137.0
WEBM_HALF = 20037508.342789244
QUAD_M = 4096 * 4.77731426716                      # Dadap/Planet level-15 quad edge in Web Mercator metres

PEATGRIDS = SHARED / "peatgrids" / "global_peatThickness_v1.tif"


def log(*a) -> None:
    print(time.strftime("%H:%M:%S"), *a, flush=True)


def now_utc() -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


# ── study area ─────────────────────────────────────────────────────────────────────────
def study_cells() -> set[int]:
    cs = pd.read_parquet(SCAN / "gcs" / "cell_static.parquet")
    s = cs[cs["is_land"] & (cs["country"] == "IDN") & cs["clon"].between(WEST, EAST)]
    return set(s["cell"].astype("int64").tolist())


def cell_of(lat, lon) -> np.ndarray:
    clat, clon = util.snap_cell(lat, lon)
    return util.cell_key(clat, clon)


def in_study(lat, lon, cells: set[int] | None = None) -> np.ndarray:
    cells = cells if cells is not None else study_cells()
    return pd.Series(cell_of(lat, lon)).isin(cells).to_numpy()


# ── PEATGRIDS ───────────────────────────────────────────────────────────────────────────
class Peat:
    """PEATGRIDS thickness (m) over the case box, looked up at points by the 1 km pixel that contains them."""

    def __init__(self, margin: float = 1.0):
        import rasterio
        from rasterio.windows import from_bounds
        w, s, e, n = AOI
        with rasterio.open(PEATGRIDS) as src:
            win = from_bounds(w - margin, s - margin, e + margin, n + margin, src.transform).round_offsets().round_lengths()
            a = src.read(1, window=win).astype("float32")
            tr = src.window_transform(win)
            nod = src.nodata
        a[(a == nod) | (a < 0)] = np.nan
        self.a, self.tr = a, tr
        self.x0, self.y0, self.dx, self.dy = tr.c, tr.f, tr.a, -tr.e

    def index(self, lat, lon):
        r = np.floor((self.y0 - np.asarray(lat, float)) / self.dy).astype(np.int64)
        c = np.floor((np.asarray(lon, float) - self.x0) / self.dx).astype(np.int64)
        ok = (r >= 0) & (r < self.a.shape[0]) & (c >= 0) & (c < self.a.shape[1])
        return np.clip(r, 0, self.a.shape[0] - 1), np.clip(c, 0, self.a.shape[1] - 1), ok

    def thickness(self, lat, lon) -> np.ndarray:
        r, c, ok = self.index(lat, lon)
        v = self.a[r, c].copy()
        v[~ok] = np.nan
        return v

    def is_peat(self, lat, lon) -> np.ndarray:
        v = self.thickness(lat, lon)
        return np.nan_to_num(v, nan=0.0) > PEAT_MIN_M

    def mask(self) -> np.ndarray:
        return np.nan_to_num(self.a, nan=0.0) > PEAT_MIN_M


# ── fine (1 arc-second) pixel keys ─────────────────────────────────────────────────────
def fine_rc(lat, lon):
    return (np.floor((np.asarray(lat, float) - LAT0) * 3600.0).astype(np.int64),
            np.floor((np.asarray(lon, float) - LON0) * 3600.0).astype(np.int64))


def fine_key(lat, lon) -> np.ndarray:
    i, j = fine_rc(lat, lon)
    return i * KEY_STRIDE + j


# ── Dadap quads ─────────────────────────────────────────────────────────────────────────
def webm_xy(lat, lon):
    lat = np.clip(np.asarray(lat, float), -85, 85)
    x = np.radians(np.asarray(lon, float)) * WEBM_R
    y = np.log(np.tan(np.pi / 4 + np.radians(lat) / 2)) * WEBM_R
    return x, y


def quad_key(lat, lon) -> np.ndarray:
    x, y = webm_xy(lat, lon)
    qx = np.floor((x + WEBM_HALF) / QUAD_M).astype(np.int64)
    qy = np.floor((y + WEBM_HALF) / QUAD_M).astype(np.int64)
    return qx * 10_000 + qy


def dadap_quads() -> set[int]:
    return set(np.load(WORK / "dadap_quads.npy").tolist())


# ── statistics ──────────────────────────────────────────────────────────────────────────
def pct_ci(x, lo=2.5, hi=97.5):
    x = np.asarray(x, float)
    x = x[np.isfinite(x)]
    if not len(x):
        return None
    return [float(np.percentile(x, lo)), float(np.percentile(x, hi))]


def write_check(cid: str, out: dict) -> Path:
    CHECKS.mkdir(parents=True, exist_ok=True)
    out = {"id": cid, **out, "computed_utc": now_utc()}
    p = CHECKS / f"{cid}.json"
    p.write_text(json.dumps(out, indent=1, default=_json_default))
    log(f"wrote {p}")
    return p


def _json_default(o):
    if isinstance(o, (np.integer,)):
        return int(o)
    if isinstance(o, (np.floating,)):
        return None if not np.isfinite(o) else float(o)
    if isinstance(o, np.ndarray):
        return o.tolist()
    if isinstance(o, (pd.Timestamp,)):
        return o.isoformat()
    raise TypeError(type(o))


# ── inputs, as cited in every result ───────────────────────────────────────────────────
INPUT_VIIRS = {"name": "VIIRS S-NPP 375 m active fires (NASA FIRMS), the case's record",
               "version": "VNP14IMGT collection 2 standard processing to 2026-04-27; near-real-time 2026-04-28 to "
                          "2026-10-16", "dates": "2012-01-20 to 2026-10-16",
               "url": "https://firms.modaps.eosdis.nasa.gov",
               "how": "raw FIRMS files restored from the backup bucket (raw/firms_bulk, raw/firms_windows) plus the "
                      "live feed data/season-2026-scan/nrt (2026-08-31 to 2026-10-16), each normalised and cleaned by "
                      "pipeline/ingest_fires.normalise and ingest_fires.clean with the case's static mask "
                      "(low confidence and fixed heat sources removed)"}
INPUT_PEATGRIDS = {"name": "PEATGRIDS peat thickness v1 (Widyastuti et al. 2025)", "version": "v1, 1 km",
                   "url": "https://doi.org/10.5281/zenodo.12559239", "licence": "CC BY 4.0",
                   "rule": "peat where thickness > 0.05 m (the case's rule)"}
INPUT_STUDY = {"name": "the case's 0.25 degree land cells, Indonesia, 95-119E (amendment A1)",
               "url": "data/season-2026-scan/gcs/cell_static.parquet"}
INPUT_PRIMS = {"name": "PRIMS rewetting records (Badan Restorasi Gambut dan Mangrove, now BPGMN)",
               "version": "WFS download of 2026-10-22 (data/raw/prims/manifest.json)",
               "url": "https://prims.brgm.go.id", "terms": "https://prims.brgm.go.id/kebijakan-data",
               "use": "used unmodified; only statistics leave the analysis; publication held until BPGMN replies"}
INPUT_DADAP = {"name": "Drainage canals in Southeast Asian peatlands (Dadap et al. 2021)",
               "version": "Stanford Digital Repository yj761xk5815 v8: 1,664 Planet level-15 quads, 4.78 m, "
                          "canals and roads from July-September 2017 imagery",
               "url": "https://purl.stanford.edu/yj761xk5815", "licence": "CC BY 3.0"}
INPUT_OSM = {"name": "OpenStreetMap roads (Geofabrik extracts for Sumatra and Kalimantan)",
             "version": "sumatra-261020 and kalimantan-261020 (data of 2026-10-20)",
             "url": "https://download.geofabrik.de/asia/indonesia.html", "licence": "ODbL 1.0",
             "classes": "highway = motorway, trunk, primary, secondary, tertiary (and their links), unclassified, "
                        "residential, living_street, service, track, road"}
INPUT_GFA = {"name": "Global Fire Atlas (Andela et al. 2019), fire perimeters and ignition points",
             "version": "v20260408", "url": "https://doi.org/10.5281/zenodo.17669692", "licence": "CC BY 4.0"}
INPUT_GAVEAU = {"name": "Gaveau et al. 2021, 2019 burned area of Indonesia from Sentinel-2 (20 m)",
                "version": "Zenodo record 4551243 (2021-02-19)", "url": "https://doi.org/10.5281/zenodo.4551243",
                "licence": "CC BY 4.0"}
