"""The ONI on two more bases, for sensitivities that decide nothing (added after review, 2026-09-26).

The committed primary is NOAA PSL's oni.data as the rice case cached it (definitions.NINO_SOURCE).
CPC's own table has moved to ERSST v6, and NOAA also publishes a relative index (RONI) that
removes the tropics' overall warming. Both are fetched here, kept as downloaded in
data/raw/public/ (so a freeze covers them), and written as one tidy table:

  data/oni_bases.parquet  basis, year, month (centre month of the three-month season, 1 = DJF), value
  data/oni_bases.json     url, bytes, sha256, fetched, last value of each download
"""

from __future__ import annotations

import hashlib
import json
import time

import pandas as pd
import requests

from config import DATA

RAW = DATA / "raw" / "public"
UA = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) openstudy-research"}
SOURCES = {"cpc_v6": ("https://www.cpc.ncep.noaa.gov/data/indices/oni.ascii.txt", "oni_cpc_v6.txt"),
           "roni": ("https://www.cpc.ncep.noaa.gov/data/indices/RONI.ascii.txt", "roni.txt")}
SEASONS = ["DJF", "JFM", "FMA", "MAM", "AMJ", "MJJ", "JJA", "JAS", "ASO", "SON", "OND", "NDJ"]


def parse(text: str, basis: str) -> list[dict]:
    rows = []
    for line in text.splitlines():
        f = line.split()
        if len(f) < 3 or f[0] not in SEASONS:
            continue
        rows.append({"basis": basis, "year": int(f[1]), "month": SEASONS.index(f[0]) + 1, "value": float(f[-1])})
    return rows


def main() -> None:
    RAW.mkdir(parents=True, exist_ok=True)
    rows, record = [], {}
    for basis, (url, name) in SOURCES.items():
        r = requests.get(url, headers=UA, timeout=120)
        r.raise_for_status()
        (RAW / name).write_bytes(r.content)
        got = parse(r.text, basis)
        rows += got
        record[basis] = {"url": url, "file": f"raw/public/{name}", "bytes": len(r.content),
                         "sha256": hashlib.sha256(r.content).hexdigest(),
                         "fetched": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
                         "last": got[-1] if got else None, "header": r.text.splitlines()[0].strip()}
        print(f"  {basis}: {len(got)} seasons, last {got[-1] if got else None}")
    pd.DataFrame(rows).to_parquet(DATA / "oni_bases.parquet", index=False)
    (DATA / "oni_bases.json").write_text(json.dumps(record, indent=1))


if __name__ == "__main__":
    main()
