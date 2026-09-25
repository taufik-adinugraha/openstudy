"""Display only · the hourly live feeds (poll_live.py, cron at :07) as daily means (definitions D26).

Never scored, never in the freeze: cron adds a file to every feed each hour. Only feeds that report
PM2.5 as a concentration are read:
  singapore_pm25   data.gov.sg: one-hour PM2.5 by region (µg/m³), timestamps in +08:00
  hanoi_<id>       moitruongthudo.vn daily statistics: five-minute PM2.5 (µg/m³), local time (UTC+7);
                   each response carries about a month of history, so the first poll reaches back
The others are archived but not read here: Malaysia's feed is an index (API), Indonesia's ISPU feed does
not document whether its PM2.5 field is an index or a concentration, and Jakarta's page is HTML.

A local day counts when at least MIN_HOURS distinct hours hold a value (the ground rule of phase A).
Output: data/live_days.json.
"""

from __future__ import annotations

import gzip
import json
from pathlib import Path

import numpy as np
import pandas as pd

import config
import util

LIVE = config.DATA_DIR / "live"
OUT = config.DATA_DIR / "live_days.json"


def files(feed: str) -> list[Path]:
    d = LIVE / feed
    return sorted(d.glob("*.json.gz")) if d.exists() else []


def read(p: Path):
    try:
        return json.loads(gzip.decompress(p.read_bytes()))
    except Exception:                                            # noqa: BLE001 - a truncated poll is skipped
        return None


def daily(rows: list[tuple[str, pd.Timestamp, float]]) -> list[dict]:
    """rows: (series, local timestamp, value) -> per series and local day: mean, hours."""
    if not rows:
        return []
    df = pd.DataFrame(rows, columns=["series", "t", "v"]).drop_duplicates(["series", "t"])
    df = df[np.isfinite(df["v"]) & (df["v"] >= config.PM25_VALID[0]) & (df["v"] <= config.PM25_VALID[1])]
    df["day"] = df["t"].dt.floor("D")
    df["hour"] = df["t"].dt.floor("h")
    g = df.groupby(["series", "day"]).agg(mean=("v", "mean"), hours=("hour", "nunique"))
    g = g[g["hours"] >= config.MIN_HOURS].reset_index()
    out = []
    for day, x in g.groupby("day"):
        out.append({"date": day.date().isoformat(), "mean": float(x["mean"].mean()), "series": int(len(x)),
                    "by_series": {s: round(float(m), 1) for s, m in zip(x["series"], x["mean"])}})
    return out


def singapore() -> dict:
    rows = []
    for p in files("singapore_pm25"):
        j = read(p)
        for it in ((j or {}).get("data") or {}).get("items") or []:
            t = pd.Timestamp(it["timestamp"]).tz_convert("Asia/Singapore").tz_localize(None)
            for region, v in ((it.get("readings") or {}).get("pm25_one_hourly") or {}).items():
                rows.append((region, t, float(v)))
    return {"feed": "singapore_pm25", "city": "Singapore", "source": "data.gov.sg (National Environment Agency)",
            "what": "one-hour PM2.5 by region, averaged over the regions", "files": len(files("singapore_pm25")),
            "days": daily(rows)}


def hanoi() -> dict:
    rows, feeds = [], [f for f in ("hanoi_48", "hanoi_49", "hanoi_14", "hanoi_15")]
    for feed in feeds:
        last = files(feed)[-1:] + files(feed)[:1]                # the newest and the oldest cover the whole span
        seen = set()
        for p in last:
            j = read(p) or {}
            for x in j.get("PM2.5") or []:
                key = x.get("time")
                if key in seen:
                    continue
                seen.add(key)
                try:
                    rows.append((feed.split("_")[1], pd.Timestamp(key), float(x["value"])))
                except (TypeError, ValueError):
                    continue
    return {"feed": "hanoi", "city": "Hanoi", "source": "Hanoi Department of Natural Resources and Environment "
            "(moitruongthudo.vn)", "what": "five-minute PM2.5 at four network stations, each station's daily mean, "
            "averaged over the stations", "files": sum(len(files(f)) for f in feeds), "days": daily(rows)}


def main() -> None:
    log_lines = (LIVE / "poll.log").read_text().splitlines() if (LIVE / "poll.log").exists() else []
    hours = [json.loads(x)["hour"] for x in log_lines if x.strip()]
    rec = {"polled_from": hours[0] if hours else None, "polled_to": hours[-1] if hours else None,
           "polls": len(hours), "feeds": [singapore(), hanoi()],
           "archived_not_read": [
               {"feed": "malaysia_apims", "why": "an air-pollutant index, not a concentration"},
               {"feed": "ispu_stations", "why": "the PM2.5 field is not documented as an index or a concentration"},
               {"feed": "jakarta_udara", "why": "an HTML page, not a data feed"}]}
    util.write_json(OUT, rec)
    for f in rec["feeds"]:
        print(f"  {f['feed']}: {len(f['days'])} days with >= {config.MIN_HOURS} hours "
              f"({f['days'][0]['date'] if f['days'] else '-'} .. {f['days'][-1]['date'] if f['days'] else '-'})")


if __name__ == "__main__":
    main()
