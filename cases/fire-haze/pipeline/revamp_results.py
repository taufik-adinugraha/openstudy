"""The page's results: every check of spec/revamp-2026-10.md that has run, from data/checks/<ID>.json, written as
web/src/data/results.json for lib/claims.js.

    python3 pipeline/revamp_results.py

A check that has not run stays off the page, which then lists it as still to come. The checks' notes and inputs stay in
data/checks too: they are written for us, not for readers. Each sentence in lib/claims.js prints certain numbers; a result
without one stops here, rather than putting a blank or a zero on the page.
"""
import json
import math
import sys
from datetime import datetime, timezone
from pathlib import Path

CASE = Path(__file__).resolve().parents[1]
CHECKS = CASE / "data" / "checks"
MEASURED = CASE / "data" / "measurements"      # TN-1..TN-3: measurements, not pass/fail
OUT = CASE / "web" / "src" / "data" / "results.json"

IDS = (["C-1", "AN-1", "AN-2", "AN-3", "AN-4a", "AN-4b", "PR-1", "PR-2", "PR-3", "PR-4", "PR-5",
        "PP-1", "PP-2", "PP-3", "PP-4a", "PP-4b", "RE-G1", "RE-G2", "RE-G3"] + [f"RE-P{i}" for i in range(1, 10)])
MEASURES = ["TN-1", "TN-1p", "TN-2", "TN-3"]
SHOWN = ("pass", "fail", "inconclusive")
# the numbers each sentence in lib/claims.js prints, by status ("*": any status that is shown)
NEEDS = {
    "PR-1": {"pass": ["value"], "fail": ["value"]},
    "PR-2": {"*": ["value"]},
    "PR-3": {"pass": ["v2019"]},
    "PR-5": {"pass": ["value"]},
    "AN-2": {"pass": ["caught", "bad", "false_alarms"]},
    "PP-2": {"pass": ["share_first", "median_lead_h"]},
    "PP-3": {"pass": ["value"]},
    "PP-4a": {"*": ["value"]},
    "RE-P1": {"pass": ["peat", "mineral"]},
    "RE-P4": {"pass": ["value"]},
    "RE-P5": {"pass": ["value"]},
    "RE-P9": {"pass": ["ratio_once"]},
}
PRIVATE = {"id", "notes", "inputs", "pass_mark", "computed_utc", "ci"}
# AN-3's signals as a reader is told them. claims.js names a signal only if it passed ("<name> rose about N days before a
# province's fires took off"); a signal missing here has no plain name, so the check stops results.json being written.
SIGNAL_NAMES = {
    "DC >= 350 for 5 days": "the dryness of the ground",
    "30-day rain < 120 mm": "the shortfall of rain",
    "risk model 7-day mean > its P90 (LOSO)": "the next-day fire-risk forecast",
}


def number(v) -> bool:
    return isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v)


def public(r: dict) -> dict:
    out = {k: v for k, v in r.items() if k not in PRIVATE}
    ci = r.get("ci")
    if isinstance(ci, list) and len(ci) == 2:
        out["lo"], out["hi"] = ci
    return out


def derive(cid: str, out: dict) -> dict:
    """The names lib/claims.js reads, from the fuller names the checks write."""
    if cid == "RE-P1" and number(out.get("share_back_to_forest_peat_pct")):
        out.setdefault("peat", out["share_back_to_forest_peat_pct"] / 100)
        out.setdefault("mineral", out["share_back_to_forest_mineral_pct"] / 100)
    if cid == "PR-2" and isinstance(out.get("value"), dict):       # the pass mark's ratio: all peat cells pooled
        out["value"] = out["value"].get("ratio_2026_over_2015_all_peat")
    if cid == "AN-3" and isinstance(out.get("value"), dict):       # one entry per signal, each scored on its own
        out["signals"] = [{"name": SIGNAL_NAMES.get(k), "status": v.get("status"), "median_lead_days": v.get("median_lead_days")}
                          for k, v in out["value"].items()]
    return out


def problems_with(cid: str, r: dict) -> list[str]:
    need = NEEDS.get(cid, {})
    out = [f"{cid} ({r['status']}): '{k}' is not a number" for k in need.get("*", []) + need.get(r["status"], []) if not number(r.get(k))]
    if cid == "AN-3":   # each signal is named on the page with its median lead
        sig = r.get("signals")
        if not isinstance(sig, list) or not sig:
            out.append("AN-3: 'signals' is not a list of signals")
        else:
            out += [f"AN-3: signal {i} lacks a plain name, a status or its median lead" for i, s in enumerate(sig)
                    if not (isinstance(s.get("name"), str) and s.get("status") in SHOWN and (s["status"] != "pass" or number(s.get("median_lead_days"))))]
    return out


def main() -> None:
    shown, held, waiting, problems = {}, [], [], []
    for cid in IDS:
        p = CHECKS / f"{cid}.json"
        if not p.exists():
            waiting.append(cid)
            continue
        r = json.loads(p.read_text())
        if r.get("status") not in SHOWN:
            held.append(f"{cid} ({r.get('status')})")
            continue
        shown[cid] = derive(cid, public(r))
        problems += problems_with(cid, shown[cid])
    measures = {}
    for m in MEASURES:
        p = next((d / f"{m}.json" for d in (MEASURED, CHECKS) if (d / f"{m}.json").exists()), None)
        r = json.loads(p.read_text()) if p else None
        if r and r.get("status") != "not_run":
            measures[m] = public(r)
        elif r:
            held.append(f"{m} (not_run)")
    if problems:
        sys.exit("results.json not written:\n  " + "\n  ".join(problems))
    OUT.write_text(json.dumps({"generated_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
                               "checks": shown, "measurements": measures}, indent=1, ensure_ascii=False))
    tally = {s: sum(r["status"] == s for r in shown.values()) for s in SHOWN}
    print(f"results.json: {len(shown)} checks shown ({', '.join(f'{n} {s}' for s, n in tally.items())}); "
          f"{len(measures)} measurements; held back: {', '.join(held) or 'none'}; not yet run: {', '.join(waiting) or 'none'}")


if __name__ == "__main__":
    main()
