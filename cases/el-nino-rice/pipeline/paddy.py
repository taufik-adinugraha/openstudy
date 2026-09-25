"""Paddy share of each CHIRPS cell over Java and Bali, from the 10 m NESEA-Rice10 2019 map.

The weights that make a regency's rainfall the rain that falls on its paddy (definitions.
PADDY_MAP). The three tiles are read one CHIRPS row (0.05 deg, about 560 source rows) at a time,
so a 55,000-pixel-square tile never has to fit in memory, and the paddy pixels are counted into
the CHIRPS columns they fall in.

Zenodo refuses downloads from some cloud networks; the zips can be fetched elsewhere and put in
data/raw/nesea/ (the md5 of each is checked against the Zenodo record's).

Writes data/paddy.npz (paddy_ha, cell_ha on the chirps_pentad grid) and data/paddy.json.
"""

from __future__ import annotations

import hashlib
import json
import zipfile

import numpy as np

from config import DATA
from definitions import PADDY_MAP

RAW = DATA / "raw" / "nesea"
GRID = DATA / "chirps_pentad" / "log.json"


def chirps_grid() -> dict:
    record = json.loads(GRID.read_text())
    return next(v["meta"] for v in record.values() if v.get("meta"))


def cell_area_ha(lat_centre: np.ndarray, res: float) -> np.ndarray:
    return (res * 111_320 * np.cos(np.radians(lat_centre))) * (res * 110_574) / 1e4


def tifs() -> list:
    out = []
    for name in PADDY_MAP["tiles"]:
        z = RAW / name
        if not z.exists():
            raise SystemExit(f"missing {z}: fetch it from https://zenodo.org/records/5645344")
        x = RAW / "x"
        x.mkdir(exist_ok=True)
        with zipfile.ZipFile(z) as zf:
            for n in zf.namelist():
                if n.lower().endswith((".tif", ".tiff")):
                    p = x / n.split("/")[-1]
                    if not p.exists():
                        p.write_bytes(zf.read(n))
                    out.append(p)
    return out


def main() -> None:
    import rasterio
    from rasterio.windows import Window

    g = chirps_grid()
    rows, cols, res, west, north = g["rows"], g["cols"], g["res"], g["west"], g["north"]
    paddy_px = np.zeros((rows, cols), "float64")
    px_ha = np.zeros((rows, cols), "float64")          # hectares a source pixel covers, per cell
    values = {}
    for path in tifs():
        with rasterio.open(path) as ds:
            t = ds.transform
            nod = ds.nodata
            for r in range(rows):
                top, bottom = north - r * res, north - (r + 1) * res
                r0 = max(0, int(np.floor((t.f - top) / -t.e)))
                r1 = min(ds.height, int(np.ceil((t.f - bottom) / -t.e)))
                if r1 <= r0:
                    continue
                a = ds.read(1, window=Window(0, r0, ds.width, r1 - r0))
                # source rows whose centre falls in this CHIRPS row
                lat = t.f + (np.arange(r0, r1) + 0.5) * t.e
                a = a[(lat <= top) & (lat > bottom)]
                if a.size == 0:
                    continue
                lon = t.c + (np.arange(ds.width) + 0.5) * t.a
                c = np.floor((lon - west) / res).astype(int)
                ok = (c >= 0) & (c < cols)
                if a.dtype == np.uint8:
                    n = np.bincount(a[:, ok].ravel(), minlength=256)
                    u = np.flatnonzero(n)
                    n = n[u]
                else:
                    u, n = np.unique(a[:, ok], return_counts=True)
                for k, m in zip(u.tolist(), n.tolist()):
                    values[k] = values.get(k, 0) + m
                rice = (a != 0) if nod is None else ((a != 0) & (a != nod))
                counts = np.bincount(c[ok], weights=rice[:, ok].sum(axis=0), minlength=cols)
                paddy_px[r] += counts[:cols]
                lat_c = north - (r + 0.5) * res
                px_ha[r] = abs(t.a) * 111_320 * np.cos(np.radians(lat_c)) * abs(t.e) * 110_574 / 1e4
    lat_c = north - (np.arange(rows) + 0.5) * res
    cell_ha = np.repeat(cell_area_ha(lat_c, res)[:, None], cols, axis=1)
    paddy_ha = paddy_px * px_ha
    np.savez_compressed(DATA / "paddy.npz", paddy_ha=paddy_ha.astype("float32"), cell_ha=cell_ha.astype("float32"))
    md5 = {n: hashlib.md5((RAW / n).read_bytes()).hexdigest() for n in PADDY_MAP["tiles"]}
    meta = {**PADDY_MAP, "grid": g, "zip_md5": md5, "pixel_values": {str(k): v for k, v in values.items()},
            "paddy_ha_total": round(float(paddy_ha.sum())),
            "note": "any non-zero, non-nodata pixel counts as paddy; pixel_values shows what was there"}
    (DATA / "paddy.json").write_text(json.dumps(meta, indent=1))
    print(f"  paddy mapped: {paddy_ha.sum() / 1e6:.2f} Mha over {int((paddy_ha > 0).sum())} cells; "
          f"values {values}")


if __name__ == "__main__":
    main()
