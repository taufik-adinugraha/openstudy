"""Synthetic tests of amendment A3's code (the third run): the Bodetabek bus routes, the ojek legs, how a trip combines
walking, an ojek and public transport, the fares, and R5 on a made-up street grid. Every place, stop, time and fare
here is made up; no input of the case is read (the BPS tables are replaced where a measure needs them).

    cd cases/transport/pipeline && ~/venvs/acc/bin/python -m pytest -q -p no:cacheprovider tests/test_acc_a3.py
"""
import csv
import io
import itertools
import os
import sys
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import acc_common as C  # noqa: E402
import acc_a3_buses as B  # noqa: E402
import acc_a3_ojek as O  # noqa: E402
import acc_a3_pt as P  # noqa: E402
import acc_a3_fares as F  # noqa: E402
import acc_a3_prep as PR  # noqa: E402
import acc_measures as M  # noqa: E402

LON0, LAT0 = 106.80, -6.20
DLAT = 1 / 111320.0                                   # one metre north
DLON = 1 / (111320.0 * np.cos(np.radians(LAT0)))     # one metre east


def ll(x_m, y_m):
    return [LON0 + x_m * DLON, LAT0 + y_m * DLAT]


def way(nodes, coords_m, highway="primary", oneway=0):
    return {"nodes": list(nodes), "coords": [ll(*c) for c in coords_m], "highway": highway, "oneway": oneway}


def stop(name, x, y, kind="stop_position", role="", osm=None):
    lon, lat = ll(x, y)
    return {"name": name, "kind": kind, "role": role, "osm": osm or f"x{name}", "lon": lon, "lat": lat}


# ── buses: stops, paths ───────────────────────────────────────────────────────────────────────────────────────────
def test_service_stops_terminals_first_and_last_and_pairs_merged():
    stops = [stop("Start", 0, 0, role="platform_entry_only"), stop("End", 3000, 0, role="platform_exit_only"),
             stop("A plat", 1000, 20, kind="platform"), stop("A", 1010, 0), stop("B", 2000, 0)]
    out = B.service_stops(stops)
    assert [s["name"] for s in out] == ["Start", "A", "B", "End"]     # the platform and its stop position are one
    assert out[1]["kind"] == "stop_position" and out[1]["merged"] == 2


def test_assemble_path_turns_reversed_ways_and_bridges_a_break():
    ways = [way([1, 2], [(0, 0), (1000, 0)]),
            way([3, 2], [(2000, 0), (1000, 0)]),                         # listed against the direction of travel
            way([4, 5], [(2030, 0), (3000, 0)])]                         # a 30 m mapping break before it
    p = B.assemble_path(ways)
    assert p["cum_m"][-1] == pytest.approx(3000, abs=2)
    assert len(p["gaps_m"]) == 1 and p["gaps_m"][0] == pytest.approx(30, abs=1)
    assert p["coords"][0] == pytest.approx(ll(0, 0)) and p["coords"][-1] == pytest.approx(ll(3000, 0))


def test_chain_stops_on_a_round_trip_take_the_outbound_passes_in_order():
    # out along y=0 to x=3000, back along y=40: every stop is passed twice; the service runs out then back
    ways = [way([1, 2, 3, 4], [(0, 0), (1000, 0), (2000, 0), (3000, 0)]),
            way([4, 5], [(3000, 0), (3000, 40)]),
            way([5, 6, 7, 8], [(3000, 40), (2000, 40), (1000, 40), (0, 40)])]
    chain = B.assemble_path(ways)
    stops = B.service_stops([stop("S0", 0, 5), stop("S1", 1000, 5), stop("S2", 2000, 30), stop("S3", 3000, 0)])
    path, out = B.chain_stops(chain, stops)
    assert [s["name"] for s in out] == ["S0", "S1", "S2", "S3"]
    assert [round(s["along_m"]) for s in out] == pytest.approx([0, 1000, 2000, 3000], abs=2)
    assert path["cum_m"][-1] == pytest.approx(3000, abs=2) and path["dropped_stops"] == []


def test_match_in_order_skips_a_stop_listed_out_of_place():
    cands = [[(0.0, 5.0)], [(2000.0, 4.0)], [(1000.0, 3.0)], [(3000.0, 2.0)]]   # the third stop lies before the second
    got = B.match_in_order(cands)
    assert sorted(got) in ([0, 1, 3], [0, 2, 3])
    alongs = [got[k][0] for k in sorted(got)]
    assert alongs == sorted(alongs)


def test_ways_listed_out_of_order_use_the_terminal_rule_and_order_stops_along_the_path():
    ways = [way([1, 2], [(0, 0), (1000, 0)]), way([3, 4], [(2000, 0), (3000, 0)]), way([2, 3], [(1000, 0), (2000, 0)])]
    stops = [stop("T0", 0, 0, role="platform_entry_only", osm="n1"), stop("T1", 3000, 0, role="platform_exit_only", osm="n4"),
             stop("Late", 2500, 10), stop("Early", 500, 10)]
    path, out = B.route_geometry({"ways": ways, "stops": stops})
    assert path["rule"].startswith("ways out of order")
    assert [s["name"] for s in out] == ["T0", "Early", "Late", "T1"]
    assert path["cum_m"][-1] == pytest.approx(3000, abs=2) and path["reordered"]


def test_a_route_without_mapped_stops_gets_one_every_500_m_and_one_at_its_end():
    ways = [way([1, 2], [(0, 0), (1700, 0)])]
    path, out = B.route_geometry({"ways": ways, "stops": [stop("not a stop", 10, 10, kind="")]})
    assert [round(s["along_m"]) for s in out] == [0, 500, 1000, 1500, 1700]
    assert {s["source"] for s in out} == {"every_500m"}


def test_running_speed_is_refused_without_a_rule_and_is_the_owners_14_7_kmh():
    path = B.assemble_path([way([1, 2], [(0, 0), (3000, 0)])])
    with pytest.raises(SystemExit):
        B.running_minutes(path, np.array([0.0, 3000.0]), None, 7)
    assert C.BUS_RUNNING_SPEED == {"rule": "kmh", "kmh": 14.7}           # the plan's note of 1 Dec 2026
    assert C.BUS_RUNNING_SPEED_BOUNDS["fast"] == {"rule": "dt7"}
    m = B.running_minutes(path, np.array([0.0, 1500.0, 3000.0]), {"rule": "kmh", "kmh": 18.0}, 7)
    assert m == pytest.approx([0.0, 5.0, 10.0], abs=0.05)
    assert 40 / (163 / 60) == pytest.approx(14.7, abs=0.05)              # 40 km both ways in 163 minutes


def test_the_low_bound_runs_over_the_straight_lines_from_stop_to_stop():
    # the path bends (3 km of road), the two stops are 2 km apart in a straight line
    path = B.assemble_path([way([1, 2, 3], [(0, 0), (1500, 1118), (2000, 0)])])
    stop_xy = np.array([[0.0, 0.0], [2000.0, 0.0]])
    m = B.running_minutes(path, np.array([0.0, path["cum_m"][-1]]), {"rule": "kmh_stop_to_stop", "kmh": 12.0}, 7,
                          stop_xy=stop_xy)
    assert m == pytest.approx([0.0, 10.0], abs=0.01)                      # 2 km at 12 km/h, not the 3.1 km of road


def _tj_feed(tmp_path):
    """Made-up TransJakarta feed: a BRT trip, a Mikrotrans trip and three mixed-traffic trips, one only after 09:00."""
    rows = {
        "routes.txt": [["route_id", "route_desc"], ["b", "BRT"], ["m", "Mikrotrans"], ["i", "Angkutan Umum Integrasi"],
                       ["j", "Transjabodetabek"], ["k", "Rusun"]],
        "trips.txt": [["route_id", "service_id", "trip_id"], ["b", "W", "tb"], ["m", "W", "tm"], ["i", "W", "ti"],
                      ["j", "W", "tj"], ["k", "W", "tk"]],
        "calendar.txt": [["service_id", "monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday",
                          "start_date", "end_date"], ["W", "1", "1", "1", "1", "1", "1", "1", "20250101", "20271231"]],
        "stops.txt": [["stop_id", "stop_lat", "stop_lon"]] + [[f"s{x}", f"{ll(x * 1000, 0)[1]:.7f}", f"{ll(x * 1000, 0)[0]:.7f}"]
                                                               for x in range(4)],
        "frequencies.txt": [["trip_id", "start_time", "end_time", "headway_secs", "exact_times"],
                            ["tb", "05:00:00", "22:00:00", "300", "0"], ["tm", "05:00:00", "22:00:00", "360", "0"],
                            ["ti", "05:00:00", "22:00:00", "600", "0"], ["tj", "05:00:00", "22:00:00", "900", "0"],
                            ["tk", "09:00:00", "22:00:00", "1200", "0"]],
    }
    # 3 km of stops: BRT 30 km/h, Mikrotrans 6, integrated 10, Transjabodetabek 12, Rusun 9 (km/h)
    st = [["trip_id", "arrival_time", "departure_time", "stop_id", "stop_sequence"]]
    for tid, kmh in (("tb", 30), ("tm", 6), ("ti", 10), ("tj", 12), ("tk", 9)):
        for x in range(4):
            sec = int(round(x / kmh * 3600))
            t = f"05:{sec // 60:02d}:{sec % 60:02d}"
            st.append([tid, t, t, f"s{x}", str(x + 1)])
    rows["stop_times.txt"] = st
    f = tmp_path / "tj.zip"
    with zipfile.ZipFile(f, "w") as z:
        for name, r in rows.items():
            buf = io.StringIO()
            csv.writer(buf, lineterminator="\n").writerows(r)
            z.writestr(name, buf.getvalue())
    return f


def test_transjakarta_mixed_traffic_median_leaves_out_busway_and_minibuses(tmp_path):
    import datetime as dt
    got = B.tj_mixed_traffic_speed(_tj_feed(tmp_path), dt.date(2026, 9, 30))
    assert got["trips"] == 3 and set(got["trips_by_type"]) == {"Angkutan Umum Integrasi", "Transjabodetabek", "Rusun"}
    assert got["median_kmh"] == pytest.approx(10.0, abs=0.05)             # of 10, 12 and 9 km/h
    assert got["by_hour"][7]["median_kmh"] == pytest.approx(11.0, abs=0.05)   # before 09:00 only 10 and 12 run
    assert got["differs_by_hour"] is True


def test_dt7_rule_uses_the_hours_car_speed_by_road_class_and_area():
    path = B.assemble_path([way([1, 2], [(0, 0), (2000, 0)], highway="primary"),
                            way([2, 3], [(2000, 0), (4000, 0)], highway="motorway")])
    speeds = {7: (40.0, 50.0, 20.0, 25.0)}
    m = B.running_minutes(path, np.array([0.0, 2000.0, 4000.0]), {"rule": "dt7"}, 7, speeds=speeds,
                          in_city=np.array([True] * (len(path["seg_m"]))))
    assert m == pytest.approx([0.0, 6.0, 9.0], abs=0.05)       # 2 km at 20 km/h, then 2 km at 40 km/h


def _gtfs_rows(z, name):
    return list(csv.DictReader(io.StringIO(z.read(name).decode())))


def test_bus_feed_frequencies_hours_and_fares(tmp_path):
    def rel(rid, service, ref):
        return {"id": rid, "service": service, "ref": ref, "name": f"{service} {ref}", "version": 1,
                "overpass_length_m": 3000.0, "ways": [way([1, 2], [(0, 0), (3000, 0)])],
                "stops": [stop("a", 0, 0), stop("b", 1500, 0), stop("c", 3000, 0)]}
    routes = B.build_routes({"relations": [rel(1, "Trans Wibawa Mukti", "1"), rel(2, "Trans Tangerang", "K1")]})
    for assumed, out in ((20, "main"), (10, "f10"), (30, "f30")):
        f = tmp_path / f"{out}.zip"
        B.write_gtfs(routes, assumed, {"rule": "kmh", "kmh": 15.0}, f)
        with zipfile.ZipFile(f) as z:
            fq = _gtfs_rows(z, "frequencies.txt")
            route_of = {t["trip_id"]: t["route_id"] for t in _gtfs_rows(z, "trips.txt")}
            hw = {route_of[r["trip_id"]]: int(r["headway_secs"]) // 60 for r in fq}
            assert hw["a3bus_trans_wibawa_mukti_1_1"] == 12              # its published 12 minutes, in every variant
            assert hw["a3bus_trans_tangerang_k1_2"] == assumed           # the assumed 20 (10, 30 in the sensitivities)
            assert {(r["start_time"], r["end_time"]) for r in fq} == {("04:00:00", "22:00:00")}
            st = [s for s in _gtfs_rows(z, "stop_times.txt") if route_of[s["trip_id"]] == "a3bus_trans_tangerang_k1_2"]
            assert [s["arrival_time"] for s in st] == ["04:00:00", "04:06:00", "04:12:00"]   # 1.5 km a 6 min at 15 km/h
    assert B.fare_rp("Trans Tangerang") == 2000 and B.fare_rp("BisKita Trans Pakuan") == 4000
    assert B.fare_rp("Trans Depok") == C.TJ_FARE and B.fare_rp("Trans Wibawa Mukti") == C.TJ_FARE


def test_the_kabupaten_bogor_bus_frequency_reaches_no_route():
    services = set(C.BUS_RELATIONS.values())
    assert services == set(C.BUS_SERVICES)
    assert all(B.headway_min(s, C.BUS_HEADWAY_ASSUMED_MIN) in (12, 20) for s in services)
    assert C.KAB_BOGOR_EBUS_HEADWAY_MIN not in {B.headway_min(s, 20) for s in services}


# ── the ojek legs ─────────────────────────────────────────────────────────────────────────────────────────────────
def _graph(edges, n):
    import scipy.sparse as sp
    u, v, t, L = (np.array(x) for x in zip(*edges))
    return (sp.csr_matrix((t.astype(float), (u, v)), shape=(n, n)), sp.csr_matrix((L.astype(float), (u, v)), shape=(n, n)),
            sp.csr_matrix((t.astype(float), (v, u)), shape=(n, n)), sp.csr_matrix((L.astype(float), (v, u)), shape=(n, n)))


def test_ride_length_is_the_length_of_the_fastest_path_not_the_shortest():
    # 0 -> 1 -> 3: 1,000 m + 1,000 m but slow (10 min); 0 -> 2 -> 3: 1,500 m + 1,500 m and fast (6 min)
    G, L, Gr, Lr = _graph([(0, 1, 5, 1000), (1, 3, 5, 1000), (0, 2, 3, 1500), (2, 3, 3, 1500)], 4)
    k, t, m = O.legs_for(G, L, 0, 60.0, np.array([3]), 5000.0)
    assert t[0] == pytest.approx(6.0) and m[0] == pytest.approx(3000.0)
    k, t, m = O.legs_for(G, L, 0, 60.0, np.array([3]), 2999.0)      # the fastest ride is over the limit: no leg
    assert len(k) == 0


def test_rides_to_and_from_a_stop_follow_one_way_streets():
    # a one-way street 0 -> 1 (1 km); going back 1 -> 0 needs a 4 km loop
    G, L, Gr, Lr = _graph([(0, 1, 2, 1000), (1, 2, 4, 2000), (2, 0, 4, 2000)], 3)
    k, t, m = O.legs_for(G, L, 0, 60.0, np.array([1]), 5000.0)       # home 0 -> stop 1
    assert m[0] == pytest.approx(1000.0)
    k, t, m = O.legs_for(Gr, Lr, 0, 60.0, np.array([1]), 5000.0)     # stop 1 -> work 0 (reversed search)
    assert m[0] == pytest.approx(4000.0) and t[0] == pytest.approx(8.0)
    k, t, m = O.legs_for(Gr, Lr, 0, 60.0, np.array([1]), C.OJEK_MAX_KM * 1000)
    assert len(k) == 0                                               # 4 km by road: beyond A3's 3 km


# ── combining walk, ojek and public transport ─────────────────────────────────────────────────────────────────────
def test_seg_min_and_expand_match_brute_force():
    rng = np.random.default_rng(3)
    off = np.r_[0, np.cumsum(rng.integers(0, 4, 12))]
    rows = np.array([1, 4, 7, 9])
    pos, seg = P.expand(off, rows)
    assert list(pos) == [p for r in rows for p in range(off[r], off[r + 1])]
    vals = rng.normal(size=len(pos))
    vals[::3] = np.inf
    m, a = P.seg_min(vals, seg, len(rows))
    for j in range(len(rows)):
        v = vals[seg == j]
        if np.isfinite(v).any():
            assert m[j] == v.min() and vals[a[j]] == v.min()
        else:
            assert m[j] == np.inf and a[j] == -1


def test_transit_part_keeps_only_times_faster_than_walking():
    R = np.array([10.0, 12.0, 30.0, np.nan, 8.0])
    W = np.array([np.nan, 12.0, 25.0, 5.0, 19.0])
    assert list(P.transit_part(R, W)) == [10.0, np.inf, np.inf, np.inf, 8.0]


def test_the_combination_equals_brute_force_over_every_way_and_stop():
    rng = np.random.default_rng(20261201)
    nt, ns = 6, 5                                      # trips; stops (uids 0..4)
    sc = [("main", 3.0, 5), ("ride5km", 5.0, 5), ("wait2", 3.0, 2), ("wait10", 3.0, 10)]
    ww = rng.uniform(40, 120, nt)
    ww[0] = np.nan
    acc = {(t, s): (rng.uniform(2, 12), rng.uniform(0.5, 5)) for t in range(nt) for s in range(ns) if rng.random() < .7}
    egr = {(t, s): (rng.uniform(2, 12), rng.uniform(0.5, 5)) for t in range(nt) for s in range(ns) if rng.random() < .7}
    T_home = rng.uniform(20, 100, (nt, ns))           # home -> stop s' (transit part)
    T_stop_d = rng.uniform(20, 100, (ns, nt))         # stop s -> trip t's work point
    T_ss = rng.uniform(15, 90, (ns, ns))              # stop -> stop
    for M_ in (T_home, T_stop_d, T_ss):
        M_[rng.random(M_.shape) < .2] = np.inf
    # the layout used by the code: destination columns = trips' work points, then stops
    d_col = np.arange(nt)
    eg = sorted(egr)
    e_off = np.r_[0, np.cumsum(np.bincount([t for t, _ in eg], minlength=nt))]
    e_col = np.array([nt + s for _, s in eg])
    e_ride = np.array([egr[k][0] for k in eg])
    e_km = np.array([egr[k][1] for k in eg])
    e_uid = np.array([s for _, s in eg])
    best = P.Best(nt, sc)
    for t in range(nt):
        P.from_home(best, np.r_[np.full(nt, np.inf), T_home[t], np.inf], t, e_off, e_col, e_ride, e_km, e_uid)
    for s in range(ns):
        ts = np.array([t for t in range(nt) if (t, s) in acc])
        if len(ts):
            row = np.r_[T_stop_d[s], T_ss[s], np.inf]
            P.from_stop(best, row, s, ts, np.array([acc[(t, s)][0] for t in ts]), np.array([acc[(t, s)][1] for t in ts]),
                        d_col, e_off, e_col, e_ride, e_km, e_uid)
    for name, lim, w in sc:
        got = P.choose(ww, best, name)
        for t in range(nt):
            opts = [(ww[t] if np.isfinite(ww[t]) else np.inf, "ww")]
            opts += [(w + acc[(t, s)][0] + T_stop_d[s, t], "ow") for s in range(ns) if (t, s) in acc and acc[(t, s)][1] <= lim]
            opts += [(T_home[t, s2] + w + egr[(t, s2)][0], "wo") for s2 in range(ns) if (t, s2) in egr and egr[(t, s2)][1] <= lim]
            opts += [(w + acc[(t, s)][0] + T_ss[s, s2] + w + egr[(t, s2)][0], "oo")
                     for s, s2 in itertools.product(range(ns), range(ns))
                     if (t, s) in acc and (t, s2) in egr and acc[(t, s)][1] <= lim and egr[(t, s2)][1] <= lim]
            v, how = min(opts, key=lambda x: x[0])
            if np.isfinite(v):
                assert got.pt_min.iat[t] == pytest.approx(v) and got.how.iat[t] == how
            else:
                assert np.isnan(got.pt_min.iat[t]) and got.how.iat[t] == ""



def test_a_stop_whose_trips_have_no_stop_near_work_still_offers_ow_and_no_oo():
    # 1 Dec 2026: the third run's first hour crashed here, because no egress stop left `pos` empty
    sc = [("main", 3.0, 5)]
    nt = 3
    d_col = np.arange(nt)
    e_off = np.zeros(nt + 1, dtype=np.int64)            # no trip has a stop near its work point
    empty_f, empty_i = np.zeros(0), np.zeros(0, dtype=np.int64)
    best = P.Best(nt, sc)
    row = np.r_[np.array([30.0, np.inf, 50.0]), np.inf]
    P.from_stop(best, row, 7, np.array([0, 1, 2]), np.array([4.0, 4.0, 6.0]), np.array([1.0, 1.0, 4.0]),
                d_col, e_off, empty_i, empty_f, empty_f, empty_i)
    got = P.choose(np.array([np.nan, 90.0, np.nan]), best, "main")
    assert got.pt_min.iat[0] == pytest.approx(5 + 4 + 30) and got.how.iat[0] == "ow" and got.stop_o.iat[0] == 7
    assert got.pt_min.iat[1] == pytest.approx(90.0) and got.how.iat[1] == "ww"
    assert np.isnan(got.pt_min.iat[2]) and got.how.iat[2] == ""   # its ride is longer than the 3 km limit
    assert (best.s2["main"] == -1).all() and np.isinf(best.v[("main", "oo")]).all()

# ── fares ─────────────────────────────────────────────────────────────────────────────────────────────────────────
def _legs(rows):
    return pd.DataFrame([{"transport_mode": "TRANSIT", "route_id": r, "departure_time": pd.Timestamp(f"2026-09-30 {t}"),
                          "distance": km * 1000, "start_stop_id": "x", "end_stop_id": "y"} for r, t, km in rows])


def test_a_bodetabek_bus_pays_its_fare_at_each_boarding_outside_the_jaklingko_cap():
    legs = _legs([("tj1", "07:10", 5), ("a3bus_trans_tangerang_k1_1", "07:30", 4), ("tj2", "07:50", 3)])
    f, systems, _ = M.fare_of_legs(legs, set(), set(), {}, bus_fares={"a3bus_trans_tangerang_k1_1": 2000})
    assert f == C.TJ_FARE + 2000 and systems == "transjakarta+bodetabek_bus+transjakarta"
    with pytest.raises(ValueError):
        M.fare_of_legs(legs, set(), set(), {})
    no_bus = _legs([("tj1", "07:10", 5)])
    assert M.fare_of_legs(no_bus, set(), set(), {})[0] == C.TJ_FARE       # the earlier runs' rule, unchanged


def test_ojek_fare_band_kp_667():
    assert list(F.ojek_fare([2.9, 4.0, 5.0, np.nan], 0)) == pytest.approx([10200, 10200, 12750, 0])
    assert list(F.ojek_fare([2.9, 5.0], 1)) == pytest.approx([11200, 14000])


# ── the run's checks against the second run's records ─────────────────────────────────────────────────────────────
def test_trip_draw_check_flags_any_changed_share():
    rec = {"distance_fit": {"X": {"drawn_pct": {"<10": 30.0}, "fitted_pct": {"<10": 31.0}, "bps_pct": {"<10": 30.5}}},
           "hour_shares": {"7": 0.5, "8": 0.5}}
    same = {"X": {"drawn_pct": {"<10": 30.0}, "fitted_pct": {"<10": 31.0}, "bps_pct": {"<10": 30.5}}}
    assert PR.compare_trip_meta(same, {"7": 0.5, "8": 0.5}, rec) == []
    moved = {"X": {"drawn_pct": {"<10": 30.01}, "fitted_pct": {"<10": 31.0}, "bps_pct": {"<10": 30.5}}}
    assert PR.compare_trip_meta(moved, {"7": 0.5, "8": 0.5}, rec)
    assert PR.compare_trip_meta(same, {"7": 0.6, "8": 0.4}, rec)


def test_scores_use_the_earlier_runs_formulas(monkeypatch):
    import acc_a3_measures as AM
    t20 = {"Jabodetabek": {"<30": 20, "30-59": 40, "60-89": 20, "90-119": 10, "120+": 10, "total": 100}}
    t35 = {"Jabodetabek": {"<5000": 10, "5000-9999": 10, "10000-14999": 20, "15000-24999": 30, "25000+": 30, "total": 100}}
    monkeypatch.setattr(C, "komuter_rows", lambda n: {20: t20, 35: t35}[n])
    monkeypatch.setattr(M, "mode_weights", lambda: pd.DataFrame({"home": ["H"], "w_mb": [0.5], "w_car": [0.25],
                                                                 "w_pt": [0.25]}))
    d = pd.DataFrame({"trip_id": ["a", "b", "c", "d"], "home": "H", "weight": [1.0, 1.0, 1.0, 1.0],
                      "mb_min": [20.0, 40.0, 70.0, 100.0], "car_min": [25.0, 45.0, 75.0, 130.0],
                      "pt_min": [25.0, 90.0, np.nan, 140.0], "fare_rp": [5000.0, 20000.0, np.nan, 3500.0],
                      "mb_daily": [12000.0, 15000.0, 20000.0, 30000.0], "car_daily": [30000.0] * 4,
                      "mb_hour_km": [10.0] * 4, "car_hour_km": [10.0] * 4, "car_hour_toll_rp": [0.0] * 4})
    d["pt_ok"] = d.pt_min.notna()
    d["fare_ok"] = d.fare_rp.notna()
    d["pt_daily"] = 2 * d.fare_rp
    d["ratio"] = d.pt_min / d.mb_min
    s = AM.score(d)
    assert s["W-4"]["share_pct"] == pytest.approx(50.0)               # a (25 <= 30) and d (140 <= 150); c has no route
    assert s["W-5"]["share_pct"] == pytest.approx(50.0)               # a, d cheaper; b dearer; c (no route) not cheap
    assert s["route_found_pct_weighted"] == pytest.approx(75.0)
    # T-5: weights 0.5 mb, 0.25 car, 0.25 pt per trip; c's pt weight dropped
    tt = [(20, .5), (40, .5), (70, .5), (100, .5), (25, .25), (45, .25), (75, .25), (130, .25), (25, .25), (90, .25), (140, .25)]
    tot = sum(w for _, w in tt)
    assert s["T-5"]["value"]["<30"] == pytest.approx(round(100 * (.5 + .25 + .25) / tot, 2))
    assert s["T-5"]["public_transport_weight_dropped_pct"] == pytest.approx(round(100 * .25 / 4, 2))


# ── R5 on a made-up grid (needs the JDK) ──────────────────────────────────────────────────────────────────────────
JAVA_HOME = "/opt/homebrew/opt/openjdk@21/libexec/openjdk.jdk/Contents/Home"


def _grid(dirpath, n=11, step=200.0, headway_s=600):
    import osmium
    from osmium.osm.mutable import Node, Way
    pbf = str(dirpath / "grid.osm.pbf")
    w = osmium.SimpleWriter(pbf, overwrite=True)
    nid = lambda i, j: 1 + i * n + j  # noqa: E731
    for i in range(n):
        for j in range(n):
            w.add_node(Node(id=nid(i, j), location=tuple(ll(j * step, i * step)), tags={}, version=1))
    k = 1
    for i in range(n):
        w.add_way(Way(id=k, nodes=[nid(i, j) for j in range(n)], tags={"highway": "residential"}, version=1))
        k += 1
    for j in range(n):
        w.add_way(Way(id=k, nodes=[nid(i, j) for i in range(n)], tags={"highway": "residential"}, version=1))
        k += 1
    w.close()
    mid = n // 2
    stops = [(f"s{j}", *ll(j * step, mid * step)) for j in range(0, n, 2)]
    files = {"agency.txt": [["agency_id", "agency_name", "agency_url", "agency_timezone"],
                            ["a", "A", "https://example.invalid", "Asia/Jakarta"]],
             "stops.txt": [["stop_id", "stop_name", "stop_lat", "stop_lon"]] + [[s, s, f"{la:.7f}", f"{lo:.7f}"]
                                                                                for s, lo, la in stops],
             "routes.txt": [["route_id", "agency_id", "route_short_name", "route_long_name", "route_type"],
                            ["r1", "a", "1", "line", "3"]],
             "trips.txt": [["route_id", "service_id", "trip_id", "direction_id"], ["r1", "D", "t1", "0"]],
             "stop_times.txt": [["trip_id", "arrival_time", "departure_time", "stop_id", "stop_sequence"]]
             + [["t1", f"06:{2 * q:02d}:00", f"06:{2 * q:02d}:00", s, str(q + 1)] for q, (s, _, _) in enumerate(stops)],
             "frequencies.txt": [["trip_id", "start_time", "end_time", "headway_secs", "exact_times"],
                                 ["t1", "06:00:00", "10:00:00", str(headway_s), "1"]],
             "calendar.txt": [["service_id", "monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday",
                               "start_date", "end_date"], ["D", "1", "1", "1", "1", "1", "1", "1", "20250101", "20271231"]]}
    gtfs = str(dirpath / "bus.zip")
    with zipfile.ZipFile(gtfs, "w") as z:
        for name, rows in files.items():
            buf = io.StringIO()
            csv.writer(buf, lineterminator="\n").writerows(rows)
            z.writestr(name, buf.getvalue())
    return pbf, gtfs


@pytest.mark.skipif(not Path(JAVA_HOME).exists(), reason="no JDK 21")
def test_r5_threads_walk_rows_and_transit_part_on_a_made_up_grid(tmp_path):
    os.environ["JAVA_HOME"] = JAVA_HOME
    os.environ["XDG_CACHE_HOME"] = str(C.A3_WORK / "cache")
    sys.argv += ["--max-memory", "1G", "--temporary-directory", str(tmp_path)]
    import datetime as dt
    from concurrent.futures import ThreadPoolExecutor
    import r5py
    pbf, gtfs = _grid(tmp_path)
    tn = r5py.TransportNetwork(pbf, [gtfs])
    rng = np.random.default_rng(7)
    xy = rng.uniform(0, 2000, (25, 2))
    lon = [ll(x, y)[0] for x, y in xy]
    lat = [ll(x, y)[1] for x, y in xy]
    pts = P.snapped(tn, [f"p{i}" for i in range(25)], lon, lat)
    req, wreq = P.task(tn, pts, 7, 0), P.walk_task(tn, pts)
    with ThreadPoolExecutor(4) as pool:
        pairs = list(P.with_walk(tn, req, wreq, list(pts.geometry), pool))
    R = np.vstack([r for r, _ in pairs])
    W = np.vstack([w for _, w in pairs])
    seq = np.vstack([P.one_origin(tn, req, p) for p in pts.geometry])
    ttm = pd.DataFrame(r5py.TravelTimeMatrix(
        tn, origins=pts, destinations=pts.assign(id="d" + pts.id), departure=dt.datetime(2026, 9, 30, 7, 0),
        departure_time_window=dt.timedelta(minutes=60), transport_modes=[r5py.TransportMode.TRANSIT,
                                                                           r5py.TransportMode.WALK],
        max_time=dt.timedelta(minutes=240), max_time_walking=dt.timedelta(minutes=18), speed_walking=4.8))
    T = ttm.pivot(index="from_id", columns="to_id", values="travel_time").loc[pts.id, "d" + pts.id].to_numpy(float)
    # R5 draws its schedules at random on every run (even two plain r5py runs differ), so: the same places reached,
    # and medians within one headway (10 min) of r5py's own matrix and of a run without threads
    for other in (seq, T):
        assert np.array_equal(np.isfinite(R), np.isfinite(other))
        both = np.isfinite(R) & np.isfinite(other)
        assert np.abs(R[both] - other[both]).max() <= 10 and np.median(np.abs(R[both] - other[both])) <= 1
    walkable = np.isfinite(W)
    assert (R[walkable] <= W[walkable] + 1e-9).all()                 # R5's time already includes that walk
    assert np.nanmax(W) <= C.MAX_WALK_MIN + 1
    Tp = P.transit_part(R, W)
    assert np.isinf(Tp[walkable & (R >= W)]).all()
    assert (Tp[~walkable & np.isfinite(R)] == R[~walkable & np.isfinite(R)]).all()
