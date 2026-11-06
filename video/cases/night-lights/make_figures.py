#!/usr/bin/env python3
"""figures.json for the night-lights video, third build: the case's pack (video/cases/nightlights/material.json, built by its
pack.py from the case's records), plus the checks with their verdicts."""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
M = json.loads((HERE.parent / "nightlights/material.json").read_text())
figs = [{"id": f["id"], "value": f["value"], "label": f["label"], "source": f.get("basis") or f.get("source", "")} for f in M["figures"]]
for c in M["checks"]:
    figs.append({"id": c["id"], "value": c["verdict"], "verdict": c["verdict"], "label": c["what"], "source": c.get("source", "")})
# the growth check counts only regencies seen clearly enough (spec D-R5): the case's own record
G = json.loads((HERE.parents[2] / "cases/nightlights-pulse/web/src/data/revamp.json").read_text())["growth"]
figs.append({"id": "growth_n", "value": G["regencies"], "label": "Regencies and cities seen clearly enough to measure growth", "source": "the study's own analysis (spec/revamp-2026-10.md, D-R5)"})
figs.append({"id": "growth_up", "value": G["share_brightening"], "label": "Their share that got brighter", "source": "the study's own analysis (spec/revamp-2026-10.md, D-R5)"})
# the child's star count said as a percentage (the owner, 2026-11-06: "down to XX%"): our division on the quoted example
byid = {f["id"]: f["value"] for f in figs}
figs.append({"id": "stars_left", "value": 100 * byid["stars_18"] / byid["stars_birth"], "label": "Stars the child sees at 18, percent of those at birth", "source": "our division on the quoted example (context.json)"})

# ── numbers the pictures print that the narration says in words: our arithmetic on the figures above, each named ──
import math  # noqa: E402
import re  # noqa: E402
add = lambda i, v, label, source: figs.append({"id": i, "value": v, "label": label, "source": source})
add("java_times", byid["java_light"] / byid["java_grid"], "Java's share of the light against its share of the land (times)",
    "our division: java_light ÷ java_grid")
add("double_years", math.log(2) / (byid["national_pct"] / 100), "Years for the light to double at its yearly pace",
    "our arithmetic: ln 2 ÷ national_pct (a slope of log light, as plain_extract.py fits it)")
add("mw_see", 1 - byid["mw_lost_last"], "Indonesians who can still see the Milky Way from home, at least faintly, study's map, last year",
    "our subtraction: 1 − mw_lost_last")
add("nyepi_out", 1 - byid["nyepi_max"], "Bali's light that goes out on Nyepi, in the year it fell least",
    "our subtraction: 1 − nyepi_max")
m = re.fullmatch(r"about a third", str(byid["insects_share"]))
assert m, "insects_share is no longer 'about a third'"
add("insects_pct", round(100 / 3), "Insects drawn to a lamp that die before morning, percent (a rough estimate)",
    "the source's 'about a third', as a rounded percentage (insects_share)")
add("mw_median_share", 50, "The share of Indonesians the median distance covers", "the median's definition: half of the people (mw_median_km)")
m = re.search(r"within (\d+) km", next(f["label"] for f in figs if f["id"] == "dark_within_100"))
assert m, "dark_within_100's label no longer names its distance"
add("dark_km", int(m.group(1)), "The distance the truly-dark-sky share is counted within, km", "the label of dark_within_100 (the study's definition)")
m = re.search(r"relative risk (\d\.\d+)", str(byid["health_text"]))
assert m, "health_text no longer gives the relative risk"
add("health_rr", float(m.group(1)), "Breast-cancer risk with the most outdoor light at night against the least (relative risk)",
    "read from health_text (a 2021 review of 14 studies)")
add("health_more_pct", round((float(m.group(1)) - 1) * 100), "How much higher that risk is, percent", "our arithmetic: (health_rr − 1) × 100")
spec = (HERE.parents[2] / "cases/nightlights-pulse/spec/revamp-2026-10.md").read_text()
m = re.search(r"visible light at about (\d{1,2}:\d\d) a\.m\.", spec)
assert m, "the spec no longer gives the satellites' time of night"
add("pass_time", m.group(1), "When the satellites see the lights, local time, at night", "the study's spec (spec/revamp-2026-10.md, D-R3)")
# ── figures the review panel's picture fixes need (2026-11-06), each read from the case's records ──
CASE = HERE.parents[2] / "cases/nightlights-pulse"
REV = json.loads((CASE / "web/src/data/revamp.json").read_text())
CTX = json.loads((CASE / "web/src/data/context.json").read_text())
hl = REV["people_dark"]["highlands"]
assert hl["name"] == byid["hl_name"] and abs(hl["households_with_pln_pct"] - byid["hl_pln"]) < 1e-9, "the highlands record moved"
add("hl_elec", hl["households_with_electricity_pct"], "Homes in the highland province with electricity from any source, percent",
    "BPS household survey, 2025, as the study's record has it (revamp.json, people_dark.highlands)")
el = CTX["electrification"]
assert el["source"] == "esdm-lkj-2024"
add("kit_households", el["figures"]["solar_kit_households_q3"], "Households still relying on a solar lamp kit (LTSHE), third quarter of 2024",
    "ESDM, Directorate General of Electricity, performance report (LKj) 2024, via context.json (electrification)")
add("kit_pct", el["figures"]["solar_kit_pct"], "The solar lamp kits' part of the electrification ratio, percent of households, end of 2024",
    "ESDM, Directorate General of Electricity, performance report (LKj) 2024, via context.json (electrification)")
CAL = json.loads((CASE / "web/public/data/calibration.json").read_text())["scatter"]
hp = next(p for p in CAL["points"] if p["name"] == byid["fastest_name"])
y0, y1 = CAL["years"][0], CAL["years"][-1]
add("halteng_y0", y0, "First year of the study's yearly light", "calibration.json (scatter years)")
add("halteng_y1", y1, "Last full year of the study's yearly light", "calibration.json (scatter years)")
add("halteng_times", math.exp(hp["x"][-1] - hp["x"][0]), "Central Halmahera's yearly light in the last year against the first (times)",
    "our arithmetic: exp of the change in ln yearly light, first to last year (calibration.json scatter, lL for Halmahera Tengah)")
m = re.search(r"between (\d+)% and (\d+)% higher", str(byid["health_text"]))
assert m, "health_text no longer gives the range"
add("health_lo", int(m.group(1)), "The higher risk's range, low end, percent (95% confidence)", "read from health_text (a 2021 review of 14 studies)")
add("health_hi", int(m.group(2)), "The higher risk's range, high end, percent (95% confidence)", "read from health_text (a 2021 review of 14 studies)")
NYC = json.loads((CASE / "data/revamp/checks_nyepi.json").read_text())
seen = lambda k: [int(y) for y, v in sorted(NYC["years"].items()) if v.get("usable") and v.get(k) is not None]
assert all(NYC["pass_marks"]["control_lo"] <= NYC["years"][str(y)]["Lombok"] for y in seen("Lombok")), "Lombok went dark on a Nyepi"
add("ny_lombok_years", " and ".join(map(str, seen("Lombok"))), "Nyepi nights on which Lombok was seen clearly and measured",
    "the study's Nyepi checks (data/revamp/checks_nyepi.json)")
add("ny_lombok_lo", min(NYC["years"][str(y)]["Lombok"] for y in seen("Lombok")), "Lombok's light on those nights against two nights before, lowest",
    "the study's Nyepi checks (data/revamp/checks_nyepi.json)")
SKY = json.loads((CASE / "web/public/sky/sky.json").read_text())
for nm in ("timau", "bosscha"):
    add(nm + "_times", 10 ** (-0.4 * (byid[nm + "_mag"] - SKY["natural_mag"])), f"The night sky over {nm.title()} on the study's map, last year, against the natural sky (times)",
        "our arithmetic: 10^(−0.4 × (" + nm + "_mag − natural_mag)), natural_mag from sky.json")
(HERE / "figures.json").write_text(json.dumps({"figures": figs}, indent=1, ensure_ascii=False))
print(len(figs), "figures")
