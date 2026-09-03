"""Turn the per-cell panel into the day-by-day raster a convolution can read.

The panel is 4,748,695 rows of cell-days over 1,955 land cells and 2,429 days, and
every year file is a complete rectangle — 1,955 x 366 for 2016, with no gaps — so the
pivot is exact and nothing is imputed. The cells sit on the native 0.25-degree ERA5
grid, 61 rows by 97 columns from lat -9..6 and lon 95..119, which makes the reshape a
direct scatter rather than a regridding.

Output, one npz per year:
    x     (days, 52, 61, 97) float16   the features, sea filled with the land mean
    y     (days,  3, 61, 97) int8      fire at leads 1, 3, 7; -1 where there is no cell
    land  (61, 97)           bool      which positions carry a target
    days  (days,)            int32     the day key, so folds can be cut by season

WHAT IS EXCLUDED, AND WHY IT MATTERS
------------------------------------
Of 66 panel columns, 52 are features. The 14 that are not:

    y1 y3 y7                                the targets
    fc_rain_lead fc_vpd_lead fc_rh_lead     THE TRAP. These are weather observed over
                                            the lead window — the future. panel_meta
                                            lists them in forecast_path_drops and the
                                            case's own note calls that path "an upper
                                            bound, not an operational system". The
                                            baseline's 0.8700 is the forecast path, so
                                            including these would beat it trivially and
                                            meaninglessly.
    clat clon                               grid coordinates, used to place the cell.
                                            Not channels: position is already implicit
                                            in a raster, and handing a convolution its
                                            own latitude invites it to memorise where
                                            fires happen instead of why.
    adm1_name adm1_iso country              administrative labels. Excluded for the
                                            same reason and more sharply: they would
                                            let the model identify a held-out region
                                            directly, which defeats 2-degree spatial
                                            blocking.
    is_anchor                               a flag marking the held-out anchor years.
                                            Metadata about the experiment, not about
                                            the world.
    cell day                                keys.

feature_lag_days is 1, so every retained feature is from days <= t and there is no
same-day leakage to worry about beyond the three above.

SEA CELLS
---------
1,955 of 5,917 positions are land. The panel has no rows for the rest, so those
positions get the land mean of each channel — which is zero once normalised — and the
land mask ships as its own channel so the network is told rather than left to infer
it. They stay inside the convolution's field of view on purpose: smoke crosses water.
"""

from __future__ import annotations

import json
import pathlib
import sys
import time

import numpy as np
import pyarrow.parquet as pq

ROOT = pathlib.Path(__file__).resolve().parents[2]
PANEL = ROOT / "data" / "panel"
STATIC = ROOT / "data" / "cell_static.parquet"
OUT = ROOT / "data" / "dl_raster"

LAT0, LAT1, LON0, LON1, DEG = 6.0, -9.0, 95.0, 119.0, 0.25
ROWS, COLS = 61, 97

TARGETS = ["y1", "y3", "y7"]
EXCLUDE_KEYS = ["cell", "day"]
EXCLUDE_GEOM = ["clat", "clon"]
EXCLUDE_CATEG = ["adm1_name", "adm1_iso", "country"]
EXCLUDE_META = ["is_anchor"]

# Counts, radiative energies and rainfall accumulations: non-negative and heavy-tailed.
# frp_30d reaches 202,931, which overflowed float16 at 153 positions and silently
# became inf. log1p fixes that, but the better reason is distributional — a linear
# channel with a 200,000 maximum dominates any normalisation and hands the network a
# useless input whatever the dtype. The list is NAMED rather than chosen by a threshold
# on the data, so it carries no information from any fold.
LOG1P_CHANNELS = [
    "frp_sum", "frp_30d",
    "n_fire", "fire_7d", "fire_30d", "fire_365d",
    "nbr_fire", "nbr_fire_7d", "nbr_fire_30d",
    "rain_mm", "rain_1d", "rain_7d", "rain_30d", "rain_90d",
]


def feature_columns() -> tuple[list[str], list[str]]:
    meta = json.loads((ROOT / "data" / "panel_meta.json").read_text())
    drops = list(meta["forecast_path_drops"])
    cols = list(pq.ParquetFile(sorted(PANEL.glob("*.parquet"))[0]).schema.names)
    excluded = (EXCLUDE_KEYS + EXCLUDE_GEOM + EXCLUDE_CATEG + EXCLUDE_META
                + TARGETS + drops)
    feats = [c for c in cols if c not in set(excluded)]
    return feats, excluded


def grid_index() -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Sorted cell ids, their flat raster positions, and the land mask.

    `cell` is not a small index — it is a signed encoded id running -3,596,020 to
    2,404,076, consecutive along longitude and negative south of the equator. An
    array indexed by it would need six million slots and could not hold the negative
    half at all, so the mapping is a sorted-array lookup instead.
    """
    t = pq.read_table(STATIC, columns=["cell", "clat", "clon", "is_land"])
    cell = np.asarray(t.column("cell").to_numpy())
    lat = np.asarray(t.column("clat").to_numpy(), dtype=np.float64)
    lon = np.asarray(t.column("clon").to_numpy(), dtype=np.float64)
    land = np.asarray(t.column("is_land").to_numpy()).astype(bool)

    r = np.rint((LAT0 - lat) / DEG).astype(np.int32)
    c = np.rint((lon - LON0) / DEG).astype(np.int32)
    assert r.min() == 0 and r.max() == ROWS - 1, f"rows {r.min()}..{r.max()}"
    assert c.min() == 0 and c.max() == COLS - 1, f"cols {c.min()}..{c.max()}"
    # every position claimed exactly once, or the grid is not what it seems
    flat = r * COLS + c
    assert len(np.unique(flat)) == len(flat) == ROWS * COLS, "grid is not a bijection"

    order = np.argsort(cell)
    landmask = np.zeros(ROWS * COLS, dtype=bool)
    landmask[flat[land]] = True
    return cell[order], flat[order], landmask.reshape(ROWS, COLS)


def positions_for(cell_sorted: np.ndarray, flat_sorted: np.ndarray,
                  cells: np.ndarray) -> np.ndarray:
    ix = np.searchsorted(cell_sorted, cells)
    assert ix.max() < len(cell_sorted), "a panel cell is beyond cell_static"
    assert np.array_equal(cell_sorted[ix], cells), "a panel cell is not in cell_static"
    return flat_sorted[ix]


def build_year(path: pathlib.Path, feats: list[str], cell_sorted: np.ndarray,
               flat_sorted: np.ndarray, landmask: np.ndarray) -> dict:
    t = pq.read_table(path, columns=EXCLUDE_KEYS + feats + TARGETS,
                      memory_map=True)
    cell = np.asarray(t.column("cell").to_numpy())
    day = np.asarray(t.column("day").to_numpy())

    udays, day_ix = np.unique(day, return_inverse=True)
    pos = positions_for(cell_sorted, flat_sorted, cell)

    D = len(udays)
    # float16 from the outset. Allocating this float32 and casting at the end doubled
    # the peak to ~830 MB, which does not fit the site VM's 1.3 GB with no swap — and
    # that box serves the live site, so an OOM kill there is not a slow build, it is an
    # outage. One channel is float32 at a time: 8.7 MB rather than 450.
    x = np.zeros((D, len(feats), ROWS * COLS), dtype=np.float16)
    y = np.full((D, len(TARGETS), ROWS * COLS), -1, dtype=np.int8)
    lm = landmask.reshape(-1)
    LOG1P_SET = set(LOG1P_CHANNELS)

    for fi, f in enumerate(feats):
        v = np.asarray(t.column(f).to_numpy(), dtype=np.float32)
        v = np.nan_to_num(v, nan=0.0, posinf=0.0, neginf=0.0)
        if f in LOG1P_SET:
            assert v.min() >= 0.0, f"{f} is negative; log1p would not be defined"
            v = np.log1p(v)
        plane = np.zeros((D, ROWS * COLS), dtype=np.float32)
        plane[day_ix, pos] = v
        # sea positions take the land mean of the day, so that after normalisation
        # they sit at zero rather than at a cliff edge the filters would learn
        plane[:, ~lm] = plane[:, lm].mean(axis=1, keepdims=True)
        x[:, fi, :] = plane.astype(np.float16)
        del plane

    for ti, tname in enumerate(TARGETS):
        v = np.asarray(t.column(tname).to_numpy()).astype(np.int8)
        y[:, ti, :][day_ix, pos] = v

    # a warning is not enough: an inf in the input would train silently and wrongly
    assert np.isfinite(x).all(), "non-finite values survived into the raster"
    return {"x": x.reshape(D, len(feats), ROWS, COLS),
            "y": y.reshape(D, len(TARGETS), ROWS, COLS),
            "days": udays.astype(np.int32)}


def main() -> int:
    only = sys.argv[1] if len(sys.argv) > 1 else None
    feats, excluded = feature_columns()
    cell_sorted, flat_sorted, landmask = grid_index()
    OUT.mkdir(parents=True, exist_ok=True)
    print(f"  {len(feats)} features, {len(excluded)} columns excluded")
    print(f"  grid {ROWS}x{COLS} at {DEG} deg · {int(landmask.sum()):,} land of "
          f"{landmask.size:,} positions\n")

    files = sorted(PANEL.glob("*.parquet"))
    if only:
        files = [f for f in files if f.stem == only]
        if not files:
            print(f"  no panel year {only}")
            return 1

    t0 = time.time()
    manifest = []
    for p in files:
        r = build_year(p, feats, cell_sorted, flat_sorted, landmask)
        dest = OUT / f"{p.stem}.npz"
        np.savez(dest, **r, land=landmask)
        mb = dest.stat().st_size / 1e6
        # a target must exist exactly on land and nowhere else
        got = (r["y"][:, 0, :, :] >= 0)
        assert np.array_equal(got[0], landmask), f"{p.stem}: targets are not on land"
        pos_rate = float((r["y"][:, 0][got] == 1).mean())
        manifest.append({"year": p.stem, "days": int(len(r["days"])),
                         "mb": round(mb, 1), "base_rate_lead1": round(pos_rate, 6)})
        print(f"  {p.stem}  {len(r['days']):4} days  {mb:7.1f} MB  "
              f"base rate {pos_rate:.4f}  {time.time() - t0:5.0f}s", flush=True)
        del r

    (OUT / "manifest.json").write_text(json.dumps({
        "grid": {"rows": ROWS, "cols": COLS, "deg": DEG,
                 "lat": [LAT1, LAT0], "lon": [LON0, LON1]},
        "land_cells": int(landmask.sum()), "positions": int(landmask.size),
        "features": feats, "targets": TARGETS, "excluded": excluded,
        "log1p_channels": LOG1P_CHANNELS,
        "note": ("Sea positions carry the land mean of each channel and are marked in "
                 "the land mask. Targets are -1 off land. Lead-window weather "
                 "(fc_*_lead) is excluded to stay on the forecast path the baseline "
                 "was scored on. Counts, radiative energies and rainfall accumulations "
                 "are stored as log1p — a named, data-independent transform, because "
                 "frp_30d reaches 202,931 and overflowed float16 to inf."),
        "years": manifest,
    }, indent=1))
    print(f"\n  wrote {OUT.relative_to(ROOT)}/  ({len(manifest)} year(s))")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
