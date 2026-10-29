"""The page's results: every check of spec/revamp-2026-10.md that has run, from data/checks/<ID>.json, written as
web/src/data/results.json for lib/claims.js.

    python3 pipeline/revamp_results.py

A check that has not run stays off the page, which then lists it as still to come. The checks' notes and inputs stay in
data/checks too: they are written for us, not for readers. Each sentence in lib/claims.js prints certain numbers; a result
without one stops here, rather than putting a blank or a zero on the page.

Every check's pass mark, as its record states it, and the day it was computed go into `pass_marks` and `computed` beside
the results (for the technical article, which prints each check with its pass mark), for every check with a record,
whether or not it ran: a pass mark is a rule fixed before the result, never a result.

A sentence that names a pass mark ("not within a kilometre", "at least a week better", "at least two weeks longer") reads
it as a number from the check's `mark`, parsed here from the record's own pass mark (MARKS below), so that no mark is typed
in lib/claims.js. A pass mark that no longer reads as its pattern expects stops results.json being written.
"""
import json
import re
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
# The numbers in a pass mark that a sentence of lib/claims.js names or tests against, read from the record's pass mark
# (added 29 October 2026, with the plainer sentences the owner approved that day). A share in percent becomes a fraction.
MARKS = {
    # the rank correlation's mark, and "the 3 worst seasons all in the predictor's top 5"
    "AN-1": r"rho >= (?P<rho>[\d.]+).*? the (?P<worst>\d+) worst seasons all in the predictor's top (?P<top>\d+)",
    # "onset dated at least 7 days better than a calendar-only guess"
    "AN-3": r"dated at least (?P<dating_days>\d+) days better than a calendar-only guess",
    # "E(1 km) >= 1.5": the distance band and the enrichment it asks for
    "PP-3": r"E\((?P<km>[\d.]+) km\) >= (?P<E>[\d.]+)",
    # "median <= 1.0 km and at least 75% within 2 km"
    "PP-4b": r"median <= (?P<median_km>[\d.]+) km and at least (?P<share_pct>\d+)% within (?P<within_km>[\d.]+) km",
    # "Lag at least 14 days longer than in 2015 in at least 2 of the 3 later drought seasons"
    "PR-4": r"at least (?P<lag_days>\d+) days longer than in (?P<base>\d{4}) in at least (?P<seasons>\d+) of the (?P<of_seasons>\d+) later",
}


def mark_numbers(cid: str, text) -> dict | None:
    """The numbers MARKS reads from a check's pass mark, or None when the mark does not read as the pattern expects."""
    m = re.search(MARKS[cid], text or "")
    if not m:
        return None
    out = {}
    for k, v in m.groupdict().items():
        n = float(v) if "." in v else int(v)
        if k.endswith("_pct"):
            k, n = k[:-4], n / 100
        out[k] = n
    return out


def expectations(notes) -> list[str]:
    """A measurement's expectations, written down before it was computed (spec, 'Measurements'), as its record's notes
    quote them: "Expected beforehand: 'permits hold under half of burned area'. ..." -> "permits hold under half of
    burned area". The rest of the notes stays in data/measurements."""
    out = []
    for n in notes or []:
        if not (isinstance(n, str) and n.startswith("Expected beforehand:")):
            continue
        m = re.match(r"Expected beforehand: '([^']+)'", n)
        out.append(m.group(1) if m else n[len("Expected beforehand:"):].split(" Measured:")[0].strip().rstrip("."))
    return out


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


SPEC = CASE / "spec" / "revamp-2026-10.md"


def spec_marks() -> dict:
    """Pass marks as the spec's checks table writes them (| Id | What | Pass mark |), for a check with no record yet."""
    out = {}
    for line in SPEC.read_text().splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) == 3 and cells[0] in IDS:
            out[cells[0]] = cells[2].replace("**", "")
    return out


def main() -> None:
    shown, held, waiting, problems = {}, [], [], []
    marks, computed, unrun = {}, {}, []
    from_spec = spec_marks()
    for cid in IDS:
        p = CHECKS / f"{cid}.json"
        if not p.exists():
            waiting.append(cid)
            if cid in from_spec:
                marks[cid] = from_spec[cid]
            continue
        r = json.loads(p.read_text())
        if isinstance(r.get("pass_mark"), str):
            marks[cid] = r["pass_mark"]
        if isinstance(r.get("computed_utc"), str):
            computed[cid] = r["computed_utc"][:10]
        if r.get("status") == "not_run":
            unrun.append(cid)
        if r.get("status") not in SHOWN:
            held.append(f"{cid} ({r.get('status')})")
            continue
        shown[cid] = derive(cid, public(r))
        if cid in MARKS:
            shown[cid]["mark"] = mark_numbers(cid, r.get("pass_mark"))
            if shown[cid]["mark"] is None:
                problems.append(f"{cid}: its pass mark no longer reads as MARKS expects: {r.get('pass_mark')!r}")
        problems += problems_with(cid, shown[cid])
    measures = {}
    for m in MEASURES:
        p = next((d / f"{m}.json" for d in (MEASURED, CHECKS) if (d / f"{m}.json").exists()), None)
        r = json.loads(p.read_text()) if p else None
        if r and r.get("status") != "not_run":
            measures[m] = public(r)
            if expectations(r.get("notes")):
                measures[m]["expected"] = expectations(r.get("notes"))
        elif r:
            held.append(f"{m} (not_run)")
    if problems:
        sys.exit("results.json not written:\n  " + "\n  ".join(problems))
    OUT.write_text(json.dumps({"generated_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
                               "checks": shown, "measurements": measures, "pass_marks": marks, "computed": computed,
                               "not_run": unrun, "waiting": waiting}, indent=1, ensure_ascii=False))
    tally = {s: sum(r["status"] == s for r in shown.values()) for s in SHOWN}
    print(f"results.json: {len(shown)} checks shown ({', '.join(f'{n} {s}' for s, n in tally.items())}); "
          f"{len(measures)} measurements; held back: {', '.join(held) or 'none'}; not yet run: {', '.join(waiting) or 'none'}")


if __name__ == "__main__":
    main()
