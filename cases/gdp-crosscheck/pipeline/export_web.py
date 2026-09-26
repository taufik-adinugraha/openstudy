"""Lay the published records out for the three pages: web/src/data/*.json.

Reads only what checks.py, validate.py and timeline.py wrote (data/check_<id>.json, data/stats.json,
data/context.json, data/portwatch_panel.json, data/timeline.json) and the frozen wording
(wording.py, review_notes.py, caveats.py, config.py), so every figure and every outcome word a page
shows comes from a pipeline record; no page types a number. It computes nothing a verdict depends on
(freeze.py leaves this file out of the fingerprint for that reason): it selects fields, fills the
frozen templates with values from the records, and refuses to export if its tally differs from
stats.json or a status does not follow from its outcome.
"""

from __future__ import annotations

import json

import review_notes as RN
from caveats import CANNOT_TELL
from config import DATA, DISCLOSED, GATES, OUTCOME_STATUS, PORTWATCH, ROOT, SECTOR_PAIRS, TRAIN, EXCLUDED, TEST_FROM
from wording import (CLAUSE_NAME, OUTCOME_WORDS, PLAIN_NAMES, ROLE_WORD, STATUS_NOTE, holds, lead, pc, word)

OUT = ROOT / "web" / "src" / "data"
QUESTION = "Does Indonesia's official GDP growth match evidence collected separately?"
MINUS = "−"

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
     "what": "Every reporter's imports from Indonesia, Indonesia's exports to the world and to each partner, goods, "
             "annual, totals only.", "endpoint": "https://comtradeapi.un.org/public/v1/preview/C/A/HS"},
    {"id": "portwatch", "name": "IMF PortWatch", "url": "https://portwatch.imf.org/",
     "what": "Daily port calls and AIS-estimated trade volume for Indonesian ports, from 2019.",
     "endpoint": PORTWATCH["daily"]},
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
    {"id": "baci", "text": "Gaulier, G. & Zignago, S. (2010). BACI: International trade database at the "
     "product-level. The 1994–2007 version. CEPII Working Paper 2010-23.",
     "url": "http://www.cepii.fr/CEPII/en/publications/wp/abstract.asp?NoDoc=2726"},
]


def load(name: str):
    return json.loads((DATA / name).read_text())


def sg(v: float, d: int = 1) -> str:
    return (MINUS if v < 0 else "+" if v > 0 else "") + f"{abs(v):.{d}f}"


def pct(v: float, d: int = 1) -> str:
    return f"{sg(v, d)}%"


def years_text(ys: list) -> str:
    ys = sorted(set(ys))
    if not ys:
        return ""
    return str(ys[0]) if len(ys) == 1 else (f"{ys[0]}–{ys[-1]}" if ys == list(range(ys[0], ys[-1] + 1))
                                            else ", ".join(map(str, ys)))


def join(xs: list) -> str:
    xs = list(xs)
    return xs[0] if len(xs) == 1 else ", ".join(xs[:-1]) + " and " + xs[-1] if xs else ""


def trim_series(rows, keys):
    return [{k: r.get(k) for k in keys} for r in rows]


SERIES_KEYS = ("period", "year", "q", "set", "role", "official", "indicator", "fitted", "gap")


def weak_text(c: dict) -> str | None:
    d = c.get("descriptors") or {}
    if not d.get("weak"):
        return None
    why = d.get("weak_why", "r2")
    if why == "r2" and "fit" not in c:
        return None                     # a check whose clauses carry their own labels (G-G4)
    if why == "r2":
        return RN.WEAK_WHY["r2"].format(r2=f"{c['fit']['r2']:.3f}")
    if why == "band_half_width":
        h = c["band_half_width"]
        return RN.WEAK_WHY["band_half_width"].format(min=f"{h['min']:.1f}", max=f"{h['max']:.1f}",
                                                    median=f"{h['median']:.1f}")
    return RN.WEAK_WHY[why]


def sector_view(c: dict) -> dict:
    return {"outcome": c["outcome"], "words": OUTCOME_WORDS[c["outcome"]], "fit": c["fit"],
            "margin_pp": c["margin_pp"], "freq": c["freq"], "lags": c["lags"],
            "test": {k: v for k, v in c["test"].items() if k != "periods"},
            "descriptors": c.get("descriptors"), "weak_text": weak_text(c), "windows": c.get("windows"),
            "sensitivities": c.get("sensitivities"), "sensitivity_list": c.get("sensitivity_list"),
            "official_item": c.get("official_item"), "indicator_info": c.get("indicator_info"),
            "series": trim_series(c["series"], SERIES_KEYS)}


def mining_note(g4: dict) -> list:
    ore = g4["clauses"]["metal_ores"]
    rows = {r["year"]: r for r in ore["series"]}
    fitted = [r["year"] for r in ore["series"] if r["role"] == "fitted"]
    pol = [y for y in RN.POLICY_YEARS if y in fitted]
    y_last = max(fitted)
    after = [y for y in (y_last + 1, y_last + 2) if y in rows and rows[y]["official"] is not None]
    vals = dict(n_policy=word(len(pol)).capitalize(), n_fitted=word(len(fitted)),
                policy_years=join([str(y) for y in pol]),
                policy_growth=join([f"{pct(rows[y]['indicator'])} in {y}" for y in pol]),
                g_last_fit=pct(rows[y_last]["official"]), y_last_fit=y_last,
                g_after=join([pct(rows[y]["official"]) for y in after]))
    return [p.format(**vals) for p in RN.POST_RESULT["G-G4"]]


TOTAL_ITEM = "C. PRODUK DOMESTIK BRUTO"      # BPS var 104, the whole economy

# Reader wording (owner, 2026-09-26): the pages speak to a reader, not to whoever built the case. The frozen
# wording (review_notes.py, config.py, checks.py) keeps its sentences; these replacements change only how
# the pages word them, never a number, a year or an outcome. Each is applied to one known string and the
# export refuses to run if that string is not found, so a change in the frozen text cannot slip past.
READER_TIMELINE = (
    ("both loaders needed fixes first (the survey table arrived entity-escaped; the trade service stopped at "
     "500 rows, about 28 reporters)",
     "both downloads had to be repaired first (the survey table's markup arrived garbled; the trade service "
     "returned only its first 500 rows, about 28 reporting countries)"),
    # the review round is not narrated (see main())
    ("After review, Indonesia's exports", "Later, Indonesia's exports"),
)
READER_DISCLOSED = {
    "one sample value from each indicator source, taken to confirm access (proposal, section 3)":
        "one sample value from each indicator source, read only to confirm the download worked",
}
# The proposal is not public; the pages call it the original plan.
READER_DEPARTURES = (
    ("The proposal planned one national index", "The original plan had one national index"),
    ("The registration replaced it with sector pairs", "The registered rules replaced it with sector pairs"),
    ("The proposal said household spending", "The original plan said household spending"),
    ("The proposal's first check said", "The original plan's first check said"),
    ("was not carried into the registration;", "was not carried into the registered rules;"),
    ("A sensitivity leaving out 2022 was added on review; it decides nothing.",
     "A sensitivity leaving out 2022 was added after the results; it decides nothing."),
)
# UN Comtrade's label for Taiwan's trade.
READER_PARTNERS = {"Other Asia, nes": "Taiwan (the UN records it as “Other Asia”)"}
PANEL_NOTE = ("the reading the first published build used as the status (reverted)",
              "the reading first published as this check's result, a departure from the registered rule since "
              "reverted")
PORTWATCH_WHAT = ("too late for the pre-registered train/test split", "too late for the years the lines were fitted on")


def reword(text: str, subs) -> str:
    for old, new in subs:
        if old not in text:
            raise SystemExit(f"reader wording: {old[:60]!r} not found; the frozen text changed")
        text = text.replace(old, new)
    return text


def so_far(raw: dict, ctx: dict, pw: dict) -> dict:
    """The latest year so far: BPS's own total beside the evidence that already reaches that year. It adds
    nothing up; the case has no total of its own. Reads BPS var 104 with the same reader the checks use."""
    import checks as CK
    year = ctx["official_latest_year"]
    g = CK.read(CK.OFF, "gdp_growth_q")
    g = g[(g["item_label_n"] == TOTAL_ITEM) & g["period_label_n"].isin(CK.QUARTERS)]
    g = g.assign(q=g["period_label_n"].map(CK.QUARTERS), year=g["year"].astype(int))

    def rows(cat: str):
        return g[g["cat_label"].str.contains(cat, regex=False) & (g["year"] == year)].sort_values("q")

    yoy_rows, cum = rows("(y-on-y)"), rows("(c-to-c)")
    if not len(yoy_rows):
        raise SystemExit(f"no official total for {year} in var 104")
    last = cum.iloc[-1] if len(cum) else None
    pairs = []
    for cid in ("G-G1", "G-G2"):
        r = raw[cid]
        pairs.append({"id": cid, "name": r["name"], "outcome": r["outcome"], "weak": r["descriptors"]["weak"],
                      "r2_train": r["descriptors"]["r2_train"], "share": ctx["covered_share_by_check"][cid],
                      "rows": [{k: x[k] for k in ("period", "q", "official", "indicator", "fitted", "gap")}
                               for x in r["series"] if x["year"] == year]})
    ends = {"G-G3": raw["G-G3"]["test"]["last_year"],
            "G-G4": max(c["test"]["last_year"] for c in raw["G-G4"]["clauses"].values()),
            "G-G5": max(raw["G-G5"]["test_years"]), "G-G6": max(raw["G-G6"]["test_years"]),
            "G-G7": max(raw["G-G7"]["test_years"])}
    return {"year": year,
            "quarters": [{"label": f"{year} Q{int(r.q)}", "q": int(r.q), "official_total": float(r.value)}
                         for r in yoy_rows.itertuples()],
            "cumulative": None if last is None else {"through": f"{year} Q{int(last.q)}", "value": float(last.value)},
            "pairs": pairs, "ports": [q for q in pw["quarters"] if q["year"] == year],
            "not_yet": [{"id": k, "name": raw[k]["name"], "last_year": int(v)} for k, v in ends.items() if v < year],
            "covered_share_this_year": sum(ctx["covered_share_by_check"][cid] for cid in ("G-G1", "G-G2"))}


def main() -> None:
    stats = load("stats.json")
    by_id = {g["id"]: g for g in stats["gates"]}
    missing = [g["id"] for g in GATES if by_id.get(g["id"], {}).get("status") in (None, "pending")]
    if missing:
        raise SystemExit(f"no published result for {missing}: run `make checks validate` first")
    digest = stats["freeze"]["digest"]
    ctx = load("context.json")
    pw = load("portwatch_panel.json")
    pw["what"] = reword(pw["what"], [PORTWATCH_WHAT])
    tl = load("timeline.json")
    raw = {g["id"]: load(f"check_{g['id']}.json") for g in GATES}
    checks = []
    for g in GATES:
        r = raw[g["id"]]
        if r["status"] != OUTCOME_STATUS[r["outcome"]] or r["status"] != by_id[g["id"]]["status"]:
            raise SystemExit(f"{g['id']}: status does not follow from outcome, or differs from stats.json")
        if r.get("freeze_digest") != digest:
            raise SystemExit(f"{g['id']}: record is from another freeze")
        rec = {"id": r["id"], "name": r["name"], "rule": g["rule"], "threshold": g["threshold"],
               "outcome": r["outcome"], "status": r["status"], "words": OUTCOME_WORDS[r["outcome"]],
               "plain": PLAIN_NAMES[r["id"]], "pair": SECTOR_PAIRS.get(r["id"]), "caveats": r["caveats"],
               "deviation": r.get("deviation"), "numbers": by_id[g["id"]]["numbers"],
               "run_history": r.get("run_history"),
               "descriptors": r.get("descriptors"), "weak_text": None,
               "sensitivity_list": r.get("sensitivity_list"), "sensitivities": r.get("sensitivities"),
               "windows": r.get("windows"), "post_result": None}
        if "fit" in r:
            rec.update(sector_view(r))
            rec["words"] = OUTCOME_WORDS[r["outcome"]]
            if "sensitivity" in r:
                rec["sensitivity"] = {k: {"what": v["what"], "outcome_if_it_decided": v["outcome_if_it_decided"],
                                          "fit": v["fit"], "test": {x: y for x, y in v["test"].items() if x != "periods"}}
                                      for k, v in r["sensitivity"].items()}
        if "clauses" in r:
            rec["clauses"] = {k: {**sector_view(c), "name": CLAUSE_NAME[k]} for k, c in r["clauses"].items()}
        for k in ("median_rho_test", "median_rho_train", "test_years", "train_years", "years_at_or_above_agree",
                  "province_rule", "kaltim_from", "holes_years", "share_in_band", "n_provinces", "n_in_band",
                  "n_provinces_in_accounts", "dropped_provinces", "band_years", "band_half_width", "national", "band",
                  "years_outside", "n_outside", "panel_size", "panel_years", "panel_share_of_all_2019",
                  "regular_reporters", "reporters_band_min", "ratio_floor", "pairs", "base_years", "source",
                  "years", "provinces"):
            if k in r:
                rec[k] = r[k]
        if r["id"] == "G-G7":
            rec["series"] = [{**row, "regular_missing": [{**m, "name": READER_PARTNERS.get(m["name"], m["name"])}
                                                         for m in row.get("regular_missing") or []]}
                             for row in r["series"]]
            sens = {k: dict(v) for k, v in r["sensitivities"].items()}
            sens["panel_over_world"]["note"] = reword(sens["panel_over_world"]["note"], [PANEL_NOTE])
            rec["sensitivities"] = sens
        rec["weak_text"] = rec.get("weak_text") or weak_text(r)
        if r["outcome"] == "disagrees":
            rec["holds"] = holds(r)
        checks.append(rec)
    by = {c["id"]: c for c in checks}
    by["G-G4"]["post_result"] = mining_note(raw["G-G4"])
    by["G-G2"]["post_result"] = RN.POST_RESULT["G-G2"]
    L = lead(list(raw.values()), ctx)
    if L["counts"] != stats["counts"]:
        raise SystemExit(f"export tally {L['counts']} differs from stats.json {stats['counts']}")
    # the checks that carry information, and where they end
    info_ids = [c for c in raw.values() if c.get("fit") and c["outcome"] == "agrees" and not c["descriptors"]["weak"]]
    info_last = max([c["test"]["last_year"] for c in info_ids]
                    + [cl["test"]["last_year"] for c in raw.values() for cl in (c.get("clauses") or {}).values()
                       if cl["outcome"] == "agrees" and not cl["descriptors"]["weak"]])
    prov = ctx["provisional"]
    add = [t.format(info_last=info_last, after=info_last + 1, latest=ctx["official_latest_year"],
                    prov_gdp=years_text(prov["official_gdp"]),
                    prov_ind=years_text(prov["electricity"] + prov["mining"])) for t in RN.CANNOT_TELL_ADD]
    elec_last = raw["G-G3"]["indicator_info"]["years"][1]
    disclosed = [DISCLOSED[i].replace("->", "→") for i in RN.DISCLOSED_KEEP[:2]] \
        + [RN.DISCLOSED_REPLACE.format(elec_last=elec_last)] \
        + [READER_DISCLOSED.get(DISCLOSED[i], DISCLOSED[i]) for i in RN.DISCLOSED_KEEP[2:]]
    departures = [reword(d, [x for x in READER_DEPARTURES if x[0] in d]) for d in RN.DEPARTURES]
    unused = [old for old, _ in READER_DEPARTURES if not any(old in d for d in RN.DEPARTURES)]
    if unused:
        raise SystemExit(f"reader wording: {unused[0][:60]!r} not found; the frozen text changed")
    fr = stats["freeze"]
    fmt_t = lambda s: s[11:16] if s else None      # HH:MM of "YYYY-MM-DD HH:MM:SS"
    timeline = RN.TIMELINE_TEXT.format(
        official_first=fmt_t(tl["official_first"]), indicators_last=fmt_t(tl["indicators_last"]),
        prereg=fmt_t(tl["prereg"]), prereg_commit=tl["prereg_commit"], susenas=fmt_t(tl["susenas"]),
        comtrade=fmt_t(tl["comtrade"]), portwatch=fmt_t(tl["portwatch"]), freeze1=fmt_t(tl["freeze1"]),
        run1=fmt_t(tl["run1"]), partners=fmt_t(tl["partners"]) + f" on {tl['partners'][:10]}" if tl["partners"] else "—",
        freeze2=fmt_t(tl["freeze2"]) if tl["freeze2"] else "—")
    # Pages show the current version only (owner, 2026-09-26): the review round is not narrated. The
    # frozen wording keeps its sentence; the page text drops the phrase. Records keep run_history.
    timeline = reword(timeline, READER_TIMELINE)
    first_day = tl["freeze1"][:10]
    summary = {
        "question": QUESTION, "n_checks": len(checks), "counts": stats["counts"], "lead": L,
        "results": [{"id": c["id"], "name": c["name"], "outcome": c["outcome"], "status": c["status"]} for c in checks],
        "freeze": {"digest": fr["digest"], "short": fr["digest"][:16], "frozen": fr["frozen"], "freezes": fr["freezes"],
                   "first": tl["freezes"][0]},
        "prereg_commit": tl["prereg_commit"], "first_day": first_day,
        "windows": {"train": list(TRAIN), "excluded": list(EXCLUDED), "test_from": TEST_FROM},
        "band_years": ctx["band_years"], "steady_base": ctx["steady_base"], "info_last": info_last,
        "context": ctx, "so_far": so_far(raw, ctx, pw),
    }
    prose = " ".join([QUESTION, L["lead"], STATUS_NOTE, timeline, RN.SHARED_SOURCE["text"]]
                     + [c["plain"]["sector"] + " " + c["plain"]["evidence"] for c in checks]
                     + [x for c in checks for x in c["caveats"]["explanations"]]
                     + [c["caveats"]["not_covered"] for c in checks] + list(CANNOT_TELL) + add + disclosed
                     + departures + (by["G-G4"]["post_result"] or []))
    meta = {"outcome_words": OUTCOME_WORDS, "outcome_status": OUTCOME_STATUS, "status_note": STATUS_NOTE,
            "role_word": ROLE_WORD, "cannot_tell": list(CANNOT_TELL) + add, "disclosed": disclosed,
            "disclosed_registered": list(DISCLOSED), "departures": departures, "shared_source": RN.SHARED_SOURCE,
            "timeline_text": timeline, "timeline": tl, "first_result": tl["run1"][:10],
            "post_result_date": (tl.get("freeze2") or tl["run1"])[:10], "plain_mining": {
                "metal_ores": [p.format(n_fitted=raw["G-G4"]["clauses"]["metal_ores"]["fit"]["n_train"])
                               for p in RN.PLAIN_MINING["metal_ores"]], "coal": RN.PLAIN_MINING["coal"]},
            "sources": SOURCES, "references": REFERENCES, "prose": prose,
            "gates": [{"id": g["id"], "name": g["name"], "rule": g["rule"], "threshold": g["threshold"]} for g in GATES]}
    OUT.mkdir(parents=True, exist_ok=True)
    for name, doc in (("checks.json", checks), ("summary.json", summary), ("meta.json", meta),
                      ("portwatch.json", pw)):
        (OUT / name).write_text(json.dumps(doc, indent=1, ensure_ascii=False) + "\n")
    print(f"  exported {len(checks)} checks to {OUT.relative_to(ROOT.parents[1])}: "
          + ", ".join(f"{k} {v}" for k, v in stats["counts"].items()))
    print("  lead:", L["lead"])


if __name__ == "__main__":
    main()
