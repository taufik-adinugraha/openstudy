"""Synthetic tests of the checks' own arithmetic: aggregation, windows, partner and chapter matching, constant dollars,
quarters, shortlists, the BPS data layer, the edition check, the BACI pass and the complexity step.

    cd cases/trade-complexity/pipeline && python -m pytest -q -p no:cacheprovider tests

Every number here is made up; no real input is read.
"""
import io
import json
import math
import sys
import zipfile
from pathlib import Path

import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import tr_common as tc  # noqa: E402
import tr_rules as R  # noqa: E402


# ── TR-1b ────────────────────────────────────────────────────────────────────────────────────────────────────
def _tr1b_fixture(bps_china_x=25.0):
    rows = []
    iso3 = {360: "IDN", 156: "CHN", 392: "JPN", 842: "USA", 458: "MYS", 702: "SGP", 76: "BRA"}
    for t in range(2002, 2025):
        # exports from IDN: CHN 25, JPN 10, USA 10, MYS 5, SGP 5, BRA 45 (of 100); chapters for the non-oil pairs
        for j, v, k in ((156, 25, "720260"), (392, 10, "270112"), (842, 10, "151190"), (458, 5, "850760"),
                        (702, 5, "270900"), (76, 45, "640399")):
            rows.append({"t": t, "i": 360, "j": j, "k": k, "v": float(v), "q": 1.0})
        for i, v in ((156, 30), (392, 70)):
            rows.append({"t": t, "i": i, "j": 360, "k": "847130", "v": float(v), "q": 1.0})
    bx = pd.DataFrame(rows)
    bps_x = {"tiongkok": {y: bps_china_x for y in range(2000, 2026)}, "jepang": {y: 10.0 for y in range(2000, 2026)},
             "amerika serikat": {y: 10.0 for y in range(2000, 2026)}, "asean": {y: 10.0 for y in range(2000, 2026)},
             "jumlah": {y: 100.0 for y in range(2000, 2026)}}
    bps_m = {"tiongkok": {y: 30.0 for y in range(2017, 2026)}, "jumlah": {y: 100.0 for y in range(2017, 2026)}}
    # non-oil BACI total = 95 (2709 excluded): ch72 25/95, ch27 (270112) 10/95, ch15 10/95, ch85 5/95, ch64 45/95
    brs = []
    for y in (2015, 2020, 2024):
        for ch, v in (("64", 45.0), ("72", 25.0), ("27", 10.0), ("15", 10.0), ("85", 5.0), ("03", 1.0)):
            brs.append({"release_year": str(y), "hs2": ch, "value_jan_dec_musd": str(v), "nonmigas_total_musd": "95"})
    return bx, iso3, bps_x, bps_m, brs


def test_tr1b_pairs_and_agreement():
    import tr_check_basket as b
    r = b.compute_tr1b(*_tr1b_fixture())
    assert len(r["pairs"]) == 115 and r["n_agree"] == 115 and r["status"] == R.TR1B_LABELS[0]
    p = {x["id"]: x for x in r["pairs"]}
    assert p["exports ASEAN 2010"]["baci"] == pytest.approx(10.0)          # MYS 5 + SGP 5 of 100
    assert p["imports China 2020"]["baci"] == pytest.approx(30.0)
    assert p["non-oil-and-gas chapter 72 2015"]["baci"] == pytest.approx(100 * 25 / 95)
    assert "non-oil-and-gas chapter 03 2015" not in p                     # only the five largest
    r = b.compute_tr1b(*_tr1b_fixture(bps_china_x=27.01))                  # China's 23 export pairs now differ
    assert r["n_agree"] == 92 and r["status"] == R.TR1B_LABELS[1] and len(r["differing"]) == 23


# ── TR-1a ────────────────────────────────────────────────────────────────────────────────────────────────────
def test_tr1a_window_sums_and_delta():
    import tr_check_basket as b
    bec = {"260400": "21", "720260": "22", "870323": "51", "999999": "7"}
    rows = []
    for t in (2000, 2001, 2002):
        rows += [{"t": t, "k": "260400", "v": 60.0, "q": 1.0}, {"t": t, "k": "720260", "v": 30.0, "q": 1.0},
                 {"t": t, "k": "870323", "v": 10.0, "q": 1.0}]
    for t in (2022, 2023, 2024):
        rows += [{"t": t, "k": "260400", "v": 40.0, "q": 1.0}, {"t": t, "k": "720260", "v": 40.0, "q": 1.0},
                 {"t": t, "k": "870323", "v": 10.0, "q": 1.0}, {"t": t, "k": "999999", "v": 5.0, "q": 1.0},
                 {"t": t, "k": "123456", "v": 5.0, "q": 1.0}]
    r = b.compute_tr1a(pd.DataFrame(rows), bec)
    assert r["before"]["S"] == pytest.approx(40.0) and r["after"]["S"] == pytest.approx(50.0)
    assert r["delta_pts"] == pytest.approx(10.0) and r["status"] == R.TR1A_LABELS[0]
    assert r["after"]["bec7_pct"] == pytest.approx(5.0) and r["after"]["unmapped_pct"] == pytest.approx(5.0)


def test_bec5_stage():
    import tr_check_basket as b
    assert b.bec5_stage("Mining |Goods|Final Consumption|Primary|Non-durable") == "raw"
    assert b.bec5_stage("Food |Goods|Intermediate Consumption|Processed|Non-durable") == "processed"
    assert b.bec5_stage("Machinery |Goods|Gross Fixed Capital Formation|Processed|Durable") == "finished"
    assert b.bec5_stage("") == "unmapped"


# ── TR-1c ────────────────────────────────────────────────────────────────────────────────────────────────────
def test_tr1c_gaps_over_the_union_of_partners():
    import tr_check_basket as b
    baci_d = {"CHN": 50.0, "IND": 30.0, "USA": 20.0, "NLD": 10.0}
    bps_d = {"CHN": 30.0, "IND": 25.0, "USA": 20.0, "SGP": 5.0}              # G = 110 - 80 = 30
    baci_c = {"27": 40.0, "72": 40.0, "15": 30.0}
    bps_c = {"27": 30.0, "72": 30.0, "15": 20.0}
    r = b.compute_tr1c(baci_d, baci_c, bps_d, bps_c)
    assert r["G"] == pytest.approx(30.0)
    assert r["gaps_by_destination"]["SGP"] == pytest.approx(-5.0)
    assert [k for k, _ in r["by_destination"]["top3"]] == ["CHN", "NLD", "IND"]
    assert r["by_destination"]["top3_sum"] == pytest.approx(35.0) and r["status"] == R.TR1C_LABELS[0]


# ── TR-2b, TR-2c ─────────────────────────────────────────────────────────────────────────────────────────────
def test_tr2b_counts_years_on_both_groups():
    import tr_check_fuel as f
    val, wt = {}, {}
    for y in range(2008, 2026):
        val[y] = {"crude_m": 100.0 * (1.1 ** (y - 2008)), "products_m": 200.0, "crude_x": 1.0, "products_x": 1.0,
                  "gas_x": 1.0, "gas_m": 0.0}
        wt[y] = {"crude_m": 10.0, "products_m": 20.0, "crude_x": 1.0, "products_x": 1.0, "gas_x": 1.0, "gas_m": 0.0}
    r = f.compute_tr2b(val, wt, tc.TR2B["years"])                          # only crude's price moves
    assert r["n_price"] == 17 and r["status"] == R.TR2B_LABELS[0]
    assert r["by_group"]["products"]["n_price"] == 0 and r["by_group"]["products"]["n_volume"] == 0


def test_tr2c_part_base_is_the_two_year_average_of_the_same_months():
    import tr_check_fuel as f
    m = {(2023, 7): 100.0, (2023, 8): 100.0, (2023, 9): 100.0, (2024, 7): 50.0, (2024, 8): 50.0, (2024, 9): 50.0,
         (2023, 1): 999.0, (2026, 7): 4.0, (2026, 8): 3.0, (2026, 9): 4.0}
    r = f.compute_tr2c_part(m, [(2026, 7), (2026, 8), (2026, 9)], (2023, 2024))
    assert r["base_t"] == pytest.approx(225.0) and r["recorded_t"] == pytest.approx(11.0)
    assert r["status"] == R.TR2C_LABELS[0]                                  # 11 <= 11.25
    m[(2026, 9)] = 4.3
    assert f.compute_tr2c_part(m, [(2026, 7), (2026, 8), (2026, 9)], (2023, 2024))["status"] == R.TR2C_LABELS[1]


# ── TR-3a, TR-3b ─────────────────────────────────────────────────────────────────────────────────────────────
def test_tr3a_window_means_of_yearly_shares():
    import tr_check_palm as p
    rows = []
    for t in (2008, 2009, 2010, 2012, 2013, 2014):
        late = t >= 2012
        rows += [{"t": t, "i": 360, "k": tc.CPO, "v": 1.0, "q": 30.0 if late else 60.0, "nq": 1, "n": 1},
                 {"t": t, "i": 360, "k": tc.OTHER_PALM, "v": 1.0, "q": 70.0 if late else 40.0, "nq": 1, "n": 1},
                 {"t": t, "i": 458, "k": tc.CPO, "v": 1.0, "q": 50.0, "nq": 1, "n": 1},
                 {"t": t, "i": 458, "k": tc.OTHER_PALM, "v": 1.0, "q": 50.0, "nq": 1, "n": 1}]
    r = p.compute_tr3a(pd.DataFrame(rows))
    assert r["delta_idn"] == pytest.approx(30.0) and r["delta_mys"] == pytest.approx(0.0)
    assert r["status"] == R.TR3A_LABELS[0]
    with pytest.raises(ValueError):
        p.compute_tr3a(pd.DataFrame([x for x in rows if x["t"] != 2013]))


def test_tr3b_restatement_counts():
    import tr_check_palm as p
    fig = {"exports": 30.0, "domestic": 30.0, "biodiesel": 14.5}
    r = p.compute_tr3b(fig)
    base = (R.exported_share(29.535, 23.859) + R.exported_share(32.343, 24.772)) / 2
    assert r["e_base"] == pytest.approx(base) and r["delta_b_mt"] == pytest.approx(14.5 - 12.704)
    r2 = p.compute_tr3b({**fig, "restated": {"2024": [10.0, 10.0], "2025": [10.0, 10.0], "biodiesel_2025": 13.0}})
    assert r2["e_base"] == pytest.approx(50.0) and r2["delta_e"] == pytest.approx(0.0)
    assert r2["status"] == R.TR3B_LABELS[3]


# ── TR-4a, TR-4b, TR-4c ──────────────────────────────────────────────────────────────────────────────────────
def test_tr4a_uses_window_means():
    import tr_check_metals as m
    v = {2017: 1.0, 2018: 2.0, 2019: 3.0, 2023: 8.0, 2024: 8.0, 2025: 8.0}
    q = {2017: 1.0, 2018: 1.0, 2019: 1.0, 2023: 2.0, 2024: 2.0, 2025: 2.0}
    r = m.compute_tr4a(v, q, (2017, 2018, 2019), (2023, 2024, 2025))
    assert r["V_before"] == pytest.approx(2.0) and r["share"] == pytest.approx(math.log(2) / math.log(4))
    assert r["status"] == R.TR4A_LABELS[2]
    with pytest.raises(ValueError):
        m.compute_tr4a({**v, 2024: None}, q, (2017, 2018, 2019), (2023, 2024, 2025))


def test_tr4b_constant_dollars_units_and_missing_year():
    import tr_check_metals as m
    years, ore_years = (2021, 2022), (2017, 2018, 2019)
    muv = {2017: 100.0, 2018: 100.0, 2019: 100.0, 2021: 200.0, 2022: 200.0}
    # ore: US$30/t nominal in 2017-2019 at MUV 100 -> p = 30 (2010 US$ per tonne); weights in kg
    ore_v = {2017: 30e6, 2018: 30e6, 2019: 30e6}
    ore_w = {2017: 1e9, 2018: 1e9, 2019: 1e9}
    # 2021: X - M = 2 x 10 Mt x 30 x 3.3 nominal at MUV 200 -> constant = 10 Mt x 30 x 3.3 -> R = 3.3
    x = {2021: 2 * 10e6 * 30 * 3.3 + 5.0, 2022: 1.0}
    mm = {2021: 5.0, 2022: 0.0}
    r = m.compute_tr4b(x, mm, {2021: 10.0, 2022: None}, ore_v, ore_w, muv, years, ore_years)
    assert r["p_const_usd_per_t"] == pytest.approx(30.0) and r["R"][2021] == pytest.approx(3.3)
    assert r["missing"] == [2022] and r["status"] == R.TR4B_LABELS[0]


def test_tr4c_share_definition():
    import tr_check_metals as m
    years = (2022, 2023, 2024, 2025)
    bat = {2022: 10.0, 2023: 15.0, 2024: 20.0, 2025: 25.0}
    chain = {y: 90.0 for y in years}
    cells = {y: 10.0 for y in years}
    r = m.compute_tr4c(bat, chain, cells, years)
    assert r["share"][2025] == pytest.approx(0.25) and r["status"] == R.TR4C_LABELS[0]


# ── TR-5a ────────────────────────────────────────────────────────────────────────────────────────────────────
def test_tr5a_gate_then_share_without_67():
    import tr_check_goods as g
    rows = []
    for t in range(2011, 2025):
        steel = 5.0 + (t - 2012)                                            # division 67 grows
        rows += [{"t": t, "i": 360, "k": "720260", "v": steel}, {"t": t, "i": 360, "k": "850440", "v": 30.0},
                 {"t": t, "i": 360, "k": "260400", "v": 100.0 - 30.0 - steel}]
    hs_sitc = {"720260": "67153", "850440": "77118", "260400": "28721"}
    st = g.sitc_frame(pd.DataFrame(rows), hs_sitc)
    wdi = {y: 35.0 + (y - 2012) for y in range(2012, 2025)}
    r = g.compute_tr5a(st, wdi)
    assert r["gate"]["passes"] and r["delta_pts"] == pytest.approx(0.0)
    assert r["status"] == R.TR5A_LABELS[2]
    r = g.compute_tr5a(st, {**wdi, 2020: 50.0})                              # one year off by more than 3 points
    assert r["status"] == R.TR5A_LABELS[3]


# ── TR-6a ────────────────────────────────────────────────────────────────────────────────────────────────────
def test_tr6a_paths():
    import tr_check_food as f
    years, ext = (2020, 2021, 2022), (2023, 2024, 2025)
    keys = [(c, y) for c in tc.FOOD for y in years + ext]
    imp = {k: 10.0 for k in keys}
    exp = {k: 0.0 for k in keys}
    prod = {k: 90.0 for k in keys}
    kem = {(c, y): 10.0 for c in tc.FOOD for y in years}
    r = f.compute_tr6a(imp, exp, prod, kem, years, ext)
    assert r["status"] == R.TR6A_LABELS[0] and len(r["extension"]) == 15 and not r["extension_missing"]
    r = f.compute_tr6a(imp, exp, {**prod, ("beef", 2021): None}, kem, years, ext)
    assert r["status"] == R.TR6A_LABELS[2] and r["missing_production"] == [("beef", 2021)]
    r = f.compute_tr6a(imp, exp, prod, {**kem, ("rice", 2020): 13.01}, years, ext)
    assert r["status"] == R.TR6A_LABELS[1] and "extension" not in r


# ── TR-7a ────────────────────────────────────────────────────────────────────────────────────────────────────
def test_quarters_need_all_three_months_and_the_lag():
    import tr_check_payoff as p
    monthly = {n: {(y, mo): 1e6 for y in (2023, 2024, 2025) for mo in range(1, 13)} for n in ("nickel", "coal", "palm")}
    monthly["coal"].pop((2025, 12))
    xq = p.quarterly_exports(monthly)
    assert xq["nickel"][(2023, 1)] == pytest.approx(3.0) and (2025, 4) not in xq["coal"]
    y = {(yr, q): 1.0 for yr in range(2010, 2026) for q in (1, 2, 3, 4)}
    df = p.tr7a_frame(y, xq, (2010, 1))
    assert len(df) == 7                                                     # 2024Q1-2025Q3 have the lag; 2025Q4 lacks coal
    r = p.compute_tr7a(df)
    assert r["status"] == R.TR7A_LABELS[4] and r["n_quarters"] == 7


def test_tr7a_runs_with_enough_quarters():
    import numpy as np
    import tr_check_payoff as p
    rng = np.random.default_rng(1)
    n = 48
    q = np.arange(n)
    df = pd.DataFrame({"year": 2012 + q // 4, "quarter": q % 4 + 1, "qindex": q})
    for c in ("nickel", "nickel_l4", "coal", "coal_l4", "palm", "palm_l4"):
        df[c] = rng.uniform(100, 1000, n)
    df["y"] = -0.3 * df.nickel - 0.2 * df.nickel_l4 + 0.1 * df.coal + rng.normal(0, 3, n)
    r = p.compute_tr7a(df)
    assert r["status"] == R.TR7A_LABELS[2] and r["fit"]["hi"] < 0


# ── TR-8a, TR-8b ─────────────────────────────────────────────────────────────────────────────────────────────
def test_tr8a_complex_and_outside():
    import tr_check_complexity as c
    rca = {y: {} for y in (2007, 2008, 2009, 2022, 2023, 2024)}
    for h in ("8471", "3004", "7219", "0101"):
        for y in (2007, 2008, 2009):
            rca[y][h] = 0.1
        for y in (2022, 2023, 2024):
            rca[y][h] = 2.0
    pci = {"8471": 2.0, "3004": 1.0, "7219": 3.0, "0101": -2.0, "9999": 0.0}
    r = c.compute_tr8a(rca, pci)
    assert r["median_pci_2024"] == pytest.approx(1.0)
    flags = {x["hs4"]: (x["complex"], x["outside_ores_and_metals"]) for x in r["new_products"]}
    assert flags["8471"] == (True, True) and flags["3004"] == (False, True) and flags["7219"] == (True, False)
    assert r["n"] == 1 and r["status"] == R.TR8A_LABELS[1]


def test_tr8b_overlaps():
    import tr_check_complexity as c
    a = [f"{i:04d}" for i in range(1000, 1050)]
    b_ = [f"{i:04d}" for i in range(1010, 1060)]
    l12 = [f"{i:04d}" for i in range(2000, 2050)]
    conv = {f"{2000 + i:04d}": {f"{1010 + i:04d}"} for i in range(50)}
    r = c.compute_tr8b({"HS92 2020-2022": a, "HS92 2022-2024": b_, "HS12 2022-2024": l12}, conv)
    assert r["overlap_years"] == pytest.approx(0.8) and r["overlap_classifications"] == pytest.approx(1.0)
    assert r["status"] == R.TR8B_LABELS[0]


def test_density_watch_spread():
    import tr_check_complexity as c
    dens = {y: {f"{i:04d}": 0.1 * y / 2000 for i in range(60)} for y in range(2013, 2025)}
    mcp = {y: {f"{i:04d}": 0 for i in range(60)} for y in dens}
    pci = {y: {f"{i:04d}": float(i) for i in range(60)} for y in dens}
    r = c.density_watch(dens, mcp, pci)
    assert set(r["windows"]) == {"2013_2015", "2022_2024"} and r["yoy_change_sd_1996_2024"] is not None


# ── the edition check ────────────────────────────────────────────────────────────────────────────────────────
def test_editions_in_years():
    import tr_editions as e
    assert e.editions_in((2021,)) == ["HS2017"]
    assert e.editions_in((2022,)) == ["HS2017", "HS2022"]
    assert e.editions_in((2023, 2024)) == ["HS2022"]
    assert e.editions_in((2011, 2012)) == ["HS2007", "HS2012"]


def test_edition_crossings_and_stop(tmp_path, monkeypatch):
    import tr_editions as e
    links = {"hs2012_hs2007": [], "hs2017_hs2012": [],
             "hs2022_hs2017": [{"new": "854921", "old": "850760", "relationship": "n:n"},
                               {"new": "850760", "old": "850760", "relationship": "1:1"},
                               {"new": "750120", "old": "750120", "relationship": "1:1"}]}
    assert len(e.crossings(("850760",), links["hs2022_hs2017"])) == 1
    assert not e.crossings(("75",), links["hs2022_hs2017"])
    monkeypatch.setattr(tc, "CHECKS", tmp_path)
    monkeypatch.setattr(e, "ACCEPTED", {})                          # the stop as it stood at the freeze
    r = e.check(links)
    assert r["stop"] and {f["check"] for f in r["decisive_changes"]} == {"TR-4c"}
    monkeypatch.setattr(e, "ACCEPTED", {("TR-4c", "HS2017->HS2022"): "Amendment X"})
    assert not e.check(links)["stop"]


# ── the BPS data layer ───────────────────────────────────────────────────────────────────────────────────────
def test_bps_annual_picks_api_or_the_latest_verified_book(monkeypatch):
    import tr_bps_data as bd
    api = pd.DataFrame([{"flow": "X", "year": 2023, "month": m, "code": c, "value_usd": 1.0, "netweight_kg": 2.0,
                         "partner": "Tiongkok"} for m in range(1, 13) for c in ("75011000", "75021000", "26040000")])

    def rows(book_key, year, code, v):
        return {"book": f"{book_key}_v1_x", "book_key": book_key, "book_year": int(book_key[1:]), "volume": 1,
                "code": code, "year": year, "value_usd": v, "netweight_kg": 1.0}
    x_hs = pd.DataFrame([rows("X2022", 2021, "750110", 5.0), rows("X2022", 2022, "750110", 6.0),
                         rows("X2023", 2022, "75011000", 7.0),            # the later book's 2022 line ...
                         rows("X2021", 2020, "750110", 4.0), rows("X2021", 2020, "75011000", 4.0)])
    x_hs2 = pd.DataFrame([rows("X2022", 2021, "75", 5.0), rows("X2022", 2022, "75", 6.0),
                          rows("X2023", 2022, "75", 9.0),                 # ... does not add up to its chapter: skipped
                          rows("X2021", 2020, "75", 4.0)])
    frames = {"x_hs": x_hs, "x_hs2": x_hs2, "x_country": x_hs2.iloc[0:0]}
    for k, f in frames.items():
        f.attrs["kind"] = k
    monkeypatch.setattr(bd, "api_codes", lambda: api)
    monkeypatch.setattr(bd, "book", lambda kind: frames[kind])
    bd.verification.cache_clear()
    r = bd.annual("X", ("75",), (2020, 2021, 2022, 2023, 2024))
    assert r[2020] == pytest.approx(4.0)          # 6- and 8-digit rows in one book: one level only
    assert r[2021] == pytest.approx(5.0)          # only the 2022 book holds 2021
    assert r[2022] == pytest.approx(6.0)          # the 2023 book fails its own chapter total; the 2022 book stands
    assert r[2023] == pytest.approx(24.0)         # 12 months x two lines under 75
    assert r[2024] is None                        # no months
    assert bd.CHOICES["x_hs 2022 75"] == "X2022"
    bd.verification.cache_clear()


# ── the BACI pass and the complexity step on a tiny fake world ───────────────────────────────────────────────
def _fake_baci_zip(path: Path, edition="HS92", years=(2022, 2023, 2024)):
    import numpy as np
    rng = np.random.default_rng(3)
    countries = [360, 458, 704, 764, 608, 156, 392, 842, 276, 251, 490, 76]
    with zipfile.ZipFile(path, "w") as z:
        for y in years:
            buf = io.StringIO()
            buf.write("t,i,j,k,v,q\n")
            for i in countries:
                for j in countries:
                    if i == j:
                        continue
                    for k in ("010121", "260400", "720260", "847130", "850760", "151110", "151190", "640399",
                              "870323", "270900"):
                        if rng.random() < 0.7:
                            q = "NA" if rng.random() < 0.1 else f"{rng.uniform(1, 100):.3f}"
                            buf.write(f"{y},{i},{j},{int(k)},{rng.uniform(100, 5e5):.3f},{q}\n")
            z.writestr(f"BACI_{edition}_Y{y}_V202601.csv", buf.getvalue())
        z.writestr("country_codes_V202601.csv", "country_code,country_name,country_iso2,country_iso3\n" + "\n".join(
            f"{c},C{c},X{c % 97:02d},{iso}" for c, iso in zip(countries, ["IDN", "MYS", "VNM", "THA", "PHL", "CHN", "JPN",
                                                                        "USA", "DEU", "FRA", "S19", "BRA"])))
        z.writestr(f"product_codes_{edition}_V202601.csv", "code,description\n010121,horses\n")


def test_baci_build_and_complexity_on_a_fake_world(tmp_path, monkeypatch):
    pytest.importorskip("duckdb")
    import tr_baci as tb
    raw, der = tmp_path / "raw", tmp_path / "derived"
    raw.mkdir()
    monkeypatch.setattr(tb, "RAWB", raw)
    monkeypatch.setattr(tc, "DERIVED", der)
    monkeypatch.setattr(tc, "RAW", tmp_path)
    _fake_baci_zip(raw / tc.BACI_HS92_ZIP)
    monkeypatch.setattr(tc, "manifest", lambda *a, **k: None)
    tb.build("HS92")
    idn = pd.read_parquet(der / "baci_hs92" / "idn.parquet")
    assert set(idn.k.str.len()) == {6} and ((idn.i == 360) | (idn.j == 360)).all()
    assert idn.k.str.startswith("0").any()                       # leading zeros kept
    tr = pd.read_parquet(der / "baci_hs92" / "trade.parquet")
    e6 = pd.read_parquet(der / "baci_hs92" / "exp6.parquet")
    assert e6[e6.i == 360].v.sum() == pytest.approx(idn[idn.i == 360].v.sum())
    assert tr[tr.country == 360].x.sum() == pytest.approx(idn[idn.i == 360].v.sum())
    pytest.importorskip("ecomplexity")
    import tr_complexity as cx
    (tmp_path / "baci").mkdir()
    pop = [{"page": 1}, [{"countryiso3code": iso, "value": 5e6} for iso in
                         ("IDN", "MYS", "VNM", "THA", "PHL", "CHN", "JPN", "USA", "DEU", "FRA", "BRA")]]
    (tmp_path / "baci" / "population_2023.json").write_text(json.dumps(pop))
    monkeypatch.setattr(cx, "OUT", der / "complexity")
    cx.compute("HS92")
    c = pd.read_parquet(der / "complexity" / "hs92.parquet")
    assert {"rca", "mcp", "pci", "eci", "density"} <= set(c.columns) and c.t.nunique() == 3
    for t, g in c.groupby("t"):
        pci = g.drop_duplicates("hs4").set_index("hs4").pci.to_dict()
        assert not R.pci_sign_flip_needed(pci, tc.MACHINERY, tc.RAW_CHAPTERS)


# ── the readers: book titles, numbers, overflow cells ────────────────────────────────────────────────────────
@pytest.mark.parametrize("title,expect", [
    ("Statistik Perdagangan Luar Negeri Indonesia Impor 2008 jilid II", ("M", 2008, 2)),
    ("Statistik Perdagangan Luar Negeri Indonesia Impor (Jilid III) Tahun 2015", ("M", 2015, 3)),
    ("Statistik Perdagangan Luar Negeri Indonesia Ekspor, 2023, Buku I", ("X", 2023, 1)),
    ("Statistik Perdagangan Luar Negeri Indonesia Impor 2025", ("M", 2025, 1)),
    ("Ekspor Menurut Moda Transportasi Tahun 2014-2015", None),
    ("Statistik Perdagangan Luar Negeri Indonesia Ekspor Menurut Kode SITC, 2004 dan 2025", None),
    ("Statistik Perdagangan Luar Negeri Bulanan Impor Juli 2026", None)])
def test_book_titles(title, expect):
    import tr_bps_books as B
    got = B._parse_title(title)
    assert (None if got is None else (got["flow"], got["book_year"], got["volume"])) == expect


def test_number_readers():
    import tr_bps_books as B
    import tr_inputs as I
    assert B._num("1.234.567") == 1234567 and B._num("1 234 567") == 1234567 and B._num("-") == 0
    assert B.OVERFLOW.match("* *** *** ***") and not B.OVERFLOW.match("*") and not B.OVERFLOW.match("1 234")
    assert B.NUM.match("12 345 678") and B.NUM.match("12.345") and not B.NUM.match("12,5")
    assert I.id_num("1.234,5") == pytest.approx(1234.5) and I.id_num("-") is None and I.id_num("1 234,5") == 1234.5
    assert I.en_num("1,234.5") == pytest.approx(1234.5)


def test_amendment_1_accepts_only_the_8549_scrap_links():
    import tr_editions as e
    assert set(e.ACCEPTED) == {("TR-4b", "HS2017->HS2022"), ("TR-4c", "HS2017->HS2022")}
    assert all("Amendment 1" in v for v in e.ACCEPTED.values())
