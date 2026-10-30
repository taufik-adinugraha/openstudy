"""Tidy tables from the raw BPS WebAPI responses (no scoring; nothing here prints a value).

    python3 -I pipeline/revamp_tables.py

Writes data/revamp/inputs/bps_tables/:
- national.csv   var, year, round (March/September/Annual), area (urban/rural/total), value, unit, decimals
- province.csv   var, year, round, province code (2 digits), province label, area, value
- households.csv var 207: year, round, row (household size, female head, income source ...), poor/non-poor, value
- children.csv   var 1539: year, round, age group, value
- inflation.csv  var 1, national (vervar 9999): year, month, value
- rice.csv       var 295: year, month, value
- regency_p0.csv var 621: year (2015-2025 only), BPS code, label, province code, value
- manifest.json  every raw response read, with its SHA-256 and access time, and each var's own description
"""
from __future__ import annotations

import csv
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import revamp_bps as rb  # noqa: E402
import revamp_common as rc  # noqa: E402

OUT = rc.INPUTS / "bps_tables"
AREA = {"Kota": "urban", "Desa": "rural", "Kota+Desa": "total", "Perkotaan": "urban", "Perdesaan": "rural",
        "Perkotaan+Perdesaan": "total", "Total": "total", "Jumlah": "total"}


def round_name(label: str) -> str:
    low = label.lower()
    if "maret" in low or "semester 1" in low:
        return "March"
    if "september" in low or "semester 2" in low:
        return "September"
    if "tahunan" in low:
        return "Annual"
    return label


def _files(var: int) -> list[Path]:
    return sorted((rc.RAW / "bps_api" / f"var{var}").glob("th*.json"))


def _read(var: int):
    for p in _files(var):
        th = int(p.stem[2:])
        if var in rc.HELD_OUT_VARS and th >= rc.HELD_OUT_TH:
            raise PermissionError(f"held-out file present: {p}")
        j = json.loads(p.read_text())
        yield p, j


def national(sources: list, metas: dict) -> int:
    rows = []
    for var in rb.NATIONAL_VARS:
        for p, j in _read(var):
            sources.append(rc.source_ref(p))
            metas.setdefault(var, rb.meta(j))
            for c in rb.decode(j):
                rows.append({"var": var, "year": c["year"], "round": round_name(c["turtahun_label"]),
                             "area": AREA.get(c["vervar_label"].strip(), c["vervar_label"]), "value": c["value"]})
    _write(OUT / "national.csv", rows, ["var", "year", "round", "area", "value"])
    return len(rows)


def province(sources: list, metas: dict) -> int:
    rows = []
    for var in rb.PROVINCE_VARS:
        for p, j in _read(var):
            sources.append(rc.source_ref(p))
            metas.setdefault(var, rb.meta(j))
            for c in rb.decode(j):
                code = str(c["vervar"])
                rows.append({"var": var, "year": c["year"], "round": round_name(c["turtahun_label"]),
                             "prov": code[:2] if len(code) == 4 else code, "vervar": code,
                             "label": re.sub(r"<[^>]+>", "", c["vervar_label"]).strip(),
                             "area": AREA.get(c["turvar_label"].strip(), c["turvar_label"]), "value": c["value"]})
    _write(OUT / "province.csv", rows, ["var", "year", "round", "prov", "vervar", "label", "area", "value"])
    return len(rows)


def households(sources: list, metas: dict) -> int:
    rows = []
    for p, j in _read(207):
        sources.append(rc.source_ref(p))
        metas.setdefault(207, rb.meta(j))
        for c in rb.decode(j):
            rows.append({"year": c["year"], "round": round_name(c["turtahun_label"]), "row": c["vervar"],
                         "row_label": c["vervar_label"].strip(), "status": c["turvar_label"].strip(),
                         "value": c["value"]})
    _write(OUT / "households.csv", rows, ["year", "round", "row", "row_label", "status", "value"])
    return len(rows)


def children(sources: list, metas: dict) -> int:
    rows = []
    for p, j in _read(1539):
        sources.append(rc.source_ref(p))
        metas.setdefault(1539, rb.meta(j))
        for c in rb.decode(j):
            rows.append({"year": c["year"], "round": round_name(c["turtahun_label"]),
                         "group": c["vervar_label"].strip(), "value": c["value"]})
    _write(OUT / "children.csv", rows, ["year", "round", "group", "value"])
    return len(rows)


def monthly(var: int, vervar: str | None, name: str, sources: list, metas: dict) -> int:
    rows = []
    for p, j in _read(var):
        sources.append(rc.source_ref(p))
        metas.setdefault(var, rb.meta(j))
        for c in rb.decode(j):
            if vervar is not None and str(c["vervar"]) != vervar:
                continue
            if not (1 <= int(c["turtahun"]) <= 12):
                continue
            rows.append({"year": c["year"], "month": int(c["turtahun"]), "value": c["value"],
                         "label": c["vervar_label"].strip()})
    _write(OUT / name, rows, ["year", "month", "value", "label"])
    return len(rows)


def regency_p0(sources: list, metas: dict) -> int:
    rows = []
    for p, j in _read(621):
        sources.append(rc.source_ref(p))
        metas.setdefault(621, rb.meta(j))
        for c in rb.decode(j):
            code = str(c["vervar"])
            if code.endswith("00"):
                continue
            rows.append({"year": c["year"], "round": round_name(c["turtahun_label"]), "code": code,
                         "label": re.sub(r"<[^>]+>", "", c["vervar_label"]).strip(), "prov": code[:2],
                         "value": c["value"]})
    _write(OUT / "regency_p0.csv", rows, ["year", "round", "code", "label", "prov", "value"])
    return len(rows)


def regency_outcomes(sources: list, metas: dict) -> int:
    """M5-2 and M5-3: the human development index (var 2205) and households using electricity (var 2832), 2025,
    by regency (province rows and the national row dropped)."""
    rows = []
    for var in (2205, 2832):
        for p, j in _read(var):
            sources.append(rc.source_ref(p))
            metas.setdefault(var, rb.meta(j))
            for c in rb.decode(j):
                code = str(c["vervar"])
                if code.endswith("00") or code == "9999":
                    continue
                rows.append({"var": var, "year": c["year"], "code": code, "prov": code[:2],
                             "label": re.sub(r"<[^>]+>", "", c["vervar_label"]).strip(), "value": c["value"]})
    _write(OUT / "regency_outcomes.csv", rows, ["var", "year", "code", "prov", "label", "value"])
    return len(rows)


def static1494(sources: list) -> int:
    """Static table 1494 (1970-2017) as printed: one row per period, the printed strings kept (decimals matter)."""
    import html as H
    from html.parser import HTMLParser

    p = rc.RAW / "bps_api" / "statictable" / "st1494.json"
    sources.append(rc.source_ref(p))
    t = json.loads(p.read_text())["data"]["table"]

    class P(HTMLParser):
        def __init__(self):
            super().__init__()
            self.rows, self.row, self.cell, self.inc = [], None, [], False

        def handle_starttag(self, tag, attrs):
            if tag == "tr":
                self.row = []
            elif tag in ("td", "th"):
                self.inc, self.cell = True, []

        def handle_endtag(self, tag):
            if tag in ("td", "th") and self.row is not None:
                self.row.append(" ".join("".join(self.cell).split()))
                self.inc = False
            elif tag == "tr" and self.row is not None:
                self.rows.append(self.row)
                self.row = None

        def handle_data(self, d):
            if self.inc:
                self.cell.append(H.unescape(d))

    pr = P()
    pr.feed(t)
    cols = ["count_urban", "count_rural", "count_total", "p0_urban", "p0_rural", "p0_total", "line_urban",
            "line_rural"]
    rows, seen = [], {}
    for r in pr.rows:
        if not r or not re.match(r"^((Maret|September)\s+)?(19|20)\d\d$", r[0]):
            continue
        label = r[0]
        seen[label] = seen.get(label, 0) + 1
        vals = r[1:1 + len(cols)]
        if len(vals) < len(cols):
            continue
        rows.append({"period": label, "occurrence": seen[label], **dict(zip(cols, vals))})
    _write(OUT / "st1494.csv", rows, ["period", "occurrence"] + cols)
    return len(rows)


def _write(path: Path, rows: list[dict], cols: list[str]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)


def main() -> None:
    sources, metas, counts = [], {}, {}
    counts["national"] = national(sources, metas)
    counts["province"] = province(sources, metas)
    counts["households"] = households(sources, metas)
    counts["children"] = children(sources, metas)
    counts["inflation"] = monthly(1, "9999", "inflation.csv", sources, metas)
    counts["rice"] = monthly(295, None, "rice.csv", sources, metas)
    counts["regency_p0"] = regency_p0(sources, metas)
    counts["st1494"] = static1494(sources)
    if (rc.RAW / "bps_api" / "var2205").exists():
        counts["regency_outcomes"] = regency_outcomes(sources, metas)
    rc.write_json(OUT / "manifest.json", {"written_utc": rc.utc_now(), "rows": counts, "vars": metas,
                                          "sources": sources, "licence": rc.BPS_LICENCE,
                                          "api_sentence": rc.BPS_API_SENTENCE})
    rc.log(f"  tables: {counts}")


def load(name: str) -> list[dict]:
    with open(OUT / name, newline="") as f:
        return list(csv.DictReader(f))


def series(var: int, round_: str = "March", area: str = "total") -> dict[int, float]:
    """A national series: year -> value (frozen vintage)."""
    out = {}
    for r in load("national.csv"):
        if int(r["var"]) == var and r["round"] == round_ and r["area"] == area and r["value"] not in ("", None):
            out[int(r["year"])] = float(r["value"])
    return out


if __name__ == "__main__":
    main()
