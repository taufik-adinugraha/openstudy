"""Paddy hectares in each CHIRPS cell of each new region, from the 10 m NESEA-Rice10 2019 map.

The method is el-nino-rice/pipeline/paddy.py's: a tile is read one CHIRPS row (0.05 degree,
about 557 source rows) at a time, restricted to the region's columns, and its rice pixels are
counted into the CHIRPS columns they fall in. Two differences, both from this case's brief:
rice is pixel value 1 exactly (0 = not rice), and each tile's own nodata value is excluded;
every other value found is counted in paddy.json and not treated as rice. Java keeps el-nino's
weights (data/paddy.npz there), which count any non-zero, non-nodata pixel; its pixel_values
record shows only 0 and 1 in those tiles, so the two definitions agree there.

Writes data/paddy/<region>.npz (paddy_ha, cell_ha on the region's chirps_pentad grid) and
data/paddy/paddy.json.
"""

from __future__ import annotations

import json
import zipfile

import numpy as np

from config import DATA, EL_NINO, NESEA, NEW_REGIONS, RAW

OUT = DATA / "paddy"
NES = RAW / "nesea"


def grid(region: str) -> dict:
    record = json.loads((DATA / "chirps_pentad" / "log.json").read_text())[region]
    return next(v["meta"] for v in record.values() if v.get("meta"))


def cell_area_ha(lat_centre: np.ndarray, res: float) -> np.ndarray:
    return (res * 111_320 * np.cos(np.radians(lat_centre))) * (res * 110_574) / 1e4


def tif(name: str):
    x = NES / "x"
    x.mkdir(exist_ok=True)
    with zipfile.ZipFile(NES / name) as zf:
        members = [n for n in zf.namelist() if n.lower().endswith((".tif", ".tiff"))]
        if len(members) != 1:
            raise SystemExit(f"{name}: expected one tif, found {members}")
        p = x / members[0].split("/")[-1]
        if not p.exists():
            p.write_bytes(zf.read(members[0]))
    return p


def count(region: str) -> tuple[np.ndarray, np.ndarray, dict]:
    import rasterio
    from rasterio.windows import Window

    g = grid(region)
    rows, cols, res, west, north = g["rows"], g["cols"], g["res"], g["west"], g["north"]
    east, south = west + cols * res, north - rows * res
    paddy_px = np.zeros((rows, cols))
    px_ha = np.zeros((rows, cols))
    info = {}
    for name in NESEA["tiles"][region]:
        path = tif(name)
        values: dict[int, int] = {}
        with rasterio.open(path) as ds:
            t, nod = ds.transform, ds.nodata
            c0 = max(0, int(np.floor((west - t.c) / t.a)))
            c1 = min(ds.width, int(np.ceil((east - t.c) / t.a)))
            if c1 <= c0:
                continue
            lon = t.c + (np.arange(c0, c1) + 0.5) * t.a
            c = np.floor((lon - west) / res).astype(int)
            ok = (c >= 0) & (c < cols)
            for r in range(rows):
                top, bottom = north - r * res, north - (r + 1) * res
                r0 = max(0, int(np.floor((t.f - top) / -t.e)))
                r1 = min(ds.height, int(np.ceil((t.f - bottom) / -t.e)))
                if r1 <= r0:
                    continue
                a = ds.read(1, window=Window(c0, r0, c1 - c0, r1 - r0))
                lat = t.f + (np.arange(r0, r1) + 0.5) * t.e
                a = a[(lat <= top) & (lat > bottom)][:, ok]
                if a.size == 0:
                    continue
                if a.dtype.kind == "u":
                    n = np.bincount(a.ravel(), minlength=2)
                    u = np.flatnonzero(n)
                    n = n[u]
                else:
                    u, n = np.unique(a, return_counts=True)
                for k, m in zip(u.tolist(), n.tolist()):
                    values[k] = values.get(k, 0) + int(m)
                rice = a == NESEA["rice_value"]
                if nod is not None:
                    rice &= a != nod
                paddy_px[r] += np.bincount(c[ok], weights=rice.sum(axis=0), minlength=cols)[:cols]
                lat_c = north - (r + 0.5) * res
                px_ha[r] = abs(t.a) * 111_320 * np.cos(np.radians(lat_c)) * abs(t.e) * 110_574 / 1e4
            info[name] = {"nodata": nod, "dtype": ds.dtypes[0], "pixel_values": {str(k): v for k, v in values.items()},
                          "other_values": {str(k): v for k, v in values.items()
                                           if k not in (0, 1) and (nod is None or k != nod)}}
    lat_c = north - (np.arange(rows) + 0.5) * res
    cell_ha = np.repeat(cell_area_ha(lat_c, res)[:, None], cols, axis=1)
    return paddy_px * px_ha, cell_ha, info


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    rec = {"map": {k: NESEA[k] for k in ("doi", "year", "res_m", "rice_value", "not_rice_value")}}
    for region in NEW_REGIONS:
        paddy_ha, cell_ha, info = count(region)
        np.savez_compressed(OUT / f"{region}.npz", paddy_ha=paddy_ha.astype("float32"), cell_ha=cell_ha.astype("float32"))
        rec[region] = {"grid": grid(region), "tiles": info, "paddy_ha_in_box": round(float(paddy_ha.sum())),
                       "cells_with_paddy": int((paddy_ha > 0).sum())}
        print(f"  {region}: {paddy_ha.sum() / 1e6:.2f} Mha of mapped paddy in the box, "
              f"{int((paddy_ha > 0).sum())} cells; nodata {[v['nodata'] for v in info.values()]}", flush=True)
    java = json.loads((EL_NINO / "paddy.json").read_text()) if (EL_NINO / "paddy.json").exists() else {}
    rec["java"] = {"reused": "el-nino-rice/data/paddy.npz", "pixel_values": java.get("pixel_values"),
                   "paddy_ha_in_box": java.get("paddy_ha_total")}
    (OUT / "paddy.json").write_text(json.dumps(rec, indent=1))


if __name__ == "__main__":
    main()
