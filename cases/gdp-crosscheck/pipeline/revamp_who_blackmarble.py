"""M-14: yearly night-light radiance summed over each nickel park's area (NASA Black Marble VNP46A4, 2012-2025).

Tiles h30v08 and h30v09 (120-130 E, 10 N to 10 S), collection 5200 (VNP46A4 v002), through LAADS with the Earthdata
token. One file at a time: download, reduce, delete. Layer: AllAngle_Composite_Snow_Free (nW cm-2 sr-1, the product's
standard annual composite), fill values excluded. Sum over the 15-arc-second pixels whose centres lie inside the
park's area (OSM outline + 5 km, fixed by revamp_who_parks_osm.py). The quality layer is counted, not used to filter
(the spec names no quality rule).

Writes data/revamp/raw/who/blackmarble/bm_stats.csv (one row per year, tile and park) and deletes every tile.
"""

from __future__ import annotations

import csv
import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import h5py
import numpy as np
import requests
import shapely
from shapely.geometry import shape

import revamp_who_common as C

LAADS = "https://ladsweb.modaps.eosdis.nasa.gov/archive/allData/5200/VNP46A4"
TILES = ("h30v08", "h30v09")
YEARS = range(2012, 2026)
OUT = C.RAW / "blackmarble"
STATS = OUT / "bm_stats.csv"
LAYER = "AllAngle_Composite_Snow_Free"
FIELDS = ["year", "tile", "file", "park", "pixels", "pixels_valid", "pixels_fill", "radiance_sum_nw_cm2_sr",
          "q0_good", "q1_poor", "q2_gapfilled", "q_other"]


def session() -> requests.Session:
    s = requests.Session()
    s.headers["Authorization"] = f"Bearer {C.env('EARTHDATA_TOKEN')}"
    return s


def listing(s: requests.Session, year: int) -> list[dict]:
    r = s.get(f"{LAADS}/{year}/001.json", timeout=120)
    r.raise_for_status()
    j = r.json()
    return j.get("content", j) if isinstance(j, dict) else j


def download(s: requests.Session, url: str, dest: Path, size: int) -> None:
    tmp = dest.with_suffix(".part")
    for k in range(5):
        try:
            with s.get(url, stream=True, timeout=600) as r:
                r.raise_for_status()
                with open(tmp, "wb") as fh:
                    for chunk in r.iter_content(1 << 20):
                        fh.write(chunk)
            if size and tmp.stat().st_size != size:
                raise IOError(f"size {tmp.stat().st_size} != {size}")
            tmp.rename(dest)
            return
        except (requests.RequestException, IOError) as exc:
            print(f"  retry {k + 1}: {type(exc).__name__} {str(exc)[:100]}", flush=True)
            time.sleep(10 * (k + 1))
    raise RuntimeError(f"download failed: {url}")


def find(h5: h5py.File, name: str):
    hit = []
    h5.visititems(lambda n, o: hit.append(n) if isinstance(o, h5py.Dataset) and n.split("/")[-1] == name else None)
    return h5[hit[0]] if hit else None


def reduce_tile(path: Path, areas: dict) -> list[dict]:
    with h5py.File(path, "r") as h5:
        ds = find(h5, LAYER)
        rad = ds[...].astype("float64")
        attrs = {k: ds.attrs[k] for k in ds.attrs}
        fill = float(np.ravel(attrs.get("_FillValue", [65535]))[0])
        scale = float(np.ravel(attrs.get("scale_factor", [0.1]))[0])
        offset = float(np.ravel(attrs.get("add_offset", [0.0]))[0])
        q = find(h5, LAYER + "_Quality")
        qual = q[...] if q is not None else None
        lat = find(h5, "lat")[...].astype("float64")
        lon = find(h5, "lon")[...].astype("float64")
    raw = rad
    valid = raw != fill
    val = raw * scale + offset
    rows = []
    LON, LAT = np.meshgrid(lon, lat)
    for park, geom in areas.items():
        x0, y0, x1, y1 = geom.bounds
        jj = np.nonzero((lon >= x0 - 0.01) & (lon <= x1 + 0.01))[0]
        ii = np.nonzero((lat >= y0 - 0.01) & (lat <= y1 + 0.01))[0]
        if len(ii) == 0 or len(jj) == 0:
            continue
        sl = (slice(ii.min(), ii.max() + 1), slice(jj.min(), jj.max() + 1))
        inside = shapely.contains_xy(geom, LON[sl], LAT[sl])
        if not inside.any():
            continue
        v, ok = val[sl][inside], valid[sl][inside]
        qq = qual[sl][inside] if qual is not None else np.zeros(inside.sum(), int)
        rows.append({"park": park, "pixels": int(inside.sum()), "pixels_valid": int(ok.sum()),
                     "pixels_fill": int((~ok).sum()), "radiance_sum_nw_cm2_sr": float(v[ok].sum()),
                     "q0_good": int((qq == 0).sum()), "q1_poor": int((qq == 1).sum()), "q2_gapfilled": int((qq == 2).sum()),
                     "q_other": int(((qq > 2)).sum())})
    return rows


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    gj = json.loads((C.WHO / "parks_outlines.geojson").read_text())
    areas = {f["properties"]["park"]: shape(f["geometry"]) for f in gj["features"] if f["properties"]["kind"] == "area"}
    done = set()
    if STATS.exists():
        done = {(int(r["year"]), r["tile"]) for r in csv.DictReader(open(STATS))}
    s = session()
    for year in YEARS:
        items = listing(s, year)
        for tile in TILES:
            if (year, tile) in done:
                continue
            it = [x for x in items if f".{tile}." in x["name"]]
            if not it:
                print(year, tile, "NOT LISTED", flush=True)
                continue
            name, size = it[0]["name"], int(it[0].get("size") or 0)
            dest = OUT / name
            t0 = time.time()
            if not dest.exists():
                download(s, f"{LAADS}/{year}/001/{name}", dest, size)
            rows = reduce_tile(dest, areas)
            new = not STATS.exists()
            with open(STATS, "a", newline="") as fh:
                w = csv.DictWriter(fh, fieldnames=FIELDS)
                if new:
                    w.writeheader()
                if not rows:
                    w.writerow({"year": year, "tile": tile, "file": name, "park": ""})
                for r in rows:
                    w.writerow({"year": year, "tile": tile, "file": name, **r})
            dest.unlink()
            print(f"{year} {tile} {name} {size/1e6:.0f} MB, {len(rows)} park(s), {time.time()-t0:.0f}s; deleted", flush=True)


if __name__ == "__main__":
    main()
