"""KF-4: what land burned in 2019 had become by 2025 (BNPB's "80% of burned land becomes plantation").

    python3 -I pipeline/rv_kf4.py            (data/revamp/kf4.parquet)

Spec KF-4: land burned in 2019 (a 2019 value of 1 or more in Gaveau, Descals & Salim 2026's Sentinel-2 map), all of
Indonesia, on MapBiomas Indonesia Collection 5's own 30 m grid, with the burned map read at the pixel centres
(nearest neighbour). For each burned pixel inside a province: its MapBiomas group in 2018 and in 2025 (the fire-haze
case's groups, rv_common.MB_GROUPS). Hectares by 0.25-degree cell (bootstrap unit), island, 2018 group and 2025
group. Group ids: 0 water or no data, 1 forest, 2 shrub-fern, 3 oil palm, 4 pulpwood, 5 farm, 6 other, 7 a code in
no published Indonesian legend (reported).
"""
from __future__ import annotations

import sys
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd
from osgeo import gdal, ogr

sys.path.insert(0, str(Path(__file__).resolve().parent))
import rv_common as rc  # noqa: E402
from rv_pass import GPKG, accumulate  # noqa: E402

gdal.UseExceptions()
ogr.UseExceptions()
W = 3_000                                         # window edge in MapBiomas pixels (about 0.81 degrees)
GROUP_ID = {"forest": 1, "shrub_fern": 2, "oil_palm": 3, "pulpwood": 4, "farm": 5, "other": 6}


def lut() -> np.ndarray:
    t = np.full(256, 7, dtype=np.uint8)
    for c in rc.MB_WATER_NODATA:
        t[c] = 0
    for g, codes in rc.MB_GROUPS.items():
        for c in codes:
            t[c] = GROUP_ID[g]
    return t


def ttm_path(year: int) -> Path:
    dest = rc.RAWV / "ttm"
    tif = dest / f"IDN_BurnedAreaAnnual_{year}_TTM.tif"
    if not tif.exists():
        dest.mkdir(parents=True, exist_ok=True)
        with zipfile.ZipFile(str(rc.TTM_ZIP).format(y=year)) as z:
            for n in (tif.name, tif.name.replace(".tif", ".tfw")):
                z.extract(n, dest)
    return tif


def rasterize_pid(gt: tuple, w: int, h: int) -> np.ndarray:
    src = ogr.Open(str(GPKG))
    lyr = src.GetLayerByName("adm1")
    lyr.SetSpatialFilterRect(gt[0], gt[3] + h * gt[5], gt[0] + w * gt[1], gt[3])
    mem = gdal.GetDriverByName("MEM").Create("", w, h, 1, gdal.GDT_Byte)
    mem.SetGeoTransform(gt)
    mem.SetProjection('GEOGCS["WGS 84",DATUM["WGS_1984",SPHEROID["WGS 84",6378137,298.257223563]],'
                      'PRIMEM["Greenwich",0],UNIT["degree",0.0174532925199433]]')
    gdal.RasterizeLayer(mem, [1], lyr, options=["ATTRIBUTE=pid"])
    return mem.GetRasterBand(1).ReadAsArray()


def main() -> None:
    mb = rc.RAWV / "mapbiomas"
    d18 = gdal.Open(str(mb / rc.MB_LULC.format(y=rc.KF4["before_year"]).rsplit("/", 1)[-1]))
    d25 = gdal.Open(str(mb / rc.MB_LULC.format(y=rc.KF4["after_year"]).rsplit("/", 1)[-1]))
    gt = d18.GetGeoTransform()
    assert d25.GetGeoTransform() == gt and d25.RasterXSize == d18.RasterXSize, "MapBiomas years on different grids"
    ttm = str(ttm_path(rc.KF4["burn_year"]))
    names = rc.province_names()
    island_id = {isl: i + 1 for i, isl in enumerate(rc.ISLANDS)}
    pid_island = np.zeros(256, dtype=np.int64)
    for i, n in enumerate(names):
        pid_island[i + 1] = island_id[rc.island_of(n)]
    t = lut()
    acc = {}
    nx, ny = d18.RasterXSize, d18.RasterYSize
    for y0 in range(0, ny, W):
        h = min(W, ny - y0)
        north = gt[3] + y0 * gt[5]
        areas = rc.row_areas_ha(north, -gt[5], h, gt[1])
        lat = north + (np.arange(h) + 0.5) * gt[5]
        for x0 in range(0, nx, W):
            w = min(W, nx - x0)
            west = gt[0] + x0 * gt[1]
            wgt = (west, gt[1], 0.0, north, 0.0, gt[5])
            # No no-data on either side (0 is "not burned"; see rv_pass.warp_near); the TIF has a world file only
            burned = gdal.Warp("", ttm, format="MEM", outputBounds=(west, north + h * gt[5], west + w * gt[1], north),
                               width=w, height=h, resampleAlg="near", srcNodata="None", dstNodata="None",
                               warpOptions=["INIT_DEST=0"], multithread=False, srcSRS="EPSG:4326",
                               dstSRS="EPSG:4326")
            b = burned.GetRasterBand(1).ReadAsArray() >= 1
            if not b.any():
                continue
            g18 = t[d18.GetRasterBand(1).ReadAsArray(x0, y0, w, h)]
            g25 = t[d25.GetRasterBand(1).ReadAsArray(x0, y0, w, h)]
            pid = rasterize_pid(wgt, w, h)
            r_, c_ = np.nonzero(b & (pid > 0))
            if r_.size == 0:
                continue
            lon = west + (c_ + 0.5) * gt[1]
            ilat = np.floor((lat[r_] + 90.0) / 0.25).astype(np.int64)
            ilon = np.floor((lon + 180.0) / 0.25).astype(np.int64)
            cell = ilat * 1440 + ilon
            key = ((cell * 8 + pid_island[pid[r_, c_]]) * 8 + g18[r_, c_]) * 8 + g25[r_, c_]
            accumulate(acc, key, areas[r_])
        rc.log(f"  kf4 rows {y0 + h}/{ny}")
    df = pd.DataFrame([{"cell": k // 512, "island": (k // 64) % 8, "g18": (k // 8) % 8, "g25": k % 8, "ha": v}
                       for k, v in acc.items()])
    df.to_parquet(rc.OUT / "kf4.parquet")
    rc.write_json(rc.OUT / "kf4_meta.json", {
        "islands": island_id, "groups": GROUP_ID, "mapbiomas_geotransform": gt, "ttm": ttm,
        "rule": "spec KF-4; this module's docstring", "written": rc.utc_now(), "code": rc.code_hashes()})


if __name__ == "__main__":
    main()
