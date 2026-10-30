"""The regency reduction (spec "Places", "People", "Regency smoke, smoke excess and person-days").

- Each 1 km WorldPop pixel belongs to the regency and to the product cell that hold its centre. W[r, c] is
  WorldPop's 2026 people (both sexes, all bands) in regency r and cell c, one fixed set for every year's x.
- Regency PM2.5: x[r, d] = sum_c W[r, c] PM[c, d] / sum_c W[r, c]; a regency with no WorldPop people is left out.
- A product's daily value is the mean of its time steps whose time stamp falls in the local day (each regency's
  province offset: WIB 7, WITA 8, WIT 9; Singapore 8). The kept daily cell fields are made for the offsets 7, 8
  and 9, so every regency's day, Singapore's, and a cell day of +8 (the amendment proposed for G-3) need no new
  pull.
- Singapore: the product's cells weighted by their overlap with the Natural Earth 1:10m polygon.
- Regencies: the boundary file without the six water bodies, joined to BPS through adm2_recode.csv; a unit without a
  current BPS code (the file's 'Hutan' 3399 and 'Wadung Kedungombo' 3388) is left out and its people recorded.
"""
from __future__ import annotations

import math
from datetime import date, datetime, timedelta, timezone

import numpy as np

import hh_common as c

OFFSETS = (7, 8, 9)
WORLDPOP_AGES = ("00", "01") + tuple(f"{a:02d}" for a in range(5, 95, 5))
WORLDPOP_URL = ("https://data.worldpop.org/GIS/AgeSex_structures/Global_2015_2030/R2025A/{year}/{ISO}/v1/1km_ua/"
                "constrained/{iso}_t_{age}_{year}_CN_1km_R2025A_UA_v1.tif")


# ════════════════════════════════════════════════════════════════════════════════════════════════════════════
# Time steps -> local days
# ════════════════════════════════════════════════════════════════════════════════════════════════════════════
def local_daily_means(times_utc: list[datetime], fields: np.ndarray, offset_h: float) -> tuple[list[date], np.ndarray]:
    """fields: [steps, ...]. Mean of the steps whose time stamp falls in each local day (NaN-aware)."""
    days = [c.local_day(t, offset_h) for t in times_utc]
    uniq = sorted(set(days))
    ix = {d: i for i, d in enumerate(uniq)}
    shp = (len(uniq),) + fields.shape[1:]
    s, n = np.zeros(shp), np.zeros(shp)
    for k, d in enumerate(days):
        v = fields[k]
        ok = np.isfinite(v)
        s[ix[d]] += np.where(ok, v, 0.0)
        n[ix[d]] += ok
    with np.errstate(invalid="ignore", divide="ignore"):
        return uniq, np.where(n > 0, s / n, np.nan)


def steps_per_day(times_utc: list[datetime], offset_h: float) -> dict[date, int]:
    out: dict = {}
    for t in times_utc:
        d = c.local_day(t, offset_h)
        out[d] = out.get(d, 0) + 1
    return out


# ════════════════════════════════════════════════════════════════════════════════════════════════════════════
# Weights
# ════════════════════════════════════════════════════════════════════════════════════════════════════════════
def nearest_index(centres: np.ndarray, values: np.ndarray) -> np.ndarray:
    """The index of the cell holding each value on a regular axis of cell centres (ascending or descending)."""
    centres = np.asarray(centres, float)
    asc = centres[0] < centres[-1]
    cc = centres if asc else centres[::-1]
    edges = (cc[1:] + cc[:-1]) / 2.0
    i = np.searchsorted(edges, np.asarray(values, float))
    return i if asc else (len(cc) - 1 - i)


def cell_weights(pix_lat: np.ndarray, pix_lon: np.ndarray, pix_pop: np.ndarray, pix_reg: np.ndarray,
                 lat_c: np.ndarray, lon_c: np.ndarray, n_reg: int) -> dict:
    """Sparse W[r, c] from pixel centres: rows = regency index, cols = flat cell index (lat-major), vals = people.
    Pixels outside every regency (pix_reg < 0) or without people are dropped."""
    lon_c = np.asarray(lon_c, float)
    pl = np.where(pix_lon < lon_c.min() - 180, pix_lon + 360, pix_lon)
    ii = nearest_index(lat_c, pix_lat)
    jj = nearest_index(lon_c, pl)
    keep = (pix_reg >= 0) & np.isfinite(pix_pop) & (pix_pop > 0)
    flat = ii[keep] * len(lon_c) + jj[keep]
    key = pix_reg[keep].astype(np.int64) * (len(lat_c) * len(lon_c)) + flat
    uk, inv = np.unique(key, return_inverse=True)
    vals = np.bincount(inv, weights=pix_pop[keep])
    rows, cols = uk // (len(lat_c) * len(lon_c)), uk % (len(lat_c) * len(lon_c))
    return {"rows": rows, "cols": cols, "vals": vals, "n_reg": n_reg, "n_cells": len(lat_c) * len(lon_c)}


def reduce_cells(daily_cells: np.ndarray, w: dict) -> np.ndarray:
    """daily_cells: [days, cells (flat)] -> x: [days, regencies]; a cell without a value that day leaves both
    sums."""
    nd = daily_cells.shape[0]
    num = np.zeros((nd, w["n_reg"]))
    den = np.zeros((nd, w["n_reg"]))
    v = daily_cells[:, w["cols"]]
    ok = np.isfinite(v)
    for k in range(nd):
        num[k] = np.bincount(w["rows"], weights=np.where(ok[k], v[k], 0.0) * w["vals"], minlength=w["n_reg"])
        den[k] = np.bincount(w["rows"], weights=ok[k] * w["vals"], minlength=w["n_reg"])
    with np.errstate(invalid="ignore", divide="ignore"):
        return np.where(den > 0, num / den, np.nan)


def regency_people(w: dict) -> np.ndarray:
    return np.bincount(w["rows"], weights=w["vals"], minlength=w["n_reg"])


def overlap_weights(lat_c: np.ndarray, lon_c: np.ndarray, polygon) -> dict[int, float]:
    """Flat cell index -> area (deg^2, on the cell's own lat-lon box) of its overlap with a shapely polygon."""
    from shapely.geometry import box
    lat_c, lon_c = np.asarray(lat_c, float), np.asarray(lon_c, float)
    dlat, dlon = abs(lat_c[1] - lat_c[0]), abs(lon_c[1] - lon_c[0])
    minx, miny, maxx, maxy = polygon.bounds
    out = {}
    for i, la in enumerate(lat_c):
        if la + dlat / 2 < miny or la - dlat / 2 > maxy:
            continue
        for j, lo in enumerate(lon_c):
            if lo + dlon / 2 < minx or lo - dlon / 2 > maxx:
                continue
            a = polygon.intersection(box(lo - dlon / 2, la - dlat / 2, lo + dlon / 2, la + dlat / 2)).area
            if a > 0:
                out[i * len(lon_c) + j] = a
    return out


def weighted_point_series(daily_cells: np.ndarray, weights: dict[int, float]) -> np.ndarray:
    idx = np.array(list(weights))
    wv = np.array([weights[i] for i in idx])
    v = daily_cells[:, idx]
    ok = np.isfinite(v)
    with np.errstate(invalid="ignore", divide="ignore"):
        return np.where(ok.any(1), (np.where(ok, v, 0) @ wv) / (ok @ wv), np.nan)


# ════════════════════════════════════════════════════════════════════════════════════════════════════════════
# Rasters (VM): regency raster on the WorldPop grid, pixel centres
# ════════════════════════════════════════════════════════════════════════════════════════════════════════════
def regencies_table():
    """The boundary units without water bodies, with their current BPS code (units without one are kept apart)."""
    import pandas as pd
    import pyarrow.parquet as pq
    t = pq.read_table(c.ADM2).to_pandas()
    rc = pd.read_csv(c.ADM2_RECODE, dtype=str)
    t = t[~t["name"].isin(c.WATER_NAMES)]
    m = t.merge(rc, left_on="adm2_code", right_on="codab_code", how="left", suffixes=("_file", ""))
    return m


def rasterize_regencies(tif_path, units) -> tuple[np.ndarray, list[str], np.ndarray]:
    """A raster of regency indices on the WorldPop grid (pixel-centre rule): -1 outside every regency, -2 inside a
    unit without a BPS code. Returns (raster, regency codes, unmatched-unit names)."""
    import rasterio
    from rasterio import features
    from shapely import wkb
    codes = sorted({str(x) for x in units["bps_code"].dropna()})
    ix = {k: i for i, k in enumerate(codes)}
    with rasterio.open(tif_path) as src:
        shapes = []
        for _, u in units.iterrows():
            g = wkb.loads(bytes(u["geometry"]))
            val = ix[str(u["bps_code"])] if isinstance(u["bps_code"], str) else -2
            shapes.append((g, val))
        ras = features.rasterize(shapes, out_shape=(src.height, src.width), transform=src.transform, fill=-1,
                                 dtype="int32", all_touched=False)
    return ras, codes, units[units["bps_code"].isna()]["name"].tolist()


def pixel_axes(tif_path) -> tuple[np.ndarray, np.ndarray]:
    """Latitude of each row's pixel centres and longitude of each column's (north-up rasters)."""
    import rasterio
    with rasterio.open(tif_path) as src:
        t = src.transform
        lat = t.f + (np.arange(src.height) + 0.5) * t.e
        lon = t.c + (np.arange(src.width) + 0.5) * t.a
        return lat, lon


def cell_weights_grid(lat_rows: np.ndarray, lon_cols: np.ndarray, pop2d: np.ndarray, reg2d: np.ndarray,
                      lat_c: np.ndarray, lon_c: np.ndarray, n_reg: int) -> dict:
    """cell_weights for a whole raster without building per-pixel coordinate arrays."""
    keep = (reg2d >= 0) & np.isfinite(pop2d) & (pop2d > 0)
    ri, cj = np.nonzero(keep)
    return cell_weights(lat_rows[ri], lon_cols[cj], pop2d[ri, cj], reg2d[ri, cj], lat_c, lon_c, n_reg)


def read_band(tif_path) -> np.ndarray:
    import rasterio
    with rasterio.open(tif_path) as src:
        a = src.read(1).astype(float)
        if src.nodata is not None:
            a[a == src.nodata] = np.nan
        return a


def regency_sums(values: np.ndarray, reg_raster: np.ndarray, n_reg: int) -> np.ndarray:
    ok = (reg_raster >= 0) & np.isfinite(values)
    return np.bincount(reg_raster[ok], weights=values[ok], minlength=n_reg)
