"""Preliminary CHIRPS for the season under way: the pentads and days the final record lacks.

CHC releases each pentad as PRELIMINARY two days after it ends (few gauges: 2-5 in the Java and
Mekong boxes), and the final one about three weeks after the month. This reads, for every box
(Java's included, on el-nino's grid), each preliminary pentad after the last final one, and for
the four new boxes each preliminary DAY after the last final day. The preliminary daily fields
are split with IMERG ratios ('sat'), not ERA5 ('rnl') as the history is; recorded in the log.
Preliminary values are provisional: series.py labels them, and they never replace a final one.

Writes data/chirps_prelim/<region>/pentad_<year>.npz (72 x grid, NaN where not preliminary),
data/chirps_prelim/<region>/daily_<year>.npz (days x grid) and data/chirps_prelim/log.json.
"""

from __future__ import annotations

import datetime as dt
import json
import os
import re
import time

import numpy as np
import requests

from chirps_daily import records as daily_records
from chirps_pentad import OUT as FINAL, read_pentad
from config import CHIRPS, CHIRPS_DAILY_PRELIM, CHIRPS_PENTAD_PRELIM, DATA, EL_NINO, GDAL, NEW_REGIONS, REGIONS, UA

OUT = DATA / "chirps_prelim"


def pentad_listing() -> list[tuple[int, int, int]]:
    html = requests.get(CHIRPS_PENTAD_PRELIM, headers=UA, timeout=120).text
    return sorted({(int(y), int(m), int(p)) for y, m, p in re.findall(r"chirps-v3\.0\.(\d{4})\.(\d{2})\.(\d)\.tif", html)})


def daily_listing(y: int) -> list[dt.date]:
    html = requests.get(f"{CHIRPS}/daily/prelim/sat/{y}/", headers=UA, timeout=120).text
    return sorted({dt.date(int(a), int(b), int(c))
                   for a, b, c in re.findall(r"chirps-v3\.0\.prelim\.(\d{4})\.(\d{2})\.(\d{2})\.tif", html)})


def final_pentad_log(region: str) -> dict:
    if region == "java":
        return json.loads((EL_NINO / "chirps_pentad" / "log.json").read_text())
    return json.loads((FINAL / "log.json").read_text())[region]


def main() -> None:
    os.environ.update(GDAL)
    OUT.mkdir(parents=True, exist_ok=True)
    listing = pentad_listing()
    log = {"fetched": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "pentads": {}, "days": {},
           "daily_split": "IMERG Late ratios ('sat'); the final history uses ERA5 ('rnl')"}
    # pentads, all five boxes
    for region in REGIONS:
        rec = final_pentad_log(region)
        last = max(int(y) for y, v in rec.items() if len(v["missing"]) < 72)
        missing = {m.split(":")[0] for m in rec[str(last)]["missing"]}
        meta = rec[str(last)]["meta"]
        want = [t for t in listing if t[0] == last and f"{t[0]}.{t[1]:02d}.{t[2]}" in missing]
        cube = np.full((72, meta["rows"], meta["cols"]), np.nan, "float32")
        got = []
        for y, m, p in want:
            g, gm, err = read_pentad(f"{CHIRPS_PENTAD_PRELIM}chirps-v3.0.{y}.{m:02d}.{p}.tif", {region: REGIONS[region]["box"]})
            if err:
                continue
            if g[region].shape != cube.shape[1:]:
                raise SystemExit(f"{region}: preliminary grid {g[region].shape} differs from final {cube.shape[1:]}")
            cube[(m - 1) * 6 + (p - 1)] = g[region]
            got.append(f"{y}.{m:02d}.{p}")
        (OUT / region).mkdir(exist_ok=True)
        np.savez_compressed(OUT / region / f"pentad_{last}.npz", rain=cube)
        log["pentads"][region] = {"year": last, "preliminary": got}
        print(f"  {region}: {len(got)} preliminary pentads {got[:1]}..{got[-1:]}", flush=True)
    # days, the four new boxes
    drec = daily_records()
    last_year = max(int(y) for y in drec)
    y = last_year
    d0 = dt.date(y, 1, 1)
    have = drec[str(y)]["days_read"]
    first_missing = d0 + dt.timedelta(have)                       # final days are read from 1 January on
    days = [d for d in daily_listing(y) if d >= first_missing]
    n_all = (dt.date(y + 1, 1, 1) - d0).days
    boxes = {r: REGIONS[r]["box"] for r in NEW_REGIONS}
    cubes = {r: np.full((n_all, drec[str(y)]["meta"][r]["rows"], drec[str(y)]["meta"][r]["cols"]), np.nan, "float32")
             for r in boxes}
    got = []
    for d in days:
        g, _, err = read_pentad(CHIRPS_DAILY_PRELIM.format(y=d.year, m=d.month, d=d.day), boxes)
        if err:
            continue
        for r in boxes:
            cubes[r][(d - d0).days] = g[r]
        got.append(d.isoformat())
    for r in boxes:
        np.savez_compressed(OUT / r / f"daily_{y}.npz", rain=cubes[r])
    log["days"] = {"year": y, "after_final": first_missing.isoformat(), "preliminary": got}
    print(f"  daily: {len(got)} preliminary days {got[:1]}..{got[-1:]}")
    (OUT / "log.json").write_text(json.dumps(log, indent=1))


if __name__ == "__main__":
    main()
