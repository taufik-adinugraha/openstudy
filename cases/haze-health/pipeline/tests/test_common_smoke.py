"""hh_common's calendar, draws and pending points; hh_smoke's quiet years, medians, excess, person-days, floor."""
import math
from datetime import date, timedelta

import numpy as np
import pytest

import hh_common as c
import hh_smoke as sm
from conftest import make_daily


# ── calendar ─────────────────────────────────────────────────────────────────────────────────────────────────
def test_window_and_pull_days():
    assert len(c.window_days(2026)) == 123
    assert c.window(2026) == (date(2026, 7, 1), date(2026, 10, 31))
    assert c.pull_days(2026)[0] == date(2026, 6, 29) and c.pull_days(2026)[-1] == date(2026, 10, 31)


def test_epi_weeks_match_skdr_and_singapore():
    # SKDR: "Data s.d M45 (2 s.d. 8 November 2025)"
    assert c.epi_week_days(2025, 45)[0] == date(2025, 11, 2) and c.epi_week_days(2025, 45)[-1] == date(2025, 11, 8)
    # the epi week ending Saturday 10 October 2026 (Singapore's window end) is week 40
    assert c.epi_week_of(date(2026, 10, 10)) == (2026, 40) and date(2026, 10, 10).weekday() == 5
    # 1 January 2026 is a Thursday: week 1 starts Sunday 4 January
    assert c.epi_week_start(2026, 1) == date(2026, 1, 4)
    assert c.epi_week_of(date(2026, 1, 2)) == (2025, 53)


def test_season_weeks_need_four_window_days():
    w26 = c.season_weeks(2026)
    assert w26[0] == 26 and w26[-1] == 43            # 28 Jun-4 Jul has 4 window days; 25-31 Oct has 7
    w25 = c.season_weeks(2025)
    assert w25[0] == 27 and w25[-1] == 44
    # dates stated by the reports win over the calendar
    custom = {w: c.epi_week_days(2026, w) for w in range(1, 53)}
    custom[26] = [date(2026, 6, 27) + timedelta(i) for i in range(7)]   # only 3 window days
    assert 26 not in c.season_weeks(2026, custom)


def test_local_day_offsets():
    from datetime import datetime
    t = datetime(2026, 7, 1, 16, 30)                   # 16:30 UTC
    assert c.local_day(t, 7) == date(2026, 7, 1) and c.local_day(t, 8) == date(2026, 7, 2)


def test_rng_is_per_check_and_reproducible():
    a1, a2 = c.rng("Q4-1").integers(0, 10**9, 3), c.rng("Q4-1").integers(0, 10**9, 3)
    b = c.rng("Q4-2").integers(0, 10**9, 3)
    assert list(a1) == list(a2) and list(a1) != list(b)
    assert c.CHECK_ORDER.index("G-1") == 0 and c.CHECK_ORDER.index("Q8-1") == 29


def test_pending_points_stop_until_amended(monkeypatch):
    monkeypatch.setitem(c.PENDING["under-18 people"], "value", None)      # as it stood before Amendment 1
    with pytest.raises(c.StopForAmendment):
        c.pending("under-18 people")
    assert c.pending("under-18 people", 0.6) == 0.6
    monkeypatch.undo()
    assert c.pending("under-18 people") == 0.6                            # Amendment 1's value, carried into the code
    assert c.pending("cell day offset") == 8 and c.pending("Q2-1 ties") == "other-then-code"
    assert len(c.pending("Q7-3 area")) == 38 and c.pending("PKY network PM2.5")["scale"] == 0.49
    assert set(c.PENDING) >= {"Q7-3 area", "cell day offset", "under-18 people", "Q2-1 ties", "province population",
                              "PKY network PM2.5", "week-26 days"}


def test_polite_access_refuses_forbidden_hosts():
    for u in ("https://www.antaranews.com/x", "https://kalsel.antaranews.com/y", "https://asmc.asean.org/",
              "https://www.bmkg.go.id/kualitas-udara/pm25"):
        with pytest.raises(PermissionError):
            c.allowed_url(u)
    c.allowed_url("https://api.data.gov.sg/v1/environment/psi")


def test_redact_never_shows_key():
    assert c.redact("https://x/key/SECRET123/", "SECRET123") == "https://x/key/<KEY>/"


# ── quiet years ──────────────────────────────────────────────────────────────────────────────────────────────
def _counts():
    # 2003..2025; comparison years and 2020 large or excluded; a clear low set
    base = {y: 1000 + 10 * (y - 2003) for y in c.FIRE_YEARS}
    base.update({2015: 9000, 2019: 8000, 2023: 7000, 2020: 10, 2004: 50, 2010: 60, 2016: 70, 2017: 80, 2021: 90,
                 2022: 95})
    return base


def test_quiet_years_rule():
    q = sm.quiet_years(_counts(), list(range(2003, 2026)))
    assert q["years"] == [2004, 2010, 2016, 2017, 2021]          # 2020 excluded although it is the lowest
    assert q["has_excess"]
    # a product covering only 2018-2025 gets its own lowest years; 2019, 2020, 2023 never count
    # a product covering only 2018-2025: 2018, 2024 and 2025 are above the 2003-2025 median (1050), so only two
    # years qualify and the product has no smoke excess
    q2 = sm.quiet_years(_counts(), list(range(2018, 2026)))
    assert q2["median_2003_2025"] == 1050 and q2["years"] == [2021, 2022] and not q2["has_excess"]


def test_quiet_years_only_below_median_and_need_three():
    counts = {y: 100 for y in c.FIRE_YEARS}
    counts.update({2016: 10, 2017: 20})
    q = sm.quiet_years(counts, list(range(2015, 2026)))
    assert q["years"] == [2016, 2017] and not q["has_excess"]


def test_covers_window():
    cov = {"GEOS-CF v1": (date(2018, 1, 1), date(2025, 9, 30))}
    assert sm.covers_window("GEOS-CF v1", 2018, cov) and not sm.covers_window("GEOS-CF v1", 2025, cov)


def test_clean_fire_rows():
    rows = [dict(latitude=0, longitude=110, acq_date="2015-08-01", confidence=50),
            dict(latitude=0, longitude=110, acq_date="2015-08-01", confidence=20),          # low confidence
            dict(latitude=0, longitude=150, acq_date="2015-08-01", confidence=80),          # outside the box
            dict(latitude=0, longitude=110, acq_date="2015-11-01", confidence=80),          # outside the window
            dict(latitude=0, longitude=110, acq_date="2015-08-01", confidence=80, type=2),  # type 2 dropped
            dict(latitude=0, longitude=110, acq_date="2015-08-01", confidence=80, type=0)]
    assert len(sm.clean_fire_rows(rows)) == 2
    assert sm.yearly_counts({2015: rows}) == {2015: 2}


# ── medians, excess ──────────────────────────────────────────────────────────────────────────────────────────
def test_median_uses_window_days_within_seven_and_leaves_own_year_out():
    # x = year-specific constant: quiet years 2016 (10), 2017 (20), 2018 (30)
    f = make_daily([2016, 2017, 2018, 2026], ["a"], lambda d, i: {2016: 10, 2017: 20, 2018: 30, 2026: 99}[d.year])
    med, used = sm.quiet_median(f, [2016, 2017, 2018], [date(2026, 8, 15)])
    assert med[0, 0] == 20 and used[0] == 45                     # 15 days x 3 years
    med, used = sm.quiet_median(f, [2016, 2017, 2018], [date(2017, 8, 15)])
    assert med[0, 0] == 20 and used[0] == 30                     # 2017 left out: median of 10s and 30s = 20
    med, used = sm.quiet_median(f, [2016, 2017, 2018], [date(2026, 7, 1)])
    assert used[0] == 24                                         # cut short: 1-8 July only (8 days x 3)
    med, used = sm.quiet_median(f, [2016, 2017, 2018], [date(2026, 6, 29)])
    assert used[0] == 18                                         # 29 June: 1-6 July only
    med, used = sm.quiet_median(f, [2016, 2017, 2018], [date(2026, 6, 1)])
    assert used[0] == 0 and math.isnan(med[0, 0])                # no window day within 7 days


def test_excess_and_correction_scale_together():
    f = make_daily([2016, 2017, 2018, 2026], ["a", "b"], lambda d, i: 10.0 * (i + 1) + (50 if d.year == 2026 else 0))
    ex = sm.excess(f, [2016, 2017, 2018], 2026)
    assert np.allclose(ex["e"][2:], 50.0)                        # window days
    exk = sm.excess(f, [2016, 2017, 2018], 2026, k=2.0)
    assert np.allclose(exk["e"][2:], 100.0) and np.allclose(exk["med"][2:, 0], 20.0)


def test_smoke_driven_needs_quiet_median_at_or_below_threshold():
    x = np.array([[60.0, 60.0, 50.0, np.nan]])
    med = np.array([[40.0, 56.0, 10.0, 10.0]])
    assert sm.smoke_driven(x, med, 55).tolist() == [[True, False, False, False]]
    assert sm.plain_above(x, 55).tolist() == [[True, True, False, False]]


def test_person_days_and_flagged_days_count_window_days_only():
    days = [date(2026, 6, 30), date(2026, 7, 1), date(2026, 7, 2)]
    flags = np.array([[True, True], [True, False], [True, True]])
    assert sm.person_days(flags, np.array([100.0, 10.0]), days, 2026) == 100 + 100 + 10
    assert sm.flagged_days(flags, days, 2026).tolist() == [2, 1]


def test_weighted_series_drops_missing_regency_that_day():
    f = sm.Daily([date(2026, 7, 1), date(2026, 7, 2)], ["r1", "r2"], np.array([[10.0, 30.0], [10.0, np.nan]]))
    p = sm.weighted_series(f, {"P": ["r1", "r2"]}, {"r1": 1.0, "r2": 3.0})
    assert p.values[0, 0] == pytest.approx(25.0) and p.values[1, 0] == pytest.approx(10.0)


def test_floor_is_mean_of_leave_one_out_quiet_years():
    # quiet years at 10, 20, 30: each against the median of the other two (constant) -> excess -10, 0, +10 (or so)
    f = make_daily([2016, 2017, 2018, 2026], ["a"], lambda d, i: {2016: 10, 2017: 20, 2018: 30, 2026: 80}[d.year])
    fl = sm.floor(f, [2016, 2017, 2018], lambda ex, y: float(np.nansum(ex["e"][sm.window_mask(ex["days"], y)])))
    # 2016 vs median(20, 30) = 25 -> -15/day; 2017 vs median(10, 30) = 20 -> 0; 2018 vs median(10, 20) = 15 -> +15
    assert fl["per_year"][2016] == pytest.approx(-15 * 123) and fl["per_year"][2017] == pytest.approx(0)
    assert fl["floor"] == pytest.approx(0.0)
    assert sm.floor(f, [2016, 2017], lambda ex, y: 1.0)["floor"] is None


def test_background_delta_and_lag3():
    f = make_daily([2016, 2017, 2018, 2026], ["a"], lambda d, i: {2016: 10, 2017: 20, 2018: 30}.get(d.year, 20 + (
        30 if d >= date(2026, 7, 2) else 0)))
    assert sm.background(f, [2016, 2017, 2018])[0] == pytest.approx(20.0)
    ex = sm.excess(f, [2016, 2017, 2018], 2026)
    assert sm.season_sum_over_365(ex, 2026)[0] == pytest.approx(30 * 122 / 365)
    xbar, wd = sm.lag3_mean_pos(ex, 2026)
    assert wd[0] == date(2026, 7, 1) and xbar[0, 0] == pytest.approx(0.0)
    assert xbar[1, 0] == pytest.approx(10.0) and xbar[3, 0] == pytest.approx(30.0)   # 2 Jul: (30+0+0)/3


def test_coverage_counts_days_with_any_value():
    f = make_daily([2026], ["a"], lambda d, i: np.nan if d.day == 1 else 1.0)
    assert sm.coverage(f, 2026) == pytest.approx(119 / 123)
