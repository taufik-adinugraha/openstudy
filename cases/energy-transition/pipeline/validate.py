"""Collect every check into one record, in the list shape ops/gates reads.

checks.py writes data/check_<id>.json, each carrying the digest of the freeze it ran under. This joins
them to config.GATES (a gate with no result is "pending"), refuses any record whose digest is not the
latest freeze's or whose status does not follow from its outcome, and writes data/stats.json and
web/public/data/stats.json.
"""

from __future__ import annotations

import json

from config import CASE, DATA, GATES, OUTCOME_STATUS, ROOT
from freeze import fingerprint

WEB = ROOT / "web" / "public" / "data"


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
            rec.update({"status": r["status"], "outcome": r["outcome"], "numbers": r.get("numbers", {}),
                        "rules_out": r.get("rules_out"), "computed": r.get("computed"), "freeze_digest": digest,
                        "run_history": r.get("run_history")})
        out.append(rec)
    stats = {"case": CASE, "freeze": {"digest": digest, "frozen": freezes[-1]["frozen"], "freezes": len(freezes)},
             "outcome_status": OUTCOME_STATUS,
             "counts": {s: sum(1 for x in out if x.get("status") == s) for s in ("pass", "fail", "disclosed", "pending")},
             "gates": out}
    text = json.dumps(stats, indent=1, allow_nan=False, default=float)
    (DATA / "stats.json").write_text(text)
    WEB.mkdir(parents=True, exist_ok=True)
    (WEB / "stats.json").write_text(text)
    for r in out:
        print(f"  {r['id']:6s} {r['status']:9s} {r.get('outcome', ''):13s} {r['name']}")


if __name__ == "__main__":
    main()
