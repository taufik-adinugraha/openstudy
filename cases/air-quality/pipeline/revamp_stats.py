"""The statistics the October 2026 checks use, written out so each step can be read against the spec
(spec/revamp-2026-10.md, checks A-1 and A-2, measure M-3).

- seasonal_kendall: the seasonal Kendall test (Hirsch, Slack and Smith 1982) with seasons as columns, missing
  values allowed; the variance of S corrected for correlation between seasons (Hirsch and Slack 1984: the
  tie-corrected variance of each season's S plus every covariance between seasons,
  sigma_gh = [K_gh + 4 sum_j R_jg R_jh - n(n+1)^2] / 3, with sgn(.) = 0 wherever a value is missing); the
  seasonal Sen slope (the median of all within-season slopes between years); its interval by Gilbert's (1987)
  order statistics with the corrected variance: C = z(1-a/2) sqrt(Var S), M1 = (N'-C)/2, M2 = (N'+C)/2, the
  limits the M1-th and (M2+1)-th of the N' ordered slopes, interpolated linearly between neighbours.
  pymannkendall's correlated_seasonal_test was checked and not used: it drops every year with a missing month,
  has no continuity correction, and gives no interval.
- thirds and risk_ratio: A-2's split of days into thirds by mixing depth (the lowest and highest thirds hold
  floor(n/3) days each, the middle the rest; days tied at a cut go to the middle third) and the ratio of the
  shares of bad days, with 0.5 added to every cell of the 2x2 table if any cell is zero.
- season_bootstrap: A-2's moving-block bootstrap: each year's dry season (1 May-30 September, 153 days) is cut
  into 7-day chunks (the last has 6 days); every chunk takes a block of 7 consecutive calendar days drawn with
  replacement from the same season (147 possible starts); a draw keeps the days of the rebuilt seasons that pass
  the day filter, recuts the thirds and recomputes the ratio.
- ispu and us_aqi: the day's mean on Indonesia's ISPU (PermenLHK P.14/2020, Annex I: I = (Ia-Ib)/(Xa-Xb) (X-Xb)
  + Ib, rounded) and on the US AQI (40 CFR 58 Appendix G as revised in 2024: the concentration truncated to one
  decimal, then the Table 2 breakpoints).
"""

from __future__ import annotations

import math

import numpy as np
from scipy.stats import norm


# ── seasonal Kendall ────────────────────────────────────────────────────
def _sgn_matrix(x: np.ndarray) -> np.ndarray:
    """sgn(x_j - x_i) for all i, j, with 0 where either value is missing."""
    d = np.sign(x[None, :] - x[:, None])          # [i, j] = sgn(x_j - x_i)
    d[~np.isfinite(d)] = 0.0
    return d


def _tie_var(v: np.ndarray) -> float:
    n = len(v)
    _, t = np.unique(v, return_counts=True)
    return float((n * (n - 1) * (2 * n + 5) - np.sum(t * (t - 1) * (2 * t + 5))) / 18.0)


def _rank_stat(x: np.ndarray, rank: float) -> float:
    """The value at 1-based `rank` of the sorted x, interpolated linearly between neighbours."""
    if rank < 1 or rank > len(x):
        return float("nan")
    lo = int(math.floor(rank))
    frac = rank - lo
    if frac == 0 or lo == len(x):
        return float(x[lo - 1])
    return float(x[lo - 1] + frac * (x[lo] - x[lo - 1]))


def seasonal_kendall(X: np.ndarray, years: np.ndarray, alpha: float = 0.05) -> dict:
    """X: (n_years, n_seasons), NaN where a season's value does not count; years: each row's year."""
    X = np.asarray(X, float)
    years = np.asarray(years, float)
    n, G = X.shape
    S_g, var_g, n_g, slopes = [], [], [], []
    sg = []
    for g in range(G):
        x = X[:, g]
        D = _sgn_matrix(x)
        sg.append(D)
        S_g.append(float(np.triu(D, 1).sum()))
        ok = np.isfinite(x)
        v, t = x[ok], years[ok]
        n_g.append(int(ok.sum()))
        var_g.append(_tie_var(v) if len(v) > 1 else 0.0)
        for i in range(len(v) - 1):
            slopes.extend(((v[i + 1:] - v[i]) / (t[i + 1:] - t[i])).tolist())
    S = float(sum(S_g))
    R = [(n + 1 + D.sum(axis=0)) / 2.0 for D in sg]        # R_jg = (n + 1 + sum_i sgn(x_jg - x_ig)) / 2
    iu = np.triu_indices(n, 1)
    cov_sum = 0.0
    for g in range(G):
        for h in range(G):
            if g == h:
                continue
            K = float(np.sum(sg[g][iu] * sg[h][iu]))
            cov_sum += (K + 4.0 * float(np.sum(R[g] * R[h])) - n * (n + 1) ** 2) / 3.0
    var_ind = float(sum(var_g))
    var_S = var_ind + cov_sum
    if var_S <= 0:
        z = float("nan")
    elif S > 0:
        z = (S - 1) / math.sqrt(var_S)
    elif S < 0:
        z = (S + 1) / math.sqrt(var_S)
    else:
        z = 0.0
    p = float(2 * (1 - norm.cdf(abs(z)))) if math.isfinite(z) else float("nan")
    s = np.sort(np.asarray(slopes, float))
    N = len(s)
    zc = float(norm.ppf(1 - alpha / 2))
    C = zc * math.sqrt(var_S) if var_S > 0 else float("nan")
    M1, M2 = (N - C) / 2.0, (N + C) / 2.0
    lo, hi = _rank_stat(s, M1), _rank_stat(s, M2 + 1)
    return {"S": S, "S_by_season": S_g, "n_by_season": n_g, "var_S_independent": var_ind,
            "covariance_sum": cov_sum, "var_S_corrected": var_S, "z": z, "p": p,
            "slope": float(np.median(s)) if N else float("nan"), "n_slopes": N,
            "ci": [lo, hi], "ci_ranks": [M1, M2 + 1], "C_alpha": C}


# ── A-2 ─────────────────────────────────────────────────────────────────
def thirds(depth: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Masks of the lowest and highest thirds by depth (ties at a cut go to the middle third)."""
    depth = np.asarray(depth, float)
    n = len(depth)
    k = n // 3
    if k == 0:
        z = np.zeros(n, bool)
        return z, z.copy()
    s = np.sort(depth)
    return depth < s[k], depth > s[n - k - 1]


def risk_ratio(bad: np.ndarray, low: np.ndarray, high: np.ndarray) -> dict:
    a, nl = int(bad[low].sum()), int(low.sum())
    c, nh = int(bad[high].sum()), int(high.sum())
    cells = [a, nl - a, c, nh - c]
    add = 0.5 if min(cells) == 0 else 0.0
    pl = (a + add) / (nl + 2 * add) if nl + 2 * add > 0 else float("nan")
    ph = (c + add) / (nh + 2 * add) if nh + 2 * add > 0 else float("nan")
    r = pl / ph if ph > 0 else float("nan")
    return {"R": r, "p_low": pl, "p_high": ph, "bad_low": a, "n_low": nl, "bad_high": c, "n_high": nh,
            "half_added": add > 0}


def a2_ratio(depth: np.ndarray, pm: np.ndarray, threshold: float) -> dict:
    low, high = thirds(depth)
    out = risk_ratio(pm > threshold, low, high)
    s = np.sort(depth)
    k = len(depth) // 3
    out["cuts_m"] = [float(s[k]), float(s[len(depth) - k - 1])] if k else [None, None]
    out["n_days"], out["n_bad"] = int(len(depth)), int((pm > threshold).sum())
    return out


SEASON_DAYS = 153            # 1 May - 30 September
BLOCK = 7


def season_bootstrap(seasons: list[dict], threshold: float, draws: int, seed: int) -> np.ndarray:
    """seasons: one dict per year with arrays over the 153 season days: depth, pm, use (the day passes the
    filter). Returns the ratio R of every draw."""
    rng = np.random.default_rng(seed)
    n_chunks = math.ceil(SEASON_DAYS / BLOCK)
    starts = rng.integers(0, SEASON_DAYS - BLOCK + 1, size=(draws, len(seasons), n_chunks))
    pos = np.concatenate([np.arange(BLOCK)] * n_chunks)[:SEASON_DAYS]            # day position inside a chunk
    chunk = np.repeat(np.arange(n_chunks), BLOCK)[:SEASON_DAYS]
    out = np.empty(draws)
    for b in range(draws):
        dep, pm = [], []
        for y, s in enumerate(seasons):
            idx = starts[b, y, chunk] + pos                                        # source day of each new day
            keep = s["use"][idx]
            dep.append(s["depth"][idx][keep])
            pm.append(s["pm"][idx][keep])
        d, p = np.concatenate(dep), np.concatenate(pm)
        low, high = thirds(d)
        out[b] = risk_ratio(p > threshold, low, high)["R"]
    return out


# ── M-3: the two scales ─────────────────────────────────────────────────
ISPU_PM25 = [(0.0, 0), (15.5, 50), (55.4, 100), (150.4, 200), (250.4, 300), (500.0, 500)]
ISPU_CATS = [(50, "Baik"), (100, "Sedang"), (200, "Tidak Sehat"), (300, "Sangat Tidak Sehat"),
             (10 ** 9, "Berbahaya")]
US_PM25 = [(0.0, 9.0, 0, 50, "Good"), (9.1, 35.4, 51, 100, "Moderate"),
           (35.5, 55.4, 101, 150, "Unhealthy for Sensitive Groups"), (55.5, 125.4, 151, 200, "Unhealthy"),
           (125.5, 225.4, 201, 300, "Very Unhealthy"), (225.5, 325.4, 301, 500, "Hazardous")]
US_ORDER = [r[4] for r in US_PM25]


def ispu(x: float) -> tuple[int, str]:
    """ISPU for a 24-hour PM2.5 mean: linear between the Annex I breakpoints, rounded to an integer."""
    for (xb, ib), (xa, ia) in zip(ISPU_PM25[:-1], ISPU_PM25[1:]):
        if x <= xa:
            i = (ia - ib) / (xa - xb) * (x - xb) + ib
            break
    else:
        (xb, ib), (xa, ia) = ISPU_PM25[-2], ISPU_PM25[-1]
        i = (ia - ib) / (xa - xb) * (x - xb) + ib
    i = int(math.floor(i + 0.5))
    cat = next(name for top, name in ISPU_CATS if i <= top)
    return i, cat


def us_aqi(x: float) -> tuple[int, str]:
    """US AQI (2024 breakpoints) for a 24-hour PM2.5 mean, truncated to one decimal first."""
    c = math.floor(x * 10 + 1e-9) / 10.0
    for lo, hi, ilo, ihi, name in US_PM25:
        if c <= hi or name == "Hazardous":
            if c < lo:                      # cannot happen after truncation; kept for safety
                continue
            i = (ihi - ilo) / (hi - lo) * (c - lo) + ilo
            return int(math.floor(i + 0.5)), name
    raise ValueError(x)
