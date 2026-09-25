"""Public series the sibling cases do not hold: weekly Nino 3.4, the world rice price, the rupiah.

  weekly Nino 3.4   NOAA CPC wksst9120.for (OISST v2, anomalies against 1991-2020), for this
                    season's warmth before the monthly ONI is out
  Thai 5% broken    World Bank Commodity Price Data (the Pink Sheet), monthly USD/tonne, the
                    import-parity price of G-K5
  USD/IDR           ECB euro reference rates via api.frankfurter.app, daily, cross-rated to USD
                    by the service, averaged to months. FRED's series times out from the
                    research network; the ECB rates are the public alternative.

Each file is kept as downloaded in data/raw/public/ and its sha256 recorded in
data/public.json, so a later freeze covers it.
"""

from __future__ import annotations

import hashlib
import io
import json
import time

import pandas as pd
import requests

from config import DATA

RAW = DATA / "raw" / "public"
UA = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) openstudy-research"}
SOURCES = {
    "nino34_weekly": "https://www.cpc.ncep.noaa.gov/data/indices/wksst9120.for",
    "pink_sheet": "{pink}",       # the file moves every month; found on PINK_PAGE at run time
    "usd_idr": "https://api.frankfurter.app/2000-01-01..{today}?from=USD&to=IDR",
}


PINK_PAGE = "https://www.worldbank.org/en/research/commodity-markets"


def pink_url() -> str:
    import re

    html = requests.get(PINK_PAGE, headers=UA, timeout=120).text
    found = sorted(set(re.findall(r"https://thedocs\.worldbank\.org[^\"']*CMO-Historical-Data-Monthly\.xlsx", html)))
    if len(found) != 1:
        raise SystemExit(f"expected one monthly Pink Sheet link on {PINK_PAGE}, found {found}")
    return found[0]


def get(name: str, url: str) -> bytes:
    r = requests.get(url, headers=UA, timeout=180)
    r.raise_for_status()
    RAW.mkdir(parents=True, exist_ok=True)
    ext = {"nino34_weekly": "txt", "pink_sheet": "xlsx", "usd_idr": "json"}[name]
    (RAW / f"{name}.{ext}").write_bytes(r.content)
    return r.content


def nino_weekly(b: bytes) -> pd.DataFrame:
    # Fixed width: a 10-character date, then four regions of 13 (SST 9, anomaly 4). A negative
    # anomaly touches the SST before it ("23.4-0.4"), so the columns are cut by position.
    rows = []
    for line in b.decode().splitlines():
        if len(line) < 49 or not line[1:3].isdigit():
            continue
        k = 2                                            # Nino 1+2, 3, 3.4, 4
        rows.append({"week": pd.to_datetime(line[1:10], format="%d%b%Y"),
                     "sst": float(line[10 + 13 * k:19 + 13 * k]), "anom": float(line[19 + 13 * k:23 + 13 * k])})
    return pd.DataFrame(rows)


def pink_rice(b: bytes) -> pd.DataFrame:
    x = pd.read_excel(io.BytesIO(b), sheet_name="Monthly Prices", header=None)
    head = next(i for i in range(10) if x.iloc[i].astype(str).str.contains("Rice, Thai 5%").any())
    col = int(x.iloc[head][x.iloc[head].astype(str).str.contains("Rice, Thai 5%")].index[0])
    d = x.iloc[head + 1:, [0, col]].copy()
    d.columns = ["period", "usd_t"]
    d = d[d["period"].astype(str).str.match(r"^\d{4}M\d{2}$")]
    d["year"] = d["period"].str[:4].astype(int)
    d["month"] = d["period"].str[5:].astype(int)
    d["usd_t"] = pd.to_numeric(d["usd_t"], errors="coerce")
    return d[["year", "month", "usd_t"]].dropna()


def usd_idr(b: bytes) -> pd.DataFrame:
    r = json.loads(b)["rates"]
    d = pd.DataFrame({"date": pd.to_datetime(list(r)), "idr": [v["IDR"] for v in r.values()]})
    d["year"], d["month"] = d["date"].dt.year, d["date"].dt.month
    return d.groupby(["year", "month"], as_index=False).agg(idr_per_usd=("idr", "mean"), days=("idr", "size"))


def main() -> None:
    today = time.strftime("%Y-%m-%d")
    record = {}
    for name, url in SOURCES.items():
        url = url.format(today=today, pink=pink_url() if name == "pink_sheet" else "")
        b = get(name, url)
        record[name] = {"url": url, "bytes": len(b), "sha256": hashlib.sha256(b).hexdigest(),
                        "fetched": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
        frame = {"nino34_weekly": nino_weekly, "pink_sheet": pink_rice, "usd_idr": usd_idr}[name](b)
        frame.to_parquet(DATA / f"{name}.parquet", index=False)
        last = frame.iloc[-1].to_dict()
        record[name]["rows"], record[name]["last"] = len(frame), {k: str(v) for k, v in last.items()}
        print(f"  {name}: {len(frame)} rows, last {record[name]['last']}")
    (DATA / "public.json").write_text(json.dumps(record, indent=1))


if __name__ == "__main__":
    main()
