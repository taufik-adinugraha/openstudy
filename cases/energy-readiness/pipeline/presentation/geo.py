"""Display only · the 514 regencies and 38 provinces as SVG paths, for the pages' maps.

The regency polygons are HDX's common operational boundaries for Indonesia (COD-AB, from BPS and BIG, 8 April
2020, CC BY-IGO), as the poverty case loaded them, with its table from COD-AB's codes to BPS's current ones (2024
coding: the regencies the 2022 Papua split renumbered carry their new codes). Polygons the table does not list are
not census units (lakes, a reservoir) and are left out. Each regency is simplified and projected to a fixed viewBox (plate carrée: near the equator
the stretch is under 2%); islets smaller than MIN_AREA square degrees are dropped, except each regency's largest
polygon, so every regency keeps a shape. Each carries a label point inside its largest polygon and its area, so a
page can give the smallest a round hover target. Province outlines are the regencies merged by province. Outside
the freeze; computes nothing a check depends on.

Output: web/src/data/regency_shapes.json, imported by the pages' map components at build time.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import config  # noqa: E402

BOX = (95.0, -11.5, 141.5, 6.5)          # west, south, east, north: the archipelago, as the energy case's maps
VW = 1000.0                              # viewBox width; the height follows the box
TOLERANCE = 0.025                        # degrees (about 3 km; about half a pixel at 1,000 px)
MIN_AREA = 0.004                         # square degrees (about 50 km2)
SOURCE_FILE = config.REPO / "cases" / "poverty-map" / "data" / "boundaries" / "adm2.parquet"
RECODE_FILE = config.REPO / "cases" / "poverty-map" / "data" / "adm2_recode.csv"
OUT = config.ROOT / "web" / "src" / "data" / "regency_shapes.json"
SOURCE = ("Regency outlines: HDX common operational boundaries for Indonesia (COD-AB), from BPS and BIG, "
          "8 April 2020, CC BY-IGO")


def main() -> None:
    import geopandas as gpd
    from shapely import make_valid

    vh = VW * (BOX[3] - BOX[1]) / (BOX[2] - BOX[0])

    def xy(lon: float, lat: float) -> str:
        return f"{(lon - BOX[0]) / (BOX[2] - BOX[0]) * VW:.1f},{(BOX[3] - lat) / (BOX[3] - BOX[1]) * vh:.1f}"

    def path(geom) -> tuple[str, list]:
        polys = sorted(getattr(geom, "geoms", [geom]), key=lambda p: p.area, reverse=True)
        polys = [p for i, p in enumerate(polys) if p.geom_type == "Polygon" and (i == 0 or p.area >= MIN_AREA)]
        parts = []
        for p in polys:
            pts = list(p.exterior.coords)[:-1]
            if len(pts) >= 3:
                parts.append("M" + " ".join(xy(x, y) for x, y in pts) + "Z")
        return "".join(parts), polys

    g = gpd.read_parquet(SOURCE_FILE)
    recode = pd.read_csv(RECODE_FILE, dtype=str).set_index("codab_code")["bps_code"]
    g["bps_code"] = g["adm2_code"].astype(str).map(recode)
    g = g[g["bps_code"].notna()].copy()
    g["geometry"] = g["geometry"].map(make_valid)
    regions = pd.read_parquet(config.DATA / "official" / "regions.parquet")
    reg = regions[(regions["wave"] == 2024) & (regions["level"] == "regency")].set_index("code")
    missing = sorted(set(reg.index) - set(g["bps_code"]))
    extra = sorted(set(g["bps_code"]) - set(reg.index))
    if missing or extra:
        raise SystemExit(f"outlines and BPS's 2024 regencies differ: missing {missing}, not regencies {extra}")
    g = g.dissolve(by="bps_code").reset_index()
    out, n_rings = [], 0
    for r in g.itertuples():
        d, polys = path(r.geometry.simplify(TOLERANCE, preserve_topology=True))
        n_rings += d.count("M")
        lp = polys[0].representative_point()
        out.append({"code": r.bps_code, "province": reg.loc[r.bps_code, "province_code"], "d": d,
                    "label": [float(v) for v in xy(lp.x, lp.y).split(",")],
                    "area": round(float(r.geometry.area), 5)})
    out.sort(key=lambda p: p["code"])
    g["province"] = g["bps_code"].map(reg["province_code"])
    prov = g.dissolve(by="province").reset_index()
    provinces = []
    for r in prov.itertuples():
        d, polys = path(r.geometry.simplify(TOLERANCE * 2, preserve_topology=True))
        provinces.append({"code": r.province, "d": d})
    rec = {"viewBox": [0, 0, VW, round(vh, 1)], "box": list(BOX), "tolerance_deg": TOLERANCE, "source": SOURCE,
           "regencies": out, "provinces": sorted(provinces, key=lambda p: p["code"])}
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(rec, separators=(",", ":"), ensure_ascii=False))
    print(f"  [geo] {len(out)} regencies ({n_rings} rings), {len(provinces)} provinces, "
          f"{OUT.stat().st_size / 1e3:.0f} KB -> {OUT.relative_to(config.REPO)}")


if __name__ == "__main__":
    main()
