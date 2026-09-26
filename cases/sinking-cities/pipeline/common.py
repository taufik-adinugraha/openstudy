"""Shared helpers for the sinking-cities pipeline: environment, the analysis grid, processing clips."""

from __future__ import annotations

import json
import math
import os
import time
from pathlib import Path

import config

GDAL_ENV = {
    "AWS_NO_SIGN_REQUEST": "YES",
    "GDAL_DISABLE_READDIR_ON_OPEN": "EMPTY_DIR",
    "CPL_VSIL_CURL_ALLOWED_EXTENSIONS": ".tif,.tiff,.TIF",
    "GDAL_HTTP_MAX_RETRY": "5",
    "GDAL_HTTP_RETRY_DELAY": "3",
    "VSI_CACHE": "TRUE",
    "VSI_CACHE_SIZE": "16000000",
    "GDAL_CACHEMAX": "64",
}
for _k, _v in GDAL_ENV.items():
    os.environ.setdefault(_k, _v)

MGRS_BANDS = "CDEFGHJKLMNPQRSTUVWX"


def load_env() -> None:
    """Read the repo .env into os.environ without printing anything."""
    env = config.REPO / ".env"
    if env.exists():
        for line in env.read_text().splitlines():
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                k, _, v = line.partition("=")
                os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))


def km(a: tuple, b: tuple) -> float:
    return config._km(a, b)


def disc_centres(site_key: str) -> list[tuple[str, str, float, float]]:
    """(kind, name, lon, lat) for every reference disc of a site, in order (R1 first)."""
    site = config.SITES[site_key]
    out = []
    for d in site["reference"]:
        if d[0] == "tie":
            lon, lat = config.GNSS_COORDS[d[1]]
            out.append(("tie", d[1], lon, lat))
        else:
            out.append(("stable", d[1], d[2], d[3]))
    return out


def clip_box(site_key: str, extra: list[tuple[float, float]] | None = None) -> tuple[float, float, float, float]:
    """CLIP_PAD_DEG rule: the smallest box holding the bbox, every disc and every named station, padded.
    Snapped outwards to the GRID_DEG lattice."""
    site = config.SITES[site_key]
    w, s, e, n = site["bbox"]
    pts = [(lon, lat) for _, _, lon, lat in disc_centres(site_key)]
    pts += [config.GNSS_COORDS[k] for k in site["gnss"] if k in config.GNSS_COORDS]
    pts += list(extra or [])
    for lon, lat in pts:
        w, e, s, n = min(w, lon), max(e, lon), min(s, lat), max(n, lat)
    p, g = config.CLIP_PAD_DEG, config.GRID_DEG
    return (math.floor(round((w - p) / g, 6)) * g, math.floor(round((s - p) / g, 6)) * g,
            math.ceil(round((e + p) / g, 6)) * g, math.ceil(round((n + p) / g, 6)) * g)


def cell_index(lon, lat):
    """Global GRID_DEG cell index (ix, iy) of a point (cell edges at integer multiples of GRID_DEG)."""
    import numpy as np
    g = config.GRID_DEG
    return np.floor(np.asarray(lon) / g + 1e-9).astype(np.int64), np.floor(np.asarray(lat) / g + 1e-9).astype(np.int64)


def io_tile(lon: float, lat: float, year: int) -> str:
    zone = int(math.floor((lon + 180) / 6)) + 1
    band = MGRS_BANDS[int(math.floor((lat + 80) / 8))]
    return f"/vsis3/io-10m-annual-lulc/{zone:02d}{band}_{year}.tif"


GEDTM30 = ("/vsicurl/https://s3.opengeohub.org/global/dtm/v1.2/"
           "gedtm_rf_m_30m_s_20060101_20151231_go_epsg.4326.3855_v1.2.tif")
GEDTM30_SCALE = 1.0   # decision B1a: the v1.2 COG carries a 0.1 scale tag but its values are metres


def write_json(path: Path, obj) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(obj, indent=1, default=str))
    tmp.replace(path)


def utcnow() -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
