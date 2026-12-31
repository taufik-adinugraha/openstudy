"""Freeze: fingerprint the analysis code and the inputs before any model is fitted on real rows.

Writes data/freeze.json, a dated history (a new freeze appends, never overwrites). fit.py and checks.py
refuse to run unless the code and inputs are exactly as the latest freeze recorded them, and write its
digest into every record; validate.py refuses to publish a record carrying any other digest. So anyone
can see whether the pass marks (config.py), the decisions (definitions.py), the code or the data changed
between the freeze and the result. A bug fix after a result means a new freeze and a run_history note.

The analysis code is listed by name. Page exporters (they read records and lay them out, judging
nothing) are listed separately and left out, and so is the hourly live-feed poller (cron changes its
output every hour and no check reads it). A pipeline file in neither list stops the fingerprint.
"""

from __future__ import annotations

import hashlib
import json
import sys
import time

import config

ROOT = config.CASE_DIR
DATA = config.DATA_DIR

ANALYSIS_CODE = (
    "config.py", "definitions.py", "util.py", "freeze.py", "validate.py", "table.py", "fit.py", "checks.py",
    "wording.py", "points.py",
    # phase A: the builders of the input table (unchanged since commit 50e4a96)
    "stations.py", "ground.py", "geoscf.py", "power.py", "fires.py", "static.py", "assemble.py", "coverage.py",
)
PAGE_EXPORTERS = ("export_web.py", "live_days.py", "hero.py", "tile.py")   # display only; judge nothing
NOT_ANALYSIS = ("poll_live.py",)
OTHER = ("Makefile", "pyproject.toml", "uv.lock")
INPUTS = ("station_days.parquet", "stations.parquet", "stations.json", "geoscf_days.parquet", "geoscf_meta.json",
          "power_days.parquet", "fire_days.parquet", "fire_meta.json", "firms_static_mask.parquet", "static.parquet",
          "static_meta.json", "coverage.json", "data_dictionary.json", "ground_audit.json",
          "points/points.json", "points/geoscf_days.parquet", "points/power_days.parquet",
          "points/fire_days.parquet", "points/static.parquet")


def sha256(path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def fingerprint() -> tuple[str, dict]:
    pipe = ROOT / "pipeline"
    present = {p.name for p in pipe.glob("*.py")}
    unlisted = sorted(present - set(ANALYSIS_CODE) - set(PAGE_EXPORTERS) - set(NOT_ANALYSIS))
    if unlisted:
        raise SystemExit(f"pipeline files in no list (ANALYSIS_CODE, PAGE_EXPORTERS, NOT_ANALYSIS): {unlisted}")
    code = {f"pipeline/{n}": sha256(pipe / n) for n in ANALYSIS_CODE + OTHER if (pipe / n).exists()}
    missing = [n for n in ANALYSIS_CODE if not (pipe / n).exists()]
    if missing:
        raise SystemExit(f"analysis files listed but absent: {missing}")
    inputs = {n: sha256(DATA / n) for n in INPUTS if (DATA / n).exists()}
    body = {"code": code, "inputs": inputs}
    return hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest(), body


def history() -> list:
    f = DATA / "freeze.json"
    return json.loads(f.read_text()) if f.exists() else []


def require_freeze() -> dict:
    """The latest freeze, if the code and inputs still match it; otherwise stop."""
    h = history()
    if not h:
        raise SystemExit("no freeze record: run `make freeze` before fitting or checking anything")
    now, _ = fingerprint()
    if now != h[-1]["digest"]:
        raise SystemExit(f"code or inputs differ from the latest freeze ({h[-1]['digest'][:16]} -> {now[:16]}); "
                         "re-freeze deliberately (a new dated record) and say why")
    return {"digest": now, "frozen": h[-1]["frozen"], "freezes": len(h)}


def main() -> None:
    digest, body = fingerprint()
    note = " ".join(sys.argv[1:]) or None
    rec = {"frozen": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "digest": digest, "note": note,
           "n_code": len(body["code"]), "n_inputs": len(body["inputs"]), **body}
    h = history()
    h.append(rec)
    (DATA / "freeze.json").write_text(json.dumps(h, indent=1))
    print(f"  frozen {digest[:16]}  ({len(body['code'])} code files, {len(body['inputs'])} input files)")


if __name__ == "__main__":
    main()
