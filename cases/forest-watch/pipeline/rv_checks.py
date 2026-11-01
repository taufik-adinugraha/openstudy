"""Outcomes of the raster checks and measurements, by the rules of spec/revamp-2026-10.md (with Amendment 1).

    python3 -I pipeline/rv_checks.py [ID ...]     (data/checks/<ID>.json)

Reads the sufficient statistics written by rv_pass.py, rv_alerts.py and rv_kf4.py. The table checks (P-1, F-3,
C7-2) and the measurements resting on published series (L-2, C3-1) are in rv_tables.py.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import rv_common as rc  # noqa: E402

PASS = rc.OUT / "pass"
ALERTS = rc.OUT / "alerts"
NAMES = rc.province_names()


def load(folder: Path, kind: str) -> pd.DataFrame:
    parts = [pd.read_parquet(p) for p in sorted(folder.glob(f"*_{kind}.parquet"))]
    if not parts:
        raise SystemExit(f"no {kind} tables in {folder}")
    return pd.concat(parts, ignore_index=True)


def admin() -> pd.DataFrame:
    a = load(PASS, "admin")
    a = a.groupby(["pid", "rid", "year", "og", "fire", "driver", "peat"], as_index=False)["ha"].sum()
    a["province"] = a["pid"].map(lambda i: NAMES[i - 1])
    a["island"] = a["province"].map(rc.island_of)
    return a


def inputs() -> list[dict]:
    """Every input's identity, read from the manifests the fetch steps wrote."""
    out = [{"dataset": "UMD Global Forest Change v1.13, GFW tile set year__tcd30_2000; UMD primary humid tropical "
                       "forest 2001 (umd_regional_primary_forest_2001 v201901); GFW peat v20230315; RADD "
                       f"{rc.RADD_VERSION}", "source": "the old case's tiles, restored from the backup bucket",
            "manifest": "data/raw/restore_manifest.json"}]
    for rel in ("glad_fire/manifest.json", "drivers/manifest.json", "mapbiomas/manifest.json",
                "descals_extent/manifest.json"):
        p = rc.RAWV / rel
        if p.exists():
            out.append(json.loads(p.read_text()))
    out.append({"dataset": "Provinces: the old case's geoBoundaries gbOpen IDN ADM1 (34); regencies: geoBoundaries "
                           "gbOpen IDN ADM2 2020 (519), each in the province holding a point inside it",
                "file": "data/revamp/boundaries.gpkg"})
    return out


def record(cid: str, what: str, rule: str, status: str, **kw) -> dict:
    rec = {"id": cid, "what": what, "rule": rule, "status": status, **kw,
           "spec": "cases/forest-watch/spec/revamp-2026-10.md (43bd4bd with its dated amendments)",
           "inputs": inputs(), "code_md5": rc.code_hashes(), "computed_utc": rc.utc_now()}
    rc.write_json(rc.CHECKS / f"{cid}.json", rec)
    rc.log(f"{cid}: {status}")
    return rec


def boot_ratio(num: np.ndarray, den: np.ndarray, n: int = rc.N_BOOT, seed: int = rc.SEED) -> tuple[float, list]:
    """Ratio of sums with a block bootstrap over the units (rows): sum(c*num) / sum(c*den), 95% percentile interval."""
    rng = np.random.default_rng(seed)
    k = len(num)
    draws = np.empty(n)
    for i in range(n):
        c = np.bincount(rng.integers(0, k, k), minlength=k)
        d = (c * den).sum()
        draws[i] = (c * num).sum() / d if d > 0 else np.nan
    point = num.sum() / den.sum()
    lo, hi = np.nanpercentile(draws, [2.5, 97.5])
    return float(point), [float(lo), float(hi)]


# ── L-3 ──────────────────────────────────────────────────────────────────────────────────────────────────────
def l3(a: pd.DataFrame) -> dict:
    og = a[(a.og == 1) & (a.year > 0)]

    def window(df, lo, hi):
        w = df[df.year.between(lo, hi)]
        return float(w[w.province.isin(rc.EAST)].ha.sum()), float(w.ha.sum())

    eb, tb = window(og, *rc.L3["before"])
    ea, ta = window(og, *rc.L3["after"])
    sb, sa = eb / tb, ea / ta
    rise, keep = (sa - sb) * 100, ea / eb
    if rise >= rc.L3["min_rise_pts"] and keep >= rc.L3["min_east_keep"]:
        status = "Moved east"
    elif rise >= rc.L3["min_rise_pts"]:
        status = "Its share rose because the west fell"
    else:
        status = "No clear shift east"
    yearly = og.groupby("year").apply(lambda d: d[d.province.isin(rc.EAST)].ha.sum() / d.ha.sum())
    by_island = og.groupby(["year", "island"]).ha.sum().unstack(fill_value=0)
    tcl = a[a.year > 0]
    tb2, ta2 = window(tcl, *rc.L3["before"]), window(tcl, *rc.L3["after"])
    return record("L-3", "Has clearing moved east? Old-growth loss, the east (Sulawesi, Maluku, Papua) against "
                  "Indonesia, 2011-2015 and 2021-2025",
                  "Moved east: the east's share rose by at least 5 percentage points and its 2021-2025 hectares are "
                  "at least 75% of its 2011-2015 hectares. Its share rose because the west fell: rose by at least 5 "
                  "points but the east's hectares fell by more than a quarter. Otherwise no clear shift east.",
                  status, value={"share_2011_2015": sb, "share_2021_2025": sa, "rise_points": rise,
                                 "east_ha_2011_2015": eb, "east_ha_2021_2025": ea, "east_kept": keep,
                                 "indonesia_ha_2011_2015": tb, "indonesia_ha_2021_2025": ta},
                  reported={"east_share_by_year": yearly.to_dict(),
                            "old_growth_loss_by_island_year": {int(y): r.to_dict() for y, r in by_island.iterrows()},
                            "tree_cover_loss_variant": {"share_2011_2015": tb2[0] / tb2[1],
                                                        "share_2021_2025": ta2[0] / ta2[1]}})


# ── C3-2 ─────────────────────────────────────────────────────────────────────────────────────────────────────
def c32(a: pd.DataFrame) -> dict:
    hc = [k for k, v in rc.SIMS_CODES.items() if v == "hard commodities"][0]
    m = a[(a.year > 0) & (a.driver == hc)]

    def ratio(df, provs):
        d = df[df.province.isin(provs)]
        b = d[d.year.between(*rc.C32["before"])].ha.sum() / 5
        f = d[d.year.between(*rc.C32["after"])].ha.sum() / 5
        return float(b), float(f), (float(f / b) if b > 0 else None)

    og = m[m.og == 1]
    nb, na, rn = ratio(og, rc.NICKEL)
    cb, ca, rcoal = ratio(og, rc.COAL)
    if min(nb, cb) < rc.C32["min_mean_ha"]:
        status = "Not run: a group's 2016-2020 mean is under 100 ha a year"
    elif rn >= rc.C32["min_ratio"] and rn > rcoal:
        status = "Nickel country is the new mining frontier"
    elif rn >= rc.C32["min_ratio"]:
        status = "Rising, but no faster than coal country"
    else:
        status = "No clear rise in nickel country"
    per_prov = {p: ratio(og, (p,)) for p in rc.NICKEL + rc.COAL}
    return record("C3-2", "Is nickel the new frontier? Old-growth loss in hard-commodity (mining and energy) cells "
                  "of the drivers map, nickel provinces against coal provinces, 2016-2020 and 2021-2025",
                  "Nickel country is the new mining frontier: R_nickel >= 1.5 and R_nickel > R_coal. Rising, but no "
                  "faster than coal country: R_nickel >= 1.5 and R_nickel <= R_coal. Otherwise no clear rise in "
                  "nickel country. Not run if either group's 2016-2020 mean is under 100 ha a year.",
                  status, value={"driver_code": hc, "nickel": {"mean_2016_2020": nb, "mean_2021_2025": na, "R": rn},
                                 "coal": {"mean_2016_2020": cb, "mean_2021_2025": ca, "R": rcoal}},
                  reported={"by_province": {p: {"mean_2016_2020": v[0], "mean_2021_2025": v[1], "R": v[2]}
                                            for p, v in per_prov.items()},
                            "tree_cover_loss_variant": {"nickel": ratio(m, rc.NICKEL), "coal": ratio(m, rc.COAL)}})


# ── KF-3 ─────────────────────────────────────────────────────────────────────────────────────────────────────
def kf3() -> list[dict]:
    k = load(PASS, "kf3")
    k = k.groupby(["tile", "cell", "peat", "band", "group", "planted"], as_index=False)["ha"].sum()
    w = k.pivot_table(index=["tile", "cell", "peat", "band"], columns=["group", "planted"], values="ha",
                      aggfunc="sum", fill_value=0.0)

    def col(g, p):
        return w[(g, p)] if (g, p) in w.columns else pd.Series(0.0, index=w.index)

    burned = col(1, 0) + col(1, 1)
    pb = col(1, 1)
    stand = col(0, 0) + col(0, 1)
    ps = col(0, 1)
    clear = col(2, 0) + col(2, 1)
    pc = col(2, 1)
    total_burned = float(burned.sum())
    results = []
    for cid, comp, pcomp, mark in (("KF-3a", stand, ps, "a"), ("KF-3b", clear, pc, "b")):
        keep = comp > 0
        num = pb.where(keep, 0.0)
        den = (burned * (pcomp / comp.where(keep, 1.0))).where(keep, 0.0)
        dropped = float(burned.where(~keep, 0.0).sum())
        # the 0.25-degree cell is the bootstrap unit
        per_cell_num = num.groupby(level=["tile", "cell"]).sum().to_numpy()
        per_cell_den = den.groupby(level=["tile", "cell"]).sum().to_numpy()
        if total_burned < rc.KF3["min_burned_ha"]:
            status, rr, ci = "Not run: burned group under 10,000 ha", None, None
        else:
            rr, ci = boot_ratio(per_cell_num, per_cell_den)
            lo, hi = ci
            if mark == "a":
                if rr >= rc.KF3["a_rr"] and lo > rc.KF3["a_lb"]:
                    status = "Fire opened the way"
                elif lo > 1:
                    status = "Planted more often than forest that did not burn"
                elif hi < 1:
                    status = "Planted less often than forest that did not burn"
                else:
                    status = "No clear difference"
            else:
                if rr <= rc.KF3["b_rr"] and hi < rc.KF3["b_ub"]:
                    status = "Most planting followed direct clearing"
                elif hi < 1:
                    status = "Planted less often than forest cleared without fire"
                elif lo > 1:
                    status = "Planted more often than forest cleared without fire"
                else:
                    status = "As often as forest cleared without fire"
        groups = k.groupby(["group", "planted"]).ha.sum().unstack(fill_value=0)
        results.append(record(
            cid, "What did old-growth forest killed by the 2015-16 fires become? Oil palm in 2021 (Descals et al. "
                 "2024), burned against " + ("matched standing forest" if mark == "a" else
                                             "forest cleared without fire") + ", standardised to the burned area "
                 "across 0.25-degree cell x peat x distance-band strata",
            ("Fire opened the way: RR_A >= 3 with its lower bound above 2. Planted more often than forest that did "
             "not burn: otherwise a lower bound above 1. Planted less often than forest that did not burn: an upper "
             "bound below 1 (Amendment 1). No clear difference: an interval that includes 1.") if mark == "a" else
            ("Most planting followed direct clearing: RR_B <= 0.5 with its upper bound below 0.75. Planted less "
             "often than forest cleared without fire: otherwise an upper bound below 1. Planted more often than "
             "forest cleared without fire: a lower bound above 1 (Amendment 1). As often as forest cleared without "
             "fire: an interval that includes 1."),
            status, value=rr, ci=ci,
            detail={"burned_ha": total_burned, "burned_ha_dropped_no_comparison": dropped,
                    "share_burned_planted": float(pb.sum() / total_burned) if total_burned else None,
                    "groups_ha": {int(g): {int(p): float(v) for p, v in r.items()} for g, r in groups.iterrows()},
                    "group_names": {0: "standing through 2016", 1: "burned (GLAD 3-4)", 2: "cleared without fire "
                                    "(GLAD 1)", 3: "low-certainty fire (GLAD 2)", 4: "loss 2015-16, no GLAD record"},
                    "bootstrap": {"unit": "0.25-degree cell", "draws": rc.N_BOOT, "seed": rc.SEED}}))
    return results


# ── KF-4 ─────────────────────────────────────────────────────────────────────────────────────────────────────
def kf4() -> dict:
    k = pd.read_parquet(rc.OUT / "kf4.parquet")
    meta = json.loads((rc.OUT / "kf4_meta.json").read_text())
    natural = k.g18.isin([1, 2])
    broad = k.g25.isin([3, 4, 5])
    narrow = k.g25.isin([3, 4])
    pop = k[natural]
    per = pop.assign(b=pop.ha.where(broad[natural], 0.0), n=pop.ha.where(narrow[natural], 0.0)).groupby("cell")
    share, ci = boot_ratio(per.b.sum().to_numpy(), per.ha.sum().to_numpy())
    lo, hi = ci
    s = rc.KF4["statement"]
    if lo > s:
        status = "Above it"
    elif lo <= s <= hi:
        status = "Consistent with the statement"
    elif hi < rc.KF4["well_below_ub"]:
        status = "Well below"
    else:
        status = "Below, but not far"
    nshare, nci = boot_ratio(per.n.sum().to_numpy(), per.ha.sum().to_numpy())
    land = k[k.g18 > 0]
    allb = land.assign(b=land.ha.where(land.g25.isin([3, 4, 5]), 0.0)).groupby("cell")
    inv = {v: n for n, v in meta["islands"].items()}
    by_island = {inv.get(int(i), str(i)): float(d.ha.where(d.g25.isin([3, 4, 5]), 0).sum() / d.ha.sum())
                 for i, d in pop.groupby("island")}
    f18 = k[k.g18 == 1]
    return record("KF-4", "BNPB's '80% of burned land becomes plantation' (18 September 2019): land burned in 2019 "
                  "that was natural (forest or shrub-fern) in 2018, its MapBiomas class in 2025",
                  "Broad share (oil palm, pulpwood or farm in 2025) with its 95% interval: consistent with the "
                  "statement if the interval includes 80%; above it if its lower end is above 80%; well below if "
                  "its upper end is under 60%; otherwise below, but not far.",
                  status, value=share, ci=ci,
                  reported={"narrow_share": {"value": nshare, "ci": nci},
                            "all_land_burned_2019": float(allb.b.sum().sum() / allb.ha.sum().sum()),
                            "by_island": by_island,
                            "forest_in_2018": float(f18.ha.where(f18.g25.isin([3, 4, 5]), 0).sum() / f18.ha.sum())
                            if len(f18) else None,
                            "population_ha": float(pop.ha.sum()),
                            "unlisted_codes_ha": float(k[(k.g18 == 7) | (k.g25 == 7)].ha.sum())})


# ── L-4, L-5 ─────────────────────────────────────────────────────────────────────────────────────────────────
def l4() -> dict:
    d = load(ALERTS, "l4")
    d = d.groupby(["pid", "peat", "window", "window_high", "earlier"], as_index=False).ha.sum()
    d["island"] = d.pid.map(lambda i: rc.island_of(NAMES[i - 1]))
    tot = d.ha.sum()
    share = float(d[d.window == 1].ha.sum() / tot)
    status = "Catches most of it" if share >= rc.L4["mark"] else "Misses more than a quarter"
    return record("L-4", "Do radar alerts catch the year's clearing? 2025 old-growth loss (UMD) with a RADD alert "
                  f"({rc.RADD_VERSION}, any confidence) dated 1 October 2024 to 31 March 2026",
                  "Catches most of it: at least 75% of the hectares had an alert. Otherwise misses more than a "
                  "quarter, with the share.", status, value=share,
                  detail={"old_growth_loss_2025_ha": float(tot)},
                  reported={"high_confidence_only": float(d[d.window_high == 1].ha.sum() / tot),
                            "by_island": {i: float(g[g.window == 1].ha.sum() / g.ha.sum())
                                          for i, g in d.groupby("island")},
                            "peat": {int(p): float(g[g.window == 1].ha.sum() / g.ha.sum())
                                     for p, g in d.groupby("peat")},
                            "earlier_alert_share": float(d[d.earlier == 1].ha.sum() / tot),
                            "mangroves": "not computed (Global Mangrove Watch not obtained)"})


def l5() -> dict:
    d = load(ALERTS, "l5").groupby(["pid", "peat", "confirmed"], as_index=False).ha.sum()
    n = load(ALERTS, "notyet")
    tot = d.ha.sum()
    share = float(d[d.confirmed == 1].ha.sum() / tot)
    status = "Mostly right" if share >= rc.L5["mark"] else "More than 15% not confirmed by the yearly map"
    return record("L-5", "Are the alerts right? High-confidence RADD alert area dated 1 January to 30 September 2025 "
                  "whose 30 m pixel has UMD tree cover loss in 2024 or 2025",
                  "Mostly right: at least 85% of the alert area. Otherwise more than 15% not confirmed by the yearly "
                  "map.", status, value=share, detail={"alert_ha": float(tot)},
                  reported={"peat": {int(p): float(g[g.confirmed == 1].ha.sum() / g.ha.sum())
                                     for p, g in d.groupby("peat")},
                            "not_yet_scored_oct_dec_2025_ha": float(n.ha.sum())})


# ── F-1 ──────────────────────────────────────────────────────────────────────────────────────────────────────
def f1(a: pd.DataFrame) -> list[dict]:
    regs = pd.DataFrame(json.loads((rc.OUT / "regencies.json").read_text())["units"])
    loss = a[a.year > 0].merge(regs[["rid", "regency"]].rename(columns={"regency": "reg"}), on="rid", how="left")
    loss = loss.merge(regs[["rid", "province"]].rename(columns={"province": "reg_province"}), on="rid", how="left")
    out = []

    def mean(df, lo, hi):
        return float(df[df.year.between(lo, hi)].ha.sum() / (hi - lo + 1))

    for name, u in rc.F1_UNITS.items():
        inside = loss[loss.reg.isin(u["regencies"])]
        if isinstance(u["control"], tuple):
            ctrl = loss[loss.reg.isin(u["control"])]
        else:
            prov = rc.F1_CONTROL_PROVINCE[u["control"]]
            ctrl = loss[(loss.reg_province == prov) & ~loss.reg.isin(u["regencies"] + u["exclude"])]
        res = {}
        for label, df_in, df_ct in (("decisive", inside, ctrl),
                                    ("old_growth", inside[inside.og == 1], ctrl[ctrl.og == 1]),
                                    ("not_fire", inside[inside.fire == 1], ctrl[ctrl.fire == 1])):
            bi, ai = mean(df_in, *u["before"]), mean(df_in, *u["after"])
            bc, ac = mean(df_ct, *u["before"]), mean(df_ct, *u["after"])
            ri = ai / bi if bi > 0 else None
            rcn = ac / bc if bc > 0 else None
            n_after = u["after"][1] - u["after"][0] + 1
            e = ai * n_after - n_after * bi * rcn if rcn is not None else None
            res[label] = {"before_mean_ha": bi, "after_mean_ha": ai, "r_unit": ri, "control_before_mean_ha": bc,
                          "control_after_mean_ha": ac, "r_control": rcn, "excess_ha": e}
        v = res["decisive"]
        ri, rcn, e = v["r_unit"], v["r_control"], v["excess_ha"]
        if ri is None or rcn is None:
            status = "Not computed: no loss in a before window"
        elif ri >= rc.F1["rose_ratio"] * rcn and e >= rc.F1["rose_excess_ha"]:
            status = "Clearing rose"
        elif ri <= rcn / rc.F1["rose_ratio"] and e <= -rc.F1["rose_excess_ha"]:
            status = "Clearing fell, against the neighbours"
        elif ri < rc.F1["none_ratio"] * rcn or e < rc.F1["none_excess_ha"]:
            status = "No measurable change"
        else:
            status = "Some rise, not clear"
        extra = {}
        if name == "Merauke":
            pap = loss[(loss.reg_province == rc.F1_PAPUA) & ~loss.reg.isin(u["regencies"])]
            bc, ac = mean(pap, *u["before"]), mean(pap, *u["after"])
            extra["merauke_against_pre2022_papua"] = {"r_control": ac / bc if bc > 0 else None}
        slug = name.lower().replace(" and ", "-").replace(" ", "-")
        out.append(record(f"F-1-{slug}", f"Did clearing rise in {name}? Tree cover loss (UMD, at least 30% canopy) "
                          f"{u['after'][0]}-{u['after'][1]} against {u['before'][0]}-{u['before'][1]}, against "
                          "its control regencies",
                          "Clearing rose: r_unit >= 2 x r_control and E >= 500 ha. Clearing fell, against the "
                          "neighbours: r_unit <= 0.5 x r_control and E <= -500 ha (Amendment 1). No measurable "
                          "change: r_unit < 1.25 x r_control, or E < 100 ha. Otherwise some rise, not clear.",
                          status, value=v, reported={k: res[k] for k in ("old_growth", "not_fire")} | extra,
                          detail={"regencies": list(u["regencies"]),
                                  "control": (list(u["control"]) if isinstance(u["control"], tuple) else
                                              f"other regencies and cities of {rc.F1_CONTROL_PROVINCE[u['control']]} "
                                              f"without {', '.join(u['exclude'])}")}))
    return out


# ── measurements ─────────────────────────────────────────────────────────────────────────────────────────────
def measures(a: pd.DataFrame) -> dict:
    og = a[(a.og == 1) & (a.year > 0)]
    nat = og.groupby("year").ha.sum()
    tcl = a[a.year > 0].groupby("year").ha.sum()
    m20, m23 = nat.loc[2020:2022].mean(), nat.loc[2023:2025].mean()
    ch = m23 / m20 - 1
    reading = "rising" if ch >= 0.15 else ("falling" if ch <= -0.15 else "flat")
    rc.write_json(rc.CHECKS / "L-1.json", {
        "id": "L-1", "kind": "measurement (its result was visible before a mark could be written)",
        "what": "Old-growth loss, mean of 2023-2025 against mean of 2020-2022",
        "value": float(ch), "research_reading_rule": "rising at +15% or more, falling at -15% or less, else flat",
        "reading": reading, "series_ha": nat.to_dict(), "computed_utc": rc.utc_now(), "code_md5": rc.code_hashes()})
    # KF-1: fire-caused old-growth loss by year, nationally, by island and on the fire-haze study area
    fire = og.assign(f34=og.ha.where(og.fire.isin([3, 4]), 0.0), f234=og.ha.where(og.fire.isin([2, 3, 4]), 0.0))
    by_year = fire.groupby("year")[["ha", "f34", "f234"]].sum()
    pairs = {f"{p}+{p + 1}": float(by_year.loc[p:p + 1].f34.sum()) for p in (2015, 2019, 2023)}
    cells = load(PASS, "cells")
    fh = pd.read_parquet(rc.FH_CELLS)
    study = fh[fh.is_land & (fh.country == "IDN") & fh.clon.between(95.0, 119.0)][["clat", "clon"]]
    cs = cells.merge(study, on=["clat", "clon"], how="inner")
    fh_year = cs.assign(f34=cs.ha.where(cs.fire.isin([3, 4]), 0.0)).groupby("year")[["ha", "f34"]].sum()
    rc.write_json(rc.CHECKS / "KF-1.json", {
        "id": "KF-1", "kind": "measurement",
        "what": "Old-growth loss caused by fire (GLAD forest loss due to fire, codes 3-4; code 2 added as the upper "
                "variant), each year 2001-2025",
        "national": {int(y): {"loss_ha": r.ha, "fire_ha": r.f34, "fire_share": r.f34 / r.ha,
                              "fire_share_with_code2": r.f234 / r.ha} for y, r in by_year.iterrows()},
        "pairs_fire_ha": pairs,
        "by_island": {i: {int(y): float(v) for y, v in g.groupby("year").apply(
            lambda d: d.ha.where(d.fire.isin([3, 4]), 0).sum() / d.ha.sum()).items()}
            for i, g in og.groupby("island")},
        "fire_haze_study_area": {"cells": int(len(study)), "by_year": {
            int(y): {"loss_ha": r.ha, "fire_ha": r.f34} for y, r in fh_year.iterrows()}},
        "computed_utc": rc.utc_now(), "code_md5": rc.code_hashes()})
    rc.write_json(rc.OUT / "series.json", {"old_growth_loss_ha": nat.to_dict(), "tree_cover_loss_ha": tcl.to_dict()})
    return {"L-1": reading}


def main(argv: list[str]) -> None:
    want = set(argv)
    a = admin()
    if not want or "L-3" in want:
        l3(a)
    if not want or "C3-2" in want:
        if not rc.SIMS_CONFIRMED:
            raise SystemExit("the drivers map's codes are not confirmed (rv_common.SIMS_CONFIRMED)")
        c32(a)
    if not want or "KF-3" in want:
        kf3()
    if not want or "KF-4" in want:
        kf4()
    if not want or "L-4" in want:
        l4()
    if not want or "L-5" in want:
        l5()
    if not want or "F-1" in want:
        f1(a)
    if not want or "measures" in want:
        measures(a)


if __name__ == "__main__":
    main(sys.argv[1:])
