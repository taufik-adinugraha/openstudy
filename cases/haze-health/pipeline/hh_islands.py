"""Amendment 6 (27 December 2026, written after the results): the two-island results, Sumatra and Kalimantan.

    python hh_islands.py

The plan's own rules (hh_checks, hh_smoke, hh_deaths), run on the regencies of the 15 provinces coded 11-19, 21 and
61-65. It reads the recorded state and writes one file, data/checks/two-islands.json. It never writes a recorded check:
the national results stand as scored.
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import hh_checks as k  # noqa: E402
import hh_common as c  # noqa: E402
import hh_deaths as dt  # noqa: E402
import hh_score as S  # noqa: E402
import hh_score_questions as sq  # noqa: E402
import hh_smoke as sm  # noqa: E402

OUT = c.CHECKS / "two-islands.json"
ISLANDS = {"Sumatra": tuple(str(i) for i in (*range(11, 20), 21)), "Kalimantan": tuple(str(i) for i in range(61, 66))}
AREA = tuple(p for ps in ISLANDS.values() for p in ps)
GROUPS = {**ISLANDS, "Java": tuple(str(i) for i in range(31, 37)), "Bali and Nusa Tenggara": ("51", "52", "53"),
          "Sulawesi": tuple(str(i) for i in range(71, 77)),
          "Maluku and Papua": tuple(r["bps_prov_code"] for r in c.provinces() if r["bps_prov_code"][0] in "89")}
assert sorted(p for ps in GROUPS.values() for p in ps) == sorted(r["bps_prov_code"] for r in c.provinces())


def mask(units: list[str], provs) -> np.ndarray:
    ps = set(provs)
    return np.array([u[:2] in ps for u in units])


def flags(f: sm.Daily, quiet: list[int], y: int, t: float) -> tuple[np.ndarray, list]:
    """Smoke-driven days above t; a quiet year is judged against the median of the other quiet years (Definitions)."""
    ex = sm.excess(f, quiet, y, leave_out=y if y in quiet else None)
    return sm.smoke_driven(ex["x"], ex["med"], t), ex["days"]


def exposure(st: dict, q: dict, pop: dict) -> dict:
    el = st["eligibility"]
    R = {y: {} for y in c.COMPARED}
    lists, shares, groups, days, prov = {}, {}, {}, {}, {}
    for p in sq.PM:
        if not el[p]["excess_2026"]:
            continue
        f, qq = S.regency_daily(p), q[S.QUIET_KEY[p]]
        w, inn = sq._align(sq._pop_by_code(pop), f.units), mask(f.units, AREA)
        pd = {}
        for y in sorted({*c.SEASONS, *[z for z in qq if z in f.years()]}):
            sd, ds = flags(f, qq, y, c.T_DECIDE)
            pd[y] = {g: sm.person_days(sd[:, mask(f.units, ps)], w[mask(f.units, ps)], ds, y)
                     for g, ps in GROUPS.items()}
        groups[p] = {"quiet_years": qq, "person_days": pd}
        area = {y: pd[y]["Sumatra"] + pd[y]["Kalimantan"] for y in pd}
        for Y in c.COMPARED:
            if k.eligible_pair(p, 2026, Y, el[p]["eligible"], el[p]["quiet_ok"], st["g3"]):
                R[Y][p] = k.ratio(area[2026], area[Y])
        days[p] = {y: area[y] / w[inn].sum() for y in area}
        sd26, ds26 = flags(f, qq, 2026, c.T_DECIDE)
        nd = sm.flagged_days(sd26, ds26, 2026).astype(float)
        ok = inn & (w > 0)
        v1 = {u: a for u, a, o in zip(f.units, nd * w, ok) if o}
        v2 = {u: a for u, a, o in zip(f.units, nd, ok) if o}
        tie = c.pending("Q2-1 ties")
        lists[p] = (k.top10(v1, v2, tie), k.top10(v2, v1, tie))
        u5 = sq._align(sq._pop_by_code(pop, "t_00"), f.units) + sq._align(sq._pop_by_code(pop, "t_01"), f.units)
        tot = (nd * w)[inn].sum()
        shares[p] = (float((nd * u5)[inn].sum() / tot) if tot else math.nan, float(u5[inn].sum() / w[inn].sum()))
        prov[p] = {a: {} for a in AREA}
        for y in c.SEASONS:
            sdy, dsy = flags(f, qq, y, c.T_DECIDE)
            ny = sm.flagged_days(sdy, dsy, y).astype(float)
            for a in AREA:
                m = mask(f.units, (a,))
                prov[p][a][y] = float((ny * w)[m].sum() / w[m].sum())
    q1 = {y: k.q1(R[y]) for y in c.COMPARED}
    return {"people_2026": float(sq._align(sq._pop_by_code(pop), f.units)[inn].sum()), "Q1": q1,
            "Q2-1": k.q2_1(lists), "Q2-2": k.q2_2(shares), "by_island_group": groups, "days_per_person": days,
            "provinces": prov}


def deaths(st: dict, q: dict, pop: dict) -> dict:
    """The plan's grid on the area: deaths outside it are set to nought, so the floor is the area's own."""
    ghe = dt.read_ghe(c.RAW / "who_ghe2023" / "ghe2023_deaths_bycountry_age_sex_2023.xlsx", ["IDN"])["IDN"]
    w24 = c.RAW / "wpp2024"
    wpp_pop = dt.read_wpp_single(w24 / "WPP2024_PopulationBySingleAgeSex_Medium_1950-2023.csv.gz", ["IDN"], 2023,
                                 "PopTotal")["IDN"]
    wpp_d26 = dt.read_wpp_single(w24 / "WPP2024_DeathsBySingleAgeSex_Medium_2024-2100.csv.gz", ["IDN"], 2026,
                                 "DeathTotal")["IDN"]
    bps, u18 = S.bps_tables(), c.pending("under-18 people")
    cells, by_island = {}, {}
    for p in sq.PM:
        if not st["eligibility"][p]["excess_2026"]:
            continue
        f, qq = S.regency_daily(p), q[S.QUIET_KEY[p]]
        wp = {b: sq._align(sq._pop_by_code(pop, b), f.units) for b in dt.WORLDPOP_BANDS}
        bases = {"ghe_bps": dt.baseline_ghe_bps(ghe, wpp_pop, wp, [u[:2] for u in f.units], bps["cdr"],
                                                bps["province_population"], c.papua_parent(), u18),
                 "wpp": dt.baseline_wpp(ghe, wpp_d26, wp, u18)}

        def on(base, provs):
            m = mask(f.units, provs).astype(float)
            return {**base, "deaths": {key: None if v is None else np.asarray(v, float) * m
                                       for key, v in base["deaths"].items()}}
        for name, base in bases.items():
            cells[(p, None, name)] = dt.lines_for(f, qq, on(base, AREA))
        by_island[p] = {g: dt.lines_for(f, qq, on(bases["ghe_bps"], ps))["net"] for g, ps in GROUPS.items()}
    cen = cells[(st["central"], None, "ghe_bps")]
    s75 = {p: cells[(p, None, "ghe_bps")]["q7_5_shares"] for p in by_island}
    return {"grid": dt.grid(cells, (st["central"], None, "ghe_bps")),
            "cells": {"|".join(map(str, key)): {"net": v["net"], "floor": v["floor"]} for key, v in cells.items()},
            "Q7-5": {p: dt.q7_5(s["A"], s["B"]) for p, s in s75.items()}, "by_island_group_ghe_bps": by_island,
            "central_floor": {"A": cen["floor"]["A-centre"], "B": cen["floor"]["B-centre"]}, "licence": c.LICENCE_GHE}


def main() -> int:
    c.setup_log("two_islands")
    st, q, pop = S.state(), S.quiet(), S.population_2026()
    if st.get("step", 0) < 6:
        raise SystemExit("the plan's six steps first: this file only follows them")
    names = {r["bps_prov_code"]: r["province"] for r in c.provinces()}
    out = {"amendment": "spec Amendment 6, 27 December 2026 (written after the results)", "area": list(AREA),
           "province_names": {a: names[a] for a in AREA}, "central_product": st["central"],
           **exposure(st, q, pop), "deaths": deaths(st, q, pop),
           "code_sha256": c.code_hashes(), "versions": c.versions(), "computed_utc": c.utc_now()}
    c.write_json(OUT, out)
    c.log(f"two islands: {', '.join(f'{y}: {v['status']}' for y, v in out['Q1'].items())}; Q2-1 {out['Q2-1']['status']}"
          f"; Q2-2 {out['Q2-2']['status']}")
    return c.OK


if __name__ == "__main__":
    c.main_guard(main)
