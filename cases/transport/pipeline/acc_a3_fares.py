"""A3: the one-way cost of each trip's chosen way (for M-C), with the ojek's fare at each end that uses one.

    python3 -I acc_a3_fares.py      # data/acc/a3/fares.parquet

For every network and scenario of acc_a3_pt.py, the trip's chosen way (WW, OW, WO or OO) and stops give the two points
its bus or train part runs between: the home point or the stop the ojek reached, and the work point or the stop the
ojek leaves from. The earlier runs' fare router (acc_fares.Net: the least expected-time itinerary on the same timetables,
leaving at hh:30, with the Bodetabek buses' feed where the network has them) gives that part's legs; A1's rules price
them (acc_measures.fare_of_legs), and a Bodetabek bus charges its own fare at each boarding. A part that starts or ends
at an ojek's stop may not be walked whole (the trip rides a bus or train, as in acc_a3_pt.py); where the router still
finds only a walk (through stops; its walking is simpler than R5's), the fare is unknown and the trip is counted and
left out of the cost comparisons, as the earlier runs did with trips the router could not connect.
Ojek (A3; KP 667/2022, zone II, before app fees), at each end that uses one, over the ride's road length: the low end,
scored, Rp 10,200 for the first 4 km and Rp 2,550 a km beyond; the high end, beside it, Rp 11,200 and Rp 2,800.
A trip the router cannot connect has no fare (counted, and left out of the cost comparisons, as before).
"""
from __future__ import annotations

import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import acc_common as C  # noqa: E402

NET_FEED = {"tj_rail": None, "buses20": "main", "buses10": "f10", "buses30": "f30", "buses_fast": "fast",
            "buses_slow": "slow"}
NO_RIDE = "no ride found by the fare router"     # it walks where R5 found a bus or train faster: fare unknown


def ojek_fare(km, end: int) -> np.ndarray:
    """One ride's fare, KP 667/2022 zone II: the first 4 km at the minimum, then per km (end 0 low, 1 high)."""
    km = np.asarray(km, dtype=float)
    return np.where(np.isfinite(km), C.OJEK["first_4km"][end] + np.maximum(0.0, km - 4.0) * C.OJEK["per_km"][end],
                    0.0)


def bus_fares(feed_variant: str) -> dict:
    import acc_stops as S
    from acc_a3_buses import bus_gtfs_path, fare_rp
    r = S.read_gtfs(bus_gtfs_path(feed_variant))["routes"]
    return {rid: fare_rp(desc) for rid, desc in zip(r.route_id, r.route_desc)}


def main() -> None:
    import acc_fares as F
    import acc_measures as M
    import acc_stops as S
    from acc_a3_buses import bus_gtfs_path
    from acc_a3_pt import SCENARIOS
    tj = S.read_gtfs(C.TJ_GTFS)["routes"]
    mikro = set(tj[tj.route_desc == "Mikrotrans"].route_id)
    royal = set(tj[tj.route_desc == "Royaltrans"].route_id)
    names = M.rail_stop_names()
    trips = pd.read_parquet(C.A3_WORK / "trips_a.parquet").set_index("trip_id")
    stops = pd.read_parquet(C.A3_WORK / "ojek_stops.parquet")
    legs = pd.read_parquet(C.A3_WORK / "ojek_legs.parquet").set_index(["trip_id", "end", "uid"]).km
    nets, cache, rows = {}, {}, []
    for net, fv in NET_FEED.items():
        p = C.A3_WORK / f"pt_{net}.parquet"
        if not p.exists():
            C.log(f"no pt_{net}.parquet: skipped")
            continue
        pt = pd.read_parquet(p)
        feeds = (C.TJ_GTFS, C.RAIL_GTFS) + ((bus_gtfs_path(fv),) if fv else ())
        bf = bus_fares(fv) if fv else None
        t0 = time.time()
        variants = [(sc[0], f"{sc[0]}_") for sc in SCENARIOS[net]] + [("walk_only", None)]
        for scen, pre in variants:
            for r in pt.itertuples(index=False):
                tr = trips.loc[r.trip_id]
                if pre is None:                                   # walking at both ends only (A2's way in)
                    how, so, sd = ("ww" if np.isfinite(r.ww_min) else ""), -1, -1
                else:
                    how, so, sd = getattr(r, pre + "how"), int(getattr(r, pre + "stop_o")), int(getattr(r, pre + "stop_d"))
                if not how:
                    rows.append((net, scen, r.trip_id, "", np.nan, "", False, np.nan, np.nan))
                    continue
                a = (tr.o_lon, tr.o_lat) if so < 0 else (stops.lon.iat[so], stops.lat.iat[so])
                b = (tr.d_lon, tr.d_lat) if sd < 0 else (stops.lon.iat[sd], stops.lat.iat[sd])
                key = (fv, int(tr.hour), a, b, how == "ww")
                if key not in cache:
                    if (fv, int(tr.hour)) not in nets:
                        nets[(fv, int(tr.hour))] = F.Net(int(tr.hour), feeds=feeds)
                    n = nets[(fv, int(tr.hour))]
                    res = n.route(a, d=b, walk_direct=(how == "ww"))
                    mins, lg = res[n.T]
                    cache[key] = F.fare_rows(n, lg, mikro, royal, names, bus_fares=bf)
                    if how != "ww" and cache[key][1] == "walk":       # the router walks where R5 rides: no fare
                        cache[key] = (np.nan, NO_RIDE, False)
                f, sysd, roy = cache[key]
                km_o = float(legs.get((r.trip_id, "o", so), np.nan)) if so >= 0 else np.nan
                km_d = float(legs.get((r.trip_id, "d", sd), np.nan)) if sd >= 0 else np.nan
                rows.append((net, scen, r.trip_id, how, f, sysd, roy, km_o, km_d))
            C.log(f"fares {net} {scen}: {len(pt)} trips, {len(cache)} itineraries so far, {time.time() - t0:.0f} s")
    fa = pd.DataFrame(rows, columns=["network", "scenario", "trip_id", "how", "pt_fare_rp", "systems", "royaltrans",
                                     "ojek_km_o", "ojek_km_d"])
    for end, lab in ((C.OJEK_FARE_SCORED, "low"), (C.OJEK_FARE_BESIDE, "high")):
        fa[f"ojek_rp_{lab}"] = ojek_fare(fa.ojek_km_o, end) + ojek_fare(fa.ojek_km_d, end)
        fa[f"oneway_rp_{lab}"] = fa.pt_fare_rp + fa[f"ojek_rp_{lab}"]
    fa.to_parquet(C.A3_WORK / "fares.parquet", index=False)
    C.log("fares written:", fa.groupby(["network", "scenario"]).pt_fare_rp.apply(lambda s: int(s.notna().sum())).to_dict())


if __name__ == "__main__":
    main()
