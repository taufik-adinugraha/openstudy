"""The BPS web API, read the same way for every table, and cached as it came.

A table is fetched per block of years (the API allows three per call; `th` = year - 1900). The
payload's `datacontent` keys are a positional concatenation of vervar + var + turvar + tahun +
turtahun values (as the rice case documents), so every key is BUILT from the lookup lists in the
same payload, and a key the payload does not have is a genuine hole: it is skipped, never filled.
Raw responses are kept in data/raw/bps/ so a re-run can be checked against what BPS served.
The key comes from the repository's .env and is never printed or written anywhere else.
"""

from __future__ import annotations

import json
import time

import pandas as pd
import requests

from config import RAW, REPO

BASE = "https://webapi.bps.go.id/v1/api/list/model/data/lang/ind/domain/{domain}/var/{var}/th/{th}/key/{key}/"
UA = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) openstudy-research"}
YEARS_PER_CALL = 3


def key() -> str:
    for line in open(REPO / ".env"):
        if line.startswith("BPS_API_KEY="):
            return line.split("=", 1)[1].strip().strip('"')
    raise SystemExit("BPS_API_KEY missing from .env")


def _get(url: str, dest) -> dict | None:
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


def table(var: int, years: tuple[int, int], domain: str = "0000") -> tuple[pd.DataFrame, dict]:
    """Tidy rows (region/item, category, year, period, value) with their labels, and the metadata."""
    k = key()
    rows, meta = [], {}
    y0, y1 = years
    for a in range(y0, y1 + 1, YEARS_PER_CALL):
        b = min(a + YEARS_PER_CALL - 1, y1)
        th = f"{a - 1900}:{b - 1900}" if b > a else f"{a - 1900}"
        dest = RAW / "bps" / domain / f"var{var}_th{a}-{b}.json"
        j = _get(BASE.format(domain=domain, var=var, th=th, key=k), dest)
        if not j or not j.get("datacontent"):
            continue
        dc = j["datacontent"]
        vervar = j.get("vervar") or []
        turvar = j.get("turvar") or [{"val": 0, "label": "Tidak ada"}]
        tahun = j.get("tahun") or []
        turtahun = j.get("turtahun") or [{"val": 0, "label": "Tahun"}]
        v0 = (j.get("var") or [{}])[0]
        meta = {"title": v0.get("label"), "unit": v0.get("unit"), "note": v0.get("note"),
                "vervar_label": (j.get("labelvervar") or ""), "turvar": {str(t["val"]): t["label"] for t in turvar},
                "turtahun": {str(t["val"]): t["label"] for t in turtahun}}
        for vv in vervar:
            for tv in turvar:
                for yy in tahun:
                    for tt in turtahun:
                        cell = f"{vv['val']}{var}{tv['val']}{yy['val']}{tt['val']}"
                        if cell in dc and dc[cell] not in ("", None):
                            rows.append({"var": var, "item": vv["val"], "item_label": vv["label"],
                                         "cat": tv["val"], "cat_label": tv["label"],
                                         "year": int(yy["label"]) if str(yy["label"]).isdigit() else yy["label"],
                                         "period": tt["val"], "period_label": tt["label"],
                                         "value": pd.to_numeric(dc[cell], errors="coerce")})
    return pd.DataFrame(rows), meta
