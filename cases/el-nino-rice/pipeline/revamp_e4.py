"""E-4 (spec revamp-2026-10, frozen in b05377f): Java's rains over the decades.

The rule, as written in the spec:
    Java's onset anomaly in days (the case's own onset, regencies weighted as in G-K1), seasons
    1981/82-2025/26, regressed on year, NOAA's relative index (July-September) and the Dipole index
    (September-November). OLS with Newey-West standard errors (lag 1). Report the year coefficient in
    days per decade with its 95% interval. "Later over the decades": the interval is entirely above 0.
    "Earlier": entirely below 0. Otherwise: "no trend detectable beyond +/-X days a decade", where X is
    the interval's half-width. Reported, not decisive: the traditional index instead of the relative
    one; the model without the Dipole.

Readings fixed here, before the regression is first run (the spec leaves them open):
  * The onset: the case's own (onset.py, BMKG rule, paddy-weighted CHIRPS), rebuilt on the laptop
    with the case's code unchanged (revamp_rebuild_onset.py), because the archive only held an
    area-weighted build. It is used only if it reproduces G-K1's published numbers (verify()).
  * "Regencies weighted as in G-K1": mechanism.eligible() picks the regencies (Java, a distinct
    onset, >= 1,000 ha of paddy); the Java value is mechanism.java_index(), the mean weighted by
    mapped paddy area.
  * The anomaly: onset minus the regency's mean over seasons 1991/92-2020/21 (config.CLIMATE_NORMAL),
    NOT detrended. G-K1 removed a straight line per regency; here the trend is what is measured, so it
    stays in, and year sits in the model beside the two indices (the spec's own model).
  * Year: the season's start year (1981 ... 2025). Days per decade = 10 x the year coefficient.
  * NOAA's relative index: CPC RONI.ascii.txt, the JAS value of the season's start year.
  * The Dipole index: NOAA PSL's DMI from HadISST1.1 (dmi.had.long.data; Saji et al. 1999 boxes,
    10S-10N 50-70E minus 10S-0 90-110E), the mean of September, October and November of the start year.
  * The traditional index (sensitivity): CPC oni.ascii.txt (the legacy ONI, ERSSTv6), JAS.
  * Newey-West: Bartlett weights with lag 1 (weight 1/2 on the first autocovariance), no small-sample
    correction, and the 95% interval as the estimate +/- 1.959964 standard errors (the estimator's
    asymptotic normal; statsmodels' HAC default). Computed by hand and checked against statsmodels.
  * Status (the record needs one): "Later over the decades" -> pass (Q9 asks whether the rains are
    arriving later); "Earlier" -> fail; "no trend detectable beyond +/-X days a decade" -> inconclusive.

Writes data/revamp/checks/E-4.json and data/revamp/series/onset_java.csv.

    uv run --no-project --python-preference only-managed --python 3.12 --with 'numpy<2.3' \
        --with 'pandas>=2.2,<3' --with pyarrow --with statsmodels python3 -I revamp_e4.py
"""

from __future__ import annotations

import datetime as dt
import hashlib
import json
import sys
from pathlib import Path

PIPELINE = Path(__file__).resolve().parent
sys.path.insert(0, str(PIPELINE))          # -I leaves the script's folder off sys.path

import numpy as np                          # noqa: E402
import pandas as pd                         # noqa: E402

from config import CLIMATE_NORMAL, DATA, MIN_CITY_PADDY_HA   # noqa: E402
from definitions import DETREND_CENTRE      # noqa: E402
from mechanism import FIRST, LAST, anomalies, eligible, java_index, loyo, nino_by_season, spearman  # noqa: E402

REV = DATA / "revamp"
RAW = REV / "raw"
WEB = DATA.parent / "web" / "src" / "data"
Z95 = 1.959963984540054
LAG = 1

SOURCES = {
    "roni": {"dataset": "NOAA CPC Relative Oceanic Nino Index (RONI), JAS", "file": "noaa_cpc/RONI.ascii.txt",
             "url": "https://www.cpc.ncep.noaa.gov/data/indices/RONI.ascii.txt",
             "version": "ERSSTv6, 1991-2020 base; NOAA's official ENSO index since 1 February 2026",
             "licence": "US federal government data, no copyright restriction (NOAA general terms; "
                        "not stated on the file)"},
    "oni": {"dataset": "NOAA CPC Oceanic Nino Index, traditional (legacy oni.ascii.txt), JAS",
            "file": "noaa_cpc/oni.ascii.txt", "url": "https://www.cpc.ncep.noaa.gov/data/indices/oni.ascii.txt",
            "version": "ERSSTv6", "licence": "as RONI"},
    "dmi": {"dataset": "NOAA PSL Dipole Mode Index from HadISST1.1 (dmi.had.long.data), SON mean",
            "file": "noaa_psl/dmi.had.long.data",
            "url": "https://psl.noaa.gov/gcos_wgsp/Timeseries/Data/dmi.had.long.data",
            "version": "file 'Created Sat Jul 25 13:56:30 MDT 2026'; SST anomaly 10S:10N,50E-70E minus 10S:0,90E-110E",
            "licence": "computed by NOAA PSL from the Met Office Hadley Centre's HadISST1.1 (© Crown Copyright), which "
                       "the Met Office makes 'available ... without charge for the purposes of private study and "
                       "scientific research' (metoffice.gov.uk/hadobs/hadisst, read 2026-10-26; cite Rayner et al. 2003, "
                       "J. Geophys. Res. 108(D14)); no formal licence named"},
}


def sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def read_cpc_seasons(path: Path, value_col: int) -> pd.DataFrame:
    rows = []
    for line in path.read_text().splitlines():
        t = line.split()
        if len(t) >= 3 and t[0].isalpha() and len(t[0]) == 3 and t[1].isdigit():
            rows.append({"season": t[0], "year": int(t[1]), "value": float(t[value_col])})
    return pd.DataFrame(rows)


def read_psl_monthly(path: Path) -> pd.DataFrame:
    lines = path.read_text().splitlines()
    first, last = (int(x) for x in lines[0].split()[:2])
    rows = []
    for line in lines[1:]:
        t = line.split()
        if len(t) == 13 and t[0].isdigit() and first <= int(t[0]) <= last:
            for m, v in enumerate(t[1:], start=1):
                v = float(v)
                rows.append({"year": int(t[0]), "month": m, "value": np.nan if v <= -999 else v})
    return pd.DataFrame(rows)


def season_series() -> pd.DataFrame:
    roni = read_cpc_seasons(RAW / SOURCES["roni"]["file"], 2)
    oni = read_cpc_seasons(RAW / SOURCES["oni"]["file"], 3)
    dmi = read_psl_monthly(RAW / SOURCES["dmi"]["file"])
    son = dmi[dmi["month"].isin([9, 10, 11])].groupby("year")["value"].agg(["mean", "count"])
    son.loc[son["count"] < 3, "mean"] = np.nan
    s = pd.DataFrame(index=pd.Index(range(FIRST, LAST + 1), name="season_start_year"))
    s["roni_jas"] = roni[roni["season"] == "JAS"].set_index("year")["value"].reindex(s.index)
    s["oni_jas_traditional"] = oni[oni["season"] == "JAS"].set_index("year")["value"].reindex(s.index)
    s["dmi_son"] = son["mean"].reindex(s.index)
    return s


def nw_ols(y: np.ndarray, X: np.ndarray, lag: int = LAG) -> dict:
    """OLS with the Newey-West (1987) covariance: Bartlett weights, no small-sample correction."""
    n, k = X.shape
    xtx_inv = np.linalg.inv(X.T @ X)
    b = xtx_inv @ X.T @ y
    e = y - X @ b
    u = X * e[:, None]
    S = u.T @ u
    for j in range(1, lag + 1):
        w = 1 - j / (lag + 1)
        G = u[j:].T @ u[:-j]
        S += w * (G + G.T)
    V = xtx_inv @ S @ xtx_inv
    se = np.sqrt(np.diag(V))
    resid_ac1 = float(np.corrcoef(e[1:], e[:-1])[0, 1])
    return {"b": b, "se": se, "n": n, "k": k, "resid_sd": float(e.std(ddof=k)), "resid_lag1_autocorr": resid_ac1}


def year_term(y: pd.Series, regressors: pd.DataFrame) -> dict:
    X = np.column_stack([np.ones(len(y)), y.index.to_numpy(float), regressors.to_numpy(float)])
    r = nw_ols(y.to_numpy(float), X)
    b, se = 10 * r["b"][1], 10 * r["se"][1]
    lo, hi = b - Z95 * se, b + Z95 * se
    if lo > 0:
        outcome, status = "Later over the decades", "pass"
    elif hi < 0:
        outcome, status = "Earlier", "fail"
    else:
        outcome, status = f"no trend detectable beyond ±{Z95 * se:.1f} days a decade", "inconclusive"
    coefs = {"const": r["b"][0], "year": r["b"][1]}
    coefs.update({c: r["b"][2 + i] for i, c in enumerate(regressors.columns)})
    ses = {"const": r["se"][0], "year": r["se"][1]}
    ses.update({c: r["se"][2 + i] for i, c in enumerate(regressors.columns)})
    return {"days_per_decade": b, "se_days_per_decade": se, "ci95": [lo, hi], "half_width": Z95 * se,
            "outcome": outcome, "status": status, "n": r["n"], "regressors": ["year", *regressors.columns],
            "coefficients": coefs, "newey_west_se": ses, "resid_sd_days": r["resid_sd"],
            "resid_lag1_autocorr": r["resid_lag1_autocorr"]}


def statsmodels_check(y: pd.Series, regressors: pd.DataFrame, mine: dict) -> dict:
    import statsmodels.api as sm
    X = sm.add_constant(pd.DataFrame({"year": y.index.to_numpy(float)}, index=y.index).join(regressors))
    res = sm.OLS(y, X).fit(cov_type="HAC", cov_kwds={"maxlags": LAG})
    b, se = 10 * res.params["year"], 10 * res.bse["year"]
    lo, hi = (10 * res.conf_int(alpha=0.05).loc["year"]).tolist()
    ok = np.allclose([b, se, lo, hi], [mine["days_per_decade"], mine["se_days_per_decade"], *mine["ci95"]], atol=1e-9)
    return {"statsmodels_days_per_decade": b, "statsmodels_se": se, "statsmodels_ci95": [lo, hi], "agrees": bool(ok)}


def verify(on: pd.DataFrame, regs: pd.DataFrame) -> dict:
    """Does the rebuilt onset reproduce G-K1 as published (web/src/data/checks.json, mechanism.json)?"""
    keep = regs.index[regs["in_check"]].tolist()
    w = regs["paddy_ha_mapped"]
    j = java_index(anomalies(on, "onset_days")[keep], w)
    nino = nino_by_season("psl")
    x = nino.reindex(j.index).to_numpy()
    rho = spearman(j, x)
    a_all = anomalies(on, "onset_days")[keep]
    share = float(np.mean([spearman(a_all[c], x) >= 0.3 for c in keep]))
    lo = loyo(on, "onset_days", keep, w, nino)
    sub = on[on["bps_code"].isin(keep) & on["season"].between(FIRST, LAST)]
    censored = int((sub["status"] == "censored").sum())
    gk1 = next(g for g in json.loads((WEB / "checks.json").read_text())["gates"] if g["id"] == "G-K1")
    pub = {c["clause"]: c["value"] for c in gk1["clauses"]}
    mech = json.loads((WEB / "mechanism.json").read_text())
    pub_a = pd.Series({s["s"]: s["a"] for s in mech["seasons"]})
    diff_a = float((j.round(1) - pub_a.reindex(j.index)).abs().max())
    reg_rho = sorted(round(spearman(a_all[c], x), 3) for c in keep)
    rows = {
        "regencies": (len(keep), gk1["detail"]["regencies"], len(keep) == gk1["detail"]["regencies"]),
        "censored_regency_seasons": (censored, gk1["detail"]["censored"], censored == gk1["detail"]["censored"]),
        "java_rho": (round(rho, 4), pub["Java rho"], round(rho, 4) == pub["Java rho"]),
        "loyo_gain": (round(lo["gain"], 4), pub["LOYO gain over climatology"],
                      round(lo["gain"], 4) == pub["LOYO gain over climatology"]),
        "loyo_mae_model": (round(lo["mae_model"], 2), gk1["detail"]["loyo"]["mae_model"],
                           round(lo["mae_model"], 2) == gk1["detail"]["loyo"]["mae_model"]),
        "loyo_mae_climatology": (round(lo["mae_climatology"], 2), gk1["detail"]["loyo"]["mae_climatology"],
                                 round(lo["mae_climatology"], 2) == gk1["detail"]["loyo"]["mae_climatology"]),
        "regency_share_rho_ge_0.3": (round(share, 4), pub["share of regencies with rho >= 0.3"],
                                     round(share, 4) == pub["share of regencies with rho >= 0.3"]),
        "detrended_java_index_max_abs_diff_days": (diff_a, 0.0, diff_a <= 0.05 + 1e-9),
        "regency_rho_list": ("96 values", "mechanism.json regency_rho", reg_rho == mech["regency_rho"]),
    }
    return {"checks": {k: {"rebuilt": v[0], "published": v[1], "match": bool(v[2])} for k, v in rows.items()},
            "all_match": all(bool(v[2]) for v in rows.values()), "detrended_index": j}


def main() -> None:
    on = pd.read_parquet(DATA / "onset.parquet")
    summary = json.loads((DATA / "onset.json").read_text())
    if summary.get("area_only_run") or summary["weights"].get("paddy", 0) == 0:
        raise SystemExit("onset.parquet has no paddy weights: run revamp_rebuild_onset.py first")
    regs = eligible(on)
    ver = verify(on, regs)
    keep = regs.index[regs["in_check"]].tolist()
    weights = regs["paddy_ha_mapped"]

    # E-4's outcome variable: the anomaly against the 1991-2020 normal, trend kept
    w = on.pivot(index="season", columns="bps_code", values="onset_days").loc[FIRST:LAST].astype(float)
    normal = w.loc[CLIMATE_NORMAL[0]:CLIMATE_NORMAL[1]].mean()
    raw = java_index((w - normal)[keep], weights)
    mean_days = java_index(w[keep], weights)
    detr = ver["detrended_index"]
    # the detrended index differs from the raw one by a straight line only (consistency of the two)
    t = raw.index.to_numpy(float) - DETREND_CENTRE
    gap = (raw - detr).to_numpy()
    line = np.polyfit(t, gap, 1)
    line_ok = bool(np.abs(gap - np.polyval(line, t)).max() < 1e-6)

    s = season_series()
    df = s.join(raw.rename("onset_anomaly_days")).join(detr.rename("onset_anomaly_detrended_days"))
    if df[["roni_jas", "dmi_son", "onset_anomaly_days"]].isna().any().any():
        raise SystemExit(f"missing values: {df[df.isna().any(axis=1)]}")
    y = df["onset_anomaly_days"]
    primary = year_term(y, df[["roni_jas", "dmi_son"]])
    primary["cross_check"] = statsmodels_check(y, df[["roni_jas", "dmi_son"]], primary)
    sens_trad = year_term(y, df[["oni_jas_traditional", "dmi_son"]])
    sens_nodmi = year_term(y, df[["roni_jas"]])
    year_only = year_term(y, df[[]])
    # Descriptive, added after the first run and deciding nothing: how the primary interval reads under two
    # common small-sample conventions (Student t with n - k degrees of freedom; the n / (n - k) scaling of
    # the covariance), and the drivers' own drift, which is why the year term moves when they enter.
    from scipy import stats
    n, k = primary["n"], 1 + len(primary["regressors"])
    t_crit = float(stats.t.ppf(0.975, n - k))
    scale = np.sqrt(n / (n - k))
    b0, se0 = primary["days_per_decade"], primary["se_days_per_decade"]
    conventions = {
        "t_41df_no_correction": [b0 - t_crit * se0, b0 + t_crit * se0],
        "normal_with_n_over_n_minus_k": [b0 - Z95 * se0 * scale, b0 + Z95 * se0 * scale],
        "t_41df_with_n_over_n_minus_k": [b0 - t_crit * se0 * scale, b0 + t_crit * se0 * scale],
    }
    drift = {c: 10 * float(np.polyfit(df.index.to_numpy(float), df[c].to_numpy(float), 1)[0])
             for c in ("roni_jas", "dmi_son", "oni_jas_traditional")}

    status = primary["status"] if ver["all_match"] else "not_run"
    outcome = primary["outcome"] if ver["all_match"] else "not run: the rebuilt onset does not reproduce G-K1"
    per = on[on["bps_code"].isin(keep) & on["season"].between(FIRST, LAST)].groupby("season")
    out = df.assign(onset_mean_days_after_aug1=mean_days.reindex(df.index),
                    regencies=per["bps_code"].nunique().reindex(df.index),
                    censored_regencies=per["status"].apply(lambda v: int((v == "censored").sum())).reindex(df.index))
    out.insert(0, "season", [f"{a}/{str(a + 1)[2:]}" for a in out.index])
    series = REV / "series"
    series.mkdir(parents=True, exist_ok=True)
    cols = ["season", "onset_anomaly_days", "roni_jas", "dmi_son", "oni_jas_traditional",
            "onset_anomaly_detrended_days", "onset_mean_days_after_aug1", "regencies", "censored_regencies"]
    out[cols].round(3).to_csv(series / "onset_java.csv", index_label="season_start_year")

    manifest = json.loads((RAW / "manifest.json").read_text())
    inputs = [{
        "dataset": "openstudy.id El Nino and rice case: onset per regency and season (BMKG rule: a dasarian of "
                   ">= 50 mm then two more, from 1 August; none by 31 March = censored at 1 April), on CHIRPS v3.0 "
                   "pentads over Java, weighted by NESEA-Rice10 2019 paddy",
        "version": "rebuilt 2026-10-26 on the laptop with the case's unchanged code (paddy.py, regions.py, onset.py) "
                   "from the archive gs://raw-data-open-study/laptop-archive/2026-10-12/demo-cases/el-nino-rice/data/; "
                   f"reproduces G-K1: {ver['all_match']}",
        "dates": f"seasons {FIRST}/{str(FIRST + 1)[2:]}-{LAST}/{str(LAST + 1)[2:]}; CHIRPS cubes fetched 2026-09-25",
        "url": "https://doi.org/10.5281/zenodo.5645344 (NESEA-Rice10); https://www.chc.ucsb.edu/data/chirps3 (CHIRPS v3, "
               "data doi:10.15780/G2JQ0P; no request made to CHC: archived cubes)",
        "licence": "CHIRPS v3: CC BY 4.0 ('licensed under a Creative Commons Attribution 4.0 International License', "
                   "https://www.chc.ucsb.edu/data/chirps3); NESEA-Rice10: CC BY 4.0",
        "sha256": {"onset.parquet": sha(DATA / "onset.parquet")}}]
    for k in ("roni", "dmi", "oni"):
        src = SOURCES[k]
        mf = manifest.get(src["file"], {})
        inputs.append({"dataset": src["dataset"], "version": src["version"],
                       "dates": f"fetched {mf.get('fetched_utc')}; used {FIRST}-{LAST}",
                       "url": src["url"], "licence": src["licence"], "sha256": mf.get("sha256"),
                       "role": "sensitivity only" if k == "oni" else "primary model"})
    half = primary["half_width"]
    rec = {
        "id": "E-4", "name": "Java's rains over the decades", "spec": "cases/el-nino-rice/spec/revamp-2026-10.md (b05377f)",
        "status": status, "outcome": outcome,
        "value": round(primary["days_per_decade"], 2), "unit": "days per decade (onset later = positive)",
        "ci": [round(c, 2) for c in primary["ci95"]], "ci_level": 0.95,
        "pass_mark": "'Later over the decades' if the 95% interval of the year coefficient is entirely above 0; "
                     "'Earlier' if entirely below 0; otherwise 'no trend detectable beyond ±X days a decade', "
                     "X = the interval's half-width",
        "status_mapping": {"Later over the decades": "pass", "Earlier": "fail",
                           "no trend detectable beyond ±X days a decade": "inconclusive"},
        "half_width_days_per_decade": round(half, 2),
        "model": {k: (v if not isinstance(v, float) else round(v, 4)) for k, v in primary.items()
                  if k not in ("status", "outcome")},
        "reported_not_decisive": {
            "traditional_index_instead_of_relative": {
                "days_per_decade": round(sens_trad["days_per_decade"], 2), "ci": [round(c, 2) for c in sens_trad["ci95"]],
                "outcome_if_it_decided": sens_trad["outcome"],
                "index_coefficient_days_per_degree": round(sens_trad["coefficients"]["oni_jas_traditional"], 2)},
            "without_the_dipole": {
                "days_per_decade": round(sens_nodmi["days_per_decade"], 2), "ci": [round(c, 2) for c in sens_nodmi["ci95"]],
                "outcome_if_it_decided": sens_nodmi["outcome"],
                "index_coefficient_days_per_degree": round(sens_nodmi["coefficients"]["roni_jas"], 2)},
        },
        "descriptive_only": {
            "year_alone_no_climate_drivers": {"days_per_decade": round(year_only["days_per_decade"], 2),
                                              "ci": [round(c, 2) for c in year_only["ci95"]]},
            "roni_coefficient_days_per_degree": round(primary["coefficients"]["roni_jas"], 2),
            "dmi_coefficient_days_per_degree": round(primary["coefficients"]["dmi_son"], 2),
            "interval_under_other_conventions": {
                "note": "added after the first run; decides nothing. The primary convention (normal critical value, "
                        "no small-sample correction) was fixed in the code before the run. These show how near the "
                        "primary interval's upper end lies to 0.",
                **{k2: [round(c, 2) for c in v2] for k2, v2 in conventions.items()}},
            "driver_drift_per_decade_1981_2025": {k2: round(v2, 3) for k2, v2 in drift.items()}},
        "inputs": inputs,
        "rebuild_check": ver["checks"],
        "detrended_vs_raw_index_differ_by_a_straight_line": line_ok,
        "notes": [
            "Onset anomaly = onset minus the regency's 1991/92-2020/21 mean, NOT detrended (G-K1 detrended it; "
            "here the trend is the quantity measured, so year is in the model with RONI and the DMI).",
            f"Regencies and weights as G-K1 (mechanism.eligible, java_index): {len(keep)} Java regencies with a "
            f"distinct onset and >= {MIN_CITY_PADDY_HA:,} ha of paddy, weighted by mapped paddy area.",
            "The archived laptop onset was area-weighted (onset.json: weights area 131); the case's paddy-weighted "
            "onset was rebuilt from archived inputs with the case's code and accepted only because it reproduces "
            "G-K1's published values (rebuild_check).",
            "Year = the season's start year; days per decade = 10 x its coefficient.",
            "Newey-West: Bartlett weights, lag 1, no small-sample correction; 95% interval = estimate ± 1.96 SE "
            "(statsmodels' HAC default, cross-checked).",
            "RONI JAS and DMI SON are taken for the season's start year; the 2026 values are not used (the last "
            "season is 2025/26).",
            "Status mapping is ours (the spec names outcomes, not statuses): later -> pass, earlier -> fail, "
            "no detectable trend -> inconclusive.",
            "Seen before the spec (disclosed there): Java's CHIRPS onset 1981-2025 and the indices to October 2026. "
            "Not seen: this regression with the drivers held fixed.",
            "Honest explanations from the spec apply: CHIRPS's gauge network changed over time; onset depends on "
            "the rule's thresholds; 45 seasons can detect only a drift faster than about 4 days a decade.",
        ],
        "computed_utc": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
    }
    checks = REV / "checks"
    checks.mkdir(parents=True, exist_ok=True)
    (checks / "E-4.json").write_text(json.dumps(rec, indent=1, ensure_ascii=False, default=float))
    print("rebuild reproduces G-K1:", ver["all_match"])
    for k, v in ver["checks"].items():
        print(f"   {k}: rebuilt {v['rebuilt']} published {v['published']} -> {'ok' if v['match'] else 'MISMATCH'}")
    print(f"E-4 {status}: {outcome}; {primary['days_per_decade']:.2f} days/decade, 95% CI "
          f"[{primary['ci95'][0]:.2f}, {primary['ci95'][1]:.2f}]; statsmodels agrees: {primary['cross_check']['agrees']}")
    print(f"   traditional index: {sens_trad['days_per_decade']:.2f} [{sens_trad['ci95'][0]:.2f}, {sens_trad['ci95'][1]:.2f}]")
    print(f"   without the Dipole: {sens_nodmi['days_per_decade']:.2f} [{sens_nodmi['ci95'][0]:.2f}, {sens_nodmi['ci95'][1]:.2f}]")


if __name__ == "__main__":
    main()
