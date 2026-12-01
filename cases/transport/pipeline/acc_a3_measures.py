"""A3's third run: M-B (a), M-C and M-E again; T-5, T-6 and T-9; W-4 and W-5; the sensitivities A3 lists.

    python3 -I acc_a3_measures.py

Writes only into data/checks/third-run-2026-12-01/ (beside first-run-2026-10-22/ and second-run-2026-10-28/; the
second run's files in data/checks/ and data/measurements/ are not touched): T-5.json, T-6.json, T-9.json, M-B.json,
M-C.json, M-E.json, W.json, sensitivities.json and reproduction_check.json.

Every formula is acc_measures.py's (the second run's), unchanged: door-to-door times (motorbike in-vehicle / 1.25 + 5 min
at each end; car + 10 min at each end); Table 27's mode weights; T-5's five time bands against BPS 2023 Table 20 (each
within 7 points); T-6's two cost shares against Table 35 (within 5 points); T-9 the yearly jam cost per commuter who
rides or drives (between Rp 2 and 10 million); W-4 the commuter-weighted share of trips on which public transport takes at
most 1.5 times the motorbike's time, W-5 the share on which its daily cost is at most the motorbike's, with the plan's
wordings. A3 changes only the public-transport time and cost of each trip (acc_a3_pt.py, acc_a3_fares.py): its daily
cost is twice the one-way fare plus, at each end that uses one, the ojek (the low end of KP 667/2022's band, scored).
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import acc_common as C  # noqa: E402
import acc_measures as M  # noqa: E402

A3_NOTE = ("A3 (1 Dec 2026): the third run, after the first two failed T-5 and T-6. An ojek ride to and from a stop at "
           "both ends of a trip (longest ride 3 km by road, 5-minute wait, KP 667/2022 zone II low end), and the four "
           "Bodetabek bus services OpenStreetMap maps. The earlier runs are in data/checks/first-run-2026-10-22/ and "
           "data/checks/second-run-2026-10-28/.")
OUT = C.A3_CHECKS


def load_roads() -> pd.DataFrame:
    a = pd.read_parquet(C.A3_WORK / "trips_a.parquet")
    rd = pd.read_parquet(C.A3_WORK / "roads_a.parquet")
    d = a.merge(rd, on="trip_id", how="left")
    d["mb_min"] = d.mb_hour_inveh_min / C.K_MOTORBIKE + 2 * C.END_MIN["motorbike"]
    d["car_min"] = d.car_hour_inveh_min + 2 * C.END_MIN["car"]
    d["mb_daily"], d["car_daily"] = M.daily_costs(d.mb_hour_km, d.car_hour_km, d.car_hour_toll_rp)
    return d


def with_pt(roads: pd.DataFrame, pt_min: pd.Series, oneway_rp: pd.Series) -> pd.DataFrame:
    """The trips with one way of making them by public transport: its time (min) and one-way cost (Rp)."""
    d = roads.copy()
    d["pt_min"] = pt_min.reindex(d.trip_id).values
    d["fare_rp"] = oneway_rp.reindex(d.trip_id).values
    d.loc[d.pt_min.isna(), "fare_rp"] = np.nan
    d["pt_ok"] = d.pt_min.notna()
    d["fare_ok"] = d.fare_rp.notna()
    d["pt_daily"] = 2 * d.fare_rp
    d["ratio"] = d.pt_min / d.mb_min
    return d


def score(d: pd.DataFrame) -> dict:
    """W-4, W-5, T-5 and T-6 exactly as acc_measures.main computes them."""
    w = d.weight.values
    comp = d.pt_ok & (d.pt_min <= 1.5 * d.mb_min)
    w4 = M.wshare(comp, w)
    known = ~(d.pt_ok & ~d.fare_ok)
    cheap = d.pt_ok & d.fare_ok & (d.pt_daily <= d.mb_daily)
    w5 = M.wshare(cheap[known], d.weight[known])
    mw = M.mode_weights()
    e = d.merge(mw[["home", "w_mb", "w_car", "w_pt"]], on="home", how="left")
    base = e.weight.values
    pt_ok = e.pt_ok.values
    tt = np.concatenate([e.mb_min.values, e.car_min.values, e.pt_min.values])
    tw = np.concatenate([base * e.w_mb.values, base * e.w_car.values, np.where(pt_ok, base * e.w_pt.values, 0.0)])
    ok = np.isfinite(tt) & (tw > 0)
    tt, tw = tt[ok], tw[ok]
    allw = (base * (e.w_mb + e.w_car + e.w_pt)).sum()
    t20 = C.komuter_rows(20)["Jabodetabek"]
    bps_t = {b: 100 * float(t20[b]) / float(t20["total"]) for b, _, _ in M.BANDS_T}
    mod_t = {b: 100 * float(tw[(tt >= lo) & (tt < hi)].sum() / tw.sum()) for b, lo, hi in M.BANDS_T}
    diff_t = {b: mod_t[b] - bps_t[b] for b in bps_t}
    fok = (e.pt_ok & e.fare_ok).values

    def cost_shares(mbv, carv):
        cc = np.concatenate([np.asarray(mbv, float), np.asarray(carv, float), e.pt_daily.values])
        cw = np.concatenate([base * e.w_mb.values, base * e.w_car.values, np.where(fok, base * e.w_pt.values, 0.0)])
        k = np.isfinite(cc) & (cw > 0)
        return cc[k], cw[k]
    cc, cw = cost_shares(e.mb_daily.values, e.car_daily.values)
    t35 = C.komuter_rows(35)["Jabodetabek"]
    bps_ge25 = 100 * float(t35["25000+"]) / float(t35["total"])
    bps_lt10 = 100 * (float(t35["<5000"]) + float(t35["5000-9999"])) / float(t35["total"])
    mod_ge25 = 100 * float(cw[cc >= 25000].sum() / cw.sum())
    mod_lt10 = 100 * float(cw[cc < 10000].sum() / cw.sum())
    bands_c = [("<5000", 0, 5000), ("5000-9999", 5000, 10000), ("10000-14999", 10000, 15000),
               ("15000-24999", 15000, 25000), ("25000+", 25000, 1e12)]

    def t6_variant(park_mb, park_car):
        mbv, carv = M.daily_costs(e.mb_hour_km, e.car_hour_km, e.car_hour_toll_rp, park_mb=park_mb, park_car=park_car)
        c2, w2 = cost_shares(mbv, carv)
        return {"share_ge_25000_pct": round(100 * float(w2[c2 >= 25000].sum() / w2.sum()), 2),
                "share_lt_10000_pct": round(100 * float(w2[c2 < 10000].sum() / w2.sum()), 2)}
    edges = [0, 1.0, 1.5, 2.0, 3.0, 1e9]
    hist = {f"{lo}-{hi if hi < 1e8 else 'inf'}": round(M.wshare(d.pt_ok & (d.ratio >= lo) & (d.ratio < hi), w), 2)
            for lo, hi in zip(edges[:-1], edges[1:])}
    hist["no public-transport route"] = round(M.wshare(~d.pt_ok, w), 2)
    home_jak = d.home.isin(C.JAKARTA)
    return {
        "W-4": {"share_pct": round(w4, 2), "wording": M.word(w4, "time"),
                "share_unweighted_pct": round(M.wshare(comp, np.ones(len(d))), 2),
                "ratio_shares_pct": hist,
                "ratio_quantiles_routable": ({k: round(v, 2) for k, v in M.wquant(d.ratio[d.pt_ok], d.weight[d.pt_ok],
                                                                                   [0.1, 0.25, 0.5, 0.75, 0.9]).items()}
                                             if d.pt_ok.any() else None),
                "by_home_area_pct": {"Jakarta": round(M.wshare(comp[home_jak], d.weight[home_jak]), 2),
                                     "Bodetabek": round(M.wshare(comp[~home_jak], d.weight[~home_jak]), 2)}},
        "W-5": {"share_pct": round(w5, 2), "wording": M.word(w5, "cost"),
                "share_unweighted_pct": round(M.wshare(cheap[known], np.ones(int(known.sum()))), 2),
                "trips_without_a_fare_left_out": int((~known).sum())},
        "T-5": {"status": "pass" if all(abs(v) <= 7.0 for v in diff_t.values()) else "fail",
                "value": {b: round(v, 2) for b, v in mod_t.items()},
                "bps_2023_table20_pct": {b: round(v, 2) for b, v in bps_t.items()},
                "difference_points": {b: round(v, 2) for b, v in diff_t.items()},
                "largest_gap_points": round(max(abs(v) for v in diff_t.values()), 2),
                "public_transport_weight_dropped_pct": round(100 * float((base * e.w_pt.values)[~pt_ok].sum() / allw), 2)},
        "T-6": {"status": "pass" if abs(mod_ge25 - bps_ge25) <= 5.0 and abs(mod_lt10 - bps_lt10) <= 5.0 else "fail",
                "value": {"share_ge_25000_pct": round(mod_ge25, 2), "share_lt_10000_pct": round(mod_lt10, 2)},
                "bps_2023_table35_pct": {"share_ge_25000_pct": round(bps_ge25, 2), "share_lt_10000_pct": round(bps_lt10, 2)},
                "difference_points": {"ge_25000": round(mod_ge25 - bps_ge25, 2), "lt_10000": round(mod_lt10 - bps_lt10, 2)},
                "bands_model_pct": {b: round(100 * float(cw[(cc >= lo) & (cc < hi)].sum() / cw.sum()), 2)
                                    for b, lo, hi in bands_c},
                "bands_bps_pct": {b: round(100 * float(t35[b]) / float(t35["total"]), 2) for b, _, _ in bands_c},
                "parking_variants_not_judged": {
                    "parking_low: Rp 5,000 motorbike, Rp 15,000 car": t6_variant(5000, 15000),
                    "parking_free: staff parking, zero": t6_variant(0, 0)},
                "public_transport_weight_dropped_pct": round(100 * float((base * e.w_pt.values)[~fok].sum() / allw), 2)},
        "route_found_pct_weighted": round(M.wshare(d.pt_ok, w), 2),
        "route_found_pct_unweighted": round(100 * float(d.pt_ok.mean()), 2),
    }


def jam_cost(d: pd.DataFrame) -> dict:
    """M-E and T-9, exactly as acc_measures.main (road times only; A3 does not change them)."""
    mw = M.mode_weights()
    e = d.merge(mw[["home", "w_mb", "w_car", "private_share_2023", "car_share_of_private"]], on="home", how="left")
    k = C.K_MOTORBIKE
    vot = e.home.map(C.WAGE_2026).values / C.HOURS_PER_MONTH
    t52 = {r["label"]: r for r in C.komuter(52)["rows"]}["Kendaraan Pribadi"]
    mids = {"<1m": 0.5e6, "1m-2m": 1.5e6, "2m-3m": 2.5e6, "3m-4m": 3.5e6, "4m-5m": 4.5e6, "5m+": 5.0e6}
    vot_income = sum(float(t52[b]) * m for b, m in mids.items()) / float(t52["total"]) / C.HOURS_PER_MONTH
    yr = C.WORK_DAYS * C.TRIPS_PER_DAY
    me = {}
    for mode in ("mb", "car"):
        kk = k if mode == "mb" else 1.0
        dh = (e[f"{mode}_hour_inveh_min"] - e[f"{mode}_ff_inveh_min"]).clip(lower=0) / kk / 60
        dwb = (e[f"{mode}_hour_inveh_min"] - C.WB_THRESHOLD * e[f"{mode}_ff_inveh_min"]).clip(lower=0) / kk / 60
        fuel = C.QUEUE_L_PER_H["motorbike" if mode == "mb" else "car"] * C.FUEL_RP_PER_L["pertalite"]
        me[mode] = {"delay_h": dh.values, "annual_min_wage": (dh * (vot + fuel) * yr).values,
                    "annual_time_only": (dh * vot * yr).values, "annual_income_band": (dh * (vot_income + fuel) * yr).values,
                    "annual_wb": (dwb * (vot + fuel) * yr).values}
    base = e.weight.values
    wmb, wcar = base * e.w_mb.values, base * e.w_car.values
    okm = np.isfinite(me["mb"]["annual_min_wage"]) & np.isfinite(me["car"]["annual_min_wage"])

    def per_driver(key):
        return float((wmb * me["mb"][key] + wcar * me["car"][key])[okm].sum() / (wmb + wcar)[okm].sum())
    t9 = per_driver("annual_min_wage")
    private = float(C.komuter_rows(27)["Jabodetabek"]["private"])
    return {"T-9": {"status": "pass" if 2e6 <= t9 <= 10e6 else "fail", "value": round(t9), "unit": "Rp a year, 2026 prices",
                    "pass_mark": "Between Rp 2 million and Rp 10 million a year, in 2026 prices",
                    "by_mode": {"motorbike": round(float(np.average(me["mb"]["annual_min_wage"][okm], weights=wmb[okm]))),
                                "car": round(float(np.average(me["car"]["annual_min_wage"][okm], weights=wcar[okm])))},
                    "time_only": round(per_driver("annual_time_only")),
                    "delay_hours_a_year": {"motorbike": round(float(np.average(me["mb"]["delay_h"][okm], weights=wmb[okm])) * yr, 1),
                                           "car": round(float(np.average(me["car"]["delay_h"][okm], weights=wcar[okm])) * yr, 1)}},
            "M-E": {"per_commuter_who_rides_or_drives_rp_a_year": {
                "minimum_wage": round(t9), "time_only_minimum_wage": round(per_driver("annual_time_only")),
                "income_band_variant": round(per_driver("annual_income_band")),
                "world_bank_style_beyond_1_25x": round(per_driver("annual_wb"))},
                "region_floor_rp_a_year": {key: round(per_driver(key) * private) for key in
                                           ("annual_min_wage", "annual_time_only", "annual_income_band", "annual_wb")}}}


def gained(base_ok: np.ndarray, new_ok: np.ndarray, w: np.ndarray) -> dict:
    """Trips with no bus or train route in the second run's set-up that have one now."""
    g = ~base_ok & new_ok
    return {"share_of_all_trips_pct_weighted": round(M.wshare(g, w), 2),
            "share_of_all_trips_pct_unweighted": round(100 * float(g.mean()), 2),
            "share_of_trips_without_a_route_before_pct_weighted": round(M.wshare(g[~base_ok], w[~base_ok]), 2),
            "lost": int((base_ok & ~new_ok).sum())}


def main() -> None:
    from acc_a3_pt import SCENARIOS
    now = C.utc_now()
    OUT.mkdir(parents=True, exist_ok=True)
    roads = load_roads()
    pts = {n: pd.read_parquet(C.A3_WORK / f"pt_{n}.parquet").set_index("trip_id") for n in SCENARIOS}
    fa = pd.read_parquet(C.A3_WORK / "fares.parquet")

    def fare(net, scen, col="oneway_rp_low"):
        f = fa[(fa.network == net) & (fa.scenario == scen)].set_index("trip_id")
        return f[col]

    def case(net, scen, col="oneway_rp_low"):
        pt = pts[net]["ww_min"] if scen == "walk_only" else pts[net][f"{scen}_pt_min"]
        return with_pt(roads, pt, fare(net, scen, col))

    main_d = case("buses20", "main")
    res = score(main_d)
    jc = jam_cost(roads)
    hw = pts["buses20"]["main_how"].reindex(main_d.trip_id).fillna("").values
    w = main_d.weight.values
    base_ok = pts["tj_rail"]["ww_min"].reindex(main_d.trip_id).notna().values
    new_ok = main_d.pt_ok.values
    walk_bus_ok = pts["buses20"]["ww_min"].reindex(main_d.trip_id).notna().values
    gain = gained(base_ok, new_ok, w)
    gain["of_which_pct_weighted"] = {
        "by the buses alone (on foot at both ends)": round(M.wshare(~base_ok & walk_bus_ok & np.isin(hw, ["ww"]), w), 2),
        "with an ojek at one or both ends": round(M.wshare(~base_ok & new_ok & np.isin(hw, ["ow", "wo", "oo"]), w), 2)}
    how_shares = {h: round(M.wshare(hw == h, w), 2) for h in ("ww", "ow", "wo", "oo")}
    sens_def = [
        ("the ojek ride alone (no Bodetabek buses)", "tj_rail", "main", "oneway_rp_low"),
        ("the buses alone (walking at both ends)", "buses20", "walk_only", "oneway_rp_low"),
        ("the longest ride at 5 km", "buses20", "ride5km", "oneway_rp_low"),
        ("the wait at 2 minutes", "buses20", "wait2", "oneway_rp_low"),
        ("the wait at 10 minutes", "buses20", "wait10", "oneway_rp_low"),
        ("the assumed bus frequencies at 10 minutes", "buses10", "main", "oneway_rp_low"),
        ("the assumed bus frequencies at 30 minutes", "buses30", "main", "oneway_rp_low"),
        ("the high end of the fare band", "buses20", "main", "oneway_rp_high"),
        ("the buses' speed, high bound (the car's road speed at the hour, no time at stops)", "buses_fast", "main",
         "oneway_rp_low"),
        ("the buses' speed, low bound (TransJakarta's mixed-traffic median, stop to stop)", "buses_slow", "main",
         "oneway_rp_low")]
    sens = {}
    for label, net, scen, col in sens_def:
        s = score(case(net, scen, col))
        sens[label] = {"network": net, "scenario": scen, "fare": col, "T-5": {k: s["T-5"][k] for k in (
            "status", "value", "difference_points", "largest_gap_points")}, "T-6": {k: s["T-6"][k] for k in (
            "status", "value", "difference_points")}, "W-4": {k: s["W-4"][k] for k in ("share_pct", "wording")},
            "W-5": {k: s["W-5"][k] for k in ("share_pct", "wording")}, "route_found_pct_weighted": s["route_found_pct_weighted"]}
    # the second run's set-up, made again here (walking only, no buses, the second run's fares): a check, not a result
    rep = score(case("tj_rail", "walk_only"))
    second = {k: json.loads((C.CHECKS / "second-run-2026-10-28" / f"{k}.json").read_text()) for k in ("T-5", "T-6", "T-9")}
    second_mb = json.loads((C.CHECKS / "second-run-2026-10-28" / "M-B.json").read_text())
    second_w = json.loads((C.CHECKS / "second-run-2026-10-28" / "W.json").read_text())
    reproduction = {
        "what": ("The second run's set-up (walking only, no Bodetabek buses), routed again on the laptop from the same "
                 "archived inputs, against what the second run recorded on the research VM"),
        "T-5": {"again": rep["T-5"]["value"], "second_run": second["T-5"]["value"]},
        "T-6": {"again": rep["T-6"]["value"], "second_run": second["T-6"]["value"]},
        "T-9": {"again": jc["T-9"]["value"], "second_run": second["T-9"]["value"]},
        "route_found_pct_weighted": {"again": rep["route_found_pct_weighted"],
                                     "second_run": second_mb["public_transport_route_found_pct_weighted"]},
        "W-4": {"again": rep["W-4"]["share_pct"], "second_run": second_w["W-4"]["share_pct"]},
        "W-5": {"again": rep["W-5"]["share_pct"], "second_run": second_w["W-5"]["share_pct"]},
        "computed_utc": now}
    earlier = {"first_run": {k: json.loads((C.CHECKS / "first-run-2026-10-22" / f"{k}.json").read_text())["value"]
                             for k in ("T-5", "T-6", "T-9")},
               "second_run": {k: second[k]["value"] for k in ("T-5", "T-6", "T-9")}}
    inp = M.inputs_common() + [
        {"dataset": "OpenStreetMap route relations of the four Bodetabek bus services (ODbL), from the model's OSM clip",
         "version": f"data to {C.OSM_CLIP_DATE}; relation versions as on 1 Dec 2026", "url": C.URLS["osm_java"]},
        {"dataset": "Kepmenhub KP 667/2022 (ojek fares, zone II), amended by KP 1001/2022",
         "url": "data/research-2026-12-01/model-v2/sources/kp667-2022/", "version": "in force on 1 Dec 2026"},
        {"dataset": "Bus frequencies and fares (Kontan/Infopublik 3 Dec 2024; Kota Bogor 2 Jan 2026; Kota Tangerang 7 Jun 2023)",
         "url": "docs/transport/research/model-v2-data-2026-12-01.md", "version": "saved 1 Dec 2026"}]
    notes = __doc__.split("Every formula")[1]
    C.write_json(OUT / "T-5.json", {"id": "T-5", "amendment": A3_NOTE, **res["T-5"], "ci": None,
                                    "pass_mark": "Each of the five time bands within 7 points of BPS",
                                    "earlier_runs_value": {r: v["T-5"] for r, v in earlier.items()},
                                    "inputs": inp, "computed_utc": now, "notes": "Every formula" + notes})
    C.write_json(OUT / "T-6.json", {"id": "T-6", "amendment": A3_NOTE, **res["T-6"], "ci": None,
                                    "pass_mark": ("The share at Rp 25,000 or more within 5 points of 28.6%, and the share "
                                                  "under Rp 10,000 within 5 points of 22.9%"),
                                    "earlier_runs_value": {r: v["T-6"] for r, v in earlier.items()},
                                    "inputs": inp, "computed_utc": now, "notes": "Every formula" + notes})
    C.write_json(OUT / "T-9.json", {"id": "T-9", "amendment": A3_NOTE, **jc["T-9"], "ci": None,
                                    "earlier_runs_value": {r: v["T-9"] for r, v in earlier.items()},
                                    "inputs": inp, "computed_utc": now,
                                    "notes": "Road times only: A3 does not change them. Every formula" + notes})
    C.write_json(OUT / "M-B.json", {"id": "M-B", "amendment": A3_NOTE, "trips": int(len(main_d)),
                                    "public_transport_route_found_pct_weighted": res["route_found_pct_weighted"],
                                    "public_transport_route_found_pct_unweighted": res["route_found_pct_unweighted"],
                                    "trips_that_gain_a_bus_or_train_route": gain,
                                    "how_trips_are_made_pct_weighted": how_shares,
                                    "door_to_door_min_weighted_median": {
                                        "public_transport": (M.wquant(main_d.pt_min[main_d.pt_ok], main_d.weight[main_d.pt_ok], [0.5])["p50"]
                                                             if main_d.pt_ok.any() else None),
                                        "motorbike": M.wquant(main_d.mb_min, main_d.weight, [0.5])["p50"],
                                        "car": M.wquant(main_d.car_min, main_d.weight, [0.5])["p50"]},
                                    "ratio_pt_over_motorbike_shares_pct": res["W-4"]["ratio_shares_pct"],
                                    "ratio_pt_over_motorbike_quantiles_routable": res["W-4"]["ratio_quantiles_routable"],
                                    "by_home_area_pt_within_1_5x_pct": res["W-4"]["by_home_area_pct"],
                                    "inputs": inp, "computed_utc": now, "notes": "Every formula" + notes})
    fm = fa[(fa.network == "buses20") & (fa.scenario == "main")].set_index("trip_id").reindex(main_d.trip_id)
    okf = main_d.pt_ok.values & main_d.fare_ok.values
    C.write_json(OUT / "M-C.json", {"id": "M-C", "amendment": A3_NOTE,
                                    "daily_cost_rp_weighted_median": {
                                        "public_transport": (M.wquant(main_d.pt_daily[okf], main_d.weight[okf], [0.5])["p50"]
                                                             if okf.any() else None),
                                        "motorbike": M.wquant(main_d.mb_daily, main_d.weight, [0.5])["p50"],
                                        "car": M.wquant(main_d.car_daily, main_d.weight, [0.5])["p50"]},
                                    "trips_paying_an_ojek_pct_weighted": round(M.wshare(fm.ojek_rp_low.fillna(0).values > 0, w), 2),
                                    "fare_found_pct_of_routable": round(100 * float(okf.sum() / max(main_d.pt_ok.sum(), 1)), 2),
                                    "trips_whose_fare_router_found_only_a_walk": int((fm.systems == "no ride found by the fare router").sum()),
                                    "systems_used_top": fm.systems.value_counts().head(15).to_dict(),
                                    "inputs": inp, "computed_utc": now, "notes": "Every formula" + notes})
    C.write_json(OUT / "M-E.json", {"id": "M-E", "amendment": A3_NOTE, **jc["M-E"], "inputs": inp, "computed_utc": now,
                                    "notes": "Road times only: A3 does not change them. Every formula" + notes})
    C.write_json(OUT / "W.json", {"W-4": {**res["W-4"], "t5_status": res["T-5"]["status"],
                                          "note": None if res["T-5"]["status"] == "pass" else
                                          "T-5 failed: the time model did not reproduce BPS's time bands"},
                                  "W-5": {**res["W-5"], "t6_status": res["T-6"]["status"],
                                          "note": None if res["T-6"]["status"] == "pass" else
                                          "T-6 failed: the cost model did not reproduce BPS's cost bands"},
                                  "amendment": A3_NOTE, "computed_utc": now,
                                  "notes": "W-3 is unchanged (A3). Every formula" + notes})
    bus = json.loads((C.A3_WORK / "bus_summary.json").read_text())
    C.write_json(OUT / "sensitivities.json", {"what": ("A3's 'reported beside the result, not judged', and the two "
                                                       "bounds of the buses' speed of the note of 1 Dec 2026"),
                                              "cases": sens, "bus_running_speed_rules": bus["running_speed_rules"],
                                              "tj_mixed_traffic_speed": bus["tj_mixed_traffic_speed"],
                                              "computed_utc": now})
    C.write_json(OUT / "reproduction_check.json", reproduction)
    C.log("T-5", res["T-5"]["status"], res["T-5"]["value"], "| T-6", res["T-6"]["status"], res["T-6"]["value"],
          "| T-9", jc["T-9"]["status"], jc["T-9"]["value"], "| W-4", res["W-4"]["share_pct"], "| W-5", res["W-5"]["share_pct"])


if __name__ == "__main__":
    main()
