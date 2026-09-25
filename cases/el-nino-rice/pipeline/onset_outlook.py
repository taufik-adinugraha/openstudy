"""When will the 2026/27 rains start? A range per regency, published before they do.

The proposal promised this ("the 2026 onset range is published before the rains"). For each
regency in G-K1, the detrended onset anomaly is regressed on season Nino 3.4 over 1981/82-2025/26;
the 2026/27 onset is that line at this season's Nino 3.4, put back on the regency's normal and
trend.

Revised after review (definitions, "Revision after review", 2026-09-26). The first issue (25
September) stays in the log as issued. This revision:
  * carries the line's own uncertainty at this season's Nino 3.4 (coefficient draws from their
    sampling distribution), beside the regency's leave-one-year-out errors and the error in this
    season's Nino 3.4;
  * repeats all of it on three ONI bases (definitions.NINO_BASES) and pools the draws;
  * shows any date after 31 March as "no onset by 31 March";
  * records, beside the ranges, how far outside the record the central dates are, and a curved
    (quadratic) Java-level line as descriptive only.
It is a straight line extended past every season on record: "80% range if the straight line holds".
It is not BMKG's forecast. G-K10 (config, amendment 2026-09-26) says how it will be scored.

This season's July-September Nino 3.4 is not an ONI until October, so it is estimated from NOAA's
weekly OISST values so far, calibrated to each basis over 1990-2025. Each issue is APPENDED to
data/outlook_onset_issues.json with its date and freeze digest, and never edited.
"""

from __future__ import annotations

import datetime as dt
import hashlib
import json

import numpy as np
import pandas as pd

from config import CLIMATE_NORMAL, DATA, OUTLOOK_RANGE, ROOT
from definitions import DETREND_CENTRE, NINO_BASES, NINO_SOURCE, OUTLOOK_CAP, OUTLOOK_DRAWS, SEED
from mechanism import FIRST, LAST, anomalies, eligible, java_index, nino_by_season

SEASON = 2026
AUG1 = dt.date(SEASON, 8, 1)
NEAREST = (2015, 1997)             # the two seasons nearest this one in July-September Nino 3.4


def season_nino(basis: str) -> dict:
    w = pd.read_parquet(DATA / "nino34_weekly.parquet")
    w["year"], w["month"] = w["week"].dt.year, w["week"].dt.month
    jas = w[w["month"].isin((7, 8, 9))].groupby("year")["anom"].agg(["mean", "size"])
    oni = nino_by_season(basis)
    hist = jas.loc[1990:SEASON - 1].join(oni.rename("oni"), how="inner")
    b = np.polyfit(hist["mean"], hist["oni"], 1)
    resid = hist["oni"] - np.polyval(b, hist["mean"])
    now = jas.loc[SEASON]
    # fewer weeks than a full season: the calibration residual understates the error, so the
    # spread of a partial-season mean around the full-season mean is added (from past years)
    last_week = w[w["year"] == SEASON]["week"].max()
    part = w[(w["month"].isin((7, 8, 9))) & (w["week"].dt.dayofyear <= last_week.dayofyear)]
    part_mean = part.groupby("year")["anom"].mean().loc[1990:SEASON - 1]
    extra = float((part_mean - jas.loc[1990:SEASON - 1, "mean"]).std())
    sd = float(np.sqrt(resid.std() ** 2 + (b[0] * extra) ** 2))
    rec_max = oni.loc[FIRST:LAST]
    top = rec_max.sort_values(ascending=False)
    return {"estimate": float(np.polyval(b, now["mean"])), "sd": sd, "weekly_mean_so_far": float(now["mean"]),
            "weeks": int(now["size"]), "through": str(last_week.date()), "calibration": [float(x) for x in b],
            "record_max": {"season": int(top.index[0]), "value": float(top.iloc[0])},
            "record_second": {"season": int(top.index[1]), "value": float(top.iloc[1])},
            "source": NINO_SOURCE[basis]}


def begun_so_far(codes: list[str]) -> tuple[dict, float]:
    """Regencies whose rains began from 1 August 2026 on the final + preliminary record, and the
    wettest dasarian any of them has had so far."""
    from config import ONSET_RULE

    d = pd.read_parquet(DATA / "regency_dasarian.parquet")
    pre = DATA / "chirps_prelim" / "regency_dasarian_prelim.parquet"
    if pre.exists():
        d = pd.concat([d, pd.read_parquet(pre)]).drop_duplicates(["bps_code", "year", "month", "das"], keep="last")
    d = d[(d["year"] == SEASON) & (d["month"] >= 8)].sort_values(["bps_code", "month", "das"])
    out = {}
    thr, follow = ONSET_RULE["dasarian_mm"], ONSET_RULE["following_dasarian"]
    for code, g in d.groupby("bps_code"):
        if code not in codes:
            continue
        v = g["mm"].to_numpy()
        hit = next((k for k in range(len(v) - follow) if np.isfinite(v[k:k + follow + 1]).all()
                    and (v[k:k + follow + 1] >= thr).all()), None)
        if hit is not None:
            r = g.iloc[hit]
            out[code] = str(dt.date(SEASON, int(r["month"]), (1, 11, 21)[int(r["das"]) - 1]))
    wettest = float(d[d["bps_code"].isin(codes)]["mm"].max())
    return out, wettest


def date_of(days: float) -> str:
    return str(AUG1 + dt.timedelta(days=float(days)))


def main() -> None:
    on = pd.read_parquet(DATA / "onset.parquet")
    regs = eligible(on)
    keep = regs.index[regs["in_check"]].tolist()
    rng = np.random.default_rng(SEED)
    w = on.pivot(index="season", columns="bps_code", values="onset_days").loc[FIRST:LAST, keep].astype(float)
    normal = w.loc[CLIMATE_NORMAL[0]:CLIMATE_NORMAL[1]].mean()
    a = anomalies(on, "onset_days")[keep]
    raw = w - normal                                    # anomaly before detrending
    trend = (raw - a).loc[LAST] / (LAST - DETREND_CENTRE)   # slope removed by anomalies()
    base = normal + trend * (SEASON - DETREND_CENTRE)
    cap = (dt.date(SEASON + 1, *map(int, OUTLOOK_CAP.split("-"))) - AUG1).days
    lo_q, hi_q = (1 - OUTLOOK_RANGE) / 2, 1 - (1 - OUTLOOK_RANGE) / 2

    sims = {c: [] for c in keep}
    per_basis, nearest = {}, {s: [] for s in NEAREST}
    for basis in NINO_BASES:
        nn = season_nino(basis)
        x = nino_by_season(basis).reindex(a.index).to_numpy()
        xn = rng.normal(nn["estimate"], nn["sd"], OUTLOOK_DRAWS)
        central_b = []
        for c in keep:
            y = a[c].to_numpy()
            X = np.c_[np.ones(len(x)), x]
            coef, *_ = np.linalg.lstsq(X, y, rcond=None)
            res = y - X @ coef
            cov = (res @ res / (len(y) - 2)) * np.linalg.inv(X.T @ X)
            loyo = []
            for h in range(len(y)):
                m = np.ones(len(y), bool)
                m[h] = False
                bh = np.polyfit(x[m], y[m], 1)
                loyo.append(y[h] - np.polyval(bh, x[h]))
                if basis == "psl" and int(a.index[h]) in nearest:
                    nearest[int(a.index[h])].append(-loyo[-1])       # predicted minus actual, days
            cd = rng.multivariate_normal(coef, cov, OUTLOOK_DRAWS)
            sims[c].append(base[c] + cd[:, 0] + cd[:, 1] * xn + rng.choice(np.array(loyo), OUTLOOK_DRAWS))
            central_b.append(float(coef[0] + coef[1] * nn["estimate"] + base[c] - normal[c]))
        per_basis[basis] = {**nn, "median_days_later_central": float(np.median(central_b))}

    rows, later, own_latest, months = {}, [], 0, {}
    latest = w.max()
    for c in keep:
        sim = np.concatenate(sims[c])
        q = np.quantile(sim, [lo_q, 0.5, hi_q])
        hi_capped, central_capped = bool(q[2] > cap), bool(q[1] > cap)
        r = {"name": regs.loc[c, "name"], "province": regs.loc[c, "province"],
             "normal": date_of(normal[c]),
             "central": date_of(min(q[1], cap)), "central_capped": central_capped,
             "range": [date_of(min(q[0], cap)), date_of(min(q[2], cap))], "hi_capped": hi_capped,
             "days_later_than_normal": round(float(q[1] - normal[c]), 1),
             "later_than_own_latest": bool(q[1] > latest[c]),
             "own_latest_days_after_aug1": int(latest[c]),
             "range_days": int(round(min(q[2], cap) - q[0]))}
        rows[c] = r
        later.append(r["days_later_than_normal"])
        own_latest += r["later_than_own_latest"]
        mk = r["central"][:7]
        months[mk] = months.get(mk, 0) + 1
    begun, wettest = begun_so_far(keep)
    for c, d in begun.items():
        rows[c]["begun_provisional"] = d

    # How far outside the record: the median regency's anomaly each season, on the same scale
    hist_median = raw.median(axis=1)
    top = hist_median.sort_values(ascending=False)
    # A curved line beside the straight one, at Java level (descriptive only)
    j = java_index(a, regs["paddy_ha_mapped"])
    xj = nino_by_season("psl").reindex(j.index).to_numpy()
    est = per_basis["psl"]["estimate"]
    lin = np.polyfit(xj, j.to_numpy(), 1)
    quad = np.polyfit(xj, j.to_numpy(), 2)
    widths = [r["range_days"] for r in rows.values()]
    beyond = {
        "median_days_later": float(np.median(later)),
        "record_median_regency": {"season": int(top.index[0]), "days": round(float(top.iloc[0]), 1)},
        "record_median_regency_next": [{"season": int(s), "days": round(float(v), 1)} for s, v in top.iloc[1:3].items()],
        "later_than_own_latest": own_latest,
        "central_by_month": dict(sorted(months.items())),
        "central_jan_feb": sum(v for k, v in months.items() if k in (f"{SEASON + 1}-01", f"{SEASON + 1}-02")),
        "nearest_seasons_loyo": {int(s): {"median_pred_minus_actual_days": round(float(np.median(v)), 1),
                                         "share_earlier_than_line": round(float(np.mean(np.array(v) > 0)), 3)}
                                 for s, v in nearest.items()},
        "java_line_vs_quadratic_days": {"line": round(float(np.polyval(lin, est)), 1),
                                        "quadratic": round(float(np.polyval(quad, est)), 1),
                                        "note": "detrended Java index at this season's PSL estimate; descriptive"},
        "range_days": {"min": int(min(widths)), "median": float(np.median(widths)), "max": int(max(widths))},
        "hi_capped": sum(r["hi_capped"] for r in rows.values()),
        "central_capped": sum(r["central_capped"] for r in rows.values()),
        "wettest_dasarian_mm": round(wettest, 1),
    }
    freeze = json.loads((DATA / "freeze.json").read_text())[-1]["digest"] if (DATA / "freeze.json").exists() else None
    code = hashlib.sha256((ROOT / "pipeline" / "onset_outlook.py").read_bytes()).hexdigest()
    log = DATA / "outlook_onset_issues.json"
    history = json.loads(log.read_text()) if log.exists() else []
    issue = {"issued": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
             "season": f"{SEASON}/{SEASON - 1999:02d}", "range": OUTLOOK_RANGE,
             "range_label": f"{round(OUTLOOK_RANGE * 100)}% range if the straight line holds",
             "revision": "revised after review, 2026-09-26: the line's own uncertainty, three ONI bases pooled, "
                         "dates after 31 March shown as no onset by 31 March (definitions, Revision after review)",
             "supersedes": [h["issued"] for h in history],
             "beyond_record": True, "not_official_forecast": True,
             "official_outlook": "BMKG's seasonal outlook is the official forecast; this is a research test",
             "nino_jas": per_basis["psl"], "nino_bases": per_basis,
             "freeze_digest": freeze, "code_sha256": code, "cap": date_of(cap),
             "beyond": beyond, "regencies": rows,
             "scored_by": "G-K10 (config amendment 2026-09-26)",
             "scored_against": "the BMKG-rule onset from the final CHIRPS pentads, once they exist"}
    history.append(issue)
    log.write_text(json.dumps(history, indent=1))
    print(f"  issue {issue['issued']} (revision): {len(rows)} regencies, median {np.median(later):+.1f} days; "
          f"bases {{{', '.join(f'{k}: {v['estimate']:.2f} -> {v['median_days_later_central']:+.1f}' for k, v in per_basis.items())}}}; "
          f"beyond {json.dumps({k: v for k, v in beyond.items() if k != 'central_by_month'})}; begun {len(begun)}")


if __name__ == "__main__":
    main()
