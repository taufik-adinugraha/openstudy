"""Amendment 4 (26 December 2026): TROPOMI's 2018 days are the mean of their v02.04 orbits alone; a day without one has
no value; every other year keeps the pull's daily means; and a 2018 month without its orbit records stops the scoring."""
import json
from datetime import date

import pytest

import hh_common as c
import hh_score_questions as sq

NAME = "S5P_RPRO_L2__CO_____2018{d}T060000_2018{d}T074000_0{o}_{v}_20220906T062047_PRODUCT_carbonmonoxide.tif"


def orb(d, o, v, x):
    return [NAME.format(d=d, o=o, v=v), x]


@pytest.fixture
def folder(tmp_path, monkeypatch):
    monkeypatch.setattr(c, "DERIVED", tmp_path)
    f = tmp_path / "TROPOMI"
    f.mkdir()
    put = lambda name, x: (f / name).write_text(json.dumps(x))                                          # noqa: E731
    put("orbits_2018-08.json", {
        "2018-08-01": {"Singapore": [orb("0801", 4000, "01_010202", 0.050), orb("0801", 4000, "03_020400", 0.030)],
                       "Palangkaraya": [orb("0801", 4000, "03_020400", 0.020), orb("0801", 4001, "03_020400", 0.040)]},
        "2018-08-02": {"Singapore": [orb("0802", 4015, "01_010301", 0.060)], "Palangkaraya": []}})
    put("sites_2018-08.json", {"Singapore": {"2018-08-01": 0.040, "2018-08-02": 0.060},
                               "Palangkaraya": {"2018-08-01": 0.030}})
    put("sites_2022-08.json", {"Singapore": {"2022-08-01": 0.033}, "Palangkaraya": {}})
    return f


def test_2018_keeps_v0204_orbits_only(folder):
    sites, did = sq.tropomi_sites()
    assert sites["Singapore"] == {date(2018, 8, 1): 0.030, date(2022, 8, 1): 0.033}      # not 0.040; 2 August is gone
    assert sites["Palangkaraya"] == {date(2018, 8, 1): pytest.approx(0.030)}
    assert did == {"2018": {"processor": "020400", "days_kept": {"Singapore": 1, "Palangkaraya": 1},
                            "days_lost": {"Singapore": 1, "Palangkaraya": 0}}}


def test_a_2018_month_without_orbit_records_stops(folder):
    (folder / "orbits_2018-08.json").unlink()
    with pytest.raises(RuntimeError, match="Amendment 4"):
        sq.tropomi_sites()
