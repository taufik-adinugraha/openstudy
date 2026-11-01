"""Track WHO of the GDP revamp (spec revamp-2026-10.md, commit f022d48): shared helpers.

Covers G-W1, G-R1, G-R2, M-1 to M-8 and M-14. Everything here is plumbing: paths, credentials
read from the repository's .env (never printed or written), a cached reader for the BPS web API,
and the writer for result records in the format the build rules set.

Raw downloads go to data/revamp/raw/who/ (git-ignored), tidy tables for the page's charts to
data/revamp/who/, results to data/revamp/checks/ and data/revamp/measures/.
"""

from __future__ import annotations

import hashlib
import json
import os
import time
from datetime import datetime, timezone
from pathlib import Path

import requests

CASE = Path(__file__).resolve().parents[1]
REPO = CASE.parents[1]
REVAMP = CASE / "data" / "revamp"
RAW = REVAMP / "raw" / "who"
WHO = REVAMP / "who"
CHECKS = REVAMP / "checks"
MEASURES = REVAMP / "measures"
SPEC = "cases/gdp-crosscheck/spec/revamp-2026-10.md (commit f022d48)"

SEED = 20261025          # D-G8
BOOT = 2000              # D-G8

UA = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) openstudy-research"}
BPS_BASE = ("https://webapi.bps.go.id/v1/api/list/model/data/lang/ind/domain/{domain}/var/{var}"
            "/th/{th}/key/{key}/")
BPS_LICENCE = "BPS terms of use: free to use with attribution to BPS-Statistics Indonesia"

for _p in (RAW, WHO, CHECKS, MEASURES):
    _p.mkdir(parents=True, exist_ok=True)


def env(name: str) -> str:
    """A credential from the repository's .env. Never printed, logged or copied."""
    if name in os.environ:
        return os.environ[name]
    for line in (REPO / ".env").read_text().splitlines():
        line = line.strip()
        if line.startswith(name + "="):
            return line.split("=", 1)[1].strip().strip('"').strip("'")
    raise SystemExit(f"{name} missing from .env")


def now_utc() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def _bps_get(url: str, dest: Path) -> dict | None:
    if dest.exists():
        return json.loads(dest.read_text())
    for attempt in range(5):
        try:
            r = requests.get(url, headers=UA, timeout=120)
            r.raise_for_status()
            j = r.json()
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_text(json.dumps(j))
            time.sleep(0.5)
            return j
        except (requests.RequestException, ValueError):
            time.sleep(5 * (attempt + 1))
    return None


def bps_table(var: int, years: tuple[int, int], domain: str = "0000", per_call: int = 3):
    """Tidy rows of a BPS dynamic table, every key built from the payload's own lookup lists.

    Returns (rows, meta). A cell the payload does not hold is a hole and is skipped.
    Raw payloads are cached in data/revamp/raw/who/bps/<domain>/.
    """
    key = env("BPS_API_KEY")
    rows, meta = [], {}
    y0, y1 = years
    for a in range(y0, y1 + 1, per_call):
        b = min(a + per_call - 1, y1)
        th = f"{a - 1900}:{b - 1900}" if b > a else f"{a - 1900}"
        dest = RAW / "bps" / domain / f"var{var}_th{a}-{b}.json"
        j = _bps_get(BPS_BASE.format(domain=domain, var=var, th=th, key=key), dest)
        if not j or not j.get("datacontent"):
            continue
        dc = j["datacontent"]
        vervar = j.get("vervar") or []
        turvar = j.get("turvar") or [{"val": 0, "label": "Tidak ada"}]
        tahun = j.get("tahun") or []
        turtahun = j.get("turtahun") or [{"val": 0, "label": "Tahun"}]
        v0 = (j.get("var") or [{}])[0]
        meta = {"var": var, "domain": domain, "title": v0.get("label"), "unit": v0.get("unit"),
                "note": v0.get("note"), "source_url": f"https://webapi.bps.go.id/v1/api/list/model/data/lang/ind/"
                                                      f"domain/{domain}/var/{var}/th/{{year-1900}}/key/{{KEY}}/"}
        for vv in vervar:
            for tv in turvar:
                for yy in tahun:
                    for tt in turtahun:
                        cell = f"{vv['val']}{var}{tv['val']}{yy['val']}{tt['val']}"
                        if cell in dc and dc[cell] not in ("", None):
                            try:
                                val = float(str(dc[cell]).replace(",", ""))
                            except ValueError:
                                continue
                            rows.append({"item": vv["val"], "item_label": vv["label"], "cat": tv["val"],
                                         "cat_label": tv["label"], "year": yy["label"], "period": tt["val"],
                                         "period_label": tt["label"], "value": val})
    return rows, meta


def bps_view(model: str, ident: int | str, domain: str = "0000", lang: str = "ind") -> dict | None:
    """One press release / news item / publication record from the WebAPI 'view' model, cached."""
    key = env("BPS_API_KEY")
    url = f"https://webapi.bps.go.id/v1/api/view/model/{model}/lang/{lang}/domain/{domain}/id/{ident}/key/{key}/"
    return _bps_get(url, RAW / "bps" / domain / f"{model}_{ident}_{lang}.json")


def write_result(kind: str, rid: str, record: dict) -> Path:
    """kind = 'checks' or 'measures'. Adds computed_utc; keeps the RULES.md field order first."""
    order = ["id", "status", "outcome", "value", "ci", "pass_mark", "inputs", "notes", "computed_utc"]
    record = dict(record)
    record.setdefault("id", rid)
    record["computed_utc"] = now_utc()
    out = {k: record[k] for k in order if k in record}
    out.update({k: v for k, v in record.items() if k not in out})
    dest = (CHECKS if kind == "checks" else MEASURES) / f"{rid}.json"
    clean = _no_nan(json.loads(json.dumps(out, default=_jsonable)))
    dest.write_text(json.dumps(clean, indent=1, ensure_ascii=False, allow_nan=False) + "\n")
    return dest


def _no_nan(o):
    """Strict JSON: NaN and infinities become null."""
    import math
    if isinstance(o, float) and (math.isnan(o) or math.isinf(o)):
        return None
    if isinstance(o, dict):
        return {k: _no_nan(v) for k, v in o.items()}
    if isinstance(o, list):
        return [_no_nan(v) for v in o]
    return o


def _jsonable(o):
    try:
        import numpy as np
        if isinstance(o, (np.integer,)):
            return int(o)
        if isinstance(o, (np.floating,)):
            return None if np.isnan(o) else float(o)
        if isinstance(o, np.ndarray):
            return o.tolist()
    except ImportError:
        pass
    if isinstance(o, Path):
        return str(o)
    raise TypeError(type(o))
