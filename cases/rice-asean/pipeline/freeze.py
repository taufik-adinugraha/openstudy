"""Freeze: fingerprint the analysis code and the inputs before any check is run.

Writes data/freeze.json, a dated history (a new freeze appends, never overwrites). checks.py
refuses to run unless fingerprint() equals the latest freeze and writes that digest into every
record; validate.py refuses to publish a record whose digest is not the latest freeze's. So the
pass marks (config.py), the words the outcomes are said in (wording.py), the code and the inputs
cannot change between the freeze and a published result without a new, dated freeze record.

The code is an EXPLICIT list. Page exporters (export_web.py) are left out: they lay records out
for the pages and judge nothing. A pipeline file in neither list stops the fingerprint, so nothing
can join the analysis unhashed. The inputs are every file a check reads, plus the raw downloads
they were built from. Left out on purpose, because they change by themselves after the freeze:
data/live/ (the daily first-call log and the season-to-date rain that G-R10 scores later; the log
is committed to git as it grows), data/bps_vintages/ (a daily snapshot no check reads), and the
logs. The files other cases own (el-nino-rice's Java onset table, rice-security's CNN code) are
recorded by hash for information but do not enter the digest: Java's onsets enter through this
case's own data/onset/onset.parquet, and the CNN through its weights file and the hashed copy of
the code it runs (listed in FOREIGN_CODE).

    uv run python pipeline/freeze.py "why this freeze"
"""

from __future__ import annotations

import hashlib
import json
import sys
import time

from config import DATA, REPO, ROOT

ANALYSIS_CODE = (
    "config.py", "onset_rules.py", "freeze.py", "wording.py", "checks.py", "validate.py", "detector.py",
    "monitor.py", "live.py", "agency_dates.py", "vn_sown.py",
    "boundaries.py", "units.py", "paddy.py", "nesea.py", "chirps_pentad.py", "chirps_daily.py", "chirps_prelim.py",
    "series.py", "onset.py", "radar.py", "official.py", "vn_reports.py", "enso.py", "coverage.py", "cnn_cpu.py",
    "snapshot_bps.py",
)
PAGE_EXPORTERS = ("export_web.py", "hero.py")      # lay records out / draw the hero; judge nothing
CASE_FILES = ("Makefile", "pyproject.toml")
# rice-security's code that G-R8 runs unchanged (read, never imported as a module of this case)
FOREIGN_CODE = ("cases/rice-security/pipeline/backscatter.py", "cases/rice-security/pipeline/config.py",
                "cases/rice-security/pipeline/dl/net.py", "cases/rice-security/pipeline/dl/core.py")
INPUTS = (
    "units.json", "unit_summary.parquet", "unit_cells.parquet", "units.parquet", "paddy/*",
    "chirps_pentad/*/*.npz", "chirps_daily/*/*.npz", "chirps_prelim/*/*.npz", "chirps_prelim/log.json",
    "series/*.parquet", "onset/onset.parquet", "onset/onset.json",
    "enso/*", "official/*.parquet", "official/*.json", "radar/*.npz", "radar/*.parquet", "radar/radar.json",
    "agency/*", "raw/agency/*", "raw/cnn/*", "raw/nesea/*.zip", "raw/geoboundaries/*", "raw/official/*.*",
    "raw/official/vn_reports/*.txt", "coverage.json", "cnn_cpu.json",
)
INFO_ONLY = ("cases/el-nino-rice/data/onset.parquet", "cases/rice-security/data/dl_karawang_fold.pt")


def sha256(path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def fingerprint() -> tuple[str, dict]:
    """The digest of the analysis code and the inputs as they are now (what a freeze would record)."""
    present = {p.name for p in (ROOT / "pipeline").glob("*.py")}
    unlisted = sorted(present - set(ANALYSIS_CODE) - set(PAGE_EXPORTERS))
    if unlisted:
        raise SystemExit(f"pipeline files in neither ANALYSIS_CODE nor PAGE_EXPORTERS: {unlisted}")
    missing = sorted(set(ANALYSIS_CODE) - present)
    if missing:
        raise SystemExit(f"ANALYSIS_CODE lists files that do not exist: {missing}")
    code = {f"pipeline/{n}": sha256(ROOT / "pipeline" / n) for n in ANALYSIS_CODE}
    code.update({n: sha256(ROOT / n) for n in CASE_FILES})
    code.update({n: sha256(REPO / n) for n in FOREIGN_CODE})
    inputs = {}
    for pattern in INPUTS:
        for f in sorted(DATA.glob(pattern)):
            if f.is_file():
                inputs[str(f.relative_to(DATA))] = sha256(f)
    body = {"code": code, "inputs": inputs}
    return hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest(), body


def info() -> dict:
    return {n: sha256(REPO / n) if (REPO / n).exists() else None for n in INFO_ONLY}


def latest() -> dict | None:
    f = DATA / "freeze.json"
    h = json.loads(f.read_text()) if f.exists() else []
    return h[-1] if h else None


def main() -> None:
    digest, body = fingerprint()
    rec = {"frozen": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "digest": digest,
           "note": " ".join(sys.argv[1:]) or None, "n_code": len(body["code"]), "n_inputs": len(body["inputs"]),
           "info_only": info(), **body}
    log = DATA / "freeze.json"
    history = json.loads(log.read_text()) if log.exists() else []
    if history and history[-1]["digest"] == digest:
        print(f"  unchanged since the last freeze ({digest[:16]}, {history[-1]['frozen']}); nothing written")
        return
    history.append(rec)
    log.write_text(json.dumps(history, indent=1))
    print(f"  frozen {digest[:16]}  ({rec['n_code']} code files, {rec['n_inputs']} input files)")


if __name__ == "__main__":
    main()
