"""D-T6 people and jobs, on the 13 cities and regencies: population cells, jobs-proxy cells, neighbourhood centres.

    python3 -I acc_inputs.py

Inputs:
  WorldPop R2025A constrained 100 m, 2025 (main population grid, D-T6), clipped to the /transit/ box.
  GHS-POP E2025 R2023A 100 m tile R10_C29 (check grid, D-T6).
  GHS-BUILT-S NRES E2020 R2023A 100 m tile R10_C29 (the jobs proxy, D-T6), as /transit/.
  HDX COD-AB ADM4 polygons filtered to Jabodetabek (from /transit/'s archive).
Outputs in data/acc/: cells_worldpop.parquet, cells_ghspop.parquet, cells_nres.parquet (cell centres with value and
city), neighbourhoods.parquet (each kelurahan/desa with its WorldPop-weighted centre), areas.json.

A cell belongs to the city whose polygon contains the cell centre. Kepulauan Seribu is kept as its own area (it is
part of DKI Jakarta but not one of BPS's 13 commuter cities).
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import acc_common as C  # noqa: E402

OUT = C.WORK


def adm4():
    import geopandas as gpd
    g = gpd.read_parquet(C.ADM4).to_crs(4326)
    g["city"] = g["adm2_pcode"].map(C.CITY_BY_PCODE)
    missing = g["city"].isna().sum()
    if missing:
        raise SystemExit(f"{missing} ADM4 units with an unknown ADM2 code")
    return g


def city_polygons(g):
    c = g.dissolve(by="city", as_index=False)[["city", "geometry"]]
    c["city_id"] = c["city"].map(C.CITY_ID)
    return c


def clip_worldpop() -> None:
    import rasterio
    from rasterio.windows import from_bounds
    if C.WORLDPOP_CLIP.exists():
        return
    with rasterio.open(C.WORLDPOP_TIF) as src:
        w = from_bounds(*C.BBOX, transform=src.transform).round_offsets().round_lengths()
        arr = src.read(1, window=w)
        prof = src.profile.copy()
        prof.update(width=arr.shape[1], height=arr.shape[0], transform=src.window_transform(w),
                    compress="deflate", tiled=False)
        prof.pop("blockxsize", None)
        prof.pop("blockysize", None)
    with rasterio.open(C.WORLDPOP_CLIP, "w", **prof) as dst:
        dst.write(arr, 1)
    C.log("WorldPop clip", C.WORLDPOP_CLIP.name, arr.shape)


def raster_cells(tif: Path, polys, value_name: str):
    """Cells with value > 0 inside the box: centre lon/lat, value, city id (0 = outside the 14 areas)."""
    import pandas as pd
    import rasterio
    from pyproj import Transformer
    from rasterio.features import rasterize
    from rasterio.windows import from_bounds

    with rasterio.open(tif) as src:
        crs = src.crs
        if crs.to_epsg() == 4326:
            b = C.BBOX
        else:
            t = Transformer.from_crs(4326, crs, always_xy=True)
            xs, ys = t.transform([C.BBOX[0], C.BBOX[2], C.BBOX[0], C.BBOX[2]],
                                 [C.BBOX[1], C.BBOX[1], C.BBOX[3], C.BBOX[3]])
            b = (min(xs), min(ys), max(xs), max(ys))
        w = from_bounds(*b, transform=src.transform).round_offsets().round_lengths()
        arr = src.read(1, window=w, boundless=True, fill_value=0).astype("float64")
        tr = src.window_transform(w)
        nod = src.nodata
    if nod is not None:
        arr[arr == nod] = 0.0
    arr[~np.isfinite(arr)] = 0.0
    arr[arr < 0] = 0.0
    p = polys.to_crs(crs)
    cid = rasterize(((geom, int(i)) for geom, i in zip(p.geometry, p.city_id)), out_shape=arr.shape, transform=tr,
                    fill=0, dtype="int32", all_touched=False)
    rows, cols = np.nonzero(arr > 0)
    x = tr.c + (cols + 0.5) * tr.a
    y = tr.f + (rows + 0.5) * tr.e
    if crs.to_epsg() != 4326:
        lon, lat = Transformer.from_crs(crs, 4326, always_xy=True).transform(x, y)
    else:
        lon, lat = x, y
    df = pd.DataFrame({"lon": np.asarray(lon), "lat": np.asarray(lat), value_name: arr[rows, cols],
                       "city_id": cid[rows, cols].astype("int16")})
    total_box = float(arr.sum())
    return df, total_box


def neighbourhood_centres(g, wp_tif: Path):
    """WorldPop-weighted centre of each kelurahan/desa; representative point if the centre falls outside."""
    import geopandas as gpd
    import rasterio
    from rasterio.features import rasterize
    from shapely.geometry import Point

    with rasterio.open(wp_tif) as src:
        arr = src.read(1).astype("float64")
        tr = src.transform
        nod = src.nodata
    if nod is not None:
        arr[arr == nod] = 0.0
    arr[~np.isfinite(arr) | (arr < 0)] = 0.0
    n = len(g)
    zid = rasterize(((geom, i + 1) for i, geom in enumerate(g.geometry)), out_shape=arr.shape, transform=tr,
                    fill=0, dtype="int32", all_touched=False)
    rows, cols = np.indices(arr.shape)
    xs = (tr.c + (cols + 0.5) * tr.a).ravel()
    ys = (tr.f + (rows + 0.5) * tr.e).ravel()
    z, v = zid.ravel(), arr.ravel()
    tot = np.bincount(z, weights=v, minlength=n + 1)[1:]
    wx = np.bincount(z, weights=v * xs, minlength=n + 1)[1:]
    wy = np.bincount(z, weights=v * ys, minlength=n + 1)[1:]
    safe = np.where(tot > 0, tot, 1.0)
    pts = gpd.GeoSeries([Point(x, y) for x, y in zip(wx / safe, wy / safe)], crs=4326)
    inside = (tot > 0) & pts.within(g.geometry.reset_index(drop=True)).values
    rep = g.geometry.reset_index(drop=True).representative_point()
    geom = [p if ok else r for p, ok, r in zip(pts, inside, rep)]
    out = gpd.GeoDataFrame({
        "adm4_pcode": g["adm4_pcode"].values, "adm4_name": g["adm4_name"].values, "adm3_name": g["adm3_name"].values,
        "city": g["city"].values, "pop_worldpop": np.round(tot, 1), "centre": np.where(inside, "weighted", "representative"),
    }, geometry=geom, crs=4326)
    out["lon"] = out.geometry.x
    out["lat"] = out.geometry.y
    return out


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    g = adm4()
    polys = city_polygons(g)
    clip_worldpop()
    areas = {"cities": {}, "inputs": {}}
    for name, tif, col in (("worldpop", C.WORLDPOP_CLIP, "pop"), ("ghspop", C.GHS_POP_TIF, "pop"),
                           ("nres", C.GHS_NRES_TIF, "nres_m2")):
        df, box_total = raster_cells(tif, polys, col)
        df.to_parquet(OUT / f"cells_{name}.parquet", index=False)
        by = df[df.city_id > 0].groupby("city_id")[col].sum()
        areas["inputs"][name] = {"cells": int(len(df)), "box_total": round(box_total, 1),
                                 "in_14_areas": round(float(by.sum()), 1)}
        for cid, val in by.items():
            areas["cities"].setdefault(C.ID_CITY[int(cid)], {})[name] = round(float(val), 1)
        C.log(name, f"{len(df):,} cells, box total {box_total:,.0f}, in the 14 areas {by.sum():,.0f}")
    nb = neighbourhood_centres(g, C.WORLDPOP_CLIP)
    nb.drop(columns="geometry").to_parquet(OUT / "neighbourhoods.parquet", index=False)
    areas["neighbourhoods"] = {"units": int(len(nb)), "weighted_centre": int((nb.centre == "weighted").sum()),
                               "by_city": nb.groupby("city").size().to_dict()}
    t1 = C.komuter_rows(1)
    for c in C.CITIES13:
        areas["cities"].setdefault(c, {})["bps_2023_residents_5plus"] = t1[c]["total"]
    areas["notes"] = ("Cell centre in polygon decides the city. BPS Table 1 counts residents aged 5 and over, the grids "
                      "count everyone, so the grids are higher.")
    areas["computed_utc"] = C.utc_now()
    C.write_json(OUT / "areas.json", areas)
    C.log("neighbourhoods", len(nb), "weighted centres:", int((nb.centre == "weighted").sum()))


if __name__ == "__main__":
    main()
