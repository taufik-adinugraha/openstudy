"""Synthetic tests for the smoke-and-health pipeline. Every number in them is made up; no real input is read.

    cd cases/haze-health/pipeline && python -m pytest -q -p no:cacheprovider tests
"""
import sys
from datetime import date, timedelta
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import hh_common as c  # noqa: E402


@pytest.fixture(autouse=True)
def _no_records(tmp_path, monkeypatch):
    """Records and stop files go to a temporary folder, never to data/checks."""
    monkeypatch.setattr(c, "CHECKS", tmp_path / "checks")
    monkeypatch.setattr(c, "_LOG_FILE", None)


def make_daily(years, units, fn, start_md=(6, 1), end_md=(10, 31)):
    """A Daily over the given years' days from start_md to end_md, values fn(day, unit_index)."""
    from hh_smoke import Daily
    ds = []
    for y in years:
        d = date(y, *start_md)
        while d <= date(y, *end_md):
            ds.append(d)
            d += timedelta(1)
    vals = np.array([[fn(d, i) for i in range(len(units))] for d in ds], dtype=float)
    return Daily(ds, list(units), vals)
