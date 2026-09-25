"""Stage 2 · ground truth: daily PM2.5 (and NO2 where measured) at every station.

OpenAQ v3 `/sensors/{id}/days` returns LOCAL-day aggregates of the hourly series, with
`coverage.observedCount` = the number of hours that had a value (verified 2026-09-25 against
`/hours` for an Air4Thai, an AirGradient and a Clarity sensor). One request per sensor per
calendar year (date_to is inclusive; date_from == date_to is refused with 422).

Raw responses are cached gzipped under data/raw/openaq/days/<sensor>/<year>.json.gz. A cached
year is reused unless it is the final year of the window and older than 12 hours.

Per station and day the sensor with the most hours wins (merged duplicate records and dual-channel
low-cost sensors carry several). A day enters the modelling table only with >= MIN_HOURS hours.

Outputs
  data/ground_days_all.parquet   every station-day OpenAQ returned, with hours (for coverage)
  data/ground_days.parquet       station-days with pm25_hours >= MIN_HOURS or no2_hours >= MIN_HOURS
"""

from __future__ import annotations

import argparse
import time

import numpy as np
import pandas as pd

import config
import util
from util import log

RAW = config.RAW_DIR / "openaq" / "days"
ST = config.DATA_DIR / "stations.parquet"
OUT_ALL = config.DATA_DIR / "ground_days_all.parquet"
OUT = config.DATA_DIR / "ground_days.parquet"

NO2_TO_PPB = {"ppm": 1000.0, "ppb": 1.0, "µg/m³": 1 / 1.88, "ug/m3": 1 / 1.88}   # 25 °C, 1 atm


def years_for(first, last) -> list[int]:
    a = max(pd.Timestamp(config.START, tz="UTC"), first).year
    b = min(pd.Timestamp(config.END, tz="UTC"), last).year
    return list(range(a, b + 1))


def fetch_year(sensor: int, year: int) -> dict:
    p = RAW / str(sensor) / f"{year}.json.gz"
    final = year == pd.Timestamp(config.END).year
    if p.exists() and not (final and time.time() - p.stat().st_mtime > 12 * 3600):
        return util.read_gz(p)
    d0 = max(pd.Timestamp(f"{year}-01-01"), pd.Timestamp(config.START)).date().isoformat()
    d1 = min(pd.Timestamp(f"{year}-12-31"), pd.Timestamp(config.END)).date().isoformat()
    rows, page = [], 1
    while True:
        j = util.openaq(f"/sensors/{sensor}/days", date_from=d0, date_to=d1, limit=1000, page=page)
        res = j.get("results", [])
        rows.extend(res)
        if len(res) < 1000:
            break
        page += 1
    obj = {"sensor": sensor, "year": year, "date_from": d0, "date_to": d1,
           "retrieved_utc": pd.Timestamp.now(tz="UTC").isoformat(), "results": rows}
    util.write_gz(p, obj)
    return obj


def parse(obj: dict) -> list[dict]:
    out = []
    for x in obj["results"]:
        cov = x.get("coverage") or {}
        summ = x.get("summary") or {}
        par = x.get("parameter") or {}
        out.append({
            "sensor_id": obj["sensor"],
            "date": (x.get("period") or {}).get("datetimeFrom", {}).get("local", "")[:10],
            "value": x.get("value"),
            "hours": cov.get("observedCount"),
            "expected": cov.get("expectedCount"),
            "vmin": summ.get("min"),
            "vmax": summ.get("max"),
            "units": par.get("units"),
            "param": par.get("name"),
        })
    return out


def pull(st: pd.DataFrame, only: set[str] | None) -> pd.DataFrame:
    rows: list[dict] = []
    jobs = []
    for r in st.itertuples():
        if only and r.station_id not in only:
            continue
        for rank, s in enumerate(r.pm25_sensors):
            jobs.append((r.station_id, "pm25", int(s), rank, r.first_utc, r.last_utc))
        for rank, s in enumerate(r.no2_sensors):
            jobs.append((r.station_id, "no2", int(s), rank, r.first_utc, r.last_utc))
    n_req = sum(len(years_for(f, l)) for *_, f, l in jobs)
    log(f"{len(jobs)} sensors, {n_req} sensor-years to read (cached ones are free)")
    done = 0
    for k, (sid, param, sensor, rank, first, last) in enumerate(jobs):
        if not config.guard_disk(log):
            break
        for y in years_for(first, last):
            try:
                obj = fetch_year(sensor, y)
            except Exception as e:                               # noqa: BLE001 - one bad year never kills the run
                log(f"  {sid} {param} sensor {sensor} {y}: {type(e).__name__} {str(e)[:120]}; skipped, resumable")
                continue
            for x in parse(obj):
                x.update(station_id=sid, param_kind=param, rank=rank)
                rows.append(x)
            done += 1
        if (k + 1) % 25 == 0:
            log(f"  {k + 1}/{len(jobs)} sensors ({done} sensor-years in hand)")
    return pd.DataFrame(rows)


def consolidate(raw: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    raw = raw[raw["date"].str.len() == 10].copy()
    raw["date"] = pd.to_datetime(raw["date"])
    raw = raw[(raw["date"] >= config.START) & (raw["date"] <= config.END)]
    raw["hours"] = pd.to_numeric(raw["hours"], errors="coerce").fillna(0).clip(upper=24).astype(int)
    audit = {}
    # unit harmonisation (NO2 to ppb) and physical range
    no2 = raw["param_kind"] == "no2"
    fac = raw.loc[no2, "units"].map(NO2_TO_PPB)
    audit["no2_units_seen"] = raw.loc[no2, "units"].value_counts().to_dict()
    raw.loc[no2, "value"] = raw.loc[no2, "value"] * fac
    raw.loc[no2 & fac.reindex(raw.index).isna(), "value"] = np.nan
    lo, hi = config.PM25_VALID
    bad_pm = (raw["param_kind"] == "pm25") & ((raw["value"] < lo) | (raw["value"] > hi))
    lo2, hi2 = config.NO2_VALID_PPB
    bad_no2 = no2 & ((raw["value"] < lo2) | (raw["value"] > hi2))
    audit["pm25_days_out_of_range"] = int(bad_pm.sum())
    audit["no2_days_out_of_range"] = int(bad_no2.sum())
    raw = raw[~(bad_pm | bad_no2) & raw["value"].notna()]
    # best sensor per station, parameter and day: most hours, then the first-listed sensor
    raw = raw.sort_values(["station_id", "param_kind", "date", "hours", "rank"],
                          ascending=[True, True, True, False, True])
    best = raw.drop_duplicates(["station_id", "param_kind", "date"])
    audit["sensor_days_superseded"] = int(len(raw) - len(best))
    wide = []
    for kind in ("pm25", "no2"):
        b = best[best["param_kind"] == kind][["station_id", "date", "value", "hours", "sensor_id", "vmin", "vmax"]]
        name = "pm25" if kind == "pm25" else "no2_ppb"
        b = b.rename(columns={"value": name, "hours": f"{kind}_hours", "sensor_id": f"{kind}_sensor",
                              "vmin": f"{kind}_hmin", "vmax": f"{kind}_hmax"})
        wide.append(b.set_index(["station_id", "date"]))
    allw = wide[0].join(wide[1], how="outer").reset_index()
    for c in ("pm25_hours", "no2_hours"):
        allw[c] = allw[c].fillna(0).astype(int)
    return allw, audit


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--stations", default="", help="comma-separated station_ids (default: all)")
    a = ap.parse_args()
    st = pd.read_parquet(ST)
    only = set(a.stations.split(",")) if a.stations else None
    raw = pull(st, only)
    util.require(len(raw) > 0, "no ground data returned")
    allw, audit = consolidate(raw)
    allw.to_parquet(OUT_ALL, index=False)
    m = config.MIN_HOURS
    keep = (allw["pm25_hours"] >= m) | (allw["no2_hours"] >= m)
    good = allw[keep].copy()
    good.loc[good["pm25_hours"] < m, ["pm25", "pm25_sensor", "pm25_hmin", "pm25_hmax"]] = np.nan
    good.loc[good["no2_hours"] < m, ["no2_ppb", "no2_sensor", "no2_hmin", "no2_hmax"]] = np.nan
    good.to_parquet(OUT, index=False)
    audit.update(station_days_returned=int(len(allw)),
                 pm25_days_ge_min_hours=int((allw["pm25_hours"] >= m).sum()),
                 no2_days_ge_min_hours=int((allw["no2_hours"] >= m).sum()))
    util.write_json(config.DATA_DIR / "ground_audit.json", audit)
    log(f"audit: {audit}")
    log(f"wrote {OUT.name}: {len(good):,} station-days ({good['station_id'].nunique()} stations)")


if __name__ == "__main__":
    main()
