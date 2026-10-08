"""What each loaded table covers: rows, provinces, years. Compares NOTHING.

Written to data/coverage.json after the loaders run and before any source value, index value or check
is computed, so the record shows what was known about the data when the definitions were finalised.
"""

from __future__ import annotations

import json
import time

import numpy as np
import pandas as pd

import config


def describe(path) -> dict:
    df = pd.read_parquet(path)
    d = {"rows": int(len(df)), "columns": [str(c) for c in df.columns][:40]}
    if "province_code" in df.columns:
        codes = df["province_code"].dropna().astype(str)
        d["provinces"] = int(codes[codes.str.fullmatch(r"\d{2}")].nunique())
    for c in ("year", "Year", "edition", "year_asked"):
        if c in df.columns:
            ys = sorted({int(y) for y in pd.to_numeric(df[c], errors="coerce").dropna()})
            if ys:
                d[f"{c}_range"] = [ys[0], ys[-1], len(ys)]
    return d


def main() -> None:
    out = {"written": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "tables": {}}
    for sub in ("official", "trackers", "satellite"):
        for p in sorted((config.DATA / sub).glob("*.parquet")):
            out["tables"][f"{sub}/{p.name}"] = describe(p)
    npz = config.DATA / "satellite" / "no2_temis_indonesia.npz"
    if npz.exists():
        z = np.load(npz)
        months = list(z["months"])
        out["no2"] = {"months": [months[0], months[-1]], "n_months": len(months), "grid": list(z["no2"].shape[1:]),
                      "valid_share_by_year": {y: float(np.isfinite(z["no2"][[m.startswith(y) for m in months]]).mean())
                                              for y in sorted({m[:4] for m in months})}}
    for f in ("inputs.json", "official/esdm_checks.json", "official/djpk_status.json", "trackers/crea_checks.json",
              "trackers/celios_checks.json"):
        p = config.DATA / f
        if p.exists():
            out[f] = json.loads(p.read_text())
    (config.DATA / "coverage.json").write_text(json.dumps(out, indent=1, default=str))
    for k, v in out["tables"].items():
        print(f"  {k:55s} {v['rows']:>8,} rows  {({x: v[x] for x in v if x.endswith('_range') or x == 'provinces'})}")
    if "no2" in out:
        print(f"  no2: {out['no2']['months']} {out['no2']['grid']}")


if __name__ == "__main__":
    main()
