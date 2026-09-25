"""Freeze: fingerprint the checks, the code and the raw inputs before any check is run.

Writes data/freeze.json, a dated history (a new freeze appends, never overwrites). validate.py
copies the latest digest into every published verdict and refuses to publish a result computed
from code or inputs that differ from it, so anyone can see whether the pass marks (config.py),
the honest explanations (caveats.py), the code or the data changed between the freeze and the
result. Run it once before `make checks`, and again, as a new dated record, only when the code
or the inputs legitimately change; the history then shows it.
"""

from __future__ import annotations

import hashlib
import json
import time

from config import DATA, ROOT

INPUTS = ("official/*.parquet", "official/meta.json", "indicators/*.parquet", "indicators/*.json",
          "raw/bps/**/*.json", "raw/comtrade/*.json", "raw/portwatch/*.json")


def sha256(path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def fingerprint() -> tuple[str, dict]:
    """The digest of the code and the inputs as they are now (what a freeze would record)."""
    # export_web.py is left out on purpose: it only lays the published records out for the pages and
    # computes nothing a verdict depends on, and it changes whenever a page does. Everything that
    # decides a verdict (config, caveats, checks, the loaders) is in.
    code = sorted([ROOT / "README.md", ROOT / "Makefile", ROOT / "pyproject.toml",
                   *(p for p in (ROOT / "pipeline").glob("*.py") if p.name != "export_web.py")])
    inputs = {}
    for pattern in INPUTS:
        for f in sorted(DATA.glob(pattern)):
            inputs[str(f.relative_to(DATA))] = sha256(f)
    body = {"code": {str(p.relative_to(ROOT)): sha256(p) for p in code if p.exists()}, "inputs": inputs}
    return hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest(), body


def main() -> None:
    digest, body = fingerprint()
    rec = {"frozen": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "digest": digest,
           "n_code": len(body["code"]), "n_inputs": len(body["inputs"]), **body}
    log = DATA / "freeze.json"
    history = json.loads(log.read_text()) if log.exists() else []
    history.append(rec)
    log.write_text(json.dumps(history, indent=1))
    print(f"  frozen {digest[:16]}  ({len(body['code'])} code files, {len(body['inputs'])} input files)")


if __name__ == "__main__":
    main()
