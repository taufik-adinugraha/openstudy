#!/usr/bin/env python3
"""Indonesia as solid pieces of land, for the road's horizon and its arrival (src/scripts/home/road.js).

    uv run --no-project --with shapely python openstudy/tools/road-country.py      # writes src/data/road-country.json

Read from the region's Natural Earth coastline (src/data/indonesia-coast.json, public domain), the same file the brain-map
points come from, and cut with the same borders: north Borneo, Papua east of 141, Timor-Leste, the Philippines, Malaysia,
Singapore and Australia are left out. Corners are rounded once so the land can be drawn as a polished slab. It is an
illustration, not a map to measure from. Output: a list of rings, each [lon, lat, lon, lat, ...] with two decimals.
"""
import json
from pathlib import Path

from shapely.geometry import Polygon, box
from shapely.ops import unary_union

HERE = Path(__file__).resolve().parent.parent
RINGS = json.loads((HERE / "src/data/indonesia-coast.json").read_text())
SRC = (HERE / "tools/brain-map-points.py").read_text()
BORNEO = eval(SRC.split("BORNEO = ", 1)[1].split("\n\n", 1)[0])       # the one border both tools share

malaysia = Polygon([(BORNEO[0][0] - 0.6, 2.05), *BORNEO, (120.5, 4.15), (120.5, 8), (108, 8), (108, 2.05)])
cut = unary_union([malaysia, box(141.0, -12, 160, 2), box(99.4, 3.4, 104.6, 9), box(101.75, 2.12, 104.6, 4), box(102.6, 1.5, 104.6, 4),
                   box(103.35, 1.18, 104.15, 2.4), box(116.8, 4.35, 131, 21), box(110, -30, 161, -11.05), box(141, -30, 180, 21)])
timor = Polygon([(124.95, -8.0), (124.95, -9.1), (125.15, -9.6), (125.1, -10.6), (128.5, -10.6), (128.5, -8.05), (126.5, -8.05), (125.3, -8.05)])
cut = cut.union(timor)


def round_off(p, n=2):
    for _ in range(n):
        q = []
        for a, b in zip(p, p[1:] + p[:1]):
            q += [(a[0] * .75 + b[0] * .25, a[1] * .75 + b[1] * .25), (a[0] * .25 + b[0] * .75, a[1] * .25 + b[1] * .75)]
        p = q
    return p


out = []
for ring in RINGS:
    p = Polygon(ring).buffer(0)
    x0, y0, x1, y1 = p.bounds
    if x1 < 94.8 or x0 > 141 or y0 > 6.3 or y1 < -11.1 or p.area > 200:
        continue
    q = p.difference(cut)
    for g in getattr(q, "geoms", [q]):
        if g.is_empty or g.area < 0.012:
            continue
        c = list(g.simplify(0.05).exterior.coords)[:-1]
        c = round_off(c, 1 if len(c) > 40 else 2)
        r = Polygon(c).buffer(0).simplify(0.018)
        for h in getattr(r, "geoms", [r]):
            out.append([round(v, 2) for xy in list(h.exterior.coords)[:-1] for v in xy])
out.sort(key=len, reverse=True)
(HERE / "src/data/road-country.json").write_text(json.dumps({"rings": out}, separators=(",", ":")) + "\n")
print(len(out), "pieces of land,", sum(len(r) // 2 for r in out), "points,", (HERE / "src/data/road-country.json").stat().st_size, "bytes")
# a rough picture to look at
W, H = 150, 40
polys = [Polygon(list(zip(r[::2], r[1::2]))) for r in out]
from shapely.geometry import Point
for j in range(H):
    print("".join("#" if any(p.contains(Point(94.5 + 47 * (i + .5) / W, 6.5 - 18 * (j + .5) / H)) for p in polys) else " " for i in range(W)))
