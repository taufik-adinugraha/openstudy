"""Tests of checks_core on made-up data only (no input of the case is read). Run before the checks' first real run:

    python checks_selftest.py
"""

from __future__ import annotations

import datetime as dt
import math

import numpy as np

import checks_core as cc

TH = {  # the registered thresholds these tests touch (config.GATES), copied so the test needs numpy only
    "G-S1": {"agree_share": 0.60, "disagree_share": 0.40},
    "G-S4": {"agree_mad_mm": 5.0, "disagree_mad_mm": 10.0, "agree_r": 0.70, "disagree_r": 0.40, "min_range_mm": 10.0,
             "worsen_agree_mm": 2.0, "worsen_disagree_mm": 5.0},
    "G-S6": {"agree_r": 0.70, "disagree_r": 0.50, "agree_p10_mm": 10.0, "disagree_p10_mm": 20.0, "min_range_mm": 10.0,
             "agree_rms_mm": 5.0, "disagree_rms_mm": 10.0},
    "G-S9": {"agree_recall": 0.80, "disagree_recall": 0.60, "agree_fa_max": 0.075, "disagree_fa": 0.10,
             "agree_cluster_ratio": 1.5, "disagree_cluster_ratio": 2.0, "accel_agree_dv_mm": -2.0,
             "accel_disagree_dv_mm": 2.0, "steady_agree_dv_mm": -2.0, "steady_disagree_dv_mm": -5.0},
}


def test_time() -> None:
    assert cc.calendar_years(dt.date(2022, 1, 1), dt.date(2023, 12, 31)) == 2.0
    assert abs(cc.calendar_years(dt.date(2017, 1, 1), dt.date(2021, 12, 22)) - (5 - 9 / 365)) < 1e-9
    assert cc.tier(2.0)[:2] == ("2y", 30) and cc.tier(4.97)[:2] == ("3y", 40) and cc.tier(1.99)[:2] == ("1y", 20)
    assert cc.tier(0.9) is None
    assert cc.whole_years(dt.date(2017, 1, 1), dt.date(2021, 12, 22)) == [2017, 2018, 2019, 2020]
    assert cc.longest_run([2022, 2023, 2024], {2024}) == [2022, 2023]
    assert cc.longest_run([2017, 2018, 2019, 2020, 2021], {2019}) == [2017, 2018]
    assert cc.longest_run([2022, 2023, 2024], set()) == [2022, 2023, 2024]
    assert cc.stretch_without(dt.date(2017, 2, 6), dt.date(2021, 12, 31), [2024]) == (dt.date(2017, 2, 6), dt.date(2021, 12, 31))
    assert cc.stretch_without(dt.date(2017, 1, 1), dt.date(2025, 12, 31), [2019]) == (dt.date(2020, 1, 1), dt.date(2025, 12, 31))
    for d in (dt.date(2017, 1, 1), dt.date(2020, 2, 29), dt.date(2021, 12, 31)):
        assert cc.date_of(cc.decyear(d)) == d
    c = cc.monthly_candidates(dt.date(2017, 1, 17), dt.date(2025, 12, 25))
    assert c[0] == dt.date(2019, 2, 1) and c[-1] == dt.date(2023, 12, 1), (c[0], c[-1])


def test_rules() -> None:
    A, D, I, NT, P = cc.AGREES, cc.DISAGREES, cc.INCONCLUSIVE, cc.NOT_TESTABLE, cc.PENDING
    t = TH["G-S1"]
    assert cc.rule_gs1(0.0, t) == D and cc.rule_gs1(0.5, t) == I and cc.rule_gs1(0.6, t) == A
    assert cc.rule_gs3_site([A, A, A, A, I, I]) == A                   # exactly two thirds, none disagreeing
    assert cc.rule_gs3_site([A, A, A, I, I, I]) == I
    assert cc.rule_gs3_site([A, A, A, A, A, D]) == I                   # one in six disagrees: not more than a third
    assert cc.rule_gs3_site([A, A, A, A, D, D]) == I                   # two in six: exactly a third, not more
    assert cc.rule_gs3_site([A, A, A, D, D, D]) == D
    t = TH["G-S4"]
    assert cc.rule_gs4a(4.0, 0.8, 20, t) == A and cc.rule_gs4a(4.0, 0.1, 5, t) == A and cc.rule_gs4a(11, 0.9, 20, t) == D
    assert cc.rule_gs4a(4.0, 0.3, 20, t) == D and cc.rule_gs4a(6.0, 0.9, 20, t) == I
    assert cc.rule_gs4b(4.0, 3.0, t) == A and cc.rule_gs4b(4.0, 1.0, t) == I and cc.rule_gs4b(9.0, 3.0, t) == D
    t = TH["G-S6"]
    assert cc.rule_gs6(0.8, 5, 30, 99, t) == (A, "r") and cc.rule_gs6(0.4, 5, 30, 0, t) == (D, "r")
    assert cc.rule_gs6(0.0, 5, 5, 4, t) == (A, "rms") and cc.rule_gs6(0.9, 5, 5, 11, t) == (D, "rms")
    t = TH["G-S9"]
    assert cc.rule_gs9a(0.85, 0.05, t) == A and cc.rule_gs9a(0.55, 0.05, t) == D and cc.rule_gs9a(0.85, 0.09, t) == I
    assert cc.rule_gs9c(1.2, t) == A and cc.rule_gs9c(1.8, t) == I and cc.rule_gs9c(2.1, t) == D
    assert cc.rule_gs9d("accelerating", -3, -5, -1, t) == A and cc.rule_gs9d("accelerating", -3, -5, 1, t) == I
    assert cc.rule_gs9d("accelerating", 3, 1, 5, t) == D
    assert cc.rule_gs9d("steady", -1, -3, 1, t) == A and cc.rule_gs9d("steady", -6, -9, -2, t) == D
    assert cc.rule_gs9d("steady", -6, -9, 1, t) == I and cc.rule_gs9d("steady", -3, -5, -1, t) == I
    assert cc.every_testable([A, A, P, NT]) == A and cc.every_testable([A, D]) == D and cc.every_testable([P, NT]) == P
    assert cc.every_testable([NT]) == NT and cc.every_testable([A, I]) == I
    assert cc.every_listed([A, A, NT, NT]) == I and cc.every_listed([A, D, NT]) == D and cc.every_listed([A, A]) == A
    assert cc.every_listed([NT, NT]) == NT
    assert cc.gs9_check(A, A, I) == I and cc.gs9_check(A, D, I) == D and cc.gs9_check(A, A, A) == A


def test_agg() -> None:
    A, D, I, NT, P = cc.AGREES, cc.DISAGREES, cc.INCONCLUSIVE, cc.NOT_TESTABLE, cc.PENDING
    base = {"hcmc": P, "mekong": P, "bangkok": P, "manila": P}
    r = cc.agg({"jakarta": A, "semarang_demak": D, **base})
    assert r["outcome"] == P and r["n"] == 2 and r["sites_waiting_for_data"] == ["bangkok", "hcmc", "manila", "mekong"]
    r = cc.agg({"jakarta": A, "semarang_demak": NT, "hcmc": NT, "mekong": NT, "bangkok": P, "manila": P})
    assert r["outcome"] == P and r["n"] == 1                       # 1 + 2 waiting reaches 3
    r = cc.agg({"jakarta": A, "semarang_demak": NT, "hcmc": NT, "mekong": NT, "bangkok": NT, "manila": P})
    assert r["outcome"] == NT
    r = cc.agg({"jakarta": A, "semarang_demak": A, "hcmc": I, "mekong": NT, "bangkok": NT, "manila": NT})
    assert r["outcome"] == A                                       # n 3, n - 1 agree, none disagrees
    r = cc.agg({"jakarta": A, "semarang_demak": D, "hcmc": D, "mekong": A, "bangkok": NT, "manila": NT})
    assert r["outcome"] == D
    r = cc.agg({"jakarta": A, "semarang_demak": D, "hcmc": A, "mekong": A, "bangkok": NT, "manila": NT})
    assert r["outcome"] == I


def test_cmp() -> None:
    g, c = 0.001, 0.005
    w, n, nx, ny = 106.53, -5.93, 640, 640
    lay = cc.cmp_layout(w, n, nx, ny, g, c)
    assert lay["pad_l"] == 0 and lay["pad_t"] == 0 and lay["NX"] == 128 and lay["NY"] == 128
    assert abs(lay["lon"][0] - 106.5325) < 1e-9 and abs(lay["lat"][0] - (-5.9325)) < 1e-9
    lay2 = cc.cmp_layout(106.531, -5.932, 10, 10, g, c)
    assert lay2["pad_l"] == 1 and lay2["pad_t"] == 2, lay2
    vals = np.arange(ny * nx, dtype=float).reshape(ny, nx)
    members = np.ones((ny, nx), bool)
    v, nv = cc.cmp_aggregate(vals, members, lay, 0.2)
    assert v[0, 0] == np.median(vals[:5, :5]) and nv[0, 0] == 25
    vals2 = vals.copy()
    vals2[:5, :5] = np.nan
    vals2[0, :4] = 1.0                                             # 4 of 25 valid: under 20%
    v2, _ = cc.cmp_aggregate(vals2, members, lay, 0.2)
    assert np.isnan(v2[0, 0])
    vals2[1, 0] = 3.0                                              # 5 of 25: exactly 20%
    v2, _ = cc.cmp_aggregate(vals2, members, lay, 0.2)
    assert v2[0, 0] == 1.0
    i, j = cc.cmp_index([106.5326, 106.539], [-5.9301, -5.9399], lay, c)
    assert list(i) == [0, 1] and list(j) == [0, 1]
    assert abs(cc.cmp_mean(np.full((ny, nx), 0.3), lay)[5, 5] - 0.3) < 1e-12


def test_decompose() -> None:
    rng = np.random.default_rng(1)
    ve, vu = rng.normal(0, 5, (4, 4)), rng.normal(-20, 10, (4, 4))
    ea, ua, ed, ud = -0.62, 0.77, 0.63, 0.76
    la, ld = ea * ve + ua * vu, ed * ve + ud * vu
    r = cc.decompose(la, ld, np.full((4, 4), ea), np.full((4, 4), ua), np.full((4, 4), ed), np.full((4, 4), ud),
                     False, False, 100, 90)
    assert np.allclose(r["vert"], vu) and np.allclose(r["east"], ve) and (r["source"] == 1).all()
    r = cc.decompose(la, ld, np.full((4, 4), ea), np.full((4, 4), ua), np.full((4, 4), ed), np.full((4, 4), ud),
                     False, True, 100, 90)
    assert np.allclose(r["vert"], la / ua) and (r["source"] == 2).all()


def test_detector() -> None:
    rng = np.random.default_rng(2)
    dates = [dt.date(2017, 1, 1) + dt.timedelta(days=12 * k) for k in range(270)]
    t = np.array([cc.decyear(d) for d in dates])
    cand = cc.monthly_candidates(dates[0], dates[-1])
    Q1, Qh = cc.detector_basis(t, np.array([cc.decyear(d) for d in cand]))
    # exactness: RSS2 from the projections equals a direct two-segment fit at each candidate
    y = rng.normal(0, 3, t.size) + 5 * np.cos(2 * np.pi * t)
    F, k = cc.detector_F(y[:, None], Q1, Qh)
    tb = cc.decyear(cand[k[0]])
    G2 = np.column_stack([np.ones_like(t), t - t[0], np.cos(2 * np.pi * t), np.sin(2 * np.pi * t), np.maximum(0, t - tb)])
    G1 = G2[:, :4]
    rss1 = np.sum((y - G1 @ np.linalg.lstsq(G1, y, rcond=None)[0]) ** 2)
    rss2 = np.sum((y - G2 @ np.linalg.lstsq(G2, y, rcond=None)[0]) ** 2)
    assert abs(F[0] - (rss1 - rss2) / (rss2 / (t.size - 5))) < 1e-6 * F[0]
    # a clear break is found near its date; noise alone gives small F
    noise = rng.normal(0, 3, (t.size, 4000))
    tb_true = cc.decyear(dt.date(2021, 6, 1))
    Y = noise + 15 * np.maximum(0, t - tb_true)[:, None]
    F1, k1 = cc.detector_F(Y, Q1, Qh)
    F0, _ = cc.detector_F(noise, Q1, Qh)
    thr = np.quantile(F0, 0.95)
    assert (F1 > thr).mean() > 0.99
    found = np.array([cc.decyear(cand[x]) for x in k1])
    assert np.median(np.abs(found - tb_true)) < 0.2
    # the synthetic set: halves, equal dv shares, v0 t has no effect on F
    syn = cc.synthetic(rng.normal(0, 3, (t.size, 600)), t, t[(t - t[0] >= 2) & (t[-1] - t >= 2)], rng)
    assert syn["positive"].sum() == 300
    vals, counts = np.unique(syn["dv"][syn["positive"]], return_counts=True)
    assert list(vals) == [-20, -10, -5, 5, 10, 20] and (counts == 50).all()
    neg = ~syn["positive"]
    Fa, _ = cc.detector_F(syn["Y"][:, neg], Q1, Qh)
    Fb, _ = cc.detector_F(syn["Y"][:, neg] - (syn["v0"][neg][None, :] * (t - t[0])[:, None]), Q1, Qh)
    assert np.allclose(Fa, Fb)
    r = cc.one_segment_residual(Y[:, :3], t)
    G1 = np.column_stack([np.ones_like(t), t - t[0], np.cos(2 * np.pi * t), np.sin(2 * np.pi * t)])
    assert np.allclose(G1.T @ r, 0, atol=1e-6)


def test_bootstrap() -> None:
    rng = np.random.default_rng(3)
    t = np.array([cc.decyear(dt.date(2017, 1, 1) + dt.timedelta(days=12 * k)) for k in range(213)])
    a_true = -1.5
    tm = t - t.mean()
    s = 2 + -30 * tm + 0.5 * a_true * tm ** 2 + 4 * np.sin(2 * np.pi * t) + rng.normal(0, 2, t.size)
    f = cc.quad_fit(t, s)
    assert abs(f["a"] - a_true) < 0.5
    boot = cc.block_bootstrap_a(t, f["fitted"], f["resid"], np.random.default_rng(4), 5, 400)
    lo, hi = np.percentile(boot, [2.5, 97.5])
    assert lo < f["a"] < hi and hi - lo < 2
    assert math.isclose(cc.mad([1, 2, 3], [1, 1, 1]), 1.0) and math.isclose(cc.spread(np.arange(101)), 80.0)


if __name__ == "__main__":
    for name, fn in list(globals().items()):
        if name.startswith("test_"):
            fn()
            print("ok", name)
