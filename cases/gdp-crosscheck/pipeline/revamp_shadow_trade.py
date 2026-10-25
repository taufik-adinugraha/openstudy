"""Track SHADOW, series 7: capital goods exported to Indonesia as its partners record them.

Source: UN Comtrade public API (no key), the `preview` endpoint, classification B4 (BEC Rev.4, which
UNSD converts from the reporters' HS data). Capital goods in BEC are basic classes 41 (capital goods,
except transport equipment) and 521 (transport equipment, industrial). Flow X (exports) from every
reporter to partner 360 (Indonesia), customs and transport totals only (C00, mode 0, partner2 0).
Group reporters (isGroup in the Reporters reference) are excluded so nothing is counted twice.

Deflator: US BLS import price index, end use, capital goods (series EIUIR40000, 2000=100), from the
BLS public API v1 (no key), monthly.

Growth rule (fixed before any fit): partners report at different times, so the year-on-year growth in
year t is computed on a matched sample, the reporters with a value in both t and t-1:
    g_t = log(sum_r X_rt) - log(sum_r X_r,t-1),  r in R_t,  R_t = reporters present in both years,
and real growth = g_t - (log P_t - log P_t-1), P = annual mean of the monthly BLS index.

Quarterly: the public API serves no monthly BEC data (B4 and B5 return nothing monthly), allows one
period and 500 rows per call, and China, the largest partner, has no monthly data after 2024-12 and
gaps before. A quarterly series is therefore not built; the coverage rule records it as absent.

Usage: python3 -I revamp_shadow_trade.py fetch | build
"""

from __future__ import annotations

import json
import sys
import time
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "revamp" / "raw" / "shadow"
CT = RAW / "comtrade"
BLS = RAW / "bls"
OUT = ROOT / "data" / "revamp" / "raw" / "shadow" / "work"
PREVIEW = ("https://comtradeapi.un.org/public/v1/preview/C/A/B4?period={y}&partnerCode=360&flowCode=X"
           "&cmdCode=41,521")
REPORTERS = "https://comtradeapi.un.org/files/v1/app/reference/Reporters.json"
BLS_API = "https://api.bls.gov/publicAPI/v1/timeseries/data/"
BLS_SERIES = "EIUIR40000"
YEARS = range(2000, 2026)


def _get(url: str, ua: str | None = None, body: bytes | None = None) -> bytes:
    hdr = {"User-Agent": ua} if ua else {}
    if body is not None:
        hdr["Content-Type"] = "application/json"
    last = None
    for attempt in range(6):
        try:
            req = urllib.request.Request(url, data=body, headers=hdr)
            with urllib.request.urlopen(req, timeout=120) as r:
                body = r.read()
            if b'"statusCode": 429' in body[:200] or b'"statusCode":429' in body[:200]:
                raise RuntimeError("429")
            return body
        except Exception as e:  # rate limit or network: back off, retry
            last = e
            time.sleep(5 * (attempt + 1))
    raise SystemExit(f"fetch failed after retries: {type(last).__name__}")


def fetch() -> None:
    CT.mkdir(parents=True, exist_ok=True)
    BLS.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now(timezone.utc).isoformat(timespec="seconds")
    ref = CT / "Reporters.json"
    if not ref.exists():
        ref.write_bytes(_get(REPORTERS))
    for y in YEARS:
        dest = CT / f"B4_A_{y}.json"
        if dest.exists():
            continue
        j = json.loads(_get(PREVIEW.format(y=y)))
        if j.get("count") is None or (j.get("count") or 0) >= 500:
            raise SystemExit(f"{y}: preview count {j.get('count')} - truncated or error, stop")
        j["_pulled_utc"] = stamp
        j["_url"] = PREVIEW.format(y=y)
        dest.write_text(json.dumps(j))
        print(y, j["count"], "rows")
        time.sleep(3)
    for a, b in ((2000, 2009), (2010, 2019), (2020, 2026)):
        dest = BLS / f"{BLS_SERIES}_{a}-{b}.json"
        if dest.exists():
            continue
        payload = json.dumps({"seriesid": [BLS_SERIES], "startyear": str(a), "endyear": str(b)}).encode()
        j = json.loads(_get(BLS_API, body=payload))
        if j.get("status") != "REQUEST_SUCCEEDED":
            raise SystemExit(f"BLS {a}-{b}: {j.get('status')} {j.get('message')}")
        j["_pulled_utc"] = stamp
        dest.write_text(json.dumps(j))
        time.sleep(2)


def bls_monthly() -> pd.Series:
    rows = []
    for p in sorted(BLS.glob(f"{BLS_SERIES}_*.json")):
        j = json.loads(p.read_text())
        for s in j["Results"]["series"]:
            for d in s["data"]:
                if d["period"].startswith("M") and d["period"] != "M13":
                    rows.append((int(d["year"]), int(d["period"][1:]), float(d["value"])))
    df = pd.DataFrame(rows, columns=["year", "month", "value"]).drop_duplicates(["year", "month"])
    return df.set_index(["year", "month"])["value"].sort_index()


def build() -> None:
    ref = json.loads((CT / "Reporters.json").read_text())
    groups = {int(r["reporterCode"]) for r in ref["results"] if r.get("isGroup")}
    names = {int(r["reporterCode"]): r.get("reporterDesc") or r.get("text") for r in ref["results"]}
    rows, pulled = [], {}
    for y in YEARS:
        j = json.loads((CT / f"B4_A_{y}.json").read_text())
        pulled[y] = j.get("_pulled_utc")
        for r in j.get("data") or []:
            if (r.get("customsCode"), r.get("motCode"), r.get("partner2Code")) != ("C00", 0, 0):
                continue
            rows.append({"year": int(r["refYear"]), "reporter": int(r["reporterCode"]), "cmd": r["cmdCode"],
                         "usd": float(r["primaryValue"])})
    df = pd.DataFrame(rows)
    df = df[~df.reporter.isin(groups)]
    wide = df.groupby(["reporter", "year"]).usd.sum().unstack("year")  # 41 + 521, per reporter-year
    OUT.mkdir(parents=True, exist_ok=True)
    present = wide.notna()
    out = []
    p = bls_monthly()
    pa = p.groupby(level="year").agg(["mean", "count"])
    for y in YEARS:
        if y == YEARS[0]:
            continue
        both = present[y] & present[y - 1]
        now, before = wide.loc[both, y].sum(), wide.loc[both, y - 1].sum()
        g = np.log(now) - np.log(before) if before > 0 and now > 0 else np.nan
        full = pa.loc[y, "count"] == 12 and pa.loc[y - 1, "count"] == 12
        dp = np.log(pa.loc[y, "mean"]) - np.log(pa.loc[y - 1, "mean"]) if full else np.nan
        out.append({"year": y, "n_reporters_matched": int(both.sum()), "usd_matched_t": now,
                    "usd_matched_t_1": before, "g_nominal_log": g, "dlog_bls_capital": dp,
                    "g_real_log": g - dp if not np.isnan(dp) else np.nan,
                    "share_of_all_reported_t": now / wide[y].sum()})
    res = pd.DataFrame(out)
    res.to_csv(OUT / "comtrade_capital_goods_annual_growth.csv", index=False)
    top = (wide[2023].sort_values(ascending=False).head(10) / wide[2023].sum()).rename("share_2023")
    meta = {"pulled_utc": pulled, "groups_excluded": sorted(groups & set(df.reporter.unique()) | set()),
            "n_reporters_any": int(len(wide)), "top10_share_2023": {names.get(k, str(k)): round(v, 4)
                                                                   for k, v in top.items()},
            "bls_series": BLS_SERIES, "bls_months": int(len(p)), "bls_last": str(p.index[-1])}
    (OUT / "comtrade_meta.json").write_text(json.dumps(meta, indent=1, default=str))
    print(res.to_string())
    print(json.dumps(meta, indent=1, default=str)[:1500])


if __name__ == "__main__":
    {"fetch": fetch, "build": build}[sys.argv[1]]()
