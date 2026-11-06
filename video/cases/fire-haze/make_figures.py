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
NEW = [
    ("pupils_2015", 4692537, "Pupils exposed to smoke, to 23 October 2015", "Republika, 2015", H / "republika-2015-46juta-pelajar/text.txt", "jumlah siswa terpapar kabut asap hingga 23 Oktober 2015 sebanyak 4.692.537 jiwa"),
    ("schools_2026", 12874, "Schools learning from home, to 2 September 2026", "InfoPublik, 2026", H / "infopublik-12874-sekolah/text.txt", "tercatat 12.874 satuan pendidikan"),
    ("pupils_2026_m", 1.43, "Their pupils, millions", "InfoPublik, 2026", H / "infopublik-12874-sekolah/text.txt", "sekitar 1,43 juta peserta didik"),
    ("cost_2015_tn", 221, "Cost of the 2015 fires, Rp trillion", "World Bank, 2016", P / "worldbank-2016-cost-of-fire/text.txt", "IDR 221 trillion"),
    ("cost_2015_gdp", 1.9, "That, as a share of 2015's GDP, percent", "World Bank, 2016", P / "worldbank-2016-cost-of-fire/text.txt", "1.9 percent of 2015 GDP"),
    ("cost_text", "at least USD 16.1 billion (IDR 221 trillion)", "The World Bank's wording of that cost", "World Bank, 2016", P / "worldbank-2016-cost-of-fire/text.txt", "at least USD 16.1 billion (IDR 221 trillion)"),
    ("wet_text", "Normally, it's too wet for fires to spread through underground peat deposits", "NASA on why peat does not usually burn underground", "NASA Science, 2026", ROOT / "cases/fire-haze/data/research-2026-10-18/pinpoint/after_nasa_peatland_fires_2026.txt", "Normally, it's too wet for fires to spread through underground peat deposits"),
    ("brgm_end", 2024, "The year the peat restoration agency ended its term (31 December)", "DPR research centre, June 2025", ROOT / "cases/fire-haze/data/raw/sources/c46edbf7c78d_p1.txt", "Per 31 Desember 2024, BRGM resmi mengakhiri masa tugasnya"),
    ("reforecast_to", 2016, "The forecast archive: re-forecasts to this year, live forecasts after", "the study's plan (spec/revamp-2026-10.md, D-F4)", ROOT / "cases/fire-haze/spec/revamp-2026-10.md", "The forecast archive is re-forecasts to 2016 and live forecasts after"),
]
norm = lambda s: " ".join(s.split())
for fid, val, label, src, path, quote in NEW:
    assert norm(quote) in norm(path.read_text(errors="ignore")), f"{fid}: quote not in {path}"
    figs.append({"id": fid, "value": val, "label": label, "source": src})
# the fair test's counts behind its ratio, from the case's own record: how often peat was that dry, and the two totals
U = json.loads((ROOT / "cases/fire-haze/web/src/data/results.json").read_text())["checks"]["PR-2"]["by_unit"]["all peat"]
OWN = "the study's own analysis (spec/revamp-2026-10.md), from the fire record, dryness, forecasts and land maps"
for fid, key, label in (("pr2_cd15", "cell_days_2015", "Peat as dry as the test compares: squares times days, 2015"), ("pr2_cd26", "cell_days_2026", "The same, 2026"),
                        ("pr2_det15", "detections_2015", "Fire detections on that peat, 2015"), ("pr2_det26", "detections_2026", "Fire detections on that peat, 2026")):
    figs.append({"id": fid, "value": int(U[key]), "label": label, "source": OWN})
# the canals-and-roads sum per square kilometre, near against further away, in 2015 alone (both ways of placing a start)
P3 = json.loads((ROOT / "cases/fire-haze/data/checks/PP-3.json").read_text())
_a = P3["peat_land"]["A"]["1km"]
_k = sorted((s / _a) / ((1 - s) / (1 - _a)) for s in (next(x for x in P3["results"][m]["by_season"] if x["season"] == 2015)["S_1km"] for m in ("gfa", "viirs")))
figs += [{"id": "pp3_km15_lo", "value": _k[0], "label": "Burned peat started per square kilometre near a canal or road against further away, 2015 alone, low", "source": OWN},
         {"id": "pp3_km15_hi", "value": _k[1], "label": "The same, high", "source": OWN}]
# the same two years over the whole record so far (PR-1's yearly table), because the fair test's window stops at 16 October
PY_ = {r["year"]: r for r in json.loads((ROOT / "cases/fire-haze/web/src/data/results.json").read_text())["checks"]["PR-1"]["peat"]["per_year"]}
for y in (2015, 2026):
    figs.append({"id": f"pr1_det{y % 100}", "value": int(PY_[y]["observed"]), "label": f"Fire detections in squares with peat at that dryness, whole record of {y}", "source": OWN})
(HERE / "figures.json").write_text(json.dumps({"figures": figs}, indent=1, ensure_ascii=False))
print(len(figs), "figures")
