"""The distance work for checks PP-3 and PP-4a, in 1 degree tiles of 1 arc-second pixels (about 30.9 m; D-F11 asks
for distance rasters at 30 m). Each tile carries a halo of 90 pixels (2.78 km) so distances up to 2 km are exact.

    python3 -I pipeline/place_tiles.py

Per tile:
- access = a Dadap canal-or-road pixel (any 4.78 m pixel inside the 1" pixel) or an OpenStreetMap road (every 1"
  pixel the line touches); distance = Euclidean distance between pixel centres on the tile's local metric grid
  (30.715 m north-south; 30.922 m x cos(tile centre latitude) east-west);
- peat land = PEATGRIDS peat (> 0.05 m, the 1 km pixel holding the 1" pixel centre) inside the study area and inside the
  Dadap map's coverage; its area by distance class (<= 0.5, 1, 2 km), per peat unit;
- the same sums weighted by the 2019 Sentinel-2 burned fraction (Gaveau et al. 2021 polygons rasterised at 1/3",
  summed to 1"), for PP-3's cross-check;
- PP-4a: burned area in the study area within 1 km of a 2019 VIIRS detection (distance from the 1" pixel centre to the
  nearest 1" pixel holding a cleaned 2019 S-NPP detection), peat and non-peat;
- the distance, peat, study, coverage and unit of every PP-3 start point in the tile.

Peat units: the spec's bootstrap is "by season and peat unit". The ministry's peat units (KHG) exist here only as
SIGAP map tiles, and those are blank over most of the peat (no fill over Central Kalimantan, Jambi or South Sumatra),
so they cannot define units. Units are instead connected areas of PEATGRIDS peat (8-connected 1 km pixels), cut at
whole degrees. Fixed before any PP-3 number was computed.

Outputs (data/place_work/): tiles_land.parquet, tiles_pp4a.parquet, starts_gfa_dist.parquet, starts_viirs_dist.parquet.
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import place_common as pc  # noqa: E402

H = 90
T = 3600
GAVEAU_GPKG = pc.WORK / "gaveau2019.gpkg"
XS = (500.0, 1000.0, 2000.0)


def peat_units(peat: pc.Peat) -> np.ndarray:
    from scipy.ndimage import label
    lab, n = label(peat.mask(), structure=np.ones((3, 3), bool))
    pc.log(f"PEATGRIDS peat: {n:,} connected areas in the box")
    return lab.astype(np.int64)


def study_table(cells):
    """Lookup of study membership by (ilat, ilon) of the case's 0.25 degree cells."""
    il = np.array([c // 100_000 for c in cells])
    jl = np.array([c % 100_000 - 3600 for c in cells])
    i0, j0 = il.min(), jl.min()
    tab = np.zeros((il.max() - i0 + 1, jl.max() - j0 + 1), bool)
    tab[il - i0, jl - j0] = True
    return tab, i0, j0


def study_mask(lat_c, lon_c, st):
    tab, i0, j0 = st
    ri = np.round(lat_c / 0.25).astype(np.int64) - i0
    ci = np.round(lon_c / 0.25).astype(np.int64) - j0
    okr = (ri >= 0) & (ri < tab.shape[0])
    okc = (ci >= 0) & (ci < tab.shape[1])
    m = np.zeros((len(lat_c), len(lon_c)), bool)
    m[np.ix_(okr, okc)] = tab[np.ix_(ri[okr], ci[okc])]
    return m


def coverage_mask(lat_c, lon_c, quads):
    x, _ = pc.webm_xy(np.zeros_like(lon_c), lon_c)
    _, y = pc.webm_xy(lat_c, np.zeros_like(lat_c))
    qx = np.floor((x + pc.WEBM_HALF) / pc.QUAD_M).astype(np.int64)
    qy = np.floor((y + pc.WEBM_HALF) / pc.QUAD_M).astype(np.int64)
    ux, uy = np.unique(qx), np.unique(qy)
    tab = np.array([[(a * 10_000 + b) in quads for a in ux] for b in uy])
    return tab[np.searchsorted(uy, qy)][:, np.searchsorted(ux, qx)]


def edt(feature: np.ndarray, dy: float, dx: float) -> np.ndarray:
    from scipy.ndimage import distance_transform_edt
    if not feature.any():
        return np.full(feature.shape, np.inf, np.float32)
    return distance_transform_edt(~feature, sampling=(dy, dx)).astype(np.float32)


def main() -> None:
    import pyogrio
    from rasterio.features import rasterize
    from rasterio.transform import from_origin
    peat, cells = pc.Peat(), pc.study_cells()
    st = study_table(cells)
    quads = pc.dadap_quads()
    units = peat_units(peat)
    pm = peat.mask()
    fk = np.load(pc.WORK / "dadap_fine_keys.npy")
    roads = pc.WORK / "osm_roads.gpkg"
    v19 = pd.read_parquet(pc.WORK / "viirs_clean.parquet", columns=["lat", "lon", "year"])
    v19 = v19[v19["year"] == 2019]
    starts = {k: pd.read_parquet(pc.WORK / f"starts_{k}.parquet") for k in ("gfa", "viirs")}

    # tiles: every 1 degree tile holding one of the study area's 0.25 degree cells
    cl = np.array([c // 100_000 for c in cells]) * 0.25
    cn = np.array([c % 100_000 - 3600 for c in cells]) * 0.25
    tiles = sorted({(int(np.floor(a + d1)), int(np.floor(b + d2))) for a, b in zip(cl, cn)
                    for d1 in (-0.125, 0.124) for d2 in (-0.125, 0.124)})
    pc.log(f"{len(tiles)} tiles")
    land_rows, pp4_rows, pt_rows = [], [], {k: [] for k in starts}
    for n_t, (ti, tj) in enumerate(tiles):
        lat_c = ti + 1 - (np.arange(T) + 0.5) * pc.FINE
        lon_c = tj + (np.arange(T) + 0.5) * pc.FINE
        S = study_mask(lat_c, lon_c, st)
        if not S.any():
            continue
        pr, _, okr = peat.index(lat_c, np.full(T, tj + 0.5))
        _, pcl, okc = peat.index(np.full(T, ti + 0.5), lon_c)
        P = pm[np.ix_(pr, pcl)] & np.outer(okr, okc) & S
        C = coverage_mask(lat_c, lon_c, quads)
        U = units[np.ix_(pr, pcl)] * 10_000 + (ti + 10) * 100 + (tj - 90)
        area_row = (pc.FINE * 110.574) * (pc.FINE * 111.320 * np.cos(np.radians(lat_c)))     # km2
        dy, dx = pc.FINE * 110574.0, pc.FINE * 111320.0 * np.cos(np.radians(ti + 0.5))
        tr_ext = from_origin(tj - H * pc.FINE, ti + 1 + H * pc.FINE, pc.FINE, pc.FINE)
        n_ext = T + 2 * H
        bbox_ext = (tj - H * pc.FINE, ti - H * pc.FINE, tj + 1 + H * pc.FINE, ti + 1 + H * pc.FINE)

        # PP-3 uses only peat land in coverage and start points on it, so a tile without such land needs no distances
        need_access = bool((P & C).any())
        g = pyogrio.read_dataframe(GAVEAU_GPKG, bbox=(tj, ti, tj + 1, ti + 1))
        has_s2 = len(g) > 0
        if not need_access and not has_s2:
            continue

        # --- distance to canal or road
        dacc = None
        if need_access:
            acc = np.zeros((n_ext, n_ext), bool)
            i_hi = int(round((ti + 1 - pc.LAT0) * 3600)) + H - 1           # fine row index of extended row 0
            j_lo = int(round((tj - pc.LON0) * 3600)) - H                   # fine col index of extended col 0
            k0 = np.searchsorted(fk, (i_hi - n_ext + 1) * pc.KEY_STRIDE)
            k1 = np.searchsorted(fk, (i_hi + 1) * pc.KEY_STRIDE)
            sel = fk[k0:k1]
            fi, fj = sel // pc.KEY_STRIDE, sel % pc.KEY_STRIDE
            r, c = i_hi - fi, fj - j_lo
            ok = (r >= 0) & (r < n_ext) & (c >= 0) & (c < n_ext)
            acc[r[ok], c[ok]] = True
            rd = pyogrio.read_dataframe(roads, bbox=bbox_ext, columns=[])
            rd = rd[rd.geometry.notna()]
            if len(rd):
                acc |= rasterize(((geom, 1) for geom in rd.geometry), out_shape=(n_ext, n_ext), transform=tr_ext,
                                 fill=0, dtype="uint8", all_touched=True).astype(bool)
            dacc = edt(acc, dy, dx)[H:H + T, H:H + T]
            del acc
            m = P & C
            if m.any():
                rows = np.nonzero(m)[0]
                u, inv = np.unique(U[m], return_inverse=True)
                w = area_row[rows]
                dm = dacc[m]
                rec = {"tile": (ti, tj), "unit": u, "area": np.bincount(inv, weights=w)}
                for x in XS:
                    rec[f"a{int(x)}"] = np.bincount(inv, weights=w * (dm <= x), minlength=len(u))
                land = pd.DataFrame({k: v for k, v in rec.items() if k != "tile"})
                land["ti"], land["tj"] = ti, tj
                for k in ("s2", *(f"s2_{int(x)}" for x in XS)):
                    land[k] = 0.0
                land_rows.append(land)
            # start points in the tile
            for k, s in starts.items():
                inn = (s["lat"] >= ti) & (s["lat"] < ti + 1) & (s["lon"] >= tj) & (s["lon"] < tj + 1)
                if not inn.any():
                    continue
                ss = s[inn]
                r = np.floor((ti + 1 - ss["lat"].to_numpy()) / pc.FINE).astype(np.int64).clip(0, T - 1)
                c = np.floor((ss["lon"].to_numpy() - tj) / pc.FINE).astype(np.int64).clip(0, T - 1)
                pt_rows[k].append(pd.DataFrame({"row_id": ss.index.to_numpy(), "d_acc_m": dacc[r, c],
                                                "px_peat": P[r, c], "px_study": S[r, c], "px_covered": C[r, c],
                                                "unit": U[r, c]}))

        # --- the 2019 Sentinel-2 burned area
        if has_s2:
            sub = 3
            b3 = rasterize(((geom, 1) for geom in g.geometry), out_shape=(T * sub, T * sub),
                           transform=from_origin(tj, ti + 1, pc.FINE / sub, pc.FINE / sub), fill=0, dtype="uint8",
                           all_touched=False)
            frac = b3.reshape(T, sub, T, sub).sum(axis=(1, 3), dtype=np.uint8).astype(np.float32) / (sub * sub)
            del b3
            frac[~S] = 0.0
            if frac.any():
                # PP-3 cross-check sums on peat land in coverage
                if dacc is not None and land_rows and land_rows[-1]["ti"].iloc[0] == ti \
                        and land_rows[-1]["tj"].iloc[0] == tj:
                    m = P & C & (frac > 0)
                    if m.any():
                        land = land_rows[-1]
                        rows = np.nonzero(m)[0]
                        w = area_row[rows] * frac[m]
                        idx = np.searchsorted(land["unit"].to_numpy(), U[m])
                        land["s2"] = np.bincount(idx, weights=w, minlength=len(land))
                        dm = dacc[m]
                        for x in XS:
                            land[f"s2_{int(x)}"] = np.bincount(idx, weights=w * (dm <= x), minlength=len(land))
                # PP-4a: distance to the nearest 2019 detection
                vv = v19[(v19["lat"] >= bbox_ext[1]) & (v19["lat"] < bbox_ext[3]) &
                         (v19["lon"] >= bbox_ext[0]) & (v19["lon"] < bbox_ext[2])]
                det = np.zeros((n_ext, n_ext), bool)
                r = np.floor((bbox_ext[3] - vv["lat"].to_numpy()) / pc.FINE).astype(np.int64)
                c = np.floor((vv["lon"].to_numpy() - bbox_ext[0]) / pc.FINE).astype(np.int64)
                ok = (r >= 0) & (r < n_ext) & (c >= 0) & (c < n_ext)
                det[r[ok], c[ok]] = True
                near = edt(det, dy, dx)[H:H + T, H:H + T] <= 1000.0
                del det
                wa = area_row[:, None] * frac
                pp4_rows.append({"ti": ti, "tj": tj,
                                 "burned_peat": float(wa[P].sum()), "near_peat": float(wa[P & near].sum()),
                                 "burned_nonpeat": float(wa[~P].sum()), "near_nonpeat": float(wa[~P & near].sum()),
                                 "detections_2019": int(ok.sum())})
        pc.log(f"  tile {n_t + 1}/{len(tiles)} ({ti},{tj}): peat-land px {int((P & C).sum()):,}; "
               f"S2 polygons {len(g):,}")

    pd.concat(land_rows, ignore_index=True).to_parquet(pc.WORK / "tiles_land.parquet", index=False)
    pd.DataFrame(pp4_rows).to_parquet(pc.WORK / "tiles_pp4a.parquet", index=False)
    for k, rows in pt_rows.items():
        d = pd.concat(rows, ignore_index=True).set_index("row_id")
        s = starts[k].join(d, how="left")
        s.to_parquet(pc.WORK / f"starts_{k}_dist.parquet", index=False)
    pc.log("done")


if __name__ == "__main__":
    main()
