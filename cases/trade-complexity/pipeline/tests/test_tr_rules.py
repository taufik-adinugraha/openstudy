"""Synthetic tests of every check's arithmetic and every outcome label, both sides of each boundary.

    cd cases/trade-complexity/pipeline && python -m pytest -q -p no:cacheprovider tests

No real data is read: every number here is made up.
"""
import math
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import tr_common as tc  # noqa: E402
import tr_rules as R  # noqa: E402


# ── TR-1a ────────────────────────────────────────────────────────────────────────────────────────────────────
def test_stage_of_groups_and_rest():
    g = (tc.BEC_RAW, tc.BEC_PROCESSED, tc.BEC_FINISHED)
    assert R.stage_of("21", *g) == "raw" and R.stage_of("111", *g) == "raw" and R.stage_of("31", *g) == "raw"
    assert R.stage_of("22", *g) == "processed" and R.stage_of("322", *g) == "processed"
    assert R.stage_of("53", *g) == "processed" and R.stage_of("42", *g) == "processed"
    assert R.stage_of("321", *g) == "finished" and R.stage_of("63", *g) == "finished"
    assert R.stage_of("7", *g) == "bec7"
    assert R.stage_of(None, *g) == "unmapped" and R.stage_of("", *g) == "unmapped"
    assert R.stage_of(float("nan"), *g) == "unmapped"


def test_tr1a_share_counts_bec7_and_unmapped_in_the_total():
    s = R.tr1a_share({"raw": 40.0, "processed": 30.0, "finished": 20.0, "bec7": 5.0, "unmapped": 5.0})
    assert s == pytest.approx(50.0)


@pytest.mark.parametrize("delta,label", [
    (10.0, R.TR1A_LABELS[0]), (25.0, R.TR1A_LABELS[0]), (9.999, R.TR1A_LABELS[3]),
    (-10.0, R.TR1A_LABELS[1]), (-9.999, R.TR1A_LABELS[3]), (4.999, R.TR1A_LABELS[2]),
    (-4.999, R.TR1A_LABELS[2]), (5.0, R.TR1A_LABELS[3]), (-5.0, R.TR1A_LABELS[3]), (0.0, R.TR1A_LABELS[2])])
def test_tr1a_labels(delta, label):
    assert R.tr1a_outcome(delta) == label


# ── TR-1b ────────────────────────────────────────────────────────────────────────────────────────────────────
def _pairs(n_bad, n_missing=0, bad_by=2.5):
    out = []
    for i in range(115):
        if i < n_bad:
            out.append({"id": f"p{i}", "baci": 10.0 + bad_by, "bps": 10.0})
        elif i < n_bad + n_missing:
            out.append({"id": f"p{i}", "baci": None, "bps": 10.0})
        else:
            out.append({"id": f"p{i}", "baci": 12.0, "bps": 10.0})      # exactly 2 points: agrees
    return out


def test_tr1b_agree_at_104_and_differ_at_103():
    assert R.tr1b_outcome(_pairs(11))["status"] == R.TR1B_LABELS[0]
    r = R.tr1b_outcome(_pairs(12))
    assert r["status"] == R.TR1B_LABELS[1] and r["n_agree"] == 103 and len(r["differing"]) == 12


def test_tr1b_missing_pairs_cannot_agree():
    r = R.tr1b_outcome(_pairs(5, n_missing=7))
    assert r["n_agree"] == 103 and r["status"] == R.TR1B_LABELS[1] and len(r["missing"]) == 7


def test_tr1b_tolerance_is_inclusive_and_signless():
    p = _pairs(0)
    p[0] = {"id": "neg", "baci": 8.0, "bps": 10.0}
    assert R.tr1b_outcome(p)["n_agree"] == 115
    p[0] = {"id": "neg", "baci": 7.99, "bps": 10.0}
    assert R.tr1b_outcome(p)["n_agree"] == 114


def test_tr1b_needs_115_pairs():
    with pytest.raises(ValueError):
        R.tr1b_outcome(_pairs(0)[:114])


# ── TR-1c ────────────────────────────────────────────────────────────────────────────────────────────────────
def test_tr1c_concentrated_by_destination_only():
    dest = {"A": 50.0, "B": 10.0, "C": 7.0, "D": 3.0, "SGP": -5.0}
    chap = {f"{c:02d}": 6.5 for c in range(1, 11)}
    r = R.tr1c_outcome(dest, chap, G=100.0)
    assert r["status"] == R.TR1C_LABELS[0]
    assert r["by_destination"]["concentrated"] and not r["by_chapter"]["concentrated"]
    assert [k for k, _ in r["by_destination"]["top3"]] == ["A", "B", "C"]


def test_tr1c_concentrated_by_chapter_only_and_boundary():
    dest = {c: 0.3 for c in "ABCDEFGHIJ"}
    r = R.tr1c_outcome(dest, {"27": 1.0, "15": 0.5, "72": 0.5, "85": 0.1}, G=3.0)     # 2.0 = two-thirds of 3.0
    assert r["status"] == R.TR1C_LABELS[0]
    assert r["by_chapter"]["concentrated"] and not r["by_destination"]["concentrated"]
    r = R.tr1c_outcome(dest, {"27": 1.0, "15": 0.5, "72": 0.49, "85": 0.1}, G=3.0)
    assert r["status"] == R.TR1C_LABELS[1]


def test_tr1c_spread():
    r = R.tr1c_outcome({c: 10.0 for c in "ABCDEFGHIJ"}, {f"{c:02d}": 10.0 for c in range(10)}, G=100.0)
    assert r["status"] == R.TR1C_LABELS[1]


def test_tr1c_needs_positive_gap():
    with pytest.raises(ValueError):
        R.tr1c_outcome({"A": 1.0}, {"01": 1.0}, G=0.0)


# ── TR-2a ────────────────────────────────────────────────────────────────────────────────────────────────────
def test_tr2a_year_counts_at_exactly_half_and_needs_a_fall():
    gas = {2017: 10.0, 2018: 9.0, 2019: 9.5, 2020: 8.0}
    bio = {2017: 1.0, 2018: 3.0, 2019: 4.0, 2020: 7.0}
    rows = {r["year"]: r for r in R.tr2a_years(gas, bio, (2018, 2019, 2020))}
    assert rows[2018]["counts"]          # fall 1.0 = half of rise 2.0
    assert not rows[2019]["counts"]      # imports rose
    assert rows[2020]["counts"]          # fall 1.5 = half of rise 3.0
    bio[2020] = 7.2                      # rise 3.2, half 1.6 > fall 1.5
    rows = {r["year"]: r for r in R.tr2a_years(gas, bio, (2020,))}
    assert not rows[2020]["counts"]
    bio[2020] = 7.0                      # rise 3.0, half 1.5 = fall 1.5
    rows = {r["year"]: r for r in R.tr2a_years(gas, bio, (2020,))}
    assert rows[2020]["counts"]


@pytest.mark.parametrize("n,label", [(5, R.TR2A_LABELS[0]), (4, R.TR2A_LABELS[0]), (3, R.TR2A_LABELS[1]),
                                     (2, R.TR2A_LABELS[1]), (1, R.TR2A_LABELS[2]), (0, R.TR2A_LABELS[2])])
def test_tr2a_labels(n, label):
    assert R.tr2a_outcome(n) == label


# ── TR-2b ────────────────────────────────────────────────────────────────────────────────────────────────────
def test_price_volume_identity_and_pure_cases():
    value = {"crude": {2008: 100.0, 2009: 150.0}, "products": {2008: 50.0, 2009: 50.0}}
    weight = {"crude": {2008: 10.0, 2009: 10.0}, "products": {2008: 5.0, 2009: 10.0}}
    r = R.price_volume(value, weight, [2009])[0]
    # crude: price only (u 10 -> 15, q fixed): P = 5 * 10 = 50, V = 0
    # products: q 5 -> 10, u 10 -> 5: P = -5 * 5 = -25, V = 5 * 10 = 50, remainder (-5)(5) = -25
    assert r["P"] == pytest.approx(25.0) and r["V"] == pytest.approx(50.0)
    assert r["P"] + r["V"] + r["remainder"] == pytest.approx(r["change"]) == pytest.approx(50.0)
    assert r["remainder"] == pytest.approx(-25.0)


def _pv_rows(n_price, n_volume, n_tie=0):
    rows = [{"P": 2.0, "V": 1.0}] * n_price + [{"P": -1.0, "V": -3.0}] * n_volume + [{"P": 1.0, "V": -1.0}] * n_tie
    return rows


@pytest.mark.parametrize("np_,nv,nt,label", [(12, 5, 0, R.TR2B_LABELS[0]), (11, 6, 0, R.TR2B_LABELS[2]),
                                            (5, 12, 0, R.TR2B_LABELS[1]), (6, 11, 0, R.TR2B_LABELS[2]),
                                            (11, 5, 1, R.TR2B_LABELS[2]), (17, 0, 0, R.TR2B_LABELS[0])])
def test_tr2b_labels(np_, nv, nt, label):
    r = R.tr2b_outcome(_pv_rows(np_, nv, nt))
    assert r["status"] == label and r["n_price"] == np_ and r["n_volume"] == nv


# ── TR-2c ────────────────────────────────────────────────────────────────────────────────────────────────────
def test_tr2c_five_percent_inclusive():
    assert R.tr2c_outcome(5.0, 100.0)["status"] == R.TR2C_LABELS[0]
    assert R.tr2c_outcome(5.01, 100.0)["status"] == R.TR2C_LABELS[1]
    assert R.tr2c_outcome(0.0, 100.0)["status"] == R.TR2C_LABELS[0]
    assert R.tr2c_outcome(6.0, 100.0, corn=True)["status"] == R.TR2C_LABELS[2]
    assert R.tr2c_outcome(4.0, 100.0)["share_of_base"] == pytest.approx(0.04)


# ── TR-3a ────────────────────────────────────────────────────────────────────────────────────────────────────
def test_refined_share():
    assert R.refined_share(25.0, 75.0) == pytest.approx(75.0)


@pytest.mark.parametrize("di,dm,label", [
    (15.0, 5.0, R.TR3A_LABELS[0]), (30.0, 20.0, R.TR3A_LABELS[0]), (14.99, 4.99, R.TR3A_LABELS[3]),
    (15.0, 5.01, R.TR3A_LABELS[3]), (0.0, 10.0, R.TR3A_LABELS[1]), (-2.0, 7.99, R.TR3A_LABELS[3]),
    (3.0, 0.0, R.TR3A_LABELS[2]), (16.0, 12.0, R.TR3A_LABELS[2]), (5.0, 0.0, R.TR3A_LABELS[3]),
    (-4.99, 0.0, R.TR3A_LABELS[2])])
def test_tr3a_labels(di, dm, label):
    assert R.tr3a_outcome(di, dm)["status"] == label


# ── TR-3b ────────────────────────────────────────────────────────────────────────────────────────────────────
def test_exported_share():
    assert R.exported_share(30.0, 20.0) == pytest.approx(60.0)


@pytest.mark.parametrize("de,db,label", [
    (-3.0, 1.5, R.TR3B_LABELS[0]), (-5.0, 3.0, R.TR3B_LABELS[0]), (-3.0, 1.49, R.TR3B_LABELS[1]),
    (-2.99, 2.0, R.TR3B_LABELS[4]), (3.0, 0.0, R.TR3B_LABELS[2]), (2.99, 0.0, R.TR3B_LABELS[4]),
    (0.99, 5.0, R.TR3B_LABELS[3]), (-0.99, 0.0, R.TR3B_LABELS[3]), (1.0, 0.0, R.TR3B_LABELS[4]),
    (-1.0, 0.0, R.TR3B_LABELS[4])])
def test_tr3b_labels(de, db, label):
    assert R.tr3b_outcome(de, db) == label


# ── TR-4a ────────────────────────────────────────────────────────────────────────────────────────────────────
def test_volume_share_is_a_log_ratio():
    assert R.volume_share(1.0, math.e, 1.0, math.e ** 2) == pytest.approx(0.5)


def test_tr4a_labels_and_not_run():
    v1, v2 = 1.0, math.e ** 3
    assert R.tr4a_outcome(1.0, math.e ** 2, v1, v2)["status"] == R.TR4A_LABELS[0]          # 2/3
    assert R.tr4a_outcome(1.0, math.e ** 1.99, v1, v2)["status"] == R.TR4A_LABELS[2]
    assert R.tr4a_outcome(1.0, math.e ** 1, v1, v2)["status"] == R.TR4A_LABELS[1]          # 1/3
    assert R.tr4a_outcome(1.0, math.e ** 1.01, v1, v2)["status"] == R.TR4A_LABELS[2]
    assert R.tr4a_outcome(1.0, math.e ** 4, v1, v2)["status"] == R.TR4A_LABELS[0]          # above 1 still volume-led
    assert R.tr4a_outcome(2.0, 1.0, v1, v2)["status"] == R.TR4A_LABELS[1]                  # nickel fell
    assert R.tr4a_outcome(1.0, 2.0, 5.0, 5.0)["status"] == R.TR4A_LABELS[3]
    assert R.tr4a_outcome(1.0, 2.0, 5.0, 4.0)["status"] == R.TR4A_LABELS[3]


# ── TR-4b ────────────────────────────────────────────────────────────────────────────────────────────────────
def test_constant_dollars_and_ore_price():
    assert R.constant(200.0, 200.0) == pytest.approx(100.0)
    p = R.ore_price({2017: 100.0, 2018: 300.0}, {2017: 1.0, 2018: 3.0}, {2017: 100.0, 2018: 150.0})
    assert p == pytest.approx((100.0 + 200.0) / 4.0)


def test_tr4b_ratio():
    # X - M = 330 nominal at MUV 110 -> 300 constant; O x p = 100 t x 1 -> R = 3.0
    assert R.tr4b_R(400.0, 70.0, 110.0, 100.0, 1.0) == pytest.approx(3.0)


@pytest.mark.parametrize("vals,label", [
    ({2021: 3.3, 2022: 4.0, 2023: 9.0, 2024: 3.31, 2025: 5.0}, R.TR4B_LABELS[0]),
    ({2021: 3.29, 2022: 4.0, 2023: 9.0, 2024: 3.31, 2025: 5.0}, R.TR4B_LABELS[1]),
    ({2021: 1.0, 2022: 1.5, 2023: 2.0, 2024: 2.0, 2025: 2.0}, R.TR4B_LABELS[1]),
    ({2021: 0.99, 2022: 4.0, 2023: 9.0, 2024: 4.0, 2025: 5.0}, R.TR4B_LABELS[2])])
def test_tr4b_labels(vals, label):
    assert R.tr4b_outcome(vals, (2021, 2022, 2023, 2024, 2025))["status"] == label


def test_tr4b_missing_years():
    r = R.tr4b_outcome({2021: 4.0, 2022: 4.0, 2023: 4.0, 2024: 4.0, 2025: None}, (2021, 2022, 2023, 2024, 2025))
    assert r["status"] == R.TR4B_LABELS[0] and r["missing"] == [2025] and r["scored_years"] == [2021, 2022, 2023, 2024]
    r = R.tr4b_outcome({2021: 4.0, 2022: None, 2023: 4.0, 2024: 4.0, 2025: None}, (2021, 2022, 2023, 2024, 2025))
    assert r["status"] == R.TR4B_LABELS[3]


# ── TR-4c ────────────────────────────────────────────────────────────────────────────────────────────────────
@pytest.mark.parametrize("s,label", [
    ({2022: 0.10, 2023: 0.12, 2024: 0.15, 2025: 0.20}, R.TR4C_LABELS[0]),
    ({2022: 0.10, 2023: 0.12, 2024: 0.12, 2025: 0.20}, R.TR4C_LABELS[1]),      # flat year is not a rise
    ({2022: 0.30, 2023: 0.25, 2024: 0.26, 2025: 0.27}, R.TR4C_LABELS[1]),
    ({2022: 0.10, 2023: 0.12, 2024: 0.15, 2025: 0.199}, R.TR4C_LABELS[2]),
    ({2022: 0.10, 2023: 0.09, 2024: 0.15, 2025: 0.19}, R.TR4C_LABELS[3])])
def test_tr4c_labels(s, label):
    assert R.tr4c_outcome(s)["status"] == label


# ── TR-5a ────────────────────────────────────────────────────────────────────────────────────────────────────
def test_sitc_manufactures():
    assert R.sitc_manufactures("67153") and R.sitc_manufactures("51111") and R.sitc_manufactures("89999")
    assert not R.sitc_manufactures("68311") and not R.sitc_manufactures("42211") and not R.sitc_manufactures("91000")


def test_tr5a_gate():
    years = range(2012, 2015)
    assert R.tr5a_gate({2012: 40.0, 2013: 43.0, 2014: 37.0}, {2012: 40.0, 2013: 40.0, 2014: 40.0}, years)["passes"]
    g = R.tr5a_gate({2012: 40.0, 2013: 43.01, 2014: 40.0}, {2012: 40.0, 2013: 40.0, 2014: 40.0}, years)
    assert not g["passes"] and g["gaps_pts"][2013] == pytest.approx(3.01)
    # a year WDI does not report is skipped; a year WDI reports but we lack fails
    assert R.tr5a_gate({2012: 40.0, 2014: 40.0}, {2012: 40.0, 2013: None, 2014: 41.0}, years)["passes"]
    assert not R.tr5a_gate({2012: 40.0}, {2012: 40.0, 2013: 40.0}, years)["passes"]


@pytest.mark.parametrize("d,label", [(3.0, R.TR5A_LABELS[0]), (2.99, R.TR5A_LABELS[2]), (-3.0, R.TR5A_LABELS[1]),
                                     (-2.99, R.TR5A_LABELS[2])])
def test_tr5a_labels(d, label):
    assert R.tr5a_outcome(d) == label


# ── TR-6a ────────────────────────────────────────────────────────────────────────────────────────────────────
def test_idr():
    assert R.idr(10.0, 100.0, 10.0) == pytest.approx(10.0)


def test_tr6a_labels():
    k = {("rice", y): 1.0 for y in (2020, 2021, 2022)}
    assert R.tr6a_outcome({kk: 4.0 for kk in k}, k)["status"] == R.TR6A_LABELS[0]
    r = R.tr6a_outcome({**{kk: 4.0 for kk in k}, ("rice", 2022): 4.01}, k)
    assert r["status"] == R.TR6A_LABELS[1] and r["n_within"] == 2


# ── TR-7a ────────────────────────────────────────────────────────────────────────────────────────────────────
@pytest.mark.parametrize("b,lo,hi,n,label", [
    (0.10, 0.01, 0.2, 40, R.TR7A_LABELS[0]), (0.099, 0.01, 0.2, 40, R.TR7A_LABELS[1]),
    (0.5, -0.01, 1.0, 66, R.TR7A_LABELS[3]), (-0.3, -0.5, -0.01, 66, R.TR7A_LABELS[2]),
    (0.0, -0.1, 0.1, 66, R.TR7A_LABELS[3]), (0.5, 0.2, 0.8, 39, R.TR7A_LABELS[4])])
def test_tr7a_labels(b, lo, hi, n, label):
    assert R.tr7a_outcome(b, lo, hi, n) == label


def test_tr7a_fit_recovers_a_known_coefficient_sum():
    import numpy as np
    import pandas as pd
    rng = np.random.default_rng(7)
    n = 66
    q = np.arange(n)
    d = pd.DataFrame({"qindex": q, "quarter": (q % 4) + 1})
    for c in ("nickel", "nickel_l4", "coal", "coal_l4", "palm", "palm_l4"):
        d[c] = rng.uniform(100, 1000, n)
    d["y"] = (50 + 0.25 * d.nickel + 0.15 * d.nickel_l4 + 0.05 * d.coal - 0.02 * d.palm_l4 + 3.0 * (q + 1)
              + 20 * (d.quarter == 4) + rng.normal(0, 5, n))
    r = R.tr7a_fit(d)
    assert r["n"] == n and r["b"] == pytest.approx(0.40, abs=0.03) and r["lo"] < 0.40 < r["hi"]
    assert R.tr7a_outcome(r["b"], r["lo"], r["hi"], r["n"]) == R.TR7A_LABELS[0]


# ── TR-7b ────────────────────────────────────────────────────────────────────────────────────────────────────
@pytest.mark.parametrize("a,b,label", [(50_000, 150_000, R.TR7B_LABELS[0]), (100_000, 199_999, R.TR7B_LABELS[1]),
                                       (10_000, 109_999, R.TR7B_LABELS[1]), (10_000, 110_000, R.TR7B_LABELS[0]),
                                       (50_000, 50_000, R.TR7B_LABELS[2]), (50_000, 40_000, R.TR7B_LABELS[2]),
                                       (120_000, 240_000, R.TR7B_LABELS[0]), (120_000, 239_999, R.TR7B_LABELS[1])])
def test_tr7b_labels(a, b, label):
    assert R.tr7b_outcome(a, b)["status"] == label


# ── TR-8a ────────────────────────────────────────────────────────────────────────────────────────────────────
def test_new_products_rules():
    rca = {2007: {"8471": 0.1, "3004": 0.6}, 2008: {"8471": 0.2, "3004": 0.1}, 2009: {"8471": 0.49},
           2022: {"8471": 1.5, "3004": 2.0, "9999": 3.0, "2818": 2.0}, 2023: {"8471": 1.01, "3004": 2.0, "9999": 3.0,
                                                                          "2818": 2.0},
           2024: {"8471": 1.2, "3004": 2.0, "9999": 1.0, "2818": 2.0}}
    got = R.new_products(rca, (2007, 2008, 2009), (2022, 2023, 2024))
    # 3004 had RCA 0.6 in 2007; 9999 is exactly 1 in 2024 (not above 1); 2818 is absent early -> counts as new
    assert got == ["2818", "8471"]
    out = [p for p in got if R.outside_ores_metals(p, tc.TR8A["chapters_out"], tc.TR8A["headings_out"])]
    assert out == ["8471"]


@pytest.mark.parametrize("n,label", [(5, R.TR8A_LABELS[0]), (4, R.TR8A_LABELS[1]), (1, R.TR8A_LABELS[1]),
                                     (0, R.TR8A_LABELS[2])])
def test_tr8a_labels(n, label):
    assert R.tr8a_outcome(n) == label


def test_outside_ores_metals_exclusions():
    co, ho = tc.TR8A["chapters_out"], tc.TR8A["headings_out"]
    assert not R.outside_ores_metals("2603", co, ho) and not R.outside_ores_metals("7219", co, ho)
    assert not R.outside_ores_metals("8105", co, ho) and not R.outside_ores_metals("2833", co, ho)
    assert not R.outside_ores_metals("7108", co, ho) and R.outside_ores_metals("7113", co, ho)
    assert R.outside_ores_metals("7701", co, ho) and R.outside_ores_metals("2834", co, ho)   # 77 is not excluded


# ── TR-8b ────────────────────────────────────────────────────────────────────────────────────────────────────
def test_shortlist_mean_density_and_m_filter():
    dens = {2020: {"a": 0.9, "b": 0.5, "c": 0.4, "d": 0.8}, 2021: {"a": 0.9, "b": 0.6, "c": 0.4, "d": 0.8},
            2022: {"a": 0.9, "b": 0.7, "c": 0.4}}
    mcp = {"a": 1, "b": 0, "c": 0, "d": 0}
    # a is exported competitively; d lacks a 2022 density
    assert R.shortlist(dens, mcp, (2020, 2021, 2022), top=2) == ["b", "c"]


def test_overlaps():
    a, b = [f"{i:04d}" for i in range(50)], [f"{i:04d}" for i in range(20, 70)]
    assert R.overlap(a, b) == pytest.approx(0.6)
    conv = {"x1": {"0001", "0002"}, "x2": {"0003"}, "x3": {"9999"}}
    r = R.overlap_converted(["0001", "0002", "0003", "0004"], ["x1", "x2", "x3"], conv, top=4)
    assert r["overlap"] == pytest.approx(0.75) and r["reverse_overlap"] == pytest.approx(0.5)


@pytest.mark.parametrize("oy,oc,label", [(0.6, 0.6, R.TR8B_LABELS[0]), (0.59, 0.9, R.TR8B_LABELS[2]),
                                         (0.4, 0.4, R.TR8B_LABELS[2]), (0.39, 0.9, R.TR8B_LABELS[1]),
                                         (0.9, 0.39, R.TR8B_LABELS[1])])
def test_tr8b_labels(oy, oc, label):
    assert R.tr8b_outcome(oy, oc) == label


def test_pci_sign_rule():
    pci = {"8401": 1.0, "8501": 2.0, "0101": -1.0, "2701": -2.0}
    assert not R.pci_sign_flip_needed(pci, tc.MACHINERY, tc.RAW_CHAPTERS)
    assert R.pci_sign_flip_needed({k: -v for k, v in pci.items()}, tc.MACHINERY, tc.RAW_CHAPTERS)
