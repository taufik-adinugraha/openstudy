"""The rains' start per unit and season: each country's own rule, and BMKG's in every region.

A measurement. For every unit and season it writes the date the rule is first met, or why there
is none:
  onset              met, on final data only
  onset_provisional  met, but the days it rests on include preliminary CHIRPS
  censored           not met by the end of the search window
  not_yet            the season is under way and the rule is not met on the data so far
  undetermined       a day the rule needs is missing inside the record
Rules and their sources: onset_rules.RULES. Search windows: config.SEARCH_WINDOW (PAGASA's rule
carries its own, May-July). Seasons are labelled by the year the search starts: in the north the
calendar year; in Java the season starting 1 August (2023 = 2023/24).

Java's BMKG onsets 1981/82-2025/26 are el-nino-rice's data/onset.parquet, reused as they are
(source = 'el-nino-rice'); only the season under way is computed here, from the same pentads.
Nothing here compares onset with anything.

Writes data/onset/onset.parquet (one row per unit, season, rule and variant) and onset.json.
"""

from __future__ import annotations

import datetime as dt
import json

import numpy as np
import pandas as pd

from config import COMMON_RULE, COUNTRY_RULE, DATA, EL_NINO, NEW_REGIONS, REGIONS, SEARCH_WINDOW
from onset_rules import RULES
from series import daily_cubes, weights

OUT = DATA / "onset"
DAS_DAY = (1, 11, 21)
AHEAD = {"vn_south": 30, "pagasa": 4, "tmd_station": 4, "tmd": 2}     # days past the start a rule reads


# ── rolling helpers on (T, n) arrays; NaN = unknown, and anything past the end is unknown ────
def rsum(P: np.ndarray, a: int, b: int) -> tuple[np.ndarray, np.ndarray]:
    """S[d] = sum of P[d+a .. d+b]; known[d] = every one of those days exists and is finite."""
    T = P.shape[0]
    ok = np.isfinite(P)
    c = np.vstack([np.zeros((1,) + P.shape[1:]), np.cumsum(np.where(ok, P, 0.0), axis=0)])
    k = np.vstack([np.zeros((1,) + P.shape[1:]), np.cumsum(ok, axis=0)])
    d = np.arange(T)
    lo, hi = d + a, d + b + 1
    inside = hi <= T
    lo_c, hi_c = np.clip(lo, 0, T), np.clip(hi, 0, T)
    s = c[hi_c] - c[lo_c]
    known = ((k[hi_c] - k[lo_c]) == (b - a + 1)) & inside[:, None]
    return s, known


def rcount(M: np.ndarray, known_day: np.ndarray, a: int, b: int) -> tuple[np.ndarray, np.ndarray]:
    return rsum(np.where(known_day, M.astype(float), np.nan), a, b)


def dry_violation(P: np.ndarray, wet_mm: float, a: int, b: int, k_max: int) -> tuple[np.ndarray, np.ndarray]:
    """True where d+a..d+b holds a run of more than k_max consecutive dry days (inside the window)."""
    T = P.shape[0]
    dry = np.isfinite(P) & (P <= wet_mm)
    run = np.zeros(P.shape)
    for t in range(T):
        run[t] = np.where(dry[t], (run[t - 1] if t else 0) + 1, 0)
    bad = (run >= k_max + 1).astype(float)
    viol, _ = rsum(bad, a + k_max, b)
    _, known = rsum(P, a, b)
    return viol > 0, known


def daily_conditions(rule: str, P: np.ndarray) -> dict[str, tuple[np.ndarray, np.ndarray]]:
    """{name: (condition, known)} for every start day d of P (T x n)."""
    r = RULES["tmd" if rule == "tmd_station" else rule]["params"]
    fin = np.isfinite(P)
    if rule == "vn_south":
        wet = fin & (P > r["wet_mm"])
        c1, c2 = r["c1"], r["c2"]
        s5, k5 = rsum(P, 0, c1["window"] - 1)
        w_rest, _ = rcount(wet, fin, 1, c1["window"] - 1)
        v1, kv1 = dry_violation(P, r["wet_mm"], *c1["look"], c1["dry_run_max"])
        cond1 = wet & (s5 > c1["total_mm"]) & (w_rest >= c1["wet_in_rest"]) & ~v1
        known1 = k5 & kv1
        s10, k10 = rsum(P, *c2["window"])
        w10, _ = rcount(wet, fin, *c2["window"])
        v2, kv2 = dry_violation(P, r["wet_mm"], *c2["look"], c2["dry_run_max"])
        cond2 = fin & (P > c2["start_mm"]) & (s10 > c2["total_mm"]) & (w10 >= c2["wet_days"]) & ~v2
        known2 = fin & k10 & kv2
        return {"c1": (cond1, known1), "c2": (cond2, known2),
                "either": (cond1 | cond2, (known1 & known2) | (cond1 & known1) | (cond2 & known2))}
    if rule == "pagasa":
        s5, k5 = rsum(P, 0, r["window"] - 1)
        ge = fin & (P >= r["consec_mm"])
        run3, _ = rcount(ge, fin, 0, r["consec_days"] - 1)
        c3 = run3 >= r["consec_days"]                                   # 3 consecutive days from t
        any3, _ = rcount(c3, np.ones_like(c3, bool), 0, r["window"] - r["consec_days"])
        return {"rule": ((s5 >= r["total_mm"]) & (any3 > 0), k5)}
    if rule == "tmd_station":
        st = r["station"]
        s5, k5 = rsum(P, 0, st["window"] - 1)
        heavy, _ = rcount(fin & (P > st["heavy_mm"]), fin, 0, st["window"] - 1)
        return {"rule": ((s5 >= st["total_mm"]) & (heavy >= st["heavy_days"]), k5)}
    raise KeyError(rule)


def first_hit(cond: np.ndarray, known: np.ndarray, lo: int, hi: int, last_day: int, ahead: int):
    """Per column: (status, index of the first start meeting the rule, n). A start is unknown when a
    step it needs is missing; if that is because the record ends (the start plus the rule's
    look-ahead passes the last step on record) the season is 'not_yet', else 'undetermined'."""
    c, k = cond[lo:hi + 1], known[lo:hi + 1]
    n = c.shape[1]
    hit = np.where((c & k).any(0), (c & k).argmax(0), -1)
    unk = np.where((~k).any(0), (~k).argmax(0), -1)
    status = np.where(hit >= 0, "onset", "censored").astype(object)
    blocked = (unk >= 0) & ((hit < 0) | (unk < hit))
    status[blocked] = "undetermined"
    idx = np.where(hit >= 0, hit + lo, -1)
    idx[blocked] = -1
    # an unknown caused by the end of the record is 'not_yet', not 'undetermined'
    future = blocked & (lo + unk + ahead > last_day)
    status[future] = "not_yet"
    return status, idx, n


def window(region: str, season: int, rule: str) -> tuple[dt.date, dt.date]:
    hemi = REGIONS[region]["hemisphere"]
    if rule == "pagasa":
        s, e = RULES["pagasa"]["params"]["search"]
    else:
        s, e = SEARCH_WINDOW[hemi]
    y0 = season
    y1 = season + 1 if hemi == "S" else season
    return dt.date(y0, *map(int, s.split("-"))), dt.date(y1, *map(int, e.split("-")))


# ── BMKG on dasarian ─────────────────────────────────────────────────────────────────────
def bmkg(region: str, d: pd.DataFrame, seasons) -> pd.DataFrame:
    p = RULES["bmkg"]["params"]
    d = d[d["region"] == region]
    t = d[["year", "month", "das"]].drop_duplicates().sort_values(["year", "month", "das"]).reset_index(drop=True)
    t["i"] = np.arange(len(t))
    d = d.merge(t, on=["year", "month", "das"])
    V = d.pivot(index="i", columns="unit_id", values="mm").sort_index()
    PRE = d.pivot(index="i", columns="unit_id", values="source").sort_index().eq("prelim")
    units, V, PRE = list(V.columns), V.to_numpy(), PRE.to_numpy()
    # pad two dasarian of 'unknown' so the rule's look-ahead past the record is unknown
    V = np.vstack([V, np.full((p["following"] + 1, V.shape[1]), np.nan)])
    ok = np.isfinite(V)
    cond = np.ones(V.shape, bool)
    known = np.ones(V.shape, bool)
    for j in range(p["following"] + 1):
        sh = np.vstack([V[j:], np.full((j, V.shape[1]), np.nan)])
        cond &= np.nan_to_num(sh, nan=-1) >= p["dasarian_mm"]
        known &= np.isfinite(sh)
    pre3 = np.zeros(V.shape, bool)
    PRE = np.vstack([PRE, np.zeros((p["following"] + 1, PRE.shape[1]), bool)])
    for j in range(p["following"] + 1):
        pre3 |= np.vstack([PRE[j:], np.zeros((j, PRE.shape[1]), bool)])
    key = {(r.year, r.month, r.das): r.i for r in t.itertuples()}
    rows = []
    for s in seasons:
        w0, w1 = window(region, s, "bmkg")
        lo = key.get((w0.year, w0.month, 1))
        hi = key.get((w1.year, w1.month, 3))
        if lo is None:
            continue
        if hi is None:
            hi = len(t) + p["following"]                  # the window runs past the record
        status, idx, _ = first_hit(cond, known, lo, hi, len(t) - 1, p["following"])
        for u, st, i in zip(units, status, idx):
            row = {"region": region, "unit_id": u, "season": s, "rule": "bmkg", "variant": "area_mean",
                   "window_start": w0, "status": st}
            if st == "onset":
                yy, mm, dd = t.loc[i, ["year", "month", "das"]]
                date = dt.date(int(yy), int(mm), DAS_DAY[int(dd) - 1])
                row.update(onset_date=date, days_from_window_start=(date - w0).days,
                           prelim_used=bool(pre3[i, units.index(u)]))
                if row["prelim_used"]:
                    row["status"] = "onset_provisional"
            rows.append(row)
    return pd.DataFrame(rows)


def java_reused() -> pd.DataFrame:
    on = pd.read_parquet(EL_NINO / "onset.parquet")
    on = on[on["java"]].copy()
    # only this case's Java units (boundaries.java_units drops the reservoir and forest polygons)
    keep = set(pd.read_parquet(DATA / "unit_summary.parquet").query("region == 'java'")["unit_id"])
    on = on[("java:" + on["bps_code"].astype(str)).isin(keep)]
    out = pd.DataFrame({"region": "java", "unit_id": "java:" + on["bps_code"].astype(str), "season": on["season"],
                        "rule": "bmkg", "variant": "area_mean", "status": on["status"],
                        "onset_date": pd.to_datetime(on.get("onset_date")).dt.date,
                        "days_from_window_start": on.get("onset_days"), "prelim_used": False,
                        "source": "el-nino-rice"})
    out["window_start"] = [dt.date(int(s), 8, 1) for s in out["season"]]
    cens = out["status"] == "censored"                               # el-nino places censored at 1 April
    out.loc[cens, "onset_date"] = None
    out.loc[cens, "days_from_window_start"] = np.nan
    return out


# ── daily rules ──────────────────────────────────────────────────────────────────────────
def year_matrix(region: str, daily: pd.DataFrame, y: int, units: list[str]):
    g = daily[(daily["region"] == region) & (daily["date"].dt.year == y)]
    days = pd.date_range(dt.date(y, 1, 1), dt.date(y, 12, 31), freq="D")
    P = g.pivot(index="date", columns="unit_id", values="mm").reindex(index=days, columns=units)
    PRE = g.pivot(index="date", columns="unit_id", values="source").reindex(index=days, columns=units).eq("prelim")
    return days, P.to_numpy(dtype=float), PRE.to_numpy()


def emit(region, units, s, rule, variant, w0, status, idx, days, pre_any, criterion=None):
    rows = []
    for j, (u, st, i) in enumerate(zip(units, status, idx)):
        row = {"region": region, "unit_id": u, "season": s, "rule": rule, "variant": variant,
               "window_start": w0, "status": st, "criterion": criterion}
        if st == "onset":
            date = days[i].date()
            row.update(onset_date=date, days_from_window_start=(date - w0).days, prelim_used=bool(pre_any[i, j]))
            if row["prelim_used"]:
                row["status"] = "onset_provisional"
        rows.append(row)
    return rows


def lookahead_prelim(PRE: np.ndarray, span: int) -> np.ndarray:
    """Whether any day from d to d+span (or to the end of the year) is preliminary."""
    out, _ = rsum(PRE.astype(float), 0, span)
    return out > 0


def area_mean_rules(region: str, rule: str, daily: pd.DataFrame, units: list[str], seasons) -> list[dict]:
    rows = []
    for s in seasons:
        days, P, PRE = year_matrix(region, daily, s, units)
        if not np.isfinite(P).any():
            continue                                                  # no rain on record for this year
        last = int(np.flatnonzero(np.isfinite(P).any(1)).max())
        w0, w1 = window(region, s, rule)
        lo, hi = (w0 - days[0].date()).days, (w1 - days[0].date()).days
        for name, (cond, known) in daily_conditions(rule, P).items():
            st, idx, _ = first_hit(cond, known, lo, hi, last, AHEAD[rule])
            pre = lookahead_prelim(PRE, AHEAD[rule])
            rows += emit(region, units, s, "tmd" if rule == "tmd_station" else rule,
                         "station_on_area_mean" if rule == "tmd_station" else "area_mean", w0, st, idx, days, pre,
                         criterion=None if name in ("rule", "either") else name)
    return rows


def cell_rules(region: str, rule: str, seasons) -> list[dict]:
    """The spatial reading: shares of the unit's cells (weights as the area mean)."""
    ids, rr, cc, w1, _ = weights(region)
    # FINAL daily cubes only. Fixed 2026-09-25 (phase B, after the first check run): daily_cubes()
    # yields the final years and then the preliminary ones under the same year, and the dict let the
    # preliminary 2026 cube (September only) replace the final 2026 cube, so every cell-share onset
    # of the season under way came out 'not_yet' or 'undetermined'. Preliminary days still fill
    # only what the final record lacks, below. Seasons before 2026 were never affected.
    cubes = {y: c for y, c, src in daily_cubes(region) if src == "final"}
    rows = []
    for s in seasons:
        final = cubes.get(s)
        if final is None:
            continue
        X = final[:, rr, cc].astype(float)                               # T x cells
        pre = np.zeros(X.shape[0], bool)
        pf = DATA / "chirps_prelim" / region / f"daily_{s}.npz"
        if pf.exists():
            Xp = np.load(pf)["rain"][:, rr, cc].astype(float)
            fill = ~np.isfinite(X).any(1) & np.isfinite(Xp).any(1)
            X[fill] = Xp[fill]
            pre = fill
        days = pd.date_range(dt.date(s, 1, 1), periods=X.shape[0], freq="D")
        last = int(np.flatnonzero(np.isfinite(X).any(1)).max())
        live = np.isfinite(X).any(0)                                    # cells that are ever land
        W = w1[:, live]
        X = X[:, live]
        W = W / np.where(W.sum(1, keepdims=True) > 0, W.sum(1, keepdims=True), 1)
        w0, w_end = window(region, s, rule)
        lo, hi = (w0 - days[0].date()).days, (w_end - days[0].date()).days
        dayknown = np.isfinite(X).any(1)
        pre_any = lookahead_prelim(np.repeat(pre[:, None], len(ids), 1), AHEAD[rule])
        if rule == "tmd":
            p = RULES["tmd"]["params"]
            share = (np.where(np.isfinite(X), X >= p["wet_mm"], 0).astype(float)) @ W.T         # T x units
            known_day = np.repeat(dayknown[:, None], len(ids), 1)
            ok = share > p["share"]
            cnt, k = rcount(ok, known_day, 0, p["days"] - 1)
            st, idx, _ = first_hit(cnt >= p["days"], k, lo, hi, last, AHEAD["tmd"])
        elif rule == "pagasa":
            cond, known = daily_conditions("pagasa", X)["rule"]
            share = cond.astype(float) @ W.T
            k = np.repeat(known.all(1)[:, None], len(ids), 1)
            st, idx, _ = first_hit(share > RULES["pagasa"]["params"]["cells_share"], k, lo, hi, last, AHEAD["pagasa"])
        elif rule == "vn_south":
            cond, known = daily_conditions("vn_south", X)["either"]
            st_c, idx_c, _ = first_hit(cond, known, lo, hi, last, AHEAD["vn_south"])   # each cell's own onset
            T = X.shape[0]
            reached = np.zeros((T, X.shape[1]))
            for j, i in enumerate(idx_c):
                if i >= 0:
                    reached[i:, j] = 1.0
            share = reached @ W.T
            k = np.ones(share.shape, bool)
            k[last + 1:] = False
            st, idx, _ = first_hit(share >= RULES["vn_south"]["params"]["cells_share"], k, lo, hi, last, 0)
        else:
            raise KeyError(rule)
        rows += emit(region, ids, s, rule, "cells", w0, st, idx, days, pre_any)
    return rows


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    das = pd.read_parquet(DATA / "series" / "dasarian.parquet")
    daily = pd.read_parquet(DATA / "series" / "daily.parquet")
    daily["date"] = pd.to_datetime(daily["date"])
    parts = []
    # Java: el-nino's table for the finished seasons, this case's for the one under way
    j = java_reused()
    parts.append(j)
    cur = bmkg("java", das, [int(j["season"].max()) + 1])
    cur["source"] = "rice-asean"
    parts.append(cur)
    for region in NEW_REGIONS:
        seasons = sorted(das.loc[das["region"] == region, "year"].unique().tolist())
        b = bmkg(region, das, seasons)
        b["source"] = "rice-asean"
        parts.append(b)
        rule = COUNTRY_RULE[region]
        if rule is None:
            print(f"  {region}: common rule only (no national rule published)", flush=True)
            continue
        units = sorted(daily.loc[daily["region"] == region, "unit_id"].unique())
        rows = []
        if "area_mean" in RULES[rule]["variants"]:
            rows += area_mean_rules(region, rule, daily, units, seasons)
        if rule == "tmd":
            rows += area_mean_rules(region, "tmd_station", daily, units, seasons)
        rows += cell_rules(region, rule, seasons)
        r = pd.DataFrame(rows)
        r["source"] = "rice-asean"
        parts.append(r)
        print(f"  {region}: {rule} {r.groupby(['variant', 'status'], dropna=False).size().to_dict()}", flush=True)
    on = pd.concat(parts, ignore_index=True)
    on["country_rule"] = on["region"].map(COUNTRY_RULE)
    on["is_common_rule"] = on["rule"] == COMMON_RULE
    on.to_parquet(OUT / "onset.parquet", index=False)
    summ = {}
    for (reg, rule, var, crit), g in on.groupby(["region", "rule", "variant", on["criterion"].fillna("-")]):
        summ[f"{reg}|{rule}|{var}|{crit}"] = {"units": int(g["unit_id"].nunique()),
                                              "seasons": [int(g["season"].min()), int(g["season"].max())],
                                              "status": g["status"].value_counts().to_dict()}
    (OUT / "onset.json").write_text(json.dumps({"tables": summ, "rules": {k: {kk: v.get(kk) for kk in
                                                ("country", "agency", "rule", "source", "dropped", "confidence", "note")}
                                                for k, v in RULES.items()}}, indent=1, ensure_ascii=False, default=str))
    print(f"  {len(on)} rows")


if __name__ == "__main__":
    main()
