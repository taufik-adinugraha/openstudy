"""The arithmetic and outcome labels of every check, as spec/revamp-2026-10.md (f60c7be) writes them.

Pure functions, no I/O: the check modules (tr_check_*.py) feed them the records and write what they return; the tests
(tests/test_tr_rules.py) feed them synthetic numbers. Shares and differences are in percentage points unless a name
says otherwise. Each label is the spec's own wording; each boundary is the spec's own inequality.
"""
from __future__ import annotations

import math
from typing import Iterable, Mapping

# ── TR-1a ────────────────────────────────────────────────────────────────────────────────────────────────────
TR1A_LABELS = ("Moved toward processed and finished goods", "Moved toward raw goods", "No clear change",
               "A small shift, not clear")


def stage_of(bec: str | None, raw, processed, finished) -> str:
    """'raw', 'processed', 'finished', 'bec7' (not specified) or 'unmapped'."""
    if bec is None or bec == "" or (isinstance(bec, float) and math.isnan(bec)):
        return "unmapped"
    b = str(bec).strip()
    if b in raw:
        return "raw"
    if b in processed:
        return "processed"
    if b in finished:
        return "finished"
    if b.startswith("7"):
        return "bec7"
    return "unmapped"


def tr1a_share(by_stage: Mapping[str, float]) -> float:
    """S = processed plus finished / all exports (all stages, BEC 7 and unmapped included), in percent."""
    total = sum(by_stage.values())
    return 100.0 * (by_stage.get("processed", 0.0) + by_stage.get("finished", 0.0)) / total


def tr1a_outcome(delta_pts: float, toward=10.0, raw=-10.0, none=5.0) -> str:
    if delta_pts >= toward:
        return TR1A_LABELS[0]
    if delta_pts <= raw:
        return TR1A_LABELS[1]
    if abs(delta_pts) < none:
        return TR1A_LABELS[2]
    return TR1A_LABELS[3]


# ── TR-1b ────────────────────────────────────────────────────────────────────────────────────────────────────
TR1B_LABELS = ("BACI's shares agree with BPS's", "BACI's shares differ from BPS's")


def tr1b_outcome(pairs: list[dict], n_pairs=115, pass_pairs=104, tol=2.0) -> dict:
    """pairs: {'id', 'baci', 'bps'} in percent. A pair agrees if both exist and |baci - bps| <= tol.
    A missing value cannot agree. Pass: at least pass_pairs of the n_pairs agree."""
    agree, differ, missing = [], [], []
    for p in pairs:
        if p.get("baci") is None or p.get("bps") is None:
            missing.append(p["id"])
            continue
        d = p["baci"] - p["bps"]
        (agree if abs(d) <= tol else differ).append({**p, "diff_pts": d})
    if len(pairs) != n_pairs:
        raise ValueError(f"TR-1b has {n_pairs} pairs by the spec; got {len(pairs)}")
    status = TR1B_LABELS[0] if len(agree) >= pass_pairs else TR1B_LABELS[1]
    return {"status": status, "n_agree": len(agree), "n_pairs": n_pairs, "differing": differ, "missing": missing}


# ── TR-1c ────────────────────────────────────────────────────────────────────────────────────────────────────
TR1C_LABELS = ("Concentrated", "Spread")


def top3_gaps(gaps: Mapping[str, float]) -> list[tuple[str, float]]:
    """The three largest gaps (BACI - BPS), largest first; ties broken by name for a stable order."""
    return sorted(gaps.items(), key=lambda kv: (-kv[1], kv[0]))[:3]


def tr1c_outcome(gaps_dest: Mapping[str, float], gaps_chap: Mapping[str, float], G: float, share=2 / 3) -> dict:
    """Concentrated: the three largest gaps by destination, or by chapter, add up to at least two-thirds of G."""
    if not G > 0:
        raise ValueError("TR-1c's rule assumes BACI's total exceeds BPS's (G > 0); G <= 0 needs an amendment")
    td, tc = top3_gaps(gaps_dest), top3_gaps(gaps_chap)
    sd, sc = sum(v for _, v in td), sum(v for _, v in tc)
    conc_d, conc_c = sd >= share * G, sc >= share * G
    return {"status": TR1C_LABELS[0] if (conc_d or conc_c) else TR1C_LABELS[1],
            "by_destination": {"top3": td, "top3_sum": sd, "share_of_G": sd / G, "concentrated": conc_d},
            "by_chapter": {"top3": tc, "top3_sum": sc, "share_of_G": sc / G, "concentrated": conc_c}, "G": G}


# ── TR-2a ────────────────────────────────────────────────────────────────────────────────────────────────────
TR2A_LABELS = ("Biodiesel replaced imported diesel", "Only in some blend-step years",
               "Diesel imports did not fall with the blend steps")


def tr2a_years(gasoil: Mapping[int, float], biodiesel: Mapping[int, float], steps: Iterable[int],
               half=0.5) -> list[dict]:
    """A year counts if gasoil imports fell from the year before by at least half the rise in biodiesel use."""
    out = []
    for t in steps:
        fall = gasoil[t - 1] - gasoil[t]
        rise = biodiesel[t] - biodiesel[t - 1]
        out.append({"year": t, "gasoil_fall": fall, "biodiesel_rise": rise,
                    "counts": bool(fall > 0 and fall >= half * rise)})
    return out


def tr2a_outcome(n_count: int, replaced=4, some=2) -> str:
    if n_count >= replaced:
        return TR2A_LABELS[0]
    if n_count >= some:
        return TR2A_LABELS[1]
    return TR2A_LABELS[2]


# ── TR-2b ────────────────────────────────────────────────────────────────────────────────────────────────────
TR2B_LABELS = ("Mostly a price story", "Mostly a volume story", "Price and volume both")


def price_volume(value: Mapping[str, Mapping[int, float]], weight: Mapping[str, Mapping[int, float]],
                 years: Iterable[int]) -> list[dict]:
    """u = value / weight per group k; P_t = sum (u_t - u_t-1) q_t-1; V_t = sum (q_t - q_t-1) u_t-1; remainder."""
    out = []
    for t in years:
        P = V = dval = 0.0
        for k in value:
            q0, q1 = weight[k][t - 1], weight[k][t]
            u0, u1 = value[k][t - 1] / q0, value[k][t] / q1
            P += (u1 - u0) * q0
            V += (q1 - q0) * u0
            dval += value[k][t] - value[k][t - 1]
        out.append({"year": t, "P": P, "V": V, "remainder": dval - P - V, "change": dval})
    return out


def tr2b_outcome(rows: list[dict], mostly=12) -> dict:
    n_price = sum(1 for r in rows if abs(r["P"]) > abs(r["V"]))
    n_volume = sum(1 for r in rows if abs(r["V"]) > abs(r["P"]))
    if n_price >= mostly:
        s = TR2B_LABELS[0]
    elif n_volume >= mostly:
        s = TR2B_LABELS[1]
    else:
        s = TR2B_LABELS[2]
    return {"status": s, "n_price": n_price, "n_volume": n_volume, "n_years": len(rows)}


# ── TR-2c ────────────────────────────────────────────────────────────────────────────────────────────────────
TR2C_LABELS = ("Consistent with the record", "The record shows imports on these lines",
               "The record shows corn imports other than seed; it does not separate feed corn")


def tr2c_outcome(recorded_t: float, base_t: float, corn=False, share=0.05) -> dict:
    """Consistent with the record: recorded imports at most 5% of the base (same months' 2023-2024 average)."""
    ok = recorded_t <= share * base_t
    s = TR2C_LABELS[0] if ok else (TR2C_LABELS[2] if corn else TR2C_LABELS[1])
    return {"status": s, "recorded_t": recorded_t, "base_t": base_t,
            "share_of_base": (recorded_t / base_t) if base_t > 0 else None}


# ── TR-3a ────────────────────────────────────────────────────────────────────────────────────────────────────
TR3A_LABELS = ("Shifted toward refined oil, beyond Malaysia", "Malaysia shifted more", "No clear difference from Malaysia",
               "Some shift beyond Malaysia's, not clear")


def refined_share(q_crude: float, q_other: float) -> float:
    """r = 151190 / (151110 + 151190), in percent."""
    return 100.0 * q_other / (q_crude + q_other)


def tr3a_outcome(d_idn: float, d_mys: float, idn_min=15.0, beyond=10.0, malaysia=-10.0, none=5.0) -> dict:
    D = d_idn - d_mys
    if d_idn >= idn_min and D >= beyond:
        s = TR3A_LABELS[0]
    elif D <= malaysia:
        s = TR3A_LABELS[1]
    elif abs(D) < none:
        s = TR3A_LABELS[2]
    else:
        s = TR3A_LABELS[3]
    return {"status": s, "delta_idn": d_idn, "delta_mys": d_mys, "D": D}


# ── TR-3b ────────────────────────────────────────────────────────────────────────────────────────────────────
TR3B_LABELS = ("B50 kept more palm oil at home", "The exported share fell, without the biodiesel rise",
               "More went abroad", "No measurable change", "A small change, not clear")


def exported_share(exports: float, domestic: float) -> float:
    return 100.0 * exports / (exports + domestic)


def tr3b_outcome(de: float, db: float, fell=-3.0, abroad=3.0, none=1.0, rise=1.5) -> str:
    if de <= fell and db >= rise:
        return TR3B_LABELS[0]
    if de <= fell and db < rise:
        return TR3B_LABELS[1]
    if de >= abroad:
        return TR3B_LABELS[2]
    if abs(de) < none:
        return TR3B_LABELS[3]
    return TR3B_LABELS[4]


# ── TR-4a ────────────────────────────────────────────────────────────────────────────────────────────────────
TR4A_LABELS = ("Volume-led", "Led by value per tonne of nickel", "Volume and value per tonne both",
               "Not run: V did not rise")


def volume_share(q1: float, q2: float, v1: float, v2: float) -> float:
    """ln(Q2 / Q1) / ln(V2 / V1)."""
    return math.log(q2 / q1) / math.log(v2 / v1)


def tr4a_outcome(q1, q2, v1, v2, volume=2 / 3, price=1 / 3) -> dict:
    if not v2 > v1:
        return {"status": TR4A_LABELS[3], "share": None}
    sh = volume_share(q1, q2, v1, v2)
    s = TR4A_LABELS[0] if sh >= volume else (TR4A_LABELS[1] if sh <= price else TR4A_LABELS[2])
    return {"status": s, "share": sh}


# ── TR-4b ────────────────────────────────────────────────────────────────────────────────────────────────────
TR4B_LABELS = ("Processing beat the ore by at least the ministry's smallest multiple",
               "Above the ore's value, but not 3.3 times in every year",
               "Below the ore's value in at least one year",
               "Not run: more than one year of ESDM's ore figure is missing")


def constant(value_usd: float, muv: float, base=100.0) -> float:
    """A nominal US$ value in constant 2010 dollars: value / MUV x 100."""
    return value_usd / muv * base


def ore_price(values_usd: Mapping[int, float], weights_t: Mapping[int, float], muv: Mapping[int, float]) -> float:
    """p: BPS's nickel ore export value over the years / its net weight, each year's value first put in constant
    dollars (US$ of 2010 per tonne)."""
    v = sum(constant(values_usd[y], muv[y]) for y in values_usd)
    w = sum(weights_t[y] for y in values_usd)
    return v / w


def tr4b_R(x_usd: float, m_usd: float, muv: float, ore_t: float, p_const: float) -> float:
    """R = (X - M) / (O x p), all in constant (MUV) dollars."""
    return constant(x_usd - m_usd, muv) / (ore_t * p_const)


def tr4b_outcome(R: Mapping[int, float | None], years: Iterable[int], mark=3.3, floor=1.0) -> dict:
    """A year whose R is None lacks ESDM's ore figure. One missing year: scored on the rest, and said so (the spec
    names 2025 as the expected one); more than one: not run."""
    years = list(years)
    missing = [y for y in years if R.get(y) is None]
    if len(missing) > 1:
        return {"status": TR4B_LABELS[3], "missing": missing, "scored_years": []}
    scored = [y for y in years if R.get(y) is not None]
    vals = [R[y] for y in scored]
    if all(r >= mark for r in vals):
        s = TR4B_LABELS[0]
    elif all(r >= floor for r in vals):
        s = TR4B_LABELS[1]
    else:
        s = TR4B_LABELS[2]
    return {"status": s, "missing": missing, "scored_years": scored}


# ── TR-4c ────────────────────────────────────────────────────────────────────────────────────────────────────
TR4C_LABELS = ("The battery side has grown", "A fifth, but not rising every year", "Rising, but under a fifth",
               "Under a fifth and not rising every year")


def tr4c_outcome(s: Mapping[int, float], years=(2022, 2023, 2024, 2025), share=0.20) -> dict:
    ys = list(years)
    rising = all(s[ys[i]] > s[ys[i - 1]] for i in range(1, len(ys)))
    fifth = s[ys[-1]] >= share
    if fifth and rising:
        st = TR4C_LABELS[0]
    elif fifth:
        st = TR4C_LABELS[1]
    elif rising:
        st = TR4C_LABELS[2]
    else:
        st = TR4C_LABELS[3]
    return {"status": st, "rising_every_year": rising, "at_least_a_fifth": fifth}


# ── TR-5a ────────────────────────────────────────────────────────────────────────────────────────────────────
TR5A_LABELS = ("Finished goods rose too", "Without iron and steel, the share fell",
               "Without iron and steel, no clear rise",
               "Not run: our figures do not reproduce the World Bank's")


def sitc_manufactures(sitc: str) -> bool:
    """SITC Rev.3 sections 5-8 less division 68 (the World Bank's manufactures)."""
    s = str(sitc)
    return s[:1] in ("5", "6", "7", "8") and not s.startswith("68")


def tr5a_gate(ours: Mapping[int, float], wdi: Mapping[int, float | None], years: Iterable[int],
              tol=3.0) -> dict:
    """Within tol points in every year WDI reports; a year WDI reports but we lack fails the gate."""
    gaps = {}
    for y in years:
        w = wdi.get(y)
        if w is None:
            continue
        o = ours.get(y)
        gaps[y] = None if o is None else o - w
    ok = bool(gaps) and all(g is not None and abs(g) <= tol for g in gaps.values())
    return {"passes": ok, "gaps_pts": gaps}


def tr5a_outcome(delta_pts: float, rose=3.0, fell=-3.0) -> str:
    if delta_pts >= rose:
        return TR5A_LABELS[0]
    if delta_pts <= fell:
        return TR5A_LABELS[1]
    return TR5A_LABELS[2]


# ── TR-6a ────────────────────────────────────────────────────────────────────────────────────────────────────
TR6A_LABELS = ("Reproduced", "Not reproduced", "Not run: a production figure was not found in a saved Kementan or "
                                               "BPS publication")


def idr(imports_t: float, production_t: float, exports_t: float) -> float:
    """Imports x 100 / (production + imports - exports), the FAO definition Kementan states."""
    return imports_t * 100.0 / (production_t + imports_t - exports_t)


def tr6a_outcome(ours: Mapping[tuple, float], kementan: Mapping[tuple, float], tol=3.0) -> dict:
    gaps = {k: ours[k] - kementan[k] for k in kementan}
    ok = all(abs(g) <= tol for g in gaps.values())
    return {"status": TR6A_LABELS[0] if ok else TR6A_LABELS[1], "gaps_pts": gaps,
            "n_within": sum(1 for g in gaps.values() if abs(g) <= tol), "n": len(gaps)}


# ── TR-7a ────────────────────────────────────────────────────────────────────────────────────────────────────
TR7A_LABELS = ("Profits paid abroad rose with nickel exports", "Linked, but under 10 cents a dollar",
               "Fell as nickel exports rose", "No clear link", "Not run: fewer than 40 complete quarters")
Z975 = 1.959963984540054


def tr7a_outcome(b: float | None, lo: float | None, hi: float | None, n_quarters: int, mark=0.10,
                 min_quarters=40) -> str:
    if n_quarters < min_quarters:
        return TR7A_LABELS[4]
    if lo > 0 and b >= mark:
        return TR7A_LABELS[0]
    if lo > 0:
        return TR7A_LABELS[1]
    if hi < 0:
        return TR7A_LABELS[2]
    return TR7A_LABELS[3]


def tr7a_fit(df, y="y", nickel=("nickel", "nickel_l4"), others=("coal", "coal_l4", "palm", "palm_l4"),
             nw_lags=4) -> dict:
    """OLS of y on the export terms, a linear trend and quarter-of-year dummies, with Newey-West (HAC, Bartlett)
    standard errors; b = the sum of nickel's two coefficients, its 95% interval from the HAC covariance (normal)."""
    import numpy as np
    import statsmodels.api as sm
    d = df.sort_values("qindex").reset_index(drop=True)
    X = d[list(nickel) + list(others)].astype(float).copy()
    X["trend"] = np.arange(1, len(d) + 1, dtype=float)
    for q in (2, 3, 4):
        X[f"q{q}"] = (d["quarter"] == q).astype(float)
    X = sm.add_constant(X, has_constant="add")
    res = sm.OLS(d[y].astype(float), X).fit(cov_type="HAC", cov_kwds={"maxlags": nw_lags})
    w = np.zeros(len(X.columns))
    for n in nickel:
        w[list(X.columns).index(n)] = 1.0
    b = float(w @ res.params.values)
    se = float(math.sqrt(w @ res.cov_params().values @ w))
    return {"b": b, "se": se, "lo": b - Z975 * se, "hi": b + Z975 * se, "n": int(res.nobs),
            "params": dict(zip(X.columns, map(float, res.params.values))),
            "bse": dict(zip(X.columns, map(float, res.bse.values))), "r2": float(res.rsquared)}


# ── TR-7b ────────────────────────────────────────────────────────────────────────────────────────────────────
TR7B_LABELS = ("The survey shows the parks' jobs", "A smaller rise than the parks report", "No rise in the survey")


def tr7b_outcome(e_first: float, e_last: float, rise=100_000, factor=2.0) -> dict:
    d = e_last - e_first
    if d >= rise and e_last >= factor * e_first:
        s = TR7B_LABELS[0]
    elif d > 0:
        s = TR7B_LABELS[1]
    else:
        s = TR7B_LABELS[2]
    return {"status": s, "rise": d, "ratio": (e_last / e_first) if e_first else None}


# ── TR-8a ────────────────────────────────────────────────────────────────────────────────────────────────────
TR8A_LABELS = ("Spread beyond the metal chain", "A few beyond the metal chain", "None beyond the metal chain")


def outside_ores_metals(hs4: str, chapters_out, headings_out) -> bool:
    return not (hs4[:2] in chapters_out or hs4 in headings_out)


def new_products(rca: Mapping[int, Mapping[str, float]], absent_years, present_years, absent=0.5,
                 present=1.0) -> list[str]:
    """RCA below 0.5 in each absent year and above 1 in each present year. A product missing from a year's matrix
    (no exporter in the sample) has no exports from Indonesia that year: it counts as below 0.5 and never as above 1."""
    prods = set().union(*[set(rca[y]) for y in present_years])
    out = []
    for p in sorted(prods):
        if all(rca[y].get(p, 0.0) < absent for y in absent_years) and \
                all(rca[y].get(p) is not None and rca[y][p] > present for y in present_years):
            out.append(p)
    return out


def tr8a_outcome(n: int, spread=5) -> str:
    if n >= spread:
        return TR8A_LABELS[0]
    if n >= 1:
        return TR8A_LABELS[1]
    return TR8A_LABELS[2]


# ── TR-8b ────────────────────────────────────────────────────────────────────────────────────────────────────
TR8B_LABELS = ("Stable", "Unstable: shown only as a band of examples", "Partly stable")


def shortlist(density: Mapping[int, Mapping[str, float]], mcp_last: Mapping[str, int], years, top=50) -> list[str]:
    """The `top` products with the highest density, averaged over the window's years, among those with M = 0 in the
    window's last year. A product needs a density in every window year; ties broken by code."""
    cands = [p for p, m in mcp_last.items() if m == 0 and all(p in density[y] for y in years)]
    mean = {p: sum(density[y][p] for y in years) / len(years) for p in cands}
    return [p for p, _ in sorted(mean.items(), key=lambda kv: (-kv[1], kv[0]))[:top]]


def overlap(a: list[str], b: list[str], top=50) -> float:
    return len(set(a) & set(b)) / top


def overlap_converted(l92: list[str], l12: list[str], hs12_to_hs92: Mapping[str, set], top=50) -> dict:
    """The HS12 list converted to HS92 headings (an HS12 heading matches an HS92 heading if any of its 6-digit lines
    maps into it); shared products = HS92-list headings in the converted set. The reverse count is reported."""
    conv = set().union(*[hs12_to_hs92.get(h, set()) for h in l12]) if l12 else set()
    shared = [h for h in l92 if h in conv]
    rev = [h for h in l12 if hs12_to_hs92.get(h, set()) & set(l92)]
    return {"overlap": len(shared) / top, "shared": shared, "reverse_overlap": len(rev) / top,
            "converted_size": len(conv)}


def tr8b_outcome(o_years: float, o_class: float, stable=0.60, unstable=0.40) -> str:
    if o_years >= stable and o_class >= stable:
        return TR8B_LABELS[0]
    if o_years < unstable or o_class < unstable:
        return TR8B_LABELS[1]
    return TR8B_LABELS[2]


# ── complexity helpers (the old case's rules) ──────────────────────────────────────────────────────────────────
def pci_sign_flip_needed(pci: Mapping[str, float], machinery, raw_chapters) -> bool:
    """True when the machinery chapters' mean PCI is below the raw chapters' (then ECI and PCI flip that year)."""
    m = [v for p, v in pci.items() if p[:2] in machinery and v == v]
    r = [v for p, v in pci.items() if p[:2] in raw_chapters and v == v]
    return (sum(m) / len(m)) < (sum(r) / len(r))
