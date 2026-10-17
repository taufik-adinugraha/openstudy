"""Is the brightening more people or more wealth? (spec/revamp-2026-10.md: D-R5 with amendment A10; check C-R4.)

Each regency's light growth from 2018 to 2025 (the slope of the log of the case's deseasonalised trend), against its
population growth from 2020 to 2025 (BPS var 2790, revamp_bps.py) and its real GRDP growth from 2018 to 2025 (var 2194,
as the case's calibration holds it). Well-observed regencies only: at least 24 of the light months at 30% or more of
the regency's peak coverage. The check is the R² of light growth on population growth, unweighted; the R² on GRDP
growth, and on both together, are reported beside it.

Reads the case's published web data and data/bps_people.parquet; writes data/revamp/growth_regency.parquet and
data/revamp/checks_growth.json. Light enough for the laptop.

    uv run --no-project --with numpy --with pandas --with pyarrow python pipeline/revamp_growth.py
"""
from __future__ import annotations

import json

import numpy as np
import pandas as pd

import config

REV = config.DATA_DIR / "revamp"
PUB = config.CASE_DIR / "web" / "public" / "data"
LIGHT = ("2018-01", "2025-12")
POP_YEARS = range(2020, 2026)
GDP_YEARS = range(2018, 2026)
COV_OK, WELL_OBSERVED = 0.3, 24                                         # as plain_extract.py
PASS_R2 = 0.25


def slope(y: np.ndarray, x: np.ndarray) -> float:
    x = x - x.mean()
    return float((x * (y - y.mean())).sum() / (x * x).sum())


def r2(y: np.ndarray, *xs: np.ndarray) -> float:
    X = np.column_stack([np.ones(len(y)), *xs])
    beta, *_ = np.linalg.lstsq(X, y, rcond=None)
    resid = y - X @ beta
    return float(1 - (resid ** 2).sum() / ((y - y.mean()) ** 2).sum())


def main() -> int:
    REV.mkdir(parents=True, exist_ok=True)
    idx = json.loads((PUB / "index.json").read_text())
    led = json.loads((PUB / "ledger.json").read_text())
    cal = json.loads((PUB / "calibration.json").read_text())
    months = idx["months"]
    keep = [i for i, m in enumerate(months) if LIGHT[0] <= m <= LIGHT[1]]
    t = np.array(keep, dtype="float64") / 12.0                          # years

    gdp = {p["id"]: dict(zip(cal["scatter"]["years"], p["y"])) for p in cal["scatter"]["points"]}
    bps = pd.read_parquet(config.DATA_DIR / "bps_people.parquet")
    pop = bps[bps["var_id"] == 2790].pivot_table(index="xw_code", columns="year", values="value")

    rows = []
    for rid, r in led["regions"].items():
        tr = idx["regions"][rid]["tr"]
        assert len(tr) == len(months), (rid, len(tr), len(months))
        y = np.log(np.array([tr[i] for i in keep], dtype="float64"))
        s = r["series"]
        peak = max(v[2] for v in s.values())
        obs = sum(1 for i in keep if months[i] in s and s[months[i]][2] / peak >= COV_OK)
        g = gdp.get(rid, {})
        gy = [yr for yr in GDP_YEARS if yr in g]
        code = r["bps"]
        py = [yr for yr in POP_YEARS if code in pop.index and np.isfinite(pop.loc[code].get(yr, np.nan))]
        rows.append({
            "id": rid, "name": r["name"], "xw_code": code, "obs": obs, "well_observed": obs >= WELL_OBSERVED,
            "light_pct_yr": slope(y, t) * 100,
            "pop_pct_yr": slope(np.log(pop.loc[code, py].to_numpy(dtype="float64")), np.array(py, float)) * 100
            if len(py) >= 2 else np.nan,
            "gdp_pct_yr": slope(np.array([g[yr] for yr in gy]), np.array(gy, float)) * 100 if len(gy) >= 2 else np.nan,
            "pop_years": len(py), "gdp_years": len(gy),
        })
    df = pd.DataFrame(rows)
    df.to_parquet(REV / "growth_regency.parquet", index=False)

    w = df[df["well_observed"] & df[["light_pct_yr", "pop_pct_yr", "gdp_pct_yr"]].notna().all(axis=1)]
    y = w["light_pct_yr"].to_numpy()
    out = {
        "window": {"light": list(LIGHT), "population": [POP_YEARS[0], POP_YEARS[-1]], "gdp": [GDP_YEARS[0], GDP_YEARS[-1]]},
        "regencies": len(df), "well_observed": int(df["well_observed"].sum()), "used": len(w),
        "median_pct_yr": {k: float(w[k].median()) for k in ("light_pct_yr", "pop_pct_yr", "gdp_pct_yr")},
        "share_brightening": float((w["light_pct_yr"] > 0).mean()),
        "r2": {"population": r2(y, w["pop_pct_yr"].to_numpy()), "gdp": r2(y, w["gdp_pct_yr"].to_numpy()),
               "both": r2(y, w["pop_pct_yr"].to_numpy(), w["gdp_pct_yr"].to_numpy())},
        "spearman": {"population": float(w["light_pct_yr"].rank().corr(w["pop_pct_yr"].rank())),
                     "gdp": float(w["light_pct_yr"].rank().corr(w["gdp_pct_yr"].rank()))},
    }
    out["checks"] = {"C-R4": {"r2_population": out["r2"]["population"], "r2_gdp_beside": out["r2"]["gdp"],
                              "n": len(w), "pass_mark": PASS_R2, "passed": bool(out["r2"]["population"] >= PASS_R2)}}
    (REV / "checks_growth.json").write_text(json.dumps(out, indent=1))
    print(json.dumps(out, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
