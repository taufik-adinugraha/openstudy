"""Gates G-1..G-7 on made-up data, both sides of each mark."""
import math
from datetime import date, timedelta

import numpy as np
import pytest

import hh_common as c
import hh_gates as g
import hh_register as reg


def _nea(year, valid_days, value=lambda d: 20.0):
    out = {}
    for i, d in enumerate(c.window_days(year)):
        out[d] = {"pm25": value(d), "valid": i < valid_days, "valid_hours": 24 if i < valid_days else 10}
    return out


def test_spearman_and_ranks():
    assert g.spearman([1, 2, 3, 4], [10, 20, 30, 40]) == pytest.approx(1.0)
    assert g.spearman([1, 2, 3, 4], [4, 3, 2, 1]) == pytest.approx(-1.0)
    assert g.rankdata([10, 20, 20, 30]).tolist() == [1.0, 2.5, 2.5, 4.0]
    assert math.isnan(g.spearman([1, 1, 1], [1, 2, 3]))


def test_block_indices_are_runs_of_consecutive_positions():
    idx = g.block_indices(20, 7, np.random.default_rng(1))
    assert len(idx) == 20 and all(0 <= i < 20 for i in idx)
    assert all(idx[k + 1] == idx[k] + 1 for k in range(6))      # the first block is consecutive


# ── G-1 ──────────────────────────────────────────────────────────────────────────────────────────────────────
def test_g1_nea_80_percent_of_window_days():
    need = math.ceil(0.8 * 123)                                    # 99
    assert g.g1_nea(_nea(2019, need), [2019])[2019]["status"] == "complete"
    assert g.g1_nea(_nea(2019, need - 1), [2019])[2019]["status"] == "incomplete"


def test_g1_aeronet_30_days():
    daily = {date(2019, 7, 1) + timedelta(i): 0.5 for i in range(30)}
    daily[date(2019, 12, 1)] = 0.5                                  # outside the window: not counted
    assert g.g1_aeronet({"Jambi": daily}, [2019])["Jambi"][2019]["status"] == "complete"
    daily.pop(date(2019, 7, 1))
    assert g.g1_aeronet({"Jambi": daily}, [2019])["Jambi"][2019]["status"] == "incomplete"


# ── G-2 ──────────────────────────────────────────────────────────────────────────────────────────────────────
def _season(year, rho_sign=1.0, smoky=True):
    nea = _nea(year, 123, value=lambda d: 10.0 + (d - date(year, 7, 1)).days * (0.5 if smoky else 0.1))
    model = {d: (v["pm25"] if rho_sign > 0 else -v["pm25"]) for d, v in nea.items()}
    return nea, model


def test_g2_fit_not_fit_pooled_and_not_testable():
    nea15, m15 = _season(2015, +1)
    nea19, m19 = _season(2019, -1)
    nea23, m23 = _season(2023, +1, smoky=False)                  # fewer than 10 days above 37.5 -> pooled
    nea = {**nea15, **nea19, **nea23}
    g1 = g.g1_nea(nea, [2015, 2019, 2023])
    out = g.g2({2015: m15, 2019: m19, 2023: m23}, nea, g1)
    s = out["seasons"]
    assert s[2015]["status"] == "fit" and s[2019]["status"] == "not fit"
    assert s[2023]["judged_on"] == "pooled rho" and s[2023]["status"] == ("fit" if out["pooled_rho"] >= 0.4
                                                                         else "not fit")
    out2 = g.g2({2023: m23}, nea23, g.g1_nea(nea23, [2023]))
    assert out2["seasons"][2023]["status"] == "not testable"


def test_g2_rho_threshold_boundary():
    nea, _ = _season(2015)
    days = sorted(nea)
    rng = np.random.default_rng(3)
    base = np.array([nea[d]["pm25"] for d in days])
    for target, want in ((0.45, "fit"), (0.35, "not fit")):
        noise = rng.normal(size=len(days))
        for scale in np.linspace(0.1, 300, 4000):
            m = base + scale * noise
            r = g.spearman(m, base)
            if abs(r - target) < 0.01:
                break
        model = dict(zip(days, m))
        assert g.g2({2015: model}, nea, g.g1_nea(nea, [2015]))["seasons"][2015]["status"] == want


# ── G-3 ──────────────────────────────────────────────────────────────────────────────────────────────────────
def test_g3_camsf_range_geometric_mean_and_undecidable():
    m2 = {2015: 100.0, 2019: 100.0, 2023: 100.0, 2026: 100.0}
    early = {2015: 80.0, 2019: 100.0, 2023: 120.0}
    assert g.g3_camsf({**early, 2026: 110.0}, m2)["status"] == "comparable"            # inside the range
    assert g.g3_camsf({**early, 2026: 130.0}, m2)["status"] == "not comparable"        # outside, 1.3 vs gm ~0.99
    tight = {2015: 100.0, 2019: 100.0, 2023: 100.0}
    assert g.g3_camsf({**tight, 2026: 124.0}, m2)["status"] == "comparable"            # within 25% of the gm
    assert g.g3_camsf({**tight, 2026: 126.0}, m2)["status"] == "not comparable"
    r = g.g3_camsf({**tight}, m2)
    assert r["status"] == "undecidable" and r["treated_as"] == "not comparable"
    assert g.g3_camsf({**tight, 2026: 100.0}, {**m2, 2019: 0.0})["status"] == "undecidable"


def test_box_total_uses_area_and_window_days():
    days = [date(2026, 6, 30), date(2026, 7, 1)]
    ex = {"days": days, "e": np.array([[5.0, 5.0], [1.0, 2.0]])}
    s = g.box_total(ex, np.array([10.0, 100.0]), np.array([True, False]), 2026)
    assert s == pytest.approx(10.0)
    a = g.cell_areas_km2(np.array([0.0, 60.0]), 1.0, 1.0)
    assert a[0] == pytest.approx(12364, rel=0.01) and a[1] == pytest.approx(a[0] / 2, rel=0.01)


def test_g3_geoscf():
    rng = np.random.default_rng(0)
    v1 = rng.uniform(5, 200, 500)
    ex = v1 - 10
    assert g.g3_geoscf(v1, v1 * 1.10, ex)["status"] == "comparable"
    assert g.g3_geoscf(v1, v1 * 1.20, ex)["status"] == "not comparable"                 # ratio of sums 1.2
    assert g.g3_geoscf(v1, v1[::-1], ex)["status"] == "not comparable"                  # rho < 0.9
    r = g.g3_geoscf(v1[:9], v1[:9], np.full(9, 50.0))
    assert r["status"] == "undecidable" and r["treated_as"] == "not comparable"


# ── G-4 ──────────────────────────────────────────────────────────────────────────────────────────────────────
def test_g4_agrees_or_rescales():
    bps = {f"r{i}": 100.0 for i in range(10)}
    wp = {f"r{i}": 105.0 for i in range(9)} | {"r9": 150.0}                 # 9 of 10 within 10%
    assert g.g4(wp, bps)["status"] == "agrees"
    wp["r8"] = 130.0                                                        # 8 of 10
    out = g.g4(wp, bps)
    assert out["status"] == "rescaled" and out["scale"]["r8"] == pytest.approx(100 / 130)


# ── G-5 ──────────────────────────────────────────────────────────────────────────────────────────────────────
def test_g5_sum_within_one_percent():
    assert g.g5_table({"a": 500.0, "b": 505.0}, 1000.0)
    assert not g.g5_table({"a": 500.0, "b": 511.0}, 1000.0)
    assert not g.g5_table({}, 1000.0) and not g.g5_table({"a": 1.0}, float("nan"))


# ── G-6 and the edge rule ────────────────────────────────────────────────────────────────────────────────────
def _have(missing26=(), missing25=()):
    allw = set(range(1, 54))
    return {2025: allw - set(missing25), 2026: allw - set(missing26)}


def test_edge_rule_moves_outward_at_most_two_weeks():
    ew = g.edge_window(30, 35, _have(missing26=(30,)))
    assert ew["ok"] and ew["a"] == 29 and ew["b"] == 35
    ew = g.edge_window(30, 35, _have(missing26=(36, 37), missing25=()))
    assert ew["ok"] and ew["b"] == 37                               # end report M36 missing -> M38 -> b = 37
    assert not g.edge_window(30, 35, _have(missing26=(30, 29, 28)))["ok"]


def test_g6_parts():
    out = g.g6(30, 35, _have(), smoke_driven_2025_in_window=False)
    assert out["enters_q31_q32"] and out["enters_q33_q41"]
    out = g.g6(30, 35, _have(missing26=(25,)), smoke_driven_2025_in_window=False)
    assert not out["a_ok"] and not out["enters_q31_q32"]
    out = g.g6(30, 35, _have(missing25=(17, 26)), smoke_driven_2025_in_window=False)      # no longer needed (Am. 5)
    assert out["a_ok"] and out["enters_q31_q32"]
    out = g.g6(30, 35, _have(), smoke_driven_2025_in_window=True)
    assert not out["c_ok"] and not out["enters_q31_q32"]
    # weeks 31 and 32 cannot be formed in 2026 (M32 missing: count(31) = M32-M31, count(32) = M33-M32)
    out = g.g6(30, 35, _have(missing26=(32,)), smoke_driven_2025_in_window=False)
    assert out["weekly_share"][2026] == pytest.approx(4 / 6) and not out["b_ok"]
    assert out["enters_q31_q32"] and not out["enters_q33_q41"]


# ── G-7 (register arithmetic) ────────────────────────────────────────────────────────────────────────────────
def _order(oid, regency, start="2026-09-01", end="2026-09-05", area="regency", issuer="regency_dinas",
           levels="PAUD;SD;SMP", mode="PJJ", conflict="no", prov="61"):
    return dict(order_id=oid, area_level=area, bps_code=regency if area != "province" else "", bps_prov_code=prov,
                issuer_level=issuer, levels=levels, mode=mode, start_date=start, end_date=end, dates_conflict=conflict)


def test_g7_usable_and_not():
    prov = {"61": [f"61{i:02d}" for i in range(1, 13)]}
    good = [_order(f"o{i}", f"61{i:02d}") for i in range(1, 13)]
    out = reg.g7(good, prov)
    assert out["status"] == "usable" and out["n_qualifying"] == 12
    # open-ended, per-school, madrasah and conflicting dates count against a regency
    bad = [_order("x1", "6101", end=""), _order("x2", "6102", area="school"),
           _order("x3", "6103", issuer="kemenag", levels="MI;MTs"), _order("x4", "6104", conflict="yes")]
    out = reg.g7(good + bad, prov)
    assert out["per_regency"]["6101"] == {"orders": 2, "closed": 1}
    assert out["n_qualifying"] == 8 and out["status"] == "not usable"          # 8/12 < 80%
    assert reg.g7(good[:9], prov)["status"] == "not usable"                    # fewer than 10 regencies


def test_g7_province_order_belongs_to_every_regency():
    prov = {"15": ["1501", "1502"]}
    out = reg.g7([_order("p", "", area="province", prov="15", issuer="governor")], prov)
    assert out["regencies_with_any_order"] == 2
