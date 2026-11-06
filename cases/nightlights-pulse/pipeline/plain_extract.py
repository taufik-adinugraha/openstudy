#!/usr/bin/env python3
"""Everything the plain-language page needs, in one build-time record.

WHY THIS EXTRACT EXISTS AT ALL, AND WHY IT ASKS A DIFFERENT QUESTION
--------------------------------------------------------------------
This case was built to nowcast GDP from night lights, and that failed: out of sample
the lights model's average error was larger than a rival that simply repeated last
year's growth (`stats.json` oos.annual), and 99.5% of the published figure was the
regression's constant (`article.json` nowcast.constantShare). Lights standing in for
GDP did not work.

The obvious rescue — lights standing in for *electricity access* — is worse, and this
extract deliberately does not support it. There is no electrification, PLN or
household-survey benchmark anywhere in this case; the only external series are BPS
PDRB and the lights themselves. And the case's own pre-registered test settles the
mechanism: `replication.json` testA was written to decide whether the strong rural fit
came from the product or from electrification, by checking whether the fit was already
high in the years Gibson et al. (2021) reported. It was — rural fit is 0.825 in 2015
and 0.783 in 2016 against their 0.01 — and it barely moves across the record
(0.768 in 2012 to 0.833 in 2025). The explanation is the DATA PRODUCT, not a decade of
electrification. So nothing here is labelled as access to power.

What the instrument measures without standing in for anything is upward radiance at
night. That is light pollution itself. So this extract emits the light-pollution view:
brightness per unit area, its trend inside a single sensor era, and where the light
comes from something nobody asked for.

WHAT IT EMITS
-------------
web/src/data/plain.json (inlined at build)
  rings         514 regency outlines, re-simplified for a page-width map of all Indonesia
  regencies     one row each: brightness per grid cell, its trend in percent per year,
                the Ramadan swing, the gas-flare share, how many months were well
                observed, and the pre-computed colour bucket for each of the three views
  java          Java's share of the country's light against its share of the grid, and the same
                on the real land base ("land": the outlines' own areas, light = mean radiance x land)
  national      the 103-month national series, raw and corrected, for the "why the raw
                total is unusable" chart
  change, bright, ramadan, flares, weak, nowcast, replication, breaks
                the headline aggregates and the bucket edges the legends read back

web/public/data/plain-series.json (fetched only when a reader picks a regency)
  the full 103-month brightness trend per regency, for the card's sparkline

DERIVED HERE, NEVER IN THE TEMPLATE
-----------------------------------
Brightness per grid cell is `index.json` tr divided by the regency's peak observed cell
count. tr is the deseasonalised trend of light that has already been divided by monthly
coverage and had gas-flare light removed (`models.py` deseasonalize: Y = log(deflared /
cov)), so this quantity is coverage-corrected and flare-corrected, and it comes out in
the same units as the ledger's own mean radiance — Kota Jakarta Pusat lands at 62.4
against the ledger's 62.7 median, which is the check that the derivation is right.

The trend is an ordinary least-squares slope of log(tr) over all 103 months, in log
units per year. Every figure this extract labels "percent per year" is that slope
converted, (e^slope - 1) x 100: a slope of a logarithm is not a percentage, and for a
fast-growing regency the two are far apart (0.407 a year is 50%, not 41%). Until
6 November 2026 the slope times 100 was written out as the percentage. The national
slope itself is kept as change.national_log, for the doubling time (ln 2 / slope).
Because a regency's area is constant, the slope of its total light is the slope of its
light per unit area, so one number serves both. Refitting on the observed-only series
instead of the gap-filled trend gives slopes correlated 0.860 across 507 regencies,
which is why the gap filling is not what produces the result.

WHAT IS LEFT OUT, AND WHY
-------------------------
  * Any electrification, connection or access figure. There is none in this case.
  * A long trend across the 2018 sensor change. `replication.json` sensorSplit is 2018:
    annual products are VNP46A4 to 2017 and VJ146A4 after. The monthly ledger starts
    2018-01, so the 103-month trend sits wholly inside one sensor era. testA's annual
    series does cross the boundary and is only used here for the fit levels, never for a
    rate of change.
  * The raw monthly sum as anything a reader should read. It correlates 0.734 with how
    much of the country was cloud-free that month, against 0.101 after correction, so
    the raw line is mostly a weather record. It is emitted only to be shown as the
    negative example. Coverage itself barely moves across the record (about a quarter of
    the grid in both the first and the last twelve months), so the brightening is not
    the satellite gradually seeing more.
  * Ground sky brightness. Nothing in this case measures what a person looking up would
    see; radiance at the satellite is not that, and the page says so.
  * The band limitation. Nothing in this case's records, pipeline or spec addresses the
    day-night band's spectral response, so no number here can be corrected for it. It is
    stated on the page as an instrument fact from outside the case, not as a finding.

INPUTS
------
All pure-stdlib JSON. `data/plain_sidecar.json` carries the two per-regency columns the
case's own web exports omit — the shrunk Ramadan coefficient and the 2025 gas-flare
share — and is produced by `pipeline/plain_sidecar.py` on a machine with the case venv,
because those columns live only in parquet.

    python3 cases/nightlights-pulse/pipeline/plain_extract.py [tolerance_m]
"""

from __future__ import annotations

import json
import math
import pathlib
import sys

from regions import is_city

CASE = pathlib.Path(__file__).resolve().parent.parent
PUB = CASE / "web/public/data"
SRC = CASE / "web/src/data"
DATA = CASE / "data"
OUT = SRC / "plain.json"
SERIES = PUB / "plain-series.json"

TOL_M = 3000.0            # ~0.6 px at the width this map is drawn
MIN_RING_M = 5000.0       # a ring smaller than one pixel across in both axes
MIN_MARK_M = 6000.0       # below this a whole unit is drawn as a minimum-size square
DEC = 3                   # ~110 m at the equator; the map is 46 degrees wide
M_PER_DEG_LAT = 110_574.0
M_PER_DEG_LON = 111_320.0

JAVA_PROVINCES = {"31", "32", "33", "34", "35", "36"}   # as export_web.py defines Java
COV_OK = 0.3              # models.py C_LOW: below this a month is flagged low-confidence
WELL_OBSERVED = 24        # two years' worth of usable months before a trend is "firm"

# Bucket edges. Held here rather than in the page so the legend and the map read the
# same numbers, and so no arithmetic happens in the template.
BRIGHT_BREAKS = [0.05, 0.25, 1.0, 5.0, 20.0]      # nW/cm²/sr per grid cell
CHANGE_BREAKS = [-2.0, 2.0, 6.0, 10.0, 15.0]      # percent per year
FLARE_BREAKS = [0.0, 0.05, 0.15, 0.35, 0.60]      # share of the regency's light


def bucket(v: float, breaks: list[float]) -> int:
    k = 0
    while k < len(breaks) and v > breaks[k]:
        k += 1
    return k


def sig(v: float | None, nd: int = 3) -> float | None:
    if v is None or not math.isfinite(v):
        return None
    return float(f"{v:.{nd}g}")


def slope_per_year(logs: list[float]) -> float:
    """OLS slope of a monthly log series, in log units per year."""
    n = len(logs)
    mx = (n - 1) / 2.0
    my = sum(logs) / n
    sxx = sum((i - mx) ** 2 for i in range(n))
    sxy = sum((i - mx) * (y - my) for i, y in enumerate(logs))
    return (sxy / sxx) * 12.0 if sxx else 0.0


def pct_per_year(log_slope: float) -> float:
    """A slope of the natural logarithm per year, as a true percentage per year."""
    return math.expm1(log_slope) * 100.0


def quantile(sorted_vals: list[float], p: float) -> float:
    if not sorted_vals:
        return 0.0
    return sorted_vals[min(len(sorted_vals) - 1, int(p * (len(sorted_vals) - 1)))]


def pearson(a: list[float], b: list[float]) -> float:
    n = len(a)
    ma, mb = sum(a) / n, sum(b) / n
    num = sum((x - ma) * (y - mb) for x, y in zip(a, b))
    den = math.sqrt(sum((x - ma) ** 2 for x in a) * sum((y - mb) ** 2 for y in b))
    return num / den if den else 0.0


# ---------------------------------------------------------------------- simplification
def simplify(ring, tol_x: float, tol_y: float):
    """Douglas-Peucker, iterative, with the two axes scaled so one tolerance means one
    distance regardless of latitude."""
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
            cx, cy = pts[k]
            if den == 0.0:
                d = (cx - ax) ** 2 + (cy - ay) ** 2
            else:
                t = ((cx - ax) * dx + (cy - ay) * dy) / den
                t = 0.0 if t < 0.0 else 1.0 if t > 1.0 else t
                d = (cx - ax - t * dx) ** 2 + (cy - ay - t * dy) ** 2
            if d > worst:
                worst, wi = d, k
        if worst > 1.0:
            keep[wi] = True
            stack.append((i, wi))
            stack.append((wi, j))
    out = [ring[k] for k, f in enumerate(keep) if f]
    return out if len(out) >= 4 else []


def quantise(pts, dec: int):
    q = [[round(p[0], dec), round(p[1], dec)] for p in pts]
    out = [p for i, p in enumerate(q) if i == 0 or p != q[i - 1]]
    return out if len(out) >= 4 else []


def rings_of(feature) -> list:
    g = feature["geometry"]
    polys = [g["coordinates"]] if g["type"] == "Polygon" else g["coordinates"]
    return [r for p in polys for r in p if len(r) >= 4]


R_AUTHALIC_KM = 6371.0072        # the sphere with the Earth's surface area, for equal-area sums
CELL_DEG = 15 / 3600              # one VIIRS Black Marble grid cell, 15 arc-seconds


def ring_km2(ring) -> float:
    """Signed area of a lon/lat ring in km², equal-area (Lambert cylindrical on the authalic sphere: x = R lon, y = R sin lat)."""
    s = 0.0
    for (x0, y0), (x1, y1) in zip(ring, ring[1:] + ring[:1]):
        s += (math.radians(x0) * math.sin(math.radians(y1)) - math.radians(x1) * math.sin(math.radians(y0)))
    return s * R_AUTHALIC_KM ** 2 / 2


def land_km2(feature) -> float:
    """A regency's land in km²: its outline's outer rings less their holes."""
    g = feature["geometry"]
    polys = [g["coordinates"]] if g["type"] == "Polygon" else g["coordinates"]
    return sum(abs(ring_km2(p[0])) - sum(abs(ring_km2(h)) for h in p[1:]) for p in polys)


def mean_lat(feature) -> float:
    g = feature["geometry"]
    pts = [c for p in ([g["coordinates"]] if g["type"] == "Polygon" else g["coordinates"]) for c in p[0]]
    return sum(c[1] for c in pts) / len(pts)


def main() -> int:
    tol_m = float(sys.argv[1]) if len(sys.argv) > 1 else TOL_M

    geo = json.loads((PUB / "regencies.geojson").read_text())
    led = json.loads((PUB / "ledger.json").read_text())
    idx = json.loads((PUB / "index.json").read_text())
    cal = json.loads((PUB / "calibration.json").read_text())
    summary = json.loads((SRC / "summary.json").read_text())
    rep = json.loads((SRC / "replication.json").read_text())
    stats = json.loads((DATA / "stats.json").read_text())
    side = json.loads((DATA / "plain_sidecar.json").read_text())

    months = idx["months"]
    if led["months"] != months:
        raise SystemExit("[plain] ledger and index months disagree")
    sidereg = side["regions"]

    # ── per-regency measures ──────────────────────────────────────────────────
    # area comes from the sidecar's n_px_peak (the fractional cell count the zonal
    # stage actually used); the ledger's integer n_px is the fallback so this script
    # still runs if the sidecar is ever missing a region.
    rows = {}
    for rid, r in led["regions"].items():
        s = r["series"]
        npx = [s[m][2] for m in months if m in s]
        peak = max(npx) if npx else 0
        area = (sidereg.get(rid, {}).get("npk") or peak) or 0
        obs = sum(1 for m in months if m in s and peak and s[m][2] / peak >= COV_OK)
        tr = idx["regions"].get(rid, {}).get("tr") or []
        if not area or not tr or any(v is None or v <= 0 for v in tr):
            raise SystemExit(f"[plain] {r['name']} has no usable trend series")
        logs = [math.log(v) for v in tr]
        slope = slope_per_year(logs)
        rows[rid] = {
            "id": rid,
            "name": r["name"],
            "bps": r["bps"],
            "kota": is_city(r["bps"]),               # by BPS's code, not by a name beginning with "Kota" (regions.py)
            "java": r["bps"][:2] in JAVA_PROVINCES,
            "area": area,
            "tr_last": tr[-1],
            "bright": tr[-1] / area,
            "slope": slope,                          # log units per year: what is fitted
            "change": pct_per_year(slope),           # percent per year: what is published
            "total": s.get(months[-1], [0.0])[0],
            "ram": sidereg.get(rid, {}).get("ram"),
            "flare": sidereg.get(rid, {}).get("flare") or 0.0,
            "sites": sidereg.get(rid, {}).get("sites") or 0,
            "obs": obs,
            "trend_series": tr,
        }

    # ── geometry ──────────────────────────────────────────────────────────────
    xs, ys = [], []
    for f in geo["features"]:
        for ring in rings_of(f):
            for x, y in ring:
                xs.append(x)
                ys.append(y)
    bbox = [min(xs), min(ys), max(xs), max(ys)]
    tol_y = tol_m / M_PER_DEG_LAT

    rings_by_id: dict[str, list] = {}
    marked: list[str] = []
    before = after = rings_in = rings_out = 0
    for f in geo["features"]:
        rid = f["properties"]["id"]
        raw = rings_of(f)
        rings_in += len(raw)
        before += sum(len(r) for r in raw)
        out = []
        for r in raw:
            lat_mid = sum(p[1] for p in r) / len(r)
            tol_x = tol_m / max(1.0, M_PER_DEG_LON * math.cos(math.radians(lat_mid)))
            # Indonesia's outline is mostly islands: 8,518 rings for 514 regencies, and
            # thousands of them are sandbars narrower than one pixel at this width. A
            # ring smaller than MIN_RING_M across in both directions cannot draw a
            # visible mark, so it is dropped before simplification rather than carried
            # as four points that render as nothing.
            rx = (max(p[0] for p in r) - min(p[0] for p in r)) * M_PER_DEG_LON \
                * math.cos(math.radians(lat_mid))
            ry = (max(p[1] for p in r) - min(p[1] for p in r)) * M_PER_DEG_LAT
            if rx < MIN_RING_M and ry < MIN_RING_M:
                continue
            q = quantise(simplify(r, tol_x, tol_y), DEC)
            if q:
                out.append(q)
        # An island regency can be smaller than the tolerance in every one of its rings.
        # Kepulauan Seribu and Kepulauan Anambas are both in that position, and Anambas
        # is one of the regencies this page names, so a unit left with nothing falls back
        # to its largest raw ring at finer precision. Scoped to the WHOLE regency, not to
        # each ring: applied per ring it would keep full detail for every sandbar too.
        if not out and raw:
            q = quantise(max(raw, key=len), DEC + 2)
            if q:
                out.append(q)
        if not out:
            raise SystemExit(f"[plain] {rows[rid]['name']} collapsed to nothing "
                             f"at {tol_m:.0f} m — lower the tolerance")
        # Surviving is not the same as being visible. Kepulauan Seribu's largest island
        # is about 200 m across, which at 5 km per pixel draws nothing and cannot be
        # clicked — a regency that has silently vanished while passing every count. Any
        # unit smaller than one pixel in both axes is drawn as a minimum-size square on
        # its own centroid instead, flagged so the page can say the mark is a stand-in
        # for an outline too small to draw rather than the shape of anything.
        ex = max(p[0] for r in out for p in r) - min(p[0] for r in out for p in r)
        ey = max(p[1] for r in out for p in r) - min(p[1] for r in out for p in r)
        lat_mid = sum(p[1] for r in out for p in r) / sum(len(r) for r in out)
        deg_x = MIN_MARK_M / max(1.0, M_PER_DEG_LON * math.cos(math.radians(lat_mid)))
        deg_y = MIN_MARK_M / M_PER_DEG_LAT
        if ex < deg_x and ey < deg_y:
            cx = sum(p[0] for r in out for p in r) / sum(len(r) for r in out)
            cy = lat_mid
            hx, hy = deg_x / 2, deg_y / 2
            out = [[[round(cx - hx, DEC + 2), round(cy - hy, DEC + 2)],
                    [round(cx + hx, DEC + 2), round(cy - hy, DEC + 2)],
                    [round(cx + hx, DEC + 2), round(cy + hy, DEC + 2)],
                    [round(cx - hx, DEC + 2), round(cy + hy, DEC + 2)],
                    [round(cx - hx, DEC + 2), round(cy - hy, DEC + 2)]]]
            marked.append(rows[rid]["name"])
        rings_by_id[rid] = out
        rings_out += len(out)
        after += sum(len(r) for r in out)

    missing = set(rows) - set(rings_by_id)
    if missing:
        raise SystemExit(f"[plain] {len(missing)} regencies have no outline")

    # ── aggregates ────────────────────────────────────────────────────────────
    R = list(rows.values())
    tot_light = sum(r["tr_last"] for r in R)
    tot_area = sum(r["area"] for r in R)
    java = [r for r in R if r["java"]]
    java_light = sum(r["tr_last"] for r in java) / tot_light
    java_area = sum(r["area"] for r in java) / tot_area
    # the same on the real land base: the grid shares count only each regency's peak observed cells, which favours
    # less-cloudy Java. Land is each outline's own area (equal-area); light is the regency's mean radiance per cell
    # (bright, the same latest window as tr_last), per km² of one cell at its latitude, times that land
    by_id = {f["properties"]["id"]: f for f in geo["features"]}
    km2 = {r["id"]: land_km2(by_id[r["id"]]) for r in R}
    cell_km2 = lambda f: (CELL_DEG * math.pi / 180 * R_AUTHALIC_KM) ** 2 * math.cos(math.radians(mean_lat(f)))
    light_land = {r["id"]: r["bright"] / cell_km2(by_id[r["id"]]) * km2[r["id"]] for r in R}
    land_tot, land_java = sum(km2.values()), sum(km2[r["id"]] for r in java)
    java_land = land_java / land_tot
    java_light_land = sum(light_land[r["id"]] for r in java) / sum(light_land.values())

    brights = sorted(r["bright"] for r in R)
    changes = sorted(r["change"] for r in R)
    rams = [r["ram"] for r in R if r["ram"] is not None]

    by_bright = sorted(R, key=lambda r: -r["bright"])
    by_total = sorted(R, key=lambda r: -r["total"])
    top_bright_names = [r["name"] for r in by_bright[:10]]
    top_total_names = [r["name"] for r in by_total[:10]]
    jak = [r for r in by_bright[:10] if r["name"].startswith("Kota Jakarta")]

    nat = idx["national"]
    nat_logs = [math.log(d["tr"]) for d in nat]
    nat_slope = slope_per_year(nat_logs)             # log units per year
    nat_change = pct_per_year(nat_slope)             # percent per year

    # Is the national brightening just the satellite seeing more of the country?
    # Correlate coverage against the raw monthly total and against the corrected one,
    # and check whether coverage itself trends. All three are computed, not asserted,
    # because this is the objection that would sink the whole page if it held.
    cov = [d["cov"] for d in nat]
    lraw = [math.log(max(d["raw"], 1.0)) for d in nat]
    corr_raw = pearson(cov, lraw)
    corr_corrected = pearson(cov, nat_logs)
    n_cov = len(cov)
    mxc = (n_cov - 1) / 2.0
    myc = sum(cov) / n_cov
    sxxc = sum((i - mxc) ** 2 for i in range(n_cov))
    cov_trend = (sum((i - mxc) * (v - myc) for i, v in enumerate(cov)) / sxxc) * 12.0 * 100.0
    cov_first = sum(cov[:12]) / 12.0
    cov_last = sum(cov[-12:]) / 12.0

    # Does the trend survive dropping every gap-filled month? Refit each regency on its
    # observed-only seasonally-adjusted series and correlate the two sets of slopes.
    obs_slopes, filled_slopes = [], []
    for rid, r in rows.items():
        sa = idx["regions"][rid]["sa"]
        pts = [(i, v) for i, v in enumerate(sa) if v is not None and v > 0]
        if len(pts) < WELL_OBSERVED:
            continue
        n = len(pts)
        mx = sum(i for i, _ in pts) / n
        my = sum(math.log(v) for _, v in pts) / n
        sxx = sum((i - mx) ** 2 for i, _ in pts)
        sxy = sum((i - mx) * (math.log(v) - my) for i, v in pts)
        if not sxx:
            continue
        obs_slopes.append((sxy / sxx) * 12.0)        # both sides in log units per year
        filled_slopes.append(r["slope"])
    obs_corr = pearson(filled_slopes, obs_slopes)

    for r in R:
        r["b1"] = bucket(r["bright"], BRIGHT_BREAKS)
        r["b2"] = bucket(r["change"], CHANGE_BREAKS)
        r["b3"] = 0 if r["flare"] <= 0 else bucket(r["flare"], FLARE_BREAKS)

    fl = stats["flares"]
    ds = stats["deseason"]
    oos = stats["oos"]["annual"]
    wk = stats["weak_fit"]
    ta = rep["testA"]
    rural = {int(d["year"]): d["kabupaten"]["r2"] for d in ta}

    out_rec = {
        "vintage": stats["latest_month"],
        "generated": stats["generated"],
        "firstMonth": months[0],
        "latestMonth": months[-1],
        "monthCount": len(months),
        "product": "VJ146A3",
        "sensorSplit": rep["sensorSplit"],
        "n_regencies": len(R),
        "n_kota": sum(1 for r in R if r["kota"]),
        "unit": "nW/cm²/sr",

        "tolerance_m": tol_m,
        "bbox": [round(v, DEC) for v in bbox],
        "n_marked": len(marked),
        "marked": sorted(marked),
        "rings_before": rings_in,
        "rings_after": rings_out,
        "points_before": before,
        "points_after": after,

        "java": {
            "n": len(java),
            "light_share": sig(java_light, 3),
            "grid_share": sig(java_area, 3),
            "ratio": sig(java_light / java_area, 3),
            # what the technical dashboard quotes, and why this page's figure differs
            "published_light_share": summary["javaShareSOL"],
            "published_land_share": summary["javaLandShare"],
            # on the real land base (2026-11-06)
            "land": {
                "share": sig(java_land, 4),
                "light_share": sig(java_light_land, 4),
                "ratio": sig(java_light_land / java_land, 3),
                "java_km2": round(land_java),
                "indonesia_km2": round(land_tot),
                "method": "Land: the 514 regency outlines' own areas, equal-area (Lambert cylindrical on the authalic "
                          "sphere). Light: each regency's mean radiance per grid cell (bright: tr_last over its peak "
                          "observed cells, the latest month of the trend) per km² of a 15-arc-second cell at its "
                          "latitude, times its land; Java's share of the sum. The grid shares above count only the "
                          "peak observed cells, which favours less-cloudy Java.",
            },
        },

        "bright": {
            "p10": sig(quantile(brights, 0.10)),
            "median": sig(quantile(brights, 0.50)),
            "p90": sig(quantile(brights, 0.90)),
            "max": sig(brights[-1]),
            "min": sig(brights[0]),
            "n_below_first_break": sum(1 for v in brights if v <= BRIGHT_BREAKS[0]),
            "n_over_last_break": sum(1 for v in brights if v > BRIGHT_BREAKS[-1]),
            # "nW/cm²/sr per grid cell" means nothing to a reader, so the page speaks in
            # multiples of the middle regency and these are computed here, not there.
            "max_vs_median": sig(brights[-1] / quantile(brights, 0.50), 3),
            "max_vs_min": sig(brights[-1] / brights[0], 3),
            "p90_vs_p10": sig(quantile(brights, 0.90) / quantile(brights, 0.10), 3),
            "top": [{"name": r["name"], "v": sig(r["bright"])} for r in by_bright[:6]],
            "top_total": [{"name": r["name"], "v": round(r["total"])} for r in by_total[:6]],
            "n_names_shared": len(set(top_bright_names) & set(top_total_names)),
            "n_names_changed": 10 - len(set(top_bright_names) & set(top_total_names)),
            "n_jakarta_in_top": len(jak),
            "shared_names": sorted(set(top_bright_names) & set(top_total_names)),
        },

        "change": {
            "national_pct": sig(nat_change),
            "rate_unit": "percent",                  # national_pct and every rate below are true percentages per year
            "national_log": sig(nat_slope, 4),       # the slope of the logarithm, per year (doubling time: ln 2 / this)
            "national_first": round(nat[0]["tr"]),
            "national_last": round(nat[-1]["tr"]),
            "national_ratio": sig(nat[-1]["tr"] / nat[0]["tr"]),
            "median_pct": sig(quantile(changes, 0.50)),
            "p10_pct": sig(quantile(changes, 0.10)),
            "p90_pct": sig(quantile(changes, 0.90)),
            "n_up": sum(1 for v in changes if v > 0),
            "n_down": sum(1 for v in changes if v <= 0),
            "share_up": sig(sum(1 for v in changes if v > 0) / len(changes), 3),
            "n_fast": sum(1 for v in changes if v > CHANGE_BREAKS[-1]),
            "n_dimming": sum(1 for v in changes if v < CHANGE_BREAKS[0]),
            "fastest": [{"name": r["name"], "v": sig(r["change"]), "obs": r["obs"]}
                        for r in sorted(R, key=lambda r: -r["change"])[:6]],
            "dimmest": [{"name": r["name"], "v": sig(r["change"]), "obs": r["obs"]}
                        for r in sorted(R, key=lambda r: r["change"])[:6]],
            # how much of the trend survives if the gap-filled months are dropped
            "observed_only_corr": sig(obs_corr, 3),
            "observed_only_n": len(obs_slopes),
            "n_low_confidence": sum(1 for r in R if r["obs"] < WELL_OBSERVED),
            "well_observed_months": WELL_OBSERVED,
            "coverage_corr_raw": sig(corr_raw, 3),
            "coverage_corr_corrected": sig(corr_corrected, 3),
            # percentage points per year, and the first and last twelve months, so a
            # reader can check the brightening is not the satellite simply seeing more
            "coverage_trend_pp": sig(cov_trend, 2),
            "coverage_first_year": sig(cov_first, 3),
            "coverage_last_year": sig(cov_last, 3),
        },

        "ramadan": {
            "national_pct": sig((math.exp(ds["ramadan_beta_national"]) - 1) * 100.0, 2),
            "p10_pct": sig((math.exp(ds["ramadan_beta_regency_quantiles"]["0.1"]) - 1) * 100.0),
            "p90_pct": sig((math.exp(ds["ramadan_beta_regency_quantiles"]["0.9"]) - 1) * 100.0),
            "n_darker": sum(1 for v in rams if v < 0),
            "n_brighter": sum(1 for v in rams if v > 0),
            "n_big": sum(1 for v in rams if abs(v) >= 0.10),
            "big_pct": 10,
            "n": len(rams),
        },

        "flares": {
            "source": fl["source"],
            "doi": fl["doi"],
            "buffer_km": fl["buffer_km"],
            "n_sites": fl["n_sites"],
            "national_share": fl["national_share"],
            "n_flagged": fl["n_regencies_flagged"],
            "n_any": sum(1 for r in R if r["flare"] > 0),
            "year": side["flare_year"],
            "top": [{"name": r["name"], "v": sig(r["flare"], 3), "sites": r["sites"],
                     "bright": sig(r["bright"])}
                    for r in sorted(R, key=lambda r: -r["flare"])[:6]],
        },

        "weak": {
            "year": wk["year"],
            "n_over": wk["n_over_2sigma"],
            "n_low_coverage_tagged": sum(1 for d in wk["list"]
                                         if "low annual coverage" in d.get("tags", [])),
            "examples": [{"name": d["name"], "tags": d["tags"]} for d in wk["list"][:4]],
            "regency_months_no_data": sig(ds["regency_months_no_data"], 3),
            "national_low_coverage_months": ds["national_low_coverage_months"],
        },

        "nowcast": {
            "oos_year": oos["year"],
            "mae_lights": oos["mae_lights"],
            "mae_naive": oos["mae_naive"],
            "pct_worse": sig((oos["mae_lights"] / oos["mae_naive"] - 1) * 100.0, 3),
            "regency_win_rate": oos["regency_win_rate"],
            "gate": cal["gates"]["G-A2"]["pass"],
        },

        "replication": {
            "gibson_rural_r2": rep["gibson"]["kabupaten"]["r2"],
            "gibson_years": rep["gibson"]["years"],
            "gibson_source": rep["gibson"]["source"],
            "rural_2015": rural[2015],
            "rural_2016": rural[2016],
            "rural_first": rural[min(rural)],
            "rural_last": rural[max(rural)],
            "first_year": min(rural),
            "last_year": max(rural),
        },

        "breaks": {
            "bright": BRIGHT_BREAKS,
            "change": CHANGE_BREAKS,
            "flare": FLARE_BREAKS,
        },

        "national": [{"m": d["m"], "raw": sig(d["raw"]), "tr": sig(d["tr"]),
                      "cov": d["cov"]} for d in nat],

        "rings": rings_by_id,
        "regencies": [{
            "id": r["id"], "name": r["name"], "bps": r["bps"],
            "kota": r["kota"], "java": r["java"],
            "bright": sig(r["bright"]), "total": round(r["total"]),
            "change": sig(r["change"]),
            "ram": None if r["ram"] is None else sig((math.exp(r["ram"]) - 1) * 100.0),
            "flare": sig(r["flare"], 3), "sites": r["sites"],
            "obs": r["obs"], "low": r["obs"] < WELL_OBSERVED,
            "b1": r["b1"], "b2": r["b2"], "b3": r["b3"],
        } for r in sorted(R, key=lambda r: r["name"])],

        "series_url": "data/plain-series.json",
    }
    # constant_share belongs to the failed nowcast and is read straight from the
    # technical record rather than recomputed, so the two pages cannot disagree.
    art = json.loads((SRC / "article.json").read_text())
    out_rec["nowcast"]["constant_share"] = art["nowcast"]["constantShare"]
    out_rec["nowcast"]["band_vs_contribution"] = art["nowcast"]["bandVsContribution"]

    OUT.write_text(json.dumps(out_rec, indent=1, ensure_ascii=False) + "\n")   # indent 1, as committed: a re-run then diffs only what changed
    SERIES.write_text(json.dumps(
        {"months": months,
         "bright": {r["id"]: [sig(v / r["area"], 3) for v in r["trend_series"]] for r in R}},
        separators=(",", ":")) + "\n")

    b = out_rec["bright"]
    c = out_rec["change"]
    print(f"[plain] {len(R)} regencies, {len(months)} months "
          f"({months[0]}..{months[-1]}), one sensor era (split {rep['sensorSplit']})")
    print(f"[plain] geometry {before:,} -> {after:,} points ({after / before:.1%}), "
          f"{rings_in:,} -> {rings_out:,} rings at {tol_m:.0f} m")
    print(f"[plain] {len(marked)} unit(s) too small to draw, shown as a minimum-size "
          f"mark: {', '.join(sorted(marked)) or 'none'}")
    print(f"[plain] brightness per cell {b['min']} .. {b['max']} {out_rec['unit']}; "
          f"median {b['median']}; {b['n_below_first_break']} at or below "
          f"{BRIGHT_BREAKS[0]}")
    print(f"[plain] Java {out_rec['java']['light_share']:.1%} of the light on "
          f"{out_rec['java']['grid_share']:.1%} of the grid = "
          f"{out_rec['java']['ratio']:.1f}x (dashboard quotes "
          f"{out_rec['java']['published_light_share']:.1%} from one raw month)")
    print(f"[plain] on the real land base: Java {out_rec['java']['land']['light_share']:.1%} of the light on "
          f"{out_rec['java']['land']['share']:.1%} of the land = {out_rec['java']['land']['ratio']:.1f}x")
    print(f"[plain] change median {c['median_pct']:+.2f}%/yr, {c['n_up']} of {len(R)} "
          f"brightening, national {c['national_pct']:+.2f}%/yr "
          f"({c['national_ratio']:.2f}x over the record)")
    print(f"[plain] top-ten by brightness vs by total: {b['n_names_changed']} of 10 "
          f"names change; {b['n_jakarta_in_top']} Jakarta districts in the brightness top ten")
    print(f"[plain] flares {out_rec['flares']['n_any']} regencies lit by "
          f"{out_rec['flares']['n_sites']} sites, {out_rec['flares']['national_share']:.1%} "
          f"of national light")
    print(f"[plain] {OUT.relative_to(CASE)}  {OUT.stat().st_size / 1024:.0f} KB (inlined)")
    print(f"[plain] {SERIES.relative_to(CASE)}  {SERIES.stat().st_size / 1024:.0f} KB (lazy)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
