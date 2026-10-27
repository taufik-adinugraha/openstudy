"""Who lives near an open monitor: measure M-2's population share (spec/revamp-2026-10.md, measures).

Jabodetabek is DKI Jakarta (its five cities and Kepulauan Seribu), Kota and Kabupaten Bogor, Kota Depok, Kota and
Kabupaten Tangerang, Kota Tangerang Selatan, and Kota and Kabupaten Bekasi: 14 units of geoBoundaries gbOpen IDN ADM2
(build 12 Dec 2023; source BPS, WFP and OCHA ROAP; CC BY 3.0 IGO; the simplified geometry, used only to compute).
Residents are GHSL GHS-POP R2023A, epoch 2025, 100 m cells in Mollweide (ESRI:54009), tile R10_C29 (European
Commission JRC, CC BY 4.0). A cell belongs to Jabodetabek when its centre lies inside the union of the 14 units.
A resident is "within 5 km" when the great-circle distance (haversine, Earth radius 6,371.0088 km) from the
cell's centre to a monitor is at most 5 km. "Openly reporting" is OpenAQ's status on 26 October 2026 as the
research saved it (last hour within 14 days of 2026-10-26 22:26 UTC); "reference-grade" is OpenAQ's isMonitor flag.

    uv run --no-project --python 3.12 --with pandas --with numpy --with shapely --with pyproj --with rasterio \
        python pipeline/revamp_population.py
"""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd

CASE = Path(__file__).resolve().parents[1]
REPO = CASE.parents[1]
RAW = CASE / "data" / "revamp" / "raw"
ADM2 = RAW / "boundary" / "geoBoundaries-IDN-ADM2_simplified.geojson"
GHSL_ZIP = RAW / "ghsl" / "GHS_POP_E2025_GLOBE_R2023A_54009_100_V1_0_R10_C29.zip"
GHSL_TIF = "GHS_POP_E2025_GLOBE_R2023A_54009_100_V1_0_R10_C29.tif"
INVENTORY = CASE / "data" / "research-2026-10-27" / "measurement" / "openaq" / "locations_bbox_summary.csv"
UNITS = ["Kota Jakarta Pusat", "Kota Jakarta Utara", "Kota Jakarta Barat", "Kota Jakarta Selatan",
         "Kota Jakarta Timur", "Kepulauan Seribu", "Bogor", "Kota Bogor", "Kota Depok", "Tangerang",
         "Kota Tangerang", "Kota Tangerang Selatan", "Bekasi", "Kota Bekasi"]
UNIT_LABEL = {"Bogor": "Kabupaten Bogor", "Tangerang": "Kabupaten Tangerang", "Bekasi": "Kabupaten Bekasi",
              "Kepulauan Seribu": "Kabupaten Kepulauan Seribu"}
RADIUS_KM = 5.0
EARTH_KM = 6371.0088


def inventory() -> pd.DataFrame:
    inv = pd.read_csv(INVENTORY, dtype={"id": int})
    inv["name"] = inv["name"].str.strip()
    inv["reference"] = inv["is_monitor"].astype(str).str.lower() == "true"
    inv["state"] = inv["status"].str.split(" ").str[0]          # reporting, stopped, never
    return inv


def haversine_km(lon1, lat1, lon2, lat2):
    p1, p2 = np.radians(lat1), np.radians(lat2)
    dl, dp = np.radians(lon2 - lon1), p2 - p1
    a = np.sin(dp / 2) ** 2 + np.cos(p1) * np.cos(p2) * np.sin(dl / 2) ** 2
    return 2 * EARTH_KM * np.arcsin(np.sqrt(a))


def cells() -> pd.DataFrame:
    """Every populated 100 m cell whose centre lies in Jabodetabek: lon, lat, pop, unit."""
    import rasterio
    import shapely
    from pyproj import Transformer
    from rasterio.windows import from_bounds
    from shapely.geometry import shape

    gj = json.loads(ADM2.read_text())
    units = {f["properties"]["shapeName"]: shape(f["geometry"]) for f in gj["features"]
             if f["properties"]["shapeName"] in UNITS}
    missing = sorted(set(UNITS) - set(units))
    if missing:
        raise SystemExit(f"units not found in {ADM2.name}: {missing}")
    with rasterio.open(f"zip://{GHSL_ZIP}!{GHSL_TIF}") as ds:
        fwd = Transformer.from_crs("EPSG:4326", ds.crs, always_xy=True)
        inv = Transformer.from_crs(ds.crs, "EPSG:4326", always_xy=True)
        to_moll = lambda xy: np.column_stack(fwd.transform(xy[:, 0], xy[:, 1]))   # noqa: E731
        moll = {k: shapely.transform(g, to_moll) for k, g in units.items()}
        whole = shapely.union_all(list(moll.values()))
        win = from_bounds(*whole.bounds, transform=ds.transform).round_offsets().round_lengths()
        a = ds.read(1, window=win)
        tr = ds.window_transform(win)
        nodata = ds.nodata
    rows, cols = np.nonzero(a > 0)
    pop = a[rows, cols].astype(float)
    x = tr.c + (cols + 0.5) * tr.a
    y = tr.f + (rows + 0.5) * tr.e
    unit = np.full(len(x), "", dtype=object)
    for k, g in moll.items():
        inside = shapely.contains_xy(g, x, y)
        unit[inside & (unit == "")] = k
    keep = unit != ""
    lon, lat = inv.transform(x[keep], y[keep])
    out = pd.DataFrame({"lon": lon, "lat": lat, "pop": pop[keep], "unit": unit[keep]})
    out.attrs["nodata"] = nodata
    out.attrs["negative_cells_in_window"] = int((a < 0).sum())
    return out


def within(c: pd.DataFrame, mons: pd.DataFrame) -> np.ndarray:
    near = np.zeros(len(c), bool)
    for lo, la in mons[["lon", "lat"]].drop_duplicates().itertuples(index=False):
        near |= haversine_km(c["lon"].values, c["lat"].values, lo, la) <= RADIUS_KM
    return near


def measure() -> dict:
    inv = inventory()
    c = cells()
    total = float(c["pop"].sum())
    rep = inv[inv["state"] == "reporting"]
    rep_ref = rep[rep["reference"]]
    near_any, near_ref = within(c, rep), within(c, rep_ref) if len(rep_ref) else np.zeros(len(c), bool)
    by_unit = []
    for u, g in c.groupby("unit"):
        m = near_any[g.index.values]
        by_unit.append({"unit": UNIT_LABEL.get(u, u), "residents": round(float(g["pop"].sum())),
                        "within_5km_any": round(float(g["pop"][m].sum())),
                        "share_any": round(float(g["pop"][m].sum()) / float(g["pop"].sum()), 4)})
    return {
        "residents_jabodetabek": round(total),
        "within_5km_reference_reporting": round(float(c["pop"][near_ref].sum())),
        "share_within_5km_reference_reporting": round(float(c["pop"][near_ref].sum()) / total, 4),
        "within_5km_any_reporting": round(float(c["pop"][near_any].sum())),
        "share_within_5km_any_reporting": round(float(c["pop"][near_any].sum()) / total, 4),
        "reporting_monitors": [{"id": int(r.id), "name": r.name, "provider": r.provider,
                                "reference": bool(r.reference), "lat": r.lat, "lon": r.lon}
                               for r in rep.itertuples(index=False)],
        "distinct_reporting_positions": int(len(rep[["lat", "lon"]].drop_duplicates())),
        "by_unit": sorted(by_unit, key=lambda r: -r["residents"]),
        "cells_counted": int(len(c)),
        "ghsl_nodata": c.attrs.get("nodata"),
    }


if __name__ == "__main__":
    print(json.dumps(measure(), indent=1))
