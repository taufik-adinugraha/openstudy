"""Preliminary 5-day CHIRPS for the pentads the final record does not have yet.

CHC publishes each pentad as PRELIMINARY (fewer stations, released within days) weeks before the
final, which chirps_pentad.py reads. The season under way needs the preliminary ones: this
reads every preliminary pentad after the last final one, for the same Java-Bali window, into
data/chirps_prelim/{year}.npz, with a record of which pentads are preliminary. They are only
ever used as provisional: the onset they give is labelled so, and replaced once the final
pentad exists. They never enter a check.
"""

from __future__ import annotations

import json
import os
import re
import time

import numpy as np
import requests

from chirps_pentad import BOX, GDAL, OUT as FINAL
from config import DATA

PRELIM = "https://data.chc.ucsb.edu/products/CHIRPS/v3.0/prelim/pentads/global/tifs/"
OUT = DATA / "chirps_prelim"


def listing() -> list[tuple[int, int, int]]:
    html = requests.get(PRELIM, headers={"User-Agent": "Mozilla/5.0"}, timeout=120).text
    return sorted({(int(y), int(m), int(p)) for y, m, p in re.findall(r"chirps-v3\.0\.(\d{4})\.(\d{2})\.(\d)\.tif", html)})


def main() -> None:
    import rasterio
    from rasterio.windows import from_bounds

    os.environ.update({**GDAL, "CPL_VSIL_CURL_ALLOWED_EXTENSIONS": ".tif"})
    record = json.loads((FINAL / "log.json").read_text())
    last_final = max(int(y) for y, v in record.items() if len(v["missing"]) < 72)
    final_missing = set(record[str(last_final)]["missing"])
    meta = record[str(last_final)]["meta"]
    OUT.mkdir(parents=True, exist_ok=True)
    want = [t for t in listing() if t[0] == last_final and f"{t[0]}.{t[1]:02d}.{t[2]}" in
            {m.split(":")[0] for m in final_missing}]
    cube = np.full((72, meta["rows"], meta["cols"]), np.nan, "float32")
    got = []
    for y, m, p in want:
        with rasterio.open(f"/vsicurl/{PRELIM}chirps-v3.0.{y}.{m:02d}.{p}.tif") as ds:
            win = from_bounds(*BOX, transform=ds.transform).round_offsets().round_lengths()
            a = ds.read(1, window=win).astype("float32")
            a[a < 0] = np.nan
            if a.shape != (meta["rows"], meta["cols"]):
                raise SystemExit(f"preliminary grid {a.shape} differs from final {meta['rows']}x{meta['cols']}")
        cube[(m - 1) * 6 + (p - 1)] = a
        got.append(f"{y}.{m:02d}.{p}")
    np.savez_compressed(OUT / f"{last_final}.npz", rain=cube)
    (OUT / "log.json").write_text(json.dumps({"year": last_final, "preliminary": got,
                                              "fetched": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}, indent=1))
    print(f"  {len(got)} preliminary pentads for {last_final}: {got[:1]} .. {got[-1:]}")


if __name__ == "__main__":
    main()
