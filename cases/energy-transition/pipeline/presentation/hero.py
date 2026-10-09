"""Display only · the dashboard's opening map: NO2 over Indonesia, month by month since 2019.

Each frame is the mean of the 12 months ending that month (TEMIS monthly means from TROPOMI), so cloud gaps
and seasons do not flicker and the slow change shows: the nickel parks of Sulawesi and North Maluku brightening
as they and their coal plants were built. A cell needs 4 valid months in its 12 to be drawn. Values are binned
into colour classes; only the classes are published, and the lowest is left uncoloured. Coal plants and nickel
parks from the source list are drawn on top; Indonesia's coastline comes from geoBoundaries (OpenStreetMap, ODbL)
and its neighbours' from Natural Earth (public domain), so their own NO2 has a place. The reference figures the
caption quotes (open sea, Suralaya, the parks in 2019 and now, which neighbours are bright) are read from the
frames here. It reads the case's inputs and layers and computes nothing a check depends on; it is outside the
freeze, and so is the Natural Earth file (data/presentation/, not data/raw/).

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
import util  # noqa: E402
from provinces import name as prov_name  # noqa: E402

BOX = (95.0, -11.5, 141.5, 6.5)            # west, south, east, north: the archipelago
WINDOW = 12                                # months in each frame's mean
MIN_VALID = 4                              # valid months a cell needs in its window
BREAKS = [60, 90, 130, 190, 280, 400]      # 1e13 molecules/cm2; seven classes, the lowest (under 60: the regional background) uncoloured
MIN_MONTHS = 6                             # D4: a year's excess counts with 6 months or more
WEB = config.ROOT / "web"
NE_URL = "https://naciscdn.org/naturalearth/50m/cultural/ne_50m_admin_0_countries.zip"
NE_ZIP = config.DATA / "presentation" / "ne_50m_admin_0_countries.zip"
NEIGHBOURS = {"MYS": "Malaysia", "SGP": "Singapore", "BRN": "Brunei", "TLS": "Timor-Leste",
              "PNG": "Papua New Guinea", "PHL": "Philippines", "THA": "Thailand"}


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


def _rings(geom, tolerance: float, min_area: float) -> list:
    from shapely.geometry import box as sbox
    g = geom.intersection(sbox(*BOX)).simplify(tolerance, preserve_topology=True)
    rings = []
    for poly in getattr(g, "geoms", [g]):
        if poly.geom_type != "Polygon" or poly.area < min_area:
            continue
        flat = []
        for x, y in poly.exterior.coords:
            flat += [round(x, 2), round(y, 2)]
        rings.append(flat)
    return rings


def outline(tolerance: float = 0.03, min_area: float = 0.01):
    """Indonesia's coastline from geoBoundaries' provinces, dissolved and simplified, as flat [lon, lat, ...] rings;
    islets smaller than min_area square degrees are left out to keep the file small. Returns the rings and the
    unsimplified land, which the reference figures use."""
    import geopandas as gpd
    g = gpd.read_file(config.RAW / "boundaries" / "geoBoundaries-IDN-ADM1.geojson")
    land = g.geometry.union_all()
    return _rings(land, tolerance, min_area), land


def neighbours(tolerance: float = 0.03, min_area: float = 0.002):
    """The neighbours inside the box from Natural Earth's 1:50m countries: outline rings, a label at Natural Earth's
    own label point where it falls inside the box, and each country's land for the reference figures."""
    import geopandas as gpd
    import requests
    if not NE_ZIP.exists():                 # kept out of data/raw/ and its manifest: a display input, not evidence
        NE_ZIP.parent.mkdir(parents=True, exist_ok=True)
        r = requests.get(NE_URL, headers=util.UA, timeout=120)
        r.raise_for_status()
        NE_ZIP.write_bytes(r.content)
    ne = gpd.read_file(f"zip://{NE_ZIP}")
    code = "ADM0_A3" if "ADM0_A3" in ne.columns else "ISO_A3"
    rings, labels, lands = [], [], {}
    for iso, nm in NEIGHBOURS.items():
        row = ne[ne[code] == iso]
        if row.empty:
            continue
        geom = row.geometry.union_all()
        r = _rings(geom, tolerance, min_area if iso != "SGP" else 0.0)
        if not r:
            continue
        rings += r
        lands[nm] = geom
        lx, ly = float(row["LABEL_X"].iloc[0]), float(row["LABEL_Y"].iloc[0])
        if BOX[0] <= lx <= BOX[2] and BOX[1] <= ly <= BOX[3]:
            labels.append([round(lx, 2), round(ly, 2), nm])
    return rings, labels, lands


def _cell_max(m: np.ndarray, lat: np.ndarray, lon: np.ndarray, la: float, lo: float) -> float | None:
    """The 3x3 maximum around a point, as check 1 reads a source (rows run south to north here)."""
    i, j = int(np.abs(lat - la).argmin()), int(np.abs(lon - lo).argmin())
    blk = m[max(i - 1, 0):i + 2, max(j - 1, 0):j + 2]
    return float(np.nanmax(blk)) if np.isfinite(blk).any() else None


def _klass(v: float | None) -> int | None:
    return None if v is None else int(np.searchsorted(np.array(BREAKS), v, side="right"))


def main() -> None:
    from shapely import contains_xy
    z = np.load(config.DATA / "satellite" / "no2_temis_indonesia.npz")
    no2, months, lat, lon = z["no2"], [str(m) for m in z["months"]], z["lat"], z["lon"]
    li = (lat >= BOX[1]) & (lat <= BOX[3])
    lo = (lon >= BOX[0]) & (lon <= BOX[2])
    cube, blat, blon = no2[:, li][:, :, lo], lat[li], lon[lo]
    frames, labels, means = [], [], {}
    for t in range(WINDOW - 1, len(months)):
        w = cube[t - WINDOW + 1:t + 1]
        n = np.isfinite(w).sum(axis=0)
        with np.errstate(all="ignore"):
            m = np.where(n >= MIN_VALID, np.nanmean(w, axis=0), np.nan)
        frames.append(rle(classes(m[::-1])))           # north at the top
        labels.append(months[t])
        means[months[t]] = m
    first_full = f"{config.BASE_YEAR}-12"              # the frame for the calendar year of the base year
    m0, m1 = means[first_full], means[labels[-1]]

    src = pd.read_parquet(config.DATA / "layers" / "sources.parquet")
    annual = pd.read_parquet(config.DATA / "layers" / "no2_annual.parquet")
    annual = annual[annual["n_months"] >= MIN_MONTHS]
    wide = annual.pivot_table(index="source_id", columns="year", values="excess")
    d_sur = src.apply(lambda r: util.km(config.SURALAYA["lat"], config.SURALAYA["lon"], r.lat, r.lon), axis=1)
    suralaya_id = src.loc[d_sur.idxmin(), "source_id"] if d_sur.min() <= config.CLUSTER_KM else None
    markers, refs = [], []
    for r in src.itertuples():
        e19 = wide.loc[r.source_id, config.BASE_YEAR] if r.source_id in wide.index and config.BASE_YEAR in wide else None
        e25 = wide.loc[r.source_id, 2025] if r.source_id in wide.index and 2025 in wide else None
        short = (r.name.split(" (")[0] if r.kind == "park" else
                 config.SURALAYA["name"] if r.source_id == suralaya_id else None)
        mk = {"id": r.source_id, "kind": r.kind, "name": r.name, "short": short, "lat": round(float(r.lat), 4),
              "lon": round(float(r.lon), 4), "mw": round(float(r.capacity_mw)), "province": r.province_code,
              "excess_2019": None if e19 is None or pd.isna(e19) else round(float(e19), 1),
              "excess_2025": None if e25 is None or pd.isna(e25) else round(float(e25), 1)}
        if short:
            v0, v1 = _cell_max(m0, blat, blon, r.lat, r.lon), _cell_max(m1, blat, blon, r.lat, r.lon)
            refs.append({"id": r.source_id, "short": short, "kind": r.kind, "province_name": prov_name(r.province_code),
                         "value_base": None if v0 is None else round(v0), "class_base": _klass(v0),
                         "value_last": None if v1 is None else round(v1), "class_last": _klass(v1)})
        markers.append(mk)
    # the parks whose colour rose most, labelled at every screen width with Suralaya; the rest from 560 px
    rise = sorted((x for x in refs if x["kind"] == "park" and x["class_base"] is not None and x["class_last"] is not None),
                  key=lambda x: x["class_last"] - x["class_base"], reverse=True)
    always = {x["id"] for x in rise[:2] if x["class_last"] - x["class_base"] >= 2} | ({suralaya_id} if suralaya_id else set())
    for mk in markers:
        mk["always"] = mk["id"] in always
    parks = [m for m in markers if m["kind"] == "park"]

    idn_rings, idn_land = outline()
    nb_rings, nb_labels, nb_lands = neighbours()
    gx, gy = np.meshgrid(blon, blat)
    on_idn = contains_xy(idn_land, gx, gy)
    on_nb = {nm: contains_xy(g, gx, gy) for nm, g in nb_lands.items()}
    any_nb = np.any(np.stack(list(on_nb.values())), axis=0) if on_nb else np.zeros_like(on_idn)
    sea = ~on_idn & ~any_nb & np.isfinite(m1)
    bright = [nm for nm, mask in on_nb.items() if (mask & np.isfinite(m1)).any()
              and _klass(float(np.nanmax(np.where(mask, m1, np.nan)))) >= len(BREAKS) - 1]

    public = {"box": BOX, "rows": int(li.sum()), "cols": int(lo.sum()), "cell": config.TEMIS_NO2["cell_deg"],
              "months": labels, "frames": frames, "outline": idn_rings, "neighbours": nb_rings,
              "neighbour_labels": nb_labels}
    (WEB / "public" / "data").mkdir(parents=True, exist_ok=True)
    (WEB / "public" / "data" / "hero.json").write_text(json.dumps(public, separators=(",", ":")))
    meta = {"first": labels[0], "last": labels[-1], "n_frames": len(labels), "window": WINDOW, "breaks": BREAKS,
            "base_frame": first_full,
            "outline_source": "Indonesia's coastline: geoBoundaries (Runfola et al. 2020), from OpenStreetMap, "
                              "\u00a9 OpenStreetMap contributors, ODbL; neighbouring countries: Natural Earth "
                              "(public domain)",
            "units": "10^13 molecules per cm2", "markers": markers, "parks": parks, "refs": refs,
            "always_labelled": [m["short"] for m in markers if m["always"]],
            "sea": {"share_under_first_break": float((m1[sea] < BREAKS[0]).mean()) if sea.any() else None,
                    "median": round(float(np.nanmedian(m1[sea]))) if sea.any() else None},
            "neighbours_bright": bright,
            "source": "KNMI/TEMIS monthly mean tropospheric NO2 from TROPOMI (Sentinel-5P), v1.0; plant locations "
                      "from Climate TRACE (CC BY 4.0); nickel parks as CREA's Table A1 locates them",
            "label": "satellite measurement (NO2); plant capacity from a register"}
    (WEB / "src" / "data").mkdir(parents=True, exist_ok=True)
    (WEB / "src" / "data" / "hero.json").write_text(json.dumps(meta, indent=1, allow_nan=False))
    size = (WEB / "public" / "data" / "hero.json").stat().st_size
    print(f"  [hero] {len(labels)} frames {labels[0]}..{labels[-1]}, {public['rows']}x{public['cols']} cells, "
          f"{size / 1e6:.2f} MB; labelled always: {meta['always_labelled']}; bright neighbours: {bright}; "
          f"sea under {BREAKS[0]}: {meta['sea']['share_under_first_break']:.0%}")
    for x in refs:
        print(f"    {x['short']}: {x['value_base']} (class {x['class_base']}) -> {x['value_last']} (class {x['class_last']})")


if __name__ == "__main__":
    main()
