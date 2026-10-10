"""Shared helpers for the six /learn/satellites/ demo builds.

Every demo script imports this module. It keeps the rules the builds share in one place:

- where things go: raw downloads in $ATLAS_HOME/raw/<demo>, page files in $ATLAS_HOME/out/<slug>/,
  each demo's manifest entry in $ATLAS_HOME/out/meta/<slug>.json (make_manifest.py joins them);
- the disk guard: every download first checks that at least MIN_FREE_MB would stay free;
- credentials: the Earthdata token is read from ~/demo-lab/.env and never printed or written out;
  Planetary Computer reads use anonymous SAS tokens;
- image writing: value grids are lossless (exact numbers for the page's hover), display images lossy.
"""
from __future__ import annotations

import base64
import hashlib
import json
import math
import os
import shutil
import sys
import time
from pathlib import Path

import numpy as np
from PIL import Image

HOME = Path(os.environ.get("ATLAS_HOME", Path.home() / "atlas-demos"))
RAW = HOME / "raw"
OUT = HOME / "out"
META = OUT / "meta"
MIN_FREE_MB = 300
ENV_FILE = Path(os.environ.get("ATLAS_ENV_FILE", Path.home() / "demo-lab" / ".env"))
PC_STAC = "https://planetarycomputer.microsoft.com/api/stac/v1"
PC_SAS = "https://planetarycomputer.microsoft.com/api/sas/v1/token"
AS_OF = "2026-10-10"
UA = {"User-Agent": "openstudy-atlas-demos/1.0 (+https://openstudy.id)"}


def log(*a):
    print(time.strftime("%H:%M:%S"), *a, flush=True)


# ---------------------------------------------------------------- folders and the disk guard

def raw_dir(demo: str) -> Path:
    p = RAW / demo
    p.mkdir(parents=True, exist_ok=True)
    return p


def out_dir(slug: str, clean: bool = True) -> Path:
    """The demo's page folder; emptied first so it holds exactly what this build wrote."""
    p = OUT / slug
    if clean and p.exists():
        shutil.rmtree(p)
    p.mkdir(parents=True, exist_ok=True)
    META.mkdir(parents=True, exist_ok=True)
    return p


def free_mb(path: Path = HOME) -> float:
    path.mkdir(parents=True, exist_ok=True)
    return shutil.disk_usage(path).free / 1e6


def ensure_space(need_mb: float, what: str = "") -> None:
    """Stop before a download that would leave less than MIN_FREE_MB free."""
    free = free_mb()
    log(f"disk: {free:.0f} MB free; {what} needs about {need_mb:.0f} MB")
    if free - need_mb < MIN_FREE_MB:
        sys.exit(f"STOP: {what} would leave {free - need_mb:.0f} MB free (< {MIN_FREE_MB} MB). "
                 "Free space first; nothing was downloaded.")


def remove_raw(demo: str) -> None:
    p = RAW / demo
    if p.exists():
        shutil.rmtree(p)
        log(f"removed raw downloads of {demo}; {free_mb():.0f} MB free")


# ---------------------------------------------------------------- credentials

def earthdata_token() -> str:
    """The NASA Earthdata bearer token from the VM's .env. Never print or store it."""
    names = ("EARTHDATA_TOKEN", "EDL_TOKEN", "NASA_EARTHDATA_TOKEN")
    if os.environ.get("EARTHDATA_TOKEN"):
        return os.environ["EARTHDATA_TOKEN"].strip()
    for line in ENV_FILE.read_text().splitlines():
        line = line.strip()
        if "=" not in line or line.startswith("#"):
            continue
        k, v = line.split("=", 1)
        k = k.strip().removeprefix("export ").strip()
        if k in names:
            return v.strip().strip('"').strip("'")
    sys.exit(f"no Earthdata token ({' / '.join(names)}) in {ENV_FILE}")


_SAS: dict[str, tuple[str, float]] = {}


def pc_token(collection: str) -> str:
    import requests
    tok, exp = _SAS.get(collection, ("", 0.0))
    if tok and exp - time.time() > 300:
        return tok
    r = requests.get(f"{PC_SAS}/{collection}", headers=UA, timeout=60)
    r.raise_for_status()
    j = r.json()
    tok = j["token"]
    # msft:expiry is ISO time; assume 45 min when it cannot be parsed
    _SAS[collection] = (tok, time.time() + 2700)
    return tok


def pc_sign(href: str, collection: str) -> str:
    return f"{href}{'&' if '?' in href else '?'}{pc_token(collection)}"


def pc_item(collection: str, item_id: str) -> dict:
    import requests
    r = requests.get(f"{PC_STAC}/collections/{collection}/items/{item_id}", headers=UA, timeout=60)
    r.raise_for_status()
    return r.json()


def http_get(url: str, headers: dict | None = None, timeout: int = 120) -> bytes:
    import requests
    h = dict(UA)
    h.update(headers or {})
    r = requests.get(url, headers=h, timeout=timeout)
    r.raise_for_status()
    return r.content


def download(url: str, dest: Path, *, bytes_expected: int | None = None, md5_b64: str | None = None,
             headers: dict | None = None, what: str = "", approx_mb: float | None = None) -> Path:
    """Stream a file to dest after the disk check; verify size and md5 when given."""
    import requests
    if dest.exists() and (bytes_expected is None or dest.stat().st_size == bytes_expected):
        log(f"have {dest.name}")
        return dest
    need = (bytes_expected / 1e6 if bytes_expected else (approx_mb or 50)) * 1.02
    ensure_space(need, what or dest.name)
    h = dict(UA)
    h.update(headers or {})
    tmp = dest.with_suffix(dest.suffix + ".part")
    md5 = hashlib.md5()
    n = 0
    t0 = time.time()
    with requests.get(url, headers=h, stream=True, timeout=300, allow_redirects=True) as r:
        r.raise_for_status()
        with open(tmp, "wb") as f:
            for chunk in r.iter_content(1 << 20):
                f.write(chunk)
                md5.update(chunk)
                n += len(chunk)
    if bytes_expected is not None and n != bytes_expected:
        tmp.unlink(missing_ok=True)
        sys.exit(f"{dest.name}: got {n} bytes, expected {bytes_expected}")
    if md5_b64 is not None:
        got = base64.b64encode(md5.digest()).decode()
        if got != md5_b64:
            tmp.unlink(missing_ok=True)
            sys.exit(f"{dest.name}: md5 {got} does not match {md5_b64}")
    tmp.rename(dest)
    log(f"downloaded {dest.name}: {n / 1e6:.1f} MB in {time.time() - t0:.0f} s"
        + (" (md5 ok)" if md5_b64 else ""))
    return dest


# ---------------------------------------------------------------- geometry

def utm_box_lonlat(crs: str, x: tuple[float, float], y: tuple[float, float]) -> dict:
    """The lon/lat box covering a projected box (corners and edge midpoints)."""
    from pyproj import Transformer
    t = Transformer.from_crs(crs, "EPSG:4326", always_xy=True)
    xs = np.linspace(x[0], x[1], 9)
    ys = np.linspace(y[0], y[1], 9)
    px = np.concatenate([xs, xs, np.full(9, x[0]), np.full(9, x[1])])
    py = np.concatenate([np.full(9, y[0]), np.full(9, y[1]), ys, ys])
    lon, lat = t.transform(px, py)
    return {"west": round(float(lon.min()), 5), "east": round(float(lon.max()), 5),
            "south": round(float(lat.min()), 5), "north": round(float(lat.max()), 5)}


def pixel_lonlat(crs: str, x0: float, y0: float, px: float, col: float, row: float) -> tuple[float, float]:
    """Lon/lat of a pixel centre in a north-up projected grid with top-left corner (x0, y0)."""
    from pyproj import Transformer
    t = Transformer.from_crs(crs, "EPSG:4326", always_xy=True)
    lon, lat = t.transform(x0 + (col + 0.5) * px, y0 - (row + 0.5) * px)
    return round(float(lon), 5), round(float(lat), 5)


def block_mean(a: np.ndarray, f: int) -> np.ndarray:
    h, w = a.shape[:2]
    return a[: h - h % f, : w - w % f].reshape(h // f, f, w // f, f, *a.shape[2:]).mean(axis=(1, 3))


# ---------------------------------------------------------------- images

def to_u8(a: np.ndarray) -> np.ndarray:
    return np.clip(np.round(a), 0, 255).astype(np.uint8)


def save_lossless(arr: np.ndarray, path: Path) -> Path:
    """A value grid: 8-bit L or RGB, lossless (WebP or PNG by suffix); verified to decode exactly."""
    img = Image.fromarray(arr)
    if path.suffix == ".webp":
        img.save(path, "WEBP", lossless=True, quality=100, method=6, exact=True)
    else:
        img.save(path, "PNG", optimize=True)
    back = np.asarray(Image.open(path))
    if arr.ndim == 2 and back.ndim == 3:   # WebP has no grey mode: it stores R = G = B
        if not (np.array_equal(back[..., 0], back[..., 1]) and np.array_equal(back[..., 0], back[..., 2])):
            sys.exit(f"{path.name}: grey channels differ")
        back = back[..., 0]
    if back.shape != arr.shape or not np.array_equal(back, arr):
        sys.exit(f"{path.name}: lossless round trip failed")
    return path


def save_display(arr: np.ndarray, path: Path, quality: int = 82) -> Path:
    """A picture for the eye: lossy WebP or JPEG by suffix, PNG kept lossless (for alpha)."""
    img = Image.fromarray(arr)
    if path.suffix == ".webp":
        img.save(path, "WEBP", quality=quality, method=6)
    elif path.suffix in (".jpg", ".jpeg"):
        img.save(path, "JPEG", quality=quality, optimize=True, progressive=True)
    else:
        img.save(path, "PNG", optimize=True)
    return path


def ramp(values: np.ndarray, stops: list[tuple[float, tuple[int, int, int]]]) -> np.ndarray:
    """Piecewise-linear colour ramp; stops are (value, (r, g, b)) in increasing value order."""
    v = np.asarray(values, dtype=np.float64)
    xs = np.array([s[0] for s in stops])
    out = np.zeros(v.shape + (3,), dtype=np.float64)
    for c in range(3):
        out[..., c] = np.interp(v, xs, [s[1][c] for s in stops])
    return to_u8(out)


def file_entry(path: Path, what: str, **extra) -> dict:
    e = {"file": path.name, "bytes": path.stat().st_size, "what": what}
    if path.suffix in (".png", ".webp", ".jpg", ".jpeg"):
        with Image.open(path) as im:
            e["size_px"] = [im.width, im.height]
            e["mode"] = im.mode
    e.update(extra)
    return e


def write_json(path: Path, obj, compact: bool = False) -> Path:
    with open(path, "w") as f:
        if compact:
            json.dump(obj, f, separators=(",", ":"), ensure_ascii=False)
        else:
            json.dump(obj, f, indent=1, ensure_ascii=False)
            f.write("\n")
    return path


def write_meta(slug: str, meta: dict) -> Path:
    """Write the demo's manifest entry, adding the size of every file in its output folder."""
    d = OUT / slug
    meta["folder"] = f"/learn/atlas/{slug}/"
    meta["total_bytes"] = sum(f["bytes"] for f in meta["files"])
    on_disk = sorted(p.name for p in d.iterdir() if p.is_file())
    listed = sorted(f["file"] for f in meta["files"])
    if on_disk != listed:
        sys.exit(f"{slug}: files listed {listed} differ from the folder {on_disk}")
    p = write_json(META / f"{slug}.json", meta)
    log(f"{slug}: {len(listed)} files, {meta['total_bytes'] / 1e3:.0f} KB")
    return p


def tile_sensing_time(item: dict, collection: str) -> str:
    """When the satellite actually passed over this tile: SENSING_TIME in the granule's MTD_TL.xml.

    A Sentinel-2 item's `datetime` is the start of the whole datatake, which can be thousands of
    kilometres up the track (for the Bali tiles, about 25 minutes earlier). The page gives the time
    the place itself was recorded, so it reads the tile's own metadata. Returns ISO 8601 UTC with a
    trailing Z, to the second.
    """
    import re
    xml = http_get(pc_sign(item["assets"]["granule-metadata"]["href"], collection)).decode("utf-8", "replace")
    m = re.search(r"<SENSING_TIME[^>]*>\s*([0-9T:.\-]+)Z?\s*</SENSING_TIME>", xml)
    if not m:
        sys.exit(f"no SENSING_TIME in the granule metadata of {item.get('id')}")
    return m.group(1).split(".")[0] + "Z"


def local_time(iso: str, hours: float = 8, zone: str = "WITA") -> str:
    """'2026-09-13T02:15:31Z' -> '10:15 WITA (UTC+8), 13 September 2026' (computed, never typed)."""
    import datetime as dt
    t = dt.datetime.fromisoformat(iso.replace("Z", "+00:00")) + dt.timedelta(hours=hours)
    return f"{t:%H:%M} {zone} (UTC+{hours:g}), {t.day} {t:%B %Y}"


def solar_time(iso: str, lon: float) -> str:
    """Local mean solar time at a longitude: UTC + lon / 15 hours."""
    import datetime as dt
    t = dt.datetime.fromisoformat(iso.replace("Z", "+00:00")) + dt.timedelta(hours=lon / 15)
    return f"{t:%H:%M}"


def num(value, unit: str, what: str, **extra) -> dict:
    d = {"value": value, "unit": unit, "what": what}
    d.update(extra)
    return d


def rnd(x, n=3):
    return None if x is None or (isinstance(x, float) and math.isnan(x)) else round(float(x), n)


# ---------------------------------------------------------------- remote rasters (COG / JP2 windows)

GDAL_HTTP = dict(GDAL_DISABLE_READDIR_ON_OPEN="EMPTY_DIR", GDAL_HTTP_MULTIRANGE="YES",
                 GDAL_HTTP_MERGE_CONSECUTIVE_RANGES="YES", GDAL_HTTP_MAX_RETRY="5",
                 GDAL_HTTP_RETRY_DELAY="2", CPL_VSIL_CURL_ALLOWED_EXTENSIONS=".tif,.tiff,.jp2,.TIF",
                 VSI_CACHE="TRUE", GDAL_CACHEMAX=256)


def read_window(href: str, x: tuple[float, float], y: tuple[float, float], expect_px: float | None = None):
    """Read the pixels of a raster (URL or path) inside a projected box, without resampling.

    Returns (array, info) where info has the CRS, the pixel size, the window and the grid origin.
    The box must sit on the raster's own grid (it does for every crop in scenes.json)."""
    import rasterio
    from rasterio.windows import from_bounds
    with rasterio.Env(**GDAL_HTTP):
        with rasterio.open(href) as ds:
            t = ds.transform
            px = t.a
            if expect_px is not None and abs(px - expect_px) > 1e-6:
                sys.exit(f"pixel size {px} is not {expect_px}")
            w = from_bounds(x[0], y[0], x[1], y[1], transform=t)
            col, row = w.col_off, w.row_off
            if abs(col - round(col)) > 1e-6 or abs(row - round(row)) > 1e-6:
                sys.exit(f"box is not on the grid: col {col}, row {row}")
            w = w.round_offsets().round_lengths()
            a = ds.read(1, window=w, boundless=False)
            info = {"crs": str(ds.crs), "pixel_m": px, "col": int(w.col_off), "row": int(w.row_off),
                    "width": int(w.width), "height": int(w.height), "origin": [t.c, t.f],
                    "nodata": ds.nodata, "dtype": str(ds.dtypes[0])}
    return a, info


def s2_metadata(xml: bytes, level: str) -> dict:
    """Scale and offset from MTD_MSIL1C.xml or MTD_MSIL2A.xml, read rather than assumed."""
    import xml.etree.ElementTree as ET
    root = ET.fromstring(xml)

    def first(tag):
        for el in root.iter():
            if el.tag.split("}")[-1] == tag:
                return el
        return None

    band_names = {}
    for el in root.iter():
        if el.tag.split("}")[-1] == "Spectral_Information":
            pb = el.get("physicalBand")  # "B2", "B8A": named like the assets, "B02", "B8A"
            band_names[el.get("bandId")] = f"B0{pb[1:]}" if len(pb) == 2 else pb
    out = {"band_names": band_names}
    if level == "L2A":
        out["quantification"] = float(first("BOA_QUANTIFICATION_VALUE").text)
        out["aot_quantification"] = float(first("AOT_QUANTIFICATION_VALUE").text)
        tag = "BOA_ADD_OFFSET"
    else:
        out["quantification"] = float(first("QUANTIFICATION_VALUE").text)
        tag = "RADIO_ADD_OFFSET"
        u = first("U")
        out["U"] = float(u.text) if u is not None else None
    offs = {}
    for el in root.iter():
        if el.tag.split("}")[-1] == tag:
            offs[band_names.get(el.get("band_id"), el.get("band_id"))] = float(el.text)
    out["offsets"] = offs
    pb = first("PROCESSING_BASELINE")
    out["processing_baseline"] = pb.text if pb is not None else None
    doi = first("PRODUCT_DOI")
    out["product_doi"] = doi.text if doi is not None else None
    for tag2 in ("PRODUCT_URI", "PRODUCT_START_TIME", "SPACECRAFT_NAME", "SENSING_ORBIT_NUMBER",
                 "SENSING_ORBIT_DIRECTION"):
        el = first(tag2)
        out[tag2.lower()] = el.text if el is not None else None
    return out
