"""Check G-A4 as amendment A13 sets it (spec/revamp-2026-10.md, 7 November 2026). Writes web/src/data/ga4.json.

The record's yearly national light against Suomi NPP's own yearly composite (VNP46A4), the other satellite, for each
year 2018 to 2025. Pass: Pearson r >= 0.95 over the eight years. Reported beside it, with no pass mark: the correlation
of the seven year-to-year changes in the logarithms, and the same two numbers against NOAA-20's own yearly composite
(VJ146A4), which checks the monthly processing rather than the satellite.

  record      the mean of the twelve national monthly values of `sol_fill` (index_monthly.parquet, level "national")
  VNP46A4     each regency's sum of the yearly composite after zonal.apply_masks, times one minus the regency's mean
              monthly flare_share that year in the record, summed over the regencies
  VJ146A4     the same, from the sums already in data/derived/annual_sol.parquet (made by replicate.py, same masks)

Needs, for each year 2018 to 2025, data/raw/bm/YYYY-01/VNP46A4_radiance.tif and VNP46A4_nobs.tif:

    for y in 2018 2019 2020 2021 2022 2023 2024 2025; do python pipeline/ingest.py --month $y-01 --products VNP46A4; done

About 1.4 GB of tiles a year (18 tiles). The tiles in raw/bm/YYYY-01/h5/ can be deleted once a year's mosaic is
written. Also needs data/index_monthly.parquet and the boundaries (config.BOUNDARIES).
"""
from __future__ import annotations

import datetime as dt
import json
import sys

import numpy as np
import pandas as pd

import config

YEARS = list(range(2018, 2026))
PASS_MARK = 0.95
INDEX = config.DATA_DIR / "index_monthly.parquet"
ANNUAL = config.DATA_DIR / "derived" / "annual_sol.parquet"
OUT = config.CASE_DIR / "web" / "src" / "data" / "ga4.json"


def record_by_year(idx: pd.DataFrame) -> pd.Series:
    nat = idx[idx["level"] == "national"].copy()
    nat["year"] = nat["month"].str[:4].astype(int)
    nat = nat[nat["year"].isin(YEARS)]
    months = nat.groupby("year").size()
    assert (months == 12).all() and list(months.index) == YEARS, f"the record lacks months: {months.to_dict()}"
    return nat.groupby("year")["sol_fill"].mean()


def flare_by_regency_year(idx: pd.DataFrame) -> pd.Series:
    reg = idx[idx["level"] == "regency"].copy()
    reg["year"] = reg["month"].str[:4].astype(int)
    reg = reg[reg["year"].isin(YEARS)]
    return reg.groupby(["region_id", "year"])["flare_share"].mean().fillna(0.0)


def deflared_total(sums: pd.Series, flare: pd.Series, year: int) -> float:
    f = flare.xs(year, level="year").reindex(sums.index).fillna(0.0)
    return float((sums * (1.0 - f)).sum())


def vnp46a4_by_year(flare: pd.Series) -> pd.Series:
    import geopandas as gpd
    from exactextract import exact_extract

    import zonal

    gdf = gpd.read_file(config.BOUNDARIES)[[config.REGION_ID, "geometry"]]
    out = {}
    for y in YEARS:
        month = f"{y}-01"
        raw = config.DATA_DIR / "raw" / "bm" / month
        for layer in ("radiance", "nobs"):
            path = raw / f"VNP46A4_{layer}.tif"
            if not path.exists():
                sys.exit(f"[ga4] missing {path}: run pipeline/ingest.py --month {month} --products VNP46A4 first")
        masked, health = zonal.apply_masks(month, "VNP46A4")
        res = exact_extract(str(masked), gdf, ["sum"], output="pandas")
        sums = pd.Series(res["sum"].to_numpy(), index=gdf[config.REGION_ID].to_numpy())
        out[y] = deflared_total(sums, flare, y)
        print(f"[ga4] {y} VNP46A4: masked {health['masked_share']:.1%}, national light {out[y]:,.0f}")
    return pd.Series(out)


def vj146a4_by_year(flare: pd.Series) -> pd.Series:
    annual = pd.read_parquet(ANNUAL)
    out = {}
    for y in YEARS:
        rows = annual[(annual["year"] == y) & (annual["product"] == "VJ146A4")]
        assert len(rows), f"annual_sol.parquet holds no VJ146A4 for {y}"
        out[y] = deflared_total(rows.set_index("region_id")["sol"], flare, y)
    return pd.Series(out)


def compare(record: pd.Series, other: pd.Series) -> dict:
    a, b = record.loc[YEARS].to_numpy(float), other.loc[YEARS].to_numpy(float)
    da, db = np.diff(np.log(a)), np.diff(np.log(b))
    return {
        "r_levels": float(np.corrcoef(a, b)[0, 1]),
        "r_changes": float(np.corrcoef(da, db)[0, 1]),
        "values": [float(v) for v in b],
        "change_pct": [float(100 * (np.exp(v) - 1)) for v in db],
    }


def main() -> int:
    idx = pd.read_parquet(INDEX)
    record = record_by_year(idx)
    flare = flare_by_regency_year(idx)
    snpp = compare(record, vnp46a4_by_year(flare))
    noaa20 = compare(record, vj146a4_by_year(flare))
    rec = record.loc[YEARS].to_numpy(float)
    out = {
        "check": "G-A4",
        "amendment": "A13, 7 November 2026 (spec/revamp-2026-10.md)",
        "years": YEARS,
        "pass_mark": PASS_MARK,
        "record": {"values": [float(v) for v in rec],
                   "change_pct": [float(100 * (np.exp(v) - 1)) for v in np.diff(np.log(rec))]},
        "vnp46a4": snpp,
        "vj146a4": noaa20,
        "result": snpp["r_levels"],
        "verdict": "pass" if snpp["r_levels"] >= PASS_MARK else "fail",
        "made": dt.date.today().isoformat(),
    }
    OUT.write_text(json.dumps(out, indent=1) + "\n")
    print(f"[ga4] r = {snpp['r_levels']:.3f} against Suomi NPP ({out['verdict']}; mark {PASS_MARK}); "
          f"changes r = {snpp['r_changes']:.3f}. NOAA-20's own yearly: r = {noaa20['r_levels']:.3f}, "
          f"changes r = {noaa20['r_changes']:.3f}. Wrote {OUT.relative_to(config.CASE_DIR)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
