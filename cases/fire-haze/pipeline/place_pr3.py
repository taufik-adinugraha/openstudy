"""Check PR-3, "rewetting works" (spec/revamp-2026-10.md): VIIRS detections in 0.5 km cells near built rewetting
works against matched drained peat far from any work, in 2019 and in 2026.

    python3 -I pipeline/place_pr3.py          -> data/checks/PR-3.json

The spec fixes: raw 375 m detections in 0.5 km cells; treated = within 250 m of a built dam or 2 km of a built well
(PRIMS); controls = drained peat (Dadap canals) at least 3 km away, matched within 100 km blocks on 2015 hotspot
density (+-10%), land cover and canal density; pass 2019 treated/control <= 0.80 (p < 0.05); 2026 "persists" if
<= 0.85 with upper bound < 1; sensitivity (reported, no pass mark): controls from planned sites with no recorded work.

Choices the spec leaves open, fixed here before any outcome was computed (they are copied into the result's notes):
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.spatial import cKDTree

sys.path.insert(0, str(Path(__file__).resolve().parent))
import place_common as pc  # noqa: E402

PRIMS = pc.DATA / "raw" / "prims"
DAM_KM, WELL_KM, CONTROL_KM = 0.25, 2.0, 3.0
BLOCK_DEG = 0.9                       # about 100 km
TOL = 0.10                            # 2015 hotspot density within +-10%
YEARS = {2019: ("2019-01-01", "2019-12-31"), 2026: ("2026-01-01", "2026-10-16")}
MODIS_R = 6371007.181
LC_GROUPS = {**{k: "forest" for k in (1, 2, 3, 4, 5)}, **{k: "shrub_savanna" for k in (6, 7, 8, 9)},
             10: "grassland", 11: "wetland", 12: "cropland_mosaic", 14: "cropland_mosaic"}

DECISIONS = [
    "Cells: 0.0045 x 0.0045 degree squares (0.50 km north-south, 0.50 km x cos(latitude) east-west), origin 10S 94E; "
    "a cell is located by its centre.",
    "Peat: the cell centre lies on PEATGRIDS peat (thickness > 0.05 m, the case's rule); study area: the centre's 0.25 "
    "degree cell is one of the case's Indonesian land cells 95-119E (A1). Every cell must also lie inside the Dadap "
    "map's coverage (its Planet quad was mapped), because canal density is unknown elsewhere.",
    "Works (PRIMS infrastruktur_pembasahan_3r, 30,084 records): dam = R1.2 KSE canal block; well = R1.1 SBO deep well. "
    "Canal infill (R1.3 KTI, 184) is not a dam; like every work it keeps controls 3 km away. Year built = 'tahun'; "
    "the 176 records without it count only for keeping controls away. Records (built or planned) whose coordinates "
    "are empty or fall outside Indonesia's extent (12S-8N, 94-142E) are dropped and counted (records_dropped).",
    "Treated for an outcome year Y: cell centre within 250 m of a dam or 2 km of a well built in year Y-1 or earlier "
    "(2019: built 2015-2018; 2026: built 2015-2024, none recorded for 2025-26). Cells near works built in Y or later, "
    "or of unknown year, but not near an earlier work, are left out of both groups for that year.",
    "Controls: drained peat = at least one Dadap canal-or-road pixel (4.78 m) inside the cell; centre at least 3 km "
    "from every PRIMS work of any kind and year.",
    "Matching, exact on: the 100 km block (0.9 x 0.9 degree squares from 10S 94E); land cover = MODIS MCD12Q1 v061 "
    "IGBP class of 2015 (the year before the first works; 500 m pixel under the cell centre), grouped as forest "
    "(1-5), shrub/savanna (6-9), grassland (10), wetland (11), cropland and mosaic (12, 14), other (13, 15-17, fill); "
    "canal density class = quartile of the Dadap canal-or-road pixel density among all cells of the analysis with "
    "any canal (class 0 = none, which no control has). Within that stratum, every control whose 2015 detection "
    "density (cleaned S-NPP detections dated 2015 per km2) is within +-10% of the treated cell's is a match "
    "(zero matches zero).",
    "Counterfactual of a treated cell = the mean outcome of all its matches (matching with replacement; Salmayenti "
    "et al. 2026 drew one match at random from the same array, which has the same expectation). Treated cells with "
    "no match are dropped and counted; this includes every treated cell without a canal pixel (class 0), since all "
    "controls are drained, so the comparison is drained treated peat against drained control peat.",
    "Outcome: cleaned S-NPP detections in the cell, calendar 2019 and 1 January to 16 October 2026 (the live record's "
    "last day). Ratio = sum over matched treated cells of detections / sum of their counterfactuals.",
    "Uncertainty: block bootstrap over the 100 km blocks (each block carries its treated cells and their "
    "counterfactuals), 2,000 resamples, seed 20261022; 95% percentile interval; p is two-sided: twice the share of "
    "resamples on the far side of 1 ((1 + count) / (B + 1)), capped at 1. 'p < 0.05' is read as two-sided.",
    "Status follows the 2019 pass mark; the 2026 verdict ('persists' or not) is reported beside it.",
    "Sensitivity (no pass mark): controls limited to drained peat cells within 250 m of a planned dam or 2 km of a "
    "planned well (PRIMS rencana_sekat_kanal, rencana_sumur_bor) and still at least 3 km from every built work.",
]


def km_xy(lat, lon):
    lat = np.asarray(lat, float)
    return np.c_[np.asarray(lon, float) * 111.320 * np.cos(np.radians(lat)), lat * 110.574]


def cell_key(lat, lon):
    i = np.floor((np.asarray(lat, float) - pc.LAT0) / pc.CELL05).astype(np.int64)
    j = np.floor((np.asarray(lon, float) - pc.LON0) / pc.CELL05).astype(np.int64)
    return i * 10_000 + j


def key_centre(k):
    i, j = k // 10_000, k % 10_000
    return pc.LAT0 + (i + 0.5) * pc.CELL05, pc.LON0 + (j + 0.5) * pc.CELL05


def load_works() -> pd.DataFrame:
    w = pd.read_csv(PRIMS / "infrastruktur_pembasahan_3r.csv", dtype=str, keep_default_na=False)
    xy = w["geom"].str.extract(r"POINT\s*\(\s*([-0-9.]+)\s+([-0-9.]+)\s*\)")
    w["lon"], w["lat"] = pd.to_numeric(xy[0], errors="coerce"), pd.to_numeric(xy[1], errors="coerce")
    w["kind"] = w["kegiatan"].str.strip().map({"R1.1 SBO": "well", "R1.2 KSE": "dam", "R1.3 KTI": "infill"})
    w["year"] = pd.to_numeric(w["tahun"].str.strip(), errors="coerce")
    ok = in_indonesia(w["lat"], w["lon"])
    BAD["works_without_valid_coordinates"] = int((~ok).sum())
    return w[ok][["lat", "lon", "kind", "year", "sisfo_kondisi"]]


BAD: dict = {}


def in_indonesia(lat, lon) -> np.ndarray:
    """Coordinates inside Indonesia's extent; some records carry empty, projected or garbled ones."""
    lat, lon = np.asarray(lat, float), np.asarray(lon, float)
    return np.isfinite(lat) & np.isfinite(lon) & (lat > -12) & (lat < 8) & (lon > 94) & (lon < 142)


def load_planned():
    out = {}
    for kind, f in (("dam", "rencana_sekat_kanal.geojson"), ("well", "rencana_sumur_bor.geojson")):
        fs = json.loads((PRIMS / f).read_text())["features"]
        a = np.array([g["geometry"]["coordinates"][:2] for g in fs if g.get("geometry")], float)
        ok = in_indonesia(a[:, 1], a[:, 0])
        BAD[f"planned_{kind}s_without_valid_coordinates"] = int(len(fs) - ok.sum())
        out[kind] = a[ok]
    return out


def nearest_km(points_lonlat: np.ndarray, lat, lon, cap=50.0):
    """Distance (km) from each cell centre to the nearest point; cap where none within `cap` km."""
    if len(points_lonlat) == 0:
        return np.full(len(lat), np.inf)
    t = cKDTree(km_xy(points_lonlat[:, 1], points_lonlat[:, 0]))
    d, _ = t.query(km_xy(lat, lon), k=1, distance_upper_bound=cap)
    return d


def land_cover(lat, lon) -> np.ndarray:
    import rasterio
    with rasterio.open(pc.WORK / "mcd12q1_2015_lc1.vrt") as src:
        a = src.read(1)
        tr = src.transform
    x = MODIS_R * np.radians(lon) * np.cos(np.radians(lat))
    y = MODIS_R * np.radians(lat)
    c = np.floor((x - tr.c) / tr.a).astype(np.int64)
    r = np.floor((y - tr.f) / tr.e).astype(np.int64)
    ok = (r >= 0) & (r < a.shape[0]) & (c >= 0) & (c < a.shape[1])
    v = np.full(len(lat), 255, np.int64)
    v[ok] = a[r[ok], c[ok]]
    return pd.Series(v).map(LC_GROUPS).fillna("other").to_numpy()


def boot_ratio(blocks: np.ndarray, y: np.ndarray, yhat: np.ndarray, rng) -> np.ndarray:
    ub, inv = np.unique(blocks, return_inverse=True)
    yb = np.bincount(inv, weights=y, minlength=len(ub))
    hb = np.bincount(inv, weights=yhat, minlength=len(ub))
    nb = len(ub)
    out = np.empty(pc.B)
    for b in range(pc.B):
        w = np.bincount(rng.integers(0, nb, nb), minlength=nb)
        out[b] = (w @ yb) / (w @ hb) if (w @ hb) > 0 else np.nan
    return out


def two_sided_p(est: float, boots: np.ndarray) -> float:
    b = boots[np.isfinite(boots)]
    far = (b >= 1.0).sum() if est < 1 else (b <= 1.0).sum()
    return float(min(1.0, 2 * (1 + far) / (len(b) + 1)))


def match(treat: pd.DataFrame, ctrl: pd.DataFrame, ycols: list[str]) -> pd.DataFrame:
    """For each treated cell: number of matches and the matches' mean of each column in ycols (+ d15)."""
    res = {c: np.full(len(treat), np.nan) for c in ycols + ["d15"]}
    nmatch = np.zeros(len(treat), np.int64)
    cg = {k: g.sort_values("d15") for k, g in ctrl.groupby(["block", "lc", "cclass"], sort=False)}
    tpos = pd.Series(np.arange(len(treat)), index=treat.index)
    for k, t in treat.groupby(["block", "lc", "cclass"], sort=False):
        g = cg.get(k)
        if g is None:
            continue
        cd = g["d15"].to_numpy()
        lo = np.searchsorted(cd, t["d15"].to_numpy() * (1 - TOL), side="left")
        hi = np.searchsorted(cd, t["d15"].to_numpy() * (1 + TOL), side="right")
        n = hi - lo
        idx = tpos[t.index].to_numpy()
        nmatch[idx] = n
        for c in ycols + ["d15"]:
            cs = np.r_[0.0, np.cumsum(g[c].to_numpy(float))]
            with np.errstate(invalid="ignore", divide="ignore"):
                res[c][idx] = np.where(n > 0, (cs[hi] - cs[lo]) / np.maximum(n, 1), np.nan)
    out = pd.DataFrame({f"m_{c}": v for c, v in res.items()}, index=treat.index)
    out["n_match"] = nmatch
    return out


def main() -> None:
    rng = np.random.default_rng(pc.SEED)
    cells_study = pc.study_cells()
    peat = pc.Peat()
    works = load_works()
    planned = load_planned()
    v = pd.read_parquet(pc.WORK / "viirs_clean.parquet", columns=["lat", "lon", "acq_date"])

    # candidate cells: every cell with a Dadap canal pixel, plus every cell near a well or dam
    dad = pd.read_parquet(pc.WORK / "dadap_cell05.parquet")
    near = []
    for kind, reach in (("well", WELL_KM), ("dam", DAM_KM)):
        w = works[works["kind"] == kind]
        r = int(np.ceil(reach / 0.49)) + 1
        k0 = cell_key(w["lat"].to_numpy(), w["lon"].to_numpy())
        for di in range(-r, r + 1):
            for dj in range(-r, r + 1):
                near.append(k0 + di * 10_000 + dj)
    keys = np.unique(np.concatenate([dad["cell"].to_numpy(np.int64)] + near))
    lat, lon = key_centre(keys)
    c = pd.DataFrame({"cell": keys, "lat": lat, "lon": lon})
    c["canal_px"] = c["cell"].map(dad.set_index("cell")["n"]).fillna(0).astype(np.int64)
    c["peat"] = peat.is_peat(lat, lon)
    c["study"] = pc.in_study(lat, lon, cells_study)
    c["covered"] = pd.Series(pc.quad_key(lat, lon)).isin(pc.dadap_quads()).to_numpy()
    c = c[c["peat"] & c["study"] & c["covered"]].reset_index(drop=True)
    lat, lon = c["lat"].to_numpy(), c["lon"].to_numpy()
    c["area_km2"] = (pc.CELL05 * 110.574) * (pc.CELL05 * 111.320 * np.cos(np.radians(lat)))
    pc.log(f"cells on peat, in the study area and the Dadap coverage: {len(c):,}")

    # distances to works
    def pts(m):
        return works.loc[m, ["lon", "lat"]].to_numpy()
    c["d_any"] = nearest_km(works[["lon", "lat"]].to_numpy(), lat, lon)
    c["d_dam_any"] = nearest_km(pts(works["kind"] == "dam"), lat, lon)
    c["d_well_any"] = nearest_km(pts(works["kind"] == "well"), lat, lon)
    c["d_infill_any"] = nearest_km(pts(works["kind"] == "infill"), lat, lon)
    for y in YEARS:
        c[f"d_dam_{y}"] = nearest_km(pts((works["kind"] == "dam") & (works["year"] <= y - 1)), lat, lon)
        c[f"d_well_{y}"] = nearest_km(pts((works["kind"] == "well") & (works["year"] <= y - 1)), lat, lon)
    c["d_pdam"] = nearest_km(planned["dam"], lat, lon)
    c["d_pwell"] = nearest_km(planned["well"], lat, lon)

    # detections per cell
    vk = cell_key(v["lat"].to_numpy(), v["lon"].to_numpy())
    vd = pd.to_datetime(v["acq_date"])
    for name, (a, b) in {"y2015": ("2015-01-01", "2015-12-31"), **{f"y{y}": w for y, w in YEARS.items()}}.items():
        sel = (vd >= a) & (vd <= b)
        u, n = np.unique(vk[sel.to_numpy()], return_counts=True)
        c[name] = c["cell"].map(pd.Series(n, index=u)).fillna(0).astype(np.int64)
    c["d15"] = c["y2015"] / c["area_km2"]

    c["lc"] = land_cover(lat, lon)
    c["block"] = (np.floor((lat - pc.LAT0) / BLOCK_DEG).astype(np.int64) * 1000
                  + np.floor((lon - pc.LON0) / BLOCK_DEG).astype(np.int64))
    c["dens"] = c["canal_px"] / c["area_km2"]

    # groups
    c["control"] = (c["canal_px"] > 0) & (c["d_any"] >= CONTROL_KM)
    c["control_planned"] = c["control"] & ((c["d_pdam"] <= DAM_KM) | (c["d_pwell"] <= WELL_KM))
    for y in YEARS:
        c[f"treated_{y}"] = (c[f"d_dam_{y}"] <= DAM_KM) | (c[f"d_well_{y}"] <= WELL_KM)
    in_any = c["control"] | c["treated_2019"] | c["treated_2026"]
    q = np.quantile(c.loc[in_any & (c["dens"] > 0), "dens"], [0.25, 0.5, 0.75])
    c["cclass"] = np.where(c["dens"] > 0, 1 + np.searchsorted(q, c["dens"].to_numpy(), side="right"), 0)
    pc.log(f"canal density quartile edges (pixels per km2): {q.round(1).tolist()}")

    results, tables = {}, {}
    ctrl_sets = {"main": c[c["control"]], "planned_sites": c[c["control_planned"]]}
    for cname, ctrl in ctrl_sets.items():
        for y in YEARS:
            t = c[c[f"treated_{y}"]]
            m = match(t, ctrl, ["y2015", f"y{y}"])
            ok = m["n_match"] > 0
            tt, mm = t[ok], m[ok]
            yt, yh = tt[f"y{y}"].to_numpy(float), mm[f"m_y{y}"].to_numpy(float)
            r = float(yt.sum() / yh.sum()) if yh.sum() > 0 else float("nan")
            boots = boot_ratio(tt["block"].to_numpy(), yt, yh, rng)
            bal = float(tt["y2015"].sum() / mm["m_y2015"].sum()) if mm["m_y2015"].sum() > 0 else float("nan")
            res = {"ratio": r, "ci95": pc.pct_ci(boots), "p_two_sided": two_sided_p(r, boots),
                   "p_one_sided_ratio_below_1": float((1 + (boots[np.isfinite(boots)] >= 1).sum())
                                                      / (np.isfinite(boots).sum() + 1)),
                   "treated_cells": int(len(t)), "treated_matched": int(ok.sum()),
                   "share_matched": float(ok.mean()) if len(t) else None,
                   "control_pool_cells": int(len(ctrl)), "matches_per_treated_median": float(np.median(m.loc[ok, "n_match"])) if ok.any() else None,
                   "blocks": int(tt["block"].nunique()),
                   "treated_detections": int(yt.sum()), "counterfactual_detections": float(yh.sum()),
                   "treated_density_per_km2": float(yt.sum() / tt["area_km2"].sum()),
                   "counterfactual_density_per_km2": float(yh.sum() / tt["area_km2"].sum()),
                   "balance_2015_ratio": bal,
                   "ratio_of_ratios_vs_2015": float(r / bal) if bal and np.isfinite(bal) else None,
                   "treated_by_kind": {"dam_only": int(((tt[f"d_dam_{y}"] <= DAM_KM) & (tt[f"d_well_{y}"] > WELL_KM)).sum()),
                                       "well_only": int(((tt[f"d_dam_{y}"] > DAM_KM) & (tt[f"d_well_{y}"] <= WELL_KM)).sum()),
                                       "both": int(((tt[f"d_dam_{y}"] <= DAM_KM) & (tt[f"d_well_{y}"] <= WELL_KM)).sum())},
                   "treated_land_cover": tt["lc"].value_counts().to_dict(),
                   "treated_canal_class": {str(k): int(v) for k, v in tt["cclass"].value_counts().sort_index().items()}}
            results[f"{cname}_{y}"] = res
            pc.log(f"{cname} {y}: ratio {r:.3f} CI {res['ci95']} p {res['p_two_sided']:.4f} "
                   f"matched {ok.sum():,}/{len(t):,} balance2015 {bal:.3f}")

    main19, main26 = results["main_2019"], results["main_2026"]
    passed = (main19["ratio"] <= 0.80) and (main19["p_two_sided"] < 0.05)
    persists = (main26["ratio"] <= 0.85) and (main26["ci95"] is not None and main26["ci95"][1] < 1.0)
    universe = {"cells_peat_study_covered": int(len(c)), "control_pool": int(c["control"].sum()),
                "control_pool_planned_sites": int(c["control_planned"].sum()),
                "treated_2019": int(c["treated_2019"].sum()), "treated_2026": int(c["treated_2026"].sum()),
                "excluded_2019_near_later_or_undated_works": int(((~c["treated_2019"]) & (~c["control"]) &
                    ((c["d_dam_any"] <= DAM_KM) | (c["d_well_any"] <= WELL_KM))).sum()),
                "canal_density_quartile_edges_px_per_km2": [float(x) for x in q],
                "works_used": {k: int(v) for k, v in works["kind"].value_counts().items()},
                "records_dropped": BAD,
                "works_by_year": {str(int(k)) if np.isfinite(k) else "unknown": int(v)
                                  for k, v in works["year"].value_counts(dropna=False).sort_index().items()}}
    out = {
        "status": "pass" if passed else "fail",
        "value": main19["ratio"], "ci": main19["ci95"],
        "pass_mark": "2019: treated/control <= 0.80 (p < 0.05). 2026: 'the effect persists' if <= 0.85 with upper "
                     "bound < 1",
        "p_value_2019": main19["p_two_sided"],
        "verdict_2026": "persists" if persists else "does not persist",
        "value_2026": main26["ratio"], "ci_2026": main26["ci95"],
        "results": results, "universe": universe,
        "inputs": [pc.INPUT_VIIRS, pc.INPUT_PRIMS, pc.INPUT_DADAP, pc.INPUT_PEATGRIDS, pc.INPUT_STUDY,
                   {"name": "MODIS MCD12Q1 v061 land cover type 1 (IGBP), 2015", "version": "061",
                    "url": "https://doi.org/10.5067/MODIS/MCD12Q1.061", "dates": "2015",
                    "tiles": "h27v08 h27v09 h28v08 h28v09 h29v08 h29v09", "licence": "NASA open data"}],
        "notes": DECISIONS + [
            "Detections are not burned area: a 375 m pixel centre falls in one 0.5 km cell, so a cell's count reflects "
            "fires in and near it.",
            "Restoration was targeted at drained, fire-prone places (Salmayenti et al. 2026, Table 1); matching on the "
            "2015 detections and canal density addresses this only for what those measure.",
            "Company works and works not entered in PRIMS are absent, so some controls may be rewetted.",
            "PRIMS records are used unmodified; only these statistics leave the analysis (D-F6)."],
    }
    pc.write_check("PR-3", out)


if __name__ == "__main__":
    main()
