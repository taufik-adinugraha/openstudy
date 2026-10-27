"""M-B public transport: r5py over D-T4 (TransJakarta GTFS + the September 2026 rail timetable) and D-T5 (OSM).

    flock ~/locks/heavy.lock python3 -I acc_pt.py test            # timing on a few trips
    flock ~/locks/heavy.lock python3 -I acc_pt.py ttm_a [mikro12]  # (a) times: median over 1-min departures in the hour
    flock ~/locks/heavy.lock python3 -I acc_pt.py ttm_b [mikro12]  # (b) finder times, departures 07:00-08:00

Settings fixed by the spec: walking 4.8 km/h; at most 1.5 km of walking to the first stop (R5 counts whole minutes,
so 18 minutes = 1.44 km; 19 would allow 1.52 km); transfers allowed (r5py's default of at most 8 rides); service day
Wednesday 30 Sep 2026; each trip's time is the median (r5py percentile 50) over the one-minute departures of its hour
(07:00-07:59 or 08:00-08:59), with r5py's 60 Monte Carlo draws of the frequency-based schedules. Trips not done
within 240 minutes, or whose ends cannot reach a stop within the walking limit, have no public-transport time.
Mikrotrans runs at its 6-minute placeholder; `mikro12` reruns with 12 minutes (the D-T4 sensitivity).
The JVM heap is 2.2 GB; origins are routed in chunks and every chunk is saved, so a rerun resumes.
r5py's own itinerary planner (DetailedItineraries) was tried for the fares and dropped: on this 2-vCPU machine eight
trips took over nine minutes. The legs that decide a fare come from acc_fares.py instead.
"""
from __future__ import annotations

import datetime as dt
import io
import os
import sys
import time
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import acc_common as C  # noqa: E402

PARTS = C.WORK / "pt_parts"
CHUNK = 150


def configure() -> None:
    (C.WORK / "tmp").mkdir(parents=True, exist_ok=True)
    (C.WORK / "cache").mkdir(parents=True, exist_ok=True)
    os.environ["XDG_CACHE_HOME"] = str(C.WORK / "cache")
    sys.argv = [sys.argv[0], "--max-memory", C.JVM_HEAP, "--temporary-directory", str(C.WORK / "tmp")]


def mikro12_feed() -> Path:
    """A local copy of the TransJakarta feed with every Mikrotrans headway at 12 minutes (never published)."""
    if C.TJ_GTFS_MIKRO12.exists():
        return C.TJ_GTFS_MIKRO12
    with zipfile.ZipFile(C.TJ_GTFS) as z:
        files = {n: z.read(n) for n in z.namelist()}
    routes = pd.read_csv(io.BytesIO(files["routes.txt"]), dtype=str, keep_default_na=False)
    trips = pd.read_csv(io.BytesIO(files["trips.txt"]), dtype=str, keep_default_na=False)
    freq = pd.read_csv(io.BytesIO(files["frequencies.txt"]), dtype=str, keep_default_na=False)
    mk = set(trips[trips.route_id.isin(routes[routes.route_desc == "Mikrotrans"].route_id)].trip_id)
    sel = freq.trip_id.isin(mk)
    before = freq.loc[sel, "headway_secs"].astype(int).value_counts().to_dict()
    freq.loc[sel, "headway_secs"] = str(C.MIKROTRANS_HEADWAY_SENS_S)
    files["frequencies.txt"] = freq.to_csv(index=False).encode()
    C.TJ_GTFS_MIKRO12.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(C.TJ_GTFS_MIKRO12, "w", zipfile.ZIP_DEFLATED) as z:
        for n, b in files.items():
            z.writestr(n, b)
    C.log("mikrotrans 12-min copy:", int(sel.sum()), "frequency rows changed from", before)
    return C.TJ_GTFS_MIKRO12


def network(variant: str):
    import r5py
    tj = mikro12_feed() if variant == "mikro12" else C.TJ_GTFS
    t0 = time.time()
    tn = r5py.TransportNetwork(str(C.OSM_ROUTING), [str(tj), str(C.RAIL_GTFS)])
    C.log(f"network ({variant}) ready in {time.time() - t0:.0f} s")
    return tn


def points(df: pd.DataFrame, id_col: str, lon: str, lat: str):
    import geopandas as gpd
    return gpd.GeoDataFrame({"id": df[id_col].values}, geometry=gpd.points_from_xy(df[lon], df[lat]), crs=4326)


def ttm(tn, origins, destinations, hour: int):
    import r5py
    m = r5py.TravelTimeMatrix(
        tn, origins=origins, destinations=destinations,
        departure=dt.datetime.combine(C.SERVICE_DATE, dt.time(hour, 0)),
        departure_time_window=dt.timedelta(minutes=60), percentiles=[50],
        transport_modes=[r5py.TransportMode.TRANSIT, r5py.TransportMode.WALK],
        max_time=dt.timedelta(minutes=C.PT_MAX_TIME_MIN), max_time_walking=dt.timedelta(minutes=C.MAX_WALK_MIN),
        speed_walking=C.WALK_KMH, snap_to_network=True)
    df = pd.DataFrame(m)
    tcol = "travel_time" if "travel_time" in df.columns else [c for c in df.columns if c.startswith("travel_time")][0]
    return df.rename(columns={tcol: "pt_min"})[["from_id", "to_id", "pt_min"]]


def run_ttm_a(tn, variant: str) -> None:
    a = pd.read_parquet(C.WORK / "trips_a.parquet")
    for (home, hour), grp in a.groupby(["home", "hour"], sort=True):
        grp = grp.reset_index(drop=True)
        for i in range(0, len(grp), CHUNK):
            out = PARTS / f"a_{variant}_{C.CITY_ID[home]:02d}_{hour}_{i // CHUNK:02d}.parquet"
            if out.exists():
                continue
            sub = grp.iloc[i:i + CHUNK]
            t0 = time.time()
            # all trips of this home city and hour as destinations; only the paired cell is kept. Destinations get
            # their own ids: r5py sets the time to 0 wherever an origin and a destination share an id.
            dst = grp.assign(dest_id="d|" + grp.trip_id)
            m = ttm(tn, points(sub, "trip_id", "o_lon", "o_lat"), points(dst, "dest_id", "d_lon", "d_lat"), hour)
            m = m[m.to_id == "d|" + m.from_id][["from_id", "pt_min"]].rename(columns={"from_id": "trip_id"})
            m.to_parquet(out, index=False)
            C.log(f"a {variant} {home} {hour}:00 chunk {i // CHUNK}: {len(sub)} trips, "
                  f"{m.pt_min.notna().sum()} with a time, {time.time() - t0:.0f} s")
    parts = sorted(PARTS.glob(f"a_{variant}_*.parquet"))
    res = pd.concat([pd.read_parquet(p) for p in parts], ignore_index=True)
    res.to_parquet(C.WORK / f"pt_a_{variant}.parquet", index=False)
    C.log(f"pt_a_{variant}: {len(res)} trips, {res.pt_min.notna().sum()} with a time")


def run_ttm_b(tn, variant: str) -> None:
    b = pd.read_parquet(C.WORK / "trips_b_origins.parquet")
    jc = pd.read_parquet(C.WORK / "job_centres.parquet")
    dest = points(jc, "centre", "d_lon", "d_lat")
    outs = []
    for hour in (C.FINDER_HOUR,):
        for i in range(0, len(b), CHUNK * 2):
            out = PARTS / f"b_{variant}_{hour}_{i // (CHUNK * 2):02d}.parquet"
            if not out.exists():
                t0 = time.time()
                sub = b.iloc[i:i + CHUNK * 2]
                m = ttm(tn, points(sub, "adm4_pcode", "o_lon", "o_lat"), dest, hour)
                m["hour"] = hour
                m.to_parquet(out, index=False)
                C.log(f"b {variant} {hour}:00 chunk {i // (CHUNK * 2)}: {len(sub)} origins, {time.time() - t0:.0f} s")
            outs.append(pd.read_parquet(out))
    res = pd.concat(outs, ignore_index=True).rename(columns={"from_id": "adm4_pcode", "to_id": "centre"})
    res.to_parquet(C.WORK / f"pt_b_{variant}.parquet", index=False)
    C.log(f"pt_b_{variant}: {len(res)} rows, {res.pt_min.notna().sum()} with a time")


def run_test(tn) -> None:
    a = pd.read_parquet(C.WORK / "trips_a.parquet")
    sub = a[(a.home == "Kota Depok") & (a.hour == 7)].head(40)
    dst = sub.assign(dest_id="d|" + sub.trip_id)
    t0 = time.time()
    m = ttm(tn, points(sub, "trip_id", "o_lon", "o_lat"), points(dst, "dest_id", "d_lon", "d_lat"), 7)
    m = m[m.to_id == "d|" + m.from_id]
    C.log(f"TEST ttm: 40 origins in {time.time() - t0:.1f} s; with time {m.pt_min.notna().sum()};",
          m.pt_min.describe().round(1).to_dict())
    print(m.merge(sub[["trip_id", "straight_km", "work"]], left_on="from_id", right_on="trip_id").head(12).to_string())


def main() -> None:
    cmd = sys.argv[1]
    variant = sys.argv[2] if len(sys.argv) > 2 else "main"
    configure()
    PARTS.mkdir(parents=True, exist_ok=True)
    tn = network(variant)
    {"test": lambda: run_test(tn), "ttm_a": lambda: run_ttm_a(tn, variant),
     "ttm_b": lambda: run_ttm_b(tn, variant)}[cmd]()


if __name__ == "__main__":
    main()
