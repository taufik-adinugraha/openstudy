"""Viet Nam's public crop-progress reports, 2024-2026: fetched, turned to text, stage areas read.

  ppd       The Department of Crop Production and Plant Protection's weekly report
            ("Tinh hinh SXTT & BVTV 7 ngay", ppd.gov.vn). The listing is an ASP.NET pager (POST
            the page's hidden fields with __EVENTTARGET = the pager). Each item links one .doc or
            .docx. Until mid-2025 they are pest bulletins whose section "Cac tinh Nam Bo" (the
            South East and the Mekong Delta TOGETHER) gives, per season, hectares by growth stage
            (ma, de nhanh, dong-tro, chin, thu hoach) and sown against plan; from 2026 some are
            national progress reports with a Mekong Delta (DBSCL) row. Files whose name holds '&'
            are refused by the server (HTTP 400) and are recorded as unavailable.
  an_giang  The An Giang statistics office's monthly socio-economic reports (ctk.angiang.gov.vn,
            the former Kien Giang office's site after the July 2025 merger: reports before July
            2025 on it are KIEN GIANG's). A JavaScript feed lists them; each links a PDF with a text
            layer, whose annex gives season-to-date rice sown and harvested area, yield and output.

Text is kept for every file (data/raw/official/vn_reports/*.txt). Parsed rows go to
data/official/vnm_ppd_stages.parquet and data/official/vnm_angiang_monthly.parquet; what could
not be read is listed in data/official/vn_reports.json. Nothing is compared with anything.
"""

from __future__ import annotations

import html
import json
import re
import subprocess
import time
import urllib.parse

import pandas as pd
import requests

from config import DATA, RAW, UA

OUT = DATA / "official"
TXT = RAW / "official" / "vn_reports"
PPD = "https://ppd.gov.vn"
PPD_LIST = PPD + "/tinh-hinh-sxtt-amp;-bvtv-7-ngay.html"
AG = "https://ctk.angiang.gov.vn"
STAGES = {"mạ": "seedling", "đẻ nhánh": "tillering", "đòng - trỗ": "booting-heading", "đòng trỗ": "booting-heading",
          "đòng - trổ": "booting-heading", "đòng trổ": "booting-heading", "đòng-trỗ": "booting-heading",
          "làm đòng - trỗ": "booting-heading", "chín": "ripening", "thu hoạch": "harvested"}
SEASONS = ("Đông Xuân", "Hè Thu", "Thu Đông", "Mùa", "Xuân Hè")


def vnum(s: str) -> float | None:
    s = s.strip().replace(" ", "")
    if not re.fullmatch(r"[\d.,]+", s or "x"):
        return None
    if "," in s:
        s = s.replace(".", "").replace(",", ".")
    else:
        s = s.replace(".", "")
    try:
        return float(s)
    except ValueError:
        return None


def hidden(page: str) -> dict:
    d = {}
    for m in re.finditer(r'<input[^>]*type="hidden"[^>]*>', page):
        n = re.search(r'name="([^"]+)"', m.group(0))
        v = re.search(r'value="([^"]*)"', m.group(0))
        if n:
            d[n.group(1)] = html.unescape(v.group(1)) if v else ""
    return d


def ppd_items(page: str) -> list[tuple[str, str, str]]:
    out = []
    for m in re.finditer(r"<a href=\"([^\"]+)\" title='([^']+)' class='title'[^>]*>.*?</a>\s*<span class=\"date\">"
                         r"Ngày đăng: ([^<]+)</span>", page, re.S):
        out.append((m.group(3).strip(), html.unescape(m.group(2)), m.group(1)))
    return out


def docx_text(path) -> str:
    """Paragraphs and table rows in document order; table cells joined by ' | '."""
    import docx
    from docx.table import Table
    from docx.text.paragraph import Paragraph

    doc = docx.Document(str(path))
    lines = []
    for el in doc.element.body.iterchildren():
        tag = el.tag.split("}")[-1]
        if tag == "p":
            lines.append(Paragraph(el, doc).text)
        elif tag == "tbl":
            for row in Table(el, doc).rows:
                cells = []
                for c in row.cells:
                    t = re.sub(r"\s+", " ", c.text).strip()
                    if not cells or cells[-1] != t:
                        cells.append(t)
                lines.append(" | ".join(cells))
    return "\n".join(lines)


def to_text(path) -> str:
    suf = path.suffix.lower()
    if suf == ".docx":
        return docx_text(path)
    if suf == ".doc":
        return subprocess.run(["antiword", "-w", "0", str(path)], capture_output=True, text=True, check=True).stdout
    if suf == ".pdf":
        return subprocess.run(["pdftotext", "-layout", str(path), "-"], capture_output=True, text=True, check=True).stdout
    raise ValueError(suf)


def ppd_parse(text: str) -> list[dict]:
    """Stage areas from a report's text: the Nam Bo tables, and DBSCL sentences."""
    rows = []
    lines = text.splitlines()
    region, season = None, None
    for ln in lines:
        s = ln.strip()
        if re.match(r"^\d+(\.\d+)*\.?\s*Các tỉnh Nam Bộ", s):
            region = "Nam Bo (South East + Mekong Delta)"
        elif re.match(r"^\d+(\.\d+)*\.?\s*(Các tỉnh|Khu vực|Miền)", s) and "Nam Bộ" not in s:
            region = None
        if region is None:
            continue
        m = re.match(r"^-?\s*Lúa\s+((?:" + "|".join(SEASONS) + r")(?:\s*[-,–]\s*(?:" + "|".join(SEASONS) + r"))?)"
                     r"\s*([\d\s\-–]{4,11})?\s*:", s, re.I)
        if m:
            season = f"{m.group(1)} {(m.group(2) or '').strip()}".strip()
            sown = re.search(r"gieo[^\d]{0,30}([\d.]+)\s*ha\s*/\s*([\d.]+)\s*ha", s)
            harv = re.search(r"thu hoạch[^\d]{0,20}([\d.]+)\s*ha", s)
            rows.append({"region": region, "season": season, "stage": "sown", "ha": vnum(sown.group(1)) if sown else None,
                         "plan_ha": vnum(sown.group(2)) if sown else None, "line": s[:300]})
            if harv:
                rows.append({"region": region, "season": season, "stage": "harvested_total", "ha": vnum(harv.group(1)),
                             "line": s[:300]})
            continue
        if season is None:
            continue
        cells = [c.strip() for c in s.split("|")] if "|" in s else [s]
        name = cells[0].lower().replace("–", "-").strip(" :")
        if name in STAGES:
            nums = [vnum(c) for c in cells[1:] if vnum(c) is not None]
            if nums:
                rows.append({"region": region, "season": season, "stage": STAGES[name], "ha": nums[0], "line": s[:300]})
    # the 2026 national progress reports: a DBSCL paragraph with 'chin 431.118 ha; dong tro ...'
    for para in re.split(r"\n\s*\n|\n(?=[-+•])", text):
        if not re.search(r"ĐBSCL|Đồng bằng sông Cửu Long", para):
            continue
        for st, lab in (("chín", "ripening"), ("đòng trổ|đòng trỗ|đòng - trỗ", "booting-heading"),
                        ("đẻ nhánh", "tillering"), ("mạ", "seedling"), ("thu hoạch", "harvested_total"),
                        ("gieo (?:sạ|trồng|cấy)", "sown")):
            for m in re.finditer(rf"(?:{st})[^\d;]{{0,25}}([\d.]{{4,}})\s*ha", para, re.I):
                rows.append({"region": "DBSCL (Mekong Delta)", "season": None, "stage": lab, "ha": vnum(m.group(1)),
                             "line": para.strip()[:300]})
    return rows


def ppd() -> dict:
    s = requests.Session()
    s.headers.update(UA)
    first = s.get(PPD_LIST, timeout=90).text
    hid = hidden(first)
    items, seen = list(ppd_items(first)), set()
    for arg in range(1, 70):
        d = dict(hid, __EVENTTARGET="ctl00$cphMain$ctl00$pager", __EVENTARGUMENT=str(arg))
        page = s.post(PPD_LIST, data=d, timeout=90).text
        got = ppd_items(page)
        new = [g for g in got if g[2] not in seen and g not in items]
        if not got or not new:
            break
        items += new
        seen |= {g[2] for g in got}
        if min(int(g[0][-4:]) for g in got if re.search(r"\d{4}$", g[0])) < 2024:
            break
        time.sleep(0.5)
    items = [it for it in items if re.search(r"(2024|2025|2026)$", it[0])]
    TXT.mkdir(parents=True, exist_ok=True)
    reports, rows = [], []
    for date, title, href in items:
        url = urllib.parse.urljoin(PPD + "/", href)
        rec = {"posted": date, "title": title, "page": url}
        try:
            page = s.get(url, timeout=90).text
            files = re.findall(r'href="([^"]*/FileUpload/Documents/[^"]+\.(?:docx?|pdf))"', page, re.I)
            if not files:
                rec["error"] = "no attachment linked"
                reports.append(rec)
                continue
            f_url = urllib.parse.urljoin(PPD + "/", html.unescape(files[0]))
            rec["file"] = f_url
            r = s.get(requests.utils.requote_uri(f_url), timeout=120)
            if r.status_code != 200:
                rec["error"] = f"HTTP {r.status_code}" + (" (name holds '&')" if "&" in f_url else "")
                reports.append(rec)
                continue
            ext = "." + f_url.rsplit(".", 1)[-1].lower()
            stem = re.sub(r"[^\w]+", "_", f"{date}_{title}")[:90]
            fp = TXT / f"ppd_{stem}{ext}"
            fp.write_bytes(r.content)
            text = to_text(fp)
            fp.with_suffix(".txt").write_text(text)
            parsed = ppd_parse(text)
            for p in parsed:
                p.update(posted=date, title=title)
            rows += parsed
            rec.update(bytes=len(r.content), stage_rows=len(parsed),
                       regions=sorted({p["region"] for p in parsed}))
        except Exception as e:                                                  # noqa: BLE001
            rec["error"] = f"{type(e).__name__}: {e}"[:200]
        reports.append(rec)
        time.sleep(0.5)
    d = pd.DataFrame(rows)
    if len(d):
        d["posted_date"] = pd.to_datetime(d["posted"], format="%d/%m/%Y", errors="coerce")
        d.to_parquet(OUT / "vnm_ppd_stages.parquet", index=False)
    by_year = pd.Series([r["posted"][-4:] for r in reports]).value_counts().sort_index().to_dict()
    return {"listing": PPD_LIST, "reports": reports, "listed_by_year": by_year,
            "downloaded": sum("bytes" in r for r in reports), "with_stage_rows": sum(r.get("stage_rows", 0) > 0 for r in reports),
            "failed": [r for r in reports if "error" in r], "level": "Nam Bo (SE + Mekong) or DBSCL; no province",
            "time_step": "week (irregular)"}


# ── An Giang ─────────────────────────────────────────────────────────────────────────────
def js_items(js: str) -> list[dict]:
    out = []
    for m in re.finditer(r"\{'id':'(\d+)','title':'(.*?)','author'.*?'link':'(.*?)','pubDate':'(.*?)'", js, re.S):
        out.append({"id": m.group(1), "title": m.group(2), "link": m.group(3), "pubDate": m.group(4)})
    return out


def ag_parse(text: str) -> list[dict]:
    rows, season = [], None
    for ln in text.splitlines():
        s = ln.strip()
        m = re.match(r"^Lúa\s+(?:vụ\s+)?(" + "|".join(SEASONS) + r")\b(.*)$", s, re.I)
        if m:
            season = m.group(1)
            continue
        m = re.match(r"^-?\s*(Diện tích gieo (?:trồng|cấy|sạ)|Diện tích xuống giống|Diện tích thu hoạch|"
                     r"Năng suất(?: thu hoạch)?|Sản lượng(?: thu hoạch)?)\s{2,}(\S+(?:/\S+)?)\s+(.*)$", s, re.I)
        if m and season:
            fields = re.split(r"\s{2,}|\s(?=[-\d])", m.group(3).strip())
            vals = [f.strip() for f in fields if f.strip()]
            rows.append({"season": season, "item": m.group(1), "unit": m.group(2), "fields": vals,
                         "cumulative": vnum(vals[2]) if len(vals) > 2 else None, "line": s[:240]})
        elif s and not s.startswith(("Diện tích", "Năng suất", "Sản lượng", "-")) and season and len(s) < 60 \
                and not re.search(r"\d", s):
            season = None if re.match(r"^(Diện tích cây|[0-9]+\.|[a-z]\.)", s) else season
    # the narrative: 'Vu He Thu toan tinh da xuong giong cay lua duoc 503 ngan ha'
    for m in re.finditer(r"[Vv]ụ\s+(" + "|".join(SEASONS) + r")[^.]{0,120}?(?:xuống giống|gieo (?:trồng|sạ|cấy))"
                         r"[^.]{0,60}?([\d.,]+)\s*(ngàn|nghìn)\s*ha", text):
        rows.append({"season": m.group(1), "item": "narrative: sown", "unit": "thousand ha",
                     "cumulative": vnum(m.group(2)), "line": m.group(0)[:240]})
    return rows


def an_giang() -> dict:
    s = requests.Session()
    s.headers.update(UA)
    js = s.get(AG + "/json/tintuc/CM_122.js", timeout=90).content.decode("utf-8", "replace")
    items = [i for i in js_items(js) if i["pubDate"][:4] in ("2024", "2025", "2026")
             and re.search(r"kinh tế\s*-\s*xã hội", i["title"], re.I)]
    TXT.mkdir(parents=True, exist_ok=True)
    reports, rows = [], []
    for it in items:
        rec = {k: it[k] for k in ("id", "title", "pubDate")}
        try:
            det = s.get(f"{AG}/json/tintucchitiet/TinChiTiet_{it['id']}.js", timeout=90).content.decode("utf-8", "replace")
            pdfs = re.findall(r'href="([^"]+\.pdf)"', html.unescape(det), re.I)
            if not pdfs:
                rec["error"] = "no PDF linked"
                reports.append(rec)
                continue
            url = urllib.parse.urljoin(AG + "/", pdfs[0])
            rec["file"] = url
            name = urllib.parse.unquote(url.rsplit("/", 1)[-1])
            rec["province_in_name"] = ("Kien Giang" if re.search(r"ki[eê]n\s*giang", name, re.I)
                                       else "An Giang" if re.search(r"an\s*giang", name, re.I) else "unstated")
            fp = TXT / f"angiang_{it['id']}.pdf"
            if fp.with_suffix(".txt").exists():          # read before: the text is kept, the PDF is not
                text = fp.with_suffix(".txt").read_text()
                rec["bytes"] = None
            else:
                r = s.get(url, timeout=180)
                if r.status_code != 200:
                    rec["error"] = f"HTTP {r.status_code}"
                    reports.append(rec)
                    continue
                fp.write_bytes(r.content)
                text = to_text(fp)
                fp.with_suffix(".txt").write_text(text)
                fp.unlink()
                rec["bytes"] = len(r.content)
            head = text[:4000]
            kg = len(re.findall(r"KIÊN GIANG|Kiên Giang", head))
            ag = len(re.findall(r"AN GIANG|An Giang", head))
            rec["province_in_text"] = "Kien Giang" if kg > ag else "An Giang" if ag > kg else "unstated"
            parsed = ag_parse(text)
            for p in parsed:
                p.update(report_id=it["id"], title=it["title"], published=it["pubDate"],
                         province_reporting=rec["province_in_text"])
            rows += parsed
            rec.update(rice_rows=len(parsed))
        except Exception as e:                                                  # noqa: BLE001
            rec["error"] = f"{type(e).__name__}: {e}"[:200]
        reports.append(rec)
        time.sleep(0.5)
    d = pd.DataFrame(rows)
    if len(d):
        d["fields"] = d["fields"].apply(lambda v: json.dumps(v, ensure_ascii=False) if isinstance(v, list) else None)
        d.to_parquet(OUT / "vnm_angiang_monthly.parquet", index=False)
    return {"feed": AG + "/json/tintuc/CM_122.js", "reports": reports,
            "by_year": pd.Series([r["pubDate"][:4] for r in reports]).value_counts().sort_index().to_dict(),
            "with_rice_rows": sum(r.get("rice_rows", 0) > 0 for r in reports),
            "failed": [r for r in reports if "error" in r],
            "level": "province (Kien Giang before July 2025, merged An Giang after)",
            "time_step": "month (season-to-date cumulative)"}


def main() -> None:
    import sys

    OUT.mkdir(parents=True, exist_ok=True)
    f = OUT / "vn_reports.json"
    rec = json.loads(f.read_text()) if f.exists() else {}
    for name in sys.argv[1:] or ["ppd", "an_giang"]:
        t0 = time.time()
        try:
            rec[name] = {**globals()[name](), "status": "ok"}
        except Exception as e:                                                  # noqa: BLE001
            rec[name] = {"status": "failed", "error": f"{type(e).__name__}: {e}"[:300]}
        rec[name]["fetched"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
        print(f"  {name}: {rec[name]['status']} ({round(time.time() - t0)} s)", flush=True)
        f.write_text(json.dumps(rec, indent=1, ensure_ascii=False, default=str))


if __name__ == "__main__":
    main()
