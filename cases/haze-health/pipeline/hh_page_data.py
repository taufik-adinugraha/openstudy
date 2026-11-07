"""The pages' data: web/src/data/*.json, written from the records in data/checks and the collected inputs.

    python -I hh_page_data.py

Nothing here is typed: every number comes from a record a pipeline step wrote (data/checks/<id>.json), from a
collected file (NEA's monitors, the releases table, the order register) or from the spec's constants in hh_common.
The AERONET counts of G-1 stay in data/checks: no AERONET-based result reaches a page before the owner's note to the
site PIs (spec, Definitions). The files written:
- summary.json    every gate, check and measure of the spec: scored (a compact copy of its record) or waiting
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
import hh_score as S  # noqa: E402

OUT = c.CASE / "web" / "src" / "data"
QUESTION_OF = {"G": "gates", "Q1": 1, "Q2": 2, "Q3": 3, "Q4": 4, "Q5": 5, "Q6": 6, "Q7": 7, "Q8": 8, "M": "measured",
               "PT": "measured"}


def question_of(cid: str):
    head = cid.split("-")[0]
    return QUESTION_OF.get(head, QUESTION_OF.get(head[0]))


def compact(cid: str, rec: dict) -> dict:
    out = {"id": cid, "what": rec.get("what"), "rule": rec.get("rule"), "status": rec.get("status"),
           "computed_utc": rec.get("computed_utc"), "scoring_pass": rec.get("scoring_pass")}
    if cid == "G-1":
        out["nea"] = rec["nea"]
        out["aeronet_sites"] = sorted(rec["aeronet"])
        out["aeronet_withheld"] = "AERONET counts stay in the record until the owner has written to the site PIs"
    elif cid == "G-7":
        out.update({k: rec[k] for k in ("regencies_with_any_order", "n_qualifying", "share_qualifying")})
    elif cid == "Q4-2":
        d = rec.get("detail", {})
        keep = ("status", "c", "ci", "ci_urti_minus_diarrhoea", "percent_urti", "percent_urti_ci", "h2015_reported",
                "haze_weeks_under_c", "flu_entered", "weeks", "haze_weeks", "weeks_left_out_missing_row", "why")
        out["detail"] = {k: d[k] for k in keep if k in d}
        if "h2015_reported" in d:
            out["detail"]["percent_2015"] = {k: 100 * (math.exp(v) - 1) for k, v in d["h2015_reported"].items()}
        out["decisive_years_now"] = rec.get("decisive_years_now")
        out["cda"] = rec.get("cda")
        out["attribution"] = rec.get("attribution")
    elif cid == "M-5":
        out["singapore_measured"] = rec["singapore_measured"]
        out["malaysia_brunei_models"] = rec["malaysia_brunei_models"]
    elif cid == "PT-4":
        out["detail"] = rec["detail"]
        out["by_season"] = rec["by_season"]
    return out


def checks() -> dict:
    p1 = c.read_json(c.CHECKS / "_pass1.json", {})
    recs = {}
    for cid in c.CHECK_ORDER:
        rec = c.read_json(c.CHECKS / f"{cid}.json")
        if rec and rec.get("status") != "waiting for an amendment":
            recs[cid] = compact(cid, rec)
        else:
            recs[cid] = {"id": cid, "status": "waiting", "question": question_of(cid)}
        recs[cid]["question"] = question_of(cid)
    return {"pass1": {k: p1.get(k) for k in ("computed_utc", "scored", "waiting", "amendment", "partly")},
            "order": list(c.CHECK_ORDER), "records": recs,
            "thresholds": {"decide": c.T_DECIDE, "who": c.T_WHO, "it3": c.T_IT3, "psi_haze": c.PSI_HAZE},
            "marks": {"G1_nea_share": c.G1["nea_share"], "G1_aeronet_min": c.G1["aeronet_min"],
                      "G7": c.G7, "Q42_min_haze_weeks": c.Q42["min_haze_weeks"], "Q42_first_day": c.Q42["first_day"],
                      "Q42_last_free_year": c.Q42["last_free_year"], "Q42_cda_last_week_end": c.Q42["cda_last_week_end"],
                      "n_boot": c.N_BOOT, "block_weeks_sg": c.BLOCK_WEEKS_SG}}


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
    c.write_json(OUT / "singapore.json", sg)
    c.write_json(OUT / "releases.json", rel)
    c.write_json(OUT / "register.json", reg)
    hol = c.read_json(c.INPUTS / "sg_public_holidays" / "holidays.json", {})
    poly = c.read_json(c.RAW / "sg_polyclinic" / "manifest.json", {"files": {}})
    span = next((v.get("span") for v in poly["files"].values() if v.get("span")), {})
    data_to = max(x for x in [sg["record_to"], max(r["released"] for r in rel["releases"]), reg["published_to"]] if x)
    c.write_json(OUT / "meta.json", {
        "data_from": sg["record_from"], "data_to": data_to, "singapore_record": [sg["record_from"], sg["record_to"]],
        "polyclinic_weeks": [span.get("first_week"), span.get("last_week")],
        "holiday_years": hol.get("years"), "holiday_captures": {y: v.get("capture", "")[:8] for y, v in
                                                                (hol.get("captures") or {}).items()},
        "releases": [min(r["released"] for r in rel["releases"]), max(r["released"] for r in rel["releases"])],
        "register_published": [reg["published_from"], reg["published_to"]],
        "pass1_utc": ck["pass1"]["computed_utc"], "written_utc": c.utc_now(),
        "spec": "cases/haze-health/spec/spec-2026-10.md"})
    c.log(f"page data written to {c.rel(OUT)}: checks ({len(ck['records'])}), singapore ({len(sg['seasons'])} seasons), "
          f"releases ({rel['n']}), register ({reg['n_orders']} orders)")
    return c.OK


if __name__ == "__main__":
    c.main_guard(main)
