"""Shared inputs for the fire-haze revamp tracks, fetched by the land track (measurements TN-1 to TN-3) into
data/raw/shared/<name>/, with <name>.downloading beside it while in progress and <name>.done when complete.

    python3 -I pipeline/land_fetch_shared.py viirs_snpp | peatgrids | s2_burned_area | mcd64a1

- viirs_snpp: the case's cleaned VIIRS S-NPP detections (fires.parquet: low confidence, non-vegetation types and the
  static mask removed by ingest_fires.clean), 2012-01-20 to 2026-08-30, restored unchanged from the backup bucket.
- peatgrids: PEATGRIDS peat thickness, 1 km (Widyastuti et al. 2025, CC BY 4.0, doi:10.5281/zenodo.12559239), the
  case's own copy from the bucket, checked against Zenodo's md5.
- s2_burned_area: Sentinel-2 burned area, CC BY 4.0: Zenodo 19104282 (Gaveau, Descals and Salim 2026, annual maps
  2019-2024) and Zenodo 4551243 (Gaveau et al. 2021, the 2019 map). Zips as published, md5-checked.
- mcd64a1: MODIS MCD64A1 v061 monthly burned area, the six sinusoidal tiles over 95-119 E (h27-h29, v08-v09), January
  2001 to the latest month NASA has. Each granule's Burn Date layer is kept unchanged as a compressed GeoTIFF in the
  tile's own sinusoidal grid; the HDF is deleted after. Two downloads at a time (the VM's rule).

Credentials are read from the repository's .env and passed to curl on stdin, never printed or logged.
"""
import hashlib
import json
import os
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path

CASE = Path(__file__).resolve().parents[1]
REPO = CASE.parents[1]
SHARED = CASE / "data" / "raw" / "shared"
RCLONE = ["--gcs-service-account-file", str(Path.home() / ".config/gcp/openstudy-backup.json"), "--gcs-bucket-policy-only"]
BUCKET = ":gcs:raw-data-open-study/cases/fire-haze/data"
TILES = ("h27v08", "h27v09", "h28v08", "h28v09", "h29v08", "h29v09")
CMR = "https://cmr.earthdata.nasa.gov/search/granules.json"


def now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def log(msg: str) -> None:
    print(f"{now()} {msg}", flush=True)


def env(key: str) -> str:
    for line in (REPO / ".env").read_text().splitlines():
        if line.strip().startswith(f"{key}="):
            return line.split("=", 1)[1].strip().strip('"').strip("'")
    raise SystemExit(f"{key} not in .env")


def md5(path: Path) -> str:
    h = hashlib.md5()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def finish(name: str, readme: str, manifest: dict) -> None:
    (SHARED / name / "README.md").write_text(readme)
    (SHARED / name / "manifest.json").write_text(json.dumps(manifest, indent=1))
    (SHARED / f"{name}.done").write_text(f"land track, completed {now()}\n")
    (SHARED / f"{name}.downloading").unlink(missing_ok=True)
    log(f"{name}: done")


def viirs_snpp() -> None:
    d = SHARED / "viirs_snpp"
    d.mkdir(parents=True, exist_ok=True)
    subprocess.run(["rclone", "copyto", f"{BUCKET}/fires.parquet", str(d / "fires.parquet"), *RCLONE], check=True)
    finish("viirs_snpp", README_VIIRS, {"fires.parquet": {"md5": md5(d / "fires.parquet"), "rows": 2678059,
                                                          "from": "2012-01-20", "to": "2026-08-30",
                                                          "source": f"{BUCKET}/fires.parquet", "restored": now()}})


def peatgrids() -> None:
    d = SHARED / "peatgrids"
    d.mkdir(parents=True, exist_ok=True)
    f = d / "global_peatThickness_v1.tif"
    subprocess.run(["rclone", "copyto", f"{BUCKET}/raw/static/global_peatThickness_v1.tif", str(f), *RCLONE], check=True)
    want = "07569f1d1b938cae87d231859441e323"          # Zenodo 12559239's md5 for this file
    have = md5(f)
    if have != want:
        raise SystemExit("PEATGRIDS md5 mismatch")
    finish("peatgrids", README_PEAT, {"global_peatThickness_v1.tif": {"md5": have, "zenodo_md5": want,
                                                                       "doi": "10.5281/zenodo.12559239", "licence": "CC BY 4.0",
                                                                       "restored": now()}})


def s2_burned_area() -> None:
    man = {}
    for rec in ("19104282", "4551243"):
        d = SHARED / "s2_burned_area" / f"zenodo_{rec}"
        d.mkdir(parents=True, exist_ok=True)
        meta = json.loads(subprocess.run(["curl", "-sS", "--max-time", "60", f"https://zenodo.org/api/records/{rec}"],
                                         capture_output=True, text=True, check=True).stdout)
        (d / "record.json").write_text(json.dumps(meta, indent=1))
        for f in meta["files"]:
            dest = d / f["key"]
            want = f["checksum"].split(":", 1)[1]
            for _ in range(6):
                if dest.exists() and md5(dest) == want:
                    break
                subprocess.run(["curl", "-sS", "-L", "-C", "-", "--max-time", "1800", "-o", str(dest), f["links"]["self"]])
            ok = dest.exists() and md5(dest) == want
            man[f"zenodo_{rec}/{f['key']}"] = {"md5": want, "verified": ok, "bytes": dest.stat().st_size if dest.exists() else 0,
                                               "doi": meta.get("doi"), "licence": (meta["metadata"].get("license") or {}).get("id")}
            log(f"s2 {rec}/{f['key']}: {'ok' if ok else 'MISMATCH'}")
    if not all(v["verified"] for v in man.values()):
        raise SystemExit("s2_burned_area: a file failed its checksum")
    finish("s2_burned_area", README_S2, man)


def cmr_granules() -> list[dict]:
    """Every MCD64A1 v061 granule on the six tiles, from CMR (public search, no credentials)."""
    out, after = [], None
    while True:
        cmd = ["curl", "-sS", "--max-time", "120", "-D", "-"]
        if after:
            cmd += ["-H", f"CMR-Search-After: {after}"]
        cmd.append(f"{CMR}?short_name=MCD64A1&version=061&bounding_box=95,-9.1,119,6.1"
                   f"&temporal=2001-01-01T00:00:00Z,2026-12-31T23:59:59Z&page_size=2000&sort_key=start_date")
        r = subprocess.run(cmd, capture_output=True, text=True, check=True).stdout   # text mode turns \r\n into \n
        head, body = r.split("\n\n", 1)
        while body.startswith("HTTP/"):                     # a 100-continue or redirect block before the body
            head, body = body.split("\n\n", 1)
        entries = json.loads(body)["feed"]["entry"]
        for e in entries:
            name = e["producer_granule_id"] if "producer_granule_id" in e else e["title"]
            tile = next((t for t in TILES if f".{t}." in name), None)
            if tile is None:
                continue
            url = next((l["href"] for l in e["links"] if l["href"].endswith(".hdf") and l["href"].startswith("https://")
                        and "s3credentials" not in l["href"]), None)
            if url:
                out.append({"name": Path(url).name, "tile": tile, "url": url, "start": e["time_start"][:10],
                            "mb": float(e.get("granule_size") or 0)})
        after = next((ln.split(":", 1)[1].strip() for ln in head.splitlines() if ln.lower().startswith("cmr-search-after:")), None)
        if not entries or not after:
            break
    seen, uniq = set(), []
    for g in sorted(out, key=lambda g: g["name"]):
        if g["name"] not in seen:
            seen.add(g["name"])
            uniq.append(g)
    return uniq


def mcd_one(g: dict, token: str) -> dict:
    """Download one granule, keep its Burn Date layer as a GeoTIFF, delete the HDF."""
    year = g["name"].split(".")[1][1:5]
    outdir = SHARED / "mcd64a1" / year
    outdir.mkdir(parents=True, exist_ok=True)
    stem = ".".join(g["name"].split(".")[:4])                     # MCD64A1.A2019244.h28v09.061
    tif = outdir / f"{stem}.burndate.tif"
    if tif.exists() and tif.stat().st_size > 0:
        return {"name": g["name"], "status": "had"}
    tmp = SHARED / "mcd64a1" / "_tmp"
    tmp.mkdir(exist_ok=True)
    hdf = tmp / g["name"]
    cfg = f'header = "Authorization: Bearer {token}"\n'
    for attempt in range(4):
        r = subprocess.run(["curl", "-sS", "-L", "--fail", "--max-time", "600", "-K", "-", "-o", str(hdf), g["url"]],
                           input=cfg, capture_output=True, text=True)
        if r.returncode == 0 and hdf.exists() and hdf.stat().st_size > 10000:
            break
        time.sleep(10 * (attempt + 1))
    else:
        hdf.unlink(missing_ok=True)
        return {"name": g["name"], "status": f"download failed: {r.stderr.strip()[:120]}"}
    sds = f'HDF4_EOS:EOS_GRID:"{hdf}":MOD_Grid_Monthly_500m_DB_BA:Burn Date'
    part = tif.with_suffix(".part.tif")
    r = subprocess.run(["gdal_translate", "-q", "-of", "GTiff", "-co", "COMPRESS=DEFLATE", "-co", "PREDICTOR=2",
                        "-co", "TILED=YES", sds, str(part)], capture_output=True, text=True)
    hdf.unlink(missing_ok=True)
    if r.returncode != 0:
        part.unlink(missing_ok=True)
        return {"name": g["name"], "status": f"extract failed: {r.stderr.strip()[:120]}"}
    part.rename(tif)
    return {"name": g["name"], "status": "ok", "bytes": tif.stat().st_size}


def mcd64a1() -> None:
    d = SHARED / "mcd64a1"
    d.mkdir(parents=True, exist_ok=True)
    gran = cmr_granules()
    log(f"mcd64a1: {len(gran)} granules on {len(TILES)} tiles, {gran[0]['start']} to {gran[-1]['start']}, "
        f"{sum(g['mb'] for g in gran):.0f} MB as HDF")
    (d / "granules.json").write_text(json.dumps(gran, indent=0))
    token = env("EARTHDATA_TOKEN")
    results = []
    order = sorted(gran, key=lambda g: (g["start"] < "2012", g["name"]))   # the VIIRS years first, 2001-2011 after
    with ThreadPoolExecutor(max_workers=2) as ex:
        for i, res in enumerate(ex.map(lambda g: mcd_one(g, token), order)):
            results.append(res)
            if res["status"] not in ("ok", "had"):
                log(f"  {res['name']}: {res['status']}")
            if (i + 1) % 100 == 0:
                log(f"  {i + 1}/{len(gran)}")
    bad = [r for r in results if r["status"] not in ("ok", "had")]
    (d / "_tmp").rmdir() if (d / "_tmp").exists() and not any((d / "_tmp").iterdir()) else None
    if bad:
        (d / "failed.json").write_text(json.dumps(bad, indent=1))
        raise SystemExit(f"mcd64a1: {len(bad)} granules failed; rerun to retry")
    by_tile = {t: sum(1 for g in gran if g["tile"] == t) for t in TILES}
    finish("mcd64a1", README_MCD.format(first=gran[0]["start"][:7], last=gran[-1]["start"][:7], n=len(gran)),
           {"product": "MCD64A1 v061", "tiles": by_tile, "first_month": gran[0]["start"][:7],
            "last_month": gran[-1]["start"][:7], "granules": len(gran), "layer": "Burn Date",
            "source": "NASA LP DAAC via Earthdata (CMR search)", "fetched": now()})


README_VIIRS = """# The case's VIIRS S-NPP detections, cleaned (shared)

- `fires.parquet`: 2,678,059 detections, 2012-01-20 to 2026-08-30, the whole case box (Indonesia, Malaysia, Singapore,
  Brunei; east to Papua). Standard processing to 2026-04-27, near-real-time from 2026-04-28 (column `product`).
- Already cleaned by the case's rules (`pipeline/ingest_fires.clean`): confidence "low" dropped, FIRMS types 1-3
  (volcano, static, offshore) dropped where the field exists, and the static mask (0.01 degree) applied.
- Columns: lat, lon, acq_date, acq_time (UTC hhmm), confidence, frp, daynight, sensor, product, cell (the case's
  0.25 degree key, `util.cell_key`).
- Restored unchanged from `gs://raw-data-open-study/cases/fire-haze/data/fires.parquet` by the land track on
  2026-10-22 (md5 in manifest.json).
- After 2026-08-30: the raw near-real-time files in `data/season-2026-scan/nrt/` (not cleaned; clean them with
  `ingest_fires.clean` and the static mask in `data/season-2026-scan/gcs/static_mask.parquet`).
- The raw FIRMS files behind this record stay in the bucket: `raw/firms_bulk/` (per-country CSVs 2012-2024) and
  `raw/firms_windows/` (five-day windows 2025-2026). Restore with the rclone line in the VM rules.
- Licence: NASA FIRMS, open. Credit: NASA FIRMS, VIIRS S-NPP 375 m.
"""

README_PEAT = """# PEATGRIDS peat thickness (shared)

- `global_peatThickness_v1.tif`: Widyastuti et al. 2025, PEATGRIDS, global peat thickness in metres at about 1 km,
  doi:10.5281/zenodo.12559239, CC BY 4.0. Built by digital soil mapping from soil profiles.
- The case's own copy (it sets the case's peat cells: thickness > 0.05 m), restored from
  `gs://raw-data-open-study/cases/fire-haze/data/raw/static/` and identical to Zenodo's file (md5 in manifest.json).
"""

README_S2 = """# Sentinel-2 burned area for Indonesia (shared)

- `zenodo_19104282/`: Gaveau, Descals and Salim 2026 (PLOS ONE, doi:10.1371/journal.pone.0331831), annual burned area
  2019-2024 at 20 m; pixel value = number of months the pixel was seen burned that year (0 = not burned). Plus the
  monthly totals spreadsheet. doi:10.5281/zenodo.19104282, CC BY 4.0.
- `zenodo_4551243/`: Gaveau et al. 2021 (ESSD 13:5353), the 2019 burned-area map at 20 m and its reference sites.
  doi:10.5281/zenodo.4551243, CC BY 4.0.
- Zips exactly as published (md5 checked against Zenodo, in manifest.json); `record.json` is each record's metadata.
"""

README_MCD = """# MODIS MCD64A1 v061 burned area (shared)

- Monthly 500 m burned area, the six sinusoidal tiles over 95-119 E: h27v08, h27v09, h28v08, h28v09, h29v08, h29v09.
- {first} to {last}, {n} granules: `<year>/MCD64A1.A<yyyyddd>.<tile>.061.burndate.tif`.
- Each file is the granule's **Burn Date** layer, unchanged (int16, the tile's own sinusoidal grid): day of year
  burned (1-366), 0 unburned, -1 unmapped, -2 water. The other layers (uncertainty, QA, first and last day) were not
  kept; the HDF was deleted after extraction.
- `granules.json`: each granule's name and URL. Source: NASA LP DAAC (Earthdata), found through CMR.
- Licence: NASA data, open; cite Giglio et al., MCD64A1 v061, doi:10.5067/MODIS/MCD64A1.061.
"""

if __name__ == "__main__":
    {"viirs_snpp": viirs_snpp, "peatgrids": peatgrids, "s2_burned_area": s2_burned_area, "mcd64a1": mcd64a1}[sys.argv[1]]()
