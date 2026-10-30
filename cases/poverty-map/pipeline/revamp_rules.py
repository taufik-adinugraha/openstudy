"""Pure arithmetic and outcome rules for every check and measurement of spec/revamp-2026-10.md.

No data are read here: every function takes numbers and returns numbers or a label, so tests/ can drive each rule
on made-up values on both sides of every boundary. The marks come from revamp_common (copied from the spec).
"""
from __future__ import annotations

import math
import re
from decimal import Decimal, InvalidOperation

import numpy as np

import revamp_common as rc

UNDECIDABLE = "Undecidable"
EPS = 1e-9          # marks are compared after float error: 8.47 - 6.97 is 1.5000000000000009, and |D| <= 1.5 holds


def le(a: float, b: float) -> bool:
    """a <= b, allowing float error."""
    return a <= b + EPS


def ge(a: float, b: float) -> bool:
    """a >= b, allowing float error."""
    return a >= b - EPS


def lt(a: float, b: float) -> bool:
    """a < b by more than float error."""
    return a < b - EPS


# ── units ────────────────────────────────────────────────────────────────────────────────────────────────────────
def pip_pct(fraction) -> float:
    """PIP returns fractions; every PIP headcount is multiplied by 100 before it meets a BPS percent."""
    return float(fraction) * 100.0


def bps_line_on_pip(line_rp_month: float, ppp: float, cpi: float) -> float:
    """L_Y = (line_Y x 12 / 365) / (ppp x cpi_Y), 2021 PPP dollars a person a day."""
    return (float(line_rp_month) * 12.0 / 365.0) / (float(ppp) * float(cpi))


def pip_line_in_rp_month(usd_day: float, ppp: float, cpi: float) -> float:
    """The inverse of bps_line_on_pip: a PPP line in rupiah a person a month at year Y's prices."""
    return float(usd_day) * float(ppp) * float(cpi) * 365.0 / 12.0


def per_day(rp_month: float) -> float:
    return float(rp_month) * 12.0 / 365.0


def cent(line) -> float:
    """Amendment 1, item 3: PIP answers at the cent; a requested line is rounded to the nearest US$0.01, half up."""
    return float(rc.round_half_up(line, 2))


def round_condition(framework_row: dict | None, estimate_type: str | None) -> tuple[bool, str]:
    """A PIP year counts as BPS's round only if the pinned framework row shows a February or March base month and
    the year is not a nowcast."""
    if not framework_row:
        return False, "no framework row"
    bm = str(framework_row.get("wf_baseprice", "")).strip().lower()
    m = re.fullmatch(r"(\d{4})m(\d{1,2})", bm)
    if not m:
        return False, f"base month not stated ({bm!r})"
    month = int(m.group(2))
    if month not in (2, 3):
        return False, f"base month {bm} is not February or March"
    et = (estimate_type or "").strip().lower()
    if et and et != "actual":
        return False, f"estimate_type {estimate_type!r} (not a survey year)"
    return True, f"base month {bm}; estimate_type {estimate_type!r}"


# ── Q1-1 ─────────────────────────────────────────────────────────────────────────────────────────────────────────
def q1_1_outcome(h_pct: float, bps_p0: float) -> tuple[float, str]:
    d = float(h_pct) - float(bps_p0)
    a = abs(d)
    lab = rc.Q1_1["labels"]
    if le(a, rc.Q1_1["same"]):
        return d, lab[0]
    if le(a, rc.Q1_1["close"]):
        return d, lab[1]
    return d, lab[2]


def gap_share_line(h_pct: float, bps_p0: float, top: float = 64.1) -> float:
    """M1-2: how much of the gap between BPS's P0 and 64.1% is the line: (64.1 - H) / (64.1 - P0)."""
    return (top - h_pct) / (top - bps_p0)


# ── pace (M4-2, M4-3, Q4-2) ──────────────────────────────────────────────────────────────────────────────────────
def ols_slope(xs, ys) -> float:
    x = np.asarray(xs, dtype="float64")
    y = np.asarray(ys, dtype="float64")
    if len(x) < 2 or np.ptp(x) == 0:
        return float("nan")
    xm, ym = x.mean(), y.mean()
    return float(((x - xm) * (y - ym)).sum() / ((x - xm) ** 2).sum())


def pace(series: dict[int, float], span: tuple[int, int]) -> dict:
    """OLS slope of March P0 on year over the span (years inclusive), points a year, and the slope over the span's
    mean P0 (percent of the level a year)."""
    yrs = [y for y in range(span[0], span[1] + 1) if y in series and series[y] is not None]
    vals = [float(series[y]) for y in yrs]
    s = ols_slope(yrs, vals)
    mean = float(np.mean(vals)) if vals else float("nan")
    return {"span": list(span), "years": yrs, "n": len(yrs), "slope_pts_per_year": s, "mean_p0": mean,
            "pct_of_level_per_year": 100.0 * s / mean if mean else float("nan"),
            "missing_years": [y for y in range(span[0], span[1] + 1) if y not in yrs]}


def m4_3_reading(p_recent: float, p_base: float) -> tuple[float | None, str]:
    lab = rc.M4_3["labels"]
    if ge(p_recent, 0):
        return None, lab[0]
    if ge(p_base, 0):
        return None, "undefined: the 2015-2019 pace is not a decline"
    q = p_recent / p_base
    if lt(q, rc.M4_3["slowed"]):
        return q, lab[1]
    if lt(q, rc.M4_3["same"]):
        return q, lab[2]
    return q, lab[3]


# ── Q4-2 ─────────────────────────────────────────────────────────────────────────────────────────────────────────
def q4_2_outcome(h: dict[int, float]) -> tuple[str, list[str]]:
    """'Holds' if lower in 2019 than in 2015 and lower in 2025 than in 2022 (end points)."""
    failed = []
    if not h[2019] < h[2015]:
        failed.append("2015-2019")
    if not h[2025] < h[2022]:
        failed.append("2022-2025")
    lab = rc.Q4_2["labels"]
    return (lab[0] if not failed else lab[1]), failed


def similar_pace(ratio: float) -> bool:
    lo, hi = rc.Q4_2["similar"]
    return ge(ratio, lo) and le(ratio, hi)


# ── Q4-3 ─────────────────────────────────────────────────────────────────────────────────────────────────────────
def chain_mom(rates_pct) -> float:
    """Product of (1 + month-on-month inflation / 100)."""
    out = 1.0
    for r in rates_pct:
        out *= 1.0 + float(r) / 100.0
    return out


def months_between(first: tuple[int, int], last: tuple[int, int]) -> list[tuple[int, int]]:
    """Every (year, month) from first to last, both included."""
    y, m = first
    out = []
    while (y, m) <= last:
        out.append((y, m))
        m += 1
        if m == 13:
            y, m = y + 1, 1
    return out


def q4_3_outcome(index: float) -> str:
    lab = rc.Q4_3["labels"]
    if le(abs(index - 1.0), rc.Q4_3["band"]):
        return lab[0]
    return lab[1] if index > 1.0 else lab[2]


# ── Q4-4 ─────────────────────────────────────────────────────────────────────────────────────────────────────────
def q4_4_outcome(p0_ratio: float, px_ratio: float) -> str:
    lab = rc.Q4_4["labels"]
    return lab[0] if le(px_ratio, p0_ratio) else lab[1]


# ── Q5-2, Q5-4, M5-4, M5-5 ───────────────────────────────────────────────────────────────────────────────────────
def q5_2_outcome(pairs: dict[int, tuple[float, float]]) -> tuple[str, list[int], list[int]]:
    """pairs: year -> (share among poor households, share among non-poor). 'Less often poor' if lower among poor
    households in at least 10 of the 13 years; undecidable with fewer than 10 years."""
    years = sorted(pairs)
    if len(years) < rc.Q5_2["min_years"]:
        return UNDECIDABLE, [], years
    lower = [y for y in years if pairs[y][0] < pairs[y][1]]
    not_lower = [y for y in years if y not in lower]
    lab = rc.Q5_2["labels"]
    return (lab[0] if len(lower) >= rc.Q5_2["need"] else lab[1]), lower, not_lower


def q5_4_outcome(shares: dict[int, dict[str, float]]) -> tuple[str, list[int]]:
    """shares: year -> {'not working', 'farming', 'industry', 'other'}; farming the largest of the four every year."""
    years = sorted(shares)
    if len(years) < rc.Q5_4["min_years"]:
        return UNDECIDABLE, years
    not_largest = [y for y in years
                   if not all(shares[y]["farming"] > v for k, v in shares[y].items() if k != "farming")]
    lab = rc.Q5_4["labels"]
    return (lab[0] if not not_largest else lab[1]), not_largest


def m5_4_reading(sizes: dict[int, tuple[float, float]]) -> tuple[str, list[int]]:
    """sizes: year -> (poor, non-poor) household size; 'bigger' if larger by at least 0.5 in every year."""
    short = [y for y in sorted(sizes) if not ge(sizes[y][0] - sizes[y][1], rc.M5_4["gap"])]
    return ("bigger" if not short else "not bigger by 0.5 in every year"), short


def m5_5_reading(rates: dict[int, tuple[float, float]]) -> tuple[str, list[int]]:
    """rates: March year -> (under 18, 18 and over); 'more often poor' if at least 1 point higher every March."""
    short = [y for y in sorted(rates) if not ge(rates[y][0] - rates[y][1], rc.M5_5["gap"])]
    return ("more often poor" if not short else "not 1 point higher in every March"), short


# ── Q5-5 ─────────────────────────────────────────────────────────────────────────────────────────────────────────
def spearman(x, y) -> float:
    from scipy import stats
    x = np.asarray(x, "float64")
    y = np.asarray(y, "float64")
    if len(x) < 3:
        return float("nan")
    return float(stats.spearmanr(x, y).statistic)


def q5_5_outcome(n_matched: int, median_width: float, rho: float, median_within: float) -> str:
    if n_matched < rc.Q5_5["min_matched"] or not le(median_width, rc.Q5_5["max_median_width"]):
        return UNDECIDABLE
    lab = rc.Q5_5["labels"]
    return lab[0] if (ge(rho, rc.Q5_5["rho"]) and ge(median_within, rc.Q5_5["within"])) else lab[1]


def within_group_rhos(df, group: str, a: str, b: str, min_n: int) -> list[tuple[str, int, float]]:
    out = []
    for g, d in df.groupby(group):
        if len(d) >= min_n:
            out.append((str(g), len(d), spearman(d[a], d[b])))
    return out


# ── Q6-1, M6-5 ───────────────────────────────────────────────────────────────────────────────────────────────────
def q6_1_outcome(band_pct: float) -> str:
    lab = rc.Q6_1["labels"]
    return lab[0] if le(abs(band_pct - rc.Q6_1["bps_band"]), rc.Q6_1["tol"]) else lab[1]


def m6_5_reading(ratio: float) -> str:
    lab = rc.M6_5["labels"]
    return lab[0] if ge(ratio, rc.M6_5["mark"]) else lab[1]


# ── Q3-1, Q3-2, Q3-3, T-3 (regency rules; scored when the latest March is known) ─────────────────────────────────
def top_by(values: dict[str, float], n: int) -> list[str]:
    """The n codes with the highest values, ties broken by BPS code ascending."""
    return [c for c, _ in sorted(values.items(), key=lambda kv: (-kv[1], kv[0]))][:n]


def q3_1_outcome(p0: dict[str, float], poor: dict[str, float], n_regencies: int = 514) -> dict:
    codes = set(p0) | set(poor)
    missing = sorted(c for c in codes if p0.get(c) is None or poor.get(c) is None)
    missing_n = len(missing) + max(0, n_regencies - len(codes))
    if missing_n > rc.Q3_1["max_missing"]:
        return {"status": UNDECIDABLE, "missing": missing_n}
    p0c = {c: v for c, v in p0.items() if v is not None and poor.get(c) is not None}
    poc = {c: v for c, v in poor.items() if v is not None and p0.get(c) is not None}
    top_rate = top_by(p0c, rc.Q3_1["top"])
    top_count = top_by(poc, rc.Q3_1["top"])
    both = sorted(set(top_rate) & set(top_count))
    poor_rate_list = sum(poc[c] for c in top_rate)
    poor_count_list = sum(poc[c] for c in top_count)
    factor = poor_count_list / poor_rate_list if poor_rate_list else float("inf")
    lab = rc.Q3_1["labels"]
    if len(both) > rc.Q3_1["overlap"]:
        status = lab[2]
    elif ge(factor, rc.Q3_1["factor"]):
        status = lab[0]
    else:
        status = lab[1]
    return {"status": status, "overlap": len(both), "both": both, "top_rate": top_rate, "top_count": top_count,
            "poor_in_rate_list": poor_rate_list, "poor_in_count_list": poor_count_list, "factor": factor,
            "missing": missing_n, "spearman_rate_count": spearman([p0c[c] for c in sorted(p0c)],
                                                                  [poc[c] for c in sorted(p0c)])}


def between_share(values: dict[str, float], province_of: dict[str, str]) -> float:
    """Between-province share of the variance of regency P0, each regency one unit."""
    codes = [c for c in values if values[c] is not None and c in province_of]
    y = np.array([values[c] for c in codes], "float64")
    g = np.array([province_of[c] for c in codes])
    grand = y.mean()
    sst = ((y - grand) ** 2).sum()
    ssb = sum(((y[g == p].mean() - grand) ** 2) * (g == p).sum() for p in np.unique(g))
    return float(ssb / sst)


def q3_2_outcome(shares: dict[int, float]) -> str:
    if len(shares) < rc.Q3_2["min_years"]:
        return UNDECIDABLE
    hi = [y for y, s in shares.items() if ge(s, rc.Q3_2["share"])]
    lab = rc.Q3_2["labels"]
    if len(hi) == len(shares):
        return lab[0]
    if hi:
        return lab[1]
    return lab[2]


def q3_3_outcome(gaps: list[float]) -> str:
    lab = rc.Q3_3["labels"]
    return lab[0] if all(le(abs(g), rc.Q3_3["tol"]) for g in gaps) else lab[1]


def quad_rmse(years, values) -> float:
    """M3-3's noise floor: the RMSE of a regency's rates around its own quadratic trend."""
    t = np.asarray(years, "float64")
    v = np.asarray(values, "float64")
    co = np.polyfit(t, v, 2)
    r = v - np.polyval(co, t)
    return float(np.sqrt((r ** 2).mean()))


def t3_label(earlier: float, later: float, noise: float) -> str:
    d = later - earlier
    floor = max(rc.T3["floor_pts"], rc.T3["rel"] * earlier, rc.T3["noise_mult"] * noise)
    if ge(abs(d), floor):
        return "rise" if d > 0 else "fall"
    return "about the same"


# ── Q7-1 ─────────────────────────────────────────────────────────────────────────────────────────────────────────
def q7_1_outcome(share_d1_4: float) -> str:
    lab = rc.Q7_1["labels"]
    return lab[0] if ge(share_d1_4, rc.Q7_1["mark"]) else lab[1]


# ── Q4-5 (integrity) ─────────────────────────────────────────────────────────────────────────────────────────────
def parse_id_number(text: str) -> tuple[Decimal, int] | None:
    """An Indonesian printed number: '.' groups thousands, ',' marks decimals ('1.128,06', '8,07', '669.235',
    '-2,94'). Returns (value, decimals printed)."""
    s = str(text).strip().replace("−", "-").replace("–", "-") if text is not None else ""
    s = s.replace(" ", "")
    if not re.fullmatch(r"-?\d{1,3}(\.\d{3})*(,\d+)?|-?\d+(,\d+)?", s):
        return None
    dec = len(s.split(",")[1]) if "," in s else 0
    try:
        return Decimal(s.replace(".", "").replace(",", ".")), dec
    except InvalidOperation:
        return None


def printed_match(api_value, printed: str) -> tuple[bool, str]:
    """The figure shown (the API value) against the BRS's printed value, at the printed decimals."""
    p = parse_id_number(printed)
    if p is None:
        return False, f"unreadable printed value {printed!r}"
    val, dec = p
    shown = rc.round_half_up(api_value, dec)
    return shown == val, f"API {api_value} at {dec} decimals = {shown}; printed {printed}"


# ── Q8 Part A ────────────────────────────────────────────────────────────────────────────────────────────────────
def skill(y, p) -> dict:
    """R2 = 1 - SSE/SST and r2 side by side, Spearman, RMSE and MAE in points."""
    y = np.asarray(y, "float64")
    p = np.asarray(p, "float64")
    m = np.isfinite(y) & np.isfinite(p)
    y, p = y[m], p[m]
    if len(y) < 3:
        return {"n": int(len(y)), "r2": float("nan"), "r2_corr": float("nan"), "pearson": float("nan"),
                "spearman": float("nan"), "rmse": float("nan"), "mae": float("nan"), "bias": float("nan")}
    sse = float(((y - p) ** 2).sum())
    sst = float(((y - y.mean()) ** 2).sum())
    r = float(np.corrcoef(y, p)[0, 1]) if len(y) > 2 else float("nan")
    return {"n": int(len(y)), "r2": 1.0 - sse / sst if sst > 0 else float("nan"), "r2_corr": r * r,
            "pearson": r, "spearman": spearman(y, p), "rmse": math.sqrt(sse / len(y)) if len(y) else float("nan"),
            "mae": float(np.abs(y - p).mean()) if len(y) else float("nan"), "bias": float((p - y).mean())}


def r2(y, p) -> float:
    y = np.asarray(y, "float64")
    p = np.asarray(p, "float64")
    sst = ((y - y.mean()) ** 2).sum()
    return float(1.0 - ((y - p) ** 2).sum() / sst) if sst > 0 else float("nan")


def within_province(y, p, prov, min_n: int = 5, min_n_median: int = 8) -> dict:
    """Within-province R2 (values demeaned by province) and within-province rho (each province's rho averaged with
    regency weights over provinces with at least 5 regencies; the median over provinces with at least 8 beside it)."""
    import pandas as pd
    d = pd.DataFrame({"y": np.asarray(y, "float64"), "p": np.asarray(p, "float64"), "g": np.asarray(prov)})
    d = d[np.isfinite(d["y"]) & np.isfinite(d["p"])]
    d["yc"] = d["y"] - d.groupby("g")["y"].transform("mean")
    d["pc"] = d["p"] - d.groupby("g")["p"].transform("mean")
    sst = float((d["yc"] ** 2).sum())
    r2w = 1.0 - float(((d["yc"] - d["pc"]) ** 2).sum()) / sst if sst > 0 else float("nan")
    rhos = [(len(g), spearman(g["y"], g["p"])) for _, g in d.groupby("g") if len(g) >= min_n]
    rhos = [(n, r) for n, r in rhos if np.isfinite(r)]
    wmean = sum(n * r for n, r in rhos) / sum(n for n, _ in rhos) if rhos else float("nan")
    med = [spearman(g["y"], g["p"]) for _, g in d.groupby("g") if len(g) >= min_n_median]
    med = [r for r in med if np.isfinite(r)]
    return {"within_r2": r2w, "within_rho": wmean, "provinces_rho": len(rhos),
            "median_rho": float(np.median(med)) if med else float("nan"), "provinces_median": len(med)}


def offset_share(y, p, prov) -> float:
    """Sum over provinces of n_p x (mean error in p)^2, divided by SSE."""
    import pandas as pd
    d = pd.DataFrame({"e": np.asarray(p, "float64") - np.asarray(y, "float64"), "g": np.asarray(prov)})
    d = d[np.isfinite(d["e"])]
    sse = float((d["e"] ** 2).sum())
    g = d.groupby("g")["e"].agg(["mean", "size"])
    return float((g["size"] * g["mean"] ** 2).sum() / sse) if sse > 0 else float("nan")


def recall_poorest(y, p, n: int = rc.Q8_S["recall_n"], codes=None) -> float:
    """Of the n regencies with the highest official P0, the share also among the n highest predictions. Ties at the
    n-th place are broken by BPS code, ascending, as in Q3-1 (Amendment 1, item 7); without codes, by position."""
    y = np.asarray(y, "float64")
    p = np.asarray(p, "float64")
    order = np.argsort(np.asarray(codes), kind="stable") if codes is not None else np.arange(len(y))
    rank_y = order[np.argsort(-y[order], kind="stable")]
    rank_p = order[np.argsort(-p[order], kind="stable")]
    return len(set(rank_y[:n]) & set(rank_p[:n])) / n


def province_bootstrap_delta(y, pa, pb, prov, n: int = rc.N_BOOT, seed: int = rc.SEED) -> dict:
    """Choice C: the 38 provinces resampled with replacement, each bringing all its regencies; out-of-fold
    predictions held fixed; R2(a) - R2(b) recomputed on each resample; 95% percentile interval."""
    y = np.asarray(y, "float64")
    pa = np.asarray(pa, "float64")
    pb = np.asarray(pb, "float64")
    prov = np.asarray(prov)
    groups = sorted(set(prov.tolist()))
    idx = {g: np.flatnonzero(prov == g) for g in groups}
    rng = np.random.default_rng(seed)
    draws = np.empty(n)
    for i in range(n):
        pick = rng.integers(0, len(groups), len(groups))
        rows = np.concatenate([idx[groups[k]] for k in pick])
        draws[i] = r2(y[rows], pa[rows]) - r2(y[rows], pb[rows])
    lo, hi = np.percentile(draws, [2.5, 97.5])
    return {"delta": r2(y, pa) - r2(y, pb), "ci95": [float(lo), float(hi)], "draws": n, "seed": seed,
            "unit": "province (all its regencies)"}


def regency_bootstrap_delta(y, pa, pb, n: int = rc.N_BOOT, seed: int = rc.SEED) -> dict:
    """The plan's regency bootstrap (regencies resampled one by one), reported beside choice C's interval."""
    y = np.asarray(y, "float64")
    pa = np.asarray(pa, "float64")
    pb = np.asarray(pb, "float64")
    rng = np.random.default_rng(seed)
    k = len(y)
    draws = np.empty(n)
    for i in range(n):
        rows = rng.integers(0, k, k)
        draws[i] = r2(y[rows], pa[rows]) - r2(y[rows], pb[rows])
    lo, hi = np.percentile(draws, [2.5, 97.5])
    return {"delta": r2(y, pa) - r2(y, pb), "ci95": [float(lo), float(hi)], "draws": n, "seed": seed,
            "unit": "regency"}


def q8_s1_outcome(r2v: float, rho: float, rmse: float, missing_share: float) -> str:
    if not le(missing_share, rc.Q8_S["max_missing_share"]):
        return UNDECIDABLE
    ok = ge(r2v, rc.Q8_S["r2"]) and ge(rho, rc.Q8_S["rho"]) and le(rmse, rc.Q8_S["rmse"])
    return "Usable" if ok else "Not usable"


def q8_delta_outcome(delta: float, ci_lo: float, yes: str, no: str) -> str:
    return yes if (ge(delta, rc.Q8_S["delta"]) and ci_lo > 0) else no


def q8_s4_outcome(rho: float) -> str:
    return "Orders well inside a province" if ge(rho, rc.Q8_S["within_rho"]) else "Not well enough"


def q8_s5_outcome(recall: float) -> str:
    return "Finds most of the poorest" if ge(recall, rc.Q8_S["recall"]) else "Misses many"


# ── Q8 Part B ────────────────────────────────────────────────────────────────────────────────────────────────────
def q8_g1_outcome(sites: list[dict]) -> tuple[str, int]:
    ok = [s for s in sites if s.get("houses", 0) >= rc.Q8_G["min_houses"] and s.get("located")
          and str(s.get("finished", "9999")) <= rc.Q8_G["finish_by"]]
    return ("Good enough" if len(ok) >= rc.Q8_G["min_sites"] else "Not public at the needed detail"), len(ok)


def site_z(delta_site: float, delta_controls) -> float:
    c = np.asarray(delta_controls, "float64")
    sd = c.std(ddof=1)
    return float((delta_site - c.mean()) / sd) if sd > 0 else float("nan")


def q8_g2_stat(site_deltas, control_deltas) -> float:
    """T = mean over sites of |z_i|."""
    zs = [site_z(d, c) for d, c in zip(site_deltas, control_deltas)]
    return float(np.nanmean(np.abs(zs)))


def q8_g2_placebo(control_deltas, n: int = rc.N_PLACEBO, seed: int = rc.SEED) -> np.ndarray:
    """In each draw, one control per site is pseudo-treated and scored against the site's other 99 controls."""
    rng = np.random.default_rng(seed)
    out = np.empty(n)
    for i in range(n):
        zs = []
        for c in control_deltas:
            c = np.asarray(c, "float64")
            k = int(rng.integers(0, len(c)))
            zs.append(site_z(c[k], np.delete(c, k)))
        out[i] = np.nanmean(np.abs(zs))
    return out


def q8_g2_outcome(t: float, draws, clear_ok: bool) -> str:
    if not clear_ok:
        return UNDECIDABLE
    return "Visible" if t > np.percentile(draws, 97.5) else "Not visible"


def q8_g3_outcome(treated_mean: float, draws) -> str:
    hi, lo = np.percentile(draws, 97.5), np.percentile(draws, 2.5)
    if treated_mean > hi:
        return "Moves"
    if treated_mean < lo:
        return "Moved less than controls"
    return "Does not move"


def q8_g4_outcome(did: float, draws, n_treated: int) -> str:
    if n_treated < rc.Q8_G["min_kec"]:
        return UNDECIDABLE
    lo, hi = np.percentile(draws, [2.5, 97.5])
    if lt(abs(did), rc.Q8_G["did_mark"]) or lo <= did <= hi:
        return "Not fooled"
    return "Fooled"


def q8_g5_outcome(g2: str, g3: str, score30: float | None) -> str:
    if g3 == "Moves":
        return "Fooled at scale" if ge(score30, rc.Q8_G["stress_mark"]) else "Not at scale"
    if g2 == "Visible":
        return "the model's inputs did not move"
    return UNDECIDABLE


def dequantise(v):
    """AlphaEarth int8 -> float: (v / 127.5)^2 x sign(v); -128 in any channel is no data (readme)."""
    v = np.asarray(v)
    f = (v.astype("float64") / 127.5) ** 2 * np.sign(v)
    return f


def unit(v, axis=-1):
    v = np.asarray(v, "float64")
    n = np.linalg.norm(v, axis=axis, keepdims=True)
    with np.errstate(invalid="ignore", divide="ignore"):
        return v / n
