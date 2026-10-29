"""The map under the opening picture: Greater Jakarta's thirteen cities and regencies, the units of BPS's commuter
survey, and one point in each where its people live, for the lines of who commutes from where to where (BPS 2023,
Table 2). Geometry only: every count on the picture comes from BPS's tables, through the export.

    python3 pipeline/hero_map.py

Inputs (under data/raw, outside git; both are copies of public files):
  - boundary/geoBoundaries-IDN-ADM2_simplified.geojson and its metadata boundary/api_gbHum_IDN_ADM2.json:
    geoBoundaries gbHumanitarian IDN ADM2, from OCHA ROAP's COD-AB for Indonesia (CC BY 3.0 IGO), build of 12 Dec 2023.
    The thirteen units are matched to BPS's labels by name; Kepulauan Seribu (outside BPS's thirteen) and every other
    regency that reaches into the frame are drawn as land beyond.
  - ghspop/cells_1km_ghspop2025.json: GHS-POP E2025 (JRC GHSL R2023A, CC BY 4.0) summed to 1 km squares over the access
    study's box, as its archive holds them. A unit's point is the population-weighted centre of the squares whose centre
    lies inside it, so a line starts where a unit's people live (Bogor regency's in the north, around Cibinong, not in
    its southern hills). Every point is asserted to fall inside its own unit.

Output: data/records/commute_map.json: the frame (a plain longitude-latitude projection scaled by the cosine of its
middle latitude), each unit's outline as SVG path data in the frame's pixels (Douglas-Peucker, 0.6 px), the land beyond
(clipped to the frame, 1.2 px), and each unit's point with the direction its name is set off in (away from Central
Jakarta's point, the region's middle).
"""
from __future__ import annotations

import json
import math
from datetime import datetime, timezone
from pathlib import Path

CASE = Path(__file__).resolve().parents[1]
RAW = CASE / "data" / "raw"
ADM2 = RAW / "boundary" / "geoBoundaries-IDN-ADM2_simplified.geojson"
ADM2_META = RAW / "boundary" / "api_gbHum_IDN_ADM2.json"
CELLS = RAW / "ghspop" / "cells_1km_ghspop2025.json"
OUT = CASE / "data" / "records" / "commute_map.json"

# BPS's thirteen units (Table 2's labels, in its order) and their names in the boundaries
UNITS = {"Jakarta Selatan": "Kota Jakarta Selatan", "Jakarta Timur": "Kota Jakarta Timur",
         "Jakarta Pusat": "Kota Jakarta Pusat", "Jakarta Barat": "Kota Jakarta Barat",
         "Jakarta Utara": "Kota Jakarta Utara", "Bogor": "Bogor", "Bekasi": "Bekasi", "Kota Bogor": "Kota Bogor",
         "Kota Bekasi": "Kota Bekasi", "Kota Depok": "Kota Depok", "Tangerang": "Tangerang",
         "Kota Tangerang": "Kota Tangerang", "Kota Tangerang Selatan": "Kota Tangerang Selatan"}
HUB = "Jakarta Pusat"
# the frame: the thirteen units' mainland extent, with the hills at the south end of Bogor regency cut off (no commuter
# point lies south of -6.6) and a margin of sea to the north
LON0, LON1, LAT0, LAT1 = 106.33, 107.31, -6.72, -5.93
WIDTH = 960.0
TOL_UNIT, TOL_BEYOND, MIN_AREA = 0.6, 1.2, 2.0


class Frame:
    def __init__(self):
        self.c = math.cos(math.radians((LAT0 + LAT1) / 2))
        self.k = WIDTH / ((LON1 - LON0) * self.c)
        self.W, self.H = WIDTH, (LAT1 - LAT0) * self.k

    def xy(self, lon, lat):
        return (lon - LON0) * self.c * self.k, (LAT1 - lat) * self.k


def polys_of(geom) -> list:
    if geom["type"] == "Polygon":
        return [geom["coordinates"]]
    if geom["type"] == "MultiPolygon":
        return geom["coordinates"]
    return []


def in_ring(x, y, ring) -> bool:
    inside, j = False, len(ring) - 1
    for i in range(len(ring)):
        xi, yi, xj, yj = ring[i][0], ring[i][1], ring[j][0], ring[j][1]
        if (yi > y) != (yj > y) and x < (xj - xi) * (y - yi) / (yj - yi) + xi:
            inside = not inside
        j = i
    return inside


def in_polys(x, y, polys) -> bool:
    return any(in_ring(x, y, p[0]) and not any(in_ring(x, y, h) for h in p[1:]) for p in polys)


def bbox(polys):
    xs = [pt[0] for p in polys for pt in p[0]]
    ys = [pt[1] for p in polys for pt in p[0]]
    return min(xs), min(ys), max(xs), max(ys)


def simplify(pts, tol):
    """Douglas-Peucker on projected points (as the air-quality case draws its map)."""
    if len(pts) < 4:
        return pts
    keep = [False] * len(pts)
    keep[0] = keep[-1] = True
    stack = [(0, len(pts) - 1)]
    while stack:
        a, b = stack.pop()
        ax, ay = pts[a]
        bx, by = pts[b]
        dx, dy = bx - ax, by - ay
        L = math.hypot(dx, dy)
        best, bi = -1.0, None
        for i in range(a + 1, b):
            px, py = pts[i]
            d = abs(dy * px - dx * py + bx * ay - by * ax) / L if L > 1e-9 else math.hypot(px - ax, py - ay)
            if d > best:
                best, bi = d, i
        if bi is not None and best > tol:
            keep[bi] = True
            stack += [(a, bi), (bi, b)]
    return [p for p, k in zip(pts, keep) if k]


def clip(pts, x0, y0, x1, y1):
    """Sutherland-Hodgman against a rectangle: the land beyond keeps only what falls in (or just around) the frame."""
    def cut(points, inside, cross):
        out = []
        for i, cur in enumerate(points):
            prev = points[i - 1]
            if inside(cur):
                if not inside(prev):
                    out.append(cross(prev, cur))
                out.append(cur)
            elif inside(prev):
                out.append(cross(prev, cur))
        return out

    def at_x(xv):
        return lambda p, q: (xv, p[1] + (q[1] - p[1]) * (xv - p[0]) / (q[0] - p[0]))

    def at_y(yv):
        return lambda p, q: (p[0] + (q[0] - p[0]) * (yv - p[1]) / (q[1] - p[1]), yv)

    for inside, cross in ((lambda p: p[0] >= x0, at_x(x0)), (lambda p: p[0] <= x1, at_x(x1)),
                          (lambda p: p[1] >= y0, at_y(y0)), (lambda p: p[1] <= y1, at_y(y1))):
        if not pts:
            break
        pts = cut(pts, inside, cross)
    return pts


def area(pts) -> float:
    return abs(sum(x0 * y1 - x1 * y0 for (x0, y0), (x1, y1) in zip(pts, pts[1:] + pts[:1]))) / 2


def path(polys, fr: Frame, tol: float, clip_to=None) -> str:
    out = []
    for p in polys:
        for ring in p:
            pts = [fr.xy(x, y) for x, y in ring]
            if pts and pts[0] == pts[-1]:
                pts = pts[:-1]
            if clip_to:
                pts = clip(pts, *clip_to)
            if len(pts) < 3:
                continue
            pts = simplify(pts + [pts[0]], tol)[:-1]
            if len(pts) < 3 or area(pts) < MIN_AREA:
                continue
            out.append("M" + "L".join(f"{x:.1f} {y:.1f}" for x, y in pts) + "Z")
    return "".join(out)


def main() -> None:
    gj = json.loads(ADM2.read_text())
    meta = json.loads(ADM2_META.read_text())
    cells = json.loads(CELLS.read_text())
    fr = Frame()
    by_name = {}
    for f in gj["features"]:
        by_name.setdefault(f["properties"]["shapeName"], []).append(f)
    units = {}
    for bps, name in UNITS.items():
        feats = by_name.get(name, [])
        if len(feats) != 1:
            raise SystemExit(f"{name}: {len(feats)} features in the boundaries, expected one")
        units[bps] = polys_of(feats[0]["geometry"])
    # each unit's point: the population-weighted centre of its 1 km squares
    boxes = {u: bbox(p) for u, p in units.items()}
    acc = {u: [0.0, 0.0, 0.0, 0] for u in units}
    for lat, lon, pop in zip(cells["lat"], cells["lon"], cells["pop"]):
        if not pop:
            continue
        for u, polys in units.items():
            b = boxes[u]
            if b[0] <= lon <= b[2] and b[1] <= lat <= b[3] and in_polys(lon, lat, polys):
                a = acc[u]
                a[0] += pop
                a[1] += pop * lon
                a[2] += pop * lat
                a[3] += 1
                break
    points = {}
    for u, (w, sx, sy, n) in acc.items():
        lon, lat = sx / w, sy / w
        if not in_polys(lon, lat, units[u]):
            raise SystemExit(f"{u}: its population-weighted centre falls outside it")
        points[u] = {"lon": round(lon, 5), "lat": round(lat, 5), "squares": n}
    hx, hy = fr.xy(points[HUB]["lon"], points[HUB]["lat"])
    out_units = []
    for u, polys in units.items():
        x, y = fr.xy(points[u]["lon"], points[u]["lat"])
        dx, dy = x - hx, y - hy
        d = math.hypot(dx, dy)
        ux, uy = (dx / d, dy / d) if d > 1e-6 else (0.0, -1.0)      # the hub's own name sits above its point
        out_units.append({"bps": u, "x": round(x, 1), "y": round(y, 1), "dir": [round(ux, 3), round(uy, 3)],
                          "lon": points[u]["lon"], "lat": points[u]["lat"], "squares": points[u]["squares"],
                          "d": path(polys, fr, TOL_UNIT)})
    # the land beyond: every other regency that reaches into the frame, clipped to it (with a little margin)
    margin = 4.0
    box = (-margin, -margin, fr.W + margin, fr.H + margin)
    beyond = []
    taken = set(UNITS.values())
    for name, feats in sorted(by_name.items()):
        if name in taken:
            continue
        for f in feats:
            polys = polys_of(f["geometry"])
            if not polys:
                continue
            x0, y0, x1, y1 = bbox(polys)
            if x1 < LON0 or x0 > LON1 or y1 < LAT0 or y0 > LAT1:
                continue
            d = path(polys, fr, TOL_BEYOND, clip_to=box)
            if d:
                beyond.append(d)
    rec = {
        "what": "The opening picture's map: BPS's thirteen commuter-survey units and the point in each where its people live.",
        "frame": {"lon0": LON0, "lon1": LON1, "lat0": LAT0, "lat1": LAT1, "w": round(fr.W, 1), "h": round(fr.H, 1),
                  "projection": "longitude-latitude, longitude scaled by the cosine of the frame's middle latitude"},
        "hub": HUB,
        "units": out_units,
        "beyond": "".join(beyond),
        "sources": {
            "boundaries": {"name": "geoBoundaries (gbHumanitarian), from OCHA's COD-AB for Indonesia",
                           "licence": meta.get("boundaryLicense"), "year": meta.get("boundaryYearRepresented"),
                           "build": meta.get("buildDate"), "url": "https://www.geoboundaries.org/",
                           "download": meta.get("simplifiedGeometryGeoJSON")},
            "population": {"name": "GHS-POP E2025 (JRC GHSL R2023A), summed to 1 km squares", "licence": "CC BY 4.0",
                           "url": "https://human-settlement.emergency.copernicus.eu/",
                           "use": "where each unit's line starts: its population-weighted centre"},
        },
        "simplify_px": {"units": TOL_UNIT, "beyond": TOL_BEYOND},
        "generated_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
    }
    OUT.write_text(json.dumps(rec, ensure_ascii=False, separators=(",", ":")))
    size = OUT.stat().st_size
    print(f"wrote {OUT.relative_to(CASE)}: {len(out_units)} units, frame {fr.W:.0f}x{fr.H:.0f}, "
          f"{len(beyond)} pieces of land beyond, {size / 1024:.1f} KB")
    for u in out_units:
        print(f"  {u['bps']:24s} point {u['lat']:.4f}, {u['lon']:.4f}  ({u['x']:.0f}, {u['y']:.0f})  squares {u['squares']}")


if __name__ == "__main__":
    main()
