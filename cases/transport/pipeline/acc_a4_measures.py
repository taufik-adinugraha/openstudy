"""A4's fourth run: M-B (a), M-C and M-E again; T-5, T-6 and T-9; W-4 and W-5; the cases A4 reports beside them.

    python3 -I acc_a4_measures.py

Writes only into data/checks/fourth-run-2026-12-03/. Every formula is the third run's (acc_a3_measures.py), unchanged: A4
changes only how each trip is made by public transport (acc_a4_pt.py) and so its time and cost. Reported beside the
result, not judged: the value of an hour at half and at twice the wage; the fastest way whatever it costs, which must
give the third run's main case again; and walking at both ends.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import acc_a3_measures as A3  # noqa: E402
import acc_common as C  # noqa: E402
import acc_measures as M  # noqa: E402

NOTE = ("A4 (3 Dec 2026): the fourth run, after the first three failed T-5 and T-6. An ojek ride counts as its fare in "
        "minutes (fare / the home city's minimum wage per hour) as well as its time; everything else is A3's. The earlier "
        "runs are in data/checks/first-run-2026-10-22/, second-run-2026-10-28/ and third-run-2026-12-01/.")
OUT = C.A4_CHECKS
KEEP = {"T-5": ("status", "value", "difference_points", "largest_gap_points"), "T-6": ("status", "value", "difference_points"),
        "W-4": ("share_pct", "wording"), "W-5": ("share_pct", "wording")}


def main() -> None:
    now = C.utc_now()
    OUT.mkdir(parents=True, exist_ok=True)
    roads = A3.load_roads()
    pt = pd.read_parquet(C.A4_WORK / "pt_buses20.parquet").set_index("trip_id")
    fa = pd.read_parquet(C.A4_WORK / "fares.parquet")

    def case(scen):
        t = pt["ww_min"] if scen == "walk_only" else pt[f"{scen}_pt_min"]
        f = fa[(fa.network == "buses20") & (fa.scenario == scen)].set_index("trip_id")["oneway_rp_low"]
        return A3.with_pt(roads, t, f)

    d = case("main")
    res, jc = A3.score(d), A3.jam_cost(roads)
    w = d.weight.values
    how = pt["main_how"].reindex(d.trip_id).fillna("").values
    others = {s: A3.score(case(s)) for s in ("half", "twice", "fastest", "walk_only")}
    beside = {s: {**{k: {x: r[k][x] for x in xs} for k, xs in KEEP.items()},
                  "route_found_pct_weighted": r["route_found_pct_weighted"]} for s, r in others.items()}
    third = {k: json.loads((C.A3_CHECKS / f"{k}.json").read_text()) for k in ("T-5", "T-6", "T-9", "W")}
    a3pt = pd.read_parquet(C.A3_WORK / "pt_buses20.parquet").set_index("trip_id").reindex(pt.index)
    same = np.isfinite(a3pt.main_pt_min.values) == np.isfinite(pt.fastest_pt_min.values)
    both = np.isfinite(a3pt.main_pt_min.values) & np.isfinite(pt.fastest_pt_min.values)
    diff = np.abs(a3pt.main_pt_min.values - pt.fastest_pt_min.values)[both]
    repro = {"what": "The fastest way whatever it costs (A3's rule) made again by A4's code, against the third run",
             "trips_with_a_route_differ": int((~same).sum()),
             "abs_difference_min": {"median": float(np.median(diff)), "p99": float(np.percentile(diff, 99)), "max": float(diff.max())},
             "T-5": {"again": others["fastest"]["T-5"]["value"], "third_run": third["T-5"]["value"]},
             "T-6": {"again": others["fastest"]["T-6"]["value"], "third_run": third["T-6"]["value"]},
             "W-4": {"again": others["fastest"]["W-4"]["share_pct"], "third_run": third["W"]["W-4"]["share_pct"]},
             "W-5": {"again": others["fastest"]["W-5"]["share_pct"], "third_run": third["W"]["W-5"]["share_pct"]}}
    earlier = {}
    for lab, folder in (("first_run", "first-run-2026-10-22"), ("second_run", "second-run-2026-10-28"), ("third_run", C.A3_RUN)):
        earlier[lab] = {k: json.loads((C.CHECKS / folder / f"{k}.json").read_text())["value"] for k in ("T-5", "T-6", "T-9")}
    inp = third["T-5"]["inputs"]
    base = {"amendment": NOTE, "inputs": inp, "computed_utc": now, "notes": __doc__}
    for k, r, mark in (("T-5", res["T-5"], third["T-5"]["pass_mark"]), ("T-6", res["T-6"], third["T-6"]["pass_mark"]),
                       ("T-9", jc["T-9"], jc["T-9"]["pass_mark"])):
        C.write_json(OUT / f"{k}.json", {"id": k, **r, **base, "ci": None, "pass_mark": mark,
                                         "earlier_runs_value": {n: v[k] for n, v in earlier.items()}})
    fm = fa[(fa.network == "buses20") & (fa.scenario == "main")].set_index("trip_id").reindex(d.trip_id)
    ok = d.pt_ok.values & d.fare_ok.values
    C.write_json(OUT / "M-B.json", {"id": "M-B", **base, "trips": int(len(d)),
                                    "public_transport_route_found_pct_weighted": res["route_found_pct_weighted"],
                                    "how_trips_are_made_pct_weighted": {h: round(M.wshare(how == h, w), 2) for h in ("ww", "ow", "wo", "oo")},
                                    "ratio_pt_over_motorbike_shares_pct": res["W-4"]["ratio_shares_pct"],
                                    "by_home_area_pt_within_1_5x_pct": res["W-4"]["by_home_area_pct"]})
    C.write_json(OUT / "M-C.json", {"id": "M-C", **base,
                                    "daily_cost_rp_weighted_median_pt": M.wquant(d.pt_daily[ok], d.weight[ok], [0.5])["p50"] if ok.any() else None,
                                    "trips_paying_an_ojek_pct_weighted": round(M.wshare(fm.ojek_rp_low.fillna(0).values > 0, w), 2)})
    C.write_json(OUT / "M-E.json", {"id": "M-E", **base, **jc["M-E"]})
    C.write_json(OUT / "W.json", {**base, "W-4": {**res["W-4"], "t5_status": res["T-5"]["status"]},
                                  "W-5": {**res["W-5"], "t6_status": res["T-6"]["status"]}})
    C.write_json(OUT / "sensitivities.json", {"what": "A4's 'reported beside the result, not judged'", "cases": beside, "computed_utc": now})
    C.write_json(OUT / "reproduction_check.json", {**repro, "computed_utc": now})
    C.log("A4: T-5", res["T-5"]["status"], "T-6", res["T-6"]["status"], "T-9", jc["T-9"]["status"],
          "W-4", res["W-4"]["share_pct"], "W-5", res["W-5"]["share_pct"])


if __name__ == "__main__":
    main()
