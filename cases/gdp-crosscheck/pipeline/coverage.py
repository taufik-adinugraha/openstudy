"""What each loaded series covers: items, years, periods, holes. Compares NOTHING with GDP.

This is the evidence the pass marks are set from: which indicators have enough history for an
out-of-sample test, where the breaks are, which provinces are covered. Writes data/coverage.json.
"""

from __future__ import annotations

import json

import pandas as pd

from config import DATA


def describe(d: pd.DataFrame) -> dict:
    if d.empty:
        return {"rows": 0}
    out = {"rows": int(len(d))}
    if "year" in d:
        yrs = sorted(int(y) for y in pd.to_numeric(d["year"], errors="coerce").dropna().unique())
        out["years"] = [yrs[0], yrs[-1]]
        out["missing_years"] = sorted(set(range(yrs[0], yrs[-1] + 1)) - set(yrs))
    for col in ("item_label", "cat_label", "period_label"):
        if col in d:
            vals = d[col].dropna().unique()
            out[col.replace("_label", "s")] = int(len(vals))
            out[col.replace("_label", "_examples")] = [str(v) for v in vals[:6]]
    if {"year", "period_label"} <= set(d.columns):
        last = d.sort_values(["year", "period"]).iloc[-1]
        out["latest"] = f"{int(last['year'])} {last['period_label']}"
        out["cells_empty"] = int(d["value"].isna().sum())
    return out


def main() -> None:
    rec = {}
    for folder in ("official", "indicators"):
        for f in sorted((DATA / folder).glob("*.parquet")):
            rec[f"{folder}/{f.stem}"] = describe(pd.read_parquet(f))
    (DATA / "coverage.json").write_text(json.dumps(rec, indent=1, ensure_ascii=False))
    for k, v in rec.items():
        print(f"  {k:40s} rows {v.get('rows'):>7}  years {v.get('years')}  latest {v.get('latest')}  "
              f"items {v.get('items')}  gaps {v.get('missing_years')}")


if __name__ == "__main__":
    main()
