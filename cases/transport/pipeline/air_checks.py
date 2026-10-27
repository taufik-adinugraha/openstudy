"""Checks T-10, T-11, T-12, T-13 and measurement M-F (transport case, air track).

Method fixed on 22 October 2026, before any NO2, weather or PM2.5 value was
analysed. Spec: cases/transport/spec/plan-2026-10.md (D-T11, M-F, the checks
table, the Rules line, amendment A1). The readings chosen where the spec leaves
room are in NOTES and in each check's notes; they were not changed after results.

Inputs (derived, from the air_* fetch/daily scripts):
  data/work/air/tropomi_daily.csv   NO2 per day and area (dki, control)
  data/work/air/era5_daily.csv      ERA5 at 06 UTC per day and area
  data/work/air/pm25_daily.csv      US Embassy PM2.5 per monitor and local day
Outputs: data/checks/T-10.json .. T-13.json, data/measurements/M-F.json
"""

from __future__ import annotations

import json
import math
from datetime import date, datetime, timedelta, timezone

import numpy as np
import pandas as pd

import air_common as C

SECTOR_MIN = 5          # a wind sector with fewer fit observations joins its nearest populated neighbour
FIT_MIN = 20            # a fit set needs at least this many observations (and 5 more than parameters)
CONT = ["wind_speed", "blh", "ssr", "rain24"]
SECTORS = ["N", "NE", "E", "SE", "S", "SW", "W", "NW"]
DOW = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
T11_START = date(2019, 1, 1)
PM_LAST = date(2025, 11, 4)
WIN19 = C.PSBB_2019
WIN20 = C.PSBB
T13_FIT = (WIN19[0] - timedelta(days=C.FIT_HALF_WINDOW), WIN19[1] + timedelta(days=C.FIT_HALF_WINDOW))

NOTES = [
    "Satellite data: GES DISC holds only version 2 of the TROPOMI NO2 collection (S5P_L2__NO2____HiR, "
    "C2089270961-GES_DISC); the version 1 collections (processors 1.2-1.4) are no longer offered. Its full-mission "
    "reprocessing (RPRO, processor 2.4.0) covers 1 May 2018 to 25 Jul 2022 and is used for every window it covers "
    "(the 2019-2022 Lebaran windows, T-13, and T-11 to July 2022). This choice was made before computing.",
    "Same processor version means the same processor version string (for example 2.5.0). Every fit, baseline and "
    "event set keeps only days with the event days' version; RPRO and OFFL files of the same processor version "
    "(2.4.0 from 26 Jul 2022; a few RPRO 2.6.0, 2.8.0 and 2.9.1 orbits) count as that version.",
    "Subsets: each orbit was cut on the server (Cloud OPeNDAP) to a small box around Jakarta and the control box; "
    "no whole orbit was downloaded.",
    "Area: DKI Jakarta from geoBoundaries gbOpen IDN ADM1 (build 12 Dec 2023, boundary from OpenStreetMap via "
    "Wambacher, ODbL 1.0; the brief expected CC BY, but this release is ODbL; it is only computed from). The polygon "
    "is the mainland plus a 4.4 km2 reclaimed island; the Thousand Islands are not part of it. 8,480 cells of 0.0025 "
    "degrees (about 280 m).",
    "Control box, fixed before any NO2 value was read: 105.95-106.15 E, 6.05-5.85 S, all cells (land and sea), "
    "6,400 cells. It holds the Suralaya coal plant (about 106.03 E, 5.89 S) with its Jawa 9 and 10 units, the "
    "Cilegon-Ciwandan industrial estates and Krakatau Steel. It also holds Merak ferry port and part of Cilegon city, "
    "both busier at Lebaran.",
    "Pixels: qa_value of at least 0.75. Each cell takes the pixel whose footprint (four corners) holds its centre. "
    "When two orbits see the area on one day, each cell averages its valid values. A day counts when at least 50% of "
    "the area's cells have a valid value; its value is the mean over those cells (micromol per square metre). Days "
    "with orbits of two processor versions, or a mean of zero or less, are left out.",
    "Weather: ERA5 hourly single levels, area-weighted over the 0.25 degree cells that overlap each area (Jakarta's "
    "weather for Jakarta NO2 and PM2.5, the box's for the box). At 06 UTC: wind speed from the mean 10 m wind, its "
    "sector (8 sectors of 45 degrees, centred on N), boundary-layer height, and surface solar radiation (the "
    "05-06 UTC accumulation divided by 3,600 s); rain is the sum of the 24 hourly totals ending at 06 UTC.",
    "Weather model: ordinary least squares of the log of the daily value on wind speed, boundary-layer height, "
    "solar radiation and 24-hour rain (all linear, in those units), wind-sector dummies and day-of-week dummies. A "
    "sector with fewer than 5 fit days joins its nearest sector that has 5 (clockwise first on ties). A fit set "
    "needs at least 20 days and 5 more than its parameters.",
    "Fit sets: valid days within 120 days of the event, with the event days' processor version, leaving out every "
    "event window named in M-F (Lebaran H-1 to H+3 of every year from 2019 to 2026, and 10 Apr-4 Jun 2020).",
    "Ratios are geometric: exp(mean of log observed minus log predicted). Pooled ratios pool the days (each valid "
    "event day weighs the same).",
    "95% bounds: a block bootstrap of the baseline days, 2,000 draws, seed 20261020 (each analysis starts its own "
    "generator from that seed). The blocks are every run of 7 consecutive calendar days inside the baseline (moving "
    "blocks), holding the residuals of the valid baseline days, leverage-corrected (r/sqrt(1-h)) and centred. Each "
    "draw cuts the calendar into 7-day chunks (for Lebaran the first chunk starts at H-1, so the event days share "
    "one block; for Sundays the chunks are Monday-Sunday weeks), gives each chunk a block drawn with replacement, "
    "and rebuilds every fit day and event day as its weather prediction plus the block's residual at the same day "
    "position (a random residual of that block where the position is empty), adds the measured effect to the "
    "event days, refits the weather model and recomputes the ratio. The bounds are the 2.5th and 97.5th "
    "percentiles. This carries both the day-to-day noise of the event days and the uncertainty of the fitted "
    "weather model.",
    "Calibration, done on synthetic data with known effects before any real value was computed (30 data sets "
    "built like these inputs, with day-to-day noise that persists for a few days): the 95% bounds held the true "
    "value in 25 of 30 (T-10 pooled), 27 of 30 (T-11), 28 of 30 (T-13 NO2) and 27 of 30 (T-13 PM2.5). For T-10 "
    "and T-11 the bounds came out about 12% and 19% narrower than the true spread of the estimates, the known "
    "effect of 7-day blocks when weather noise lasts longer than a week. The estimates themselves were unbiased "
    "(mean log error within 0.012).",
]


def now_utc() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def r4(x):
    return None if x is None or (isinstance(x, float) and not math.isfinite(x)) else round(float(x), 4)


# ── data ────────────────────────────────────────────────────────────────
def load():
    t = pd.read_csv(C.WORK / "tropomi_daily.csv", dtype={"processor": str, "orbits": str, "stream": str})
    t["date"] = pd.to_datetime(t["date"]).dt.date
    w = pd.read_csv(C.WORK / "era5_daily.csv")
    w["date"] = pd.to_datetime(w["date"]).dt.date
    p = pd.read_csv(C.WORK / "pm25_daily.csv")
    p["date"] = pd.to_datetime(p["date"]).dt.date
    return t, w, p


def no2_table(t: pd.DataFrame, w: pd.DataFrame, area: str):
    d = t[t["area"] == area].copy()
    info = {"days_with_an_overpass": int(len(d))}
    d = d[d["valid_fraction"] >= C.COVER_MIN]
    info["days_at_least_half_valid"] = int(len(d))
    mixed = d["processor"].str.contains(";")
    info["days_left_out_two_versions"] = int(mixed.sum())
    d = d[~mixed]
    nonpos = ~(d["no2_mean"] > 0)
    info["days_left_out_mean_not_positive"] = int(nonpos.sum())
    d = d[~nonpos]
    d = d.merge(w[w["area"] == area].drop(columns="area"), on="date", how="left")
    miss = d[CONT + ["sector"]].isna().any(axis=1)
    info["days_left_out_no_weather"] = int(miss.sum())
    d = d[~miss].copy()
    d["sector"] = d["sector"].astype(int)
    d["y"] = np.log(d["no2_mean"])
    d["dow"] = [x.weekday() for x in d["date"]]
    d["monitor"] = "satellite" if area == "dki" else "satellite-control"
    d["version"] = d["processor"]
    d = d.sort_values("date").reset_index(drop=True)
    d["oid"] = np.arange(len(d))
    info["valid_days"] = int(len(d))
    return d, info


def pm_table(p: pd.DataFrame, w: pd.DataFrame, versions: pd.DataFrame | None = None):
    """PM2.5 observations (monitor-days) with Jakarta's weather. With `versions`
    (date -> version) the table keeps only those days and carries their version."""
    d = p[p["pm25"] > 0].merge(w[w["area"] == "dki"].drop(columns="area"), on="date", how="left")
    d = d.dropna(subset=CONT + ["sector"]).copy()
    if versions is not None:
        d = d.merge(versions, on="date", how="inner")
    else:
        d["version"] = "ground"
    d["sector"] = d["sector"].astype(int)
    d["y"] = np.log(d["pm25"])
    d["dow"] = [x.weekday() for x in d["date"]]
    d = d.sort_values(["date", "monitor"]).reset_index(drop=True)
    d["oid"] = np.arange(len(d))
    return d


def in_event(dates) -> np.ndarray:
    return np.array([C.in_event_window(x) for x in dates], bool)


# ── weather model ───────────────────────────────────────────────────────
def merge_map(secs: np.ndarray):
    counts = np.bincount(secs, minlength=8)
    ok = counts >= SECTOR_MIN
    if not ok.any():
        return {s: 0 for s in range(8)}, counts, True
    m = {}
    for s in range(8):
        if ok[s]:
            m[s] = s
            continue
        for k in range(1, 5):
            if ok[(s + k) % 8]:
                m[s] = (s + k) % 8
                break
            if ok[(s - k) % 8]:
                m[s] = (s - k) % 8
                break
    return m, counts, False


def make_spec(F: pd.DataFrame, dow: bool, monitor: bool) -> dict:
    smap, counts, one = merge_map(F["sector"].values)
    sec = np.array([smap[s] for s in F["sector"].values])
    sd = {}
    for c in CONT:
        v = float(F[c].std())
        sd[c] = v if math.isfinite(v) and v > 0 else 1.0
    return {"smap": smap, "sec_levels": sorted(set(sec.tolist())),
            "mu": {c: float(F[c].mean()) for c in CONT}, "sd": sd,
            "dow": dow, "dow_levels": sorted(set(F["dow"])) if dow else [],
            "monitor": monitor, "mon_levels": sorted(set(F["monitor"])) if monitor else [],
            "sector_counts": dict(zip(SECTORS, counts.tolist())),
            "sectors_merged": {SECTORS[s]: SECTORS[t] for s, t in smap.items()
                               if s != t and counts[s] > 0 and not one},
            "one_sector_level": one}


def build_X(df: pd.DataFrame, spec: dict) -> np.ndarray:
    cols = [np.ones(len(df))]
    for c in CONT:
        cols.append((df[c].values - spec["mu"][c]) / spec["sd"][c])
    sec = np.array([spec["smap"][s] for s in df["sector"].values])
    for lv in spec["sec_levels"][1:]:
        cols.append((sec == lv).astype(float))
    if spec["dow"]:
        for lv in spec["dow_levels"][1:]:
            cols.append((df["dow"].values == lv).astype(float))
    if spec["monitor"] and len(spec["mon_levels"]) > 1:
        for lv in spec["mon_levels"][1:]:
            cols.append((df["monitor"].values == lv).astype(float))
    return np.column_stack(cols)


class Unit:
    """One weather-model fit (fit set F) and its targets T (event and baseline
    observations). Keeps the hat weights H = X_T pinv(X_F), so a refit on pseudo
    data y* = fitted + e* only needs e*: r*_T = e*_T - H e*_F (+ effect)."""

    def __init__(self, F: pd.DataFrame, T: pd.DataFrame, dow: bool, monitor: bool = False):
        spec = make_spec(F, dow, monitor)
        keep = np.ones(len(T), bool)
        if dow:
            keep &= T["dow"].isin(spec["dow_levels"]).values
        if monitor:
            keep &= T["monitor"].isin(spec["mon_levels"]).values
        self.targets_unpredictable = int((~keep).sum())
        T = T[keep]
        XF, XT = build_X(F, spec), build_X(T, spec)
        P = np.linalg.pinv(XF)
        yF = F["y"].values
        beta = P @ yF
        self.fitF = XF @ beta
        self.rF = yF - self.fitF
        self.predT = XT @ beta
        self.rT = T["y"].values - self.predT
        self.HT = XT @ P
        self.F, self.T = F, T
        self.F_oid, self.T_oid = F["oid"].values, T["oid"].values
        # leverage-corrected residuals for the bootstrap pool: r/sqrt(1-h) for a fit
        # day, r/sqrt(1+h) for a day outside the fit (Davison and Hinkley 1997)
        h = (self.HT ** 2).sum(axis=1)
        inF = np.isin(self.T_oid, self.F_oid)
        self.rT_mod = np.where(inF, self.rT / np.sqrt(np.clip(1 - h, 1e-6, None)), self.rT / np.sqrt(1 + h))
        levF = np.einsum("ij,ji->i", XF, P)
        self.rF_mod = self.rF / np.sqrt(np.clip(1 - levF, 1e-6, None))
        n, rank = len(F), int(np.linalg.matrix_rank(XF))
        sst = float(((yF - yF.mean()) ** 2).sum())
        sse = float((self.rF ** 2).sum())
        self.ok = n >= FIT_MIN and n >= XF.shape[1] + 5
        self.stats = {"n_fit_days": int(n), "n_parameters": int(XF.shape[1]), "rank": rank,
                      "r2": r4(1 - sse / sst) if sst > 0 else None,
                      "residual_sd_log": r4(math.sqrt(sse / max(1, n - rank))),
                      "fit_from": str(F["date"].min()), "fit_to": str(F["date"].max()),
                      "sector_counts": spec["sector_counts"], "sectors_merged": spec["sectors_merged"]}
        if monitor:
            self.stats["monitors"] = spec["mon_levels"]


# ── bootstrap ───────────────────────────────────────────────────────────
class Pool:
    """Moving 7-day calendar blocks of baseline residuals: one block for every run
    of 7 consecutive days inside one of `spans` (inclusive ordinal-day ranges), as a
    table [block, day position 0-6, monitor] of residuals (NaN where no observation).
    Centred on the mean of all blocks' values together."""

    def __init__(self, resid, days, mons, spans):
        mons = list(mons)
        self.mon = {m: i for i, m in enumerate(sorted(set(mons)))}
        by_day: dict[int, list] = {}
        for r, d, m in zip(np.asarray(resid, float), np.asarray(days, int), mons):
            by_day.setdefault(int(d), []).append((self.mon[m], r))
        tabs, avail = [], []
        for lo, hi in spans:
            for s in range(lo, hi - C.BLOCK + 2):
                t = np.full((C.BLOCK, len(self.mon)), np.nan)
                vals = []
                for j in range(C.BLOCK):
                    for mi, r in by_day.get(s + j, []):
                        t[j, mi] = r
                        vals.append(r)
                if vals:
                    tabs.append(t)
                    avail.append(vals)
        self.nb = len(tabs)
        if not self.nb:
            return
        mu = float(np.mean(np.concatenate([np.array(a) for a in avail])))
        self.tab = np.stack(tabs) - mu
        lmax = max(len(a) for a in avail)
        self.apad = np.full((self.nb, lmax), np.nan)
        for i, a in enumerate(avail):
            self.apad[i, :len(a)] = np.array(a) - mu
        self.alen = np.array([len(a) for a in avail])


def draw_eps(rng, segments, n_total: int, draws: int | None = None) -> np.ndarray:
    """segments: list of (oids, ordinal days, monitors, anchor day, Pool). The
    calendar is cut into 7-day chunks from `anchor`; each draw gives every chunk a
    randomly chosen block, and an observation takes the block's residual at its own
    day position (same monitor); where the block has none there, a random residual
    of that block. Calendar spacing, and the shared level of nearby days, is kept."""
    draws = draws or C.DRAWS
    E = np.zeros((n_total, draws))
    for oids, days, mons, anchor, pool in segments:
        if len(oids) == 0:
            continue
        rel = np.asarray(days, int) - int(anchor)
        chunk, pos = rel // C.BLOCK, rel % C.BLOCK
        for c in np.unique(chunk):
            b = rng.integers(pool.nb, size=draws)
            for i in np.nonzero(chunk == c)[0]:
                mi = pool.mon.get(mons[i], 0)
                vals = pool.tab[b, pos[i], mi].copy()
                miss = np.isnan(vals)
                if miss.any():
                    bm = b[miss]
                    k = (rng.random(miss.sum()) * pool.alen[bm]).astype(int)
                    vals[miss] = pool.apad[bm, k]
                E[oids[i], :] = vals
    return E


def segment(obs: pd.DataFrame, oids: np.ndarray, anchor: date, pool: Pool):
    sub = obs.loc[oids]
    return (oids, np.array([d.toordinal() for d in sub["date"]]), list(sub["monitor"]), anchor.toordinal(), pool)


def stat_draws(terms, E: np.ndarray) -> np.ndarray:
    """terms: list of (unit, weights over the unit's targets, effects over them)."""
    out = np.zeros(E.shape[1])
    for u, wts, eff in terms:
        if not np.any(wts):
            continue
        R = eff[:, None] + E[u.T_oid] - u.HT @ E[u.F_oid]
        out += wts @ R
    return out


def stat_point(terms) -> float:
    return float(sum(float(wts @ u.rT) for u, wts, _ in terms))


def ci_of(draws: np.ndarray):
    lo, hi = np.percentile(np.exp(draws), [2.5, 97.5])
    return [r4(lo), r4(hi)]


# ── M-F prediction store ────────────────────────────────────────────────
PRED: dict = {}


def store(tag: str, unit: Unit, which: str = "both"):
    def put(df, pred):
        for (dd, mon), pv in zip(zip(df["date"], df["monitor"]), pred):
            PRED.setdefault((str(dd), mon), {})[tag] = r4(math.exp(pv))
    if which in ("both", "fit"):
        put(unit.F, unit.fitF)
    if which in ("both", "targets"):
        put(unit.T, unit.predT)


# ── Lebaran (T-10, and T-12's Lebaran part) ─────────────────────────────
def lebaran(obs: pd.DataFrame, years, monitor=False, tag=None, keep_days=None):
    """Per-year units. Returns {year: dict} with unit, event mask, baseline blocks."""
    out = {}
    ev_all = in_event(obs["date"])
    for y in years:
        H = C.LEBARAN[y]
        ev, bl = set(C.event_days(y)), set(C.baseline_days(y))
        lo, hi = H - timedelta(days=C.FIT_HALF_WINDOW), H + timedelta(days=C.FIT_HALF_WINDOW)
        inwin = ((obs["date"] >= lo) & (obs["date"] <= hi)).values
        if keep_days is not None:
            inwin &= obs["date"].isin(keep_days).values
        W = obs[inwin]
        Ew = W[W["date"].isin(ev)]
        vers = sorted(set(Ew["version"]))
        rec = {"H": str(H), "event_days": [str(d) for d in sorted(ev)],
               "valid_event_days": sorted({str(d) for d in Ew["date"]}), "processor": vers}
        if len(vers) != 1:
            rec["skipped"] = "no valid event day" if not vers else "event days in two processor versions"
            out[y] = rec
            continue
        v = vers[0]
        Wv = W[W["version"] == v]
        F = Wv[~ev_all[Wv.index.values]]
        E = Wv[Wv["date"].isin(ev)]
        B = F[F["date"].isin(bl)]
        rec["stream"] = sorted(set(Wv.get("stream", pd.Series(["ground"])).astype(str)))
        rec["n_baseline_days"] = int(B["date"].nunique())
        if len(F) < FIT_MIN:
            rec["skipped"] = f"too few fit days ({len(F)})"
            out[y] = rec
            continue
        T = pd.concat([E, B])
        u = Unit(F, T, dow=True, monitor=monitor)
        rec["fit"] = u.stats
        if not u.ok:
            rec["skipped"] = "too few fit days"
            out[y] = rec
            continue
        is_ev = u.T["date"].isin(ev).values
        if not is_ev.any():
            rec["skipped"] = "the valid event days could not be predicted (day of week or monitor absent from the fit)"
            out[y] = rec
            continue
        Bt = u.T[~is_ev]
        o = lambda k: (H + timedelta(days=k)).toordinal()
        if len(Bt) >= 7:
            pool = Pool(u.rT_mod[~is_ev], [d.toordinal() for d in Bt["date"]], Bt["monitor"],
                        [(o(-42), o(-15)), (o(15), o(42))])
        else:
            # fixed fallback: fewer than 7 valid baseline observations -> moving 7-day
            # blocks of the fit days' residuals
            pool = Pool(u.rF_mod, [d.toordinal() for d in u.F["date"]], u.F["monitor"],
                        [(o(-C.FIT_HALF_WINDOW), o(C.FIT_HALF_WINDOW))])
            rec["bootstrap_pool"] = "fit days (the baseline had fewer than 7 valid observations)"
        # chunks start at H-1, so the event days H-1..H+3 share one block
        rec.update({"unit": u, "is_event": is_ev, "pool": pool, "anchor": H - timedelta(days=1),
                    "n_event_days": int(u.T[is_ev]["date"].nunique())})
        if tag:
            store(tag, u)
        out[y] = rec
    return out


def day_weights(T: pd.DataFrame, mask: np.ndarray) -> np.ndarray:
    """Each selected day weighs 1, shared among its observations (monitors)."""
    w = np.zeros(len(T))
    if not mask.any():
        return w
    sel = T[mask]
    per_day = sel.groupby("date")["oid"].transform("count").values
    w[mask] = 1.0 / per_day
    return w


def lebaran_ratios(obs: pd.DataFrame, res: dict, pooled_years, seed=C.SEED):
    """Point ratios and bootstrap bounds per year and pooled."""
    yrs = [y for y in res if "unit" in res[y]]
    rng = np.random.default_rng(seed)
    segs = []
    for y in yrs:
        u = res[y]["unit"]
        oids = np.unique(np.concatenate([u.F_oid, u.T_oid]))
        segs.append(segment(obs, oids, res[y]["anchor"], res[y]["pool"]))
    E = draw_eps(rng, segs, len(obs))
    out = {}
    year_terms = {}
    for y in yrs:
        u, is_ev = res[y]["unit"], res[y]["is_event"]
        w = day_weights(u.T, is_ev)
        w = w / w.sum()
        logr = float(w @ u.rT)
        eff = np.where(is_ev, logr, 0.0)
        year_terms[y] = (u, w, eff, int(u.T[is_ev]["date"].nunique()))
        d = stat_draws([(u, w, eff)], E)
        out[y] = {"ratio": r4(math.exp(logr)), "ci": ci_of(d),
                  "baseline_ratio": r4(math.exp(float(np.mean(u.rT[~is_ev])))) if (~is_ev).any() else None}
    pool = [y for y in pooled_years if y in year_terms]
    n_tot = sum(year_terms[y][3] for y in pool)
    terms = []
    for y in pool:
        u, w, eff, n = year_terms[y]
        terms.append((u, w * n / n_tot, eff))
    pooled = None
    if terms:
        pooled = {"ratio": r4(math.exp(stat_point(terms))), "ci": ci_of(stat_draws(terms, E)),
                  "n_event_days": n_tot, "years": pool}
    return out, pooled


# ── Sundays (T-11, and T-12's Sunday part) ──────────────────────────────
def sundays(obs: pd.DataFrame, start: date, end: date, monitor=False, tag=None):
    o = obs[(obs["date"] >= start) & (obs["date"] <= end)]
    o = o[~in_event(o["date"])]
    tt = o[o["dow"].isin([1, 2, 3])]
    su = o[o["dow"] == 6]
    first = start + timedelta(days=(6 - start.weekday()) % 7)
    S_all = []
    s = first
    while s <= end:
        S_all.append(s)
        s += timedelta(days=7)
    tt_d = np.array(tt["date"].tolist())
    units, pool_r, pool_d, pool_m = [], [], [], []
    skipped = {"fit_too_small": 0}
    for k, S in enumerate(S_all):
        week = tt[(tt["date"] >= S - timedelta(days=5)) & (tt["date"] <= S - timedelta(days=3))]
        tgt = su[su["date"] == S]
        for v in sorted(set(week["version"]) | set(tgt["version"])):
            near = np.abs(np.array([(d - S).days for d in tt_d])) <= C.FIT_HALF_WINDOW if len(tt_d) else np.array([], bool)
            F = tt[near & (tt["version"] == v).values]
            if len(F) < FIT_MIN:
                skipped["fit_too_small"] += int(len(tgt[tgt["version"] == v]) > 0)
                continue
            Tv = pd.concat([tgt[tgt["version"] == v], week[week["version"] == v]])
            u = Unit(F, Tv, dow=False, monitor=monitor)
            if not u.ok:
                skipped["fit_too_small"] += int(len(tgt[tgt["version"] == v]) > 0)
                continue
            is_s = (u.T["dow"] == 6).values
            if (~is_s).any():
                pool_r.append(u.rT_mod[~is_s])
                pool_d.extend(d.toordinal() for d in u.T[~is_s]["date"])
                pool_m.extend(u.T[~is_s]["monitor"])
            if is_s.any():
                units.append(u)
            if tag:
                PRED_put(tag, u)
    pool = Pool(np.concatenate(pool_r), pool_d, pool_m, [(start.toordinal(), end.toordinal())]) if pool_r else None
    return units, pool, skipped


def PRED_put(tag, u):
    store(tag, u, "targets")


def sunday_ratio(obs: pd.DataFrame, units, pool, seed=C.SEED, by=None):
    rng = np.random.default_rng(seed)
    oids = np.unique(np.concatenate([np.concatenate([u.F_oid, u.T_oid]) for u in units]))
    d0 = min(obs.loc[oids, "date"])
    monday = d0 - timedelta(days=d0.weekday())          # chunks are calendar weeks, Monday to Sunday
    E = draw_eps(rng, [segment(obs, oids, monday, pool)], len(obs))
    # one weight per Sunday, shared among its observations
    n_sun = len({u.T[(u.T["dow"] == 6).values]["date"].iloc[0] for u in units})
    terms = []
    for u in units:
        m = (u.T["dow"] == 6).values
        w = day_weights(u.T, m)
        terms.append((u, w / n_sun, None))
    logr = float(sum(float(w @ u.rT) for u, w, _ in terms))
    terms = [(u, w, np.where((u.T["dow"] == 6).values, logr, 0.0)) for u, w, _ in terms]
    out = {"ratio": r4(math.exp(logr)), "ci": ci_of(stat_draws(terms, E)), "n_sundays": n_sun}
    if by:
        grp = {}
        for u, w, eff in terms:
            grp.setdefault(by(u), []).append((u, w))
        out["by"] = {}
        for key, tl in sorted(grp.items()):
            tot = sum(float(w.sum()) for _, w in tl)
            tl2 = [(u, w / tot) for u, w in tl]
            lg = float(sum(float(w @ u.rT) for u, w in tl2))          # the group's own estimate
            tl3 = [(u, w, np.where((u.T["dow"] == 6).values, lg, 0.0)) for u, w in tl2]
            out["by"][str(key)] = {"ratio": r4(math.exp(lg)), "ci": ci_of(stat_draws(tl3, E)),
                                   "n_sundays": int(round(tot * n_sun))}
    return out


def year_of_sunday(u):
    return u.T[(u.T["dow"] == 6).values]["date"].iloc[0].year


def version_of_sunday(u):
    return u.T[(u.T["dow"] == 6).values]["version"].iloc[0]


# ── T-13 ────────────────────────────────────────────────────────────────
def t13_unit(obs: pd.DataFrame, version: str | None, tag=None):
    o = obs if version is None else obs[obs["version"] == version]
    d = o["date"]
    F = o[(d >= T13_FIT[0]) & (d <= T13_FIT[1]) & ~in_event(d)]
    B = o[(d >= WIN19[0]) & (d <= WIN19[1])]
    E = o[(d >= WIN20[0]) & (d <= WIN20[1])]
    u = Unit(F, pd.concat([B, E]), dow=True, monitor=False)
    if tag:
        store(tag, u)
    is_e = (u.T["date"] >= WIN20[0]).values
    Bt = u.T[~is_e]
    pool = Pool(u.rT_mod[~is_e], [x.toordinal() for x in Bt["date"]], Bt["monitor"],
                [(WIN19[0].toordinal(), WIN19[1].toordinal())])
    return u, is_e, pool


def t13_ratio(obs, u, is_e, pool, seed=C.SEED):
    wE = day_weights(u.T, is_e)
    wB = day_weights(u.T, ~is_e)
    w = wE / wE.sum() - wB / wB.sum()
    delta = float(w @ u.rT)
    eff = np.where(is_e, delta, 0.0)
    rng = np.random.default_rng(seed)
    oids = np.unique(np.concatenate([u.F_oid, u.T_oid]))
    E = draw_eps(rng, [segment(obs, oids, WIN20[0], pool)], len(obs))
    raw = float(u.T[is_e]["y"].pipe(np.exp).mean() / u.T[~is_e]["y"].pipe(np.exp).mean())
    return {"ratio": r4(math.exp(delta)), "ci": ci_of(stat_draws([(u, w, eff)], E)),
            "n_days_2020": int(u.T[is_e]["date"].nunique()), "n_days_2019": int(u.T[~is_e]["date"].nunique()),
            "context_unadjusted_ratio_of_means": r4(raw), "fit": u.stats}


# ── inputs block ────────────────────────────────────────────────────────
def inputs(versions_used: list[str], first: str, last: str, pm: bool = False, pm_dates=None):
    out = [
        {"dataset": "Sentinel-5P TROPOMI L2 tropospheric NO2 column, S5P_L2__NO2____HiR version 2 (GES DISC, "
                    "C2089270961-GES_DISC), qa_value >= 0.75",
         "version": "processor " + ", ".join(sorted(set(versions_used))), "dates": [first, last],
         "url": "https://disc.gsfc.nasa.gov/datacollection/S5P_L2__NO2____HiR_2.html",
         "access": "https://opendap.earthdata.nasa.gov/collections/C2089270961-GES_DISC/ (subsets, Earthdata token)",
         "licence": "Copernicus Sentinel data, free and open (credit: contains modified Copernicus Sentinel data, "
                    "processed by KNMI/ESA; distributed by NASA GES DISC)"},
        {"dataset": "ERA5 hourly data on single levels (Copernicus Climate Change Service), reanalysis",
         "version": "ERA5 (ERA5T for the latest months), 0.25 degree, DOI 10.24381/cds.adbb2d47",
         "dates": ["2018-12-01", "2026-10-12"],
         "url": "https://cds.climate.copernicus.eu/datasets/reanalysis-era5-single-levels",
         "licence": "CC BY 4.0", "retrieved": "2026-10-22"},
        {"dataset": "DKI Jakarta boundary, geoBoundaries gbOpen IDN ADM1 (shapeISO ID-JK)",
         "version": "build 12 Dec 2023 (source OpenStreetMap via Wambacher)",
         "url": "https://www.geoboundaries.org/api/current/gbOpen/IDN/ADM1/", "licence": "ODbL 1.0"},
    ]
    if pm:
        out.append({"dataset": "US Embassy Jakarta PM2.5 (AirNow) from the OpenAQ v3 archive: Jakarta Central "
                               "(location 8637, sensor 25072) and Jakarta South (location 8320, sensor 5077558)",
                    "version": "OpenAQ v3 hourly values retrieved 2026-10-22; daily means over the local (WIB) day "
                               "with at least 18 of 24 hours",
                    "dates": pm_dates or ["2018-12-01", "2025-11-04"],
                    "url": "https://api.openaq.org/v3/locations/8637 ; https://api.openaq.org/v3/locations/8320",
                    "licence": "US Public Domain (as listed by OpenAQ)"})
    return out


def code_record() -> dict:
    import hashlib
    here = __import__("pathlib").Path(__file__)
    files = ["air_common.py", "air_checks.py", "air_tropomi_fetch.py", "air_tropomi_daily.py",
             "air_era5_fetch.py", "air_openaq_fetch.py", "air_granules.py"]
    return {f"cases/transport/pipeline/{f}": hashlib.md5((here.parent / f).read_bytes()).hexdigest()
            for f in files if (here.parent / f).exists()}


def write(cid: str, payload: dict) -> None:
    C.CHECKS.mkdir(parents=True, exist_ok=True)
    payload["code_md5"] = code_record()
    payload["computed_utc"] = now_utc()
    (C.CHECKS / f"{cid}.json").write_text(json.dumps(payload, indent=1, default=str))
    print(cid, payload["status"], payload.get("value"), payload.get("ci"), flush=True)


def strip(rec: dict) -> dict:
    return {k: v for k, v in rec.items() if k not in ("unit", "is_event", "pool", "anchor")}


# ── main ────────────────────────────────────────────────────────────────
def main() -> None:
    t, w, p = load()
    dki, info_dki = no2_table(t, w, "dki")
    ctl, info_ctl = no2_table(t, w, "control")
    first_day, last_day = str(t["date"].min()), str(t["date"].max())

    # ── T-10 ──
    years = C.POOLED_YEARS + C.APART_YEARS
    res_d = lebaran(dki, years, tag="T-10")
    res_c = lebaran(ctl, years, tag="T-10")
    per_d, pooled_d = lebaran_ratios(dki, res_d, C.POOLED_YEARS)
    per_c, pooled_c = lebaran_ratios(ctl, res_c, C.POOLED_YEARS)
    per_year, apart, ctl_years = {}, {}, {}
    for y in years:
        rec = strip(res_d[y])
        rec.update(per_d.get(y, {"ratio": None, "ci": None}))
        (per_year if y in C.POOLED_YEARS else apart)[str(y)] = rec
        rc = strip(res_c[y])
        rc.update(per_c.get(y, {"ratio": None, "ci": None}))
        ctl_years[str(y)] = rc
    below = [y for y in C.POOLED_YEARS if per_d.get(y, {}).get("ratio") is not None and per_d[y]["ratio"] < 0.90]
    unseen = [y for y in C.POOLED_YEARS if per_d.get(y, {}).get("ratio") is None]
    crit = {"pooled_at_most_0.80": None, "upper_bound_below_0.95": None,
            "years_below_0.90": len(below), "years_without_a_ratio": unseen,
            "control_at_least_0.90": None}
    status = "inconclusive"
    if pooled_d:
        crit["pooled_at_most_0.80"] = pooled_d["ratio"] <= 0.80
        crit["upper_bound_below_0.95"] = pooled_d["ci"][1] < 0.95
    if pooled_c:
        crit["control_at_least_0.90"] = pooled_c["ratio"] >= 0.90
    if pooled_d:
        if not (crit["pooled_at_most_0.80"] and crit["upper_bound_below_0.95"]):
            status = "fail"
        elif crit["control_at_least_0.90"] is False:
            status = "fail"
        elif len(below) >= 4 and crit["control_at_least_0.90"]:
            status = "pass"
        elif len(below) + len(unseen) >= 4 or crit["control_at_least_0.90"] is None:
            status = "inconclusive"
        else:
            status = "fail"
    vers = sorted({v for y in years for v in res_d[y].get("processor", [])})
    write("T-10", {
        "id": "T-10", "status": status,
        "value": pooled_d["ratio"] if pooled_d else None, "ci": pooled_d["ci"] if pooled_d else None,
        "pass_mark": "Pooled ratio at most 0.80, with the 95% upper bound below 0.95; below 0.90 in at least 4 of "
                     "the 6 years; the control box at 0.90 or higher",
        "what": "Lebaran NO2 over DKI Jakarta, H-1 to H+3, observed against the weather-predicted level; years "
                "2019 and 2022-2026 pooled, 2020 and 2021 reported apart",
        "criteria": crit, "pooled": pooled_d, "per_year": per_year, "reported_apart": apart,
        "control_box": {"box_lon_lat": list(C.CONTROL_BOX), "pooled": pooled_c, "per_year": ctl_years},
        "valid_days": {"dki": info_dki, "control": info_ctl},
        "processor_versions": vers,
        "inputs": inputs(vers, first_day, last_day),
        "notes": NOTES + [
            "Per-year ratio: exp(mean over the valid event days of log observed minus log predicted). The pooled "
            "ratio pools the valid event days of 2019 and 2022-2026. 'Below 0.90 in at least 4 of the 6 years' "
            "counts years with a ratio under 0.90; a year with no valid event day has no ratio and cannot count.",
            "Status rule fixed before computing: fail if the pooled criteria or the control fail; pass if all hold "
            "with at least 4 years below 0.90; inconclusive if the years without a ratio could have changed the "
            "count.",
            "baseline_ratio (per year) is the same ratio over the valid baseline days H-42..H-15 and H+15..H+42, a "
            "check on the weather model there (1 means unbiased); it does not enter the pass mark.",
            "2020: the fit set leaves out 10 Apr-4 Jun 2020 (an event window of M-F), so its baseline before "
            "Lebaran falls inside the restrictions and the ratio mixes Lebaran with the restrictions. 2021: the "
            "fit set includes July-August 2021 (emergency restrictions, not an event window of the spec).",
        ],
    })

    # ── T-11 ──
    end = max(dki["date"])
    u11, b11, sk11 = sundays(dki, T11_START, end, tag="T-11")
    r11 = sunday_ratio(dki, u11, b11, by=year_of_sunday)
    r11v = sunday_ratio(dki, u11, b11, by=version_of_sunday)
    u11c, b11c, sk11c = sundays(ctl, T11_START, end, tag="T-11")
    r11c = sunday_ratio(ctl, u11c, b11c)
    fits = [u.stats for u in u11]
    st11 = "pass" if (r11["ratio"] <= 0.92 and r11["ci"][1] < 0.97) else "fail"
    n_tt = len({d for u in u11 for d in u.F["date"]})
    write("T-11", {
        "id": "T-11", "status": st11, "value": r11["ratio"], "ci": r11["ci"],
        "pass_mark": "Ratio at most 0.92, with the 95% upper bound below 0.97",
        "what": "Sunday NO2 over DKI Jakarta against the level predicted from Tuesday-Thursday days with the same "
                "weather, 2019-2026",
        "criteria": {"ratio_at_most_0.92": r11["ratio"] <= 0.92, "upper_bound_below_0.97": r11["ci"][1] < 0.97},
        "n_sundays": r11["n_sundays"], "n_tuesday_thursday_days_in_fits": n_tt,
        "sundays_left_out_fit_too_small": sk11["fit_too_small"],
        "by_year_descriptive": r11["by"], "by_processor_descriptive": r11v["by"],
        "control_box_descriptive": {"box_lon_lat": list(C.CONTROL_BOX), **{k: v for k, v in r11c.items()}},
        "regression": {"windows": len(fits),
                       "n_fit_days_median": int(np.median([f["n_fit_days"] for f in fits])),
                       "r2_median": r4(float(np.median([f["r2"] for f in fits if f["r2"] is not None]))),
                       "residual_sd_log_median": r4(float(np.median([f["residual_sd_log"] for f in fits])))},
        "valid_days": {"dki": info_dki, "control": info_ctl},
        "processor_versions": sorted(set(dki[(dki["date"] >= T11_START)]["version"])),
        "inputs": inputs(sorted(set(dki["version"])), str(T11_START), str(end)),
        "notes": NOTES + [
            "T-11 applies D-T11 with each Sunday as the event and Tuesday-Thursday as the baseline: each valid "
            "Sunday is compared with the level predicted for its weather by a model fitted on the valid "
            "Tuesday-Thursday days within 120 days of it, of the same processor version, from 1 Jan 2019, outside "
            "the event windows. Day of week is the effect measured, so it is not in this model.",
            "Bootstrap blocks are calendar weeks (Monday-Sunday) holding that week's Tuesday-Thursday residuals; "
            "each draw builds one pseudo series for the whole period, so neighbouring Sundays share noise as they "
            "do in the data.",
            "Sundays and Tuesday-Thursday days inside the event windows (every Lebaran H-1..H+3, 10 Apr-4 Jun 2020) "
            "are left out. Public holidays falling on Tuesday-Thursday are kept (the spec does not remove them).",
            "by_year and by_processor and the control box are descriptive and do not enter the pass mark.",
        ],
    })

    # ── T-13 ──
    u13, is13, bl13 = t13_unit(dki, "020400", tag="T-13")
    r13 = t13_ratio(dki, u13, is13, bl13)
    u13c, is13c, bl13c = t13_unit(ctl, "020400", tag="T-13")
    r13c = t13_ratio(ctl, u13c, is13c, bl13c)
    pm_all = pm_table(p, w)
    pm_c = pm_all[pm_all["monitor"] == "central"].copy()
    pm_c["oid"] = np.arange(len(pm_c))
    pm_c = pm_c.reset_index(drop=True)
    u13p, is13p, bl13p = t13_unit(pm_c, None, tag="T-13")
    r13p = t13_ratio(pm_c, u13p, is13p, bl13p)
    ok_no2 = r13["ratio"] <= 0.75
    ok_pm = r13p["ratio"] >= 0.90
    write("T-13", {
        "id": "T-13", "status": "pass" if (ok_no2 and ok_pm) else "fail",
        "value": r13["ratio"], "ci": r13["ci"],
        "pass_mark": "NO2, 10 April-4 June 2020 against the same days of 2019 (same processor), weather-adjusted "
                     "ratio at most 0.75; US Embassy PM2.5 ratio at least 0.90",
        "criteria": {"no2_ratio_at_most_0.75": ok_no2, "pm25_ratio_at_least_0.90": ok_pm},
        "no2": r13, "pm25": r13p, "control_box_descriptive": {"box_lon_lat": list(C.CONTROL_BOX), **r13c},
        "processor_versions": ["020400"], "stream": "RPRO",
        "valid_days": {"dki": info_dki},
        "inputs": inputs(["020400"], str(T13_FIT[0]), str(WIN20[1]), pm=True,
                         pm_dates=[str(T13_FIT[0]), str(WIN20[1])]),
        "notes": NOTES + [
            "T-13 reading: the weather model is fitted on 2019, on the valid days within 120 days of the "
            "10 Apr-4 Jun 2019 window (11 Dec 2018-2 Oct 2019, processor 2.4.0, outside the event windows; the "
            "2019 window is the baseline and stays in). The ratio is exp(mean residual over the valid days of "
            "10 Apr-4 Jun 2020 minus mean residual over the valid days of 10 Apr-4 Jun 2019): 2020 against the "
            "same days of 2019, both measured against the same weather model. Bootstrap blocks: the eight 7-day "
            "blocks of the 2019 window.",
            "The windows are the spec's: the 2020 window holds Lebaran 2020 (23-27 May, travel banned) and Ramadan; "
            "the 2019 window holds Ramadan and only H-1 of Lebaran 2019 (4 Jun, which is also left out of the fit as "
            "an event window).",
            "PM2.5: weather-adjusted the same way (the check is the weather-adjusted replication; the pass mark's "
            "'US Embassy PM2.5 ratio' is read as the same weather-adjusted ratio), on all days with a Central "
            "daily mean (not only satellite-valid days). OpenAQ holds no Jakarta South record between Nov 2016 "
            "and Oct 2022, so only Jakarta Central enters T-13.",
            "context_unadjusted_ratio_of_means (window means, no weather model) is shown beside each ratio for "
            "comparison with the published numbers; it does not decide the check.",
            "The control box ratio is descriptive.",
        ],
    })

    # ── T-12 ──
    vmap = dki[["date", "version"]]
    pm_m = pm_table(p, w, versions=vmap)               # PM2.5 on satellite-valid days, with their version
    pm_days = set(pm_m["date"])
    no2_m = dki[dki["date"].isin(pm_days)].copy().reset_index(drop=True)
    no2_m["oid"] = np.arange(len(no2_m))
    leb_years = [y for y in C.POOLED_YEARS if y <= 2025]
    rl_n = lebaran(no2_m, leb_years, tag=None)
    rl_p = lebaran(pm_m, leb_years, monitor=True, tag="T-12 Lebaran")
    perl_n, pool_ln = lebaran_ratios(no2_m, rl_n, leb_years)
    perl_p, pool_lp = lebaran_ratios(pm_m, rl_p, leb_years)
    n_ev_l = pool_lp["n_event_days"] if pool_lp else 0
    u12n, b12n, _ = sundays(no2_m, T11_START, PM_LAST)
    u12p, b12p, sk12p = sundays(pm_m, T11_START, PM_LAST, monitor=True, tag="T-12 Sunday")
    # keep the Sundays present in both pollutants' units
    s_n = {u.T[(u.T["dow"] == 6).values]["date"].iloc[0] for u in u12n}
    s_p = {u.T[(u.T["dow"] == 6).values]["date"].iloc[0] for u in u12p}
    both = s_n & s_p
    u12n = [u for u in u12n if u.T[(u.T["dow"] == 6).values]["date"].iloc[0] in both]
    u12p = [u for u in u12p if u.T[(u.T["dow"] == 6).values]["date"].iloc[0] in both]
    parts = {}
    for name, n_ev, rn, rp in (
            ("lebaran", n_ev_l, pool_ln, pool_lp),
            ("sunday", len(both), sunday_ratio(no2_m, u12n, b12n) if both else None,
             sunday_ratio(pm_m, u12p, b12p) if both else None)):
        rec = {"event_days_with_pm25": n_ev, "no2": rn, "pm25": rp}
        if n_ev < 10 or rn is None or rp is None:
            rec["status"] = "not_run"
            rec["reason"] = f"{n_ev} event days have PM2.5 (fewer than 10)"
        else:
            fall_n, fall_p = 1 - rn["ratio"], 1 - rp["ratio"]
            rec["no2_fall"], rec["pm25_fall"] = r4(fall_n), r4(fall_p)
            if fall_n <= 0:
                rec["status"] = "inconclusive"
                rec["reason"] = "NO2 did not fall on these days, so 'less than half of NO2's fall' has no meaning"
            else:
                rec["fall_ratio_pm25_to_no2"] = r4(fall_p / fall_n)
                rec["status"] = "pass" if fall_p < 0.5 * fall_n else "fail"
        parts[name] = rec
    st = [r["status"] for r in parts.values()]
    if "fail" in st:
        st12 = "fail"
    elif all(s == "not_run" for s in st):
        st12 = "not_run"
    elif "inconclusive" in st:
        st12 = "inconclusive"
    else:
        st12 = "pass"
    ran = [r for r in parts.values() if "fall_ratio_pm25_to_no2" in r]
    write("T-12", {
        "id": "T-12", "status": st12,
        "value": max(r["fall_ratio_pm25_to_no2"] for r in ran) if ran else None, "ci": None,
        "pass_mark": "Its fall less than half of NO2's. Not run if fewer than 10 event days have PM2.5",
        "what": "Weather-adjusted PM2.5 (US Embassy) on the T-10 and T-11 days, against NO2 on the same days",
        "parts": parts,
        "per_year_lebaran": {str(y): {"no2": perl_n.get(y), "pm25": perl_p.get(y),
                                      "pm25_fit": rl_p[y].get("fit"), "valid_event_days": rl_p[y].get("valid_event_days")}
                             for y in leb_years},
        "sundays_left_out_fit_too_small": sk12p["fit_too_small"],
        "processor_versions": sorted(set(pm_m["version"])),
        "inputs": inputs(sorted(set(pm_m["version"])), str(min(pm_m["date"])), str(max(pm_m["date"])), pm=True),
        "notes": NOTES + [
            "T-12 reading, fixed before computing: two parts. Lebaran: the T-10 days (valid satellite days of 2019 "
            "and 2022-2025; the PM2.5 record ends in 2025) that also have a PM2.5 daily mean. Sunday: the T-11 days "
            "(valid Sundays and Tuesday-Thursday days, 2019 to 4 Nov 2025) that also have one. On exactly those "
            "days both NO2 and PM2.5 are re-measured with the same method (weather model refitted on the same "
            "days), and a part passes when PM2.5's fall (1 minus its ratio) is less than half of NO2's fall.",
            "'Fewer than 10 event days' is applied to each part (event days: Lebaran H-1..H+3 days, or Sundays, that "
            "have PM2.5). The check passes if every part that runs passes, fails if any part fails, is inconclusive "
            "if a part's NO2 does not fall, and is not run if no part can run.",
            "value is the larger of the parts' ratios of falls (PM2.5's fall divided by NO2's fall); the pass mark "
            "is a value below 0.5 in each part. Each pollutant's own ratio carries its bootstrap bounds; ci is null.",
            "PM2.5 enters as monitor-days with a monitor term in the weather model when both monitors are in a fit "
            "set; each day weighs the same however many monitors report. OpenAQ holds Jakarta South only from "
            "3 Oct 2022 and Jakarta Central only to 9 Apr 2025.",
        ],
    })

    # ── M-F ──
    write_mf(dki, ctl, pm_all, info_dki, info_ctl)


def write_mf(dki, ctl, pm_all, info_dki, info_ctl) -> None:
    t = pd.read_csv(C.WORK / "tropomi_daily.csv", dtype={"processor": str, "orbits": str, "stream": str})
    w = pd.read_csv(C.WORK / "era5_daily.csv")
    recs = []
    for area in ("dki", "control"):
        d = t[t["area"] == area].merge(w[w["area"] == area].drop(columns="area"), on="date", how="left")
        mon = "satellite" if area == "dki" else "satellite-control"
        for r in d.itertuples(index=False):
            pr = PRED.get((r.date, mon), {})
            recs.append({"date": r.date, "area": area, "processor": r.processor, "stream": r.stream,
                         "orbits": r.n_orbits, "overpass_utc": r.overpass_utc,
                         "valid_fraction": r4(r.valid_fraction), "counts": bool(r.valid_fraction >= C.COVER_MIN),
                         "no2_umol_m2": r4(r.no2_mean),
                         "wind_speed_ms": r4(r.wind_speed), "wind_from_deg": r4(r.wind_from_deg),
                         "wind_sector": SECTORS[int(r.sector)] if pd.notna(r.sector) else None,
                         "blh_m": r4(r.blh), "ssr_wm2": r4(r.ssr), "rain24_mm": r4(r.rain24),
                         "predicted_no2_umol_m2": pr})
    pm = []
    for r in pm_all.itertuples(index=False):
        pm.append({"date": str(r.date), "monitor": r.monitor, "pm25_ugm3": r4(r.pm25), "hours": int(r.hours),
                   "predicted_pm25_ugm3": PRED.get((str(r.date), r.monitor), {})})
    C.MEAS.mkdir(parents=True, exist_ok=True)
    out = {"id": "M-F", "what": "The air when traffic stops: daily tropospheric NO2 over DKI Jakarta and the "
                                "Suralaya-Cilegon control box, ERA5 weather at 06 UTC, US Embassy PM2.5 daily means, "
                                "and the weather-predicted levels used by T-10, T-11, T-12 and T-13",
           "units": {"no2_umol_m2": "tropospheric NO2 column, micromol per square metre (mean over the valid cells)",
                     "valid_fraction": "share of the area's 0.0025-degree cells with a valid pixel (qa >= 0.75)",
                     "pm25_ugm3": "daily mean over the local (WIB) day, at least 18 hourly values",
                     "predicted": "exp of the weather model's prediction (fit days: fitted value)"},
           "control_box_lon_lat": list(C.CONTROL_BOX), "valid_days": {"dki": info_dki, "control": info_ctl},
           "notes": NOTES, "computed_utc": now_utc(), "daily": recs, "pm25_daily": pm}
    (C.MEAS / "M-F.json").write_text(json.dumps(out, default=str))
    print("M-F", len(recs), "satellite rows,", len(pm), "PM2.5 rows", flush=True)


if __name__ == "__main__":
    main()
