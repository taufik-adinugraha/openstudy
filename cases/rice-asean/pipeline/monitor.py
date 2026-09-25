"""The season monitor: where each region's rains stand now, what the radar sees, and ENSO now.

Descriptive, not a check; it scores nothing and decides nothing. It reads the frozen onset table
for the northern regions' 2026 season (their rains start from March; the table was built on final
CHIRPS to the end of August 2026 and preliminary days after it), the live job's state for Java's
2026/27 season (data/live/java_now.json), the stored radar with the registered detector, and the
ENSO files. Writes data/monitor.json, which export_web.py lays out for the dashboard.
"""

from __future__ import annotations

import datetime as dt
import json
import time

import numpy as np
import pandas as pd

import detector
from checks import COUNTRY, COMMON, area_onset, season_start, unit_days, units_of
from config import DATA, PILOTS, RADAR_DETECTOR, REGIONS, S1A_END

NORMAL = (1991, 2020)           # the reference period for "normal" on the dashboard (descriptive)
NOW_SEASON = {"java": 2026, "mekong": 2026, "thai_central": 2026, "central_luzon": 2026, "tonle_sap": 2026}


def unit_points() -> pd.DataFrame:
    """A representative point per unit (for a light dot map), from data/units.parquet."""
    import geopandas as gpd

    u = gpd.read_parquet(DATA / "units.parquet")
    pt = u.geometry.representative_point()
    names = pd.read_parquet(DATA / "unit_summary.parquet")[["unit_id", "name", "province"]]
    return pd.DataFrame({"unit_id": u["unit_id"], "lon": pt.x.round(3), "lat": pt.y.round(3)}).merge(
        names, on="unit_id", how="left")


def rain_days() -> dict:
    """The last day of final and of preliminary rain behind the northern onsets."""
    lg = json.loads((DATA / "chirps_prelim" / "log.json").read_text())
    d = lg.get("days", {})
    after = d.get("after_final")
    days = d.get("preliminary", [])
    return {"daily_final_through": str(dt.date.fromisoformat(after) - dt.timedelta(days=1)) if after else None,
            "daily_prelim_through": days[-1] if days else None, "daily_prelim_from": days[0] if days else None,
            "fetched": lg.get("fetched"), "split": lg.get("daily_split")}


def region_now(region: str, pts: pd.DataFrame) -> dict:
    s = NOW_SEASON[region]
    out = {"name": REGIONS[region]["name"], "country": REGIONS[region]["country"], "season": s,
           "box": list(REGIONS[region]["box"]), "rules": {}}
    for label, rv in (("country", COUNTRY[region]), ("common", COMMON)):
        if label == "common" and rv == COUNTRY[region]:
            continue
        ud = unit_days(region, *rv)
        cur = ud[ud["season"] == s]
        on = pd.read_parquet(DATA / "onset" / "onset.parquet", columns=["region", "unit_id", "season", "rule",
                                                                        "variant", "criterion", "onset_date", "status"])
        on = on[(on["region"] == region) & (on["season"] == s) & (on["rule"] == rv[0]) & (on["variant"] == rv[1])
                & on["criterion"].isna()]
        ao = area_onset(ud, units_of(region), [s]).iloc[0]
        start = season_start(region, s)
        units = cur.merge(on[["unit_id", "onset_date"]], on="unit_id", how="left").merge(pts, on="unit_id", how="left")
        med = ao["days"]
        # the same median over the seasons of the registered history, for "how this compares"
        hist = area_onset(ud, units_of(region), range(NORMAL[0], NORMAL[1] + 1))
        clim = float(np.nanmedian(hist["days"])) if hist["days"].notna().any() else None
        out["rules"][label] = {
            "rule": rv[0], "variant": rv[1], "status": cur["status"].value_counts().to_dict(),
            "units": len(units_of(region)), "dated": int(ao["n_dated"]),
            "region_onset_days": None if pd.isna(med) else float(med),
            "region_onset": None if pd.isna(med) else str(start + dt.timedelta(days=int(med))),
            "normal_days": clim,
            "normal": str(dt.date(s, start.month, start.day) + dt.timedelta(days=int(clim))) if clim else None,
            "provisional": int((cur["status"] == "onset_provisional").sum()),
            "points": [{"unit_id": r.unit_id, "name": r.name, "province": r.province, "lon": r.lon, "lat": r.lat,
                        "status": r.status, "days": None if pd.isna(r.days) else float(r.days),
                        "date": None if pd.isna(r.days) else str(start + dt.timedelta(days=int(r.days)))}
                       for r in units.itertuples()]}
    return out


def java_now(pts: pd.DataFrame) -> dict:
    f = DATA / "live" / "java_now.json"
    if not f.exists():
        return {"available": False}
    j = json.loads(f.read_text())
    start = dt.date(2026, 8, 1)
    p = pts.set_index("unit_id")
    units = []
    for u in j["units"]:
        d = (dt.date.fromisoformat(u["onset"]) - start).days if u.get("onset") else None
        units.append({"unit_id": u["unit_id"], "status": u["status"], "days": d, "date": u.get("onset"),
                      "name": p.loc[u["unit_id"], "name"] if u["unit_id"] in p.index else None,
                      "province": p.loc[u["unit_id"], "province"] if u["unit_id"] in p.index else None,
                      "lon": float(p.loc[u["unit_id"], "lon"]) if u["unit_id"] in p.index else None,
                      "lat": float(p.loc[u["unit_id"], "lat"]) if u["unit_id"] in p.index else None})
    ud = unit_days("java", "bmkg", "area_mean")
    hist = area_onset(ud, units_of("java"), range(NORMAL[0], NORMAL[1] + 1))
    clim = float(np.nanmedian(hist["days"]))
    return {"available": True, "season": j["season"], "box": list(REGIONS["java"]["box"]),
            "log_commit": j.get("log_commit"), "log_sha256": j.get("log_sha256"), "run": j["run"], "final_through": j["final_through"],
            "prelim_through": j["prelim_through"], "status": j["status"], "regencies": j["regencies"],
            "calls_logged": j["calls_logged"], "normal_days": clim,
            "normal": str(start + dt.timedelta(days=int(clim))), "points": units}


def radar_now() -> dict:
    out = {}
    for pilot, p in PILOTS.items():
        r = detector.load(pilot)
        a = r["acq"]
        state, orbit = RADAR_DETECTOR["primary_orbit"][pilot]
        vh, dates = detector.orbit_stack(r, state, orbit)
        px, ev = detector.events_for(vh, dates)
        m = detector.monthly_ha(ev)
        last12 = pd.period_range(end=a["date"].max().to_period("M"), periods=12, freq="M")
        since = a[a["date"] > S1A_END].sort_values("date")
        prim = since[(since["orbit_state"] == state) & (since["orbit"] == orbit)]
        gaps = np.diff(since["date"].drop_duplicates().values).astype("timedelta64[D]").astype(int)
        pg = np.diff(prim["date"].values).astype("timedelta64[D]").astype(int)
        out[pilot] = {"name": p["name"], "last_acquisition": str(a["date"].max().date()),
                      "last_platform": a.sort_values("date")["platform"].iloc[-1],
                      "primary_orbit": [state, orbit], "pixels": int(vh.shape[1]),
                      "monthly_planted_ha": [{"month": str(k), "ha": float(m.get(k, 0.0))} for k in last12],
                      "since_s1a_end": {"acquisitions": int(len(since)),
                                        "platforms": since["platform"].value_counts().to_dict(),
                                        "platforms_primary": prim["platform"].value_counts().to_dict(),
                                        "median_revisit_days_any_orbit": float(np.median(gaps)) if len(gaps) else None,
                                        "median_revisit_days_primary": float(np.median(pg)) if len(pg) else None},
                      "note": "a trough is only confirmed once the backscatter has risen after it, so the latest "
                              "weeks are undercounted"}
    return out


def enso_now() -> dict:
    rec = json.loads((DATA / "enso" / "enso.json").read_text())
    out = {"fetched": {k: v.get("fetched") for k, v in rec["files"].items()},
           "urls": {k: v.get("url") for k, v in rec["files"].items()}}
    for k in ("roni", "oni"):
        t = pd.read_parquet(DATA / "enso" / f"{k}.parquet")
        e = t.iloc[-1]
        out[k] = {"season": e["season"], "year": int(e["year"]), "anom": float(e["anom"])}
        # the winter before this season's northern rains (the season G-R2 pairs with a northern onset)
        w = t[(t["season"] == "DJF") & (t["year"] == NOW_SEASON["mekong"])]
        if len(w):
            out[f"{k}_djf"] = {"season": "DJF", "year": int(w.iloc[0]["year"]), "anom": float(w.iloc[0]["anom"])}
    w = pd.read_parquet(DATA / "enso" / "nino34_weekly.parquet").iloc[-1]
    out["nino34_weekly"] = {"week": str(pd.Timestamp(w["week"]).date()), "anom": float(w["anom"])}
    return out


# Sentinel-1A: the registered G-R9 window ends on config.S1A_END; ESA's own dates, for the pages.
S1A_ESA = {"operations_ended": "2026-06-29", "announced": "2026-06-30",
           "url": "https://www.esa.int/Applications/Observing_the_Earth/Copernicus/Sentinel-1/Time_to_say_goodbye_to_Sentinel-1A",
           "source": "ESA, 'Time to say goodbye to Sentinel-1A', 30 June 2026"}


def agency_2026() -> dict:
    """Each agency's own 2026 statement, per region (from the agency-date record)."""
    a = pd.read_parquet(DATA / "agency" / "agency_dates.parquet")
    a = a[a["year"] == 2026]
    out = {}
    for agency, region in (("tmd", "thai_central"), ("pagasa", "central_luzon"), ("srhmc", "mekong")):
        g = a[a["agency"] == agency].sort_values("declared")
        out[region] = {"agency": agency, "rows": [{"date": str(r.declared)[:10], "kind": r.kind, "quote": r.quote,
                                                   "url": r.source_url.split(" ; ")[0]} for r in g.itertuples()]}
    out["tonle_sap"] = {"agency": None, "rows": [], "note": "Cambodia has no published onset rule; BMKG's is used"}
    return out


def radar_platforms() -> dict:
    a = pd.read_parquet(DATA / "radar" / "acquisitions.parquet")
    out = {}
    for pilot, g in a.groupby("pilot"):
        s1a = g[g["platform"] == "sentinel-1a"]
        out[pilot] = {"first": str(g["date"].min())[:10], "last": str(g["date"].max())[:10],
                      "last_s1a": str(s1a["date"].max())[:10] if len(s1a) else None}
    yrs = pd.to_datetime(a["date"]).dt.year
    out["years"] = [int(yrs.min()), int(yrs.max())]
    return out


def moved(prev: dict, new: dict, path: str = "") -> list:
    out = []
    for k, v in new.items():
        if k in ("points", "built", "monthly_planted_ha", "fetched") or k not in prev:
            continue
        p = prev[k]
        if isinstance(v, dict) and isinstance(p, dict):
            out += moved(p, v, f"{path}{k}.")
        elif isinstance(v, (int, float)) and isinstance(p, (int, float)) and not isinstance(v, bool) and p != v:
            out.append({"field": f"{path}{k}", "was": p, "now": v})
        elif isinstance(v, str) and isinstance(p, str) and p != v and k in ("region_onset", "normal", "run"):
            out.append({"field": f"{path}{k}", "was": p, "now": v})
    return out


def main() -> None:
    pts = unit_points()
    rec = {"built": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "rain": rain_days(),
           "north": {r: region_now(r, pts) for r in ("mekong", "thai_central", "central_luzon", "tonle_sap")},
           "java": java_now(pts), "radar": radar_now(), "enso": enso_now(), "normal_period": list(NORMAL),
           "agency_2026": agency_2026(), "s1a": {"registered_end": S1A_END, **S1A_ESA},
           "radar_platforms": radar_platforms(),
           "descriptive": True}

    def safe(x):
        if isinstance(x, dict):
            return {str(k): safe(v) for k, v in x.items()}
        if isinstance(x, list):
            return [safe(v) for v in x]
        if isinstance(x, (np.integer,)):
            return int(x)
        if isinstance(x, (np.floating, float)):
            return None if not np.isfinite(x) else float(x)
        return x

    f = DATA / "monitor.json"
    rec = safe(rec)
    if f.exists():
        prev = json.loads(f.read_text())
        rec["moved_since_previous"] = moved(prev, json.loads(json.dumps(rec, default=str)))
        rec["previous_built"] = prev.get("built")
    f.write_text(json.dumps(rec, indent=1, default=str))
    print(f"  monitor: north {[(r, v['rules']['country']['region_onset']) for r, v in rec['north'].items()]}; "
          f"java {rec['java'].get('status')}")


if __name__ == "__main__":
    main()
