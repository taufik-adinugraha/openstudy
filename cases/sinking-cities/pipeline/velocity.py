"""HISTORY velocity fields (decision B5): per-cell fit on the referenced displacement series, mapped onto the
analysis grid. Writes files and a coverage share only; no check is scored and nothing is compared.

    python velocity.py licsbas SITE TRACK

Outputs data/velocity/<site>_<track>_history_{los,vert1,valid,ndates}.tif on the analysis grid of the site's
clip, and updates data/velocity_coverage.json["<site>/<track>"].
"""

from __future__ import annotations

import datetime as dt
import json
import math
import sys

import h5py
import numpy as np
from osgeo import gdal, ogr, osr

import config
from common import clip_box, disc_centres, utcnow, write_json

gdal.UseExceptions()
VEL = config.DATA / "velocity"
COV = config.DATA / "velocity_coverage.json"
G = config.GRID_DEG


def decyear(d: dt.date) -> float:
    y0 = dt.date(d.year, 1, 1)
    return d.year + ((d - y0).days + 0.5) / (dt.date(d.year + 1, 1, 1) - y0).days


def land_mask(lon: np.ndarray, lat: np.ndarray) -> np.ndarray:
    """True where a cell centre lies on Natural Earth 10 m land (rasterised on the given regular grid)."""
    ny, nx = lat.size, lon.size
    dlon, dlat = lon[1] - lon[0], lat[1] - lat[0]
    ds = gdal.GetDriverByName("MEM").Create("", nx, ny, 1, gdal.GDT_Byte)
    ds.SetGeoTransform((lon[0] - dlon / 2, dlon, 0, lat[0] - dlat / 2, 0, dlat))
    srs = osr.SpatialReference()
    srs.ImportFromEPSG(4326)
    ds.SetProjection(srs.ExportToWkt())
    src = ogr.Open(f"/vsizip/{config.DATA / 'static' / 'natural_earth' / 'ne_10m_land.zip'}/ne_10m_land.shp")
    gdal.RasterizeLayer(ds, [1], src.GetLayer(0), burn_values=[1])
    return ds.ReadAsArray().astype(bool)


def fit_rates(t: np.ndarray, Y: np.ndarray, min_dates: int) -> tuple[np.ndarray, np.ndarray]:
    """Least squares of c + v t + annual + semi-annual per column of Y (dates x cells); NaNs allowed."""
    Gm = np.column_stack([np.ones_like(t), t - t[0], np.cos(2 * np.pi * t), np.sin(2 * np.pi * t),
                          np.cos(4 * np.pi * t), np.sin(4 * np.pi * t)])
    ok = np.isfinite(Y)
    nd = ok.sum(0)
    v = np.full(Y.shape[1], np.nan, np.float32)
    full = nd == t.size
    if full.any():
        v[full] = (np.linalg.pinv(Gm) @ Y[:, full])[1]
    for j in np.where(~full & (nd >= min_dates))[0]:
        k = ok[:, j]
        v[j] = np.linalg.lstsq(Gm[k], Y[k, j], rcond=None)[0][1]
    return v, nd


def reference(site: str, lon: np.ndarray, lat: np.ndarray, valid: np.ndarray, U: np.ndarray,
              t: np.ndarray, window: tuple) -> dict:
    """REFERENCE_RULE: the first area with >= REF_MIN_CELLS valid cells; returns cell mask, target series."""
    LON, LAT = np.meshgrid(lon, lat)
    tried = []
    for i, (kind, name, clon, clat) in enumerate(disc_centres(site)):
        la0, lo0 = math.radians(clat), math.radians(clon)
        a = (np.sin((np.radians(LAT) - la0) / 2) ** 2 + math.cos(la0) * np.cos(np.radians(LAT))
             * np.sin((np.radians(LON) - lo0) / 2) ** 2)
        inside = 2 * 6371.0 * np.arcsin(np.sqrt(a)) <= config.REF_DISC_KM
        cells = inside & valid
        rec = {"id": f"R{i + 1}", "kind": kind, "name": name, "valid_cells": int(cells.sum())}
        tried.append(rec)
        if cells.sum() < config.REF_MIN_CELLS:
            continue
        A_los = 0.0
        if kind == "tie":
            import gnss_rate
            gr = gnss_rate.rate(name, *window)
            rec["gnss"] = gr
            if not gr["usable"]:
                rec["dropped"] = "tie station does not cover the window"
                continue
            rec["u_median"] = float(np.nanmedian(U[cells]))
            A_los = gr["vu_mm"] * rec["u_median"]
        rec["A_los_mm_per_yr"] = A_los
        return {"primary": rec, "tried": tried, "cells": cells, "target": A_los * (t - t[0])}
    return {"primary": None, "tried": tried, "cells": None, "target": None}


def to_analysis_grid(site: str, lon: np.ndarray, lat: np.ndarray, arrays: dict) -> tuple:
    """Assign each native pixel to the analysis cell holding its centre (native spacing 0.001 deg)."""
    w, s, e, n = clip_box(site)
    nx, ny = int(round((e - w) / G)), int(round((n - s) / G))
    ix = np.floor((lon - w) / G + 1e-9).astype(int)
    iy = np.floor((n - lat) / G + 1e-9).astype(int)
    out = {}
    for k, a in arrays.items():
        o = np.full((ny, nx), np.nan, np.float32)
        okx = (ix >= 0) & (ix < nx)
        oky = (iy >= 0) & (iy < ny)
        sub = a[np.ix_(oky, okx)]
        o[np.ix_(iy[oky], ix[okx])] = sub
        out[k] = o
    return out, (w, G, 0.0, n, 0.0, -G)


def write_tif(path, arr, gt) -> None:
    ds = gdal.GetDriverByName("GTiff").Create(str(path), arr.shape[1], arr.shape[0], 1, gdal.GDT_Float32,
                                              ["COMPRESS=DEFLATE", "PREDICTOR=3", "TILED=YES"])
    ds.SetGeoTransform(gt)
    srs = osr.SpatialReference()
    srs.ImportFromEPSG(4326)
    ds.SetProjection(srs.ExportToWkt())
    ds.GetRasterBand(1).WriteArray(arr)
    ds.GetRasterBand(1).SetNoDataValue(float("nan"))
    ds = None


def built_share(site: str, valid_grid: np.ndarray, gt: tuple) -> dict:
    """Share of the site's built-up land cells (GHSL 2020 >= BUILT_MIN_FRAC) holding a valid rate."""
    ny, nx = valid_grid.shape
    w, n = gt[0], gt[3]
    e, s = w + nx * G, n - ny * G
    src = str(config.DATA / "static" / "ghsl_built_s_2020_3ss" / f"{site}.tif")
    frac = gdal.Warp("", src, format="MEM", outputBounds=(w, s, e, n), width=nx, height=ny,
                     resampleAlg="average").ReadAsArray().astype(float)
    # GHSL values are m2 of built surface per 3-arcsec cell; area-weighted average, divided by the cell area
    lat_c = n - (np.arange(ny) + 0.5) * G
    cell3 = (3 / 3600 * 111320.0) * (3 / 3600 * 110574.0) * np.cos(np.radians(lat_c))[:, None]
    frac = frac / cell3
    lon_c = w + (np.arange(nx) + 0.5) * G
    land = land_mask(lon_c, lat_c)
    bw, bs, be, bn = config.SITES[site]["bbox"]
    inbox = (lon_c[None, :] >= bw) & (lon_c[None, :] <= be) & (lat_c[:, None] >= bs) & (lat_c[:, None] <= bn)
    built = (frac >= config.BUILT_MIN_FRAC) & land & inbox
    site_land = land & inbox
    v = np.isfinite(valid_grid) & (valid_grid > 0)
    return {"built_cells": int(built.sum()), "built_valid": int((built & v).sum()),
            "built_valid_share": round(float((built & v).sum() / built.sum()), 4) if built.sum() else None,
            "land_cells": int(site_land.sum()), "land_valid_share": round(float((site_land & v).sum() / site_land.sum()), 4)}


def licsbas(site: str, track: str) -> None:
    config.require_site(site)
    root = config.DATA / "licsbas" / f"{site}_{track}"
    ts = root / "TS_GEOCml1GACOS"
    with h5py.File(ts / "cum.h5", "r") as h:
        imd = [str(d) for d in h["imdates"][()]]
        lat1, lon1 = float(h["corner_lat"][()]), float(h["corner_lon"][()])
        dlat, dlon = float(h["post_lat"][()]), float(h["post_lon"][()])
        L, W = h["cum"].shape[1:]
        U = h["U.geo"][()] if "U.geo" in h else np.fromfile(root / "GEOCml1GACOS" / "U.geo", np.float32).reshape(L, W)
        dates = [dt.date(int(d[:4]), int(d[4:6]), int(d[6:])) for d in imd]
        h0, h1 = dt.date.fromisoformat(config.HISTORY[0]), dt.date.fromisoformat(config.HISTORY[1])
        keep = np.array([h0 <= d <= h1 for d in dates])
        t = np.array([decyear(d) for d, k in zip(dates, keep) if k])
        lat = lat1 + dlat * np.arange(L)          # LiCSBAS corner = first pixel centre
        lon = lon1 + dlon * np.arange(W)
        mask = np.fromfile(ts / "results" / "mask", np.float32).reshape(L, W)
        land = land_mask(lon, lat)
        valid = (mask == 1) & land
        span = t[-1] - t[0]
        min_dates = config.VELOCITY_MIN["3y"] if span >= 3 else (config.VELOCITY_MIN["2y"] if span >= 2 else config.VELOCITY_MIN["1y"])
        ref = reference(site, lon, lat, valid, U, t, config.HISTORY)
        vel = np.full((L, W), np.nan, np.float32)
        nd = np.zeros((L, W), np.int32)
        ref_series = None
        if ref["cells"] is not None:
            rr, cc = np.where(ref["cells"])
            block = np.stack([h["cum"][i][rr, cc] for i in np.where(keep)[0]])
            ref_series = np.nanmedian(block, axis=1) - ref["target"]
        step = max(1, int(2e7 // (t.size * W * 4)))            # rows per block, ~80 MB
        idx = np.where(keep)[0]
        for r0 in range(0, L, step):
            r1 = min(L, r0 + step)
            Y = h["cum"][:, r0:r1, :][idx].reshape(t.size, -1).astype(np.float64)
            if ref_series is not None:
                Y -= ref_series[:, None]
            v, n_ = fit_rates(t, Y, min_dates)
            vel[r0:r1] = v.reshape(r1 - r0, W)
            nd[r0:r1] = n_.reshape(r1 - r0, W)
    ok = valid & (nd >= min_dates) & np.isfinite(vel)
    vel_los = np.where(ok, vel, np.nan).astype(np.float32)
    vert1 = np.where(ok, vel / U, np.nan).astype(np.float32)
    grids, gt = to_analysis_grid(site, lon, lat, {"los": vel_los, "vert1": vert1,
                                                  "valid": ok.astype(np.float32), "ndates": nd.astype(np.float32)})
    VEL.mkdir(parents=True, exist_ok=True)
    for k, a in grids.items():
        write_tif(VEL / f"{site}_{track}_history_{k}.tif", a, gt)
    cov = json.loads(COV.read_text()) if COV.exists() else {}
    rec = {"chain": "licsar+licsbas", "window": config.HISTORY, "dates": int(t.size), "span_years": round(float(span), 2),
           "min_dates": min_dates, "reference": {"primary": ref["primary"], "tried": ref["tried"]},
           "unreferenced": ref["primary"] is None, "native_valid_cells": int(ok.sum()), "written": utcnow()}
    rec.update(built_share(site, grids["valid"], gt))
    cov[f"{site}/{track}"] = rec
    write_json(COV, cov)
    print(json.dumps({k: rec[k] for k in ("dates", "span_years", "built_valid_share", "land_valid_share", "unreferenced")}), flush=True)


if __name__ == "__main__":
    if sys.argv[1] == "licsbas":
        licsbas(sys.argv[2], sys.argv[3])
