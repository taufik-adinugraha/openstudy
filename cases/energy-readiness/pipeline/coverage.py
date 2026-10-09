"""What each loaded table covers: rows, levels, waves and missing values. Compares NOTHING with anything.

Run after loading and before the freeze; the record (data/coverage.json) shows what the checks will see.

    uv run python pipeline/coverage.py
"""

from __future__ import annotations

import json
import time

import pandas as pd

import config


def describe(p) -> dict:
    df = pd.read_parquet(p)
    out = {"rows": int(len(df)), "columns": list(df.columns)}
    for col in ("wave", "year", "level", "table", "item_id"):
        if col in df:
            out[col] = sorted(str(v) for v in df[col].dropna().unique())[:60]
    if "code" in df:
        out["codes"] = int(df["code"].nunique())
    out["missing"] = {c: int(df[c].isna().sum()) for c in df.columns if df[c].isna().any()}
    return out


def main() -> None:
    out = {"written": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "tables": {}}
    for sub in ("official", "programmes", "trackers", "village"):
        for p in sorted((config.DATA / sub).glob("*.parquet")):
            out["tables"][f"{sub}/{p.name}"] = describe(p)
    for f in ("official/podes_readers.json", "official/sources.json"):
        p = config.DATA / f
        if p.exists():
            out[f] = json.loads(p.read_text())
    (config.DATA / "coverage.json").write_text(json.dumps(out, indent=1, default=str))
    for k, v in out["tables"].items():
        print(f"  {k:45s} {v['rows']:>9,} rows  codes {v.get('codes', '-')}")


if __name__ == "__main__":
    main()
