"""M-14: TROPOMI tropospheric NO2 over the four nickel parks, each orbit reduced as it arrives.

Subsetting reuses the transport case's approach (cases/transport/pipeline/air_tropomi_fetch.py, read, not edited):
1. a coarse request (every 8th scanline and pixel of latitude/longitude) finds where the subset box lies in the
   swath;
2. a second request takes only that hyperslab of the tropospheric column, qa_value, pixel corners and scanline times.
The footprint method follows air_tropomi_daily.py: each grid cell (0.005 degrees) takes the pixel whose four corners
contain its centre; a cell value is valid when qa_value >= 0.75 and the column is not a fill value.

Each orbit is reduced at once to, for each park and for its area and ring: cells, cells seen, valid cells and the
sum of valid cell values (micromol per square metre). Only those rows are kept (orbit_stats.csv); no subset is
written to disk. One file per orbit: the reprocessed stream where both exist. Resumable.

Monthly means (revamp_who_parks.py) are the mean of all valid cell values in the month, area minus ring.

Usage: revamp_who_tropomi.py [--workers 1] [--limit N]
"""

from __future__ import annotations

import argparse
import csv
import io
import json
import re
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone
from pathlib import Path
from urllib.parse import quote

sys.path.insert(0, str(Path(__file__).resolve().parent))

import h5py
import numpy as np
import requests
import shapely
from shapely.geometry import shape

import revamp_who_common as C

NO2_COLLECTION = "C2089270961-GES_DISC"
NO2_SHORT = "S5P_L2__NO2____HiR.2"
OPENDAP = "https://opendap.earthdata.nasa.gov/collections/" + NO2_COLLECTION + "/granules/"
OUT = C.RAW / "tropomi"
STATS = OUT / "orbit_stats.csv"
DONE = OUT / "orbits_done.txt"
STRIDE = 8
GUESS = (800, 2800)
RES = 0.005
QA_MIN_RAW = 75                 # qa_value 0.75 (stored as 0-100)
EPOCH = datetime(2010, 1, 1, tzinfo=timezone.utc)
FIELDS = ["file", "orbit", "stream", "processor", "date_utc", "overpass_utc", "park", "kind",
          "cells", "cells_seen", "cells_valid", "sum_valid_umol_m2"]
LOCAL = threading.local()
LOCK = threading.Lock()


def log(msg: str) -> None:
    print(time.strftime("%H:%M:%S"), msg, flush=True)


def session() -> requests.Session:
    s = getattr(LOCAL, "s", None)
    if s is None:
        s = requests.Session()
        s.headers["Authorization"] = f"Bearer {C.env('EARTHDATA_TOKEN')}"
        LOCAL.s = s
    return s


class Fatal(Exception):
    pass


def get(url: str, params: dict | None = None, tries: int = 6) -> bytes:
    for k in range(tries):
        try:
            r = session().get(url, params=params, timeout=300)
        except requests.RequestException as exc:
            log(f"  network {type(exc).__name__}; retry {k + 1}")
            time.sleep(min(120, 5 * 2 ** k))
            continue
        if r.status_code == 200:
            return r.content
        if r.status_code in (401, 403):
            raise Fatal(f"HTTP {r.status_code} (credentials)")
        if r.status_code in (400, 404):
            raise ValueError(f"HTTP {r.status_code}: {r.text[:200]}")
        log(f"  HTTP {r.status_code}; retry {k + 1}")
        time.sleep(min(120, 5 * 2 ** k))
    raise RuntimeError(f"gave up after {tries} tries")


def url_for(fname: str) -> str:
    return OPENDAP + quote(f"{NO2_SHORT}:{fname}", safe="")


def dims(fname: str) -> tuple[int, int]:
    txt = get(url_for(fname) + ".dmr.xml").decode("utf-8", "replace")
    d = dict(re.findall(r'<Dimension name="([^"]+)" size="(\d+)"', txt))
    return int(d["scanline"]), int(d["ground_pixel"])


def coarse(fname: str, s0: int, s1: int, npix: int, box) -> np.ndarray:
    ce = (f"/PRODUCT/latitude[0][{s0}:{STRIDE}:{s1}][0:{STRIDE}:{npix - 1}];"
          f"/PRODUCT/longitude[0][{s0}:{STRIDE}:{s1}][0:{STRIDE}:{npix - 1}]")
    f = h5py.File(io.BytesIO(get(url_for(fname) + ".dap.nc4", {"dap4.ce": ce})), "r")
    lat, lon = f["PRODUCT/latitude"][0], f["PRODUCT/longitude"][0]
    w, s, e, n = box
    return (lat >= s - 0.25) & (lat <= n + 0.25) & (lon >= w - 0.25) & (lon <= e + 0.25)


def cells_for(geom) -> tuple[np.ndarray, np.ndarray]:
    x0, y0, x1, y1 = geom.bounds
    xs = np.arange(np.floor(x0 / RES) * RES + RES / 2, x1, RES)
    ys = np.arange(np.floor(y0 / RES) * RES + RES / 2, y1, RES)
    X, Y = np.meshgrid(xs, ys)
    inside = shapely.contains_xy(geom, X, Y)
    return X[inside], Y[inside]


def load_cells() -> dict:
    gj = json.loads((C.WHO / "parks_outlines.geojson").read_text())
    out = {}
    for f in gj["features"]:
        p = f["properties"]
        if p["kind"] in ("area", "ring"):
            out[(p["park"], p["kind"])] = cells_for(shape(f["geometry"]))
    return out


def reduce_blob(blob: bytes, cells: dict) -> tuple[list[dict], str, str]:
    with h5py.File(io.BytesIO(blob), "r") as f:
        no2 = f["PRODUCT/nitrogendioxide_tropospheric_column"][0].astype("float64")
        qa = f["PRODUCT/qa_value"][0]
        latb = f["PRODUCT/SUPPORT_DATA/GEOLOCATIONS/latitude_bounds"][0].astype("float64")
        lonb = f["PRODUCT/SUPPORT_DATA/GEOLOCATIONS/longitude_bounds"][0].astype("float64")
        dtv = f["PRODUCT/delta_time"]
        dt = dtv[0].astype("float64")
        unit = dtv.attrs["units"]
        unit = unit.decode() if isinstance(unit, bytes) else str(unit)
    ref = datetime.strptime(unit.split("since")[1].strip()[:19], "%Y-%m-%d %H:%M:%S").replace(tzinfo=timezone.utc)
    t0 = (ref - EPOCH).total_seconds()
    no2[no2 > 1e30] = np.nan
    ok = ((qa >= QA_MIN_RAW) & (qa <= 100) & np.isfinite(no2)).ravel()
    val = no2.ravel() * 1e6
    ns, npx = no2.shape
    times = np.repeat(t0 + dt / 1000.0, npx)
    rings = np.stack([lonb.reshape(-1, 4), latb.reshape(-1, 4)], axis=-1)
    good = np.isfinite(rings).all(axis=(1, 2))
    idx = np.nonzero(good)[0]
    tree = shapely.STRtree(shapely.polygons(rings[good]))
    rows, seen_times = [], []
    for (park, kind), (cx, cy) in cells.items():
        pair = tree.query(shapely.points(cx, cy), predicate="within")
        n = len(cx)
        pix = np.full(n, -1)
        order = np.argsort(pair[0], kind="stable")
        pi, qi = pair[0][order], pair[1][order]
        first = np.ones(len(pi), bool)
        first[1:] = pi[1:] != pi[:-1]
        pix[pi[first]] = idx[qi[first]]
        geo = pix >= 0
        v = np.full(n, np.nan)
        v[geo] = np.where(ok[pix[geo]], val[pix[geo]], np.nan)
        good_c = np.isfinite(v)
        if geo.any():
            seen_times.append(float(np.mean(times[pix[geo]])))
        rows.append({"park": park, "kind": kind, "cells": n, "cells_seen": int(geo.sum()),
                     "cells_valid": int(good_c.sum()), "sum_valid_umol_m2": float(np.nansum(v[good_c]))})
    if seen_times:
        when = EPOCH + timedelta(seconds=float(np.mean(seen_times)))
        return rows, when.date().isoformat(), when.strftime("%H:%M")
    return rows, "", ""


def fetch_one(g: dict, box, cells: dict) -> str:
    fname = g["file"]
    nscan, npix = None, 450
    try:
        m = coarse(fname, GUESS[0], GUESS[1], npix, box)
        off = GUESS[0]
        if not m.any():
            raise ValueError("box not in guessed window")
        ii, _ = np.nonzero(m)
        if ii.min() == 0 or off + ii.max() * STRIDE >= GUESS[1] - STRIDE:
            raise ValueError("box touches the edge of the guessed window")
        nscan = GUESS[1] + 1
    except ValueError:
        nscan, npix = dims(fname)
        m = coarse(fname, 0, nscan - 1, npix, box)
        off = 0
    if not m.any():
        return "none"
    ii, jj = np.nonzero(m)
    s0 = max(0, off + ii.min() * STRIDE - STRIDE)
    s1 = min(nscan - 1, off + ii.max() * STRIDE + STRIDE)
    p0 = max(0, jj.min() * STRIDE - STRIDE)
    p1 = min(npix - 1, jj.max() * STRIDE + STRIDE)
    sl = f"[0][{s0}:{s1}][{p0}:{p1}]"
    ce = ";".join([
        f"/PRODUCT/nitrogendioxide_tropospheric_column{sl}",
        f"/PRODUCT/qa_value{sl}",
        f"/PRODUCT/SUPPORT_DATA/GEOLOCATIONS/latitude_bounds{sl}[0:3]",
        f"/PRODUCT/SUPPORT_DATA/GEOLOCATIONS/longitude_bounds{sl}[0:3]",
        f"/PRODUCT/delta_time[0][{s0}:{s1}]",
    ])
    blob = get(url_for(fname) + ".dap.nc4", {"dap4.ce": ce})
    rows, day, hhmm = reduce_blob(blob, cells)
    with LOCK:
        new = not STATS.exists()
        with open(STATS, "a", newline="") as fh:
            w = csv.DictWriter(fh, fieldnames=FIELDS)
            if new:
                w.writeheader()
            for r in rows:
                w.writerow({"file": fname, "orbit": g["orbit"], "stream": g["stream"], "processor": g["processor"],
                            "date_utc": day, "overpass_utc": hhmm, **r})
    return f"ok {len(blob) // 1024} KB"


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--workers", type=int, default=1)
    ap.add_argument("--limit", type=int, default=0)
    a = ap.parse_args()
    lst = json.loads((OUT / "cmr_granules.json").read_text())
    box = lst["box_wsen"]
    best: dict[int, dict] = {}
    for g in lst["granules"]:
        cur = best.get(g["orbit"])
        if cur is None or (g["stream"] == "RPRO" and cur["stream"] != "RPRO"):
            best[g["orbit"]] = g
    done = set(DONE.read_text().split()) if DONE.exists() else set()
    todo = [g for g in sorted(best.values(), key=lambda g: g["start"]) if g["file"] not in done]
    if a.limit:
        todo = todo[: a.limit]
    cells = load_cells()
    log(f"{len(todo)} orbits to do ({len(done)} done); cells: " +
        ", ".join(f"{k[0]}/{k[1]} {len(v[0])}" for k, v in cells.items()))
    counts = {"ok": 0, "none": 0, "err": 0}
    t0 = time.time()

    def job(g):
        try:
            t = time.time()
            res = fetch_one(g, box, cells)
            with LOCK:
                with open(DONE, "a") as fh:
                    fh.write(g["file"] + "\n")
            return res, time.time() - t
        except Fatal:
            raise
        except Exception as exc:
            log(f"  ERROR {g['file']}: {type(exc).__name__} {str(exc)[:160]}")
            return "err", 0.0

    with ThreadPoolExecutor(max_workers=a.workers) as ex:
        for i, (res, dt) in enumerate(ex.map(job, todo), 1):
            counts["ok" if res.startswith("ok") else res] += 1
            if a.limit or i % 50 == 0 or i == len(todo):
                rate = i / max(1e-9, time.time() - t0) * 3600
                log(f"{i}/{len(todo)} {counts} last {res} {dt:.1f}s ~{rate:.0f}/h")
    log(f"finished {counts}")


if __name__ == "__main__":
    main()
