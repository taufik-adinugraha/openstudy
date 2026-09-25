"""When the rains start, per regency and season, 1981/82 to now, under BMKG's rule.

Each regency's rainfall is the paddy-weighted mean of its CHIRPS cells (definitions.PADDY_MAP;
area weights where a regency has too little mapped paddy, flagged). Pentads are paired into
BMKG's dasarian and the rule in config.ONSET_RULE is applied from 1 August (definitions, onset).
The rice case's rule (40 mm in 10 days, then no 10-day dry spell in the next 30, searched from
1 September at pentad steps) is computed beside it as the pre-registered sensitivity.

A season is dated only when every dasarian the rule needs exists; the current season stays
undated until its rain has fallen, and is never filled in from a forecast here.

Writes data/regency_pentad.parquet (the rainfall series, both weightings) and
data/onset.parquet (one row per regency and season).
"""

from __future__ import annotations

import datetime as dt
import json
import sys

import numpy as np
import pandas as pd

from config import DATA, ONSET_RULE, ONSET_SENSITIVITY
from definitions import MIN_PADDY_CELLS_HA

CUBES = DATA / "chirps_pentad"
PENTAD_DAY = (1, 6, 11, 16, 21, 26)
DASARIAN_DAY = (1, 11, 21)
RICE_RULE = {"accum_mm": ONSET_SENSITIVITY["ten_day_mm"], "dry_pair_mm": 10.0, "look_pentads": 6, "from": (9, 1)}


def regency_series(area_only: bool = False, cubes=CUBES):
    cells = pd.read_parquet(DATA / "regency_cells.parquet")
    regs = pd.read_parquet(DATA / "regencies.parquet").set_index("bps_code")
    has_paddy = (not area_only) and cells["paddy_ha"].notna().any()
    years = sorted(int(p.stem) for p in cubes.glob("*.npz"))
    key = cells[["row", "col"]].drop_duplicates().reset_index(drop=True)
    key["k"] = np.arange(len(key))
    cells = cells.merge(key, on=["row", "col"])
    codes = sorted(cells["bps_code"].unique())
    ri = {c: i for i, c in enumerate(codes)}
    w_area = np.zeros((len(codes), len(key)))
    w_paddy = np.zeros_like(w_area)
    for r in cells.itertuples():
        w_area[ri[r.bps_code], r.k] += r.area_ha
        if has_paddy:
            w_paddy[ri[r.bps_code], r.k] += r.paddy_ha
    paddy_total = w_paddy.sum(axis=1)
    use_area = paddy_total < MIN_PADDY_CELLS_HA
    w_primary = np.where(use_area[:, None], w_area, w_paddy)
    rows, cols = key["row"].to_numpy(), key["col"].to_numpy()
    out = []
    for y in years:
        cube = np.load(cubes / f"{y}.npz")["rain"][:, rows, cols].astype("float64")      # 72 x cells
        ok = np.isfinite(cube)
        x = np.where(ok, cube, 0.0)
        blocks = []
        for w in (w_primary, w_area):
            num = x @ w.T
            den = ok.astype("float64") @ w.T
            with np.errstate(invalid="ignore", divide="ignore"):
                blocks.append(pd.DataFrame(np.where(den > 0, num / den, np.nan), columns=codes))
        block, block_area = blocks
        block = block.stack(future_stack=True).rename("mm").reset_index()
        block_area = block_area.stack(future_stack=True).rename("mm_area").reset_index()
        block["mm_area"] = block_area["mm_area"].to_numpy()
        block.columns = ["p", "bps_code", "mm", "mm_area"]
        block["year"] = y
        out.append(block)
    s = pd.concat(out, ignore_index=True)
    s["month"] = s["p"] // 6 + 1
    s["pentad"] = s["p"] % 6 + 1
    s = s.drop(columns="p")
    weights = pd.DataFrame({"bps_code": codes, "paddy_ha_mapped": paddy_total,
                            "weights": np.where(use_area, "area", "paddy")})
    return s, weights, regs


def dasarian(s: pd.DataFrame) -> pd.DataFrame:
    s = s.copy()
    s["das"] = (s["pentad"] + 1) // 2                  # pentads 1+2 -> I, 3+4 -> II, 5+6 -> III
    d = s.groupby(["bps_code", "year", "month", "das"], as_index=False)["mm"].sum(min_count=2)
    return d.sort_values(["bps_code", "year", "month", "das"]).reset_index(drop=True)


def bmkg_onset(d: pd.DataFrame, seasons: list[int]) -> pd.DataFrame:
    thr, follow = ONSET_RULE["dasarian_mm"], ONSET_RULE["following_dasarian"]
    rows = []
    for code, g in d.groupby("bps_code"):
        g = g.reset_index(drop=True)
        v = g["mm"].to_numpy()
        ym = (g["year"] * 100 + g["month"]).to_numpy()
        for y in seasons:
            start = np.flatnonzero((g["year"] == y) & (g["month"] == 8) & (g["das"] == 1))
            end = np.flatnonzero((g["year"] == y + 1) & (g["month"] == 3) & (g["das"] == 3))
            if not len(start) or not len(end):
                continue
            a, b = int(start[0]), int(end[0])
            if b + follow >= len(v) or not np.isfinite(v[a:b + follow + 1]).all():
                rows.append({"bps_code": code, "season": y, "status": "undetermined"})
                continue
            hit = next((k for k in range(a, b + 1) if (v[k:k + follow + 1] >= thr).all()), None)
            aug1 = dt.date(y, 8, 1)
            if hit is None:
                rows.append({"bps_code": code, "season": y, "status": "censored",
                             "onset_date": dt.date(y + 1, 4, 1), "onset_days": (dt.date(y + 1, 4, 1) - aug1).days})
            else:
                day = DASARIAN_DAY[int(g.loc[hit, "das"]) - 1]
                date = dt.date(int(g.loc[hit, "year"]), int(g.loc[hit, "month"]), day)
                rows.append({"bps_code": code, "season": y, "status": "onset", "onset_date": date,
                             "onset_days": (date - aug1).days, "at_window_start": hit == a})
    return pd.DataFrame(rows)


def rice_rule_onset(s: pd.DataFrame, seasons: list[int]) -> pd.DataFrame:
    r = RICE_RULE
    rows = []
    for code, g in s.sort_values(["year", "month", "pentad"]).groupby("bps_code"):
        g = g.reset_index(drop=True)
        v = g["mm"].to_numpy()
        dates = [dt.date(int(y), int(m), PENTAD_DAY[int(p) - 1]) for y, m, p in zip(g["year"], g["month"], g["pentad"])]
        for y in seasons:
            lo, hi = dt.date(y, *r["from"]), dt.date(y + 1, 3, 31)
            sel = [i for i, t in enumerate(dates) if lo <= t <= hi]
            if not sel or sel[-1] + 2 + r["look_pentads"] > len(v):
                continue
            hit = None
            for i in sel:
                if not (np.isfinite(v[i]) and np.isfinite(v[i + 1])) or v[i] + v[i + 1] < r["accum_mm"]:
                    continue
                nxt = v[i + 2:i + 2 + r["look_pentads"]]
                if np.nanmin(nxt[:-1] + nxt[1:]) < r["dry_pair_mm"]:
                    continue
                hit = i
                break
            aug1 = dt.date(y, 8, 1)
            end = hit is None
            date = dt.date(y + 1, 4, 1) if end else dates[hit]
            rows.append({"bps_code": code, "season": y, "onset40_days": (date - aug1).days, "censored40": end})
    return pd.DataFrame(rows)


def main() -> None:
    area_only = "--area-only" in sys.argv
    s, weights, regs = regency_series(area_only)
    s.to_parquet(DATA / "regency_pentad.parquet", index=False)
    d = dasarian(s)
    d.to_parquet(DATA / "regency_dasarian.parquet", index=False)
    seasons = list(range(int(s["year"].min()), int(s["year"].max())))
    on = bmkg_onset(d, seasons).merge(rice_rule_onset(s, seasons), on=["bps_code", "season"], how="left")
    on = on.merge(weights, on="bps_code").merge(regs[["name", "province"]], left_on="bps_code", right_index=True)
    on["java"] = on["province"].isin(["DKI Jakarta", "Jawa Barat", "Jawa Tengah", "DI Yogyakarta", "Jawa Timur", "Banten"])
    on.to_parquet(DATA / "onset.parquet", index=False)
    prelim = DATA / "chirps_prelim"
    if list(prelim.glob("*.npz")):                     # the season under way, provisional only
        sp, _, _ = regency_series(area_only, prelim)
        dp = dasarian(sp).dropna(subset=["mm"])
        dp.to_parquet(prelim / "regency_dasarian_prelim.parquet", index=False)
    summary = {"seasons": [seasons[0], seasons[-1]], "regencies": int(on["bps_code"].nunique()),
               "status": on["status"].value_counts().to_dict(),
               "weights": weights["weights"].value_counts().to_dict(), "area_only_run": area_only}
    (DATA / "onset.json").write_text(json.dumps(summary, indent=1, default=str))
    print(" ", summary)


if __name__ == "__main__":
    main()
