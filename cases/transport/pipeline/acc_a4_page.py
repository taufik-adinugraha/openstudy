"""The fourth run's figures in the shapes the page reads: the sensitivities of the plan's A1 that road times and prices
alone settle, the medians and the conditional shares, from the fourth run's saved trips.

    python3 -I acc_a4_page.py

Writes data/checks/fourth-run-2026-12-03/page.json. Nothing here is judged. Computed on 4 December 2026, after the fourth
run's result was seen; every formula is the second run's (acc_measures.py): the motorbike's speed k and the prices of
parking and fuel change, the way each trip is made does not.
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import acc_a3_measures as A3  # noqa: E402
import acc_common as C  # noqa: E402
import acc_measures as M  # noqa: E402


def main() -> None:
    roads = A3.load_roads()
    pt = pd.read_parquet(C.A4_WORK / "pt_buses20.parquet").set_index("trip_id")
    fa = pd.read_parquet(C.A4_WORK / "fares.parquet")
    fm = fa[(fa.network == "buses20") & (fa.scenario == "main")].set_index("trip_id")
    d = A3.with_pt(roads, pt["main_pt_min"], fm["oneway_rp_low"])
    w, pok = d.weight.values, d.pt_ok
    known, ok = ~(pok & ~d.fare_ok), pok & d.fare_ok

    def w5(where, **kw):
        mb, _ = M.daily_costs(d.mb_hour_km, d.car_hour_km, d.car_hour_toll_rp, **kw)
        return round(M.wshare((ok & (d.pt_daily <= mb))[where], d.weight[where]), 2)

    k = {f"k={x}": round(M.wshare(pok & (d.pt_min <= 1.5 * (d.mb_hour_inveh_min / x + 2 * C.END_MIN["motorbike"])), w), 2)
         for x in (1.0, 1.5)}
    cost = {"parking_low": dict(park_mb=5000), "parking_high": dict(park_mb=18000), "parking_free": dict(park_mb=0),
            "km_per_l_28": dict(kmpl_mb=28.0), "km_per_l_41.4": dict(kmpl_mb=41.4)}
    how = pt["main_how"].reindex(d.trip_id).fillna("").values
    q = [0.1, 0.25, 0.5, 0.75, 0.9]
    home_jak = d.home.isin(C.JAKARTA)
    out = {"what": __doc__, "computed_utc": C.utc_now(),
           "W4_quantiles_routable": M.wquant(d.ratio[pok], d.weight[pok], q),
           "W4_within_1_5x_of_routable_pct": round(M.wshare((d.pt_min <= 1.5 * d.mb_min)[pok], d.weight[pok]), 2),
           "W5_of_routable_with_fare_pct": w5(ok),
           "sensitivity_W4_pct": k, "sensitivity_W5_pct": {n: w5(known, **kw) for n, kw in cost.items()},
           "door_to_door_min_weighted_median": {"public_transport": M.wquant(d.pt_min[pok], d.weight[pok], [0.5])["p50"],
                                                "motorbike": M.wquant(d.mb_min, d.weight, [0.5])["p50"],
                                                "car": M.wquant(d.car_min, d.weight, [0.5])["p50"]},
           "daily_cost_pt_rp_weighted_median": M.wquant(d.pt_daily[ok], d.weight[ok], [0.5])["p50"],
           "fare_found_pct_of_routable": round(100 * float(ok.sum() / pok.sum()), 2),
           "route_found_pct_unweighted": round(100 * float(pok.mean()), 2),
           "an_ojek_of_routable_pct": round(M.wshare(np.isin(how, ["ow", "wo", "oo"])[pok.values], d.weight[pok]), 2),
           "no_route_by_home_area_pct": {"Jakarta": round(M.wshare(~pok[home_jak], d.weight[home_jak]), 2),
                                         "Bodetabek": round(M.wshare(~pok[~home_jak], d.weight[~home_jak]), 2)}}
    # the main case must give the fourth run's own W-4 and W-5 again
    import json
    W = json.loads((C.A4_CHECKS / "W.json").read_text())
    assert abs(w5(known) - W["W-5"]["share_pct"]) < 0.005, "W-5 is not the fourth run's"
    assert abs(round(M.wshare(pok & (d.pt_min <= 1.5 * d.mb_min), w), 2) - W["W-4"]["share_pct"]) < 0.005, "W-4 is not the fourth run's"
    C.write_json(C.A4_CHECKS / "page.json", out)
    print(json.dumps({x: out[x] for x in out if x != "what"}, indent=1))


if __name__ == "__main__":
    main()
