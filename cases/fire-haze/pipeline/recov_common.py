"""Shared paths and helpers for the recovery track (checks RE-G1..G3 and RE-P1..P9 of spec/revamp-2026-10.md).

Runs on the research VM. Raw downloads live under data/raw/recovery/ (this track's own) and data/raw/shared/<name>/
(datasets other fire-haze tracks also use, guarded by <name>.downloading / <name>.done markers). Derived tables live
under data/recovery/. Nothing here is a result: the checks are computed by recov_gates.py and recov_checks.py.
"""
from __future__ import annotations

import json
import math
import os
import time
from datetime import datetime, timezone
from pathlib import Path

CASE = Path(__file__).resolve().parents[1]
REPO = CASE.parents[1]
DATA = CASE / "data"
RAW = DATA / "raw" / "recovery"
SHARED = DATA / "raw" / "shared"
OUT = DATA / "recovery"
CHECKS = DATA / "checks"
GCS = DATA / "season-2026-scan" / "gcs"          # the case's own static tables (cell_static, adm1)
SIGAP = DATA / "raw" / "sigap"                   # the ministry's map tiles (KHG peat units among them)

WEST, EAST = 95.0, 119.0                         # D-F1 / amendment A1
GRID = 0.25                                      # the case's cells
SEED = 20261022                                  # D-F12
N_BOOT = 2000                                    # D-F12
ALPHA = 0.05                                     # one-sided, Holm across the RE-P checks run

# WGS84 ellipsoid, for pixel areas of geographic rasters
_A = 6378137.0
_F = 1 / 298.257223563
_E2 = _F * (2 - _F)
_E = math.sqrt(_E2)

# MODIS sinusoidal grid (MCD64A1 v061)
SIN_R = 6371007.181
SIN_X0 = -20015109.354
SIN_Y0 = 10007554.677
SIN_TILE = 1111950.5197665233
SIN_NPIX = 2400
SIN_PIX = SIN_TILE / SIN_NPIX                    # 463.31271653 m
MCD_TILES = ("h27v08", "h27v09", "h28v08", "h28v09", "h29v08", "h29v09")


def utc_now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def log(*a) -> None:
    print(time.strftime("%H:%M:%S"), *a, flush=True)


def env_value(name: str) -> str:
    """Read one key from the repo's .env without printing it."""
    for line in (REPO / ".env").read_text().splitlines():
        if line.startswith(name + "="):
            return line.split("=", 1)[1].strip().strip('"').strip("'")
    return ""


def _q(phi):
    import numpy as np
    s = np.sin(phi)
    return (1 - _E2) * (s / (1 - _E2 * s * s) - (1 / (2 * _E)) * np.log((1 - _E * s) / (1 + _E * s)))


def row_areas_m2(lat_top: float, dlat: float, nrows: int, dlon: float):
    """Exact ellipsoidal area (m2) of one pixel in each row of a north-up geographic grid.

    lat_top is the northern edge of the first row; dlat > 0 is the row height in degrees; dlon the width.
    """
    import numpy as np
    edges = np.radians(lat_top - dlat * np.arange(nrows + 1, dtype="float64"))
    qs = _q(edges)
    return np.abs(qs[:-1] - qs[1:]) * (_A * _A / 2) * np.radians(dlon)


def study_cells():
    """The study's 1,539 cells (amendment A1): the case's land cells in Indonesia with centres 95-119 E."""
    import pandas as pd
    cs = pd.read_parquet(GCS / "cell_static.parquet")
    c = cs[cs["is_land"] & (cs["country"] == "IDN") & cs["clon"].between(WEST, EAST)].copy()
    c = c.sort_values("cell").reset_index(drop=True)
    return c


def cell_key(clat, clon):
    import numpy as np
    ilat = np.rint(np.asarray(clat, dtype=float) / GRID).astype("int64")
    ilon = np.rint(np.asarray(clon, dtype=float) / GRID).astype("int64")
    return ilat * 100_000 + (ilon + 3600)


def sinusoidal_index(lat, lon):
    """MCD64A1 tile (h, v) and pixel (row, col) holding each lat/lon point (degrees)."""
    import numpy as np
    phi = np.radians(lat)
    x = SIN_R * np.radians(lon) * np.cos(phi)
    y = SIN_R * phi
    fx = (x - SIN_X0) / SIN_TILE
    fy = (SIN_Y0 - y) / SIN_TILE
    h = np.floor(fx).astype("int32")
    v = np.floor(fy).astype("int32")
    col = np.floor((fx - h) * SIN_NPIX).astype("int32")
    row = np.floor((fy - v) * SIN_NPIX).astype("int32")
    np.clip(col, 0, SIN_NPIX - 1, out=col)
    np.clip(row, 0, SIN_NPIX - 1, out=row)
    return h, v, row, col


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


def claim_shared(name: str, wait_s: int = 0) -> str:
    """Shared-dataset protocol: 'done' if <name>.done exists, 'claimed' if this process may download it,
    'busy' if another track is downloading it (<name>.downloading), after waiting up to wait_s seconds."""
    SHARED.mkdir(parents=True, exist_ok=True)
    done = SHARED / f"{name}.done"
    busy = SHARED / f"{name}.downloading"
    t0 = time.time()
    while True:
        if done.exists():
            return "done"
        if not busy.exists():
            try:
                fd = os.open(busy, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
                os.write(fd, f"recovery track, {utc_now()}\n".encode())
                os.close(fd)
                return "claimed"
            except FileExistsError:
                pass
        if time.time() - t0 >= wait_s:
            return "busy"
        time.sleep(30)


def release_shared(name: str, ok: bool, note: str = "") -> None:
    busy = SHARED / f"{name}.downloading"
    if ok:
        (SHARED / f"{name}.done").write_text(f"complete {utc_now()} (recovery track){(' ' + note) if note else ''}\n")
    if busy.exists():
        busy.unlink()
