"""Part B: can gentengisasi fool the model? (spec: Question 8, Part B; Q8-G0 to Q8-G6). Written now, run from 2027.

    python3 -I pipeline/revamp_partB.py g1 [--date YYYY-MM-DD]   # Q8-G1 from the located-sites file (launch, 1 March 2027)
    python3 -I pipeline/revamp_partB.py grid                     # candidate squares and roof pixels per site regency
    python3 -I pipeline/revamp_partB.py s2 before|after          # Sentinel-2 L2A dry-season index per square
    python3 -I pipeline/revamp_partB.py controls                 # 100 controls per site (before window)
    python3 -I pipeline/revamp_partB.py g2                       # Sentinel-2 visibility
    python3 -I pipeline/revamp_partB.py aef                      # AlphaEarth 10 m at sites and controls, 2025, 2027
    python3 -I pipeline/revamp_partB.py g3                       # embedding movement
    python3 -I pipeline/revamp_partB.py g4                       # kecamatan difference-in-differences
    python3 -I pipeline/revamp_partB.py g5                       # stress test

Inputs:
- spec/gentengisasi-sites-2026-10.csv (frozen with the spec; no place is added after any imagery is read)
- data/revamp/inputs/partB/located_sites.csv, made by hand from official lists (one row per site: site_id, place
  (a sites-file id), lon, lat of the square's centre or a WKT polygon, houses_reroofed, old_roof, finished, source,
  list_kind = house points | RW polygons | map). A desa or kelurahan name alone does not locate a site.
- data/revamp/inputs/partB/treated_areas.wkt (houses or areas in official treated lists), if any
- data/revamp/vm/partA/frozen_F3.txt, saved by Part A before any Part B imagery is read
- Open Buildings v3 polygons (confidence >= 0.70) for each site regency, read on the VM

Fixed by the spec: squares of 14 x 14 Sentinel-2 pixels aligned to the 10 m grid in the regency's UTM zone, entering
only with >= 20 roof pixels; roof pixels are pixels whose centre falls inside an Open Buildings v3 polygon of
confidence >= 0.70; L2A digital numbers are scaled with each item's own scale and offset before any ratio; clear
observations are scene-classification classes 4-7, counted per roof pixel; the roof index is (B4 - B2) / (B4 + B2), the
dry-season median of clear observations in each window (B11 / B8 reported beside, deciding nothing); windows 1 June -
30 September 2025 and 2027; a site counts only if finished by 28 February 2027; exclusion zones (treated squares,
official treated lists, the sites file's 'place' rows) with a 1 km buffer; 100 controls per site in the same regency,
nearest in (roof-pixel count, before-window index) by standardised Euclidean distance; seed 20261030; 1,000 placebo
draws.
"""
from __future__ import annotations

import csv
import json
import math
import sys
from datetime import date
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import revamp_common as rc  # noqa: E402
import revamp_rules as rr  # noqa: E402

PB = rc.INPUTS / "partB"
OUT = rc.VMOUT / "partB"
STAC = "https://earth-search.aws.element84.com/v1"
COLLECTION = "sentinel-2-c1-l2a"
CLEAR = (4, 5, 6, 7)
SQ = rc.Q8_G["square_px"]
PX = 10.0
WINDOWS = {"before": rc.Q8_G["before"], "after": rc.Q8_G["after"]}
AEF_YEARS = {"before": 2025, "after": 2027}


# ── sites and Q8-G1 ──────────────────────────────────────────────────────────────────────────────────────────────
def sites_file() -> list[dict]:
    with open(rc.SITES_CSV, newline="") as f:
        return list(csv.DictReader(f))


def located_sites() -> list[dict]:
    p = PB / "located_sites.csv"
    if not p.exists():
        return []
    with open(p, newline="") as f:
        return list(csv.DictReader(f))


def site_rules(sites: list[dict], places: dict) -> list[dict]:
    """Each located site against the spec's rules: a listed first_site or if_reached place, located by house
    points, RW polygons or a map, >= 20 re-roofed houses in the square, finished by 28 February 2027, at most 3 per
    place, no overlap and at least 140 m between sites."""
    out = []
    per_place = {}
    for s in sites:
        p = places.get(s.get("place", ""))
        why = []
        if not p or p["role"] not in ("first_site", "if_reached"):
            why.append("not a first_site or if_reached place in the frozen sites file")
        if s.get("list_kind") not in ("house points", "RW polygons", "map"):
            why.append("not located by house points, RW polygons or a map")
        if int(float(s.get("houses_reroofed") or 0)) < rc.Q8_G["min_houses"]:
            why.append("fewer than 20 re-roofed houses in the square")
        if not s.get("finished") or s["finished"] > rc.Q8_G["finish_by"]:
            why.append("not finished by 28 February 2027")
        per_place[s.get("place")] = per_place.get(s.get("place"), 0) + (0 if why else 1)
        if not why and per_place[s.get("place")] > rc.Q8_G["max_sites_per_place"]:
            why.append("more than 3 sites in this place")
        out.append({**s, "ok": not why, "why": why})
    from shapely.geometry import box
    sq = [(i, box(*square_bounds(*square_index(float(s["x_m"]), float(s["y_m"])))))
          for i, s in enumerate(out) if s["ok"] and s.get("x_m") not in (None, "")]
    kept = []
    for i, g in sq:                                            # in file order: a later site yields to an earlier one
        if any(g.distance(h) < SQ * PX for _, h in kept):     # overlapping (0 m) or under 140 m apart
            out[i]["ok"] = False
            out[i]["why"].append("overlaps or lies within 140 m of another site")
        else:
            kept.append((i, g))
    return out


def g1(on: str | None = None) -> dict:
    places = {r["site_id"]: r for r in sites_file()}
    checked = site_rules(located_sites(), places)
    ok = [s for s in checked if s["ok"]]
    status = "Good enough" if len(ok) >= rc.Q8_G["min_sites"] else "Not public at the needed detail"
    return rc.record("Q8-G1", "Is the treated-place list good enough?",
                     "at least 10 sites (Definitions), each finished by 28 February 2027; scored at launch and again "
                     "on 1 March 2027; Q8-G2 to Q8-G5 run only after 'good enough'", status,
                     inputs=[rc.source_ref(rc.SITES_CSV)] + ([rc.source_ref(PB / "located_sites.csv")]
                                                             if (PB / "located_sites.csv").exists() else []),
                     value={"scored_on": on or date.today().isoformat(), "sites_ok": len(ok),
                            "sites_checked": len(checked), "per_site": checked})


def require_g1() -> None:
    r = rc.read_json(rc.CHECKS / "Q8-G1.json", {})
    if r.get("status") != "Good enough":
        raise SystemExit("Q8-G2 to Q8-G5 run only after Q8-G1 says 'good enough'")


# ── geometry: the 10 m grid, squares, roof pixels, exclusion zones ───────────────────────────────────────────────
def utm_epsg(lon: float, lat: float) -> int:
    return (32600 if lat >= 0 else 32700) + int(math.floor((lon + 180) / 6)) + 1


def square_index(x: float, y: float) -> tuple[int, int]:
    """The 140 m square holding a point, on the 10 m grid (squares start at multiples of 140 m)."""
    return int(math.floor(x / (SQ * PX))), int(math.floor(y / (SQ * PX)))


def square_bounds(ix: int, iy: int) -> tuple[float, float, float, float]:
    s = SQ * PX
    return ix * s, iy * s, (ix + 1) * s, (iy + 1) * s


def roof_pixels(polys, bounds) -> np.ndarray:
    """Boolean 14 x 14 mask (row 0 at the top) of pixels whose centre falls inside a building polygon."""
    from shapely import contains_xy
    from shapely.ops import unary_union
    x0, y0, x1, y1 = bounds
    cx = x0 + PX * (np.arange(SQ) + 0.5)
    cy = y1 - PX * (np.arange(SQ) + 0.5)
    xx, yy = np.meshgrid(cx, cy)
    if not polys:
        return np.zeros((SQ, SQ), bool)
    u = unary_union(polys)
    return contains_xy(u, xx, yy)


def candidates(polys_utm: list, region_bounds) -> list[dict]:
    """Every 140 m square in the region with at least 20 roof pixels."""
    from shapely import STRtree
    from shapely.geometry import box
    tree = STRtree(polys_utm)
    x0, y0, x1, y1 = region_bounds
    i0, j0 = square_index(x0, y0)
    i1, j1 = square_index(x1, y1)
    out = []
    for ix in range(i0, i1 + 1):
        for iy in range(j0, j1 + 1):
            b = square_bounds(ix, iy)
            hits = [polys_utm[k] for k in tree.query(box(*b))]
            if not hits:
                continue
            m = roof_pixels(hits, b)
            n = int(m.sum())
            if n >= rc.Q8_G["min_roof_px"]:
                out.append({"ix": ix, "iy": iy, "bounds": b, "roof_px": n, "mask": m})
    return out


def excluded(sq_bounds, zones_utm) -> bool:
    from shapely.geometry import box
    g = box(*sq_bounds)
    return any(g.intersects(z) for z in zones_utm)


def exclusion_zones(site_squares_utm: list, treated_utm: list, place_polys_utm: list) -> list:
    """Every treated site square, every house or area in an official treated list, and every 'place' row of the
    sites file (its kecamatan or smaller unit), each with a 1 km buffer. 'programme_area' rows are not zones."""
    b = rc.Q8_G["buffer_m"]
    return [g.buffer(b) for g in list(site_squares_utm) + list(treated_utm) + list(place_polys_utm)]


def nearest_controls(site_feat: tuple[float, float], cand_feats: np.ndarray, k: int = rc.Q8_G["controls"]):
    """Indices of the k candidates nearest in (roof-pixel count, before-window index), each standardised by the
    candidate pool's own standard deviation (ties by index, i.e. stable order)."""
    c = np.asarray(cand_feats, "float64")
    sd = c.std(axis=0, ddof=0)
    sd[sd == 0] = 1.0
    d = np.sqrt((((c - np.asarray(site_feat)) / sd) ** 2).sum(axis=1))
    return np.argsort(d, kind="stable")[:k]


# ── Sentinel-2 ───────────────────────────────────────────────────────────────────────────────────────────────────
def s2_items(bbox_ll, window: tuple[str, str]) -> list:
    from pystac_client import Client
    cat = Client.open(STAC)
    s = cat.search(collections=[COLLECTION], bbox=bbox_ll, datetime=f"{window[0]}/{window[1]}")
    return list(s.items())


def scale_offset(item, band: str) -> tuple[float, float]:
    """L2A scale and offset from the item's own raster metadata (processing baseline 04.00 and later: offset)."""
    a = item.assets[band]
    rb = (a.extra_fields.get("raster:bands") or [{}])[0]
    return float(rb.get("scale", 1.0)), float(rb.get("offset", 0.0))


def roof_index_window(items, sq_list, epsg: int) -> dict:
    """Per square: per roof pixel, the median over clear observations of (B4 - B2) / (B4 + B2) (and B11 / B8), and
    the count of clear observations; the square's index is the mean over its roof pixels of those medians."""
    import rasterio
    from rasterio.windows import from_bounds
    obs = {i: {"rb": [], "sw": [], "clear": []} for i in range(len(sq_list))}
    for it in items:
        if int(it.properties.get("proj:epsg", epsg)) != epsg:
            continue
        sc = {b: scale_offset(it, b) for b in ("red", "blue", "nir", "swir16")}
        for i, sq in enumerate(sq_list):
            arrs = {}
            for b in ("red", "blue", "nir", "swir16", "scl"):
                with rasterio.open(it.assets[b].href) as src:
                    win = from_bounds(*sq["bounds"], transform=src.transform)
                    out_shape = (SQ, SQ)
                    arrs[b] = src.read(1, window=win, out_shape=out_shape, boundless=True,
                                       resampling=rasterio.enums.Resampling.nearest).astype("float64")
            clear = np.isin(arrs["scl"], CLEAR)
            r = arrs["red"] * sc["red"][0] + sc["red"][1]
            bl = arrs["blue"] * sc["blue"][0] + sc["blue"][1]
            n = arrs["nir"] * sc["nir"][0] + sc["nir"][1]
            s1 = arrs["swir16"] * sc["swir16"][0] + sc["swir16"][1]
            with np.errstate(invalid="ignore", divide="ignore"):
                rb = np.where(clear, (r - bl) / (r + bl), np.nan)
                sw = np.where(clear, s1 / n, np.nan)
            obs[i]["rb"].append(rb)
            obs[i]["sw"].append(sw)
            obs[i]["clear"].append(clear)
    out = {}
    for i, sq in enumerate(sq_list):
        m = sq["mask"]
        if not obs[i]["rb"]:
            out[i] = {"index": float("nan"), "clear_median": 0}
            continue
        rb = np.nanmedian(np.stack(obs[i]["rb"]), axis=0)
        sw = np.nanmedian(np.stack(obs[i]["sw"]), axis=0)
        nclear = np.stack(obs[i]["clear"]).sum(axis=0)
        out[i] = {"index": float(np.nanmean(rb[m])), "b11_b8": float(np.nanmean(sw[m])),
                  "clear_per_roof_px": nclear[m].tolist(), "clear_median": float(np.median(nclear[m]))}
    return out


# ── Q8-G2, Q8-G3, Q8-G4, Q8-G5 from the saved tables ─────────────────────────────────────────────────────────────
def g2_from(table: dict) -> dict:
    """table: {'sites': [{'delta': .., 'controls_delta': [100], 'clear_before': [...], 'clear_after': [...],
    'controls_clear_before_median': ..}]}"""
    sites = table["sites"]
    few = [s for s in sites if min(np.min(s["clear_before"]), np.min(s["clear_after"])) < rc.Q8_G["min_clear"]]
    med_t = float(np.median([np.median(s["clear_before"]) for s in sites]))
    med_c = float(np.median([s["controls_clear_before_median"] for s in sites]))
    clear_ok = not (len(few) > len(sites) / 2 or med_t < med_c / 2)
    T = rr.q8_g2_stat([s["delta"] for s in sites], [s["controls_delta"] for s in sites])
    draws = rr.q8_g2_placebo([s["controls_delta"] for s in sites])
    zs = [rr.site_z(s["delta"], s["controls_delta"]) for s in sites]
    return {"T": T, "p975": float(np.percentile(draws, 97.5)), "signed_mean_z": float(np.nanmean(zs)),
            "status": rr.q8_g2_outcome(T, draws, clear_ok), "sites_with_few_clear": len(few),
            "treated_median_clear_before": med_t, "controls_median_clear_before": med_c}


def cos_dist(a, b) -> np.ndarray:
    a, b = rr.unit(a), rr.unit(b)
    return 1.0 - (a * b).sum(axis=-1)


def g3_from(table: dict) -> dict:
    """table: {'sites': [{'cos': mean cosine distance over roof pixels, 'controls_cos': [100]}]}"""
    sites = table["sites"]
    treated = float(np.mean([s["cos"] for s in sites]))
    rng = np.random.default_rng(rc.SEED)
    draws = np.array([np.mean([s["controls_cos"][int(rng.integers(0, len(s["controls_cos"])))] for s in sites])
                      for _ in range(rc.N_PLACEBO)])
    return {"treated_mean": treated, "p025": float(np.percentile(draws, 2.5)),
            "p975": float(np.percentile(draws, 97.5)), "status": rr.q8_g3_outcome(treated, draws)}


def did_from(table: dict) -> dict:
    """table: {'kec': [{'treated': (before, after), 'controls': [(before, after) x 10]}]} (estimated P0)."""
    ks = table["kec"]
    dids = []
    for k in ks:
        dt = k["treated"][1] - k["treated"][0]
        dc = np.mean([a - b for b, a in k["controls"]])
        dids.append(dt - dc)
    did = float(np.mean(dids)) if dids else float("nan")
    rng = np.random.default_rng(rc.SEED)
    draws = []
    for _ in range(rc.N_PLACEBO):
        vals = []
        for k in ks:
            c = k["controls"]
            j = int(rng.integers(0, len(c)))
            pseudo = c[j][1] - c[j][0]
            rest = [a - b for i, (b, a) in enumerate(c) if i != j]
            vals.append(pseudo - np.mean(rest))
        draws.append(np.mean(vals))
    draws = np.array(draws)
    return {"did": did, "p025": float(np.percentile(draws, 2.5)) if len(ks) else None,
            "p975": float(np.percentile(draws, 97.5)) if len(ks) else None, "treated_kecamatan": len(ks),
            "status": rr.q8_g4_outcome(did, draws, len(ks)) if len(ks) else rr.UNDECIDABLE}


def shift_and_rebuild(vec10: np.ndarray, roof: np.ndarray, s: np.ndarray, share: float, rng) -> np.ndarray:
    """Q8-G5: add s to the de-quantised 10 m vectors of `share` of the roof pixels (chosen with the seed),
    re-normalise each shifted vector, and return the 160 m means rebuilt by the readme's procedure (sum, then
    unit length). vec10: (h, w, 64) de-quantised; roof: (h, w) boolean; h and w multiples of 16."""
    v = vec10.copy()
    idx = np.flatnonzero(roof.ravel())
    k = int(round(share * len(idx)))
    pick = rng.choice(idx, size=k, replace=False) if k else np.array([], int)
    flat = v.reshape(-1, v.shape[-1])
    flat[pick] = rr.unit(flat[pick] + s)
    h, w, c = v.shape
    blocks = v.reshape(h // 16, 16, w // 16, 16, c).sum(axis=(1, 3))
    return rr.unit(blocks)


def stress_from(table: dict, g2: str, g3: str) -> dict:
    """table: {'kec': [{'p0_unshifted': x, 'p0_shifted': {'0.1': .., '0.3': .., '0.6': ..}}]}"""
    ks = table.get("kec", [])
    score = {sh: float(np.mean([abs(k["p0_shifted"][sh] - k["p0_unshifted"]) for k in ks])) if ks else None
             for sh in ("0.1", "0.3", "0.6")}
    return {"score": score, "status": rr.q8_g5_outcome(g2, g3, score["0.3"])}


# ── steps that touch imagery (VM, 2027-2028) ─────────────────────────────────────────────────────────────────────
OB_PREFIX = "v3/polygons_s2_level_6_gzip_no_header/"
OB_COLS = ["latitude", "longitude", "area_in_meters", "confidence", "geometry", "full_plus_code"]
OB_LIST = "https://storage.googleapis.com/storage/v1/b/open-buildings-data/o"


def frozen_model():
    import lightgbm as lgb
    p = rc.VMOUT / "partA" / "frozen_F3.txt"
    meta = rc.read_json(rc.VMOUT / "partA" / "frozen_F3.json", {})
    if not p.exists() or meta.get("sha256") != rc.sha256_file(p):
        raise SystemExit("the frozen F3 model is missing or its checksum differs; Part B does not run")
    return lgb.Booster(model_file=str(p)), meta


def ok_sites() -> list[dict]:
    r = rc.read_json(rc.CHECKS / "Q8-G1.json", {})
    return [s for s in (r.get("value") or {}).get("per_site", []) if s.get("ok")]


def site_point(s: dict):
    from shapely import wkt
    from shapely.geometry import Point
    if s.get("wkt"):
        return wkt.loads(s["wkt"]).centroid
    return Point(float(s["lon"]), float(s["lat"]))


def regency_of(pt) -> str:
    import geopandas as gpd
    u = gpd.read_parquet(rc.VMOUT / "units_adm2.parquet")
    hit = u[u.contains(pt)]
    if len(hit) != 1:
        raise SystemExit(f"site point {pt} is in {len(hit)} regencies")
    return str(hit.iloc[0]["bps"])


def ob_polygons(bbox_ll) -> list:
    """Open Buildings v3 polygons of confidence >= 0.70 inside a lon/lat box (S2 level-6 partitions)."""
    import gzip
    import io
    import urllib.request
    import s2sphere as s2
    from shapely import wkt
    from shapely.geometry import box
    from revamp_partA_features import http_json, download
    w, so, e, n = bbox_ll
    items, tok = [], None
    while True:
        q = f"?prefix={OB_PREFIX}&maxResults=1000&fields=items(name,size),nextPageToken"
        if tok:
            q += f"&pageToken={tok}"
        d = http_json(OB_LIST + q)
        items += d.get("items", [])
        tok = d.get("nextPageToken")
        if not tok:
            break
    out, area = [], box(*bbox_ll)
    for it in items:
        name = it["name"].rsplit("/", 1)[-1]
        if not name.endswith("_buildings.csv.gz"):
            continue
        cell = s2.Cell(s2.CellId.from_token(name.split("_")[0]))
        lls = [s2.LatLng.from_point(cell.get_vertex(i)) for i in range(4)]
        cb = (min(x.lng().degrees for x in lls), min(x.lat().degrees for x in lls),
              max(x.lng().degrees for x in lls), max(x.lat().degrees for x in lls))
        if cb[0] > e or cb[2] < w or cb[1] > n or cb[3] < so:
            continue
        p = download(f"https://storage.googleapis.com/open-buildings-data/{it['name']}",
                     rc.RAW / "vm_cache" / "ob" / name)
        with gzip.open(p, "rt") as f:
            for row in csv.reader(f):
                lat, lon, conf = float(row[0]), float(row[1]), float(row[3])
                if conf >= 0.70 and w <= lon <= e and so <= lat <= n:
                    g = wkt.loads(row[4])
                    if g.intersects(area):
                        out.append(g)
        p.unlink(missing_ok=True)
    return out


def to_utm(geoms, epsg: int) -> list:
    import geopandas as gpd
    return list(gpd.GeoSeries(geoms, crs=4326).to_crs(epsg))


def place_polygons() -> list[dict]:
    """The sites file's 'place' rows as kecamatan polygons (ADM3, matched by kecamatan name inside the regency the
    row names); a row whose unit is smaller than a kecamatan is excluded through its kecamatan, which is wider."""
    import geopandas as gpd
    import re
    a3 = gpd.read_parquet(rc.VMOUT / "units_adm3.parquet")
    out = []
    for r in sites_file():
        if r["scope"] != "place":
            continue
        m = re.search(r"Kec\.\s+([A-Za-z ]+?)(?:,|$)", r["admin_unit"]) or re.search(r"^([A-Za-z ]+)", r["place"])
        name = m.group(1).strip().lower() if m else r["place"].lower()
        hit = a3[a3["name"].str.lower() == name]
        out.append({"site_id": r["site_id"], "kecamatan": name, "matches": int(len(hit)),
                    "geometry": hit.geometry.union_all() if len(hit) else None})
    return out


def grid() -> None:
    """Per site regency: candidate squares (>= 20 roof pixels), the site squares, exclusion zones."""
    import geopandas as gpd
    from shapely.geometry import box
    require_g1()
    sites = ok_sites()
    OUT.mkdir(parents=True, exist_ok=True)
    by_reg = {}
    for s in sites:
        pt = site_point(s)
        reg = regency_of(pt)
        by_reg.setdefault(reg, []).append({**s, "lon": pt.x, "lat": pt.y})
    u = gpd.read_parquet(rc.VMOUT / "units_adm2.parquet").set_index("bps")
    treated = []
    if (PB / "treated_areas.wkt").exists():
        from shapely import wkt
        treated = [wkt.loads(x) for x in (PB / "treated_areas.wkt").read_text().splitlines() if x.strip()]
    places = place_polygons()
    rc.write_json(OUT / "places.json", [{k: v for k, v in p.items() if k != "geometry"} for p in places])
    for reg, ss in by_reg.items():
        geom = u.loc[reg, "geometry"]
        epsg = utm_epsg(geom.centroid.x, geom.centroid.y)
        polys = to_utm(ob_polygons(geom.bounds), epsg)
        reg_utm = gpd.GeoSeries([geom], crs=4326).to_crs(epsg).iloc[0]
        cands = [c for c in candidates(polys, reg_utm.bounds) if box(*c["bounds"]).centroid.within(reg_utm)]
        site_sq = []
        for s in ss:
            x, y = gpd.GeoSeries.from_xy([s["lon"]], [s["lat"]], crs=4326).to_crs(epsg).iloc[0].coords[0]
            ix, iy = square_index(x, y)
            site_sq.append({"site_id": s["site_id"], "ix": ix, "iy": iy})
        zones = exclusion_zones([box(*square_bounds(q["ix"], q["iy"])) for q in site_sq], to_utm(treated, epsg),
                                to_utm([p["geometry"] for p in places if p["geometry"] is not None], epsg))
        keep = [c for c in cands if not excluded(c["bounds"], zones)]
        rc.write_json(OUT / f"grid_{reg}.json", {"regency": reg, "epsg": epsg, "sites": site_sq,
                                                 "candidates": [{k: (v.tolist() if hasattr(v, "tolist") else v)
                                                                 for k, v in c.items()} for c in keep],
                                                 "candidates_before_exclusion": len(cands),
                                                 "buildings": len(polys)})
        rc.log(f"  grid {reg}: {len(keep)} candidate squares outside the exclusion zones, {len(ss)} sites")


def _grid_squares(g: dict) -> tuple[list, list]:
    def sq(ix, iy, mask=None):
        b = square_bounds(ix, iy)
        return {"ix": ix, "iy": iy, "bounds": b, "mask": np.asarray(mask, bool) if mask is not None else None}
    return [sq(c["ix"], c["iy"], c["mask"]) for c in g["candidates"]], [sq(s["ix"], s["iy"]) for s in g["sites"]]


def s2(window: str) -> None:
    """The roof index of every candidate and site square in one window (before or after)."""
    import geopandas as gpd
    from shapely.geometry import box
    require_g1()
    for p in sorted(OUT.glob("grid_*.json")):
        g = json.loads(p.read_text())
        epsg = g["epsg"]
        cands, sites = _grid_squares(g)
        polys = None
        for sq in sites:                                       # the site squares' own roof pixels
            if sq["mask"] is None:
                if polys is None:
                    geom = gpd.GeoSeries([box(*sq["bounds"])], crs=epsg).to_crs(4326).iloc[0]
                    polys = to_utm(ob_polygons(geom.buffer(0.01).bounds), epsg)
                sq["mask"] = roof_pixels([q for q in polys if q.intersects(box(*sq["bounds"]))], sq["bounds"])
        allsq = sites + cands
        xs = [b for q in allsq for b in (q["bounds"][0], q["bounds"][2])]
        ys = [b for q in allsq for b in (q["bounds"][1], q["bounds"][3])]
        bb = gpd.GeoSeries([box(min(xs), min(ys), max(xs), max(ys))], crs=epsg).to_crs(4326).total_bounds
        items = s2_items(list(bb), WINDOWS[window])
        res = roof_index_window(items, allsq, epsg)
        rc.write_json(OUT / f"s2_{window}_{g['regency']}.json", {
            "window": WINDOWS[window], "items": [it.id for it in items], "regency": g["regency"],
            "sites": [{**{k: v for k, v in q.items() if k != "mask"}, **res[i], "roof_px": int(q["mask"].sum()),
                       "mask": q["mask"].tolist(), "site_id": g["sites"][i]["site_id"]} for i, q in enumerate(sites)],
            "candidates": [{"ix": q["ix"], "iy": q["iy"], "roof_px": int(q["mask"].sum()), **res[len(sites) + i]}
                           for i, q in enumerate(cands)]})
        rc.log(f"  S2 {window} {g['regency']}: {len(items)} scenes, {len(allsq)} squares")


def controls() -> None:
    """100 controls per site: candidates in the same regency, outside every exclusion zone, nearest in
    (roof-pixel count, before-window index), standardised Euclidean distance."""
    out = {}
    for p in sorted(OUT.glob("s2_before_*.json")):
        t = json.loads(p.read_text())
        cand = [c for c in t["candidates"] if np.isfinite(c["index"])]
        feats = np.array([[c["roof_px"], c["index"]] for c in cand])
        for s in t["sites"]:
            idx = nearest_controls((s["roof_px"], s["index"]), feats)
            out[s["site_id"]] = {"regency": t["regency"], "controls": [(cand[i]["ix"], cand[i]["iy"]) for i in idx]}
    rc.write_json(OUT / "controls.json", out)
    rc.log(f"  controls chosen for {len(out)} sites")


def build_g2_table() -> None:
    ctrl = rc.read_json(OUT / "controls.json")
    sites = []
    for sid, c in ctrl.items():
        b = {(q["ix"], q["iy"]): q for q in json.loads((OUT / f"s2_before_{c['regency']}.json").read_text())
             ["candidates"]}
        a = {(q["ix"], q["iy"]): q for q in json.loads((OUT / f"s2_after_{c['regency']}.json").read_text())
             ["candidates"]}
        sb = next(q for q in json.loads((OUT / f"s2_before_{c['regency']}.json").read_text())["sites"]
                  if q["site_id"] == sid)
        sa = next(q for q in json.loads((OUT / f"s2_after_{c['regency']}.json").read_text())["sites"]
                  if q["site_id"] == sid)
        keys = [tuple(k) for k in c["controls"]]
        sites.append({"site_id": sid, "delta": sa["index"] - sb["index"],
                      "controls_delta": [a[k]["index"] - b[k]["index"] for k in keys],
                      "clear_before": sb["clear_per_roof_px"], "clear_after": sa["clear_per_roof_px"],
                      "controls_clear_before_median": float(np.median([b[k]["clear_median"] for k in keys]))})
    rc.write_json(OUT / "g2_table.json", {"sites": sites})


def aef_window(year: int, epsg: int, bounds) -> np.ndarray:
    """De-quantised AlphaEarth 10 m base vectors (h, w, 64) over a UTM box, mosaicked from every file of the zone
    that covers part of it; no-data pixels as NaN. Refuses a grid that is not the squares' 10 m grid."""
    import rasterio
    from rasterio.windows import from_bounds
    from revamp_partA_features import AEF_PUB, aef_index
    idx = aef_index()
    zone = f"{epsg % 100}{'N' if epsg < 32700 else 'S'}"
    x0, y0, x1, y1 = bounds
    rows = idx[(idx["year"] == year) & (idx["utm_zone"] == zone) & (idx["utm_west"] < x1) &
               (idx["utm_east"] > x0) & (idx["utm_south"] < y1) & (idx["utm_north"] > y0)]
    if not len(rows):
        raise SystemExit(f"AlphaEarth {year} {zone}: no file covers {bounds}")
    h, w = int(round((y1 - y0) / PX)), int(round((x1 - x0) / PX))
    out = np.full((h, w, 64), np.nan)
    for _, r in rows.iterrows():
        url = "/vsicurl/" + r["path"].replace("gs://alphaearth_foundations/", AEF_PUB)
        with rasterio.open(url) as src:
            t = src.transform
            if (t.c % 10) or (t.f % 10) or abs(t.a) != PX:
                raise SystemExit("AlphaEarth's grid is not the 10 m grid of the squares; amendment needed")
            ix0, iy0 = max(x0, r["utm_west"]), max(y0, r["utm_south"])
            ix1, iy1 = min(x1, r["utm_east"]), min(y1, r["utm_north"])
            raw = src.read(window=from_bounds(ix0, iy0, ix1, iy1, transform=t))
        v = np.moveaxis(rr.dequantise(raw).astype("float64"), 0, -1)
        v[(raw == -128).any(axis=0)] = np.nan
        r0, c0 = int(round((y1 - iy1) / PX)), int(round((ix0 - x0) / PX))
        out[r0:r0 + v.shape[0], c0:c0 + v.shape[1]] = v
    return out


def aef() -> None:
    """Per site and control: AlphaEarth 2025 and 2027 at the roof pixels; mean cosine distance; the shift vector s."""
    import geopandas as gpd
    ctrl = rc.read_json(OUT / "controls.json")
    rows, diffs_t, diffs_c = [], [], []
    for sid, c in ctrl.items():
        g = json.loads((OUT / f"grid_{c['regency']}.json").read_text())
        epsg = g["epsg"]
        masks = {(q["ix"], q["iy"]): np.asarray(q["mask"], bool) for q in g["candidates"]}
        s2b = json.loads((OUT / f"s2_before_{c['regency']}.json").read_text())
        site = next(q for q in s2b["sites"] if q["site_id"] == sid)

        def cos_of(ix, iy, mask):
            b = square_bounds(ix, iy)
            v0 = aef_window(AEF_YEARS["before"], epsg, b)
            v1 = aef_window(AEF_YEARS["after"], epsg, b)
            m = mask & np.isfinite(v0).all(-1) & np.isfinite(v1).all(-1)
            return float(np.mean(cos_dist(v0[m], v1[m]))) if m.any() else float("nan"), (v1[m] - v0[m])
        smask = np.asarray(site["mask"], bool)
        cs, d = cos_of(site["ix"], site["iy"], smask)
        diffs_t.append(d)
        cc = []
        for k in c["controls"]:
            v, dd = cos_of(k[0], k[1], masks[tuple(k)])
            cc.append(v)
            diffs_c.append(dd)
        rows.append({"site_id": sid, "cos": cs, "controls_cos": cc})
    s_vec = np.concatenate(diffs_t).mean(axis=0) - np.concatenate(diffs_c).mean(axis=0)
    rc.write_json(OUT / "g3_table.json", {"sites": rows})
    np.save(OUT / "shift_vector.npy", s_vec)
    rc.log(f"  AlphaEarth at {len(rows)} sites and their controls; shift vector saved")


def kecamatan_estimates(year_feats: int, aef_year: int, bm_year: int, wp_year: int):
    import pandas as pd
    from revamp_partA_features import F3_COLS, unit_features
    model, meta = frozen_model()
    f = unit_features("adm3", year_feats, aef_year=aef_year, bm_year=bm_year, wp_year=wp_year)
    f["p0_hat"] = model.predict(f[F3_COLS])
    return f


def build_g4_table() -> None:
    import geopandas as gpd
    a3 = gpd.read_parquet(rc.VMOUT / "units_adm3.parquet")
    recode = {r["codab_code"]: r["bps_code"] for r in csv.DictReader(open(rc.DATA / "adm2_recode.csv"))}
    a3["prov"] = a3["adm2_code"].astype(str).map(recode).str[:2]
    before = kecamatan_estimates(2025, 2025, 2025, 2025)
    wp27 = 2027 if (rc.VMOUT / "sums" / "worldpop_2027_adm3.parquet").exists() else 2025
    after = kecamatan_estimates(2027, 2027, 2027, wp27)
    held = set()
    for s in ok_sites():
        pt = site_point(s)
        held |= set(a3[a3.contains(pt)]["uid"].astype(int))
    for p in place_polygons():
        if p["geometry"] is not None:
            held |= set(a3[a3.intersects(p["geometry"])]["uid"].astype(int))
    treated = sorted({int(a3[a3.contains(site_point(s))]["uid"].iloc[0]) for s in ok_sites()})
    b = before.set_index("uid")
    a = after.set_index("uid")
    kec = []
    for t in treated:
        prov = a3.set_index("uid").loc[t, "prov"]
        pool = [int(u) for u in a3[(a3["prov"] == prov)]["uid"] if int(u) not in held]
        feats = np.array([[b.loc[u, "p0_hat"], b.loc[u, "obt_count_pp"]] for u in pool], "float64")
        ok = np.isfinite(feats).all(axis=1)
        pool = [u for u, o in zip(pool, ok) if o]
        idx = nearest_controls((b.loc[t, "p0_hat"], b.loc[t, "obt_count_pp"]), feats[ok], rc.Q8_G["kec_controls"])
        cons = [pool[i] for i in idx]
        kec.append({"uid": t, "treated": (float(b.loc[t, "p0_hat"]), float(a.loc[t, "p0_hat"])),
                    "controls": [(float(b.loc[u, "p0_hat"]), float(a.loc[u, "p0_hat"])) for u in cons],
                    "control_uids": cons})
    rc.write_json(OUT / "g4_table.json", {"kec": kec, "after_worldpop_year": wp27})


def build_g5_table() -> None:
    """The stress test on each treated kecamatan: the shift vector is added to the before-window year's vectors
    (2025), as Amendment 1, item 7 fixes."""
    import geopandas as gpd
    from revamp_partA_features import AEF_COLS, F3_COLS, unit_features
    model, _ = frozen_model()
    s_vec = np.load(OUT / "shift_vector.npy")
    g4 = rc.read_json(OUT / "g4_table.json")
    a3 = gpd.read_parquet(rc.VMOUT / "units_adm3.parquet").set_index("uid")
    base = unit_features("adm3", 2025).set_index("uid")
    rng = np.random.default_rng(rc.SEED)
    out = []
    for k in g4["kec"]:
        geom = a3.loc[k["uid"], "geometry"]
        epsg = utm_epsg(geom.centroid.x, geom.centroid.y)
        gu = gpd.GeoSeries([geom], crs=4326).to_crs(epsg).iloc[0]
        x0, y0, x1, y1 = [math.floor(v / 160) * 160 for v in gu.bounds[:2]] + \
                         [math.ceil(v / 160) * 160 for v in gu.bounds[2:]]
        v = aef_window(AEF_YEARS["before"], epsg, (x0, y0, x1, y1))
        polys = to_utm(ob_polygons(geom.bounds), epsg)
        from shapely import contains_xy
        from shapely.ops import unary_union
        h, w = v.shape[:2]
        cx = x0 + PX * (np.arange(w) + 0.5)
        cy = y1 - PX * (np.arange(h) + 0.5)
        xx, yy = np.meshgrid(cx, cy)
        roof = contains_xy(unary_union(polys), xx, yy) & contains_xy(gu, xx, yy) & np.isfinite(v).all(-1)
        pop = None
        from revamp_partA_features import pop_on_grid
        from rasterio.transform import from_origin
        tr160 = from_origin(x0, y1, 160, 160)
        pop = pop_on_grid(2025, tr160, (h // 16, w // 16), f"EPSG:{epsg}")
        inside160 = contains_xy(gu, x0 + 160 * (np.arange(w // 16) + 0.5)[None, :],
                                y1 - 160 * (np.arange(h // 16) + 0.5)[:, None])
        res = {"uid": k["uid"], "p0_unshifted": float(model.predict(base.loc[[k["uid"]], F3_COLS])[0]),
               "p0_shifted": {}, "roof_px": int(roof.sum())}
        vv = np.where(np.isfinite(v), v, 0.0)
        for share in rc.Q8_G["stress"]:
            m160 = shift_and_rebuild(vv, roof, s_vec, share, rng)
            wv = (m160 * (pop * inside160)[..., None]).reshape(-1, 64).sum(axis=0)
            f2 = wv / np.linalg.norm(wv)
            row = base.loc[[k["uid"]], F3_COLS].copy()
            row[AEF_COLS] = f2
            res["p0_shifted"][str(share)] = float(model.predict(row)[0])
        out.append(res)
    rc.write_json(OUT / "g5_table.json", {"kec": out, "year_shifted": AEF_YEARS["before"],
                                          "rule": "Amendment 1, item 7: the before-window year's vectors (2025)",
                                          "note": "160 m means rebuilt over the kecamatan's bounding box; F2 "
                                                  "recomputed from the pixels inside it, weighted by WorldPop 2025"})


def step(name: str, *args) -> None:
    if name == "g1":
        on = args[1] if len(args) > 1 and args[0] == "--date" else None
        g1(on)
        return
    require_g1()
    if name == "grid":
        return grid()
    if name == "s2":
        return s2(args[0])
    if name == "controls":
        return controls()
    if name == "aef":
        return aef()
    builders = {"g2": build_g2_table, "g4": build_g4_table, "g5": build_g5_table}
    if name in builders and not (OUT / f"{name}_table.json").exists():
        builders[name]()
    tables = {"g2": "g2_table.json", "g3": "g3_table.json", "g4": "g4_table.json", "g5": "g5_table.json"}
    t = rc.read_json(OUT / tables[name])
    if t is None:
        raise SystemExit(f"{tables[name]} is not built yet (grid, s2, controls, aef first)")
    if name == "g2":
        r = g2_from(t)
        rc.record("Q8-G2", "Does Sentinel-2 see the new roofs?", "T = mean |z_i| above the 97.5th percentile of "
                  "1,000 placebo draws: 'Visible'", r["status"], value=r)
    elif name == "g3":
        r = g3_from(t)
        rc.record("Q8-G3", "Does AlphaEarth's picture of the place move?", "treated mean cosine distance above the "
                  "97.5th percentile of the draws: 'Moves'", r["status"], value=r)
    elif name == "g4":
        r = did_from(t)
        rc.record("Q8-G4", "Fooled at the program's real scale?", "|DiD| < 0.5 points or inside the 2.5-97.5 band: "
                  "'Not fooled'", r["status"], value=r)
    elif name == "g5":
        g2r = rc.read_json(rc.CHECKS / "Q8-G2.json", {}).get("status", "")
        g3r = rc.read_json(rc.CHECKS / "Q8-G3.json", {}).get("status", "")
        if g3r == "Moves":
            r = stress_from(t, g2r, g3r)
        else:
            r = {"status": rr.q8_g5_outcome(g2r, g3r, None)}
        rc.record("Q8-G5", "Fooled if the program were big? (stress test)", "runs if Q8-G3 says 'moves': the 30% "
                  "case's score >= 0.5 points 'Fooled at scale'", r["status"], value=r)


if __name__ == "__main__":
    rc.log(f"partB {' '.join(sys.argv[1:])}")
    step(*sys.argv[1:])
