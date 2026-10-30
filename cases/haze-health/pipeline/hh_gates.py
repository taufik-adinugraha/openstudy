"""Gates G-1 to G-6 (spec "Gates"; G-7's arithmetic is in hh_register.py). Pure functions on prepared tables; the
order of scoring (hh_score.py) calls them and writes each record. A failure removes the product, season, province
or check it names, and is reported.
"""
from __future__ import annotations

import math
from datetime import date

import numpy as np

import hh_common as c


# ── statistics shared by the checks ─────────────────────────────────────────────────────────────────────────
def rankdata(a) -> np.ndarray:
    """Ranks with ties averaged (as Spearman's rho needs)."""
    a = np.asarray(a, dtype=float)
    order = np.argsort(a, kind="mergesort")
    ranks = np.empty(len(a))
    ranks[order] = np.arange(1, len(a) + 1)
    sa = a[order]
    i = 0
    while i < len(sa):
        j = i
        while j + 1 < len(sa) and sa[j + 1] == sa[i]:
            j += 1
        if j > i:
            ranks[order[i:j + 1]] = (i + j + 2) / 2.0
        i = j + 1
    return ranks


def spearman(x, y) -> float:
    x, y = np.asarray(x, dtype=float), np.asarray(y, dtype=float)
    ok = np.isfinite(x) & np.isfinite(y)
    x, y = x[ok], y[ok]
    if len(x) < 3:
        return math.nan
    rx, ry = rankdata(x), rankdata(y)
    if rx.std() == 0 or ry.std() == 0:
        return math.nan
    return float(np.corrcoef(rx, ry)[0, 1])


def pct(a, q) -> float:
    """numpy's default percentile (linear interpolation)."""
    a = np.asarray(a, dtype=float)
    a = a[np.isfinite(a)]
    return float(np.percentile(a, q)) if len(a) else math.nan


def block_indices(n: int, block: int, gen) -> np.ndarray:
    """One moving-block resample of positions 0..n-1: blocks of `block` consecutive positions with random starts,
    concatenated and cut to n."""
    if n == 0:
        return np.array([], dtype=int)
    b = max(1, min(block, n))
    starts = gen.integers(0, n - b + 1, size=int(math.ceil(n / b)))
    return np.concatenate([np.arange(s, s + b) for s in starts])[:n]


# ════════════════════════════════════════════════════════════════════════════════════════════════════════════
# G-1 Ground complete
# ════════════════════════════════════════════════════════════════════════════════════════════════════════════
def g1_nea(daily: dict[date, dict], years=c.SEASONS) -> dict:
    out = {}
    for y in years:
        wd = c.window_days(y)
        n = sum(1 for d in wd if (daily.get(d) or {}).get("valid"))
        share = n / len(wd)
        out[y] = {"valid_days": n, "share": share,
                  "status": "complete" if share >= c.G1["nea_share"] else "incomplete"}
    return out


def g1_aeronet(daily_by_site: dict[str, dict[date, float]], years=c.SEASONS) -> dict:
    out = {}
    for site, daily in daily_by_site.items():
        out[site] = {}
        for y in years:
            n = sum(1 for d, v in daily.items() if d.year == y and c.in_window(d) and math.isfinite(v))
            out[site][y] = {"days": n, "status": "complete" if n >= c.G1["aeronet_min"] else "incomplete"}
    return out


# ════════════════════════════════════════════════════════════════════════════════════════════════════════════
# G-2 Each product follows Singapore at all
# ════════════════════════════════════════════════════════════════════════════════════════════════════════════
def sg_pairs(model: dict[date, float], nea: dict[date, dict], year: int) -> tuple[list, list, list]:
    ds, m, g = [], [], []
    for d in c.window_days(year):
        nd = nea.get(d) or {}
        v = model.get(d, math.nan)
        if nd.get("valid") and math.isfinite(v):
            ds.append(d)
            m.append(v)
            g.append(nd["pm25"])
    return ds, m, g


def g2(model_by_season: dict[int, dict[date, float]], nea: dict[date, dict], g1: dict) -> dict:
    """Per season: Spearman rho between the product at Singapore and NEA's daily mean over the window. Fit:
    rho >= 0.4. A season with < 10 NEA days above 37.5 or that G-1 finds incomplete is judged on the rho pooled over
    the product's seasons that are complete and hold >= 10 such days; with none, the product is not testable."""
    per, pool_m, pool_g = {}, [], []
    for y, model in model_by_season.items():
        ds, m, g = sg_pairs(model, nea, y)
        n_above = sum(1 for v in g if v > c.G2["above"])
        testable = g1.get(y, {}).get("status") == "complete" and n_above >= c.G2["min_days_above"]
        per[y] = {"rho": spearman(m, g), "n_days": len(ds), "nea_days_above_37_5": n_above, "testable": testable}
        if testable:
            pool_m += m
            pool_g += g
    pooled = spearman(pool_m, pool_g) if pool_m else math.nan
    any_testable = any(v["testable"] for v in per.values())
    for y, v in per.items():
        if v["testable"]:
            v["status"] = "fit" if v["rho"] >= c.G2["rho"] else "not fit"
            v["judged_on"] = "own season"
        elif any_testable:
            v["status"] = "fit" if pooled >= c.G2["rho"] else "not fit"
            v["judged_on"] = "pooled rho"
        else:
            v["status"] = "not testable"
            v["judged_on"] = "no season qualifies; stays eligible"
    return {"seasons": per, "pooled_rho": pooled}


# ════════════════════════════════════════════════════════════════════════════════════════════════════════════
# G-3 Version seams
# ════════════════════════════════════════════════════════════════════════════════════════════════════════════
def cell_areas_km2(lats: np.ndarray, dlat: float, dlon: float) -> np.ndarray:
    r = 6371.0088
    lat = np.radians(np.asarray(lats, dtype=float))
    return (r ** 2) * np.radians(dlon) * np.abs(np.sin(lat + np.radians(dlat) / 2) - np.sin(lat - np.radians(dlat) / 2))


def box_total(ex: dict, area_by_unit: np.ndarray, in_box: np.ndarray, year: int) -> float:
    """S: sum over cells in the box and window days of the cell's area x (PM - Med), each product on its own grid
    with its own cell medians. NaN cells or days drop out of the sum."""
    m = np.array([c.in_window(d) and d.year == year for d in ex["days"]])
    e = ex["e"][m][:, in_box]
    return float(np.nansum(e * area_by_unit[in_box][None, :]))


def g3_camsf(s_camsf: dict[int, float], s_merra2: dict[int, float]) -> dict:
    """CAMS-F's seam: the ratio of CAMS-F's S to MERRA-2's in 2015, 2019, 2023 and 2026. Comparable: 2026's ratio
    inside the range of the three earlier ratios, or within +-25% of their geometric mean. Undecidable (treated as
    not comparable) if any ratio cannot be formed."""
    ratios = {}
    for y in (2015, 2019, 2023, 2026):
        a, b = s_camsf.get(y), s_merra2.get(y)
        ratios[y] = (a / b) if (a is not None and b not in (None, 0) and math.isfinite(a) and math.isfinite(b)) \
            else None
    if any(v is None for v in ratios.values()):
        return {"status": "undecidable", "treated_as": "not comparable", "ratios": ratios}
    early = [ratios[y] for y in (2015, 2019, 2023)]
    inside = min(early) <= ratios[2026] <= max(early)
    gm = math.exp(sum(math.log(v) for v in early) / 3) if all(v > 0 for v in early) else None
    near = gm is not None and abs(ratios[2026] / gm - 1) <= c.G3["camsf_tol"]
    return {"status": "comparable" if (inside or near) else "not comparable", "ratios": ratios,
            "inside_range": inside, "geometric_mean": gm, "within_25pct_of_gm": near,
            "note": None if gm is not None else "a ratio <= 0: no geometric mean; the range test alone applies"}


def g3_geoscf(v1: np.ndarray, v2: np.ndarray, v1_excess: np.ndarray) -> dict:
    """Over the regency-days both versions have: sum(v2)/sum(v1) within 1 +- 0.15 and Spearman rho >= 0.9.
    Undecidable (treated as not comparable) with < 10 regency-days whose v1 excess is above 15."""
    v1, v2, ex = (np.asarray(a, dtype=float).ravel() for a in (v1, v2, v1_excess))
    both = np.isfinite(v1) & np.isfinite(v2)
    n_ex = int(np.sum(both & np.isfinite(ex) & (np.where(np.isfinite(ex), ex, -np.inf) > c.G3["geoscf_excess"])))
    if n_ex < c.G3["geoscf_min_days"]:
        return {"status": "undecidable", "treated_as": "not comparable", "regency_days": int(both.sum()),
                "regency_days_v1_excess_above_15": n_ex}
    ratio = float(v2[both].sum() / v1[both].sum()) if v1[both].sum() else math.nan
    rho = spearman(v1[both], v2[both])
    ok = abs(ratio - 1) <= c.G3["geoscf_ratio_tol"] and rho >= c.G3["geoscf_rho"]
    return {"status": "comparable" if ok else "not comparable", "ratio_of_sums": ratio, "rho": rho,
            "regency_days": int(both.sum()), "regency_days_v1_excess_above_15": n_ex}


# ════════════════════════════════════════════════════════════════════════════════════════════════════════════
# G-4 Population
# ════════════════════════════════════════════════════════════════════════════════════════════════════════════
def g4(worldpop: dict[str, float], bps: dict[str, float]) -> dict:
    """WorldPop's 2026 regency totals within +-10% of BPS's in >= 90% of regencies: agrees; otherwise WorldPop is
    scaled to BPS's totals within each regency (the 2026 population only)."""
    common = sorted(r for r in worldpop if r in bps and bps[r] > 0)
    within = [r for r in common if abs(worldpop[r] / bps[r] - 1) <= c.G4["tol"]]
    share = len(within) / len(common) if common else 0.0
    agrees = share >= c.G4["share"]
    scale = {r: 1.0 for r in worldpop} if agrees else {r: (bps[r] / worldpop[r] if r in bps and worldpop[r] > 0
                                                          else 1.0) for r in worldpop}
    return {"status": "agrees" if agrees else "rescaled", "share_within_10pct": share, "regencies": len(common),
            "only_worldpop": sorted(set(worldpop) - set(bps)), "only_bps": sorted(set(bps) - set(worldpop)),
            "scale": scale}


# ════════════════════════════════════════════════════════════════════════════════════════════════════════════
# G-5 SKDR extraction (prints pass or fail only)
# ════════════════════════════════════════════════════════════════════════════════════════════════════════════
def g5_table(provinces: dict[str, float], national: float) -> bool:
    """A table passes when its province values add up to its printed national total within 1%."""
    vals = [v for v in provinces.values() if v is not None and math.isfinite(v)]
    if national is None or not math.isfinite(national) or national <= 0 or not vals:
        return False
    return abs(sum(vals) - national) <= c.G5["tol"] * national


# ════════════════════════════════════════════════════════════════════════════════════════════════════════════
# G-6 A baseline exists (and the edge rule for missing reports)
# ════════════════════════════════════════════════════════════════════════════════════════════════════════════
def edge_window(a: int, b: int, have: dict[int, set]) -> dict:
    """Window count over data weeks a..b uses reports M(a) and M(b+1). A report missing in either year moves that
    edge outward to the nearest week whose report exists in both years, by at most two weeks."""
    both = have[c.BASELINE_YEAR] & have[2026]
    start = next((k for k in range(a, a - c.G6["edge_max_weeks"] - 1, -1) if k in both), None)
    end = next((k for k in range(b + 1, b + 2 + c.G6["edge_max_weeks"]) if k in both), None)
    if start is None or end is None:
        return {"ok": False, "why": "an edge would move more than two weeks"}
    return {"ok": True, "a": start, "b": end - 1, "moved": (a - start, end - 1 - b)}


def week_formable(w: int, have_year: set) -> bool:
    """A week's count is the difference of two consecutive reports: M(w+1) - M(w)."""
    return w in have_year and (w + 1) in have_year


def g6(a: int, b: int, have: dict[int, set], smoke_driven_2025_in_window: bool) -> dict:
    """Province p (smoke window a..b of 2026's data weeks) enters Q3-1 and Q3-2 when (a) and (c) hold, Q3-3 and
    Q4-1 when (b) holds as well. (a) M17, M26 and the bracketing reports exist in both years (after the edge rule);
    (b) week counts can be formed for >= 80% of the window's weeks in both years; (c) the central product shows no
    smoke-driven day above 55 for p in 2025 within the window's data weeks (smoke_driven_2025_in_window, computed by
    the caller on the window this function returns)."""
    pre = all(n in have[y] for y in (c.BASELINE_YEAR, 2026) for n in c.Q31["pre_reports"])
    ew = edge_window(a, b, have)
    out = {"pre_reports": pre, "edge": ew}
    out["a_ok"] = pre and ew["ok"]
    if ew["ok"]:
        weeks = list(range(ew["a"], ew["b"] + 1))
        share = {y: sum(week_formable(w, have[y]) for w in weeks) / len(weeks) for y in (c.BASELINE_YEAR, 2026)}
        out["weekly_share"] = share
        out["b_ok"] = all(v >= c.G6["weekly_share"] for v in share.values())
        out["weeks"] = weeks
    else:
        out["b_ok"] = False
    out["c_ok"] = not smoke_driven_2025_in_window
    out["enters_q31_q32"] = out["a_ok"] and out["c_ok"]
    out["enters_q33_q41"] = out["enters_q31_q32"] and out["b_ok"]
    return out
