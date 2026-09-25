"""View models for the three pages, laid out from the checked records (a page exporter; judges nothing).

Reads data/stats.json (validate.py, freeze-verified), the check records, data/monitor.json, the
live log and the phase-A records, and writes web/src/data/*.json plus a copy of the live log.
Every figure a page shows comes from here. The words for outcomes, the tally and the lead
sentence come from wording.py, which is frozen with the analysis code; nothing here decides or
words a result. Left out of the freeze on purpose (freeze.PAGE_EXPORTERS).
"""

from __future__ import annotations

import csv
import json
import re
import shutil

import pandas as pd

import wording
from checks import DECISIONS, REVISIONS
from config import (COUNTRY_RULE, DATA, DISCLOSED, GATES, LUZON_PROVINCES, RADAR_DETECTOR, REGIONS, ROOT, SEARCH_WINDOW,
                    VN_MERGER, CROP_LAG_DAYS, PILOTS, S1A_END, PILOT_HALF_M, PILOT_RES_M, PILOT_START, NESEA)
from onset_rules import RULES

WEB = ROOT / "web" / "src" / "data"
PUB = ROOT / "web" / "public" / "data"
CFG = (ROOT / "pipeline" / "config.py").read_text()


def jl(p):
    return json.loads(p.read_text()) if p.exists() else None


def block(start: str, stop: str) -> str:
    """A comment paragraph of config.py, as written (the registered text, not retyped)."""
    lines = CFG[CFG.index(start):CFG.index(stop)].splitlines()
    return " ".join(ln.lstrip("# ").strip() for ln in lines if ln.strip().startswith("#")).strip()


def short(d: str) -> str:
    return d[:12]


SOURCES = [
    {"key": "chirps", "what": "Rainfall: CHIRPS v3, 5-day and daily, final and preliminary",
     "cite": "Funk, C., Peterson, P., Harrison, L. et al. The Climate Hazards Center Infrared Precipitation with "
             "Stations, Version 3. Scientific Data (2026)", "doi": "10.1038/s41597-026-07096-4",
     "data_doi": "10.15780/G2JQ0P", "url": "https://www.chc.ucsb.edu/data/chirps3", "licence": "CC BY 4.0"},
    {"key": "nesea", "what": "Where the paddy is: NESEA-Rice10, the 2019 annual map, 10 m",
     "cite": "Han, J. et al. NESEA-Rice10: high-resolution annual paddy rice maps for Northeast and Southeast Asia "
             "from 2017 to 2019. Earth System Science Data (2021)", "doi": "10.5194/essd-13-5969-2021",
     "data_doi": "10.5281/zenodo.5645344", "url": "https://zenodo.org/records/5645344", "licence": "CC BY 4.0"},
    {"key": "s1", "what": "Radar: Sentinel-1 radiometrically terrain-corrected backscatter (sentinel-1-rtc)",
     "cite": "Copernicus Sentinel data, processed by Catalyst; Microsoft Planetary Computer",
     "url": "https://planetarycomputer.microsoft.com/dataset/sentinel-1-rtc", "licence": "CC BY 4.0"},
    {"key": "geoboundaries", "what": "District and province boundaries: geoBoundaries gbOpen (each layer's licence "
                                     "as geoBoundaries records it, below)",
     "cite": "Runfola, D. et al. geoBoundaries: A global database of political administrative boundaries. PLoS ONE "
             "(2020)", "doi": "10.1371/journal.pone.0231866", "url": "https://www.geoboundaries.org",
     "licence": "per layer"},
    {"key": "enso", "what": "The Pacific: NOAA CPC relative ONI (RONI, the official index since February 2026) and "
                            "the classic ONI", "url": "https://www.cpc.ncep.noaa.gov/data/indices/RONI.ascii.txt",
     "url2": "https://www.cpc.ncep.noaa.gov/data/indices/oni.ascii.txt", "licence": "US government work, public domain"},
    {"key": "oae", "what": "Thailand: Office of Agricultural Economics, monthly planted area of major rice by province",
     "url": "https://catalog.oae.go.th/dataset/wet_rice_plant_month", "licence": "CC BY-NC (the catalogue's licence "
     "field); this page shows derived statistics only"},
    {"key": "psa", "what": "Philippines: PSA OpenSTAT, palay area harvested by province and quarter",
     "url": "https://openstat.psa.gov.ph/PXWeb/pxweb/en/DB/DB__2E__CS/0022E4EAHC0.px/", "licence": "none stated; "
     "cited, and only what the check needs is shown"},
    {"key": "nso", "what": "Viet Nam: General Statistics Office / NSO PX-Web, rice planted area by province and season",
     "url": "https://pxweb.nso.gov.vn/pxweb/en/", "licence": "none stated; cited, and only what the check needs is shown"},
    {"key": "angiang", "what": "Viet Nam: An Giang provincial statistics office, monthly socio-economic reports "
                              "(Kien Giang's before July 2025)", "url": "https://ctk.angiang.gov.vn",
     "licence": "none stated; cited, and only the figures the checks use are shown"},
    {"key": "bps", "what": "Indonesia: BPS area sample survey (KSA), monthly harvested area by regency",
     "url": "https://www.bps.go.id", "licence": "BPS terms of use; cited"},
    {"key": "camstat", "what": "Cambodia: CamStat paddy statistics by province (loaded; no check uses them)",
     "url": "https://nsiws-stable-camstat-live.officialstatistics.org", "licence": "none stated; not shown"},
    {"key": "pagasa", "what": "PAGASA: amended criteria for the onset of the rainy season, with its 1961-2018 onset "
                              "table (22 May 2019), and its yearly declarations",
     "url": "https://pubfiles.pagasa.dost.gov.ph/climps/climateforum/amended_criteria_onset.pdf", "licence": "cited"},
    {"key": "tmd", "what": "Thai Meteorological Department: announcements of the start of the rainy season",
     "url": "https://www.tmd.go.th", "licence": "cited"},
    {"key": "srhmc", "what": "Southern Regional Hydro-Meteorological Station (Viet Nam): declarations that Nam Bo has "
                             "entered the rainy season, as quoted by the press", "url": "https://tuoitre.vn",
     "licence": "cited"},
    {"key": "bmkg", "what": "BMKG: the onset rule (Buletin Prediksi Musim Hujan 2025/2026)",
     "url": "https://staklim-sumsel.bmkg.go.id/wp-content/uploads/2023/09/Buletin-PMH-2025-2026.pdf", "licence": "cited"},
    {"key": "moron", "what": "TMD's station-level wet spell, as reported by Moron et al., International Journal of "
                             "Climatology (2025)", "doi": "10.1002/joc.8884", "licence": "cited"},
    {"key": "cnn", "what": "The cropping-intensity CNN and its preprocessing: openstudy.id's rice-security case",
     "url": "https://openstudy.id/rice/article/", "licence": "the case's own"},
]


def radar_start(pilot: str) -> str:
    from radar import START

    return START.get(pilot, PILOT_START)


def gate_view(g: dict, rec: dict | None) -> dict:
    out = {**g, "plain": wording.PLAIN[g["id"]], "label": wording.label(g["outcome"]),
           "gloss": wording.OUTCOME_WORDS[g["outcome"]]["gloss"]}
    if rec:
        drop = {"rule", "threshold", "name", "id", "outcome", "status"}
        out["detail"] = {k: v for k, v in rec.items() if k not in drop}
    return out


def units_view() -> dict:
    u = jl(DATA / "units.json")
    cov = jl(DATA / "coverage.json")["units"]
    out = {}
    for r, v in cov.items():
        out[r] = {**{k: v.get(k) for k in ("name", "country", "units", "paddy_weighted", "area_fallback",
                                            "mapped_paddy_ha", "unit_layer", "unit_licence", "unit_source",
                                            "unit_year", "parent_licence", "flags")},
                  "provinces": v.get("provinces"), "n_provinces": len(v.get("provinces") or {}),
                  "rule": COUNTRY_RULE.get(r), "hemisphere": REGIONS[r]["hemisphere"],
                  "search": SEARCH_WINDOW[REGIONS[r]["hemisphere"]]}
    return out


def calls() -> list:
    f = DATA / "live" / "first_calls.csv"
    if not f.exists():
        return []
    with open(f) as fh:
        return list(csv.DictReader(fh))


def main() -> None:
    WEB.mkdir(parents=True, exist_ok=True)
    stats = jl(DATA / "stats.json")
    if stats is None:
        raise SystemExit("no data/stats.json: run `make validate` first")
    recs = {g["id"]: jl(DATA / f"check_{g['id']}.json") for g in GATES}
    gates = [gate_view(g, recs.get(g["id"])) for g in stats["gates"]]
    fz = stats["freeze"]
    freezes = jl(DATA / "freeze.json")
    checks = {
        "freeze": {**fz, "short": short(fz["digest"]),
                   "history": [{"frozen": f["frozen"], "digest": short(f["digest"]), "note": f.get("note"),
                                "n_code": f.get("n_code"), "n_inputs": f.get("n_inputs")} for f in freezes]},
        "registered": stats["registered"], "tally": wording.tally(stats["gates"]), "lead": wording.lead(stats["gates"]),
        "answer": wording.answer({k: v for k, v in recs.items() if v}), "question": "When do the rains start for "
        "Southeast Asia's rice, and does planting follow?",
        "outcome_words": wording.OUTCOME_WORDS, "status_words": wording.STATUS_WORDS,
        "status_note": wording.STATUS_NOTE, "gates": gates, "decisions": DECISIONS, "revisions": REVISIONS,
        "disclosed": list(DISCLOSED),
    }
    (WEB / "checks.json").write_text(json.dumps(checks, indent=1, ensure_ascii=False))

    cov = jl(DATA / "coverage.json")
    summary = {
        "question": "When do the rains start for Southeast Asia's rice, and does planting follow?",
        "author": "Analysis: Taufik Adi Nugraha (openstudy.id)",
        "regions": units_view(), "order": ["java", "mekong", "thai_central", "central_luzon", "tonle_sap"],
        "rules": {k: {kk: v.get(kk) for kk in ("country", "agency", "rule", "wording", "source", "dropped", "variants",
                                               "cells", "confidence", "note", "timestep")} for k, v in RULES.items()},
        "country_rule": COUNTRY_RULE,
        "common_definitions": block("# Common definitions", "# Radar planting detector"),
        "detector_text": block("# Radar planting detector", "RADAR_DETECTOR = {"),
        "detector": RADAR_DETECTOR, "crop_lag_days": CROP_LAG_DAYS, "s1a_end": S1A_END,
        "pilots": {k: {"name": v["name"], "centre": v["centre"]} for k, v in PILOTS.items()},
        "nesea_year": NESEA["year"], "pilot_window_km": 2 * PILOT_HALF_M / 1000, "pilot_res_m": PILOT_RES_M, "pilot_start": PILOT_START,
        "pilot_start_an_giang": radar_start("an_giang"),
        "scope_decision": block("# Scope decision", "# Common definitions"),
        "thai_scope_v1": block('        # v1: the lower Chao Phraya plain', '        "provinces": ("Nakhon Sawan'),
        "vn_merger": {**VN_MERGER, "new_from_old": {k: list(v) for k, v in VN_MERGER["new_from_old"].items()}},
        "luzon_provinces": list(LUZON_PROVINCES), "disclosed": list(DISCLOSED),
        "coverage": {"rain": {r: {"pentad_years": v.get("pentad_final", {}).get("years"),
                                  "last_final_pentad": v.get("pentad_final", {}).get("last_final"),
                                  "daily_years": (v.get("daily_final") or {}).get("years")}
                              for r, v in cov["rain"].items()},
                     "radar": cov["radar"], "official": cov["official"], "gaps": cov["gaps"], "built": cov["built"]},
        "sown_notes": (jl(DATA / "official" / "vnm_sown.json") or {}).get("notes"),
        "agency": jl(DATA / "agency" / "agency_dates.json"),
        "sources": SOURCES,
        "registered_rules": [{"id": g["id"], "name": g["name"], "rule": g["rule"], "threshold": g["threshold"]}
                             for g in GATES],
    }
    (WEB / "summary.json").write_text(json.dumps(summary, indent=1, ensure_ascii=False, default=str))

    mon = jl(DATA / "monitor.json")
    (WEB / "monitor.json").write_text(json.dumps(mon, indent=1, ensure_ascii=False))
    c = calls()
    (WEB / "first_calls.json").write_text(json.dumps({"calls": c, "n": len(c),
                                                      "log": "data/live/first_calls.csv",
                                                      "branch": "live/riceasean"}, indent=1, ensure_ascii=False))
    src = DATA / "live" / "first_calls.csv"
    if src.exists():
        shutil.copy(src, WEB / "first_calls.csv")
        PUB.mkdir(parents=True, exist_ok=True)
        shutil.copy(src, PUB / "first_calls.csv")
    print(f"  exported checks ({len(gates)}), summary, monitor, {len(c)} first calls -> {WEB.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
