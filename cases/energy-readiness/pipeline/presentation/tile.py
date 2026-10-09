"""Display only · the card tile: openstudy/public/tiles/readiness.svg.

Every regency, coloured by one part of readiness after another (clean-energy initiatives, economic resilience,
government capacity, 2024), on a loop: the three maps differ, which is the case's finding. Literal colours (the
dark steps of the case's validated ramps), CSS keyframes on per-element custom properties so it animates inside
an <img>, a still for reduced motion, viewBox 400x240 with slice. Outside the freeze; computes nothing a check
depends on.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import config  # noqa: E402

OUT = config.REPO / "openstudy" / "public" / "tiles" / "readiness.svg"
WEB = config.ROOT / "web" / "src" / "data"
BOX = (95.0, -11.5, 141.5, 6.5)
TOLERANCE = 0.06
MIN_AREA = 0.02
W, H = 400, 240
SCALE = 470 / (BOX[2] - BOX[0])           # px per degree: the archipelago a little wider than the card
GROUND = "#0f1216"
NODATA = "#272e37"
RAMPS = {"A": ["#14704f", "#199e70", "#3cbf8c", "#79d8b1", "#bdeed8"],
         "B": ["#184f95", "#2a78d6", "#5598e7", "#86b6ef", "#cde2fb"],
         "C": ["#9a3a14", "#d0541f", "#ec7a4a", "#f4a57f", "#fbd6c3"]}


def main() -> None:
    import geopandas as gpd
    import pandas as pd
    from shapely import make_valid

    hero = json.loads((WEB / "hero.json").read_text())
    import geo
    g = gpd.read_parquet(geo.SOURCE_FILE)
    recode = pd.read_csv(geo.RECODE_FILE, dtype=str).set_index("codab_code")["bps_code"]
    g["code"] = g["adm2_code"].astype(str).map(recode)
    g = g[g["code"].notna()].copy()
    g["geometry"] = g["geometry"].map(make_valid)
    g = g.dissolve(by="code").reset_index()
    x0 = W / 2 - (BOX[2] - BOX[0]) * SCALE / 2
    y0 = H / 2 - (BOX[3] - BOX[1]) * SCALE / 2

    def xy(lon, lat):
        return f"{x0 + (lon - BOX[0]) * SCALE:.1f},{y0 + (BOX[3] - lat) * SCALE:.1f}"

    paths = []
    for r in g.itertuples():
        geom = r.geometry.simplify(TOLERANCE, preserve_topology=True)
        polys = sorted(getattr(geom, "geoms", [geom]), key=lambda p: p.area, reverse=True)
        polys = [p for i, p in enumerate(polys) if p.geom_type == "Polygon" and (i == 0 or p.area >= MIN_AREA)]
        d = "".join("M" + " ".join(xy(x, y) for x, y in list(p.exterior.coords)[:-1]) + "Z"
                    for p in polys if len(p.exterior.coords) > 3)
        b = hero["bins"].get(r.code, [0, 0, 0])
        cols = [RAMPS[p][k - 1] if k else NODATA for p, k in zip("ABC", b)]
        paths.append(f'<path d="{d}" style="--a:{cols[0]};--b:{cols[1]};--c:{cols[2]}"/>')
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" preserveAspectRatio="xMidYMid slice" '
           f'role="img" aria-label="Indonesia\'s regencies coloured by three parts of energy-transition readiness '
           f'in turn: clean-energy initiatives, economic resilience and government capacity, 2024">\n<style>\n'
           f'path{{fill:var(--a);stroke:{GROUND};stroke-width:.25;animation:t 9s ease-in-out infinite}}\n'
           f'@keyframes t{{0%,25%{{fill:var(--a)}}33%,58%{{fill:var(--b)}}66%,92%{{fill:var(--c)}}100%{{fill:var(--a)}}}}\n'
           f'@media (prefers-reduced-motion: reduce){{path{{animation:none;fill:var(--b)}}}}\n</style>\n'
           f'<rect width="{W}" height="{H}" fill="{GROUND}"/>\n' + "".join(paths) + "\n</svg>\n")
    OUT.write_text(svg)
    print(f"  [tile] {len(paths)} regencies, {OUT.stat().st_size / 1e3:.0f} KB -> {OUT.relative_to(config.REPO)}")


if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    main()
