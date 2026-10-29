"""Small inputs, prepared on the laptop: saved research copies parsed to tidy tables, and the light downloads the spec
names. Each lands in data/revamp/inputs/<name>/ with a manifest (source, fetch time, sha256, licence).

    python3 -I pipeline/tr_inputs.py concordances|editions|muv|wdi|seki|bps_tables|brs|heesi|kementan|lakin|usgs|
                                     claims|all

Structure is checked (rows, years present, codes; parsed rows against rows the research already quoted); no value
that answers a question is printed. The research archive is data/research-2026-10-28/ (backup bucket
research/trade/2026-10-28).
"""
from __future__ import annotations

import csv
import io
import json
import re
import subprocess
import sys
import zipfile
from html.parser import HTMLParser
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import tr_common as tc  # noqa: E402

R = tc.RESEARCH
RAWS = tc.RAW / "small"
UA_CURL = []                                   # curl's own User-Agent (some hosts refuse browser-like agents)


def _curl(url: str, dest: Path) -> Path:
    dest.parent.mkdir(parents=True, exist_ok=True)
    if dest.exists() and dest.stat().st_size > 0:
        return dest
    part = dest.with_name(dest.name + ".part")
    r = subprocess.run(["curl", "-fsSL", "--retry", "4", "--retry-delay", "10", "--connect-timeout", "60",
                        *UA_CURL, "-o", str(part), url], capture_output=True, text=True)
    if r.returncode != 0:
        part.unlink(missing_ok=True)
        raise RuntimeError(f"download failed ({r.returncode}): {url}")
    part.rename(dest)
    return dest


def _wcsv(path: Path, header: list[str], rows) -> int:
    path.parent.mkdir(parents=True, exist_ok=True)
    n = 0
    with open(path, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(header)
        for r in rows:
            w.writerow(r)
            n += 1
    return n


def id_num(s) -> float | None:
    """Indonesian number text ('1.234,5', '1 234,5', '-', '') to float."""
    if s is None:
        return None
    t = str(s).strip().replace(" ", " ")
    if t in ("", "-", "–", "—", "…", "..."):
        return None
    t = t.replace(" ", "").replace(".", "").replace(",", ".")
    try:
        return float(t)
    except ValueError:
        return None


def en_num(s) -> float | None:
    """English number text ('1,234.5') to float."""
    t = str(s).strip().replace(",", "")
    try:
        return float(t)
    except ValueError:
        return None


# ── concordances (WITS, UNSD) ────────────────────────────────────────────────────────────────────────────────
WITS = "https://wits.worldbank.org/data/public/concordance/"
UNSD = "https://unstats.un.org/unsd/classifications/Econ/tables/"


def _wits_csv(zip_path: Path) -> list[list[str]]:
    with zipfile.ZipFile(zip_path) as z:
        name = next(n for n in z.namelist() if n.upper().endswith(".CSV"))
        txt = z.read(name).decode("latin-1")
    return list(csv.reader(io.StringIO(txt)))


def concordances() -> None:
    out = tc.INPUTS / "concordances"
    raw = RAWS / "concordances"
    notes = {}
    # HS 1988/92 -> BEC Rev.4 (WITS), the research's saved copy (spec: "saved copy")
    src = R / "basket/classif/wits_concordance/H0_to_BE/JobID-1_Concordance_H0_to_BE.CSV"
    rows = list(csv.reader(open(src, encoding="latin-1")))
    hdr = rows[0]
    n = _wcsv(out / "hs92_bec4.csv", ["hs6", "bec"], ((r[0].strip().zfill(6), r[2].strip()) for r in rows[1:] if r))
    notes["hs92_bec4"] = {"source": tc.source_ref(src), "header": hdr, "rows": n,
                          "url": WITS + "Concordance_H0_to_BE.zip"}
    # HS 1988/92 -> SITC Rev.3 and HS 2012 -> HS 1988/92 (WITS)
    for name, fname in (("hs92_sitc3", "Concordance_H0_to_S3.zip"), ("hs12_hs92", "Concordance_H4_to_H0.zip")):
        zp = _curl(WITS + fname, raw / fname)
        rows = _wits_csv(zp)
        n = _wcsv(out / f"{name}.csv", ["from", "to"],
                  ((r[0].strip().zfill(6), r[2].strip().zfill(5 if name == "hs92_sitc3" else 6)) for r in rows[1:] if r))
        notes[name] = {"url": WITS + fname, "zip_sha256": tc.sha256_file(zp), "header": rows[0], "rows": n}
    # HS 2012 -> BEC5 (UNSD) and BEC5 codes with their attributes (UNSD, saved by the research)
    x = _curl(UNSD + "HS2012-17-BEC5_08_Nov_2018.xlsx", raw / "HS2012-17-BEC5_08_Nov_2018.xlsx")
    notes["hs12_bec5"] = {"url": UNSD + "HS2012-17-BEC5_08_Nov_2018.xlsx", "sha256": tc.sha256_file(x),
                          **_hs12_bec5(x, out / "hs12_bec5.csv")}
    b = R / "basket/classif/unsd_bec/BECCodeandDescription.xlsx"
    notes["bec5_codes"] = {"source": tc.source_ref(b), **_bec5_codes(b, out / "bec5_codes.csv")}
    tc.manifest(out, dataset="Product concordances: HS92->BEC4 and HS92->SITC3 and HS12->HS92 (WITS), HS12->BEC5 "
                             "and BEC5 code attributes (UNSD)",
                licence="WITS concordances: no licence stated on the files (World Bank WITS reference data); UNSD "
                        "tables: United Nations website terms", retrieved=tc.utc_now(), parts=notes)
    tc.log(f"  concordances: { {k: v.get('rows') for k, v in notes.items()} }")


def _xlsx_rows(path: Path, sheet=None):
    import openpyxl
    wb = openpyxl.load_workbook(path, read_only=True, data_only=True)
    ws = wb[sheet] if sheet else wb[wb.sheetnames[0]]
    return wb.sheetnames, [list(r) for r in ws.iter_rows(values_only=True)]


def _find_header(rows, *need):
    for i, r in enumerate(rows[:40]):
        cells = [str(c).strip().lower() if c is not None else "" for c in r]
        if all(any(n in c for c in cells) for n in need):
            return i, cells
    raise SystemExit(f"header with {need} not found")


def _hs12_bec5(path: Path, dest: Path) -> dict:
    """UNSD's HS 2012 -> BEC5 table: sheet HS12BEC5, columns HS, HS4, HS4Desc, HS6, HS6Desc, BEC5Code1, BEC5Code2."""
    import openpyxl
    wb = openpyxl.load_workbook(path, read_only=True, data_only=True)
    rows = [list(r) for r in wb["HS12BEC5"].iter_rows(values_only=True)]
    hdr = [str(c) for c in rows[0]]
    if not (hdr[3].upper().startswith("HS6") and hdr[5].upper().startswith("BEC5")):
        raise SystemExit(f"unexpected HS12BEC5 header {hdr[:8]}")
    out = []
    for r in rows[1:]:
        if r[3] is None or r[5] in (None, "None"):
            continue
        c2 = None if r[6] in (None, "None") else str(r[6]).strip()
        out.append((str(r[3]).strip().zfill(6), str(r[5]).strip(), c2 or ""))
    n = _wcsv(dest, ["hs12", "bec5", "bec5_second"], out)
    return {"sheet": "HS12BEC5", "header": hdr[:8], "rows": n, "with_second_code": sum(1 for o in out if o[2])}


def _bec5_codes(path: Path, dest: Path) -> dict:
    sheets, rows = _xlsx_rows(path)
    i, cells = _find_header(rows, "code")
    out = []
    for r in rows[i + 1:]:
        if not r or r[0] is None:
            continue
        out.append([str(c).strip() if c is not None else "" for c in r[:8]])
    n = _wcsv(dest, [c or f"col{j}" for j, c in enumerate(cells[:8])], out)
    return {"sheets": sheets, "header": cells[:8], "rows": n}


# ── HS edition correlations (for the edition check) ───────────────────────────────────────────────────────────
EDITION_TABLES = {"hs2012_hs2007": "HS 2012 to HS 2007 Correlation and conversion tables.xls",
                  "hs2017_hs2012": "HS2017toHS2012ConversionAndCorrelationTables.xlsx",
                  "hs2022_hs2017": "HS2022toHS2017ConversionAndCorrelationTables.xlsx"}


def editions() -> None:
    out = tc.INPUTS / "hs_editions"
    raw = RAWS / "hs_editions"
    notes = {}
    for name, fname in EDITION_TABLES.items():
        url = UNSD + fname.replace(" ", "%20")
        p = _curl(url, raw / fname)
        rows, sheet, cells = _correlation_rows(p)
        n = _wcsv(out / f"{name}.csv", ["new", "old", "relationship", "ex_new"], rows)
        notes[name] = {"url": url, "sha256": tc.sha256_file(p), "sheet": sheet, "header": cells, "rows": n}
    tc.manifest(out, dataset="UNSD HS correlation tables between consecutive editions (2007/2012/2017/2022)",
                licence="United Nations website terms", retrieved=tc.utc_now(), parts=notes)
    tc.log(f"  editions: { {k: v['rows'] for k, v in notes.items()} }")


def _correlation_rows(path: Path):
    """The correlation sheet (every link between the two editions, with UNSD's relationship), not the conversion
    sheet (one target per code). Returns rows (new6, old6, relationship, ex) where ex marks a partial code."""
    if path.suffix == ".xls":
        import xlrd
        b = xlrd.open_workbook(str(path))
        sheets = [(s.name, [s.row_values(i) for i in range(s.nrows)]) for s in b.sheets()]
    else:
        import openpyxl
        wb = openpyxl.load_workbook(path, read_only=True, data_only=True)
        sheets = [(sh, [list(r) for r in wb[sh].iter_rows(values_only=True)]) for sh in wb.sheetnames]
    for name, rows in sheets:
        if "correlation" not in name.lower():
            continue
        for i, r in enumerate(rows[:10]):
            cells = [str(c).strip().lower() if c is not None else "" for c in r]
            hs = [j for j, c in enumerate(cells) if re.match(r"hs ?(19|20)\d\d", c)]
            rel = [j for j, c in enumerate(cells) if "relationship" in c]
            if len(hs) >= 2 and rel:
                a, b, k = hs[0], hs[1], rel[0]
                out = []
                for rr in rows[i + 1:]:
                    if rr is None or len(rr) <= max(a, b, k) or rr[a] in (None, "") or rr[b] in (None, ""):
                        continue
                    def code(v):
                        v = str(int(v)) if isinstance(v, float) else str(v)
                        return re.sub(r"\D", "", v).zfill(6)
                    ex = any(str(c).strip().lower() == "ex" for c in rr[a + 1:b])
                    out.append((code(rr[a]), code(rr[b]), str(rr[k]).strip(), int(ex)))
                return out, name, cells
    raise SystemExit(f"no correlation sheet found in {path.name}")


# ── MUV and the Pink Sheet ────────────────────────────────────────────────────────────────────────────────────
def muv() -> None:
    """The MUV index is a column of the Pink Sheet workbook ('Annual Indices (Real)': 'Deflator MUV Index', 2010 =
    100), so it is read as published; the spec's fallback (a commodity's nominal / real 2010-dollar price x 100) is
    computed beside it as a check of the reading."""
    src = R / "metals/price/wb_CMO-Historical-Data-Annual_2026-10.xlsx"
    _, rows = _xlsx_rows(src, "Annual Indices (Real)")
    hi = next(i for i, r in enumerate(rows[:20]) if any(isinstance(c, str) and "MUV" in c for c in r))
    col = next(j for j, c in enumerate(rows[hi]) if isinstance(c, str) and "MUV" in c)
    series = {}
    for r in rows[hi + 1:]:
        y = r[0]
        if isinstance(y, (int, float)) and 1960 <= int(y) <= 2100 and isinstance(r[col], (int, float)):
            series[int(y)] = float(r[col])
    # the fallback: nickel's nominal / real price x 100
    _, nom = _xlsx_rows(src, "Annual Prices (Nominal)")
    _, real = _xlsx_rows(src, "Annual Prices (Real)")

    def nickel(rows_):
        h = next(i for i, r in enumerate(rows_[:20]) if any(isinstance(c, str) and c.strip().startswith("Nickel")
                                                            for c in r))
        c = next(j for j, x in enumerate(rows_[h]) if isinstance(x, str) and x.strip().startswith("Nickel"))
        return {int(r[0]): float(r[c]) for r in rows_[h + 1:] if isinstance(r[0], (int, float))
                and isinstance(r[c], (int, float))}
    n_nom, n_real = nickel(nom), nickel(real)
    rec = {y: n_nom[y] / n_real[y] * 100 for y in n_nom if y in n_real and n_real[y]}
    diffs = [abs(rec[y] / series[y] - 1) for y in rec if y in series and 2005 <= y <= 2025]
    out = tc.INPUTS / "muv"
    _wcsv(out / "muv.csv", ["year", "muv_2010_100"], sorted(series.items()))
    _wcsv(tc.INPUTS / "pinksheet" / "nickel_nominal.csv", ["year", "usd_per_tonne"], sorted(n_nom.items()))
    tc.manifest(tc.INPUTS / "pinksheet", dataset="World Bank Pink Sheet, nickel (LME cathodes), annual nominal US$/t "
                                                  "(TR-4a's reported price part)", source=tc.source_ref(src),
                licence="CC BY 4.0 (World Bank datasets terms)")
    tc.manifest(out, dataset="World Bank Manufactures Unit Value index (MUV, 2010 = 100), as published in the Pink "
                             "Sheet workbook ('Annual Indices (Real)', 'Deflator MUV Index'), October 2026 release",
                source=tc.source_ref(src), licence="CC BY 4.0 (World Bank datasets terms)",
                fallback_check="nickel nominal / real x 100 against the published column, 2005-2025",
                fallback_max_relative_difference=max(diffs) if diffs else None,
                base_2010=series.get(2010), years=[min(series), max(series)])
    tc.log(f"  MUV: {min(series)}-{max(series)}, 2010 = 100: {abs(series.get(2010, 0) - 100) < 0.05}; "
           f"fallback agrees within {max(diffs):.1e}")


# ── WDI ──────────────────────────────────────────────────────────────────────────────────────────────────────
def wdi() -> None:
    src = R / "palm-goods/peers/wdi/TX.VAL.MANF.ZS.UN.json"
    j = json.loads(src.read_text())
    data = j[1] if isinstance(j, list) else j["data"]
    rows = [(d["countryiso3code"], int(d["date"]), d["value"]) for d in data if d.get("value") is not None]
    out = tc.INPUTS / "wdi"
    _wcsv(out / "manf_share.csv", ["iso3", "year", "pct"], sorted(rows))
    meta = R / "palm-goods/peers/wdi/meta_TX.VAL.MANF.ZS.UN.json"
    tc.manifest(out, dataset="WDI TX.VAL.MANF.ZS.UN, manufactures exports (% of merchandise exports)",
                source=tc.source_ref(src), metadata=tc.source_ref(meta), licence="CC BY 4.0",
                note="API last updated 2026-10-08, saved by the research on 2026-10-28")
    yrs = sorted({y for c, y, _ in rows if c == "IDN"})
    tc.log(f"  WDI: {len(rows)} values, countries {sorted({c for c, _, _ in rows})}, IDN years {yrs[0]}-{yrs[-1]}")


# ── SEKI V.4 ─────────────────────────────────────────────────────────────────────────────────────────────────
SEKI_URL = "https://www.bi.go.id/SEKI/tabel/TABEL5_4.xls"


def seki(refresh: bool = False) -> None:
    """Row 13 of SEKI table V.4 (equity income on direct investment, payments), quarterly, US$ million, as payments
    (BI prints them negative). refresh=True reads BI's current file (the latest quarter at the run)."""
    import xlrd
    if refresh:
        src = _curl(SEKI_URL, RAWS / "seki" / f"TABEL5_4_{tc.utc_now()[:10]}.xls")
    else:
        src = R / "metals/bop/bi_seki_TABEL5_4.xls"
    b = xlrd.open_workbook(str(src))
    s = b.sheet_by_name("5.4") if "5.4" in b.sheet_names() else b.sheet_by_index(b.nsheets - 1)
    rows = [s.row_values(i) for i in range(s.nrows)]
    r13 = next(i for i, r in enumerate(rows) if str(r[0]).strip() in ("13", "13.0"))

    def label(r):
        return next((str(c).strip() for c in r[1:4] if isinstance(c, str) and re.search(r"[A-Za-z]", c)), "")
    path = [label(rows[r13 - k]) for k in (3, 2, 1, 0)]
    if not ("investasi langsung" in path[0].lower() and "ekuitas" in path[1].lower()
            and "pembayaran" in path[3].lower()):
        raise SystemExit(f"SEKI row 13 is not equity income paid on direct investment (labels: {path})")
    yrow = next(i for i, r in enumerate(rows[:12]) if sum(1 for c in r if re.fullmatch(r"20\d\d(\.0)?", str(c))) > 3)
    qrow = yrow + 1
    year, out = None, []
    for j in range(len(rows[yrow])):
        yc = str(rows[yrow][j]).strip()
        if re.fullmatch(r"20\d\d(\.0)?", yc):
            year = int(float(yc))
        q = str(rows[qrow][j]).strip().upper()
        m = re.fullmatch(r"Q([1-4])\**", q)
        v = rows[r13][j]
        if year and m and isinstance(v, float):
            out.append((year, int(m.group(1)), -v, q.count("*"), v <= 0))
    signs_ok = all(r[4] for r in out)
    dest = tc.INPUTS / "seki"
    _wcsv(dest / "equity_income_paid.csv", ["year", "quarter", "paid_musd", "provisional_marks"],
          [r[:4] for r in out])
    tc.manifest(dest, dataset="Bank Indonesia SEKI table V.4, row 13: equity income on direct investment, payments "
                              "(US$ million, quarterly); BI prints payments negative, stored here as positive; BI marks "
                              "provisional quarters with * or ** (kept in provisional_marks)",
                source=tc.source_ref(src) if not refresh else {"url": SEKI_URL, **tc.source_ref(src)},
                licence="Bank Indonesia website terms (statistics freely available with attribution)",
                row_path=path, first=list(out[0][:2]), last=list(out[-1][:2]), all_payments_negative=signs_ok,
                provisional=[list(r[:2]) for r in out if r[3]], refreshed=refresh)
    tc.log(f"  SEKI: {len(out)} quarters {out[0][:2]}..{out[-1][:2]}; row path ok; payments negative: {signs_ok}")


# ── BPS statistics tables ────────────────────────────────────────────────────────────────────────────────────
PUSH = re.compile(r'self\.__next_f\.push\(\[1,("(?:[^"\\]|\\.)*")\]\)', re.S)


class _T(HTMLParser):
    def __init__(self):
        super().__init__()
        self.rows, self.row, self.cell = [], None, None

    def handle_starttag(self, tag, a):
        if tag == "tr":
            self.row = []
        elif tag in ("td", "th") and self.row is not None:
            self.cell = []

    def handle_endtag(self, tag):
        if tag in ("td", "th") and self.row is not None and self.cell is not None:
            self.row.append(re.sub(r"\s+", " ", "".join(self.cell)).strip())
            self.cell = None
        elif tag == "tr" and self.row is not None:
            self.rows.append(self.row)
            self.row = None

    def handle_data(self, d):
        if self.cell is not None:
            self.cell.append(d)


def bps_table_rows(path: Path) -> list[list[str]]:
    raw = path.read_bytes().decode("utf-8", "replace")
    html = [json.loads(m.group(1)) for m in PUSH.finditer(raw)]
    html = [h for h in html if "<table" in h]
    t = _T()
    t.feed(max(html, key=len))
    return t.rows


def _label(s: str) -> str:
    return re.sub(r"\s*\d\)?\s*$", "", re.sub(r"\s+", " ", s)).strip()


def bps_tables() -> None:
    out = tc.INPUTS / "bps_tables"
    parts = {}
    for name, rel in (("exports_by_destination", "basket/bps/st1_MTAxMCMx.html"),
                      ("imports_by_origin", "basket/bps/st1_MTAzNiMx.html")):
        rows = bps_table_rows(R / rel)
        hi = next(i for i, r in enumerate(rows) if sum(1 for c in r if re.match(r"^(19|20)\d\d", c)) >= 5)
        years = [int(c[:4]) if re.match(r"^(19|20)\d\d", c) else None for c in rows[hi]]
        tidy = []
        for r in rows[hi + 1:]:
            if not r or not r[0] or len(r) < len(years):
                continue
            lab = _label(r[0])
            for j, y in enumerate(years):
                if y and j < len(r):
                    v = id_num(r[j])
                    tidy.append((lab, y, v))
        n = _wcsv(out / f"{name}.csv", ["partner", "year", "value_musd"], tidy)
        labs = sorted({t[0] for t in tidy})
        parts[name] = {"source": tc.source_ref(R / rel), "rows": n, "years": [min(y for y in years if y),
                                                                               max(y for y in years if y)],
                       "has_total_row": any(lab.lower().startswith("jumlah") for lab in labs), "partners": labs}
    for name, rel in (("migas_value", "basket/bps/st1_MTAwNCMx.html"),
                      ("migas_weight", "fuel-food/bps/bps_1003_migas_volume_1996_2025.html")):
        rows = bps_table_rows(R / rel)
        tidy = []
        for r in rows:
            if r and re.fullmatch(r"(19|20)\d\d", r[0]) and len(r) >= 7:
                tidy.append([int(r[0])] + [id_num(c) for c in r[1:7]])
        n = _wcsv(out / f"{name}.csv", ["year", "crude_x", "crude_m", "products_x", "products_m", "gas_x", "gas_m"],
                  tidy)
        parts[name] = {"source": tc.source_ref(R / rel), "rows": n, "years": [tidy[0][0], tidy[-1][0]],
                       "unit": "US$ million (exports FOB, imports CIF)" if name == "migas_value" else
                       "thousand tonnes", "gas_imports_zero_every_year": all((t[6] or 0) == 0 for t in tidy)}
    rel = "fuel-food/bps/bps_1043_rice_import_by_origin_2021_2025.html"
    rows = bps_table_rows(R / rel)
    hi = next(i for i, r in enumerate(rows) if sum(1 for c in r if re.match(r"^(19|20)\d\d", c)) >= 3)
    years = [int(c[:4]) if re.match(r"^(19|20)\d\d", c) else None for c in rows[hi]]
    tot = next(r for r in rows[hi + 1:] if r and r[0].strip().lower().startswith("jumlah"))
    n = _wcsv(out / "rice_imports_1043.csv", ["year", "tonnes"],
              [(y, id_num(tot[j])) for j, y in enumerate(years) if y and j < len(tot)])
    parts["rice_imports_1043"] = {"source": tc.source_ref(R / rel), "rows": n, "row": "Jumlah (first block: tonnes)"}
    tc.manifest(out, dataset="BPS statistics tables: exports by destination 2000-2025 (MTAxMCMx, updated 2026-08-03), "
                             "imports by origin 2017-2025 (MTAzNiMx), oil and gas trade by value (1004) and weight "
                             "(1003) 1996-2025", licence="BPS terms of use (free use with citation)", parts=parts)
    tc.log(f"  BPS tables: { {k: (v['rows'], v.get('years')) for k, v in parts.items()} }")


# ── BPS December releases: the ten largest non-oil-and-gas HS2 chapters ───────────────────────────────────────
BRS_FILES = {2015: "basket/bps/brs/brs_37218_2016-01-15.pdf", 2020: "basket/bps/brs/brs_1012_2021-01-15.pdf",
             2024: "basket/bps/brs/brs_150691_2025-01-15.pdf"}
BRS_NUM = re.compile(r"-?\d{1,3}(?:[ .]\d{3})*,\d+")


def brs() -> None:
    """TR-1b (c): the ten HS2 chapters of the non-oil-and-gas export table in BPS's release for December 2015, 2020
    and 2024, with the Jan-Dec value of the release year and BPS's printed share; the 'Total Ekspor Nonmigas' row."""
    import pymupdf
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import tr_bps_books as B
    out, parts, tidy = tc.INPUTS / "bps_brs", {}, []
    for year, rel in BRS_FILES.items():
        doc = pymupdf.open(R / rel)
        page = next(p for p in doc if re.search(r"Golongan Barang", p.get_text()) and
                    re.search(r"Total Ekspor Nonmigas", p.get_text()) and re.search(r"\(\s*\d\d\s*\)", p.get_text()))
        rows = B._rows(B._spans(page))
        # the table body: below the header row naming the HS groups, above the non-oil total
        start = next(i for i, (yc, r) in enumerate(rows)
                     if re.search(r"Golongan Barang", " ".join(t for *_, t in r)) and
                     not re.search(r"Nilai Ekspor|Menurut|menunjukkan|Tabel", " ".join(t for *_, t in r)))
        recs, cur, total, pending = [], None, None, None
        for yc, r in rows[start + 1:]:
            label_part = " ".join(t for x0, y0, x1, y1, t in r if x0 < 160).strip()
            nums = BRS_NUM.findall("  ".join(t for x0, y0, x1, y1, t in r if x0 >= 150))
            if re.match(r"^Total Ekspor Nonmigas", label_part):
                total = nums or pending
                break
            if re.match(r"^Total \d+ Golongan", label_part):
                recs.append({"code": "TOP10", "nums": nums or pending or []})
                cur, pending = None, None
                continue
            if re.match(r"^Lainnya", label_part):
                cur, pending = None, None
                continue
            m = re.search(r"\((\d\d)\)", label_part)
            if re.match(r"^\d+\.", label_part):
                cur = {"code": m.group(1) if m else None, "nums": nums or pending or []}
                pending = None
                recs.append(cur)
                continue
            if cur is not None and m and cur["code"] is None:
                cur["code"] = m.group(1)
            if nums:
                if cur is not None and not cur["nums"]:
                    cur["nums"] = nums              # numbers centred below the label's first line
                else:
                    pending = nums                  # numbers centred above the next label
        ncols = len(total) if total else 0
        jd, share = {8: (5, 7), 9: (4, 8)}.get(ncols, (None, None))
        chap = [r for r in recs if r["code"] and r["code"] != "TOP10"]
        top10 = next((r for r in recs if r["code"] == "TOP10"), None)
        ok_rows = [r for r in chap if len(r["nums"]) == ncols]
        for r in ok_rows:
            tidy.append((year, r["code"], id_num(r["nums"][jd]), id_num(r["nums"][share]), id_num(total[jd])))
        sum_ok = None
        if top10 and len(top10["nums"]) == ncols and len(ok_rows) == 10:
            s = sum(id_num(r["nums"][jd]) for r in ok_rows)
            sum_ok = abs(s - id_num(top10["nums"][jd])) <= 0.25
        parts[year] = {"source": tc.source_ref(R / rel), "page": page.number + 1, "columns": ncols,
                       "chapters": len(chap), "rows_with_all_columns": len(ok_rows),
                       "ten_add_up_to_their_printed_total": sum_ok}
    _wcsv(out / "top10_nonmigas.csv", ["release_year", "hs2", "value_jan_dec_musd", "share_printed_pct",
                                       "nonmigas_total_musd"], tidy)
    tc.manifest(out, dataset="BPS monthly release (BRS) for December 2015, 2020 and 2024: the ten largest non-oil-"
                             "and-gas HS2 chapters, Jan-Dec values and shares", licence="BPS terms of use; BRS notice: "
                             "no commercial reproduction without permission (openstudy.id is non-commercial)",
                parts=parts)
    tc.log(f"  BRS: { {y: (p['chapters'], p['rows_with_all_columns'], p['ten_add_up_to_their_printed_total']) for y, p in parts.items()} }")


# ── HEESI (ESDM handbook) ─────────────────────────────────────────────────────────────────────────────────────
HEESI_QUOTES_2025 = {2015: "0 1,031 7,040 487 8 28,293", 2024: "91 249 8,017 228 7 32,094",
                     2025: "214 290 4,997 25 75 30,997", 2016: "66 33 4,861 585 31 23,500",
                     2023: "0 215 5,145 197 7 26,757"}
HEESI_QUOTES_2018 = {2008: "769 0 8,572 17 40 390 12,284 2,573 28 24,673",
                     2011: "816 2 15,248 36 319 157 13,573 998 0 31,149"}
# ESDM table 4.1, average of Indonesian crude prices (US$/bbl), rows as fuel-food.md 2.5 quotes them
CRUDE_QUOTES = {"heesi_2025": ("Average1) 49.21 40.13 51.19 67.47 62.37", range(2015, 2020)),
                "heesi_2025b": ("40.39 68.47 97.03 78.43 78.12 67.38", range(2020, 2026)),
                "heesi_2018": ("Average1) 96.13 61.58 79.40 111.55 112.73 105.85 96.51 49.21 40.13 51.19 67.47",
                               range(2008, 2019))}


def heesi() -> None:
    """Table 6.2.6, gasoil imports (thousand kL): the 2025 edition for 2015-2025, the 2018 edition for 2008-2014
    (spec TR-2a: the latest edition holding each year). Rows are checked against the rows the research quoted."""
    t25 = (R / "fuel-food/energy/heesi_2025.pdf.txt").read_text()
    t18 = (R / "fuel-food/energy/heesi_2018_final.pdf.txt").read_text()
    lines = t25.splitlines()
    i = next(k for k, ln in enumerate(lines) if re.search(r"Naphta\s+HOMC\s+Gasoil", ln))
    rows25 = []
    for ln in lines[i + 1:]:
        toks = re.findall(r"\d[\d,]*", ln)
        if len(toks) == 6 and not re.search(r"[A-Za-z]", ln):
            rows25.append(toks)
        if len(rows25) == 11:
            break
    years25 = list(range(2015, 2026))
    quotes_ok = {y: " ".join(rows25[years25.index(y)]) == q for y, q in HEESI_QUOTES_2025.items()}
    rows18 = {}
    j = next(k for k, ln in enumerate(t18.splitlines()) if "Import of Refined Products" in ln and "6.2.6" in ln
             and k > 200)
    for ln in t18.splitlines()[j:j + 60]:
        toks = re.findall(r"\d[\d,]*", ln)
        if len(toks) == 11 and re.fullmatch(r"20[01]\d", toks[0]):
            rows18[int(toks[0])] = toks[1:]
    quotes18_ok = {y: " ".join(rows18.get(y, [])) == q for y, q in HEESI_QUOTES_2018.items()}
    gasoil = {y: en_num(r[2]) for y, r in zip(years25, rows25)}
    for y in range(2008, 2015):
        if y in rows18:
            gasoil[y] = en_num(rows18[y][6])
    out = tc.INPUTS / "heesi"
    norm = {"heesi_2025": re.sub(r"\s+", " ", t25), "heesi_2018": re.sub(r"\s+", " ", t18)}
    crude, crude_ok = {}, {}
    for key, (q, yrs) in CRUDE_QUOTES.items():
        crude_ok[key] = q in norm[key[:10]]
        vals = [float(x) for x in re.findall(r"\d+\.\d+", q)]
        for y, v in zip(yrs, vals):
            if key.startswith("heesi_2025") or y < 2015:          # the latest edition holding each year
                crude[y] = (v, "HEESI 2025" if key.startswith("heesi_2025") else "HEESI 2018 (final)")
    _wcsv(out / "crude_price_average.csv", ["year", "usd_per_barrel", "edition"],
          [(y, *crude[y]) for y in sorted(crude)])
    _wcsv(out / "gasoil_imports.csv", ["year", "thousand_kl", "edition"],
          [(y, gasoil[y], "HEESI 2025" if y >= 2015 else "HEESI 2018 (final)") for y in sorted(gasoil)])
    tc.manifest(out, dataset="ESDM Handbook of Energy & Economic Statistics of Indonesia, table 6.2.6 'Import of "
                             "Refined Products', gasoil column (thousand kL)",
                sources=[tc.source_ref(R / "fuel-food/energy/heesi_2025.pdf"),
                         tc.source_ref(R / "fuel-food/energy/heesi_2018_final.pdf")],
                urls=["https://esdm.go.id/assets/media/content/content-handbook-of-energy-and-economic-statistics-of-"
                      "indonesia-2025.pdf", "https://www.esdm.go.id/assets/media/content/content-handbook-of-energy-"
                      "and-economic-statistics-of-indonesia-2018-final-edition.pdf"],
                licence="no licence statement found in the PDF (ESDM, public handbook)",
                rows_match_research_quotes={**{str(k): v for k, v in quotes_ok.items()},
                                            **{str(k): v for k, v in quotes18_ok.items()}},
                crude_price="table 4.1 'Average' of Indonesian crude prices, US$/bbl (TR-2b's reported correlation)",
                crude_rows_found_in_text=crude_ok,
                years=[min(gasoil), max(gasoil)])
    tc.log(f"  HEESI gasoil: {min(gasoil)}-{max(gasoil)}; rows match the research's quotes: "
           f"{all(quotes_ok.values()) and all(quotes18_ok.values())}")


# ── Kementan's ratios (TR-6a) ────────────────────────────────────────────────────────────────────────────────
KEMENTAN_QUOTES = {"corn": "1 Jagung 4,73 5,20 4,70 95,62 94,81 96,00",
                   "soybeans": "2 Kedelai 89,58 92,20 88,90 10,52 7,88 11,53",
                   "sugar": "5 Gula 72,65 73,38 75,02 27,94 31,46 30,04",
                   "beef": "6 Daging Sapi 27,31 30,56 31,44 72,70 69,45 68,57",
                   "rice": "5 IDR (%) 1,01 1,16 1,21"}


def kementan() -> None:
    """Kementan's import dependency ratios 2020-2022 (Analisis Komoditas Pangan Strategis 2023, Tables 3.1.2 and
    3.1.3), read from the saved PDF's text and checked against the research's quoted rows."""
    src = R / "fuel-food/food/kementan_analisis_komoditas_pangan_strategis_2023.pdf"
    txt = re.sub(r"\s+", " ", (R / "fuel-food/food/kementan_analisis_komoditas_pangan_strategis_2023.pdf.txt")
                 .read_text())
    found, rows = {}, []
    for k, q in KEMENTAN_QUOTES.items():
        found[k] = q in txt
        nums = re.findall(r"\d+,\d+", q)[:3]
        for y, n in zip((2020, 2021, 2022), nums):
            rows.append((k, y, id_num(n)))
    out = tc.INPUTS / "kementan"
    _wcsv(out / "idr_2020_2022.csv", ["commodity", "year", "idr_pct"], rows)
    tc.manifest(out, dataset="Kementan (Pusdatin), Analisis Komoditas Pangan Strategis 2023, Tables 3.1.2 (rice) and "
                             "3.1.3: import dependency ratios 2020-2022", source=tc.source_ref(src),
                url="https://satudata.pertanian.go.id/assets/docs/publikasi/Analisis_Komoditas_Pangn_Strategis_2023-"
                    "gab-ttd.pdf", licence="no licence statement found", rows_found_in_text=found,
                method_quote="IDR = Impor X 100 / (Produksi + impor - ekspor); ekspor dan impor jagung dan kedelai dalam "
                             "wujud segar")
    tc.log(f"  Kementan ratios: {len(rows)} values; every row found in the saved text: {all(found.values())}")


# ── LAKIN (ESDM minerals and coal performance reports): nickel ore processed at home ────────────────────────────
LAKIN_BASE = "https://www.esdm.go.id/assets/media/content/"
LAKIN_FILES = {   # as ESDM's own list of performance reports (esdm.go.id/id/publikasi/laporan-kinerja) links them
    2022: "content-laporan-kinerja-direktorat-jenderal-mineral-dan-batubara-tahun-2022.pdf",
    2023: "content-laporan-kinerja-direktorat-jenderal-mineral-dan-batubara-tahun-2023.pdf",
    2024: "content-laporan-kinerja-ditjen-mineral-dan-batubara-tahun-2024.pdf",
    2025: "content-laporan-kinerja-ditjen-mineral-dan-batubara-tahun-2025.pdf",
}
LAKIN_ROW = re.compile(r"Nikel\s+Diproses\s*(\([^)]*\))?[^\n]*?(\d{1,3}(?:[.,]\d{1,3})+)")


def lakin() -> None:
    """O for TR-4b: 'Nikel Diproses' from each year's LAKIN Ditjen Minerba (the spec's 'same series'). ESDM's list of
    performance reports links 2019, 2020 and 2022-2025; no 2021 report is listed there (checked 29 October 2026), and
    minerba.esdm.go.id does not serve files to scripts. A 2021 copy saved by hand as raw/small/lakin/lakin_2021.pdf is
    read like the others. The unit is printed on the row only in some years (kept in 'unit_on_row')."""
    out, rows, notes = tc.INPUTS / "lakin", [], {}
    for y in (2021, 2022, 2023, 2024, 2025):
        src = RAWS / "lakin" / f"lakin_{y}.pdf"
        if y == 2024 and not src.exists():
            src = R / "metals/fiscal/esdm_lakin_minerba_2024.pdf"
        if not src.exists() and y in LAKIN_FILES:
            try:
                _curl(LAKIN_BASE + LAKIN_FILES[y], src)
            except RuntimeError as e:
                notes[y] = {"status": "not found", "url": LAKIN_BASE + LAKIN_FILES[y], "error": str(e)[:120]}
                continue
        if not src.exists():
            notes[y] = {"status": "not published in ESDM's list of performance reports; not obtained"}
            continue
        txt = subprocess.run(["pdftotext", "-layout", str(src), "-"], capture_output=True, text=True).stdout
        m = LAKIN_ROW.search(txt)
        if not m:
            notes[y] = {"status": "downloaded; 'Nikel Diproses' not found in its text", **tc.source_ref(src)}
            continue
        unit = (m.group(1) or "").strip("() ")
        rows.append((y, id_num(m.group(2)), unit, tc.source_ref(src)["path"]))
        notes[y] = {"status": "read", "unit_on_row": unit or None,
                    "url": LAKIN_BASE + LAKIN_FILES[y] if y in LAKIN_FILES else None, **tc.source_ref(src)}
    _wcsv(out / "nickel_ore_processed.csv", ["year", "value", "unit_on_row", "source"], rows)
    tc.manifest(out, dataset="ESDM LAKIN Ditjen Minerba, IKU 'Rasio Produksi Mineral yang Diproses di Dalam Negeri': "
                             "nickel ore processed at home ('Nikel Diproses'); the spec reads it in million tonnes "
                             "(176.080 Mt in 2024)", licence="no licence statement found (ESDM public report)",
                per_year=notes, note="the unit is printed on the row only where unit_on_row is set; the lead should "
                                     "confirm every year is on the same basis before the run")
    tc.log(f"  LAKIN: years read {[r[0] for r in rows]}; units on the row {[r[2] or '-' for r in rows]}; "
           f"missing {[y for y, n in notes.items() if n['status'] != 'read']}")


# ── USGS (TR-4a's Q, fixed in the spec) ───────────────────────────────────────────────────────────────────────
USGS_SOURCES = {2017: "metals/built/usgs_myb3_2019_indonesia.pdf", 2018: "metals/built/usgs_myb3_2019_indonesia.pdf",
                2019: "metals/built/usgs_myb3_2023_indonesia.pdf", 2023: "metals/built/usgs_myb3_2023_indonesia.pdf",
                2024: "metals/built/usgs_mcs2026_nickel.pdf", 2025: "metals/built/usgs_mcs2026_nickel.pdf"}


def usgs() -> None:
    out, found = tc.INPUTS / "usgs", {}
    for y, rel in USGS_SOURCES.items():
        txt = subprocess.run(["pdftotext", "-layout", str(R / rel), "-"], capture_output=True, text=True).stdout
        found[y] = f"{tc.USGS_NI_T[y]:,}" in txt
    _wcsv(out / "nickel_mine_output.csv", ["year", "tonnes_ni", "edition"],
          [(y, tc.USGS_NI_T[y], Path(USGS_SOURCES[y]).stem) for y in sorted(tc.USGS_NI_T)])
    tc.manifest(out, dataset="USGS nickel content of Indonesia's mine output, as the spec fixes it (TR-4a)",
                sources={y: tc.source_ref(R / rel) for y, rel in USGS_SOURCES.items()}, licence="public domain (USGS)",
                spec_value_found_in_edition=found)
    tc.log(f"  USGS: every spec value found in its edition: {all(found.values())}")


# ── Sakernas (TR-7b) ─────────────────────────────────────────────────────────────────────────────────────────
SAKERNAS_PUBS = {2014: "Keadaan Angkatan Kerja di Indonesia Agustus 2014",
                 2025: "Keadaan Angkatan Kerja di Indonesia Agustus 2025"}
SAKERNAS_PROVINCES = {"Sulawesi Tengah": "Sulawesi Tengah", "Sulawesi Tenggara": "Sulawesi Tenggara",
                      "Maluku Utara": "Maluku Utara"}


def sakernas() -> None:
    """TR-7b: people working whose main industry is manufacturing, August 2014 and August 2025, in Central Sulawesi,
    Southeast Sulawesi and North Maluku, from BPS's national labour-force books (Keadaan Angkatan Kerja di Indonesia),
    table 'Population 15 years of age and over who worked ... by province and main industry' (2014: the
    urban+rural, male+female version; 2025: table 112). Manufacturing is the column headed (4): sector 3 'Industri'
    of the nine-sector list (2014) and section C 'Industri Pengolahan' (2025). The books come through the WebAPI's
    publication list (key in .env, never printed); footnote marks printed as superscripts are left out by font size."""
    import pymupdf
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import tr_bps_api as api
    raw, out = RAWS / "sakernas", tc.INPUTS / "sakernas"
    rows, notes = [], {}
    for year, title in SAKERNAS_PUBS.items():
        pdf = raw / f"kak_{year}.pdf"
        if not pdf.exists():
            j = api.get("list/model/publication/domain/0000", raw / f"list_{year}.json", {"keyword": title},
                        refresh=True)
            pub = next(r for r in j["data"][1] if r["title"].strip() == title)
            r = subprocess.run(["curl", "-fsSL", "--retry", "4", "-A", api.UA, "-o", str(pdf), pub["pdf"]],
                               capture_output=True, text=True)
            if r.returncode != 0:
                raise SystemExit(f"download failed: {title}")
        doc = pymupdf.open(pdf)
        hit = None
        for page in doc:
            t = re.sub(r"\s+", " ", page.get_text())
            if "Main Industry" not in t or "Lapangan Pekerjaan Utama" not in t or "(4)" not in t:
                continue
            if year == 2014 and not ("Perkotaan+Perdesaan" in t and "Laki-laki+Perempuan" in t):
                continue                       # the urban+rural, male+female version of the table
            if year == 2025 and not ("112" in t and "Agustus 2025" in t):
                continue
            if all(name in t for name in SAKERNAS_PROVINCES):
                hit = page
                break
        if hit is None:
            notes[year] = {"status": "table page not found"}
            continue
        d = hit.get_text("dict")
        spans = []
        for b in d["blocks"]:
            for ln in b.get("lines", []):
                dx, dy = ln["dir"]
                if abs(dy) > 1e-3 or dx <= 0:
                    continue
                for sp in ln["spans"]:
                    if sp["text"].strip():
                        spans.append((*sp["bbox"], sp["text"].strip(), sp["size"]))
        sizes = sorted(sz for *_, t, sz in spans if re.fullmatch(r"[\d .]+", t))
        body = sizes[len(sizes) // 2] if sizes else 0
        col4 = [sp for sp in spans if sp[4] == "(4)"]
        if not col4:
            notes[year] = {"status": "column (4) header not found"}
            continue
        hx, hy = (col4[0][0] + col4[0][2]) / 2, col4[0][1]
        above = [sp for sp in spans if abs((sp[0] + sp[2]) / 2 - hx) < 12 and hy - 40 < sp[1] < hy - 1]
        header_mark = sorted(above, key=lambda sp: -sp[1])[0][4] if above else None
        legend_ok = bool(re.search(r"C\s*[:=.]?\s*Industri Pengolahan" if year == 2025 else r"3\s*[:=.)]?\s*Industri",
                                   re.sub(r"\s+", " ", " ".join(pg.get_text() for pg in doc))))
        got = {}
        for name in SAKERNAS_PROVINCES:
            lab = [sp for sp in spans if sp[4] == name]
            if not lab:
                continue
            yc = (lab[0][1] + lab[0][3]) / 2
            cands = [sp for sp in spans if abs((sp[1] + sp[3]) / 2 - yc) < 3.5 and sp[5] >= 0.8 * body
                     and re.fullmatch(r"\d{1,3}(?:[ .]\d{3})*", sp[4])]
            best = min(cands, key=lambda sp: abs((sp[0] + sp[2]) / 2 - hx), default=None)
            if best is not None and abs((best[0] + best[2]) / 2 - hx) < 25:
                got[name] = int(re.sub(r"[ .]", "", best[4]))
        for name, v in got.items():
            rows.append((SAKERNAS_PROVINCES[name], year, v, f"{pdf.name} page {hit.number + 1}"))
        notes[year] = {"status": "read" if len(got) == 3 else f"{len(got)} of 3 provinces read", "title": title,
                       "page": hit.number + 1, "column_4_header": header_mark, "sector_legend_found": legend_ok,
                       **tc.source_ref(pdf)}
    _wcsv(out / "manufacturing_employment.csv", ["province", "year", "employed", "source"], rows)
    tc.manifest(out, dataset="BPS Sakernas (August rounds), people aged 15+ working, main industry manufacturing, by "
                             "province, from Keadaan Angkatan Kerja di Indonesia (Agustus 2014; Agustus 2025, table 112)",
                licence=api.LICENCE if hasattr(api, "LICENCE") else "BPS terms of use", per_year=notes,
                note="the 2025 table page also carries a stray text layer reading 'Februari 2025'; its printed title "
                     "and page header read August 2025")
    tc.log(f"  Sakernas: {[(y, n.get('status'), n.get('column_4_header'), n.get('sector_legend_found')) for y, n in notes.items()]}")


# ── USDA's biodiesel consumption (TR-2a's reported variant), from the forest note's verified quote ─────────────────
def usda() -> None:
    """USDA FAS attache, Indonesia Biofuels Annual (ID2025-0029), Table 8 'Consumption' (million litres), 2016-2025
    (2025 a forecast), as docs/forest/research/programs.md 5.2 quotes it from the saved report."""
    src = tc.REPO / "docs/forest/research/programs.md"
    txt = src.read_text()
    i = txt.index("**History, 2016")
    q = re.search(r"«Consumption ([\d, ]+)»", txt[i:])
    vals = [float(v.replace(",", "")) for v in re.findall(r"\d{1,3}(?:,\d{3})*", q.group(1))]
    if len(vals) != 10:
        raise SystemExit(f"USDA consumption quote: {len(vals)} numbers, expected 10 (2016-2025)")
    out = tc.INPUTS / "usda"
    _wcsv(out / "biodiesel_consumption.csv", ["year", "million_litres", "forecast"],
          [(2016 + k, v, int(2016 + k == 2025)) for k, v in enumerate(vals)])
    tc.manifest(out, dataset="USDA FAS attache, Indonesia: Biofuels Annual (report ID2025-0029, 13 August 2025), Table 8 "
                             "biodiesel consumption, million litres, 2016-2025 (2025 forecast)",
                source=tc.source_ref(src), saved_copy="docs/forest/research saved copies: "
                                                      "biodiesel/usda_gain_biofuels_annual_2025.pdf",
                licence="US government report, public distribution")
    tc.log(f"  USDA consumption: {len(vals)} years")


# ── TR-M2's claims, transcribed from fuel-food.md 3.3 and 3.4 (each quote was checked there) ────────────────────
ESDM_CLAIMS = [  # year, amount, unit, who and when, volume stated, saved copy (research archive, fuel-food/)
    (2018, 1.89, "US$ bn", "ESDM EBTKE page, early 2020", "3.75 million kL", "biodiesel/esdm_ebtke_biofuel_dampak.html"),
    (2019, 2.92, "US$ bn", "ESDM EBTKE page, data to 15 January 2020", "6.36 million kL",
     "biodiesel/esdm_ebtke_biofuel_dampak.html"),
    (2020, 2.66, "US$ bn", "EBTKE director-general, 14 January 2021 (Kontan)", "8.46 million kL",
     "biodiesel/kontan_2020_devisa_266.html"),
    (2021, 4.54, "US$ bn", "Dunia Energi, 30 January 2023, comparing with 2022", "9.3 million kL",
     "biodiesel/duniaenergi_2022_12265.html"),
    (2022, 8.34, "US$ bn", "Minister Arifin Tasrif, 30 January 2023 (Dunia Energi)", "10.45 million kL",
     "biodiesel/duniaenergi_2022_12265.html"),
    (2023, 7.9, "US$ bn", "ESDM press release 38.Pers/04/SJI/2024, 16 January 2024", "12.2 million kL",
     "biodiesel/esdm_20240116_devisa_2023.html"),
    (2024, 9.33, "US$ bn", "Minister Bahlil, 3 February 2025 (Kontan)", "13.15 million kL (production)",
     "biodiesel/kontan_2024_biodiesel_1315.html"),
    (2025, 130.21, "Rp trillion", "Minister Bahlil, 8 January 2026 (investortrust)", "14.2 million kL",
     "biodiesel/investortrust_b40_2025_devisa_13021.html"),
]


def claims() -> None:
    out = tc.INPUTS / "claims"
    _wcsv(out / "esdm_savings_claims.csv", ["year", "amount", "unit", "who_when", "volume_stated", "saved_copy"],
          [(*r[:5], f"cases/trade-complexity/data/research-2026-10-28/fuel-food/{r[5]}") for r in ESDM_CLAIMS])
    tc.manifest(out, dataset="ESDM's foreign-exchange savings claims for biodiesel, one per year as fuel-food.md 3.3 "
                             "lists them (the page names the series 'ESDM's year-end release'); TR-M2 shows them as "
                             "claims, labelled with what they count", source="docs/trade/research/fuel-food.md 3.3",
                bi_working_paper={"ref": "Bank Indonesia WP/05/2025 (the authors' views, not BI's)",
                                  "quote": "Across the B30 and B35 periods and into the forecasted B40 phase, the red "
                                           "bars representing export losses are consistently higher than the blue bars "
                                           "representing import savings",
                                  "saved_copy": "cases/trade-complexity/data/research-2026-10-28/fuel-food/biodiesel/"
                                                "bi_wp_05_2025_b50.pdf"})
    tc.log(f"  claims: {len(ESDM_CLAIMS)} transcribed")


if __name__ == "__main__":
    steps = sys.argv[1:] or ["all"]
    if steps == ["all"]:
        steps = ["concordances", "editions", "muv", "wdi", "seki", "bps_tables", "brs", "heesi", "kementan", "lakin",
                 "usgs", "claims", "usda", "sakernas"]
    for s in steps:
        tc.log(f"inputs {s}")
        {"concordances": concordances, "editions": editions, "muv": muv, "wdi": wdi, "seki": seki,
         "seki_refresh": lambda: seki(refresh=True), "bps_tables": bps_tables, "brs": brs, "heesi": heesi,
         "kementan": kementan, "lakin": lakin, "usgs": usgs, "claims": claims, "sakernas": sakernas, "usda": usda}[s]()
