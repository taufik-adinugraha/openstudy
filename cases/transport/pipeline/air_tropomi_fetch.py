"""Fetch small subsets of TROPOMI L2 NO2 granules (GES DISC Cloud OPeNDAP).

For each granule in data/raw/air/cmr_granules.json inside the date range:
  1. a coarse request (every 8th scanline and pixel of latitude/longitude) finds
     where the subset box lies in the swath;
  2. a second request takes only that hyperslab of the tropospheric column,
     qa_value, centre and corner coordinates and scanline times.
The result (~150 KB) is written to data/raw/air/tropomi/<year>/<granule>.nc4.
Whole orbits are never downloaded. Resumable: existing files are skipped.

Usage: air_tropomi_fetch.py --start 2018-12-11 --end 2026-10-22 --workers 2
"""

from __future__ import annotations

import argparse
import io
import json
import os
import re
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from urllib.parse import quote

import h5py
import numpy as np
import requests

import air_common as C

C.load_env()
TOKEN = os.environ.get("EARTHDATA_TOKEN", "")
OUT = C.RAW / "tropomi"
LOCAL = threading.local()
STRIDE = 8
GUESS = (900, 2600)          # scanline window tried before reading the file's dimensions


def log(msg: str) -> None:
    print(time.strftime("%H:%M:%S"), msg, flush=True)


def session() -> requests.Session:
    s = getattr(LOCAL, "s", None)
    if s is None:
        s = requests.Session()
        s.headers["Authorization"] = f"Bearer {TOKEN}"
        LOCAL.s = s
    return s


def url_for(fname: str) -> str:
    return C.OPENDAP + quote(f"{C.NO2_SHORT}:{fname}", safe="")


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
        if r.status_code == 400 or r.status_code == 404:
            raise ValueError(f"HTTP {r.status_code}: {r.text[:200]}")
        log(f"  HTTP {r.status_code}; retry {k + 1}")
        time.sleep(min(120, 5 * 2 ** k))
    raise RuntimeError(f"gave up after {tries} tries")


def dims(fname: str) -> tuple[int, int]:
    txt = get(url_for(fname) + ".dmr.xml").decode("utf-8", "replace")
    d = dict(re.findall(r'<Dimension name="([^"]+)" size="(\d+)"', txt))
    return int(d["scanline"]), int(d["ground_pixel"])


def coarse(fname: str, s0: int, s1: int, npix: int):
    ce = (f"/PRODUCT/latitude[0][{s0}:{STRIDE}:{s1}][0:{STRIDE}:{npix - 1}];"
          f"/PRODUCT/longitude[0][{s0}:{STRIDE}:{s1}][0:{STRIDE}:{npix - 1}]")
    f = h5py.File(io.BytesIO(get(url_for(fname) + ".dap.nc4", {"dap4.ce": ce})), "r")
    lat = f["PRODUCT/latitude"][0]
    lon = f["PRODUCT/longitude"][0]
    w, s, e, n = C.SUBSET_BOX
    m = (lat >= s - 0.25) & (lat <= n + 0.25) & (lon >= w - 0.25) & (lon <= e + 0.25)
    return m


def fetch_one(g: dict) -> str:
    fname = g["file"]
    year = g["start"][:4]
    dest = OUT / year / (fname[:-3] + ".nc4")
    none = OUT / year / (fname[:-3] + ".none")
    if dest.exists() or none.exists():
        return "skip"
    C.wait_for_transfer_slot()
    dest.parent.mkdir(parents=True, exist_ok=True)
    nscan, npix = None, 450
    try:
        m = coarse(fname, GUESS[0], GUESS[1], npix)
        off = GUESS[0]
        if not m.any():
            raise ValueError("box not in guessed window")
        ii, _ = np.nonzero(m)
        if ii.min() == 0 or off + ii.max() * STRIDE >= GUESS[1] - STRIDE:
            raise ValueError("box touches the edge of the guessed window")
        # The guessed request succeeded, so the file has more than GUESS[1]
        # scanlines and every index used below lies inside it.
        nscan = GUESS[1] + 1
    except ValueError:
        nscan, npix = dims(fname)
        m = coarse(fname, 0, nscan - 1, npix)
        off = 0
    if not m.any():
        none.write_text(json.dumps({"file": fname, "reason": "no pixel within the subset box"}))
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
        f"/PRODUCT/latitude{sl}",
        f"/PRODUCT/longitude{sl}",
        f"/PRODUCT/SUPPORT_DATA/GEOLOCATIONS/latitude_bounds{sl}[0:3]",
        f"/PRODUCT/SUPPORT_DATA/GEOLOCATIONS/longitude_bounds{sl}[0:3]",
        f"/PRODUCT/delta_time[0][{s0}:{s1}]",
        "/PRODUCT/time",
    ])
    blob = get(url_for(fname) + ".dap.nc4", {"dap4.ce": ce})
    # sanity: readable and holds the column
    with h5py.File(io.BytesIO(blob), "r") as f:
        _ = f["PRODUCT/nitrogendioxide_tropospheric_column"].shape
    tmp = dest.with_suffix(".part")
    tmp.write_bytes(blob)
    tmp.rename(dest)
    (dest.with_suffix(".json")).write_text(json.dumps(
        {"file": fname, "scan": [int(s0), int(s1)], "pix": [int(p0), int(p1)], "bytes": len(blob)}))
    return "ok"


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--start", default="2018-12-11")
    ap.add_argument("--end", default="2026-12-31")
    ap.add_argument("--workers", type=int, default=2)
    a = ap.parse_args()
    if not TOKEN:
        sys.exit("EARTHDATA_TOKEN missing")
    rows = json.loads((C.RAW / "cmr_granules.json").read_text())["granules"]
    lo, hi = a.start.replace("-", ""), a.end.replace("-", "")
    rows = [g for g in rows if lo <= g["start"][:8] <= hi]
    # One file per orbit: prefer the reprocessed stream where both exist.
    best: dict[int, dict] = {}
    for g in rows:
        cur = best.get(g["orbit"])
        if cur is None or (g["stream"] == "RPRO" and cur["stream"] != "RPRO"):
            best[g["orbit"]] = g
    todo = sorted(best.values(), key=lambda g: g["start"])
    log(f"{len(todo)} granules from {lo} to {hi} ({len(rows) - len(todo)} duplicates by orbit dropped)")
    done = {"ok": 0, "skip": 0, "none": 0, "err": 0}
    t0 = time.time()

    def job(g):
        try:
            return fetch_one(g)
        except Fatal:
            raise
        except Exception as exc:          # one bad granule must not stop the run
            log(f"  ERROR {g['file']}: {type(exc).__name__} {str(exc)[:160]}")
            return "err"

    with ThreadPoolExecutor(max_workers=a.workers) as ex:
        for i, res in enumerate(ex.map(job, todo), 1):
            done[res] += 1
            if i % 25 == 0 or i == len(todo):
                rate = (done["ok"] + done["none"]) / max(1e-9, time.time() - t0) * 3600
                log(f"{i}/{len(todo)} {done} ~{rate:.0f}/h")
    log(f"finished {done}")


if __name__ == "__main__":
    main()
