#!/usr/bin/env python3
"""The crop cycle, small enough to animate in a page.

This case's honest product is a DATE, not a place and not a quantity — so unlike the
other plain-language maps, the thing worth putting in front of a reader is time. The
radar sees a paddy flood, green up, ripen and get cut, and that cycle sweeps across
Java on a schedule. Watching it move is the finding.

wave.json already carries everything: 218 weeks x 166 kecamatan x 5 stages, plus the
outlines. What it carries is heavier than a public page needs, though — 180,940 bytes
of stage shares, base64'd to 241 KB — because the dashboard lets someone read the exact
mix of stages in a kecamatan in a given week.

A reader watching a cycle needs one thing per kecamatan per week: which stage is
winning. So this reduces the 5 shares to a single dominant stage, which is a fifth of
the size, and keeps the per-regency harvest share as a series for the timeline.

    python3 cases/rice-security/pipeline/plain_extract.py
"""

from __future__ import annotations

import base64
import json
import math
import pathlib

CASE = pathlib.Path(__file__).resolve().parent.parent
PUB = CASE / "web/public/data"
OUT = CASE / "web/src/data/plain.json"

TOL_M = 150.0        # these outlines are kecamatan on one island, drawn page-width
DEC = 4
M_PER_DEG_LAT = 110_574.0
NODATA = 5           # sixth code: the radar saw no paddy here this week


def simplify(ring, tol_x: float, tol_y: float):
    if len(ring) < 5:
        return ring
    sx, sy = 1.0 / tol_x, 1.0 / tol_y
    pts = [(p[0] * sx, p[1] * sy) for p in ring]
    keep = [False] * len(pts)
    keep[0] = keep[-1] = True
    stack = [(0, len(pts) - 1)]
    while stack:
        i, j = stack.pop()
        if j <= i + 1:
            continue
        ax, ay = pts[i]
        dx, dy = pts[j][0] - ax, pts[j][1] - ay
        den = dx * dx + dy * dy
        worst, wi = -1.0, -1
        for k in range(i + 1, j):
            qx, qy = pts[k]
            if den == 0.0:
                d = (qx - ax) ** 2 + (qy - ay) ** 2
            else:
                t = ((qx - ax) * dx + (qy - ay) * dy) / den
                t = 0.0 if t < 0.0 else 1.0 if t > 1.0 else t
                d = (qx - ax - t * dx) ** 2 + (qy - ay - t * dy) ** 2
            if d > worst:
                worst, wi = d, k
        if worst > 1.0:
            keep[wi] = True
            stack.append((i, wi))
            stack.append((wi, j))
    out = [ring[k] for k, f in enumerate(keep) if f]
    return out if len(out) >= 4 else []


def main() -> int:
    wv = json.loads((PUB / "wave.json").read_text())
    art = json.loads((CASE / "web/src/data/article.json").read_text())
    area = json.loads((PUB / "area.json").read_text())

    nW, nU, nS = wv["shape"]
    frames = base64.b64decode(wv["frames"])
    stages = wv["stages"]
    kab_names = wv["kab_names"]

    # ── dominant stage per unit per week ──────────────────────────────────────
    # One byte instead of five. A tie or an all-zero week becomes NODATA rather than
    # silently resolving to "flood", which is what argmax over zeros would give and
    # would paint the map blue in every week the radar saw nothing.
    dom = bytearray(nW * nU)
    harvest_by_kab: dict[str, list[float]] = {k: [0.0] * nW for k in kab_names}
    count_by_kab: dict[str, int] = {}
    for i, u in enumerate(wv["units"]):
        kab = str(int(float(u["kab"])))
        count_by_kab[kab] = count_by_kab.get(kab, 0) + 1
    for w in range(nW):
        for i in range(nU):
            base = (w * nU + i) * nS
            best, bi, tot = -1, NODATA, 0
            for s in range(nS):
                v = frames[base + s]
                tot += v
                if v > best:
                    best, bi = v, s
            dom[w * nU + i] = bi if tot > 0 else NODATA
        for i, u in enumerate(wv["units"]):
            kab = str(int(float(u["kab"])))
            harvest_by_kab[kab][w] += frames[(w * nU + i) * nS + 4]
    for kab, series in harvest_by_kab.items():
        n = max(1, count_by_kab.get(kab, 1))
        harvest_by_kab[kab] = [round(v / n / 255.0, 4) for v in series]

    # ── outlines ──────────────────────────────────────────────────────────────
    tol_y = TOL_M / M_PER_DEG_LAT
    units, before, after = [], 0, 0
    lon0 = lat0 = 1e9
    lon1 = lat1 = -1e9
    for u in wv["units"]:
        rings = []
        for r in u["rings"]:
            before += len(r)
            lat_mid = sum(p[1] for p in r) / len(r)
            tol_x = TOL_M / max(1.0, 111_320.0 * math.cos(math.radians(lat_mid)))
            s = simplify(r, tol_x, tol_y) or r
            q = [[round(p[0], DEC), round(p[1], DEC)] for p in s]
            q = [p for k, p in enumerate(q) if k == 0 or p != q[k - 1]]
            if len(q) < 4:
                continue
            after += len(q)
            rings.append(q)
            for x, y in q:
                lon0, lon1 = min(lon0, x), max(lon1, x)
                lat0, lat1 = min(lat0, y), max(lat1, y)
        units.append({"id": u["id"], "name": u.get("name", u["id"]),
                      "kab": str(int(float(u["kab"]))), "rings": rings})

    thin = art["thinning"]
    out = {
        "vintage": art["vintage"],
        "weeks": wv["weeks"],
        "n_weeks": nW,
        "stages": stages,
        "nodata": NODATA,
        "kab_names": kab_names,
        "units": units,
        "bbox": [round(lon0, DEC), round(lat0, DEC), round(lon1, DEC), round(lat1, DEC)],
        "points_before": before,
        "points_after": after,
        # dominant stage per week per unit, in unit order, base64 of one byte each
        "dom": base64.b64encode(bytes(dom)).decode("ascii"),
        "harvest": harvest_by_kab,
        # the timing result — what this case can actually deliver
        "timing": art["timing"],
        # and the reason it cannot deliver area: how often the satellite looks
        "thinning": {"kabupaten": thin["kabupaten"], "ladder": thin["ladder"],
                     "prior_rice_cells": thin["prior_rice_cells"]},
        "prf": art["prf"],
        "benchmark": art["benchmark"],
        "seasons": area.get("seasons"),
    }
    OUT.write_text(json.dumps(out, separators=(",", ":"), ensure_ascii=False) + "\n")
    print(f"[plain] {len(units)} kecamatan in {len(kab_names)} regencies, {nW} weeks")
    print(f"[plain] outlines {before:,} -> {after:,} points ({after/before:.1%}) at {TOL_M:.0f} m")
    print(f"[plain] stage shares {len(frames):,} bytes -> {len(dom):,} dominant "
          f"({len(dom)/len(frames):.0%})")
    print(f"[plain] {OUT.relative_to(CASE)}  {OUT.stat().st_size / 1024:.0f} KB")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
