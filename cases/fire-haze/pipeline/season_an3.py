"""Season track: check AN-3 of spec/revamp-2026-10.md (how early within a season, by province).

    python season_an3.py

Rules fixed before computing (also written into the result's notes):
- Units: province-seasons, every province with study cells (23), seasons 2012-2026.
- 7-day fire count: S-NPP detections in the province's study cells over the 7 days ending on the day.
- The province's 95th percentile: over every day of the record with a full 7-day window, 2012-01-26 to 2026-10-15.
- Onset: the first day from 2 June ("after 1 June") to 15 October (the end of D-F2's anticipation window) on which
  the 7-day count exceeds that percentile. A province-season without one is a non-event season.
- Signals, each evaluated daily from 1 June to 15 October on province means over the province's study cells:
    DC     the province-mean DC has been >= 350 on 5 consecutive days (the day it first holds is the crossing);
    rain   the province-mean CHIRPS total over the 30 days ending that day is < 120 mm;
    model  the province mean of the risk model's leave-one-season-out next-day probability over the 7 days ending
           that day exceeds its own 90th percentile, taken over every day of the OTHER seasons' leave-one-season-out
           predictions (D-F12: a threshold may not see the season it scores).
  A crossing on 1 June may have begun earlier; it is dated 1 June.
- Hit: the first crossing comes before the onset day. Lead = onset minus that crossing, in days. Median lead over
  the hits.
- False alarm: in a non-event season, a SUSTAINED crossing = the condition holds on 5 consecutive days (the DC
  signal is sustained by construction).
- Onset dating, leave one season out: the calendar guess for province p in season s is the median onset day-of-year
  of p's event seasons other than s (all provinces' if p has none); the signal guess is s's first crossing plus the
  median of (onset - first crossing) over every province-season of the other seasons with both (crossings after the
  onset included, so the rule is unbiased); a province-season whose signal never crosses is dated 15 October.
  Mean absolute error over the event province-seasons.
- Interval: seasons resampled with replacement (2,000, seed 20261022), each with all its province-seasons.
- Missing inputs (a year of CHIRPS not fetched; model predictions past the last weather day) are not misses: a
  province-season is scored for a signal only where the observed days decide the answer.
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import season_common as S  # noqa: E402

WIN0, WIN1 = "06-01", "10-15"
LOSO_DIR = S.WORK / "model" / "loso"


def province_series():
    import numpy as np
    import pandas as pd
    cells = S.study_cells()
    pmap = cells.set_index("cell")["adm1_name"]
    days = pd.date_range("2012-01-20", "2026-10-15", freq="D")
    rec, meta = S.snpp_cell_days()
    rec = rec[rec["day"] <= days[-1]]
    rec["prov"] = rec["cell"].map(pmap)
    fires = rec.groupby(["prov", "day"])["n_fire"].sum().unstack(0).reindex(days).fillna(0.0)
    fires = fires.reindex(columns=sorted(cells["adm1_name"].unique()), fill_value=0.0)
    c7 = fires.rolling(7, min_periods=7).sum()
    dc = S.dc_table(("cell", "day", "dc"))
    dc = dc[dc["day"] <= days[-1]]
    dc["prov"] = dc["cell"].map(pmap)
    dcp = dc.groupby(["prov", "day"])["dc"].mean().unstack(0).reindex(days)
    rain = []
    for y in S.YEARS:
        f = S.WORK / "chirps" / f"{y}.parquet"
        if not f.exists():                     # not fetched (CHC refused the machine): the rain signal is missing
            continue
        r = pd.read_parquet(f)
        r["prov"] = r["cell"].map(pmap)
        rain.append(r.groupby(["prov", "day"])["rain_mm"].mean().unstack(0))
    rain = pd.concat(rain).sort_index()
    rain30 = pd.concat([rain[rain.index.year == y].rolling(30, min_periods=30).sum()
                        for y in sorted(set(rain.index.year))]).reindex(days)
    model = None
    if LOSO_DIR.exists() and len(list(LOSO_DIR.glob("*.parquet"))) == len(S.YEARS):
        parts = []
        for y in S.YEARS:
            p = pd.read_parquet(LOSO_DIR / f"{y}.parquet", columns=["cell", "day", "p"])
            p["prov"] = p["cell"].map(pmap)
            parts.append(p.dropna(subset=["prov"]).groupby(["prov", "day"])["p"].mean().unstack(0))
        pm = pd.concat(parts).sort_index()
        model = pm.reindex(days).rolling(7, min_periods=7).mean()
    return fires, c7, dcp, rain30, model, meta


def runs_true(cond, k):
    """1.0 on a day when cond (1.0/0.0/NaN) has held on that day and the k-1 days before, else 0.0."""
    return ((cond == 1.0).astype(float).rolling(k, min_periods=k).sum() >= k).astype(float)


def evaluate(cond_first, cond_sustained, onset, provs):
    """Per province-season: first crossing, hit/lead, sustained crossing, and whether each is DETERMINED.

    A signal value is missing (NaN) where its input is (CHIRPS not yet fetched, model predictions past the last
    weather day). Only what the observed days decide is scored: a hit needs a crossing seen before the onset, or
    every day up to the onset observed; a false alarm needs a sustained crossing seen, or the whole window observed;
    the signal's onset date needs a crossing seen before the first missing day, or the whole window observed.
    """
    import pandas as pd
    rows = []
    for y in S.YEARS:
        w0, w1 = pd.Timestamp(f"{y}-{WIN0}"), pd.Timestamp(f"{y}-{WIN1}")
        for p in provs:
            cf = cond_first[p].loc[w0:w1]
            cs = cond_sustained[p].loc[w0:w1]
            miss = cf.index[cf.isna().to_numpy()]
            first_missing = miss[0] if len(miss) else None
            seen = cf if first_missing is None else cf.loc[: first_missing - pd.Timedelta(days=1)]
            first = seen.index[(seen == 1.0).to_numpy()]
            first = first[0] if len(first) else None
            on = onset.get((p, y))
            hit = bool(on is not None and first is not None and first < on)
            hit_det = on is not None and (hit or first_missing is None or first_missing >= on)
            cs_seen = cs if first_missing is None else cs.loc[: first_missing - pd.Timedelta(days=1)]
            sus = bool((cs_seen == 1.0).any())
            fa_det = on is None and (sus or first_missing is None)
            date_det = on is not None and (first is not None or first_missing is None)
            rows.append({"province": p, "season": y, "onset": on, "first_crossing": first,
                         "first_missing_day": first_missing, "hit": hit,
                         "lead_days": (on - first).days if hit else None, "hit_determined": bool(hit_det),
                         "sustained_crossing": sus, "false_alarm_determined": bool(fa_det),
                         "dating_determined": bool(date_det)})
    return pd.DataFrame(rows)


def dating(tab):
    """Leave-one-season-out onset dating: calendar guess vs signal guess, absolute errors per event unit whose
    signal date is determined. The calendar guess uses every other season's onsets; the signal's typical gap uses
    the other seasons' units with both an onset and an observed crossing."""
    import numpy as np
    import pandas as pd
    ev_all = tab[tab["onset"].notna()].copy()
    ev_all["doy_on"] = pd.to_datetime(ev_all["onset"]).dt.dayofyear
    both = tab[tab["onset"].notna() & tab["first_crossing"].notna()].copy()
    both["gap"] = (pd.to_datetime(both["onset"]) - pd.to_datetime(both["first_crossing"])).dt.days
    out = []
    for r in ev_all[ev_all["dating_determined"]].itertuples():
        other = ev_all[ev_all["season"] != r.season]
        mine = other[other["province"] == r.province]
        cal_doy = float(np.median(mine["doy_on"] if len(mine) else other["doy_on"]))
        cal = pd.Timestamp(f"{r.season}-01-01") + pd.Timedelta(days=round(cal_doy) - 1)
        L = both[both["season"] != r.season]["gap"]
        if r.first_crossing is not None and not pd.isna(r.first_crossing) and len(L):
            sig = pd.Timestamp(r.first_crossing) + pd.Timedelta(days=round(float(np.median(L))))
        else:
            sig = pd.Timestamp(f"{r.season}-{WIN1}")
        out.append({"province": r.province, "season": r.season, "onset": r.onset, "calendar_guess": cal,
                    "signal_guess": sig, "abs_err_calendar": abs((pd.Timestamp(r.onset) - cal).days),
                    "abs_err_signal": abs((pd.Timestamp(r.onset) - sig).days)})
    return pd.DataFrame(out, columns=["province", "season", "onset", "calendar_guess", "signal_guess",
                                      "abs_err_calendar", "abs_err_signal"])


def score(tab, dat):
    import numpy as np
    ev = tab[tab["onset"].notna() & tab["hit_determined"]]
    non = tab[tab["onset"].isna() & tab["false_alarm_determined"]]
    hits = ev[ev["hit"]]
    return {"event_province_seasons": int(tab["onset"].notna().sum()),
            "event_province_seasons_scored": int(len(ev)),
            "non_event_province_seasons": int(tab["onset"].isna().sum()),
            "non_event_province_seasons_scored": int(len(non)),
            "hits": int(len(hits)), "hit_rate": float(len(hits) / len(ev)) if len(ev) else None,
            "median_lead_days": float(np.median(hits["lead_days"])) if len(hits) else None,
            "false_alarms": int(non["sustained_crossing"].sum()),
            "false_alarm_rate": float(non["sustained_crossing"].mean()) if len(non) else None,
            "dated_onsets": int(len(dat)),
            "mae_calendar_days": float(dat["abs_err_calendar"].mean()) if len(dat) else None,
            "mae_signal_days": float(dat["abs_err_signal"].mean()) if len(dat) else None,
            "mae_improvement_days": float(dat["abs_err_calendar"].mean() - dat["abs_err_signal"].mean())
            if len(dat) else None}


def passes(sc) -> bool:
    return (sc["median_lead_days"] is not None and sc["median_lead_days"] >= 14
            and sc["hit_rate"] is not None and sc["hit_rate"] >= 0.75
            and sc["false_alarm_rate"] is not None and sc["false_alarm_rate"] <= 1 / 3
            and sc["mae_improvement_days"] is not None and sc["mae_improvement_days"] >= 7)


def boot(tab, dat):
    import numpy as np
    rng = np.random.default_rng(S.SEED)
    yrs = np.array(S.YEARS)
    keys = ["hit_rate", "median_lead_days", "false_alarm_rate", "mae_improvement_days"]
    vals = {k: [] for k in keys}
    by_t = {y: tab[tab["season"] == y] for y in yrs}
    by_d = {y: dat[dat["season"] == y] for y in yrs}
    import pandas as pd
    for _ in range(S.N_BOOT):
        pick = rng.choice(yrs, size=len(yrs), replace=True)
        t = pd.concat([by_t[y] for y in pick], ignore_index=True)
        d = pd.concat([by_d[y] for y in pick], ignore_index=True)
        sc = score(t, d)
        for k in keys:
            if sc[k] is not None:
                vals[k].append(sc[k])
    return {k: ([float(np.quantile(v, 0.025)), float(np.quantile(v, 0.975))] if len(v) >= max(2, S.N_BOOT // 2) else None)
            for k, v in vals.items()}


def main() -> None:
    import pandas as pd
    fires, c7, dcp, rain30, model, meta = province_series()
    provs = list(c7.columns)
    full = c7.loc["2012-01-26":"2026-10-15"]
    p95 = full.quantile(0.95)
    onset = {}
    for y in S.YEARS:
        win = c7.loc[f"{y}-06-02":f"{y}-{WIN1}"]
        for p in provs:
            over = win.index[(win[p] > p95[p]).to_numpy()]
            if len(over):
                onset[(p, y)] = over[0]
    sig = {}
    dcc = (dcp >= 350).astype(float).where(dcp.notna())
    dc5 = runs_true(dcc, 5).where(dcp.notna())
    sig["DC >= 350 for 5 days"] = (dc5, dc5)
    rcond = (rain30 < 120).astype(float).where(rain30.notna())
    sig["30-day rain < 120 mm"] = (rcond, runs_true(rcond, 5).where(rain30.notna()))
    model_note = "not_run: the leave-one-season-out predictions of the risk model are not on disk"
    if model is not None:
        mcond = pd.DataFrame(index=model.index, columns=provs, dtype=float)
        thr = {}
        for y in S.YEARS:
            other = model[model.index.year != y]
            t = other.quantile(0.90)
            thr[y] = t
            sel = model.index.year == y
            mcond.loc[sel] = (model.loc[sel] > t).astype(float).where(model.loc[sel].notna())
        mcond = mcond.astype(float)
        sig["risk model 7-day mean > its P90 (LOSO)"] = (mcond, runs_true(mcond, 5).where(mcond.notna()))
        model_note = "computed from data/season/model/loso/<season>.parquet"
    results, tables = {}, {}
    for name, (cf, cs) in sig.items():
        tab = evaluate(cf, cs, onset, provs)
        dat = dating(tab)
        sc = score(tab, dat)
        sc["ci"] = boot(tab, dat)
        sc["status"] = "pass" if passes(sc) else "fail"
        results[name] = sc
        tables[name] = tab
        tables[name + " (dating)"] = dat
        S.log(f"AN-3 {name}: {sc}")
    if model is None:
        results["risk model 7-day mean > its P90 (LOSO)"] = {"status": "not_run", "reason": model_note}
    any_pass = any(v.get("status") == "pass" for v in results.values())
    per_ps = {k: v.assign(onset=v["onset"].astype(str), first_crossing=v["first_crossing"].astype(str),
                          first_missing_day=v["first_missing_day"].astype(str))
                .to_dict(orient="records") if "dating" not in k else
              v.astype({"onset": str, "calendar_guess": str, "signal_guess": str}).to_dict(orient="records")
              for k, v in tables.items()}
    S.write_check(
        "AN-3", "pass" if any_pass else "fail",
        {k: {"status": v["status"], **{m: v.get(m) for m in ("median_lead_days", "hit_rate", "false_alarm_rate",
                                                                "mae_improvement_days")}} for k, v in results.items()},
        None,
        "Per signal: median lead >= 14 days, >= 75% of onsets preceded by a crossing, no more than a third of "
        "non-event seasons with a sustained crossing, and onset dated at least 7 days better than a calendar-only "
        "guess (mean absolute error, leave-one-season-out)",
        [{"dataset": "NASA FIRMS VIIRS S-NPP 375 m, the case's cleaned record plus the NRT feed",
          "version": "SP collection 2 to 2026-04-27, NRT after", "dates": "2012-01-20 to 2026-10-15",
          "url": "https://firms.modaps.eosdis.nasa.gov/"},
         {"dataset": "CEMS fire historical v1 drought_code (0.25 deg)", "version": "system 4_1; consolidated to "
                                                                              "2026-06-30, intermediate after",
          "dates": "2012-2026", "url": "https://ewds.climate.copernicus.eu/datasets/cems-fire-historical-v1"},
         {"dataset": "CHIRPS v3.0 daily, final sat 0.25 deg (prelim 0.05 deg for 1-15 Oct 2026)", "version": "v3.0",
          "dates": "1 Mar-15 Oct 2012-2026", "url": "https://data.chc.ucsb.edu/products/CHIRPS/v3.0/daily/"},
         {"dataset": "the case's next-day risk model (risk.py, LightGBM, forecast path, lead 1), refitted leave-one-"
                     "season-out on the rebuilt 2012-2026 panel", "version": model_note, "dates": "2012-2026",
          "url": "pipeline/season_model.py"}],
        [
            "The check passes for a signal; the page may name only a signal whose own status is 'pass'. The "
            "top-level status is 'pass' if at least one signal passes.",
            "Province 95th percentiles of the 7-day count: " + ", ".join(f"{p} {v:.0f}" for p, v in p95.items()),
            f"Onsets found: {len(onset)} of {len(provs) * len(S.YEARS)} province-seasons.",
            "Rules fixed before computing are in the docstring of pipeline/season_an3.py and repeated here: "
            "onset search 2 Jun-15 Oct; signals evaluated 1 Jun-15 Oct on province means over the province's "
            "study cells; hit = first crossing before the onset day; lead = onset minus first crossing; false alarm "
            "= a crossing held 5 consecutive days in a non-event season; dating rule: calendar guess = the "
            "province's median onset day-of-year in the other seasons, signal guess = first crossing plus the "
            "median (onset - first crossing) of the other seasons, 15 October if the signal never crosses; "
            "interval: seasons resampled with replacement, 2,000 resamples, seed 20261022 (the dating errors are "
            "held at their leave-one-season-out values).",
            "Missing inputs are not scored as misses: a province-season counts for a signal only where its "
            "observed days decide the answer (a crossing seen before the onset, or every day to the onset "
            "observed; a sustained crossing seen, or the whole window observed; for dating, a crossing seen or the "
            "whole window observed). The scored counts are in each signal's entry.",
            "Data alignment: the model row for day t carries features up to t (weather of t, fire history to "
            "t-1) and predicts t+1; its 7-day mean on day d uses the rows of d-6..d, all known by the end of d.",
            f"S-NPP live feed: {meta}",
        ],
        signals=results, province_seasons=per_ps,
        p95_by_province={p: float(v) for p, v in p95.items()})


if __name__ == "__main__":
    main()
