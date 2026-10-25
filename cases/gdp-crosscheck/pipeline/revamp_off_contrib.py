"""G-M3 (inventories plus the statistical discrepancy) and M-9 (contributions to growth by spending component).

Contribution of component i to year-on-year growth in quarter q, at constant 2010 prices (additive under BPS's fixed
base): 100 * (Q_i,q - Q_i,q-4) / GDP_q-4. Annual contributions use BPS's annual tables ("Tahunan") the same way.
Imports enter with a minus sign, so the contributions sum to GDP growth.

G-M3 (spec): the mean of the (inventories + discrepancy) contribution over 2025 Q3-2026 Q2, against four-quarter
means in the 2011-2019 record, block bootstrap. Disagrees: above the 97.5th percentile. Agrees: at or below the 90th
percentile. Otherwise inconclusive. D-G8: seed 20261025, 2,000 resamples, blocks of one year where data are quarterly.

Bootstrap, fixed before any result was computed: a moving-block bootstrap of the 36 quarterly contributions of
2011 Q1-2019 Q4 with blocks of four consecutive quarters (one year) that may start in any quarter (33 possible
blocks). Each resample joins nine blocks into a 36-quarter record; its 33 rolling four-quarter means are pooled over
the 2,000 resamples, and the 90th and 97.5th percentiles of the pooled means are the band.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

from revamp_off_common import N_BOOT, OFFICIAL, SEED, bps_input, write_result  # noqa: E402

COMP = {100: ("household", +1), 200: ("npish", +1), 300: ("government", +1), 400: ("gfcf", +1),
        500: ("inventories", +1), 600: ("exports", +1), 700: ("imports", -1), 790: ("discrepancy", +1)}
QN = {"Q1": 1, "Q2": 2, "Q3": 3, "Q4": 4}


def load() -> tuple[pd.DataFrame, pd.DataFrame]:
    d = pd.read_csv(OFFICIAL / "bps_gdp_expenditure_2010.csv")
    d = d[d.price_basis == "constant_2010"]
    q = d[d.period.isin(QN)].copy()
    q["q"] = q.period.map(QN)
    Q = q.pivot_table(index=["year", "q"], columns="item_code", values="value").sort_index()
    A = d[d.period == "A"].pivot(index="year", columns="item_code", values="value").sort_index()
    return Q, A


def contributions(M: pd.DataFrame, lag: int) -> pd.DataFrame:
    base = M[800].shift(lag)
    out = pd.DataFrame(index=M.index)
    for code, (name, sign) in COMP.items():
        out[name] = sign * (M[code] - M[code].shift(lag)) / base * 100
    out["gdp_growth"] = (M[800] / base - 1) * 100
    out["sum_of_contributions"] = out[[n for n, _ in COMP.values()]].sum(axis=1)
    out["private_domestic_demand"] = out["household"] + out["gfcf"]
    out["inventories_plus_discrepancy"] = out["inventories"] + out["discrepancy"]
    out["growth_without_inventories_and_discrepancy"] = out["gdp_growth"] - out["inventories_plus_discrepancy"]
    return out


def bootstrap_band(record: np.ndarray) -> tuple[np.ndarray, dict]:
    rng = np.random.default_rng(SEED)
    n, L = len(record), 4
    starts = np.arange(n - L + 1)                    # 33 blocks of four consecutive quarters
    k = int(np.ceil(n / L))                          # 9 blocks per resample
    pooled = []
    for _ in range(N_BOOT):
        s = rng.choice(starts, size=k, replace=True)
        x = np.concatenate([record[i:i + L] for i in s])[:n]
        pooled.append(np.convolve(x, np.ones(L) / L, mode="valid"))
    pooled = np.concatenate(pooled)
    return pooled, {"p90": float(np.percentile(pooled, 90)), "p97_5": float(np.percentile(pooled, 97.5)),
                    "p50": float(np.percentile(pooled, 50)), "n_pooled_means": int(pooled.size)}


def main() -> None:
    Q, A = load()
    cq = contributions(Q, 4)
    ca = contributions(A, 1)
    assert (cq["sum_of_contributions"] - cq["gdp_growth"]).abs().max() < 1e-3
    assert (ca["sum_of_contributions"] - ca["gdp_growth"]).abs().max() < 1e-3
    cq = cq.dropna(subset=["gdp_growth"])
    ca = ca.dropna(subset=["gdp_growth"])

    # BPS's own sources of y-on-y growth (var 2129), for a cross-check of the arithmetic
    s = pd.read_csv(OFFICIAL / "bps_gdp_sources_yoy_expenditure_2010.csv")
    s = s[s.period.isin(QN)].copy()
    s["q"] = s.period.map(QN)
    S = s.pivot_table(index=["year", "q"], columns="item_code", values="value")
    xcheck = {}
    for code, (name, sign) in COMP.items():
        if code in S:
            diff = (cq[name] - sign * S[code]).dropna() if code == 700 else (cq[name] - S[code]).dropna()
            diff2 = (cq[name] - S[code]).dropna()
            best = diff if diff.abs().max() <= diff2.abs().max() else diff2
            xcheck[name] = round(float(best.abs().max()), 3)

    # tidy outputs
    tq = cq.reset_index()
    tq["quarter"] = tq.year.astype(str) + " Q" + tq.q.astype(str)
    tq.round(6).to_csv(OFFICIAL / "contributions_yoy_quarterly.csv", index=False)
    ca.round(6).reset_index().to_csv(OFFICIAL / "contributions_annual.csv", index=False)

    # ── G-M3 ──
    x = cq["inventories_plus_discrepancy"]
    record = x.loc[(2011, 1):(2019, 4)].to_numpy()
    assert len(record) == 36
    window = x.loc[(2025, 3):(2026, 2)]
    assert len(window) == 4
    stat = float(window.mean())
    pooled, band = bootstrap_band(record)
    if stat > band["p97_5"]:
        out_word, status = "disagrees", "fail"
    elif stat <= band["p90"]:
        out_word, status = "agrees", "pass"
    else:
        out_word, status = "inconclusive", "inconclusive"
    share_above = float((pooled >= stat).mean())
    rolling = x.rolling(4).mean()
    later = []
    for (y, q), v in rolling.loc[(2022, 4):(2026, 2)].items():
        pos = "above p97.5" if v > band["p97_5"] else ("at or below p90" if v <= band["p90"] else "between p90 and p97.5")
        later.append({"window_end": f"{y} Q{q}", "four_quarter_mean_pp": round(float(v), 4), "position": pos})
    rec_rolling = np.convolve(record, np.ones(4) / 4, mode="valid")
    gm3 = {
        "id": "G-M3",
        "status": status,
        "outcome": out_word,
        "value": round(stat, 4),
        "ci": None,
        "pass_mark": ("Inventories plus the discrepancy, as points of year-on-year growth, mean of 2025 Q3-2026 Q2. "
                      "Disagrees: above the 97.5th percentile of four-quarter means in the 2011-2019 record (block "
                      "bootstrap). Agrees: at or below its 90th percentile. Otherwise inconclusive."),
        "band": {"p90_pp": round(band["p90"], 4), "p97_5_pp": round(band["p97_5"], 4),
                 "median_pp": round(band["p50"], 4)},
        "share_of_bootstrap_means_at_or_above_value": round(share_above, 4),
        "decisive_window": {f"{y} Q{q}": round(float(v), 4) for (y, q), v in window.items()},
        "decisive_window_parts_mean_pp": {
            "inventories": round(float(cq["inventories"].loc[(2025, 3):(2026, 2)].mean()), 4),
            "discrepancy": round(float(cq["discrepancy"].loc[(2025, 3):(2026, 2)].mean()), 4),
            "gdp_growth": round(float(cq["gdp_growth"].loc[(2025, 3):(2026, 2)].mean()), 4)},
        "record_2011_2019": {"quarters": 36, "rolling_four_quarter_means": 33,
                             "min_pp": round(float(rec_rolling.min()), 4),
                             "max_pp": round(float(rec_rolling.max()), 4),
                             "mean_of_quarters_pp": round(float(record.mean()), 4)},
        "also_2022Q1_2026Q2": {
            "quarterly_contribution_pp": {f"{y} Q{q}": round(float(v), 4) for (y, q), v in
                                          x.loc[(2022, 1):(2026, 2)].items()},
            "rolling_four_quarter_means_vs_band": later,
            "mean_of_18_quarters_pp": round(float(x.loc[(2022, 1):(2026, 2)].mean()), 4),
            "note": "Reported, not decisive. The 18-quarter mean is a longer average than the band's four-quarter means "
                    "and is not compared with the band."},
        "inputs": [bps_input(1956, "GDP by expenditure, constant 2010 prices, quarterly", "2010 Q1-2026 Q2"),
                   bps_input(2129, "BPS's own sources of y-on-y growth by expenditure (arithmetic cross-check only)",
                             "2011 Q1-2026 Q2")],
        "notes": [
            "Contribution = 100 x (change from the same quarter a year earlier in inventories plus the statistical "
            "discrepancy, constant 2010 prices) / GDP of that earlier quarter.",
            "Bootstrap (fixed before computing): moving blocks of four consecutive quarters (one year) from the 36 "
            "quarters of 2011 Q1-2019 Q4, any starting quarter; nine blocks per resample; 2,000 resamples; seed "
            "20261025; the 33 rolling four-quarter means of every resample pooled; percentiles of the pooled means.",
            "The spec's 'four-quarter means' is read as the mean of four consecutive quarterly contributions; the "
            "decisive window 2025 Q3-2026 Q2 is one such mean.",
            f"Arithmetic cross-check against BPS's own published sources of growth (var 2129): largest absolute "
            f"difference by component, points: {json.dumps(xcheck)}. Var 2129 publishes no rows for inventories or "
            f"the discrepancy, so those two are not cross-checked there; their sum is checked through the identity "
            f"that all eight contributions add up to GDP growth.",
            "Vintage effect on a figure seen in research: in this vintage (BPS update of 5 August 2026) the 2026 Q1 "
            "discrepancy at constant prices is Rp68,742.65 billion, against Rp73.5 trillion in the 2026 Q1 release "
            "of 5 May 2026 that the research read. Inventories are unchanged (Rp103,957.6 billion). So 2026 Q1's "
            f"inventories-plus-discrepancy contribution is {float(x.loc[(2026, 1)]):.2f} points here, against about "
            "0.69 in the research.",
            "2026 figures are BPS's 'very very preliminary' figures; 2025 'very preliminary'; 2024 'preliminary'.",
        ],
        "honest_explanations_in_spec": [
            "Inventories include stockpiles of smelter output and commodities waiting for shipment.",
            "The discrepancy absorbs errors in every spending component.",
            "Single quarters are revised."],
        "output_table": "data/revamp/official/contributions_yoy_quarterly.csv",
    }
    print(write_result("checks", gm3))
    print(json.dumps({k: gm3[k] for k in ("status", "outcome", "value", "band",
                                          "share_of_bootstrap_means_at_or_above_value", "decisive_window",
                                          "record_2011_2019")}, indent=1))
    print(json.dumps(gm3["also_2022Q1_2026Q2"]["rolling_four_quarter_means_vs_band"], indent=0))

    # ── M-9 ──
    names = [n for n, _ in COMP.values()] + ["private_domestic_demand", "inventories_plus_discrepancy",
                                              "growth_without_inventories_and_discrepancy", "gdp_growth"]
    h1 = Q.loc[[(2026, 1), (2026, 2)]].sum() if (2026, 2) in Q.index else None
    h1_prev = Q.loc[[(2025, 1), (2025, 2)]].sum()
    h1c = {}
    if h1 is not None:
        for code, (name, sign) in COMP.items():
            h1c[name] = sign * (h1[code] - h1_prev[code]) / h1_prev[800] * 100
        h1c["gdp_growth"] = (h1[800] / h1_prev[800] - 1) * 100
        h1c["private_domestic_demand"] = h1c["household"] + h1c["gfcf"]
        h1c["inventories_plus_discrepancy"] = h1c["inventories"] + h1c["discrepancy"]
        h1c["growth_without_inventories_and_discrepancy"] = h1c["gdp_growth"] - h1c["inventories_plus_discrepancy"]

    def period_mean(a, b):
        return {n: round(float(ca.loc[a:b, n].mean()), 3) for n in names}

    m9 = {
        "id": "M-9",
        "status": None,
        "outcome": "measured (no pass mark)",
        "value": {"annual_pp": {int(y): {n: round(float(ca.at[y, n]), 3) for n in names} for y in ca.index},
                  "2026_H1_c_to_c_pp": {n: round(float(v), 3) for n, v in h1c.items()}},
        "ci": None,
        "pass_mark": None,
        "period_means_pp": {"2011-2019": period_mean(2011, 2019), "2022-2025": period_mean(2022, 2025),
                            "2020-2021": period_mean(2020, 2021)},
        "inputs": [bps_input(1956, "GDP by expenditure, constant 2010 prices, quarterly and annual",
                             "2010-2025 annual; 2010 Q1-2026 Q2 quarterly"),
                   bps_input(2129, "BPS's own sources of y-on-y growth (arithmetic cross-check)", "2011 Q1-2026 Q2")],
        "notes": [
            "Points of real GDP growth contributed by each spending component, constant 2010 prices; imports enter with "
            "a minus sign, so the eight components sum to GDP growth. Annual from BPS's annual tables; quarterly "
            "year-on-year in contributions_yoy_quarterly.csv; 2026 is the first half against the first half of 2025.",
            "Also shown: private domestic demand (household consumption + fixed capital formation, D-G2), "
            "inventories plus the discrepancy, and growth without them (GDP growth minus their contribution).",
            f"Cross-check against BPS's own sources-of-growth table (var 2129), largest absolute difference by "
            f"component in points: {json.dumps(xcheck)} (BPS rounds to two decimals; var 2129 has no rows for "
            f"inventories or the discrepancy).",
            "Status is null: a measure has no pass mark.",
        ],
        "output_tables": ["data/revamp/official/contributions_annual.csv",
                          "data/revamp/official/contributions_yoy_quarterly.csv"],
    }
    print(write_result("measures", m9))
    print(pd.DataFrame(m9["value"]["annual_pp"]).T[["household", "government", "gfcf", "inventories", "exports",
                                                     "imports", "discrepancy", "gdp_growth"]].to_string())
    print("H1 2026:", m9["value"]["2026_H1_c_to_c_pp"])
    print("xcheck vs var 2129:", xcheck)


if __name__ == "__main__":
    main()
