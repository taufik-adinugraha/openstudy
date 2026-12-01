"""A3 (1 Dec 2026): Bodetabek's four OSM-mapped bus services, entered as frequency-based routes along their mapped paths.

    python3 -I acc_a3_buses.py extract   # the 15 route relations from the model's OSM clip -> data/acc/a3/bus_relations.json
    python3 -I acc_a3_buses.py gtfs      # data/acc/a3/gtfs/bodetabek_buses_{main,f10,f30,fast,slow}.zip, bus_summary.json

What A3 fixes, and how it is read here:
  - Services: Trans Tangerang, Trans Depok, Trans Wibawa Mukti and BisKita Trans Pakuan, "the four whose routes
    OpenStreetMap maps as route relations": the 15 relations the research note classed as their buses
    (acc_common.BUS_RELATIONS; checked against analysis/osm_routes_all.csv). Trans Depok's relations include its
    "Mikro Trans D10A" minibus, which OSM tags network=Trans Depok.
  - Paths: the relation's member ways, read from the model's own OSM clip (D-T5, data to 20 Oct 2026); every
    relation's version there is checked against the Overpass answer of 1 Dec 2026. The bus runs from its first stop to
    its last along the shortest way through the relation's own member ways, keeping their one-way tags where they
    connect the two ends, so the path never leaves the mapped route and does not depend on the order in which ways and
    stops are listed (Trans Depok K1's return relation lists its ways, and one stop, out of order; some stops are
    mapped on the opposite carriageway). Two member ways that end within 50 m of each other without sharing a node (a
    mapping break) are joined by a straight line, and reported.
  - Stops: "at the mapped stops". A mapped stop is a member node tagged as a stop (public_transport=stop_position,
    platform or station, or highway=bus_stop), whatever its role, or a member way with a platform role (its centre).
    The research note counted only the roles "stop" and "platform", so it listed Trans Depok and Trans Wibawa Mukti as
    having none; their relations do list stop-position nodes, with an empty role. The terminals are the entry-only and
    exit-only stops where the relation marks them (Trans Depok lists both first), else its first and last stop. Every
    other stop is placed at its nearest point on the path and the stops are ordered along it; a stop more than 200 m
    from the path is left out, and stops within 50 m of each other along it (a stop position and its platform) are one
    stop. "A route with no mapped stops gets one every 500 m along it": from the start, and at the end (along the
    ways chained in member order). No route of the four lacks mapped stops.
  - Frequency: Trans Wibawa Mukti every 12 minutes (published); every other route every 20 minutes (assumed), and 10
    and 30 minutes as the sensitivities. A3's 30 minutes for Kabupaten Bogor's electric bus applies to no route here:
    that bus has no OSM route relation, so it is not one of the four.
  - Hours: every route runs 04:00-22:00, covering every hour the trips use (departures 05:00-12:59, up to 240 min).
  - Fare: acc_common.BUS_FARE_RP (published, or TransJakarta's flat Rp 3,500 where none was found).
  - Running speed: not set by A3; settled by the owner on 1 December 2026 (the plan's note): 14.7 km/h for all four
    along the mapped path (Trans Wibawa Mukti's published 40 km both ways in 163 minutes); feeds main, f10, f30. Two
    bounds, each with A3's frequencies: "fast", D-T7's car speed at each hour along the path with no time at stops;
    "slow", the median speed of TransJakarta's own buses in mixed traffic in the 27 July 2026 timetable, measured stop
    to stop (tj_mixed_traffic_speed), applied the same way, over the straight lines from stop to stop.
"""
from __future__ import annotations

import csv
import io
import json
import math
import sys
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import acc_common as C  # noqa: E402

OUT = C.A3_WORK
RELATIONS_JSON = OUT / "bus_relations.json"
GTFS_DIR = OUT / "gtfs"
VARIANTS = {  # feed -> (minutes between buses where none is published, running speed)
    "main": (C.BUS_HEADWAY_ASSUMED_MIN, "settled"), "f10": (C.BUS_HEADWAY_ASSUMED_SENS_MIN[0], "settled"),
    "f30": (C.BUS_HEADWAY_ASSUMED_SENS_MIN[1], "settled"),
    "fast": (C.BUS_HEADWAY_ASSUMED_MIN, "fast"), "slow": (C.BUS_HEADWAY_ASSUMED_MIN, "slow")}
STOP_TAGS = {"stop_position", "platform", "station"}
MERGE_M = 50.0               # consecutive stops closer than this (a stop position and its platform) are one stop
JOIN_M = 50.0                # two member ways that end closer than this without sharing a node are joined (and reported)
DROP_M = 200.0               # a mapped stop farther than this from the bus's path is not on it (left out, reported)
TJ_HOURLY_TOLERANCE = 0.01   # TransJakarta's median "differs by hour" if an hour's is more than 1% from the all-day one
ROUTE_PREFIX = "a3bus_"      # every route, trip and stop id of this feed starts with it (acc_measures.classify)


def bus_gtfs_path(variant: str) -> Path:
    return GTFS_DIR / f"bodetabek_buses_{variant}.zip"


def slug(s: str) -> str:
    return "".join(ch if ch.isalnum() else "_" for ch in s.lower()).strip("_")


def headway_min(service: str, assumed: int) -> int:
    return C.BUS_HEADWAY_PUBLISHED_MIN.get(service, assumed)


def fare_rp(service: str) -> int:
    f = C.BUS_FARE_RP[service]
    return C.TJ_FARE if f is None else int(f)


# ------------------------------------------------------------------------------------------------ extract ----------
def oneway_of(tags: dict) -> int:
    """1 along the way, -1 against it, 0 both ways (for buses; as acc_roads reads OSM's oneway tags)."""
    if tags.get("oneway:bus") == "no" or tags.get("oneway:psv") == "no" or tags.get("busway") == "opposite_lane":
        return 0
    ow = tags.get("oneway")
    if ow in ("yes", "true", "1"):
        return 1
    if ow == "-1":
        return -1
    if ow == "no":
        return 0
    return 1 if (tags.get("junction") in ("roundabout", "circular")
                 or tags.get("highway") in ("motorway", "motorway_link")) else 0


def research_relations() -> dict:
    """The city-bus relations of the research note (id -> row), and their Overpass versions."""
    rows = {}
    with open(C.RESEARCH_A3 / "analysis" / "osm_routes_all.csv", newline="") as f:
        for r in csv.DictReader(f):
            if r["class"] == "city_bus":
                rows[int(r["id"])] = r
    return rows


def extract() -> None:
    import osmium
    want = set(C.BUS_RELATIONS)
    res = research_relations()
    if set(res) != want:
        raise SystemExit(f"the research note's city-bus relations differ from BUS_RELATIONS: {sorted(set(res) ^ want)}")
    rels = {}

    class R(osmium.SimpleHandler):
        def relation(self, r):
            if r.id in want:
                rels[r.id] = {"id": r.id, "version": r.version, "timestamp": str(r.timestamp), "tags": dict(r.tags),
                              "members": [[m.type, m.ref, m.role] for m in r.members]}
    R().apply_file(str(C.OSM_CLIP))
    missing = want - set(rels)
    if missing:
        raise SystemExit(f"relations missing from the OSM clip: {sorted(missing)}")
    for rid, r in rels.items():
        if r["version"] != int(res[rid]["version"]):
            raise SystemExit(f"relation {rid}: version {r['version']} in the clip, {res[rid]['version']} on 1 Dec 2026")
    way_ids = {m[1] for r in rels.values() for m in r["members"] if m[0] == "w"}
    ways = {}

    class W(osmium.SimpleHandler):
        def way(self, w):
            if w.id in way_ids:
                ways[w.id] = {"nodes": [n.ref for n in w.nodes], "tags": dict(w.tags)}
    W().apply_file(str(C.OSM_CLIP))
    node_ids = {m[1] for r in rels.values() for m in r["members"] if m[0] == "n"}
    node_ids |= {n for w in ways.values() for n in w["nodes"]}
    nodes = {}

    class N(osmium.SimpleHandler):
        def node(self, n):
            if n.id in node_ids:
                nodes[n.id] = (n.location.lon, n.location.lat, dict(n.tags))
    N().apply_file(str(C.OSM_CLIP))
    out = []
    for rid in sorted(rels):
        r = rels[rid]
        mem_ways, mem_stops, missing_refs = [], [], 0
        for k, (typ, ref, role) in enumerate(r["members"]):
            if typ == "w":
                w = ways.get(ref)
                if w is None or any(n not in nodes for n in w["nodes"]):
                    missing_refs += 1
                    continue
                coords = [[nodes[n][0], nodes[n][1]] for n in w["nodes"]]
                if role.startswith("platform"):
                    mem_stops.append({"member": k, "role": role, "osm": f"w{ref}", "kind": "platform_way",
                                      "name": w["tags"].get("name", ""),
                                      "lon": float(np.mean([c[0] for c in coords])),
                                      "lat": float(np.mean([c[1] for c in coords]))})
                else:
                    mem_ways.append({"member": k, "role": role, "id": ref, "nodes": w["nodes"], "coords": coords,
                                     "highway": w["tags"].get("highway", ""), "name": w["tags"].get("name", ""),
                                     "oneway": oneway_of(w["tags"])})
            elif typ == "n":
                if ref not in nodes:
                    missing_refs += 1
                    continue
                lon, lat, tg = nodes[ref]
                kind = tg.get("public_transport") if tg.get("public_transport") in STOP_TAGS else (
                    "bus_stop" if tg.get("highway") == "bus_stop" else "")
                mem_stops.append({"member": k, "role": role, "osm": f"n{ref}", "kind": kind,
                                  "name": tg.get("name", ""), "lon": lon, "lat": lat})
        out.append({"id": rid, "service": C.BUS_RELATIONS[rid], "version": r["version"], "timestamp": r["timestamp"],
                    "name": r["tags"].get("name", ""), "ref": r["tags"].get("ref", ""),
                    "network": r["tags"].get("network", ""), "opening_hours": r["tags"].get("opening_hours", ""),
                    "overpass_length_m": float(res[rid]["length_km"]) * 1000, "ways": mem_ways, "stops": mem_stops,
                    "members_missing_from_clip": missing_refs})
    C.write_json(RELATIONS_JSON, {
        "what": "A3: the four Bodetabek bus services' OSM route relations, read from the model's OSM clip",
        "osm_file": C.OSM_CLIP.name, "osm_data_to": C.OSM_CLIP_DATE,
        "versions_checked_against": "data/research-2026-12-01/model-v2/analysis/osm_routes_all.csv (Overpass, 1 Dec 2026)",
        "licence": "OpenStreetMap contributors, ODbL", "relations": out, "computed_utc": C.utc_now()})
    C.log(f"{len(out)} relations, {sum(len(r['ways']) for r in out)} ways, "
          f"{sum(len(r['stops']) for r in out)} stop members -> {RELATIONS_JSON}")


# --------------------------------------------------------------------------------------------- geometry -----------
def _xy(coords):
    from pyproj import Transformer
    t = Transformer.from_crs(4326, C.UTM, always_xy=True)
    a = np.asarray(coords, dtype=float).reshape(-1, 2)
    x, y = t.transform(a[:, 0], a[:, 1])
    return np.column_stack([x, y])


def assemble_path(ways: list) -> dict:
    """Chain member ways (each: nodes, coords [[lon,lat]...], highway) into one path in member order.

    A way joins the path where one of its ends (or, for a ring or a way the route enters part-way, any of its nodes) is
    the path's current end; otherwise the nearer end is joined by a straight line, reported as a gap.
    Returns lon/lat coords, the highway class of each segment, and the gaps (m).
    """
    ways = [w for w in ways if len(w["nodes"]) >= 2]
    if not ways:
        raise ValueError("no ways")
    seq_nodes, seq_coords, seq_hw, gaps = [], [], [], []

    def ends_of(w):
        return {w["nodes"][0], w["nodes"][-1]}

    first = ways[0]
    nodes, coords = list(first["nodes"]), list(first["coords"])
    if len(ways) > 1:
        nxt = ways[1]
        if nodes[0] in ends_of(nxt) and nodes[-1] not in ends_of(nxt):
            nodes, coords = nodes[::-1], coords[::-1]
        elif nodes[0] not in ends_of(nxt) and nodes[-1] not in ends_of(nxt) and not set(nodes) & set(nxt["nodes"]):
            xy, nx_ = _xy([coords[0], coords[-1]]), _xy([nxt["coords"][0], nxt["coords"][-1]])
            d_end = np.hypot(*(nx_ - xy[1]).T).min()
            d_start = np.hypot(*(nx_ - xy[0]).T).min()
            if d_start < d_end:
                nodes, coords = nodes[::-1], coords[::-1]
    seq_nodes += nodes
    seq_coords += coords
    seq_hw += [first["highway"]] * (len(nodes) - 1)
    for i in range(1, len(ways)):
        w = ways[i]
        wn, wc = list(w["nodes"]), list(w["coords"])
        end = seq_nodes[-1]
        nxt = ways[i + 1] if i + 1 < len(ways) else None
        ring = wn[0] == wn[-1]
        if not ring and wn[0] == end:
            part_n, part_c = wn, wc
        elif not ring and wn[-1] == end:
            part_n, part_c = wn[::-1], wc[::-1]
        elif end in wn:
            k = wn.index(end)
            if ring:                               # a roundabout: go round in its own direction to the exit
                body_n, body_c = wn[:-1], wc[:-1]
                m = len(body_n)
                order = [(k + j) % m for j in range(m + 1)]
                exits = [j for j, o in enumerate(order) if j > 0 and nxt is not None and body_n[o] in set(nxt["nodes"])]
                stop = exits[0] if exits else m
                part_n = [body_n[order[j]] for j in range(stop + 1)]
                part_c = [body_c[order[j]] for j in range(stop + 1)]
            else:                                  # entered part-way: leave by the end that meets the next way
                fwd_n, fwd_c = wn[k:], wc[k:]
                bwd_n, bwd_c = wn[:k + 1][::-1], wc[:k + 1][::-1]
                if nxt is not None and bwd_n[-1] in set(nxt["nodes"]) and fwd_n[-1] not in set(nxt["nodes"]):
                    part_n, part_c = bwd_n, bwd_c
                else:
                    part_n, part_c = fwd_n, fwd_c
        else:                                      # a break in the relation: bridge to the nearer end
            cur = _xy([seq_coords[-1]])[0]
            e2 = _xy([wc[0], wc[-1]])
            d = np.hypot(*(e2 - cur).T)
            if d[1] < d[0]:
                wn, wc = wn[::-1], wc[::-1]
            gaps.append(float(d.min()))
            seq_nodes.append(wn[0])
            seq_coords.append(wc[0])
            seq_hw.append("gap")
            part_n, part_c = wn, wc
        seq_nodes += part_n[1:]
        seq_coords += part_c[1:]
        seq_hw += [w["highway"]] * (len(part_n) - 1)
    xy = _xy(seq_coords)
    seg = np.hypot(*np.diff(xy, axis=0).T)
    return {"coords": np.asarray(seq_coords, dtype=float), "xy": xy, "seg_m": seg, "highway": seq_hw,
            "cum_m": np.r_[0.0, np.cumsum(seg)], "gaps_m": gaps}


def service_stops(stops: list) -> list:
    """Mapped stops in service order (entry-only first, exit-only last), consecutive ones within 50 m merged."""
    mapped = [dict(s) for s in stops if s.get("kind")]
    first = [s for s in mapped if s["role"].endswith("entry_only")]
    last = [s for s in mapped if s["role"].endswith("exit_only")]
    mid = [s for s in mapped if not (s["role"].endswith("entry_only") or s["role"].endswith("exit_only"))]
    seq = first + mid + last
    if not seq:
        return []
    xy = _xy([[s["lon"], s["lat"]] for s in seq])
    out = []
    for s, p in zip(seq, xy):
        if out and float(np.hypot(*(p - out[-1]["_xy"]))) < MERGE_M:
            if out[-1]["kind"] != "stop_position" and s["kind"] == "stop_position":
                out[-1].update(osm=s["osm"], kind=s["kind"], lon=s["lon"], lat=s["lat"], _xy=p,
                               name=s["name"] or out[-1]["name"])
            out[-1]["merged"] += 1
            continue
        out.append({**s, "_xy": p, "merged": 1})
    return out


def member_graph(ways: list) -> dict:
    """The relation's member ways as a graph: directed (one-way tags) and undirected, short mapping breaks joined."""
    import scipy.sparse as sp
    from scipy.sparse.csgraph import connected_components
    from scipy.spatial import cKDTree
    ids, ll = {}, []
    for w in ways:
        for n, c in zip(w["nodes"], w["coords"]):
            if n not in ids:
                ids[n] = len(ids)
                ll.append(c)
    ll = np.asarray(ll, dtype=float)
    xy = _xy(ll)
    n = len(ids)
    du, dv, uu, uv, hw = [], [], [], [], {}
    for w in ways:
        idx = [ids[x] for x in w["nodes"]]
        ow = w.get("oneway", 0)
        for a, b in zip(idx, idx[1:]):
            if a == b:
                continue
            uu.append(a)
            uv.append(b)
            hw[(a, b)] = hw[(b, a)] = w["highway"]
            if ow >= 0:
                du.append(a)
                dv.append(b)
            if ow <= 0:
                du.append(b)
                dv.append(a)
    joins = []
    tree = cKDTree(xy)
    while True:                                          # mapping breaks: a dead end within 50 m of another piece
        A = sp.coo_matrix((np.ones(len(uu)), (uu, uv)), shape=(n, n)).tocsr()
        ncomp, lab = connected_components(A, directed=False)
        if ncomp == 1:
            break
        deg = np.asarray((A + A.T).astype(bool).sum(1)).ravel()
        best = None
        for de in np.nonzero(deg == 1)[0]:
            dd, ii = tree.query(xy[de], k=min(n, 64))
            for dist_, j in zip(np.atleast_1d(dd), np.atleast_1d(ii)):
                if lab[j] != lab[de]:
                    if dist_ <= JOIN_M and (best is None or dist_ < best[0]):
                        best = (float(dist_), int(de), int(j))
                    break
        if best is None:
            break
        joins.append(best[0])
        uu.append(best[1])
        uv.append(best[2])
        du += [best[1], best[2]]
        dv += [best[2], best[1]]
        hw[(best[1], best[2])] = hw[(best[2], best[1])] = "join"

    def csr(u, v):
        u, v = np.asarray(u), np.asarray(v)
        w = np.hypot(*(xy[u] - xy[v]).T)
        order = np.lexsort((w, v, u))                    # a pair listed twice keeps one link (csr would sum them)
        u, v, w = u[order], v[order], w[order]
        keep = np.r_[True, (u[1:] != u[:-1]) | (v[1:] != v[:-1])]
        return sp.csr_matrix((np.maximum(w[keep], 1e-6), (u[keep], v[keep])), shape=(n, n))
    return {"ids": ids, "ll": ll, "xy": xy, "tree": tree, "directed": csr(du, dv), "undirected": csr(uu + uv, uv + uu),
            "hw": hw, "joins": joins}


def _shortest(G, a: int, b: int):
    from scipy.sparse.csgraph import dijkstra
    dist, pred = dijkstra(G, directed=True, indices=a, return_predecessors=True)
    if not np.isfinite(dist[b]):
        return None
    seq = [b]
    while seq[-1] != a:
        seq.append(int(pred[seq[-1]]))
    return seq[::-1]


def _project_all(pxy: np.ndarray, cum: np.ndarray, p: np.ndarray):
    """Nearest point of the whole path to p: (distance along the path, offset)."""
    a, b = pxy[:-1], pxy[1:]
    ab = b - a
    L2 = (ab ** 2).sum(1)
    t = np.clip(np.where(L2 > 0, ((p - a) * ab).sum(1) / np.where(L2 > 0, L2, 1), 0.0), 0.0, 1.0)
    q = a + ab * t[:, None]
    d = np.hypot(*(q - p).T)
    j = int(d.argmin())
    return float(cum[j] + t[j] * (cum[j + 1] - cum[j])), float(d[j])


def terminal_path(ways: list, stops: list) -> tuple:
    """The bus's path from its first stop to its last through the relation's own member ways, and its stops on it.

    The path follows the member ways' one-way tags where they connect the two ends (else ignores them). Every mapped
    stop is placed at its nearest point on the path and the stops are ordered along it; a stop more than 200 m from the
    path is left out (reported), and consecutive stops within 50 m along it are one stop.
    """
    g = member_graph(ways)
    ids, xy, ll = g["ids"], g["xy"], g["ll"]

    def node_of(s):
        nid = int(s["osm"][1:]) if s["osm"].startswith("n") else None
        if nid is not None and nid in ids:
            return ids[nid]
        return int(g["tree"].query(s["_xy"])[1])
    a, b = node_of(stops[0]), node_of(stops[-1])
    seq, rule, gaps = _shortest(g["directed"], a, b), "one-way tags kept", []
    if seq is None:
        seq, rule = _shortest(g["undirected"], a, b), "one-way tags ignored (the directed ways do not connect)"
    if seq is None:
        seq, rule = [a, b], "no connection through the member ways: a straight line"
        gaps.append(float(np.hypot(*(xy[b] - xy[a]))))
    pxy = xy[seq]
    seg = np.hypot(*np.diff(pxy, axis=0).T)
    cum = np.r_[0.0, np.cumsum(seg)]
    hw_seq = [g["hw"].get((x, y), "gap") for x, y in zip(seq, seq[1:])]
    path = {"coords": ll[seq], "xy": pxy, "seg_m": seg, "highway": hw_seq, "cum_m": cum, "gaps_m": gaps,
            "joins_m": g["joins"], "rule": rule}
    placed, dropped = [], []
    for k, s in enumerate(stops):
        along, off = (0.0, 0.0) if k == 0 else (float(cum[-1]), 0.0) if k == len(stops) - 1 else \
            _project_all(pxy, cum, s["_xy"])
        if off > DROP_M:
            dropped.append({"name": s["name"], "osm": s["osm"], "offset_m": round(off, 1)})
            continue
        placed.append((along, k, off, s))
    member_rank = [k for _, k, _, _ in placed]
    placed.sort(key=lambda x: (x[0], x[1]))
    reordered = [k for _, k, _, _ in placed] != member_rank
    out = []
    for along, _, off, s in placed:
        if out and along - out[-1]["along_m"] < MERGE_M and len(out) > 0:
            if out[-1]["kind"] != "stop_position" and s["kind"] == "stop_position" and out[-1]["along_m"] > 0:
                out[-1].update(osm=s["osm"], kind=s["kind"], name=s["name"] or out[-1]["name"])
            out[-1]["merged"] += s["merged"]
            if along >= cum[-1] - 1e-6:                  # the last stop stays at the path's end
                out[-1]["along_m"] = float(cum[-1])
            continue
        out.append({"along_m": along, "offset_m": off, "osm": s["osm"], "kind": s["kind"], "name": s["name"],
                    "source": "mapped", "merged": s["merged"]})
    for s in out:                                       # the stop's position on the path itself
        j = int(np.clip(np.searchsorted(cum, s["along_m"], side="right") - 1, 0, len(cum) - 2))
        f = 0.0 if cum[j + 1] == cum[j] else (s["along_m"] - cum[j]) / (cum[j + 1] - cum[j])
        lonlat = path["coords"][j] + f * (path["coords"][j + 1] - path["coords"][j])
        s["lon"], s["lat"] = float(lonlat[0]), float(lonlat[1])
    path["dropped_stops"] = dropped
    path["reordered"] = reordered
    return path, out


def every_500m(path: dict) -> list:
    """A3: a route with no mapped stops gets one every 500 m along it (from its start, and one at its end)."""
    cum = path["cum_m"]
    total = float(cum[-1])
    marks = list(np.arange(0.0, total, C.BUS_STOP_SPACING_M))
    if total - marks[-1] > 1.0:
        marks.append(total)
    out = []
    for m in marks:
        j = int(np.clip(np.searchsorted(cum, m, side="right") - 1, 0, len(cum) - 2))
        f = 0.0 if cum[j + 1] == cum[j] else (m - cum[j]) / (cum[j + 1] - cum[j])
        lonlat = path["coords"][j] + f * (path["coords"][j + 1] - path["coords"][j])
        out.append({"along_m": float(m), "offset_m": 0.0, "osm": "", "kind": "every_500m", "name": "",
                    "source": "every_500m", "merged": 1, "lon": float(lonlat[0]), "lat": float(lonlat[1])})
    return out


def match_in_order(cands: list, skip_cost: float = 10 * DROP_M) -> dict:
    """cands[k]: the passes (along, offset) of stop k. Returns {k: (along, offset)} for the kept stops: passes in
    non-decreasing order along the path, least total offset, each left-out stop costing skip_cost."""
    K = len(cands)
    INF = float("inf")
    cost = [[INF] * len(c) for c in cands]
    back = [[None] * len(c) for c in cands]
    for k in range(K):
        for c, (al, off) in enumerate(cands[k]):
            best, arg = skip_cost * k + off, None                  # every earlier stop left out
            for j in range(k):
                for cj, (alj, _) in enumerate(cands[j]):
                    if alj <= al + 1e-6 and cost[j][cj] < INF:
                        v = cost[j][cj] + skip_cost * (k - j - 1) + off
                        if v < best:
                            best, arg = v, (j, cj)
            cost[k][c], back[k][c] = best, arg
    best, end = skip_cost * K, None
    for k in range(K):
        for c in range(len(cands[k])):
            v = cost[k][c] + skip_cost * (K - 1 - k)
            if v < best:
                best, end = v, (k, c)
    out = {}
    while end is not None:
        k, c = end
        out[k] = cands[k][c]
        end = back[k][c]
    return out


def chain_stops(chain: dict, stops: list) -> tuple:
    """Stops in service order matched along the chained path: each at its nearest pass after the previous stop.

    A stop's passes are the stretches of the chain within 200 m of it (a round trip passes most stops twice). The passes
    are chosen in order along the chain so that their total distance from the stops is least (dynamic programming); a
    stop with no pass after the previous one is left out (reported). The bus runs from the first stop to the last.
    """
    xy, cum = chain["xy"], chain["cum_m"]
    a, b = xy[:-1], xy[1:]
    ab = b - a
    L2 = (ab ** 2).sum(1)
    cands = []
    for s in stops:
        p = s["_xy"]
        t = np.clip(np.where(L2 > 0, ((p - a) * ab).sum(1) / np.where(L2 > 0, L2, 1), 0.0), 0.0, 1.0)
        d = np.hypot(*(a + ab * t[:, None] - p).T)
        along = cum[:-1] + t * (cum[1:] - cum[:-1])
        near = np.nonzero(d <= DROP_M)[0]
        groups, cur = [], []
        for j in near:                                   # one pass = a run of near segments
            if cur and along[j] - along[cur[-1]] > 2 * DROP_M:
                groups.append(cur)
                cur = []
            cur.append(j)
        if cur:
            groups.append(cur)
        cands.append([(float(along[g[int(np.argmin(d[g]))]]), float(d[g].min())) for g in groups])
    chosen = match_in_order(cands)
    if not chosen:
        raise ValueError("no stop on the chain")
    dropped = [{"name": s["name"], "osm": s["osm"]} for k, s in enumerate(stops) if k not in chosen]
    first = min(v[0] for v in chosen.values())
    last = max(v[0] for v in chosen.values())
    j0 = int(np.clip(np.searchsorted(cum, first, side="right") - 1, 0, len(cum) - 2))
    j1 = int(np.clip(np.searchsorted(cum, last, side="left"), 1, len(cum) - 1))
    # the bus's path: from the first stop's point to the last stop's point along the chain
    def point_at(al):
        j = int(np.clip(np.searchsorted(cum, al, side="right") - 1, 0, len(cum) - 2))
        f = 0.0 if cum[j + 1] == cum[j] else (al - cum[j]) / (cum[j + 1] - cum[j])
        return j, chain["coords"][j] + f * (chain["coords"][j + 1] - chain["coords"][j])
    _, ll0 = point_at(first)
    _, ll1 = point_at(last)
    ll = np.vstack([ll0, chain["coords"][j0 + 1:j1], ll1])
    hw = [chain["highway"][j0]] + list(chain["highway"][j0 + 1:j1]) + ([chain["highway"][j1 - 1]] if j1 > j0 + 1 else [])
    pxy = _xy(ll)
    seg = np.hypot(*np.diff(pxy, axis=0).T)
    pcum = np.r_[0.0, np.cumsum(seg)]
    path = {"coords": ll, "xy": pxy, "seg_m": seg, "highway": hw[:len(seg)], "cum_m": pcum,
            "gaps_m": chain["gaps_m"], "joins_m": [], "rule": "member order, stops matched along it",
            "dropped_stops": dropped, "reordered": False}
    out = []
    for k in sorted(chosen, key=lambda q: (chosen[q][0], q)):
        al, off = chosen[k]
        s = stops[k]
        along = float(np.clip(al - first, 0.0, pcum[-1]))
        if out and along - out[-1]["along_m"] < MERGE_M:
            if out[-1]["kind"] != "stop_position" and s["kind"] == "stop_position" and out[-1]["along_m"] > 0:
                out[-1].update(osm=s["osm"], kind=s["kind"], name=s["name"] or out[-1]["name"])
            out[-1]["merged"] += s["merged"]
            continue
        out.append({"along_m": along, "offset_m": off, "osm": s["osm"], "kind": s["kind"], "name": s["name"],
                    "source": "mapped", "merged": s["merged"]})
    out[-1]["along_m"] = float(pcum[-1]) if pcum[-1] - out[-1]["along_m"] < 1.0 else out[-1]["along_m"]
    for s in out:
        j = int(np.clip(np.searchsorted(pcum, s["along_m"], side="right") - 1, 0, len(pcum) - 2))
        f = 0.0 if pcum[j + 1] == pcum[j] else (s["along_m"] - pcum[j]) / (pcum[j + 1] - pcum[j])
        lonlat = ll[j] + f * (ll[j + 1] - ll[j])
        s["lon"], s["lat"] = float(lonlat[0]), float(lonlat[1])
    return path, out


def route_geometry(rel: dict) -> tuple:
    """Rule 1: the ways chained in member order when no break between two ways exceeds 50 m, stops matched along it.
    Rule 2 (a break over 50 m: the ways are listed out of order): the shortest way through the member ways from the
    first terminal to the last, stops placed on it. No mapped stops: one every 500 m along the chained ways."""
    stops = service_stops(rel["stops"])
    chain = assemble_path(rel["ways"])
    if len(stops) < 2:
        chain["rule"], chain["dropped_stops"], chain["reordered"], chain["joins_m"] = "every 500 m", [], False, []
        return chain, every_500m(chain)
    if max(chain["gaps_m"], default=0.0) <= JOIN_M:
        return chain_stops(chain, stops)
    path, out = terminal_path(rel["ways"], stops)
    path["rule"] = "ways out of order: first to last terminal through the member ways; " + path["rule"]
    return path, out


# ------------------------------------------------------------------------------------------ running times ----------
def _seg_in_city(path: dict) -> np.ndarray:
    from acc_roads import dki_mask
    m, w0, n0, res = dki_mask()
    c = path["coords"]
    mid = (c[:-1] + c[1:]) / 2
    col = np.clip(((mid[:, 0] - w0) / res).astype(int), 0, m.shape[1] - 1)
    row = np.clip(((n0 - mid[:, 1]) / res).astype(int), 0, m.shape[0] - 1)
    return m[row, col].astype(bool)


def running_minutes(path: dict, along_m: np.ndarray, rule: dict, hour: int, speeds=None, in_city=None,
                    stop_xy=None) -> np.ndarray:
    """Minutes from the first stop to each stop, by the owner's running-speed rule (acc_common.BUS_RUNNING_SPEED):
    "kmh" along the mapped path; "dt7" the car speed of each road's class and area at the hour, along the path;
    "kmh_stop_to_stop" over the straight lines from stop to stop (stop_xy, metres), as TransJakarta's speed is measured."""
    if rule is None:
        raise SystemExit("A3 does not set the buses' running speed: acc_common.BUS_RUNNING_SPEED must be fixed by the "
                         "owner, by amendment, before this timetable is built")
    cum = path["cum_m"]
    if rule.get("rule") == "kmh":
        v = float(rule["kmh"]) * 1000 / 60
        t_cum = cum / v
    elif rule.get("rule") == "kmh_stop_to_stop":
        v = float(rule["kmh"]) * 1000 / 60
        legs = np.hypot(*np.diff(np.asarray(stop_xy, dtype=float), axis=0).T)
        return np.r_[0.0, np.cumsum(legs)] / v
    elif rule.get("rule") == "dt7":
        sp = speeds[hour]                                     # (mw_city, mw_metro, oth_city, oth_metro) car km/h
        mw = np.array([h in ("motorway", "motorway_link") for h in path["highway"]])
        kmh = np.where(mw, np.where(in_city, sp[0], sp[1]), np.where(in_city, sp[2], sp[3]))
        t_cum = np.r_[0.0, np.cumsum(path["seg_m"] / (kmh * 1000 / 60))]
    else:
        raise SystemExit(f"unknown running-speed rule {rule!r}")
    t = np.interp(along_m, cum, t_cum)
    return t - t[0]


# ------------------------------------------------------------------------------------------------- GTFS -----------
def hms(sec: float) -> str:
    sec = int(round(sec))
    return f"{sec // 3600:02d}:{sec % 3600 // 60:02d}:{sec % 60:02d}"


def build_routes(rel_doc: dict) -> list:
    routes = []
    for r in rel_doc["relations"]:
        path, stops = route_geometry(r)
        if len(stops) < 2:
            raise SystemExit(f"relation {r['id']}: fewer than two stops")
        routes.append({"rel": r, "path": path, "stops": stops})
    return routes


def write_gtfs(routes: list, assumed_headway: int, rule: dict, out: Path, speeds=None) -> dict:
    """One frequency-based GTFS feed of the four services (local only, never published)."""
    h0, h1 = (int(x.split(":")[0]) for x in C.BUS_SERVICE_HOURS)
    blocks = [(h, h + 1) for h in range(h0, h1)] if rule.get("rule") == "dt7" else [(h0, h1)]
    agencies, stops_rows, routes_rows, trips_rows, st_rows, fq_rows = {}, [], [], [], [], []
    summary = []
    for R in routes:
        r, path, stops = R["rel"], R["path"], R["stops"]
        svc = r["service"]
        agencies[slug(svc)] = svc
        rid = f"{ROUTE_PREFIX}{slug(svc)}_{slug(r['ref'] or 'x')}_{r['id']}"
        routes_rows.append([rid, slug(svc), r["ref"], r["name"], "3", svc])
        for k, s in enumerate(stops):
            stops_rows.append([f"{ROUTE_PREFIX}{r['id']}_{k:02d}", s["name"] or f"{svc} {r['ref']} {k + 1}",
                               f"{s['lat']:.7f}", f"{s['lon']:.7f}"])
        along = np.array([s["along_m"] for s in stops])
        stop_xy = _xy([[s["lon"], s["lat"]] for s in stops])
        in_city = _seg_in_city(path) if rule.get("rule") == "dt7" else None
        hw = headway_min(svc, assumed_headway)
        for a, b in blocks:
            tid = f"{rid}_h{a:02d}"
            mins = running_minutes(path, along, rule, a, speeds=speeds, in_city=in_city, stop_xy=stop_xy)
            trips_rows.append([rid, "A3DAY", tid, stops[-1]["name"] or r["name"], "0"])
            for k, m in enumerate(mins):
                t = hms(a * 3600 + 60 * m)
                st_rows.append([tid, t, t, f"{ROUTE_PREFIX}{r['id']}_{k:02d}", str(k + 1)])
            fq_rows.append([tid, f"{a:02d}:00:00", f"{b:02d}:00:00", str(int(hw * 60)), "0"])
        summary.append({"relation": r["id"], "service": svc, "ref": r["ref"], "name": r["name"], "route_id": rid,
                        "version": r["version"], "path_km": round(float(path["cum_m"][-1]) / 1000, 2),
                        "overpass_length_km": round(r["overpass_length_m"] / 1000, 2),
                        "gaps_m": [round(g, 1) for g in path["gaps_m"]],
                        "joins_m": [round(g, 1) for g in path.get("joins_m", [])], "stops": len(stops),
                        "stop_source": stops[0]["source"],
                        "stop_offset_m_max": round(max(s["offset_m"] for s in stops), 1),
                        "headway_min": hw, "fare_rp": fare_rp(svc)})
    files = {
        "agency.txt": [["agency_id", "agency_name", "agency_url", "agency_timezone"]]
        + [[k, v, "https://example.invalid", "Asia/Jakarta"] for k, v in sorted(agencies.items())],
        "stops.txt": [["stop_id", "stop_name", "stop_lat", "stop_lon"]] + stops_rows,
        "routes.txt": [["route_id", "agency_id", "route_short_name", "route_long_name", "route_type", "route_desc"]]
        + routes_rows,
        "trips.txt": [["route_id", "service_id", "trip_id", "trip_headsign", "direction_id"]] + trips_rows,
        "stop_times.txt": [["trip_id", "arrival_time", "departure_time", "stop_id", "stop_sequence"]] + st_rows,
        "frequencies.txt": [["trip_id", "start_time", "end_time", "headway_secs", "exact_times"]] + fq_rows,
        "calendar.txt": [["service_id", "monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday",
                          "start_date", "end_date"], ["A3DAY", "1", "1", "1", "1", "1", "1", "1", "20250101", "20271231"]],
    }
    out.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        for name, rows in files.items():
            buf = io.StringIO()
            csv.writer(buf, lineterminator="\n").writerows(rows)
            z.writestr(name, buf.getvalue())
    return {"routes": summary, "file": out.name}


def tj_mixed_traffic_speed(feed=None, date=None) -> dict:
    """The low bound's speed: the median, over TransJakarta's bus trips that run on the service day outside the BRT
    corridors (route_desc not BRT; the Mikrotrans minibuses left out: acc_common.TJ_NOT_MIXED_TRAFFIC), of each trip's
    speed measured stop to stop: the straight lines between its consecutive stops, summed, over its scheduled time
    from first stop to last. Also the same median over the trips running at hh:30 of each hour 04-21."""
    import acc_stops as S

    def secs(x):
        try:
            h, m, q = (int(v) for v in str(x).split(":"))
            return h * 3600 + m * 60 + q
        except ValueError:
            return np.nan
    g = S.read_gtfs(feed or C.TJ_GTFS)
    act = S.active_services(g, date or C.SERVICE_DATE)
    tr = g["trips"][g["trips"].service_id.isin(act)].merge(g["routes"][["route_id", "route_desc"]], on="route_id")
    tr = tr[~tr.route_desc.isin(C.TJ_NOT_MIXED_TRAFFIC)]
    st = g["stop_times"][g["stop_times"].trip_id.isin(tr.trip_id)].copy()
    st["seq"] = st.stop_sequence.astype(int)
    st = st.merge(g["stops"][["stop_id", "stop_lat", "stop_lon"]], on="stop_id").sort_values(["trip_id", "seq"])
    rows = {}
    for tid, grp in st.groupby("trip_id"):
        la, lo = grp.stop_lat.astype(float).values, grp.stop_lon.astype(float).values
        km = float(C.haversine_m(la[:-1], lo[:-1], la[1:], lo[1:]).sum()) / 1000
        t0 = secs(grp.departure_time.iat[0]) if grp.departure_time.iat[0] else secs(grp.arrival_time.iat[0])
        t1 = secs(grp.arrival_time.iat[-1]) if grp.arrival_time.iat[-1] else secs(grp.departure_time.iat[-1])
        if np.isfinite(t0) and np.isfinite(t1) and t1 > t0 and km > 0:
            rows[tid] = km / ((t1 - t0) / 3600)
    v = pd.Series(rows)
    fq = g["frequencies"]
    a, b = fq.start_time.map(secs), fq.end_time.map(secs)
    by_hour = {}
    for h in range(4, 22):
        run = set(fq.trip_id[(a <= h * 3600 + 1800) & (b > h * 3600 + 1800)])
        vh = v[v.index.isin(run)]
        by_hour[h] = {"median_kmh": round(float(vh.median()), 3) if len(vh) else None, "trips": int(len(vh))}
    med = float(v.median())
    # "differs by hour": an hour's median more than 1% from the all-day one (each trip keeps one timetable all day, so
    # the hourly medians move only with which trips run)
    differs = any(x["median_kmh"] is not None and abs(x["median_kmh"] - med) > TJ_HOURLY_TOLERANCE * med
                  for x in by_hour.values())
    return {"median_kmh": med, "trips": int(len(v)),
            "trips_by_type": tr[tr.trip_id.isin(v.index)].route_desc.value_counts().to_dict(),
            "p25_kmh": float(v.quantile(.25)), "p75_kmh": float(v.quantile(.75)), "by_hour": by_hour,
            "differs_by_hour": bool(differs), "hourly_tolerance": TJ_HOURLY_TOLERANCE,
            "left_out": list(C.TJ_NOT_MIXED_TRAFFIC)}


def speed_rules() -> dict:
    """The settled speed and the two bounds, as rules running_minutes takes."""
    if C.BUS_RUNNING_SPEED is None:
        raise SystemExit("A3 does not set the buses' running speed: acc_common.BUS_RUNNING_SPEED must be fixed by the "
                         "owner, by amendment, before this timetable is built")
    tj = tj_mixed_traffic_speed()
    if tj["differs_by_hour"]:
        raise SystemExit("TransJakarta's mixed-traffic median differs by hour: use it by hour (not built)")
    return {"settled": C.BUS_RUNNING_SPEED, "fast": C.BUS_RUNNING_SPEED_BOUNDS["fast"],
            "slow": {"rule": "kmh_stop_to_stop", "kmh": tj["median_kmh"], "from": "tj_mixed_traffic"}}, tj


def gtfs() -> None:
    rules, tj = speed_rules()
    doc = json.loads(RELATIONS_JSON.read_text())
    routes = build_routes(doc)
    from acc_roads import speeds_kmh
    speeds = speeds_kmh()
    out = {}
    for variant, (assumed, speed) in VARIANTS.items():
        out[variant] = write_gtfs(routes, assumed, rules[speed], bus_gtfs_path(variant), speeds=speeds)
        out[variant]["running_speed"] = rules[speed]
        C.log(f"bus feed {variant}: {bus_gtfs_path(variant).name} ({rules[speed]})")
    C.write_json(OUT / "bus_summary.json", {
        "variants": out, "running_speed_rules": rules, "tj_mixed_traffic_speed": tj,
        "service_hours": C.BUS_SERVICE_HOURS,
        "kab_bogor_electric_bus": "A3's 30 minutes applies to no route: the bus has no OSM route relation",
        "osm": doc["osm_file"], "computed_utc": C.utc_now()})


if __name__ == "__main__":
    {"extract": extract, "gtfs": gtfs}[sys.argv[1]]()
