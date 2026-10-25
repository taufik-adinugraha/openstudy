"""M-14: the four nickel parks' outlines, fixed at the first pull (spec revamp-2026-10.md, M-14).

Inputs: the Overpass responses of the first pull, 25 October 2026 (data/revamp/raw/who/osm/; the queries sit
beside them). Nothing is re-pulled when they exist: the outlines are fixed.

Rule, written before any satellite value was read:
- The outline is the park's own named OpenStreetMap industrial outline where one exists. Only IMIP has one
  (way 299975400 "Indonesia Morowali Industrial Park").
- Otherwise it is the union of the OSM landuse=industrial polygons (closed ways and multipolygon relations)
  connected to the largest such polygon in the park's search box, joining polygons that lie within 1 km of each
  other.
- The area is the outline buffered by 5 km. The ring is everything 30 to 60 km from the outline (the reading of
  "a 30-60 km ring" closest to the text: distances measured from the same outline the 5 km buffer starts from).
- Distances are taken in an azimuthal equidistant projection centred on each outline.

Writes data/revamp/who/parks_outlines.geojson (outline, area and ring for each park) and
data/revamp/who/parks_outlines_meta.json.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import pyproj
from shapely.geometry import LineString, Polygon, mapping, shape
from shapely.ops import linemerge, polygonize, transform, unary_union

import revamp_who_common as C

OSM = C.RAW / "osm"
PARKS = {
    # id: (label, regency, search box (south, west, north, east), named OSM outline or None)
    "imip": ("IMIP, Bahodopi", "Morowali", (-3.05, 121.95, -2.60, 122.35), ("way", 299975400)),
    "iwip": ("IWIP, Lelilef", "Halmahera Tengah", (0.25, 127.75, 0.65, 128.10), None),
    "obi": ("Obi island park, Kawasi", "Halmahera Selatan", (-1.80, 127.20, -1.30, 127.70), None),
    "morosi": ("Morosi park", "Konawe", (-4.10, 122.20, -3.70, 122.60), None),
}
JOIN_M = 1000.0
AREA_M = 5000.0
RING_M = (30000.0, 60000.0)


def way_polygon(el: dict) -> Polygon | None:
    pts = [(p["lon"], p["lat"]) for p in el.get("geometry", [])]
    if len(pts) >= 4 and pts[0] == pts[-1]:
        poly = Polygon(pts)
        return poly if poly.is_valid else poly.buffer(0)
    return None


def relation_polygon(el: dict) -> Polygon | None:
    outer = [LineString([(p["lon"], p["lat"]) for p in m["geometry"]])
             for m in el.get("members", []) if m.get("role") == "outer" and len(m.get("geometry", [])) >= 2]
    inner = [LineString([(p["lon"], p["lat"]) for p in m["geometry"]])
             for m in el.get("members", []) if m.get("role") == "inner" and len(m.get("geometry", [])) >= 2]
    if not outer:
        return None
    polys = list(polygonize(linemerge(outer)))
    if not polys:
        return None
    geom = unary_union(polys)
    if inner:
        holes = list(polygonize(linemerge(inner)))
        if holes:
            geom = geom.difference(unary_union(holes))
    return geom


def aeqd(lon: float, lat: float):
    crs = pyproj.CRS.from_proj4(f"+proj=aeqd +lat_0={lat} +lon_0={lon} +datum=WGS84 +units=m +no_defs")
    fwd = pyproj.Transformer.from_crs("EPSG:4326", crs, always_xy=True).transform
    inv = pyproj.Transformer.from_crs(crs, "EPSG:4326", always_xy=True).transform
    return fwd, inv


def main() -> None:
    base = json.loads((OSM / "overpass_industrial_geom.json").read_text())
    rel = json.loads((OSM / "overpass_rel14284935.json").read_text())
    polys = []   # (osm type, id, name, polygon)
    for el in base["elements"]:
        if el["type"] == "way" and el.get("tags", {}).get("landuse") == "industrial":
            p = way_polygon(el)
            if p is not None and not p.is_empty:
                polys.append(("way", el["id"], el.get("tags", {}).get("name"), p))
    for el in rel["elements"]:
        if el["type"] == "relation" and el.get("tags", {}).get("landuse") == "industrial":
            p = relation_polygon(el)
            if p is not None and not p.is_empty:
                polys.append(("relation", el["id"], el.get("tags", {}).get("name"), p))

    features, meta = [], {"pulled": {"overpass_industrial_geom.json": base.get("osm3s"),
                                     "overpass_rel14284935.json": rel.get("osm3s")},
                          "licence": "OpenStreetMap contributors, ODbL 1.0",
                          "rule": __doc__.split("Rule, written")[1].split("Writes")[0].strip(), "parks": {}}
    for pid, (label, regency, (s, w, n, e), named) in PARKS.items():
        inbox = [q for q in polys if w <= q[3].centroid.x <= e and s <= q[3].centroid.y <= n]
        if named:
            members = [q for q in inbox if (q[0], q[1]) == named]
            how = f"named OSM outline {named[0]} {named[1]}"
        else:
            c0 = max(inbox, key=lambda q: q[3].area).__getitem__(3).centroid
            fwd, _ = aeqd(c0.x, c0.y)
            proj = {(q[0], q[1]): transform(fwd, q[3]) for q in inbox}
            start = max(inbox, key=lambda q: proj[(q[0], q[1])].area)
            members, grown = [start], True
            while grown:
                grown = False
                cur = unary_union([proj[(q[0], q[1])] for q in members])
                for q in inbox:
                    if q not in members and proj[(q[0], q[1])].distance(cur) <= JOIN_M:
                        members.append(q)
                        grown = True
            how = "union of landuse=industrial polygons connected (gaps <= 1 km) to the largest in the search box"
        outline = unary_union([q[3] for q in members])
        c = outline.centroid
        fwd, inv = aeqd(c.x, c.y)
        o_m = transform(fwd, outline)
        area_m = o_m.buffer(AREA_M, resolution=64)
        ring_m = o_m.buffer(RING_M[1], resolution=64).difference(o_m.buffer(RING_M[0], resolution=64))
        for kind, g_m in (("outline", o_m), ("area", area_m), ("ring", ring_m)):
            features.append({"type": "Feature", "geometry": mapping(transform(inv, g_m)),
                             "properties": {"park": pid, "label": label, "regency": regency, "kind": kind,
                                            "km2": round(g_m.area / 1e6, 3)}})
        meta["parks"][pid] = {
            "label": label, "regency": regency, "search_box_swne": [s, w, n, e], "how": how,
            "osm_members": [{"type": q[0], "id": q[1], "name": q[2]} for q in members],
            "outline_km2": round(o_m.area / 1e6, 3), "area_km2": round(area_m.area / 1e6, 3),
            "ring_km2": round(ring_m.area / 1e6, 3), "centroid_lonlat": [round(c.x, 5), round(c.y, 5)],
            "bounds_lonlat": [round(v, 5) for v in transform(inv, ring_m).bounds],
        }
        print(f"{pid}: {len(members)} polygon(s), outline {o_m.area/1e6:.2f} km2, area {area_m.area/1e6:.1f} km2, "
              f"ring {ring_m.area/1e6:.0f} km2; {how}")
    (C.WHO / "parks_outlines.geojson").write_text(json.dumps({"type": "FeatureCollection", "features": features}))
    (C.WHO / "parks_outlines_meta.json").write_text(json.dumps(meta, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main()
