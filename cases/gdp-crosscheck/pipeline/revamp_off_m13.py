"""M-13: ICOR (investment per point of growth), 2001-2025. No pass mark.

One definition, the research's (docs/gdp/research/history.md: "investment as a share of GDP divided by GDP growth"):
  annual ICOR_t = gross fixed capital formation as % of GDP (current prices, year t) / real GDP growth in year t (%);
  period ICOR   = mean investment share / mean growth over the period's years.
BPS: 2001-2010 from the 2000-base tables (share and growth both on that base, D-G1), 2011-2025 from the 2010 base.
A year with growth at or below zero has no meaningful ICOR (2020), so it is left blank and kept out of period means.
WDI (NE.GDI.FTOT.ZS / NY.GDP.MKTP.KD.ZG, saved 2026-10-25) is shown beside it as a source cross-check.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pandas as pd  # noqa: E402

from revamp_off_common import OFFICIAL, WDI_LICENCE, bps_input, sha256_file, write_result  # noqa: E402

H = Path("/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/"
         "scratchpad/gdp-research/history/raw")
PERIODS = [("2001-07", 2001, 2007), ("2008-09", 2008, 2009), ("2010-12", 2010, 2012), ("2013-15", 2013, 2015),
           ("2016-19", 2016, 2019), ("2013-19", 2013, 2019), ("2021-25", 2021, 2025), ("2022-25", 2022, 2025)]


def wdi(code: str) -> pd.Series:
    j = json.loads((H / f"wdi_{code}.json").read_text())
    return pd.Series({int(r["date"]): r["value"] for r in j[1]
                      if r["countryiso3code"] == "IDN" and r["value"] is not None}).sort_index()


def main() -> None:
    e00 = pd.read_csv(OFFICIAL / "bps_gdp_expenditure_2000.csv")
    e00 = e00[e00.period == "A"]
    V0 = e00[e00.price_basis == "current"].pivot(index="year", columns="item_code", values="value")
    K0 = e00[e00.price_basis == "constant_2000"].pivot(index="year", columns="item_code", values="value")
    e10 = pd.read_csv(OFFICIAL / "bps_gdp_expenditure_2010.csv")
    e10 = e10[e10.period == "A"]
    V1 = e10[e10.price_basis == "current"].pivot(index="year", columns="item_code", values="value")
    K1 = e10[e10.price_basis == "constant_2010"].pivot(index="year", columns="item_code", values="value")
    share = pd.concat([(V0[300] / V0[800] * 100).loc[2001:2010], (V1[400] / V1[800] * 100).loc[2011:2025]])
    growth = pd.concat([((K0[800] / K0[800].shift(1) - 1) * 100).loc[2001:2010],
                        ((K1[800] / K1[800].shift(1) - 1) * 100).loc[2011:2025]])
    icor = (share / growth).where(growth > 0)
    w_share, w_growth = wdi("NE.GDI.FTOT.ZS").loc[2001:2025], wdi("NY.GDP.MKTP.KD.ZG").loc[2001:2025]
    w_icor = (w_share / w_growth).where(w_growth > 0)
    t = pd.DataFrame({"bps_gfcf_share_pct": share, "bps_real_growth_pct": growth, "bps_icor": icor,
                      "base": ["2000"] * 10 + ["2010"] * 15,
                      "wdi_gfcf_share_pct": w_share, "wdi_real_growth_pct": w_growth, "wdi_icor": w_icor})
    t.index.name = "year"
    t.round(4).to_csv(OFFICIAL / "icor_annual.csv")

    def period(a, b, s, g):
        yrs = [y for y in range(a, b + 1) if g.get(y, 0) > 0]
        return {"mean_share_pct": round(float(s.loc[yrs].mean()), 2), "mean_growth_pct": round(float(g.loc[yrs].mean()), 2),
                "icor": round(float(s.loc[yrs].mean() / g.loc[yrs].mean()), 2), "years": len(yrs)}

    per = {name: {"BPS": period(a, b, share, growth), "WDI": period(a, b, w_share, w_growth)} for name, a, b in PERIODS}
    rec = {
        "id": "M-13",
        "status": None,
        "outcome": "measured (no pass mark)",
        "value": {"by_period": per, "annual_bps": {int(y): (None if pd.isna(v) else round(float(v), 2))
                                                   for y, v in icor.items()}},
        "ci": None,
        "pass_mark": None,
        "inputs": [bps_input(1624, "2000-base GDP by expenditure, current prices, annual (GFCF item 300)", "2001-2010"),
                   bps_input(1634, "2000-base GDP at constant 2000 prices, annual", "2000-2010"),
                   bps_input(1955, "2010-base GDP by expenditure, current prices, annual (GFCF item 400)", "2011-2025"),
                   bps_input(1956, "2010-base GDP at constant 2010 prices, annual", "2010-2025"),
                   {"dataset": "WDI NE.GDI.FTOT.ZS (gross fixed capital formation, % of GDP) and NY.GDP.MKTP.KD.ZG",
                    "publisher": "World Bank", "vintage": {"lastupdated": "2026-10-08", "saved": "2026-10-25",
                                                           "sha256": {"NE.GDI.FTOT.ZS": sha256_file(H / "wdi_NE.GDI.FTOT.ZS.json"),
                                                                      "NY.GDP.MKTP.KD.ZG": sha256_file(H / "wdi_NY.GDP.MKTP.KD.ZG.json")}},
                    "dates": "2001-2025", "url": "https://api.worldbank.org/v2/country/IDN;VNM;PHL;MYS;THA;IND;CHN/"
                                                 "indicator/{code}?format=json&per_page=2000&date=1960:2026",
                    "licence": WDI_LICENCE}],
        "notes": [
            "ICOR = gross fixed capital formation as a share of GDP at current prices, divided by real GDP growth: "
            "how many points of GDP invested go with one point of growth. Higher means each point of growth took more "
            "investment. The definition is the history research's; BPS's own published ICOR (6.33 for 2023, via "
            "Kontan) uses a different formula and is not reproduced here.",
            "2020 (growth -2.07%) has no meaningful ICOR and is left out of every period mean; 2021's ICOR is high "
            "because growth was a partial rebound.",
            "2001-2010 shares and growth come from BPS's 2000-base series; 2011-2025 from the 2010 base. The 2010 "
            "rebasing raised measured GDP, so shares on the two bases are not strictly comparable. For 2010 itself "
            "the share is kept on the 2000 base so that share and growth share one base (2010 growth exists only on "
            "the 2000 base); WDI uses the 2010-base share for 2010 (31.0% against 32.0%), which is the only year "
            "where the two columns differ.",
            "Status is null: a measure has no pass mark.",
        ],
        "output_table": "data/revamp/official/icor_annual.csv",
    }
    print(write_result("measures", rec))
    print(json.dumps(per, indent=0))
    print(t.round(2).to_string())


if __name__ == "__main__":
    main()
