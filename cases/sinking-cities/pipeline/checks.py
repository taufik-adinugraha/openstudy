"""The pre-registered checks of the sinking-cities case, scored exactly as config.py writes them: G-S1, G-S2, G-S3,
G-S4, G-S5, G-S6 and G-S9 (G-S7, G-S8 and G-S10 to G-S12 are not scored in this step). Written and committed on
2026-11-24 before any of these checks was computed on real data; the readings applied where the text leaves a choice
are listed in READINGS and in every record.

    python checks.py inputs                     open every input and print metadata only (no statistic)
    python checks.py run G-S1 [G-S2 ...]        score; writes data/checks/<id>.json
    python checks.py summary                    data/checks/SUMMARY.md from the records
  options
    --chain SITE/TRACK=licsar|hyp3              a track's HISTORY source (default: data/chains.json), for a re-score
    --variant NAME                              write data/checks/<id>.NAME.json, beside the first records

Per site and per check: the statistics, the outcome (config.OUTCOME_STATUS) and any not-testable reason; the
check-level outcome by the registered rule (AGG for the per-site checks) with the n it rests on; phase-2 sites as their
own line that decides nothing; never-processed phase-1 sites as 'pending' (not processed: they wait for data).
"""

from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import math
import re
import subprocess
import time
import warnings

import h5py
import numpy as np
from osgeo import gdal, ogr, osr

import burst_seams
import checks_core as cc
import config
import gnss_rate
from common import clip_box, disc_centres, utcnow
from velocity import fit_rates, land_mask

gdal.UseExceptions()
warnings.simplefilter("ignore", RuntimeWarning)

D = config.DATA
OUT = D / "checks"
G = config.GRID_DEG
C = config.CMP_DEG
GATE = {g["id"]: g for g in config.GATES}
P1, P2 = config.PHASE1, config.PHASE2
A, DIS, INC, NT, PEN = cc.AGREES, cc.DISAGREES, cc.INCONCLUSIVE, cc.NOT_TESTABLE, cc.PENDING
assert cc.OUTCOME_STATUS == config.OUTCOME_STATUS
HISTORY = (cc.d8(config.HISTORY[0]), cc.d8(config.HISTORY[1]))
DENSE_END = cc.d8(config.DENSE_ERA[1])                        # 2021-12-22, Sentinel-1B's last scene at our sites
S1B_LAST = cc.d8(config.FLEET_DATES["s1b_last"])
OVERRIDE: dict = {}                                            # --chain
VARIANT: str | None = None                                     # --variant
INPUTS: set = set()                                            # files read by the check being scored
NOT_PROCESSED = "not processed: no stack of this site has been processed yet (the site waits for data)"

READINGS = {
    "agg": ("AGG with n < 3 (config: 'not testable if n < 3 (pending if the missing sites only wait for data)'): the "
            "check is pending when the phase-1 sites that wait only for data could bring n to 3 or more; otherwise not "
            "testable. The four phase-1 sites never processed (hcmc, mekong, bangkok, manila) are the ones waiting. "
            "Confirmed by the owner, 2026-11-24 (reading 1)."),
    "gs1_semarang": ("Semarang-Demak's HISTORY chain (LiCSAR + LiCSBAS on both tracks) ran with the registered settings "
                     "and LiCSBAS step 15 masked every pixel (gaveup.reason), so 0 of its built-up land cells hold a valid "
                     "HISTORY rate: G-S1 has no not-testable clause, and the share 0 'disagrees' (the rule as written; "
                     "owner, 2026-11-24, reading 2). The same holds for Surabaya's phase-2 line: 54A was fully masked, "
                     "and 3D's 2023 gap year keeps it out of the HISTORY vertical."),
    "gs9d": ("G-S9 (d) as written: '(d) agrees if every district agrees; disagrees if any disagrees'. A district that "
             "is not testable (fewer than 100 cells, or no HISTORY field) keeps (d) from agreeing (reading 3)."),
    "gs9c": ("G-S9 (c): one ratio pooled over every phase-1 site and track, over the sites' valid land cells (config: "
             "'a site = the land cells of its bbox'; (c) names no built-up restriction), with the shares of flagged "
             "cells and of searchable break dates both pooled; per-track ratios beside (reading 4)."),
    "gs9a": ("G-S9 (a): the plain detector's threshold is set on synthetic negatives built the same way on the "
             "LiCSAR frames outside AI_HELDOUT_ORBITS that hold >= 2,000 quiet cells (Jakarta 47D, Pekalongan 25A), "
             "all sampled cells serving as negatives; it is tested on the only processed AI_HELDOUT_FRAMES frame, "
             "Jakarta 098A_09673_121312 (reading 5)."),
    "years": ("Thin and gap years are counted from Sentinel-1 scenes per track-year (config THIN_YEAR_SCENES and "
              "GAP_YEAR_SCENES), as data/coverage.json records them (2026-10-20; data/coverage.2026-09-26.json for "
              "sites that file does not cover). This adds a thin year 2025 for Jakarta 47D (reading 6)."),
    "tier": ("A refitted window's velocity tier is its calendar length (2022-01-01..2023-12-31 is 2.0 years, so the "
             "'2-3 years' tier: c + v t + annual, >= 30 dates)."),
    "reference": ("Every refitted window is referenced by REFERENCE_RULE as the velocity step does it (velocity.py): "
                  "every date shifted so that the median over the primary disc's valid cells is 0 (stable discs); "
                  "where two stacks are compared or combined, the primary disc is the first one holding >= 20 valid "
                  "cells in each (HyP3 discs counted in 80 m pixels, as velocity.py counts them)."),
    "b6b": "Every HyP3 rate refitted on a window gets decision B6b's burst-seam correction (burst_seams.correct).",
    "cmp": ("A comparison cell (CMP_DEG) is the median of its valid analysis cells of the site (land, in the box) when "
            ">= 20% of its 25 analysis cells are valid; it is built-up when its mean GHSL 2020 built-up fraction is "
            ">= 0.20 (the definition G-S10 writes for CMP_DEG cells)."),
    "gs3": ("G-S3: the InSAR rate at a station is the median, over the valid analysis cells within 250 m, of each cell's "
            "rate refitted on the station-track window; the LOS unit vector at the station is the median of the same "
            "cells' E, N, U. Two thirds and one third are exact fractions (the threshold's 0.667 and 0.334 are their "
            "rounded values)."),
    "gs4b": "G-S4 (b) uses (a)'s cell rule in W and in Bw, including its 200-common-cell minimum.",
    "gs5": ("G-S5: each chain's own inversion, fitted on the acquisition dates the two share inside "
            "2024-01-01..2025-12-31; a clause with fewer than 200 common cells (min_cells, 'as G-S4') is not testable. "
            "The check rule ('agrees if every testable clause agrees') is applied over the clauses testable now; "
            "clauses that wait for data are listed as pending."),
}


# ── small helpers ───────────────────────────────────────────────────────────────────────────────────
def used(*paths) -> None:
    for p in paths:
        INPUTS.add(str(p))


def rel(p) -> str:
    try:
        return str(p.relative_to(config.ROOT))
    except (ValueError, AttributeError):
        return str(p)


_SHA: dict = {}


def fingerprint(path: str) -> dict:
    from pathlib import Path
    p = Path(path)
    if not p.exists():
        return {"path": rel(p), "exists": False}
    if path not in _SHA:
        h = hashlib.sha256()
        with open(p, "rb") as f:
            for chunk in iter(lambda: f.read(1 << 22), b""):
                h.update(chunk)
        _SHA[path] = h.hexdigest()
    st = p.stat()
    return {"path": rel(p), "bytes": st.st_size, "modified": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(st.st_mtime)),
            "sha256": _SHA[path]}


def code_info() -> dict:
    def git(*a):
        return subprocess.run(["git", "-C", str(config.REPO)] + list(a), capture_output=True, text=True).stdout.strip()
    pipe = "cases/sinking-cities/pipeline"
    return {"commit": git("rev-parse", "HEAD"), "commit_date": git("log", "-1", "--format=%cI"),
            "uncommitted_changes_in_pipeline": git("status", "--porcelain", "--", pipe).splitlines(),
            "checks.py_blob": git("hash-object", f"{pipe}/checks.py"),
            "checks_core.py_blob": git("hash-object", f"{pipe}/checks_core.py")}


def config_definitions() -> dict:
    """The common definitions, quoted from config.py's comment block."""
    txt = (config.ROOT / "pipeline" / "config.py").read_text().splitlines()
    i0 = next(i for i, ln in enumerate(txt) if ln.startswith("# ── common definitions"))
    out, name = {}, None
    for ln in txt[i0 + 1:]:
        if not ln.startswith("#"):
            break
        head, body = ln[2:15].strip(), ln[15:].strip()
        if head:
            name = head
            out[name] = body
        elif name:
            out[name] += " " + body
    return out


DEFS = config_definitions()


def r6(x):
    if x is None:
        return None
    if isinstance(x, (float, np.floating)):
        return None if not math.isfinite(float(x)) else round(float(x), 4)
    return x


def clean(o):
    if isinstance(o, dict):
        return {str(k): clean(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)):
        return [clean(v) for v in o]
    if isinstance(o, (np.integer,)):
        return int(o)
    if isinstance(o, (np.floating, float)):
        return r6(o)
    if isinstance(o, (np.bool_,)):
        return bool(o)
    if isinstance(o, dt.date):
        return o.isoformat()
    return o


def line(outcome: str, **kw) -> dict:
    d = {"outcome": outcome, "status": cc.OUTCOME_STATUS[outcome]}
    d.update(kw)
    return d


# ── sites, grids, layers ────────────────────────────────────────────────────────────────────────────
_GRID: dict = {}


def site_grid(site: str) -> dict:
    """The analysis grid of a site's clip, with land, box, GHSL 2020 built-up fraction (as velocity.built_share)."""
    if site in _GRID:
        return _GRID[site]
    w, s, e, n = clip_box(site)
    nx, ny = int(round((e - w) / G)), int(round((n - s) / G))
    lon_c = w + (np.arange(nx) + 0.5) * G
    lat_c = n - (np.arange(ny) + 0.5) * G
    src = D / "static" / "ghsl_built_s_2020_3ss" / f"{site}.tif"
    used(src, D / "static" / "natural_earth" / "ne_10m_land.zip")
    frac = gdal.Warp("", str(src), format="MEM", outputBounds=(w, s, e, n), width=nx, height=ny,
                     resampleAlg="average").ReadAsArray().astype(float)
    cell3 = (3 / 3600 * 111320.0) * (3 / 3600 * 110574.0) * np.cos(np.radians(lat_c))[:, None]
    frac = frac / cell3
    land = land_mask(lon_c, lat_c)
    bw, bs, be, bn = config.SITES[site]["bbox"]
    inbox = (lon_c[None, :] >= bw) & (lon_c[None, :] <= be) & (lat_c[:, None] >= bs) & (lat_c[:, None] <= bn)
    lay = cc.cmp_layout(w, n, nx, ny, G, C)
    built_cmp = cc.cmp_mean(frac, lay) >= config.BUILT_MIN_FRAC
    cmp_in = ((lay["lon"][None, :] >= bw) & (lay["lon"][None, :] <= be) & (lay["lat"][:, None] >= bs)
              & (lay["lat"][:, None] <= bn))
    g = {"site": site, "w": w, "s": s, "e": e, "n": n, "nx": nx, "ny": ny, "lon": lon_c, "lat": lat_c, "frac": frac,
         "land": land, "inbox": inbox, "cells": land & inbox, "built": (frac >= config.BUILT_MIN_FRAC) & land & inbox,
         "lay": lay, "built_cmp": built_cmp & cmp_in, "cmp_in": cmp_in}
    _GRID[site] = g
    return g


def hav_km(lon, lat, lon0, lat0):
    lon, lat = np.radians(lon), np.radians(lat)
    lo0, la0 = math.radians(lon0), math.radians(lat0)
    a = np.sin((lat - la0) / 2) ** 2 + math.cos(la0) * np.cos(lat) * np.sin((lon - lo0) / 2) ** 2
    return 2 * 6371.0 * np.arcsin(np.sqrt(a))


def near_cells(site: str, lon0: float, lat0: float, radius_km: float) -> np.ndarray:
    g = site_grid(site)
    LON, LAT = np.meshgrid(g["lon"], g["lat"])
    return hav_km(LON, LAT, lon0, lat0) <= radius_km


def io_classes(site: str) -> np.ndarray:
    """Impact Observatory 2020 class of each analysis cell: the most common class of the 10 m map inside the cell,
    a tie going to the lower class number (decision B1), from 100 nearest-neighbour samples per cell."""
    g = site_grid(site)
    tifs = sorted((D / "static" / "io_lulc").glob(f"{site}_2020_*.tif"))
    used(*tifs)
    src = str(tifs[0]) if len(tifs) == 1 else gdal.BuildVRT("/vsimem/io.vrt", [str(t) for t in tifs])
    k = 10
    arr = gdal.Warp("", src, format="MEM", dstSRS="EPSG:4326", outputBounds=(g["w"], g["s"], g["e"], g["n"]),
                    width=g["nx"] * k, height=g["ny"] * k, resampleAlg="near", dstNodata=0).ReadAsArray()
    b = arr.reshape(g["ny"], k, g["nx"], k)
    cnt = np.stack([(b == c).sum(axis=(1, 3)) for c in range(12)])
    return np.argmax(cnt, axis=0).astype(np.uint8)


# ── scene-based thin and gap years (reading 6) ──────────────────────────────────────────────────────
_SC: dict = {}


def scenes(site: str, track: str) -> dict:
    if (site, track) not in _SC:
        for fn in ("coverage.json", "coverage.2026-09-26.json"):
            c = json.loads((D / fn).read_text())
            t = c.get("sites", {}).get(site, {}).get("tracks", {}).get(track)
            if t and t.get("scenes_per_year"):
                used(D / fn)
                _SC[(site, track)] = {"per_year": {int(y): int(v) for y, v in t["scenes_per_year"].items()}, "file": fn}
                break
        else:
            raise SystemExit(f"no scene counts for {site} {track}")
    return _SC[(site, track)]


def gap_years(site: str, track: str, start: dt.date, end: dt.date) -> list[int]:
    py = scenes(site, track)["per_year"]
    return [y for y in cc.whole_years(start, end) if py.get(y, 0) < config.GAP_YEAR_SCENES]


def thin_or_gap_years(site: str, track: str, start: dt.date, end: dt.date) -> list[int]:
    py = scenes(site, track)["per_year"]
    return [y for y in range(start.year, end.year + 1) if py.get(y, 0) < config.THIN_YEAR_SCENES]


# ── stacks: a track's displacement series on its native grid, with its chain's mask ──────────────────
class Stack:
    """kind 'licsbas' (TS dir with cum.h5, mm) or 'mintpy' (timeseries.h5, m). read(r0, r1, idx) gives mm, positive
    towards the satellite, dates x rows x cols."""

    def __init__(self, site: str, track: str, kind: str, path):
        self.site, self.track, self.kind, self.path = site, track, kind, path
        g = site_grid(site)
        if kind == "licsbas":
            self.h5 = path / "cum.h5"
            used(self.h5)
            with h5py.File(self.h5, "r") as h:
                self.dates = [cc.d8(str(x)) for x in h["imdates"][()]]
                self.L, self.W = h["cum"].shape[1:]
                self.chunk_rows = (h["cum"].chunks or (1, 64, 1))[1]
                lat1, lon1 = float(h["corner_lat"][()]), float(h["corner_lon"][()])
                dlat, dlon = float(h["post_lat"][()]), float(h["post_lon"][()])
                unit = {}
                geoc = path.parent / ("GEOCml1GACOS" if path.name.endswith("GACOS") else "GEOCml1")
                for k in ("E", "N", "U"):
                    unit[k] = (h[f"{k}.geo"][()] if f"{k}.geo" in h else
                               np.fromfile(geoc / f"{k}.geo", np.float32).reshape(self.L, self.W))
            self.E, self.N, self.U = (unit[k].astype(np.float64) for k in ("E", "N", "U"))
            lat = lat1 + dlat * np.arange(self.L)
            lon = lon1 + dlon * np.arange(self.W)
            self.LON, self.LAT = np.meshgrid(lon, lat)
            mf = path / "results" / "mask"
            if mf.exists():
                used(mf)
                mask = np.fromfile(mf, np.float32).reshape(self.L, self.W) == 1
                self.mask_note = "LiCSBAS step 15 mask (results/mask)"
            else:
                mask = np.zeros((self.L, self.W), bool)
                self.mask_note = "no results/mask: LiCSBAS step 15 masked every pixel (see the step-15 log)"
            land = land_mask(lon, lat)
            self.ok = mask & land
            ix = np.floor((self.LON - g["w"]) / G + 1e-9).astype(int)
            iy = np.floor((g["n"] - self.LAT) / G + 1e-9).astype(int)
        else:
            from pyproj import Transformer
            self.h5 = path / "timeseries.h5"
            used(self.h5, path / "maskTempCoh.h5", path / "inputs" / "geometryGeo.h5")
            with h5py.File(self.h5, "r") as h:
                at = dict(h.attrs)
                self.dates = [cc.d8(x.decode()) for x in h["date"][()]]
                self.L, self.W = h["timeseries"].shape[1:]
                self.chunk_rows = (h["timeseries"].chunks or (1, 64, 1))[1]
            x0, y0, dx, dy = (float(at[k]) for k in ("X_FIRST", "Y_FIRST", "X_STEP", "Y_STEP"))
            self.epsg = int(at.get("EPSG", 0)) or (32600 + int(str(at["UTM_ZONE"])[:-1]) if str(at["UTM_ZONE"]).endswith("N")
                                                  else 32700 + int(str(at["UTM_ZONE"])[:-1]))
            xs = x0 + dx * (np.arange(self.W) + 0.5)
            ys = y0 + dy * (np.arange(self.L) + 0.5)
            self.X, self.Y = np.meshgrid(xs, ys)
            self.LON, self.LAT = Transformer.from_crs(self.epsg, 4326, always_xy=True).transform(self.X, self.Y)
            with h5py.File(path / "maskTempCoh.h5", "r") as m:
                mask = m["mask"][()].astype(bool)
            with h5py.File(path / "inputs" / "geometryGeo.h5", "r") as gg:
                inc = np.radians(gg["incidenceAngle"][()].astype(np.float64))
                az = np.radians(gg["azimuthAngle"][()].astype(np.float64))
            self.U = np.cos(inc)
            self.E = -np.sin(inc) * np.sin(az)        # MintPy azimuthAngle: ground to satellite, from north, anticlockwise
            self.N = np.sin(inc) * np.cos(az)
            ix = np.floor((self.LON - g["w"]) / G + 1e-9).astype(int)
            iy = np.floor((g["n"] - self.LAT) / G + 1e-9).astype(int)
            inside = (ix >= 0) & (ix < g["nx"]) & (iy >= 0) & (iy < g["ny"])
            land = np.zeros((self.L, self.W), bool)
            land[inside] = g["land"][iy[inside], ix[inside]]
            self.ok = mask & land & inside
            self.mask_note = "MintPy temporal coherence >= 0.70 (maskTempCoh.h5), on land, inside the clip"
        inside = (ix >= 0) & (ix < g["nx"]) & (iy >= 0) & (iy < g["ny"])
        self.ix, self.iy, self.inside = np.where(inside, ix, -1), np.where(inside, iy, -1), inside
        self.ok &= inside
        self.key = (site, track, kind, str(path))

    def read(self, r0: int, r1: int, idx) -> np.ndarray:
        with h5py.File(self.h5, "r") as h:
            d = h["cum" if self.kind == "licsbas" else "timeseries"]
            a = d[:, r0:r1, :]
        a = a[np.asarray(idx, dtype=np.int64)].astype(np.float64)
        return a if self.kind == "licsbas" else a * 1000.0

    def read_box(self, r0, r1, c0, c1, idx) -> np.ndarray:
        with h5py.File(self.h5, "r") as h:
            d = h["cum" if self.kind == "licsbas" else "timeseries"]
            a = d[:, r0:r1, c0:c1]
        a = a[np.asarray(idx, dtype=np.int64)].astype(np.float64)
        return a if self.kind == "licsbas" else a * 1000.0

    def rows_per_block(self, n: int) -> int:
        k = max(1, int(6e7 // max(1, n * self.W * 8)) // self.chunk_rows)
        return k * self.chunk_rows


_STACK: dict = {}


def chain_of(site: str, track: str) -> str:
    """The registered HISTORY chain (data/chains.json 'chain_registered' where an amendment such as B7 changed 'chain',
    else 'chain'); --chain SITE/TRACK=... (with --variant) scores another chain beside the first records."""
    if f"{site}/{track}" in OVERRIDE:
        return OVERRIDE[f"{site}/{track}"]
    rec = json.loads((D / "chains.json").read_text())["sites"][site][track]
    used(D / "chains.json")
    return rec.get("chain_registered", rec["chain"])


def history_track(site: str, track: str) -> dict:
    """A HISTORY track's source (data/chains.json or --chain) and state: ok, all_masked or not_processed."""
    chain = chain_of(site, track)
    if chain == "licsar":
        root = D / "licsbas" / f"{site}_{track}"
        ts = root / "TS_GEOCml1GACOS"
        if not (ts / "cum.h5").exists():
            return {"chain": chain, "state": "not_processed", "path": rel(ts)}
        if (ts / "results" / "mask").exists():
            return {"chain": chain, "state": "ok", "path": rel(ts), "ts": ts}
        if (root / "gaveup.reason").exists():
            used(root / "gaveup.reason", root / "logs" / "step15.log")
            log = (root / "logs" / "step15.log").read_text() if (root / "logs" / "step15.log").exists() else ""
            kept = [ln.strip() for ln in log.splitlines() if ln.startswith(("Masked pixels", "Kept pixels", "- n_gap",
                                                                            "- n_ifg_noloop", "- n_unw"))]
            ev = {"gaveup.reason": (root / "gaveup.reason").read_text().strip(), "step15_log": kept}
            if (root / "run_stats.run1.json").exists():
                used(root / "run_stats.run1.json")
                r1 = json.loads((root / "run_stats.run1.json").read_text())
                ev["first_run_step15 (kept in the record, decision B2a)"] = r1.get("steps", {}).get("15")
            return {"chain": chain, "state": "all_masked", "path": rel(ts), "evidence": ev}
        return {"chain": chain, "state": "not_processed", "path": rel(ts), "note": "LiCSBAS run incomplete"}
    work = D / "mintpy" / f"{site}_{track}_history"
    if (work / "timeseries.h5").exists():
        return {"chain": chain, "state": "ok", "path": rel(work), "work": work}
    return {"chain": chain, "state": "not_processed", "path": rel(work)}


def history_stack(site: str, track: str) -> Stack | None:
    k = ("history", site, track)
    if k not in _STACK:
        h = history_track(site, track)
        if h["state"] != "ok":
            _STACK[k] = None
        else:
            _STACK[k] = Stack(site, track, "licsbas", h["ts"]) if h["chain"] == "licsar" else \
                Stack(site, track, "mintpy", h["work"])
    return _STACK[k]


def tracks_of(site: str) -> list[str]:
    return list(config.SITES[site]["tracks"])          # ascending first, as decompose.py was called


def history_state(site: str) -> dict:
    """The HISTORY site-rate field of a site: its tracks' states and, by the gap-year rule, which tracks enter it."""
    trs = tracks_of(site)
    st = {t: history_track(site, t) for t in trs}
    if all(v["state"] == "not_processed" for v in st.values()):
        return {"state": "not_processed", "tracks": st}
    gaps = {t: gap_years(site, t, *HISTORY) for t in trs}
    if not any(gaps.values()):
        enter = trs
    elif all(gaps.values()):
        nd = {t: len([d for d in (history_stack(site, t).dates if history_stack(site, t) else [])
                      if HISTORY[0] <= d <= HISTORY[1]]) for t in trs}
        enter = [max(trs, key=lambda t: nd[t])]
    else:
        enter = [t for t in trs if not gaps[t]]
    states = {st[t]["state"] for t in enter}
    if "not_processed" in states:
        state = "not_processed"
    elif states == {"all_masked"}:
        state = "empty"
    else:
        state = "ok"
    return {"state": state, "tracks": st, "gap_years": gaps, "entering": enter}


def history_field(site: str) -> dict:
    """The HISTORY site-rate field (config 'vertical'): decompose.py's output where the site's tracks were processed."""
    hs = history_state(site)
    if hs["state"] != "ok":
        return hs
    f = {k: D / "velocity" / f"{site}_history_{k}.tif" for k in ("vert", "source", "east")}
    if not f["vert"].exists():
        raise SystemExit(f"{site}: {rel(f['vert'])} missing: run velocity.py licsbas-units and decompose.py first")
    used(f["vert"], f["source"])
    hs["vert"] = gdal.Open(str(f["vert"])).ReadAsArray().astype(np.float64)
    hs["source"] = gdal.Open(str(f["source"])).ReadAsArray().astype(np.uint8)
    g = site_grid(site)
    if hs["vert"].shape != (g["ny"], g["nx"]):
        raise SystemExit(f"{site}: HISTORY field is not on the site's analysis grid")
    hs["valid"] = np.isfinite(hs["vert"])
    return hs


def processed(site: str) -> bool:
    return history_state(site)["state"] != "not_processed" or any(
        (D / "mintpy" / f"{site}_{t}_monitor" / "timeseries.h5").exists() for t in tracks_of(site))


# ── windows: refit a stack's rate on a window (the velocity definition) ─────────────────────────────
_FIELD: dict = {}


def _disc_pixels(stack: Stack):
    """Native pixels within REF_DISC_KM of each of the site's discs (cell or pixel centres), in order."""
    out = []
    for kind, name, lon, lat in disc_centres(stack.site):
        if kind == "tie":
            raise NotImplementedError("tie discs (Bangkok, Manila, Hanoi) are not used by any processed site")
        m = hav_km(stack.LON, stack.LAT, lon, lat) <= config.REF_DISC_KM
        rr, cc_ = np.where(m)
        out.append({"kind": kind, "name": name, "rows": (rr.min(), rr.max() + 1) if rr.size else None,
                    "cols": (cc_.min(), cc_.max() + 1) if cc_.size else None, "mask": m})
    return out


def _disc_series(stack: Stack, idx, min_dates: int) -> list[dict]:
    res = []
    for i, d in enumerate(_disc_pixels(stack)):
        if d["rows"] is None:
            res.append({"id": f"R{i + 1}", "name": d["name"], "valid": 0})
            continue
        (r0, r1), (c0, c1) = d["rows"], d["cols"]
        box = stack.read_box(r0, r1, c0, c1, idx)
        m = d["mask"][r0:r1, c0:c1] & stack.ok[r0:r1, c0:c1]
        nd = np.isfinite(box).sum(axis=0)
        v = m & (nd >= min_dates)
        res.append({"id": f"R{i + 1}", "name": d["name"], "valid": int(v.sum()),
                    "series": np.nanmedian(box[:, v], axis=1) if v.any() else None,
                    "pixels": (np.where(v)[0] + r0, np.where(v)[1] + c0)})
    return res


def window_fields(stacks: list[Stack], start: dt.date, end: dt.date, dates_sel=None, seams: bool = True) -> dict:
    """Each stack's LOS rate refitted on start..end, referenced to one primary disc valid in every stack, mapped to the
    analysis grid; HyP3 rates corrected for burst seams (B6b). Cached per window."""
    key = (tuple(s.key for s in stacks), start, end, tuple(sorted(dates_sel)) if dates_sel else None, seams)
    if key in _FIELD:
        return _FIELD[key]
    length = cc.calendar_years(start, end)
    tr = cc.tier(length)
    if tr is None:
        raise ValueError(f"window {start}..{end} is under one year")
    tname, min_dates, semi = tr
    sels = []
    for s in stacks:
        idx = [i for i, d in enumerate(s.dates) if start <= d <= end and (dates_sel is None or d in dates_sel)]
        sels.append((idx, np.array([cc.decyear(s.dates[i]) for i in idx])))
    discs = [_disc_series(s, idx, min_dates) if len(idx) >= min_dates else [] for s, (idx, _) in zip(stacks, sels)]
    names = [f"R{i + 1}" for i in range(len(disc_centres(stacks[0].site)))]
    primary = next((k for k in range(len(names)) if discs and all(len(dd) > k and dd[k]["valid"] >= config.REF_MIN_CELLS
                                                                       for dd in discs)), None)
    res = {"window": [start, end], "length_years": round(length, 3), "tier": tname, "min_dates": min_dates,
           "semi_annual": semi, "primary_disc": None if primary is None else names[primary],
           "discs_tried": [[{k: v for k, v in d.items() if k in ("id", "name", "valid")} for d in dd] for dd in discs],
           "stacks": []}
    g = site_grid(stacks[0].site)
    for s, (idx, t), dd in zip(stacks, sels, discs):
        rec = {"site": s.site, "track": s.track, "kind": s.kind, "path": rel(s.path), "dates": len(idx),
               "first": s.dates[idx[0]] if idx else None, "last": s.dates[idx[-1]] if idx else None}
        if primary is None or len(idx) < min_dates:
            rec["unusable"] = ("fewer dates than the tier needs" if len(idx) < min_dates else
                               "no disc holds >= 20 valid cells in every stack (unreferenced)")
            for k in ("los", "vert1", "eunit", "uunit", "nunit"):
                rec[k] = np.full((g["ny"], g["nx"]), np.nan, np.float32)
            rec["valid"] = np.zeros((g["ny"], g["nx"]), bool)
            rec["native_ok"] = np.zeros((s.L, s.W), bool)
            rec["t"], rec["idx"], rec["ref_series"] = t, idx, None
            res["stacks"].append(rec)
            continue
        ref = dd[primary]["series"]
        vel = np.full((s.L, s.W), np.nan)
        nd = np.zeros((s.L, s.W), np.int32)
        step = s.rows_per_block(len(idx))
        for r0 in range(0, s.L, step):
            r1 = min(s.L, r0 + step)
            Y = s.read(r0, r1, idx) - ref[:, None, None]
            v, n_ = fit_rates(t, Y.reshape(len(idx), -1), min_dates, semi)
            vel[r0:r1] = v.reshape(r1 - r0, s.W)
            nd[r0:r1] = n_.reshape(r1 - r0, s.W)
        ok = s.ok & (nd >= min_dates) & np.isfinite(vel)
        corr = None
        if s.kind == "mintpy" and seams:
            refpix = np.zeros((s.L, s.W), bool)
            refpix[dd[primary]["pixels"]] = True
            used(D / "hyp3" / f"{s.site}_{s.track}" / "burst_footprints.json")
            v2, seam = burst_seams.correct(s.site, s.track, vel.astype(np.float32), ok, s.X, s.Y, s.epsg, refpix)
            v2 = v2.astype(np.float64)
            corr = vel - v2                                  # the rate offset removed at each pixel
            ok &= np.isfinite(v2)
            vel = v2
            rec["burst_seams"] = {"stitch_position_m": seam["stitch_position_m"],
                                  "steps_mm_yr": {f"{q['a']}|{q['b']}": round(q["step"], 2) for q in seam["seams"] if q["used"]},
                                  "offsets_mm_yr": {b: round(v, 2) for b, v in seam["offsets_mm_yr"].items()},
                                  "unlinked_valid_pixels": seam["unlinked_valid_pixels"],
                                  "reference_shift_mm_yr": round(seam["reference_shift_mm_yr"], 3)}
        if s.kind == "licsbas":
            out = {k: np.full((g["ny"], g["nx"]), np.nan, np.float32) for k in ("los", "vert1", "eunit", "uunit", "nunit")}
            m = s.inside
            out["eunit"][s.iy[m], s.ix[m]] = s.E[m]
            out["uunit"][s.iy[m], s.ix[m]] = s.U[m]
            out["nunit"][s.iy[m], s.ix[m]] = s.N[m]
            out["los"][s.iy[ok], s.ix[ok]] = vel[ok]
            out["vert1"][s.iy[ok], s.ix[ok]] = (vel / s.U)[ok]
            rec.update(out)
            rec["valid"] = np.isfinite(rec["los"])
        else:
            for k, arr in (("los", vel), ("vert1", vel / s.U), ("eunit", s.E), ("uunit", s.U), ("nunit", s.N)):
                ssum = np.zeros((g["ny"], g["nx"]))
                cnt = np.zeros((g["ny"], g["nx"]))
                np.add.at(ssum, (s.iy[ok], s.ix[ok]), arr[ok])
                np.add.at(cnt, (s.iy[ok], s.ix[ok]), 1)
                rec[k] = np.where(cnt > 0, ssum / np.maximum(cnt, 1), np.nan).astype(np.float32)
            rec["valid"] = cnt > 0
            rec["corr_rate_native"] = corr
        rec["native_ok"] = ok
        rec["ref_series"] = ref
        rec["t"], rec["idx"] = t, idx
        res["stacks"].append(rec)
    _FIELD[key] = res
    return res


def window_vertical(site: str, start: dt.date, end: dt.date, stacks: list[Stack]) -> dict:
    """A window's site-rate field (config 'vertical'): two-geometry where both tracks are valid and neither has a gap
    year in the window, one-look elsewhere, by the gap-year rule."""
    wf = window_fields(stacks, start, end)
    a, d = wf["stacks"]
    gaps = {s.track: gap_years(site, s.track, start, end) for s in stacks}
    dec = cc.decompose(a["los"], d["los"], a["eunit"], a["uunit"], d["eunit"], d["uunit"], bool(gaps[stacks[0].track]),
                       bool(gaps[stacks[1].track]), a["dates"], d["dates"])
    dec.update({"gap_years": gaps, "fields": wf})
    return dec


# ── series of analysis cells (G-S9) ─────────────────────────────────────────────────────────────────
def cell_series(stack: Stack, idx, ref: np.ndarray, want: np.ndarray, min_dates: int, vertical: bool = False,
                corr_rate: np.ndarray | None = None, t: np.ndarray | None = None, pix_ok: np.ndarray | None = None):
    """Referenced series of the wanted analysis cells: LiCSBAS, the cell's pixel; HyP3, the mean of its valid 80 m
    pixels (as velocity.py averages their rates). vertical: each pixel's series divided by its U (one-look);
    corr_rate: B6b's rate offset per pixel removed as a trend; pix_ok: the native pixels a window field kept (else
    the chain's mask). Returns (flat cell index, dates x cells)."""
    okm = stack.ok if pix_ok is None else pix_ok
    g = site_grid(stack.site)
    cid = np.full(g["ny"] * g["nx"], -1, np.int64)
    flat = np.where(want.ravel())[0]
    cid[flat] = np.arange(flat.size)
    S = np.zeros((flat.size, len(idx)))
    N = np.zeros((flat.size, len(idx)))
    step = stack.rows_per_block(len(idx))
    for r0 in range(0, stack.L, step):
        r1 = min(stack.L, r0 + step)
        iy, ix = stack.iy[r0:r1], stack.ix[r0:r1]
        c = np.where(stack.inside[r0:r1], cid[np.maximum(iy, 0) * g["nx"] + np.maximum(ix, 0)], -1)
        sel = (c >= 0) & okm[r0:r1]
        if not sel.any():
            continue
        Y = stack.read(r0, r1, idx)[:, sel] - ref[:, None]
        nd = np.isfinite(Y).sum(axis=0)
        keep = nd >= min_dates
        if not keep.any():
            continue
        Y = Y[:, keep]
        if corr_rate is not None:
            Y = Y - corr_rate[r0:r1][sel][keep][None, :] * (t - t[0])[:, None]
        if vertical:
            Y = Y / stack.U[r0:r1][sel][keep][None, :]
        ci = c[sel][keep]
        np.add.at(S, ci, np.nan_to_num(Y.T))
        np.add.at(N, ci, np.isfinite(Y.T))
    have = N.max(axis=1) > 0
    out = np.where(N > 0, S / np.maximum(N, 1), np.nan)[have]
    return flat[have], out.T


# ── outcome helpers for per-site checks ─────────────────────────────────────────────────────────────
def phase_lines(sites_lines: dict) -> dict:
    p1 = {s: sites_lines[s]["outcome"] for s in P1}
    out = {"phase1": cc.agg(p1)}
    out["phase1"]["agg_quoted"] = DEFS["AGG"]
    out["phase2"] = {"decides_nothing": True, "phases_quoted": DEFS["phases"],
                     "sites": {s: sites_lines[s]["outcome"] for s in P2}}
    return out


def unprocessed_line() -> dict:
    return line(PEN, reason=NOT_PROCESSED)


# ═════════════════════════════════════ G-S1 ═════════════════════════════════════════════════════════
def gs1() -> dict:
    th = GATE["G-S1"]["threshold"]
    sites, beside = {}, {}
    for site in P1 + P2:
        if not processed(site):
            sites[site] = unprocessed_line()
            continue
        g = site_grid(site)
        hf = history_field(site)
        built, cells = g["built"], g["cells"]
        if hf["state"] == "not_processed":
            sites[site] = line(PEN, reason="HISTORY not processed (no HISTORY stack of the entering tracks)",
                               history=clean({t: {k: v for k, v in x.items() if k not in ("ts", "work")}
                                              for t, x in hf["tracks"].items()}))
            continue
        valid = hf["valid"] if hf["state"] == "ok" else np.zeros_like(built)
        src = hf["source"] if hf["state"] == "ok" else np.zeros(built.shape, np.uint8)
        nb, nv = int(built.sum()), int((built & valid).sum())
        share = nv / nb if nb else float("nan")
        st = {"built_up_land_cells": nb, "built_up_cells_with_valid_history_rate": nv, "share": share,
              "field_state": hf["state"], "entering_tracks": hf["entering"], "gap_years_in_history": hf["gap_years"],
              "tracks": {t: {k: v for k, v in x.items() if k not in ("ts", "work")} for t, x in hf["tracks"].items()}}
        out = cc.rule_gs1(share, th)
        note = None
        if hf["state"] == "empty":
            note = READINGS["gs1_semarang"]
        sites[site] = line(out, statistics=clean(st), **({"note": note} if note else {}))
        # beside, deciding nothing: farmland classes and all land; the share with a decomposed rate
        io = io_classes(site)
        b = {}
        for nm, code in config.FARMLAND_CLASSES.items():
            m = cells & (io == code)
            b[f"io2020_{nm}"] = {"cells": int(m.sum()), "valid_share": (valid & m).sum() / m.sum() if m.sum() else None}
        fm = cells & np.isin(io, list(config.FARMLAND_CLASSES.values()))
        b["io2020_water_flooded_vegetation_crops"] = {"cells": int(fm.sum()),
                                                      "valid_share": (valid & fm).sum() / fm.sum() if fm.sum() else None}
        b["all_land"] = {"cells": int(cells.sum()), "valid_share": (valid & cells).sum() / cells.sum()}
        b["decomposed_share_of_built_up"] = ((src == 1) & built).sum() / nb if nb else None
        b["decomposed_share_of_land"] = ((src == 1) & cells).sum() / cells.sum()
        b["io_majority_rule"] = "decision B1 (most common class, tie to the lower class number), 100 samples per cell"
        if hf["state"] == "ok":
            v = hf["vert"][built & valid]
            med, p10 = float(np.median(v)), float(np.percentile(v, 10))
            b["site_rate"] = {"definition_quoted": DEFS["site rate"], "reference": "R1 (the HISTORY fields' primary disc)",
                              "median_vertical_mm_yr": med, "p10_mm_yr": p10, "contrast_p10_minus_median_mm_yr": p10 - med,
                              "share_of_measured_built_up_sinking_faster_than_10_mm_yr": float(np.mean(v < -10.0)),
                              "publishable": share >= 0.40,
                              "one_look_label": ("one-look vertical (assumes no horizontal motion)"
                                                 if not (hf["source"][built & valid] == 1).all() else None)}
        beside[site] = clean(b)
    return {"sites": sites, "beside": beside, **phase_lines(sites),
            "readings": [READINGS["agg"], READINGS["gs1_semarang"], READINGS["years"]]}


# ═════════════════════════════════════ G-S2 ═════════════════════════════════════════════════════════
def gs2() -> dict:
    th = GATE["G-S2"]["threshold"]
    sites = {}
    for site in P1 + P2:
        decl = config.NOT_TESTABLE_DECLARED["G-S2"].get(site)
        if not processed(site):
            sites[site] = line(NT, reason=f"declared before any result: {decl}") if decl else unprocessed_line()
            continue
        if decl:
            sites[site] = line(NT, reason=f"declared before any result: {decl}")
            continue
        hf = history_field(site)
        if hf["state"] == "not_processed":
            sites[site] = line(PEN, reason="HISTORY not processed")
            continue
        g = site_grid(site)
        valid = hf["valid"] if hf["state"] == "ok" else np.zeros((g["ny"], g["nx"]), bool)
        discs = []
        for i, (kind, name, lon, lat) in enumerate(disc_centres(site)):
            m = near_cells(site, lon, lat, config.REF_DISC_KM) & valid
            rec = {"id": f"R{i + 1}", "kind": kind, "name": name, "valid_cells": int(m.sum()), "A_mm_yr": 0.0}
            if kind == "tie":
                raise NotImplementedError("tie discs are not used by any processed site")
            if m.sum() >= th["min_disc_cells"]:
                rec["median_v_mm_yr"] = float(np.median(hf["vert"][m]))
            discs.append(rec)
        ok = [d for d in discs if "median_v_mm_yr" in d]
        if len(ok) < th["min_discs"]:
            why = ("its HISTORY field holds no valid cell" if hf["state"] == "empty" else
                   f"fewer than {th['min_discs']} discs hold >= {th['min_disc_cells']} valid cells")
            sites[site] = line(NT, reason=why, discs=clean(discs))
            continue
        pairs = []
        for i in range(len(ok)):
            for j in range(i + 1, len(ok)):
                Dij = abs((ok[i]["median_v_mm_yr"] - ok[j]["median_v_mm_yr"]) - (ok[i]["A_mm_yr"] - ok[j]["A_mm_yr"]))
                pairs.append({"pair": f"{ok[i]['id']}-{ok[j]['id']}", "D_mm_yr": Dij})
        mx = max(p["D_mm_yr"] for p in pairs)
        g_ = site_grid(site)
        v = hf["vert"][g_["built"] & valid]
        sites[site] = line(cc.rule_gs2(mx, th), statistics=clean({"max_D_mm_yr": mx, "pairs": pairs, "discs": discs,
                                                                  "published_median_R1_mm_yr": float(np.median(v)),
                                                                  "field": "HISTORY site-rate field (decompose.py), referenced to R1"}))
    return {"sites": sites, **phase_lines(sites), "readings": [READINGS["agg"], READINGS["years"]]}


# ═════════════════════════════════════ G-S3 ═════════════════════════════════════════════════════════
def station_window(site: str, station: str, stacks: list[Stack]):
    t, *_ = gnss_rate.read_series(station)
    sol = sorted(d for d in (cc.date_of(x) for x in t) if HISTORY[0] <= d <= HISTORY[1])
    if not sol:
        return None, "no GNSS solution inside HISTORY"
    eps = [[d for d in s.dates if HISTORY[0] <= d <= HISTORY[1]] for s in stacks]
    start = max([sol[0]] + [e[0] for e in eps])
    end = min([sol[-1]] + [e[-1] for e in eps])
    if end <= start:
        return None, "the station's solutions and the track's dates do not overlap"
    gaps = sorted({y for s in stacks for y in gap_years(site, s.track, start, end)} |
                  {y for s in stacks for y in scenes_gap_partial(site, s.track, start, end)})
    w = cc.stretch_without(start, end, gaps)
    if w is None:
        return None, "no stretch without a gap year"
    return w, None


def scenes_gap_partial(site: str, track: str, start: dt.date, end: dt.date) -> list[int]:
    """Gap years that the window only partly covers (a gap year cuts a window wherever it lies)."""
    py = scenes(site, track)["per_year"]
    return [y for y in range(start.year, end.year + 1) if py.get(y, 0) < config.GAP_YEAR_SCENES]


def insar_at(site: str, fld: dict, lon: float, lat: float) -> dict:
    m = near_cells(site, lon, lat, config.STATION_RADIUS_M / 1000.0)
    v = m & fld["valid"]
    out = {"cells_within_250m": int(m.sum()), "valid_cells": int(v.sum())}
    if v.sum() >= config.STATION_MIN_CELLS:
        out.update({"los_mm_yr": float(np.median(fld["los"][v])), "E": float(np.median(fld["eunit"][v])),
                    "N": float(np.median(fld["nunit"][v])), "U": float(np.median(fld["uunit"][v]))})
    return out


def gnss_window_rate(station: str, start: dt.date, end: dt.date) -> dict:
    g = next(v["gnss"][station] for v in config.SITES.values() if station in v["gnss"])
    used(D / "gnss" / ("ngl" if g["src"] == "ngl" else "susilo") /
         (f"{station}.tenv3" if g["src"] == "ngl" else f"{station}_clean_Noff1site.rneu"))
    return gnss_rate.rate(station, start.isoformat(), end.isoformat())


def gs3_absolute(site: str, station: str) -> dict:
    """Beside, deciding nothing: the site-rate vertical against GNSS up, tolerance max(5.0, 0.15 x |GNSS|)."""
    st = [history_stack(site, t) for t in tracks_of(site)]
    if any(s is None for s in st):
        return {"outcome": "not computed", "reason": "the site has no HISTORY field on both tracks "
                                                     f"({', '.join(t + ': ' + history_track(site, t)['state'] for t in tracks_of(site))})"}
    w, why = station_window(site, station, st)
    if why:
        return {"outcome": "not computed", "reason": why}
    start, end = w
    gr = gnss_window_rate(station, start, end)
    rec = {"window": [start, end], "gnss": gr, "published_whole_record_mm_yr":
           next(v["gnss"][station] for v in config.SITES.values() if station in v["gnss"]).get("pub_mm")}
    if not gr["usable"]:
        rec["outcome"] = "not computed"
        rec["reason"] = "GNSS window not usable (GNSS_RATE_RULE: >= 2.5 years and >= 250 daily solutions)"
        return rec
    wf = window_fields(st, start, end)
    lon, lat = config.GNSS_COORDS[station]
    at = [insar_at(site, f, lon, lat) for f in wf["stacks"]]
    rec["insar"] = {s.track: a for s, a in zip(st, at)}
    gaps = {s.track: gap_years(site, s.track, start, end) for s in st}
    have = [("los_mm_yr" in a) for a in at]
    if all(have) and not any(gaps.values()):
        a, d = at
        det = a["E"] * d["U"] - d["E"] * a["U"]
        vu = (a["E"] * d["los_mm_yr"] - d["E"] * a["los_mm_yr"]) / det
        rec["insar_vertical"] = {"mm_yr": vu, "how": "two-geometry"}
    elif any(have):
        k = next(i for i, h in enumerate(have) if h and not gaps[st[i].track])
        rec["insar_vertical"] = {"mm_yr": at[k]["los_mm_yr"] / at[k]["U"],
                                 "how": f"one-look vertical from {st[k].track} (assumes no horizontal motion)"}
    else:
        rec["outcome"] = "not computed"
        rec["reason"] = "fewer than 5 valid cells within 250 m on both tracks"
        return rec
    diff = rec["insar_vertical"]["mm_yr"] - gr["vu_mm"]
    tol = max(5.0, 0.15 * abs(gr["vu_mm"]))
    rec.update({"difference_mm_yr": diff, "tolerance_mm_yr": tol, "within_tolerance": abs(diff) <= tol,
                "outcome": "within tolerance" if abs(diff) <= tol else "outside tolerance",
                "reference": f"InSAR relative to {wf['primary_disc']}; GNSS {gr.get('station')} in its own frame"})
    return rec


def gs3() -> dict:
    th = GATE["G-S3"]["threshold"]
    sites, beside = {}, {}
    for site in P1 + P2:
        S = config.SITES[site]
        decl = config.NOT_TESTABLE_DECLARED["G-S3"].get(site)
        if not processed(site):
            sites[site] = line(NT, reason=f"declared before any result: {decl}") if decl else unprocessed_line()
            continue
        # beside: single-location and monument_risk stations by the absolute comparison
        for st, gg in S["gnss"].items():
            if gg["role"] in ("beside_only", "monument_risk"):
                beside[f"{site}/{st}"] = clean({"role": gg["role"], **gs3_absolute(site, st)})
        if decl:
            sites[site] = line(NT, reason=f"declared before any result: {decl}")
            continue
        hs = history_state(site)
        tracks = [t for t in tracks_of(site) if history_track(site, t)["state"] == "ok"]
        if not tracks:
            sites[site] = line(NT, reason=f"no HISTORY track with valid cells ({hs['state']})")
            continue
        locs = [st for st, gg in S["gnss"].items() if gg["role"] in ("validate", "tie")]
        groups: list[list[str]] = []
        for st in locs:                                     # co-located (< 1 km) stations are one location
            for grp in groups:
                if config._km(config.GNSS_COORDS[st], config.GNSS_COORDS[grp[0]]) < config.COLOCATED_KM:
                    grp.append(st)
                    break
            else:
                groups.append([st])
        if any(len(gp) > 1 for gp in groups):
            raise NotImplementedError("co-located stations: not met at any processed site")
        comps, per_track = [], {}
        for trk in tracks:
            stk = history_stack(site, trk)
            e = {}
            info = {}
            for (st,) in groups:
                gg = S["gnss"][st]
                lon, lat = config.GNSS_COORDS[st]
                inside_disc = any(hav_km(lon, lat, dl, dla) <= config.REF_DISC_KM for _, _, dl, dla in disc_centres(site))
                (w, why) = station_window(site, st, [stk])
                rec = {"role": gg["role"], "inside_a_reference_disc": bool(inside_disc)}
                if why:
                    rec["not_scored"] = why
                    info[st] = rec
                    continue
                start, end = w
                gr = gnss_window_rate(st, start, end)
                rec.update({"window": [start, end], "window_years": cc.calendar_years(start, end), "gnss": gr})
                if not gr["usable"]:
                    rec["not_scored"] = "GNSS window not usable (>= 2.5 years and >= 250 daily solutions)"
                    info[st] = rec
                    continue
                fld = window_fields([stk], start, end)
                f = fld["stacks"][0]
                at = insar_at(site, f, lon, lat)
                rec.update({"insar": at, "reference_disc": fld["primary_disc"], "tier": fld["tier"],
                            "insar_dates": f["dates"]})
                if "los_mm_yr" not in at:
                    rec["not_scored"] = f"fewer than {config.STATION_MIN_CELLS} valid cells within 250 m"
                    info[st] = rec
                    continue
                g_los = gr["ve_mm"] * at["E"] + gr["vn_mm"] * at["N"] + gr["vu_mm"] * at["U"]
                rec.update({"gnss_los_mm_yr": g_los, "e_mm_yr": at["los_mm_yr"] - g_los})
                e[st] = rec["e_mm_yr"]
                info[st] = rec
            for st, rec in info.items():
                if st not in e:
                    continue
                others = [e[o] for o in e if o != st]
                if not others:
                    rec["not_scored"] = "no other location on this track"
                    continue
                rec["d_mm_yr"] = e[st] - float(np.mean(others))
                if rec["role"] == "validate" and not rec["inside_a_reference_disc"]:
                    rec["outcome"] = cc.rule_gs3_pair(rec["d_mm_yr"], th)
                    comps.append(rec["outcome"])
                else:
                    rec["outcome"] = "not scored (tie location, or inside a reference disc)"
            per_track[trk] = info
        n_loc = len([1 for (st,) in groups if any(st in per_track[t] and "e_mm_yr" in per_track[t][st] for t in per_track)])
        if n_loc < th["min_locations"] or not comps:
            sites[site] = line(NT, reason=f"{n_loc} location(s) with a usable comparison; the rule needs >= "
                                          f"{th['min_locations']} of which >= 1 is scored",
                               statistics=clean(per_track))
            continue
        out = cc.rule_gs3_site(comps)
        sites[site] = line(out, statistics=clean({"station_track": per_track, "comparisons": len(comps),
                                                  "agree": comps.count(A), "disagree": comps.count(DIS),
                                                  "inconclusive": comps.count(INC)}))
        for st, gg in S["gnss"].items():
            if gg["role"] == "validate":
                beside[f"{site}/{st}"] = clean({"role": gg["role"], **gs3_absolute(site, st)})
    return {"sites": sites, "beside": beside, **phase_lines(sites),
            "note": "After 2021 no Java site has independent validation (the Susilo series end on 2021-12-31).",
            "readings": [READINGS["agg"], READINGS["gs3"], READINGS["reference"], READINGS["tier"], READINGS["years"],
                         READINGS["b6b"]]}


# ═════════════════════════════════════ G-S4 ═════════════════════════════════════════════════════════
def cmp_pair(site: str, fa: np.ndarray, fb: np.ndarray):
    g = site_grid(site)
    a, _ = cc.cmp_aggregate(fa, g["cells"], g["lay"], config.CMP_MIN_VALID)
    b, _ = cc.cmp_aggregate(fb, g["cells"], g["lay"], config.CMP_MIN_VALID)
    m = g["built_cmp"] & np.isfinite(a) & np.isfinite(b)
    return a[m], b[m]


def geometry_stats(a: np.ndarray, b: np.ndarray) -> dict:
    return {"common_cells": int(a.size), "MAD_mm_yr": cc.mad(a, b) if a.size else None,
            "r": cc.pearson(a, b) if a.size else None, "range_mm_yr": cc.spread((a + b) / 2) if a.size else None,
            "median_difference_mm_yr": float(np.median(a - b)) if a.size else None}


def gs4() -> dict:
    th = GATE["G-S4"]["threshold"]
    sites, beside = {}, {}
    for site in P1 + P2:
        if not processed(site):
            sites[site] = unprocessed_line()
            continue
        trs = tracks_of(site)
        st = [history_stack(site, t) for t in trs]
        clauses = {}
        if any(s is None for s in st):
            why = ", ".join(f"{t}: {history_track(site, t)['state']}" for t in trs)
            sites[site] = line(NT, reason=f"no HISTORY-chain stack with valid cells on both tracks ({why})")
            continue
        # (a) dense years
        gy = {t: gap_years(site, t, dt.date(2017, 1, 1), dt.date(2021, 12, 31)) for t in trs}
        run = cc.longest_run(list(range(2017, 2022)), set(gy[trs[0]]) | set(gy[trs[1]]))
        if len(run) < th["min_whole_years"]:
            clauses["a"] = line(NT, reason=f"the longest run of whole years without a gap year is {len(run)}")
        else:
            wa = (dt.date(run[0], 1, 1), min(dt.date(run[-1], 12, 31), DENSE_END))
            wf = window_fields(st, *wa)
            a, b = cmp_pair(site, wf["stacks"][0]["vert1"], wf["stacks"][1]["vert1"])
            s4 = geometry_stats(a, b)
            s4.update({"window": list(wa), "tier": wf["tier"], "primary_disc": wf["primary_disc"],
                       "dates": {x["track"]: x["dates"] for x in wf["stacks"]}})
            if a.size < th["min_cells"]:
                clauses["a"] = line(NT, reason=f"{a.size} common comparison cells < {th['min_cells']}", statistics=clean(s4))
            else:
                clauses["a"] = line(cc.rule_gs4a(s4["MAD_mm_yr"], s4["r"], s4["range_mm_yr"], th), statistics=clean(s4))
            # beside: R-3, the decomposed east-west rate over the dense era
            dec = cc.decompose(wf["stacks"][0]["los"], wf["stacks"][1]["los"], wf["stacks"][0]["eunit"],
                               wf["stacks"][0]["uunit"], wf["stacks"][1]["eunit"], wf["stacks"][1]["uunit"],
                               False, False, 1, 1)
            g = site_grid(site)
            ew = dec["east"][(dec["source"] == 1) & g["cells"]]
            ewb = dec["east"][(dec["source"] == 1) & g["built"]]
            beside[site] = clean({"R-3_east_west_dense_era": {
                "window": list(wa), "two_geometry_land_cells": int(ew.size),
                "share_of_them_with_abs_east_over_5_mm_yr": float(np.mean(np.abs(ew) > 5)) if ew.size else None,
                "built_up_cells": int(ewb.size),
                "built_up_share_abs_east_over_5_mm_yr": float(np.mean(np.abs(ewb) > 5)) if ewb.size else None,
                "median_east_mm_yr": float(np.median(ew)) if ew.size else None}})
        # (b) one-satellite years
        decl = config.NOT_TESTABLE_DECLARED["G-S4 (b)"].get(site)
        gyb = {t: gap_years(site, t, dt.date(2022, 1, 1), dt.date(2024, 12, 31)) for t in trs}
        runb = cc.longest_run([2022, 2023, 2024], set(gyb[trs[0]]) | set(gyb[trs[1]]))
        if len(runb) < th["min_whole_years"]:
            clauses["b"] = line(NT, reason=(f"declared before any result: {decl}" if decl else
                                            f"W is {len(runb)} whole year(s) (under 2)"))
        else:
            k = len(runb)
            W = (dt.date(runb[0], 1, 1), dt.date(2025, 4, 12) if 2024 in runb else dt.date(runb[-1], 12, 31))
            Bw = (dt.date(2022 - k, 1, 1), dt.date(2021, 12, 31))
            res = {}
            for nm, win in (("W", W), ("Bw", Bw)):
                wf = window_fields(st, *win)
                a, b = cmp_pair(site, wf["stacks"][0]["vert1"], wf["stacks"][1]["vert1"])
                res[nm] = geometry_stats(a, b)
                res[nm].update({"window": list(win), "tier": wf["tier"], "primary_disc": wf["primary_disc"],
                                "dates": {x["track"]: x["dates"] for x in wf["stacks"]},
                                "thin_or_gap_years_in_window": {t: thin_or_gap_years(site, t, *win) for t in trs}})
            small = [nm for nm in res if res[nm]["common_cells"] < th["min_cells"]]
            if small:
                clauses["b"] = line(NT, reason=f"fewer than {th['min_cells']} common comparison cells in "
                                               f"{' and '.join(small)} ((a)'s cell rule)", statistics=clean(res))
            else:
                res["MAD_W_minus_MAD_Bw_mm_yr"] = res["W"]["MAD_mm_yr"] - res["Bw"]["MAD_mm_yr"]
                clauses["b"] = line(cc.rule_gs4b(res["W"]["MAD_mm_yr"], res["Bw"]["MAD_mm_yr"], th),
                                    statistics=clean(res))
        site_out = cc.every_testable([c["outcome"] for c in clauses.values()])
        sites[site] = line(site_out, clauses=clauses,
                           **({"published_label": "the no-horizontal-motion assumption failed G-S4 here"}
                              if site_out == DIS else {}))
    return {"sites": sites, "beside": beside, **phase_lines(sites),
            "readings": [READINGS["agg"], READINGS["gs4b"], READINGS["cmp"], READINGS["reference"], READINGS["tier"],
                         READINGS["years"], READINGS["b6b"]]}


# ═════════════════════════════════════ G-S5 ═════════════════════════════════════════════════════════
GS5_WINDOW = (dt.date(2024, 1, 1), dt.date(2025, 12, 31))
GS5_TS = "TS_GEOCml1"                     # --gs5-ts: the uncorrected run's TS folder (TS_GEOCml1M for option 2)
GS5_RUN = {"TS_GEOCml1": ("run_stats.json", "step15.log", "GEOCml1"),                  # gs5_licsbas.py
           "TS_GEOCml1M": ("run_stats_gacosmask.json", "gacosmask_step15.log", "GEOCml1M")}   # gs5_gacosmask.py


def _pairs(f) -> list[str]:
    return [ln.split()[0] for ln in f.read_text().splitlines() if ln.strip() and not ln.startswith("#")] \
        if f.exists() else []


def gs5_diagnostics(site: str, track: str) -> dict:
    """Facts about the uncorrected LiCSBAS run beside the GACOS-corrected HISTORY run on the same pairs (added at the
    coordinator's request on 2026-11-24, after the 98A run's step-15 result was seen; descriptive only)."""
    root = D / "licsbas" / f"{site}_{track}_gs5"
    ts = root / GS5_TS
    _, log15, din = GS5_RUN[GS5_TS]
    hist = D / "licsbas" / f"{site}_{track}"
    w8 = (GS5_WINDOW[0].strftime("%Y%m%d"), GS5_WINDOW[1].strftime("%Y%m%d"))
    inwin = lambda p: p[:8] >= w8[0] and p[9:17] <= w8[1]          # noqa: E731
    used(ts / "info" / "11ifg_stats.txt", ts / "info" / "12bad_ifg.txt", ts / "info" / "12network_gap_info.txt",
         root / "logs" / log15, hist / "TS_GEOCml1GACOS" / "info" / "11ifg_stats.txt",
         hist / "TS_GEOCml1GACOS" / "info" / "12bad_ifg.txt")
    g_all, g_bad = set(_pairs(ts / "info" / "11ifg_stats.txt")), set(_pairs(ts / "info" / "12bad_ifg.txt"))
    h_all = {p for p in _pairs(hist / "TS_GEOCml1GACOS" / "info" / "11ifg_stats.txt") if inwin(p)}
    h_bad = {p for p in _pairs(hist / "TS_GEOCml1GACOS" / "info" / "12bad_ifg.txt") if inwin(p)}
    out = {"pairs_in_window_uncorrected_run": len(g_all), "same_pairs_in_the_HISTORY_run": len(h_all & g_all),
           "step12_rejected_without_step03": len(g_bad), "step12_rejected_with_step03_HISTORY_run": len(h_bad & g_all),
           "rejected_in_both": len(g_bad & h_bad), "rejected_only_without_step03": len(g_bad - h_bad),
           "rejected_only_with_step03": len((h_bad & g_all) - g_bad)}
    gi = ts / "info" / "12network_gap_info.txt"
    if gi.exists():
        lines = [ln.strip() for ln in gi.read_text().splitlines() if ln.strip()]
        out["network_after_step12"] = lines
        parts = [re.match(r"(\d{8})-(\d{8}) \(([\d.]+), (\d+)\)", ln) for ln in lines]
        parts = [(m.group(1), m.group(2), float(m.group(3)), int(m.group(4))) for m in parts if m]
        if parts:
            big = max(parts, key=lambda x: x[2])
            out["largest_connected_part"] = {"from": big[0], "to": big[1], "years": big[2], "dates": big[3]}
    lg = root / "logs" / log15
    if lg.exists():
        out["step15_log"] = [ln.strip() for ln in lg.read_text().splitlines()
                             if ln.startswith(("- ", "Masked pixels", "Kept pixels", "All pixels"))]
    # the pixels LiCSBAS step 03 blanks: where an epoch's GACOS map has no value (0 or NaN, LiCSBAS03op_GACOS)
    sl = hist / "GEOCml1GACOS" / "sltd"
    ml = root / din
    if sl.exists() and ml.exists():
        par = {}
        for ln in (ml / "slc.mli.par").read_text().splitlines():
            k, _, v = ln.partition(":")
            if v.split():
                par[k.strip()] = v.split()[0]
        W, L = int(par["range_samples"]), int(par["azimuth_lines"])
        hole, holes = {}, []
        dates = sorted({p[:8] for p in g_all} | {p[9:17] for p in g_all})
        for d in dates:
            f = sl / f"{d}.sltd.geo"
            if f.exists():
                a = np.fromfile(f, np.float32).reshape(L, W)
                hole[d] = (a == 0) | ~np.isfinite(a)
                holes.append(float(hole[d].mean()))
        out["epochs_with_a_gacos_map"] = f"{len(hole)} of {len(dates)}"
        if holes:
            out["clip_share_without_gacos_value"] = {"mean": float(np.mean(holes)), "min": float(np.min(holes)),
                                                     "max": float(np.max(holes))}
        sh_un, sh_in = [], []
        for p in sorted(g_all):
            f = ml / p / f"{p}.unw"
            if f.exists() and p[:8] in hole and p[9:17] in hole:
                u = np.fromfile(f, np.float32).reshape(L, W)
                un = np.isfinite(u) & (u != 0)
                hh = hole[p[:8]] | hole[p[9:17]]
                sh_un.append(float(un.mean()))
                sh_in.append(float((un & hh).mean()))
        if sh_in:
            out["clip_share_unwrapped_by_licsar"] = float(np.mean(sh_un))
            out["clip_share_unwrapped_where_gacos_has_no_value"] = float(np.mean(sh_in))
            out["pairs_measured"] = len(sh_in)
    out["why"] = ("LiCSBAS step 03 (LiCSBAS03op_GACOS) subtracts each pair's delay difference and also leaves blank every "
                  "pixel where either date's GACOS map has no value; without step 03 those pixels, unwrapped by LiCSAR, "
                  "enter the loop check of step 12 (as amendment B6a found for HyP3). Per-date delays themselves cancel "
                  "around a loop.")
    return out


def gs5_clause(site: str, track: str) -> dict:
    th = GATE["G-S5"]["threshold"]
    if chain_of(site, track) != "licsar":
        return line(NT, reason=("not a clause in this scoring: G-S5 (b) covers tracks whose HISTORY is LiCSAR, and this "
                                f"track's HISTORY chain is {chain_of(site, track)} here (--chain)"))
    gaps = gap_years(site, track, *GS5_WINDOW)
    if gaps:
        return line(NT, reason=f"gap year {gaps} inside the window (the rule's own clause)",
                    declared=config.NOT_TESTABLE_DECLARED["G-S5"].get(f"{site} {track}"))
    root = D / "licsbas" / f"{site}_{track}_gs5"
    ts = root / GS5_TS
    rsf = root / GS5_RUN[GS5_TS][0]
    rs = json.loads(rsf.read_text()) if rsf.exists() else {}
    fs = json.loads((root / "fetch_stats.json").read_text()) if (root / "fetch_stats.json").exists() else {}
    used(rsf, root / "fetch_stats.json")
    hy = D / "mintpy" / f"{site}_{track}_monitor"
    if not (hy / "timeseries.h5").exists():
        return line(PEN, reason="its HyP3 stack does not exist yet ('pending until its HyP3 stack exists')")
    if not (ts / "cum.h5").exists():
        return line(PEN, reason="the uncorrected LiCSBAS run has not finished", licsbas_run=clean(rs.get("steps")))
    lb = Stack(site, track, "licsbas", ts)
    hs = Stack(site, track, "mintpy", hy)
    shared = sorted({d for d in lb.dates if GS5_WINDOW[0] <= d <= GS5_WINDOW[1]} & set(hs.dates))
    info = {"window": list(GS5_WINDOW), "uncorrected_run": rel(ts), "shared_dates": len(shared),
            "licsbas_run_facts": gs5_diagnostics(site, track),
            "licsbas_dates_in_window": len([d for d in lb.dates if GS5_WINDOW[0] <= d <= GS5_WINDOW[1]]),
            "hyp3_dates_in_window": len([d for d in hs.dates if GS5_WINDOW[0] <= d <= GS5_WINDOW[1]]),
            "licsbas_mask": lb.mask_note, "licsbas_step15": rs.get("steps", {}).get("15"),
            "licsbas_pairs_fetched": fs.get("pairs_fetched"), "licsbas_pairs_used_after_steps_11_12":
                {k: rs.get(k) for k in ("11bad_ifg.txt", "12bad_ifg.txt", "11ifg_stats.txt")},
            "tropospheric_correction": "none in either chain", "quantity": "LOS velocity"}
    wf = window_fields([lb, hs], *GS5_WINDOW, dates_sel=set(shared))
    info.update({"tier": wf["tier"], "primary_disc": wf["primary_disc"], "discs_tried": wf["discs_tried"],
                 "burst_seams_hyp3": wf["stacks"][1].get("burst_seams")})
    a, b = cmp_pair(site, wf["stacks"][0]["los"], wf["stacks"][1]["los"])
    s5 = geometry_stats(a, b)
    s5["mean_difference_licsbas_minus_hyp3_mm_yr"] = float(np.mean(a - b)) if a.size else None
    info.update(s5)
    if a.size < th["min_cells"]:
        why = f"{a.size} common built-up comparison cells < {th['min_cells']}"
        if not lb.ok.any():
            why = ("the uncorrected LiCSBAS run has no valid cell (LiCSBAS step 15 masked every pixel under the fixed "
                   f"thresholds), so {why}")
        return line(NT, reason=why, statistics=clean(info))
    return line(cc.rule_gs5(s5["MAD_mm_yr"], s5["r"], s5["range_mm_yr"], th), statistics=clean(info))


def gs5() -> dict:
    clauses = {
        "(a) hcmc 18D": line(PEN, reason=NOT_PROCESSED),
        "(a) mekong 18D (north of 9.81 N)": line(PEN, reason=NOT_PROCESSED),
        "(a) bangkok 62D": line(PEN, reason=NOT_PROCESSED),
        "(a) bangkok 172A": line(PEN, reason=NOT_PROCESSED),
        "(b) jakarta 98A": gs5_clause("jakarta", "98A"),
        "(b) jakarta 47D": gs5_clause("jakarta", "47D"),
        "(b) semarang_demak 127A": gs5_clause("semarang_demak", "127A"),
        "(b) semarang_demak 76D": gs5_clause("semarang_demak", "76D"),
        "(b) manila 32D": line(PEN, reason=NOT_PROCESSED),
    }
    outs = [c["outcome"] for c in clauses.values()]
    chk = cc.every_testable(outs)
    testable = [k for k, c in clauses.items() if c["outcome"] in cc.TESTABLE]
    phase2 = {}
    for site in P2:
        trs = [t for t in config.SITES[site]["tracks"] if str(config.SITES[site]["chain"].get(t, "")).startswith("licsar")]
        for t in trs:
            phase2[f"(b) {site} {t}"] = line(PEN, reason=("no uncorrected LiCSBAS run was made for phase-2 tracks (the "
                                                          "re-fetch covered the phase-1 clauses)") if processed(site)
                                         else NOT_PROCESSED)
    return {"clauses": clauses,
            "phase1": {"outcome": chk, "status": cc.OUTCOME_STATUS[chk], "rule": "every testable clause (G-S5's own rule)",
                       "n_testable_clauses": len(testable), "testable_clauses": testable,
                       "pending_clauses": [k for k, c in clauses.items() if c["outcome"] == PEN],
                       "not_testable_clauses": [k for k, c in clauses.items() if c["outcome"] == NT]},
            "phase2": {"decides_nothing": True, "clauses": phase2},
            "disclosures": [
                "The LiCSAR + LiCSBAS side was made for this check: LiCSAR's 2024-2025 interferograms of jakarta 98A and "
                "semarang_demak 127A and 76D were fetched again on 2026-11-24 and inverted without step 03, because the "
                "B3/B3a storage rule had deleted the HISTORY runs' uncorrected pairs after step 03 (owner's option A: the "
                "rule applied as written, not an amendment). gs5_licsbas.py, data/licsbas/<site>_<track>_gs5/.",
                "Each clause's licsbas_run_facts (the step-12 rejections with and without step 03, the network after step "
                "12, the step-15 masking counts, and the clip's share without a GACOS value) were added to this record's "
                "code at the coordinator's request after the 98A run's step-15 result was seen; they describe the run and "
                "change no rule or outcome.",
                "Neither chain is called right; where a clause disagrees, the monitor's link to that track's history is "
                "published with the measured offset map."] + ([
                "Amendment B8 (decisions.py, 2026-11-24, the owner's 'option 2 for G-S5'; config.GS5_KEEP_GACOS_MASK), "
                "decided after the first run was seen: the LiCSAR side keeps LiCSBAS step 03's blank pixels (either "
                "date's GACOS map without a value, or a phase of zero) and subtracts no delay (gs5_gacosmask.py, "
                "TS_GEOCml1M). The first result, without the step altogether, stays in data/checks/G-S5.json."]
                if GS5_TS == "TS_GEOCml1M" else []),
            "readings": [READINGS["gs5"], READINGS["cmp"], READINGS["reference"], READINGS["tier"], READINGS["years"],
                         READINGS["b6b"]]}


# ═════════════════════════════════════ G-S6 ═════════════════════════════════════════════════════════
OHENHEN_WINDOW = (dt.date(2017, 1, 1), dt.date(2023, 12, 31))
TABLE_S2 = {   # docs/sinking-cities-data.md, 'Table S2, our cities' (cm/yr: mean / median), from Ohenhen et al. 2026
    "Kota Jakarta Utara": (-0.71, -0.41), "Kota Jakarta Barat": (-1.07, -0.89), "Kota Semarang": (-1.98, 0.01),
    "Demak": (-4.32, -3.71), "Kota Pekalongan": (-7.47, -7.65), "Kota Surabaya": (-0.16, -0.05), "Sidoarjo": (-0.99, -0.89)}
DISTRICT_SITE = {"Kota Jakarta Utara": "jakarta", "Kota Jakarta Barat": "jakarta", "Kota Semarang": "semarang_demak",
                 "Demak": "semarang_demak", "Kota Pekalongan": "pekalongan", "Kota Surabaya": "surabaya",
                 "Sidoarjo": "surabaya"}


def ohenhen_points(site: str):
    f = D / "deposits" / f"ohenhen2026_java_{site}.csv"
    if not f.exists():
        return None
    used(f, D / "deposits" / "manifest.json")
    rows = [ln.split(",")[:3] for ln in f.read_text().splitlines()[1:] if ln.strip()]
    raw = np.array(rows, dtype=str)
    key = np.char.add(np.char.add(raw[:, 0], ","), raw[:, 1])
    vals = np.array([float(x) if x.strip() else np.nan for x in raw[:, 2]])
    ok = np.isfinite(vals)
    key, vals = key[ok], vals[ok]
    uk, inv = np.unique(key, return_inverse=True)
    mean = np.bincount(inv, weights=vals) / np.bincount(inv)            # duplicate coordinates averaged
    lon = np.array([float(k.split(",")[0]) for k in uk])
    lat = np.array([float(k.split(",")[1]) for k in uk])
    return {"lon": lon, "lat": lat, "v_mm_yr": mean * 10.0, "rows": int(ok.sum()), "points": int(uk.size)}


def site_vertical_window(site: str, start: dt.date, end: dt.date):
    st = [history_stack(site, t) for t in tracks_of(site)]
    if any(s is None for s in st):
        return None
    return window_vertical(site, start, end, st)


def gs6() -> dict:
    th = GATE["G-S6"]["threshold"]
    sites, beside = {}, {}
    for site in P1 + P2:
        S = config.SITES[site]
        decl = config.NOT_TESTABLE_DECLARED["G-S6"].get(site)
        if decl:
            sites[site] = line(NT, reason=f"declared before any result: {decl}")
            continue
        if not processed(site):
            sites[site] = unprocessed_line()
            continue
        dep = S["deposit_primary"]
        if dep != "ohenhen2026_java":
            raise NotImplementedError(f"{site}: deposit {dep} is not prepared")
        if cc.calendar_years(*OHENHEN_WINDOW) < th["min_overlap_years"]:
            sites[site] = line(NT, reason="overlap under 3.0 years")
            continue
        dv = site_vertical_window(site, *OHENHEN_WINDOW)
        if dv is None:
            why = ", ".join(f"{t}: {history_track(site, t)['state']}" for t in tracks_of(site))
            sites[site] = line(NT, reason=f"our 2017-2023 velocity has no valid cell ({why}): fewer than "
                                          f"{th['min_cells_cmp']} common cells")
            continue
        g = site_grid(site)
        ours, _ = cc.cmp_aggregate(dv["vert"], g["cells"], g["lay"], config.CMP_MIN_VALID)
        pts = ohenhen_points(site)
        if pts is None:
            raise SystemExit(f"{site}: run deposits.py {site} first")
        i, j = cc.cmp_index(pts["lon"], pts["lat"], g["lay"], C)
        k = i >= 0
        depv = np.full(ours.shape, np.nan)
        flat = i[k] * g["lay"]["NX"] + j[k]
        order = np.argsort(flat, kind="stable")
        fs, vs = flat[order], pts["v_mm_yr"][k][order]
        starts = np.r_[0, np.where(np.diff(fs))[0] + 1]
        for s0, s1 in zip(starts, np.r_[starts[1:], fs.size]):
            depv.ravel()[fs[s0]] = np.median(vs[s0:s1])
        m = g["built_cmp"] & np.isfinite(ours) & np.isfinite(depv)
        o, d = ours[m], depv[m]
        st = {"deposit": dep, "deposit_cite": config.DEPOSITS[dep]["cite"], "window": list(OHENHEN_WINDOW),
              "overlap_years": cc.calendar_years(*OHENHEN_WINDOW), "quantity": "vertical_decomposed against our "
              "site-rate field of the window", "common_cells": int(o.size),
              "deposit_points": pts["points"], "deposit_rows": pts["rows"],
              "our_field": {"gap_years": dv["gap_years"], "primary_disc": dv["fields"]["primary_disc"],
                            "tier": dv["fields"]["tier"], "two_geometry_cells": int((dv["source"] == 1).sum()),
                            "one_look_cells": int((dv["source"] > 1).sum())}}
        if o.size < th["min_cells_cmp"]:
            sites[site] = line(NT, reason=f"{o.size} common cells < {th['min_cells_cmp']}", statistics=clean(st))
            continue
        off = float(np.median(o - d))
        oa = o - off
        r = cc.pearson(oa, d)
        dp10 = abs(cc.pct(oa, 10) - cc.pct(d, 10))
        sp = cc.spread(d)
        rms = float(np.sqrt(np.mean((oa - d) ** 2)))
        out, used_stat = cc.rule_gs6(r, dp10, sp, rms, th)
        st.update({"offset_removed_median_ours_minus_deposit_mm_yr": off, "r": r, "dp10_mm_yr": dp10,
                   "p10_ours_after_offset_mm_yr": cc.pct(oa, 10), "p10_deposit_mm_yr": cc.pct(d, 10),
                   "deposit_p90_minus_p10_mm_yr": sp, "rms_difference_mm_yr": rms, "statistic_used": used_stat,
                   "frames": {"ours": f"relative to {dv['fields']['primary_disc']} (a stable disc, A = 0)",
                              "deposit": config.DEPOSITS[dep]["frame"]},
                   "resolution": {"ours": "0.001 deg cells, medians in 0.005 deg cells",
                                  "deposit": config.DEPOSITS[dep]["form"]}})
        sites[site] = line(out, statistics=clean(st))
        # beside: R-4, our district mean and median against Table S2 (cm/yr)
        r4 = {}
        for name, (mean_s2, med_s2) in TABLE_S2.items():
            if DISTRICT_SITE[name] != site:
                continue
            dm = district_mask(site, name)
            v_all = dv["vert"][dm & g["cells"] & np.isfinite(dv["vert"])]
            v_b = dv["vert"][dm & g["built"] & np.isfinite(dv["vert"])]
            r4[name] = {"table_s2_mean_cm_yr": mean_s2, "table_s2_median_cm_yr": med_s2,
                        "ours_valid_land_cells": int(v_all.size),
                        "ours_mean_cm_yr": float(v_all.mean()) / 10 if v_all.size else None,
                        "ours_median_cm_yr": float(np.median(v_all)) / 10 if v_all.size else None,
                        "ours_built_up_cells": int(v_b.size),
                        "ours_built_up_median_cm_yr": float(np.median(v_b)) / 10 if v_b.size else None}
        beside[site] = clean({"R-4_table_s2": r4, "deposits_beside": {
            x: "not computed: this deposit is not on the research VM; fetching it was not part of this step"
            for x in S["deposits_beside"]}})
    return {"sites": sites, "beside": beside, **phase_lines(sites),
            "note": ("Replication with the same satellite scenes, not independent validation. A difference is stated as a "
                     "number with both sides' period, frame and resolution."),
            "readings": [READINGS["agg"], READINGS["cmp"], READINGS["reference"], READINGS["years"], READINGS["b6b"]]}


# ═════════════════════════════════════ G-S9 ═════════════════════════════════════════════════════════
_DIST: dict = {}


def district_mask(site: str, name: str) -> np.ndarray:
    """Analysis cells whose centres lie in the geoBoundaries gbOpen IDN ADM2 polygon, inside the site's box."""
    if (site, name) in _DIST:
        return _DIST[(site, name)]
    f = D / "static" / "geoboundaries" / "geoBoundaries-IDN-ADM2.geojson"
    used(f)
    g = site_grid(site)
    ds = ogr.Open(str(f))
    lyr = ds.GetLayer(0)
    lyr.SetAttributeFilter(f"shapeName = '{name}'")
    feats = [ft for ft in lyr]
    if len(feats) != 1:
        raise SystemExit(f"{name}: {len(feats)} polygons in geoBoundaries")
    mem = gdal.GetDriverByName("MEM").Create("", g["nx"], g["ny"], 1, gdal.GDT_Byte)
    mem.SetGeoTransform((g["w"], G, 0, g["n"], 0, -G))
    srs = osr.SpatialReference()
    srs.ImportFromEPSG(4326)
    mem.SetProjection(srs.ExportToWkt())
    mds = ogr.GetDriverByName("Memory").CreateDataSource("m")
    ml = mds.CreateLayer("d", srs)
    ft = ogr.Feature(ml.GetLayerDefn())
    ft.SetGeometry(feats[0].GetGeometryRef().Clone())
    ml.CreateFeature(ft)
    gdal.RasterizeLayer(mem, [1], ml, burn_values=[1])       # cells whose centres lie in the polygon
    m = mem.ReadAsArray().astype(bool) & g["inbox"]
    _DIST[(site, name)] = m
    return m


def history_reference(stack: Stack) -> tuple:
    """The HISTORY window's dates, time axis and reference series (REFERENCE_RULE, as velocity.py)."""
    idx = [i for i, d in enumerate(stack.dates) if HISTORY[0] <= d <= HISTORY[1]]
    t = np.array([cc.decyear(stack.dates[i]) for i in idx])
    tr = cc.tier(cc.calendar_years(*HISTORY))
    ds = _disc_series(stack, idx, tr[1])
    k = next((i for i, d in enumerate(ds) if d["valid"] >= config.REF_MIN_CELLS), None)
    if k is None:
        raise SystemExit(f"{stack.site} {stack.track}: unreferenced in HISTORY")
    return idx, t, ds[k]["series"], tr[1], f"R{k + 1}"


def quiet_cells(site: str, track: str) -> np.ndarray:
    f = D / "velocity" / f"{site}_{track}_history_los.tif"
    used(f)
    los = gdal.Open(str(f)).ReadAsArray().astype(np.float64)
    g = site_grid(site)
    return g["built"] & np.isfinite(los) & (np.abs(los) < GATE["G-S9"]["threshold"]["quiet_mm"])


def frame_of(site: str, track: str) -> str | None:
    ch = json.loads((D / "chains.json").read_text())["sites"][site][track]
    return ch.get("frame_used")


def gs9_frames() -> dict:
    """LiCSAR frames with a valid HISTORY stack: held out (AI_HELDOUT_FRAMES) or training (not on a held-out orbit)."""
    held, train = [], []
    for site in P1 + P2:
        for t in tracks_of(site):
            h = history_track(site, t)
            if h["chain"] != "licsar" or h["state"] != "ok":
                continue
            fr = frame_of(site, t)
            if fr in config.AI_HELDOUT_FRAMES:
                held.append((site, t, fr))
            elif int(t[:-1]) not in config.AI_HELDOUT_ORBITS:
                train.append((site, t, fr))
    return {"held_out": held, "training": train}


def gs9a(th: dict, rng: np.random.Generator) -> tuple[dict, float | None]:
    fr = gs9_frames()
    rec = {"held_out_frames_processed": [f"{s} {t} {f}" for s, t, f in fr["held_out"]],
           "held_out_frames_not_processed": [f for f in config.AI_HELDOUT_FRAMES
                                             if f not in [x[2] for x in fr["held_out"]]],
           "training_frames": [], "frames": {}}
    sets = {}
    for role in ("training", "held_out"):
        for site, t, frame in fr[role]:
            q = quiet_cells(site, t)
            entry = {"role": role, "frame": frame, "quiet_built_up_valid_cells": int(q.sum())}
            if q.sum() < th["min_cells_frame"]:
                entry["used"] = False
                entry["why"] = f"fewer than {th['min_cells_frame']} quiet cells"
                rec["frames"][f"{site} {t}"] = entry
                continue
            flat = np.where(q.ravel())[0]
            pick = np.sort(rng.choice(flat, size=min(th["cells_per_frame"], flat.size), replace=False))
            want = np.zeros(q.size, bool)
            want[pick] = True
            stk = history_stack(site, t)
            idx, tt, ref, mind, disc = history_reference(stk)
            cells, Y = cell_series(stk, idx, ref, want.reshape(q.shape), mind)
            complete = np.isfinite(Y).all(axis=0)
            Y = Y[:, complete]
            noise = cc.one_segment_residual(Y, tt)
            dates = [stk.dates[i] for i in idx]
            tb_ok = np.array([x for x in tt if x - tt[0] >= 2 - 1e-9 and tt[-1] - x >= 2 - 1e-9])
            cand = cc.monthly_candidates(dates[0], dates[-1], th["min_segment_years"])
            Q1, Qh = cc.detector_basis(tt, np.array([cc.decyear(d) for d in cand]))
            if role == "training":
                syn = {"Y": noise + rng.uniform(-30, 0, noise.shape[1])[None, :] * (tt - tt[0])[:, None],
                       "positive": np.zeros(noise.shape[1], bool), "dv": np.zeros(noise.shape[1])}
            else:
                syn = cc.synthetic(noise, tt, tb_ok, rng)
            F, _ = cc.detector_F(syn["Y"], Q1, Qh)
            sets[(site, t)] = {"role": role, "F": F, "positive": syn["positive"], "dv": syn["dv"]}
            entry.update({"used": True, "cells_sampled": int(pick.size), "complete_series": int(complete.sum()),
                          "dates": len(idx), "reference_disc": disc, "candidate_breaks": len(cand)})
            rec["frames"][f"{site} {t}"] = entry
            if role == "training":
                rec["training_frames"].append(f"{site} {t} {frame}")
    trainF = np.concatenate([v["F"] for v in sets.values() if v["role"] == "training"]) if any(
        v["role"] == "training" for v in sets.values()) else np.array([])
    held = [v for v in sets.values() if v["role"] == "held_out"]
    if trainF.size == 0 or not held:
        rec["reason"] = "no usable training frame" if trainF.size == 0 else "no usable held-out frame"
        return line(NT, statistics=clean(rec), reason=rec["reason"]), None
    thr = float(np.quantile(trainF, 1 - th["fa_target"]))
    F = np.concatenate([v["F"] for v in held])
    pos = np.concatenate([v["positive"] for v in held])
    dvv = np.concatenate([v["dv"] for v in held])
    flag = F > thr
    rec10 = float(flag[pos & (np.abs(dvv) == th["dv_mm_los"])].mean())
    fa = float(flag[~pos].mean())
    rec.update({"threshold_F": thr, "training_negatives": int(trainF.size),
                "training_false_alarm_rate": float((trainF > thr).mean()),
                "held_out_negatives": int((~pos).sum()), "held_out_positives": int(pos.sum()),
                "recall_at_abs_dv_10": rec10, "held_out_false_alarm_rate": fa,
                "recall_by_dv": {str(int(d)): float(flag[pos & (dvv == d)].mean()) for d in sorted(set(dvv[pos]))}})
    return line(cc.rule_gs9a(rec10, fa, th), statistics=clean(rec)), thr


def gs9c_track(site: str, track: str, thr: float, th: dict) -> dict:
    stk = history_stack(site, track)
    idx, tt, ref, mind, disc = history_reference(stk)
    dates = [stk.dates[i] for i in idx]
    cand = cc.monthly_candidates(dates[0], dates[-1], th["min_segment_years"])
    cand_t = np.array([cc.decyear(d) for d in cand])
    Q1, Qh = cc.detector_basis(tt, cand_t)
    g = site_grid(site)
    changes = [S1B_LAST] + [d for y in thin_or_gap_years(site, track, *HISTORY)
                            for d in (dt.date(y, 1, 1), dt.date(y, 12, 31))]
    near = np.array([any(abs((c - x).days) <= th["sampling_window_days"] for x in changes) for c in cand])
    Fs, ks = [], []
    if stk.kind == "licsbas":
        step = stk.rows_per_block(len(idx))
        cells_m = g["cells"]
        for r0 in range(0, stk.L, step):
            r1 = min(stk.L, r0 + step)
            iy, ix = stk.iy[r0:r1], stk.ix[r0:r1]
            sel = stk.ok[r0:r1] & stk.inside[r0:r1]
            sel &= cells_m[np.maximum(iy, 0), np.maximum(ix, 0)]
            if not sel.any():
                continue
            Y = stk.read(r0, r1, idx)[:, sel] - ref[:, None]
            comp = np.isfinite(Y).all(axis=0)
            F, k = cc.detector_F(Y[:, comp], Q1, Qh)
            Fs.append(F)
            ks.append(k)
    else:
        _, Y = cell_series(stk, idx, ref, g["cells"], mind)
        comp = np.isfinite(Y).all(axis=0)
        Y = Y[:, comp]
        for c0 in range(0, Y.shape[1], 20000):
            F, k = cc.detector_F(Y[:, c0:c0 + 20000], Q1, Qh)
            Fs.append(F)
            ks.append(k)
    F, k = np.concatenate(Fs), np.concatenate(ks)
    flag = F > thr
    return {"site": site, "track": track, "cells": int(F.size), "flagged": int(flag.sum()),
            "flagged_near_change": int(near[k[flag]].sum()), "candidates": int(cand_t.size),
            "candidates_near_change": int(near.sum()), "sampling_changes": changes, "reference_disc": disc,
            "dates": len(idx)}


def gs9c(sites_: list[str], thr: float, th: dict) -> dict:
    per, skipped = [], {}
    for site in sites_:
        for t in tracks_of(site):
            h = history_track(site, t)
            if h["state"] == "ok":
                per.append(gs9c_track(site, t, thr, th))
            else:
                skipped[f"{site} {t}"] = h["state"]
    if not per:
        return line(NT, reason="no site and track with a HISTORY field", tracks_without_history=skipped)
    nf = sum(p["flagged"] for p in per)
    if nf == 0:
        return line(NT, reason="no cell flagged", statistics=clean(per))
    share_f = sum(p["flagged_near_change"] for p in per) / nf
    share_d = sum(p["candidates_near_change"] for p in per) / sum(p["candidates"] for p in per)
    for p in per:
        p["ratio_this_track"] = ((p["flagged_near_change"] / p["flagged"]) / (p["candidates_near_change"] / p["candidates"])
                                 if p["flagged"] and p["candidates_near_change"] else None)
    ratio = share_f / share_d
    return line(cc.rule_gs9c(ratio, th), statistics=clean({"ratio": ratio, "share_flagged_near_change": share_f,
                                                            "share_searchable_dates_near_change": share_d,
                                                            "per_track": per, "tracks_without_history": skipped}))


GS9D = {"Kota Semarang": "accelerating", "Kota Jakarta Utara": "steady", "Kota Jakarta Barat": "steady",
        "Demak": "steady"}
GS9D_P2 = {"Kota Pekalongan": "accelerating", "Kota Surabaya": "steady", "Sidoarjo": "steady"}


def gs9d_district(name: str, kind: str, th: dict, rng: np.random.Generator) -> dict:
    site = DISTRICT_SITE[name]
    if not processed(site):
        return line(PEN, reason=NOT_PROCESSED)
    dv = site_vertical_window(site, *OHENHEN_WINDOW)
    if dv is None:
        why = ", ".join(f"{t}: {history_track(site, t)['state']}" for t in tracks_of(site))
        return line(NT, reason=f"no velocity over the window ({why}): fewer than {th['real_min_cells']} cells")
    g = site_grid(site)
    dm = district_mask(site, name)
    sel = dm & g["built"] & np.isfinite(dv["vert"]) & (dv["vert"] <= th["real_fast_mm"])
    st = {"district_cells_in_box": int(dm.sum()), "built_up_valid_cells": int((dm & g["built"] & np.isfinite(dv["vert"])).sum()),
          "cells_at_or_below_minus_10_mm_yr": int(sel.sum()), "window": list(OHENHEN_WINDOW),
          "documented": f"{kind} per Ohenhen 2026"}
    if sel.sum() < th["real_min_cells"]:
        return line(NT, reason=f"{int(sel.sum())} cells <= -10 mm/yr (< {th['real_min_cells']})", statistics=clean(st))
    fl = dv["fields"]
    ndates = {x["track"]: x["dates"] for x in fl["stacks"]}
    k = 0 if ndates[fl["stacks"][0]["track"]] >= ndates[fl["stacks"][1]["track"]] else 1
    f = fl["stacks"][k]
    stk = history_stack(site, f["track"])
    want = sel & f["valid"]
    _, Y = cell_series(stk, f["idx"], f["ref_series"], want, fl["min_dates"], vertical=True,
                       corr_rate=f.get("corr_rate_native"), t=f["t"], pix_ok=f["native_ok"])
    s = np.nanmedian(Y, axis=1)
    ok = np.isfinite(s)
    fit = cc.quad_fit(f["t"][ok], s[ok])
    a_boot = cc.block_bootstrap_a(f["t"][ok], fit["fitted"], fit["resid"], rng, th["block_dates"], th["draws"])
    yrs = cc.calendar_years(*OHENHEN_WINDOW)
    dvv = fit["a"] * yrs
    lo, hi = (float(np.percentile(a_boot * yrs, q)) for q in (2.5, 97.5))
    st.update({"geometry": f["track"], "geometry_dates": ndates, "cells_in_series": int(Y.shape[1]),
               "series_dates": int(ok.sum()), "a_mm_yr2": fit["a"], "dv_mm_yr": dvv, "ci95_mm_yr": [lo, hi],
               "interval_excludes_0": bool(lo > 0 or hi < 0), "series": "median one-look vertical series of the cells"})
    return line(cc.rule_gs9d(kind, dvv, lo, hi, th), statistics=clean(st))


def gs9() -> dict:
    th = GATE["G-S9"]["threshold"]
    rng = np.random.default_rng(config.SEED)
    a_line, thr = gs9a(th, rng)
    out = {"clauses": {"(a) detection": a_line,
                       "(b) AI against plain": line(PEN, reason="pending until the model exists: no AI detector has been "
                                                               "trained")}}
    p1_sites = [s for s in P1 if processed(s)]
    out["clauses"]["(c) sampling artefacts"] = gs9c(p1_sites, thr, th) if thr is not None else line(
        NT, reason="no detector threshold")
    out["clauses"]["(c) sampling artefacts"]["sites_not_processed"] = [s for s in P1 if not processed(s)]
    dl = {name: gs9d_district(name, kind, th, rng) for name, kind in GS9D.items()}
    out["clauses"]["(d) documented cases"] = line(cc.every_listed([v["outcome"] for v in dl.values()]), districts=dl)
    chk = cc.gs9_check(out["clauses"]["(a) detection"]["outcome"], out["clauses"]["(c) sampling artefacts"]["outcome"],
                       out["clauses"]["(d) documented cases"]["outcome"])
    out["phase1"] = {"outcome": chk, "status": cc.OUTCOME_STATUS[chk],
                     "rule": "agrees if (a), (c) and (d) all agree; disagrees if any of them disagrees; else inconclusive",
                     "rests_on": {"(a)": out["clauses"]["(a) detection"].get("statistics", {}).get("held_out_frames_processed"),
                                  "(c)": p1_sites, "(d)": [k for k, v in dl.items() if v["outcome"] in cc.TESTABLE]}}
    p2_sites = [s for s in P2 if processed(s)]
    dl2 = {name: gs9d_district(name, kind, th, rng) for name, kind in GS9D_P2.items()}
    out["phase2"] = {"decides_nothing": True,
                     "(c) sampling artefacts": gs9c(p2_sites, thr, th) if thr is not None else line(NT, reason="no threshold"),
                     "(d) documented cases": line(cc.every_listed([v["outcome"] for v in dl2.values()]), districts=dl2),
                     "(a)": "no phase-2 frame is held out and processed (Hanoi 091D is not processed)"}
    out["note"] = ("(d) compares with Ohenhen 2026's classification from the same scenes: consistency, not independent "
                   "proof. A difference from Ohenhen's classification is stated with both periods and methods, no verdict.")
    out["readings"] = [READINGS["gs9a"], READINGS["gs9c"], READINGS["gs9d"], READINGS["years"], READINGS["reference"],
                       READINGS["tier"], READINGS["b6b"]]
    return out


# ═════════════════════════════════════ records ══════════════════════════════════════════════════════
CHECKS = {"G-S1": gs1, "G-S2": gs2, "G-S3": gs3, "G-S4": gs4, "G-S5": gs5, "G-S6": gs6, "G-S9": gs9}
DEF_KEYS = {"G-S1": ("valid cell", "site rate", "vertical", "gap years", "AGG", "phases", "outcome", "records"),
            "G-S2": ("vertical", "gap years", "AGG", "phases", "outcome", "records"),
            "G-S3": ("velocity", "valid cell", "AGG", "phases", "outcome", "records"),
            "G-S4": ("velocity", "valid cell", "vertical", "gap years", "AGG", "phases", "outcome", "records"),
            "G-S5": ("velocity", "valid cell", "phases", "outcome", "records"),
            "G-S6": ("velocity", "valid cell", "vertical", "gap years", "AGG", "phases", "outcome", "records"),
            "G-S9": ("velocity", "valid cell", "vertical", "gap years", "phases", "outcome", "records")}


def record_path(gid: str):
    return OUT / (f"{gid}.json" if not VARIANT else f"{gid}.{VARIANT}.json")


def write_record(gid: str, body: dict, seconds: float) -> dict:
    g = GATE[gid]
    path = record_path(gid)
    hist = json.loads(path.read_text()).get("run_history", []) if path.exists() else []
    code = code_info()
    rec = {"id": gid, "name": g["name"], "variant": VARIANT,
           "history_sources": {s: {t: chain_of(s, t) for t in tracks_of(s)} for s in P1 + P2
                               if (D / "licsbas").exists()},
           "chain_overrides": OVERRIDE or None,
           "rule_quoted": g["rule"], "threshold_quoted": g["threshold"],
           "definitions_quoted": {k: DEFS[k] for k in DEF_KEYS[gid]},
           "reference_rule_quoted": config.REFERENCE_RULE,
           **({"gnss_rate_rule_quoted": config.GNSS_RATE_RULE} if gid == "G-S3" else {}),
           **({"not_testable_declared_quoted": {k: v for k, v in config.NOT_TESTABLE_DECLARED.items() if k.startswith(gid)}}
              if any(k.startswith(gid) for k in config.NOT_TESTABLE_DECLARED) else {}),
           **body,
           "inputs": [fingerprint(p) for p in sorted(INPUTS)],
           "code": code, "computed": utcnow(), "seconds": round(seconds, 1),
           "pre_registration": ("config.py and decisions.py as committed; no rule, threshold, window, mask or reference "
                                "was changed for this run. The scoring code was committed before its first run on real "
                                "data.")}
    hist.append({"computed": rec["computed"], "commit": code["commit"],
                 "outcome": (body.get("phase1") or {}).get("outcome")})
    rec["run_history"] = hist
    OUT.mkdir(parents=True, exist_ok=True)
    out = clean(rec)
    path.write_text(json.dumps(out, indent=1, allow_nan=False))
    return out


def run(ids: list[str]) -> None:
    config.require_gates()
    for gid in ids:
        INPUTS.clear()
        used(config.ROOT / "pipeline" / "config.py", config.ROOT / "pipeline" / "decisions.py")
        t0 = time.time()
        print(f"[checks] {gid} {GATE[gid]['name']} ...", flush=True)
        body = CHECKS[gid]()
        _FIELD.clear()                                   # refitted windows are kept within one check only (memory)
        rec = write_record(gid, body, time.time() - t0)
        p1 = rec.get("phase1") or {}
        print(f"[checks] {gid}: {p1.get('outcome')} (n {p1.get('n', p1.get('n_testable_clauses'))}) in "
              f"{time.time() - t0:.0f} s -> {rel(record_path(gid))}", flush=True)


# ═════════════════════════════════════ inputs (metadata only) ═══════════════════════════════════════
def inputs() -> None:
    for site in P1 + P2:
        print(f"== {site} phase {config.SITES[site]['phase']}: processed {processed(site)}")
        if not processed(site):
            continue
        hs = history_state(site)
        print(f"   HISTORY field: {hs['state']}, entering {hs.get('entering')}, gap years {hs.get('gap_years')}")
        for t in tracks_of(site):
            h = history_track(site, t)
            print(f"   {t}: chain {h['chain']}, {h['state']}, {h['path']}")
            s = history_stack(site, t)
            if s:
                print(f"      {s.kind} {s.L}x{s.W}, {len(s.dates)} dates {s.dates[0]}..{s.dates[-1]}, chunk rows "
                      f"{s.chunk_rows}, {s.mask_note}")
            for w in ("monitor",):
                p = D / "mintpy" / f"{site}_{t}_{w}" / "timeseries.h5"
                print(f"      {w}: {'present' if p.exists() else 'absent'}")
            r = D / "licsbas" / f"{site}_{t}_gs5" / "TS_GEOCml1" / "cum.h5"
            print(f"      G-S5 uncorrected LiCSBAS: {'present' if r.exists() else 'absent'}")
        g = site_grid(site)
        print(f"   grid {g['ny']}x{g['nx']}, comparison grid {g['lay']['NY']}x{g['lay']['NX']}, "
              f"deposit file {'present' if (D / 'deposits' / f'ohenhen2026_java_{site}.csv').exists() else 'absent'}")
    print("frames for G-S9 (a):", gs9_frames())


# ═════════════════════════════════════ summary ══════════════════════════════════════════════════════
SITE_NAME = {k: v["name"] for k, v in config.SITES.items()}
WORD = {"agrees": "agrees", "disagrees": "disagrees", "inconclusive": "inconclusive", "not_testable": "not testable",
        "pending": "pending"}


def _site_numbers(gid: str, ln: dict) -> str:
    s = ln.get("statistics") or {}
    if gid == "G-S1" and "share" in s:
        return (f"{s['built_up_cells_with_valid_history_rate']:,} of {s['built_up_land_cells']:,} built-up land cells "
                f"hold a valid 2017-2025 rate (share {s['share']:.3f})")
    if gid == "G-S2" and "max_D_mm_yr" in s:
        return f"moving the reference between its discs shifts every rate by up to {s['max_D_mm_yr']:.2f} mm/yr"
    if gid == "G-S3" and "comparisons" in s:
        return (f"{s['comparisons']} station-track comparisons: {s['agree']} agree, {s['disagree']} disagree, "
                f"{s['inconclusive']} inconclusive")
    if gid == "G-S6" and "r" in s:
        return (f"r {s['r']:.2f}, p10 difference {s['dp10_mm_yr']:.1f} mm/yr over {s['common_cells']:,} comparison "
                f"cells (offset {s['offset_removed_median_ours_minus_deposit_mm_yr']:+.1f} mm/yr removed)")
    return ""


def _clause_text(c: dict) -> str:
    s = c.get("statistics") or {}
    bits = []
    if "MAD_mm_yr" in s and s.get("MAD_mm_yr") is not None:
        bits.append(f"MAD {s['MAD_mm_yr']:.1f} mm/yr, r {s['r']:.2f}, range {s['range_mm_yr']:.1f} mm/yr, "
                    f"{s['common_cells']:,} cells")
    if "W" in s and isinstance(s["W"], dict) and s["W"].get("MAD_mm_yr") is not None:
        bits.append(f"MAD {s['W']['MAD_mm_yr']:.1f} mm/yr in {s['W']['window'][0]}..{s['W']['window'][1]} against "
                    f"{s['Bw']['MAD_mm_yr']:.1f} in {s['Bw']['window'][0]}..{s['Bw']['window'][1]}")
    f = s.get("licsbas_run_facts")
    if f:
        t = (f"{c.get('reason', '')}. Uncorrected LiCSBAS run: step 12 rejected {f['step12_rejected_without_step03']} of "
             f"{f['pairs_in_window_uncorrected_run']} pairs without step 03 ({f['step12_rejected_with_step03_HISTORY_run']} "
             "with it in the HISTORY run)")
        if f.get("largest_connected_part"):
            t += (f"; largest connected part {f['largest_connected_part']['years']} years, "
                  f"{f['largest_connected_part']['dates']} dates")
        if f.get("clip_share_without_gacos_value"):
            t += (f"; {f['clip_share_without_gacos_value']['mean']:.0%} of the clip has no GACOS value, "
                  f"{f.get('clip_share_unwrapped_where_gacos_has_no_value', 0):.0%} of the clip is unwrapped there")
        bits.append(t)
    return "; ".join(bits)


def summary() -> None:
    recs = {}
    for gid in CHECKS:
        p = OUT / (f"{gid}.json" if not VARIANT else f"{gid}.{VARIANT}.json")
        if p.exists():
            recs[gid] = json.loads(p.read_text())
        if not VARIANT:                      # re-scores under a dated amendment, shown beside the first result
            for v in sorted(OUT.glob(f"{gid}.*.json")):
                r = json.loads(v.read_text())
                r["name"] = f"{r['name']} (re-scored under amendment {r.get('variant')}, beside the first result)"
                recs[f"{gid} {r.get('variant')}"] = r
    L = ["# Sinking coast: the pre-registered checks, scored", "",
         f"Computed {min(r['computed'] for r in recs.values())} to {max(r['computed'] for r in recs.values())} (UTC), code "
         f"commit {next(iter(recs.values()))['code']['commit'][:10]}. Each check's full record, with the rule quoted, "
         "every input's checksum and the readings applied, is data/checks/<id>.json.", "",
         "Only the six phase-1 sites decide a check: Jakarta, Semarang-Demak, Ho Chi Minh City, the Mekong Delta, "
         "Bangkok and Manila. Ho Chi Minh City, the Mekong Delta, Bangkok and Manila have not been processed, so every "
         "check that counts sites rests on Jakarta and Semarang-Demak at most and cannot reach the three testable sites "
         "it needs: those checks are pending. Pekalongan and Surabaya are scored as phase-2 lines that decide nothing.",
         "", "Measurement only: nothing here says what any government should do.", ""]
    for gid, r in recs.items():
        p1 = r.get("phase1") or {}
        L.append(f"## {gid}: {r['name']}")
        L.append("")
        n = p1.get("n", p1.get("n_testable_clauses"))
        L.append(f"**Check: {WORD.get(p1.get('outcome'), p1.get('outcome'))}** (status {p1.get('status')}; rests on "
                 f"{n} testable phase-1 {'site' if 'n' in p1 else 'clause'}{'' if n == 1 else 's'}"
                 + (f": {', '.join(SITE_NAME.get(x, x) for x in p1.get('sites_testable', []))}" if p1.get('sites_testable') else "")
                 + (f"; waiting for data: {', '.join(SITE_NAME.get(x, x) for x in p1.get('sites_waiting_for_data', []))}"
                    if p1.get("sites_waiting_for_data") else "") + ").")
        L.append("")
        if "sites" in r:
            for site in P1 + P2:
                ln = r["sites"].get(site)
                if not ln:
                    continue
                if ln["outcome"] == PEN and "not processed" in ln.get("reason", ""):
                    continue
                tag = "phase 1" if site in P1 else "phase 2, decides nothing"
                txt = _site_numbers(gid, ln) or ln.get("reason", "")
                if gid == "G-S4" and "clauses" in ln:
                    txt = "; ".join(f"({k}) {WORD[v['outcome']]}" + (f": {_clause_text(v)}" if _clause_text(v) else
                                                                      f": {v.get('reason', '')}")
                                    for k, v in ln["clauses"].items())
                L.append(f"- {SITE_NAME[site]} ({tag}): **{WORD[ln['outcome']]}**. {txt}")
            np_ = [SITE_NAME[s] for s in P1 + P2 if r["sites"].get(s, {}).get("outcome") == PEN
                   and "not processed" in r["sites"][s].get("reason", "")]
            if np_:
                L.append(f"- Not processed (pending): {', '.join(np_)}.")
        if "clauses" in r:
            for k, c in r["clauses"].items():
                txt = _clause_text(c) or c.get("reason", "")
                if k.startswith("(a) detection") and c.get("statistics", {}).get("recall_at_abs_dv_10") is not None:
                    s = c["statistics"]
                    txt = (f"recall {s['recall_at_abs_dv_10']:.2f} at |dv| = 10 mm/yr, false alarms "
                           f"{s['held_out_false_alarm_rate']:.3f}, on {', '.join(s['held_out_frames_processed'])}")
                if k.startswith("(c)") and c.get("statistics", {}).get("ratio") is not None:
                    txt = f"ratio {c['statistics']['ratio']:.2f}"
                if k.startswith("(d)") and "districts" in c:
                    txt = "; ".join(f"{dn} {WORD[dv['outcome']]}" + (
                        f" (dv {dv['statistics']['dv_mm_yr']:+.1f} mm/yr, 95% {dv['statistics']['ci95_mm_yr'][0]:+.1f} to "
                        f"{dv['statistics']['ci95_mm_yr'][1]:+.1f})" if dv.get("statistics", {}).get("dv_mm_yr") is not None
                        else "") for dn, dv in c["districts"].items())
                L.append(f"- {k}: **{WORD.get(c['outcome'], c['outcome'])}**. {txt}")
        L.append("")
    L += ["## Readings applied", "", "Where config.py leaves a choice, these readings were committed before any check ran "
          "on real data (the first six confirmed by the owner on 2026-11-24):", ""]
    L += [f"- {v}" for v in READINGS.values()]
    L.append("")
    (OUT / ("SUMMARY.md" if not VARIANT else f"SUMMARY.{VARIANT}.md")).write_text("\n".join(L))
    print(f"[checks] wrote {rel(OUT / 'SUMMARY.md')}")


def main() -> None:
    global VARIANT, GS5_TS
    ap = argparse.ArgumentParser()
    ap.add_argument("what", choices=("inputs", "run", "summary"))
    ap.add_argument("ids", nargs="*")
    ap.add_argument("--chain", action="append", default=[], help="SITE/TRACK=licsar|hyp3")
    ap.add_argument("--variant")
    ap.add_argument("--gs5-ts", help="the uncorrected LiCSBAS run's TS folder for G-S5 (default TS_GEOCml1)")
    a = ap.parse_args()
    if a.gs5_ts:
        if not a.variant:
            raise SystemExit("--gs5-ts changes G-S5's input: give --variant so the first record stays as it is")
        if a.gs5_ts not in GS5_RUN:
            raise SystemExit(f"--gs5-ts: one of {sorted(GS5_RUN)}")
        GS5_TS = a.gs5_ts
    for c in a.chain:
        k, v = c.split("=")
        if v not in ("licsar", "hyp3"):
            raise SystemExit(f"--chain {c}: licsar or hyp3")
        OVERRIDE[k] = v
    if a.variant and not re.fullmatch(r"[A-Za-z0-9_-]+", a.variant):
        raise SystemExit("--variant: letters, digits, _ and -")
    VARIANT = a.variant
    if OVERRIDE and not VARIANT:
        raise SystemExit("--chain changes a HISTORY source: give --variant so the first records stay as they are")
    if a.what == "inputs":
        inputs()
    elif a.what == "run":
        ids = a.ids or list(CHECKS)
        bad = [i for i in ids if i not in CHECKS]
        if bad:
            raise SystemExit(f"not in this step: {bad}")
        run(ids)
    else:
        summary()


if __name__ == "__main__":
    main()
