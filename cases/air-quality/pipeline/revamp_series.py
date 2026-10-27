"""The embassy PM2.5 record, cleaned and counted by the spec's rules (spec/revamp-2026-10.md, "Data, fixed now").

Reads data/revamp/embassy_hourly.csv (every PM2.5 row as OpenAQ's open archive publishes it, written by
revamp_embassy.py) and writes, in data/revamp/series/:
    embassy_hourly_clean.csv  site, wib (local hour), value: the hours every check uses
    embassy_daily.csv         site, date (WIB), mean, valid_hours, counts
    embassy_monthly.csv       site, year, month, mean, valid_hours, hours_in_month, counts
    embassy_yearly.csv        site, year, mean, valid_days, days_in_year, counts, days_above_15, days_above_55
The rules, as the spec fixes them:
  - the record: Jakarta Central is location 2538 (StateAir, 2016) then 8637 (AirNow, from 9 November 2016);
    Jakarta South is 2537 (StateAir, January-November 2016) then 8320 (AirNow, from 10 November 2016; the spec's
    Amendment 1 of 27 October 2026, which replaced "from 3 October 2022");
  - hourly values below 0 or above 1,000 ug/m3 are dropped; a duplicate hour keeps its first value (the first
    in the published file's order, after the dropped values are gone); hours are local time (WIB, UTC+7);
  - a day counts with at least 18 valid hours, and its value is the mean of those hours;
  - a month counts with at least 75% of its hours valid, and its value is the mean of those hours;
  - a year counts with at least 75% of its days valid, and its value is the mean of its valid days.
Rows that do not count keep their counts of valid hours or days and an empty mean, so a chart can show the gaps.
"Above" a threshold means a daily mean strictly greater than it.

The archive holds things the spec did not foresee (OPEN_QUESTIONS below). While any is open, the series are built
in memory only (revamp_checks.py uses them for counts that no answer can raise, and for the sanity check) and the
files above are not written; an answer, once the spec's Amendments record it, goes into ERROR_VALUES, DROP_SPANS or
RECORD, and its question leaves OPEN_QUESTIONS.

    python pipeline/revamp_series.py        (pandas; run by revamp_checks.py)
"""

from __future__ import annotations

import calendar
import json
from pathlib import Path

import numpy as np
import pandas as pd

CASE = Path(__file__).resolve().parents[1]
REV = CASE / "data" / "revamp"
HOURLY = REV / "embassy_hourly.csv"
SERIES = REV / "series"

# (site, location, first WIB date the spec takes from it); None means the location's whole record
RECORD = [("central", 2538, None), ("central", 8637, "2016-11-09"),
          ("south", 2537, None), ("south", 8320, "2016-11-10")]          # 8320: Amendment 1
LOW, HIGH = 0.0, 1000.0
DAY_MIN_HOURS = 18
SHARE = 0.75

# Questions the spec does not answer, found on 27 October 2026 while building the record and before any check was
# computed. Until the owner answers one with a dated amendment, every result that depends on it is written as
# pending (revamp_checks.BLOCKED_BY). An answer goes into the settings below, and its question leaves this list.
OPEN_QUESTIONS: dict[str, str] = {}
# Answered: Q3 (South's location 8320 from November 2016), by Amendment 1 of 27 October 2026 (RECORD above).
# Answered by Amendment 2 of 27 October 2026: Q1, the value 985 ug/m3 (the beta-attenuation monitor's error value,
# in 497 of Central's hours) is dropped; Q2, the hours that hold the NowCast instead of the hourly concentration
# are dropped, at both monitors.
ERROR_VALUES: tuple[float, ...] = (985.0,)      # Q1: values dropped as error codes
DROP_SPANS: list[tuple[str, str, str]] = [      # Q2: (site, first WIB hour, last WIB hour) dropped
    (s, a, b) for s in ("central", "south")
    for a, b in (("2016-10-14 00:00", "2017-03-15 22:00"), ("2017-06-22 15:00", "2017-06-22 23:00"))]


def load_hourly(path: Path = HOURLY) -> tuple[pd.DataFrame, dict]:
    """The hours every check uses, and a count of what each rule removed."""
    raw = pd.read_csv(path, dtype={"site": str, "location_id": int, "sensor_id": str, "datetime": str,
                                   "value": str, "units": str}, keep_default_na=False)
    info = {"rows_published": int(len(raw)), "units": sorted(set(raw["units"]))}
    raw["order"] = np.arange(len(raw))
    raw["wib"] = pd.to_datetime(raw["datetime"], utc=True).dt.tz_localize(None) + pd.Timedelta(hours=7)
    keep = np.zeros(len(raw), bool)
    per_loc = {}
    for site, loc, first in RECORD:
        m = (raw["site"] == site).values & (raw["location_id"] == loc).values
        n_all = int(m.sum())
        if first is not None:
            m &= (raw["wib"] >= pd.Timestamp(first)).values
        per_loc[str(loc)] = {"site": site, "rows": n_all, "rows_in_record": int(m.sum()),
                             "from_wib_date": first}
        keep |= m
    info["locations"] = per_loc
    d = raw[keep].copy()
    d["value"] = pd.to_numeric(d["value"], errors="coerce")
    bad = d["value"].isna() | (d["value"] < LOW) | (d["value"] > HIGH)
    info["dropped_below_0"] = int((d["value"] < LOW).sum())
    info["dropped_above_1000"] = int((d["value"] > HIGH).sum())
    info["dropped_empty"] = int(d["value"].isna().sum())
    info["hours_at_985"] = {s: int(((d["site"] == s) & (d["value"] == 985)).sum()) for s in ("central", "south")}
    if ERROR_VALUES:
        err = d["value"].isin(ERROR_VALUES)
        info["dropped_error_values"] = int(err.sum())
        bad |= err
    for site, a, b in DROP_SPANS:
        span = (d["site"] == site) & (d["wib"] >= pd.Timestamp(a)) & (d["wib"] <= pd.Timestamp(b))
        info.setdefault("dropped_in_spans", {})[f"{site} {a} to {b}"] = int((span & ~bad).sum())
        bad |= span
    # the same hour published twice, before and after the dropped values are removed
    info["duplicate_hours_among_all_rows"] = int(d.duplicated(["site", "wib"]).sum())
    d = d[~bad].sort_values("order")
    dup = d.duplicated(["site", "wib"], keep="first")
    info["duplicate_hours_dropped"] = int(dup.sum())
    if dup.any():
        first = d[~dup].set_index(["site", "wib"])["value"]
        later = d[dup].set_index(["site", "wib"])["value"]
        info["duplicate_hours_with_a_different_value"] = int((later != first.reindex(later.index)).sum())
    d = d[~dup]
    d = d[["site", "location_id", "sensor_id", "wib", "value"]].sort_values(["site", "wib"]).reset_index(drop=True)
    info["valid_hours"] = {s: int((d["site"] == s).sum()) for s in ("central", "south")}
    info["first_last_wib"] = {s: [str(d.loc[d["site"] == s, "wib"].min()), str(d.loc[d["site"] == s, "wib"].max())]
                              for s in ("central", "south")}
    return d, info


def daily(h: pd.DataFrame) -> pd.DataFrame:
    g = h.assign(date=h["wib"].dt.normalize()).groupby(["site", "date"])["value"]
    out = pd.DataFrame({"mean": g.mean(), "valid_hours": g.size()}).reset_index()
    out["counts"] = out["valid_hours"] >= DAY_MIN_HOURS
    out.loc[~out["counts"], "mean"] = np.nan
    return out


def monthly(h: pd.DataFrame) -> pd.DataFrame:
    g = h.assign(year=h["wib"].dt.year, month=h["wib"].dt.month).groupby(["site", "year", "month"])["value"]
    out = pd.DataFrame({"mean": g.mean(), "valid_hours": g.size()}).reset_index()
    out["hours_in_month"] = [24 * calendar.monthrange(y, m)[1] for y, m in zip(out["year"], out["month"])]
    out["counts"] = out["valid_hours"] >= SHARE * out["hours_in_month"]
    out.loc[~out["counts"], "mean"] = np.nan
    return out


def full_months(m: pd.DataFrame, site: str, first: str, last: str) -> pd.DataFrame:
    """Every calendar month from `first` to `last` (YYYY-MM), with the site's monthly row or an empty one."""
    idx = pd.period_range(first, last, freq="M")
    base = pd.DataFrame({"year": idx.year, "month": idx.month})
    sub = m[m["site"] == site].drop(columns="site")
    out = base.merge(sub, on=["year", "month"], how="left")
    out["valid_hours"] = out["valid_hours"].fillna(0).astype(int)
    out["hours_in_month"] = [24 * calendar.monthrange(y, mo)[1] for y, mo in zip(out["year"], out["month"])]
    out["counts"] = out["counts"].fillna(False).astype(bool)
    return out


def yearly(d: pd.DataFrame) -> pd.DataFrame:
    v = d[d["counts"]].copy()
    v["year"] = v["date"].dt.year
    rows = []
    for (site, year), g in v.groupby(["site", "year"]):
        n_days = 366 if calendar.isleap(year) else 365
        counts = len(g) >= SHARE * n_days
        rows.append({"site": site, "year": int(year), "mean": float(g["mean"].mean()) if counts else np.nan,
                     "valid_days": int(len(g)), "days_in_year": n_days, "counts": bool(counts),
                     "days_above_15": int((g["mean"] > 15).sum()), "days_above_55": int((g["mean"] > 55).sum())})
    return pd.DataFrame(rows)


def build(path: Path = HOURLY, out: Path = SERIES, write: bool = True) -> dict:
    """The clean series (written to `out` when `write`); returns the cleaning counts and the frames."""
    h, info = load_hourly(path)
    d, m = daily(h), monthly(h)
    y = yearly(d)
    info["days_that_count"] = {s: int(((d["site"] == s) & d["counts"]).sum()) for s in ("central", "south")}
    info["months_that_count"] = {s: int(((m["site"] == s) & m["counts"]).sum()) for s in ("central", "south")}
    S = {"info": info, "hourly": h, "daily": d, "monthly": m, "yearly": y}
    if write:
        write_series(S, out)
    return S


def write_series(S: dict, out: Path = SERIES) -> None:
    h, d, m, y = S["hourly"], S["daily"], S["monthly"], S["yearly"]
    out.mkdir(parents=True, exist_ok=True)
    h.assign(wib=h["wib"].dt.strftime("%Y-%m-%d %H:%M")).to_csv(out / "embassy_hourly_clean.csv", index=False)
    d.assign(date=d["date"].dt.strftime("%Y-%m-%d"), mean=d["mean"].round(3)).to_csv(
        out / "embassy_daily.csv", index=False)
    m.assign(mean=m["mean"].round(3)).to_csv(out / "embassy_monthly.csv", index=False)
    y.assign(mean=y["mean"].round(3)).to_csv(out / "embassy_yearly.csv", index=False)
    (out / "embassy_cleaning.json").write_text(json.dumps(S["info"], indent=1, default=str))


if __name__ == "__main__":
    if OPEN_QUESTIONS:
        raise SystemExit("open questions for the owner: " + "; ".join(OPEN_QUESTIONS) + " (see OPEN_QUESTIONS)")
    r = build()
    print(json.dumps(r["info"], indent=1, default=str))
