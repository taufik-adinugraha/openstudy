"""Track OFFICIAL of the October 2026 revamp: shared paths and helpers.

Spec: cases/gdp-crosscheck/spec/revamp-2026-10.md (commit fca7bb2). Results follow the build's RULES.md format.
Credentials are read from the repository's .env and never printed, logged or written anywhere.
"""

from __future__ import annotations

import datetime as dt
import hashlib
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]          # cases/gdp-crosscheck
REPO = ROOT.parents[1]                               # demo-lab
REVAMP = ROOT / "data" / "revamp"
RAW = REVAMP / "raw" / "official"
OFFICIAL = REVAMP / "official"
CHECKS = REVAMP / "checks"
MEASURES = REVAMP / "measures"
for _d in (RAW, OFFICIAL, CHECKS, MEASURES):
    _d.mkdir(parents=True, exist_ok=True)

SPEC = "cases/gdp-crosscheck/spec/revamp-2026-10.md (commit fca7bb2)"
SEED = 20261025          # D-G8
N_BOOT = 2000            # D-G8

BPS_LICENCE = ("BPS terms of use: free to use with attribution to BPS-Statistics Indonesia "
               "(licence text not re-checked in this build)")
WDI_LICENCE = "CC BY 4.0 (World Bank)"


def env(name: str) -> str:
    for line in open(REPO / ".env"):
        if line.startswith(name + "="):
            return line.split("=", 1)[1].strip().strip('"').strip("'")
    raise SystemExit(f"{name} missing from .env")


def sha256_bytes(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def sha256_file(p: Path) -> str:
    return sha256_bytes(Path(p).read_bytes())


def now_utc() -> str:
    return dt.datetime.now(dt.timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def clean(x):
    """JSON-safe: numpy scalars to Python, NaN to None, rounded floats kept at full precision."""
    try:
        import numpy as np
        if isinstance(x, np.generic):
            x = x.item()
    except ImportError:
        pass
    if isinstance(x, float):
        return None if (math.isnan(x) or math.isinf(x)) else x
    if isinstance(x, dict):
        return {str(k): clean(v) for k, v in x.items()}
    if isinstance(x, (list, tuple)):
        return [clean(v) for v in x]
    return x


def write_result(kind: str, rec: dict) -> Path:
    """kind = 'checks' or 'measures'. Writes <ID>.json with the RULES.md fields first."""
    folder = CHECKS if kind == "checks" else MEASURES
    order = ["id", "status", "outcome", "value", "ci", "pass_mark", "inputs", "notes", "computed_utc"]
    rec = dict(rec)
    rec.setdefault("computed_utc", now_utc())
    rec.setdefault("track", "official (revamp_off_)")
    rec.setdefault("spec", SPEC)
    out = {k: rec[k] for k in order if k in rec}
    out.update({k: v for k, v in rec.items() if k not in out})
    p = folder / f"{rec['id']}.json"
    p.write_text(json.dumps(clean(out), indent=1, ensure_ascii=False) + "\n")
    return p


def vintage() -> dict:
    p = OFFICIAL / "vintage.json"
    return json.loads(p.read_text()) if p.exists() else {}


def bps_input(var: int, what: str, dates: str) -> dict:
    """An `inputs` entry for a BPS WebAPI table, with the vintage recorded at the pull."""
    v = vintage().get("bps", {}).get(str(var), {})
    return {"dataset": f"BPS WebAPI var {var}: {v.get('title', what)}", "what": what, "publisher": "BPS-Statistics Indonesia",
            "vintage": {"last_update": v.get("last_update"), "pulled_utc": v.get("pulled_utc"),
                        "sha256_raw": v.get("sha256_raw")},
            "dates": dates,
            "url": f"https://webapi.bps.go.id/v1/api/list/model/data/lang/ind/domain/0000/var/{var}/th/{{th}}/key/{{key}}/",
            "licence": BPS_LICENCE}
