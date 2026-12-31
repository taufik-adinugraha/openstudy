"""The GDP main page's data, from the records of spec revamp-2026-10.md (commit 94d8b46). Presentation only.

Reads the check and measure records (data/revamp/checks/, data/revamp/measures/), the tidy tables (official/, shadow/,
who/, gg_2026-10/) and the registered honest explanations (the spec's own section, and pipeline/caveats.py for the
eight cross-checks), and writes web/src/data/revamp/:

    checks.json     each check's outcome and the values the page shows
    measures.json   the measures' values (no pass mark)
    series.json     chart series from the tidy tables
    provinces.json  the province finder: growth, output per person, poverty and share of the economy, 2010-2025
    meta.json       data windows, vintages, names, and the honest explanations the page shows first

Rules, fixed before this file was written:
  - no record's `notes` or `inputs` text, and no pass-mark text, reaches page data; numbers the page needs from a pass
    mark (its thresholds) are parsed here and exported as numbers;
  - nothing that reads a result "as if the gate had passed": with G-S0 failed, G-S1 and G-S2 export their outcome and
    the failed gate only, never their years inside a band or their ratios; the G-S1 test-window band is not exported;
    the finer breakdown of G-M1 exports no outcome of its own;
  - CELIOS's figures and BPS's unconfirmed middle-class counts are not exported here (outside facts go through
    pipeline/revamp_context.py).

The world peers' growth (World Bank WDI NY.GDP.MKTP.KD.ZG, CC BY 4.0) is the response the history research saved on
25 October 2026, the same file M-12 read (its SHA-256 is checked against M-12's record); it is copied into
data/revamp/raw/official/wdi/ once.

    .venv/bin/python pipeline/revamp_export.py
"""
from __future__ import annotations

import csv
import hashlib
import json
import math
import re
import shutil
import statistics
import sys
from collections import defaultdict
from pathlib import Path

CASE = Path(__file__).resolve().parents[1]
REV = CASE / "data" / "revamp"
OUT = CASE / "web" / "src" / "data" / "revamp"
SPEC = CASE / "spec" / "revamp-2026-10.md"
RESEARCH_WDI = Path("/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/"
                    "scratchpad/gdp-research/history/raw/wdi_NY.GDP.MKTP.KD.ZG.json")
WDI7 = REV / "raw" / "official" / "wdi" / "wdi_7_NY.GDP.MKTP.KD.ZG.json"
NEVER_KEYS = {"notes", "inputs", "pass_mark", "how", "note", "reason", "why", "honest_explanations_in_spec",
              "outcome_if_it_were_decisive", "reading_if_gate_had_passed"}

PEERS = [("IDN", "Indonesia"), ("VNM", "Viet Nam"), ("PHL", "the Philippines"), ("MYS", "Malaysia"),
         ("THA", "Thailand"), ("IND", "India"), ("CHN", "China")]
INDUSTRY = {"11000": "Farming, forestry and fishing", "12000": "Mining and quarrying", "13000": "Manufacturing",
            "14000": "Electricity and gas", "15000": "Water and waste", "16000": "Construction",
            "17000": "Trade and vehicle repair", "18000": "Transport and storage", "19000": "Hotels and restaurants",
            "20000": "Information and communication", "21000": "Finance and insurance", "22000": "Real estate",
            "23000": "Business services", "24000": "Public administration and defence", "25000": "Education",
            "26000": "Health and social work", "27000": "Other services"}
ISLAND = {"Sumatra": "Sumatra", "Java": "Java", "Bali-Nusa Tenggara": "Bali and Nusa Tenggara",
          "Kalimantan": "Kalimantan", "Sulawesi": "Sulawesi", "Maluku-Papua": "Maluku and Papua"}
PROVINCE = {"11": "Aceh", "12": "North Sumatra", "13": "West Sumatra", "14": "Riau", "15": "Jambi",
            "16": "South Sumatra", "17": "Bengkulu", "18": "Lampung", "19": "Bangka Belitung Islands",
            "21": "Riau Islands", "31": "Jakarta", "32": "West Java", "33": "Central Java", "34": "Yogyakarta",
            "35": "East Java", "36": "Banten", "51": "Bali", "52": "West Nusa Tenggara", "53": "East Nusa Tenggara",
            "61": "West Kalimantan", "62": "Central Kalimantan", "63": "South Kalimantan", "64": "East Kalimantan",
            "65": "North Kalimantan", "71": "North Sulawesi", "72": "Central Sulawesi", "73": "South Sulawesi",
            "74": "Southeast Sulawesi", "75": "Gorontalo", "76": "West Sulawesi", "81": "Maluku",
            "82": "North Maluku", "91": "West Papua and Southwest Papua",
            "94": "Papua, with Central, Highland and South Papua"}
# the provinces BPS split in 2022, merged back into their 2015 parents (D-G7): BPS codes of the parts
MERGED = {"91": ["91", "92"], "94": ["94", "95", "96", "97"]}


def rd(p: Path):
    return json.loads(p.read_text())


def rows(p: Path) -> list[dict]:
    with open(p, newline="") as f:
        return list(csv.DictReader(f))


def num(x):
    try:
        v = float(x)
    except (TypeError, ValueError):
        return None
    return None if math.isnan(v) else v


def r(x, d=4):
    return None if x is None else round(float(x), d)


def clean(o):
    """Drop every text field a page must not carry (notes, inputs, pass-mark text, readings)."""
    if isinstance(o, dict):
        return {k: clean(v) for k, v in o.items() if k not in NEVER_KEYS}
    if isinstance(o, list):
        return [clean(v) for v in o]
    return o


def check(cid: str) -> dict:
    return rd(REV / "checks" / f"{cid}.json")


def measure(mid: str) -> dict:
    return rd(REV / "measures" / f"{mid}.json")


def floats_in(text: str) -> list[float]:
    return [float(x) for x in re.findall(r"(?<![\w.])(\d+(?:\.\d+)?)", text)]


# ── the registered honest explanations ───────────────────────────────────────────────────────────────────────────
def spec_explanations() -> dict[str, list[str]]:
    """The spec's 'Honest explanations, written now' section, as {check id: [sentences]}."""
    text = SPEC.read_text()
    sec = text.split("## Honest explanations, written now", 1)[1].split("\n## ", 1)[0]
    out: dict[str, list[str]] = {}
    cur = None
    for line in sec.splitlines():
        m = re.match(r"^- \*\*(G-[A-Z]\d+):\*\*\s*(.*)$", line)
        if m:
            cur = m.group(1)
            out[cur] = [m.group(2).strip()] if m.group(2).strip() else []
            continue
        if cur is None or not line.strip():
            continue
        if re.match(r"^  - ", line):
            out[cur].append(line.strip()[2:].strip())
        elif line.startswith("  ") and out[cur]:
            out[cur][-1] += " " + line.strip()
    return out


def caveat_explanations() -> dict:
    sys.path.insert(0, str(CASE / "pipeline"))
    from caveats import CAVEATS  # noqa: E402  (registered before any check ran; frozen with the code)
    return {gid: {"measures": c["measures"], "not_covered": c["not_covered"], "explanations": c["explanations"]}
            for gid, c in CAVEATS.items()}


# ── checks ───────────────────────────────────────────────────────────────────────────────────────────────────────
def export_checks() -> dict:
    out = {}
    m1 = check("G-M1")
    by = m1["by_year"]
    th = floats_in(m1["pass_mark"])          # "within 0.3 ... <= 0.15 ... beyond 0.5 ... > 0.3"
    others = [abs(b["gap_pp"]) for b in by if b["year"] != m1["value"]["year_of_max"]]
    out["G-M1"] = {"status": m1["status"], "outcome": m1["outcome"], **clean(m1["value"]),
                   "max_abs_gap_other_years_pp": r(max(others)),
                   "thresholds": {"agree_each_pp": th[0], "agree_mean_pp": th[1], "disagree_each_pp": th[2],
                                  "disagree_mean_pp": th[3]},
                   "by_year": [{"year": b["year"], "official": r(b["official_growth_pct"]),
                                "official_published": b["official_published_pct"],
                                "chain": r(b["chain_linked_growth_pct"]), "gap": r(b["gap_pp"])} for b in by],
                   "volume_index_2025": clean(m1["volume_index_2025_2010_eq_100"])}

    m2 = check("G-M2")
    out["G-M2"] = {"status": m2["status"], "outcome": m2["outcome"],
                   "criteria_met": all(m2["criteria"].values()), "M7": m2["value"]["M7"], "Q": m2["value"]["Q"],
                   "quarters": [{"q": k, "qoq_sa_pct": r(v["qoq_growth_sa_pct"], 3),
                                 "qoq_sa_annualised_pct": r(v["qoq_growth_sa_annualised_pct"], 3),
                                 "yoy_pct": r(v["yoy_growth_unadjusted_pct"], 3)}
                                for k, v in m2["latest_quarters"].items()]}

    m3 = check("G-M3")
    also = m3["also_2022Q1_2026Q2"]
    out["G-M3"] = {"status": m3["status"], "outcome": m3["outcome"], "value": m3["value"],
                   "p90": m3["band"]["p90_pp"], "p97_5": m3["band"]["p97_5_pp"], "median": m3["band"]["median_pp"],
                   "record_min": m3["record_2011_2019"]["min_pp"], "record_max": m3["record_2011_2019"]["max_pp"],
                   "window": list(m3["decisive_window"].keys()),
                   "window_parts": m3["decisive_window_parts_mean_pp"],
                   "rolling": [{"end": x["window_end"], "mean": x["four_quarter_mean_pp"]}
                               for x in also["rolling_four_quarter_means_vs_band"]],
                   "quarterly": [{"q": k, "pp": v} for k, v in also["quarterly_contribution_pp"].items()]}

    s0 = check("G-S0")
    need = float(re.search(r">=\s*(\d+(?:\.\d+)?)", s0["pass_mark"]).group(1))
    train = [x for x in rows(REV / "shadow" / "index_annual.csv") if x["window"] == "train"]
    out["G-S0"] = {"status": s0["status"], "outcome": s0["outcome"], "loo_r2": r(s0["value"]), "need": need,
                   "series": s0["series_entered_annual"], "pc1_share": r(s0["pc1_variance_share"]),
                   "train_years": [int(train[0]["year"]), int(train[-1]["year"])],
                   # how well the index followed the past: official private-demand growth and the index's
                   # leave-one-year-out reading of it, training years only (the gate's own evidence)
                   "train": [{"year": int(x["year"]), "official": r(num(x["official_pdd_growth"]), 3),
                              "index_loo": r(num(x["official_pdd_growth"]) - num(x["loo_error_train"]), 3)}
                             for x in train]}
    for cid in ("G-S1", "G-S2"):
        c = check(cid)
        out[cid] = {"status": c["status"], "outcome": c["outcome"], "gate": c.get("gate_G-S0")}
    s3 = check("G-S3")
    out["G-S3"] = {"status": s3["status"], "outcome": s3["outcome"]}

    w1 = check("G-W1")
    out["G-W1"] = {"status": w1["status"], "outcome": w1["outcome"], "r": w1["value"],
                   "kept_up_at": float(re.search(r"Kept up:\s*r\s*>=\s*(\d+(?:\.\d+)?)", w1["pass_mark"]).group(1)),
                   "fell_behind_below": float(re.search(r"Fell behind:\s*r\s*<\s*(\d+(?:\.\d+)?)", w1["pass_mark"]).group(1)),
                   "windows": {k: {kk: vv for kk, vv in v.items()} for k, v in w1["windows"].items()}}

    r1 = check("G-R1")
    wm = r1["without_mining_provinces"]
    sig = r1["sigma_convergence"]["sd_log_grdp_pc"]
    out["G-R1"] = {"status": r1["status"], "outcome": r1["outcome"], "slope": r1["value"], "ci": r1["ci"],
                   "p": r(r1["regression"]["p_two_sided"]), "n": r1["regression"]["n"],
                   "without_mining": {"n": wm["n"], "slope": r(wm["slope"], 5), "p": r(wm["p_two_sided"], 3),
                                      "excluded": [PROVINCE.get(code_of(x["province"]), x["province"])
                                                   for x in wm["excluded"]]},
                   "sigma": {"from_year": min(sig), "to_year": max(sig), "from": sig[min(sig)], "to": sig[max(sig)],
                             "change": r1["sigma_convergence"]["change_2010_2025"]}}
    # the mining cut-off is the spec's own (G-R1's row of the checks table: "mining was >= 25% of GRDP in 2010")
    cut = re.search(r"mining was ≥ (\d+)% of GRDP in 2010", SPEC.read_text())
    out["G-R1"]["mining_cut_pct"] = int(cut.group(1)) if cut else None

    r2 = check("G-R2")
    ns = r2["nickel_set"]
    out["G-R2"] = {"status": r2["status"], "outcome": r2["outcome"], "r": r2["value"], "ci": r2["ci"],
                   "threshold": float(re.search(r"r\s*>=\s*(\d+(?:\.\d+)?)", r2["pass_mark"]).group(1)),
                   "years": r2["years"],
                   "nickel": {"grdp_pc_growth_pct": ns["grdp_pc_growth_pct"], "spend_pc_growth_pct": ns["spend_pc_growth_pct"],
                              "regencies": [{k: x[k] for k in ("name", "weight", "dlog_grdp_pc", "dlog_spend_pc", "r")}
                                            for x in ns["regencies"]]},
                   "others": {"n": r2["others"]["n"], "median_r": r2["others"]["median_r"],
                              "quartiles": r2["others"]["quartiles_r"]}}

    for i in range(1, 9):
        cid = f"G-G{i}"
        g = check(cid)
        rec = {"status": g["status"], "outcome": g["outcome"], "vintage": g["vintage"],
               "september": {"status": g["september"]["status"], "outcome": g["september"]["outcome"]},
               "unchanged": not g["outcome_changed"], "computed": g["computed_utc"][:10],
               "september_computed": g["september"]["computed_utc"][:10]}
        d = g["details"]
        pm = g["pass_mark"]
        thr = json.JSONDecoder().raw_decode(pm[pm.index("threshold {") + len("threshold "):])[0]
        if cid in ("G-G1", "G-G2", "G-G3"):
            rec.update({"gap_pp": r(g["value"], 3), "ci": [r(x, 3) for x in g["ci"]], "p": r(d["p"], 4),
                        "margin_pp": thr["margin_pp"]})
        if cid == "G-G4":
            rec["clauses"] = {k: d[k]["outcome"] for k in ("coal", "metal_ores")}
            rec["gap_pp"] = {k: r(v, 3) for k, v in g["value"].items()}
            rec["margin_pp"] = thr["margin_pp"]
        if cid == "G-G5":
            rec["median_rho"] = r(g["value"], 3)
        if cid == "G-G6":
            rec.update({"n_in_band": d["n_in_band"], "n_provinces": d["n_provinces"]})
        if cid == "G-G7":
            rec.update({"years_outside": d["years_outside"], "band": {"lo": r(d["band"]["lo"]), "hi": r(d["band"]["hi"]),
                        "years": d["band"]["years"]},
                        "ratio_by_year": {k: r(v) for k, v in d["ratio_by_year"].items()}})
            # The technical article's record of this check at vintage 2026-10, from the pipeline's own full record
            # (the only cross-check whose figures moved since September: partners kept reporting). Every year's
            # ratio and who had reported, the band, and the sensitivities by name and outcome only (they decide
            # nothing); no record's notes. The three largest regular reporters missing, in the reader form the September pages used.
            full = rd(REV / "gg_2026-10" / "check_G-G7.json")
            sys.path.insert(0, str(CASE / "pipeline"))
            from export_web import READER_PARTNERS  # noqa: E402
            cy = full["sensitivities"]["complete_years"]
            rec["detail"] = {
                "band": {"mean": r(full["band"]["mean"]), "sd": r(full["band"]["sd"]), "lo": r(full["band"]["lo"]),
                         "hi": r(full["band"]["hi"]), "k": full["band"]["k"], "years": full["band"]["years"]},
                "test_years": full["test_years"], "years_outside": full["years_outside"], "n_outside": full["n_outside"],
                "reporters_band_min": full["reporters_band_min"], "panel_size": full["panel_size"],
                "panel_years": full["panel_years"],
                "complete_share": cy["complete_share"], "complete_test_years": cy["complete_test_years"],
                "sensitivity_list": [{"what": s["what"], "outcome_if_it_decided": s["outcome_if_it_decided"]}
                                     for s in full["sensitivity_list"]],
                "series": [{"year": x["year"], "role": x["role"], "exports_fob_usd": x["exports_fob_usd"],
                            "partners_all_cif_usd": x["partners_all_cif_usd"], "reporters_all": x["reporters_all"],
                            "ratio_all": r(x["ratio_all"]), "ratio_panel_matched": r(x["ratio_panel_matched"]),
                            "regular_coverage": r(x["regular_coverage"]),
                            "regular_missing": [{"name": READER_PARTNERS.get(m["name"], m["name"])}
                                                for m in (x.get("regular_missing") or [])[:3]]}
                           for x in full["series"]]}
        out[cid] = rec
    return out


def code_of(name: str) -> str:
    for x in rows(REV / "who" / "provinces.csv"):
        if x["province"] == name:
            return x["prov_code"]
    return ""


# ── measures ─────────────────────────────────────────────────────────────────────────────────────────────────────
def export_measures() -> dict:
    out = {}
    m1 = measure("M-1")
    out["M-1"] = {"by_period": m1["annual_growth_pct_by_decile"]}
    m2 = measure("M-2")
    gini = [x for x in rows(REV / "who" / "gini_bps.csv") if x["area"] == "Perkotaan+Perdesaan"]
    out["M-2"] = {"gini": [{"year": int(x["year"]), "period": per(x["period"]), "gini": float(x["gini"])} for x in gini],
                  "bottom40": [{"period": x["period"], "share_pct": x["share_pct"]} for x in m2["bottom40_share"]]}
    m4 = measure("M-4")
    pov = [x for x in rows(REV / "who" / "poverty_bps.csv") if x["area"] == "Jumlah"]
    out["M-4"] = {"pip": m4["pip_headcount_pct"],
                  "national": [{"year": int(x["year"]), "period": per(x["period"]), "pct": float(x["p0_pct"])} for x in pov]}
    m5 = measure("M-5")
    ls = [x for x in rows(REV / "who" / "labour_share.csv")]
    last_actual = max(int(x["year"]) for x in rows(REV / "who" / "wages.csv"))     # 2026 is a model projection
    out["M-5"] = {"wid_last": m5["wid_last"],
                  "labour_share": [{"year": int(x["year"]), "pct": float(x["labour_share_pct"])} for x in ls
                                   if int(x["year"]) <= last_actual]}
    m6 = measure("M-6")
    out["M-6"] = {"share_pct": {ISLAND[k]: v for k, v in m6["island_share_current_pct"].items()},
                  "grdp_pc_thousand": {ISLAND[k]: v for k, v in m6["island_grdp_pc_const2010_thousand"].items()}}
    m7 = measure("M-7")
    out["M-7"] = {"forbes_top50_to_gdp_pct": m7["forbes_top50_to_gdp"]["value_pct"],
                  "forbes_usd_bn": m7["forbes_top50_to_gdp"]["forbes_usd_bn"],
                  "gdp_year": 2025}
    m9 = measure("M-9")
    out["M-9"] = {"period_means": m9["period_means_pp"], "h1_2026": m9["value"]["2026_H1_c_to_c_pp"]}
    m10 = measure("M-10")
    out["M-10"] = {"per_person": m10["value"]["per_person_growth_pct_a_year"]}
    m11 = measure("M-11")
    out["M-11"] = {"windows": m11["value"],
                   "revisions": {k: v for k, v in m11["revisions_first_release_to_current_vintage_2015Q1_2026Q2"].items()
                                 if k in ("quarters", "mean_abs_pp", "max_abs_pp", "share_unrevised_at_two_decimals")}}
    m12 = measure("M-12")
    out["M-12"] = {"periods": {k: {kk: vv for kk, vv in v.items() if kk != "sources_in_range"}
                               for k, v in m12["value"].items()},
                   "largest_single_year_spreads": m12["largest_single_year_spreads_pp"]}
    m13 = measure("M-13")
    out["M-13"] = {"by_period": {k: v["BPS"] for k, v in m13["value"]["by_period"].items()},
                   "annual": m13["value"]["annual_bps"]}
    m14 = measure("M-14")
    out["M-14"] = {"parks": {k: {"label": v["label"], "regency": v["regency"], "area_km2": v["area_km2"],
                                 "lights_2012": v["lights_2012"], "lights_2025": v["lights_2025"]}
                             for k, v in m14["parks"].items()},
                   "lights_years": m14["coverage"]["blackmarble_years"]}
    m15 = measure("M-15")
    out["M-15"] = {"food_vs_rice": m15["value"]["food_crops_vs_usda_rice"],
                   "estate_vs_cpo": m15["value"]["estate_crops_vs_gapki_cpo"]}
    return out


def per(p: str) -> str:
    return "Mar" if "Maret" in p or "Semester 1" in p else "Sep" if "September" in p or "Semester 2" in p else "Year"


# ── chart series ─────────────────────────────────────────────────────────────────────────────────────────────────
def wdi_peers() -> dict:
    if not WDI7.exists():
        WDI7.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(RESEARCH_WDI, WDI7)
    want = next(i for i in measure("M-12")["inputs"] if i["dataset"].startswith("WDI"))["vintage"]["sha256"]
    got = hashlib.sha256(WDI7.read_bytes()).hexdigest()
    if got != want:
        raise SystemExit("the saved WDI response is not the one M-12 read")
    head, data = rd(WDI7)
    by = defaultdict(dict)
    for x in data:
        if x["value"] is not None:
            by[x["countryiso3code"]][int(x["date"])] = x["value"]
    return {"updated": head["lastupdated"], "by": by}


def export_series(checks: dict, wdi: dict) -> dict:
    s = {}
    # the hero: yearly growth since 2001, seven economies
    by = wdi["by"]
    y0, y1 = 2001, max(max(v) for v in by.values())
    years = list(range(y0, y1 + 1))
    sd = {}
    for name, (a, b) in {"2013-2019": (2013, 2019), "2022-2025": (2022, 2025)}.items():
        sd[name] = {iso: r(statistics.stdev([by[iso][y] for y in range(a, b + 1)]), 3) for iso, _ in PEERS}
    calm = [y for y in range(2013, y1 + 1) if y not in (2020, 2021)]
    s["hero"] = {"years": years, "wdi_updated": wdi["updated"],
                 "countries": [{"iso": iso, "name": nm, "values": [r(by[iso].get(y), 3) for y in years]} for iso, nm in PEERS],
                 "steadiness_sd": sd,
                 "range_since_2013": {iso: {"min": r(min(by[iso][y] for y in calm), 3), "max": r(max(by[iso][y] for y in calm), 3)}
                                      for iso, _ in PEERS},
                 "calm_years": [calm[0], calm[-1]], "skipped": [2020, 2021]}
    # first releases, and the run of steady releases around M-11's 2023 window
    fr = rows(REV / "official" / "first_release_growth.csv")
    q = [{"y": int(x["year"]), "q": int(x["quarter"]), "first": float(x["first_release_pct"]),
          "current": num(x["current_vintage_pct"])} for x in fr]
    w = measure("M-11")["value"]
    key = next(k for k in w if k.startswith("2023"))
    lo, hi = w[key]["first_release"]["min_pct"], w[key]["first_release"]["max_pct"]
    a0 = next(i for i, x in enumerate(q) if f"{x['y']} Q{x['q']}" == key.split("-")[0].strip())
    a, b = a0, a0
    while a - 1 >= 0 and lo <= q[a - 1]["first"] <= hi:
        a -= 1
    while b + 1 < len(q) and lo <= q[b + 1]["first"] <= hi:
        b += 1
    s["first_release"] = q
    s["steady_run"] = {"from": f"{q[a]['y']} Q{q[a]['q']}", "to": f"{q[b]['y']} Q{q[b]['q']}", "n": b - a + 1,
                       "lo": lo, "hi": hi, "from_i": a, "to_i": b,
                       "from_year_frac": q[a]["y"] + (q[a]["q"] - 1) / 4, "to_year_frac": q[b]["y"] + (q[b]["q"] - 1) / 4}
    # contributions to growth by year
    ca = rows(REV / "official" / "contributions_annual.csv")
    s["contributions"] = [{"year": int(x["year"]), **{k: r(num(x[k]), 3) for k in
                           ("household", "npish", "government", "gfcf", "inventories", "exports", "imports",
                            "discrepancy", "gdp_growth")}} for x in ca]
    s["contributions_h1_2026"] = {k: r(v, 3) for k, v in measure("M-9")["value"]["2026_H1_c_to_c_pp"].items()}
    # seasonally adjusted quarters (annualised q-o-q) beside the official year-on-year rate
    sa = rows(REV / "official" / "gdp_seasonally_adjusted_x13.csv")
    s["sa_quarters"] = [{"y": int(x["year"]), "q": int(x["quarter"]), "qoq_ann": r(num(x["qoq_growth_sa_annualised_pct"]), 3),
                         "yoy": r(num(x["yoy_growth_unadjusted_pct"]), 3)} for x in sa if x["qoq_growth_sa_annualised_pct"]]
    # sixty years, five sources
    lr = rows(REV / "official" / "long_run_growth_annual_by_source.csv")
    src = ["WDI", "IMF WEO", "PWT 11.0", "Maddison 2023", "BPS"]
    long = []
    for x in lr:
        vals = {k: num(x[k]) for k in src}
        have = [v for k, v in vals.items() if v is not None and k != "BPS"]
        long.append({"year": int(x["year"]), "wdi": r(vals["WDI"], 3), "bps": r(vals["BPS"], 3),
                     "lo": r(min(have), 3) if len(have) > 1 else None, "hi": r(max(have), 3) if len(have) > 1 else None,
                     "n": len(have)})
    s["long_run"] = long
    # investment per point of growth
    s["icor_annual"] = [{"year": int(x["year"]), "icor": r(num(x["bps_icor"]), 3), "share": r(num(x["bps_gfcf_share_pct"]), 3),
                         "growth": r(num(x["bps_real_growth_pct"]), 3)} for x in rows(REV / "official" / "icor_annual.csv")]
    # who gets it
    wg = rows(REV / "who" / "wages.csv")
    s["wages"] = [{"year": int(x["year"]), "real_wage_index": r(num(x["real_wage_index"]), 2),
                   "output_per_worker_index": r(num(x["output_per_worker_index"]), 2),
                   "real_wage_rp": r(num(x["real_wage_2015rp"]), 0),
                   "output_per_worker_m": r(num(x["output_per_worker_million_rp"]), 3)} for x in wg]
    s["farming"] = [{k: (r(v, 3) if isinstance(v, float) else v) for k, v in x.items()
                     if k in ("year", "bps_food_crops_growth", "usda_rice_growth", "bps_estate_crops_growth", "gapki_cpo_growth")}
                    for x in measure("M-15")["value"]["by_year"]]
    isl = rows(REV / "who" / "islands.csv")
    s["islands"] = [{"island": ISLAND[x["island"]], "year": int(x["year"]), "share": r(num(x["share_current_pct"]), 3),
                     "grdp_pc_thousand": r(num(x["grdp_pc_const2010_thousand"]), 1)} for x in isl]
    # the industries, sized by their share of GDP at current prices, latest year
    ind = rows(REV / "official" / "bps_gdp_industry_2010.csv")
    last = max(int(x["year"]) for x in ind if x["period"] == "A" and x["item_code"] == "99003")
    cur = {x["item_code"]: float(x["value"]) for x in ind
           if int(x["year"]) == last and x["period"] == "A" and x["price_basis"] == "current"}
    gdp = cur["99003"]
    s["industries"] = {"year": last, "rows": [{"code": c, "name": n, "share_pct": r(100 * cur[c] / gdp, 3)} for c, n in INDUSTRY.items()],
                       "taxes_share_pct": r(100 * cur["99002"] / gdp, 3)}
    # the nickel parks from space, and their regencies' output and spending
    pk = rows(REV / "who" / "parks.csv")
    parks = {}
    for x in pk:
        p = parks.setdefault(x["park"], {"label": x["label"], "regency": x["regency"], "lights": {}, "heat": {}, "no2": {},
                                         "partial": {}})
        v, yr = num(x["value"]), x["year"]
        if x["measure"] == "night_light_radiance_sum":
            p["lights"][yr] = r(v, 1)
        elif x["measure"] == "heat_detections_snpp":
            p["heat"][yr] = int(v)
        elif x["measure"] == "no2_area_minus_ring_mean_of_months":
            p["no2"][yr] = r(v, 2)
        if x["partial_year"] == "True":
            p["partial"][x["measure"].split("_")[0]] = {"year": yr, "to": x["covers_to"]}
    s["parks"] = parks
    reg = defaultdict(list)
    for x in rows(REV / "who" / "regencies_nickel_series.csv"):
        reg[x["name"]].append({"year": int(x["year"]), "grdp_pc_rp": num(x["grdp_pc_const2010_rp"]),
                               "spend_pc_thousand": num(x["spend_pc_adjusted_thousand_rp"])})
    s["regencies"] = {}
    for name, xs in reg.items():
        xs.sort(key=lambda t: t["year"])
        g0, s0_ = xs[0]["grdp_pc_rp"], xs[0]["spend_pc_thousand"]
        s["regencies"][name] = [{"year": t["year"], "output_index": r(100 * t["grdp_pc_rp"] / g0, 1),
                                 "spend_index": r(100 * t["spend_pc_thousand"] / s0_, 1)} for t in xs]
    return s


# ── the province finder ──────────────────────────────────────────────────────────────────────────────────────────
def poverty_by_province() -> dict:
    """BPS var 192 (poverty rate by province, urban + rural), March where published, else the annual figure.
    From 2024 BPS reports the provinces split in 2022 separately: they are merged back into their 2015 parents,
    weighted by each part's population (the population BPS divides GRDP by, regency table)."""
    raw = REV / "raw" / "who" / "bps" / "0000"
    cell = {}
    for f in sorted(raw.glob("var192_th*.json")):
        d = rd(f)
        if not isinstance(d.get("datacontent"), dict):        # a payload with no cells comes back as an empty list
            continue
        yrs = {t["val"]: int(t["label"]) for t in d.get("tahun") or []}
        for k, v in d["datacontent"].items():
            m = re.match(r"^(\d{4})192(434)(\d{3})(\d{2})$", k)
            if not m or v in ("", None):
                continue
            prov, yr, tt = m.group(1)[:2], yrs.get(int(m.group(3))), int(m.group(4))
            if yr is None:
                continue
            cell[(prov, yr, tt)] = float(v)
    pop = defaultdict(float)
    for x in rows(REV / "who" / "regency_population.csv"):
        if x["population"]:
            pop[(x["code"][:2], int(x["year"]))] += float(x["population"])
    out: dict[str, dict] = defaultdict(dict)
    years = sorted({k[1] for k in cell})
    for yr in years:
        for prov in PROVINCE:
            parts = MERGED.get(prov, [prov]) if yr >= 2024 else [prov]
            vals = []
            for p in parts:
                v = cell.get((p, yr, 61), cell.get((p, yr, 63)))
                if v is None:
                    vals = []
                    break
                vals.append((p, v))
            if not vals:
                continue
            if len(vals) == 1:
                out[prov][yr] = vals[0][1]
            else:
                py = min(yr, max(y for (_, y) in pop))
                wts = [pop.get((p, py), 0.0) for p, _ in vals]
                if all(wt > 0 for wt in wts):
                    out[prov][yr] = round(sum(wt * v for wt, (_, v) in zip(wts, vals)) / sum(wts), 2)
    nat = {}
    for yr in years:
        v = cell.get(("99", yr, 61), cell.get(("99", yr, 63)))
        if v is not None:
            nat[yr] = v
    return {"by_province": out, "national": nat}


def export_provinces(checks: dict) -> dict:
    pr = rows(REV / "who" / "provinces.csv")
    pov = poverty_by_province()
    by = defaultdict(list)
    for x in pr:
        by[x["prov_code"]].append(x)
    years = sorted({int(x["year"]) for x in pr})
    out = []
    tot = defaultdict(lambda: [0.0, 0.0])
    for code, xs in by.items():
        xs.sort(key=lambda t: int(t["year"]))
        lv = {int(t["year"]): float(t["grdp_const2010_bn"]) for t in xs}
        for t in xs:
            tot[int(t["year"])][0] += float(t["grdp_const2010_bn"])
            tot[int(t["year"])][1] += float(t["population"])
        out.append({"code": code, "name": PROVINCE[code], "name_bps": xs[0]["province"], "island": ISLAND[xs[0]["island"]],
                    "mining_2010_pct": r(100 * float(xs[0]["mining_share_2010"]), 1),
                    "growth": [r(100 * (lv[y] / lv[y - 1] - 1), 2) if y - 1 in lv else None for y in years],
                    "grdp_pc_m": [r(float(t["grdp_pc_const2010_thousand"]) / 1000, 2) for t in xs],
                    "share_pct": [r(num(t["share_current_pct_bps"]), 2) for t in xs],
                    "poverty_pct": [pov["by_province"].get(code, {}).get(y) for y in years]})
    out.sort(key=lambda p: p["name"])
    gm1 = {b["year"]: b["official_published"] for b in checks["G-M1"]["by_year"]}
    nat = {"growth": [gm1.get(y) for y in years],
           "grdp_pc_m": [r(1e3 * tot[y][0] / tot[y][1], 2) for y in years],   # all provinces together, same basis
           "poverty_pct": [pov["national"].get(y) for y in years]}
    return {"years": years, "provinces": out, "indonesia": nat}


# ── meta ─────────────────────────────────────────────────────────────────────────────────────────────────────────
def export_meta(series: dict) -> dict:
    v = rd(REV / "official" / "vintage.json")
    sa = series["sa_quarters"][-1]
    exp = spec_explanations()
    cav = caveat_explanations()
    spec = SPEC.read_text()
    buf = re.search(r"buffered by (\d+) km", spec)
    ring = re.search(r"over a (\d+)[–-](\d+) km ring", spec)
    return {"window": {"from": series["hero"]["years"][0], "to": f"{sa['y']} Q{sa['q']}"},
            "parks_method": {"buffer_km": int(buf.group(1)) if buf else None,
                             "ring_km": [int(ring.group(1)), int(ring.group(2))] if ring else None},
            "vintages": {"bps_national_accounts": v["bps"]["65"]["last_update"][:10],
                         "wdi": series["hero"]["wdi_updated"]},
            "explanations": {k: exp[k] for k in exp},
            "cross_check_explanations": cav,
            "spec_commit": re.search(r"commit (\w+)", check("G-M1")["spec"]).group(1)}


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    wdi = wdi_peers()
    checks = export_checks()
    measures = export_measures()
    series = export_series(checks, wdi)
    provinces = export_provinces(checks)
    meta = export_meta(series)
    for name, obj in (("checks", checks), ("measures", measures), ("series", series), ("provinces", provinces),
                      ("meta", meta)):
        (OUT / f"{name}.json").write_text(json.dumps(obj, indent=1, ensure_ascii=False, allow_nan=False) + "\n")
        print(f"  wrote web/src/data/revamp/{name}.json ({(OUT / f'{name}.json').stat().st_size:,} bytes)")
    run = series["steady_run"]
    print(f"  steady run: {run['n']} first releases, {run['from']} to {run['to']}, {run['lo']}-{run['hi']}%")
    print(f"  data window: {meta['window']['from']} to {meta['window']['to']}")


if __name__ == "__main__":
    main()
