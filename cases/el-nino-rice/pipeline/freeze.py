"""Freeze: fingerprint the checks, the code and the inputs before a result is computed.

Writes data/freeze.json. validate.py copies its hash into every published verdict, so
anyone can see whether the thresholds, the code or the data changed between the freeze
and the result. Run it once before the first check is evaluated, and again (as a new,
dated record, never overwriting) whenever the inputs legitimately change.
"""

from __future__ import annotations

import hashlib
import json
import time

from config import DATA, ROOT


def sha256(path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def fingerprint() -> tuple[str, dict]:
    """The digest of the code and inputs as they are now (what a freeze would record)."""
    files = sorted([ROOT / "README.md", *(ROOT / "pipeline").glob("*.py")])
    inputs = json.loads((DATA / "inputs.json").read_text())["inputs"]
    extra = {}
    for name in ("paddy.json", "public.json"):                 # downloaded after the inputs snapshot
        if (DATA / name).exists():
            extra[name] = sha256(DATA / name)
    for pattern in ("raw/pihps/*.json", "raw/satudata/*.xlsx", "raw/bmkg/*", "raw/nesea/*.zip",
                    "raw/hpg/*.csv", "raw/bps/*.json",
                    "raw/public/*", "chirps_pentad/*.npz"):
        for f in sorted(DATA.glob(pattern)):
            extra[str(f.relative_to(DATA))] = sha256(f)
    body = {
        "code": {str(p.relative_to(ROOT)): sha256(p) for p in files if p.exists()},
        "inputs": {k: v.get("sha256") or v.get("listing_sha256") for k, v in inputs.items()},
        "downloads": extra,
    }
    return hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest(), body


def main() -> None:
    digest, body = fingerprint()
    rec = {"frozen": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "digest": digest, **body}
    log = DATA / "freeze.json"
    history = json.loads(log.read_text()) if log.exists() else []
    history.append(rec)
    log.write_text(json.dumps(history, indent=1))
    print(f"  frozen {digest[:16]}  ({len(body['code'])} code files, {len(body['inputs'])} inputs)")


if __name__ == "__main__":
    main()
