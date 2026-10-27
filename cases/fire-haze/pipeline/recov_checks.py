"""RE-P1 to RE-P9 (spec/revamp-2026-10.md) from the per-cell sums of recov_cells.py, with the gates' outcomes.

    python3 -I pipeline/recov_checks.py

Statistics (D-F12, fixed before computing): block bootstrap over the study's 1,539 cells of 0.25 degrees (each
resample draws 1,539 cells with replacement), 2,000 resamples, seed 20261022, one set of resamples for every check.
Each check is a one-sided test at alpha = 0.05 with the null hypothesis below; p = (1 + resamples on the null side) /
(2,000 + 1). Holm's correction runs across all nine RE-P checks (m = 9); RE-P7 to RE-P9 are not run and enter with
p = 1. A check passes only if its point estimate meets the spec's threshold AND its Holm-corrected test rejects.

    RE-P1  share back to forest 2025 (2015-burned, forest 2014): mineral minus peat >= 10 points; H0: difference <= 0
    RE-P2  same population, not burned again 2016-2024 minus burned again >= 15 points; H0: difference <= 0
    RE-P3  2015-burned peat that was non-forest in 2014: share forest 2025 < 10%; H0: share >= 15% ("upper bound
           under 15%")
    RE-P4  re-burned 2016-2020 among 2015 burns, peat / mineral >= 1.5; H0: ratio <= 1
    RE-P5  burning in 2026, land burned 2015 or 2019 against land unburned 2001-2025, Mantel-Haenszel risk ratio over
           strata of cell x soil >= 2; H0: ratio <= 1.5 ("lower bound above 1.5")
    RE-P6  on peat, annual hazard of the next burn in years 1-2 after a fire minus years 3-5 < 0; H0: difference >= 0

Primary inputs: burn record for RE-P1..P3 = MapBiomas Fire C2 unless RE-G3 demotes it, then MCD64A1 v061; for
RE-P4..P6 = MCD64A1 v061. Forest = MapBiomas land cover C5 forest group. Peat = GFW composite. Every other
combination is reported as a sensitivity run (point, 90% interval, unadjusted p), never Holm-tested.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import recov_common as rc  # noqa: E402
from recov_cells import CLASSES  # noqa: E402

T = pd.read_parquet(rc.OUT / "cells_stats.parquet")
N = len(T)
_idx = np.random.default_rng(rc.SEED).integers(0, N, size=(rc.N_BOOT, N))
K = np.zeros((rc.N_BOOT, N))
for _b in range(rc.N_BOOT):
    K[_b] = np.bincount(_idx[_b], minlength=N)


def c(name: str) -> np.ndarray:
    return T[name].to_numpy(dtype=float) if name in T.columns else np.zeros(N)


def tot(x: np.ndarray):
    """Point sum and the 2,000 bootstrap sums of a per-cell column."""
    return x.sum(), K @ x


def ratio(num, den):
    (pn, bn), (pd_, bd) = tot(num), tot(den)
    with np.errstate(invalid="ignore", divide="ignore"):
        return pn / pd_, bn / bd


HOLM_M = 9      # Holm across RE-P1..P9 as the spec says; the three not run enter with p = 1 (conservative)
GATES = {g: json.loads((rc.CHECKS / f"{g}.json").read_text()) for g in ("RE-G1", "RE-G2", "RE-G3")}
A1_SRC = "mb" if GATES["RE-G3"]["status"] == "pass" else "mcd"
SRC_NAME = {"mb": "MapBiomas Fire C2", "mcd": "MCD64A1 v061", "ttm": "Gaveau, Descals & Salim 2026 (Sentinel-2)"}
FOR_NAME = {"mb": "MapBiomas land cover C5 forest group", "jrc": "JRC TMF undisturbed, degraded or regrowth"}
PEAT_NAME = {"gfw": "GFW peat composite", "pg": "PEATGRIDS thickness > 0.05 m"}


def p1(s, f, p):
    sp, bp = ratio(c(f"p1_{s}_{f}_{p}_peat_f25"), c(f"p1_{s}_{f}_{p}_peat_n"))
    sm, bm = ratio(c(f"p1_{s}_{f}_{p}_min_f25"), c(f"p1_{s}_{f}_{p}_min_n"))
    return 100 * (sm - sp), 100 * (bm - bp), {"share_back_to_forest_peat_pct": round(100 * sp, 2),
                                              "share_back_to_forest_mineral_pct": round(100 * sm, 2),
                                              "population_peat_kha": round(c(f"p1_{s}_{f}_{p}_peat_n").sum() / 1e3, 1),
                                              "population_mineral_kha": round(c(f"p1_{s}_{f}_{p}_min_n").sum() / 1e3, 1)}


def p2(s, f):
    sa, ba = ratio(c(f"p2_{s}_{f}_again_f25"), c(f"p2_{s}_{f}_again_n"))
    sn, bn = ratio(c(f"p2_{s}_{f}_notagain_f25"), c(f"p2_{s}_{f}_notagain_n"))
    return 100 * (sn - sa), 100 * (bn - ba), {"share_forest_2025_burned_again_pct": round(100 * sa, 2),
                                              "share_forest_2025_not_burned_again_pct": round(100 * sn, 2),
                                              "burned_again_kha": round(c(f"p2_{s}_{f}_again_n").sum() / 1e3, 1),
                                              "not_burned_again_kha": round(c(f"p2_{s}_{f}_notagain_n").sum() / 1e3, 1)}


def p3(s, f, p):
    sh, bs = ratio(c(f"p3_{s}_{f}_{p}_f25"), c(f"p3_{s}_{f}_{p}_n"))
    return 100 * sh, 100 * bs, {"population_kha": round(c(f"p3_{s}_{f}_{p}_n").sum() / 1e3, 1)}


def p4(s, p):
    rp, bp = ratio(c(f"p4_{s}_{p}_peat_r5"), c(f"p4_{s}_{p}_peat_n"))
    rm, bm = ratio(c(f"p4_{s}_{p}_min_r5"), c(f"p4_{s}_{p}_min_n"))
    return rp / rm, bp / bm, {"reburn_5y_peat_pct": round(100 * rp, 2), "reburn_5y_mineral_pct": round(100 * rm, 2),
                              "burned_2015_peat_kha": round(c(f"p4_{s}_{p}_peat_n").sum() / 1e3, 1),
                              "burned_2015_mineral_kha": round(c(f"p4_{s}_{p}_min_n").sum() / 1e3, 1)}


def p5(p):
    num = np.zeros(N)
    den = np.zeros(N)
    crude = {}
    for sn in ("peat", "min"):
        nE, yE, nU, yU = (c(f"p5_{p}_{sn}_{k}") for k in ("nE", "yE", "nU", "yU"))
        Nn = nE + nU
        with np.errstate(invalid="ignore", divide="ignore"):
            num += np.where(Nn > 0, yE * nU / Nn, 0.0)
            den += np.where(Nn > 0, yU * nE / Nn, 0.0)
        crude[sn] = {"burned_2026_share_exposed_pct": round(100 * yE.sum() / nE.sum(), 3),
                     "burned_2026_share_unburned_since_2001_pct": round(100 * yU.sum() / nU.sum(), 3),
                     "exposed_kha": round(nE.sum() / 1e3, 1), "unburned_since_2001_kha": round(nU.sum() / 1e3, 1)}
    rr, brr = ratio(num, den)
    return rr, brr, {"by_soil_crude": crude}


def p6(s, p, soil="peat"):
    def h(js):
        ev = sum(c(f"p6_{s}_{p}_{soil}_ev{j}") for j in js)
        rk = sum(c(f"p6_{s}_{p}_{soil}_risk{j}") for j in js)
        return ratio(ev, rk)
    h12, b12 = h((1, 2))
    h35, b35 = h((3, 4, 5))
    yearly = {}
    for j in range(1, 6):
        hj, _ = ratio(c(f"p6_{s}_{p}_{soil}_ev{j}"), c(f"p6_{s}_{p}_{soil}_risk{j}"))
        yearly[str(j)] = round(100 * float(hj), 3)
    return 100 * (h12 - h35), 100 * (b12 - b35), {"annual_hazard_years_1_2_pct": round(100 * h12, 3),
                                                  "annual_hazard_years_3_5_pct": round(100 * h35, 3),
                                                  "annual_hazard_by_year_pct": yearly,
                                                  "fires_followed_kha": round(c(f"p6_{s}_{p}_{soil}_risk1").sum() / 1e3, 1)}


# (id, function, args, null side, null value, threshold test on the point estimate)
PRIMARY = {
    "RE-P1": (p1, (A1_SRC, "mb", "gfw"), "le", 0.0, lambda v: v >= 10.0),
    "RE-P2": (p2, (A1_SRC, "mb"), "le", 0.0, lambda v: v >= 15.0),
    "RE-P3": (p3, (A1_SRC, "mb", "gfw"), "ge", 15.0, lambda v: v < 10.0),
    "RE-P4": (p4, ("mcd", "gfw"), "le", 1.0, lambda v: v >= 1.5),
    "RE-P5": (p5, ("gfw",), "le", 1.5, lambda v: v >= 2.0),
    "RE-P6": (p6, ("mcd", "gfw"), "ge", 0.0, lambda v: v < 0.0),
}
SENS = {
    "RE-P1": [(p1, (s, f, p)) for s in ("mb", "mcd") for f in ("mb", "jrc") for p in ("gfw", "pg")],
    "RE-P2": [(p2, (s, f)) for s in ("mb", "mcd") for f in ("mb", "jrc")],
    "RE-P3": [(p3, (s, f, p)) for s in ("mb", "mcd") for f in ("mb", "jrc") for p in ("gfw", "pg")],
    "RE-P4": [(p4, (s, p)) for s in ("mcd", "mb") for p in ("gfw", "pg")],
    "RE-P5": [(p5, (p,)) for p in ("gfw", "pg")],
    "RE-P6": [(p6, (s, p)) for s in ("mcd", "mb", "ttm") for p in ("gfw", "pg")]
             + [(p6, (s, "gfw", "min")) for s in ("mcd", "mb", "ttm")],
}
PASS_MARK = {
    "RE-P1": "At least 10 points lower on peat (lower bound above 0)",
    "RE-P2": "At least 15 points less likely to be forest in 2025 (an association)",
    "RE-P3": "Under 10% forest in 2025 (upper bound under 15%)",
    "RE-P4": "At least 1.5 times higher on peat",
    "RE-P5": "At least twice as likely to burn in 2026 (lower bound above 1.5)",
    "RE-P6": "Lower in years 1-2",
}
UNITS = {"RE-P1": "percentage points (mineral minus peat)", "RE-P2": "percentage points (not again minus again)",
         "RE-P3": "% of the area forest in 2025", "RE-P4": "ratio of five-year re-burn shares, peat / mineral",
         "RE-P5": "Mantel-Haenszel risk ratio over cell x soil strata",
         "RE-P6": "percentage points of annual hazard, years 1-2 minus years 3-5"}
WHAT = {
    "RE-P1": "Land that was forest in 2014 and burned in 2015: share forest in 2025, mineral soil minus peat",
    "RE-P2": "Same land: share forest in 2025, not burned again in 2016-2024 minus burned again",
    "RE-P3": "2015-burned peat that was not forest in 2014: share forest in 2025",
    "RE-P4": "Land burned in 2015: share burned again in 2016-2020, peat / mineral soil",
    "RE-P5": "Burning in 2026 (MCD64A1, January-August): land burned in 2015 or 2019 against land unburned in "
             "2001-2025, within the same cell and soil",
    "RE-P6": "Peat: annual chance of the next burn in years 1-2 after a fire against years 3-5 (fires 2001-2020, "
             "five full years of follow-up)",
}


def pval(boot, side, null):
    b = boot[np.isfinite(boot)]
    bad = (b <= null).sum() if side == "le" else (b >= null).sum()
    return (1 + bad) / (len(b) + 1)


def q(b, a):
    b = b[np.isfinite(b)]
    return float(np.quantile(b, a)) if b.size else float("nan")


def inputs(ids):
    al = {
        "mb_fire": {"dataset": "MapBiomas Indonesia Fire, Collection 2, annual burned area", "version": "Collection 2",
                    "dates": "2000-2024", "licence": "CC BY-SA 4.0 (statistics only are published)",
                    "url": "https://storage.googleapis.com/mapbiomas-public/initiatives/indonesia/fire/collection_02/annual_burned/"},
        "mb_lulc": {"dataset": "MapBiomas Indonesia land cover", "version": "Collection 5 (files of 2026-10-07)",
                    "dates": "2014 and 2025", "licence": "CC BY-SA 4.0 (statistics only are published)",
                    "url": "https://storage.googleapis.com/mapbiomas-public/initiatives/indonesia/lulc/collection_5/coverage/"},
        "tmf": {"dataset": "JRC Tropical Moist Forest, AnnualChange", "version": "v1_2025", "dates": "2014 and 2025",
                "licence": "free, unrestricted ('Source: EC JRC')",
                "url": "https://forobs.jrc.ec.europa.eu/TMF/data (read from the source.coop mirror, identical values)"},
        "gfw": {"dataset": "Global peatland extent (GFW composite; Miettinen et al. 2016 with Gumbricht et al. 2017 for "
                           "Indonesia)", "version": "gfw_peatlands v20230315", "dates": "static",
                "licence": "CC BY 4.0", "url": "https://data-api.globalforestwatch.org/dataset/gfw_peatlands/v20230315"},
        "pg": {"dataset": "PEATGRIDS peat thickness (Widyastuti et al. 2025)", "version": "v1", "dates": "static",
               "doi": "10.5281/zenodo.12559239", "licence": "CC BY 4.0", "url": "https://zenodo.org/records/12559239"},
        "mcd": {"dataset": "MCD64A1 v061 MODIS burned area (Burn Date)", "version": "061",
                "doi": "10.5067/MODIS/MCD64A1.061", "dates": "January 2001 - August 2026 (latest month published)",
                "licence": "NASA open data", "url": "https://e4ftl01.cr.usgs.gov/MOTA/MCD64A1.061/"},
        "ttm": {"dataset": "Burned Area Maps for Indonesia 2019-2024 (Gaveau, Descals & Salim 2026)",
                "version": "Zenodo 19104282 v2", "doi": "10.5281/zenodo.19104282", "dates": "2019-2024",
                "licence": "CC BY 4.0", "url": "https://zenodo.org/records/19104282"},
        "cells": {"dataset": "the case's 0.25-degree cells (cell_static.parquet), amendment A1", "version": "2026-08-30",
                  "dates": "static", "url": "cases/fire-haze/data/season-2026-scan/gcs/cell_static.parquet"},
    }
    return [al[i] for i in ids]


COMMON_NOTES = (
    "Study area: the 1,539 cells of amendment A1 (Indonesian land cells, centres 95-119 E; they include 26 cells in West "
    "Nusa Tenggara and 4 in West Sulawesi, as A1 defines them), land pixels only (MapBiomas 2014 class not no-data, "
    "not-observed or water); pixels belong to the cell holding their centre; analysis on MapBiomas's own 30 m grid, "
    "which MapBiomas Fire, MapBiomas land cover and JRC TMF share exactly; the GFW peat composite, PEATGRIDS, the "
    "Sentinel-2 maps and MCD64A1 are read by nearest neighbour at pixel centres (MCD64A1 at 500 m, so a 30 m pixel "
    "takes its 500 m pixel's burn record). Areas are exact WGS84 pixel areas. A burn in year y = any burn mapped in "
    "calendar year y. Classes from MapBiomas Collection 5 codes grouped by the MapBiomas legend's level 1 (forest 3, 5, "
    "6, 49, 76; shrub-fern 10-13, 29, 32, 50, 66; oil palm 35; pulpwood 9; farm 14, 15, 18-21, 36, 39-41, 46-48, 62; "
    "other 22-25, 30, 75 and the codes 80 and 92, which no published Indonesian legend documents). Statistics: block "
    "bootstrap over the 1,539 cells, 2,000 resamples, seed 20261022, the same resamples for every check; one-sided "
    "test at alpha 0.05; Holm across all nine RE-P checks (m = 9): RE-P7 to RE-P9 need Earth Engine or 100-300 GB and "
    "were not run, so they enter with p = 1 and are never rejected, and the six run checks are tested at alpha/9 to "
    "alpha/4 in order of their p-values (the conservative choice; m = 6 would have been the lenient one). Chosen "
    "before any RE-P result was computed. 'ci' is the two-sided 90% percentile interval: its lower (upper) end is the "
    "one-sided 95% bound before Holm; 'holm' gives the bound at the check's Holm level. Fixed before computing. The "
    "ministry's KHG peat units could not be reported beside each check as D-F5 asks: the map tiles draw only about "
    "1.8 Mha of KHG over the study area (against roughly 18 Mha published for Sumatra and Kalimantan), so PEATGRIDS "
    "is reported as the second peat map instead.")


def main() -> None:
    res = {}
    for cid, (fn, args, side, null, thr) in PRIMARY.items():
        v, b, extra = fn(*args)
        res[cid] = {"value": float(v), "boot": b, "p": pval(b, side, null), "side": side, "null": null,
                    "thr_ok": bool(thr(v)), "extra": extra, "args": args}
    order = sorted(res, key=lambda k: res[k]["p"])
    m = HOLM_M                      # all nine RE-P checks; RE-P7..P9 (not run) count as p = 1, never rejected
    rejected = True
    for rank, cid in enumerate(order, start=1):
        level = rc.ALPHA / (m - rank + 1)
        rejected = rejected and res[cid]["p"] <= level
        res[cid].update({"holm_rank": rank, "holm_level": level, "holm_reject": bool(rejected)})
    g_ok = GATES["RE-G1"]["status"] == "pass" and GATES["RE-G2"]["status"] == "pass"
    for cid, r in res.items():
        b = r["boot"]
        lvl = r["holm_level"]
        bound = q(b, lvl) if r["side"] == "le" else q(b, 1 - lvl)
        status = "pass" if (r["thr_ok"] and r["holm_reject"]) else "fail"
        if not np.isfinite(r["value"]):
            status = "inconclusive"
        sens = []
        for fn, args in SENS[cid]:
            v, bb, extra = fn(*args)
            pr = PRIMARY[cid]
            sens.append({"inputs": describe(cid, args), "value": round(float(v), 4),
                         "ci90": [round(q(bb, 0.05), 4), round(q(bb, 0.95), 4)],
                         "p_unadjusted": round(pval(bb, pr[2], pr[3]), 5), **extra})
        dep = {"RE-P1": ["RE-G1", "RE-G2", "RE-G3"], "RE-P2": ["RE-G1", "RE-G2", "RE-G3"],
               "RE-P3": ["RE-G1", "RE-G2", "RE-G3"]}.get(cid, ["RE-G1", "RE-G2"])
        why_fail = []
        if not r["thr_ok"]:
            why_fail.append("the point estimate misses the threshold")
        if not r["holm_reject"]:
            why_fail.append("the Holm-corrected one-sided test does not reject")
        src_ids = {"RE-P1": [A1_SRC, "mb_lulc", "tmf", "gfw", "pg"], "RE-P2": [A1_SRC, "mb_lulc", "tmf"],
                   "RE-P3": [A1_SRC, "mb_lulc", "tmf", "gfw", "pg"], "RE-P4": ["mcd", "mb_fire", "gfw", "pg"],
                   "RE-P5": ["mcd", "gfw", "pg"], "RE-P6": ["mcd", "mb_fire", "ttm", "gfw", "pg"]}[cid]
        src_ids = ["mb_fire" if i == "mb" else i for i in src_ids] + ["cells"]
        if cid in ("RE-P1", "RE-P2", "RE-P3") and "mcd" not in src_ids:
            src_ids.append("mcd")
        if cid in ("RE-P1", "RE-P2", "RE-P3") and "mb_fire" not in src_ids:
            src_ids.append("mb_fire")
        out = {
            "id": cid, "status": status, "value": round(r["value"], 4), "units": UNITS[cid],
            "ci": [round(q(b, 0.05), 4), round(q(b, 0.95), 4)],
            "pass_mark": PASS_MARK[cid], "what": WHAT[cid],
            "primary_inputs": describe(cid, r["args"]),
            "test": {"null": f"{'<=' if r['side'] == 'le' else '>='} {r['null']}", "p_one_sided": round(r["p"], 5),
                     "threshold_met": r["thr_ok"]},
            "holm": {"m": m, "rank": r["holm_rank"], "level": round(r["holm_level"], 5),
                     "rejects": r["holm_reject"], "bound_at_holm_level": round(bound, 4),
                     "order": order},
            "why_not_pass": why_fail,
            "gates": {g: GATES[g]["status"] for g in dep},
            "claim_allowed": bool(status == "pass" and g_ok),
            "claim_rule": "Question 5 claims need RE-G1 and RE-G2 to pass (spec table); RE-G3 decides the burn record "
                          "of RE-P1 to RE-P3 (here: " + SRC_NAME[A1_SRC] + ")",
            **r["extra"],
            "sensitivity": sens,
            "inputs": inputs(src_ids),
            "notes": NOTES[cid] + " " + COMMON_NOTES,
            "computed_utc": rc.utc_now(),
        }
        if cid in ("RE-P1", "RE-P2", "RE-P3"):
            out["classes_2025"] = describe_classes(cid)
        if cid == "RE-P4":
            out["by_2014_class"] = by_class_2014()
        if cid == "RE-P5":
            out["coverage_2026"] = coverage_2026()
        rc.write_json(rc.CHECKS / f"{cid}.json", out)
        rc.log(f"{cid} {status}: {r['value']:.3f} p={r['p']:.4f} holm {r['holm_reject']} thr {r['thr_ok']}")
    for cid, (what, why) in NOT_RUN.items():
        rc.write_json(rc.CHECKS / f"{cid}.json", {
            "id": cid, "status": "not_run", "value": None, "ci": None, "pass_mark": what[1], "what": what[0],
            "reason": why, "inputs": [], "notes": "Not run. In the Holm correction across RE-P1 to RE-P9 (m = 9) it "
                                                  "counts as p = 1, never rejected.",
            "computed_utc": rc.utc_now()})
    totals = {"land_mha": round(c("land_ha").sum() / 1e6, 3), "peat_gfw_mha": round(c("peat_gfw_ha").sum() / 1e6, 3),
              "peat_pg_mha": round(c("peat_pg_ha").sum() / 1e6, 3),
              "forest_2014_mapbiomas_mha": round(c("forest14_mb_ha").sum() / 1e6, 3),
              "forest_2014_jrc_mha": round(c("forest14_jrc_ha").sum() / 1e6, 3),
              "burned_mha": {k: round(c(k + "_ha").sum() / 1e6, 3) for k in
                             ("mcd_burned_2015", "mcd_burned_2019", "mcd_burned_2026", "mb_burned_2015",
                              "mb_burned_2019", "ttm_burned_2019")},
              "unknown_code_ha": round(c("unknown_code_ha").sum(), 1)}
    rc.write_json(rc.OUT / "recovery_summary.json", {"a1_source": A1_SRC, "totals": totals,
                                                    "holm_order": order, "computed_utc": rc.utc_now()})
    rc.log(f"totals {totals}")


def describe(cid, args):
    if cid in ("RE-P1", "RE-P3"):
        s, f, p = args
        return {"burn_record": SRC_NAME[s], "forest": FOR_NAME[f], "peat": PEAT_NAME[p]}
    if cid == "RE-P2":
        s, f = args
        return {"burn_record": SRC_NAME[s], "forest": FOR_NAME[f]}
    if cid in ("RE-P4", "RE-P6"):
        s, p = args[:2]
        d = {"burn_record": SRC_NAME[s], "peat": PEAT_NAME[p]}
        if len(args) == 3:
            d["soil"] = "mineral (not peat), for comparison" if args[2] == "min" else "peat"
        return d
    return {"burn_record": SRC_NAME["mcd"], "peat": PEAT_NAME[args[0]]}


def describe_classes(cid):
    out = {}
    for s in ("mb", "mcd"):
        if cid == "RE-P3":
            h = np.array([c(f"d3_{s}_{cn}").sum() for cn in CLASSES])
            out[SRC_NAME[s]] = {cn: round(100 * v / h.sum(), 2) for cn, v in zip(CLASSES, h)} | {"total_kha": round(h.sum() / 1e3, 1)}
            continue
        d = {}
        for sn in ("peat", "min"):
            for rn in ("again", "notagain"):
                h = np.array([c(f"d1_{s}_{sn}_{rn}_{cn}").sum() for cn in CLASSES])
                d[f"{'peat' if sn == 'peat' else 'mineral'}_{'burned_again' if rn == 'again' else 'not_burned_again'}"] = (
                    {cn: round(100 * v / h.sum(), 2) for cn, v in zip(CLASSES, h)} | {"total_kha": round(h.sum() / 1e3, 1)})
        out[SRC_NAME[s]] = d
    return {"definition": "% of the area in each 2025 class (MapBiomas C5), 2015 burns that were MapBiomas forest in "
                          "2014, by GFW soil and re-burn 2016-2024 (description, not tested)", "tables": out}


def by_class_2014():
    out = {}
    for s in ("mcd", "mb"):
        d = {}
        for sn in ("peat", "min"):
            d["peat" if sn == "peat" else "mineral"] = {
                cn: {"burned_2015_kha": round(c(f"d4_{s}_{sn}_{cn}_n").sum() / 1e3, 1),
                     "reburn_5y_pct": (round(100 * c(f"d4_{s}_{sn}_{cn}_r5").sum() / c(f"d4_{s}_{sn}_{cn}_n").sum(), 2)
                                       if c(f"d4_{s}_{sn}_{cn}_n").sum() > 0 else None)}
                for cn in CLASSES}
        out[SRC_NAME[s]] = d
    return {"definition": "five-year re-burn share by MapBiomas 2014 class (description, not tested)", "tables": out}


def coverage_2026():
    meta = json.loads((rc.OUT / "mcd_bits_meta.json").read_text())
    land = c("land_ha").sum()
    return {"mcd64a1_last_month": meta["last"], "missing_months_by_tile": meta["missing_by_tile"],
            "land_with_unmapped_month_2026_pct": round(100 * c("mcd_unmapped_2026_ha").sum() / land, 3),
            "land_with_unmapped_month_2015_pct": round(100 * c("mcd_unmapped_2015_ha").sum() / land, 3),
            "note": "2026 = the months MCD64A1 v061 has published (the season's peak after August is not in it)"}


NOTES = {
    "RE-P1": "Population: land that was forest in 2014 (MapBiomas C5 forest group) and burned in 2015 by the primary "
             "burn record. Peat vs mineral by the GFW composite. Value = share forest in 2025 on mineral soil minus on "
             "peat, in percentage points.",
    "RE-P2": "Population as RE-P1 (2015 burns on land that was forest in 2014), soils pooled, as the closest reading "
             "of the spec, where RE-P2 follows RE-P1 ('back to forest') and RE-P3 speaks of peat 'already' non-forest. "
             "Burned again = any burn 2016-2024 in the same record as the 2015 burn. An association, not a cause.",
    "RE-P3": "Population: 2015-burned land on GFW peat that was not MapBiomas forest in 2014 (any land class: shrub-fern, "
             "farm, plantation, other), read within the A1 analysis 'what became of the 2015 burns'.",
    "RE-P4": "Population: land burned in 2015 (MCD64A1). Re-burn = any burn in the five calendar years 2016-2020. "
             "The spec states no bound for this check; as for RE-P1 and RE-P2 the test is against no difference "
             "(ratio 1).",
    "RE-P5": "Exposed: land burned (MCD64A1) in 2015 or 2019; reference: land with no MCD64A1 burn in 2001-2025; "
             "outcome: an MCD64A1 burn in 2026, which holds only the months published (January to August 2026), so "
             "the season's peak is not in it and the result is 'as of August 2026'. Mantel-Haenszel risk ratio over "
             "strata of cell x soil (GFW), the spec's 'within the same 0.25-degree cells and soil'. The case's own "
             "60% figure was seen before this check was proposed (spec, 'Seen before this spec').",
    "RE-P6": "Each MCD64A1 fire year t from 2001 to 2020 on a pixel starts a follow-up of five calendar years; the "
             "annual hazard in year j is the area burning in t+j among the area not burned since t. Years 1-2 against "
             "years 3-5, peat (GFW) only; mineral soil is in the sensitivity list. A fire's own smouldering into the "
             "next calendar year would count as a year-1 re-burn.",
}
NOT_RUN = {
    "RE-P7": (("About 4,800 plots (3 x 3 pixels): 2015-only peat plots",
               "At least 50% regain 80% of their 2014 burn index by 2024, and under 25% are classed as forest"),
              "Needs Google Earth Engine (HLS NBR time series), which the owner has not registered yet, or 100-300 GB of "
              "imagery transfer that the research VM does not have room for."),
    "RE-P8": (("Plots that burned again in 2019 against 2015-only plots", "Recovery ratio at least 0.15 lower"),
              "Same as RE-P7: needs Google Earth Engine or 100-300 GB the VM does not have."),
    "RE-P9": (("Canopy height (GEDI)",
               "2015-only peat: median under 50% of matched unburned forest; burned twice or more: under 25%"),
              "Needs Google Earth Engine (GEDI monthly rasters) or the raw GEDI files (about 1.6 GB each, many per "
              "year), which the VM cannot hold."),
}

if __name__ == "__main__":
    main()
