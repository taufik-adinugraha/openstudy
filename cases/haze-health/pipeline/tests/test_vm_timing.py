"""The December VM run's readers and its size estimate, on made-up grids (no network, no real file)."""
from datetime import date, datetime, timedelta

import numpy as np
import pytest

import hh_common as c
import hh_vm as vm
import hh_vm_sources as src

AREA = dict(lat0=0.0, lat1=1.0, lon0=100.0, lon1=101.0)          # with the 1-degree margin: lat -1..2, lon 99..102


def _store(labels_h, blocks):
    """A replay-like dataset: time labels (hours after an origin) that may repeat, values per position."""
    import xarray as xr
    t0 = np.datetime64("2024-06-01T00:30")
    lat, lon = np.arange(-1.0, 2.01, 1.0), np.arange(99.0, 102.01, 1.0)
    vals = np.stack([np.full((1, len(lat), len(lon)), v, float) for v in blocks])
    return xr.Dataset({"pm": (("time", "lev", "lat", "lon"), vals, {"units": "ug m-3"})},
                      coords={"time": t0 + np.array(labels_h) * np.timedelta64(1, "h"), "lev": [72.0],
                              "lat": lat, "lon": lon})


def test_geoscf_slice_reads_repeated_hours_once():
    # hours 0-3, then a second copy of hours 2-3 (empty for hour 2), then hours 4-5; position is not time
    ds = _store([0, 1, 2, 3, 2, 3, 4, 5], [10, 11, np.nan, 13, 12, 13, 14, 1e15])
    t, f, lat, lon, prov = src.geoscf_slice(ds, "pm", datetime(2024, 6, 1), datetime(2024, 6, 1, 6), AREA)
    assert [x.hour for x in t] == [0, 1, 2, 3, 4, 5] and all(x.minute == 30 for x in t)
    assert f.shape == (6, 4, 4) and list(lat) == [-1, 0, 1, 2] and list(lon) == [99, 100, 101, 102]
    np.testing.assert_array_equal(f[:5, 0, 0], [10, 11, 12, 13, 14])
    assert np.isnan(f[5]).all()                                    # the missing value 1e15
    assert prov["hours"] == 6 and prov["positions_read"] == 8 and prov["units"] == "ug m-3"


def test_geoscf_slice_window_and_disagreeing_copies():
    ds = _store([0, 1, 2, 3, 2, 3, 4, 5], [10, 11, 12, 13, 12, 13, 14, 15])
    t, f, *_ = src.geoscf_slice(ds, "pm", datetime(2024, 6, 1, 2), datetime(2024, 6, 1, 4), AREA)
    assert [x.hour for x in t] == [2, 3] and f[:, 1, 1].tolist() == [12, 13]
    bad = _store([0, 1, 2, 3, 2, 3], [10, 11, 12, 13, 12, 99])
    with pytest.raises(c.StopForAmendment):
        src.geoscf_slice(bad, "pm", datetime(2024, 6, 1), datetime(2024, 6, 1, 6), AREA)


def test_toms_cells_from_the_hdf_grid_order():
    lats = np.arange(89.5, -90, -1.0, dtype=np.float32)            # the file's order: from 89.5 N southward
    lons = np.arange(-179.375, 180, 1.25, dtype=np.float32)
    grid = np.zeros((180, 288), np.float32) + np.float32(3.1)      # float32 3.1 is 3.0999999...
    grid[lats == -11.5, :] = 2.0
    grid[np.ix_(lats == 7.5, lons == np.float32(95.625))] = 999.0
    cells = src.toms_cells(grid, lats, lons, 999.0)
    assert cells.shape == (20, 37)                                 # -11.5..7.5 N, 95.625..140.625 E
    assert (cells[0] == 2.0).all() and cells[1, 0] == 3.1          # rows from south to north, one decimal
    assert np.isnan(cells[-1, 0]) and np.isfinite(cells[-1, 1])
    with pytest.raises(ValueError):
        src.toms_cells(grid[:, :10], lats, lons, 999.0)


def _timing():
    """A timing record with every product timed: 1 MB and 1 s per unit, ADS requests 60 s."""
    ll = {"lat": [0.0, 0.5], "lon": [100.0, 100.5, 101.0]}
    p = {"MERRA-2": {"bytes_month": 30e6, "seconds": 30.0, **ll},
         "CAMS-F": {"bytes_month": 30e6, "seconds": 60.0, **ll}, "CAMS-R": {"bytes_month": 30e6, "seconds": 60.0, **ll},
         "GEOS-CF v1": {"slice_rx_bytes": 1e6, "slice_seconds": 1.0, "last_time_with_values": "2026-01-02T11:30:00",
                        **ll},
         "GEOS-CF v2": {"slice_rx_bytes": 1e6, "slice_seconds": 1.0, **ll},
         "TROPOMI": {"sample_days": 3, "sample_rx_bytes": 3e6, "sample_seconds": 3.0},
         "VIIRS-DB": {"day_bytes": 1e6, "granules_downloaded": 2, "seconds": 1.0},
         "OMI": {"bytes": 1e6, "seconds": 1.0}, "TOMS": {"bytes": 1e6, "seconds": 1.0}}
    t = {"products": {k: {**v, "ok": True} for k, v in p.items()}, "merra2_last_day": "2026-11-01"}
    t["coverage"] = vm.coverage_table(t)
    return t


def test_size_estimate_counts_the_pull_plan():
    t = _timing()
    e = vm.size_estimate(t)
    toms, viirs, omi = e["products"]["TOMS"], e["products"]["VIIRS-DB"], e["products"]["OMI"]
    assert toms["years"] == [1997] and toms["days"] == len(vm.needed_days("TOMS", 1997)) == 125
    assert toms["GB"] == round(125 * 1e6 / 1e9, 2) and toms["hours"] == round(125 / 3600, 2)
    season_days = sum(len(vm.needed_days("OMI", y)) for y in c.SEASONS)
    assert viirs["units"] == season_days and viirs["GB"] == round(season_days * 1e6 / 1e9, 2)   # a day, all receptors
    assert omi["units"] == season_days and omi["GB_per_month"] == 0.03
    tro = e["products"]["TROPOMI"]
    assert tro["unit"] == "day" and tro["units"] == tro["days"] and tro["hours"] == round(tro["days"] / 3600, 2)
    m = e["products"]["MERRA-2"]
    assert 1997 in m["years"] and m["quiet_years_counted"] == 5 and len(m["years"]) == 11
    span = sum((vm.utc_span(ds)[1].date() - vm.utc_span(ds)[0].date()).days + 1
               for y in m["years"] for ds in vm.months_of(vm.needed_days("MERRA-2", y)).values())
    assert m["units"] == span and m["GB"] == round(span * 1e6 / 1e9, 2)
    f = e["products"]["CAMS-F"]
    assert f["ads_requests"] == sum(len(vm.months_of(vm.needed_days("CAMS-F", y))) for y in f["years"])
    assert f["hours"] == round(f["ads_requests"] * 60 / 3600, 2)
    r = e["products"]["CAMS-R"]
    assert r["ads_requests"] == len(r["years"]) and r["units"] == r["days"] + r["ads_requests"]
    v1, v2 = e["products"]["GEOS-CF v1"], e["products"]["GEOS-CF v2"]
    assert 2026 in v1["years"] and not vm.pull_days_of("GEOS-CF v1", 2026, t)   # v1 ends on 2 January 2026
    assert v1["days"] == sum(len(vm.pull_days_of("GEOS-CF v1", y, t)) for y in v1["years"])
    assert v1["units"] == sum(len(vm.months_of(vm.pull_days_of("GEOS-CF v1", y, t))) for y in v1["years"])
    assert v2["years"] == [2025, 2026] and vm.pull_days_of("GEOS-CF v2", 2025, t)[0] == date(2025, 8, 4)
    assert v1["kept_GB"] == round(v1["days"] * 3 * 6 * 4 / 1e9, 2)
    assert e["total"]["missing"] == [] and e["total"]["bytes_not_measured"] == []
    assert e["total"]["GB"] == round(sum(v["GB"] for v in e["products"].values()), 1)


def test_size_estimate_names_what_it_lacks():
    t = _timing()
    t["products"]["TOMS"] = {"ok": False, "error": "TypeError"}
    t["products"]["TROPOMI"]["sample_rx_bytes"] = None
    e = vm.size_estimate(t)
    assert e["total"]["missing"] == ["TOMS"] and e["total"]["bytes_not_measured"] == ["TROPOMI"]
    assert e["products"]["TROPOMI"]["hours"] > 0 and e["products"]["TROPOMI"]["GB"] is None
    assert t["coverage"]["MERRA-2"] == ("1980-01-01", "2026-11-01")


def test_rx_bytes_is_a_count_or_none():
    rx = vm.rx_bytes()
    assert rx is None or (isinstance(rx, int) and rx >= 0)
    assert vm.rx_since(None) is None
