#!/usr/bin/env python3
"""One small record for the plain-language page, and one lazy payload beside it.

WHAT THIS PAGE IS FOR, AND WHY THE RECORD LOOKS LIKE THIS
---------------------------------------------------------
The case's own published headline was a conditional share with no denominator:
*75 % of alerted hectares fall inside a palm-mill sourcing catchment.*  Stage 7
(pipeline/baserate.py) measured the denominator and the answer is uncomfortable:
43 % of the forest RADD can even raise an alert over is already within 50 km of a
mill before anything is cleared.  So the plain page is not "where is the palm
deforestation" — it is *does being near a mill tell you anything*, and the answer
has to be shown, not asserted.

That fixes the shape of this record.  Three quantities per province, all measured
on the same 50 km radius:

    domain_base_50   share of the forest the radar watches that is within 50 km of a
                     mill — the null, measured on a 445 m lattice over the UMD 2001
                     primary-forest mask, which is exactly RADD's detection domain
    alert_share_50   share of the hectares actually alerted that were within 50 km
    lift_50          the second divided by the first

Two of the three views on the page are the same quantity on two different
populations, so they share one colour ramp deliberately: flipping between them over
Sumatra changes almost nothing, and that is the finding.  The third view is the
ratio and it is the only one that answers the question in the headline.

WHAT IS COMPUTED HERE AND NOT IN THE TEMPLATE
---------------------------------------------
Every band assignment, every percentage, every ratio, the radius curve, the
plantation-share series, the mill-overlap counts and the double-counting arithmetic.
The page template does projection and nothing else (house rule A5 rejects arithmetic
in a template, and every number the page prints has to trace back to a record).

Two figures are derived here for the first time in this case, because nothing
upstream had a reason to compute them:

  * mills located in each province, by point-in-polygon against the province
    polygons.  mills.json carries the Universal Mill List's own `province` string
    and it is dirty — 28 distinct values for 22 real provinces, including
    "Kalimatan Timur", "Kalimantan Oriental" and three district names.  Grouping
    on it would have published "Kalimantan Oriental" as an Indonesian province.
  * other mills within 100 km of each mill.  Two 50 km catchments overlap exactly
    when their mills are within 100 km, so this is the count of other mills whose
    sourcing circle can claim the same hectare.  The median is 50 and only 6 of
    1,200 mills stand alone.  This is the identifiability limit made per-mill,
    which is the thing an NGO actually needs before it names a company.

WHAT IS DELIBERATELY LEFT OUT
-----------------------------
  * clusters.json (3.6 MB, 9,000 individual clearing events).  It is capped at the
    LARGEST 9,000 of 404,287 and its smallest kept event is 7.62 ha, while the
    median event is under 2 ha.  Small events sit systematically further from mills
    (median 30.6 km at 0.5-1 ha against 19.7 km above 100 ha), so a point map built
    from that file would overstate mill proximity by construction.  A province map
    measured on the complete event table is unbiased; the point map is not, so it
    is not here.
  * ignition.json (2.0 MB weekly grid) — this page has no time question.
  * adm1's per-province Hansen loss series.  The national plantation split is on
    the page because it is what stops a reader misreading "tree cover loss"; the
    per-province version would invite exactly the ranking this page argues against.
  * per-mill hectares are a floor: export_web.py keeps the top 1,200 mills of 1,396
    by alert pressure, and the smallest kept mill still has 50.3 ha.  Stated on the
    page rather than netted out.

GEOMETRY
--------
adm1.json's outlines (already simplified to 0.01 degrees upstream, 18,241 points in
1,334 rings) are re-simplified with a local Douglas-Peucker at 2,500 m, which is
about half a pixel at the width this map is drawn (1,000 px over 46 degrees is
5.1 km per pixel).  The collapse fallback is scoped to the WHOLE PROVINCE, not to
each ring: 428 rings are small islands that legitimately disappear at this scale,
but no province may vanish, and the script asserts that none does.

    python3 cases/forest-watch/pipeline/plain_extract.py [tolerance_m]
"""

from __future__ import annotations

import json
import math
import pathlib
import sys

CASE = pathlib.Path(__file__).resolve().parent.parent
DATA = CASE / "data"
PUB = CASE / "web/public/data"
OUT = CASE / "web/src/data/plain.json"
MILLS_OUT = PUB / "plain-mills.json"

TOL_M = 2500.0            # ~0.5 px at 1000 px over 46 degrees of longitude
DEC = 3                   # ~110 m at the equator
M_PER_DEG_LAT = 110_574.0
M_PER_DEG_LON = 111_320.0
R_EARTH_KM = 6371.0088

# A share computed on a few hundred hectares moves on one bulldozer.  The case's own
# G-H1 gate uses a 100 ha materiality floor for the same reason; a share needs more
# than a count does, so this is set an order of magnitude higher and published.
MATERIAL_HA = 1000.0
# Two 50 km catchments overlap exactly when the mills are within 2 x 50 km.
OVERLAP_KM = 100.0

# Band edges.  Emitted into the record so the legend labels the page renders are
# themselves traceable numbers rather than typed ones.
SHARE_EDGES = [25, 50, 75, 95]        # percent of hectares within 50 km of a mill
LIFT_EDGES = [0.8, 1.2, 1.5]          # observed / expected


# ------------------------------------------------------------------ geometry helpers
def simplify(ring: list, tol_x: float, tol_y: float) -> list:
    """Douglas-Peucker, iterative, with the two axes scaled so one tolerance means
    one distance on the ground rather than one distance in degrees."""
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


def quantise(pts: list, dec: int) -> list:
    q = [[round(p[0], dec), round(p[1], dec)] for p in pts]
    return [p for i, p in enumerate(q) if i == 0 or p != q[i - 1]]


def polygons_of(feature: dict) -> list:
    g = feature["geometry"]
    return [g["coordinates"]] if g["type"] == "Polygon" else g["coordinates"]


def in_ring(x: float, y: float, ring: list) -> bool:
    """Ray casting.  Rings are closed, so the last vertex repeats the first."""
    inside = False
    for i in range(len(ring) - 1):
        x1, y1 = ring[i]
        x2, y2 = ring[i + 1]
        if (y1 > y) != (y2 > y):
            xi = x1 + (y - y1) * (x2 - x1) / (y2 - y1)
            if x < xi:
                inside = not inside
    return inside


def in_polygon(x: float, y: float, poly: list) -> bool:
    """Exterior XOR holes: a point inside an odd number of a polygon's rings is in it."""
    inside = False
    for ring in poly:
        if in_ring(x, y, ring):
            inside = not inside
    return inside


def unit_sphere(lat: float, lon: float) -> tuple:
    la, lo = math.radians(lat), math.radians(lon)
    return (math.cos(la) * math.cos(lo), math.cos(la) * math.sin(lo), math.sin(la))


# ------------------------------------------------------------------------ formatting
def pct(x, dec: int = 0):
    """Share in 0..1 -> percentage, pre-rounded so the page never divides."""
    return None if x is None else (round(x * 100, dec) if dec else int(round(x * 100)))


def r1(x):
    return None if x is None else round(x, 1)


def r2(x):
    return None if x is None else round(x, 2)


def band_of_share(share_pct, edges) -> int:
    """0 = none at all, then one band per edge, last band = above the last edge."""
    if share_pct <= 0:
        return 0
    for i, e in enumerate(edges):
        if share_pct <= e:
            return i + 1
    return len(edges) + 1


def main() -> int:
    tol_m = float(sys.argv[1]) if len(sys.argv) > 1 else TOL_M
    stats = json.loads((DATA / "stats.json").read_text())
    br = json.loads((DATA / "baserate.json").read_text())
    geo = json.loads((PUB / "adm1.json").read_text())
    mills = json.loads((PUB / "mills.json").read_text())["rows"]
    ledger = json.loads((PUB / "ledger.json").read_text())["rows"]
    review = json.loads((PUB / "review.json").read_text())
    clusters_file = json.loads((PUB / "clusters.json").read_text())

    cat = br["catchment"]
    ctl = br["controls"]
    ef = ctl["event_floor"]
    ident = ctl["identifiability"]
    palm = ctl["palm_extent"]
    loss = br["loss_split"]
    byp = cat["by_province"]
    nat = cat["national"]

    # ── geometry: project nothing here, just thin and hand over lon/lat ────────────
    xs = [p[0] for f in geo["features"] for poly in polygons_of(f) for r in poly for p in r]
    ys = [p[1] for f in geo["features"] for poly in polygons_of(f) for r in poly for p in r]
    bbox = [min(xs), min(ys), max(xs), max(ys)]
    tol_y = tol_m / M_PER_DEG_LAT
    rings: dict[str, list] = {}
    raw_polys: dict[str, list] = {}
    before = after = 0
    rings_before = rings_after = 0

    for f in geo["features"]:
        name = f["properties"]["province"]
        raw_polys[name] = polygons_of(f)
        raw = [r for poly in polygons_of(f) for r in poly if len(r) >= 4]
        rings_before += len(raw)
        before += sum(len(r) for r in raw)
        out = []
        for r in raw:
            lat_mid = sum(p[1] for p in r) / len(r)
            tol_x = tol_m / max(1.0, M_PER_DEG_LON * math.cos(math.radians(lat_mid)))
            q = quantise(simplify(r, tol_x, tol_y), DEC)
            if len(q) >= 4:
                out.append(q)
        # Scoped to the whole province, not to each ring: applying it per ring would
        # keep full detail for every islet and cost thousands of points for nothing,
        # while a province with no outline at all is a province a reader cannot find.
        if not out and raw:
            q = quantise(max(raw, key=len), DEC + 2)
            if len(q) >= 4:
                out.append(q)
        if not out:
            raise SystemExit(f"[plain] {name} collapsed to nothing at {tol_m:.0f} m")
        rings_after += len(out)
        after += sum(len(r) for r in out)
        rings[name] = out

    # ── mills: a real province, and how many rivals can claim the same hectare ────
    pts = [unit_sphere(m["latitude"], m["longitude"]) for m in mills]
    chord2 = (2.0 * math.sin(OVERLAP_KM / R_EARTH_KM / 2.0)) ** 2
    overlap = []
    for i, (x, y, z) in enumerate(pts):
        n = 0
        for j, (u, v, w) in enumerate(pts):
            if i != j and (x - u) ** 2 + (y - v) ** 2 + (z - w) ** 2 <= chord2:
                n += 1
        overlap.append(n)

    # bounding boxes first: 1,200 points against 1,334 rings is cheap only if most
    # provinces are rejected on a rectangle
    boxes = {}
    for name, ps in raw_polys.items():
        px_ = [p[0] for poly in ps for r in poly for p in r]
        py_ = [p[1] for poly in ps for r in poly for p in r]
        boxes[name] = (min(px_), min(py_), max(px_), max(py_))
    mill_prov: list[str | None] = []
    for m in mills:
        x, y = m["longitude"], m["latitude"]
        hit = None
        for name, ps in raw_polys.items():
            bx0, by0, bx1, by1 = boxes[name]
            if not (bx0 - 0.05 <= x <= bx1 + 0.05 and by0 - 0.05 <= y <= by1 + 0.05):
                continue
            if any(in_polygon(x, y, poly) for poly in ps):
                hit = name
                break
        mill_prov.append(hit)
    n_unassigned = sum(1 for p in mill_prov if p is None)
    mills_in = {}
    for p in mill_prov:
        if p:
            mills_in[p] = mills_in.get(p, 0) + 1
    dirty_field = len({(m["province"] or "").strip() for m in mills})

    # ── the twelve-month double count ─────────────────────────────────────────────
    # alert_ha_12m is "hectares alerted within 50 km of THIS mill in the last twelve
    # months", so summing it over mills counts a hectare once per claiming mill.
    # The comparator is the same twelve months of the weekly ledger.
    weeks = sorted({r["week"] for r in ledger})
    recent = set(weeks[-52:])
    actual_12m = sum(r["ha"] for r in ledger if r["week"] in recent)
    claimed_12m = sum(m["alert_ha_12m"] or 0.0 for m in mills)
    mill_ha = [m["alert_ha_12m"] or 0.0 for m in mills]

    # ── per-province records ──────────────────────────────────────────────────────
    provinces = []
    for f in geo["features"]:
        name = f["properties"]["province"]
        pr = f["properties"]
        alert_ha = float(pr.get("alert_ha") or 0.0)
        b = byp.get(name)
        base = b["domain_base_50"] if b else None
        land = b["land_base_50"] if b else None
        share = b["alert_share_50"] if b else None
        lift = b["lift_50"] if b else None
        thin = alert_ha < MATERIAL_HA and alert_ha > 0
        none_at_all = alert_ha <= 0 or b is None

        # Views 0 and 1 share one eight-slot legend: bands 0-5 are the share ramp
        # (band_of_share returns 0..len(SHARE_EDGES)+1), 6 is the materiality mask and
        # 7 is "no clearing at all".  The first draft reused slot 5 for the mask, which
        # silently painted six thin provinces with the >95% electric fill — the single
        # brightest colour on the page, given to the provinces with the least evidence.
        MASK, NONE = len(SHARE_EDGES) + 2, len(SHARE_EDGES) + 3
        # view 0 — the null.  Measured on the forest lattice, so it is solid even
        # where there is almost no clearing; no materiality mask applies.
        if b is None:
            v0 = NONE
        else:
            v0 = band_of_share(pct(base, 2), SHARE_EDGES)
        # view 1 — the observed share, same ramp, masked where the share rests on
        # too few hectares to mean anything.
        if none_at_all:
            v1 = NONE
        elif thin:
            v1 = MASK
        else:
            v1 = band_of_share(pct(share, 2), SHARE_EDGES)
        # view 2 — the ratio.
        if none_at_all:
            v2 = 6
        elif thin:
            v2 = 1
        elif lift is None:
            v2 = 0
        elif lift < LIFT_EDGES[0]:
            v2 = 2
        elif lift < LIFT_EDGES[1]:
            v2 = 3
        elif lift < LIFT_EDGES[2]:
            v2 = 4
        else:
            v2 = 5

        provinces.append({
            "name": name,
            "alert_ha": round(alert_ha, 1),
            "events": int(pr.get("clusters") or 0),
            "base_pct": pct(base),
            "land_pct": pct(land),
            "share_pct": pct(share),
            "lift": r2(lift),
            "n_mills": mills_in.get(name, 0),
            "domain_ha": round(b["domain_ha"], 0) if b else None,
            "land_ha": round(b["land_ha"], 0) if b else None,
            "v": [v0, v1, v2],
            "thin": thin,
            "measured": b is not None,
        })
    provinces.sort(key=lambda p: -p["alert_ha"])

    # ── the radius curve: the whole argument in eight rows ────────────────────────
    radius = [{
        "km": int(k),
        "base_pct": pct(v["domain_base"]),
        "land_pct": pct(v["land_base"]),
        "alert_pct": pct(v["alert_ha_share"]),
        "lift": r1(v["lift_vs_domain"]),
        "lift_land": r2(v["lift_vs_land"]),
    } for k, v in sorted(nat.items(), key=lambda kv: int(kv[0]))]
    best = max(radius, key=lambda r: r["lift"])

    # ── the size gradient behind the event floor ──────────────────────────────────
    sizes = [{
        "band": s["band"],
        "events": s["events"],
        "ha": round(s["ha"], 0),
        "within_pct": pct(s["within_50km_ha_share"]),
        "median_km": r1(s["median_mill_km"]),
        "agree_pct": pct(a["agree"]),
    } for s, a in zip(ef["by_size"], ident["glad_agreement_by_size"])]

    # ── how much of "tree cover loss" is a plantation being cut ───────────────────
    ps = review["plantation_loss_share"]
    years = sorted(int(y) for y in ps)
    plantation = [{"year": y, "pct": pct(ps[str(y)])} for y in years]

    g = stats["gates"]
    gates = [
        {"id": "G-H1", "status": g["G-H1"]["status"],
         "n": g["G-H1"]["n_comparisons"], "tol": g["G-H1"]["tolerance_pct"],
         "worst": r1(g["G-H1"]["max_abs_pct_diff"]),
         "worst_ha": r2(g["G-H1"]["worst"]["ours_ha"]),
         "worst_where": g["G-H1"]["worst"]["province"],
         "n_material": g["G-H1"]["n_material"],
         "floor_ha": int(g["G-H1"]["materiality_floor_ha"]),
         "material_worst": r1(g["G-H1"]["max_abs_pct_diff_material"]),
         "material_status": g["G-H1"]["status_material"]},
        {"id": "G-H2", "status": g["G-H2"]["status"], "tol": g["G-H2"]["tolerance_pct"],
         "worst": r1(g["G-H2"]["max_abs_pct_diff"])},
        {"id": "G-H3", "status": g["G-H3"]["status"],
         "floor_pct": pct(g["G-H3"]["threshold"]),
         "got_pct": pct(g["G-H3"]["agreement_share"]),
         "n": g["G-H3"]["n_clusters"], "window": g["G-H3"]["window_days"]},
        {"id": "G-H4", "status": g["G-H4"]["status"],
         "floor_pct": pct(g["G-H4"]["floor"]),
         "got_pct": pct(g["G-H4"]["riau_linked_share"]),
         "base_pct": pct(byp["Riau"]["domain_base_50"]),
         "lift": r2(byp["Riau"]["lift_50"])},
    ]

    n_no_mill = sum(1 for p in provinces if p["measured"] and p["base_pct"] == 0)
    no_mill_named = sorted(
        (p for p in provinces if p["measured"] and p["base_pct"] == 0
         and not p["thin"] and p["alert_ha"] > 0),
        key=lambda p: -p["alert_ha"])
    hot = [p for p in provinces if p["v"][2] == 5]
    chance = [p for p in provinces if p["v"][2] == 3]

    say = {
        # the base rate, at the published radius
        "radius_km": review["radius_km"],
        "domain_pct": pct(nat["50"]["domain_base"]),
        "land_pct": pct(nat["50"]["land_base"]),
        "alert_pct": pct(nat["50"]["alert_ha_share"]),
        "lift50": r1(nat["50"]["lift_vs_domain"]),
        "lift50_land": r1(nat["50"]["lift_vs_land"]),
        "domain_ha": round(cat["domain_ha"], 0),
        "land_ha": round(cat["land_ha"], 0),
        "domain_of_land_pct": pct(cat["domain_share_of_land"]),
        # the sharpest and the weakest radius
        "best_km": best["km"],
        "best_lift": best["lift"],
        "best_base_pct": best["base_pct"],
        "best_alert_pct": best["alert_pct"],
        "wide_km": radius[-1]["km"],
        "wide_lift": radius[-1]["lift"],
        "wide_base_pct": radius[-1]["base_pct"],
        "wide_alert_pct": radius[-1]["alert_pct"],
        "near_km": radius[0]["km"],
        "near_lift_land": radius[0]["lift_land"],
        "near_land_pct": radius[0]["land_pct"],
        "near_alert_pct": radius[0]["alert_pct"],
        # the event floor
        "floor_ha": cat["min_cluster_ha"] if "min_cluster_ha" in cat
        else stats["clusters"]["min_cluster_ha"],
        "floor_keeps_pct": pct(ef["event_floor_keeps"]),
        "unfiltered_pct": pct(ef["unfiltered_within_50km"]),
        "small_within_pct": sizes[0]["within_pct"],
        "small_median_km": sizes[0]["median_km"],
        "small_band": sizes[0]["band"],
        "big_within_pct": sizes[-1]["within_pct"],
        "big_median_km": sizes[-1]["median_km"],
        "big_band": sizes[-1]["band"],
        "small_agree_pct": sizes[0]["agree_pct"],
        "big_agree_pct": sizes[-1]["agree_pct"],
        # identifiability
        "mills_per_ha": r1(ident["mills_claiming_a_hectare"]
                           ["mean_over_alert_ha_in_catchment"]),
        "mills_median": int(ident["mills_claiming_a_hectare"]["median"]),
        "mills_p90": int(ident["mills_claiming_a_hectare"]["p90"]),
        "mills_max": int(ident["mills_claiming_a_hectare"]["max"]),
        "two_plus_pct": pct(ident["mills_claiming_a_hectare"]
                            ["share_of_catchment_ha_with_2plus_mills"]),
        "five_plus_pct": pct(ident["mills_claiming_a_hectare"]
                             ["share_of_catchment_ha_with_5plus_mills"]),
        "claimed_12m_ha": round(claimed_12m, 0),
        "actual_12m_ha": round(actual_12m, 0),
        "claim_ratio": r1(claimed_12m / actual_12m) if actual_12m else None,
        "overlap_median": sorted(overlap)[len(overlap) // 2],
        "overlap_max": max(overlap),
        "overlap_alone": sum(1 for v in overlap if v == 0),
        "overlap_km": int(OVERLAP_KM),
        "n_mills_listed": len(mills),
        "n_mills_total": cat["n_mills"],
        "mills_min_ha": r1(min(mill_ha)),
        "mills_top_ha": r1(max(mill_ha)),
        "n_mill_provinces": len(mills_in),
        "uml_province_values": dirty_field,
        # the country, counted
        "n_events": stats["clusters"]["n"],
        "total_ha": round(stats["clusters"]["ha"], 0),
        "first_date": stats["clusters"]["first_date"],
        "last_date": stats["clusters"]["last_date"],
        "dropped_ha": round(stats["clusters"]["dropped_outside_indonesia_ha"], 0),
        "n_provinces": len(provinces),
        "n_with_alerts": review["provinces_with_alerts"],
        "n_no_mill": n_no_mill,
        "no_mill_top": no_mill_named[0]["name"] if no_mill_named else None,
        "no_mill_top_ha": no_mill_named[0]["alert_ha"] if no_mill_named else None,
        "n_hot": len(hot),
        "hot_names": [p["name"] for p in hot],
        "hot_top": hot[0]["name"] if hot else None,
        "n_chance": len(chance),
        "material_ha": int(MATERIAL_HA),
        # what "tree cover loss" actually contains
        "plantation_pct": pct(review["plantation_loss_grand_share"]),
        "plantation_first_year": years[0],
        "plantation_last_year": years[-1],
        "plantation_peak_pct": max(p["pct"] for p in plantation),
        "plantation_peak_year": max(plantation, key=lambda p: p["pct"])["year"],
        "plantation_last_pct": plantation[-1]["pct"],
        "sdpt_palm_ha": int(palm["sdpt_ha"]["oil_palm"]),
        "palm_in_domain_pct": pct(palm["sdpt_palm_in_radd_domain_share"]),
        "descals_mha": palm["descals_2021_idn_mapped_mha"],
        "gaveau_mha": palm["gaveau_2022_idn_mapped_mha"],
        # sensors
        "radar_lead_days": int(ident["radar_lead_days"]["median"]),
        "radar_first_pct": pct(ident["radar_lead_days"]["share_radar_first"]),
        "out_of_window_pct": pct(ident["radar_lead_days"]["out_of_window_share"]),
        # what the case cannot see
        "primary_share": pct(stats["radd_domain"]["primary_share_of_alert_ha"]),
        "clusters_shown": clusters_file["n_shown"],
        "clusters_min_ha": clusters_file["min_ha_shown"],
        "n_rejected_sources": len(stats["rejected_sources"]),
        "vintage_radd": stats["vintages"]["radd"],
        "vintage_mills": stats["vintages"]["mills"],
    }

    out = {
        "generated": br["generated"],
        "stats_generated": stats["generated"],
        "tolerance_m": tol_m,
        "bbox": [round(v, DEC) for v in bbox],
        "points_before": before,
        "points_after": after,
        "rings_before": rings_before,
        "rings_after": rings_after,
        "lattice_m": cat["lattice_m"],
        "share_edges": SHARE_EDGES,
        "lift_edges": LIFT_EDGES,
        "rings": rings,
        "provinces": provinces,
        "radius": radius,
        "sizes": sizes,
        "plantation": plantation,
        "gates": gates,
        "say": say,
        # 1,200 mills with the count of rivals that can claim the same hectare. Not
        # inlined: the map, the search, the three views and every printed figure work
        # without it, and it is only wanted once a reader asks "which mill, then?"
        "mills_url": "data/plain-mills.json",
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(out, separators=(",", ":"), ensure_ascii=False) + "\n")

    prov_index = sorted(mills_in)
    pi = {n: i for i, n in enumerate(prov_index)}
    rows = []
    for m, ov, pv in zip(mills, overlap, mill_prov):
        rows.append([
            m["mill_name"],
            m["parent_com"] or "",
            pi.get(pv, -1),
            1 if (m["rspo_statu"] or "").startswith("RSPO Certified") else 0,
            round(m["alert_ha_12m"] or 0.0, 1),
            round(m["peat_alert_ha_12m"] or 0.0, 1),
            ov,
            round(m["longitude"], 3),
            round(m["latitude"], 3),
        ])
    rows.sort(key=lambda r: -r[4])
    MILLS_OUT.write_text(json.dumps(
        {"cols": ["name", "group", "prov", "rspo", "ha", "peat_ha", "overlap", "lon", "lat"],
         "provinces": prov_index, "rows": rows},
        separators=(",", ":"), ensure_ascii=False) + "\n")

    kb = OUT.stat().st_size / 1024
    mkb = MILLS_OUT.stat().st_size / 1024
    print(f"[plain] geometry {before:,} -> {after:,} points ({after / before:.1%}), "
          f"{rings_before:,} -> {rings_after:,} rings at {tol_m:.0f} m")
    print(f"[plain] {len(provinces)} provinces, {say['n_with_alerts']} with clearing, "
          f"{n_no_mill} with no mill within {say['radius_km']} km of their watched forest")
    print(f"[plain] base {say['domain_pct']}% of watched forest, {say['alert_pct']}% of "
          f"alerted hectares -> {say['lift50']}x; sharpest at {say['best_km']} km "
          f"({say['best_lift']}x), weakest at {say['wide_km']} km ({say['wide_lift']}x)")
    print(f"[plain] {say['n_hot']} province(s) clearly concentrated {say['hot_names']}; "
          f"{say['n_chance']} no better than chance")
    print(f"[plain] mills: {len(mills)} of {say['n_mills_total']} listed, "
          f"{n_unassigned} unplaced, {say['n_mill_provinces']} provinces "
          f"(UML's own province field has {dirty_field} distinct values)")
    print(f"[plain] mill catchments claim {say['claimed_12m_ha']:,.0f} ha of the "
          f"{say['actual_12m_ha']:,.0f} ha alerted in 52 weeks — {say['claim_ratio']}x over")
    print(f"[plain] {OUT.relative_to(CASE)}  {kb:.0f} KB  (inlined at build)")
    print(f"[plain] {MILLS_OUT.relative_to(CASE)}  {mkb:.0f} KB  (fetched on demand)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
