"""Fire start points for check PP-3 (data/place_work/):

    python3 -I pipeline/place_starts.py gfa      -> starts_gfa.parquet
    python3 -I pipeline/place_starts.py viirs    -> starts_viirs.parquet

GFA: every Global Fire Atlas v20260408 fire that started in 2012-2025 inside the case box, with its ignition point and
the area of its perimeter that lies on PEATGRIDS peat in the study area ("burned peat"). Perimeters are rasterised
on a 7.5 arc-second grid (about 230 m; a pixel belongs to a fire when its centre is inside the perimeter); where two
fires of a year overlap, the later start takes the pixel.

VIIRS: the case's cleaned S-NPP detections of 2012-2025 grouped into fires: two detections are linked when they are at
most 750 m and 24 hours apart, and a fire is every detection reachable through links (single linkage, per calendar
year). Its start point is the mean position of the detections at its earliest acquisition time; its burned-peat
footprint is the number of distinct 0.0034 degree (about 375 m) squares holding its detections on peat in the study
area, times their area. These rules were fixed before any PP-3 number was computed; the 750 m / 1 day linkage is the
spec's own fire-event rule from TN-3.
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import place_common as pc  # noqa: E402

YEARS = range(2012, 2026)
G7 = 7.5 / 3600.0
W, S, E, N = 95.0, -9.0, 119.0, 6.0
CLUSTER_KM, CLUSTER_S = 0.75, 24 * 3600
FOOT = 0.0034


def flags(lat, lon, peat, cells, quads):
    return {"peat": peat.is_peat(lat, lon), "study": pc.in_study(lat, lon, cells),
            "covered": pd.Series(pc.quad_key(lat, lon)).isin(quads).to_numpy(),
            "peat_m": peat.thickness(lat, lon)}


def gfa() -> None:
    import pyogrio
    from rasterio.features import rasterize
    from rasterio.transform import from_origin
    peat, cells, quads = pc.Peat(), pc.study_cells(), pc.dadap_quads()
    nx, ny = round((E - W) / G7), round((N - S) / G7)
    lat_c = N - (np.arange(ny) + 0.5) * G7
    lon_c = W + (np.arange(nx) + 0.5) * G7
    pr, _, _ = peat.index(lat_c, np.full(ny, W + 1))
    _, pcol, _ = peat.index(np.zeros(nx), lon_c)
    pm = peat.mask()
    # study mask at 7.5": a table over the 0.25 degree cells, broadcast to rows and columns
    ri = np.rint(np.round(lat_c / 0.25) * 0.25 / 0.25).astype(np.int64)
    ci = np.rint(np.round(lon_c / 0.25) * 0.25 / 0.25).astype(np.int64)
    ur, uc = np.unique(ri), np.unique(ci)
    tab = np.zeros((len(ur), len(uc)), bool)
    for a, i in enumerate(ur):
        tab[a] = np.isin(i * 100_000 + (uc + 3600), list(cells))
    ri_idx, ci_idx = np.searchsorted(ur, ri), np.searchsorted(uc, ci)
    area_row = (G7 * 110.574) * (G7 * 111.320 * np.cos(np.radians(lat_c)))
    tr = from_origin(W, N, G7, G7)
    out = []
    for y in YEARS:
        f = pc.RAW / "gfa" / f"gfa_perimeters_{y}_box.gpkg"
        g = pyogrio.read_dataframe(f)
        g["start"] = pd.to_datetime(g["start_date"])
        g = g[g["start"].dt.year == y].sort_values(["start", "fire_ID"]).reset_index(drop=True)
        g["idx"] = np.arange(1, len(g) + 1, dtype=np.int32)
        ras = rasterize(((geom, int(i)) for geom, i in zip(g.geometry, g["idx"])), out_shape=(ny, nx),
                        transform=tr, fill=0, dtype="int32", all_touched=False)
        acc_peat = np.zeros(len(g) + 1)
        acc_all = np.zeros(len(g) + 1)
        for r0 in range(0, ny, 480):
            blk = ras[r0:r0 + 480]
            st = tab[ri_idx[r0:r0 + 480][:, None], ci_idx[None, :]]
            pk = pm[pr[r0:r0 + 480][:, None], pcol[None, :]] & st
            hit = blk > 0
            rows = np.nonzero(hit & st)[0] + r0
            acc_all += np.bincount(blk[hit & st], weights=area_row[rows], minlength=len(g) + 1)
            rows = np.nonzero(hit & pk)[0] + r0
            acc_peat += np.bincount(blk[hit & pk], weights=area_row[rows], minlength=len(g) + 1)
        del ras
        fl = flags(g["lat"].to_numpy(), g["lon"].to_numpy(), peat, cells, quads)
        d = pd.DataFrame({"year": y, "fire_ID": g["fire_ID"].astype(np.int64), "lat": g["lat"], "lon": g["lon"],
                          "start": g["start"], "size_km2": g["size"].astype(float),
                          "burned_study_km2": acc_all[g["idx"]], "burned_peat_km2": acc_peat[g["idx"]], **fl})
        out.append(d)
        pc.log(f"gfa {y}: {len(d):,} fires; ignition on peat in study {int((d.peat & d.study).sum()):,}; "
               f"burned peat {d.burned_peat_km2.sum():,.0f} km2")
    pd.concat(out, ignore_index=True).to_parquet(pc.WORK / "starts_gfa.parquet", index=False)


def cluster_labels(d: pd.DataFrame) -> np.ndarray:
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    from scipy.spatial import cKDTree
    n = len(d)
    lat = d["lat"].to_numpy()
    xy = np.c_[d["lon"].to_numpy() * 111.320 * np.cos(np.radians(lat)), lat * 110.574]
    ts = (d["t"] - d["t"].min()).dt.total_seconds().to_numpy()
    day = (d["acq_date"] - d["acq_date"].min()).dt.days.to_numpy()
    src, dst = [np.arange(n)], [np.arange(n)]
    for dd in np.unique(day):
        idx = np.nonzero((day == dd) | (day == dd - 1))[0]
        if len(idx) < 2:
            continue
        pairs = cKDTree(xy[idx]).query_pairs(CLUSTER_KM, output_type="ndarray")
        if not len(pairs):
            continue
        i, j = idx[pairs[:, 0]], idx[pairs[:, 1]]
        ok = np.abs(ts[i] - ts[j]) <= CLUSTER_S
        i, j = i[ok], j[ok]
        if not len(i):
            continue
        loc = np.unique(np.r_[i, j])
        li, lj = np.searchsorted(loc, i), np.searchsorted(loc, j)
        _, lab = connected_components(coo_matrix((np.ones(len(li)), (li, lj)), shape=(len(loc), len(loc))),
                                      directed=False)
        rep = pd.Series(loc).groupby(lab).transform("min").to_numpy()
        src.append(loc)
        dst.append(rep)
        # a star per window component keeps the closure while holding at most two edges per detection
    s, t = np.concatenate(src), np.concatenate(dst)
    _, lab = connected_components(coo_matrix((np.ones(len(s)), (s, t)), shape=(n, n)), directed=False)
    return lab


def viirs() -> None:
    peat, cells, quads = pc.Peat(), pc.study_cells(), pc.dadap_quads()
    v = pd.read_parquet(pc.WORK / "viirs_clean.parquet", columns=["lat", "lon", "acq_date", "t", "year"])
    out = []
    for y in YEARS:
        d = v[v["year"] == y].sort_values("t").reset_index(drop=True)
        d["cl"] = cluster_labels(d)
        first = d.groupby("cl")["t"].transform("min")
        st = (d[d["t"] == first].groupby("cl")
              .agg(lat=("lat", "mean"), lon=("lon", "mean"), start=("t", "first"), n_first=("lat", "size")))
        st["n_det"] = d.groupby("cl").size()
        d["onpeat"] = peat.is_peat(d["lat"].to_numpy(), d["lon"].to_numpy()) & \
            pc.in_study(d["lat"].to_numpy(), d["lon"].to_numpy(), cells)
        dp = d[d["onpeat"]]
        fk = (np.floor(dp["lat"].to_numpy() / FOOT).astype(np.int64) * 1_000_000
              + np.floor(dp["lon"].to_numpy() / FOOT).astype(np.int64))
        st["peat_cells"] = pd.Series(fk, index=dp.index).groupby(dp["cl"]).nunique()
        st["peat_cells"] = st["peat_cells"].fillna(0).astype(np.int64)
        st["peat_km2"] = st["peat_cells"] * (FOOT * 110.574) * (FOOT * 111.320 * np.cos(np.radians(st["lat"])))
        fl = flags(st["lat"].to_numpy(), st["lon"].to_numpy(), peat, cells, quads)
        for k, val in fl.items():
            st[k] = val
        st["year"] = y
        out.append(st.reset_index())
        pc.log(f"viirs {y}: {len(d):,} detections -> {len(st):,} fires; start on peat in study "
               f"{int((st.peat & st.study).sum()):,}")
    pd.concat(out, ignore_index=True).to_parquet(pc.WORK / "starts_viirs.parquet", index=False)


if __name__ == "__main__":
    globals()[sys.argv[1]]()
