"""Lay the published records out for the three pages: web/src/data/*.json.

Reads only what the frozen pipeline wrote (data/stats.json, data/check_<id>.json, data/ladder.json,
data/chosen.json, data/dashboard.json, data/model/fit.json, data/freeze.json) plus phase A's own
records (coverage.json, geoscf_meta.json, fire_meta.json, stations.json, ground_audit.json), the
display-only live feeds (data/live_days.json) and the frozen wording (wording.py, definitions.py,
config.py). It computes nothing a check depends on (freeze.py lists it as a page exporter): it selects
fields, formats dates and fills frozen templates, and refuses to export if a status does not follow
from its outcome or a record's digest is not the latest freeze's.

`--dev` reads data/dev/ (the synthetic run) so the pages can be built before real results exist.
"""

from __future__ import annotations

import argparse
import json
import math
import time
from datetime import date, datetime, timezone

import config
import definitions as DF
import wording as W

ROOT = config.CASE_DIR
OUT = ROOT / "web" / "src" / "data"
QUESTION = "Can a model trained on Thailand's monitors estimate daily PM2.5 in Southeast Asian cities it has never seen?"
MONTHS = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October",
          "November", "December"]

SOURCES = [
    {"id": "openaq", "name": "OpenAQ v3 (ground PM2.5 and NO2)", "url": "https://docs.openaq.org/",
     "licence": "CC BY 4.0 for the platform, and each provider's own terms: Thailand's Pollution Control Department "
                "(Air4Thai), the US Department of State (AirNow), Hanoi's environment department, SPARTAN, Clean Air "
                "Catalyst, AirGradient and Clarity",
     "what": "Daily means of the hourly values at every monitor in the ten ASEAN members."},
    {"id": "geoscf", "name": "NASA GEOS-CF v1 and v2 replay (NASA GMAO)",
     "url": "https://gmao.gsfc.nasa.gov/weather_prediction/GEOS-CF/", "doi": "10.1029/2020MS002413",
     "licence": "NASA open data, no restriction on use",
     "what": "Hourly surface PM2.5, gases, aerosol optical depth by species, boundary-layer height and weather on a "
             "0.25° grid, read from the public zarr stores at each monitor's cell."},
    {"id": "power", "name": "NASA POWER daily point API", "url": "https://power.larc.nasa.gov/",
     "licence": "NASA open data, no restriction on use",
     "what": "Daily rain, wind, temperature, humidity, pressure and sunlight at each monitor."},
    {"id": "firms", "name": "NASA FIRMS, VIIRS S-NPP 375 m active fires", "url": "https://firms.modaps.eosdis.nasa.gov/",
     "doi": "10.1016/j.rse.2013.12.008", "licence": "NASA open data, no restriction on use",
     "what": "Fire detections within 25, 100 and 300 km of each monitor, and their radiative power."},
    {"id": "worldpop", "name": "WorldPop R2025A, 100 m constrained population (2020)", "url": "https://www.worldpop.org/",
     "licence": "CC BY 4.0", "what": "People within 1 and 5 km of each monitor."},
    {"id": "ghsl", "name": "GHSL GHS-BUILT-S R2023A (European Commission JRC)", "url": "https://ghsl.jrc.ec.europa.eu/",
     "licence": "CC BY 4.0", "what": "Built-up surface within 1 and 5 km."},
    {"id": "worldcover", "name": "ESA WorldCover 10 m v200 (2021)", "url": "https://esa-worldcover.org/",
     "doi": "10.5281/zenodo.7254221", "licence": "CC BY 4.0", "what": "Land-cover shares within 1 and 5 km."},
    {"id": "copdem", "name": "Copernicus DEM GLO-30 and GLO-90", "url": "https://doi.org/10.5270/ESA-c5d3d65",
     "doi": "10.5270/ESA-c5d3d65",
     "licence": "free licence with attribution: produced using Copernicus WorldDEM-30 © DLR e.V. 2010-2014 and © "
                "Airbus Defence and Space GmbH 2014-2018, provided under COPERNICUS by the European Union and ESA",
     "what": "Elevation, its spread within 5 km and the relief within 25 km."},
    {"id": "ne", "name": "Natural Earth 10 m admin-1 and coastline", "url": "https://www.naturalearthdata.com/",
     "licence": "public domain", "what": "Where each monitor stands, and its distance to the coast."},
    {"id": "gb", "name": "geoBoundaries ADM0", "url": "https://www.geoboundaries.org/", "doi": "10.1371/journal.pone.0231866",
     "licence": "CC BY 4.0", "what": "Country borders, used only to re-test monitors near a border."},
    {"id": "live", "name": "Live feeds: data.gov.sg PM2.5 and Hanoi's monitoring network",
     "url": "https://data.gov.sg/", "licence": "Singapore Open Data Licence; moitruongthudo.vn public display",
     "what": "Hourly readings archived since polling began, shown beside the estimates and never scored."},
]
REFERENCES = [
    {"id": "keller2021", "text": "Keller, C. A. et al. (2021). Description of the NASA GEOS Composition Forecast Modeling "
     "System GEOS-CF v1.0. Journal of Advances in Modeling Earth Systems 13, e2020MS002413.",
     "url": "https://doi.org/10.1029/2020MS002413"},
    {"id": "schroeder2014", "text": "Schroeder, W. et al. (2014). The New VIIRS 375 m active fire detection data product: "
     "Algorithm description and initial assessment. Remote Sensing of Environment 143, 85–96.",
     "url": "https://doi.org/10.1016/j.rse.2013.12.008"},
    {"id": "ke2017", "text": "Ke, G. et al. (2017). LightGBM: A highly efficient gradient boosting decision tree. "
     "Advances in Neural Information Processing Systems 30.",
     "url": "https://proceedings.neurips.cc/paper/2017/hash/6449f44a102fde848669bdd9eb6b76fa-Abstract.html"},
    {"id": "romano2019", "text": "Romano, Y., Patterson, E. & Candès, E. J. (2019). Conformalized quantile regression. "
     "Advances in Neural Information Processing Systems 32.", "url": "https://arxiv.org/abs/1905.03222"},
    {"id": "meyer2021", "text": "Meyer, H. & Pebesma, E. (2021). Predicting into unknown space? Estimating the area of "
     "applicability of spatial prediction models. Methods in Ecology and Evolution 12, 1620–1633.",
     "url": "https://doi.org/10.1111/2041-210X.13650"},
    {"id": "schaefer1990", "text": "Schaefer, J. T. (1990). The critical success index as an indicator of warning skill. "
     "Weather and Forecasting 5, 570–575.", "url": "https://doi.org/10.1175/1520-0434(1990)005<0570:TCSIAA>2.0.CO;2"},
    {"id": "who2021", "text": "World Health Organization (2021). WHO global air quality guidelines: particulate matter "
     "(PM2.5 and PM10), ozone, nitrogen dioxide, sulfur dioxide and carbon monoxide.",
     "url": "https://www.who.int/publications/i/item/9789240034228"},
]


# Reader terms for text the pages show. The frozen records keep their own words (and their codes); what a
# reader sees names the steps by what they did, not by our process labels, and names no internal file.
READER_SUBS = [
    (r"by the orchestrator under the owner's standing instruction\s*\(.*?\)\s*and the owner's design choice\s*\((.*?)\)\.",
     "under a standing rule that pass marks are committed before any comparison, and a design choice to test several "
     "models and report the result (CPU first, GPU later)."),
    (r"\bthe phase-A agent's descriptive statistics\b", "descriptive statistics (written while the data were assembled)"),
    (r"\bphase A's coverage report\b", "the coverage report written before the checks"),
    (r"\bafter phase A built the station-day table\b", "after the station-day table was built"),
    (r"\bas phase A built the stations'", "as the monitors' inputs were built"),
    (r"\bin phase A\b", "when the data were assembled"),
    (r"\bphase[- ]A\b", "the data assembly"),
    (r"\bphase[- ]B\b", "the modelling"),
    (r"\s*\(poll_live\.py\)", ""),
    (r"\bby points\.py\b", "by the same steps"),
    (r"\bwording\.py is part of the frozen code\b", "The code that writes the sentences is part of the fingerprinted code"),
    (r"\b[\w-]+\.(?:py|parquet|jsonl)\b", "the pipeline"),
    (r"\bconfig\.METROS\b", "the registered list of city centres"),
    (r"\brun_history\b", "record"),
    (r"\bThe first run's outcomes are kept in each check's record and published beside the amended ones\.",
     "The outcomes from before the fix are kept in each check's record and published beside the new ones."),
]
FEED_NAMES = {"malaysia_apims": "Malaysia's air-pollutant index feed", "ispu_stations": "Indonesia's ISPU station feed",
              "jakarta_udara": "Jakarta's air-quality web page", "singapore_pm25": "Singapore's PM2.5 feed",
              "hanoi": "Hanoi's monitoring network"}
AMEND_FOUND = {"A1": "after the checks first ran, from the distribution of the held-out ground readings",
               "A2": "after the fix above, reading the generated answer",
               "A3": "after the correction above produced 'one of eight city was'"}
AMEND_KIND = {"bug fix (input validity)": "fix to the input data", "wording (no computation)": "wording only; nothing recomputed"}


def reader(t):
    import re
    if isinstance(t, str):
        for a, b in READER_SUBS:
            t = re.sub(a, b, t, flags=re.S)
        return t
    if isinstance(t, list):
        return [reader(x) for x in t]
    if isinstance(t, dict):
        return {k: reader(v) for k, v in t.items()}
    return t


def reader_amendments() -> list[dict]:
    return [{"id": a["id"], "date": a["date"], "when": a["when"], "kind": AMEND_KIND.get(a["kind"], a["kind"]),
             "found": AMEND_FOUND.get(a["id"], reader(a["found"])), "change": reader(a["change"])} for a in DF.AMENDMENTS]


def clean(x):
    """JSON a browser can parse: NaN and infinities become null (pandas leaves NaN for missing text)."""
    if isinstance(x, dict):
        return {k: clean(v) for k, v in x.items()}
    if isinstance(x, (list, tuple)):
        return [clean(v) for v in x]
    if isinstance(x, float) and not math.isfinite(x):
        return None
    return x


def dump(path, obj) -> None:
    path.write_text(json.dumps(clean(obj), indent=1, ensure_ascii=False, default=str, allow_nan=False))


def load(d, name: str, default=None):
    f = d / name
    return json.loads(f.read_text()) if f.exists() else default


def dlabel(s: str | None) -> str | None:
    if not s:
        return None
    y, m, dd = (int(x) for x in s[:10].split("-"))
    return f"{dd} {MONTHS[m - 1]} {y}"


def mlabel(s: str) -> str:
    y, m = int(s[:4]), int(s[5:7])
    return f"{MONTHS[m - 1]} {y}"


def days_between(a: str, b: str) -> int:
    return (date.fromisoformat(b[:10]) - date.fromisoformat(a[:10])).days


def r(x, d=3):
    return None if x is None else round(float(x), d)


def trim_days(days: list) -> list:
    keep = ("date", "est", "lo", "hi", "flag", "ground", "m0", "m1", "m2", "fire_outage")
    return [{k: (r(v, 2) if isinstance(v, float) else v) for k, v in d.items() if k in keep} for d in days]


def prereg_text() -> list[str]:
    """The registered text as committed: config.py's comment block from THE PRE-REGISTRATION to the constants."""
    src = (ROOT / "pipeline" / "config.py").read_text().splitlines()
    a = next(i for i, x in enumerate(src) if "THE PRE-REGISTRATION" in x)
    b = next(i for i, x in enumerate(src) if x.startswith("HOLDOUT_CITIES"))
    lines = [x[2:] if x.startswith("# ") else x.lstrip("#") for x in src[a + 1:b]]
    paras, cur = [], []
    for x in lines:
        if not x.strip():
            if cur:
                paras.append("\n".join(cur)); cur = []
        else:
            cur.append(x.rstrip())
    if cur:
        paras.append("\n".join(cur))
    return paras


def data_findings(D) -> dict:
    cov = load(D, "coverage.json", {})
    gm = load(D, "geoscf_meta.json", {})
    st = load(D, "stations.json", {})
    audit = load(D, "ground_audit.json", {})
    out = {"totals": cov.get("totals"), "ground_audit": audit}
    a4t = (cov.get("network_gaps") or {}).get("Air4Thai (PCD)", {})
    out["air4thai_first"] = a4t.get("first")
    out["air4thai_first_label"] = dlabel(a4t.get("first"))
    gcf = {}
    for v in ("v1", "v2"):
        m = gm.get(v, {})
        comp = dis = miss = unres = 0
        for var in (m.get("vars") or {}).values():
            for ch in (var.get("chunks") or {}).values():
                comp += ch.get("dup_hours_compared", 0)
                dis += ch.get("dup_hours_disagree", 0)
                miss += ch.get("missing_objects", 0)
        gcf[v] = {"store": m.get("store"), "n_steps": m.get("n_steps"), "n_hours": m.get("n_hours"),
                  "n_duplicate_hours": m.get("n_duplicate_hours"), "first_hour": m.get("first_hour"),
                  "last_hour": m.get("last_hour"), "dup_hours_compared": comp, "dup_hours_disagree": dis,
                  "chunk_objects_absent": miss, "first_day": (m.get("daily") or {}).get("first_day"),
                  "last_day": (m.get("daily") or {}).get("last_day"),
                  "last_day_label": dlabel((m.get("daily") or {}).get("last_day"))}
    out["geoscf"] = gcf
    out["geoscf_overlap"] = cov.get("gcf_overlap")
    pred = cov.get("predictors") or {}
    out["geoscf_absent_runs"] = [{**x, "from_label": dlabel(x["from"]), "to_label": dlabel(x["to"])}
                                 for x in pred.get("gcf_absent_runs") or []]
    out["fire_outages"] = [{**x, "from_label": dlabel(x["from"]), "to_label": dlabel(x["to"])}
                           for x in pred.get("fire_domain_zero_day_runs") or []]
    out["fire_filters"] = cov.get("fire_filters")
    out["oddities"] = pred.get("oddities")
    out["missing_shares"] = {k: v.get("missing_share") for k, v in pred.items() if isinstance(v, dict) and "missing_share" in v}
    stations = st.get("stations") or []
    mism = [{"name": s["name"], "network": s.get("network"), "openaq": s.get("country_openaq"), "placed": s["country"],
             "admin1": s.get("admin1")} for s in stations if s.get("country_openaq") and s.get("country_openaq") != s["country"]]
    border = [{"name": s["name"], "network": s.get("network"), "placed": s["country"], "admin1": s.get("admin1")}
              for s in stations if s.get("coord_flag") == "border"]
    out["station_fixes"] = {"dropped": [{"name": d["name"].strip(), "network": d["network"], "lat": d["lat"], "lon": d["lon"],
                                         "locality": d.get("locality")} for d in st.get("dropped_implausible_coordinates") or []],
                            "border": border, "openaq_country_differs": mism,
                            "rules": st.get("rules")}
    out["holdout_units"] = [u for u in cov.get("holdout_units") or [] if not u["in_train_country"] and u["clears_volume_rule"]]
    return out


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dev", action="store_true")
    a = ap.parse_args()
    D = config.DATA_DIR
    R = D / "dev" if a.dev else D
    fit = load(R / "model", "fit.json")
    ladder, chosen, dash = load(R, "ladder.json"), load(R, "chosen.json"), load(R, "dashboard.json")
    checks = {g["id"]: load(R, f"check_{g['id']}.json") for g in config.GATES}
    freezes = load(D, "freeze.json", [])
    if a.dev:
        stats = {"freeze": {"digest": "synthetic", "frozen": None, "freezes": 0},
                 "counts": {s: sum(1 for c in checks.values() if c and c["status"] == s)
                            for s in ("pass", "fail", "disclosed", "pending")}}
    else:
        stats = load(D, "stats.json")
        digest = freezes[-1]["digest"]
        for rec in [fit, ladder, chosen, dash, *checks.values()]:
            if rec is None or rec.get("freeze_digest") != digest:
                raise SystemExit("a record is missing or was not computed under the latest freeze: run make phase-b")
    for c in checks.values():
        if c and c["status"] != config.OUTCOME_STATUS[c["outcome"]]:
            raise SystemExit(f"{c['id']}: status does not follow from the outcome")
    OUT.mkdir(parents=True, exist_ok=True)
    built = datetime.now(timezone.utc)
    built_iso = built.strftime("%Y-%m-%dT%H:%M:%SZ")
    df = data_findings(D)
    live = load(D, "live_days.json", {"feeds": []})
    lead = W.lead(checks, chosen, stats)
    rung = chosen["rung"]
    win = dash["window"]
    run1_fit = load(D / "run1", "fit.json") if not a.dev else None
    first_run = (run1_fit or fit).get("started")
    this_run = fit.get("started")

    # ── checks, one entry per registered check ──────────────────────────────────────────────
    decisions = {d["id"]: d for d in DF.DECISIONS}
    C = []
    for g in config.GATES:
        c = checks[g["id"]]
        e = {k: c.get(k) for k in ("id", "name", "rule", "threshold", "outcome", "status", "not_testable_reason",
                                  "run_history", "computed")}
        e.update(words=W.OUTCOME_WORDS[c["outcome"]], plain=W.CHECK_PLAIN[g["id"]], finding=W.finding(c),
                 decisions=[{"id": i, "text": reader(decisions[i]["text"]), "when": decisions[i]["when"]} for i in c["decisions"]
                            if i in decisions and i != "D27"],
                 sensitivities=c.get("sensitivities") or [])
        for k in ("cities_lower", "cities", "median_skill", "m1_judged_by_this_rule", "cities_m2_lower",
                  "cities_m1_lower", "median_gain", "ratio", "heldout_median_skill", "thai_median_skill",
                  "thai_units_scored", "thai_units_total", "cities_in_band", "pooled_coverage", "pooled_station_days",
                  "rho", "top_over_bottom", "bins", "median_score_by_city", "median_drop", "cities_qualifying",
                  "rows", "stations", "rmse_v1", "rmse_v2", "first", "last", "cities_m2_better", "pooled_m0",
                  "pooled_m2", "pooled_gain", "share_lowered", "transfer_sensors", "lowered", "jakarta", "fits",
                  "note", "units_scored", "units_total", "pooled"):
            if k in c:
                e[k] = c[k]
        if "per_city" in c:
            e["per_city"] = c["per_city"]
        if g["id"] == "G-A9":
            e["sensors"] = [s for s in c.get("sensors") or []]
        if g["id"] in ("G-A3", "G-A10"):
            e["units"] = (c.get("thai_units") or c.get("units") or [])
        C.append(e)
    dump(OUT / "checks.json", C)

    # ── the ladder ─────────────────────────────────────────────────────────────────────────
    L = {"cities": ladder["cities"], "pooled": ladder["pooled_station_days"], "thai_pooled": ladder["thai_pooled"],
         "scored": ladder["scored_station_days"], "removed": ladder["removed_without_m1_terms"],
         "thai_units": sorted(ladder["thai_units"], key=lambda u: -u["n"]), "m1_rule": ladder["m1_rule_outcome"]}
    dump(OUT / "ladder.json", L)

    # ── the dashboard's estimates, with the live feeds beside them where days coincide ─────
    live_by_city = {}
    for f in live.get("feeds") or []:
        live_by_city[f["city"]] = {d["date"]: d for d in f["days"]}
    pts = []
    for p in dash["points"]:
        days = trim_days(p["days"])
        lv = live_by_city.get(p["city"], {})
        for d in days:
            if d["date"] in lv:
                d["live"] = r(lv[d["date"]]["mean"], 1)
        latest = p["latest"]
        pts.append({"city": p["city"], "country": p["country"], "name": p["name"], "network": p["network"],
                    "monitor": p["monitor"], "lat": p["lat"], "lon": p["lon"], "days": days,
                    "latest": {k: (r(v, 2) if isinstance(v, float) else v) for k, v in latest.items()} if latest else None,
                    "latest_label": dlabel(latest["date"]) if latest else None,
                    "flagged_days": p["flagged_days"], "ground_days": p["ground_days"],
                    "live_days": sum(1 for d in days if "live" in d)})
    overlap = sum(x["live_days"] for x in pts)
    live_summary = [{"city": f["city"], "source": f["source"], "what": f["what"], "days": len(f["days"]),
                     "first": f["days"][0]["date"] if f["days"] else None,
                     "first_label": dlabel(f["days"][0]["date"]) if f["days"] else None,
                     "last_label": dlabel(f["days"][-1]["date"]) if f["days"] else None,
                     "recent": [{"date": d["date"], "label": dlabel(d["date"]), "mean": r(d["mean"], 1)}
                                for d in f["days"][-7:]]} for f in live.get("feeds") or []]
    E = {"window": win, "first_label": dlabel(win["first"]), "last_label": dlabel(win["last"]), "rung": rung,
         "rung_code": W.RUNGS[rung]["code"], "rung_name": W.RUNGS[rung]["name"],
         "flag_threshold": r(dash["flag_threshold"], 3), "points": pts, "overlap_days": overlap,
         "live": live_summary, "live_polled_from": live.get("polled_from"),
         "live_polled_label": dlabel(f"{live['polled_from'][:4]}-{live['polled_from'][4:6]}-{live['polled_from'][6:8]}") if live.get("polled_from") else None, "live_archived_not_read": [{"feed": FEED_NAMES.get(x["feed"], x["feed"]), "why": x["why"]}
                                   for x in live.get("archived_not_read") or []]}
    dump(OUT / "estimates.json", E)

    # ── the first run, before amendment A1, kept beside the amended one ─────────────────────
    first = None
    r1 = D / "run1"
    if not a.dev and (r1 / "stats.json").exists():
        s1, ch1, l1 = load(r1, "stats.json"), load(r1, "chosen.json"), load(r1, "ladder.json")
        g1 = {g["id"]: load(r1, f"check_{g['id']}.json") for g in config.GATES}
        now = {c["id"]: c for c in C}
        first = {"freeze": s1["freeze"], "counts": s1["counts"], "chosen": ch1["rung"],
                 "chosen_code": W.RUNGS[ch1["rung"]]["code"], "chosen_name": W.RUNGS[ch1["rung"]]["name"],
                 "scored": l1["scored_station_days"],
                 "gates": [{"id": i, "name": x["name"], "outcome": x["outcome"], "status": x["status"],
                            "words": W.OUTCOME_WORDS[x["outcome"]], "finding": W.finding(x),
                            "now_outcome": now[i]["outcome"], "now_status": now[i]["status"],
                            "now_words": now[i]["words"], "changed": x["outcome"] != now[i]["outcome"]}
                           for i, x in g1.items()],
                 "cities": [{k: c.get(k) for k in ("city", "n", "rmse_m0", "rmse_m1", "rmse_m2", "mean_ground")}
                            for c in l1["cities"]]}
        first["n_changed"] = sum(g["changed"] for g in first["gates"])

    # ── summary: the answer, freshness, freeze ─────────────────────────────────────────────
    v1_last = df["geoscf"]["v1"]["last_day"]
    v2_last = df["geoscf"]["v2"]["last_day"]
    lag = days_between(win["last"], built_iso[:10])
    fr = freezes[-1] if freezes else {"digest": "synthetic", "frozen": None}
    S = {"question": QUESTION, "author": DF.AUTHOR_LINE, "lead": lead, "counts": stats["counts"],
         "n_checks": len(config.GATES), "n_cities": len(config.HOLDOUT_CITIES), "cities": list(config.HOLDOUT_CITIES),
         "unscored": list(config.UNSCORED_CITIES), "range_pct": W.RANGE_PCT, "exceed_ug": config.EXCEED_UG,
         "freeze": {"digest": fr["digest"], "short": fr["digest"][:12], "frozen": fr.get("frozen"),
                    "frozen_label": (fr.get("frozen") or "").replace("T", " ").replace("Z", " UTC"), "freezes": len(freezes)},
         "first_run": first_run, "first_run_label": (first_run or "").replace("T", " ").replace("Z", " UTC"),
         "this_run": this_run, "this_run_label": (this_run or "").replace("T", " ").replace("Z", " UTC"),
         "first_freeze": {"digest": freezes[0]["digest"], "frozen_label": freezes[0]["frozen"].replace("T", " ").replace("Z", " UTC")}
         if freezes else None,
         "prereg_commit": DF.PREREG_COMMIT, "phase_a_commit": DF.PHASE_A_COMMIT,
         "chosen": {**chosen, **W.RUNGS[rung], "m1_words": W.OUTCOME_WORDS[chosen["m1_outcome"]],
                    "m2_words": W.OUTCOME_WORDS[chosen["m2_outcome"]]},
         "rungs": W.RUNGS, "outcome_words": W.OUTCOME_WORDS, "status_note": W.STATUS_NOTE,
         "freshness": {"last_estimate": win["last"], "last_estimate_label": dlabel(win["last"]), "built": built_iso,
                       "built_label": dlabel(built_iso), "lag_days": lag, "v1_last": v1_last, "v1_last_label": dlabel(v1_last),
                       "v2_last": v2_last, "v2_last_label": dlabel(v2_last), "window_days": DF.ESTIMATE_DAYS},
         "rows": fit["rows"], "scored": ladder["scored_station_days"], "removed": ladder["removed_without_m1_terms"],
         "pooled": ladder["pooled_station_days"], "air4thai_first_label": df["air4thai_first_label"],
         "before_training_label": dlabel(config.BEFORE_TRAINING), "start_label": dlabel(config.START),
         "end_label": dlabel(config.END), "does_not_show": W.DOES_NOT_SHOW,
         "amendments": reader_amendments(), "first_run_record": first, "airnow_fault_ug": DF.AIRNOW_FAULT_UG,
         "check_names": {c["id"]: {"name": c["name"], **W.CHECK_PLAIN[c["id"]]} for c in C}}
    dump(OUT / "summary.json", S)

    # ── the technical article: rules as registered, settings, data findings, sources ───────
    A = {"rules_registered": [{"id": g["id"], "name": g["name"], "rule": g["rule"], "threshold": g["threshold"]}
                              for g in config.GATES],
         "prereg_commit": DF.PREREG_COMMIT, "data_rules": {"min_hours": config.MIN_HOURS, "pm25_valid": config.PM25_VALID,
                                                            "gcf_min_hours": config.GCF_MIN_HOURS, "seed": config.SEED,
                                                            "folds": config.THAI_FOLDS, "window": [config.START, config.END],
                                                            "window_labels": [dlabel(config.START), dlabel(config.END)],
                                                            "colocate_m": config.COLOCATE_M, "dedup_m": config.DEDUP_M},
         "model": {"m1_terms": ["intercept", *config.M1_TERMS], "m1_beta": fit["m1"]["beta"], "m1_rows": fit["m1"],
                   "features": config.M2_FEATURES, "n_features": sum(len(v) for v in config.M2_FEATURES.values()),
                   "params": config.M2_PARAMS, "early_stop": config.EARLY_STOP, "n_estimators": fit["m2"]["n_estimators"],
                   "best_iterations": fit["m2"]["best_iterations"],
                   "gain_top": [{"feature": k, "share": r(v, 4)} for k, v in list(fit["m2"]["gain_share"].items())[:12]],
                   "range": fit["range"], "unlike": fit["unlike"], "no2": fit["no2"], "ood": config.OOD,
                   "v1v2": fit["v1v2"], "timings": fit["timings"], "rows": fit["rows"], "flag_percentile": DF.FLAG_PERCENTILE,
                   "estimate_points": [{k: p.get(k) for k in ("point", "city", "name", "network", "lat", "lon", "monitor")}
                                       for p in fit["estimates"]["points"]]},
         "decisions": [{**d, "text": reader(d["text"])} for d in DF.DECISIONS], "amendments": reader_amendments(),
         "disclosed": reader(list(config.DISCLOSED)),
         "freezes": [{"frozen": z["frozen"], "digest": z["digest"], "n_code": z.get("n_code"), "n_inputs": z.get("n_inputs")}
                     for z in freezes],
         "prereg_text": reader(prereg_text()), "does_not_show": W.DOES_NOT_SHOW,
         "data": df, "sources": SOURCES, "references": REFERENCES, "v1v2_overlap": config.V1V2_OVERLAP,
         "exceed_ug": config.EXCEED_UG, "fire_ring_km": max(config.FIRE_RINGS_KM)}
    dump(OUT / "article.json", A)
    print(f"  exported {len(C)} checks, {len(pts)} estimate points, lag {lag} days; chosen {W.RUNGS[rung]['code']}")


if __name__ == "__main__":
    main()
