"""Stage 3a · NASA GEOS-CF at each station's cell: the baseline and the main input.

Two anonymous zarr stores on s3://smce-geos-cf-public (read over HTTPS, one chunk object at a time):
  v1 replay  geos-cf-rpl.zarr     hourly, 2018-01-01 00:30 -> 2026-01-02 11:30 UTC, chunks [744 h, (1,) 50, 50]
  v2 replay  geos-cf-v2-rpl.zarr  hourly, 2025-08-04 09:30 -> 2026-08-31 23:30 UTC, chunks [663 h, (1,) 50, 50]

THE TIME AXIS IS NOT THE ARRAY INDEX. Both stores were appended with overlapping months: v1 holds
85,668 time steps for 70,164 distinct hours (May 2024 is written 13 times), v2 holds 10,143 steps for
9,423 hours (September 2025 twice), and some of the superseded copies are partly fill or have no chunk
object at all (404). Where two copies are both valid they were identical on every sampled hour. So the
time coordinate is read in full, every distinct hour is mapped to its copies (latest write first), and
each hour takes the first copy that holds a real value. Chunks holding only unneeded copies are never
fetched. Beyond the last real hour the arrays are fill and the time values are zero.

Only the chunks covering station cells are read; each chunk is decoded, the station cells are sliced
out and the chunk is dropped. What is kept on disk is the hourly series at the station cells, one .npy
per (version, variable, spatial chunk) under data/gcf_parts/ -- the resumable unit.

`daily` then turns the hourly cell series into LOCAL-day values per (cell, UTC offset): means (at least
GCF_MIN_HOURS of 24), precipitation as a daily total, boundary-layer height also as a daily maximum,
wind speed as the mean of hourly speeds. Output: data/geoscf_days.parquet (long: one row per cell,
offset, version and local day) and data/geoscf_meta.json (what was read, what was missing).
"""

from __future__ import annotations

import argparse
import json
import time
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor

import numcodecs
import numpy as np
import pandas as pd

import config
import util
from util import log

PARTS = config.DATA_DIR / "gcf_parts"
ST = config.DATA_DIR / "stations.parquet"
OUT = config.DATA_DIR / "geoscf_days.parquet"
META = config.DATA_DIR / "geoscf_meta.json"
CS = config.GCF_SPATIAL_CHUNK


def zmeta(store: str) -> dict:
    return util.get(f"{config.GCF_BUCKET}/{store}/.zmetadata", timeout=120).json()["metadata"]


def time_axis(store: str, meta: dict) -> np.ndarray:
    m = meta["time/.zarray"]
    codec = numcodecs.get_codec(m["compressor"])
    n, ct = m["shape"][0], m["chunks"][0]
    parts = []
    for k in range(-(-n // ct)):
        r = util.get(f"{config.GCF_BUCKET}/{store}/time/{k}", timeout=120)
        parts.append(np.frombuffer(codec.decode(r.content), dtype=m["dtype"]))
    return np.concatenate(parts)[:n].astype(np.int64)


def hour_copies(t: np.ndarray) -> tuple[np.ndarray, list[list[int]]]:
    """Distinct hours (ascending) and, for each, its array indices latest-first.
    Trailing zeros past the last real hour are not copies of hour 0."""
    last_real = int(np.max(np.nonzero(t)[0])) if np.any(t) else 0
    idx = np.arange(last_real + 1)
    tt = t[: last_real + 1]
    order = np.lexsort((-idx, tt))
    hours, first = np.unique(tt[order], return_index=True)
    bounds = list(first) + [len(order)]
    copies = [list(idx[order][bounds[k]:bounds[k + 1]]) for k in range(len(hours))]
    return hours, copies


def station_cells(st: pd.DataFrame) -> dict[tuple[int, int], list[tuple[int, int]]]:
    cells = sorted(set(zip(st["gcf_i"].astype(int), st["gcf_j"].astype(int))))
    by_chunk: dict[tuple[int, int], list[tuple[int, int]]] = defaultdict(list)
    for i, j in cells:
        by_chunk[(i // CS, j // CS)].append((i, j))
    return dict(by_chunk)


class ChunkReader:
    def __init__(self, store: str, var: str, zarray: dict):
        self.base = f"{config.GCF_BUCKET}/{store}/{var}"
        self.m = zarray
        self.codec = numcodecs.get_codec(zarray["compressor"])
        self.four_d = len(zarray["chunks"]) == 4
        self.ct = zarray["chunks"][0]
        self.bytes = 0
        self.missing = 0

    def cells(self, k: int, ci: int, cj: int, cells: list[tuple[int, int]]) -> np.ndarray | None:
        key = f"{k}.0.{ci}.{cj}" if self.four_d else f"{k}.{ci}.{cj}"
        r = util.get(f"{self.base}/{key}", timeout=180, ok404=True)
        if r is None:
            self.missing += 1
            return None
        self.bytes += len(r.content)
        a = np.frombuffer(self.codec.decode(r.content), dtype=self.m["dtype"])
        a = a.reshape(self.m["chunks"])
        if self.four_d:
            a = a[:, 0]
        ii = np.array([i - ci * CS for i, _ in cells])
        jj = np.array([j - cj * CS for _, j in cells])
        v = a[:, ii, jj].astype(np.float32)             # [ct, ncells]; the 7 MB chunk is dropped here
        v[(v > config.GCF_FILL_ABOVE) | ~np.isfinite(v)] = np.nan
        return v


def extract(ver: str, only_vars: set[str] | None) -> dict:
    spec = config.GCF_STORES[ver]
    store = spec["store"]
    meta = zmeta(store)
    t = time_axis(store, meta)
    hours, copies = hour_copies(t)
    st = pd.read_parquet(ST)
    by_chunk = station_cells(st)
    info = {"store": store, "t0": spec["t0"], "n_steps": int(len(t)), "n_hours": int(len(hours)),
            "n_duplicate_hours": int(sum(len(c) > 1 for c in copies)),
            "first_hour": str(pd.Timestamp(spec["t0"]) + pd.Timedelta(hours=int(hours[0]))),
            "last_hour": str(pd.Timestamp(spec["t0"]) + pd.Timedelta(hours=int(hours[-1]))),
            "spatial_chunks": {f"{a}_{b}": len(c) for (a, b), c in by_chunk.items()}, "vars": {}}
    out_dir = PARTS / ver
    out_dir.mkdir(parents=True, exist_ok=True)
    np.save(out_dir / "hours.npy", hours)
    log(f"{ver}: {info['n_steps']} steps -> {info['n_hours']} distinct hours "
        f"({info['n_duplicate_hours']} written more than once), {info['first_hour']} -> {info['last_hour']}; "
        f"{sum(len(c) for c in by_chunk.values())} station cells in {len(by_chunk)} spatial chunks")
    for name, vmap in config.GCF_VARS.items():
        var = vmap.get(ver)
        if var is None or (only_vars and name not in only_vars):
            continue
        za = meta[f"{var}/.zarray"]
        reader = ChunkReader(store, var, za)
        ct = reader.ct
        vinfo = {"var": var, "units": meta.get(f"{var}/.zattrs", {}).get("units"), "chunks": {}}
        for (ci, cj), cells in by_chunk.items():
            dest = out_dir / f"{name}__{ci}_{cj}.npy"
            if dest.exists():
                continue
            if not config.guard_disk(log):
                return info
            t_start = time.time()
            b0, m0 = reader.bytes, reader.missing
            vals = np.full((len(hours), len(cells)), np.nan, dtype=np.float32)
            todo = np.arange(len(hours))
            level = 0
            cache: dict[int, np.ndarray | None] = {}
            disagree = checked = 0
            while len(todo) and level < max(len(c) for c in copies):
                cand = {h: copies[h][level] for h in todo if level < len(copies[h])}
                if not cand:
                    break
                need = sorted({ix // ct for ix in cand.values()} - set(cache))
                with ThreadPoolExecutor(config.GCF_WORKERS) as ex:
                    for k, v in zip(need, ex.map(lambda k: reader.cells(k, ci, cj, cells), need)):
                        cache[k] = v
                still = []
                for h, ix in cand.items():
                    v = cache.get(ix // ct)
                    row = None if v is None else v[ix % ct]
                    if row is None or np.isnan(row).all():
                        still.append(h)
                        continue
                    vals[h] = row
                    # any other copy of this hour already in hand: are they the same numbers?
                    for other in copies[h][level + 1:]:
                        ov = cache.get(other // ct)
                        if ov is not None and not np.isnan(ov[other % ct]).all():
                            checked += 1
                            if not np.allclose(ov[other % ct], row, rtol=1e-6, equal_nan=True):
                                disagree += 1
                            break
                todo = np.array(still, dtype=int)
                level += 1
            np.save(dest, vals)
            (out_dir / f"{name}__{ci}_{cj}.cells.json").write_text(json.dumps(cells))
            ch = {"objects": len(cache), "missing_objects": reader.missing - m0,
                  "mbytes": round((reader.bytes - b0) / 1e6, 1), "hours_unresolved": int(len(todo)),
                  "dup_hours_compared": checked, "dup_hours_disagree": disagree,
                  "seconds": round(time.time() - t_start, 1)}
            vinfo["chunks"][f"{ci}_{cj}"] = ch
            log(f"  {ver} {name:<11} chunk {ci}_{cj}: {ch['objects']} objects ({ch['missing_objects']} absent), "
                f"{ch['mbytes']} MB, {ch['hours_unresolved']} hours with no valid copy, "
                f"duplicates compared {checked} / disagree {disagree}, {ch['seconds']} s")
        info["vars"][name] = vinfo
    return info


# ── daily ───────────────────────────────────────────────────────────────────────────────────
SCALE = {"no2": 1e9, "o3": 1e9, "co": 1e9, "rh": 100.0}   # mol/mol -> ppb; fraction -> %


def part_index(ver: str) -> tuple[np.ndarray, dict[str, dict[tuple[int, int], tuple]]]:
    """Where each (variable, cell) hourly series lives: (memory-mapped file, column). Nothing is
    loaded until a cell is processed, so the daily step stays small on a shared 3.8 GB machine."""
    d = PARTS / ver
    hours = np.load(d / "hours.npy")
    where: dict[str, dict[tuple[int, int], tuple]] = defaultdict(dict)
    for f in sorted(d.glob("*__*.npy")):
        name = f.stem.split("__")[0]
        cells = [tuple(c) for c in json.loads(f.with_suffix(".cells.json").read_text())]
        arr = np.load(f, mmap_mode="r")
        for k, c in enumerate(cells):
            where[name][c] = (arr, k)
    return hours, where


def daily(ver: str, st: pd.DataFrame) -> pd.DataFrame:
    spec = config.GCF_STORES[ver]
    hours, where = part_index(ver)
    if not where:
        return pd.DataFrame()
    utc = pd.Timestamp(spec["t0"]) + pd.to_timedelta(hours, unit="h")
    groups = st[["gcf_i", "gcf_j", "utc_offset_h"]].drop_duplicates()
    frames = []
    for g in groups.itertuples():
        cell = (int(g.gcf_i), int(g.gcf_j))
        local_day = (utc + pd.Timedelta(hours=float(g.utc_offset_h))).floor("D")
        df = pd.DataFrame({"date": local_day})
        for name, per_cell in where.items():
            if cell in per_cell:
                arr, k = per_cell[cell]
                df[name] = np.array(arr[:, k], dtype=np.float64) * SCALE.get(name, 1.0)
        if "temp" in df:
            df["temp"] = df["temp"] - 273.15
        if "tprec" in df:
            df["tprec"] = df["tprec"] * 86400.0                      # kg m-2 s-1 -> mm per day (as a mean rate)
        if "u" in df and "v" in df:
            df["wspd"] = np.hypot(df["u"], df["v"])
        aods = [c for c in ("aod_bc", "aod_oc", "aod_dust", "aod_sulf", "aod_ssa", "aod_ssc") if c in df]
        if aods:
            df["aod_total"] = df[aods].sum(axis=1, min_count=len(aods))
        agg = df.groupby("date")
        cnt = agg["pm25"].count() if "pm25" in df else agg.size()
        out = agg.mean()
        if "zpbl" in df:
            out["zpbl_max"] = agg["zpbl"].max()
        out["hours"] = cnt
        out = out[out["hours"] >= config.GCF_MIN_HOURS].reset_index()
        out.insert(0, "gcf_cell", f"{cell[0]}_{cell[1]}")
        out.insert(1, "utc_offset_h", float(g.utc_offset_h))
        out.insert(2, "version", ver)
        for c in out.columns:
            if out[c].dtype == "float64" and c != "utc_offset_h":
                out[c] = out[c].astype("float32")
        frames.append(out)
    res = pd.concat(frames, ignore_index=True)
    res = res.rename(columns={c: f"gcf_{c}" for c in res.columns
                              if c not in ("gcf_cell", "utc_offset_h", "version", "date")})
    return res


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("step", choices=["extract", "daily", "all"], nargs="?", default="all")
    ap.add_argument("--version", choices=["v1", "v2", "both"], default="both")
    ap.add_argument("--vars", default="", help="comma-separated harmonised names (default: all)")
    a = ap.parse_args()
    vers = ["v1", "v2"] if a.version == "both" else [a.version]
    only = set(a.vars.split(",")) if a.vars else None
    meta = json.loads(META.read_text()) if META.exists() else {}
    if a.step in ("extract", "all"):
        for v in vers:
            info = extract(v, only)
            old = meta.get(v, {}).get("vars", {})
            for name, vi in info["vars"].items():
                old.setdefault(name, {"var": vi["var"], "units": vi["units"], "chunks": {}})
                old[name]["chunks"].update(vi["chunks"])
            info["vars"] = old
            meta[v] = info
            util.write_json(META, meta)
    if a.step in ("daily", "all"):
        st = pd.read_parquet(ST)
        frames = [daily(v, st) for v in ("v1", "v2")]
        res = pd.concat([f for f in frames if len(f)], ignore_index=True)
        res.to_parquet(OUT, index=False)
        ov = res.pivot_table(index=["gcf_cell", "utc_offset_h", "date"], columns="version",
                             values="gcf_pm25", aggfunc="size")
        both = ov.dropna() if {"v1", "v2"} <= set(ov.columns) else ov.iloc[0:0]
        meta["overlap"] = {
            "cell_days_with_both": int(len(both)),
            "first_day": str(both.index.get_level_values("date").min().date()) if len(both) else None,
            "last_day": str(both.index.get_level_values("date").max().date()) if len(both) else None,
        }
        for v in ("v1", "v2"):
            r = res[res["version"] == v]
            if len(r):
                meta.setdefault(v, {})["daily"] = {"first_day": str(r["date"].min().date()),
                                                    "last_day": str(r["date"].max().date()),
                                                    "cell_days": int(len(r))}
        util.write_json(META, meta)
        log(f"wrote {OUT.name}: {len(res):,} cell-days; overlap {meta['overlap']}")


if __name__ == "__main__":
    main()
