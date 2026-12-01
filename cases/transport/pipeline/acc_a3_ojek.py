"""A3: the ojek ride between a trip's ends and the stops an ojek may reach.

    python3 -I acc_a3_ojek.py      # data/acc/a3/ojek_stops.parquet and data/acc/a3/ojek_legs.parquet

Stops an ojek may reach (A3): "rail stations (KRL, MRT, LRT Jakarta, LRT Jabodebek, the airport train) and the
TransJakarta and Transjabodetabek stops in the timetable used". Here: every station of the D-T4 rail timetable (it has no
airport train: that line was never encoded, so its stations count only where they are KRL stations too) and every stop
of TransJakarta's feed of 27 July 2026 served on the service day by any of its routes (TransJakarta's own,
Transjabodetabek, Royaltrans, Mikrotrans and the rest). Not the stops of the four Bodetabek services: A3 does not list
them (a commuter can still walk to them, or transfer to them).

Ride (A3): "the motorbike's road time at the trip's hour (D-T7's speeds, k = 1.25)", on the motorbike's road graph
(acc_roads.py: no toll roads; the car speed of each road's class and area at that hour, x 1.25), along the fastest path
from the trip's home point to the stop (home end) or from the stop to the work point (work end). Its length is that
path's length; A3's limit is 3 km by road (5 km in the sensitivity). Points snap to the motorbike graph's largest
strongly connected part, as for the motorbike trips. Rides up to 5 km are kept here; the 3 km limit and the wait
(5 minutes, 2 and 10 in the sensitivities) are applied when the results are combined (acc_a3_pt.py).
"""
from __future__ import annotations

import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import acc_common as C  # noqa: E402

KEEP_KM = C.OJEK_MAX_KM_SENS


def eligible_stops() -> pd.DataFrame:
    """Rail stations and TransJakarta stops served on the service day, one row each (uid = row number)."""
    import acc_stops as S
    rows = []
    tj = S.read_gtfs(C.TJ_GTFS)
    act = S.active_services(tj, C.SERVICE_DATE)
    served = set(tj["stop_times"].merge(tj["trips"][tj["trips"].service_id.isin(act)][["trip_id"]], on="trip_id").stop_id)
    st = tj["stops"][tj["stops"].stop_id.isin(served)]
    rows.append(pd.DataFrame({"stop_id": st.stop_id.values, "system": "transjakarta", "name": st.stop_name.values,
                              "lon": st.stop_lon.astype(float).values, "lat": st.stop_lat.astype(float).values}))
    rail = S.read_gtfs(C.RAIL_GTFS)["stops"]
    rows.append(pd.DataFrame({"stop_id": rail.stop_id.values, "system": "rail", "name": rail.stop_name.values,
                              "lon": rail.stop_lon.astype(float).values, "lat": rail.stop_lat.astype(float).values}))
    out = pd.concat(rows, ignore_index=True)
    out.insert(0, "uid", np.arange(len(out), dtype=np.int32))
    return out


class MotorbikeRoads:
    """The motorbike graph of acc_roads.py with its hour-by-hour edge times (minutes at the car speed; / k later)."""

    def __init__(self, z):
        import scipy.sparse as sp
        from pyproj import Transformer
        from scipy.spatial import cKDTree
        self.sp = sp
        self.u, self.v = z["mb_u"].astype(np.int64), z["mb_v"].astype(np.int64)
        self.lenb = z["mb_len"].astype(np.float64)
        self.length = self.lenb.sum(1)
        self.n = len(z["node_lon"])
        lscc = np.nonzero(z["mb_lscc"])[0]
        t = Transformer.from_crs(4326, C.UTM, always_xy=True)
        x, y = t.transform(z["node_lon"][lscc], z["node_lat"][lscc])
        self.lscc, self.tree, self.to_utm = lscc, cKDTree(np.column_stack([x, y])), t
        self.Lf = sp.csr_matrix((self.length, (self.u, self.v)), shape=(self.n, self.n))
        self.Lr = sp.csr_matrix((self.length, (self.v, self.u)), shape=(self.n, self.n))

    def snap(self, lon, lat):
        x, y = self.to_utm.transform(np.asarray(lon), np.asarray(lat))
        d, i = self.tree.query(np.column_stack([x, y]))
        return self.lscc[i], d

    def hour_graphs(self, sp4):
        from acc_roads import edge_minutes
        w = edge_minutes(self.lenb, sp4, "mb")
        return (self.sp.csr_matrix((w, (self.u, self.v)), shape=(self.n, self.n)),
                self.sp.csr_matrix((w, (self.v, self.u)), shape=(self.n, self.n)))


def tree_lengths(dist: np.ndarray, pred: np.ndarray, L) -> tuple:
    """Lengths (m) of the fastest paths in a shortest-path tree, for the nodes it reached: (nodes, metres).

    L holds the edge lengths in the orientation of the graph that was searched (its tree edges run pred -> node)."""
    reached = np.flatnonzero(np.isfinite(dist))
    loc = np.full(len(dist), -1, dtype=np.int64)
    loc[reached] = np.arange(len(reached))
    p = pred[reached].astype(np.int64)
    has = p >= 0
    val = np.zeros(len(reached))
    if has.any():
        val[has] = np.asarray(L[p[has], reached[has]]).ravel()
    par = np.where(has, loc[np.where(has, p, 0)], -1)
    s = val.copy()
    while True:                                          # pointer jumping up to the source
        m = par >= 0
        if not m.any():
            break
        s2 = s.copy()
        s2[m] += s[par[m]]
        par2 = par.copy()
        par2[m] = par[par[m]]
        s, par = s2, par2
    return reached, s


def legs_for(G, L, src: int, limit_min: float, stop_node: np.ndarray, keep_m: float):
    """One-to-many (or many-to-one on the reversed graph): stops within keep_m along the fastest path."""
    from scipy.sparse.csgraph import dijkstra
    dist, pred = dijkstra(G, directed=True, indices=src, limit=limit_min, return_predecessors=True)
    reached, metres = tree_lengths(dist, pred, L)
    m_of = np.full(len(dist), np.inf)
    m_of[reached] = metres
    t = dist[stop_node]
    m = m_of[stop_node]
    ok = np.isfinite(t) & (m <= keep_m)
    return np.flatnonzero(ok), t[ok], m[ok]


def main() -> None:
    from acc_roads import speeds_kmh
    t0 = time.time()
    stops = eligible_stops()
    stops.to_parquet(C.A3_WORK / "ojek_stops.parquet", index=False)
    trips = pd.read_parquet(C.A3_WORK / "trips_a.parquet")
    z = np.load(C.A3_WORK / "roads_graph.npz")
    R = MotorbikeRoads(z)
    s_node, s_snap = R.snap(stops.lon.values, stops.lat.values)
    o_node, _ = R.snap(trips.o_lon.values, trips.o_lat.values)
    d_node, _ = R.snap(trips.d_lon.values, trips.d_lat.values)
    sp = speeds_kmh()
    keep_m = KEEP_KM * 1000
    parts = []
    for hour in sorted(int(h) for h in trips.hour.unique()):
        Gf, Gr = R.hour_graphs(sp[hour])
        vmin = min(sp[hour][2], sp[hour][3])             # the motorbike graph has no motorways: other roads only
        limit = keep_m / (vmin * 1000 / 60) + 1.0         # a path of <= 5 km takes at most this long
        idx = np.flatnonzero(trips.hour.values == hour)
        t1 = time.time()
        for i in idx:
            for end, G, L, src in (("o", Gf, R.Lf, int(o_node[i])), ("d", Gr, R.Lr, int(d_node[i]))):
                k, tmin, metres = legs_for(G, L, src, limit, s_node, keep_m)
                if len(k):
                    parts.append(pd.DataFrame({"trip_id": trips.trip_id.iat[i], "end": end,
                                               "uid": stops.uid.values[k].astype(np.int32),
                                               "ride_min": (tmin / C.K_MOTORBIKE).astype(np.float32),
                                               "km": (metres / 1000).astype(np.float32)}))
        C.log(f"ojek legs {hour}:00: {len(idx)} trips in {time.time() - t1:.0f} s")
    legs = pd.concat(parts, ignore_index=True)
    legs.to_parquet(C.A3_WORK / "ojek_legs.parquet", index=False)
    within3 = legs[legs.km <= C.OJEK_MAX_KM]
    C.write_json(C.A3_WORK / "ojek_summary.json", {
        "eligible_stops": {"transjakarta": int((stops.system == "transjakarta").sum()),
                           "rail": int((stops.system == "rail").sum())},
        "stop_snap_m_median": round(float(np.median(s_snap)), 1),
        "legs_up_to_5km": int(len(legs)), "legs_up_to_3km": int(len(within3)),
        "trips_with_a_stop_within_3km": {"home_end": int(within3[within3.end == "o"].trip_id.nunique()),
                                         "work_end": int(within3[within3.end == "d"].trip_id.nunique())},
        "k": C.K_MOTORBIKE, "seconds": round(time.time() - t0), "computed_utc": C.utc_now()})
    C.log(f"ojek legs: {len(legs):,} up to 5 km, {len(within3):,} up to 3 km, {time.time() - t0:.0f} s")


if __name__ == "__main__":
    main()
