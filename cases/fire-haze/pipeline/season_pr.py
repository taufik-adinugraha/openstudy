"""Season track: checks PR-1, PR-2 and PR-4 of spec/revamp-2026-10.md.

    python season_pr.py [pr1|pr2|pr4|all]      (heavy: run under flock ~/locks/heavy.lock)

Definitions the spec leaves open were fixed before computing and are written into each result's notes.
"""
from __future__ import annotations

import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import season_common as S  # noqa: E402
import season_nb as NB  # noqa: E402

INPUT_VIIRS = {"dataset": "NASA FIRMS VIIRS Suomi NPP 375 m active fires, the case's cleaned record "
                          "(fires_daily.parquet to 2026-08-30) plus the near-real-time feed to 2026-10-16, cleaned by "
                          "ingest_fires.clean", "version": "VIIRS_SNPP_SP collection 2 to 2026-04-27, VIIRS_SNPP_NRT "
                                                           "after", "dates": "2012-01-20 to 2026-10-16",
               "url": "https://firms.modaps.eosdis.nasa.gov/"}
INPUT_DC = {"dataset": "CEMS fire historical v1 (EWDS cems-fire-historical-v1): drought_code, "
                       "fine_fuel_moisture_code, ERA5-driven, 0.25 deg",
            "version": "system 4_1; the case's archived consolidated parts to 2026-06-30, the EWDS intermediate "
                       "stream from 2026-07-01 (fetched 22 Oct 2026)", "dates": "2012-01-01 to 2026-10-19",
            "url": "https://ewds.climate.copernicus.eu/datasets/cems-fire-historical-v1", "licence": "CC BY 4.0"}
COMMON = [
    "Study cells (amendment A1): 1,539 Indonesian land cells 95-119 E; peat cells: the 471 flagged peat_frac > 0.",
    "Detections: S-NPP 375 m, the case's filters (low confidence dropped, type 0 where the field exists, static "
    "mask), counted per 0.25 deg cell and day.",
    "Dryness: CEMS fire historical v1 DC and FFMC on the same 0.25 deg cells; days to 2026-06-30 (where the case's "
    "archived 2026 part ends) from the case's consolidated parts, from 2026-07-01 from the EWDS intermediate stream "
    "(EWDS's consolidated 2026 stops at July); over June 2026 the two agree exactly (data/season/dc_seam_2026.json). Cell-days without a DC or FFMC value "
    "(coastal cells the 0.25 deg land mask misses) are left out.",
]


def panel(peat_only: bool = False):
    """Every study cell-day 2012-01-20..2026-10-16 with DC, FFMC and detections (0 when none)."""
    import numpy as np
    import pandas as pd
    cells = S.study_cells()
    if peat_only:
        cells = cells[cells["peat"]]
    rec, meta = S.snpp_cell_days()
    rec = rec[rec["cell"].isin(set(cells["cell"]))]
    dc = S.dc_table(("cell", "day", "dc", "ffmc"))
    dc = dc[(dc["day"] >= pd.Timestamp("2012-01-20")) & (dc["day"] <= pd.Timestamp(S.SNPP_END))
            & dc["cell"].isin(set(cells["cell"]))]
    d = dc.merge(rec, on=["cell", "day"], how="left")
    d["n_fire"] = d["n_fire"].fillna(0).astype("int32")
    lost = int(rec["n_fire"].sum() - d["n_fire"].sum())
    d = d.merge(cells[["cell", "peat", "adm1_name", "island", "group", "sblock"]], on="cell")
    d["year"] = d["day"].dt.year.astype("int16")
    d["month"] = (d["day"].dt.month - 1).astype("int8")
    d["week"] = ((d["day"] - pd.to_datetime(d["year"].astype(str) + "-01-01")).dt.days // S.BLOCK_DAYS).astype("int16")
    return d, {"snpp": meta, "detections_without_dc": lost,
               "cell_days_missing_dc_or_ffmc": int(d[["dc", "ffmc"]].isna().any(axis=1).sum())}


def panel_lean(peat: bool):
    """PR-1's cell-days for the peat (or non-peat) study cells only, with just the columns the model and the
    bootstrap use, in compact types: cell, n_fire, dc, ffmc, year, month (0-11), week (from 1 Jan), sblock.
    (The first PR-1 run built the full panel with province and island strings and was killed for memory.)"""
    import numpy as np
    import pandas as pd
    cells = S.study_cells()
    cells = cells[cells["peat"] == peat][["cell", "sblock"]]
    keep = [int(c) for c in cells["cell"]]
    rec, meta = S.snpp_cell_days()
    rec = rec[rec["cell"].isin(set(keep))]
    rec["day"] = rec["day"].astype("datetime64[ns]")
    dc = pd.read_parquet(S.DCF, columns=["cell", "day", "dc", "ffmc"], filters=[("cell", "in", keep)])
    dc["day"] = pd.to_datetime(dc["day"]).astype("datetime64[ns]")
    dc = dc[(dc["day"] >= pd.Timestamp("2012-01-20")) & (dc["day"] <= pd.Timestamp(S.SNPP_END))]
    d = dc.merge(rec[["cell", "day", "n_fire"]], on=["cell", "day"], how="left")
    del dc
    meta = {"snpp": meta, "detections_without_dc": int(rec["n_fire"].sum() - d["n_fire"].sum()),
            "cell_days_missing_dc_or_ffmc": int(d[["dc", "ffmc"]].isna().any(axis=1).sum())}
    d["n_fire"] = d["n_fire"].fillna(0).astype("int32")
    d["year"] = d["day"].dt.year.astype("int16")
    d["month"] = (d["day"].dt.month - 1).astype("int8")
    d["week"] = ((d["day"].dt.dayofyear - 1) // S.BLOCK_DAYS).astype("int8")
    d["sblock"] = d["cell"].map(cells.set_index("cell")["sblock"]).astype("int32")
    d["cell"] = d["cell"].astype("int32")
    d = d.drop(columns=["day"])
    S.log(f"PR-1 lean panel ({'peat' if peat else 'non-peat'}): {len(d):,} cell-days, "
          f"{d.memory_usage(deep=True).sum() / 2**20:.0f} MB")
    return d, meta


# ── PR-1 ──────────────────────────────────────────────────────────────────────────────────────────────────
def pr1_split(d, label: str, boot: bool, rng_seed: int):
    import numpy as np
    d = d[d["dc"].notna() & d["ffmc"].notna()].reset_index(drop=True)
    cid, cells = np.unique(d["cell"].to_numpy(), return_inverse=True)
    K = len(cid)
    y = d["n_fire"].to_numpy(float)
    b = NB.dc_bin(d["dc"].to_numpy())
    m = d["month"].to_numpy().astype(np.int64)
    f = d["ffmc"].to_numpy(float)
    yr = d["year"].to_numpy()
    c = cells.astype(np.int64)
    train = (yr >= 2012) & (yr <= 2015)
    hi = d["dc"].to_numpy() >= 400
    t0 = time.time()
    mod = NB.fit(y[train], c[train], b[train], m[train], f[train], np.ones(train.sum()), K)
    S.log(f"PR-1 {label}: fit {time.time()-t0:.1f}s, {mod['iterations']} it, alpha {mod['alpha']:.3f}, "
          f"cells with training detections {int(mod['ok'].sum())}/{K}")
    ok = mod["ok"][c]
    mu = np.where(ok, NB.predict(mod, c, b, m, f), 0.0)
    per_year = []
    for yy in range(2012, 2027):
        s = (yr == yy) & hi & ok
        s_all = (yr == yy) & ok
        per_year.append({"year": yy, "dc400_cell_days": int(s.sum()), "observed": float(y[s].sum()),
                         "expected": float(mu[s].sum()),
                         "obs_over_exp": float(y[s].sum() / mu[s].sum()) if mu[s].sum() > 0 else None,
                         "all_days_obs_over_exp": float(y[s_all].sum() / mu[s_all].sum())
                         if mu[s_all].sum() > 0 else None,
                         "dc400_detections_in_cells_without_training_fire": float(y[(yr == yy) & hi & ~ok].sum())})
    by_bin = []
    for yy in (2019, 2023, 2026):
        for k in range(5):
            s = (yr == yy) & (b == k) & ok
            by_bin.append({"year": yy, "dc_bin": ["<200", "200-300", "300-400", "400-500", ">=500"][k],
                           "cell_days": int(s.sum()), "observed": float(y[s].sum()), "expected": float(mu[s].sum())})
    test = np.isin(yr, [2019, 2023, 2026]) & hi
    O, E = y[test & ok].sum(), mu[test & ok].sum()
    ratio = float(O / E)
    # leave one year out within 2012-2015
    loyo = []
    for yy in range(2012, 2016):
        tr = train & (yr != yy)
        mm = NB.fit(y[tr], c[tr], b[tr], m[tr], f[tr], np.ones(tr.sum()), K, init=mod, alpha_mode="end")
        okk = mm["ok"][c]
        s = (yr == yy) & hi & okk
        s_all = (yr == yy) & okk
        mu_y = NB.predict(mm, c[s], b[s], m[s], f[s])
        mu_all = NB.predict(mm, c[s_all], b[s_all], m[s_all], f[s_all])
        loyo.append({"left_out": yy, "dc400_cell_days": int(s.sum()), "observed": float(y[s].sum()),
                     "expected": float(mu_y.sum()),
                     "obs_over_exp": float(y[s].sum() / mu_y.sum()) if s.sum() and mu_y.sum() > 0 else None,
                     "all_days_obs_over_exp": float(y[s_all].sum() / mu_all.sum()),
                     "cells_without_training_fire": int((~mm["ok"]).sum())})
    ci, nb = None, 0
    if boot:
        # space-time blocks: 2 x 2 deg x 7 days within each year; training years resampled over all their
        # blocks (the model is refitted), test years over the blocks holding DC >= 400 cell-days
        blk_key = (d["year"].astype(np.int64) * 10_000_000 + d["sblock"].astype(np.int64) * 100
                   + d["week"].astype(np.int64)).to_numpy()
        bid, binv = np.unique(blk_key, return_inverse=True)
        groups = []
        for yy in range(2012, 2016):
            groups.append(np.unique(binv[train & (yr == yy)]))
        for yy in (2019, 2023, 2026):
            groups.append(np.unique(binv[test & (yr == yy)]))
        rng = np.random.default_rng(rng_seed)
        rel = train | test
        idx = np.flatnonzero(rel)
        ci_vals = []
        t1 = time.time()
        for i in range(S.N_BOOT):
            mult = np.zeros(len(bid))
            for g in groups:
                np.add.at(mult, rng.choice(g, size=len(g), replace=True), 1.0)
            w = mult[binv[idx]]
            tr_i = train[idx]
            mb = NB.fit(y[idx][tr_i], c[idx][tr_i], b[idx][tr_i], m[idx][tr_i], f[idx][tr_i], w[tr_i], K,
                        init=mod, alpha_mode="end", tol=1e-5)
            te_i = test[idx] & mb["ok"][c[idx]] & (w > 0)
            sel = idx[te_i]
            mu_b = NB.predict(mb, c[sel], b[sel], m[sel], f[sel])
            Ob, Eb = float((w[te_i] * y[sel]).sum()), float((w[te_i] * mu_b).sum())
            if Eb > 0:
                ci_vals.append(Ob / Eb)
            if i % 200 == 199:
                S.log(f"  PR-1 {label} bootstrap {i+1}/{S.N_BOOT} ({time.time()-t1:.0f}s)")
        ci_vals = np.asarray(ci_vals)
        ci = [float(np.quantile(ci_vals, 0.025)), float(np.quantile(ci_vals, 0.975))]
        nb = len(ci_vals)
    return {"obs_over_exp": ratio, "observed": float(O), "expected": float(E), "ci": ci, "n_boot": nb,
            "coefficients": NB.named(mod["theta"]), "alpha_nb2": mod["alpha"], "cells": K,
            "cells_with_training_detections": int(mod["ok"].sum()), "iterations": mod["iterations"],
            "per_year": per_year, "by_dc_bin": by_bin, "loyo_2012_2015": loyo}


def pr1(boot_contrast: bool = False):
    import gc
    dp, meta = panel_lean(True)
    peat = pr1_split(dp, "peat", boot=True, rng_seed=S.SEED)
    del dp
    gc.collect()
    dn, meta_non = panel_lean(False)
    non = pr1_split(dn, "non-peat", boot=boot_contrast, rng_seed=S.SEED)
    del dn
    meta = {"peat": meta, "non_peat": meta_non}
    lo = [r["obs_over_exp"] for r in peat["loyo_2012_2015"]]
    incon = any((v is None) or (v < 0.8) or (v > 1.25) for v in lo)
    r, ci = peat["obs_over_exp"], peat["ci"]
    status = "inconclusive" if incon else ("pass" if (r <= 0.70 and ci[1] < 0.90) else "fail")
    S.write_check(
        "PR-1", status, {"obs_over_exp_peat_dc400_2019_2023_2026": r,
                         "loyo_obs_over_exp_2012_2015": dict(zip(range(2012, 2016), lo))}, ci,
        "For DC >= 400 in 2019, 2023 and 2026 pooled: observed/expected <= 0.70, upper 95% bound < 0.90. "
        "Inconclusive if leave-one-year-out within 2012-2015 gives observed/expected outside 0.8-1.25",
        [INPUT_VIIRS, INPUT_DC],
        COMMON + [
            "Model (spec): negative binomial (NB2, log link) of detections per cell-day on DC bins (<200, 200-300, "
            "300-400, 400-500, >=500; lower edges inclusive), FFMC (linear), month (12 levels) and cell fixed "
            "effects; dispersion by maximum likelihood; fitted on every cell-day of 2012-01-20..2015-12-31; "
            "predicts 2016-2026 (2026 to 16 Oct). Peat cells are the primary; non-peat cells are the contrast, "
            "fitted separately.",
            "Statistic: sum of observed detections / sum of expected over peat cell-days with DC >= 400 in 2019, "
            "2023 and 2026 pooled.",
            "Cells with no detection in the training years have no finite cell effect; they are left out of both "
            "observed and expected (their DC >= 400 detections per year are listed in per_year).",
            "Inconclusive rule, read before computing: each of 2012-2015 left out in turn, the model refitted on "
            "the other three years, and observed/expected computed on the left-out year's peat cell-days with "
            "DC >= 400 (the same subset as the statistic); inconclusive if ANY of the four is outside 0.8-1.25 "
            "(or undefined). The all-days ratio is reported beside it.",
            f"Interval: space-time block bootstrap, {S.N_BOOT} resamples, seed {S.SEED}. Blocks are 2 x 2 deg "
            "x 7 days (weeks counted from 1 January), resampled with replacement within each year: the training "
            "years over all their blocks with the model refitted on every resample (so the interval carries the "
            "model's own uncertainty), the test years over the blocks holding DC >= 400 peat cell-days. "
            "Percentile interval.",
            "Non-peat contrast: point estimates and its own leave-one-year-out values only. Its 2,000-refit "
            "bootstrap was not run, to keep the shared machine's heavy-job lock free (the check's status does not "
            "depend on it).",
            f"Data notes: {meta}",
        ],
        peat=peat, non_peat_contrast=non)


# ── PR-2 ──────────────────────────────────────────────────────────────────────────────────────────────────
def pr2(d, meta):
    import numpy as np
    import pandas as pd
    md = d["day"].dt.strftime("%m-%d")
    s = d[d["peat"] & d["year"].isin([2015, 2026]) & (md >= "08-01") & (md <= "10-16") & (d["dc"] >= 400)].copy()
    s["wk"] = ((s["day"] - pd.to_datetime(s["year"].astype(str) + "-08-01")).dt.days // S.BLOCK_DAYS)
    s["blk"] = s["year"].astype(np.int64) * 1_000_000 + s["sblock"].astype(np.int64) * 100 + s["wk"]
    bid, binv = np.unique(s["blk"].to_numpy(), return_inverse=True)
    yr = s["year"].to_numpy()
    y = s["n_fire"].to_numpy(float)

    def rates(w, mask):
        out = {}
        for yy in (2015, 2026):
            mm = mask & (yr == yy)
            out[yy] = (float((w[mm] * y[mm]).sum()), float(w[mm].sum()))
        return out

    units = {"all peat": np.ones(len(s), bool)}
    for isl in sorted(s["island"].unique()):
        units[f"island: {isl}"] = (s["island"] == isl).to_numpy()
    for p in sorted(s["adm1_name"].unique()):
        units[f"province: {p}"] = (s["adm1_name"] == p).to_numpy()
    one = np.ones(len(s))
    point = {}
    for k, mk in units.items():
        r = rates(one, mk)
        point[k] = {"detections_2015": r[2015][0], "cell_days_2015": r[2015][1],
                    "detections_2026": r[2026][0], "cell_days_2026": r[2026][1],
                    "rate_2015": r[2015][0] / r[2015][1] if r[2015][1] else None,
                    "rate_2026": r[2026][0] / r[2026][1] if r[2026][1] else None}
        point[k]["ratio_2026_over_2015"] = (point[k]["rate_2026"] / point[k]["rate_2015"]
                                            if point[k]["rate_2015"] and point[k]["rate_2026"] is not None else None)
    rng = np.random.default_rng(S.SEED)
    groups = [np.unique(binv[yr == yy]) for yy in (2015, 2026)]
    boot = {k: [] for k in units}
    for i in range(S.N_BOOT):
        mult = np.zeros(len(bid))
        for g in groups:
            np.add.at(mult, rng.choice(g, size=len(g), replace=True), 1.0)
        w = mult[binv]
        for k, mk in units.items():
            r = rates(w, mk)
            if r[2015][1] > 0 and r[2026][1] > 0 and r[2015][0] > 0:
                boot[k].append((r[2026][0] / r[2026][1]) / (r[2015][0] / r[2015][1]))
    for k in units:
        v = np.asarray(boot[k])
        point[k]["ci"] = [float(np.quantile(v, 0.025)), float(np.quantile(v, 0.975))] if len(v) >= max(2, S.N_BOOT // 2) else None
        point[k]["n_boot"] = int(len(v))
    allp = point["all peat"]
    status = "pass" if (allp["ratio_2026_over_2015"] <= 0.70 and allp["ci"][1] < 0.90) else "fail"
    S.write_check(
        "PR-2", status, {"ratio_2026_over_2015_all_peat": allp["ratio_2026_over_2015"]}, allp["ci"],
        "Ratio <= 0.70, upper 95% bound < 0.90",
        [INPUT_VIIRS, INPUT_DC],
        COMMON + [
            "Metric (spec): detections per peat cell-day with DC >= 400 (the cell-day's own DC), 1 Aug-16 Oct, "
            "2026 against 2015; pooled over the 471 peat cells (the pass mark), then by island and province "
            "(reported).",
            f"Interval: space-time block bootstrap, {S.N_BOOT} resamples, seed {S.SEED}; blocks of 2 x 2 deg x "
            "7 days counted from 1 August, resampled with replacement within each year; the same draws give "
            "every island's and province's interval (a block's rows are split by province). Percentile interval; "
            "none where a year has no DC >= 400 peat cell-days in that unit.",
            "2015's DC is the consolidated product, 2026's the intermediate stream (from 1 Jul 2026).",
            "Seen before this spec: season totals of detections (spec, 'Seen before'), not this ratio.",
        ],
        by_unit=point, data_notes=meta)


# ── PR-4 ──────────────────────────────────────────────────────────────────────────────────────────────────
def pr4(d, meta):
    import numpy as np
    import pandas as pd
    seasons = (2015, 2019, 2023, 2026)
    md = d["day"].dt.strftime("%m-%d")
    s = d[d["peat"] & d["year"].isin(seasons) & (md >= "06-01") & (md <= "10-16")].copy()
    cells = S.study_cells()
    peat = cells[cells["peat"]]

    def lags(sub, cell_mult):
        """sub: rows of one group; cell_mult: weight per cell (bootstrap multiplicity)."""
        w = sub["cell"].map(cell_mult).to_numpy(float)
        res = {}
        tot15 = float((w * sub["n_fire"].to_numpy())[sub["year"].to_numpy() == 2015].sum())
        for yy in seasons:
            q = sub["year"].to_numpy() == yy
            day = sub["day"].to_numpy()[q]
            ww = w[q]
            dc = sub["dc"].to_numpy()[q]
            nf = sub["n_fire"].to_numpy()[q]
            has = np.isfinite(dc)
            frame = pd.DataFrame({"day": day, "w": ww * has, "dry": ww * (has & (dc >= 400)), "fire": ww * nf})
            g = frame.groupby("day").sum().sort_index()
            share = g["dry"] / g["w"].where(g["w"] > 0)
            dry_on = share.index[share.to_numpy() >= 0.25]
            cum = g["fire"].cumsum()
            fire_on = cum.index[cum.to_numpy() >= 0.10 * tot15] if tot15 > 0 else []
            D = pd.Timestamp(dry_on[0]) if len(dry_on) else None
            F = pd.Timestamp(fire_on[0]) if len(fire_on) else None
            res[yy] = {"dryness_onset": D, "fire_onset": F, "lag_days": (F - D).days if (D is not None and F is not None)
                       else None}
        return res, tot15

    out, boots = {}, {}
    rng = np.random.default_rng(S.SEED)
    for gname in S.PR4_GROUPS:
        sub = s[s["group"] == gname]
        gcells = peat[peat["group"] == gname]
        one = {c: 1.0 for c in gcells["cell"]}
        res, tot15 = lags(sub, one)
        base = res[2015]["lag_days"]
        longer = {yy: (res[yy]["lag_days"] - base) if (res[yy]["lag_days"] is not None and base is not None) else None
                  for yy in (2019, 2023, 2026)}
        n_ok = sum(1 for v in longer.values() if v is not None and v >= 14)
        # spatial-block bootstrap of the lag differences: 2 x 2 deg blocks of the group's peat cells, whole series
        blocks = gcells.groupby("sblock")["cell"].apply(list).to_dict()
        keys = list(blocks)
        diffs = {yy: [] for yy in (2019, 2023, 2026)}
        for i in range(S.N_BOOT):
            mult = {c: 0.0 for c in gcells["cell"]}
            for k in rng.choice(len(keys), size=len(keys), replace=True):
                for c in blocks[keys[k]]:
                    mult[c] += 1.0
            rb, _ = lags(sub, mult)
            for yy in diffs:
                if rb[yy]["lag_days"] is not None and rb[2015]["lag_days"] is not None:
                    diffs[yy].append(rb[yy]["lag_days"] - rb[2015]["lag_days"])
        ci = {yy: ([float(np.quantile(v, 0.025)), float(np.quantile(v, 0.975))] if len(v) >= max(2, S.N_BOOT // 2) else None)
              for yy, v in diffs.items()}
        out[gname] = {"provinces": S.PR4_GROUPS[gname], "peat_cells": int(len(gcells)),
                      "detections_2015_jun1_oct16": tot15,
                      "seasons": {str(yy): {k: (str(v.date()) if isinstance(v, pd.Timestamp) else v)
                                            for k, v in r.items()} for yy, r in res.items()},
                      "lag_longer_than_2015_days": {str(k): v for k, v in longer.items()},
                      "lag_difference_ci": {str(k): v for k, v in ci.items()},
                      "bootstrap_defined": {str(k): len(v) for k, v in diffs.items()},
                      "seasons_with_lag_14_days_longer": n_ok, "group_passes": n_ok >= 2}
        S.log(f"PR-4 {gname}: {out[gname]['seasons']} longer {longer}")
    n_groups = sum(1 for g in out.values() if g["group_passes"])
    S.write_check(
        "PR-4", "pass" if n_groups >= 2 else "fail", {"groups_passing": n_groups}, None,
        "Lag at least 14 days longer than in 2015 in at least 2 of the 3 later drought seasons (2019, 2023, 2026), in "
        "at least 2 of 3 province groups",
        [INPUT_VIIRS, INPUT_DC],
        COMMON + [
            "Province groups, defined from the provinces before computing (every study peat cell in exactly one): "
            "A northern and central Sumatra = Aceh, North Sumatra, West Sumatra, Riau, Riau Islands (138 peat "
            "cells); B southern Sumatra = Jambi, South Sumatra, Bengkulu, Lampung, Bangka-Belitung Islands (93); "
            "C Kalimantan = West, Central, South, East and North Kalimantan (240). They follow the rainfall regimes "
            "the anticipation research separates (equatorial Sumatra with two dry seasons; monsoonal southern "
            "Sumatra; Kalimantan).",
            "Window, fixed before computing: 1 June-16 October of each season (16 October is where the 2026 record "
            "ends, so every season gets the same window).",
            "Dryness onset: the first day from 1 June on which at least 25% of the group's peat cells (those with "
            "a DC value that day) have DC >= 400.",
            "Fire onset: the first day from 1 June on which the group's peat-cell detections, accumulated from "
            "1 June, reach 10% of the group's 2015 total over the same window (1 Jun-16 Oct 2015).",
            "Lag = fire onset minus dryness onset (days; negative if fire came first). A season without either "
            "onset in the window has no lag and cannot count as 14 days longer.",
            f"Interval (reported, the pass mark has none): spatial block bootstrap of the lag differences, the "
            f"group's peat cells resampled in 2 x 2 deg blocks with their whole series, {S.N_BOOT} resamples, seed "
            f"{S.SEED}; the 2015 total is recomputed on each resample.",
        ],
        groups=out, data_notes=meta)


def main(which: str = "all") -> None:
    if which in ("pr2", "pr4", "pr24"):
        d, meta = panel(peat_only=True)          # PR-2 and PR-4 use the peat cells only (light: no lock needed)
        S.log(f"panel (peat): {len(d):,} cell-days; {meta}")
        if which in ("pr2", "pr24"):
            pr2(d, meta)
        if which in ("pr4", "pr24"):
            pr4(d, meta)
    if which in ("pr1", "all"):
        pr1()


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "all")
