"""Eligibility, the central product, Q1, Q2, Q6 and Q8-1 on made-up data, every outcome label."""
import math
from datetime import date, timedelta

import numpy as np
import pytest

import hh_checks as k
import hh_common as c
import hh_register as reg


# ── eligibility, seams, smoke excess, central product ────────────────────────────────────────────────────────
def test_eligible_season():
    assert k.eligible_season(0.95, "fit") and k.eligible_season(1.0, "not testable")
    assert not k.eligible_season(0.94, "fit") and not k.eligible_season(1.0, "not fit")


def test_seams_and_smoke_excess():
    g3 = {"CAMS-F": {"status": "not comparable"}, "GEOS-CF": {"status": "comparable"}}
    assert k.seam_between("CAMS-F", 2015, 2026, g3) and not k.seam_between("CAMS-F", 2015, 2019, g3)
    assert not k.seam_between("GEOS-CF", 2019, 2026, g3) and not k.seam_between("MERRA-2", 2015, 2026, g3)
    assert not k.has_smoke_excess("CAMS-F", 2026, True, g3) and k.has_smoke_excess("CAMS-F", 2019, True, g3)
    assert not k.has_smoke_excess("CAMS-R", 2026, True, g3) and not k.has_smoke_excess("MERRA-2", 2026, False, g3)
    g3u = {"CAMS-F": {"status": "undecidable"}}
    assert not k.has_smoke_excess("CAMS-F", 2026, True, g3u)
    elig = {2015: True, 2026: True}
    assert k.eligible_pair("MERRA-2", 2026, 2015, elig, True, g3)
    assert not k.eligible_pair("CAMS-F", 2026, 2015, elig, True, g3)


def test_central_product_ties_to_three_decimals():
    assert k.central_product({"MERRA-2": 0.61, "GEOS-CF": 0.70})["product"] == "GEOS-CF"
    assert k.central_product({"CAMS-F": 0.70049, "GEOS-CF": 0.7004})["product"] == "CAMS-F"     # tie at 0.700
    assert k.central_product({"MERRA-2": 0.6999, "CAMS-F": 0.70049})["product"] == "MERRA-2"    # 0.700 tie
    assert k.central_product({})["product"] is None


# ── Q1 ───────────────────────────────────────────────────────────────────────────────────────────────────────
@pytest.mark.parametrize("rs,want", [
    ({"MERRA-2": 1.11, "CAMS-F": 2.0}, "2026 was worse"),
    ({"MERRA-2": 0.89, "CAMS-F": 0.5}, "2026 was milder"),
    ({"MERRA-2": 1.11, "CAMS-F": 1.10}, "the products disagree"),
    ({"MERRA-2": 0.95, "CAMS-F": 1.05}, "the products disagree"),
    ({"MERRA-2": 3.0}, "undecidable")])
def test_q1_labels(rs, want):
    assert k.q1(rs)["status"] == want


def test_ratio_edge_cases():
    assert k.ratio(10, 0) == math.inf and math.isnan(k.ratio(0, 0)) and k.ratio(6, 3) == 2


# ── Q2 ───────────────────────────────────────────────────────────────────────────────────────────────────────
def test_top10_tie_rule():
    vals = {f"r{i:02d}": float(20 - i) for i in range(12)}
    vals["r10"] = vals["r09"]                                      # tie at the tenth place
    other = {"r09": 1.0, "r10": 5.0}
    top = k.top10(vals, other, "other-then-code")
    assert "r10" in top and "r09" not in top and len(top) == 10
    with pytest.raises(ValueError):
        k.top10(vals, other, "something else")


def test_q2_1_stable_and_unstable():
    a = [f"r{i}" for i in range(10)]
    b7 = a[:7] + ["x1", "x2", "x3"]
    b6 = a[:6] + ["x1", "x2", "x3", "x4"]
    assert k.q2_1({"MERRA-2": (a, a), "CAMS-F": (b7, b7)})["status"] == "stable"
    assert k.q2_1({"MERRA-2": (a, a), "CAMS-F": (b7, b6)})["status"] == "unstable"
    assert k.q2_1({"MERRA-2": (a, a)})["status"] == "undecidable"


@pytest.mark.parametrize("shares,want", [
    ({"M": (0.11, 0.10), "C": (0.12, 0.10)}, "over-represented"),
    ({"M": (0.09, 0.10), "C": (0.08, 0.10)}, "under-represented"),
    ({"M": (0.11, 0.10), "C": (0.08, 0.10)}, "the products disagree"),
    ({"M": (0.105, 0.10), "C": (0.11, 0.10)}, "about in proportion"),
    ({}, "undecidable")])
def test_q2_2_labels(shares, want):
    assert k.q2_2(shares)["status"] == want


# ── Q6 ───────────────────────────────────────────────────────────────────────────────────────────────────────
@pytest.mark.parametrize("rho,n,g1,want", [(0.6, 10, True, "follows the smoke"), (0.59, 10, True, "partly"),
                                            (0.4, 10, True, "partly"), (0.39, 10, True, "does not"),
                                            (0.9, 9, True, "undecidable"), (0.9, 20, False, "undecidable")])
def test_q6_1(rho, n, g1, want):
    assert k.q6_1(rho, n, g1)["status"] == want


@pytest.mark.parametrize("lo,hi,want", [(0.5, 0.79, "reads low"), (1.26, 2.0, "reads high"),
                                        (0.8, 1.25, "within about a quarter"), (0.7, 1.1, "unclear")])
def test_band_verdict(lo, hi, want):
    assert k.band_verdict(lo, hi) == want


def _season(n=60, ratio=1.0, smoke_every=2, jitter=0.0, seed=0):
    rng = np.random.default_rng(seed)
    ground = np.full(n, 100.0)
    model = ground * ratio * (1 + jitter * rng.normal(size=n))
    return {"model": model, "ground": ground, "smoke": [i % smoke_every == 0 for i in range(n)]}


def test_q6_2_verdicts():
    gen = np.random.default_rng(1)
    assert k.q6_2([_season(ratio=0.5)], gen)["status"] == "reads low"
    assert k.q6_2([_season(ratio=1.6)], gen)["status"] == "reads high"
    assert k.q6_2([_season(ratio=1.0, jitter=0.02)], gen)["status"] == "within about a quarter"
    assert k.q6_2([_season(ratio=0.85, jitter=0.4)], gen)["status"] == "unclear"
    assert k.q6_2([_season(n=18, smoke_every=2)], gen)["status"] == "undecidable"          # 9 smoke days
    pooled = k.q6_2([_season(ratio=0.5, seed=1), _season(ratio=0.5, seed=2)], gen)
    assert pooled["n_smoke_days"] == 60


def test_q6_2_pky_needs_both_verdicts_equal():
    gen = np.random.default_rng(2)
    a, b = [_season(ratio=0.5)], [_season(ratio=1.0, jitter=0.01)]
    assert k.q6_2_pky(a, b, gen)["status"] == "undecidable"
    assert k.q6_2_pky(a, a, gen)["status"] == "reads low"


def test_q6_3():
    x = np.linspace(0, 1, 40)
    g_hi = 30 + 60 * x
    assert k.q6_3(x, g_hi, "Palangka Raya")["status"] == "tracks it"
    assert k.q6_3(-x, g_hi, "Palangka Raya")["status"] == "does not"
    assert k.q6_3(x[:29], g_hi[:29], "Palangka Raya")["status"] == "undecidable"
    assert k.q6_3(x, np.full(40, 20.0) + x, "Singapore")["status"] == "undecidable"     # < 10 days above 37.5
    rng = np.random.default_rng(5)
    noisy = g_hi + rng.normal(scale=25, size=40)
    r = k.q6_3(x, noisy, "Palangka Raya")
    assert r["status"] in ("tracks it", "partly", "does not") and r["n_days"] == 40


def test_q6_4():
    n = 120
    smoke = np.array([i % 4 == 0 for i in range(n)])
    other = ~smoke
    overpass = np.ones(n, bool)
    valid = np.where(smoke, np.arange(n) % 8 != 0, True)          # half the smoke days blind, no clear day blind
    out = k.q6_4(overpass, valid, smoke, other, np.random.default_rng(0))
    assert out["status"] == "blind more often on bad days" and out["share_smoke_blind"] == pytest.approx(0.5)
    out = k.q6_4(overpass, np.ones(n, bool), smoke, other, np.random.default_rng(0))
    assert out["status"] == "not shown"
    few = smoke & (np.arange(n) < 56)                               # 14 smoke days
    assert k.q6_4(overpass, valid, few, other, np.random.default_rng(0))["status"] == "undecidable"


def test_q6_5():
    sg = [_season(ratio=0.5)]                                       # model half the ground: k = 2
    assert k.q6_5_factor(sg) == pytest.approx(2.0)
    good = [_season(ratio=0.5)]
    out = k.q6_5("reads low", sg, good, good)
    assert out["status"] == "the correction holds" and out["k"] == pytest.approx(2.0)
    bad = [_season(ratio=0.25)]                                     # corrected 0.5: outside 0.7-1.3
    assert k.q6_5("reads low", sg, bad, bad)["status"] == "it does not"
    assert k.q6_5("reads low", sg, good, bad)["status"] == "undecidable"
    assert k.q6_5("within about a quarter", sg, good, good)["status"] == "not run"
    assert k.correction_dimension("the correction holds", 2.0) == [2.0]
    assert k.correction_dimension("it does not", 2.0) == [None, 2.0]
    assert k.correction_dimension("undecidable", 2.0) == [None]


# ── Q8-1 ─────────────────────────────────────────────────────────────────────────────────────────────────────
def test_school_days_skip_weekends_and_holidays():
    ds = k.school_days(date(2026, 8, 28), date(2026, 9, 4), {date(2026, 9, 1)})
    assert date(2026, 8, 29) not in ds and date(2026, 9, 1) not in ds and len(ds) == 5


def _q81_inputs(n_reg=10, cover_high=True, clean_orders=False):
    days = k.school_days(date(2026, 9, 1), date(2026, 9, 30), set())
    x, cov, regs = {}, {}, []
    for i in range(n_reg):
        r = f"62{i:02d}"
        regs.append(r)
        x[r] = {d: (300.0 if j < 10 else 30.0) for j, d in enumerate(days)}       # 10 high days, then clean
        if cover_high:
            cov[r] = set(days[:10])
        if clean_orders:
            cov[r] = set(days[10:20])
    return x, cov, regs, days


def test_q8_1_outcomes():
    x, cov, regs, days = _q81_inputs()
    out = k.q8_1(x, cov, regs, days, "usable", True, True)
    assert out["status"] == "orders covered most of our model's high days" and out["share_a"] == 1.0
    x, cov, regs, days = _q81_inputs(cover_high=False, clean_orders=True)
    assert k.q8_1(x, cov, regs, days, "usable", True, True)["status"] == "little overlap with our model's high days"
    x, cov, regs, days = _q81_inputs()
    for r in regs:
        cov[r] |= set(days[10:14])                                  # some clean order days: (b) 4/14 > 1/5
    assert k.q8_1(x, cov, regs, days, "usable", True, True)["status"] == "partly"


def test_q8_1_undecidable_conditions_and_band():
    x, cov, regs, days = _q81_inputs()
    assert k.q8_1(x, cov, regs, days, "not usable", True, True)["status"] == "undecidable"
    assert k.q8_1(x, cov, regs[:9], days, "usable", True, True)["status"] == "undecidable"
    assert k.q8_1(x, cov, regs, days, "usable", False, True)["status"] == "undecidable"
    assert k.q8_1(x, cov, regs, days, "usable", True, False)["status"] == "undecidable"
    for r in regs:                                                   # every day near the trigger: all left out
        x[r] = {d: 150.0 for d in days}
    out = k.q8_1(x, cov, regs, days, "usable", True, True)
    assert out["status"] == "undecidable" and out["share_left_out"] == 1.0


def test_register_coverage_rules():
    prov = {"62": ["6201", "6202"]}
    orders = [
        dict(order_id="a", area_level="regency", bps_code="6201", bps_prov_code="62", issuer_level="regency_dinas",
             levels="", mode="PJJ", start_date="2026-09-01", end_date="2026-09-03", dates_conflict="no"),
        dict(order_id="b", area_level="province", bps_code="", bps_prov_code="62", issuer_level="province_dinas",
             levels="SMA;SMK", mode="PJJ", start_date="2026-09-10", end_date="2026-09-11", dates_conflict="no"),
        dict(order_id="c", area_level="kecamatan", bps_code="6202", bps_prov_code="62", issuer_level="regency_dinas",
             levels="PAUD;SD;SMP", mode="PJJ", start_date="2026-09-15", end_date="2026-09-16", dates_conflict="no"),
        dict(order_id="d", area_level="regency", bps_code="6202", bps_prov_code="62", issuer_level="regency_dinas",
             levels="PAUD;SD;SMP", mode="terbatas", start_date="2026-09-20", end_date="2026-09-21",
             dates_conflict="no"),
        dict(order_id="e", area_level="province", bps_code="", bps_prov_code="62", issuer_level="governor",
             levels="PAUD;SD;SMP;SMA", mode="libur", start_date="2026-09-25", end_date="2026-09-25",
             dates_conflict="no")]
    cov = reg.covered_days(orders, prov, date(2026, 8, 28), date(2026, 10, 31))
    assert cov["6201"] == {date(2026, 9, 1), date(2026, 9, 2), date(2026, 9, 3), date(2026, 9, 25)}
    assert cov["6202"] == {date(2026, 9, 25)}                       # kecamatan, SMA-only and limited orders do not
