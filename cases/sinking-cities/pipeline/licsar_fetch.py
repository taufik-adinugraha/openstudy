"""Clipped-window fetcher for LiCSAR (decision B2): HTTP range reads of the processing clip from each
interferogram, GACOS epoch and metadata GeoTIFF, written into LiCSBAS's folder layout:

    data/licsbas/<site>_<track>/GEOC/<pair>/<pair>.geo.unw.tif, .geo.cc.tif
    data/licsbas/<site>_<track>/GEOC/<frame>.geo.{E,N,U,hgt}.tif, baselines, metadata.txt
    data/licsbas/<site>_<track>/GACOS/<date>.sltd.geo.tif

Pairs: both dates in HISTORY and >= 12 days. LiCSAR's own pixel grid, no resampling. Resumable; memory stays
small (one row window per file per worker).

    python licsar_fetch.py SITE TRACK [--workers 6]
"""

from __future__ import annotations

import argparse
import json
import os
import time
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor, as_completed

import config
from common import clip_box, utcnow, write_json

os.environ.update({"GDAL_INGESTED_BYTES_AT_OPEN": "131072", "GDAL_HTTP_MERGE_CONSECUTIVE_RANGES": "YES",
                   "GDAL_HTTP_MULTIPLEX": "YES", "GDAL_HTTP_VERSION": "2", "GDAL_HTTP_TIMEOUT": "120",
                   "GDAL_HTTP_MAX_RETRY": "6", "GDAL_HTTP_RETRY_DELAY": "5", "VSI_CACHE": "FALSE",
                   "GDAL_CACHEMAX": "32"})
from osgeo import gdal  # noqa: E402

import chains  # noqa: E402

gdal.UseExceptions()
CEDA = "https://dap.ceda.ac.uk/neodc/comet/data/licsar_products"
PUB = "https://gws-access.jasmin.ac.uk/public/nceo_geohazards/LiCSAR_products.public"
JAS = "https://gws-access.jasmin.ac.uk/public/nceo_geohazards/LiCSAR_products"


def clip_to(url: str, out: str, win: tuple, pred: int) -> int:
    """Range-read the window (w, s, e, n) of a remote GeoTIFF into a local deflated GeoTIFF; returns bytes.
    Recent LiCSAR interferograms are not yet in the CEDA archive: on a 404 from CEDA the JASMIN public copy
    (the address the frame's own listing gives for them) is read instead."""
    if os.path.exists(out) and os.path.getsize(out) > 0:
        return 0
    if url.startswith(CEDA):
        try:
            return _clip(url, out, win, pred)
        except RuntimeError as ex:
            if "404" not in str(ex):
                raise
            rest = url[len(CEDA) + 1:].split("/")           # track/frame/pair/file
            url = f"{PUB}/{rest[0]}/{rest[1]}/interferograms/{rest[2]}/{rest[3]}"
    elif url.startswith(PUB) and "/epochs/" in url:
        # GACOS: recent epochs sit in the JASMIN public copy, older ones only in the CEDA archive (the epoch
        # listing links each to one of the two); the public copy answers 403 for the older ones
        try:
            return _clip(url, out, win, pred)
        except RuntimeError as ex:
            if "403" not in str(ex) and "404" not in str(ex):
                raise
            url = CEDA + url[len(PUB):]
    return _clip(url, out, win, pred)


def _clip(url: str, out: str, win: tuple, pred: int) -> int:
    w, s, e, n = win
    tmp = out + ".part"
    for attempt in range(4):
        try:
            gdal.Translate(tmp, "/vsicurl/" + url, format="GTiff", projWin=[w, n, e, s],
                           creationOptions=["COMPRESS=DEFLATE", f"PREDICTOR={pred}"])
            os.replace(tmp, out)
            return os.path.getsize(out)
        except RuntimeError as ex:
            if "404" in str(ex) or attempt == 3:
                if os.path.exists(tmp):
                    os.remove(tmp)
                raise
            time.sleep(10 * (attempt + 1))
    return 0


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("site")
    ap.add_argument("track")
    ap.add_argument("--workers", type=int, default=6)
    ap.add_argument("--pairs", help="only these pairs (comma-separated, or @file with one a line): those a rerun needs again; "
                                    "no metadata or GACOS jobs, and fetch_stats.json and fetch_missing.txt are left as they are")
    a = ap.parse_args()
    ch = json.loads((config.DATA / "chains.json").read_text())["sites"][a.site][a.track]
    if ch["chain"] != "licsar":
        raise SystemExit(f"{a.site} {a.track}: chain is {ch['chain']}, not licsar")
    config.require_site(a.site)
    frame = ch["frame_used"]
    trk = str(int(frame[:3]))
    win = clip_box(a.site)
    root = config.DATA / "licsbas" / f"{a.site}_{a.track}"
    geoc, gacos = root / "GEOC", root / "GACOS"
    geoc.mkdir(parents=True, exist_ok=True)
    gacos.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    # metadata
    for enu in ("E", "N", "U", "hgt"):
        clip_to(f"{JAS}/{trk}/{frame}/metadata/{frame}.geo.{enu}.tif", str(geoc / f"{frame}.geo.{enu}.tif"), win, 3)
    for f in ("baselines", "metadata.txt"):
        txt = chains.get(f"{JAS}/{trk}/{frame}/metadata/{f}")
        (geoc / f).write_text(txt)
    pairs = chains.stack_pairs(chains.list_pairs(frame), *config.HISTORY)
    only = None
    if a.pairs:
        only = set(Path(a.pairs[1:]).read_text().split()) if a.pairs.startswith("@") else set(a.pairs.split(","))
        if only - set(pairs):
            raise SystemExit(f"not pairs of this frame's stack: {sorted(only - set(pairs))[:5]}")
        pairs = [p for p in pairs if p in only]
    epochs = sorted({p[:8] for p in pairs} | {p[9:] for p in pairs})
    jobs = []
    for p in pairs:
        (geoc / p).mkdir(exist_ok=True)
        jobs.append((f"{CEDA}/{trk}/{frame}/{p}/{p}.geo.unw.tif", str(geoc / p / f"{p}.geo.unw.tif"), 3, p))
        jobs.append((f"{CEDA}/{trk}/{frame}/{p}/{p}.geo.cc.tif", str(geoc / p / f"{p}.geo.cc.tif"), 2, p))
    no_gacos = set(ch["frames"][[f["frame"] for f in ch["frames"]].index(frame)]["epochs_without_gacos"])
    for e in ([] if only else epochs):
        if e not in no_gacos:
            jobs.append((f"{PUB}/{trk}/{frame}/epochs/{e}/{e}.sltd.geo.tif", str(gacos / f"{e}.sltd.geo.tif"), 3, e))
    print(f"[fetch] {a.site} {a.track} {frame}: {len(pairs)} pairs, {len(epochs)} epochs, {len(jobs)} files, "
          f"clip {win}", flush=True)
    missing, nbytes, done = [], 0, 0
    with ThreadPoolExecutor(a.workers) as ex:
        futs = {ex.submit(clip_to, u, o, win, pr): (u, o, k)
                for u, o, pr, k in jobs}
        for f in as_completed(futs):
            u, o, k = futs[f]
            done += 1
            try:
                nbytes += f.result()
            except Exception as ex_:  # noqa: BLE001
                missing.append({"item": k, "file": os.path.basename(o), "error": str(ex_)[:200]})
            if done % 200 == 0:
                print(f"   {done}/{len(jobs)} files, {nbytes / 1e6:.0f} MB, {time.time() - t0:.0f} s, "
                      f"{len(missing)} missing", flush=True)
    # a pair missing either file is removed from GEOC so LiCSBAS never sees half a pair
    bad_pairs = sorted({m["item"] for m in missing if "_" in m["item"]})
    for p in bad_pairs:
        for f in (geoc / p).glob("*"):
            f.unlink()
        (geoc / p).rmdir()
    if only:
        print(f"[fetch] done: {len(pairs) - len(bad_pairs)} of {len(pairs)} named pairs, {nbytes / 1e6:.0f} MB in "
              f"{time.time() - t0:.0f} s; missing {bad_pairs}", flush=True)
        raise SystemExit(1 if bad_pairs else 0)
    (root / "fetch_missing.txt").write_text("\n".join(f"{m['item']} {m['file']} {m['error']}" for m in missing))
    stats = {"written": utcnow(), "site": a.site, "track": a.track, "frame": frame, "clip": win,
             "pairs_listed": len(pairs), "pairs_fetched": len(pairs) - len(bad_pairs), "pairs_missing": bad_pairs,
             "epochs": len(epochs), "gacos_fetched": len(list(gacos.glob("*.sltd.geo.tif"))),
             "gacos_missing_listed": sorted(no_gacos & set(epochs)),
             "gacos_fetch_failed": sorted(m["item"] for m in missing if "_" not in m["item"]),
             "bytes_this_run": nbytes, "seconds_this_run": round(time.time() - t0)}
    write_json(root / "fetch_stats.json", stats)
    print(f"[fetch] done: {stats['pairs_fetched']} pairs, {stats['gacos_fetched']} GACOS, "
          f"{nbytes / 1e6:.0f} MB in {stats['seconds_this_run']} s; missing pairs {len(bad_pairs)}", flush=True)
    if stats["gacos_fetch_failed"]:
        # a GACOS map the listing offers but that could not be read would silently drop interferograms in step 03
        raise SystemExit(f"{len(stats['gacos_fetch_failed'])} listed GACOS epochs could not be read; not marking the fetch done")


if __name__ == "__main__":
    main()
