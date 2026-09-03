#!/usr/bin/env python3
"""Everything the plain-language page needs, in one small record.

The technical dashboard fetches four files totalling 3.8 MB and decodes 7,069 kecamatan
outlines. That is the right trade for a dashboard someone came to operate; it is the
wrong one for a page whose job is to answer "can a satellite tell you which districts
are poor?" for a person who has never heard of a kecamatan.

So this emits one build-time record: 514 regency outlines simplified for a page-width
map, the official and predicted rate for each, and — the part that matters — the
per-province offset, because that is where this case's finding lives. A satellite cannot
see the poverty line a household is judged against, and the line moves by province, so
over half the squared error is one constant per province. The error map is the proof:
it comes out in provincial bands, not in noise.

The within-regency spread rides along too. Only 41 of 514 regencies have a highest and
lowest kecamatan you can actually separate, which is the honest reason this map must not
be used to pick a village.

Geometry is decoded from the polyline5-63 payload export_web.py writes, then simplified
again — those shapes are quantised to a 78 m lattice for a zoomable map, and a map of
all Indonesia at page width resolves about 5 km per pixel.

    python3 cases/poverty-map/pipeline/plain_extract.py [tolerance_m]
"""

from __future__ import annotations

import json
import math
import pathlib
import sys

CASE = pathlib.Path(__file__).resolve().parent.parent
PUB = CASE / "web/public/data"
DATA = CASE / "data"
OUT = CASE / "web/src/data/plain.json"

TOL_M = 1500.0          # ~0.3 px at the width this map is drawn
DEC = 3                 # ~110 m at the equator; the map is 46 degrees wide
M_PER_DEG_LAT = 110_574.0


# ---------------------------------------------------------------- polyline5-63 decode
def decode_polyline(s: str) -> list[int]:
    """Inverse of export_web._polyline: zig-zag varint, 5 bits per char, offset 63."""
    out, i, n = [], 0, len(s)
    while i < n:
        shift, result = 0, 0
        while True:
            b = ord(s[i]) - 63
            i += 1
            result |= (b & 0x1F) << shift
            shift += 5
            if b < 0x20:
                break
        out.append(~(result >> 1) if result & 1 else (result >> 1))
    return out


def ring_of(enc: str, bbox: list[float], step: float) -> list[list[float]]:
    v = decode_polyline(enc)
    if len(v) < 6:
        return []
    ix, iy = v[0], v[1]
    pts = [[bbox[0] + ix * step, bbox[1] + iy * step]]
    for j in range(2, len(v) - 1, 2):
        ix += v[j]
        iy += v[j + 1]
        pts.append([bbox[0] + ix * step, bbox[1] + iy * step])
    if pts and pts[0] != pts[-1]:
        pts.append(pts[0])
    return pts


# ---------------------------------------------------------------------- simplification
def simplify(ring, tol_x: float, tol_y: float):
    """Douglas-Peucker, iterative, distances scaled so one tolerance means one distance."""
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
            px, py = pts[k]
            if den == 0.0:
                d = (px - ax) ** 2 + (py - ay) ** 2
            else:
                t = ((px - ax) * dx + (py - ay) * dy) / den
                t = 0.0 if t < 0.0 else 1.0 if t > 1.0 else t
                d = (px - ax - t * dx) ** 2 + (py - ay - t * dy) ** 2
            if d > worst:
                worst, wi = d, k
        if worst > 1.0:
            keep[wi] = True
            stack.append((i, wi))
            stack.append((wi, j))
    out = [ring[k] for k, f in enumerate(keep) if f]
    return out if len(out) >= 4 else []


def main() -> int:
    tol_m = float(sys.argv[1]) if len(sys.argv) > 1 else TOL_M
    geo = json.loads((PUB / "adm2.geo.json").read_text())
    est = json.loads((PUB / "estimates.json").read_text())
    con = json.loads((PUB / "contrasts.json").read_text())
    meta = json.loads((DATA / "features_meta.json").read_text())
    rev = json.loads((DATA / "review.json").read_text())
    stats = json.loads((DATA / "stats.json").read_text())

    provname: dict[str, str] = meta["provinces"]
    prov_offset = {p["prov"]: p for p in rev["provinces"]}
    year = str(est["latest"])

    # ── per-kecamatan, grouped under its regency ──────────────────────────────
    vals = est["est"][year]
    kec: dict[str, list] = {}
    for name, parent, e, lo, hi, pop in zip(
            est["names"], est["parents"], vals, est["lo"], est["hi"], est["pop"]):
        if e is None:
            continue
        kec.setdefault(parent, []).append([name, round(e, 1), round(lo, 1),
                                           round(hi, 1), int(pop or 0)])
    # official rate is carried per kecamatan but is a regency figure; take one
    official = {}
    for parent, o in zip(est["parents"], est["official"]):
        if o is not None:
            official.setdefault(parent, round(o, 2))

    widest = {w["code"]: w for w in con["widest"]}

    # ── geometry ──────────────────────────────────────────────────────────────
    bbox, step = geo["bbox"], geo["step"]
    tol_y = tol_m / M_PER_DEG_LAT
    rings_by_id: dict[str, list] = {}
    before = after = 0
    def quantise(pts, dec):
        q = [[round(p[0], dec), round(p[1], dec)] for p in pts]
        return [p for i, p in enumerate(q) if i == 0 or p != q[i - 1]]

    for code, shapes in zip(geo["ids"], geo["shapes"]):
        raw = [r for r in (ring_of(e, bbox, step) for e in shapes) if len(r) >= 4]
        before += sum(len(r) for r in raw)
        out = []
        for r in raw:
            lat_mid = sum(p[1] for p in r) / len(r)
            tol_x = tol_m / max(1.0, 111_320.0 * math.cos(math.radians(lat_mid)))
            q = quantise(simplify(r, tol_x, tol_y), DEC)
            if len(q) >= 4:
                out.append(q)
        # A city can be smaller than the tolerance, and at these settings six of them
        # simplified away entirely — a reader searching for Kota Sukabumi would have
        # found nothing on the map. So a unit left with no outline at all falls back to
        # its largest raw ring at finer precision. Scoped to the unit, not to each ring:
        # applying it per ring kept full detail for every small island too and cost
        # 7,000 points for nothing.
        if not out and raw:
            biggest = max(raw, key=len)
            q = quantise(biggest, DEC + 2)
            if len(q) >= 4:
                out.append(q)
        if out:
            after += sum(len(r) for r in out)
            rings_by_id[code] = out

    # ── regency records ───────────────────────────────────────────────────────
    rows = []
    for code, name, pcode in zip(geo["ids"], geo["names"], geo["parents"]):
        subs = kec.get(code, [])
        if not subs or code not in rings_by_id:
            continue
        pred = round(sum(s[1] * s[4] for s in subs) / max(1, sum(s[4] for s in subs)), 2) \
            if any(s[4] for s in subs) else round(sum(s[1] for s in subs) / len(subs), 2)
        off = official.get(code)
        po = prov_offset.get(pcode, {})
        ests = [s[1] for s in subs]
        rows.append({
            "id": code,
            "name": name,
            # "Kota" prefixes a city. The model is worse than the mean for cities, so
            # the page has to be able to say which ones they are.
            "kota": name.lower().startswith("kota"),
            "prov": provname.get(pcode, "—"),
            "prov_code": pcode,
            "official": off,
            "pred": pred,
            "gap": None if off is None else round(pred - off, 2),
            "prov_offset": None if not po else round(po.get("offset"), 2),
            "n_sub": len(subs),
            "spread": round(max(ests) - min(ests), 1) if len(ests) > 1 else 0.0,
            # contrasts.json publishes n_separable as a count, not a list, so no
            # per-regency separability flag is set here. The page states how many are
            # separable and never claims it of a named regency it cannot check.
            "widest_rank": widest[code]["spread"] if code in widest else None,
            "pop": sum(s[4] for s in subs),
        })

    out = {
        "vintage": stats.get("vintage") or con.get("year"),
        "year": est["latest"],
        "tolerance_m": tol_m,
        "n_regencies": len(rows),
        "n_kecamatan": sum(r["n_sub"] for r in rows),
        "n_separable": con["n_separable"],
        "spread_median": con["spread_median"],
        "spread_max": con["spread_max"],
        "bbox": [round(bbox[0], DEC), round(bbox[1], DEC),
                 round(bbox[2], DEC), round(bbox[3], DEC)],
        "points_before": before,
        "points_after": after,
        "rings": rings_by_id,
        "regencies": rows,
        # The 7,061 kecamatan estimates are NOT here. They are a quarter of a megabyte
        # and only wanted once a reader has picked a regency, so they go to public/ and
        # are fetched on first drill-in. The map, the search and every headline figure
        # work without them.
        "kecamatan_url": "data/plain-kecamatan.json",
        # The honest skill figures, copied whole so the plain page and the technical one
        # cannot drift. `disaggregation` is the one that matters here and it is the least
        # quoted: giving every regency its own province's rate already scores 0.686, and
        # the model manages 0.729 while winning on 54% of regencies. That is the answer
        # to "can a satellite tell which districts are poor" — mostly it tells you which
        # province you are in.
        "skill": stats["skill"],
        "folds": stats["folds"],
        "disaggregation": stats["disaggregation"],
    }
    OUT.write_text(json.dumps(out, separators=(",", ":"), ensure_ascii=False) + "\n")
    KEC = PUB / "plain-kecamatan.json"
    KEC.write_text(json.dumps({r["id"]: kec[r["id"]] for r in rows},
                              separators=(",", ":"), ensure_ascii=False) + "\n")
    kb = OUT.stat().st_size / 1024
    print(f"[plain] {len(rows)} regencies, {out['n_kecamatan']} kecamatan")
    print(f"[plain] geometry {before:,} -> {after:,} points ({after/before:.1%}) at {tol_m:.0f} m")
    print(f"[plain] {out['n_separable']} of {len(rows)} regencies have separable extremes")
    print(f"[plain] province average scores {out['disaggregation']['flat_parent_rate']['r2']}; "
          f"the model {out['disaggregation']['benchmarked_model']['r2']}, "
          f"winning {out['disaggregation']['win_rate']:.1%} of regencies")
    print(f"[plain] {OUT.relative_to(CASE)}  {kb:.0f} KB  (inlined at build)")
    print(f"[plain] {KEC.relative_to(CASE)}  {KEC.stat().st_size / 1024:.0f} KB  (fetched on drill-in)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
