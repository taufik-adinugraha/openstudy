"""The night sky's brightness over Indonesia (spec/revamp-2026-10.md: D-R6 with amendments A4–A8; checks C-R5, C-R6).
Run on the research VM after revamp_fetch.py (bm, atlas, flares, elevation) and revamp_dark.py.

  light    each composite less its own floor (A8), flare cells (3 km) set to nothing, averaged to the atlas's
           30-arc-second grid and multiplied by each cell's area
  glow     that light spread to every cell within 200 km with K(d) = d^−α(d), α = 2.3(1 + d/1000), d in km
           (Cinzano & Falchi 2012); a cell's own light counts at half a cell's width (A4). The grid reaches 3° beyond
           Indonesia, so lights up to 300 km past the border count.
  fit      log10(atlas) = a + b·log10(glow) + c·elevation (km), Huber-robust, on Java's and Sumatra's land cells (by
           province, A5) where the 2014 atlas (Falchi et al. 2016) is at least 1% of the natural sky; 2014 light from
           Suomi NPP (VNP46A4)
  C-R5     the fit on Kalimantan's, Sulawesi's and Nusa Tenggara's land cells where the atlas is at least 8% of the
           natural sky: median error in total brightness ≤ 0.25 mag/arcsec², 90th percentile ≤ 0.60
  2025     the same fit on Suomi NPP's 2025 composite (A6); NOAA-20's 2025 composite (VJ146A4) is the cross-check
  C-R6     Timau at least 1.5 mag/arcsec² darker than Bosscha in the 2025 map

Brightness is the artificial part, in mcd/m², over a natural sky of 0.174 mcd/m² (22.0 mag/arcsec²): the total is
22.0 − 2.5·log10(1 + B/0.174) mag/arcsec². The levels reported are the atlas's own, as ratios of artificial to natural:
1% (pristine below), 8% (Falchi's "polluted" above), 50%, 100% (the Milky Way clearly visible below, D-R7), 688/174
(Falchi's "Milky Way not visible" above) and 3000/174 (eyes no longer fully dark-adapted above).

Writes data/revamp/: sky_2014_model.tif, sky_2025.tif, sky_2025_noaa20.tif (artificial mcd/m², atlas grid) and
checks_sky.json.

    uv run --no-project --python 3.12 --with numpy --with pandas --with pyarrow --with rasterio --with geopandas \\
        --with scipy --with statsmodels python pipeline/revamp_sky.py
"""
from __future__ import annotations

import json
import math

import numpy as np
import pandas as pd

import config
import revamp_dark as dark

REV = config.DATA_DIR / "revamp"
MARGIN = (91.5, -14.5, 144.5, 9.5)
RES15, RES30 = 1 / 240, 1 / 120
NATURAL, M_NATURAL = 0.174, 22.0                                      # mcd/m², mag/arcsec²
KERNEL_KM, FLARE_KM = 200.0, 3.0
FIT = {"Java": range(31, 37), "Sumatra": range(11, 20)}
TEST = {"Kalimantan": range(61, 66), "Sulawesi": range(71, 77), "Nusa Tenggara": range(52, 54)}
FIT_MIN, TEST_MIN = 0.01, 0.08
PASS = {"C-R5_median": 0.25, "C-R5_p90": 0.60, "C-R6": 1.5}
# Wikipedia's coordinates, read 17 October 2026; the measured values are the spec's (C-R6)
SITES = {"Timau": (-9.59711418, 123.94722046), "Bosscha": (-6.82444, 107.61556)}
MEASURED = {"Timau": "21.86 ± 0.38 mag/arcsec² (Priyatikanto et al. 2023)",
            "Bosscha": "19.0–19.7 mag/arcsec² (Herdiwijaya et al. 2020)"}
LEVELS = {"1%": 0.01, "8%": 0.08, "50%": 0.5, "100%": 1.0, "milky_way_lost": 688 / 174, "no_dark_adaptation": 3000 / 174}
COMPOSITES = {"2014": "bm_VNP46A4_2014_radiance.tif", "2025": "bm_VNP46A4_2025_radiance.tif",
              "2025_noaa20": "bm_VJ146A4_2025_radiance.tif"}


def mag(b):
    return M_NATURAL - 2.5 * np.log10(1 + np.asarray(b) / NATURAL)


def read(path):
    import rasterio
    with rasterio.open(path) as src:
        return src.read(1), src.profile


def _offsets(top15, left15, t30):
    """Where the atlas's 30" cells start, in 15" rows and columns of a grid whose corner is (left15, top15). The atlas's
    cells are centred on whole 30" steps, so its grid sits half a 30" cell (one 15" row) north of the light's."""
    d = (top15 - t30.f) * 240
    e = (t30.c - left15) * 240
    assert abs(d - round(d)) < 0.05 and abs(e - round(e)) < 0.05, (d, e)
    return int(round(d)), int(round(e))


def to_atlas(a15, top15, left15, t30, shape30, how="sum"):
    """15" cells into the atlas's 30" cells, each taking the two 15" rows and two 15" columns inside it."""
    d, e = _offsets(top15, left15, t30)
    H, W = shape30
    rows, cols = np.arange(2 * H) + d, np.arange(2 * W) + e
    vr, vc = (rows >= 0) & (rows < a15.shape[0]), (cols >= 0) & (cols < a15.shape[1])
    buf = np.zeros((2 * H, 2 * W), dtype="float64")
    buf[np.ix_(vr, vc)] = a15[np.ix_(rows[vr], cols[vc])]
    out = buf.reshape(H, 2, W, 2).sum(axis=(1, 3))
    if how == "mean":
        n = np.zeros((2 * H, 2 * W), dtype="float32")
        n[np.ix_(vr, vc)] = 1
        out = out / np.maximum(n.reshape(H, 2, W, 2).sum(axis=(1, 3)), 1)
    return out


def from_atlas(a30, top15, left15, t30, shape15):
    """The atlas's 30" cells repeated onto a 15" grid: each 15" cell takes the atlas cell it lies in."""
    d, e = _offsets(top15, left15, t30)
    r = np.clip((np.arange(shape15[0]) - d) // 2, 0, a30.shape[0] - 1)
    c = np.clip((np.arange(shape15[1]) - e) // 2, 0, a30.shape[1] - 1)
    return a30[np.ix_(r, c)]


def floor_of(rad15_margin, empty15) -> float:
    """D-R3's national value for this composite: the 95th percentile over Indonesia's empty land cells."""
    off = int(round((MARGIN[3] - config.BBOX[3]) / RES15)), int(round((config.BBOX[0] - MARGIN[0]) / RES15))
    sub = rad15_margin[off[0]:off[0] + empty15.shape[0], off[1]:off[1] + empty15.shape[1]]
    v = sub[empty15 & np.isfinite(sub)]
    return float(np.percentile(v, dark.BG_PCTL))


def light30(name, empty15, flare15, t30, shape30) -> tuple[np.ndarray, float]:
    rad, _ = read(REV / COMPOSITES[name])
    rad = rad.astype("float32")
    floor = floor_of(rad, empty15)
    rad = np.where(np.isfinite(rad), rad - floor, 0)
    rad[(rad < 0) | flare15] = 0
    r30 = to_atlas(rad, MARGIN[3], MARGIN[0], t30, shape30, how="mean")
    lat = t30.f + (np.arange(shape30[0]) + 0.5) * t30.e
    return r30 * np.cos(np.radians(lat))[:, None], floor


def kernel() -> np.ndarray:
    dy = 111.32 * RES30
    dx = dy * math.cos(math.radians((MARGIN[1] + MARGIN[3]) / 2))
    ry, rx = int(KERNEL_KM / dy) + 1, int(KERNEL_KM / dx) + 1
    yy, xx = np.mgrid[-ry:ry + 1, -rx:rx + 1]
    d = np.hypot(yy * dy, xx * dx)
    d[ry, rx] = dx / 2                                                 # a cell's own light (A4)
    k = d ** (-2.3 * (1 + d / 1000))
    k[d > KERNEL_KM] = 0
    return k


def glow(light: np.ndarray, k: np.ndarray) -> np.ndarray:
    from scipy.signal import fftconvolve
    g = fftconvolve(light, k, mode="same")
    g[g < 1e-12] = 0                                                   # the transform's rounding, not light
    return g


def cell_of(lat, lon, t30):
    return int((t30.f - lat) / -t30.e), int((lon - t30.c) / t30.a)


def main() -> int:
    import statsmodels.api as sm
    atlas, prof = read(REV / "atlas_2014_region.tif")
    atlas = np.where(atlas >= 0, atlas, np.nan).astype("float64")
    elev = read(REV / "elevation_30s.tif")[0].astype("float64") / 1000
    shape30 = atlas.shape
    reg, codes = dark.regency_raster(shape30, prof["transform"])
    prov = np.array([0] + [int(c[:2]) for c in codes])[reg]

    empty15 = read(REV / "empty_land_15s.tif")[0].astype(bool)
    flares = pd.read_csv(REV / "flares_worldbank_idn_sites.csv")
    flare15 = dark.near_mask(list(zip(flares["lat"], flares["lon"])), FLARE_KM, MARGIN, RES15)
    k = kernel()

    floors, glows = {}, {}
    for name in COMPOSITES:
        light, floors[name] = light30(name, empty15, flare15, prof["transform"], shape30)
        glows[name] = glow(light, k).astype("float32")                # float32: the VM has 3.8 GB
        del light
        print(f"[sky] {name}: floor {floors[name]:.3f} nW/cm²/sr, glow up to {glows[name].max():.1f}", flush=True)
    del flare15

    def region(groups):
        return np.isin(prov, [p for g in groups.values() for p in g])

    g14 = glows["2014"]
    ok = np.isfinite(atlas) & (g14 > 0)
    fit = region(FIT) & ok & (atlas >= FIT_MIN * NATURAL)
    X = np.column_stack([np.ones(int(fit.sum())), np.log10(g14[fit]), elev[fit]])
    res = sm.RLM(np.log10(atlas[fit]), X, M=sm.robust.norms.HuberT()).fit()
    a, b, c = (float(v) for v in res.params)

    def model(g):
        out = np.zeros(g.shape, dtype="float32")
        pos = g > 0
        out[pos] = 10 ** (a + b * np.log10(g[pos].astype("float64")) + c * elev[pos])
        return out

    no_glow = int((region(FIT) & np.isfinite(atlas) & (atlas >= FIT_MIN * NATURAL) & (g14 == 0)).sum())
    sky = {}
    for name in list(glows):
        sky[name] = model(glows.pop(name))
    del g14

    def errors(mask):
        e = np.abs(mag(sky["2014"][mask]) - mag(atlas[mask]))
        return {"cells": int(mask.sum()), "median": float(np.median(e)), "p90": float(np.percentile(e, 90))}

    test = region(TEST) & np.isfinite(atlas) & (atlas >= TEST_MIN * NATURAL)
    c5 = errors(test)
    by_island = {k_: errors(region({k_: v}) & test) for k_, v in TEST.items()}
    in_fit = errors(fit)

    at = {s: cell_of(*ll, prof["transform"]) for s, ll in SITES.items()}
    site = {s: {"cell": list(rc), "elevation_m": float(elev[rc] * 1000), "atlas_2014_mag": float(mag(atlas[rc])),
                **{f"{name}_mag": float(mag(sky[name][rc])) for name in COMPOSITES}, "measured": MEASURED[s]}
            for s, rc in at.items()}
    gap = site["Timau"]["2025_mag"] - site["Bosscha"]["2025_mag"]
    gap_noaa20 = site["Timau"]["2025_noaa20_mag"] - site["Bosscha"]["2025_noaa20_mag"]

    # people under each level (the people grid is the case's 15" grid, inside the 30" margin grid)
    people = read(REV / "people_15s.tif")[0]
    p30 = to_atlas(people, config.BBOX[3], config.BBOX[0], prof["transform"], shape30)   # people in each atlas cell
    del people
    total = float(p30.sum())

    def shares(b):
        ratio = np.nan_to_num(b / NATURAL)
        return {lv: float(p30[ratio >= t].sum() / total) for lv, t in LEVELS.items()}

    land = reg > 0
    out = {
        "fit": {"a": a, "b": b, "c_per_km": c, "cells": int(fit.sum()), "bse": [float(v) for v in res.bse],
                "in_sample_error": in_fit, "fit_cells_without_glow": no_glow},
        "floors_nW": floors,
        "people_total": total,
        "people_share_at_or_above": {"atlas_2014": shares(atlas), **{f"model_{n}": shares(sky[n]) for n in COMPOSITES}},
        "land_cells": int(land.sum()),
        "land_share_darker_than": {str(t): {n: float((sky[n][land] / NATURAL <= t).mean()) for n in ("2025", "2025_noaa20")}
                                   for t in (0.01, 0.08, 1.0)},
        "sites": site,
        "checks": {
            "C-R5": {**c5, "by_island": by_island, "pass_marks": [PASS["C-R5_median"], PASS["C-R5_p90"]],
                     "passed": bool(c5["median"] <= PASS["C-R5_median"] and c5["p90"] <= PASS["C-R5_p90"])},
            "C-R6": {"timau_minus_bosscha_mag": gap, "noaa20_cross_check": gap_noaa20, "pass_mark": PASS["C-R6"],
                     "passed": bool(gap >= PASS["C-R6"])},
        },
    }
    import rasterio
    prof.update(dtype="float32", nodata=None, predictor=3, compress="deflate", tiled=True)
    for name, fn in (("2014", "sky_2014_model.tif"), ("2025", "sky_2025.tif"), ("2025_noaa20", "sky_2025_noaa20.tif")):
        with rasterio.open(REV / fn, "w", **prof) as dst:
            dst.write(sky[name].astype("float32"), 1)
    (REV / "checks_sky.json").write_text(json.dumps(out, indent=1))
    print(json.dumps({k_: out[k_] for k_ in ("fit", "checks")}, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
