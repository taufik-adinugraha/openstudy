"""Part A's features, on the research VM only (spec: "Question 8's model and features"; "Operations: Research VM").

    python3 -I pipeline/revamp_partA_features.py timing            # one AlphaEarth overview, one OBT overview
    python3 -I pipeline/revamp_partA_features.py restore_f0        # old features from the backup bucket, checked
    python3 -I pipeline/revamp_partA_features.py units             # regencies and kecamatan (BPS codes), areas
    python3 -I pipeline/revamp_partA_features.py worldpop YEAR     # WorldPop R2025A 100 m counts, unit sums
    python3 -I pipeline/revamp_partA_features.py aef YEAR          # AlphaEarth 160 m overviews, pop-weighted sums
    python3 -I pipeline/revamp_partA_features.py obt YEAR          # Open Buildings 2.5D Temporal 16 m overviews
    python3 -I pipeline/revamp_partA_features.py bm YEAR           # Black Marble VJ146A4 AllAngle snow-free
    python3 -I pipeline/revamp_partA_features.py ghsl              # GHSL R2023A built-up surface/volume, 2020
    python3 -I pipeline/revamp_partA_features.py assemble YEAR     # F0..F4 for a feature year

Only aggregates are kept (unit sums under data/revamp/vm/); every remote file read is listed with its size and the
checksum its host gives (GCS md5/crc32c, or a SHA-256 of the download). Nothing here reads BPS poverty values: the
target is joined only in revamp_partA_model.py. Sums are kept for regencies (BPS codes, the old case's ADM2 file with
its BPS recode) and for kecamatan (the old case's ADM3 file), which Part B's frozen model reads.

Fixed by the spec and kept here:
- AlphaEarth v1 (DATASET_VERSION 1.1), 160 m overviews (x16) of the public COGs; values de-quantised as the readme
  states ((v / 127.5)^2 x sign(v)); a pixel with -128 in any channel is no data and skipped; a unit's 64 features
  are the WorldPop-weighted sum of its overview vectors (WorldPop counts of the feature year summed onto that grid,
  each 100 m cell split by area: GDAL's area-weighted 'sum' resampling), re-normalised to unit length.
- Open Buildings 2.5D Temporal v1 (2016, 2023), 16 m overview (each pixel the mean of 1,024 pixels of 0.5 m):
  count = sum(mean fractional count x 1,024); height = sum(presence x height) / sum(presence);
  volume index = sum(presence x height x 256 m2).
- Black Marble NOAA-20 annual (VJ146A4, AllAngle_Composite_Snow_Free) for the feature year.
- WorldPop R2025A constrained 100 m; GHSL R2023A built-up surface and volume, 2020 epoch.
- A unit is the set of pixels whose centre falls inside it; where UTM-zone files overlap, a pixel counts only in the
  file of the zone (and hemisphere) its centre lies in, so no place is counted twice.
"""
from __future__ import annotations

import base64
import json
import math
import os
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import revamp_common as rc  # noqa: E402

VM = rc.VMOUT
SUMS = VM / "sums"
CACHE = rc.RAW / "vm_cache"                       # transient downloads on the VM; removed after the run
AEF_PUB = "https://storage.googleapis.com/alphaearth_foundations/"
AEF_INDEX = AEF_PUB + "satellite_embedding/v1/annual/aef_index.parquet"
AEF_FACTOR = 16                                   # 10 m x 16 = 160 m
AEF_VERSION_FROM = "2025-11-17"                   # EE catalogue: layers carry DATASET_VERSION 1.1 from this date
OBT_PUB = "https://storage.googleapis.com/open-buildings-temporal-data/"
OBT_API = "https://storage.googleapis.com/storage/v1/b/open-buildings-temporal-data/o"
OBT_FACTOR = 32                                   # 0.5 m x 32 = 16 m
OBT_PIX_M2 = 256.0
OBT_SUB = 1024
WORLDPOP = ("https://data.worldpop.org/GIS/Population/Global_2015_2030/R2025A/{y}/IDN/v1/100m/constrained/"
            "idn_pop_{y}_CN_100m_R2025A_v1.tif")
GHSL = {"built_s": "GHS_BUILT_S_GLOBE_R2023A/GHS_BUILT_S_E2020_GLOBE_R2023A_54009_100/V1-0/tiles/"
                   "GHS_BUILT_S_E2020_GLOBE_R2023A_54009_100_V1_0_{tile}.zip",
        "built_v": "GHS_BUILT_V_GLOBE_R2023A/GHS_BUILT_V_E2020_GLOBE_R2023A_54009_100/V1-0/tiles/"
                   "GHS_BUILT_V_E2020_GLOBE_R2023A_54009_100_V1_0_{tile}.zip"}
GHSL_FTP = "https://jeodpp.jrc.ec.europa.eu/ftp/jrc-opendata/GHSL/"
GHSL_TILES = tuple(f"R{r}_C{c}" for r in (9, 10, 11) for c in range(28, 34))
LAADS = "https://ladsweb.modaps.eosdis.nasa.gov/archive/allData/5200"
BM_PRODUCT = "VJ146A4"
BM_FIELD = "AllAngle_Composite_Snow_Free"
BM_TILES = tuple(f"h{h:02d}v{v:02d}" for h in range(27, 33) for v in range(8, 11))
BM_RES = 10.0 / 2400.0                            # 15 arc-seconds
BBOX = (94.5, -11.5, 141.5, 6.5)
F0_BUCKET = "gs://raw-data-open-study/cases/poverty-map/data/"
F0_FILES = {"features_adm2.parquet": {"bytes": 789_689, "md5_b64": "2zceY66yXCkt7tQpNYnaHw==",
                                      "crc32c_b64": "6K154w=="},
            "features_meta.json": {"md5_b64": "McqMsfVmub3xfXbiC90Mlg=="}}
LEVELS = ("adm2", "adm3")


# ── small helpers ────────────────────────────────────────────────────────────────────────────────────────────────
def crc32c(data: bytes) -> int:
    """CRC-32C (Castagnoli), as GCS reports it (base64 of the big-endian 4 bytes)."""
    poly = 0x82F63B78
    table = getattr(crc32c, "_t", None)
    if table is None:
        table = []
        for i in range(256):
            c = i
            for _ in range(8):
                c = (c >> 1) ^ poly if c & 1 else c >> 1
            table.append(c)
        crc32c._t = table
    crc = 0xFFFFFFFF
    for b in data:
        crc = table[(crc ^ b) & 0xFF] ^ (crc >> 8)
    return crc ^ 0xFFFFFFFF


def b64_md5(p: Path) -> str:
    import hashlib
    return base64.b64encode(hashlib.md5(p.read_bytes()).digest()).decode()


def b64_crc32c(p: Path) -> str:
    return base64.b64encode(crc32c(p.read_bytes()).to_bytes(4, "big")).decode()


def http_json(url: str) -> dict:
    req = urllib.request.Request(url, headers={"User-Agent": rc.UA})
    with urllib.request.urlopen(req, timeout=300) as r:
        return json.loads(r.read())


def download(url: str, dest: Path, headers: dict | None = None) -> Path:
    if dest.exists() and dest.stat().st_size > 0:
        return dest
    dest.parent.mkdir(parents=True, exist_ok=True)
    req = urllib.request.Request(url, headers={"User-Agent": rc.UA, **(headers or {})})
    part = dest.with_suffix(dest.suffix + ".part")
    with urllib.request.urlopen(req, timeout=600) as r, open(part, "wb") as f:
        while True:
            chunk = r.read(1 << 22)
            if not chunk:
                break
            f.write(chunk)
    part.rename(dest)
    return dest


def read_log(name: str) -> dict:
    return rc.read_json(VM / "reads" / f"{name}.json", {"files": []})


def add_read(name: str, entry: dict) -> None:
    d = read_log(name)
    d["files"].append(entry)
    rc.write_json(VM / "reads" / f"{name}.json", d)


def gcs_meta(bucket: str, obj: str) -> dict:
    from urllib.parse import quote
    try:
        j = http_json(f"https://storage.googleapis.com/storage/v1/b/{bucket}/o/{quote(obj, safe='')}"
                      "?fields=name,size,md5Hash,crc32c,generation,updated")
        return {k: j.get(k) for k in ("name", "size", "md5Hash", "crc32c", "generation", "updated")}
    except Exception as e:  # noqa: BLE001 - the record says what failed
        return {"name": obj, "metadata_error": type(e).__name__}


def zone_band(utm_zone: str) -> tuple[float, float, bool]:
    """(west, east, north) of a UTM zone label such as '48S'."""
    z = int(utm_zone[:-1])
    west = -180.0 + (z - 1) * 6.0
    return west, west + 6.0, utm_zone[-1].upper() == "N"


def centre_lonlat(transform, shape, crs) -> tuple[np.ndarray, np.ndarray]:
    from pyproj import Transformer
    rows, cols = np.indices(shape)
    xs = transform.c + (cols + 0.5) * transform.a + (rows + 0.5) * transform.b
    ys = transform.f + (cols + 0.5) * transform.d + (rows + 0.5) * transform.e
    tr = Transformer.from_crs(crs, "EPSG:4326", always_xy=True)
    lon, lat = tr.transform(xs.ravel(), ys.ravel())
    return np.asarray(lon).reshape(shape), np.asarray(lat).reshape(shape)


def in_zone(transform, shape, crs, utm_zone: str) -> np.ndarray:
    w, e, north = zone_band(utm_zone)
    lon, lat = centre_lonlat(transform, shape, crs)
    ok = (lon >= w) & (lon < e)
    return ok & ((lat >= 0) if north else (lat < 0))


# ── units ────────────────────────────────────────────────────────────────────────────────────────────────────────
def units() -> None:
    """Regencies: the old case's ADM2 (COD-AB) dissolved to BPS codes through adm2_recode.csv; kecamatan: ADM3.
    Integer ids are written so rasters can carry them; areas in km2 on EPSG:6933; equal-area centroids."""
    import geopandas as gpd
    import pandas as pd
    recode = pd.read_csv(rc.DATA / "adm2_recode.csv", dtype=str)
    m = dict(zip(recode["codab_code"], recode["bps_code"]))
    a2 = gpd.read_parquet(rc.BOUNDARIES / "adm2.parquet")
    a2["bps"] = a2["bps_code"].astype(str).map(m)
    a2 = a2[a2["bps"].notna()].dissolve(by="bps").reset_index()[["bps", "geometry"]]
    a2 = a2.sort_values("bps").reset_index(drop=True)
    a2["uid"] = np.arange(1, len(a2) + 1, dtype="int32")
    ea = a2.to_crs(6933)
    a2["area_km2"] = ea.geometry.area / 1e6
    a2["x_m"], a2["y_m"] = ea.geometry.centroid.x, ea.geometry.centroid.y
    a3 = gpd.read_parquet(rc.BOUNDARIES / "adm3.parquet")[["pcode", "name", "adm2_code", "prov_code", "bps_code",
                                                            "geometry"]]
    a3 = a3.sort_values("pcode").reset_index(drop=True)
    a3["regency_bps"] = a3["adm2_code"].astype(str).map(m)
    a3["uid"] = np.arange(1, len(a3) + 1, dtype="int32")
    a3["area_km2"] = a3.to_crs(6933).geometry.area / 1e6
    VM.mkdir(parents=True, exist_ok=True)
    a2.to_parquet(VM / "units_adm2.parquet")
    a3.to_parquet(VM / "units_adm3.parquet")
    rc.write_json(VM / "units.json", {"adm2": len(a2), "adm3": len(a3), "made_utc": rc.utc_now(),
                                      "adm2_source": rc.source_ref(rc.BOUNDARIES / "adm2.parquet"),
                                      "adm3_source": rc.source_ref(rc.BOUNDARIES / "adm3.parquet"),
                                      "recode": rc.source_ref(rc.DATA / "adm2_recode.csv")})
    rc.log(f"  units: {len(a2)} regencies, {len(a3)} kecamatan")


def load_units(level: str):
    import geopandas as gpd
    return gpd.read_parquet(VM / f"units_{level}.parquet")


_UCACHE: dict = {}


def units_raster(level: str, transform, shape, crs, bbox_ll) -> np.ndarray:
    """Unit ids on a grid (pixel-centre rule, all_touched=False); 0 outside every unit."""
    from rasterio import features
    from shapely.geometry import box
    key = (level, str(crs))
    if key not in _UCACHE:
        u = load_units(level)
        _UCACHE[key] = (u, u.to_crs(crs))
    u, uc = _UCACHE[key]
    sel = u.intersects(box(*bbox_ll)).to_numpy()
    if not sel.any():
        return np.zeros(shape, dtype="int32")
    shapes = list(zip(uc.geometry[sel], uc["uid"][sel]))
    return features.rasterize(shapes, out_shape=shape, transform=transform, fill=0, dtype="int32",
                              all_touched=False)


class Acc:
    """Per-unit running sums (unit ids 1..n), one array per quantity."""

    def __init__(self, n: int, cols: dict[str, int]):
        self.n = n
        self.s = {k: np.zeros((n + 1, w), "float64") for k, w in cols.items()}

    def add(self, key: str, ids: np.ndarray, vals: np.ndarray) -> None:
        ids = ids.ravel()
        v = vals.reshape(len(ids), -1)
        for c in range(v.shape[1]):
            self.s[key][:, c] += np.bincount(ids, weights=v[:, c], minlength=self.n + 1)[: self.n + 1]

    def save(self, path: Path, ids_to_code) -> None:
        import pandas as pd
        cols = {}
        for k, a in self.s.items():
            if a.shape[1] == 1:
                cols[k] = a[1:, 0]
            else:
                for c in range(a.shape[1]):
                    cols[f"{k}_{c:02d}"] = a[1:, c]
        df = pd.DataFrame(cols)
        df.insert(0, "uid", np.arange(1, self.n + 1, dtype="int32"))
        df.insert(1, "code", [ids_to_code[i] for i in range(1, self.n + 1)])
        path.parent.mkdir(parents=True, exist_ok=True)
        df.to_parquet(path)


def code_of(level: str) -> dict[int, str]:
    u = load_units(level)
    col = "bps" if level == "adm2" else "pcode"                 # the kecamatan's COD-AB P-code (unique)
    return dict(zip(u["uid"].astype(int), u[col].astype(str)))


# ── timing ───────────────────────────────────────────────────────────────────────────────────────────────────────
def timing() -> None:
    """One AlphaEarth 160 m overview and one OBT 16 m overview: bytes and seconds, then the plan is fixed."""
    import rasterio
    out = {"started_utc": rc.utc_now()}
    os.environ.setdefault("GDAL_DISABLE_READDIR_ON_OPEN", "EMPTY_DIR")
    os.environ.setdefault("CPL_VSIL_CURL_ALLOWED_EXTENSIONS", ".tif,.tiff")
    idx = aef_index()
    row = idx[idx["year"] == 2025].iloc[0]
    url = "/vsicurl/" + row["path"].replace("gs://alphaearth_foundations/", AEF_PUB)
    t0 = time.time()
    with rasterio.open(url) as src:
        lvl = src.overviews(1).index(AEF_FACTOR)
    with rasterio.open(url, overview_level=lvl) as src:
        a = src.read()
    out["aef"] = {"file": row["path"], "seconds": round(time.time() - t0, 2), "shape": list(a.shape)}
    names = obt_manifests()
    man = http_json(OBT_PUB + [n for n in names if "_2023_06_30.json" in n][0])
    src0 = man["tilesets"][0]["sources"][0]
    turl = "/vsicurl/" + man["uriPrefix"].replace("gs://open-buildings-temporal-data/", OBT_PUB) + src0["uris"][0]
    t0 = time.time()
    with rasterio.open(turl) as src:
        lvl = src.overviews(1).index(OBT_FACTOR)
    with rasterio.open(turl, overview_level=lvl) as src:
        b = src.read()
    out["obt"] = {"file": src0["uris"][0], "seconds": round(time.time() - t0, 2), "shape": list(b.shape)}
    n_aef = int(((idx["year"] == 2025) & idx["touches_idn"]).sum())
    out["plan"] = {"aef_files_per_year": n_aef,
                   "aef_hours_per_year_est": round(n_aef * out["aef"]["seconds"] / 3600, 2)}
    rc.write_json(VM / "timing.json", out)
    rc.log(f"  timing: {out}")


# ── F0 restore ───────────────────────────────────────────────────────────────────────────────────────────────────
def restore_f0() -> None:
    dest = VM / "f0"
    dest.mkdir(parents=True, exist_ok=True)
    rep = {"restored_utc": rc.utc_now(), "files": {}}
    for name, want in F0_FILES.items():
        p = dest / name
        if not p.exists():
            if subprocess.run(["which", "gsutil"], capture_output=True).returncode == 0:
                subprocess.run(["gsutil", "-q", "cp", F0_BUCKET + name, str(p)], check=True)
            else:
                subprocess.run(["rclone", "copyto", ":gcs:" + F0_BUCKET[5:] + name, str(p)], check=True)
        got = {"bytes": p.stat().st_size, "md5_b64": b64_md5(p), "crc32c_b64": b64_crc32c(p),
               "sha256": rc.sha256_file(p)}
        ok = all(got[k] == v for k, v in want.items())
        rep["files"][name] = {"want": want, "got": got, "used": ok}
        if not ok:
            p.rename(p.with_suffix(p.suffix + ".checksum-differs"))
    rc.write_json(dest / "restore.json", rep)
    if not all(f["used"] for f in rep["files"].values()):
        raise SystemExit("a restored F0 file's checksum differs from the spec's; it is not used (F0 undecidable)")
    rc.log("  F0 restored; checksums match the spec")


# ── WorldPop ─────────────────────────────────────────────────────────────────────────────────────────────────────
def worldpop_path(year: int) -> Path:
    p = CACHE / "worldpop" / f"idn_pop_{year}_CN_100m_R2025A_v1.tif"
    if not p.exists():
        download(WORLDPOP.format(y=year), p)
        add_read("worldpop", {"year": year, "url": WORLDPOP.format(y=year), "bytes": p.stat().st_size,
                              "sha256": rc.sha256_file(p), "accessed_utc": rc.utc_now()})
    return p


def worldpop(year: int) -> None:
    """Unit population totals on WorldPop's own grid (pixel-centre rule), in row strips."""
    import rasterio
    from rasterio.windows import Window
    p = worldpop_path(year)
    for level in LEVELS:
        u = load_units(level)
        acc = Acc(len(u), {"pop": 1})
        with rasterio.open(p) as src:
            step = 2048
            for r0 in range(0, src.height, step):
                win = Window(0, r0, src.width, min(step, src.height - r0))
                a = src.read(1, window=win, masked=True).filled(0).astype("float64")
                a[a < 0] = 0
                if not a.any():
                    continue
                tr = src.window_transform(win)
                b = rasterio.windows.bounds(win, src.transform)
                ids = units_raster(level, tr, a.shape, src.crs, b)
                acc.add("pop", ids, a)
        acc.save(SUMS / f"worldpop_{year}_{level}.parquet", code_of(level))
    rc.log(f"  WorldPop {year}: unit sums written")


def pop_on_grid(year: int, transform, shape, crs) -> np.ndarray:
    """WorldPop counts summed onto another grid, each 100 m cell's count split by area (GDAL 'sum')."""
    import rasterio
    from rasterio.warp import Resampling, reproject, transform_bounds
    p = worldpop_path(year)
    dst = np.zeros(shape, "float32")
    with rasterio.open(p) as src:
        h, w = shape
        bounds = (transform.c, transform.f + transform.e * h, transform.c + transform.a * w, transform.f)
        ll = transform_bounds(crs, src.crs, *bounds, densify_pts=21)
        win = rasterio.windows.from_bounds(ll[0] - 0.01, ll[1] - 0.01, ll[2] + 0.01, ll[3] + 0.01, src.transform)
        win = win.round_offsets().round_lengths().intersection(
            rasterio.windows.Window(0, 0, src.width, src.height))
        a = src.read(1, window=win, masked=True).filled(0).astype("float32")
        a[a < 0] = 0
        reproject(a, dst, src_transform=src.window_transform(win), src_crs=src.crs, dst_transform=transform,
                  dst_crs=crs, resampling=Resampling.sum, src_nodata=None, dst_nodata=None)
    return dst


# ── AlphaEarth ───────────────────────────────────────────────────────────────────────────────────────────────────
def aef_index():
    import geopandas as gpd
    import shapely
    p = CACHE / "aef_index.parquet"
    if not p.exists():
        download(AEF_INDEX, p)
        add_read("aef_index", {"url": AEF_INDEX, "bytes": p.stat().st_size, "sha256": rc.sha256_file(p),
                               "accessed_utc": rc.utc_now()})
    idx = gpd.read_parquet(p)
    u = load_units("adm2")
    land = shapely.union_all(u.geometry.simplify(0.01).buffer(0).values)
    idx["touches_idn"] = idx.intersects(land)
    return idx


def aef(year: int) -> None:
    import rasterio
    os.environ.setdefault("GDAL_DISABLE_READDIR_ON_OPEN", "EMPTY_DIR")
    idx = aef_index()
    rows = idx[(idx["year"] == year) & idx["touches_idn"]].sort_values("path")
    accs = {lv: Acc(len(load_units(lv)), {"wv": 64, "w": 1, "pop_all": 1}) for lv in LEVELS}
    done = 0
    for _, r in rows.iterrows():
        obj = r["path"].replace("gs://alphaearth_foundations/", "")
        meta = gcs_meta("alphaearth_foundations", obj)
        url = "/vsicurl/" + AEF_PUB + obj
        with rasterio.open(url) as src:
            lvl = src.overviews(1).index(AEF_FACTOR)
        with rasterio.open(url, overview_level=lvl) as src:
            raw = src.read()                                     # (64, h, w) int8
            tr, crs, shape = src.transform, src.crs, (src.height, src.width)
        nodata = (raw == -128).any(axis=0)
        v = rc_dequantise(raw)                                   # (64, h, w)
        zone_ok = in_zone(tr, shape, crs, r["utm_zone"])
        keep = (~nodata) & zone_ok
        pop = pop_on_grid(year, tr, shape, crs)
        bbox_ll = (r["wgs84_west"], r["wgs84_south"], r["wgs84_east"], r["wgs84_north"])
        for lv in LEVELS:
            ids = units_raster(lv, tr, shape, crs, bbox_ll)
            ids_all = np.where(zone_ok, ids, 0)
            ids_k = np.where(keep, ids, 0)
            w = np.where(keep, pop, 0.0)
            accs[lv].add("wv", ids_k, (v * w[None]).reshape(64, -1).T)
            accs[lv].add("w", ids_k, w)
            accs[lv].add("pop_all", ids_all, pop)
        add_read(f"aef_{year}", {"object": obj, **meta, "overview_factor": AEF_FACTOR,
                                 "version_ok": str(meta.get("updated", "")) >= AEF_VERSION_FROM})
        done += 1
        if done % 25 == 0:
            rc.log(f"  AlphaEarth {year}: {done}/{len(rows)} files")
    for lv in LEVELS:
        accs[lv].save(SUMS / f"aef_{year}_{lv}.parquet", code_of(lv))
    rc.log(f"  AlphaEarth {year}: {done} files; unit sums written")


def rc_dequantise(raw: np.ndarray) -> np.ndarray:
    v = raw.astype("float32")
    return (v / 127.5) ** 2 * np.sign(v)


# ── Open Buildings 2.5D Temporal ─────────────────────────────────────────────────────────────────────────────────
def obt_manifests() -> list[str]:
    names, tok = [], None
    while True:
        q = "?prefix=v1/manifests/&maxResults=1000&fields=items(name),nextPageToken"
        if tok:
            q += f"&pageToken={tok}"
        d = http_json(OBT_API + q)
        names += [i["name"] for i in d.get("items", [])]
        tok = d.get("nextPageToken")
        if not tok:
            return names


def obt_band_index(src) -> dict[str, int]:
    """Bands by their own descriptions when present; else the product's documented order (fractional count,
    height, presence)."""
    desc = [str(d or "").lower() for d in src.descriptions]
    out = {}
    for i, d in enumerate(desc, start=1):
        if "count" in d:
            out["count"] = i
        elif "height" in d:
            out["height"] = i
        elif "presence" in d:
            out["presence"] = i
    if len(out) != 3:
        out = {"count": 1, "height": 2, "presence": 3}
    return out


def obt(year: int) -> None:
    import rasterio
    from pyproj import Transformer
    from shapely.geometry import box
    os.environ.setdefault("GDAL_DISABLE_READDIR_ON_OPEN", "EMPTY_DIR")
    u = load_units("adm2")
    land = u.geometry.simplify(0.01).buffer(0).union_all()
    names = [n for n in obt_manifests() if n.endswith(f"_{year}_06_30.json")]
    accs = {lv: Acc(len(load_units(lv)), {"count": 1, "presence": 1, "ph": 1}) for lv in LEVELS}
    n_tiles = 0
    for nm in names:
        epsg = int(nm.split("_EPSG_")[1].split("_")[0])
        zone = f"{epsg % 100}{'N' if epsg < 32700 else 'S'}"
        man = http_json(OBT_PUB + nm)
        tr_ll = Transformer.from_crs(epsg, 4326, always_xy=True)
        prefix = man["uriPrefix"].replace("gs://open-buildings-temporal-data/", OBT_PUB)
        for ts in man.get("tilesets", []):
            for s in ts.get("sources", []):
                at, dim = s["affineTransform"], s["dimensions"]
                x0, y1 = at["translateX"], at["translateY"]
                x1, y0 = x0 + at["scaleX"] * dim["width"], y1 + at["scaleY"] * dim["height"]
                xs, ys = tr_ll.transform([x0, x1, x0, x1], [y0, y0, y1, y1])
                bb = (min(xs), min(ys), max(xs), max(ys))
                if not land.intersects(box(*bb)):
                    continue
                url = "/vsicurl/" + prefix + s["uris"][0]
                with rasterio.open(url) as src:
                    lvl = src.overviews(1).index(OBT_FACTOR)
                    bands = obt_band_index(src)
                with rasterio.open(url, overview_level=lvl) as src:
                    a = src.read(masked=True).astype("float64").filled(np.nan)
                    tr, crs, shape = src.transform, src.crs, (src.height, src.width)
                cnt, hgt, prs = (a[bands["count"] - 1], a[bands["height"] - 1], a[bands["presence"] - 1])
                bad = ~np.isfinite(cnt) | (cnt <= -99) | ~np.isfinite(prs) | (prs <= -99)
                hgt = np.where(np.isfinite(hgt) & (hgt > -99), hgt, 0.0)
                keep = ~bad & in_zone(tr, shape, crs, zone)
                for lv in LEVELS:
                    ids = np.where(keep, units_raster(lv, tr, shape, crs, bb), 0)
                    accs[lv].add("count", ids, np.where(keep, cnt * OBT_SUB, 0.0))
                    accs[lv].add("presence", ids, np.where(keep, prs, 0.0))
                    accs[lv].add("ph", ids, np.where(keep, prs * hgt, 0.0))
                add_read(f"obt_{year}", {"uri": s["uris"][0], "manifest": nm, "overview_factor": OBT_FACTOR,
                                         "bands": bands, **gcs_meta("open-buildings-temporal-data",
                                                                    (prefix + s["uris"][0]).replace(OBT_PUB, ""))})
                n_tiles += 1
                if n_tiles % 200 == 0:
                    rc.log(f"  OBT {year}: {n_tiles} tiles")
    for lv in LEVELS:
        accs[lv].save(SUMS / f"obt_{year}_{lv}.parquet", code_of(lv))
    rc.log(f"  OBT {year}: {n_tiles} tiles; unit sums written")


# ── Black Marble ─────────────────────────────────────────────────────────────────────────────────────────────────
def bm_tiles(year: int) -> dict[str, Path]:
    tok = os.environ.get("EARTHDATA_TOKEN") or os.environ.get("LAADS_APP_KEY")
    hdr = {"Authorization": f"Bearer {tok}"} if tok else {}
    listing = http_json(f"{LAADS}/{BM_PRODUCT}/{year}/001.json")
    entries = listing.get("content", listing) if isinstance(listing, dict) else listing
    out = {}
    for e in entries:
        name = str(e.get("name", "")).split("/")[-1]
        t = next((t for t in BM_TILES if f".{t}." in name), None)
        if not t:
            continue
        p = download(f"{LAADS}/{BM_PRODUCT}/{year}/001/{name}", CACHE / "bm" / name, hdr)
        with open(p, "rb") as f:
            if f.read(8) != b"\x89HDF\r\n\x1a\n":
                raise SystemExit(f"{name}: not HDF5 (Earthdata token or licence page)")
        add_read(f"bm_{year}", {"file": name, "bytes": p.stat().st_size, "sha256": rc.sha256_file(p),
                                "accessed_utc": rc.utc_now(), "field": BM_FIELD})
        out[t] = p
    return out


def bm_mosaic(files: dict[str, Path]) -> tuple[np.ndarray, object]:
    import h5py
    from rasterio.transform import from_origin
    w, s, e, n = BBOX
    rows, cols = int(round((n - s) / BM_RES)), int(round((e - w) / BM_RES))
    out = np.full((rows, cols), np.nan, "float32")
    for t, p in files.items():
        with h5py.File(p, "r") as f:
            found = []
            f.visit(lambda k: found.append(k) if k.endswith(BM_FIELD) else None)
            ds = f[found[0]]
            arr = ds[...].astype("float32")
            att = dict(ds.attrs)
            fill = att.get("_FillValue")
            scale = float(np.ravel(att.get("scale_factor", [1.0]))[0])
            off = float(np.ravel(att.get("add_offset", att.get("offset", [0.0])))[0])
        if fill is not None:
            arr[arr == float(np.ravel(fill)[0])] = np.nan
        arr = arr * scale + off
        tw, tn = -180.0 + int(t[1:3]) * 10.0, 90.0 - int(t[4:6]) * 10.0
        c0, r0 = int(round((tw - w) / BM_RES)), int(round((n - tn) / BM_RES))
        rs, cs = max(0, r0), max(0, c0)
        re_, ce = min(rows, r0 + arr.shape[0]), min(cols, c0 + arr.shape[1])
        if rs < re_ and cs < ce:
            out[rs:re_, cs:ce] = arr[rs - r0:re_ - r0, cs - c0:ce - c0]
    return out, from_origin(w, n, BM_RES, BM_RES)


def bm(year: int) -> None:
    from rasterio.crs import CRS
    files = bm_tiles(year)
    rad, tr = bm_mosaic(files)
    crs = CRS.from_epsg(4326)
    pop = pop_on_grid(min(year, 2030), tr, rad.shape, crs)
    ok = np.isfinite(rad)
    for lv in LEVELS:
        ids = units_raster(lv, tr, rad.shape, crs, BBOX)
        acc = Acc(len(load_units(lv)), {"rad": 1, "rad_pop": 1, "pop_bm": 1})
        idk = np.where(ok, ids, 0)
        r0 = np.where(ok, rad, 0.0)
        acc.add("rad", idk, r0)
        acc.add("rad_pop", idk, r0 * pop)
        acc.add("pop_bm", idk, np.where(ok, pop, 0.0))
        acc.save(SUMS / f"bm_{year}_{lv}.parquet", code_of(lv))
    rc.log(f"  Black Marble {year}: {len(files)} tiles; unit sums written")


# ── GHSL ─────────────────────────────────────────────────────────────────────────────────────────────────────────
def ghsl() -> None:
    import zipfile
    import rasterio
    accs = {lv: Acc(len(load_units(lv)), {"built_s": 1, "built_v": 1}) for lv in LEVELS}
    for key, pat in GHSL.items():
        for tile in GHSL_TILES:
            url = GHSL_FTP + pat.format(tile=tile)
            z = CACHE / "ghsl" / url.split("/")[-1]
            try:
                download(url, z)
            except Exception as e:  # noqa: BLE001 - ocean tiles do not exist
                add_read("ghsl", {"url": url, "missing": type(e).__name__})
                continue
            add_read("ghsl", {"url": url, "bytes": z.stat().st_size, "sha256": rc.sha256_file(z),
                              "accessed_utc": rc.utc_now()})
            with zipfile.ZipFile(z) as zf:
                tif = next(n for n in zf.namelist() if n.endswith(".tif"))
            with rasterio.open(f"/vsizip/{z}/{tif}") as src:
                a = src.read(1, masked=True).filled(0).astype("float64")
                a[a < 0] = 0
                from rasterio.warp import transform_bounds
                bb = transform_bounds(src.crs, "EPSG:4326", *src.bounds, densify_pts=21)
                for lv in LEVELS:
                    ids = units_raster(lv, src.transform, a.shape, src.crs, bb)
                    accs[lv].add(key, ids, a)
    for lv in LEVELS:
        accs[lv].save(SUMS / f"ghsl_2020_{lv}.parquet", code_of(lv))
    rc.log("  GHSL 2020: unit sums written")


# ── assemble ─────────────────────────────────────────────────────────────────────────────────────────────────────
OLD_POP = ["pop_density", "log_pop_density", "pop_growth_5y"]
OLD_LIGHTS = ["lights_mean", "lights_per_capita", "lights_per_km2", "log_lights_per_capita", "lights_per_built_km2",
              "lights_trend_5y"]
OLD_BLD = ["bld_per_capita", "roof_m2_per_capita", "bld_per_km2", "roof_area_share", "roof_mean_m2", "roof_cv",
           "roof_share_lt40", "roof_share_lt60", "roof_share_gt300", "roof_p50_m2", "roof_p90_m2"]
OLD_LC = ["lc_tree", "lc_shrub", "lc_grass", "lc_crop", "lc_built", "lc_bare", "lc_water", "lc_wetland",
          "lc_mangrove"]
F0_COLS = OLD_POP + OLD_LIGHTS + OLD_BLD + OLD_LC + ["is_kota"]                 # 30: the old 31 minus is_java
F1_COLS = OLD_POP + OLD_LIGHTS                                                   # 9: testA "Population + lights"
AEF_COLS = [f"aef_{c:02d}" for c in range(64)]
F3_EXTRA = ["obt_count", "obt_count_pp", "obt_height", "obt_volume_pp", "obt_dcount_pp_2016_2023",
            "bm_log_popw_rad", "bm_log_rad_pp", "wp_log_density", "ghsl_built_s_pp", "ghsl_built_v_pp"]
F3_COLS = AEF_COLS + F3_EXTRA
assert len(F0_COLS) == 30 and len(F1_COLS) == 9 and len(F3_COLS) == 74


def unit_features(level: str, year: int, aef_year: int | None = None, bm_year: int | None = None,
                  wp_year: int | None = None):
    """F2 and F3 inputs for every unit of a level, from the sums (feature year; Part B passes 2025 or 2027)."""
    import pandas as pd
    aef_year = aef_year or year
    bm_year = bm_year or year
    wp_year = wp_year or year
    u = load_units(level)
    key = "bps" if level == "adm2" else "pcode"
    out = pd.DataFrame({"uid": u["uid"].astype(int), "code": u[key].astype(str), "area_km2": u["area_km2"]})

    def sums(name):
        return pd.read_parquet(SUMS / f"{name}_{level}.parquet").set_index("uid")

    a = sums(f"aef_{aef_year}")
    wv = a[[f"wv_{c:02d}" for c in range(64)]].to_numpy()
    norm = np.linalg.norm(wv, axis=1, keepdims=True)
    with np.errstate(invalid="ignore", divide="ignore"):
        f2 = np.where(norm > 0, wv / norm, np.nan)
    f2 = pd.DataFrame(f2, index=a.index, columns=AEF_COLS)
    out = out.join(f2, on="uid")
    wp = {y: sums(f"worldpop_{y}")["pop"] for y in {wp_year, 2016, 2020, 2023}}
    o23, o16 = sums("obt_2023"), sums("obt_2016")
    pop = out["uid"].map(wp[wp_year])
    out["pop"] = pop
    out["obt_count"] = out["uid"].map(o23["count"])
    out["obt_count_pp"] = out["obt_count"] / out["uid"].map(wp[2023])
    with np.errstate(invalid="ignore", divide="ignore"):
        out["obt_height"] = out["uid"].map(o23["ph"] / o23["presence"].where(o23["presence"] > 0))
    out["obt_volume_pp"] = out["uid"].map(o23["ph"] * OBT_PIX_M2) / out["uid"].map(wp[2023])
    out["obt_dcount_pp_2016_2023"] = out["obt_count_pp"] - out["uid"].map(o16["count"]) / out["uid"].map(wp[2016])
    b = sums(f"bm_{bm_year}")
    with np.errstate(invalid="ignore", divide="ignore"):
        popw = b["rad_pop"] / b["pop_bm"].where(b["pop_bm"] > 0)
    out["bm_log_popw_rad"] = np.log1p(out["uid"].map(popw))
    out["bm_total_rad"] = out["uid"].map(b["rad"])
    out["bm_rad_pp"] = out["bm_total_rad"] / pop
    out["bm_log_rad_pp"] = np.log1p(out["bm_rad_pp"])
    out["wp_log_density"] = np.log(pop / out["area_km2"])
    g = sums("ghsl_2020")
    out["ghsl_built_s_pp"] = out["uid"].map(g["built_s"]) / out["uid"].map(wp[2020])
    out["ghsl_built_v_pp"] = out["uid"].map(g["built_v"]) / out["uid"].map(wp[2020])
    out = out.replace([np.inf, -np.inf], np.nan)
    return out


def assemble(year: int) -> None:
    """F0..F4 for the regencies, for one feature year (2025 for March 2026; 2024 under the fallback)."""
    import pandas as pd
    f = unit_features("adm2", year)
    f0 = pd.read_parquet(VM / "f0" / "features_adm2.parquet")
    f0["bps_code"] = f0["bps_code"].astype(str)
    old_year = min(2025, year + 1)                    # the row the old pipeline paired with the target round
    f0y = f0[f0["year"] == old_year][["bps_code", "is_java"] + F0_COLS].rename(columns={"bps_code": "code"})
    feats = f.merge(f0y, on="code", how="left")
    feats["feature_year"] = year
    feats["f0_row_year"] = old_year
    VM.mkdir(parents=True, exist_ok=True)
    feats.to_parquet(VM / f"features_{year}.parquet")
    miss = {k: int(feats[c].isna().any(axis=1).sum()) for k, c in
            (("F0", F0_COLS), ("F1", F1_COLS), ("F2", AEF_COLS), ("F3", F3_COLS))}
    rc.write_json(VM / f"features_{year}.json", {"feature_year": year, "f0_row_year": old_year,
                                                  "regencies": int(len(feats)), "rows_missing_any": miss,
                                                  "made_utc": rc.utc_now()})
    rc.log(f"  features {year}: {len(feats)} regencies; rows with a missing feature {miss}")


if __name__ == "__main__":
    step = sys.argv[1]
    arg = int(sys.argv[2]) if len(sys.argv) > 2 else None
    fn = {"timing": timing, "restore_f0": restore_f0, "units": units, "worldpop": worldpop, "aef": aef,
          "obt": obt, "bm": bm, "ghsl": ghsl, "assemble": assemble}[step]
    rc.log(f"partA {step} {arg or ''}".strip())
    fn(arg) if arg is not None else fn()
