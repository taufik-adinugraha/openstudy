"""Revamp (spec revamp-2026-10, E-4): rebuild the case's own paddy-weighted onset on the laptop.

Why: the laptop's archived data (gs://raw-data-open-study/laptop-archive/2026-10-12/demo-cases/
el-nino-rice/data/) holds an onset.parquet built WITHOUT paddy weights (onset.json: weights
area 131, from before paddy.npz existed there). G-K1, whose weighting E-4 reuses, ran on the VM
with paddy weights, and the VM is off. The inputs are in the archive (the NESEA-Rice10 tiles, the
CHIRPS pentad cubes, the adm2 boundaries), so the case's own scripts are run here unchanged, in
the order the Makefile gives: paddy -> regions -> onset.

Nothing in the case's code is edited; this file only calls its main() functions. The rebuild is
accepted for E-4 only if it reproduces G-K1's published numbers (revamp_e4.py checks that).

    uv run --no-project --python-preference only-managed --python 3.12 \
        --with numpy --with pandas --with pyarrow --with rasterio --with geopandas --with shapely \
        python3 -I cases/el-nino-rice/pipeline/revamp_rebuild_onset.py [paddy] [regions] [onset]
"""

from __future__ import annotations

import sys
import time
from pathlib import Path

PIPELINE = Path(__file__).resolve().parent
sys.path.insert(0, str(PIPELINE))          # -I leaves the script's folder off sys.path

STEPS = ("paddy", "regions", "onset")


def main() -> None:
    steps = [s for s in sys.argv[1:] if s in STEPS] or list(STEPS)
    for s in steps:
        t0 = time.time()
        mod = __import__(s)
        print(f"== {s}")
        mod.main()
        print(f"   {s} done in {time.time() - t0:.0f} s")


if __name__ == "__main__":
    main()
