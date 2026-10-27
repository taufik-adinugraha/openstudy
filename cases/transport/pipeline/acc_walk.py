"""M-A distance: the walk along the OSM network from each population cell's centre to the nearest frequent stop.

    flock ~/locks/heavy.lock python3 -I acc_walk.py     # ~1 GB peak; writes data/acc/walk_<grid>.parquet

Walking network (D-T5): ways of the /transit/ routing clip (OSM, ODbL) with a highway tag a pedestrian may use:
footway, path, pedestrian, steps, living_street, residential, service, unclassified, tertiary, secondary, primary,
trunk (and their links), track, road, cycleway, corridor, platform, bridleway. Left out: motorway and motorway_link
(toll roads), busway, bus_guideway, construction, proposed, raceway, any way tagged foot=no, access=no without a foot
permission, or motorroad=yes without one. access=private is kept: residents walk out of their own estates.
Ways cut at the box edge (osmium extract -s simple) are split at the missing node.

Distance = straight line from the cell centre to its nearest network node + network distance from that node to the
nearest frequent stop, where each stop enters the network at its own nearest node plus its straight-line offset.
Only the largest connected piece of the network is used for snapping, so a cell never lands on an isolated fragment.
One Dijkstra from a virtual source joined to every frequent stop gives every node its distance (cut at 1.5 km).
"""
from __future__ import annotations

import array
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import acc_common as C  # noqa: E402

WALK = {"footway", "path", "pedestrian", "steps", "living_street", "residential", "service", "unclassified",
        "tertiary", "tertiary_link", "secondary", "secondary_link", "primary", "primary_link", "trunk", "trunk_link",
        "track", "road", "cycleway", "corridor", "platform", "bridleway"}
FOOT_OK = {"yes", "designated", "permissive", "official"}
LIMIT_M = 1500.0


def read_walk_ways(pbf: Path):
    import osmium

    class H(osmium.SimpleHandler):
        def __init__(self):
            super().__init__()
            self.ids, self.lon, self.lat = array.array("q"), array.array("d"), array.array("d")
            self.starts = array.array("q")

        def way(self, w):
            t = w.tags
            hw = t.get("highway")
            if hw not in WALK:
                return
            foot = t.get("foot")
            if foot == "no":
                return
            if t.get("access") == "no" and foot not in FOOT_OK:
                return
            if t.get("motorroad") == "yes" and foot not in FOOT_OK:
                return
            new = True
            for n in w.nodes:
                loc = n.location
                if not loc.valid():
                    new = True
                    continue
                if new:
                    self.starts.append(len(self.ids))
                    new = False
                self.ids.append(n.ref)
                self.lon.append(loc.lon)
                self.lat.append(loc.lat)

    h = H()
    h.apply_file(str(pbf), locations=True, idx="flex_mem")
    ids = np.frombuffer(h.ids, dtype=np.int64).copy()
    lon = np.frombuffer(h.lon, dtype=np.float64).copy()
    lat = np.frombuffer(h.lat, dtype=np.float64).copy()
    starts = np.frombuffer(h.starts, dtype=np.int64).copy()
    return ids, lon, lat, starts


def build_graph(ids, lon, lat, starts):
    import scipy.sparse as sp
    uid, inv = np.unique(ids, return_inverse=True)
    n = len(uid)
    nlon = np.zeros(n)
    nlat = np.zeros(n)
    nlon[inv] = lon
    nlat[inv] = lat
    brk = np.zeros(len(ids), dtype=bool)
    brk[starts] = True                       # position k starts a segment -> no edge (k-1, k)
    k = np.nonzero(~brk[1:])[0]              # edges (k, k+1)
    a, b = inv[k], inv[k + 1]
    keep = a != b
    a, b = a[keep], b[keep]
    w = C.haversine_m(nlat[a], nlon[a], nlat[b], nlon[b])
    lo, hi = np.minimum(a, b), np.maximum(a, b)
    order = np.lexsort((w, hi, lo))
    lo, hi, w = lo[order], hi[order], w[order]
    first = np.ones(len(lo), dtype=bool)
    first[1:] = (lo[1:] != lo[:-1]) | (hi[1:] != hi[:-1])
    lo, hi, w = lo[first], hi[first], np.maximum(w[first], 0.01)
    g = sp.coo_matrix((w, (lo, hi)), shape=(n + 1, n + 1)).tocsr()       # +1: the virtual source
    return g, nlon, nlat


def main() -> None:
    from pyproj import Transformer
    from scipy.sparse.csgraph import connected_components, dijkstra
    from scipy.spatial import cKDTree
    import scipy.sparse as sp

    C.log("reading walkable ways")
    ids, lon, lat, starts = read_walk_ways(C.OSM_ROUTING)
    g, nlon, nlat = build_graph(ids, lon, lat, starts)
    del ids, lon, lat, starts
    n = len(nlon)
    ncomp, lab = connected_components(g[:n, :n], directed=False)
    big = np.bincount(lab).argmax()
    in_big = lab == big
    C.log(f"walk graph: {n:,} nodes, {g.nnz:,} edges; largest piece {in_big.sum():,} nodes of {ncomp:,} pieces")
    to_utm = Transformer.from_crs(4326, C.UTM, always_xy=True)
    x, y = to_utm.transform(nlon, nlat)
    big_idx = np.nonzero(in_big)[0]
    tree = cKDTree(np.column_stack([x[big_idx], y[big_idx]]))

    stops = pd.read_parquet(C.WORK / "stops.parquet")
    fr = stops[stops.frequent]
    sx, sy = to_utm.transform(fr.lon.values, fr.lat.values)
    sd, si = tree.query(np.column_stack([sx, sy]))
    snode = big_idx[si]
    # virtual source n -> each frequent stop's node, weight = the stop's straight-line offset (min over stops)
    off = pd.DataFrame({"node": snode, "d": sd}).groupby("node").d.min()
    src_edges = sp.coo_matrix((np.maximum(off.values, 0.01), (np.full(len(off), n), off.index.values)),
                              shape=(n + 1, n + 1)).tocsr()
    G = (g + src_edges).tocsr()
    C.log(f"frequent stops: {len(fr):,} -> {len(off):,} entry nodes; median offset {np.median(sd):.0f} m")
    dist = dijkstra(G, directed=False, indices=n, limit=LIMIT_M)
    dist = dist[:n]
    summary = {}
    for grid in ("worldpop", "ghspop"):
        cells = pd.read_parquet(C.WORK / f"cells_{grid}.parquet")
        cx, cy = to_utm.transform(cells.lon.values, cells.lat.values)
        cd, ci = tree.query(np.column_stack([cx, cy]))
        dn = cd + dist[big_idx[ci]]
        out = pd.DataFrame({"d_walk_frequent_m": np.where(np.isfinite(dn), dn, np.inf).astype("float32"),
                            "snap_m": cd.astype("float32")})
        out.to_parquet(C.WORK / f"walk_{grid}.parquet", index=False)
        summary[grid] = {"cells": int(len(cells)), "median_snap_m": float(np.median(cd)),
                         "cells_snap_over_200m": int((cd > 200).sum())}
        C.log(grid, summary[grid])
    C.write_json(C.WORK / "walk_summary.json", {
        "nodes": int(n), "edges": int(g.nnz), "largest_piece_nodes": int(in_big.sum()), "pieces": int(ncomp),
        "frequent_stops": int(len(fr)), "frequent_entry_nodes": int(len(off)),
        "stop_offset_m": {"median": float(np.median(sd)), "p95": float(np.percentile(sd, 95)), "max": float(sd.max())},
        "grids": summary, "osm_file": C.OSM_ROUTING.name, "computed_utc": C.utc_now()})


if __name__ == "__main__":
    main()
