"""Checks PP-4a and PP-4b (spec/revamp-2026-10.md), "after the fire":

    python3 -I pipeline/place_pp4.py a     -> data/checks/PP-4a.json
    python3 -I pipeline/place_pp4.py b     -> data/checks/PP-4b.json

PP-4a: the share of the 2019 Sentinel-2 burned area (Gaveau et al. 2021, not filtered by hotspots) within 1 km of a 2019
VIIRS detection; pass 80% or more; peat and non-peat reported. Sums come from place_tiles.py.

PP-4b: Global Fire Atlas fires of at least 1 km2 that started 2019-2024: distance from the Atlas ignition point to the
earliest VIIRS detection inside the fire's outline plus 1 km, from 3 days before to 1 day after the Atlas start; pass:
median <= 1.0 km and at least 75% within 2 km.
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import place_common as pc  # noqa: E402
import util  # noqa: E402

DECISIONS_A = [
    "Burned area: the Gaveau et al. 2021 2019 polygons (all class 'Burn') inside the study area (A1), rasterised at "
    "1/3 arc-second and summed to 1 arc-second burned fractions; area from each pixel's latitude.",
    "Detections: the case's cleaned S-NPP 375 m detections dated 2019 (UTC), anywhere in the case box, so burned land "
    "near the study area's edge can find a detection across it.",
    "Within 1 km: the distance from the 1 arc-second pixel centre to the nearest 1 arc-second pixel holding a "
    "detection is at most 1,000 m (Euclidean on each 1 degree tile's local metric grid; 2.78 km halo).",
    "Peat: PEATGRIDS thickness > 0.05 m. The ministry's peat units (D-F5 check) are not used: the SIGAP KHG tiles are "
    "blank over most of the peat.",
    "Interval: bootstrap over the 1 degree tiles (2,000 resamples, seed 20261022), 95% percentile.",
]
DECISIONS_B = [
    "Fires: Global Fire Atlas v20260408 perimeters with start_date in 2019-2024, size >= 1 km2, ignition point in the "
    "study area (A1).",
    "Search area: the perimeter buffered by 1 km, computed in World Mercator (EPSG:3395) with the buffer scaled by "
    "1/cos(latitude of the ignition) so that it is 1 km on the ground.",
    "Window: VIIRS acquisition dates (UTC) from the Atlas start_date minus 3 days to plus 1 day, inclusive. The Atlas "
    "dates are MODIS burn dates with no time of day.",
    "Detections: the case's cleaned S-NPP 375 m record. Earliest = smallest acquisition date-time; when several "
    "detections share it (one overpass), their mean position is used.",
    "Distance: great-circle, ignition point to that position. Statistics are over fires with at least one detection "
    "in the window; fires without one are counted and reported, not given a distance.",
    "Intervals: bootstrap over blocks of start year x 1 degree cell of the ignition (2,000 resamples, seed 20261022).",
]


def pp4a() -> None:
    rng = np.random.default_rng(pc.SEED)
    t = pd.read_parquet(pc.WORK / "tiles_pp4a.parquet")
    burned = (t["burned_peat"] + t["burned_nonpeat"]).to_numpy()
    near = (t["near_peat"] + t["near_nonpeat"]).to_numpy()
    share = float(near.sum() / burned.sum())
    sp = float(t["near_peat"].sum() / t["burned_peat"].sum())
    sn = float(t["near_nonpeat"].sum() / t["burned_nonpeat"].sum())
    n = len(t)
    bs, bp, bn = (np.empty(pc.B) for _ in range(3))
    for b in range(pc.B):
        c = np.bincount(rng.integers(0, n, n), minlength=n).astype(float)
        bs[b] = (c @ near) / (c @ burned)
        bp[b] = (c @ t["near_peat"].to_numpy()) / (c @ t["burned_peat"].to_numpy())
        bn[b] = (c @ t["near_nonpeat"].to_numpy()) / (c @ t["burned_nonpeat"].to_numpy())
    out = {"status": "pass" if share >= 0.80 else "fail", "value": share, "ci": pc.pct_ci(bs),
           "pass_mark": "80% or more of the 2019 Sentinel-2 burned area within 1 km of a 2019 VIIRS detection",
           "burned_area_km2": float(burned.sum()), "burned_area_within_1km_km2": float(near.sum()),
           "peat": {"burned_km2": float(t["burned_peat"].sum()), "share_within_1km": sp, "ci": pc.pct_ci(bp)},
           "non_peat": {"burned_km2": float(t["burned_nonpeat"].sum()), "share_within_1km": sn, "ci": pc.pct_ci(bn)},
           "tiles": int(n),
           "inputs": [pc.INPUT_GAVEAU, pc.INPUT_VIIRS, pc.INPUT_PEATGRIDS, pc.INPUT_STUDY],
           "notes": DECISIONS_A + [
               "Gaveau et al. 2021 report that their map finds 75.6% of real burns (and 97.9% of its mapped burns are "
               "real), so burned land missed by both sources is outside this measure."]}
    pc.write_check("PP-4a", out)


def pp4b() -> None:
    import geopandas as gpd
    import pyogrio
    rng = np.random.default_rng(pc.SEED)
    cells = pc.study_cells()
    peat = pc.Peat()
    v = pd.read_parquet(pc.WORK / "viirs_clean.parquet", columns=["lat", "lon", "acq_date", "t", "year"])
    fire_frames, det_frames = [], []
    for y in range(2019, 2025):
        g = pyogrio.read_dataframe(pc.RAW / "gfa" / f"gfa_perimeters_{y}_box.gpkg")
        g["start"] = pd.to_datetime(g["start_date"])
        g = g[(g["start"].dt.year == y) & (g["size"] >= 1.0)].copy()
        g = g[pc.in_study(g["lat"].to_numpy(), g["lon"].to_numpy(), cells)].reset_index(drop=True)
        gm = g.to_crs(3395)
        gm["geometry"] = gm.geometry.buffer(1000.0 / np.cos(np.radians(g["lat"].to_numpy())))
        vv = v[(v["acq_date"] >= pd.Timestamp(f"{y - 1}-12-25")) & (v["acq_date"] <= pd.Timestamp(f"{y + 1}-01-05"))]
        pts = gpd.GeoDataFrame(vv.reset_index(drop=True),
                               geometry=gpd.points_from_xy(vv["lon"], vv["lat"]), crs=4326).to_crs(3395)
        for s, fs in gm.groupby("start"):
            dsel = pts[(pts["acq_date"] >= s - pd.Timedelta(days=3)) & (pts["acq_date"] <= s + pd.Timedelta(days=1))]
            if not len(dsel):
                continue
            j = gpd.sjoin(dsel[["t", "lat", "lon", "geometry"]], fs[["fire_ID", "geometry"]],
                          predicate="within").reset_index(drop=True)
            if not len(j):
                continue
            first = j.groupby("fire_ID")["t"].transform("min")
            e = j[j["t"] == first].groupby("fire_ID").agg(det_lat=("lat", "mean"), det_lon=("lon", "mean"),
                                                         det_t=("t", "first"), n_tied=("lat", "size"))
            det_frames.append(e.reset_index().assign(year=y))
        g["year"] = y
        g["ign_peat"] = peat.is_peat(g["lat"].to_numpy(), g["lon"].to_numpy())
        fire_frames.append(pd.DataFrame(g[["fire_ID", "year", "lat", "lon", "start", "size", "ign_peat"]]))
        pc.log(f"pp4b {y}: {len(g):,} fires >= 1 km2 in the study area")
    fires = pd.concat(fire_frames, ignore_index=True)
    dets = pd.concat(det_frames, ignore_index=True)
    assert not dets.duplicated(["year", "fire_ID"]).any()
    f = fires.merge(dets, on=["year", "fire_ID"], how="left")
    f["matched"] = f["det_lat"].notna()
    f["dist_km"] = np.where(f["matched"], util.haversine_km(f["lat"], f["lon"], f["det_lat"], f["det_lon"]), np.nan)
    f["lead_h"] = (f["det_t"] - f["start"]).dt.total_seconds() / 3600.0
    m = f[f["matched"]].reset_index(drop=True)
    med = float(np.median(m["dist_km"]))
    w2 = float((m["dist_km"] <= 2.0).mean())
    blk = (m["year"].astype(np.int64) * 100_000 + np.floor(m["lat"]).astype(np.int64) * 1000
           + np.floor(m["lon"]).astype(np.int64)).to_numpy()
    ub, inv = np.unique(blk, return_inverse=True)
    members = [np.nonzero(inv == k)[0] for k in range(len(ub))]
    bm, bw = np.empty(pc.B), np.empty(pc.B)
    dist = m["dist_km"].to_numpy()
    for b in range(pc.B):
        pick = rng.integers(0, len(ub), len(ub))
        dd = dist[np.concatenate([members[k] for k in pick])]
        bm[b], bw[b] = np.median(dd), (dd <= 2.0).mean()
    q = np.percentile(dist, [10, 25, 50, 75, 90]).tolist()
    by_year = [{"year": int(y), "fires": int(len(gy)), "matched": int(gy["matched"].sum()),
                "median_km": float(np.nanmedian(gy["dist_km"])) if gy["matched"].any() else None,
                "share_within_2km": float((gy.loc[gy["matched"], "dist_km"] <= 2).mean()) if gy["matched"].any() else None}
               for y, gy in f.groupby("year")]
    by_peat = {("peat" if k else "non_peat"): {"fires": int(len(gk)), "matched": int(gk["matched"].sum()),
                                             "median_km": float(np.nanmedian(gk["dist_km"])),
                                             "share_within_2km": float((gk.loc[gk["matched"], "dist_km"] <= 2).mean())}
               for k, gk in f.groupby("ign_peat")}
    out = {"status": "pass" if (med <= 1.0 and w2 >= 0.75) else "fail",
           "value": {"median_km": med, "share_within_2km": w2},
           "ci": {"median_km": pc.pct_ci(bm), "share_within_2km": pc.pct_ci(bw)},
           "pass_mark": "median <= 1.0 km and at least 75% within 2 km",
           "fires": int(len(f)), "fires_matched": int(f["matched"].sum()),
           "share_matched": float(f["matched"].mean()),
           "distance_quantiles_km": dict(zip(["p10", "p25", "p50", "p75", "p90"], q)),
           "first_detection_minus_start_hours_median": float(np.median(m["lead_h"])),
           "tied_first_detections_median": float(np.median(m["n_tied"])),
           "by_year": by_year, "by_ignition_on_peat": by_peat,
           "inputs": [pc.INPUT_GFA, pc.INPUT_VIIRS, pc.INPUT_STUDY, pc.INPUT_PEATGRIDS],
           "notes": DECISIONS_B + [
               "Both sources come from the same satellites' view of the same fires but by different methods: GFA from "
               "MODIS 500 m monthly burn dates, VIIRS from 375 m active-fire pixels twice a day."]}
    pc.write_check("PP-4b", out)


if __name__ == "__main__":
    {"a": pp4a, "b": pp4b}[sys.argv[1]]()
