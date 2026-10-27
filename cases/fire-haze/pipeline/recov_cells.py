"""Per-cell sufficient statistics for RE-P1 to RE-P6 (spec/revamp-2026-10.md), one pass over the study's 1,539 cells.

    python3 -I pipeline/recov_cells.py          (writes data/recovery/cells_stats.parquet)

Grid: MapBiomas Indonesia's own 30 m grid (0.000269494585 degrees), which MapBiomas Fire, MapBiomas land cover and
the JRC TMF tiles all share exactly, so none of them is resampled. Pixels belong to the 0.25-degree cell holding their
centre. Other layers are read by nearest neighbour at the pixel centres: the GFW peat composite (0.00025 degrees),
PEATGRIDS (1 km), the Sentinel-2 burn-year bitmask written by RE-G1 (20 m) and MCD64A1 (500 m sinusoidal, through
its annual flags, data/recovery/mcd_bits.npz). Areas are exact WGS84 pixel areas, in hectares.

Fixed before any check was computed (also written into each check's notes):
- Land: MapBiomas land cover 2014 not 0 (no data, which is also everything outside Indonesia), 27 (not observed),
  26/31/33 (water, aquaculture, river-lake-ocean).
- Classes (MapBiomas Collection 5 codes, grouped by the MapBiomas legend's level 1; codes 80 and 92 are not in any
  published Indonesian legend and go to 'other'): forest 3, 5, 6, 49, 76; shrub-fern (natural non-forest) 10-13, 29,
  32, 50, 66; oil palm 35; pulpwood 9; farm 14, 15, 18-21, 36, 39-41, 46-48, 62; other 22-25, 30, 75, 80, 92.
- Forest: primary = the MapBiomas forest group; sensitivity = JRC TMF annual change 1, 2 or 4 (undisturbed,
  degraded, regrowth).
- Peat: primary = GFW composite (pixel value 1); sensitivity = PEATGRIDS thickness > 0.05 m (the case's own rule).
  The ministry's KHG tiles could not serve (they draw only about 1.8 Mha of KHG over the study area).
- Burn records: MapBiomas Fire C2 (2000-2024, 30 m), MCD64A1 v061 (2001 to August 2026, 500 m), Gaveau, Descals &
  Salim 2026 (2019-2024, 20 m). A burn in year y = any burn mapped in calendar year y.
"""
from __future__ import annotations

import sys
import time
from pathlib import Path

import numpy as np
from osgeo import gdal

sys.path.insert(0, str(Path(__file__).resolve().parent))
import recov_common as rc  # noqa: E402
from recov_gates import MB_FIRE, load_mcd_bits, mcd_lookup, cell_window, read_clipped  # noqa: E402

gdal.UseExceptions()
gdal.SetCacheMax(256 * 1024 * 1024)

LULC = rc.RAW / "mapbiomas" / "lulc_c5" / "coverage-indonesia_classification_{y}.tif"
PEATGRIDS = rc.SHARED / "peatgrids" / "global_peatThickness_v1.tif"
TTM_BITS = rc.OUT / "ttm_bits_2019_2024_studybox.tif"
CLASSES = ["water_or_nodata", "forest", "shrub_fern", "oil_palm", "pulpwood", "farm", "other"]

GROUP = np.zeros(256, np.uint8)
for _c in (3, 5, 6, 49, 76):
    GROUP[_c] = 1
for _c in (10, 11, 12, 13, 29, 32, 50, 66):
    GROUP[_c] = 2
GROUP[35] = 3
GROUP[9] = 4
for _c in (14, 15, 18, 19, 20, 21, 36, 39, 40, 41, 46, 47, 48, 62):
    GROUP[_c] = 5
for _c in (22, 23, 24, 25, 30, 75, 80, 92):
    GROUP[_c] = 6
KNOWN = set(np.flatnonzero(GROUP).tolist()) | {0, 26, 27, 31, 33}


def build_vrts() -> None:
    for y in (2014, 2025):
        p = rc.OUT / f"tmf_{y}.vrt"
        if not p.exists():
            gdal.BuildVRT(str(p), sorted(str(f) for f in (rc.RAW / "tmf").glob(f"*/AnnualChange_{y}.tif")))
    p = rc.OUT / "gfw_peat.vrt"
    if not p.exists():
        gdal.BuildVRT(str(p), sorted(str(f) for f in (rc.SHARED / "gfw_peat").glob("*.tif")))


def sample(band, gt, lat, lon, fill, dtype):
    """Nearest-neighbour values of a north-up raster at every (lat row, lon column) pair."""
    cols = np.floor((lon - gt[0]) / gt[1]).astype(np.int64)
    rows = np.floor((gt[3] - lat) / -gt[5]).astype(np.int64)
    c0, r0 = int(cols.min()), int(rows.min())
    win = read_clipped(band, int(cols.max()) + 1 - c0, int(rows.max()) + 1 - r0, c0, r0, fill=fill, dtype=dtype)
    return win[np.ix_(rows - r0, cols - c0)]


def bit(b, base: int, y: int):
    return ((b >> np.uint32(y - base)) & np.uint32(1)).astype(bool)


def anyb(b, base: int, y0: int, y1: int):
    m = 0
    for y in range(y0, y1 + 1):
        m |= 1 << (y - base)
    return (b & np.uint32(m)) != 0


class Sources:
    def __init__(self):
        build_vrts()
        self.mb = [gdal.Open(str(MB_FIRE).format(y=y)) for y in range(2000, 2025)]
        self.gt = self.mb[0].GetGeoTransform()
        for d in self.mb:
            assert np.allclose(d.GetGeoTransform(), self.gt, rtol=0, atol=1e-10)
        self.mbb = [d.GetRasterBand(1) for d in self.mb]
        self.lu = {y: gdal.Open(str(LULC).format(y=y)) for y in (2014, 2025)}
        self.tmf = {y: gdal.Open(str(rc.OUT / f"tmf_{y}.vrt")) for y in (2014, 2025)}
        self.gfw = gdal.Open(str(rc.OUT / "gfw_peat.vrt"))
        self.pg = gdal.Open(str(PEATGRIDS))
        self.ttm = gdal.Open(str(TTM_BITS))
        self.mcd = load_mcd_bits("burned")
        self.unm = load_mcd_bits("unmapped")

    @staticmethod
    def b(ds):
        return ds.GetRasterBand(1), ds.GetGeoTransform()


def cell_stats(S: Sources, clat: float, clon: float) -> dict:
    x, y, xs, ys = cell_window(S.gt, clat, clon)
    res = S.gt[1]
    lon = S.gt[0] + (x + np.arange(xs) + 0.5) * res
    lat = S.gt[3] - (y + np.arange(ys) + 0.5) * res
    rowa = rc.row_areas_m2(S.gt[3] - y * res, res, ys, res) / 1e4
    out: dict = {}
    lu14 = sample(*S.b(S.lu[2014]), lat, lon, 0, np.uint8)
    land2d = (lu14 != 0) & (lu14 != 26) & (lu14 != 27) & (lu14 != 31) & (lu14 != 33)
    out["cell_ha"] = float(rowa.sum() * xs)
    unknown = ~np.isin(lu14, list(KNOWN))
    out["unknown_code_ha"] = float((unknown * rowa[:, None]).sum())
    if not land2d.any():
        return out
    li = np.flatnonzero(land2d)
    w = np.broadcast_to(rowa[:, None], (ys, xs)).ravel()[li]
    out["land_ha"] = float(w.sum())

    def take(a2d):
        return a2d.ravel()[li]

    g14 = GROUP[take(lu14)]
    g25 = GROUP[take(sample(*S.b(S.lu[2025]), lat, lon, 0, np.uint8))]
    t14 = take(sample(*S.b(S.tmf[2014]), lat, lon, 0, np.uint8))
    t25 = take(sample(*S.b(S.tmf[2025]), lat, lon, 0, np.uint8))
    jf14 = (t14 == 1) | (t14 == 2) | (t14 == 4)
    jf25 = (t25 == 1) | (t25 == 2) | (t25 == 4)
    gfw = take(sample(*S.b(S.gfw), lat, lon, 0, np.uint8)) == 1
    pgv = take(sample(*S.b(S.pg), lat, lon, np.nan, np.float32))
    pg = np.nan_to_num(pgv, nan=0.0) > 0.05
    mb2d = np.zeros((ys, xs), np.uint32)
    for k, band in enumerate(S.mbb):
        mb2d |= (read_clipped(band, xs, ys, x, y) == 1).astype(np.uint32) << np.uint32(k)
    mb = take(mb2d)
    lat2 = np.broadcast_to(lat[:, None], (ys, xs)).ravel()[li]
    lon2 = np.broadcast_to(lon[None, :], (ys, xs)).ravel()[li]
    mcd = mcd_lookup(S.mcd, lat2, lon2)
    unm = mcd_lookup(S.unm, lat2, lon2)
    ttm = take(sample(*S.b(S.ttm), lat, lon, 0, np.uint8)).astype(np.uint32)

    out["peat_gfw_ha"] = float(w[gfw].sum())
    out["peat_pg_ha"] = float(w[pg].sum())
    out["forest14_mb_ha"] = float(w[g14 == 1].sum())
    out["forest14_jrc_ha"] = float(w[jf14].sum())
    out["mcd_unmapped_2015_ha"] = float(w[bit(unm, 2001, 2015)].sum())
    out["mcd_unmapped_2026_ha"] = float(w[bit(unm, 2001, 2026)].sum())
    for yy in (2015, 2019, 2026):
        out[f"mcd_burned_{yy}_ha"] = float(w[bit(mcd, 2001, yy)].sum())
    for yy in (2015, 2019):
        out[f"mb_burned_{yy}_ha"] = float(w[bit(mb, 2000, yy)].sum())
    out["ttm_burned_2019_ha"] = float(w[bit(ttm, 2019, 2019)].sum())

    soils = {"gfw": gfw, "pg": pg}
    forests = {"mb": (g14 == 1, g25 == 1), "jrc": (jf14, jf25)}
    srcs = {"mb": (mb, 2000), "mcd": (mcd, 2001)}
    for s, (b, base) in srcs.items():
        b15 = bit(b, base, 2015)
        r9 = anyb(b, base, 2016, 2024)
        r5 = anyb(b, base, 2016, 2020)
        # A1: what became of the 2015 burns (RE-P1, RE-P2, RE-P3)
        for f, (f14, f25) in forests.items():
            pop1 = b15 & f14
            for p, soil in soils.items():
                for sn, sm in (("peat", soil), ("min", ~soil)):
                    m = pop1 & sm
                    out[f"p1_{s}_{f}_{p}_{sn}_n"] = float(w[m].sum())
                    out[f"p1_{s}_{f}_{p}_{sn}_f25"] = float(w[m & f25].sum())
                pop3 = b15 & ~f14 & soil
                out[f"p3_{s}_{f}_{p}_n"] = float(w[pop3].sum())
                out[f"p3_{s}_{f}_{p}_f25"] = float(w[pop3 & f25].sum())
            for rn, rm in (("again", r9), ("notagain", ~r9)):
                m = pop1 & rm
                out[f"p2_{s}_{f}_{rn}_n"] = float(w[m].sum())
                out[f"p2_{s}_{f}_{rn}_f25"] = float(w[m & f25].sum())
        # description: 2025 classes of the 2015 burns that were forest (MapBiomas) in 2014, by soil and re-burn
        f14 = g14 == 1
        for sn, sm in (("peat", gfw), ("min", ~gfw)):
            for rn, rm in (("again", r9), ("notagain", ~r9)):
                m = b15 & f14 & sm & rm
                h = np.bincount(g25[m], weights=w[m], minlength=7)
                for k, cn in enumerate(CLASSES):
                    out[f"d1_{s}_{sn}_{rn}_{cn}"] = float(h[k])
        m = b15 & ~f14 & gfw
        h = np.bincount(g25[m], weights=w[m], minlength=7)
        for k, cn in enumerate(CLASSES):
            out[f"d3_{s}_{cn}"] = float(h[k])
        # A2: five-year re-burn after 2015 (RE-P4), with the 2014 class as description
        for p, soil in soils.items():
            for sn, sm in (("peat", soil), ("min", ~soil)):
                m = b15 & sm
                out[f"p4_{s}_{p}_{sn}_n"] = float(w[m].sum())
                out[f"p4_{s}_{p}_{sn}_r5"] = float(w[m & r5].sum())
        for sn, sm in (("peat", gfw), ("min", ~gfw)):
            m = b15 & sm
            h_n = np.bincount(g14[m], weights=w[m], minlength=7)
            h_r = np.bincount(g14[m & r5], weights=w[m & r5], minlength=7)
            for k, cn in enumerate(CLASSES):
                out[f"d4_{s}_{sn}_{cn}_n"] = float(h_n[k])
                out[f"d4_{s}_{sn}_{cn}_r5"] = float(h_r[k])
        # RE-P6: hazard of the next burn in years 1-5 after each fire with full follow-up
        hazards(out, f"p6_{s}", b, base, range(2001, 2021) if s == "mcd" else range(2001, 2020), w, soils)
    hazards(out, "p6_ttm", ttm, 2019, [2019], w, soils)
    # RE-P5: burned 2015 or 2019 against unburned 2001-2025 (MCD64A1), burning in 2026 (months published)
    e = bit(mcd, 2001, 2015) | bit(mcd, 2001, 2019)
    u = (mcd & np.uint32((1 << 25) - 1)) == 0
    y26 = bit(mcd, 2001, 2026)
    for p, soil in soils.items():
        for sn, sm in (("peat", soil), ("min", ~soil)):
            out[f"p5_{p}_{sn}_nE"] = float(w[e & sm].sum())
            out[f"p5_{p}_{sn}_yE"] = float(w[e & y26 & sm].sum())
            out[f"p5_{p}_{sn}_nU"] = float(w[u & sm].sum())
            out[f"p5_{p}_{sn}_yU"] = float(w[u & y26 & sm].sum())
    return out


def hazards(out: dict, prefix: str, b, base: int, years, w, soils: dict) -> None:
    acc = {}
    for p, soil in soils.items():
        for sn, sm in (("peat", soil), ("min", ~soil)):
            acc[(p, sn)] = (sm, np.zeros(6), np.zeros(6))
    for t in years:
        sel = bit(b, base, t)
        if not sel.any():
            continue
        bb, ww = b[sel], w[sel]
        alive = np.ones(bb.size, bool)
        for j in range(1, 6):
            ev = bit(bb, base, t + j)
            for (p, sn), (sm, risk, evs) in acc.items():
                s = sm[sel]
                risk[j] += ww[alive & s].sum()
                evs[j] += ww[alive & ev & s].sum()
            alive &= ~ev
    for (p, sn), (_, risk, evs) in acc.items():
        for j in range(1, 6):
            out[f"{prefix}_{p}_{sn}_risk{j}"] = float(risk[j])
            out[f"{prefix}_{p}_{sn}_ev{j}"] = float(evs[j])


def main() -> None:
    import pandas as pd
    S = Sources()
    cells = rc.study_cells()
    rows = []
    t0 = time.time()
    for i, c in enumerate(cells.itertuples(index=False)):
        d = cell_stats(S, float(c.clat), float(c.clon))
        d.update({"cell": int(c.cell), "clat": float(c.clat), "clon": float(c.clon), "adm1_name": c.adm1_name})
        rows.append(d)
        if (i + 1) % 100 == 0:
            rc.log(f"  {i + 1}/{len(cells)} cells, {time.time() - t0:.0f} s")
    tab = pd.DataFrame(rows).fillna(0.0)
    tab.to_parquet(rc.OUT / "cells_stats.parquet", index=False)
    rc.log(f"cells_stats.parquet: {tab.shape}; land {tab['land_ha'].sum() / 1e6:.2f} Mha, "
           f"unknown codes {tab['unknown_code_ha'].sum():.0f} ha")


if __name__ == "__main__":
    main()
