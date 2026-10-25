"""M-10: real gross domestic income (GDI) and real GNI per person, 2010-2025. No pass mark.

Two versions, side by side:
  WDI      as the World Bank publishes them (update of 2026-10-08): NY.GDP.PCAP.KN, NY.GDY.TOTL.KN / SP.POP.TOTL,
           NY.GNP.PCAP.KN (constant 2010 rupiah; WDI's constant GDP is BPS's 2010-base GDP exactly).
  BPS+BI   built here: real GDI = BPS real GDP + trading gain, the trading gain = exports at current prices deflated
           by BPS's implicit import deflator, less exports at constant prices (WDI's own definition, which this
           reproduces to the rupiah); real GNI = real GDI + Bank Indonesia's net primary income (balance of payments,
           SEKI table V.1, US$ millions) converted at WDI's annual average exchange rate and valued at the same import
           deflator. Both divided by WDI's mid-year population.
Choices fixed before any result was computed: the import deflator as the one numeraire (WDI's convention for the
trading gain; WDI's own real GNI implies a deflator close to it); annual BI totals converted at annual average rates.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pandas as pd  # noqa: E402
import xlrd  # noqa: E402

from revamp_off_common import OFFICIAL, RAW, WDI_LICENCE, bps_input, sha256_file, write_result  # noqa: E402

BI_XLS = RAW / "bi" / "TABEL5_1.xls"


def bi_primary_income() -> tuple[pd.Series, pd.Series, dict]:
    """Annual and quarterly net primary income, US$ millions, from SEKI V.1 sheet '5.1' (2010 onward)."""
    sh = xlrd.open_workbook(str(BI_XLS)).sheet_by_name("5.1")
    row = next(r for r in range(sh.nrows) if str(sh.cell_value(r, 2)).strip().startswith("C. Pendapatan Primer"))
    q_cols = [c for c in range(sh.ncols) if str(sh.cell_value(5, c)).strip().rstrip("*") == "Q1"]
    annual, quarterly, flags = {}, {}, {}
    for i, c in enumerate(q_cols):
        y = 2010 + i
        for k in range(4):
            lab = str(sh.cell_value(5, c + k)).strip()
            v = sh.cell_value(row, c + k)
            if lab.rstrip("*") == f"Q{k + 1}" and isinstance(v, float):
                quarterly[(y, k + 1)] = v
                if "*" in lab:
                    flags[f"{y} Q{k + 1}"] = lab
        if all((y, k) in quarterly for k in (1, 2, 3, 4)):
            annual[y] = sum(quarterly[(y, k)] for k in (1, 2, 3, 4))
            # the sheet prints the year's total after Q4 (one year has a blank column first): it must agree
            nxt = q_cols[i + 1] if i + 1 < len(q_cols) else sh.ncols
            totals = [sh.cell_value(row, cc) for cc in range(c + 4, nxt)
                      if isinstance(sh.cell_value(row, cc), float) and str(sh.cell_value(5, cc)).strip() == ""]
            assert len(totals) == 1 and abs(totals[0] - annual[y]) < 0.05, (y, totals, annual[y])
    return pd.Series(annual), pd.Series(quarterly), flags


def growth(s: pd.Series) -> pd.Series:
    return (s / s.shift(1) - 1) * 100


def cagr(s: pd.Series, a: int, b: int) -> float:
    return ((s.loc[b] / s.loc[a - 1]) ** (1 / (b - a + 1)) - 1) * 100


def main() -> None:
    w = pd.read_csv(OFFICIAL / "wdi_idn_income.csv").pivot(index="year", columns="indicator", values="value")
    ex = pd.read_csv(OFFICIAL / "bps_gdp_expenditure_2010.csv")
    A = ex[ex.period == "A"]
    V = A[A.price_basis == "current"].pivot(index="year", columns="item_code", values="value") * 1e9
    K = A[A.price_basis == "constant_2010"].pivot(index="year", columns="item_code", values="value") * 1e9
    yrs = list(range(2010, 2026))
    pop = w["SP.POP.TOTL"].loc[yrs]
    p_m = V[700] / K[700]
    trading_gain = V[600] / p_m - K[600]
    gdi = K[800] + trading_gain
    npi_usd, npi_q, flags = bi_primary_income()
    fx = w["PA.NUS.FCRF"]
    npi_idr = npi_usd * 1e6 * fx
    gni = gdi + npi_idr / p_m

    t = pd.DataFrame(index=yrs)
    t["population_wdi"] = pop
    t["wdi_gdp_pc"] = w["NY.GDP.PCAP.KN"]
    t["wdi_gdi_pc"] = w["NY.GDY.TOTL.KN"] / pop
    t["wdi_gni_pc"] = w["NY.GNP.PCAP.KN"]
    t["bps_gdp_pc"] = K[800] / pop
    t["bps_gdi_pc"] = gdi / pop
    t["bpsbi_gni_pc"] = gni / pop
    t["trading_gain_pct_gdp"] = trading_gain / K[800] * 100
    t["bi_net_primary_income_usd_mn"] = npi_usd
    t["bi_net_primary_income_pct_gdp_current"] = npi_idr / V[800] * 100
    t["wdi_net_primary_income_pct_gdp_current"] = w["NY.GSR.NFCY.CN"] / w["NY.GDP.MKTP.CN"] * 100
    for c in ("wdi_gdp_pc", "wdi_gdi_pc", "wdi_gni_pc", "bps_gdp_pc", "bps_gdi_pc", "bpsbi_gni_pc"):
        t["growth_" + c] = growth(t[c])
    t.index.name = "year"
    t.round(6).to_csv(OFFICIAL / "real_gdi_gni_per_person.csv")

    # cross-checks of the construction against WDI
    tt_ratio = (trading_gain / w["NY.TTF.GNFS.KN"]).loc[2011:2025]
    npi_ratio = (npi_idr / w["NY.GSR.NFCY.CN"]).loc[yrs]

    per = {"2011-2019": (2011, 2019), "2022-2025": (2022, 2025), "2011-2025": (2011, 2025), "2020-2025": (2020, 2025)}
    summ = {}
    for name, (a, b) in per.items():
        summ[name] = {c: round(cagr(t[c], a, b), 3) for c in ("wdi_gdp_pc", "wdi_gdi_pc", "wdi_gni_pc", "bps_gdp_pc",
                                                              "bps_gdi_pc", "bpsbi_gni_pc")}
    bpop = pd.read_csv(OFFICIAL / "bps_population_midyear.csv").set_index("year").value
    pop_check = {"bps_midyear_growth_2015_2025_pct_a_year": round(((bpop.loc[2025] / bpop.loc[2015]) ** 0.1 - 1) * 100, 3),
                 "wdi_growth_2015_2025_pct_a_year": round(((pop.loc[2025] / pop.loc[2015]) ** 0.1 - 1) * 100, 3),
                 "bps_growth_2019_2020_pct": round((bpop.loc[2020] / bpop.loc[2019] - 1) * 100, 3),
                 "why_wdi_is_the_denominator": (
                     "BPS's mid-year series (var 1975) joins sources, as its own note says: the 2015-2045 projection "
                     "for 2015-2019, the 2020 census for 2020, an interim projection for 2021-2022 and the "
                     "census-based 2020-2050 projection for 2023-2025. The 2020 census raised the level, so its "
                     "growth across 2019-2020 mixes a revision with population change. WDI's series is one "
                     "consistent estimate. Per-person growth is about 0.2 points a year lower over 2015-2025 if BPS's "
                     "joined series is used instead."),
                 "bps_2026_cell_unit": "BPS serves the 2026 cell in persons (287,198,383), not thousands; unused"}
    rec = {
        "id": "M-10",
        "status": None,
        "outcome": "measured (no pass mark)",
        "value": {"per_person_growth_pct_a_year": summ,
                  "levels_2025_rupiah_2010_prices": {c: round(float(t.at[2025, c])) for c in
                                                     ("wdi_gdp_pc", "wdi_gdi_pc", "wdi_gni_pc", "bps_gdp_pc",
                                                      "bps_gdi_pc", "bpsbi_gni_pc")},
                  "annual_growth_pct": {int(y): {c.replace("growth_", ""): round(float(t.at[y, c]), 3)
                                                 for c in t.columns if c.startswith("growth_")}
                                        for y in range(2011, 2026)},
                  "trading_gain_pct_gdp": {int(y): round(float(v), 3) for y, v in t["trading_gain_pct_gdp"].items()},
                  "net_primary_income_pct_gdp_bi": {int(y): round(float(v), 3) for y, v in
                                                    t["bi_net_primary_income_pct_gdp_current"].items()}},
        "ci": None,
        "pass_mark": None,
        "which_sources": {
            "real_gdp_and_gdi": "BPS (expenditure tables at current and constant 2010 prices) and WDI; the two agree "
                                "exactly, because WDI's trading gain is BPS's own export and import data deflated as "
                                "described",
            "net_primary_income": "Bank Indonesia's balance of payments (SEKI table V.1, reachable 2026-10-25) for the "
                                  "BPS+BI version; WDI's NY.GNP series for the WDI version",
            "population": "WDI SP.POP.TOTL (BPS's mid-year population, var 1975, has no 2011-2014 values; its "
                          "2015-2025 growth is shown beside WDI's in population_check)"},
        "construction_checks": {
            "trading_gain_bps_over_wdi_max_abs_deviation": round(float((tt_ratio - 1).abs().max()), 8),
            "bi_net_primary_income_in_rupiah_over_wdi": {int(y): round(float(v), 4) for y, v in npi_ratio.items()}},
        "population_check": pop_check,
        "bi_preliminary_flags": flags,
        "inputs": [
            bps_input(1955, "GDP by expenditure, current prices, annual", "2010-2025"),
            bps_input(1956, "GDP by expenditure, constant 2010 prices, annual", "2010-2025"),
            bps_input(1975, "mid-year population (check only)", "2010, 2015-2025"),
            {"dataset": "SEKI table V.1 Neraca Pembayaran Indonesia: Ringkasan, row 'C. Pendapatan Primer'",
             "publisher": "Bank Indonesia", "vintage": {"file_saved": "2026-10-25", "sha256": sha256_file(BI_XLS),
                                                         "workbook_last_saved": "2026-08-20 (file properties)"},
             "dates": "2010 Q1-2026 Q2 (2025 preliminary *, 2026 Q2 very preliminary **)",
             "url": "https://www.bi.go.id/SEKI/tabel/TABEL5_1.xls", "licence": "Bank Indonesia terms (not checked)"},
            {"dataset": "World Development Indicators: NY.GDP.PCAP.KN, NY.GDY.TOTL.KN, NY.TTF.GNFS.KN, NY.GNP.PCAP.KN, "
                        "NY.GNP.MKTP.KN, NY.GSR.NFCY.CN, NY.GDP.MKTP.CN, SP.POP.TOTL, PA.NUS.FCRF",
             "publisher": "World Bank", "vintage": "lastupdated 2026-10-08, pulled 2026-10-25",
             "dates": "2000-2025 (GNI constant: 2010-2025)",
             "url": "https://api.worldbank.org/v2/country/IDN/indicator/{code}?format=json", "licence": WDI_LICENCE}],
        "notes": [
            "Real GDI adds the trading gain to real GDP: what the year's output can buy once export prices are "
            "compared with import prices. Real GNI then adds net primary income from abroad (mostly profits and "
            "interest paid to foreign owners, so it is negative for Indonesia).",
            "WDI defines its terms-of-trade adjustment as 'the capacity to import (current price value of exports of "
            "goods and services deflated by the import price index) less exports of goods and services in constant "
            "prices'; the BPS figures give the same numbers to the rupiah.",
            "WDI's constant-price GNI equals its GDI plus net primary income deflated by an index WDI does not state; "
            "the implied index is close to, but not the same as, BPS's import deflator. The BPS+BI version uses the "
            "import deflator.",
            "BI's annual net primary income is converted at WDI's annual average exchange rate (PA.NUS.FCRF).",
            "Status is null: a measure has no pass mark.",
        ],
        "output_table": "data/revamp/official/real_gdi_gni_per_person.csv",
    }
    print(write_result("measures", rec))
    print(json.dumps({k: rec[k] for k in ("construction_checks", "population_check")}, indent=1))
    print(json.dumps(summ, indent=1))
    print(t[[c for c in t.columns if c.startswith("growth_")] + ["trading_gain_pct_gdp",
                                                                  "bi_net_primary_income_pct_gdp_current"]].round(2).to_string())


if __name__ == "__main__":
    main()
