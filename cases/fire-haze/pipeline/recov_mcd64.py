"""MCD64A1 v061 (MODIS burned area, monthly, 500 m) for the six sinusoidal tiles over the study area, 2001 to the
latest month LAADS holds, into data/raw/shared/mcd64a1/ (other fire-haze tracks use it too).

    python3 -I pipeline/recov_mcd64.py [first_year last_year]

For each year: download the 6 tiles x 12 months of HDF4 from LAADS (one file at a time), write two compact
GeoTIFFs per tile in the tile's own sinusoidal grid,
    compact/<tile>/MCD64A1_<tile>_<year>_burndate.tif   12 bands (Jan..Dec), int16: 0 unburned, 1-366 day of
                                                        burn, -1 unmapped, -2 water, -9 month not in the archive
    compact/<tile>/MCD64A1_<tile>_<year>_qa.tif         12 bands, uint8 QA (bit 0 land, bit 1 valid data), 0 if
                                                        the month is missing
then archive the year's HDF files to the backup bucket (ops/archive-gcs --remove-local). NASA data: no restriction
on use; cite doi:10.5067/MODIS/MCD64A1.061.
"""
from __future__ import annotations

import subprocess
import sys
import time
from pathlib import Path

import numpy as np
import requests
from osgeo import gdal

sys.path.insert(0, str(Path(__file__).resolve().parent))
import recov_common as rc  # noqa: E402

gdal.UseExceptions()
LAADS = "https://ladsweb.modaps.eosdis.nasa.gov/archive/allData/61/MCD64A1"
NAME = "mcd64a1"
ROOT = rc.SHARED / NAME
MONTH_DOY = {False: [1, 32, 60, 91, 121, 152, 182, 213, 244, 274, 305, 335],
             True: [1, 32, 61, 92, 122, 153, 183, 214, 245, 275, 306, 336]}


def leap(y: int) -> bool:
    return y % 4 == 0 and (y % 100 != 0 or y % 400 == 0)


def session() -> requests.Session:
    s = requests.Session()
    tok = rc.env_value("EARTHDATA_TOKEN") or rc.env_value("LAADS_APP_KEY")
    s.headers["Authorization"] = f"Bearer {tok}"
    return s


def listing(s: requests.Session, path: str) -> list[dict]:
    for attempt in range(6):
        try:
            r = requests.get(f"{LAADS}/{path}.json", timeout=120)
            if r.status_code == 404:
                return []
            r.raise_for_status()
            return r.json().get("content", [])
        except Exception as exc:  # noqa: BLE001
            rc.log(f"  listing retry {path}: {type(exc).__name__}")
            time.sleep(20 * (attempt + 1))
    raise RuntimeError(f"listing failed {path}")


def download(s: requests.Session, url: str, dest: Path, size: int) -> None:
    if dest.exists() and dest.stat().st_size == size:
        return
    part = dest.with_name(dest.name + ".part")
    for attempt in range(8):
        try:
            with s.get(url, stream=True, timeout=300, allow_redirects=True) as r:
                r.raise_for_status()
                if "html" in r.headers.get("content-type", ""):
                    raise RuntimeError("got an html page (authorisation?)")
                with open(part, "wb") as f:
                    for chunk in r.iter_content(1 << 20):
                        f.write(chunk)
            if part.stat().st_size == size:
                part.rename(dest)
                return
            raise RuntimeError(f"size {part.stat().st_size} != {size}")
        except Exception as exc:  # noqa: BLE001
            rc.log(f"  retry {attempt + 1} {dest.name}: {type(exc).__name__} {str(exc)[:120]}")
            time.sleep(15 * (attempt + 1))
    raise RuntimeError(f"download failed {url}")


def sds(path: Path, name: str) -> str:
    info = gdal.Info(str(path), format="json")
    for k, v in info["metadata"].get("SUBDATASETS", {}).items():
        if k.endswith("_NAME") and v.endswith(f'"{name}"') or (k.endswith("_NAME") and v.endswith(f":{name}")):
            return v
    raise RuntimeError(f"no subdataset {name} in {path.name}")


def compact_year(year: int, files: dict) -> None:
    for tile in rc.MCD_TILES:
        out_bd = ROOT / "compact" / tile / f"MCD64A1_{tile}_{year}_burndate.tif"
        out_qa = ROOT / "compact" / tile / f"MCD64A1_{tile}_{year}_qa.tif"
        if out_bd.exists() and out_qa.exists():
            continue
        out_bd.parent.mkdir(parents=True, exist_ok=True)
        bd = np.full((12, 2400, 2400), -9, dtype="int16")
        qa = np.zeros((12, 2400, 2400), dtype="uint8")
        gt = proj = None
        for m in range(12):
            p = files.get((tile, m))
            if p is None:
                continue
            ds = gdal.Open(sds(p, "Burn Date"))
            bd[m] = ds.ReadAsArray().astype("int16")
            gt, proj = ds.GetGeoTransform(), ds.GetProjection()
            ds = None
            ds = gdal.Open(sds(p, "QA"))
            qa[m] = ds.ReadAsArray().astype("uint8")
            ds = None
        if gt is None:
            continue
        drv = gdal.GetDriverByName("GTiff")
        for arr, out, typ in ((bd, out_bd, gdal.GDT_Int16), (qa, out_qa, gdal.GDT_Byte)):
            tmp = out.with_name(out.name + ".tmp.tif")
            o = drv.Create(str(tmp), 2400, 2400, 12, typ,
                           ["COMPRESS=DEFLATE", "PREDICTOR=2", "TILED=YES", "ZLEVEL=6"])
            o.SetGeoTransform(gt)
            o.SetProjection(proj)
            for m in range(12):
                b = o.GetRasterBand(m + 1)
                b.WriteArray(arr[m])
                b.SetDescription(f"{year}-{m + 1:02d}")
            o.FlushCache()
            o = None
            tmp.rename(out)


def archive(path: Path) -> None:
    rel = path.relative_to(rc.REPO)
    r = subprocess.run(["ops/archive-gcs", "--remove-local", str(rel)], cwd=rc.REPO, capture_output=True, text=True)
    rc.log(f"  archive {rel}: rc={r.returncode} {r.stdout.strip().splitlines()[-1] if r.stdout.strip() else ''}"
           f" {r.stderr.strip()[-300:]}")
    if r.returncode != 0:
        raise RuntimeError(f"archive failed for {rel}")


def main() -> None:
    y0, y1 = (int(sys.argv[1]), int(sys.argv[2])) if len(sys.argv) > 2 else (2001, 2026)
    state = rc.claim_shared(NAME, wait_s=0)
    if state == "done":
        rc.log("mcd64a1 already complete")
        return
    if state == "busy" and not (ROOT / "recovery_track_owner").exists():
        rc.log("another track is downloading mcd64a1; waiting is the caller's job")
        return
    (ROOT).mkdir(parents=True, exist_ok=True)
    (ROOT / "recovery_track_owner").write_text(rc.utc_now() + "\n")
    s = session()
    man_path = ROOT / "manifest.json"
    import json
    man = json.loads(man_path.read_text()) if man_path.exists() else {
        "dataset": "MCD64A1 v061 MODIS/Terra+Aqua Burned Area Monthly L3 Global 500 m SIN Grid",
        "doi": "10.5067/MODIS/MCD64A1.061", "licence": "NASA open data, no restriction; cite the DOI",
        "source": LAADS, "tiles": list(rc.MCD_TILES), "years": {}, "missing": []}
    ok = False
    try:
        for year in range(y0, y1 + 1):
            if str(year) in man["years"] and man["years"][str(year)].get("compact"):
                continue
            hdf_dir = ROOT / "hdf" / str(year)
            files = {}
            months_present = []
            doys = {int(c["name"]) for c in listing(s, str(year)) if c["name"].isdigit()}
            for m, doy in enumerate(MONTH_DOY[leap(year)]):
                if doy not in doys:
                    continue
                content = listing(s, f"{year}/{doy:03d}")
                got = 0
                for c in content:
                    nm = c["name"]
                    parts = nm.split(".")
                    if len(parts) > 3 and parts[2] in rc.MCD_TILES and nm.endswith(".hdf"):
                        dest = hdf_dir / nm
                        download(s, c["downloadsLink"], dest, int(c["size"]))
                        files[(parts[2], m)] = dest
                        got += 1
                if got:
                    months_present.append(m + 1)
                if got < len(rc.MCD_TILES):
                    man["missing"].append({"year": year, "month": m + 1, "tiles_found": got})
            rc.log(f"{year}: {len(files)} files, months {months_present}")
            compact_year(year, files)
            man["years"][str(year)] = {"months": months_present, "files": len(files), "compact": True,
                                       "hdf_names": sorted(p.name for p in files.values()),
                                       "retrieved": rc.utc_now()}
            rc.write_json(man_path, man)
            if hdf_dir.exists():
                archive(hdf_dir)
                man["years"][str(year)]["hdf_archived_to"] = (
                    f"gs://raw-data-open-study/research-vm/{hdf_dir.relative_to(rc.REPO)}")
                rc.write_json(man_path, man)
        ok = True
    finally:
        last = max(int(y) for y in man["years"]) if man["years"] else None
        rc.release_shared(NAME, ok, note=f"years {y0}-{last}, months per year in manifest.json")
        rc.log("finished" if ok else "stopped with an error")


if __name__ == "__main__":
    main()
