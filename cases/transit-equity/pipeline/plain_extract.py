#!/usr/bin/env python3
"""Everything the plain-language page needs, in one build-time record.

The technical dashboard fetches nine files totalling 2.7 MB — a travel-time matrix in
thirteen parts, 5,766 destination cells, 1,511 origin outlines and 249 route
geometries. That is the right trade for a dashboard someone came to operate. It is the
wrong one for a page that has to answer "how much of the city can I reach from my
house?" for somebody who has never heard of a kelurahan.

WHAT THIS EMITS

  web/src/data/plain.json         inlined at build; nothing is fetched to draw the map
  web/public/data/plain-bus.json  the 240 bus and minibus route lines, fetched only if
                                  the reader asks to see the network drawn

plain.json carries, for each of the 1,511 kelurahan and desa: its name, its kecamatan,
its regency, whether it is inside DKI Jakarta, its population, what share of the
region's job-dense floorspace it can reach at each of the three time budgets, what the
rail layer adds, what the bus layer adds, minutes to the nearest hospital, the poverty
rate of its kecamatan, and a precomputed colour band for each of the seven map states
the page can be in. Every threshold comparison happens here, so the page template does
no arithmetic and cannot invent a number the pipeline did not compute.

WHAT IT LEAVES OUT, AND WHY

  the travel-time matrix (1,511 x 5,766 x 3 scenarios)
      The page never needs a single origin-destination pair. It needs the summary the
      pipeline already computed from them.

  the 5,766 destination cells
      A 1 km lattice of floorspace and population. Interesting on a dashboard, and a
      second grid of colour on top of the administrative map would be two maps fighting.

  the isochrone polygons
      Half a megabyte of reachable-area outlines for a handful of featured origins. A
      page that answers for all 1,511 cannot feature six.

  per-unit poverty as anything finer than it is
      Poverty comes from Case F and is a *kecamatan* estimate, so all the kelurahan in
      one kecamatan share a value: 187 distinct numbers spread over 1,511 units. It is
      carried and used, and the page says so where it is used.

TWO THINGS THIS SCRIPT REFUSES TO DO

  1. It does not reconstruct the "poor and cut off" count from the published file. The
     review record counts 170 such units from the unrounded numbers; the same rule
     applied to the published file gives 172, because two more units were rounded to
     zero on the way out. Both numbers are emitted, separately labelled. The map is
     drawn from what the file actually contains and says so.

  2. It does not draw the six Kepulauan Seribu island units into the main map. They are
     kelurahan of DKI Jakarta lying 30 to 90 km offshore, and including them in the
     main frame nearly doubles its height for six units and 17,274 people, leaving the
     mainland squeezed into the bottom half. They are projected into their own framed
     inset at a stated fraction of the main scale, in the same SVG, with the same
     colours and the same interactions. No unit is dropped.

GEOMETRY

  Input outlines are already quantised to five decimals (about a metre). Douglas-Peucker
  at a tolerance set in metres — a degree of longitude is not a degree of latitude at
  6 degrees south — then rings are written as integer deltas on a 1e-4 degree lattice
  (about 11 m, well inside the tolerance) so the payload is small and the page can
  project it at build time.

  The unit-collapse fallback is scoped to the WHOLE UNIT, not to each ring: a unit left
  with no outline falls back to its largest raw ring. Applied per ring it would instead
  keep full detail for every offshore islet and cost thousands of points for nothing.

  The island inset is NOT simplified. Its units are scatters of islands 0.9 to 3.7 km
  across; at 200 m any tolerance would eat them, and all six together are only 612
  points.

Pure stdlib on purpose: there is no pandas, numpy or geopandas on the machine this is
written on. Everything here is a sum, a sort or a comparison.

    python3 cases/transit-equity/pipeline/plain_extract.py [tolerance_m]
"""

from __future__ import annotations

import json
import math
import pathlib
import sys

CASE = pathlib.Path(__file__).resolve().parent.parent
PUB = CASE / "web/public/data"
SRC = CASE / "web/src/data"
DATA = CASE / "data"
OUT = SRC / "plain.json"
BUS = PUB / "plain-bus.json"

TOL_M = 200.0            # ~1.9 px at the width the mainland map is drawn
BUS_TOL_M = 120.0        # route lines are drawn 1.6 px wide; finer buys nothing
SC = 10_000              # lattice: 1e-4 degrees, about 11 m
M_PER_DEG_LAT = 110_574.0
ISLAND_REGENCY = "Kepulauan Seribu"

# Band edges. A value strictly greater than an edge moves up a band, so band 0 is
# always "at or below the first edge" — for both of these that means "the published
# file holds exactly zero here".
JOB_EDGES = [0.0, 0.001, 0.005, 0.02, 0.05]
JOB_LABELS = [
    "essentially nothing",
    "less than a thousandth of the region's workplaces",
    "a thousandth to half a percent",
    "half a percent to 2%",
    "2% to 5%",
    "more than 5%",
]
RAIL_EDGES = [0.0, 0.002, 0.01, 0.03]
RAIL_LABELS = [
    "the trains add nothing here",
    "they add up to a fifth of a percent",
    "a fifth of a percent to 1%",
    "1% to 3%",
    "more than 3%",
]
DD_LABELS = [
    "better off, and reaches something",
    "better off, but reaches essentially nothing",
    "in the poorest fifth, and reaches something",
    "in the poorest fifth AND reaches essentially nothing",
]


# ────────────────────────────────────────────────────────────── geometry helpers
def m_per_deg_lon(lat: float) -> float:
    return 111_320.0 * math.cos(math.radians(lat))


def simplify(ring, tol_x: float, tol_y: float):
    """Douglas-Peucker, iterative so a long ring cannot blow the stack.

    Distances are measured in a space scaled by the tolerance in each axis, so one
    tolerance means the same number of metres north-south and east-west.
    """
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
        if worst > 1.0:                       # scaled space: 1.0 IS the tolerance
            keep[wi] = True
            stack.append((i, wi))
            stack.append((wi, j))
    out = [ring[k] for k, f in enumerate(keep) if f]
    return out if len(out) >= 4 else []


def rings_of(geom: dict):
    cs = geom["coordinates"]
    polys = cs if geom["type"] == "MultiPolygon" else [cs]
    return [r for p in polys for r in p]


def lattice(ring):
    """Integer lattice coordinates, consecutive duplicates removed."""
    q = [[int(round(x * SC)), int(round(y * SC))] for x, y in ring]
    return [p for i, p in enumerate(q) if i == 0 or p != q[i - 1]]


def deltas(ring):
    """[x0, y0, dx1, dy1, ...] — small integers, which keeps the payload small and
    keeps thirty thousand full coordinates out of every number pool that scans this
    directory."""
    out = [ring[0][0], ring[0][1]]
    for i in range(1, len(ring)):
        out.append(ring[i][0] - ring[i - 1][0])
        out.append(ring[i][1] - ring[i - 1][1])
    return out


def simplify_line(pts, tol_m: float):
    if len(pts) < 3:
        return pts
    lat_mid = sum(p[1] for p in pts) / len(pts)
    s = simplify(pts + [pts[-1]], tol_m / m_per_deg_lon(lat_mid), tol_m / M_PER_DEG_LAT)
    s = s[:-1] if len(s) > 2 else pts
    return s if len(s) >= 2 else pts


def band_of(v: float, edges) -> int:
    b = 0
    for i, e in enumerate(edges):
        if v > e:
            b = i + 1
    return b


def main() -> int:
    tol_m = float(sys.argv[1]) if len(sys.argv) > 1 else TOL_M

    geo = json.loads((PUB / "adm4.geojson").read_text())
    acc = json.loads((PUB / "access.json").read_text())
    net = json.loads((PUB / "network.json").read_text())
    rev = json.loads((SRC / "review.json").read_text())
    art = json.loads((SRC / "article.json").read_text())
    eq = json.loads((DATA / "equity.json").read_text())
    st = json.loads((DATA / "stats.json").read_text())

    order = acc["order"]
    rows = acc["rows"]
    cuts = [str(c) for c in acc["cutoffs"]]
    CUT = str(eq["cutoff_min"])

    # ── the poverty join ──────────────────────────────────────────────────────
    # review.json's G scatter is written in the same order access.json publishes, one
    # entry per unit, x = the kecamatan poverty rate. That alignment is the only thing
    # letting a page colour by poverty at all, so it is asserted rather than assumed:
    # if a future run reorders either file this fails loudly instead of drawing a map
    # whose colours belong to different places than its shapes.
    scat = rev["G_poverty"]["scatter"]
    if len(scat) != len(order):
        raise SystemExit(f"poverty scatter is {len(scat)} long, order is {len(order)}")
    for i, pid in enumerate(order):
        if abs(scat[i]["y"] - rows[pid]["all"][CUT][0]) > 1e-9:
            raise SystemExit(f"poverty scatter is not in access order at {i} ({pid})")
    poverty = [s["x"] for s in scat]

    quints = rev["G_poverty"]["quintiles"]
    poor_cut = quints[-1]["poverty_lo"]        # the poorest fifth starts here
    nres_km2 = rev["B_naive"]["denominator"]["total_nres_km2"]

    pop_total = sum(rows[p]["pop"] for p in order)

    # ── per-unit rows ─────────────────────────────────────────────────────────
    units, bands = [], {}
    for c in cuts:
        bands["j" + c] = []
        bands["r" + c] = []
    bands["dd"] = []
    band_pop = {k: {} for k in bands}
    band_n = {k: {} for k in bands}

    for i, pid in enumerate(order):
        r = rows[pid]
        pop = r["pop"]
        j = {c: r["all"][c][0] for c in cuts}
        rail = {c: round(r["all"][c][0] - r["no_rail"][c][0], 6) for c in cuts}
        bus = round(r["no_rail"][CUT][0] - r["walk"][CUT][0], 6)
        pv = poverty[i]
        zero = j[CUT] <= 0.0
        poor = pv >= poor_cut
        dd = 3 if (poor and zero) else 2 if poor else 1 if zero else 0
        units.append([
            r["n"], r["k"], r["r"], 1 if r["dki"] else 0, round(pop),
            j["30"], j["45"], j["60"],
            # km2 of workplace floor reachable, one per time budget, so the card never
            # has to multiply anything in the browser
            round(j["30"] * nres_km2, 3),
            round(j["45"] * nres_km2, 3),
            round(j["60"] * nres_km2, 3),
            rail[CUT], bus,
            r["all_x"]["nh"], r["all"][CUT][1], pv, dd,
        ])
        for c in cuts:
            for key, val, edges in (("j" + c, j[c], JOB_EDGES),
                                    ("r" + c, rail[c], RAIL_EDGES)):
                b = band_of(val, edges)
                bands[key].append(b)
                band_n[key][b] = band_n[key].get(b, 0) + 1
                band_pop[key][b] = band_pop[key].get(b, 0.0) + pop
        bands["dd"].append(dd)
        band_n["dd"][dd] = band_n["dd"].get(dd, 0) + 1
        band_pop["dd"][dd] = band_pop["dd"].get(dd, 0.0) + pop

    def tally(key, n_bands):
        return [{"b": b, "units": band_n[key].get(b, 0),
                 "pop": round(band_pop[key].get(b, 0.0)),
                 "pop_share": round(band_pop[key].get(b, 0.0) / pop_total, 4)}
                for b in range(n_bands)]

    # ── geometry ──────────────────────────────────────────────────────────────
    tol_y = tol_m / M_PER_DEG_LAT
    feats = {f["properties"]["id"]: f for f in geo["features"]}
    missing = [p for p in order if p not in feats]
    if missing:
        raise SystemExit(f"{len(missing)} unit(s) in access.json have no outline: {missing[:4]}")

    main_ids = [p for p in order if rows[p]["r"] != ISLAND_REGENCY]
    isle_ids = [p for p in order if rows[p]["r"] == ISLAND_REGENCY]

    rings_by_id, before, after, fallbacks = {}, 0, 0, []
    for pid in order:
        raw = [r for r in rings_of(feats[pid]["geometry"]) if len(r) >= 4]
        before += sum(len(r) for r in raw)
        out = []
        if pid in isle_ids:
            # Not simplified: see the module docstring. Six units, 612 points.
            out = [q for q in (lattice(r) for r in raw) if len(q) >= 4]
        else:
            for r in raw:
                lat_mid = sum(p[1] for p in r) / len(r)
                q = lattice(simplify(r, tol_m / m_per_deg_lon(lat_mid), tol_y))
                if len(q) >= 4:
                    out.append(q)
            # Whole-unit fallback, never per ring.
            if not out and raw:
                q = lattice(max(raw, key=len))
                if len(q) >= 4:
                    out.append(q)
                    fallbacks.append(pid)
        if not out:
            raise SystemExit(f"{pid} ({rows[pid]['n']}) has no drawable outline")
        after += sum(len(r) for r in out)
        rings_by_id[pid] = [deltas(q) for q in out]

    def bbox_of(ids):
        xs = [p[0] for i in ids for r in rings_by_id[i] for p in ((r[0], r[1]),)]
        lo0 = la0 = 10 ** 9
        lo1 = la1 = -10 ** 9
        for i in ids:
            for r in rings_by_id[i]:
                x, y = r[0], r[1]
                lo0, lo1 = min(lo0, x), max(lo1, x)
                la0, la1 = min(la0, y), max(la1, y)
                for k in range(2, len(r), 2):
                    x += r[k]
                    y += r[k + 1]
                    lo0, lo1 = min(lo0, x), max(lo1, x)
                    la0, la1 = min(la0, y), max(la1, y)
        del xs
        return [lo0, la0, lo1, la1]

    main_bbox = bbox_of(main_ids)
    isle_bbox = bbox_of(isle_ids)

    # Locator rings for the island units: at any scale that fits the archipelago into a
    # side panel each island is a few pixels across, so a ring around the unit's
    # centre is what makes it findable, focusable and clickable.
    isle_centre = {}
    for pid in isle_ids:
        n = 0
        sx = sy = 0
        for r in rings_by_id[pid]:
            x, y = r[0], r[1]
            sx += x
            sy += y
            n += 1
            for k in range(2, len(r), 2):
                x += r[k]
                y += r[k + 1]
                sx += x
                sy += y
                n += 1
        isle_centre[pid] = [round(sx / n), round(sy / n)]

    # ── the rail lines, inline: nine lines, 131 points ────────────────────────
    rail_lines, bus_lines = [], []
    rail_pts = bus_pts = bus_before = 0
    for ln in net["lines"]:
        pts = [[int(round(x * SC)), int(round(y * SC))] for x, y in ln["c"]]
        pts = [p for i, p in enumerate(pts) if i == 0 or p != pts[i - 1]]
        if len(pts) < 2:
            continue
        rec = {"m": ln["m"], "n": ln["n"], "c": deltas(pts)}
        if ln["m"] in ("krl", "mrt", "lrt"):
            rail_lines.append(rec)
            rail_pts += len(pts)
        else:
            bus_before += len(ln["c"])
            s = simplify_line(ln["c"], BUS_TOL_M)
            q = [[int(round(x * SC)), int(round(y * SC))] for x, y in s]
            q = [p for i, p in enumerate(q) if i == 0 or p != q[i - 1]]
            if len(q) < 2:
                continue
            bus_lines.append({"m": ln["m"], "n": ln["n"], "c": deltas(q)})
            bus_pts += len(q)

    # ── the incidence chart: what each layer adds, by tenth of the region ─────
    # Stacked, because that is the claim: walking is the floor, the bus segment is the
    # thickness of the bus system's contribution, the rail segment is the thickness of
    # the rail system's. Pixel rectangles are computed here so the page template does
    # no arithmetic at all.
    dec = rev["I_incidence"]["deciles"]
    CH_W, CH_H, GAP = 1000.0, 260.0, 6.0
    top = max(d["all"] for d in dec)
    bw = (CH_W - GAP * (len(dec) - 1)) / len(dec)
    chart = {"w": round(CH_W), "h": round(CH_H), "top": top, "bars": []}
    for i, d in enumerate(dec):
        walk = d["walk"]
        bus_add = round(d["no_rail"] - d["walk"], 6)
        rail_add = round(d["all"] - d["no_rail"], 6)
        x = round(i * (bw + GAP), 1)
        segs, y = [], CH_H
        for key, val in (("walk", walk), ("bus", bus_add), ("rail", rail_add)):
            h = val / top * CH_H
            y -= h
            segs.append({"k": key, "v": val, "y": round(y, 1), "h": round(h, 1)})
        chart["bars"].append({
            "d": d["d"], "x": x, "w": round(bw, 1), "cx": round(x + bw / 2, 1),
            "walk": walk, "bus": bus_add, "rail": rail_add, "all": d["all"],
            "segs": segs,
        })

    # ── every scalar the prose quotes, imported from the records it came from ──
    inc = rev["I_incidence"]
    H = rev["H_precision"]
    K = rev["K_denominator"]
    G = rev["G_poverty"]
    D = rev["D_maup"]
    E = rev["E_edge"]
    B = rev["B_naive"]
    A = rev["A_threshold"]
    C = rev["C_opportunity"]
    F = rev["F_rail"]
    J = rev["J_volume"]
    g1, g3, g4 = st["G-G1"], st["G-G3"], st["G-G4"]
    pair = art["pairing"]
    feeds = art["feeds"]

    zero_units_file = tally("j" + CUT, len(JOB_LABELS))[0]["units"]
    zero_pop_file = tally("j" + CUT, len(JOB_LABELS))[0]["pop"]

    # The card opens on something rather than on an empty box — and on the case's
    # finding rather than its best-case: the most populous place in the region that the
    # network reaches no job-dense floorspace from at all.
    zero_ids = [(units[i][4], p) for i, p in enumerate(order)
                if rows[p]["all"][CUT][0] <= 0.0]
    default_id = max(zero_ids)[1] if zero_ids else order[0]

    fig = {
        # the region
        "n_units": len(order),
        "n_dest_cells": st["destinations"],
        "cell_m": st["inputs"]["destinations"]["cell_m"],
        "pop_total": round(pop_total),
        "dki_pop": round(art["population"]["dki"]),
        "dki_pop_share": art["population"]["dki_share"],
        "nres_km2": nres_km2,
        "study_area_km2": D["study_area_km2"],
        "dki_area_km2": D["dki_area_km2"],
        "mean_storeys": J["mean_storeys"],
        # what the middle household can reach
        "median_share": eq["scenarios"]["all"]["median_jobs_share"],
        "median_km2": round(eq["scenarios"]["all"]["median_jobs_share"] * nres_km2, 3),
        "dki_median": eq["scenarios"]["all"]["dki_median"],
        "dki_median_km2": round(eq["scenarios"]["all"]["dki_median"] * nres_km2, 2),
        "bodetabek_median": eq["scenarios"]["all"]["bodetabek_median"],
        "bodetabek_median_km2": round(
            eq["scenarios"]["all"]["bodetabek_median"] * nres_km2, 3),
        "dki_vs_bodetabek": A["rows"][-1]["ratio"],
        # the two matte bands, which are most of the map
        "dark_units": tally("j" + CUT, len(JOB_LABELS))[0]["units"]
                      + tally("j" + CUT, len(JOB_LABELS))[1]["units"],
        "dark_pop_share": round(tally("j" + CUT, len(JOB_LABELS))[0]["pop_share"]
                                + tally("j" + CUT, len(JOB_LABELS))[1]["pop_share"], 4),
        # reaching nothing
        # Prefer the export's own count over review.json's: access.json is the file
        # the map is drawn from, and it now distinguishes a true zero from a value that
        # merely rounds to one. Taking it from a different record left two numbers that
        # could drift apart, which is the failure this whole extract exists to avoid.
        "zero_units_true": acc.get("true_zero_n", H["true_zero"]),
        "zero_units_source": "access.json" if "true_zero_n" in acc else "review.json H",
        "zero_pop_true": round(art["population"]["zero_jobs_pop"]),
        "zero_pop_share_true": art["population"]["zero_jobs_pop_share"],
        "zero_units_file": zero_units_file,
        "zero_pop_file": zero_pop_file,
        "zero_units_extra": zero_units_file - H["true_zero"],
        "zero_pop_extra": zero_pop_file - round(art["population"]["zero_jobs_pop"]),
        # the rounding that invented zeros (check H)
        "h_published_zero_4dp": H["published_zero_at_4dp"],
        "h_quantised": H["quantised_to_zero"],
        "h_quantised_pop": round(H["quantised_pop"]),
        "h_quantised_pop_share": H["quantised_pop_share"],
        # who gains from what
        "rail_spread_delta": eq["rail_contribution"]["gini_delta"],
        "transit_spread_delta": eq["transit_contribution"]["gini_delta"],
        "rail_mean_delta": inc["rail"]["mean_delta"],
        "transit_mean_delta": inc["transit"]["mean_delta"],
        "rail_dki_share": inc["rail"]["dki_share_of_gain"],
        "transit_dki_share": inc["transit"]["dki_share_of_gain"],
        "rail_top_decile": inc["rail"]["top_decile_share_of_gain"],
        "transit_top_decile": inc["transit"]["top_decile_share_of_gain"],
        "rail_dki_mean": inc["rail"]["dki_mean_delta"],
        "rail_bod_mean": inc["rail"]["bod_mean_delta"],
        "spread_all": inc["scenarios"]["all"]["gini"],
        "spread_no_rail": inc["scenarios"]["no_rail"]["gini"],
        "spread_walk": inc["scenarios"]["walk"]["gini"],
        "units_gaining_rail": sum(1 for b in bands["r" + CUT] if b > 0),
        "units_gaining_rail_30": sum(1 for b in bands["r30"] if b > 0),
        # u[12] is what the bus layer adds (no-rail minus walking); u[10] is km2 reached by everything,
        # which once stood here and counted the neighbourhoods reaching anything at all
        "units_gaining_bus": sum(1 for u in units if u[12] > 0),
        "bus_spread_delta": eq["bus_contribution"]["gini_delta"],
        # the review computes rail and the whole system only; the bus layer on its own is in equity.json
        "bus_mean_delta": eq["incidence"]["bus"]["mean_delta"],
        "bus_dki_share": eq["incidence"]["bus"]["dki_share_of_gain"],
        "bus_top_decile": eq["incidence"]["bus"]["top_decile_share_of_gain"],
        # poverty
        "poverty_rho": G["spearman_rho"],
        "poverty_kecamatan": G["kecamatan_matched"],
        "poverty_distinct": G["distinct_poverty_values"],
        "poverty_year": G["vintage_year"],
        "poor_cut": poor_cut,
        "dd_units_record": G["double_disadvantage_units"],
        "dd_pop_record": round(G["double_disadvantage_pop"]),
        "dd_pop_share_record": G["double_disadvantage_pop_share"],
        "dd_units_file": band_n["dd"].get(3, 0),
        "dd_pop_file": round(band_pop["dd"].get(3, 0.0)),
        "q1_zero_share": quints[0]["zero_share"],
        "q5_zero_share": quints[-1]["zero_share"],
        # the choices that move the answer
        "spread_by_cutoff": [{"cutoff": r["cutoff"], "spread": r["gini"],
                              "median": r["median"], "zero_units": r["zero_units"]}
                             for r in A["rows"]],
        "rho_45_60": A["rho_45_60"],
        "rho_30_60": A["rho_30_60"],
        # Check K, stated the way the numbers actually behave. Changing the denominator
        # moves the LEVEL by 2.6x and leaves the spread almost exactly where it was —
        # a spread measure is blind to scale by construction. What halves the spread is
        # a different decision entirely: dropping the 1,241 units outside DKI. Two
        # separate choices, and it would be easy to publish one as the other.
        "spread_region_denominator": K["dki_on_region_denominator"]["gini"],
        "spread_city_denominator": K["dki_on_city_denominator"]["gini"],
        "city_share_of_floorspace": K["city_denominator_share_of_region"],
        "denominator_lift": K["lift"],
        "dki_on_region_median": K["dki_on_region_denominator"]["median"],
        "dki_on_city_median": K["dki_on_city_denominator"]["median"],
        "dki_on_region_mean": K["dki_on_region_denominator"]["mean"],
        "dki_on_city_mean": K["dki_on_city_denominator"]["mean"],
        # who you count, which is the choice that really halves the spread
        "dki_units": sum(1 for u in units if u[3] == 1),
        "bodetabek_units": sum(1 for u in units if u[3] == 0),
        "spread_dki_only": K["dki_on_region_denominator"]["gini"],
        "gates_failed": st["gates_hard"] - st["gates_passed"],
        "maup": [{"level": r["level"], "units": r["units"], "spread": r["gini"],
                  "zero_units": r["zero_units"]} for r in D["rungs"]],
        "area_ratio": D["area_km2"]["ratio"],
        "area_min": D["area_km2"]["min"],
        "area_max": D["area_km2"]["max"],
        "jobs_vs_people_spread": [C["job-dense floorspace"][-1]["gini"],
                                  C["population"][-1]["gini"]],
        "no_hospital_pop": round(art["population"]["no_hospital_pop"]),
        "no_hospital_share": eq["scenarios"]["all"]["pop_share_no_hospital_60min"],
        "volume_spread": J["volume"]["gini"],
        "volume_rho": J["rho_surface_volume"],
        # the edge of the map, and the circle that nearly did the job
        "edge_units": E["within_10km_units"],
        "edge_pop": round(E["within_10km_pop"]),
        "edge_pop_share": E["within_10km_pop_share"],
        "naive_explained": B["r2_naive"],
        "naive_failures": B["network_failures"],
        "naive_failure_pop": round(B["network_failure_pop"]),
        "beyond_20km_jobs": B["denominator"]["beyond_20km_jobs_share"],
        # the network, and how well its timetable was reproduced
        "brt_routes": feeds["transjakarta_routes"],
        "mikrotrans_routes": feeds["mikrotrans_routes"],
        "angkot_routes": feeds["angkot_routes"],
        "rail_routes": feeds["rail_routes"],
        "total_stops": feeds["total_stops"],
        "frequent_stops": g4["people_near_transit"]["frequent_stops"],
        "headway_max_min": g4["people_near_transit"]["headway_max_min"],
        "worst_headway_min": feeds["worst_headway_min"],
        "snap_share": g3["snap_share"],
        "timetable_passed": g1["passed"],
        "timetable_of": g1["of"],
        "rail_optimism": F["mean_optimism"],
        "rail_caveat_pct": art["rail_caveat_pct"],
        "unreachable_units": g3["unreachable_origins"],
        "unreachable_pop": round(g3["unreachable_pop"]),
        "unreachable_mainland": g3["unreachable_mainland"],
        "gates_passed": st["gates_passed"],
        "gates_hard": st["gates_hard"],
        # two named places, from the record's own pairing
        "menteng_share": pair["menteng"]["pop_weighted_jobs_share"],
        "menteng_pop": round(pair["menteng"]["pop"]),
        "menteng_units": pair["menteng"]["kelurahan"],
        "menteng_hosp": pair["menteng"]["median_nearest_hospital_min"],
        "bekasi_share": pair["bekasi"]["pop_weighted_jobs_share"],
        "bekasi_pop": round(pair["bekasi"]["pop"]),
        "bekasi_units": pair["bekasi"]["kelurahan"],
        "bekasi_hosp": pair["bekasi"]["median_nearest_hospital_min"],
        "menteng_vs_bekasi": round(pair["menteng"]["pop_weighted_jobs_share"]
                                   / pair["bekasi"]["pop_weighted_jobs_share"], 1),
        # the islands, stated rather than hidden
        "isle_units": len(isle_ids),
        "isle_pop": round(sum(rows[p]["pop"] for p in isle_ids)),
        # the best place in the region, and the one the card opens on
        "best_name": eq["best"][0]["adm4_name"],
        "best_where": eq["best"][0]["adm2_name"],
        "best_share": eq["best"][0]["jobs_share"],
        "best_hosp": eq["best"][0]["nearest_hosp_min"],
        "default_id": default_id,
        "default_name": rows[default_id]["n"],
        # the middle neighbourhood at each time budget, so the card can say "better or
        # worse than the middle" without the browser recomputing a median
        "median_by_cutoff": {str(r["cutoff"]): r["median"] for r in A["rows"]},
    }

    # ── the eleven checks, titled without a metric name in sight ──────────────
    checks = [
        {"k": "A", "q": "Does the answer depend on the clock you pick?",
         "v": "the ranking barely moves, the spread does",
         "t": (f"At 30, 45 and 60 minutes the places come out in almost the same order "
               f"— agreement of {A['rho_45_60']} between the 45- and 60-minute "
               f"rankings, where 1 would be identical. The one-number spread, though, "
               f"runs from {A['rows'][0]['gini']} to {A['rows'][-1]['gini']}. The "
               f"ranking is robust; the headline figure is a choice.")},
        {"k": "B", "q": "Could a circle drawn on a map have done this instead?",
         "v": "most of the way, and then badly wrong in 34 places",
         "t": (f"Floorspace within a 10 km circle plus distance to the centre explains "
               f"about {B['r2_naive']:.0%} of the differences between places. But for "
               f"{B['network_failures']} units — {round(B['network_failure_pop']):,} "
               f"people — the circle says plenty and the network says nothing "
               f"reachable. Those are the places the routing exists to find.")},
        {"k": "C", "q": "Workplaces, people or hospitals — does the choice change it?",
         "v": "yes, and workplaces are the harshest of the three",
         "t": (f"Measured against where the region's workplaces are, the spread is "
               f"{C['job-dense floorspace'][-1]['gini']}. Against where its people "
               f"are, {C['population'][-1]['gini']}. Against hospitals it becomes a "
               f"different statement again: "
               f"{eq['scenarios']['all']['pop_share_no_hospital_60min']:.0%} of the "
               f"region cannot reach one in the hour.")},
        {"k": "D", "q": "Does the answer depend on how big the areas are?",
         "v": "yes — and the count of cut-off places nearly vanishes",
         "t": (f"The same travel times, summarised at three administrative levels, "
               f"give spreads of {D['rungs'][0]['gini']}, {D['rungs'][1]['gini']} and "
               f"{D['rungs'][2]['gini']}. The number of units reaching nothing falls "
               f"from {D['rungs'][0]['zero_units']} to {D['rungs'][1]['zero_units']} "
               f"to {D['rungs'][2]['zero_units']}. Report this at regency level and "
               f"the problem disappears from the table.")},
        {"k": "E", "q": "Does cutting the map at the region's border distort it?",
         "v": "a little, and it is bounded",
         "t": (f"Places within 10 km of the study boundary may have destinations just "
               f"outside it that were never counted. There are "
               f"{E['within_10km_units']} such units, "
               f"{round(E['within_10km_pop']):,} people, "
               f"{E['within_10km_pop_share']:.1%} of the region.")},
        {"k": "F", "q": "Do the hand-typed train times match the published ones?",
         "v": f"FAILED — {g1['passed']} of {g1['of']} journeys agreed",
         "t": (f"No operator publishes a machine-readable timetable for the KRL, MRT "
               f"or LRT, so their times were entered by hand from published headways. "
               f"Checked against four advertised journeys, "
               f"{g1['passed']} of {g1['of']} agreed. The one that failed is a bus "
               f"corridor whose advertised speed the schedule does not support. Across "
               f"the rail lines the schedule is optimistic by about "
               f"{F['mean_optimism']:.0%} against observed running times.")},
        {"k": "G", "q": "Do poorer areas have worse access?",
         "v": "yes, clearly",
         "t": (f"Ranking places by poverty and by what they can reach puts them in "
               f"nearly opposite orders — agreement of {G['spearman_rho']}, where 0 "
               f"would be no relationship and −1 a perfect inversion. In the "
               f"best-off fifth, {quints[0]['zero_share']:.1%} of places reach "
               f"essentially nothing. In the poorest fifth, "
               f"{quints[-1]['zero_share']:.1%} do.")},
        {"k": "H", "q": "Did rounding the published figures invent places that reach nothing?",
         "v": f"yes — {H['quantised_to_zero']} of them",
         "t": (f"Rounded to four decimals, {H['published_zero_at_4dp']} units looked "
               f"like they reached nothing. Only {H['true_zero']} truly do. The other "
               f"{H['quantised_to_zero']} — {round(H['quantised_pop']):,} people, "
               f"{H['quantised_pop_share']:.1%} of the region — were rounded there. "
               f"The data was re-saved at six decimals; "
               f"{zero_units_file - H['true_zero']} units are still rounded to zero "
               f"even so, and the map above uses that data.")},
        {"k": "I", "q": "Who captures what each layer adds?",
         "v": "the trains: eight-tenths of the gain to one-tenth of the region",
         "t": (f"Sort everyone by how much the rail layer improves their access: the "
               f"top tenth captures {inc['rail']['top_decile_share_of_gain']:.0%} of "
               f"everything it adds. For the bus and minibus system the same figure is "
               f"{inc['transit']['top_decile_share_of_gain']:.0%}. "
               f"{inc['rail']['dki_share_of_gain']:.0%} of the rail gain lands inside "
               f"DKI Jakarta, which holds {inc['rail']['dki_share_of_pop']:.0%} of the "
               f"people.")},
        {"k": "J", "q": "Does counting floors instead of footprints change it?",
         "v": "it gets starker, not different",
         "t": (f"Swapping building footprint for building volume — an average of "
               f"{J['mean_storeys']} storeys across the region — moves the spread from "
               f"{J['surface']['gini']} to {J['volume']['gini']}. The two rankings "
               f"agree at {J['rho_surface_volume']}, so nothing about who is badly off "
               f"changes; the gap between top and bottom simply widens.")},
        {"k": "K", "q": "Does the choice of denominator decide the answer?",
         "v": "it decides the level and leaves the spread alone",
         "t": (f"DKI Jakarta holds "
               f"{K['city_denominator_share_of_region']:.0%} of the region's job-dense "
               f"floorspace. Measure a Jakarta resident against the whole region and "
               f"the typical share reachable is "
               f"{K['dki_on_region_denominator']['median']:.1%}; measure the same "
               f"people, on the same trains, on the same timetable, against Jakarta "
               f"alone and it is {K['dki_on_city_denominator']['median']:.1%} — "
               f"{K['lift']} times larger on the average. Nothing was re-routed. "
               f"Meanwhile the spread barely moves: "
               f"{K['dki_on_region_denominator']['gini']} to "
               f"{K['dki_on_city_denominator']['gini']}, because a spread measure is "
               f"blind to scale by construction. So a headline SHARE is decided by its "
               f"denominator and a headline SPREAD is not — and the two are routinely "
               f"quoted as though the same caveat covered both.")},
    ]
    # How each result should read to someone skimming. "fail" is a check the case set
    # and did not meet; "warn" is a check that passed and whose answer is a warning
    # about how the result may be quoted; "ok" is a check that came out clean. A finding
    # about the world — poorer places reach less — is not a failure of the method and is
    # not marked as one.
    FLAG = {"A": "warn", "B": "ok", "C": "warn", "D": "warn", "E": "ok", "F": "fail",
            "G": "ok", "H": "fail", "I": "ok", "J": "ok", "K": "warn"}
    for c in checks:
        c["flag"] = FLAG[c["k"]]

    out = {
        "generated": rev["generated"],
        "vintage": rev["vintage"],
        # stats.json's window, not equity.json's: the latter is a bare [from, to] pair
        # and the page wants the departure date and the percentile with it.
        "window": st["window"],
        "date": eq["date"],
        "percentile": st["window"]["percentile"],
        "window_note": st["window"]["note"],
        "measure": eq["measure"],
        "cutoff_min": eq["cutoff_min"],
        "cutoffs": acc["cutoffs"],
        "licences": {
            "outlines": st["inputs"]["codab_adm4"]["licence"],
            "floorspace": st["inputs"]["ghs_nres_e2020_r10_c29"]["licence"],
            "population": st["inputs"]["ghs_pop_e2025_r10_c29"]["licence"],
            "hospitals": st["inputs"]["healthsites"]["licence"],
            "network": st["inputs"]["osm_clip"]["licence"],
        },
        "fig": fig,
        "checks": checks,
        "order": order,
        "units": units,
        "bands": bands,
        "band_tally": {
            "j60": tally("j60", len(JOB_LABELS)),
            "j45": tally("j45", len(JOB_LABELS)),
            "j30": tally("j30", len(JOB_LABELS)),
            "r60": tally("r60", len(RAIL_EDGES) + 1),
            "r45": tally("r45", len(RAIL_EDGES) + 1),
            "r30": tally("r30", len(RAIL_EDGES) + 1),
            "dd": tally("dd", len(DD_LABELS)),
        },
        "band_labels": {"jobs": JOB_LABELS, "rail": RAIL_LABELS, "dd": DD_LABELS},
        "geo": {
            "scale": SC,
            "tolerance_m": tol_m,
            "points_before": before,
            "points_after": after,
            "unit_fallbacks": fallbacks,
            "main_bbox": main_bbox,
            "isle_bbox": isle_bbox,
            "main_ids": main_ids,
            "isle_ids": isle_ids,
            "isle_centre": isle_centre,
            "rings": rings_by_id,
        },
        "rail": rail_lines,
        "mode_colour": net["modes"],
        "bus": {
            "url": "data/plain-bus.json",
            "lines": len(bus_lines),
            "points": bus_pts,
            "points_before": bus_before,
            "tolerance_m": BUS_TOL_M,
        },
        "chart": chart,
        "quintiles": quints,
        "kabupaten": art["kabupaten"],
    }

    OUT.write_text(json.dumps(out, separators=(",", ":"), ensure_ascii=False) + "\n")
    BUS.write_text(json.dumps({"scale": SC, "lines": bus_lines,
                               "modes": net["modes"]},
                              separators=(",", ":"), ensure_ascii=False) + "\n")

    t60 = out["band_tally"]["j60"]
    print(f"[plain] {len(order)} units, {len(main_ids)} on the mainland map, "
          f"{len(isle_ids)} in the island inset")
    print(f"[plain] geometry {before:,} -> {after:,} points ({after / before:.1%}) "
          f"at {tol_m:.0f} m, {len(fallbacks)} whole-unit fallback(s), 0 units dropped")
    print(f"[plain] view 1 bands (units/pop share): "
          + ", ".join(f"{b['units']}/{b['pop_share']:.0%}" for b in t60))
    print(f"[plain] view 2: {fig['units_gaining_rail']} units gain from rail at 60 min, "
          f"{fig['units_gaining_rail_30']} at 30 min")
    print(f"[plain] view 3: {fig['dd_units_file']} units poor AND cut off in the "
          f"published file; the review record counts {fig['dd_units_record']}")
    print(f"[plain] the file publishes {fig['zero_units_file']} zeros "
          f"({fig['zero_pop_file']:,} people); check H says {fig['zero_units_true']} "
          f"are true zeros ({fig['zero_pop_true']:,} people) — "
          f"{fig['zero_units_extra']} units still rounded down")
    print(f"[plain] rail inline: {len(rail_lines)} lines / {rail_pts} points; "
          f"bus lazy: {len(bus_lines)} lines / {bus_pts} points "
          f"(from {bus_before:,}) -> {BUS.stat().st_size / 1024:.0f} KB")
    print(f"[plain] {OUT.relative_to(CASE)}  {OUT.stat().st_size / 1024:.0f} KB "
          f"(build-time only)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
