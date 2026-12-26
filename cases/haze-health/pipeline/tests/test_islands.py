"""Amendment 6's two-island step and the opening picture's coding, on made-up numbers. Nothing real is read."""
import json
from datetime import date

import numpy as np
import pytest

import hh_common as c
import hh_hero as hero
import hh_islands as isl
import hh_smoke as sm
from conftest import make_daily


def test_the_area_is_the_fifteen_provinces_of_amendment_6():
    names = {r["bps_prov_code"]: r["province"] for r in c.provinces()}
    assert len(isl.AREA) == 15 and set(isl.AREA) <= set(names)
    assert isl.AREA == ("11", "12", "13", "14", "15", "16", "17", "18", "19", "21", "61", "62", "63", "64", "65")
    assert "95" not in isl.AREA                      # South Papua, a fire province, is outside it, as the amendment says
    got = isl.mask(["1101", "3171", "2171", "6571", "9501"], isl.AREA)
    assert got.tolist() == [True, False, True, True, False]


def test_every_province_is_in_exactly_one_island_group():
    flat = [p for ps in isl.GROUPS.values() for p in ps]
    assert len(flat) == len(set(flat)) == len(c.provinces())


def test_a_quiet_year_is_judged_without_itself():
    # quiet years 2016, 2017, 2021 at 10, 20 and 90: with itself in, 2021's median is 20; without, 15. 60 on one day
    f = make_daily([2016, 2017, 2021, 2026], ["1101"],
                   lambda d, i: {2016: 10, 2017: 20, 2021: 90, 2026: 60}[d.year])
    sd, ds = isl.flags(f, [2016, 2017, 2021], 2026, 55)
    assert sd[sm.window_mask(ds, 2026)].all()
    lo = sm.excess(f, [2016, 2017, 2021], 2021, leave_out=2021)
    assert np.nanmax(lo["med"]) == pytest.approx(15)
    sd21, ds21 = isl.flags(f, [2016, 2017, 2021], 2021, 55)
    assert sd21[sm.window_mask(ds21, 2021)].all()


def test_the_pictures_coding_round_trips():
    v = np.array([0.0, 1.0, 15.0, 55.0, 150.0, 900.0, np.nan, -30.0])
    back = hero.decode(hero.encode(v))
    assert back[-1] == 0 and back[-2] == 0
    assert np.allclose(back[1:6], v[1:6], rtol=0.17)
    assert hero.encode(np.array([5000.0])) == 255


def test_the_islands_file_never_overwrites_a_recorded_check():
    assert isl.OUT.name == "two-islands.json" and "two-islands" not in c.CHECK_ORDER
