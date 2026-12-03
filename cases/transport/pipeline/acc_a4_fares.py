"""A4: the one-way cost of each trip's chosen way, by A3's fare code (acc_a3_fares.py) over A4's routing.

    python3 -I acc_a4_fares.py      # data/acc/a4/fares.parquet

Nothing in the pricing changes; only the ways and stops come from data/acc/a4/pt_buses20.parquet (variants main, half,
twice and fastest; walk_only is walking at both ends).
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import acc_common as C  # noqa: E402
import acc_a3_buses  # noqa: E402,F401  (resolves the buses' feed under data/acc/a3 before A3_WORK is re-pointed)
import acc_a3_fares as F3  # noqa: E402
import acc_a3_pt as P  # noqa: E402


def main() -> None:
    a3 = C.A3_WORK
    for n in ("trips_a.parquet", "ojek_stops.parquet", "ojek_legs.parquet", "gtfs"):
        link = C.A4_WORK / n
        if not link.exists():
            link.symlink_to(a3 / n)
    C.A3_WORK = C.A4_WORK
    P.SCENARIOS = {"buses20": [(v, C.OJEK_MAX_KM, C.OJEK_WAIT_MIN) for v in C.A4_VARIANTS]}
    F3.NET_FEED = {"buses20": "main"}
    F3.main()


if __name__ == "__main__":
    main()
