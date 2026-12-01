"""A3's third run, step 1: A2's trips, the road graph and the road routes again, on the laptop, in data/acc/a3/.

    python3 -I acc_a3_prep.py cells    # WorldPop and GHS-BUILT-S cells (acc_inputs.py)        -> data/acc/a3/cells_*.parquet
    python3 -I acc_a3_prep.py trips    # A2's 6,700 trips (acc_trips.draw_a2, seed 20261028)   -> data/acc/a3/trips_a.parquet
    python3 -I acc_a3_prep.py roads    # road graph and motorbike/car routes (acc_roads.py)   -> data/acc/a3/roads_a.parquet

A3: "Nothing else changes: A2's 6,700 trips and their hours, road speeds and k = 1.25 ...". The second run's own
intermediate files stayed on the research VM, which this run may not use, so they are made again here from the same
archived inputs by the same code, and checked against what the second run recorded:
  - trips: every home city's drawn distance-band shares and the hour shares must equal data/acc/trips_meta.json (the
    second run's record, to its two decimals); otherwise this step stops.
  - roads: the toll lengths and per-km rates must equal data/acc/roads_meta.json (the second run's record).
Nothing in data/acc/ itself is written: the page reads two of its files (trips_meta.json, stops_summary.json).
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import acc_common as C  # noqa: E402

SECOND_RUN_TRIPS_META = C.WORK / "trips_meta.json"
SECOND_RUN_ROADS_META = C.WORK / "roads_meta.json"


def redirect() -> None:
    """Point the shared helpers' working folder at data/acc/a3/ (they read C.WORK when called)."""
    C.A3_WORK.mkdir(parents=True, exist_ok=True)
    C.WORK = C.A3_WORK


def cells() -> None:
    redirect()
    import acc_inputs
    acc_inputs.OUT = C.A3_WORK
    acc_inputs.main()
    old = json.loads((C.DATA / "acc" / "areas.json").read_text())
    new = json.loads((C.A3_WORK / "areas.json").read_text())
    if old["inputs"] != new["inputs"]:
        raise SystemExit(f"cells differ from the earlier runs' areas.json: {old['inputs']} vs {new['inputs']}")
    C.log("cells match the earlier runs' areas.json:", new["inputs"])


def compare_trip_meta(fit: dict, hour_shares: dict, recorded: dict) -> list:
    """Differences between a fresh draw's band and hour shares and the second run's record ([] when identical)."""
    diffs = []
    for city, rec in recorded["distance_fit"].items():
        got = fit.get(city, {})
        for key in ("drawn_pct", "fitted_pct", "bps_pct"):
            if key in rec and rec[key] != got.get(key):
                diffs.append((city, key, rec[key], got.get(key)))
    if recorded["hour_shares"] != hour_shares:
        diffs.append(("all", "hour_shares", recorded["hour_shares"], hour_shares))
    return diffs


def trips() -> None:
    import pandas as pd
    import acc_trips
    redirect()
    t2 = C.komuter_rows(2)
    pairs = [(h, w, float(t2[h][w])) for h in C.CITIES13 for w in C.CITIES13
             if h != w and float(t2[h][w]) >= C.PAIR_MIN_COMMUTERS]
    pop = pd.read_parquet(C.A3_WORK / "cells_worldpop.parquet")
    jobs = pd.read_parquet(C.A3_WORK / "cells_nres.parquet")
    pop["city"] = pop.city_id.map(C.ID_CITY)
    jobs["city"] = jobs.city_id.map(C.ID_CITY)
    a, fit = acc_trips.draw_a2(pairs, pop, jobs, C.komuter_rows(15), C.komuter_rows(19))
    hour_shares = {str(h): round(float((a.hour == h).mean()), 4) for h in sorted(a.hour.unique())}
    recorded = json.loads(SECOND_RUN_TRIPS_META.read_text())
    diffs = compare_trip_meta(fit, hour_shares, recorded)
    if len(a) != recorded["trips"] or len(pairs) != recorded["pairs"] or diffs:
        raise SystemExit(f"the trips differ from the second run's: {len(a)} trips, {len(pairs)} pairs; {diffs[:5]}")
    a.to_parquet(C.A3_WORK / "trips_a.parquet", index=False)
    C.write_json(C.A3_WORK / "trips_check.json", {
        "what": "A2's trips drawn again for A3; band and hour shares checked against the second run's trips_meta.json",
        "trips": len(a), "pairs": len(pairs), "identical_shares": True, "seed": C.A2_SEED, "computed_utc": C.utc_now()})
    C.log(f"A2's {len(a)} trips drawn again; every band and hour share equals the second run's record")


def roads() -> None:
    redirect()
    import acc_roads
    acc_roads.GRAPH = C.A3_WORK / "roads_graph.npz"
    if not acc_roads.GRAPH.exists():
        acc_roads.build()
        old = json.loads(SECOND_RUN_ROADS_META.read_text())
        new = json.loads((C.A3_WORK / "roads_meta.json").read_text())
        keys = ("toll_road_km_one_direction", "closed_rp_per_km", "open_rp_per_entry", "tangerang_merak_span_km")
        diff = {k: (old[k], new[k]) for k in keys if old[k] != new[k]}
        if diff:
            raise SystemExit(f"the road graph differs from the second run's roads_meta.json: {diff}")
        C.log("road graph matches the second run's roads_meta.json")
    acc_roads.route_a()


if __name__ == "__main__":
    {"cells": cells, "trips": trips, "roads": roads}[sys.argv[1]]()
