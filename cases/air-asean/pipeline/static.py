"""Stage 3d · what does not change day to day around a station.

  elevation      Copernicus DEM: GLO-30 at the station; GLO-90 for the 5 km spread and the 25 km relief
                 (the 90th-percentile height within 25 km minus the station's own: how deep a basin it
                 sits in -- Chiang Mai's valley traps smoke, Bangkok's plain does not). Anonymous AWS COGs,
                 range-read. Sea tiles do not exist in the DEM and count as 0 m.
  land cover     ESA WorldCover v200 (2021), 10 m, class shares within 1 km and 5 km. Anonymous COGs.
  population     WorldPop R2025A 2020, 100 m, constrained; people within 1 km and 5 km. The server does
                 not serve byte ranges to GDAL, so each needed country file is downloaded once.
  built surface  GHSL GHS-BUILT-S R2023A, epoch 2020, 3 arc-second (about 90 m) tiles in EPSG:4326;
                 built-up share of the 1 km and 5 km discs. Zipped tiles downloaded once.
  coast          Natural Earth 10 m coastline: great-circle distance to the nearest vertex (km).

Output: data/static.parquet (one row per station), data/static_meta.json.
"""

from __future__ import annotations

import math
import os
import zipfile

import numpy as np
import pandas as pd

import config
import util
from util import log

os.environ.setdefault("GDAL_DISABLE_READDIR_ON_OPEN", "EMPTY_DIR")
os.environ.setdefault("CPL_VSIL_CURL_ALLOWED_EXTENSIONS", ".tif,.TIF")
os.environ.setdefault("GDAL_HTTP_MAX_RETRY", "4")
os.environ.setdefault("GDAL_HTTP_RETRY_DELAY", "3")

import rasterio                                                    # noqa: E402  (after the GDAL env)
from rasterio.windows import Window                                # noqa: E402

RAW = config.RAW_DIR / "static"
ST = config.DATA_DIR / "stations.parquet"
OUT = config.DATA_DIR / "static.parquet"
META = config.DATA_DIR / "static_meta.json"

WC = {"built": [50], "tree": [10], "crop": [40], "grass_shrub": [20, 30], "water": [80],
      "wetland": [90, 95], "bare": [60]}
ISO3 = {"TH": "THA", "VN": "VNM", "LA": "LAO", "KH": "KHM", "MM": "MMR", "MY": "MYS", "SG": "SGP",
        "ID": "IDN", "PH": "PHL", "BN": "BRN", "TL": "TLS"}
NEIGHBOURS = {"TH": ["MM", "LA", "KH", "MY"], "LA": ["TH", "VN"], "MY": ["TH", "SG"], "SG": ["MY"],
              "VN": ["LA", "KH"], "KH": ["TH", "VN"], "MM": ["TH"]}


def disc_window(src, lat: float, lon: float, km: float):
    """Integer pixel window around the disc's bounding box, clipped to the raster; None if outside."""
    dlat, dlon = util.deg_pad_km(km, lat)
    t = src.transform
    c0 = math.floor((lon - dlon - t.c) / t.a)
    c1 = math.ceil((lon + dlon - t.c) / t.a)
    r0 = math.floor((lat + dlat - t.f) / t.e)
    r1 = math.ceil((lat - dlat - t.f) / t.e)
    c0, c1 = max(c0, 0), min(c1, src.width)
    r0, r1 = max(r0, 0), min(r1, src.height)
    if c1 <= c0 or r1 <= r0:
        return None
    return Window.from_slices((r0, r1), (c0, c1))


def disc_values(path: str, lat: float, lon: float, km: float):
    """Pixels of this raster inside a km-radius disc (masked outside the disc and at nodata);
    None when the raster does not reach the disc. Pixels beyond the raster's edge are simply
    absent, never filled, so a disc spread over several tiles is the union of their reads."""
    with rasterio.open(path) as src:
        w = disc_window(src, lat, lon, km)
        if w is None:
            return None
        a = src.read(1, window=w)
        tr = src.window_transform(w)
        nod = src.nodata
    rows, cols = np.mgrid[0:a.shape[0], 0:a.shape[1]]
    plon = tr.c + (cols + 0.5) * tr.a
    plat = tr.f + (rows + 0.5) * tr.e
    inside = util.haversine_km(lat, lon, plat, plon) <= km
    valid = inside if nod is None else inside & (a != nod)
    return np.ma.array(a, mask=~valid)


# ── elevation ───────────────────────────────────────────────────────────────────────────────
def dem_url(tmpl: str, lat: float, lon: float) -> str:
    la, lo = math.floor(lat), math.floor(lon)
    return "/vsicurl/" + tmpl.format(ns="N" if la >= 0 else "S", lat=abs(la), ew="E" if lo >= 0 else "W", lon=abs(lo))


def dem_mosaic_values(tmpl: str, lat: float, lon: float, km: float) -> np.ndarray:
    dlat, dlon = util.deg_pad_km(km, lat)
    vals = []
    for la in range(math.floor(lat - dlat), math.floor(lat + dlat) + 1):
        for lo in range(math.floor(lon - dlon), math.floor(lon + dlon) + 1):
            url = dem_url(tmpl, la + 0.5, lo + 0.5)
            try:
                v = disc_values(url, lat, lon, km)
            except rasterio.errors.RasterioIOError:
                v = None                                       # sea tile: not in the DEM
            if v is not None:
                x = v.compressed()
                vals.append(x[np.isfinite(x)])
    return np.concatenate(vals) if vals else np.array([0.0])


def elevation(lat: float, lon: float) -> dict:
    try:
        with rasterio.open(dem_url(config.COPDEM30_URL, lat, lon)) as src:
            r, c = src.index(lon, lat)
            z = float(src.read(1, window=((r, r + 1), (c, c + 1)))[0, 0])
    except rasterio.errors.RasterioIOError:
        z = 0.0
    v5 = dem_mosaic_values(config.COPDEM90_URL, lat, lon, 5)
    v25 = dem_mosaic_values(config.COPDEM90_URL, lat, lon, 25)
    v25 = np.where(np.isfinite(v25), v25, 0)
    return {"elev_m": z, "elev_std_5km": float(np.std(v5)), "elev_relief_25km": float(np.percentile(v25, 90) - z)}


# ── land cover ──────────────────────────────────────────────────────────────────────────────
def wc_tiles(lat: float, lon: float, km: float) -> list[str]:
    dlat, dlon = util.deg_pad_km(km, lat)
    out = set()
    for la in (lat - dlat, lat + dlat):
        for lo in (lon - dlon, lon + dlon):
            tla, tlo = math.floor(la / 3) * 3, math.floor(lo / 3) * 3
            out.add(f"{'N' if tla >= 0 else 'S'}{abs(tla):02d}{'E' if tlo >= 0 else 'W'}{abs(tlo):03d}")
    return sorted(out)


def landcover(lat: float, lon: float) -> dict:
    res = {}
    for km in config.STATIC_RADII_KM:
        counts: dict[int, int] = {}
        total = 0
        for t in wc_tiles(lat, lon, km):
            try:
                v = disc_values("/vsicurl/" + config.WORLDCOVER_URL.format(tile=t), lat, lon, km)
            except rasterio.errors.RasterioIOError:
                continue                                     # open ocean: no tile
            if v is None:
                continue
            x = v.compressed()
            x = x[x > 0]
            u, c = np.unique(x, return_counts=True)
            for a, b in zip(u, c):
                counts[int(a)] = counts.get(int(a), 0) + int(b)
            total += int(len(x))
        for name, classes in WC.items():
            res[f"lc_{name}_{km}km"] = sum(counts.get(k, 0) for k in classes) / total if total else np.nan
    return res


# ── population ──────────────────────────────────────────────────────────────────────────────
def worldpop_file(iso2: str):
    iso3 = ISO3[iso2]
    dest = RAW / "worldpop" / f"{iso3.lower()}_pop_{config.WORLDPOP_YEAR}_CN_100m_R2025A_v1.tif"
    if dest.exists():
        return dest
    url = config.WORLDPOP_URL.format(year=config.WORLDPOP_YEAR, iso3=iso3, iso3l=iso3.lower())
    log(f"  downloading WorldPop {iso3} {config.WORLDPOP_YEAR}")
    got = util.download(url, dest)
    if got is None:
        log(f"  WorldPop {iso3}: 404")
    return got


def population(lat: float, lon: float, iso2: str) -> dict:
    files = [f for f in (worldpop_file(c) for c in [iso2] + NEIGHBOURS.get(iso2, [])) if f is not None]
    res = {}
    for km in config.STATIC_RADII_KM:
        tot = 0.0
        for f in files:
            with rasterio.open(f) as src:
                b = src.bounds
                dlat, dlon = util.deg_pad_km(km, lat)
                if lon + dlon < b.left or lon - dlon > b.right or lat + dlat < b.bottom or lat - dlat > b.top:
                    continue
            v = disc_values(str(f), lat, lon, km)
            if v is not None:
                x = v.compressed().astype(float)
                tot += float(x[x > 0].sum())
        res[f"pop_{km}km"] = tot
        res[f"popdens_{km}km"] = tot / (math.pi * km * km)
    return res


# ── built-up surface ────────────────────────────────────────────────────────────────────────
GHSL_TOP, GHSL_LEFT = 89.09958, -180.00792      # R1 top edge and C1 left edge, read from tile R8_C28's bounds


def ghsl_tile(lat: float, lon: float):
    r = int((GHSL_TOP - lat) // 10) + 1
    c = int((lon - GHSL_LEFT) // 10) + 1
    dest = RAW / "ghsl" / f"R{r}_C{c}.tif"
    if dest.exists():
        return dest
    dest.parent.mkdir(parents=True, exist_ok=True)
    z = dest.with_suffix(".zip")
    if not z.exists() and util.download(config.GHSL_URL.format(r=r, c=c), z) is None:
        return None
    with zipfile.ZipFile(z) as zf:
        tif = [n for n in zf.namelist() if n.lower().endswith(".tif")][0]
        with zf.open(tif) as a, open(dest, "wb") as b:
            while chunk := a.read(1 << 20):
                b.write(chunk)
    z.unlink()
    return dest


def built(lat: float, lon: float) -> dict:
    res = {}
    for km in config.STATIC_RADII_KM:
        dlat, dlon = util.deg_pad_km(km, lat)
        tiles = {ghsl_tile(a, b) for a in (lat - dlat, lat + dlat) for b in (lon - dlon, lon + dlon)}
        own = ghsl_tile(lat, lon)
        with rasterio.open(own) as src:
            b = src.bounds
            util.require(b.left <= lon <= b.right and b.bottom <= lat <= b.top,
                         f"GHSL tile {own.name} {tuple(b)} does not hold {lat},{lon}: tile formula is wrong")
        m2 = 0.0
        for t in tiles:
            if t is None:
                continue
            v = disc_values(str(t), lat, lon, km)
            if v is not None:
                x = v.compressed().astype(float)
                m2 += float(x[x > 0].sum())
        res[f"built_frac_{km}km"] = m2 / (math.pi * km * km * 1e6)
    return res


# ── coast ───────────────────────────────────────────────────────────────────────────────────
def coast_vertices() -> np.ndarray:
    import geopandas as gpd
    d = RAW / "naturalearth"
    d.mkdir(parents=True, exist_ok=True)
    z = d / "ne_10m_coastline.zip"
    if not z.exists():
        z.write_bytes(util.get(config.NE_COAST_URL, timeout=600).content)
    g = gpd.read_file(f"zip://{z}")
    g = g.cx[85:135, -15:35]
    pts = [np.asarray(geom.coords) for line in g.geometry
           for geom in (getattr(line, "geoms", None) or [line])]
    return np.concatenate(pts)


def one(r, coast: np.ndarray) -> dict:
    rec = {"station_id": r.station_id}
    near = coast[(np.abs(coast[:, 1] - r.lat) < 8) & (np.abs(coast[:, 0] - r.lon) < 8)]
    rec["coast_km"] = float(util.haversine_km(r.lat, r.lon, near[:, 1], near[:, 0]).min()) if len(near) else 900.0
    for fn, args in ((elevation, (r.lat, r.lon)), (landcover, (r.lat, r.lon)),
                     (population, (r.lat, r.lon, r.country)), (built, (r.lat, r.lon))):
        try:
            rec.update(fn(*args))
        except Exception as e:                               # noqa: BLE001 - one layer failing leaves NaN, logged
            log(f"  {r.station_id} {fn.__name__}: {type(e).__name__} {str(e)[:140]}")
    return rec


def main() -> None:
    from concurrent.futures import ThreadPoolExecutor
    st = pd.read_parquet(ST)
    coast = coast_vertices()
    # downloads first (in parallel: the file servers send each connection to this VM slowly), so the
    # worker threads below only ever read
    need = sorted({c for cc in st["country"] for c in [cc] + NEIGHBOURS.get(cc, [])})
    with ThreadPoolExecutor(len(need)) as ex:
        list(ex.map(worldpop_file, need))
    for r in st.itertuples():
        for km in config.STATIC_RADII_KM:
            dlat, dlon = util.deg_pad_km(km, r.lat)
            for a in (r.lat - dlat, r.lat + dlat):
                for b in (r.lon - dlon, r.lon + dlon):
                    ghsl_tile(a, b)
    old = pd.read_parquet(OUT) if OUT.exists() else pd.DataFrame(columns=["station_id"])
    rows = old.to_dict(orient="records")
    todo = [r for r in st.itertuples() if r.station_id not in set(old["station_id"])]
    log(f"{len(todo)} stations to describe ({len(rows)} already done)")
    with ThreadPoolExecutor(4) as ex:
        for k, rec in enumerate(ex.map(lambda r: one(r, coast), todo)):
            rows.append(rec)
            if (k + 1) % 25 == 0:
                pd.DataFrame(rows).to_parquet(OUT, index=False)
                log(f"  {k + 1}/{len(todo)} stations")
    out = pd.DataFrame(rows)
    out.to_parquet(OUT, index=False)
    util.write_json(META, {
        "worldpop": {"release": "R2025A", "year": config.WORLDPOP_YEAR, "resolution": "100 m constrained"},
        "ghsl": {"product": "GHS-BUILT-S R2023A", "epoch": 2020, "grid": "4326 3 arcsec"},
        "worldcover": {"version": "v200", "year": 2021, "classes": WC},
        "dem": {"point": "Copernicus GLO-30", "spread_relief": "Copernicus GLO-90"},
        "coast": "Natural Earth 10 m coastline, nearest vertex",
        "radii_km": list(config.STATIC_RADII_KM),
        "missing": {c: int(out[c].isna().sum()) for c in out.columns if c != "station_id"},
    })
    log(f"wrote {OUT.name}: {len(out)} stations x {out.shape[1] - 1} features")


if __name__ == "__main__":
    main()
