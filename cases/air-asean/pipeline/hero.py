"""Display only · the dashboard's opening map: "The haze season, from space and from the ground".

One burning season (January-April), day by day, on mainland Southeast Asia:
  field     GEOS-CF v1 replay daily-mean PM2.5 on its 0.25° grid (a model, labelled as one). Only the
            full-field chunks for the map's box and season are read from the public zarr store, with the
            same rule as phase A: each hour takes its latest valid copy; a day needs GEOS_CF_MIN_HOURS hours.
  fires     VIIRS S-NPP detections that local day from phase A's FIRMS cache (standard processing, with
            fires.py's filters: type 0 only, no low confidence, the static-source mask), binned to 0.1°.
            Phase A kept detections only within 300 km of a monitor, so the map shows fires only there.
  monitors  reference monitors' measured daily PM2.5 (station_days.parquet), on the field's colour scale.

The season is 2025: the most recent January-April with all three layers on every day (GEOS-CF has no data
from 3 January to 1 February 2026, so 2026's season is incomplete). Days are local to UTC+7.

It reads phase-A inputs and the public store and computes nothing any check depends on; freeze.py lists it
as a page exporter. The FIRMS key is not used (the cache is local). Outputs:
  web/public/data/hero.json   compact daily layers, lazy-loaded by the page (base64 uint8/uint16)
  web/src/data/hero.json      the season, the peak day and the daily table, imported by the pages
"""

from __future__ import annotations

import base64
import json
import zipfile

import numpy as np
import pandas as pd

import config
import fires
import geoscf
import util
from util import log

SEASON = ("2025-01-01", "2025-04-30")          # searched; the map ends on the last day any monitor reported
BOX = (92.0, 5.0, 110.0, 25.0)            # west, south, east, north
OFFSET_H = 7.0
FIRE_D = 0.1
BREAKS = [0, 12, 25, 37.5, 55, 75, 100]          # seven classes; the last is 100 and above
WEB = config.CASE_DIR / "web"
CACHE = config.DATA_DIR / "hero"


def b64(a: np.ndarray) -> str:
    return base64.b64encode(np.ascontiguousarray(a).tobytes()).decode()


def classes(v: np.ndarray) -> np.ndarray:
    """µg/m³ -> colour class 0..6 (255 = no value). The page draws classes only, so only classes are published."""
    out = np.full(v.shape, 255, np.uint8)
    ok = np.isfinite(v)
    out[ok] = np.clip(np.searchsorted(np.array(BREAKS[1:]), v[ok], side="right"), 0, len(BREAKS) - 1)
    return out


def rle(a: np.ndarray) -> str:
    """Run-length pairs (class, run <= 255), base64."""
    out = bytearray()
    a = a.ravel()
    i = 0
    while i < len(a):
        j = i
        while j + 1 < len(a) and a[j + 1] == a[i] and j + 1 - i < 255:
            j += 1
        out += bytes([int(a[i]), j - i + 1])
        i = j + 1
    return base64.b64encode(bytes(out)).decode()


def varint_deltas(cells: np.ndarray) -> str:
    """Sorted cell indices as delta-coded 7-bit varints, base64."""
    out = bytearray()
    prev = 0
    for c in np.sort(cells.astype(np.int64)):
        d = int(c - prev)
        prev = int(c)
        while True:
            b = d & 0x7F
            d >>= 7
            out.append(b | (0x80 if d else 0))
            if not d:
                break
    return base64.b64encode(bytes(out)).decode()


def field(first: pd.Timestamp, last: pd.Timestamp) -> tuple[np.ndarray, dict]:
    """Daily mean PM2.5 [day, lat, lon] over the box, NaN where a day has too few hours."""
    out = CACHE / "field.npy"
    if out.exists():
        return np.load(out), json.loads((CACHE / "field.json").read_text())
    ver = "v1"
    spec = config.GCF_STORES[ver]
    store = spec["store"]
    meta = geoscf.zmeta(store)
    var = config.GCF_VARS["pm25"][ver]
    za = meta[f"{var}/.zarray"]
    t = geoscf.time_axis(store, meta)
    hours, copies = geoscf.hour_copies(t)
    utc = pd.Timestamp(spec["t0"]) + pd.to_timedelta(hours, unit="h")
    loc = utc + pd.Timedelta(hours=OFFSET_H)
    keep = np.where((loc >= first) & (loc < last + pd.Timedelta(days=1)))[0]
    g = config.GCF_GRID_DEG
    i0, i1 = int(round((BOX[1] + 90) / g)), int(round((BOX[3] + 90) / g))
    j0, j1 = int(round((BOX[0] + 180) / g)), int(round((BOX[2] + 180) / g))
    nlat, nlon = i1 - i0 + 1, j1 - j0 + 1
    ndays = (last - first).days + 1
    s = np.zeros((ndays, nlat, nlon), np.float64)
    c = np.zeros((ndays, nlat, nlon), np.int16)
    cs = geoscf.CS
    reader = geoscf.ChunkReader(store, var, za)
    ct = reader.ct
    day_of = np.array([(x - first).days for x in loc[keep]])
    base = f"{config.GCF_BUCKET}/{store}/{var}"
    four = len(za["chunks"]) == 4
    for ci in range(i0 // cs, i1 // cs + 1):
        for cj in range(j0 // cs, j1 // cs + 1):
            ia, ib = max(i0, ci * cs), min(i1, ci * cs + cs - 1)
            ja, jb = max(j0, cj * cs), min(j1, cj * cs + cs - 1)
            todo = {n: list(copies[h]) for n, h in enumerate(keep)}
            level = 0
            while todo and level < max(len(v) for v in todo.values()):
                by_chunk: dict[int, list[tuple[int, int]]] = {}
                for n, cp in todo.items():
                    if level < len(cp):
                        by_chunk.setdefault(cp[level] // ct, []).append((n, cp[level]))
                still = {}
                for k, items in sorted(by_chunk.items()):
                    r = util.get(f"{base}/{k}.0.{ci}.{cj}" if four else f"{base}/{k}.{ci}.{cj}", timeout=180, ok404=True)
                    a = None
                    if r is not None:
                        a = np.frombuffer(reader.codec.decode(r.content), dtype=za["dtype"]).reshape(za["chunks"])
                        a = a[:, 0] if four else a
                    for n, ix in items:
                        v = None
                        if a is not None:
                            v = a[ix % ct, ia - ci * cs: ib - ci * cs + 1, ja - cj * cs: jb - cj * cs + 1].astype(np.float64)
                            v = np.where((v > config.GCF_FILL_ABOVE) | ~np.isfinite(v), np.nan, v)
                        if v is None or np.isnan(v).all():
                            still[n] = todo[n]
                            continue
                        m = np.isfinite(v)
                        d = day_of[n]
                        s[d, ia - i0: ib - i0 + 1, ja - j0: jb - j0 + 1][m] += v[m]
                        c[d, ia - i0: ib - i0 + 1, ja - j0: jb - j0 + 1][m] += 1
                    del a
                todo, level = still, level + 1
            log(f"  GEOS-CF spatial chunk {ci}_{cj}: done ({len(todo)} hours without a valid copy)")
    mean = np.where(c >= config.GCF_MIN_HOURS, s / np.maximum(c, 1), np.nan).astype(np.float32)
    info = {"lat0": BOX[1], "lon0": BOX[0], "d": g, "nlat": nlat, "nlon": nlon, "hours": int(len(keep)),
            "cell_days_short": int((c < config.GCF_MIN_HOURS).sum())}
    CACHE.mkdir(parents=True, exist_ok=True)
    np.save(out, mean)
    (CACHE / "field.json").write_text(json.dumps(info))
    return mean, info


def fire_days(first: pd.Timestamp, last: pd.Timestamp) -> tuple[list[np.ndarray], list[int]]:
    frames = []
    for p in sorted((fires.RAW / "api").glob(f"{config.FIRMS_SP}_*.parquet")):
        d0 = pd.Timestamp(p.stem.split("_")[-2])
        if d0 > last or d0 + pd.Timedelta(days=6) < first:
            continue
        f = pd.read_parquet(p)
        if len(f):
            frames.append(fires._lean(f, "api_sp"))
    df = pd.concat(frames, ignore_index=True).drop_duplicates(["latitude", "longitude", "utc"])
    mask = pd.read_parquet(fires.MASK)["cell"].to_numpy()
    typ = df["type"].isin([1, 2, 3])
    low = df["confidence"].astype(str).eq("l")
    inm = np.isin(fires.cell_ids(df["latitude"], df["longitude"]), mask)
    df = df[~typ & ~low & ~inm]
    df = df[(df["longitude"] >= BOX[0]) & (df["longitude"] < BOX[2]) & (df["latitude"] >= BOX[1]) & (df["latitude"] < BOX[3])]
    df["day"] = (df["utc"] + pd.Timedelta(hours=OFFSET_H)).dt.floor("D")
    nlon = int(round((BOX[2] - BOX[0]) / FIRE_D))
    df["cell"] = (np.floor((df["latitude"] - BOX[1]) / FIRE_D).astype(int) * nlon
                  + np.floor((df["longitude"] - BOX[0]) / FIRE_D).astype(int))
    out, counts = [], []
    for d in pd.date_range(first, last):
        x = df[df["day"] == d]
        out.append(np.unique(x["cell"].to_numpy()).astype(np.uint16))
        counts.append(int(len(x)))
    return out, counts


def outline() -> list[list[int]]:
    import geopandas as gpd
    from shapely.geometry import box
    z = config.RAW_DIR / "static" / "naturalearth" / "ne_10m_admin_1_states_provinces.zip"
    g = gpd.read_file(f"zip://{z}", columns=["adm0_a3", "geometry"])
    g = g[g.intersects(box(BOX[0] - 1, BOX[1] - 1, BOX[2] + 1, BOX[3] + 1))]
    g = g.dissolve(by="adm0_a3").clip(box(BOX[0] - 0.5, BOX[1] - 0.5, BOX[2] + 0.5, BOX[3] + 0.5))
    rings = []
    for geom in g.geometry.simplify(0.04):
        polys = getattr(geom, "geoms", [geom])
        for p in polys:
            for ring in [p.exterior, *p.interiors] if hasattr(p, "exterior") else []:
                xy = np.asarray(ring.coords)
                if len(xy) < 4:
                    continue
                rings.append([int(round(v * 100)) for pt in xy for v in pt])
    return rings


def main() -> None:
    first, last = pd.Timestamp(SEASON[0]), pd.Timestamp(SEASON[1])
    ndays = (last - first).days + 1
    fld, ginfo = field(first, last)
    log(f"field {fld.shape}, {np.isnan(fld).mean():.3%} cell-days missing")
    fr, fcount = fire_days(first, last)
    sd = pd.read_parquet(config.DATA_DIR / "station_days.parquet",
                         columns=["station_id", "date", "pm25", "pm25_hmax", "grade", "lat", "lon", "city", "country"])
    # amendment A1 (definitions.py): an hour at the AirNow fault code makes the day invalid
    sd = sd[sd["grade"].eq("reference") & sd["pm25"].notna() & sd["pm25_hmax"].ne(985.0)
            & (sd["date"] >= first) & (sd["date"] <= last)
            & sd["lon"].between(BOX[0], BOX[2]) & sd["lat"].between(BOX[1], BOX[3])]
    st = sd.groupby("station_id").agg(lat=("lat", "first"), lon=("lon", "first"), city=("city", "first")).reset_index()
    idx = {s: k for k, s in enumerate(st["station_id"])}
    monv = np.full((ndays, len(st)), np.nan)
    for r in sd.itertuples():
        monv[(r.date - first).days, idx[r.station_id]] = r.pm25
    mon = classes(monv)
    grid = classes(fld.astype(float))
    # optional: the chosen model's estimate at each monitor, never fitted on that monitor's own unit (Thai
    # out-of-fold, or held-out city), shown by a toggle beside the measured value. Only when a trained rung
    # was chosen by the registered rule; GEOS-CF raw is already the field.
    est, toggle = None, None
    ch_f, mdir = config.DATA_DIR / "chosen.json", config.DATA_DIR / "model"
    if ch_f.exists() and (mdir / "thai_oof.parquet").exists():
        ch = json.loads(ch_f.read_text())
        rung = ch["rung"]
        if rung in ("m1", "m2"):
            cols = ["station_id", "date", rung]
            e = pd.concat([pd.read_parquet(mdir / "thai_oof.parquet", columns=cols),
                           pd.read_parquet(mdir / "heldout.parquet", columns=cols)], ignore_index=True)
            e = e[(e["date"] >= first) & (e["date"] <= last) & e["station_id"].isin(idx) & e[rung].notna()]
            estv = np.full((ndays, len(st)), np.nan)
            for r in e.itertuples():
                estv[(r.date - first).days, idx[r.station_id]] = max(0.0, getattr(r, rung))
            est = classes(estv)
            toggle = {"rung": rung, "code": {"m1": "M1", "m2": "M2"}[rung], "freeze_digest": ch.get("freeze_digest")}
    stats = []
    for d in range(ndays):
        v = mon[d][mon[d] != 255].astype(float)
        vals = sd.loc[sd["date"] == first + pd.Timedelta(days=d), "pm25"]
        day = (first + pd.Timedelta(days=d)).date().isoformat()
        ea = int((estv[d][np.isfinite(estv[d])] > config.EXCEED_UG).sum()) if est is not None else None
        er = int((est[d] != 255).sum()) if est is not None else None
        stats.append({"date": day, "label": util_label(day), "reporting": int(len(vals)), "est_above": ea, "est_reporting": er,
                      "above": int((vals > config.EXCEED_UG).sum()), "median": float(vals.median()) if len(vals) else None,
                      "gcf_mean": float(np.nanmean(fld[d])) if np.isfinite(fld[d]).any() else None, "fires": fcount[d]})
    # the map ends on the last day any monitor reported (OpenAQ's Thai record has a gap after it)
    last_rep = max(d for d in range(ndays) if stats[d]["reporting"] > 0)
    ndays = last_rep + 1
    stats, grid, mon, fr, fcount = stats[:ndays], grid[:ndays], mon[:ndays], fr[:ndays], fcount[:ndays]
    if est is not None:
        est = est[:ndays]
    med = float(np.median([s["reporting"] for s in stats]))
    for s in stats:
        s["sparse"] = s["reporting"] < 0.5 * med
    last = (first + pd.Timedelta(days=ndays - 1)).date().isoformat()
    cov = json.loads((config.DATA_DIR / "coverage.json").read_text())
    gap = next((r for r in cov["predictors"]["gcf_absent_runs"] if r["from"] > SEASON[1]), None)
    pk = max(range(ndays), key=lambda d: (stats[d]["above"], stats[d]["median"] or 0))
    fg = {"lat0": BOX[1], "lon0": BOX[0], "d": FIRE_D, "nlat": int(round((BOX[3] - BOX[1]) / FIRE_D)),
          "nlon": int(round((BOX[2] - BOX[0]) / FIRE_D))}
    big = {"box": BOX, "days": ndays, "offset_h": OFFSET_H,
           "scale": {"breaks": BREAKS, "encoding": "colour class 0-6, 255 = none; grid run-length coded; fires delta varints"},
           "grid": {**{k: ginfo[k] for k in ("lat0", "lon0", "d", "nlat", "nlon")}, "days": [rle(grid[d]) for d in range(ndays)]},
           "fire_grid": fg, "fires": [varint_deltas(x) for x in fr],
           "stations": [[round(a, 2), round(b, 2)] for a, b in zip(st["lat"], st["lon"])],
           "monitors": [b64(mon[d]) for d in range(ndays)],
           "stats": [{"label": s["label"], "above": s["above"], "reporting": s["reporting"], "sparse": s["sparse"]} for s in stats],
           "peak": {"index": pk}, "outline": outline()}
    if est is not None:
        big["estimates"] = [b64(est[d]) for d in range(ndays)]
        big["toggle"] = toggle
        for k, x in enumerate(big["stats"]):
            x["est_above"] = stats[k]["est_above"]
            x["est_reporting"] = stats[k]["est_reporting"]
    (WEB / "public" / "data").mkdir(parents=True, exist_ok=True)
    (WEB / "public" / "data" / "hero.json").write_text(json.dumps(big, separators=(",", ":")))
    small = {"season": {"first": SEASON[0], "last": last, "first_label": util_label(SEASON[0]),
                        "last_label": util_label(last), "searched_to_label": util_label(SEASON[1]), "version": "v1",
                        "next_gcf_gap": {"from_label": util_label(gap["from"]), "to_label": util_label(gap["to"])} if gap else None,
                        "median_reporting": med, "sparse_days": int(sum(s["sparse"] for s in stats))},
             "days": ndays, "exceed_ug": config.EXCEED_UG, "fire_ring_km": max(config.FIRE_RINGS_KM),
             "scale": {"breaks": BREAKS}, "monitors": int(len(st)),
             "peak": {"index": pk, **stats[pk]}, "fires_total": int(sum(fcount)), "stats": stats,
             "grid": {k: ginfo[k] for k in ("d", "nlat", "nlon", "hours", "cell_days_short")}, "box": BOX,
             "toggle": toggle}
    small["stats"] = [{**s, "median": (None if s["median"] is None else round(s["median"], 1)),
                       "gcf_mean": (None if s["gcf_mean"] is None else round(s["gcf_mean"], 1))} for s in small["stats"]]
    (WEB / "src" / "data" / "hero.json").write_text(json.dumps(small, indent=1))
    size = (WEB / "public" / "data" / "hero.json").stat().st_size
    log(f"hero: {ndays} days, {len(st)} monitors, {sum(fcount):,} fire detections; peak {stats[pk]['date']} "
        f"({stats[pk]['above']} of {stats[pk]['reporting']} above); {size / 1e6:.2f} MB")


MONTHS = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October",
          "November", "December"]


def util_label(iso: str) -> str:
    y, m, d = (int(x) for x in iso.split("-"))
    return f"{d} {MONTHS[m - 1]} {y}"


if __name__ == "__main__":
    main()
