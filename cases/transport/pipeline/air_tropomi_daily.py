"""Daily tropospheric NO2 over DKI Jakarta and the control box, from the subsets
written by air_tropomi_fetch.py.

Method (fixed before any value was read):
- Each area is covered by a fine grid of 0.0025 degree cells (about 280 m); a cell
  belongs to the area when its centre lies inside it (DKI: geoBoundaries polygon;
  control: the rectangle in air_common.CONTROL_BOX).
- Each cell takes the pixel whose footprint (the four corner coordinates) contains
  its centre. A pixel is valid when qa_value >= 0.75 and its column is not a fill
  value.
- Day: the overpass date (UTC; the overpass is 05-07 UTC, 12-14 WIB, so the same
  date in Jakarta). When two orbits see the area on one day, each cell averages its
  valid values.
- Valid fraction: the share of the area's cells with at least one valid value.
  The NO2 mean is the mean over those cells (an area-weighted mean of the pixels),
  in micromol per square metre.
Writes data/work/air/tropomi_orbits.csv and data/work/air/tropomi_daily.csv.
"""

from __future__ import annotations

import json
from collections import defaultdict
from datetime import datetime, timedelta, timezone

import h5py
import numpy as np
import pandas as pd
import shapely
from shapely.geometry import box, shape

import air_common as C

RES = 0.0025
EPOCH = datetime(2010, 1, 1, tzinfo=timezone.utc)


def area_cells() -> dict[str, tuple[np.ndarray, np.ndarray]]:
    gj = json.loads((C.RAW / "boundary" / "geoBoundaries-IDN-ADM1.geojson").read_text())
    dki = [shape(f["geometry"]) for f in gj["features"] if f["properties"]["shapeISO"] == "ID-JK"][0]
    out = {}
    for name, geom in (("dki", dki), ("control", box(*C.CONTROL_BOX))):
        x0, y0, x1, y1 = geom.bounds
        xs = np.arange(np.floor(x0 / RES) * RES + RES / 2, x1, RES)
        ys = np.arange(np.floor(y0 / RES) * RES + RES / 2, y1, RES)
        X, Y = np.meshgrid(xs, ys)
        inside = shapely.contains_xy(geom, X, Y)
        out[name] = (X[inside], Y[inside])
    return out


def parse_name(stem: str) -> dict:
    p = stem.split("_")
    tail = stem.split("_")[-4:]
    return {"stream": p[1], "orbit": int(tail[0]), "processor": tail[2]}


def read_subset(path):
    with h5py.File(path, "r") as f:
        no2 = f["PRODUCT/nitrogendioxide_tropospheric_column"][0].astype("float64")
        qa = f["PRODUCT/qa_value"][0]
        latb = f["PRODUCT/SUPPORT_DATA/GEOLOCATIONS/latitude_bounds"][0].astype("float64")
        lonb = f["PRODUCT/SUPPORT_DATA/GEOLOCATIONS/longitude_bounds"][0].astype("float64")
        dtv = f["PRODUCT/delta_time"]
        dt = dtv[0].astype("float64")                               # ms since the units' reference
        unit = dtv.attrs["units"]
        unit = unit.decode() if isinstance(unit, bytes) else str(unit)
    # "milliseconds since 2019-01-01 00:00:00" (PRODUCT/time carries a broken
    # checksum filter in the server's output, so the reference is read from here)
    ref = datetime.strptime(unit.split("since")[1].strip()[:19], "%Y-%m-%d %H:%M:%S").replace(tzinfo=timezone.utc)
    t0 = (ref - EPOCH).total_seconds()
    no2[no2 > 1e30] = np.nan
    valid = (qa >= 75) & (qa <= 100) & np.isfinite(no2)
    ns, npx = no2.shape
    times = np.repeat(t0 + dt / 1000.0, npx)                        # per pixel, row-major
    return no2.ravel() * 1e6, valid.ravel(), latb.reshape(-1, 4), lonb.reshape(-1, 4), times


def main() -> None:
    cells = area_cells()
    files = sorted((C.RAW / "tropomi").glob("*/*.nc4"))
    print(f"{len(files)} subsets; cells: " + ", ".join(f"{k} {len(v[0])}" for k, v in cells.items()), flush=True)
    orbit_rows = []
    acc = {k: defaultdict(lambda n=len(v[0]): [np.zeros(n), np.zeros(n)]) for k, v in cells.items()}
    meta = defaultdict(lambda: defaultdict(set))
    for i, path in enumerate(files, 1):
        info = parse_name(path.stem)
        val, ok, latb, lonb, times = read_subset(path)
        rings = np.stack([lonb, latb], axis=-1)                        # (n, 4, 2)
        good = np.isfinite(rings).all(axis=(1, 2))
        polys = shapely.polygons(rings[good])
        idx = np.nonzero(good)[0]
        tree = shapely.STRtree(polys)
        for area, (cx, cy) in cells.items():
            pts = shapely.points(cx, cy)
            pair = tree.query(pts, predicate="within")                 # [point idx, poly idx]
            n = len(cx)
            pix = np.full(n, -1)
            # first match wins for a centre on a shared edge
            order = np.argsort(pair[0], kind="stable")
            pi, qi = pair[0][order], pair[1][order]
            first = np.ones(len(pi), bool)
            first[1:] = pi[1:] != pi[:-1]
            pix[pi[first]] = idx[qi[first]]
            geo = pix >= 0
            v = np.full(n, np.nan)
            v[geo] = np.where(ok[pix[geo]], val[pix[geo]], np.nan)
            good_c = np.isfinite(v)
            if not geo.any():
                continue
            tmean = float(np.mean(times[pix[geo]]))
            when = EPOCH + timedelta(seconds=tmean)
            day = when.date().isoformat()
            orbit_rows.append({"date": day, "area": area, "orbit": info["orbit"], "stream": info["stream"],
                               "processor": info["processor"], "overpass_utc": when.strftime("%H:%M"),
                               "cells": n, "cells_seen": int(geo.sum()), "cells_valid": int(good_c.sum()),
                               "valid_fraction": good_c.sum() / n,
                               "no2_mean": float(np.nanmean(v)) if good_c.any() else np.nan})
            s, c = acc[area][day]
            s[good_c] += v[good_c]
            c[good_c] += 1
            meta[(area, day)]["orbits"].add(info["orbit"])
            meta[(area, day)]["processor"].add(info["processor"])
            meta[(area, day)]["stream"].add(info["stream"])
            meta[(area, day)]["overpass"].add(when.strftime("%H:%M"))
        if i % 200 == 0:
            print(f"  {i}/{len(files)}", flush=True)
    rows = []
    for area in cells:
        for day, (s, c) in acc[area].items():
            have = c > 0
            m = meta[(area, day)]
            rows.append({"date": day, "area": area, "n_orbits": len(m["orbits"]),
                         "orbits": ";".join(map(str, sorted(m["orbits"]))),
                         "processor": ";".join(sorted(m["processor"])),
                         "stream": ";".join(sorted(m["stream"])),
                         "overpass_utc": ";".join(sorted(m["overpass"])),
                         "valid_fraction": have.mean(),
                         "no2_mean": float((s[have] / c[have]).mean()) if have.any() else np.nan})
    C.WORK.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(orbit_rows).sort_values(["area", "date", "orbit"]).to_csv(C.WORK / "tropomi_orbits.csv", index=False)
    d = pd.DataFrame(rows).sort_values(["area", "date"])
    d.to_csv(C.WORK / "tropomi_daily.csv", index=False)
    summ = {a: {"days_seen": int((d["area"] == a).sum()),
                "days_valid": int(((d["area"] == a) & (d["valid_fraction"] >= C.COVER_MIN)).sum()),
                "cells": int(len(cells[a][0]))} for a in cells}
    (C.WORK / "tropomi_daily_info.json").write_text(json.dumps(summ, indent=1))
    print(json.dumps(summ, indent=1))


if __name__ == "__main__":
    main()
