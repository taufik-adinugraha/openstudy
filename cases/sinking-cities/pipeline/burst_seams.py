"""Burst seams in HyP3 multi-burst stacks (decision B6b). Each interferogram is stitched from radar bursts, and the
stitching can leave a constant offset between neighbouring bursts that passes into the fitted rate. For every pair
of neighbouring bursts this finds where the stitch sits inside their footprint overlap, measures the step in the
native line-of-sight rate across it, solves one offset per burst from all the steps and removes it. velocity.py
calls correct() on the native rate before averaging into analysis cells, then keeps the reference rule.

    python burst_seams.py SITE TRACK          (fetch and cache the stack's burst footprints; prints the seams)

Footprints: ASF's SLC-BURST records of the stack's bursts on its first reference date, cached in
data/hyp3/<site>_<track>/burst_footprints.json. Settings: config.BURST_SEAMS.
"""

from __future__ import annotations

import json
import sys

import numpy as np

import config
from common import utcnow, write_json


def stack_bursts(site: str, track: str) -> tuple[str, list[str]]:
    """(first reference date, fullBurstIDs) read from the first pair's product metadata."""
    stack = config.DATA / "hyp3" / f"{site}_{track}"
    first = sorted(d for d in stack.iterdir() if d.is_dir() and d.name.startswith("S1_"))[0]
    txt = (first / f"{first.name}.txt").read_text().splitlines()
    grans = [g.strip() for g in next(ln for ln in txt if ln.startswith("Reference Granule:")).split(":", 1)[1].split(",")]
    rel = first.name.split("_")[1]
    ids = sorted({f"{rel}_{g.split('_')[1]}_{g.split('_')[2]}" for g in grans})
    d = grans[0].split("_")[3][:8]
    return f"{d[:4]}-{d[4:6]}-{d[6:]}", ids


def footprints(site: str, track: str) -> dict:
    cache = config.DATA / "hyp3" / f"{site}_{track}" / "burst_footprints.json"
    if cache.exists():
        return json.loads(cache.read_text())
    import asf_search as asf
    from shapely.geometry import shape
    date, ids = stack_bursts(site, track)
    res = asf.search(dataset=asf.DATASET.SLC_BURST, fullBurstID=ids, start=f"{date}T00:00:00Z",
                     end=f"{date}T23:59:59Z", polarization=asf.POLARIZATION.VV)
    got = {}
    for r in res:
        fb = r.properties["burst"]["fullBurstID"]
        got[fb] = {"scene": r.properties["sceneName"], "wkt": shape(r.geometry).wkt}
    if set(ids) - set(got):
        raise SystemExit(f"{site} {track}: no ASF footprint for {sorted(set(ids) - set(got))} on {date}")
    rec = {"date": date, "source": "ASF SLC-BURST records (asf_search), the stack's first reference date",
           "fetched": utcnow(), "bursts": got}
    write_json(cache, rec)
    return rec


def _profile(s: np.ndarray, v: np.ndarray, s0: float, P: dict):
    """Bin medians of v in strips of P['bin_m'] on either side of s0 (s sorted), within P['half_window_m']."""
    nb = int(P["half_window_m"] // P["bin_m"])
    edges = s0 + P["bin_m"] * np.arange(-nb, nb + 1)
    lo = np.searchsorted(s, edges)
    x, m = [], []
    for i in range(2 * nb):
        if lo[i + 1] - lo[i] >= P["min_px_bin"]:
            x.append((edges[i] + edges[i + 1]) / 2 - s0)
            m.append(float(np.median(v[lo[i]:lo[i + 1]])))
    return np.array(x), np.array(m)


def _fit(x: np.ndarray, m: np.ndarray, P: dict):
    """a + b x + c [x > 0] by least squares; None if either side has too few strips."""
    right = x > 0
    na, nb_ = int((~right).sum()), int(right.sum())
    if na < P["min_bins_side"] or nb_ < P["min_bins_side"]:
        return None
    A = np.column_stack([np.ones_like(x), x, right.astype(float)])
    coef, *_ = np.linalg.lstsq(A, m, rcond=None)
    rss = float(((m - A @ coef) ** 2).sum())
    cov = rss / max(len(m) - 3, 1) * np.linalg.inv(A.T @ A)
    return {"step": float(coef[2]), "se": float(np.sqrt(cov[2, 2])), "rss": rss, "bins_a": na, "bins_b": nb_}


def correct(site: str, track: str, vel: np.ndarray, ok: np.ndarray, X: np.ndarray, Y: np.ndarray, epsg: int,
            ref: np.ndarray | None) -> tuple[np.ndarray, dict]:
    """vel: native line-of-sight rate (mm/yr); ok: the cells allowed to measure a step; X, Y: pixel centres in the
    stack's projected CRS; ref: the primary reference area's pixels (or None). Returns the corrected rate, with
    bursts that no measured seam links to the reference area's burst set to NaN, and the record."""
    import shapely
    from pyproj import Transformer
    from shapely import wkt as swkt
    from shapely.ops import transform as stransform
    P = config.BURST_SEAMS
    fp = footprints(site, track)
    to_xy = Transformer.from_crs(4326, epsg, always_xy=True).transform
    names = sorted(fp["bursts"])
    polys = {b: stransform(to_xy, swkt.loads(fp["bursts"][b]["wkt"])) for b in names}
    inside = {b: shapely.contains_xy(polys[b], X, Y) for b in names}
    sw = {b: int(b.split("_")[2][-1]) for b in names}
    num = {b: int(b.split("_")[1]) for b in names}

    seams = []
    for i, a in enumerate(names):
        for b in names[i + 1:]:
            if sw[a] == sw[b] and abs(num[a] - num[b]) == 1:
                kind, group = "along", f"IW{sw[a]}"
                a_, b_ = (a, b) if num[a] < num[b] else (b, a)
            elif abs(sw[a] - sw[b]) == 1:
                kind, group = "across", f"IW{min(sw[a], sw[b])}|IW{max(sw[a], sw[b])}"
                a_, b_ = (a, b) if sw[a] < sw[b] else (b, a)
            else:
                continue
            ov = polys[a_].intersection(polys[b_])
            if ov.is_empty or ov.area <= 0:
                continue
            rc = np.array(ov.minimum_rotated_rectangle.exterior.coords)[:4]
            e1, e2 = rc[1] - rc[0], rc[2] - rc[1]
            lv, sv = (e1, e2) if np.hypot(*e1) >= np.hypot(*e2) else (e2, e1)
            u, n = lv / np.hypot(*lv), sv / np.hypot(*sv)
            ca, cb = (np.array(polys[k].centroid.coords[0]) for k in (a_, b_))
            if n @ (cb - ca) < 0:
                n = -n
            c = np.array(ov.centroid.coords[0])
            s = (X - c[0]) * n[0] + (Y - c[1]) * n[1]
            t = (X - c[0]) * u[0] + (Y - c[1]) * u[1]
            hw = float(np.hypot(*sv) / 2)
            sel = ok & (inside[a_] | inside[b_]) & (np.abs(t) <= np.hypot(*lv) / 2) \
                & (np.abs(s) <= hw + P["half_window_m"])
            o = np.argsort(s[sel])
            seams.append({"a": a_, "b": b_, "kind": kind, "group": group, "overlap_width_m": round(2 * hw),
                          "_s": s, "_ss": s[sel][o], "_vv": vel[sel][o]})

    # one stitch position per group: the merge rule is the same for every seam of a kind in a subswath
    s0_of = {}
    for g in sorted({sm["group"] for sm in seams}):
        grp = [sm for sm in seams if sm["group"] == g]
        live = [sm for sm in grp if _fit(*_profile(sm["_ss"], sm["_vv"], 0.0, P), P) is not None]
        if not live:
            continue
        hw = min(sm["overlap_width_m"] for sm in live) / 2
        best = None
        for s0 in np.arange(-hw + P["search_step_m"], hw - P["search_step_m"] + 1e-6, P["search_step_m"]):
            fits = [_fit(*_profile(sm["_ss"], sm["_vv"], s0, P), P) for sm in live]
            if any(f is None for f in fits):
                continue
            tot = sum(f["rss"] for f in fits)
            if best is None or tot < best[0]:
                best = (tot, float(s0))
        if best is not None:
            s0_of[g] = best[1]
    for sm in seams:
        s0 = s0_of.get(sm["group"])
        f = _fit(*_profile(sm["_ss"], sm["_vv"], s0, P), P) if s0 is not None else None
        sm.update({"s0_m": s0, "used": f is not None, **({k: f[k] for k in ("step", "se", "bins_a", "bins_b")}
                                                        if f else {})})

    # which burst each pixel came from: one footprint, or the side of the stitch inside an overlap
    cand = {b: inside[b].copy() for b in names}
    for sm in sorted(seams, key=lambda q: q["kind"] != "along"):
        right = sm["_s"] >= (sm["s0_m"] if sm["s0_m"] is not None else 0.0)
        both = cand[sm["a"]] & cand[sm["b"]]
        cand[sm["a"]][both & right] = False
        cand[sm["b"]][both & ~right] = False
    owner = np.full(vel.shape, -1, np.int32)
    for k, b in enumerate(names):
        owner[cand[b] & (owner < 0)] = k
    lost = ok & (owner < 0)
    if lost.any():                       # outside every footprint (the products' outer edge): the nearest burst
        pts = shapely.points(X[lost], Y[lost])
        owner[lost] = np.argmin(np.column_stack([shapely.distance(pts, polys[b]) for b in names]), axis=1)

    # offsets per burst, anchored on the burst holding most of the reference area
    used = [sm for sm in seams if sm["used"]]
    counts = np.bincount(owner[ref & (owner >= 0)], minlength=len(names)) if ref is not None else None
    anchor = names[int(np.argmax(counts))] if counts is not None and counts.sum() else \
        names[int(np.argmax(np.bincount(owner[ok & (owner >= 0)], minlength=len(names))))]
    linked, frontier = {anchor}, [anchor]
    while frontier:
        x = frontier.pop()
        for sm in used:
            for p, q in ((sm["a"], sm["b"]), (sm["b"], sm["a"])):
                if p == x and q not in linked:
                    linked.add(q)
                    frontier.append(q)
    nodes = sorted(linked)
    off = dict.fromkeys(names, 0.0)
    resid = []
    eqs = [sm for sm in used if sm["a"] in linked and sm["b"] in linked]
    if eqs and len(nodes) > 1:
        col = {b: i for i, b in enumerate(x for x in nodes if x != anchor)}
        A = np.zeros((len(eqs), len(col)))
        y = np.array([sm["step"] for sm in eqs])
        w = 1.0 / np.maximum(np.array([sm["se"] for sm in eqs]), 1e-3)
        for i, sm in enumerate(eqs):
            if sm["b"] in col:
                A[i, col[sm["b"]]] += 1.0
            if sm["a"] in col:
                A[i, col[sm["a"]]] -= 1.0
        sol, *_ = np.linalg.lstsq(A * w[:, None], y * w, rcond=None)
        for b, i in col.items():
            off[b] = float(sol[i])
        resid = (y - A @ sol).tolist()
    offv = np.array([off[b] for b in names])
    out = vel - np.where(owner >= 0, offv[np.maximum(owner, 0)], 0.0).astype(vel.dtype)
    unlinked = [b for b in names if b not in linked]
    for b in unlinked:
        out[owner == names.index(b)] = np.nan
    shift = 0.0
    if ref is not None and (ref & (owner >= 0)).any():   # the reference area keeps its median rate
        shift = float(np.median(offv[owner[ref & (owner >= 0)]]))
        out += shift
    rec = {"rule": "decisions.B6b, config.BURST_SEAMS", "footprints": {"date": fp["date"], "source": fp["source"]},
           "settings": P, "stitch_position_m": s0_of, "anchor": anchor, "reference_shift_mm_yr": shift,
           "seams": [{k: v for k, v in sm.items() if not k.startswith("_")} for sm in seams],
           "offsets_mm_yr": off, "equation_residuals_mm_yr": resid,
           "bursts": {b: {"valid_pixels": int((ok & (owner == k)).sum()), "linked": b in linked}
                      for k, b in enumerate(names)},
           "unlinked_valid_pixels": int(sum((ok & (owner == names.index(b))).sum() for b in unlinked)),
           "pixels_outside_footprints": int(lost.sum())}
    return out, rec


if __name__ == "__main__":
    site, track = sys.argv[1], sys.argv[2]
    fp = footprints(site, track)
    print(json.dumps({"date": fp["date"], "bursts": sorted(fp["bursts"])}, indent=1))
