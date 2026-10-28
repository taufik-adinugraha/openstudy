"""The 30 m pass: one sweep over the 15 tiles that writes the sufficient statistics behind L-3, C3-2, KF-1, KF-3,
F-1 and the measures M-1 to M-5. Nothing here is a result; rv_checks.py turns these tables into outcomes.

    python3 -I pipeline/rv_pass.py [TILE ...]     (default: every tile not yet done; data/revamp/pass/<tile>_*.parquet)

Per 0.5-degree block, every pixel that is old-growth in 2001 or has UMD loss (spec "Definitions") is read with:
  loss year (UMD v1.13 year__tcd30_2000), old-growth (the 2001 primary map), peat (GFW composite v20230315),
  GLAD fire code (Tyukavina et al., 2001-25 certainty mosaic: 1 non-fire, 2-4 fire low-high, 0 no data),
  driver class (Sims et al. v1.3, the 0.01-degree cell holding the pixel), oil palm in 2021 (Descals et al. 2024
  extent, nearest neighbour at the pixel centre), province and regency (pixel centre inside the polygon), and the
  KF-3 distance band (rv_dist.py). Areas are exact WGS84 pixel areas.
Tables written per tile:
  admin  ha by province, regency, loss year (0 = none), old-growth, fire code, driver class, peat
         (fire code and driver class are kept for loss pixels only; standing pixels carry 0)
  hero   old-growth loss ha by 0.05-degree cell and year (M-5)
  cells  old-growth loss ha by year and fire code in the fire-haze case's 0.25-degree cells (centred on multiples
         of 0.25 degrees, half a cell off this pass's own cells), for KF-1 on that case's study area
  kf3    ha of old-growth standing at the end of 2014, by 0.25-degree cell, peat, distance band, KF-3 group and
         planted (oil palm in 2021); groups: 0 standing through 2016, 1 burned (loss 2015-16, fire code 3-4),
         2 cleared without fire (code 1), 3 low-certainty fire (code 2), 4 loss 2015-16 with no fire record (code 0)
"""
from __future__ import annotations

import json
import sys
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd
from osgeo import gdal, ogr

sys.path.insert(0, str(Path(__file__).resolve().parent))
import rv_common as rc  # noqa: E402
from rv_dist import DIST, loss_base  # noqa: E402

gdal.UseExceptions()
ogr.UseExceptions()
gdal.SetCacheMax(256 * 1024 * 1024)
PASS = rc.OUT / "pass"
GPKG = rc.OUT / "boundaries.gpkg"


# ── inputs ──────────────────────────────────────────────────────────────────────────────────────────────────────
def descals_vrt() -> str:
    """A VRT over the Descals 2024 extent tiles that touch Indonesia, extracted once from the fire-haze copy."""
    vrt = rc.OUT / "descals_extent_2021.vrt"
    if vrt.exists():
        return str(vrt)
    box = (94.0, -12.0, 142.0, 7.0)
    dest = rc.RAWV / "descals_extent"
    dest.mkdir(parents=True, exist_ok=True)
    got = []
    with zipfile.ZipFile(rc.DESCALS_EXTENT_ZIP) as z:
        for n in sorted(x for x in z.namelist() if x.endswith(".tif")):
            info = gdal.Info(f"/vsizip/{rc.DESCALS_EXTENT_ZIP}/{n}", format="json")
            (w, n_), (e, s) = info["cornerCoordinates"]["upperLeft"], info["cornerCoordinates"]["lowerRight"]
            if e < box[0] or w > box[2] or n_ < box[1] or s > box[3]:
                continue
            out = dest / Path(n).name
            if not out.exists():
                with z.open(n) as src, open(out, "wb") as dst:
                    dst.write(src.read())
            got.append(str(out))
    gdal.BuildVRT(str(vrt), got)
    rc.write_json(dest / "manifest.json", {"source": str(rc.DESCALS_EXTENT_ZIP), "tiles": len(got),
                                           "what": "Descals et al. 2024 oil palm extent 2021 (1 industrial, "
                                                   "2 smallholder), Zenodo 13379129 v1.2, CC BY 4.0"})
    rc.log(f"  Descals extent: {len(got)} tiles touch Indonesia")
    return str(vrt)


class Grid:
    """A source raster on a coarser or offset grid, read as a whole-pixel window aligned to the tile."""

    def __init__(self, path: str, band: int = 1):
        self.ds = gdal.Open(path)
        self.gt = self.ds.GetGeoTransform()
        self.band = self.ds.GetRasterBand(band)

    def offset(self, west: float, north: float) -> tuple[float, float]:
        return (west - self.gt[0]) / self.gt[1], (north - self.gt[3]) / self.gt[5]


def fire_window(fire: Grid, west: float, north: float, x: int, y: int) -> np.ndarray:
    """GLAD's mosaic shares the UMD 0.00025-degree grid; checked once per tile in main()."""
    c0, r0 = fire.offset(west, north)
    c0, r0 = int(round(c0)) + x, int(round(r0)) + y
    w, h = rc.BLOCK, rc.BLOCK
    out = np.zeros((h, w), dtype=np.uint8)
    xs, ys = max(c0, 0), max(r0, 0)
    xe, ye = min(c0 + w, fire.ds.RasterXSize), min(r0 + h, fire.ds.RasterYSize)
    if xe > xs and ye > ys:
        out[ys - r0:ye - r0, xs - c0:xe - c0] = fire.band.ReadAsArray(xs, ys, xe - xs, ye - ys)
    return out


def warp_near(src: str, west: float, north: float) -> np.ndarray:
    """Nearest neighbour at the 30 m pixel centres of one block (spec: other layers read at the pixel centre)."""
    e, s = west + rc.BLOCK * rc.PX, north - rc.BLOCK * rc.PX
    # No no-data on either side: 0 is a real value (not palm), and a no-data of 0 makes GDAL rewrite every source
    # 0 as 1 ("to avoid being treated as NoData"). Pixels no source tile covers start at 0.
    ds = gdal.Warp("", src, format="MEM", outputBounds=(west, s, e, north), xRes=rc.PX, yRes=rc.PX,
                   resampleAlg="near", outputType=gdal.GDT_Byte, srcNodata="None", dstNodata="None",
                   warpOptions=["INIT_DEST=0"], multithread=False)
    a = ds.GetRasterBand(1).ReadAsArray()
    return a


_GPKG = None


def rasterize(layer_name: str, field: str, west: float, north: float, dtype) -> np.ndarray:
    global _GPKG
    if _GPKG is None:
        _GPKG = ogr.Open(str(GPKG))
    lyr = _GPKG.GetLayerByName(layer_name)
    e, s = west + rc.BLOCK * rc.PX, north - rc.BLOCK * rc.PX
    lyr.SetSpatialFilterRect(west, s, e, north)
    mem = gdal.GetDriverByName("MEM").Create("", rc.BLOCK, rc.BLOCK, 1,
                                             gdal.GDT_UInt16 if dtype == np.uint16 else gdal.GDT_Byte)
    mem.SetGeoTransform((west, rc.PX, 0, north, 0, -rc.PX))
    mem.SetProjection('GEOGCS["WGS 84",DATUM["WGS_1984",SPHEROID["WGS 84",6378137,298.257223563]],'
                      'PRIMEM["Greenwich",0],UNIT["degree",0.0174532925199433]]')
    gdal.RasterizeLayer(mem, [1], lyr, options=[f"ATTRIBUTE={field}"])
    lyr.SetSpatialFilter(None)
    return mem.GetRasterBand(1).ReadAsArray().astype(dtype)


def driver_classes(drv: Grid) -> dict:
    """Class codes from the file itself (spec C3-2), before any loss is summed."""
    desc = {i: drv.ds.GetRasterBand(i).GetDescription() for i in range(1, drv.ds.RasterCount + 1)}
    md = {k: v for d in (drv.ds.GetMetadata() or {}, drv.band.GetMetadata() or {}) for k, v in d.items()}
    cats = drv.band.GetCategoryNames() or []
    return {"bands": desc, "metadata": md, "categories": cats, "rat": drv.band.GetDefaultRAT() is not None}


# ── one tile ────────────────────────────────────────────────────────────────────────────────────────────────────
def accumulate(acc: dict, keys: np.ndarray, ha: np.ndarray) -> None:
    if keys.size == 0:
        return
    u, inv = np.unique(keys, return_inverse=True)
    s = np.bincount(inv, weights=ha)
    for k, v in zip(u.tolist(), s.tolist()):
        acc[k] = acc.get(k, 0.0) + v


def process_tile(tile: str, fire: Grid, drv: Grid, palm_vrt: str) -> dict:
    west, north = rc.tile_origin(tile)
    if not (rc.RAW / "tcl30" / f"{tile}.tif").exists() or not (rc.RAW / "primary" / f"{tile}.tif").exists():
        rc.log(f"  {tile}: no loss or primary tile (the old case found none to download); skipped")
        return {"tile": tile, "skipped": "no tile"}
    ds_l = gdal.Open(str(rc.RAW / "tcl30" / f"{tile}.tif"))
    ds_p = gdal.Open(str(rc.RAW / "primary" / f"{tile}.tif"))
    pp = rc.RAW / "peat" / f"{tile}.tif"
    ds_q = gdal.Open(str(pp)) if pp.exists() else None
    base = loss_base(ds_l)
    for ds in (ds_l, ds_p) + ((ds_q,) if ds_q else ()):
        gt = ds.GetGeoTransform()
        assert ds.RasterXSize == rc.NPX and abs(gt[0] - west) < 1e-9 and abs(gt[3] - north) < 1e-9, tile
    fc, fr = fire.offset(west, north)
    assert abs(fc - round(fc)) < 1e-3 and abs(fr - round(fr)) < 1e-3, f"GLAD fire grid offset {fc} {fr}"
    dc0, dr0 = drv.offset(west, north)
    assert abs(dc0 - round(dc0)) < 1e-3 and abs(dr0 - round(dr0)) < 1e-3, f"driver grid offset {dc0} {dr0}"
    dc0, dr0 = int(round(dc0)), int(round(dr0))
    band_map = np.load(DIST / f"{tile}_band.npy", mmap_mode="r")

    admin, hero, cells, kf3 = {}, {}, {}, {}
    nb = rc.NPX // rc.BLOCK
    for br in range(nb):
        areas = rc.row_areas_ha(north - br * rc.BLOCK * rc.PX, rc.PX, rc.BLOCK, rc.PX)
        for bc in range(nb):
            x, y = bc * rc.BLOCK, br * rc.BLOCK
            prim = ds_p.GetRasterBand(1).ReadAsArray(x, y, rc.BLOCK, rc.BLOCK)
            loss = ds_l.GetRasterBand(1).ReadAsArray(x, y, rc.BLOCK, rc.BLOCK).astype(np.int16)
            if base == 0:
                loss = np.where(loss > 0, loss - 2000, 0).astype(np.int16)
            sel = (prim == 1) | (loss > 0)
            if not sel.any():
                continue
            bw, bn = west + x * rc.PX, north - y * rc.PX
            prov = rasterize("adm1", "pid", bw, bn, np.uint8)
            sel &= prov > 0                                   # Indonesia: pixel centre inside a province
            if not sel.any():
                continue
            reg = rasterize("adm2", "rid", bw, bn, np.uint16)
            peat = (ds_q.GetRasterBand(1).ReadAsArray(x, y, rc.BLOCK, rc.BLOCK) == 1) if ds_q else \
                np.zeros_like(sel)
            fcode = fire_window(fire, west, north, x, y)
            dcls = drv.cls.ReadAsArray(dc0 + x // rc.DRV_PX, dr0 + y // rc.DRV_PX,
                                        rc.BLOCK // rc.DRV_PX, rc.BLOCK // rc.DRV_PX)
            dcls = np.repeat(np.repeat(dcls, rc.DRV_PX, axis=0), rc.DRV_PX, axis=1)
            palm = warp_near(palm_vrt, bw, bn)
            k = rc.BLOCK // rc.DIST_BLOCK
            band = np.asarray(band_map[br * k:(br + 1) * k, bc * k:(bc + 1) * k])
            band = np.repeat(np.repeat(band, rc.DIST_BLOCK, axis=0), rc.DIST_BLOCK, axis=1)

            r_, c_ = np.nonzero(sel)
            ha = areas[r_]
            og = prim[r_, c_].astype(np.int64)
            yr = loss[r_, c_].astype(np.int64)                # 0 = no loss, 1..25 = 2001..2025
            lossp = yr > 0
            fz = np.where(lossp, fcode[r_, c_], 0).astype(np.int64)
            dz = np.where(lossp, np.clip(dcls[r_, c_], 0, 15), 0).astype(np.int64)
            pz = peat[r_, c_].astype(np.int64)
            pid = prov[r_, c_].astype(np.int64)
            rid = reg[r_, c_].astype(np.int64)
            # admin: pid 6 bits | rid 10 | year 5 | og 1 | fire 3 | driver 4 | peat 1
            key = ((((((pid << 10 | rid) << 5 | yr) << 1 | og) << 3 | fz) << 4 | dz) << 1 | pz)
            accumulate(admin, key, ha)
            gr, gc = y + r_, x + c_                           # tile-global row and column
            m = (og == 1) & lossp
            hc = (gr[m] // rc.HERO_CELL) * (rc.NPX // rc.HERO_CELL) + gc[m] // rc.HERO_CELL
            accumulate(hero, hc * 32 + yr[m], ha[m])
            cc = (gr // rc.CELL) * (rc.NPX // rc.CELL) + gc // rc.CELL
            # KF-1 on the fire-haze study area: that case's cells are centred on multiples of 0.25 degrees
            fr = np.floor((north - (gr[m] + 0.5) * rc.PX + 0.125) / 0.25).astype(np.int64) + 400
            fc = np.floor((west + (gc[m] + 0.5) * rc.PX + 0.125) / 0.25).astype(np.int64) + 800
            accumulate(cells, ((fr * 2000 + fc) * 32 + yr[m]) * 8 + fz[m], ha[m])
            # KF-3: old-growth standing at the end of 2014 (no loss, or loss in 2015 or later)
            s14 = (og == 1) & ((yr == 0) | (yr >= rc.KF3["forest_end"] - 2000 + 1))
            in1516 = (yr >= rc.KF3["loss_years"][0] - 2000) & (yr <= rc.KF3["loss_years"][1] - 2000)
            grp = np.full(yr.shape, -1, dtype=np.int64)
            grp[s14 & ((yr == 0) | (yr > rc.KF3["standing_through"] - 2000))] = 0
            grp[s14 & in1516 & ((fz == 3) | (fz == 4))] = 1
            grp[s14 & in1516 & (fz == 1)] = 2
            grp[s14 & in1516 & (fz == 2)] = 3
            grp[s14 & in1516 & (fz == 0)] = 4
            m3 = grp >= 0
            planted = ((palm[r_, c_] == 1) | (palm[r_, c_] == 2)).astype(np.int64)
            bz = band[r_, c_].astype(np.int64)
            k3 = (((cc[m3] * 2 + pz[m3]) * 4 + bz[m3]) * 8 + grp[m3]) * 2 + planted[m3]
            accumulate(kf3, k3, ha[m3])
            del r_, c_, ha, og, yr, fz, dz, pz, pid, rid, key, gr, gc
        rc.log(f"    {tile} row {br + 1}/{nb}")

    def unpack_admin(k: int) -> dict:
        pz = k & 1; k >>= 1
        dz = k & 15; k >>= 4
        fz = k & 7; k >>= 3
        og = k & 1; k >>= 1
        yr = k & 31; k >>= 5
        rid = k & 1023; k >>= 10
        return {"pid": k, "rid": rid, "year": 2000 + yr if yr else 0, "og": og, "fire": fz, "driver": dz, "peat": pz}

    PASS.mkdir(parents=True, exist_ok=True)
    pd.DataFrame([{**unpack_admin(k), "ha": v} for k, v in admin.items()]).to_parquet(PASS / f"{tile}_admin.parquet")
    pd.DataFrame([{"tile": tile, "hcell": k // 32, "year": 2000 + k % 32, "ha": v} for k, v in hero.items()]
                 ).to_parquet(PASS / f"{tile}_hero.parquet")
    pd.DataFrame([{"clat": ((k // 256) // 2000 - 400) * 0.25, "clon": ((k // 256) % 2000 - 800) * 0.25,
                   "year": 2000 + (k // 8) % 32, "fire": k % 8, "ha": v}
                  for k, v in cells.items()]).to_parquet(PASS / f"{tile}_cells.parquet")
    pd.DataFrame([{"tile": tile, "cell": k // 128, "peat": (k // 64) % 2, "band": (k // 16) % 4,
                   "group": (k // 2) % 8, "planted": k % 2, "ha": v} for k, v in kf3.items()]
                 ).to_parquet(PASS / f"{tile}_kf3.parquet")
    return {"tile": tile, "admin_rows": len(admin), "loss_base": base, "peat_tile": ds_q is not None}


def main(argv: list[str]) -> None:
    tiles = argv or [t for t in rc.TILES if not (PASS / f"{t}.done.json").exists()]
    fire = Grid(str(rc.RAWV / "glad_fire" / Path(rc.GLAD_FIRE_URL).name))
    drv = Grid(str(rc.RAWV / "drivers" / rc.SIMS["name"]))
    drv.cls = drv.ds.GetRasterBand(rc.SIMS_CLASS_BAND)
    meta = {"driver_file": driver_classes(drv), "fire_geotransform": fire.gt, "driver_geotransform": drv.gt,
            "driver_class_band": rc.SIMS_CLASS_BAND, "driver_codes_assumed": rc.SIMS_CODES}
    rc.write_json(rc.OUT / "pass_inputs.json", meta)
    if not rc.SIMS_CONFIRMED:
        raise SystemExit("read data/revamp/pass_inputs.json: confirm the drivers map's class band and codes in "
                         "rv_common.py (SIMS_CLASS_BAND, SIMS_CODES, SIMS_CONFIRMED) before any loss is summed")
    palm = descals_vrt()
    for t in tiles:
        rc.log(f"tile {t}")
        info = process_tile(t, fire, drv, palm)
        (PASS / f"{t}.done.json").write_text(json.dumps({**info, "written": rc.utc_now()}))


if __name__ == "__main__":
    main(sys.argv[1:])
