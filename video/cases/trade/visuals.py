"""Data for the trade video's pictures (vk build runs build() and merges its dict into V.D). Everything is read from the
study's records, never typed.

Stage A (1 December 2026) writes only the as-of line; stage B adds the pictures' data.

- D.asof: "Made <month year> · data <from> to <to>": made = the folder's last commit month (untracked: today); the data window
  is the study's own (cases/trade-complexity/web/src/data/revamp/meta.json window: 1995 to September 2026).
"""
import datetime
import json
import subprocess
from pathlib import Path


def build(video_dir, assets, F, cfg):
    here = Path(video_dir).resolve()
    root = here.parents[2]
    meta = json.loads((root / "cases/trade-complexity/web/src/data/revamp/meta.json").read_text())

    # ── the as-of line ──
    try:
        made = subprocess.run(["git", "log", "-1", "--format=%cs", "--", "."], cwd=here, capture_output=True, text=True, timeout=10).stdout.strip()[:7]
    except (OSError, subprocess.SubprocessError):
        made = ""
    asof = {"made": made or datetime.date.today().isoformat()[:7], "data_from": meta["window"]["from"], "data_to": meta["window"]["to"]}
    assert asof["data_from"] == F["data_from"] and asof["data_to"] == F["data_to"], "the data window differs from figures.json"
    return {"asof": asof}
