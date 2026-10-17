"""Fetches for the October 2026 revamp (spec/revamp-2026-10.md), run on the research VM. One step at a time:

  bm         NASA Black Marble yearly composites: VJ146A4 2025 (the light layer, D-R1), VNP46A4 2025 (its cross-check) and
             VNP46A4 2014 (for the sky model, D-R6). AllAngle snow-free radiance and its count of clear observations,
             mosaicked over Indonesia with a 3° margin, because lights beyond the border light Indonesia's sky.
  buildings  Google Open Buildings v3 (D-R2): buildings detected with confidence 0.75 or more, counted per 15-arc-second
             cell of the case's grid. The S2 level-4 files are streamed one at a time and deleted once counted.
  ghs        GHS-POP 2025 (R2023A, 3 arc-seconds, D-R2's second estimate), summed into the case's 15-arc-second cells.
  flares     the World Bank's flare sites 2012–2025 (D-R3), Indonesia's rows.
  atlas      the 2014 world atlas of artificial sky brightness (Falchi et al. 2016, CC BY-NC 4.0), cut to the margin region.
  nyepi      Black Marble daily tiles (D-R8) for each Nyepi and the nights 2 to 7 days either side, from every satellite
             flying that year, cut to East Java's east end, Bali and Lombok. The tiles are deleted once cut.
  elevation  NOAA's ETOPO 2022 surface elevation (30 arc-seconds, public domain) for the sky model's c·elevation term
             (D-R6), on the atlas's own grid. Run after atlas. The global file is deleted once cut.
  months     NOAA-20's monthly composites (VJ146A3) from January 2018: each cell's count of clear observations, averaged
             over 2-arc-minute squares, for the best months to visit a dark sky (D-R7). Only the tiles with people
             (GHS-POP) in the grid; run after ghs. Each tile is deleted once read.
  seas       the IHO sea areas (Marine Regions, version 3) and Indonesia's exclusive economic zone (Marine Regions,
             World EEZ), both CC BY 4.0, to name where the light at sea is (D-R9).
  hrsl       Meta and CIESIN's High Resolution Settlement Layer for Indonesia, 2020 (1 arc-second, CC BY 4.0, D-R2's
             third estimate), summed into the case's 15-arc-second cells.

Outputs go to data/revamp/; raw downloads to data/raw/revamp/. A step keeps what it already made, so it can be rerun.
From the case folder:

    uv run --with s2sphere --with openpyxl python pipeline/revamp_fetch.py bm flares atlas ghs nyepi buildings
"""
from __future__ import annotations

import datetime as dt
import json
import os
import sys
import zipfile
from pathlib import Path

import numpy as np
import requests

import config
import ingest

REV = config.DATA_DIR / "revamp"
RAW = config.DATA_DIR / "raw" / "revamp"
RES = 1 / 240                                                          # 15 arc-seconds, the case's grid
GRID = config.BBOX                                                     # (94.5, -11.5, 141.5, 6.5): the case's grid
MARGIN = (91.5, -14.5, 144.5, 9.5)                                     # the grid with a 3° margin, for the sky model
PRODUCTS = (("VJ146A4", 2025), ("VNP46A4", 2025), ("VNP46A4", 2014))
BM_LAYERS = {"radiance": "AllAngle_Composite_Snow_Free", "nobs": "AllAngle_Composite_Snow_Free_Num"}
OB_LIST = "https://storage.googleapis.com/storage/v1/b/open-buildings-data/o"
OB_PREFIX = "v3/polygons_s2_level_4_gzip/"
OB_URL = "https://storage.googleapis.com/open-buildings-data/" + OB_PREFIX + "{token}_buildings.csv.gz"
OB_MIN_CONF = 0.75
GHS_URL = ("https://jeodpp.jrc.ec.europa.eu/ftp/jrc-opendata/GHSL/GHS_POP_GLOBE_R2023A/GHS_POP_E2025_GLOBE_R2023A_4326_3ss/"
           "V1-0/tiles/GHS_POP_E2025_GLOBE_R2023A_4326_3ss_V1_0_{tile}.zip")
# GHSL's 10° tiles start half a pixel west and north of whole degrees (R9_C30 spans 109.992°E–119.992°E, 9.0996°N to
# 0.9004°S, read from its header on 17 October 2026); rows R9–R11 and columns C28–C33 cover the grid
GHS_TILES = [f"R{r}_C{c}" for r in range(9, 12) for c in range(28, 34)]
FLARES_URL = ("https://thedocs.worldbank.org/en/doc/b34e0c054bb3fe3695e70154c28eef3f-0400072026/related/"
              "Flare-Volume-Estimates-by-individual-Flare-Location-2012-2025.xlsx")
ATLAS = config.DATA_DIR / "raw" / "falchi" / "World_Atlas_2015.tif"
HRSL_URL = ("https://data.humdata.org/dataset/0474df44-62b5-4a4c-a4fd-fd733979e2cc/resource/"
            "2b5f1310-ef98-44cb-b8b6-0d314add751c/download/idn_general_2020_geotiff.zip")
ETOPO_URL = ("https://www.ngdc.noaa.gov/thredds/fileServer/global/ETOPO2022/30s/30s_surface_elev_netcdf/"
             "ETOPO_2022_v1_30s_N90W180_surface.nc")
MR_WFS = ("https://geo.vliz.be/geoserver/MarineRegions/wfs?service=WFS&version=1.0.0&request=GetFeature"
          "&outputFormat=application/json&typeName=MarineRegions:")
SEAS = {"iho_seas.json": MR_WFS + "iho&bbox=" + ",".join(str(v) for v in MARGIN),
        "eez_indonesia.json": MR_WFS + "eez&CQL_FILTER=territory1=%27Indonesia%27"}
# Nyepi, Bali's day of silence (from 6 a.m. to 6 a.m.); the satellites pass at about 1:30 a.m. Bali time, which is
# still the Nyepi night, and that pass is in the file stamped with Nyepi's date
NYEPI = {2012: "03-23", 2013: "03-12", 2014: "03-31", 2015: "03-21", 2016: "03-09", 2017: "03-28", 2018: "03-17",
         2019: "03-07", 2020: "03-25", 2021: "03-14", 2022: "03-03", 2023: "03-22", 2024: "03-11", 2025: "03-29",
         2026: "03-19"}
DAILY = {"VNP46A2": 2012, "VJ146A2": 2018, "VJ246A2": 2023}            # each satellite's first Nyepi
NYEPI_OFFSETS = (-7, -6, -5, -4, -3, -2, 0, 2, 3, 4, 5, 6, 7)          # D-R8: references 2 to 7 days either side
NYEPI_BOX = (113.4, 116.9, -9.1, -7.6)                                 # west, east, south, north: Situbondo to Lombok
NYEPI_FIELDS = ("DNB_BRDF-Corrected_NTL", "Mandatory_Quality_Flag", "QF_Cloud_Mask")


def headers() -> dict[str, str]:
    # the Earthdata token works for the daily products, where a LAADS app key is bounced to a login page
    return {"Authorization": f"Bearer {os.environ.get('EARTHDATA_TOKEN') or os.environ['LAADS_APP_KEY']}"}


def shape(bbox):
    w, s, e, n = bbox
    return int(round((n - s) / RES)), int(round((e - w) / RES))


def transform_of(bbox):
    from rasterio.transform import from_origin
    return from_origin(bbox[0], bbox[3], RES, RES)


def write(arr, bbox, out: Path, dtype: str, nodata=None):
    import rasterio
    out.parent.mkdir(parents=True, exist_ok=True)
    prof = dict(driver="GTiff", height=arr.shape[0], width=arr.shape[1], count=1, dtype=dtype, crs="EPSG:4326",
                transform=transform_of(bbox), nodata=nodata, tiled=True, compress="deflate",
                predictor=3 if dtype.startswith("float") else 2)
    with rasterio.open(out, "w", **prof) as dst:
        dst.write(arr.astype(dtype), 1)
    print(f"[revamp] wrote {out.relative_to(config.CASE_DIR)} {arr.shape} {dtype}", flush=True)


def fetch(url: str, dest: Path, hdrs=None, tries: int = 4) -> Path | None:
    """Streams url to dest; None when the server has no such file."""
    dest.parent.mkdir(parents=True, exist_ok=True)
    for k in range(tries):
        try:
            with requests.get(url, headers=hdrs or {}, stream=True, timeout=(15, 600)) as r:
                if r.status_code == 404:
                    return None
                r.raise_for_status()
                part = dest.with_suffix(dest.suffix + ".part")
                with open(part, "wb") as f:
                    for chunk in r.iter_content(1 << 22):
                        f.write(chunk)
                part.rename(dest)
                return dest
        except requests.RequestException as err:
            if k == tries - 1:
                raise
            print(f"[revamp]   retry {dest.name}: {err}", flush=True)
    return None


def mosaic(files: dict, field: str, bbox) -> np.ndarray:
    """Tiles straight into the region's array (float32), so the full tile grid is never held in memory."""
    w, s, e, n = bbox
    rows, cols = shape(bbox)
    out = np.full((rows, cols), np.nan, dtype="float32")
    for tile, path in files.items():
        arr, scale, offset, fill = ingest.read_layer(path, field)
        arr = arr.astype("float32")
        if fill is not None:
            arr[arr == fill] = np.nan
        arr = arr * scale + offset
        tw, tn = -180.0 + int(tile[1:3]) * 10.0, 90.0 - int(tile[4:6]) * 10.0
        c0, r0 = int(round((tw - w) / RES)), int(round((n - tn) / RES))   # the tile's corner in the region's cells
        rs, cs = max(0, r0), max(0, c0)
        re_, ce = min(rows, r0 + ingest.TILE_SIZE), min(cols, c0 + ingest.TILE_SIZE)
        if rs < re_ and cs < ce:
            out[rs:re_, cs:ce] = arr[rs - r0:re_ - r0, cs - c0:ce - c0]
    return out


def step_bm():
    for product, year in PRODUCTS:
        outs = {k: REV / f"bm_{product}_{year}_{k}.tif" for k in BM_LAYERS}
        if all(p.exists() for p in outs.values()):
            print(f"[revamp] {product} {year}: kept")
            continue
        files = ingest.download(f"{year}-01", product, config.TILES, RAW / "bm_yearly")
        print(f"[revamp] {product} {year}: {len(files)} of {len(config.TILES)} tiles", flush=True)
        for key, field in BM_LAYERS.items():
            arr = mosaic(files, field, MARGIN)
            if key == "radiance":
                write(arr, MARGIN, outs[key], "float32", float("nan"))
            else:
                write(np.nan_to_num(arr, nan=0), MARGIN, outs[key], "uint16")


def s2_tokens(bbox) -> list[str]:
    import s2sphere
    rect = s2sphere.LatLngRect(s2sphere.LatLng.from_degrees(bbox[1], bbox[0]), s2sphere.LatLng.from_degrees(bbox[3], bbox[2]))
    cov = s2sphere.RegionCoverer()
    cov.min_level = cov.max_level = 4
    cov.max_cells = 1000
    return sorted(c.to_token() for c in cov.get_covering(rect))


def ob_listing() -> dict[str, int]:
    params = {"prefix": OB_PREFIX, "fields": "items(name,size),nextPageToken", "maxResults": 1000}
    sizes: dict[str, int] = {}
    while True:
        d = requests.get(OB_LIST, params=params, timeout=60).json()
        for it in d.get("items", []):
            sizes[it["name"].rsplit("/", 1)[-1].split("_")[0]] = int(it["size"])
        if not d.get("nextPageToken"):
            return sizes
        params["pageToken"] = d["nextPageToken"]


def step_buildings():
    import pyarrow as pa
    import pyarrow.csv as pacsv
    out = REV / "buildings_15s.tif"
    if out.exists():
        print("[revamp] buildings: kept")
        return
    log_path = REV / "buildings_log.json"
    log = json.loads(log_path.read_text()) if log_path.exists() else {"tokens": {}}
    rows, cols = shape(GRID)
    w, s, e, n = GRID
    part = REV / "buildings_15s.partial.npy"
    counts = np.load(part) if part.exists() else np.zeros((rows, cols), dtype="uint32")
    sizes = ob_listing()
    cover = s2_tokens(GRID)
    tokens = [t for t in cover if t in sizes]
    log["no_file"] = [t for t in cover if t not in sizes]                # cells with no buildings at all: open sea
    print(f"[revamp] buildings: {len(cover)} S2 level-4 cells cover the grid, {len(tokens)} have a file "
          f"({sum(sizes[t] for t in tokens) / 1e9:.1f} GB); {len(log['tokens'])} already counted", flush=True)
    cols3 = ["latitude", "longitude", "confidence"]
    for tok in tokens:
        if tok in log["tokens"]:
            continue
        gz = fetch(OB_URL.format(token=tok), RAW / "open_buildings" / f"{tok}_buildings.csv.gz")
        reader = pacsv.open_csv(str(gz), read_options=pacsv.ReadOptions(block_size=1 << 26),
                                convert_options=pacsv.ConvertOptions(include_columns=cols3,
                                                                      column_types={c: pa.float64() for c in cols3}))
        n_all = n_conf = n_kept = 0
        for batch in reader:
            lat = batch.column("latitude").to_numpy(zero_copy_only=False)
            lon = batch.column("longitude").to_numpy(zero_copy_only=False)
            conf = batch.column("confidence").to_numpy(zero_copy_only=False)
            n_all += len(lat)
            keep = conf >= OB_MIN_CONF
            n_conf += int(keep.sum())
            rr = np.floor((n - lat[keep]) / RES).astype(np.int64)
            cc = np.floor((lon[keep] - w) / RES).astype(np.int64)
            ok = (rr >= 0) & (rr < rows) & (cc >= 0) & (cc < cols)
            idx, k = np.unique(rr[ok] * cols + cc[ok], return_counts=True)
            counts.ravel()[idx] += k.astype("uint32")
            n_kept += int(ok.sum())
        log["tokens"][tok] = {"mb": round(gz.stat().st_size / 1e6, 1), "buildings": n_all,
                              "confidence_ok": n_conf, "in_grid": n_kept}
        gz.unlink()
        np.save(part, counts)
        log_path.write_text(json.dumps(log, indent=1))
        print(f"[revamp] buildings {tok}: {n_all:,} detected, {n_conf:,} at confidence {OB_MIN_CONF}+, "
              f"{n_kept:,} of those in the grid", flush=True)
    write(counts, GRID, out, "uint32")
    log["in_grid_total"] = int(counts.sum())
    log_path.write_text(json.dumps(log, indent=1))
    part.unlink(missing_ok=True)


def add_ghs_tile(pop: np.ndarray, tif: Path, strip: int = 600, per_degree: int = 1200) -> float:
    """Adds a fine tile's people (pixels of 1/per_degree of a degree: 1200 for GHSL's 3 arc-seconds, 3600 for HRSL's 1)
    into the 15-arc-second grid, exactly: when the pixels sit half a pixel off the grid's lines, as GHSL's do, each
    pixel is cut into quarters, and each quarter lies wholly inside one grid cell."""
    import rasterio
    from rasterio.windows import Window
    rows, cols = pop.shape
    w, s, e, n = GRID
    U = 2 * per_degree                                                 # positions in half pixels
    step = U // 240                                                    # half pixels in one grid cell
    with rasterio.open(tif) as src:
        t = src.transform
        assert abs(t.a * per_degree - 1) < 1e-6 and abs(t.e * per_degree + 1) < 1e-6, t
        ux, uy = (t.c - w) * U, (n - t.f) * U
        assert abs(ux - round(ux)) < 0.01 and abs(uy - round(uy)) < 0.01, (ux, uy)
        ux, uy = int(round(ux)), int(round(uy))
        jj = np.arange(src.width)
        cH = [(ux + 2 * jj + h) // step for h in (0, 1)]              # grid column of each half of each pixel column
        inside = (cH[1] >= 0) & (cH[0] < cols)
        if not inside.any():
            return 0.0
        j0, j1 = int(np.flatnonzero(inside)[0]), int(np.flatnonzero(inside)[-1]) + 1
        k0, k1 = max(0, int(cH[0][j0])), min(cols, int(cH[1][j1 - 1]) + 1)
        total = 0.0
        for i0 in range(0, src.height, strip):
            ii = np.arange(i0, min(src.height, i0 + strip))
            rH = [(uy + 2 * ii + h) // step for h in (0, 1)]
            rin = (rH[1] >= 0) & (rH[0] < rows)
            if not rin.any():
                continue
            a0, a1 = int(np.flatnonzero(rin)[0]), int(np.flatnonzero(rin)[-1]) + 1
            r0, r1 = max(0, int(rH[0][a0])), min(rows, int(rH[1][a1 - 1]) + 1)
            A = src.read(1, window=Window(j0, i0 + a0, j1 - j0, a1 - a0)).astype("float64")
            A[~np.isfinite(A) | (A < 0)] = 0                           # GHSL marks no data with negative values
            acc = np.zeros((r1 - r0) * (k1 - k0))
            for rh in (0, 1):
                rr = rH[rh][a0:a1] - r0
                rv = (rr >= 0) & (rr < r1 - r0)
                for ch in (0, 1):
                    cc = cH[ch][j0:j1] - k0
                    cv = (cc >= 0) & (cc < k1 - k0)
                    idx = (rr[rv][:, None] * (k1 - k0) + cc[cv][None, :]).ravel()
                    acc += np.bincount(idx, weights=A[np.ix_(rv, cv)].ravel() * 0.25, minlength=acc.size)
            pop[r0:r1, k0:k1] += acc.reshape(r1 - r0, k1 - k0)
            total += float(acc.sum())
    return total


def step_ghs():
    out = REV / "ghs_pop_2025_15s.tif"
    if out.exists():
        print("[revamp] ghs: kept")
        return
    pop = np.zeros(shape(GRID), dtype="float64")
    got = []
    for tile in GHS_TILES:
        z = fetch(GHS_URL.format(tile=tile), RAW / "ghs" / f"{tile}.zip")
        if z is None:
            print(f"[revamp] ghs {tile}: no tile (open sea)")
            continue
        with zipfile.ZipFile(z) as zf:
            name = next(m for m in zf.namelist() if m.endswith(".tif"))
            tif = Path(zf.extract(name, z.parent))
        people = add_ghs_tile(pop, tif)
        tif.unlink()
        got.append({"tile": tile, "zip_mb": round(z.stat().st_size / 1e6, 1), "people_in_grid": round(people)})
        print(f"[revamp] ghs {tile}: {people:,.0f} people in the grid", flush=True)
    write(pop.astype("float32"), GRID, out, "float32")
    (REV / "ghs_log.json").write_text(json.dumps({"tiles": got, "in_grid_total": float(pop.sum())}, indent=1))


def step_flares():
    import pandas as pd
    out = REV / "flares_worldbank_idn.csv"
    if out.exists():
        print("[revamp] flares: kept")
        return
    x = RAW / "flares_worldbank_2012_2025.xlsx"
    if not x.exists():
        fetch(FLARES_URL, x)
    df = pd.read_excel(x, sheet_name="Dashboard_file")                 # one row per flare site and year
    idn = df[df["Country"].astype(str).str.strip().str.lower() == "indonesia"]
    idn.to_csv(out, index=False)
    sites = idn.groupby("id").agg(lat=("lat", "first"), lon=("lon", "first"), location=("Location", "first"),
                                  first_year=("Year", "min"), last_year=("Year", "max"), years=("Year", "nunique"),
                                  bcm_total=("BCM", "sum"))
    sites.to_csv(REV / "flares_worldbank_idn_sites.csv")
    print(f"[revamp] flares: {len(idn)} Indonesian site-years, {len(sites)} sites "
          f"({(sites['location'] == 'OFFSHORE').sum()} offshore)", flush=True)


def step_atlas():
    import rasterio
    from rasterio.windows import from_bounds
    out = REV / "atlas_2014_region.tif"
    if out.exists():
        print("[revamp] atlas: kept")
        return
    with rasterio.open(ATLAS) as src:
        win = from_bounds(*MARGIN, src.transform).round_offsets().round_lengths()
        a = src.read(1, window=win)
        prof = dict(driver="GTiff", height=a.shape[0], width=a.shape[1], count=1, dtype=a.dtype, crs=src.crs,
                    transform=src.window_transform(win), nodata=src.nodata, tiled=True, compress="deflate",
                    predictor=3 if a.dtype.kind == "f" else 2)
        with rasterio.open(out, "w", **prof) as dst:
            dst.write(a, 1)
        print(f"[revamp] atlas: {a.shape} cut from {src.width}x{src.height}, cell {src.res}, crs {src.crs}, "
              f"nodata {src.nodata}; artificial brightness in mcd/m², max {float(np.nanmax(a)):.3f}", flush=True)


def step_elevation():
    """ETOPO's heights are given at points; each atlas cell takes the bilinear value at its centre, which is the mean
    of the four points around it when the two grids sit half a cell apart."""
    import h5py
    import rasterio
    out = REV / "elevation_30s.tif"
    if out.exists():
        print("[revamp] elevation: kept")
        return
    nc = RAW / "etopo_2022_30s_surface.nc"
    if not nc.exists():
        fetch(ETOPO_URL, nc)
    with rasterio.open(REV / "atlas_2014_region.tif") as ref:
        prof, t, (rows, cols) = ref.profile, ref.transform, ref.shape
    xs = t.c + (np.arange(cols) + 0.5) * t.a
    ys = t.f + (np.arange(rows) + 0.5) * t.e
    with h5py.File(nc, "r") as f:
        latk = "lat" if "lat" in f else "latitude"
        lonk = "lon" if "lon" in f else "longitude"
        lat, lon = f[latk][:].astype("float64"), f[lonk][:].astype("float64")
        fy, fx = (ys - lat[0]) / (lat[1] - lat[0]), (xs - lon[0]) / (lon[1] - lon[0])
        y0, x0 = np.floor(fy).astype(np.int64), np.floor(fx).astype(np.int64)
        wy, wx = (fy - y0).astype("float32"), (fx - x0).astype("float32")
        ya, xa = int(y0.min()), int(x0.min())
        z = f["z"][ya:int(y0.max()) + 2, xa:int(x0.max()) + 2].astype("float32")
    y0, x0 = y0 - ya, x0 - xa
    top = (1 - wx)[None, :] * z[np.ix_(y0, x0)] + wx[None, :] * z[np.ix_(y0, x0 + 1)]
    bot = (1 - wx)[None, :] * z[np.ix_(y0 + 1, x0)] + wx[None, :] * z[np.ix_(y0 + 1, x0 + 1)]
    elev = (1 - wy)[:, None] * top + wy[:, None] * bot
    prof.update(dtype="float32", nodata=None, predictor=3, compress="deflate", tiled=True)
    with rasterio.open(out, "w", **prof) as dst:
        dst.write(elev.astype("float32"), 1)
    print(f"[revamp] elevation: {elev.shape}, point spacing {lat[1] - lat[0]:.6f}°, offsets "
          f"{float(wy.mean()):.2f}/{float(wx.mean()):.2f} of a step, highest {float(elev.max()):.0f} m", flush=True)
    nc.unlink()


def step_months():
    import calendar
    import rasterio
    out = REV / "nobs_monthly_2min.npz"
    part = REV / "nobs_monthly_2min.partial.npz"
    agg = 8                                                            # 8 x 15" = 2'
    rows, cols = (s // agg for s in shape(GRID))
    w, s, e, n = GRID
    with rasterio.open(REV / "ghs_pop_2025_15s.tif") as src:
        ghs = src.read(1)
    tiles = []
    for t in config.TILES:
        tw, tn = -180.0 + int(t[1:3]) * 10.0, 90.0 - int(t[4:6]) * 10.0
        r0, r1 = max(0, round((n - tn) / RES)), min(ghs.shape[0], round((n - tn + 10) / RES))
        c0, c1 = max(0, round((tw - w) / RES)), min(ghs.shape[1], round((tw + 10 - w) / RES))
        if r0 < r1 and c0 < c1 and ghs[r0:r1, c0:c1].sum() > 0:
            tiles.append(t)
    del ghs
    done = dict(np.load(part, allow_pickle=False)) if part.exists() else {}
    first = dt.date(2018, 1, 1)
    today = dt.date.today()
    months = []
    d = first
    while d < today:
        months.append(f"{d.year}-{d.month:02d}")
        d = (d.replace(day=28) + dt.timedelta(days=4)).replace(day=1)
    print(f"[revamp] months: {len(tiles)} tiles with people ({', '.join(tiles)}), up to {len(months)} months", flush=True)
    for m in months:
        if m in done:
            continue
        files = ingest.download(m, "VJ146A3", tuple(tiles), RAW / "monthly")
        if not files:
            print(f"[revamp] months {m}: no files yet", flush=True)
            continue
        grid = np.full((rows, cols), np.nan, dtype="float32")
        for tile, path in files.items():
            arr, scale, offset, fill = ingest.read_layer(path, "AllAngle_Composite_Snow_Free_Num")
            arr = arr.astype("float32")
            if fill is not None:
                arr[arr == fill] = np.nan
            arr = arr * scale + offset
            tw, tn = -180.0 + int(tile[1:3]) * 10.0, 90.0 - int(tile[4:6]) * 10.0
            a2 = np.nanmean(arr.reshape(ingest.TILE_SIZE // agg, agg, ingest.TILE_SIZE // agg, agg), axis=(1, 3))
            r0, c0 = round((n - tn) / RES / agg), round((tw - w) / RES / agg)
            rs, cs = max(0, r0), max(0, c0)
            re_, ce = min(rows, r0 + a2.shape[0]), min(cols, c0 + a2.shape[1])
            if rs < re_ and cs < ce:
                grid[rs:re_, cs:ce] = a2[rs - r0:re_ - r0, cs - c0:ce - c0]
            path.unlink()
        days = calendar.monthrange(int(m[:4]), int(m[5:]))[1]
        done[m] = np.round(np.nan_to_num(grid, nan=-1) / days * 1000).astype("int16")   # clear observations per night, ‰
        np.savez_compressed(part, **done)
        print(f"[revamp] months {m}: {len(files)} tiles, median {np.nanmedian(grid) / days:.2f} clear observations "
              f"a night", flush=True)
    np.savez_compressed(out, **done, _meta=np.array(json.dumps({"grid": GRID, "cell_deg": RES * agg, "unit":
                                                                  "clear observations per night, per mille; -1 no data",
                                                                  "product": "VJ146A3 AllAngle_Composite_Snow_Free_Num",
                                                                  "tiles": tiles})))
    part.unlink(missing_ok=True)
    print(f"[revamp] months: {len(done)} months written", flush=True)


def step_hrsl():
    out = REV / "hrsl_2020_15s.tif"
    if out.exists():
        print("[revamp] hrsl: kept")
        return
    z = RAW / "hrsl_idn_general_2020.zip"
    if not z.exists():
        fetch(HRSL_URL, z)
    pop = np.zeros(shape(GRID), dtype="float64")
    got = []
    with zipfile.ZipFile(z) as zf:
        tifs = [(m.filename, m.file_size) for m in zf.infolist() if m.filename.lower().endswith(".tif")]
    for name, size in tifs:
        # read inside the zip, never unpacked: the 187 MB zip holds an 88 GB raster, mostly empty
        people = add_ghs_tile(pop, f"/vsizip/{z}/{name}", strip=100, per_degree=3600)
        got.append({"file": name, "unpacked_gb": round(size / 1e9, 1), "people_in_grid": round(people)})
        print(f"[revamp] hrsl {name}: {people:,.0f} people in the grid", flush=True)
    write(pop.astype("float32"), GRID, out, "float32")
    (REV / "hrsl_log.json").write_text(json.dumps({"files": got, "in_grid_total": float(pop.sum())}, indent=1))


def step_seas():
    for name, url in SEAS.items():
        dest = RAW / name
        if not dest.exists():
            fetch(url, dest)
        d = json.loads(dest.read_text())
        names = sorted({str(f["properties"].get("name") or f["properties"].get("geoname")) for f in d["features"]})
        print(f"[revamp] seas {name}: {len(d['features'])} areas: {', '.join(names)[:400]}", flush=True)


def step_nyepi():
    import h5py
    lon0, lon1, lat0, lat1 = NYEPI_BOX
    tw, tn, tres = 110.0, 0.0, 10.0 / 2400                             # tile h29v09
    cs = slice(int(round((lon0 - tw) / tres)), int(round((lon1 - tw) / tres)))
    rs = slice(int(round((tn - lat1) / tres)), int(round((tn - lat0) / tres)))
    out_dir = REV / "nyepi"
    out_dir.mkdir(parents=True, exist_ok=True)
    meta = {"box": NYEPI_BOX, "rows": [rs.start, rs.stop], "cols": [cs.start, cs.stop], "tile": "h29v09",
            "fields": NYEPI_FIELDS, "nyepi": {y: f"{y}-{md}" for y, md in NYEPI.items()}}
    (out_dir / "meta.json").write_text(json.dumps(meta, indent=1))
    made = missing = 0
    for year, md in NYEPI.items():
        day0 = dt.date.fromisoformat(f"{year}-{md}")
        for product, first in DAILY.items():
            if year < first:
                continue
            for off in NYEPI_OFFSETS:
                d = day0 + dt.timedelta(days=off)
                npz = out_dir / f"{product}_{d.isoformat()}.npz"
                if npz.exists():
                    continue
                doy = d.timetuple().tm_yday
                base = f"{config.LAADS_BASE}/{product}/{d.year}/{doy:03d}"
                r = requests.get(base + ".json", headers=headers(), timeout=60)
                entries = [] if r.status_code == 404 else r.json()
                entries = entries.get("content", entries) if isinstance(entries, dict) else entries
                names = [x["name"] for x in entries if isinstance(x, dict) and ".h29v09." in str(x.get("name", ""))]
                if not names:
                    missing += 1
                    print(f"[revamp] nyepi {product} {d}: no file", flush=True)
                    continue
                h5 = fetch(f"{base}/{names[0]}", RAW / "nyepi" / names[0], headers())
                if h5 is None or not ingest._is_hdf5(h5):
                    raise RuntimeError(f"{names[0]}: not an HDF5 file (the token was refused?)")
                arrays, attrs = {}, {}
                with h5py.File(h5, "r") as f:
                    found = {}

                    def collect(k, o):                                 # returns None, or visititems would stop
                        if isinstance(o, h5py.Dataset):
                            found[k.split("/")[-1]] = k

                    f.visititems(collect)
                    for fld in NYEPI_FIELDS:
                        ds = f[found[fld]]
                        arrays[fld] = ds[rs, cs]
                        attrs[fld] = {k: float(np.atleast_1d(ds.attrs[k])[0]) for k in ("_FillValue", "scale_factor",
                                                                                          "add_offset") if k in ds.attrs}
                np.savez_compressed(npz, **arrays, source_file=np.array(names[0]), offset=np.array(off),
                                    attrs=np.array(json.dumps(attrs)))
                h5.unlink()
                made += 1
        print(f"[revamp] nyepi {year}: done", flush=True)
    print(f"[revamp] nyepi: {made} nights cut, {missing} with no file", flush=True)


STEPS = {"bm": step_bm, "buildings": step_buildings, "ghs": step_ghs, "flares": step_flares, "atlas": step_atlas,
         "nyepi": step_nyepi, "elevation": step_elevation, "months": step_months, "seas": step_seas,
         "hrsl": step_hrsl}

if __name__ == "__main__":
    REV.mkdir(parents=True, exist_ok=True)
    for step in sys.argv[1:] or STEPS:
        STEPS[step]()
