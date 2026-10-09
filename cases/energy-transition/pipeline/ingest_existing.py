"""Inputs reused from another case: the night-lights case's monthly regency ledger, its per-regency flare
shares and the regency boundaries it used.

Nothing is recomputed here. The files are linked into data/existing/ and their SHA-256 recorded in
data/inputs.json, so the freeze covers exactly the bytes this case read.

    uv run python pipeline/ingest_existing.py
"""

from __future__ import annotations

import json
import time

import config
import util

FILES = {
    "nightlights_ledger": "ledger.parquet",
    "nightlights_flares": "flares_regency.parquet",
    "nightlights_stats": "stats.json",
    "regency_boundaries": "boundaries/geoBoundaries-IDN-ADM2.geojson",
    "regency_crosswalk": "crosswalk/region_crosswalk.csv",
}


def main() -> None:
    out = config.DATA / "existing"
    out.mkdir(parents=True, exist_ok=True)
    inputs = {}
    for name, rel in FILES.items():
        src = config.NIGHTLIGHTS_CASE / rel
        if not src.exists():
            raise SystemExit(f"{src} is missing: copy the night-lights case's data to this machine first")
        dest = out / src.name
        if dest.exists() or dest.is_symlink():
            dest.unlink()
        dest.symlink_to(src)
        inputs[name] = {"source": str(src.relative_to(config.REPO)), "sha256": util.sha256(src),
                        "bytes": src.stat().st_size}
        print(f"  [existing] {name}: {inputs[name]['bytes']:,} bytes")
    (config.DATA / "inputs.json").write_text(json.dumps(
        {"linked": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "inputs": inputs}, indent=1))


if __name__ == "__main__":
    main()
