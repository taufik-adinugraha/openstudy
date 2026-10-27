"""Season track: checks AN-1, AN-2, AN-4a and AN-4b of spec/revamp-2026-10.md.

    python season_an.py

Every reading of the spec that it leaves open was fixed before computing and is written into the result's notes.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import season_common as S  # noqa: E402

ISSUES = ("06-01", "07-01", "08-01")
OUT_WIN = ("08-01", "10-15")            # D-F2: the anticipation outcome window

INPUT_VIIRS = {"dataset": "NASA FIRMS VIIRS Suomi NPP 375 m active fires (VIIRS_SNPP_SP to 2026-04-27, "
                          "VIIRS_SNPP_NRT after), the case's cleaned record fires_daily.parquet (to 2026-08-30) "
                          "plus the live feed restored 2026-10-17 (to 2026-10-16), cleaned by ingest_fires.clean",
               "version": "collection 2 (SP), NRT", "dates": "2012-01-20 to 2026-10-16",
               "url": "https://firms.modaps.eosdis.nasa.gov/"}
INPUT_SEAS = {"dataset": "CEMS seasonal fire danger forecasts (EWDS cems-fire-seasonal), drought_code, 1 deg",
              "version": "release_version 5 (ECMWF SEAS5); re-forecasts with 25 members to 2016, live forecasts "
                         "with 51 members from 2017", "dates": "start months April-August 1981-2026, lead days "
                                                               "covering 1 Aug-31 Oct",
              "url": "https://ewds.climate.copernicus.eu/datasets/cems-fire-seasonal (doi:10.24381/cds.b9c753f1)",
              "licence": "CC BY 4.0"}
INPUT_HIST = {"dataset": "CEMS fire historical v1 (EWDS cems-fire-historical-v1), drought_code (and FFMC), "
                         "reanalysis on ERA5, 0.25 deg", "version": "system_version 4_1; consolidated to 2026-06-30 "
                                                                   "(the case's archived parts 2012-2026; new "
                                                                   "downloads for Aug-Oct 1981-2011), intermediate "
                                                                   "from 2026-07-01 (identical over June 2026)",
              "dates": "1981-2011 Aug-Oct; 2012-01-01 to the latest intermediate day",
              "url": "https://ewds.climate.copernicus.eu/datasets/cems-fire-historical-v1 (doi:10.24381/cds.0e89c522)",
              "licence": "CC BY 4.0"}


# ── data ──────────────────────────────────────────────────────────────────────────────────────────────────
def outcomes(rec, cells):
    """Fire cell-days (cell-days with >= 1 detection) in 1 Aug-15 Oct, per season: study area, peat belt, province."""
    import pandas as pd
    md = rec["day"].dt.strftime("%m-%d")
    s = rec[(md >= OUT_WIN[0]) & (md <= OUT_WIN[1]) & (rec["n_fire"] > 0)].copy()
    s = s.merge(cells[["cell", "peat", "adm1_name"]], on="cell")
    s["year"] = s["day"].dt.year
    out = pd.DataFrame({"study_area": s.groupby("year").size(),
                        "peat_belt": s[s["peat"]].groupby("year").size(),
                        "detections_study_area": s.groupby("year")["n_fire"].sum()}).reindex(S.YEARS).fillna(0)
    prov = s.groupby(["adm1_name", "year"]).size().unstack(fill_value=0).reindex(columns=S.YEARS, fill_value=0)
    return out.astype(int), prov


def seasonal_table():
    import pandas as pd
    f = sorted((S.WORK / "seasonal").glob("*.parquet"))
    d = pd.concat([pd.read_parquet(p) for p in f], ignore_index=True)
    d["valid"] = pd.to_datetime(d["valid"])
    em = (d.groupby(["year", "start_month", "valid", "region"], as_index=False)
            .agg(dc=("dc", "mean"), members=("member", "nunique")))
    return em, d


THIN = 4      # the start months AN-4a only reports were fetched for every 4th day from 1 Aug (season_fetch_ewds.py)


def thinned(days):
    """True for 1 Aug, 5 Aug, ..., 28 Oct of each date's own year (the days fetched for the reported starts)."""
    import pandas as pd
    d = pd.DatetimeIndex(days)
    return ((d - pd.to_datetime(d.year.astype(str) + "-08-01")).days % THIN) == 0


def fc_mean(em, start_month, region, md_from, md_to, last_day=None, thin=False):
    """Ensemble-mean forecast DC averaged over valid dates md_from..md_to of the start's own year."""
    md = em["valid"].dt.strftime("%m-%d")
    sel = (em["start_month"] == start_month) & (em["region"] == region) & (md >= md_from) & (md <= md_to)
    if last_day is not None:
        sel &= em["valid"] <= last_day
    if thin:
        sel &= thinned(em["valid"])
    sub = em[sel]
    return sub.groupby("year")["dc"].mean(), sub.groupby("year")["members"].max(), sub.groupby("year").size()


def observed_dc():
    """Daily DC averaged over the peat belt and the two sub-regions (cells with a value that day)."""
    import pandas as pd
    cells = S.study_cells()
    peat = cells[cells["peat"]][["cell", "subregion"]]
    a = S.dc_table(("cell", "day", "dc"))
    b = pd.read_parquet(S.WORK / "dc_1981_2011_augoct.parquet")
    b["day"] = pd.to_datetime(b["day"]).astype("datetime64[ns]")
    d = pd.concat([b[["cell", "day", "dc"]], a], ignore_index=True)
    d = d.merge(peat, on="cell")
    out = {"peat_belt": d.groupby("day")["dc"].agg(["mean", "count"])}
    for r in S.SUBREGIONS:
        out[r] = d[d["subregion"] == r].groupby("day")["dc"].agg(["mean", "count"])
    return out, a["day"].max()


def nino34_weekly():
    import pandas as pd
    rows = []
    for line in (S.SCAN / "enso" / "wksst9120.for").read_text().splitlines():
        m = re.match(r"\s*(\d{2})([A-Z]{3})(\d{4})", line)
        if not m:
            continue
        nums = re.findall(r"-?\d+\.\d", line[m.end():])
        if len(nums) >= 8:
            rows.append({"week": pd.to_datetime(f"{m.group(1)}{m.group(2)}{m.group(3)}", format="%d%b%Y"),
                         "nino34_anom": float(nums[5])})
    return pd.DataFrame(rows).sort_values("week")


def chirps_90d(cells_peat):
    """Peat-belt mean of each cell's 90-day CHIRPS total ending the day before each issue date."""
    import pandas as pd
    out = {}
    for y in S.YEARS:
        f = S.WORK / "chirps" / f"{y}.parquet"
        if not f.exists():                       # not fetched: reported as missing, never guessed
            for md in ISSUES:
                out[(y, md)] = (float("nan"), -1)
            continue
        d = pd.read_parquet(f)
        d = d[d["cell"].isin(cells_peat)]
        for md in ISSUES:
            t = pd.Timestamp(f"{y}-{md}")
            w = d[(d["day"] >= t - pd.Timedelta(days=90)) & (d["day"] <= t - pd.Timedelta(days=1))]
            assert w["day"].nunique() == 90, (y, md, w["day"].nunique())
            per_cell = w.groupby("cell")["rain_mm"].sum(min_count=80)
            out[(y, md)] = (float(per_cell.mean()), int(w["prelim"].max()))
    return out


# ── checks ────────────────────────────────────────────────────────────────────────────────────────────────
def main(which: str = "all") -> None:
    import numpy as np
    import pandas as pd
    cells = S.study_cells()
    rec, rec_meta = S.snpp_cell_days()
    out, prov = outcomes(rec, cells)
    em, raw_seas = seasonal_table()
    have = em[em["region"] == "peat_belt"].groupby("start_month")["year"].apply(set).to_dict()
    need = {"an12": ((7,), set(S.YEARS)), "an4": ((6,), set(range(1981, 2027)))}
    complete = {sm: set(S.YEARS) <= have.get(sm, set()) for sm in (6, 7, 8)}
    for k, (sms, ys) in need.items():
        if which in (k, "all"):
            for sm in sms:
                missing = ys - have.get(sm, set())
                assert not missing, f"{k}: start month {sm} lacks seasons {sorted(missing)}"
    obs, dc_last = observed_dc()
    years = np.array(S.YEARS)
    y_out = out["study_area"].reindex(S.YEARS).to_numpy(float)
    order = np.argsort(-y_out)
    worst3 = set(years[order[:3]].tolist())
    bad5 = set(years[order[:5]].tolist())

    if which in ("an4", "all"):
        an4(em, obs, dc_last, y_out)
    if which in ("an4b", "all"):
        an4b(obs, dc_last, y_out)
    if which not in ("an12", "all"):
        return
    # primary predictor: forecast mean September DC over the peat belt from the 1 July start (ensemble mean)
    prim, prim_mem, prim_n = fc_mean(em, 7, "peat_belt", "09-01", "09-30")
    x = prim.reindex(S.YEARS).to_numpy(float)
    assert np.isfinite(x).all() and (prim_n.reindex(S.YEARS) == 30).all(), prim_n
    rho = S.spearman(x, y_out)
    p_perm = S.perm_p_one_sided(x, y_out)
    ci, nb = S.boot_spearman_ci(x, y_out)
    top5_pred = set(years[np.argsort(-x)[:5]].tolist())
    top_ok = worst3 <= top5_pred

    # secondary predictors at 1 Jun, 1 Jul and 1 Aug (each oriented so higher = more fire expected)
    n34 = nino34_weekly()
    bom = {r["issue_date"]: r for r in json.loads((S.WORK / "bom_iod_as_issued.json").read_text())}
    rain = chirps_90d(set(cells.loc[cells["peat"], "cell"]))
    rain_mean = {md: np.nanmean([rain[(y, md)][0] for y in S.YEARS]) for md in ISSUES}
    rain_missing = sorted({y for (y, md), v in rain.items() if not np.isfinite(v[0])})
    sec_rows, sec_res = [], []
    for y in S.YEARS:
        row = {"season": y}
        for md in ISSUES:
            t = pd.Timestamp(f"{y}-{md}")
            wk = n34[n34["week"] <= t - pd.Timedelta(days=5)].iloc[-1]
            row[f"nino34_weekly_{md}"] = float(wk["nino34_anom"])
            row[f"nino34_week_centre_{md}"] = str(wk["week"].date())
            b = bom.get(f"{y}-{md}", {})
            row[f"iod_weekly_bom_{md}"] = b.get("iod_weekly")
            row[f"iod_bom_issue_{md}"] = b.get("bom_issue")
            v = obs["peat_belt"]["mean"].get(t, np.nan)
            row[f"era5_dc_on_issue_{md}"] = float(v)
            r90, pre = rain[(y, md)]
            row[f"chirps_90d_mm_{md}"] = r90
            row[f"chirps_90d_anom_mm_{md}"] = r90 - rain_mean[md]
        for sm, md in ((6, "06-01"), (7, "07-01"), (8, "08-01")):
            f, _, n = fc_mean(em, sm, "peat_belt", "09-01", "09-30")
            # a start month not yet fetched for all 15 seasons is reported as missing, never partly
            row[f"cems_fc_sep_dc_start_{md}"] = float(f.get(y, np.nan)) if complete[sm] else float("nan")
        sec_rows.append(row)
    sec = pd.DataFrame(sec_rows).set_index("season")
    specs = []
    for md in ISSUES:
        specs += [(f"nino34_weekly_{md}", 1), (f"iod_weekly_bom_{md}", 1), (f"era5_dc_on_issue_{md}", 1),
                  (f"chirps_90d_anom_mm_{md}", -1), (f"cems_fc_sep_dc_start_{md}", 1)]
    for col, sign in specs:
        v = pd.to_numeric(sec[col], errors="coerce").reindex(S.YEARS).to_numpy(float) * sign
        m = np.isfinite(v)
        if m.sum() < 5:
            continue
        r = S.spearman(v[m], y_out[m])
        top = set(years[m][np.argsort(-v[m])[:5]].tolist())
        w3 = set(years[m][np.argsort(-y_out[m])[:3]].tolist())
        sec_res.append({"predictor": col, "orientation": "negated (drier = higher)" if sign < 0 else "as is",
                        "n_seasons": int(m.sum()), "seasons": [int(a) for a in years[m]],
                        "spearman_rho": r, "perm_p_one_sided": S.perm_p_one_sided(v[m], y_out[m], n=20_000),
                        "worst3_in_top5": bool(w3 <= top), "top5": sorted(top), "worst3": sorted(w3)})

    per_season = []
    for i, y in enumerate(S.YEARS):
        per_season.append({"season": y, "fire_cell_days_study_area": int(y_out[i]),
                           "fire_cell_days_peat_belt": int(out.loc[y, "peat_belt"]),
                           "detections_study_area": int(out.loc[y, "detections_study_area"]),
                           "cems_fc_sep_dc_peat_belt_from_1jul": float(x[i]),
                           "members": int(prim_mem.get(y, 0)), "rank_outcome": int(np.where(order == i)[0][0] + 1),
                           "rank_predictor": int(np.where(np.argsort(-x) == i)[0][0] + 1)})
    an1_pass = (rho >= 0.60) and top_ok
    notes_common = [
        "Study area (amendment A1): the case's 1,539 Indonesian land cells, 95-119 E; peat belt: their 471 peat "
        "cells.",
        "Outcome: fire cell-days = study cells x days with at least one S-NPP detection (case filters), "
        "1 Aug-15 Oct (D-F2), 2012-2026. The 2026 window is complete (record to 16 Oct).",
        "Forecast over the peat belt: the CEMS seasonal grid is 1 deg; each peat cell takes its nearest 1 deg "
        "point with data, and the region mean weights each point by the number of peat cells mapped to it. "
        "Ensemble mean = mean over all members of the start (25 to 2016, 51 from 2017); D-F4: re-forecasts to "
        "2016, live forecasts after.",
        "Mean September DC = mean of the 30 daily ensemble-mean values valid 1-30 September (lead days 62-91 "
        "from the 1 July start).",
        "Seen before this spec (spec, 'Seen before'): the order of the big seasons in S-NPP detections; so "
        "AN-1 and AN-2 cannot claim to be blind to the outcome ranking.",
        f"S-NPP live feed: {rec_meta}",
    ]
    S.write_check(
        "AN-1", "pass" if an1_pass else "fail",
        {"spearman_rho": rho, "worst3_in_predictor_top5": top_ok},
        ci, "Spearman rho >= 0.60 (one-sided permutation p ~ 0.01) AND the 3 worst seasons all in the "
            "predictor's top 5",
        [INPUT_VIIRS, INPUT_SEAS, INPUT_HIST,
         {"dataset": "NOAA CPC weekly OISST Nino 3.4 anomalies (wksst9120.for, 1991-2020 base)",
          "version": "file as fetched 2026-10-17 (current values, not as issued)", "dates": "1990-2026",
          "url": "https://www.cpc.ncep.noaa.gov/data/indices/wksst9120.for"},
         {"dataset": "BoM Climate Driver Update archive, weekly IOD as issued (nino_summary_data.json)",
          "version": "issues 2016-03-29 onward", "dates": "the issue in force at each issue date, 2016-2026",
          "url": "http://www.bom.gov.au/climate/enso/wrap-up/archive/"},
         {"dataset": "CHIRPS v3.0 daily, final, satellite-disaggregated (sat), 0.25 deg", "version": "v3.0",
          "dates": "1 Mar-31 Jul 2012-2026 used here", "url": "https://data.chc.ucsb.edu/products/CHIRPS/v3.0/daily/"}],
        notes_common + [
            f"rho = {rho:.3f}, one-sided Monte Carlo permutation p = {p_perm:.4f} (100,000 random pairings, seed "
            f"{S.SEED}); 95% interval from {nb} season-bootstrap resamples (seasons resampled with replacement, "
            f"{S.N_BOOT} drawn, seed {S.SEED}; resamples with fewer than 3 distinct values dropped).",
            f"Worst 3 seasons by the outcome: {sorted(worst3)}; predictor's top 5: {sorted(top5_pred)}.",
            "Secondary predictors (reported, not scored), each at 1 Jun, 1 Jul and 1 Aug: CPC weekly Nino 3.4 = "
            "the latest week whose centre is at least 5 days before the issue date (published by then; current "
            "file values, not as issued); BoM weekly IOD = the latest weekly 'iodi' in the BoM issue in force on "
            "the issue date (JSON only from 2016, so n = 11); ERA5 DC = the CEMS-historical DC on the issue date, "
            "peat-belt mean; CHIRPS 90-day anomaly = the peat-belt mean of each cell's total over the 90 days "
            "ending the day before the issue date, minus the 2012-2026 mean of the same window (a fixed base "
            "leaves the ranks, and so rho, unchanged); also the CEMS forecast of September DC from the 1 Jun and "
            f"1 Aug starts. Start months not yet fetched for all 15 seasons when this was written (their "
            f"secondary rows are absent): {[m for m, ok in complete.items() if not ok] or 'none'}. CHIRPS seasons "
            f"not fetched (reported as missing): {rain_missing or 'none'}. (The 1 Jun and 1 Aug starts were fetched for every 4th day from 1 Aug, so their September means are "
            "over 2, 6, ..., 30 September; the 1 Jul start, the primary, uses all 30 days). Rain is negated so that, for every predictor, "
            "higher means more fire expected.",
        ],
        per_season=per_season, secondary=sec_res, secondary_values=sec.reset_index().to_dict(orient="records"),
        outcome_by_province={p: {str(k): int(v) for k, v in r.items()} for p, r in prov.iterrows()},
        permutation_p_one_sided=p_perm)

    # ── AN-2 ──────────────────────────────────────────────────────────────────────────────────────────────
    warn = {int(y): bool(x[i] >= 350) for i, y in enumerate(S.YEARS)}
    hits = sorted(y for y in bad5 if warn[y])
    fas = sorted(y for y in S.YEARS if warn[y] and y not in bad5)
    an2_pass = len(hits) >= 4 and len(fas) <= 2
    enso_val = {int(r["season"]): r["nino34_weekly_07-01"] for r in sec.reset_index().to_dict(orient="records")}
    ewarn = {y: bool(enso_val[y] >= 0.5) for y in S.YEARS}
    ehits = sorted(y for y in bad5 if ewarn[y])
    efas = sorted(y for y in S.YEARS if ewarn[y] and y not in bad5)
    S.write_check(
        "AN-2", "pass" if an2_pass else "fail",
        {"bad_seasons_warned": len(hits), "false_alarms": len(fas)}, None,
        "At least 4 of 5 bad seasons warned, with no more than 2 false alarms",
        [INPUT_VIIRS, INPUT_SEAS,
         {"dataset": "NOAA CPC weekly OISST Nino 3.4 anomalies (wksst9120.for)", "version": "fetched 2026-10-17",
          "dates": "weeks before 1 July 2012-2026", "url": "https://www.cpc.ncep.noaa.gov/data/indices/wksst9120.for"}],
        notes_common + [
            "Rule (spec): warn at 1 July if the CEMS ensemble-mean September DC over the peat belt (the AN-1 "
            "predictor) is >= 350. Bad season = top 5 of 15 by the AN-1 outcome.",
            f"Bad seasons: {sorted(bad5)}; warned: {sorted(y for y in S.YEARS if warn[y])}; hits {hits}; false "
            f"alarms {fas}.",
            "ENSO-only baseline, fixed before computing: warn at 1 July if CPC's weekly Nino 3.4 anomaly for the "
            "latest week published by then (centre at least 5 days before 1 July) is >= +0.5 C, the usual "
            f"El Nino threshold. It warned {sorted(y for y in S.YEARS if ewarn[y])}: hits {ehits}, false alarms "
            f"{efas}.",
            "No interval: the pass mark is a count over 15 seasons.",
        ],
        per_season=[{"season": y, "cems_fc_sep_dc_peat_belt_from_1jul": float(x[i]), "warned": warn[y],
                     "bad": y in bad5, "nino34_weekly_by_1jul": enso_val[y], "enso_rule_warned": ewarn[y]}
                    for i, y in enumerate(S.YEARS)],
        enso_baseline={"hits": len(ehits), "false_alarms": len(efas), "hit_seasons": ehits,
                       "false_alarm_seasons": efas})



def an4(em, obs, dc_last, y_out) -> None:
    import numpy as np
    import pandas as pd
    # ── AN-4a ─────────────────────────────────────────────────────────────────────────────────────────────
    seasons = list(range(1981, 2027))
    tab, res = [], {}
    last_obs = dc_last
    for region in ("peat_belt", "southern_sumatra", "southern_kalimantan"):
        o_all = obs[region]["mean"]
        o_all = o_all[(o_all.index.strftime("%m-%d") >= "08-01") & (o_all.index.strftime("%m-%d") <= "10-31")]
        res[region] = {}
        for sm in (4, 5, 6, 7, 8):
            got = set(em.loc[(em["start_month"] == sm) & (em["region"] == region), "year"])
            if not set(seasons) <= got:
                res[region][sm] = {"status": "not fetched in time", "seasons_present": len(set(seasons) & got)}
                continue
            thin = True                       # every start month: every 4th day from 1 Aug (season_fetch_ewds.py)
            o = o_all[thinned(o_all.index)] if thin else o_all
            obs_season = o.groupby(o.index.year).mean()
            obs_n = o.groupby(o.index.year).size()
            f_full, mem, n = fc_mean(em, sm, region, "08-01", "10-31", thin=thin)
            f26, _, n26 = fc_mean(em, sm, region, "08-01", "10-31", last_day=last_obs, thin=thin)
            f = f_full.copy()
            f.loc[2026] = f26.get(2026, np.nan)        # 2026: same days on both sides (1 Aug to the last observed)
            xv = f.reindex(seasons).to_numpy(float)
            ov = obs_season.reindex(seasons).to_numpy(float)
            r = S.spearman(xv, ov)
            ci4, nb4 = S.boot_spearman_ci(xv, ov)
            res[region][sm] = {"spearman_rho": r, "ci": ci4, "n_seasons": int(np.isfinite(xv * ov).sum()),
                               "perm_p_one_sided": S.perm_p_one_sided(xv, ov, n=20_000),
                               "days_per_season": "every 4th day from 1 Aug (23 days, 1 Aug-28 Oct)",
                               "forecast_days_by_season_min_max": [int(n.min()), int(n.max())] if len(n) else None}
            if region == "peat_belt":
                for i, yy in enumerate(seasons):
                    tab.append({"season": yy, "start_month": sm, "forecast_augoct_dc": xv[i],
                                "era5_augoct_dc": ov[i], "members": int(mem.get(yy, 0)),
                                "obs_days": int(obs_n.get(yy, 0))})
    rj = res["peat_belt"][6]["spearman_rho"]
    S.write_check(
        "AN-4a", "pass" if rj >= 0.45 else "fail", {"spearman_rho_june_start": rj},
        res["peat_belt"][6]["ci"], "rho >= 0.45 from the June start",
        [INPUT_SEAS, INPUT_HIST],
        [
            "46 seasons 1981-2026. Forecast: the ensemble-mean CEMS seasonal DC averaged over valid dates 1 Aug-"
            "31 Oct and over the peat belt (1 deg points weighted by the peat cells mapped to them); observed: "
            "CEMS fire historical DC (the ERA5-driven reanalysis) averaged over the same days and the 471 peat "
            "cells (0.25 deg).",
            f"2026: the observed record ends {pd.Timestamp(last_obs).date()} (EWDS intermediate stream), so for "
            "2026 both the forecast and the observation are averaged over 1 Aug to that day; every other season "
            "uses 1 Aug-31 Oct.",
            "Sub-regions (reported, fixed before computing): southern Sumatra = the peat cells of Jambi, South "
            "Sumatra, Bengkulu, Lampung and Bangka-Belitung (93); southern Kalimantan = the peat cells of Central "
            "and South Kalimantan (100).",
            f"Interval: season bootstrap ({S.N_BOOT} resamples of the 46 seasons, seed {S.SEED}). Observed DC "
            "1981-2011 is the consolidated product downloaded 22 Oct 2026; 2012-2026 the case's archived parts "
            "(consolidated) to 30 Jun 2026, intermediate from 1 Jul 2026 (identical over June 2026).",
            "Re-forecasts (25 members) to 2016 and live forecasts (51 members) from 2017 are pooled, as D-F4 "
            "states.",
            "Days used, fixed before any AN-4a value was computed: every start month's August-October mean is "
            "taken over every 4th day from 1 Aug (1 Aug, 5 Aug, ..., 28 Oct: 23 days), the same days on the "
            "forecast and the observed side. Why: EWDS ran one job of this account at a time, and on 22 Oct 2026 "
            "the April 1981-2003 request (every day, NetCDF) took 106 minutes and the July 2017-2026 request "
            "(30 days, 51 members) 53 minutes, so every day of every start would have taken well over half a day. "
            "DC is a slowly changing running index, so the 23-day mean stands in closely for the 92-day mean.",
            "Start months listed as 'not fetched in time' were still queued at EWDS when this was written; they "
            "are reported start months, not the pass mark.",
        ],
        by_start_month={reg: {str(k): v for k, v in d.items()} for reg, d in res.items()}, per_season=tab)



def an4b(obs, dc_last, y_out) -> None:
    import numpy as np
    import pandas as pd
    last_obs = dc_last
    # ── AN-4b ─────────────────────────────────────────────────────────────────────────────────────────────
    o = obs["peat_belt"]["mean"]
    o = o[(o.index.strftime("%m-%d") >= "08-01") & (o.index.strftime("%m-%d") <= "10-31")]
    dc_season = o.groupby(o.index.year).mean()
    dcv = dc_season.reindex(S.YEARS).to_numpy(float)
    r4b = S.spearman(dcv, y_out)
    ci4b, _ = S.boot_spearman_ci(dcv, y_out)
    extra = {}
    try:
        import season_modis_gfed as MG
        extra = MG.series(dc_season)
    except Exception as exc:                                  # noqa: BLE001
        extra = {"error": f"{type(exc).__name__}: {exc}"}
    S.write_check(
        "AN-4b", "pass" if r4b >= 0.60 else "fail", {"spearman_rho": r4b}, ci4b, "rho >= 0.60 (n = 15)",
        [INPUT_VIIRS, INPUT_HIST] + extra.get("inputs", []),
        [
            "Observed DC = the drought quantity of AN-4a: CEMS-historical (ERA5) DC averaged over 1 Aug-31 Oct and "
            f"the 471 peat cells; 2026 to {pd.Timestamp(last_obs).date()}, the latest day available. Fire: the AN-1 "
            "outcome (VIIRS S-NPP fire cell-days, study area, 1 Aug-15 Oct), n = 15 seasons 2012-2026.",
            f"Interval: season bootstrap ({S.N_BOOT} resamples, seed {S.SEED}).",
            "MODIS (2001-2026) and GFED5 are reported separately in 'separate_records' and are never spliced with "
            "VIIRS; they do not enter the pass mark.",
        ],
        per_season=[{"season": y, "era5_augoct_dc_peat_belt": float(dcv[i]),
                     "viirs_fire_cell_days": int(y_out[i])} for i, y in enumerate(S.YEARS)],
        separate_records=extra)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "all")
