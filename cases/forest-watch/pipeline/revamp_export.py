"""The forest main page's data ("Is Indonesia's forest still disappearing?"), from the records of spec revamp-2026-10.md
(frozen in 43bd4bd, with its four dated amendments). Presentation only: nothing here decides a check.

Reads, each only if it is there:
  - the check records data/checks/*.json (L-3, C3-2, KF-3a/b, KF-4, P-1, F-1-*, F-3-*, C7-2, L-4, L-5) and the
    measurement records (L-1, L-2, C3-1, KF-1), written on 28 October 2026 by the case's check code;
  - the sufficient statistics behind them in data/revamp/: series.json, regencies.json and the per-tile tables of the
    30 m pass (pass/<tile>_admin.parquet and _hero.parquet) and of the alerts pass (alerts/<tile>_m6.parquet);
  - the transcribed tables in pipeline/inputs/ (BPS, GAPKI, Trase, the World Bank, the ministry), as the checks read
    them;
  - the old case's record of Global Forest Watch's published totals (web/src/data/article.json);
  - the old case's province outlines (web/public/data/adm1.json, geoBoundaries gbOpen), simplified for the maps;
  - the spec's honest explanations ("Honest explanations, written now"), its said-simply constants and its dates.

Writes web/src/data/revamp/:
    checks.json     each check's outcome and numbers, the marks it was scored against (from rv_common, the code that
                    scored it), the conditional checks that have not run, and whether that code is unchanged
    series.json     chart series from the records and the inputs
    regencies.json  M-3 "your regency": old-growth forest in 2001, lost since, lost in 2021-2025, left, tree cover loss,
                    the main driver and the fire share, for each of the 514 regencies and cities; the boundary file's
                    five outlines that are not regencies or cities, apart; and the old-growth forest of 2001, what
                    was lost and what was left, for Indonesia and each island group
    meta.json       the data windows, the honest explanations, the spec's dates and constants, the inputs' licences
and web/public/data/ (fetched by the page only when the maps come into view):
    hero.json       M-5: old-growth loss per 0.05-degree cell, each year 2001-2025, in 16 log-spaced classes
    alerts2026.json M-6: radar alert area per 0.05-degree cell, each month of 2026 in the latest pull

Rules, fixed before this file was written:
  - no record's inputs, file paths, code hashes or run times reach page data; a record is passed on as numbers and
    short labels only;
  - the 2001 primary-forest map has no licence: only sums over cells of 0.05 degrees or larger, regencies, provinces
    and islands leave this pipeline, never a pixel;
  - every series the page draws is checked here against the record it comes from, where the record holds it; a series
    that disagrees stops the export.

    uv run --no-project --python 3.12 --with pandas --with pyarrow --with pillow python pipeline/revamp_export.py
"""
from __future__ import annotations

import base64
import csv
import glob
import hashlib
import json
import math
import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import rv_common as rc  # noqa: E402

CASE = Path(__file__).resolve().parents[1]
WEB = CASE / "web" / "src" / "data"
OUT = WEB / "revamp"
PUB = CASE / "web" / "public" / "data"
CHECKS = CASE / "data" / "checks"
REV = CASE / "data" / "revamp"
INPUTS = CASE / "pipeline" / "inputs"
SPEC = CASE / "spec" / "revamp-2026-10.md"
OLD_ARTICLE = WEB / "article.json"
ADM1 = PUB / "adm1.json"
SKIPPED: list[str] = []
MONTHS = ("January", "February", "March", "April", "May", "June", "July", "August", "September", "October",
          "November", "December")


# ── reading ──────────────────────────────────────────────────────────────────────────────────────────────────────
def rd(p: Path, empty=None):
    try:
        return json.loads(p.read_text())
    except (OSError, ValueError):
        return empty


def rec(cid: str) -> dict | None:
    r = rd(CHECKS / f"{cid}.json")
    if r is None:
        SKIPPED.append(f"{cid}: no record")
    return r


def r6(x, d=6):
    return None if x is None else round(float(x), d)


def tidy(o, d=6):
    """Numbers rounded for the page files (every decision was made on the unrounded record)."""
    if isinstance(o, dict):
        return {str(k): tidy(v, d) for k, v in o.items()}
    if isinstance(o, (list, tuple)):
        return [tidy(v, d) for v in o]
    if isinstance(o, float):
        if not math.isfinite(o):
            return None
        return round(o, d)
    return o


def same(a, b, tol=1e-6, what=""):
    if a is None or b is None or abs(float(a) - float(b)) > tol * max(1.0, abs(float(b))):
        raise SystemExit(f"export stopped: {what} recomputed as {a}, the record has {b}")


def read_csv(name: str) -> pd.DataFrame:
    return pd.read_csv(INPUTS / name)


def md5(p: Path) -> str:
    h = hashlib.md5()
    h.update(p.read_bytes())
    return h.hexdigest()


# ── the code that scored the checks ─────────────────────────────────────────────────────────────────────────────
def code_unchanged(records: list[dict]) -> bool:
    """True when every rv_*.py file has the hash the records carry (the marks below are read from that code)."""
    want = {}
    for r in records:
        for k, v in (r.get("code_md5") or {}).items():
            want.setdefault(k, set()).add(v)
    ok = bool(want)
    for k, vs in want.items():
        p = rc.REPO / k
        if len(vs) != 1 or not p.exists() or md5(p) not in vs:
            ok = False
    return ok


MARKS = {
    "L-3": {"min_rise_points": rc.L3["min_rise_pts"], "min_east_kept": rc.L3["min_east_keep"],
            "before": list(rc.L3["before"]), "after": list(rc.L3["after"])},
    "C3-2": {"min_ratio": rc.C32["min_ratio"], "before": list(rc.C32["before"]), "after": list(rc.C32["after"]),
             "nickel": list(rc.NICKEL), "coal": list(rc.COAL)},
    "KF-3a": {"opened_rr": rc.KF3["a_rr"], "opened_lower": rc.KF3["a_lb"], "loss_years": list(rc.KF3["loss_years"]),
              "standing_through": rc.KF3["standing_through"], "forest_end": rc.KF3["forest_end"], "bands_km": list(rc.KF3["bands_km"]),
              "min_burned_ha": rc.KF3["min_burned_ha"]},
    "KF-3b": {"direct_rr": rc.KF3["b_rr"], "direct_upper": rc.KF3["b_ub"]},
    "KF-4": {"statement": rc.KF4["statement"], "well_below_upper": rc.KF4["well_below_ub"],
             "burn_year": rc.KF4["burn_year"], "before_year": rc.KF4["before_year"], "after_year": rc.KF4["after_year"]},
    "F-1": {"rose_ratio": rc.F1["rose_ratio"], "rose_excess_ha": rc.F1["rose_excess_ha"],
            "none_ratio": rc.F1["none_ratio"], "none_excess_ha": rc.F1["none_excess_ha"]},
    "F-3": {"rose": rc.F3["rose"], "fell": rc.F3["fell"], "none": rc.F3["none"]},
    "L-4": {"mark": rc.L4["mark"], "window": [str(d) for d in rc.L4["window"]]},
    "L-5": {"mark": rc.L5["mark"], "window": [str(d) for d in rc.L5["window"]], "loss_years": list(rc.L5["loss_years"]),
            "not_yet": [str(d) for d in rc.L5["not_yet"]]},
}


# ── the checks ──────────────────────────────────────────────────────────────────────────────────────────────────
def kf3_groups(detail: dict) -> dict:
    g = detail.get("groups_ha") or {}
    names = {"0": "standing", "1": "burned", "2": "cleared", "3": "low_certainty"}
    out = {}
    for k, name in names.items():
        if k in g:
            tot = g[k].get("0", 0.0) + g[k].get("1", 0.0)
            out[name] = {"ha": tot, "planted_ha": g[k].get("1", 0.0), "planted_share": g[k].get("1", 0.0) / tot if tot else None}
    return out


def f1_series(admin: pd.DataFrame | None) -> dict:
    """Each F-1 unit's yearly tree cover loss and its control's, recomputed as rv_checks.f1 does, checked against the
    record's window means."""
    out = {}
    if admin is None:
        return out
    regs = pd.DataFrame(json.loads((REV / "regencies.json").read_text())["units"])
    loss = admin[admin.year > 0].merge(regs[["rid", "regency", "province"]].rename(columns={"regency": "reg", "province": "reg_province"}),
                                       on="rid", how="left")
    for name, u in rc.F1_UNITS.items():
        slug = name.lower().replace(" and ", "-").replace(" ", "-")
        r = rec(f"F-1-{slug}")
        if r is None:
            continue
        inside = loss[loss.reg.isin(u["regencies"])]
        if isinstance(u["control"], tuple):
            ctrl = loss[loss.reg.isin(u["control"])]
            ctrl_names = sorted(u["control"])
        else:
            prov = rc.F1_CONTROL_PROVINCE[u["control"]]
            ctrl = loss[(loss.reg_province == prov) & ~loss.reg.isin(u["regencies"] + u["exclude"])]
            ctrl_names = sorted(set(ctrl.reg.dropna()))
        yi = inside.groupby("year").ha.sum().reindex(rc.YEARS, fill_value=0.0)
        yc = ctrl.groupby("year").ha.sum().reindex(rc.YEARS, fill_value=0.0)
        b0, b1 = u["before"]
        a0, a1 = u["after"]
        v = r["value"]
        same(yi.loc[b0:b1].sum() / (b1 - b0 + 1), v["before_mean_ha"], 1e-6, f"F-1 {name} before mean")
        same(yi.loc[a0:a1].sum() / (a1 - a0 + 1), v["after_mean_ha"], 1e-6, f"F-1 {name} after mean")
        same(yc.loc[b0:b1].sum() / (b1 - b0 + 1), v["control_before_mean_ha"], 1e-6, f"F-1 {name} control before mean")
        out[slug] = {"unit": name, "regencies": list(u["regencies"]), "control": ctrl_names, "before": [b0, b1], "after": [a0, a1],
                     "start": u["start"], "years": list(rc.YEARS), "unit_ha": [float(x) for x in yi], "control_ha": [float(x) for x in yc]}
    return out


def f3_series() -> dict:
    """Each F-3 unit's yearly rice output and its control's, as rv_tables.f3 reads them, checked against the record."""
    out = {}
    try:
        import rv_tables as rt
    except Exception as e:                                         # noqa: BLE001
        SKIPPED.append(f"F-3 series: {e}")
        return out
    r = read_csv("bps_rice_regency.csv")
    for name, u in rt.F3_UNITS.items():
        slug = name.lower().replace(" and ", "-").replace(" ", "-")
        record = rec(f"F-3-{slug}")
        if record is None:
            continue
        ins = r[r.regency.isin(u["regencies"])]
        ctrl = r[r.province.isin(u["control_provinces"]) & ~r.regency.isin(u["regencies"])]
        ctrl = ctrl[ctrl.regency.isin(record["detail"]["control_regencies"])]
        pi, pc = ins.groupby("year").production_t.sum(), ctrl.groupby("year").production_t.sum()

        def ratio(per):
            return float(per.loc[u["after"][0]:u["after"][1]].mean() / per.loc[u["before"][0]:u["before"][1]].mean())

        same(ratio(pi), record["value"]["r_unit"], 1e-9, f"F-3 {name} r_unit")
        same(ratio(pc), record["value"]["r_control"], 1e-9, f"F-3 {name} r_control")
        years = sorted(set(pi.index) & set(pc.index))
        out[slug] = {"unit": name, "before": list(u["before"]), "after": list(u["after"]), "years": [int(y) for y in years],
                     "unit_t": [float(pi.loc[y]) for y in years], "control_t": [float(pc.loc[y]) for y in years],
                     "control": record["detail"]["control_regencies"], "dropped": record["detail"]["control_dropped_missing_years"]}
    return out


def c72_points(r: dict) -> dict | None:
    """The yearly points behind C7-2 and the two fitted lines, refitted here by ordinary least squares on the same
    inputs; the slopes must equal the record's."""
    t = read_csv("trase_deforestation.csv")
    palm = t[(t.series == "palm") & (t.unit == "Indonesia")].set_index("year").ha
    pr = read_csv("wb_palm_price.csv").set_index("year")
    years = r["value"]["years"]
    pts = [{"year": int(y), "clearing_ha": float(palm.loc[y]), "price": float(pr.loc[y - 1, "real_2010_usd_t"])} for y in years]
    fits = {}
    for key, (lo, hi) in (("early", (2001, 2015)), ("late", (2016, 2025))):
        p = [q for q in pts if lo <= q["year"] <= hi]
        x = np.log([q["price"] for q in p])
        y = np.log([q["clearing_ha"] for q in p])
        b, a = np.polyfit(x, y, 1)
        fits[key] = {"from": lo, "to": hi, "slope": float(b), "intercept": float(a), "x_min": float(min(x)), "x_max": float(max(x))}
    same(fits["early"]["slope"], r["value"]["b1"], 1e-6, "C7-2 b1")
    same(fits["late"]["slope"], r["value"]["b2"], 1e-6, "C7-2 b2")
    return {"points": pts, "fits": fits}


def p1_inputs(r: dict) -> dict:
    """The inputs of P-1's arithmetic, as rv_tables.p1 reads them, so the page can show every one and the calculator
    can redo the arithmetic with a reader's own yield and export share; checked against the record."""
    import rv_tables as rt
    b = read_csv("bps_oil_palm.csv").sort_values("year")
    g = read_csv("gapki.csv")
    yields = [{"year": int(row.year), "t_per_ha": float(row.cpo_t) / float(row.mature_area_ha)}
              for row in b.itertuples() if not (pd.isna(row.cpo_t) or pd.isna(row.mature_area_ha))]
    ex = g[(g["item"] == "exports") & g.year.between(2021, 2025)]
    d = r["detail"]
    same(rt.EXPORT_SHARE * float(ex.tonnes.mean()), d["exports_t"], 1e-9, "P-1 exports")
    same(rt.ESDM_B50_T, d["biodiesel_t"], 1e-12, "P-1 biodiesel")
    out = {"gapki_2024_production_t": rt.GAPKI_2024_PRODUCTION_T, "bps_2024_cpo_t": rt.BPS_2024_CPO_T,
           "export_share": rt.EXPORT_SHARE, "exports_mean_2021_2025_t": float(ex.tonnes.mean()),
           "gapki_2025_domestic_t": rt.GAPKI_2025_DOMESTIC_T, "gapki_2025_biodiesel_t": rt.GAPKI_2025_BIODIESEL_T,
           "exports_by_year": {int(x.year): float(x.tonnes) for x in ex.itertuples()}, "bps_yields": yields}
    trend = [y for y in yields if 2018 <= y["year"] <= 2024]
    slope, c = np.polyfit([y["year"] for y in trend], [y["t_per_ha"] for y in trend], 1)
    same(slope, d["trend"]["slope_t_per_ha_per_year"], 1e-9, "P-1 trend slope")
    out["trend_line"] = {"slope": float(slope), "intercept": float(c), "from": 2018, "to": 2024}
    return out


def checks(admin: pd.DataFrame | None) -> dict:
    new, measures, records = {}, {}, []
    for cid in ("L-3", "C3-2", "KF-3a", "KF-3b", "KF-4", "P-1", "C7-2", "L-4", "L-5"):
        r = rec(cid)
        if r is None:
            continue
        records.append(r)
        c = {"status": r.get("status"), "value": r.get("value"), "ci": r.get("ci"), "reported": r.get("reported"),
             "mark": MARKS.get(cid)}
        if cid in ("KF-3a", "KF-3b"):
            det = r.get("detail") or {}
            c["burned_ha"] = det.get("burned_ha")
            c["burned_planted_share"] = det.get("share_burned_planted")
            c["dropped_ha"] = det.get("burned_ha_dropped_no_comparison")
            c["groups"] = kf3_groups(det)
        if cid == "P-1":
            c["detail"] = r.get("detail")
            c["inputs"] = p1_inputs(r)
            m = re.search(r"\((\d{4})\)", r.get("what") or "")
            c["year"] = int(m.group(1)) if m else None
        if cid == "C7-2":
            c["chart"] = c72_points(r)
        if cid in ("L-4", "L-5"):
            c["detail"] = r.get("detail")
        if cid == "C7-2":                                           # the marks, as the record's own rule states them
            m1 = re.search(r"b2 < ([\d.]+) b1", r.get("rule") or "")
            m2 = re.search(r"p below ([\d.]+)", r.get("rule") or "")
            c["mark"] = {"ratio": float(m1.group(1)) if m1 else None, "p": float(m2.group(1)) if m2 else None}
        new[cid] = c
    f1 = {}
    for name in rc.F1_UNITS:
        slug = name.lower().replace(" and ", "-").replace(" ", "-")
        r = rec(f"F-1-{slug}")
        if r is None:
            continue
        records.append(r)
        f1[slug] = {"unit": name, "status": r["status"], "value": r["value"], "reported": r.get("reported")}
    new["F-1"] = f1
    f3 = {}
    import rv_tables as rt
    for name in rt.F3_UNITS:
        slug = name.lower().replace(" and ", "-").replace(" ", "-")
        r = rec(f"F-3-{slug}")
        if r is None:
            continue
        records.append(r)
        f3[slug] = {"unit": name, "status": r["status"], "value": r["value"], "control": r["detail"]["control_regencies"],
                    "dropped": r["detail"]["control_dropped_missing_years"]}
    new["F-3"] = f3
    new["F-1"]["_mark"] = MARKS["F-1"]
    new["F-3"]["_mark"] = MARKS["F-3"]

    l1 = rec("L-1")
    if l1:
        records.append(l1)
        s = {int(k): v for k, v in l1["series_ha"].items()}
        m0 = sum(s[y] for y in (2020, 2021, 2022)) / 3
        m1 = sum(s[y] for y in (2023, 2024, 2025)) / 3
        same(m1 / m0 - 1, l1["value"], 1e-9, "L-1")
        rr = re.search(r"rising at \+(\d+)%", l1.get("research_reading_rule") or "")
        measures["L-1"] = {"value": l1["value"], "reading": l1.get("reading"), "mean_2020_2022": m0, "mean_2023_2025": m1,
                           "reading_band": int(rr.group(1)) / 100 if rr else None}
    l2 = rec("L-2")
    if l2:
        records.append(l2)
        measures["L-2"] = {"agree": l2["agree"], "steps": l2["steps"], "pairs": l2["pairs"]}
    c31 = rec("C3-1")
    if c31:
        records.append(c31)
        measures["C3-1"] = c31["results"]
    kf1 = rec("KF-1")
    if kf1:
        records.append(kf1)
        measures["KF-1"] = {"national": kf1["national"], "pairs": kf1["pairs_fire_ha"], "by_island": kf1["by_island"],
                            "study_area": kf1["fire_haze_study_area"]}

    # the conditional checks: run only if their data can be had under a usable licence by the spec's date
    spec = SPEC.read_text()
    m = re.search(r"Run only if their data can be had under a usable licence by (\d{1,2}) (\w+) (\d{4})", spec)
    by = iso(*m.groups()) if m else None
    conditional = {cid: {"status": "not_run", "by": by} for cid in ("P-2", "C3-3", "C7-1") if not (CHECKS / f"{cid}.json").exists()}
    return {"new": new, "measures": measures, "conditional": conditional, "code_unchanged": code_unchanged(records),
            "spec_commit": spec_commit(records)}


def earlier() -> dict | None:
    """The earlier alert study's checks (G-H1 to G-H4, August 2026), which keep their rules and results (spec, "What
    came before this spec"), and two of its measurements chapter 8 uses: how much of the forest alerts can fire on
    lies near a palm oil mill, and how much sooner radar saw a clearing than optical alerts. Numbers only."""
    old = rd(OLD_ARTICLE, {})
    g = old.get("gates") or {}
    if not g:
        SKIPPED.append("the earlier checks: no record")
        return None
    keep = {"G-H1": ("status", "tolerance_pct", "n_comparisons", "max_abs_pct_diff", "within_tolerance_share", "worst"),
            "G-H2": ("status", "tolerance_pct", "max_abs_pct_diff"),
            "G-H3": ("status", "threshold", "agreement_share", "n_clusters", "window_days"),
            "G-H4": ("status", "floor", "riau_linked_share")}
    gates = {k: {f: g[k].get(f) for f in fs} for k, fs in keep.items() if k in g}
    if "G-H2" in g:
        gates["G-H2"]["provinces"] = [r.get("province") for r in g["G-H2"].get("rows") or []]
    c = old.get("catchment") or {}
    riau = next((p for p in c.get("provinces") or [] if p.get("province") == "Riau"), None)
    lead = (old.get("sensors") or {}).get("lead") or {}
    head = (c.get("headline") or {}).get("domain_base")
    km = next((int(k) for k, v in (c.get("national") or {}).items() if head is not None and v.get("domain_base") == head), None)
    return {"gates": gates, "mill_km": km, "mill_base_national": head,
            "mill_base_riau": riau.get("domain_base_50") if riau else None,
            "radar_lead_median_days": lead.get("median"), "radar_first_share": lead.get("share_radar_first")}


def spec_commit(records: list[dict]) -> str | None:
    for r in records:
        m = re.search(r"\(([0-9a-f]{7,40}) with its dated amendments\)", r.get("spec") or "")
        if m:
            return m.group(1)
    return None


# ── series ──────────────────────────────────────────────────────────────────────────────────────────────────────
def series() -> dict:
    s = rd(REV / "series.json", {})
    l1 = rec("L-1") or {}
    og = {int(k): v for k, v in (s.get("old_growth_loss_ha") or {}).items()}
    for y, v in (l1.get("series_ha") or {}).items():
        same(og.get(int(y)), v, 1e-12, f"old-growth loss {y}")
    l3 = rec("L-3") or {}
    isl = (l3.get("reported") or {}).get("old_growth_loss_by_island_year") or {}
    out = {"years": list(rc.YEARS),
           "old_growth_ha": [og.get(y) for y in rc.YEARS],
           "tree_cover_ha": [(s.get("tree_cover_loss_ha") or {}).get(str(y)) for y in rc.YEARS],
           "islands": list(rc.ISLANDS),
           "east_islands": ["Sulawesi", "Maluku", "Papua"],
           "by_island_ha": {i: [isl.get(str(y), {}).get(i) for y in rc.YEARS] for i in rc.ISLANDS},
           "east_share": [((l3.get("reported") or {}).get("east_share_by_year") or {}).get(str(y)) for y in rc.YEARS]}
    for y in rc.YEARS:                                              # the islands add up to the national series
        if og.get(y) is not None and isl.get(str(y)):
            same(sum(isl[str(y)].values()), og[y], 1e-6, f"islands {y}")
    k = read_csv("klhk_net.csv").sort_values("year")
    out["official_net"] = [{"year": int(r.year), "ha": float(r.net_ha), "period": str(r.period),
                            **({"cite": str(r.cite), "url": str(r.source_url)} if "cite" in k.columns else {})} for r in k.itertuples()]
    t = read_csv("trase_deforestation.csv")
    tr = {}
    for ser in ("palm", "pulpwood", "total"):
        d = t[(t.series == ser) & (t.unit == "Indonesia")].set_index("year").ha
        tr[ser] = {int(y): float(v) for y, v in d.items()}
    out["trase"] = tr
    old = rd(OLD_ARTICLE, {})
    pub = ((old.get("loss") or {}).get("gfw_published_primary_loss") or {})
    pub_tcl = ((old.get("divergence") or {}).get("gfw_published_ha") or {})
    out["gfw_published"] = {"old_growth": {int(k): v for k, v in pub.items()}, "tree_cover": {int(k): v for k, v in pub_tcl.items()}}
    return out


# ── M-3: your regency ───────────────────────────────────────────────────────────────────────────────────────────
def load_parquets(pattern: str) -> pd.DataFrame | None:
    files = sorted(glob.glob(str(REV / pattern)))
    if not files:
        return None
    return pd.concat([pd.read_parquet(f) for f in files], ignore_index=True)


# geoBoundaries' 2020 regency file holds 519 outlines. Five are not regencies or cities: two lakes, two reservoirs and a
# block the file names "Hutan" (forest). They stay in every sum (the checks were scored with them) and leave the finder
# and the count of regencies and cities, which is 514.
NOT_REGENCIES = {91: "Danau", 92: "Danau Toba", 124: "Hutan", 510: "Waduk Cirata", 511: "Wadung Kedungombo"}
# Kepulauan Seribu's outline holds no point inside a province outline, so the join left it without one. It is a regency
# of Jakarta.
PROVINCE_OF = {159: ("Kepulauan Seribu", "Jakarta Special Capital Region")}


def forest_totals(admin: pd.DataFrame) -> dict:
    """Old-growth forest on the 2001 map, lost in 2001-2025 and left at the end of 2025, for Indonesia (every pixel
    whose centre is in a province, inside a regency's outline or not) and for each island group."""
    provs = rc.province_names()
    og = admin[admin.og == 1]
    isl = og.pid.map(lambda i: rc.island_of(provs[i - 1]) if 1 <= i <= len(provs) else None)
    def tot(df):                                                    # noqa: E306
        return {"forest_2001": round(float(df.ha.sum())), "lost": round(float(df[df.year > 0].ha.sum())),
                "left_2025": round(float(df[df.year == 0].ha.sum()))}
    out = {"Indonesia": tot(og)}
    for k in rc.ISLANDS:
        out[k] = tot(og[isl == k])
    same(sum(float(og[isl == k].ha.sum()) for k in rc.ISLANDS), float(og.ha.sum()), 1e-9, "island forest totals against Indonesia's")
    return out


def regencies(admin: pd.DataFrame | None) -> dict | None:
    if admin is None:
        SKIPPED.append("regencies: no 30 m pass tables")
        return None
    meta = json.loads((REV / "regencies.json").read_text())
    names = {u["rid"]: dict(u) for u in meta["units"]}
    for rid, name in NOT_REGENCIES.items():
        assert names[rid]["regency"] == name, (rid, names[rid]["regency"])
    for rid, (name, province) in PROVINCE_OF.items():
        assert names[rid]["regency"] == name and not names[rid]["province"], (rid, names[rid])
        names[rid]["province"] = province
    a = admin[admin.rid > 0]
    og = a[a.og == 1]
    g = lambda df: df.groupby("rid").ha.sum()                       # noqa: E731
    og2001 = g(og)
    lost = g(og[og.year > 0])
    lost_recent = g(og[og.year.between(2021, 2025)])
    left = g(og[og.year == 0])
    tcl_recent = g(a[a.year.between(2021, 2025)])
    fire = g(og[(og.year > 0) & og.fire.isin([3, 4])])
    drv = og[(og.year > 0) & og.driver.between(1, 7)].groupby(["rid", "driver"]).ha.sum().reset_index()
    top = drv.sort_values("ha", ascending=False).drop_duplicates("rid").set_index("rid")
    rows = []
    for rid, u in sorted(names.items(), key=lambda kv: (kv[1]["province"], kv[1]["regency"])):
        f0 = float(og2001.get(rid, 0.0))
        lo = float(lost.get(rid, 0.0))
        rows.append({"rid": rid, "regency": u["regency"], "province": u["province"],
                     "island": rc.island_of(u["province"]) if u["province"] in rc.province_names() else None,
                     "forest_2001": round(f0), "lost": round(lo), "lost_2021_2025": round(float(lost_recent.get(rid, 0.0))),
                     "left_2025": round(float(left.get(rid, 0.0))), "tree_cover_2021_2025": round(float(tcl_recent.get(rid, 0.0))),
                     "driver": int(top.driver.get(rid)) if rid in top.index else None,
                     "fire_share": (float(fire.get(rid, 0.0)) / lo) if lo > 0 else None})
    total_lost = float(og[og.year > 0].ha.sum())
    l1 = rec("L-1") or {}
    same(sum(l1.get("series_ha", {}).values()), float(admin[(admin.og == 1) & (admin.year > 0)].ha.sum()), 1e-6, "regency tables against L-1")
    return {"units": [tidy(r, 4) for r in rows if r["rid"] not in NOT_REGENCIES],
            "other_outlines": [tidy(r, 4) for r in rows if r["rid"] in NOT_REGENCIES],
            "drivers": {str(k): v for k, v in rc.SIMS_CODES.items()},
            "outside_regencies_lost": round(float(admin[(admin.rid == 0) & (admin.og == 1) & (admin.year > 0)].ha.sum())),
            "national_lost": round(total_lost), "forest": forest_totals(admin), "boundaries_year": 2020}


# ── the maps (M-5, M-6) ─────────────────────────────────────────────────────────────────────────────────────────
GRID = 0.05
LEVELS = [0.1 * (3000 / 0.1) ** (k / 14) for k in range(15)]       # lower bounds of classes 1..15, hectares


def klass(ha: np.ndarray) -> np.ndarray:
    q = np.searchsorted(LEVELS, ha, side="right")                 # 0 below 0.1 ha
    q[(ha > 0) & (q == 0)] = 1
    return np.clip(q, 0, 15).astype(np.uint8)


def cell_frames(df: pd.DataFrame, key: str, keys: list) -> tuple[np.ndarray, np.ndarray, dict]:
    """Sparse cells on one national 0.05-degree grid: the cell index, and one class per frame (4 bits each)."""
    west = np.array([rc.tile_origin(t)[0] for t in df.tile])
    north = np.array([rc.tile_origin(t)[1] for t in df.tile])
    row_t, col_t = df.hcell.to_numpy() // 200, df.hcell.to_numpy() % 200
    lon = west + col_t * GRID
    lat = north - row_t * GRID
    W, N = 94.0, 7.0
    gc = np.rint((lon - W) / GRID).astype(np.int64)
    gr = np.rint((N - lat) / GRID).astype(np.int64)
    cols, rows = int(round((142.0 - W) / GRID)), int(round((N + 12.0) / GRID))
    idx = gr * cols + gc
    frame = df[key].map({k: i for i, k in enumerate(keys)}).to_numpy()
    cells = np.unique(idx)
    pos = np.searchsorted(cells, idx)
    m = np.zeros((len(cells), len(keys)), dtype=np.float64)
    np.add.at(m, (pos, frame), df.ha.to_numpy())
    q = klass(m.ravel()).reshape(m.shape)
    grid = {"box": [W, N - rows * GRID, W + cols * GRID, N], "cols": cols, "rows": rows, "cell": GRID}
    return cells.astype(np.uint32), q, grid


def pack(cells: np.ndarray, q: np.ndarray) -> dict:
    n, f = q.shape
    flat = q.ravel()
    if len(flat) % 2:
        flat = np.append(flat, 0)
    nib = (flat[0::2] << 4 | flat[1::2]).astype(np.uint8)
    return {"n": int(n), "nframes": int(f), "idx": base64.b64encode(cells.astype("<u4").tobytes()).decode(),
            "q": base64.b64encode(nib.tobytes()).decode()}


def simplify(pts: list, tol: float) -> list:
    """Douglas-Peucker on a ring of (lon, lat). A closed ring starts and ends on one point, so it is cut at the point
    farthest from its start and each half is simplified on its own."""
    if len(pts) < 4:
        return pts
    if pts[0] == pts[-1]:
        far = max(range(1, len(pts) - 1), key=lambda i: math.hypot(pts[i][0] - pts[0][0], pts[i][1] - pts[0][1]))
        a, b = simplify_open(pts[:far + 1], tol), simplify_open(pts[far:], tol)
        return a[:-1] + b
    return simplify_open(pts, tol)


def simplify_open(pts: list, tol: float) -> list:
    if len(pts) < 3:
        return pts
    keep = [False] * len(pts)
    keep[0] = keep[-1] = True
    stack = [(0, len(pts) - 1)]
    while stack:
        i, j = stack.pop()
        (x1, y1), (x2, y2) = pts[i], pts[j]
        dx, dy = x2 - x1, y2 - y1
        L = math.hypot(dx, dy) or 1e-12
        best, k = -1.0, -1
        for t in range(i + 1, j):
            x0, y0 = pts[t]
            d = abs(dy * x0 - dx * y0 + x2 * y1 - y2 * x1) / L
            if d > best:
                best, k = d, t
        if best > tol and k > 0:
            keep[k] = True
            stack += [(i, k), (k, j)]
    return [p for p, kp in zip(pts, keep) if kp]


def ring_area(r: list) -> float:
    return abs(sum(r[i][0] * r[i + 1][1] - r[i + 1][0] * r[i][1] for i in range(len(r) - 1))) / 2


def outline() -> tuple[list, str] | tuple[None, None]:
    g = rd(ADM1)
    if not g:
        SKIPPED.append("map outline: no province file")
        return None, None
    rings = []
    for f in g["features"]:
        geom = f["geometry"]
        polys = geom["coordinates"] if geom["type"] == "MultiPolygon" else [geom["coordinates"]]
        for poly in polys:
            ring = poly[0]
            if ring_area(ring) < 0.004:                            # islets under about 50 km2 are left out of the outline
                continue
            s = simplify(ring, 0.012)
            if len(s) >= 4:
                rings.append([round(v, 3) for p in s for v in p])
    return rings, "geoBoundaries gbOpen IDN ADM1, from OpenStreetMap (© OpenStreetMap contributors, ODbL 1.0)"


def hero(hero_df: pd.DataFrame | None, ser: dict) -> dict | None:
    if hero_df is None:
        SKIPPED.append("hero map: no 30 m pass tables")
        return None
    years = list(rc.YEARS)
    df = hero_df[hero_df.year.isin(years)]
    by_year = df.groupby("year").ha.sum()
    for y in years:                                                # the map's cells add up to the national series
        same(by_year.get(y, 0.0), ser["old_growth_ha"][years.index(y)], 1e-6, f"hero {y}")
    cells, q, grid = cell_frames(df, "year", years)
    rings, src = outline()
    return {**grid, "frames": years, "levels_ha": [round(v, 3) for v in LEVELS], **pack(cells, q),
            "outline": rings, "outline_source": src,
            "totals_ha": [round(v) for v in ser["old_growth_ha"]], "east_share": [r6(v, 4) for v in ser["east_share"]]}


def inside_indonesia(cells: np.ndarray, grid: dict) -> np.ndarray | None:
    """Which 0.05-degree cells have their centre inside a province: the provinces drawn on a grid four times finer
    than the cells (holes cleared), then read at each cell's centre."""
    g = rd(ADM1)
    if not g:
        SKIPPED.append("2026 alert map: no province file, so cells outside Indonesia were not removed")
        return None
    from PIL import Image, ImageDraw
    S, cols, rows = 4, grid["cols"], grid["rows"]
    W0, N0 = grid["box"][0], grid["box"][3]
    img = Image.new("1", (cols * S, rows * S), 0)
    d = ImageDraw.Draw(img)
    xy = lambda ring: [((lon - W0) / GRID * S, (N0 - lat) / GRID * S) for lon, lat in ring]
    for f in g["features"]:
        geom = f["geometry"]
        for poly in geom["coordinates"] if geom["type"] == "MultiPolygon" else [geom["coordinates"]]:
            d.polygon(xy(poly[0]), fill=1)
            for hole in poly[1:]:
                d.polygon(xy(hole), fill=0)
    a = np.array(img, dtype=bool)
    r, c = cells.astype(np.int64) // cols, cells.astype(np.int64) % cols
    ok = (r >= 0) & (r < rows)                                     # cells beyond the map's box are not Indonesia's
    out = np.zeros(len(cells), dtype=bool)
    out[ok] = a[r[ok] * S + S // 2, c[ok] * S + S // 2]
    return out


def alerts2026() -> tuple[dict | None, dict | None]:
    m6 = load_parquets("alerts/*_m6.parquet")
    done = [rd(Path(p), {}) for p in sorted(glob.glob(str(REV / "alerts" / "*.done.json")))]
    if m6 is None or not len(m6):
        SKIPPED.append("2026 alert map: no alert tables")
        return None, None
    sources = {d.get("m6_source") for d in done if d.get("m6_source")}
    months = sorted(int(x) for x in m6.month.unique())
    keys = list(range(1, max(months) + 1))
    cells, q, grid = cell_frames(m6, "month", keys)
    # the alerts pass counted every alert in the case's tiles, Malaysia's and Papua New Guinea's among them; the map
    # shows Indonesia only, as the case defines it: the cells whose centre falls in a province
    keep = inside_indonesia(cells, grid)
    if keep is not None:
        cells, q = cells[keep], q[keep]
    rings, src = outline()
    pulled = max((d.get("written") or "")[:10] for d in done if d.get("m6_source"))
    # the one pull's own manifest (archived with its tiles, copied beside the records) names the version it took
    latest = rd(REV / "radd_latest_manifest.json", {}).get("version") if sources == {"fresh pull"} else None
    info = {"first": "2026-01", "last": f"2026-{max(months):02d}",
            "source": latest or ("the latest version" if sources == {"fresh pull"} else "v20260823"),
            "version": latest, "processed": pulled}
    return ({**grid, "frames": [f"2026-{m:02d}" for m in keys], "levels_ha": [round(v, 3) for v in LEVELS], **pack(cells, q),
             "outline": rings, "outline_source": src, **info}, info)


# ── meta ────────────────────────────────────────────────────────────────────────────────────────────────────────
_MONTH = {m: i for i, m in enumerate(MONTHS, 1)}


def iso(d: str, mon: str, y: str) -> str | None:
    return f"{y}-{_MONTH[mon]:02d}-{int(d):02d}" if mon in _MONTH else None


def spec_explanations() -> dict[str, list[str]]:
    """The spec's 'Honest explanations, written now' section, as {check id: [sentences]}."""
    text = SPEC.read_text()
    sec = text.split("## Honest explanations, written now", 1)[1].split("\n## ", 1)[0]
    out: dict[str, list[str]] = {}
    cur = None
    for line in sec.splitlines():
        m = re.match(r"^- \*\*([A-Z0-9]+-[0-9a-z]+):\*\*\s*(.*)$", line)
        if m:
            cur = m.group(1)
            out[cur] = [m.group(2).strip()] if m.group(2).strip() else []
            continue
        if cur is None or not line.strip():
            continue
        if re.match(r"^  - ", line):
            out[cur].append(line.strip()[2:].strip())
        elif line.startswith("  ") and out[cur]:
            out[cur][-1] += " " + line.strip()
    return out


def spec_dates() -> dict:
    text = SPEC.read_text()
    m = re.search(r"Written on (\d{1,2}) (\w+) (\d{4})", text)
    out = {"written": iso(*m.groups()) if m else None, "amendments": []}
    sec = text.split("## Amendments", 1)[1] if "## Amendments" in text else ""
    for a in re.finditer(r"^\*\*Amendment (\d+), (\d{1,2}) (\w+) (\d{4}): (.+?)\*\*", sec, re.M):
        out["amendments"].append({"n": int(a.group(1)), "date": iso(a.group(2), a.group(3), a.group(4)), "title": a.group(5).strip().rstrip(".")})
    return out


def said_simply() -> dict:
    """The spec's fixed comparisons ("Said simply"): the pitch, Jakarta and the minutes in a year."""
    text = SPEC.read_text()
    p = re.search(r"a football pitch is (\d+) × (\d+) m, which is ([\d.]+) ha", text)
    j = re.search(r"Jakarta is ([\d,]+) ha", text)
    mins = re.search(r"a year has ([\d,]+) minutes, or ([\d,]+) in a leap year", text)
    if not (p and j and mins):
        raise SystemExit("export stopped: the spec's 'Said simply' constants were not found")
    L, W, ha = int(p.group(1)), int(p.group(2)), float(p.group(3))
    same(round(L * W / 10000, 3), ha, 1e-9, "the pitch's area")
    return {"pitch_m": [L, W], "pitch_ha": ha, "jakarta_ha": int(j.group(1).replace(",", "")),
            "minutes_year": int(mins.group(1).replace(",", "")), "minutes_leap_year": int(mins.group(2).replace(",", ""))}


def inputs_list() -> list[dict]:
    """The datasets behind the raster checks, as their records list them: names, versions, licences and citations
    only, never paths. Where a record lists the files it read from a public store, the day they were read and the
    store's folder are passed on too (MapBiomas asks to be cited with both)."""
    r = rec("L-3") or {}
    out = []
    for i in r.get("inputs") or []:
        keep = {k: i[k] for k in ("dataset", "licence", "cite", "credit", "doi") if k in i}
        if not keep and "what" in i:
            keep = {"dataset": i["what"]}
        files = [f for f in (i.get("files") or {}).values() if isinstance(f, dict) and f.get("url") and f.get("retrieved")]
        if keep and files:
            keep["retrieved"] = min(f["retrieved"] for f in files)[:10]
            keep["from"] = files[0]["url"].rsplit("/", 1)[0] + "/"
        if keep:
            out.append(keep)
    return out


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    PUB.mkdir(parents=True, exist_ok=True)
    admin = load_parquets("pass/*_admin.parquet")
    hero_df = load_parquets("pass/*_hero.parquet")
    ser = series()
    ck = checks(admin)
    ck["new"]["F-1"]["_series"] = f1_series(admin)
    ck["new"]["F-3"]["_series"] = f3_series()
    ck["earlier"] = earlier()
    reg = regencies(admin)
    h = hero(hero_df, ser)
    a26, a26info = alerts2026()
    said = said_simply()
    windows = {"loss": [rc.YEARS[0], rc.YEARS[-1]], "l4_alerts": MARKS["L-4"]["window"], "l5_alerts": MARKS["L-5"]["window"],
               "m6": [a26info["first"], a26info["last"]] if a26info else None}
    last = max([f"{rc.YEARS[-1]}-12", MARKS["L-4"]["window"][1][:7]] + ([a26info["last"]] if a26info else []))
    meta = {"window": {"from": str(rc.YEARS[0]), "to": last, **windows}, "explanations": spec_explanations(),
            "spec": spec_dates(), "said": said, "inputs": inputs_list(), "radd_checks_version": rc.RADD_VERSION,
            "alerts2026": a26info, "skipped": SKIPPED}
    for name, obj in (("checks", ck), ("series", ser), ("regencies", reg), ("meta", meta)):
        if obj is None:
            (OUT / f"{name}.json").unlink(missing_ok=True)
            print(f"  left out web/src/data/revamp/{name}.json")
            continue
        (OUT / f"{name}.json").write_text(json.dumps(tidy(obj), ensure_ascii=False, allow_nan=False, separators=(",", ":")) + "\n")
        print(f"  wrote web/src/data/revamp/{name}.json ({(OUT / f'{name}.json').stat().st_size:,} bytes)")
    for name, obj in (("hero", h), ("alerts2026", a26)):
        if obj is None:
            continue
        (PUB / f"{name}.json").write_text(json.dumps(obj, ensure_ascii=False, allow_nan=False, separators=(",", ":")) + "\n")
        print(f"  wrote web/public/data/{name}.json ({(PUB / f'{name}.json').stat().st_size:,} bytes)")
    print(f"  data window: {meta['window']['from']} to {meta['window']['to']}; code unchanged: {ck['code_unchanged']}")
    for s in SKIPPED:
        print(f"  left out: {s}")


if __name__ == "__main__":
    main()
