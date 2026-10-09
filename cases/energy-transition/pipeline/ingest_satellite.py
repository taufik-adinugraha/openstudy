"""Satellite and derived layers: TROPOMI NO2 monthly means (KNMI/TEMIS), mine footprints (Xu et al. 2026),
solar farms (TransitionZero TZ-SAM), flare sites (World Bank), and province boundaries (geoBoundaries).

Loads and crops only. The NO2 grids are kept as served (gzip ASCII) and cropped to the Indonesian
window into one array; nothing here computes a source value or a check.

    uv run python pipeline/ingest_satellite.py [no2|mines|solar|flaring|boundaries]...
"""

from __future__ import annotations

import gzip
import json
import sys
import zipfile

import numpy as np
import pandas as pd
import requests

import config
import util
from provinces import code as prov_code

OUT = config.DATA / "satellite"
ZENODO_UA = {"User-Agent": "curl/8.7.1"}    # Zenodo refuses browser-like agents with 403; curl's own works


def _months():
    y, m = config.TEMIS_NO2["first"]
    while True:
        yield y, m
        m += 1
        if m == 13:
            y, m = y + 1, 1


def _parse_temis(raw: bytes) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """The global 0.125-degree grid from TEMIS's ASCII format, cropped to the Indonesian window."""
    text = gzip.decompress(raw).decode("ascii")
    lines = text.splitlines()
    head = "\n".join(lines[:4])
    if "0.125 degree" not in head or "units: 1e13 molecules/cm2" not in head:
        raise SystemExit(f"TEMIS header changed: {head!r}")
    lon = -179.9375 + 0.125 * np.arange(2880)
    rows, lats, cur = [], [], None
    for line in lines[4:]:
        if line.startswith("lat="):
            if cur is not None:
                rows.append(cur)
            lats.append(float(line.split("=")[1]))
            cur = []
            continue
        cur.extend(int(line[k:k + 4]) for k in range(0, len(line), 4) if line[k:k + 4].strip())
    rows.append(cur)
    grid = np.asarray(rows, dtype="float32")
    if grid.shape != (1440, 2880):
        raise SystemExit(f"TEMIS grid shape {grid.shape}, expected (1440, 2880)")
    grid[grid == config.TEMIS_NO2["undef"]] = np.nan
    lat = np.asarray(lats)
    w = config.TEMIS_NO2["window"]
    li = (lat >= w["lat"][0]) & (lat <= w["lat"][1])
    lo = (lon >= w["lon"][0]) & (lon <= w["lon"][1])
    return grid[np.ix_(li, lo)], lat[li], lon[lo]


def load_no2() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    cube, months, lat, lon = [], [], None, None
    for y, m in _months():
        url = config.TEMIS_NO2["url"].format(y=y, m=m)
        dest = config.RAW / "temis" / f"no2_{y}{m:02d}.asc.gz"
        if not dest.exists():
            r = requests.head(url, headers=util.UA, timeout=60)
            if r.status_code == 404 or r.status_code == 403:
                print(f"  [no2] stops before {y}-{m:02d} (HTTP {r.status_code})")
                break
            util.download(url, dest, min_bytes=100_000)
        g, la, lo = _parse_temis(dest.read_bytes())
        if lat is None:
            lat, lon = la, lo
        cube.append(g)
        months.append(f"{y}-{m:02d}")
    arr = np.stack(cube)
    np.savez_compressed(OUT / "no2_temis_indonesia.npz", no2=arr, months=np.array(months), lat=lat, lon=lon)
    (OUT / "no2_meta.json").write_text(json.dumps({
        "product": "TEMIS monthly mean tropospheric NO2 from TROPOMI, version 1.0",
        "units": config.TEMIS_NO2["units"], "cell_deg": config.TEMIS_NO2["cell_deg"],
        "months": [months[0], months[-1]], "n_months": len(months), "shape": list(arr.shape),
        "valid_share": float(np.isfinite(arr).mean())}, indent=1))
    print(f"  [no2] {len(months)} months {months[0]}..{months[-1]}, grid {arr.shape[1]}x{arr.shape[2]}, "
          f"valid {np.isfinite(arr).mean():.1%}")


def load_mines() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    rec = util.get_json(f"https://zenodo.org/api/records/{config.XU_MINES['zenodo']}",
                        config.RAW / "mines" / f"zenodo_{config.XU_MINES['zenodo']}.json")
    f = next(x for x in rec["files"] if x["key"] == config.XU_MINES["file"])
    z = util.download(f["links"]["self"], config.RAW / "mines" / config.XU_MINES["file"], headers=ZENODO_UA,
                      min_bytes=1_000_000)
    with zipfile.ZipFile(z) as zz:
        names = zz.namelist()
    (OUT / "mines_zip_listing.json").write_text(json.dumps(names, indent=1))
    print(f"  [mines] {len(names)} files in the archive: {names[:8]}")
    # the archive's layout is read on first use (layers.py), after this listing is recorded


def load_solar() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    rec = util.get_json(f"https://zenodo.org/api/records/{config.TZSAM['zenodo']}",
                        config.RAW / "tzsam" / f"zenodo_{config.TZSAM['zenodo']}.json")
    f = next(x for x in rec["files"] if x["key"] == config.TZSAM["file"])
    dest = util.download(f["links"]["self"], config.RAW / "tzsam" / config.TZSAM["file"], headers=ZENODO_UA,
                         min_bytes=1_000_000)
    df = pd.read_csv(dest, low_memory=False)
    cols = {c.lower(): c for c in df.columns}
    ccol = next((cols[c] for c in ("country", "country_name", "iso3", "iso_a3") if c in cols), None)
    if ccol is None:
        raise SystemExit(f"TZ-SAM: no country column among {list(df.columns)[:30]}")
    idn = df[df[ccol].astype(str).str.upper().isin({"INDONESIA", "IDN"})].copy()
    idn.to_parquet(OUT / "tzsam_indonesia.parquet", index=False)
    print(f"  [solar] TZ-SAM Q1 2024: {len(idn)} Indonesian polygons (of {len(df):,}); columns {list(df.columns)[:20]}")


def load_flaring() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    x = util.download(config.FLARING, config.RAW / "flaring" / "flare_sites_2012_2025.xlsx", min_bytes=100_000)
    sheets = pd.read_excel(x, sheet_name=None)
    listing = {k: list(v.columns)[:40] for k, v in sheets.items()}
    (OUT / "flaring_sheets.json").write_text(json.dumps(listing, indent=1, default=str))
    keep = []
    for name, df in sheets.items():
        ccol = next((c for c in df.columns if str(c).strip().lower() in ("country", "country name")), None)
        if ccol is None:
            continue
        sub = df[df[ccol].astype(str).str.strip().str.lower().eq("indonesia")].copy()
        if len(sub):
            sub.insert(0, "sheet", name)
            keep.append(sub)
    if not keep:
        raise SystemExit(f"flaring: no Indonesian rows found; sheets {listing}")
    out = pd.concat(keep, ignore_index=True)
    out.columns = [str(c) for c in out.columns]
    out.to_parquet(OUT / "flaring_indonesia.parquet", index=False)
    print(f"  [flaring] {len(out)} Indonesian rows from sheets {sorted(set(out['sheet']))}")


def load_boundaries() -> None:
    dest = util.download(config.ADM1, config.RAW / "boundaries" / "geoBoundaries-IDN-ADM1.geojson", min_bytes=100_000)
    gj = json.loads(dest.read_text())
    names = sorted(f["properties"].get("shapeName") for f in gj["features"])
    unmatched = [n for n in names if prov_code(n) is None]
    print(f"  [boundaries] ADM1: {len(names)} provinces; unmatched names: {unmatched}")
    if unmatched:
        raise SystemExit("add the spellings above to provinces.ALIASES before going on")


STEPS = {"no2": load_no2, "mines": load_mines, "solar": load_solar, "flaring": load_flaring,
         "boundaries": load_boundaries}

if __name__ == "__main__":
    for step in (sys.argv[1:] or list(STEPS)):
        STEPS[step]()
