"""Stage 5 · what the station-day table holds, and what it lacks. Counts only: no model, no accuracy,
no comparison of any predictor with the ground values.

Output: data/coverage.json
  stations        per country / city / network / grade: listed, and with at least one valid PM2.5 day
  days_per_year   valid PM2.5 station-days by year x country, and by year x network
  completeness    per station: valid days over its active span (first to last valid day); summarised
                  per city and per network; share of returned days that reach MIN_HOURS
  network_gaps    runs of >= 3 days when a network had no valid station at all (OpenAQ ingestion gaps)
  predictors      share of valid PM2.5 station-days missing each predictor, overall and by year;
                  GEOS-CF version by year; days with no GEOS-CF at all
  gcf_overlap     the v1/v2 overlap (dates, cell-days and PM2.5 station-days with both versions)
  holdout_units   per city: stations, station-days, days with the GEOS-CF baseline, years and calendar
                  months covered, and whether it clears the descriptive volume rule in config
  lowcost_pairs   per low-cost sensor: partner, distance, days on which both have a valid PM2.5
  no2             valid NO2 station-days by country and network
"""

from __future__ import annotations

import json

import numpy as np
import pandas as pd

import config
import util
from util import log

D = config.DATA_DIR
OUT = D / "coverage.json"


def runs(days: pd.DatetimeIndex, min_len: int = 3) -> list[dict]:
    if len(days) == 0:
        return []
    days = days.sort_values()
    out, start, prev = [], days[0], days[0]
    for d in days[1:]:
        if (d - prev).days != 1:
            if (prev - start).days + 1 >= min_len:
                out.append({"from": start.date().isoformat(), "to": prev.date().isoformat(), "days": (prev - start).days + 1})
            start = d
        prev = d
    if (prev - start).days + 1 >= min_len:
        out.append({"from": start.date().isoformat(), "to": prev.date().isoformat(), "days": (prev - start).days + 1})
    return out


def main() -> None:
    st = pd.read_parquet(D / "stations.parquet")
    sd = pd.read_parquet(D / "station_days.parquet")
    allg = pd.read_parquet(D / "ground_days_all.parquet")
    gmeta = json.loads((D / "geoscf_meta.json").read_text())
    pm = sd[sd["pm25"].notna()].copy()
    window = pd.date_range(config.START, config.END, freq="D")
    cov: dict = {"generated_utc": pd.Timestamp.now(tz="UTC").isoformat(), "window": [config.START, config.END],
                 "rules": {"min_hours": config.MIN_HOURS, "colocate_m": config.COLOCATE_M,
                           "holdout_min_days": config.HOLDOUT_MIN_DAYS,
                           "holdout_min_calendar_months": config.HOLDOUT_MIN_MONTHS},
                 "totals": {"stations_listed": int(len(st)),
                            "stations_with_pm25": int(pm["station_id"].nunique()),
                            "pm25_station_days": int(len(pm)),
                            "pm25_station_days_reference": int((pm["grade"] == "reference").sum()),
                            "pm25_station_days_lowcost": int((pm["grade"] == "low-cost").sum()),
                            "no2_station_days": int(sd["no2_ppb"].notna().sum())}}

    # stations
    have = pm.groupby("station_id").size()
    s2 = st.assign(with_pm25=st["station_id"].isin(have.index))
    cov["stations"] = [
        {"country": c, "city": ci, "network": n, "grade": g, "listed": int(len(x)), "with_pm25": int(x["with_pm25"].sum())}
        for (c, ci, n, g), x in s2.groupby(["country", "city", "network", "grade"])]

    # days per year
    pm["year"] = pm["date"].dt.year
    def table(col: str) -> dict:
        t = pd.crosstab(pm[col], pm["year"])
        return {str(k): {str(y): int(v) for y, v in row.items() if v} for k, row in t.iterrows()}

    cov["days_per_year"] = {"by_country": table("country"), "by_network": table("network"),
                            "by_grade": table("grade")}

    # completeness
    per = pm.groupby("station_id")["date"].agg(["min", "max", "size"])
    per["span"] = (per["max"] - per["min"]).dt.days + 1
    per["completeness"] = per["size"] / per["span"]
    per = per.join(st.set_index("station_id")[["city", "network", "grade", "country"]])
    ret = allg.groupby("station_id").agg(returned=("pm25_hours", lambda h: int((h > 0).sum())),
                                         ge_min=("pm25_hours", lambda h: int((h >= config.MIN_HOURS).sum())))
    per = per.join(ret)
    cov["completeness"] = {
        "per_station": [{"station_id": i, "city": r.city, "network": r.network, "grade": r.grade,
                         "first": r["min"].date().isoformat(), "last": r["max"].date().isoformat(),
                         "valid_days": int(r["size"]), "span_days": int(r["span"]),
                         "completeness": round(float(r["completeness"]), 3),
                         "returned_days": int(r["returned"]) if pd.notna(r["returned"]) else None,
                         "share_returned_ge_min_hours": round(float(r["ge_min"] / r["returned"]), 3) if r["returned"] else None}
                        for i, r in per.iterrows()],
        "by_city": {c: {"stations": int(len(x)), "median_completeness": round(float(x["completeness"].median()), 3),
                        "valid_days": int(x["size"].sum())} for c, x in per.groupby("city")},
        "by_network": {n: {"stations": int(len(x)), "median_completeness": round(float(x["completeness"].median()), 3),
                           "valid_days": int(x["size"].sum())} for n, x in per.groupby("network")},
    }

    # network-wide gaps
    cov["network_gaps"] = {}
    for n, x in pm.groupby("network"):
        first, last = x["date"].min(), x["date"].max()
        span = window[(window >= first) & (window <= last)]
        missing = span.difference(pd.DatetimeIndex(x["date"].unique()))
        cov["network_gaps"][n] = {"first": first.date().isoformat(), "last": last.date().isoformat(), "runs": runs(missing)}

    # predictors
    groups = {
        "gcf_pm25": ["gcf_pm25"], "gcf_met(zpbl,rh,temp,u,v)": ["gcf_zpbl", "gcf_rh", "gcf_temp", "gcf_u", "gcf_v"],
        "gcf_aod_total": ["gcf_aod_total"], "gcf_no2": ["gcf_no2"],
        "power(precip,wind,t2m,rh2m)": ["pw_precip_mm", "pw_ws10m", "pw_t2m", "pw_rh2m"],
        "fires (NaN on outage days)": ["fire_n_25km", "fire_n_100km", "fire_n_300km"],
        "static": [c for c in sd.columns if c.startswith(("lc_", "pop_", "built_frac_", "elev_")) or c == "coast_km"],
    }
    pred = {}
    for name, cols in groups.items():
        cols = [c for c in cols if c in pm.columns]
        if not cols:
            pred[name] = {"missing_share": 1.0, "note": "column absent"}
            continue
        miss = pm[cols].isna().any(axis=1)
        pred[name] = {"missing_share": round(float(miss.mean()), 4),
                      "by_year": {str(y): round(float(v), 4) for y, v in miss.groupby(pm["year"]).mean().items()}}
    pred["gcf_version_by_year"] = {str(y): {k: int(v) for k, v in g.value_counts().items()}
                                   for y, g in pm.groupby("year")["gcf_version"]}
    # GEOS-CF's own gaps: dates with no cell-day from either version (a date with no ground row at
    # all is a ground gap, reported under network_gaps, not a model gap)
    gd = pd.read_parquet(D / "geoscf_days.parquet", columns=["date", "version", "gcf_pm25"])
    have_gcf = pd.DatetimeIndex(gd.loc[gd["gcf_pm25"].notna(), "date"].unique())
    pred["gcf_absent_runs"] = runs(window.difference(have_gcf), min_len=1)
    pred["gcf_version_spans"] = {v: {"first": g["date"].min().date().isoformat(), "last": g["date"].max().date().isoformat()}
                                 for v, g in gd.dropna(subset=["gcf_pm25"]).groupby("version")}
    pred["ground_dates_without_any_station"] = runs(
        window.difference(pd.DatetimeIndex(pm["date"].unique())), min_len=3)
    if "fire_domain_n" in sd:
        fz = pd.DatetimeIndex(sd.loc[sd["fire_domain_n"] == 0, "date"].unique())
        pred["fire_domain_zero_day_runs"] = runs(fz, min_len=1)
    # values of a predictor that look physically wrong on their own (no ground value involved)
    odd = {}
    for c, lim in (("gcf_tprec", 300.0), ("pw_precip_mm", 300.0), ("gcf_pm25", 1000.0), ("gcf_zpbl", 5000.0)):
        if c in pm:
            x = pm[c]
            odd[c] = {"limit": lim, "station_days_above": int((x > lim).sum()), "max": round(float(x.max()), 1),
                      "p99": round(float(x.quantile(0.99)), 1)}
    pred["oddities"] = odd
    cov["predictors"] = pred

    # GEOS-CF overlap
    both = pm[pm["gcf_pm25_v1"].notna() & pm["gcf_pm25_v2"].notna()]
    cov["gcf_overlap"] = {**gmeta.get("overlap", {}),
                          "pm25_station_days_with_both": int(len(both)),
                          "stations_with_both": int(both["station_id"].nunique()),
                          "v1": {k: gmeta.get("v1", {}).get(k) for k in ("first_hour", "last_hour", "n_steps", "n_hours", "n_duplicate_hours")},
                          "v2": {k: gmeta.get("v2", {}).get(k) for k in ("first_hour", "last_hour", "n_steps", "n_hours", "n_duplicate_hours")}}

    # hold-out units (reference monitors only; the baseline must exist that day)
    ref = pm[pm["grade"] == "reference"]
    units = []
    for (c, city), x in ref.groupby(["country", "city"]):
        xb = x[x["gcf_pm25"].notna()]
        cal = int(xb["date"].dt.month.nunique())
        units.append({"country": c, "city": city, "in_train_country": bool(c == config.TRAIN_COUNTRY),
                      "reference_stations": int(x["station_id"].nunique()),
                      "networks": sorted(x["network"].unique().tolist()),
                      "pm25_days": int(len(x)), "pm25_days_with_gcf": int(len(xb)),
                      "distinct_dates_with_gcf": int(xb["date"].nunique()),
                      "first": x["date"].min().date().isoformat(), "last": x["date"].max().date().isoformat(),
                      "years": sorted(int(y) for y in x["date"].dt.year.unique()),
                      "calendar_months_with_gcf": cal,
                      "clears_volume_rule": bool(len(xb) >= config.HOLDOUT_MIN_DAYS and cal >= config.HOLDOUT_MIN_MONTHS)})
    units.sort(key=lambda u: (u["in_train_country"], -u["pm25_days_with_gcf"]))
    cov["holdout_units"] = units

    # low-cost pairs
    lc = st[st["grade"] == "low-cost"]
    pairs = []
    for r in lc.itertuples():
        a = pm[pm["station_id"] == r.station_id]
        both_days = int(a["partner_pm25"].notna().sum())
        pairs.append({"lowcost": r.station_id, "name": r.name, "provider": r.provider, "city": r.city,
                      "partner": r.partner_station, "distance_m": round(float(r.partner_m), 0),
                      "lowcost_days": int(len(a)), "days_both_valid": both_days})
    cov["lowcost_pairs"] = sorted(pairs, key=lambda p: -p["days_both_valid"])

    no2 = sd[sd["no2_ppb"].notna()]
    cov["no2"] = {"by_country": {k: int(v) for k, v in no2["country"].value_counts().items()},
                  "by_network": {k: int(v) for k, v in no2["network"].value_counts().items()},
                  "stations": int(no2["station_id"].nunique())}
    audit = D / "ground_audit.json"
    if audit.exists():
        cov["ground_audit"] = json.loads(audit.read_text())
    fm = D / "fire_meta.json"
    if fm.exists():
        f = json.loads(fm.read_text()).get("reduce", {})
        cov["fire_filters"] = {k: v for k, v in f.items() if k != "domain_zero_days_list"}
    util.write_json(OUT, cov)

    log(f"totals: {cov['totals']}")
    log("hold-out units (reference PM2.5 station-days with the GEOS-CF baseline):")
    for u in units:
        log(f"  {u['country']} {u['city']:<22} stations {u['reference_stations']:>3}  days {u['pm25_days']:>7,}  "
            f"with gcf {u['pm25_days_with_gcf']:>7,}  {u['first']}..{u['last']}  cal.months {u['calendar_months_with_gcf']:>2}  "
            f"{'CLEARS' if u['clears_volume_rule'] else '-'}")


if __name__ == "__main__":
    main()
