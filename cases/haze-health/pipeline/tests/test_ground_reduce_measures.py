"""Ground parsers, the regency reduction and the measures, on made-up files and arrays."""
import csv
import json
import math
from datetime import date, datetime, timedelta

import numpy as np
import pytest

import hh_common as c
import hh_ground as gr
import hh_measures as ms
import hh_reduce as rd
import hh_smoke as sm


# ── NEA ──────────────────────────────────────────────────────────────────────────────────────────────────────
def test_nea_time_stamps_both_formats():
    assert gr.nea_ts("1/4/2014 1:00") == datetime(2014, 4, 1, 1, 0)
    assert gr.nea_ts("10/10/2014 23:00") == datetime(2014, 10, 10, 23, 0)
    assert gr.nea_ts("2016-04-04 010:00:00") == datetime(2016, 4, 4, 10, 0)
    assert gr.nea_ts("2026-10-01T01:00:00+08:00") == datetime(2026, 10, 1, 1, 0)
    with pytest.raises(ValueError):
        gr.nea_ts("yesterday")


def _nea_csv(tmp_path, rows):
    p = tmp_path / "pm.csv"
    with open(p, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["1hr_pm25", "north", "south", "east", "west", "central"])
        w.writerows(rows)
    return p


def test_nea_hours_and_days(tmp_path):
    rows = []
    for h in range(24):                                          # 1 July: every hour 5 regions = 10
        rows.append([f"1/7/2026 {h}:00", 10, 10, 10, 10, 10])
    for h in range(18):                                          # 2 July: 18 hours with 3 regions, 6 with 2
        rows.append([f"2/7/2026 {h}:00", 20, 20, 20, "-", ""])
    for h in range(18, 24):
        rows.append([f"2/7/2026 {h}:00", 90, 90, "-", "-", "-"])
    for h in range(17):                                          # 3 July: 17 valid hours only
        rows.append([f"3/7/2026 {h}:00", 30, 30, 30, 30, 30])
    rows.append(["1/7/2026 0:00", 20, 20, 20, 20, 20])           # a repeated stamp is averaged
    hourly = gr.hourly_from_csv(_nea_csv(tmp_path, rows), "1hr_pm25")
    assert hourly[datetime(2026, 7, 1, 0, 0)]["north"] == pytest.approx(15.0)
    daily = gr.nea_daily(hourly)
    assert daily[date(2026, 7, 1)]["valid"] and daily[date(2026, 7, 2)]["pm25"] == pytest.approx(20.0)
    assert daily[date(2026, 7, 2)]["valid_hours"] == 18
    assert not daily[date(2026, 7, 3)]["valid"] and math.isnan(daily[date(2026, 7, 3)]["pm25"])


def test_v1_api_files_and_merge(tmp_path):
    folder = tmp_path / "v1"
    folder.mkdir()
    item = {"timestamp": "2026-10-01T01:00:00+08:00",
            "readings": {"psi_twenty_four_hourly": {"west": 120, "east": 80, "central": 90, "south": 70,
                                                    "north": 60, "national": 120}}}
    (folder / "2026-10-01.json").write_text(json.dumps({"items": [item]}))
    (folder / "manifest.json").write_text("{}")
    psi = gr.hourly_from_v1(folder, "psi_twenty_four_hourly")
    assert psi[datetime(2026, 10, 1, 1)]["west"] == 120 and "national" not in psi[datetime(2026, 10, 1, 1)]
    assert gr.psi_haze_days(psi) == {date(2026, 10, 1)}
    merged = gr.merge_hourly({datetime(2026, 10, 1, 1): {"west": 1.0}}, psi)
    assert merged[datetime(2026, 10, 1, 1)] == {"west": 1.0}
    assert gr.psi_max_by_day(psi)[date(2026, 10, 1)] == 120


def test_psi_haze_day_needs_above_100():
    h = {datetime(2019, 9, 10, 5): {"west": 100.0}, datetime(2019, 9, 11, 5): {"north": 101.0}}
    assert gr.psi_haze_days(h) == {date(2019, 9, 11)}


# ── AERONET, network, polyclinics ────────────────────────────────────────────────────────────────────────────
def test_aeronet_parser(tmp_path):
    p = tmp_path / "a.txt"
    p.write_text("AERONET Version 3;\nheader line\nAERONET_Site,Date(dd:mm:yyyy),Time(hh:mm:ss),AOD_500nm,AOD_440nm\n"
                 "Jambi,01:08:2019,00:00:00,2.5,2.9\nJambi,02:08:2019,00:00:00,-999.,1.0\n")
    d = gr.aeronet_daily(p)
    assert d[date(2019, 8, 1)] == 2.5 and math.isnan(d[date(2019, 8, 2)])
    assert gr.aeronet_days_with_value(d, 2019) == 1


def test_pky_network_rule(tmp_path):
    p = tmp_path / "pa.csv"
    with open(p, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["date", "sensorid", "pm25a", "pm25b"])
        t0 = datetime(2019, 9, 1, 17, 0)                          # 00:00 WIB on 2 September
        for h in range(20):
            for m in range(0, 60, 2):
                if h == 19 and m >= 40:                           # last hour: 20 of 30 readings (invalid)
                    continue
                w.writerow([(t0 + timedelta(hours=h, minutes=m)).strftime("%Y-%m-%dT%H:%M:%SZ"), "S1", 200, 220])
                w.writerow([(t0 + timedelta(hours=h, minutes=m)).strftime("%Y-%m-%dT%H:%M:%SZ"), "S2",
                            1100 if h == 3 else 100, 100])
    rule = {"scale": 0.49, "channels": ("pm25a", "pm25b"), "min_per_hour": 23}
    out = gr.pky_network(p, rule)
    d = out[date(2019, 9, 2)]
    s1 = 0.49 * 210
    s2 = (0.49 * 100 * 18 + 0.49 * 600) / 19
    assert d["sensor_days"] == 2 and d["pm25"] == pytest.approx((s1 + s2) / 2)
    assert d["max_sensor_hour"] == pytest.approx(0.49 * 600)


def test_polyclinic_and_holidays(tmp_path):
    p = tmp_path / "poly.csv"
    p.write_text("epi_week,disease,no._of_cases\n2019-W30,Acute Upper Respiratory Tract infections,2500\n"
                 "2019-W30,Acute Diarrhoea,500\n2019-W30,HFMD,3\n")
    t = gr.polyclinic(p)
    assert t[(2019, 30)] == {"urti": 2500.0, "diarrhoea": 500.0, "hfmd": 3.0}
    wk = c.epi_week_days(2019, 32)
    hol = {wk[0], wk[1], wk[6]}                                   # Sunday, Monday, Saturday
    assert gr.holidays_mon_sat(hol, 2019, 32) == 2


# ── reduction ────────────────────────────────────────────────────────────────────────────────────────────────
def test_local_daily_means_by_offset():
    t = [datetime(2026, 7, 1, h, 30) for h in range(24)] + [datetime(2026, 7, 2, h, 30) for h in range(24)]
    f = np.arange(48, dtype=float)[:, None]
    d7, v7 = rd.local_daily_means(t, f, 7)
    assert d7[0] == date(2026, 7, 1) and v7[0, 0] == pytest.approx(np.mean(range(17)))       # 00:30-16:30 UTC
    assert v7[1, 0] == pytest.approx(np.mean(range(17, 41)))
    d9, _ = rd.local_daily_means(t, f, 9)
    assert rd.steps_per_day(t, 9)[date(2026, 7, 1)] == 15


def test_nearest_index_both_orders():
    asc = np.array([0.0, 0.5, 1.0])
    assert rd.nearest_index(asc, np.array([0.2, 0.3, 0.9])).tolist() == [0, 1, 2]
    desc = asc[::-1]
    assert rd.nearest_index(desc, np.array([0.2, 0.3, 0.9])).tolist() == [2, 1, 0]


def test_cell_weights_and_reduction():
    lat_c, lon_c = np.array([0.0, 1.0]), np.array([100.0, 101.0])
    pix_lat = np.array([0.1, 0.2, 0.9, 1.1])
    pix_lon = np.array([100.1, 100.2, 100.9, 101.2])
    pop = np.array([10.0, 10.0, 30.0, 0.0])
    regi = np.array([0, 0, 0, 1])
    w = rd.cell_weights(pix_lat, pix_lon, pop, regi, lat_c, lon_c, 2)
    assert rd.regency_people(w).tolist() == [50.0, 0.0]            # regency 1 has no people: left out later
    daily = np.array([[10.0, 0.0, 0.0, 99.0], [10.0, 0.0, 0.0, np.nan]])
    # flat cells (lat-major): (0,0)=0, (0,1)=1, (1,0)=2, (1,1)=3; pixels: (0,0) x2 20 people, (1,1) 30 people
    x = rd.reduce_cells(daily, w)
    assert x[0, 0] == pytest.approx((20 * 10 + 30 * 99) / 50) and x[1, 0] == pytest.approx(10.0)
    assert math.isnan(x[0, 1])
    grid = rd.cell_weights_grid(np.array([0.1, 0.9]), np.array([100.1, 100.9]), np.array([[1.0, 2.0], [3.0, 4.0]]),
                                np.array([[0, 0], [1, -1]]), lat_c, lon_c, 2)
    assert rd.regency_people(grid).tolist() == [3.0, 3.0]


def test_overlap_weights_and_point_series():
    pytest.importorskip("shapely")
    from shapely.geometry import box
    lat_c, lon_c = np.array([1.0, 1.5]), np.array([103.5, 104.0])
    poly = box(103.5, 1.0, 104.0, 1.5)                             # a quarter of each cell (0.5 deg cells)
    w = rd.overlap_weights(lat_c, lon_c, poly)
    assert set(w) == {0, 1, 2, 3} and all(v == pytest.approx(0.0625) for v in w.values())
    s = rd.weighted_point_series(np.array([[10.0, 20.0, 30.0, np.nan]]), w)
    assert s[0] == pytest.approx(20.0)


def test_regency_sums():
    v = np.array([[1.0, 2.0], [np.nan, 4.0]])
    r = np.array([[0, 1], [0, -1]])
    assert rd.regency_sums(v, r, 2).tolist() == [1.0, 2.0]


# ── measures ─────────────────────────────────────────────────────────────────────────────────────────────────
def _ex(values, days, med=10.0):
    x = np.array(values, float)
    m = np.full_like(x, med)
    return {"days": days, "units": [f"r{i}" for i in range(x.shape[1])], "x": x, "med": m, "e": x - m}


def test_m1_m2_m3():
    days = [date(2026, 6, 30), date(2026, 7, 1), date(2026, 7, 2)]
    ex = _ex([[100, 20], [100, 20], [12, 60]], days)
    out = ms.m1(ex, np.array([10.0, 1.0]), 2026, {"P": [0, 1]})
    assert out["total"]["plain_55"] == 10 + 1 and out["total"]["smoke_driven_15"] == 10 + 1 + 1
    assert out["by_group"]["P"]["smoke_driven_55"] == 11
    exhigh = _ex([[100, 100]] * 3, days, med=60.0)
    assert ms.m1(exhigh, np.array([1.0, 1.0]), 2026)["total"]["smoke_driven_55"] == 0      # median above 55
    m2 = ms.m2(ex, np.array([2.0, 0.0]), np.array([0.0, 3.0]), 2026)
    assert m2["under5_55"] == 2 and m2["over65_55"] == 3 and m2["over65_15"] == 6
    m3 = ms.m3(ex, 2026)
    assert m3["signed"].tolist() == [92.0, 60.0] and m3["positive"].tolist() == [92.0, 60.0]


def test_fire_clusters_and_m4():
    rows = [{"_date": date(2026, 9, 1), "_lat": -2.1, "_lon": 113.1} for _ in range(10)] + \
           [{"_date": date(2026, 9, 1), "_lat": 0.1, "_lon": 101.1} for _ in range(9)]
    cl = ms.fire_clusters(rows)
    assert len(cl[date(2026, 9, 1)]) == 1
    days = c.window_days(2026)
    x = np.full((len(days), 2), 10.0)
    i = days.index(date(2026, 9, 1))
    x[i:i + 5, 0] = 100.0
    ex = {"days": days, "units": ["6271", "1471"], "x": x, "med": np.full_like(x, 10.0), "e": x - 10}
    out = ms.m4(ex, 2026, ["62", "14"], [(-2.2, 113.9), (0.5, 101.4)], cl)
    assert out["regencies"] == ["6271"] and out["provinces"] == ["62"]
    assert out["farthest_km"] == pytest.approx(float(ms.haversine_km(-2.2, 113.9, -2.125, 113.125)), rel=1e-6)
    assert ms.m4(ex, 2026, ["62", "14"], [(-2.2, 113.9), (0.5, 101.4)], None)["farthest_km"] is None


def test_m5_m6_m7_m8():
    nea = {date(2019, 9, 1): {"pm25": 60.0, "valid": True}, date(2019, 9, 2): {"pm25": 40.0, "valid": True},
           date(2019, 9, 3): {"pm25": 90.0, "valid": False}}
    m5 = ms.m5_singapore(nea, [2019])[2019]
    assert m5 == {"above_55": 1, "above_37.5": 2, "above_15": 2, "valid_days": 2}
    days = {d: (d.day % 2 == 0) for d in c.window_days(2019)}
    assert 0.4 < ms.m6({"Jambi": days}, 2019)["Jambi"] < 0.6
    assert ms.m7_people_1997(np.array([100.0]), np.array([150.0]))[0] == pytest.approx(120.0)
    rec = {date(2015, 9, 1): {"vis_m_1300": 1500, "rain": False}, date(2015, 9, 2): {"vis_m_1300": 1500, "rain": True},
           date(2015, 9, 3): {"vis_m_1300": 3000, "rain": False}}
    assert ms.m8(rec, [2015])[2015] == {"days": 1, "days_observed": 3}


def test_pt2_pt3_pt4_pt5_pt8():
    x = {date(2026, 9, d): v for d, v in zip(range(1, 11), [100, 200, 210, 220, 100, 100, 160, 170, 50, 50])}
    out = ms.pt2(x, [(date(2026, 9, 5), date(2026, 9, 12))])
    assert out["to_first_order_days"] == 3 and out["last_day_to_end_days"] == 4      # pairs 2-3..7-8; last day 8
    assert ms.pt2(x, [])["to_first_order_days"] is None
    days = [date(2026, 9, 2), date(2026, 9, 3)]
    pt3 = ms.pt3({"r": x}, {"r": {date(2026, 9, 2)}}, {"r": 1000.0}, days)
    assert pt3 == {"with_order": 1000.0, "without_order": 1000.0}
    assert ms.pt4({date(2026, 10, 5): 310.0, date(2026, 10, 6): 200.0})["reached_300"]
    assert not ms.pt4({date(2026, 10, 5): 299.0})["reached_300"]
    p5 = ms.pt5([60.0, 100.0, 40.0], {"closed house": 0.87, "HEPA": 0.19})
    assert p5 == {"outdoors": 2, "closed house": 1, "HEPA": 0}
    wd = {30: c.epi_week_days(2026, 30), 32: c.epi_week_days(2026, 32)}
    assert ms.pt8_onsets({"62": [32, 30], "14": []}, wd) == {"62": wd[30][0]}
