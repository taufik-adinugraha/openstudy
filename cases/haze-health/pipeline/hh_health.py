"""Health checks: smoke weeks, smoke windows, placebo provinces, pre-season tests, Q3-1..Q3-3, Q4-1, Q4-2, Q5-1,
Q5-2 (spec "Smoke weeks, windows and placebo provinces", "Health records", "Questions 3 and 4", "Question 5").

SKDR counts enter as year-to-date tables: ytd[year][n][province] = the count report Mn carries (data to week
n-1). A window's count over data weeks a..b is YTD(M(b+1)) - YTD(M(a)); a week's count is M(w+1) - M(w). The order
of scoring writes the smoke weeks, pre-season tests and placebo lists to file before any SKDR count is read.

Readings applied here:
- a province's daily series is the population-weighted mean of its regencies, and its smoke-driven days use the
  quiet-year median of that series, computed as for a regency;
- the edge rule moves W_p's edges, and the moved window is W_p from then on (O_p, E_p, G-6 (b) and (c), the
  placebo filter, Q3-3's weeks);
- Q3-3's no-fire-year floor maps W_p's week numbers onto each quiet year's epi-week calendar;
- Q3-3 is undecidable when P (after its floor) is not positive, since M / P has no meaning then;
- Q4-2's interval resamples the fit's residuals in 4-week moving blocks within each year (the design stays fixed),
  with the same draws for the three illnesses.
"""
from __future__ import annotations

import math
from collections import defaultdict
from datetime import date

import numpy as np

import hh_common as c
from hh_gates import block_indices, pct, spearman

UNDECIDABLE = "undecidable"


# ════════════════════════════════════════════════════════════════════════════════════════════════════════════
# Smoke weeks, windows, placebos, pre-season (written to file before any count is read)
# ════════════════════════════════════════════════════════════════════════════════════════════════════════════
def smoke_weeks(sd_days: set[date], week_days: dict[int, list[date]], weeks: list[int]) -> list[int]:
    """Data weeks with at least 2 smoke-driven days above 55 in the province's daily series."""
    return [w for w in weeks if sum(d in sd_days for d in week_days[w]) >= c.Q31["smoke_days"]]


def smoke_window(sw: list[int]) -> tuple[int, int] | None:
    return (min(sw), max(sw)) if sw else None


def placebo_provinces(all_provs: list[str], smoke_weeks_by_product: dict[str, dict[str, list[int]]]) -> list[str]:
    """Outside Kemenkes's seven, not South Papua, not excluded in the provinces file, and no smoke week among 2026's
    season data weeks in any product eligible for 2026 that has a smoke excess."""
    seven, excl = set(c.kemenkes_seven()), set(c.placebo_excluded())
    out = []
    for p in all_provs:
        if p in seven or p == c.SOUTH_PAPUA or p in excl:
            continue
        if any(sw.get(p) for sw in smoke_weeks_by_product.values()):
            continue
        out.append(p)
    return out


def placebos_for(p_window_days_2025: list[date], placebos: list[str], sd_2025: dict[str, set]) -> list[str]:
    """Placebo provinces that also show no smoke-driven day above 55 in 2025 within W_p's data weeks (central
    product)."""
    return [q for q in placebos if not any(d in sd_2025.get(q, set()) for d in p_window_days_2025)]


def pre_season_smoky(plain_days_by_year: dict[int, set[date]], week_days_by_year: dict[int, dict[int, list[date]]]
                     ) -> bool:
    """Smoky if, in 2025 or 2026, any of data weeks 1-24 (Amendment 5) has at least 2 days above 55 (plain days) in the
    central product."""
    lo, hi = c.Q31["pre_weeks"]
    for y in (c.BASELINE_YEAR, 2026):
        for w in range(lo, hi + 1):
            if sum(d in plain_days_by_year.get(y, set()) for d in week_days_by_year[y][w]) >= c.Q31["smoke_days"]:
                return True
    return False


# ════════════════════════════════════════════════════════════════════════════════════════════════════════════
# Counts from the year-to-date tables
# ════════════════════════════════════════════════════════════════════════════════════════════════════════════
def window_count(ytd: dict, year: int, p: str, a: int, b: int) -> float:
    try:
        return float(ytd[year][b + 1][p]) - float(ytd[year][a][p])
    except (KeyError, TypeError, ValueError):
        return math.nan


def week_count(ytd: dict, year: int, p: str, w: int) -> float:
    return window_count(ytd, year, p, w, w)


def pre_ratio(ytd: dict, p: str) -> float:
    """R_p = p's 2026 count over its 2025 count in data weeks 1-24, the year to date at report M25 (Amendment 5)."""
    num, den = pre_count(ytd, 2026, p), pre_count(ytd, c.BASELINE_YEAR, p)
    return num / den if math.isfinite(den) and den > 0 else math.nan


def pre_count(ytd: dict, year: int, p: str) -> float:
    """The year to date at report M25. An illness whose M25 is missing in a year (2026's M25 has no diarrhoea page)
    takes the midpoint of M24's and M26's (Amendment 5)."""
    n = c.Q31["pre_report"]
    y = ytd.get(year, {})
    got = [y.get(k, {}).get(p) for k in ((n,) if n in y else (n - 1, n + 1))]
    return math.nan if any(v is None for v in got) else float(np.mean(got))


def later_ratio(ytd: dict, p: str) -> float:
    """The sensitivity's R: data weeks 25-27 (YTD(M28) - YTD(M25)); it decides nothing."""
    a, b = c.Q31["sens_reports"]
    num, den = window_count(ytd, 2026, p, a, b - 1), window_count(ytd, c.BASELINE_YEAR, p, a, b - 1)
    return num / den if math.isfinite(den) and den > 0 else math.nan


# ════════════════════════════════════════════════════════════════════════════════════════════════════════════
# Q3-1 and Q3-2
# ════════════════════════════════════════════════════════════════════════════════════════════════════════════
def province_ratios(ytd: dict, provinces: dict[str, dict], min_expected: float = 0.0) -> dict:
    """provinces: p -> {'a', 'b' (the moved window), 'smoky' (pre-season), 'placebos' (placebos for p)}.
    Returns per province: O, E, R used, ratio, the placebo ratios, P95 and the excess range."""
    out = {}
    for p, spec in provinces.items():
        a, b = spec["a"], spec["b"]
        rq = {q: pre_ratio(ytd, q) for q in spec["placebos"]}
        qr = {}
        for q in spec["placebos"]:
            o_q, base_q = window_count(ytd, 2026, q, a, b), window_count(ytd, c.BASELINE_YEAR, q, a, b)
            if all(math.isfinite(v) for v in (o_q, base_q, rq[q])) and base_q * rq[q] > 0:
                qr[q] = o_q / (base_q * rq[q])
        med_rq = float(np.median([v for v in rq.values() if math.isfinite(v)])) \
            if any(math.isfinite(v) for v in rq.values()) else math.nan
        r_p = med_rq if spec["smoky"] else pre_ratio(ytd, p)
        o_p, base_p = window_count(ytd, 2026, p, a, b), window_count(ytd, c.BASELINE_YEAR, p, a, b)
        e_p = base_p * r_p
        rec = {"O": o_p, "E": e_p, "R_used": r_p, "R_own": pre_ratio(ytd, p), "smoky_pre_season": spec["smoky"],
               "placebo_R_median": med_rq, "n_placebos": len(qr), "placebo_ratios": qr,
               "P95": float(np.percentile(list(qr.values()), c.Q31["pct"])) if qr else math.nan,
               "placebo_ratio_median": float(np.median(list(qr.values()))) if qr else math.nan}
        rec["ratio"] = o_p / e_p if e_p and math.isfinite(e_p) and e_p > 0 else math.nan
        rec["excess_range"] = (o_p - base_p * r_p, o_p - base_p * med_rq)
        rec["excess_R1_sensitivity"] = o_p - base_p
        r_l = later_ratio(ytd, p)
        rec["R_weeks_25_27_sensitivity"], rec["excess_R_weeks_25_27_sensitivity"] = r_l, o_p - base_p * r_l
        rec["left_out"] = (len(qr) < c.Q31["min_placebos"] or not math.isfinite(rec["ratio"])
                           or (min_expected and not (math.isfinite(e_p) and e_p >= min_expected)))
        out[p] = rec
    return out


def q3_1(ratios: dict) -> dict:
    """The smoke weeks carried extra ISPA: ratio_p > P95_p in at least 4 provinces. A province with fewer than 10
    placebos is left out; undecidable if fewer than 4 provinces remain."""
    kept = {p: r for p, r in ratios.items() if not r["left_out"]}
    if len(kept) < c.Q31["min_provinces"]:
        return {"status": UNDECIDABLE, "provinces": ratios, "why": "fewer than 4 provinces remain"}
    above = [p for p, r in kept.items() if r["ratio"] > r["P95"]]
    st = "the smoke weeks carried extra ISPA" if len(above) >= c.Q31["min_provinces"] else \
        "not clearly more than without smoke"
    return {"status": st, "above": above, "n_kept": len(kept), "provinces": ratios}


def q3_2_control(ratios: dict, readable: bool = True) -> dict:
    """One control: provinces with E_p under 20 are left out (as are those Q3-1 leaves out). Rose: above P95 in at
    least 4 of the provinces left; quiet: at least 4 left and fewer than 4 above; undecidable otherwise."""
    if not readable:
        return {"status": UNDECIDABLE, "why": "counts cannot be read"}
    kept = {p: r for p, r in ratios.items() if not r["left_out"]}
    if len(kept) < c.Q32["min_provinces"]:
        return {"status": UNDECIDABLE, "why": "fewer than 4 provinces left", "provinces": ratios}
    above = [p for p, r in kept.items() if r["ratio"] > r["P95"]]
    return {"status": "rose" if len(above) >= c.Q32["min_provinces"] else "quiet", "above": above,
            "n_left": len(kept), "provinces": ratios}


def q3_2_effect(q31_status: str, diarrhoea: dict, bites: dict) -> dict:
    """Q3-1's 'carried extra ISPA' stands only if no control rose and at least one is quiet."""
    s = {"diarrhoea": diarrhoea["status"], "animal bites": bites["status"]}
    if q31_status != "the smoke weeks carried extra ISPA":
        return {"q3_1_final": q31_status, "controls": s}
    if "rose" in s.values():
        fin = "recorded ISPA rose; we cannot separate the smoke from more reporting"
    elif all(v == UNDECIDABLE for v in s.values()):
        fin = "recorded ISPA rose; the controls could not be read"
    elif "quiet" in s.values():
        fin = q31_status
    else:
        fin = "recorded ISPA rose; the controls could not be read"
    named = [k for k, v in s.items() if v == UNDECIDABLE] if fin == q31_status else []
    return {"q3_1_final": fin, "controls": s, "undecidable_control_named": named}


# ════════════════════════════════════════════════════════════════════════════════════════════════════════════
# Q3-3: is the extra what the literature predicts?
# ════════════════════════════════════════════════════════════════════════════════════════════════════════════
def predicted(e2025_week: dict[str, dict[int, float]], r_used: dict[str, float], s_week: dict[str, dict[int, float]],
              weeks: dict[str, list[int]], rr10: float) -> tuple[float, int, int]:
    """P = sum over provinces and W_p's weeks of E_pw x (exp(beta s_pw) - 1), E_pw = 2025's week count x R_p.
    Returns (P, weeks used, weeks whose 2025 count is missing)."""
    beta = math.log(rr10) / 10.0
    tot, used, missing = 0.0, 0, 0
    for p, ws in weeks.items():
        for w in ws:
            e = e2025_week.get(p, {}).get(w, math.nan)
            s = s_week.get(p, {}).get(w, math.nan)
            if not math.isfinite(e):
                missing += 1
                continue
            if not math.isfinite(s):
                continue
            tot += e * r_used[p] * (math.exp(beta * s) - 1.0)
            used += 1
    return tot, used, missing


def q3_3(q31_final: str, ratios: dict, provinces: list[str], e2025_week: dict, s_week: dict,
         s_week_floor: dict[int, dict], weeks: dict[str, list[int]]) -> dict:
    """Runs only if Q3-1 'carried extra' stands after Q3-2. M = sum_p (O_p - E_p m_p), m_p the median placebo ratio;
    P minus its no-fire-year floor (s_week_floor: quiet year -> that year's weekly s). About: M/P from 0.5 to 2."""
    if q31_final != "the smoke weeks carried extra ISPA":
        return {"status": "not run", "why": f"Q3-1 final: {q31_final}"}
    r_used = {p: ratios[p]["R_used"] for p in provinces}
    m = sum(ratios[p]["O"] - ratios[p]["E"] * ratios[p]["placebo_ratio_median"] for p in provinces)
    res = {}
    for name, rr in (("central", c.Q33["rr10"]), ("band_low", c.Q33["band"][0]), ("band_high", c.Q33["band"][1])):
        p_raw, used, missing = predicted(e2025_week, r_used, s_week, weeks, rr)
        fl = [predicted(e2025_week, r_used, sq, weeks, rr)[0] for sq in s_week_floor.values()]
        floor = float(np.mean(fl)) if fl else math.nan
        res[name] = {"P_raw": p_raw, "floor": floor, "P": p_raw - floor if fl else math.nan, "weeks_used": used,
                     "weeks_missing_2025": missing}
    n_weeks = sum(len(ws) for ws in weeks.values())
    out = {"M": m, "P": res, "provinces": provinces}
    if not s_week_floor:
        return {"status": UNDECIDABLE, **out, "why": "no no-fire-year floor (fewer than three quiet years)"}
    if n_weeks == 0 or res["central"]["weeks_missing_2025"] > c.Q33["max_missing"] * n_weeks:
        return {"status": UNDECIDABLE, **out, "why": "2025's weekly counts missing for more than a fifth of the weeks"}
    pc = res["central"]["P"]
    if not (math.isfinite(pc) and pc > 0):
        return {"status": UNDECIDABLE, **out, "why": "P after its floor is not positive"}
    q = m / pc
    lo, hi = c.Q33["about"]
    st = "about what the literature predicts" if lo <= q <= hi else ("more than predicted" if q > hi else
                                                                    "less than predicted")
    return {"status": st, "M_over_P": q, **out}


# ════════════════════════════════════════════════════════════════════════════════════════════════════════════
# Q4-1: how fast recorded ISPA follows the smoke
# ════════════════════════════════════════════════════════════════════════════════════════════════════════════
def _lag_rho(x: dict, s: dict, provinces: list[str], weeks: list[int], lag: int, weeks_pick=None) -> float:
    xs, ss = [], []
    for p in provinces:
        px, ps = [], []
        for w in (weeks_pick if weeks_pick is not None else weeks):
            xv, sv = x.get(p, {}).get(w, math.nan), s.get(p, {}).get(w - lag, math.nan)
            if math.isfinite(xv) and math.isfinite(sv):
                px.append(xv)
                ps.append(sv)
        if px:
            mx, ms = float(np.mean(px)), float(np.mean(ps))
            xs += [v - mx for v in px]
            ss += [v - ms for v in ps]
    return spearman(ss, xs)


def q4_1(x: dict[str, dict[int, float]], s: dict[str, dict[int, float]], provinces: list[str], weeks: list[int],
         smoke_weeks: dict[str, list[int]], gen, n_boot: int = c.N_BOOT) -> dict:
    """Spearman rho between smoke s at w-L and excess X at w (each province's mean removed from both), L = 0..3.
    Within a week: the largest positive rho is at L 0 or 1 and its interval (3-week blocks, resampled together
    across provinces) is above 0; not clear: at L 0 or 1 with the interval reaching 0; slower, or no link: at L 2 or
    3, or none positive. Undecidable with fewer than 8 province-weeks that are smoke weeks."""
    n_smoke = sum(1 for p in provinces for w in smoke_weeks.get(p, []) if math.isfinite(x.get(p, {}).get(w, math.nan)))
    rhos = {L: _lag_rho(x, s, provinces, weeks, L) for L in c.Q41["lags"]}
    if n_smoke < c.Q41["min_smoke_weeks"]:
        return {"status": UNDECIDABLE, "rho_by_lag": rhos, "smoke_province_weeks": n_smoke,
                "why": "fewer than 8 province-weeks that are smoke weeks"}
    pos = {L: r for L, r in rhos.items() if math.isfinite(r) and r > 0}
    if not pos:
        return {"status": "slower, or no link", "rho_by_lag": rhos, "smoke_province_weeks": n_smoke}
    best = max(pos, key=lambda L: pos[L])
    if best >= 2:
        return {"status": "slower, or no link", "rho_by_lag": rhos, "best_lag": best, "smoke_province_weeks": n_smoke}
    boots = []
    for _ in range(n_boot):
        pick = [weeks[i] for i in block_indices(len(weeks), c.BLOCK_WEEKS_ID, gen)]
        boots.append(_lag_rho(x, s, provinces, weeks, best, weeks_pick=pick))
    ci = (pct(boots, c.CI[0]), pct(boots, c.CI[1]))
    st = "recorded ISPA rises within a week" if ci[0] > 0 else "not clear"
    return {"status": st, "rho_by_lag": rhos, "best_lag": best, "ci": ci, "smoke_province_weeks": n_smoke}


# ════════════════════════════════════════════════════════════════════════════════════════════════════════════
# Q4-2: the Singapore clean test
# ════════════════════════════════════════════════════════════════════════════════════════════════════════════
def q42_design(rows: list[dict], use_flu: bool, indicators: tuple[str, ...]) -> tuple[np.ndarray, list[str]]:
    """Year effects, epi-week-of-year effects (week 53 joins 52), public holidays Monday-Saturday, influenza
    positivity (when it enters) and the haze indicators."""
    years = sorted({r["year"] for r in rows})
    wks = sorted({min(r["week"], 52) for r in rows})
    names = [f"year_{y}" for y in years] + [f"week_{w}" for w in wks[1:]] + ["holidays"] + \
        (["flu"] if use_flu else []) + list(indicators)
    X = np.zeros((len(rows), len(names)))
    for i, r in enumerate(rows):
        X[i, years.index(r["year"])] = 1.0
        w = min(r["week"], 52)
        if w != wks[0]:
            X[i, len(years) + wks.index(w) - 1] = 1.0
        j = len(years) + len(wks) - 1
        X[i, j] = r["holidays"]
        if use_flu:
            X[i, j + 1] = r["flu"]
        for k, ind in enumerate(indicators):
            X[i, len(names) - len(indicators) + k] = float(r[ind])
    return X, names


def log_attendance(vals: list[float]) -> np.ndarray:
    """ln(average daily attendances); a zero week is set to half that illness's smallest positive value."""
    v = np.asarray(vals, float)
    pos = v[v > 0]
    half = pos.min() / 2.0 if len(pos) else 0.5
    return np.log(np.where(v > 0, v, half))


def q4_2(rows: list[dict], gen, illnesses=c.Q42["illnesses"], n_boot: int = c.N_BOOT) -> dict:
    """rows: one per epi week in the fit: year, week, holidays, flu (or None), h2015, c (decisive haze weeks), and the
    illnesses' average daily attendances. Haze weeks raised respiratory visits: c_URTI > 0 with its interval above 0,
    c_URTI - c_diarrhoea with its interval above 0, and chickenpox's interval including 0. Undecidable with fewer
    than 3 haze weeks under c."""
    n_c = int(sum(r["c"] for r in rows))
    flu_ok = sum(1 for r in rows if r.get("flu") is not None and math.isfinite(r["flu"])) >= \
        c.Q42["flu_share"] * len(rows)
    if n_c < c.Q42["min_haze_weeks"]:
        return {"status": UNDECIDABLE, "haze_weeks_under_c": n_c, "why": "fewer than 3 haze weeks under c"}
    X, names = q42_design(rows, flu_ok, ("h2015", "c"))
    ic = names.index("c")
    ih = names.index("h2015")
    years = sorted({r["year"] for r in rows})
    by_year = [np.array([i for i, r in enumerate(rows) if r["year"] == y]) for y in years]
    fits = {}
    for ill in illnesses:
        y = log_attendance([r[ill] for r in rows])
        beta, *_ = np.linalg.lstsq(X, y, rcond=None)
        fits[ill] = {"y": y, "beta": beta, "fitted": X @ beta, "resid": y - X @ beta}
    boots = {ill: [] for ill in illnesses}
    for _ in range(n_boot):
        idx = np.empty(len(rows), dtype=int)
        for rows_y in by_year:
            idx[rows_y] = rows_y[block_indices(len(rows_y), c.BLOCK_WEEKS_SG, gen)]
        for ill in illnesses:
            f = fits[ill]
            b, *_ = np.linalg.lstsq(X, f["fitted"] + f["resid"][idx], rcond=None)
            boots[ill].append(b[ic])
    ci = {ill: (pct(boots[ill], c.CI[0]), pct(boots[ill], c.CI[1])) for ill in illnesses}
    diff = np.asarray(boots["urti"]) - np.asarray(boots["diarrhoea"])
    ci_diff = (pct(diff, c.CI[0]), pct(diff, c.CI[1]))
    cu = fits["urti"]["beta"][ic]
    raised = cu > 0 and ci["urti"][0] > 0 and ci_diff[0] > 0 and ci["chickenpox"][0] <= 0 <= ci["chickenpox"][1]
    return {"status": "haze weeks raised respiratory visits" if raised else "not shown",
            "c": {ill: float(fits[ill]["beta"][ic]) for ill in illnesses}, "ci": ci, "ci_urti_minus_diarrhoea": ci_diff,
            "percent_urti": 100 * (math.exp(cu) - 1),
            "percent_urti_ci": tuple(100 * (math.exp(v) - 1) for v in ci["urti"]),
            "h2015_reported": {ill: float(fits[ill]["beta"][ih]) for ill in illnesses},
            "haze_weeks_under_c": n_c, "flu_entered": flu_ok, "weeks": len(rows), "design": names}


# ════════════════════════════════════════════════════════════════════════════════════════════════════════════
# Question 5: children
# ════════════════════════════════════════════════════════════════════════════════════════════════════════════
def q5_1(children: dict[str, tuple[float, float]], everyone: dict[str, tuple[float, float]],
         pop_children: dict[str, float], pop_all: dict[str, float], gen, n_boot: int = c.N_BOOT,
         available: bool = False) -> dict:
    """Only with Kemenkes's age-split counts by regency and week for 2025 and 2026 (decision 11). Per regency
    (O, E); ratio = children's excess per 1,000 / everyone's, interval from a bootstrap over regencies."""
    if not available:
        return {"status": UNDECIDABLE, "why": "Kemenkes's age-split counts by regency and week were not received"}
    regs = sorted(set(children) & set(everyone))

    def stat(rs):
        ch = sum(children[r][0] - children[r][1] for r in rs) / sum(pop_children[r] for r in rs) * 1000
        al = sum(everyone[r][0] - everyone[r][1] for r in rs) / sum(pop_all[r] for r in rs) * 1000
        return ch / al if al else math.nan

    est = stat(regs)
    boots = [stat([regs[i] for i in gen.integers(0, len(regs), len(regs))]) for _ in range(n_boot)]
    ci = (pct(boots, c.CI[0]), pct(boots, c.CI[1]))
    st = "children hit harder" if ci[0] > 1 else ("not harder" if ci[1] <= 1 else "unclear")
    return {"status": st, "ratio": est, "ci": ci, "regencies": len(regs)}


def q5_2(counts: dict[int, dict[str, float]], merra2_quiet: list[int], editions_with_table: set[int],
         seven: list[str]) -> dict:
    """Yearly under-five pneumonia found (34-province geography). For each smoke year Y: Y_q is the nearest earlier
    MERRA-2 quiet year with an edition holding the provincial table, not 2020 or 2021. Rose more: the seven's pooled
    ratio is above the 90th percentile of the other provinces' own ratios in at least 2 of the 3 years."""
    per = {}
    for y in c.Q52["years"]:
        cand = [q for q in sorted(merra2_quiet, reverse=True)
                if q < y and q in editions_with_table and q not in c.Q52["covid"]]
        if y not in editions_with_table or not cand:
            per[y] = {"status": UNDECIDABLE, "why": "no Y_q" if not cand else "no provincial table for Y"}
            continue
        q = cand[0]
        a, b = counts[y], counts[q]
        num, den = sum(a.get(p, 0) for p in seven), sum(b.get(p, 0) for p in seven)
        pooled = num / den if den else math.nan
        others = [a[p] / b[p] for p in a if p not in seven and p in b and b[p] > 0]
        p90 = pct(others, c.Q52["pct"])
        per[y] = {"Y_q": q, "pooled_ratio": pooled, "p90_others": p90, "n_others": len(others),
                  "status": "rose more" if pooled > p90 else "not clearly"}
    scored = [v for v in per.values() if v["status"] != UNDECIDABLE]
    if len(scored) < c.Q52["min_years"]:
        return {"status": UNDECIDABLE, "years": per, "why": "fewer than 2 years can be scored"}
    st = "rose more in smoke provinces" if sum(v["status"] == "rose more" for v in scored) >= c.Q52["min_years"] \
        else "not clearly"
    return {"status": st, "years": per}
