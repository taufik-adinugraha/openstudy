"""M-B motorbike and car: shortest time on the OSM roads at D-T7 speeds; distance and tolls for M-C; delay for M-E.

    python3 -I acc_roads.py build                             # road graph -> data/acc/roads_graph.npz
    flock ~/locks/heavy.lock python3 -I acc_roads.py route_a  # (a) trips -> data/acc/roads_a.parquet
    flock ~/locks/heavy.lock python3 -I acc_roads.py route_b  # (b) finder -> data/acc/roads_b.parquet

Speeds (D-T7), from the TomTom 2025 record (data/records/tomtom_2025.json, credited "TomTom Traffic Index, TomTom
International BV"):
  free flow: OSM motorway/motorway_link -> TomTom's highway free-flow speed; every other road -> its non-highway
    free-flow speed; the city figure for a road inside DKI Jakarta, the metro figure outside (edge midpoint decides).
  in hour h: free flow / (1 + congestion). TomTom's hour-by-hour profile exists for all roads only, so a class's
    congestion in hour h = the all-roads value for Wednesday h x (the class's all-day congestion / all roads' all-day
    congestion). (TomTom's class "am"/"pm" figures are peak-period summaries, not an hourly series.)
  motorbikes: no motorway, motorway_link or toll=yes way; on other roads k x the car speed (k = 1.25; 1.0 and 1.5 as
    the sensitivity). One path serves every k (all its edges scale alike).
  ends: 5 min at each end for a motorbike, 10 for a car, added to the in-vehicle time.
Each trip is timed at its departure hour for the whole trip (D-T7, "timed at the hour each leaves"); the free-flow
time is the free-flow shortest path. One-way restrictions are kept; turn restrictions and the odd-even plate rule are
not modelled. Points snap to the nearest node of the largest strongly connected part of each mode's graph.

Tolls (cars; A1, BPJT tables of Nov 2025, golongan I): open roads charged once per entry (Dalam Kota incl. the CMNP
harbour roads 11,000; JORR incl. Akses Tanjung Priok 17,000; Jagorawi 7,500; Jakarta-Tangerang 8,500; Sedyatmo
8,500; Depok-Antasari 13,500; single-tariff roads Kelapa Gading-Pulogebang 22,000 and Pondok Aren-Serpong 9,500).
Closed roads are charged by distance at the table's tariff over its span: the roads wholly inside the box over their
OSM length; Jakarta-Cikampek (and the MBZ elevated road, same tariff) at 16,500 over its 47 km to Karawang Barat (the
junction's kilometre post in OSM); Tangerang-Merak west of Cikupa at 6,500 over the Cikupa-Balaraja Barat span.
Toll roads not in A1's list (Bogor ring road, Bogor-Ciawi-Sukabumi, Serpong-Balaraja, Kamal-Balaraja, unnamed) are
charged at the median per-km rate of the closed roads and counted. Unnamed ramps and "Simpang Susun" interchanges are
not charged and do not end a run on a road.
"""
from __future__ import annotations

import array
import json
import re
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import acc_common as C  # noqa: E402

GRAPH = C.WORK / "roads_graph.npz"
CAR_HW = {"motorway", "motorway_link", "trunk", "trunk_link", "primary", "primary_link", "secondary",
          "secondary_link", "tertiary", "tertiary_link", "unclassified", "residential", "living_street", "service",
          "road", "track"}
MB_EXTRA_HW = {"path", "footway", "cycleway", "pedestrian"}       # only with an explicit motorcycle permission
YES = {"yes", "designated", "permissive", "destination", "official"}

# toll keys: 0 none, 1 link (transparent), then roads
TOLL_KEYS = ["none", "link", "dalam_kota", "jorr", "jagorawi", "jakarta_tangerang", "sedyatmo", "depok_antasari",
             "kelapa_gading_pulogebang", "pondok_aren_serpong", "japek", "tangerang_merak", "cibitung_cilincing",
             "cimanggis_cibitung", "cengkareng_kunciran", "cinere_jagorawi", "kunciran_serpong", "serpong_cinere",
             "becakayu", "not_in_a1"]
KEY = {k: i for i, k in enumerate(TOLL_KEYS)}
OPEN_RP = {"dalam_kota": 11000, "jorr": 17000, "jagorawi": 7500, "jakarta_tangerang": 8500, "sedyatmo": 8500,
           "depok_antasari": 13500, "kelapa_gading_pulogebang": 22000, "pondok_aren_serpong": 9500}
CLOSED_FULL_RP = {"cibitung_cilincing": 68500, "cimanggis_cibitung": 54000, "cengkareng_kunciran": 27000,
                  "cinere_jagorawi": 15000, "kunciran_serpong": 21500, "serpong_cinere": 18500, "becakayu": 29000}
JAPEK_RP_PER_KM = 16500 / 47.0
CIKUPA = (106.52562, -6.20557)
BALARAJA_BARAT = (106.45590, -6.20165)
NAME_RULES = [  # (regex on name/ref, key); first match wins
    (r"simpang susun|interchange|junction", "link"),
    (r"cinere.jagorawi", "cinere_jagorawi"),          # before the Jagorawi rule
    (r"dalam kota|cawang.?pluit|wiyoto|lingkar dalam|pelabuhan", "dalam_kota"),
    (r"lingkar luar jakarta|akses tanjung priok|jorr|^jalan tol lingkar luar$", "jorr"),
    (r"jagorawi|jakarta.bogor.ciawi", "jagorawi"),
    (r"jakarta.merak|jakarta.tangerang", "jakarta_merak"),
    (r"sedyatmo", "sedyatmo"),
    (r"depok.antasari|antasari.depok", "depok_antasari"),
    (r"sunter.pulo ?gebang|kelapa gading.pulo ?gebang", "kelapa_gading_pulogebang"),
    (r"ulujami.serpong|pondok aren.serpong", "pondok_aren_serpong"),
    (r"jakarta.cikampek|mohammed bin zayed|mbz", "japek"),
    (r"cibitung.cilincing", "cibitung_cilincing"),
    (r"cimanggis.cibitung", "cimanggis_cibitung"),
    (r"cengkareng.batu ?ceper.kunciran|cengkareng.kunciran", "cengkareng_kunciran"),
    (r"cinere.jagorawi", "cinere_jagorawi"),
    (r"kunciran.serpong", "kunciran_serpong"),
    (r"serpong.?cinere", "serpong_cinere"),
    (r"bekasi.cawang.kampung melayu|becakayu", "becakayu"),
]


def toll_key(tags_name: str, hw: str, toll: str | None) -> int:
    is_toll = hw in ("motorway", "motorway_link") or toll == "yes"
    if not is_toll:
        return 0
    nm = (tags_name or "").lower()
    if hw == "motorway_link" or not nm:
        return KEY["link"] if hw == "motorway_link" or toll == "yes" else KEY["not_in_a1"]
    for rx, k in NAME_RULES:
        if re.search(rx, nm):
            return -1 if k == "jakarta_merak" else KEY[k]       # -1: split at Cikupa later
    return KEY["not_in_a1"]


# ------------------------------------------------------------------------------------------------- build ------------
def read_ways(pbf: Path):
    import osmium

    class H(osmium.SimpleHandler):
        def __init__(self):
            super().__init__()
            self.ids, self.lon, self.lat = array.array("q"), array.array("d"), array.array("d")
            self.seg = array.array("i")          # way-segment index per node position
            self.wattr = []                      # per segment: (car_ok, mb_ok, ow_car, ow_mb, cls, tollkey)
            self.names = {}

        def way(self, w):
            t = w.tags
            hw = t.get("highway")
            if hw not in CAR_HW and hw not in MB_EXTRA_HW:
                return
            if t.get("area") == "yes":
                return
            acc, mv = t.get("access"), t.get("motor_vehicle")
            mc, car = t.get("motorcycle"), t.get("motorcar")
            toll = t.get("toll")
            if hw in MB_EXTRA_HW:
                car_ok = False
                mb_ok = mc in YES or mv in YES
            else:
                blocked = (acc == "no" and mv not in YES) or mv == "no"
                car_ok = not blocked and car != "no"
                mb_ok = (not blocked or mc in YES) and mc != "no" and hw not in ("motorway", "motorway_link") \
                    and toll != "yes"
            if not (car_ok or mb_ok):
                return
            ow = t.get("oneway")
            if ow in ("yes", "true", "1"):
                o = 1
            elif ow == "-1":
                o = -1
            elif ow == "no":
                o = 0
            else:
                o = 1 if (t.get("junction") in ("roundabout", "circular") or hw in ("motorway", "motorway_link")) else 0
            o_mb = 0 if t.get("oneway:motorcycle") == "no" else o
            cls = 1 if hw in ("motorway", "motorway_link") else 0
            name = t.get("name") or t.get("ref") or ""
            tk = toll_key(name, hw, toll)
            new = True
            for n in w.nodes:
                loc = n.location
                if not loc.valid():
                    new = True
                    continue
                if new:
                    self.wattr.append((car_ok, mb_ok, o, o_mb, cls, tk))
                    new = False
                self.ids.append(n.ref)
                self.lon.append(loc.lon)
                self.lat.append(loc.lat)
                self.seg.append(len(self.wattr) - 1)

    h = H()
    h.apply_file(str(pbf), locations=True, idx="flex_mem")
    return (np.frombuffer(h.ids, dtype=np.int64).copy(), np.frombuffer(h.lon, dtype=np.float64).copy(),
            np.frombuffer(h.lat, dtype=np.float64).copy(), np.frombuffer(h.seg, dtype=np.int32).copy(),
            np.array(h.wattr, dtype=np.int16))


def dki_mask():
    """Rasterised DKI Jakarta (the five cities + Kepulauan Seribu) on a 0.0005-degree grid over the box."""
    import geopandas as gpd
    from rasterio.features import rasterize
    from rasterio.transform import from_origin
    g = gpd.read_parquet(C.ADM4).to_crs(4326)
    g["city"] = g.adm2_pcode.map(C.CITY_BY_PCODE)
    dki = g[g.city.isin(C.JAKARTA)].union_all()
    res = 0.0005
    w, s, e, n = C.BBOX
    tr = from_origin(w, n, res, res)
    shape = (int(round((n - s) / res)), int(round((e - w) / res)))
    m = rasterize([(dki, 1)], out_shape=shape, transform=tr, fill=0, dtype="uint8")
    return m, w, n, res


def build() -> None:
    from scipy.sparse.csgraph import connected_components
    import scipy.sparse as sp
    t0 = time.time()
    ids, lon, lat, seg, wattr = read_ways(C.OSM_ROUTING)
    C.log(f"ways read: {len(wattr):,} segments, {len(ids):,} node positions, {time.time() - t0:.0f} s")
    uid, inv, cnt = np.unique(ids, return_inverse=True, return_counts=True)
    first = np.ones(len(ids), dtype=bool)
    first[1:] = seg[1:] != seg[:-1]
    last = np.ones(len(ids), dtype=bool)
    last[:-1] = seg[:-1] != seg[1:]
    junction = (cnt[inv] >= 2) | first | last
    # sub-edges k -> k+1 inside a segment
    k = np.nonzero(~last)[0]
    a, b = k, k + 1
    sl = C.haversine_m(lat[a], lon[a], lat[b], lon[b])
    mlon, mlat = (lon[a] + lon[b]) / 2, (lat[a] + lat[b]) / 2
    m, w0, n0, res = dki_mask()
    col = np.clip(((mlon - w0) / res).astype(int), 0, m.shape[1] - 1)
    row = np.clip(((n0 - mlat) / res).astype(int), 0, m.shape[0] - 1)
    city = m[row, col].astype(bool)
    at = wattr[seg[a]]
    tk = at[:, 5].astype(np.int16)
    jm = tk == -1
    tk[jm & (mlon >= CIKUPA[0])] = KEY["jakarta_tangerang"]
    tk[jm & (mlon < CIKUPA[0])] = KEY["tangerang_merak"]
    # pieces: break where the sub-edge starts at a junction or the toll key changes
    brk = junction[a].copy()
    brk[1:] |= (tk[1:] != tk[:-1]) | (seg[a][1:] != seg[a][:-1])
    pid = np.cumsum(brk) - 1
    npieces = int(pid[-1] + 1)
    cls = at[:, 4].astype(bool)
    buckets = np.zeros((npieces, 4))
    for j, msk in enumerate((cls & city, cls & ~city, ~cls & city, ~cls & ~city)):
        buckets[:, j] = np.bincount(pid, weights=np.where(msk, sl, 0.0), minlength=npieces)
    starts = np.nonzero(brk)[0]
    ends = np.append(starts[1:] - 1, len(a) - 1)
    pu, pv = inv[a[starts]], inv[b[ends]]
    pat = at[starts]
    ptk = tk[starts]
    keep = pu != pv
    pu, pv, pat, ptk, buckets = pu[keep], pv[keep], pat[keep], ptk[keep], buckets[keep]
    # node renumbering to piece ends
    used = np.unique(np.concatenate([pu, pv]))
    ren = np.full(len(uid), -1, dtype=np.int64)
    ren[used] = np.arange(len(used))
    nlon = np.zeros(len(uid))
    nlat = np.zeros(len(uid))
    nlon[inv] = lon
    nlat[inv] = lat
    nodes_lon, nodes_lat = nlon[used], nlat[used]
    pu, pv = ren[pu], ren[pv]
    out = {"node_lon": nodes_lon, "node_lat": nodes_lat}
    for mode, okcol, owcol in (("car", 0, 2), ("mb", 1, 3)):
        ok = pat[:, okcol].astype(bool)
        ow = pat[ok, owcol]
        u0, v0, bk, tkm = pu[ok], pv[ok], buckets[ok], ptk[ok]
        fw = ow >= 0
        bw = ow <= 0
        U = np.concatenate([u0[fw & (ow == 1)], u0[ow == 0], v0[ow == 0], v0[ow == -1]])
        V = np.concatenate([v0[fw & (ow == 1)], v0[ow == 0], u0[ow == 0], u0[ow == -1]])
        sel = [fw & (ow == 1), ow == 0, ow == 0, ow == -1]
        B = np.concatenate([bk[s] for s in sel])
        T = np.concatenate([tkm[s] for s in sel])
        del bw
        # drop parallel edges: keep the shortest
        L = B.sum(1)
        order = np.lexsort((L, V, U))
        U, V, B, T, L = U[order], V[order], B[order], T[order], L[order]
        f = np.ones(len(U), dtype=bool)
        f[1:] = (U[1:] != U[:-1]) | (V[1:] != V[:-1])
        U, V, B, T = U[f], V[f], B[f], T[f]
        n = len(nodes_lon)
        g = sp.coo_matrix((np.ones(len(U)), (U, V)), shape=(n, n)).tocsr()
        nc, lab = connected_components(g, directed=True, connection="strong")
        big = np.bincount(lab).argmax()
        out.update({f"{mode}_u": U.astype(np.int32), f"{mode}_v": V.astype(np.int32), f"{mode}_len": B.astype(np.float32),
                    f"{mode}_toll": T.astype(np.int16), f"{mode}_lscc": (lab == big)})
        C.log(f"{mode}: {len(U):,} directed edges, {n:,} nodes, largest strongly connected part "
              f"{(lab == big).sum():,} nodes")
    np.savez_compressed(GRAPH, **out)
    # per-km rates of closed roads from their OSM length (one direction = both carriageways / 2)
    U, V, B, T = out["car_u"], out["car_v"], out["car_len"], out["car_toll"]
    lens = {k: float(B[T == KEY[k]].sum() / 2 / 1000) for k in TOLL_KEYS[2:]}
    rates = {k: CLOSED_FULL_RP[k] / lens[k] for k in CLOSED_FULL_RP if lens[k] > 0}
    rates["japek"] = JAPEK_RP_PER_KM
    span = float(C.haversine_m(CIKUPA[1], CIKUPA[0], BALARAJA_BARAT[1], BALARAJA_BARAT[0])) / 1000
    rates["tangerang_merak"] = 6500 / span
    rates["not_in_a1"] = float(np.median([rates[k] for k in CLOSED_FULL_RP if k in rates]))
    C.write_json(C.WORK / "roads_meta.json", {
        "built_utc": C.utc_now(), "osm": C.OSM_ROUTING.name, "toll_keys": TOLL_KEYS,
        "toll_road_km_one_direction": {k: round(v, 2) for k, v in lens.items()},
        "closed_rp_per_km": {k: round(v, 1) for k, v in rates.items()}, "open_rp_per_entry": OPEN_RP,
        "tangerang_merak_span_km": round(span, 2),
        "notes": "lengths from OSM inside the /transit/ box; see acc_roads.py docstring for the charging rules"})
    C.log("closed per-km rates:", {k: round(v) for k, v in rates.items()})


# ------------------------------------------------------------------------------------------------ speeds -----------
def speeds_kmh() -> dict:
    """regime -> (mw_city, mw_metro, oth_city, oth_metro) car speeds, km/h. Regimes: 'ff', 7, 8."""
    t = json.loads(C.TOMTOM.read_text())["current"]
    fv = (t["center"]["highways"]["base"]["fv"], t["metro"]["highways"]["base"]["fv"],
          t["center"]["nonHighways"]["base"]["fv"], t["metro"]["nonHighways"]["base"]["fv"])
    ratio = (t["center"]["highways"]["base"]["c"] / t["center"]["all"]["base"]["c"],
             t["metro"]["highways"]["base"]["c"] / t["metro"]["all"]["base"]["c"],
             t["center"]["nonHighways"]["base"]["c"] / t["center"]["all"]["base"]["c"],
             t["metro"]["nonHighways"]["base"]["c"] / t["metro"]["all"]["base"]["c"])
    out = {"ff": fv}
    for h in range(24):
        wh = {area: {e["time"]: e["c"] for e in t[area]["all"]["weekHour"]} for area in ("center", "metro")}
        c_all = (wh["center"][f"{C.SERVICE_WEEKDAY}-{h}"], wh["metro"][f"{C.SERVICE_WEEKDAY}-{h}"],
                 wh["center"][f"{C.SERVICE_WEEKDAY}-{h}"], wh["metro"][f"{C.SERVICE_WEEKDAY}-{h}"])
        out[h] = tuple(f / (1 + ca * r / 100) for f, ca, r in zip(fv, c_all, ratio))
    return out


def edge_minutes(lenb: np.ndarray, sp4, mode: str, k: float = 1.0) -> np.ndarray:
    """lenb: (E,4) metres by bucket; car speeds sp4; motorbikes run at k x the car speed (no motorway buckets)."""
    v = np.array(sp4) * (k if mode == "mb" else 1.0) * 1000 / 60      # m/min
    return (lenb / v).sum(1)


# ------------------------------------------------------------------------------------------------ routing ----------
class ModeGraph:
    def __init__(self, z, mode: str):
        import networkit as nk
        from pyproj import Transformer
        from scipy.spatial import cKDTree
        import scipy.sparse as sp
        self.mode = mode
        self.u, self.v = z[f"{mode}_u"].astype(np.int64), z[f"{mode}_v"].astype(np.int64)
        self.lenb = z[f"{mode}_len"].astype(np.float32)
        self.toll = z[f"{mode}_toll"]
        self.n = len(z["node_lon"])
        self.eid = sp.csr_matrix((np.arange(1, len(self.u) + 1), (self.u, self.v)), shape=(self.n, self.n))
        lscc = np.nonzero(z[f"{mode}_lscc"])[0]
        t = Transformer.from_crs(4326, C.UTM, always_xy=True)
        x, y = t.transform(z["node_lon"][lscc], z["node_lat"][lscc])
        self.lscc = lscc
        self.tree = cKDTree(np.column_stack([x, y]))
        self.to_utm = t
        self.nk = nk
        self.graphs = {}

    def snap(self, lon, lat):
        x, y = self.to_utm.transform(np.asarray(lon), np.asarray(lat))
        d, i = self.tree.query(np.column_stack([x, y]))
        return self.lscc[i], d

    def graph(self, regime, sp4):
        """One weighted graph for one regime; the caller drops it before building the next (memory)."""
        w = edge_minutes(self.lenb.astype(np.float64), sp4, self.mode)
        g = self.nk.Graph(self.n, weighted=True, directed=True)
        g.addEdges((w, (self.u, self.v)))
        return g, w

    def path_edges(self, nodes):
        nodes = np.asarray(nodes, dtype=np.int64)
        return np.asarray(self.eid[nodes[:-1], nodes[1:]]).ravel() - 1


def toll_of(edges, toll, lenb, rates) -> tuple[float, list]:
    """Toll of one car path (edge indices in travel order)."""
    keys = toll[edges]
    total, roads = 0.0, []
    prev = 0
    for e, kk in zip(edges, keys):
        kk = int(kk)
        if kk == KEY["link"]:
            continue                                   # ramps neither charge nor end a run
        name = TOLL_KEYS[kk]
        if name in OPEN_RP and kk != prev:
            total += OPEN_RP[name]
            roads.append(name)
        elif kk >= 2 and name not in OPEN_RP:
            total += rates.get(name, rates["not_in_a1"]) * float(lenb[e].sum()) / 1000
            if kk != prev:
                roads.append(name)
        prev = kk
    return total, roads


def _trips():
    trips = pd.read_parquet(C.WORK / "trips_a.parquet")
    limit = int(__import__("os").environ.get("ACC_LIMIT", "0"))
    if limit:
        trips = trips.sample(limit, random_state=1).reset_index(drop=True)
    return trips, limit


def route_a() -> None:
    """(a) trips, one process, one graph in memory at a time; each (mode, regime) part is saved and skipped on rerun."""
    import gc
    trips, limit = _trips()
    z = np.load(GRAPH)
    rates = json.loads((C.WORK / "roads_meta.json").read_text())["closed_rp_per_km"]
    sp = speeds_kmh()
    tag = "_test" if limit else ""
    for mode in ("mb", "car"):
        parts = {r: C.WORK / f"roads_a{tag}_{mode}_{r}.parquet" for r in ("ff", "hour")}
        if all(p_.exists() for p_ in parts.values()):
            continue
        G = ModeGraph(z, mode)
        so, dso = G.snap(trips.o_lon.values, trips.o_lat.values)
        sd, dsd = G.snap(trips.d_lon.values, trips.d_lat.values)
        for regime, out in parts.items():
            if out.exists():
                continue
            tmin = np.full(len(trips), np.nan)
            dist = np.full(len(trips), np.nan)
            tollrp = np.full(len(trips), np.nan)
            roads = [""] * len(trips)
            t0 = time.time()
            keys = ["ff"] if regime == "ff" else sorted(int(h) for h in trips.hour.unique())
            done = 0
            for key in keys:
                g, w = G.graph(key, sp[key])
                idx = np.arange(len(trips)) if key == "ff" else np.nonzero(trips.hour.values == key)[0]
                for i in idx:
                    o, d = int(so[i]), int(sd[i])
                    done += 1
                    if o == d:
                        tmin[i], dist[i], tollrp[i] = 0.0, 0.0, 0.0
                        continue
                    bd = G.nk.distance.BidirectionalDijkstra(g, o, d, True)
                    bd.run()
                    if not np.isfinite(bd.getDistance()) or bd.getDistance() > 1e12:
                        continue
                    mid = [int(x) for x in bd.getPath()]
                    nodes = ([] if mid[:1] == [o] else [o]) + mid + ([] if mid[-1:] == [d] else [d])
                    e = G.path_edges(nodes)
                    if (e < 0).any():
                        raise RuntimeError(f"path edge lookup failed for trip {i}")
                    tmin[i] = float(w[e].sum())
                    dist[i] = float(G.lenb[e].astype(np.float64).sum() / 1000)
                    if mode == "car":
                        tollrp[i], rl = toll_of(e, G.toll, G.lenb, rates)
                        roads[i] = "+".join(rl)
                    if done % 1000 == 0:
                        C.log(f"  {mode} {regime}: {done:,} trips, {time.time() - t0:.0f} s")
                del g, w
                gc.collect()
            part = pd.DataFrame({"trip_id": trips.trip_id.values, f"{mode}_{regime}_inveh_min": tmin,
                                 f"{mode}_{regime}_km": dist, f"{mode}_snap_o_m": dso, f"{mode}_snap_d_m": dsd})
            if mode == "car":
                part[f"car_{regime}_toll_rp"] = tollrp
                part[f"car_{regime}_toll_roads"] = roads
            part.to_parquet(out, index=False)
            C.log(f"{mode} {regime}: done in {time.time() - t0:.0f} s -> {out.name}")
        del G
        gc.collect()
    merged = None
    for mode in ("mb", "car"):
        for r in ("ff", "hour"):
            p_ = pd.read_parquet(C.WORK / f"roads_a{tag}_{mode}_{r}.parquet")
            if merged is None:
                merged = p_
            else:
                merged = merged.merge(p_.drop(columns=[c for c in p_.columns if c.endswith("_snap_o_m") or
                                                       c.endswith("_snap_d_m")] if r == "hour" else []),
                                      on="trip_id", how="left", suffixes=("", "_dup"))
    merged = merged[[c for c in merged.columns if not c.endswith("_dup")]]
    merged.to_parquet(C.WORK / f"roads_a{tag}.parquet", index=False)
    C.log("roads_a written", merged.describe().T[["mean", "50%", "max"]].round(1).to_string())


def tree_sums(pred: np.ndarray, val: np.ndarray) -> np.ndarray:
    """Sum of val over the tree path from each node to the root (pointer jumping). pred < 0 at root/unreached."""
    s = val.astype(np.float64).copy()
    p = pred.astype(np.int64).copy()
    while True:
        m = p >= 0
        if not m.any():
            return s
        s2 = s.copy()
        s2[m] += s[p[m]]
        p2 = p.copy()
        p2[m] = p[p[m]]
        s, p = s2, p2


def route_b() -> None:
    """Reverse one-to-all from each job centre; distance and tolls summed along the shortest-path tree."""
    import scipy.sparse as sp
    from scipy.sparse.csgraph import dijkstra
    z = np.load(GRAPH)
    rates = json.loads((C.WORK / "roads_meta.json").read_text())["closed_rp_per_km"]
    sps = speeds_kmh()
    nb = pd.read_parquet(C.WORK / "trips_b_origins.parquet")
    jc = pd.read_parquet(C.WORK / "job_centres.parquet")
    rows = []
    for mode in ("mb", "car"):
        G = ModeGraph(z, mode)
        so, dso = G.snap(nb.o_lon.values, nb.o_lat.values)
        sc, dsc = G.snap(jc.d_lon.values, jc.d_lat.values)
        for regime in ("ff", C.FINDER_HOUR):
            w = edge_minutes(G.lenb, sps[regime], mode)
            # reverse graph: edge v -> u
            R = sp.csr_matrix((w, (G.v, G.u)), shape=(G.n, G.n))
            rev_eid = sp.csr_matrix((np.arange(1, len(G.u) + 1), (G.v, G.u)), shape=(G.n, G.n))
            for ci, c in enumerate(sc):
                dist, pred = dijkstra(R, directed=True, indices=int(c), return_predecessors=True)
                # edge used from node x towards the centre: forward edge x -> pred[x]
                has = pred >= 0
                ex = np.full(G.n, -1, dtype=np.int64)
                xs = np.nonzero(has)[0]
                ex[xs] = np.asarray(rev_eid[pred[xs], xs]).ravel() - 1
                lenv = np.zeros(G.n)
                lenv[xs] = G.lenb[ex[xs]].sum(1)
                km = tree_sums(np.where(has, pred, -1), lenv) / 1000
                toll = np.zeros(G.n)
                if mode == "car":
                    kx = np.zeros(G.n, dtype=np.int64)
                    kx[xs] = G.toll[ex[xs]]
                    # next non-link key towards the centre
                    nxt = np.where(has, pred, -1)
                    p = np.where(has & (kx == KEY["link"]), nxt, np.arange(G.n))
                    p = np.where(p < 0, np.arange(G.n), p)
                    for _ in range(64):
                        p2 = p[p]
                        if np.array_equal(p2, p):
                            break
                        p = p2
                    eff = kx[p]                                    # key of the first non-link edge from x onward
                    nxt_eff = np.where(nxt >= 0, eff[np.where(nxt >= 0, nxt, 0)], 0)
                    charge = np.zeros(G.n)
                    for name, rp in OPEN_RP.items():
                        kk = KEY[name]
                        charge[(kx == kk) & (nxt_eff != kk)] += rp     # charged once, at the run's last edge
                    for name, rate in rates.items():
                        kk = KEY[name]
                        sel = kx == kk
                        charge[sel] += rate * lenv[sel] / 1000
                    toll = tree_sums(np.where(has, pred, -1), charge)
                for oi in range(len(nb)):
                    x = int(so[oi])
                    rows.append((nb.adm4_pcode.iat[oi], jc.centre.iat[ci], mode, str(regime),
                                 float(dist[x]) if np.isfinite(dist[x]) else np.nan,
                                 float(km[x]) if np.isfinite(dist[x]) else np.nan,
                                 float(toll[x]) if (mode == "car" and np.isfinite(dist[x])) else np.nan,
                                 float(dso[oi]), float(dsc[ci])))
            C.log(f"b {mode} {regime} done")
        del G
    out = pd.DataFrame(rows, columns=["adm4_pcode", "centre", "mode", "regime", "inveh_min", "km", "toll_rp",
                                      "snap_o_m", "snap_centre_m"])
    out.to_parquet(C.WORK / "roads_b.parquet", index=False)
    C.log("roads_b written", len(out))


if __name__ == "__main__":
    {"build": build, "route_a": route_a, "route_b": route_b}[sys.argv[1]]()
