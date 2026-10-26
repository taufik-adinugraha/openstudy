"""Revamp (spec revamp-2026-10): read monthly tables out of BPS's annual rice publications.

"Luas Panen dan Produksi Padi di Indonesia <year>" (BPS) prints harvested area and production by
province and month, for the year and the year before, as appendix tables (Tabel 1/2/4/5 in the 2019-2022
editions, Lampiran 1/2/4/5 in 2024). The PDFs are turned into text with `pdftotext -layout`; the
web-address watermark ("https://www.bps.go.id") then lands between the numbers, and some rows wrap.
So values are read as numeric tokens only, and every table read is checked: the provinces must add up
to the INDONESIA row, and the months to the Total column.

Indonesian number format: "1.516.039,96" = 1516039.96; "–" = nil (0).
"""

from __future__ import annotations

import re
import subprocess
from pathlib import Path

MONTHS = {"januari": 1, "februari": 2, "maret": 3, "april": 4, "mei": 5, "juni": 6, "juli": 7,
          "agustus": 8, "september": 9, "oktober": 10, "november": 11, "desember": 12}
# thousands are dots in most editions and single spaces in some ("1 187 679,51"); every value has decimals
NUM = re.compile(r"\d{1,3}(?:\.\d{3})+,\d+|\d{1,3}(?: \d{3})+,\d+|\d+,\d+|(?<![\w.,])\d{1,3}(?:\.\d{3})+(?![\w,])")
NIL = re.compile(r"(?<!\S)[–—](?!\S)")
TITLE = re.compile(r"^\s*(Tabel|Lampiran)\s+(\d+)\.?\s+(\S.*)$")
PROVINCES = ["Aceh", "Sumatera Utara", "Sumatera Barat", "Riau", "Jambi", "Sumatera Selatan", "Bengkulu", "Lampung",
             "Kep. Bangka Belitung", "Kep. Riau", "DKI Jakarta", "Jawa Barat", "Jawa Tengah", "DI Yogyakarta",
             "Jawa Timur", "Banten", "Bali", "NTB", "NTT", "Kalimantan Barat", "Kalimantan Tengah",
             "Kalimantan Selatan", "Kalimantan Timur", "Kalimantan Utara", "Sulawesi Utara", "Sulawesi Tengah",
             "Sulawesi Selatan", "Sulawesi Tenggara", "Gorontalo", "Sulawesi Barat", "Maluku", "Maluku Utara",
             "Papua Barat", "Papua Barat Daya", "Papua", "Papua Selatan", "Papua Tengah", "Papua Pegunungan"]
_BY_LENGTH = sorted(PROVINCES, key=len, reverse=True)


def to_float(tok: str) -> float:
    return 0.0 if tok in ("–", "—") else float(tok.replace(".", "").replace(" ", "").replace(",", "."))


def text_of(pdf: Path) -> list[str]:
    txt = pdf.with_suffix(".txt")
    if not txt.exists():
        subprocess.run(["pdftotext", "-layout", str(pdf), str(txt)], check=True)
    return txt.read_text().splitlines()


def tables(lines: list[str]) -> list[dict]:
    """Every appendix table: number, title, year, kind, and its line range (continuation pages included)."""
    found = []
    for i, line in enumerate(lines):
        m = TITLE.match(line)
        if not m or ".." in line or re.search(r"\s{3,}\d+\s*$", line) or line.strip().startswith("Lanjutan"):
            continue                    # the list of tables (dot leaders, page numbers) and continuation pages
        title = m.group(3).strip()
        if i + 1 < len(lines) and not re.search(r"\b(19|20)\d\d\b", title):
            title += " " + lines[i + 1].strip()
            if ".." in title or re.search(r"\s{3,}\d+\s*$", title):
                continue                # a list entry whose dot leaders sit on its second line
        low = title.lower()
        kind = None
        if "perbandingan" in low:
            kind = "comparison"
        elif "luas panen padi" in low:
            kind = "area_ha"
        elif "produksi padi" in low:
            kind = "production_t_gkg"
        elif "produksi beras" in low:
            kind = "rice_t"
        years = re.findall(r"\b((?:19|20)\d\d)\*?", title)
        found.append({"word": m.group(1), "number": int(m.group(2)), "title": title, "kind": kind,
                      "year": int(years[-1]) if years else None, "starred": bool(re.search(r"\d{4}\*", title)),
                      "start": i})
    for a, b in zip(found, found[1:] + [{"start": len(lines)}]):
        a["end"] = b["start"]
    return found


def _columns(line: str) -> list:
    cols = []
    for w in re.findall(r"[A-Za-z]+", line):
        lw = w.lower()
        if lw in MONTHS:
            cols.append(MONTHS[lw])
        elif lw in ("total", "jumlah"):
            cols.append("total")
    return cols


def national(lines: list[str], t: dict) -> dict:
    """{month: value, 'total': value} from the INDONESIA rows of one monthly table."""
    cols, vals = [], []
    for line in lines[t["start"]:t["end"]]:
        c = _columns(line)
        if len(c) >= 2:
            cols += c
        if line.strip().startswith("INDONESIA"):
            vals += [to_float(v) for v in NUM.findall(line.split("INDONESIA", 1)[1])]
    if len(cols) != len(vals):
        raise ValueError(f"{t['title']}: {len(cols)} columns but {len(vals)} INDONESIA values")
    out = dict(zip(cols, vals))
    months = [out.get(m) for m in range(1, 13)]
    if None in months:
        raise ValueError(f"{t['title']}: months missing: {out}")
    if "total" in out and abs(sum(months) - out["total"]) > 0.02 * 12:
        raise ValueError(f"{t['title']}: months add to {sum(months)}, total {out['total']}")
    return out


def provinces_first_page(lines: list[str], t: dict) -> tuple[list[int], dict, dict, dict]:
    """The province rows of a table's first page (up to its INDONESIA row):
    (months, {province: values}, {month: national value}, {province filled from the INDONESIA row: values})."""
    cols, rows, cur, nat = [], {}, None, None
    for line in lines[t["start"]:t["end"]]:
        c = _columns(line)
        if len(c) >= 2 and not cols:
            cols = c
            continue
        s = line.strip()
        if not cols or not s:
            continue
        if s.startswith("INDONESIA"):
            nat = [to_float(v) for v in NUM.findall(s.split("INDONESIA", 1)[1])]
            break
        name = next((p for p in _BY_LENGTH if s == p or s.startswith(p + " ")), None)
        if name is not None:
            cur = name
            rows[cur] = []
            s = s[len(name):]
        if cur is None:
            continue
        toks = [m.group(0) for m in re.finditer(NUM.pattern + "|" + NIL.pattern, s)]
        rows[cur] += [to_float(v) for v in toks]
    bad = {p: v for p, v in rows.items() if len(v) != len(cols)}
    if bad or nat is None or len(nat) != len(cols):
        raise ValueError(f"{t['title']}: rows with the wrong count {bad}; national {nat}; columns {cols}")
    sums = [sum(v[i] for v in rows.values()) for i in range(len(cols))]
    resid = [b - a for a, b in zip(sums, nat)]
    tol = 0.01 * len(rows) + 0.05
    if max(abs(r) for r in resid) > tol:
        absent = [p for p in PROVINCES if p not in rows]
        if len(absent) != 1 or min(resid) < -tol:
            raise ValueError(f"{t['title']}: provinces add to {sums}, INDONESIA {nat}; absent {absent}")
        # one province is not printed on this page while the INDONESIA row counts it: its values are the
        # gap (the caller checks them against that province's annual total minus its printed months)
        rows[absent[0]] = [round(r, 2) if abs(r) > tol else 0.0 for r in resid]
        filled = {absent[0]: rows[absent[0]]}
    else:
        filled = {}
    return cols, rows, dict(zip(cols, nat)), filled


def province_tokens(lines: list[str], t: dict, name: str) -> list[float]:
    """Every number printed on the rows of one province across a table's pages (a cross-check)."""
    out = []
    for line in lines[t["start"]:t["end"]]:
        s = line.strip()
        if s == name or s.startswith(name + " "):
            if any(s.startswith(p + " ") or s == p for p in _BY_LENGTH if len(p) > len(name) and p.startswith(name)):
                continue
            out += [to_float(m.group(0)) for m in re.finditer(NUM.pattern + "|" + NIL.pattern, s[len(name):])]
    return out
