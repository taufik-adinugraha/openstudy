"""Track OFFICIAL: pull BPS's GDP tables through the WebAPI (D-G1) and record the vintage.

Tables (confirmed by listing subjects 11 and 169 of the WebAPI on 25 October 2026):
  2010 base   var 65    GDP by industry, constant 2010 and current prices, quarterly and annual ("Tahunan")
              var 104   growth of GDP by industry (c-to-c, q-to-q, y-on-y)
              var 1955  GDP by expenditure, current prices, quarterly and annual
              var 1956  GDP by expenditure, constant 2010 prices, quarterly and annual
              var 108   growth of GDP by expenditure
              var 2129  BPS's own sources of y-on-y growth by expenditure (for M-9's cross-check)
  2000 base   var 8     GDP by industry, current and constant 2000 prices, 2000-2014
              var 9     growth of GDP by industry, 2000 base
              var 1624  GDP by expenditure, current prices, 2000 base
              var 1634  GDP by expenditure, constant 2000 prices, 2000 base
              var 1655  y-on-y growth by expenditure, 2000 base
  population  var 1975  mid-year population (thousands)

Raw responses are kept byte for byte under data/revamp/raw/official/bps/ and hashed; the vintage (BPS's
last_update per table, the pull time and a SHA-256 over every raw file) goes to data/revamp/official/vintage.json.
Each table is written tidy to data/revamp/official/. A cell missing from the payload is a hole and stays a hole.
The API key is read from .env and never printed; URLs (which carry the key) are never logged.
"""

from __future__ import annotations

import json
import re
import sys
import time
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pandas as pd  # noqa: E402

from revamp_off_common import OFFICIAL, RAW, env, now_utc, sha256_bytes  # noqa: E402

BASE = "https://webapi.bps.go.id/v1/api/list/model/data/lang/ind/domain/0000/var/{var}/th/{th}/key/{key}/"
UA = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) openstudy-research"}

TABLES = {
    65:   ("bps_gdp_industry_2010", (2010, 2026)),
    104:  ("bps_gdp_growth_industry_2010", (2011, 2026)),
    1955: ("bps_gdp_expenditure_2010", (2010, 2026)),
    1956: ("bps_gdp_expenditure_2010", (2010, 2026)),
    108:  ("bps_gdp_growth_expenditure_2010", (2010, 2026)),
    2129: ("bps_gdp_sources_yoy_expenditure_2010", (2011, 2026)),
    8:    ("bps_gdp_industry_2000", (2000, 2014)),
    9:    ("bps_gdp_growth_industry_2000", (2000, 2014)),
    1624: ("bps_gdp_expenditure_2000", (2000, 2014)),
    1634: ("bps_gdp_expenditure_2000", (2000, 2014)),
    1655: ("bps_gdp_growth_expenditure_2000", (2000, 2014)),
    1975: ("bps_population_midyear", (2010, 2026)),
}
# price basis of the tables that have no price dimension in `turvar`
PRICE_OF_VAR = {1955: "current", 1956: "constant_2010", 1624: "current", 1634: "constant_2000"}
PERIOD = {"triwulan i": "Q1", "triwulan ii": "Q2", "triwulan iii": "Q3", "triwulan iv": "Q4",
          "tahunan": "A", "jumlah": "A", "tahun": "A"}


def strip(s) -> str:
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", str(s or ""))).strip()


def fetch(var: int, a: int, b: int, key: str) -> tuple[bytes | None, Path]:
    th = f"{a - 1900}:{b - 1900}" if b > a else f"{a - 1900}"
    dest = RAW / "bps" / f"var{var}_th{a}-{b}.json"
    if dest.exists():
        return dest.read_bytes(), dest
    for attempt in range(4):
        try:
            req = urllib.request.Request(BASE.format(var=var, th=th, key=key), headers=UA)
            with urllib.request.urlopen(req, timeout=120) as r:
                body = r.read()
            json.loads(body)                       # must parse
            if key.encode() in body:
                raise SystemExit("the response echoes the key; refusing to save it")
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_bytes(body)
            time.sleep(0.8)
            return body, dest
        except SystemExit:
            raise
        except Exception as e:                      # network or parse error: retry, never log the URL
            print(f"   var {var} {a}-{b}: attempt {attempt + 1} failed ({type(e).__name__})")
            time.sleep(5 * (attempt + 1))
    return None, dest


def price_basis(var: int, turvar_label: str) -> str:
    t = turvar_label.lower()
    if "konstan 2010" in t:
        return "constant_2010"
    if "konstan 2000" in t:
        return "constant_2000"
    if "berlaku" in t:
        return "current"
    return PRICE_OF_VAR.get(var, "")


def measure(var: int, turvar_label: str) -> str:
    t = turvar_label.lower()
    if "c-to-c" in t or "kumulatif" in t:
        return "growth_ctc"
    if "q-to-q" in t or "berantai" in t:
        return "growth_qtq"
    if "y-on-y" in t:
        return "growth_yoy"
    if var in (2129,):
        return "source_of_growth_yoy"
    if var in (108,):
        return "growth"          # refined from turvar labels below when present
    if var in (1655,):
        return "growth_yoy"
    return "level"


def parse(var: int, j: dict) -> tuple[list[dict], dict]:
    dc = j.get("datacontent") or {}
    vervar = j.get("vervar") or []
    turvar = j.get("turvar") or [{"val": 0, "label": "Tidak ada"}]
    tahun = j.get("tahun") or []
    turtahun = j.get("turtahun") or [{"val": 0, "label": "Tahun"}]
    v0 = (j.get("var") or [{}])[0]
    meta = {"title": strip(v0.get("label")), "unit": strip(v0.get("unit")), "note": strip(v0.get("note")),
            "last_update": j.get("last_update"), "labelvervar": strip(j.get("labelvervar")),
            "turvar": {str(t["val"]): strip(t["label"]) for t in turvar},
            "turtahun": {str(t["val"]): strip(t["label"]) for t in turtahun}}
    rows, seen = [], set()
    for vv in vervar:
        for tv in turvar:
            for yy in tahun:
                for tt in turtahun:
                    cell = f"{vv['val']}{var}{tv['val']}{yy['val']}{tt['val']}"
                    if cell in seen:
                        raise SystemExit(f"ambiguous cell key in var {var}: {cell}")
                    seen.add(cell)
                    if cell not in dc or dc[cell] in ("", None):
                        continue
                    lab_t = strip(tv["label"])
                    rows.append({
                        "var": var, "item_code": int(vv["val"]), "item_label": strip(vv["label"]),
                        "price_basis": price_basis(var, lab_t), "measure": measure(var, lab_t),
                        "turvar_label": lab_t, "year": int(strip(yy["label"])),
                        "period": PERIOD.get(strip(tt["label"]).lower(), strip(tt["label"])),
                        "value": pd.to_numeric(dc[cell], errors="coerce"), "unit": meta["unit"]})
    return rows, meta


def main() -> None:
    key = env("BPS_API_KEY")
    pulled = now_utc()
    frames: dict[str, list[pd.DataFrame]] = {}
    vint = {"pulled_utc": pulled, "bps": {}}
    for var, (name, (y0, y1)) in TABLES.items():
        rows, meta, files = [], {}, []
        for a in range(y0, y1 + 1, 3):
            b = min(a + 2, y1)
            body, dest = fetch(var, a, b, key)
            if body is None:
                print(f"   var {var} {a}-{b}: NOT RETRIEVED")
                continue
            j = json.loads(body)
            files.append((dest.name, sha256_bytes(body)))
            if j.get("data-availability") != "available":
                print(f"   var {var} {a}-{b}: {j.get('data-availability')}")
                continue
            r, m = parse(var, j)
            rows += r
            meta = m or meta
        d = pd.DataFrame(rows)
        frames.setdefault(name, []).append(d)
        combined = sha256_bytes("\n".join(f"{n} {h}" for n, h in sorted(files)).encode())
        vint["bps"][str(var)] = {
            "table": name, "title": meta.get("title"), "unit": meta.get("unit"), "last_update": meta.get("last_update"),
            "note": meta.get("note"), "turvar": meta.get("turvar"), "turtahun": meta.get("turtahun"),
            "years_requested": [y0, y1],
            "years_returned": [int(d["year"].min()), int(d["year"].max())] if len(d) else None,
            "rows": len(d), "pulled_utc": pulled, "raw_files": dict(sorted(files)), "sha256_raw": combined}
        print(f"var {var:>5} {name:<40} rows={len(d):>6} years={vint['bps'][str(var)]['years_returned']} "
              f"last_update={meta.get('last_update')}  {meta.get('title')}")
    for name, parts in frames.items():
        d = pd.concat(parts, ignore_index=True).sort_values(["var", "item_code", "price_basis", "measure", "year", "period"])
        p = OFFICIAL / f"{name}.csv"
        d.to_csv(p, index=False)
        vint.setdefault("tidy_files", {})[p.name] = {"rows": len(d)}
    allraw = sorted((v["raw_files"] for v in vint["bps"].values()), key=str)
    vint["sha256_all_raw"] = sha256_bytes(json.dumps(allraw, sort_keys=True).encode())
    for p in sorted(OFFICIAL.glob("bps_*.csv")):
        vint["tidy_files"].setdefault(p.name, {})["sha256"] = sha256_bytes(p.read_bytes())
    (OFFICIAL / "vintage.json").write_text(json.dumps(vint, indent=1, ensure_ascii=False) + "\n")
    print("vintage hash (all raw):", vint["sha256_all_raw"])


if __name__ == "__main__":
    main()
