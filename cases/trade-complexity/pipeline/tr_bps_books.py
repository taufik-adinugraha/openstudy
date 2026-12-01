"""BPS's annual books, read where the WebAPI does not serve a year (spec "Records": before 2023).

    python3 -I pipeline/tr_bps_books.py list|download|parse|all|add2014

*Statistik Perdagangan Luar Negeri Indonesia*, Ekspor (volumes I-II) and Impor (I-III). Each book's tables give two
years, the book's own and the one before; a year is read from the latest book that holds it (the following year's
book, whose figures are BPS's revision), else from its own book.

- list:     the WebAPI publication list (keyword search), annual books only, to raw/bps_books/publications.json
- download: the volumes the checks need (below), straight after listing (BPS's download links carry a token)
- parse:    the summary tables, page by page with PyMuPDF; the diagonal watermark is dropped by its text direction
            and each number is placed in its column by its right edge against the header
    exports: by country of destination (ISO2), by HS2 chapter, by HS code (6 or 8 digits)
    imports: by country of origin (ISO2), by HS section and chapter, and the HS-line total rows of the table by
             commodity and country of origin
  to data/revamp/inputs/bps_books/*.csv with a manifest. Logs give pages, rows and integrity counts, never a value.

Needed: exports 2011-2022 (books 2012-2023, volume I); imports 2006-2022 (books 2007-2023, volume I) and every
volume of the 2021-2023 import books (TR-4b's inputs and TR-6a's food lines sit in several volumes).
"""
from __future__ import annotations

import csv
import json
import re
import subprocess
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import tr_common as tc  # noqa: E402
import tr_bps_api as api  # noqa: E402

RAWB = tc.RAW / "bps_books"
OUT = tc.INPUTS / "bps_books"
EXPORT_BOOKS = range(2012, 2024)          # volume I
IMPORT_BOOKS_V1 = range(2007, 2024)       # volume I
IMPORT_BOOKS_ALL = (2021, 2022, 2023)     # every volume

TABLES = [  # (key, flow, regex on the page's top text); order matters (first match wins)
    ("x_hs_country", "X", r"EXPORT BY \d+ DIGITS? HS(?: CODE)? AND COUNTRY"),
    ("x_country", "X", r"EXPORT BY COUNTRY OF DESTINATION"),
    ("x_hs2", "X", r"EXPORT BY 2 DIGITS? HS"),
    ("x_hs", "X", r"EXPORT BY (?:HS )?\d DIGITS?(?: HS)?(?: CODE)?\b"),
    ("m_hs", "M", r"IMPORT BY COMMODITY \(HS\) AND COUNTRY OF ORIGIN"),
    ("m_country", "M", r"IMPORT BY COUNTRY OF ORIGIN"),
    ("m_hs2", "M", r"IMPORT BY HS SECTION AND CHAPTER"),
]
KEEP = {"x_country", "x_hs2", "x_hs", "m_hs", "m_country", "m_hs2"}
NUM = re.compile(r"^-?\d{1,3}(?:[ .]\d{3})*$|^-?\d+$|^-$")
YEAR = re.compile(r"\b(19[89]\d|20[0-3]\d)\b")


# ── list and download ────────────────────────────────────────────────────────────────────────────────────────
def _parse_title(t: str):
    """Annual books only: titles that start 'Statistik Perdagangan Luar Negeri' and name Ekspor or Impor; volume words
    (Jilid, Buku) in any case; monthly, SITC, ISIC and 'Menurut ...' editions left out."""
    t0 = re.sub(r"\s+", " ", t).strip()
    if not re.match(r"Statistik Perdagangan Luar Negeri\b", t0, re.I):
        return None
    if re.search(r"Bulanan|SITC|ISIC|Buletin|Menurut", t0, re.I):
        return None
    m = re.search(r"\b(Ekspor|Impor)\b", t0, re.I)
    y = re.search(r"\b(20\d{2})\b", t0)
    v = re.search(r"\b(?:Jilid|Buku)\s*\(?\s*(I{1,3})\b", t0, re.I)
    if not (m and y):
        return None
    return {"flow": "X" if m.group(1).lower() == "ekspor" else "M", "book_year": int(y.group(1)),
            "volume": len(v.group(1)) if v else 1, "single_volume": v is None}


def list_books() -> list[dict]:
    seen = {}
    for kw in ("Statistik Perdagangan Luar Negeri Indonesia Ekspor", "Statistik Perdagangan Luar Negeri Indonesia Impor",
               "Statistik Perdagangan Luar Negeri Impor"):
        for page in range(1, 12):
            j = api.get("list/model/publication/domain/0000",
                        RAWB / "list" / f"{kw.split()[-1]}_{len(kw)}_{page:02d}.json",
                        {"keyword": kw, "page": page}, refresh=True)
            d = j.get("data") if j else None
            if not isinstance(d, list) or len(d) < 2:
                break
            for r in d[1]:
                info = _parse_title(r.get("title", ""))
                if info:
                    seen[r["pub_id"]] = {**info, "pub_id": r["pub_id"], "title": r["title"].strip(),
                                         "rl_date": r.get("rl_date"), "size": r.get("size"), "pdf": r.get("pdf")}
            if page >= int(d[0].get("pages", 1)):
                break
    books = sorted(seen.values(), key=lambda b: (b["flow"], b["book_year"], b["volume"]))
    tc.write_json(RAWB / "publications.json", books)            # the pdf links carry tokens: raw/ only
    tc.log(f"  books listed: {len(books)} (exports {sum(b['flow'] == 'X' for b in books)}, "
           f"imports {sum(b['flow'] == 'M' for b in books)})")
    return books


def wanted(b: dict) -> bool:
    if b["flow"] == "X":
        return b["book_year"] in EXPORT_BOOKS and b["volume"] == 1
    return (b["book_year"] in IMPORT_BOOKS_V1 and b["volume"] == 1) or b["book_year"] in IMPORT_BOOKS_ALL


def download() -> None:
    books = list_books()                        # fresh tokens
    got = 0
    for b in books:
        if not wanted(b):
            continue
        dest = RAWB / "pdf" / f"{b['flow']}{b['book_year']}_v{b['volume']}_{b['pub_id']}.pdf"
        if dest.exists() and dest.stat().st_size > 100_000:
            continue
        dest.parent.mkdir(parents=True, exist_ok=True)
        part = dest.with_suffix(".part")
        r = subprocess.run(["curl", "-fsSL", "--retry", "5", "--retry-delay", "20", "-A", api.UA, "-o", str(part),
                            b["pdf"]], capture_output=True, text=True)
        if r.returncode != 0 or part.stat().st_size < 100_000 or part.read_bytes()[:4] != b"%PDF":
            part.unlink(missing_ok=True)
            tc.log(f"  FAILED {b['title']} (curl {r.returncode})")
            continue
        part.rename(dest)
        got += 1
        tc.log(f"  {b['title']}: {dest.stat().st_size / 1e6:.1f} MB")
    have = sorted(p.name for p in (RAWB / "pdf").glob("*.pdf"))
    tc.write_json(RAWB / "pdf" / "downloaded.json", {"files": have, "listed": len(books), "new": got,
                                                     "retrieved": tc.utc_now()})


# ── parse ────────────────────────────────────────────────────────────────────────────────────────────────────
def _spans(page, clip=None):
    out = []
    for b in page.get_text("dict", clip=clip)["blocks"]:
        for ln in b.get("lines", []):
            dx, dy = ln["dir"]
            if abs(dy) > 1e-3 or dx <= 0:          # the watermark runs diagonally: drop it
                continue
            for s in ln["spans"]:
                t = s["text"].strip()
                if t:
                    x0, y0, x1, y1 = s["bbox"]
                    out.append((x0, y0, x1, y1, t))
    return out


def _rows(spans, tol=3.0):
    rows = []
    for sp in sorted(spans, key=lambda s: ((s[1] + s[3]) / 2, s[0])):
        yc = (sp[1] + sp[3]) / 2
        if rows and abs(rows[-1][0] - yc) <= tol:
            rows[-1][1].append(sp)
        else:
            rows.append([yc, [sp]])
    return [(yc, sorted(r)) for yc, r in rows]


def _num(t: str) -> int:
    if t == "-":
        return 0
    return int(t.replace(".", "").replace(" ", "").replace(",", ""))   # commas: only GLYPH_BOOKS' numbers have them


def _table_of(top: str, extra=()):
    up = re.sub(r"\s+", " ", top.upper())
    for key, flow, pat in tuple(TABLES) + tuple(extra):
        if re.search(pat, up):
            return key, flow
    return None, None


def _columns(rows, ymax, extra_heads=(), cont_heads=()):
    """Right edges of the four numeric columns, from the header spans (WEIGHT / VALUE words) near the page top,
    and the y of the lowest header span (the year labels sit at or above it). extra_heads and cont_heads serve
    GLYPH_BOOKS only: header fragments that start a column, and fragments that continue the column to their left."""
    heads, header_y = [], None
    for yc, r in rows:
        if yc > ymax:
            break
        for x0, y0, x1, y1, t in r:
            u = t.upper()
            if u in cont_heads and x0 > 200:
                heads.append((x0, x1, True))
                header_y = yc
            elif ("WEIGHT" in u or "VALUE" in u or u in ("(KG)", "(US$)") or u in extra_heads) and x0 > 200:
                heads.append((x0, x1, False))
                header_y = yc
    cols = []
    for x0, x1, cont in sorted(heads):
        if cols and (cont or x0 < cols[-1][1] - 2):   # overlapping words of one column ("NET WEIGHT" over "(KG)")
            cols[-1] = (min(cols[-1][0], x0), max(cols[-1][1], x1))
        else:
            cols.append((x0, x1))
    return [c[1] for c in cols], header_y


def _years(rows, header_y):
    ys = set()
    for yc, r in rows:
        if header_y is None or yc > header_y + 2:
            break
        for x0, y0, x1, y1, t in r:
            ys |= {int(m.group(1)) for m in YEAR.finditer(t)}
    uniq = sorted(ys)
    return uniq[-2:] if len(uniq) >= 2 else None


CODE_PATTERNS = {"x_hs2": r"^\d{2}$", "m_hs2": r"^\d{2}$", "x_hs": r"^\d{6,10}$", "m_hs": r"^\d{8,10}$",
                 "x_country": r"^[A-Z]{2}$", "m_country": r"^\d{3}$"}
OVERFLOW = re.compile(r"^\*[* ]*\*$")        # a number too wide for its column prints as asterisks


def _place(cols, x1):
    j = min(range(4), key=lambda i: abs(cols[i] - x1))
    return j if abs(cols[j] - x1) <= 25 else None


def parse_page(page, key: str, style: dict | None = None):
    """Records {code, label, values{col: int|None}, csum, ncountries} from one page of a known table, the sums of
    any country rows above the page's first code row (they continue the previous page's last HS line), the two
    years, and an error note.

    A record starts at a row whose left-most text is a code (or a JUMLAH/TOTAL row) and collects the description and
    numbers of the rows below it until the next code; a row whose text starts in the code column without being a
    code (a section heading) ends it. In the import table by commodity and country, the HS line's own row gives its
    totals and the country rows under it are summed apart: where a total prints as asterisks (too wide for its
    column), the country rows' sum stands in for it (parse())."""
    spans = _spans(page)
    rows = _rows(spans)
    num_re = style["num"] if style else NUM
    cols, header_y = _columns(rows, page.rect.height * 0.32, *((style["weight_heads"], style["cont_heads"])
                                                                if style else ()))
    if len(cols) != 4:
        return None, None, None, f"columns {len(cols)}"
    code_re = re.compile(CODE_PATTERNS[key])
    recs, cur, code_x = [], None, None
    lead_sum = {"values": {0: 0, 1: 0, 2: 0, 3: 0}, "n": 0}
    for yc, r in rows:
        if header_y is not None and yc <= header_y + 2:
            continue
        nums = [(x1, t) for x0, y0, x1, y1, t in r
                if x0 > cols[0] - 120 and (num_re.match(t) or OVERFLOW.match(t)) and not YEAR.fullmatch(t)]
        texts = [(x0, t) for x0, y0, x1, y1, t in r
                 if not (x0 > cols[0] - 120 and (num_re.match(t) or OVERFLOW.match(t))) and t != "*"]
        lead = texts[0][1] if texts else ""
        lead_x = texts[0][0] if texts else 999
        upper = " ".join(t for _, t in texts).upper()
        is_total = bool(re.match(r"^(JUMLAH|TOTAL)\b", upper))
        code = None
        if key == "m_country":
            m = re.match(r"^(\d{3})\s+([A-Z]{2})\b", " ".join(t for _, t in texts))
            if m and lead_x < 125:
                code = m.group(2)
        elif lead_x < 125 and code_re.match(lead.replace(" ", "")):
            code = lead.replace(" ", "")
        if code or is_total:
            if code and code_x is None:
                code_x = lead_x
            label = " ".join(t for _, t in texts[1:]) if code else upper
            if key == "m_country":
                label = re.sub(r"^\d{3}\s+[A-Z]{2}\s*", "", " ".join(t for _, t in texts))
            cur = {"code": code or "TOTAL", "label": label, "values": {}, "rows": 0,
                   "csum": {0: 0, 1: 0, 2: 0, 3: 0}, "ncountries": 0}
            recs.append(cur)
            for x1, t in nums:
                j = _place(cols, x1)
                if j is not None:
                    cur["values"].setdefault(j, None if OVERFLOW.match(t) else _num(t))
            continue
        if key == "m_hs":
            country_row = bool(texts) and nums and lead_x > (code_x if code_x is not None else 100) + 20
            if country_row:
                target = cur["csum"] if cur is not None else lead_sum["values"]
                for x1, t in nums:
                    j = _place(cols, x1)
                    if j is not None and not OVERFLOW.match(t):
                        target[j] += _num(t)
                if cur is not None:
                    cur["ncountries"] += 1
                else:
                    lead_sum["n"] += 1
            elif cur is not None and not texts and nums and not cur["values"]:
                for x1, t in nums:              # the HS line's totals on the line below its code
                    j = _place(cols, x1)
                    if j is not None:
                        cur["values"].setdefault(j, None if OVERFLOW.match(t) else _num(t))
            continue
        if cur is None:
            continue
        if texts and code_x is not None and lead_x <= code_x + 4:
            cur = None                          # a section heading in the code column
            continue
        if texts:
            cur["label"] = (cur["label"] + " " + " ".join(t for _, t in texts)).strip()
        for x1, t in nums:
            j = _place(cols, x1)
            if j is not None:
                cur["values"].setdefault(j, None if OVERFLOW.match(t) else _num(t))
        cur["rows"] += 1
    return recs, _years(rows, header_y), lead_sum, None


def parse() -> None:
    import pymupdf
    OUT.mkdir(parents=True, exist_ok=True)
    pubs = {str(b["pub_id"]): b for b in json.loads((RAWB / "publications.json").read_text())}
    files = {k: open(OUT / f"{k}.csv", "w", newline="") for k in KEEP}
    writers = {k: csv.writer(f) for k, f in files.items()}
    for w in writers.values():
        w.writerow(["book", "flow", "book_year", "volume", "page", "code", "label", "year", "netweight_kg",
                    "value_usd", "from_countries"])
    report, labels = {}, {}
    for pdf in sorted((RAWB / "pdf").glob("*.pdf")):
        pub = pubs.get(pdf.stem.split("_")[-1], {})
        doc = pymupdf.open(pdf)
        stat = defaultdict(int)
        pending = []                            # (key, flow, page, years, rec): written once a page is complete
        last_mhs = None                         # the last HS line of the import table (its countries may continue)

        def flush():
            for key, flow, pno, years, rec in pending:
                v = dict(rec["values"])
                filled = []
                if key == "m_hs":
                    for j in range(4):
                        if v.get(j, 0) is None:          # asterisks: the country rows' sum stands in
                            if rec["ncountries"] > 0:
                                v[j] = rec["csum"][j]
                                filled.append(j)
                            else:
                                v.pop(j)
                    stat["m_hs:overflow_cells"] += sum(1 for j in rec["values"] if rec["values"][j] is None)
                    for j in range(4):
                        if rec["values"].get(j) is not None and rec["ncountries"] > 0:
                            stat["m_hs:checked_cells"] += 1
                            stat["m_hs:cells_matching_countries"] += int(rec["values"][j] == rec["csum"][j])
                else:
                    for j in [j for j in v if v[j] is None]:
                        v.pop(j)
                        stat[f"{key}:overflow_cells_unfilled"] += 1
                for yi, (cw, cv) in enumerate(((0, 1), (2, 3))):
                    if cw not in v and cv not in v:
                        continue
                    writers[key].writerow([pdf.stem, flow, pub.get("book_year"), pub.get("volume"), pno, rec["code"],
                                           rec["label"][:160], years[yi], v.get(cw, ""), v.get(cv, ""),
                                           int(cw in filled or cv in filled)])
                stat[f"{key}:rows"] += 1
                if key in ("x_country", "m_country") and rec["code"] != "TOTAL":
                    labels[rec["code"]] = rec["label"][:80]
            pending.clear()

        for pno in range(len(doc)):
            page = doc[pno]
            top = page.get_text("text", clip=pymupdf.Rect(0, 0, page.rect.width, page.rect.height * 0.16))
            key, flow = _table_of(top)
            if key not in KEEP:
                continue
            recs, years, lead, err = parse_page(page, key)
            if err or not years:
                stat[f"{key}:unparsed_pages"] += 1
                continue
            stat[f"{key}:pages"] += 1
            if key == "m_hs":
                if last_mhs is not None and lead["n"]:          # countries continuing the previous page's line
                    for j in range(4):
                        last_mhs["csum"][j] += lead["values"][j]
                    last_mhs["ncountries"] += lead["n"]
                lines = [rec for rec in recs if rec["code"] != "TOTAL"]
                if lines:
                    flush()                                     # every earlier line is complete
                    pending.extend((key, flow, pno + 1, years, rec) for rec in lines)
                    last_mhs = lines[-1]
            else:
                flush()
                last_mhs = None
                pending.extend((key, flow, pno + 1, years, rec) for rec in recs)
                flush()
        flush()
        report[pdf.stem] = dict(stat)
        tc.log(f"  {pdf.stem}: {dict(stat)}")
    for f in files.values():
        f.close()
    with open(OUT / "country_labels.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["iso2", "label"])
        for c, lab in sorted(labels.items()):
            if re.fullmatch(r"[A-Z]{2}", c):
                w.writerow([c, lab])
    tc.write_json(OUT / "parse_report.json", report)
    checks = integrity()
    tc.manifest(OUT, dataset="BPS annual foreign-trade books, summary tables (two years per book)",
                source="BPS publications via WebAPI list/model/publication; Statistik Perdagangan Luar Negeri "
                       "Indonesia, Ekspor and Impor", licence=api.LICENCE, parsed=tc.utc_now(),
                books=[{k: pubs[p.stem.split('_')[-1]].get(k) for k in ("title", "rl_date", "size", "pub_id")}
                       for p in sorted((RAWB / "pdf").glob("*.pdf")) if p.stem.split('_')[-1] in pubs],
                pdf_sha256={p.name: tc.sha256_file(p) for p in sorted((RAWB / "pdf").glob("*.pdf"))},
                integrity=checks)


# ── the 2014 export book (spec Amendment 6) ─────────────────────────────────────────────────────────────────────
# Downloaded with the other books on 29 October 2026 (download(), BPS WebAPI publication list), but parse() read none
# of its tables: its fonts drop some letters from the text layer ("TABLE . EXPORT BY S DI ITS", "NET EI HT (K )"), so
# neither the English table titles nor the WEIGHT headers are found, and it prints thousands with commas. add_book()
# reads this one book with parse_page() and three readings of its own (the Indonesian titles as they survive, the weight
# headers as they survive, comma thousands); every other book stays as parse() read it. The book is used only where it
# passes the reader's check against its own printed totals (tr_bps_data.verification), as every book is.
GLYPH_BOOKS = {
    "X2014": {"titles": (("x_hs2", "X", r"EKSPOR MENURUT KODE HS 2 DI"), ("x_hs", "X", r"EKSPOR MENURUT KODE HS 6 DI")),
              "weight_heads": ("NET EI",),     # "NET WEIGHT" without its W and G
              "cont_heads": ("HT", "(K", "HT (K", ")"),   # the rest of "NET WEIGHT (KG)", in this book's two layouts
              "num": re.compile(r"^-?\d{1,3}(?:,\d{3})*$|^-$")},
}
X_KEYS = ("x_country", "x_hs2", "x_hs")


def read_glyph_book(pdf: Path, style: dict, pub: dict):
    """Rows of the export tables of one GLYPH_BOOKS book, as parse() writes them, and the page counts."""
    import pymupdf
    doc = pymupdf.open(pdf)
    rows, stat, labels = {k: [] for k in X_KEYS}, defaultdict(int), {}
    for pno in range(len(doc)):
        page = doc[pno]
        top = page.get_text("text", clip=pymupdf.Rect(0, 0, page.rect.width, page.rect.height * 0.16))
        key, flow = _table_of(top, style["titles"])
        if key not in X_KEYS:
            continue
        recs, years, lead, err = parse_page(page, key, style)
        if err or not years:
            stat[f"{key}:unparsed_pages"] += 1
            continue
        stat[f"{key}:pages"] += 1
        for rec in recs:
            v = dict(rec["values"])
            for j in [j for j in v if v[j] is None]:
                v.pop(j)
                stat[f"{key}:overflow_cells_unfilled"] += 1
            for yi, (cw, cv) in enumerate(((0, 1), (2, 3))):
                if cw not in v and cv not in v:
                    continue
                rows[key].append([pdf.stem, flow, pub.get("book_year"), pub.get("volume"), pno + 1, rec["code"],
                                  rec["label"][:160], years[yi], v.get(cw, ""), v.get(cv, ""), 0])
            stat[f"{key}:rows"] += 1
            if key == "x_country" and rec["code"] != "TOTAL":
                labels[rec["code"]] = rec["label"][:80]
    return rows, dict(stat), labels


def add_book(prefix: str = "X2014") -> dict:
    """Read the GLYPH_BOOKS book into the export tables (its earlier rows, if any, replaced), check every book again
    (integrity) and record the book in the manifest. Logs counts only, never a value."""
    style = GLYPH_BOOKS[prefix]
    pubs = {str(b["pub_id"]): b for b in json.loads((RAWB / "publications.json").read_text())}
    pdfs = sorted((RAWB / "pdf").glob(f"{prefix}_v1_*.pdf"))
    if len(pdfs) != 1:
        raise SystemExit(f"expected one {prefix} volume I PDF, found {len(pdfs)}")
    pdf = pdfs[0]
    pub = pubs[pdf.stem.split("_")[-1]]
    rows, stat, labels = read_glyph_book(pdf, style, pub)
    for key in X_KEYS:
        p = OUT / f"{key}.csv"
        old = list(csv.reader(open(p, newline="")))
        keep = [r for r in old[1:] if r[0] != pdf.stem]
        with open(p, "w", newline="") as f:
            w = csv.writer(f)
            w.writerow(old[0])
            w.writerows(keep + rows[key])
    lab = OUT / "country_labels.csv"
    have = {r["iso2"]: r["label"] for r in csv.DictReader(open(lab))}
    for c, t in labels.items():
        if re.fullmatch(r"[A-Z]{2}", c) and c not in have:
            have[c] = t
    with open(lab, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["iso2", "label"])
        for c, t in sorted(have.items()):
            w.writerow([c, t])
    rep_p = OUT / "parse_report.json"
    report = json.loads(rep_p.read_text())
    report[pdf.stem] = stat
    tc.write_json(rep_p, report)
    checks = integrity()
    m = tc.read_json(OUT / "manifest.json")
    for k in ("files", "written"):
        m.pop(k, None)
    added = [a for a in m.get("added_books", []) if a.get("pdf") != pdf.name]
    added.append({
        "pdf": pdf.name, "title": pub.get("title"), "pub_id": pub.get("pub_id"), "rl_date": pub.get("rl_date"),
        "size": pub.get("size"), "sha256": tc.sha256_file(pdf),
        "fetched": "downloaded on 2026-10-29 with the other books by download(): BPS WebAPI publication list "
                   "(list/model/publication, keyword search), the list's own download link (raw/bps_books/"
                   "publications.json; the link carries a token and stays in raw/)",
        "read": tc.utc_now(), "why": "spec Amendment 6 (1 December 2026): the 2014 export book is added to the records",
        "how": "add_book(): parse_page() with this book's three readings (GLYPH_BOOKS): the Indonesian titles as they "
               "survive its fonts, the weight headers as they survive, comma thousands",
        "pages_and_rows": stat,
        "integrity": {k: v for k, v in checks.items() if k.startswith(prefix + " ")}})
    m["added_books"] = added
    m["integrity"] = checks
    tc.manifest(OUT, **m)
    tc.log(f"  {pdf.stem}: {stat}; integrity: {[(k, v) for k, v in checks.items() if k.startswith(prefix + ' ')]}")
    return {"stat": stat, "integrity": {k: v for k, v in checks.items() if k.startswith(prefix + " ")}}


def integrity() -> dict:
    """Structure only: do the code rows add up to the chapter rows, and the chapters to the total? Counts, no values."""
    def load(k):
        rows = defaultdict(dict)
        p = OUT / f"{k}.csv"
        if not p.exists():
            return rows
        for r in csv.DictReader(open(p)):
            if r["value_usd"] != "":
                rows[(r["book"].rsplit("_", 2)[0], int(r["year"]))][r["code"]] = int(r["value_usd"])
        return rows
    out = {}
    for flow, k_code, k_ch in (("X", "x_hs", "x_hs2"), ("M", "m_hs", "m_hs2")):
        codes, chaps = load(k_code), load(k_ch)
        for key in sorted(set(codes) & set(chaps)):
            agg = defaultdict(int)
            for c, v in codes[key].items():
                if c != "TOTAL":
                    agg[c[:2]] += v
            ch = {c: v for c, v in chaps[key].items() if c != "TOTAL"}
            both = [c for c in ch if c in agg]
            ok = sum(1 for c in both if abs(agg[c] - ch[c]) <= max(1, 0.001 * abs(ch[c])))
            tot = chaps[key].get("TOTAL")
            out[f"{key[0]} {key[1]}"] = {"chapters": len(ch), "chapters_with_codes": len(both),
                                         "chapters_matching_their_codes": ok,
                                         "chapters_sum_to_total": (abs(sum(ch.values()) - tot) <= max(1, 1e-4 * tot))
                                         if tot else None}
    return out


if __name__ == "__main__":
    steps = sys.argv[1:] or ["all"]
    if steps == ["all"]:
        steps = ["download", "parse"]
    for s in steps:
        tc.log(f"bps_books {s}")
        {"list": list_books, "download": download, "parse": parse, "integrity": lambda: tc.log(integrity()),
         "add2014": lambda: add_book("X2014")}[s]()
