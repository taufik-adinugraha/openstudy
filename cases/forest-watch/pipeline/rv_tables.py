"""The checks that rest on published tables (P-1, F-3, C7-2) and the measurements L-2 and C3-1.

    python3 -I pipeline/rv_tables.py [ID ...]     (data/checks/<ID>.json)

Inputs are small transcribed tables in pipeline/inputs/, one row per published figure, each with its source URL, the
saved copy it was read from and the exact cell or quote. Their formats:
  bps_oil_palm.csv        year, total_area_ha, mature_area_ha, immature_area_ha, damaged_area_ha, cpo_t, edition, ...
  gapki.csv               year, item (production | domestic | biodiesel | exports), tonnes, ...
  bps_rice_regency.csv    province, regency, year, production_t, ...   (dry unhusked grain, BPS area-sampling survey)
  trase_deforestation.csv series (palm | pulpwood | total), unit (Indonesia or an island), year, ha, ...
  wb_palm_price.csv       year, nominal_usd_t, real_2010_usd_t, ...    (World Bank Pink Sheet, annual)
  klhk_net.csv            year (the official period's end), net_ha, period, ...
Regency names in bps_rice_regency.csv follow BPS; units and controls map to them through REGENCY_BPS below.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import rv_common as rc  # noqa: E402

# P-1's fixed figures (spec P-1; the three marked * are Amendment 5 of 20 November 2026, written after the first result)
ESDM_B50_T = 16.3e6               # * B50's palm oil need: the upper end of ESDM's 15.2-16.3 Mt (16.7-18 million kL), 9 July 2026
ESDM_B50_LOW_T = 15.2e6           # * the range's lower end, reported beside it
ESDM_B50_REGISTERED_T = 17.9e6    # as registered: 19.73 million kL, ESDM to the regional senate, 24 February 2025
GAPKI_2025_DOMESTIC_T = 24.772e6
GAPKI_2025_BIODIESEL_T = 12.704e6
GAPKI_2024_PRODUCTION_T = 48.164e6  # crude palm oil (CPO) only: the registered supply base
GAPKI_2024_PKO_T = 4.598e6        # * palm kernel oil, 2024 (GAPKI, 13 March 2026: «4,598 ribu ton pada tahun 2024»)
GAPKI_2022_EXPORTS_FIRST_T = 30.803e6  # GAPKI's first statement of 2022 exports (25 January 2023), reported beside the later one
BPS_2024_CPO_T = 45_436_197.0
EXPORT_SHARE = 0.90
F3_UNITS = {
    "Kapuas and Pulang Pisau": dict(regencies=("Kapuas", "Pulang Pisau"), before=(2018, 2019), after=(2021, 2025),
                                    control_provinces=("Kalimantan Tengah",)),
    "Merauke": dict(regencies=("Merauke",), before=(2022, 2023), after=(2025, 2025),
                    control_provinces=("Papua", "Papua Selatan", "Papua Tengah", "Papua Pegunungan")),
}


def read(name: str) -> pd.DataFrame:
    p = rc.INPUTS / name
    if not p.exists():
        raise SystemExit(f"missing input {p}")
    return pd.read_csv(p)


def record(cid: str, what: str, rule: str, status: str, **kw) -> dict:
    rec = {"id": cid, "what": what, "rule": rule, "status": status, **kw,
           "spec": "cases/forest-watch/spec/revamp-2026-10.md (eb63ccc with its dated amendments)",
           "code_md5": rc.code_hashes(), "computed_utc": rc.utc_now()}
    rc.write_json(rc.CHECKS / f"{cid}.json", rec)
    rc.log(f"{cid}: {status}")
    return rec


# ── P-1 ──────────────────────────────────────────────────────────────────────────────────────────────────────
def p1() -> dict:
    b = read("bps_oil_palm.csv").sort_values("year")
    g = read("gapki.csv")
    b24 = b[b.year == 2024].iloc[0]
    m24, i24 = float(b24.mature_area_ha), float(b24.immature_area_ha)
    y24 = float(b24.cpo_t) / m24

    def line(first: int):
        t = b[b.year.between(first, 2024)].dropna(subset=["cpo_t", "mature_area_ha"])
        yy = t.cpo_t.to_numpy() / t.mature_area_ha.to_numpy()
        s, c = np.polyfit(t.year.to_numpy(), yy, 1)
        return t, s, s * 2027 + c

    # Amendment 2: BPS says its series before 2018 cannot be compared with later years
    trend, slope, y27b = line(2018)
    if len(trend) < 7:
        return record("P-1", "B50 arithmetic", "", "Not run: fewer than 7 years of BPS yields")
    _, slope_16, y27_16 = line(2016)
    ex = g[(g["item"] == "exports") & g.year.between(2021, 2025)]
    if len(ex) < 3:
        return record("P-1", "B50 arithmetic", "", "Not run: GAPKI exports for fewer than 3 of 2021-2025")
    exports = EXPORT_SHARE * float(ex.tonnes.mean())
    other = GAPKI_2025_DOMESTIC_T - GAPKI_2025_BIODIESEL_T

    def run(biodiesel_t: float, base_t: float, exports_t: float) -> tuple[float, dict]:
        demand = biodiesel_t + other + exports_t
        level = base_t / BPS_2024_CPO_T             # palm oil (on the base's products) per tonne of BPS's CPO
        res = {}
        for case, y27 in (("a_flat", y24), ("b_trend", y27b)):
            supply = base_t * (m24 + i24) * y27 / (m24 * y24)
            gap = demand - supply
            res[case] = {"yield_2027_t_per_ha": y27, "supply_t": supply, "gap_t": gap,
                         "land_ha": gap / (y27 * level) if gap > 0 else 0.0}
        return demand, res

    def outcome(res: dict) -> str:
        if res["b_trend"]["gap_t"] <= 0:
            return "B50 fits without new land, with exports near recent levels"
        if res["a_flat"]["gap_t"] > 0 and res["b_trend"]["gap_t"] > 0:
            return "Needs new land or lower exports"
        return "Depends on yields"

    # Amendment 5: supply on the same products as demand (CPO and PKO), and B50's need at the upper end of ESDM's July 2026 range
    base = GAPKI_2024_PRODUCTION_T + GAPKI_2024_PKO_T
    demand, out = run(ESDM_B50_T, base, exports)
    status = outcome(out)
    # beside it: the computation as registered (the first result), the range's lower end, and 2022's first export statement
    reg_demand, reg = run(ESDM_B50_REGISTERED_T, GAPKI_2024_PRODUCTION_T, exports)
    low_demand, low = run(ESDM_B50_LOW_T, base, exports)
    ex_first = ex.copy()
    ex_first.loc[ex_first.year == 2022, "tonnes"] = GAPKI_2022_EXPORTS_FIRST_T
    exports_first = EXPORT_SHARE * float(ex_first.tonnes.mean())
    first_demand, first = run(ESDM_B50_T, base, exports_first)
    no_cut = demand - exports + float(ex.tonnes.mean())
    supply_16 = base * (m24 + i24) * y27_16 / (m24 * y24)
    return record("P-1", "Can a full year of B50 (2027) be supplied from today's planted area?",
                  "B50 fits without new land, with exports near recent levels: G <= 0 in (b). Needs new land or "
                  "lower exports: G > 0 in both (a) and (b). Otherwise depends on yields. (b)'s line runs through "
                  "BPS's 2018-2024 yields (Amendment 2). Amendment 5 (20 November 2026, written after the first result, "
                  "the owner's decision after a source audit): supply counts crude palm oil and palm kernel oil, as "
                  "demand does, and B50's need is the upper end of the energy ministry's July 2026 range; the first "
                  "result is kept beside it. Not blind: the research's arithmetic and a rough estimate while writing "
                  "the rule were seen, and, for Amendment 5, the first result and the audit's arithmetic.",
                  status, value=out,
                  detail={"demand_t": demand, "biodiesel_t": ESDM_B50_T, "biodiesel_range_t": [ESDM_B50_LOW_T, ESDM_B50_T],
                          "other_domestic_t": other, "exports_t": exports, "export_years": ex.year.tolist(),
                          "supply_base_t": base, "supply_base_parts_t": {"cpo": GAPKI_2024_PRODUCTION_T, "pko": GAPKI_2024_PKO_T},
                          "bps_2024": {"mature_ha": m24, "immature_ha": i24, "yield_t_per_ha": y24},
                          "trend": {"years": trend.year.tolist(), "slope_t_per_ha_per_year": slope},
                          "amendment": "Amendment 5, 20 November 2026"},
                  reported={"exports_no_cut": {c: no_cut - out[c]["supply_t"] for c in out},
                            "trend_2016_2024": {"slope_t_per_ha_per_year": slope_16, "yield_2027_t_per_ha": y27_16,
                                                "gap_t": demand - supply_16},
                            "as_registered": {"status": outcome(reg), "demand_t": reg_demand,
                                              "biodiesel_t": ESDM_B50_REGISTERED_T, "supply_base_t": GAPKI_2024_PRODUCTION_T,
                                              "value": reg},
                            "biodiesel_low_end": {"status": outcome(low), "demand_t": low_demand,
                                                  "biodiesel_t": ESDM_B50_LOW_T, "value": low},
                            "exports_2022_first_statement": {"status": outcome(first), "demand_t": first_demand,
                                                             "exports_t": exports_first,
                                                             "exports_2022_t": GAPKI_2022_EXPORTS_FIRST_T, "value": first}})


# ── F-3 ──────────────────────────────────────────────────────────────────────────────────────────────────────
def f3() -> list[dict]:
    r = read("bps_rice_regency.csv")
    out = []
    for name, u in F3_UNITS.items():
        need = list(range(u["before"][0], u["before"][1] + 1)) + list(range(u["after"][0], u["after"][1] + 1))
        ins = r[r.regency.isin(u["regencies"])]
        have = ins.groupby("regency").year.apply(set)
        if any(not set(need) <= have.get(g, set()) for g in u["regencies"]):
            out.append(record(f"F-3-{name.lower().replace(' and ', '-').replace(' ', '-')}",
                              f"Rice output in {name}", "", "Not run: a BPS regency figure is missing"))
            continue
        ctrl = r[r.province.isin(u["control_provinces"]) & ~r.regency.isin(u["regencies"])]
        complete = [g for g, ys in ctrl.groupby("regency").year.apply(set).items() if set(need) <= ys]
        dropped = sorted(set(ctrl.regency) - set(complete))
        ctrl = ctrl[ctrl.regency.isin(complete)]

        def ratio(df):
            per = df.groupby("year").production_t.sum()
            return float(per.loc[u["after"][0]:u["after"][1]].mean() / per.loc[u["before"][0]:u["before"][1]].mean())

        ru, rcn = ratio(ins), ratio(ctrl)
        d = ru - rcn
        if d >= rc.F3["rose"]:
            status = "Rose"
        elif d <= rc.F3["fell"]:
            status = "Fell"
        elif abs(d) < rc.F3["none"]:
            status = "No measurable change"
        else:
            status = "A small change, not clear"
        out.append(record(f"F-3-{name.lower().replace(' and ', '-').replace(' ', '-')}",
                          f"Did rice output rise in {name} against its neighbours? BPS production, "
                          f"{u['after'][0]}-{u['after'][1]} against {u['before'][0]}-{u['before'][1]}",
                          "Rose: delta >= 0.15. Fell: delta <= -0.15. No measurable change: |delta| < 0.05. "
                          "Otherwise a small change, not clear. Not run if a regency figure it needs is missing.",
                          status, value={"r_unit": ru, "r_control": rcn, "delta": d},
                          detail={"control_regencies": complete, "control_dropped_missing_years": dropped}))
    return out


# ── C7-2 ─────────────────────────────────────────────────────────────────────────────────────────────────────
def c72() -> dict:
    from scipy import stats
    t = read("trase_deforestation.csv")
    palm = t[(t.series == "palm") & (t.unit == "Indonesia")].set_index("year").ha
    pr = read("wb_palm_price.csv").set_index("year")

    def fit(price_col: str, lag: int) -> dict:
        years = [y for y in range(2001, 2026) if y in palm.index and (y - lag) in pr.index]
        y = np.log(palm.loc[years].to_numpy(dtype=float))
        x = np.log(pr.loc[[yy - lag for yy in years], price_col].to_numpy(dtype=float))
        d2 = np.array([1.0 if yy >= 2016 else 0.0 for yy in years])
        d1 = 1 - d2
        X = np.column_stack([d1, d2, d1 * x, d2 * x])
        beta, *_ = np.linalg.lstsq(X, y, rcond=None)
        resid = y - X @ beta
        dof = len(y) - 4
        s2 = float(resid @ resid / dof)
        cov = s2 * np.linalg.inv(X.T @ X)
        b1, b2 = beta[2], beta[3]
        se1 = np.sqrt(cov[2, 2])
        se_d = np.sqrt(cov[2, 2] + cov[3, 3] - 2 * cov[2, 3])
        return {"years": years, "n": len(y), "b1": float(b1), "b2": float(b2), "se_b1": float(se1),
                "p_b1_one_sided": float(1 - stats.t.cdf(b1 / se1, dof)),
                "p_diff_one_sided": float(1 - stats.t.cdf((b1 - b2) / se_d, dof))}

    f = fit("real_2010_usd_t", 1)
    if f["p_b1_one_sided"] >= 0.05:
        status = "No clear link to lose"
    elif f["b2"] < 0.5 * f["b1"] and f["p_diff_one_sided"] < 0.05:
        status = "No longer follows the price"
    elif f["b2"] < 0.5 * f["b1"]:
        status = "Weaker, but not clearly"
    else:
        status = "Still follows the price"
    return record("C7-2", "Does palm clearing still follow the palm oil price? Trase's industrial oil palm clearing "
                  "(TheTreeMap data) against the World Bank's real palm oil price of the year before, slopes for "
                  "2001-2015 (b1) and 2016-2025 (b2)",
                  "No clear link to lose: b1's one-sided p >= 0.05. Otherwise: no longer follows the price: b2 < 0.5 "
                  "b1 and b1 - b2 has a one-sided p below 0.05; weaker, but not clearly: b2 < 0.5 b1 without that; "
                  "still follows the price: b2 >= 0.5 b1.", status, value=f,
                  reported={"nominal_price": fit("nominal_usd_t", 1), "same_year_price": fit("real_2010_usd_t", 0)})


# ── measurements on published series ───────────────────────────────────────────────────────────────────────
def l2() -> dict:
    k = read("klhk_net.csv").set_index("year").net_ha
    umd = pd.Series(json.loads((rc.OUT / "series.json").read_text())["old_growth_loss_ha"]).rename(index=int)
    years = [y for y in range(2015, 2025) if y in k.index and y in umd.index]
    steps = [(years[i - 1], years[i]) for i in range(1, len(years))]
    agree = [int(np.sign(k[b] - k[a]) == np.sign(umd[b] - umd[a])) for a, b in steps]
    rec = {"id": "L-2", "kind": "measurement (its result was visible before a mark could be written)",
           "what": "Do the ministry's net deforestation and UMD old-growth loss move the same way year to year, "
                   "2015-2024? The official period ending in year t is paired with UMD year t.",
           "agree": int(sum(agree)), "steps": len(steps),
           "pairs": [{"from": a, "to": b, "official_change": float(k[b] - k[a]), "umd_change": float(umd[b] - umd[a]),
                      "same_sign": bool(s)} for (a, b), s in zip(steps, agree)],
           "computed_utc": rc.utc_now(), "code_md5": rc.code_hashes()}
    rc.write_json(rc.CHECKS / "L-2.json", rec)
    return rec


def c31() -> dict:
    t = read("trase_deforestation.csv")
    out = {}
    for unit in ("Indonesia", "Kalimantan"):
        d = t[t.unit == unit].pivot_table(index="year", columns="series", values="ha", aggfunc="sum")
        if not {"palm", "pulpwood", "total"} <= set(d.columns):
            continue
        share = ((d.palm + d.pulpwood) / d.total).dropna()
        out[unit] = {"yearly_share": share.to_dict(), "mean_2008_2012": float(share.loc[2008:2012].mean()),
                     "mean_2020_2024": float(share.loc[2020:2024].mean())}
    rec = {"id": "C3-1", "kind": "measurement", "what": "Plantations' share of clearing: (industrial oil palm + "
           "pulpwood) / total clearing, Trase's tables of TheTreeMap data", "results": out,
           "computed_utc": rc.utc_now(), "code_md5": rc.code_hashes()}
    rc.write_json(rc.CHECKS / "C3-1.json", rec)
    return rec


if __name__ == "__main__":
    want = set(sys.argv[1:])
    for cid, fn in (("P-1", p1), ("F-3", f3), ("C7-2", c72), ("L-2", l2), ("C3-1", c31)):
        if not want or cid in want:
            fn()
