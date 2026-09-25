"""G-K3a: when a regency's rains start late, does it harvest less over the whole crop year?

The panel: West and East Java regencies and cities (config.PANEL_PROVINCES, cities under
MIN_CITY_PADDY_HA dropped), crop years 2018/19-2024/25. Outcome: log of harvested area summed
October-September (BPS KSA; regency production is not published by month, definitions).
Regressor: that season's onset anomaly in 10-day units (paddy-weighted, BMKG rule). Regency and
crop-year fixed effects. Conley errors (definitions.CONLEY_KM) with serial correlation within a
regency. The pre-registered pass (config G-K3a): 100 x beta <= -0.5 (% per 10 days late),
one-sided p < 0.05, and the placebo (definitions.PLACEBO_YEARS) under half the loss.

Beside it, not instead of it: the same regression instrumented by predicted exposure
(definitions.EXPOSURE_FIT_SEASONS), the 40 mm onset, and 50/200 km kernels.
Writes data/check_G-K3a.json and data/panel.parquet.
"""

from __future__ import annotations

import json

import numpy as np
import pandas as pd
from scipy import stats

from calendar_shift import centroids, keep_regencies, panel_months
from config import ALPHA, CROP_YEARS, DATA, GATES, MAIN_HARVEST_MONTHS
from definitions import CONLEY_KM, CONLEY_SENSITIVITY_KM, EXPOSURE_FIT_SEASONS, NINO_FOR_SEASON, PLACEBO_YEARS
from mechanism import anomalies

GATE = next(g for g in GATES if g["id"] == "G-K3a")
RUN_HISTORY = [
    "2026-09-25 08:28 UTC, before the first real run: a test run on an onset table built with area weights only, "
    "output discarded; at 08:29 the zero-fill rule was added to definitions.py and calendar_shift.py, which this "
    "script uses. No result was read.",
    "2026-09-25 14:54 UTC: first real run (freeze de6958d7), re-run 15:04 (freeze 553c3904); same outcome.",
    "2026-09-26 re-run after review under a new freeze; the design block (what the fixed effects remove, the "
    "one-sided bound, power at the mark, the minimum detectable effect, the crop-year totals) was added beside "
    "the verdict. Pass marks and definitions unchanged.",
]
TH = GATE["threshold"]
YEARS = [int(c[:4]) for c in CROP_YEARS]
EVENT = 2023


def crop_year_area(m: pd.DataFrame) -> pd.DataFrame:
    m = m.copy()
    m["crop_year"] = np.where(m["month"] >= 10, m["year"], m["year"] - 1)
    g = m.groupby(["bps_code", "crop_year"]).agg(ha=("ha", "sum"), months=("month", "size"),
                                                 usable=("benchmark_usable", "all")).reset_index()
    return g[(g["months"] == 12) & g["crop_year"].isin(YEARS)]


def jan_apr_area(m: pd.DataFrame) -> pd.DataFrame:
    """The main harvest (BPS subround I, January-April) of crop year y/y+1, i.e. of year y+1."""
    g = m[m["month"].isin(MAIN_HARVEST_MONTHS)].groupby(["bps_code", "year"]).agg(
        ha_jan_apr=("ha", "sum"), months=("month", "size")).reset_index()
    g = g[g["months"] == len(MAIN_HARVEST_MONTHS)]
    g["crop_year"] = g["year"] - 1
    return g[["bps_code", "crop_year", "ha_jan_apr"]]


def two_way_demean(d: pd.DataFrame, cols: list[str], i="bps_code", t="crop_year", iters=200) -> pd.DataFrame:
    out = d[cols].astype(float).copy()
    for _ in range(iters):
        prev = out.copy()
        out -= out.groupby(d[i]).transform("mean")
        out -= out.groupby(d[t]).transform("mean")
        if (out - prev).abs().to_numpy().max() < 1e-12:
            break
    return out


def conley_se(x: np.ndarray, e: np.ndarray, xy: np.ndarray, reg: np.ndarray, yr: np.ndarray, km: float) -> float:
    """SE of a single partialled-out coefficient: pairs within km in the same year, or the same
    regency in any year, count as correlated (uniform kernel)."""
    d = np.sqrt(((xy[:, None, :] - xy[None, :, :]) ** 2).sum(-1))
    k = ((d <= km) & (yr[:, None] == yr[None, :])) | (reg[:, None] == reg[None, :])
    u = x * e
    meat = float(u @ k.astype(float) @ u)
    bread = float(x @ x)
    return float(np.sqrt(meat) / bread)


def fit(panel: pd.DataFrame, xcol: str, km: float) -> dict:
    dm = two_way_demean(panel, ["y", xcol])
    x, y = dm[xcol].to_numpy(), dm["y"].to_numpy()
    b = float(x @ y / (x @ x))
    e = y - b * x
    se = conley_se(x, e, panel[["cx", "cy"]].to_numpy(), panel["bps_code"].to_numpy(),
                   panel["crop_year"].to_numpy(), km)
    t = b / se
    return {"beta": b, "pct_per_10d": 100 * b, "se": se, "t": t, "p_one_sided": float(stats.norm.cdf(t)),
            "n": int(len(panel)), "regencies": int(panel["bps_code"].nunique())}


def iv_fit(panel: pd.DataFrame, km: float) -> dict:
    dm = two_way_demean(panel, ["y", "x", "z"])
    x, y, z = dm["x"].to_numpy(), dm["y"].to_numpy(), dm["z"].to_numpy()
    first = float(z @ x / (z @ z))
    ez = x - first * z
    f_se = conley_se(z, ez, panel[["cx", "cy"]].to_numpy(), panel["bps_code"].to_numpy(),
                     panel["crop_year"].to_numpy(), km)
    b = float(z @ y / (z @ x))
    e = y - b * x
    # IV sandwich for one regressor: se = sqrt(z' K z e e) / |z'x|
    se = conley_se(z, e, panel[["cx", "cy"]].to_numpy(), panel["bps_code"].to_numpy(),
                   panel["crop_year"].to_numpy(), km) * float(z @ z) / abs(float(z @ x))
    return {"beta": b, "pct_per_10d": 100 * b, "se": se, "p_one_sided": float(stats.norm.cdf(b / se)),
            "first_stage_coef": first, "first_stage_t": first / f_se}


def placebo(panel: pd.DataFrame) -> dict:
    pre = panel[panel["crop_year"] < EVENT].copy()
    ev = panel[panel["crop_year"] == EVENT].set_index("bps_code")["x"]
    pre["yd"] = two_way_demean(pre, ["y"])["y"].to_numpy()
    slopes = {}
    for label in PLACEBO_YEARS:
        g = pre[pre["crop_year"] == int(label[:4])].set_index("bps_code")
        xv = ev.reindex(g.index)
        ok = xv.notna()
        xc = xv[ok] - xv[ok].mean()
        slopes[label] = float((xc * g.loc[ok, "yd"]).sum() / (xc ** 2).sum())
    return {"slopes": slopes, "mean_beta": float(np.mean(list(slopes.values())))}


def build_panel(col: str = "onset_days") -> pd.DataFrame:
    m = panel_months()
    keep = keep_regencies(m)
    area = crop_year_area(m[m["bps_code"].isin(keep)])
    on = pd.read_parquet(DATA / "onset.parquet")
    an = anomalies(on, col)                                            # seasons x regencies, days
    x = an.stack().rename("anom_days").reset_index().rename(columns={"season": "crop_year"})
    p = area.merge(x, on=["bps_code", "crop_year"])
    p = p.merge(jan_apr_area(m[m["bps_code"].isin(keep)]), on=["bps_code", "crop_year"], how="left")
    p["y"] = np.log(p["ha"])
    p["y_jan_apr"] = np.log(p["ha_jan_apr"].where(p["ha_jan_apr"] > 0))
    p["x"] = p["anom_days"] / 10.0
    # predicted exposure: slope of anomaly on season Nino 3.4 over 1981/82-2017/18, times Nino
    e = pd.read_parquet(DATA / "inputs" / "enso.parquet")
    idx, month = NINO_FOR_SEASON
    nino = e[(e["index"] == idx) & (e["month"] == month)].set_index("year")["value"].astype(float)
    hist = an.loc[EXPOSURE_FIT_SEASONS[0]:EXPOSURE_FIT_SEASONS[1]]
    nx = nino.reindex(hist.index)
    sens = ((hist.sub(hist.mean())).mul(nx - nx.mean(), axis=0).sum() / ((nx - nx.mean()) ** 2).sum()) / 10.0
    p["z"] = p["bps_code"].map(sens) * p["crop_year"].map(nino)
    xy = centroids(sorted(p["bps_code"].unique()))
    cxy = pd.DataFrame(xy, index=sorted(p["bps_code"].unique()), columns=["cx", "cy"])
    return p.join(cxy, on="bps_code")


def main() -> None:
    p = build_panel()
    p.to_parquet(DATA / "panel.parquet", index=False)
    main_fit = fit(p, "x", CONLEY_KM)
    plc = placebo(p)
    loss, placebo_loss = -main_fit["beta"], -plc["mean_beta"]
    clauses = [
        {"clause": "loss >= 0.5% per 10 days late", "value": main_fit["pct_per_10d"],
         "threshold": -TH["min_effect_pct_per_10d"], "met": bool(main_fit["pct_per_10d"] <= -TH["min_effect_pct_per_10d"])},
        {"clause": "one-sided p < 0.05 (Conley 100 km)", "value": main_fit["p_one_sided"], "threshold": TH["p"],
         "met": bool(main_fit["p_one_sided"] < TH["p"])},
        {"clause": "placebo under half the loss", "value": placebo_loss / loss if loss > 0 else None,
         "threshold": TH["placebo_ratio_max"],
         "met": bool(loss > 0 and placebo_loss < TH["placebo_ratio_max"] * loss)},
    ]
    for c in clauses:
        c["pass"] = c["met"]
    sens = {f"conley_{int(k)}km": fit(p, "x", k) for k in CONLEY_SENSITIVITY_KM}
    sens["iv_predicted_exposure"] = iv_fit(p, CONLEY_KM)
    p40 = build_panel("onset40_days")
    sens["onset_40mm"] = fit(p40, "x", CONLEY_KM)
    sens["without_unusable_cells"] = fit(p[p["usable"]], "x", CONLEY_KM)
    # the second outcome (proposal, phase 3): timing. Not a gate; the outlook uses it.
    pj = p.dropna(subset=["y_jan_apr"]).assign(y=lambda d: d["y_jan_apr"])
    timing = {"jan_apr_area": fit(pj, "x", CONLEY_KM),
              "note": "log January-April harvested area on the same onset anomaly; descriptive, not a check"}
    # What the design can and cannot see (descriptive). Crop-year fixed effects remove the Java-wide
    # swing of each season, so beta compares regencies within a year: later than the rest of Java
    # that year, against earlier. The totals by crop year are the part the design cannot see.
    z = stats.norm.ppf(1 - ALPHA)
    dm = two_way_demean(p, ["x"])["x"]
    bound = main_fit["beta"] - z * main_fit["se"]
    need = -TH["min_effect_pct_per_10d"] / 100
    power = float(stats.norm.cdf((-z * main_fit["se"] - need) / main_fit["se"]))   # P(reject) if the true loss is the mark
    totals = p.groupby("crop_year")["ha"].sum()
    design = {"sd_onset_raw_10d": float(p["x"].std()), "sd_onset_after_fe_10d": float(dm.std()),
              "variance_removed_share": float(1 - dm.var() / p["x"].var()),
              "one_sided_95_bound_pct": 100 * bound, "power_at_mark": power,
              "mde_pct": 100 * (z + stats.norm.ppf(0.80)) * main_fit["se"],
              "area_by_crop_year_mha": {int(k): round(float(v) / 1e6, 4) for k, v in totals.items()},
              "mean_anomaly_by_year_days": {int(k): round(float(v), 1)
                                            for k, v in p.groupby("crop_year")["anom_days"].mean().items()},
              "note": "within-year, between-regency test; the Java-wide change from year to year is absorbed"}
    rec = {"id": "G-K3a", "name": GATE["name"], "kind": GATE["kind"], "rule": GATE["rule"],
           "status": "pass" if all(c["pass"] for c in clauses) else "fail", "clauses": clauses,
           "design": design, "run_history": RUN_HISTORY,
           "primary": main_fit, "placebo": plc, "sensitivity": sens, "timing": timing, "alpha": ALPHA,
           "outcome": "log harvested area, October-September (BPS KSA)"}
    (DATA / "check_G-K3a.json").write_text(json.dumps(rec, indent=1))
    print(f"  effect {main_fit['pct_per_10d']:.2f}% per 10 days, se {100 * main_fit['se']:.2f}, "
          f"p {main_fit['p_one_sided']:.4f}, n {main_fit['n']} ({main_fit['regencies']} regencies)")
    print(f"  placebo mean {100 * plc['mean_beta']:.2f}% per 10 days {plc['slopes']}")
    print(f"  timing: January-April area {timing['jan_apr_area']['pct_per_10d']:.2f}% per 10 days")
    print(f"  G-K3a {rec['status']}; " + "; ".join(f"{k} {v['pct_per_10d']:.2f}% p {v['p_one_sided']:.3f}"
                                                   for k, v in sens.items()))


if __name__ == "__main__":
    main()
