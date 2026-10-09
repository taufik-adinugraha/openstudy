"""Display only · the 34 provinces as SVG paths, for the pages' province maps.

The province polygons are the ones the layers use (geoBoundaries ADM1, from OpenStreetMap, ODbL; the provinces
created in 2022 dissolved into the 34 that BPS's tables still list), simplified and projected to a fixed viewBox
with the hero map's box (plate carrée: near the equator the stretch is under 2%). Islets smaller than MIN_AREA
square degrees are left out, except each province's largest polygon, so every province keeps a shape. Each
province carries a label point inside its largest polygon. Outside the freeze; computes nothing a check depends on.

Output: web/src/data/province_shapes.json, imported by the pages' map component at build time.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import config  # noqa: E402
import layers  # noqa: E402
from provinces import name as prov_name  # noqa: E402

BOX = (95.0, -11.5, 141.5, 6.5)          # west, south, east, north: as the hero map
VW = 1000.0                              # viewBox width; the height follows the box
TOLERANCE = 0.02                         # degrees (about 2 km; under half a pixel at 1,000 px)
MIN_AREA = 0.002                         # square degrees (about 25 km2)
OUT = config.ROOT / "web" / "src" / "data" / "province_shapes.json"
SOURCE = ("Province outlines: geoBoundaries ADM1 (Runfola et al. 2020), from OpenStreetMap, © OpenStreetMap "
          "contributors, ODbL; the provinces created in 2022 drawn inside Papua and West Papua")


def main() -> None:
    vh = VW * (BOX[3] - BOX[1]) / (BOX[2] - BOX[0])

    def xy(lon: float, lat: float) -> str:
        return f"{(lon - BOX[0]) / (BOX[2] - BOX[0]) * VW:.1f},{(BOX[3] - lat) / (BOX[3] - BOX[1]) * vh:.1f}"

    prov = layers.provinces()
    out, n_rings = [], 0
    for r in prov.itertuples():
        geom = r.geometry.simplify(TOLERANCE, preserve_topology=True)
        polys = sorted(getattr(geom, "geoms", [geom]), key=lambda p: p.area, reverse=True)
        polys = [p for i, p in enumerate(polys) if p.geom_type == "Polygon" and (i == 0 or p.area >= MIN_AREA)]
        parts = []
        for p in polys:
            pts = list(p.exterior.coords)[:-1]
            if len(pts) < 3:
                continue
            parts.append("M" + " ".join(xy(x, y) for x, y in pts) + "Z")
        n_rings += len(parts)
        lp = polys[0].representative_point()
        out.append({"code": r.province_code, "name": prov_name(r.province_code), "d": "".join(parts),
                    "label": [float(v) for v in xy(lp.x, lp.y).split(",")], "area": round(float(r.geometry.area), 4)})
    out.sort(key=lambda p: p["code"])
    rec = {"viewBox": [0, 0, VW, round(vh, 1)], "box": list(BOX), "tolerance_deg": TOLERANCE, "source": SOURCE,
           "provinces": out}
    OUT.write_text(json.dumps(rec, separators=(",", ":"), ensure_ascii=False))
    print(f"  [geo] {len(out)} provinces, {n_rings} rings, {OUT.stat().st_size / 1e3:.0f} KB -> "
          f"{OUT.relative_to(config.REPO)}")


if __name__ == "__main__":
    main()
