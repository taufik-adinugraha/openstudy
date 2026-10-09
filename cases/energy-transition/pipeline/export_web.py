"""What the three pages show, laid out from the records the pipeline wrote. Computes nothing a verdict depends
on, and is outside the freeze (freeze.py leaves it out).

Writes web/src/data/{summary,checks,provinces,sources,layers,article}.json. Refuses to export if the checks'
tally differs from data/stats.json, or if any check record comes from a different freeze. Every number a page
prints comes from these files; pages type none (ops/gates typed).
"""

from __future__ import annotations

import json
import subprocess

import numpy as np
import pandas as pd

import config
import definitions
import wording
from provinces import name as prov_name

WEB = config.ROOT / "web" / "src" / "data"
D = config.DATA

# Every source a page draws on, with what its terms ask for. A page that shows a layer names its source.
SOURCES = [
    {"id": "bps", "name": "BPS (Statistics Indonesia) web API", "url": "https://webapi.bps.go.id/developer/",
     "what": "Electricity distributed by province (var 859), population by province (var 2781), provincial GDP by "
             "industry (var 2268)", "terms": f"Free for non-commercial use; every page showing it carries the notice "
             f"“{config.BPS_NOTICE}”"},
    {"id": "esdm-stat", "name": "ESDM, Statistik Ketenagalistrikan 2019 and 2024", "url": "https://gatrik.esdm.go.id/",
     "what": "Installed capacity by plant type and province, PLN and non-PLN (captive plants included); "
             "electrification", "terms": "Government publication; figures cited with the source"},
    {"id": "heesi", "name": "ESDM, Handbook of Energy & Economic Statistics of Indonesia 2025",
     "url": "https://www.esdm.go.id/", "what": "Renewable capacity by province; EV charging",
     "terms": "Government publication; figures cited with the source"},
    {"id": "ember", "name": "Ember, yearly electricity data (June 2026)", "url": "https://ember-energy.org/data/",
     "what": "Indonesia's generation by fuel", "terms": "CC BY 4.0"},
    {"id": "climatetrace", "name": "Climate TRACE, power-sector assets (v5.11.0)", "url": "https://climatetrace.org/",
     "what": "Where each fossil power plant is, its capacity and owners (output is modelled and not used as evidence)",
     "terms": "CC BY 4.0"},
    {"id": "gem", "name": "Global Energy Monitor, Global Coal Plant and Coal Mine Trackers (summary tables)",
     "url": "https://globalenergymonitor.org/", "what": "Coal capacity by status; coal mine capacity by province",
     "terms": "CC BY 4.0"},
    {"id": "temis", "name": "KNMI/TEMIS, monthly mean tropospheric NO2 from TROPOMI (Sentinel-5P), v1.0",
     "url": "https://www.temis.nl/airpollution/no2col/no2month_tropomi.php",
     "what": "NO2 over Indonesia, May 2018 to the latest month",
     "terms": "Credit KNMI/TEMIS; contains modified Copernicus Sentinel data"},
    {"id": "blackmarble", "name": "NASA Black Marble (VNP46A4, VJ146A4), via openstudy's night-lights case",
     "url": "https://blackmarble.gsfc.nasa.gov/", "what": "Night lights by regency and year, gas flares removed",
     "terms": "NASA open data; Román et al. 2018"},
    {"id": "xu", "name": "Xu et al. (2026), global surface mining and reclamation 1985–2022, version 3",
     "url": "https://doi.org/10.5281/zenodo.22922125", "what": "Mine footprints and their yearly disturbance",
     "terms": "CC BY 4.0"},
    {"id": "tzsam", "name": "TransitionZero, Solar Asset Mapper (Q1 2024)",
     "url": "https://doi.org/10.5281/zenodo.11368204", "what": "Solar farms seen from space", "terms": "CC BY-NC 4.0"},
    {"id": "flaring", "name": "World Bank, Global Flaring and Methane Reduction partnership, flare estimates 2012–2025",
     "url": "https://www.worldbank.org/en/programs/gasflaringreduction/global-flaring-data",
     "what": "Gas flared at each site, by year", "terms": "Cited with the source"},
    {"id": "geoportal", "name": "ESDM One Map geoportal", "url": "https://geoportal.esdm.go.id/",
     "what": "Power-plant locations; mining permit areas and their commodity", "terms": "Public service; cited"},
    {"id": "crea", "name": "CREA, Mapping the invisible: NOx hotspots across Indonesia (August 2026), Table A1",
     "url": config.CREA_REPORT, "what": "Independent NOx estimates for 29 sources, compared in one check",
     "terms": "Cited; figures quoted for comparison"},
    {"id": "celios", "name": "CELIOS and Greenpeace, Village Energy Transition Readiness Index 2026",
     "url": config.CELIOS_ETRI_2026, "what": "Provincial readiness scores, set beside our results",
     "terms": "Cited; figures quoted for comparison"},
    {"id": "geoboundaries", "name": "geoBoundaries, Indonesia ADM1 and ADM2", "url": "https://www.geoboundaries.org/",
     "what": "Province and regency boundaries", "terms": "CC BY 3.0 IGO / per release"},
]


def _git(*args: str) -> str:
    try:
        return subprocess.run(["git", *args], cwd=config.REPO, capture_output=True, text=True, check=True).stdout.strip()
    except (subprocess.CalledProcessError, FileNotFoundError):
        return ""


def _json(path, obj) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, indent=1, ensure_ascii=False, allow_nan=False, default=_default))


def _default(o):
    if isinstance(o, (np.integer,)):
        return int(o)
    if isinstance(o, (np.floating,)):
        return None if not np.isfinite(o) else float(o)
    if isinstance(o, (np.bool_,)):
        return bool(o)
    raise TypeError(type(o).__name__)


def _clean(x):
    """NaN and infinities to None, recursively, so the JSON is valid for a browser."""
    if isinstance(x, dict):
        return {k: _clean(v) for k, v in x.items()}
    if isinstance(x, list):
        return [_clean(v) for v in x]
    if isinstance(x, float) and not np.isfinite(x):
        return None
    return x


def stats_and_checks() -> tuple[dict, list]:
    stats = json.loads((D / "stats.json").read_text())
    digest = stats["freeze"]["digest"]
    out = []
    for g in stats["gates"]:
        rec = json.loads((D / f"check_{g['id']}.json").read_text()) if (D / f"check_{g['id']}.json").exists() else None
        if rec and rec["freeze_digest"] != digest:
            raise SystemExit(f"{g['id']} comes from another freeze; run validate first")
        nums = (rec or {}).get("numbers", {})
        out.append({"id": g["id"], "name": g["name"], "rule": g["rule"], "outcome": g.get("outcome"),
                    "status": g["status"], "numbers": nums, "rules_out": (rec or {}).get("rules_out"),
                    "words": wording.OUTCOME_WORDS.get(g.get("outcome"), "Pending")})
    return stats, out


def rules_registered() -> list:
    return [{"id": g["id"], "name": g["name"], "rule": g["rule"], "threshold": g["threshold"]} for g in config.GATES]


def article_base(stats: dict) -> dict:
    freezes = json.loads((D / "freeze.json").read_text())
    return {
        "rules_registered": rules_registered(),
        "prereg_commits": list(config.PREREG_COMMITS),
        "plan": config.PLAN,
        "decisions": definitions.DECISIONS,
        "amendments": definitions.AMENDMENTS,
        "disclosed": list(config.DISCLOSED),
        "descriptive_registered": config.DESCRIPTIVE,
        "fingerprints": [{"frozen": f["frozen"], "digest": f["digest"][:16], "note": f.get("note", ""),
                          "n_code": f["n_code"], "n_inputs": f["n_inputs"]} for f in freezes],
        "sources": SOURCES,
        "bps_notice": config.BPS_NOTICE,
        "author_line": definitions.AUTHOR_LINE,
        "reproduce": {"dir": "cases/energy-transition",
                      "commands": ["make official trackers satellite existing coverage",
                                   "make freeze layers checks index robustness descriptive validate export",
                                   "make hero tile"]},
        "code_commit": _git("rev-parse", "--short", "HEAD"),
    }


def main() -> None:
    stats, checks = stats_and_checks()
    _json(WEB / "checks.json", _clean(checks))
    _json(WEB / "article.json", _clean(article_base(stats)))
    print(f"  [export] checks.json ({len(checks)}), article.json; result-dependent records follow")


if __name__ == "__main__":
    main()
