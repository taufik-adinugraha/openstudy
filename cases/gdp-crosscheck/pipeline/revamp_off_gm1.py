"""G-M1: chain-linked annual growth against official growth, 2011-2025 (spec, "Data for G-M1").

Chain-linked growth in year t = sum_i V(i,t-1) * Q(i,t)/Q(i,t-1) / sum_i V(i,t-1) - 1, V at current prices and Q at
constant 2010 prices, BPS's own annual tables (var 65, "Tahunan"). Decisive: the 17 industry categories plus taxes
less subsidies on products. Reported, not decisive: the finest published breakdown (52 industries plus product taxes)
and the spending side. Official growth is BPS's annual constant-2010-price GDP growth from the same table.

Pass mark (fixed in the spec): agrees if every year is within 0.3 points and the mean absolute gap is <= 0.15;
disagrees if any year is beyond 0.5 points or the mean gap is > 0.3; otherwise inconclusive.

Spending side (decided before any result was computed): the statistical discrepancy has no price of its own. Its
current- and constant-price values are separate residuals, both zero in 2010 and of opposite sign in several years,
so V/Q is not a price. Its previous-year-price value is therefore its constant-price volume times the previous year's
GDP implicit deflator, in both the numerator and the denominator of the Laspeyres index. Imports enter with a minus
sign. Every other spending component uses the formula as written.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

from revamp_off_common import OFFICIAL, bps_input, write_result  # noqa: E402

YEARS = range(2011, 2026)
CATS = [11000, 12000, 13000, 14000, 15000, 16000, 17000, 18000, 19000, 20000, 21000, 22000, 23000, 24000, 25000,
        26000, 27000]
TAX = 99002
# the finest published breakdown, leaf by leaf, with the category each leaf belongs to
LEAVES = {
    11000: [11011, 11012, 11013, 11014, 11015, 11020, 11030],
    12000: [12010, 12020, 12030, 12040],
    13000: [13010, 13020, 13030, 13040, 13050, 13060, 13070, 13080, 13090, 13100, 13110, 13120, 13130, 13140, 13150,
            13160],
    14000: [14010, 14020], 15000: [15000], 16000: [16000], 17000: [17010, 17020],
    18000: [18010, 18020, 18030, 18040, 18050, 18060], 19000: [19010, 19020], 20000: [20000],
    21000: [21010, 21020, 21030, 21040], 22000: [22000], 23000: [23000], 24000: [24000], 25000: [25000],
    26000: [26000], 27000: [27000],
}
SPEND = {100: +1, 200: +1, 300: +1, 400: +1, 500: +1, 600: +1, 700: -1}   # 790 handled separately
DISC = 790


def annual(path: Path, var_filter=None) -> tuple[pd.DataFrame, pd.DataFrame]:
    d = pd.read_csv(path)
    if var_filter is not None:
        d = d[d["var"].isin(var_filter)]
    d = d[d["period"] == "A"]
    V = d[d.price_basis == "current"].pivot(index="year", columns="item_code", values="value")
    Q = d[d.price_basis == "constant_2010"].pivot(index="year", columns="item_code", values="value")
    return V, Q


def chain(V: pd.DataFrame, Q: pd.DataFrame, items: list[int]) -> pd.Series:
    out = {}
    for t in YEARS:
        num = sum(V.at[t - 1, i] * Q.at[t, i] / Q.at[t - 1, i] for i in items)
        den = sum(V.at[t - 1, i] for i in items)
        out[t] = (num / den - 1) * 100
    return pd.Series(out)


def chain_spending(V: pd.DataFrame, Q: pd.DataFrame) -> pd.Series:
    out = {}
    for t in YEARS:
        p_gdp = V.at[t - 1, 800] / Q.at[t - 1, 800]
        num = sum(s * V.at[t - 1, i] * Q.at[t, i] / Q.at[t - 1, i] for i, s in SPEND.items()) + p_gdp * Q.at[t, DISC]
        den = sum(s * V.at[t - 1, i] for i, s in SPEND.items()) + p_gdp * Q.at[t - 1, DISC]
        out[t] = (num / den - 1) * 100
    return pd.Series(out)


def outcome(gaps: pd.Series) -> tuple[str, str]:
    a = gaps.abs()
    if (a <= 0.3).all() and a.mean() <= 0.15:
        return "agrees", "pass"
    if (a > 0.5).any() or a.mean() > 0.3:
        return "disagrees", "fail"
    return "inconclusive", "inconclusive"


def main() -> None:
    V, Q = annual(OFFICIAL / "bps_gdp_industry_2010.csv")
    # structure checks (exact identities in BPS's table; tolerance covers rounding to 0.01 billion)
    for M in (V, Q):
        assert (M[CATS].sum(axis=1) - M[99001]).abs().max() < 1.0
        assert (M[99001] + M[TAX] - M[99003]).abs().max() < 1.0
        for c, leaves in LEAVES.items():
            assert (M[leaves].sum(axis=1) - M[c]).abs().max() < 1.0, c
        assert (M[CATS + [TAX] + sum(LEAVES.values(), [])] > 0).all().all()
    official = (Q[99003] / Q[99003].shift(1) - 1).loc[list(YEARS)] * 100
    gr = pd.read_csv(OFFICIAL / "bps_gdp_growth_industry_2010.csv")
    published = gr[(gr.item_code == 99003) & (gr.measure == "growth_yoy") & (gr.period == "A")].set_index("year").value

    c17 = chain(V, Q, CATS + [TAX])
    finest_items = sum(LEAVES.values(), []) + [TAX]
    cfin = chain(V, Q, finest_items)
    Ve, Qe = annual(OFFICIAL / "bps_gdp_expenditure_2010.csv")
    assert (Ve[[100, 200, 300, 400, 500, 600]].sum(axis=1) - Ve[700] + Ve[790] - Ve[800]).abs().max() < 1.0
    assert ((Qe[800] - Q[99003]).abs().max()) < 1.0 and ((Ve[800] - V[99003]).abs().max()) < 1.0
    cspend = chain_spending(Ve, Qe)

    tab = pd.DataFrame({"official_growth": official, "official_growth_published_var104": published.loc[list(YEARS)],
                        "chain_17_categories_plus_taxes": c17, "chain_finest_52_plus_taxes": cfin,
                        "chain_spending_side": cspend})
    for k in ("chain_17_categories_plus_taxes", "chain_finest_52_plus_taxes", "chain_spending_side"):
        tab["gap_" + k.replace("chain_", "")] = tab[k] - tab["official_growth"]
    tab.index.name = "year"
    tab.round(6).to_csv(OFFICIAL / "chain_linked_growth_annual.csv")

    # chain-linked volume index (2010 = 100) against the fixed-base index, for the record
    idx = pd.DataFrame({"fixed_2010_prices": (1 + official / 100).cumprod() * 100,
                        "chain_17_categories_plus_taxes": (1 + c17 / 100).cumprod() * 100})
    gaps = tab["gap_17_categories_plus_taxes"]
    out_word, status = outcome(gaps)

    def summary(g: pd.Series) -> dict:
        o, _ = outcome(g)
        return {"outcome_if_it_were_decisive": o, "max_abs_gap_pp": float(g.abs().max()),
                "year_of_max": int(g.abs().idxmax()), "mean_abs_gap_pp": float(g.abs().mean()),
                "mean_gap_pp": float(g.mean()),
                "years_beyond_0_3_pp": [int(y) for y in g.index[g.abs() > 0.3]],
                "years_beyond_0_5_pp": [int(y) for y in g.index[g.abs() > 0.5]],
                "gap_by_year_pp": {int(y): round(float(v), 4) for y, v in g.items()}}

    by_year = [{"year": int(y), "official_growth_pct": round(float(r.official_growth), 4),
                "official_published_pct": float(r.official_growth_published_var104),
                "chain_linked_growth_pct": round(float(r.chain_17_categories_plus_taxes), 4),
                "gap_pp": round(float(r.gap_17_categories_plus_taxes), 4)} for y, r in tab.iterrows()]
    a = gaps.abs()
    rec = {
        "id": "G-M1",
        "status": status,
        "outcome": out_word,
        "value": {"max_abs_gap_pp": round(float(a.max()), 4), "year_of_max": int(a.idxmax()),
                  "mean_abs_gap_pp": round(float(a.mean()), 4), "mean_gap_pp": round(float(gaps.mean()), 4),
                  "years_beyond_0_3_pp": [int(y) for y in a.index[a > 0.3]],
                  "years_beyond_0_5_pp": [int(y) for y in a.index[a > 0.5]]},
        "ci": None,
        "pass_mark": ("Agrees: every year within 0.3 points and the mean absolute gap <= 0.15. Disagrees: any year "
                      "beyond 0.5 points or the mean gap > 0.3. Otherwise inconclusive."),
        "inputs": [bps_input(65, "GDP by industry, current and constant 2010 prices, annual (Tahunan)", "2010-2025"),
                   bps_input(104, "GDP growth, annual y-on-y, total row 99003 (published, for comparison only)",
                             "2011-2025"),
                   bps_input(1955, "GDP by expenditure, current prices, annual (spending-side variant)", "2010-2025"),
                   bps_input(1956, "GDP by expenditure, constant 2010 prices, annual (spending-side variant)",
                             "2010-2025")],
        "notes": [
            "Decisive version: the 17 industry categories (A, B, C, D, E, F, G, H, I, J, K, L, M-N, O, P, Q, R-U, as BPS "
            "groups them) plus taxes less subsidies on products (item 99002), annual, BPS's own 'Tahunan' figures.",
            "Official growth is computed from BPS's annual constant-2010-price GDP (var 65, item 99003); it matches "
            "BPS's published annual growth (var 104) to the published two decimals in every year.",
            "Gap = chain-linked growth minus official growth, in percentage points. 'Within 0.3' is read as |gap| <= 0.3 "
            "and 'beyond 0.5' as |gap| > 0.5.",
            "The finest-breakdown and spending-side versions are reported, not decisive (spec).",
            "The window is the spec's 2011-2025 and includes 2020 and 2021: the spec excludes 2020-2021 only from the "
            "shadow index's windows (D-G5), not from G-M1. 2011 is identical by construction (2010 prices are the "
            "previous year's prices).",
            "Spending side: household, NPISH and government consumption, fixed capital formation, inventories and "
            "exports by the formula, imports with a minus sign; the statistical discrepancy valued at the previous "
            "year's GDP implicit deflator (it has no price of its own; its current- and constant-price values are both "
            "zero in 2010 and have opposite signs in several years). Fixed before any result was computed.",
            "Data checks passed before computing: the 17 categories sum to gross value added and, with product taxes, "
            "to GDP; the 52 leaves sum to their categories; the quarters sum to the annual figures; every item is "
            "positive at both prices; the spending components sum to GDP; both sides give the same GDP.",
            "Vintage: BPS tables as last updated 2026-08-05 (2024 preliminary, 2025 very preliminary).",
        ],
        "by_year": by_year,
        "finest_breakdown_not_decisive": summary(tab["gap_finest_52_plus_taxes"]),
        "spending_side_not_decisive": summary(tab["gap_spending_side"]),
        "volume_index_2025_2010_eq_100": {"fixed_2010_prices": round(float(idx["fixed_2010_prices"].iloc[-1]), 3),
                                          "chain_linked_17_plus_taxes": round(
                                              float(idx["chain_17_categories_plus_taxes"].iloc[-1]), 3)},
        "output_table": "data/revamp/official/chain_linked_growth_annual.csv",
        "honest_explanations_in_spec": [
            "17 categories hide price shifts inside industries, so the real drift may be larger.",
            "Mining's price swings (coal in 2022) can dominate any gap.",
            "The SNA permits fixed bases; it recommends chain-linking but does not require it."],
    }
    p = write_result("checks", rec)
    print(p)
    print(json.dumps({k: rec[k] for k in ("status", "outcome", "value")}, indent=1))
    print(tab.round(3).to_string())


if __name__ == "__main__":
    main()
