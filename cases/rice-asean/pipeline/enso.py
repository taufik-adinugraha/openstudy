"""ENSO indices, loaded as NOAA CPC publishes them today: ONI, RONI (monthly, 3-month running) and
the weekly Nino 3.4.

NOAA's official ENSO index has been the Relative ONI since 1 February 2026 (NWS Public
Information Statement 26-05, 13 January 2026: the Nino 3.4 anomaly minus the tropical-mean SST
anomaly, 20N-20S, rescaled to the traditional amplitude, 3-month mean;
https://www.weather.gov/media/notification/pdf_2026/pns26-05_Relative_ONI.pdf). The classic ONI
is still updated, on the updated SST basis, so values stored before the switch are not
comparable with today's. Every file is kept as downloaded, with its fetch time and sha256, so a
later vintage can be told apart. The weekly parser is el-nino-rice's (ingest_public.nino_weekly).

Writes data/enso/{oni,roni,nino34_weekly}.parquet, the raw files, and data/enso/enso.json.
"""

from __future__ import annotations

import hashlib
import json
import time

import pandas as pd
import requests

from config import DATA, ENSO, UA

OUT = DATA / "enso"
SEASONS = ["DJF", "JFM", "FMA", "MAM", "AMJ", "MJJ", "JJA", "JAS", "ASO", "SON", "OND", "NDJ"]


def seasonal(text: str, value_col: str) -> pd.DataFrame:
    rows = []
    for line in text.splitlines():
        f = line.split()
        if len(f) < 3 or f[0] not in SEASONS:
            continue
        rows.append({"season": f[0], "year": int(f[1]), "centre_month": SEASONS.index(f[0]) + 1,
                     value_col: float(f[-1]), **({"total": float(f[2])} if len(f) >= 4 else {})})
    return pd.DataFrame(rows)


def nino_weekly(b: bytes) -> pd.DataFrame:
    rows = []
    for line in b.decode().splitlines():
        if len(line) < 49 or not line[1:3].isdigit():
            continue
        k = 2                                            # Nino 1+2, 3, 3.4, 4
        rows.append({"week": pd.to_datetime(line[1:10], format="%d%b%Y"),
                     "sst": float(line[10 + 13 * k:19 + 13 * k]), "anom": float(line[19 + 13 * k:23 + 13 * k])})
    return pd.DataFrame(rows)


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    rec = {"official_index": "RONI since 2026-02-01 (NWS PNS 26-05)", "files": {}}
    for name, url in ENSO.items():
        r = requests.get(url, headers=UA, timeout=120)
        r.raise_for_status()
        raw = OUT / f"{name}.{'for' if name == 'nino34_weekly' else 'txt'}"
        raw.write_bytes(r.content)
        if name == "nino34_weekly":
            d = nino_weekly(r.content)
            span = [str(d["week"].min().date()), str(d["week"].max().date())]
        else:
            d = seasonal(r.text, "anom")
            span = [f"{d.iloc[0]['season']} {d.iloc[0]['year']}", f"{d.iloc[-1]['season']} {d.iloc[-1]['year']}"]
        d.to_parquet(OUT / f"{name}.parquet", index=False)
        rec["files"][name] = {"url": url, "rows": len(d), "span": span, "sha256": hashlib.sha256(r.content).hexdigest(),
                              "last_modified": r.headers.get("Last-Modified"),
                              "fetched": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
        print(f"  {name}: {len(d)} rows, {span[0]} .. {span[1]}")
    (OUT / "enso.json").write_text(json.dumps(rec, indent=1))


if __name__ == "__main__":
    main()
