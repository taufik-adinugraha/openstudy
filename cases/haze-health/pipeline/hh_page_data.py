"""The pages' data: web/src/data/*.json, written from the records in data/checks and the collected inputs.

    python -I hh_page_data.py

Nothing here is typed: every number comes from a record a pipeline step wrote (data/checks/<id>.json), from a
collected file (NEA's monitors, the releases table, the order register) or from the spec's constants in hh_common.
The AERONET counts of G-1 stay in data/checks: no AERONET-based result reaches a page before the owner's note to the
site PIs (spec, Definitions). The files written:
- summary.json    every gate, check and measure of the spec: a compact copy of its record (derived figures only: no
                  weekly count of the ministry's leaves data/), or why it was not run
- islands.json    Sumatra and Kalimantan, the main page's area (spec, Amendment 6), from data/checks/two-islands.json
- singapore.json  NEA's daily PM2.5 and the 24-hour PSI haze days for the four seasons (the measured record M-5 counts)
- releases.json   Kemenkes's and BNPB's dated 2026 releases, each a point with its window and regency count
- register.json   the 2026 school-order register (G-7's input) and G-7's result
- meta.json       the data window the pages state ("data <from> to <to>"), read from the files
"""
from __future__ import annotations

import csv
import math
import re
import sys
from collections import Counter
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import hh_common as c  # noqa: E402
import hh_ground as gr  # noqa: E402
import hh_measures as ms  # noqa: E402
import hh_score as S  # noqa: E402

OUT = c.CASE / "web" / "src" / "data"
QUESTION_OF = {"G": "gates", "Q1": 1, "Q2": 2, "Q3": 3, "Q4": 4, "Q5": 5, "Q6": 6, "Q7": 7, "Q8": 8, "M": "measured",
               "PT": "measured"}


def question_of(cid: str):
    head = cid.split("-")[0]
    return QUESTION_OF.get(head, QUESTION_OF.get(head[0]))


AERONET_NOTE = "AERONET counts stay in the record until the owner has written to the site PIs"
NOT_COLLECTED = {
    "Q5-2": "The ministry's yearly health profiles, which count pneumonia in children under five, have not been collected.",
    "M-7": "The population map for 1997 has not been collected.",
    "M-8": "The airports' visibility records have not been collected."}


def _pick(d: dict, *keys) -> dict:
    return {k: d[k] for k in keys if k in d}


def ispa_province(v: dict, weeks: list[int] | None) -> dict:
    """One province of Q3-1 or Q3-2 as ratios and growth only (spec, 'Never republished': whole SKDR tables).
    before = 2026 over 2025 in weeks 1-24, minus 1; in_weeks = the same in the smoke weeks; ratio = observed / expected."""
    out = _pick(v, "ratio", "P95", "n_placebos", "placebo_ratio_median", "why")
    if v.get("R_used") is not None:
        out["before"] = v["R_used"] - 1
        if v.get("ratio") is not None:
            out["in_weeks"] = v["ratio"] * v["R_used"] - 1
    if v.get("placebo_ratios"):
        out["placebos"] = dict(sorted(v["placebo_ratios"].items()))
    if weeks:
        out["weeks"] = [min(weeks), max(weeks)]
    return out


def season_window_weeks() -> dict:
    g6 = c.read_json(c.CHECKS / "G-6.json", {}).get("provinces", {})
    return {p: v["weeks"] for p, v in g6.items()}


def compact(cid: str, rec: dict) -> dict:
    out = {"id": cid, "what": rec.get("what"), "status": rec.get("status"), "computed_utc": rec.get("computed_utc")}
    if cid == "G-1":
        out["nea"] = rec["nea"]
        out["aeronet_sites"] = sorted(rec["aeronet"])
        out["aeronet_withheld"] = AERONET_NOTE
    elif cid in ("G-2", "G-3", "Q6-1", "Q6-2", "Q6-5"):
        out["products"] = rec["products"]
        if cid == "Q6-1":
            out["central"] = rec["central_product"]
            out["excess_2026"] = {p: v["excess_2026"] for p, v in rec["eligibility"].items()}
        if cid == "Q6-2":
            # the published test of the central product near the fires, as the record quotes it, in numbers
            hi, lo = re.search(r"(\d+)% low on days above 100 and (\d+)% low", rec["products"]["CAMS-F"]
                               ["palangka_raya_2019"]["published"]).groups()
            out["published_cams"] = {"low_above_100": int(hi), "low_other": int(lo)}
    elif cid == "G-4":
        out.update(_pick(rec, "share_within_10pct", "regencies"))
    elif cid == "G-5":
        v = rec["verdicts"]
        out["reports"] = len(v)
        out["read"] = {s: sum(1 for x in v.values() if x[s].startswith("pass")) for s in ("ispa", "diare_akut", "ghpr")}
        out["ispa_by_year"] = {y: [sum(1 for k, x in v.items() if k[:4] == y and x["ispa"].startswith("pass")),
                                   sum(1 for k in v if k[:4] == y)] for y in sorted({k[:4] for k in v})}
    elif cid == "G-6":
        out["provinces"] = {p: _pick(v, "a_ok", "b_ok", "c_ok", "weeks", "weekly_share", "enters_q31_q32",
                                     "enters_q33_q41") for p, v in rec["provinces"].items()}
    elif cid == "G-7":
        out.update(_pick(rec, "regencies_with_any_order", "n_qualifying", "share_qualifying"))
    elif cid in ("Q1-1", "Q1-2", "Q1-3"):
        out.update(detail=rec["detail"], fire_provinces_R=rec["fire_provinces_R"])
    elif cid == "Q2-1":
        nm = regency_names()
        out["shared"] = rec["detail"]["shared_person_days_days"]
        out["lists"] = {p: [[nm.get(x, x) for x in lst] for lst in two] for p, two in rec["detail"]["lists"].items()}
    elif cid in ("Q2-2", "Q3-3", "Q4-1", "Q7-3", "Q7-4", "Q7-5", "PT-4", "PT-5"):
        out["detail"] = rec["detail"]
        out.update(_pick(rec, "floor", "raw", "central_product", "band"))
    elif cid == "Q3-1":
        w, pv = season_window_weeks(), rec["detail"]["provinces"]
        o = sum(v["O"] for v in pv.values())
        out["provinces"] = {p: ispa_province(v, w.get(p)) for p, v in pv.items()}
        out["above"] = rec["detail"]["above"]
        out["pooled"] = {"in_weeks": o / sum(v["E"] / v["R_used"] for v in pv.values()) - 1,
                         "ratio": o / sum(v["E"] for v in pv.values())}
        # the plan's two other readings of the growth before the season, which decide nothing: growth from weeks 25-27
        late = [v for v in pv.values() if math.isfinite(v["R_weeks_25_27_sensitivity"] or math.nan)]
        out["reported_only"] = {"weeks_25_27_ratio": sum(v["O"] for v in late) / sum(v["E"] / v["R_used"] * v["R_weeks_25_27_sensitivity"] for v in late),
                                "weeks_25_27_n": len(late)}
        out["final"] = rec["final_after_q3_2"]
    elif cid == "Q3-2":
        out["controls"] = {k: {"status": v["status"], "above": v["above"], "n_left": v["n_left"],
                               "provinces": {p: ispa_province(x, None) for p, x in v["provinces"].items()}}
                           for k, v in rec["controls"].items()}
    elif cid == "Q4-2":
        d = rec.get("detail", {})
        keep = ("status", "c", "ci", "ci_urti_minus_diarrhoea", "percent_urti", "percent_urti_ci", "h2015_reported",
                "haze_weeks_under_c", "flu_entered", "weeks", "haze_weeks", "weeks_left_out_missing_row", "why")
        out["detail"] = {k: d[k] for k in keep if k in d}
        if "h2015_reported" in d:
            out["detail"]["percent_2015"] = {k: 100 * (math.exp(v) - 1) for k, v in d["h2015_reported"].items()}
        if "c" in d:
            out["detail"]["percent"] = {k: [100 * (math.exp(x) - 1) for x in (d["c"][k], *d["ci"][k])] for k in d["c"]}
        out["attribution"] = polyclinic_attribution()
    elif cid == "Q6-3":
        out.update(sites=rec["sites"], one_processor=rec.get("one_processor"))
    elif cid == "Q6-4":
        out["sites"] = {k: v for k, v in rec["sites"].items() if k.startswith("Singapore")}
        out["withheld"] = sorted({k.rsplit(" ", 1)[0] for k in rec["sites"]} - {"Singapore"})
    elif cid in ("Q7-1", "Q7-2"):
        out["detail"] = rec["detail"]
        out["floor"] = rec["floor"]["floor"]
    elif cid == "M-1":
        # million person-days, whole country; smoke-driven and plain are different counts, never added
        out["million"] = {p: {y: {k: v["M-1"]["Indonesia"][k] / 1e6 for k in ("plain_55", "smoke_driven_55",
                              "smoke_driven_15")} for y, v in ys.items()} for p, ys in rec["by_product"].items()}
    elif cid == "M-2":
        out["million"] = {p: {y: {k: x / 1e6 for k, x in v.items()} for y, v in ys.items()}
                          for p, ys in rec["by_product"].items()}
    elif cid == "M-4":
        out["counts"] = {p: {y: [len(v["regencies"]), len(v["provinces"])] for y, v in ys.items()}
                         for p, ys in rec["by_product"].items()}
    elif cid == "M-5":
        out["singapore_measured"] = rec["singapore_measured"]
        out["malaysia_brunei_models"] = rec["malaysia_brunei_models"]
    elif cid == "M-6":
        out["shares"] = {k: v for k, v in rec["shares"].items() if k in ("VIIRS-DB", "OMI")}
        out["aeronet_withheld"] = AERONET_NOTE
    elif cid == "PT-8":
        out["onsets"] = rec["onsets"]
    if rec.get("why"):
        out["why"] = rec["why"]
    return out


def m3_summary(rec: dict) -> dict:
    """M-3's record sits inside M-1's: the median regency's smoke excess (ug/m3 x days, signed) of the season."""
    out = {}
    for p, ys in rec["by_product"].items():
        out[p] = {y: float(sorted(v["M-3"]["signed"])[len(v["M-3"]["signed"]) // 2]) for y, v in ys.items()}
    return out


def polyclinic_attribution() -> str:
    man = c.read_json(c.RAW / "sg_polyclinic" / "manifest.json", {"files": {}})
    acc = sorted(v.get("accessed_utc", "") for v in man["files"].values() if v.get("accessed_utc"))
    return c.LICENCE_SG.format(name="Average Daily Polyclinic Attendances for Selected Diseases",
                               date=acc[-1][:10] if acc else "")


def regency_names() -> dict[str, str]:
    j = c.read_json(c.RAW / "bps" / "var2790_2026.json")
    return {str(v["val"]): str(v["label"]).strip() for v in j["vervar"]}


def checks() -> dict:
    g7 = c.read_json(c.CHECKS / "G-7.json", {})
    recs = {}
    for cid in c.CHECK_ORDER:
        rec = c.read_json(c.CHECKS / f"{cid}.json")
        if cid == "M-3":
            m1 = c.read_json(c.CHECKS / "M-1.json")
            recs[cid] = {"id": cid, "status": "measured", "computed_utc": m1["computed_utc"], "median": m3_summary(m1)}
        elif cid in NOT_COLLECTED:
            recs[cid] = {"id": cid, "status": "not collected", "why": NOT_COLLECTED[cid]}
        elif cid in ("Q8-1", "PT-2", "PT-3") and g7.get("status") != "usable":
            # Q8-1's rule: undecidable when the register is not usable; PT-2 and PT-3 read the same closed orders
            recs[cid] = {"id": cid, "status": "undecidable" if cid == "Q8-1" else "not run",
                         "why": "The register of school orders is not usable."}
        elif cid in ("PT-6", "PT-7"):
            recs[cid] = {"id": cid, "status": "from published studies"}
        elif rec:
            recs[cid] = compact(cid, rec)
        else:
            raise SystemExit(f"{cid}: no record and no reason why")
        recs[cid]["question"] = question_of(cid)
    grid = c.read_json(c.CHECKS / "deaths-grid.json")
    return {"order": list(c.CHECK_ORDER), "records": recs,
            "scored_utc": max(r["computed_utc"] for r in recs.values() if r.get("computed_utc")),
            "deaths_national": {"grid": grid["grid"], "cells": {k: {"net": v} for k, v in grid["cells"].items()}},
            "quiet_years": {p: v["years"] for p, v in c.read_json(c.CHECKS / "quiet-years.json")["products"].items()},
            "thresholds": {"decide": c.T_DECIDE, "who": c.T_WHO, "it3": c.T_IT3, "psi_haze": c.PSI_HAZE},
            "marks": {"G1_nea_share": c.G1["nea_share"], "G1_aeronet_min": c.G1["aeronet_min"],
                      "G7": c.G7, "Q42_min_haze_weeks": c.Q42["min_haze_weeks"], "Q42_first_day": c.Q42["first_day"],
                      "Q42_last_free_year": c.Q42["last_free_year"], "Q42_cda_last_week_end": c.Q42["cda_last_week_end"],
                      "n_boot": c.N_BOOT, "block_weeks_sg": c.BLOCK_WEEKS_SG},
            "licences": {"ghe": c.LICENCE_GHE, "bps": c.LICENCE_BPS, "worldpop": c.LICENCE_WORLDPOP, "wpp": c.LICENCE_WPP}}


def islands() -> dict:
    """Amendment 6's record with regency names in place of codes."""
    d = c.read_json(c.CHECKS / "two-islands.json")
    nm = regency_names()
    q21 = d["Q2-1"]
    out = {k: v for k, v in d.items() if k not in ("code_sha256", "versions", "Q2-1")}
    out["Q2-1"] = {"status": q21["status"], "shared": q21["shared_person_days_days"],
                   "lists": {p: [[nm.get(x, x) for x in lst] for lst in two] for p, two in q21["lists"].items()}}
    return out


def singapore(nea_d: dict, psi: dict) -> dict:
    haze = gr.psi_haze_days(psi)
    pmax = gr.psi_max_by_day(psi)
    man = c.read_json(c.RAW / "nea" / "manifest.json", {"files": {}})
    acc = sorted(v.get("accessed_utc", "") for v in man["files"].values() if v.get("accessed_utc"))
    seasons = {}
    for y in c.SEASONS:
        ds = c.window_days(y)
        seasons[y] = {"dates": [d.isoformat() for d in ds],
                      "pm25": [round(nea_d[d]["pm25"], 1) if d in nea_d and nea_d[d]["valid"] else None for d in ds],
                      "psi_haze": [d in haze for d in ds],
                      "psi_max": [pmax.get(d) if d in pmax and math.isfinite(pmax[d]) else None for d in ds]}
        vals = [v for v in seasons[y]["pm25"] if v is not None]
        seasons[y]["max_pm25"] = max(vals) if vals else None
        seasons[y]["max_pm25_date"] = seasons[y]["dates"][seasons[y]["pm25"].index(seasons[y]["max_pm25"])] if vals else None
        seasons[y]["psi_haze_days"] = sum(seasons[y]["psi_haze"])
        seasons[y]["psi_300_days"] = [d.isoformat() for d in ms.pt4(pmax, y)["days"]]
    all_days = sorted(d for d, v in nea_d.items() if v["valid"])
    return {"attribution": c.LICENCE_SG.format(name="Historical 1-hr PM2.5 and Historical 24-hr PSI (NEA)",
                                                date=acc[-1][:10] if acc else ""),
            "record_from": all_days[0].isoformat(), "record_to": all_days[-1].isoformat(),
            "rules": {"hour_min_regions": c.NEA_MIN_REGIONS, "day_min_hours": c.MONITOR_MIN_HOURS,
                      "psi_haze_above": c.PSI_HAZE},
            "seasons": seasons}


def _int(s: str):
    m = re.search(r"\d[\d,.]*", s or "")
    if not m:
        return None
    return int(m.group(0).replace(",", "").replace(".", ""))


def releases() -> dict:
    rows = c.read_csv(c.RELEASES / "releases-2026.csv")
    man = c.read_json(c.RELEASES / "manifest.json", {})
    out = []
    for r in rows:
        srcs = []
        for part in (r.get("saved_copies") or "").split(" | "):
            bits = part.split(":", 2)
            if len(bits) == 3 and bits[2].startswith("http"):
                srcs.append({"slug": bits[0], "url": bits[2]})
        out.append({"id": int(r["id"]), "released": r["released"], "who_where": r["who_where"],
                    "data_as_of": r["data_as_of"], "window_start": r["window_start"] or None,
                    "window_end": r["window_end"] or None, "window_text": r["window_text"],
                    "cumulative_ispa": _int(r["cumulative_ispa"]), "age_0_5": _int(r["age_0_5"]),
                    "age_0_5_text": r["age_0_5"], "regencies_text": r["regencies"], "regencies_n": _int(r["regencies"]),
                    "daily_text": r["daily"], "daily_meaning": r["daily_meaning"], "other_groups": r["other_groups"],
                    "joinable_with": [int(x) for x in (r["joinable_with"] or "").split(";") if x],
                    "sources": srcs})
    return {"headline": man.get("headline"), "terms": man.get("terms"), "later_check": man.get("later_check"),
            "n": len(out), "releases": out}


def register() -> dict:
    rows = c.read_csv(c.REGISTER / "orders-2026.csv")
    g7 = c.read_json(c.CHECKS / "G-7.json", {})
    names = {r["bps_prov_code"]: r["province"] for r in c.provinces()}
    orders, by_prov = [], {}
    for r in rows:
        o = {"id": r["order_id"], "province": r["province"], "prov": r["bps_prov_code"], "area_level": r["area_level"],
             "regency": r["regency"], "bps_code": r["bps_code"], "issuer_level": r["issuer_level"],
             "date_issued": r["date_issued"] or None, "start": r["start_date"] or None, "end": r["end_date"] or None,
             "end_open": r["end_open"] == "yes", "levels": r["levels_norm"] or r["levels"], "mode": r["mode"],
             "trigger_stated": r["trigger_stated"], "publisher": r["publisher"], "published": r["published_date"],
             "url": r["source_url"], "dates_conflict": r.get("dates_conflict", "no") == "yes"}
        orders.append(o)
        p = by_prov.setdefault(r["bps_prov_code"], {"province": r["province"], "orders": 0, "closed": 0,
                                                    "first_start": None, "last_end": None, "regencies": set()})
        p["orders"] += 1
        if o["start"] and o["end"] and not o["dates_conflict"]:
            p["closed"] += 1
            p["first_start"] = min(filter(None, [p["first_start"], o["start"]]))
            p["last_end"] = max(filter(None, [p["last_end"], o["end"]]))
        if r["bps_code"]:
            p["regencies"].add(r["bps_code"])
    for p in by_prov.values():
        p["regencies"] = len(p["regencies"])
    pub = sorted(o["published"] for o in orders if o["published"])
    return {"g7": {k: g7.get(k) for k in ("status", "regencies_with_any_order", "n_qualifying", "share_qualifying",
                                          "computed_utc")},
            "n_orders": len(orders), "modes": dict(Counter(o["mode"] for o in orders)),
            "area_levels": dict(Counter(o["area_level"] for o in orders)),
            "with_closed_dates": sum(1 for o in orders if o["start"] and o["end"] and not o["dates_conflict"]),
            "open_ended": sum(1 for o in orders if o["end_open"]),
            "published_from": pub[0] if pub else None, "published_to": pub[-1] if pub else None,
            "by_province": dict(sorted(by_prov.items())), "orders": orders, "province_names": names}


def tracer() -> dict:
    """The smoke-origin tracer moved here from the fire case on 6 November 2026: the two checks that tested it there
    (G-J3, G-J4 in the fire case's public/data/stats.json) and the tracing's settings (its data/article.json), copied so
    this app reads its own file. The fire case's files are read, never changed."""
    fire = c.REPO / "cases" / "fire-haze" / "web"
    st = c.read_json(fire / "public" / "data" / "stats.json", {})
    aj = c.read_json(fire / "src" / "data" / "article.json", {})
    return {"from": "cases/fire-haze/web (public/data/stats.json gates G-J3 and G-J4; src/data/article.json traj)",
            "copied_utc": c.utc_now(), "gates": {k: st.get("gates", {}).get(k) for k in ("G-J3", "G-J4")},
            "traj": aj.get("traj")}


def main() -> int:
    c.setup_log("page_data")
    c.write_json(OUT / "tracer.json", tracer())
    OUT.mkdir(parents=True, exist_ok=True)
    nea_d, psi = S.nea_tables()
    sg = singapore(nea_d, psi)
    rel = releases()
    reg = register()
    ck = checks()
    c.write_json(OUT / "summary.json", ck)
    c.write_json(OUT / "islands.json", islands())
    c.write_json(OUT / "singapore.json", sg)
    c.write_json(OUT / "releases.json", rel)
    c.write_json(OUT / "register.json", reg)
    hol = c.read_json(c.INPUTS / "sg_public_holidays" / "holidays.json", {})
    poly = c.read_json(c.RAW / "sg_polyclinic" / "manifest.json", {"files": {}})
    span = next((v.get("span") for v in poly["files"].values() if v.get("span")), {})
    data_to = max(x for x in [sg["record_to"], max(r["released"] for r in rel["releases"]), reg["published_to"]] if x)
    first = c.pull_days(min(ck["quiet_years"]["MERRA-2"]))[0].isoformat()      # the earliest day of any model or monitor used
    c.write_json(OUT / "meta.json", {
        "data_from": min(sg["record_from"], first), "data_to": data_to, "singapore_record": [sg["record_from"], sg["record_to"]],
        "polyclinic_weeks": [span.get("first_week"), span.get("last_week")],
        "holiday_years": hol.get("years"), "holiday_captures": {y: v.get("capture", "")[:8] for y, v in
                                                                (hol.get("captures") or {}).items()},
        "releases": [min(r["released"] for r in rel["releases"]), max(r["released"] for r in rel["releases"])],
        "register_published": [reg["published_from"], reg["published_to"]],
        "scored_utc": ck["scored_utc"], "written_utc": c.utc_now(),
        "spec": "cases/haze-health/spec/spec-2026-10.md"})
    c.log(f"page data written to {c.rel(OUT)}: checks ({len(ck['records'])}), singapore ({len(sg['seasons'])} seasons), "
          f"releases ({rel['n']}), register ({reg['n_orders']} orders)")
    return c.OK


if __name__ == "__main__":
    c.main_guard(main)
