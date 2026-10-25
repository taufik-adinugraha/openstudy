"""M-12: long-run growth by period, with the range across WDI, IMF WEO, PWT and Maddison. No pass mark.

Reuses the API responses saved by the history research on 25 October 2026 (scratchpad gdp-research/history/raw/):
  WDI NY.GDP.MKTP.KD.ZG (update 2026-10-08), IMF WEO October 2026 NGDP_RPCH (DataMapper), Penn World Table 11.0
  rgdpna via FRED RGDPNAIDA666NRUG, Maddison Project Database 2023 (gdppc x pop).
BPS is shown beside them as the official reference: 2001-2010 from BPS's 2000-base series and 2011-2025 from the
2010 base, joined by growth rates (D-G1); it is not part of the four-source range.
Period averages are compound (geometric) means of annual growth, computed only where a source covers every year of
the period. Periods are the history research's (docs/gdp/research/history.md, section 2.1), plus 2000-12, 2013-19 and
2022-25.
"""

from __future__ import annotations

import csv
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import openpyxl  # noqa: E402
import pandas as pd  # noqa: E402

from revamp_off_common import OFFICIAL, WDI_LICENCE, bps_input, sha256_file, write_result  # noqa: E402

H = Path("/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/"
         "scratchpad/gdp-research/history/raw")
F_WDI, F_IMF = H / "wdi_NY.GDP.MKTP.KD.ZG.json", H / "imf_NGDP_RPCH.json"
F_PWT, F_MPD = H / "fred_RGDPNAIDA666NRUG.csv", H / "mpd" / "mpd2023_web.xlsx"
PERIODS = [("1961-66", 1961, 1966), ("1967-81", 1967, 1981), ("1982-86", 1982, 1986), ("1987-96", 1987, 1996),
           ("1997-98", 1997, 1998), ("1999", 1999, 1999), ("2000-07", 2000, 2007), ("2008-09", 2008, 2009),
           ("2010-12", 2010, 2012), ("2013-15", 2013, 2015), ("2016-19", 2016, 2019), ("2020", 2020, 2020),
           ("2021-25", 2021, 2025), ("1967-96", 1967, 1996), ("2000-12", 2000, 2012), ("2013-19", 2013, 2019),
           ("2022-25", 2022, 2025), ("2013-25", 2013, 2025)]
LAST_ACTUAL = 2025


def wdi() -> pd.Series:
    j = json.loads(F_WDI.read_text())
    return pd.Series({int(r["date"]): r["value"] for r in j[1]
                      if r["countryiso3code"] == "IDN" and r["value"] is not None}).sort_index()


def imf() -> pd.Series:
    v = json.loads(F_IMF.read_text())["values"]["NGDP_RPCH"]["IDN"]
    return pd.Series({int(y): x for y, x in v.items() if int(y) <= LAST_ACTUAL}).sort_index()


def pwt() -> pd.Series:
    rows = list(csv.DictReader(open(F_PWT)))
    lv = pd.Series({int(r["observation_date"][:4]): float(r["RGDPNAIDA666NRUG"]) for r in rows}).sort_index()
    return ((lv / lv.shift(1) - 1) * 100).dropna()


def maddison() -> pd.Series:
    wb = openpyxl.load_workbook(F_MPD, read_only=True, data_only=True)
    ws = wb["Full data"]
    it = ws.iter_rows(values_only=True)
    hdr = [str(h) for h in next(it)]
    ci, yi, gi, pi = (hdr.index(k) for k in ("countrycode", "year", "gdppc", "pop"))
    lv = {}
    for r in it:
        if r[ci] == "IDN" and r[gi] is not None and r[pi] is not None:
            lv[int(r[yi])] = float(r[gi]) * float(r[pi])
    lv = pd.Series(lv).sort_index()
    return ((lv / lv.shift(1) - 1) * 100).dropna()


def bps() -> pd.Series:
    i10 = pd.read_csv(OFFICIAL / "bps_gdp_industry_2010.csv")
    a10 = i10[(i10.item_code == 99003) & (i10.price_basis == "constant_2010") & (i10.period == "A")].set_index("year").value
    e00 = pd.read_csv(OFFICIAL / "bps_gdp_expenditure_2000.csv")
    a00 = e00[(e00.item_code == 800) & (e00.price_basis == "constant_2000") & (e00.period == "A")].set_index("year").value
    g00 = ((a00 / a00.shift(1) - 1) * 100).loc[2001:2010]
    g10 = ((a10 / a10.shift(1) - 1) * 100).loc[2011:2025]
    return pd.concat([g00, g10])


def cagr(g: pd.Series, a: int, b: int):
    yrs = list(range(a, b + 1))
    if not all(y in g.index for y in yrs):
        return None
    f = 1.0
    for y in yrs:
        f *= 1 + g[y] / 100
    return (f ** (1 / len(yrs)) - 1) * 100


def main() -> None:
    src = {"WDI": wdi(), "IMF WEO": imf(), "PWT 11.0": pwt(), "Maddison 2023": maddison()}
    ref = bps()
    rows, out = [], {}
    for name, a, b in PERIODS:
        vals = {k: cagr(s, a, b) for k, s in src.items()}
        have = {k: v for k, v in vals.items() if v is not None}
        lo, hi = (min(have.values()), max(have.values())) if have else (None, None)
        bv = cagr(ref, a, b)
        out[name] = {"years": [a, b], **{k: (None if v is None else round(v, 2)) for k, v in vals.items()},
                     "range_low": None if lo is None else round(lo, 2), "range_high": None if hi is None else round(hi, 2),
                     "spread_pp": None if lo is None else round(hi - lo, 2), "sources_in_range": sorted(have),
                     "BPS (official, 2000 and 2010 bases joined by growth rates)": None if bv is None else round(bv, 2)}
        rows.append({"period": name, **{k: out[name][k] for k in out[name] if k != "years"}})
    pd.DataFrame(rows).to_csv(OFFICIAL / "long_run_growth_by_period.csv", index=False)
    ann = pd.DataFrame({**src, "BPS": ref}).loc[1961:2025]
    ann.index.name = "year"
    ann.round(4).to_csv(OFFICIAL / "long_run_growth_annual_by_source.csv")
    gap = (ann[["WDI", "IMF WEO", "PWT 11.0", "Maddison 2023"]].max(axis=1)
           - ann[["WDI", "IMF WEO", "PWT 11.0", "Maddison 2023"]].min(axis=1))
    rec = {
        "id": "M-12",
        "status": None,
        "outcome": "measured (no pass mark)",
        "value": out,
        "ci": None,
        "pass_mark": None,
        "largest_single_year_spreads_pp": {int(y): round(float(v), 2) for y, v in gap.nlargest(6).items()},
        "inputs": [
            {"dataset": "WDI NY.GDP.MKTP.KD.ZG, GDP growth (annual %)", "publisher": "World Bank",
             "vintage": {"lastupdated": "2026-10-08", "saved": "2026-10-25", "sha256": sha256_file(F_WDI)},
             "dates": "1961-2025",
             "url": "https://api.worldbank.org/v2/country/IDN;VNM;PHL;MYS;THA;IND;CHN/indicator/NY.GDP.MKTP.KD.ZG"
                    "?format=json&per_page=2000&date=1960:2026", "licence": WDI_LICENCE},
            {"dataset": "IMF World Economic Outlook, October 2026, NGDP_RPCH (real GDP growth)", "publisher": "IMF",
             "vintage": {"last_modified": "2026-10-08", "saved": "2026-10-25", "sha256": sha256_file(F_IMF)},
             "dates": f"1980-{LAST_ACTUAL} (projections after {LAST_ACTUAL} not used)",
             "url": "https://www.imf.org/external/datamapper/api/v1/NGDP_RPCH/IDN/VNM/PHL/MYS/THA/IND/CHN",
             "licence": "IMF terms of use (free reuse with citation; not re-checked)"},
            {"dataset": "Penn World Table 11.0 rgdpna (real GDP at constant national prices) via FRED "
                        "RGDPNAIDA666NRUG", "publisher": "Groningen Growth and Development Centre; FRED (St. Louis Fed)",
             "vintage": {"saved": "2026-10-25", "sha256": sha256_file(F_PWT)}, "dates": "1960-2023",
             "url": "https://fred.stlouisfed.org/graph/fredgraph.csv?id=RGDPNAIDA666NRUG",
             "licence": "PWT CC BY 4.0; FRED terms"},
            {"dataset": "Maddison Project Database 2023 (gdppc x pop)", "publisher": "Bolt and van Zanden, Groningen",
             "vintage": {"version": "DataverseNL v1, released 2024-04-26", "sha256": sha256_file(F_MPD)},
             "dates": "to 2022", "url": "https://dataverse.nl/api/access/datafile/421302 (doi:10.34894/INZBF2)",
             "licence": "CC BY 4.0"},
            bps_input(1634, "2000-base GDP at constant 2000 prices, annual (growth 2001-2010)", "2000-2010"),
            bps_input(65, "2010-base GDP at constant 2010 prices, annual (growth 2011-2025)", "2010-2025")],
        "notes": [
            "Compound average of annual growth; a source enters a period only if it covers every year of it, so "
            "Maddison (to 2022), PWT (to 2023) and the IMF (from 1981) drop out of periods they do not cover.",
            "PWT and Maddison growth rates are computed from their levels (Maddison: GDP per person x population).",
            "BPS is the official reference beside the range: 2001-2010 from the 2000-base series and 2011-2025 from "
            "the 2010 base, joined by growth rates, never levels (D-G1). Its first growth rate is 2001 (the 2000-base "
            "table starts in 2000), so periods starting in 2000 or earlier have no BPS value.",
            "Status is null: a measure has no pass mark.",
        ],
        "output_tables": ["data/revamp/official/long_run_growth_by_period.csv",
                          "data/revamp/official/long_run_growth_annual_by_source.csv"],
    }
    print(write_result("measures", rec))
    print(pd.DataFrame(rows).to_string())
    print(rec["largest_single_year_spreads_pp"])


if __name__ == "__main__":
    main()
