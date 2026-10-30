"""Measured, not judged: M-1..M-8 and PT-2..PT-5, PT-8 (spec "Measured, not judged"). Each is stated as a
measurement, never in a check's words; PT-6 and PT-7 are tables from published studies (no computation).
"""
from __future__ import annotations

import math
from datetime import date, timedelta

import numpy as np

import hh_common as c
import hh_smoke as sm


def m1(ex: dict, pop: np.ndarray, year: int, groups: dict[str, list[int]] | None = None) -> dict:
    """Plain person-days above 55 and smoke-driven person-days above 15, by unit and in total (and by group of unit
    indices: provinces, country). 15 is never counted as plain days."""
    plain55 = sm.plain_above(ex["x"], c.T_DECIDE)
    sd15 = sm.smoke_driven(ex["x"], ex["med"], c.T_WHO)
    sd55 = sm.smoke_driven(ex["x"], ex["med"], c.T_DECIDE)
    m = sm.window_mask(ex["days"], year)
    pop = np.asarray(pop, float)
    out = {"plain_55": plain55[m].sum(0) * pop, "smoke_driven_15": sd15[m].sum(0) * pop,
           "smoke_driven_55": sd55[m].sum(0) * pop}
    tot = {k: float(v.sum()) for k, v in out.items()}
    by = {g: {k: float(v[idx].sum()) for k, v in out.items()} for g, idx in (groups or {}).items()}
    return {"by_unit": out, "total": tot, "by_group": by}


def m2(ex: dict, pop_u5: np.ndarray, pop_o65: np.ndarray, year: int) -> dict:
    """Under-five and over-65 smoke-driven person-days above 55 and above 15, with the season's own WorldPop ages."""
    out = {}
    for t in (c.T_DECIDE, c.T_WHO):
        f = sm.smoke_driven(ex["x"], ex["med"], t)
        out[f"under5_{t:g}"] = sm.person_days(f, pop_u5, ex["days"], year)
        out[f"over65_{t:g}"] = sm.person_days(f, pop_o65, ex["days"], year)
    return out


def m3(ex: dict, year: int) -> dict:
    """Smoke excess in ug/m3 x days by unit and season (signed sum, and the sum of its positive part)."""
    m = sm.window_mask(ex["days"], year)
    e = ex["e"][m]
    return {"signed": np.nansum(e, axis=0), "positive": np.nansum(np.maximum(e, 0), axis=0)}


def haversine_km(lat1, lon1, lat2, lon2):
    r = 6371.0088
    p1, p2 = np.radians(lat1), np.radians(lat2)
    dp, dl = p2 - p1, np.radians(np.asarray(lon2) - np.asarray(lon1))
    a = np.sin(dp / 2) ** 2 + np.cos(p1) * np.cos(p2) * np.sin(dl / 2) ** 2
    return 2 * r * np.arcsin(np.sqrt(a))


def fire_clusters(rows: list[dict]) -> dict[date, list[tuple[float, float]]]:
    """A fire cluster: a 0.25 degree cell with at least 10 MODIS detections that day (cleaned rows from hh_smoke)."""
    cnt: dict = {}
    for r in rows:
        key = (r["_date"], math.floor(r["_lat"] / c.CLUSTER_CELL_DEG), math.floor(r["_lon"] / c.CLUSTER_CELL_DEG))
        cnt[key] = cnt.get(key, 0) + 1
    out: dict = {}
    for (d, i, j), n in cnt.items():
        if n >= c.CLUSTER_MIN_DETECTIONS:
            out.setdefault(d, []).append(((i + 0.5) * c.CLUSTER_CELL_DEG, (j + 0.5) * c.CLUSTER_CELL_DEG))
    return out


def m4(ex: dict, year: int, units_prov: list[str], centroids: list[tuple[float, float]],
       clusters: dict[date, list[tuple[float, float]]] | None) -> dict:
    """Reach: provinces and regencies with at least five smoke-driven days above 55; the farthest such regency from
    a fire cluster that day, in km (when the year's fires are in FIRMS's bulk files)."""
    sd = sm.smoke_driven(ex["x"], ex["med"], c.T_DECIDE)
    m = sm.window_mask(ex["days"], year)
    n = sd[m].sum(0)
    regs = [i for i in range(len(n)) if n[i] >= 5]
    out = {"regencies": [ex["units"][i] for i in regs], "provinces": sorted({units_prov[i] for i in regs})}
    if clusters is None:
        out["farthest_km"] = None
        out["note"] = "fires not in FIRMS's bulk files at the run"
        return out
    best = (-1.0, None, None)
    days = [d for d, k in zip(ex["days"], m) if k]
    for j, d in enumerate(days):
        cl = clusters.get(d)
        if not cl:
            continue
        lat_c, lon_c = np.array([p[0] for p in cl]), np.array([p[1] for p in cl])
        for i in regs:
            if sd[m][j, i]:
                dist = float(haversine_km(centroids[i][0], centroids[i][1], lat_c, lon_c).min())
                if dist > best[0]:
                    best = (dist, ex["units"][i], d)
    out["farthest_km"], out["farthest_regency"], out["farthest_day"] = best
    return out


def m5_singapore(nea_daily: dict[date, dict], years=c.SEASONS) -> dict:
    """Singapore's measured days above 55, 37.5 and 15 for each season (valid NEA days)."""
    out = {}
    for y in years:
        vals = [v["pm25"] for d, v in nea_daily.items() if c.in_window(d) and d.year == y and v.get("valid")]
        out[y] = {f"above_{t:g}": sum(1 for v in vals if v > t) for t in (c.T_DECIDE, c.T_IT3, c.T_WHO)}
        out[y]["valid_days"] = len(vals)
    return out


def m6(retrieval_days: dict[str, dict[date, bool]], year: int) -> dict:
    """Blind days: the share of window days with no valid retrieval within 25 km (per site, for one instrument)."""
    wd = c.window_days(year)
    return {s: sum(1 for d in wd if not days.get(d, False)) / len(wd) for s, days in retrieval_days.items()}


def m7_people_1997(pop_1995: np.ndarray, pop_2000: np.ndarray) -> np.ndarray:
    """GHSL GHS-POP epochs 1995 and 2000 interpolated linearly to 1997."""
    return np.asarray(pop_1995, float) + (np.asarray(pop_2000, float) - np.asarray(pop_1995, float)) * 2 / 5


def m8(hourly: dict[date, dict], years=(1997, 2015, 2019, 2023)) -> dict:
    """Days with visibility under 2 km at 13:00 local with no rain recorded, July to October. hourly maps a local day
    to {'vis_m_1300': metres or None, 'rain': bool}."""
    out = {}
    for y in years:
        ds = [d for d in c.days(date(y, 7, 1), date(y, 10, 31))]
        rec = [hourly[d] for d in ds if d in hourly and hourly[d].get("vis_m_1300") is not None]
        out[y] = {"days": sum(1 for r in rec if r["vis_m_1300"] < 2000 and not r["rain"]), "days_observed": len(rec)}
    return out


def pt2(x: dict[date, float], intervals: list[tuple[date, date]]) -> dict:
    """Days from the first two consecutive days our model put above 150.4 to the first order, and from the last
    such day to the order's end (the order then in force, or the last one)."""
    t = c.Q81["trigger"]
    ds = sorted(d for d, v in x.items() if math.isfinite(v))
    pairs = [d for d in ds if x[d] > t and x.get(d + timedelta(1), -1) > t]
    if not pairs or not intervals:
        return {"to_first_order_days": None, "last_day_to_end_days": None}
    first_pair = pairs[0]
    last_day = pairs[-1] + timedelta(1)
    first_order = min(a for a, _ in intervals)
    ends = [b for a, b in intervals if a <= last_day]
    end = max(ends) if ends else max(b for _, b in intervals)
    return {"to_first_order_days": (first_order - first_pair).days, "last_day_to_end_days": (end - last_day).days}


def pt3(x_by_regency: dict[str, dict[date, float]], covered: dict[str, set], pupils: dict[str, float],
        days: list[date]) -> dict:
    """School-age person-days above the trigger, with and without an order (ages 5-14)."""
    on = off = 0.0
    for r, xs in x_by_regency.items():
        for d in days:
            v = xs.get(d, math.nan)
            if math.isfinite(v) and v > c.Q81["trigger"]:
                if d in covered.get(r, set()):
                    on += pupils.get(r, 0.0)
                else:
                    off += pupils.get(r, 0.0)
    return {"with_order": on, "without_order": off}


def pt4(psi_max_by_day: dict[date, float], year: int = 2026) -> dict:
    """Whether Singapore's 24-hour PSI reached 300 (MOE's level for considering closures) in the window."""
    days = [d for d, v in psi_max_by_day.items() if d.year == year and c.in_window(d) and v >= 300]
    return {"reached_300": bool(days), "days": sorted(days)}


def pt5(x_days: list[float], factors: dict[str, float]) -> dict:
    """An illustration: days above 55 outdoors, and the same days indoors under published settings (each factor is
    an indoor/outdoor ratio or infiltration factor measured in studies)."""
    v = [x for x in x_days if math.isfinite(x)]
    out = {"outdoors": sum(1 for x in v if x > c.T_DECIDE)}
    for name, f in factors.items():
        out[name] = sum(1 for x in v if x * f > c.T_DECIDE)
    return out


def pt8_onsets(smoke_weeks_2026: dict[str, list[int]], week_days: dict[int, list[date]]) -> dict[str, date]:
    """Each province's smoke onset (the first day of its first smoke week), for the response calendar."""
    return {p: week_days[min(ws)][0] for p, ws in smoke_weeks_2026.items() if ws}
