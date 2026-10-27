"""Download the recovery track's inputs (all but MCD64A1, which recov_mcd64.py handles), with a manifest per dataset.

    python3 -I pipeline/recov_fetch.py mapbiomas|tmf|zenodo|gfwpeat

- mapbiomas: MapBiomas Indonesia Fire Collection 2 annual burned area 2000-2024 and land cover Collection 5 for 2014
  and 2025 (public bucket gs://mapbiomas-public, CC BY-SA 4.0: only statistics from them are ever published).
- tmf: JRC Tropical Moist Forest v1_2025 AnnualChange 2014 and 2025, six 10-degree tiles, from the source.coop
  mirror (pixel values identical to the JRC's; "Source: EC JRC").
- zenodo: Gaveau, Descals & Salim 2026 Sentinel-2 burned area 2019-2024 (10.5281/zenodo.19104282) and Gaveau et al.
  2021 Sentinel-2 burned area 2019 (10.5281/zenodo.4551243), both CC BY 4.0, into the shared folder.
- gfwpeat: Global Forest Watch peatland composite v20230315 (CC BY 4.0), the six tiles over the study area, copied
  read-only from the forest-watch case's archive in the backup bucket (its download needs a GFW API key, which this
  track may not create); into the shared folder.

At most one file is downloaded at a time by this script (the MCD64A1 fetcher is the track's second stream).
"""
from __future__ import annotations

import base64
import hashlib
import json
import subprocess
import sys
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import recov_common as rc  # noqa: E402

MB_BASE = "https://storage.googleapis.com/mapbiomas-public/initiatives/indonesia"
MB_FIRE = MB_BASE + "/fire/collection_02/annual_burned/annual_burned-indonesia_burned_area_{y}.tif"
MB_LULC = MB_BASE + "/lulc/collection_5/coverage/coverage-indonesia_classification_{y}.tif"
MB_LIST = "https://storage.googleapis.com/storage/v1/b/mapbiomas-public/o?prefix={p}&fields=items(name,size,md5Hash,updated),nextPageToken"
TMF = "https://data.source.coop/epoch/jrc-tmf/v1_2025/{tile}/AnnualChange_{y}.tif"
TMF_TILES = ("N10_E90", "N10_E100", "N10_E110", "N0_E90", "N0_E100", "N0_E110")
ZENODO = {"ttm_s2_burned_2019_2024": "19104282", "gaveau2021_s2_2019": "4551243"}
GFW_SRC = ":gcs:raw-data-open-study/cases/forest-watch/data/raw/peat/"
GFW_TILES = ("10N_090E", "10N_100E", "10N_110E", "00N_090E", "00N_100E", "00N_110E")


def md5_file(p: Path, b64: bool = False) -> str:
    h = hashlib.md5()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 22), b""):
            h.update(chunk)
    return base64.b64encode(h.digest()).decode() if b64 else h.hexdigest()


def curl(url: str, dest: Path, size: int | None = None) -> None:
    """Resumable download through curl's own User-Agent (Zenodo rejects browser-like agents)."""
    dest.parent.mkdir(parents=True, exist_ok=True)
    if dest.exists() and (size is None or dest.stat().st_size == size):
        return
    part = dest.with_name(dest.name + ".part")
    for attempt in range(6):
        r = subprocess.run(["curl", "-fsSL", "--retry", "5", "--retry-delay", "15", "--connect-timeout", "60",
                            "-C", "-", "-o", str(part), url], capture_output=True, text=True)
        if r.returncode == 0 and (size is None or part.stat().st_size == size):
            part.rename(dest)
            return
        rc.log(f"  retry {attempt + 1} {url}: rc={r.returncode} {r.stderr.strip()[:200]}")
        if r.returncode in (22, 33, 36) and part.exists():     # HTTP error or bad resume: start again
            part.unlink()
    raise RuntimeError(f"download failed: {url}")


def gcs_listing(prefix: str) -> dict:
    out, token = {}, None
    while True:
        url = MB_LIST.format(p=prefix) + (f"&pageToken={token}" if token else "")
        r = subprocess.run(["curl", "-fsSL", "--retry", "5", url], capture_output=True, text=True, check=True)
        d = json.loads(r.stdout)
        for it in d.get("items", []):
            out[it["name"].rsplit("/", 1)[-1]] = it
        token = d.get("nextPageToken")
        if not token:
            return out


def fetch_mapbiomas() -> None:
    dest = rc.RAW / "mapbiomas"
    man = {"dataset": "MapBiomas Indonesia: Fire Collection 2 (annual burned area) and land cover Collection 5",
           "licence": "CC BY-SA 4.0 (only statistics derived from it are published; maps derived would be CC BY-SA)",
           "credit": "MapBiomas Indonesia (https://mapbiomas.id)", "files": {}}
    fire = gcs_listing("initiatives/indonesia/fire/collection_02/annual_burned/")
    lulc = gcs_listing("initiatives/indonesia/lulc/collection_5/coverage/")
    jobs = [(MB_FIRE.format(y=y), dest / "fire_c2", fire) for y in range(2000, 2025)]
    jobs += [(MB_LULC.format(y=y), dest / "lulc_c5", lulc) for y in (2014, 2025)]
    for url, folder, listing in jobs:
        name = url.rsplit("/", 1)[-1]
        meta = listing[name]
        p = folder / name
        curl(url, p, int(meta["size"]))
        got = md5_file(p, b64=True)
        if got != meta["md5Hash"]:
            p.unlink()
            raise RuntimeError(f"md5 mismatch {name}")
        man["files"][f"{folder.name}/{name}"] = {"url": url, "bytes": int(meta["size"]), "md5_b64": got,
                                                 "object_updated": meta.get("updated"), "retrieved": rc.utc_now()}
        rc.log(f"  mapbiomas {folder.name}/{name} ok")
    rc.write_json(dest / "manifest.json", man)


def fetch_tmf() -> None:
    dest = rc.RAW / "tmf"
    man = {"dataset": "JRC Tropical Moist Forest v1_2025, AnnualChange (1 undisturbed, 2 degraded, 3 deforested, "
                      "4 regrowth, 5 water, 6 other)", "licence": "free of charge and without restriction of use; "
           "credit 'Source: EC JRC' (Vancutsem et al. 2021, Sci. Adv.)",
           "mirror": "https://source.coop/epoch/jrc-tmf (re-packaged as COGs; values identical)", "files": {}}
    for tile in TMF_TILES:
        for y in (2014, 2025):
            url = TMF.format(tile=tile, y=y)
            h = subprocess.run(["curl", "-sIL", url], capture_output=True, text=True).stdout
            size = [int(l.split(":")[1]) for l in h.lower().splitlines() if l.startswith("content-length")]
            p = dest / tile / f"AnnualChange_{y}.tif"
            curl(url, p, size[-1] if size else None)
            man["files"][f"{tile}/AnnualChange_{y}.tif"] = {"url": url, "bytes": p.stat().st_size,
                                                            "md5": md5_file(p), "retrieved": rc.utc_now()}
            rc.log(f"  tmf {tile} {y} ok")
    rc.write_json(dest / "manifest.json", man)


def safe_extract(zp: Path, into: Path) -> list[str]:
    into.mkdir(parents=True, exist_ok=True)
    names = []
    with zipfile.ZipFile(zp) as z:
        for m in z.infolist():
            target = (into / m.filename).resolve()
            if not str(target).startswith(str(into.resolve())):
                raise RuntimeError(f"unsafe member {m.filename}")
            z.extract(m, into)
            names.append(m.filename)
    return names


def fetch_zenodo() -> None:
    for name, rec in ZENODO.items():
        state = rc.claim_shared(name, wait_s=3600)
        if state != "claimed":
            rc.log(f"  {name}: {state}, not downloading")
            continue
        ok = False
        try:
            folder = rc.SHARED / name
            r = subprocess.run(["curl", "-fsSL", "--retry", "5", f"https://zenodo.org/api/records/{rec}"],
                               capture_output=True, text=True, check=True)
            meta = json.loads(r.stdout)
            man = {"dataset": meta["metadata"]["title"], "doi": meta["doi"], "licence": meta["metadata"]["license"]["id"],
                   "creators": [c["name"] for c in meta["metadata"]["creators"]],
                   "publication_date": meta["metadata"]["publication_date"], "files": {}}
            for f in meta["files"]:
                p = folder / "zip" / f["key"]
                curl(f["links"]["self"], p, int(f["size"]))
                want = f["checksum"].split(":", 1)[1]
                got = md5_file(p)
                if got != want:
                    p.unlink()
                    raise RuntimeError(f"md5 mismatch {f['key']}")
                ent = {"url": f["links"]["self"], "bytes": int(f["size"]), "md5": got, "retrieved": rc.utc_now()}
                if p.suffix == ".zip":
                    ent["extracted"] = safe_extract(p, folder / "data")
                man["files"][f["key"]] = ent
                rc.log(f"  {name} {f['key']} ok")
            rc.write_json(folder / "manifest.json", man)
            ok = True
        finally:
            rc.release_shared(name, ok)


def fetch_gfwpeat() -> None:
    name = "gfw_peat"
    state = rc.claim_shared(name, wait_s=3600)
    if state != "claimed":
        rc.log(f"  {name}: {state}")
        return
    ok = False
    try:
        folder = rc.SHARED / name
        folder.mkdir(parents=True, exist_ok=True)
        key = Path.home() / ".config/gcp/openstudy-backup.json"
        flags = ["--gcs-service-account-file", str(key), "--gcs-bucket-policy-only"]
        inc = [a for t in GFW_TILES for a in ("--include", f"{t}.tif")]
        subprocess.run(["rclone", "copy", GFW_SRC, str(folder)] + inc + flags, check=True)
        man = {"dataset": "Global peatland extent (gfw_peatlands v20230315, grid 10/40000, pixel meaning 'is')",
               "licence": "CC BY 4.0", "credit": "Global peatland extent, Global Forest Watch / Global Nature Watch; "
               "for Indonesia Miettinen et al. 2016 combined with Gumbricht et al. 2017",
               "source": "copied read-only from gs://raw-data-open-study/cases/forest-watch/data/raw/peat/ (the "
                         "forest-watch case fetched it from the GFW Data API on 2026-08-30)",
               "api": "https://data-api.globalforestwatch.org/dataset/gfw_peatlands/v20230315", "files": {}}
        for t in GFW_TILES:
            p = folder / f"{t}.tif"
            man["files"][p.name] = {"bytes": p.stat().st_size, "md5": md5_file(p), "copied": rc.utc_now()}
        rc.write_json(folder / "manifest.json", man)
        ok = True
        rc.log("  gfw_peat ok")
    finally:
        rc.release_shared(name, ok)


if __name__ == "__main__":
    what = sys.argv[1:] or ["gfwpeat", "zenodo", "mapbiomas", "tmf"]
    for w in what:
        rc.log(f"fetch {w}")
        {"mapbiomas": fetch_mapbiomas, "tmf": fetch_tmf, "zenodo": fetch_zenodo, "gfwpeat": fetch_gfwpeat}[w]()
    rc.log("done")
