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
# ── figures the approved new wording needs (the owner, 2026-11-06), each read from the case's records ──
IDX = json.loads((CASE / "web/public/data/index.json").read_text())
yrs = {}
for r in IDX["national"]:
    yrs.setdefault(r["m"][:4], []).append(r["tr"])
full = sorted(y for y, v in yrs.items() if len(v) == 12)
yoy = {y: 100 * (sum(yrs[y]) / 12 / (sum(yrs[p]) / 12) - 1) for p, y in zip(full, full[1:])}
dips = [y for y, v in yoy.items() if v < 0]
still = [y for y, v in yoy.items() if abs(v) < 0.5]
assert len(dips) == 1 and len(still) == 1, (dips, still)
src_nat = "our arithmetic on index.json national tr (the study's deseasonalised national trend): a full year's mean against the year before"
add("nat_dip_year", int(dips[0]), "The one full year the national trend fell", src_nat)
add("nat_dip_pct", yoy[dips[0]], "How much it fell that year, percent", src_nat)
add("nat_still_year", int(still[0]), "The full year the national trend held still (within half a percent)", src_nat)
add("nat_still_pct", yoy[still[0]], "Its change that year, percent", src_nat)
RR = json.loads((CASE / "web/public/data/revamp_regencies.json").read_text())
names = {r["id"]: r["name"] for r in json.loads((CASE / "web/src/data/plain.json").read_text())["regencies"]}
pts = [(v["gdp_pct_yr"], v["growth_pct_yr"], names[k]) for k, v in RR.items()
       if v.get("well_observed") and None not in (v.get("growth_pct_yr"), v.get("pop_pct_yr"), v.get("gdp_pct_yr"))]
assert len(pts) == byid["growth_n"], "the growth records no longer hold the study's regencies"
def r2(ps):
    k = len(ps); mx = sum(q[0] for q in ps) / k; my = sum(q[1] for q in ps) / k
    sxy = sum((q[0] - mx) * (q[1] - my) for q in ps)
    return sxy * sxy / (sum((q[0] - mx) ** 2 for q in ps) * sum((q[1] - my) ** 2 for q in ps))
assert abs(r2(pts) - byid["r2_gdp"]) < 0.001, "the growth records no longer reproduce the study's r2_gdp"
ht = [q for q in pts if q[2] == byid["fastest_name"]]
assert len(ht) == 1
add("r2_gdp_wo_ht", r2([q for q in pts if q[2] != byid["fastest_name"]]), "Share of the differences in light growth that economic growth explains, without Central Halmahera",
    "our arithmetic on the study's growth records (revamp_regencies.json): r² of light growth on economic growth, the regencies seen clearly enough, Halmahera Tengah left out")
add("halteng_gdp", ht[0][0], "Central Halmahera's economic growth, percent a year (2018 to 2025)", "the study's growth records (revamp_regencies.json, gdp_pct_yr)")
add("halteng_light_yr", ht[0][1], "Central Halmahera's light growth, percent a year (the growth records' fit)", "the study's growth records (revamp_regencies.json, growth_pct_yr)")
m = re.search(r"For Nyepi (\d{4}) PLN expected a peak of ([\d,]+) MW, against the year's highest peak by then of ([\d,]+) MW", str(byid["nyepi_text"]))
assert m, "nyepi_text no longer gives PLN's Nyepi forecast"
mw = lambda x: int(x.replace(",", ""))
add("pln_nyepi_year", int(m.group(1)), "The Nyepi of PLN's forecast", "read from nyepi_text (detikBali, 5 March 2024)")
add("pln_nyepi_mw", mw(m.group(2)), "PLN's forecast peak for Bali on Nyepi, MW", "read from nyepi_text (detikBali, 5 March 2024)")
add("pln_year_mw", mw(m.group(3)), "Bali's highest peak of that year by then, MW", "read from nyepi_text (detikBali, 5 March 2024)")
add("pln_nyepi_share", mw(m.group(2)) / mw(m.group(3)), "PLN's Nyepi forecast against that year's peak", "our division on nyepi_text: pln_nyepi_mw ÷ pln_year_mw")
mb = re.search(r"([\d.]+)\D+([\d.]+) mag/arcsec² \(Herdiwijaya", REV["sky"]["sites"]["Bosscha"]["measured"])
assert mb, "the record no longer gives Bosscha's ground readings"
for nm, v in (("lo", float(mb.group(2))), ("hi", float(mb.group(1)))):
    add("bosscha_meter_" + nm, 10 ** (-0.4 * (v - SKY["natural_mag"])), f"Bosscha's sky on the ground ({'darkest' if nm == 'lo' else 'brightest'} reading), times the natural sky",
        "Herdiwijaya et al. (2020), as the study's record holds it (revamp.json sky.sites.Bosscha.measured); our arithmetic against natural_mag")
mp = re.search(r"\b(\d{1,2} \w+ (\d{4}))\)", SKY["credit"])
assert mp, "the photo's credit no longer gives its date"
add("rinjani_photo_year", int(mp.group(2)), "When the Rinjani photograph was taken", "the photograph's credit (sky.json): " + mp.group(1))
# ── Java on the real land base (the owner's choice, 2026-11-06): the case's plain extract, plain.json java.land ──
JL = json.loads((CASE / "web/src/data/plain.json").read_text())["java"]["land"]
src_jl = "the study's plain extract (plain_extract.py, plain.json java.land): " + JL["method"]
add("java_land", JL["share"], "Java's share of Indonesia's land (the regency outlines' own areas)", src_jl)
add("java_light_land", JL["light_share"], "Java's share of Indonesia's light on the real land base", src_jl)
add("java_times_land", JL["ratio"], "Java's light share against its land share (times)", src_jl)
(HERE / "figures.json").write_text(json.dumps({"figures": figs}, indent=1, ensure_ascii=False))
print(len(figs), "figures")
