"""G-K2: did the 2023/24 main harvest come later, and later where the rains came later?

Per regency of West and East Java (config.PANEL_PROVINCES; BPS KSA harvested area by month), the
main-season harvest centre is the area-weighted mean month over January-June
(definitions.HARVEST_CENTRE_MONTHS). Its ENSO-neutral normal is the regency's level at ONI = 0
in a pooled line over the other six crop years (definitions.CALENDAR_NINO).

Two sub-clauses, pre-registered:
  1. the centre is >= 2 weeks later than normal in >= 60% of regencies (the rule states no test;
     the threshold alone decides, definitions.UNTESTED_CLAUSE);
  2. the shift correlates with the regency's 2023/24 onset anomaly at Spearman rho >= 0.3,
     p < 0.05 against Moran spectral randomization of the onset map (definitions.SPATIAL_K).

Writes data/check_G-K2.json and data/harvest_centre.parquet (every regency and crop year).
"""

from __future__ import annotations

import json
import sys

import numpy as np
import pandas as pd

from config import ALPHA, CROP_YEARS, DATA, GATES, MIN_CITY_PADDY_HA, PANEL_PROVINCES
from definitions import (CALENDAR_NINO, HARVEST_CENTRE_MONTHS, HARVEST_CENTRE_SENSITIVITY, PERMUTATIONS,
                         SEED, SPATIAL_K, ZERO_FILL_TOLERANCE_HA)
from mechanism import anomalies

GATE = next(g for g in GATES if g["id"] == "G-K2")
RUN_HISTORY = [
    "2026-09-25 08:28 UTC, before the check's first real run: a test run with 99 permutations on an onset table "
    "built with area weights only, output sent to /dev/null and the check JSON deleted; the panel's shape was "
    "inspected (385 rows, 14 regency-years missing). At 08:29 the zero-fill rule for months the BPS API leaves out "
    "(definitions.ZERO_FILL_TOLERANCE_HA) was added to definitions.py and to this script. No result was read.",
    "2026-09-25 14:54 UTC: first real run (freeze de6958d7), re-run 15:04 (freeze 553c3904); same outcome.",
    "2026-09-26 re-run after review under a new freeze; the descriptive peak-month shares and the share of "
    "regencies later than normal were added beside the verdict. Pass marks and definitions unchanged.",
    "2026-11-19 re-run under a new freeze, after October 2026's final rain was added, on a different computer. The "
    "onsets this check reads did not change, and neither did its outcome, but the second clause's probability moved "
    "from 0.2783 to 0.2794. Four of the map patterns the surrogates are built from share one eigenvalue, so that set "
    "is not unique, and another computer's linear-algebra library returns a different one; the same seed then draws "
    "different surrogates. The move is within the test's own sampling error (about 0.0045 either way with 9,999 "
    "surrogates). Pass marks, definitions and inputs unchanged.",
]
TH = GATE["threshold"]
WEEKS_PER_MONTH = 30.44 / 7
EVENT = 2023


def panel_months() -> pd.DataFrame:
    """Regency x month harvested area, absent months filled with zero only where the published
    annual total confirms they are nil (definitions.ZERO_FILL_TOLERANCE_HA)."""
    raw = pd.read_parquet(DATA / "inputs" / "bps_kab_month.parquet")
    raw = raw[(~raw["is_province_row"]) & raw["province"].isin(PANEL_PROVINCES)].copy()
    raw["bps_code"] = raw["region"].astype(str)
    annual = raw[raw["month"] == 0].set_index(["bps_code", "year"])["ha"]
    m = raw[raw["month"].between(1, 12)].copy()
    m["zero_filled"] = False
    add = []
    for (code, y), g in m.groupby(["bps_code", "year"]):
        absent = sorted(set(range(1, 13)) - set(g["month"]))
        if not absent or (code, y) not in annual.index:
            continue
        if abs(float(annual[(code, y)]) - float(g["ha"].sum())) <= ZERO_FILL_TOLERANCE_HA:
            base = g.iloc[0]
            add += [{**base.to_dict(), "month": k, "ha": 0.0, "zero_filled": True} for k in absent]
    if add:
        m = pd.concat([m, pd.DataFrame(add)], ignore_index=True)
    return m


def keep_regencies(m: pd.DataFrame) -> list[str]:
    yearly = m.groupby(["bps_code", "year"])["ha"].sum().groupby("bps_code").mean()
    return sorted(yearly.index[yearly >= MIN_CITY_PADDY_HA])


def centres(m: pd.DataFrame, months: tuple[int, ...]) -> pd.DataFrame:
    rows = []
    for y in (int(c[:4]) for c in CROP_YEARS):
        g = m[(m["year"] == y + 1) & m["month"].isin(months)]
        usable = g.groupby("bps_code")["benchmark_usable"].all()
        c = g.groupby("bps_code").apply(lambda d: np.average(d["month"], weights=d["ha"]) if d["ha"].sum() > 0
                                        else np.nan, include_groups=False)
        rows.append(pd.DataFrame({"bps_code": c.index, "crop_year": y, "centre_month": c.to_numpy(),
                                  "usable": usable.reindex(c.index).to_numpy()}))
    return pd.concat(rows, ignore_index=True)


def normal_shift(c: pd.DataFrame, nino: pd.Series, plain: bool = False) -> pd.Series:
    """2023/24 centre minus the regency's ENSO-neutral normal, in weeks."""
    other = c[c["crop_year"] != EVENT].dropna(subset=["centre_month"])
    if plain:
        normal = other.groupby("bps_code")["centre_month"].mean()
    else:
        x = nino.reindex(other["crop_year"]).to_numpy()
        # regency fixed effects + one common slope on ONI: demean within regency, fit the slope
        dx = x - other.assign(x=x).groupby("bps_code")["x"].transform("mean").to_numpy()
        dy = (other["centre_month"] - other.groupby("bps_code")["centre_month"].transform("mean")).to_numpy()
        b = float((dx * dy).sum() / (dx ** 2).sum())
        normal = other.assign(r=other["centre_month"] - b * x).groupby("bps_code")["r"].mean()
    event = c[c["crop_year"] == EVENT].set_index("bps_code")["centre_month"]
    return ((event - normal) * WEEKS_PER_MONTH).dropna()


def msr_surrogates(xy: np.ndarray, v: np.ndarray, n: int, rng) -> np.ndarray:
    """Moran spectral randomization: surrogates of v with its spatial autocorrelation kept."""
    k = len(v)
    d = np.sqrt(((xy[:, None, :] - xy[None, :, :]) ** 2).sum(-1))
    np.fill_diagonal(d, np.inf)
    a = np.zeros((k, k))
    nn = np.argsort(d, axis=1)[:, :SPATIAL_K]
    a[np.repeat(np.arange(k), SPATIAL_K), nn.ravel()] = 1
    w = np.maximum(a, a.T)
    h = np.eye(k) - 1 / k
    vals, vecs = np.linalg.eigh(h @ w @ h)
    vecs = vecs[:, np.abs(vals) > 1e-9]
    mu = v.mean()
    coef = vecs.T @ (v - mu)
    signs = rng.choice([-1.0, 1.0], size=(n, len(coef)))
    return mu + (signs * coef) @ vecs.T


def centroids(codes: list[str]) -> np.ndarray:
    import geopandas as gpd

    g = gpd.read_parquet(DATA / "inputs" / "adm2.parquet")
    g["bps_code"] = g["bps_code"].astype(str)
    g = g.set_index("bps_code").loc[codes].to_crs(32749)          # UTM 49S: distances across Java within 0.4%
    c = g.geometry.centroid
    return np.c_[c.x.to_numpy(), c.y.to_numpy()] / 1000.0


def main() -> None:
    perms = int(sys.argv[1]) if len(sys.argv) > 1 else PERMUTATIONS
    m = panel_months()
    keep = keep_regencies(m)
    m = m[m["bps_code"].isin(keep)]
    e = pd.read_parquet(DATA / "inputs" / "enso.parquet")
    idx, month = CALENDAR_NINO
    nino = e[(e["index"] == idx) & (e["month"] == month)].set_index("year")["value"].astype(float)
    c = centres(m, HARVEST_CENTRE_MONTHS)
    c.to_parquet(DATA / "harvest_centre.parquet", index=False)
    shift = normal_shift(c, nino)
    on = pd.read_parquet(DATA / "onset.parquet")
    onset_anom = anomalies(on, "onset_days").loc[EVENT]
    codes = [k for k in shift.index if k in onset_anom.index]
    s, o = shift.loc[codes].to_numpy(), onset_anom.loc[codes].to_numpy()
    share = float(np.mean(s >= TH["weeks_late"]))
    rho = float(pd.Series(s).rank().corr(pd.Series(o).rank()))
    rng = np.random.default_rng(SEED)
    sur = msr_surrogates(centroids(codes), o, perms, rng)
    rs = pd.Series(s).rank().to_numpy()
    null = np.array([np.corrcoef(rs, pd.Series(x).rank().to_numpy())[0, 1] for x in sur])
    p = float((1 + np.sum(null >= rho)) / (perms + 1))
    clauses = [
        {"clause": ">= 2 weeks later in >= 60% of regencies", "value": share, "threshold": TH["regency_share"],
         "met": bool(share >= TH["regency_share"]), "p": None, "pass": bool(share >= TH["regency_share"]),
         "note": "no test stated by the rule; the threshold alone decides"},
        {"clause": "shift follows the onset anomaly", "value": rho, "threshold": TH["rho"],
         "met": bool(rho >= TH["rho"]), "p": p, "p_holm": p, "pass": bool(rho >= TH["rho"] and p < TH["p"])},
    ]
    sens = {}
    for months in HARVEST_CENTRE_SENSITIVITY:
        sh = normal_shift(centres(m, months), nino)
        sens[f"months {months[0]}-{months[-1]}"] = {"share_2wk": float(np.mean(sh >= TH["weeks_late"])),
                                                     "median_weeks": float(sh.median())}
    shp = normal_shift(c, nino, plain=True)
    sens["plain mean of other years"] = {"share_2wk": float(np.mean(shp >= TH["weeks_late"])),
                                         "median_weeks": float(shp.median())}
    # descriptive, not a clause: where in January-June the West+East Java harvest fell, by month
    agg = m[m["month"].isin(HARVEST_CENTRE_MONTHS)].groupby(["year", "month"])["ha"].sum().unstack()
    shares = agg.div(agg.sum(axis=1), axis=0)
    shares.index = shares.index - 1                          # crop year y/y+1 is labelled y
    ev_share = shares.loc[EVENT]
    other = shares.drop(index=EVENT).loc[[int(c[:4]) for c in CROP_YEARS if int(c[:4]) != EVENT]]
    agg_centre = (agg.mul(agg.columns, axis=1).sum(axis=1) / agg.sum(axis=1))
    agg_centre.index = agg_centre.index - 1
    descriptive = {"month_share_event": {int(k): round(float(v), 4) for k, v in ev_share.items()},
                   "month_share_other_mean": {int(k): round(float(v), 4) for k, v in other.mean().items()},
                   "aggregate_centre_month": {int(k): round(float(v), 3) for k, v in agg_centre.items()
                                              if int(k) in [int(c[:4]) for c in CROP_YEARS]},
                   "calendar_oni": {int(y): float(nino.get(y)) for y in (int(c[:4]) for c in CROP_YEARS)},
                   "note": "West and East Java together, harvested area by month; descriptive, not a clause"}
    rec = {"id": "G-K2", "name": GATE["name"], "kind": GATE["kind"], "rule": GATE["rule"],
           "status": "pass" if all(x["pass"] for x in clauses) else "fail", "clauses": clauses,
           "regencies": len(codes), "median_shift_weeks": float(np.median(s)),
           "share_later": float(np.mean(s > 0)), "later_count": int(np.sum(s > 0)),
           "descriptive": descriptive, "run_history": RUN_HISTORY,
           "shift_weeks": {k: round(float(v), 2) for k, v in shift.loc[codes].items()},
           "onset_anomaly_days": {k: round(float(v), 1) for k, v in onset_anom.loc[codes].items()},
           "sensitivity": sens, "permutations": perms,
           "unusable_cells": int((~c["usable"].astype(bool)).sum())}
    (DATA / "check_G-K2.json").write_text(json.dumps(rec, indent=1))
    for x in clauses:
        print(f"  {x['clause']}: {x['value']:.3f} (>= {x['threshold']}) p {x['p']} -> {'pass' if x['pass'] else 'fail'}")
    print(f"  G-K2 {rec['status']}; median shift {rec['median_shift_weeks']:.1f} weeks over {len(codes)} regencies; "
          f"sensitivity {sens}")


if __name__ == "__main__":
    main()
