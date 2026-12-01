"""A3: public transport door to door, with an ojek ride to and from a stop and Bodetabek's buses (r5py, as before).

    python3 -I acc_a3_pt.py <network>            # network: tj_rail | buses20 | buses10 | buses30
    python3 -I acc_a3_pt.py offset_check         # how much the stop window's start matters (tj_rail, a sample)

Networks (the 27 July 2026 TransJakarta feed and the September 2026 rail timetable in all of them, as A3 says):
  tj_rail   no Bodetabek buses: the ojek alone; and its walk-only times are A2's own (the second run's set-up)
  buses20   the four Bodetabek services at A3's frequencies (Trans Wibawa Mukti 12 min, the others 20): the main case
  buses10   the same with the assumed 20 minutes at 10 (A3's sensitivity)
  buses30   the same at 30
  buses_fast  as buses20, the buses at the high bound of their speed (the car's road speed, no time at stops)
  buses_slow  as buses20, at the low bound (TransJakarta's mixed-traffic median, stop to stop): the owner's note
Every setting of the earlier runs stays: walking 4.8 km/h, at most 18 minutes (1.44 km) on foot at each end, transfers
(r5py's default of at most 8 rides), Wednesday 30 Sep 2026, the median (r5py percentile 50) over the one-minute
departures of the trip's hour with r5py's 60 Monte Carlo draws, nothing beyond 240 minutes.

How a trip may be made (A3: "each trip keeps whichever is faster, walking ... or the ojek"), at each end walk or ojek:
  WW  walk - public transport - walk: exactly the earlier runs' time. R5 takes, departure by departure, the faster of
      its transit itinerary and a direct walk, and the median of that is the faster of the transit median and the walk
      (the walk does not depend on the departure), so WW = min(transit-only median, direct walk).
  OW  ojek to stop s, public transport from s:  wait + ride(o,s) + T(s -> d)
  WO  public transport to stop s', ojek on:      T(o -> s') + wait + ride(s',d)
  OO  ojek at both ends:                         wait + ride(o,s) + T(s -> s') + wait + ride(s',d)
  The trip's time is the least of the four (of the stops s, s' an ojek can reach within the longest ride). T must ride
  a bus or train. R5 will not switch its direct walk off ("Direct mode may not be different than access mode"), but
  its time R is min(transit median, direct walk W) for the same reason as WW, so R is the transit median wherever
  R < W (or W is out of reach), and where walking is at least as fast, the ojek's combination through that point is
  not a bus or train trip and is left out. W comes from a walk-only search from the same point (cheap).
  T(o -> .) departs over the trip's hour, like WW. T(s -> .) departs over the hour that starts `offset` minutes into it:
  the wait plus the hour's median ride within 3 km (one r5py search per stop serves every trip that rides to it, so
  each trip's own arrival minute cannot be used; offset_check measures what that changes). With an ojek the time is
  the least over stops of each stop's median, a commuter choosing the stop that is fastest on a typical day.
Results: data/acc/a3/pt_<network>.parquet, one row per trip; the stops chosen are kept for the fares (acc_a3_fares.py).
"""
from __future__ import annotations

import copy
import datetime as dt
import json
import os
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import acc_common as C  # noqa: E402

MAX_INT32 = 2 ** 31 - 1
THREADS = int(os.environ.get("ACC_THREADS", "3"))
CHUNK = 128                                      # origins per batch handed to the threads
NETWORKS = {"tj_rail": None, "buses20": "main", "buses10": "f10", "buses30": "f30",
            "buses_fast": "fast", "buses_slow": "slow"}
# (name, longest ride km, wait minutes); the main case first
SCENARIOS = {
    "tj_rail": [("main", C.OJEK_MAX_KM, C.OJEK_WAIT_MIN)],
    "buses20": [("main", C.OJEK_MAX_KM, C.OJEK_WAIT_MIN), ("ride5km", C.OJEK_MAX_KM_SENS, C.OJEK_WAIT_MIN),
                ("wait2", C.OJEK_MAX_KM, C.OJEK_WAIT_SENS_MIN[0]), ("wait10", C.OJEK_MAX_KM, C.OJEK_WAIT_SENS_MIN[1])],
    "buses10": [("main", C.OJEK_MAX_KM, C.OJEK_WAIT_MIN)],
    "buses30": [("main", C.OJEK_MAX_KM, C.OJEK_WAIT_MIN)],
    "buses_fast": [("main", C.OJEK_MAX_KM, C.OJEK_WAIT_MIN)],
    "buses_slow": [("main", C.OJEK_MAX_KM, C.OJEK_WAIT_MIN)],
}


# --------------------------------------------------------------------------------------- pure combination ---------
def seg_min(vals: np.ndarray, seg: np.ndarray, nseg: int) -> tuple:
    """Least value of each segment and the flat position holding it (inf, -1 where a segment has none)."""
    mins = np.full(nseg, np.inf)
    arg = np.full(nseg, -1, dtype=np.int64)
    ok = np.isfinite(vals)
    if not ok.any():
        return mins, arg
    pos = np.flatnonzero(ok)
    order = pos[np.lexsort((vals[pos], seg[pos]))]
    first = np.r_[True, seg[order][1:] != seg[order][:-1]]
    s = seg[order][first]
    mins[s] = vals[order][first]
    arg[s] = order[first]
    return mins, arg


def expand(offsets: np.ndarray, rows: np.ndarray) -> tuple:
    """Flat positions of the segments `rows` of a CSR-like layout, and which of `rows` each belongs to."""
    lo, hi = offsets[rows], offsets[rows + 1]
    n = hi - lo
    if n.sum() == 0:
        return np.zeros(0, dtype=np.int64), np.zeros(0, dtype=np.int64)
    seg = np.repeat(np.arange(len(rows)), n)
    pos = np.arange(n.sum()) - np.repeat(np.cumsum(n) - n, n) + np.repeat(lo, n)
    return pos, seg


class Best:
    """Running least totals per trip for OW, WO and OO, with the stops that give them, for each scenario."""

    def __init__(self, ntrips: int, scenarios: list):
        self.sc = scenarios
        self.v = {(name, k): np.full(ntrips, np.inf) for name, _, _ in scenarios for k in ("ow", "wo", "oo")}
        self.s = {(name, k): np.full(ntrips, -1, dtype=np.int64) for name, _, _ in scenarios for k in ("ow", "wo", "oo")}
        self.s2 = {name: np.full(ntrips, -1, dtype=np.int64) for name, _, _ in scenarios}

    def offer(self, name: str, kind: str, trips: np.ndarray, total: np.ndarray, stop: np.ndarray, stop2=None):
        cur = self.v[(name, kind)]
        better = np.isfinite(total) & (total < cur[trips])
        if not better.any():
            return
        t = trips[better]
        cur[t] = total[better]
        self.s[(name, kind)][t] = np.asarray(stop)[better] if np.ndim(stop) else stop
        if stop2 is not None:
            self.s2[name][t] = np.asarray(stop2)[better]


def from_stop(best: Best, T: np.ndarray, uid: int, trips: np.ndarray, ride: np.ndarray, km: np.ndarray,
              d_col: np.ndarray, e_off: np.ndarray, e_col: np.ndarray, e_ride: np.ndarray, e_km: np.ndarray,
              e_uid: np.ndarray) -> None:
    """One stop's transit medians T (over the hour's destination columns, inf: none; the last column is inf) -> OW, OO."""
    Rx = T
    ow = Rx[d_col[trips]]
    pos, seg = expand(e_off, trips)
    vals = Rx[e_col[pos]] + e_ride[pos]
    for lim in sorted({s[1] for s in best.sc}):
        m, a = seg_min(np.where(e_km[pos] <= lim + 1e-9, vals, np.inf), seg, len(trips))
        s2 = np.full(len(trips), -1, dtype=np.int64)      # indexed only where a stop was found: `pos` may be empty
        s2[a >= 0] = e_uid[pos[a[a >= 0]]]
        okr = km <= lim + 1e-9
        for name, l2, w in best.sc:
            if l2 != lim:
                continue
            best.offer(name, "ow", trips[okr], (w + ride + ow)[okr], uid)
            best.offer(name, "oo", trips[okr], (w + ride + w + m)[okr], uid, s2[okr])


def from_home(best: Best, T: np.ndarray, trip: int, e_off, e_col, e_ride, e_km, e_uid) -> None:
    """One trip's transit medians from its home point T (inf: none) -> WO."""
    Rx = T
    lo, hi = e_off[trip], e_off[trip + 1]
    if hi == lo:
        return
    vals = Rx[e_col[lo:hi]] + e_ride[lo:hi]
    for name, lim, w in best.sc:
        v = np.where(e_km[lo:hi] <= lim + 1e-9, vals, np.inf)
        j = int(np.argmin(v))
        if np.isfinite(v[j]):
            best.offer(name, "wo", np.array([trip]), np.array([v[j] + w]), int(e_uid[lo + j]))


def choose(ww: np.ndarray, best: Best, name: str) -> pd.DataFrame:
    """The trip's time: the least of WW, OW, WO and OO; how it is made; the stops used."""
    cols = np.column_stack([np.where(np.isnan(ww), np.inf, ww), best.v[(name, "ow")], best.v[(name, "wo")],
                            best.v[(name, "oo")]])
    k = np.argmin(cols, axis=1)
    t = cols[np.arange(len(k)), k]
    how = np.array(["ww", "ow", "wo", "oo"])[k]
    how = np.where(np.isfinite(t), how, "")
    s_o = np.where(how == "ow", best.s[(name, "ow")], np.where(how == "oo", best.s[(name, "oo")], -1))
    s_d = np.where(how == "wo", best.s[(name, "wo")], np.where(how == "oo", best.s2[name], -1))
    return pd.DataFrame({"pt_min": np.where(np.isfinite(t), t, np.nan), "how": how, "stop_o": s_o, "stop_d": s_d,
                         "ow_min": best.v[(name, "ow")], "wo_min": best.v[(name, "wo")], "oo_min": best.v[(name, "oo")]})


# ------------------------------------------------------------------------------------------------ r5py -------------
def configure(heap: str = os.environ.get("ACC_HEAP", "2000M")) -> None:
    """JVM heap and r5py's folders, before r5py is imported (it reads sys.argv then)."""
    (C.A3_WORK / "tmp").mkdir(parents=True, exist_ok=True)
    (C.A3_WORK / "cache").mkdir(parents=True, exist_ok=True)
    os.environ["XDG_CACHE_HOME"] = str(C.A3_WORK / "cache")
    sys.argv = [sys.argv[0], "--max-memory", heap, "--temporary-directory", str(C.A3_WORK / "tmp")]


def network(name: str):
    import r5py
    from acc_a3_buses import bus_gtfs_path
    feeds = [C.TJ_GTFS, C.RAIL_GTFS] + ([bus_gtfs_path(NETWORKS[name])] if NETWORKS[name] else [])
    for f in feeds:
        if not Path(f).exists():
            raise SystemExit(f"missing feed {f}")
    cache = C.A3_WORK / "cache" / "r5py"
    before = set(cache.glob("*")) if cache.exists() else set()
    t0 = time.time()
    tn = r5py.TransportNetwork(str(C.OSM_ROUTING), [str(f) for f in feeds])
    made = [f for f in (set(cache.glob("*")) - before) if not f.name.endswith(".jar")]
    mb = sum(f.stat().st_size for f in made if f.is_file() and not f.is_symlink()) / 1e6
    for f in made:                      # r5py's copies of the built network: not reused here, and the disk is short
        if f.is_file() or f.is_symlink():
            f.unlink(missing_ok=True)
    C.log(f"network {name} ready in {time.time() - t0:.0f} s ({len(feeds)} feeds); {mb:.0f} MB of cache deleted")
    return tn


def snapped(tn, ids, lon, lat):
    """r5py's own snapping (as TravelTimeMatrix(snap_to_network=True)); points it cannot snap are left out."""
    import geopandas as gpd
    import shapely
    g = gpd.GeoDataFrame({"id": list(ids)}, geometry=gpd.points_from_xy(lon, lat), crs=4326)
    g.geometry = tn.snap_to_network(g.geometry)
    return g[g.geometry != shapely.Point()].reset_index(drop=True)


def task(tn, dest, hour: int, offset_min: int):
    """r5py's request of the earlier runs (transit and walking), departing over the hour from `offset_min` on."""
    import r5py
    return r5py.RegionalTask(
        tn, origin=None, destinations=dest,
        departure=dt.datetime.combine(C.SERVICE_DATE, dt.time(hour, 0)) + dt.timedelta(minutes=offset_min),
        departure_time_window=dt.timedelta(minutes=60), percentiles=[50],
        transport_modes=[r5py.TransportMode.TRANSIT, r5py.TransportMode.WALK],
        max_time=dt.timedelta(minutes=C.PT_MAX_TIME_MIN), max_time_walking=dt.timedelta(minutes=C.MAX_WALK_MIN),
        speed_walking=C.WALK_KMH)


def walk_task(tn, dest):
    """The direct walk alone: the street search R5 makes inside `task`, which stops at the 18-minute walk."""
    import r5py
    return r5py.RegionalTask(
        tn, origin=None, destinations=dest, departure=dt.datetime.combine(C.SERVICE_DATE, dt.time(7, 0)),
        transport_modes=[r5py.TransportMode.WALK], max_time=dt.timedelta(minutes=C.MAX_WALK_MIN),
        max_time_walking=dt.timedelta(minutes=C.MAX_WALK_MIN), speed_walking=C.WALK_KMH)


def transit_part(R: np.ndarray, W: np.ndarray) -> np.ndarray:
    """The transit median where R5's time R is below the direct walk W (walk_task stops where `task`'s own walk stops,
    18 minutes, reported up to 19 after rounding); inf where walking is at least as fast or nothing was found."""
    R = np.where(np.isnan(R), np.inf, R)
    W = np.where(np.isnan(W), np.inf, W)
    return np.where(np.isfinite(W) & (R >= W - 1e-9), np.inf, R)


def one_origin(tn, req_template, point) -> np.ndarray:
    import com.conveyal.r5
    req = copy.copy(req_template)
    req.origin = point
    res = com.conveyal.r5.analyst.TravelTimeComputer(req, tn).computeTravelTimes()
    a = np.array(res.travelTimes.getValues()[0], dtype=np.float64)
    a[a >= MAX_INT32] = np.nan
    return a


def origins_matrix(tn, req, points: list, pool) -> np.ndarray:
    """Median minutes from each point to every destination of req (NaN: none), CHUNK origins at a time."""
    out = []
    for i in range(0, len(points), CHUNK):
        out += list(pool.map(lambda p: one_origin(tn, req, p), points[i:i + CHUNK]))
    return np.vstack(out) if out else np.zeros((0, 0))


def with_walk(tn, req, wreq, points: list, pool):
    """For CHUNK origins at a time: (R5's time with transit, the direct walk alone), one row each per origin."""
    for i in range(0, len(points), CHUNK):
        yield from pool.map(lambda p: (one_origin(tn, req, p), one_origin(tn, wreq, p)), points[i:i + CHUNK])


def hour_layout(trips_h: pd.DataFrame, legs: pd.DataFrame, stops: pd.DataFrame, lim_km: float):
    """Destination columns of one hour (its trips' work points, then the stops an ojek can leave from) and the
    access (home end) and egress (work end) candidates of its trips."""
    tid = trips_h.trip_id.values
    pos = pd.Series(np.arange(len(tid)), index=tid)
    lg = legs[legs.trip_id.isin(tid) & (legs.km <= lim_km + 1e-9)]
    eg = lg[lg.end == "d"].copy()
    ac = lg[lg.end == "o"].copy()
    e_uids = np.unique(eg.uid.values)
    eg["t"] = pos[eg.trip_id].values
    ac["t"] = pos[ac.trip_id].values
    eg = eg.sort_values(["t", "uid"])
    counts = np.bincount(eg.t.values, minlength=len(tid))
    e_off = np.r_[0, np.cumsum(counts)]
    return {"tid": tid, "e_uids": e_uids, "eg": eg, "ac": ac, "e_off": e_off,
            "dest_ids": list("d|" + pd.Series(tid)) + [f"s|{u}" for u in e_uids],
            "dest_lon": np.r_[trips_h.d_lon.values, stops.lon.values[e_uids]],
            "dest_lat": np.r_[trips_h.d_lat.values, stops.lat.values[e_uids]]}


def run_network(name: str) -> None:
    configure()
    tn = network(name)
    sc = SCENARIOS[name]
    lim = max(s[1] for s in sc)
    trips = pd.read_parquet(C.A3_WORK / "trips_a.parquet")
    legs = pd.read_parquet(C.A3_WORK / "ojek_legs.parquet")
    stops = pd.read_parquet(C.A3_WORK / "ojek_stops.parquet")
    parts_dir = C.A3_WORK / f"pt_parts_{name}"
    parts_dir.mkdir(parents=True, exist_ok=True)
    log = {"network": name, "scenarios": sc, "threads": THREADS, "hours": {}}
    with ThreadPoolExecutor(max_workers=THREADS) as pool:
        for hour in sorted(int(h) for h in trips.hour.unique()):
            part = parts_dir / f"h{hour:02d}.parquet"
            if part.exists():
                continue
            t0 = time.time()
            th = trips[trips.hour == hour].reset_index(drop=True)
            L = hour_layout(th, legs, stops, lim)
            dest = snapped(tn, L["dest_ids"], L["dest_lon"], L["dest_lat"])
            col = pd.Series(np.arange(len(dest)), index=dest.id.values)
            none_col = len(dest)                                 # an extra column (none) for points r5py could not snap
            d_col = col.reindex("d|" + pd.Series(L["tid"])).fillna(none_col).astype(np.int64).values
            e_col = col.reindex([f"s|{u}" for u in L["eg"].uid.values]).fillna(none_col).astype(np.int64).values
            e_ride = L["eg"].ride_min.values.astype(np.float64)
            e_km = L["eg"].km.values.astype(np.float64)
            e_uid = L["eg"].uid.values.astype(np.int64)
            best = Best(len(th), sc)
            wreq = walk_task(tn, dest)
            # (A) from each trip's home point over the trip's hour: WW (R5's own time, as in the earlier runs) and WO
            o = snapped(tn, "o|" + th.trip_id, th.o_lon.values, th.o_lat.values)
            o_pos = pd.Series(np.arange(len(th)), index="o|" + th.trip_id).reindex(o.id.values).values
            ww = np.full(len(th), np.nan)
            req = task(tn, dest, hour, 0)
            for i, (R, Wk) in zip(o_pos, with_walk(tn, req, wreq, list(o.geometry), pool)):
                ww[i] = np.r_[R, np.nan][d_col[i]]
                from_home(best, np.r_[transit_part(R, Wk), np.inf], int(i), L["e_off"], e_col, e_ride, e_km, e_uid)
            t_a = time.time() - t0
            # (B) from each stop an ojek can reach from these trips' homes, over the hour from `offset` on: OW and OO
            ac = L["ac"]
            ac3 = ac[ac.km <= C.OJEK_MAX_KM + 1e-9]
            offset = int(round(C.OJEK_WAIT_MIN + (float(np.median(ac3.ride_min)) if len(ac3) else 0.0)))
            groups = {u: g for u, g in ac.groupby("uid")}
            su = np.array(sorted(groups), dtype=np.int64)
            sg = snapped(tn, [f"s|{u}" for u in su], stops.lon.values[su], stops.lat.values[su])
            s_ok = np.array([int(x[2:]) for x in sg.id.values], dtype=np.int64)
            req_s = task(tn, dest, hour, offset)
            for u, (R, Wk) in zip(s_ok, with_walk(tn, req_s, wreq, list(sg.geometry.values), pool)):
                g = groups[int(u)]
                from_stop(best, np.r_[transit_part(R, Wk), np.inf], int(u), g.t.values.astype(np.int64),
                          g.ride_min.values.astype(np.float64), g.km.values.astype(np.float64),
                          d_col, L["e_off"], e_col, e_ride, e_km, e_uid)
            out = pd.DataFrame({"trip_id": th.trip_id, "hour": hour, "ww_min": ww})
            for nm, _, _ in sc:
                out = pd.concat([out, choose(ww, best, nm).add_prefix(f"{nm}_")], axis=1)
            out.to_parquet(part, index=False)
            log["hours"][hour] = {"trips": len(th), "home_points": len(o), "destinations": len(dest),
                                  "stop_origins": int(len(s_ok)), "stop_window_offset_min": offset,
                                  "seconds_home": round(t_a), "seconds_total": round(time.time() - t0)}
            C.log(f"{name} {hour}:00: {len(th)} trips, {len(s_ok)} stop origins, {len(dest)} destinations, "
                  f"offset {offset} min, {time.time() - t0:.0f} s")
    res = pd.concat([pd.read_parquet(p) for p in sorted(parts_dir.glob("h*.parquet"))], ignore_index=True)
    res.to_parquet(C.A3_WORK / f"pt_{name}.parquet", index=False)
    C.write_json(C.A3_WORK / f"pt_{name}_log.json", {**log, "computed_utc": C.utc_now()})
    C.log(f"pt_{name}: {len(res)} trips; with a time (main): {int(res.main_pt_min.notna().sum())}")


def offset_check(sample_per_hour: int = 150, seed: int = 20261201) -> None:
    """On tj_rail: transit medians from a sample of stops with the stop window starting 5 minutes earlier and later
    than the offset used; reported, not used."""
    configure()
    tn = network("tj_rail")
    trips = pd.read_parquet(C.A3_WORK / "trips_a.parquet")
    legs = pd.read_parquet(C.A3_WORK / "ojek_legs.parquet")
    stops = pd.read_parquet(C.A3_WORK / "ojek_stops.parquet")
    rng = np.random.default_rng(seed)
    out = {}
    with ThreadPoolExecutor(max_workers=THREADS) as pool:
        for hour in sorted(int(h) for h in trips.hour.unique()):
            th = trips[trips.hour == hour].reset_index(drop=True)
            lg = legs[legs.trip_id.isin(th.trip_id) & (legs.end == "o") & (legs.km <= C.OJEK_MAX_KM + 1e-9)]
            offset = int(round(C.OJEK_WAIT_MIN + float(np.median(lg.ride_min))))
            su = rng.choice(np.unique(lg.uid.values), size=min(sample_per_hour, lg.uid.nunique()), replace=False)
            dest = snapped(tn, "d|" + th.trip_id, th.d_lon.values, th.d_lat.values)
            sg = snapped(tn, [f"s|{u}" for u in su], stops.lon.values[su], stops.lat.values[su])
            mats = {}
            for off in (offset - 5, offset, offset + 5):
                mats[off] = origins_matrix(tn, task(tn, dest, hour, off), list(sg.geometry), pool)
            base = mats[offset]
            out[hour] = {"offset": offset, "stops": int(len(sg))}
            for off in (offset - 5, offset + 5):
                both = np.isfinite(base) & np.isfinite(mats[off])
                diff = np.abs(mats[off][both] - base[both])
                out[hour][f"start_{off - offset:+d}_min"] = {
                    "median_abs_change_min": float(np.median(diff)) if diff.size else None,
                    "p90_abs_change_min": float(np.percentile(diff, 90)) if diff.size else None,
                    "share_reachable_changed_pct": round(100 * float((np.isfinite(base) != np.isfinite(mats[off])).mean()), 3)}
            C.log(f"offset check {hour}:00", out[hour])
    C.write_json(C.A3_WORK / "offset_check.json", {"what": offset_check.__doc__, "hours": out, "computed_utc": C.utc_now()})


if __name__ == "__main__":
    arg = sys.argv[1]
    if arg == "offset_check":
        offset_check()
    else:
        run_network(arg)
