"""After the results · figures added once the checks had run. Every one of them decides nothing.

Reads the published run's outputs (data/model/*, the check records, data/freeze.json) and the frozen input
tables, records the fingerprint it read, and writes data/after_results.json. No boosted-tree model is refitted:
the boosted trees are applied from their saved files, and the simple correction's coefficients are the
saved ones (or, for out-of-fold figures, recomputed by the same weighted least squares on the same folds, which
takes seconds). None of this changes a check, a pass mark, the chosen model or any registered output.

  high_days          the shown model's (M1's) G-A8-style figures: CSI, hit rate, false-alarm ratio
  before_training    M1 under G-A6's rule
  version_switch     M1 under G-A7's rule (out of fold, v1 against v2 inputs)
  level              GEOS-CF against the measured mean, per city and month
  cleaning           held-out outcomes under other ways of removing the 985 µg/m³ fault value, and the other
                     data-quality values left in
  vientiane          G-A1 without Vientiane, and how near each city is to Thailand's training monitors
  city_bootstrap     the median skill's interval when the cities themselves are resampled
  panels             the dashboard's monitor per city: most valid days in the window, M1 there, last valid day
  provenance         each station's provider, agency and licence as OpenAQ records them
  timing             git times of the registration, the decisions and the data fix; the fingerprints
  firms_probe        which VIIRS products detected fires during the May 2026 S-NPP gap (cached)

It lives in pipeline/after/, outside the fingerprint's file list on purpose (freeze.py reads pipeline/*.py only):
it is not analysis the registered checks read, and adding it changes no fingerprinted file. Run from pipeline/:
`uv run python after/after_results.py`.
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import gzip
import io
import json
import subprocess
import time

import numpy as np
import pandas as pd

import config
import definitions as DF
import table as T
import util

D = config.DATA_DIR
M = D / "model"
OUT = D / "after_results.json"
NOTE = "added after the results; decides nothing"
LIM = config.EXCEED_UG

# The commits whose times the pages quote (read from git, never typed as times).
COMMITS = {"registration": DF.PREREG_COMMIT, "decisions": "d57b28a", "data_fix": "a4df176"}

# Who operates each AirNow-relayed series (AirNow's own site list: files.airnowtech.org Monitoring_Site_Locations_V2).
AIRNOW_AGENCY = {
    "L367925": "Singapore National Environment Agency (regional reading)",
    "L367926": "Singapore National Environment Agency (regional reading)",
    "L367927": "Singapore National Environment Agency (regional reading)",
    "L367928": "Singapore National Environment Agency (regional reading)",
    "L367929": "Singapore National Environment Agency (regional reading)",
    "L229190": "Thailand Pollution Control Department",
}
EMBASSY = "US Department of State (embassy or consulate monitor)"
PROVIDER_AGENCY = {
    "Air4Thai": "Thailand Pollution Control Department (Air4Thai)",
    "Hanoi Air Quality Monitoring Network": "Hanoi Department of Agriculture and Environment (city network)",
    "Ho Chi Minh City": EMBASSY,
    "SPARTAN Network": "SPARTAN research network",
    "Clean Air Catalyst": "Clean Air Catalyst",
    "AirGradient": "AirGradient low-cost sensor (owner-operated)",
    "Clarity": "Clarity low-cost sensor",
}


def rmse(a, b) -> float:
    e = np.asarray(a, float) - np.asarray(b, float)
    return float(np.sqrt(np.mean(e * e))) if len(e) else float("nan")


def skill(m, base) -> float:
    return float(1 - m / base) if base else float("nan")


def csi(obs: np.ndarray, est: np.ndarray) -> dict:
    h = int((obs & est).sum()); m = int((obs & ~est).sum()); fa = int((~obs & est).sum())
    return {"hits": h, "misses": m, "false_alarms": fa, "csi": h / (h + m + fa) if h + m + fa else None,
            "hit_rate": h / (h + m) if h + m else None, "false_alarm_ratio": fa / (h + fa) if h + fa else None}


def git_time(ref: str) -> str | None:
    try:
        out = subprocess.run(["git", "-C", str(config.REPO_ROOT), "log", "-1", "--format=%cI", ref],
                             capture_output=True, text=True, timeout=30).stdout.strip()
        return pd.Timestamp(out).tz_convert("UTC").strftime("%Y-%m-%dT%H:%M:%SZ") if out else None
    except Exception:                                            # noqa: BLE001
        return None


# ── the shown model on high days, before training, and on the version switch ───────────────
def high_days(h: pd.DataFrame) -> dict:
    per, qual = [], []
    for c in config.HOLDOUT_CITIES:
        x = h[h["city"] == c]
        obs = (x["pm25"] > LIM).to_numpy()
        r = {"city": c, "days_above": int(obs.sum()), "n": int(len(x))}
        if obs.sum() >= 30:
            for m in ("m0", "m1", "m2"):
                r[m] = csi(obs, (x[m] > LIM).to_numpy())
            qual.append(x)
        per.append(r)
    allx = pd.concat(qual)
    obs = (allx["pm25"] > LIM).to_numpy()
    pooled = {m: csi(obs, (allx[m] > LIM).to_numpy()) for m in ("m0", "m1", "m2")}
    m1_better = sum(1 for r in per if "m1" in r and r["m1"]["csi"] > r["m0"]["csi"])
    return {"note": NOTE, "threshold_ug": LIM, "cities_qualifying": len(qual), "cities_m1_better": m1_better,
            "pooled": pooled, "per_city": per,
            "m1_bias_by_city": {c: float((x["m1"] - x["pm25"]).mean()) for c, x in h.groupby("city")}}


def before_training(h: pd.DataFrame) -> dict:
    cut = pd.Timestamp(config.BEFORE_TRAINING)
    rows, q = [], []
    for c in config.HOLDOUT_CITIES:
        x = h[h["city"] == c]
        b, f = x[x["date"] < cut], x[x["date"] >= cut]
        r = {"city": c, "n_before": int(len(b)), "n_from": int(len(f))}
        if len(b) >= 180 and len(f) >= 180:
            r["drop_m1"] = skill(rmse(b["m1"], b["pm25"]), rmse(b["m0"], b["pm25"])) - \
                skill(rmse(f["m1"], f["pm25"]), rmse(f["m0"], f["pm25"]))
            q.append(r["drop_m1"])
        rows.append(r)
    return {"note": NOTE, "median_drop_m1": float(np.median(q)) if len(q) >= 3 else None, "cities": len(q), "per_city": rows}


def version_switch(df: pd.DataFrame) -> dict:
    tr = T.thai_pm25(df)
    A, ok = T.m1_design(tr)
    y, w, fo = tr["y"].to_numpy(), tr["w"].to_numpy(), tr["fold"].to_numpy()
    betas = {}
    for f in range(config.THAI_FOLDS):
        fit = ok & (fo != f)
        sw = np.sqrt(w[fit])
        betas[f] = np.linalg.lstsq(A[fit] * sw[:, None], y[fit] * sw, rcond=None)[0]
    ov = tr[(tr["date"] >= config.V1V2_OVERLAP[0]) & (tr["date"] <= config.V1V2_OVERLAP[1])
            & tr["gcf_pm25_v1"].notna() & tr["gcf_pm25_v2"].notna()].copy()
    g = pd.read_parquet(D / "geoscf_days.parquet", columns=["gcf_cell", "utc_offset_h", "date", "version", "gcf_pm25", "gcf_zpbl", "gcf_rh"])
    g = g[g["version"] == "v2"].drop(columns="version").rename(columns=lambda c: c + "__v2" if c.startswith("gcf_") and c != "gcf_cell" else c)
    ov = ov.merge(g, on=["gcf_cell", "utc_offset_h", "date"], how="inner")
    ov2 = ov.copy()
    for c in ("gcf_pm25", "gcf_zpbl", "gcf_rh"):
        ov2[c] = ov[c + "__v2"]
    A1, ok1 = T.m1_design(ov)
    A2, ok2 = T.m1_design(ov2)
    b = np.vstack([betas[f] for f in ov["fold"]])
    m1v1, m1v2 = np.expm1((A1 * b).sum(axis=1)), np.expm1((A2 * b).sum(axis=1))
    keep = ok1 & ok2
    th = pd.read_parquet(M / "thai_oof.parquet", columns=["station_id", "date", "m1"])
    chk = ov[["station_id", "date"]].assign(r=m1v1).merge(th, on=["station_id", "date"])
    r1, r2 = rmse(m1v1[keep], ov["pm25"][keep]), rmse(m1v2[keep], ov["pm25"][keep])
    return {"note": NOTE, "rows": int(keep.sum()), "rmse_v1": r1, "rmse_v2": r2, "ratio": r2 / r1,
            "check_against_saved_oof_max_diff": float(np.nanmax(np.abs(chk["r"] - chk["m1"]))) if len(chk) else None}


def level(h: pd.DataFrame) -> dict:
    out = []
    for c, x in h.groupby("city"):
        mo = x.groupby(x["date"].dt.month).agg(m0=("m0", "mean"), g=("pm25", "mean"), n=("pm25", "size"))
        mo = mo[mo["n"] >= 20]
        r = mo["m0"] / mo["g"]
        out.append({"city": c, "gcf_mean": float(x["m0"].mean()), "measured_mean": float(x["pm25"].mean()),
                    "ratio": float(x["m0"].mean() / x["pm25"].mean()),
                    "monthly_ratio_min": float(r.min()) if len(r) else None, "monthly_ratio_max": float(r.max()) if len(r) else None,
                    "months": int(len(r))})
    return {"note": NOTE, "per_city": sorted(out, key=lambda z: -z["ratio"])}


# ── the fault value: other rules, and what else was left in ─────────────────────────────────
def prefix_heldout() -> tuple[pd.DataFrame, pd.DataFrame]:
    """Held-out rows under the registered rule alone (as in the first run), predicted by the saved models."""
    import lightgbm as lgb
    cols = list(dict.fromkeys(T.BASE_COLS + ["pm25_hmin", "pm25_hours"] + [c for c in T.FEATURES if c not in ("sin_doy", "cos_doy", "dow")]))
    df = pd.read_parquet(D / "station_days.parquet", columns=cols)
    df = df[(df["date"] >= config.START) & (df["date"] <= config.END)].reset_index(drop=True)
    for c in T.FEATURES:
        if c in df and df[c].dtype == "float64":
            df[c] = df[c].astype("float32")
    df = T.add_date(df)
    base = df["grade"].eq("reference") & df["pm25"].notna() & df["gcf_version"].ne("none") & df["gcf_pm25"].notna()
    ho = df[~df["in_train_country"] & df["city"].isin(config.HOLDOUT_CITIES) & base].copy().reset_index(drop=True)
    fitrec = json.loads((M / "fit.json").read_text())
    A, ok = T.m1_design(ho)
    ho["m0"], ho["m1"], ho["m1_ok"] = ho["gcf_pm25"].astype(float), np.where(ok, np.expm1(A @ np.array(fitrec["m1"]["beta"])), np.nan), ok
    b = lgb.Booster(model_file=str(M / "m2_final.txt"))
    ho["m2"] = np.expm1(b.predict(T.X(ho), num_threads=1))
    del b
    th = df[df["in_train_country"] & base][["station_id", "date", "pm25", "pm25_hmin", "pm25_hmax"]]
    keep = ["station_id", "date", "city", "month", "year", "pm25", "pm25_hmin", "pm25_hmax", "m0", "m1", "m1_ok", "m2"]
    return ho[keep], th


def cleaning() -> dict:
    import checks as C
    C.record = lambda gid, body: {"id": gid, **body}
    C.RUN["digest"] = "after-results"
    F, th = prefix_heldout()
    thai = pd.read_parquet(M / "thai_oof.parquet")
    thai_all = thai.merge(th[["station_id", "date", "pm25_hmin", "pm25_hmax"]], on=["station_id", "date"], how="left")
    flat = (F["pm25_hmin"] == F["pm25_hmax"]) & (F["pm25_hmax"] != DF.AIRNOW_FAULT_UG)
    rules = [
        ("registered", "the registered rule alone, as in the first run", np.ones(len(F), bool), None),
        ("published", "no hour at 985 µg/m³ (the correction published)", (F["pm25_hmax"] != 985).to_numpy(), "hmax985"),
        ("hour_ge_900", "no hour at or above 900", (F["pm25_hmax"] < 900).to_numpy(), "hmax900"),
        ("hour_gt_500", "no hour above 500", (F["pm25_hmax"] <= 500).to_numpy(), "hmax500"),
        ("mean_le_500", "daily mean at most 500", (F["pm25"] <= 500).to_numpy(), "mean500"),
        ("mean_le_300", "daily mean at most 300", (F["pm25"] <= 300).to_numpy(), "mean300"),
        ("mean_le_200", "daily mean at most 200", (F["pm25"] <= 200).to_numpy(), "mean200"),
        ("all_hours_985", "drop only days at 985 in every hour", (F["pm25_hmin"] != 985).to_numpy(), "hmin985"),
        ("plus_other_values", "as published, and also drop same-value-all-day, zero-filled and −15-floor days",
         ((F["pm25_hmax"] != 985) & ~flat & (F["pm25"] > 0) & (F["pm25_hmin"] > -15)).to_numpy(), "other"),
    ]

    def thai_keep(kind):
        t = thai_all
        if kind is None or kind == "hmax985" or kind == "hmin985":
            return np.ones(len(t), bool) if kind is None else (t["pm25_hmax"] != 985).to_numpy() if kind == "hmax985" else (t["pm25_hmin"] != 985).to_numpy()
        if kind == "hmax900":
            return (t["pm25_hmax"] < 900).to_numpy()
        if kind == "hmax500":
            return (t["pm25_hmax"] <= 500).to_numpy()
        if kind.startswith("mean"):
            return (t["pm25"] <= float(kind[4:])).to_numpy()
        tf = (t["pm25_hmin"] == t["pm25_hmax"]) & (t["pm25_hmax"] != 985)
        return ((t["pm25_hmax"] != 985) & ~tf & (t["pm25"] > 0) & (t["pm25_hmin"] > -15)).to_numpy()

    out = []
    for key, label, mask, kind in rules:
        h = F[mask]
        h = h[h["m1_ok"] & h["m0"].notna() & h["m2"].notna()].reset_index(drop=True)
        rows = C.city_table(h)
        g1 = C.ga1_outcome(rows, "m2")
        m1 = C.ga1_outcome(rows, "m1")
        tk = thai_keep(kind)
        t = thai_all[tk]
        g3, _ = C.g_a3(t, g1["median_skill"])
        chosen = "m1" if m1["outcome"] == "agrees" else "m2" if g1["outcome"] == "agrees" else "m0"
        out.append({"key": key, "label": label, "heldout_rows": int(len(h)), "thai_rows_dropped": int((~tk).sum()),
                    "ga1_outcome": g1["outcome"], "ga1_cities_lower": g1["cities_lower"], "ga1_median_skill": g1["median_skill"],
                    "m1_outcome": m1["outcome"], "m1_median_skill": m1["median_skill"], "chosen": chosen,
                    "ga3_outcome": g3["outcome"], "ga3_ratio": g3["ratio"]})
    H = F[F["pm25_hmax"] != 985]
    fl = H[(H["pm25_hmin"] == H["pm25_hmax"])]
    zero = H[(H["pm25_hmin"] == 0) & (H["pm25_hmax"] == 0)]
    floor = H[H["pm25_hmin"] <= -15]
    tf = th[(th["pm25_hmin"] == th["pm25_hmax"]) & (th["pm25_hmax"] != 985)]
    fault = F[F["pm25_hmax"] == 985]
    return {"note": NOTE, "fault_value_ug": DF.AIRNOW_FAULT_UG, "rules": out,
            "fault_days": {"total": int(len(fault)), "every_hour": int((fault["pm25_hmin"] == 985).sum()),
                           "by_station": {f"{c} ({s})": int(n) for (c, s), n in fault.groupby(["city", "station_id"]).size().items()},
                           "median_daily_mean": float(fault["pm25"].median())},
            "left_in": {"heldout_same_value_all_day": int(len(fl)),
                        "heldout_same_value_all_day_top": {f"{c} ({s})": int(n) for (c, s), n in fl.groupby(["city", "station_id"]).size().sort_values(ascending=False).head(3).items()},
                        "heldout_zero_filled": int(len(zero)), "heldout_minus15_floor": int(len(floor)),
                        "heldout_minus15_floor_by_city": {c: int(n) for c, n in floor.groupby("city").size().items()},
                        "thai_same_value_all_day": int(len(tf))},
            "sources": [
                {"text": "Met One Instruments, BAM 1020 Particulate Monitor Operation Manual, BAM 1020-9805 Rev C, pp. 50 and 78: "
                         "with the default range and offset the largest value reported is 985 µg/m³, and any error that prevents a "
                         "valid hourly measurement stores the full-scale value to mark the hour invalid."},
                {"text": "Washington State Department of Ecology, Met One BAM 1020 Operating Procedure, Publication 17-02-005 "
                         "(2024), section 6.2.3: the monitor records the full-scale value (985 µg/m³) whenever it detects an error, "
                         "and such values are flagged invalid.",
                 "url": "https://apps.ecology.wa.gov/publications/SummaryPages/1702005.html"}]}


# ── Vientiane's nearness, and the cities resampled ──────────────────────────────────────────
def hav(a, b, c, d):
    a, b, c, d = map(np.radians, (a, b, c, d))
    return 6371.0088 * 2 * np.arcsin(np.sqrt(np.sin((c - a) / 2) ** 2 + np.cos(a) * np.cos(c) * np.sin((d - b) / 2) ** 2))


def vientiane(h: pd.DataFrame, rows: list, df: pd.DataFrame) -> dict:
    import checks as C
    st = pd.read_parquet(D / "stations.parquet")
    tr = T.thai_pm25(df)
    ts = st[st["station_id"].isin(set(tr["station_id"]))][["station_id", "lat", "lon", "city", "gcf_cell"]]
    near = []
    for c in config.HOLDOUT_CITIES:
        ids = set(h.loc[h["city"] == c, "station_id"])
        hs = st[st["station_id"].isin(ids)]
        best = None
        for r in hs.itertuples():
            dk = hav(r.lat, r.lon, ts["lat"].to_numpy(), ts["lon"].to_numpy())
            j = int(np.argmin(dk))
            if best is None or dk[j] < best[0]:
                best = (float(dk[j]), ts["city"].iloc[j])
        near.append({"city": c, "km": best[0], "thai_unit": best[1]})
    vt = df[(df["city"] == "Vientiane")][["station_id", "date", "gcf_cell"]]
    vt = vt.merge(h[h["city"] == "Vientiane"][["station_id", "date"]], on=["station_id", "date"])
    same = vt.merge(tr[["gcf_cell", "date"]].drop_duplicates(), on=["gcf_cell", "date"], how="inner")
    r7 = [r for r in rows if r["city"] != "Vientiane"]
    return {"note": NOTE, "nearest_thai_monitor": sorted(near, key=lambda z: z["km"]),
            "vientiane_same_cell_share": len(same) / len(vt) if len(vt) else None,
            "without_vientiane": {"cities": len(r7), "m2_lower": sum(r["rmse_m2"] < r["rmse_m0"] for r in r7),
                                  "m2_median_skill": float(np.median([r["skill_m2"] for r in r7])),
                                  "m1_lower": sum(r["rmse_m1"] < r["rmse_m0"] for r in r7),
                                  "m1_median_skill": float(np.median([r["skill_m1"] for r in r7]))}}


def city_bootstrap(rows: list) -> dict:
    rng = np.random.default_rng(config.SEED)
    out = {"note": NOTE, "reps": 10000, "level": 0.95}
    for m in ("m2", "m1"):
        s = np.array([r[f"skill_{m}"] for r in rows])
        b = np.array([np.median(s[rng.integers(0, len(s), len(s))]) for _ in range(out["reps"])])
        loo = [float(np.median(np.delete(s, i))) for i in range(len(s))]
        out[m] = {"lo": float(np.percentile(b, 2.5)), "hi": float(np.percentile(b, 97.5)),
                  "p_below_agree_mark": float(np.mean(b < 0.15)), "leave_one_out_min": min(loo), "leave_one_out_max": max(loo)}
    return out


# ── the dashboard's monitor per city ─────────────────────────────────────────────────────────
def panels(df: pd.DataFrame, h_all: pd.DataFrame) -> dict:
    fitrec = json.loads((M / "fit.json").read_text())
    beta = np.array(fitrec["m1"]["beta"])
    win = fitrec["estimates"]["window"]
    w0, w1 = pd.Timestamp(win["first"]), pd.Timestamp(win["last"])
    st = pd.read_parquet(D / "stations.parquet")
    valid = df[df["grade"].eq("reference") & T.valid_pm(df)][["station_id", "date", "pm25", "city"]]
    last = valid.groupby("station_id")["date"].max()
    pts, info = [], []
    for c in config.HOLDOUT_CITIES:
        ids = sorted(set(valid.loc[valid["city"] == c, "station_id"]))
        inwin = valid[valid["station_id"].isin(ids) & (valid["date"] >= w0) & (valid["date"] <= w1)].groupby("station_id").size()
        total = h_all[h_all["city"] == c].groupby("station_id").size()
        if len(inwin):
            sid = sorted(inwin.index, key=lambda s: (-inwin[s], -total.get(s, 0), s))[0]
            why = "most valid days in the window"
        else:
            sid = sorted(total.index, key=lambda s: (-total[s], s))[0]
            why = "no monitor in the city has a valid day in the window; the one with the most scored days"
        s = st[st["station_id"] == sid].iloc[0]
        pts.append({"point": sid, "city": c, "country": s["country"], "lat": float(s["lat"]), "lon": float(s["lon"]),
                    "utc_offset_h": float(s["utc_offset_h"]), "gcf_cell": s["gcf_cell"], "station_id": sid, "name": s["name"],
                    "network": s["network"], "monitor": True})
        info.append({"city": c, "station_id": sid, "why": why, "valid_days_in_window": int(inwin.get(sid, 0)),
                     "last_valid": last.get(sid).date().isoformat() if sid in last.index else None,
                     "city_last_valid": valid.loc[valid["city"] == c, "date"].max().date().isoformat()})
    est, _ = T.estimate_rows(pd.DataFrame(pts))
    A, ok = T.m1_design(est)
    est["m1"] = np.where(ok, np.expm1(A @ beta), np.nan)
    est = est.merge(valid[["station_id", "date", "pm25"]].rename(columns={"station_id": "point"}), on=["point", "date"], how="left")
    days = {p["point"]: [{"date": d.date().isoformat(), "est": (None if not np.isfinite(e) else round(float(e), 2)),
                          "ground": (None if not np.isfinite(g) else round(float(g), 2)), "gcf_version": v}
                         for d, e, g, v in zip(x["date"], x["m1"], x["pm25"], x["gcf_version"])]
            for p in pts for x in [est[est["point"] == p["point"]].sort_values("date")]}
    pp = pd.read_parquet(M / "estimates.parquet")
    pp = pp[pp["point"] == DF.POINT_ID]
    for p, x in pp.groupby("point"):
        days[p] = [{"date": d.date().isoformat(), "est": round(float(e), 2) if np.isfinite(e) else None, "ground": None,
                    "gcf_version": v} for d, e, v in zip(x["date"], x["m1"], x["gcf_version"])]
    return {"note": NOTE, "window": win, "points": pts, "info": info, "days": days,
            "estimate_note": "the simple correction (M1) with its saved coefficients at each monitor; the same formula the "
                             "dashboard's registered estimates use"}


# ── provenance, timing, fires ────────────────────────────────────────────────────────────────
def provenance(df: pd.DataFrame, h: pd.DataFrame) -> dict:
    locs = {}
    for f in sorted((config.RAW_DIR / "openaq" / "locations").glob("page_*.json.gz")):
        for x in json.load(gzip.open(f, "rt"))["results"]:
            locs[x["id"]] = x
    st = pd.read_parquet(D / "stations.parquet")
    tr = T.thai_pm25(df)
    used = pd.concat([tr[["station_id"]].assign(role="training"), h[["station_id"]].assign(role="held_out")])
    rows = []
    for r in st.itertuples():
        ids = [int(str(m).lstrip("L")) for m in (r.member_locations if len(r.member_locations) else [r.location_id])]
        lic = sorted({l.get("name") for i in ids for l in (locs.get(i, {}).get("licenses") or []) if l.get("name")})
        agency = AIRNOW_AGENCY.get(r.station_id, EMBASSY) if r.provider == "AirNow" else PROVIDER_AGENCY.get(r.provider, "not recorded")
        rows.append({"station_id": r.station_id, "provider": r.provider, "agency": agency, "licence": "; ".join(lic) or "none recorded",
                     "grade": r.grade, "country": r.country, "city": r.city,
                     "location_ids": [f"L{i}" for i in ids]})
    t = pd.DataFrame(rows)
    u = used.merge(t, on="station_id")
    summary = (u.groupby(["agency", "licence", "role"]).size().unstack(fill_value=0).reset_index()
               .rename(columns={"training": "training_days", "held_out": "held_out_days"}))
    n_st = u.groupby(["agency", "licence"])["station_id"].nunique().rename("stations").reset_index()
    summary = summary.merge(n_st, on=["agency", "licence"])
    return {"note": NOTE, "stations": {r["station_id"]: {k: r[k] for k in ("provider", "agency", "licence", "location_ids")} for r in rows},
            "used": summary.to_dict(orient="records"),
            "single_monitor_cities": sorted(c for c, x in h.groupby("city") if x["station_id"].nunique() == 1)}


def timing() -> dict:
    fz = json.loads((D / "freeze.json").read_text())
    return {"note": NOTE, "commits": {k: {"commit": v, "time": git_time(v)} for k, v in COMMITS.items()},
            "fingerprints": [{"frozen": z["frozen"], "digest": z["digest"]} for z in fz]}


def firms_probe() -> dict:
    cache = D / "after_results_firms_probe.json"
    if cache.exists():
        return json.loads(cache.read_text())
    import fires
    box = (97.0, 15.0, 101.0, 19.0)
    av = pd.read_csv(io.StringIO(util.get(f"{config.FIRMS_BASE}/data_availability/csv/{fires.key()}/ALL").text))
    res = []
    for src in ("VIIRS_SNPP_SP", "VIIRS_SNPP_NRT", "VIIRS_NOAA20_SP", "VIIRS_NOAA20_NRT", "VIIRS_NOAA21_NRT"):
        for d in ("2026-05-05", "2026-05-15"):
            t = util.get(f"{config.FIRMS_BASE}/area/csv/{fires.key()}/{src}/{box[0]:g},{box[1]:g},{box[2]:g},{box[3]:g}/1/{d}",
                         timeout=300, tries=2).text
            n = max(0, len(t.strip().splitlines()) - 1) if t.startswith("latitude") else None
            res.append({"product": src, "date": d, "detections": n})
    out = {"note": NOTE, "box": box, "checked": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "results": res,
           "availability": av[av["data_id"].str.contains("VIIRS")].to_dict(orient="records")}
    util.write_json(cache, out)
    return out


def main() -> None:
    fz = json.loads((D / "freeze.json").read_text())[-1]
    fitrec = json.loads((M / "fit.json").read_text())
    checks = {g["id"]: json.loads((D / f"check_{g['id']}.json").read_text()) for g in config.GATES}
    digests = {fitrec["freeze_digest"], *(c["freeze_digest"] for c in checks.values())}
    if digests != {fz["digest"]}:
        raise SystemExit("the published records are not all from the latest fingerprint; nothing written")
    t0 = time.time()
    df = T.load()
    h_all = pd.read_parquet(M / "heldout.parquet")
    h = h_all[h_all["m1_ok"] & h_all["m0"].notna() & h_all["m2"].notna()].reset_index(drop=True)
    import checks as C
    rows = C.city_table(h)
    rec = {"note": NOTE, "freeze_read": fz["digest"], "computed": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
           "high_days": high_days(h), "before_training": before_training(h), "version_switch": version_switch(df),
           "level": level(h), "vientiane": vientiane(h, rows, df), "city_bootstrap": city_bootstrap(rows),
           "panels": panels(df, h_all), "provenance": provenance(df, h), "timing": timing(), "firms_probe": firms_probe()}
    del df
    rec["cleaning"] = cleaning()
    util.write_json(OUT, rec)
    hd = rec["high_days"]["pooled"]
    print(f"  wrote {OUT.name} in {time.time() - t0:.0f} s: M1 CSI {hd['m1']['csi']:.3f} (hit rate {hd['m1']['hit_rate']:.2f}), "
          f"M0 {hd['m0']['csi']:.3f}; version switch M1 {rec['version_switch']['ratio']:.3f}; "
          f"before training M1 {rec['before_training']['median_drop_m1']:+.3f}")


if __name__ == "__main__":
    main()
