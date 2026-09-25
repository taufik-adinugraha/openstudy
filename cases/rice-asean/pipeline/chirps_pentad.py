"""5-day CHIRPS v3 (final) over each new region's box, 1981 to now, kept as the full grid.

As el-nino-rice/pipeline/chirps_pentad.py does for Java (whose cubes are reused, not re-read):
each pentad is one cloud-optimised GeoTIFF, and only the window over a region's box is
range-read. The four new boxes are read from one open of each file, so the tiles they share are
fetched once. One compressed file per region and year in data/chirps_pentad/<region>/<year>.npz,
written when the year is read; a year with missing pentads (the months not yet final) is read
again on the next run. Missing pentads are NaN and listed, never zero. Exact-zero pixels are
counted per pentad (CHC's old infrared-gap bug set rain to zero over Indonesia; the count lets
that be checked here too).

    uv run python pipeline/chirps_pentad.py [first_year] [last_year]
"""

from __future__ import annotations

import json
import os
import sys
import time
from concurrent.futures import ThreadPoolExecutor

import numpy as np

from config import CHIRPS_PENTAD, DATA, GDAL, NEW_REGIONS, REGIONS

OUT = DATA / "chirps_pentad"
THREADS = 6


def read_pentad(url: str, boxes: dict) -> tuple[dict, dict, str | None]:
    import rasterio
    from rasterio.windows import from_bounds

    grids, metas = {}, {}
    try:
        with rasterio.open(f"/vsicurl/{url}") as ds:
            for r, box in boxes.items():
                win = from_bounds(*box, transform=ds.transform).round_offsets().round_lengths()
                a = ds.read(1, window=win).astype("float32")
                a[a < 0] = np.nan
                t = ds.window_transform(win)
                grids[r] = a
                metas[r] = {"west": t.c, "north": t.f, "res": t.a, "rows": a.shape[0], "cols": a.shape[1]}
    except Exception as e:                                                     # noqa: BLE001
        return {}, {}, f"{type(e).__name__}: {str(e)[:80]}"
    return grids, metas, None


def read_year(y: int, regions: tuple[str, ...]):
    boxes = {r: REGIONS[r]["box"] for r in regions}
    keys = [(m, p) for m in range(1, 13) for p in range(1, 7)]
    with ThreadPoolExecutor(THREADS) as ex:
        res = list(ex.map(lambda k: read_pentad(CHIRPS_PENTAD.format(y=y, m=k[0], p=k[1]), boxes), keys))
    meta = {}
    for g, m, err in res:
        if not err:
            meta = m
            break
    if not meta:
        raise RuntimeError(f"no pentad of {y} could be read")
    out = {}
    for r in regions:
        shape = (meta[r]["rows"], meta[r]["cols"])
        cube, missing, zeros = [], [], {}
        for (m, p), (g, _, err) in zip(keys, res):
            if err:
                missing.append(f"{y}.{m:02d}.{p}: {err.split(':')[0]}")
                cube.append(np.full(shape, np.nan, "float32"))
                continue
            zeros[f"{m:02d}.{p}"] = int(np.sum(g[r] == 0))
            cube.append(g[r])
        out[r] = (np.stack(cube), meta[r], missing, zeros)
    return out


def main() -> None:
    os.environ.update(GDAL)
    y0 = int(sys.argv[1]) if len(sys.argv) > 1 else 1981
    y1 = int(sys.argv[2]) if len(sys.argv) > 2 else time.gmtime().tm_year
    log = OUT / "log.json"
    OUT.mkdir(parents=True, exist_ok=True)
    record = json.loads(log.read_text()) if log.exists() else {}
    for y in range(y0, y1 + 1):
        todo = tuple(r for r in NEW_REGIONS if not ((OUT / r / f"{y}.npz").exists()
                                                    and not record.get(r, {}).get(str(y), {"missing": [1]})["missing"]))
        if not todo:
            continue
        t0 = time.time()
        got = read_year(y, todo)
        for r, (cube, meta, missing, zeros) in got.items():
            (OUT / r).mkdir(exist_ok=True)
            np.savez_compressed(OUT / r / f"{y}.npz", rain=cube)
            record.setdefault(r, {})[str(y)] = {
                "meta": meta, "missing": missing, "exact_zero_pixels": zeros,
                "fetched": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
        log.write_text(json.dumps(record, indent=1))
        n_miss = {r: len(v[2]) for r, v in got.items()}
        print(f"  {y}: {', '.join(f'{r} {v[0].shape[1]}x{v[0].shape[2]}' for r, v in got.items())}; "
              f"missing {n_miss}; {round(time.time() - t0)} s", flush=True)


if __name__ == "__main__":
    main()
