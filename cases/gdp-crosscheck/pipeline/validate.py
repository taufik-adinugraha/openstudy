"""Collect every check into one record, in the list shape ops/gates reads.

checks.py writes data/check_<id>.json, each carrying the digest of the freeze it ran under. This joins
them to config.GATES (a gate with no result is "pending"), refuses any record whose digest is not the
latest freeze's, and writes data/stats.json and
web/public/data/stats.json. A result computed from code or inputs that differ from the freeze is
refused rather than published: re-freeze deliberately first, as a new dated record, so the change
is visible in data/freeze.json.
"""

from __future__ import annotations

import json

from config import DATA, GATES, OUTCOME_STATUS, ROOT
from freeze import fingerprint

WEB = ROOT / "web" / "public" / "data"


def key_numbers(r: dict) -> dict:
    """The few numbers a reader needs to see each verdict, beside the full record."""
    if "fit" in r:
        return {"a": r["fit"]["a"], "b": r["fit"]["b"], "r2_train": r["fit"]["r2"], "n_train": r["fit"]["n_train"],
                "m": r["test"]["m"], "p": r["test"]["p"], "n_test": r["test"]["n"], "margin_pp": r["margin_pp"]}
    if "clauses" in r:
        return {k: {"outcome": c["outcome"], "a": c["fit"]["a"], "b": c["fit"]["b"], "m": c["test"]["m"],
                    "p": c["test"]["p"], "n_test": c["test"]["n"], "n_train": c["fit"]["n_train"],
                    "margin_pp": c["margin_pp"]} for k, c in r["clauses"].items()}
    if "median_rho_test" in r:
        return {"median_rho_test": r["median_rho_test"], "median_rho_train": r["median_rho_train"],
                "test_years": r["test_years"]}
    if "share_in_band" in r:
        return {"share_in_band": r["share_in_band"], "n_in_band": r["n_in_band"], "n_provinces": r["n_provinces"]}
    if "years_outside" in r:
        return {"n_outside": r["n_outside"], "years_outside": r["years_outside"], "band": r["band"],
                "reading": "all reporters (as registered)"}
    if "pairs" in r:
        return {k: {"relative_to_base": p["relative_to_base"], "fell_below_floor": p["fell_below_floor"]}
                for k, p in r["pairs"].items()}
    return {}


def main() -> None:
    freezes = json.loads((DATA / "freeze.json").read_text()) if (DATA / "freeze.json").exists() else []
    if not freezes:
        raise SystemExit("no freeze record: run `make freeze` before publishing any verdict")
    digest = freezes[-1]["digest"]
    now, _ = fingerprint()
    if now != digest:
        raise SystemExit(f"code or inputs changed since the last freeze ({digest[:16]} -> {now[:16]}); "
                         "re-freeze deliberately (a new dated record) and re-run the checks")
    out = []
    for g in GATES:
        f = DATA / f"check_{g['id']}.json"
        rec = {"id": g["id"], "name": g["name"], "rule": g["rule"], "threshold": g["threshold"], "status": "pending"}
        if f.exists():
            r = json.loads(f.read_text())
            if r.get("freeze_digest") != digest:
                raise SystemExit(f"{g['id']}: computed under freeze {str(r.get('freeze_digest'))[:16]}, not the latest "
                                 f"({digest[:16]}); re-run the checks under the latest freeze")
            if r.get("status") != OUTCOME_STATUS.get(r.get("outcome")):
                raise SystemExit(f"{g['id']}: status {r.get('status')!r} does not follow from outcome {r.get('outcome')!r}")
            rec.update({"status": r["status"], "outcome": r["outcome"], "numbers": key_numbers(r),
                        "sensitivities": [{k: x[k] for k in ("key", "what", "outcome_if_it_decided")}
                                          for x in r.get("sensitivity_list") or []],
                        "deviation": r.get("deviation"), "computed": r.get("computed"), "freeze_digest": digest,
                        "run_history": r.get("run_history"), "revisions": r.get("revisions")})
        out.append(rec)
    stats = {"case": "gdp-crosscheck", "freeze": {"digest": digest, "frozen": freezes[-1]["frozen"],
                                                   "freezes": len(freezes)},
             "outcome_status": OUTCOME_STATUS, "counts": {o: sum(1 for x in out if x.get("outcome") == o)
                                                           for o in OUTCOME_STATUS}, "gates": out}
    (DATA / "stats.json").write_text(json.dumps(stats, indent=1, default=float))
    WEB.mkdir(parents=True, exist_ok=True)
    (WEB / "stats.json").write_text(json.dumps(stats, indent=1, default=float))
    for r in out:
        print(f"  {r['id']:6s} {r['status']:9s} {r.get('outcome', ''):12s} {r['name']}")


if __name__ == "__main__":
    main()
