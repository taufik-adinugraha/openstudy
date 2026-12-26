"""Baselines, death lines (A), (B), (C), the floor, the grid and Q7-1..Q7-5 on made-up numbers."""
import csv
import gzip
import math
from datetime import date

import numpy as np
import pytest

import hh_common as c
import hh_deaths as dt
import hh_smoke as sm
from conftest import make_daily


def ghe_fake(scale=1.0):
    """Deaths by GHE group (made up): all, injuries, ncd, lri; natural and ncd_lri derived as the reader does."""
    base = {"0-4": 100, "5-14": 20, "15-29": 60, "30-49": 200, "50-59": 300, "60-69": 500, "70+": 900}
    out = {}
    for g, v in base.items():
        d = {"all": v * scale, "injuries": 0.1 * v * scale, "ncd": 0.6 * v * scale, "lri": 0.1 * v * scale}
        d["natural"] = d["all"] - d["injuries"]
        d["ncd_lri"] = d["ncd"] + d["lri"]
        out[g] = d
    return out


WPP_POP = np.full(101, 1000.0)                 # 1,000 people at every single age


def wp_fake(n=3, per_band=100.0):
    return {b: np.full(n, per_band) for b in dt.WORLDPOP_BANDS}


# ── spec files ───────────────────────────────────────────────────────────────────────────────────────────────
def test_gemm_parameters_from_the_frozen_csv():
    p = dt.gemm_params()
    assert p["25-29"][0] == pytest.approx(0.1585) and p["80+"][0] == pytest.approx(0.1141)
    assert p["30-34"][1:] == (1.6, 15.5, 36.8, 2.4)
    q = dt.gemm_params("without Chinese Male Cohort")
    assert q["80+"][0] == pytest.approx(0.0979) and q["50-54"][1:4] == (1.5, 10.4, 25.9)
    f = dt.death_functions()
    assert {"A-low", "A-centre", "A-high", "A-crippa", "A-crea", "B-centre", "B-who", "B-one", "B-kiely",
            "C-mehta", "C-xue"} <= set(f)
    assert c.A_RR10 == {"A-low": 1.0065, "A-centre": 1.019, "A-high": 1.022}


# ── band rates and people ────────────────────────────────────────────────────────────────────────────────────
def test_band_rate_contained_and_straddling():
    ghe = ghe_fake()
    assert dt.band_rate(ghe, WPP_POP, (25, 30), "all") == pytest.approx(60 / 15000)          # inside 15-29
    assert dt.band_rate(ghe, WPP_POP, (80, 101), "all") == pytest.approx(900 / 31000)        # inside 70+
    # under 18: 0-4 (5 ages), 5-14 (10), 15-17 (3 of 15-29), weighted by WPP's single-age people
    want = (5000 * 100 / 5000 + 10000 * 20 / 10000 + 3000 * 60 / 15000) / 18000
    assert dt.band_rate(ghe, WPP_POP, (0, 18), "all") == pytest.approx(want)
    pop = WPP_POP.copy()
    pop[30:50] *= 3                                                                          # weights follow WPP
    w = dt.band_rate(ghe, pop, (30, 101), "all")
    assert w == pytest.approx((60000 * 200 / 60000 + 10000 * 300 / 10000 + 10000 * 500 / 10000
                               + 31000 * 900 / 31000) / 111000)


def test_worldpop_band_people(monkeypatch):
    wp = {b: np.array([float(i + 1)]) for i, b in enumerate(dt.WORLDPOP_BANDS)}
    assert dt.worldpop_band_people(wp, (80, 101))[0] == wp["t_80"][0] + wp["t_85"][0] + wp["t_90"][0]
    assert dt.worldpop_band_people(wp, (0, 5))[0] == wp["t_00"][0] + wp["t_01"][0]
    with monkeypatch.context() as m:                       # before Amendment 1 set the under-18 share, it stopped
        m.setitem(c.PENDING["under-18 people"], "value", None)
        with pytest.raises(c.StopForAmendment):
            dt.worldpop_band_people(wp, (0, 18))
    v = dt.worldpop_band_people(wp, (0, 18), under18_t15_share=0.6)[0]
    assert v == pytest.approx(sum(wp[b][0] for b in ("t_00", "t_01", "t_05", "t_10")) + 0.6 * wp["t_15"][0])
    with pytest.raises(ValueError):
        dt.worldpop_band_people(wp, (0, 7))


# ── standardisation ──────────────────────────────────────────────────────────────────────────────────────────
def test_indirect_standardisation_matches_bps_by_construction():
    ghe, wp = ghe_fake(), wp_fake(4)
    reg_prov = ["11", "11", "12", "12"]
    cdr, bps_pop = {"11": 6.0, "12": 7.0}, {"11": 50000.0, "12": 80000.0}
    b = dt.baseline_ghe_bps(ghe, WPP_POP, wp, reg_prov, cdr, bps_pop, under18_t15_share=0.6)
    tot = sum(b["deaths"][("all", band)] for band in dt.WORLDPOP_BANDS)
    assert tot[:2].sum() == pytest.approx(6.0 * 50000 / 1000) and tot[2:].sum() == pytest.approx(7.0 * 80000 / 1000)
    assert dt.daily_all_cause(b).sum() == pytest.approx((300 + 560) / 365)
    # natural < all; NCD+LRI = NCD + LRI; under-five LRI uses the 0-4 rate
    assert (b["deaths"][("natural", "30+")] < b["deaths"][("all", "30+")]).all()
    nl = b["deaths"][("ncd_lri", "50-54")]
    assert np.allclose(nl, b["deaths"][("ncd", "50-54")] + b["deaths"][("lri", "50-54")])


def test_scaling_parent_fallback():
    s = dt.scaling(np.array([10.0, 10.0, 5.0]), ["91", "91", "92"], {"91": 5.0}, {"91": 4000.0}, {"92": "91"})
    assert s["91"] == pytest.approx(1.0) and s["92"] == pytest.approx(1.0)


def test_alternative_baseline_spreads_wpp_deaths_by_people():
    ghe, wp = ghe_fake(), wp_fake(2)
    wp["t_30"] = np.array([100.0, 300.0])
    deaths = np.full(101, 10.0)                                    # 10 deaths at every single age
    b = dt.baseline_wpp(ghe, deaths, wp, under18_t15_share=0.6)
    v = b["deaths"][("all", "t_30")]
    assert v.sum() == pytest.approx(50.0) and v[1] == pytest.approx(3 * v[0])
    nat = b["deaths"][("natural", "30-34")]
    assert nat.sum() == pytest.approx(50.0 * 0.9)


# ── line (A) ─────────────────────────────────────────────────────────────────────────────────────────────────
def test_line_a_formula_cap_and_share_over_200():
    d = np.array([1.0])                                            # one death a day
    r = dt.line_a(np.array([[10.0]]), d, 1.019)
    assert r["deaths"] == pytest.approx(1 - math.exp(-math.log(1.019)))
    r = dt.line_a(np.array([[300.0], [10.0]]), d, 1.019)
    capped = 1 - math.exp(-math.log(1.019) / 10 * 200)
    assert r["deaths"] == pytest.approx(capped + 1 - 1 / 1.019)
    assert r["share_over_200"] == pytest.approx(capped / r["deaths"])
    assert dt.line_a(np.array([[300.0]]), d, 1.017, cap=None)["deaths"] == \
        pytest.approx(1 - math.exp(-math.log(1.017) / 10 * 300))
    assert dt.line_a_daily(np.array([[-5.0], [10.0]]), d, 0.00104) == pytest.approx(1 - math.exp(-0.0104))


# ── lines (B) and (C) ────────────────────────────────────────────────────────────────────────────────────────
def test_gemm_rr_and_af_sign():
    p = dt.gemm_params()["50-54"]
    assert dt.gemm_rr(2.4, *p[:4]) == pytest.approx(1.0) and dt.gemm_rr(1.0, *p[:4]) == pytest.approx(1.0)
    z = 20 - 2.4
    want = math.exp(p[0] * math.log(z / p[1] + 1) / (1 + math.exp(-(z - p[2]) / p[3])))
    assert dt.gemm_rr(20.0, *p[:4]) == pytest.approx(want)
    d = {b: np.array([100.0]) for b in dt.GEMM_BANDS}
    up = dt.line_b_gemm(np.array([20.0]), np.array([5.0]), d, dt.gemm_params())
    down = dt.line_b_gemm(np.array([20.0]), np.array([-5.0]), d, dt.gemm_params())
    assert up["deaths"] > 0 > down["deaths"]                       # a negative D is kept as it is
    hi = dt.line_b_gemm(np.array([48.0]), np.array([5.0]), d, dt.gemm_params())
    assert hi["share_over_50"] == pytest.approx(1.0) and up["share_over_50"] == 0


@pytest.mark.parametrize("x0,delta,want", [(45, 10, 5), (60, 10, 0), (20, -5, 0), (10, 5, 5), (49, 0.5, 0.5)])
def test_capped_delta(x0, delta, want):
    assert dt.capped_delta(x0, delta) == pytest.approx(want)


def test_linear_ends_and_children():
    d = np.array([1000.0])
    assert dt.line_b_who(np.array([20.0]), np.array([10.0]), d) == pytest.approx(1000 * (1 - math.exp(-math.log(1.08))))
    assert dt.line_b_one(np.array([20.0]), np.array([10.0]), d) == pytest.approx(100.0)
    assert dt.line_b_one(np.array([45.0]), np.array([10.0]), d) == pytest.approx(50.0)
    assert dt.line_c_mehta(np.array([20.0]), np.array([10.0]), d) == pytest.approx(120.0)
    assert dt.line_c_xue(np.array([20.0]), np.array([10.0]), d) == pytest.approx(1000 * (1 - 1.0231 ** -10))


# ── one grid cell with its floor ─────────────────────────────────────────────────────────────────────────────
def _product(smoke=40.0, units=("r1", "r2")):
    # quiet years at a flat 20 with a small spread, 2026 with smoke added from 1 July
    def val(d, i):
        if d.year == 2026:
            return 20 + (smoke if d >= date(2026, 7, 1) else 0)
        return {2016: 18, 2017: 20, 2018: 22}[d.year]
    return make_daily([2016, 2017, 2018, 2026], list(units), val)


def _base(n=2):
    return dt.baseline_ghe_bps(ghe_fake(), WPP_POP, wp_fake(n), ["11"] * n, {"11": 6.0}, {"11": 60000.0},
                               under18_t15_share=0.6)


def test_lines_for_subtracts_the_floor():
    f = _product()
    out = dt.lines_for(f, [2016, 2017, 2018], _base())
    raw, fl, net = out["raw"], out["floor"], out["net"]
    assert set(raw) == {"A-low", "A-centre", "A-high", "B-centre", "B-centre-without-cohort", "B-who", "B-one",
                        "C-mehta", "C-xue"}
    for fid in raw:
        assert net[fid] == pytest.approx(raw[fid] - fl[fid])
    assert raw["A-low"] < raw["A-centre"] < raw["A-high"]
    # quiet years 18, 20, 22: leave-one-out excesses -3, 0, +3 per day -> (A)'s floor is positive (max(0, e))
    # (B)'s floor nearly cancels (signed sums -3, 0, +3 a day; GEMM's curvature leaves a small remainder)
    assert fl["A-centre"] > 0 and abs(fl["B-centre"]) < 0.01 * abs(raw["B-centre"])
    k2 = dt.lines_for(f, [2016, 2017, 2018], _base(), k=2.0)
    assert k2["raw"]["A-centre"] > raw["A-centre"]
    # k also scales the background: x0 40, D 27 -> the 50 cap leaves Dc = 10 (13.5 without k)
    assert k2["raw"]["B-one"] < raw["B-one"]


def test_lines_without_three_quiet_years_have_no_floor():
    out = dt.lines_for(_product(), [2016, 2017], _base())
    assert out["floor"] == {} and out["net"] == {}


def test_grid_central_cell_extremes_and_q7_1_widening():
    def cell(a, b):
        return {"net": {"A-low": a * 0.5, "A-centre": a, "A-high": a * 1.2, "B-centre": b, "B-who": b * 0.8,
                        "B-one": b * 1.5, "B-centre-without-cohort": b * 0.9, "C-mehta": 3.0, "C-xue": 7.0},
                "floor": {"A-centre": 1.0, "B-centre": 2.0}}
    cells = {("MERRA-2", None, "ghe_bps"): cell(100, 1000), ("CAMS-F", None, "wpp"): cell(80, 1200)}
    g = dt.grid(cells, ("MERRA-2", None, "ghe_bps"))
    assert g["A_central"] == 100 and g["B_central"] == 1000 and g["C_range"] == (3.0, 7.0)
    assert g["A_lowest"][0] == 40 and g["A_highest"][0] == 120 and g["B_highest"][0] == 1800
    assert g["licence"].startswith("Computed with WHO Global Health Estimates 2023")
    w = dt.grid(cells, ("MERRA-2", None, "ghe_bps"), q71_f=2.0)          # ours twice Crippa's: low end halves
    assert w["A_lowest"][0] == pytest.approx(20) and w["A_highest"][0] == pytest.approx(120)
    w = dt.grid(cells, ("MERRA-2", None, "ghe_bps"), q71_f=0.5)          # half: the high end doubles
    assert w["A_lowest"][0] == pytest.approx(40) and w["A_highest"][0] == pytest.approx(240)


# ── Q7 checks ────────────────────────────────────────────────────────────────────────────────────────────────
def test_q7_1():
    assert dt.q7_1(10000, 488e6)["status"] == "reproduces"
    r = dt.q7_1(30000, 488e6)
    assert r["status"] == "does not" and r["f"] == pytest.approx(30000 / 11880)
    assert dt.q7_1(10000, 420e6)["status"] == "undecidable"
    assert dt.q7_1(6153, 530e6)["status"] == "reproduces"


def test_q7_2():
    assert dt.q7_2(40000, 477e6, 255e6)["status"] == "reproduces"
    assert dt.q7_2(60000, 477e6, 255e6)["status"] == "does not"
    assert dt.q7_2(40000, 477e6, 220e6)["status"] == "undecidable"


def test_q7_3():
    assert dt.q7_3(1000, True)["status"] == "consistent" and dt.q7_3(3500, True)["status"] == "the fields disagree"
    assert dt.q7_3(None, False)["status"] == "undecidable"


def test_q7_4():
    fire = ["14", "15", "16", "61", "62", "63", "64", "95"]
    bps = {p: 100.0 for p in fire}
    exp = {p: 110.0 for p in fire[:6]} | {p: 130.0 for p in fire[6:]}
    assert dt.q7_4(exp, bps, fire)["status"] == "sane"
    exp["14"] = 120.0
    assert dt.q7_4(exp, bps, fire)["status"] == "off"
    bps7 = {p: 100.0 for p in fire[:7]}                            # var 2809 without one: need ceil(0.75 x 7) = 6
    exp7 = {p: 100.0 for p in fire[:5]} | {"63": 130.0, "64": 100.0}
    r = dt.q7_4(exp7, bps7, fire)
    assert r["needed"] == 6 and r["status"] == "sane"


def test_q7_5():
    assert dt.q7_5(0.25, 0.1)["status"] == "within the studies"
    assert dt.q7_5(0.26, 0.1)["status"] == "leans beyond them"
    assert dt.q7_5(0.1, 0.3)["status"] == "leans beyond them"


# ── readers on synthetic files ───────────────────────────────────────────────────────────────────────────────
def test_read_ghe_synthetic(tmp_path):
    from openpyxl import Workbook
    wb = Workbook()
    wb.active.title = "Notes"
    for g in dt.GHE_GROUPS:
        ws = wb.create_sheet(g)
        ws.append(["Sex", "GHE code", None, "GHE cause", None, None, "Country or area", "Afghanistan", "Indonesia"])
        ws.append([None, None, None, None, None, None, "ISO-3 Code", "AFG", "IDN"])
        ws.append(["Persons", None, None, "Population ('000) (2)", None, None, None, 1.0, 2.0])
        for code, v in ((0, 10.0), (390, 1.0), (600, 6.0), (1510, 1.5)):
            ws.append(["Persons", code, None, "x", None, None, None, 99.0, v])
        ws.append(["Males", 0, None, "All Causes", None, None, None, 5.0, 5.0])
    p = tmp_path / "ghe.xlsx"
    wb.save(p)
    out = dt.read_ghe(p, ["IDN"])
    assert out["IDN"]["30-49"]["all"] == 10000.0 and out["IDN"]["70+"]["natural"] == 8500.0
    assert out["IDN"]["0-4"]["ncd_lri"] == 7000.0


def test_read_wpp_synthetic(tmp_path):
    p = tmp_path / "wpp.csv.gz"
    cols = ["SortOrder", "LocID", "Notes", "ISO3_code", "ISO2_code", "SDMX_code", "LocTypeID", "LocTypeName",
            "ParentID", "Location", "VarID", "Variant", "Time", "MidPeriod", "AgeGrp", "AgeGrpStart", "AgeGrpSpan",
            "PopMale", "PopFemale", "PopTotal"]
    with gzip.open(p, "wt", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(cols)
        for a in list(range(100)) + [100]:
            w.writerow([1, 360, "", "IDN", "ID", "", 4, "Country", 1, "Indonesia", 2, "Medium", 2023, 2023.5,
                        str(a) if a < 100 else "100+", a, 1 if a < 100 else -1, 1.0, 1.0, 2.0])
            w.writerow([1, 360, "", "IDN", "ID", "", 4, "Country", 1, "Indonesia", 2, "Medium", 2022, 2022.5,
                        str(a), a, 1, 9.0, 9.0, 18.0])
    out = dt.read_wpp_single(p, ["IDN"], 2023, "PopTotal")
    assert out["IDN"][0] == 2000.0 and out["IDN"][100] == 2000.0 and out["IDN"].sum() == 101 * 2000.0


def test_read_ghe_ignores_the_sheet_size_the_file_states(tmp_path):
    """WHO's sheets say they are one cell wide; read as stated, every row loses its columns (found 27 Dec 2026)."""
    import re
    import zipfile
    from openpyxl import Workbook
    wb = Workbook()
    wb.remove(wb.active)
    for k, g in enumerate(dt.GHE_GROUPS):
        ws = wb.create_sheet(g)
        ws.append(["Sex", "GHE code", "Cause", "Indonesia"])
        ws.append([None, None, "ISO-3 Code", "IDN"])
        for code, v in ((0, 10.0), (390, 1.0), (600, 6.0), (1510, 2.0)):
            ws.append(["Persons", code, "x", v + k])
    whole, cut = tmp_path / "whole.xlsx", tmp_path / "cut.xlsx"
    wb.save(whole)
    with zipfile.ZipFile(whole) as a, zipfile.ZipFile(cut, "w") as b:
        for n in a.namelist():
            x = a.read(n)
            if n.startswith("xl/worksheets/"):
                x, hits = re.subn(rb'<dimension ref="[^"]*"', b'<dimension ref="A1"', x)
                assert hits == 1
            b.writestr(n, x)
    got = dt.read_ghe(cut, ["IDN"])
    assert got == dt.read_ghe(whole, ["IDN"])
    assert got["IDN"]["0-4"] == {"all": 10000.0, "lri": 1000.0, "ncd": 6000.0, "injuries": 2000.0,
                                 "natural": 8000.0, "ncd_lri": 7000.0}
