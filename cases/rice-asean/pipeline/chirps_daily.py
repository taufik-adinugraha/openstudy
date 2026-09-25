"""Daily CHIRPS v3 (final, 'rnl') over each new region's box, 1981 to now, kept as the full grid.

Three of the national onset rules count rainy days or 5-day totals (Viet Nam's southern station,
PAGASA, TMD), which pentads cannot express. CHIRPS v3 publishes daily fields made by splitting
each pentad total with ERA5's daily ratios ('rnl', from 1981; CHC's readme in
daily/prelim/readme.txt), so a day's rain sums back to the pentad. The files are strip-organised
GeoTIFFs (one row per strip, LZW), so a window read fetches only the rows of a box: about 1.5 MB
a day for the four boxes together. BMKG's rule, which counts 10-day totals, uses the pentads.

Java is not read: its rule (BMKG) needs only pentads, and its pentads come from el-nino-rice.
One file per region and year in data/chirps_daily/<region>/<year>.npz (rain[day, row, col],
day 0 = 1 January), and one record per year in data/chirps_daily/log/<year>.json, so several
year ranges can run side by side (log.json, if present, is an older combined record). Missing
days are NaN and listed. The grid is the pentad grid (the same window arithmetic on the same
0.05 degree transform), which coverage.py checks.

    uv run python pipeline/chirps_daily.py [first_year] [last_year]
"""

from __future__ import annotations

import datetime as dt
import json
import os
import sys
import time
from concurrent.futures import ThreadPoolExecutor

import numpy as np

from chirps_pentad import read_pentad
from config import CHIRPS_DAILY, DATA, GDAL, NEW_REGIONS, REGIONS

OUT = DATA / "chirps_daily"
THREADS = 8


def days_of(y: int) -> list[dt.date]:
    d0 = dt.date(y, 1, 1)
    return [d0 + dt.timedelta(k) for k in range((dt.date(y + 1, 1, 1) - d0).days)]


def records() -> dict:
    """Every year's record: the per-year files, over the older combined log.json."""
    old = OUT / "log.json"
    rec = json.loads(old.read_text()) if old.exists() else {}
    for f in (OUT / "log").glob("*.json"):
        rec[f.stem] = json.loads(f.read_text())
    return rec


def main() -> None:
    os.environ.update(GDAL)
    y0 = int(sys.argv[1]) if len(sys.argv) > 1 else 1981
    y1 = int(sys.argv[2]) if len(sys.argv) > 2 else time.gmtime().tm_year
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "log").mkdir(exist_ok=True)
    record = records()
    boxes = {r: REGIONS[r]["box"] for r in NEW_REGIONS}
    today = dt.date.today()
    for y in range(y0, y1 + 1):
        if str(y) in record and not record[str(y)]["missing"] and all((OUT / r / f"{y}.npz").exists() for r in boxes):
            continue
        t0 = time.time()
        days = [d for d in days_of(y) if d < today]
        with ThreadPoolExecutor(THREADS) as ex:
            res = list(ex.map(lambda d: read_pentad(CHIRPS_DAILY.format(y=d.year, m=d.month, d=d.day), boxes), days))
        meta = next((m for _, m, err in res if not err), None)
        if meta is None:
            print(f"  {y}: no day could be read", flush=True)
            continue
        missing = [f"{d.isoformat()}: {err.split(':')[0]}" for d, (_, _, err) in zip(days, res) if err]
        n_all = len(days_of(y))
        for r in boxes:
            shape = (meta[r]["rows"], meta[r]["cols"])
            cube = np.full((n_all,) + shape, np.nan, "float32")
            for k, (g, _, err) in enumerate(res):
                if not err:
                    cube[k] = g[r]
            (OUT / r).mkdir(exist_ok=True)
            np.savez_compressed(OUT / r / f"{y}.npz", rain=cube)
        unread = n_all - len(days)
        rec = {"meta": meta, "missing": missing + ([f"{unread} days not yet due"] if unread else []),
               "days_read": len(days) - len(missing), "fetched": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
        (OUT / "log" / f"{y}.json").write_text(json.dumps(rec, indent=1))
        print(f"  {y}: {len(days) - len(missing)} days, {len(missing)} missing, {round(time.time() - t0)} s", flush=True)


if __name__ == "__main__":
    main()
