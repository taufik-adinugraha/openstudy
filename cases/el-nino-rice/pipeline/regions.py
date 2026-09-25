"""Which CHIRPS cells each Java and Bali regency covers, and how much of each.

The regency polygons (the poverty case's adm2, BPS codes) are burned onto the CHIRPS grid at ten
times its resolution, so a cell split between two regencies is split in proportion, and a cell
half in the sea counts half. Writes data/regency_cells.parquet: one row per (regency, cell) with
the share of the cell inside the regency, its area and, once paddy.py has run, its paddy.
"""

from __future__ import annotations

import json

import numpy as np
import pandas as pd

from config import DATA
from definitions import BALI_PROVINCES, JAVA_PROVINCES
from paddy import cell_area_ha, chirps_grid

SUPER = 10


def regencies():
    import geopandas as gpd

    g = gpd.read_parquet(DATA / "inputs" / "adm2.parquet")
    provs = {**JAVA_PROVINCES, **BALI_PROVINCES}
    g = g[g["prov_code"].astype(str).isin(provs)].copy()
    g["province"] = g["prov_code"].astype(str).map(provs)
    g["java"] = g["prov_code"].astype(str).isin(JAVA_PROVINCES)
    g["bps_code"] = g["bps_code"].astype(str)
    return g.reset_index(drop=True)


def main() -> None:
    from rasterio.features import rasterize
    from rasterio.transform import from_origin

    g = regencies()
    m = chirps_grid()
    rows, cols, res = m["rows"], m["cols"], m["res"]
    t = from_origin(m["west"], m["north"], res / SUPER, res / SUPER)
    ids = rasterize(((geom, i + 1) for i, geom in enumerate(g.geometry)), out_shape=(rows * SUPER, cols * SUPER),
                    transform=t, fill=0, dtype="int32")
    lat_c = m["north"] - (np.arange(rows) + 0.5) * res
    cell_ha = cell_area_ha(lat_c, res)
    paddy = None
    if (DATA / "paddy.npz").exists():
        paddy = np.load(DATA / "paddy.npz")["paddy_ha"]
    out = []
    blocks = ids.reshape(rows, SUPER, cols, SUPER).transpose(0, 2, 1, 3).reshape(rows, cols, SUPER * SUPER)
    for r in range(rows):
        for c in range(cols):
            v = blocks[r, c]
            v = v[v > 0]
            if v.size == 0:
                continue
            u, n = np.unique(v, return_counts=True)
            for k, cnt in zip(u, n):
                share = cnt / SUPER ** 2
                out.append((int(k) - 1, r, c, share, share * cell_ha[r],
                            share * float(paddy[r, c]) if paddy is not None else np.nan))
    d = pd.DataFrame(out, columns=["i", "row", "col", "share", "area_ha", "paddy_ha"])
    d = d.join(g[["bps_code", "name", "province", "java"]], on="i").drop(columns="i")
    d["lat"] = m["north"] - (d["row"] + 0.5) * res
    d["lon"] = m["west"] + (d["col"] + 0.5) * res
    d.to_parquet(DATA / "regency_cells.parquet", index=False)
    s = d.groupby(["bps_code", "name", "province"]).agg(cells=("share", "size"), area_ha=("area_ha", "sum"),
                                                          paddy_ha=("paddy_ha", "sum")).reset_index()
    s.to_parquet(DATA / "regencies.parquet", index=False)
    lost = sorted(set(g["bps_code"]) - set(s["bps_code"]))
    (DATA / "regions.json").write_text(json.dumps({"regencies": len(s), "without_cells": lost,
                                                   "paddy_weights": paddy is not None}, indent=1))
    print(f"  {len(s)} regencies over {d[['row', 'col']].drop_duplicates().shape[0]} cells; "
          f"none on the grid: {lost}; paddy weights: {paddy is not None}")


if __name__ == "__main__":
    main()
