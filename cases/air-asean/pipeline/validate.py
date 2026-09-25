"""Collect every check into one record, in the list shape ops/gates reads.

checks.py writes data/check_<id>.json, each carrying the digest of the freeze it ran under. This joins
them to config.GATES (a gate with no result is "pending"), refuses any record whose digest is not the
latest freeze's or whose status does not follow from its outcome, and writes data/stats.json and
web/public/data/stats.json with a `gates` list: id, name, status, outcome, key numbers and clauses.
"""

from __future__ import annotations

import json

import config
import definitions as DF
from freeze import require_freeze

DATA = config.DATA_DIR
WEB = config.CASE_DIR / "web" / "public" / "data"


def key_numbers(r: dict) -> dict:
    """The few numbers a reader needs to see each outcome, beside the full record."""
    k = {"G-A1": ("cities_lower", "cities", "median_skill"),
         "G-A2": ("cities_m2_lower", "cities_m1_lower", "cities", "median_gain"),
         "G-A3": ("ratio", "heldout_median_skill", "thai_median_skill", "thai_units_scored"),
         "G-A4": ("cities_in_band", "cities", "pooled_coverage"),
         "G-A5": ("rho", "top_over_bottom"),
         "G-A6": ("median_drop", "cities_qualifying"),
         "G-A7": ("rows", "rmse_v1", "rmse_v2", "ratio"),
         "G-A8": ("cities_qualifying", "cities_m2_better", "pooled_gain"),
         "G-A9": ("share_lowered", "transfer_sensors", "lowered"),
         "G-A10": ("median_skill", "units_scored")}[r["id"]]
    out = {x: r.get(x) for x in k}
    if r["id"] == "G-A1":
        out["m1"] = r["m1_judged_by_this_rule"]
    if r["id"] == "G-A8" and "pooled_m2" in r:
        out["pooled_csi_m0"], out["pooled_csi_m2"] = r["pooled_m0"]["csi"], r["pooled_m2"]["csi"]
    return out


def clauses(r: dict) -> list[dict]:
    """The registered rule's parts, each with the value it was judged on."""
    t = r["threshold"]
    g = r["id"]
    if g == "G-A1":
        return [{"clause": f"RMSE lower than M0 in at least {t['agree_cities']} of {len(config.HOLDOUT_CITIES)} cities", "value": r.get("cities_lower")},
                {"clause": f"median skill >= {t['agree_median_skill']}", "value": r.get("median_skill")}]
    if g == "G-A2":
        return [{"clause": f"M2 lower than M1 in at least {t['agree_cities']} of {len(config.HOLDOUT_CITIES)}", "value": r.get("cities_m2_lower")},
                {"clause": f"median gain >= {t['agree_median_gain']}", "value": r.get("median_gain")},
                {"clause": f"disagrees if M1 lower in at least {t['disagree_cities']}", "value": r.get("cities_m1_lower")}]
    if g == "G-A4":
        return [{"clause": f"cities with coverage in {t['city_band']}: at least {t['agree_cities']}", "value": r.get("cities_in_band")},
                {"clause": f"pooled coverage in {t['pooled_band']}", "value": r.get("pooled_coverage")}]
    if g == "G-A5":
        return [{"clause": f"Spearman rho >= {t['agree_rank_rho']}", "value": r.get("rho")},
                {"clause": f"top bin / bottom bin >= {t['agree_top_over_bottom']}", "value": r.get("top_over_bottom")}]
    return []


def main() -> None:
    run = require_freeze()
    digest = run["digest"]
    out = []
    for g in config.GATES:
        f = DATA / f"check_{g['id']}.json"
        rec = {"id": g["id"], "name": g["name"], "rule": g["rule"], "threshold": g["threshold"], "status": "pending"}
        if f.exists():
            r = json.loads(f.read_text())
            if r.get("freeze_digest") != digest:
                raise SystemExit(f"{g['id']}: computed under freeze {str(r.get('freeze_digest'))[:16]}, not the latest "
                                 f"({digest[:16]}); re-run the checks under the latest freeze")
            if r.get("status") != config.OUTCOME_STATUS.get(r.get("outcome")):
                raise SystemExit(f"{g['id']}: status {r.get('status')!r} does not follow from outcome {r.get('outcome')!r}")
            rec.update({"status": r["status"], "outcome": r["outcome"], "numbers": key_numbers(r),
                        "clauses": clauses(r), "sensitivities": [{"key": s["key"], "what": s["what"]}
                                                                 for s in r.get("sensitivities") or []],
                        "not_testable_reason": r.get("not_testable_reason"), "decisions": r.get("decisions"),
                        "deviation": r.get("deviation"), "computed": r.get("computed"), "freeze_digest": digest,
                        "run_history": r.get("run_history")})
        out.append(rec)
    stats = {"case": "air-asean", "prereg_commit": DF.PREREG_COMMIT,
             "freeze": {"digest": digest, "frozen": run["frozen"], "freezes": run["freezes"]},
             "outcome_status": config.OUTCOME_STATUS,
             "counts": {s: sum(1 for x in out if x["status"] == s) for s in ("pass", "fail", "disclosed", "pending")},
             "gates": out}
    (DATA / "stats.json").write_text(json.dumps(stats, indent=1, default=float))
    WEB.mkdir(parents=True, exist_ok=True)
    (WEB / "stats.json").write_text(json.dumps(stats, indent=1, default=float))
    for r in out:
        print(f"  {r['id']:6s} {r['status']:9s} {r.get('outcome', ''):13s} {r['name']}")


if __name__ == "__main__":
    main()
