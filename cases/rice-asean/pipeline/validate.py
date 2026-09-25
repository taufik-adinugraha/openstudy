"""Collect every check into one record, in the list shape ops/gates reads.

checks.py writes data/check_<id>.json, each carrying the freeze digest it ran under. This compares
EACH record's digest with the latest freeze and with the code and inputs as they are now, refuses
to publish a record computed under another freeze (re-run the check after a deliberate re-freeze),
joins the records to config.GATES (a gate with no record is "pending"), and writes data/stats.json
and web/public/data/stats.json.

Each gate carries: id, name, status (pass / fail / pending / disclosed), outcome, the key numbers,
the clauses, the sensitivities that decide nothing, the registered commit, the freeze digest and the
first-run time.
"""

from __future__ import annotations

import json

from config import DATA, GATES, OUTCOME_STATUS, ROOT
from freeze import fingerprint, latest

WEB = ROOT / "web" / "public" / "data"


def key_numbers(r: dict) -> dict:
    gid = r["id"]
    if gid == "G-R1":
        return {k: {"years_found": c["years_found"], "median_abs_days": c["median_abs_days"], "rho": c["rho"]}
                for k, c in r["clauses"].items()}
    if gid == "G-R2":
        return {k: {"rho": v["rho"], "p": v["p"], "n": v["n_seasons"], "unit_share": v["units"]["share"]}
                for k, v in r["regions"].items()}
    if gid == "G-R3":
        return {k: {"country": v["country_outcome"], "bmkg": v["bmkg_outcome"],
                    "median_diff_days": v["median_diff_days_country_minus_bmkg"], "rank_corr": v["rank_corr_rules"]}
                for k, v in r["regions"].items()}
    if gid == "G-R4":
        return {"informative": r["n_informative"], "median_rho": r["median_rho"], "share_positive": r["share_positive"]}
    if gid == "G-R5":
        return {"median_rho": r["median_rho"], "positive": r["n_positive"], "provinces": r["n_provinces"]}
    if gid == "G-R6":
        return {"testable": r["n_testable"], "seasons": {s["season"] + " " + s["area"]: s["gap_days_onset_minus_date50"]
                                                         for s in r["seasons"]}}
    if gid in ("G-R7", "G-R9"):
        keys = ("r", "n_months") if gid == "G-R7" else ("matched_share", "median_abs_days", "events_primary")
        return {k: {kk: c.get(kk) for kk in keys} for k, c in r["clauses"].items()}
    if gid == "G-R8":
        return {"model": r["model_mean_crops"], "official": r["official_intensity"], "gap": r["gap"],
                "cells": r["cells_scored"]}
    if gid == "G-R10":
        return {"calls": r["calls"], "scorable": r["scorable"], "share_within": r["share_within"]}
    return {}


def clauses(r: dict) -> list:
    src = r.get("clauses") or r.get("regions") or {}
    out = []
    for k, c in src.items():
        o = c.get("outcome") or c.get("bmkg_outcome")
        out.append({"key": k, "outcome": o})
    return out


def sensitivities(r: dict) -> list:
    out = []
    for k, s in (r.get("sensitivities") or {}).items():
        out.append({"key": k, "what": s.get("what"), "outcome_if_it_decided": s.get("outcome_if_it_decided"),
                    "decides": False})
    for k, c in (r.get("clauses") or {}).items():
        for kk, s in (c.get("sensitivities") or {}).items():
            out.append({"key": f"{k}:{kk}", "what": s.get("what"), "r": s.get("r"), "decides": False})
        if "lag_scan" in c:
            out.append({"key": f"{k}:lag_scan", "what": "the lag that maximises r (60-150 days)",
                        "best": c["lag_scan"]["best"], "decides": False})
    return out


def main() -> None:
    fz = latest()
    if fz is None:
        raise SystemExit("no freeze record: run `make freeze` before publishing any result")
    now, _ = fingerprint()
    if now != fz["digest"]:
        raise SystemExit(f"code or inputs changed since the last freeze ({fz['digest'][:16]} -> {now[:16]}); "
                         "re-freeze deliberately and re-run the checks")
    out = []
    for g in GATES:
        f = DATA / f"check_{g['id']}.json"
        rec = {"id": g["id"], "name": g["name"], "rule": g["rule"], "threshold": g["threshold"],
               "status": "pending", "outcome": "pending"}
        if f.exists():
            r = json.loads(f.read_text())
            if r.get("freeze_digest") != fz["digest"]:
                raise SystemExit(f"{g['id']}: computed under freeze {str(r.get('freeze_digest'))[:16]}, not the latest "
                                 f"{fz['digest'][:16]}; re-run the check")
            if r.get("status") != OUTCOME_STATUS.get(r.get("outcome")):
                raise SystemExit(f"{g['id']}: status {r.get('status')!r} does not follow from {r.get('outcome')!r}")
            rec.update({"status": r["status"], "outcome": r["outcome"], "numbers": key_numbers(r),
                        "clauses": clauses(r), "sensitivities": sensitivities(r), "registered": r["registered"],
                        "computed": r["computed"], "first_run": r["first_run"], "freeze_digest": r["freeze_digest"],
                        "runs": len(r["run_history"]), "decisions": [d["id"] for d in r["decisions"]]})
        out.append(rec)
    stats = {"case": "rice-asean", "slug": "riceasean", "registered": "2ca6679",
             "freeze": {"digest": fz["digest"], "frozen": fz["frozen"], "note": fz.get("note"),
                        "freezes": len(json.loads((DATA / "freeze.json").read_text()))},
             "outcome_status": OUTCOME_STATUS, "gates": out}
    (DATA / "stats.json").write_text(json.dumps(stats, indent=1, ensure_ascii=False))
    WEB.mkdir(parents=True, exist_ok=True)
    (WEB / "stats.json").write_text(json.dumps(stats, indent=1, ensure_ascii=False))
    for r in out:
        print(f"  {r['id']:6s} {r['status']:9s} {r['outcome']:13s} {r['name']}")


if __name__ == "__main__":
    main()
