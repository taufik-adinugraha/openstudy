"""5-day CHIRPS rainfall over Java and Bali, 1981 to now, kept as the full grid.

BMKG's onset rule counts rain in 10-day periods, so the monthly CHIRPS on disk cannot express
it. CHIRPS v3 publishes one cloud-optimised GeoTIFF per 5-day period (pentad) at 0.05 deg, and
the rice case showed that a window can be range-read from each without downloading the
global file (pipeline/ingest_climate.py there). This reads the same files for a Java-Bali box
and keeps the WHOLE window, not regency averages: averaging over each regency, or over its
paddy only, can then be redone at will without touching the network again.

One compressed file per year in data/chirps_pentad/, written only when the year is complete,
so an interrupted run resumes at the first missing year. Pentads the server does not have
(CHIRPS's cog tree lacks April-May 2026) are recorded as missing, never silently zero.

CHC notes that a past bug set rainfall to ZERO where infrared data was missing, "always a
problem for Eastern Australia/Indonesia/Japan"; it was reprocessed in 2015. Exact-zero pixels
are counted per pentad and kept in the record, so the caveat is checked, not assumed.
"""

from __future__ import annotations

import json
import os
import sys
import time

import numpy as np

from config import DATA

URL = "https://data.chc.ucsb.edu/products/CHIRPS/v3.0/pentads/global/cogs/chirps-v3.0.{y}.{m:02d}.{p}.cog"
BOX = (105.0, -9.0, 116.8, -5.7)            # west, south, east, north: Java, Madura, Bali
OUT = DATA / "chirps_pentad"
GDAL = {"GDAL_DISABLE_READDIR_ON_OPEN": "EMPTY_DIR", "CPL_VSIL_CURL_ALLOWED_EXTENSIONS": ".cog",
        "GDAL_HTTP_MULTIRANGE": "YES", "GDAL_HTTP_MERGE_CONSECUTIVE_RANGES": "YES",
        "GDAL_HTTP_MAX_RETRY": "4", "GDAL_HTTP_RETRY_DELAY": "3", "VSI_CACHE": "TRUE"}


def read_year(y: int):
    import rasterio
    from rasterio.windows import from_bounds

    grids, meta, missing, zeros = [], None, [], {}
    for m in range(1, 13):
        for p in range(1, 7):
            url = URL.format(y=y, m=m, p=p)
            try:
                with rasterio.open(f"/vsicurl/{url}") as ds:
                    win = from_bounds(*BOX, transform=ds.transform).round_offsets().round_lengths()
                    a = ds.read(1, window=win).astype("float32")
                    a[a < 0] = np.nan
                    if meta is None:
                        t = ds.window_transform(win)
                        meta = {"west": t.c, "north": t.f, "res": t.a, "rows": a.shape[0], "cols": a.shape[1]}
            except Exception as e:                                   # noqa: BLE001
                missing.append(f"{y}.{m:02d}.{p}: {type(e).__name__}")
                a = None
            if a is None:
                shape = (meta["rows"], meta["cols"]) if meta else None
                grids.append(None if shape is None else np.full(shape, np.nan, "float32"))
                continue
            zeros[f"{m:02d}.{p}"] = int(np.sum(a == 0))
            grids.append(a)
    if meta is None:
        raise RuntimeError(f"no pentad of {y} could be read")
    grids = [g if g is not None else np.full((meta["rows"], meta["cols"]), np.nan, "float32") for g in grids]
    return np.stack(grids), meta, missing, zeros


def main() -> None:
    os.environ.update(GDAL)
    OUT.mkdir(parents=True, exist_ok=True)
    y0 = int(sys.argv[1]) if len(sys.argv) > 1 else 1981
    y1 = int(sys.argv[2]) if len(sys.argv) > 2 else time.gmtime().tm_year
    log = OUT / "log.json"
    record = json.loads(log.read_text()) if log.exists() else {}
    for y in range(y0, y1 + 1):
        f = OUT / f"{y}.npz"
        if f.exists() and str(y) in record and not record[str(y)]["missing"]:
            continue
        t0 = time.time()
        cube, meta, missing, zeros = read_year(y)
        np.savez_compressed(f, rain=cube)
        record[str(y)] = {"meta": meta, "missing": missing, "exact_zero_pixels": zeros,
                          "seconds": round(time.time() - t0), "fetched": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
        log.write_text(json.dumps(record, indent=1))
        print(f"  {y}: {cube.shape[0]} pentads x {meta['rows']}x{meta['cols']}, {len(missing)} missing, "
              f"{round(time.time() - t0)} s", flush=True)


if __name__ == "__main__":
    main()
