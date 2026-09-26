"""Lay the published records out for the three pages: web/src/data/*.json.

Reads only what the frozen pipeline wrote (data/stats.json, data/check_<id>.json, data/ladder.json,
data/chosen.json, data/dashboard.json, data/model/fit.json, data/freeze.json), the figures added after the
results (data/after_results.json, which decide nothing), phase A's own records (coverage.json,
geoscf_meta.json, stations.json, ground_audit.json), the display-only live feeds (data/live_days.json) and the
frozen wording (wording.py, definitions.py, config.py). It computes nothing a check depends on (freeze.py lists
it as a page exporter). Where the frozen wording needs replacing for readers, the replacement sentence is built
here from record numbers; the frozen files are not edited. It refuses to export if a status does not follow
from its outcome, if a record comes from another fingerprint, or if a low-cost sensor's label is not on the
public-label list.

`--dev` reads data/dev/ (the synthetic run) so the pages can be built before real results exist.
"""

from __future__ import annotations

import argparse
import json
import math
import re
from datetime import date, datetime, timezone

import config
import definitions as DF
import wording as W

ROOT = config.CASE_DIR
OUT = ROOT / "web" / "src" / "data"
MONTHS = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October",
          "November", "December"]
WORDS = ["no", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten", "eleven", "twelve"]
UG = "µg/m³"

# Low-cost sensors may be published only under these labels. OpenAQ labels are typed by whoever registers a
# sensor, and some name a home or a person, so the export fails on any low-cost sensor missing here. The
# owner attribution AirGradient's CC BY 4.0 asks for is carried by each sensor's OpenAQ location, linked by id.
PUBLIC_LOWCOST_LABELS = {
    "L1236069": "AirGradient sensor, Yala",
    "L2136949": "AirGradient sensor 1, Pai (Mae Hong Son)",
    "L2146217": "AirGradient sensor 2, Pai (Mae Hong Son)",
    "L2158149": "AirGradient sensor 3, Pai (Mae Hong Son)",
    "L2393909": "AirGradient sensor 4, Pai (Mae Hong Son)",
    "L2523394": "AirGradient sensor 5, Pai (Mae Hong Son)",
    "L2174592": "AirGradient sensor 1, Chiang Mai",
    "L2926254": "AirGradient sensor 2, Chiang Mai",
    "L6225366": "AirGradient sensor 3, Chiang Mai",
    "L6244503": "AirGradient sensor, Chiang Rai",
    "L1894639": "Clarity sensor, Jakarta Marunda",
}

# How the frozen texts' own shorthand reads to a reader. Edits inside quoted registered text are marked with
# [brackets]; the page says so above the quote.
READER_SUBS = [
    (r"Written (\d{4}-\d{2}-\d{2}) \(about (\d\d:\d\d) UTC\) by the orchestrator.*?compared with any predictor\.",
     lambda m: (f"[Written on {dlabel(m.group(1))}, about {m.group(2)} UTC, after the station-day table was built and only its "
                f"coverage report, data dictionary and audit counts had been read; before any model was fitted or any ground "
                f"value compared with any predictor.]")),
    (r"\(CPU round; image and sequence models are a later, GPU round, and are not claimed here\)",
     "[image and sequence models were not tried and are not claimed here]"),
    (r"^the phase-A agent's (descriptive statistics.*)$", r"\1 [written while the data were assembled]"),
    (r"^phase A's coverage report:", "The coverage report:"),
    (r"\bas phase A built the stations'", "as the monitors' inputs were built"),
    (r"\bin phase A\b", "[when the data were assembled]"),
    (r"\bphase[- ]A\b", "[the data assembly]"),
    (r"\bphase[- ]B\b", "[the modelling]"),
    (r"\s*\(poll_live\.py\)", ""),
    (r"\bconfig\.METROS\b", "the registered list of city centres"),
    (r"\bby points\.py\b", "by the same steps"),
    (r"\b[\w-]+\.(?:py|parquet|jsonl)\b", "the pipeline"),
]
# Our own decision texts (not registered text), rewritten for readers where they used code names.
DECISION_READER = {
    "D1": "Thai hold-out units are the provinces with Thai reference readings in the table (the six provinces of greater "
          "Bangkok count as one unit), sorted alphabetically; each unit's fold is its position in that list, counted in "
          "tens. The same folds serve PM2.5, the range models and NO2.",
    "D3": "The number of trees is the median of the ten folds' best iterations, rounded half up to a whole number.",
    "D6": "The two range models are quantile models at the 10th and 90th percentiles; every other setting of the "
          "boosted-tree model is unchanged, and they have the same number of trees.",
    "D9": "A station-day is scored only where all three models give an estimate: the simple correction needs its seven "
          "terms (GEOS-CF PM2.5 not negative, boundary-layer height above zero, NASA POWER wind and rain present). The "
          "same station-days serve every check and every model; the number left out is recorded.",
    "D11": "A missing input stays missing and the boosted trees handle it themselves. GEOS-CF's coarse sea-salt input is "
           "missing on every day from its newer version, which folds the two sea-salt sizes into one; fire counts are "
           "missing on satellite outage days.",
    "D12": "The unlike-training score puts each non-date input on a common scale using the Thai training mean and "
           "population standard deviation, sets a missing value to the Thai mean, and averages the straight-line distances "
           "to the 20 nearest training rows.",
    "D13": "The dashboard was to flag a day 'unlike training' when its score is above the 95th percentile of the scores of "
           "a seeded 20,000-row sample of Thai station-days, each scored against the rows outside its own fold. The flag "
           "decides no check; it is not drawn, because the check on it found flagged days no less accurate.",
    "D17": "The five equal-count groups are cut over the scored held-out station-days of all eight cities together. The "
           "error is the absolute difference on the log1p scale; rho is Spearman's between group number (1 to 5) and the "
           "group's median error.",
    "D19": "The version-switch check uses Thai station-days from 5 August to 30 November 2025 that have GEOS-CF PM2.5 from "
           "both versions and a day of newer-version inputs. The newer-version run replaces every GEOS-CF input with that "
           "day's newer-version value. Each row is predicted by its own fold's model; RMSE is pooled over the rows.",
    "D21": "A brand is the sensor maker named by OpenAQ (AirGradient, Clarity). The correction is an unweighted "
           "least-squares fit over all of the brand's Bangkok pair-days. A pair-day needs the low-cost sensor's day (at "
           "least 18 hours), the partner reference monitor's valid day and NASA POWER humidity; GEOS-CF is not needed. "
           "Transfer sensors are the brand's sensors outside Bangkok with at least 60 pair-days. Jakarta Marunda is the "
           "transfer sensor in Jakarta. The shares count every transfer sensor, Jakarta included.",
    "D22": "The NO2 rows are Thai reference station-days with measured NO2 and GEOS-CF NO2; their weights count NO2 "
           "station-days per unit; the number of trees is chosen for NO2 by the same early-stopping rule.",
    "D24": "The simple correction's result under the first check's rule applies that check's thresholds to it against "
           "GEOS-CF. The dashboard's estimate is the chosen model's. The range and the unlike-training flag were to be "
           "shown whichever model was chosen; neither is drawn now (see the checks on them).",
    "D25": "The dashboard shows the 92 days ending on GEOS-CF's last day. Each held-out city is shown at the monitor with the "
           "most valid days in that window, or, where none has any, at the one with the most scored days. Phnom Penh, which "
           "has no monitor, is shown at the metro centre in the registered list of city centres, with its inputs built by "
           "the same steps as the monitors' inputs.",
    "D26": "The live feeds are read for display only: never scored and not part of the fingerprinted data, because new "
           "readings arrive every hour. Only feeds that report PM2.5 as a concentration are shown, once they have a "
           "complete local day (at least 18 hours holding a value).",
    "D27": "Before the code was fingerprinted it ran only on made-up data of the same shape; no model was fitted on real "
           "data and no city was scored.",
}
FEED_NAMES = {"malaysia_apims": "Malaysia's air-pollutant index feed", "ispu_stations": "Indonesia's ISPU station feed",
              "jakarta_udara": "Jakarta's air-quality web page"}
LIVE_SHOWN = False
LIVE_SOURCE = {"Singapore": ("Singapore National Environment Agency, via data.gov.sg",
                             "Singapore Open Data Licence version 1.0 (https://data.gov.sg/open-data-licence)"),
               "Hanoi": ("Hanoi Department of Agriculture and Environment (moitruongthudo.vn)",
                         "no licence stated; a public display, shown as derived daily means and cited")}
DOES_NOT_SHOW_READER = {
    0: "No satellite measurements of aerosol or NO2 were used; the model sees aerosols only through GEOS-CF.",
    3: "Image and sequence models were not tried; nothing here claims what they would do.",
}
READER_TITLE = {
    "G-A1": "Beats GEOS-CF in cities it never saw",
    "G-A2": "The boosted trees beat the simple correction",
    "G-A3": "Another country is not much harder than another Thai province",
    "G-A4": "Its {pct}% ranges hold about {pct}% of days",
    "G-A5": "Its 'unlike Thailand' score marks out worse days",
    "G-A6": "It works on days before its training data begins",
    "G-A7": "GEOS-CF's newer version does not break it",
    "G-A8": "It catches days above Thailand's 24-hour standard better than GEOS-CF",
    "G-A9": "A low-cost sensor correction learned in Bangkok works elsewhere",
    "G-A10": "NO2 in Thai provinces the model has not seen",
}
# reader text says "days above Thailand's 24-hour standard"; the registered name stays when it is quoted
PLAIN_Q = {"G-A8": {"short": "days above Thailand's 24-hour standard",
                    "q": "Does it catch days above Thailand's 24-hour standard better than GEOS-CF?"}}
TESTED = {"G-A1": "the boosted trees; the simple correction by the same rule", "G-A2": "both trained models",
          "G-A3": "the boosted trees", "G-A4": "the boosted-tree range models", "G-A5": "the boosted trees",
          "G-A6": "the boosted trees", "G-A7": "the boosted trees", "G-A8": "the boosted trees",
          "G-A9": "a separate low-cost sensor correction", "G-A10": "the boosted trees, for NO2"}

SOURCES_STATIC = [
    {"id": "geoscf", "name": "NASA GEOS-CF v1 and v2 replay (NASA GMAO)", "url": "https://gmao.gsfc.nasa.gov/weather_prediction/GEOS-CF/",
     "doi": "10.1029/2020MS002413", "licence": "NASA open data; acknowledgement requested",
     "credit": "The GEOS-CF data used here have been provided by the Global Modeling and Assimilation Office (GMAO) at NASA "
               "Goddard Space Flight Center.",
     "what": "Hourly surface PM2.5, gases, aerosol optical depth by species, boundary-layer height and weather on a 0.25° "
             "grid, read from the public zarr stores geos-cf-rpl.zarr and geos-cf-v2-rpl.zarr on s3://smce-geos-cf-public."},
    {"id": "power", "name": "NASA POWER daily point API", "url": "https://power.larc.nasa.gov/",
     "licence": "NASA open data; acknowledgement requested",
     "credit": "These data were obtained from the NASA Langley Research Center (LaRC) POWER Project funded through the NASA "
               "Earth Science/Applied Science Program.",
     "what": "Daily rain, wind, temperature, humidity, pressure and sunlight at each monitor."},
    {"id": "firms", "name": "NASA FIRMS, VIIRS S-NPP 375 m active fires", "url": "https://firms.modaps.eosdis.nasa.gov/",
     "licence": "NASA open data; acknowledgement requested",
     "credit": "We acknowledge the use of data from NASA's Fire Information for Resource Management System (FIRMS) "
               "(https://www.earthdata.nasa.gov/firms), part of NASA's Earth Science Data and Information System (ESDIS).",
     "what": "Fire detections within 25, 100 and 300 km of each monitor, and their radiative power, from three pieces of the "
             "same product: the standard-processing yearly country files (2018 to 2024, doi:10.5067/VIIRS/VNP14IMG.002), the "
             "standard-processing area service (January 2025 to June 2026, same product) and the near-real-time service "
             "(July to September 2026, doi:10.5067/FIRMS/VIIRS/VNP14IMGT_NRT.002). Fire counts enter only the boosted trees "
             "and the range models."},
    {"id": "worldpop", "name": "WorldPop R2025A, 100 m constrained population (2020)",
     "url": "https://hub.worldpop.org/doi/10.5258/SOTON/WP00839", "doi": "10.5258/SOTON/WP00839", "licence": "CC BY 4.0",
     "what": "People within 1 and 5 km of each monitor."},
    {"id": "ghsl", "name": "GHSL GHS-BUILT-S R2023A (European Commission JRC)", "url": "https://ghsl.jrc.ec.europa.eu/",
     "doi": "10.2905/9F06F36F-4B11-47EC-ABB0-4F8B7B1D72EA", "licence": "CC BY 4.0",
     "credit": "Pesaresi, M. and Politis, P. (2023): GHS-BUILT-S R2023A - GHS built-up surface grid, derived from Sentinel-2 "
               "composite and Landsat, multitemporal (1975-2030). European Commission, Joint Research Centre (JRC).",
     "what": "Built-up surface within 1 and 5 km."},
    {"id": "worldcover", "name": "ESA WorldCover 10 m v200 (2021)", "url": "https://esa-worldcover.org/",
     "doi": "10.5281/zenodo.7254221", "licence": "CC BY 4.0",
     "credit": "© ESA WorldCover project 2021 / Contains modified Copernicus Sentinel data (2021) processed by ESA WorldCover "
               "consortium.",
     "what": "Land-cover shares within 1 and 5 km."},
    {"id": "copdem", "name": "Copernicus DEM GLO-30 and GLO-90", "url": "https://doi.org/10.5270/ESA-c5d3d65",
     "doi": "10.5270/ESA-c5d3d65", "licence": "free licence with attribution",
     "credit": "Produced using Copernicus WorldDEM-30 © DLR e.V. 2010-2014 and © Airbus Defence and Space GmbH 2014-2018, and "
               "Copernicus WorldDEM-90 © DLR e.V. 2010-2014 and © Airbus Defence and Space GmbH 2014-2018, provided under "
               "COPERNICUS by the European Union and ESA; all rights reserved.",
     "what": "Elevation, its spread within 5 km and the relief within 25 km."},
    {"id": "ne", "name": "Natural Earth 10 m admin-1 and coastline", "url": "https://www.naturalearthdata.com/",
     "licence": "public domain", "what": "Where each monitor stands, its distance to the coast, and the map's outlines."},
    {"id": "gb", "name": "geoBoundaries gbOpen ADM0", "url": "https://www.geoboundaries.org/", "doi": "10.1371/journal.pone.0231866",
     "licence": "per country: Viet Nam CC BY 4.0; Thailand, Lao PDR, Malaysia and Cambodia ODbL 1.0; Myanmar CC BY-SA 2.0 "
                "(the ODbL and CC BY-SA boundaries are derived from OpenStreetMap)",
     "credit": "© OpenStreetMap contributors.",
     "what": "Country borders, used only to re-test monitors near a border."},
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
    {"id": "metone", "text": "Met One Instruments. BAM 1020 Particulate Monitor Operation Manual, BAM 1020-9805 Rev C, pp. 50 and 78."},
    {"id": "ecology2024", "text": "Washington State Department of Ecology (2024). Met One BAM 1020 Operating Procedure. "
     "Publication 17-02-005, section 6.2.3.", "url": "https://apps.ecology.wa.gov/publications/SummaryPages/1702005.html"},
]


# ── small helpers ────────────────────────────────────────────────────────────────────────────
def word(n: int) -> str:
    return WORDS[n] if 0 <= n < len(WORDS) else f"{n:,}"


def cap(s: str) -> str:
    return s[:1].upper() + s[1:]


def of(k: int, n: int) -> str:
    return f"all {word(n)}" if k == n and n > 1 else f"none of the {word(n)}" if k == 0 else f"{word(k)} of {word(n)}"


def pc(x: float | None, d: int = 0) -> str:
    return "—" if x is None else f"{x * 100:.{d}f}%"


def join(xs: list) -> str:
    xs = list(xs)
    return "" if not xs else xs[0] if len(xs) == 1 else ", ".join(xs[:-1]) + " and " + xs[-1]


def clean(x):
    """JSON a browser can parse: NaN and infinities become null."""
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


def when_label(iso: str | None) -> str | None:
    return f"{dlabel(iso[:10])}, {iso[11:16]} UTC" if iso else None


def days_between(a: str, b: str) -> int:
    return (date.fromisoformat(b[:10]) - date.fromisoformat(a[:10])).days


def r(x, d=3):
    return None if x is None else round(float(x), d)


def reader(t):
    if isinstance(t, str):
        for a, b in READER_SUBS:
            t = re.sub(a, b, t, flags=re.S | re.M)
        return t
    if isinstance(t, list):
        return [reader(x) for x in t]
    return t


def prereg_text() -> list[str]:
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


def question_registered() -> str:
    """The registered question, word for word from config.py's pre-registration block."""
    src = (ROOT / "pipeline" / "config.py").read_text()
    m = re.search(r"# The question: (.*?\?)", src, re.S)
    q = " ".join(line.lstrip("#").strip() for line in m.group(1).splitlines())
    return cap(re.sub(r"\s+", " ", q))


def data_findings(D) -> dict:
    cov = load(D, "coverage.json", {})
    gm = load(D, "geoscf_meta.json", {})
    st = load(D, "stations.json", {})
    audit = load(D, "ground_audit.json", {})
    out = {"totals": cov.get("totals"), "ground_audit": audit}
    a4t = (cov.get("network_gaps") or {}).get("Air4Thai (PCD)", {})
    out["air4thai_first_label"] = dlabel(a4t.get("first"))
    out["air4thai_gaps"] = [{**x, "from_label": dlabel(x["from"]), "to_label": dlabel(x["to"])} for x in a4t.get("runs") or []
                            if x["days"] >= 7]
    gcf = {}
    for v in ("v1", "v2"):
        m = gm.get(v, {})
        comp = dis = 0
        for var in (m.get("vars") or {}).values():
            for ch in (var.get("chunks") or {}).values():
                comp += ch.get("dup_hours_compared", 0)
                dis += ch.get("dup_hours_disagree", 0)
        gcf[v] = {"n_steps": m.get("n_steps"), "n_hours": m.get("n_hours"), "n_duplicate_hours": m.get("n_duplicate_hours"),
                  "dup_hours_compared": comp, "dup_hours_disagree": dis,
                  "last_day_label": dlabel((m.get("daily") or {}).get("last_day"))}
    out["geoscf"] = gcf
    out["geoscf_v2_changes"] = [{"feature": k, "v1": v["v1"], "v2": v.get("v2")} for k, v in config.GCF_VARS.items()
                                if v.get("v2") != v["v1"]]
    pred = cov.get("predictors") or {}
    out["geoscf_absent_runs"] = [{**x, "from_label": dlabel(x["from"]), "to_label": dlabel(x["to"])}
                                 for x in pred.get("gcf_absent_runs") or []]
    out["fire_outages"] = [{**x, "from_label": dlabel(x["from"]), "to_label": dlabel(x["to"])}
                           for x in pred.get("fire_domain_zero_day_runs") or []]
    out["fire_filters"] = cov.get("fire_filters")
    out["oddities"] = pred.get("oddities")
    stations = st.get("stations") or []
    mism = [{"name": s["name"], "openaq": s.get("country_openaq"), "placed": s["country"]}
            for s in stations if s.get("country_openaq") and s.get("country_openaq") != s["country"]]
    border = [{"name": s["name"], "placed": s["country"]} for s in stations if s.get("coord_flag") == "border"]
    out["station_fixes"] = {"dropped": [{"label": f"an {d['network'].split(' ')[0]} monitor listed in {d.get('locality')}",
                                         "lat": d["lat"], "lon": d["lon"]} for d in st.get("dropped_implausible_coordinates") or []],
                            "border": border, "openaq_country_differs": mism, "rules": st.get("rules")}
    return out


# ── reader sentences, built from the records (they replace frozen wording on the pages) ─────
def reader_findings(C: dict, AR: dict, pct: int) -> dict:
    n = C["G-A1"]["cities"]
    rows = {r["city"]: r for r in C["G-A1"]["per_city"] if r.get("n")}
    neither = [c for c, x in rows.items() if x["rmse_m1"] >= x["rmse_m0"] and x["rmse_m2"] >= x["rmse_m0"]]
    m1 = C["G-A1"]["m1_judged_by_this_rule"]
    out = {}
    g = C["G-A1"]
    out["G-A1"] = (f"The boosted trees had a smaller daily error than GEOS-CF in {of(g['cities_lower'], n)} cities they never "
                   f"saw; across the eight cities, the median cut in error was {pc(g['median_skill'])}. The simple correction "
                   f"did {'as well or better' if m1['median_skill'] >= g['median_skill'] else 'less well'}: smaller in "
                   f"{of(m1['cities_lower'], n)} cities, a median cut of {pc(m1['median_skill'])}."
                   + (f" Neither beat GEOS-CF in {join(neither)}." if neither else ""))
    g = C["G-A2"]
    worse = g["median_gain"] < 0
    out["G-A2"] = (f"The boosted trees {'did not beat' if g['outcome'] != 'agrees' else 'beat'} the simple correction: the simple "
                   f"correction had the smaller error in {word(g['cities_m1_lower'])} of the {word(g['cities'])} cities, and "
                   f"across the cities the boosted trees' error was a median {pc(abs(g['median_gain']))} "
                   f"{'higher' if worse else 'lower'}.")
    g = C["G-A3"]
    ga3 = [x["ga3_ratio"] for x in AR["cleaning"]["rules"] if x["key"] != "registered" and x["ga3_ratio"] is not None]
    out["G-A3"] = (f"In other countries the boosted trees kept about {pc(g['ratio'])} of the gain they showed in Thai provinces "
                   f"they had not seen: a median cut in error of {pc(g['heldout_median_skill'])} abroad against "
                   f"{pc(g['thai_median_skill'])} in {g['thai_units_scored']} Thai provinces. This result depends on how the "
                   f"fault readings are removed: the share ranges from {pc(min(ga3))} to {pc(max(ga3))} across the ways tried.")
    g = C["G-A4"]
    lo, hi = g["threshold"]["city_band"]
    k = g["cities_in_band"]
    out["G-A4"] = (f"The ranges miss far more often than promised. Each is meant to hold the measured value on {pct}% of days; "
                   f"averaged over the cities, they held it on {pc(g['pooled_coverage'])}. "
                   + (f"Only one of the {word(g['cities'])} cities was" if k == 1 else f"{cap(of(k, g['cities']))} cities were")
                   + f" between {pc(lo)} and {pc(hi)}.")
    g = C["G-A5"]
    t = g["top_over_bottom"]
    out["G-A5"] = ((f"Being unlike Thailand did not mark out worse days: " if t <= 1 else
                    f"Being unlike Thailand marked out only somewhat worse days: ")
                   + f"the fifth of days least like the Thai training data had a typical error {t:.2f} times that of the "
                     f"most-alike fifth.")
    g = C["G-A6"]
    bt = AR["before_training"]
    if g["outcome"] == "not_testable":
        out["G-A6"] = W.finding(g)
    else:
        d = g["median_drop"]
        out["G-A6"] = (f"The boosted trees did about as well on days before the Thai training data begins "
                       f"({dlabel(config.BEFORE_TRAINING)}) as after: in {word(g['cities_qualifying'])} cities with enough days on "
                       f"both sides, their error was cut by a median {abs(d) * 100:.0f} points {'more' if d >= 0 else 'less'} "
                       f"before. For the simple correction it was {abs(bt['median_drop_m1']) * 100:.0f} points "
                       f"{'more' if bt['median_drop_m1'] >= 0 else 'less'}.")
    g = C["G-A7"]
    vs = AR["version_switch"]
    out["G-A7"] = (f"The boosted trees' error {'rose' if g['ratio'] >= 1 else 'fell'} by {pc(abs(g['ratio'] - 1))} when GEOS-CF's "
                   f"newer version supplied the inputs: {g['rmse_v2']:.1f} {UG} against {g['rmse_v1']:.1f}, on {g['rows']:,} Thai "
                   f"station-days both versions cover. The simple correction's error {'rose' if vs['ratio'] >= 1 else 'fell'} by "
                   f"{pc(abs(vs['ratio'] - 1))} ({vs['rmse_v2']:.1f} against {vs['rmse_v1']:.1f}).")
    g = C["G-A8"]
    hd = AR["high_days"]
    out["G-A8"] = (f"On days above Thailand's 24-hour standard ({config.EXCEED_UG} {UG}), the boosted trees caught fewer than "
                   f"GEOS-CF: they did better in {of(g['cities_m2_better'], g['cities_qualifying'])} cities with enough such "
                   f"days. Over those cities together their critical success index was {g['pooled_m2']['csi']:.2f} against "
                   f"GEOS-CF's {g['pooled_m0']['csi']:.2f} (1 would be perfect). The simple correction scored "
                   f"{hd['pooled']['m1']['csi']:.2f}.")
    g = C["G-A9"]
    j = g["jakarta"][0]
    out["G-A9"] = (f"A correction for low-cost sensors learned in Bangkok lowered the error at {of(g['lowered'], g['transfer_sensors'])} "
                   f"sensors elsewhere. At Jakarta Marunda it {'raised' if j['rmse_corrected'] > j['rmse_raw'] else 'lowered'} "
                   f"the error, from {j['rmse_raw']:.1f} to {j['rmse_corrected']:.1f} {UG}.")
    g = C["G-A10"]
    out["G-A10"] = (f"For NO2 inside Thailand the same approach beat GEOS-CF's own NO2: in {g['units_scored']} Thai provinces "
                    f"with enough NO2 days, the median cut in error was {pc(g['median_skill'])}.")
    return out


def answer(C: dict, AR: dict, ladder: dict, chosen: dict, first: dict | None, stats: dict, pct: int, lead: dict) -> dict:
    g1, g2, g4 = C["G-A1"], C["G-A2"], C["G-A4"]
    m1 = g1["m1_judged_by_this_rule"]
    n = g1["cities"]
    hd = AR["high_days"]["pooled"]
    fault = f"{DF.AIRNOW_FAULT_UG:.0f}"
    fair = (m1["outcome"] == "agrees")
    opener = "Partly." if fair else "No."
    part1 = (f"Once readings at a monitor's fault value ({fault} {UG}) were removed, the simple correction the dashboard shows cut "
             f"the daily PM2.5 error of GEOS-CF, NASA's air-chemistry model, in {of(m1['cities_lower'], n)} cities outside "
             f"Thailand; across the eight cities, the median cut was {pc(m1['median_skill'])}. The boosted trees did not beat the "
             f"simple correction ({word(g2['cities_m1_lower'])} of the {word(g2['cities'])} cities favoured the simple one).")
    part2 = (f"It cannot yet say honestly how unsure it is. The {pct}% ranges we tested held the measured value on only about "
             f"{pc(g4['pooled_coverage'])} of days outside Thailand, and on days above Thailand's 24-hour standard the shown "
             f"estimate usually reads too low: it flagged {pc(hd['m1']['hit_rate'])} of them.")
    fg1 = next((g for g in (first or {}).get("gates", []) if g["id"] == "G-A1"), None)
    qualifier = (f"Before the fault readings were removed, the first run found this test {fg1['words']['label'].lower()} and would "
                 f"have shown GEOS-CF as it stands." if fg1 and fg1["changed"] else "")
    c = stats["counts"]
    nt = sum(1 for x in C.values() if x["outcome"] == "not_testable")
    tally = (f"Of the {word(len(C))} checks set in advance, {word(c['pass']) if c['pass'] else 'none'} passed, "
             f"{word(c['fail']) if c['fail'] else 'none'} failed and {word(c['disclosed']) if c['disclosed'] else 'none'} "
             f"{'was' if c['disclosed'] == 1 else 'were'} {'inconclusive' if not nt else 'inconclusive or not testable'}.")
    card = (f"{opener} Once a monitor fault value was removed, a simple correction of NASA's GEOS-CF air-chemistry model, trained "
            f"only on Thailand's monitors, cut its daily PM2.5 error in {of(m1['cities_lower'], n)} cities outside Thailand (a "
            f"median cut of {pc(m1['median_skill'])}). It cannot yet say how unsure it is: the ranges tested held the measured "
            f"value on about {pc(g4['pooled_coverage'])} of days, and it reads too low on days above Thailand's 24-hour standard."
            + (f" Before that fix, the first run chose GEOS-CF as it stands." if qualifier else ""))
    lv = next((x for x in AR["level"]["per_city"] if x["city"] == "Hanoi"), AR["level"]["per_city"][0])
    level = (f"Most of the gain is a level correction. GEOS-CF reads {lv['ratio']:.1f} times the measured value in "
             f"{lv['city']} on average, and between {lv['monthly_ratio_min']:.1f} and {lv['monthly_ratio_max']:.1f} times in every "
             f"month; the simple correction scales it down.")
    high = (f"On days above Thailand's 24-hour standard ({config.EXCEED_UG} {UG}), the shown estimate usually reads too low: it "
            f"flagged {pc(hd['m1']['hit_rate'])} of such days. Raw GEOS-CF flagged {pc(hd['m0']['hit_rate'])}, but it reads high "
            f"on most days, clean ones included. Pooled over the {word(AR['high_days']['cities_qualifying'])} cities with enough "
            f"such days, the critical success index was {hd['m1']['csi']:.2f} for the shown estimate against "
            f"{hd['m0']['csi']:.2f} for GEOS-CF (1 would be perfect).")
    no_range = (f"No uncertainty range is shown. The {pct}% ranges we tested held the measured value on only "
                f"{pc(g4['pooled_coverage'])} of days outside Thailand, so they are not a reliable guide.")
    return {"opener": opener, "part1": part1, "part2": part2, "qualifier": qualifier, "tally": tally, "card": card,
            "level": level, "high_days": high, "no_range": no_range,
            "lead_text": " ".join(x for x in (opener, part1, part2) if x), "desc": f"{opener} {part1} {qualifier}".strip()}


EXCEPT = {"all_hours_985": "dropping only the days at 985 in every hour",
          "mean_le_500": "capping the daily mean at 500", "mean_le_300": "capping the daily mean at 300",
          "mean_le_200": "capping the daily mean at 200", "hour_gt_500": "dropping days with any hour above 500",
          "hour_ge_900": "dropping days with any hour at or above 900"}


def name_count(k: str, v: int) -> str:
    return f"{k.split(' (')[0]} {v}"


def fix_disclosure(C: dict, AR: dict, first: dict | None, chosen: dict) -> dict:
    cl = AR["cleaning"]
    rules = {x["key"]: x for x in cl["rules"]}
    pub = rules["published"]
    alt = [x for k, x in rules.items() if k not in ("registered", "published", "plus_other_values")]
    same = [x for x in alt if x["ga1_outcome"] == pub["ga1_outcome"] and x["chosen"] == pub["chosen"]]
    diff = [x for x in alt if x not in same]
    other = rules["plus_other_values"]
    li = cl["left_in"]
    t = AR["timing"]
    changed = [g for g in (first or {}).get("gates", []) if g["changed"]]
    fd = cl["fault_days"]
    return {
        "what": (f"After the first results, one fault in the input data was found and fixed. {fd['total']} held-out station-days "
                 f"carried hourly readings of {cl['fault_value_ug']:.0f} {UG}, {fd['every_hour']} of them in every hour. That is "
                 f"the full-scale value a Met One BAM-1020 monitor stores when a reading is invalid (or off its scale), and here "
                 f"it came from three US embassy and consulate monitors in the AirNow feed: "
                 f"{join([name_count(k, v) for k, v in fd['by_station'].items()])}. Those days had been counted as real "
                 f"readings. They are now left out."),
        "changed": ("Two of the ten outcomes changed: " if len(changed) == 2 else f"{cap(word(len(changed)))} outcomes changed: ")
                   + join([f"“{READER_TITLE.get(g['id'], g['name']).format(pct=W.RANGE_PCT)}” went from {g['words']['label']} to "
                           f"{g['now_words']['label']}" for g in changed]) + ".",
        "same": ("No model, check or pass mark changed; only which days were scored. "
                 f"Before the fix, the rule would have shown GEOS-CF's own number on the dashboard."
                 if first and first.get("chosen") == "m0" else "No model, check or pass mark changed; only which days were scored."),
        "robust": (f"Other ways of removing the value give the same outcome for the first check and the same model"
                   + (f", except {join([EXCEPT.get(x['key'], x['label']) for x in diff])}" if diff else "")
                   + f". The result for another country against a Thai province depends on the choice (share of gain kept "
                     f"{pc(min(x['ga3_ratio'] for x in alt + [pub]))} to {pc(max(x['ga3_ratio'] for x in alt + [pub]))})."),
        "left_in": (f"Other questionable values were left in: {li['heldout_same_value_all_day']:,} held-out days where every hour "
                    f"has the same value, {word(li['heldout_zero_filled'])} days filled with zeros and "
                    f"{word(li['heldout_minus15_floor'])} days at the instrument floor of −15 {UG} (all in "
                    f"{join(list(li['heldout_minus15_floor_by_city']))}); also {li['thai_same_value_all_day']:,} same-value days in "
                    f"the Thai training data. Removing the held-out ones would have raised the scores: the boosted trees' median "
                    f"cut in error would be {pc(other['ga1_median_skill'])} instead of {pc(pub['ga1_median_skill'])}."),
        "timing": {"fix_commit": t["commits"]["data_fix"], "refreeze": next((z for z in t["fingerprints"]
                                                                              if z["frozen"] > (t["commits"]["data_fix"]["time"] or "")), None),
                   "fix_commit_label": when_label(t["commits"]["data_fix"]["time"])},
        "rules": [{"label": x["label"], "rows": x["heldout_rows"], "thai_dropped": x["thai_rows_dropped"],
                   "ga1": W.OUTCOME_WORDS[x["ga1_outcome"]]["label"], "ga1_lower": x["ga1_cities_lower"],
                   "ga1_skill": x["ga1_median_skill"], "m1": W.OUTCOME_WORDS[x["m1_outcome"]]["label"],
                   "m1_skill": x["m1_median_skill"], "chosen": W.RUNGS[x["chosen"]]["name"],
                   "ga3": W.OUTCOME_WORDS[x["ga3_outcome"]]["label"], "ga3_ratio": x["ga3_ratio"]} for x in cl["rules"]],
        "sources": cl["sources"],
    }


def sources_block(AR: dict, live: dict) -> list:
    """OpenAQ's providers as OpenAQ records their licences, then the model and map inputs."""
    used = AR["provenance"]["used"]
    rows = []
    for u in sorted(used, key=lambda z: -(z["training_days"] + z["held_out_days"])):
        credit = None
        if u["agency"].startswith("Singapore National Environment Agency"):
            credit = ("Contains information from the National Environment Agency's regional PM2.5 readings, obtained through "
                      "AirNow and OpenAQ, made available under the terms of the Singapore Open Data Licence version 1.0 "
                      "(https://data.gov.sg/open-data-licence).")
            lic = "Singapore Open Data Licence 1.0 (OpenAQ tags these series US Public Domain because AirNow relays them)"
        elif u["agency"].startswith("Thailand Pollution Control Department (Air4Thai)"):
            lic = ("none recorded by OpenAQ; the Pollution Control Department's own catalogue lists this PM2.5 feed as "
                   "'License not specified', and its station datasets in the same catalogue as Open Data Common")
        else:
            lic = u["licence"]
        rows.append({"agency": u["agency"], "licence": lic, "stations": u["stations"], "training_days": u["training_days"],
                     "held_out_days": u["held_out_days"], "credit": credit})
    openaq = {"id": "openaq", "name": "OpenAQ v3 (ground PM2.5 and NO2)", "url": "https://docs.openaq.org/",
              "licence": "per location, as OpenAQ records it; see the table of providers",
              "what": "Daily means of the hourly values at the monitors in Southeast Asia that OpenAQ archives.",
              "providers": rows,
              "lowcost": "Low-cost sensors: AirGradient under CC BY 4.0, attributed to each owner through the sensor's OpenAQ "
                         "location (linked by id); Clarity under CC0 1.0."}
    feeds = [f for f in live.get("feeds") or [] if f["days"]]
    livesrc = {"id": "live", "name": "Live feeds, archived every hour and never scored",
               "url": "https://moitruongthudo.vn/",
               "licence": "; ".join(f"{f['city']}: {LIVE_SOURCE[f['city']][1]}" for f in feeds if f["city"] in LIVE_SOURCE) or "none shown",
               "what": "; ".join(f"{f['city']}: {LIVE_SOURCE[f['city']][0]}" for f in feeds if f["city"] in LIVE_SOURCE)
                       or "No live feed has a complete day yet."}
    return [openaq, *SOURCES_STATIC, *([livesrc] if feeds else [])]


def public_label(sid: str) -> str:
    if sid not in PUBLIC_LOWCOST_LABELS:
        raise SystemExit(f"low-cost sensor {sid} has no public label; add a neutral label to PUBLIC_LOWCOST_LABELS "
                         f"before anything about it is published")
    return PUBLIC_LOWCOST_LABELS[sid]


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
    AR = load(D, "after_results.json")
    stats = load(D, "stats.json")
    digest = freezes[-1]["digest"]
    for rec in [fit, ladder, chosen, dash, *checks.values()]:
        if rec is None or rec.get("freeze_digest") != digest:
            raise SystemExit("a record is missing or was not computed under the latest fingerprint: run the checks")
    if AR is None or AR.get("freeze_read") != digest:
        raise SystemExit("after_results.json is missing or read another fingerprint: run after/after_results.py")
    for c in checks.values():
        if c["status"] != config.OUTCOME_STATUS[c["outcome"]]:
            raise SystemExit(f"{c['id']}: status does not follow from the outcome")
    OUT.mkdir(parents=True, exist_ok=True)
    built_iso = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    df = data_findings(D)
    # The hourly live-feed recording was paused on 2026-09-26 (no live pipeline runs yet), so no live feed is
    # shown: a page must not describe a recording that has stopped. Set LIVE_SHOWN when a live pipeline runs.
    live = load(D, "live_days.json", {"feeds": []}) if LIVE_SHOWN else {"feeds": [], "archived_not_read": []}
    pct = W.RANGE_PCT
    rung = chosen["rung"]
    prov = AR["provenance"]["stations"]

    # ── the first run, before the data fix, kept beside the current one ──────────────────────
    first = None
    r1 = D / "run1"
    if (r1 / "stats.json").exists():
        s1, ch1, l1 = load(r1, "stats.json"), load(r1, "chosen.json"), load(r1, "ladder.json")
        g1 = {g["id"]: load(r1, f"check_{g['id']}.json") for g in config.GATES}
        first = {"counts": s1["counts"], "chosen": ch1["rung"], "chosen_name": W.RUNGS[ch1["rung"]]["name"],
                 "scored": l1["scored_station_days"],
                 "gates": [{"id": i, "name": x["name"], "outcome": x["outcome"], "words": W.OUTCOME_WORDS[x["outcome"]],
                            "now_words": W.OUTCOME_WORDS[checks[i]["outcome"]], "changed": x["outcome"] != checks[i]["outcome"]}
                           for i, x in g1.items()],
                 "cities": [{k: c.get(k) for k in ("city", "n", "rmse_m0", "rmse_m1", "rmse_m2", "mean_ground")} for c in l1["cities"]]}
        first["n_changed"] = sum(g["changed"] for g in first["gates"])

    # ── checks ────────────────────────────────────────────────────────────────────────────────
    RF = reader_findings(checks, AR, pct)
    decisions = {d["id"]: d for d in DF.DECISIONS}
    m1_beside = {
        "G-A6": f"Simple correction under the same rule: {AR['before_training']['median_drop_m1']:+.2f}.",
        "G-A7": f"Simple correction under the same rule: ratio {AR['version_switch']['ratio']:.2f}.",
        "G-A8": f"Simple correction: critical success index {AR['high_days']['pooled']['m1']['csi']:.2f}, hit rate "
                f"{pc(AR['high_days']['pooled']['m1']['hit_rate'])}.",
    }
    C = []
    for g in config.GATES:
        c = checks[g["id"]]
        e = {k: c.get(k) for k in ("id", "name", "rule", "threshold", "outcome", "status", "not_testable_reason", "computed")}
        e.update(words=W.OUTCOME_WORDS[c["outcome"]], plain={**W.CHECK_PLAIN[g["id"]], **PLAIN_Q.get(g["id"], {})}, finding=W.finding(c).replace("unhealthy days", "days above Thailand's 24-hour standard"),
                 reader_finding=RF[g["id"]], reader_title=READER_TITLE[g["id"]].format(pct=pct), tested=TESTED[g["id"]],
                 m1_beside=m1_beside.get(g["id"]), sensitivities=c.get("sensitivities") or [],
                 runs=[{"computed": h["computed"], "outcome": h["outcome"]} for h in c.get("run_history") or []])
        for k in ("cities_lower", "cities", "median_skill", "m1_judged_by_this_rule", "cities_m2_lower", "cities_m1_lower",
                  "median_gain", "ratio", "heldout_median_skill", "thai_median_skill", "thai_units_scored", "cities_in_band",
                  "pooled_coverage", "rho", "top_over_bottom", "bins", "median_score_by_city", "median_drop",
                  "cities_qualifying", "rows", "stations", "rmse_v1", "rmse_v2", "first", "last", "cities_m2_better",
                  "pooled_m0", "pooled_m2", "pooled_gain", "share_lowered", "transfer_sensors", "lowered", "fits",
                  "units_scored", "units_total", "pooled", "per_city"):
            if k in c:
                e[k] = c[k]
        if g["id"] == "G-A9":
            e["sensors"] = [{**{k: s.get(k) for k in ("brand", "city", "pair_days", "transfer", "rmse_raw", "rmse_corrected",
                                                      "lowered", "why_not")},
                             "label": public_label(s["station_id"]), "openaq_id": s["station_id"]} for s in c.get("sensors") or []]
            e["jakarta"] = [{**{k: s.get(k) for k in ("rmse_raw", "rmse_corrected", "lowered", "pair_days")},
                             "label": public_label(s["station_id"]), "openaq_id": s["station_id"]} for s in c.get("jakarta") or []]
            e["note"] = "Jakarta Marunda's partner monitor is tagged reference by OpenAQ; that has not been verified here."
        if g["id"] in ("G-A3", "G-A10"):
            e["units"] = (c.get("thai_units") or c.get("units") or [])
        C.append(e)
    dump(OUT / "checks.json", C)

    # ── the ladder ────────────────────────────────────────────────────────────────────────────
    L = {"cities": ladder["cities"], "pooled": ladder["pooled_station_days"], "thai_pooled": ladder["thai_pooled"],
         "scored": ladder["scored_station_days"], "removed": ladder["removed_without_m1_terms"],
         "thai_units": sorted(ladder["thai_units"], key=lambda u: -u["n"]), "m1_rule": ladder["m1_rule_outcome"],
         "level": AR["level"]["per_city"]}
    dump(OUT / "ladder.json", L)

    # ── the dashboard's estimates (the shown model, at the monitor with the most valid days in the window) ──
    P = AR["panels"]
    live_feeds = [f for f in live.get("feeds") or [] if f["days"]]
    live_by_city = {f["city"]: {d["date"]: d for d in f["days"]} for f in live_feeds}
    info = {x["city"]: x for x in P["info"]}
    fitpts = {p["point"]: p for p in fit["estimates"]["points"]}
    pts = []
    for p in P["points"] + [fitpts[DF.POINT_ID]]:
        days = P["days"][p["point"]]
        lv = live_by_city.get(p["city"], {})
        for d in days:
            if d["date"] in lv:
                d["live"] = r(lv[d["date"]]["mean"], 1)
        with_est = [d for d in days if d["est"] is not None]
        pv = prov.get(p["point"], {})
        agency = pv.get("agency")
        label = ("city centre, no monitor" if not p.get("monitor") else
                 f"{p['name']} · {agency}" if agency else p["name"])
        if p["name"] == p["city"] or (p.get("monitor") and p["name"].startswith("US Diplomatic Post")):
            label = agency or "monitor"
        inf = info.get(p["city"], {})
        pts.append({"city": p["city"], "country": p["country"], "label": label, "monitor": bool(p.get("monitor")),
                    "station_id": p.get("station_id"), "days": days,
                    "latest": with_est[-1] if with_est else None, "latest_label": dlabel(with_est[-1]["date"]) if with_est else None,
                    "ground_days": sum(1 for d in days if d["ground"] is not None), "live_days": sum(1 for d in days if "live" in d),
                    "last_valid": inf.get("last_valid"), "last_valid_label": dlabel(inf.get("last_valid")),
                    "city_last_valid_label": dlabel(inf.get("city_last_valid"))})
    vals = [v for p in pts for d in p["days"] for v in (d["est"], d["ground"], d.get("live")) if v is not None]
    live_summary = [{"city": f["city"], "source": LIVE_SOURCE.get(f["city"], (f["source"], ""))[0], "days": len(f["days"]),
                     "first_label": dlabel(f["days"][0]["date"]), "last_label": dlabel(f["days"][-1]["date"]),
                     "recent": [{"date": d["date"], "label": dlabel(d["date"]), "mean": r(d["mean"], 1)} for d in f["days"][-7:]]}
                    for f in live_feeds]
    polled = live.get("polled_from")
    E = {"window": P["window"], "first_label": dlabel(P["window"]["first"]), "last_label": dlabel(P["window"]["last"]),
         "rung": rung, "rung_code": W.RUNGS[rung]["code"], "rung_name": W.RUNGS[rung]["name"], "ymax": max(vals) if vals else None,
         "points": pts, "overlap_days": sum(x["live_days"] for x in pts), "live": live_summary,
         "live_polled_label": dlabel(f"{polled[:4]}-{polled[4:6]}-{polled[6:8]}") if polled else None,
         "live_not_shown": [{"feed": FEED_NAMES.get(x["feed"], x["feed"]), "why": x["why"]} for x in live.get("archived_not_read") or []]
                           + [{"feed": f"{f['city']}'s feed", "why": "no complete day yet"} for f in live.get("feeds") or [] if not f["days"]],
         "no_ground_cities": [{"city": x["city"], "last_label": x["last_valid_label"]} for x in pts if x["monitor"] and not x["ground_days"]]}
    dump(OUT / "estimates.json", E)

    # ── summary ───────────────────────────────────────────────────────────────────────────────
    win = P["window"]
    lag = days_between(win["last"], built_iso[:10])
    fr = freezes[-1]
    lead = W.lead(checks, chosen, stats)
    ANS = answer(checks, AR, ladder, chosen, first, stats, pct, lead)
    FIX = fix_disclosure(checks, AR, first, chosen)
    t = AR["timing"]
    S = {"question": question_registered(), "question_short": "Air Across ASEAN", "author": DF.AUTHOR_LINE,
         "answer": ANS, "answer_card": ANS["card"], "lead": {"answer": ANS["card"]}, "counts": stats["counts"],
         "n_checks": len(config.GATES), "n_cities": len(config.HOLDOUT_CITIES), "cities": list(config.HOLDOUT_CITIES),
         "unscored": list(config.UNSCORED_CITIES), "range_pct": pct, "exceed_ug": config.EXCEED_UG,
         "freeze": {"digest": fr["digest"], "short": fr["digest"][:12], "frozen_label": when_label(fr["frozen"]), "freezes": len(freezes)},
         "first_freeze": {"digest": freezes[0]["digest"], "frozen_label": when_label(freezes[0]["frozen"])},
         "timing": {"registration": {**t["commits"]["registration"], "label": when_label(t["commits"]["registration"]["time"])},
                    "decisions": {**t["commits"]["decisions"], "label": when_label(t["commits"]["decisions"]["time"])},
                    "data_fix": {**t["commits"]["data_fix"], "label": when_label(t["commits"]["data_fix"]["time"])},
                    "refreeze_label": when_label(FIX["timing"]["refreeze"]["frozen"]) if FIX["timing"]["refreeze"] else None},
         "prereg_commit": DF.PREREG_COMMIT, "phase_a_commit": DF.PHASE_A_COMMIT,
         "chosen": {**chosen, **W.RUNGS[rung], "m1_words": W.OUTCOME_WORDS[chosen["m1_outcome"]],
                    "m2_words": W.OUTCOME_WORDS[chosen["m2_outcome"]]},
         "rungs": W.RUNGS, "outcome_words": W.OUTCOME_WORDS,
         "status_note": "Each check is marked Agrees (it met the pass mark set in advance), Disagrees (it met the fail mark), "
                        "Inconclusive (in between) or Not testable. Each mark applies only to what that check tested.",
         "checks_intro": "These checks test the boosted-tree model, not the simple correction the dashboard shows. Where the "
                         "simple correction was also measured the same way, its result is given beside the check; those "
                         "figures were added after the results and decide nothing.",
         "tension": "No held-out city's data entered any model fit or tuning. The registered rule for which model the dashboard "
                    "shows does use their scores: it takes the simplest model that passes the first check.",
         "freshness": {"last_estimate": win["last"], "last_estimate_label": dlabel(win["last"]), "built_label": dlabel(built_iso),
                       "lag_days": lag, "v1_last_label": df["geoscf"]["v1"]["last_day_label"],
                       "v2_last_label": df["geoscf"]["v2"]["last_day_label"], "window_days": DF.ESTIMATE_DAYS},
         "rows": fit["rows"], "scored": ladder["scored_station_days"], "removed": ladder["removed_without_m1_terms"],
         "pooled": ladder["pooled_station_days"], "before_training_label": dlabel(config.BEFORE_TRAINING),
         "does_not_show": [DOES_NOT_SHOW_READER.get(k, t) for k, t in enumerate(W.DOES_NOT_SHOW)]
                          + [f"The estimates shown caught about {pc(AR['high_days']['pooled']['m1']['hit_rate'])} of days above "
                             f"Thailand's 24-hour standard."],
         "single_monitor": {"n": len(AR["provenance"]["single_monitor_cities"]), "of": len(config.HOLDOUT_CITIES),
                            "cities": AR["provenance"]["single_monitor_cities"]},
         "airnow_fault_ug": DF.AIRNOW_FAULT_UG, "fix": FIX, "first_run_record": first,
         "fault_changed_count": first["n_changed"] if first else 0,
         "wording_note": "Two later corrections changed only the wording on the pages; no number or outcome changed.",
         "credits_measured": "Measured values: Thailand's Pollution Control Department (Air4Thai) and Hanoi's city monitoring "
                             "network, through OpenAQ.",
         "revisions": [{"id": x["id"], "date": x["date"], "change": x["change"]} for x in DF.AMENDMENTS if x["id"] != "A1"]}
    dump(OUT / "summary.json", S)

    # ── the technical article ─────────────────────────────────────────────────────────────────
    vt = AR["vientiane"]
    A = {"rules_registered": [{"id": g["id"], "name": g["name"], "rule": g["rule"], "threshold": g["threshold"]}
                              for g in config.GATES],
         "prereg_commit": DF.PREREG_COMMIT,
         "data_rules": {"min_hours": config.MIN_HOURS, "folds": config.THAI_FOLDS},
         "model": {"m1_terms": ["intercept", *config.M1_TERMS], "m1_beta": fit["m1"]["beta"], "m1_rows": fit["m1"],
                   "features": config.M2_FEATURES, "n_features": sum(len(v) for v in config.M2_FEATURES.values()),
                   "params": {k: v for k, v in config.M2_PARAMS.items() if k not in ("verbose", "num_threads", "deterministic")},
                   "early_stop": config.EARLY_STOP, "n_estimators": fit["m2"]["n_estimators"],
                   "best_iterations": fit["m2"]["best_iterations"],
                   "gain_top": [{"feature": k, "share": r(v, 4)} for k, v in list(fit["m2"]["gain_share"].items())[:12]],
                   "range": fit["range"], "unlike": fit["unlike"], "no2": fit["no2"], "ood": config.OOD, "rows": fit["rows"],
                   "flag_percentile": DF.FLAG_PERCENTILE},
         "estimate_points": [{"city": p["city"], "label": p["label"], "station_id": p["station_id"],
                              "last_valid_label": p["last_valid_label"]} for p in pts],
         "decisions": [{"id": d["id"], "text": DECISION_READER.get(d["id"]) or reader(d["text"])} for d in DF.DECISIONS],
         "disclosed": reader(list(config.DISCLOSED)), "prereg_text": reader(prereg_text()),
         "fingerprints": [{"label": when_label(z["frozen"]), "digest": z["digest"], "n_code": z.get("n_code"),
                           "n_inputs": z.get("n_inputs"),
                           "role": ("before any model was fitted" if k == 0 else "after the fix to the input data"
                                    if z["digest"] == (FIX["timing"]["refreeze"] or {}).get("digest") else
                                    "current" if k == len(freezes) - 1 else None)}
                          for k, z in enumerate(freezes)],
         "does_not_show": S["does_not_show"], "data": df, "sources": sources_block(AR, live), "references": REFERENCES,
         "v1v2_overlap": config.V1V2_OVERLAP, "exceed_ug": config.EXCEED_UG, "fire_ring_km": max(config.FIRE_RINGS_KM),
         "vientiane": vt, "city_bootstrap": AR["city_bootstrap"],
         "firms_probe": AR["firms_probe"]["results"], "level": AR["level"]["per_city"], "high_days": AR["high_days"],
         "version_switch": AR["version_switch"], "before_training": AR["before_training"],
         "reproduce": {"make": "make stations ground geoscf power fires static assemble coverage points freeze fit checks validate live export",
                       "cmd": "uv run python after/after_results.py", "commands": "uv run python hero.py; uv run python tile.py",
                       "dir": "cases/air-asean/pipeline"}}
    dump(OUT / "article.json", A)
    print(f"  exported {len(C)} checks, {len(pts)} panels, lag {lag} days; chosen {W.RUNGS[rung]['code']}")


if __name__ == "__main__":
    main()
