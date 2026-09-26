"""Prints OK when a LiCSAR frame may start processing. Free disk must cover the frame's own working space
(every pair's corrected phase and coherence, 5 bytes a pixel, plus the displacement cube, plus 1 GB), 3 GB that
always stay free, and room for every HyP3 product still to download (6 MB a clipped pair), because HyP3 products expire and
LiCSAR files do not.

    python disk_guard.py SITE TRACK
"""
import json
import shutil
import sys

import config
from common import clip_box

site, track = sys.argv[1], sys.argv[2]
ch = json.loads((config.DATA / "chains.json").read_text())["sites"][site][track]
fr = next(f for f in ch["frames"] if f["frame"] == ch["frame_used"])
w, s, e, n = clip_box(site)
px = (e - w) / config.GRID_DEG * (n - s) / config.GRID_DEG
frame_gb = (fr["n_pairs_history_ge12d"] * px * 5 + fr["stack_epochs"] * px * 4) / 1e9 + 1.0
# GeoTIFFs already fetched for this frame are deleted batch by batch as steps 02-03 run: at most one batch of
# them (250 pairs) is still on disk when the corrected set is complete
geoc = config.DATA / "licsbas" / f"{site}_{track}" / "GEOC"
tifs = [f.stat().st_size for f in geoc.glob("2*_2*/*.tif")] if geoc.exists() else []
if tifs:
    per_pair = sum(tifs) / max(1, len(tifs) / 2)
    frame_gb -= (sum(tifs) - min(len(tifs) / 2, 250) * per_pair) / 1e9
jobs = config.DATA / "hyp3_jobs.jsonl"
fet = config.DATA / "hyp3" / "fetched.jsonl"
n_jobs = sum(1 for _ in open(jobs)) if jobs.exists() else 0
n_done = sum(1 for ln in open(fet) if json.loads(ln).get("status") in ("fetched", "had", "failed")) if fet.exists() else 0
need = frame_gb + 0.006 * max(0, n_jobs - n_done) + 3.0     # at least 3 GB stays free after the frame
free = shutil.disk_usage("/").free / 1e9
print("OK" if free >= need else f"WAIT free {free:.1f} GB < need {need:.1f} GB (frame {frame_gb:.1f})")
