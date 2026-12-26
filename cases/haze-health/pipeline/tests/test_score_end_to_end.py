"""The order of scoring end to end (hh_score steps 1-6) on a made-up dataset shaped like the VM's output.

Smoke is put into Kemenkes's seven provinces in weeks 30-35 of 2026, 2015 and 2019 (less in 2023); the seven get
extra ISPA in those weeks of 2026; the products follow Singapore's made-up NEA record. Every gate, check and measure
must write its record; a few outcomes are fixed by construction and asserted. Nothing real is read.
"""
import csv
import gzip
import json
import math
from datetime import date, datetime, timedelta

import numpy as np
import pytest

import hh_common as c

SEVEN = ["14", "15", "16", "61", "62", "63", "64"]
QUIET = [2016, 2017, 2018]
QUIET_GCF = [2018, 2021, 2022]
YEARS = [2015, 2016, 2017, 2018, 2019, 2021, 2022, 2023, 2025, 2026]
BANDS = ["t_00", "t_01"] + [f"t_{a:02d}" for a in range(5, 95, 5)]
MISSING_2026 = ()                       # every report present here; test_missing_reports sets the real gaps


def provinces():
    return [r["bps_prov_code"] for r in c.provinces()]


def regencies():
    out = []
    for p in provinces():
        out.append(p + "01")
        if p == "62":
            out.append("6271")
    return out


def smoke_on(prov, d):
    """ug/m3 added by smoke on day d in province prov."""
    y = d.year
    w = c.epi_week_of(d)[1] if c.epi_week_of(d)[0] == y else 0
    strength = {2026: 100.0, 2015: 90.0, 2019: 80.0, 2023: 40.0}.get(y, 0.0)
    if prov in SEVEN and 30 <= w <= 35:
        return strength
    return 0.0


def base_value(code, d, seed):
    return 20.0 + 3.0 * math.sin(d.toordinal() / 5.0 + seed) + (int(code[:2]) % 5)


def days_of(year, product):
    ds = c.pull_days(year)
    if year in (2025, 2026) and product != "CAMS-R":
        ds = c.days(c.epi_week_start(year, 17), date(year, 10, 31))
    return ds


def sg_value(d, scale=1.0):
    y = d.year
    w = c.epi_week_of(d)[1]
    smoky = {2026: 60.0, 2015: 70.0, 2019: 50.0, 2023: 45.0}.get(y, 0.0) if 30 <= w <= 35 else 0.0
    return scale * (18.0 + 4.0 * math.sin(d.toordinal() / 3.0) + smoky)


@pytest.fixture
def world(tmp_path, monkeypatch):
    import hh_score as S
    data = tmp_path / "data"
    for name, sub in (("DATA", ""), ("RAW", "raw"), ("DERIVED", "derived"), ("UNREAD", "unread"),
                      ("CHECKS", "checks"), ("INPUTS", "inputs"), ("REGISTER", "register"),
                      ("RELEASES", "releases")):
        monkeypatch.setattr(c, name, data / sub if sub else data)
    monkeypatch.setattr(S, "DER", data / "derived")
    monkeypatch.setattr(S, "HEALTH_INPUTS", data / "derived" / "health_inputs.json")
    monkeypatch.setattr(S, "STATE", data / "derived" / "scoring_state.json")
    pend = {"Q7-3 area": SEVEN + ["12", "13", "18", "31", "32", "33", "35", "36"], "cell day offset": 8,
            "under-18 people": 0.6, "Q2-1 ties": "other-then-code",
            "PKY network PM2.5": {"scale": 0.49, "channels": ("pm25a", "pm25b"), "min_per_hour": 5},
            "week-26 days": True, "province population": "var 2790 province rows, 2026"}
    for kk, v in pend.items():
        monkeypatch.setitem(c.PENDING[kk], "value", v)
    der, raw = data / "derived", data / "raw"
    regs = regencies()

    # ── products: regency tables, Singapore, cells ──────────────────────────────────────────────────────────
    def write_product(folder, years, scale=1.0, seed=0.0, shift=0.0):
        f = der / folder
        f.mkdir(parents=True, exist_ok=True)
        for y in years:
            ds = days_of(y, folder)
            if folder == "GEOS-CF_v2":
                ds = [d for d in ds if d >= c.GEOSCF_V2_FROM]
            if not ds:
                continue
            vals = np.array([[scale * (base_value(r, d, seed) + smoke_on(r[:2], d)) + shift for r in regs]
                             for d in ds], dtype="float32")
            np.savez_compressed(f / f"regency_{y}.npz", days=np.array([d.isoformat() for d in ds]),
                                codes=np.array(regs), values=vals)
            (f / f"singapore_{y}.json").write_text(json.dumps({d.isoformat(): sg_value(d, scale) for d in ds}))
            lat, lon = np.array([-1.0, 0.0, 1.0]), np.array([110.0, 111.0, 112.0])
            cv = np.array([[[scale * (25 + smoke_on("62" if (i + j) % 2 else "11", d)) for j in range(3)]
                            for i in range(3)] for d in ds], dtype="float32")
            np.savez_compressed(f / f"cells_off8_{y}.npz", days=np.array([d.isoformat() for d in ds]), lat=lat,
                                lon=lon, values=cv, steps=np.full(len(ds), 24))

    write_product("MERRA-2", [2015, 2016, 2017, 2018, 2019, 2023, 2025, 2026], 1.0, 0.0)
    write_product("CAMS-F", [2015, 2016, 2017, 2018, 2019, 2023, 2025, 2026], 0.8, 0.5)
    write_product("CAMS-R", [2015, 2016, 2017, 2018, 2019, 2023], 1.2, 0.3)
    write_product("GEOS-CF_v1", [2018, 2019, 2021, 2022, 2023, 2025, 2026], 0.9, 1.0)
    write_product("GEOS-CF_v2", [2025, 2026], 0.93, 1.0)
    c.CHECKS.mkdir(parents=True, exist_ok=True)
    qy = {p: {"years": QUIET, "has_excess": True} for p in ("MERRA-2", "CAMS-F", "CAMS-R")}
    qy.update({p: {"years": QUIET_GCF, "has_excess": True} for p in ("GEOS-CF v1", "GEOS-CF v2", "TROPOMI")})
    (c.CHECKS / "quiet-years.json").write_text(json.dumps({"products": qy, "counts": {}}))

    # ── WorldPop ────────────────────────────────────────────────────────────────────────────────────────────
    wp = der / "worldpop"
    wp.mkdir(parents=True)
    for y in (2015, 2019, 2023, 2026):
        np.savez_compressed(wp / f"regency_bands_{y}.npz", codes=np.array(regs),
                            **{b: np.full(len(regs), 1000.0 + 50 * i) for i, b in enumerate(BANDS)})
    cells = {}
    for b in BANDS:
        cells[f"{b}__rows"] = np.array([0, 0, 1])
        cells[f"{b}__cols"] = np.array([0, 4, 8])
        cells[f"{b}__vals"] = np.array([5e5, 5e5, 1e5])
    np.savez_compressed(wp / "idn_cells_2015_CAMS-R.npz", groups=np.array(["outside Papua", "Papua"]), **cells)

    # ── NEA, PSI ────────────────────────────────────────────────────────────────────────────────────────────
    nea = raw / "nea"
    nea.mkdir(parents=True)
    for fname, col in (("historical_1hr_pm25.csv", "1hr_pm25"), ("historical_24hr_psi.csv", "24hr_psi")):
        with open(nea / fname, "w", newline="") as f:
            w = csv.writer(f)
            w.writerow([col, "north", "south", "east", "west", "central"])
            for y in (2014, 2015, 2016, 2017, 2018, 2019, 2023, 2026):
                for d in c.days(date(y, 4, 1) if y == 2014 else date(y, 6, 25), date(y, 9, 30) if y == 2026 else
                                date(y, 11, 5)):
                    v = sg_value(d)
                    if col == "24hr_psi":
                        v = 40 + 2.2 * v
                    for hh in range(24):
                        w.writerow([f"{d.day}/{d.month}/{d.year} {hh}:00"] + [round(v, 1)] * 5)
    for kind, reading in (("pm25", "pm25_one_hourly"), ("psi", "psi_twenty_four_hourly")):
        fo = nea / f"v1_{kind}_2026-10"
        fo.mkdir()
        for d in c.days(date(2026, 10, 1), date(2026, 10, 31)):
            v = sg_value(d) if kind == "pm25" else 40 + 2.2 * sg_value(d)
            items = [{"timestamp": f"{d.isoformat()}T{hh:02d}:00:00+08:00",
                      "readings": {reading: {r: v for r in ("north", "south", "east", "west", "central")}}}
                     for hh in range(1, 24)]
            (fo / f"{d.isoformat()}.json").write_text(json.dumps({"items": items}))

    # ── AERONET, the network ────────────────────────────────────────────────────────────────────────────────
    aer = raw / "aeronet"
    aer.mkdir(parents=True)
    for s in c.AERONET_SITES:
        lines = ["AERONET", "x", "AERONET_Site,Date(dd:mm:yyyy),Time(hh:mm:ss),AOD_500nm"]
        for y in c.SEASONS:
            for d in c.window_days(y):
                aod = 2.5 if smoke_on("62", d) else 0.4
                lines.append(f"{s},{d:%d:%m:%Y},12:00:00,{aod}")
        (aer / f"{s}_L15_daily_v3.txt").write_text("\n".join(lines))
    pk = raw / "pky2019"
    pk.mkdir(parents=True)
    with open(pk / "Purple_air_data_Palangkaraya2019.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["date", "sensorid", "pm25a", "pm25b"])
        for d in c.days(date(2019, 8, 20), date(2019, 10, 24)):
            v = (base_value("6271", d, 1.0) + smoke_on("62", d)) / 0.49 * 1.5
            for hh in range(24):
                for mm in range(0, 60, 10):
                    t = datetime(d.year, d.month, d.day, hh, mm) - timedelta(hours=7)
                    for sid in ("PA1", "PA2"):
                        w.writerow([t.strftime("%Y-%m-%dT%H:%M:%SZ"), sid, round(v, 1), round(v, 1)])

    # ── BPS, GHE, WPP ───────────────────────────────────────────────────────────────────────────────────────
    bps = raw / "bps"
    bps.mkdir(parents=True)
    pv = [{"val": int(p + "00"), "label": p} for p in provinces()] + [{"val": 9999, "label": "INDONESIA"}]
    (bps / "var2809_2025.json").write_text(json.dumps({
        "vervar": pv, "turvar": [{"val": "0", "label": "Tidak ada"}], "tahun": [{"val": 125, "label": "2025"}],
        "datacontent": {f"{x['val']}28090" + "1250": 6.5 for x in pv}}))
    groups = ["TOTAL", "0-4", "5-9", "10-14"]
    tv = [{"val": 23 + i, "label": gname} for i, gname in enumerate(groups)]
    vv = pv[:-1] + [{"val": int(r), "label": r} for r in regs]
    dc = {}
    for x in vv:
        n_reg = sum(1 for r in regs if r[:2] == str(x["val"])[:2])
        for t in tv:
            tot = 19 * 1000 + 50 * sum(range(19))
            per_reg = tot * (1.05 if t["label"] == "TOTAL" else 0.1)
            dc[f"{x['val']}2790{t['val']}1260"] = per_reg * (n_reg if str(x["val"]).endswith("00") else 1)
    (bps / "var2790_2026.json").write_text(json.dumps({"vervar": vv, "turvar": tv,
                                                       "tahun": [{"val": 126, "label": "2026"}], "datacontent": dc}))
    from openpyxl import Workbook
    import hh_deaths as dt
    gh = raw / "who_ghe2023"
    gh.mkdir(parents=True)
    for yr in (2015, 2023):
        wb = Workbook()
        wb.active.title = "Notes"
        for gname in dt.GHE_GROUPS:
            ws = wb.create_sheet(gname)
            ws.append(["Sex", "GHE code", None, "GHE cause", None, None, "Country", "Indonesia"])
            ws.append([None, None, None, None, None, None, "ISO-3 Code", "IDN"])
            for code, v in ((0, 100.0), (390, 8.0), (600, 70.0), (1510, 7.0)):
                ws.append(["Persons", code, None, "x", None, None, None, v])
        wb.save(gh / f"ghe2023_deaths_bycountry_age_sex_{yr}.xlsx")
    wp_dir = raw / "wpp2024"
    wp_dir.mkdir(parents=True)
    head = ["SortOrder", "LocID", "Notes", "ISO3_code", "ISO2_code", "SDMX_code", "LocTypeID", "LocTypeName",
            "ParentID", "Location", "VarID", "Variant", "Time", "MidPeriod", "AgeGrp", "AgeGrpStart", "AgeGrpSpan"]
    for fname, col, years, val in (("WPP2024_PopulationBySingleAgeSex_Medium_1950-2023.csv.gz", "PopTotal",
                                    (2015, 2023), 4000.0),
                                   ("WPP2024_DeathsBySingleAgeSex_Medium_2024-2100.csv.gz", "DeathTotal", (2026,),
                                    20.0)):
        with gzip.open(wp_dir / fname, "wt") as f:
            w = csv.writer(f)
            w.writerow(head + [col.replace("Total", "Male"), col.replace("Total", "Female"), col])
            for y in years:
                for a in range(101):
                    w.writerow([1, 360, "", "IDN", "ID", "", 4, "Country", 1, "Indonesia", 2, "Medium", y, y + .5,
                                str(a), a, 1, val / 2, val / 2, val])

    # ── polyclinics, holidays ───────────────────────────────────────────────────────────────────────────────
    pc = raw / "sg_polyclinic"
    pc.mkdir(parents=True)
    rng = np.random.default_rng(0)
    with open(pc / "average_daily_polyclinic_attendances.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["epi_week", "disease", "no._of_cases"])
        for y in range(2012, 2023):
            for wk in range(1, 53):
                haze = y in (2015, 2019) and 30 <= wk <= 35
                for lab, b, eff in (("Acute Upper Respiratory Tract infections", 2500, 0.15),
                                    ("Acute Diarrhoea", 500, 0.0), ("Chickenpox", 30, 0.0),
                                    ("Acute Conjunctivitis", 100, 0.05)):
                    w.writerow([f"{y}-W{wk:02d}", lab, round(b * math.exp(eff * haze + 0.02 * rng.normal()), 1)])
    for name, ds in (("sg_public_holidays", ["2019-08-09", "2015-08-10"]), ("id_holidays_2026", [])):
        (c.INPUTS / name).mkdir(parents=True)
        (c.INPUTS / name / "holidays.json").write_text(json.dumps({"days": ds}))

    # ── SKDR: dates and availability; counts (unread) ───────────────────────────────────────────────────────
    (c.UNREAD / "skdr").mkdir(parents=True)
    weeks = {}
    verdicts = {}
    for y in (2025, 2026):
        weekly = {}
        for p in provinces():
            base = 1000.0 * (1.1 if y == 2026 else 1.0)
            weekly[p] = {wk: base * (1.4 if (y == 2026 and p in SEVEN and 30 <= wk <= 35) else 1.0)
                         * (1 + 0.01 * ((int(p) * wk) % 7 - 3)) for wk in range(1, 54)}
        for n in range(1, 54):
            if y == 2026 and n in MISSING_2026:
                continue                                           # e.g. (30, 33), as in the real listing
            key = f"{y}-M{n:02d}"
            wkd = c.epi_week_days(y, max(n - 1, 1))
            dw = {"week": n - 1, "start": wkd[0].isoformat(), "end": wkd[-1].isoformat()} if n > 1 else None
            tables = {}
            flat = {p: {wk: 1000.0 * (1.1 if y == 2026 else 1.0) * (1 + 0.01 * ((int(p) * wk) % 7 - 3))
                        for wk in range(1, 54)} for p in provinces()}          # controls: no smoke bump
            for fld, mult, src in (("ispa", 1.0, weekly), ("diare_akut", 0.3, flat), ("ghpr", 0.05, flat)):
                provs = {p: mult * sum(src[p][wk] for wk in range(1, n)) for p in provinces()}
                tables[fld] = {"provinces": provs, "national": sum(provs.values())}
            v = {f: "pass" for f in tables}
            (c.UNREAD / "skdr" / f"{key}.json").write_text(json.dumps({"report": key, "tables": tables,
                                                                       "verdicts": v, "data_week": dw,
                                                                       "weeks": {f: {"year": y, "week": n - 1} if n > 1
                                                                                 else {"year": y - 1, "week": 53}
                                                                                 for f in tables}}))
            verdicts[key] = v
            wk = {f: {"year": y, "week": n - 1} if n > 1 else {"year": y - 1, "week": 53} for f in tables}
            weeks[key] = {"year": y, "report": n, "data_week": dw, "weeks": wk, "readable": {f: True for f in tables}}
    (c.UNREAD / "skdr" / "g5_verdicts.json").write_text(json.dumps(verdicts))
    (der / "skdr_weeks.json").write_text(json.dumps(weeks))

    # ── register ────────────────────────────────────────────────────────────────────────────────────────────
    (c.REGISTER / "tools").mkdir(parents=True)
    with open(c.REGISTER / "tools" / "regencies.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["bps_code", "name", "bps_prov_code", "province"])
        for r in regs:
            w.writerow([r, r, r[:2], r[:2]])
    import hh_register as reg
    with open(c.REGISTER / "orders-2026.csv", "w", newline="") as f:
        cols = ["part"] + reg.HEADER + ["levels_norm", "dates_conflict", "dates_conflict_reason"]
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        for i, r in enumerate(regs[:14]):
            w.writerow({**{h: "" for h in cols}, "order_id": f"O{i}", "bps_prov_code": r[:2], "area_level": "regency",
                        "bps_code": r, "issuer_level": "regency_dinas", "levels": "PAUD;SD;SMP", "mode": "PJJ",
                        "start_date": "2026-09-14", "end_date": "2026-10-09", "dates_conflict": "no"})

    # ── sites: TROPOMI, VIIRS Deep Blue, OMI; places; clusters ──────────────────────────────────────────────
    for prod in ("TROPOMI", "VIIRS-DB", "OMI"):
        (der / prod).mkdir(parents=True)
    for y in (2018, 2019, 2021, 2022, 2023, 2026):
        (der / "TROPOMI" / f"sites_{y}.json").write_text(json.dumps({s: {d.isoformat(): 0.03 + 0.001 * sg_value(d)
                                                                         for d in c.window_days(y)}
                                                                     for s in ("Singapore", "Palangkaraya")}))
    name = "S5P_RPRO_L2__CO_____20180701T060000_20180701T074000_03700_{}_20220906T062047_PRODUCT_co.tif"
    (der / "TROPOMI" / "orbits_2018.json").write_text(json.dumps({       # an old and a v02.04 file of each orbit
        d.isoformat(): {s: [[name.format("01_010202"), 9.0], [name.format("03_020400"), 0.03 + 0.001 * sg_value(d)]]
                        for s in ("Singapore", "Palangkaraya")} for d in c.window_days(2018)}))
    for y in c.SEASONS:
        recs = {d.isoformat(): {s: {"overpass": True, "valid": not (smoke_on("62", d) and d.day % 2)}
                                for s in c.AERONET_SITES} for d in c.window_days(y)}
        (der / "VIIRS-DB" / f"sites_{y}-07.json").write_text(json.dumps(recs))
        (der / "OMI" / f"sites_{y}-07.json").write_text(json.dumps({d: {s: True for s in c.AERONET_SITES}
                                                                    for d in recs}))
    (der / "places").mkdir()
    (der / "places" / "regency_centroids.json").write_text(json.dumps({r: [-2.0, 110.0 + i * 0.1]
                                                                       for i, r in enumerate(regs)}))
    for y in c.SEASONS:
        (der / f"fire_clusters_{y}.json").write_text(json.dumps({f"{y}-08-01": [[-2.125, 113.125]]}))
    return S


def test_blinding_guard_refuses_counts_before_step_5(world):
    S = world
    with pytest.raises(SystemExit):
        S.skdr_counts("ispa")


def test_order_of_scoring_end_to_end(world):
    S = world
    for step in (S.step1, S.step2, S.step3, S.step4, S.step5, S.step6):
        step()
    recs = {p.stem: json.loads(p.read_text()) for p in c.CHECKS.glob("*.json")}
    expected = ["G-1", "G-2", "G-3", "G-4", "G-5", "G-6", "G-7", "Q1-1", "Q1-2", "Q1-3", "Q2-1", "Q2-2", "Q3-1",
                "Q3-2", "Q3-3", "Q4-1", "Q4-2", "Q5-1", "Q5-2", "Q6-1", "Q6-2", "Q6-3", "Q6-4", "Q6-5", "Q7-1",
                "Q7-2", "Q7-3", "Q7-4", "Q7-5", "Q8-1", "deaths-grid", "M-1", "M-2", "M-4", "M-5", "M-6", "M-7",
                "M-8", "PT-2", "PT-3", "PT-4", "PT-5", "PT-8"]
    import os
    if os.environ.get("HH_SHOW"):
        for cid in sorted(recs):
            r = recs[cid]
            sub = {kk: (v.get("status") if isinstance(v, dict) else v) for kk, v in
                   (r.get("products") or r.get("sites") or r.get("controls") or {}).items()}
            print(f"{cid:12s} {r.get('status')!s:45s} {json.dumps(sub, default=str)[:200]} {r.get('why', '')}")
            if cid in os.environ.get("HH_DETAIL", "").split(","):
                print("   DETAIL", json.dumps(r.get("detail"), default=str)[:1500])
    missing = [e for e in expected if e not in recs]
    assert not missing, missing
    for cid in expected:
        r = recs[cid]
        assert r["status"] and r["spec"] == c.SPEC and "code_sha256" in r and "versions" in r
    # outcomes fixed by construction
    assert recs["G-3"]["products"]["CAMS-F"]["status"] == "comparable"
    assert recs["Q6-1"]["central_product"]["product"] in ("MERRA-2", "CAMS-F", "GEOS-CF")
    assert recs["Q1-1"]["status"] in ("2026 was worse", "the products disagree")
    assert recs["Q3-1"]["final_after_q3_2"] == "the smoke weeks carried extra ISPA"
    hi = json.loads((c.DERIVED / "health_inputs.json").read_text())
    assert set(hi["placebo_provinces"]).isdisjoint(SEVEN) and len(hi["placebo_provinces"]) >= 10
    assert recs["G-7"]["status"] == "usable"
    assert recs["deaths-grid"]["licence"].startswith("Computed with WHO Global Health Estimates 2023")
    assert recs["Q5-2"]["status"] == "waiting for an amendment"
    st = json.loads((c.DERIVED / "scoring_state.json").read_text())
    assert st["step"] == 6


def test_missing_reports_m30_m33_leave_q3_3_and_q4_1_undecidable(world, monkeypatch):
    """With 2026's reports M30 and M33 missing (as listed on 29 October 2026), a smoke window over weeks 30-35 can
    form too few weekly counts: G-6 (b) fails, so Q3-3 and Q4-1 have no province."""
    S = world
    for key in ("2026-M30", "2026-M33"):
        (c.UNREAD / "skdr" / f"{key}.json").unlink()
    weeks = json.loads((c.DERIVED / "skdr_weeks.json").read_text())
    for key in ("2026-M30", "2026-M33"):
        weeks.pop(key)
    (c.DERIVED / "skdr_weeks.json").write_text(json.dumps(weeks))
    for step in (S.step1, S.step2, S.step3, S.step4, S.step5, S.step6):
        step()
    g6 = json.loads((c.CHECKS / "G-6.json").read_text())["provinces"]
    assert not any(v.get("enters_q33_q41") for v in g6.values())
    assert json.loads((c.CHECKS / "Q3-3.json").read_text())["status"] == "undecidable"
    assert json.loads((c.CHECKS / "Q4-1.json").read_text())["status"] == "undecidable"
