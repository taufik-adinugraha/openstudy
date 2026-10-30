"""SKDR weekly reports: list, download, read the province tables, OCR image pages, G-5 (spec "Health records",
G-5, "Operations" step 4). Run on the VM by hh_vm.py; the counts go to data/unread/skdr/ and nobody opens them until
the smoke weeks, pre-season tests and placebo lists are written (spec "The order matters"). This module prints only
'pass' or 'fail' per report and table, never a count.

Kept fields: ISPA, acute diarrhoea (diare akut) and animal bites (GHPR), by province, and each table's national total
(the 'Distribusi Penyakit Tertinggi di Indonesia' bars). Report Mn carries year-to-date counts to data week n-1; the
data week and its dates come from the report's own line 'Data s.d M45 (2 s.d. 8 November 2025)'.

Reading a table: a province page is a bar chart, so pdftotext's layout text separates labels from values. Word boxes
(pdftotext -bbox-layout; tesseract TSV for image pages, Indonesian) pair each province label with the number on its
own row, left of the trend chart. G-5: the province values must add up to the printed national total within 1%; a
failing table is read once more by the other route (OCR if text was read first, text if OCR), then dropped.
"""
from __future__ import annotations

import math
import re
import subprocess
import xml.etree.ElementTree as ET
from pathlib import Path

import hh_common as c
from hh_gates import g5_table

LISTING = "https://surveilans.kemkes.go.id/publikasi"
REPORT_RE = re.compile(r"laporan-mingguan-[a-z\-]*?m(\d{1,2})-(\d{4})\.(pdf|pptx)$", re.I)
FIELDS = {"ispa": ("Kasus ISPA", "ISPA"),
          "diare_akut": ("Kasus Diare Akut", "Diare Akut"),
          "ghpr": ("Kasus Gigitan Hewan Penular Rabies", "Gigitan Hewan Penular Rabies")}
MONTHS = {m: i for i, m in enumerate(("januari", "februari", "maret", "april", "mei", "juni", "juli", "agustus",
                                       "september", "oktober", "november", "desember"), 1)}
# SKDR labels (spaces removed, upper case) -> BPS province codes; the reports count 38 provinces
LABELS = {"ACEH": "11", "SUMATERAUTARA": "12", "SUMATERABARAT": "13", "RIAU": "14", "JAMBI": "15",
          "SUMATERASELATAN": "16", "BENGKULU": "17", "LAMPUNG": "18", "BANGKABELITUNG": "19",
          "KEPULAUANBANGKABELITUNG": "19", "KEPULAUANRIAU": "21", "JAKARTA": "31", "DKIJAKARTA": "31",
          "JAWABARAT": "32", "JAWATENGAH": "33", "DIYOGYAKARTA": "34", "DAERAHISTIMEWAYOGYAKARTA": "34",
          "JAWATIMUR": "35", "BANTEN": "36", "BALI": "51", "NUSATENGGARABARAT": "52", "NUSATENGGARATIMUR": "53",
          "KALIMANTANBARAT": "61", "KALIMANTANTENGAH": "62", "KALIMANTANSELATAN": "63", "KALIMANTANTIMUR": "64",
          "KALIMANTANUTARA": "65", "SULAWESIUTARA": "71", "SULAWESITENGAH": "72", "SULAWESISELATAN": "73",
          "SULAWESITENGGARA": "74", "GORONTALO": "75", "SULAWESIBARAT": "76", "MALUKU": "81", "MALUKUUTARA": "82",
          "PAPUABARAT": "91", "PAPUABARATDAYA": "92", "PAPUA": "94", "PAPUASELATAN": "95", "PAPUATENGAH": "96",
          "PAPUAPEGUNUNGAN": "97"}
NUM_RE = re.compile(r"^\d{1,3}(?:[.,]\d{3})*$|^\d+$")


def to_int(s: str) -> int | None:
    s = s.strip()
    if not NUM_RE.match(s):
        return None
    return int(s.replace(",", "").replace(".", ""))


# ── words with boxes ────────────────────────────────────────────────────────────────────────────────────────
def pdf_page_count(pdf: Path) -> int:
    out = subprocess.run(["pdfinfo", str(pdf)], capture_output=True, text=True).stdout
    m = re.search(r"Pages:\s+(\d+)", out)
    return int(m.group(1)) if m else 0


def pdf_words(pdf: Path, page: int) -> tuple[list[dict], float]:
    """Words of one page with boxes (pdftotext -bbox-layout); returns (words, page width)."""
    xml = subprocess.run(["pdftotext", "-bbox-layout", "-f", str(page), "-l", str(page), str(pdf), "-"],
                         capture_output=True, text=True).stdout
    xml = re.sub(r"<!DOCTYPE[^>]*>", "", xml)
    root = ET.fromstring(xml)
    words, width = [], 0.0
    for el in root.iter():
        tag = el.tag.split("}")[-1]
        if tag == "page":
            width = float(el.get("width", 0))
        if tag == "word" and (el.text or "").strip():
            words.append({"text": el.text.strip(), "x0": float(el.get("xMin")), "x1": float(el.get("xMax")),
                          "y0": float(el.get("yMin")), "y1": float(el.get("yMax"))})
    return words, width


def ocr_words(pdf: Path, page: int, tmp: Path, dpi: int = 300) -> tuple[list[dict], float]:
    """Words of a page image (pdftoppm, then tesseract TSV, Indonesian)."""
    png = tmp / f"p{page}"
    subprocess.run(["pdftoppm", "-r", str(dpi), "-f", str(page), "-l", str(page), "-png", "-singlefile", str(pdf),
                    str(png)], check=True, capture_output=True)
    tsv = subprocess.run(["tesseract", f"{png}.png", "stdout", "-l", "ind", "--psm", "11", "tsv"],
                         capture_output=True, text=True).stdout
    Path(f"{png}.png").unlink(missing_ok=True)
    words, width = [], 0.0
    for line in tsv.splitlines()[1:]:
        x = line.split("\t")
        if len(x) < 12:
            continue
        if x[0] == "1":
            width = float(x[8])
        if x[11].strip() and float(x[10]) > 0:
            left, top, w, h = (float(v) for v in x[6:10])
            words.append({"text": x[11].strip(), "x0": left, "x1": left + w, "y0": top, "y1": top + h})
    return words, width


# ── reading a table from words ───────────────────────────────────────────────────────────────────────────────
def lines_of(words: list[dict], tol: float = 0.6) -> list[list[dict]]:
    """Group words into rows by the vertical centre (within tol x the median word height)."""
    if not words:
        return []
    hs = sorted(w["y1"] - w["y0"] for w in words)
    h = hs[len(hs) // 2] or 1.0
    rows: list[list[dict]] = []
    for w in sorted(words, key=lambda w: ((w["y0"] + w["y1"]) / 2, w["x0"])):
        yc = (w["y0"] + w["y1"]) / 2
        if rows and abs(yc - rows[-1][0]["_yc"]) <= tol * h:
            rows[-1].append({**w, "_yc": rows[-1][0]["_yc"]})
        else:
            rows.append([{**w, "_yc": yc}])
    return [sorted(r, key=lambda w: w["x0"]) for r in rows]


def province_values(words: list[dict], width: float, chart_share: float = 0.55) -> dict[str, int]:
    """For each row whose letters form a province label (spaces removed), the first number right of the label and
    left of the trend chart (x below chart_share of the page width)."""
    out: dict[str, int] = {}
    for row in lines_of([w for w in words if w["x0"] < chart_share * width]):
        label, num = "", None
        for w in row:
            v = to_int(w["text"])
            if v is None and re.fullmatch(r"[A-Za-z.\-]+", w["text"]):
                if num is None:
                    label += w["text"].upper().replace(".", "").replace("-", "")
            elif v is not None and label:
                num = v
                break
        code = LABELS.get(label)
        if code and num is not None and code not in out:
            out[code] = num
    return out


def national_total(words: list[dict], label: str) -> int | None:
    """The bar value beside a disease's label on the national summary page."""
    key = label.upper().replace(" ", "")
    for row in lines_of(words):
        text = "".join(w["text"].upper() for w in row if to_int(w["text"]) is None)
        if text.startswith(key):
            nums = [to_int(w["text"]) for w in row if to_int(w["text"]) is not None]
            if nums:
                return nums[0]
    return None


def data_week(text: str) -> dict | None:
    """'Data s.d M45 (2 s.d. 8 November 2025)' -> week 45 and its first and last days."""
    m = re.search(r"Data s\.d\.? M(\d{1,2})\s*\((\d{1,2})\s*(\w+)?\s*s\.d\.?\s*(\d{1,2})\s+(\w+)\s+(\d{4})\)", text)
    if not m:
        return None
    w, d0, mon0, d1, mon1, y = m.groups()
    mo1 = MONTHS.get(mon1.lower())
    mo0 = MONTHS.get((mon0 or mon1).lower(), mo1)
    if not mo1:
        return None
    from datetime import date
    end = date(int(y), mo1, int(d1))
    start_year = int(y) - (1 if mo0 > mo1 else 0)
    return {"week": int(w), "start": date(start_year, mo0, int(d0)), "end": end}


def find_pages(pdf: Path) -> dict:
    """Pages of the national summary and of each field's province chart, from the page text."""
    pages = {}
    for p in range(1, pdf_page_count(pdf) + 1):
        t = subprocess.run(["pdftotext", "-f", str(p), "-l", str(p), str(pdf), "-"], capture_output=True,
                           text=True).stdout
        flat = " ".join(t.split())
        if "Distribusi Penyakit Tertinggi" in flat and "summary" not in pages:
            pages["summary"] = p
        for f, (head, _) in FIELDS.items():
            if f not in pages and head in flat and "Berdasarkan Provinsi" in flat:
                pages[f] = p
        if "data_week" not in pages:
            dw = data_week(flat)
            if dw:
                pages["data_week"] = dw
    return pages


def read_report(pdf: Path, tmp: Path, route: str = "text") -> dict:
    """{field: {'provinces': {code: count}, 'national': n}} by one route ('text' or 'ocr'), plus the data week."""
    pages = find_pages(pdf)
    out = {"data_week": pages.get("data_week"), "route": route, "tables": {}}
    summ = None
    if "summary" in pages:
        summ = pdf_words(pdf, pages["summary"])[0] if route == "text" else ocr_words(pdf, pages["summary"], tmp)[0]
    for f, (_, nat_label) in FIELDS.items():
        if f not in pages:
            out["tables"][f] = {"provinces": {}, "national": None, "page": None}
            continue
        words, width = (pdf_words(pdf, pages[f]) if route == "text" else ocr_words(pdf, pages[f], tmp))
        if route == "text" and len(province_values(words, width)) < 5:
            words, width = ocr_words(pdf, pages[f], tmp)               # an image chart: no text layer
            out.setdefault("ocr_pages", []).append(pages[f])
        out["tables"][f] = {"provinces": province_values(words, width),
                            "national": national_total(summ, nat_label) if summ else None, "page": pages[f]}
    return out


def g5_report(pdf: Path, tmp: Path) -> dict:
    """G-5 for one report: each table passes or is read again once by the other route, then dropped. Returns the
    tables that passed (counts) and the pass/fail lines (no counts)."""
    first = read_report(pdf, tmp, "text")
    result = {"data_week": first["data_week"], "tables": {}, "verdicts": {}}
    second = None
    for f in FIELDS:
        t = first["tables"][f]
        if g5_table(t["provinces"], t["national"] if t["national"] is not None else math.nan):
            result["tables"][f] = t
            result["verdicts"][f] = "pass"
            continue
        if second is None:
            second = read_report(pdf, tmp, "ocr")
        t2 = second["tables"][f]
        if g5_table(t2["provinces"], t2["national"] if t2["national"] is not None else math.nan):
            result["tables"][f] = t2
            result["verdicts"][f] = "pass (read again)"
        else:
            result["verdicts"][f] = "fail (dropped)"
    return result


def list_reports(html: str) -> list[tuple[int, int, str]]:
    """(year, report number, URL) of the weekly reports linked from the publications page."""
    out = set()
    for href in re.findall(r'href="([^"]+\.(?:pdf|pptx))"', html, re.I):
        m = REPORT_RE.search(href)
        if m:
            url = href if href.startswith("http") else "https://surveilans.kemkes.go.id/" + href.lstrip("/")
            out.add((int(m.group(2)), int(m.group(1)), url))
    return sorted(out)
