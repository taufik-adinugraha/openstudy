"""Each unit's rainfall: pentads, dasarian and days, 1981 to now, paddy-weighted.

A unit's rainfall is the mean of its CHIRPS cells weighted by (share of the cell inside the
unit) x (the cell's mapped paddy), as el-nino-rice/pipeline/onset.py computes a regency's; a
unit whose cells hold under MIN_PADDY_CELLS_HA of mapped paddy uses area weights instead and is
flagged. The area-weighted value is kept beside the primary in every row (mm_area).
Missing cells are left out of the mean (weights renormalised); a period with no cell is NaN.
Preliminary pentads and days fill only what the final record lacks, labelled source='prelim'.

Dasarian are BMKG's: pentads 1+2 = days 1-10, 3+4 = 11-20, 5+6 = 21 to month end; a dasarian
needs both of its pentads.

Writes data/series/{pentad,dasarian,daily}.parquet.
"""

from __future__ import annotations

import datetime as dt
import json

import numpy as np
import pandas as pd

from config import DATA, EL_NINO, NEW_REGIONS, REGIONS

OUT = DATA / "series"


def weights(region: str):
    cells = pd.read_parquet(DATA / "unit_cells.parquet")
    cells = cells[cells["region"] == region]
    summ = pd.read_parquet(DATA / "unit_summary.parquet")
    summ = summ[summ["region"] == region].set_index("unit_id")
    key = cells[["row", "col"]].drop_duplicates().reset_index(drop=True)
    key["k"] = np.arange(len(key))
    cells = cells.merge(key, on=["row", "col"])
    ids = list(summ.index)
    ri = {u: i for i, u in enumerate(ids)}
    w_area = np.zeros((len(ids), len(key)))
    w_paddy = np.zeros_like(w_area)
    for r in cells.itertuples():
        w_area[ri[r.unit_id], r.k] += r.area_ha
        w_paddy[ri[r.unit_id], r.k] += r.paddy_ha
    use_area = (summ["weights"] == "area").to_numpy()
    w_primary = np.where(use_area[:, None], w_area, w_paddy)
    return ids, key["row"].to_numpy(), key["col"].to_numpy(), w_primary, w_area


def reduce(cube: np.ndarray, rows, cols, w1, w2) -> tuple[np.ndarray, np.ndarray]:
    x = cube[:, rows, cols].astype("float64")
    ok = np.isfinite(x)
    x = np.where(ok, x, 0.0)
    out = []
    for w in (w1, w2):
        num, den = x @ w.T, ok.astype("float64") @ w.T
        with np.errstate(invalid="ignore", divide="ignore"):
            out.append(np.where(den > 0, num / den, np.nan))
    return out[0], out[1]


def pentad_cubes(region: str):
    base = EL_NINO / "chirps_pentad" if region == "java" else DATA / "chirps_pentad" / region
    for p in sorted(base.glob("*.npz"), key=lambda p: int(p.stem)):
        yield int(p.stem), np.load(p)["rain"], "final"
    for p in sorted((DATA / "chirps_prelim" / region).glob("pentad_*.npz")):
        yield int(p.stem.split("_")[1]), np.load(p)["rain"], "prelim"


def daily_cubes(region: str):
    for p in sorted((DATA / "chirps_daily" / region).glob("*.npz"), key=lambda p: int(p.stem)):
        yield int(p.stem), np.load(p)["rain"], "final"
    for p in sorted((DATA / "chirps_prelim" / region).glob("daily_*.npz")):
        yield int(p.stem.split("_")[1]), np.load(p)["rain"], "prelim"


def frame(region, ids, a, b, index: pd.DataFrame) -> pd.DataFrame:
    n, u = a.shape
    d = index.loc[index.index.repeat(u)].reset_index(drop=True)
    d["unit_id"] = np.tile(ids, n)
    d["mm"] = a.ravel().astype("float32")
    d["mm_area"] = b.ravel().astype("float32")
    d["region"] = region
    return d


def pentads(region: str, ids, rows, cols, w1, w2) -> pd.DataFrame:
    parts = {}
    for y, cube, src in pentad_cubes(region):
        a, b = reduce(cube, rows, cols, w1, w2)
        idx = pd.DataFrame({"year": y, "month": np.arange(72) // 6 + 1, "pentad": np.arange(72) % 6 + 1, "source": src})
        f = frame(region, ids, a, b, idx).dropna(subset=["mm"])
        parts.setdefault(y, []).append(f)
    out = []
    for y, fs in parts.items():
        f = pd.concat(fs).drop_duplicates(["unit_id", "year", "month", "pentad"], keep="first")   # final wins
        out.append(f)
    return pd.concat(out, ignore_index=True)


def dailies(region: str, ids, rows, cols, w1, w2) -> pd.DataFrame:
    parts = []
    for y, cube, src in daily_cubes(region):
        a, b = reduce(cube, rows, cols, w1, w2)
        dates = pd.date_range(dt.date(y, 1, 1), periods=cube.shape[0], freq="D")
        parts.append(frame(region, ids, a, b, pd.DataFrame({"date": dates, "source": src})).dropna(subset=["mm"]))
    d = pd.concat(parts, ignore_index=True)
    return d.drop_duplicates(["unit_id", "date"], keep="first")


def dasarian(p: pd.DataFrame) -> pd.DataFrame:
    p = p.copy()
    p["das"] = (p["pentad"] + 1) // 2
    p["prelim"] = p["source"] == "prelim"
    g = p.groupby(["region", "unit_id", "year", "month", "das"], as_index=False).agg(
        mm=("mm", "sum"), mm_area=("mm_area", "sum"), n=("mm", "count"), n_area=("mm_area", "count"),
        prelim=("prelim", "max"))
    g.loc[g["n_area"] < 2, "mm_area"] = np.nan
    g = g[g["n"] == 2].drop(columns=["n", "n_area"])           # a dasarian needs both of its pentads
    g["source"] = np.where(g["prelim"], "prelim", "final")
    return g.drop(columns="prelim").sort_values(["region", "unit_id", "year", "month", "das"]).reset_index(drop=True)


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    P, Dd = [], []
    rec = {}
    for region in REGIONS:
        ids, rows, cols, w1, w2 = weights(region)
        p = pentads(region, ids, rows, cols, w1, w2)
        P.append(p)
        rec[region] = {"units": len(ids), "pentad_years": [int(p["year"].min()), int(p["year"].max())],
                       "pentads_final": int((p["source"] == "final").sum() / len(ids)),
                       "pentads_prelim": int((p["source"] == "prelim").sum() / len(ids))}
        if region in NEW_REGIONS:
            d = dailies(region, ids, rows, cols, w1, w2)
            Dd.append(d)
            rec[region].update({"days_final": int((d["source"] == "final").sum() / len(ids)),
                                "days_prelim": int((d["source"] == "prelim").sum() / len(ids)),
                                "last_day": str(d["date"].max().date())})
        print(f"  {region}: {rec[region]}", flush=True)
    p = pd.concat(P, ignore_index=True)
    p.to_parquet(OUT / "pentad.parquet", index=False)
    dasarian(p).to_parquet(OUT / "dasarian.parquet", index=False)
    pd.concat(Dd, ignore_index=True).to_parquet(OUT / "daily.parquet", index=False)
    (OUT / "series.json").write_text(json.dumps(rec, indent=1))


if __name__ == "__main__":
    main()
