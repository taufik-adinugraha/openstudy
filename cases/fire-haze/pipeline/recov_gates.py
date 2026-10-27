"""The recovery track's three gates (spec/revamp-2026-10.md, question 5): RE-G1, RE-G2, RE-G3.

    python3 -I pipeline/recov_gates.py g1|g3|mcdbits|g2

g1  Reproduce Gaveau, Descals & Salim 2026's 2019-2024 totals (2.92 Mha burned once, 1.12 Mha more than once,
    4.04 Mha in all, Indonesia) from their annual 20 m maps; within +-3% each.
    "Times burned" follows the dataset's own documentation: a pixel value is the number of months it was seen
    burned in the year, "1 indicates the pixel was detected as burned once (i.e. in one month)". So a pixel's times
    burned over 2019-2024 is the sum of its six annual values (primary). The count of years with any burn is reported
    as the alternative reading. Areas are exact ellipsoidal pixel areas (WGS84), summed over the whole national grid.
g3  MapBiomas Indonesia Fire Collection 2, 2019, against the Gaveau et al. 2021 Sentinel-2 map of 2019, over the
    study's 1,539 cells: the share of the Sentinel-2 burned area that MapBiomas also maps as burned in 2019 (pixel
    overlap after drawing the Sentinel-2 polygons on MapBiomas's own 30 m grid, pixel centre inside the polygon). Under
    50% -> MapBiomas becomes a sensitivity check only. Reported beside it, not deciding: the ratio of the two totals
    and the overlap allowing one pixel of misregistration.
mcdbits  Annual burned flags from the shared MCD64A1 Burn Date files: per tile, a uint32 per pixel with bit (y-2001)
    set if any month of year y has Burn Date 1-366; also Vetrita & Cochrane's window (July 2001 to September 2018)
    and the months with Burn Date -1 (unmapped), for diagnostics. Written to data/recovery/mcd_bits.npz.
g2  Reproduce Vetrita & Cochrane 2020's peat fire-return intervals (28 years Kalimantan, 45 Sumatra) with MCD64A1
    v061 and the GFW peat composite, their method: each pixel counted once per calendar year it burned, months July
    2001 to September 2018 (their 207 months, 17.25 years); annual percentage of area burned = accumulated area burned
    on peat / 17.25 / peat area; FRI = its inverse. Burned area on peat = the GFW peat area (30 m) inside burned MCD64A1
    pixels. Islands by province (geoBoundaries ADM1, the case's own): Sumatra = the ten Sumatran provinces including
    Bangka-Belitung and Riau Islands; Kalimantan = the five Kalimantan provinces. Within +-30% for both islands.
"""
from __future__ import annotations

import math
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np
from osgeo import gdal, ogr, osr

sys.path.insert(0, str(Path(__file__).resolve().parent))
import recov_common as rc  # noqa: E402

gdal.UseExceptions()
gdal.SetCacheMax(256 * 1024 * 1024)

TTM_YEARS = list(range(2019, 2025))
TTM = rc.RAW / "ttm_extracted"
TTM_DOI = "10.5281/zenodo.19104282"
G21_ZIP = rc.SHARED / "s2_burned_area" / "zenodo_4551243" / "2019_burnedarea_indonesia.zip"
G21_SHP = f"/vsizip/{G21_ZIP}/2019_burnarea_indonesia.shp"
MB_FIRE = rc.RAW / "mapbiomas" / "fire_c2" / "annual_burned-indonesia_burned_area_{y}.tif"
MCD_DIR = rc.SHARED / "mcd64a1"
GFW_DIR = rc.SHARED / "gfw_peat"
POP = np.array([bin(i).count("1") for i in range(256)], dtype=np.uint8)
SUMATRA = {"Aceh", "North Sumatra", "West Sumatra", "Riau", "Jambi", "South Sumatra", "Bengkulu", "Lampung",
           "Bangka-Belitung Islands", "Riau Islands"}
KALIMANTAN = {"West Kalimantan", "Central Kalimantan", "South Kalimantan", "East Kalimantan", "North Kalimantan"}
JAVA_BALI = {"Banten", "West Java", "Central Java", "Special Region of Yogyakarta", "Jakarta Special Capital Region",
             "East Java", "Bali"}


def boot_ratio(num, den, n_boot=rc.N_BOOT, seed=rc.SEED):
    """Percentile interval of sum(num)/sum(den) over cells resampled with replacement."""
    rng = np.random.default_rng(seed)
    n = len(num)
    idx = rng.integers(0, n, size=(n_boot, n))
    r = num[idx].sum(axis=1) / den[idx].sum(axis=1)
    return r


# ── RE-G1 ───────────────────────────────────────────────────────────────────────────────────────────────────────
def g1() -> None:
    dss = [gdal.Open(str(TTM / f"IDN_BurnedAreaAnnual_{y}_TTM.tif")) for y in TTM_YEARS]
    bands = [d.GetRasterBand(1) for d in dss]
    gt = dss[0].GetGeoTransform()
    nx, ny = dss[0].RasterXSize, dss[0].RasterYSize
    for d in dss:
        assert (d.RasterXSize, d.RasterYSize) == (nx, ny)
        assert np.allclose(d.GetGeoTransform(), gt, rtol=0, atol=1e-9)
    res = gt[1]
    lon_c = gt[0] + (np.arange(nx) + 0.5) * res
    ilon = np.rint(lon_c / rc.GRID).astype(np.int64)
    names = ["any", "once_m", "multi_m", "once_y", "multi_y", "month_area"] + [f"y{y}" for y in TTM_YEARS]
    acc: dict[int, np.ndarray] = defaultdict(lambda: np.zeros(len(names)))
    vmax = 0
    step = 256
    # the compact output kept after the extracted rasters are deleted: bit (y-2019) set where the pixel burned in
    # year y, on the dataset's own 20 m grid, over the study cells' bounding box (row start aligned to the 256 step)
    cells = rc.study_cells()
    bw, be = cells["clon"].min() - 0.125, cells["clon"].max() + 0.125
    bs, bn = cells["clat"].min() - 0.125, cells["clat"].max() + 0.125
    bc0 = max(0, math.floor((bw - gt[0]) / res))
    bc1 = min(nx, math.ceil((be - gt[0]) / res))
    br0 = max(0, math.floor((gt[3] - bn) / res) // step * step)
    br1 = min(ny, math.ceil((gt[3] - bs) / res))
    bits_path = rc.OUT / "ttm_bits_2019_2024_studybox.tif"
    rc.OUT.mkdir(parents=True, exist_ok=True)
    tmp_bits = bits_path.with_name(bits_path.name + ".tmp.tif")
    ob = gdal.GetDriverByName("GTiff").Create(str(tmp_bits), bc1 - bc0, br1 - br0, 1, gdal.GDT_Byte,
                                              ["COMPRESS=DEFLATE", "TILED=YES", "BLOCKXSIZE=256", "BLOCKYSIZE=256",
                                               "SPARSE_OK=TRUE", "BIGTIFF=YES"])
    ob.SetGeoTransform((gt[0] + bc0 * res, res, 0, gt[3] + br0 * gt[5], 0, gt[5]))
    ob.SetProjection(dss[0].GetProjection())
    ob.GetRasterBand(1).SetDescription("bit k set: burned in 2019+k (Gaveau, Descals & Salim 2026, CC BY 4.0)")
    obb = ob.GetRasterBand(1)
    for r0 in range(0, ny, step):
        n = min(step, ny - r0)
        bits = np.zeros((n, nx), np.uint8)
        mo = np.zeros((n, nx), np.uint8)
        for k, b in enumerate(bands):
            a = b.ReadAsArray(0, r0, nx, n)
            vmax = max(vmax, int(a.max()))
            np.add(mo, a, out=mo)
            bits |= (a > 0).astype(np.uint8) << np.uint8(k)
        lo, hi = max(r0, br0), min(r0 + n, br1)
        if hi > lo:
            obb.WriteArray(bits[lo - r0:hi - r0, bc0:bc1], 0, lo - br0)
        nz = np.flatnonzero(bits)
        if nz.size == 0:
            continue
        r = nz // nx
        c = nz - r * nx
        bv = bits.ravel()[nz]
        mv = mo.ravel()[nz].astype(np.int64)
        yv = POP[bv].astype(np.int64)
        areas = rc.row_areas_m2(gt[3] + r0 * gt[5], -gt[5], n, res)[r] / 1e4          # ha
        lat_c = gt[3] + (r0 + r + 0.5) * gt[5]
        key = np.rint(lat_c / rc.GRID).astype(np.int64) * 100_000 + (ilon[c] + 3600)
        uk, inv = np.unique(key, return_inverse=True)
        cols = [areas, areas * (mv == 1), areas * (mv >= 2), areas * (yv == 1), areas * (yv >= 2), areas * mv]
        cols += [areas * ((bv >> k) & 1) for k in range(len(TTM_YEARS))]
        sums = np.stack([np.bincount(inv, weights=w, minlength=len(uk)) for w in cols], axis=1)
        for i, k in enumerate(uk):
            acc[int(k)] += sums[i]
        if (r0 // step) % 40 == 0:
            rc.log(f"  g1 rows {r0}/{ny}")
    ob.FlushCache()
    ob = obb = None
    tmp_bits.rename(bits_path)
    import pandas as pd
    tab = pd.DataFrame([[k] + list(v) for k, v in acc.items()], columns=["cell"] + names).sort_values("cell")
    rc.OUT.mkdir(parents=True, exist_ok=True)
    tab.to_parquet(rc.OUT / "g1_ttm_cells.parquet", index=False)
    study = set(rc.study_cells()["cell"].astype(np.int64))
    nat = tab[names].sum() / 1e6
    stu = tab[tab["cell"].isin(study)][names].sum() / 1e6
    pub = {"once": 2.92, "multi": 1.12, "all": 4.04}
    ours = {"once": float(nat["once_m"]), "multi": float(nat["multi_m"]), "all": float(nat["any"])}
    dev = {k: (ours[k] / pub[k] - 1) for k in pub}
    ok = all(abs(d) <= 0.03 for d in dev.values())
    alt = {"once": float(nat["once_y"]), "multi": float(nat["multi_y"]), "all": float(nat["any"])}
    out = {
        "id": "RE-G1", "status": "pass" if ok else "fail",
        "value": {"burned_once_mha": round(ours["once"], 4), "burned_more_than_once_mha": round(ours["multi"], 4),
                  "burned_in_all_mha": round(ours["all"], 4)},
        "ci": None,
        "pass_mark": "Within +-3% of Gaveau, Descals and Salim's 2019-2024 totals for Indonesia: 2.92 Mha burned once, "
                     "1.12 Mha more than once, 4.04 Mha in all (each of the three)",
        "published": {"burned_once_mha": 2.92, "burned_more_than_once_mha": 1.12, "burned_in_all_mha": 4.04,
                      "cumulative_mha": 5.62, "annual_mha_quoted": {"2019": 2.64, "2020": 0.62, "2023": 1.70,
                                                                     "2024": 0.49, "2021_2022_range": [0.06, 0.11]},
                      "source": "Gaveau, Descals & Salim 2026, PLOS ONE, doi:10.1371/journal.pone.0331831, Results"},
        "deviation": {k: round(v, 4) for k, v in dev.items()},
        "alternative_reading_years": {"definition": "times burned = number of years 2019-2024 with any burn",
                                      "burned_once_mha": round(alt["once"], 4),
                                      "burned_more_than_once_mha": round(alt["multi"], 4),
                                      "deviation": {k: round(alt[k] / pub[k] - 1, 4) for k in pub}},
        "cumulative_mha": {"sum_of_months_area": round(float(nat["month_area"]), 4),
                           "sum_of_annual_areas": round(float(sum(nat[f"y{y}"] for y in TTM_YEARS)), 4)},
        "annual_mha": {str(y): round(float(nat[f"y{y}"]), 4) for y in TTM_YEARS},
        "study_area_mha": {"cells": len(study), "burned_once": round(float(stu["once_m"]), 4),
                           "burned_more_than_once": round(float(stu["multi_m"]), 4),
                           "burned_in_all": round(float(stu["any"]), 4),
                           "annual": {str(y): round(float(stu[f"y{y}"]), 4) for y in TTM_YEARS}},
        "max_pixel_value_seen": vmax,
        "inputs": [{"dataset": "Burned Area Maps for Indonesia (2019-2024), Gaveau, Descals & Salim (TheTreeMap)",
                    "version": "Zenodo record 19104282 (version 2, 19 March 2026)", "doi": TTM_DOI,
                    "dates": "calendar years 2019-2024", "url": "https://zenodo.org/records/19104282",
                    "licence": "CC BY 4.0", "files": [f"IDN_BurnedAreaAnnual_{y}_TTM.tif" for y in TTM_YEARS],
                    "grid": f"EPSG:4326, {res:.12f} deg (20 m), {nx} x {ny}"}],
        "notes": ("National totals over the dataset's whole grid (the published figures are national; the study-area "
                  "totals are reported beside them). 'Burned once' = the six annual pixel values sum to 1 (one month "
                  "seen burned in 2019-2024), 'more than once' = sum >= 2, following the dataset's documentation "
                  "('a value of 1 indicates the pixel was detected as burned once (i.e. in one month)'). The count of "
                  "years with a burn is reported as the alternative reading and does not decide the gate. Areas: "
                  "exact WGS84 ellipsoidal pixel areas by row. If this gate fails, every claim that uses these maps "
                  "stops: the 2019-2024 re-burn description and the Sentinel-2 sensitivity runs of RE-P6; and, under "
                  "the spec's table, the question-5 claims as a whole wait for both RE-G1 and RE-G2."),
        "computed_utc": rc.utc_now(),
    }
    rc.write_json(rc.CHECKS / "RE-G1.json", out)
    rc.log(f"RE-G1 {out['status']}: once {ours['once']:.3f} multi {ours['multi']:.3f} all {ours['all']:.3f} Mha; "
           f"dev {dev}")


# ── shared window helpers ───────────────────────────────────────────────────────────────────────────────────────
def cell_window(gt, clat: float, clon: float):
    """Pixels of a north-up grid whose centres fall in the 0.25-degree cell centred on (clat, clon)."""
    res = gt[1]
    c0 = math.ceil((clon - 0.125 - gt[0]) / res - 0.5)
    c1 = math.ceil((clon + 0.125 - gt[0]) / res - 0.5)
    r0 = math.ceil((gt[3] - (clat + 0.125)) / -gt[5] - 0.5)
    r1 = math.ceil((gt[3] - (clat - 0.125)) / -gt[5] - 0.5)
    return c0, r0, c1 - c0, r1 - r0


def read_clipped(band, xs, ys, xoff, yoff, fill=0, dtype=np.uint8):
    """Read a window, padding with `fill` where it falls off the raster."""
    out = np.full((ys, xs), fill, dtype=dtype)
    x0, y0 = max(xoff, 0), max(yoff, 0)
    x1, y1 = min(xoff + xs, band.XSize), min(yoff + ys, band.YSize)
    if x1 > x0 and y1 > y0:
        out[y0 - yoff:y1 - yoff, x0 - xoff:x1 - xoff] = band.ReadAsArray(x0, y0, x1 - x0, y1 - y0)
    return out


# ── RE-G3 ───────────────────────────────────────────────────────────────────────────────────────────────────────
def g3() -> None:
    from scipy.ndimage import maximum_filter
    import pandas as pd
    mbds = gdal.Open(str(MB_FIRE).format(y=2019))
    gt = mbds.GetGeoTransform()
    res = gt[1]
    cells = rc.study_cells()
    w, e = cells["clon"].min() - 0.125, cells["clon"].max() + 0.125
    s, n = cells["clat"].min() - 0.125, cells["clat"].max() + 0.125
    c0 = math.floor((w - gt[0]) / res)
    c1 = math.ceil((e - gt[0]) / res)
    r0 = math.floor((gt[3] - n) / res)
    r1 = math.ceil((gt[3] - s) / res)
    bounds = (gt[0] + c0 * res, gt[3] - r1 * res, gt[0] + c1 * res, gt[3] - r0 * res)
    ras = rc.OUT / "g3_gaveau2021_2019_on_mapbiomas_grid.tif"
    rc.OUT.mkdir(parents=True, exist_ok=True)
    if not ras.exists():
        tmp = ras.with_name(ras.name + ".tmp.tif")
        rc.log(f"  rasterising the 2019 Sentinel-2 polygons on {c1 - c0} x {r1 - r0} pixels")
        gdal.Rasterize(str(tmp), G21_SHP, options=gdal.RasterizeOptions(
            outputBounds=bounds, width=c1 - c0, height=r1 - r0, burnValues=[1], outputType=gdal.GDT_Byte,
            outputSRS="EPSG:4326", allTouched=False,
            creationOptions=["COMPRESS=DEFLATE", "TILED=YES", "SPARSE_OK=TRUE", "BIGTIFF=YES"]))
        tmp.rename(ras)
    sds = gdal.Open(str(ras))
    sgt = sds.GetGeoTransform()
    assert abs(sgt[1] - res) < 1e-12 and abs(sgt[5] + res) < 1e-12
    ox = round((sgt[0] - gt[0]) / res)
    oy = round((gt[3] - sgt[3]) / res)
    mb, sb = mbds.GetRasterBand(1), sds.GetRasterBand(1)
    rows = []
    for cell in cells.itertuples(index=False):
        x, y, xs, ys = cell_window(gt, cell.clat, cell.clon)
        m = read_clipped(mb, xs, ys, x, y) == 1
        sv = read_clipped(sb, xs, ys, x - ox, y - oy) == 1
        ar = rc.row_areas_m2(gt[3] - y * res, res, ys, res)[:, None] / 1e4
        tol = maximum_filter(m.astype(np.uint8), size=3).astype(bool)
        rows.append((cell.cell, float((sv * ar).sum()), float(((sv & m) * ar).sum()), float((m * ar).sum()),
                     float(((sv & tol) * ar).sum())))
    tab = pd.DataFrame(rows, columns=["cell", "s2_ha", "overlap_ha", "mb_ha", "overlap_tol1_ha"])
    tab.to_parquet(rc.OUT / "g3_cells.parquet", index=False)
    s2, ov, mbt, tol = (tab[c].to_numpy() for c in ("s2_ha", "overlap_ha", "mb_ha", "overlap_tol1_ha"))
    share = ov.sum() / s2.sum()
    bs = boot_ratio(ov, s2)
    keep = share >= 0.5
    out = {
        "id": "RE-G3", "status": "pass" if keep else "fail",
        "value": round(float(share), 4),
        "ci": [round(float(np.quantile(bs, 0.025)), 4), round(float(np.quantile(bs, 0.975)), 4)],
        "pass_mark": "If MapBiomas Fire finds under 50% of the 2019 Sentinel-2 burned area, MapBiomas becomes a "
                     "sensitivity check only",
        "decision": ("MapBiomas Fire stays a primary source (finds >= 50%)" if keep else
                     "MapBiomas Fire becomes a sensitivity check only (finds under 50%): MCD64A1 is the 2015 burn source "
                     "and the re-burn record for RE-P1 to RE-P3, as fixed beforehand"),
        "status_meaning": "pass = MapBiomas finds at least 50% and stays primary; fail = under 50%, demoted",
        "s2_2019_mha": round(float(s2.sum()) / 1e6, 4), "mapbiomas_2019_mha": round(float(mbt.sum()) / 1e6, 4),
        "overlap_mha": round(float(ov.sum()) / 1e6, 4),
        "ratio_of_totals": round(float(mbt.sum() / s2.sum()), 4),
        "share_with_one_pixel_tolerance": round(float(tol.sum() / s2.sum()), 4),
        "ci_method": "percentile, block bootstrap over the study's 0.25-degree cells, 2,000 resamples, seed 20261022 "
                     "(reported only; the point estimate decides)",
        "cells": len(tab),
        "inputs": [
            {"dataset": "MapBiomas Indonesia Fire, Collection 2, annual burned area 2019", "version": "Collection 2",
             "dates": "2019", "url": str(MB_FIRE).format(y=2019).replace(str(rc.RAW / "mapbiomas" / "fire_c2"),
                     "https://storage.googleapis.com/mapbiomas-public/initiatives/indonesia/fire/collection_02/annual_burned"),
             "licence": "CC BY-SA 4.0 (statistics only are published)"},
            {"dataset": "2019 burned area map for Indonesia using Sentinel-2 data (Gaveau et al. 2021, ESSD 13:5353)",
             "version": "Zenodo record 4551243 (published 2021-02-19)", "doi": "10.5281/zenodo.4551243",
             "dates": "2019", "url": "https://zenodo.org/records/4551243", "licence": "CC BY 4.0",
             "features": 181728}],
        "notes": ("Study area: the 1,539 cells of amendment A1 (pixels assigned to cells by centre). The Sentinel-2 "
                  "polygons (all of class 'Burn') were drawn on MapBiomas's own 30 m grid (pixel centre inside a "
                  "polygon), so MapBiomas is compared without resampling. Share = area of Sentinel-2 burned pixels that "
                  "MapBiomas also marks burned in 2019 / Sentinel-2 burned area, exact ellipsoidal pixel areas. The "
                  "ratio of totals and the one-pixel tolerance are reported, not used. Fixed beforehand: if MapBiomas "
                  "is demoted, MCD64A1 v061 replaces it as the 2015 burn source and the 2016-2024 re-burn record in "
                  "RE-P1 to RE-P3, and the MapBiomas versions are reported as sensitivity runs; RE-P4 to RE-P6 use "
                  "MCD64A1 as primary either way."),
        "computed_utc": rc.utc_now(),
    }
    rc.write_json(rc.CHECKS / "RE-G3.json", out)
    rc.log(f"RE-G3 share {share:.4f} -> {'keep' if keep else 'demote'} MapBiomas")


# ── MCD64A1 annual flags ────────────────────────────────────────────────────────────────────────────────────────
def mcd_files() -> dict:
    """{(tile, year, month): path} from the shared folder (<year>/MCD64A1.A<yyyyddd>.<tile>.061.burndate.tif)."""
    import datetime as dt
    out = {}
    for p in MCD_DIR.glob("*/MCD64A1.A*.*.061.burndate.tif"):
        parts = p.name.split(".")
        yd = parts[1][1:]
        d = dt.date(int(yd[:4]), 1, 1) + dt.timedelta(days=int(yd[4:]) - 1)
        out[(parts[2], d.year, d.month)] = p
    return out


def mcdbits() -> None:
    files = mcd_files()
    years = sorted({k[1] for k in files})
    rc.log(f"  mcd files {len(files)}, years {years[0]}-{years[-1]}")
    res = {}
    months = {}
    geo = {}
    for ti, tile in enumerate(rc.MCD_TILES):
        burned = np.zeros((2400, 2400), np.uint32)
        vwin = np.zeros((2400, 2400), np.uint32)
        unm = np.zeros((2400, 2400), np.uint32)
        for (t, y, m), p in sorted(files.items()):
            if t != tile or y < 2001:
                continue
            ds = gdal.Open(str(p))
            if tile not in geo:
                geo[tile] = ds.GetGeoTransform()
            a = ds.GetRasterBand(1).ReadAsArray()
            ds = None
            bit = np.uint32(1) << np.uint32(y - 2001)
            b = (a >= 1) & (a <= 366)
            burned[b] |= bit
            unm[a == -1] |= bit
            if (y == 2001 and m >= 7) or (2002 <= y <= 2017) or (y == 2018 and m <= 9):
                vwin[b] |= bit
            months.setdefault(f"{tile}", set()).add(f"{y}-{m:02d}")
        res[f"{tile}_burned"] = burned
        res[f"{tile}_vetrita"] = vwin
        res[f"{tile}_unmapped"] = unm
        rc.log(f"  {tile}: {len(months.get(tile, ()))} months")
    for t, g in geo.items():
        assert abs(g[1] - rc.SIN_PIX) < 1e-3, (t, g)
    np.savez_compressed(rc.OUT / "mcd_bits.npz", **res)
    allm = sorted(set().union(*months.values()))
    rc.write_json(rc.OUT / "mcd_bits_meta.json", {"months_per_tile": {t: len(v) for t, v in months.items()},
                                                   "first": allm[0], "last": allm[-1],
                                                   "missing_by_tile": {t: sorted(set(allm) - v) for t, v in months.items()},
                                                   "geotransforms": geo, "computed_utc": rc.utc_now()})


def load_mcd_bits(kind: str = "burned") -> np.ndarray:
    z = np.load(rc.OUT / "mcd_bits.npz")
    return np.stack([z[f"{t}_{kind}"] for t in rc.MCD_TILES])


def mcd_lookup(stack: np.ndarray, lat, lon):
    """Annual bits of the MCD64A1 pixel holding each point; 0 where no tile of ours covers it."""
    h, v, row, col = rc.sinusoidal_index(lat, lon)
    tid = np.full(h.shape, -1, np.int32)
    for i, t in enumerate(rc.MCD_TILES):
        tid[(h == int(t[1:3])) & (v == int(t[4:6]))] = i
    out = np.zeros(h.shape, np.uint32)
    ok = tid >= 0
    out[ok] = stack[tid[ok], row[ok], col[ok]]
    return out


# ── RE-G2 ───────────────────────────────────────────────────────────────────────────────────────────────────────
def island_raster(west=94.0, east=120.0, south=-9.6, north=7.2, res=0.0025):
    """Island code per 0.0025-degree pixel from the case's ADM1 polygons: 1 Sumatra, 2 Kalimantan, 3 Java-Bali."""
    import pyarrow.parquet as pq
    t = pq.read_table(rc.GCS / "adm1.parquet").to_pandas()
    t = t[t["country"] == "IDN"]
    drv = ogr.GetDriverByName("Memory")
    src = drv.CreateDataSource("adm")
    srs = osr.SpatialReference()
    srs.ImportFromEPSG(4326)
    srs.SetAxisMappingStrategy(osr.OAMS_TRADITIONAL_GIS_ORDER)
    lyr = src.CreateLayer("adm", srs, ogr.wkbMultiPolygon)
    lyr.CreateField(ogr.FieldDefn("code", ogr.OFTInteger))
    for _, r in t.iterrows():
        code = 1 if r["adm1_name"] in SUMATRA else 2 if r["adm1_name"] in KALIMANTAN else \
            3 if r["adm1_name"] in JAVA_BALI else 0
        if code == 0:
            continue
        f = ogr.Feature(lyr.GetLayerDefn())
        f.SetField("code", code)
        f.SetGeometry(ogr.CreateGeometryFromWkb(bytes(r["geometry"])))
        lyr.CreateFeature(f)
    nx, ny = round((east - west) / res), round((north - south) / res)
    mem = gdal.GetDriverByName("MEM").Create("", nx, ny, 1, gdal.GDT_Byte)
    mem.SetGeoTransform((west, res, 0, north, 0, -res))
    mem.SetProjection(srs.ExportToWkt())
    gdal.RasterizeLayer(mem, [1], lyr, options=["ATTRIBUTE=code"])
    return mem.GetRasterBand(1).ReadAsArray(), (west, north, res)


def g2() -> None:
    isl, (iw, inn, ires) = island_raster()
    vb = load_mcd_bits("vetrita")
    cal = load_mcd_bits("burned")
    nyr = 18
    peat_area = np.zeros(4)
    burned_v = np.zeros((4, nyr))           # accumulated per island and year, Vetrita's window
    burned_c = np.zeros((4, nyr))           # calendar 2001-2018
    for t in ("10N_090E", "10N_100E", "10N_110E", "00N_090E", "00N_100E", "00N_110E"):
        ds = gdal.Open(str(GFW_DIR / f"{t}.tif"))
        gt = ds.GetGeoTransform()
        b = ds.GetRasterBand(1)
        step = 250                                   # at most 10 M pixels a window, so peat-dense rows stay small
        for r0 in range(0, ds.RasterYSize, step):
            n = min(step, ds.RasterYSize - r0)
            top = gt[3] + r0 * gt[5]
            if top - n * gt[1] > 7.2 or top < -9.6:
                continue
            a = b.ReadAsArray(0, r0, ds.RasterXSize, n)
            nz = np.flatnonzero(a == 1)
            if nz.size == 0:
                continue
            r = nz // ds.RasterXSize
            c = nz - r * ds.RasterXSize
            lat = top - (r + 0.5) * gt[1]
            lon = gt[0] + (c + 0.5) * gt[1]
            iy = np.floor((inn - lat) / ires).astype(np.int64)
            ix = np.floor((lon - iw) / ires).astype(np.int64)
            ok = (iy >= 0) & (iy < isl.shape[0]) & (ix >= 0) & (ix < isl.shape[1])
            code = np.zeros(nz.size, np.int64)
            code[ok] = isl[iy[ok], ix[ok]]
            keep = code > 0
            if not keep.any():
                continue
            r, lat, lon, code = r[keep], lat[keep], lon[keep], code[keep]
            area = rc.row_areas_m2(top, gt[1], n, gt[1])[r] / 1e4
            peat_area += np.bincount(code, weights=area, minlength=4)
            bv = mcd_lookup(vb, lat, lon)
            bc = mcd_lookup(cal, lat, lon)
            for k in range(nyr):
                burned_v[:, k] += np.bincount(code, weights=area * ((bv >> np.uint32(k)) & 1), minlength=4)
                burned_c[:, k] += np.bincount(code, weights=area * ((bc >> np.uint32(k)) & 1), minlength=4)
        rc.log(f"  g2 {t}: peat so far {peat_area[1:] / 1e6} Mha")
    pub = {"Kalimantan": 28.0, "Sumatra": 45.0}
    res = {}
    for name, code in (("Sumatra", 1), ("Kalimantan", 2)):
        acc_v = burned_v[code].sum()
        fri = peat_area[code] / (acc_v / 17.25)
        acc_c = burned_c[code].sum()
        p1 = burned_v[code, :7].sum()               # Jul 2001 - Dec 2007: 6.5 years
        p2 = burned_v[code, 7:].sum()               # 2008 - Sep 2018: 10.75 years
        res[name] = {"peat_mha": round(peat_area[code] / 1e6, 4),
                     "accumulated_burned_share": round(acc_v / peat_area[code], 4),
                     "apab_pct": round(100 * acc_v / 17.25 / peat_area[code], 3),
                     "fri_years": round(float(fri), 2), "published_fri_years": pub[name],
                     "deviation": round(float(fri / pub[name] - 1), 4),
                     "fri_calendar_2001_2018_years": round(float(peat_area[code] / (acc_c / 18)), 2),
                     "fri_2001_2007_years": round(float(peat_area[code] / (p1 / 6.5)), 2),
                     "fri_2008_2018_years": round(float(peat_area[code] / (p2 / 10.75)), 2),
                     "burned_peat_by_year_kha": {str(2001 + k): round(burned_v[code, k] / 1e3, 1) for k in range(nyr)}}
    ok = all(abs(res[k]["deviation"]) <= 0.30 for k in res)
    meta = __import__("json").loads((rc.OUT / "mcd_bits_meta.json").read_text())
    out = {
        "id": "RE-G2", "status": "pass" if ok else "fail",
        "value": {"kalimantan_fri_years": res["Kalimantan"]["fri_years"], "sumatra_fri_years": res["Sumatra"]["fri_years"]},
        "ci": None,
        "pass_mark": "Within +-30% of Vetrita and Cochrane's peat fire-return intervals 2001-2018: 28 years "
                     "Kalimantan, 45 Sumatra (both)",
        "islands": res,
        "published": {"source": "Vetrita & Cochrane 2020, Remote Sensing 12(1):5, doi:10.3390/rs12010005, Table 2",
                      "kalimantan": {"fri_years": 28, "accumulated_burned_share": 0.623, "peat_mha": 5.8},
                      "sumatra": {"fri_years": 45, "accumulated_burned_share": 0.383, "peat_mha": 7.2},
                      "their_inputs": "MCD64A1 Collection 6, July 2001 - September 2018 (207 months, 17.25 years); "
                                      "Wetlands International peat map"},
        "inputs": [
            {"dataset": "MCD64A1 v061 MODIS burned area, monthly 500 m, Burn Date layer", "version": "061",
             "doi": "10.5067/MODIS/MCD64A1.061", "dates": "July 2001 - September 2018 (and calendar 2001-2018)",
             "url": "https://e4ftl01.cr.usgs.gov/MOTA/MCD64A1.061/ (via NASA Earthdata; shared copy by the land track)",
             "tiles": list(rc.MCD_TILES), "months_available": meta["first"] + " to " + meta["last"]},
            {"dataset": "Global peatland extent (GFW peat composite; Miettinen et al. 2016 with Gumbricht et al. 2017 "
                        "for Indonesia)", "version": "gfw_peatlands v20230315", "dates": "static",
             "url": "https://data-api.globalforestwatch.org/dataset/gfw_peatlands/v20230315", "licence": "CC BY 4.0"},
            {"dataset": "geoBoundaries ADM1 (the case's adm1.parquet)", "version": "gbOpen, simplified 0.005 deg",
             "url": "https://www.geoboundaries.org", "licence": "CC BY 4.0"}],
        "notes": ("Vetrita & Cochrane's method, our inputs: MCD64A1 v061 (they used Collection 6) and the GFW peat "
                  "composite (they used the Wetlands International map), as the spec requires. Burned = Burn Date 1-366 "
                  "(a burned pixel is by definition a valid land observation, so their QA filter is implied; the "
                  "shared files keep the Burn Date layer only). A pixel counts once per calendar year. Their window "
                  "(July 2001 - September 2018, 17.25 years) decides; the calendar 2001-2018 reading (18 years) and "
                  "their two sub-periods are reported. Burned peat area = GFW peat area (30 m, exact pixel areas) "
                  "inside burned 500 m pixels. Islands by the case's ADM1 polygons at 0.0025 degrees; Sumatra includes "
                  "Bangka-Belitung and Riau Islands. Whole islands, not only the 1,539 cells, since the published "
                  "figures are island-wide. If this gate fails, the MCD64A1-based claims stop: RE-P4, RE-P5, RE-P6 "
                  "(and RE-P1 to RE-P3 if RE-G3 made MCD64A1 their burn source); under the spec's table every "
                  "question-5 claim waits for RE-G1 and RE-G2."),
        "computed_utc": rc.utc_now(),
    }
    rc.write_json(rc.CHECKS / "RE-G2.json", out)
    rc.log(f"RE-G2 {out['status']}: {out['value']}")


if __name__ == "__main__":
    {"g1": g1, "g3": g3, "mcdbits": mcdbits, "g2": g2}[sys.argv[1]]()
