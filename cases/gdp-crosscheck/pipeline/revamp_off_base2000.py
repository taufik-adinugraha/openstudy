"""D-G1: growth rates from BPS's 2000-base series for 2001-2010, for any check that needs those years.

Writes data/revamp/official/bps_growth_2000base_2001_2010.csv (annual, and quarterly year-on-year) for GDP, the
spending components, private domestic demand (household consumption + GFCF, D-G2) and the nine 2000-base industry
sectors, all at constant 2000 prices; and data/revamp/official/bps_growth_bases_overlap_2011_2014.csv, where both
bases exist, for the record. The two bases are joined by growth rates, never levels (D-G1). Annual figures are BPS's
own annual rows ("Jumlah"/"Tahunan"), which equal the sums of the quarters.
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pandas as pd  # noqa: E402

from revamp_off_common import OFFICIAL  # noqa: E402

SPEND00 = {800: "gdp", 100: "household_consumption", 200: "government_consumption", 300: "gfcf", 500: "exports",
           600: "imports"}
SPEND10 = {800: "gdp", 100: "household_consumption", 300: "government_consumption", 400: "gfcf", 600: "exports",
           700: "imports"}
SECT00 = {991: "gdp_production_side", 100: "agriculture", 200: "mining", 300: "manufacturing", 400: "utilities",
          500: "construction", 600: "trade_hotels_restaurants", 700: "transport_communication",
          800: "finance_real_estate_business", 900: "services"}
QN = {"Q1": 1, "Q2": 2, "Q3": 3, "Q4": 4}


def table(path: str, price: str) -> tuple[pd.DataFrame, pd.DataFrame]:
    d = pd.read_csv(OFFICIAL / path)
    d = d[d.price_basis == price]
    A = d[d.period == "A"].pivot(index="year", columns="item_code", values="value")
    q = d[d.period.isin(QN)].copy()
    q["q"] = q.period.map(QN)
    Q = q.pivot_table(index=["year", "q"], columns="item_code", values="value").sort_index()
    return A, Q


def main() -> None:
    eA, eQ = table("bps_gdp_expenditure_2000.csv", "constant_2000")
    iA, iQ = table("bps_gdp_industry_2000.csv", "constant_2000")
    for M in (eA, eQ):
        M["pdd"] = M[100] + M[300]
    rows = []
    for M, lag, freq in ((eA, 1, "annual"), (eQ, 4, "quarterly_yoy")):
        for code, name in {**SPEND00, "pdd": "private_domestic_demand"}.items():
            g = (M[code] / M[code].shift(lag) - 1) * 100
            for k, v in g.dropna().items():
                y, q = (k, None) if lag == 1 else k
                if 2001 <= y <= 2010:
                    rows.append({"series": name, "side": "expenditure", "frequency": freq, "year": y, "quarter": q,
                                 "growth_pct": round(float(v), 6)})
    for M, lag, freq in ((iA, 1, "annual"), (iQ, 4, "quarterly_yoy")):
        for code, name in SECT00.items():
            g = (M[code] / M[code].shift(lag) - 1) * 100
            for k, v in g.dropna().items():
                y, q = (k, None) if lag == 1 else k
                if 2001 <= y <= 2010:
                    rows.append({"series": name, "side": "industry", "frequency": freq, "year": y, "quarter": q,
                                 "growth_pct": round(float(v), 6)})
    out = pd.DataFrame(rows)
    # BPS's own published 2000-base growth, for a check of the arithmetic. The old tables publish it rounded: var 9
    # (industry side) to whole numbers, var 1655 (spending side) to one decimal; check against var 1655.
    pub = pd.read_csv(OFFICIAL / "bps_gdp_growth_expenditure_2000.csv")
    pub = pub[(pub.item_code == 800) & (pub.measure == "growth_yoy") & (pub.period == "A")].set_index("year").value
    mine = out[(out.series == "gdp") & (out.frequency == "annual")].set_index("year").growth_pct
    diff = (mine.round(1) - pub.reindex(mine.index)).abs().max()
    prod = out[(out.series == "gdp_production_side") & (out.frequency == "annual")].set_index("year").growth_pct
    assert diff < 0.051, diff
    assert (prod - mine).abs().max() < 0.001
    out.to_csv(OFFICIAL / "bps_growth_2000base_2001_2010.csv", index=False)
    print(f"rows {len(out)}; max |ours rounded to 1 dp - BPS published (var 1655, 1 dp)| = {diff:.3f}; "
          f"production and spending sides give the same GDP growth")

    # overlap of the two bases, 2011-2014 (annual), for the record
    nA, _ = table("bps_gdp_expenditure_2010.csv", "constant_2010")
    nA["pdd"] = nA[100] + nA[400]
    ov = []
    for (c0, name), c1 in zip({**SPEND00, "pdd": "private_domestic_demand"}.items(), list(SPEND10) + ["pdd"]):
        g0 = (eA[c0] / eA[c0].shift(1) - 1) * 100
        g1 = (nA[c1] / nA[c1].shift(1) - 1) * 100
        for y in range(2011, 2015):
            ov.append({"series": name, "year": y, "growth_2000_base_pct": round(float(g0[y]), 4),
                       "growth_2010_base_pct": round(float(g1[y]), 4)})
    ov = pd.DataFrame(ov)
    ov.to_csv(OFFICIAL / "bps_growth_bases_overlap_2011_2014.csv", index=False)
    print(out[(out.frequency == "annual") & (out.side == "expenditure")].pivot(index="year", columns="series",
                                                                                values="growth_pct").round(2))
    print(ov[ov.series.isin(["gdp", "private_domestic_demand"])].to_string())


if __name__ == "__main__":
    main()
