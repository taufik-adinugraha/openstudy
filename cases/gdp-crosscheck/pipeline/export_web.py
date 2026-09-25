"""Lay the published records out for the three pages: web/src/data/*.json.

Reads only what checks.py and validate.py wrote (data/check_<id>.json, data/stats.json,
data/context.json, data/portwatch_panel.json) and the registered rules in config.py, so every figure
a page shows comes from a pipeline record; no page types a number. Computes nothing a verdict
depends on (freeze.py leaves this file out of the fingerprint for that reason) — it only selects,
renames and rounds nothing: values are passed through at full precision and the pages format them.

Refuses to export if validate.py has not published a record for every gate, or if a check's
status does not follow from its outcome.
"""

from __future__ import annotations

import json

from caveats import CANNOT_TELL
from config import DATA, DISCLOSED, GATES, OUTCOME_STATUS, PORTWATCH, ROOT, SECTOR_PAIRS, TRAIN, EXCLUDED, TEST_FROM

OUT = ROOT / "web" / "src" / "data"
PREREG = "db2405c"          # the commit that fixed the pass marks (a label, not a figure)

# How each outcome word is said on the pages. The registered words are kept; the plain gloss is
# the wording rule in config.py.
OUTCOME_WORDS = {
    "agrees": {"label": "Agrees", "mark": "=", "gloss": "the evidence moves with the official figure"},
    "disagrees": {"label": "Disagrees", "mark": "≠",
                  "gloss": "the evidence and the official figure part company here"},
    "inconclusive": {"label": "Inconclusive", "mark": "?", "gloss": "the evidence cannot settle it either way"},
}

PLAIN_NAMES = {
    "G-G1": {"what": "Factory output", "sector": "manufacturing outside oil and gas",
             "evidence": "the production index of large and medium factories"},
    "G-G2": {"what": "Port cargo", "sector": "sea transport",
             "evidence": "cargo handled at five main ports"},
    "G-G3": {"what": "Electricity", "sector": "electricity and gas supply",
             "evidence": "electricity delivered to customers"},
    "G-G4": {"what": "Mining output", "sector": "coal mining and metal-ore mining",
             "evidence": "tonnes of coal and of nickel ore mined"},
    "G-G5": {"what": "Provinces", "sector": "growth in each province",
             "evidence": "growth in each province's electricity use"},
    "G-G6": {"what": "Household spending", "sector": "household consumption in each province",
             "evidence": "spending per person in the national household survey"},
    "G-G7": {"what": "Partners' trade records", "sector": "exports",
             "evidence": "what Indonesia's trading partners record as imports from Indonesia"},
    "G-G8": {"what": "Steadiness", "sector": "manufacturing and sea transport",
             "evidence": "the spread of the two quarterly indicators"},
}

SOURCES = [
    {"id": "bps-api", "name": "BPS (Statistics Indonesia) Web API", "url": "https://webapi.bps.go.id/developer/",
     "what": "Official GDP by industry (var 65) and its growth (var 104), GDP by expenditure (vars 1955, 1956), "
             "provincial GDP (vars 2267, 2268, 533, 534) and provincial growth (var 291); the indicator tables: "
             "port cargo (vars 68, 2348), factory production index (vars 2077, 2084), electricity distributed "
             "(var 859), PLN sales (var 314), mining output (var 508), vehicles (var 57)."},
    {"id": "bps-945", "name": "BPS static table 945: average monthly spending per person by province (Susenas)",
     "url": "https://webapi.bps.go.id/developer/", "what": "Household survey spending per person, March round, "
             "2011 onward, read through the Web API's static-table view."},
    {"id": "comtrade", "name": "UN Comtrade public API", "url": "https://comtradeplus.un.org/",
     "what": "Every reporter's imports from Indonesia and Indonesia's exports to the world, goods, annual, "
             "totals (endpoint https://comtradeapi.un.org/public/v1/preview/C/A/HS)."},
    {"id": "portwatch", "name": "IMF PortWatch", "url": "https://portwatch.imf.org/",
     "what": f"Daily port calls and AIS-estimated trade volume for Indonesian ports, from 2019 "
             f"(ArcGIS layer {PORTWATCH['daily']})."},
    {"id": "statsmodels", "name": "statsmodels", "url": "https://www.statsmodels.org/",
     "what": "Least-squares fits and Newey-West standard errors."},
]

REFERENCES = [
    {"id": "newey-west", "text": "Newey, W.K. & West, K.D. (1987). A simple, positive semi-definite, "
     "heteroskedasticity and autocorrelation consistent covariance matrix. Econometrica 55(3), 703–708.",
     "url": "https://doi.org/10.2307/1913610"},
    {"id": "spearman", "text": "Spearman, C. (1904). The proof and measurement of association between two things. "
     "American Journal of Psychology 15(1), 72–101.", "url": "https://doi.org/10.2307/1412159"},
    {"id": "deaton", "text": "Deaton, A. (2005). Measuring poverty in a growing world (or measuring growth in a "
     "poor world). Review of Economics and Statistics 87(1), 1–19.",
     "url": "https://doi.org/10.1162/0034653053327612"},
    {"id": "fisman-wei", "text": "Fisman, R. & Wei, S.-J. (2004). Tax rates and tax evasion: evidence from "
     "“missing imports” in China. Journal of Political Economy 112(2), 471–496.",
     "url": "https://doi.org/10.1086/381476"},
    {"id": "baci", "text": "Gaulier, G. & Zignago, S. (2010). BACI: International trade database at the "
     "product-level. The 1994–2007 version. CEPII Working Paper 2010-23.",
     "url": "http://www.cepii.fr/CEPII/en/publications/wp/abstract.asp?NoDoc=2726"},
]


def load(name: str):
    return json.loads((DATA / name).read_text())


def trim_series(rows, keys):
    return [{k: r.get(k) for k in keys} for r in rows]


def main() -> None:
    stats = load("stats.json")
    by_id = {g["id"]: g for g in stats["gates"]}
    missing = [g["id"] for g in GATES if by_id.get(g["id"], {}).get("status") in (None, "pending")]
    if missing:
        raise SystemExit(f"no published result for {missing}: run `make checks validate` first")
    ctx = load("context.json")
    pw = load("portwatch_panel.json")
    checks = []
    for g in GATES:
        r = load(f"check_{g['id']}.json")
        if r["status"] != OUTCOME_STATUS[r["outcome"]] or r["status"] != by_id[g["id"]]["status"]:
            raise SystemExit(f"{g['id']}: status does not follow from outcome, or differs from stats.json")
        rec = {"id": r["id"], "name": r["name"], "rule": g["rule"], "threshold": g["threshold"],
               "outcome": r["outcome"], "status": r["status"], "words": OUTCOME_WORDS[r["outcome"]],
               "plain": PLAIN_NAMES[r["id"]], "pair": SECTOR_PAIRS.get(r["id"]), "caveats": r["caveats"],
               "deviation": r.get("deviation"), "numbers": by_id[g["id"]]["numbers"]}
        if "fit" in r:
            rec.update({"fit": r["fit"], "test": {k: v for k, v in r["test"].items() if k != "periods"},
                        "margin_pp": r["margin_pp"], "freq": r["freq"], "lags": r["lags"],
                        "official_item": r.get("official_item"), "indicator_info": r.get("indicator_info"),
                        "series": trim_series(r["series"], ("period", "year", "q", "set", "official",
                                                            "indicator", "fitted", "gap"))})
            if "sensitivity" in r:
                rec["sensitivity"] = {k: {"what": v["what"], "outcome_if_it_decided": v["outcome_if_it_decided"],
                                          "fit": v["fit"], "test": {x: y for x, y in v["test"].items() if x != "periods"}}
                                      for k, v in r["sensitivity"].items()}
        if "clauses" in r:
            rec["clauses"] = {k: {"outcome": c["outcome"], "words": OUTCOME_WORDS[c["outcome"]],
                                  "fit": c["fit"], "margin_pp": c["margin_pp"], "freq": c["freq"], "lags": c["lags"],
                                  "test": {x: y for x, y in c["test"].items() if x != "periods"},
                                  "official_item": c["official_item"], "indicator_info": c["indicator_info"],
                                  "series": trim_series(c["series"], ("period", "year", "q", "set", "official",
                                                                      "indicator", "fitted", "gap"))}
                              for k, c in r["clauses"].items()}
        for k in ("median_rho_test", "median_rho_train", "test_years", "train_years", "province_rule", "holes",
                  "share_in_band", "n_provinces", "n_in_band", "national", "band", "years_outside", "n_outside",
                  "panel_size", "panel_years", "panel_share_of_all_2019", "ratio_floor", "pairs", "source"):
            if k in r:
                rec[k] = r[k]
        if "years" in r:           # G-G5
            rec["years"] = r["years"]
        if "provinces" in r:       # G-G6
            rec["provinces"] = r["provinces"]
        if r["id"] == "G-G7":
            rec["series"] = r["series"]
        checks.append(rec)
    counts = {o: sum(1 for c in checks if c["outcome"] == o) for o in OUTCOME_WORDS}
    fr = stats["freeze"]
    summary = {
        "question": "Does Indonesia's official growth agree with independent evidence?",
        "n_checks": len(checks), "counts": counts,
        "results": [{"id": c["id"], "name": c["name"], "outcome": c["outcome"], "status": c["status"]} for c in checks],
        "freeze": {"digest": fr["digest"], "short": fr["digest"][:16], "frozen": fr["frozen"], "freezes": fr["freezes"]},
        "prereg_commit": PREREG, "windows": {"train": list(TRAIN), "excluded": list(EXCLUDED), "test_from": TEST_FROM},
        "context": ctx,
    }
    meta = {"outcome_words": OUTCOME_WORDS, "outcome_status": OUTCOME_STATUS, "cannot_tell": CANNOT_TELL,
            "disclosed": list(DISCLOSED), "sources": SOURCES, "references": REFERENCES,
            "gates": [{"id": g["id"], "name": g["name"], "rule": g["rule"], "threshold": g["threshold"]} for g in GATES]}
    OUT.mkdir(parents=True, exist_ok=True)
    for name, doc in (("checks.json", checks), ("summary.json", summary), ("meta.json", meta),
                      ("portwatch.json", pw)):
        (OUT / name).write_text(json.dumps(doc, indent=1, ensure_ascii=False) + "\n")
    print(f"  exported {len(checks)} checks to {OUT.relative_to(ROOT.parents[1])}: "
          + ", ".join(f"{k} {v}" for k, v in counts.items()))


if __name__ == "__main__":
    main()
