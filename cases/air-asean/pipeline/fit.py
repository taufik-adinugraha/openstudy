"""Phase B · fit the registered ladder once and write every prediction the checks read.

  M0  GEOS-CF raw (gcf_pm25)
  M1  weighted least squares of log1p(pm25) on config.M1_TERMS, estimate expm1(fit)
  M2  LightGBM on log1p(pm25) with config.M2_FEATURES and config.M2_PARAMS; n_estimators = the median
      best iteration over the ten Thai folds (early stopping, patience 100, at most 3000)
  80% range  LightGBM quantile models at 0.10 and 0.90, conformalised on the Thai out-of-fold scores
  unlike-training score  mean distance to the 20 nearest Thai training rows (standardised non-date features)
  NO2 (G-A10)  the same LightGBM on log1p(no2_ppb), out of fold over the ten Thai folds

Nothing outside Thailand is used to fit, tune or choose anything: held-out rows are only predicted,
by models fitted on every Thai row. The open points are decided in definitions.py (D1-D27).

Real runs refuse to start unless the code and inputs match the latest freeze (data/freeze.json) and
write its digest into data/model/fit.json. `--synthetic` runs the same code on table.synthetic() and
writes to data/dev/model/, which validate.py never reads.
"""

from __future__ import annotations

import argparse
import json
import math
import time

import numpy as np
import pandas as pd

import config
import definitions as DF
import table as T
import util
from util import log

config.require_gates()


def wls(A: np.ndarray, y: np.ndarray, w: np.ndarray) -> np.ndarray:
    sw = np.sqrt(w)
    return np.linalg.lstsq(A * sw[:, None], y * sw, rcond=None)[0]


def train(params: dict, Xtr, ytr, wtr, rounds: int, Xva=None, yva=None, wva=None):
    import lightgbm as lgb
    dtr = lgb.Dataset(Xtr, label=ytr, weight=wtr, feature_name=T.FEATURES, free_raw_data=True)
    if Xva is None:
        return lgb.train(params, dtr, num_boost_round=rounds)
    dva = lgb.Dataset(Xva, label=yva, weight=wva, reference=dtr)
    return lgb.train(params, dtr, num_boost_round=rounds, valid_sets=[dva],
                     callbacks=[lgb.early_stopping(config.EARLY_STOP["patience"], first_metric_only=True, verbose=False)])


def n_estimators(params: dict, t: pd.DataFrame, rounds: int, tag: str) -> tuple[int, list[int]]:
    """D3/D5: best iteration per fold with the left-out fold as validation; the median, rounded half up."""
    Xa, ya, wa, fo = T.X(t), t["y"].to_numpy(), t["w"].to_numpy(), t["fold"].to_numpy()
    best = []
    for f in range(config.THAI_FOLDS):
        tr, va = fo != f, fo == f
        t0 = time.time()
        b = train(params, Xa[tr], ya[tr], wa[tr], rounds, Xa[va], ya[va], wa[va])
        best.append(int(b.best_iteration))
        log(f"  {tag} fold {f}: best iteration {b.best_iteration} ({time.time() - t0:.0f} s)")
        del b
    return int(math.floor(float(np.median(best)) + 0.5)), best


def oof(params: dict, t: pd.DataFrame, rounds: int, keep: bool = False):
    """D4: each fold predicted by a model refitted on the other nine with the fixed number of trees."""
    Xa, ya, wa, fo = T.X(t), t["y"].to_numpy(), t["w"].to_numpy(), t["fold"].to_numpy()
    pred = np.full(len(t), np.nan)
    models = []
    for f in range(config.THAI_FOLDS):
        tr, va = fo != f, fo == f
        b = train(params, Xa[tr], ya[tr], wa[tr], rounds)
        pred[va] = b.predict(Xa[va], num_threads=config.M2_PARAMS["num_threads"])
        models.append(b if keep else None)
        if not keep:
            del b
    return pred, models


def standardise(ref: pd.DataFrame):
    x = ref[T.NONDATE].to_numpy(dtype="float64")
    mu = np.nanmean(x, axis=0)
    sd = np.nanstd(x, axis=0)
    sd[~np.isfinite(sd) | (sd == 0)] = 1.0

    def z(df: pd.DataFrame) -> np.ndarray:
        a = (df[T.NONDATE].to_numpy(dtype="float64") - mu) / sd
        a[~np.isfinite(a)] = 0.0
        return a.astype("float32")
    return z, mu, sd


def knn_score(Zref: np.ndarray, Zq: np.ndarray) -> np.ndarray:
    from sklearn.neighbors import NearestNeighbors
    if len(Zq) == 0:
        return np.array([])
    nn = NearestNeighbors(n_neighbors=config.OOD["k"], algorithm="brute", n_jobs=config.M2_PARAMS["num_threads"])
    nn.fit(Zref)
    d, _ = nn.kneighbors(Zq)
    return d.mean(axis=1)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--synthetic", action="store_true")
    a = ap.parse_args()
    import sklearn
    sklearn.set_config(working_memory=DF.KNN_WORKING_MEMORY_MB)
    if a.synthetic:
        run = {"digest": "synthetic", "frozen": None}
        out = config.DATA_DIR / "dev" / "model"
    else:
        from freeze import require_freeze
        run = require_freeze()
        out = config.DATA_DIR / "model"
    out.mkdir(parents=True, exist_ok=True)
    t_start = time.time()
    timings: dict = {}
    rec: dict = {"freeze_digest": run["digest"], "frozen": run["frozen"], "synthetic": a.synthetic,
                 "started": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
                 "features": T.FEATURES, "params": config.M2_PARAMS, "early_stop": config.EARLY_STOP}

    df = T.load(a.synthetic)
    st = T.stations(a.synthetic)
    tr, ho, t2 = T.thai_pm25(df), T.heldout_pm25(df), T.thai_no2(df)
    rec["rows"] = {"thai_pm25": len(tr), "heldout_pm25": len(ho), "thai_no2": len(t2),
                   "thai_units": int(tr["unit"].nunique()), "thai_units_no2": int(t2["unit"].nunique()),
                   "heldout_by_city": {c: int(n) for c, n in ho["city"].value_counts().sort_index().items()},
                   "folds": {int(f): sorted(tr.loc[tr["fold"] == f, "unit"].unique().tolist()) for f in range(config.THAI_FOLDS)}}
    log(f"rows: Thai {len(tr):,} in {rec['rows']['thai_units']} units; held-out {len(ho):,}; NO2 {len(t2):,}")

    # ── M0 and M1 ─────────────────────────────────────────────────────────────────────────────
    A_tr, ok_tr = T.m1_design(tr)
    beta = wls(A_tr[ok_tr], tr["y"].to_numpy()[ok_tr], tr["w"].to_numpy()[ok_tr])
    m1_oof = np.full(len(tr), np.nan)
    fo = tr["fold"].to_numpy()
    for f in range(config.THAI_FOLDS):
        fit = ok_tr & (fo != f)
        b_f = wls(A_tr[fit], tr["y"].to_numpy()[fit], tr["w"].to_numpy()[fit])
        sel = ok_tr & (fo == f)
        m1_oof[sel] = np.expm1(A_tr[sel] @ b_f)
    A_ho, ok_ho = T.m1_design(ho)
    ho["m0"] = ho["gcf_pm25"].astype(float)
    ho["m1"] = np.where(ok_ho, np.expm1(A_ho @ beta), np.nan)
    ho["m1_ok"] = ok_ho
    rec["m1"] = {"terms": ["intercept", *config.M1_TERMS], "beta": beta.tolist(),
                 "thai_rows_used": int(ok_tr.sum()), "thai_rows_without_terms": int((~ok_tr).sum()),
                 "heldout_rows_without_terms": int((~ok_ho).sum())}

    # ── M2 ────────────────────────────────────────────────────────────────────────────────────
    t0 = time.time()
    n_est, best = n_estimators(config.M2_PARAMS, tr, config.EARLY_STOP["max_rounds"], "M2")
    timings["m2_early_stopping_s"] = round(time.time() - t0)
    log(f"M2 n_estimators = {n_est} (best iterations {best})")
    t0 = time.time()
    m2_oof_log, fold_models = oof(config.M2_PARAMS, tr, n_est, keep=True)
    timings["m2_oof_s"] = round(time.time() - t0)
    t0 = time.time()
    m2_all = train(config.M2_PARAMS, T.X(tr), tr["y"].to_numpy(), tr["w"].to_numpy(), n_est)
    timings["m2_final_s"] = round(time.time() - t0)
    nt = config.M2_PARAMS["num_threads"]
    ho["m2_log"] = m2_all.predict(T.X(ho), num_threads=nt) if len(ho) else []
    ho["m2"] = np.expm1(ho["m2_log"])
    gain = m2_all.feature_importance("gain")
    rec["m2"] = {"n_estimators": n_est, "best_iterations": best,
                 "gain_share": {k: float(v) for k, v in sorted(zip(T.FEATURES, gain / gain.sum()), key=lambda z: -z[1])}}
    m2_all.save_model(str(out / "m2_final.txt"))

    # ── the 80% range ────────────────────────────────────────────────────────────────────────
    t0 = time.time()
    qpar = {q: {**config.M2_PARAMS, "objective": "quantile", "alpha": q} for q in (0.10, 0.90)}
    lo_oof, _ = oof(qpar[0.10], tr, n_est)
    hi_oof, _ = oof(qpar[0.90], tr, n_est)
    y = tr["y"].to_numpy()
    s = np.maximum(lo_oof - y, y - hi_oof)
    n = len(s)
    k = min(n, math.ceil((n + 1) * 0.8))
    adj = float(np.sort(s)[k - 1])
    q_lo = train(qpar[0.10], T.X(tr), y, tr["w"].to_numpy(), n_est)
    q_hi = train(qpar[0.90], T.X(tr), y, tr["w"].to_numpy(), n_est)
    q_lo.save_model(str(out / "q10_final.txt"))
    q_hi.save_model(str(out / "q90_final.txt"))
    timings["range_s"] = round(time.time() - t0)
    if len(ho):
        lo, hi = q_lo.predict(T.X(ho), num_threads=nt), q_hi.predict(T.X(ho), num_threads=nt)
        ho["lo_log"], ho["hi_log"] = lo - adj, hi + adj
        ho["lo"], ho["hi"] = np.expm1(ho["lo_log"]), np.expm1(ho["hi_log"])
    rec["range"] = {"adjustment_log1p": adj, "n_scores": n, "rank_used": k,
                    "thai_oof_coverage_after_adjustment": float(np.mean((y >= lo_oof - adj) & (y <= hi_oof + adj))),
                    "thai_oof_coverage_before_adjustment": float(np.mean((y >= lo_oof) & (y <= hi_oof))),
                    "crossed_quantiles_heldout": int((ho["lo_log"] > ho["hi_log"]).sum()) if len(ho) else 0}

    # ── G-A7: the same Thai rows with v1 and with v2 inputs, each through its own fold model ─
    ov = tr[(tr["date"] >= config.V1V2_OVERLAP[0]) & (tr["date"] <= config.V1V2_OVERLAP[1])
            & tr["gcf_pm25_v1"].notna() & tr["gcf_pm25_v2"].notna()].copy()
    if a.synthetic:
        v2 = T.synthetic_v2(ov)
    else:
        v2 = pd.read_parquet(config.DATA_DIR / "geoscf_days.parquet")
        v2 = v2[(v2["version"] == "v2") & (v2["date"] >= config.V1V2_OVERLAP[0]) & (v2["date"] <= config.V1V2_OVERLAP[1])]
        v2 = v2[["gcf_cell", "utc_offset_h", "date"] + [c for c in T.GCF_FEATURES if c in v2.columns]]
    v2 = v2.rename(columns={c: f"{c}__v2" for c in T.GCF_FEATURES})
    ov = ov.merge(v2, on=["gcf_cell", "utc_offset_h", "date"], how="inner")
    ov_v2 = ov.copy()
    for c in T.GCF_FEATURES:
        ov_v2[c] = ov[f"{c}__v2"] if f"{c}__v2" in ov else np.nan
    ov["m2_v1"], ov["m2_v2"] = np.nan, np.nan
    for f in range(config.THAI_FOLDS):
        sel = (ov["fold"] == f).to_numpy()
        if sel.any():
            ov.loc[sel, "m2_v1"] = np.expm1(fold_models[f].predict(T.X(ov[sel]), num_threads=nt))
            ov.loc[sel, "m2_v2"] = np.expm1(fold_models[f].predict(T.X(ov_v2[sel]), num_threads=nt))
    rec["v1v2"] = {"rows": int(len(ov)), "stations": int(ov["station_id"].nunique()) if len(ov) else 0}
    del fold_models

    # ── G-A10: NO2 inside Thailand ────────────────────────────────────────────────────────────
    t0 = time.time()
    n2, best2 = n_estimators(config.M2_PARAMS, t2, config.EARLY_STOP["max_rounds"], "NO2")
    no2_oof, _ = oof(config.M2_PARAMS, t2, n2)
    timings["no2_s"] = round(time.time() - t0)
    rec["no2"] = {"n_estimators": n2, "best_iterations": best2}

    # ── unlike-training score and the dashboard flag ─────────────────────────────────────────
    t0 = time.time()
    z, mu, sd = standardise(tr)
    rng = np.random.default_rng(config.SEED)
    if len(tr) > config.OOD["reference_rows"]:
        ref_idx = np.sort(rng.choice(len(tr), config.OOD["reference_rows"], replace=False))
    else:
        ref_idx = np.arange(len(tr))
    Zref = z(tr.iloc[ref_idx])
    ref_fold = tr["fold"].to_numpy()[ref_idx]
    ho["ood"] = knn_score(Zref, z(ho)) if len(ho) else []
    samp = np.sort(rng.choice(len(tr), min(DF.FLAG_SAMPLE, len(tr)), replace=False))
    sc = np.full(len(samp), np.nan)
    sf = tr["fold"].to_numpy()[samp]
    Zs = z(tr.iloc[samp])
    for f in range(config.THAI_FOLDS):
        sel = sf == f
        if sel.any():
            sc[sel] = knn_score(Zref[ref_fold != f], Zs[sel])
    thr = float(np.percentile(sc, DF.FLAG_PERCENTILE))
    timings["knn_s"] = round(time.time() - t0)
    rec["unlike"] = {"reference_rows": int(len(ref_idx)), "k": config.OOD["k"], "flag_threshold": thr,
                     "flag_percentile": DF.FLAG_PERCENTILE, "flag_sample": int(len(samp)),
                     "thai_oof_score_quantiles": {str(q): float(np.percentile(sc, q)) for q in (5, 25, 50, 75, 95)}}

    # ── estimates for the dashboard (decide no check) ────────────────────────────────────────
    pts = T.estimate_points(df, ho, st)
    est, win = T.estimate_rows(pts, a.synthetic)
    A_e, ok_e = T.m1_design(est)
    est["m0"] = est["gcf_pm25"].astype(float)
    est["m1"] = np.where(ok_e, np.expm1(A_e @ beta), np.nan)
    has = est["gcf_pm25"].notna().to_numpy()
    for c in ("m2", "lo", "hi", "ood"):
        est[c] = np.nan
    if has.any():
        Xe = T.X(est[has])
        est.loc[has, "m2"] = np.expm1(m2_all.predict(Xe, num_threads=nt))
        est.loc[has, "lo"] = np.expm1(q_lo.predict(Xe, num_threads=nt) - adj)
        est.loc[has, "hi"] = np.expm1(q_hi.predict(Xe, num_threads=nt) + adj)
        est.loc[has, "ood"] = knn_score(Zref, z(est[has]))
    est["flag"] = est["ood"] > thr
    rec["estimates"] = {"window": win, "points": pts.to_dict(orient="records"), "rows": int(len(est)),
                        "rows_with_gcf": int(has.sum())}

    # ── write ────────────────────────────────────────────────────────────────────────────────
    tr_out = tr[["station_id", "date", "unit", "fold", "pm25", "gcf_pm25", "gcf_version"]].copy()
    tr_out["m0"] = tr["gcf_pm25"].astype(float)
    tr_out["m1"] = m1_oof
    tr_out["m2_log"], tr_out["m2"] = m2_oof_log, np.expm1(m2_oof_log)
    tr_out["lo"], tr_out["hi"] = np.expm1(lo_oof - adj), np.expm1(hi_oof + adj)
    tr_out.to_parquet(out / "thai_oof.parquet", index=False)
    keep = ["station_id", "date", "city", "network", "pm25", "gcf_version", "month", "year", "m0", "m1", "m1_ok",
            "m2", "m2_log", "lo", "hi", "lo_log", "hi_log", "ood"]
    ho[[c for c in keep if c in ho]].to_parquet(out / "heldout.parquet", index=False)
    ov[["station_id", "date", "unit", "fold", "pm25", "gcf_pm25_v1", "gcf_pm25_v2", "m2_v1", "m2_v2"]].to_parquet(
        out / "v1v2.parquet", index=False)
    n2o = t2[["station_id", "date", "unit", "fold", "no2_ppb", "gcf_no2"]].copy()
    n2o["m0"], n2o["m2"] = n2o["gcf_no2"].astype(float), np.expm1(no2_oof)
    n2o.to_parquet(out / "no2_oof.parquet", index=False)
    est_keep = ["point", "city", "country", "date", "gcf_version", "fire_outage", "m0", "m1", "m2", "lo", "hi",
                "ood", "flag"]
    est[est_keep].to_parquet(out / "estimates.parquet", index=False)
    timings["total_s"] = round(time.time() - t_start)
    rec.update(timings=timings, computed=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
               standardise={"mean": dict(zip(T.NONDATE, mu.tolist())), "sd": dict(zip(T.NONDATE, sd.tolist()))},
               decisions=[d["id"] for d in DF.DECISIONS])
    util.write_json(out / "fit.json", rec)
    log(f"done in {timings['total_s']} s: M2 {n_est} trees, adjustment {adj:+.4f}, flag threshold {thr:.3f}")


if __name__ == "__main__":
    main()
