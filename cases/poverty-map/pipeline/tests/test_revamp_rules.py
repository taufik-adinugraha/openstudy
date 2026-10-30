"""Synthetic tests of every rule in revamp_rules.py: arithmetic, and each outcome label on both sides of its
boundary. No real data are read; every number here is made up.

    cd cases/poverty-map/pipeline && python -m pytest -q -p no:cacheprovider tests
"""
import math
import sys
from decimal import Decimal
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import revamp_common as rc  # noqa: E402
import revamp_rules as rr  # noqa: E402


# ── units ────────────────────────────────────────────────────────────────────────────────────────────────────────
def test_pip_pct_and_line_conversion_round_trip():
    assert rr.pip_pct(0.0722) == pytest.approx(7.22)
    L = rr.bps_line_on_pip(600_000, 5000.0, 1.2)
    assert L == pytest.approx(600_000 * 12 / 365 / 6000.0)
    assert rr.pip_line_in_rp_month(L, 5000.0, 1.2) == pytest.approx(600_000)
    assert rr.per_day(365) == pytest.approx(12)


@pytest.mark.parametrize("base,et,ok", [("2025m2", None, True), ("2024m3", "actual", True), ("2020m3", "", True),
                                        ("2019m9", None, False), ("2025m2", "nowcast", False), ("", None, False),
                                        ("2018", None, False)])
def test_round_condition(base, et, ok):
    assert rr.round_condition({"wf_baseprice": base}, et)[0] is ok


def test_round_condition_without_row():
    assert rr.round_condition(None, None)[0] is False


# ── Q1-1, M1-2 ───────────────────────────────────────────────────────────────────────────────────────────────────
@pytest.mark.parametrize("h,label", [(8.47, 0), (9.97, 0), (6.97, 0), (9.98, 1), (6.96, 1), (11.47, 1), (5.47, 1),
                                     (11.48, 2), (5.46, 2), (20.0, 2)])
def test_q1_1_labels(h, label):
    d, lab = rr.q1_1_outcome(h, 8.47)
    assert lab == rc.Q1_1["labels"][label]
    assert d == pytest.approx(h - 8.47)


def test_gap_share_line():
    assert rr.gap_share_line(8.47, 8.47) == pytest.approx(1.0)
    assert rr.gap_share_line(15.0, 8.47) == pytest.approx((64.1 - 15) / (64.1 - 8.47))


# ── pace, M4-3, Q4-2 ─────────────────────────────────────────────────────────────────────────────────────────────
def test_ols_slope_and_pace():
    s = {2015: 11.0, 2016: 10.5, 2017: 10.0, 2018: 9.5, 2019: 9.0}
    p = rr.pace(s, (2015, 2019))
    assert p["slope_pts_per_year"] == pytest.approx(-0.5)
    assert p["mean_p0"] == pytest.approx(10.0)
    assert p["pct_of_level_per_year"] == pytest.approx(-5.0)
    assert p["missing_years"] == []
    assert math.isnan(rr.ols_slope([2020], [1.0]))


@pytest.mark.parametrize("recent,base,label", [(0.0, -0.5, "stopped falling"), (0.1, -0.5, "stopped falling"),
                                               (-0.37, -0.5, "slowed"), (-0.375, -0.5, "about the same pace"),
                                               (-0.49, -0.5, "about the same pace"), (-0.5, -0.5, "not slowed"),
                                               (-0.9, -0.5, "not slowed")])
def test_m4_3_reading(recent, base, label):
    assert rr.m4_3_reading(recent, base)[1] == label


def test_q4_2_holds_and_spans():
    h = {2015: 10.0, 2019: 6.0, 2022: 4.0, 2025: 2.0}
    assert rr.q4_2_outcome(h) == (rc.Q4_2["labels"][0], [])
    h2 = {**h, 2025: 4.0}
    assert rr.q4_2_outcome(h2) == (rc.Q4_2["labels"][1], ["2022-2025"])
    h3 = {**h, 2019: 10.0}
    assert rr.q4_2_outcome(h3) == (rc.Q4_2["labels"][1], ["2015-2019"])


@pytest.mark.parametrize("ratio,similar", [(0.67, True), (0.669, False), (1.5, True), (1.501, False), (1.0, True)])
def test_similar_pace(ratio, similar):
    assert rr.similar_pace(ratio) is similar


# ── Q4-3, Q4-4 ───────────────────────────────────────────────────────────────────────────────────────────────────
def test_chain_mom_and_months():
    assert rr.chain_mom([1.0, -1.0]) == pytest.approx(1.01 * 0.99)
    m = rr.months_between((2015, 4), (2026, 3))
    assert len(m) == 132 and m[0] == (2015, 4) and m[-1] == (2026, 3) and (2015, 12) in m and (2016, 1) in m


@pytest.mark.parametrize("i,label", [(1.0, 0), (1.05, 0), (0.95, 0), (1.0501, 1), (1.5, 1), (0.9499, 2), (0.5, 2)])
def test_q4_3_labels(i, label):
    assert rr.q4_3_outcome(i) == rc.Q4_3["labels"][label]


@pytest.mark.parametrize("p0r,pxr,label", [(0.7, 0.7, 0), (0.7, 0.5, 0), (0.7, 0.7001, 1)])
def test_q4_4_labels(p0r, pxr, label):
    assert rr.q4_4_outcome(p0r, pxr) == rc.Q4_4["labels"][label]


# ── Q5-2, Q5-4, M5-4, M5-5 ───────────────────────────────────────────────────────────────────────────────────────
def _pairs(n_lower, n_years=13):
    return {2013 + i: ((10.0, 12.0) if i < n_lower else (12.0, 10.0)) for i in range(n_years)}


def test_q5_2_boundaries():
    assert rr.q5_2_outcome(_pairs(10))[0] == rc.Q5_2["labels"][0]
    assert rr.q5_2_outcome(_pairs(9))[0] == rc.Q5_2["labels"][1]
    assert rr.q5_2_outcome(_pairs(10, 12))[0] == rc.Q5_2["labels"][0]       # 10 of 12 available years
    assert rr.q5_2_outcome(_pairs(9, 9))[0] == rr.UNDECIDABLE
    eq = {2013 + i: (11.0, 11.0) for i in range(13)}                         # equal is not lower
    assert rr.q5_2_outcome(eq)[0] == rc.Q5_2["labels"][1]


def test_q5_4_every_year():
    ok = {y: {"not working": 10, "farming": 45, "industry": 6, "other": 39} for y in range(2014, 2026)}
    assert rr.q5_4_outcome(ok) == (rc.Q5_4["labels"][0], [])
    tie = {**ok, 2020: {"not working": 10, "farming": 40, "industry": 10, "other": 40}}
    assert rr.q5_4_outcome(tie) == (rc.Q5_4["labels"][1], [2020])
    assert rr.q5_4_outcome({y: ok[y] for y in range(2014, 2023)})[0] == rr.UNDECIDABLE


def test_m5_4_and_m5_5_readings():
    assert rr.m5_4_reading({2014: (4.5, 4.0), 2015: (4.6, 4.0)}) == ("bigger", [])
    assert rr.m5_4_reading({2014: (4.49, 4.0)})[1] == [2014]
    assert rr.m5_5_reading({2015: (11.0, 10.0)}) == ("more often poor", [])
    assert rr.m5_5_reading({2015: (10.99, 10.0)})[1] == [2015]


# ── Q5-5 ─────────────────────────────────────────────────────────────────────────────────────────────────────────
@pytest.mark.parametrize("n,w,rho,within,label", [
    (480, 15.0, 0.30, 0.20, 0), (514, 8.0, 0.5, 0.4, 0), (479, 8.0, 0.5, 0.4, "U"), (500, 15.01, 0.5, 0.4, "U"),
    (500, 8.0, 0.2999, 0.4, 1), (500, 8.0, 0.5, 0.1999, 1)])
def test_q5_5_labels(n, w, rho, within, label):
    out = rr.q5_5_outcome(n, w, rho, within)
    assert out == (rr.UNDECIDABLE if label == "U" else rc.Q5_5["labels"][label])


def test_spearman_and_within_groups():
    import pandas as pd
    assert rr.spearman([1, 2, 3, 4], [10, 20, 30, 40]) == pytest.approx(1.0)
    d = pd.DataFrame({"g": ["a"] * 8 + ["b"] * 3, "x": list(range(8)) + [1, 2, 3], "y": list(range(8)) + [3, 2, 1]})
    out = rr.within_group_rhos(d, "g", "x", "y", 8)
    assert out == [("a", 8, pytest.approx(1.0))]


# ── Q6-1, M6-5 ───────────────────────────────────────────────────────────────────────────────────────────────────
@pytest.mark.parametrize("band,label", [(24.23, 0), (28.23, 0), (20.23, 0), (28.24, 1), (20.22, 1)])
def test_q6_1_labels(band, label):
    assert rr.q6_1_outcome(band) == rc.Q6_1["labels"][label]


@pytest.mark.parametrize("ratio,label", [(1.5, 0), (2.0, 0), (1.4999, 1)])
def test_m6_5_reading(ratio, label):
    assert rr.m6_5_reading(ratio) == rc.M6_5["labels"][label]


# ── Q3-1, Q3-2, Q3-3, T-3 ────────────────────────────────────────────────────────────────────────────────────────
def _regencies(overlap: int, factor_big: bool):
    """102 regencies: 51 with high rates and few poor, 51 with low rates and many poor; `overlap` of the high-rate
    ones are made big too."""
    p0, poor = {}, {}
    for i in range(51):
        c = f"{1100 + i:04d}"
        p0[c], poor[c] = 30.0 + i * 0.1, 5.0
    for i in range(51):
        c = f"{3100 + i:04d}"
        p0[c], poor[c] = 5.0 + i * 0.01, (100.0 + i) if factor_big else (6.0 + i * 0.01)
    for i in range(overlap):
        poor[f"{1100 + i:04d}"] = 1000.0 + i
    return p0, poor


def test_q3_1_labels():
    p0, poor = _regencies(0, True)
    r = rr.q3_1_outcome(p0, poor, n_regencies=102)
    assert r["status"] == rc.Q3_1["labels"][0] and r["overlap"] == 0 and r["factor"] >= 2
    p0, poor = _regencies(0, False)
    r = rr.q3_1_outcome(p0, poor, n_regencies=102)
    assert r["status"] == rc.Q3_1["labels"][1]
    p0, poor = _regencies(13, True)
    assert rr.q3_1_outcome(p0, poor, n_regencies=102)["status"] == rc.Q3_1["labels"][2]
    p0, poor = _regencies(12, True)
    assert rr.q3_1_outcome(p0, poor, n_regencies=102)["overlap"] == 12
    p0, poor = _regencies(0, True)
    for c in list(p0)[:6]:
        p0[c] = None
    assert rr.q3_1_outcome(p0, poor, n_regencies=102)["status"] == rr.UNDECIDABLE


def test_top_by_ties_by_code():
    assert rr.top_by({"0002": 5.0, "0001": 5.0, "0003": 4.0}, 2) == ["0001", "0002"]


def test_between_share_and_q3_2():
    v = {"1101": 10.0, "1102": 10.0, "3101": 20.0, "3102": 20.0}
    assert rr.between_share(v, {c: c[:2] for c in v}) == pytest.approx(1.0)
    v2 = {"1101": 10.0, "1102": 20.0, "3101": 10.0, "3102": 20.0}
    assert rr.between_share(v2, {c: c[:2] for c in v2}) == pytest.approx(0.0)
    assert rr.q3_2_outcome({y: 0.7 for y in range(2016, 2026)}) == rc.Q3_2["labels"][0]
    assert rr.q3_2_outcome({**{y: 0.7 for y in range(2016, 2025)}, 2025: 0.59}) == rc.Q3_2["labels"][1]
    assert rr.q3_2_outcome({y: 0.5 for y in range(2016, 2026)}) == rc.Q3_2["labels"][2]
    assert rr.q3_2_outcome({y: 0.7 for y in range(2016, 2023)}) == rr.UNDECIDABLE


def test_q3_3_and_t3():
    assert rr.q3_3_outcome([0.02, -0.02, 0.0]) == rc.Q3_3["labels"][0]
    assert rr.q3_3_outcome([0.0201]) == rc.Q3_3["labels"][1]
    assert rr.t3_label(10.0, 11.5, 0.3) == "rise"           # floor max(1.0, 1.5, 0.6) = 1.5
    assert rr.t3_label(10.0, 11.49, 0.3) == "about the same"
    assert rr.t3_label(4.0, 2.9, 0.5) == "fall"             # floor max(1.0, 0.6, 1.0) = 1.0
    assert rr.t3_label(4.0, 3.1, 0.5) == "about the same"
    t = np.arange(2015, 2026)
    assert rr.quad_rmse(t, 0.1 * (t - 2015) ** 2 + 3) == pytest.approx(0.0, abs=1e-9)


# ── Q7-1 ─────────────────────────────────────────────────────────────────────────────────────────────────────────
@pytest.mark.parametrize("share,label", [(50.0, 0), (67.0, 0), (49.99, 1)])
def test_q7_1_labels(share, label):
    assert rr.q7_1_outcome(share) == rc.Q7_1["labels"][label]


# ── Q4-5 printed numbers ─────────────────────────────────────────────────────────────────────────────────────────
@pytest.mark.parametrize("txt,val,dec", [("8,07", "8.07", 2), ("1.128,06", "1128.06", 2), ("669.235", "669235", 0),
                                         ("-2,94", "-2.94", 2), ("1,268", "1.268", 3), ("22", "22", 0)])
def test_parse_id_number(txt, val, dec):
    assert rr.parse_id_number(txt) == (Decimal(val), dec)


def test_parse_id_number_rejects_junk():
    assert rr.parse_id_number("n.a") is None and rr.parse_id_number("") is None


@pytest.mark.parametrize("api,printed,ok", [(8.07, "8,07", True), (8.065, "8,07", True), (8.064, "8,07", False),
                                            (669235, "669235", True), (1.27, "1,268", False),
                                            (22.93, "22,93", True), (0.0, "–", False)])
def test_printed_match(api, printed, ok):
    assert rr.printed_match(api, printed)[0] is ok


def test_round_half_up():
    assert str(rc.round_half_up(2.115, 2)) == "2.12" and str(rc.round_half_up(8.065, 2)) == "8.07"


# ── Q8 Part A measures ───────────────────────────────────────────────────────────────────────────────────────────
def test_skill_and_offset_share():
    y = np.array([1.0, 2.0, 3.0, 4.0])
    s = rr.skill(y, y)
    assert s["r2"] == pytest.approx(1.0) and s["rmse"] == pytest.approx(0.0) and s["spearman"] == pytest.approx(1)
    prov = np.array(["a", "a", "b", "b"])
    p = y + np.array([1.0, 1.0, -1.0, -1.0])               # pure province offsets
    assert rr.offset_share(y, p, prov) == pytest.approx(1.0)
    p2 = y + np.array([1.0, -1.0, 1.0, -1.0])               # no offset
    assert rr.offset_share(y, p2, prov) == pytest.approx(0.0)


def test_within_province_weights():
    y = np.array([1, 2, 3, 4, 5, 1, 2, 3, 4, 5], float)
    p = np.array([1, 2, 3, 4, 5, 5, 4, 3, 2, 1], float)
    w = rr.within_province(y, p, np.array(["a"] * 5 + ["b"] * 5), 5, 8)
    assert w["within_rho"] == pytest.approx(0.0) and w["provinces_rho"] == 2 and w["provinces_median"] == 0


def test_recall_poorest():
    y = np.arange(200, dtype=float)
    assert rr.recall_poorest(y, y, 10) == pytest.approx(1.0)
    assert rr.recall_poorest(y, -y, 10) == pytest.approx(0.0)


def test_bootstrap_intervals_are_seeded_and_ordered():
    rng = np.random.default_rng(1)
    y = rng.normal(size=200)
    prov = np.repeat(np.arange(20), 10).astype(str)
    pa = y + rng.normal(scale=0.3, size=200)
    pb = y + rng.normal(scale=0.6, size=200)
    a = rr.province_bootstrap_delta(y, pa, pb, prov, n=200)
    b = rr.province_bootstrap_delta(y, pa, pb, prov, n=200)
    assert a == b and a["ci95"][0] <= a["delta"] <= a["ci95"][1] and a["delta"] > 0
    r = rr.regency_bootstrap_delta(y, pa, pb, n=200)
    assert r["ci95"][0] < r["ci95"][1]


@pytest.mark.parametrize("r2,rho,rmse,miss,label", [(0.5, 0.7, 4.0, 0.05, "Usable"), (0.49, 0.9, 1, 0, "Not usable"),
                                                    (0.6, 0.69, 1, 0, "Not usable"), (0.6, 0.8, 4.01, 0, "Not usable"),
                                                    (0.9, 0.9, 1, 0.051, "Undecidable")])
def test_q8_s1(r2, rho, rmse, miss, label):
    assert rr.q8_s1_outcome(r2, rho, rmse, miss) == label


def test_q8_deltas_s4_s5():
    assert rr.q8_delta_outcome(0.05, 0.001, "yes", "no") == "yes"
    assert rr.q8_delta_outcome(0.05, 0.0, "yes", "no") == "no"
    assert rr.q8_delta_outcome(0.0499, 0.01, "yes", "no") == "no"
    assert rr.q8_s4_outcome(0.60) == "Orders well inside a province" and rr.q8_s4_outcome(0.5999) == "Not well enough"
    assert rr.q8_s5_outcome(0.60) == "Finds most of the poorest" and rr.q8_s5_outcome(0.59) == "Misses many"


# ── Q8 Part B statistics ─────────────────────────────────────────────────────────────────────────────────────────
def test_q8_g1_rules():
    good = {"houses": 20, "located": True, "finished": "2027-02-28"}
    assert rr.q8_g1_outcome([good] * 10) == ("Good enough", 10)
    assert rr.q8_g1_outcome([good] * 9)[0] == "Not public at the needed detail"
    late = {**good, "finished": "2027-03-01"}
    few = {**good, "houses": 19}
    assert rr.q8_g1_outcome([good] * 9 + [late, few])[1] == 9


def test_q8_g2_placebo_detects_a_shift_and_not_noise():
    rng = np.random.default_rng(5)
    controls = [rng.normal(size=100) for _ in range(12)]
    big = [4.0] * 12
    none = [c[0] for c in controls]
    draws = rr.q8_g2_placebo(controls, n=300)
    assert rr.q8_g2_outcome(rr.q8_g2_stat(big, controls), draws, True) == "Visible"
    assert rr.q8_g2_outcome(rr.q8_g2_stat(none, controls), draws, True) == "Not visible"
    assert rr.q8_g2_outcome(9.9, draws, False) == rr.UNDECIDABLE
    neg = [-4.0] * 12                                         # sign-free: a darker change counts too
    assert rr.q8_g2_outcome(rr.q8_g2_stat(neg, controls), draws, True) == "Visible"


def test_q8_g3_g4_g5():
    draws = np.linspace(0.0, 1.0, 1001)
    assert rr.q8_g3_outcome(0.99, draws) == "Moves"
    assert rr.q8_g3_outcome(0.01, draws) == "Moved less than controls"
    assert rr.q8_g3_outcome(0.5, draws) == "Does not move"
    band = np.linspace(-1.0, 1.0, 1001)
    assert rr.q8_g4_outcome(0.49, band * 10, 3) == "Not fooled"         # under 0.5 points
    assert rr.q8_g4_outcome(0.9, band, 3) == "Not fooled"               # inside the band
    assert rr.q8_g4_outcome(1.5, band, 3) == "Fooled"
    assert rr.q8_g4_outcome(5.0, band, 2) == rr.UNDECIDABLE
    assert rr.q8_g5_outcome("Visible", "Moves", 0.5) == "Fooled at scale"
    assert rr.q8_g5_outcome("Visible", "Moves", 0.49) == "Not at scale"
    assert rr.q8_g5_outcome("Visible", "Does not move", None) == "the model's inputs did not move"
    assert rr.q8_g5_outcome("Not visible", "Does not move", None) == rr.UNDECIDABLE


def test_dequantise_and_unit():
    v = np.array([127, -127, 0, 64], dtype=np.int8)
    d = rr.dequantise(v)
    assert d[0] == pytest.approx((127 / 127.5) ** 2) and d[1] == pytest.approx(-(127 / 127.5) ** 2) and d[2] == 0
    u = rr.unit(np.array([[3.0, 4.0]]))
    assert np.allclose(u, [[0.6, 0.8]])


# ── Amendment 1 ──────────────────────────────────────────────────────────────────────────────────────────────────
@pytest.mark.parametrize("line,c", [(3.435731723570944, 3.44), (3.4349, 3.43), (3.435, 3.44), (3.445, 3.45),
                                    (2.424612123885725, 2.42), (5.04075, 5.04), (4.281, 4.28), (3.0, 3.0)])
def test_cent_half_up(line, c):
    assert rr.cent(line) == c


def test_recall_ties_broken_by_bps_code():
    codes = np.array(["1103", "1101", "1102", "1104"])
    y = np.array([5.0, 9.0, 5.0, 1.0])                 # 1103 and 1102 tie for second place
    p = np.array([0.0, 9.0, 8.0, 1.0])                 # the prediction ranks 1101, then 1102
    assert rr.recall_poorest(y, p, n=2, codes=codes) == pytest.approx(1.0)    # 1102 wins the tie by code
    assert rr.recall_poorest(y, p, n=2) == pytest.approx(0.5)                 # by position, 1103 would


def test_m6_4_gap_across_the_rice_break():
    import revamp_score as rs
    sh = {y: {"urban": "20,00", "rural": "25,00"} for y in range(2015, 2027)}
    price = {(y, m): 100.0 + y - 2015 for y in range(2015, 2027) for m in range(1, 13)}
    out = rs.rice_steps(sh, price)
    assert out["2020-2021"]["gap"] and "January 2021" in out["2020-2021"]["why"]
    assert "price_change_pct" not in out["2020-2021"]
    assert out["2021-2022"]["price_change_pct"] == pytest.approx((107 / 106 - 1) * 100)
    assert out["2024-2025"]["months"] == ["2024-03", "2025-02"] and out["2025-2026"]["months"] == ["2025-02", "2026-02"]


def test_q5_years_are_the_twelve_march_years():
    assert rc.Q5_2["years"] == tuple(range(2014, 2026)) and rc.Q5_2["need"] == 10 and rc.Q5_2["beside"] == 2013
    assert rc.Q5_4["years"] == tuple(range(2014, 2026)) and rc.M5_4["years"] == tuple(range(2014, 2026))
