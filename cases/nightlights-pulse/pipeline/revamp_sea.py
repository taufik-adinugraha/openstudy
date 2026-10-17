"""Light at sea (spec/revamp-2026-10.md: D-R9). Run on the research VM after revamp_fetch.py (bm, elevation, flares,
seas). No boat counts: those need an account with the Earth Observation Group.

  sea      cells more than 3 km from land, where land is ETOPO 2022 above sea level or any Indonesian regency (so small
           islands' own lamps are not counted as sea light); distances on the 30-arc-second grid
  lit      NOAA-20's 2025 composite (VJ146A4) above 1 nW/cm²/sr, on the 15-arc-second grid, inside the case's grid
  named    by IHO sea area, and inside or outside Indonesia's exclusive economic zone (Marine Regions, CC BY 4.0)
  flares   lit sea cells within 3 km of a World Bank flare site are counted apart: those are platforms, not boats

Writes data/revamp/sea_light_15s.tif (0 not lit sea, 1 lit sea, 2 lit sea by a flare site) and sea_light.json.

    uv run --no-project --python 3.12 --with numpy --with pandas --with pyarrow --with rasterio --with geopandas \\
        --with scipy python pipeline/revamp_sea.py
"""
from __future__ import annotations

import json
import math

import numpy as np
import pandas as pd

import config
import revamp_dark as dark

REV = config.DATA_DIR / "revamp"
RAW = config.DATA_DIR / "raw" / "revamp"
MARGIN = (91.5, -14.5, 144.5, 9.5)
RES15 = 1 / 240
OFFSHORE_KM, LIT_NW, FLARE_KM = 3.0, 1.0, 3.0


def main() -> int:
    import geopandas as gpd
    import rasterio
    from rasterio import features
    from rasterio.transform import from_origin
    from scipy import ndimage

    with rasterio.open(REV / "elevation_30s.tif") as src:
        elev, t30 = src.read(1), src.transform
    reg30, _ = dark.regency_raster(elev.shape, t30)
    land30 = (elev > 0) | (reg30 > 0)
    del reg30
    dy = 111.32 * abs(t30.e)
    dx = dy * math.cos(math.radians((MARGIN[1] + MARGIN[3]) / 2))
    dist = ndimage.distance_transform_edt(~land30, sampling=(dy, dx))
    from revamp_sky import from_atlas                                  # the atlas grid sits one 15" row north
    off15 = from_atlas(~land30 & (dist > OFFSHORE_KM), MARGIN[3], MARGIN[0], t30, (int(round((MARGIN[3] - MARGIN[1]) / RES15)),
                                                                              int(round((MARGIN[2] - MARGIN[0]) / RES15))))
    del dist, elev

    with rasterio.open(REV / "bm_VJ146A4_2025_radiance.tif") as src:
        rad = src.read(1)
    assert rad.shape == off15.shape, (rad.shape, off15.shape)
    # inside the case's grid only
    gr0 = int(round((MARGIN[3] - config.BBOX[3]) / RES15))
    gc0 = int(round((config.BBOX[0] - MARGIN[0]) / RES15))
    rows, cols = dark.grid_shape()
    rad, off15 = rad[gr0:gr0 + rows, gc0:gc0 + cols], off15[gr0:gr0 + rows, gc0:gc0 + cols]
    flares = pd.read_csv(REV / "flares_worldbank_idn_sites.csv")
    near_flare = dark.near_mask(list(zip(flares["lat"], flares["lon"])), FLARE_KM)
    lit = off15 & (np.nan_to_num(rad) > LIT_NW)
    boats = lit & ~near_flare
    platforms = lit & near_flare

    tf15 = from_origin(config.BBOX[0], config.BBOX[3], RES15, RES15)
    seas = gpd.read_file(RAW / "iho_seas.json")
    name_col = "name" if "name" in seas.columns else "NAME"
    sea_id = features.rasterize(((g, i + 1) for i, g in enumerate(seas.geometry)), out_shape=(rows, cols),
                                transform=tf15, fill=0, dtype="int16")
    eez = gpd.read_file(RAW / "eez_indonesia.json")
    in_eez = features.rasterize(((g, 1) for g in eez.geometry), out_shape=(rows, cols), transform=tf15, fill=0,
                                dtype="uint8").astype(bool)

    lat = config.BBOX[3] - (np.arange(rows) + 0.5) * RES15
    row_km2 = (111.32 * RES15) ** 2 * np.cos(np.radians(lat))         # a cell's area, by row

    def tally(mask):
        r = np.nonzero(mask)[0]
        return {"cells": int(mask.sum()), "km2": float(row_km2[r].sum()),
                "radiance_sum": float(rad[mask].sum(dtype="float64"))}

    by_sea = []
    for i, name in enumerate(seas[name_col], start=1):
        m = boats & (sea_id == i)
        if m.any():
            by_sea.append({"sea": str(name), **tally(m), "in_eez_share": float((m & in_eez).sum() / m.sum())})
    by_sea.sort(key=lambda r: -r["radiance_sum"])
    tot = tally(boats)
    for r in by_sea:
        r["share_of_light"] = r["radiance_sum"] / tot["radiance_sum"] if tot["radiance_sum"] else 0.0
    out = {
        "made_from": "VJ146A4 2025; sea = more than 3 km from land (ETOPO 2022 or an Indonesian regency)",
        "lit_sea": tot, "lit_sea_in_eez": tally(boats & in_eez), "by_flare_sites": tally(platforms),
        "sea_light_vs_all_light": tot["radiance_sum"] / float(np.nan_to_num(rad).sum(dtype="float64")),
        "by_sea": by_sea,
    }
    cls = np.zeros((rows, cols), dtype="uint8")
    cls[boats] = 1
    cls[platforms] = 2
    with rasterio.open(REV / "sea_light_15s.tif", "w", driver="GTiff", height=rows, width=cols, count=1, dtype="uint8",
                       crs="EPSG:4326", transform=tf15, nodata=0, tiled=True, compress="deflate") as dst:
        dst.write(cls, 1)
    (REV / "sea_light.json").write_text(json.dumps(out, indent=1))
    print(json.dumps({k: out[k] for k in ("lit_sea", "lit_sea_in_eez", "by_flare_sites", "sea_light_vs_all_light")},
                     indent=1))
    for r in by_sea[:12]:
        print(f"  {r['sea']}: {r['share_of_light']:.1%} of the sea light, {r['km2']:,.0f} km² lit, "
              f"{r['in_eez_share']:.0%} inside Indonesia's EEZ")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
