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
from checks import DECISIONS, REVISIONS, WORDING_REVISION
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


NO_LICENCE = "no licence stated; cited"
SOURCES = [
    {"key": "chirps", "what": "Rainfall: CHIRPS v3, 5-day and daily, final and preliminary; the daily fields split each "
                              "5-day total by ERA5's daily ratios (final) or IMERG Late's (preliminary)",
     "cite": "Funk, C., Peterson, P., Harrison, L. et al. The Climate Hazards Center Infrared Precipitation with "
             "Stations, Version 3. Scientific Data (2026)", "doi": "10.1038/s41597-026-07096-4",
     "data_doi": "10.15780/G2JQ0P", "url": "https://www.chc.ucsb.edu/data/chirps3", "licence": "CC BY 4.0"},
    {"key": "nesea", "what": "Where the paddy is: NESEA-Rice10, the annual paddy map, 10 m",
     "cite": "Han, J. et al. NESEA-Rice10: high-resolution annual paddy rice maps for Northeast and Southeast Asia "
             "from 2017 to 2019. Earth System Science Data (2021)", "doi": "10.5194/essd-13-5969-2021",
     "data_doi": "10.5281/zenodo.5645344", "url": "https://zenodo.org/records/5645344", "licence": "CC BY 4.0"},
    {"key": "s1", "what": "Radar: Sentinel-1 radiometrically terrain-corrected backscatter (sentinel-1-rtc)",
     "cite": "Contains modified Copernicus Sentinel data {S1_YEARS}, processed by Catalyst; Microsoft Planetary Computer",
     "url": "https://planetarycomputer.microsoft.com/dataset/sentinel-1-rtc", "licence": "CC BY 4.0"},
    {"key": "s1a_end", "what": "Sentinel-1A's end of operations (29 June 2026, announced 30 June)",
     "cite": "ESA, 'Time to say goodbye to Sentinel-1A' (2026)",
     "url": "https://www.esa.int/Applications/Observing_the_Earth/Copernicus/Sentinel-1/Time_to_say_goodbye_to_Sentinel-1A",
     "licence": NO_LICENCE},
    {"key": "geoboundaries", "what": "District and province boundaries outside Java: geoBoundaries gbOpen (each "
                                     "layer's licence as geoBoundaries records it, below)",
     "cite": "Runfola, D. et al. geoBoundaries: A global database of political administrative boundaries. PLoS ONE "
             "(2020)", "doi": "10.1371/journal.pone.0231866", "url": "https://www.geoboundaries.org",
     "licence": "per layer; the Thai and Cambodian province layers: © OpenStreetMap contributors (ODbL)"},
    {"key": "java_boundaries", "what": "Java's regencies and cities: HDX COD-AB Indonesia administrative boundaries "
                                       "(OCHA; source BPS), 2020-04-08, simplified for the web",
     "url": "https://data.humdata.org/dataset/cod-ab-idn", "licence": "CC BY-IGO"},
    {"key": "naturalearth", "what": "Land outlines on the maps: Natural Earth, 1:10m land",
     "url": "https://www.naturalearthdata.com/downloads/10m-physical-vectors/10m-land/", "licence": "public domain"},
    {"key": "enso", "what": "The Pacific: NOAA CPC relative ONI (RONI, the official index since February 2026), the "
                            "classic ONI, and the weekly Niño 3.4 anomaly (traditional, 1991-2020 base)",
     "url": "https://www.cpc.ncep.noaa.gov/data/indices/RONI.ascii.txt",
     "url2": "https://www.cpc.ncep.noaa.gov/data/indices/oni.ascii.txt",
     "url3": "https://www.cpc.ncep.noaa.gov/data/indices/wksst9120.for", "licence": "US government work, public domain"},
    {"key": "oae", "what": "Thailand: Office of Agricultural Economics, monthly planted area of major rice by province",
     "url": "https://catalog.oae.go.th/dataset/wet_rice_plant_month", "licence": "CC BY-NC (the catalogue's licence "
     "field); this page shows derived statistics only"},
    {"key": "psa", "what": "Philippines: PSA OpenSTAT, palay area harvested by province and quarter (table 0022E4EAHC0)",
     "url": "https://openstat.psa.gov.ph/PXWeb/pxweb/en/DB/DB__2E__CS/0022E4EAHC0.px/",
     "licence": NO_LICENCE + "; only what the check needs is shown"},
    {"key": "nso", "what": "Viet Nam: NSO PX-Web, rice planted area by province and season (tables E06.16, E06.19, "
                           "E06.22)", "url": "https://pxweb.nso.gov.vn/pxweb/en/",
     "licence": NO_LICENCE + "; only what the check needs is shown"},
    {"key": "angiang", "what": "Viet Nam: the An Giang provincial statistics office's monthly socio-economic reports "
                              "(Kiên Giang's before July 2025); each report used is listed on the article",
     "url": "https://ctk.angiang.gov.vn", "licence": NO_LICENCE + "; only the figures the checks use are shown"},
    {"key": "bps", "what": "Indonesia: BPS area sample survey (KSA), monthly harvested area by regency, West Java "
                           "(var 935, domain 3200)", "url": "https://jabar.bps.go.id",
     "licence": "BPS terms of use; cited"},
    {"key": "camstat", "what": "Cambodia: CamStat paddy statistics by province (loaded; no check uses them)",
     "url": "https://nsiws-stable-camstat-live.officialstatistics.org", "licence": NO_LICENCE + "; not shown"},
    {"key": "pagasa", "what": "PAGASA: amended criteria for the onset of the rainy season, with its 1961-2018 onset "
                              "table (22 May 2019), and its yearly declarations",
     "url": "https://pubfiles.pagasa.dost.gov.ph/climps/climateforum/amended_criteria_onset.pdf", "licence": NO_LICENCE},
    {"key": "tmd", "what": "Thai Meteorological Department: announcements of the start of the rainy season",
     "url": "https://www.tmd.go.th", "licence": NO_LICENCE},
    {"key": "srhmc", "what": "Southern Regional Hydro-Meteorological Center (Viet Nam): statements that Nam Bộ has "
                             "entered the rainy season, as quoted by the press", "url": "https://tuoitre.vn",
     "licence": NO_LICENCE},
    {"key": "bmkg", "what": "BMKG: the onset rule (Buletin Prediksi Musim Hujan 2025/2026)",
     "url": "https://staklim-sumsel.bmkg.go.id/wp-content/uploads/2023/09/Buletin-PMH-2025-2026.pdf",
     "licence": NO_LICENCE},
    {"key": "moron", "what": "TMD's station-level wet spell, as reported by Moron et al., International Journal of "
                             "Climatology (2025)", "doi": "10.1002/joc.8884", "licence": NO_LICENCE},
    {"key": "cnn", "what": "The cropping-intensity model and its preprocessing: openstudy.id's rice-security case",
     "url": "https://openstudy.id/rice/article/", "licence": "the case's own"},
    {"key": "openrice", "what": "The model's training labels: Open-SEA-Rice-10 (cropping intensity, 10 m, 2021)",
     "data_doi": "10.5281/zenodo.14627003", "url": "https://zenodo.org/records/14627003", "licence": "CC BY 4.0"},
]
KIND_LABEL = {"table_period_start": "table period", "declared_on": "declaration day",
              "period_start": "period named in a statement", "declared_start": "declared start",
              "summary_start": "monthly or annual summary", "advance_announcement": "advance announcement",
              "forecast": "forecast (not counted)", "statement": "statement (not counted)"}
SCOPE_TEXT = ("The Thai Central Plain here is the lower Chao Phraya plain, from Nakhon Sawan to the Gulf. The more "
              "rain-fed upper plain (Phichit, Phitsanulok, Kamphaeng Phet, Sukhothai) and the Mae Klong and Bang "
              "Pakong basins are not included.")
# Record texts shown on the pages are cleaned of file names and internal labels; registered texts that are
# quoted get the edit in [brackets].
SANITISE = [
    (r"\s*\(also el-nino-rice config\.ONSET_RULE\)", ""),
    (r"el-nino-rice's data/onset\.parquet", "the El Niño case's Java onset table"),
    (r"in coverage\.json", "in [the data-coverage record]"),
    (r"coverage\.json", "[the data-coverage record]"),
    (r"data/unit_summary\.parquet", "the case's list of units"),
    (r"\s*\(vn_sown\.py\)", ""),
    (r"vn_sown\.py", "the transcription"),
    (r"rice-security's dl_karawang_fold\.pt", "the rice-security case's model (the version trained without Karawang)"),
    (r"\(backscatter\.normalise_incidence, resample, smooth; core's STEP0/STEP1 and int16 rounding\)",
     "(its orbit normalisation, resampling to six-day steps, smoothing and rounding)"),
    (r"numpy\.random\.default_rng\(20260925\)\.permutation drawn in sequence",
     "a random permutation with seed 20260925, drawn in sequence"),
    (r"\(numpy\.random\.default_rng\(20260925\)\.permutation of the pixels\)",
     "(a random permutation of the pixels, seed 20260925)"),
    (r"scipy\.stats\.spearmanr", "Spearman's rank correlation"),
    (r"the phase-A report", "the data-coverage report"),
    (r", from a reviewer of the el-nino-rice case", ""),
    (r"\(RADAR_DETECTOR\)", "[the detector set out above]"),
    (r"RADAR_DETECTOR", "[the detector set out above]"),
    (r"\s*\(CROP_LAG_DAYS\)", ""),
    (r"El Nino", "El Niño"),
]


def sanitise(x):
    if isinstance(x, str):
        for pat, rep in SANITISE:
            x = re.sub(pat, rep, x)
        return x
    if isinstance(x, list):
        return [sanitise(v) for v in x]
    if isinstance(x, dict):
        return {k: sanitise(v) for k, v in x.items()}
    return x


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
        lay = (u.get(r) or {}).get("layers", {}).get("unit", {})
        par = (u.get(r) or {}).get("layers", {}).get("parent", {}) or {}
        v = dict(v)
        if r == "java":
            v.update(unit_layer=lay.get("layer"), unit_source=lay.get("boundarySource"),
                     unit_licence=lay.get("boundaryLicense"), unit_year=lay.get("boundaryYearRepresented"),
                     unit_url=lay.get("url"))
        pl = v.get("parent_licence")
        if pl and "Open Database License" in pl:
            v["parent_licence"] = pl + "; © OpenStreetMap contributors"
        out[r] = {**{k: v.get(k) for k in ("name", "country", "units", "paddy_weighted", "area_fallback",
                                            "mapped_paddy_ha", "unit_layer", "unit_licence", "unit_source",
                                            "unit_year", "parent_licence", "flags", "unit_url")},
                  "unit_word": wording.UNIT_WORDS[r][0], "unit_words": wording.UNIT_WORDS[r][1],
                  "rule_basis": wording.RULE_BASIS[COUNTRY_RULE.get(r) or "bmkg"],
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


# The bins the rule-behaviour diagnostic uses (checks.daily_variant), restated for the pages and checked
# against that function's source, so the words on the page cannot drift from the computation.
BEHAVIOUR_BINS = {"wet_mm": 1.0, "light_mm": [10, 25], "heavy_mm": [25, 50]}


def behaviour_bins() -> dict:
    import inspect

    import checks

    src = inspect.getsource(checks.daily_variant)
    for frag in ("blk >= 1.0", "tot >= 10) & (tot < 25)", "tot >= 25) & (tot < 50)"):
        assert frag in src, f"rule-behaviour bins changed: {frag!r} not in checks.daily_variant"
    return {**BEHAVIOUR_BINS, "pagasa_window": list(RULES["pagasa"]["params"]["search"])}


def report_links() -> list:
    """Each An Giang / Kien Giang report the checks use: number, month, link."""
    sown = jl(DATA / "official" / "vnm_sown.json") or {}
    vr = (jl(DATA / "official" / "vn_reports.json") or {}).get("an_giang", {}).get("reports", [])
    files = {r["id"]: r.get("file") for r in vr}
    return [{"id": k, "province": v["province"], "month": v["month"], "number": v["number"],
             "url": files.get(k)} for k, v in sorted(sown.get("reports", {}).items(), key=lambda kv: kv[1]["month"])]


def agency_rows() -> list:
    rows = (jl(DATA / "agency" / "agency_dates.json") or {}).get("rows", [])
    for r in rows:
        r["kind_label"] = KIND_LABEL.get(r.get("kind"), r.get("kind"))
        r["sources"] = [x.strip() for x in str(r.get("source_url") or "").split(" ; ") if x.strip()]
        r["declared"] = str(r.get("declared"))[:10]
    return rows


def main() -> None:
    WEB.mkdir(parents=True, exist_ok=True)
    stats = jl(DATA / "stats.json")
    if stats is None:
        raise SystemExit("no data/stats.json: run `make validate` first")
    recs = {g["id"]: jl(DATA / f"check_{g['id']}.json") for g in GATES}
    gates = [gate_view(g, recs.get(g["id"])) for g in stats["gates"]]
    fz = stats["freeze"]
    freezes = jl(DATA / "freeze.json")
    mon = jl(DATA / "monitor.json")
    labels = wording.FREEZE_LABELS
    live_recs = {k: v for k, v in recs.items() if v}
    checks = sanitise({
        "freeze": {**{k: v for k, v in fz.items() if k != "note"}, "short": short(fz["digest"]),
                   "history": [{"frozen": f["frozen"], "digest": short(f["digest"]),
                                "label": labels[i] if i < len(labels) else "re-frozen",
                                "n_code": f.get("n_code"), "n_inputs": f.get("n_inputs")} for i, f in enumerate(freezes)]},
        "registered": stats["registered"], "tally": wording.tally(stats["gates"]), "lead": wording.lead(stats["gates"]),
        "answer": wording.answer(live_recs, mon), "answer_card": wording.answer_card(live_recs, mon),
        "answer_parts": {"season": wording.season_sentences(mon),
                         "enso": wording.enso_sentences(live_recs.get("G-R2") or {}),
                         "planting": wording.planting_sentences(live_recs)},
        "question": wording.QUESTION,
        "outcome_words": wording.OUTCOME_WORDS, "status_words": wording.STATUS_WORDS,
        "status_note": wording.STATUS_NOTE, "plain_outcome_note": wording.PLAIN_OUTCOME_NOTE,
        "bug_fix_line": wording.BUG_FIX_LINE, "gates": gates,
        "enso_thresholds": {"warm": wording.ENSO_WARM, "cool": wording.ENSO_COOL},
        "wording_revision": WORDING_REVISION,
        "decisions": [{"date": d["date"], "applies": d["applies"], "text": d["text"],
                       "added_after_results": bool(d.get("added_after_results"))} for d in DECISIONS],
        "revisions": [{"title": v["title"], "date": v["date"], "change": v["change"], "affects": v["affects_text"],
                       "unaffected": v["unaffected"]} for v in REVISIONS],
        "disclosed": list(DISCLOSED),
    })
    (WEB / "checks.json").write_text(json.dumps(checks, indent=1, ensure_ascii=False))

    cov = jl(DATA / "coverage.json")
    years = (mon.get("radar_platforms") or {}).get("years") or [None, None]
    sources = [dict(x, cite=x["cite"].replace("{S1_YEARS}", f"{years[0]}–{years[1]}")) if "cite" in x else x
               for x in SOURCES]
    summary = sanitise({
        "question": wording.QUESTION,
        "author": "Analysis: Taufik Adi Nugraha (openstudy.id)",
        "regions": units_view(), "order": ["java", "mekong", "thai_central", "central_luzon", "tonle_sap"],
        "rules": {k: {kk: v.get(kk) for kk in ("country", "agency", "rule", "wording", "source", "dropped", "variants",
                                               "cells", "confidence", "note", "timestep")} for k, v in RULES.items()},
        "country_rule": COUNTRY_RULE, "rule_basis": wording.RULE_BASIS, "agency_short": wording.AGENCY_SHORT,
        "unit_words": {k: list(v) for k, v in wording.UNIT_WORDS.items()},
        "common_definitions": block("# Common definitions", "# Radar planting detector"),
        "detector_text": block("# Radar planting detector", "RADAR_DETECTOR = {"),
        "detector": RADAR_DETECTOR, "crop_lag_days": CROP_LAG_DAYS, "s1a_end": S1A_END,
        "pilots": {k: {"name": v["name"], "centre": v["centre"]} for k, v in PILOTS.items()},
        "nesea_year": NESEA["year"], "pilot_window_km": 2 * PILOT_HALF_M / 1000, "pilot_res_m": PILOT_RES_M,
        "pilot_start": PILOT_START, "pilot_start_an_giang": radar_start("an_giang"),
        "scope_text": SCOPE_TEXT,
        "vn_merger": {**VN_MERGER, "new_from_old": {k: list(v) for k, v in VN_MERGER["new_from_old"].items()}},
        "luzon_provinces": list(LUZON_PROVINCES), "disclosed": list(DISCLOSED),
        "coverage": {"rain": {r: {"pentad_years": v.get("pentad_final", {}).get("years"),
                                  "last_final_pentad": v.get("pentad_final", {}).get("last_final"),
                                  "daily_years": (v.get("daily_final") or {}).get("years")}
                              for r, v in cov["rain"].items()},
                     "radar": cov["radar"], "official": cov["official"], "gaps": cov["gaps"], "built": cov["built"]},
        "sown_notes": (jl(DATA / "official" / "vnm_sown.json") or {}).get("notes"),
        "reports": report_links(),
        "agency": {**(jl(DATA / "agency" / "agency_dates.json") or {}), "rows": agency_rows()},
        "kind_labels": KIND_LABEL, "behaviour_bins": behaviour_bins(),
        "sources": sources, "published": mon.get("built", "")[:10],
        "registered_rules": [{"id": g["id"], "name": g["name"], "rule": g["rule"], "threshold": g["threshold"]}
                             for g in GATES],
    })
    (WEB / "summary.json").write_text(json.dumps(summary, indent=1, ensure_ascii=False, default=str))
    (WEB / "monitor.json").write_text(json.dumps(mon, indent=1, ensure_ascii=False))
    c = calls()
    jv = mon.get("java") or {}
    (WEB / "first_calls.json").write_text(json.dumps({"calls": c, "n": len(c), "log_commit": jv.get("log_commit"),
                                                      "log_sha256": jv.get("log_sha256"), "as_of": jv.get("run")},
                                                     indent=1, ensure_ascii=False))
    src = DATA / "live" / "first_calls.csv"
    if src.exists():
        shutil.copy(src, WEB / "first_calls.csv")
        PUB.mkdir(parents=True, exist_ok=True)
        shutil.copy(src, PUB / "first_calls.csv")
    left = sorted(set(re.findall(r"[\w/-]+\.(?:py|parquet|pt|npz)\b|phase[- ]A|\bV[123]\b",
                                 json.dumps([checks, summary], ensure_ascii=False))))
    print(f"  exported checks ({len(gates)}), summary, monitor, {len(c)} first calls -> {WEB.relative_to(ROOT)}")
    if left:
        print(f"  note: internal names still in the records: {left}")


if __name__ == "__main__":
    main()
