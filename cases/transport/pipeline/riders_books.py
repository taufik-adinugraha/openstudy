"""Riders from BPS Jakarta's yearbook, Statistik Transportasi DKI Jakarta (D-T2), written as the case's record:
data/records/riders_books.json.

    python3 pipeline/riders_books.py

BPS Jakarta's monthly table on its web API (riders_dki.py) starts in 2023, so the 2019 counts W-1 needs come from the
yearbook's own tables, read from the PDFs BPS publishes (downloaded through the BPS web API's publication list into
data/raw/bps_pubs/<pub_id>/publication.pdf):

  - TransJakarta 2019: the 2019 edition, Tabel 2.1 (riders by corridor, 2018-2019; source PT Transjakarta), repeated
    in the 2020 edition's Tabel 2.1 (2019-2020), which is read as a check;
  - MRT Jakarta 2019: the 2020 edition, Tabel 2.11 (riders by month, 2019-2020; source Dishub DKI). Commercial service
    began in April 2019, so 2019 is April to December;
  - LRT Jakarta 2019: the 2020 edition, Tabel 2.12 (riders by month; source Dishub DKI). Service began in December 2019;
  - KRL Jabodetabek 2019: the 2019 edition, Tabel 2.7 (source PT KAI), read only as a check on BPS variable 72;
  - TransJakarta, MRT and LRT Jakarta 2025: the 2025 edition, Tabels 2.5, 2.8 and 2.9, read only as checks on the
    monthly table (riders_dki.py), which stays the source of the 2025 counts.

Every count is read from the PDF's text layer, never typed here; each table's rows are summed and compared with its
printed total, and a table whose rows do not add up is reported, not used. The PDFs themselves stay on the laptop.
"""
from __future__ import annotations

import hashlib
import json
import re
from datetime import datetime, timezone
from pathlib import Path

import pymupdf

CASE = Path(__file__).resolve().parents[1]
PUBS = CASE / "data" / "raw" / "bps_pubs"
OUT = CASE / "data" / "records" / "riders_books.json"
LICENCE = "BPS terms of use: reuse with attribution"

BOOKS = {
    "2019": {"pub_id": "5334ef6b5ef39c73ec068416", "title": "Statistik Transportasi DKI Jakarta 2019",
             "url": "https://jakarta.bps.go.id/id/publication/2020/10/30/5334ef6b5ef39c73ec068416/statistik-transportasi-dki-jakarta-2019.html"},
    "2020": {"pub_id": "1aaaa91a6dd67d24ffeed6cd", "title": "Statistik Transportasi Provinsi DKI Jakarta 2020",
             "url": "https://jakarta.bps.go.id/id/publication/2021/11/23/1aaaa91a6dd67d24ffeed6cd/statistik-transportasi-provinsi-dki-jakarta-2020.html"},
    "2025": {"pub_id": "56c483982e3e50797d34c6f1", "title": "Statistik Transportasi Provinsi DKI Jakarta 2025",
             "url": "https://jakarta.bps.go.id/id/publication/2026/05/26/56c483982e3e50797d34c6f1/statistik-transportasi-provinsi-dki-jakarta-2025.html"},
}
MONTHS_OLD = ["Januari", "Pebruari", "Maret", "April", "M e i", "Juni", "Juli", "Agustus", "September", "Oktober",
              "November", "Desember"]
MONTHS_NEW = ["Januari", "Februari", "Maret", "April", "M e i", "Juni", "Juli", "Agustus", "September", "Oktober",
              "November", "Desember"]
SPACED = re.compile(r"^\d{1,3}(?: \d{3})+$")          # 264 653 712 (the older editions)
DOTTED = re.compile(r"^\d{1,3}(?:\.\d{3})+$")          # 414.377.074 (the 2025 edition)


def num(tok: str) -> int | None:
    t = tok.strip()
    if SPACED.match(t):
        return int(t.replace(" ", ""))
    if DOTTED.match(t):
        return int(t.replace(".", ""))
    if re.fullmatch(r"\d{1,3}", t):
        return int(t)
    return None


def lines(doc, page: int) -> list[str]:
    return [ln.strip() for ln in doc[page - 1].get_text().split("\n") if ln.strip()]


def meta(year: str) -> dict:
    b = BOOKS[year]
    m = json.loads((PUBS / b["pub_id"] / "meta.json").read_text())
    pdf = PUBS / b["pub_id"] / "publication.pdf"
    return {"title": b["title"], "bps_listing_title": m["title"], "released": m["rl_date"], "issn": m.get("issn"),
            "url": b["url"], "publisher": "BPS Provinsi DKI Jakarta", "licence": LICENCE,
            "pdf_sha256": hashlib.sha256(pdf.read_bytes()).hexdigest()}


def corridor_table(doc, page: int, col: int) -> dict:
    """Tabel 2.1 of the 2019/2020 editions: per corridor two spaced counts (two years) and a growth; the last pair is
    the printed total ("J u m l a h"). Returns the chosen column's rows, their sum and the printed total."""
    ls = lines(doc, page)
    start = next(i for i, ln in enumerate(ls) if ln.startswith("Koridor 1"))
    end = next(i for i, ln in enumerate(ls) if ln.startswith("Sumber"))
    nums = [num(ln) for ln in ls[start:end] if SPACED.match(ln)]
    pairs = [nums[i:i + 2] for i in range(0, len(nums), 2)]
    rows, total = pairs[:-1], pairs[-1]
    s = sum(p[col] for p in rows)
    return {"rows": len(rows), "sum_of_rows": s, "printed_total": total[col], "adds_up": s == total[col],
            "source_line": ls[end]}


def month_table(doc, page: int, months: list[str], col: int, first_label: str) -> dict:
    """A by-month table (Bulan | year A | year B | change): after each month's label, the next two cells are the two
    years ('-' where the line did not run). The printed total follows the last month."""
    ls = lines(doc, page)
    i0 = next(i for i, ln in enumerate(ls) if ln.startswith(first_label))
    vals, i = {}, i0
    for k, m in enumerate(months, start=1):
        while not ls[i].startswith(m):
            i += 1
        cells = []
        j = i + 1
        while len(cells) < 2:
            c = ls[j]
            if c == "-" or num(c) is not None:
                cells.append(None if c == "-" else num(c))
            j += 1
        vals[k] = cells[col]
        i = j
    # the printed total: the first count after the last month's cells that is not that month's own value
    rest = ls[i:]
    totals = [num(c) for c in rest if num(c) is not None and (SPACED.match(c) or DOTTED.match(c))]
    printed = totals[col] if len(totals) > col else None
    s = sum(v for v in vals.values() if v is not None)
    # the table's own source line: the last "Sumber" line on the page (a chart's comes first), or a bare agency name
    src = next((ln for ln in reversed(ls) if ln.startswith("Sumber") or ln == "Dinas Perhubungan"), None)
    return {"months": {f"{k:02d}": v for k, v in vals.items()}, "sum_of_months": s, "printed_total": printed,
            "adds_up": printed == s, "source_line": src}


def main() -> None:
    docs = {y: pymupdf.open(PUBS / b["pub_id"] / "publication.pdf") for y, b in BOOKS.items()}
    out = {"what": "Boardings by system, read from BPS Jakarta's yearbook tables (D-T2). Boardings, not trips: a trip "
                   "with a transfer counts twice.",
           "books": {y: meta(y) for y in BOOKS}, "counts": {}, "checks": {}}

    # TransJakarta 2019: the 2019 edition, Tabel 2.1, 2019 column; the 2020 edition's Tabel 2.1 repeats it
    tj19 = corridor_table(docs["2019"], 17, 1)
    tj19b = corridor_table(docs["2020"], 24, 0)
    out["counts"]["transjakarta_2019"] = {"riders": tj19["printed_total"], "book": "2019", "table": "Tabel 2.1",
                                          "printed_page": 8, "pdf_page": 17, **tj19}
    out["checks"]["transjakarta_2019_in_2020_edition"] = {"riders": tj19b["printed_total"], "table": "Tabel 2.1",
                                                          "pdf_page": 24, "same": tj19b["printed_total"] == tj19["printed_total"]}

    # MRT 2019: the 2020 edition, Tabel 2.11, the 2019 column (April to December)
    mrt19 = month_table(docs["2020"], 36, MONTHS_OLD, 0, "Januari")
    out["counts"]["mrt_2019"] = {"riders": mrt19["printed_total"], "book": "2020", "table": "Tabel 2.11",
                                 "printed_page": 25, "pdf_page": 36,
                                 "months_running": [m for m, v in mrt19["months"].items() if v is not None], **mrt19}

    # LRT Jakarta 2019: the 2020 edition, Tabel 2.12, the 2019 column (December only)
    lrt19 = month_table(docs["2020"], 37, MONTHS_OLD, 0, "Januari")
    out["counts"]["lrt_jakarta_2019"] = {"riders": lrt19["printed_total"], "book": "2020", "table": "Tabel 2.12",
                                         "printed_page": 26, "pdf_page": 37,
                                         "months_running": [m for m, v in lrt19["months"].items() if v is not None], **lrt19}

    # KRL 2019, as a check on BPS variable 72: the 2019 edition, Tabel 2.7, row "Jabodetabek", 2019 column
    ls = lines(docs["2019"], 25)
    row = next(ln for ln in ls if ln.startswith("Jabodetabek"))
    k = ls.index(row)
    cells = " ".join(ls[k + 1:k + 6])
    krl = [int(x.replace(" ", "")) for x in re.findall(r"\d{1,3}(?: \d{3}){2}", cells)]
    out["checks"]["krl_2019_yearbook"] = {"riders": krl[4] if len(krl) >= 5 else None, "table": "Tabel 2.7",
                                          "pdf_page": 25, "row_2015_2019": krl[:5]}

    # 2025, as checks on the monthly table: TransJakarta (Tabel 2.5), MRT (Tabel 2.8), LRT Jakarta (Tabel 2.9)
    ls = lines(docs["2025"], 35)
    tot = ls.index("Total")
    out["checks"]["transjakarta_2025_yearbook"] = {"riders": num(ls[tot + 2]), "table": "Tabel 2.5", "pdf_page": 35,
                                                   "riders_2024": num(ls[tot + 1])}
    mrt25 = month_table(docs["2025"], 42, MONTHS_NEW, 1, "Januari")
    out["checks"]["mrt_2025_yearbook"] = {"riders": mrt25["printed_total"], "table": "Tabel 2.8", "pdf_page": 42, **mrt25}
    lrt25 = month_table(docs["2025"], 44, MONTHS_NEW, 1, "Januari")
    out["checks"]["lrt_jakarta_2025_yearbook"] = {"riders": lrt25["printed_total"], "table": "Tabel 2.9", "pdf_page": 44, **lrt25}

    bad = [k for k, v in out["counts"].items() if not v.get("adds_up")]
    if bad:
        raise SystemExit(f"rows do not add up to the printed total: {bad}")
    out["computed_utc"] = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(out, indent=1, ensure_ascii=False))
    c = out["counts"]
    print("riders_books.json: TransJakarta 2019 {:,}; MRT 2019 {:,} ({} months); LRT Jakarta 2019 {:,}".format(
        c["transjakarta_2019"]["riders"], c["mrt_2019"]["riders"], len(c["mrt_2019"]["months_running"]),
        c["lrt_jakarta_2019"]["riders"]))


if __name__ == "__main__":
    main()
