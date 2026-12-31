"""Track SHADOW: the shadow index (D-G4, D-G5) and checks G-S0, G-S1, G-S2 (G-S3 is not run: second step).

Frozen spec: cases/gdp-crosscheck/spec/revamp-2026-10.md (commit 99023ec). Implemented as written:

D-G4 entry rule, applied before any fit. A series enters the annual index if its year-on-year growth
exists for at least 90% of 2001-2025 (23 of 25 years); the quarterly index, 90% of 2011Q1-2026Q2 (56 of
62). Gaps are filled by linear interpolation of growth over time; where a gap sits at the start or end of a
series, interpolation has only one side, and the nearest observed growth is carried (the convention of
standard linear-interpolation routines, numpy.interp). Filled cells are listed in the output.

D-G5. Each entered series: year-on-year log growth, standardised with its mean and SD (ddof=1) over the
training window. Index = first principal component of the training-window correlation matrix (loadings of
unit length), sign set so that car sales load positively. Index values for every period use the training
mean, SD and loadings. Mapping: OLS of official private-domestic-demand growth (percent, BPS) on the index
over the training window (HC1 standard errors reported). Prediction interval for a test period = point
prediction + the 5th and 95th percentiles (numpy linear interpolation) of leave-one-year-out prediction
errors within the training window. Leave-one-year-out refits the whole chain (standardisation, principal
component with the same sign rule, OLS) without that year and predicts it (for quarterly data, the four
quarters of the left-out year). Windows: annual train 2001-2019, test 2022-2025; quarterly train
2011Q1-2019Q4, test 2022Q1-2026Q2; 2020-2021 in neither.

G-S0: leave-one-year-out R^2 = 1 - sum(e^2) / sum((y - mean(y))^2) over the annual training window >= 0.5.
G-S1: annual 2022-2025 all four inside the 90% interval -> agrees; two or more outside -> disagrees; one ->
      inconclusive; G-S0 failed -> inconclusive. Quarterly (18 quarters) reported, not decisive.
G-S2: R(W) = SD(official growth in W) / SD(index in W), W1 2001-2012, W2 2013-2019, W3 2022-2025.
      Disagrees: R(W2)/R(W1) or R(W3)/R(W1) below 0.5 with its 90% bootstrap upper bound below 1.
      Agrees: both >= 0.8. Otherwise inconclusive; G-S0 failed -> inconclusive. Bootstrap: 2,000
      resamples, seed 20261025, years resampled with replacement within each window (official and index
      kept together); a draw where an SD is zero gives no ratio and is dropped (counted).

Usage: python3 -I revamp_shadow_index.py [--synthetic]
"""

from __future__ import annotations

import json
import sys
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
WORK = ROOT / "data" / "revamp" / "raw" / "shadow" / "work"
OUT = ROOT / "data" / "revamp" / "shadow"
SEED = 20261025
NBOOT = 2000
ANCHOR = "car"
ANNUAL = {"cover": (2001, 2025), "train": (2001, 2019), "test": (2022, 2025)}
QUARTERLY = {"cover": ((2011, 1), (2026, 2)), "train": ((2011, 1), (2019, 4)), "test": ((2022, 1), (2026, 2))}
WINDOWS = {"W1": (2001, 2012), "W2": (2013, 2019), "W3": (2022, 2025)}

# Judgement calls and readings, fixed before any fit (also written into every check's notes).
NOTES = [
    "Entry rule (D-G4) counted on year-on-year growth: a year counts only when the series has both its level "
    "and the previous year's.",
    "Gap filling: interior gaps by linear interpolation of growth; a gap at the start or end of a series has "
    "no second side, so the nearest observed growth is carried (numpy.interp convention). Filled cells are "
    "listed under filled_cells_annual.",
    "Car sales (anchor of the sign): Gaikindo wholesales; 2000-2011 Gaikindo's own historical file, 2012-2024 "
    "Gaikindo's figure as the ASEAN Automotive Federation republishes it (the following year's file, later "
    "vintage), 2025 Gaikindo's own brand figures summed (803,687).",
    "Motorbikes: AISI domestic sales from AISI's statistic page (latest vintage; older AISI pages showed "
    "slightly different 'wholesales' figures).",
    "Cement: the association's own statistics (Indonesia Cement Statistics 2024 and 2025, domestic supply, "
    "citing the Ministry of Industry) for 2018-2025; for 2001-2017 the association's national figure as "
    "Indocement's annual report of that year states it (growth and level of year t from the report of year t); "
    "these mix 'consumption', 'demand' and 'domestic sales' wording as the reports do. For 2010 and 2011 the "
    "reports' stated rates are used (+6.2%, +17.7%): later tables print a 2010 level (40.0 Mt) that contradicts the "
    "2011 rate they state; both readings give the same 2009-2011 total. 2001 has no consistent statement (gap). "
    "Picks and verbatim quotes: pipeline/revamp_shadow_cement_pick.json.",
    "Credit: commercial banks = SEKI I.4 total (1 to 5) minus rural banks (BPR); the stock is deflated month by "
    "month by the CPI and averaged over the year (quarter). SEKI's monthly series starts 2002-01, so annual "
    "growth starts 2003. SEKI notes a coverage change in May 2014 and a bank-group reclassification in January "
    "2025 (the total is unaffected); overlapping sheets agree within 0.004%.",
    "VAT: the spec asks for gross VAT with LKPP before APBN KiTa. Gross receipts are not published for the "
    "period; the annual series is the Ministry of Finance's realisation (PAN to 2004, LKPP from 2005) as SEKI "
    "Table IV.1 restates it, which is net of refunds. FY2000 covered April-December 2000, so 2001 growth is not "
    "computed. Growth in 2005 crosses the PAN-to-LKPP switch. No monthly series reaching back to 2010 was found, "
    "so VAT is annual only.",
    "PLN: PLN's sales to all customers as BPS restates them (var 314, 'Kelompok Pelanggan - PLN'); 2016 is "
    "absent there (growth 2016-2017 interpolated); 2025 = 317.69 TWh from PLN's statement as Republika reported "
    "it (its 2024 figure, 306.22 TWh, equals var 314). No public monthly or quarterly PLN series was found, so "
    "the annual version is used, as the spec allows.",
    "Capital goods: UN Comtrade public API serves BEC Rev.4 annual data only; growth is computed on the "
    "reporters present in both years (matched sample), group reporters excluded, then deflated by the BLS "
    "capital-goods import price index (annual mean). Taiwan is not a Comtrade reporter; Singapore's exports "
    "include re-exports.",
    "Quarterly index: only series with a monthly or quarterly source back to 2010 can meet the 56-of-62 rule. "
    "Car sales (no monthly Gaikindo or AAF figures found for 2015-2022), motorbikes (AISI monthly from 2021), "
    "cement, VAT, PLN and capital goods (no monthly BEC in the public API; China's monthly data end 2024-12) do "
    "not; their quarterly coverage is reported in the entry rule.",
    "Official private domestic demand: household consumption + GFCF at constant prices (2010 base: household "
    "consumption excludes NPISH, item 200); percent growth. The proxies use log growth x 100; the index is "
    "standardised, so units do not matter.",
    "Leave-one-year-out refits standardisation, the principal component (same sign rule) and the OLS mapping "
    "without the left-out year (for quarters, without the four quarters of that year).",
]


# ── D-G4 ────────────────────────────────────────────────────────────────────────────
def entry_rule(G: pd.DataFrame, periods: list, n_needed: int) -> tuple[list[str], dict]:
    report = {}
    entered = []
    for c in G.columns:
        have = int(G[c].reindex(periods).notna().sum())
        ok = have >= n_needed
        report[c] = {"periods_with_growth": have, "of": len(periods), "share": round(have / len(periods), 4),
                     "needed": n_needed, "entered": ok}
        if ok:
            entered.append(c)
    return entered, report


def fill(G: pd.DataFrame, cols: list[str], periods: list) -> tuple[pd.DataFrame, dict]:
    X = G[cols].reindex(periods).astype(float)
    filled = {}
    pos = np.arange(len(periods), dtype=float)
    for c in cols:
        v = X[c].to_numpy()
        ok = ~np.isnan(v)
        if (~ok).any():
            X[c] = np.interp(pos, pos[ok], v[ok])
            first, last = np.where(ok)[0][[0, -1]]
            filled[c] = [{"period": str(periods[i]),
                          "how": "carried from nearest observed growth (edge)" if (i < first or i > last)
                          else "linear interpolation of growth"} for i in np.where(~ok)[0]]
    return X, filled


# ── D-G5 ────────────────────────────────────────────────────────────────────────────
def pc1(Z: np.ndarray, cols: list[str]) -> tuple[np.ndarray, float]:
    n = Z.shape[0]
    C = Z.T @ Z / (n - 1)
    vals, vecs = np.linalg.eigh(C)
    w = vecs[:, -1]
    if ANCHOR in cols:
        if w[cols.index(ANCHOR)] < 0:
            w = -w
    elif w.sum() < 0:
        w = -w
    return w, float(vals[-1] / vals.sum())


def fit(X: pd.DataFrame, y: pd.Series, train_mask: np.ndarray) -> dict:
    cols = list(X.columns)
    Xt = X.to_numpy()[train_mask]
    mu, sd = Xt.mean(axis=0), Xt.std(axis=0, ddof=1)
    Z = (X.to_numpy() - mu) / sd
    w, share = pc1(Z[train_mask], cols)
    f = Z @ w
    yt = y.to_numpy()[train_mask]
    A = np.column_stack([np.ones(train_mask.sum()), f[train_mask]])
    beta, *_ = np.linalg.lstsq(A, yt, rcond=None)
    resid = yt - A @ beta
    n, k = A.shape
    bread = np.linalg.inv(A.T @ A)
    meat = A.T @ (A * (resid ** 2)[:, None])
    V = bread @ meat @ bread * n / (n - k)  # HC1
    r2 = 1 - (resid ** 2).sum() / ((yt - yt.mean()) ** 2).sum()
    return {"cols": cols, "mu": mu, "sd": sd, "w": w, "share": share, "f": f, "a": beta[0], "b": beta[1],
            "se_hc1": np.sqrt(np.diag(V)), "r2_in": r2, "yhat": beta[0] + beta[1] * f}


def loyo(X: pd.DataFrame, y: pd.Series, train_mask: np.ndarray, groups: np.ndarray) -> np.ndarray:
    """Leave-one-year-out errors for every training period (groups = year of each period)."""
    err = np.full(len(y), np.nan)
    for g in np.unique(groups[train_mask]):
        out = train_mask & (groups == g)
        m = fit(X, y, train_mask & ~out)
        err[out] = y.to_numpy()[out] - m["yhat"][out]
    return err


def run(X: pd.DataFrame, y: pd.Series, train_mask, test_mask, groups) -> dict:
    m = fit(X, y, train_mask)
    e = loyo(X, y, train_mask, groups)
    et = e[train_mask]
    yt = y.to_numpy()[train_mask]
    r2_loo = 1 - (et ** 2).sum() / ((yt - yt.mean()) ** 2).sum()
    q05, q95 = np.percentile(et, [5, 95])
    lo, hi = m["yhat"] + q05, m["yhat"] + q95
    inside = (y.to_numpy() >= lo) & (y.to_numpy() <= hi)
    return {"model": m, "loo_err": e, "r2_loo": float(r2_loo), "q05": float(q05), "q95": float(q95),
            "lo": lo, "hi": hi, "inside": inside, "test_mask": test_mask, "train_mask": train_mask}


# ── G-S2 ────────────────────────────────────────────────────────────────────────────
def smoothness(years: np.ndarray, y: np.ndarray, f: np.ndarray) -> dict:
    def R(idx):
        sy, sf = np.std(y[idx], ddof=1), np.std(f[idx], ddof=1)
        return sy / sf if sf > 0 and sy > 0 else np.nan
    win = {k: np.where((years >= a) & (years <= b))[0] for k, (a, b) in WINDOWS.items()}
    point = {k: float(R(v)) for k, v in win.items()}
    r2, r3 = point["W2"] / point["W1"], point["W3"] / point["W1"]
    rng = np.random.default_rng(SEED)
    b2, b3 = [], []
    for _ in range(NBOOT):
        draws = {k: v[rng.integers(0, len(v), len(v))] for k, v in win.items()}
        R1, R2, R3 = R(draws["W1"]), R(draws["W2"]), R(draws["W3"])
        b2.append(R2 / R1)
        b3.append(R3 / R1)
    b2, b3 = np.array(b2), np.array(b3)
    ok2, ok3 = np.isfinite(b2), np.isfinite(b3)
    ci2 = np.percentile(b2[ok2], [5, 95]).tolist()
    ci3 = np.percentile(b3[ok3], [5, 95]).tolist()
    return {"R": point, "n_years": {k: int(len(v)) for k, v in win.items()},
            "ratio_W2_W1": float(r2), "ci90_W2_W1": ci2, "ratio_W3_W1": float(r3), "ci90_W3_W1": ci3,
            "bootstrap_draws_used": {"W2_W1": int(ok2.sum()), "W3_W1": int(ok3.sum()), "of": NBOOT}}


# ── data ────────────────────────────────────────────────────────────────────────────
def load(synthetic: bool):
    if synthetic:
        rng = np.random.default_rng(1)
        yrs = list(range(2001, 2026))
        common = rng.normal(0, 1, len(yrs))
        G = pd.DataFrame({c: common * s + rng.normal(0, 1, len(yrs)) for c, s in
                          [("car", 3), ("moto", 2), ("cement", 1), ("credit", 1), ("vat", 1), ("pln", .5),
                           ("capital", 2)]}, index=pd.Index(yrs, name="year"))
        G.loc[[2001, 2002], "credit"] = np.nan
        G.loc[2016:2017, "pln"] = np.nan
        T = pd.DataFrame({"pdd_growth": 5 + common, "gdp_growth_headline": 5 + .8 * common}, index=G.index)
        qi = pd.MultiIndex.from_tuples([(y, q) for y in range(2011, 2027) for q in range(1, 5)
                                        if (y, q) <= (2026, 2)], names=["year", "q"])
        qc = rng.normal(0, 1, len(qi))
        Q = pd.DataFrame({"credit": qc + rng.normal(0, 1, len(qi))}, index=qi)
        TQ = pd.DataFrame({"pdd_growth": 5 + qc, "gdp_growth_headline": 5 + qc}, index=qi)
        return G, T, Q, TQ
    G = pd.read_csv(WORK / "annual_growth_raw.csv", index_col="year")
    T = pd.read_csv(WORK / "target_annual.csv", index_col="year")
    Q = pd.read_csv(WORK / "quarterly_growth_raw.csv", index_col=["year", "q"])
    TQ = pd.read_csv(WORK / "target_quarterly.csv", index_col=["year", "q"])
    return G, T, Q, TQ


def main() -> None:
    synthetic = "--synthetic" in sys.argv
    G, T, Q, TQ = load(synthetic)
    out_dir = OUT / "synthetic" if synthetic else OUT
    out_dir.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now(timezone.utc).isoformat(timespec="seconds")

    # annual
    a0, a1 = ANNUAL["cover"]
    years = list(range(a0, a1 + 1))
    entered_a, rep_a = entry_rule(G, years, int(np.ceil(0.9 * len(years))))
    Xa, filled_a = fill(G, entered_a, years)
    ya = T["pdd_growth"].reindex(years).astype(float)
    yrs = np.array(years)
    tr = (yrs >= ANNUAL["train"][0]) & (yrs <= ANNUAL["train"][1])
    te = (yrs >= ANNUAL["test"][0]) & (yrs <= ANNUAL["test"][1])
    ra = run(Xa, ya, tr, te, yrs)
    gs2 = smoothness(yrs, ya.to_numpy(), ra["model"]["f"])

    # quarterly
    qper = [(y, q) for y in range(2011, 2027) for q in range(1, 5) if (y, q) <= QUARTERLY["cover"][1]]
    entered_q, rep_q = entry_rule(Q, qper, int(np.ceil(0.9 * len(qper))))
    rq = None
    if entered_q:
        Xq, filled_q = fill(Q, entered_q, qper)
        Xq.index = pd.MultiIndex.from_tuples(qper, names=["year", "q"])
        yq = TQ["pdd_growth"].reindex(Xq.index).astype(float)
        qy = np.array([p[0] for p in qper])
        trq = np.array([QUARTERLY["train"][0] <= p <= QUARTERLY["train"][1] for p in qper])
        teq = np.array([QUARTERLY["test"][0] <= p <= QUARTERLY["test"][1] for p in qper])
        rq = run(Xq, yq, trq, teq, qy)
    else:
        filled_q = {}

    res = {"stamp": stamp, "annual": ra, "quarterly": rq, "entry_annual": rep_a, "entry_quarterly": rep_q,
           "entered_annual": entered_a, "entered_quarterly": entered_q, "filled_annual": filled_a,
           "filled_quarterly": filled_q, "gs2": gs2, "years": years, "qper": qper, "ya": ya, "T": T, "TQ": TQ}
    write(res, out_dir, synthetic)


def write(res: dict, out_dir: Path, synthetic: bool) -> None:
    ra, rq, years = res["annual"], res["quarterly"], res["years"]
    m = ra["model"]
    T = res["T"]
    idx = pd.DataFrame({
        "year": years, "window": ["train" if t else "test" if s else "excluded (COVID)" if y in (2020, 2021)
                                  else "-" for y, t, s in zip(years, ra["train_mask"], ra["test_mask"])],
        "index_pc1": m["f"], "official_pdd_growth": res["ya"].to_numpy(),
        "official_gdp_growth_headline": T["gdp_growth_headline"].reindex(years).to_numpy(),
        "predicted_pdd_growth": m["yhat"], "pi90_lo": ra["lo"], "pi90_hi": ra["hi"],
        "inside_pi90": ra["inside"], "loo_error_train": ra["loo_err"]})
    idx.to_csv(out_dir / "index_annual.csv", index=False, float_format="%.6g")
    load_a = pd.DataFrame({"series": m["cols"], "loading": m["w"], "train_mean_growth": m["mu"],
                           "train_sd_growth": m["sd"]})
    load_a.to_csv(out_dir / "loadings_annual.csv", index=False, float_format="%.6g")
    if rq is not None:
        mq = rq["model"]
        qi = res["qper"]
        idq = pd.DataFrame({
            "year": [p[0] for p in qi], "quarter": [p[1] for p in qi],
            "window": ["train" if t else "test" if s else "excluded (COVID)" if p[0] in (2020, 2021) else "-"
                       for p, t, s in zip(qi, rq["train_mask"], rq["test_mask"])],
            "index_pc1": mq["f"], "official_pdd_growth": res["TQ"]["pdd_growth"].reindex(
                pd.MultiIndex.from_tuples(qi)).to_numpy(),
            "official_gdp_growth_headline": res["TQ"]["gdp_growth_headline"].reindex(
                pd.MultiIndex.from_tuples(qi)).to_numpy(),
            "predicted_pdd_growth": mq["yhat"], "pi90_lo": rq["lo"], "pi90_hi": rq["hi"],
            "inside_pi90": rq["inside"], "loo_error_train": rq["loo_err"]})
        idq.to_csv(out_dir / "index_quarterly.csv", index=False, float_format="%.6g")
        pd.DataFrame({"series": mq["cols"], "loading": mq["w"], "train_mean_growth": mq["mu"],
                      "train_sd_growth": mq["sd"]}).to_csv(out_dir / "loadings_quarterly.csv", index=False,
                                                            float_format="%.6g")
    summary = {
        "computed_utc": res["stamp"], "synthetic": synthetic,
        "entry_rule": {"annual": res["entry_annual"], "quarterly": res["entry_quarterly"],
                       "entered_annual": res["entered_annual"], "entered_quarterly": res["entered_quarterly"],
                       "filled_annual": res["filled_annual"], "filled_quarterly": res["filled_quarterly"]},
        "annual": {"loadings": dict(zip(m["cols"], map(float, m["w"]))), "pc1_variance_share": m["share"],
                   "ols": {"a": float(m["a"]), "b": float(m["b"]), "se_hc1": list(map(float, m["se_hc1"])),
                           "r2_in_sample": float(m["r2_in"])},
                   "r2_loo": ra["r2_loo"], "loo_q05": ra["q05"], "loo_q95": ra["q95"],
                   "test": [{"year": int(y), "official": float(o), "pred": float(p), "lo": float(l),
                             "hi": float(h), "inside": bool(i)}
                            for y, o, p, l, h, i, t in zip(years, res["ya"], m["yhat"], ra["lo"], ra["hi"],
                                                            ra["inside"], ra["test_mask"]) if t]},
        "gs2": res["gs2"]}
    if rq is not None:
        mq = rq["model"]
        summary["quarterly"] = {
            "loadings": dict(zip(mq["cols"], map(float, mq["w"]))), "pc1_variance_share": mq["share"],
            "ols": {"a": float(mq["a"]), "b": float(mq["b"]), "se_hc1": list(map(float, mq["se_hc1"])),
                    "r2_in_sample": float(mq["r2_in"])},
            "r2_loo": rq["r2_loo"], "loo_q05": rq["q05"], "loo_q95": rq["q95"],
            "test_inside": int(rq["inside"][rq["test_mask"]].sum()),
            "test_n": int(rq["test_mask"].sum()),
            "test": [{"period": f"{p[0]}Q{p[1]}", "official": float(o), "pred": float(pr), "lo": float(l),
                      "hi": float(h), "inside": bool(i)}
                     for p, o, pr, l, h, i, t in zip(res["qper"], res["TQ"]["pdd_growth"].reindex(
                         pd.MultiIndex.from_tuples(res["qper"])).to_numpy(), mq["yhat"], rq["lo"], rq["hi"],
                         rq["inside"], rq["test_mask"]) if t]}
    (out_dir / "shadow_summary.json").write_text(json.dumps(summary, indent=1, default=float))
    if not synthetic:
        import importlib.util
        spec = importlib.util.spec_from_file_location("revamp_shadow_checks",
                                                      Path(__file__).with_name("revamp_shadow_checks.py"))
        chk = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(chk)
        chk.write(json.loads((out_dir / "shadow_summary.json").read_text()), NOTES)
    print(json.dumps({k: summary[k] for k in ("annual", "gs2")}, indent=1, default=float)[:3000]
          if synthetic else "written")


if __name__ == "__main__":
    main()
