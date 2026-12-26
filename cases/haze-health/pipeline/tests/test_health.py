"""Smoke weeks, placebos, pre-season, Q3-1..Q3-3, Q4-1, Q4-2, Q5-1, Q5-2 on made-up counts, every outcome."""
import math
from datetime import date, timedelta

import numpy as np
import pytest

import hh_common as c
import hh_health as h

SEVEN = c.kemenkes_seven()
WEEKS = range(1, 54)


def wd(year):
    return {w: c.epi_week_days(year, w) for w in range(1, 53)}


# ── smoke weeks, placebos, pre-season ────────────────────────────────────────────────────────────────────────
def test_smoke_weeks_need_two_smoke_driven_days():
    days = wd(2026)
    sd = {days[30][0], days[30][3], days[31][2]}
    assert h.smoke_weeks(sd, days, list(range(26, 44))) == [30]
    assert h.smoke_window([30, 33, 31]) == (30, 33) and h.smoke_window([]) is None


def test_placebo_provinces_rules():
    all_p = [r["bps_prov_code"] for r in c.provinces()]
    sw = {"MERRA-2": {"31": [30]}, "CAMS-F": {"33": []}}
    pl = h.placebo_provinces(all_p, sw)
    assert "31" not in pl                                   # a smoke week in one eligible product
    assert not set(pl) & set(SEVEN) and "95" not in pl       # the seven and South Papua
    assert not set(pl) & {"18", "36", "53"}                 # excluded in the provinces file
    assert "33" in pl and len(pl) == 38 - 7 - 1 - 3 - 1


def test_placebos_for_p_use_2025_smoke_in_the_window():
    days = [date(2025, 8, 1), date(2025, 8, 2)]
    assert h.placebos_for(days, ["31", "32"], {"32": {date(2025, 8, 2)}}) == ["31"]


def test_pre_season_smoky_any_week_with_two_plain_days_in_either_year():
    w = {2025: wd(2025), 2026: wd(2026)}
    assert not h.pre_season_smoky({2026: {w[2026][20][0]}}, w)
    assert h.pre_season_smoky({2025: set(w[2025][17][:2])}, w)
    assert h.pre_season_smoky({2026: set(w[2026][8][:2])}, w)           # Amendment 5: weeks 1-24, the reference's own
    assert not h.pre_season_smoky({2026: set(w[2026][25][:3])}, w)      # week 25 is not in the reference


# ── counts ───────────────────────────────────────────────────────────────────────────────────────────────────
def ytd_from_weekly(weekly: dict, year_weeks=WEEKS):
    """Build YTD tables: report Mn carries the sum of weeks 1..n-1."""
    out = {}
    for y, provs in weekly.items():
        out[y] = {}
        for n in year_weeks:
            out[y][n] = {p: sum(v.get(w, 0.0) for w in range(1, n)) for p, v in provs.items()}
    return out


def test_window_and_week_counts_and_pre_ratio():
    weekly = {2025: {"P": {w: 10.0 for w in WEEKS}}, 2026: {"P": {w: 12.0 for w in WEEKS}}}
    ytd = ytd_from_weekly(weekly)
    assert h.window_count(ytd, 2026, "P", 30, 33) == 48 and h.week_count(ytd, 2025, "P", 30) == 10
    assert h.pre_ratio(ytd, "P") == pytest.approx(1.2)
    assert h.later_ratio(ytd, "P") == pytest.approx(1.2)
    gone = {y: {n: t for n, t in tb.items() if (y, n) != (2026, 25)} for y, tb in ytd.items()}
    assert h.pre_count(gone, 2026, "P") == pytest.approx(12.0 * 24)           # M25 missing: midpoint of M24 and M26
    del gone[2026][26]
    assert math.isnan(h.pre_ratio(gone, "P"))
    del ytd[2026][34]
    assert math.isnan(h.window_count(ytd, 2026, "P", 30, 33))


def _scenario(extra_in_smoke=0.5, n_placebos=12, smoke_provs=SEVEN, control_rise=0.0, noise=0.0, seed=0):
    """Weekly counts: every province 100 a week in 2025, 110 in 2026 (reporting growth 1.1, seen in the pre-season
    too); smoke provinces get (1 + extra) on weeks 30-35 of 2026; placebos vary a little."""
    rng = np.random.default_rng(seed)
    provs = list(smoke_provs) + [f"Q{i}" for i in range(n_placebos)]
    wk = {2025: {}, 2026: {}}
    for p in provs:
        wk[2025][p] = {w: 100.0 for w in WEEKS}
        wk[2026][p] = {w: 110.0 * (1 + noise * rng.normal()) for w in WEEKS}
        if p in smoke_provs:
            for w in range(30, 36):
                wk[2026][p][w] *= (1 + extra_in_smoke + control_rise)
    return ytd_from_weekly(wk), provs


def _spec(provs, n_placebos, smoky=False):
    return {p: {"a": 30, "b": 35, "smoky": smoky, "placebos": [f"Q{i}" for i in range(n_placebos)]}
            for p in provs}


def test_q3_1_carried_extra_and_not_clearly():
    ytd, _ = _scenario(extra_in_smoke=0.5, noise=0.02)
    r = h.province_ratios(ytd, _spec(SEVEN, 12))
    out = h.q3_1(r)
    assert out["status"] == "the smoke weeks carried extra ISPA" and len(out["above"]) == 7
    p = SEVEN[0]
    assert r[p]["R_used"] == pytest.approx(1.1, rel=0.05) and r[p]["ratio"] == pytest.approx(1.5, rel=0.05)
    lo, hi = r[p]["excess_range"]
    assert lo == pytest.approx(r[p]["O"] - r[p]["E"])
    ytd, _ = _scenario(extra_in_smoke=0.0, noise=0.02)
    assert h.q3_1(h.province_ratios(ytd, _spec(SEVEN, 12)))["status"] == "not clearly more than without smoke"


def test_q3_1_left_out_and_undecidable():
    ytd, _ = _scenario(n_placebos=9)
    r = h.province_ratios(ytd, _spec(SEVEN, 9))
    assert all(v["left_out"] for v in r.values()) and h.q3_1(r)["status"] == "undecidable"
    ytd, _ = _scenario()
    r = h.province_ratios(ytd, _spec(SEVEN[:3], 12))
    assert h.q3_1(r)["status"] == "undecidable"                   # only 3 provinces


def test_q3_1_smoky_pre_season_uses_placebo_median_R():
    ytd, _ = _scenario(noise=0.0)
    p = SEVEN[0]
    for n in ytd[2026]:                                          # smoke in the 2026 pre-season inflates p's own R
        ytd[2026][n][p] += 100.0 * min(max(n - 10, 0), 14)
    r = h.province_ratios(ytd, _spec([p], 12, smoky=True))
    assert r[p]["R_used"] == pytest.approx(1.1) and r[p]["R_own"] > 1.3


def test_q3_2_controls_and_effect():
    ytd_c, _ = _scenario(extra_in_smoke=0.0, noise=0.02)
    quiet = h.q3_2_control(h.province_ratios(ytd_c, _spec(SEVEN, 12), min_expected=20))
    assert quiet["status"] == "quiet"
    ytd_r, _ = _scenario(extra_in_smoke=0.5, noise=0.02)
    rose = h.q3_2_control(h.province_ratios(ytd_r, _spec(SEVEN, 12), min_expected=20))
    assert rose["status"] == "rose"
    small = {2025: {n: {p: v / 50 for p, v in t.items()} for n, t in ytd_c[2025].items()},
             2026: {n: {p: v / 50 for p, v in t.items()} for n, t in ytd_c[2026].items()}}
    und = h.q3_2_control(h.province_ratios(small, _spec(SEVEN, 12), min_expected=20))
    assert und["status"] == "undecidable"                        # every E_p under 20
    assert h.q3_2_control({}, readable=False)["status"] == "undecidable"
    carried = "the smoke weeks carried extra ISPA"
    U = {"status": "undecidable"}
    assert h.q3_2_effect(carried, quiet, quiet)["q3_1_final"] == carried
    assert h.q3_2_effect(carried, rose, quiet)["q3_1_final"].startswith("recorded ISPA rose; we cannot separate")
    assert h.q3_2_effect(carried, U, U)["q3_1_final"] == "recorded ISPA rose; the controls could not be read"
    e = h.q3_2_effect(carried, quiet, U)
    assert e["q3_1_final"] == carried and e["undecidable_control_named"] == ["animal bites"]
    assert h.q3_2_effect("not clearly more than without smoke", rose, rose)["q3_1_final"] == \
        "not clearly more than without smoke"


def test_q3_3_about_more_less_not_run_undecidable():
    provs = SEVEN[:4]
    ratios = {p: {"O": 600.0, "E": 500.0, "placebo_ratio_median": 1.0, "R_used": 1.0} for p in provs}   # M = 400
    weeks = {p: [30, 31] for p in provs}
    e25 = {p: {30: 250.0, 31: 250.0} for p in provs}
    beta = math.log(1.041) / 10

    def s_for(target_p):                                   # choose s so that P (before floor) = target_p
        per = target_p / 8 / 250.0
        return {p: {30: math.log(1 + per) / beta, 31: math.log(1 + per) / beta} for p in provs}

    zero = {p: {30: 0.0, 31: 0.0} for p in provs}
    floor = {2016: zero, 2017: zero, 2018: zero}
    carried = "the smoke weeks carried extra ISPA"
    assert h.q3_3(carried, ratios, provs, e25, s_for(400.0), floor, weeks)["status"] == \
        "about what the literature predicts"
    assert h.q3_3(carried, ratios, provs, e25, s_for(100.0), floor, weeks)["status"] == "more than predicted"
    assert h.q3_3(carried, ratios, provs, e25, s_for(1000.0), floor, weeks)["status"] == "less than predicted"
    assert h.q3_3("not clearly more than without smoke", ratios, provs, e25, s_for(400), floor, weeks)["status"] \
        == "not run"
    e_missing = {p: {30: float("nan"), 31: 250.0} for p in provs}
    assert h.q3_3(carried, ratios, provs, e_missing, s_for(400), floor, weeks)["status"] == "undecidable"
    big_floor = {2016: s_for(800.0), 2017: s_for(800.0), 2018: s_for(800.0)}
    assert h.q3_3(carried, ratios, provs, e25, s_for(400.0), big_floor, weeks)["status"] == "undecidable"
    r = h.q3_3(carried, ratios, provs, e25, s_for(400.0), floor, weeks)
    assert r["P"]["central"]["P"] == pytest.approx(400.0) and r["M_over_P"] == pytest.approx(1.0)


# ── Q4-1 ─────────────────────────────────────────────────────────────────────────────────────────────────────
def _q41(lag=0, n_prov=4, seed=0, noise=0.05):
    rng = np.random.default_rng(seed)
    weeks = list(range(26, 44))
    s, x = {}, {}
    for i in range(n_prov):
        p = f"P{i}"
        sv = {w: float(rng.gamma(2, 10)) for w in range(20, 44)}
        s[p] = sv
        x[p] = {w: 5.0 * sv[w - lag] + noise * rng.normal() * 50 for w in weeks}
    smoke = {p: weeks[:6] for p in s}
    return x, s, [f"P{i}" for i in range(n_prov)], weeks, smoke


def test_q4_1_outcomes():
    gen = np.random.default_rng(0)
    x, s, p, w, sw = _q41(lag=0)
    assert h.q4_1(x, s, p, w, sw, gen, n_boot=300)["status"] == "recorded ISPA rises within a week"
    x, s, p, w, sw = _q41(lag=2)
    out = h.q4_1(x, s, p, w, sw, gen, n_boot=300)
    assert out["status"] == "slower, or no link" and out["best_lag"] == 2
    x, s, p, w, sw = _q41(lag=1, noise=8.0, seed=3)
    out = h.q4_1(x, s, p, w, sw, gen, n_boot=300)
    assert out["status"] in ("not clear", "recorded ISPA rises within a week", "slower, or no link")
    x2 = {pp: {ww: -v for ww, v in xv.items()} for pp, xv in _q41(lag=0)[0].items()}
    x, s, p, w, sw = _q41(lag=0)
    assert h.q4_1(x2, s, p, w, sw, gen, n_boot=100)["status"] == "slower, or no link"      # none positive
    assert h.q4_1(x, s, p, w, {pp: [] for pp in p}, gen, n_boot=100)["status"] == "undecidable"


def test_q4_1_not_clear_when_interval_reaches_zero():
    gen = np.random.default_rng(7)
    for seed in range(40):
        x, s, p, w, sw = _q41(lag=0, noise=30.0, seed=seed, n_prov=2)
        out = h.q4_1(x, s, p, w, sw, gen, n_boot=200)
        if out["status"] == "not clear":
            assert out["ci"][0] <= 0 and out["best_lag"] in (0, 1)
            return
    pytest.skip("no seed gave a weak positive link")


# ── Q4-2 ─────────────────────────────────────────────────────────────────────────────────────────────────────
def _q42_rows(c_urti=0.3, c_dia=0.0, c_cpx=0.0, n_haze=6, seed=0):
    rng = np.random.default_rng(seed)
    rows = []
    for y in range(2014, 2020):
        for w in range(1, 53):
            haze_c = y == 2019 and 30 <= w < 30 + n_haze
            h15 = y == 2015 and 36 <= w < 42
            base = 1.0 + 0.05 * (y - 2014) + 0.2 * math.sin(w / 8)
            rows.append({"year": y, "week": w, "holidays": int(w in (1, 32)), "flu": None,
                         "h2015": int(h15), "c": int(haze_c),
                         "urti": math.exp(4 + base + c_urti * haze_c + 0.2 * h15 + 0.02 * rng.normal()),
                         "diarrhoea": math.exp(3 + base + c_dia * haze_c + 0.02 * rng.normal()),
                         "chickenpox": math.exp(2 + base + c_cpx * haze_c + 0.02 * rng.normal())})
    return rows


def test_q4_2_outcomes():
    gen = np.random.default_rng(0)
    out = h.q4_2(_q42_rows(), gen, n_boot=300)
    assert out["status"] == "haze weeks raised respiratory visits"
    assert out["c"]["urti"] == pytest.approx(0.3, abs=0.03) and not out["flu_entered"]
    assert h.q4_2(_q42_rows(c_urti=0.3, c_dia=0.3), gen, n_boot=300)["status"] == "not shown"
    assert h.q4_2(_q42_rows(c_cpx=0.3), gen, n_boot=300)["status"] == "not shown"
    assert h.q4_2(_q42_rows(c_urti=0.0), gen, n_boot=300)["status"] == "not shown"
    assert h.q4_2(_q42_rows(n_haze=2), gen, n_boot=50)["status"] == "undecidable"


def test_log_attendance_zero_week():
    v = h.log_attendance([0.0, 2.0, 4.0])
    assert v[0] == pytest.approx(math.log(1.0)) and v[2] == pytest.approx(math.log(4.0))


def test_q42_design_week53_joins_52():
    rows = [{"year": 2015, "week": 53, "holidays": 0, "h2015": 0, "c": 0},
            {"year": 2015, "week": 52, "holidays": 0, "h2015": 0, "c": 0},
            {"year": 2015, "week": 1, "holidays": 1, "h2015": 0, "c": 0}]
    X, names = h.q42_design(rows, False, ("h2015", "c"))
    assert (X[0] == X[1]).all() and "week_53" not in names


# ── Question 5 ───────────────────────────────────────────────────────────────────────────────────────────────
def test_q5_1():
    gen = np.random.default_rng(0)
    assert h.q5_1({}, {}, {}, {}, gen)["status"] == "undecidable"
    regs = [f"r{i}" for i in range(30)]
    ch = {r: (300.0, 100.0) for r in regs}                       # children's excess 200 per 1,000 children
    al = {r: (1100.0, 1000.0) for r in regs}                     # everyone's 100 per 10,000 people
    out = h.q5_1(ch, al, {r: 1000.0 for r in regs}, {r: 10000.0 for r in regs}, gen, n_boot=200, available=True)
    assert out["status"] == "children hit harder" and out["ratio"] == pytest.approx(20.0)
    al2 = {r: (3100.0, 1000.0) for r in regs}                    # everyone's 210 per 1,000 > children's 200
    out = h.q5_1(ch, al2, {r: 1000.0 for r in regs}, {r: 10000.0 for r in regs}, gen, n_boot=200, available=True)
    assert out["status"] == "not harder"


def test_q5_2():
    others = [f"o{i}" for i in range(27)]
    seven = SEVEN

    def year(rise_seven, base=100.0):
        d = {p: base * (1 + 0.01 * i) for i, p in enumerate(others)}
        d.update({p: base * rise_seven for p in seven})
        return d

    counts = {2013: year(1.0), 2014: year(1.0), 2015: year(3.0), 2018: year(1.0), 2019: year(3.0), 2022: year(1.0),
              2023: year(1.0)}
    for y in (2014, 2018, 2022):
        counts[y] = {p: 100.0 for p in others + seven}
    quiet = [2014, 2018, 2022]
    ed = set(counts)
    out = h.q5_2(counts, quiet, ed, seven)
    assert out["status"] == "rose more in smoke provinces" and out["years"][2015]["Y_q"] == 2014
    assert out["years"][2023]["status"] == "not clearly"
    out = h.q5_2(counts, [2014], ed, seven)                      # the nearest earlier quiet year with an edition
    assert out["years"][2019]["Y_q"] == 2014
    out = h.q5_2(counts, [2021, 2020], ed | {2020, 2021}, seven)
    assert out["status"] == "undecidable"                        # COVID years never serve
