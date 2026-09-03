#!/usr/bin/env python3
"""Kelurahan outlines, small enough to put in a page.

The fused geometry is 12.7 MB: 275,769 coordinate pairs written at fifteen decimal
places, which is a resolution of about a tenth of a micron. Nothing on a city map needs
that, and shipping it would cost more than every other asset on the site combined.

So: Douglas-Peucker at a tolerance set in metres rather than degrees (a degree of
longitude is not a degree of latitude at 6°S), then coordinates rounded to five
decimals — about a metre, which is finer than the 100 m analysis grid the velocities
were computed on and therefore cannot lose anything the data actually resolves.

Islands are dropped, not simplified: Kepulauan Seribu lies outside the radar's view,
has no velocity, and putting it on a map coloured by velocity would invite a reader to
read its blankness as "safe". The lookup omits it for the same reason.

Pure stdlib on purpose. This runs on a laptop with no scientific Python, and pulling in
shapely to remove points from a polygon would be a poor trade.

    python3 cases/jakarta-sinking/pipeline/shapes.py [tolerance_m]
"""

from __future__ import annotations

import json
import math
import pathlib
import sys

CASE = pathlib.Path(__file__).resolve().parent.parent
SRC = CASE / "data/derived/kelurahan_exposure.geojson"
OUT = CASE / "web/src/data/shapes.json"

TOL_M = 25.0        # ~1.5 px at the width this map is drawn
DEC = 5             # ~1.1 m at the equator, finer than the 100 m analysis grid
M_PER_DEG_LAT = 110_574.0


def m_per_deg_lon(lat: float) -> float:
    return 111_320.0 * math.cos(math.radians(lat))


def simplify(ring: list[list[float]], tol_deg_x: float, tol_deg_y: float) -> list[list[float]]:
    """Douglas-Peucker, iterative so a 10,000-point ring cannot blow the stack.

    Distances are computed in a locally-scaled space so one tolerance means the same
    number of metres in both axes.
    """
    if len(ring) < 4:
        return ring
    sx, sy = 1.0 / tol_deg_x, 1.0 / tol_deg_y
    pts = [(p[0] * sx, p[1] * sy) for p in ring]
    keep = [False] * len(pts)
    keep[0] = keep[-1] = True
    stack = [(0, len(pts) - 1)]
    while stack:
        i, j = stack.pop()
        if j <= i + 1:
            continue
        ax, ay = pts[i]
        bx, by = pts[j]
        dx, dy = bx - ax, by - ay
        den = dx * dx + dy * dy
        worst, wi = -1.0, -1
        for k in range(i + 1, j):
            px, py = pts[k]
            if den == 0.0:
                d = (px - ax) ** 2 + (py - ay) ** 2
            else:
                t = ((px - ax) * dx + (py - ay) * dy) / den
                t = 0.0 if t < 0.0 else 1.0 if t > 1.0 else t
                d = (px - ax - t * dx) ** 2 + (py - ay - t * dy) ** 2
            if d > worst:
                worst, wi = d, k
        if worst > 1.0:                      # scaled: 1.0 == the tolerance
            keep[wi] = True
            stack.append((i, wi))
            stack.append((wi, j))
    out = [ring[k] for k, f in enumerate(keep) if f]
    # A ring that collapses below a triangle is not a shape; drop it upstream.
    return out if len(out) >= 4 else []


def rings_of(geom: dict) -> list[list[list[float]]]:
    cs = geom["coordinates"]
    polys = cs if geom["type"] == "MultiPolygon" else [cs]
    return [r for p in polys for r in p]


def main() -> int:
    tol_m = float(sys.argv[1]) if len(sys.argv) > 1 else TOL_M
    feats = json.loads(SRC.read_text())["features"]

    kept, dropped, before, after = {}, 0, 0, 0
    lon0 = lat0 = 1e9
    lon1 = lat1 = -1e9
    for f in feats:
        p = f["properties"]
        v = p.get("v_med")
        # same admission rule as lookup.py: no velocity reading, no shape
        if not isinstance(v, (int, float)) or isinstance(v, bool):
            dropped += 1
            continue
        lat_mid = None
        rings_out = []
        for ring in rings_of(f["geometry"]):
            before += len(ring)
            if lat_mid is None:
                lat_mid = sum(c[1] for c in ring) / len(ring)
            tx = tol_m / m_per_deg_lon(lat_mid)
            ty = tol_m / M_PER_DEG_LAT
            s = simplify(ring, tx, ty)
            if not s:
                continue
            r = [[round(c[0], DEC), round(c[1], DEC)] for c in s]
            # drop consecutive duplicates created by rounding
            r = [c for i, c in enumerate(r) if i == 0 or c != r[i - 1]]
            if len(r) < 4:
                continue
            after += len(r)
            rings_out.append(r)
            for x, y in r:
                lon0, lon1 = min(lon0, x), max(lon1, x)
                lat0, lat1 = min(lat0, y), max(lat1, y)
        if rings_out:
            kept[p["id"]] = rings_out

    out = {
        "tolerance_m": tol_m,
        "decimals": DEC,
        "n": len(kept),
        "n_dropped_no_velocity": dropped,
        "points_before": before,
        "points_after": after,
        "bbox": [round(lon0, DEC), round(lat0, DEC), round(lon1, DEC), round(lat1, DEC)],
        "rings": kept,
    }
    OUT.write_text(json.dumps(out, separators=(",", ":")) + "\n")
    kb = OUT.stat().st_size / 1024
    print(f"[shapes] {len(kept)} kelurahan, {dropped} dropped for having no velocity")
    print(f"[shapes] {before:,} -> {after:,} points ({after / before:.1%}) at {tol_m:.0f} m")
    print(f"[shapes] bbox {out['bbox']}")
    print(f"[shapes] {OUT.relative_to(CASE)} ({kb:.0f} KB, from "
          f"{SRC.stat().st_size / 1024:.0f} KB)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
