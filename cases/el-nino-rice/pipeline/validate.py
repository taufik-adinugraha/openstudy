"""Collect every check into one record, in the list shape ops/gates reads.

Each check script writes data/check_<id>.json. This joins them to config.GATES (a gate with no
result is "pending"), stamps each with the latest freeze digest, and writes data/stats.json and
web/public/data/stats.json. A check whose result was computed from code or inputs that differ
from the freeze is refused rather than published: re-freeze deliberately first, as a new dated
record, so the change is visible.
"""

from __future__ import annotations

import json

from config import DATA, GATES, REPORTING_RULES, ROOT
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
        rec = {"id": g["id"], "name": g["name"], "kind": g["kind"], "rule": g["rule"], "status": "pending"}
        if g.get("added"):
            rec["added"] = g["added"]
        if f.exists():
            r = json.loads(f.read_text())
            rec.update({k: r[k] for k in ("status", "outcome", "decision", "run_history") if k in r})
            # G-K1 keeps its clauses under "primary" (a sensitivity sits beside it); read them there
            # too, so the joined record is never left with an empty clause list (fixed 2026-09-26).
            rec["clauses"] = r.get("clauses") or (r.get("primary") or {}).get("clauses")
            rec["freeze_digest"] = digest
        out.append(rec)
    stats = {"case": "el-nino-rice", "freeze": {"digest": digest, "frozen": freezes[-1]["frozen"]},
             "gates": out, "reporting_rules": REPORTING_RULES}
    (DATA / "stats.json").write_text(json.dumps(stats, indent=1, default=float))
    WEB.mkdir(parents=True, exist_ok=True)
    (WEB / "stats.json").write_text(json.dumps(stats, indent=1, default=float))
    for r in out:
        print(f"  {r['id']:6s} {r['status']:9s} {r['name']}")


if __name__ == "__main__":
    main()
