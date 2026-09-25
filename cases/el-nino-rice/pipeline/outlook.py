"""G-K4: forecast January-April national rice production, backtested as if issued in real time.

The forecast (definitions.OUTLOOK_MODEL): next January-April = this January-April x
exp(Java share x panel elasticity x change in the Java onset anomaly). The elasticity is the
panel's January-April outcome (harvest.py, "timing") re-estimated on crop years before the one
forecast; the onset anomaly is what was observed by the issue date, with regencies still
waiting filled from the G-K1 line on that season's Nino 3.4 (never earlier than the issue
date itself).

Issued on 1 November, 1 December and 1 January (config.ISSUE_DATES), for targets 2021-2026 in
the backtest. Benchmarks: climatology (the mean of the three previous January-Aprils) and an
El Nino composite rule (definitions). The pre-registered pass (config G-K4): MAE skill >= 0.2
against climatology over all backtest issues, and no worse than the composite in El Nino
years. If either fails, or cannot be evaluated, scenarios are published instead of a forecast.

Scored against the figures on disk (current BPS revisions, not first releases; disclosed).
Writes data/check_G-K4.json.
"""

from __future__ import annotations

import datetime as dt
import json

import numpy as np
import pandas as pd

from config import CLIMATE_NORMAL, DATA, GATES, MAIN_HARVEST_MONTHS
from definitions import (DETREND_CENTRE, EL_NINO_ONI, OUTLOOK_BACKTEST_TARGETS, OUTLOOK_ISSUE_DAYS,
                         OUTLOOK_MIN_PANEL_YEARS)
from definitions import CONLEY_KM
from harvest import build_panel, fit
from mechanism import eligible, nino_by_season

GATE = next(g for g in GATES if g["id"] == "G-K4")
RUN_HISTORY = [
    "2026-09-25 14:54 UTC: first run (freeze de6958d7), re-run 15:04 (freeze 553c3904); same outcome.",
    "2026-09-26 re-run after review under a new freeze: eligibility now drops the BPS rows the rice case marked "
    "unusable (mechanism.eligible), which changes the regencies that make up the Java onset index. Notes added "
    "beside the verdict: the elasticities, the unevaluable composite clause, the look-ahead in 'seen', and the "
    "possibly provisional 2026 target. Pass marks and definitions unchanged.",
]
TH = GATE["threshold"]
JAVA_BALI = ("DKI JAKARTA", "JAWA BARAT", "JAWA TENGAH", "DI YOGYAKARTA", "JAWA TIMUR", "BANTEN", "BALI")


def jan_apr_national() -> pd.Series:
    n = pd.read_parquet(DATA / "inputs" / "bps_national_month.parquet")
    n = n[n["month"].isin(MAIN_HARVEST_MONTHS)]
    t = n.groupby("year").agg(t=("value", "sum"), k=("month", "nunique"))
    return t.loc[t["k"] == len(MAIN_HARVEST_MONTHS), "t"].astype(float)


def java_share() -> float:
    """Java and Bali's share of national production in 2018, known before every issue."""
    p = pd.read_parquet(DATA / "inputs" / "bps_prov.parquet")
    p = p[(p["quantity"] == "Produksi (ton)") & (p["year"] == 2018) & (p["month"] == 0)]
    return float(p.loc[p["region_name"].isin(JAVA_BALI), "value"].sum() / p["value"].sum())


class OnsetAtDate:
    """The Java onset anomaly of a season as it could have been known on a given date."""

    def __init__(self, on: pd.DataFrame, keep: list[str], weights: pd.Series, nino: pd.Series):
        self.on, self.keep, self.w, self.nino = on, keep, weights.reindex(keep).fillna(0.0), nino
        self.days = on.pivot(index="season", columns="bps_code", values="onset_days").astype(float)[keep]

    def lines(self, s: int):
        """Per regency, from seasons before s only: normal, trend and the line on Nino 3.4."""
        past = self.days.loc[:s - 1]
        normal = past.loc[CLIMATE_NORMAL[0]:CLIMATE_NORMAL[1]].mean()
        a = past - normal
        t = past.index.to_numpy(float) - DETREND_CENTRE
        slope = (a.mul(t, axis=0).sum() - t.sum() * a.mean()) / ((t ** 2).sum() - t.sum() ** 2 / len(t))
        det = a - np.outer(t, slope.to_numpy())
        x = self.nino.reindex(past.index).to_numpy()
        coef = {c: np.polyfit(x, det[c].to_numpy(), 1) for c in self.keep}
        return normal, slope, coef

    def index(self, s: int, issue: dt.date | None, fit_before: int | None = None) -> float:
        normal, slope, coef = self.lines(fit_before or s)
        aug1 = dt.date(s, 8, 1)
        cut = None if issue is None else (issue - aug1).days
        vals = {}
        for c in self.keep:
            trend = slope[c] * (s - DETREND_CENTRE)
            seen = self.days.loc[s, c]
            if cut is None or seen < cut:
                vals[c] = seen - normal[c] - trend
            else:                                        # still waiting on the issue date
                pred = normal[c] + trend + np.polyval(coef[c], self.nino[s])
                vals[c] = max(pred, cut + 5) - normal[c] - trend
        v = pd.Series(vals)
        return float((v * self.w).sum() / self.w.sum()) / 10.0          # 10-day units


def elasticity(before: int) -> float:
    p = build_panel()
    p = p[p["crop_year"] < before].dropna(subset=["y_jan_apr"]).assign(y=lambda d: d["y_jan_apr"])
    return fit(p, "x", CONLEY_KM)["beta"]


def main() -> None:
    on = pd.read_parquet(DATA / "onset.parquet")
    regs = eligible(on)
    keep = regs.index[regs["in_check"]].tolist()
    nino = nino_by_season()
    ja = jan_apr_national()
    share = java_share()
    oa = OnsetAtDate(on, keep, regs["paddy_ha_mapped"], nino)
    rows = []
    for target in OUTLOOK_BACKTEST_TARGETS:
        s = target - 1                                   # the season whose main harvest this is
        if s - int(CLIMATE_NORMAL[0]) < 0 or (s - 2018) < OUTLOOK_MIN_PANEL_YEARS:
            continue
        beta = elasticity(s)
        prev = oa.index(s - 1, None, fit_before=s)        # same real-time normal and trend as season s
        el_nino = bool(nino.get(s, np.nan) >= EL_NINO_ONI)
        past_nino = [y for y in ja.index if y < target and y - 1 >= 2018 and nino.get(y - 1, 0) >= EL_NINO_ONI
                     and (y - 1) in ja.index]
        for md in OUTLOOK_ISSUE_DAYS:
            issue = dt.date(s if md[0] >= 8 else s + 1, *md)
            d_onset = oa.index(s, issue) - prev
            f = ja[s] * np.exp(share * beta * d_onset)
            clim = float(ja.loc[target - 3:target - 1].mean())
            comp = (ja[s] * np.exp(np.mean([np.log(ja[y] / ja[y - 1]) for y in past_nino]))
                    if el_nino and past_nino else None)
            rows.append({"target": target, "issue": str(issue), "el_nino_season": el_nino, "beta_jan_apr": beta,
                         "d_onset_10d": d_onset, "forecast": f, "climatology": clim, "composite": comp,
                         "actual": float(ja.get(target, np.nan))})
    b = pd.DataFrame(rows).dropna(subset=["actual"])
    mae_f = float((b["forecast"] - b["actual"]).abs().mean())
    mae_c = float((b["climatology"] - b["actual"]).abs().mean())
    skill = 1 - mae_f / mae_c
    en = b[b["el_nino_season"]]
    comp_ok = en["composite"].notna().all() and len(en) > 0
    comp_clause = (bool((en["forecast"] - en["actual"]).abs().mean() <= (en["composite"] - en["actual"]).abs().mean())
                   if comp_ok else None)
    clauses = [{"clause": "MAE skill >= 0.2 against climatology", "value": skill, "threshold": TH["skill"],
                "met": bool(skill >= TH["skill"]), "pass": bool(skill >= TH["skill"])},
               {"clause": "no worse than the El Nino composite in El Nino years", "value": comp_clause,
                "met": comp_clause, "pass": bool(comp_clause) if comp_clause is not None else False,
                "note": None if comp_ok else "not evaluable: no earlier El Nino season in the national series "
                                              "(BPS's method starts in 2018); counts as not passed"}]
    passed = all(c["pass"] for c in clauses)
    per_issue = {md: float(1 - (g["forecast"] - g["actual"]).abs().mean() / (g["climatology"] - g["actual"]).abs().mean())
                 for md, g in b.groupby(b["issue"].str[5:])}
    nm = pd.read_parquet(DATA / "inputs" / "bps_national_month.parquet")
    last_t = int(b["target"].max())
    annual = nm[(nm["year"] == last_t) & (nm["month"] == 0)]["value"].sum()
    notes = {"elasticity_range_pct_per_10d": [100 * float(b["beta_jan_apr"].min()), 100 * float(b["beta_jan_apr"].max())],
             "composite_clause_unevaluable": comp_clause is None,
             "look_ahead": "an onset counts as seen on an issue date if its start date is before it, although BMKG's "
                           "rule confirms it only once the next two dasarian are in, up to 30 days later",
             "last_target": last_t, "last_target_annual_equals_jan_apr":
                 bool(annual > 0 and abs(float(annual) - float(ja.get(last_t, np.nan))) < 1.0),
             "last_target_annual_t": float(annual)}
    rec = {"id": "G-K4", "name": GATE["name"], "kind": GATE["kind"], "rule": GATE["rule"],
           "notes": notes, "run_history": RUN_HISTORY,
           "status": "pass" if passed else "fail", "clauses": clauses,
           "decision": "forecast" if passed else "scenarios instead of a forecast",
           "skill_by_issue_day": per_issue, "java_share": share, "backtest": b.to_dict(orient="records"),
           "scored_against": "current BPS figures on disk, not first releases"}
    (DATA / "check_G-K4.json").write_text(json.dumps(rec, indent=1, default=float))
    print(f"  skill {skill:.3f} (>= {TH['skill']}); composite clause {comp_clause}; by issue day {per_issue}")
    print(f"  G-K4 {rec['status']} -> {rec['decision']}")


if __name__ == "__main__":
    main()
