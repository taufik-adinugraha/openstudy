"""When each input was loaded, the pass marks committed, and the code frozen: data/timeline.json.

Read from the files and the repository, not typed: modification times of the loaded tables (UTC),
the commit time of the pre-registration and of the loader fixes, the freeze history, and the first
and latest run times from the check records. Stated on the pages because the order matters: two
inputs (the household survey and the partners' trade records) finished loading after the pass marks
were committed, and no comparison was computed before the first freeze.
"""

from __future__ import annotations

import datetime as dt
import json
import subprocess

from config import DATA, REPO

COMMITS = {"prereg": "2545822", "lxml": "e178344", "susenas_fix": "76fdc98", "comtrade_fix": "6cd03a3"}


def mtime(rel: str) -> str | None:
    f = DATA / rel
    if not f.exists():
        return None
    return dt.datetime.fromtimestamp(f.stat().st_mtime, dt.timezone.utc).strftime("%Y-%m-%d %H:%M:%S")


def commit_time(h: str) -> str:
    out = subprocess.run(["git", "-C", str(REPO), "show", "-s", "--format=%cI", h], capture_output=True, text=True)
    return dt.datetime.fromisoformat(out.stdout.strip()).astimezone(dt.timezone.utc).strftime("%Y-%m-%d %H:%M:%S")


def main() -> None:
    off = sorted((DATA / "official").glob("*.parquet"), key=lambda f: f.stat().st_mtime)
    bps_ind = [f for f in (DATA / "indicators").glob("*.parquet")
               if f.stem not in ("susenas", "susenas_raw", "comtrade_mirror", "portwatch", "portwatch_ports",
                                 "comtrade_idn_exports_by_partner")]
    bps_ind = sorted(bps_ind, key=lambda f: f.stat().st_mtime)
    freezes = json.loads((DATA / "freeze.json").read_text())
    runs = json.loads((DATA / "check_G-G1.json").read_text()).get("run_history") or []
    rel = lambda f: str(f.relative_to(DATA))
    t = {
        "official_first": mtime(rel(off[0])), "official_last": mtime(rel(off[-1])),
        "indicators_first": mtime(rel(bps_ind[0])), "indicators_last": mtime(rel(bps_ind[-1])),
        "prereg": commit_time(COMMITS["prereg"]), "prereg_commit": COMMITS["prereg"],
        "susenas": mtime("indicators/susenas.parquet"), "comtrade": mtime("indicators/comtrade_mirror.parquet"),
        "portwatch": mtime("indicators/portwatch.parquet"),
        "partners": mtime("indicators/comtrade_idn_exports_by_partner.parquet"),
        "loader_fixes": {k: {"commit": v, "time": commit_time(v)} for k, v in COMMITS.items() if k != "prereg"},
        "freezes": [{"frozen": f["frozen"], "digest": f["digest"]} for f in freezes],
        "freeze1": freezes[0]["frozen"].replace("T", " ").rstrip("Z"),
        "freeze2": freezes[-1]["frozen"].replace("T", " ").rstrip("Z") if len(freezes) > 1 else None,
        "run1": (runs[0]["computed"] or "").replace("T", " ").rstrip("Z") if runs else None,
        "run_last": (runs[-1]["computed"] or "").replace("T", " ").rstrip("Z") if runs else None,
    }
    (DATA / "timeline.json").write_text(json.dumps(t, indent=1))
    for k, v in t.items():
        if not isinstance(v, (list, dict)):
            print(f"  {k:18s} {v}")


if __name__ == "__main__":
    main()
