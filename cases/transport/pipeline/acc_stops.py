"""D-T4 / M-A: every TransJakarta stop and rail station, and which ones are frequent.

    python3 -I acc_stops.py      # writes data/acc/stops.parquet and data/acc/stops_summary.json

Frequent (M-A): "a rail station or bus stop served at least every 10 minutes on one line or route, 07:00-09:00".
  - Read on the service day (Wednesday 30 Sep 2026): TransJakarta trips whose service_id runs on Wednesdays.
  - For each route, direction and stop, the vehicles per hour of every trip of that route serving the stop are added
    up minute by minute over 07:00-09:00 (frequencies.txt; a trip counts only in minutes its frequency rows cover).
    The stop is frequent if, in every one of those 120 minutes, one route in one direction gives a headway of
    10 minutes or less. Different routes are never added together ("on one line or route").
  - Mikrotrans (route_desc "Mikrotrans", 98 routes) carries a flat 6-minute placeholder: its stops count as stops
    (T-3) but a Mikrotrans route never makes a stop frequent (D-T4).
  - Rail: the same rule on the hand-encoded timetable (acc_rail.py), per line and direction.
Classes kept for T-3 / T-4: any TransJakarta stop (served by any trip on any day), BRT corridor stop (served by a
route whose route_desc is "BRT"), rail station (any station of the D-T4 rail timetable).
"""
from __future__ import annotations

import io
import sys
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import acc_common as C  # noqa: E402

MIN0, MIN1 = C.FREQUENT_WINDOW_S[0] // 60, C.FREQUENT_WINDOW_S[1] // 60     # 420 .. 540


def read_gtfs(path: Path) -> dict:
    with zipfile.ZipFile(path) as z:
        return {n[:-4]: pd.read_csv(io.BytesIO(z.read(n)), dtype=str, keep_default_na=False)
                for n in z.namelist() if n.endswith(".txt")}


def secs(s: str) -> int:
    h, m, x = (int(v) for v in s.split(":"))
    return h * 3600 + m * 60 + x


def active_services(g: dict, date) -> set:
    day = date.strftime("%A").lower()
    ymd = date.strftime("%Y%m%d")
    cal = g["calendar"]
    ok = cal[(cal[day] == "1") & (cal.start_date <= ymd) & (cal.end_date >= ymd)].service_id
    act = set(ok)
    if "calendar_dates" in g:
        cd = g["calendar_dates"]
        cd = cd[cd.date == ymd]
        act |= set(cd[cd.exception_type == "1"].service_id)
        act -= set(cd[cd.exception_type == "2"].service_id)
    return act


def trip_minute_rates(freq: pd.DataFrame) -> dict:
    """trip_id -> array(120) of vehicles per second in each minute of 07:00-09:00."""
    out = {}
    for r in freq.itertuples(index=False):
        a, b, hw = secs(r.start_time) // 60, secs(r.end_time) // 60, int(float(r.headway_secs))
        lo, hi = max(a, MIN0), min(b, MIN1)
        if hi <= lo or hw <= 0:
            continue
        arr = out.setdefault(r.trip_id, np.zeros(MIN1 - MIN0))
        arr[lo - MIN0:hi - MIN0] += 1.0 / hw
    return out


def frequent_stops(g: dict, active: set, never_frequent_routes: set) -> pd.DataFrame:
    trips = g["trips"]
    trips = trips[trips.service_id.isin(active)]
    rates = trip_minute_rates(g["frequencies"])
    st = g["stop_times"][["trip_id", "stop_id"]].drop_duplicates()
    st = st.merge(trips[["trip_id", "route_id", "direction_id"]], on="trip_id")
    rows = []
    for (route, direc, stop), grp in st.groupby(["route_id", "direction_id", "stop_id"]):
        tot = np.zeros(MIN1 - MIN0)
        for t in grp.trip_id:
            if t in rates:
                tot += rates[t]
        worst = np.inf if tot.min() <= 0 else 1.0 / tot.min()            # worst-minute headway, seconds
        rows.append((stop, route, direc, worst))
    df = pd.DataFrame(rows, columns=["stop_id", "route_id", "direction_id", "worst_headway_s"])
    df["counts"] = ~df.route_id.isin(never_frequent_routes)
    best = (df[df.counts].groupby("stop_id").worst_headway_s.min()
            .reindex(df.stop_id.unique()).fillna(np.inf))
    return best


def main() -> None:
    C.WORK.mkdir(parents=True, exist_ok=True)
    tj = read_gtfs(C.TJ_GTFS)
    routes = tj["routes"]
    mikro = set(routes[routes.route_desc == "Mikrotrans"].route_id)
    brt = set(routes[routes.route_desc == "BRT"].route_id)
    act = active_services(tj, C.SERVICE_DATE)
    best = frequent_stops(tj, act, mikro)
    st = tj["stop_times"][["trip_id", "stop_id"]].drop_duplicates().merge(
        tj["trips"][["trip_id", "route_id", "service_id"]], on="trip_id")
    served_any = set(st.stop_id)
    served_wed = set(st[st.service_id.isin(act)].stop_id)
    by_stop_routes = st.groupby("stop_id").route_id.agg(lambda s: set(s))
    stops = tj["stops"].copy()
    stops = stops[stops.stop_id.isin(served_any)].copy()
    stops["lat"] = stops.stop_lat.astype(float)
    stops["lon"] = stops.stop_lon.astype(float)
    rset = stops.stop_id.map(by_stop_routes)
    stops["brt"] = rset.map(lambda s: bool(s & brt))
    stops["mikrotrans_only"] = rset.map(lambda s: s <= mikro)
    stops["served_wednesday"] = stops.stop_id.isin(served_wed)
    stops["best_headway_s"] = stops.stop_id.map(best).fillna(np.inf)
    stops["frequent"] = stops.best_headway_s <= C.FREQUENT_MAX_HEADWAY_S + 1e-6
    stops["system"] = "transjakarta"
    tjs = stops[["stop_id", "stop_name", "lat", "lon", "system", "brt", "mikrotrans_only", "served_wednesday",
                 "best_headway_s", "frequent"]]

    rail = read_gtfs(C.RAIL_GTFS)
    ract = active_services(rail, C.SERVICE_DATE)
    rbest = frequent_stops(rail, ract, set())
    rs = rail["stops"].copy()
    rs["lat"] = rs.stop_lat.astype(float)
    rs["lon"] = rs.stop_lon.astype(float)
    rs["system"] = rs.stop_id.str.extract(r"^rail_([a-z]+_?[a-z]*)")[0]
    rs["line"] = rs.stop_id.str.replace(r"_\d+$", "", regex=True).str.replace("rail_", "", regex=False)
    rs["brt"] = False
    rs["mikrotrans_only"] = False
    rs["served_wednesday"] = True
    rs["best_headway_s"] = rs.stop_id.map(rbest).fillna(np.inf)
    rs["frequent"] = rs.best_headway_s <= C.FREQUENT_MAX_HEADWAY_S + 1e-6
    rs["system"] = "rail"
    rails = rs[["stop_id", "stop_name", "lat", "lon", "system", "line", "brt", "mikrotrans_only", "served_wednesday",
                "best_headway_s", "frequent"]]
    allst = pd.concat([tjs.assign(line=""), rails], ignore_index=True)
    allst.to_parquet(C.WORK / "stops.parquet", index=False)
    summ = {
        "transjakarta": {"routes": int(len(routes)), "routes_by_desc": routes.route_desc.value_counts().to_dict(),
                         "stops_served": int(len(tjs)), "brt_stops": int(tjs.brt.sum()),
                         "mikrotrans_only_stops": int(tjs.mikrotrans_only.sum()),
                         "frequent_stops": int(tjs.frequent.sum()),
                         "service_ids_on_service_date": sorted(act)},
        "rail": {"line_stations": int(len(rails)), "frequent_line_stations": int(rails.frequent.sum()),
                 "by_line": rails.groupby("line").agg(stations=("stop_id", "size"),
                                                       frequent=("frequent", "sum")).astype(int).to_dict("index")},
        "rule": "headway <= 10 min in every minute 07:00-09:00 on one route and direction; Mikrotrans never frequent",
        "service_date": C.SERVICE_DATE.isoformat(),
        "computed_utc": C.utc_now(),
    }
    C.write_json(C.WORK / "stops_summary.json", summ)
    C.log(summ["transjakarta"])
    C.log(summ["rail"])


if __name__ == "__main__":
    main()
