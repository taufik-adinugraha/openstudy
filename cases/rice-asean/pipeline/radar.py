"""Radar pilot: Sentinel-1 RTC backscatter over two ~10 x 10 km paddy windows, 2023 to now.

Microsoft Planetary Computer's `sentinel-1-rtc` (gamma0, radiometrically terrain-corrected,
10 m, linear power; anonymous SAS token, re-signed before every read). For each pilot the STAC
search returns every item touching the centre point; each item's VV and VH are warped onto a
FIXED 20 m UTM grid (average of the 10 m pixels, the item's nodata -32768 excluded), so every
date lines up pixel for pixel. Items of the same pass (same day and relative orbit: two frames
of one datatake) are mosaicked, first valid pixel wins. Orbits are never mixed: every
acquisition keeps its direction, relative orbit and platform (upper and lower case platform
names in the catalogue are normalised; Sentinel-1A stopped on 2026-06-30).

Only paddy pixels are kept: a 20 m pixel is paddy when at least PILOT_PADDY_MIN of its 10 m
NESEA-Rice10 2019 pixels are rice (value 1; the tile's nodata excluded). Values are stored as dB
x 100 in int16 (-32768 = no data): data/radar/<pilot>.npz holds vv, vh [acquisition, pixel], the
pixel rows/cols on the grid, the paddy share of every grid pixel, and the acquisition table;
data/radar/acquisitions.parquet lists every acquisition. No detection, no comparison.

    uv run python pipeline/radar.py [pilot ...]
"""

from __future__ import annotations

import json
import sys
import time
import zipfile
from concurrent.futures import ThreadPoolExecutor

import numpy as np
import pandas as pd

from config import DATA, NESEA, PILOT_HALF_M, PILOT_PADDY_MIN, PILOT_RES_M, PILOT_START, PILOTS, RAW, S1_COLLECTION, STAC

OUT = DATA / "radar"
N = 2 * PILOT_HALF_M // PILOT_RES_M
THREADS = 4
# Phase B (2026-09-26): G-R8 runs the rice-security CNN over the 252 six-day steps ending
# 2026-08-31, which start in July 2022, so An Giang's fetch is extended back to 2022-01-01 as the
# registered rule says. Karawang keeps PILOT_START. A fetch parameter, not a definition.
START = {"an_giang": "2022-01-01"}


def target(p: dict):
    from pyproj import Transformer
    from rasterio.transform import from_origin

    x, y = Transformer.from_crs(4326, p["epsg"], always_xy=True).transform(*p["centre"])
    x0, y0 = round(x / PILOT_RES_M) * PILOT_RES_M - PILOT_HALF_M, round(y / PILOT_RES_M) * PILOT_RES_M + PILOT_HALF_M
    return from_origin(x0, y0, PILOT_RES_M, PILOT_RES_M)


def warp(href: str, epsg: int, transform, nodata) -> np.ndarray:
    import rasterio
    from rasterio.enums import Resampling
    from rasterio.vrt import WarpedVRT

    with rasterio.open(href) as src:
        with WarpedVRT(src, crs=f"EPSG:{epsg}", transform=transform, width=N, height=N,
                       resampling=Resampling.average, src_nodata=nodata, nodata=np.nan, dtype="float32") as vrt:
            return vrt.read(1)


def paddy_share(p: dict, transform) -> np.ndarray:
    lon, lat = p["centre"]
    lat0 = int(np.floor(abs(lat) / 5) * 5)
    lon0 = int(np.floor(lon / 5) * 5)
    ns = "N" if lat >= 0 else "S"
    name = f"{NESEA['year']}Y_{lat0}_{lat0 + 5}{ns}_{lon0}_{lon0 + 5}E.zip"
    z = RAW / "nesea" / name
    x = RAW / "nesea" / "x"
    x.mkdir(exist_ok=True)
    with zipfile.ZipFile(z) as zf:
        m = next(n for n in zf.namelist() if n.lower().endswith((".tif", ".tiff")))
        f = x / m.split("/")[-1]
        if not f.exists():
            f.write_bytes(zf.read(m))
    import rasterio

    with rasterio.open(f) as ds:
        nod = ds.nodata
    # 0/1 averaged over valid pixels = the share of rice; values other than 0 and 1 would bias
    # it, and paddy.py's record shows the tiles hold only 0, 1 and nodata.
    return warp(str(f), p["epsg"], transform, nod), name


def search(p: dict, start: str = PILOT_START):
    import planetary_computer
    import pystac_client

    c = pystac_client.Client.open(STAC, modifier=planetary_computer.sign_inplace)
    s = c.search(collections=[S1_COLLECTION], intersects={"type": "Point", "coordinates": list(p["centre"])},
                 datetime=f"{start}/{time.strftime('%Y-%m-%d')}")
    return list(s.items())


def read_item(item, p, transform, rr=None, cc=None):
    """VV and VH on the grid; with rr/cc, only those pixels are kept (the paddy mask), which
    holds memory to the mask's size rather than the window's."""
    import planetary_computer

    out = {}
    for band in ("vv", "vh"):
        a = item.assets[band]
        nod = (a.extra_fields.get("raster:bands") or [{}])[0].get("nodata", -32768)
        href = planetary_computer.sign(a.href)
        for k in range(4):
            try:
                g = warp(href, p["epsg"], transform, nod)
                out[band] = g if rr is None else g[rr, cc]
                break
            except Exception as e:                                               # noqa: BLE001
                err = f"{type(e).__name__}: {str(e)[:100]}"
                time.sleep(5 * (k + 1))
                href = planetary_computer.sign(a.href)
        else:
            return None, err
    return out, None


def run(key: str) -> pd.DataFrame:
    p = PILOTS[key]
    transform = target(p)
    share, tile = paddy_share(p, transform)
    mask = np.nan_to_num(share, nan=0.0) >= PILOT_PADDY_MIN
    rr, cc = np.nonzero(mask)
    items = search(p, START.get(key, PILOT_START))
    meta = pd.DataFrame([{"item": i.id, "datetime": i.datetime, "date": i.datetime.date().isoformat(),
                          "platform": str(i.properties.get("platform", "")).lower(),
                          "orbit_state": i.properties.get("sat:orbit_state"),
                          "relative_orbit": int(i.properties.get("sat:relative_orbit")),
                          "product": i.properties.get("s1:product_identifier")} for i in items])
    t0 = time.time()
    # One pass (same day and relative orbit: the frames of one datatake) at a time, first valid
    # pixel wins in time order, converted to int16 as soon as it is mosaicked; only paddy pixels
    # are ever held (phase B: the same result as phase A's whole-window reads, in less memory).
    passes = [(k, list(g.index)) for k, g in
              meta.sort_values("datetime").groupby(["date", "relative_orbit", "orbit_state"], sort=False)]

    def one_pass(idx):
        a_vv = np.full(mask.sum(), np.nan, "float32")
        a_vh = a_vv.copy()
        used, errs, shares = [], {}, {}
        for i in idx:
            r, err = read_item(items[i], p, transform, rr, cc)
            errs[i] = err
            shares[i] = float(np.isfinite(r["vv"]).mean()) if r is not None and mask.any() else 0.0
            if r is None:
                continue
            for a, band in ((a_vv, "vv"), (a_vh, "vh")):
                v = r[band]
                fill = ~np.isfinite(a) & np.isfinite(v)
                a[fill] = v[fill]
            used.append(meta.loc[i, "item"])
        return a_vv, a_vh, used, errs, shares

    acq, vv, vh = [], [], []
    errors, valid_share = {}, {}
    with ThreadPoolExecutor(THREADS) as ex:
        for ((date, orbit, state), idx), (a_vv, a_vh, used, errs, shares) in zip(
                passes, ex.map(lambda kv: one_pass(kv[1]), passes)):
            errors.update(errs)
            valid_share.update(shares)
            g = meta.loc[idx]
            valid = float(np.isfinite(a_vv).mean()) if len(a_vv) else 0.0
            if not used or valid == 0:
                continue
            acq.append({"pilot": key, "date": date, "orbit_state": state, "relative_orbit": int(orbit),
                        "platform": "+".join(sorted(set(g["platform"]))), "items": len(used),
                        "item_ids": ";".join(used), "paddy_valid_share": round(valid, 4)})
            with np.errstate(divide="ignore", invalid="ignore"):
                vv.append(np.where(a_vv > 0, np.round(1000 * np.log10(a_vv)), -32768).astype("int16"))
                vh.append(np.where(a_vh > 0, np.round(1000 * np.log10(a_vh)), -32768).astype("int16"))
    meta["error"] = [errors.get(i) for i in meta.index]
    meta["valid_share"] = [valid_share.get(i, 0.0) for i in meta.index]
    acq = pd.DataFrame(acq)
    OUT.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(OUT / f"{key}.npz", vv_db100=np.stack(vv), vh_db100=np.stack(vh),
                        rows=rr.astype("int16"), cols=cc.astype("int16"),
                        paddy_share=np.round(np.nan_to_num(share, nan=0) * 100).astype("uint8"),
                        transform=np.array(transform)[:6], epsg=p["epsg"],
                        dates=acq["date"].to_numpy(str), orbit=acq["relative_orbit"].to_numpy(),
                        orbit_state=acq["orbit_state"].to_numpy(str), platform=acq["platform"].to_numpy(str))
    meta.drop(columns="datetime").to_parquet(OUT / f"{key}_items.parquet", index=False)
    rec = {"pilot": p["name"], "centre": p["centre"], "epsg": p["epsg"], "grid": [N, N], "res_m": PILOT_RES_M,
           "start": START.get(key, PILOT_START), "fetched": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
           "paddy_tile": tile, "paddy_min_share": PILOT_PADDY_MIN, "paddy_pixels": int(mask.sum()),
           "paddy_share_of_window": round(float(mask.mean()), 4), "items": len(meta),
           "items_failed": int(meta["error"].notna().sum()), "acquisitions": len(acq),
           "seconds": round(time.time() - t0), "stored_as": "dB x 100, int16, -32768 = no data"}
    print(f"  {key}: {rec}", flush=True)
    return acq, rec


def main() -> None:
    keys = sys.argv[1:] or list(PILOTS)
    parts, recs = [], {}
    old = OUT / "acquisitions.parquet"
    for k in keys:
        a, r = run(k)
        parts.append(a)
        recs[k] = r
    acq = pd.concat(parts, ignore_index=True)
    if old.exists():
        prev = pd.read_parquet(old)
        acq = pd.concat([prev[~prev["pilot"].isin(keys)], acq], ignore_index=True)
    acq.to_parquet(old, index=False)
    f = OUT / "radar.json"
    rec = json.loads(f.read_text()) if f.exists() else {}
    rec.update(recs)
    f.write_text(json.dumps(rec, indent=1, default=str))


if __name__ == "__main__":
    main()
