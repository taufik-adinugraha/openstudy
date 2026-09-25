"""Which CHIRPS cells each unit covers, and how much of each, per region.

As el-nino-rice/pipeline/regions.py: the unit polygons are burned onto the region's CHIRPS grid
at SUPER times its resolution, so a cell split between two units is split in proportion and a
cell half in the sea counts half; each (unit, cell) carries its area and its mapped paddy
(paddy.py) in the same proportion. Java's table is el-nino's data/regency_cells.parquet, reused
for the Java regencies. Writes data/unit_cells.parquet and data/unit_summary.parquet (cells,
area and mapped paddy per unit, and which weights series.py will use).
"""

from __future__ import annotations

import json

import numpy as np
import pandas as pd

from config import DATA, EL_NINO, MIN_PADDY_CELLS_HA, NEW_REGIONS, SUPER
from paddy import cell_area_ha, grid


def cells_of(region: str, units) -> pd.DataFrame:
    from rasterio.features import rasterize
    from rasterio.transform import from_origin

    m = grid(region)
    rows, cols, res = m["rows"], m["cols"], m["res"]
    t = from_origin(m["west"], m["north"], res / SUPER, res / SUPER)
    ids = rasterize(((geom, i + 1) for i, geom in enumerate(units.geometry)), out_shape=(rows * SUPER, cols * SUPER),
                    transform=t, fill=0, dtype="int32")
    paddy = np.load(DATA / "paddy" / f"{region}.npz")["paddy_ha"]
    cell_ha = cell_area_ha(m["north"] - (np.arange(rows) + 0.5) * res, res)
    blocks = ids.reshape(rows, SUPER, cols, SUPER).transpose(0, 2, 1, 3).reshape(rows, cols, SUPER * SUPER)
    out = []
    for r in range(rows):
        for c in range(cols):
            v = blocks[r, c]
            v = v[v > 0]
            if v.size == 0:
                continue
            u, n = np.unique(v, return_counts=True)
            for k, cnt in zip(u, n):
                share = cnt / SUPER ** 2
                out.append((int(k) - 1, r, c, share, share * cell_ha[r], share * float(paddy[r, c])))
    d = pd.DataFrame(out, columns=["i", "row", "col", "share", "area_ha", "paddy_ha"])
    d = d.join(units[["unit_id", "province", "name"]].reset_index(drop=True), on="i").drop(columns="i")
    d["lat"] = m["north"] - (d["row"] + 0.5) * res
    d["lon"] = m["west"] + (d["col"] + 0.5) * res
    d["region"] = region
    return d


def main() -> None:
    import geopandas as gpd

    units = gpd.read_parquet(DATA / "units.parquet")
    parts = []
    j = pd.read_parquet(EL_NINO / "regency_cells.parquet")
    j["unit_id"] = "java:" + j["bps_code"].astype(str)
    j = j[j["unit_id"].isin(units.loc[units["region"] == "java", "unit_id"])]
    j["region"] = "java"
    parts.append(j[["row", "col", "share", "area_ha", "paddy_ha", "unit_id", "province", "name", "lat", "lon", "region"]])
    for region in NEW_REGIONS:
        parts.append(cells_of(region, units[units["region"] == region]))
    d = pd.concat(parts, ignore_index=True)
    d.to_parquet(DATA / "unit_cells.parquet", index=False)
    s = d.groupby(["region", "unit_id", "province", "name"], sort=False).agg(
        cells=("share", "size"), area_ha=("area_ha", "sum"), paddy_ha=("paddy_ha", "sum")).reset_index()
    s["weights"] = np.where(s["paddy_ha"] < MIN_PADDY_CELLS_HA, "area", "paddy")
    s.to_parquet(DATA / "unit_summary.parquet", index=False)
    lost = sorted(set(units["unit_id"]) - set(s["unit_id"]))
    summary = {r: {"units": int(len(g)), "paddy_weighted": int((g["weights"] == "paddy").sum()),
                   "area_fallback": int((g["weights"] == "area").sum()),
                   "mapped_paddy_ha": round(float(g["paddy_ha"].sum()))} for r, g in s.groupby("region", sort=False)}
    summary["units_without_cells"] = lost
    (DATA / "unit_cells.json").write_text(json.dumps(summary, indent=1))
    print(json.dumps(summary, indent=1))


if __name__ == "__main__":
    main()
