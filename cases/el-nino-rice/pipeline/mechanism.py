"""G-K1: do late rains on Java follow a warm Pacific? 45 seasons, 1981/82-2025/26.

Three sub-clauses, all pre-registered (config.GATES, G-K1):
  1. the paddy-weighted, detrended Java onset anomaly correlates with July-September Nino 3.4 at
     Spearman rho >= 0.5;
  2. leave-one-year-out, a line on Nino 3.4 predicts that anomaly with a mean absolute error at
     least 20% below climatology's;
  3. regency by regency, rho >= 0.3 in at least 60% of regencies.
Each is tested one-sided by permutation of Nino 3.4 across seasons (the same permutation for
every regency, so their shared weather is kept), Holm-adjusted across the three. A sub-clause
passes when its threshold is met and its adjusted p < 0.05 (definitions.SUBCLAUSE_PASS).

The same numbers are computed under the rice case's 40 mm rule, as the sensitivity.
Writes data/check_G-K1.json.
"""

from __future__ import annotations

import json
import sys

import numpy as np
import pandas as pd

from config import ALPHA, CLIMATE_NORMAL, DATA, GATES, MIN_CITY_PADDY_HA
from definitions import (DETREND_CENTRE, ELIGIBLE_USABLE_ONLY, NINO_BASES, NINO_FOR_SEASON, NINO_SOURCE,
                         NO_DISTINCT_ONSET_SHARE, PERMUTATIONS, SEED)

GATE = next(g for g in GATES if g["id"] == "G-K1")
TH = GATE["threshold"]
FIRST, LAST = 1981, 2025


def nino_by_season(basis: str = "psl") -> pd.Series:
    """July-September Nino 3.4 per season on one basis (definitions.NINO_SOURCE); psl is the primary."""
    idx, month = NINO_FOR_SEASON
    if basis == "psl":
        e = pd.read_parquet(DATA / "inputs" / "enso.parquet")
        e = e[(e["index"] == idx) & (e["month"] == month)]
    else:
        e = pd.read_parquet(DATA / "oni_bases.parquet")
        e = e[(e["basis"] == basis) & (e["month"] == month)]
    return e.set_index("year")["value"].astype(float)


def eligible(on: pd.DataFrame) -> pd.DataFrame:
    """Java regencies with a distinct onset and enough paddy (definitions)."""
    normal = on[on["season"].between(*CLIMATE_NORMAL)]
    wet = normal.groupby("bps_code")["at_window_start"].apply(lambda s: s.fillna(False).astype(bool).mean())
    ky = pd.read_parquet(DATA / "inputs" / "bps_kab_year.parquet")
    ky = ky[ky["region"].astype(str) != ky["region"].astype(str).str[:2] + "00"]
    if ELIGIBLE_USABLE_ONLY:                            # definitions: the rice case's audit flags
        ky = ky[ky["benchmark_usable"].astype(bool)]
    harvested = ky.groupby(ky["region"].astype(str))["ha"].mean()
    regs = on.drop_duplicates("bps_code").set_index("bps_code")
    size = harvested.reindex(regs.index)
    size_basis = pd.Series(np.where(size.notna(), "bps_harvested", "mapped_paddy"), index=regs.index)
    size = size.fillna(regs["paddy_ha_mapped"])         # no BPS table (Banten, DIY, DKI): mapped paddy
    keep = regs[regs["java"] & (wet.reindex(regs.index) < NO_DISTINCT_ONSET_SHARE) & (size >= MIN_CITY_PADDY_HA)]
    out = regs.assign(no_distinct_onset=wet.reindex(regs.index) >= NO_DISTINCT_ONSET_SHARE,
                      paddy_size_ha=size, size_basis=size_basis, in_check=regs.index.isin(keep.index))
    return out


def anomalies(on: pd.DataFrame, col: str, drop: int | None = None) -> pd.DataFrame:
    """Onset minus the 1991-2020 normal, the linear trend removed about the normal's centre.
    `drop` leaves a season out of both fits (leave-one-year-out)."""
    w = on.pivot(index="season", columns="bps_code", values=col).loc[FIRST:LAST].astype(float)
    fit = w.drop(index=drop) if drop is not None else w
    normal = fit.loc[CLIMATE_NORMAL[0]:CLIMATE_NORMAL[1]].mean()
    a = w - normal
    af = a.drop(index=drop) if drop is not None else a
    t = af.index.to_numpy(float) - DETREND_CENTRE
    slope = (af.mul(t, axis=0).sum() - t.sum() * af.mean()) / ((t ** 2).sum() - t.sum() ** 2 / len(t))
    return a - np.outer(w.index.to_numpy(float) - DETREND_CENTRE, slope.to_numpy())


def java_index(a: pd.DataFrame, weights: pd.Series) -> pd.Series:
    w = weights.reindex(a.columns).fillna(0.0)
    return (a * w).sum(axis=1) / w.sum()


def spearman(x, y) -> float:
    # As plain arrays: a season-indexed Series against a 0..n array aligns on the index, finds no
    # overlap and returns NaN. That is what the first run (freeze de6958d7) did; see RUN_HISTORY.
    x = np.asarray(x, dtype=float)
    y = np.asarray(y, dtype=float)
    return float(pd.Series(x).rank().corr(pd.Series(y).rank()))


RUN_HISTORY = [
    "first run 2026-09-25 14:45 UTC (freeze de6958d7): Java rho and every regency rho came out NaN "
    "because spearman() aligned a season-indexed Series with a 0..n array; the NaN also made the "
    "permutation p meaningless. Fixed (plain arrays) and re-run under a new freeze; thresholds, "
    "definitions and inputs unchanged. The LOYO gain did not use spearman() and was unaffected.",
    "re-run 2026-09-26 after review: eligibility now uses only BPS rows the rice case marked usable "
    "(definitions.ELIGIBLE_USABLE_ONLY), which removes Kota Tegal and Kota Salatiga (both wrongly admitted "
    "by Central Java's defective 2024-25 cells); the ONI source is recorded (PSL, definitions.NINO_SOURCE) and "
    "the check is repeated on CPC's ERSST v6 ONI and on RONI as sensitivities that decide nothing. Pass marks "
    "and the primary basis are unchanged.",
]
BASIS_PERMUTATIONS = 999          # the basis sensitivities decide nothing; their p-values are for reference


def loyo(on, col, keep_codes, weights, nino) -> dict:
    seasons = list(range(FIRST, LAST + 1))
    e_model, e_clim = [], []
    for h in seasons:
        a = anomalies(on, col, drop=h)[keep_codes]
        j = java_index(a, weights)
        tr = j.drop(index=h)
        x = nino.reindex(tr.index).to_numpy()
        b = np.polyfit(x, tr.to_numpy(), 1)
        e_model.append(abs(j[h] - np.polyval(b, nino[h])))
        e_clim.append(abs(j[h] - tr.mean()))
    return {"mae_model": float(np.mean(e_model)), "mae_climatology": float(np.mean(e_clim)),
            "gain": float(1 - np.mean(e_model) / np.mean(e_clim)),
            "errors": {"model": e_model, "climatology": e_clim}}


def gain_fast(j: pd.Series, x: np.ndarray) -> float:
    """LOYO gain for a fixed index (used under permutation, where refitting the normal per
    fold would cost 10,000 x 45 fits; the observed gain above does refit)."""
    y = j.to_numpy()
    n = len(y)
    em, ec = [], []
    for h in range(n):
        m = np.ones(n, bool)
        m[h] = False
        b = np.polyfit(x[m], y[m], 1)
        em.append(abs(y[h] - np.polyval(b, x[h])))
        ec.append(abs(y[h] - y[m].mean()))
    return 1 - np.mean(em) / np.mean(ec)


def holm(p: list[float]) -> list[float]:
    order = np.argsort(p)
    adj = np.empty(len(p))
    run = 0.0
    for rank, i in enumerate(order):
        run = max(run, (len(p) - rank) * p[i])
        adj[i] = min(1.0, run)
    return adj.tolist()


def evaluate(on: pd.DataFrame, col: str, regs: pd.DataFrame, nino: pd.Series, perms: int) -> dict:
    keep = regs.index[regs["in_check"]].tolist()
    weights = regs["paddy_ha_mapped"]
    a = anomalies(on, col)[keep]
    j = java_index(a, weights)
    x = nino.reindex(j.index).to_numpy()
    rho = spearman(j, x)
    reg_rho = {c: spearman(a[c], x) for c in keep}
    share = float(np.mean([r >= TH["regency_rho"] for r in reg_rho.values()]))
    lo = loyo(on, col, keep, weights, nino)
    g_obs = gain_fast(j, x)
    rng = np.random.default_rng(SEED)
    ranks = a.rank()
    null_rho, null_share, null_gain = [], [], []
    for _ in range(perms):
        xp = rng.permutation(x)
        null_rho.append(spearman(j, xp))
        rp = ranks.corrwith(pd.Series(xp, index=a.index).rank())
        null_share.append(float((rp >= TH["regency_rho"]).mean()))
        null_gain.append(gain_fast(j, xp))
    p = [(1 + np.sum(np.array(null_rho) >= rho)) / (perms + 1),
         (1 + np.sum(np.array(null_gain) >= g_obs)) / (perms + 1),
         (1 + np.sum(np.array(null_share) >= share)) / (perms + 1)]
    adj = holm(p)
    clauses = [
        {"clause": "Java rho", "value": rho, "threshold": TH["rho"], "met": rho >= TH["rho"], "p": p[0], "p_holm": adj[0]},
        {"clause": "LOYO gain over climatology", "value": lo["gain"], "threshold": TH["loyo_mae_gain"],
         "met": lo["gain"] >= TH["loyo_mae_gain"], "p": p[1], "p_holm": adj[1],
         "note": "p from permutations of a fixed-normal LOYO; the value refits the normal and trend in every fold"},
        {"clause": "share of regencies with rho >= 0.3", "value": share, "threshold": TH["regency_share"],
         "met": share >= TH["regency_share"], "p": p[2], "p_holm": adj[2]},
    ]
    for c in clauses:
        c["pass"] = bool(c["met"] and c["p_holm"] < ALPHA)
        c["met"] = bool(c["met"])
    sub = on[on["bps_code"].isin(keep) & on["season"].between(FIRST, LAST)]
    censored = int((sub["status"] == "censored").sum() if col == "onset_days" else sub["censored40"].astype(bool).sum())
    return {"clauses": clauses, "pass": all(c["pass"] for c in clauses), "regencies": len(keep),
            "censored_regency_seasons": censored,
            "java_index": {int(s): round(float(v), 1) for s, v in j.items()},
            "nino": {int(s): float(v) for s, v in nino.reindex(j.index).items()},
            "regency_rho": {c: round(r, 3) for c, r in reg_rho.items()},
            "loyo": {k: v for k, v in lo.items() if k != "errors"}}


def main() -> None:
    on = pd.read_parquet(DATA / "onset.parquet")
    summary = json.loads((DATA / "onset.json").read_text())
    if summary.get("area_only_run") or summary["weights"].get("paddy", 0) == 0:
        raise SystemExit("onset.parquet was built without paddy weights; G-K1 is defined on paddy weights")
    perms = int(sys.argv[1]) if len(sys.argv) > 1 else PERMUTATIONS
    regs = eligible(on)
    nino = nino_by_season()
    primary = evaluate(on, "onset_days", regs, nino, perms)
    sens = evaluate(on, "onset40_days", regs, nino, perms)
    bases = {}
    for b in NINO_BASES[1:]:
        r = evaluate(on, "onset_days", regs, nino_by_season(b), min(perms, BASIS_PERMUTATIONS))
        bases[b] = {"pass": r["pass"], "clauses": r["clauses"], "regencies": r["regencies"],
                    "nino": r["nino"], "source": NINO_SOURCE[b]}
    drop = regs.index[regs["java"] & ~regs["in_check"]]
    rec = {"id": "G-K1", "name": GATE["name"], "kind": GATE["kind"], "rule": GATE["rule"],
           "status": "pass" if primary["pass"] else "fail", "primary": primary, "sensitivity_40mm": sens,
           "sensitivity_basis": bases, "nino_source": NINO_SOURCE["psl"],
           "permutations": perms, "basis_permutations": min(perms, BASIS_PERMUTATIONS), "run_history": RUN_HISTORY,
           "excluded_detail": {c: {"name": regs.loc[c, "name"], "size_ha": round(float(regs.loc[c, "paddy_size_ha"]), 1),
                                   "size_basis": regs.loc[c, "size_basis"],
                                   "no_distinct_onset": bool(regs.loc[c, "no_distinct_onset"])} for c in drop},
           "excluded": {"no_distinct_onset": regs.index[regs["java"] & regs["no_distinct_onset"]].tolist(),
                        "too_little_paddy": regs.index[regs["java"] & ~regs["no_distinct_onset"]
                                                       & (regs["paddy_size_ha"] < MIN_CITY_PADDY_HA)].tolist()}}
    (DATA / "check_G-K1.json").write_text(json.dumps(rec, indent=1, default=float))
    for c in primary["clauses"]:
        print(f"  {c['clause']}: {c['value']:.3f} (>= {c['threshold']}), p_holm {c['p_holm']:.4f} -> "
              f"{'pass' if c['pass'] else 'fail'}")
    print(f"  G-K1 {rec['status']}; 40 mm rule: {'pass' if sens['pass'] else 'fail'}")


if __name__ == "__main__":
    main()
