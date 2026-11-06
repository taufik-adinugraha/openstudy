"""The revamp's results as one record for the page and the video (spec/revamp-2026-10.md): web/src/data/revamp.json.

Reads what the VM steps wrote into data/revamp/ (checks_dark, checks_growth, checks_sky, darksky, checks_nyepi,
sea_light and their tables) and keeps only what a reader is shown: the national figures, the provinces and regencies
named in the story, the cities' nearest dark skies, Nyepi year by year, and each check with its pass mark and verdict.
Nothing here is computed afresh except sums, shares and rankings of those tables.

    uv run --no-project --with pandas --with pyarrow python pipeline/revamp_export.py
"""
from __future__ import annotations

import json
from collections import Counter

import pandas as pd

import config

REV = config.DATA_DIR / "revamp"
OUT = config.CASE_DIR / "web" / "src" / "data" / "revamp.json"
JAVA = {"3100", "3200", "3300", "3400", "3500", "3600"}
HIGHLANDS = "9700"                                                      # Papua Pegunungan
CITIES = ["Kota Jakarta Pusat", "Kota Bandung", "Kota Semarang", "Kota Yogyakarta", "Kota Surabaya", "Kota Denpasar",
          "Kota Medan", "Kota Palembang", "Kota Padang", "Kota Pontianak", "Kota Banjarmasin", "Kota Balikpapan",
          "Kota Makassar", "Kota Manado", "Kota Mataram", "Kota Kupang", "Kota Ambon", "Kota Jayapura"]
MONTHS = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November",
          "December"]


def province_name(raw: str) -> str:
    """BPS's upper-case province name as a reader writes it: "D I YOGYAKARTA" -> "DI Yogyakarta", "DKI JAKARTA" -> "DKI
    Jakarta", "KEP. BANGKA BELITUNG" -> "Kepulauan Bangka Belitung"."""
    t = str(raw).title().replace("Kep. ", "Kepulauan ")
    return t.replace("D I ", "DI ").replace("Dki ", "DKI ")


def j(name):
    return json.loads((REV / name).read_text())


def main() -> int:
    dark, growth, sky, ds, nyepi, sea = (j(f) for f in ("checks_dark.json", "checks_growth.json", "checks_sky.json",
                                                         "darksky.json", "checks_nyepi.json", "sea_light.json"))
    prov = pd.read_parquet(REV / "dark_province.parquet")
    reg = pd.read_parquet(REV / "dark_regency.parquet")
    dsr = pd.read_parquet(REV / "darksky_regency.parquet")
    names = reg.set_index("xw_code")["name"]

    # people where no light is seen (D-R3), with the survey beside it
    nat = dark["national"]
    prov = prov.assign(electricity_pct=100 - prov["hh_without_electricity_pct"], pln_pct=100 - prov["hh_without_pln_pct"])
    provinces = [{"code": r.province, "name": province_name(r.name), "dark_share": r.dark_share, "dark_people": r.dark_pop,
                  "people": r.pop_used, "households_with_electricity_pct": r.electricity_pct,
                  "households_with_pln_pct": r.pln_pct}
                 for r in prov.sort_values("dark_pop", ascending=False).itertuples()]
    java = prov[prov["province"].isin(JAVA)]
    hl = prov[prov["province"] == HIGHLANDS].iloc[0]
    reg = reg.assign(electricity_pct=100 - reg["hh_without_electricity_pct"])
    lowest = [{"code": r.xw_code, "name": r.name, "households_with_electricity_pct": r.electricity_pct,
               "dark_share": r.dark_share} for r in reg.sort_values("electricity_pct").head(6).itertuples()]
    people_dark = {
        "year": int(dark["made_from"]["light"].split()[-1]),
        "light": dark["made_from"]["light"], "people_source": dark["made_from"]["people"],
        "share": nat["dark_share"], "people": nat["dark_pop"], "people_counted": nat["pop_used"],
        "share_ghs": nat["dark_share_ghs"], "share_hrsl": dark["third_estimate_hrsl_2020"]["dark_share_hrsl"],
        "share_at_0_5nW": nat["dark_share_0.5"], "share_at_1_0nW": nat["dark_share_1.0"],
        "left_out": nat["pop_left_out"],
        "java": {"dark_people": float(java["dark_pop"].sum()), "share_of_all_dark": float(java["dark_pop"].sum() / nat["dark_pop"]),
                 "households_with_electricity_pct_lowest": float(java["electricity_pct"].min())},
        "highlands": {"name": province_name(hl["name"]), "dark_share": float(hl["dark_share"]),
                      "households_with_electricity_pct": float(hl["electricity_pct"]),
                      "households_with_pln_pct": float(hl["pln_pct"])},
        "provinces": provinces, "lowest_electricity": lowest,
        "building_map_holes": dark["building_map_holes"],
    }

    # the nearest dark sky (D-R7): the summary, the cities, and where none is left
    def dest(code):
        return names.get(code) if isinstance(code, str) else None
    cities = []
    for nm in CITIES:
        r = dsr[dsr["name"] == nm]
        if r.empty:
            continue
        r = r.iloc[0]
        cities.append({"name": nm, "sky_mag": r["start_mag"],
                       "milky_way_km": r["milky_way_km"], "milky_way_in": dest(r["milky_way_regency"]),
                       "truly_dark_km": None if pd.isna(r["truly_dark_km"]) else r["truly_dark_km"],
                       "truly_dark_in": dest(r["truly_dark_regency"]),
                       "truly_dark_best_months": json.loads(r["truly_dark_best_months"]) if isinstance(r["truly_dark_best_months"], str) else None})
    none = dsr[dsr["truly_dark_km"].isna()]
    best = Counter()
    for r in dsr[dsr["truly_dark_km"].notna()].itertuples():
        best[json.loads(r.truly_dark_best_months)[0]] += r.pop_2025
    total = sum(best.values())
    clearest = {MONTHS[m - 1]: v / total for m, v in sorted(best.items())}
    darksky = {"summary": ds["summary"], "levels_ratio": ds["levels_ratio"], "cities": cities,
               "no_truly_dark_on_island": {"regencies": len(none), "people": float(none["pop_2025"].sum()),
                                           "names": sorted(none["name"])},
               "clearest_month_by_people": clearest,
               "clearest_month_top": max(clearest, key=clearest.get)}

    # Nyepi (D-R8)
    years = {y: v for y, v in nyepi["years"].items() if v.get("usable")}
    ratios = [v["bali_ratio"] for v in years.values()]
    ctrl = [v[k] for v in years.values() for k in ("Lombok", "East Java coast") if v.get(k) is not None]
    nyepi_out = {"usable_years": nyepi["usable_years"], "bali_ratio_by_year": {y: v["bali_ratio"] for y, v in years.items()},
                 "bali_ratio_min": min(ratios), "bali_ratio_max": max(ratios),
                 "controls_min": min(ctrl), "controls_max": max(ctrl), "picture": nyepi["picture"],
                 # each usable year's two neighbours (None: not clear enough to measure that year), and its pairs of nights
                 "controls_by_year": {y: {"Lombok": v.get("Lombok"), "East Java coast": v.get("East Java coast")}
                                      for y, v in years.items()},
                 "pairs_by_year": {y: v["pairs"] for y, v in years.items()}}

    # light at sea (D-R9)
    by_sea = {s["sea"]: s for s in sea["by_sea"]}
    sea_out = {"lit_sea_km2": sea["lit_sea"]["km2"], "lit_sea_in_eez_km2": sea["lit_sea_in_eez"]["km2"],
               "java_sea_km2": by_sea["Java Sea"]["km2"], "sea_light_vs_all_light": sea["sea_light_vs_all_light"],
               "south_china_sea_share_of_sea_light": by_sea["South China Sea"]["share_of_light"],
               "south_china_sea_in_eez_share": by_sea["South China Sea"]["in_eez_share"]}

    checks = [
        {"id": "C-R1", "what": "people in the dark follow the household survey, regency by regency",
         "pass_mark": "Spearman ρ at least 0.40", "result": dark["checks"]["C-R1"]["rho"],
         "verdict": "pass" if dark["checks"]["C-R1"]["passed"] else "fail"},
        {"id": "C-R2", "what": "the same by province, against homes connected to PLN",
         "pass_mark": "Spearman ρ at least 0.60", "result": dark["checks"]["C-R2"]["rho"],
         "verdict": "pass" if dark["checks"]["C-R2"]["passed"] else "fail"},
        {"id": "C-R3", "what": "the count holds with another population map (GHS-POP)",
         "pass_mark": "within 3.0 percentage points nationally, and regency rankings at ρ 0.80 or more",
         "result": dark["checks"]["C-R3"]["national_pp_apart"], "result_rho": dark["checks"]["C-R3"]["rho"],
         "verdict": "pass" if dark["checks"]["C-R3"]["passed"] else "fail"},
        {"id": "C-R4", "what": "population growth explains which regencies brightened faster",
         "pass_mark": "R² at least 0.25", "result": growth["checks"]["C-R4"]["r2_population"],
         "result_gdp": growth["checks"]["C-R4"]["r2_gdp_beside"],
         "verdict": "pass" if growth["checks"]["C-R4"]["passed"] else "fail"},
        {"id": "C-R5", "what": "the sky map on islands it was not fitted on, against the 2014 atlas",
         "pass_mark": "median error at most 0.25 mag/arcsec², 90th percentile at most 0.60",
         "result": sky["checks"]["C-R5"]["median"], "result_p90": sky["checks"]["C-R5"]["p90"],
         "verdict": "pass" if sky["checks"]["C-R5"]["passed"] else "fail"},
        {"id": "C-R6", "what": "the sky map on the ground: Timau darker than Bosscha, as measured",
         "pass_mark": "at least 1.5 mag/arcsec² darker", "result": sky["checks"]["C-R6"]["timau_minus_bosscha_mag"],
         "verdict": "pass" if sky["checks"]["C-R6"]["passed"] else "fail"},
        {"id": "C-R7", "what": "Bali goes dark on Nyepi while its neighbours do not",
         "pass_mark": "Bali at most 0.20 of its reference nights in every usable year; controls between 0.5 and 2.0",
         "result": max(ratios), "verdict": "pass" if nyepi["passed"] else "fail"},
    ]

    # Two faults fixed after first runs, before any pass mark changed (spec/revamp-2026-10.md, "Corrections" K1 and K2).
    # Each first run's results are kept in data/revamp/ beside the result (run1-misaligned-*, run2-before-k2-*), so the
    # technical page can say what changed and by how much.
    k1, k2 = j("run1-misaligned-checks_sky.json"), j("run2-before-k2-checks_dark.json")
    first_runs = {
        "K1": {"fault": "the atlas grid sat half a cell (about 460 m) north of the light grid",
               "first": {"C-R5": k1["checks"]["C-R5"]["median"], "C-R6": k1["checks"]["C-R6"]["timau_minus_bosscha_mag"]},
               "result": {"C-R5": sky["checks"]["C-R5"]["median"], "C-R6": sky["checks"]["C-R6"]["timau_minus_bosscha_mag"]}},
        "K2": {"fault": "the building map has holes over Aceh and the Bird's Head of Papua",
               "first": {"share": k2["national"]["dark_share"], "people": k2["national"]["dark_pop"]},
               "result": {"share": nat["dark_share"], "people": nat["dark_pop"]}},
    }

    out = {"people_dark": people_dark,
           # median_pct_yr is in true percent a year; the fits (r2) are run on the slopes of the logarithm (median_log_yr),
           # as revamp_growth.py explains. gdp_without_fastest is the fit on GRDP growth with the fastest-brightening
           # regency left out; all_regencies counts every regency, well observed or not.
           "growth": {"window": growth["window"], "regencies": growth["used"], "median_pct_yr": growth["median_pct_yr"],
                      "share_brightening": growth["share_brightening"], "r2": growth["r2"],
                      "units": growth["units"], "median_log_yr": growth["median_log_yr"],
                      "all_regencies": growth["all_regencies"], "fastest": growth["fastest"]},
           "sky": {"people": sky["people_share_at_or_above"], "sites": sky["sites"], "fit_cells": sky["fit"]["cells"],
                   "years": sorted({int(k.split("_")[1]) for k in sky["people_share_at_or_above"]})},
           "darksky": darksky, "nyepi": nyepi_out, "sea": sea_out, "checks": checks, "first_runs": first_runs}
    OUT.write_text(json.dumps(out, indent=1, ensure_ascii=False, default=float) + "\n")
    print(f"[export] wrote {OUT.relative_to(config.CASE_DIR)}: {len(provinces)} provinces, {len(cities)} cities, "
          f"{len(checks)} checks ({sum(c['verdict'] == 'pass' for c in checks)} passed)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
