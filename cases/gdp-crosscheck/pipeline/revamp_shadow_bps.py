"""Track SHADOW: the BPS WebAPI, read for the shadow index (revamp of October 2026).

Same reading rule as pipeline/bps.py: a cell key is BUILT from the payload's own lookup lists
(vervar + var + turvar + tahun + turtahun) and a key the payload lacks is a hole, never filled.
Raw responses are cached under data/revamp/raw/shadow/bps/ exactly as served, with the pull time.
The key is read from demo-lab/.env and never printed or written anywhere.

Usage:
  python3 -I revamp_shadow_bps.py search <keyword> [...]
  python3 -I revamp_shadow_bps.py table <var>:<y0>:<y1> [...]
"""

from __future__ import annotations

import csv
import hashlib
import json
import sys
import time
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parents[1]
RAW = ROOT / "data" / "revamp" / "raw" / "shadow" / "bps"
UA = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) openstudy-research"}
DATA = "https://webapi.bps.go.id/v1/api/list/model/data/lang/ind/domain/{domain}/var/{var}/th/{th}/key/{key}/"
SEARCH = "https://webapi.bps.go.id/v1/api/list/model/var/lang/ind/domain/{domain}/key/{key}/keyword/{kw}/page/{page}/"


def _key() -> str:
    for line in open(REPO / ".env"):
        if line.startswith("BPS_API_KEY="):
            return line.split("=", 1)[1].strip().strip('"').strip("'")
    raise SystemExit("BPS_API_KEY missing from .env")


def _get(url: str) -> dict | None:
    err = None
    for attempt in range(4):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=120) as r:
                return json.loads(r.read().decode())
        except Exception as e:  # network or JSON error: retry, then give up
            err = type(e).__name__
            time.sleep(4 * (attempt + 1))
    print("   fetch failed:", err, file=sys.stderr)
    return None


def search(kw: str, domain: str = "0000", pages: int = 3) -> list[tuple]:
    out = []
    for p in range(1, pages + 1):
        j = _get(SEARCH.format(domain=domain, key=_key(), kw=urllib.parse.quote(kw), page=p))
        d = (j or {}).get("data")
        if not d or len(d) < 2:
            break
        for r in d[1]:
            out.append((r.get("var_id"), r.get("title"), r.get("sub_name"), r.get("unit")))
        if p >= (d[0].get("pages") or 1):
            break
    return out


def fetch(var: int, y0: int, y1: int, domain: str = "0000", per_call: int = 3) -> list[Path]:
    """Download (or reuse) the raw JSON blocks for var over years y0..y1. Returns the block paths."""
    paths = []
    for a in range(y0, y1 + 1, per_call):
        b = min(a + per_call - 1, y1)
        th = f"{a - 1900}:{b - 1900}" if b > a else f"{a - 1900}"
        dest = RAW / domain / f"var{var}_th{a}-{b}.json"
        if not dest.exists():
            j = _get(DATA.format(domain=domain, var=var, th=th, key=_key()))
            if j is None:
                continue
            dest.parent.mkdir(parents=True, exist_ok=True)
            j["_pulled_utc"] = datetime.now(timezone.utc).isoformat(timespec="seconds")
            dest.write_text(json.dumps(j, ensure_ascii=False))
            time.sleep(0.8)
        paths.append(dest)
    return paths


def tidy(var: int, paths: list[Path]) -> tuple[list[dict], dict]:
    rows, meta, seen = [], {}, set()
    for p in paths:
        j = json.loads(p.read_text())
        dc = j.get("datacontent") or {}
        if not dc:
            continue
        v0 = (j.get("var") or [{}])[0]
        meta = {"var": var, "title": v0.get("label"), "unit": v0.get("unit"), "note": v0.get("note"),
                "last_update": j.get("last_update"), "pulled_utc": j.get("_pulled_utc"),
                "subject": (j.get("subject") or [{}])[0].get("label") if j.get("subject") else None}
        turvar = j.get("turvar") or [{"val": 0, "label": "-"}]
        turtahun = j.get("turtahun") or [{"val": 0, "label": "Tahun"}]
        for vv in j.get("vervar") or []:
            for tv in turvar:
                for yy in j.get("tahun") or []:
                    for tt in turtahun:
                        c = f"{vv['val']}{var}{tv['val']}{yy['val']}{tt['val']}"
                        if c in dc and dc[c] not in ("", None) and c not in seen:
                            seen.add(c)
                            rows.append({"item": vv["val"], "item_label": vv["label"], "cat": tv["val"],
                                         "cat_label": tv["label"], "year": yy["label"], "period": tt["val"],
                                         "period_label": tt["label"], "value": dc[c]})
    return rows, meta


def table(var: int, y0: int, y1: int, domain: str = "0000") -> tuple[list[dict], dict]:
    paths = fetch(var, y0, y1, domain)
    rows, meta = tidy(var, paths)
    h = hashlib.sha256()
    for p in sorted(paths):
        h.update(p.read_bytes())
    meta["sha256_raw"] = h.hexdigest()
    return rows, meta


def write_csv(rows: list[dict], dest: Path) -> None:
    dest.parent.mkdir(parents=True, exist_ok=True)
    with open(dest, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["item", "item_label", "cat", "cat_label", "year", "period",
                                          "period_label", "value"])
        w.writeheader()
        w.writerows(rows)


if __name__ == "__main__":
    mode = sys.argv[1]
    if mode == "search":
        dom = "0000"
        for kw in sys.argv[2:]:
            if kw.startswith("domain="):
                dom = kw.split("=", 1)[1]
                continue
            res = search(kw, dom)
            print(f"== {kw}: {len(res)}")
            for r in res:
                print("  ", r[0], "|", r[1], "|", r[2], "|", r[3])
    elif mode == "table":
        for spec in sys.argv[2:]:
            var, y0, y1 = map(int, spec.split(":"))
            rows, meta = table(var, y0, y1)
            write_csv(rows, RAW / "tidy" / f"var{var}.csv")
            print(f"#### var {var}: {meta.get('title')} [{meta.get('unit')}] rows={len(rows)} "
                  f"last_update={meta.get('last_update')}")
            print("   note:", (meta.get("note") or "").replace("\n", " ")[:300])
