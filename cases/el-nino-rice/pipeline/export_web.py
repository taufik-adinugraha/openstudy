"""Export the case's records for its three pages. Runs on the research VM, after validate.py.

Nothing here computes a verdict. Every check was evaluated by its own script and joined by
validate.py into data/stats.json; this reads those records and writes small view models:

  web/src/data/checks.json     every check: its rule as committed, its status, its numbers
  web/src/data/summary.json    the figures the prose quotes (outlook, freeze, paddy, BMKG)
  web/src/data/mechanism.json  45 seasons of Java onset anomaly beside July-September Nino 3.4
  web/src/data/national.json   BPS national production, January-April and the rest of the year
  web/src/data/map.json        Java and Bali regencies as simplified SVG paths, with each
                               regency's 2026/27 onset range (the revised issue) and rain so far
  web/public/data/stats.json   the gate record, exactly as validate.py wrote it (ops/gates reads it)
  web/public/data/outlook_onset_issues.json   the append-only outlook issues, for scoring
  web/public/data/outlook_2026_27.csv         the latest issue as a table, with its caveats

PIHPS ("all rights reserved") is not exported in any form that would rebuild it: after review
(2026-09-26) not even the model's per-month errors, which with the coefficient and the public
import-parity series gave the index back. Only summary statistics and the R-K1 split.

freeze.py lists this file as a page exporter, outside the fingerprint. Before writing, the
fingerprint is recomputed and must equal the freeze the verdicts carry.

BMKG's official outlook (press release, 22 September 2026) is read from the saved page in
data/raw/context/ and its figures parsed out of the text, so none is typed here.
"""

from __future__ import annotations

import csv
import datetime as dt
import html
import io
import json
import re
import shutil

import numpy as np
import pandas as pd

from config import (ALPHA, CLIMATE_NORMAL, DATA, DISCLOSED, GATES, ISSUE_DATES, MIN_CITY_PADDY_HA, ONSET_RULE,
                    ONSET_SENSITIVITY, ROOT)
from definitions import (BALI_PROVINCES, CONLEY_KM, CONLEY_SENSITIVITY_KM, FARMERS, JAVA_PROVINCES,
                         MIN_PADDY_CELLS_HA, NINO_SOURCE, OUTLOOK_DRAWS, PERMUTATIONS, PRICE_FIT_END, PRICE_TEST)
from freeze import fingerprint

SRC = ROOT / "web" / "src" / "data"
PUB = ROOT / "web" / "public" / "data"
SEASON = 2026
PROVINCES = {**JAVA_PROVINCES, **BALI_PROVINCES}
PROVINCE_LABEL = {"DI Yogyakarta": "D.I. Yogyakarta"}          # BPS's spelling
NAME_FIX = {"Karang Asem": "Karangasem", "Gunung Kidul": "Gunungkidul", "Wadung Kedungombo": "Waduk Kedungombo"}

# map geometry: simplification tolerance (degrees) and the smallest island part kept
SIMPLIFY_DEG = 0.008
SIMPLIFY_PROVINCE_DEG = 0.012
MIN_PART_DEG2 = 0.0004
VIEW_W = 1000.0
BREAK_STEP = 15                          # map legend: days later than normal, in steps of this
NOT_REGENCY = ("Waduk", "Wadung", "Hutan")

# Citations: facts about sources, not findings
PREREGISTRATION = {"commit": "e0d59b1", "when": "2026-09-25 13:03 WIB"}
BOUNDARIES = {"name": "HDX COD-AB Indonesia administrative boundaries (OCHA; source BPS)", "licence": "CC BY-IGO",
              "dated": "2020-04-08", "url": "https://data.humdata.org/dataset/cod-ab-idn",
              "note": "simplified for the web"}
BMKG_RELEASE = {"url": "https://www.bmkg.go.id/siaran-pers/bmkg-el-nino-sangat-kuat-sedang-terjadi-musim-hujan-"
                       "2026-2027-diprediksi-datang-lebih-lambat",
                "file": "raw/context/bmkg_siaran_pers_20260922.html", "date": "2026-09-22"}
BPS_TABLES = [
    {"what": "national monthly production (rice and maize)", "table": "var 2345, domain 0000"},
    {"what": "West Java harvested area by regency and month", "table": "var 935, domain 3200"},
    {"what": "East Java harvested area by regency and month", "table": "var 578, domain 3500"},
    {"what": "Central Java harvested area by regency and year", "table": "var 463, domain 3300"},
    {"what": "provincial area and production, annual 2018-2024", "table": "var 1498, domain 0000"},
    {"what": "rural consumer price index (IKRT)", "table": "var 1718, domain 0000"},
    {"what": "farm-gate paddy prices by province", "table": "Statistik Harga Produsen Gabah, editions 2018-2024"},
]


# Reader wording (owner, 2026-09-26): the pages speak to a reader, not to whoever built the case. The frozen
# definitions, config and check files keep their sentences; these change only how the pages word them, never a
# number, a date or an outcome. Each rewrite refuses to run if its source sentence has changed shape.
MONTHS = ("January", "February", "March", "April", "May", "June", "July", "August", "September", "October",
          "November", "December")


def reader_source(s):
    """'NOAA PSL oni.data, cached 2026-08-30 by <path>' -> "NOAA PSL's ONI table (oni.data), downloaded 30 August 2026"."""
    if not isinstance(s, str) or "cached" not in s:
        return s
    m = re.fullmatch(r"NOAA PSL oni\.data, cached (\d{4})-(\d{2})-(\d{2}) by \S+", s)
    if not m:
        raise SystemExit(f"reader wording: unexpected ONI source {s!r}")
    y, mo, d = m.groups()
    return f"NOAA PSL's ONI table (oni.data), downloaded {int(d)} {MONTHS[int(mo) - 1]} {y}"


def reword(text, old: str, new: str):
    if text is None:
        return text
    if old not in text:
        raise SystemExit(f"reader wording: {old[:60]!r} not found; the source sentence changed")
    return text.replace(old, new)


def reader_revision(s):
    """The review round is not narrated: 'revised after review, 2026-09-26: ...' -> 'revised 2026-09-26: ...'."""
    if not s:
        return s
    s = re.sub(r"^revision after review \((\d{4}-\d{2}-\d{2})\)", r"revision of \1", s)
    s = re.sub(r"^revised after review, ", "revised ", s)
    return s.replace(" (definitions, Revision after review)", "")


def k6_first_run(history: list) -> str:
    """G-K6's first-run entry (farmers.py) as a reader sentence; the record keeps the entry as written."""
    m = re.search(r"dropped (.+?) on a name mismatch with the irrigation workbook \(rain-fed-dominant median then "
                  r"([+\-−]?[\d.]+%), same verdict: (\w+)\)", history[0] if history else "")
    if not m:
        raise SystemExit("reader wording: G-K6's first-run entry changed shape")
    prov, med, verdict = m.groups()
    done = {"fail": "failed", "pass": "passed"}.get(verdict, verdict)
    return (f"A first run left out {prov} because its name was spelled differently in the irrigation workbook; "
            f"the check {done} either way (rain-fed-dominant median {med} without it). The result above includes it.")


def r(x, nd=4):
    """Round a number for the page; None and NaN stay None."""
    if x is None:
        return None
    try:
        f = float(x)
    except (TypeError, ValueError):
        return x
    if not np.isfinite(f):
        return None
    return round(f, nd)


def load(name: str):
    return json.loads((DATA / name).read_text())


def write(path, obj) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    text = json.dumps(obj, indent=1, ensure_ascii=False, allow_nan=False)
    path.write_text(text + "\n")
    print(f"  wrote {path.relative_to(ROOT)}  ({len(text) / 1024:.1f} KB)")


def fixname(s: str) -> str:
    return NAME_FIX.get(s, s)


# ── the freeze ──────────────────────────────────────────────────────────────────────
def verified_freeze(stats: dict) -> dict:
    digest, _ = fingerprint()
    frozen = stats["freeze"]["digest"]
    if digest != frozen:
        raise SystemExit(f"code or inputs moved since freeze {frozen[:8]} (now {digest[:8]}); "
                         "the verdicts on disk were not computed from what is here")
    history = load("freeze.json")
    last = history[-1]
    return {"digest": frozen, "short": frozen[:8], "frozen": stats["freeze"]["frozen"], "records": len(history),
            "note": reader_revision(last.get("note")), "revisions": last.get("revisions", []), "verified": True,
            "previous": [{"short": h["digest"][:8], "frozen": h["frozen"]} for h in history[:-1]]}


def freeze_diff(a: str, b: str) -> dict:
    """What changed between two freeze records (by digest prefix): code, inputs, downloads."""
    history = {h["digest"][:8]: h for h in load("freeze.json")}
    fa, fb = history[a[:8]], history[b[:8]]
    out = {}
    for part in ("code", "inputs", "downloads"):
        ka, kb = fa.get(part, {}), fb.get(part, {})
        out[part] = sorted(k for k in set(ka) | set(kb) if ka.get(k) != kb.get(k))
    return {"from": a[:8], "to": b[:8], "from_frozen": fa["frozen"], "to_frozen": fb["frozen"], **out}


# ── checks ──────────────────────────────────────────────────────────────────────────
def clauses_of(rec: dict) -> list:
    raw = rec.get("clauses")
    if raw is None and isinstance(rec.get("primary"), dict):
        raw = rec["primary"].get("clauses")
    out = []
    for c in raw or []:
        out.append({k: (r(v) if isinstance(v, (int, float)) and not isinstance(v, bool) else v)
                    for k, v in c.items()})
    return out


def as_list(x):
    return x if isinstance(x, list) else ([x] if x else [])


def check_detail(gid: str, rec: dict, names: dict) -> dict:
    if gid == "G-K1":
        p, s = rec["primary"], rec["sensitivity_40mm"]
        first = load("check_G-K1.first_run_nan.json")
        return {"regencies": p["regencies"], "censored": p["censored_regency_seasons"],
                "loyo": {k: r(v, 2) for k, v in p["loyo"].items()},
                "permutations": rec["permutations"], "basis_permutations": rec.get("basis_permutations"),
                "excluded": [{"code": c, "name": fixname(v["name"]), "size_ha": v["size_ha"], "basis": v["size_basis"]}
                             for c, v in rec.get("excluded_detail", {}).items()],
                "sensitivity_40mm": {"pass": s["pass"], "clauses": clauses_of(s), "censored": s["censored_regency_seasons"]},
                "sensitivity_basis": {b: {"pass": v["pass"], "clauses": clauses_of(v), "source": v["source"]}
                                      for b, v in rec.get("sensitivity_basis", {}).items()},
                "nino_source": reader_source(rec.get("nino_source")),
                "first_run": {"status": first["status"], "clauses": clauses_of(first["primary"]),
                              "regency_rho_nan": int(sum(1 for v in first["primary"]["regency_rho"].values()
                                                         if v is None or (isinstance(v, float) and not np.isfinite(v))))}}
    if gid == "G-K2":
        pts = [{"c": k, "n": fixname(names.get(k, k)), "shift": r(v, 2), "anom": r(rec["onset_anomaly_days"].get(k), 1)}
               for k, v in rec["shift_weeks"].items()]
        return {"regencies": rec["regencies"], "median_shift_weeks": r(rec["median_shift_weeks"], 3),
                "share_later": r(rec["share_later"]), "later_count": rec["later_count"],
                "sensitivity": {k: {kk: r(vv, 3) for kk, vv in v.items()} for k, v in rec["sensitivity"].items()},
                "descriptive": rec["descriptive"], "permutations": rec["permutations"], "points": pts}
    if gid == "G-K3a":
        keep = ("pct_per_10d", "se", "p_one_sided", "n", "regencies")
        sens = {k: {kk: r(vv * 100 if kk == "se" else vv, 3) for kk, vv in v.items() if kk in keep}
                for k, v in rec["sensitivity"].items()}
        prim = {k: r(v * 100 if k == "se" else v, 3) for k, v in rec["primary"].items() if k in keep}
        d = rec["design"]
        return {"primary": prim, "sensitivity": sens,
                "iv_first_stage_t": r(rec["sensitivity"]["iv_predicted_exposure"]["first_stage_t"], 2),
                "placebo": {"slopes_pct": {k: r(100 * v, 3) for k, v in rec["placebo"]["slopes"].items()},
                            "mean_pct": r(100 * rec["placebo"]["mean_beta"], 3)},
                "timing": {"pct_per_10d": r(rec["timing"]["jan_apr_area"]["pct_per_10d"], 3),
                           "se": r(100 * rec["timing"]["jan_apr_area"]["se"], 3),
                           "p_one_sided": r(rec["timing"]["jan_apr_area"]["p_one_sided"], 3)},
                "design": {"sd_onset_raw_10d": r(d["sd_onset_raw_10d"], 2), "sd_onset_after_fe_10d": r(d["sd_onset_after_fe_10d"], 2),
                           "variance_removed_share": r(d["variance_removed_share"], 3),
                           "one_sided_95_bound_pct": r(d["one_sided_95_bound_pct"], 2), "power_at_mark": r(d["power_at_mark"], 3),
                           "mde_pct": r(d["mde_pct"], 2), "area_by_crop_year_mha": d["area_by_crop_year_mha"],
                           "mean_anomaly_by_year_days": d["mean_anomaly_by_year_days"]},
                "outcome": rec["outcome"], "conley_km": CONLEY_KM, "conley_sensitivity_km": list(CONLEY_SENSITIVITY_KM)}
    if gid == "G-K3b":
        keys = ("gamma_pct_per_10d_per_rainfed_share", "se_pct", "p_one_sided", "no_difference_margin_pct",
                "minimum_detectable_effect_pct", "main_effect_pct_same_sample", "regencies", "n")
        d = {k: r(rec[k], 3) for k in keys}
        d["ci90_pct"] = [r(x, 3) for x in rec["ci90_pct"]]
        d["ci90_half_width_pct"] = r((rec["ci90_pct"][1] - rec["ci90_pct"][0]) / 2, 2)
        d["rainfed_share"] = {k: r(v, 3) for k, v in rec["rainfed_share"].items()}
        return d
    if gid == "G-K4":
        bt = [{"target": b["target"], "issue": b["issue"], "el_nino": b["el_nino_season"],
               "forecast_t": round(b["forecast"]), "climatology_t": round(b["climatology"]),
               "actual_t": round(b["actual"]), "d_onset_10d": r(b["d_onset_10d"], 2),
               "beta_jan_apr_pct": r(100 * b["beta_jan_apr"], 3)} for b in rec["backtest"]]
        ae_f = [abs(b["forecast_t"] - b["actual_t"]) for b in bt]
        ae_c = [abs(b["climatology_t"] - b["actual_t"]) for b in bt]
        return {"skill_by_issue_day": {k: r(v, 3) for k, v in rec["skill_by_issue_day"].items()},
                "java_share": r(rec["java_share"], 3),
                "scored_against": reword(rec["scored_against"], "current BPS figures on disk, not first releases",
                                         "BPS's current figures, not its first releases"),
                "mae_forecast_t": round(float(np.mean(ae_f))), "mae_climatology_t": round(float(np.mean(ae_c))),
                "mae_ratio": r(float(np.mean(ae_f) / np.mean(ae_c)), 3),
                "issues": len(bt), "targets": sorted({b["target"] for b in bt}), "backtest": bt,
                "notes": {k: (r(v, 3) if isinstance(v, float) else [r(x, 3) for x in v] if isinstance(v, list) else v)
                          for k, v in rec["notes"].items()},
                "climatology_years": 3,
                "stale_annual": {k: v for k, v in load("inputs/bps_checks.json").get("stale_tahunan_2345", {}).items()}}
    if gid == "G-K5":
        m = rec["models"]
        return {"models": {k: {"share_within_band": r(v["share_within_band"], 3), "max_abs_error": r(v["max_abs_error"], 3),
                               "mape": r(v["mape"], 3), "fit_months": v["fit_months"], "test_months": v["test_months"],
                               "months_within_band": int(round(v["share_within_band"] * v["test_months"]))}
                           for k, v in m.items()},
                "elasticity_parity": r(m["primary"]["coef"]["log_parity"], 4),
                "split": {k: (r(v, 2) if isinstance(v, float) else v) for k, v in rec["split_R-K1"].items()},
                "price_variation": {k: (r(v, 3) if isinstance(v, float) else v) for k, v in rec["price_variation"].items()},
                "price_series": rec["price_series"], "fit_end": list(PRICE_FIT_END), "test": [list(t) for t in PRICE_TEST]}
    if gid == "G-K6":
        ps = rec["provinces"]
        return {"groups": rec["groups"], "event_year": FARMERS["event_year"], "normal_years": list(FARMERS["normal_years"]),
                "first_run_note": k6_first_run(as_list(rec.get("run_history"))),
                "rose": sum(1 for p in ps if p["revenue_change"] > 0), "measured": len(ps),
                "fell": [{"province": p["province"], "revenue": r(p["revenue_change"], 4)} for p in ps if p["revenue_change"] <= 0],
                "price_outweighed": sum(1 for p in ps if p["price_change"] > 0 and p["production_change"] < 0 and p["revenue_change"] > 0),
                "provinces": [{"province": p["province"], "group": p["group"],
                               "revenue": r(p["revenue_change"], 4), "price": r(p["price_change"], 4),
                               "production": r(p["production_change"], 4), "irrigated": r(p["irrigated_share"], 3)}
                              for p in ps]}
    if gid == "G-K0":
        return {"needs": rec.get("needs"), "beside_it": rec.get("beside_it")}
    return {}


def checks(stats: dict, names: dict) -> dict:
    out = []
    pre = {g["id"]: g for g in GATES}
    for g in stats["gates"]:
        f = DATA / f"check_{g['id']}.json"
        rec = load(f.name) if f.exists() else {}
        added = pre[g["id"]].get("added")
        if added and "after the review" in added:          # the review round is not narrated
            added = reword(added, "after the review and ", "")
        out.append({"id": g["id"], "name": g["name"], "kind": g["kind"], "rule": g["rule"],
                    "threshold": pre[g["id"]]["threshold"], "added": added,
                    "status": g["status"], "outcome": g.get("outcome"), "decision": g.get("decision"),
                    "evaluated": f.exists(), "clauses": clauses_of(rec) if rec else [],
                    "run_history": as_list(rec.get("run_history")) if rec else [],
                    "detail": check_detail(g["id"], rec, names) if rec else {}})
    counts = {s: sum(1 for c in out if c["status"] == s) for s in ("pass", "fail", "pending", "disclosed")}
    return {"gates": out, "counts": counts, "total": len(out), "alpha": ALPHA,
            "issue_dates": list(ISSUE_DATES), "reporting_rules": stats["reporting_rules"]}


# ── BMKG's official outlook, parsed from the saved release ───────────────────────────
def bmkg_outlook() -> dict | None:
    f = DATA / BMKG_RELEASE["file"]
    if not f.exists():
        return None
    t = html.unescape(re.sub(r"<[^>]+>", " ", f.read_text(errors="ignore")))
    t = re.sub(r"\s+", " ", t)
    num = lambda s: float(s.replace(".", "").replace(",", "."))
    late = re.search(r"(\d+) ZOM atau ([\d,]+)% luas daratan Indonesia mengalami musim hujan mundur", t)
    nino = re.search(r"Nino3\.4 [^.]*? sebesar \+([\d,]+) dengan nilai indeks ENSO periode Juli-Agustus-September "
                     r"\(JAS\) sebesar \+([\d,]+)", t)
    nov = re.search(r"mulai November di antaranya yaitu ([^.]*?sebagian Jawa)", t)
    dec = re.search(r"musim hujan bulan Desember dialami ([^.]*?sebagian besar Jawa)", t)
    if not (late and nino and nov and dec):
        raise SystemExit("BMKG release: an expected sentence was not found; read it again before publishing")
    return {**BMKG_RELEASE, "zones_late": int(late.group(1)), "share_land_late": num(late.group(2)) / 100,
            "java_november": "parts of Java", "java_december": "most of Java",
            "parts_of_java_month": "November 2026", "most_of_java_month": "December 2026",
            "nino34_sst_end_august": num(nino.group(1)), "enso_index_jas": num(nino.group(2)),
            "quotes": {"late": late.group(0), "nino": nino.group(0),
                       "java": f"... {nov.group(1)} (November 2026) ... {dec.group(1)} (December 2026)"}}
def season_rain(codes: list[str]) -> tuple[dict, str, str]:
    """Rain on each regency's paddy from 1 August 2026 to the last dasarian on record (final
    pentads, then preliminary ones), beside the 1991-2020 mean over the same dasarian."""
    d = pd.read_parquet(DATA / "regency_dasarian.parquet")
    pre_f = DATA / "chirps_prelim" / "regency_dasarian_prelim.parquet"
    pre = pd.read_parquet(pre_f) if pre_f.exists() else d.iloc[:0]
    now = d[(d["year"] == SEASON) & (d["month"] >= 8)].dropna(subset=["mm"]).assign(prelim=False)
    now = pd.concat([now, pre[(pre["year"] == SEASON) & (pre["month"] >= 8)].assign(prelim=True)])
    now = now.drop_duplicates(["bps_code", "year", "month", "das"], keep="last")
    keys = now[["month", "das"]].drop_duplicates().sort_values(["month", "das"])
    final_keys = now.loc[~now["prelim"], ["month", "das"]].drop_duplicates().sort_values(["month", "das"])
    last = keys.iloc[-1]
    last_final = final_keys.iloc[-1] if len(final_keys) else None
    ends = {1: 10, 2: 20}

    def end_day(m, das):
        return ends.get(int(das)) or (dt.date(SEASON, int(m) % 12 + 1, 1) - dt.timedelta(days=1)).day
    through = str(dt.date(SEASON, int(last["month"]), end_day(last["month"], last["das"])))
    final_through = (str(dt.date(SEASON, int(last_final["month"]), end_day(last_final["month"], last_final["das"])))
                     if last_final is not None else None)
    kk = set(map(tuple, keys.to_numpy()))
    hist = d[d["year"].between(*CLIMATE_NORMAL)]
    hist = hist[[(m, s) in kk for m, s in zip(hist["month"], hist["das"])]]
    normal = hist.groupby(["bps_code", "year"])["mm"].sum().groupby("bps_code").mean()
    so_far = now.groupby("bps_code")["mm"].sum()
    out = {c: {"mm": r(so_far.get(c), 0), "normal_mm": r(normal.get(c), 0)} for c in codes}
    return out, through, final_through


def outlook_summary() -> tuple[dict, dict]:
    issues = load("outlook_onset_issues.json")
    last, first = issues[-1], issues[0]
    regs = last["regencies"]
    later = np.array([v["days_later_than_normal"] for v in regs.values()])
    prelim = load("chirps_prelim/log.json") if (DATA / "chirps_prelim" / "log.json").exists() else {}
    bases = {}
    for b, v in last["nino_bases"].items():
        bases[b] = {"estimate": r(v["estimate"], 3), "sd": r(v["sd"], 3), "weeks": v["weeks"], "through": v["through"],
                    "weekly_mean_so_far": r(v["weekly_mean_so_far"], 3),
                    "record_max": v["record_max"], "record_second": v["record_second"],
                    "excess_over_max": r(v["estimate"] - v["record_max"]["value"], 2),
                    "median_days_later_central": r(v["median_days_later_central"], 1), "source": reader_source(v["source"])}
    bey = last["beyond"]
    summary = {"issued": last["issued"], "issued_date": last["issued"][:10], "season": last["season"],
               "range": last["range"], "range_label": last["range_label"], "regencies": len(regs),
               "revision": reader_revision(last["revision"]), "cap": last["cap"],
               "median_days_later": r(np.median(later), 1), "p10_days_later": r(np.percentile(later, 10), 1),
               "p90_days_later": r(np.percentile(later, 90), 1), "min_days_later": r(later.min(), 1),
               "max_days_later": r(later.max(), 1),
               "earliest_low": min(v["range"][0] for v in regs.values()),
               "latest_high": max(v["range"][1] for v in regs.values()),
               "nino": bases["psl"], "nino_bases": bases, "beyond": bey,
               "begun": sum(1 for v in regs.values() if "begun_provisional" in v),
               "prelim_pentads": prelim.get("preliminary", []),
               "freeze_digest": (last.get("freeze_digest") or "")[:8], "issues": len(issues),
               "scored_by": (last.get("scored_by") or "").replace("(config amendment ", "(amendment of ") or None,
               "scored_against": last["scored_against"],
               "first_issue": {"issued": first["issued"], "issued_date": first["issued"][:10],
                               "regencies": len(first["regencies"]), "freeze_digest": first["freeze_digest"][:8],
                               "median_days_later": r(np.median([v["days_later_than_normal"]
                                                                 for v in first["regencies"].values()]), 1)}}
    return summary, regs


def enc_ring(pts: np.ndarray) -> str:
    """One closed ring as an SVG subpath, first point absolute, the rest relative, whole px."""
    q = np.round(pts).astype(int)
    keep = np.r_[True, np.any(np.diff(q, axis=0) != 0, axis=1)]
    q = q[keep]
    if len(q) < 3:
        return None
    d = np.diff(q, axis=0)
    rel = " ".join(f"{a} {b}" for a, b in d)
    return f"M{q[0, 0]} {q[0, 1]}l{rel}z", len(q)


def map_paths(regs: pd.DataFrame) -> tuple[dict, dict, list]:
    import geopandas as gpd
    from shapely.geometry import MultiPolygon, Polygon

    g = gpd.read_parquet(DATA / "inputs" / "adm2.parquet")
    g["bps_code"] = g["bps_code"].astype(str)
    g = g[g["prov_code"].astype(str).isin(PROVINCES)].copy()
    lo0, la0, lo1, la1 = [float(x) for x in g.total_bounds]
    cos_mid = np.cos(np.radians((la0 + la1) / 2))
    vh = VIEW_W * ((la1 - la0) * 110574) / ((lo1 - lo0) * 111320 * cos_mid)

    def proj(xy: np.ndarray) -> np.ndarray:
        return np.c_[(xy[:, 0] - lo0) / (lo1 - lo0) * VIEW_W, (la1 - xy[:, 1]) / (la1 - la0) * vh]

    def parts(geom):
        return list(geom.geoms) if isinstance(geom, MultiPolygon) else [geom]

    def path_of(geom, tol=SIMPLIFY_DEG) -> tuple[str, int]:
        ps = parts(geom)
        biggest = max(ps, key=lambda p: p.area)
        ps = [p for p in ps if p is biggest or p.area >= MIN_PART_DEG2]
        out, n = [], 0
        for p in ps:
            s = p.simplify(tol, preserve_topology=True)
            for poly in parts(s):
                if not isinstance(poly, Polygon) or poly.is_empty:
                    continue
                ring = enc_ring(proj(np.asarray(poly.exterior.coords)))
                if ring:
                    out.append(ring[0])
                    n += ring[1]
        return "".join(out), n

    paths, points = {}, 0
    for row in g.itertuples():
        paths[row.bps_code], k = path_of(row.geometry)
        points += k
    prov = g.dissolve(by="prov_code").reset_index()
    prov_paths = [{"code": str(p.prov_code), "name": PROVINCES[str(p.prov_code)], "d": path_of(p.geometry, SIMPLIFY_PROVINCE_DEG)[0]}
                  for p in prov.itertuples()]
    meta = {"viewBox": [0, 0, VIEW_W, round(vh, 1)], "bbox": [round(lo0, 3), round(la0, 3), round(lo1, 3), round(la1, 3)],
            "simplify_deg": SIMPLIFY_DEG, "min_island_deg2": MIN_PART_DEG2, "points": points,
            "source": "BPS regency boundaries (the poverty case's adm2 file), simplified for the web"}
    return paths, meta, prov_paths


def main() -> None:
    stats = load("stats.json")
    frz = verified_freeze(stats)
    on = pd.read_parquet(DATA / "onset.parquet")
    regs = on.drop_duplicates("bps_code").set_index("bps_code")[["name", "province", "weights", "paddy_ha_mapped", "java"]]
    names = regs["name"].to_dict()

    ch = checks(stats, names)
    write(SRC / "checks.json", ch)

    # mechanism: 45 seasons, both rules, and the line the outlook extends
    g1 = load("check_G-K1.json")
    p, s40 = g1["primary"], g1["sensitivity_40mm"]
    seasons = sorted(int(k) for k in p["java_index"])
    x = np.array([p["nino"][str(k)] for k in seasons])
    y = np.array([p["java_index"][str(k)] for k in seasons])
    b = np.polyfit(x, y, 1)
    rho = np.array(sorted(p["regency_rho"].values()))
    basis_nino = {bk: v["nino"] for bk, v in g1.get("sensitivity_basis", {}).items()}
    mech = {"seasons": [{"s": k, "nino": r(p["nino"][str(k)], 2), "a": r(p["java_index"][str(k)], 1),
                         "a40": r(s40["java_index"][str(k)], 1),
                         **{f"nino_{bk}": r(v.get(str(k)), 2) for bk, v in basis_nino.items()}} for k in seasons],
            "fit": {"slope_days_per_degree": r(b[0], 2), "intercept_days": r(b[1], 2)},
            "unit": "days after the regency's 1991-2020 normal, detrended, paddy-weighted Java mean (BMKG rule)",
            "nino_unit": "July-September Nino 3.4 (ONI centred on August), PSL oni.data basis",
            "regency_rho": [r(v, 3) for v in rho], "regency_rho_n": int(len(rho)),
            "regency_rho_at_mark": int(np.sum(rho >= [g for g in GATES if g["id"] == "G-K1"][0]["threshold"]["regency_rho"])),
            "regency_rho_median": r(np.median(rho), 3), "regency_rho_min": r(rho.min(), 3),
            "regency_rho_max": r(rho.max(), 3)}
    write(SRC / "mechanism.json", mech)

    # national production (BPS var 2345), seen before the checks were written
    nat = load("national.json")
    yrs = {y_["year"]: y_ for y_ in nat["years"]}
    falls = []
    for y_ in nat["years"]:
        if y_.get("jan_apr_change") is not None and y_["jan_apr_change"] < -0.10:
            prev = yrs.get(y_["year"] - 1, {})
            loss = prev.get("jan_apr_t", 0) - y_["jan_apr_t"]
            gain = (y_.get("may_dec_t") or 0) - (prev.get("may_dec_t") or 0)
            whole_now = y_["jan_apr_t"] + (y_.get("may_dec_t") or 0)
            whole_prev = prev.get("jan_apr_t", 0) + (prev.get("may_dec_t") or 0)
            season = y_["year"] - 1
            falls.append({"year": y_["year"], "jan_apr_change": y_["jan_apr_change"],
                          "may_dec_change": y_.get("may_dec_change"),
                          "may_dec_recovered_share": r(gain / loss, 4) if loss > 0 else None,
                          "whole_year_change": r(whole_now / whole_prev - 1, 5) if whole_prev and y_.get("may_dec_t") else None,
                          "season": season, "season_nino": p["nino"].get(str(season)),
                          "season_java_onset_anomaly_days": p["java_index"].get(str(season))})
    write(SRC / "national.json", {"unit": nat["unit"], "years": nat["years"], "large_falls": falls,
                                  "seen_before_checks": True, "table": "BPS var 2345, domain 0000"})

    # outlook (the revised issue) and the map
    out_sum, out_regs = outlook_summary()
    rain, through, final_through = season_rain(sorted(regs.index))
    out_sum["rain_through"] = through
    out_sum["final_through"] = final_through
    paths, meta, prov_paths = map_paths(regs)
    meta["source"] = BOUNDARIES
    irr = pd.read_parquet(DATA / "irrigation.parquet").set_index("bps_code")["rainfed_share"]
    g2 = load("check_G-K2.json")
    rho_by = p["regency_rho"]
    excl = g1.get("excluded_detail", {})
    rows = []
    for code in sorted(paths):
        if code not in regs.index:
            continue
        rg = regs.loc[code]
        o = out_regs.get(code)
        reason = None
        if o:
            status = "outlook"
        elif str(rg["name"]).split()[0] in NOT_REGENCY:
            status = "not_regency"            # reservoir and forest polygons in the boundary file
        elif not bool(rg["java"]):
            status = "bali"                   # computed, kept out of the Java index (definitions)
        else:
            status = "little_paddy"
            e = excl.get(code, {})
            reason = ("map_undercount" if e.get("size_basis") == "mapped_paddy" and not str(rg["name"]).startswith("Kota")
                      else "city_little_paddy")
        rows.append({"c": code, "n": fixname(rg["name"]), "p": PROVINCE_LABEL.get(rg["province"], rg["province"]),
                     "d": paths[code], "st": status, "why": reason,
                     "w": rg["weights"], "pm": r(rg["paddy_ha_mapped"], 0),
                     "o": ({"normal": o["normal"], "central": o["central"], "lo": o["range"][0], "hi": o["range"][1],
                            "later": o["days_later_than_normal"], "begun": o.get("begun_provisional"),
                            "hi_capped": o.get("hi_capped", False), "central_capped": o.get("central_capped", False),
                            "beyond_own_latest": o.get("later_than_own_latest", False)} if o else None),
                     "rain": rain.get(code), "rho": rho_by.get(code), "rf": r(irr.get(code), 2),
                     "shift": g2["shift_weeks"].get(code), "anom23": g2["onset_anomaly_days"].get(code)})
    later = [x_["o"]["later"] for x_ in rows if x_["o"]]
    lo_b = int(np.floor(np.percentile(later, 10) / BREAK_STEP) * BREAK_STEP)
    breaks = [lo_b + BREAK_STEP * i for i in range(4)]
    counts = {st: sum(1 for x_ in rows if x_["st"] == st) for st in ("outlook", "little_paddy", "bali", "not_regency")}
    counts["not_in_outlook"] = counts["little_paddy"] + counts["bali"]
    counts["cities_in_outlook"] = sum(1 for x_ in rows if x_["st"] == "outlook" and x_["n"].startswith("Kota"))
    bins = np.digitize(later, breaks)
    counts["bins"] = [int((bins == i).sum()) for i in range(len(breaks) + 1)]
    write(SRC / "map.json", {**meta, "breaks": breaks, "counts": counts, "provinces": prov_paths, "regencies": rows})

    # summary: the figures the prose quotes
    zom = load("zom_check.json")
    paddy = load("paddy.json")
    rp = pd.read_parquet(DATA / "regencies.parquet")
    irr_all = pd.read_parquet(DATA / "irrigation.parquet")
    onj = load("onset.json")
    fallback = on.drop_duplicates("bps_code")
    fallback = fallback[fallback["weights"] == "area"]
    summary = {
        "case": "el-nino-rice", "generated": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d"),
        "freeze": frz, "preregistration": PREREGISTRATION,
        "first_run_freeze": "de6958d7", "first_run_diff": freeze_diff("de6958d7", "553c3904"),
        "counts": ch["counts"], "total_checks": ch["total"],
        "outlook": out_sum, "bmkg_outlook": bmkg_outlook(),
        "nino_source": {k: reader_source(v) for k, v in NINO_SOURCE.items()},
        "onset": {"seasons": onj["seasons"], "regencies": onj["regencies"], "status": onj["status"],
                  "java_regencies_in_check": p["regencies"]},
        "paddy": {"map": "NESEA-Rice10 2019 (10 m)", "doi": paddy["doi"],
                  "grid_total_mha": r(paddy["paddy_ha_total"] / 1e6, 2),
                  "regency_total_mha": r(rp["paddy_ha"].sum() / 1e6, 2),
                  "official_paddy_land_mha": r(irr_all["total_ha"].sum() / 1e6, 2),
                  "official_irrigated_mha": r(irr_all["irrigated_ha"].sum() / 1e6, 2),
                  "mapped_share_of_official": r(rp["paddy_ha"].sum() / irr_all["total_ha"].sum(), 3),
                  "official_source": "Kementan Satu Data, 1_Luas_Total_Lahan_Pertanian_Pangan.xlsx, year 2019",
                  "official_apparent_basis": "its province sums match ATR/BPN's 2019 baseline paddy map (Lahan Baku Sawah); "
                                             "the workbook does not say so",
                  "matched_units": int(irr_all["total_ha"].notna().sum()),
                  "paddy_weighted": int(onj["weights"]["paddy"]), "area_weighted": int(onj["weights"]["area"]),
                  "area_weighted_cities": int(fallback["name"].str.startswith("Kota").sum())},
        "zom": {k: {"zones": zom[k]["zones"], "normal_years": zom[k]["normal_years"],
                    "within_1_climatology": r(zom[k]["chirps_climatology"]["within_1_dasarian"], 3),
                    "within_1_median": r(zom[k]["chirps_median"]["within_1_dasarian"], 3),
                    "mean_diff_climatology": r(zom[k]["chirps_climatology"]["mean_difference_dasarian"], 2),
                    "mean_diff_median": r(zom[k]["chirps_median"]["mean_difference_dasarian"], 2)}
                for k in ("zom342", "zom699")},
        "zom699_polygons": "an unofficial copy of the 1991-2020 zone polygons that matches the codes in BMKG's book "
                           "Pemutakhiran Zona Musim 1991-2020",
        "disclosed": list(DISCLOSED),
        "thresholds": {"min_city_paddy_ha": MIN_CITY_PADDY_HA, "min_paddy_cells_ha": MIN_PADDY_CELLS_HA,
                       "onset_dasarian_mm": ONSET_RULE["dasarian_mm"], "onset_following": ONSET_RULE["following_dasarian"],
                       "sensitivity_ten_day_mm": ONSET_SENSITIVITY["ten_day_mm"],
                       "climate_normal": list(CLIMATE_NORMAL), "permutations": PERMUTATIONS,
                       "outlook_draws": OUTLOOK_DRAWS, "conley_km": CONLEY_KM},
        "excluded_little_paddy": [e["name"] for g in ch["gates"] if g["id"] == "G-K1" for e in g["detail"].get("excluded", [])],
        "boundaries": BOUNDARIES, "bps_tables": BPS_TABLES,
        "panel_first_year": int(min(int(k) for k in g2["descriptive"]["aggregate_centre_month"])) + 1,
    }
    write(SRC / "summary.json", summary)

    # public: the gate record as validate.py wrote it, the outlook issues, a table with its caveats
    PUB.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(DATA / "stats.json", PUB / "stats.json")
    shutil.copyfile(DATA / "outlook_onset_issues.json", PUB / "outlook_onset_issues.json")
    buf = io.StringIO()
    wcsv = csv.writer(buf)
    wcsv.writerow(["bps_code", "regency", "province", "normal_onset", "central", "low_80", "high_80", "high_is_cap",
                   "days_later_than_normal", "range_label", "beyond_record", "not_official_forecast", "issued", "freeze"])
    for code, v in sorted(out_regs.items()):
        wcsv.writerow([code, fixname(v["name"]), PROVINCE_LABEL.get(v["province"], v["province"]), v["normal"], v["central"],
                       v["range"][0], v["range"][1], "no onset by 31 March" if v.get("hi_capped") else "",
                       v["days_later_than_normal"], out_sum["range_label"], "true", "true",
                       out_sum["issued"], out_sum["freeze_digest"]])
    (PUB / "outlook_2026_27.csv").write_text(buf.getvalue())
    print(f"  wrote web/public/data/stats.json, outlook_onset_issues.json, outlook_2026_27.csv; "
          f"freeze {frz['short']} verified; map {meta['points']} points")


if __name__ == "__main__":
    main()
