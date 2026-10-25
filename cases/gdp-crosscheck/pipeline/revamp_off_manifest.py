"""Track OFFICIAL: list every file the track wrote under data/revamp/, with its size and SHA-256.

Run order of the track: revamp_off_pull_bps.py, revamp_off_pull_wdi.py, revamp_off_base2000.py, revamp_off_gm1.py,
revamp_off_contrib.py (G-M3, M-9), revamp_off_x13.py (G-M2), revamp_off_m10.py, revamp_off_m11.py, revamp_off_m12.py,
revamp_off_m13.py, then this file. Writes data/revamp/official/manifest_official.json.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from revamp_off_common import CHECKS, MEASURES, OFFICIAL, RAW, REVAMP, now_utc, sha256_file  # noqa: E402

MINE_CHECKS = ["G-M1", "G-M2", "G-M3"]
MINE_MEASURES = ["M-9", "M-10", "M-11", "M-12", "M-13"]


def main() -> None:
    files = sorted(p for p in OFFICIAL.glob("*") if p.is_file() and p.name != "manifest_official.json")
    files += [CHECKS / f"{i}.json" for i in MINE_CHECKS] + [MEASURES / f"{i}.json" for i in MINE_MEASURES]
    raw = sorted(p for p in RAW.rglob("*") if p.is_file())
    man = {"written_utc": now_utc(),
           "outputs": {str(p.relative_to(REVAMP)): {"bytes": p.stat().st_size, "sha256": sha256_file(p)} for p in files},
           "raw": {"files": len(raw), "bytes": sum(p.stat().st_size for p in raw),
                   "by_folder": {d.name: sum(p.stat().st_size for p in d.rglob('*') if p.is_file())
                                 for d in sorted(RAW.iterdir()) if d.is_dir()}}}
    (OFFICIAL / "manifest_official.json").write_text(json.dumps(man, indent=1) + "\n")
    print(json.dumps({"outputs": len(man["outputs"]), "raw": man["raw"]}, indent=1))


if __name__ == "__main__":
    main()
