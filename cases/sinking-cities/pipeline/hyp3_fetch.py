"""Download finished HyP3 jobs before their 14-day expiry and keep only the processing clip.

For each succeeded job in data/hyp3_jobs.jsonl: download the product zip to a temporary file, extract the
unwrapped phase, coherence and metadata (plus DEM, look vectors and water mask once per stack), cut them to
the site's clip on one fixed UTM grid per stack (80 m cells snapped to multiples of 80 m, nearest neighbour,
so every pair of a stack shares one grid), delete the zip. Writes data/hyp3/<site>_<track>/<product>/...
and data/hyp3/fetched.jsonl.

    python hyp3_fetch.py            # one pass
    python hyp3_fetch.py --loop 1800  # repeat every 30 min until every recorded job is fetched or failed
    python hyp3_fetch.py --loop 1800 --only semarang_demak/127A,surabaya/54A --until-done
                                      # only those stacks, and stop when none is pending or left to fetch
"""

from __future__ import annotations

import argparse
import json
import math
import os
import shutil
import tempfile
import time
import zipfile
from concurrent.futures import ThreadPoolExecutor

import requests

import config
from common import clip_box, load_env, utcnow

from osgeo import gdal, osr  # noqa: E402

gdal.UseExceptions()
JOBS = config.DATA / "hyp3_jobs.jsonl"
BASE = config.DATA / "hyp3"
DONE = BASE / "fetched.jsonl"
PER_PAIR = ("unw_phase", "corr")
PER_STACK = ("dem", "lv_theta", "lv_phi", "water_mask")
RES = 80.0
MIN_FREE_GB = 4


def free_gb() -> float:
    return shutil.disk_usage("/").free / 1e9


def utm_grid(site: str, epsg: int) -> tuple:
    """The clip box in the product's UTM zone, snapped outwards to multiples of RES."""
    w, s, e, n = clip_box(site)
    src = osr.SpatialReference()
    src.ImportFromEPSG(4326)
    src.SetAxisMappingStrategy(osr.OAMS_TRADITIONAL_GIS_ORDER)
    dst = osr.SpatialReference()
    dst.ImportFromEPSG(epsg)
    ct = osr.CoordinateTransformation(src, dst)
    xs, ys = [], []
    for i in range(21):
        for lon, lat in ((w + (e - w) * i / 20, s), (w + (e - w) * i / 20, n), (w, s + (n - s) * i / 20),
                         (e, s + (n - s) * i / 20)):
            x, y, _ = ct.TransformPoint(lon, lat)
            xs.append(x)
            ys.append(y)
    return (math.floor(min(xs) / RES) * RES, math.floor(min(ys) / RES) * RES,
            math.ceil(max(xs) / RES) * RES, math.ceil(max(ys) / RES) * RES)


def cut(src: str, dst: str, site: str) -> None:
    ds = gdal.Open(src)
    srs = osr.SpatialReference(wkt=ds.GetProjection())
    srs.AutoIdentifyEPSG()
    epsg = int(srs.GetAuthorityCode(None))
    te = utm_grid(site, epsg)
    ds = None
    gdal.Warp(dst, src, format="GTiff", outputBounds=te, xRes=RES, yRes=RES, resampleAlg="near",
              creationOptions=["COMPRESS=DEFLATE", "PREDICTOR=3", "TILED=YES"], multithread=False)


def fetch_one(job, rec: dict) -> dict:
    site, track = rec["site"], rec["track"]
    stack = BASE / f"{site}_{track}"
    stack.mkdir(parents=True, exist_ok=True)
    f = job.files[0]
    name = f["filename"].removesuffix(".zip")
    out = stack / name
    if (out / "done").exists():
        return {"job_id": job.job_id, "product": name, "status": "had"}
    out.mkdir(exist_ok=True)
    tmpd = tempfile.mkdtemp(dir=BASE)
    try:
        zp = os.path.join(tmpd, f["filename"])
        with requests.get(f["url"], stream=True, timeout=300) as r:
            r.raise_for_status()
            with open(zp, "wb") as fh:
                for chunk in r.iter_content(1 << 20):
                    fh.write(chunk)
        zsize = os.path.getsize(zp)
        need_stack = not (stack / "geometry" / "done").exists()
        with zipfile.ZipFile(zp) as z:
            for m in z.namelist():
                base = os.path.basename(m)
                if not base:
                    continue
                if base.endswith(".txt") and not base.endswith("README.md.txt"):
                    (out / base).write_bytes(z.read(m))
                    if need_stack:          # MintPy reads <product>.txt beside the geometry files too
                        (stack / "geometry").mkdir(exist_ok=True)
                        (stack / "geometry" / base).write_bytes(z.read(m))
                    continue
                if not base.endswith(".tif"):
                    continue
                kind = next((k for k in PER_PAIR if base.endswith(f"_{k}.tif")), None)
                skind = next((k for k in PER_STACK if base.endswith(f"_{k}.tif")), None)
                if kind:
                    p = z.extract(m, tmpd)
                    cut(p, str(out / base), site)
                elif skind and need_stack:
                    g = stack / "geometry"
                    g.mkdir(exist_ok=True)
                    p = z.extract(m, tmpd)
                    cut(p, str(g / base), site)
        if need_stack and (stack / "geometry").exists():
            (stack / "geometry" / "done").write_text(name)
        (out / "done").write_text(utcnow())
        return {"job_id": job.job_id, "product": name, "site": site, "track": track, "ref_date": rec["ref_date"],
                "sec_date": rec["sec_date"], "zip_bytes": zsize,
                "kept_bytes": sum(p.stat().st_size for p in out.iterdir()), "fetched": utcnow(),
                "expires": str(job.expiration_time), "status": "fetched"}
    finally:
        shutil.rmtree(tmpd, ignore_errors=True)


def one_pass(hyp3, only: set | None = None) -> tuple[int, int, int]:
    recs = {j["job_id"]: j for j in map(json.loads, JOBS.read_text().splitlines())}
    if only:
        recs = {k: r for k, r in recs.items() if f"{r['site']}/{r['track']}" in only}
    done = set()
    if DONE.exists():
        done = {d["job_id"] for d in map(json.loads, DONE.read_text().splitlines()) if d["status"] in ("fetched", "had", "failed")}
    names = sorted({r["name"] for r in recs.values()})
    jobs = []
    for nm in names:
        jobs += [j for j in hyp3.find_jobs(name=nm) if j.job_id in recs and j.job_id not in done]
    ok = [j for j in jobs if j.succeeded()]
    failed = [j for j in jobs if j.failed()]
    pending = len(jobs) - len(ok) - len(failed)
    BASE.mkdir(parents=True, exist_ok=True)
    with open(DONE, "a") as log:
        for j in failed:
            log.write(json.dumps({"job_id": j.job_id, "status": "failed", "site": recs[j.job_id]["site"],
                                  "track": recs[j.job_id]["track"], "ref_date": recs[j.job_id]["ref_date"],
                                  "sec_date": recs[j.job_id]["sec_date"], "noted": utcnow()}) + "\n")
        todo = sorted(ok, key=lambda j: j.expiration_time or 0)
        with ThreadPoolExecutor(3) as ex:
            futs = []
            for j in todo:
                while free_gb() < MIN_FREE_GB:
                    print(f"{utcnow()} disk {free_gb():.1f} GB free: waiting", flush=True)
                    time.sleep(600)
                futs.append(ex.submit(fetch_one, j, recs[j.job_id]))
            for fu in futs:
                try:
                    d = fu.result()
                    log.write(json.dumps(d) + "\n")
                    log.flush()
                except Exception as e:  # noqa: BLE001 (retried next pass)
                    print(f"{utcnow()} fetch error: {str(e)[:200]}", flush=True)
    print(f"{utcnow()} pass: {len(ok)} fetched now, {len(failed)} failed, {pending} pending; "
          f"disk {free_gb():.1f} GB free", flush=True)
    return len(ok), len(failed), pending


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--loop", type=int, default=0)
    ap.add_argument("--only", default=None, help="only these stacks, as site/track,...")
    ap.add_argument("--until-done", action="store_true",
                    help="with --loop: stop when a pass finds nothing pending and nothing left to fetch")
    a = ap.parse_args()
    only = set(a.only.split(",")) if a.only else None
    load_env()
    from hyp3_sdk import HyP3
    hyp3 = HyP3(token=os.environ["EARTHDATA_TOKEN"])
    while True:          # with --loop it keeps running: later months append jobs to the jsonl
        n_ok, _, pending = one_pass(hyp3, only)
        if not a.loop or (a.until_done and n_ok == 0 and pending == 0):
            break
        time.sleep(a.loop)


if __name__ == "__main__":
    main()
