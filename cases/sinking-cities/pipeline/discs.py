"""Reference-disc check (orchestrator decision 5; builder decision B1), run BEFORE any processing.

Every named disc of every site is checked against Impact Observatory 2020 land cover (10 m) and GEDTM30
terrain (30 m) only. No velocity, coherence or interferogram is read. Writes data/discs.json.

    python discs.py                 # check every named disc
    python discs.py --scan SITE     # candidate discs from land cover and terrain (for a failed disc or
                                    # for a site with none named); proposals only, nothing is committed
"""

from __future__ import annotations

import argparse
import math
import sys

import numpy as np
import rasterio
from pyproj import Transformer
from rasterio.warp import transform_bounds
from rasterio.windows import from_bounds

import config
from common import GEDTM30, GEDTM30_SCALE, cell_index, disc_centres, io_tile, utcnow, write_json

OUT = config.DATA / "discs.json"
STABLE_CLASSES = (2, 7, 8, 11)            # B1: trees, built area, bare ground, rangeland
FARM = tuple(config.FARMLAND_CLASSES.values())
IO_NAMES = {0: "nodata", 1: "water", 2: "trees", 4: "flooded_vegetation", 5: "crops", 7: "built", 8: "bare",
            9: "snow_ice", 10: "clouds", 11: "rangeland"}
SLOPE_MAX = 20.0
HEIGHT_MIN = 0.0
HIGH_WORDS = ("hill", "upland", "ridge", "rim", "terrace", "foothill", "nui", "hon ")


def _io_cells(lon0: float, lat0: float, half_deg: float, year: int = 2020):
    """10 m IO pixels around a point -> dict cell -> class counts (length 12)."""
    path = io_tile(lon0, lat0, year)
    with rasterio.open(path) as ds:
        b = transform_bounds("EPSG:4326", ds.crs, lon0 - half_deg, lat0 - half_deg, lon0 + half_deg,
                             lat0 + half_deg, densify_pts=21)
        win = from_bounds(*b, transform=ds.transform).round_offsets().round_lengths()
        arr = ds.read(1, window=win)
        tr = ds.window_transform(win)
        crs = ds.crs
    rows, cols = np.indices(arr.shape)
    xs = tr.c + (cols + 0.5) * tr.a
    ys = tr.f + (rows + 0.5) * tr.e
    lon, lat = Transformer.from_crs(crs, "EPSG:4326", always_xy=True).transform(xs.ravel(), ys.ravel())
    return np.asarray(lon), np.asarray(lat), arr.ravel(), path


def _dem_cells(lon0: float, lat0: float, half_deg: float):
    with rasterio.open(GEDTM30) as ds:
        win = from_bounds(lon0 - half_deg, lat0 - half_deg, lon0 + half_deg, lat0 + half_deg,
                          transform=ds.transform).round_offsets().round_lengths()
        raw = ds.read(1, window=win).astype("float64")
        tr = ds.window_transform(win)
    raw[raw > 1e30] = np.nan
    h = raw * GEDTM30_SCALE
    dy = abs(tr.e) * 110574.0
    dx = tr.a * 111320.0 * math.cos(math.radians(lat0))
    gy, gx = np.gradient(h, dy, dx)
    slope = np.degrees(np.arctan(np.hypot(gx, gy)))
    rows, cols = np.indices(h.shape)
    lon = tr.c + (cols + 0.5) * tr.a
    lat = tr.f + (rows + 0.5) * tr.e
    return lon.ravel(), lat.ravel(), h.ravel(), slope.ravel()


def _hav_km(lon, lat, lon0, lat0):
    lon, lat = np.radians(lon), np.radians(lat)
    lo0, la0 = math.radians(lon0), math.radians(lat0)
    a = np.sin((lat - la0) / 2) ** 2 + math.cos(la0) * np.cos(lat) * np.sin((lon - lo0) / 2) ** 2
    return 2 * 6371.0 * np.arcsin(np.sqrt(a))


def check_disc(lon0: float, lat0: float, name: str) -> dict:
    g = config.GRID_DEG
    r = config.REF_DISC_KM
    half = 0.014
    # disc cells: global grid cells whose centres lie within r km
    ix0, iy0 = cell_index(lon0, lat0)
    span = int(math.ceil(half / g))
    gx, gy = np.meshgrid(np.arange(ix0 - span, ix0 + span + 1), np.arange(iy0 - span, iy0 + span + 1))
    cx, cy = (gx + 0.5) * g, (gy + 0.5) * g
    inside = _hav_km(cx, cy, lon0, lat0) <= r
    cells = set(zip(gx[inside].tolist(), gy[inside].tolist()))
    n_cells = len(cells)

    lon, lat, cls, io_path = _io_cells(lon0, lat0, half)
    pix_in = _hav_km(lon, lat, lon0, lat0) <= r
    pix_share = {IO_NAMES.get(int(k), str(k)): round(float(np.mean(cls[pix_in] == k)), 4)
                 for k in np.unique(cls[pix_in])}
    ix, iy = cell_index(lon, lat)
    counts: dict = {}
    for a, b_, c in zip(ix.tolist(), iy.tolist(), cls.tolist()):
        if (a, b_) in cells:
            counts.setdefault((a, b_), np.zeros(12, dtype=np.int64))[c] += 1
    cell_cls = {k: int(np.argmax(v)) for k, v in counts.items()}   # argmax: ties go to the lower code

    dlon, dlat, h, sl = _dem_cells(lon0, lat0, half)
    dix, diy = cell_index(dlon, dlat)
    hv: dict = {}
    for a, b_, hh, ss in zip(dix.tolist(), diy.tolist(), h.tolist(), sl.tolist()):
        if (a, b_) in cells and np.isfinite(hh):
            hv.setdefault((a, b_), ([], []))
            hv[(a, b_)][0].append(hh)
            hv[(a, b_)][1].append(ss)
    cell_h = {k: float(np.median(v[0])) for k, v in hv.items()}
    cell_s = {k: float(np.median(v[1])) for k, v in hv.items()}

    farm = sum(1 for k in cells if cell_cls.get(k, 0) in FARM)
    stable = [k for k in cells if cell_cls.get(k, 0) in STABLE_CLASSES and cell_h.get(k, -1e9) >= HEIGHT_MIN
              and cell_s.get(k, 99.0) < SLOPE_MAX]
    cls_counts = {}
    for k in cells:
        nm = IO_NAMES.get(cell_cls.get(k, 0), "?")
        cls_counts[nm] = cls_counts.get(nm, 0) + 1
    hs = np.array([cell_h[k] for k in cells if k in cell_h])
    ss = np.array([cell_s[k] for k in cells if k in cell_s])
    farm_share = farm / n_cells if n_cells else 1.0
    fail = []
    if farm_share > 0.5:
        fail.append(f"water/flooded vegetation/crops majority ({farm} of {n_cells} cells)")
    if len(stable) < config.REF_MIN_CELLS:
        fail.append(f"{len(stable)} stable cells < REF_MIN_CELLS {config.REF_MIN_CELLS}")
    med_h = float(np.median(hs)) if hs.size else None
    relief = float(np.percentile(hs, 90) - np.percentile(hs, 10)) if hs.size else None
    high_named = any(w in name.lower() for w in HIGH_WORDS)
    flag = bool(high_named and med_h is not None and relief is not None and relief < 10 and med_h < 10)
    return {
        "name": name, "lon": lon0, "lat": lat0, "n_cells": n_cells, "stable_cells": len(stable),
        "farmland_cells": farm, "farmland_share": round(farm_share, 4), "cell_classes": cls_counts,
        "pixel_class_share": pix_share,
        "height_median_m": None if med_h is None else round(med_h, 1),
        "height_p10_m": None if not hs.size else round(float(np.percentile(hs, 10)), 1),
        "height_p90_m": None if not hs.size else round(float(np.percentile(hs, 90)), 1),
        "height_max_m": None if not hs.size else round(float(hs.max()), 1),
        "relief_p90_p10_m": None if relief is None else round(relief, 1),
        "slope_median_deg": None if not ss.size else round(float(np.median(ss)), 1),
        "cells_slope_ge_20": int(np.sum(ss >= SLOPE_MAX)) if ss.size else 0,
        "high_ground_flag": flag,
        "status": "fail" if fail else "pass", "fail_reasons": fail, "io_tile": io_path,
    }


def check_all() -> dict:
    out = {"written": utcnow(), "rule": "decisions.B1", "sources": {
        "land_cover": "Impact Observatory annual LULC v02, 2020, 10 m, s3://io-10m-annual-lulc (CC BY 4.0)",
        "terrain": "GEDTM30 v1.2, 30 m, doi:10.5281/zenodo.18887460, " + GEDTM30.replace("/vsicurl/", "") +
                   " (CC BY 4.0)"},
        "sites": {}}
    for key, site in config.SITES.items():
        rec = {"phase": site["phase"], "discs": [], "require_site": "ok",
               "amended": [a["date"] for a in getattr(config, "AMENDMENTS", []) if a["site"] == key
                           and a["field"] == "reference"] or None}
        try:
            config.require_site(key)
        except SystemExit as e:
            rec["require_site"] = str(e)
        for i, (kind, name, lon, lat) in enumerate(disc_centres(key)):
            print(f"[discs] {key} R{i + 1} {kind} {name} ({lon}, {lat})", flush=True)
            r = check_disc(lon, lat, name)
            r.update({"id": f"R{i + 1}", "kind": kind})
            rec["discs"].append(r)
            print(f"   -> {r['status']} stable={r['stable_cells']}/{r['n_cells']} farm={r['farmland_share']} "
                  f"h={r['height_median_m']} relief={r['relief_p90_p10_m']} slope={r['slope_median_deg']} "
                  f"classes={r['cell_classes']} {r['fail_reasons']}", flush=True)
        rec["failed"] = [d["id"] for d in rec["discs"] if d["status"] == "fail"]
        out["sites"][key] = rec
    write_json(OUT, out)
    return out


def scan(key: str, region: tuple[float, float, float, float], step: float = 0.005, top: int = 12,
         min_h: float | None = None) -> list[dict]:
    """Candidate disc centres on a lattice inside region, scored by B1 with a cheap cell raster.
    Land cover and terrain only. Returns the best candidates that also meet the spacing rules."""
    from osgeo import gdal
    g = config.GRID_DEG
    w, s, e, n = region
    W, S, E, N = w - 0.012, s - 0.012, e + 0.012, n + 0.012
    W, S = math.floor(W / g) * g, math.floor(S / g) * g
    E, N = math.ceil(E / g) * g, math.ceil(N / g) * g
    nx, ny = int(round((E - W) / g)), int(round((N - S) / g))
    tiles = sorted({io_tile(x, y, 2020) for x in (W, E) for y in (S, N)})
    vrt = gdal.BuildVRT("/vsimem/io.vrt", tiles) if len(tiles) > 1 else None
    src = "/vsimem/io.vrt" if vrt else tiles[0]
    lc = gdal.Warp("/vsimem/lc.tif", src, dstSRS="EPSG:4326", outputBounds=(W, S, E, N), width=nx, height=ny,
                   resampleAlg="mode", dstNodata=0).ReadAsArray()
    dem = gdal.Warp("/vsimem/dem.tif", GEDTM30, outputBounds=(W, S, E, N), xRes=1 / 3600, yRes=1 / 3600,
                    resampleAlg="near")
    h30 = dem.ReadAsArray().astype("float64")
    h30[h30 > 1e30] = np.nan
    h30 *= GEDTM30_SCALE
    lat_c = (S + N) / 2
    gy, gx = np.gradient(h30, 30.715, 30.887 * math.cos(math.radians(lat_c)))
    sl30 = np.degrees(np.arctan(np.hypot(gx, gy)))
    r30, c30 = np.indices(h30.shape)
    ci = np.minimum((c30 * (1 / 3600) / g).astype(int), nx - 1)
    ri = np.minimum((r30 * (1 / 3600) / g).astype(int), ny - 1)
    hc = np.full((ny, nx), np.nan)
    sc = np.full((ny, nx), np.nan)
    import pandas as pd
    df = pd.DataFrame({"r": ri.ravel(), "c": ci.ravel(), "h": h30.ravel(), "s": sl30.ravel()}).dropna()
    med = df.groupby(["r", "c"]).median()
    hc[med.index.get_level_values(0), med.index.get_level_values(1)] = med.h.values
    sc[med.index.get_level_values(0), med.index.get_level_values(1)] = med.s.values
    stable = np.isin(lc, STABLE_CLASSES) & (np.nan_to_num(hc, nan=-1e9) >= HEIGHT_MIN) & (np.nan_to_num(sc, nan=99) < SLOPE_MAX)
    farm = np.isin(lc, FARM)
    from scipy.ndimage import convolve
    ry = config.REF_DISC_KM / 110.574 / g
    rx = config.REF_DISC_KM / (111.320 * math.cos(math.radians(lat_c))) / g
    yy, xx = np.mgrid[-int(ry) - 1:int(ry) + 2, -int(rx) - 1:int(rx) + 2]
    ker = ((yy / ry) ** 2 + (xx / rx) ** 2 <= 1).astype(float)
    n_st = convolve(stable.astype(float), ker, mode="constant")
    n_fa = convolve(farm.astype(float), ker, mode="constant")
    n_all = ker.sum()
    hmean = convolve(np.nan_to_num(hc), ker, mode="constant") / n_all
    site = config.SITES[key]
    usable = [st for st, gg in site["gnss"].items() if gg["role"] in ("validate", "beside_only", "monument_risk")]
    existing = [(lon, lat) for kind, _, lon, lat in disc_centres(key)] if site["reference"] else []
    cands = []
    for lat in np.arange(s, n + 1e-9, step):
        for lon in np.arange(w, e + 1e-9, step):
            c = int((lon - W) / g)
            r_ = int((N - lat) / g)
            if not (0 <= r_ < ny and 0 <= c < nx):
                continue
            if n_st[r_, c] < config.REF_MIN_CELLS or n_fa[r_, c] / n_all > 0.5:
                continue
            if min_h is not None and hmean[r_, c] < min_h:
                continue
            if any(config._km((lon, lat), config.GNSS_COORDS[st]) < config.DISC_MIN_STATION_KM for st in usable):
                continue
            cands.append({"lon": round(float(lon), 3), "lat": round(float(lat), 3),
                          "stable_cells_est": int(n_st[r_, c]), "farm_share_est": round(float(n_fa[r_, c] / n_all), 3),
                          "height_mean_m": round(float(hmean[r_, c]), 1),
                          "dist_bbox_km": round(_dist_bbox((lon, lat), site["bbox"]), 1)})
    return cands


def _dist_bbox(p, bbox):
    w, s, e, n = bbox
    q = (min(max(p[0], w), e), min(max(p[1], s), n))
    return config._km(p, q)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--scan")
    ap.add_argument("--region", type=float, nargs=4)
    ap.add_argument("--min-h", type=float)
    a = ap.parse_args()
    if a.scan:
        import json
        cs = scan(a.scan, tuple(a.region), min_h=a.min_h)
        cs.sort(key=lambda d: (-d["height_mean_m"], -d["stable_cells_est"]))
        print(json.dumps(cs[:60], indent=0))
        print(f"{len(cs)} candidates", file=sys.stderr)
    else:
        check_all()
