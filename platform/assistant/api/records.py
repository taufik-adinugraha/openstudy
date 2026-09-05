#!/usr/bin/env python3
"""The case records, readable — with where each number came from and when.

WHY THIS EXISTS. The assistant's whole evidence base is prose: twenty rendered documents
in articles.json. The cases hold 109 JSON records, and roughly half of them never reach a
page at all. So the assistant could not see them, and on 2026-09-05 a reader asked whether
any of the ten cases uses a deep learning model and was told "none of them" — confidently,
with a correct-sounding account of what each case uses instead. Rice-security had run a
1-D CNN three days earlier and recorded it in dl_results.json: recall 0.884 against the
published detector's 0.512. The answer was faithful to the pages and wrong about the work.

No model is involved here. This is a deterministic reader over files that already exist,
which is the point: the router is deterministic and never fails, the model is where the
mistakes come from, and a fact that lives in a file should be fetched rather than recalled.

EVERY VALUE COMES BACK WITH ITS PROVENANCE, which is the condition the site's own rules
impose. The doctrine on the pages is that a number is POINTED AT and never repeated,
because a page is a snapshot and a repeated number drifts away from the record behind it.
A tool that hands a model bare numbers would break that quietly. So a value never travels
alone: it carries the file it came from and the date that file declares for itself, and a
record with no self-declared date says so rather than borrowing the filesystem's mtime,
which records when it was copied and not when it was computed.

    python3 records.py rice                list the case's records
    python3 records.py rice dl_results     read one, with provenance
    python3 records.py --methods           what every case actually runs
"""

from __future__ import annotations

import json
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve()
ROOT = HERE.parents[3]
CASES = ROOT / "cases"

# The only two places a record may be read from. Anything else — .env, knowledge.db, the
# pipeline source, the git history — is out of reach by construction rather than by rule.
AREAS = ("data", "web/src/data")

# Records whose own field says when they were computed. Exact names, not substrings: a
# first pass matched "ran" inside "transit_contribution" and reported a transit weighting
# as a run date.
VINTAGE_FIELDS = ("generated", "generated_utc", "vintage", "ran", "registered",
                  "stats_generated", "review_generated", "as_of")

# Inline reading stops here. sar_index.json is 2.7 MB and plain.json can be 800 kB; a tool
# that returns those has not answered a question, it has moved the problem into a prompt.
INLINE_MAX = 24_000


def case_dir(case: str) -> pathlib.Path | None:
    """Slug to directory. They differ — jakarta -> jakarta-sinking, rice -> rice-security."""
    case = (case or "").strip().strip("/@").lower()
    if not case:
        return None
    for d in sorted(CASES.glob("*")):
        if not d.is_dir():
            continue
        n = d.name.lower()
        if n == case or n.startswith(case + "-") or case in n.split("-"):
            return d
    return None


def _vintage(doc) -> str | None:
    if isinstance(doc, dict):
        for f in VINTAGE_FIELDS:
            v = doc.get(f)
            if isinstance(v, str) and v.strip():
                return v.strip()
            if isinstance(v, dict) and v:
                return "; ".join(f"{k} {x}" for k, x in list(v.items())[:3])
    return None


def records(case: str) -> list[dict]:
    """Every readable record for a case: name, where, size, its own date, its top keys."""
    d = case_dir(case)
    if not d:
        return []
    out = []
    for area in AREAS:
        for p in sorted((d / area).glob("*.json")) if (d / area).is_dir() else []:
            size = p.stat().st_size
            doc, keys, vintage = None, [], None
            if size <= INLINE_MAX * 8:
                try:
                    doc = json.loads(p.read_text())
                    keys = sorted(doc)[:12] if isinstance(doc, dict) else []
                    vintage = _vintage(doc)
                except Exception:
                    pass
            out.append({"name": p.stem, "area": area, "bytes": size,
                        "vintage": vintage, "keys": keys,
                        "path": str(p.relative_to(ROOT))})
    return out


def read(case: str, name: str) -> dict:
    """One record, with provenance. Large ones come back as shape, not content."""
    d = case_dir(case)
    if not d:
        return {"error": f"no case matching {case!r}"}
    for area in AREAS:
        p = d / area / f"{name}.json"
        if p.is_file():
            size = p.stat().st_size
            try:
                doc = json.loads(p.read_text())
            except Exception as e:
                return {"error": f"{p.name} is not readable JSON: {e}"}
            v = _vintage(doc)
            cite = f"{p.relative_to(ROOT)}" + (f" ({v})" if v else " (no date in the record)")
            if size > INLINE_MAX:
                shape = (sorted(doc)[:20] if isinstance(doc, dict)
                         else f"list of {len(doc)}" if isinstance(doc, list) else type(doc).__name__)
                return {"case": d.name, "record": name, "citation": cite, "vintage": v,
                        "bytes": size, "truncated": True, "keys": shape,
                        "note": "too large to return whole; ask for a key"}
            return {"case": d.name, "record": name, "citation": cite, "vintage": v,
                    "bytes": size, "truncated": False, "value": doc}
    return {"error": f"{case} has no record named {name!r}",
            "available": [r["name"] for r in records(case)]}


# ── what a case actually runs ────────────────────────────────────────────────────────
#
# The question that exposed the gap. It is answered from the records rather than from the
# prose, because the prose describes what a case PUBLISHES and the records show what it
# HAS — and on 2026-09-05 those were different things for two of the ten cases.
LEARNED = {
    "dl_results": "deep learning — a trained neural network, results recorded",
    "dl_gates": "deep learning — pre-registered, may or may not have run",
    "dl_control": "deep learning — control/ablation record",
}


def methods(case: str) -> dict:
    """Which learned models a case has on disk, and whether they have actually run."""
    d = case_dir(case)
    if not d:
        return {"error": f"no case matching {case!r}"}
    found = {}
    for r in records(case):
        if r["name"] in LEARNED:
            doc = read(case, r["name"])
            val = doc.get("value") or {}
            # A PROBE IS NOT A RUN, AND ONLY THE STATUS KNOWS. A timing probe fits a
            # couple of folds and writes the same files a real run writes, including a
            # "ran" timestamp — so classifying on "ran" alone reported fire-haze as run
            # and recorded, publicly, while it was still training. The server was carrying
            # probe artefacts from 2026-09-02 for exactly this reason.
            st = str(val.get("status") or "record present")
            probe = "probe" in st.lower()
            found[r["name"]] = {
                "what": LEARNED[r["name"]],
                "status": st,
                "probe": probe,
                "ran": None if probe else val.get("ran"),
                "device": val.get("device"),
                "params": val.get("params"),
                "citation": doc.get("citation"),
            }
    return {"case": d.name, "deep_learning": bool(found), "records": found}


# ── learned models that are not deep learning ────────────────────────────────────────
#
# The records name a deep-learning run because run.py writes one. Nothing writes a record
# saying "this case fits a LightGBM", so that has to come from the pipeline source — which
# is evidence of a different kind and is labelled as such. It is what makes the difference
# between "the rest use other methods" (true, vague) and "four of ten fit a learned model
# and six fit none" (true, checkable).
TRAINERS = {
    "lightgbm": "LightGBM", "xgboost": "XGBoost",
    "GradientBoosting": "gradient boosting", "RandomForest": "random forest",
    "LogisticRegression": "logistic regression", "Ridge": "ridge regression",
    "KMeans": "k-means", "IsolationForest": "isolation forest",
}
# Fitting, but not a trained model with held-out folds — worth telling apart.
ESTIMATORS = {"lstsq": "least squares", "OLS": "OLS", "polyfit": "least squares",
              "curve_fit": "curve fitting", "linregress": "linear regression"}


def learned_methods(case: str) -> dict:
    """What a case fits, read from its pipeline source. Source evidence, not a record."""
    d = case_dir(case)
    if not d:
        return {"error": f"no case matching {case!r}"}
    trained, fitted = set(), set()
    for f in sorted((d / "pipeline").rglob("*.py")) if (d / "pipeline").is_dir() else []:
        try:
            txt = f.read_text(errors="ignore")
        except OSError:
            continue
        for k, label in TRAINERS.items():
            if k in txt:
                trained.add(label)
        for k, label in ESTIMATORS.items():
            if k in txt:
                fitted.add(label)
    return {"case": d.name, "trained": sorted(trained), "fitted": sorted(fitted),
            "evidence": "pipeline source, not a written record"}


def survey() -> list[dict]:
    """Every case, and whether it has a learned model. One call, no arguments."""
    out = []
    for d in sorted(CASES.glob("*")):
        if d.is_dir() and (d / "data").exists():
            m = methods(d.name)
            ran = [k for k, v in m.get("records", {}).items() if v.get("ran")]
            lm = learned_methods(d.name)
            out.append({"case": d.name, "deep_learning": m["deep_learning"],
                        "has_run": bool(ran),
                        "trained": lm.get("trained", []),
                        "fitted": lm.get("fitted", []),
                        "records": sorted(m.get("records", {}))})
    return out


def main() -> int:
    a = sys.argv[1:]
    if a and a[0] == "--methods":
        for row in survey():
            mark = "RUN " if row["has_run"] else ("prepared" if row["deep_learning"] else "—")
            print(f"  {row['case']:20} {mark:9} {', '.join(row['records']) or ''}")
        return 0
    if len(a) == 1:
        rs = records(a[0])
        if not rs:
            print(f"  no case matching {a[0]!r}")
            return 1
        print(f"  {len(rs)} records for {a[0]}")
        for r in rs:
            print(f"    {r['name']:22} {r['bytes']:>9,} B  {r['vintage'] or '(undated)'}")
        return 0
    if len(a) == 2:
        print(json.dumps(read(a[0], a[1]), indent=1)[:4000])
        return 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
