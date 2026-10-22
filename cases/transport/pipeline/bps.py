"""The BPS web API, read as the energy case reads it, and cached as it came (data/raw/bpsapi/).

A table is fetched per block of up to three years (`th` = year - 1900). The payload's `datacontent` keys are a positional
concatenation of vervar + var + turvar + tahun + turtahun values, so every key is built from the lookup lists in the
same payload; a key the payload does not have is a hole, skipped and never filled. The key comes from the repository's
.env and is never printed or written anywhere else.
"""
from __future__ import annotations

import json
import time
from pathlib import Path

import requests

CASE = Path(__file__).resolve().parents[1]
REPO = CASE.parents[1]
RAW = CASE / "data" / "raw" / "bpsapi"
BASE = "https://webapi.bps.go.id/v1/api/list/model/data/lang/ind/domain/{domain}/var/{var}/th/{th}/key/{key}/"
UA = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) openstudy-research"}


def key() -> str:
    for line in open(REPO / ".env"):
        if line.startswith("BPS_API_KEY="):
            return line.split("=", 1)[1].strip().strip('"')
    raise SystemExit("BPS_API_KEY missing from .env")


def _get(url: str, dest: Path) -> dict | None:
    if dest.exists():
        return json.loads(dest.read_text())
    for attempt in range(5):
        try:
            r = requests.get(url, headers=UA, timeout=120)
            r.raise_for_status()
            j = r.json()
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_text(json.dumps(j))
            time.sleep(1.0)
            return j
        except (requests.RequestException, ValueError):
            time.sleep(10 * (attempt + 1))
    return None


def table(var: int, years: tuple[int, int], domain: str = "0000") -> tuple[list[dict], dict]:
    """Tidy rows {item, item_label, cat, cat_label, year, period, period_label, value} and the table's metadata."""
    k = key()
    rows, meta = [], {}
    for a in range(years[0], years[1] + 1, 3):
        b = min(a + 2, years[1])
        th = f"{a - 1900}:{b - 1900}" if b > a else f"{a - 1900}"
        j = _get(BASE.format(domain=domain, var=var, th=th, key=k), RAW / domain / f"var{var}_th{a}-{b}.json")
        if not j or not j.get("datacontent"):
            continue
        dc = j["datacontent"]
        vervar = j.get("vervar") or []
        turvar = j.get("turvar") or [{"val": 0, "label": "Tidak ada"}]
        tahun = j.get("tahun") or []
        turtahun = j.get("turtahun") or [{"val": 0, "label": "Tahun"}]
        v0 = (j.get("var") or [{}])[0]
        meta = {"title": v0.get("label"), "unit": v0.get("unit"), "note": v0.get("note"), "domain": domain, "var": var}
        for vv in vervar:
            for tv in turvar:
                for yy in tahun:
                    for tt in turtahun:
                        cell = f"{vv['val']}{var}{tv['val']}{yy['val']}{tt['val']}"
                        if cell in dc and dc[cell] not in ("", None):
                            try:
                                val = float(dc[cell])
                            except (TypeError, ValueError):
                                continue
                            rows.append({"item": vv["val"], "item_label": vv["label"], "cat": tv["val"],
                                         "cat_label": tv["label"], "year": int(yy["label"]), "period": tt["val"],
                                         "period_label": tt["label"], "value": val})
    return rows, meta
