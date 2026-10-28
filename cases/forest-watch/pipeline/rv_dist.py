"""KF-3's distance bands: how far each pixel of old-growth forest standing at the end of 2014 lay from non-forest.

    python3 -I pipeline/rv_dist.py            (writes data/revamp/dist/<tile>_forest.npy and <tile>_band.npy)

Spec KF-3: distance to the nearest non-forest at the end of 2014, in bands 0-1, 1-2, 2-5 and over 5 km, measured on
0.002-degree blocks; a block is forest if at least half its pixels are standing old-growth, and water counts as
non-forest; 111.32 km per degree in both directions.

Pass 1 writes each tile's block map (5000 x 5000). Pass 2 adds a 0.05-degree halo from the neighbouring tiles (a
missing neighbour is non-forest: ocean or outside the tile set), runs an exact Euclidean distance transform over
block centres, and writes the band of every block: 0 (under 1 km, and every non-forest block), 1 (1 to under 2),
2 (2 to under 5), 3 (5 km or more). A 30 m pixel takes its block's band.
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
from osgeo import gdal

sys.path.insert(0, str(Path(__file__).resolve().parent))
import rv_common as rc  # noqa: E402

gdal.UseExceptions()
DIST = rc.OUT / "dist"
NB = rc.NPX // rc.DIST_BLOCK                     # 5000 blocks per tile edge
HALO = 25                                        # blocks: 0.05 degrees, about 5.6 km, more than the 5 km band edge


def loss_base(ds) -> int:
    """GFW's year__tcd30_2000 tiles hold 1-25 (years since 2000); full years would need no offset."""
    mx = ds.GetRasterBand(1).ComputeRasterMinMax(False)[1]
    return 0 if mx > 100 else 2000


def forest_blocks(tile: str) -> np.ndarray:
    out = np.zeros((NB, NB), dtype=np.uint8)
    if not (rc.RAW / "tcl30" / f"{tile}.tif").exists() or not (rc.RAW / "primary" / f"{tile}.tif").exists():
        return out                                          # 10N_140E: no tile, no Indonesian land
    ds_l = gdal.Open(str(rc.RAW / "tcl30" / f"{tile}.tif"))
    ds_p = gdal.Open(str(rc.RAW / "primary" / f"{tile}.tif"))
    base = loss_base(ds_l)
    end = rc.KF3["forest_end"]
    nb = rc.NPX // rc.BLOCK
    k = rc.BLOCK // rc.DIST_BLOCK
    need = int(np.ceil(rc.KF3["block_forest_min"] * rc.DIST_BLOCK * rc.DIST_BLOCK))
    for br in range(nb):
        for bc in range(nb):
            x, y = bc * rc.BLOCK, br * rc.BLOCK
            prim = ds_p.GetRasterBand(1).ReadAsArray(x, y, rc.BLOCK, rc.BLOCK)
            if not prim.any():
                continue
            loss = ds_l.GetRasterBand(1).ReadAsArray(x, y, rc.BLOCK, rc.BLOCK).astype(np.int16)
            lost = (loss > 0) & (loss + base <= end) if base else (loss > 0) & (loss <= end)
            f = (prim == 1) & ~lost
            cnt = f.reshape(k, rc.DIST_BLOCK, k, rc.DIST_BLOCK).sum(axis=(1, 3))
            out[br * k:(br + 1) * k, bc * k:(bc + 1) * k] = (cnt >= need).astype(np.uint8)
    return out


def neighbour(tile: str, dlat: int, dlon: int) -> str | None:
    west, north = rc.tile_origin(tile)
    lat, lon = int(north + dlat * rc.TILE_DEG), int(west + dlon * rc.TILE_DEG)
    name = f"{abs(lat):02d}{'N' if lat >= 0 else 'S'}_{abs(lon):03d}{'E' if lon >= 0 else 'W'}"
    return name if name in rc.TILES else None


def bands(tile: str) -> np.ndarray:
    from scipy.ndimage import distance_transform_edt
    big = np.zeros((NB + 2 * HALO, NB + 2 * HALO), dtype=np.uint8)
    for dr in (-1, 0, 1):
        for dc in (-1, 0, 1):
            nm = neighbour(tile, -dr, dc)                 # row +1 is south, a tile 10 degrees lower
            if nm is None:
                continue
            a = np.load(DIST / f"{nm}_forest.npy", mmap_mode="r")
            rs = slice(0, NB) if dr == 0 else (slice(NB - HALO, NB) if dr == -1 else slice(0, HALO))
            cs = slice(0, NB) if dc == 0 else (slice(NB - HALO, NB) if dc == -1 else slice(0, HALO))
            r0 = HALO if dr == 0 else (0 if dr == -1 else HALO + NB)
            c0 = HALO if dc == 0 else (0 if dc == -1 else HALO + NB)
            sub = np.asarray(a[rs, cs])
            big[r0:r0 + sub.shape[0], c0:c0 + sub.shape[1]] = sub
    d = distance_transform_edt(big).astype(np.float32)[HALO:HALO + NB, HALO:HALO + NB]
    km = d * np.float32(rc.DIST_BLOCK * rc.PX * rc.KM_PER_DEG)
    e1, e2, e5 = rc.KF3["bands_km"]
    band = np.zeros_like(km, dtype=np.uint8)              # 0: under 1 km, and every non-forest block (distance 0)
    band[km >= e1] = 1
    band[km >= e2] = 2
    band[km >= e5] = 3
    return band


def main() -> None:
    DIST.mkdir(parents=True, exist_ok=True)
    for t in rc.TILES:
        p = DIST / f"{t}_forest.npy"
        if not p.exists():
            np.save(p, forest_blocks(t))
            rc.log(f"  {t}: forest blocks {int(np.load(p).sum()):,}")
    summary = {}
    for t in rc.TILES:
        p = DIST / f"{t}_band.npy"
        if not p.exists():
            np.save(p, bands(t))
        b = np.load(p)
        f = np.load(DIST / f"{t}_forest.npy")
        summary[t] = {"forest_blocks": int(f.sum()),
                      "band_counts_forest": {int(k): int((b[f == 1] == k).sum()) for k in range(4)}}
        rc.log(f"  {t}: bands {summary[t]['band_counts_forest']}")
    rc.write_json(DIST / "summary.json", {"rule": "spec KF-3 strata; see this module's docstring",
                                          "tiles": summary, "written": rc.utc_now(), "code": rc.code_hashes()})


if __name__ == "__main__":
    main()
