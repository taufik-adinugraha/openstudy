"""Deaths: the baselines, lines (A), (B) and (C), the no-fire-year floor, the grid, and Q7-1..Q7-5 (spec "Deaths: the
grid", "Question 7"; spec/death-functions-2026-10.csv; spec/gemm-ncd-lri-2026-10.csv).

Units: deaths per year unless named daily (annual / 365). Concentrations in ug/m3. e is the smoke excess (hh_smoke),
already multiplied by k where a correction applies. Every figure computed here carries WHO GHE's licence line.

Baselines:
- rates: WHO GHE 2023 deaths by cause and GHE age group (0-4, 5-14, 15-29, 30-49, 50-59, 60-69, 70+) divided by UN
  WPP 2024's population of 2023 in the same ages; a function's band takes the rate of the GHE group that contains
  it, and a band that straddles groups their mean weighted by WPP's single-age population of 2023 inside the band;
- indirect standardisation: rates x WorldPop 2026 regency ages, then x s_p within each province so that p's total
  matches BPS (crude death rate x population / 1,000);
- the alternative baseline: WPP 2024's medium-variant deaths of 2026 by single age, times GHE's share of each cause
  group in the GHE group holding that age, spread over regencies by WorldPop 2026's people of each band, unscaled.
"""
from __future__ import annotations

import csv
import math
from datetime import date

import numpy as np

import hh_common as c
import hh_smoke as sm

GHE_GROUPS = {"0-4": (0, 5), "5-14": (5, 15), "15-29": (15, 30), "30-49": (30, 50), "50-59": (50, 60),
              "60-69": (60, 70), "70+": (70, 101)}
GHE_CODES = {"all": 0, "lri": 390, "ncd": 600, "injuries": 1510}
WORLDPOP_BANDS = {"t_00": (0, 1), "t_01": (1, 5), **{f"t_{a:02d}": (a, a + 5) for a in range(5, 90, 5)},
                  "t_90": (90, 101)}
GEMM_BANDS = {**{f"{a}-{a + 4}": (a, a + 5) for a in range(25, 80, 5)}, "80+": (80, 101)}
FUNCTION_BANDS = {**GEMM_BANDS, "30+": (30, 101), "<5": (0, 5), "<18": (0, 18), "25+": (25, 101)}
CAUSES = ("all", "natural", "ncd_lri", "ncd", "lri")
NO_GHE_TABLE = ("PLW",)      # WHO publishes no table for Palau (15,208 people in Crippa's domain): people yes, deaths no


# ════════════════════════════════════════════════════════════════════════════════════════════════════════════
# Spec files
# ════════════════════════════════════════════════════════════════════════════════════════════════════════════
def gemm_params(version: str = "with Chinese Male Cohort") -> dict[str, tuple[float, float, float, float, float]]:
    rows = c.read_csv(c.SPEC_DIR / "gemm-ncd-lri-2026-10.csv")
    out = {r["age_group"]: (float(r["theta"]), float(r["alpha"]), float(r["mu"]), float(r["nu"]),
                            float(r["counterfactual_ugm3"])) for r in rows if r["version"] == version}
    assert len(out) == 13 and set(GEMM_BANDS) <= set(out), sorted(out)
    return out


def death_functions() -> dict[str, dict]:
    return {r["id"]: r for r in c.read_csv(c.SPEC_DIR / "death-functions-2026-10.csv")}


# ════════════════════════════════════════════════════════════════════════════════════════════════════════════
# GHE and WPP readers (data/raw/who_ghe2023, data/raw/wpp2024)
# ════════════════════════════════════════════════════════════════════════════════════════════════════════════
def read_ghe(path, iso3s: list[str]) -> dict[str, dict[str, dict[str, float]]]:
    """{iso3: {GHE group: {cause: deaths}}} for persons (both sexes); the file gives thousands."""
    from openpyxl import load_workbook
    wb = load_workbook(path, read_only=True, data_only=True)
    out = {i: {} for i in iso3s}
    for g in GHE_GROUPS:
        ws = wb[g]
        ws.reset_dimensions()                       # WHO's sheets state their size as one cell, which would cut every row
        rows = list(ws.iter_rows(min_row=1, max_row=230, values_only=True))
        iso_row = next(r for r in rows if "ISO-3 Code" in [v for v in r if isinstance(v, str)])
        cols = {v: j for j, v in enumerate(iso_row) if isinstance(v, str)}
        for i in iso3s:
            j = cols[i]
            vals = {}
            for r in rows:
                if r[0] == "Persons" and r[1] in GHE_CODES.values():
                    vals[{v: k for k, v in GHE_CODES.items()}[r[1]]] = float(r[j]) * 1000.0
            vals["natural"] = vals["all"] - vals["injuries"]
            vals["ncd_lri"] = vals["ncd"] + vals["lri"]
            out[i][g] = vals
    wb.close()
    return out


def read_wpp_single(path, iso3s: list[str], year: int, col: str) -> dict[str, np.ndarray]:
    """{iso3: array of 101 single ages (100 holds 100+)}, persons; WPP gives thousands."""
    import gzip
    out = {i: np.zeros(101) for i in iso3s}
    with gzip.open(path, "rt", encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            if r["ISO3_code"] in out and r["Time"] == str(year) and r["Variant"] == "Medium":
                a = min(int(r["AgeGrpStart"]), 100)
                out[r["ISO3_code"]][a] += float(r[col]) * 1000.0
    return out


# ════════════════════════════════════════════════════════════════════════════════════════════════════════════
# Rates by band
# ════════════════════════════════════════════════════════════════════════════════════════════════════════════
def band_rate(ghe: dict[str, dict[str, float]], wpp_pop: np.ndarray, band: tuple[int, int], cause: str) -> float:
    """The rate of the GHE group that contains the band, or for a band straddling groups their rates' mean weighted
    by WPP's single-age population inside the band."""
    num = den = 0.0
    for g, (a0, a1) in GHE_GROUPS.items():
        lo, hi = max(a0, band[0]), min(a1, band[1])
        if lo >= hi:
            continue
        pop_g = wpp_pop[a0:a1].sum()
        w = wpp_pop[lo:hi].sum()
        if pop_g > 0 and w > 0:
            num += w * ghe[g][cause] / pop_g
            den += w
    return num / den if den else math.nan


def worldpop_band_people(wp: dict[str, np.ndarray], band: tuple[int, int], under18_t15_share=None) -> np.ndarray:
    """People in a function's band from WorldPop's 5-year bands; a band edge inside a WorldPop band is allowed only
    for under 18 (t_15), whose split waits for the amendment ('under-18 people')."""
    tot = None
    for name, (a0, a1) in WORLDPOP_BANDS.items():
        lo, hi = max(a0, band[0]), min(a1, band[1])
        if lo >= hi:
            continue
        if (lo, hi) == (a0, a1):
            share = 1.0
        elif name == "t_15" and band == (0, 18):
            share = c.pending("under-18 people", under18_t15_share)
        else:
            raise ValueError(f"band {band} cuts WorldPop's {name}")
        v = share * np.asarray(wp[name], dtype=float)
        tot = v if tot is None else tot + v
    return tot


# ════════════════════════════════════════════════════════════════════════════════════════════════════════════
# Baselines: indirect standardisation (GHE scaled to BPS) and the alternative (UN WPP 2026)
# ════════════════════════════════════════════════════════════════════════════════════════════════════════════
def expected_all_cause(ghe, wpp_pop, wp: dict[str, np.ndarray]) -> np.ndarray:
    """Per regency: sum over WorldPop's bands of GHE's all-cause rate x people (before BPS's scaling)."""
    return sum(band_rate(ghe, wpp_pop, b, "all") * np.asarray(wp[n], float) for n, b in WORLDPOP_BANDS.items())


def scaling(expected: np.ndarray, reg_prov: list[str], cdr: dict[str, float], bps_pop: dict[str, float],
            parent: dict[str, str] | None = None) -> dict[str, float]:
    """s_p = (BPS crude death rate x BPS population / 1,000) / (expected all-cause deaths over p's regencies); a
    province var 2809 does not cover takes its parent province's s_p."""
    s = {}
    for p in sorted(set(reg_prov)):
        e = float(sum(expected[i] for i, q in enumerate(reg_prov) if q == p))
        if p in cdr and p in bps_pop and e > 0:
            s[p] = cdr[p] * bps_pop[p] / 1000.0 / e
    for p in sorted(set(reg_prov)):
        if p not in s and parent and parent.get(p) in s:
            s[p] = s[parent[p]]
    return s


def baseline_ghe_bps(ghe, wpp_pop, wp, reg_prov, cdr, bps_pop, parent=None, under18_t15_share=None) -> dict:
    """Annual deaths per regency by (cause, band), GHE rates x WorldPop 2026 ages x s_p."""
    exp_all = expected_all_cause(ghe, wpp_pop, wp)
    s = scaling(exp_all, reg_prov, cdr, bps_pop, parent)
    sp = np.array([s.get(p, math.nan) for p in reg_prov])
    out = {"s_p": s, "expected_all_unscaled": exp_all, "deaths": {}}
    for cause in CAUSES:
        for b in WORLDPOP_BANDS:
            out["deaths"][(cause, b)] = band_rate(ghe, wpp_pop, WORLDPOP_BANDS[b], cause) * \
                np.asarray(wp[b], float) * sp
    for name, band in FUNCTION_BANDS.items():
        people = None
        try:
            people = worldpop_band_people(wp, band, under18_t15_share)
        except c.StopForAmendment:
            if name != "<18":
                raise
        for cause in CAUSES:
            out["deaths"][(cause, name)] = (band_rate(ghe, wpp_pop, band, cause) * people * sp) \
                if people is not None else None
    return out


def baseline_wpp(ghe, wpp_deaths_2026: np.ndarray, wp, under18_t15_share=None) -> dict:
    """WPP's 2026 deaths by single age x GHE's cause share in the group holding that age, spread over regencies in
    proportion to WorldPop 2026's people of each band, without BPS's scaling."""
    def share(cause, age):
        g = next(g for g, (a0, a1) in GHE_GROUPS.items() if a0 <= age < a1)
        return ghe[g][cause] / ghe[g]["all"] if ghe[g]["all"] else 0.0

    out = {"deaths": {}}
    bands = {**WORLDPOP_BANDS, **FUNCTION_BANDS}
    for name, (a0, a1) in bands.items():
        try:
            people = worldpop_band_people(wp, (a0, a1), under18_t15_share) if name not in WORLDPOP_BANDS \
                else np.asarray(wp[name], float)
        except c.StopForAmendment:
            if name != "<18":
                raise
            people = None
        for cause in CAUSES:
            if people is None:
                out["deaths"][(cause, name)] = None
                continue
            tot = sum(wpp_deaths_2026[a] * share(cause, a) for a in range(a0, min(a1, 101)))
            out["deaths"][(cause, name)] = tot * people / people.sum() if people.sum() else people * 0
    return out


def daily_all_cause(base: dict) -> np.ndarray:
    """D_all[r, d]: the regency's all-cause deaths of all ages (sum over WorldPop's bands) / 365."""
    return sum(base["deaths"][("all", b)] for b in WORLDPOP_BANDS) / c.DAYS_PER_YEAR


def daily_cause(base: dict, cause: str) -> np.ndarray:
    return sum(base["deaths"][(cause, b)] for b in WORLDPOP_BANDS) / c.DAYS_PER_YEAR


# ════════════════════════════════════════════════════════════════════════════════════════════════════════════
# Lines (A), (B), (C)
# ════════════════════════════════════════════════════════════════════════════════════════════════════════════
def line_a(xbar: np.ndarray, d_daily: np.ndarray, rr10: float, cap: float | None = c.A_CAP) -> dict:
    """Sum over regencies and window days of D[r] x (1 - exp(-beta xbar)), xbar capped at 200 after any correction;
    with the share of deaths on days whose mean before capping exceeds 200 (Q7-5)."""
    beta = math.log(rr10) / 10.0
    xb = np.where(np.isfinite(xbar), xbar, 0.0)
    xc = np.minimum(xb, cap) if cap is not None else xb
    deaths = (1.0 - np.exp(-beta * xc)) * np.asarray(d_daily, float)[None, :]
    tot = float(np.nansum(deaths))
    over = float(np.nansum(deaths[xb > c.Q75["daily_cap"]]))
    return {"deaths": tot, "share_over_200": over / tot if tot else math.nan}


def line_a_period(ex: dict, year: int, start: date, end: date, d_daily: np.ndarray, rr10: float,
                  cap: float | None) -> float:
    """(A)'s form over part of the window only (Q7-3: August 2026, A-crea, no cap)."""
    xbar, wd = sm.lag3_mean_pos(ex, year)
    m = np.array([start <= d <= end for d in wd])
    return line_a(xbar[m], d_daily, rr10, cap)["deaths"]


def line_a_daily(e_daily: np.ndarray, d_daily: np.ndarray, gamma: float) -> float:
    """A-crippa: daily max(0, e), no lag mean: sum of D x (1 - exp(-gamma x))."""
    x = np.where(np.isfinite(e_daily), np.maximum(e_daily, 0.0), 0.0)
    return float(np.nansum((1.0 - np.exp(-gamma * x)) * np.asarray(d_daily, float)[None, :]))


def gemm_rr(x, theta, alpha, mu, nu, cf=c.GEMM_CF):
    z = np.maximum(0.0, np.asarray(x, float) - cf)
    return np.exp(theta * np.log(z / alpha + 1.0) / (1.0 + np.exp(-(z - mu) / nu)))


def capped_delta(x0, delta, cap=c.ANNUAL_CAP):
    """Dc = max(0, min(x0 + D, 50) - min(x0, 50))."""
    x0, delta = np.asarray(x0, float), np.asarray(delta, float)
    return np.maximum(0.0, np.minimum(x0 + delta, cap) - np.minimum(x0, cap))


def line_b_gemm(x0, delta, d_by_band: dict[str, np.ndarray], params) -> dict:
    """Sum over regencies and the 12 age groups of D x AF, AF = 1 - RR(x0)/RR(x0 + D); a negative D gives a negative
    AF and is kept. Also the share of deaths where x0 + D exceeds 50 (Q7-5)."""
    x0, delta = np.asarray(x0, float), np.asarray(delta, float)
    tot, over = 0.0, 0.0
    hi = (x0 + delta) > c.Q75["annual_cap"]
    for band in GEMM_BANDS:
        th, al, mu, nu, cf = params[band]
        af = 1.0 - gemm_rr(x0, th, al, mu, nu, cf) / gemm_rr(x0 + delta, th, al, mu, nu, cf)
        d = np.nan_to_num(np.asarray(d_by_band[band], float) * af)
        tot += float(d.sum())
        over += float(d[hi].sum())
    return {"deaths": tot, "share_over_50": over / tot if tot else math.nan}


def line_b_who(x0, delta, d_nat30) -> float:
    af = 1.0 - np.exp(-math.log(c.B_WHO_RR10) / 10.0 * capped_delta(x0, delta))
    return float(np.nansum(np.asarray(d_nat30, float) * af))


def line_b_one(x0, delta, d_nat30) -> float:
    return float(np.nansum(np.asarray(d_nat30, float) * c.B_ONE_PER_UG * capped_delta(x0, delta)))


def line_c_mehta(x0, delta, d_lri_u5) -> float:
    return float(np.nansum(np.asarray(d_lri_u5, float) * c.C_MEHTA * capped_delta(x0, delta)))


def line_c_xue(x0, delta, d_all_u18) -> float:
    return float(np.nansum(np.asarray(d_all_u18, float) * (1.0 - c.C_XUE ** (-capped_delta(x0, delta)))))


# ════════════════════════════════════════════════════════════════════════════════════════════════════════════
# One product, correction and baseline: every line, each minus its no-fire-year floor
# ════════════════════════════════════════════════════════════════════════════════════════════════════════════
def lines_for(f: sm.Daily, quiet: list[int], base: dict, k: float = 1.0, year: int = 2026,
              params_with=None, params_without=None) -> dict:
    """All lines for one cell of the grid. f is the product's regency table (units in the baseline's order)."""
    params_with = params_with or gemm_params("with Chinese Male Cohort")
    params_without = params_without or gemm_params("without Chinese Male Cohort")
    d_all = daily_all_cause(base)
    x0 = sm.background(f, quiet, k)
    dd = base["deaths"]
    gb = {b: dd[("ncd_lri", b)] for b in GEMM_BANDS}

    def compute(ex, y):
        xbar, _ = sm.lag3_mean_pos(ex, y)
        delta = sm.season_sum_over_365(ex, y)
        out = {}
        for fid, rr in c.A_RR10.items():
            out[fid] = line_a(xbar, d_all, rr)["deaths"]
        out["B-centre"] = line_b_gemm(x0, delta, gb, params_with)["deaths"]
        out["B-centre-without-cohort"] = line_b_gemm(x0, delta, gb, params_without)["deaths"]
        out["B-who"] = line_b_who(x0, delta, dd[("natural", "30+")])
        out["B-one"] = line_b_one(x0, delta, dd[("natural", "30+")])
        out["C-mehta"] = line_c_mehta(x0, delta, dd[("lri", "<5")])
        out["C-xue"] = line_c_xue(x0, delta, dd[("all", "<18")]) if dd.get(("all", "<18")) is not None \
            else math.nan
        return out

    ex = sm.excess(f, quiet, year, k=k)
    raw = compute(ex, year)
    xbar, _ = sm.lag3_mean_pos(ex, year)
    q75 = {"A": line_a(xbar, d_all, c.A_RR10["A-centre"])["share_over_200"],
           "B": line_b_gemm(x0, sm.season_sum_over_365(ex, year), gb, params_with)["share_over_50"]}
    fl = {}
    if len(quiet) >= c.QUIET_MIN:
        per = {}
        for q in quiet:
            per[q] = compute(sm.excess(f, [y for y in quiet if y != q], q, k=k), q)
        fl = {fid: float(np.mean([per[q][fid] for q in quiet])) for fid in raw}
    return {"raw": raw, "floor": fl, "net": {fid: raw[fid] - fl[fid] for fid in raw} if fl else {},
            "q7_5_shares": q75, "k": k}


def grid(cells: dict[tuple, dict], central_key: tuple, q71_f: float | None = None) -> dict:
    """cells: (product, correction, baseline) -> lines_for(...). The page shows the central cell, the lowest and
    highest cells of (A) and of (B), with the floor and the GEMM sensitivity beside the central cell. Q7-1's
    failure widens (A): its low end x min(1, 1/f), its high end x max(1, 1/f)."""
    a_ids, b_ids = ("A-low", "A-centre", "A-high"), ("B-centre", "B-who", "B-one")
    a_vals = [(cells[k]["net"][fid], k, fid) for k in cells for fid in a_ids if cells[k]["net"]]
    b_vals = [(cells[k]["net"][fid], k, fid) for k in cells for fid in b_ids if cells[k]["net"]]
    cen = cells.get(central_key)
    out = {"central_cell": central_key, "licence": c.LICENCE_GHE}
    if cen and cen["net"]:
        out["A_central"] = cen["net"]["A-centre"]
        out["B_central"] = cen["net"]["B-centre"]
        out["floor_beside_central"] = {"A": cen["floor"]["A-centre"], "B": cen["floor"]["B-centre"]}
        out["gemm_without_cohort_sensitivity"] = cen["net"]["B-centre-without-cohort"]
        out["C_range"] = (min(cen["net"]["C-mehta"], cen["net"]["C-xue"]), max(cen["net"]["C-mehta"],
                                                                             cen["net"]["C-xue"]))
    if a_vals:
        lo, hi = min(a_vals), max(a_vals)
        if q71_f is not None and math.isfinite(q71_f) and q71_f > 0:
            lo = (lo[0] * min(1.0, 1.0 / q71_f),) + lo[1:]
            hi = (hi[0] * max(1.0, 1.0 / q71_f),) + hi[1:]
        out["A_lowest"], out["A_highest"] = lo, hi
    if b_vals:
        out["B_lowest"], out["B_highest"] = min(b_vals), max(b_vals)
    return out


# ════════════════════════════════════════════════════════════════════════════════════════════════════════════
# Question 7 checks
# ════════════════════════════════════════════════════════════════════════════════════════════════════════════
def q7_1(ours_net: float, domain_pop_2015: float) -> dict:
    """Reproduces Crippa: inside 6,153-17,270; otherwise f = ours / 11,880 widens (A). Undecidable if the domain's
    WorldPop 2015 population differs from ~488 million by more than 10%."""
    if abs(domain_pop_2015 / c.Q71["pop"] - 1) > c.Q71["pop_tol"]:
        return {"status": "undecidable", "domain_population": domain_pop_2015,
                "why": "the domain's WorldPop 2015 population differs from ~488 million by more than 10%"}
    lo, hi = c.Q71["range"]
    if lo <= ours_net <= hi:
        return {"status": "reproduces", "deaths": ours_net, "domain_population": domain_pop_2015}
    return {"status": "does not", "deaths": ours_net, "f": ours_net / c.Q71["target"],
            "domain_population": domain_pop_2015}


def q7_2(ours_net: float, pop_domain: float, pop_idn: float) -> dict:
    if abs(pop_domain / c.Q72["pop"] - 1) > c.Q72["pop_tol"] or abs(pop_idn / c.Q72["pop_idn"] - 1) > c.Q72["pop_tol"]:
        return {"status": "undecidable", "domain_population": pop_domain, "indonesian_part": pop_idn,
                "why": "the approximated domain's population differs from 477 (255) million by more than 10%"}
    lo, hi = c.Q72["range"]
    st = "reproduces" if lo <= ours_net <= hi else "does not"
    return {"status": st, "deaths": ours_net, "domain_population": pop_domain, "indonesian_part": pop_idn}


def q7_3(ours_net: float | None, provinces_readable: bool) -> dict:
    if not provinces_readable or ours_net is None:
        return {"status": "undecidable", "why": "CREA's 15 provinces cannot be read from the saved copy"}
    lo, hi = c.Q73["range"]
    return {"status": "consistent" if lo <= ours_net <= hi else "the fields disagree", "deaths": ours_net,
            "crea": c.Q73["target"]}


def q7_4(expected_by_prov: dict[str, float], bps_by_prov: dict[str, float], fire: list[str]) -> dict:
    """Before BPS's scaling: expected all-cause deaths over each fire province against BPS's crude death rate x
    population. Sane: within +-15% in at least 6 of the 8 (three-quarters of those var 2809 covers, if fewer)."""
    covered = [p for p in fire if p in bps_by_prov and p in expected_by_prov]
    within = [p for p in covered if abs(expected_by_prov[p] / bps_by_prov[p] - 1) <= c.Q74["tol"]]
    need = 6 if len(covered) == c.Q74["n_fire"] else math.ceil(c.Q74["share"] * len(covered))
    st = "sane" if covered and len(within) >= need else "off"
    return {"status": st, "within": within, "covered": covered, "needed": need,
            "ratio": {p: expected_by_prov[p] / bps_by_prov[p] for p in covered}}


def q7_5(share_a_over_200: float, share_b_over_50: float) -> dict:
    ok = share_a_over_200 <= c.Q75["share"] and share_b_over_50 <= c.Q75["share"]
    return {"status": "within the studies" if ok else "leans beyond them", "share_A_days_over_200": share_a_over_200,
            "share_B_where_over_50": share_b_over_50}
