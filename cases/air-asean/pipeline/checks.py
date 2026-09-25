"""Phase B · the ten pre-registered checks (config.GATES), run exactly as written, and the chosen model.

Reads only what fit.py wrote under the same freeze (data/model/*) and, for G-A9, the low-cost pairs of
the station-day table. Nothing here sets or changes a pass mark: every threshold is read from
config.GATES (commit 1003fb1). Open points are decided in definitions.py before this ran. Every
record carries the freeze digest, the decisions it rests on and a run_history; validate.py refuses a
record whose digest is not the latest freeze's.

Writes data/check_<id>.json (G-A1..G-A10), data/ladder.json, data/chosen.json, data/dashboard.json.
"""

from __future__ import annotations

import argparse
import json
import time

import numpy as np
import pandas as pd

import config
import definitions as DF
import table as T
import util
from util import log

GATE = {g["id"]: g for g in config.GATES}
RUN: dict = {}
OUT: dict = {}


def rmse(est, obs) -> float:
    e = np.asarray(est, float) - np.asarray(obs, float)
    return float(np.sqrt(np.mean(e * e))) if len(e) else float("nan")


def skill(r_model: float, r_base: float) -> float:
    return float(1 - r_model / r_base) if r_base and np.isfinite(r_base) else float("nan")


def clean(x):
    if isinstance(x, dict):
        return {str(k): clean(v) for k, v in x.items()}
    if isinstance(x, (list, tuple)):
        return [clean(v) for v in x]
    if isinstance(x, (np.integer,)):
        return int(x)
    if isinstance(x, (np.floating, float)):
        return None if not np.isfinite(x) else float(x)
    if isinstance(x, np.bool_):
        return bool(x)
    if isinstance(x, pd.Timestamp):
        return x.date().isoformat()
    return x


def decisions_for(gid: str) -> list[str]:
    return [d["id"] for d in DF.DECISIONS if any(gid == a or a.startswith(gid + " ") for a in d["affects"])
            or "all" in d["affects"]]


def record(gid: str, body: dict) -> dict:
    g = GATE[gid]
    f = OUT["dir"] / f"check_{gid}.json"
    old = json.loads(f.read_text()) if f.exists() else {}
    history = old.get("run_history") or []
    now = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    entry = {"computed": now, "freeze_digest": RUN["digest"], "outcome": body["outcome"],
             "status": config.OUTCOME_STATUS[body["outcome"]]}
    if history and history[-1].get("freeze_digest") == RUN["digest"]:
        history[-1] = {**entry, "note": history[-1].get("note")}
    else:
        history = history + [{**entry, "note": RUN.get("note")}]
    rec = {"id": gid, "name": g["name"], "rule": g["rule"], "threshold": g["threshold"],
           "outcome": body["outcome"], "status": config.OUTCOME_STATUS[body["outcome"]],
           "freeze_digest": RUN["digest"], "computed": now, "prereg_commit": DF.PREREG_COMMIT,
           "decisions": decisions_for(gid), "deviation": None, "run_history": history, **body}
    util.write_json(f, clean(rec))
    return rec


# ── the ladder in the held-out cities ───────────────────────────────────────────────────────
def city_table(h: pd.DataFrame) -> list[dict]:
    rows = []
    for c in config.HOLDOUT_CITIES:
        x = h[h["city"] == c]
        if x.empty:
            rows.append({"city": c, "n": 0})
            continue
        r = {"city": c, "n": int(len(x)), "stations": int(x["station_id"].nunique()),
             "first": x["date"].min().date().isoformat(), "last": x["date"].max().date().isoformat(),
             "mean_ground": float(x["pm25"].mean())}
        for m in ("m0", "m1", "m2"):
            r[f"rmse_{m}"] = rmse(x[m], x["pm25"])
            r[f"bias_{m}"] = float((x[m] - x["pm25"]).mean())
        r["skill_m1"], r["skill_m2"] = skill(r["rmse_m1"], r["rmse_m0"]), skill(r["rmse_m2"], r["rmse_m0"])
        r["gain_m2_over_m1"] = skill(r["rmse_m2"], r["rmse_m1"])
        rows.append(r)
    return rows


def ga1_outcome(rows: list[dict], rung: str) -> dict:
    th = GATE["G-A1"]["threshold"]
    scored = [r for r in rows if r.get("n")]
    lower = sum(1 for r in scored if r[f"rmse_{rung}"] < r["rmse_m0"])
    med = float(np.median([r[f"skill_{rung}"] for r in scored])) if scored else float("nan")
    if lower >= th["agree_cities"] and med >= th["agree_median_skill"]:
        o = "agrees"
    elif lower <= th["disagree_cities_max"] or med <= th["disagree_median_skill"]:
        o = "disagrees"
    else:
        o = "inconclusive"
    return {"outcome": o, "cities_lower": lower, "cities": len(scored), "median_skill": med}


def bootstrap_median_skill(h: pd.DataFrame) -> dict:
    """D14: calendar-month blocks resampled within each city."""
    rng = np.random.default_rng(config.SEED)
    per = []
    for c in config.HOLDOUT_CITIES:
        x = h[h["city"] == c]
        if x.empty:
            continue
        blk = x["date"].dt.to_period("M")
        g = pd.DataFrame({"b": blk, "e0": (x["m0"] - x["pm25"]) ** 2, "e2": (x["m2"] - x["pm25"]) ** 2}).groupby("b")
        s = g.agg(e0=("e0", "sum"), e2=("e2", "sum"), n=("e0", "size"))
        per.append(s[["e0", "e2", "n"]].to_numpy())
    meds = np.empty(DF.BOOT_REPS)
    for b in range(DF.BOOT_REPS):
        sk = []
        for a in per:
            pick = a[rng.integers(0, len(a), len(a))].sum(axis=0)
            sk.append(1 - np.sqrt(pick[1] / pick[2]) / np.sqrt(pick[0] / pick[2]))
        meds[b] = np.median(sk)
    lo, hi = np.percentile(meds, [50 * (1 - DF.BOOT_LEVEL), 100 - 50 * (1 - DF.BOOT_LEVEL)])
    return {"reps": DF.BOOT_REPS, "level": DF.BOOT_LEVEL, "lo": float(lo), "hi": float(hi),
            "blocks_per_city": [int(len(a)) for a in per]}


def g_a1(h: pd.DataFrame, rows: list[dict]) -> dict:
    m2 = ga1_outcome(rows, "m2")
    m1 = ga1_outcome(rows, "m1")
    burn = []
    for c in DF.BURNING_CITIES:
        x = h[(h["city"] == c) & h["month"].isin(DF.BURNING_MONTHS)]
        burn.append({"city": c, "n": int(len(x)), "rmse_m0": rmse(x["m0"], x["pm25"]), "rmse_m2": rmse(x["m2"], x["pm25"]),
                     "skill_m2": skill(rmse(x["m2"], x["pm25"]), rmse(x["m0"], x["pm25"])) if len(x) else None})
    boot = bootstrap_median_skill(h)
    return record("G-A1", {
        "outcome": m2["outcome"], "cities_lower": m2["cities_lower"], "cities": m2["cities"],
        "median_skill": m2["median_skill"], "m1_judged_by_this_rule": m1, "per_city": rows,
        "sensitivities": [
            {"key": "bootstrap_interval", "what": "month-block bootstrap interval of the median skill (decides nothing)",
             "value": boot},
            {"key": "burning_season", "what": "January-April skill in Hanoi, Vientiane and Yangon (decides nothing)",
             "value": burn}]})


def g_a2(rows: list[dict]) -> dict:
    th = GATE["G-A2"]["threshold"]
    s = [r for r in rows if r.get("n")]
    lower2 = sum(1 for r in s if r["rmse_m2"] < r["rmse_m1"])
    lower1 = sum(1 for r in s if r["rmse_m1"] < r["rmse_m2"])
    med = float(np.median([r["gain_m2_over_m1"] for r in s])) if s else float("nan")
    if lower2 >= th["agree_cities"] and med >= th["agree_median_gain"]:
        o = "agrees"
    elif lower1 >= th["disagree_cities"]:
        o = "disagrees"
    else:
        o = "inconclusive"
    return record("G-A2", {"outcome": o, "cities_m2_lower": lower2, "cities_m1_lower": lower1, "cities": len(s),
                           "median_gain": med,
                           "per_city": [{k: r[k] for k in ("city", "n", "rmse_m1", "rmse_m2", "gain_m2_over_m1")} for r in s]})


def thai_units_table(t: pd.DataFrame) -> list[dict]:
    rows = []
    for u, x in t.groupby("unit"):
        r = {"unit": u, "fold": int(x["fold"].iloc[0]), "n": int(len(x)), "stations": int(x["station_id"].nunique())}
        for m in ("m0", "m1", "m2"):
            xx = x[x[m].notna()]
            r[f"rmse_{m}"] = rmse(xx[m], xx["pm25"])
        r["skill_m1"], r["skill_m2"] = skill(r["rmse_m1"], r["rmse_m0"]), skill(r["rmse_m2"], r["rmse_m0"])
        rows.append(r)
    return rows


def g_a3(t: pd.DataFrame, heldout_median: float) -> tuple[dict, list[dict]]:
    th = GATE["G-A3"]["threshold"]
    units = thai_units_table(t)
    big = [u for u in units if u["n"] >= DF.THAI_UNIT_MIN_DAYS]
    thai_med = float(np.median([u["skill_m2"] for u in big])) if big else float("nan")
    if not big or not thai_med > 0:
        o, ratio, why = "not_testable", None, "the Thai median skill is not above zero" if big else "no Thai unit qualifies"
    else:
        ratio = heldout_median / thai_med
        o = "agrees" if ratio >= th["agree_ratio"] else "disagrees" if ratio < th["disagree_ratio"] else "inconclusive"
        why = None
    return record("G-A3", {"outcome": o, "ratio": ratio, "heldout_median_skill": heldout_median,
                           "thai_median_skill": thai_med, "thai_units_scored": len(big),
                           "thai_units_total": len(units), "not_testable_reason": why,
                           "thai_units": sorted(big, key=lambda u: -u["n"])}), units


def g_a4(h: pd.DataFrame) -> dict:
    th = GATE["G-A4"]["threshold"]
    inside = (h["pm25"] >= h["lo"]) & (h["pm25"] <= h["hi"])
    rows = []
    for c in config.HOLDOUT_CITIES:
        m = h["city"] == c
        if m.any():
            rows.append({"city": c, "n": int(m.sum()), "coverage": float(inside[m].mean()),
                         "below": float((h.loc[m, "pm25"] < h.loc[m, "lo"]).mean()),
                         "above": float((h.loc[m, "pm25"] > h.loc[m, "hi"]).mean()),
                         "median_width": float((h.loc[m, "hi"] - h.loc[m, "lo"]).median())})
    lo, hi = th["city_band"]
    in_band = sum(1 for r in rows if lo <= r["coverage"] <= hi)
    pooled = float(np.mean([r["coverage"] for r in rows])) if rows else float("nan")
    plo, phi = th["pooled_band"]
    dlo, dhi = th["disagree_pooled"]
    if in_band >= th["agree_cities"] and plo <= pooled <= phi:
        o = "agrees"
    elif in_band <= th["disagree_cities_max"] or pooled < dlo or pooled > dhi:
        o = "disagrees"
    else:
        o = "inconclusive"
    return record("G-A4", {"outcome": o, "cities_in_band": in_band, "cities": len(rows), "pooled_coverage": pooled,
                           "pooled_station_days": float(inside.mean()), "per_city": rows})


def g_a5(h: pd.DataFrame) -> dict:
    th = GATE["G-A5"]["threshold"]
    x = h.copy()
    x["bin"] = pd.qcut(x["ood"], 5, labels=[1, 2, 3, 4, 5]).astype(int)
    x["err"] = (np.log1p(x["pm25"]) - x["m2_log"]).abs()
    x["inside"] = (x["pm25"] >= x["lo"]) & (x["pm25"] <= x["hi"])
    bins = []
    for b, g in x.groupby("bin"):
        bins.append({"bin": int(b), "n": int(len(g)), "score_min": float(g["ood"].min()), "score_max": float(g["ood"].max()),
                     "median_abs_log_error": float(g["err"].median()), "coverage": float(g["inside"].mean()),
                     "rmse_m2": rmse(g["m2"], g["pm25"]),
                     "by_city": {c: int(n) for c, n in g["city"].value_counts().items()}})
    med = pd.Series([b["median_abs_log_error"] for b in bins])
    rho = float(pd.Series(range(1, len(bins) + 1)).corr(med, method="spearman"))
    top, bottom = bins[-1]["median_abs_log_error"], bins[0]["median_abs_log_error"]
    ratio = top / bottom if bottom else float("nan")
    if rho >= th["agree_rank_rho"] and ratio >= th["agree_top_over_bottom"]:
        o = "agrees"
    elif top <= bottom:
        o = "disagrees"
    else:
        o = "inconclusive"
    city_ood = {c: float(x.loc[x["city"] == c, "ood"].median()) for c in config.HOLDOUT_CITIES if (x["city"] == c).any()}
    return record("G-A5", {"outcome": o, "rho": rho, "top_over_bottom": ratio, "bins": bins,
                           "median_score_by_city": city_ood})


def skill_of(x: pd.DataFrame) -> float:
    return skill(rmse(x["m2"], x["pm25"]), rmse(x["m0"], x["pm25"]))


def g_a6(h: pd.DataFrame) -> dict:
    th = GATE["G-A6"]["threshold"]
    cut = pd.Timestamp(config.BEFORE_TRAINING)
    rows, q = [], []
    for c in config.HOLDOUT_CITIES:
        x = h[h["city"] == c]
        b, f = x[x["date"] < cut], x[x["date"] >= cut]
        r = {"city": c, "n_before": int(len(b)), "n_from": int(len(f))}
        if len(b) >= th["min_days_each"] and len(f) >= th["min_days_each"]:
            r.update(skill_before=skill_of(b), skill_from=skill_of(f))
            r["drop"] = r["skill_before"] - r["skill_from"]
            q.append(r)
        rows.append(r)
    if len(q) < 3:
        o, med = "not_testable", None
    else:
        med = float(np.median([r["drop"] for r in q]))
        o = "agrees" if med >= th["agree_median_drop"] else "disagrees" if med <= th["disagree_median_drop"] else "inconclusive"
    return record("G-A6", {"outcome": o, "median_drop": med, "cities_qualifying": len(q), "per_city": rows,
                           "not_testable_reason": f"fewer than three cities have {th['min_days_each']} station-days both before and "
                           f"from {config.BEFORE_TRAINING}"
                           if len(q) < 3 else None})


def g_a7(v: pd.DataFrame) -> dict:
    th = GATE["G-A7"]["threshold"]
    if v.empty:
        return record("G-A7", {"outcome": "not_testable", "rows": 0,
                               "not_testable_reason": "no Thai station-day of the overlap has both versions"})
    r1, r2 = rmse(v["m2_v1"], v["pm25"]), rmse(v["m2_v2"], v["pm25"])
    ratio = r2 / r1
    o = "agrees" if ratio <= th["agree_ratio"] else "disagrees" if ratio > th["disagree_ratio"] else "inconclusive"
    return record("G-A7", {"outcome": o, "rows": int(len(v)), "stations": int(v["station_id"].nunique()),
                           "rmse_v1": r1, "rmse_v2": r2, "ratio": ratio,
                           "first": v["date"].min().date().isoformat(), "last": v["date"].max().date().isoformat(),
                           "sensitivities": [{"key": "raw_geoscf", "what": "GEOS-CF's own PM2.5 against the ground on "
                                              "the same station-days, v1 and v2 (decides nothing)",
                                              "value": {"rmse_v1": rmse(v["gcf_pm25_v1"], v["pm25"]),
                                                        "rmse_v2": rmse(v["gcf_pm25_v2"], v["pm25"])}}]})


def csi_counts(obs: np.ndarray, est: np.ndarray) -> dict:
    h = int((obs & est).sum()); m = int((obs & ~est).sum()); fa = int((~obs & est).sum())
    return {"hits": h, "misses": m, "false_alarms": fa,
            "csi": h / (h + m + fa) if (h + m + fa) else float("nan"),
            "hit_rate": h / (h + m) if (h + m) else float("nan"),
            "false_alarm_ratio": fa / (h + fa) if (h + fa) else float("nan")}


def g_a8(h: pd.DataFrame) -> dict:
    th = GATE["G-A8"]["threshold"]
    lim = th["exceed_ug"]
    rows, qual = [], []
    for c in config.HOLDOUT_CITIES:
        x = h[h["city"] == c]
        obs = (x["pm25"] > lim).to_numpy()
        r = {"city": c, "n": int(len(x)), "unhealthy_days": int(obs.sum())}
        if obs.sum() >= th["min_exceed_days"]:
            r["m0"] = csi_counts(obs, (x["m0"] > lim).to_numpy())
            r["m2"] = csi_counts(obs, (x["m2"] > lim).to_numpy())
            qual.append((c, x, obs))
        rows.append(r)
    if not qual:
        return record("G-A8", {"outcome": "not_testable", "per_city": rows,
                               "not_testable_reason": f"no held-out city has {th['min_exceed_days']} unhealthy station-days"})
    better = sum(1 for r in rows if "m2" in r and r["m2"]["csi"] > r["m0"]["csi"])
    allx = pd.concat([x for _, x, _ in qual])
    obs = (allx["pm25"] > lim).to_numpy()
    p0, p2 = csi_counts(obs, (allx["m0"] > lim).to_numpy()), csi_counts(obs, (allx["m2"] > lim).to_numpy())
    diff = p2["csi"] - p0["csi"]
    if better * 2 > len(qual) and diff >= th["agree_pooled_gain"]:
        o = "agrees"
    elif p2["csi"] < p0["csi"]:
        o = "disagrees"
    else:
        o = "inconclusive"
    return record("G-A8", {"outcome": o, "cities_qualifying": len(qual), "cities_m2_better": better,
                           "pooled_m0": p0, "pooled_m2": p2, "pooled_gain": diff, "per_city": rows})


def g_a9(pairs: pd.DataFrame) -> dict:
    th = GATE["G-A9"]["threshold"]
    fits, sensors = {}, []
    for brand, g in pairs.groupby("provider"):
        bkk = g[g["city"] == "Bangkok"]
        if len(bkk) >= 3:
            A = np.column_stack([np.ones(len(bkk)), np.log1p(bkk["pm25"]), bkk["pw_rh2m"]])
            coef = np.linalg.lstsq(A, np.log1p(bkk["partner_pm25"].to_numpy()), rcond=None)[0]
            fits[brand] = {"a": float(coef[0]), "b": float(coef[1]), "c": float(coef[2]), "pair_days": int(len(bkk)),
                           "sensors": int(bkk["station_id"].nunique())}
        for sid, x in g[g["city"] != "Bangkok"].groupby("station_id"):
            s = {"station_id": sid, "brand": brand, "name": x["name"].iloc[0], "city": x["city"].iloc[0],
                 "country": x["country"].iloc[0], "pair_days": int(len(x))}
            if len(x) >= th["min_pair_days"] and brand in fits:
                f = fits[brand]
                corr = np.expm1(f["a"] + f["b"] * np.log1p(x["pm25"]) + f["c"] * x["pw_rh2m"])
                s.update(rmse_raw=rmse(x["pm25"], x["partner_pm25"]), rmse_corrected=rmse(corr, x["partner_pm25"]))
                s["lowered"] = s["rmse_corrected"] < s["rmse_raw"]
                s["transfer"] = True
            else:
                s["transfer"] = False
                s["why_not"] = f"fewer than {th['min_pair_days']} pair-days" if len(x) < th["min_pair_days"] else "no Bangkok fit for the brand"
            sensors.append(s)
    tx = [s for s in sensors if s["transfer"]]
    jk = [s for s in tx if s["city"] == "Jakarta"]
    if not tx or not jk:
        return record("G-A9", {"outcome": "not_testable", "fits": fits, "sensors": sensors,
                               "not_testable_reason": "no Jakarta transfer sensor" if tx else "no transfer sensor"})
    share = sum(s["lowered"] for s in tx) / len(tx)
    jl = all(s["lowered"] for s in jk)
    jr = any(s["rmse_corrected"] > s["rmse_raw"] for s in jk)
    if share >= th["agree_share"] and jl:
        o = "agrees"
    elif share < th["disagree_share"] or jr:
        o = "disagrees"
    else:
        o = "inconclusive"
    return record("G-A9", {"outcome": o, "share_lowered": share, "transfer_sensors": len(tx),
                           "lowered": int(sum(s["lowered"] for s in tx)), "jakarta": jk, "fits": fits,
                           "sensors": sensors,
                           "note": "Jakarta's partner is tagged reference by OpenAQ, not verified."})


def g_a10(n2: pd.DataFrame) -> dict:
    th = GATE["G-A10"]["threshold"]
    units = []
    for u, x in n2.groupby("unit"):
        units.append({"unit": u, "n": int(len(x)), "stations": int(x["station_id"].nunique()),
                      "rmse_m0": rmse(x["m0"], x["no2_ppb"]), "rmse_m2": rmse(x["m2"], x["no2_ppb"])})
        units[-1]["skill"] = skill(units[-1]["rmse_m2"], units[-1]["rmse_m0"])
    big = [u for u in units if u["n"] >= DF.THAI_UNIT_MIN_DAYS]
    if len(big) < th["min_units"]:
        return record("G-A10", {"outcome": "not_testable", "units_scored": len(big), "units": units,
                                "not_testable_reason": f"fewer than {th['min_units']} Thai units have {DF.THAI_UNIT_MIN_DAYS} NO2 "
                                                       f"station-days"})
    med = float(np.median([u["skill"] for u in big]))
    o = "agrees" if med >= th["agree_median_skill"] else "disagrees" if med <= th["disagree_median_skill"] else "inconclusive"
    return record("G-A10", {"outcome": o, "median_skill": med, "units_scored": len(big), "units_total": len(units),
                            "units": sorted(big, key=lambda u: -u["n"]),
                            "pooled": {"rmse_m0": rmse(n2["m0"], n2["no2_ppb"]), "rmse_m2": rmse(n2["m2"], n2["no2_ppb"])}})


# ── the chosen model and the dashboard's rows ───────────────────────────────────────────────
RUNGS = {"m0": "M0", "m1": "M1", "m2": "M2"}


def chosen(g1: dict) -> dict:
    """config: the SIMPLEST rung whose G-A1-style outcome against M0 agrees; else GEOS-CF raw."""
    m1o, m2o = g1["m1_judged_by_this_rule"]["outcome"], g1["outcome"]
    rung = "m1" if m1o == "agrees" else "m2" if m2o == "agrees" else "m0"
    return {"rung": rung, "label": RUNGS[rung], "m1_outcome": m1o, "m2_outcome": m2o,
            "freeze_digest": RUN["digest"], "rule": "the simplest rung whose G-A1-style outcome against M0 agrees; "
            "if neither agrees, GEOS-CF raw with its measured error"}


def dashboard(ch: dict, fitrec: dict, df: pd.DataFrame) -> dict:
    est = pd.read_parquet(OUT["model"] / "estimates.parquet")
    ground = df[df["pm25"].notna() & df["grade"].eq("reference")][["station_id", "date", "pm25"]]
    est = est.merge(ground.rename(columns={"station_id": "point"}), on=["point", "date"], how="left")
    rung = ch["rung"]
    pts = []
    for p in fitrec["estimates"]["points"]:
        x = est[est["point"] == p["point"]].sort_values("date")
        days = [{"date": d.date().isoformat(), "est": v, "lo": lo, "hi": hi, "flag": bool(fl), "score": sc,
                 "m0": a0, "m1": a1, "m2": a2, "ground": gr, "fire_outage": bool(fo), "gcf_version": gv}
                for d, v, lo, hi, fl, sc, a0, a1, a2, gr, fo, gv in zip(
                    x["date"], x[rung], x["lo"], x["hi"], x["flag"], x["ood"], x["m0"], x["m1"], x["m2"],
                    x["pm25"], x["fire_outage"], x["gcf_version"])]
        with_est = [d for d in days if d["est"] is not None and np.isfinite(d["est"])]
        pts.append({**{k: p.get(k) for k in ("point", "city", "country", "lat", "lon", "station_id", "name",
                                            "network", "monitor")},
                    "days": days, "latest": with_est[-1] if with_est else None,
                    "flagged_days": int(sum(d["flag"] for d in days)),
                    "ground_days": int(sum(d["ground"] is not None and np.isfinite(d["ground"]) for d in days))})
    return {"freeze_digest": RUN["digest"], "rung": rung, "window": fitrec["estimates"]["window"],
            "flag_threshold": fitrec["unlike"]["flag_threshold"], "points": pts}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--synthetic", action="store_true")
    ap.add_argument("--note", default=None, help="a run_history note (a bug fix after a result must say so)")
    a = ap.parse_args()
    config.require_gates()
    if a.synthetic:
        RUN.update(digest="synthetic", frozen=None)
        OUT.update(dir=config.DATA_DIR / "dev", model=config.DATA_DIR / "dev" / "model")
    else:
        from freeze import require_freeze
        RUN.update(require_freeze())
        OUT.update(dir=config.DATA_DIR, model=config.DATA_DIR / "model")
    RUN["note"] = a.note
    fitrec = json.loads((OUT["model"] / "fit.json").read_text())
    if fitrec.get("freeze_digest") != RUN["digest"]:
        raise SystemExit(f"fit.json was computed under {str(fitrec.get('freeze_digest'))[:16]}, not the latest freeze "
                         f"{RUN['digest'][:16]}: re-run fit.py under this freeze first")
    h = pd.read_parquet(OUT["model"] / "heldout.parquet")
    n_all = len(h)
    h = h[h["m1_ok"] & h["m0"].notna() & h["m2"].notna()].reset_index(drop=True)   # D9
    t = pd.read_parquet(OUT["model"] / "thai_oof.parquet")
    rows = city_table(h)
    g1 = g_a1(h, rows)
    g_a2(rows)
    _, thai_units = g_a3(t, g1["median_skill"])
    g_a4(h)
    g_a5(h)
    g_a6(h)
    g_a7(pd.read_parquet(OUT["model"] / "v1v2.parquet"))
    g_a8(h)
    df = T.load(a.synthetic)
    g_a9(T.lowcost_pairs(df, T.stations(a.synthetic)))
    g_a10(pd.read_parquet(OUT["model"] / "no2_oof.parquet"))
    ch = chosen(g1)
    util.write_json(OUT["dir"] / "chosen.json", clean(ch))
    pooled = {m: rmse(h[m], h["pm25"]) for m in ("m0", "m1", "m2")}
    util.write_json(OUT["dir"] / "ladder.json", clean({
        "freeze_digest": RUN["digest"], "scored_station_days": len(h), "removed_without_m1_terms": n_all - len(h),
        "cities": rows, "pooled_station_days": pooled, "thai_units": thai_units,
        "thai_pooled": {m: rmse(t.loc[t[m].notna(), m], t.loc[t[m].notna(), "pm25"]) for m in ("m0", "m1", "m2")},
        "m1_rule_outcome": g1["m1_judged_by_this_rule"]}))
    util.write_json(OUT["dir"] / "dashboard.json", clean(dashboard(ch, fitrec, df)))
    for gid in GATE:
        r = json.loads((OUT["dir"] / f"check_{gid}.json").read_text())
        log(f"  {gid:6s} {r['outcome']:13s} {r['status']:9s} {r['name']}")
    log(f"  chosen model: {ch['label']} (M1 {ch['m1_outcome']}, M2 {ch['m2_outcome']})")


if __name__ == "__main__":
    main()
