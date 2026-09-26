"""GNSS_RATE_RULE: a station's east, north and up rates over a window. Used by the reference rule for tie
areas (the level of a field); scoring stations against InSAR is a separate, later step.
"""

from __future__ import annotations

import datetime as dt

import numpy as np

import config

MON = {m: i + 1 for i, m in enumerate(["JAN", "FEB", "MAR", "APR", "MAY", "JUN", "JUL", "AUG", "SEP", "OCT", "NOV", "DEC"])}


def _yymmmdd(s: str) -> dt.date:
    y = int(s[:2])
    return dt.date(2000 + y if y < 80 else 1900 + y, MON[s[2:5]], int(s[5:7]))


def _decyear(d: dt.date) -> float:
    y0 = dt.date(d.year, 1, 1)
    return d.year + ((d - y0).days + 0.5) / (dt.date(d.year + 1, 1, 1) - y0).days


def read_series(station: str):
    """(t decimal years, e, n, u in metres, step epochs) for an NGL or Susilo station."""
    g = next(v["gnss"][station] for v in config.SITES.values() if station in v["gnss"])
    if g["src"] == "ngl":
        rows = [ln.split() for ln in (config.DATA / "gnss" / "ngl" / f"{station}.tenv3").read_text().splitlines()[1:] if ln.strip()]
        t = np.array([float(r[2]) for r in rows])
        e = np.array([float(r[7]) + float(r[8]) for r in rows])
        n = np.array([float(r[9]) + float(r[10]) for r in rows])
        u = np.array([float(r[11]) + float(r[12]) for r in rows])
        sf = config.DATA / "gnss" / "ngl" / f"{station}.steps.txt"
        steps = sorted({_decyear(_yymmmdd(ln.split()[1])) for ln in sf.read_text().splitlines() if ln.strip()}) if sf.exists() else []
    else:
        rows = [ln.split() for ln in (config.DATA / "gnss" / "susilo" / f"{station}_clean_Noff1site.rneu").read_text().splitlines()
                if ln.strip() and not ln.startswith("#")]
        t = np.array([float(r[1]) for r in rows])
        n = np.array([float(r[2]) for r in rows])
        e = np.array([float(r[3]) for r in rows])
        u = np.array([float(r[4]) for r in rows])
        steps = []
    return t, e, n, u, steps


def rate(station: str, start: str, end: str) -> dict:
    t, e, n, u, steps = read_series(station)
    a, b = _decyear(dt.date.fromisoformat(start)), _decyear(dt.date.fromisoformat(end))
    k = (t >= a) & (t <= b)
    t, e, n, u = t[k], e[k], n[k], u[k]
    out = {"station": station, "window": [start, end], "solutions": int(k.sum()),
           "span_years": round(float(t[-1] - t[0]), 3) if t.size else 0.0}
    out["usable"] = bool(t.size >= 250 and out["span_years"] >= 2.5)
    if not out["usable"]:
        return out
    tc = t - t[0]
    cols = [np.ones_like(tc), tc, np.cos(2 * np.pi * t), np.sin(2 * np.pi * t), np.cos(4 * np.pi * t), np.sin(4 * np.pi * t)]
    st_in = [s for s in steps if t[0] < s <= t[-1]]
    cols += [(t >= s).astype(float) for s in st_in]
    G = np.column_stack(cols)
    for name, y in (("e", e), ("n", n), ("u", u)):
        keep = np.ones(y.size, bool)
        for _ in range(2):                      # fit, drop residuals beyond 5 x MAD once, refit
            m, *_ = np.linalg.lstsq(G[keep], y[keep], rcond=None)
            if _ == 0:
                r = y - G @ m
                mad = np.median(np.abs(r[keep] - np.median(r[keep])))
                keep = np.abs(r - np.median(r[keep])) <= 5 * mad
        out[f"v{name}_mm"] = round(float(m[1]) * 1000, 3)
        out[f"dropped_{name}"] = int((~keep).sum())
    out["steps_in_window"] = len(st_in)
    return out
