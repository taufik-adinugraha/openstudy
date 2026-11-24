"""Pure functions behind checks.py: the pre-registered outcome rules (config.GATES), the check-level aggregation (AGG),
windows and gap years, comparison cells (CMP_DEG), the two-geometry vertical, the plain rate-change detector of G-S9
and its synthetic set, and the moving-block bootstrap. numpy only, so checks_selftest.py can test them on made-up
data before any real input is read. Written 2026-11-24, before any check was computed.
"""

from __future__ import annotations

import datetime as dt
import math

import numpy as np

AGREES, DISAGREES, INCONCLUSIVE, NOT_TESTABLE, PENDING = "agrees", "disagrees", "inconclusive", "not_testable", "pending"
TESTABLE = (AGREES, DISAGREES, INCONCLUSIVE)
OUTCOME_STATUS = {"agrees": "pass", "disagrees": "fail", "inconclusive": "disclosed", "not_testable": "disclosed",
                  "pending": "pending"}            # = config.OUTCOME_STATUS (checked in checks.py)


# ── time ────────────────────────────────────────────────────────────────────────────────────────────
def d8(s: str) -> dt.date:
    s = s.replace("-", "")
    return dt.date(int(s[:4]), int(s[4:6]), int(s[6:8]))


def decyear(d: dt.date) -> float:
    """The velocity step's time axis (velocity.decyear): mid-day decimal year."""
    y0 = dt.date(d.year, 1, 1)
    return d.year + ((d - y0).days + 0.5) / (dt.date(d.year + 1, 1, 1) - y0).days


def date_of(y: float) -> dt.date:
    """Inverse of decyear, to the day."""
    yr = int(math.floor(y))
    y0 = dt.date(yr, 1, 1)
    n = (dt.date(yr + 1, 1, 1) - y0).days
    return y0 + dt.timedelta(days=int(math.floor((y - yr) * n)))


def calendar_years(start: dt.date, end: dt.date) -> float:
    """Length of the window start..end (both days included) in calendar years: 2022-01-01..2023-12-31 is 2.0."""
    def frac(d: dt.date) -> float:
        y0 = dt.date(d.year, 1, 1)
        return d.year + (d - y0).days / (dt.date(d.year + 1, 1, 1) - y0).days
    return frac(end + dt.timedelta(days=1)) - frac(start)


def tier(length_years: float):
    """config 'velocity': >= 3 years c + v t + annual + semi-annual, >= 40 dates; 2-3 years c + v t + annual, >= 30;
    1-2 years c + v t + annual, >= 20. Returns (name, min_dates, semi) or None under 1 year."""
    if length_years >= 3 - 1e-9:
        return "3y", 40, True
    if length_years >= 2 - 1e-9:
        return "2y", 30, False
    if length_years >= 1 - 1e-9:
        return "1y", 20, False
    return None


def whole_years(start: dt.date, end: dt.date) -> list[int]:
    return [y for y in range(start.year, end.year + 1) if dt.date(y, 1, 1) >= start and dt.date(y, 12, 31) <= end]


def longest_run(years: list[int], exclude) -> list[int]:
    """The longest run of consecutive years from `years` containing none of `exclude` (the earliest on a tie)."""
    best, cur = [], []
    for y in sorted(years):
        if y in exclude or (cur and y != cur[-1] + 1):
            cur = [] if y in exclude else [y]
        else:
            cur = cur + [y]
        if len(cur) > len(best):
            best = list(cur)
    return best


def stretch_without(start: dt.date, end: dt.date, gap_years) -> tuple[dt.date, dt.date] | None:
    """The longest stretch of start..end that meets no gap year (a gap year is its whole calendar year)."""
    pieces, a = [], start
    for y in sorted(gap_years):
        g0, g1 = dt.date(y, 1, 1), dt.date(y, 12, 31)
        if g1 < a or g0 > end:
            continue
        if g0 > a:
            pieces.append((a, g0 - dt.timedelta(days=1)))
        a = g1 + dt.timedelta(days=1)
    if a <= end:
        pieces.append((a, end))
    if not pieces:
        return None
    return max(pieces, key=lambda p: ((p[1] - p[0]).days, -p[0].toordinal()))


def monthly_candidates(first: dt.date, last: dt.date, years: float = 2.0) -> list[dt.date]:
    """G-S9: break dates searched over monthly dates (the 1st of each month) >= `years` from either end."""
    out = []
    y, m = first.year, first.month
    while True:
        d = dt.date(y, m, 1)
        if d > last:
            break
        if decyear(d) - decyear(first) >= years - 1e-9 and decyear(last) - decyear(d) >= years - 1e-9:
            out.append(d)
        y, m = (y + 1, 1) if m == 12 else (y, m + 1)
    return out


# ── statistics ──────────────────────────────────────────────────────────────────────────────────────
def mad(a, b) -> float:
    return float(np.median(np.abs(np.asarray(a, float) - np.asarray(b, float))))


def pearson(a, b) -> float:
    a, b = np.asarray(a, float), np.asarray(b, float)
    if a.size < 3 or a.std() == 0 or b.std() == 0:
        return float("nan")
    return float(np.corrcoef(a, b)[0, 1])


def pct(a, q) -> float:
    return float(np.percentile(np.asarray(a, float), q))


def spread(a) -> float:
    """range as G-S4 defines it: p90 - p10."""
    return pct(a, 90) - pct(a, 10)


# ── outcome rules, as config.GATES writes them ──────────────────────────────────────────────────────
def rule_gs1(share: float, th: dict) -> str:
    if share >= th["agree_share"]:
        return AGREES
    if share < th["disagree_share"]:
        return DISAGREES
    return INCONCLUSIVE


def rule_gs2(max_d: float, th: dict) -> str:
    if max_d <= th["agree_mm"]:
        return AGREES
    if max_d > th["disagree_mm"]:
        return DISAGREES
    return INCONCLUSIVE


def rule_gs3_pair(d: float, th: dict) -> str:
    if abs(d) <= th["agree_los_mm"]:
        return AGREES
    if abs(d) > th["disagree_los_mm"]:
        return DISAGREES
    return INCONCLUSIVE


def rule_gs3_site(outcomes: list[str]) -> str:
    """'agrees if at least two thirds of its station-track comparisons agree and none disagrees; disagrees if more than
    one third disagree; else inconclusive'. Two thirds and one third are taken as exact fractions (the threshold's
    0.667 and 0.334 are their rounded values)."""
    n = len(outcomes)
    na, nd = outcomes.count(AGREES), outcomes.count(DISAGREES)
    if 3 * nd > n:
        return DISAGREES
    if 3 * na >= 2 * n and nd == 0:
        return AGREES
    return INCONCLUSIVE


def rule_gs4a(m: float, r: float, rng: float, th: dict) -> str:
    if m > th["disagree_mad_mm"] or (rng >= th["min_range_mm"] and r < th["disagree_r"]):
        return DISAGREES
    if m <= th["agree_mad_mm"] and (r >= th["agree_r"] or rng < th["min_range_mm"]):
        return AGREES
    return INCONCLUSIVE


def rule_gs4b(m_w: float, m_b: float, th: dict) -> str:
    if m_w > th["disagree_mad_mm"] or m_w - m_b > th["worsen_disagree_mm"]:
        return DISAGREES
    if m_w <= th["agree_mad_mm"] and m_w - m_b <= th["worsen_agree_mm"]:
        return AGREES
    return INCONCLUSIVE


def rule_gs5(m: float, r: float, rng: float, th: dict) -> str:
    if m > th["disagree_mad_mm"] or (rng >= th["min_range_mm"] and r < th["disagree_r"]):
        return DISAGREES
    if m <= th["agree_mad_mm"] and (r >= th["agree_r"] or rng < th["min_range_mm"]):
        return AGREES
    return INCONCLUSIVE


def rule_gs6(r: float, dp10: float, dep_spread: float, rms: float, th: dict) -> tuple[str, str]:
    """Returns (outcome, statistic used): r, or the RMS difference where the deposit's p90 - p10 is under 10 mm/yr."""
    if dep_spread < th["min_range_mm"]:
        if rms > th["disagree_rms_mm"] or dp10 > th["disagree_p10_mm"]:
            return DISAGREES, "rms"
        if rms <= th["agree_rms_mm"] and dp10 <= th["agree_p10_mm"]:
            return AGREES, "rms"
        return INCONCLUSIVE, "rms"
    if r < th["disagree_r"] or dp10 > th["disagree_p10_mm"]:
        return DISAGREES, "r"
    if r >= th["agree_r"] and dp10 <= th["agree_p10_mm"]:
        return AGREES, "r"
    return INCONCLUSIVE, "r"


def rule_gs9a(recall: float, fa: float, th: dict) -> str:
    if recall < th["disagree_recall"] or fa > th["disagree_fa"]:
        return DISAGREES
    if recall >= th["agree_recall"] and fa <= th["agree_fa_max"]:
        return AGREES
    return INCONCLUSIVE


def rule_gs9c(ratio: float, th: dict) -> str:
    if ratio > th["disagree_cluster_ratio"]:
        return DISAGREES
    if ratio <= th["agree_cluster_ratio"]:
        return AGREES
    return INCONCLUSIVE


def rule_gs9d(kind: str, dv: float, lo: float, hi: float, th: dict) -> str:
    """kind 'accelerating' (Kota Semarang, Kota Pekalongan) or 'steady' (linear or slowing per Ohenhen)."""
    excludes0 = lo > 0 or hi < 0
    if kind == "accelerating":
        if dv <= th["accel_agree_dv_mm"] and excludes0:
            return AGREES
        if dv >= th["accel_disagree_dv_mm"] and excludes0:
            return DISAGREES
        return INCONCLUSIVE
    if dv <= th["steady_disagree_dv_mm"] and excludes0:
        return DISAGREES
    if dv >= th["steady_agree_dv_mm"]:
        return AGREES
    return INCONCLUSIVE


def every_testable(outcomes: list[str]) -> str:
    """G-S4's site rule and G-S5's check rule: agrees if every testable clause agrees, disagrees if any disagrees,
    else inconclusive; with no testable clause, pending if any clause waits for data, else not testable."""
    t = [o for o in outcomes if o in TESTABLE]
    if not t:
        return PENDING if PENDING in outcomes else NOT_TESTABLE
    if DISAGREES in t:
        return DISAGREES
    if all(o == AGREES for o in t):
        return AGREES
    return INCONCLUSIVE


def every_listed(outcomes: list[str]) -> str:
    """G-S9 (d) as written: 'agrees if every district agrees; disagrees if any disagrees' (else inconclusive). A
    district that is not testable keeps (d) from agreeing. With no testable district at all, (d) is not testable."""
    if DISAGREES in outcomes:
        return DISAGREES
    if outcomes and all(o == AGREES for o in outcomes):
        return AGREES
    if not any(o in TESTABLE for o in outcomes):
        return NOT_TESTABLE
    return INCONCLUSIVE


def gs9_check(a: str, c: str, d: str) -> str:
    """'The check agrees if (a), (c) and (d) all agree; disagrees if any of them disagrees; else inconclusive.'"""
    if DISAGREES in (a, c, d):
        return DISAGREES
    if a == c == d == AGREES:
        return AGREES
    return INCONCLUSIVE


def agg(phase1: dict[str, str]) -> dict:
    """config AGG: 'n = phase-1 sites testable for the check. Agrees if at least n - 1 sites agree and none
    disagrees; disagrees if 2 or more disagree; else inconclusive; not testable if n < 3 (pending if the missing
    sites only wait for data).' Reading applied (owner, 2026-11-24): with n < 3 the check is pending when the phase-1
    sites that wait only for data (outcome 'pending': not processed) could bring n to 3 or more, else not testable."""
    testable = sorted(s for s, o in phase1.items() if o in TESTABLE)
    waiting = sorted(s for s, o in phase1.items() if o == PENDING)
    n = len(testable)
    na = sum(phase1[s] == AGREES for s in testable)
    nd = sum(phase1[s] == DISAGREES for s in testable)
    if n < 3:
        out = PENDING if n + len(waiting) >= 3 else NOT_TESTABLE
    elif nd >= 2:
        out = DISAGREES
    elif na >= n - 1 and nd == 0:
        out = AGREES
    else:
        out = INCONCLUSIVE
    return {"outcome": out, "status": OUTCOME_STATUS[out], "n": n, "sites_testable": testable,
            "agree": na, "disagree": nd, "inconclusive": n - na - nd, "sites_waiting_for_data": waiting,
            "sites_not_testable": sorted(s for s, o in phase1.items() if o == NOT_TESTABLE)}


# ── comparison cells (CMP_DEG) ──────────────────────────────────────────────────────────────────────
def cmp_layout(w: float, n: float, nx: int, ny: int, g: float, c: float) -> dict:
    """Padding that aligns an analysis grid (west edge w, north edge n, cells g) with the global c lattice."""
    k = int(round(c / g))
    cx0 = math.floor(w / c + 1e-9)
    cy_top = math.ceil(n / c - 1e-9) - 1
    pad_l = int(round((w - cx0 * c) / g))
    pad_t = int(round(((cy_top + 1) * c - n) / g))
    NX = math.ceil((nx + pad_l) / k)
    NY = math.ceil((ny + pad_t) / k)
    return {"k": k, "cx0": cx0, "cy_top": cy_top, "pad_l": pad_l, "pad_t": pad_t, "NX": NX, "NY": NY,
            "lon": (cx0 + np.arange(NX) + 0.5) * c, "lat": (cy_top - np.arange(NY) + 0.5) * c}


def _blocks(a: np.ndarray, lay: dict, fill) -> np.ndarray:
    k = lay["k"]
    ny, nx = a.shape
    out = np.full((lay["NY"] * k, lay["NX"] * k), fill, dtype=a.dtype)
    out[lay["pad_t"]:lay["pad_t"] + ny, lay["pad_l"]:lay["pad_l"] + nx] = a
    return out.reshape(lay["NY"], k, lay["NX"], k).transpose(0, 2, 1, 3).reshape(lay["NY"], lay["NX"], k * k)


def cmp_aggregate(values: np.ndarray, members: np.ndarray, lay: dict, min_valid: float) -> tuple[np.ndarray, np.ndarray]:
    """config CMP_DEG: a comparison cell is the median of its valid analysis cells if >= CMP_MIN_VALID of its
    analysis cells are valid. values: analysis grid with NaN where not valid; members: the site's cells (land, in the
    box). Returns (value, n_valid) on the comparison grid."""
    v = np.where(members & np.isfinite(values), values, np.nan).astype(np.float64)
    b = _blocks(v, lay, np.nan)
    nv = np.isfinite(b).sum(axis=2)
    with np.errstate(all="ignore"):
        import warnings
        with warnings.catch_warnings():
            warnings.simplefilter("ignore", RuntimeWarning)
            med = np.nanmedian(b, axis=2)
    need = min_valid * lay["k"] * lay["k"]
    return np.where(nv >= need - 1e-9, med, np.nan), nv


def cmp_mean(values: np.ndarray, lay: dict) -> np.ndarray:
    """Mean over the comparison cell's analysis cells (NaN if any is missing: a cell cut by the clip's edge)."""
    b = _blocks(values.astype(np.float64), lay, np.nan)
    return b.mean(axis=2)


def cmp_index(lon, lat, lay: dict, c: float):
    """Comparison-grid (row, col) of points; -1 outside."""
    cx = np.floor(np.asarray(lon) / c + 1e-9).astype(np.int64)
    cy = np.floor(np.asarray(lat) / c + 1e-9).astype(np.int64)
    j = cx - lay["cx0"]
    i = lay["cy_top"] - cy
    ok = (i >= 0) & (i < lay["NY"]) & (j >= 0) & (j < lay["NX"])
    return np.where(ok, i, -1), np.where(ok, j, -1)


# ── the two-geometry vertical (config 'vertical' and 'gap years'; decompose.py) ──────────────────────
def decompose(la, ld, ea, ua, ed, ud, gap_a: bool, gap_d: bool, dates_a: int, dates_d: int) -> dict:
    va, vd = np.isfinite(la), np.isfinite(ld)
    vert = np.full(la.shape, np.nan)
    east = np.full(la.shape, np.nan)
    src = np.zeros(la.shape, np.uint8)
    if not gap_a and not gap_d:
        two = va & vd
        det = ea * ud - ed * ua
        with np.errstate(invalid="ignore", divide="ignore"):
            vert[two] = ((ea * ld - ed * la) / det)[two]
            east[two] = ((ud * la - ua * ld) / det)[two]
        src[two] = 1
        use_a, use_d = va & ~vd, vd & ~va
    elif gap_a and gap_d:
        use_a = va if dates_a >= dates_d else np.zeros_like(va)
        use_d = vd if dates_d > dates_a else np.zeros_like(vd)
    else:
        use_a = va if not gap_a else np.zeros_like(va)
        use_d = vd if not gap_d else np.zeros_like(vd)
    with np.errstate(invalid="ignore", divide="ignore"):
        m = use_a & (src == 0)
        vert[m] = (la / ua)[m]
        src[m] = 2
        m = use_d & (src == 0)
        vert[m] = (ld / ud)[m]
        src[m] = 3
    return {"vert": vert, "east": east, "source": src, "network_break": bool(gap_a and gap_d)}


# ── G-S9's plain detector ───────────────────────────────────────────────────────────────────────────
def detector_basis(t: np.ndarray, cand_t: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """One segment: c + v t + annual (cos, sin 2 pi t). Two segments: the same plus dv max(0, t - tb) (a continuous
    change of rate at tb). Returns Q1 (orthonormal basis of the one-segment model) and Qh (each candidate's hinge,
    made orthogonal to Q1 and unit length), so RSS2(tb) = RSS1 - (Qh[:, k] . y)^2 exactly."""
    G1 = np.column_stack([np.ones_like(t), t - t[0], np.cos(2 * np.pi * t), np.sin(2 * np.pi * t)])
    Q1, _ = np.linalg.qr(G1)
    H = np.maximum(0.0, t[:, None] - cand_t[None, :])
    R = H - Q1 @ (Q1.T @ H)
    return Q1, R / np.linalg.norm(R, axis=0)


def detector_F(Y: np.ndarray, Q1: np.ndarray, Qh: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """F ratio of two segments against one (1 and n - 5 degrees of freedom), maximised over the candidate breaks.
    Y: dates x cells, complete series. Returns (F, index of the best break)."""
    n = Y.shape[0]
    a = Q1.T @ Y
    rss1 = np.einsum("ij,ij->j", Y, Y) - np.einsum("ij,ij->j", a, a)
    z2 = (Qh.T @ Y) ** 2
    k = np.argmax(z2, axis=0)
    zb = z2[k, np.arange(Y.shape[1])]
    with np.errstate(invalid="ignore", divide="ignore"):
        F = zb / ((rss1 - zb) / (n - 5))
    return F, k


def one_segment_residual(Y: np.ndarray, t: np.ndarray) -> np.ndarray:
    """'noise = each series minus its own linear + annual fit'."""
    G1 = np.column_stack([np.ones_like(t), t - t[0], np.cos(2 * np.pi * t), np.sin(2 * np.pi * t)])
    beta, *_ = np.linalg.lstsq(G1, Y, rcond=None)
    return Y - G1 @ beta


def synthetic(noise: np.ndarray, t: np.ndarray, tb_choices: np.ndarray, rng: np.random.Generator,
              dvs=(-20, -10, -5, 5, 10, 20), v0_range=(-30.0, 0.0)) -> dict:
    """G-S9's synthetic set on one frame: half the cells get v0 t + dv max(0, t - tb), half v0 t only. dv in equal
    shares, v0 uniform in v0_range, tb uniform over tb_choices (the frame's dates >= 2 years from either end)."""
    P = noise.shape[1]
    pos = np.zeros(P, bool)
    pos[rng.permutation(P)[:P // 2]] = True
    npos = int(pos.sum())
    dv = np.zeros(P)
    dv[pos] = rng.permutation(np.tile(np.asarray(dvs, float), math.ceil(npos / len(dvs)))[:npos])
    v0 = rng.uniform(v0_range[0], v0_range[1], P)
    tb = np.full(P, np.nan)
    tb[pos] = rng.choice(tb_choices, npos)
    sig = v0[None, :] * (t - t[0])[:, None]
    hinge = np.maximum(0.0, t[:, None] - np.where(pos, tb, np.inf)[None, :])
    return {"Y": noise + sig + dv[None, :] * hinge, "positive": pos, "dv": dv, "v0": v0, "tb": tb}


# ── G-S9 (d): quadratic fit and moving-block bootstrap ──────────────────────────────────────────────
def quad_design(t: np.ndarray) -> np.ndarray:
    tm = t - t.mean()
    return np.column_stack([np.ones_like(t), tm, 0.5 * tm ** 2, np.cos(2 * np.pi * t), np.sin(2 * np.pi * t),
                            np.cos(4 * np.pi * t), np.sin(4 * np.pi * t)])


def quad_fit(t: np.ndarray, s: np.ndarray) -> dict:
    """c + v t + (a/2) t^2 + annual + semi-annual; a is the change of rate per year."""
    G = quad_design(t)
    beta, *_ = np.linalg.lstsq(G, s, rcond=None)
    fit = G @ beta
    return {"a": float(beta[2]), "v_mid": float(beta[1]), "fitted": fit, "resid": s - fit}


def block_bootstrap_a(t: np.ndarray, fitted: np.ndarray, resid: np.ndarray, rng: np.random.Generator,
                      block: int = 5, draws: int = 2000) -> np.ndarray:
    """Moving-block bootstrap of the residuals (blocks of `block` consecutive dates), refitted each draw: a*."""
    n = resid.size
    G = quad_design(t)
    pinv = np.linalg.pinv(G)
    nb = math.ceil(n / block)
    out = np.empty(draws)
    for i in range(draws):
        starts = rng.integers(0, n - block + 1, nb)
        idx = (starts[:, None] + np.arange(block)[None, :]).ravel()[:n]
        out[i] = (pinv @ (fitted + resid[idx]))[2]
    return out
