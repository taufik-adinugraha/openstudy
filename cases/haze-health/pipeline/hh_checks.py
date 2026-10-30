"""Checks Q1-1..Q1-3, Q2-1, Q2-2, Q6-1..Q6-5, Q8-1, eligibility and the central product (spec "Checks").

Pure functions: each takes prepared numbers and returns its outcome with the numbers behind it. The order of
scoring (hh_score.py) prepares the inputs, calls these in the spec's order and writes the records.
"""
from __future__ import annotations

import math
from datetime import date

import numpy as np

import hh_common as c
from hh_gates import block_indices, pct, spearman

UNDECIDABLE = "undecidable"


# ════════════════════════════════════════════════════════════════════════════════════════════════════════════
# Eligibility, seams, smoke excess, the central product (spec "Eligible products and the central product")
# ════════════════════════════════════════════════════════════════════════════════════════════════════════════
def eligible_season(coverage_share: float, g2_status: str | None) -> bool:
    """Covers >= 95% of the season's window days at the pull, and G-2 does not find it 'not fit' in it."""
    return coverage_share >= c.COVERAGE_MIN and g2_status != "not fit"


def seam_between(product: str, s: int, t: int, g3: dict) -> bool:
    """True when a seam G-3 finds not comparable (or cannot decide) lies between seasons s and t. CAMS-F's seam lies
    between 2026 and every earlier season; GEOS-CF's between its v1 seasons and 2026 (v2). MERRA-2 has none."""
    if 2026 not in (s, t) or s == t:
        return False
    key = {"CAMS-F": "CAMS-F", "GEOS-CF": "GEOS-CF"}.get(product)
    return key is not None and g3.get(key, {}).get("status") != "comparable"


def has_smoke_excess(product: str, season: int, quiet_ok: bool, g3: dict) -> bool:
    """A product has a smoke excess with >= 3 quiet years; for 2026, CAMS-F and GEOS-CF also need G-3 to find their
    seam comparable. CAMS-R is never compared with 2026."""
    if not quiet_ok:
        return False
    if season == 2026:
        if product == "CAMS-R":
            return False
        if product in ("CAMS-F", "GEOS-CF"):
            return g3.get(product, {}).get("status") == "comparable"
    return True


def eligible_pair(product: str, s: int, t: int, elig: dict, quiet_ok: bool, g3: dict) -> bool:
    """Eligible for comparing s and t (Q1, Q2 also need a smoke excess in every season compared)."""
    return bool(elig.get(s) and elig.get(t)) and not seam_between(product, s, t, g3) \
        and has_smoke_excess(product, s, quiet_ok, g3) and has_smoke_excess(product, t, quiet_ok, g3)


def central_product(candidates: dict[str, float]) -> dict:
    """Of the products eligible for 2026 that have a 2026 smoke excess (keys), the one with the highest Q6-1 rho at
    Singapore in 2026; a tie to three decimals goes to MERRA-2, then CAMS-F, then GEOS-CF."""
    ok = {p: r for p, r in candidates.items() if r is not None and math.isfinite(r)}
    if not ok:
        return {"product": None, "why": "no product eligible for 2026 with a smoke excess and a 2026 Q6-1 rho"}
    best = max(round(r, 3) for r in ok.values())
    tied = [p for p in c.TIE_ORDER if p in ok and round(ok[p], 3) == best]
    return {"product": tied[0], "rho_2026": ok[tied[0]], "candidates": ok, "tied": tied}


# ════════════════════════════════════════════════════════════════════════════════════════════════════════════
# Q1: how much smoke (2026 against 2015, 2019, 2023)
# ════════════════════════════════════════════════════════════════════════════════════════════════════════════
def ratio(a: float, b: float) -> float:
    if b == 0:
        return math.inf if a > 0 else math.nan
    return a / b


def q1(r_by_product: dict[str, float]) -> dict:
    """R = smoke-driven person-days above 55 in 2026 / the same in the earlier season (2026 population for both),
    national, per eligible product. Worse: R > 1.10 in every one; milder: R < 0.90 in every one; otherwise the
    products disagree. Undecidable with fewer than two eligible products."""
    rs = {p: r for p, r in r_by_product.items()}
    if len(rs) < c.Q1["min_products"]:
        return {"status": UNDECIDABLE, "R": rs, "why": "fewer than two eligible products"}
    vals = list(rs.values())
    if all(v > c.Q1["worse"] for v in vals):
        st = "2026 was worse"
    elif all(v < c.Q1["milder"] for v in vals):
        st = "2026 was milder"
    else:
        st = "the products disagree"
    fin = [v for v in vals if math.isfinite(v)]
    return {"status": st, "R": rs, "range": (min(fin), max(fin)) if fin else None}


# ════════════════════════════════════════════════════════════════════════════════════════════════════════════
# Q2: who breathed most
# ════════════════════════════════════════════════════════════════════════════════════════════════════════════
def top10(values: dict[str, float], tiebreak: dict[str, float] | None, tie_rule: str) -> list[str]:
    """The 10 regencies with the highest values. tie_rule (pending amendment 'Q2-1 ties'): 'other-then-code' breaks
    ties at the tenth place by the other list's measure, then by BPS code."""
    if tie_rule != "other-then-code":
        raise ValueError(f"unknown tie rule {tie_rule}")
    tb = tiebreak or {}
    order = sorted(values, key=lambda r: (-values[r], -tb.get(r, 0.0), r))
    return order[:c.Q21["top"]]


def q2_1(lists: dict[str, tuple[list[str], list[str]]]) -> dict:
    """Stable: in both lists (person-days, days per person), every pair of products shares >= 7 of the 10."""
    prods = sorted(lists)
    if len(prods) < c.Q21["min_products"]:
        return {"status": UNDECIDABLE, "why": "fewer than two products eligible for 2026 with a smoke excess"}
    shared = {}
    for i, a in enumerate(prods):
        for b in prods[i + 1:]:
            shared[f"{a}|{b}"] = (len(set(lists[a][0]) & set(lists[b][0])), len(set(lists[a][1]) & set(lists[b][1])))
    stable = all(x >= c.Q21["shared"] and y >= c.Q21["shared"] for x, y in shared.values())
    return {"status": "stable" if stable else "unstable", "shared_person_days_days": shared, "lists": lists}


def q2_2(shares: dict[str, tuple[float, float]]) -> dict:
    """Under-fives' share of smoke-driven person-days above 55 minus their share of the 2026 population, in points.
    Over-represented: >= +1 in every product; under-represented: <= -1 in every product; the products disagree:
    >= +1 in one and <= -1 in another; about in proportion otherwise."""
    if not shares:
        return {"status": UNDECIDABLE, "why": "no product eligible for 2026 with a smoke excess"}
    gap = {p: round(100.0 * (a - b), 10) for p, (a, b) in shares.items()}      # 10 decimals: float noise only
    v = list(gap.values())
    if all(x >= c.Q22["pp"] for x in v):
        st = "over-represented"
    elif all(x <= -c.Q22["pp"] for x in v):
        st = "under-represented"
    elif any(x >= c.Q22["pp"] for x in v) and any(x <= -c.Q22["pp"] for x in v):
        st = "the products disagree"
    else:
        st = "about in proportion"
    return {"status": st, "gap_points": gap, "shares": shares}


# ════════════════════════════════════════════════════════════════════════════════════════════════════════════
# Q6: can satellites measure the smoke people breathe?
# ════════════════════════════════════════════════════════════════════════════════════════════════════════════
def q6_1(rho: float, n_above: int, g1_complete: bool) -> dict:
    if not g1_complete:
        return {"status": UNDECIDABLE, "rho": rho, "why": "G-1 finds NEA incomplete"}
    if n_above < c.Q61["min_days_above"]:
        return {"status": UNDECIDABLE, "rho": rho, "why": "NEA has fewer than 10 days above 37.5"}
    st = "follows the smoke" if rho >= c.Q61["follows"] else ("does not" if rho < c.Q61["does_not"] else "partly")
    return {"status": st, "rho": rho, "nea_days_above_37_5": n_above}


def band_verdict(lo: float, hi: float, band=c.Q62["band"]) -> str:
    if hi < band[0]:
        return "reads low"
    if lo > band[1]:
        return "reads high"
    if band[0] <= lo and hi <= band[1]:
        return "within about a quarter"
    return "unclear"


def median_ratio_ci(seasons: list[dict], gen, n_boot: int = c.N_BOOT, k: float = 1.0) -> dict:
    """Median of k*model/ground on smoke days, pooled over the seasons given, with a 95% percentile interval from
    7-day moving blocks of each season's days (resampled within seasons). Each season: {'model': [...],
    'ground': [...], 'smoke': [...]} aligned over the season's days."""
    rat = [np.where(np.asarray(s["smoke"], bool), k * np.asarray(s["model"], float) / np.asarray(s["ground"], float),
                    np.nan) for s in seasons]
    allr = np.concatenate(rat) if rat else np.array([])
    allr = allr[np.isfinite(allr)]
    n = len(allr)
    if n == 0:
        return {"median": math.nan, "ci": (math.nan, math.nan), "n_smoke_days": 0}
    boots = []
    for _ in range(n_boot):
        draw = np.concatenate([r[block_indices(len(r), c.BLOCK_DAYS, gen)] for r in rat])
        draw = draw[np.isfinite(draw)]
        boots.append(np.median(draw) if len(draw) else np.nan)
    return {"median": float(np.median(allr)), "ci": (pct(boots, c.CI[0]), pct(boots, c.CI[1])), "n_smoke_days": n}


def q6_2(seasons: list[dict], gen) -> dict:
    """Reads low (upper bound < 0.8), reads high (lower bound > 1.25), within about a quarter (the whole interval
    inside 0.8-1.25), unclear otherwise; undecidable with fewer than 10 smoke days."""
    r = median_ratio_ci(seasons, gen)
    if r["n_smoke_days"] < c.Q62["min_days"]:
        return {"status": UNDECIDABLE, **r, "why": "fewer than 10 smoke days"}
    return {"status": band_verdict(*r["ci"]), **r}


def q6_2_pky(all_days: list[dict], without_500: list[dict], gen) -> dict:
    """Palangka Raya 2019: the verdict on all smoke days and without days when any sensor read above 500; if the
    two differ, Palangka Raya is undecidable."""
    a, b = q6_2(all_days, gen), q6_2(without_500, gen)
    if UNDECIDABLE in (a["status"], b["status"]):
        return {"status": UNDECIDABLE, "all": a, "without_500": b, "why": "fewer than 10 smoke days"}
    if a["status"] != b["status"]:
        return {"status": UNDECIDABLE, "all": a, "without_500": b, "why": "the verdicts with and without days above "
                                                                         "500 differ"}
    return {"status": a["status"], "all": a, "without_500": b}


def q6_3(anomaly: list[float], ground: list[float], site: str) -> dict:
    """TROPOMI CO anomaly (within 50 km, minus its quiet-year median) against ground daily PM2.5. Tracks it:
    rho >= 0.5; does not: rho < 0.3; partly otherwise. Undecidable with < 30 days with a valid overpass, or, at
    Singapore, with < 10 of them above 37.5."""
    a, g = np.asarray(anomaly, float), np.asarray(ground, float)
    ok = np.isfinite(a) & np.isfinite(g)
    n = int(ok.sum())
    n_above = int(np.sum(g[ok] > c.T_IT3))
    rho = spearman(a[ok], g[ok]) if n >= 3 else math.nan
    if n < c.Q63["min_days"]:
        return {"status": UNDECIDABLE, "rho": rho, "n_days": n, "why": "fewer than 30 days with a valid overpass"}
    if site == "Singapore" and n_above < c.Q63["sg_min_above"]:
        return {"status": UNDECIDABLE, "rho": rho, "n_days": n, "why": "fewer than 10 overpass days above 37.5"}
    st = "tracks it" if rho >= c.Q63["tracks"] else ("does not" if rho < c.Q63["does_not"] else "partly")
    return {"status": st, "rho": rho, "n_days": n, "n_above_37_5": n_above}


def q6_4(overpass, valid, smoke, other, gen, n_boot: int = c.N_BOOT) -> dict:
    """Share of smoke days with no valid VIIRS AOD against the share on the other days (both among days with an
    overpass). Blind more often: at least 1.5 times, with the interval of the difference above 0 (7-day blocks).
    Undecidable with fewer than 15 smoke days with an overpass."""
    ov, va, sm, ot = (np.asarray(x, bool) for x in (overpass, valid, smoke, other))
    s_n, o_n = int(np.sum(sm & ov)), int(np.sum(ot & ov))

    def shares(ix):
        a, b = sm[ix] & ov[ix], ot[ix] & ov[ix]
        sa = np.sum(a & ~va[ix]) / a.sum() if a.sum() else np.nan
        sb = np.sum(b & ~va[ix]) / b.sum() if b.sum() else np.nan
        return sa, sb

    sa, sb = shares(np.arange(len(sm)))
    if s_n < c.Q64["min_days"]:
        return {"status": UNDECIDABLE, "smoke_days_with_overpass": s_n, "why": "fewer than 15 smoke days with an "
                                                                               "overpass"}
    diffs = []
    for _ in range(n_boot):
        x, y = shares(block_indices(len(sm), c.BLOCK_DAYS, gen))
        diffs.append(x - y)
    ci = (pct(diffs, c.CI[0]), pct(diffs, c.CI[1]))
    times = (sa / sb) if sb else (math.inf if sa > 0 else math.nan)
    blind = times >= c.Q64["ratio"] and ci[0] > 0
    return {"status": "blind more often on bad days" if blind else "not shown", "share_smoke_blind": sa,
            "share_other_blind": sb, "times": times, "diff_ci": ci, "smoke_days_with_overpass": s_n,
            "other_days_with_overpass": o_n}


def q6_5_factor(sg_seasons: list[dict]) -> float:
    """k = the median of ground / model over Singapore's smoke days, pooled over the product's seasons (one
    version)."""
    r = np.concatenate([np.where(np.asarray(s["smoke"], bool), np.asarray(s["ground"], float) /
                                 np.asarray(s["model"], float), np.nan) for s in sg_seasons])
    r = r[np.isfinite(r)]
    return float(np.median(r)) if len(r) else math.nan


def q6_5(sg_pooled_verdict: str, sg_seasons: list[dict], pky_all: list[dict], pky_wo500: list[dict]) -> dict:
    """Only for a product whose pooled Singapore Q6-2 verdict reads low or high. The correction holds when the
    corrected median of model / ground on Palangka Raya's smoke days lies from 0.7 to 1.3. Undecidable as Q6-2 at
    Palangka Raya (fewer than 10 smoke days, or the verdicts with and without days above 500 differ)."""
    if sg_pooled_verdict not in ("reads low", "reads high"):
        return {"status": "not run", "why": f"pooled Singapore Q6-2 verdict is '{sg_pooled_verdict}'"}
    k = q6_5_factor(sg_seasons)
    out = {"k": k}
    verdicts = []
    for name, ss in (("all", pky_all), ("without_500", pky_wo500)):
        r = np.concatenate([np.where(np.asarray(s["smoke"], bool), k * np.asarray(s["model"], float) /
                                     np.asarray(s["ground"], float), np.nan) for s in ss])
        r = r[np.isfinite(r)]
        med = float(np.median(r)) if len(r) else math.nan
        out[name] = {"corrected_median": med, "n_smoke_days": len(r)}
        if len(r) < c.Q62["min_days"]:
            return {"status": UNDECIDABLE, **out, "why": "fewer than 10 smoke days at Palangka Raya"}
        verdicts.append("holds" if c.Q65["band"][0] <= med <= c.Q65["band"][1] else "does not")
    if verdicts[0] != verdicts[1]:
        return {"status": UNDECIDABLE, **out, "why": "the verdicts with and without days above 500 differ"}
    return {"status": "the correction holds" if verdicts[0] == "holds" else "it does not", **out}


def correction_dimension(q65_status: str, k: float | None) -> list:
    """{k} if Q6-5 holds; {none, k} as the two ends if it does not; {none} if not run or undecidable."""
    if q65_status == "the correction holds":
        return [k]
    if q65_status == "it does not":
        return [None, k]
    return [None]


# ════════════════════════════════════════════════════════════════════════════════════════════════════════════
# Q8-1: did school orders cover the days our model put above the circular's trigger?
# ════════════════════════════════════════════════════════════════════════════════════════════════════════════
def school_days(start: date, end: date, holidays: set[date]) -> list[date]:
    """Monday to Friday, without national holidays and collective leave days."""
    return [d for d in c.days(start, end) if d.weekday() < 5 and d not in holidays]


def q8_1(x_by_regency: dict[str, dict[date, float]], covered: dict[str, set], regencies: list[str],
         days: list[date], g7_status: str, any_follows_2026: bool, level_established: bool) -> dict:
    """(a) of the days our model put above 150.4, the share covered by a PAUD-SMP remote or closure order; (b) of
    the order days, the share our model put at or below 55.4. Days within +-20% of the threshold in question are
    left out. Pooled over regencies passing G-7."""
    why = []
    if g7_status != "usable":
        why.append("G-7 not usable")
    if len(regencies) < c.Q81["min_regencies"]:
        why.append("fewer than 10 regencies qualify")
    if not any_follows_2026:
        why.append("no product eligible for 2026 has Q6-1 'follows the smoke' in 2026")
    if not level_established:
        why.append("the central product's level near the fires is not established")
    t, lo, band = c.Q81["trigger"], c.Q81["low"], c.Q81["band"]
    a_n = a_cov = b_n = b_low = left = total = 0
    for r in regencies:
        for d in days:
            v = x_by_regency.get(r, {}).get(d, math.nan)
            if not math.isfinite(v):
                continue
            total += 1
            on = d in covered.get(r, set())
            near_t = abs(v - t) <= band * t
            near_lo = abs(v - lo) <= band * lo
            left += near_t or (on and near_lo)
            if not near_t and v > t:
                a_n += 1
                a_cov += on
            if on and not near_lo:
                b_n += 1
                b_low += v <= lo
    share_left = left / total if total else math.nan
    if total and share_left > c.Q81["max_left_out"]:
        why.append("more than 30% of school days are left out")
    sa = a_cov / a_n if a_n else math.nan
    sb = b_low / b_n if b_n else math.nan
    out = {"share_a": sa, "share_b": sb, "days_above_trigger": a_n, "order_days": b_n, "school_days": total,
           "share_left_out": share_left, "regencies": len(regencies)}
    if why:
        return {"status": UNDECIDABLE, **out, "why": why}
    ha = math.isfinite(sa) and sa >= c.Q81["covered"]
    hb = math.isfinite(sb) and sb <= c.Q81["clean"]
    st = ("orders covered most of our model's high days" if ha and hb else
          "partly" if (ha or hb) else "little overlap with our model's high days")
    return {"status": st, **out}
