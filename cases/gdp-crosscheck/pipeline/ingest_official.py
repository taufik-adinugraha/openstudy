"""Load the official figures: BPS quarterly GDP and provincial GDP, both sides (config.OFFICIAL).

Writes data/official/<name>.parquet (tidy rows with labels) and data/official/meta.json. Loads only;
nothing here compares the figures with anything.
"""

from __future__ import annotations

import json

from bps import table
from config import DATA, OFFICIAL, OFFICIAL_YEARS


def main() -> None:
    out = DATA / "official"
    out.mkdir(parents=True, exist_ok=True)
    meta = {}
    for name, spec in OFFICIAL.items():
        d, m = table(spec["var"], OFFICIAL_YEARS)
        d.to_parquet(out / f"{name}.parquet", index=False)
        meta[name] = {**spec, **m, "rows": len(d),
                      "years": [int(d["year"].min()), int(d["year"].max())] if len(d) else None}
        print(f"  {name}: var {spec['var']}, {len(d)} rows, {meta[name]['years']}  {m.get('title')}")
    (out / "meta.json").write_text(json.dumps(meta, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main()
