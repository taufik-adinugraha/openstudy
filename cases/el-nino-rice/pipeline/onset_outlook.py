"""When will the 2026/27 rains start? A range per regency, published before they do.

G-K1 promises this ("the 2026 onset range is published before the rains"). For each regency in
G-K1, the detrended onset anomaly is regressed on season Nino 3.4 over 1981/82-2025/26; the
2026/27 onset is that line at this season's Nino 3.4, put back on the regency's normal and
trend. Its 80% range (config.OUTLOOK_RANGE) comes from 10,000 draws that combine the regency's
own leave-one-year-out errors with the uncertainty in this season's Nino 3.4
(definitions.OUTLOOK_ONSET).

This season's July-September Nino 3.4 is not published as an ONI until October, so it is
estimated from NOAA's weekly OISST values so far, calibrated to the ONI over 1990-2025.

Regencies whose rains have already begun on the (preliminary) record are marked as begun.
Each issue is APPENDED to data/outlook_onset_issues.json with its date and the freeze digest
of the code and inputs; an issue is never edited, so it can be scored when the rains come.
"""

from __future__ import annotations

import datetime as dt
import hashlib
import json

import numpy as np
import pandas as pd

from config import CLIMATE_NORMAL, DATA, OUTLOOK_RANGE, ROOT
from definitions import DETREND_CENTRE, NINO_FOR_SEASON, OUTLOOK_DRAWS, SEED
from mechanism import FIRST, LAST, anomalies, eligible, nino_by_season

SEASON = 2026


def season_nino() -> dict:
    w = pd.read_parquet(DATA / "nino34_weekly.parquet")
    w["year"], w["month"] = w["week"].dt.year, w["week"].dt.month
    jas = w[w["month"].isin((7, 8, 9))].groupby("year")["anom"].agg(["mean", "size"])
    oni = nino_by_season()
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
    return {"estimate": float(np.polyval(b, now["mean"])), "sd": sd, "weekly_mean_so_far": float(now["mean"]),
            "weeks": int(now["size"]), "through": str(last_week.date()), "calibration": [float(x) for x in b]}


def begun_so_far(codes: list[str]) -> dict:
    """Regencies whose rains began from 1 August 2026 on the final + preliminary record."""
    from onset import bmkg_onset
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
    return out


def main() -> None:
    on = pd.read_parquet(DATA / "onset.parquet")
    regs = eligible(on)
    keep = regs.index[regs["in_check"]].tolist()
    nino = nino_by_season()
    nn = season_nino()
    rng = np.random.default_rng(SEED)
    draws_n = rng.normal(nn["estimate"], nn["sd"], OUTLOOK_DRAWS)
    w = on.pivot(index="season", columns="bps_code", values="onset_days").loc[FIRST:LAST, keep].astype(float)
    normal = w.loc[CLIMATE_NORMAL[0]:CLIMATE_NORMAL[1]].mean()
    a = anomalies(on, "onset_days")[keep]
    raw = w - normal                                    # anomaly before detrending
    trend = (raw - a).loc[LAST] / (LAST - DETREND_CENTRE)   # slope removed by anomalies()
    x = nino.reindex(a.index).to_numpy()
    lo_q, hi_q = (1 - OUTLOOK_RANGE) / 2, 1 - (1 - OUTLOOK_RANGE) / 2
    rows = {}
    for c in keep:
        y = a[c].to_numpy()
        b = np.polyfit(x, y, 1)
        loyo = []
        for h in range(len(y)):
            m = np.ones(len(y), bool)
            m[h] = False
            bh = np.polyfit(x[m], y[m], 1)
            loyo.append(y[h] - np.polyval(bh, x[h]))
        base = normal[c] + trend[c] * (SEASON - DETREND_CENTRE)
        sim = base + np.polyval(b, draws_n) + rng.choice(np.array(loyo), OUTLOOK_DRAWS)
        aug1 = dt.date(SEASON, 8, 1)
        q = np.quantile(sim, [lo_q, 0.5, hi_q])
        rows[c] = {"name": regs.loc[c, "name"], "province": regs.loc[c, "province"],
                   "normal": str(aug1 + dt.timedelta(days=float(normal[c]))),
                   "central": str(aug1 + dt.timedelta(days=float(q[1]))),
                   "range": [str(aug1 + dt.timedelta(days=float(q[0]))), str(aug1 + dt.timedelta(days=float(q[2])))],
                   "days_later_than_normal": round(float(q[1] - normal[c]), 1)}
    begun = begun_so_far(keep)
    for c, d in begun.items():
        rows[c]["begun_provisional"] = d
    freeze = json.loads((DATA / "freeze.json").read_text())[-1]["digest"] if (DATA / "freeze.json").exists() else None
    code = hashlib.sha256((ROOT / "pipeline" / "onset_outlook.py").read_bytes()).hexdigest()
    issue = {"issued": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), "season": f"{SEASON}/{SEASON - 1999:02d}",
             "range": OUTLOOK_RANGE, "nino_jas": nn, "freeze_digest": freeze, "code_sha256": code,
             "regencies": rows, "scored_against": "the BMKG-rule onset from the final CHIRPS pentads, once they exist"}
    log = DATA / "outlook_onset_issues.json"
    history = json.loads(log.read_text()) if log.exists() else []
    history.append(issue)
    log.write_text(json.dumps(history, indent=1))
    later = np.median([r["days_later_than_normal"] for r in rows.values()])
    print(f"  issue {issue['issued']}: Nino JAS {nn['estimate']:.2f} +/- {nn['sd']:.2f}; {len(rows)} regencies, "
          f"median {later:+.0f} days against normal; begun so far: {len(begun)}")


if __name__ == "__main__":
    main()
