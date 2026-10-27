"""Season track: CHIRPS v3.0 daily rainfall on the 1,539 study cells, 1 March-15 October of 2012-2026.

    python season_fetch_chirps.py [first_year last_year]

Product: CHIRPS v3.0 daily FINAL, satellite-disaggregated ("sat"), 0.25 deg global GeoTIFFs
(data.chc.ucsb.edu/products/CHIRPS/v3.0/daily/final/sat/p25/). Where the final file is not yet published (October
2026), the PRELIMINARY 0.05 deg file (daily/prelim/sat/) is used and the day is flagged prelim=1.
Only the rows over the box are read (HTTP range reads through GDAL /vsicurl/); nothing raw is stored.

Regridding is conservative. CHIRPS 0.25 deg pixels are offset half a pixel from the case's cells (pixel edges on
multiples of 0.25, case cell centres on multiples of 0.25), so each case cell is the mean of the four pixels that
overlap it by a quarter each. A 0.05 deg file contributes a 6 x 6 pixel block per cell with half weights on the
edge rows and columns. Missing pixels (negative values) drop out of the weights.
Output: data/season/chirps/<year>.parquet  (cell, day, rain_mm, prelim)
"""
from __future__ import annotations

import os
import sys
import time
from datetime import date, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import season_common as S  # noqa: E402

FINAL = ("https://data.chc.ucsb.edu/products/CHIRPS/v3.0/daily/final/sat/p25/{y}/"
         "chirps-v3.0.sat.{y}.{m:02d}.{d:02d}.tif")
PRELIM = ("https://data.chc.ucsb.edu/products/CHIRPS/v3.0/daily/prelim/sat/{y}/"
          "chirps-v3.0.prelim.{y}.{m:02d}.{d:02d}.tif")
OUT = S.WORK / "chirps"
FIRST_MD, LAST_MD = (3, 1), (10, 15)


def gdal_env():
    os.environ.setdefault("GDAL_DISABLE_READDIR_ON_OPEN", "EMPTY_DIR")
    os.environ.setdefault("CPL_VSIL_CURL_ALLOWED_EXTENSIONS", ".tif")
    os.environ.setdefault("GDAL_HTTP_MAX_RETRY", "4")
    os.environ.setdefault("GDAL_HTTP_RETRY_DELAY", "3")
    os.environ.setdefault("VSI_CACHE", "FALSE")


def weights(res: float, row0: int, col0: int, nrow: int, ncol: int, cells):
    """Sparse (cells x window pixels) conservative weights for a global grid starting 60N, 180W."""
    import numpy as np
    from scipy.sparse import csr_matrix
    rows, cols, vals = [], [], []
    k = int(round(0.25 / res))                 # pixels per cell side: 1 (p25) or 5 (p05)
    for i, (clat, clon) in enumerate(zip(cells["clat"].to_numpy(), cells["clon"].to_numpy())):
        if k == 1:
            r_top = int(round((60.0 - (clat + 0.125)) / res - 0.5))
            c_left = int(round((clon - 0.125 + 180.0) / res - 0.5))
            rr = [(r_top, 1.0), (r_top + 1, 1.0)]
            cc = [(c_left, 1.0), (c_left + 1, 1.0)]
        else:
            r_top = int(round((60.0 - (clat + 0.125)) / res - 0.5))
            c_left = int(round((clon - 0.125 + 180.0) / res - 0.5))
            wv = [0.5] + [1.0] * (k - 1) + [0.5]
            rr = [(r_top + j, wv[j]) for j in range(k + 1)]
            cc = [(c_left + j, wv[j]) for j in range(k + 1)]
        for r, wr in rr:
            for c, wc in cc:
                rows.append(i)
                cols.append((r - row0) * ncol + (c - col0))
                vals.append(wr * wc)
    return csr_matrix((vals, (rows, cols)), shape=(len(cells), nrow * ncol))


def read_day(url: str, res: float, cells, W_cache: dict, whole_file: bool = False):
    import numpy as np
    import rasterio
    from rasterio.windows import Window
    # window covering every cell's pixels: centres 6.125 N .. -9.125 S, 94.875 E .. 119.125 E
    row0 = int(round((60.0 - 6.125) / res - 0.5))
    row1 = int(round((60.0 + 9.125) / res - 0.5))
    col0 = int(round((94.875 + 180.0) / res - 0.5))
    col1 = int(round((119.125 + 180.0) / res - 0.5))
    nrow, ncol = row1 - row0 + 1, col1 - col0 + 1
    path = "/vsicurl/" + url
    tmp = None
    if whole_file:
        # one plain GET per file (CHC refused this machine after the many range requests of /vsicurl/ reads of
        # the 0.05 deg preliminary files); the global file is cropped and deleted before the next is fetched
        import requests
        tmp = S.RAW / "chirps_tmp" / url.rsplit("/", 1)[1]
        tmp.parent.mkdir(parents=True, exist_ok=True)
        r = requests.get(url, timeout=600)
        r.raise_for_status()
        tmp.write_bytes(r.content)
        path = str(tmp)
    try:
        with rasterio.open(path) as src:
            assert abs(src.transform.a - res) < 1e-9 and abs(src.transform.f - 60.0) < 1e-9, src.transform
            arr = src.read(1, window=Window(col0, row0, ncol, nrow)).astype("float64")
    finally:
        if tmp is not None:
            tmp.unlink(missing_ok=True)
    if res not in W_cache:
        W_cache[res] = weights(res, row0, col0, nrow, ncol, cells)
    W = W_cache[res]
    v = arr.ravel()
    ok = np.isfinite(v) & (v >= 0)
    num = W @ np.where(ok, v, 0.0)
    den = W @ ok.astype("float64")
    return np.where(den > 0, num / np.maximum(den, 1e-12), np.nan)


def listing(y: int) -> set:
    """The days that have a FINAL 0.25 deg file, from one directory listing (no per-file probing)."""
    import re
    import requests
    txt = requests.get(FINAL.rsplit("/", 1)[0].format(y=y) + "/", timeout=120).text
    return set(re.findall(r"chirps-v3\.0\.sat\.(\d{4}\.\d{2}\.\d{2})\.tif", txt))


def exists(url: str) -> bool:
    import requests
    try:
        return requests.head(url, timeout=60).status_code == 200
    except Exception:                                      # noqa: BLE001
        return False


def year(y: int, cells, W_cache) -> None:
    import numpy as np
    import pandas as pd
    dest = OUT / f"{y}.parquet"
    if dest.exists():
        return
    d, end = date(y, *FIRST_MD), date(y, *LAST_MD)
    frames = []
    current = y == date.today().year
    final_days = listing(y) if current else None
    while d <= end:
        url, res, pre = FINAL.format(y=y, m=d.month, d=d.day), 0.25, 0
        if current and d.strftime("%Y.%m.%d") not in final_days:
            url, res, pre = PRELIM.format(y=y, m=d.month, d=d.day), 0.05, 1
        for attempt in range(4):
            try:
                vals = read_day(url, res, cells, W_cache, whole_file=current)
                break
            except Exception as exc:                       # noqa: BLE001
                S.log(f"  {d} attempt {attempt + 1}: {type(exc).__name__} {exc}")
                if "403" in str(exc):
                    raise                                  # refused: stop at once, never retry into a block
                time.sleep(60 * (attempt + 1))
        else:
            raise RuntimeError(f"CHIRPS {d} failed four times")
        if current:
            time.sleep(10.0)                               # one request every 10 s (CHC rate-limited this machine)
        frames.append(pd.DataFrame({"cell": cells["cell"].to_numpy(), "day": pd.Timestamp(d),
                                    "rain_mm": vals.astype("float32"), "prelim": np.int8(pre)}))
        d += timedelta(days=1)
    out = pd.concat(frames, ignore_index=True)
    OUT.mkdir(parents=True, exist_ok=True)
    out.to_parquet(dest, index=False)
    S.log(f"chirps {y}: {out['day'].nunique()} days, prelim days {int(out.groupby('day').prelim.max().sum())}, "
          f"missing cell-days {int(out['rain_mm'].isna().sum())}")


def main() -> None:
    gdal_env()
    cells = S.study_cells()
    ys = list(range(int(sys.argv[1]), int(sys.argv[2]) + 1)) if len(sys.argv) > 2 else S.YEARS
    W_cache: dict = {}
    for y in ys:
        year(y, cells, W_cache)


if __name__ == "__main__":
    main()
