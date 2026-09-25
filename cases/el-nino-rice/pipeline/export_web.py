"""Export the case's records for its three pages. Runs on the research VM, after validate.py.

Nothing here computes a verdict. Every check was evaluated by its own script and joined by
validate.py into data/stats.json; this reads those records and writes small view models:

  web/src/data/checks.json     every check: its rule as committed, its status, its numbers
  web/src/data/summary.json    the figures the prose quotes (outlook, freeze, paddy, BMKG zones)
  web/src/data/mechanism.json  45 seasons of Java onset anomaly beside July-September Nino 3.4
  web/src/data/national.json   BPS national production, January-April and the rest of the year
  web/src/data/map.json        Java and Bali regencies as simplified SVG paths, with each
                               regency's 2026/27 onset range and its rain so far
  web/public/data/stats.json   the gate record, exactly as validate.py wrote it (ops/gates reads it)
  web/public/data/outlook_onset_issues.json   the append-only outlook issues, for scoring
  web/public/data/outlook_2026_27.csv         the latest issue as a table

The retail price series (PIHPS, "all rights reserved") is NOT exported: only the model's
errors and the world/domestic split, as the check record holds them.

This file sits in pipeline/, which freeze.py hashes, so adding it changes the fingerprint.
Before exporting, the fingerprint is recomputed WITHOUT this file and must equal the freeze
the verdicts carry: that proves no check's code or input moved since the checks ran.
"""

from __future__ import annotations

import csv
import datetime as dt
import hashlib
import io
import json
import shutil

import numpy as np
import pandas as pd

from config import ALPHA, CLIMATE_NORMAL, DATA, DISCLOSED, GATES, ISSUE_DATES, MIN_CITY_PADDY_HA, ONSET_RULE, ONSET_SENSITIVITY, ROOT
from definitions import (BALI_PROVINCES, CONLEY_KM, CONLEY_SENSITIVITY_KM, JAVA_PROVINCES, MIN_PADDY_CELLS_HA,
                         OUTLOOK_DRAWS, PERMUTATIONS)
from freeze import fingerprint

SRC = ROOT / "web" / "src" / "data"
PUB = ROOT / "web" / "public" / "data"
SELF = "pipeline/export_web.py"
SEASON = 2026
PROVINCES = {**JAVA_PROVINCES, **BALI_PROVINCES}

# map geometry: simplification tolerance (degrees) and the smallest island part kept
SIMPLIFY_DEG = 0.008
SIMPLIFY_PROVINCE_DEG = 0.012
MIN_PART_DEG2 = 0.0004
VIEW_W = 1000.0
BREAK_STEP = 15                          # map legend: days later than normal, in steps of this
NOT_REGENCY = ("Waduk", "Wadung", "Hutan")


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


# ── the freeze ──────────────────────────────────────────────────────────────────────
def verified_freeze(stats: dict) -> dict:
    digest, body = fingerprint()
    body["code"].pop(SELF, None)
    without_self = hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest()
    frozen = stats["freeze"]["digest"]
    if without_self != frozen:
        raise SystemExit(f"code or inputs moved since freeze {frozen[:8]} (now {without_self[:8]} without "
                         f"{SELF}); the verdicts on disk were not computed from what is here")
    history = load("freeze.json")
    return {"digest": frozen, "short": frozen[:8], "frozen": stats["freeze"]["frozen"],
            "records": len(history), "verified_without_export": True}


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


def check_detail(gid: str, rec: dict, names: dict) -> dict:
    if gid == "G-K1":
        p, s = rec["primary"], rec["sensitivity_40mm"]
        first = load("check_G-K1.first_run_nan.json")
        return {"regencies": p["regencies"], "censored": p["censored_regency_seasons"],
                "loyo": {k: r(v, 2) for k, v in p["loyo"].items()},
                "permutations": rec["permutations"],
                "excluded_little_paddy": len(rec["excluded"]["too_little_paddy"]),
                "excluded_no_distinct_onset": len(rec["excluded"]["no_distinct_onset"]),
                "sensitivity_40mm": {"pass": s["pass"], "clauses": clauses_of(s),
                                     "censored": s["censored_regency_seasons"]},
                "run_history": rec["run_history"],
                "first_run": {"status": first["status"], "clauses": clauses_of(first["primary"]),
                              "regency_rho_nan": int(sum(1 for v in first["primary"]["regency_rho"].values()
                                                         if v is None or (isinstance(v, float) and not np.isfinite(v))))}}
    if gid == "G-K2":
        pts = [{"c": k, "n": names.get(k, k), "shift": r(v, 2), "anom": r(rec["onset_anomaly_days"].get(k), 1)}
               for k, v in rec["shift_weeks"].items()]
        sh = np.array([p["shift"] for p in pts])
        return {"regencies": rec["regencies"], "median_shift_weeks": r(rec["median_shift_weeks"], 2),
                "share_2wk": r(np.mean(sh >= 2.0)), "share_later": r(np.mean(sh > 0)),
                "max_shift": r(sh.max(), 1), "min_shift": r(sh.min(), 1),
                "sensitivity": {k: {kk: r(vv, 3) for kk, vv in v.items()} for k, v in rec["sensitivity"].items()},
                "permutations": rec["permutations"], "points": pts}
    if gid == "G-K3a":
        keep = ("pct_per_10d", "se", "p_one_sided", "n", "regencies")
        sens = {k: {kk: r(vv * 100 if kk == "se" else vv, 3) for kk, vv in v.items() if kk in keep}
                for k, v in rec["sensitivity"].items()}
        prim = {k: r(v * 100 if k == "se" else v, 3) for k, v in rec["primary"].items() if k in keep}
        return {"primary": prim, "sensitivity": sens,
                "iv_first_stage_t": r(rec["sensitivity"]["iv_predicted_exposure"]["first_stage_t"], 2),
                "placebo": {"slopes_pct": {k: r(100 * v, 3) for k, v in rec["placebo"]["slopes"].items()},
                            "mean_pct": r(100 * rec["placebo"]["mean_beta"], 3)},
                "timing": {"pct_per_10d": r(rec["timing"]["jan_apr_area"]["pct_per_10d"], 3),
                           "se": r(100 * rec["timing"]["jan_apr_area"]["se"], 3),
                           "p_one_sided": r(rec["timing"]["jan_apr_area"]["p_one_sided"], 3)},
                "outcome": rec["outcome"], "se_unit": "percentage points per 10 days",
                "conley_km": CONLEY_KM, "conley_sensitivity_km": list(CONLEY_SENSITIVITY_KM)}
    if gid == "G-K3b":
        keys = ("gamma_pct_per_10d_per_rainfed_share", "se_pct", "p_one_sided", "no_difference_margin_pct",
                "minimum_detectable_effect_pct", "main_effect_pct_same_sample", "regencies", "n")
        d = {k: r(rec[k], 3) for k in keys}
        d["ci90_pct"] = [r(x, 3) for x in rec["ci90_pct"]]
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
                "java_share": r(rec["java_share"], 3), "scored_against": rec["scored_against"],
                "mae_forecast_t": round(float(np.mean(ae_f))), "mae_climatology_t": round(float(np.mean(ae_c))),
                "issues": len(bt), "targets": sorted({b["target"] for b in bt}), "backtest": bt}
    if gid == "G-K5":
        m = rec["models"]
        return {"models": {k: {"share_within_band": r(v["share_within_band"], 3), "max_abs_error": r(v["max_abs_error"], 3),
                               "mape": r(v["mape"], 3), "fit_months": v["fit_months"], "test_months": v["test_months"]}
                           for k, v in m.items()},
                "errors": [{"m": k, "e": r(v, 4)} for k, v in m["primary"]["errors"].items()],
                "elasticity_parity": r(m["primary"]["coef"]["log_parity"], 4),
                "split": {k: (r(v, 2) if isinstance(v, float) else v) for k, v in rec["split_R-K1"].items()},
                "price_series": rec["price_series"]}
    if gid == "G-K6":
        return {"groups": rec["groups"], "run_history": rec["run_history"],
                "provinces": [{"province": p["province"], "group": p["group"],
                               "revenue": r(p["revenue_change"], 4), "price": r(p["price_change"], 4),
                               "production": r(p["production_change"], 4), "irrigated": r(p["irrigated_share"], 3)}
                              for p in rec["provinces"]]}
    if gid == "G-K0":
        return {"needs": rec.get("needs"), "beside_it": rec.get("beside_it")}
    return {}


def checks(stats: dict, names: dict) -> dict:
    out = []
    pre = {g["id"]: g for g in GATES}
    for g in stats["gates"]:
        f = DATA / f"check_{g['id']}.json"
        rec = load(f.name) if f.exists() else {}
        out.append({"id": g["id"], "name": g["name"], "kind": g["kind"], "rule": g["rule"],
                    "threshold": pre[g["id"]]["threshold"],
                    "status": g["status"], "outcome": g.get("outcome"), "decision": g.get("decision"),
                    "evaluated": f.exists(), "clauses": clauses_of(rec) if rec else [],
                    "detail": check_detail(g["id"], rec, names) if rec else {}})
    counts = {s: sum(1 for c in out if c["status"] == s) for s in ("pass", "fail", "pending", "disclosed")}
    return {"gates": out, "counts": counts, "total": len(out), "alpha": ALPHA,
            "issue_dates": list(ISSUE_DATES), "reporting_rules": stats["reporting_rules"]}


# ── the outlook and the season so far ───────────────────────────────────────────────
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


def outlook(names: dict) -> tuple[dict, dict]:
    issues = load("outlook_onset_issues.json")
    last = issues[-1]
    regs = last["regencies"]
    later = np.array([v["days_later_than_normal"] for v in regs.values()])
    width = np.array([(pd.Timestamp(v["range"][1]) - pd.Timestamp(v["range"][0])).days for v in regs.values()])
    g1 = load("check_G-K1.json")["primary"]["nino"]
    hist = sorted(((int(s), float(v)) for s, v in g1.items()), key=lambda x: -x[1])
    prelim = load("chirps_prelim/log.json") if (DATA / "chirps_prelim" / "log.json").exists() else {}
    begun = sum(1 for v in regs.values() if "begun_provisional" in v)
    summary = {"issued": last["issued"], "issued_date": last["issued"][:10], "season": last["season"],
               "range": last["range"], "regencies": len(regs),
               "median_days_later": r(np.median(later), 1), "p10_days_later": r(np.percentile(later, 10), 1),
               "p90_days_later": r(np.percentile(later, 90), 1), "min_days_later": r(later.min(), 1),
               "max_days_later": r(later.max(), 1),
               "median_range_days": r(np.median(width), 1), "min_range_days": int(width.min()),
               "max_range_days": int(width.max()),
               "earliest_low": min(v["range"][0] for v in regs.values()),
               "latest_high": max(v["range"][1] for v in regs.values()),
               "nino": {k: r(v, 3) for k, v in last["nino_jas"].items() if k != "calibration"},
               "nino_record_max": {"season": hist[0][0], "value": hist[0][1]},
               "nino_record_second": {"season": hist[1][0], "value": hist[1][1]},
               "nino_record_seasons": [min(int(s) for s in g1), max(int(s) for s in g1)],
               "nino_excess_over_max": r(last["nino_jas"]["estimate"] - hist[0][1], 2),
               "begun": begun, "prelim_pentads": prelim.get("preliminary", []),
               "freeze_digest": last["freeze_digest"][:8], "issues": len(issues),
               "scored_against": last["scored_against"]}
    return summary, regs


# ── the map ─────────────────────────────────────────────────────────────────────────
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

    # checks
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
    mech = {"seasons": [{"s": k, "nino": r(p["nino"][str(k)], 2), "a": r(p["java_index"][str(k)], 1),
                         "a40": r(s40["java_index"][str(k)], 1)} for k in seasons],
            "fit": {"slope_days_per_degree": r(b[0], 2), "intercept_days": r(b[1], 2)},
            "unit": "days after the regency's 1991-2020 normal, detrended, paddy-weighted Java mean (BMKG rule)",
            "nino_unit": "NOAA ONI, July-September mean of the season's start year (deg C anomaly)",
            "regency_rho": [r(v, 3) for v in rho],
            "regency_rho_median": r(np.median(rho), 3), "regency_rho_min": r(rho.min(), 3),
            "regency_rho_max": r(rho.max(), 3)}
    write(SRC / "mechanism.json", mech)

    # national production (BPS var 2345), seen before the checks were written
    nat = load("national.json")
    falls = [y for y in nat["years"] if y.get("jan_apr_change") is not None and y["jan_apr_change"] < -0.10]
    write(SRC / "national.json", {"unit": nat["unit"], "years": nat["years"],
                                  "large_falls": [{"year": y["year"], "jan_apr_change": y["jan_apr_change"],
                                                   "may_dec_change": y.get("may_dec_change")} for y in falls],
                                  "seen_before_checks": True})

    # outlook, map
    out_sum, out_regs = outlook(names)
    rain, through, final_through = season_rain(sorted(regs.index))
    out_sum["rain_through"] = through
    out_sum["final_through"] = final_through
    out_sum["outlook_code_change_since_its_freeze"] = freeze_diff(out_sum["freeze_digest"], frz["short"])
    paths, meta, prov_paths = map_paths(regs)
    irr = pd.read_parquet(DATA / "irrigation.parquet").set_index("bps_code")["rainfed_share"]
    g2 = load("check_G-K2.json")
    rho_by = p["regency_rho"]
    rows = []
    for code in sorted(paths):
        if code not in regs.index:
            continue
        rg = regs.loc[code]
        o = out_regs.get(code)
        if o:
            status = "outlook"
        elif str(rg["name"]).split()[0] in NOT_REGENCY:
            status = "not_regency"            # reservoir and forest polygons in the boundary file
        elif not bool(rg["java"]):
            status = "bali"                   # computed, kept out of the Java index (definitions)
        else:
            status = "little_paddy"
        rows.append({"c": code, "n": rg["name"], "p": rg["province"], "d": paths[code], "st": status,
                     "w": rg["weights"], "pm": r(rg["paddy_ha_mapped"], 0),
                     "o": ({"normal": o["normal"], "central": o["central"], "lo": o["range"][0], "hi": o["range"][1],
                            "later": o["days_later_than_normal"], "begun": o.get("begun_provisional")} if o else None),
                     "rain": rain.get(code), "rho": rho_by.get(code), "rf": r(irr.get(code), 2),
                     "shift": g2["shift_weeks"].get(code), "anom23": g2["onset_anomaly_days"].get(code)})
    later = [x["o"]["later"] for x in rows if x["o"]]
    lo_b = int(np.floor(np.percentile(later, 10) / BREAK_STEP) * BREAK_STEP)
    breaks = [lo_b + BREAK_STEP * i for i in range(4)]
    counts = {st: sum(1 for x in rows if x["st"] == st) for st in ("outlook", "little_paddy", "bali", "not_regency")}
    bins = np.digitize(later, breaks)
    counts["bins"] = [int((bins == i).sum()) for i in range(len(breaks) + 1)]
    write(SRC / "map.json", {**meta, "breaks": breaks, "counts": counts, "provinces": prov_paths, "regencies": rows})

    # summary: the figures the prose quotes
    zom = load("zom_check.json")
    paddy = load("paddy.json")
    rp = pd.read_parquet(DATA / "regencies.parquet")
    irr_all = pd.read_parquet(DATA / "irrigation.parquet")
    onj = load("onset.json")
    w_area = on.drop_duplicates("bps_code")
    fallback = w_area[w_area["weights"] == "area"]
    summary = {
        "case": "el-nino-rice", "generated": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d"),
        "freeze": frz, "first_run_freeze": "de6958d7",
        "first_run_diff": freeze_diff("de6958d7", frz["short"]),
        "counts": ch["counts"], "total_checks": ch["total"],
        "outlook": out_sum,
        "onset": {"seasons": onj["seasons"], "regencies": onj["regencies"], "status": onj["status"],
                  "java_regencies_in_check": p["regencies"]},
        "paddy": {"map": "NESEA-Rice10 2019 (10 m)", "doi": paddy["doi"],
                  "grid_total_mha": r(paddy["paddy_ha_total"] / 1e6, 2),
                  "regency_total_mha": r(rp["paddy_ha"].sum() / 1e6, 2),
                  "official_paddy_land_mha": r(irr_all["total_ha"].sum() / 1e6, 2),
                  "official_irrigated_mha": r(irr_all["irrigated_ha"].sum() / 1e6, 2),
                  "mapped_share_of_official": r(rp["paddy_ha"].sum() / irr_all["total_ha"].sum(), 3),
                  "official_source": "Kementan Satu Data 2019 (ATR/BPN baseline paddy land), total paddy land",
                  "paddy_weighted": int(onj["weights"]["paddy"]), "area_weighted": int(onj["weights"]["area"]),
                  "area_weighted_cities": int(fallback["name"].str.startswith("Kota").sum()),
                  "area_weighted_names": sorted(fallback["name"].tolist())},
        "zom": {k: {"zones": zom[k]["zones"], "normal_years": zom[k]["normal_years"],
                    "within_1_climatology": r(zom[k]["chirps_climatology"]["within_1_dasarian"], 3),
                    "within_1_median": r(zom[k]["chirps_median"]["within_1_dasarian"], 3),
                    "mean_diff_climatology": r(zom[k]["chirps_climatology"]["mean_difference_dasarian"], 2),
                    "mean_diff_median": r(zom[k]["chirps_median"]["mean_difference_dasarian"], 2)}
                for k in ("zom342", "zom699")},
        "disclosed": list(DISCLOSED),
        "thresholds": {"min_city_paddy_ha": MIN_CITY_PADDY_HA, "min_paddy_cells_ha": MIN_PADDY_CELLS_HA,
                       "onset_dasarian_mm": ONSET_RULE["dasarian_mm"], "onset_following": ONSET_RULE["following_dasarian"],
                       "sensitivity_ten_day_mm": ONSET_SENSITIVITY["ten_day_mm"],
                       "climate_normal": list(CLIMATE_NORMAL), "permutations": PERMUTATIONS,
                       "outlook_draws": OUTLOOK_DRAWS, "conley_km": CONLEY_KM},
        "excluded_little_paddy": sorted(names[c] for c in g1["excluded"]["too_little_paddy"]),
    }
    write(SRC / "summary.json", summary)

    # public: the gate record as validate.py wrote it, the outlook issues, a table
    PUB.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(DATA / "stats.json", PUB / "stats.json")
    shutil.copyfile(DATA / "outlook_onset_issues.json", PUB / "outlook_onset_issues.json")
    buf = io.StringIO()
    wcsv = csv.writer(buf)
    wcsv.writerow(["bps_code", "regency", "province", "normal_onset", "central", "low_80", "high_80",
                   "days_later_than_normal", "issued", "freeze"])
    for code, v in sorted(out_regs.items()):
        wcsv.writerow([code, v["name"], v["province"], v["normal"], v["central"], v["range"][0], v["range"][1],
                       v["days_later_than_normal"], out_sum["issued"], out_sum["freeze_digest"]])
    (PUB / "outlook_2026_27.csv").write_text(buf.getvalue())
    print(f"  wrote web/public/data/stats.json, outlook_onset_issues.json, outlook_2026_27.csv; "
          f"freeze {frz['short']} verified; map {meta['points']} points")


if __name__ == "__main__":
    main()
