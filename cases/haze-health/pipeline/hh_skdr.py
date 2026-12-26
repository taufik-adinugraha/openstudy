"""SKDR weekly reports: list, download, read the province tables, OCR image pages, G-5 (spec "Health records",
G-5, "Operations" step 4). Run on the VM by hh_vm.py; the counts go to data/unread/skdr/ and nobody opens them until
the smoke weeks, pre-season tests and placebo lists are written (spec "The order matters"). This module prints only
'pass' or 'fail' per report and table, never a count.

Kept fields: ISPA, acute diarrhoea (diare akut) and animal bites (GHPR), by province, and each table's national total
(the 'Distribusi Penyakit Tertinggi di Indonesia' bars). Report Mn carries year-to-date counts to data week n-1; the
data week and its dates come from the report's own lines, never from its label.

Reading a table: a province page is a bar chart, so pdftotext's layout text separates labels from values. Word boxes
(pdftotext -bbox-layout) pair each province label with the number on its own row, left of the trend chart. G-5: the
province values must add up to the printed national total within 1%; a failing table is read once more, from the
charts' pictures (Amendment 5: digit shapes for a province chart, OCR for the summary chart's totals), then dropped.
Each table keeps the data week its own chart prints, which is what places it in the year (hh_score.year_to_date).
"""
from __future__ import annotations

import difflib
import math
import re
import subprocess
from collections import Counter
import xml.etree.ElementTree as ET
from pathlib import Path

import hh_common as c
import hh_skdr_picture as pic
from hh_gates import g5_table

LISTING = "https://surveilans.kemkes.go.id/publikasi"
REPORT_RE = re.compile(r"laporan-mingguan-[a-z\-]*?m(\d{1,2})-(\d{4})\.(pdf|pptx)$", re.I)
FIELDS = {"ispa": ("Kasus ISPA", "ISPA"),
          "diare_akut": ("Kasus Diare Akut", "Diare Akut"),
          "ghpr": ("Kasus Gigitan Hewan Penular Rabies", "Gigitan Hewan Penular Rabies")}
# the summary chart's bars, so that a picture's label is matched against all of them and not only the three kept
SUMMARY = {"ispa": "ISPA", "diare_akut": "Diare Akut", "ghpr": "Gigitan Hewan Penular Rabies",
           "ili": "ILI (Penyakit Serupa Influenza)", "typhoid": "Suspek Demam Tifoid", "dengue": "Suspek Dengue",
           "pneumonia": "Pnemonia", "malaria": "Malaria Konfirmasi", "dysentery": "Diare Berdarah/ Disentri",
           "measles": "Suspek Campak", "chikungunya": "Suspek Chikungunya", "jaundice": "Sindrom Jaundice Akut",
           "hfmd": "Suspek HFMD", "meningitis": "Suspek Meningitis/Encephalitis", "covid": "Covid-19 Konfirmasi",
           "afp": "Acute Flacid Paralysis (AFP)", "leptospirosis": "Suspek Leptospirosis", "pertussis": "Suspek Pertusis",
           "tetanus": "Suspek Tetanus", "diphtheria": "Kasus Observasi Difteri", "cholera": "Suspek Kolera"}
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


# ── picture pages (Amendment 5) ─────────────────────────────────────────────────────────────────────────────
# Many reports paste the charts as pictures at 150 dpi. A province chart is read by hh_skdr_picture (digit shapes, not
# OCR). The national totals on the summary chart are drawn larger and are read by OCR here: labels are matched to the
# closed list of that chart's bars (never guessed when two are close), and a total counts only when at least two of
# five OCR settings, and more than read any other number, agree. G-5 then decides, unchanged.
OCR_SETTINGS = ((450, 6), (600, 6), (600, 4), (450, 11), (600, 11))      # (dpi, tesseract page mode)
LEFT_CHART = (0.0, 0.20, 0.42, 0.955)                                     # x0, y0, x1, y1 as shares of the page
VALUE_RE = re.compile(r"^\d{1,3}(?:[.,]\d{3})+$|^\d{1,3}$")
BIG_RE = re.compile(r"^\d{1,3}(?:[.,]\d{3})+$")
NAME_MIN, NAME_MARGIN = 0.80, 0.04


def page_size(pdf: Path) -> tuple[float, float]:
    m = re.search(r"Page size:\s+([\d.]+) x ([\d.]+)", subprocess.run(["pdfinfo", str(pdf)], capture_output=True,
                                                                     text=True).stdout)
    return float(m.group(1)), float(m.group(2))


def ocr_language() -> str:
    """Indonesian where tesseract has it (the VM), English elsewhere: the labels are matched to a closed list."""
    langs = subprocess.run(["tesseract", "--list-langs"], capture_output=True, text=True).stdout.split()
    return "ind" if "ind" in langs else "eng"


def ocr_box(pdf: Path, page: int, tmp: Path, dpi: int, psm: int, box=LEFT_CHART) -> list[dict]:
    """Words of a part of a page (box as shares of the page), with their boxes in page points."""
    wd, ht = page_size(pdf)
    k = dpi / 72.0
    x0, y0, x1, y1 = box[0] * wd, box[1] * ht, box[2] * wd, box[3] * ht
    png = tmp / f"box{page}_{dpi}_{psm}"
    subprocess.run(["pdftoppm", "-r", str(dpi), "-gray", "-f", str(page), "-l", str(page), "-x", str(int(x0 * k)),
                    "-y", str(int(y0 * k)), "-W", str(int((x1 - x0) * k)), "-H", str(int((y1 - y0) * k)), "-png",
                    "-singlefile", str(pdf), str(png)], check=True, capture_output=True)
    tsv = subprocess.run(["tesseract", f"{png}.png", "stdout", "-l", ocr_language(), "--dpi", str(dpi), "--psm", str(psm),
                          "tsv"], capture_output=True, text=True).stdout
    Path(f"{png}.png").unlink(missing_ok=True)
    out = []
    for line in tsv.splitlines()[1:]:
        x = line.split("\t")
        if len(x) >= 12 and x[11].strip() and float(x[10]) > 0:
            left, top, w, h = (float(v) / k for v in x[6:10])
            out.append({"text": x[11].strip(), "x0": x0 + left, "x1": x0 + left + w, "y0": y0 + top,
                        "y1": y0 + top + h})
    return out


def match_name(text: str, names: dict[str, str]) -> tuple[str | None, float]:
    """The name of a closed list closest to an OCR text, as its code; None when nothing is close enough or another
    code is nearly as close."""
    t = re.sub(r"[^A-Z]", "", text.upper())
    if len(t) < 4:
        return None, 0.0
    best: dict[str, float] = {}
    for name, code in names.items():
        r = difflib.SequenceMatcher(None, t, name, autojunk=False).ratio()
        best[code] = max(best.get(code, 0.0), r)
    (c1, r1), (_, r2) = sorted(best.items(), key=lambda z: -z[1])[:2] if len(best) > 1 else (*best.items(), ("", 0.0))
    return (c1, r1) if r1 == 1.0 or (r1 >= NAME_MIN and r1 - r2 >= NAME_MARGIN) else (None, r1)


def rows_of_names(words: list[dict], names: dict[str, str], value_re=VALUE_RE) -> dict[str, tuple[float, int]]:
    """code -> (the row's height on the page, the first value right of the name). A code claimed by two rows keeps the
    better match; a tie is dropped."""
    found: dict[str, list] = {}
    for row in lines_of(words):
        text, best = "", (None, 0.0, None)
        for i, w in enumerate(row):
            if not re.search(r"[A-Za-z]", w["text"]):
                continue
            text += w["text"]
            code, r = match_name(text, names)
            if code and r > best[1]:
                best = (code, r, i)
        if not best[0]:
            continue
        for w in row[best[2] + 1:]:
            t = re.sub(r"^[^\d]+|[^\d]+$", "", w["text"])
            if value_re.match(t):
                yc = (row[0]["y0"] + row[0]["y1"]) / 2
                found.setdefault(best[0], []).append((best[1], yc, to_int(t)))
                break
    out = {}
    for code, hits in found.items():
        hits.sort(key=lambda z: -z[0])
        if len(hits) == 1 or hits[0][0] > hits[1][0]:
            out[code] = (hits[0][1], hits[0][2])
    return out


def agreed(readings: list[dict[str, tuple[float, int]]]) -> dict[str, tuple[float, int]]:
    """A value read the same by at least two settings, and by more settings than any other value."""
    out = {}
    for code in {k for r in readings for k in r}:
        votes = Counter(r[code][1] for r in readings if code in r).most_common(2)
        if votes[0][1] >= 2 and (len(votes) == 1 or votes[0][1] > votes[1][1]):
            ys = [r[code][0] for r in readings if code in r and r[code][1] == votes[0][0]]
            out[code] = (sum(ys) / len(ys), votes[0][0])
    return out


def picture_totals(pdf: Path, page: int, tmp: Path) -> dict[str, int]:
    """National totals from the summary chart when it is a picture: field -> value (always above 999 by week 4, so a
    value without a thousands separator is not one)."""
    names = {re.sub(r"[^A-Z]", "", lab.upper()): f for f, lab in SUMMARY.items()}
    got = agreed([rows_of_names(ocr_box(pdf, page, tmp, dpi, psm), names, BIG_RE) for dpi, psm in OCR_SETTINGS])
    return {f: v for f, (_, v) in got.items()}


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


def chart_week(text: str) -> dict | None:
    """The data week a chart prints under itself: 'Data ... s.d M24 Tahun 2025. Sumber: SKDR Tanggal 21 Juni 2025'."""
    m = re.search(r"s\.d\.?\s*M\s?(\d{1,2})\s+Tahun\s+(\d{4})", text)
    return {"year": int(m.group(2)), "week": int(m.group(1))} if m else None


def find_pages(pdf: Path) -> dict:
    """Pages of the national summary and of each field's province chart, from the page text, with the data week each
    province chart prints."""
    pages = {"chart_week": {}}
    for p in range(1, pdf_page_count(pdf) + 1):
        t = subprocess.run(["pdftotext", "-f", str(p), "-l", str(p), str(pdf), "-"], capture_output=True,
                           text=True).stdout
        flat = " ".join(t.split())
        if "Distribusi Penyakit Tertinggi" in flat and "summary" not in pages:
            pages["summary"] = p
        for f, (head, _) in FIELDS.items():
            if f not in pages and head in flat and "Berdasarkan Provinsi" in flat:
                pages[f] = p
                pages["chart_week"][f] = chart_week(flat)
        if "data_week" not in pages:
            dw = data_week(flat)
            if dw:
                pages["data_week"] = dw
    return pages


def read_report(pdf: Path, tmp: Path, route: str = "text") -> dict:
    """{field: {'provinces': {code: count}, 'national': n, 'week': {...}}} by one route, plus the report's data week.
    'text' reads the page's own words. 'picture' (Amendment 5) is the second reading: a province chart without words is
    read from its picture, and the national totals from the summary chart as it is drawn on the page."""
    pages = find_pages(pdf)
    out = {"data_week": pages.get("data_week"), "route": route, "tables": {}}
    summ = pdf_words(pdf, pages["summary"])[0] if "summary" in pages else []
    drawn = picture_totals(pdf, pages["summary"], tmp) if route == "picture" and "summary" in pages else {}
    for f, (_, nat_label) in FIELDS.items():
        if f not in pages:
            out["tables"][f] = {"provinces": {}, "national": None, "page": None, "week": None, "why": "no page"}
            continue
        t = {"provinces": province_values(*pdf_words(pdf, pages[f])), "national": national_total(summ, nat_label),
             "page": pages[f], "week": pages["chart_week"].get(f), "why": ""}
        if route == "picture":
            if len(t["provinces"]) < 5:
                t["provinces"], t["why"] = pic.picture_provinces(pdf, pages[f], LABELS, tmp)
            if f in drawn:
                t["national"] = drawn[f]
        out["tables"][f] = t
    return out


def g5_report(pdf: Path, tmp: Path) -> dict:
    """G-5 for one report: each table passes or is read again once (Amendment 5: from the pictures), then dropped.
    Returns the tables that passed (counts), the pass/fail lines and each chart's data week (no counts)."""
    first = read_report(pdf, tmp, "text")
    result = {"data_week": first["data_week"], "tables": {}, "verdicts": {}, "weeks": {}}
    second = None
    for f in FIELDS:
        t = first["tables"][f]
        result["weeks"][f] = t.get("week")
        if g5_table(t["provinces"], t["national"] if t["national"] is not None else math.nan):
            result["tables"][f] = t
            result["verdicts"][f] = "pass"
            continue
        if second is None:
            second = read_report(pdf, tmp, "picture")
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
