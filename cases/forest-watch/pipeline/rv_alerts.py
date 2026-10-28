"""RADD radar alerts against UMD's yearly map (L-4, L-5) and the 2026 alert map (M-6).

    python3 -I pipeline/rv_alerts.py [TILE ...]     (data/revamp/alerts/<tile>_*.parquet)

RADD v20260823 (the old case's archived tiles, 10 m, date_conf = confidence * 10000 + days since 2014-12-31;
confidence 2 low, 3 high). A RADD pixel belongs to the 30 m UMD pixel holding its centre: pixel i (10 m) sits in
pixel floor((2i + 1) / 5) (30 m), along rows and columns alike.
- L-4: 2025 old-growth loss pixels, in hectares, by province and peat, with flags: an alert (any confidence) dated
  1 October 2024 to 31 March 2026; the same, high confidence only; an alert dated before 1 October 2024.
- L-5: high-confidence alert pixels dated 1 January to 30 September 2025, in hectares (10 m pixel areas), by
  province and peat, with a flag: the 30 m pixel holding the alert's centre has UMD loss in 2024 or 2025. Alerts
  dated October-December 2025 are summed apart, "not yet scored".
- M-6: alerts dated from 1 January 2026, hectares by 0.05-degree cell and month (one fresh pull if it exists under
  data/raw/revamp/radd_latest/, else v20260823).
"""
from __future__ import annotations

import json
import sys
from datetime import date
from pathlib import Path

import numpy as np
import pandas as pd
from osgeo import gdal

sys.path.insert(0, str(Path(__file__).resolve().parent))
import rv_common as rc  # noqa: E402
from rv_dist import loss_base  # noqa: E402
from rv_pass import accumulate, rasterize  # noqa: E402

gdal.UseExceptions()
ALERTS = rc.OUT / "alerts"
B10 = rc.BLOCK * 5 // 2                          # 5000 RADD pixels per 2000-pixel UMD block
STARTS = np.ceil((5 * np.arange(rc.BLOCK) - 1) / 2).astype(np.int64)   # first 10 m index of each 30 m pixel
TO30 = (2 * np.arange(B10) + 1) // 5                                    # 30 m index of each 10 m pixel


def or_to_30(a: np.ndarray) -> np.ndarray:
    """Any-true over the 10 m pixels whose centres lie in each 30 m pixel."""
    r = np.logical_or.reduceat(a, STARTS, axis=0)
    return np.logical_or.reduceat(r, STARTS, axis=1)


def process_tile(tile: str, latest_dir: Path | None) -> dict:
    west, north = rc.tile_origin(tile)
    pr = rc.RAW / "radd" / f"{tile}.tif"
    if not pr.exists() or not (rc.RAW / "tcl30" / f"{tile}.tif").exists():
        return {"tile": tile, "skipped": "no RADD or loss tile"}
    ds_r = gdal.Open(str(pr))
    assert ds_r.RasterXSize == rc.NPX * 5 // 2, (tile, ds_r.RasterXSize)
    lat_p = latest_dir / f"{tile}.tif" if latest_dir else None
    ds_n = gdal.Open(str(lat_p)) if lat_p and lat_p.exists() else ds_r
    ds_l = gdal.Open(str(rc.RAW / "tcl30" / f"{tile}.tif"))
    ds_p = gdal.Open(str(rc.RAW / "primary" / f"{tile}.tif"))
    pq_ = rc.RAW / "peat" / f"{tile}.tif"
    ds_q = gdal.Open(str(pq_)) if pq_.exists() else None
    base = loss_base(ds_l)
    w0, w1 = rc.radd_day(rc.L4["window"][0]), rc.radd_day(rc.L4["window"][1])
    v0, v1 = rc.radd_day(rc.L5["window"][0]), rc.radd_day(rc.L5["window"][1])
    n0, n1 = rc.radd_day(rc.L5["not_yet"][0]), rc.radd_day(rc.L5["not_yet"][1])
    m6 = rc.radd_day(rc.M6_FROM)
    y25, y24 = 2025 - 2000, 2024 - 2000

    l4, l5, notyet, m6acc = {}, {}, {}, {}
    nb = rc.NPX // rc.BLOCK
    for br in range(nb):
        a30 = rc.row_areas_ha(north - br * rc.BLOCK * rc.PX, rc.PX, rc.BLOCK, rc.PX)
        a10 = rc.row_areas_ha(north - br * B10 * rc.PX10, rc.PX10, B10, rc.PX10)
        for bc in range(nb):
            x, y = bc * rc.BLOCK, br * rc.BLOCK
            radd = ds_r.GetRasterBand(1).ReadAsArray(x * 5 // 2, y * 5 // 2, B10, B10)
            newer = radd if ds_n is ds_r else ds_n.GetRasterBand(1).ReadAsArray(x * 5 // 2, y * 5 // 2, B10, B10)
            if not radd.any() and not newer.any():
                continue
            loss = ds_l.GetRasterBand(1).ReadAsArray(x, y, rc.BLOCK, rc.BLOCK).astype(np.int16)
            if base == 0:
                loss = np.where(loss > 0, loss - 2000, 0).astype(np.int16)
            prim = ds_p.GetRasterBand(1).ReadAsArray(x, y, rc.BLOCK, rc.BLOCK)
            bw, bn = west + x * rc.PX, north - y * rc.PX
            prov = rasterize("adm1", "pid", bw, bn, np.uint8)
            peat = (ds_q.GetRasterBand(1).ReadAsArray(x, y, rc.BLOCK, rc.BLOCK) == 1) if ds_q else \
                np.zeros(prov.shape, dtype=bool)
            conf = radd // 10000
            day = (radd % 10000).astype(np.int32)
            has = radd > 0
            # L-4
            win = or_to_30(has & (day >= w0) & (day <= w1))
            win_hi = or_to_30(has & (conf >= rc.RADD_HIGH) & (day >= w0) & (day <= w1))
            early = or_to_30(has & (day < w0))
            den = (prim == 1) & (loss == y25) & (prov > 0)
            r_, c_ = np.nonzero(den)
            if r_.size:
                key = ((((prov[r_, c_].astype(np.int64) * 2 + peat[r_, c_]) * 2 + win[r_, c_]) * 2
                        + win_hi[r_, c_]) * 2 + early[r_, c_])
                accumulate(l4, key, a30[r_])
            # L-5 and the not-yet-scored months
            hi = has & (conf >= rc.RADD_HIGH)
            for lo, hi_d, acc, flag in ((v0, v1, l5, True), (n0, n1, notyet, False)):
                rr, cc = np.nonzero(hi & (day >= lo) & (day <= hi_d))
                if rr.size == 0:
                    continue
                j, k = TO30[rr], TO30[cc]
                pid = prov[j, k].astype(np.int64)
                keep = pid > 0
                if flag:
                    ly = loss[j, k]
                    ok = ((ly == y24) | (ly == y25)).astype(np.int64)
                    key = (pid * 2 + peat[j, k]) * 2 + ok
                else:
                    key = pid * 2 + peat[j, k]
                accumulate(acc, key[keep], a10[rr][keep])
            # M-6: 2026 alerts per 0.05-degree cell and month
            hasn = newer > 0
            dn = (newer % 10000).astype(np.int32)
            rr, cc = np.nonzero(hasn & (dn >= m6))
            if rr.size:
                gr = (y * 5 // 2 + rr) // (rc.HERO_CELL * 5 // 2)
                gc = (x * 5 // 2 + cc) // (rc.HERO_CELL * 5 // 2)
                dd = np.datetime64(rc.RADD_EPOCH) + dn[rr, cc].astype("timedelta64[D]")
                month = dd.astype("datetime64[M]").astype(int) % 12 + 1
                key = (gr * (rc.NPX // rc.HERO_CELL) + gc) * 16 + month
                accumulate(m6acc, key, a10[rr])
        rc.log(f"    {tile} alerts row {br + 1}/{nb}")

    ALERTS.mkdir(parents=True, exist_ok=True)
    pd.DataFrame([{"pid": k >> 4, "peat": (k >> 3) & 1, "window": (k >> 2) & 1, "window_high": (k >> 1) & 1,
                   "earlier": k & 1, "ha": v} for k, v in l4.items()]).to_parquet(ALERTS / f"{tile}_l4.parquet")
    pd.DataFrame([{"pid": k >> 2, "peat": (k >> 1) & 1, "confirmed": k & 1, "ha": v} for k, v in l5.items()]
                 ).to_parquet(ALERTS / f"{tile}_l5.parquet")
    pd.DataFrame([{"pid": k >> 1, "peat": k & 1, "ha": v} for k, v in notyet.items()]
                 ).to_parquet(ALERTS / f"{tile}_notyet.parquet")
    pd.DataFrame([{"tile": tile, "hcell": k // 16, "month": k % 16, "ha": v} for k, v in m6acc.items()]
                 ).to_parquet(ALERTS / f"{tile}_m6.parquet")
    return {"tile": tile, "m6_source": "fresh pull" if ds_n is not ds_r else rc.RADD_VERSION}


def main(argv: list[str]) -> None:
    latest = rc.RAWV / "radd_latest"
    latest = latest if latest.exists() else None
    tiles = argv or [t for t in rc.TILES if not (ALERTS / f"{t}.done.json").exists()]
    for t in tiles:
        rc.log(f"alerts {t}")
        info = process_tile(t, latest)
        ALERTS.mkdir(parents=True, exist_ok=True)
        (ALERTS / f"{t}.done.json").write_text(json.dumps({**info, "written": rc.utc_now()}))


if __name__ == "__main__":
    main(sys.argv[1:])
