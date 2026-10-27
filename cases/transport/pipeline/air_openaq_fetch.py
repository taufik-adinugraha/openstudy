"""US Embassy Jakarta PM2.5 (Central and South) from the OpenAQ v3 archive.

OpenAQ holds the two monitors as:
  location 8637 "Jakarta Central" (AirNow), PM2.5 sensor 25072, 2016-11-09 .. 2025-04-09
  location 8320 "Jakarta South"   (AirNow), PM2.5 sensor 5077558, 2022-10-03 .. 2025-11-04
(Older ids 2537/2538 cover Jan-Nov 2016 only. No South record exists in OpenAQ
between Nov 2016 and Oct 2022.)

Raw monthly JSON goes to data/raw/air/openaq/<sensor>/<YYYY-MM>.json (resumable).
`--daily` then writes data/work/air/pm25_daily.csv: one row per monitor and local
(WIB, UTC+7) day with the mean of its valid hourly values, kept when at least 18
of the 24 hours are present.
"""

from __future__ import annotations

import argparse
import json
import os
import time

import pandas as pd
import requests

import air_common as C

C.load_env()
BASE = "https://api.openaq.org/v3"
SENSORS = {
    "central": {"location": 8637, "sensor": 25072, "first": "2018-12", "last": "2025-04"},
    "south": {"location": 8320, "sensor": 5077558, "first": "2022-10", "last": "2025-11"},
}
OUT = C.RAW / "openaq"


def get(path: str, params: dict) -> dict:
    h = {"X-API-Key": os.environ["OPENAQ_API_KEY"], "Accept": "application/json"}
    for k in range(6):
        r = requests.get(BASE + path, params=params, headers=h, timeout=120)
        if r.status_code == 429:
            time.sleep(int(r.headers.get("retry-after", 0) or 0) or min(60, 5 * 2 ** k))
            continue
        if r.status_code >= 500:
            time.sleep(min(60, 5 * 2 ** k))
            continue
        r.raise_for_status()
        return r.json()
    raise RuntimeError(f"gave up on {path}")


def fetch() -> None:
    for name, s in SENSORS.items():
        d = OUT / str(s["sensor"])
        d.mkdir(parents=True, exist_ok=True)
        for m in pd.period_range(s["first"], s["last"], freq="M"):
            f = d / f"{m}.json"
            if f.exists():
                continue
            a = m.start_time.tz_localize("UTC") - pd.Timedelta(hours=7)   # cover the local month
            b = (m + 1).start_time.tz_localize("UTC")
            rows, page = [], 1
            while True:
                js = get(f"/sensors/{s['sensor']}/hours", {
                    "datetime_from": a.strftime("%Y-%m-%dT%H:%M:%SZ"),
                    "datetime_to": b.strftime("%Y-%m-%dT%H:%M:%SZ"),
                    "limit": 1000, "page": page})
                res = js.get("results", [])
                rows += [{"utc": x["period"]["datetimeFrom"]["utc"], "value": x["value"]} for x in res]
                if len(res) < 1000:
                    break
                page += 1
            f.write_text(json.dumps({"location": s["location"], "sensor": s["sensor"], "month": str(m),
                                     "rows": rows}))
            print(name, m, len(rows), flush=True)
            time.sleep(1.1)


def daily() -> None:
    frames = []
    for name, s in SENSORS.items():
        for f in sorted((OUT / str(s["sensor"])).glob("*.json")):
            rows = json.loads(f.read_text())["rows"]
            if rows:
                df = pd.DataFrame(rows)
                df["monitor"] = name
                frames.append(df)
    h = pd.concat(frames, ignore_index=True)
    h["utc"] = pd.to_datetime(h["utc"], utc=True)
    h = h.drop_duplicates(["monitor", "utc"])
    n_all = len(h)
    h = h[h["value"].notna()]
    n_null = n_all - len(h)
    bad = (h["value"] < 0) | (h["value"] > 1000)
    h = h[~bad]
    h["date"] = (h["utc"] + pd.Timedelta(hours=7)).dt.date
    g = h.groupby(["monitor", "date"])["value"].agg(["mean", "count"]).reset_index()
    g = g.rename(columns={"mean": "pm25", "count": "hours"})
    keep = g[g["hours"] >= 18].copy()
    C.WORK.mkdir(parents=True, exist_ok=True)
    keep.to_csv(C.WORK / "pm25_daily.csv", index=False)
    info = {"hours_total": int(n_all), "hours_null": int(n_null), "hours_out_of_range": int(bad.sum()),
            "days_kept": keep.groupby("monitor").size().to_dict(),
            "days_dropped_lt18h": (g[g["hours"] < 18].groupby("monitor").size().to_dict()),
            "first_last": {m: [str(x["date"].min()), str(x["date"].max())] for m, x in keep.groupby("monitor")}}
    (C.WORK / "pm25_daily_info.json").write_text(json.dumps(info, indent=1, default=str))
    print(json.dumps(info, indent=1, default=str))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--daily", action="store_true")
    a = ap.parse_args()
    if a.daily:
        daily()
    else:
        fetch()
