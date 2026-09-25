"""Stage 3b · weather at the stations from NASA POWER (daily point API, open, no key).

POWER serves MERRA-2 / GEOS-IT meteorology on the MERRA-2 grid (0.5 deg x 0.625 deg), so the
stations are grouped by that grid and each cell is asked for once, at the coordinates of its first
station. Days are POWER's local solar time days (time-standard=LST), within an hour of civil time
across mainland South-East Asia. Precipitation (PRECTOTCORR, bias-corrected) and 10 m wind are the
reason to add it: GEOS-CF has neither in v2 at 10 m, and POWER runs to within days of the present.

Raw responses: data/raw/power/<cell>.json.gz. Output: data/power_days.parquet (power_cell, date, pw_*).
"""

from __future__ import annotations

import numpy as np
import pandas as pd

import config
import util
from util import log

RAW = config.RAW_DIR / "power"
ST = config.DATA_DIR / "stations.parquet"
OUT = config.DATA_DIR / "power_days.parquet"
NAMES = {"PRECTOTCORR": "pw_precip_mm", "WS10M": "pw_ws10m", "WD10M": "pw_wd10m", "WS2M": "pw_ws2m",
         "T2M": "pw_t2m", "RH2M": "pw_rh2m", "PS": "pw_ps_kpa", "ALLSKY_SFC_SW_DWN": "pw_swdown"}


def power_cell(lat, lon) -> list[str]:
    dy, dx = config.POWER_CELL_DEG
    return [f"{round(a / dy) * dy:.3f}_{round(b / dx) * dx:.3f}" for a, b in zip(lat, lon)]


def fetch(cell: str, lat: float, lon: float) -> dict:
    p = RAW / f"{cell}.json.gz"
    if p.exists():
        return util.read_gz(p)
    r = util.get(config.POWER_URL, params={
        "parameters": ",".join(config.POWER_PARAMS), "community": "RE", "latitude": f"{lat:.4f}",
        "longitude": f"{lon:.4f}", "start": config.START.replace("-", ""), "end": config.END.replace("-", ""),
        "format": "JSON", "time-standard": "LST"}, timeout=300)
    j = r.json()
    util.write_gz(p, j)
    return j


def main() -> None:
    st = pd.read_parquet(ST)
    st["power_cell"] = power_cell(st["lat"], st["lon"])
    reps = st.groupby("power_cell").first()[["lat", "lon"]]
    log(f"{len(st)} stations in {len(reps)} POWER cells")
    frames = []
    for k, (cell, r) in enumerate(reps.iterrows()):
        try:
            j = fetch(cell, r["lat"], r["lon"])
        except Exception as e:                                   # noqa: BLE001
            log(f"  {cell}: {type(e).__name__} {str(e)[:120]}; skipped, rerun to retry")
            continue
        par = j["properties"]["parameter"]
        fill = j.get("header", {}).get("fill_value", -999.0)
        df = pd.DataFrame({NAMES[k2]: pd.Series(v) for k2, v in par.items() if k2 in NAMES})
        df = df.replace(fill, np.nan)
        df.index = pd.to_datetime(df.index, format="%Y%m%d")
        df = df.rename_axis("date").reset_index()
        df.insert(0, "power_cell", cell)
        frames.append(df)
        if (k + 1) % 25 == 0:
            log(f"  {k + 1}/{len(reps)} cells")
    out = pd.concat(frames, ignore_index=True)
    out.to_parquet(OUT, index=False)
    last = out.dropna(subset=["pw_precip_mm"])["date"].max()
    log(f"wrote {OUT.name}: {len(out):,} cell-days, {out['power_cell'].nunique()} cells, precipitation to {last.date()}")


if __name__ == "__main__":
    main()
