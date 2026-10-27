"""Land track: the measurements TN-1, TN-2 and TN-3 of spec/revamp-2026-10.md, without permit files (TN-1p is not
run). Measurements, not pass/fail: the expectations the spec recorded beforehand are compared in the notes.

    python3 -I pipeline/land_measure.py detections   # the case's cleaned record + the cleaned live feed, on the grid
    python3 -I pipeline/land_measure.py tiles        # per tile: classes, edge distances, sums by 0.25-degree cell (lock)
    python3 -I pipeline/land_measure.py clusters     # fire events: detections within 750 m and one day, linked
    python3 -I pipeline/land_measure.py report       # shares, ratios, intervals -> data/measurements/TN-*.json

Grid: the ministry map tiles' own grid, 1/1200 degree (about 93 m), origin 94.8 E 9.1 S (land_grid.py). A detection
takes the land class of the grid cell under its centre point. Study area (amendment A1): the case's 1,539 land cells of
0.25 degree whose country is Indonesia, 95-119 E; within them, the land the forest-estate map draws (its function
classes, water bodies and 'undefined'). Marine conservation areas and undrawn pixels (sea, other countries) are not
land; detections there are counted and left out. Bootstrap blocks: those 0.25-degree cells (2,000 resamples, seed
20261022, percentile intervals). Publication (D-F13): totals by island and province only, never per permit or village.
"""
import json
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd

PIPE = Path(__file__).resolve().parent
CASE = PIPE.parent
sys.path.insert(0, str(PIPE))
import land_grid as G  # noqa: E402

RAW = CASE / "data" / "raw"
SHARED = RAW / "shared"
GRID = RAW / "land" / "grid"
WORK = RAW / "land" / "work"
SCAN = CASE / "data" / "season-2026-scan"
OUT = CASE / "data" / "measurements"
PX, RES, SPAN, NX, NY = G.PX, G.RES, G.SPAN, G.NX, G.NY
N0 = G.SOUTH + NY * SPAN
H = 64                                  # halo, grid cells (about 5.9 km): edge distances run across tile borders
SEED, B = 20261022, 2000
YEARS = list(range(2012, 2027))
RECORD_END = "2026-08-30"               # last day of the case's cleaned record; the live feed after it
EDGE_SHIFT = 375.0                      # metres
CLASSES = {1: "large-plantation-pattern oil palm", 2: "small-farm-pattern oil palm", 3: "customary forest",
           4: "conservation and protection forest", 5: "production forest", 6: "other-use land and all else"}
CKEY = {1: "oil_palm_large_plantation_pattern", 2: "oil_palm_small_farm_pattern", 3: "customary_forest",
        4: "conservation_protection_forest", 5: "production_forest", 6: "other_use_land_and_all_else"}
FN = {1: "conservation (KK)", 2: "protection (HL)", 3: "permanent production (HP)", 4: "limited production (HPT)",
      5: "convertible production (HPK)", 6: "other-use land (APL)", 7: "water body", 9: "undefined"}
ISLAND = {"Sumatra": ["Aceh", "North Sumatra", "West Sumatra", "Riau", "Jambi", "South Sumatra", "Bengkulu", "Lampung",
                      "Bangka-Belitung Islands", "Riau Islands"],
          "Java": ["Banten", "Jakarta", "West Java", "Central Java", "Special Region of Yogyakarta", "East Java"],
          "Bali": ["Bali"],
          "Kalimantan": ["West Kalimantan", "Central Kalimantan", "South Kalimantan", "East Kalimantan", "North Kalimantan"]}
OTHER_ISLANDS = "Nusa Tenggara and Sulawesi west of 119 E"
NSTRATA = {"main": 48, "ovl": 4, "fe": 64, "grp": 16, "bnd": 12, "fn": 16, "op": 9, "k50": 2}
PERIODS = {"2015": [2015], "2019": [2019], "2023": [2023], "2026_to_date": [2026], "2012_2026_pooled": YEARS}


def log(msg: str) -> None:
    print(f"{datetime.now(timezone.utc):%Y-%m-%dT%H:%M:%SZ} {msg}", flush=True)


def study_cells() -> pd.DataFrame:
    cs = pd.read_parquet(SCAN / "gcs" / "cell_static.parquet")
    st = cs[cs["is_land"] & (cs["country"] == "IDN") & cs["clon"].between(95.0, 119.0)].copy()
    st = st.sort_values("cell").reset_index(drop=True)
    st["island"] = st["adm1_name"].map({p: k for k, v in ISLAND.items() for p in v}).fillna(OTHER_ISLANDS)
    return st


ILAT0, ILON0 = -38, 376


def cell_lut(st: pd.DataFrame) -> np.ndarray:
    lut = np.full((80, 120), -1, np.int32)
    ilat = np.rint(st["clat"].to_numpy() / 0.25).astype(int) - ILAT0
    ilon = np.rint(st["clon"].to_numpy() / 0.25).astype(int) - ILON0
    lut[ilat, ilon] = np.arange(len(st))
    return lut


# ── detections ────────────────────────────────────────────────────────────────────────
def detections() -> None:
    import ingest_fires
    WORK.mkdir(parents=True, exist_ok=True)
    rec = pd.read_parquet(SHARED / "viirs_snpp" / "fires.parquet", columns=["lat", "lon", "acq_date", "acq_time", "product"],
                          dtype_backend="pyarrow")                       # arrow strings: a fraction of the memory
    n_rec = len(rec)
    rec = rec[rec["acq_date"] <= RECORD_END]
    rec = rec.astype({"lat": "float64", "lon": "float64", "acq_time": "int64", "acq_date": str, "product": str})
    raw = pd.concat([pd.read_csv(f) for f in sorted((SCAN / "nrt").glob("*.csv"))], ignore_index=True)
    raw = raw.rename(columns={"latitude": "lat", "longitude": "lon"}).drop_duplicates()
    mask_ids = set(pd.read_parquet(SCAN / "gcs" / "static_mask.parquet")["cell"].astype("int64"))
    kept, removed = ingest_fires.clean(raw, mask_ids)                    # the case's own rule: low confidence, mask
    kept = kept[kept["acq_date"] > RECORD_END].copy()
    kept["product"] = "NRT_LIVE"
    as_of = str(kept["acq_date"].max())
    d = pd.concat([rec, kept[["lat", "lon", "acq_date", "acq_time", "product"]]], ignore_index=True)
    gx = np.floor((d["lon"].to_numpy() - G.WEST) / RES).astype(np.int64)
    gy = np.floor((N0 - d["lat"].to_numpy()) / RES).astype(np.int64)
    inbox = (gx >= 0) & (gx < NX * PX) & (gy >= 0) & (gy < NY * PX)
    d = d[inbox].copy()
    d["gx"], d["gy"] = gx[inbox].astype(np.int32), gy[inbox].astype(np.int32)
    d["day"] = pd.to_datetime(d["acq_date"]).to_numpy().astype("datetime64[D]").astype(np.int64).astype(np.int32)
    d["time"] = d["acq_time"].astype(np.int16)
    d = d.sort_values(["day", "time"], kind="stable").reset_index(drop=True)
    d[["lat", "lon", "day", "time", "gx", "gy", "product"]].to_parquet(WORK / "det.parquet", index=False)
    meta = {"record_rows": n_rec, "record_to": RECORD_END, "live_rows_raw": int(len(raw)), "live_removed": int(len(removed)),
            "live_kept_after_record": int(len(kept)), "as_of": as_of, "in_tile_box": int(len(d)),
            "first_day": str(d["acq_date"].min()), "last_day": str(d["acq_date"].max())}
    (WORK / "det_meta.json").write_text(json.dumps(meta, indent=1))
    log(f"detections: {meta}")


# ── tiles ─────────────────────────────────────────────────────────────────────────────
def dist_to(mask: np.ndarray, samp) -> np.ndarray:
    """Metres from every grid cell to the nearest cell of `mask` (inf when the mosaic holds none)."""
    from scipy import ndimage as ndi
    if not mask.any():
        return np.full(mask.shape, np.inf, np.float32)
    return ndi.distance_transform_edt(~mask, sampling=samp).astype(np.float32)


def band(d: np.ndarray) -> np.ndarray:
    """1 = (0, 1 km], 2 = (1, 5 km], 3 = beyond 5 km."""
    out = np.full(d.shape, 3, np.uint8)
    out[d <= 5000] = 2
    out[d <= 1000] = 1
    return out


def mosaic(i: int, j: int, cache: dict) -> np.ndarray:
    """The tile's geo layer with a halo of H cells from its eight neighbours (zeros where no land tile exists)."""
    m = np.zeros((PX + 2 * H, PX + 2 * H), np.uint8)
    rows = {1: (slice(0, H), slice(PX - H, PX)), 0: (slice(H, H + PX), slice(0, PX)), -1: (slice(H + PX, PX + 2 * H), slice(0, H))}
    cols = {-1: (slice(0, H), slice(PX - H, PX)), 0: (slice(H, H + PX), slice(0, PX)), 1: (slice(H + PX, PX + 2 * H), slice(0, H))}
    for di in (-1, 0, 1):
        for dj in (-1, 0, 1):
            key = (i + di, j + dj)
            if key not in cache:
                p = GRID / "base" / f"{i + di:02d}_{j + dj:02d}.npz"
                cache[key] = np.load(p)["geo"] if p.exists() else None
            g = cache[key]
            if g is not None:
                m[rows[dj][0], cols[di][0]] = g[rows[dj][1], cols[di][1]]
    return m


DET_COLS = ("study", "cell", "cls", "fn", "flags", "op19", "op21", "fe", "fe_plus", "fe_minus", "cp", "prod", "near")


def tiles() -> None:
    st = study_cells()
    lut = cell_lut(st)
    ncell = len(st)
    det = pd.read_parquet(WORK / "det.parquet", columns=["gx", "gy"])
    ti = (det["gx"].to_numpy() // PX).astype(np.int16)
    tj = (NY - 1 - det["gy"].to_numpy() // PX).astype(np.int16)
    rr = (det["gy"].to_numpy() % PX).astype(np.int32)
    cc = (det["gx"].to_numpy() % PX).astype(np.int32)
    tkey = ti.astype(np.int32) * 100 + tj
    order = np.argsort(tkey, kind="stable")
    keys, starts = np.unique(tkey[order], return_index=True)
    det_idx = {int(k): order[s:e] for k, s, e in zip(keys, starts, list(starts[1:]) + [len(order)])}
    att = {c: np.zeros(len(det), np.int16 if c == "cell" else np.uint8) for c in DET_COLS}
    # every detection's 0.25-degree study cell (or -1), from the centre of the grid cell it falls in
    lat_d = N0 - (det["gy"].to_numpy() + 0.5) * RES
    lon_d = G.WEST + (det["gx"].to_numpy() + 0.5) * RES
    att["cell"][:] = lut[np.rint(lat_d / 0.25).astype(int) - ILAT0, np.rint(lon_d / 0.25).astype(int) - ILON0]
    acc = {k: np.zeros((18, ncell * n)) for k, n in NSTRATA.items()}
    cache: dict = {}
    land = sorted(G.land_tiles(), key=lambda t: (t[1], t[0]))
    t_all = time.time()
    for i, j in land:
        t0 = time.time()
        for k in [k for k in cache if k[1] < j - 1]:
            del cache[k]
        key = f"{i:02d}_{j:02d}"
        b = np.load(GRID / "base" / f"{key}.npz")
        fn, flags, op19, op21, geo = (b[k] for k in ("fn", "flags", "op19", "op21", "geo"))
        cls = geo & 7
        w, s, e, n = G.tile_bounds(i, j)
        lat_r = n - (np.arange(PX) + 0.5) * RES
        lon_c = w + (np.arange(PX) + 0.5) * RES
        cidx = lut[(np.rint(lat_r / 0.25).astype(int) - ILAT0)[:, None], (np.rint(lon_c / 0.25).astype(int) - ILON0)[None, :]]
        study = (cls > 0) & (cidx >= 0)
        # edges, on the tile plus its halo; distances in metres
        mg = mosaic(i, j, cache)
        samp = (RES * 110574.0, RES * 111320.0 * np.cos(np.radians((n + s) / 2)))
        mcls = mg & 7
        land_m = mcls > 0
        fe_m = (mg & 8) > 0
        crop = (slice(H, H + PX), slice(H, H + PX))
        d_out = dist_to(fe_m, samp)[crop]
        d_in = dist_to(land_m & ~fe_m, samp)               # forest-estate cells: metres to land outside it (not sea)
        fe_minus_m = fe_m & (d_in > EDGE_SHIFT)
        del d_in
        d_out_minus = dist_to(fe_minus_m, samp)[crop]
        d_cp = dist_to((mg & 16) > 0, samp)[crop]
        d_prod = dist_to((mg & 32) > 0, samp)[crop]
        dmin = np.full(mg.shape, np.inf, np.float32)
        for k in range(1, 7):
            mk = mcls == k
            if mk.any():
                dk = dist_to(mk, samp)
                o = land_m & ~mk
                dmin[o] = np.minimum(dmin[o], dk[o])
        near = (dmin[crop] <= EDGE_SHIFT).astype(np.uint8)
        del dmin
        fe_t, fe_minus_t = fe_m[crop], fe_minus_m[crop]
        fe_band = np.where(fe_t, 0, band(d_out)).astype(np.uint8)
        fe_plus = np.where(fe_t | (d_out <= EDGE_SHIFT), 0, band(d_out - EDGE_SHIFT)).astype(np.uint8)
        fe_minus = np.where(fe_minus_t, 0, band(d_out_minus)).astype(np.uint8)
        cp_band = np.where(fe_t, 0, band(d_cp)).astype(np.uint8)
        prod_band = np.where(fe_t, 0, band(d_prod)).astype(np.uint8)
        del d_out, d_out_minus, d_cp, d_prod, mg
        khg, pipp, pipf, gfw, pg = ((flags >> s_) & 1 for s_ in (1, 2, 3, 4, 5))
        c0 = cls.astype(np.int16) - 1
        codes = {"main": c0 * 8 + khg * 4 + gfw * 2 + pg, "ovl": pipp * 2 + pipf,
                 "fe": fe_band.astype(np.int16) * 16 + fe_plus * 4 + fe_minus, "grp": cp_band.astype(np.int16) * 4 + prod_band,
                 "bnd": c0 * 2 + near, "fn": fn, "op": op19.astype(np.int16) * 3 + op21, "k50": (flags >> 6) & 1}
        # sums over the study area's grid cells, by 0.25-degree cell and stratum: land, MCD64A1 by year, Sentinel-2
        phi = np.radians(n - np.arange(PX + 1) * RES)
        area_row = 6371007.2 ** 2 * np.radians(RES) * (np.sin(phi[:-1]) - np.sin(phi[1:])) / 1e4      # hectares
        m = study
        ci = cidx[m].astype(np.int64)
        ar = np.broadcast_to(area_row[:, None], (PX, PX))[m]
        mcd = np.load(GRID / "mcd" / f"{key}.npz")["mcd"][m]
        s2 = [np.load(GRID / "s2" / str(y) / f"{key}.npz")["s2"][m].astype(np.float64) / 200 for y in (2019, 2023)]
        burned = mcd != 0
        for name, code in codes.items():
            k = NSTRATA[name]
            flat = ci * k + code[m]
            size = ncell * k
            acc[name][0] += np.bincount(flat, weights=ar, minlength=size)
            if burned.any():
                fb, ab, mb = flat[burned], ar[burned], mcd[burned]
                for y in YEARS:
                    sel = ((mb >> (y - 2012)) & 1).astype(bool)
                    if sel.any():
                        acc[name][1 + y - 2012] += np.bincount(fb[sel], weights=ab[sel], minlength=size)
            for t, f in enumerate(s2):
                sel = f > 0
                if sel.any():
                    acc[name][16 + t] += np.bincount(flat[sel], weights=(ar * f)[sel], minlength=size)
        # the detections that fall in this tile
        idx = det_idx.get(i * 100 + j)
        if idx is not None:
            r_, c_ = rr[idx], cc[idx]
            for col, arr in (("study", study), ("cls", cls), ("fn", fn), ("flags", flags), ("op19", op19),
                             ("op21", op21), ("fe", fe_band), ("fe_plus", fe_plus), ("fe_minus", fe_minus),
                             ("cp", cp_band), ("prod", prod_band), ("near", near)):
                att[col][idx] = arr[r_, c_]
        log(f"tile {key}: {time.time() - t0:.0f}s, study cells {int(m.sum()):,}, detections {0 if idx is None else len(idx):,}")
    np.savez_compressed(WORK / "sums.npz", **acc)
    np.savez_compressed(WORK / "det_attr.npz", **att)
    log(f"tiles done in {(time.time() - t_all) / 60:.1f} min")


# ── fire events ───────────────────────────────────────────────────────────────────────
def clusters() -> None:
    """Single linkage: two detections are one event if within 750 m and their UTC dates differ by 0 or 1 day."""
    import numba
    from scipy.spatial import cKDTree

    @numba.njit(cache=False)
    def union(parent, a, b):
        for k in range(a.size):
            x, y = a[k], b[k]
            while parent[x] != x:
                parent[x] = parent[parent[x]]
                x = parent[x]
            while parent[y] != y:
                parent[y] = parent[parent[y]]
                y = parent[y]
            if x < y:
                parent[y] = x
            elif y < x:
                parent[x] = y

    @numba.njit(cache=False)
    def roots(parent):
        for k in range(parent.size):
            x = k
            while parent[x] != x:
                x = parent[x]
            parent[k] = x
        return parent

    det = pd.read_parquet(WORK / "det.parquet", columns=["lat", "lon", "day", "time"])
    att = np.load(WORK / "det_attr.npz")
    keep = att["study"].astype(bool)
    d = det[keep].reset_index(drop=True)                          # still in time order
    lat, lon = np.radians(d["lat"].to_numpy()), np.radians(d["lon"].to_numpy())
    xy = np.column_stack([6371.0 * lon * np.cos(lat), 6371.0 * lat])          # km, locally true
    day = d["day"].to_numpy()
    n = len(d)
    parent = np.arange(n, dtype=np.int64)
    cut = np.flatnonzero(np.diff(day)) + 1
    starts = np.concatenate([[0], cut])
    ends = np.concatenate([cut, [n]])
    prev = None
    for s, e in zip(starts, ends):
        tree = cKDTree(xy[s:e])
        p = tree.query_pairs(0.75, output_type="ndarray")
        if len(p):
            union(parent, p[:, 0].astype(np.int64) + s, p[:, 1].astype(np.int64) + s)
        if prev is not None and prev[2] == day[s] - 1:
            sdm = tree.sparse_distance_matrix(prev[0], 0.75, output_type="ndarray")
            if len(sdm):
                union(parent, sdm["i"].astype(np.int64) + s, sdm["j"].astype(np.int64) + prev[1])
        prev = (tree, s, day[s])
    root = roots(parent)
    tkey = day.astype(np.int64) * 10000 + d["time"].to_numpy().astype(np.int64)
    first_idx = pd.Series(np.arange(n)).groupby(root).transform("min").to_numpy()      # time order: min = earliest
    is_first = tkey == tkey[first_idx]
    n_first = pd.Series(is_first.astype(np.int64)).groupby(root).transform("sum").to_numpy()
    wfirst = np.where(is_first, 1.0 / n_first, 0.0)
    ev_id, ev_of = np.unique(root, return_inverse=True)
    cls = att["cls"][keep].astype(np.int64)
    fe_in = (att["fe"][keep] == 0).astype(np.int64)
    nev = len(ev_id)
    F = np.zeros((nev, 6))
    np.add.at(F, (ev_of, cls - 1), wfirst)
    Nn = np.zeros((nev, 6))
    np.add.at(Nn, (ev_of, cls - 1), 1.0)
    FEF = np.zeros((nev, 2))
    np.add.at(FEF, (ev_of, fe_in), wfirst)
    FEN = np.zeros((nev, 2))
    np.add.at(FEN, (ev_of, fe_in), 1.0)
    first_point = first_idx[np.unique(root, return_index=True)[1]]
    cell_first = att["cell"][keep][first_point]
    year_first = (np.datetime64("1970-01-01") + day[first_point].astype("timedelta64[D]")).astype("datetime64[Y]").astype(int) + 1970
    np.savez_compressed(WORK / "clusters.npz", F=F.astype(np.float32), N=Nn.astype(np.int32), FEF=FEF.astype(np.float32),
                        FEN=FEN.astype(np.int32), cell=cell_first.astype(np.int16), year=year_first.astype(np.int16))
    log(f"clusters: {n:,} detections in {nev:,} events")


# ── report ────────────────────────────────────────────────────────────────────────────
def rnd(x, k=4):
    if x is None:
        return None
    x = float(x)
    return None if not np.isfinite(x) else round(x, k)


def collapse(arr: np.ndarray, set_name: str, fn) -> np.ndarray:
    """Sum strata of one set into K output categories: fn(stratum) -> category index or -1 (dropped)."""
    k = NSTRATA[set_name]
    cats = np.array([fn(s) for s in range(k)])
    K = cats.max() + 1
    M = np.zeros((k, K))
    for s, c in enumerate(cats):
        if c >= 0:
            M[s, c] = 1
    return arr @ M


def shares(num: np.ndarray, land: np.ndarray, W: np.ndarray, labels: list[str]) -> dict:
    """Each category's share of `num` and of `land` (cells x K), the ratio, and percentile intervals from W."""
    tot, ltot = num.sum(), land.sum()
    s = num.sum(0) / tot if tot > 0 else np.full(num.shape[1], np.nan)
    a = land.sum(0) / ltot if ltot > 0 else np.full(num.shape[1], np.nan)
    with np.errstate(divide="ignore", invalid="ignore"):
        r = s / a
        nb, lb = W @ num, W @ land
        sb = nb / nb.sum(1, keepdims=True)
        ab = lb / lb.sum(1, keepdims=True)
        rb = sb / ab
        q = lambda x: np.nanpercentile(x, [2.5, 97.5], axis=0) if np.isfinite(x).any() else np.full((2, x.shape[1]), np.nan)
        cs, ca, cr = q(sb), q(ab), q(rb)
    return {"total": rnd(tot, 1), "by": {lab: {"amount": rnd(num[:, k].sum(), 1), "share": rnd(s[k]), "share_ci": [rnd(cs[0, k]), rnd(cs[1, k])],
                                              "land_share": rnd(a[k]), "land_share_ci": [rnd(ca[0, k]), rnd(ca[1, k])],
                                              "ratio": rnd(r[k], 3), "ratio_ci": [rnd(cr[0, k], 3), rnd(cr[1, k], 3)]}
                                        for k, lab in enumerate(labels)}}


def report() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    st = study_cells()
    ncell = len(st)
    meta = json.loads((WORK / "det_meta.json").read_text())
    sums = {k: v.reshape(18, ncell, NSTRATA[k]) for k, v in np.load(WORK / "sums.npz").items()}
    det = pd.read_parquet(WORK / "det.parquet", columns=["day"])
    att = {k: v for k, v in np.load(WORK / "det_attr.npz").items()}
    year = (np.datetime64("1970-01-01") + det["day"].to_numpy().astype("timedelta64[D]")).astype("datetime64[Y]").astype(int) + 1970
    study = att["study"].astype(bool)
    in_cell = att["cell"] >= 0
    cls, flags = att["cls"].astype(int), att["flags"].astype(int)
    khg, pipp, pipf, gfw, pg = ((flags >> s_) & 1 for s_ in (1, 2, 3, 4, 5))
    det_codes = {"main": (cls - 1) * 8 + khg * 4 + gfw * 2 + pg, "ovl": pipp * 2 + pipf,
                 "fe": att["fe"].astype(int) * 16 + att["fe_plus"] * 4 + att["fe_minus"], "grp": att["cp"].astype(int) * 4 + att["prod"],
                 "bnd": (cls - 1) * 2 + att["near"], "fn": att["fn"].astype(int), "op": att["op19"].astype(int) * 3 + att["op21"],
                 "k50": (flags >> 6) & 1}
    # detections by year, cell and stratum (study area only)
    dsum = {}
    yi = year[study] - 2012
    ci = att["cell"][study].astype(np.int64)
    for name, code in det_codes.items():
        k = NSTRATA[name]
        flat = (yi.astype(np.int64) * ncell + ci) * k + code[study]
        dsum[name] = np.bincount(flat, minlength=len(YEARS) * ncell * k).reshape(len(YEARS), ncell, k).astype(np.float64)

    def fire(name: str, measure: str, period: str):
        yrs = PERIODS[period]
        if measure == "detections":
            return sum(dsum[name][y - 2012] for y in yrs)
        if measure == "mcd64a1_ha":
            return sum(sums[name][1 + y - 2012] for y in yrs)
        if measure == "s2_ha":
            return {"2019": sums[name][16], "2023": sums[name][17]}.get(period)
        raise KeyError(measure)

    # scopes and their bootstrap weights (cells resampled with replacement within the scope)
    rng = np.random.default_rng(SEED)
    scopes = {"study_area": np.arange(ncell)}
    for isl in list(ISLAND) + [OTHER_ISLANDS]:
        sel = np.flatnonzero(st["island"].to_numpy() == isl)
        if len(sel):
            scopes[f"island:{isl}"] = sel
    for p in sorted(st["adm1_name"].unique()):
        scopes[f"province:{p}"] = np.flatnonzero(st["adm1_name"].to_numpy() == p)
    W = {}
    for sc, sel in scopes.items():
        draw = rng.integers(0, len(sel), size=(B, len(sel)))
        W[sc] = np.stack([np.bincount(row, minlength=len(sel)) for row in draw]).astype(np.float64)

    def table(set_name: str, catfn, labels: list[str], measures=("detections", "mcd64a1_ha", "s2_ha"), scope_filter=None,
              periods=PERIODS) -> dict:
        land = collapse(sums[set_name][0], set_name, catfn)
        out = {}
        for sc, sel in scopes.items():
            if scope_filter and not scope_filter(sc):
                continue
            res = {"cells": int(len(sel)), "land_ha": rnd(land[sel].sum(), 0)}
            for per in periods:
                res[per] = {}
                for meas in measures:
                    f = fire(set_name, meas, per)
                    if f is None:
                        continue
                    res[per][meas] = shares(collapse(f, set_name, catfn)[sel], land[sel], W[sc], labels)
            out[sc] = res
        return out

    labels6 = [CKEY[k] for k in range(1, 7)]
    t1 = table("main", lambda s: s // 8, labels6)
    ovl_peat = table("ovl", lambda s: s // 2, ["outside", "inside"], scope_filter=lambda sc: not sc.startswith("province"))
    ovl_prim = table("ovl", lambda s: s % 2, ["outside", "inside"], scope_filter=lambda sc: not sc.startswith("province"))
    fn_labels = [FN.get(c, f"code {c}") for c in range(16)]
    fn_tab = table("fn", lambda s: s, fn_labels, scope_filter=lambda sc: sc == "study_area")
    for res in fn_tab.values():                      # keep only the codes that occur on the study area's land
        for per in PERIODS:
            for meas in res[per].values():
                meas["by"] = {lab: v for lab, v in meas["by"].items() if (v["land_share"] or 0) > 0}
    op_land = sums["op"][0].sum(0)
    op_agree = {"both_maps_large_plantation": rnd(op_land[1 * 3 + 1], 0), "both_maps_small_farm": rnd(op_land[2 * 3 + 2], 0),
                "2019_large_2021_small": rnd(op_land[1 * 3 + 2], 0), "2019_small_2021_large": rnd(op_land[2 * 3 + 1], 0),
                "only_2019_map": rnd(op_land[3] + op_land[6], 0), "only_2016_2021_extent": rnd(op_land[1] + op_land[2], 0)}

    # TN-2: peat against mineral soil, three maps side by side, and crossed with the classes
    peat_maps = {"official_peat_units_KHG": lambda s: (s // 4) % 2, "gfw_peat_composite": lambda s: (s // 2) % 2,
                 "peatgrids": lambda s: s % 2}
    t2 = {m: table("main", f, ["mineral", "peat"]) for m, f in peat_maps.items()}
    t2x = {m: table("main", (lambda f: (lambda s: (s // 8) * 2 + f(s)))(f), [f"{CKEY[c]}|{p}" for c in range(1, 7) for p in ("mineral", "peat")],
                    scope_filter=lambda sc: not sc.startswith("province")) for m, f in peat_maps.items()}
    k50_land = sums["k50"][0].sum(0)
    khg_land = collapse(sums["main"][0], "main", peat_maps["official_peat_units_KHG"]).sum(0)
    k50_det = dsum["k50"].sum((0, 1))
    khg_note = {"used": "khg_ar_250k (national, 1:250,000)", "not_used": "khg_ar_50k (partial 1:50,000 remapping)",
                "khg_ar_250k_land_ha_in_study_area": rnd(khg_land[1], 0), "khg_ar_50k_land_ha_in_study_area": rnd(k50_land[1], 0),
                "khg_ar_50k_area_as_share_of_khg_ar_250k": rnd(k50_land[1] / khg_land[1]),
                "detections_2012_2026_on_khg_ar_50k": int(k50_det[1])}
    isl_arr = st["island"].to_numpy()
    khg_cells = collapse(sums["main"][0], "main", peat_maps["official_peat_units_KHG"])[:, 1]
    khg_note["drawn_land_ha_by_island"] = {isl: {"khg_ar_250k": rnd(khg_cells[isl_arr == isl].sum(), 0),
                                                 "khg_ar_50k": rnd(sums["k50"][0][isl_arr == isl, 1].sum(), 0)}
                                           for isl in sorted(set(isl_arr))}
    khg_note["note"] = ("Drawn area on the study area's mapped land, for setting against the published area of the units; "
                        "the 1:50,000 layer draws a small part of it and is not used.")

    # TN-3: forest-estate edges
    fe_lab = ["inside_forest_estate", "outside_0_1km", "outside_1_5km", "outside_beyond_5km"]
    t3_band = table("fe", lambda s: s // 16, fe_lab, measures=("detections", "mcd64a1_ha"))
    t3_out = table("fe", lambda s: (s // 16) - 1, fe_lab[1:], measures=("detections", "mcd64a1_ha"))
    t3_plus = table("fe", lambda s: (s // 4) % 4, fe_lab, measures=("detections",), scope_filter=lambda sc: not sc.startswith("province"))
    t3_minus = table("fe", lambda s: s % 4, fe_lab, measures=("detections",), scope_filter=lambda sc: not sc.startswith("province"))
    grp_cp = table("grp", lambda s: (s // 4) - 1, ["0_1km", "1_5km", "beyond_5km"], measures=("detections",),
                   scope_filter=lambda sc: not sc.startswith("province"))
    grp_pr = table("grp", lambda s: (s % 4) - 1 if s // 4 > 0 else -1, ["0_1km", "1_5km", "beyond_5km"], measures=("detections",),
                   scope_filter=lambda sc: not sc.startswith("province"))
    # how many detections change class when edges move 375 m
    sens = {}
    for per, yrs in PERIODS.items():
        sel = study & np.isin(year, yrs)
        fe0, fp, fm = att["fe"][sel], att["fe_plus"][sel], att["fe_minus"][sel]
        nr = att["near"][sel].astype(bool)
        c_ = cls[sel]
        sens[per] = {"detections": int(sel.sum()),
                     "forest_estate_edges_out_375m": {"change_inside_outside": int(((fe0 == 0) != (fp == 0)).sum()),
                                                      "change_band": int((fe0 != fp).sum())},
                     "forest_estate_edges_in_375m": {"change_inside_outside": int(((fe0 == 0) != (fm == 0)).sum()),
                                                     "change_band": int((fe0 != fm).sum())},
                     "within_375m_of_another_class": {"all": int(nr.sum()), "share": rnd(nr.mean() if len(nr) else np.nan),
                                                      "by_class": {CKEY[k]: {"n": int(nr[c_ == k].sum()), "of": int((c_ == k).sum()),
                                                                             "share": rnd(nr[c_ == k].mean() if (c_ == k).any() else np.nan)}
                                                                   for k in range(1, 7)}}}
    bnd_land = sums["bnd"][0].sum(0).reshape(6, 2)
    land_near = {CKEY[k]: rnd(bnd_land[k - 1, 1] / bnd_land[k - 1].sum()) for k in range(1, 7)}

    # TN-3: fire events, "first seen in"
    cl = np.load(WORK / "clusters.npz")
    Fv, Nv, FEF, FEN, cell_f, year_f = cl["F"].astype(float), cl["N"].astype(float), cl["FEF"].astype(float), cl["FEN"].astype(float), cl["cell"].astype(int), cl["year"].astype(int)
    land6 = collapse(sums["main"][0], "main", lambda s: s // 8)
    events = {}
    for sc, sel in scopes.items():
        if sc.startswith("province"):
            continue
        insc = np.isin(cell_f, sel)
        pos = np.full(ncell, -1)
        pos[sel] = np.arange(len(sel))
        res = {}
        for per, yrs in PERIODS.items():
            e = insc & np.isin(year_f, yrs)
            if not e.any():
                continue
            size = Nv[e].sum(1)
            multi = (Nv[e] > 0).sum(1) > 1
            M = Fv[e].T @ Nv[e]
            Mf = FEF[e].T @ FEN[e]
            per_cell = np.zeros((len(sel), 6))
            np.add.at(per_cell, pos[cell_f[e]], Fv[e])
            res[per] = {"events": int(e.sum()), "detections": int(size.sum()), "median_detections_per_event": rnd(np.median(size), 1),
                        "single_detection_events_share": rnd((size == 1).mean()),
                        "events_spanning_more_than_one_class_share": rnd(multi.mean()),
                        "detections_in_multi_class_events_share": rnd(size[multi].sum() / size.sum()),
                        "first_seen_in": shares(per_cell, land6[sel], W[sc], labels6),
                        "first_seen_class_by_detection_class": {CKEY[a + 1]: {CKEY[b + 1]: rnd(M[a, b] / M[a].sum() if M[a].sum() else np.nan)
                                                                             for b in range(6)} for a in range(6)},
                        "first_seen_class_detections": {CKEY[a + 1]: rnd(M[a].sum(), 1) for a in range(6)},
                        "forest_estate_first_seen_by_detection": {
                            f: {g: rnd(Mf[a, b] / Mf[a].sum() if Mf[a].sum() else np.nan) for b, g in enumerate(("outside", "inside"))}
                            for a, f in enumerate(("first_seen_outside_forest_estate", "first_seen_inside_forest_estate"))}}
        events[sc] = res

    # bookkeeping: what fell where
    base_rep = json.loads((GRID / "base_report.json").read_text())
    counts = {}
    for per, yrs in PERIODS.items():
        y = np.isin(year, yrs)
        counts[per] = {"in_tile_box": int(y.sum()), "in_study_cells": int((y & in_cell).sum()),
                       "on_mapped_land_in_study_cells": int((y & study).sum()),
                       "in_study_cells_off_mapped_land": int((y & in_cell & ~study).sum()),
                       "off_land_by_map_code": {str(c): int(((att["fn"] == c) & y & in_cell & ~study).sum()) for c in (0, 8, 15)}}
    patch_rep = json.loads((GRID / "khgpatch_report.json").read_text())
    write_all(st, meta, t1, ovl_peat, ovl_prim, fn_tab, op_agree, t2, t2x, t3_band, t3_out, t3_plus, t3_minus, grp_cp, grp_pr,
              sens, land_near, events, counts, base_rep, patch_rep, khg_note)


# ── writing ───────────────────────────────────────────────────────────────────────────
def inputs(meta: dict) -> list[dict]:
    sig = json.loads((RAW / "sigap" / "manifest.json").read_text())
    got = sorted(v["retrieved"] for v in sig["tiles"].values())
    khg_got = sorted(v["retrieved"] for v in json.loads((RAW / "land" / "sigap_khg_250k" / "manifest.json").read_text())["tiles"].values())
    mcd_months = json.loads((RAW / "land" / "mcd_annual" / "months.json").read_text())
    return [
        {"name": "VIIRS S-NPP 375 m active fires (NASA FIRMS), the case's cleaned record",
         "version": "standard processing to 2026-04-27, near-real-time from 2026-04-28; collection 2",
         "dates": f"{meta['first_day']} to {meta['as_of']}", "url": "https://firms.modaps.eosdis.nasa.gov/",
         "files": "data/raw/shared/viirs_snpp/fires.parquet (to 2026-08-30) + data/season-2026-scan/nrt/ (from 2026-08-31), "
                  "cleaned by ingest_fires.clean (low confidence, FIRMS types 1-3 where present, static mask)"},
        {"name": "MODIS MCD64A1 burned area", "version": "v061 (Burn Date layer)", "dates": "2012-01 to 2026-08",
         "tiles": list(G.MODIS_TILES), "months_per_tile_by_year": mcd_months["months_per_tile"],
         "url": "https://doi.org/10.5067/MODIS/MCD64A1.061", "files": "data/raw/shared/mcd64a1/"},
        {"name": "Sentinel-2 burned area for Indonesia, Gaveau, Descals and Salim 2026", "version": "Zenodo v2 (19 March 2026)",
         "dates": "calendar years 2019 and 2023 used (2019-2024 published)", "licence": "CC BY 4.0",
         "url": "https://doi.org/10.5281/zenodo.19104282"},
        {"name": "Forestry Ministry map service (SIGAP WMS), map images only", "credit": "Kementerian Kehutanan, SIGAP (sigap.kehutanan.go.id)",
         "layers": {"kwshutan_ar_250k_jun2026": "forest estate by function, June 2026, 1:250,000",
                    "hutan_adat_50k_092025": "customary forest, September 2025, 1:50,000",
                    "khg_ar_250k": f"peat hydrological units (KHG), national, 1:250,000 (retrieved {khg_got[0]} to {khg_got[-1]})",
                    "khg_ar_50k": "peat hydrological units, partial 1:50,000 remapping (fetched, not used)",
                    "pippib_2026_i_250k": "moratorium map 2026-I, 1:250,000"},
         "retrieved": f"{got[0]} to {got[-1]}", "url": sig["service"],
         "rules": "Permenhut 2/2026 Art. 28 and 31: analysis results may be published with the source cited; use reported to the ministry by 22 April 2027"},
        {"name": "Oil palm 2019, industrial and smallholder (Descals et al. 2021, ESSD 13:1211)", "version": "Zenodo v1",
         "licence": "CC BY 4.0", "url": "https://doi.org/10.5281/zenodo.4473715"},
        {"name": "Oil-palm extent 2016-2021 (Descals et al. 2024, ESSD 16:5111)", "version": "Zenodo v1.2", "licence": "CC BY 4.0",
         "url": "https://doi.org/10.5281/zenodo.13379129"},
        {"name": "Global peatland extent (Global Forest Watch; Indonesia: Miettinen et al. 2016 with Gumbricht et al. 2017)",
         "version": "gfw_peatlands v20230315", "licence": "CC BY 4.0",
         "url": "https://data-api.globalforestwatch.org/dataset/gfw_peatlands/v20230315"},
        {"name": "PEATGRIDS peat thickness (Widyastuti et al. 2025)", "version": "v1 (1 km)", "licence": "CC BY 4.0",
         "url": "https://doi.org/10.5281/zenodo.12559239"},
        {"name": "The case's 0.25-degree cells and provinces (geoBoundaries ADM1, by cell centre)",
         "files": "data/season-2026-scan/gcs/cell_static.parquet", "url": "https://www.geoboundaries.org/"},
    ]


GRID_NOTE = ("One grid for everything: the ministry map tiles' own grid, 1/1200 degree (about 93 m; origin 94.8 E, 9.1 S; "
             "2,048-cell tiles, 96 of them holding land). Forest estate, customary forest, peat units and moratorium map: "
             "read cell by cell from the map images (one legend colour per cell). Oil palm: each 93 m cell takes the most "
             "common 10 m class inside it. MCD64A1: each cell takes its 500 m pixel's value (nearest). Sentinel-2: each cell "
             "holds the share of its 20 m pixels burned. GFW peat: peat where at least half the cell's 0.00025-degree pixels "
             "are peat. PEATGRIDS: the 1 km cell holding the grid cell's centre. Detections: the cell under the detection's "
             "centre point (a VIIRS pixel is 375 m, so this is a point sample). Areas: cell areas on the sphere of equal area.")


def common_notes(meta: dict) -> list[str]:
    return [
        GRID_NOTE,
        "Study area (amendment A1): the case's 1,539 land cells of 0.25 degree in Indonesia, 95-119 E (this includes 26 cells "
        "of West Nusa Tenggara and 4 of West Sulawesi, reported as their own island group). Within them, land is what the "
        "forest-estate map draws: its six function classes, water bodies and 'undefined'. Marine conservation areas and "
        "undrawn cells (sea, Malaysia) are not land; detections falling there are counted under 'counts' and left out.",
        "Land classes (D-F7, no permit files), assigned in this order: 1 large-plantation-pattern oil palm, 2 small-farm-"
        "pattern oil palm, 3 customary forest, 4 conservation and protection forest, 5 production forest (permanent, limited "
        "and convertible), 6 other-use land and all else (other-use land, water bodies, 'undefined'). Oil palm describes "
        "what the land looks like, not who holds it.",
        "Oil palm combines the two maps the spec names: a cell is oil palm if either the 2019 map (Descals et al. 2021) or "
        "the 2016-2021 extent (Descals et al. 2024) shows oil palm as its most common 10 m class; its pattern (large-"
        "plantation or small-farm) comes from the 2019 map where that map shows oil palm, otherwise from the 2016-2021 "
        "extent. The maps are of 2019 and 2016-2021, so land planted after a fire counts as oil palm in earlier years too; "
        "the boundaries are static for every year, like the forest estate of June 2026.",
        "Outline pixels: the customary-forest and peat-unit images draw a black outline around a grey fill; outline pixels "
        "are counted as part of the area they outline. This widens each area by up to one cell (about 93 m) at its edge. "
        "The forest-estate and moratorium images have no outlines.",
        "Years are calendar years. '2026_to_date': detections 1 January to " + meta["as_of"] + " (the page's season record, "
        "the case's near-real-time feed); MCD64A1 January to August 2026 (its latest month). '2012_2026_pooled' adds the "
        "years (detections from 2012-01-20, the record's start). Sentinel-2 burned area: 2019 and 2023 only, both from "
        "Gaveau, Descals and Salim 2026 (one method for both years; the 2021 map of 2019 is not used here).",
        "MCD64A1: a 500 m pixel counts as burned in a year if any month gives it a burn date; its area counts once per year. "
        "Pooled burned area adds the years. Unmapped pixels (-1) count as not burned.",
        "Shares: a class's share of the fire measure over the scope; land share: its share of the scope's land; ratio = "
        "share / land share (above 1: more fire than its share of land). 95% intervals: percentile bootstrap, 2,000 "
        "resamples of the scope's 0.25-degree cells with replacement (seed 20261022), shares and ratios recomputed each time. "
        "The cells are the case's own spatial unit; fires that span several cells make these intervals somewhat narrow.",
        "Provinces are the case's (geoBoundaries ADM1 at each cell's centre). Islands: Sumatra includes the Riau Islands "
        "and Bangka-Belitung; Java includes Banten and Yogyakarta.",
        "Measurements, not pass/fail: status 'measured', no pass mark. Publication: totals by island and province only, "
        "never per permit or per village; nothing is published before BPGMN has replied (D-F13).",
        "Wording (D-F13): 'Satellites show where land burned, not who lit the fire'; 'inside the boundary of ...'; 'state "
        "forest with no permit on the maps we could use' does NOT apply here (no permit maps: production forest here may "
        "hold permits); 'large-plantation-pattern oil palm'. Never 'company fires', 'farmer fires', 'culprit', 'illegal', "
        "'arson', 'burned by'.",
    ]


def headline(t1: dict) -> dict:
    sa = t1["study_area"]["2012_2026_pooled"]
    return {"scope": "study area", "period": "2012_2026_pooled",
            "detection_share": {k: v["share"] for k, v in sa["detections"]["by"].items()},
            "mcd64a1_burned_area_share": {k: v["share"] for k, v in sa["mcd64a1_ha"]["by"].items()},
            "land_share": {k: v["land_share"] for k, v in sa["detections"]["by"].items()},
            "detection_ratio": {k: v["ratio"] for k, v in sa["detections"]["by"].items()}}


def expectations_tn1(t1: dict) -> list[str]:
    sa = t1["study_area"]
    op = CKEY[1]
    rows = []
    for per in ("2015", "2019", "2023", "2026_to_date", "2012_2026_pooled"):
        d, m = sa[per]["detections"]["by"][op], sa[per]["mcd64a1_ha"]["by"][op]
        s2 = sa[per].get("s2_ha", {}).get("by", {}).get(op)
        rows.append(f"{per}: detections {d['share']} (ratio {d['ratio']} {d['ratio_ci']}), MCD64A1 {m['share']} (ratio "
                    f"{m['ratio']} {m['ratio_ci']})" + (f", Sentinel-2 {s2['share']} (ratio {s2['ratio']} {s2['ratio_ci']})" if s2 else ""))
    sf = CKEY[2]
    sfr = [f"{per}: detections ratio {sa[per]['detections']['by'][sf]['ratio']} {sa[per]['detections']['by'][sf]['ratio_ci']}"
           for per in ("2015", "2019", "2023", "2026_to_date", "2012_2026_pooled")]
    return [
        "Expected beforehand: 'permits hold under half of burned area'. Not measurable without the permit files (TN-1p). "
        "Large-plantation-pattern oil palm is a land-cover proxy, not a permit: its shares and ratios are " + "; ".join(rows) + ".",
        "Expected beforehand: 'ratios above 1 for oil palm and pulpwood, below 1 for logging'. Oil palm, large-plantation "
        "pattern: see above. Small-farm pattern: " + "; ".join(sfr) + ". Pulpwood and logging permits: not measurable "
        "without the permit files; production forest here mixes land with and without permits.",
        "Expected beforehand: 'the in-permit share falls after 2015'. Not measurable without the permit files. The large-"
        "plantation-pattern oil-palm detection share by year is in the line above.",
    ]


def expectations_tn2(t2: dict) -> list[str]:
    out = []
    for m, tab in t2.items():
        sa = tab["study_area"]
        det = {per: sa[per]["detections"]["by"]["peat"]["share"] for per in ("2015", "2019", "2023", "2026_to_date")}
        mcd = {per: sa[per]["mcd64a1_ha"]["by"]["peat"]["share"] for per in ("2015", "2019", "2023", "2026_to_date")}
        s2 = {per: sa[per]["s2_ha"]["by"]["peat"]["share"] for per in ("2019", "2023")}
        out.append(f"{m}: peat holds {sa['2012_2026_pooled']['detections']['by']['peat']['land_share']} of the land; share of "
                   f"detections on peat {det}; of MCD64A1 burned area {mcd}; of Sentinel-2 burned area {s2}.")
    return ["Expected beforehand: about 50-60% of detections on peat in big years; 16-40% of burned area, depending on the "
            "map. Measured:"] + out


def write_all(st, meta, t1, ovl_peat, ovl_prim, fn_tab, op_agree, t2, t2x, t3_band, t3_out, t3_plus, t3_minus, grp_cp, grp_pr,
              sens, land_near, events, counts, base_rep, patch_rep, khg_note) -> None:
    now = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    ins = inputs(meta)
    other = sum(r["other_colour_px"] for r in base_rep)
    stray = {"hutan_adat_50k_092025": sum(r["stray_px"]["hutan_adat_50k_092025"] for r in base_rep),
             "pippib_2026_i_250k": sum(r["stray_px"]["pippib"] for r in base_rep),
             "khg_ar_250k": sum(r["stray_px"]["khg_ar_250k"] for r in patch_rep),
             "khg_ar_50k": sum(r["stray_px"]["khg_ar_50k"] for r in patch_rep)}
    study_area = {"cells": len(st), "provinces": sorted(st["adm1_name"].unique().tolist()),
                  "islands": {k: sorted(st.loc[st["island"] == k, "adm1_name"].unique().tolist()) for k in st["island"].unique()},
                  "land_ha": t1["study_area"]["land_ha"]}
    common = {"status": "measured", "ci": None, "pass_mark": None,
              "pass_mark_note": "Measurement, not pass/fail (spec section 'Measurements'); expectations compared in notes.",
              "computed_utc": now, "as_of": meta["as_of"], "grid": GRID_NOTE, "study_area": study_area,
              "periods": {k: v for k, v in {"2015": "calendar 2015", "2019": "calendar 2019", "2023": "calendar 2023",
                                             "2026_to_date": f"detections 2026-01-01 to {meta['as_of']}; MCD64A1 Jan-Aug 2026",
                                             "2012_2026_pooled": f"detections {meta['first_day']} to {meta['as_of']}; MCD64A1 2012-01 to 2026-08"}.items()},
              "bootstrap": {"blocks": "the case's 0.25-degree study cells, resampled within each scope", "resamples": B,
                            "seed": SEED, "interval": "percentile 2.5-97.5"},
              "classes": {CKEY[k]: v for k, v in CLASSES.items()}, "detection_counts": counts,
              "map_reading": {"cells_with_a_colour_outside_the_legend": other, "outline_layer_stray_pixels": stray},
              "inputs": ins}
    tn1 = {"id": "TN-1", "title": "Fire by land type, without permit files", **common,
           "value": headline(t1),
           "results": t1,
           "overlays": {"note": "D-F7 also names the 2026-I moratorium map; its two areas overlap the classes, so they are "
                                "reported on their own, not as classes.",
                        "moratorium_peat": ovl_peat, "moratorium_primary_forest": ovl_prim},
           "forest_estate_function_as_drawn": {"note": "By the forest-estate map alone (before oil palm and customary forest "
                                                       "are taken out), study area only.", "results": fn_tab},
           "oil_palm_maps_agreement_ha": op_agree,
           "notes": common_notes(meta) + expectations_tn1(t1)}
    tn2 = {"id": "TN-2", "title": "Peat against mineral soil, three peat maps side by side", **common,
           "value": {m: {"detections_on_peat_pooled": tab["study_area"]["2012_2026_pooled"]["detections"]["by"]["peat"]["share"],
                         "land_on_peat": tab["study_area"]["2012_2026_pooled"]["detections"]["by"]["peat"]["land_share"]}
                     for m, tab in t2.items()},
           "khg_layers": khg_note,
           "maps": {"official_peat_units_KHG": "the ministry's national peat hydrological units (KHG, 1:250,000, layer "
                                               "khg_ar_250k), from its map images; units include mineral soil between and "
                                               "around the peat domes",
                    "gfw_peat_composite": "the open, soil-based map: Global Forest Watch peatland extent (for Indonesia, "
                                          "Miettinen et al. 2016 combined with Gumbricht et al. 2017), CC BY 4.0",
                    "peatgrids": "PEATGRIDS (Widyastuti et al. 2025, digital soil mapping), the case's own peat map, reported "
                                 "beside for continuity"},
           "results": t2, "by_class": t2x,
           "notes": common_notes(meta) + [
               "Which official layer: the peat-unit layer first fetched for the case (khg_ar_50k) is a partial 1:50,000 "
               "remapping. The service's capabilities give it an extent of 95.97-117.01 E, 2.72 S-4.36 N only, 76 of its 96 "
               "land tiles came back blank, and test requests drew nothing over Jambi, South Sumatra and Central and South "
               "Kalimantan. The ministry's national map of the same units, khg_ar_250k (1:250,000; extent 95.41-140.97 E, "
               "8.29 S-4.89 N; same style), was fetched as map images on the same grid (pipeline/land_fetch_khg.py) and is "
               "the one used. 'khg_layers' gives both layers' areas in the study area. Decided before any TN-2 share was "
               "computed.",
               "Which open map: the spec asks for 'an open soil-based map' beside the official units. D-F5 says each check "
               "uses the peat map its research named; the tenure research named the GFW composite (and the CIFOR map) as the "
               "open peat maps, so the GFW composite is the open map here. PEATGRIDS, the case's own peat map, is reported "
               "beside it. Both choices were made before anything was computed.",
               "PEATGRIDS: a cell is peat where PEATGRIDS gives a thickness above 0.05 (the case's rule). PEATGRIDS leaves "
               "cells outside its mapped peat empty and every value inside it is at least 51, so the rule amounts to "
               "'inside PEATGRIDS' mapped peat'. Its values (51 to 753 in the study box) read as centimetres, although its "
               "metadata says metres.",
               "GFW composite: a grid cell is peat where at least half of its 0.00025-degree pixels are peat."]
               + expectations_tn2(t2)}
    tn3 = {"id": "TN-3", "title": "Edges and fire events", **common,
           "value": {"detections_outside_forest_estate_pooled": t3_out["study_area"]["2012_2026_pooled"]["detections"]["by"],
                     "note": "share of detections outside the forest estate that lie 0-1 km, 1-5 km and beyond 5 km from its edge"},
           "forest_estate_bands": t3_band, "outside_forest_estate_bands": t3_out,
           "edge_sensitivity": {"edges_moved_out_375m": t3_plus, "edges_moved_in_375m": t3_minus, "changes": sens,
                                "class_land_within_375m_of_another_class": land_near},
           "outside_by_kind_of_forest_estate": {"distance_to_conservation_or_protection_forest": grp_cp,
                                                "distance_to_production_forest": grp_pr},
           "permit_edges": {"status": "not_run", "reason": "The permit files have not arrived (TN-1p); the public map service "
                                                           "draws permits as outlines only, so their areas and edges cannot be "
                                                           "read from it."},
           "fire_events": events,
           "notes": common_notes(meta) + [
               "Forest estate: conservation, protection, permanent production, limited production and convertible "
               "production forest as drawn on the June 2026 map. Its edge is where it meets land outside it (other-use land, "
               "water bodies, 'undefined'); the coast is not an edge. Distances run from each grid cell's centre to the "
               "nearest forest-estate cell (exact Euclidean distance on the grid, metres, with a 64-cell halo from the "
               "neighbouring tiles so edges across tile borders count). Bands: (0, 1 km], (1, 5 km], beyond 5 km.",
               "Edge sensitivity: 'moved out 375 m' adds every outside cell within 375 m to the forest estate and measures "
               "outside distances from the moved edge (distance minus 375 m); 'moved in 375 m' removes every forest-estate "
               "cell within 375 m of outside land and recomputes the distances. 'changes' counts the detections whose "
               "inside/outside status, or band, differs from the map as drawn. 'within_375m_of_another_class' counts the "
               "detections lying within 375 m of a cell of another D-F7 class: these change class if that edge moves 375 m "
               "towards them.",
               "Distances to conservation-or-protection forest and to production forest are reported for detections outside "
               "the forest estate (an addition to the spec's 'forest-estate edges', not a replacement).",
               "Fire events: single linkage, two detections join one event if they lie within 750 m of each other and their "
               "UTC acquisition dates are the same or one day apart; events are linked across the whole record, then given "
               "the year of their first detection. 'First seen in': the land class under the event's earliest detection "
               "(earliest date and time; several detections at that same overpass share the event equally). The matrix "
               "gives, for events first seen in each class, the share of their detections that fall in each class. "
               "This is where satellites first saw the fire, never who lit it: report as 'first seen in', never 'lit by'.",
               "The detections are those of the study area on mapped land; events are cut at the study area's edge."]}
    tn1p = {"id": "TN-1p", "title": "TN-1 with permit classes", "status": "not_run", "value": None, "ci": None, "pass_mark": None,
            "inputs": [], "computed_utc": now,
            "notes": ["Not run: the permit files (plantation-forest, natural-forest and social-forestry permits) have not "
                      "arrived from a university partner. The ministry's public map service draws permits as outlines only and "
                      "ignores other styles, so permit areas cannot be read from its images (D-F7). TN-1 is therefore measured "
                      "without permit classes; its production forest mixes land with and without permits.",
                      "The permit-edge part of TN-3 is not run for the same reason."]}
    for name, obj in (("TN-1", tn1), ("TN-2", tn2), ("TN-3", tn3), ("TN-1p", tn1p)):
        (OUT / f"{name}.json").write_text(json.dumps(obj, indent=1, ensure_ascii=False))
        log(f"wrote {OUT / f'{name}.json'} ({(OUT / f'{name}.json').stat().st_size / 1e3:.0f} kB)")


if __name__ == "__main__":
    globals()[sys.argv[1]]()
