"""Question 4: TR-4a, TR-4b and TR-4c, on BPS's records (2023 onward from the WebAPI, earlier years from the annual
books; tr_bps_data.py).

    python3 -I pipeline/tr_check_metals.py TR-4a|TR-4b|TR-4c
"""
from __future__ import annotations

import csv
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import tr_common as tc  # noqa: E402
import tr_rules as R  # noqa: E402

ORE_CHAIN = tc.NICKEL_ORE + tc.NICKEL_CHAIN


def _mean(d: dict, years) -> float | None:
    vals = [d.get(y) for y in years]
    return None if any(v is None for v in vals) else sum(vals) / len(vals)


def _span(w):
    return tuple(range(w[0], w[1] + 1))


# ── TR-4a ────────────────────────────────────────────────────────────────────────────────────────────────────
def compute_tr4a(v: dict[int, float], q: dict[int, float], before, after) -> dict:
    v1, v2 = _mean(v, before), _mean(v, after)
    q1, q2 = _mean(q, before), _mean(q, after)
    if None in (v1, v2, q1, q2):
        raise ValueError("a window year is missing")
    r = R.tr4a_outcome(q1, q2, v1, v2, tc.TR4A["volume"], tc.TR4A["price"])
    return {**r, "V_before": v1, "V_after": v2, "Q_before": q1, "Q_after": q2}


def run_tr4a() -> dict:
    import tr_bps_data as bd
    before, after = _span(tc.TR4A["before"]), _span(tc.TR4A["after"])
    years = before + after
    v = bd.annual("X", ORE_CHAIN, years)
    r = compute_tr4a(v, tc.USGS_NI_T, before, after)
    rep = {}
    price = {int(x["year"]): float(x["usd_per_tonne"]) for x in csv.DictReader(open(tc.INPUTS / "pinksheet" /
                                                                                      "nickel_nominal.csv"))}
    if r["share"] is not None:
        lv = __import__("math").log(r["V_after"] / r["V_before"])
        rep["price_part"] = __import__("math").log(_mean(price, after) / _mean(price, before)) / lv
        t = bd.annual("X", ORE_CHAIN, years, "netweight_kg")
        if all(t[y] is not None for y in years):
            rep["product_tonnes_in_place_of_nickel"] = __import__("math").log(_mean(t, after) / _mean(t, before)) / lv
    ob = _span(tc.TR4A["old_base"])
    try:
        vo = bd.annual("X", ORE_CHAIN, ob)
        qo = {y: tc.USGS_NI_T_OLD_BASE[y][0] for y in ob}
        rep["old_base_2013_2015"] = {**compute_tr4a({**vo, **v}, {**qo, **tc.USGS_NI_T}, ob, after),
                                     "usgs_editions": {y: tc.USGS_NI_T_OLD_BASE[y][1] for y in ob}}
    except (ValueError, FileNotFoundError) as e:
        rep["old_base_2013_2015"] = {"not computed": str(e)}
    return tc.record(
        "TR-4a", "Did nickel exports grow by volume or by price, counted in nickel?",
        "V: the mean yearly BPS export value of nickel ore plus the nickel chain, 2017-2019 and 2023-2025. Q: the mean "
        "yearly nickel content of Indonesia's mine output (USGS, the latest edition giving each year at the time of "
        "writing). Volume share = ln(Q2/Q1) / ln(V2/V1). Volume-led: at least two-thirds. Led by value per tonne of "
        "nickel: one-third or less. Otherwise volume and value per tonne both. Not run if V did not rise.",
        r["status"], inputs=tc.inputs_identity("bps_books", "bps_api_codes", "usgs", "pinksheet"),
        value={k: r[k] for k in ("share", "V_before", "V_after", "Q_before", "Q_after")},
        reported=rep, codes={"ore": tc.NICKEL_ORE, "chain": tc.NICKEL_CHAIN})


# ── TR-4b ────────────────────────────────────────────────────────────────────────────────────────────────────
def compute_tr4b(x: dict, m: dict, o_mt: dict, ore_v: dict, ore_w_kg: dict, muv: dict, years, ore_years) -> dict:
    p = R.ore_price({y: ore_v[y] for y in ore_years}, {y: ore_w_kg[y] / 1000.0 for y in ore_years}, muv)
    Rv = {}
    for y in years:
        if o_mt.get(y) is None or x.get(y) is None or m.get(y) is None:
            Rv[y] = None
            continue
        Rv[y] = R.tr4b_R(x[y], m[y], muv[y], o_mt[y] * 1e6, p)
    out = R.tr4b_outcome(Rv, years, tc.TR4B["mark"], tc.TR4B["floor"])
    return {**out, "R": Rv, "p_const_usd_per_t": p}


def run_tr4b() -> dict:
    import tr_bps_data as bd
    years, ore_years = tc.TR4B["years"], tc.TR4B["ore_years"]
    muv = {int(r["year"]): float(r["muv_2010_100"]) for r in csv.DictReader(open(tc.INPUTS / "muv" / "muv.csv"))}
    o = {int(r["year"]): float(r["value"]) for r in csv.DictReader(open(tc.INPUTS / "lakin" /
                                                                        "nickel_ore_processed.csv"))}
    o = {y: o.get(y) for y in years}
    inputs = tuple(c for v in tc.SMELTER_INPUTS.values() for c in v)
    x = bd.annual("X", tc.NICKEL_CHAIN, years)
    m = bd.annual("M", inputs, years)
    ore_v = bd.annual("X", tc.NICKEL_ORE, ore_years)
    ore_w = bd.annual("X", tc.NICKEL_ORE, ore_years, "netweight_kg")
    r = compute_tr4b(x, m, o, ore_v, ore_w, muv, years, ore_years)
    m_nocoal = bd.annual("M", tuple(c for c in inputs if c not in tc.SMELTER_INPUTS["coal"]), years)
    r_nocoal = compute_tr4b(x, m_nocoal, o, ore_v, ore_w, muv, years, ore_years)
    y13 = tc.TR4B["ore_2013"]
    v13, w13 = bd.annual("X", tc.NICKEL_ORE, [y13]), bd.annual("X", tc.NICKEL_ORE, [y13], "netweight_kg")
    r13 = compute_tr4b(x, m, o, v13, w13, muv, years, (y13,)) if v13[y13] and w13[y13] else None
    by_input = {k: bd.annual("M", v, years) for k, v in tc.SMELTER_INPUTS.items()}
    status = r["status"]
    if r["missing"] and status != R.TR4B_LABELS[3]:
        status += f" (scored on {r['scored_years'][0]}-{r['scored_years'][-1]}; ESDM's figure for " \
                  f"{', '.join(map(str, r['missing']))} not found)"
    return tc.record(
        "TR-4b", "After paying for imported inputs, did processing beat exporting the ore?",
        "Each year 2023-2025 (spec Amendment 2: ESDM's 2021 report is not published and its 2022 figure counts only "
        "the smelters that report to ESDM). X: BPS exports of the nickel chain. M: BPS imports (CIF) of the smelter inputs. O: nickel "
        "ore processed at home, ESDM's LAKIN. p: BPS's nickel ore export value in 2017-2019 / its net weight, each "
        "year's value first put in constant dollars. R = (X - M) / (O x p), all in constant (MUV) dollars. Processing "
        "beat the ore by at least the ministry's smallest multiple: R >= 3.3 in every year. Above the ore's value, but "
        "not 3.3 times in every year: R >= 1 in every year and below 3.3 in at least one. Otherwise below the ore's "
        "value in at least one year. One missing year: scored on the rest, and says so; not run if more than one year "
        "is missing.", status,
        inputs=tc.inputs_identity("bps_books", "bps_api_codes", "lakin", "muv"),
        value={"R": r["R"], "p_const_2010_usd_per_t": r["p_const_usd_per_t"], "missing": r["missing"],
               "scored_years": r["scored_years"], "X_usd": x, "M_usd": m, "O_mt": o, "muv": {y: muv[y] for y in years}},
        reported={"R_without_coal": r_nocoal["R"], "R_at_2013_ore_price": r13["R"] if r13 else None,
                  "imports_by_input_usd": by_input},
        codes={"chain": tc.NICKEL_CHAIN, "inputs": tc.SMELTER_INPUTS, "ore": tc.NICKEL_ORE})


# ── TR-4c ────────────────────────────────────────────────────────────────────────────────────────────────────
def compute_tr4c(battery: dict, chain: dict, cells: dict, years) -> dict:
    s = {y: battery[y] / (chain[y] + cells[y]) for y in years}
    return {**R.tr4c_outcome(s, years, tc.TR4C["share"]), "share": s}


def run_tr4c() -> dict:
    import tr_bps_data as bd
    years = tc.TR4C["years"]
    allyears = tuple(range(tc.TR4C["series_from"], years[-1] + 1))
    bat = bd.annual("X", tc.BATTERY, allyears)
    chain = bd.annual("X", tc.NICKEL_CHAIN, allyears)
    cells = bd.annual("X", tc.CELLS, allyears)
    matte = bd.annual("X", tc.MATTE, allyears)
    r = compute_tr4c(bat, chain, cells, years)
    with_matte = {y: (bat[y] + matte[y]) / (chain[y] + cells[y]) for y in allyears
                  if None not in (bat[y], matte[y], chain[y], cells[y])}
    series = {y: bat[y] / (chain[y] + cells[y]) for y in allyears if None not in (bat[y], chain[y], cells[y])}
    return tc.record(
        "TR-4c", "Has the battery side grown?",
        "BPS export values, each year 2022-2025. Share s = the battery side (7501.20, 2833.24, 7502, 8507.60) / (the "
        "nickel chain + 8507.60). The battery side has grown: s >= 20% in 2025, and higher each year than the year "
        "before, from 2022. A fifth, but not rising every year: s >= 20% in 2025 only. Rising, but under a fifth: rising "
        "every year, s < 20% in 2025. Otherwise under a fifth and not rising every year.", r["status"],
        inputs=tc.inputs_identity("bps_books", "bps_api_codes"),
        value={"share": r["share"], "rising_every_year": r["rising_every_year"],
               "at_least_a_fifth": r["at_least_a_fifth"]},
        reported={"share_with_matte": with_matte, "series_from_2019": series},
        codes={"battery": tc.BATTERY, "matte": tc.MATTE, "chain": tc.NICKEL_CHAIN, "cells": tc.CELLS})


if __name__ == "__main__":
    for cid in sys.argv[1:]:
        {"TR-4a": run_tr4a, "TR-4b": run_tr4b, "TR-4c": run_tr4c}[cid]()
