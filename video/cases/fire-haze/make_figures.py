#!/usr/bin/env python3
"""figures.json for the fire-and-haze video: the case's pack (video/cases/haze/material.json, built by its pack.py from the
case's records and checked by its verify.py), plus a few daily-life facts from saved sources, each checked word for word here."""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
M = json.loads((HERE.parent / "haze/material.json").read_text())
figs = [{"id": f["id"], "value": f["value"], "label": f["label"], "source": f.get("basis") or f["source"]} for f in M["figures"]]
for c in M["checks"]:
    figs.append({"id": c["id"], "value": c["verdict"], "verdict": c["verdict"], "label": c["what"], "source": c["source"]})
H = ROOT / "cases/haze-health/data/research-2026-10-29/protection/sources"
P = ROOT / "cases/fire-haze/data/research-2026-10-18/prevention/src"
SCH = ROOT / "cases/fire-haze/data/raw/sources/138cab67390f.txt"   # InfoPublik, 4 Sep 2026, saved by the case's context.py
NEW = [
    ("pupils_2015", 4692537, "Pupils exposed to smoke, to 23 October 2015", "Republika, 2015", H / "republika-2015-46juta-pelajar/text.txt", "jumlah siswa terpapar kabut asap hingga 23 Oktober 2015 sebanyak 4.692.537 jiwa"),
    # the count to 1 September 2026, 17.00 WIB, from the education ministry's statement as InfoPublik printed it on 4 September (the
    # page's source since the source audit of 19 November 2026: the report of 2 September gave the verified 9,683 as West Kalimantan's)
    ("schools_2026", 12874, "Schools learning from home, to 1 September 2026", "InfoPublik, 4 Sep 2026 (the education ministry's statement)", SCH, "Hingga 1 September 2026 pukul 17.00 WIB, sebanyak 12.874 satuan pendidikan"),
    ("pupils_2026_m", 1.43, "Their pupils, millions, to 1 September 2026", "InfoPublik, 4 Sep 2026 (the education ministry's statement)", SCH, "sekitar 1,43 juta peserta didik"),
    ("schools_wkal_2026", 8888, "Of those schools, the ones in West Kalimantan, to 1 September 2026", "InfoPublik, 4 Sep 2026 (the education ministry's statement)", SCH, "sebanyak 8.888 satuan pendidikan dengan 1.001.440 peserta didik"),
    ("schools_where_2026", "Kalimantan Barat, Kalimantan Tengah, Kalimantan Selatan, Kalimantan Timur, Kalimantan Utara, Jambi", "The provinces those schools were in", "InfoPublik, 2 Sep 2026", H / "infopublik-12874-sekolah/text.txt", "Sementara sekolah lainnya tersebar di Kalimantan Tengah, Kalimantan Selatan, Kalimantan Timur, Kalimantan Utara, dan Jambi"),
    ("cost_2015_tn", 221, "Cost of the 2015 fires, Rp trillion", "World Bank, 2016", P / "worldbank-2016-cost-of-fire/text.txt", "IDR 221 trillion"),
    ("cost_2015_gdp", 1.9, "That, as a share of 2015's GDP, percent", "World Bank, 2016", P / "worldbank-2016-cost-of-fire/text.txt", "1.9 percent of 2015 GDP"),
    ("cost_text", "at least USD 16.1 billion (IDR 221 trillion)", "The World Bank's wording of that cost", "World Bank, 2016", P / "worldbank-2016-cost-of-fire/text.txt", "at least USD 16.1 billion (IDR 221 trillion)"),
    ("wet_text", "Normally, it's too wet for fires to spread through underground peat deposits", "NASA on why peat does not usually burn underground", "NASA Science, 2026", ROOT / "cases/fire-haze/data/research-2026-10-18/pinpoint/after_nasa_peatland_fires_2026.txt", "Normally, it's too wet for fires to spread through underground peat deposits"),
    ("brgm_end", 2024, "The year the peat restoration agency ended its term (31 December)", "DPR research centre, June 2025", ROOT / "cases/fire-haze/data/raw/sources/c46edbf7c78d_p1.txt", "Per 31 Desember 2024, BRGM resmi mengakhiri masa tugasnya"),
    ("dc_mark", 400, "The dryness mark: the Drought Code level the fair test counts from (that level or more)", "the study's plan (spec/revamp-2026-10.md, PR-2)", ROOT / "cases/fire-haze/spec/revamp-2026-10.md", "detections per peat cell-day with DC ≥ 400"),
    ("reforecast_to", 2016, "The forecast archive: re-forecasts to this year, live forecasts after", "the study's plan (spec/revamp-2026-10.md, D-F4)", ROOT / "cases/fire-haze/spec/revamp-2026-10.md", "The forecast archive is re-forecasts to 2016 and live forecasts after"),
]
# the peat-care villages in Papua, outside the study area (the case's PRIMS record, by province); the total must agree
PRIMS = json.loads((ROOT / "cases/fire-haze/web/src/data/prims.json").read_text())
figs.append({"id": "villages_papua", "value": PRIMS["villages"]["by_province"]["Papua"], "label": "Of the peat-care villages, those in Papua, outside this study",
             "source": "the peat agency's restoration records (PRIMS), by province"})
assert sum(PRIMS["villages"]["by_province"].values()) == next(f["value"] for f in figs if f["id"] == "villages"), "PRIMS villages by province no longer add up to the total"
norm = lambda s: " ".join(s.split())
for fid, val, label, src, path, quote in NEW:
    assert norm(quote) in norm(path.read_text(errors="ignore")), f"{fid}: quote not in {path}"
    figs.append({"id": fid, "value": val, "label": label, "source": src})
# the fair test's counts behind its ratio, from the check's own record (data/checks/PR-2.json, by_unit, "all peat"): how often the
# squares that hold peat were past the dryness mark, and the two totals of fire detections there
CHK = ROOT / "cases/fire-haze/data/checks"
U = json.loads((CHK / "PR-2.json").read_text())["by_unit"]["all peat"]
OWN = "the study's own analysis (spec/revamp-2026-10.md), from the fire record, dryness, forecasts and land maps"
for fid, key, label in (("pr2_cd15", "cell_days_2015", "Squares with peat past the dryness mark: squares times days, 1 August to 16 October 2015"), ("pr2_cd26", "cell_days_2026", "The same, 2026"),
                        ("pr2_det15", "detections_2015", "Fire detections in those squares on those days, 2015"), ("pr2_det26", "detections_2026", "The same, 2026")):
    figs.append({"id": fid, "value": int(U[key]), "label": label, "source": OWN})
# the same count over each whole year (PR-1's yearly table, data/checks/PR-1.json, peat.per_year): fire detections for each square-day
# past the dryness mark, as a share of 2015's. 2014 was before the works; 2019 after most of them
PY_ = {r["year"]: r for r in json.loads((CHK / "PR-1.json").read_text())["peat"]["per_year"]}
_rate = lambda y: PY_[y]["observed"] / PY_[y]["dc400_cell_days"]
for y in (2014, 2019):
    figs.append({"id": f"pr1_share{y % 100}", "value": _rate(y) / _rate(2015),
                 "label": f"Fire detections for each square-day past the dryness mark, whole year {y}, as a share of 2015's", "source": OWN})
for y in (2015, 2026):
    figs.append({"id": f"pr1_det{y % 100}", "value": int(PY_[y]["observed"]), "label": f"Fire detections in squares with peat past the dryness mark, whole record of {y}", "source": OWN})
# the peat-care villages, drought season by drought season (data/checks/PR-5.json, effect_by_drought_season): 2023 alone had clearly
# fewer fire detections than similar villages; in 2019 and 2026 the range crosses no change (on screen at stop.8)
P5 = json.loads((CHK / "PR-5.json").read_text())["effect_by_drought_season"]
assert P5["2023"]["ci95_ratio"][1] < 1 and all(P5[y]["ci95_ratio"][0] < 1 < P5[y]["ci95_ratio"][1] for y in ("2019", "2026")), \
    "the villages' seasons no longer read: 2023 alone clearly fewer, 2019 and 2026 no clear change"
figs.append({"id": "pr5_r23", "value": P5["2023"]["ratio"], "label": "Fire detections in peat-care villages against similar villages, drought season 2023 alone", "source": OWN})
# within a season (data/checks/AN-3.json): how far off a province's take-off was dated, by the calendar alone and by the signal that
# did best, over every province-season that could be dated; and how much better the signal was (the pass mark asked for a week)
A3 = json.loads((CHK / "AN-3.json").read_text())
_best = max(A3["signals"], key=lambda k: A3["signals"][k]["mae_improvement_days"])
_b = A3["signals"][_best]
assert abs((_b["mae_calendar_days"] - _b["mae_signal_days"]) - _b["mae_improvement_days"]) < 1e-9
figs += [{"id": "an3_cal_err", "value": _b["mae_calendar_days"], "label": "How far off the calendar alone dated a province's take-off, days, on average", "source": OWN},
         {"id": "an3_sig_err", "value": _b["mae_signal_days"], "label": "How far off the best signal dated it, days, on average", "source": OWN},
         {"id": "an3_gain", "value": _b["mae_improvement_days"], "label": "How much better the best signal dated it than the calendar, days", "source": OWN},
         {"id": "an3_n", "value": int(_b["dated_onsets"]), "label": "Province-seasons whose take-off the best signal dated", "source": OWN}]
# NOAA's weekly table, as it stood on 19 November 2026 (the case's dated copy, fetched by pipeline/revamp_enso.py --fetch for the
# source audit). NOAA revises its latest weeks: the copy of 18 October read +3.3 for the week centred on 7 October, the copy of
# 19 November reads +3.2. The video names that week ("early October"), with the value and the reading date of the copy
import datetime
import re
ENSO = ROOT / "cases/fire-haze/data/season-2026-scan/enso/2026-11-19/wksst9120.for"
_read = datetime.date.fromisoformat(ENSO.parent.name)
_rows = {datetime.datetime.strptime(m.group(1), "%d%b%Y").date(): float(re.findall(r"-?\d+\.\d", ln[m.end():])[5])
         for ln in ENSO.read_text().splitlines() for m in [re.match(r"\s*(\d{2}[A-Z]{3}\d{4})", ln)] if m and len(re.findall(r"-?\d+\.\d", ln[m.end():])) >= 8}
_by = {f["id"]: f["value"] for f in figs}
_wk = datetime.date.fromisoformat(_by["nino_wk_d"])
assert _wk in _rows, f"the copy of {_read} has no row for the week centred on {_wk}"
assert _rows[datetime.date.fromisoformat(_by["nino_prev_d"])] == _by["nino_prev_v"], "the copy no longer gives the earlier high the case's record gives"
assert max(v for d, v in _rows.items() if d.year < 2026) == _by["nino_prev_v"], "the weekly index's high before 2026 changed"
for f in figs:
    if f["id"] == "nino_wk_v":
        f.update(value=_rows[_wk], label="Niño 3.4 on the traditional weekly index, the week centred on 7 October 2026, °C above normal, as NOAA's table stood on 19 November 2026",
                 source="NOAA CPC weekly OISST indices (wksst9120.for), the case's copy of 19 November 2026")
    elif f["id"] == "nino_wk_d":
        f.update(label="The week the video names (early October 2026): its centre")
figs.append({"id": "nino_read_d", "value": _read.isoformat(), "label": "When the copy of NOAA's weekly Niño 3.4 table that the video quotes was saved", "source": "NOAA CPC weekly OISST indices, the case's dated copy"})
(HERE / "figures.json").write_text(json.dumps({"figures": figs}, indent=1, ensure_ascii=False))
print(len(figs), "figures")
