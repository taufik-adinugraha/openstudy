"""Electric cars and Jakarta's air: parts A, B and C and checks EA-1 and EA-2 of docs/energy-transition/ev-air-plan.md
(Draft 1 with Amendment 1, frozen in commit 0cbef0b5 before this was written). Inputs: pipeline/ev_air_inputs.json
(each figure quoted in the research notes) and the transport case's daily NO2 and weather (its frozen method D-T11).
Writes docs/energy-transition/ev-air-results.json, and the same results with the inputs to web/src/data/ev_air.json for
the pages. Run from the repo root:
  python3 cases/energy-transition/pipeline/ev_air.py"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[3]
CASE = ROOT / "cases/energy-transition"
sys.path.insert(0, str(ROOT / "cases/transport/pipeline"))
import air_checks as AC  # noqa: E402  (the transport study's own loading and weather terms)

IN = json.loads((CASE / "pipeline/ev_air_inputs.json").read_text())
YEARS = list(range(2019, 2027))
START, END = pd.Timestamp("2019-01-01").date(), pd.Timestamp("2026-10-12").date()
MIN_DAYS = 100


def v(key, y):
    return IN[key]["values"].get(str(y))


# ── Part A: electric vehicles on the road ──
stock, s = {}, 0
for y in YEARS:
    s += v("bev_wholesale", y) or 0
    stock[y] = s                                         # A-1: none scrapped; 2026 to September
moto_stock, m = {}, 0
for y in YEARS:
    m += v("emoto_srut", y) or 0
    moto_stock[y] = m if y >= 2021 else None             # A-3 starts in 2021 (Amendment 1.4)
cars_nat = {y: v("national_cars", y) or v("national_cars", 2024) for y in YEARS}   # 2025, 2026: 2024's cars
moto_nat = {y: v("national_moto", y) or v("national_moto", 2024) for y in YEARS}
a2_nat = {y: stock[y] / cars_nat[y] for y in YEARS}
a3_nat = {y: (moto_stock[y] / moto_nat[y] if moto_stock[y] is not None else None) for y in YEARS}

dki_cars25, dki_moto25 = v("dki_cars", 2025), v("dki_moto", 2025)
jk_a = IN["bapenda_exempt_dki"]["value"] / dki_cars25                       # (a) all of Bapenda's exempt vehicles as cars
jk_b = IN["bapenda_jakarta_share"]["value"] * stock[2026] / dki_cars25      # (b) 63% of the national stock
a2_jk = max(jk_a, jk_b)
a2_jk_upper = 2 * a2_jk                                                     # doubled: registrations include cars off the road
a3_jk = IN["korlantas_ev_jakarta"]["value"] / dki_moto25                    # all of Korlantas's "Jakarta" count as motorbikes
a3_jk_upper = 2 * a3_jk

# ── Part B: how much NO2 they could be removing (2026, an upper bound) ──
inv = IN["inventory"]
road_share = inv["road_t"] / inv["nox_total_t"]
car_road_base = (100 - inv["trucks_pct_of_road"] - inv["moto_pct_of_road"] - inv["bus_pct_of_road"]) / 100
car_road_gen = car_road_base + (inv["trucks_pct_of_road"] - inv["itb_heavy_diesel_pct_of_road"]) / 100
moto_road = inv["moto_pct_of_road"] / 100
b2_cars_base = a2_jk_upper * car_road_base * road_share
b2_cars_gen = a2_jk_upper * car_road_gen * road_share
b2_moto = a3_jk_upper * moto_road * road_share
b2_base = b2_cars_base + b2_moto
b2_gen = b2_cars_gen + b2_moto

# ── Part C: could the satellite see it? ──
t, w, _ = AC.load()


def yearly(area):
    d, info = AC.no2_table(t, w, area)
    d = d[(d["date"] >= START) & (d["date"] <= END)].reset_index(drop=True)
    spec = AC.make_spec(d, dow=True, monitor=False)
    X = AC.build_X(d, spec)
    yrs = np.array([x.year for x in d["date"]])
    mon = np.array([x.month for x in d["date"]])
    cols = [X] + [(yrs == y).astype(float)[:, None] for y in YEARS[1:]] + [(mon == k).astype(float)[:, None] for k in range(2, 13)]
    XX = np.hstack(cols)
    beta, *_ = np.linalg.lstsq(XX, d["y"].values, rcond=None)
    k0 = X.shape[1]
    eff = {2019: 0.0}
    for i, y in enumerate(YEARS[1:]):
        eff[y] = float(beta[k0 + i])
    days = {y: int((yrs == y).sum()) for y in YEARS}
    resid = d["y"].values - XX @ beta
    return eff, days, {"valid_days": int(len(d)), "parameters": int(XX.shape[1]), "rank": int(np.linalg.matrix_rank(XX)),
                       "r2": float(1 - (resid ** 2).sum() / ((d["y"] - d["y"].mean()) ** 2).sum())}


eff_d, days_d, fit_d = yearly("dki")
eff_c, days_c, fit_c = yearly("control")
ok = [y for y in YEARS if days_d[y] >= MIN_DAYS]
c1 = {y: 100 * math.exp(eff_d[y]) for y in YEARS}                        # percent of 2019's level
chg = [eff_d[b] - eff_d[a] for a, b in zip(ok, ok[1:]) if b == a + 1]    # year-to-year changes, in logs
sd = float(np.std(chg, ddof=1))
c2_log = 2 * sd
c2 = 100 * (math.exp(c2_log) - 1)                                          # the smallest change that would stand out, percent
ea1 = b2_gen * 100 >= c2
# a sensitivity, not the plan's C-2: changes between successive kept years (across a left-out year too), and without 2020
chg_all = [eff_d[b] - eff_d[a] for a, b in zip(ok, ok[1:])]
c2_succ = 100 * (math.exp(2 * float(np.std(chg_all, ddof=1))) - 1)
chg_no20 = [eff_d[b] - eff_d[a] for a, b in zip(ok, ok[1:]) if 2020 not in (a, b)]
c2_no2020 = 100 * (math.exp(2 * float(np.std(chg_no20, ddof=1))) - 1) if len(chg_no20) > 1 else None
all_cars = {"inventory": car_road_base * road_share, "generous": car_road_gen * road_share}
w_cars = (c2 / 100) / (car_road_gen * road_share)                           # C-3, the most generous reading
w_cars_base = (c2 / 100) / (car_road_base * road_share)
w_both = (c2 / 100) / ((car_road_gen + moto_road) * road_share)

# EA-2: the DKI-to-control ratio against the national electric share
ok2 = [y for y in YEARS if days_d[y] >= MIN_DAYS and days_c[y] >= MIN_DAYS]
ea2 = {"run": len(ok2) >= 6, "years": ok2}
if ea2["run"]:
    xs = np.array([a2_nat[y] * 100 for y in ok2])
    ys = np.array([eff_d[y] - eff_c[y] for y in ok2])
    n = len(xs)
    A = np.column_stack([np.ones(n), xs])
    (a0, b1), *_ = np.linalg.lstsq(A, ys, rcond=None)
    r = ys - A @ np.array([a0, b1])
    se = math.sqrt((r ** 2).sum() / (n - 2) / ((xs - xs.mean()) ** 2).sum())
    from scipy import stats
    tq = float(stats.t.ppf(0.975, n - 2))
    ea2.update({"slope_log_per_point": float(b1), "ci95": [float(b1 - tq * se), float(b1 + tq * se)],
                "pass": bool(b1 < 0 and b1 + tq * se < 0),
                "ratio_by_year": {y: float(math.exp(eff_d[y] - eff_c[y])) for y in ok2}})
else:
    ea2["pass"] = None

R = {
    "plan": "docs/energy-transition/ev-air-plan.md (Draft 1 + Amendment 1, frozen 0cbef0b5)",
    "A1_bev_stock": stock, "A2_national_share": a2_nat,
    "A2_jakarta_2026": {"a_bapenda_as_cars": jk_a, "b_63pct_of_national": jk_b, "taken": a2_jk, "upper_doubled": a2_jk_upper},
    "A3_moto_stock": moto_stock, "A3_national_share": a3_nat, "A3_jakarta_2026": {"korlantas_as_motorbikes": a3_jk, "upper_doubled": a3_jk_upper},
    "B1": {"road_share_of_all_nox": road_share, "cars_share_of_road_base": car_road_base, "cars_share_of_road_generous": car_road_gen, "moto_share_of_road": moto_road},
    "B2_2026": {"cars_base": b2_cars_base, "cars_generous": b2_cars_gen, "moto": b2_moto, "total_base": b2_base, "total_generous": b2_gen},
    "C1_pct_of_2019": c1, "C1_valid_days": days_d, "C1_fit": fit_d, "control_fit": fit_c, "control_valid_days": days_c,
    "C2": {"years_used": ok, "sd_of_changes_log": sd, "two_sd_log": c2_log, "pct": c2},
    "C2_sensitivity": {"successive_kept_years_pct": c2_succ, "n_changes": len(chg_all), "without_2020_pct": c2_no2020, "n_changes_without_2020": len(chg_no20)},
    "every_car_electric_pct_of_nox": {k: 100 * x for k, x in all_cars.items()},
    "C3": {"cars_generous": w_cars, "cars_inventory": w_cars_base, "cars_and_motorbikes_generous": w_both},
    "EA1": {"b2_generous_pct": b2_gen * 100, "c2_pct": c2, "pass": bool(ea1)},
    "EA2": ea2,
}
out = ROOT / "docs/energy-transition/ev-air-results.json"
out.write_text(json.dumps(R, indent=1, default=float) + "\n")
# the pages read the same results, with the inputs and their sources beside them
web = CASE / "web/src/data/ev_air.json"
web.write_text(json.dumps({"results": R, "inputs": IN}, indent=1, default=float) + "\n")
print(json.dumps({"A2_nat_2026_pct": round(100 * a2_nat[2026], 3), "A2_jk_upper_pct": round(100 * a2_jk_upper, 2), "A3_jk_upper_pct": round(100 * a3_jk_upper, 2),
                  "B2_base_pct": round(100 * b2_base, 2), "B2_generous_pct": round(100 * b2_gen, 2), "C2_pct": round(c2, 1), "C1": {y: round(c1[y], 1) for y in YEARS},
                  "days": days_d, "EA1": bool(ea1), "C3_cars_generous_pct": round(100 * w_cars), "C3_cars_inventory_pct": round(100 * w_cars_base),
                  "C3_both_pct": round(100 * w_both), "C2_succ_pct": round(c2_succ, 1), "C2_no2020_pct": None if c2_no2020 is None else round(c2_no2020, 1), "all_cars_electric_pct": {k: round(100 * x, 1) for k, x in all_cars.items()}, "EA2": {k: v for k, v in ea2.items() if k != "ratio_by_year"}}, indent=1, default=str))
