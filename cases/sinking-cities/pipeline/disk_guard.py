"""Disk rules for the shared research VM.

    python disk_guard.py SITE TRACK     prints OK when a LiCSAR frame may start, else WAIT ...

A frame may start if free disk covers its own working space (every pair's corrected phase and coherence, 5 bytes
a pixel, plus the displacement cube, plus 1 GB; GeoTIFFs already fetched count once, since they are deleted
batch by batch), room for every HyP3 product still to download (6 MB a clipped pair), and 3 GB that always stay
free. room_for(gb) applies the same floor to other writes (static layers), also keeping the working space of any
phase-1 frame already under way.
"""
import json
import shutil
import sys

import config
from common import clip_box

FLOOR_GB = 3.0
PHASE1_FRAMES = (("jakarta", "98A"), ("jakarta", "47D"), ("semarang_demak", "127A"), ("semarang_demak", "76D"),
                 ("manila", "32D"))


def frame_gb(site: str, track: str) -> float:
    ch = json.loads((config.DATA / "chains.json").read_text())["sites"][site][track]
    fr = next(f for f in ch["frames"] if f["frame"] == ch["frame_used"])
    w, s, e, n = clip_box(site)
    px = (e - w) / config.GRID_DEG * (n - s) / config.GRID_DEG
    gb = (fr["n_pairs_history_ge12d"] * px * 5 + fr["stack_epochs"] * px * 4) / 1e9 + 1.0
    geoc = config.DATA / "licsbas" / f"{site}_{track}" / "GEOC"
    tifs = [f.stat().st_size for f in geoc.glob("2*_2*/*.tif")] if geoc.exists() else []
    if tifs:
        per_pair = sum(tifs) / max(1, len(tifs) / 2)
        gb -= (sum(tifs) - min(len(tifs) / 2, 250) * per_pair) / 1e9
    return gb


def hyp3_pending_gb() -> float:
    jobs = config.DATA / "hyp3_jobs.jsonl"
    fet = config.DATA / "hyp3" / "fetched.jsonl"
    n_jobs = sum(1 for _ in open(jobs)) if jobs.exists() else 0
    n_done = sum(1 for ln in open(fet) if json.loads(ln).get("status") in ("fetched", "had", "failed")) if fet.exists() else 0
    return 0.006 * max(0, n_jobs - n_done)


def under_way_gb() -> float:
    """Working space still owed to phase-1 frames that have been fetched (wholly or in part) but not inverted."""
    gb = 0.0
    for site, track in PHASE1_FRAMES:
        p = config.DATA / "licsbas" / f"{site}_{track}"
        rs = p / "run_stats.json"
        started = rs.exists() or any((p / "GEOC").glob("2*_2*/*.tif")) if (p / "GEOC").exists() else rs.exists()
        if started and not (rs.exists() and '"completed"' in rs.read_text()):
            gb += frame_gb(site, track)
    return gb


def free_gb() -> float:
    return shutil.disk_usage("/").free / 1e9


def room_for(gb: float) -> bool:
    return free_gb() - gb >= FLOOR_GB + hyp3_pending_gb() + under_way_gb()


if __name__ == "__main__":
    site, track = sys.argv[1], sys.argv[2]
    fg = frame_gb(site, track)
    need = fg + hyp3_pending_gb() + FLOOR_GB
    free = free_gb()
    print("OK" if free >= need else f"WAIT free {free:.1f} GB < need {need:.1f} GB (frame {fg:.1f})")
