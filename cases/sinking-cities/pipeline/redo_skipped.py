"""Bring back the pairs LiCSBAS02 skipped for being on another grid, so the run can be done again with them resampled
(decision B2a). Keeps the first run beside the new one: run_stats.run1.json and TS_<...>.run1 are never overwritten.

    python redo_skipped.py SITE TRACK            # fetch the skipped pairs again and reset the frame's state
    python licsbas_run.py SITE TRACK             # (or the queue) then runs steps 02-03 on those pairs and 11-15 on the lot

Only a frame whose steps 11-15 have run is reset, and only once: a second call stops. The pairs' rasters were deleted
after their batch, so they are fetched again with licsar_fetch.py --pairs (a few minutes; nothing else is fetched).
"""
from __future__ import annotations

import json
import shutil
import subprocess
import sys
from pathlib import Path

import config
from common import utcnow, write_json


def main() -> None:
    site, track = sys.argv[1], sys.argv[2]
    root = config.DATA / "licsbas" / f"{site}_{track}"
    sp = root / "run_stats.json"
    stats = json.loads(sp.read_text())
    rec = stats["batched_0203"]
    skipped = sorted(rec.get("skipped_by_02", []))
    if not skipped:
        raise SystemExit("no skipped pairs: nothing to bring back")
    if (root / "run_stats.run1.json").exists() or (root / "TS_GEOCml1GACOS.run1").exists():
        raise SystemExit("the first run is already kept (run_stats.run1.json or TS_GEOCml1GACOS.run1 exists): this frame was reset before")
    listing = root / "redo_pairs.txt"
    listing.write_text("\n".join(skipped) + "\n")
    print(f"[redo] {site} {track}: fetching {len(skipped)} skipped pairs again", flush=True)
    r = subprocess.run([sys.executable, "-W", "ignore", str(Path(__file__).with_name("licsar_fetch.py")), site, track, "--pairs", f"@{listing}", "--workers", "6"])
    if r.returncode:
        raise SystemExit("the fetch did not bring every pair back; nothing was reset (run this again)")
    shutil.copy2(sp, root / "run_stats.run1.json")
    ts = root / "TS_GEOCml1GACOS"
    if ts.exists():
        ts.rename(root / "TS_GEOCml1GACOS.run1")
    rec["pairs_done"] = sorted(set(rec["pairs_done"]) - set(skipped))
    rec["skipped_by_02_first_run"] = skipped
    rec["skipped_by_02"] = []
    rec["redo_started"] = utcnow()
    for sid in ("02", "03", "11", "12", "13", "14", "15"):
        stats["steps"].pop(sid, None)
    stats.pop("completed", None)
    write_json(sp, stats)
    for f in ("licsbas.done", "gaveup", "gaveup.count", "gaveup.reason"):
        (root / f).unlink(missing_ok=True)
    print(f"[redo] reset: {len(skipped)} pairs to process again, the first run kept as run_stats.run1.json and TS_GEOCml1GACOS.run1", flush=True)


if __name__ == "__main__":
    main()
