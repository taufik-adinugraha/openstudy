"""The air-quality main page's data ("Your air app says the air is fine. Who measured it?"), from the records of spec
revamp-2026-10.md (frozen in 435d46a). Presentation only: nothing here decides a check.

Reads, each only if it is there:
  - the monitor inventory the research saved from OpenAQ on 26 October 2026
    (data/research-2026-10-27/measurement/openaq/locations_bbox.json). It is the spec's record of who measures, and it
    is not refreshed;
  - geoBoundaries' Indonesian boundaries (gbHumanitarian, from OCHA's COD-AB, 2019; CC BY 3.0 IGO), saved in
    data/boundaries/: regencies (ADM2) for the maps' outlines, districts (ADM3, kecamatan) only to place each district's
    centre and measure how far it is from each monitor. District shapes are not written for the page;
  - the case's earlier checks: web/src/data/summary.json (G-E1 to G-E6 and the forecast's errors by horizon) and
    article.json (the fairer baseline the review added);
  - Air across ASEAN's checks and summary (cases/air-asean/web/src/data/), which fold into this page's chapter 8;
  - the revamp's records, written by the case's check code: data/revamp/checks/A-*.json, data/revamp/measures/M-*.json
    and data/revamp/series/*.csv (described in series/README.md). A record that is absent, or whose fields cannot be
    read, is left out, and the page leaves out its chart, or shows its check as waiting for data;
  - the honest explanations the spec registered before any check ran ("Honest explanations, written now").

Writes web/src/data/revamp/:
    monitors.json  the opening picture: each monitor that ever reported openly, its spans, kind and place; the map
    finder.json    each district's centre, its nearest monitor reporting on 26 October 2026 and its nearest
                   reference-grade monitor, with the distances
    checks.json    the new checks A-1 to A-4, the earlier gates G-E1 to G-E6, Air across ASEAN's checks
    series.json    chart series from the records
    meta.json      the data window and the honest explanations the page shows first

Rules, fixed before this file was written:
  - no record's notes, inputs, code paths or run history reach page data; a record is passed on as numbers and short
    labels only;
  - the apps' data are never read; BMKG is never read as data;
  - a location registered under a person's name is shown by its provider and district, not its name.

    python3 pipeline/revamp_export.py
"""
from __future__ import annotations

import csv
import datetime as dt
import json
import math
import re
from pathlib import Path

CASE = Path(__file__).resolve().parents[1]
REPO = CASE.parents[1]
WEB = CASE / "web" / "src" / "data"
OUT = WEB / "revamp"
REV = CASE / "data" / "revamp"
CHECKS, MEASURES, SERIES = REV / "checks", REV / "measures", REV / "series"
SPEC = CASE / "spec" / "revamp-2026-10.md"
STORY = REPO / "docs" / "air-quality" / "story.md"
INVENTORY = CASE / "data" / "research-2026-10-27" / "measurement" / "openaq" / "locations_bbox.json"
BOUNDS = CASE / "data" / "boundaries"
ADM2 = BOUNDS / "geoBoundaries-IDN-ADM2_simplified.geojson"
ADM3 = BOUNDS / "geoBoundaries-IDN-ADM3_simplified.geojson"
ADM_META = BOUNDS / "api_gbHum_IDN_ADM3.json"
ASEAN = REPO / "cases" / "air-asean" / "web" / "src" / "data"
# the research's note: this location is registered under a person's name, which must not reach a page
PERSONAL_NAMES = {1776543}
# OpenAQ's status rule as the research applied it: reporting if the last reading is within 14 days of the inventory
REPORTING_DAYS = 14
# Jabodetabek: the regencies and cities of the metropolitan area, as geoBoundaries names them
JABODETABEK = {"Kota Jakarta Pusat", "Kota Jakarta Utara", "Kota Jakarta Barat", "Kota Jakarta Selatan",
               "Kota Jakarta Timur", "Kepulauan Seribu", "Kota Bogor", "Bogor", "Kota Depok", "Kota Tangerang",
               "Kota Tangerang Selatan", "Tangerang", "Kota Bekasi", "Bekasi"}
JAKARTA = {"Kota Jakarta Pusat", "Kota Jakarta Utara", "Kota Jakarta Barat", "Kota Jakarta Selatan", "Kota Jakarta Timur"}
OFFSHORE = {"Kepulauan Seribu"}                           # off the opening map's frame; no monitor ever reported there
# lakes, reservoirs and forest blocks carry a unit of their own in the boundaries but are not districts anyone lives in
NOT_A_DISTRICT = re.compile(r"^(Danau|Waduk|Wadung|Hutan)\b")
NEAR_KM = 5                                               # the spec's M-2 distance, used here only to describe the finder
SKIPPED: list[str] = []


# ── reading ──────────────────────────────────────────────────────────────────────────────────────────────────────
def rd(p: Path, empty=None):
    try:
        return json.loads(p.read_text())
    except (OSError, ValueError):
        return empty


def rows(p: Path) -> list[dict]:
    with open(p, newline="", encoding="utf-8") as f:
        return [{(k or "").strip().lower(): (v or "").strip() for k, v in r.items()} for r in csv.DictReader(f)]


def num(x):
    if isinstance(x, bool):
        return None
    try:
        v = float(str(x).replace(",", ""))
    except (TypeError, ValueError):
        return None
    return None if math.isnan(v) or math.isinf(v) else v


def r(x, d=3):
    return None if x is None else round(float(x), d)


def pick(cols, *names: str, contains: tuple[str, ...] = ()) -> str | None:
    """The first column whose name is one of `names`, else one containing every word of a `contains` entry ('+')."""
    low = {c.lower(): c for c in cols}
    for n in names:
        if n.lower() in low:
            return low[n.lower()]
    for want in contains:
        parts = want.lower().split("+")
        for c in cols:
            if all(p in c.lower() for p in parts):
                return c
    return None


def dig(o, *names, depth=6):
    """The first value under any of `names`, searched breadth-first through nested records."""
    want = [n.lower() for n in names]
    layer = [o]
    for _ in range(depth):
        nxt = []
        for x in layer:
            if isinstance(x, dict):
                low = {str(k).lower(): v for k, v in x.items()}
                for n in want:
                    if n in low and low[n] is not None:
                        return low[n]
                nxt += [v for v in x.values() if isinstance(v, (dict, list))]
            elif isinstance(x, list):
                nxt += [v for v in x if isinstance(v, (dict, list))]
        layer = nxt
    return None


# Keys a record keeps for its own history and reproduction; none of them is page data.
PRIVATE = re.compile(r"^(inputs?(_\w+)?|notes?|runs?|run_history|revisions?|spec|spec_commit|pass_mark|status_mapping|"
                     r"code|script|scripts|sha256.*|paths?|files?|files_found|searched|source_files?|commit|"
                     r"computed_utc|computed|cross_check|dataset|url|urls|version|vintage|licen[cs]e|command|log|"
                     r"warnings?|pending_on|why_not_run|outcome_rule|rule|question|quotes|sources|unit|units|"
                     r"open_questions_do_not_change_this|not_run_by_the_same_rule|jakarta_south|status_note|"
                     r"\w+_note|\w+_scope|\w+_row|box|inventory_date|status_rule|software|spec_amendments|site)$", re.I)


def clean(o, depth=0):
    """A record reduced to page data: numbers, booleans, dates and short labels; no notes, inputs or history."""
    if depth > 7:
        return None
    if isinstance(o, dict):
        out = {}
        for k, v in o.items():
            if PRIVATE.match(str(k)):
                continue
            c = clean(v, depth + 1)
            if c is not None and c != {} and c != []:
                out[str(k)] = c
        return out
    if isinstance(o, list):
        xs = [clean(v, depth + 1) for v in o[:4000]]
        return [x for x in xs if x is not None]
    if isinstance(o, bool) or o is None:
        return o
    if isinstance(o, (int, float)):
        return None if (isinstance(o, float) and (math.isnan(o) or math.isinf(o))) else (round(o, 6) if isinstance(o, float) else o)
    if isinstance(o, str):
        return o if len(o) <= 120 and "/" not in o.replace("µg/m³", "").replace("km/h", "") else None
    return None


def truthy(x) -> bool:
    return str(x).strip().lower() in ("true", "1", "yes")


# ── geometry (plain Python: the server and the laptop have no GIS libraries) ─────────────────────────────────────
def rings_of(geom: dict) -> list[list[list[list[float]]]]:
    """A geometry as a list of polygons, each a list of rings (outer first)."""
    if geom["type"] == "Polygon":
        return [geom["coordinates"]]
    if geom["type"] == "MultiPolygon":
        return geom["coordinates"]
    return []


def ring_area_centroid(ring):
    a = cx = cy = 0.0
    for (x0, y0), (x1, y1) in zip(ring, ring[1:] + ring[:1]):
        k = x0 * y1 - x1 * y0
        a += k
        cx += (x0 + x1) * k
        cy += (y0 + y1) * k
    a /= 2
    if abs(a) < 1e-14:
        return 0.0, ring[0][0], ring[0][1]
    return a, cx / (6 * a), cy / (6 * a)


def centroid(polys) -> tuple[float, float]:
    """Area-weighted centroid of the outer rings, in degrees (lon, lat)."""
    A = X = Y = 0.0
    for p in polys:
        a, x, y = ring_area_centroid(p[0])
        a = abs(a)
        A += a
        X += a * x
        Y += a * y
    return (X / A, Y / A) if A else (polys[0][0][0][0], polys[0][0][0][1])


def in_ring(x, y, ring) -> bool:
    inside = False
    j = len(ring) - 1
    for i in range(len(ring)):
        xi, yi = ring[i][0], ring[i][1]
        xj, yj = ring[j][0], ring[j][1]
        if (yi > y) != (yj > y) and x < (xj - xi) * (y - yi) / ((yj - yi) or 1e-15) + xi:
            inside = not inside
        j = i
    return inside


def in_polys(x, y, polys) -> bool:
    return any(in_ring(x, y, p[0]) and not any(in_ring(x, y, h) for h in p[1:]) for p in polys)


def bbox_of(polys):
    xs = [pt[0] for p in polys for pt in p[0]]
    ys = [pt[1] for p in polys for pt in p[0]]
    return min(xs), min(ys), max(xs), max(ys)


def km(lon1, lat1, lon2, lat2) -> float:
    p1, p2 = math.radians(lat1), math.radians(lat2)
    a = math.sin((p2 - p1) / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(math.radians(lon2 - lon1) / 2) ** 2
    return 2 * 6371.0088 * math.asin(math.sqrt(a))


class Frame:
    """A plain longitude-latitude projection, scaled by the cosine of the frame's middle latitude, to an SVG box."""
    def __init__(self, lon0, lat0, lon1, lat1, width):
        self.lon0, self.lat0, self.lon1, self.lat1 = lon0, lat0, lon1, lat1
        self.c = math.cos(math.radians((lat0 + lat1) / 2))
        self.k = width / ((lon1 - lon0) * self.c)
        self.W, self.H = width, (lat1 - lat0) * self.k

    def xy(self, lon, lat):
        return (lon - self.lon0) * self.c * self.k, (self.lat1 - lat) * self.k

    def spec(self):
        return {"lon0": self.lon0, "lat0": self.lat0, "lon1": self.lon1, "lat1": self.lat1, "w": round(self.W, 1),
                "h": round(self.H, 1), "c": round(self.c, 6), "k": round(self.k, 4)}


def simplify(pts, tol):
    """Douglas-Peucker on projected points."""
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
            # a closed ring starts and ends on one point: measure from that point instead of from a line
            d = abs(dy * px - dx * py + bx * ay - by * ax) / L if L > 1e-9 else math.hypot(px - ax, py - ay)
            if d > best:
                best, bi = d, i
        if bi is not None and best > tol:
            keep[bi] = True
            stack += [(a, bi), (bi, b)]
    return [p for p, k in zip(pts, keep) if k]


def path(polys, fr: Frame, tol: float, min_area: float) -> str:
    """SVG path data for polygons in a frame, simplified; rings smaller than min_area (px²) are dropped."""
    out = []
    for p in polys:
        for ring in p:
            pts = simplify([fr.xy(x, y) for x, y in ring], tol)
            if len(pts) < 4:
                continue
            a = abs(sum(x0 * y1 - x1 * y0 for (x0, y0), (x1, y1) in zip(pts, pts[1:] + pts[:1]))) / 2
            if a < min_area:
                continue
            out.append("M" + "L".join(f"{x:.1f} {y:.1f}" for x, y in pts) + "Z")
    return "".join(out)


# ── the inventory and the boundaries ─────────────────────────────────────────────────────────────────────────────
def inventory() -> dict | None:
    d = rd(INVENTORY)
    if not d:
        SKIPPED.append("the monitor inventory of 26 October 2026 is not there")
        return None
    taken = d["retrieved_utc"][:19]
    t = dt.datetime.fromisoformat(taken).replace(tzinfo=dt.timezone.utc)
    regs = []
    for x in d["response"]["results"]:
        first = (x.get("datetimeFirst") or {}).get("utc")
        last = (x.get("datetimeLast") or {}).get("utc")
        pm = any(((s.get("parameter") or {}).get("name") == "pm25") for s in x.get("sensors") or [])
        if last:
            age = (t - dt.datetime.fromisoformat(last.replace("Z", "+00:00"))).total_seconds() / 86400
            status = "reporting" if age <= REPORTING_DAYS else "stopped"
        else:
            status = "never"
        lic = [l.get("name") for l in (x.get("licenses") or []) if l.get("name")]
        regs.append({"id": x["id"], "name": (x.get("name") or "").strip(), "provider": (x.get("provider") or {}).get("name"),
                     "reference": bool(x.get("isMonitor")), "pm25": pm,
                     "instrument": ", ".join(i.get("name") for i in x.get("instruments") or [] if i.get("name")),
                     "lat": x["coordinates"]["latitude"], "lon": x["coordinates"]["longitude"],
                     "first": first[:10] if first else None, "last": last[:10] if last else None,
                     "status": status, "licence": lic[0] if lic else None})
    return {"taken": taken[:10], "regs": regs}


def boundaries():
    a2, a3 = rd(ADM2), rd(ADM3)
    if not a2 or not a3:
        SKIPPED.append("geoBoundaries' regencies or districts are not there, so the maps and the finder are left out")
        return None
    units = []
    for f in a2["features"]:
        n = f["properties"]["shapeName"]
        if n in JABODETABEK:
            units.append({"name": n, "polys": rings_of(f["geometry"])})
    jb = [bbox_of(u["polys"]) for u in units]
    box = (min(b[0] for b in jb), min(b[1] for b in jb), max(b[2] for b in jb), max(b[3] for b in jb))
    kecs = []
    for f in a3["features"]:
        polys = rings_of(f["geometry"])
        if not polys or NOT_A_DISTRICT.match(f["properties"]["shapeName"]):
            continue
        x0, y0, x1, y1 = bbox_of(polys)
        if x1 < box[0] or x0 > box[2] or y1 < box[1] or y0 > box[3]:
            continue
        cx, cy = centroid(polys)
        parent = next((u["name"] for u in units if in_polys(cx, cy, u["polys"])), None)
        if parent is None:
            # an island district's centre falls in the sea: it belongs to the island regency whose extent holds it
            parent = next((u["name"] for u in units if u["name"] in OFFSHORE
                           and (lambda b: b[0] <= cx <= b[2] and b[1] <= cy <= b[3])(bbox_of(u["polys"]))), None)
        if parent is None:
            continue
        kecs.append({"name": f["properties"]["shapeName"].strip(), "parent": parent, "lon": cx, "lat": cy, "polys": polys})
    others = []                                            # every regency, for the wider map of chapter 5
    for f in a2["features"]:
        polys = rings_of(f["geometry"])
        if polys:
            others.append({"name": f["properties"]["shapeName"], "polys": polys, "bbox": bbox_of(polys)})
    meta = rd(ADM_META, {})
    mb = [bbox_of(u["polys"]) for u in units if u["name"] not in OFFSHORE]
    main = (min(b[0] for b in mb), min(b[1] for b in mb), max(b[2] for b in mb), max(b[3] for b in mb))
    return {"units": units, "kecs": kecs, "all": others, "box": box, "mainland": main,
            "source": {"name": "geoBoundaries (gbHumanitarian), from OCHA's COD-AB for Indonesia", "year": meta.get("boundaryYearRepresented"),
                       "licence": "CC BY 3.0 IGO" if "3.0 IGO" in (meta.get("boundaryLicense") or "") else meta.get("boundaryLicense"),
                       "url": "https://www.geoboundaries.org/", "build": meta.get("buildDate")}}


def regency_label(n: str) -> str:
    if n.startswith("Kota Jakarta"):
        return n.replace("Kota ", "")
    if n.startswith("Kota ") or n in OFFSHORE:
        return n
    return f"Kabupaten {n}"


def place_of(lon, lat, B) -> dict:
    k = next((k for k in B["kecs"] if in_polys(lon, lat, k["polys"])), None)
    u = next((u["name"] for u in B["units"] if in_polys(lon, lat, u["polys"])), None)
    return {"district": k["name"] if k else None, "regency": regency_label(k["parent"] if k else u) if (k or u) else None}


# ── the opening picture: every monitor that ever reported openly ─────────────────────────────────────────────────
def timeline_regs(inv: dict) -> list[dict] | None:
    """The monitors' record as the check code wrote it (series/monitor_timeline.csv): every location that ever reported,
    with OpenAQ's first and last hour and, for the embassy's registrations, the first and last hour that has a value in
    OpenAQ's open archive. The archive can start earlier than OpenAQ's listing says (Jakarta South's AirNow record holds
    hours from November 2016, the spec's Amendment 1), so a registration's span starts at the earlier of the two."""
    p = SERIES / "monitor_timeline.csv"
    if not p.exists():
        return None
    out = []
    for x in rows(p):
        first = min(d for d in (x.get("first_report_utc"), x.get("archive_first_wib")) if d)
        last = x.get("last_report_utc") or x.get("archive_last_wib")
        status = (x.get("status_2026_10_26") or "").split(" ")[0]
        lic = x.get("licence") or None
        out.append({"id": int(x["id"]), "name": x.get("name") or "", "provider": x.get("provider"),
                    "reference": (x.get("kind") or "") == "reference", "pm25": True, "instrument": x.get("instrument"),
                    "lat": float(x["lat"]), "lon": float(x["lon"]), "first": first[:10], "last": last[:10],
                    "status": status, "licence": None if (lic or "").startswith("none listed") else lic,
                    "withheld": truthy(x.get("name_withheld"))})
    return out or None


def monitors(inv: dict, B) -> dict:
    tl = timeline_regs(inv)
    if tl is None:
        SKIPPED.append("series/monitor_timeline: not there, so the monitors' spans come from the inventory itself")
    regs = tl or [g for g in inv["regs"] if g["pm25"] and g["first"]]
    # A reference monitor whose registration changed (StateAir to AirNow) is one instrument at one site: registrations
    # of reference monitors within 100 m of each other are joined, their spans kept apart.
    groups: list[list[dict]] = []
    for g in sorted(regs, key=lambda x: x["first"]):
        home = next((G for G in groups if g["reference"] and G[0]["reference"]
                     and km(g["lon"], g["lat"], G[0]["lon"], G[0]["lat"]) < 0.1), None)
        (home.append(g) if home else groups.append([g]))
    out = []
    for G in groups:
        latest = max(G, key=lambda x: x["last"])
        spans = []
        for g in sorted(G, key=lambda x: x["first"]):
            # a registration that takes over within two days of the last one continues the same record
            if spans and (dt.date.fromisoformat(g["first"]) - dt.date.fromisoformat(spans[-1][1])).days <= 2:
                spans[-1][1] = max(spans[-1][1], g["last"])
            else:
                spans.append([g["first"], g["last"]])
        where = place_of(latest["lon"], latest["lat"], B) if B else {"district": None, "regency": None}
        name = latest["name"]
        if any(g["id"] in PERSONAL_NAMES or g.get("withheld") for g in G):
            art = "An" if (latest["provider"] or "x")[0].lower() in "aeiou" else "A"
            name = f"{art} {latest['provider']} sensor" + (f", {where['district']}" if where["district"] else "")
        elif latest["reference"] and latest["provider"] in ("AirNow", "StateAir"):
            name = f"US Embassy, {re.sub(r'^US Diplomatic Post: ', '', name)}"
        # who runs it, in words: the embassy's monitors are the US State Department's, whichever registration carried them
        run_by = "the US State Department" if "US Embassy" in name or (latest["provider"] or "").startswith(("StateAir", "AirNow")) \
            else latest["provider"]
        out.append({"ids": [g["id"] for g in G], "name": name, "provider": latest["provider"], "run_by": run_by,
                    "reference": latest["reference"], "instrument": latest["instrument"],
                    "lat": round(latest["lat"], 5), "lon": round(latest["lon"], 5), "spans": spans,
                    "first": spans[0][0], "last": spans[-1][1], "status": latest["status"], "licence": latest["licence"],
                    "district": where["district"], "regency": where["regency"]})
    out.sort(key=lambda m: (not m["reference"], m["first"]))
    # two sensors at one address are one light on the map, counted as two
    for i, m in enumerate(out):
        m["i"] = i
        m["same_place_as"] = next((o["i"] for o in out[:i] if km(m["lon"], m["lat"], o["lon"], o["lat"]) < 0.01), None)
    # counts over the whole inventory, by status and kind
    allr = inv["regs"]
    counts = {"locations": len(allr), "reporting": sum(g["status"] == "reporting" for g in allr),
              "stopped": sum(g["status"] == "stopped" for g in allr), "never": sum(g["status"] == "never" for g in allr),
              "reporting_reference": sum(g["status"] == "reporting" and g["reference"] for g in allr),
              "reporting_lowcost": sum(g["status"] == "reporting" and not g["reference"] for g in allr),
              "pm25_locations": sum(g["pm25"] for g in allr), "ever_reported": len(regs), "monitors": len(out),
              "reference_monitors": sum(m["reference"] for m in out), "lowcost_monitors": sum(not m["reference"] for m in out),
              "by_provider": {}}
    for g in allr:
        p = counts["by_provider"].setdefault(g["provider"].split(" ")[0] if g["provider"] else "unknown",
                                             {"reporting": 0, "stopped": 0, "never": 0, "reference": g["reference"]})
        p[g["status"]] += 1
    # how many lights were on, day by day, and the busiest day
    day0 = dt.date(int(out[0]["first"][:4]) if out else 2016, 1, 1)
    end = dt.date.fromisoformat(inv["taken"])
    best = (0, None, 0)
    d = day0
    while d <= end:
        s = d.isoformat()
        lit = [m for m in out if any(a <= s <= b for a, b in m["spans"])]
        n = len(lit)
        if n > best[0]:
            best = (n, s, sum(m["reference"] for m in lit))
        d += dt.timedelta(days=7)
    ref_last = max((m["last"] for m in out if m["reference"]), default=None)
    # every place in the inventory, for the tiles of chapter 2: its status, kind and provider (never a person's name)
    places = [{"s": g["status"], "r": g["reference"], "p": (g["provider"] or "").split(" ")[0]}
              for g in sorted(allr, key=lambda g: ({"reporting": 0, "stopped": 1, "never": 2}[g["status"]], not g["reference"]))]
    return {"taken": inv["taken"], "start": day0.isoformat(), "monitors": out, "counts": counts, "places": places,
            "peak": {"lit": best[0], "date": best[1], "reference": best[2]}, "last_reference": ref_last}


def hero_map(B, mons) -> dict:
    """Jabodetabek's regencies and cities, on land, with the sea behind, framed to the mainland."""
    land = [u for u in B["units"] if u["name"] not in OFFSHORE]
    bb = [bbox_of(u["polys"]) for u in land]
    x0, y0, x1, y1 = min(b[0] for b in bb), min(b[1] for b in bb), max(b[2] for b in bb), max(b[3] for b in bb)
    pad = 0.02
    fr = Frame(x0 - pad, y0 - pad, x1 + pad, y1 + pad, 1000)
    units = [{"name": regency_label(u["name"]), "jakarta": u["name"] in JAKARTA,
              "d": path(u["polys"], fr, 0.9, 6.0)} for u in land]
    # the coast and land beyond the metropolitan area, so it does not float in the sea
    near = [o for o in B["all"] if o["name"] not in JABODETABEK and not (o["bbox"][2] < fr.lon0 or o["bbox"][0] > fr.lon1
                                                                       or o["bbox"][3] < fr.lat0 or o["bbox"][1] > fr.lat1)]
    beyond = "".join(path(o["polys"], fr, 1.6, 12.0) for o in near)
    pts = [{"i": m["i"], **dict(zip(("x", "y"), (round(v, 1) for v in fr.xy(m["lon"], m["lat"]))))} for m in mons]
    jk = [u for u in land if u["name"] in JAKARTA]
    jx, jy = centroid([p for u in jk for p in u["polys"]])
    label = dict(zip(("x", "y"), (round(v, 1) for v in fr.xy(jx, jy))))
    return {"frame": fr.spec(), "units": units, "beyond": beyond, "points": pts, "jakarta_label": label}


def region_map(B, plants: list[dict]) -> dict | None:
    """The coal plants within about 115 km, on the regencies of Banten, Jakarta and West Java."""
    if not plants:
        return None
    lons = [p["lon"] for p in plants] + [B["mainland"][0], B["mainland"][2]]
    lats = [p["lat"] for p in plants] + [B["mainland"][1], B["mainland"][3]]
    fr = Frame(min(lons) - 0.12, min(lats) - 0.1, max(lons) + 0.12, max(lats) + 0.12, 1000)
    near = [o for o in B["all"] if not (o["bbox"][2] < fr.lon0 or o["bbox"][0] > fr.lon1 or o["bbox"][3] < fr.lat0
                                        or o["bbox"][1] > fr.lat1)]
    land = "".join(path(o["polys"], fr, 1.4, 10.0) for o in near if o["name"] not in JABODETABEK)
    metro = "".join(path(o["polys"], fr, 1.4, 10.0) for o in near if o["name"] in JABODETABEK and o["name"] not in OFFSHORE)
    jk = [u for u in B["units"] if u["name"] in JAKARTA]
    jx, jy = centroid([p for u in jk for p in u["polys"]])
    cx, cy = fr.xy(jx, jy)
    pts = []
    for p in plants:
        x, y = fr.xy(p["lon"], p["lat"])
        dist = km(jx, jy, p["lon"], p["lat"])
        ang = math.degrees(math.atan2(p["lon"] - jx, p["lat"] - jy)) % 360          # bearing from the centre
        pts.append({"id": p["id"], "x": round(x, 1), "y": round(y, 1), "km": round(dist), "bearing": round(ang)})
    return {"frame": fr.spec(), "land": land, "metro": metro, "centre": {"x": round(cx, 1), "y": round(cy, 1)},
            "plants": pts}


# ── the finder: the nearest monitor to each district's centre ────────────────────────────────────────────────────
def finder(B, mons) -> dict:
    now = [m for m in mons if m["status"] == "reporting"]
    ref = [m for m in mons if m["reference"]]
    out = []
    for k in sorted(B["kecs"], key=lambda k: (regency_label(k["parent"]), k["name"])):
        def near(ms):
            if not ms:
                return None
            d, m = min(((km(k["lon"], k["lat"], m["lon"], m["lat"]), m) for m in ms), key=lambda t: t[0])
            return {"i": m["i"], "km": round(d, 1)}
        out.append({"n": k["name"], "r": regency_label(k["parent"]), "lat": round(k["lat"], 4), "lon": round(k["lon"], 4),
                    "now": near(now), "ref": near(ref)})
    within = sum(1 for k in out if k["now"] and k["now"]["km"] <= NEAR_KM)
    far = max((k for k in out if k["now"]), key=lambda k: k["now"]["km"], default=None)
    return {"districts": out, "n": len(out), "within_km": NEAR_KM, "within": within,
            "farthest": {"n": far["n"], "r": far["r"], "km": far["now"]["km"]} if far else None,
            "regencies": sorted({k["r"] for k in out}), "source": B["source"]}


# ── the earlier checks ───────────────────────────────────────────────────────────────────────────────────────────
def earlier() -> dict:
    s, a = rd(WEB / "summary.json"), rd(WEB / "article.json", {})
    if not s:
        SKIPPED.append("the forecast's records (summary.json) are not there")
        return {}
    G = {g["id"]: g for g in s.get("gates", [])}
    out = {gid: {"status": g.get("status")} for gid, g in G.items()}
    ev = {e["horizon_h"]: e for e in (s.get("model") or {}).get("eval", [])}
    e24 = ev.get(24, {})
    if "G-E1" in G:
        out["G-E1"].update({"skill": r(G["G-E1"].get("value"), 4), "mark": G["G-E1"].get("threshold"),
                            "model_mae": r(e24.get("model_mae"), 2), "persistence_mae": r(e24.get("persistence_mae"), 2),
                            "skill_rmse": r(e24.get("skill_rmse_vs_persistence"), 4)})
    if "G-E2" in G:
        weakest = min(ev.values(), key=lambda e: e["skill_mae_vs_persistence"]) if ev else {}
        out["G-E2"].update({"weakest_h": weakest.get("horizon_h"), "weakest_skill": r(weakest.get("skill_mae_vs_persistence"), 4),
                            "horizons": len(ev)})
    if "G-E3" in G:
        v, t = G["G-E3"].get("value") or {}, G["G-E3"].get("threshold") or {}
        out["G-E3"].update({"recall": v.get("recall"), "precision": v.get("precision"), "hours": v.get("n_episode_hours"),
                            "recall_mark": t.get("recall"), "precision_mark": t.get("precision")})
    if "G-E4" in G:
        out["G-E4"].update({"stations": G["G-E4"].get("value"), "mark": G["G-E4"].get("threshold")})
    if "G-E5" in G:
        t = G["G-E5"].get("threshold") or [None, None]
        out["G-E5"].update({"coverage": r(G["G-E5"].get("value"), 4), "lo": t[0], "hi": t[1]})
    if "G-E6" in G:
        out["G-E6"].update({"top": len((G["G-E6"].get("value") or {}).get("top8") or [])})
    gr = a.get("gateRetest") or {}
    lad = {l["threshold"]: l for l in ((a.get("episodes") or {}).get("ladder") or [])}
    vu = lad.get(125.5) or {}
    v = s.get("vintage") or {}
    return {"gates": out,
            "fairer": {"skill": r(gr.get("skill_vs_best"), 4), "ci": [r(x, 4) for x in gr.get("ci") or []],
                       "baseline_mae": r(gr.get("best_baseline_mae"), 2)} if gr else None,
            "very_unhealthy": {"hours": vu.get("n_observed"), "predicted": vu.get("n_predicted")} if vu else None,
            "horizons": [{"h": h, "model": r(e["model_mae"], 2), "persistence": r(e["persistence_mae"], 2),
                          "skill": r(e["skill_mae_vs_persistence"], 4), "coverage": r(e.get("pi80_coverage"), 4)}
                         for h, e in sorted(ev.items())],
            "window": {"from": (v.get("ground_first_utc") or "")[:10], "to": (v.get("ground_last_utc") or "")[:10]}}


def asean() -> dict | None:
    ck, sm = rd(ASEAN / "checks.json"), rd(ASEAN / "summary.json", {})
    if not ck:
        SKIPPED.append("Air across ASEAN's checks are not there")
        return None
    rows_ = []
    for c in ck:
        # top_over_bottom: G-A5's error ratio, so the page can say its finding without "the fifth of days"
        rows_.append({"id": c["id"], "status": c.get("status"), "outcome": c.get("outcome"),
                      "title": c.get("reader_title"), "finding": c.get("reader_finding"),
                      "top_over_bottom": r(num(c.get("top_over_bottom")), 4)})
    g1 = next((c for c in ck if c["id"] == "G-A1"), {})
    cities = [{"city": p["city"], "raw": r(p["rmse_m0"], 2), "corrected": r(p["rmse_m1"], 2), "days": p.get("n"),
               "stations": p.get("stations"), "measured": r(p.get("mean_ground"), 2), "first": p.get("first"), "last": p.get("last")}
              for p in g1.get("per_city", [])]
    m1 = g1.get("m1_judged_by_this_rule") or {}
    g4 = next((c for c in ck if c["id"] == "G-A4"), {})
    return {"checks": rows_, "cities": cities, "m1_lower": m1.get("cities_lower"), "m1_of": m1.get("cities"),
            "m1_median_skill": r(m1.get("median_skill"), 4), "coverage": r(g4.get("pooled_coverage"), 4),
            "counts": sm.get("counts"), "exceed_ug": sm.get("exceed_ug")}


# ── the new checks and measures ──────────────────────────────────────────────────────────────────────────────────
NEW_IDS = ("A-1", "A-2", "A-3", "A-4")


def new_checks() -> dict:
    out = {}
    for cid in NEW_IDS:
        c = rd(CHECKS / f"{cid}.json")
        if not c:
            SKIPPED.append(f"{cid}: not there yet")
            out[cid] = {"status": "pending"}
            continue
        rec = clean(c) or {}
        rec["status"] = str(c.get("status") or "pending").lower()
        out[cid] = rec
    return out


def measures() -> dict:
    out = {}
    for p in sorted(MEASURES.glob("M-*.json")) if MEASURES.exists() else []:
        c = rd(p)
        if c:
            out[p.stem] = clean(c)
    if not out:
        SKIPPED.append("measures M-1 to M-5: not there yet")
    return out


# ── chart series from the records (series/README.md names them) ──────────────────────────────────────────────
def series_file(name: str) -> list[dict] | None:
    p = SERIES / f"{name}.csv"
    if not p.exists():
        SKIPPED.append(f"series/{name}: not there yet")
        return None
    xs = rows(p)
    if not xs:
        SKIPPED.append(f"series/{name}: empty")
        return None
    return xs


def s_annual(M1) -> list | None:
    """Each site's yearly mean (when the year counts) and its days above 15 and 55 µg/m³."""
    xs = series_file("embassy_yearly")
    src = xs if xs else (dig(M1, "values") if isinstance(dig(M1, "values"), list) else None)
    if not src:
        return None
    out = []
    for x in src:
        y = num(x.get("year"))
        if y is None:
            continue
        counts = truthy(x.get("counts")) if not isinstance(x.get("counts"), bool) else x["counts"]
        out.append({"site": str(x.get("site") or "central").lower(), "year": int(y),
                    "mean": r(num(x.get("mean")), 4) if counts else None, "counts": counts,
                    "valid_days": num(x.get("valid_days")), "days_in_year": num(x.get("days_in_year")),
                    "d15": num(x.get("days_above_15")), "d55": num(x.get("days_above_55"))})
    return out or None


def s_calendar() -> dict | None:
    """Every day of each site's record: its mean when the day counts, else nothing (a gap)."""
    xs = series_file("daily_calendar") or series_file("embassy_daily")
    if not xs:
        return None
    by: dict[str, dict] = {}
    for x in xs:
        d = (x.get("date") or "")[:10]
        if not re.match(r"^\d{4}-\d{2}-\d{2}$", d):
            continue
        v = num(x.get("mean")) if truthy(x.get("counts")) else None
        by.setdefault(str(x.get("site") or "central").lower(), {})[d] = r(v, 2)
    return {k: {"first": min(v), "last": max(v), "days": v} for k, v in by.items()} or None


def s_monthly() -> dict | None:
    xs = series_file("embassy_monthly")
    if not xs:
        return None
    by: dict[str, dict] = {}
    for x in xs:
        y, m = num(x.get("year")), num(x.get("month"))
        if y is None or m is None:
            continue
        v = num(x.get("mean")) if truthy(x.get("counts")) else None
        by.setdefault(str(x.get("site") or "central").lower(), {})[f"{int(y)}-{int(m):02d}"] = r(v, 4)
    return by or None


def s_diurnal() -> dict | None:
    """Our arithmetic on the clean hourly record: Central's mean by hour of the day (WIB), 2017-2024, in the dry
    season (May-September) and in the rest of the year. A description, not a check."""
    p = SERIES / "embassy_hourly_clean.csv"
    if not p.exists():
        SKIPPED.append("series/embassy_hourly_clean: not there yet, so the daily cycle is left out")
        return None
    acc = {"dry": [[0.0, 0] for _ in range(24)], "rest": [[0.0, 0] for _ in range(24)]}
    with open(p, newline="", encoding="utf-8") as f:
        for x in csv.DictReader(f):
            if x.get("site") != "central":
                continue
            w, v = x.get("wib") or "", num(x.get("value"))
            if v is None or len(w) < 13 or not ("2017" <= w[:4] <= "2024"):
                continue
            g = "dry" if 5 <= int(w[5:7]) <= 9 else "rest"
            a = acc[g][int(w[11:13])]
            a[0] += v
            a[1] += 1
    out = {g: [r(t / n, 2) if n else None for t, n in v] for g, v in acc.items()}
    out["hours"] = {g: sum(n for _, n in v) for g, v in acc.items()}
    return out if all(out["hours"].values()) else None


def s_thirds() -> dict | None:
    """A-2's days, by third of mixing depth: how many, and how many above 55 µg/m³."""
    xs = series_file("a2_thirds")
    if not xs:
        return None
    out: dict[str, dict] = {}
    for x in xs:
        t = (x.get("third") or "").lower()
        if t not in ("lowest", "middle", "highest"):
            continue
        o = out.setdefault(t, {"n": 0, "bad": 0, "depth_lo": None, "depth_hi": None})
        o["n"] += 1
        o["bad"] += 1 if truthy(x.get("above_55")) else 0
        dpt = num(x.get("mixing_depth_m"))
        if dpt is not None:
            o["depth_lo"] = dpt if o["depth_lo"] is None else min(o["depth_lo"], dpt)
            o["depth_hi"] = dpt if o["depth_hi"] is None else max(o["depth_hi"], dpt)
    return out if len(out) == 3 else None


def s_scales() -> dict | None:
    """M-3's days on both scales: how many fell in each pair of categories."""
    xs = series_file("scales_daily")
    if not xs:
        return None
    pairs: dict[str, int] = {}
    for x in xs:
        k = f"{x.get('ispu_category')}|{x.get('us_category')}"
        pairs[k] = pairs.get(k, 0) + 1
    return {"days": len(xs), "pairs": pairs, "first": min(x["date"] for x in xs), "last": max(x["date"] for x in xs)}


def s_wind(M4) -> list | None:
    t = dig(M4, "by_sector") if M4 else None
    if isinstance(t, list):
        out = [{"s": x.get("sector"), "v": r(num(x.get("mean")), 4), "median": r(num(x.get("median")), 4),
                "p25": r(num(x.get("p25")), 2), "p75": r(num(x.get("p75")), 2), "n": num(x.get("days")),
                "bad": num(x.get("days_above_55")), "share_bad": r(num(x.get("share_above_55")), 4)}
               for x in t if x.get("sector")]
        if any(o["v"] is not None for o in out):
            return out
    SKIPPED.append("PM2.5 by wind sector (M-4): no table found")
    return None


# ── meta ─────────────────────────────────────────────────────────────────────────────────────────────────────────
def spec_explanations() -> dict[str, list[str]]:
    """The spec's 'Honest explanations, written now' section, as {check id: [sentences]}."""
    text = SPEC.read_text()
    sec = text.split("## Honest explanations, written now", 1)[1].split("\n## ", 1)[0]
    out: dict[str, list[str]] = {}
    cur = None
    for line in sec.splitlines():
        m = re.match(r"^- \*\*(A-\d+):\*\*\s*(.*)$", line)
        if m:
            cur = m.group(1)
            out[cur] = [m.group(2).strip()] if m.group(2).strip() else []
            continue
        if cur is None or not line.strip():
            continue
        if re.match(r"^  - ", line):
            out[cur].append(line.strip()[2:].strip())
        elif line.startswith("  ") and out[cur]:
            out[cur][-1] += " " + line.strip()
    return out


def spec_commit() -> str | None:
    m = re.search(r"frozen in (\w+)", STORY.read_text()) if STORY.exists() else None
    return m.group(1) if m else None


_MONTH = {m: i for i, m in enumerate(("January", "February", "March", "April", "May", "June", "July", "August", "September",
                                      "October", "November", "December"), 1)}


def _iso(d: str, mon: str, y: str) -> str | None:
    return f"{y}-{_MONTH[mon]:02d}-{int(d):02d}" if mon in _MONTH else None


def spec_dates() -> dict:
    """When the spec was written, and the date and heading of each amendment, as the spec's own text gives them (for the
    technical article, which states the amendments as dated facts)."""
    text = SPEC.read_text()
    m = re.search(r"Written on (\d{1,2}) (\w+) (\d{4})", text)
    out = {"written": _iso(*m.groups()) if m else None, "amendments": []}
    sec = text.split("## Amendments", 1)[1] if "## Amendments" in text else ""
    for a in re.finditer(r"^\*\*Amendment (\d+), (\d{1,2}) (\w+) (\d{4}): (.+?)\*\*", sec, re.M):
        out["amendments"].append({"n": int(a.group(1)), "date": _iso(a.group(2), a.group(3), a.group(4)), "title": a.group(5).strip()})
    return out


def cleaning() -> dict | None:
    """What cleaning the embassy's hourly record took out (series/embassy_cleaning.json), as numbers: the monitor's error
    value and its hours, the NowCast spans dropped by the spec's Amendment 2, and what was left."""
    c = rd(SERIES / "embassy_cleaning.json")
    if not c:
        SKIPPED.append("the embassy record's cleaning summary: not there yet")
        return None
    err = next(((int(m.group(1)), v) for k, v in c.items() if (m := re.fullmatch(r"hours_at_(\d+)", k))), None)
    spans = []
    for k, v in (c.get("dropped_in_spans") or {}).items():
        s = re.fullmatch(r"(\w+) (\d{4}-\d{2}-\d{2}) (\d{2}:\d{2}) to (\d{4}-\d{2}-\d{2}) (\d{2}:\d{2})", k)
        if s:
            spans.append({"site": s.group(1), "from": s.group(2), "from_time": s.group(3), "to": s.group(4), "to_time": s.group(5),
                          "hours": v})
    locs = [{"id": int(k), "site": v.get("site"), "rows": v.get("rows"), "from": v.get("from_wib_date")}
            for k, v in (c.get("locations") or {}).items() if str(k).isdigit()]
    return {"rows": c.get("rows_published"), "locations": locs, "dropped_below_0": c.get("dropped_below_0"),
            "error_value": err[0] if err else None, "error_hours": err[1] if err else None, "nowcast_spans": spans,
            "valid_hours": c.get("valid_hours"), "days_that_count": c.get("days_that_count"),
            "months_that_count": c.get("months_that_count")}


def window(mon: dict | None, series: dict, ear: dict) -> dict:
    starts, ends = [], []
    if mon:
        starts.append(min((m["first"] for m in mon["monitors"]), default=mon["start"]))
        ends.append(mon["taken"])
    for v in (series.get("monthly") or {}).values():
        if v:
            starts.append(min(v) + "-01")
    for v in (series.get("calendar") or {}).values():
        starts.append(v["first"])
    if not starts:
        starts.append((ear.get("window") or {}).get("from") or "")
    return {"from": min(s for s in starts if s)[:7] if any(starts) else None, "to": max(e for e in ends if e)[:7] if ends else None,
            "inventory": mon["taken"] if mon else None}


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    inv = inventory()
    B = boundaries()
    mon = monitors(inv, B) if inv else None
    if mon and B:
        mon["map"] = hero_map(B, mon["monitors"])
        cx = rd(OUT / "context.json", {"facts": []})
        plants = [{"id": f["id"], "lat": f["values"]["lat"], "lon": f["values"]["lon"]}
                  for f in cx["facts"] if f.get("kind") == "plant" and "lat" in (f.get("values") or {})]
        rm = region_map(B, plants)
        if rm:
            mon["region"] = rm
        else:
            SKIPPED.append("the coal plants' map: no verified plant positions (run pipeline/revamp_context.py first)")
    fnd = finder(B, mon["monitors"]) if (mon and B) else None
    ms = measures()
    series = {}
    for k, fn in (("annual", lambda: s_annual(ms.get("M-1"))), ("calendar", s_calendar), ("monthly", s_monthly),
                  ("diurnal", s_diurnal), ("thirds", s_thirds), ("scales", s_scales), ("wind", lambda: s_wind(ms.get("M-4")))):
        v = fn()
        if v:
            series[k] = v
    ear = earlier()
    checks = {"new": new_checks(), "measures": ms, "earlier": ear, "asean": asean()}
    meta = {"window": window(mon, series, ear), "spec_commit": spec_commit(), "explanations": spec_explanations(),
            "spec": spec_dates(), "cleaning": cleaning(), "reporting_within_days": REPORTING_DAYS,
            "series_readme": (SERIES / "README.md").exists(), "skipped": SKIPPED}
    for name, obj in (("monitors", mon), ("finder", fnd), ("checks", checks), ("series", series), ("meta", meta)):
        if obj is None:
            (OUT / f"{name}.json").unlink(missing_ok=True)
            print(f"  left out web/src/data/revamp/{name}.json")
            continue
        (OUT / f"{name}.json").write_text(json.dumps(obj, ensure_ascii=False, allow_nan=False, separators=(",", ":")) + "\n")
        print(f"  wrote web/src/data/revamp/{name}.json ({(OUT / f'{name}.json').stat().st_size:,} bytes)")
    print(f"  data window: {meta['window']['from']} to {meta['window']['to']}")
    for s in SKIPPED:
        print(f"  left out: {s}")


if __name__ == "__main__":
    main()
