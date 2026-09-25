"""The eight pre-registered checks (config.GATES), run exactly as written, plus one descriptive panel.

Nothing in this file sets or changes a pass mark: every margin, window, alpha and outcome rule is
read from config.py, which was committed (db2405c) before any official figure was compared with
any indicator. This script refuses to run unless the code and inputs match the latest freeze
(data/freeze.json), and it writes that freeze's digest into every record; validate.py refuses to
publish a record whose digest is not the latest freeze's.

Choices the pre-registration leaves open, fixed here before the first run (2026-09-25) and not
revisited:

  * Growth. Official: var 104, category "(y-on-y)", as BPS publishes it (quarters: Triwulan I-IV;
    years: Tahunan). Indicator: its own year-on-year change in level, in percent. Quarters are
    built from months by summing, and a quarter counts only when every month, port and flow in it
    is present; a missing cell is a hole, never filled. Annual growth needs both years present.
  * Windows by calendar year of the growth period: TRAIN 2011-2019, EXCLUDED 2020-2021 (shown,
    used in neither fit nor test), TEST 2022 onward, every period both series have.
  * Significance of the test-period mean gap m: regress the gaps on a constant, Newey-West
    (Bartlett) standard errors with 4 lags for quarterly and 1 for annual data (statsmodels,
    no small-sample correction), and a two-sided p from Student's t with n - 1 degrees of freedom.
  * SD means the sample standard deviation (n - 1) everywhere. Bands (G-G6, G-G7) are built from
    BAND_YEARS, the years the registered rules name; G-G8's base period is STEADY_PERIODS["base"].
  * Provinces (G-G5, G-G6), as applied: Papua, Papua Barat and the four provinces created from
    them in 2022 are dropped from every year. Kalimantan Timur and Kalimantan Utara enter G-G5 from
    growth year 2014 and G-G6 from growth year 2016 (the household survey reports Kalimantan Utara
    inside Kalimantan Timur until 2014).

Changes after the first published run, made on review (2026-09-26) and recorded in every affected
record's `revisions` and `run_history`:

  * G-G7 is read as registered: all reporters' recorded imports over Indonesia's exports. The first
    run used a fixed reporter panel as the status; that departure changed the outcome, so it is
    reverted, and the panel (now with a matched denominator) is a sensitivity that decides nothing.
  * Sensitivities that decide nothing were added to G-G1..G-G4 (the fitted line's own uncertainty;
    the iid t test; the normal p), to G-G2 (without 2022, when the port series changed coverage),
    and to G-G7 (matched panel; complete-reporting years only). Descriptors (training R-squared,
    slope t, n) were added. None of them changes a status.
  * Every record carries the freeze digest, the band or base years it used, and each row's role
    (fitted, tested, excluded, not used).

Writes data/check_<id>.json for G-G1..G-G8, data/portwatch_panel.json and data/context.json.
"""

from __future__ import annotations

import json
import math
import re
import time

import numpy as np
import pandas as pd
import statsmodels.api as sm
from scipy import stats

from caveats import CAVEATS, COVERED_ITEMS, SERVICE_SECTIONS
from config import (ALPHA, DATA, DISCLOSED, EXCLUDED, GATES, OUTCOME_STATUS, SECTOR_PAIRS, TEST_FROM,
                    TRAIN, require_thresholds)
from freeze import fingerprint

OFF = DATA / "official"
IND = DATA / "indicators"
GATE = {g["id"]: g for g in GATES}
LAGS = {"quarterly": 4, "annual": 1}
QUARTERS = {"Triwulan I": 1, "Triwulan II": 2, "Triwulan III": 3, "Triwulan IV": 4}
MONTHS = {m: i + 1 for i, m in enumerate(
    ["Januari", "Februari", "Maret", "April", "Mei", "Juni", "Juli", "Agustus", "September",
     "Oktober", "November", "Desember"])}
PAPUA = {"PAPUA", "PAPUA BARAT", "PAPUA BARAT DAYA", "PAPUA SELATAN", "PAPUA TENGAH", "PAPUA PEGUNUNGAN"}
KALTIM = {"KALIMANTAN TIMUR", "KALIMANTAN UTARA"}
KALTIM_FROM = {"G-G5": 2014, "G-G6": 2016}
BAND_YEARS = (2012, 2019)                 # G-G6 and G-G7: "2012-2019 mean +/- 2 SD"
STEADY_PERIODS = {"base": (2011, 2014), "mid": (2015, 2019), "late": (TEST_FROM, 9999)}
# Descriptors and sensitivities (added on review, 2026-09-26; they decide nothing):
WEAK_R2 = 0.1                             # a fit below this is labelled a weak test on every page
COMPLETE_SHARE = 0.98                     # G-G7 (b): a year is "complete" when reporters covering at
                                          # least this share of the regular reporters' 2019 imports
                                          # from Indonesia have reported it
PORT_BREAK_YEAR = 2022                    # BPS: port series adjusted for coverage from 2022
RUN = {}                                  # the freeze this run belongs to (set in main)


# ── reading ─────────────────────────────────────────────────────────────────────────────
def norm(s) -> str:
    """A BPS label without its HTML tags and doubled spaces."""
    return " ".join(re.sub(r"<[^>]+>", "", str(s)).split())


def prov(s) -> str:
    """One spelling of a province name across the BPS tables and the survey table."""
    s = norm(s).upper()
    s = re.sub(r"\s*\d\)\s*$", "", s)             # footnote marks: "Kalimantan Utara 1)"
    s = re.sub(r"^KEPULAUAN\s+", "KEP. ", s)
    return s


def read(folder, name) -> pd.DataFrame:
    d = pd.read_parquet(folder / f"{name}.parquet")
    for c in ("item_label", "cat_label", "period_label"):
        if c in d:
            d[c + "_n"] = d[c].map(norm)
    return d


def which(year: int) -> str:
    if TRAIN[0] <= year <= TRAIN[1]:
        return "train"
    if EXCLUDED[0] <= year <= EXCLUDED[1]:
        return "excluded"
    if year >= TEST_FROM:
        return "test"
    return "before"


def clean(x):
    """JSON-safe: numpy scalars to Python, NaN and inf to None."""
    if isinstance(x, dict):
        return {k: clean(v) for k, v in x.items()}
    if isinstance(x, (list, tuple)):
        return [clean(v) for v in x]
    if isinstance(x, (np.integer,)):
        return int(x)
    if isinstance(x, (np.floating, float)):
        return None if (x is None or not math.isfinite(float(x))) else float(x)
    if isinstance(x, np.bool_):
        return bool(x)
    return x


def label(year, q) -> str:
    return f"{int(year)} Q{int(q)}" if q else f"{int(year)}"


# ── official growth ──────────────────────────────────────────────────────────────────────
def official_growth(item: str, freq: str) -> pd.DataFrame:
    """Year-on-year growth as BPS publishes it (var 104), one row per period: year, q, value."""
    g = read(OFF, "gdp_growth_q")
    g = g[g["cat_label"].str.contains("(y-on-y)", regex=False) & (g["item_label_n"] == item)]
    if g["item"].nunique() != 1:
        raise SystemExit(f"official item {item!r} matched {g['item'].nunique()} rows in var 104")
    if freq == "quarterly":
        g = g[g["period_label_n"].isin(QUARTERS)]
        g = g.assign(q=g["period_label_n"].map(QUARTERS))
    else:
        g = g[g["period_label_n"] == "Tahunan"].assign(q=0)
    return g[["year", "q", "value"]].astype({"year": int, "q": int}).sort_values(["year", "q"])


def yoy(levels: pd.DataFrame) -> pd.DataFrame:
    """Percent change on the same period a year earlier; a missing year is a hole, not a bridge."""
    lv = levels.set_index(["year", "q"])["level"]
    out = []
    for (y, q), v in lv.items():
        prev = lv.get((y - 1, q))
        g = (v / prev - 1) * 100 if prev is not None and prev and not pd.isna(prev) and not pd.isna(v) else None
        out.append({"year": y, "q": q, "value": g, "level": v})
    return pd.DataFrame(out).dropna(subset=["value"]).sort_values(["year", "q"])


# ── independent evidence ─────────────────────────────────────────────────────────────────
def ibs_quarterly() -> tuple[pd.DataFrame, dict]:
    d = read(IND, "ibs_index_q")
    d = d[(d["item_label_n"] == "JUMLAH") & d["period_label_n"].isin(QUARTERS)]
    lv = d.assign(q=d["period_label_n"].map(QUARTERS), level=d["value"])[["year", "q", "level"]]
    return yoy(lv.astype({"year": int, "q": int})), {"row": "JUMLAH (all industries)", "quarters": int(len(lv))}


def ports_quarterly(names=("ports_interisland_m",), from_year: int | None = None) -> tuple[pd.DataFrame, dict]:
    """Tonnes loaded + unloaded, summed over ports and both flows, months summed to quarters."""
    parts, need = [], 0
    for name in names:
        d = read(IND, name)
        d = d[d["period_label_n"].isin(MONTHS)]
        need += d["item"].nunique() * d["cat"].nunique() * 3
        parts.append(d)
    d = pd.concat(parts)
    d = d.assign(q=(d["period_label_n"].map(MONTHS) - 1) // 3 + 1)
    agg = d.groupby(["year", "q"]).agg(level=("value", "sum"), cells=("value", "count")).reset_index()
    if from_year:
        agg = agg[agg["year"] >= from_year - 1]
    incomplete = agg[agg["cells"] < need]
    agg = agg[agg["cells"] == need]
    info = {"series": list(names), "cells_per_quarter": int(need),
            "incomplete_quarters_dropped": [label(r.year, r.q) for r in incomplete.itertuples()]}
    return yoy(agg[["year", "q", "level"]].astype({"year": int, "q": int})), info


def electricity_annual() -> tuple[pd.DataFrame, dict]:
    d = read(IND, "electricity_prov_a")
    nat = d[d["item_label_n"] == "INDONESIA"].set_index("year")["value"]
    d = d[d["item_label_n"] != "INDONESIA"]
    agg = d.groupby("year").agg(level=("value", "sum"), provinces=("value", "count")).reset_index()
    years = sorted(agg["year"])
    info = {"provinces_per_year": {int(r.year): int(r.provinces) for r in agg.itertuples()},
            "years": [int(years[0]), int(years[-1])],
            "years_missing": sorted(set(range(years[0], years[-1] + 1)) - set(years)),
            "sum_vs_indonesia_row_max_abs_gwh": float(max((abs(r.level - nat.get(r.year)) for r in agg.itertuples()
                                                           if r.year in nat.index), default=float("nan")))}
    return yoy(agg.assign(q=0)[["year", "q", "level"]].astype({"year": int, "q": int})), info


def mining_annual(item: str) -> tuple[pd.DataFrame, dict]:
    d = read(IND, "mining_a")
    d = d[d["item_label_n"] == item]
    years = sorted(d["year"].astype(int))
    info = {"item": item, "years": [years[0], years[-1]],
            "years_missing": sorted(set(range(years[0], years[-1] + 1)) - set(years))}
    return yoy(d.assign(q=0, level=d["value"])[["year", "q", "level"]].astype({"year": int, "q": int})), info


# ── the sector rule (G-G1 to G-G4) ────────────────────────────────────────────────────────
def gap_test(gaps: np.ndarray, lags: int) -> dict:
    n = len(gaps)
    if n < 2:
        return {"n": n, "m": float(np.mean(gaps)) if n else None, "se": None, "t": None, "p": None,
                "p_normal": None, "df": None}
    res = sm.OLS(gaps, np.ones(n)).fit(cov_type="HAC", cov_kwds={"maxlags": lags}, use_t=True)
    se, t = float(res.bse[0]), float(res.tvalues[0])
    return {"n": n, "m": float(np.mean(gaps)), "se": se, "t": t, "p": float(res.pvalues[0]),
            "p_normal": float(2 * stats.norm.sf(abs(t))), "df": n - 1}


def outcome(m, p, margin) -> str:
    if m is None or p is None:
        return "inconclusive"
    if abs(m) <= margin and p >= ALPHA:
        return "agrees"
    if abs(m) > margin and p < ALPHA:
        return "disagrees"
    return "inconclusive"


def role(r, fitted: set, tested: set) -> str:
    """What a row actually did: entered the fit, entered the test, excluded by rule, or not used."""
    key = (int(r.year), int(r.q))
    if key in fitted:
        return "fitted"
    if key in tested:
        return "tested"
    if EXCLUDED[0] <= r.year <= EXCLUDED[1]:
        return "excluded"
    return "unused"


def span(rows) -> list | None:
    rows = list(rows)
    return [label(*rows[0]), label(*rows[-1])] if rows else None


def sector_rule(off: pd.DataFrame, ind: pd.DataFrame, freq: str, margin: float, train_years=TRAIN,
                test_from=TEST_FROM) -> dict:
    d = off.rename(columns={"value": "official"}).merge(
        ind.rename(columns={"value": "indicator", "level": "indicator_level"}), on=["year", "q"], how="outer")
    d = d.sort_values(["year", "q"])
    d["set"] = d["year"].map(which)
    both = d.dropna(subset=["official", "indicator"])
    tr = both[(both["year"] >= train_years[0]) & (both["year"] <= train_years[1])]
    X = sm.add_constant(tr["indicator"].values)
    fit = sm.OLS(tr["official"].values, X).fit()
    fit_hac = sm.OLS(tr["official"].values, X).fit(cov_type="HAC", cov_kwds={"maxlags": LAGS[freq]})
    a, b = (float(x) for x in fit.params)
    d["fitted"] = a + b * d["indicator"]
    d["gap"] = d["official"] - d["fitted"]
    te = d[(d["year"] >= test_from) & (d["set"] == "test")].dropna(subset=["gap"])
    g = gap_test(te["gap"].values, LAGS[freq])
    out = outcome(g["m"], g["p"], margin)
    fitted = {(int(y), int(q)) for y, q in zip(tr["year"], tr["q"])}
    tested = {(int(y), int(q)) for y, q in zip(te["year"], te["q"])}
    series = [{"period": label(r.year, r.q), "year": int(r.year), "q": int(r.q), "set": r.set,
               "role": role(r, fitted, tested), "official": r.official, "indicator": r.indicator,
               "fitted": r.fitted, "gap": r.gap}
              for r in d.itertuples() if not (pd.isna(r.official) and pd.isna(r.indicator))]
    # ── sensitivities, deciding nothing ──
    sens = {}
    if g["n"] >= 2:
        xbar = np.array([1.0, float(te["indicator"].mean())])
        for key, cov in (("fit_uncertainty_ols", fit.cov_params()), ("fit_uncertainty_hac", fit_hac.cov_params())):
            v = g["se"] ** 2 + float(xbar @ np.asarray(cov) @ xbar)
            t = g["m"] / math.sqrt(v)
            p = float(2 * stats.t.sf(abs(t), g["n"] - 1))
            sens[key] = {"se": math.sqrt(v), "t": t, "p": p, "outcome_if_it_decided": outcome(g["m"], p, margin),
                         "fit_cov": "OLS" if key.endswith("ols") else f"Newey-West, {LAGS[freq]} lags"}
        iid = stats.ttest_1samp(te["gap"].values, 0.0)
        sens["iid_t"] = {"p": float(iid.pvalue), "outcome_if_it_decided": outcome(g["m"], float(iid.pvalue), margin)}
        sens["normal_p"] = {"p": g["p_normal"], "outcome_if_it_decided": outcome(g["m"], g["p_normal"], margin)}
    slope_t = b / float(fit.bse[1]) if float(fit.bse[1]) else None
    return {
        "outcome": out, "margin_pp": margin, "alpha": ALPHA, "freq": freq, "lags": LAGS[freq],
        "fit": {"a": a, "b": b, "r2": float(fit.rsquared), "n_train": int(len(tr)),
                "train_years": list(train_years), "b_se": float(fit.bse[1]), "slope_t": slope_t,
                "resid_sd": float(np.std(fit.resid, ddof=2)) if len(tr) > 2 else None,
                "train_periods": [int(tr["year"].min()), int(tr["year"].max())],
                "fitted_span": span(zip(tr["year"], tr["q"]))},
        "test": {**g, "periods": [label(r.year, r.q) for r in te.itertuples()],
                 "first": label(te.iloc[0].year, te.iloc[0].q) if len(te) else None,
                 "last": label(te.iloc[-1].year, te.iloc[-1].q) if len(te) else None,
                 "last_year": int(te["year"].max()) if len(te) else None,
                 "official_mean": float(te["official"].mean()) if len(te) else None,
                 "fitted_mean": float(te["fitted"].mean()) if len(te) else None,
                 "indicator_mean": float(te["indicator"].mean()) if len(te) else None},
        "descriptors": {"r2_train": float(fit.rsquared), "slope_t": slope_t, "n_fitted": int(len(tr)),
                        "n_tested": g["n"], "weak": float(fit.rsquared) < WEAK_R2, "weak_r2_below": WEAK_R2},
        "sensitivities": sens,
        "windows": {"fitted": [int(tr["year"].min()), int(tr["year"].max())] if len(tr) else None,
                    "tested": [int(te["year"].min()), int(te["year"].max())] if len(te) else None,
                    "excluded": list(EXCLUDED)},
        "series": series,
    }


def summarise(rec: dict, labels: dict) -> list:
    """The sensitivities as one list: what each would say if it decided, beside the registered outcome."""
    out = []
    for key, what in labels.items():
        s = rec.get("sensitivities", {}).get(key)
        if s:
            out.append({"key": key, "what": what, "outcome_if_it_decided": s["outcome_if_it_decided"],
                        "p": s.get("p"), "same_as_registered": s["outcome_if_it_decided"] == rec["outcome"]})
    return out


SECTOR_SENS = {"fit_uncertainty_ols": "counting the fitted line's own uncertainty (OLS)",
               "fit_uncertainty_hac": "counting the fitted line's own uncertainty (Newey-West)",
               "iid_t": "an ordinary t test on the tested gaps",
               "normal_p": "the normal distribution in place of Student's t"}


def previous(gid: str) -> dict:
    f = DATA / f"check_{gid}.json"
    return json.loads(f.read_text()) if f.exists() else {}


def record(gid: str, body: dict, revisions: list | None = None, **extra) -> dict:
    g = GATE[gid]
    old = previous(gid)
    history = old.get("run_history") or ([{"computed": old.get("computed"), "freeze_digest": old.get("freeze_digest"),
                                           "outcome": old.get("outcome"), "status": old.get("status")}]
                                         if old.get("outcome") else [])
    now = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    if not history or history[-1].get("freeze_digest") != RUN["digest"]:
        history = history + [{"computed": now, "freeze_digest": RUN["digest"], "outcome": body["outcome"],
                              "status": OUTCOME_STATUS[body["outcome"]]}]
    else:
        history[-1] = {"computed": now, "freeze_digest": RUN["digest"], "outcome": body["outcome"],
                       "status": OUTCOME_STATUS[body["outcome"]]}
    rec = {"id": gid, "name": g["name"], "rule": g["rule"], "threshold": g["threshold"],
           "pair": SECTOR_PAIRS.get(gid), "outcome": body["outcome"], "status": OUTCOME_STATUS[body["outcome"]],
           "caveats": CAVEATS[gid], "deviation": None, "freeze_digest": RUN["digest"], "computed": now,
           "revisions": revisions or [], "run_history": history, **body, **extra}
    (DATA / f"check_{gid}.json").write_text(json.dumps(clean(rec), indent=1, ensure_ascii=False))
    return rec


REV_SECTOR = ["2026-09-26, on review: sensitivities that decide nothing (the fitted line's own uncertainty, "
              "an ordinary t test, the normal p) and descriptors (training R-squared, slope t, n) added; "
              "each row's role recorded. The registered outcome is unchanged."]


def g1() -> dict:
    off = official_growth("Industri Pengolahan Non Migas", "quarterly")
    ind, info = ibs_quarterly()
    body = sector_rule(off, ind, "quarterly", SECTOR_PAIRS["G-G1"]["margin_pp"])
    body["sensitivity_list"] = summarise(body, SECTOR_SENS)
    return record("G-G1", body, REV_SECTOR, official_item="Industri Pengolahan Non Migas", indicator_info=info)


def g2() -> dict:
    margin = SECTOR_PAIRS["G-G2"]["margin_pp"]
    off = official_growth("3. Angkutan Laut", "quarterly")
    ind, info = ports_quarterly()
    body = sector_rule(off, ind, "quarterly", margin)
    # without the year the port series changed coverage: same fit, tested from the year after
    nb = sector_rule(off, ind, "quarterly", margin, test_from=PORT_BREAK_YEAR + 1)
    body["sensitivities"]["without_break_year"] = {
        "p": nb["test"]["p"], "m": nb["test"]["m"], "n": nb["test"]["n"], "first": nb["test"]["first"],
        "outcome_if_it_decided": nb["outcome"], "break_year": PORT_BREAK_YEAR}
    labels = {**SECTOR_SENS, "without_break_year": f"leaving out {PORT_BREAK_YEAR}, when the port series changed coverage"}
    body["sensitivity_list"] = summarise(body, labels)
    offh = official_growth("H. Transportasi dan Pergudangan", "quarterly")
    s1 = sector_rule(offh, ind, "quarterly", margin)
    ind2, info2 = ports_quarterly(("ports_interisland_m", "ports_international_m"), from_year=2018)
    s2 = sector_rule(off, ind2, "quarterly", margin, train_years=(2018, TRAIN[1]))
    sens = {
        "transport_and_storage": {"what": "official transport and storage against the same port cargo",
                                  "outcome_if_it_decided": s1["outcome"], "fit": s1["fit"], "test": s1["test"]},
        "with_international": {"what": "sea transport against inter-island plus international cargo at the main "
                                       "ports; international cargo starts in 2017, so growth starts in 2018 and the "
                                       "relation is fitted on 2018-2019 only",
                               "outcome_if_it_decided": s2["outcome"], "fit": s2["fit"], "test": s2["test"],
                               "indicator_info": info2},
    }
    rev = REV_SECTOR + [f"2026-09-26, on review: a sensitivity leaving out {PORT_BREAK_YEAR} (the port series' "
                        "coverage change) added; it decides nothing."]
    return record("G-G2", body, rev, official_item="3. Angkutan Laut", indicator_info=info, sensitivity=sens)


def g3() -> dict:
    off = official_growth("D. Pengadaan Listrik dan Gas", "annual")
    ind, info = electricity_annual()
    body = sector_rule(off, ind, "annual", SECTOR_PAIRS["G-G3"]["margin_pp"])
    body["sensitivity_list"] = summarise(body, SECTOR_SENS)
    return record("G-G3", body, REV_SECTOR, official_item="D. Pengadaan Listrik dan Gas", indicator_info=info)


def combine(outs) -> str:
    outs = tuple(outs)
    return "agrees" if all(o == "agrees" for o in outs) else "disagrees" if "disagrees" in outs else "inconclusive"


def g4() -> dict:
    m = SECTOR_PAIRS["G-G4"]["margin_pp"]
    coal_ind, ci = mining_annual("Batu Bara")
    coal = sector_rule(official_growth("2. Pertambangan Batubara dan Lignit", "annual"), coal_ind, "annual", m["coal"])
    ore_ind, oi = mining_annual("Bijih Nikel")
    ore = sector_rule(official_growth("3. Pertambangan Bijih Logam", "annual"), ore_ind, "annual", m["metal_ores"])
    combined = combine((coal["outcome"], ore["outcome"]))
    for c in (coal, ore):
        c["sensitivity_list"] = summarise(c, SECTOR_SENS)
    sens = {k: {"outcome_if_it_decided": combine((coal["sensitivities"][k]["outcome_if_it_decided"],
                                                   ore["sensitivities"][k]["outcome_if_it_decided"])),
                "coal": coal["sensitivities"][k]["outcome_if_it_decided"],
                "metal_ores": ore["sensitivities"][k]["outcome_if_it_decided"]} for k in SECTOR_SENS}
    body = {"outcome": combined, "sensitivities": sens,
            "clauses": {"coal": {**coal, "official_item": "2. Pertambangan Batubara dan Lignit", "indicator_info": ci},
                        "metal_ores": {**ore, "official_item": "3. Pertambangan Bijih Logam", "indicator_info": oi}}}
    body["sensitivity_list"] = summarise(body, SECTOR_SENS)
    body["descriptors"] = {"weak": any(c["descriptors"]["weak"] for c in (coal, ore))}
    return record("G-G4", body, REV_SECTOR)


# ── G-G5 provinces ────────────────────────────────────────────────────────────────────────
def province_ok(p: str, year: int, gid: str) -> bool:
    if p in PAPUA:
        return False
    if p in KALTIM:
        return year >= KALTIM_FROM[gid]
    return True


def g5() -> dict:
    th = GATE["G-G5"]["threshold"]
    o = read(OFF, "gdp_growth_a")
    o = o.assign(p=o["item_label"].map(prov))
    o = o[o["p"] != "INDONESIA"][["p", "year", "value"]].rename(columns={"value": "official"})
    e = read(IND, "electricity_prov_a")
    e = e.assign(p=e["item_label"].map(prov))
    e = e[e["p"] != "INDONESIA"]
    lv = e.set_index(["p", "year"])["value"]
    eg = [{"p": p, "year": y, "electricity": (v / lv[(p, y - 1)] - 1) * 100}
          for (p, y), v in lv.items() if (p, y - 1) in lv.index]
    d = o.merge(pd.DataFrame(eg), on=["p", "year"])
    d = d[[province_ok(r.p, r.year, "G-G5") for r in d.itertuples()]]
    years = []
    for y, g in d.groupby("year"):
        if len(g) < 3:
            continue
        rho, pv = stats.spearmanr(g["official"], g["electricity"])
        st = which(int(y))
        years.append({"year": int(y), "set": st, "role": {"train": "fitted", "test": "tested"}.get(st, st),
                      "n": int(len(g)), "rho": float(rho), "p": float(pv),
                      "provinces": [{"province": r.p, "official": r.official, "electricity": r.electricity}
                                    for r in g.sort_values("p").itertuples()]})
    test = [r["rho"] for r in years if r["set"] == "test"]
    train = [r["rho"] for r in years if r["set"] == "train"]
    med = float(np.median(test)) if test else None
    out = ("inconclusive" if med is None else "agrees" if med >= th["agree_rho"]
           else "disagrees" if med <= th["disagree_rho"] else "inconclusive")
    body = {"outcome": out, "median_rho_test": med, "median_rho_train": float(np.median(train)) if train else None,
            "test_years": [r["year"] for r in years if r["set"] == "test"],
            "train_years": [r["year"] for r in years if r["set"] == "train"],
            "years_at_or_above_agree": [r["year"] for r in years if r["rho"] >= th["agree_rho"]],
            "years": years,
            "windows": {"fitted": [min(r["year"] for r in years if r["set"] == "train"),
                                   max(r["year"] for r in years if r["set"] == "train")],
                        "tested": [min(r["year"] for r in years if r["set"] == "test"),
                                   max(r["year"] for r in years if r["set"] == "test")],
                        "excluded": list(EXCLUDED)},
            "province_rule": "Papua, Papua Barat and the four provinces created from them in 2022 are dropped from "
                             f"every year. Kalimantan Timur and Kalimantan Utara enter from growth year "
                             f"{KALTIM_FROM['G-G5']}.",
            "kaltim_from": KALTIM_FROM["G-G5"],
            "holes_years": [y for y in range(years[0]["year"], years[-1]["year"] + 1)
                            if y not in {r["year"] for r in years}]}
    return record("G-G5", body, ["2026-09-26, on review: the province rule reworded to what is applied; row "
                                 "roles and the years reaching the agree bar recorded. Outcome unchanged."])


# ── G-G6 household spending ──────────────────────────────────────────────────────────────
def growth_by(df: pd.DataFrame, key: str) -> pd.DataFrame:
    lv = df.set_index([key, "year"])["value"]
    return pd.DataFrame([{key: k, "year": y, "g": (v / lv[(k, y - 1)] - 1) * 100}
                         for (k, y), v in lv.items() if (k, y - 1) in lv.index and lv[(k, y - 1)]
                         and not pd.isna(v) and not pd.isna(lv[(k, y - 1)])])


def band(train: pd.Series, test_mean, k: float) -> dict:
    mu, sd = float(train.mean()), float(train.std(ddof=1)) if len(train) > 1 else None
    inside = None if sd is None or test_mean is None else abs(test_mean - mu) <= k * sd
    return {"train_mean": mu, "train_sd": sd, "lo": None if sd is None else mu - k * sd,
            "hi": None if sd is None else mu + k * sd, "in_band": inside}


def band_role(year: int) -> str:
    if BAND_YEARS[0] <= year <= BAND_YEARS[1]:
        return "fitted"
    if year >= TEST_FROM:
        return "tested"
    if EXCLUDED[0] <= year <= EXCLUDED[1]:
        return "excluded"
    return "unused"


def g6() -> dict:
    th = GATE["G-G6"]["threshold"]
    h = read(OFF, "pdrb_expend_q_b")
    h = h[(h["cat_label_n"] == "Pengeluaran Konsumsi Rumah Tangga") & (h["period_label_n"] == "Tahunan")]
    h = h.assign(p=h["item_label"].map(prov))
    h = h[h["p"] != "TOTAL"]
    s = pd.read_parquet(IND / "susenas.parquet")
    s = s[s["component"] == "Jumlah"].assign(p=lambda x: x["province"].map(prov))
    sn = s[s["p"] == "INDONESIA"]
    s = s[s["p"] != "INDONESIA"]
    hg = growth_by(h[["p", "year", "value"]], "p").rename(columns={"g": "accounts"})
    sg = growth_by(s[["p", "year", "value"]].dropna(), "p").rename(columns={"g": "survey"})
    d = hg.merge(sg, on=["p", "year"])
    all_provinces = sorted(set(h["p"]))
    d = d[[province_ok(r.p, r.year, "G-G6") for r in d.itertuples()]]
    d["gap"] = d["accounts"] - d["survey"]
    d["set"] = d["year"].map(which)
    rows = []
    for p, g in d.groupby("p"):
        tr = g[(g["year"] >= BAND_YEARS[0]) & (g["year"] <= BAND_YEARS[1])]["gap"]
        te = g[g["set"] == "test"]
        tm = float(te["gap"].mean()) if len(te) else None
        b = band(tr, tm, th["band_sd"])
        rows.append({"province": p, "n_train": int(len(tr)), "n_test": int(len(te)), "test_mean": tm, **b,
                     "band_years": [int(g[g["year"].between(*BAND_YEARS)]["year"].min()),
                                    int(g[g["year"].between(*BAND_YEARS)]["year"].max())],
                     "series": [{"year": int(r.year), "set": r.set, "role": band_role(int(r.year)),
                                 "accounts": r.accounts, "survey": r.survey, "gap": r.gap}
                                for r in g.sort_values("year").itertuples()]})
    judged = [r for r in rows if r["in_band"] is not None and r["n_train"] >= 2 and r["n_test"] >= 1]
    share = sum(r["in_band"] for r in judged) / len(judged) if judged else None
    out = ("inconclusive" if share is None else "agrees" if share >= th["agree_share"]
           else "disagrees" if share < th["disagree_share"] else "inconclusive")
    hn_ = read(OFF, "gdp_expend_q_b")
    hn_ = hn_[(hn_["item"] == 100) & (hn_["period_label_n"] == "Tahunan")][["year", "value"]].assign(k="ID")
    ng = growth_by(hn_, "k").rename(columns={"g": "accounts"}).merge(
        growth_by(sn[["year", "value"]].assign(k="ID"), "k").rename(columns={"g": "survey"}), on=["k", "year"])
    ng["gap"] = ng["accounts"] - ng["survey"]
    ng["set"] = ng["year"].map(which)
    ntr = ng[(ng["year"] >= BAND_YEARS[0]) & (ng["year"] <= BAND_YEARS[1])]["gap"]
    nte = ng[ng["set"] == "test"]["gap"]
    national = {**band(ntr, float(nte.mean()) if len(nte) else None, th["band_sd"]),
                "test_mean": float(nte.mean()) if len(nte) else None, "n_test": int(len(nte)),
                "series": [{"year": int(r.year), "set": r.set, "role": band_role(int(r.year)), "accounts": r.accounts,
                            "survey": r.survey, "gap": r.gap} for r in ng.sort_values("year").itertuples()],
                "accounts_source": "gdp_expend_q_b (var 1955) item 100, household consumption, current prices",
                "survey_source": "Susenas table 945, Indonesia row, Jumlah"}
    half = [th["band_sd"] * r["train_sd"] for r in judged if r["train_sd"] is not None]
    body = {"outcome": out, "share_in_band": share, "n_provinces": len(judged),
            "n_in_band": sum(bool(r["in_band"]) for r in judged),
            "n_provinces_in_accounts": len(all_provinces),
            "dropped_provinces": sorted(set(all_provinces) - {r["province"] for r in judged}),
            "band_years": list(BAND_YEARS),
            "test_years": sorted(int(y) for y in d[d["set"] == "test"]["year"].unique()),
            "band_half_width": {"min": min(half), "median": float(np.median(half)), "max": max(half)},
            "provinces": sorted(rows, key=lambda r: r["province"]), "national": national,
            "province_rule": "Papua, Papua Barat and the four provinces created from them in 2022 are dropped from "
                             "every year. Kalimantan Timur and Kalimantan Utara enter from growth year "
                             f"{KALTIM_FROM['G-G6']}: the survey reports Kalimantan Utara inside Kalimantan Timur "
                             "until 2014.",
            "kaltim_from": KALTIM_FROM["G-G6"],
            "descriptors": {"weak": True, "weak_why": "band_half_width"}}
    dev = None
    if any(r["province"] in KALTIM for r in judged):
        kt = [r for r in judged if r["province"] in KALTIM][0]["band_years"]
        dev = (f"For Kalimantan Timur and Kalimantan Utara the band is built from {kt[0]}-{kt[1]}, not "
               f"{BAND_YEARS[0]}-{BAND_YEARS[1]}, because the survey reports them as one province until 2014 while "
               "the accounts report them separately.")
    return record("G-G6", body, ["2026-09-26, on review: band years, row roles and band widths recorded. "
                                 "Outcome unchanged."], deviation=dev)


# ── G-G7 trade as partners record it ─────────────────────────────────────────────────────
AGGREGATE_REPORTERS = {97, 0}   # European Union and World: a total of other reporters


def band_test(rows: list, key: str, years_band, k: float, test_rows=None) -> dict:
    vals = [r[key] for r in rows if years_band[0] <= r["year"] <= years_band[1]]
    mu, sd = float(np.mean(vals)), float(np.std(vals, ddof=1))
    lo, hi = mu - k * sd, mu + k * sd
    tr = [r for r in (test_rows if test_rows is not None else rows) if r["year"] >= TEST_FROM]
    outside = [r["year"] for r in tr if not (lo <= r[key] <= hi)]
    out = ("inconclusive" if not tr else "agrees" if not outside
           else "inconclusive" if len(outside) == 1 else "disagrees")
    return {"band": {"mean": mu, "sd": sd, "lo": lo, "hi": hi, "k": k, "years": list(years_band)},
            "test_years": [r["year"] for r in tr], "years_outside": outside, "n_outside": len(outside),
            "outcome": out}


def g7() -> dict:
    th = GATE["G-G7"]["threshold"]
    c = pd.read_parquet(IND / "comtrade_mirror.parquet")
    ex = c[c["series"] == "idn_export_to_world"].groupby("year")["value_usd"].sum()
    im = c[(c["series"] == "partners_import_from_idn") & ~c["reporter"].isin(AGGREGATE_REPORTERS | {360})]
    names = im.drop_duplicates("reporter").set_index("reporter")["reporter_name"].to_dict()
    last = int(ex.index.max())
    panel = set.intersection(*[set(im[im["year"] == y]["reporter"]) for y in range(BAND_YEARS[0], last + 1)])
    regular = set.intersection(*[set(im[im["year"] == y]["reporter"]) for y in range(BAND_YEARS[0], BAND_YEARS[1] + 1)])
    v19 = im[im["year"] == BAND_YEARS[1]].groupby("reporter")["value_usd"].sum()
    reg_total = float(v19[list(regular)].sum())
    bp_f = IND / "comtrade_idn_exports_by_partner.parquet"
    bp = pd.read_parquet(bp_f) if bp_f.exists() else None
    rows = []
    for y in sorted(ex.index):
        allr = im[im["year"] == y]
        have = set(allr["reporter"])
        pan = allr[allr["reporter"].isin(panel)]
        missing = sorted(regular - have, key=lambda r: -float(v19.get(r, 0)))
        row = {"year": int(y), "set": which(int(y)), "role": "before" if y < BAND_YEARS[0] else band_role(int(y)),
               "exports_fob_usd": float(ex[y]), "partners_all_cif_usd": float(allr["value_usd"].sum()),
               "partners_panel_cif_usd": float(pan["value_usd"].sum()),
               "reporters_all": int(len(have)), "reporters_panel": int(pan["reporter"].nunique()),
               "ratio_all": float(allr["value_usd"].sum() / ex[y]),
               "ratio_panel_world": float(pan["value_usd"].sum() / ex[y]),
               "regular_coverage": float(v19[[r for r in regular if r in have]].sum() / reg_total),
               "regular_missing": [{"reporter": int(r), "name": names.get(r),
                                    "share_2019": float(v19.get(r, 0)) / float(v19.sum())} for r in missing]}
        if bp is not None:
            b = bp[bp["year"] == y]
            matched = b[b["partner"].isin(panel)]
            row["idn_exports_to_panel_usd"] = float(matched["value_usd"].sum())
            row["panel_partners_matched"] = int(matched["partner"].nunique())
            row["ratio_panel_matched"] = (float(pan["value_usd"].sum()) / float(matched["value_usd"].sum())
                                          if float(matched["value_usd"].sum()) else None)
        rows.append(row)
    reg = band_test(rows, "ratio_all", BAND_YEARS, th["band_sd"])          # the registered reading
    sens = {}
    if bp is not None:
        mt = band_test([r for r in rows if r.get("ratio_panel_matched") is not None], "ratio_panel_matched",
                       BAND_YEARS, th["band_sd"])
        sens["panel_matched"] = {**mt, "outcome_if_it_decided": mt["outcome"], "panel_size": len(panel),
                                 "partners_unmatched": sorted(int(p) for p in panel - set(bp["partner"]))}
    complete = [r for r in rows if r["regular_coverage"] >= COMPLETE_SHARE]
    cp = band_test(rows, "ratio_all", BAND_YEARS, th["band_sd"], test_rows=complete)
    sens["complete_years"] = {**cp, "outcome_if_it_decided": cp["outcome"], "complete_share": COMPLETE_SHARE,
                              "complete_test_years": [r["year"] for r in complete if r["year"] >= TEST_FROM]}
    pw = band_test(rows, "ratio_panel_world", BAND_YEARS, th["band_sd"])
    sens["panel_over_world"] = {**pw, "outcome_if_it_decided": pw["outcome"], "panel_size": len(panel),
                                "note": "the reading the first published build used as the status (reverted)"}
    lab = {"complete_years": "allowing for partners who have not yet reported (complete-reporting years only)",
           "panel_matched": "the same partners every year, against Indonesia's exports to those partners",
           "panel_over_world": "the same partners every year, against Indonesia's exports to the world"}
    slist = [{"key": k, "what": lab[k], "outcome_if_it_decided": sens[k]["outcome_if_it_decided"],
              "same_as_registered": sens[k]["outcome_if_it_decided"] == reg["outcome"]} for k in lab if k in sens]
    band_rows = [r for r in rows if BAND_YEARS[0] <= r["year"] <= BAND_YEARS[1]]
    body = {"outcome": reg["outcome"], "band": reg["band"], "test_years": reg["test_years"],
            "years_outside": reg["years_outside"], "n_outside": reg["n_outside"], "band_years": list(BAND_YEARS),
            "reporters_band_min": min(r["reporters_all"] for r in band_rows),
            "panel_size": len(panel), "panel_years": [BAND_YEARS[0], last], "regular_reporters": len(regular),
            "panel_share_of_all_2019": float(rows[[r["year"] for r in rows].index(BAND_YEARS[1])]["partners_panel_cif_usd"]
                                             / rows[[r["year"] for r in rows].index(BAND_YEARS[1])]["partners_all_cif_usd"]),
            "sensitivities": sens, "sensitivity_list": slist, "series": rows,
            "source": "UN Comtrade public API (preview), HS, cmdCode TOTAL, totals only"}
    rev = ["2026-09-26, on review: read as registered (all reporters' recorded imports over Indonesia's exports). "
           "The first published build (2026-09-25) used a fixed panel of reporters as the status; that departure "
           "changed the outcome from disagrees to inconclusive, so it is reverted. The panel, now also against "
           "Indonesia's exports to the same partners, and a complete-reporting-years reading are shown as "
           "sensitivities that decide nothing."]
    return record("G-G7", body, rev)


# ── G-G8 steadiness ──────────────────────────────────────────────────────────────────────
def g8(r1: dict, r2: dict) -> dict:
    floor = GATE["G-G8"]["threshold"]["ratio_floor"]
    pairs = {}
    for key, rec in (("manufacturing", r1), ("sea_transport", r2)):
        s = pd.DataFrame(rec["series"]).dropna(subset=["official", "indicator"])
        per = {}
        for name, (a, b) in STEADY_PERIODS.items():
            x = s[(s["year"] >= a) & (s["year"] <= b)]
            so, si = float(x["official"].std(ddof=1)), float(x["indicator"].std(ddof=1))
            per[name] = {"years": [a, min(b, int(x["year"].max()))] if len(x) else [a, b], "n": int(len(x)),
                         "sd_official": so, "sd_indicator": si, "ratio": so / si if si else None}
        base = per["base"]["ratio"]
        rel = {k: (per[k]["ratio"] / base if base and per[k]["ratio"] is not None else None) for k in ("mid", "late")}
        fell = any(v is not None and v < floor for v in rel.values())
        pairs[key] = {"periods": per, "relative_to_base": rel, "fell_below_floor": fell, "from_check": rec["id"]}
    f = [p["fell_below_floor"] for p in pairs.values()]
    out = "disagrees" if all(f) else "agrees" if not any(f) else "inconclusive"
    return record("G-G8", {"outcome": out, "ratio_floor": floor, "pairs": pairs,
                           "base_years": list(STEADY_PERIODS["base"]),
                           "descriptors": {"weak": True, "weak_why": "floor_and_pairs"}},
                  ["2026-09-26, on review: base years recorded. Outcome unchanged."])


# ── descriptive: PortWatch (not a gate) ──────────────────────────────────────────────────
def portwatch_panel() -> dict:
    f = IND / "portwatch.parquet"
    if not f.exists():
        return {"available": False}
    pw = pd.read_parquet(f, columns=["date", "portid", "portcalls", "import", "export"])
    pw["date"] = pd.to_datetime(pw["date"].astype(str).str[:10])
    day = pw.groupby("date")[["portcalls", "import", "export"]].sum()
    day["cargo"] = day["import"] + day["export"]
    q = day.groupby([day.index.year, day.index.quarter]).agg(
        portcalls=("portcalls", "sum"), cargo=("cargo", "sum"), days=("portcalls", "size"))
    q.index.names = ["year", "q"]
    q = q.reset_index()
    q["days_in_quarter"] = [len(pd.period_range(pd.Period(f"{y}Q{k}", freq="Q").start_time,
                                                pd.Period(f"{y}Q{k}", freq="Q").end_time, freq="D"))
                            for y, k in zip(q["year"], q["q"])]
    full = q[q["days"] == q["days_in_quarter"]]
    calls = yoy(full.rename(columns={"portcalls": "level"})[["year", "q", "level"]])
    cargo = yoy(full.rename(columns={"cargo": "level"})[["year", "q", "level"]])
    sea = official_growth("3. Angkutan Laut", "quarterly")
    trn = official_growth("H. Transportasi dan Pergudangan", "quarterly")
    ge = read(OFF, "gdp_expend_q_a")
    ge = ge[ge["item"].isin([610, 710]) & ge["period_label_n"].isin(QUARTERS)]
    gt = ge.assign(q=ge["period_label_n"].map(QUARTERS)).groupby(["year", "q"])["value"].sum().reset_index()
    goods = yoy(gt.rename(columns={"value": "level"}).astype({"year": int, "q": int}))
    d = (calls.rename(columns={"value": "calls_yoy", "level": "calls"})
         .merge(cargo.rename(columns={"value": "cargo_yoy", "level": "cargo_t"}), on=["year", "q"], how="outer")
         .merge(sea.rename(columns={"value": "sea_transport_yoy"}), on=["year", "q"], how="left")
         .merge(trn.rename(columns={"value": "transport_yoy"}), on=["year", "q"], how="left")
         .merge(goods.rename(columns={"value": "goods_trade_yoy", "level": "goods_trade_level"}),
                on=["year", "q"], how="left")
         .sort_values(["year", "q"]))

    def corr(a, b, since):
        x = d[d["year"] >= since].dropna(subset=[a, b])
        return {"r": float(np.corrcoef(x[a], x[b])[0, 1]) if len(x) > 2 else None, "n": int(len(x)),
                "from": label(x.iloc[0].year, x.iloc[0].q) if len(x) else None}

    levels = full.assign(period=[label(y, k) for y, k in zip(full["year"], full["q"])])
    return {
        "available": True, "descriptive_only": True,
        "ports": int(pw["portid"].nunique()), "first_day": str(day.index.min().date()),
        "last_day": str(day.index.max().date()), "first_year": int(day.index.min().year),
        "quarters": [{"period": label(r.year, r.q), "year": int(r.year), "q": int(r.q), "calls_yoy": r.calls_yoy,
                      "cargo_yoy": r.cargo_yoy, "sea_transport_yoy": r.sea_transport_yoy,
                      "transport_yoy": r.transport_yoy, "goods_trade_yoy": r.goods_trade_yoy}
                     for r in d.itertuples()],
        "levels": [{"period": r.period, "portcalls": int(r.portcalls), "cargo_t": float(r.cargo)}
                   for r in levels.itertuples()],
        "correlations": {
            "calls_vs_sea_transport": {"since_2020": corr("calls_yoy", "sea_transport_yoy", 2020),
                                       "since_2022": corr("calls_yoy", "sea_transport_yoy", 2022)},
            "cargo_vs_goods_trade": {"since_2020": corr("cargo_yoy", "goods_trade_yoy", 2020),
                                     "since_2022": corr("cargo_yoy", "goods_trade_yoy", 2022)},
        },
        "what": "IMF PortWatch daily port calls and AIS-estimated international cargo (import + export, tonnes), "
                "summed over Indonesian ports; full quarters only; year-on-year change against official sea "
                "transport growth (var 104) and the volume of goods exports plus imports (var 1956, constant prices). "
                "Descriptive: PortWatch starts in 2019, too late for the pre-registered train/test split, so it "
                "decides nothing.",
    }


# ── context: what share of the economy the checks touch ─────────────────────────────────
SLICES = [  # (key, label, BPS items in var 65) — the whole economy, so the parts sum to GDP
    ("covered", "paired with evidence", [i for items in COVERED_ITEMS.values() for i in items]),
    ("services", "services other than sea transport", None),
    ("farming", "farming, forestry and fishing", ["A. Pertanian, Kehutanan, dan Perikanan"]),
    ("construction", "construction", ["F. Konstruksi"]),
    ("other_mining", "oil, gas and other mining", ["1. Pertambangan Minyak, Gas dan Panas Bumi",
                                                   "4. Pertambangan dan Penggalian Lainnya"]),
    ("refining", "coal products and oil refining", ["1. Industri Batubara dan Pengilangan Migas"]),
    ("water", "water and waste", ["E. Pengadaan Air, Pengelolaan Sampah, Limbah dan Daur Ulang"]),
    ("taxes", "taxes on products minus subsidies", ["B. PAJAK DIKURANG SUBSIDI ATAS PRODUK"]),
]


def provisional_years(note: str) -> list:
    """Years a BPS table note marks provisional ("Angka sementara", "sangat sementara", ...)."""
    note = re.sub(r"<[^>]+>", " ", note or "")
    return sorted({int(y) for y in re.findall(r"(20\d\d)[^.;\n]{0,40}?(?:angka\s+)?(?:sangat\s+)*sementara", note, re.I)}
                  | {int(y) for y in re.findall(r"(?:Data\s+)?(20\d\d)\s+adalah\s+angka\s+sementara", note, re.I)})


def context() -> dict:
    g = read(OFF, "gdp_industry_q")
    g = g[(g["cat_label_n"] == "Harga Berlaku") & (g["period_label_n"] == "Tahunan")]
    last = int(g["year"].max())
    y = g[g["year"] == last]
    val = y.set_index("item_label_n")["value"]
    gdp = float(val["C. PRODUK DOMESTIK BRUTO"])
    services = sum(float(v) for k, v in val.items() if any(k.startswith(s + " ") for s in SERVICE_SECTIONS))
    covered = {gid: sum(float(val[i]) for i in items) / gdp for gid, items in COVERED_ITEMS.items()}
    sea = float(val["3. Angkutan Laut"])
    slices = []
    for key, lab, items in SLICES:
        share = (services - sea) / gdp if key == "services" else sum(float(val[i]) for i in items) / gdp
        slices.append({"key": key, "label": lab, "share": share})
    q = read(OFF, "gdp_growth_q")
    q = q[q["period_label_n"].isin(QUARTERS)]
    lastq = q.sort_values(["year", "period"]).iloc[-1]
    om = json.loads((OFF / "meta.json").read_text())
    im = json.loads((IND / "meta.json").read_text())
    prov = {"official_gdp": provisional_years(om["gdp_industry_q"].get("note")),
            "electricity": provisional_years(im["electricity_prov_a"].get("note")),
            "mining": provisional_years(im["mining_a"].get("note"))}
    mining_src = re.sub(r"<[^>]+>", " ", im["mining_a"].get("note") or "")
    mining_src = re.search(r"Sumber\s*:\s*([^-\n]+?)\s*(?:-|$)", mining_src)
    return {"share_year": last, "gdp_current_idr_bn": gdp, "services_share": services / gdp,
            "services_unmeasured_share": (services - sea) / gdp, "covered_share_by_check": covered,
            "covered_share": sum(covered.values()), "slices": slices,
            "slices_sum": sum(s["share"] for s in slices),
            "official_latest": f"{int(lastq['year'])} {lastq['period_label_n']}",
            "official_latest_label": label(lastq["year"], QUARTERS[lastq["period_label_n"]]),
            "official_latest_year": int(lastq["year"]),
            "provisional": prov, "mining_source": mining_src.group(1).strip() if mining_src else None,
            "windows": {"train": list(TRAIN), "excluded": list(EXCLUDED), "test_from": TEST_FROM},
            "band_years": list(BAND_YEARS), "steady_base": list(STEADY_PERIODS["base"]),
            "disclosed": list(DISCLOSED)}


def main() -> None:
    require_thresholds()
    freezes = json.loads((DATA / "freeze.json").read_text()) if (DATA / "freeze.json").exists() else []
    if not freezes:
        raise SystemExit("no freeze record: run `make freeze` before any check")
    now, _ = fingerprint()
    if now != freezes[-1]["digest"]:
        raise SystemExit(f"code or inputs differ from the latest freeze ({freezes[-1]['digest'][:16]} -> {now[:16]}); "
                         "re-freeze deliberately (a new dated record) before running the checks")
    RUN.update({"digest": now, "frozen": freezes[-1]["frozen"]})
    r1, r2 = g1(), g2()
    recs = [r1, r2, g3(), g4(), g5(), g6(), g7(), g8(r1, r2)]
    (DATA / "portwatch_panel.json").write_text(json.dumps(clean(portwatch_panel()), indent=1))
    (DATA / "context.json").write_text(json.dumps(clean(context()), indent=1, ensure_ascii=False))
    for r in recs:
        extra = ""
        if "test" in r:
            t = r["test"]
            extra = f"m {t['m']:+.2f} pp, p {t['p']:.3f}, n {t['n']}" if t.get("p") is not None else ""
        hist = " -> ".join(h["outcome"] for h in r["run_history"])
        print(f"  {r['id']:5s} {r['outcome']:12s} {r['status']:9s} {r['name']}  {extra}  [runs: {hist}]")


if __name__ == "__main__":
    main()
