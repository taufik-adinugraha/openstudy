"""Load the independent indicators held in BPS tables (config.INDICATORS_BPS).

Writes data/indicators/<name>.parquet and data/indicators/meta.json. Loads only.
"""

from __future__ import annotations

import json

from bps import table
from config import DATA, INDICATOR_YEARS, INDICATORS_BPS


def main() -> None:
    out = DATA / "indicators"
    out.mkdir(parents=True, exist_ok=True)
    meta = {}
    for name, spec in INDICATORS_BPS.items():
        d, m = table(spec["var"], INDICATOR_YEARS)
        d.to_parquet(out / f"{name}.parquet", index=False)
        meta[name] = {**spec, **m, "rows": len(d),
                      "years": [int(d["year"].min()), int(d["year"].max())] if len(d) else None}
        print(f"  {name}: var {spec['var']}, {len(d)} rows, {meta[name]['years']}  {m.get('title')}")
    (out / "meta.json").write_text(json.dumps(meta, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main()
