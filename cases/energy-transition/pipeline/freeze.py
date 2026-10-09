"""Freeze: fingerprint the checks, the code and the raw inputs before any check is run.

Writes data/freeze.json, a dated history (a new freeze appends, never overwrites). validate.py copies
the latest digest into every published verdict and refuses to publish a result computed from code or
inputs that differ from it. Re-freeze only when the code or inputs legitimately change; the history
then shows it, and the pages list every freeze.

Every file in pipeline/ is in the fingerprint except the page exporter (export_web.py), the presentation/ folder
(hero and tile) and the after/ folder (figures added after the results), which decide nothing.
"""

from __future__ import annotations

import hashlib
import json
import time

from config import DATA, ROOT
from util import sha256

INPUTS = ("raw/**/*.json", "raw/**/*.csv", "raw/**/*.pdf", "raw/**/*.xlsx", "raw/**/*.zip", "raw/**/*.gz",
          "raw/**/*.geojson", "inputs.json",
          # the loaders' tidy tables too, so a hand edit between loading and checking would show
          "official/*.parquet", "trackers/*.parquet", "trackers/*.json", "satellite/*.parquet", "satellite/*.npz")
EXCLUDE = {"raw/manifest.json"}          # its fetch times change on every download; the hashes it lists are here anyway


def fingerprint() -> tuple[str, dict]:
    code = sorted([ROOT / "README.md", ROOT / "Makefile", ROOT / "pyproject.toml",
                   *(p for p in (ROOT / "pipeline").glob("*.py") if p.name != "export_web.py")])
    inputs = {}
    for pattern in INPUTS:
        for f in sorted(DATA.glob(pattern)):
            rel = str(f.relative_to(DATA))
            if rel not in EXCLUDE and f.is_file():
                inputs[rel] = sha256(f)
    # the night-lights case's files are linked, not copied: hash the bytes they point to, so a later change in that
    # case shows here
    for f in sorted((DATA / "existing").glob("*")):
        if f.is_file():
            inputs[str(f.relative_to(DATA))] = sha256(f.resolve())
    body = {"code": {str(p.relative_to(ROOT)): sha256(p) for p in code if p.exists()}, "inputs": inputs}
    return hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest(), body


def main(note: str = "") -> None:
    digest, body = fingerprint()
    rec = {"frozen": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "digest": digest, "note": note,
           "n_code": len(body["code"]), "n_inputs": len(body["inputs"]), **body}
    log = DATA / "freeze.json"
    history = json.loads(log.read_text()) if log.exists() else []
    history.append(rec)
    log.write_text(json.dumps(history, indent=1))
    print(f"  frozen {digest[:16]}  ({len(body['code'])} code files, {len(body['inputs'])} input files)")


if __name__ == "__main__":
    import sys
    main(" ".join(sys.argv[1:]))
