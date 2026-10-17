"""The nearest dark sky from each regency (spec/revamp-2026-10.md: D-R7). Run on the research VM after revamp_sky.py
and revamp_fetch.py months.

  levels       total zenith brightness from the 2025 sky map: "the Milky Way clearly visible" (artificial light at
               most the natural sky's, 21.25 mag/arcsec² or darker), "truly dark" (at most 8%, 21.92) and "pristine"
               (at most 1%, 21.99)
  destination  Indonesian land, in a patch of at least 9 cells (30 arc-seconds, so about 3 km by 3 km) at that level,
               on the same island as the start; islands are the connected pieces of Indonesian land on that grid
  start        each regency's centre weighted by its people (the population grid of revamp_dark.py), on the island
               holding most of them (correction K2: the building map has holes, so it no longer weights the start)
  distance     in a straight line, with a link to Google Maps for the route
  months       the destination's clear observations per night, month by month (NOAA-20 monthly composites from 2018),
               averaged by calendar month; the Milky Way's centre is up in the dark for most hours from about May to
               August at these latitudes (computed below for each destination), and new moons give the darkest nights

Writes data/revamp/darksky_regency.parquet and darksky.json.

    uv run --no-project --python 3.12 --with numpy --with pandas --with pyarrow --with rasterio --with geopandas \\
        --with scipy --with ephem python pipeline/revamp_darksky.py
"""
from __future__ import annotations

import datetime as dt
import json
import math

import numpy as np
import pandas as pd

import config
import revamp_dark as dark

REV = config.DATA_DIR / "revamp"
MARGIN = (91.5, -14.5, 144.5, 9.5)
NATURAL = 0.174
LEVELS = {"milky_way": 1.0, "truly_dark": 0.08, "pristine": 0.01}
MIN_PATCH = 9
GC = ("17:45:40.0", "-29:00:28")                                       # the Milky Way's centre (Sgr A*), J2000
MAPS = "https://www.google.com/maps/dir/?api=1&origin={:.5f},{:.5f}&destination={:.5f},{:.5f}"


def unit(lat, lon):
    la, lo = np.radians(lat), np.radians(lon)
    return np.column_stack([np.cos(la) * np.cos(lo), np.cos(la) * np.sin(lo), np.sin(la)])


def km(lat1, lon1, lat2, lon2):
    p1, p2 = math.radians(lat1), math.radians(lat2)
    a = math.sin((p2 - p1) / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(math.radians(lon2 - lon1) / 2) ** 2
    return 6371.0 * 2 * math.asin(math.sqrt(a))


def milky_way_hours(lat: float, lon: float, year: int) -> list[float]:
    """For the 15th of each month: hours of astronomical night with the Milky Way's centre at least 20° up."""
    import ephem
    obs = ephem.Observer()
    obs.lat, obs.lon, obs.elevation, obs.pressure = str(lat), str(lon), 0, 0
    gc = ephem.FixedBody()
    gc._ra, gc._dec = ephem.hours(GC[0]), ephem.degrees(GC[1])
    sun = ephem.Sun()
    out = []
    for m in range(1, 13):
        t0 = ephem.Date(dt.datetime(year, m, 15, 0, 0) - dt.timedelta(hours=lon / 15))   # local noon-ish start
        hours = 0.0
        for k in range(24 * 6):                                        # every 10 minutes for a day
            obs.date = ephem.Date(t0 + k / (24 * 6))
            sun.compute(obs)
            if sun.alt > math.radians(-18):
                continue
            gc.compute(obs)
            if gc.alt >= math.radians(20):
                hours += 1 / 6
        out.append(round(hours, 1))
    return out


def new_moons(start: dt.date, n: int = 12) -> list[str]:
    import ephem
    d, out = ephem.Date(start), []
    for _ in range(n):
        d = ephem.next_new_moon(d)
        out.append(ephem.Date(d).datetime().date().isoformat())
        d = ephem.Date(d + 1)
    return out


def main() -> int:
    import rasterio
    from scipy import ndimage
    from scipy.spatial import cKDTree

    with rasterio.open(REV / "sky_2025.tif") as src:
        sky, t30 = src.read(1), src.transform
    rows30, cols30 = sky.shape
    reg30, codes = dark.regency_raster(sky.shape, t30)
    land = reg30 > 0
    island, n_islands = ndimage.label(land, structure=np.ones((3, 3)))
    lat30 = t30.f + (np.arange(rows30) + 0.5) * t30.e
    lon30 = t30.c + (np.arange(cols30) + 0.5) * t30.a

    # people on the 30" grid: the 15" population grid summed in twos, placed inside the margin grid (correction K2)
    from revamp_sky import to_atlas                                    # the atlas grid sits one 15" row north
    with rasterio.open(REV / "people_15s.tif") as src:
        p15 = np.nan_to_num(src.read(1))
    ppl = to_atlas(p15, config.BBOX[3], config.BBOX[0], t30, sky.shape)
    del p15

    ratio = sky / NATURAL
    targets = {}
    for lv, t in LEVELS.items():
        m = land & (ratio <= t)
        lab, n = ndimage.label(m, structure=np.ones((3, 3)))
        sizes = np.bincount(lab.ravel())
        keep = sizes >= MIN_PATCH
        keep[0] = False
        ok = keep[lab]
        rr, cc = np.nonzero(ok)
        targets[lv] = {"rr": rr, "cc": cc, "island": island[rr, cc], "patch": lab[rr, cc], "size": sizes[lab[rr, cc]]}
        print(f"[darksky] {lv}: {int(ok.sum()):,} cells in {int(keep.sum()):,} patches of {MIN_PATCH}+", flush=True)

    # starts
    flat = reg30.ravel()
    starts = []
    for i, code in enumerate(codes, start=1):
        cells = np.flatnonzero(flat == i)
        if not len(cells):
            continue
        rr, cc = np.unravel_index(cells, sky.shape)
        bw = ppl[rr, cc]
        isl = island[rr, cc]
        weight_by_isl = np.bincount(isl, weights=bw if bw.sum() > 0 else None)
        main = int(np.argmax(weight_by_isl))
        on = isl == main
        ww = bw[on] if bw[on].sum() > 0 else np.ones(int(on.sum()))
        starts.append({"xw_code": code, "island": main, "lat": float(np.average(lat30[rr[on]], weights=ww)),
                       "lon": float(np.average(lon30[cc[on]], weights=ww)),
                       "start_mag": float(22.0 - 2.5 * np.log10(1 + np.average(ratio[rr[on], cc[on]], weights=ww)))})

    # best months, from the 2' monthly clear-observation grid
    nz = np.load(REV / "nobs_monthly_2min.npz")
    meta = json.loads(str(nz["_meta"]))
    mkeys = sorted(k for k in nz.files if k[:2] == "20")
    cube = np.stack([nz[k] for k in mkeys]).astype("float32")
    cube[cube < 0] = np.nan
    cube /= 1000.0
    cal = np.array([int(k[5:]) for k in mkeys])
    g = meta["grid"]
    cell = meta["cell_deg"]

    def months_at(lat, lon):
        r, c = int((g[3] - lat) / cell), int((lon - g[0]) / cell)
        v = cube[:, r, c]
        by = [float(np.nanmean(v[cal == m])) if np.isfinite(v[cal == m]).any() else None for m in range(1, 13)]
        best = sorted((x, m) for m, x in enumerate(by, start=1) if x is not None)[::-1][:3]
        return by, [m for _, m in best]

    year = dt.date.today().year
    rows = []
    trees, mw_cache = {}, {}
    for s in starts:
        row = dict(s)
        for lv, tg in targets.items():
            sel = tg["island"] == s["island"]
            if not sel.any():
                row[f"{lv}_km"] = None
                continue
            key = (lv, s["island"])
            if key not in trees:
                idx = np.flatnonzero(sel)
                trees[key] = (cKDTree(unit(lat30[tg["rr"][idx]], lon30[tg["cc"][idx]])), idx)
            tree, idx = trees[key]
            _, j = tree.query(unit(np.array([s["lat"]]), np.array([s["lon"]])))
            k = idx[int(j[0])]
            la, lo = float(lat30[tg["rr"][k]]), float(lon30[tg["cc"][k]])
            row.update({f"{lv}_lat": la, f"{lv}_lon": lo, f"{lv}_km": km(s["lat"], s["lon"], la, lo),
                        f"{lv}_mag": float(22.0 - 2.5 * np.log10(1 + ratio[tg["rr"][k], tg["cc"][k]])),
                        f"{lv}_patch_cells": int(tg["size"][k]),
                        f"{lv}_regency": codes[int(reg30[tg["rr"][k], tg["cc"][k]]) - 1],
                        f"{lv}_maps": MAPS.format(s["lat"], s["lon"], la, lo)})
            by, best = months_at(la, lo)
            row[f"{lv}_clear_by_month"] = json.dumps(by)
            row[f"{lv}_best_months"] = json.dumps(best)
            if lv == "milky_way":
                if (la, lo) not in mw_cache:
                    mw_cache[(la, lo)] = milky_way_hours(la, lo, year)
                row["milky_way_hours_by_month"] = json.dumps(mw_cache[(la, lo)])
        rows.append(row)
    df = pd.DataFrame(rows)
    bps = pd.read_parquet(config.DATA_DIR / "bps_people.parquet")
    pop = bps[(bps["var_id"] == 2790) & (bps["year"] == 2025)].set_index("xw_code")["value"]
    names = bps.drop_duplicates("xw_code").set_index("xw_code")["bps_name"]
    df["name"] = df["xw_code"].map(names)
    df["pop_2025"] = df["xw_code"].map(pop)
    df.to_parquet(REV / "darksky_regency.parquet", index=False)

    def weighted_median(v, wts):
        o = np.argsort(v)
        v, wts = np.asarray(v)[o], np.asarray(wts)[o]
        c = np.cumsum(wts)
        return float(v[np.searchsorted(c, c[-1] / 2)])

    summary = {}
    for lv in LEVELS:
        d = df[df[f"{lv}_km"].notna()]
        summary[lv] = {"regencies_with_one": len(d), "regencies_without": int(df[f"{lv}_km"].isna().sum()),
                       "median_km_by_people": weighted_median(d[f"{lv}_km"], d["pop_2025"].fillna(0)),
                       "people_within_50km": float(d.loc[d[f"{lv}_km"] <= 50, "pop_2025"].sum() / df["pop_2025"].sum()),
                       "people_within_100km": float(d.loc[d[f"{lv}_km"] <= 100, "pop_2025"].sum() / df["pop_2025"].sum())}
    out = {"made_from": "sky_2025.tif (VNP46A4 2025 through the 2014-calibrated model), Indonesian land at 30″",
           "levels_ratio": LEVELS, "min_patch_cells": MIN_PATCH, "islands": int(n_islands),
           "new_moons_next_12": new_moons(dt.date.today()), "summary": summary}
    (REV / "darksky.json").write_text(json.dumps(out, indent=1))
    print(json.dumps(out, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
