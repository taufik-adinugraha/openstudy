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

Two things the page says about 2026 against 2015 are read from the records here, so that neither is typed (6 November 2026):
- PR-2's `metric`: the dryness mark, the days of the year it counts and the two years it compares, parsed from the record's
  own statement of its metric (PR2_METRIC below);
- PR-1's `dry_seasons`: for each season in which the squares that hold peat were past that mark often enough to give a
  rate (DRY_SEASON_MIN), the fire detections for each such square-day, on the squares that hold peat and on those that do
  not, and each as a share of the base year's. These are PR-1's yearly counts divided out, over whole years: counts from
  the record, not a check, and not PR-1's result (which stays inconclusive).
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
    # "For DC >= 400 in 2019, 2023 and 2026 pooled": the dryness mark, on the Drought Code
    "PR-1": r"For DC >= (?P<dc>\d+) ",
    # "Ratio <= 0.70, upper 95% bound < 0.90"
    "PR-2": r"Ratio <= (?P<ratio>[\d.]+), upper 95% bound < (?P<upper>[\d.]+)",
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


# PR-2's metric as its record states it: "detections per peat cell-day with DC >= 400 (the cell-day's own DC), 1 Aug-16 Oct,
# 2026 against 2015". The dryness mark, the first and last day counted each year, and the two years compared.
PR2_METRIC = (r"with DC >= (?P<dc>\d+) \(the cell-day's own DC\), (?P<d1>\d{1,2}) (?P<m1>[A-Z][a-z]{2})-(?P<d2>\d{1,2}) "
              r"(?P<m2>[A-Z][a-z]{2}), (?P<year>\d{4}) against (?P<base>\d{4})")
MONTH = {m: i + 1 for i, m in enumerate("Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split())}
# The seasons the page sets beside one another when it says how much fire there was for each dry square-day: every year in
# which the squares that hold peat were past the dryness mark on at least this many square-days. Over 2012-2026 that is six
# seasons; every other year has from none to a few hundred such square-days, too few to give a rate.
DRY_SEASON_MIN = 1000


def pr2_metric(notes) -> dict | None:
    """The numbers PR2_METRIC reads from PR-2's notes, or None when no note reads as the pattern expects."""
    for n in notes or []:
        m = re.search(PR2_METRIC, n) if isinstance(n, str) else None
        if m and m["m1"] in MONTH and m["m2"] in MONTH:
            return {"dc": int(m["dc"]), "year": int(m["year"]), "base": int(m["base"]),
                    "window": {"from": f"{MONTH[m['m1']]:02d}-{int(m['d1']):02d}", "to": f"{MONTH[m['m2']]:02d}-{int(m['d2']):02d}"}}
    return None


def dry_seasons(pr1: dict, base: int) -> dict | None:
    """PR-1's yearly counts as the page says them: for each season with at least DRY_SEASON_MIN dry square-days on the
    squares that hold peat, the detections for each dry square-day there and on the squares without peat, and each as a
    share of the base year's. Whole calendar years (the record's last year runs to its last day). The squares counted are
    the record's: those with at least one detection in the model's training years. None if the base year is not among them."""
    def by_year(split: dict) -> dict:
        return {r["year"]: r for r in (split or {}).get("per_year") or []
                if number(r.get("dc400_cell_days")) and number(r.get("observed")) and r["dc400_cell_days"] > 0}

    peat, non = pr1.get("peat") or {}, pr1.get("non_peat_contrast") or {}
    p, n = by_year(peat), by_year(non)
    years = sorted(y for y, r in p.items() if r["dc400_cell_days"] >= DRY_SEASON_MIN)
    if base not in years or base not in n:
        return None

    def rows(split: dict) -> list[dict]:
        rate = {y: split[y]["observed"] / split[y]["dc400_cell_days"] for y in years if y in split}
        return [{"year": y, "cell_days": int(split[y]["dc400_cell_days"]), "detections": int(split[y]["observed"]),
                 "rate": rate[y], "share_of_base": rate[y] / rate[base]} for y in years if y in split]

    return {"base": base, "min_cell_days": DRY_SEASON_MIN,
            "peat": {"cells": peat.get("cells"), "cells_counted": peat.get("cells_with_training_detections"), "seasons": rows(p)},
            "non_peat": {"cells": non.get("cells"), "cells_counted": non.get("cells_with_training_detections"), "seasons": rows(n)}}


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
        if cid == "PR-2":
            shown[cid]["metric"] = pr2_metric(r.get("notes"))
            if shown[cid]["metric"] is None:
                problems.append("PR-2: its notes no longer state the metric as PR2_METRIC expects")
        problems += problems_with(cid, shown[cid])
    if "PR-1" in shown and (shown.get("PR-2") or {}).get("metric"):
        metric = shown["PR-2"]["metric"]
        if (shown["PR-1"].get("mark") or {}).get("dc") != metric["dc"]:
            problems.append(f"PR-1 and PR-2 no longer name the same dryness mark: {shown['PR-1'].get('mark')} and {metric['dc']}")
        shown["PR-1"]["dry_seasons"] = dry_seasons(shown["PR-1"], metric["base"])
        if shown["PR-1"]["dry_seasons"] is None:
            problems.append(f"PR-1: its yearly counts give no rate for {metric['base']}, the year PR-2 compares with")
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
