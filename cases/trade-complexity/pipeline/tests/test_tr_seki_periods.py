"""Synthetic tests of TR-7a's SEKI reader (spec Amendment 7): each quarter's year and quarter follow the table's own
order of quarter columns, every quarter label checked against it.

    cd cases/trade-complexity/pipeline && python -m pytest -q -p no:cacheprovider tests/test_tr_seki_periods.py

No real data is read: every number here is made up.
"""
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import tr_check_payoff as P  # noqa: E402


def rows(labels):
    return [{"year": str(y), "quarter": str(q), "paid_musd": str(10.0 + i), "provisional_marks": ""}
            for i, (y, q) in enumerate(labels)]


def test_periods_follow_the_tables_order_when_year_labels_drift():
    labels = [(2019, 3), (2019, 4), (2020, 1), (2020, 2), (2020, 3), (2020, 4), (2020, 1), (2020, 2)]
    y, info = P.seki_quarters(rows(labels))
    assert sorted(y) == [(2019, 3), (2019, 4), (2020, 1), (2020, 2), (2020, 3), (2020, 4), (2021, 1), (2021, 2)]
    assert y[(2021, 2)] == 17.0 and y[(2019, 3)] == 10.0
    assert info == {"rows": 8, "first": "2019Q3", "last": "2021Q2", "year_labels_not_matching_the_order": 2}


def test_the_label_reading_kept_one_row_per_label():
    labels = [(2020, 1), (2020, 2), (2020, 3), (2020, 4), (2020, 1), (2020, 2), (2020, 3), (2021, 4)]
    by_label = {(y, q): i for i, (y, q) in enumerate(labels)}          # the old reader: the last row of each label
    by_order, _ = P.seki_quarters(rows(labels))
    assert len(by_label) == 5 and len(by_order) == 8
    assert sorted(by_order)[-1] == (2021, 4)


def test_a_quarter_label_out_of_order_stops_the_reader():
    with pytest.raises(ValueError):
        P.seki_quarters(rows([(2020, 1), (2020, 3)]))
    with pytest.raises(ValueError):
        P.seki_quarters(rows([(2020, 4), (2020, 4)]))
