"""Check PR-5, peat-care villages (spec/revamp-2026-10.md): staggered difference-in-differences on VIIRS detections per
km2 of peat, programme villages (Desa Peduli Gambut, PRIMS dpg_publik) against matched villages, with DC-days as a
covariate. Pass: at least 20% fewer detections after entry in the drought seasons 2019, 2023 and 2026, with no
pre-trend.

    python3 -I pipeline/place_pr5.py villages   -> data/place_work/pr5_villages.parquet, pr5_panel.parquet
    python3 -I pipeline/place_pr5.py check      -> data/checks/PR-5.json

Choices the spec leaves open, fixed before any outcome was computed, are in DECISIONS (copied into the notes).
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import place_common as pc  # noqa: E402
import place_cpois as cp  # noqa: E402

PRIMS = pc.DATA / "raw" / "prims"
CODAB = pc.RAW / "codab" / "idn_admin_boundaries.gdb.zip"
DC_TABLE = pc.SHARED / "cems_dc_ffmc" / "dc_ffmc_study.parquet"
PROVINCES = {"Riau": "14", "Jambi": "15", "Sumatera Selatan": "16", "Kalimantan Barat": "61",
             "Kalimantan Tengah": "62", "Kalimantan Selatan": "63"}
YEARS = list(range(2012, 2027))
PRE = (2012, 2013, 2014, 2015, 2016)
DROUGHT = (2019, 2023, 2026)
GRID = 0.001
MIN_PEAT_KM2 = 1.0
K = 3
DC_MIN = 400.0
BLOCK_DEG = 0.9
WINDOW_END_2026 = "2026-10-16"

DECISIONS = [
    "Villages: OCHA/HDX COD-AB Indonesia ADM4 (BPS, CC BY-IGO) in the six study-area provinces that have peat-care "
    "villages: Riau, Jambi, South Sumatra, West, Central and South Kalimantan (Papua's 32 are outside the study area).",
    "Programme villages: the 1,023 PRIMS dpg_publik records outside Papua, joined to COD-AB by geometry only. A COD-AB "
    "village is a programme village if it holds at least 50% of a record's polygon, or if at least 50% of the village "
    "lies inside one (a record drawn on an older, larger village that BPS later split). Records linked to no village "
    "are dropped and counted. Entry year = 'tahun' (2017-2023), the earliest if several records fall on one village. "
    "(Changed on 2026-10-22 before any outcome was computed: the first rule joined by village code, but COD-AB carries "
    "BPS codes and PRIMS the home ministry's, a different system; all 92 codes that coincided named a different "
    "village from the one the polygons overlap.)",
    "Control pool: COD-AB villages of the same provinces that are not programme villages and whose area overlaps the "
    "programme polygons by less than 10% (more may be the same village drawn differently, or a part of one).",
    "Peat: PEATGRIDS > 0.05 m. A village's peat area = the 0.001 degree pixels (about 111 m) whose centres lie in the "
    "village and on peat; villages with less than 1 km2 of peat are left out (programme and control alike).",
    "Outcome: the case's cleaned S-NPP detections on peat inside the village (same 0.001 degree village raster), per "
    "calendar year 2012-2025 and 1 January-16 October 2026. Detections per km2 of peat enter as counts with the "
    "village's fixed effect, which is the same model.",
    "DC-days: days of the same window with CEMS Drought Code >= 400 (the spec's dryness threshold) in the case's 0.25 "
    "degree cell holding the village's peat centroid, from the season track's table (case parts to 2026-07-31, EWDS "
    "intermediate stream after); a village whose cell has no Drought Code takes the nearest cell that has one "
    "(counted in villages_with_dc_from_nearest_cell).",
    "Matching (with replacement): each programme village takes the 3 nearest pool villages of its own province by "
    "Mahalanobis distance on asinh(2015 detections per km2 of peat), asinh(mean 2012-2014 and 2016 detections per km2 "
    "of peat) and log(peat area); covariance from all villages of the six provinces. 2012-2016 precede every entry.",
    "Model: stacked difference-in-differences, one stack per entry year g: its programme villages and their matches, "
    "all years 2012-2026 except g itself (entry within the year is undated). Poisson likelihood with village-by-stack "
    "and year-by-stack fixed effects (the unit effects profiled out, place_cpois.py) and regressors: after-entry "
    "(t > g) x drought season (2019, 2023, 2026), after-entry x other years, and DC-days. A control matched k times "
    "in a stack counts k times.",
    "Effect = exp(coefficient of after-entry x drought season) - 1; per-season effects (2019, 2023, 2026 separately) "
    "are reported from a second model with one after-entry term per drought season.",
    "Pre-trend: the same stacks restricted to the years before entry, with a linear term programme x (t - g) instead "
    "of the after-entry terms; 'no pre-trend' = its 95% interval contains 0. Pre-entry treated/control detection "
    "ratios by year are reported.",
    "Uncertainty: bootstrap over 100 km blocks (0.9 degree squares) of the programme villages, each carrying its "
    "matches; 2,000 resamples, seed 20261022; 95% percentile intervals.",
    "Pass: effect <= -20% (ratio <= 0.80) and no pre-trend. The spec sets no interval for the effect, so its "
    "interval is reported but is not part of the pass mark.",
]


def villages() -> None:
    import geopandas as gpd
    import pyogrio
    from rasterio.features import rasterize
    from rasterio.transform import from_origin
    full = f"/vsizip/{CODAB}/idn_admin_boundaries.gdb"
    where = "adm1_pcode IN (" + ",".join(f"'ID{c}'" for c in PROVINCES.values()) + ")"
    v = pyogrio.read_dataframe(full, layer="idn_admin4", where=where,
                               columns=["adm4_pcode", "adm4_name", "adm2_pcode", "adm1_pcode", "valid_on"])
    v = v.to_crs(4326).reset_index(drop=True)
    v["pcode"] = v["adm4_pcode"].astype(str)
    v["prov"] = v["adm1_pcode"].astype(str)
    v["vid"] = np.arange(1, len(v) + 1)
    pc.log(f"COD-AB villages in the six provinces: {len(v):,}")

    dpg = gpd.read_file(PRIMS / "dpg_publik.geojson").to_crs(4326)
    dpg = dpg[dpg["provinsi"].str.strip().str.lower() != "papua"].reset_index(drop=True)
    assert not v["pcode"].duplicated().any(), "duplicate COD-AB village codes"
    # spatial join only (see DECISIONS: the two code systems differ), shares on an equal-area projection
    ea = "+proj=cea +lon_0=110 +lat_ts=0 +datum=WGS84"
    v_ea = v[["vid", "geometry"]].to_crs(ea)
    v_ea["v_area"] = v_ea.area
    d_ea = dpg[["tahun", "geometry"]].to_crs(ea).reset_index().rename(columns={"index": "di"})
    d_ea["d_area"] = d_ea.area
    ov = gpd.overlay(d_ea, v_ea, how="intersection", keep_geom_type=True)
    ov["a"] = ov.area
    ov["s_dpg"], ov["s_vil"] = ov["a"] / ov["d_area"], ov["a"] / ov["v_area"]
    link = ov[(ov["s_dpg"] >= 0.5) | (ov["s_vil"] >= 0.5)]
    v["entry"] = v["vid"].map(link.groupby("vid")["tahun"].min())
    rec = pd.DataFrame({"di": d_ea["di"], "tahun": d_ea["tahun"], "provinsi": dpg["provinsi"]})
    rec["villages_linked"] = rec["di"].map(link.groupby("di").size()).fillna(0).astype(int)
    rec["by_holding_half_of_polygon"] = rec["di"].isin(link.loc[link["s_dpg"] >= 0.5, "di"])
    rec["by_half_of_village_inside"] = rec["di"].isin(link.loc[link["s_vil"] >= 0.5, "di"])
    # overlap of every village with the programme polygons (for the control pool), from the same overlay
    v["dpg_overlap"] = (v["vid"].map(ov.groupby("vid")["a"].sum()).fillna(0.0) / v_ea["v_area"].to_numpy()).clip(upper=1.0)
    # peat area and the village raster, province by province
    peat, cells = pc.Peat(), pc.study_cells()
    vv = pd.read_parquet(pc.WORK / "viirs_clean.parquet", columns=["lat", "lon", "acq_date", "year"])
    vv = vv[peat.is_peat(vv["lat"].to_numpy(), vv["lon"].to_numpy())]
    v["peat_km2"] = 0.0
    v["peat_lat"] = np.nan
    v["peat_lon"] = np.nan
    counts = []
    for prov, gp in v.groupby("prov"):
        w, s, e, n = gp.total_bounds
        w, s, e, n = np.floor(w / GRID) * GRID, np.floor(s / GRID) * GRID, np.ceil(e / GRID) * GRID, np.ceil(n / GRID) * GRID
        nx, ny = int(round((e - w) / GRID)), int(round((n - s) / GRID))
        tr = from_origin(w, n, GRID, GRID)
        ras = rasterize(((g, int(i)) for g, i in zip(gp.geometry, gp["vid"])), out_shape=(ny, nx), transform=tr,
                        fill=0, dtype="int32")
        lat_c = n - (np.arange(ny) + 0.5) * GRID
        lon_c = w + (np.arange(nx) + 0.5) * GRID
        pr, _, okr = peat.index(lat_c, np.full(ny, lon_c.mean()))
        _, pcl, okc = peat.index(np.full(nx, lat_c.mean()), lon_c)
        pm = peat.mask()[np.ix_(pr, pcl)] & np.outer(okr, okc)
        area_row = (GRID * 110.574) * (GRID * 111.320 * np.cos(np.radians(lat_c)))
        m = pm & (ras > 0)
        rows, colsx = np.nonzero(m)
        ids = ras[m]
        a = area_row[rows]
        tot = np.bincount(ids, weights=a, minlength=v["vid"].max() + 1)
        sl = np.bincount(ids, weights=a * lat_c[rows], minlength=v["vid"].max() + 1)
        so = np.bincount(ids, weights=a * lon_c[colsx], minlength=v["vid"].max() + 1)
        idx = gp["vid"].to_numpy()
        v.loc[gp.index, "peat_km2"] = tot[idx]
        with np.errstate(invalid="ignore", divide="ignore"):
            v.loc[gp.index, "peat_lat"] = sl[idx] / tot[idx]
            v.loc[gp.index, "peat_lon"] = so[idx] / tot[idx]
        # detections on peat inside the province's villages
        dd = vv[(vv["lon"] >= w) & (vv["lon"] < e) & (vv["lat"] >= s) & (vv["lat"] < n)]
        r = np.floor((n - dd["lat"].to_numpy()) / GRID).astype(np.int64)
        c = np.floor((dd["lon"].to_numpy() - w) / GRID).astype(np.int64)
        ok = (r >= 0) & (r < ny) & (c >= 0) & (c < nx)
        vid = np.zeros(len(dd), np.int64)
        vid[ok] = ras[r[ok], c[ok]]
        keep = vid > 0
        counts.append(pd.DataFrame({"vid": vid[keep], "year": dd["year"].to_numpy()[keep]}))
        pc.log(f"  province {prov}: {len(gp):,} villages, peat {tot[idx].sum():,.0f} km2, "
               f"{int(keep.sum()):,} detections on peat")
        del ras, pm, m
    cnt = pd.concat(counts).groupby(["vid", "year"]).size().rename("n").reset_index()
    # the study area check (A1) on the peat centroid
    ok = v["peat_lat"].notna()
    v["in_study"] = False
    v.loc[ok, "in_study"] = pc.in_study(v.loc[ok, "peat_lat"].to_numpy(), v.loc[ok, "peat_lon"].to_numpy(), cells)
    v["cell"] = np.nan
    v.loc[ok, "cell"] = pc.cell_of(v.loc[ok, "peat_lat"].to_numpy(), v.loc[ok, "peat_lon"].to_numpy())
    v["block"] = (np.floor((v["peat_lat"] - pc.LAT0) / BLOCK_DEG) * 1000 + np.floor((v["peat_lon"] - pc.LON0) / BLOCK_DEG))
    keep_cols = ["vid", "pcode", "prov", "entry", "dpg_overlap", "peat_km2", "peat_lat", "peat_lon", "in_study", "cell",
                 "block"]
    v[keep_cols].to_parquet(pc.WORK / "pr5_villages.parquet", index=False)
    cnt.to_parquet(pc.WORK / "pr5_counts.parquet", index=False)
    rec.to_parquet(pc.WORK / "pr5_dpg_map.parquet", index=False)
    pc.log(f"programme records linked: {int((rec['villages_linked'] > 0).sum())} of {len(rec)}; "
           f"programme villages {int(v['entry'].notna().sum())}")


def dc_days(v: pd.DataFrame) -> pd.DataFrame:
    dc = pd.read_parquet(DC_TABLE, columns=["cell", "day", "dc"])
    dc["day"] = pd.to_datetime(dc["day"])
    dc = dc[dc["cell"].isin(set(v["cell"].dropna().astype(np.int64)))]
    dc = dc[(dc["day"].dt.year < 2026) | (dc["day"] <= pd.Timestamp(WINDOW_END_2026))]
    dd = (dc.assign(year=dc["day"].dt.year, dry=dc["dc"] >= DC_MIN)
          .groupby(["cell", "year"]).agg(dc_days=("dry", "sum"), days=("dry", "size")).reset_index())
    return dd


def build_panel():
    v = pd.read_parquet(pc.WORK / "pr5_villages.parquet")
    cnt = pd.read_parquet(pc.WORK / "pr5_counts.parquet")
    n_prog_all = int(v["entry"].notna().sum())
    v = v[v["in_study"] & (v["peat_km2"] >= MIN_PEAT_KM2)].copy()
    v["cell"] = v["cell"].astype(np.int64)
    y = (cnt.pivot_table(index="vid", columns="year", values="n", aggfunc="sum")
         .reindex(index=v["vid"], columns=YEARS).fillna(0.0))
    dc = pd.read_parquet(DC_TABLE, columns=["cell"]).drop_duplicates()
    have = np.sort(dc["cell"].astype(np.int64).unique())
    # a village whose 0.25 degree cell has no Drought Code takes the nearest cell that has one (counted)
    miss = ~v["cell"].isin(have)
    if miss.any():
        import util
        hl, hn = util.key_to_cell(have)
        for i in np.nonzero(miss.to_numpy())[0]:
            vl, vn = util.key_to_cell(np.array([v["cell"].iloc[i]]))
            v.iloc[i, v.columns.get_loc("cell")] = have[np.argmin((hl - vl[0]) ** 2 + (hn - vn[0]) ** 2)]
    v["dc_cell_substituted"] = miss.to_numpy()
    dd = dc_days(v)
    dcp = dd.pivot_table(index="cell", columns="year", values="dc_days").reindex(columns=YEARS)
    ndays = dd.pivot_table(index="cell", columns="year", values="days").reindex(columns=YEARS)
    D = dcp.reindex(v["cell"]).to_numpy()
    return v.reset_index(drop=True), y.to_numpy(), D, ndays, n_prog_all


def match(v: pd.DataFrame, y: np.ndarray):
    pre_other = [YEARS.index(t) for t in PRE if t != 2015]
    dens15 = y[:, YEARS.index(2015)] / v["peat_km2"].to_numpy()
    dens_o = y[:, pre_other].mean(axis=1) / v["peat_km2"].to_numpy()
    Z = np.c_[np.arcsinh(dens15), np.arcsinh(dens_o), np.log(v["peat_km2"].to_numpy())]
    VI = np.linalg.inv(np.cov(Z, rowvar=False))
    prog = np.nonzero(v["entry"].notna().to_numpy())[0]
    pool = np.nonzero((v["entry"].isna() & (v["dpg_overlap"] < 0.10)).to_numpy())[0]
    prov = v["prov"].to_numpy()
    pairs = []
    for p in prog:
        cand = pool[prov[pool] == prov[p]]
        dz = Z[cand] - Z[p]
        d2 = np.einsum("ij,jk,ik->i", dz, VI, dz)
        order = np.argsort(d2, kind="stable")[:K]
        for o in order:
            pairs.append((p, cand[o], float(np.sqrt(d2[o]))))
    pr = pd.DataFrame(pairs, columns=["p", "c", "dist"])
    smd = {}
    for j, name in enumerate(("asinh_density_2015", "asinh_density_2012_14_16", "log_peat_km2")):
        a, b, allp = Z[prog, j], Z[pr["c"].to_numpy(), j], Z[pool, j]
        sd = np.sqrt((a.var() + allp.var()) / 2)
        smd[name] = {"programme_mean": float(a.mean()), "pool_mean": float(allp.mean()),
                     "matched_mean": float(b.mean()), "smd_before": float((a.mean() - allp.mean()) / sd),
                     "smd_after": float((a.mean() - b.mean()) / sd)}
    return pr, prog, pool, smd


def stacks_for(v, y, D, pr, design: str, unit_w=None):
    """Build the stacked panels. design: 'main' | 'season' | 'pre'. unit_w: weight per programme village (by row)."""
    entry = v["entry"].to_numpy()
    out = []
    for g in sorted(set(entry[pr["p"].unique()].astype(int))):
        sub = pr[entry[pr["p"].to_numpy()] == g]
        if design == "pre":
            yrs = [t for t in YEARS if t < g]
        else:
            yrs = [t for t in YEARS if t != g]
        ti = [YEARS.index(t) for t in yrs]
        pw = np.ones(len(v)) if unit_w is None else unit_w
        progs = np.unique(sub["p"].to_numpy())
        cw = pd.Series(pw[sub["p"].to_numpy()]).groupby(sub["c"].to_numpy()).sum()
        units = np.r_[progs, cw.index.to_numpy()]
        w = np.r_[pw[progs], cw.to_numpy()]
        treated = np.r_[np.ones(len(progs)), np.zeros(len(cw))]
        Y = y[np.ix_(units, ti)]
        DCd = D[np.ix_(units, ti)]
        tt = np.array(yrs)
        post = (tt > g)[None, :] * treated[:, None]
        if design == "main":
            dr = np.isin(tt, DROUGHT)[None, :]
            X = np.stack([post * dr, post * (~dr), DCd], axis=2)
        elif design == "season":
            cols = [post * (tt == s)[None, :] for s in DROUGHT]
            cols.append(post * (~np.isin(tt, DROUGHT))[None, :])
            X = np.stack(cols + [DCd], axis=2)
        else:
            X = np.stack([treated[:, None] * (tt - g)[None, :].astype(float), DCd], axis=2)
        keep = w > 0
        out.append((Y[keep], X[keep].astype(float), w[keep].astype(float)))
    return out


def check() -> None:
    rng = np.random.default_rng(pc.SEED)
    v, y, D, ndays, n_prog_all = build_panel()
    if np.isnan(D).any():
        bad = np.isnan(D).any(axis=1).sum()
        raise SystemExit(f"DC-days missing for {bad} villages; refusing to impute")
    pr, prog, pool, smd = match(v, y)
    pc.log(f"programme villages {len(prog):,}; pool {len(pool):,}; pairs {len(pr):,}")
    designs = {"main": 3, "season": 5, "pre": 2}
    est = {d: cp.fit(stacks_for(v, y, D, pr, d), k) for d, k in designs.items()}
    blocks = v["block"].to_numpy()
    pblk = blocks[prog]
    ub, binv = np.unique(pblk, return_inverse=True)
    boots = {d: [] for d in designs}
    fails = {d: 0 for d in designs}
    for b in range(pc.B):
        cnt = np.bincount(rng.integers(0, len(ub), len(ub)), minlength=len(ub)).astype(float)
        uw = np.zeros(len(v))
        uw[prog] = cnt[binv]
        for d, k in designs.items():
            try:
                r = cp.fit(stacks_for(v, y, D, pr, d, uw), k, beta0=est[d]["beta"])
                bb = r["beta"] if np.all(np.isfinite(r["beta"])) and np.max(np.abs(r["beta"])) < 50 else None
            except Exception:  # noqa: BLE001
                bb = None
            if bb is None:
                fails[d] += 1
                bb = np.full(k, np.nan)
            boots[d].append(bb)
        if b % 200 == 0:
            pc.log(f"  bootstrap {b}/{pc.B}")
    boots = {d: np.array(x) for d, x in boots.items()}

    def eff(d, j):
        return {"ratio": float(np.exp(est[d]["beta"][j])), "effect_pct": float(100 * (np.exp(est[d]["beta"][j]) - 1)),
                "ci95_ratio": pc.pct_ci(np.exp(boots[d][:, j]))}
    main_dr, main_other, dc_coef = eff("main", 0), eff("main", 1), eff("main", 2)
    season = {str(s): eff("season", j) for j, s in enumerate(DROUGHT)}
    trend = {"annual_ratio": float(np.exp(est["pre"]["beta"][0])), "coef": float(est["pre"]["beta"][0]),
             "ci95_coef": pc.pct_ci(boots["pre"][:, 0])}
    no_pretrend = trend["ci95_coef"] is not None and trend["ci95_coef"][0] <= 0 <= trend["ci95_coef"][1]
    passed = (main_dr["ratio"] <= 0.80) and no_pretrend
    # descriptive: pre-entry ratio of programme to matched detections per km2, by year
    entry = v["entry"].to_numpy()
    desc = []
    for t in YEARS:
        ps = pr[(entry[pr["p"]] > t)]
        if not len(ps):
            continue
        pp = np.unique(ps["p"])
        a = y[pp, YEARS.index(t)].sum() / v["peat_km2"].to_numpy()[pp].sum()
        c = (y[ps["c"].to_numpy(), YEARS.index(t)]).sum() / v["peat_km2"].to_numpy()[ps["c"].to_numpy()].sum()
        desc.append({"year": t, "programme_villages_not_yet_entered": int(len(pp)),
                     "programme_per_km2": float(a), "matched_per_km2": float(c),
                     "ratio": float(a / c) if c > 0 else None})
    cohorts = v.loc[prog, "entry"].astype(int).value_counts().sort_index()
    dmap = pd.read_parquet(pc.WORK / "pr5_dpg_map.parquet")
    out = {
        "status": "pass" if passed else "fail",
        "value": main_dr["ratio"], "ci": main_dr["ci95_ratio"],
        "pass_mark": "At least 20% fewer detections after entry in the drought seasons 2019, 2023 and 2026, with no "
                     "pre-trend",
        "effect_drought_seasons": main_dr, "effect_other_years": main_other, "dc_days_coefficient": dc_coef,
        "effect_by_drought_season": season, "pre_trend": {**trend, "no_pre_trend": bool(no_pretrend)},
        "pre_entry_ratios_by_year": desc,
        "villages": {"programme": int(len(prog)), "control_pool": int(len(pool)),
                     "matched_controls_unique": int(pr["c"].nunique()), "pairs": int(len(pr)),
                     "programme_by_entry_year": {str(k): int(n) for k, n in cohorts.items()},
                     "dpg_records_outside_papua": int(len(dmap)),
                     "dpg_records_linked": int((dmap["villages_linked"] > 0).sum()),
                     "dpg_records_linked_by_holding_half_of_polygon": int(dmap["by_holding_half_of_polygon"].sum()),
                     "dpg_records_linked_by_half_of_village_inside": int(dmap["by_half_of_village_inside"].sum()),
                     "dpg_records_unlinked": int((dmap["villages_linked"] == 0).sum()),
                     "programme_villages_before_peat_and_study_filters": int(n_prog_all),
                     "villages_with_dc_from_nearest_cell": int(v["dc_cell_substituted"].sum())},
        "balance": smd, "bootstrap_failures": fails,
        "dc_days_window_days_2026": int(np.nanmax(ndays[2026].to_numpy())) if 2026 in ndays else None,
        "inputs": [pc.INPUT_VIIRS, pc.INPUT_PRIMS,
                   {"name": "COD-AB Indonesia administrative boundaries, ADM4 (BPS via OCHA/HDX)",
                    "url": "https://data.humdata.org/dataset/cod-ab-idn", "licence": "CC BY-IGO",
                    "file": "idn_admin_boundaries.gdb.zip"},
                   {"name": "CEMS fire historical v1 Drought Code (the season track's study-cell table)",
                    "version": "consolidated (case parts) to 2026-07-31; EWDS intermediate from 2026-08-01",
                    "url": "https://doi.org/10.24381/cds.0e89c522", "licence": "CC BY 4.0",
                    "file": "data/raw/shared/cems_dc_ffmc/dc_ffmc_study.parquet"},
                   pc.INPUT_PEATGRIDS, pc.INPUT_STUDY],
        "notes": DECISIONS + [
            "Peat-care villages were chosen, not assigned at random: villages in restoration targets, often with "
            "rewetting works and company programmes nearby; matching on 2012-2016 fire history and peat area does not "
            "remove what those do not measure.",
            "Controls may hold company fire-free-village programmes, and fires spread across village lines; both pull "
            "the estimate toward no effect.",
            "PRIMS records are used unmodified; only statistics leave the analysis (D-F6)."],
    }
    pc.write_check("PR-5", out)


if __name__ == "__main__":
    {"villages": villages, "check": check}[sys.argv[1]]()
