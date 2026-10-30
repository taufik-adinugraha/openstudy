"""Fire counts, quiet years, quiet-year medians, smoke excess, smoke-driven days, person-days and the no-fire-year
floor (spec "Fire counts and quiet years", "Regency smoke, smoke excess and person-days").

Everything here is arithmetic on tables the VM made (data/derived/); nothing is read from disk here. A daily table
is a Daily: sorted dates x units (regencies, provinces, cells or sites), NaN where missing.
"""
from __future__ import annotations

import warnings
from dataclasses import dataclass, field
from datetime import date, timedelta

import numpy as np

import hh_common as c


@dataclass
class Daily:
    dates: list
    units: list
    values: np.ndarray
    _ix: dict = field(init=False, repr=False)

    def __post_init__(self):
        self.values = np.asarray(self.values, dtype=float)
        assert self.values.shape == (len(self.dates), len(self.units)), self.values.shape
        assert list(self.dates) == sorted(set(self.dates)), "dates must be sorted and unique"
        self._ix = {d: i for i, d in enumerate(self.dates)}

    def row(self, d):
        return self._ix.get(d)

    def get(self, ds) -> np.ndarray:
        """Rows for the given dates; NaN rows where a date is absent."""
        out = np.full((len(ds), len(self.units)), np.nan)
        for i, d in enumerate(ds):
            j = self._ix.get(d)
            if j is not None:
                out[i] = self.values[j]
        return out

    def sub(self, ds) -> "Daily":
        ds = sorted(set(ds))
        return Daily(ds, list(self.units), self.get(ds))

    def col(self, unit) -> np.ndarray:
        return self.values[:, self.units.index(unit)]

    def scaled(self, k: float) -> "Daily":
        return Daily(list(self.dates), list(self.units), self.values * k)

    def years(self) -> list[int]:
        return sorted({d.year for d in self.dates})


def coverage(f: Daily, year: int, units=None) -> float:
    """Share of the year's window days that the product has (a day counts when any of its units has a value)."""
    m = f.get(c.window_days(year))
    if units is not None:
        m = m[:, [f.units.index(u) for u in units]]
    return float(np.mean(np.any(np.isfinite(m), axis=1)))


# ════════════════════════════════════════════════════════════════════════════════════════════════════════════
# Fire counts and quiet years
# ════════════════════════════════════════════════════════════════════════════════════════════════════════════
def clean_fire_rows(rows: list[dict], box=c.BOX) -> list[dict]:
    """The fire case's cleaning: inside the box, 1 July-31 October, confidence >= 30, types 1-3 dropped where the
    field exists. rows carry latitude, longitude, acq_date (YYYY-MM-DD), confidence and maybe type."""
    out = []
    for r in rows:
        try:
            lat, lon = float(r["latitude"]), float(r["longitude"])
            d = date.fromisoformat(str(r["acq_date"])[:10])
            conf = float(r["confidence"])
        except (KeyError, ValueError, TypeError):
            continue
        if not (box["lat0"] <= lat <= box["lat1"] and box["lon0"] <= lon <= box["lon1"]):
            continue
        if not c.in_window(d) or conf < c.FIRE_MIN_CONFIDENCE:
            continue
        t = r.get("type")
        if t not in (None, "") and int(float(t)) in c.FIRE_DROP_TYPES:
            continue
        out.append({**r, "_lat": lat, "_lon": lon, "_date": d})
    return out


def yearly_counts(rows_by_year: dict[int, list[dict]]) -> dict[int, int]:
    return {y: len(clean_fire_rows(rows)) for y, rows in rows_by_year.items()}


def covers_window(product: str, year: int, coverage_table: dict) -> bool:
    """A product covers a year when its documented time coverage (recorded at the timing run) holds the year's
    whole pull span, 29 June to 31 October."""
    a, b = coverage_table[product]
    return a <= date(year, *c.PULL_FROM_MD) and (b is None or b >= c.window(year)[1])


def quiet_years(counts: dict[int, int], product_years: list[int]) -> dict:
    """Up to the five years with the fewest detections among the years the product covers in 2003-2025, leaving
    out 2020 and the comparison seasons, keeping only years below the 2003-2025 median count; >= 3 needed."""
    allc = [counts[y] for y in c.FIRE_YEARS]
    med = float(np.median(allc))
    cand = sorted((counts[y], y) for y in product_years
                  if y in c.FIRE_YEARS and y not in c.QUIET_EXCLUDED and counts[y] < med)
    chosen = sorted(y for _, y in cand[:c.QUIET_MAX])
    ties = [y for n, y in cand[c.QUIET_MAX:] if cand[:c.QUIET_MAX] and n == cand[c.QUIET_MAX - 1][0]]
    return {"years": chosen, "has_excess": len(chosen) >= c.QUIET_MIN, "median_2003_2025": med,
            "candidates": [y for _, y in cand], "ties_beyond_fifth": ties}


# ════════════════════════════════════════════════════════════════════════════════════════════════════════════
# Quiet-year medians and the smoke excess
# ════════════════════════════════════════════════════════════════════════════════════════════════════════════
def quiet_median(f: Daily, quiet: list[int], targets: list[date], leave_out: int | None = None,
                 half: int = c.MEDIAN_HALF_SPAN) -> tuple[np.ndarray, np.ndarray]:
    """Med[t, u]: the median of f over the quiet years' window days within +-half of t's calendar day. A target in
    one of the quiet years leaves that year out (as does leave_out). Returns (medians, days used per target)."""
    out = np.full((len(targets), len(f.units)), np.nan)
    used = np.zeros(len(targets), dtype=int)
    for i, t in enumerate(targets):
        rows = []
        for q in quiet:
            if q == t.year or q == leave_out:
                continue
            try:
                centre = date(q, t.month, t.day)
            except ValueError:
                continue
            for k in range(-half, half + 1):
                d = centre + timedelta(k)
                if d.year == q and c.in_window(d):
                    j = f.row(d)
                    if j is not None:
                        rows.append(j)
        used[i] = len(rows)
        if rows:
            with warnings.catch_warnings():
                warnings.simplefilter("ignore", RuntimeWarning)
                out[i] = np.nanmedian(f.values[rows], axis=0)
    return out, used


def excess(f: Daily, quiet: list[int], year: int, leave_out: int | None = None, k: float = 1.0,
           days: list[date] | None = None) -> dict:
    """e = x - Med over the year's pull days (29 June-31 October), with k multiplying x in every year (so the
    medians scale with it and e becomes k*e). Returns x, med, e (arrays over days x units) and days used."""
    ds = days or c.pull_days(year)
    x = f.get(ds) * k
    med, used = quiet_median(f, quiet, ds, leave_out=leave_out)
    med = med * k
    return {"days": ds, "units": list(f.units), "x": x, "med": med, "e": x - med, "used": used}


def smoke_driven(x: np.ndarray, med: np.ndarray, t: float) -> np.ndarray:
    """x > T and Med <= T (NaN on either side is not a smoke-driven day)."""
    with np.errstate(invalid="ignore"):
        return np.isfinite(x) & np.isfinite(med) & (x > t) & (med <= t)


def plain_above(x: np.ndarray, t: float) -> np.ndarray:
    with np.errstate(invalid="ignore"):
        return np.isfinite(x) & (x > t)


def window_mask(days: list[date], year: int) -> np.ndarray:
    return np.array([c.in_window(d) and d.year == year for d in days])


def person_days(flags: np.ndarray, pop: np.ndarray, days: list[date], year: int) -> float:
    """Sum over units and window days of the unit's people on flagged days."""
    m = window_mask(days, year)
    return float(np.sum(flags[m].astype(float) * np.asarray(pop, dtype=float)[None, :]))


def flagged_days(flags: np.ndarray, days: list[date], year: int) -> np.ndarray:
    """Per unit: the number of flagged window days."""
    return flags[window_mask(days, year)].sum(axis=0)


def weighted_series(f: Daily, groups: dict[str, list[str]], pop: dict[str, float]) -> Daily:
    """Province (or country) values: population-weighted means of their regencies, day by day (a regency without a
    value that day leaves both sums)."""
    cols = {u: i for i, u in enumerate(f.units)}
    out = np.full((len(f.dates), len(groups)), np.nan)
    names = list(groups)
    for j, g in enumerate(names):
        idx = [cols[r] for r in groups[g] if r in cols and pop.get(r, 0) > 0]
        if not idx:
            continue
        w = np.array([pop[f.units[i]] for i in idx], dtype=float)
        v = f.values[:, idx]
        ok = np.isfinite(v)
        num = np.where(ok, v, 0.0) @ w
        den = ok.astype(float) @ w
        with np.errstate(invalid="ignore", divide="ignore"):
            out[:, j] = np.where(den > 0, num / den, np.nan)
    return Daily(list(f.dates), names, out)


# ════════════════════════════════════════════════════════════════════════════════════════════════════════════
# The no-fire-year floor
# ════════════════════════════════════════════════════════════════════════════════════════════════════════════
def floor(f: Daily, quiet: list[int], quantity, k: float = 1.0) -> dict:
    """quantity(ex, year) -> float, applied to each quiet year q's excess against the median of the other quiet
    years (leave one out), with the same population, baselines and rules; the floor is their mean. A product with
    fewer than three quiet years has no floor (and no smoke excess)."""
    if len(quiet) < c.QUIET_MIN:
        return {"floor": None, "per_year": {}, "why": "fewer than three quiet years"}
    vals = {}
    for q in quiet:
        others = [y for y in quiet if y != q]
        vals[q] = float(quantity(excess(f, others, q, k=k), q))
    return {"floor": float(np.mean(list(vals.values()))), "per_year": vals}


def background(f: Daily, quiet: list[int], k: float = 1.0) -> np.ndarray:
    """(B)'s background x0: the product's mean of x over the quiet years' window days, per unit."""
    rows = [d for q in quiet for d in c.window_days(q)]
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", RuntimeWarning)
        return np.nanmean(f.get(rows), axis=0) * k


def season_sum_over_365(ex: dict, year: int) -> np.ndarray:
    """Delta[u] = signed sum of e over the window days / 365 (the functions take an annual mean)."""
    m = window_mask(ex["days"], year)
    return np.nansum(ex["e"][m], axis=0) / c.DAYS_PER_YEAR


def lag3_mean_pos(ex: dict, year: int) -> tuple[np.ndarray, list[date]]:
    """x-bar for each window day: the mean of max(0, e) over lag 0-2 (the lag days come from 29-30 June); a lag day
    without a value leaves the mean (nanmean over the days present)."""
    days = ex["days"]
    pos = np.where(np.isfinite(ex["e"]), np.maximum(ex["e"], 0.0), np.nan)
    ix = {d: i for i, d in enumerate(days)}
    wd = [d for d in days if c.in_window(d) and d.year == year]
    out = np.full((len(wd), pos.shape[1]), np.nan)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", RuntimeWarning)
        for i, d in enumerate(wd):
            rows = [ix[d - timedelta(L)] for L in (0, 1, 2) if (d - timedelta(L)) in ix]
            out[i] = np.nanmean(pos[rows], axis=0)
    return out, wd
