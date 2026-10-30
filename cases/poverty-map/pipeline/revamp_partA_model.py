"""Part A: provinces a model has never seen (spec: Question 8, Part A; checks Q8-S1 to Q8-S5, disclosed Q8-S6 to
Q8-S9 and the industrial-light list). Runs on the research VM after revamp_partA_features.py.

    python3 -I pipeline/revamp_partA_model.py industrial YEAR     # the 20 brightest-per-person regencies, listed
                                                                  # before any prediction is read
    python3 -I pipeline/revamp_partA_model.py run YEAR            # every set, every check, the frozen model

YEAR is the feature year (2025 for the March 2026 target; 2024 under the fallback). The target table
(data/revamp/inputs/target/regency_p0_<target year>.csv, made on the laptop, which holds the BPS key) carries BPS
regency P0 for the latest March, all 514 regencies.

Fixed by the spec: 38 folds, one per current province, a held-out province contributes nothing to training; the old
case's LightGBM settings (600 rounds, learning rate 0.03, 15 leaves, at least 10 rows per leaf, bagging fraction 0.8
every round, feature fraction 0.8), untuned; seed 20261030 for every random step; deterministic=True,
force_row_wise=True, num_threads=4; missing values left to LightGBM; scored before any calibration; no coordinates,
no province identifiers, no province-level variable in any set; random 10-fold and 200 km block scores as the old
case computed them (folds by regency code from the seeded generator; equal-area centroids, floor(x / 200 km)).
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import revamp_common as rc  # noqa: E402
import revamp_rules as rr  # noqa: E402
from revamp_partA_features import (AEF_COLS, F0_COLS, F1_COLS, F3_COLS, VM)  # noqa: E402

LGBM = {"objective": "regression", "learning_rate": 0.03, "num_leaves": 15, "min_data_in_leaf": 10,
        "bagging_fraction": 0.8, "bagging_freq": 1, "feature_fraction": 0.8, "seed": rc.SEED,
        "bagging_seed": rc.SEED, "feature_fraction_seed": rc.SEED, "data_random_seed": rc.SEED,
        "deterministic": True, "force_row_wise": True, "num_threads": rc.LGBM_THREADS, "verbose": -1}
ROUNDS = 600
BLOCK_M = 200_000.0
RANDOM_FOLDS = 10
SETS = {"F0": F0_COLS, "F1": F1_COLS, "F2": AEF_COLS, "F3": F3_COLS, "F4": F0_COLS + F3_COLS,
        "F0_with_is_java": F0_COLS + ["is_java"]}
JAVA = {"31", "32", "33", "34", "35", "36"}
OUT = VM / "partA"


def fit(X, y):
    import lightgbm as lgb
    return lgb.train(dict(LGBM), lgb.Dataset(X, label=y, free_raw_data=False), num_boost_round=ROUNDS)


def cv_predict(df, cols: list[str], fold, y) -> np.ndarray:
    out = np.full(len(df), np.nan)
    for f in sorted(set(fold)):
        te = np.asarray(fold) == f
        tr = ~te
        m = fit(df.loc[tr, cols], y[tr])
        out[te] = m.predict(df.loc[te, cols])
    return out


def random_folds(codes) -> np.ndarray:
    """The old case's random 10-fold: codes sorted, fold drawn per code from the seeded generator."""
    rng = np.random.default_rng(rc.SEED)
    uc = np.sort(np.unique(codes))
    f = dict(zip(uc, rng.integers(0, RANDOM_FOLDS, len(uc))))
    return np.array([f[c] for c in codes])


def block_folds(x_m, y_m) -> np.ndarray:
    bx = np.floor(np.asarray(x_m) / BLOCK_M).astype(int)
    by = np.floor(np.asarray(y_m) / BLOCK_M).astype(int)
    return np.array([f"{a}_{b}" for a, b in zip(bx, by)])


def measures(y, p, prov, codes) -> dict:
    s = rr.skill(y, p)
    s.update(rr.within_province(y, p, prov, rc.Q8_S["min_prov_within"], rc.Q8_S["min_prov_median"]))
    s["offset_share"] = rr.offset_share(y, p, prov)
    s["recall_poorest_fifth"] = rr.recall_poorest(y, p, codes=codes)      # ties by BPS code (Amendment 1, item 7)
    return s


def boundary_tie(y, p, n=rc.Q8_S["recall_n"]) -> bool:
    """True if a tie straddles the n-th place in either ranking; reported beside Q8-S5 (Amendment 1, item 7 breaks
    such ties by BPS code, ascending, as in Q3-1)."""
    ys, ps = np.sort(np.asarray(y))[::-1], np.sort(np.asarray(p))[::-1]
    return bool(ys[n - 1] == ys[n] or ps[n - 1] == ps[n])


def load(year: int):
    import pandas as pd
    feats = pd.read_parquet(VM / f"features_{year}.parquet")
    target_year = year + 1
    t = pd.read_csv(rc.INPUTS / "target" / f"regency_p0_{target_year}.csv", dtype={"code": str})
    df = feats.merge(t[["code", "p0"]], on="code", how="inner").sort_values("code").reset_index(drop=True)
    df["prov"] = df["code"].str[:2]
    df["is_kota"] = df["code"].str[2:].astype(int).ge(71).astype(int)
    df["is_java"] = df["prov"].isin(JAVA).astype(int)
    return df, target_year


def industrial(year: int) -> None:
    """Before any prediction is read: the 20 regencies with the highest Black Marble total radiance per person in the
    feature year (F3's own input)."""
    import pandas as pd
    f = pd.read_parquet(VM / f"features_{year}.parquet")
    top = f.sort_values(["bm_rad_pp", "code"], ascending=[False, True]).head(20)
    out = rc.CHECKS / "Q8-industrial-light.json"
    if out.exists():
        rc.log("  industrial-light list already frozen; not rewritten")
        return
    rc.write_json(out, {"id": "Q8-industrial-light", "listed_utc": rc.utc_now(), "feature_year": year,
                        "rule": "the 20 regencies with the highest Black Marble total radiance per person in the "
                                "feature year (F3's own input), listed before any prediction is read",
                        "regencies": top[["code", "bm_rad_pp"]].to_dict("records"), "predictions_read": False,
                        "spec": rc.SPEC})
    rc.log("  industrial-light list frozen")


def aoa(train_X, train_fold, test_X, weights) -> tuple[np.ndarray, float, np.ndarray]:
    """Meyer & Pebesma's area of applicability: predictors standardised by the training rows and weighted by the
    model's variable importance; DI = distance to the nearest training row / mean distance between training rows;
    the threshold is the upper whisker (Q3 + 1.5 IQR, largest value inside it) of the training DI, each training
    row measured against rows of other folds (CAST's default). Missing values sit at the training mean."""
    from scipy.spatial.distance import cdist
    mu = np.nanmean(train_X, axis=0)
    sd = np.nanstd(train_X, axis=0)
    sd[sd == 0] = 1.0
    w = np.asarray(weights, "float64")
    w = w / w.sum() if w.sum() > 0 else np.ones_like(w) / len(w)

    def z(X):
        Z = (np.asarray(X, "float64") - mu) / sd
        Z[~np.isfinite(Z)] = 0.0
        return Z * w

    zt, zs = z(train_X), z(test_X)
    dtt = cdist(zt, zt)
    mean_d = dtt[np.triu_indices(len(zt), 1)].mean()
    tf = np.asarray(train_fold)
    train_di = np.array([dtt[i][tf != tf[i]].min() for i in range(len(zt))]) / mean_d
    q1, q3 = np.percentile(train_di, [25, 75])
    lim = q3 + 1.5 * (q3 - q1)
    thr = float(train_di[train_di <= lim].max())
    test_di = cdist(zs, zt).min(axis=1) / mean_d
    return test_di, thr, test_di > thr


def run(year: int) -> None:
    import pandas as pd
    if not (rc.CHECKS / "Q8-industrial-light.json").exists():
        raise SystemExit("run 'industrial' first: the list is frozen before any prediction is read")
    df, target_year = load(year)
    y = df["p0"].to_numpy("float64")
    prov = df["prov"].to_numpy()
    n = len(df)
    OUT.mkdir(parents=True, exist_ok=True)
    preds = {}
    for name, cols in SETS.items():
        preds[f"{name}_lopo"] = cv_predict(df, cols, prov, y)
    rfold = random_folds(df["code"].to_numpy())
    import geopandas as gpd
    u = gpd.read_parquet(VM / "units_adm2.parquet")[["bps", "x_m", "y_m"]].rename(columns={"bps": "code"})
    df = df.merge(u, on="code", how="left")
    bfold = block_folds(df["x_m"], df["y_m"])
    for name, cols in SETS.items():
        preds[f"{name}_random"] = cv_predict(df, cols, rfold, y)
        preds[f"{name}_block"] = cv_predict(df, cols, bfold, y)
    P = pd.DataFrame({"code": df["code"], "prov": prov, "p0": y, **preds})
    P.to_parquet(OUT / f"predictions_{target_year}.parquet")
    codes = df["code"].to_numpy()
    M = {k: measures(y, v, prov, codes) for k, v in preds.items()}
    miss_f3 = float(df[F3_COLS].isna().any(axis=1).mean())
    base = {"target": f"BPS regency P0, March {target_year} (var 621)", "feature_year": year, "regencies": n,
            "folds": {"lopo": len(set(prov)), "random": RANDOM_FOLDS, "block_200km": len(set(bfold))},
            "lgbm": {**LGBM, "rounds": ROUNDS}, "versions": rc.versions(("lightgbm",)),
            "inputs": [rc.source_ref(VM / f"features_{year}.parquet"),
                       rc.source_ref(rc.INPUTS / "target" / f"regency_p0_{target_year}.csv")]}
    f3 = M["F3_lopo"]
    s1 = rr.q8_s1_outcome(f3["r2"], f3["spearman"], f3["rmse"], miss_f3)
    rc.record("Q8-S1", "Usable on provinces it has never seen (F3, LOPO)",
              "Usable: R2 >= 0.50, rho >= 0.70 and RMSE <= 4.0 points; Not usable: any one missed; undecidable if "
              "more than 5% of regencies lack an F3 feature", s1,
              value={"r2": f3["r2"], "spearman": f3["spearman"], "rmse": f3["rmse"], "r2_corr": f3["r2_corr"],
                     "missing_share": miss_f3}, **base)
    for cid, a, b, yes, no, what in (("Q8-S2", "F3", "F0", "Better than before", "Not clearly better",
                                      "Newer data beat the old stack"),
                                     ("Q8-S3", "F2", "F1", "Adds", "Adds nothing clear",
                                      "The AI embedding adds to lights and people")):
        bc = rr.province_bootstrap_delta(y, preds[f"{a}_lopo"], preds[f"{b}_lopo"], prov)
        br = rr.regency_bootstrap_delta(y, preds[f"{a}_lopo"], preds[f"{b}_lopo"])
        st = rr.q8_delta_outcome(bc["delta"], bc["ci95"][0], yes, no)
        extra = {}
        if cid == "Q8-S3" and M["F2_lopo"]["r2"] < M["F1_lopo"]["r2"]:
            extra["note"] = "R2(F2) < R2(F1): the page says so"
        rc.record(cid, what, f"dR2 = R2({a}) - R2({b}), same folds; '{yes}': dR2 >= 0.05 and the province-cluster "
                             "bootstrap interval above 0", st,
                  value={"delta_r2": bc["delta"], "province_bootstrap": bc, "regency_bootstrap_reported": br,
                         f"r2_{a}": M[f"{a}_lopo"]["r2"], f"r2_{b}": M[f"{b}_lopo"]["r2"]}, **extra, **base)
    rc.record("Q8-S4", "Ordering inside a province (F3)", "at least 0.60 regency-weighted within-province rho",
              rr.q8_s4_outcome(f3["within_rho"]),
              value={"within_rho": f3["within_rho"], "provinces": f3["provinces_rho"],
                     "median_rho_8plus": f3["median_rho"]}, **base)
    rc.record("Q8-S5", "Finding the poorest (F3 recall of the poorest fifth)", "Finds most of the poorest: "
              "recall >= 0.60; chance is 0.20; ties at the 103rd place broken by BPS code, ascending (Amendment 1, "
              "item 7)", rr.q8_s5_outcome(f3["recall_poorest_fifth"]),
              value={"recall": f3["recall_poorest_fifth"], "tie_at_103rd": boundary_tie(y, preds["F3_lopo"])},
              **base)
    # ── disclosed, no mark ───────────────────────────────────────────────────────────────────────────────────
    s6 = {k: {"random_minus_lopo_r2": M[f"{k}_random"]["r2"] - M[f"{k}_lopo"]["r2"],
              "block_200km": M[f"{k}_block"]} for k in SETS}
    rc.record("Q8-S6", "How much a random split flatters (disclosed)", "random 10-fold R2 minus LOPO R2, and the "
              "200 km block scores, every set", "Reported", value=s6, **base)
    dens = df["obt_count"] / df["area_km2"]
    fifth = pd.qcut(dens.rank(method="first"), 5, labels=False) + 1
    groups = {"java": df["prov"].isin(JAVA), "off_java": ~df["prov"].isin(JAVA), "kota": df["is_kota"] == 1,
              "kabupaten": df["is_kota"] == 0, **{f"density_fifth_{q}": fifth == q for q in range(1, 6)}}
    s7 = {}
    for k in SETS:
        s7[k] = {}
        for g, m in groups.items():
            m = m.to_numpy()
            sk = rr.skill(y[m], preds[f"{k}_lopo"][m])
            sk["label"] = "indicative" if not (sk["r2"] >= rc.Q8_S["indicative_r2"]) else ""
            s7[k][g] = sk
    rc.record("Q8-S7", "Subgroups (disclosed)", "Java/off-Java, kota/kabupaten, building-density fifths; any "
              "subgroup with R2 under 0.35 is labelled indicative", "Reported", value=s7, **base)
    s8 = change_check(df, y, prov, year, target_year)
    rc.record("Q8-S8", "F2's held-out prediction of change against official change (disclosed)",
              "longest common span; regencies whose official change is within 3 x 0.41 points reported apart",
              "Reported" if s8.get("ok") else "Not computed", value=s8, **base)
    s9 = {}
    for k, cols in SETS.items():
        out_aoa = np.zeros(n, bool)
        for f in sorted(set(prov)):
            te = prov == f
            m = fit(df.loc[~te, cols], y[~te])
            imp = m.feature_importance("gain")
            _, _, flag = aoa(df.loc[~te, cols].to_numpy("float64"), prov[~te], df.loc[te, cols].to_numpy("float64"),
                             imp)
            out_aoa[te] = flag
        err = np.abs(preds[f"{k}_lopo"] - y)
        s9[k] = {"share_outside": float(out_aoa.mean()), "n_outside": int(out_aoa.sum()),
                 "mae_outside": float(err[out_aoa].mean()) if out_aoa.any() else None,
                 "mae_inside": float(err[~out_aoa].mean()),
                 "outside_codes": df.loc[out_aoa, "code"].tolist()}
    rc.record("Q8-S9", "Outside the area of applicability (disclosed)", "Meyer and Pebesma's definition and "
              "default threshold, per LOPO fold", "Reported", value=s9, **base)
    ind = json.loads((rc.CHECKS / "Q8-industrial-light.json").read_text())
    codes = [r["code"] for r in ind["regencies"]]
    m = df["code"].isin(codes).to_numpy()
    rc.record("Q8-industrial-light-errors", "LOPO errors of the 20 brightest-per-person regencies",
              "listed before any prediction was read (Q8-industrial-light.json)", "Reported",
              value={k: {"codes": df.loc[m, "code"].tolist(), "errors": (preds[f"{k}_lopo"][m] - y[m]).tolist(),
                         "mae": float(np.abs(preds[f"{k}_lopo"][m] - y[m]).mean())} for k in SETS}, **base)
    rc.write_json(OUT / f"measures_{target_year}.json", M)
    # ── the frozen model for Part B: F3 on all 514 regencies of the latest March ─────────────────────────────
    final = fit(df[F3_COLS], y)
    final.save_model(str(OUT / "frozen_F3.txt"))
    rc.write_json(OUT / "frozen_F3.json", {"saved_utc": rc.utc_now(), "target_year": target_year,
                                           "feature_year": year, "features": F3_COLS, "lgbm": LGBM,
                                           "rounds": ROUNDS, "sha256": rc.sha256_file(OUT / "frozen_F3.txt"),
                                           "part_b_imagery_read_before": False})
    rc.log("  Part A done; frozen F3 model saved")


def change_check(df, y, prov, year: int, target_year: int) -> dict:
    """Q8-S8: F2's held-out prediction of change against official change in P0 over the longest common span
    (AlphaEarth 2017 against the feature year; official March 2018 against the latest March)."""
    import pandas as pd
    from revamp_partA_features import unit_features
    try:
        f17 = unit_features("adm2", 2017, aef_year=2017, bm_year=year, wp_year=2017)
        old = pd.read_csv(rc.INPUTS / "target" / "regency_p0_2018.csv", dtype={"code": str})
    except FileNotFoundError as e:
        return {"ok": False, "missing": str(e)}
    d = df.merge(f17[["code"] + AEF_COLS].rename(columns={c: c + "_17" for c in AEF_COLS}), on="code", how="left")
    d = d.merge(old[["code", "p0"]].rename(columns={"p0": "p0_2018"}), on="code", how="left")
    pred_now = np.full(len(d), np.nan)
    pred_then = np.full(len(d), np.nan)
    for f in sorted(set(prov)):
        te = prov == f
        m = fit(d.loc[~te, AEF_COLS], y[~te])
        pred_now[te] = m.predict(d.loc[te, AEF_COLS])
        X17 = d.loc[te, [c + "_17" for c in AEF_COLS]].to_numpy()
        pred_then[te] = m.predict(X17)
    dp = pred_now - pred_then
    do = y - d["p0_2018"].to_numpy("float64")
    ok = np.isfinite(dp) & np.isfinite(do)
    small = np.abs(do) <= rc.Q8_S["change_noise"]
    out = {"ok": True, "span": [2018, target_year], "aef_years": [2017, year], "n": int(ok.sum())}
    for name, m in (("all", ok), ("beyond_noise", ok & ~small), ("within_noise", ok & small)):
        if m.sum() > 2:
            out[name] = {"n": int(m.sum()), "pearson": float(np.corrcoef(dp[m], do[m])[0, 1]),
                         "spearman": rr.spearman(dp[m], do[m])}
    return out


if __name__ == "__main__":
    step, yr = sys.argv[1], int(sys.argv[2])
    rc.log(f"partA {step} {yr}")
    {"industrial": industrial, "run": run}[step](yr)
