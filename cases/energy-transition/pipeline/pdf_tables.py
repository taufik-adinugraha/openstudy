"""Tables read from published PDFs for the energy-transition study.

Plan: docs/proposal-energy-transition.md, sections 3 and 4.

Every reader here works the same way:
- runs `pdftotext -layout` once per PDF (cached for the process) and parses that text, nothing else;
- maps province names to BPS codes only through provinces.code(), and raises on a name it does not know;
- checks the table against totals printed in the same document, and raises CheckFailed if a check fails;
- returns a tidy DataFrame and a small dict of the totals it checked.

Number formats differ by publisher. ESDM's Statistik Ketenagalistrikan is Indonesian: '.' groups thousands,
',' marks decimals and '-' is zero. HEESI, CELIOS and CREA print English numbers.

Local copies (docs/energy-transition/research/sources/dl/):
  gat2/stat2024.pdf   ESDM, Statistik Ketenagalistrikan 2024 (published Sept 2025)
  gat2/stat2019.pdf   ESDM, Statistik Ketenagalistrikan 2019 (published 2020), from
                      https://gatrik.esdm.go.id/gatrik/gatrik-api//storage/migrasi/download_index/files/c4053-statistik-2019-highres.pdf
  heesi/heesi2025.pdf ESDM, Handbook of Energy & Economic Statistics of Indonesia 2025
  celios/CELIOS_Energy-Transition-Readiness-Index_English-Version.pdf
                      CELIOS, Village Energy Transition Readiness Index 2026 (English)
  crea/EN-CREA_IDN-NOx-hotspots-Mapping-the-invisible.pdf
                      CREA, Mapping the invisible: a satellite reveal of Indonesia's NOx hotspots (Aug 2026)
"""

from __future__ import annotations

import functools
import re
import shutil
import statistics
import subprocess
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np
import pandas as pd

import provinces
from provinces import code


class CheckFailed(ValueError):
    """A parsed table disagrees with itself or with a total printed in the same document."""


def _require(ok: bool, message: str) -> None:
    if not ok:
        raise CheckFailed(message)


_EPS = 1e-6  # float slack when comparing sums of two-decimal figures


# --------------------------------------------------------------------------------------------------
# Text extraction and small parsers shared by every reader
# --------------------------------------------------------------------------------------------------

def _pdftotext() -> str:
    exe = shutil.which("pdftotext") or "/opt/homebrew/bin/pdftotext"
    if not Path(exe).exists():
        raise FileNotFoundError("pdftotext (poppler) not found on PATH or in /opt/homebrew/bin")
    return exe


@functools.lru_cache(maxsize=None)
def _pages_of(path: str) -> tuple[str, ...]:
    out = subprocess.run([_pdftotext(), "-layout", "-enc", "UTF-8", path, "-"], capture_output=True, check=True)
    # Zero-width spaces sit inside some headings (CREA's "Avg NOx"); they carry nothing.
    return tuple(out.stdout.decode("utf-8").replace("\u200b", "").split("\f"))


def _pages(pdf_path) -> tuple[str, ...]:
    """The PDF's pages as `pdftotext -layout` text; index i is PDF page i + 1."""
    path = Path(pdf_path).resolve()
    if not path.is_file():
        raise FileNotFoundError(path)
    return _pages_of(str(path))


def _flat(text: str) -> str:
    return " ".join(text.split())


_DASHES = {"-", "–", "—"}
_ID_NUMBER = re.compile(r"(?:\d{1,3}(?:\.\d{3})+|\d+)(?:,\d+)?")
_EN_NUMBER = re.compile(r"(?:\d{1,3}(?:,\d{3})+|\d+)(?:\.\d+)?")


def id_number(token: str) -> float | None:
    """An Indonesian-format number ('.' thousands, ',' decimals; '-' is zero), or None."""
    if token in _DASHES:
        return 0.0
    if _ID_NUMBER.fullmatch(token):
        return float(token.replace(".", "").replace(",", "."))
    return None


def en_number(token: str) -> float | None:
    """An English-format number (',' thousands, '.' decimals; '-' is zero), or None."""
    if token in _DASHES:
        return 0.0
    if _EN_NUMBER.fullmatch(token):
        return float(token.replace(",", ""))
    return None


def _words(line: str) -> list[tuple[int, int, str]]:
    """(start column, end column, text) for each run of non-spaces."""
    return [(m.start(), m.end(), m.group()) for m in re.finditer(r"\S+", line)]


def _chunks(line: str) -> list[tuple[int, int, str]]:
    """Runs of words joined by single spaces; two or more spaces end a run (a layout column gap)."""
    return [(m.start(), m.end(), m.group()) for m in re.finditer(r"\S+(?: \S+)*", line)]


def _trailing_numbers(line: str, parse, most: int) -> tuple[str, list[float]]:
    """Split a line into its text prefix and up to `most` numbers at its end."""
    words = _words(line)
    nums: list[float] = []
    cut = len(line)
    for x0, _x1, w in reversed(words):
        if len(nums) == most:
            break
        v = parse(w)
        if v is None:
            break
        nums.append(v)
        cut = x0
    return line[:cut], nums[::-1]


def _province(printed: str) -> tuple[str, bool]:
    """BPS code for a printed province name, and whether it is one of the provinces created in 2022 (which
    provinces.code() folds into the province it was carved from)."""
    name = " ".join(printed.split())
    c = code(name)
    if c is None:
        raise ValueError(f"province name not recognised by provinces.code(): {printed!r}")
    own = {provinces.key(s) for s in (*provinces.PROVINCES[c], *provinces.ALIASES.get(c, []))}
    return c, provinces.key(name) not in own


def _table_number(page: str, title: str) -> str:
    """The 'Tabel n' printed nearest above a table's title (numbers change between editions)."""
    flat = _flat(page).upper()
    m = re.search(title, flat)
    found = re.findall(r"\bTABEL\s+(\d+)", flat[:m.start()] if m else flat)
    return found[-1] if found else "?"


# --------------------------------------------------------------------------------------------------
# ESDM, Statistik Ketenagalistrikan: installed capacity by plant type and province
# --------------------------------------------------------------------------------------------------

# Plant-type headings, normalised (upper case; spaces, '-', '*' and '.' removed), and the study's types.
_ESDM_TYPE = {
    # 2020s editions
    "PLTU/MT": "coal",          # steam plants (PLTU) and mine-mouth steam plants (MT)
    "PLTG/GU/MG/MGU": "gas",    # gas turbine, combined cycle, gas engine, mobile gas engine
    "PLTD": "diesel",
    "PLTA/M": "hydro",
    "PLTA/M/MH": "hydro",
    "PLTB": "wind",
    "PLTBIO": "bio",
    "PLTP": "geothermal",
    "PLTS": "solar",
    "PLTGB": "gasified_coal",   # coal gasification
    "PLTLAIN": "other",
    # 2019 and earlier editions split the same plants finer
    "PLTU": "coal",
    "PLTUMT": "coal",
    # PLTU M/G is an oil- or gas-fired steam plant (minyak/gas), so it is not coal. The 2024 edition has no
    # such class; PLN's 600 MW of these units in East Java (Gresik) are not in its PLTU/MT (PLN East Java
    # coal is 2,790 MW in both editions), and its gas class grew by about that amount.
    "PLTUM/G": "gas",
    "PLTG": "gas",
    "PLTGU": "gas",
    "PLTMG": "gas",
    "PLTMGU": "gas",
    "PLTA": "hydro",
    "PLTM": "hydro",            # mini hydro
    "PLTMH": "hydro",           # micro hydro
    "PLTBG": "bio",             # biogas
    "PLTBM": "bio",             # biomass
    "PLTBN": "bio",             # biofuel (bahan bakar nabati)
    "PLTSA": "bio",             # municipal waste
    "PLTHYBRID": "other",
}
_ESDM_TOTALS = {"JUMLAH", "GRANDTOTAL", "TOTAL"}
_ESDM_TITLE = {
    "all": re.compile(r"KAPASITAS TERPASANG PEMBANGKIT TENAGA LISTRIK (?:NASIONAL )?PER JENIS PEMBANGKIT PER PROVINSI"),
    "pln": re.compile(r"KAPASITAS TERPASANG PEMBANGKIT TENAGA LISTRIK PLN PER JENIS PEMBANGKIT PER PROVINSI"),
    "non_pln": re.compile(r"KAPASITAS TERPASANG PEMBANGKIT TENAGA LISTRIK NON PLN PER JENIS PEMBANGKIT PER PROVINSI"),
}
# Owner classes inside the non-PLN table: renewable-energy directorate, captive (izin operasi), independent
# power producers, private utilities, captive licence holders (IUPTLS).
_OWNER_CODES = {"EBTKE", "IO", "IPP", "PPU", "IUPTLS"}


def _font_shift(s: str) -> str:
    """Decode the 2024 edition's owner column. Its font has no Unicode map, so pdftotext emits glyph ids,
    which sit 29 below the character codes: ',33' is IPP, '338' is PPU and ',837/6' is IUPTLS."""
    return "".join(chr(ord(ch) + 29) for ch in s)


def _normalise_heading(text: str) -> str:
    return re.sub(r"[\s\-*.]", "", text.upper())


def _esdm_headings(lines: list[str]) -> list[tuple[int, int, str]]:
    """Plant-type and total headings in a table's header lines, left to right, as (x0, x1, heading)."""
    phrases = []  # [line, x0, x1, text]
    for i, line in enumerate(lines):
        words = _words(line)
        j = 0
        while j < len(words):
            x0, x1, text = words[j]
            # 'PLT Bio', 'PLT Lain', 'PLTU MT', 'Grand Total' are one heading; 'PLTBg PLTBm' are two.
            while j + 1 < len(words) and words[j + 1][0] == x1 + 1 and not words[j + 1][2].upper().startswith("PLT"):
                j += 1
                x1, text = words[j][1], f"{text} {words[j][2]}"
            phrases.append([i, x0, x1, text])
            j += 1
    # A heading broken over lines ('PLTG/GU/MG/' over 'MGU', 'PLTU-' over 'M/G', 'PLT' over 'Hybrid') takes the
    # nearest fragment below it that overlaps it and is not a heading in its own right.
    absorbed: set[int] = set()
    for a_idx, a in enumerate(phrases):
        if a_idx in absorbed:
            continue
        up = a[3].upper()
        if not (up == "PLT" or (up.startswith("PLT") and up.endswith(("/", "-")))):
            continue
        for b_idx, b in enumerate(phrases):
            if (b_idx in absorbed or b[0] <= a[0] or b[0] > a[0] + 3 or b[1] > a[2] + 1 or a[1] > b[2] + 1):
                continue
            norm_b = _normalise_heading(b[3])
            if norm_b in _ESDM_TYPE or norm_b in _ESDM_TOTALS:
                continue
            a[3] = a[3] + ("" if up.endswith(("/", "-")) else " ") + b[3]
            a[1], a[2] = min(a[1], b[1]), max(a[2], b[2])
            absorbed.add(b_idx)
            break
    cols = []
    for idx, (_line, x0, x1, text) in enumerate(phrases):
        if idx in absorbed:
            continue
        norm = _normalise_heading(text)
        if norm in _ESDM_TYPE or norm in _ESDM_TOTALS:
            cols.append((x0, x1, norm))
        elif norm.startswith("PLT"):
            raise CheckFailed(f"unknown plant-type heading {text!r}")
    return sorted(cols)


def _assign_columns(rights: list[int], refs: list[float]) -> list[int]:
    """Column index for each token (left to right): the order-keeping match of token right edges to column
    right edges with the least total distance."""
    n, m = len(rights), len(refs)
    inf = float("inf")
    best = [[0.0] * (m + 1)] + [[inf] * (m + 1) for _ in range(n)]
    for i in range(1, n + 1):
        for j in range(i, m + 1):
            best[i][j] = min(best[i][j - 1], best[i - 1][j - 1] + abs(rights[i - 1] - refs[j - 1]))
    out = []
    i, j = n, m
    while i > 0:
        if j > i and best[i][j] == best[i][j - 1]:
            j -= 1
            continue
        out.append(j - 1)
        i -= 1
        j -= 1
    return out[::-1]


@dataclass
class _Row:
    kind: str                  # 'province', 'total', 'owner' or 'numbers'
    line: int
    label: str = ""            # province name as printed, the total's label, or the owner code
    label_chunks: list = field(default_factory=list)
    tokens: list = field(default_factory=list)   # (x0, x1, value) for each printed cell, left to right
    cells: dict = field(default_factory=dict)    # heading -> value


@dataclass
class _Page:
    index: int
    labelled: bool
    headings: list[str]
    rows: list[_Row]
    garbled_owner_lines: int = 0
    stray: list[str] = field(default_factory=list)


def _esdm_line_kind(line: str, labelled: bool) -> str:
    words = _words(line)
    if not words:
        return "blank"
    first = words[0][2]
    if "STATISTIK KETENAGALISTRIKAN" in line.upper():
        return "furniture"                      # running head with the page number (2019 layout)
    if len(words) == 1 and re.fullmatch(r"\d{1,3}", first):
        return "furniture"                      # page number alone on a line
    if _font_shift(first) in _OWNER_CODES:
        return "garbled_owner"
    if first in _OWNER_CODES:
        return "owner"
    if labelled and re.fullmatch(r"\d{1,2}\.?", first) and len(words) > 1:
        return "province"
    if first.upper() in {"INDONESIA", "TOTAL"}:
        return "total"
    if all(id_number(w[2]) is not None for w in words):
        return "numbers"
    return "text"


def _esdm_page(text: str, index: int) -> _Page:
    lines = text.split("\n")
    # Left halves and single-page tables carry province names under a PROVINSI heading; the right half of a
    # two-page spread (2019 layout) carries numbers only.
    labelled = any(re.search(r"\bPRO[PV]INSI\b", ln.upper()) for ln in lines)
    kinds = [_esdm_line_kind(ln, labelled) for ln in lines]
    row_kinds = {"province", "total", "owner"} if labelled else {"numbers"}
    first_row = next((i for i, k in enumerate(kinds) if k in row_kinds), None)
    _require(first_row is not None, f"PDF page {index + 1}: no table rows found")
    top = 0
    for i in range(first_row):  # headings start below the title, whose last line ends 'TAHUN 2024'
        if re.search(r"\bTAHUN\s+\d{4}\b", lines[i].upper()):
            top = i + 1
    heads = _esdm_headings(lines[top:first_row])
    _require(len(heads) > 0, f"PDF page {index + 1}: no plant-type headings found")
    page = _Page(index=index, labelled=labelled, headings=[h for _x0, _x1, h in heads], rows=[])

    texts: dict[int, list] = {}
    for i in range(first_row, len(lines)):
        kind = kinds[i]
        if kind in ("blank", "furniture"):
            continue
        if kind == "garbled_owner":
            # 2024 non-PLN table: one line per owner class (IPP, PPU, IUPTLS) under each province. Their
            # figures are drawn in a font pdftotext cannot read, so only the owner label (as ',33', '338',
            # ',837/6') and a few unreadable glyphs come through. The province line above already carries
            # the province's total for each plant type, which is all this table is read for.
            page.garbled_owner_lines += 1
            continue
        if kind == "text":
            texts[i] = _chunks(lines[i])        # wrapped province names, notes
            continue
        words = _words(lines[i])
        row = _Row(kind=kind, line=i)
        rest = words[1:] if kind == "province" else words
        if kind == "owner":
            row.label, rest = words[0][2], words[1:]
        label_words = []
        for x0, x1, w in rest:
            v = id_number(w)
            if v is None and not row.tokens:
                label_words.append((x0, x1, w))
            elif v is not None:
                row.tokens.append((x0, x1, v))
            else:
                page.stray.append(f"{w!r} after the figures on PDF page {index + 1}")
        if kind in ("province", "total"):
            chunks = []
            for x0, x1, w in label_words:
                if chunks and x0 - chunks[-1][1] <= 1:
                    chunks[-1] = (chunks[-1][0], x1, f"{chunks[-1][2]} {w}")
                else:
                    chunks.append((x0, x1, w))
            row.label_chunks = chunks
            if kind == "total":
                row.label = " ".join(c[2] for c in chunks)
        page.rows.append(row)
        if kind == "total":
            break

    # Province names: the Indonesian name column is where most rows start their name. A name wrapped over two
    # lines (2019: 'Kepulauan Bangka' / 'Belitung') sits on the lines just above and below its figures.
    starts = [r.label_chunks[0][0] for r in page.rows if r.kind == "province" and r.label_chunks]
    if starts:
        name_x = statistics.mode(starts)
        for r in page.rows:
            if r.kind != "province":
                continue
            own = [c for c in r.label_chunks if abs(c[0] - name_x) <= 3]
            if own:
                r.label = own[0][2]
                continue
            parts = []
            for nb in (r.line - 1, r.line + 1):
                parts += [c[2] for c in texts.get(nb, []) if abs(c[0] - name_x) <= 3]
            _require(parts, f"PDF page {index + 1}, line {r.line + 1}: province row without a name")
            r.label = " ".join(parts)

    # Columns: right edges of the cells in rows that fill every column; other rows are matched to those.
    n = len(page.headings)
    full = [r for r in page.rows if len(r.tokens) == n]
    _require(full, f"PDF page {index + 1}: no row fills all {n} columns {page.headings}")
    refs = [statistics.median(r.tokens[j][1] for r in full) for j in range(n)]
    gaps = [b - a for a, b in zip(refs, refs[1:])]
    reach = max(3.0, 0.45 * min(gaps)) if gaps else 3.0
    for r in page.rows:
        _require(len(r.tokens) <= n, f"PDF page {index + 1}, line {r.line + 1}: more figures than columns")
        cols = _assign_columns([t[1] for t in r.tokens], refs)
        for (x0, x1, v), j in zip(r.tokens, cols):
            _require(abs(x1 - refs[j]) <= reach,
                     f"PDF page {index + 1}, line {r.line + 1}: figure at column {x1} fits no heading")
            r.cells[page.headings[j]] = v

    # A figure printed a line off its row comes out as a line of its own: on a labelled page it has no label,
    # on a right half it lacks the row total. It belongs to the neighbouring row whose cell is empty there.
    total_heading = next((h for h in page.headings if h in _ESDM_TOTALS), None)
    if labelled:
        is_fragment = [r.kind == "numbers" for r in page.rows]
    else:
        is_fragment = [total_heading is not None and total_heading not in r.cells for r in page.rows]
    for k, r in enumerate(page.rows):
        if not is_fragment[k]:
            continue
        homes = [nb for nb in (k - 1, k + 1) if 0 <= nb < len(page.rows) and not is_fragment[nb]
                 and all(h not in page.rows[nb].cells for h in r.cells)]
        _require(len(homes) == 1, f"PDF page {index + 1}, line {r.line + 1}: cannot place figures {r.cells}")
        page.rows[homes[0]].cells.update(r.cells)
    page.rows = [r for k, r in enumerate(page.rows) if not is_fragment[k]]
    return page


@dataclass
class _EsdmTable:
    owner: str
    number: str
    pages: list[int]
    headings: list[str]
    total: str
    rows: list[_Row]
    unit: float
    garbled_owner_lines: int
    stray: list[str]


def _esdm_table(pages: tuple[str, ...], owner: str, edition: int) -> _EsdmTable:
    """Find a capacity-by-province table by its title (numbers change between editions) and read it."""
    title = _ESDM_TITLE[owner]
    start = next((i for i, p in enumerate(pages)
                  if title.search(_flat(p).upper()) and re.search(r"(?m)^\s*1\.?\s+ACEH\b", p.upper())), None)
    _require(start is not None, f"{owner}: no page carries the title {title.pattern!r} and a table under it")
    _require(re.search(rf"\bTAHUN\s+{edition}\b", _flat(pages[start]).upper()) is not None,
             f"{owner}: the table on PDF page {start + 1} is not for {edition}")
    number = _table_number(pages[start], title.pattern)

    rows: list[_Row] = []
    headings: list[str] = []
    used: list[int] = []
    garbled, stray = 0, []
    left: _Page | None = None
    i = start
    while True:
        _require(i < len(pages) and i < start + 12, f"{owner}: no total row within 12 pages of PDF page {start + 1}")
        page = _esdm_page(pages[i], i)
        used.append(i)
        garbled += page.garbled_owner_lines
        stray += page.stray
        has_total = any(h in _ESDM_TOTALS for h in page.headings)
        if page.labelled and has_total:
            _require(left is None, f"{owner}: left half on PDF page {left.index + 1 if left else 0} has no right half")
            rows += page.rows
        elif page.labelled:
            _require(left is None, f"{owner}: two left halves in a row at PDF page {i + 1}")
            left = page
        else:
            # Right half of a two-page spread: no names, rows in the same order as the left half.
            _require(left is not None, f"{owner}: PDF page {i + 1} has figures but no province names before it")
            _require(len(left.rows) == len(page.rows),
                     f"{owner}: PDF pages {left.index + 1} and {i + 1} have {len(left.rows)} and {len(page.rows)} rows")
            _require(not set(left.headings) & set(page.headings), f"{owner}: halves repeat a heading")
            for a, b in zip(left.rows, page.rows):
                a.cells.update(b.cells)
            rows += left.rows
            left = None
        for h in page.headings:
            if h not in headings:
                headings.append(h)
        if left is None and any(r.kind == "total" for r in rows):
            break
        i += 1

    totals = [h for h in headings if h in _ESDM_TOTALS]
    _require(len(totals) == 1, f"{owner}: expected one total column, found {totals}")
    decimals = any(v != int(v) for r in rows for v in r.cells.values())
    return _EsdmTable(owner=owner, number=number, pages=used, headings=headings,
                      total=totals[0], rows=rows, unit=0.01 if decimals else 1.0,
                      garbled_owner_lines=garbled, stray=stray)


def _row_gap(cells: dict, total: str) -> tuple[float, int]:
    """Gap between a row's cells and its printed total, and how many printed figures rounding touches."""
    parts = [v for h, v in cells.items() if h != total]
    return abs(sum(parts) - cells[total]), sum(1 for v in parts if v) + 1


def esdm_capacity(pdf_path, edition: int) -> tuple[pd.DataFrame, dict]:
    """Installed capacity (MW) by plant type and province, for all owners, PLN and non-PLN.

    Reads ESDM's Statistik Ketenagalistrikan: the national, PLN and non-PLN tables of installed capacity per
    plant type per province (Tabel 22, 24 and 25 in the 2024 edition; 4, 6 and 7 in 2019), found by title.
    Non-PLN includes captive plants. Provinces created in 2022 are summed into their parent.

    Returns columns province_code, owner ('all' | 'pln' | 'non_pln'), plant_type, mw. A plant type appears for
    an owner only if that owner's table has a column for it.

    Rounding: the 2024 tables print whole MW, so a column of 38 provinces can miss its INDONESIA figure by
    several MW (PLN gas: 18,801 against 18,804). A gap fails only if rounding cannot explain it, that is if it
    exceeds half a unit for each non-zero figure involved; gaps above 2 MW are listed in checks.
    """
    pages = _pages(pdf_path)
    tables = {owner: _esdm_table(pages, owner, edition) for owner in ("all", "pln", "non_pln")}
    checks: dict = {"edition": edition, "tables": {}, "indonesia_mw": {}}
    worst = {"row_types_vs_total": 0.0, "provinces_vs_indonesia": 0.0, "all_vs_pln_plus_non_pln": 0.0}
    over_2mw, defects, ignored, folded = [], [], {}, {}
    by_code: dict[str, dict[str, dict[str, float]]] = {}

    for owner, t in tables.items():
        span = f"p. {t.pages[0] + 1}" if len(t.pages) == 1 else f"pp. {t.pages[0] + 1}-{t.pages[-1] + 1}"
        checks["tables"][owner] = f"Tabel {t.number}, PDF {span}"
        for r in t.rows:
            for h in t.headings:  # an empty cell in an owner breakdown line means none
                r.cells.setdefault(h, 0.0)
        provs = [r for r in t.rows if r.kind == "province"]
        tot = [r for r in t.rows if r.kind == "total"]
        _require(len(tot) == 1, f"{owner}: expected one INDONESIA row, found {len(tot)}")
        tot = tot[0]

        # 1. Each row's plant types add up to its printed total.
        broken = False
        for r in t.rows:
            gap, figures = _row_gap(r.cells, t.total)
            if gap <= 0.5 * t.unit * figures + _EPS:
                worst["row_types_vs_total"] = max(worst["row_types_vs_total"], gap)
            else:
                _require(r.kind == "total" and owner == "non_pln",
                         f"{owner}: row {r.label!r} misses its printed total by {gap:,.2f} MW")
                broken = True

        # 2. Owner breakdown lines (2019 layout) add up to the province line above them.
        current, subs = None, []
        for r in t.rows + [_Row(kind="end", line=-1)]:
            if r.kind == "owner":
                subs.append(r)
                continue
            if current is not None and subs:
                for h in t.headings:
                    gap = abs(sum(s.cells[h] for s in subs) - current.cells[h])
                    _require(gap <= 0.5 * t.unit * (len(subs) + 1) + _EPS,
                             f"{owner}: owner lines under {current.label!r} miss its {h} by {gap:,.2f} MW")
            current, subs = (r if r.kind == "province" else None), []

        # 3. Provinces add up to the INDONESIA row, by plant type and in total.
        printed, derived = dict(tot.cells), 0
        if broken:
            # 2024, Tabel 25: the INDONESIA line prints '- 37 - 2 - 3 - 0 - -' under the plant types, a copy of
            # Papua Barat Daya's IUPTLS line above it that adds to 42, not to the 53,240 printed as its total.
            # The by-type national figures are taken as national minus PLN (Tabel 22 minus Tabel 24); the
            # printed total is still checked as it stands.
            a_tot = next(r for r in tables["all"].rows if r.kind == "total").cells
            p_tot = next(r for r in tables["pln"].rows if r.kind == "total").cells
            minus = {h: a_tot.get(h, 0.0) - p_tot.get(h, 0.0) for h in t.headings if h != t.total}
            minus[t.total] = a_tot[tables["all"].total] - p_tot[tables["pln"].total]
            _require(abs(minus[t.total] - printed[t.total]) <= 0.5 * t.unit * 2 + _EPS,
                     f"non_pln: national minus PLN is {minus[t.total]:,.0f} MW, Tabel {t.number} prints {printed[t.total]:,.0f}")
            defects.append(f"Tabel {t.number}: INDONESIA row's plant-type cells read "
                           f"{[printed[h] for h in t.headings if h != t.total]} (sum "
                           f"{sum(printed[h] for h in t.headings if h != t.total):,.0f}) against a printed total of "
                           f"{printed[t.total]:,.0f}; plant types checked against Tabel {tables['all'].number} "
                           f"minus Tabel {tables['pln'].number} instead")
            printed = {**minus, t.total: printed[t.total]}
            derived = 1
        for h in t.headings:
            s = sum(r.cells[h] for r in provs)
            gap = abs(s - printed[h])
            figures = sum(1 for r in provs if r.cells[h]) + 1 + (derived if h != t.total else 0)
            _require(gap <= 0.5 * t.unit * figures + _EPS,
                     f"{owner}: provinces sum to {s:,.2f} MW under {h}, the INDONESIA row gives {printed[h]:,.2f}")
            worst["provinces_vs_indonesia"] = max(worst["provinces_vs_indonesia"], gap)
            if gap > 2.0:
                over_2mw.append(f"{owner} {h}: provinces {s:,.0f}, INDONESIA {printed[h]:,.0f}")
        checks["indonesia_mw"][owner] = round(printed[t.total], 2)

        # Province rows to BPS codes; provinces created in 2022 are summed into their parent.
        by_code[owner] = {}
        for r in provs:
            c, is_folded = _province(r.label)
            if is_folded:
                folded[r.label.title()] = c
            dest = by_code[owner].setdefault(c, {})
            for h in t.headings:
                if h != t.total:
                    dest[_ESDM_TYPE[h]] = dest.get(_ESDM_TYPE[h], 0.0) + r.cells[h]
        missing = sorted(set(provinces.CODES) - set(by_code[owner]))
        _require(not missing, f"{owner}: no row for provinces {missing}")
        if t.garbled_owner_lines:
            ignored[f"{owner}_unreadable_owner_lines"] = t.garbled_owner_lines
        if t.stray:
            ignored[f"{owner}_stray_text"] = t.stray

    # 4. National = PLN + non-PLN in every province row and column. A province the PLN or non-PLN table leaves
    # out counts as zero there (2024: Tabel 25 has no row for Papua Pegunungan, whose 18 MW are all PLN). The
    # three tables are compiled separately and can disagree by more than rounding (2019: Riau Islands hybrid,
    # 0.30 MW national against 0.35 non-PLN); such gaps are listed, and only a gap over 2 MW fails.
    rows_of = {o: {provinces.key(r.label): r for r in t.rows if r.kind == "province"} for o, t in tables.items()}
    a = tables["all"]
    unit = max(t.unit for t in tables.values())
    absent, disagree = {}, []
    for o in ("pln", "non_pln"):
        _require(set(rows_of[o]) <= set(rows_of["all"]), f"{o}: a province row the national table lacks")
        _require(set(tables[o].headings) - {tables[o].total} <= set(a.headings), f"{o}: a column the national table lacks")
        gone = [rows_of["all"][k].label for k in rows_of["all"] if k not in rows_of[o]]
        if gone:
            absent[o] = gone
    for k, ra in rows_of["all"].items():
        for h in a.headings:
            parts = 0.0
            for o in ("pln", "non_pln"):
                r = rows_of[o].get(k)
                parts += r.cells.get(tables[o].total if h == a.total else h, 0.0) if r else 0.0
            gap = abs(ra.cells[h] - parts)
            if gap > 1.5 * unit + _EPS:
                _require(gap <= 2.0, f"{ra.label}, {h}: national {ra.cells[h]:,.2f} MW, PLN + non-PLN {parts:,.2f}")
                disagree.append(f"{ra.label} {h}: national {ra.cells[h]:,.2f} MW, PLN + non-PLN {parts:,.2f}")
            worst["all_vs_pln_plus_non_pln"] = max(worst["all_vs_pln_plus_non_pln"], gap)

    records = [(c, o, ty, round(mw, 3)) for o in by_code for c in sorted(by_code[o])
               for ty, mw in sorted(by_code[o][c].items())]
    df = pd.DataFrame(records, columns=["province_code", "owner", "plant_type", "mw"])
    checks["frame_mw"] = {o: round(float(df.loc[df["owner"] == o, "mw"].sum()), 2) for o in tables}
    checks["max_gap_mw"] = {k: round(v, 3) for k, v in worst.items()}
    if over_2mw:
        checks["gaps_over_2_mw_within_rounding"] = over_2mw
    checks["folded_into_parent"] = folded
    if absent:
        checks["rows_absent"] = absent
    if disagree:
        defects.append("national and PLN + non-PLN tables disagree beyond rounding: " + "; ".join(disagree))
    if defects:
        checks["source_defects"] = defects
    if ignored:
        checks["ignored"] = ignored
    return df, checks


# --------------------------------------------------------------------------------------------------
# ESDM, Statistik Ketenagalistrikan: electrification ratio by province
# --------------------------------------------------------------------------------------------------

def esdm_electrification(pdf_path, edition: int) -> tuple[pd.DataFrame, dict]:
    """Household electrification ratio (%) by province (Tabel 7 in 2024, Tabel 18 in 2019; found by title).

    The table prints households electrified by PLN (a) and by others (b), all households (c) and the ratio
    (a+b)/c. Provinces created in 2022 are not recombined into their parent: the frame keeps the parent's own
    row, and checks lists the others. Returns columns province_code, ratio_pct; checks['national_ratio_pct']
    is the national figure.
    """
    pages = _pages(pdf_path)
    title = "RASIO ELEKTRIFIKASI PER PROVINSI"
    start = next((i for i, p in enumerate(pages)
                  if title in _flat(p).upper() and re.search(r"(?m)\b1\.?\s+Aceh\s+[\d.]+\s", p)), None)
    _require(start is not None, f"no page carries {title!r} and a table under it")
    _require(re.search(rf"\bTAHUN\s+{edition}\b", _flat(pages[start]).upper()) is not None,
             f"the electrification table on PDF page {start + 1} is not for {edition}")
    number = _table_number(pages[start], title)
    lines = pages[start].split("\n")

    # Rows end in four figures (a, b, c, ratio) after a row number and a name. Narrative text may sit to the
    # left on the same line (2024 layout); it is separated by a wide gap and ignored.
    entries = []  # dict(line, kind, no, name, name_x, nums)
    for i, line in enumerate(lines):
        prefix, nums = _trailing_numbers(line, id_number, 4)
        if nums and len(nums) != 4:
            nums = []
            prefix = line
        m = re.search(r"(?:^|\s{2,})(\d{1,2})\.?\s+([A-Za-z][A-Za-z.\- ]*[A-Za-z.])\s*$", prefix)
        t = re.search(r"(?:^|\s{2,})(TOTAL INDONESIA|INDONESIA|JUMLAH)\s*$", prefix.upper())
        bare = re.fullmatch(r"\s*(\d{1,2})\.?\s*", prefix)
        if t and nums:
            entries.append(dict(line=i, kind="total", name="INDONESIA", nums=nums))
        elif m:
            entries.append(dict(line=i, kind="province", no=int(m.group(1)), name=m.group(2).strip(),
                                name_x=m.start(2), nums=nums))
        elif bare and nums:
            entries.append(dict(line=i, kind="province", no=int(bare.group(1)), name="", nums=nums))
        elif nums and not prefix.strip():
            entries.append(dict(line=i, kind="numbers", nums=nums))
    _require(any(e["kind"] == "total" for e in entries), "no TOTAL INDONESIA row")
    last = max(k for k, e in enumerate(entries) if e["kind"] == "total")
    entries = entries[:last + 1]

    # Figures printed a line away from their name (2024: Banten) belong to the neighbouring row that has none.
    for k, e in enumerate(entries):
        if e["kind"] != "numbers":
            continue
        homes = [nb for nb in (k - 1, k + 1) if 0 <= nb < len(entries)
                 and entries[nb]["kind"] == "province" and not entries[nb]["nums"]]
        _require(len(homes) == 1, f"PDF page {start + 1}, line {e['line'] + 1}: cannot place figures {e['nums']}")
        entries[homes[0]]["nums"] = e["nums"]
    entries = [e for e in entries if e["kind"] != "numbers"]

    # Names wrapped over two lines (2019: 'Kepulauan Bangka' / 'Belitung') sit just above and below the figures.
    name_x = statistics.mode(e["name_x"] for e in entries if e.get("name_x") is not None)
    for e in entries:
        if e["kind"] == "province" and not e["name"]:
            parts = [c[2] for nb in (e["line"] - 1, e["line"] + 1) if 0 <= nb < len(lines)
                     for c in _chunks(lines[nb]) if abs(c[0] - name_x) <= 3 and not re.search(r"\d", c[2])]
            _require(parts, f"PDF page {start + 1}, line {e['line'] + 1}: row without a name")
            e["name"] = " ".join(parts)
        _require(len(e["nums"]) == 4, f"PDF page {start + 1}: row {e['name']!r} lacks its figures")

    provs = [e for e in entries if e["kind"] == "province"]
    total = next(e for e in entries if e["kind"] == "total")
    _require([e["no"] for e in provs] == list(range(1, len(provs) + 1)),
             f"row numbers are not 1..{len(provs)}: {[e['no'] for e in provs]}")

    # 1. Each row's ratio is (a + b) / c, to the two decimals printed.
    worst = 0.0
    for e in provs + [total]:
        a, b, c, ratio = e["nums"]
        calc = 100 * (a + b) / c
        worst = max(worst, abs(calc - ratio))
        _require(abs(calc - ratio) <= 0.0051, f"{e['name']}: (a+b)/c is {calc:.3f}%, the table prints {ratio}")
    # 2. Households add up to the TOTAL INDONESIA row exactly.
    for j, what in enumerate(("PLN households", "non-PLN households", "households")):
        s = sum(e["nums"][j] for e in provs)
        _require(s == total["nums"][j], f"{what}: provinces sum to {s:,.0f}, TOTAL INDONESIA prints {total['nums'][j]:,.0f}")

    own, folded, groups = {}, {}, {}
    for e in provs:
        c, is_folded = _province(e["name"])
        groups.setdefault(c, []).append(e["nums"])
        if is_folded:
            folded[e["name"]] = {"parent": c, "ratio_pct": e["nums"][3], "households": int(e["nums"][2])}
        else:
            _require(c not in own, f"two rows for province {c}")
            own[c] = e["nums"][3]
    missing = sorted(set(provinces.CODES) - set(own))
    _require(not missing, f"no row for provinces {missing}")

    checks: dict = {
        "edition": edition,
        "table": f"Tabel {number}, PDF p. {start + 1}",
        "national_ratio_pct": total["nums"][3],
        "households": int(total["nums"][2]),
        "rows": len(provs),
        "max_gap_ratio_vs_households_pct": round(worst, 4),
    }
    if folded:
        checks["folded_rows_not_in_frame"] = folded
        # This table prints households, so a household-weighted ratio over a parent and its children exists.
        checks["household_weighted_with_folded"] = {
            c: round(100 * sum(a + b for a, b, _c, _r in groups[c]) / sum(hh for _a, _b, hh, _r in groups[c]), 2)
            for c in sorted({f["parent"] for f in folded.values()})}
    # Amendment A4: a parent with provinces carved out of it in 2022 gets the household-weighted ratio over
    # itself and them, so the ratio covers the same land as every other figure on the 34 provinces.
    ratio = dict(own)
    for c in {f["parent"] for f in folded.values()}:
        ratio[c] = 100 * sum(a + b for a, b, _c, _r in groups[c]) / sum(hh for _a, _b, hh, _r in groups[c])
    df = pd.DataFrame([(c, ratio[c], c in {f["parent"] for f in folded.values()}) for c in sorted(ratio)],
                      columns=["province_code", "ratio_pct", "household_weighted"])
    return df, checks


# --------------------------------------------------------------------------------------------------
# HEESI 2025 (ESDM): renewable capacity by province, EV charging by province
# --------------------------------------------------------------------------------------------------

_HEESI_LEFT = [("Hydro", "hydro"), ("Mini", "mini_hydro"), ("Micro", "micro_hydro"), ("Geothermal", "geothermal"),
               ("Solar", "solar"), ("Wind", "wind"), ("Biogas", "biogas"), ("Biomass", "biomass")]
_HEESI_RIGHT = [("Biofuel", "biofuel"), ("Waste", "waste"), ("Diesel", "diesel"), ("Steam", "steam"),
                ("Gas", "gas"), ("Gasification", "coal_gasification"), ("Gas-Steam", "combined_cycle"),
                ("Engine", "gas_engine"), ("Other", "other"), ("Total", "total")]
# Renewable columns. Waste-to-energy counts as bioenergy in ESDM's renewable statistics.
HEESI_RENEWABLE = ("hydro", "mini_hydro", "micro_hydro", "geothermal", "solar", "wind",
                   "biogas", "biomass", "biofuel", "waste")


def _check_heading_order(lines: list[str], anchors: list[tuple[str, str]], where: str) -> None:
    """The header words must appear left to right in the order the columns are read."""
    words = [w for ln in lines for w in _words(ln)]
    x = -1
    for anchor, _col in anchors:
        hits = sorted(w[0] for w in words if w[2] == anchor and w[0] > x)
        _require(hits, f"{where}: heading {anchor!r} not found where expected")
        x = hits[0]


def heesi_renewable_capacity(pdf_path) -> tuple[pd.DataFrame, dict]:
    """Renewable installed capacity (MW) by province and technology, HEESI 2025 table 6.4.9.

    The table spans two pages; the second has no province names and is matched row by row. The printed
    province codes are the Ministry of Home Affairs' (91 Papua, 92 West Papua, ...), not BPS codes, so rows
    are matched by name. Provinces created in 2022 are summed into their parent. Returns columns
    province_code, technology (one of HEESI_RENEWABLE), mw.
    """
    pages = _pages(pdf_path)
    title = "Power Plant Installed Capacity by Province"
    start = next((i for i, p in enumerate(pages) if title in _flat(p) and re.search(r"(?m)^\s*11\s+Aceh\s+", p)), None)
    _require(start is not None and start + 1 < len(pages), f"HEESI: no page carries {title!r} and its table")
    left_lines = pages[start].split("\n")
    right_lines = pages[start + 1].split("\n")

    left = []  # (printed code, name, values); every line from the first row to Total must be a row
    first_left = None
    for i, line in enumerate(left_lines):
        prefix, nums = _trailing_numbers(line, en_number, len(_HEESI_LEFT))
        full = len(nums) == len(_HEESI_LEFT)
        m = re.fullmatch(r"\s*(\d{2})\s+(\S.*?)\s*", prefix) if full else None
        if m or (full and prefix.strip() == "Total"):
            first_left = i if first_left is None else first_left
            left.append((m.group(1), m.group(2), nums) if m else ("", "Total", nums))
            if not m:
                break
        elif first_left is not None and line.strip():
            raise CheckFailed(f"HEESI PDF p. {start + 1}, line {i + 1}: unreadable row {line.strip()!r}")
    _require(first_left is not None and left[-1][1] == "Total", f"HEESI PDF p. {start + 1}: no rows ending in Total")
    title_line = next(i for i, ln in enumerate(left_lines) if title in ln)
    _check_heading_order(left_lines[title_line + 1:first_left], _HEESI_LEFT, f"HEESI PDF p. {start + 1}")

    right, first_right = [], None
    for i, line in enumerate(right_lines):
        words = _words(line)
        if words and all(en_number(w[2]) is not None for w in words) and len(words) == len(_HEESI_RIGHT):
            right.append([en_number(w[2]) for w in words])
            first_right = i if first_right is None else first_right
            if len(right) == len(left):
                break
        elif first_right is not None and words and any(re.search(r"\d", w[2]) for w in words):
            raise CheckFailed(f"HEESI PDF p. {start + 2}, line {i + 1}: unexpected row {line.strip()!r}")
    _require(first_right is not None, f"HEESI PDF p. {start + 2}: no rows")
    mw_line = max(i for i in range(first_right) if "(MW)" in right_lines[i])
    _check_heading_order(right_lines[mw_line + 1:first_right], _HEESI_RIGHT, f"HEESI PDF p. {start + 2}")
    _require(len(right) == len(left) and left[-1][1] == "Total",
             f"HEESI: {len(left)} rows with names, {len(right)} rows on the facing page")

    cols = [c for _a, c in _HEESI_LEFT] + [c for _a, c in _HEESI_RIGHT]
    rows = [(pc, name, dict(zip(cols, lv + rv))) for (pc, name, lv), rv in zip(left, right)]
    provs, total = rows[:-1], rows[-1][2]

    # 1. Each province's technologies add up to its Total column; 2. provinces add up to the Total row.
    row_gap = 0.0
    for _pc, name, v in provs + [rows[-1]]:
        parts = [v[c] for c in cols if c != "total"]
        gap = abs(sum(parts) - v["total"])
        _require(gap <= 0.005 * (sum(1 for p in parts if p) + 1) + _EPS, f"HEESI {name}: technologies miss Total by {gap:.2f} MW")
        row_gap = max(row_gap, gap)
    col_gap = 0.0
    for c in cols:
        gap = abs(sum(v[c] for _pc, _n, v in provs) - total[c])
        _require(gap <= 0.005 * (len(provs) + 1) + _EPS, f"HEESI {c}: provinces sum {gap:.2f} MW away from the Total row")
        col_gap = max(col_gap, gap)

    out: dict[str, dict[str, float]] = {}
    folded, code_mismatch = {}, []
    for pc, name, v in provs:
        c, is_folded = _province(name)
        if is_folded:
            folded[name] = c
        # Home Affairs and BPS codes agree outside Papua (11-82); in Papua they do not, which is why names decide.
        if int(pc) < 90 and pc != c:
            code_mismatch.append((name, pc, c))
        dest = out.setdefault(c, {})
        for t in HEESI_RENEWABLE:
            dest[t] = dest.get(t, 0.0) + v[t]
    _require(not code_mismatch, f"HEESI: name and printed code disagree: {code_mismatch}")
    missing = sorted(set(provinces.CODES) - set(out))
    _require(not missing, f"HEESI: no row for provinces {missing}")

    checks = {
        "table": f"6.4.9, PDF pp. {start + 1}-{start + 2}",
        "rows": len(provs),
        "total_row_mw": {t: total[t] for t in HEESI_RENEWABLE},
        "renewable_mw": round(sum(total[t] for t in HEESI_RENEWABLE), 2),
        "all_plants_mw": total["total"],
        "max_gap_mw": {"row_vs_total_column": round(row_gap, 3), "provinces_vs_total_row": round(col_gap, 3)},
        "folded_into_parent": folded,
    }
    df = pd.DataFrame([(c, t, round(out[c][t], 3)) for c in sorted(out) for t in HEESI_RENEWABLE],
                      columns=["province_code", "technology", "mw"])
    return df, checks


def heesi_ev_charging(pdf_path) -> tuple[pd.DataFrame, dict]:
    """Public EV charging stations (SPKLU) and battery-swap stations (SPBKLU) by province, HEESI 2025 6.4.6.

    Provinces created in 2022 are summed into their parent. Returns columns province_code, spklu, spbklu.
    """
    pages = _pages(pdf_path)
    title = "Number of EV Charging Station and Public Battery"
    start = next((i for i, p in enumerate(pages) if title in _flat(p) and re.search(r"(?m)^\s*Aceh\s+\d", p)), None)
    _require(start is not None, f"HEESI: no page carries {title!r} and its table")
    lines = pages[start].split("\n")
    head = next(i for i, ln in enumerate(lines) if "Province" in ln and "EV Charging Station" in ln)
    rows, total = [], None
    for line in lines[head + 1:]:
        if not line.strip():
            continue
        prefix, nums = _trailing_numbers(line, en_number, 2)
        _require(len(nums) == 2 and re.fullmatch(r"\s*[A-Za-z][A-Za-z .]*", prefix) is not None,
                 f"HEESI 6.4.6: unreadable row {line.strip()!r}")
        name = prefix.strip()
        if name == "Total":
            total = nums
            break
        rows.append((name, nums))
    _require(total is not None, "HEESI 6.4.6: no Total row")
    sums = [sum(r[1][j] for r in rows) for j in (0, 1)]
    _require(sums == total, f"HEESI 6.4.6: provinces sum to {sums}, the Total row prints {total}")
    out, folded = {}, {}
    for name, (a, b) in rows:
        c, is_folded = _province(name)
        if is_folded:
            folded[name] = c
        cur = out.get(c, (0, 0))
        out[c] = (cur[0] + int(a), cur[1] + int(b))
    missing = sorted(set(provinces.CODES) - set(out))
    _require(not missing, f"HEESI 6.4.6: no row for provinces {missing}")
    checks = {"table": f"6.4.6, PDF p. {start + 1}", "rows": len(rows),
              "total_spklu": int(total[0]), "total_spbklu": int(total[1]), "folded_into_parent": folded}
    df = pd.DataFrame([(c, *out[c]) for c in sorted(out)], columns=["province_code", "spklu", "spbklu"])
    return df, checks


# --------------------------------------------------------------------------------------------------
# CELIOS, Village Energy Transition Readiness Index 2026 (English edition)
# --------------------------------------------------------------------------------------------------

# The report's font has a 't' glyph with no Unicode map in some words, so pdftotext drops it ('Jakar a',
# 'Wes Java'). These are the words it breaks in Table 1 and Figure 1; each is restored whole, and the
# result must still be a name provinces.code() knows.
_CELIOS_DROPPED_T = [("Jakar a", "Jakarta"), ("Yogyakar a", "Yogyakarta"), ("Ban en", "Banten"),
                     ("Goron alo", "Gorontalo"), ("Kaliman an", "Kalimantan"), ("Beli ung", "Belitung"),
                     ("Southwes", "Southwest"), ("Southeas", "Southeast"), ("Wes", "West"), ("Eas", "East")]


def _celios_name(printed: str) -> str:
    s = " ".join(printed.split())
    for broken, whole in _CELIOS_DROPPED_T:
        s = re.sub(rf"(?<![A-Za-z]){re.escape(broken)}(?![A-Za-z])", whole, s)
    return s


def celios_etri(pdf_path) -> tuple[pd.DataFrame, dict]:
    """Provincial Energy Transition Readiness Index (ETRI), 2021 and 2024.

    2024 comes from Table 1 (one decimal). The report prints 2021 for every province only as the whole-number
    bar labels of Figure 1; for nine provinces its text gives two decimals, and those are used instead
    (score_2021_source says which). Provinces created in 2022 keep their own rows (folded=True); Figure 1
    prints 0 for their 2021 bars, which did not exist, and that is returned as missing.
    Returns columns province_name_as_printed (Table 1's English name, with the letters the PDF's font drops put
    back), province_code, folded, score_2021, score_2024, score_2021_source ('text' or 'figure').
    """
    pages = _pages(pdf_path)

    # Table 1: rank, province, score, category.
    t1 = next((i for i, p in enumerate(pages) if "Energy Transition Readiness Index by Province, 2024" in _flat(p)
               and re.search(r"(?m)\s{2,}1\s{2,}\S.*\s{2,}\d+(?:\.\d)?\s{2,}Very High\s*$", p)), None)
    _require(t1 is not None, "CELIOS: Table 1 not found")
    row_re = re.compile(r"(?:^|\s{2,})(\d{1,2})\s{2,}(\S.*?)\s{2,}(\d{1,3}(?:\.\d+)?)\s{2,}(Very High|High|Medium|Low|Very Low)\s*$")
    # The legend reads "Very High ꞉ 80 100" (U+A789, a colon look-alike; the dash is lost like the t's).
    legend_re = re.compile(r"(Very High|High|Medium|Low|Very Low)\s*[\uA789:]\s*(\d+)\s+(\d+)")
    table, legend = [], {}
    for line in pages[t1].split("\n"):
        for m in legend_re.finditer(line):
            legend[m.group(1)] = int(m.group(2))
        m = row_re.search(line)
        if m:
            table.append((int(m.group(1)), _celios_name(m.group(2)), float(m.group(3)), m.group(4)))
    _require([r[0] for r in table] == list(range(1, len(table) + 1)), f"CELIOS Table 1: ranks {[r[0] for r in table]}")
    _require(len(legend) == 5, f"CELIOS Table 1: category legend not read ({legend})")
    _require(all(a[2] >= b[2] for a, b in zip(table, table[1:])), "CELIOS Table 1: scores not in rank order")
    bounds = sorted(legend.items(), key=lambda kv: -kv[1])
    for rank, name, score, cat in table:
        expected = next(k for k, lo in bounds if score >= lo)
        _require(cat == expected, f"CELIOS Table 1: {name} {score} is printed {cat!r}, the legend says {expected!r}")

    # Figure 1: a name with its 2021 bar label, then the 2024 label on the next line.
    f1 = next((i for i, p in enumerate(pages)
               if "Comparison of the Provincial Energy Transition Readiness Index in Indonesia, 2021 and 2024" in _flat(p)
               and "List of Figures" not in p), None)
    _require(f1 is not None, "CELIOS: Figure 1 not found")
    lines = pages[f1].split("\n")
    begin = next(i for i, ln in enumerate(lines) if "Comparison of the Provincial" in ln)
    figure, pending = [], None
    for line in lines[begin + 1:]:
        if "Source" in line or re.fullmatch(r"\s*2021\s+2024\s*", line):
            break
        m = re.fullmatch(r"\s*([A-Za-z][A-Za-z .]*?)\s+(\d{1,3})\s*", line)
        lone = re.fullmatch(r"\s*(\d{1,3})\s*", line)
        if m:
            _require(pending is None, f"CELIOS Figure 1: {pending} has no 2024 label")
            pending = (_celios_name(m.group(1)), int(m.group(2)))
        elif lone and pending is not None:
            figure.append((*pending, int(lone.group(1))))
            pending = None
        elif lone:
            continue  # the axis labels 0 and 100 above the first bar
        elif line.strip():
            raise CheckFailed(f"CELIOS Figure 1: unexpected line {line.strip()!r}")
    _require(pending is None, f"CELIOS Figure 1: {pending} has no 2024 label")
    by_name = {name: score for _r, name, score, _c in table}
    fig = {name: (v21, v24) for name, v21, v24 in figure}
    _require(len(fig) == len(figure) == len(table) and set(fig) == set(by_name),
             f"CELIOS: Figure 1 and Table 1 name different provinces: {set(fig) ^ set(by_name)}")
    for name, (_v21, v24) in fig.items():
        _require(abs(by_name[name] - v24) <= 0.5,
                 f"CELIOS: {name} is {by_name[name]} in Table 1, {v24} in Figure 1")

    # Two-decimal 2021 scores in the text around Figure 1 ('Jakarta rose from 84.24 in 2021 to 92.3 in 2024',
    # 'Papua's score before the expansion (3.48 in 2021)'). Each belongs to the nearest province named before
    # it in its sentence; it must round to the Figure 1 label, and its 2024 figure must equal Table 1.
    text = _flat(" ".join(pages))
    a = text.find("Nationally, the Energy Transition Readiness Index")
    b = text.find("From this overview", a)
    _require(a >= 0 and b > a, "CELIOS: the text on provincial ETRI was not found")
    text = text[a:b]
    precise = {}
    spans = [(m.start(), m.end(), m.group(1), m.group(2) if m.lastindex == 2 else None)
             for m in re.finditer(r"from (\d+\.\d+)(?: in 2021)? to (\d+\.\d+)", text)]
    spans += [(m.start(), m.end(), m.group(1), None) for m in re.finditer(r"\((\d+\.\d+) in 2021\)", text)]
    names = sorted(by_name, key=len, reverse=True)
    for s0, _s1, v21, v24 in spans:
        sentence_start = max(text.rfind(". ", 0, s0), 0)
        best = None
        for n in names:
            for m in re.finditer(rf"(?<![A-Za-z]){re.escape(n)}(?![A-Za-z])", text[sentence_start:s0]):
                cand = (m.end(), len(n), n)
                best = max(best, cand) if best else cand
        _require(best is not None, f"CELIOS text: no province named before {text[s0:s0 + 40]!r}")
        n = best[2]
        _require(abs(float(v21) - fig[n][0]) <= 0.5, f"CELIOS text gives {n} {v21} for 2021, Figure 1 shows {fig[n][0]}")
        if v24 is not None:
            _require(abs(float(v24) - by_name[n]) < 0.05, f"CELIOS text gives {n} {v24} for 2024, Table 1 {by_name[n]}")
        _require(n not in precise or precise[n] == float(v21), f"CELIOS text gives {n} two 2021 scores")
        precise[n] = float(v21)

    records, zero_2021 = [], []
    for _rank, name, score, _cat in table:
        c, folded = _province(name)
        if name in precise:
            s21, src = precise[name], "text"
        elif fig[name][0] == 0 and folded:
            s21, src = np.nan, None
            zero_2021.append(name)
        else:
            s21, src = float(fig[name][0]), "figure"
        records.append((name, c, folded, s21, score, src))
    df = pd.DataFrame(records, columns=["province_name_as_printed", "province_code", "folded",
                                        "score_2021", "score_2024", "score_2021_source"])
    lowest = df.loc[df["score_2024"].idxmin()]
    checks = {
        "table_1": f"PDF p. {t1 + 1}", "figure_1": f"PDF p. {f1 + 1}", "rows": len(df),
        "categories": legend,
        "highest_2024": (df.iloc[0]["province_name_as_printed"], float(df.iloc[0]["score_2024"])),
        "lowest_2024": (lowest["province_name_as_printed"], float(lowest["score_2024"])),
        "score_2021_from_text": precise,
        "figure_1_prints_0_for_2021": zero_2021,
        "folded_rows_kept": sorted(df.loc[df["folded"], "province_name_as_printed"]),
    }
    return df, checks


# --------------------------------------------------------------------------------------------------
# CREA, Mapping the invisible (2026): Appendix Table A1, the 29 NOx hotspots
# --------------------------------------------------------------------------------------------------

_SULAWESI_MALUKU = {"71", "72", "73", "74", "75", "76", "81", "82"}


def crea_table_a1(pdf_path) -> tuple[pd.DataFrame, dict]:
    """CREA's NOx hotspots: rank, location, lat, lon, key emitters, average NOx emission (kt a year).

    Cells wrap over lines; a wrapped cell starts on the lines above its row's figures (rank, coordinates,
    emission), so every line between two rows belongs to the lower one. Returns columns rank, location, lat,
    lon, key_emitters, nox_kt_per_year.
    """
    pages = _pages(pdf_path)
    start = next((i for i, p in enumerate(pages) if re.search(r"Table A1\.\s+The identified \d+ NOx hotspots", p)
                  and "Coordinates" in p), None)
    _require(start is not None, "CREA: Table A1 not found")
    expected = int(re.search(r"Table A1\.\s+The identified (\d+) NOx hotspots", pages[start]).group(1))
    main_re = re.compile(r"^\s*(\d{1,2})\s+(.*?)\s*(-?\d+\.\d+)°,\s*(-?\d+\.\d+)°\s*(.*?)\s+(\d+(?:\.\d+)?)\s*$")

    rows, above = [], []  # above: (location parts, emitter parts) waiting for their row
    i = start
    while len(rows) < expected:
        _require(i < len(pages) and i < start + 4, f"CREA: only {len(rows)} of {expected} rows found")
        lines = pages[i].split("\n")
        head = next((k for k, ln in enumerate(lines) if "Location" in ln and "Coordinates" in ln and "Key emitters" in ln), None)
        _require(head is not None, f"CREA PDF p. {i + 1}: no table heading")
        coord_x = lines[head].index("Coordinates")
        key_x = lines[head].index("Key emitters")
        for ln in lines[head + 1:]:
            if not ln.strip() or re.fullmatch(r"\s*\d{1,3}\s*", ln):
                continue                         # blank line or page number
            m = main_re.match(ln)
            if m:
                loc = [p for p, _e in above] + [m.group(2)]
                emit = [e for _p, e in above] + [m.group(5)]
                rows.append(dict(rank=int(m.group(1)), location=" ".join(s for s in loc if s),
                                 lat=float(m.group(3)), lon=float(m.group(4)),
                                 key_emitters=" ".join(s for s in emit if s), nox_kt_per_year=float(m.group(6))))
                above = []
                if len(rows) == expected:
                    break
                continue
            loc_part, emit_part = [], []
            for x0, _x1, text in _chunks(ln):
                if x0 < coord_x:
                    loc_part.append(text)
                elif x0 >= key_x - 3:
                    emit_part.append(text)
                else:
                    raise CheckFailed(f"CREA PDF p. {i + 1}: text {text!r} in the coordinates column")
            above.append((" ".join(loc_part), " ".join(emit_part)))
        i += 1
    _require(not above, f"CREA: wrapped lines after the last row: {above}")

    df = pd.DataFrame(rows, columns=["rank", "location", "lat", "lon", "key_emitters", "nox_kt_per_year"])
    _require(list(df["rank"]) == list(range(1, expected + 1)), f"CREA: ranks {list(df['rank'])}")
    _require(df["nox_kt_per_year"].is_monotonic_decreasing, "CREA: emissions are not in rank order")
    for _, r in df.iterrows():
        _require(r["key_emitters"].count("(") == r["key_emitters"].count(")"),
                 f"CREA row {r['rank']}: unbalanced brackets in {r['key_emitters']!r}")
    # Every location ends in its province; a misplaced wrapped line would break that.
    prov = [_province(loc.rsplit(",", 1)[1])[0] if "," in loc else None for loc in df["location"]]
    _require(all(prov), f"CREA: locations without a province: {list(df.loc[[p is None for p in prov], 'location'])}")

    flat = _flat(" ".join(pages))
    # The text prints the Sulawesi and Maluku total.
    m = re.search(r"hotspots across Sulawesi and Maluku total (\d+(?:\.\d+)?)\s*kilotonnes", flat)
    _require(m is not None, "CREA: the Sulawesi and Maluku total was not found in the text")
    in_sm = [v for v, p in zip(df["nox_kt_per_year"], prov) if p in _SULAWESI_MALUKU]
    sm = round(float(sum(in_sm)), 2)
    _require(abs(sm - float(m.group(1))) <= 0.05 * (len(in_sm) + 1) + _EPS,
             f"CREA: Sulawesi and Maluku rows sum to {sm}, the text says {m.group(1)}")
    # The text gives some hotspots' coordinates to five decimals; the table must match them to four.
    named = re.findall(r"Hotspot ([A-Z]) \((-?\d+\.\d+)°,\s*(-?\d+\.\d+)°\)", flat)
    for letter, lat, lon in named:
        d = (df["lat"] - float(lat)).abs() + (df["lon"] - float(lon)).abs()
        _require(d.min() <= 0.0001 + _EPS, f"CREA: Hotspot {letter} ({lat}, {lon}) matches no row of Table A1")
    checks = {"table": f"Table A1, PDF pp. {start + 1}-{i}", "rows": len(df),
              "rows_in_title": expected, "total_kt_per_year": round(float(df["nox_kt_per_year"].sum()), 1),
              "sulawesi_maluku_kt": {"rows": sm, "text": float(m.group(1))},
              "text_coordinates_matched": len(named)}
    return df, checks


# --------------------------------------------------------------------------------------------------

if __name__ == "__main__":
    import pprint

    pd.set_option("display.width", 160)
    pd.set_option("display.max_columns", 10)
    pd.set_option("display.max_colwidth", 60)
    DL = Path(__file__).resolve().parents[3] / "docs" / "energy-transition" / "research" / "sources" / "dl"

    def show(title, result):
        df, checks = result
        print(f"\n=== {title}: {len(df)} rows")
        pprint.pprint(checks, width=120, sort_dicts=False)
        print(df.head(8).to_string(index=False))
        return df, checks

    # Spot checks: figures the brief quotes, and figures each book prints in its own text.
    cap24, c24 = show("ESDM 2024 capacity", esdm_capacity(DL / "gat2" / "stat2024.pdf", 2024))
    assert c24["indonesia_mw"] == {"all": 100649, "pln": 47409, "non_pln": 53240}, c24["indonesia_mw"]
    coal = cap24.query("owner == 'non_pln' and plant_type == 'coal'").set_index("province_code")["mw"]
    assert coal["72"] == 5715 and coal["82"] == 5490, (coal["72"], coal["82"])

    cap19, c19 = show("ESDM 2019 capacity", esdm_capacity(DL / "gat2" / "stat2019.pdf", 2019))
    assert c19["indonesia_mw"] == {"all": 69678.85, "pln": 42355.17, "non_pln": 27323.73}, c19["indonesia_mw"]

    el24, e24 = show("ESDM 2024 electrification", esdm_electrification(DL / "gat2" / "stat2024.pdf", 2024))
    assert e24["national_ratio_pct"] == 99.83 and len(el24) == 34
    el19, e19 = show("ESDM 2019 electrification", esdm_electrification(DL / "gat2" / "stat2019.pdf", 2019))
    assert e19["national_ratio_pct"] == 98.89 and len(el19) == 34

    re25, h25 = show("HEESI 2025 renewable capacity", heesi_renewable_capacity(DL / "heesi" / "heesi2025.pdf"))
    ev25, v25 = show("HEESI 2025 EV charging", heesi_ev_charging(DL / "heesi" / "heesi2025.pdf"))
    assert (v25["total_spklu"], v25["total_spbklu"]) == (4778, 1936)
    assert (int(ev25["spklu"].sum()), int(ev25["spbklu"].sum())) == (4778, 1936)

    etri, ce = show("CELIOS ETRI", celios_etri(DL / "celios" / "CELIOS_Energy-Transition-Readiness-Index_English-Version.pdf"))
    s = etri.set_index("province_name_as_printed")
    for name, y21, y24 in [("Jakarta", 84.24, 92.3), ("Special Region of Yogyakarta", 66.74, 53.9),
                           ("Central Java", 55.22, 42.7), ("Banten", 58.57, 46.0)]:
        assert (s.loc[name, "score_2021"], s.loc[name, "score_2024"]) == (y21, y24), (name, s.loc[name].to_dict())
    assert ce["lowest_2024"] == ("Central Papua", 16.8), ce["lowest_2024"]

    a1, ca = show("CREA Table A1", crea_table_a1(DL / "crea" / "EN-CREA_IDN-NOx-hotspots-Mapping-the-invisible.pdf"))
    r = a1.set_index("rank")
    for rank, loc, lat, lon, kt in [(1, "Suralaya / Cilegon", -5.8885, 106.0318, 37.5),
                                    (8, "Morowali (IMIP)", -2.8862, 122.1645, 14.9),
                                    (24, "Weda Bay", 0.4931, 128.0469, 5.4),
                                    (29, "Pomalaa", -4.2069, 121.6180, 3.1)]:
        assert r.loc[rank, "location"].startswith(loc) and (r.loc[rank, "lat"], r.loc[rank, "lon"],
                                                            r.loc[rank, "nox_kt_per_year"]) == (lat, lon, kt), r.loc[rank].to_dict()
    print("\nAll checks and spot checks passed.")
