"""Display only · the dashboard's opening map: NO2 over Indonesia, month by month since 2019.

Each frame is the mean of the 12 months ending that month (TEMIS monthly means from TROPOMI), so cloud gaps
and seasons do not flicker and the slow change shows: the nickel parks of Sulawesi and Halmahera brightening
as their coal plants were built. A cell needs 4 valid months in its 12 to be drawn. Values are binned into
colour classes; only the classes are published. Coal plants and nickel parks from the source list are drawn
on top. It reads the case's inputs and layers and computes nothing a check depends on; it is outside the freeze.

Outputs:
  web/public/data/hero.json   frames as run-length colour classes (base64), lazy-loaded by the page
  web/src/data/hero.json      months, breaks, markers, the summary sentence's numbers and a table, imported by pages
"""

from __future__ import annotations

import base64
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import config  # noqa: E402

BOX = (95.0, -11.5, 141.5, 6.5)            # west, south, east, north: the archipelago
WINDOW = 12                                # months in each frame's mean
MIN_VALID = 4                              # valid months a cell needs in its window
BREAKS = [40, 70, 110, 170, 260, 400]      # 1e13 molecules/cm2; seven classes, the last 400 and above
WEB = config.ROOT / "web"


def rle(a: np.ndarray) -> str:
    """Run-length pairs (class, run <= 255) of a uint8 array, base64."""
    out = bytearray()
    flat = a.ravel()
    i = 0
    while i < len(flat):
        v, j = flat[i], i
        while j < len(flat) and flat[j] == v and j - i < 255:
            j += 1
        out += bytes((int(v), j - i))
        i = j
    return base64.b64encode(bytes(out)).decode()


def classes(v: np.ndarray) -> np.ndarray:
    out = np.full(v.shape, 255, np.uint8)
    ok = np.isfinite(v)
    out[ok] = np.searchsorted(np.array(BREAKS), v[ok], side="right").astype(np.uint8)
    return out


def outline(tolerance: float = 0.03, min_area: float = 0.01) -> list:
    """The coastline from geoBoundaries' provinces, dissolved and simplified, as flat [lon, lat, ...] rings; islets
    smaller than min_area square degrees are left out to keep the file small."""
    import geopandas as gpd
    from shapely.geometry import box as sbox
    g = gpd.read_file(config.RAW / "boundaries" / "geoBoundaries-IDN-ADM1.geojson")
    land = g.geometry.union_all().intersection(sbox(*BOX)).simplify(tolerance, preserve_topology=True)
    parts = getattr(land, "geoms", [land])
    rings = []
    for poly in parts:
        if poly.geom_type != "Polygon" or poly.area < min_area:
            continue
        flat = []
        for x, y in poly.exterior.coords:
            flat += [round(x, 2), round(y, 2)]
        rings.append(flat)
    return rings


def main() -> None:
    z = np.load(config.DATA / "satellite" / "no2_temis_indonesia.npz")
    no2, months, lat, lon = z["no2"], [str(m) for m in z["months"]], z["lat"], z["lon"]
    li = (lat >= BOX[1]) & (lat <= BOX[3])
    lo = (lon >= BOX[0]) & (lon <= BOX[2])
    cube = no2[:, li][:, :, lo]
    frames, labels = [], []
    for t in range(WINDOW - 1, len(months)):
        w = cube[t - WINDOW + 1:t + 1]
        n = np.isfinite(w).sum(axis=0)
        with np.errstate(all="ignore"):
            m = np.where(n >= MIN_VALID, np.nanmean(w, axis=0), np.nan)
        frames.append(rle(classes(m[::-1])))           # north at the top
        labels.append(months[t])
    src = pd.read_parquet(config.DATA / "layers" / "sources.parquet")
    annual = pd.read_parquet(config.DATA / "layers" / "no2_annual.parquet")
    wide = annual.pivot_table(index="source_id", columns="year", values="excess")
    markers = []
    for r in src.itertuples():
        e19 = wide.loc[r.source_id, config.BASE_YEAR] if r.source_id in wide.index and config.BASE_YEAR in wide else None
        e25 = wide.loc[r.source_id, 2025] if r.source_id in wide.index and 2025 in wide else None
        markers.append({"id": r.source_id, "kind": r.kind, "name": r.name, "lat": round(float(r.lat), 4),
                        "lon": round(float(r.lon), 4), "mw": round(float(r.capacity_mw)),
                        "province": r.province_code,
                        "excess_2019": None if e19 is None or pd.isna(e19) else round(float(e19), 1),
                        "excess_2025": None if e25 is None or pd.isna(e25) else round(float(e25), 1)})
    parks = [m for m in markers if m["kind"] == "park"]
    public = {"box": BOX, "rows": int(li.sum()), "cols": int(lo.sum()), "cell": config.TEMIS_NO2["cell_deg"],
              "months": labels, "frames": frames, "outline": outline()}
    (WEB / "public" / "data").mkdir(parents=True, exist_ok=True)
    (WEB / "public" / "data" / "hero.json").write_text(json.dumps(public, separators=(",", ":")))
    meta = {"first": labels[0], "last": labels[-1], "n_frames": len(labels), "window": WINDOW, "breaks": BREAKS,
            "outline_source": "geoBoundaries ADM1 (coastline, simplified)",
            "units": "10^13 molecules per cm2", "markers": markers, "parks": parks,
            "source": "KNMI/TEMIS monthly mean tropospheric NO2 from TROPOMI (Sentinel-5P), v1.0; plant locations "
                      "from Climate TRACE (CC BY 4.0); nickel parks as CREA's Table A1 locates them",
            "label": "satellite measurement (NO2); plant capacity from a register"}
    (WEB / "src" / "data").mkdir(parents=True, exist_ok=True)
    (WEB / "src" / "data" / "hero.json").write_text(json.dumps(meta, indent=1, allow_nan=False))
    size = (WEB / "public" / "data" / "hero.json").stat().st_size
    print(f"  [hero] {len(labels)} frames {labels[0]}..{labels[-1]}, {public['rows']}x{public['cols']} cells, "
          f"{size / 1e6:.2f} MB")


if __name__ == "__main__":
    main()
