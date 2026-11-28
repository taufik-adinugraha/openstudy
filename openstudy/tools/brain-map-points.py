#!/usr/bin/env python3
"""Points for the home page's brain-to-Indonesia animation (src/scripts/home/brain-map.js): the "neurons" of the network
once it has become the map. Read from the region's Natural Earth coastline (src/data/indonesia-coast.json, public domain,
already used by the Orbits lesson), keeping only Indonesia's land: Malaysia, Brunei, Singapore, the Philippines,
Timor-Leste, Papua New Guinea and Australia are cut away by the simple rules below, which is close enough for an
illustration drawn from points about 30 km apart (it is not a map to measure from).

    python3 openstudy/tools/brain-map-points.py      # writes src/data/brain-map-points.json

Output: {"land": [[lon, lat], ...], "coast": [[lon, lat], ...]}, two decimals, land on a jittered grid, coast along the
shoreline; the script prints the counts. Stdlib only; the jitter is seeded, so a rerun writes the same file.
"""
import json
import math
import random
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
RINGS = json.loads((HERE / "src/data/indonesia-coast.json").read_text())
STEP_LAND, STEP_COAST = 0.42, 0.30          # degrees
rng = random.Random(20261128)

# Indonesia's land border on Borneo, west to east (lon, lat): points north of it are Malaysia or Brunei
BORNEO = [(109.6, 2.05), (110.2, 1.7), (111.2, 1.1), (112.2, 1.45), (113.0, 1.25), (113.9, 1.05), (114.5, 1.45),
          (114.9, 2.25), (115.25, 2.8), (115.6, 3.6), (115.85, 4.3), (116.6, 4.35), (117.6, 4.15)]


def border_lat(lon):
    for (x0, y0), (x1, y1) in zip(BORNEO, BORNEO[1:]):
        if x0 <= lon <= x1:
            return y0 + (y1 - y0) * (lon - x0) / (x1 - x0)
    return None


def indonesian(lon, lat):
    if lat > 6.2 or lat < -11.1 or lon > 141.0 or lon < 94.8:          # mainland Asia, Australia, PNG, open sea
        return False
    if 99.0 < lon < 104.6 and lat > 1.2 and not (lon < 100.5 and lat < 2.3):   # Malay Peninsula and Singapore
        return False
    if 103.6 <= lon <= 104.08 and 1.24 <= lat <= 1.48:                  # Singapore
        return False
    if 109.5 <= lon <= 117.7:                                            # Borneo: Sarawak, Brunei, Sabah
        b = border_lat(lon)
        if b is not None and lat > b:
            return False
    if 117.5 < lon <= 119.4 and lat > 4.2:                               # Sabah's east coast
        return False
    if 119.4 < lon < 126.4 and lat > 4.6:                                # the Sulu islands and Mindanao
        return False
    if 124.95 < lon < 127.4 and -10.2 < lat < -8.1:                      # Timor-Leste
        return False
    if lon < 106.5 and lat < -10.0:                                      # Christmas Island
        return False
    return True


def inside(lon, lat, ring):
    hit = False
    for (x0, y0), (x1, y1) in zip(ring, ring[1:] + ring[:1]):
        if (y0 > lat) != (y1 > lat) and lon < x0 + (lat - y0) * (x1 - x0) / (y1 - y0):
            hit = not hit
    return hit


land = []
lat = -11.2
while lat <= 6.4:
    lon = 94.8
    while lon <= 141.2:
        x, y = lon + rng.uniform(-0.4, 0.4) * STEP_LAND, lat + rng.uniform(-0.4, 0.4) * STEP_LAND
        if indonesian(x, y) and any(inside(x, y, r) for r in RINGS):
            land.append([round(x, 2), round(y, 2)])
        lon += STEP_LAND
    lat += STEP_LAND * math.sqrt(3) / 2                                  # a hexagonal grid reads evenly

coast = []
for ring in RINGS:
    pts = ring + ring[:1]
    carry = 0.0
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        seg = math.hypot(x1 - x0, y1 - y0)
        d = STEP_COAST - carry
        while d <= seg:
            x, y = x0 + (x1 - x0) * d / seg, y0 + (y1 - y0) * d / seg
            if indonesian(x, y):
                coast.append([round(x, 2), round(y, 2)])
            d += STEP_COAST
        carry = (carry + seg) % STEP_COAST if seg else carry

out = HERE / "src/data/brain-map-points.json"
out.write_text(json.dumps({"land": land, "coast": coast}, separators=(",", ":")) + "\n")
print(f"{out.relative_to(HERE.parent)}: {len(land)} land points, {len(coast)} coast points, {out.stat().st_size // 1024} KB")
