"""Track SHADOW, series 3 (cement): national cement consumption as reported in Indocement's annual reports.

Why this route: the cement association (ASI, renamed Asperssi in December 2025) publishes no long series
online; its Indonesia Cement Statistics 2024 and 2025 cover 2019-2025 only. Indocement's annual reports
(every year since 1989, on indocement.co.id) state the national consumption figure of the year and of
the year before, citing the association. Each report is downloaded, its text scanned for sentences that
state national consumption or demand in tonnes, the sentences are saved verbatim to
data/revamp/raw/shadow/cement/intp/quotes.json, and the PDF is deleted (disk budget).

The figure for each year is then picked by hand from those verbatim sentences (see the series builder),
reading the report of that year (which states year t and t-1 together, one vintage).

Usage: python3 -I revamp_shadow_cement_ar.py [--broad] [year ...]
"""

from __future__ import annotations

import json
import re
import sys
import time
import urllib.request
from pathlib import Path

import pypdfium2 as pdfium

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data" / "revamp" / "raw" / "shadow" / "cement" / "intp"
UA = {"User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) "
                    "Chrome/126.0 Safari/537.36"}
BASE = "https://www.indocement.co.id/media/post/"
NAMES = {2000: "2000-indonesia-compressed.pdf", 2022: "2022-laporan-tahunan-intp-h-v3.pdf",
         2025: "ar-2025-lowquality-publish-final.pdf"}
PAT = re.compile(
    r"[^.]{0,260}(konsumsi semen|permintaan semen|penjualan semen domestik|penjualan semen dalam negeri|"
    r"pasar semen domestik|domestic cement (consumption|demand|sales|market)|cement consumption|"
    r"cement demand|national (cement )?(consumption|demand))[^.]{0,320}", re.I)
# second pass (years the first pattern missed): any sentence with tonnes and a national/market keyword,
# and any sentence stating a growth rate of national consumption/demand/market.
BROAD = re.compile(r"[^.]{0,300}(juta ton|million ton|mio ton)[^.]{0,300}", re.I)
KEY = re.compile(r"nasional|national|domestik|domestic|dalam negeri|Indonesia|ASI\b|Asosiasi|Association|"
                 r"pasar|market|permintaan|demand|konsumsi|consumption|kebutuhan", re.I)
GROW = re.compile(r"[^.]{0,200}(konsumsi|permintaan|kebutuhan|pasar|demand|consumption|market)[^.]{0,160}"
                  r"(tumbuh|naik|turun|meningkat|menurun|grew|growth|increase|decrease|decline|rose|fell|"
                  r"contract)[^.]{0,80}\d+[,.]?\d*\s?(%|persen|percent)[^.]{0,120}", re.I)
NUM = re.compile(r"\d+[,.]\d+\s*(juta ton|million ton|mio ton|Mt)|\d{2},\d\s*(juta|million)", re.I)


def one(year: int, broad: bool = False) -> dict:
    name = NAMES.get(year, f"annual-report-indocement-{year}.pdf")
    url = BASE + name
    dest = OUT / f"ar{year}.pdf"
    for attempt in range(3):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=600) as r:
                dest.write_bytes(r.read())
            break
        except Exception as e:  # retry, then record the failure
            err = type(e).__name__
            time.sleep(10)
    else:
        return {"year": year, "url": url, "error": err}
    hits = []
    if not dest.read_bytes()[:5].startswith(b"%PDF"):
        dest.unlink()
        return {"year": year, "url": url, "error": "not a PDF"}
    try:
        pdf = pdfium.PdfDocument(str(dest))
        for i in range(len(pdf)):
            t = re.sub(r"\s+", " ", pdf[i].get_textpage().get_text_range())
            if broad:
                for m in list(BROAD.finditer(t)) + list(GROW.finditer(t)):
                    s = m.group(0).strip()
                    if KEY.search(s) and re.search(r"semen|cement", s, re.I):
                        hits.append({"page": i + 1, "text": s[:800]})
            else:
                for m in PAT.finditer(t):
                    s = m.group(0).strip()
                    if NUM.search(s):
                        hits.append({"page": i + 1, "text": s[:700]})
        n = len(pdf)
        pdf.close()
    except pdfium.PdfiumError as e:
        n, hits = 0, [{"page": 0, "text": f"unreadable: {e}"}]
    finally:
        size = dest.stat().st_size
        dest.unlink()
    return {"year": year, "url": url, "bytes": size, "pages": n, "hits": hits}


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    broad = "--broad" in sys.argv
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    years = [int(a) for a in args] if args else list(range(2001, 2026))
    qf = OUT / ("quotes_broad.json" if broad else "quotes.json")
    done = json.loads(qf.read_text()) if qf.exists() else {}
    for y in years:
        if str(y) in done and "error" not in done[str(y)]:
            continue
        rec = one(y, broad)
        done[str(y)] = rec
        qf.write_text(json.dumps(done, ensure_ascii=False, indent=1))
        print(y, rec.get("bytes"), len(rec.get("hits", [])), rec.get("error", ""), flush=True)
        time.sleep(2)


if __name__ == "__main__":
    main()
