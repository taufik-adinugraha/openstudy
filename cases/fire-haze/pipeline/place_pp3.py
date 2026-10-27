"""Check PP-3 (spec/revamp-2026-10.md): do fires on peat start near canals and roads more often than peat land lies
near them? Enrichment E(X) = S(X) / A(X), where S(X) is the share of burned peat from fires starting within X km of a
canal or road and A(X) the share of peat land that close, X = 0.5, 1, 2 km.

    python3 -I pipeline/place_pp3.py          -> data/checks/PP-3.json

Pass mark (spec): E(1 km) >= 1.5 with the bootstrap interval (by season and peat unit) above 1, in both start-point
sets (Global Fire Atlas ignitions 2012-2025; the earliest VIIRS detection of each cluster). Cross-check: the 2019
Sentinel-2 map. Inputs come from place_starts.py and place_tiles.py, whose docstrings fix the rules.
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import place_common as pc  # noqa: E402

XS = (500, 1000, 2000)
SEASONS = list(range(2012, 2026))

DECISIONS = [
    "Peat land (A): PEATGRIDS peat (> 0.05 m) in the study area (A1) and inside the Dadap map's coverage, because "
    "canals were mapped only there (the map covers the peatlands of Sumatra and Borneo; Java and Bali have none). "
    "Every quantity is computed on 1 arc-second pixels (about 30.9 m), D-F11's 30 m distance rasters.",
    "Canal or road: a Dadap et al. pixel (the map does not separate canals from roads) or an OpenStreetMap road "
    "(motorway to tertiary and links, unclassified, residential, living street, service, track, road). Both are "
    "mapped once (canals from 2017 imagery, roads as of October 2026) and used for every season.",
    "Distance: Euclidean, between 1 arc-second pixel centres, on each 1 degree tile's local metric grid; a start "
    "point takes the distance of the pixel that holds it.",
    "GFA start set: every Global Fire Atlas v20260408 fire that started 2012-2025 with its ignition pixel on peat "
    "land as above; weight = its burned peat (perimeter area on PEATGRIDS peat in the study area, rasterised at 7.5 "
    "arc-seconds, later starts taking overlaps). Fires whose perimeter holds no peat pixel weigh nothing.",
    "VIIRS start set: the case's cleaned S-NPP detections 2012-2025, linked when <= 750 m and <= 24 h apart (single "
    "linkage, per calendar year; the spec's TN-3 fire-event rule); start = mean position of the cluster's "
    "detections at its earliest acquisition time; weight = burned-peat proxy, the area of the distinct 0.0034 "
    "degree (about 375 m) squares holding the cluster's detections on peat in the study area.",
    "Season = calendar year of the start. Peat units: the SIGAP peat-unit (KHG) tiles are blank over most peat, so "
    "units are connected areas of PEATGRIDS peat (8-connected 1 km pixels) cut at whole degrees.",
    "Bootstrap: blocks = every season x peat unit with peat land (units without fires included); 2,000 resamples, "
    "seed 20261022; a block carries its fires' weights and 1/14 of its unit's land, so both S and A are recomputed "
    "in each resample; 95% percentile interval.",
    "Cross-check (no pass mark): the same enrichment with 2019 Sentinel-2 burned peat (Gaveau et al. 2021) in place "
    "of start points: the share of 2019 burned peat area within X of a canal or road over A(X); interval from a "
    "bootstrap over peat units.",
    "D-F5 asks for the ministry's peat units beside each peat map as a check. It is not computed: the SIGAP KHG "
    "tiles show no fill over most of the peat (for example none over Central Kalimantan), so they cannot be used.",
]


def shares(w, d, la, lx):
    s = {x: float((w * (d <= x)).sum() / w.sum()) for x in XS}
    a = {x: float(lx[x].sum() / la.sum()) for x in XS}
    return s, a, {x: s[x] / a[x] for x in XS}


def main() -> None:
    rng = np.random.default_rng(pc.SEED)
    land = pd.read_parquet(pc.WORK / "tiles_land.parquet").groupby("unit", as_index=False).sum(numeric_only=True)
    units = land["unit"].to_numpy()
    la = land["area"].to_numpy()
    lx = {x: land[f"a{x}"].to_numpy() for x in XS}

    sets = {}
    g = pd.read_parquet(pc.WORK / "starts_gfa_dist.parquet")
    g = g[g["year"].isin(SEASONS) & g["px_peat"].fillna(False).astype(bool) & g["px_study"].fillna(False).astype(bool)
          & g["px_covered"].fillna(False).astype(bool) & (g["burned_peat_km2"] > 0)]
    sets["gfa"] = (g["year"].to_numpy(), g["unit"].to_numpy(np.int64), g["burned_peat_km2"].to_numpy(),
                   g["d_acc_m"].to_numpy())
    v = pd.read_parquet(pc.WORK / "starts_viirs_dist.parquet")
    v = v[v["year"].isin(SEASONS) & v["px_peat"].fillna(False).astype(bool) & v["px_study"].fillna(False).astype(bool)
          & v["px_covered"].fillna(False).astype(bool) & (v["peat_km2"] > 0)]
    sets["viirs"] = (v["year"].to_numpy(), v["unit"].to_numpy(np.int64), v["peat_km2"].to_numpy(),
                     v["d_acc_m"].to_numpy())

    nU, nS = len(units), len(SEASONS)
    nb = nU * nS
    res = {}
    for name, (yr, un, w, d) in sets.items():
        s, a, e = shares(w, d, la, lx)
        ui = np.clip(np.searchsorted(units, un), 0, len(units) - 1)
        assert np.all(units[ui] == un), "a start point's unit has no peat land"
        bi = (yr - SEASONS[0]) * nU + ui
        W = np.bincount(bi, weights=w, minlength=nb)
        WX = {x: np.bincount(bi, weights=w * (d <= x), minlength=nb) for x in XS}
        L = np.tile(la / nS, nS)
        LX = {x: np.tile(lx[x] / nS, nS) for x in XS}
        boots = {x: np.empty(pc.B) for x in XS}
        for b in range(pc.B):
            c = np.bincount(rng.integers(0, nb, nb), minlength=nb).astype(float)
            sw, sl = c @ W, c @ L
            for x in XS:
                boots[x][b] = ((c @ WX[x]) / sw) / ((c @ LX[x]) / sl)
        by_season = []
        for y in SEASONS:
            m = yr == y
            if m.any():
                by_season.append({"season": y, "starts": int(m.sum()), "weight_km2": float(w[m].sum()),
                                  "S_1km": float((w[m] * (d[m] <= 1000)).sum() / w[m].sum())})
        res[name] = {"starts": int(len(w)), "weight_km2": float(w.sum()),
                     "S": {f"{x / 1000:g}km": s[x] for x in XS}, "A": {f"{x / 1000:g}km": a[x] for x in XS},
                     "E": {f"{x / 1000:g}km": e[x] for x in XS},
                     "E_ci95": {f"{x / 1000:g}km": pc.pct_ci(boots[x]) for x in XS},
                     "median_start_distance_m": float(np.median(d)),
                     "by_season": by_season}
        pc.log(f"{name}: E(1 km) {e[1000]:.3f} CI {res[name]['E_ci95']['1km']}; S {s[1000]:.3f} A {a[1000]:.3f}; "
               f"n {len(w):,}")

    # cross-check: 2019 Sentinel-2 burned peat by distance
    s2 = land["s2"].to_numpy()
    cross = None
    if s2.sum() > 0:
        s2x = {x: land[f"s2_{x}"].to_numpy() for x in XS}
        e2 = {x: (s2x[x].sum() / s2.sum()) / (lx[x].sum() / la.sum()) for x in XS}
        bo = {x: np.empty(pc.B) for x in XS}
        for b in range(pc.B):
            c = np.bincount(rng.integers(0, nU, nU), minlength=nU).astype(float)
            for x in XS:
                bo[x][b] = ((c @ s2x[x]) / (c @ s2)) / ((c @ lx[x]) / (c @ la))
        cross = {"burned_peat_km2_2019": float(s2.sum()),
                 "S": {f"{x / 1000:g}km": float(s2x[x].sum() / s2.sum()) for x in XS},
                 "E": {f"{x / 1000:g}km": float(e2[x]) for x in XS},
                 "E_ci95_by_unit": {f"{x / 1000:g}km": pc.pct_ci(bo[x]) for x in XS}}

    ok = {k: (r["E"]["1km"] >= 1.5) and (r["E_ci95"]["1km"] is not None and r["E_ci95"]["1km"][0] > 1.0)
          for k, r in res.items()}
    out = {
        "status": "pass" if all(ok.values()) else "fail",
        "value": {"E_1km_gfa": res["gfa"]["E"]["1km"], "E_1km_viirs": res["viirs"]["E"]["1km"]},
        "ci": {"gfa": res["gfa"]["E_ci95"]["1km"], "viirs": res["viirs"]["E_ci95"]["1km"]},
        "pass_mark": "E(1 km) >= 1.5 with the bootstrap interval (by season and peat unit) above 1, in both "
                     "start-point sets",
        "passes_by_set": ok,
        "headline_share_S_1km": {k: r["S"]["1km"] for k, r in res.items()},
        "peat_land": {"area_km2": float(la.sum()), "units": int(nU),
                      "A": {f"{x / 1000:g}km": float(lx[x].sum() / la.sum()) for x in XS}},
        "results": res, "cross_check_sentinel2_2019": cross,
        "inputs": [pc.INPUT_GFA, pc.INPUT_VIIRS, pc.INPUT_DADAP, pc.INPUT_OSM, pc.INPUT_PEATGRIDS, pc.INPUT_STUDY,
                   pc.INPUT_GAVEAU],
        "notes": DECISIONS + [
            "Being near a canal or road is not proof of cause; GFA ignitions are MODIS 500 m burn-date minima "
            "(uncertain by a day or more) and VIIRS starts are the first time a fire was seen, not lit.",
            "Smoke and cloud hide detections; fires merging from several starts become one fire with one start."],
    }
    pc.write_check("PP-3", out)


if __name__ == "__main__":
    main()
