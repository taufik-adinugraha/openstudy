"""M-C fares: which systems a trip rides, and how far, so A1's fare rules can be applied.

    python3 -I acc_fares.py        # writes data/acc/fares_a.parquet and data/acc/fares_b.parquet

r5py gives the times (acc_pt.py). Its own itinerary planner was too slow on this machine (eight trips took over nine
minutes), so the legs that decide a fare come from a small router on the SAME two timetables (TransJakarta GTFS and
the September 2026 rail timetable) and the same service day:
  - a stop is boarded at the expected wait (half the headway in force at hh:30 of the trip's hour), rides run at the
    timetable's stop-to-stop times, alighting is free;
  - walking at 4.8 km/h, as the straight line x 1.3, to stops up to 1.44 km of walk at each end (the r5py limit of
    18 minutes), and between stops up to 500 m apart for a transfer; a trip walkable within the same limit is walked;
  - the itinerary is the one with the least expected door-to-door time.
Fares then follow A1 exactly as in acc_measures.fare_of_legs. A trip this router cannot connect has no fare (it is
counted, and left out of the cost comparisons).
"""
from __future__ import annotations

import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import acc_common as C  # noqa: E402
import acc_measures as M  # noqa: E402
import acc_stops as S  # noqa: E402

WALK_M_PER_MIN = C.WALK_KMH * 1000 / 60
DETOUR = 1.3
REACH_M = C.MAX_WALK_MIN * WALK_M_PER_MIN / DETOUR      # straight-line reach of an 18-minute walk
TRANSFER_M = 500.0


def secs(x):
    if not isinstance(x, str) or not x:
        return np.nan
    h, m, s = (int(v) for v in x.split(":"))
    return h * 3600 + m * 60 + s


class Net:
    def __init__(self, hour: int, feeds=(C.TJ_GTFS, C.RAIL_GTFS)):
        """feeds: the timetables routed on (A3 adds the Bodetabek buses' feed)."""
        import networkit as nk
        from pyproj import Transformer
        from scipy.spatial import cKDTree
        self.nk, self.hour = nk, hour
        minute = hour * 60 + 30
        stops, trips_rows = [], []
        for feed_path in feeds:
            g = S.read_gtfs(feed_path)
            act = S.active_services(g, C.SERVICE_DATE)
            tr = g["trips"][g["trips"].service_id.isin(act)][["trip_id", "route_id"]]
            fq = g["frequencies"]
            a = fq.start_time.map(secs) // 60
            b = fq.end_time.map(secs) // 60
            run = fq[(a <= minute) & (b > minute)]
            hw = run.groupby("trip_id").headway_secs.apply(lambda s: float(s.astype(float).min()))
            tr = tr[tr.trip_id.isin(hw.index)]
            st = g["stop_times"][g["stop_times"].trip_id.isin(tr.trip_id)].copy()
            st["seq"] = st.stop_sequence.astype(int)
            st["t"] = st.departure_time.map(secs).fillna(st.arrival_time.map(secs))
            stops.append(g["stops"][["stop_id", "stop_lat", "stop_lon"]])
            for tid, grp in st.sort_values(["trip_id", "seq"]).groupby("trip_id"):
                trips_rows.append((tid, tr.loc[tr.trip_id == tid, "route_id"].iat[0], float(hw[tid]),
                                   grp.stop_id.tolist(), grp.t.to_numpy(dtype=float)))
        stops = pd.concat(stops).drop_duplicates("stop_id").reset_index(drop=True)
        stops["lat"], stops["lon"] = stops.stop_lat.astype(float), stops.stop_lon.astype(float)
        self.stop_ix = {s: i for i, s in enumerate(stops.stop_id)}
        self.stops = stops
        t = Transformer.from_crs(4326, C.UTM, always_xy=True)
        self.to_utm = t
        sx, sy = t.transform(stops.lon.values, stops.lat.values)
        self.sxy = np.column_stack([sx, sy])
        self.tree = cKDTree(self.sxy)
        n_stop = len(stops)
        ps_trip, ps_stop, edges = [], [], []
        self.trip_route, self.trip_ids = [], []
        for ti, (tid, rid, hw, sids, tt) in enumerate(trips_rows):
            idx = [self.stop_ix[s] for s in sids]
            xy = self.sxy[idx]
            d = np.r_[0, np.cumsum(np.hypot(*np.diff(xy, axis=0).T))]
            known = np.isfinite(tt)
            if known.sum() >= 2:
                tt = np.interp(d, d[known], tt[known])
            else:
                tt = d / (20000 / 3600)
            base = n_stop + len(ps_trip)
            for j, si in enumerate(idx):
                ps_trip.append(ti)
                ps_stop.append(si)
                node = base + j
                if j < len(idx) - 1:
                    edges.append((si, node, hw / 2 / 60))                               # board
                    edges.append((node, node + 1, max(0.0, (tt[j + 1] - tt[j]) / 60)))  # ride
                if j > 0:
                    edges.append((node, si, 0.0))                                       # alight
            self.trip_route.append(rid)
            self.trip_ids.append(tid)
        pairs = self.tree.query_pairs(TRANSFER_M, output_type="ndarray")
        dd = np.hypot(*(self.sxy[pairs[:, 0]] - self.sxy[pairs[:, 1]]).T) * DETOUR / WALK_M_PER_MIN
        self.n_stop, self.n_ps = n_stop, len(ps_trip)
        self.ps_trip, self.ps_stop = np.array(ps_trip), np.array(ps_stop)
        n = n_stop + self.n_ps
        self.V, self.T = n, n + 1
        self.centre_nodes = []
        G = nk.Graph(n + 2 + 16, weighted=True, directed=True)
        for u, v, w in edges:
            G.addEdge(u, v, w)
        for (u, v), w in zip(pairs, dd):
            G.addEdge(int(u), int(v), float(w))
            G.addEdge(int(v), int(u), float(w))
        self.G = G
        C.log(f"fare router {hour}:00: {n_stop:,} stops, {len(trips_rows):,} running trips, {self.n_ps:,} trip-stops, "
              f"{G.numberOfEdges():,} edges")

    def near(self, lon, lat):
        x, y = self.to_utm.transform(lon, lat)
        idx = self.tree.query_ball_point([x, y], REACH_M)
        d = np.hypot(self.sxy[idx, 0] - x, self.sxy[idx, 1] - y) if idx else np.array([])
        return idx, d * DETOUR / WALK_M_PER_MIN, (x, y)

    def add_targets(self, lonlat: list) -> None:
        """Persistent egress to fixed targets (the finder's job centres)."""
        for k, (lon, lat) in enumerate(lonlat):
            node = self.T + 1 + k
            idx, w, _ = self.near(lon, lat)
            for i, ww in zip(idx, w):
                self.G.addEdge(int(i), node, float(ww))
            self.centre_nodes.append(node)

    def legs(self, path, dist) -> pd.DataFrame:
        rows, cur = [], None
        for node in path:
            if self.n_stop <= node < self.n_stop + self.n_ps:
                ti = int(self.ps_trip[node - self.n_stop])
                si = int(self.ps_stop[node - self.n_stop])
                if cur is not None and cur["ti"] == ti:
                    cur["stops"].append(si)
                else:
                    cur = {"ti": ti, "stops": [si], "t0": dist[node]}
                    rows.append(cur)
            else:
                cur = None
        out = []
        for r in rows:
            if len(r["stops"]) < 2:
                continue
            xy = self.sxy[r["stops"]]
            out.append({"transport_mode": "TRANSIT", "route_id": self.trip_route[r["ti"]],
                        "departure_time": pd.Timestamp(C.SERVICE_DATE) + pd.Timedelta(hours=self.hour, minutes=30 + r["t0"]),
                        "distance": float(np.hypot(*np.diff(xy, axis=0).T).sum()),
                        "start_stop_id": self.stops.stop_id.iat[r["stops"][0]],
                        "end_stop_id": self.stops.stop_id.iat[r["stops"][-1]]})
        return pd.DataFrame(out, columns=["transport_mode", "route_id", "departure_time", "distance",
                                          "start_stop_id", "end_stop_id"])

    def route(self, o, targets_fixed=False, d=None, walk_direct=True):
        """o, d: (lon, lat). Returns {target node: (minutes, legs)}. walk_direct=False: no walk-only itinerary (A3: a
        trip that takes an ojek rides a bus or train)."""
        nk = self.nk
        oi, ow, oxy = self.near(*o)
        added = [(self.V, int(i), float(w)) for i, w in zip(oi, ow)]
        tnodes = self.centre_nodes if targets_fixed else [self.T]
        if not targets_fixed:
            di, dw, dxy = self.near(*d)
            added += [(int(i), self.T, float(w)) for i, w in zip(di, dw)]
            direct = np.hypot(oxy[0] - dxy[0], oxy[1] - dxy[1]) * DETOUR
            if walk_direct and direct <= REACH_M * DETOUR:
                added.append((self.V, self.T, direct / WALK_M_PER_MIN))
        for u, v, w in added:
            self.G.addEdge(u, v, w)
        dj = nk.distance.Dijkstra(self.G, self.V, True, False)
        dj.run()
        dist = np.asarray(dj.getDistances())
        out = {}
        for t in tnodes:
            if dist[t] > 1e12:
                out[t] = (np.nan, None)
                continue
            path = [int(x) for x in dj.getPath(t)]
            out[t] = (float(dist[t]), self.legs(path, dist))
        for u, v, _ in added:
            self.G.removeEdge(u, v)
        return out


def fare_rows(net, legs, mikro, royal, names, bus_fares=None):
    if legs is None:
        return np.nan, "", False
    if legs.empty:
        return 0.0, "walk", False
    return M.fare_of_legs(legs, mikro, royal, names, bus_fares=bus_fares)


def main() -> None:
    tj = S.read_gtfs(C.TJ_GTFS)["routes"]
    mikro = set(tj[tj.route_desc == "Mikrotrans"].route_id)
    royal = set(tj[tj.route_desc == "Royaltrans"].route_id)
    names = M.rail_stop_names()
    a = pd.read_parquet(C.WORK / "trips_a.parquet")
    limit = int(__import__("os").environ.get("ACC_LIMIT", "0"))
    if limit:
        a = a.sample(limit, random_state=2)
    rows = []
    for hour in sorted(int(h) for h in a.hour.unique()):     # A2: Table 19's six hours
        net = Net(hour)
        t0 = time.time()
        sub = a[a.hour == hour]
        for r in sub.itertuples(index=False):
            res = net.route((r.o_lon, r.o_lat), d=(r.d_lon, r.d_lat))
            mins, legs = res[net.T]
            f, sysd, roy = fare_rows(net, legs, mikro, royal, names)
            rows.append((r.trip_id, f, sysd, roy, mins))
        C.log(f"fares (a) {hour}:00: {len(sub)} trips in {time.time() - t0:.0f} s")
    fa = pd.DataFrame(rows, columns=["trip_id", "fare_rp", "systems", "royaltrans", "router_min"])
    if limit:
        C.log("TEST fares:", fa.fare_rp.describe().round(0).to_dict())
        C.log(fa.systems.value_counts().head(12).to_dict())
        print(fa.head(15).to_string())
        return
    fa.to_parquet(C.WORK / "fares_a.parquet", index=False)

    nb = pd.read_parquet(C.WORK / "trips_b_origins.parquet")
    jc = pd.read_parquet(C.WORK / "job_centres.parquet")
    net = Net(C.FINDER_HOUR)
    net.add_targets(list(zip(jc.d_lon, jc.d_lat)))
    rows = []
    t0 = time.time()
    for r in nb.itertuples(index=False):
        res = net.route((r.o_lon, r.o_lat), targets_fixed=True)
        for c, node in zip(jc.centre, net.centre_nodes):
            mins, legs = res[node]
            f, sysd, roy = fare_rows(net, legs, mikro, royal, names)
            rows.append((r.adm4_pcode, c, C.FINDER_HOUR, f, sysd, roy, mins))
    C.log(f"fares (b): {len(nb)} origins x {len(jc)} centres in {time.time() - t0:.0f} s")
    fb = pd.DataFrame(rows, columns=["adm4_pcode", "centre", "hour", "fare_rp", "systems", "royaltrans", "router_min"])
    fb.to_parquet(C.WORK / "fares_b.parquet", index=False)
    C.log("fares written:", int(fa.fare_rp.notna().sum()), "of", len(fa), "(a);", int(fb.fare_rp.notna().sum()), "of",
          len(fb), "(b)")
    C.log("(a) systems:", fa.systems.value_counts().head(8).to_dict())


if __name__ == "__main__":
    main()
