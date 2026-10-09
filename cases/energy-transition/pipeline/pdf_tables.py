"""Tables read from published PDFs for the energy-transition study.

Plan: docs/proposal-energy-transition.md, sections 3 and 4.

Every reader here works the same way:
- runs `pdftotext -layout` once per PDF (cached for the process) and parses that text. Two places need more:
  the 2024 non-PLN owner lines, whose cells only word boxes can place (`pdftotext -bbox`, see
  esdm_capacity_by_owner), and one two-column page of 2019 chapter text, read in order with `pdftotext -raw`;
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
import html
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
            # figures are drawn in fonts without a Unicode map, and their padding glyphs push the layout
            # columns out of line, so this parse skips them; esdm_capacity_by_owner reads them from word
            # boxes. The province line above already carries the province's total for each plant type,
            # which is all esdm_capacity reads this table for.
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
# ESDM, Statistik Ketenagalistrikan: capacity by owner group, the national rows, province totals
# --------------------------------------------------------------------------------------------------

def _owner_plant_type(heading: str) -> str:
    """Plant type in the readers below: esdm_capacity's, except that the 2019 edition's PLTU M/G (oil- or gas-fired
    steam units) stays a type of its own instead of joining gas (D15 applies to esdm_capacity only)."""
    return "steam_oil_gas" if heading == "PLTUM/G" else _ESDM_TYPE[heading]


_OWNER_ORDER = ("EBTKE", "IO", "IPP", "PPU", "IUPTLS")
_BBOX_WORD = re.compile(r'<word xMin="([-\d.]+)" yMin="([-\d.]+)" xMax="([-\d.]+)" yMax="([-\d.]+)">(.*?)</word>', re.S)


@functools.lru_cache(maxsize=None)
def _bbox_of(path: str, first: int, last: int) -> tuple[tuple[tuple[float, float, float, float, str], ...], ...]:
    out = subprocess.run([_pdftotext(), "-bbox", "-f", str(first), "-l", str(last), "-enc", "UTF-8", path, "-"],
                         capture_output=True, check=True)
    pages = re.split(r"<page\b", out.stdout.decode("utf-8"))[1:]
    _require(len(pages) == last - first + 1, f"pdftotext -bbox gave {len(pages)} pages for PDF pp. {first}-{last}")
    return tuple(tuple((float(a), float(b), float(c), float(d), html.unescape(w)) for a, b, c, d, w in _BBOX_WORD.findall(p))
                 for p in pages)


def _bbox_pages(pdf_path, first: int, last: int):
    """Words on PDF pages first..last (1-based) as (x0, y0, x1, y1, text), from `pdftotext -bbox`; one tuple per page."""
    path = Path(pdf_path).resolve()
    if not path.is_file():
        raise FileNotFoundError(path)
    return _bbox_of(str(path), first, last)


def _bbox_lines(words, tolerance: float = 3.0) -> list[list[tuple]]:
    """Words grouped into printed lines by the middle of their boxes, top to bottom; each line left to right.
    Lines in these tables are about 10 points apart; words of one line differ by well under one point."""
    lines: list[list[tuple]] = []
    anchor = None
    for w in sorted(words, key=lambda w: (w[1] + w[3]) / 2):
        mid = (w[1] + w[3]) / 2
        if anchor is None or mid - anchor > tolerance:
            lines.append([])
            anchor = mid
        lines[-1].append(w)
    return [sorted(ln) for ln in lines]


# Calibri drawn by glyph id: pdftotext emits the ids as code points. Glyphs 1004-1013 (U+03EC-U+03F5) are the
# digits 0-9 and glyph 853 (U+0355) is the comma.
_GLYPH_ID_CHARS = {**{chr(0x3EC + d): str(d) for d in range(10)}, "\u0355": ","}


def _owner_cell(text: str) -> tuple[str, str]:
    """A word on a 2024 non-PLN owner line, decoded, and the font it came in: 'shifted' (codes 29 below the
    characters, as _font_shift decodes), 'glyph_id' (Calibri glyph ids) or 'plain'."""
    if any(ch in _GLYPH_ID_CHARS for ch in text):
        _require(all(ch in _GLYPH_ID_CHARS for ch in text), f"owner-line word with an unknown glyph: {text!r}")
        return "".join(_GLYPH_ID_CHARS[ch] for ch in text), "glyph_id"
    if any(ord(ch) < 0x20 for ch in text):
        _require(all(ord(ch) < 0x20 for ch in text), f"owner-line word mixing fonts: {text!r}")
        return _font_shift(text), "shifted"
    return text, "plain"


def _owner_lines_from_layout(t: _EsdmTable) -> list[dict]:
    """Owner lines as the layout parse reads them (2019 edition), each under the province line above it."""
    out, current = [], None
    for r in t.rows:
        if r.kind == "province":
            current = r
        elif r.kind == "owner":
            _require(current is not None, f"Tabel {t.number}: owner line {r.label} above the first province")
            out.append({"province": current.label, "owner": r.label, "cells": dict(r.cells), "notes": []})
    return out


def _owner_lines_from_boxes(pdf_path, t: _EsdmTable) -> list[dict]:
    """Owner lines of the 2024 non-PLN table, read from word boxes.

    Most owner lines are drawn in a font whose codes sit 29 below the characters; its space glyphs pad each cell
    and come out as words of their own, which are dropped. Papua Barat Daya's two lines draw their figures as
    Calibri glyph ids, with decimals; Papua Selatan's IPP line prints its figures as plain text. A figure is placed
    by its right edge against the columns of the province rows on the same page, so a cell printed empty
    (Kalimantan Tengah's PPU line has nothing under PLT Lain) stays empty instead of shifting the cells after it.
    The province rows read this way must equal the layout parse figure for figure, which confirms the columns.
    """
    first, last = t.pages[0] + 1, t.pages[-1] + 1
    n = len(t.headings)
    box_provs, lines, current = [], [], None
    for pno, words in zip(range(first, last + 1), _bbox_pages(pdf_path, first, last)):
        rows = []  # (kind, label, [(right edge, value)], fonts)
        for ln in _bbox_lines(words):
            texts = [w[4] for w in ln]
            if _font_shift(texts[0]) in _OWNER_CODES:
                cells, fonts = [], set()
                for _x0, _y0, x1, _y1, text in ln[1:]:
                    s, font = _owner_cell(text)
                    if not s.strip():
                        continue                        # a run of padding spaces
                    v = id_number(s.strip())
                    _require(v is not None, f"PDF p. {pno}: owner-line figure {s.strip()!r} is not a number")
                    cells.append((x1, v))
                    fonts.add(font)
                rows.append(("owner", _font_shift(texts[0]), cells, fonts))
            elif len(texts) > 1 and re.fullmatch(r"\d{1,2}", texts[0]) and texts[1][:1].isalpha():
                k = next((j for j in range(1, len(texts)) if id_number(texts[j]) is not None), len(texts))
                vals = [id_number(s) for s in texts[k:]]
                _require(all(v is not None for v in vals), f"PDF p. {pno}: unreadable province row {' '.join(texts)!r}")
                rows.append(("province", " ".join(texts[1:k]), [(w[2], v) for w, v in zip(ln[k:], vals)], set()))
        full = [cells for kind, _l, cells, _f in rows if kind == "province" and len(cells) == n]
        _require(full, f"PDF p. {pno}: no province row fills all {n} columns")
        refs = [statistics.median(c[j][0] for c in full) for j in range(n)]
        reach = max(3.0, 0.45 * min(b - a for a, b in zip(refs, refs[1:])))
        for kind, label, cells, fonts in rows:
            _require(len(cells) <= n, f"PDF p. {pno}: {label} has {len(cells)} figures for {n} columns")
            placed = {}
            for (x1, v), j in zip(cells, _assign_columns([c[0] for c in cells], refs)):
                _require(abs(x1 - refs[j]) <= reach, f"PDF p. {pno}: a figure of {label} at x={x1:.1f} fits no column")
                placed[t.headings[j]] = v
            if kind == "province":
                current = {"label": label, "page": pno}
                box_provs.append((label, placed))
                continue
            _require(current is not None, f"PDF p. {pno}: owner line {label} above the first province row")
            notes = []
            blank = [h for h in t.headings if h not in placed]
            if blank:
                notes.append(f"nothing printed under {', '.join(blank)}, read as 0")
            if "glyph_id" in fonts:
                notes.append("figures drawn as Calibri glyph ids, decoded, with decimals")
            if "plain" in fonts:
                notes.append("figures printed as plain text" + (", total in the shifted font" if "shifted" in fonts else ""))
            if pno != current["page"]:
                notes.append(f"printed on PDF p. {pno}, its province row on p. {current['page']}")
            lines.append({"province": current["label"], "owner": label,
                          "cells": {h: placed.get(h, 0.0) for h in t.headings}, "notes": notes})

    layout_provs = [r for r in t.rows if r.kind == "province"]
    _require(len(layout_provs) == len(box_provs),
             f"Tabel {t.number}: {len(box_provs)} province rows in the word boxes, {len(layout_provs)} in the layout text")
    for r, (label, placed) in zip(layout_provs, box_provs):
        _require(provinces.key(r.label) == provinces.key(label), f"Tabel {t.number}: {label!r} where the layout has {r.label!r}")
        _require(all(placed.get(h) == r.cells.get(h, 0.0) for h in t.headings),
                 f"Tabel {t.number}, {label}: word boxes read {placed}, the layout text {r.cells}")
    return lines


def esdm_capacity_by_owner(pdf_path, edition: int) -> tuple[pd.DataFrame, dict]:
    """Non-PLN installed capacity (MW) by province, owner group and plant type.

    ESDM's non-PLN table (Tabel 25 in the 2024 edition, Tabel 7 in 2019; found by title) prints one line per owner
    group under each province: IPP, PPU and IUPTLS in 2024; EBTKE, IO, IPP and PPU in 2019. IPP are independent
    power producers selling to PLN, PPU private utilities, IUPTLS captive licence holders, IO (izin operasi) the
    older captive licence and EBTKE the renewable-energy directorate's plants. The 2024 lines are drawn in fonts
    without a Unicode map and are read from word boxes (_owner_lines_from_boxes).

    Returns columns province_code, owner_group, plant_type, mw. A province has rows only for the owner groups
    printed under it, each with every plant type of the table. Plant types follow esdm_capacity, except that
    2019's PLTU M/G is 'steam_oil_gas'. Provinces created in 2022 are summed into their parent.

    Checks, each within rounding (half a unit per printed figure involved): every owner line's types add up to its
    own total; under each province the owner lines add up to the province line, type by type and in total; and
    all owner lines add up to the national figures: the printed total, and by type the INDONESIA row, or national
    minus PLN where that row is broken (2024). checks['national_mw'] sums each group's printed line totals;
    checks['national_mw_by_type'] sums their plant-type cells.
    """
    pages = _pages(pdf_path)
    t = _esdm_table(pages, "non_pln", edition)
    for r in t.rows:
        for h in t.headings:
            r.cells.setdefault(h, 0.0)
    boxes = not any(r.kind == "owner" for r in t.rows)
    if boxes:
        lines = _owner_lines_from_boxes(pdf_path, t)
        # Count the owner labels in the layout text too, including any above a page's first province row.
        printed = sum(1 for i in t.pages for ln in pages[i].split("\n") if ln.split() and _font_shift(ln.split()[0]) in _OWNER_CODES)
        _require(len(lines) == printed, f"Tabel {t.number}: read {len(lines)} owner lines, the layout text shows {printed} labels")
    else:
        lines = _owner_lines_from_layout(t)
    _require(len(lines) > 0, f"Tabel {t.number}: no owner lines")
    groups = [g for g in _OWNER_ORDER if any(ln["owner"] == g for ln in lines)]
    types = [h for h in t.headings if h != t.total]
    unit = t.unit
    worst = {"line_types_vs_line_total": 0.0, "owner_lines_vs_province_line": 0.0, "owner_lines_vs_national": 0.0}

    # 1. Each owner line's plant types add up to its own total.
    for ln in lines:
        c = ln["cells"]
        gap = abs(sum(c[h] for h in types) - c[t.total])
        _require(gap <= 0.5 * unit * (sum(1 for h in types if c[h]) + 1) + _EPS,
                 f"{ln['province']} {ln['owner']}: plant types miss the line's total by {gap:,.2f} MW")
        worst["line_types_vs_line_total"] = max(worst["line_types_vs_line_total"], gap)

    # 2. Under each province, the owner lines add up to the province line.
    provs = [r for r in t.rows if r.kind == "province"]
    under: dict[str, list[dict]] = {}
    for ln in lines:
        under.setdefault(provinces.key(ln["province"]), []).append(ln)
    _require(set(under) <= {provinces.key(r.label) for r in provs}, f"Tabel {t.number}: owner lines under an unknown province")
    for r in provs:
        subs = under.get(provinces.key(r.label), [])
        for h in t.headings:
            s = sum(x["cells"][h] for x in subs)
            gap = abs(s - r.cells[h])
            _require(gap <= 0.5 * unit * (len(subs) + 1) + _EPS,
                     f"{r.label}: owner lines give {s:,.2f} MW under {h}, the province line {r.cells[h]:,.2f}")
            worst["owner_lines_vs_province_line"] = max(worst["owner_lines_vs_province_line"], gap)

    # 3. All owner lines add up to the national figures.
    tot = next(r for r in t.rows if r.kind == "total")
    national = {h: tot.cells[h] for h in t.headings}
    derived = abs(sum(national[h] for h in types) - national[t.total]) > \
        0.5 * unit * (sum(1 for h in types if national[h]) + 1) + _EPS
    note = None
    if derived:
        a_t, p_t = _esdm_table(pages, "all", edition), _esdm_table(pages, "pln", edition)
        a_tot = next(r for r in a_t.rows if r.kind == "total").cells
        p_tot = next(r for r in p_t.rows if r.kind == "total").cells
        _require(abs(a_tot[a_t.total] - p_tot[p_t.total] - national[t.total]) <= unit + _EPS,
                 f"Tabel {a_t.number} minus Tabel {p_t.number} is {a_tot[a_t.total] - p_tot[p_t.total]:,.0f} MW, "
                 f"Tabel {t.number} prints {national[t.total]:,.0f}")
        note = (f"Tabel {t.number}'s INDONESIA row adds to {sum(national[h] for h in types):,.0f} MW under the plant "
                f"types against its printed {national[t.total]:,.0f}; types checked against Tabel {a_t.number} minus "
                f"Tabel {p_t.number}, which also gives {a_tot[a_t.total] - p_tot[p_t.total]:,.0f} in total")
        for h in types:
            national[h] = a_tot.get(h, 0.0) - p_tot.get(h, 0.0)
    for h in t.headings:
        s = sum(ln["cells"][h] for ln in lines)
        gap = abs(s - national[h])
        figures = sum(1 for ln in lines if ln["cells"][h]) + (2 if derived and h != t.total else 1)
        _require(gap <= 0.5 * unit * figures + _EPS,
                 f"Tabel {t.number}: owner lines sum to {s:,.2f} MW under {h}, the national figure is {national[h]:,.2f}")
        worst["owner_lines_vs_national"] = max(worst["owner_lines_vs_national"], gap)

    out: dict[tuple[str, str, str], float] = {}
    folded = {}
    for ln in lines:
        c, is_folded = _province(ln["province"])
        if is_folded:
            folded[ln["province"].title()] = c
        for h in types:
            key = (c, ln["owner"], _owner_plant_type(h))
            out[key] = out.get(key, 0.0) + ln["cells"][h]
    # Every province has a row in the table; one with no owner lines has a row of zeros (check 2).
    missing = sorted(set(provinces.CODES) - {_province(r.label)[0] for r in provs})
    _require(not missing, f"Tabel {t.number}: no row for provinces {missing}")
    df = pd.DataFrame([(c, g, ty, round(mw, 3)) for (c, g, ty), mw in sorted(out.items())],
                      columns=["province_code", "owner_group", "plant_type", "mw"])

    span = f"p. {t.pages[0] + 1}" if len(t.pages) == 1 else f"pp. {t.pages[0] + 1}-{t.pages[-1] + 1}"
    by_type = df.groupby(["owner_group", "plant_type"])["mw"].sum()
    checks: dict = {
        "edition": edition,
        "table": f"Tabel {t.number}, PDF {span}",
        "read_from": "word boxes (pdftotext -bbox)" if boxes else "layout text",
        "owner_lines": {g: sum(1 for ln in lines if ln["owner"] == g) for g in groups},
        "national_mw": {g: round(sum(ln["cells"][t.total] for ln in lines if ln["owner"] == g), 2) for g in groups},
        "national_mw_by_type": {g: {ty: round(float(v), 2) for ty, v in by_type[g].items()} for g in groups},
        "owner_lines_total_mw": round(sum(ln["cells"][t.total] for ln in lines), 2),
        "printed_national_total_mw": national[t.total],
        "max_gap_mw": {k: round(v, 3) for k, v in worst.items()},
        "folded_into_parent": folded,
    }
    if note:
        checks["national_by_type_from"] = note
    special = [f"{ln['province'].title()} {ln['owner']}: {'; '.join(ln['notes'])}" for ln in lines if ln["notes"]]
    if special:
        checks["lines_read_specially"] = special
    if "PLTUM/G" in t.headings:
        sog = df[(df["plant_type"] == "steam_oil_gas") & (df["mw"] != 0)]
        checks["steam_oil_gas_mw"] = {g: {f"{c} {provinces.name(c)}": float(v) for c, v in zip(s["province_code"], s["mw"])}
                                      for g, s in sog.groupby("owner_group")}
    else:
        checks["steam_oil_gas_mw"] = f"none: the {edition} edition has no PLTU M/G column"
    return df, checks


def _national_rows(pages, edition: int):
    tables = {o: _esdm_table(pages, o, edition) for o in ("all", "pln", "non_pln")}
    rows = {}
    for o, t in tables.items():
        tot = [r for r in t.rows if r.kind == "total"]
        _require(len(tot) == 1, f"{o}: expected one INDONESIA row, found {len(tot)}")
        rows[o] = {h: tot[0].cells.get(h, 0.0) for h in t.headings}
    return tables, rows


def esdm_capacity_national(pdf_path, edition: int) -> tuple[pd.DataFrame, dict]:
    """Installed capacity (MW) by plant type for Indonesia as a whole: the INDONESIA rows of the national, PLN and
    non-PLN tables (found by title, as in esdm_capacity), as printed rather than summed from provinces.

    Returns columns owner ('all' | 'pln' | 'non_pln'), plant_type, mw. Each owner also has one row with plant_type
    'total', its printed total; leave it out when adding plant types up. Plant types follow esdm_capacity, except
    that 2019's PLTU M/G is 'steam_oil_gas'; headings of one type are added together (2019: PLTU and PLTU MT are
    both coal). checks['printed_cells'] keeps each row as printed.

    The 2024 non-PLN INDONESIA row is broken in the source: under the plant types it prints a copy of Papua Barat
    Daya's IUPTLS line, which adds to 42 MW against the 53,240 MW printed as its total. Its plant types are taken
    as national minus PLN (Tabel 22 minus Tabel 24), which must add up to the printed total; checks['derived']
    says so. Checks: each row's types add up to its total; national = PLN + non-PLN by type; provinces add up to
    each row (all within rounding).
    """
    pages = _pages(pdf_path)
    tables, printed = _national_rows(pages, edition)
    checks: dict = {"edition": edition, "tables": {}, "printed_total_mw": {}, "derived": {}}
    worst = {"types_vs_total": 0.0, "all_vs_pln_plus_non_pln": 0.0, "provinces_vs_indonesia": 0.0}
    cells, disagree = {}, []
    for o, t in tables.items():
        checks["tables"][o] = f"Tabel {t.number}"
        p = printed[o]
        types = [h for h in t.headings if h != t.total]
        _require(set(types) <= set(tables["all"].headings), f"{o}: a column the national table lacks")
        checks["printed_total_mw"][o] = p[t.total]
        gap = abs(sum(p[h] for h in types) - p[t.total])
        if gap <= 0.5 * t.unit * (sum(1 for h in types if p[h]) + 1) + _EPS:
            cells[o] = {h: p[h] for h in types}
            worst["types_vs_total"] = max(worst["types_vs_total"], gap)
            continue
        _require(o == "non_pln", f"{o}: the INDONESIA row's plant types miss its total by {gap:,.2f} MW")
        a, q = tables["all"], tables["pln"]
        cells[o] = {h: printed["all"].get(h, 0.0) - printed["pln"].get(h, 0.0) for h in types}
        _require(all(v >= -t.unit - _EPS for v in cells[o].values()),
                 f"non_pln: Tabel {a.number} minus Tabel {q.number} is negative beyond rounding: {cells[o]}")
        g2 = abs(sum(cells[o].values()) - p[t.total])
        _require(g2 <= 0.5 * t.unit * (2 * len(types) + 1) + _EPS,
                 f"non_pln: Tabel {a.number} minus Tabel {q.number} adds to {sum(cells[o].values()):,.2f} MW by type, "
                 f"Tabel {t.number} prints {p[t.total]:,.2f}")
        worst["types_vs_total"] = max(worst["types_vs_total"], g2)
        checks["derived"][o] = (f"Tabel {t.number}'s INDONESIA row prints {[p[h] for h in types]} under the plant types "
                                f"(sum {sum(p[h] for h in types):,.0f}) against a total of {p[t.total]:,.0f}; plant types "
                                f"are Tabel {a.number} minus Tabel {q.number}, adding to {sum(cells[o].values()):,.0f}")

    # National = PLN + non-PLN, by type and in total. Gaps beyond rounding are listed; one over 2 MW fails.
    a = tables["all"]
    unit = max(t.unit for t in tables.values())
    for h in a.headings:
        parts = 0.0
        for o in ("pln", "non_pln"):
            t = tables[o]
            parts += printed[o][t.total] if h == a.total else cells[o].get(h, 0.0)
        whole = printed["all"][a.total] if h == a.total else cells["all"][h]
        gap = abs(whole - parts)
        if gap > 1.5 * unit + _EPS:
            _require(gap <= 2.0, f"INDONESIA {h}: national {whole:,.2f} MW, PLN + non-PLN {parts:,.2f}")
            disagree.append(f"{h}: national {whole:,.2f} MW, PLN + non-PLN {parts:,.2f}")
        worst["all_vs_pln_plus_non_pln"] = max(worst["all_vs_pln_plus_non_pln"], gap)

    # Provinces add up to each row (the derived row gets one more rounded figure per type).
    for o, t in tables.items():
        provs = [r for r in t.rows if r.kind == "province"]
        for h in t.headings:
            s = sum(r.cells.get(h, 0.0) for r in provs)
            want = printed[o][t.total] if h == t.total else cells[o][h]
            gap = abs(s - want)
            figures = sum(1 for r in provs if r.cells.get(h)) + 1 + (1 if o in checks["derived"] and h != t.total else 0)
            _require(gap <= 0.5 * t.unit * figures + _EPS, f"{o}: provinces sum to {s:,.2f} MW under {h}, the national row {want:,.2f}")
            worst["provinces_vs_indonesia"] = max(worst["provinces_vs_indonesia"], gap)

    records = []
    for o, t in tables.items():
        agg: dict[str, float] = {}
        for h, v in cells[o].items():
            agg[_owner_plant_type(h)] = agg.get(_owner_plant_type(h), 0.0) + v
        records += [(o, ty, round(v, 3)) for ty, v in sorted(agg.items())] + [(o, "total", printed[o][t.total])]
    df = pd.DataFrame(records, columns=["owner", "plant_type", "mw"])
    checks["printed_cells"] = printed
    checks["max_gap_mw"] = {k: round(v, 3) for k, v in worst.items()}
    if disagree:
        checks["national_vs_pln_plus_non_pln_beyond_rounding"] = disagree
    if not checks["derived"]:
        del checks["derived"]
    if "PLTUM/G" in a.headings:
        sog = {}
        for o, t in tables.items():
            if "PLTUM/G" not in t.headings:
                continue
            by_c: dict[str, float] = {}
            for r in t.rows:
                if r.kind == "province" and r.cells.get("PLTUM/G"):
                    c = _province(r.label)[0]
                    by_c[f"{c} {provinces.name(c)}"] = by_c.get(f"{c} {provinces.name(c)}", 0.0) + r.cells["PLTUM/G"]
            sog[o] = {"national": cells[o]["PLTUM/G"], "by_province": by_c}
        checks["steam_oil_gas_mw"] = sog
    else:
        checks["steam_oil_gas_mw"] = f"none: the {edition} edition has no PLTU M/G column"
    return df, checks


def esdm_capacity_province_totals(pdf_path, edition: int) -> tuple[pd.DataFrame, dict]:
    """The printed province totals (JUMLAH or Grand Total, MW) of the national, PLN and non-PLN capacity tables.

    A separate frame, so that callers adding up esdm_capacity's plant types per province never count a total
    twice. Provinces created in 2022 are summed into their parent, as in esdm_capacity; a province a table leaves
    out counts as nothing there (2024: Papua Pegunungan in the non-PLN table). Returns columns province_code,
    owner, mw. Checks: each printed province total against its plant types, and the province totals against the
    INDONESIA row, within rounding.
    """
    pages = _pages(pdf_path)
    records, folded = [], {}
    checks: dict = {"edition": edition, "tables": {}, "indonesia_mw": {}, "provinces_sum_mw": {}}
    worst = {"types_vs_province_total": 0.0, "provinces_vs_indonesia": 0.0}
    for o in ("all", "pln", "non_pln"):
        t = _esdm_table(pages, o, edition)
        checks["tables"][o] = f"Tabel {t.number}"
        types = [h for h in t.headings if h != t.total]
        provs = [r for r in t.rows if r.kind == "province"]
        tot = [r for r in t.rows if r.kind == "total"]
        _require(len(tot) == 1, f"{o}: expected one INDONESIA row, found {len(tot)}")
        by_c: dict[str, float] = {}
        for r in provs:
            _require(t.total in r.cells, f"{o}: {r.label} has no printed total")
            parts = [r.cells.get(h, 0.0) for h in types]
            gap = abs(sum(parts) - r.cells[t.total])
            _require(gap <= 0.5 * t.unit * (sum(1 for v in parts if v) + 1) + _EPS,
                     f"{o}: {r.label}'s plant types miss its printed total by {gap:,.2f} MW")
            worst["types_vs_province_total"] = max(worst["types_vs_province_total"], gap)
            c, is_folded = _province(r.label)
            if is_folded:
                folded[r.label.title()] = c
            by_c[c] = by_c.get(c, 0.0) + r.cells[t.total]
        s = sum(r.cells[t.total] for r in provs)
        gap = abs(s - tot[0].cells[t.total])
        _require(gap <= 0.5 * t.unit * (len(provs) + 1) + _EPS,
                 f"{o}: province totals add to {s:,.2f} MW, the INDONESIA row prints {tot[0].cells[t.total]:,.2f}")
        worst["provinces_vs_indonesia"] = max(worst["provinces_vs_indonesia"], gap)
        missing = sorted(set(provinces.CODES) - set(by_c))
        _require(not missing, f"{o}: no row for provinces {missing}")
        checks["indonesia_mw"][o] = tot[0].cells[t.total]
        checks["provinces_sum_mw"][o] = round(s, 2)
        records += [(c, o, round(v, 3)) for c, v in sorted(by_c.items())]
    checks["max_gap_mw"] = {k: round(v, 3) for k, v in worst.items()}
    checks["folded_into_parent"] = folded
    return pd.DataFrame(records, columns=["province_code", "owner", "mw"]), checks


# --------------------------------------------------------------------------------------------------
# ESDM, Statistik Ketenagalistrikan: electrification ratio by province
# --------------------------------------------------------------------------------------------------

def esdm_electrification(pdf_path, edition: int) -> tuple[pd.DataFrame, dict]:
    """Household electrification ratio (%) by province (Tabel 7 in 2024, Tabel 18 in 2019; found by title).

    The table prints households electrified by PLN (a) and by others (b), all households (c) and the ratio
    (a+b)/c. Returns columns province_code, ratio_pct, household_weighted, pln_households (a),
    non_pln_households (b), households (c) and pln_share_pct (100 a/c); checks['national_ratio_pct'] is the
    national figure. A parent of provinces created in 2022 gets its ratio weighted by households over itself and
    them (household_weighted is True), and its households are summed over the same group; checks lists the
    children's own rows. Non-PLN households include LTSHE solar-lamp kits: checks['non_pln_households_note']
    quotes where the book says so (2024: the table's footnote; 2019: the chapter text).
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
    # Households over the same group as the ratio: a parent with its 2022 children, every other province alone.
    for j, col in enumerate(("pln_households", "non_pln_households", "households")):
        df[col] = [int(sum(n[j] for n in groups[c])) for c in df["province_code"]]
        _require(int(df[col].sum()) == int(total["nums"][j]),
                 f"{col}: the frame sums to {int(df[col].sum()):,}, TOTAL INDONESIA prints {int(total['nums'][j]):,}")
    df["pln_share_pct"] = 100 * df["pln_households"] / df["households"]
    checks["pln_households"] = int(total["nums"][0])
    checks["non_pln_households"] = int(total["nums"][1])
    checks["pln_share_national_pct"] = round(100 * total["nums"][0] / total["nums"][2], 2)
    checks["non_pln_households_note"] = _non_pln_household_note(pdf_path, pages, start)
    return df, checks


def _non_pln_household_note(pdf_path, pages: tuple[str, ...], start: int) -> dict | None:
    """Where the book says what non-PLN households include: the table's own footnote (2024: '**) ... termasuk
    LTSHE', marked on the non-PLN column), else the sentence in the chapter text, read with `pdftotext -raw`
    because that text runs in two columns (2019)."""
    lines = pages[start].split("\n")
    for ln in lines:
        m = re.match(r"\s*(\*+)\)\s*(\S.*?)\s*$", ln)
        if m and re.search(r"non[- ]?pln", m.group(2), re.I):
            marked = any(re.search(rf"NON[- ]PLN\)?\s*{re.escape(m.group(1))}", x, re.I) for x in lines)
            return {"where": f"footnote {m.group(1)}) to the table, PDF p. {start + 1}",
                    "marks": "the non-PLN households heading" if marked else "no heading found with its marker",
                    "text": f"{m.group(1)}) {m.group(2)}"}
    path = str(Path(pdf_path).resolve())
    for i, p in enumerate(pages):
        if "LTSHE" not in p:
            continue
        raw = subprocess.run([_pdftotext(), "-raw", "-f", str(i + 1), "-l", str(i + 1), "-enc", "UTF-8", path, "-"],
                             capture_output=True, check=True).stdout.decode("utf-8")
        m = re.search(r"(?i)((?:jumlah )?rumah tangga non[- ]?PLN[^.]*?LTSHE[^.]*\.)", _flat(raw))
        if m:
            return {"where": f"chapter text, PDF p. {i + 1}; the table (PDF p. {start + 1}) has no footnote",
                    "text": m.group(1)}
    return None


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


# HEESI 2025 power plant production (GWh). Each table is a run of rows on a left page (with the year) and the same
# rows continued on the facing page. Columns are (header word, name); a name starting with '=' is a printed total,
# checked and not returned.
_GEN_642_LEFT = [("Hydro", "hydro"), ("Geothermal", "geothermal"), ("Solar", "solar"), ("Diesel", "diesel"),
                 ("Coal", "steam_coal"), ("Oil", "steam_oil"), ("Gas", "steam_gas")]
_GEN_642_RIGHT = [("Cofiring/", "steam_cofiring"), ("Total", "=steam"), ("Combined", "combined_cycle"), ("Gas", "gas"),
                  ("Waste", "waste"), ("Engine", "gas_engine"), ("Wind", "wind"), ("Biomass", "biomass"),
                  ("Sub-Total", "=sub_total")]
_GEN_642A_BUY_LEFT = [("Hydro", "hydro"), ("Geothermal", "geothermal"), ("Solar", "solar"), ("Diesel", "diesel"),
                      ("Coal", "steam_coal"), ("Gas", "steam_gas"), ("Biomass", "steam_biomass"), ("Total", "=steam")]
_GEN_642A_BUY_RIGHT = [("Combined", "combined_cycle"), ("Gas", "gas"), ("Engine", "gas_engine"), ("Wind", "wind"),
                       ("Biomass", "biomass"), ("Biogas", "biogas"), ("Waste", "waste"), ("Total", "=on_grid")]
_GEN_642A_OFF = [("Hydro", "hydro"), ("Micro", "micro_hydro"), ("Mini", "mini_hydro"), ("Solar", "solar"),
                 ("Wind", "wind"), ("Biomass", "biomass_biofuel"), ("Biogas", "biogas"), ("Hybrid", "hybrid"),
                 ("Off", "=off_grid"), ("Grand", "=grand_total")]
_GEN_642B_PLN = [("Hydro", "hydro"), ("Solar", "solar"), ("Geothermal", "geothermal"), ("Bio", "bioenergy"),
                 ("Steam", "steam"), ("Diesel", "diesel"), ("Gas", "gas"), ("Sub", "=sub_total")]
_GEN_642B_OWN = [("Hydro", "hydro"), ("Solar", "solar"), ("Bio", "bioenergy"), ("Steam", "steam"), ("Diesel", "diesel"),
                 ("Gas", "gas"), ("Sub", "=sub_total"), ("Total", "=total")]
_GEN_642B_BUY = [("Hydro", "hydro"), ("Solar", "solar"), ("Geothermal", "geothermal"), ("Bio", "bioenergy"),
                 ("Wind", "wind"), ("Steam", "steam"), ("Diesel", "diesel"), ("Gas", "gas"), ("Sub", "=sub_total")]
# Renewable plant types in these tables. Biomass co-firing in coal plants (steam_cofiring) is kept apart; 2025's
# bioenergy is not split, so whether it holds co-firing is not printed.
HEESI_GEN_RENEWABLE = ("hydro", "micro_hydro", "mini_hydro", "geothermal", "solar", "wind", "biomass", "biogas",
                       "waste", "biomass_biofuel", "steam_biomass", "bioenergy")
_GEN_YEAR = re.compile(r"((?:19|20)\d{2})(?:\d\))?")     # '2024', or '20255)': 2025 with note 5


def _gwh(token: str) -> tuple[float, str] | None:
    """A whole-GWh figure and the separator grouping its thousands ('' if none). Most rows print ',', some '.'
    (6.4.2's 2024 row); '-' is zero and 'n.a' is not available (NaN)."""
    if token in _DASHES:
        return 0.0, ""
    if re.fullmatch(r"n[.,]a", token, flags=re.I):
        return float("nan"), ""
    for sep, pattern in ((",", r"\d{1,3}(?:,\d{3})+"), (".", r"\d{1,3}(?:\.\d{3})+"), ("", r"\d+")):
        if re.fullmatch(pattern, token):
            return float(token.replace(sep, "") if sep else token), sep
    return None


def _heesi_blocks(page: str, year_column: bool) -> list[dict]:
    """Runs of table rows on a page, each with the lines above it (back to the previous run or the page top). A row
    is a line of at least two figures, after a year if the page has a year column; blank lines do not end a run."""
    lines = page.split("\n")
    blocks, current, head_from = [], None, 0
    for i, line in enumerate(lines):
        words = line.split()
        if not words:
            continue
        year = None
        if year_column:
            m = _GEN_YEAR.fullmatch(words[0])
            year, words = (int(m.group(1)), words[1:]) if m else (None, [])
        parsed = [_gwh(w) for w in words]
        if len(words) >= 2 and all(p is not None for p in parsed):
            if current is not None and len(current["rows"][0]["values"]) != len(words):
                blocks.append(current)
                current, head_from = None, i
            if current is None:
                current = {"head": lines[head_from:i], "rows": []}
            current["rows"].append({"year": year, "values": [p[0] for p in parsed], "seps": {p[1] for p in parsed if p[1]}})
        elif current is not None:
            blocks.append(current)
            current, head_from = None, i
    if current is not None:
        blocks.append(current)
    return blocks


def _heesi_runs(page: str, pno: int, year_column: bool, sections, where: str) -> list[list[dict]]:
    """The runs of rows on one page, each checked against its section: (label printed above it, columns)."""
    blocks = _heesi_blocks(page, year_column)
    _require(len(blocks) == len(sections), f"{where}, PDF p. {pno}: {len(blocks)} runs of rows, expected {len(sections)}")
    out = []
    for b, (label, cols) in zip(blocks, sections):
        # The label is a line of its own ('Off Grid1)'); the same words can recur in a heading ('Total Off Grid').
        at = [j for j, ln in enumerate(b["head"]) if _flat(ln).startswith(label)]
        _require(at, f"{where}, PDF p. {pno}: no {label!r} above the rows")
        _check_heading_order(b["head"][at[0] + 1:], cols, f"{where}, PDF p. {pno}")
        for r in b["rows"]:
            _require(len(r["values"]) == len(cols), f"{where}, PDF p. {pno}: a row of {len(r['values'])} figures for {len(cols)} columns")
            _require(len(r["seps"]) <= 1, f"{where}, PDF p. {pno}: a row groups thousands with both ',' and '.'")
        out.append(b["rows"])
    return out


def _heesi_notes(page: str) -> list[str]:
    lines = page.split("\n")
    at = next((i for i, ln in enumerate(lines) if re.match(r"\s*Note\s*:", ln)), None)
    if at is None:
        return []
    text = re.sub(r"\s+\d{1,3}$", "", re.sub(r"^Note\s*:\s*", "", _flat(" ".join(lines[at:]))))
    return [s.strip() for s in re.split(r"\s(?=\d\)\s)", text)]


def _printed_page(page: str) -> str:
    """The page number printed on a page (its last line that is only a number), or '?'."""
    nums = [ln.strip() for ln in page.split("\n") if re.fullmatch(r"\s*\d{1,3}\s*", ln)]
    return nums[-1] if nums else "?"


def heesi_generation(pdf_path) -> tuple[pd.DataFrame, dict]:
    """Electricity production (GWh) by plant type, HEESI 2025 tables 6.4.2, 6.4.2A and 6.4.2B.

    owner_group, as the tables print it:
      6.4.2,  2015-2024: 'pln', PLN's own plants (printed Sub-Total).
      6.4.2A, 2015-2024: 'pln_purchase', what PLN bought from captive power and IPPs; with 6.4.2 it makes the
              printed Total On Grid. 'off_grid', the table's second part, which with on-grid makes the Grand Total;
              its note: captive power from PPU and plants financed by the state budget or by non-governmental
              parties, 'including fossil based power plant', though its columns are renewables and hybrid only.
      6.4.2B, 2025, classified by ownership: 'pln' (own plants), 'iuptls_ppu' (IUPTLS & PPU) and 'pln_purchase'
              (from IPP, captive power and PPU, on the facing page); the three make the printed Total.
    Steam plants are split by fuel in 6.4.2 (steam_coal, steam_oil, steam_gas, steam_cofiring: PLN's biomass
    co-firing) and 6.4.2A (steam_coal, steam_gas, steam_biomass); 6.4.2B prints one steam figure (IUPTLS & PPU's
    includes coal gasification). Totals and sub-totals are checked and kept in checks, not returned as rows.

    Returns columns table, year, owner_group, plant_type, gwh ('n.a' cells are NaN).
    """
    pages = _pages(pdf_path)
    starts = {}
    for number in ("6.4.2", "6.4.2A", "6.4.2B"):
        title = re.compile(rf"(?m)^\s*{re.escape(number)}\s+Power Plant Production\b")
        hits = [i for i, p in enumerate(pages) if title.search(p) and _heesi_blocks(p, True)]
        _require(len(hits) == 1 and hits[0] + 1 < len(pages), f"HEESI {number}: its title sits above a table on {len(hits)} pages")
        _require("(GWh)" in pages[hits[0]] + pages[hits[0] + 1], f"HEESI {number}: no '(GWh)' on its pages")
        starts[number] = hits[0]
    records, worst, dot_rows, repeated = [], {}, [], []
    printed: dict[str, dict[int, float]] = {}

    def num(v: float) -> float:
        return 0.0 if np.isnan(v) else v

    def gap_ok(what: str, year: int, parts, total: float) -> None:
        """Parts against a printed total, within half a GWh for each non-zero figure and the total."""
        vals = [num(v) for v in parts]
        gap = abs(sum(vals) - total)
        _require(gap <= 0.5 * (sum(1 for v in vals if v) + 1) + _EPS,
                 f"HEESI {what}, {year}: parts add to {sum(vals):,.0f} GWh, the table prints {total:,.0f}")
        worst[what] = max(worst.get(what, 0.0), gap)

    def merge(left, right, lcols, rcols, where):
        _require(len(left) == len(right), f"HEESI {where}: {len(left)} rows on the left page, {len(right)} on the right")
        out = {}
        for lr, rr in zip(left, right):
            _require(lr["year"] not in out, f"HEESI {where}: year {lr['year']} twice")
            out[lr["year"]] = dict(zip([c for _a, c in lcols] + [c for _a, c in rcols], lr["values"] + rr["values"]))
            if "." in lr["seps"] | rr["seps"]:
                dot_rows.append(f"{where} {lr['year']}")
        return out

    def parts_of(v: dict) -> list[str]:
        return [c for c in v if not c.startswith("=")]

    # 6.4.2: PLN's own plants.
    s = starts["6.4.2"]
    (left,) = _heesi_runs(pages[s], s + 1, True, [("PLN", _GEN_642_LEFT)], "HEESI 6.4.2")
    (right,) = _heesi_runs(pages[s + 1], s + 2, False, [("PLN", _GEN_642_RIGHT)], "HEESI 6.4.2")
    pln = merge(left, right, _GEN_642_LEFT, _GEN_642_RIGHT, "6.4.2")
    for y, v in pln.items():
        gap_ok("6.4.2 PLN steam total", y, [v["steam_coal"], v["steam_oil"], v["steam_gas"], v["steam_cofiring"]], v["=steam"])
        gap_ok("6.4.2 PLN sub-total", y, [v[c] for c in parts_of(v)], v["=sub_total"])
        records += [("6.4.2", y, "pln", c, v[c]) for c in parts_of(v)]
        printed.setdefault("6.4.2 PLN Sub-Total", {})[y] = v["=sub_total"]

    # 6.4.2A: PLN's purchases (on-grid together with 6.4.2) and off-grid.
    s = starts["6.4.2A"]
    buy_label = "PLN Electricity Purchase from Captive Power & IPP"
    buy_l, off = _heesi_runs(pages[s], s + 1, True, [(buy_label, _GEN_642A_BUY_LEFT), ("Off Grid", _GEN_642A_OFF)], "HEESI 6.4.2A")
    (buy_r,) = _heesi_runs(pages[s + 1], s + 2, False, [(buy_label, _GEN_642A_BUY_RIGHT)], "HEESI 6.4.2A")
    buy = merge(buy_l, buy_r, _GEN_642A_BUY_LEFT, _GEN_642A_BUY_RIGHT, "6.4.2A")
    _require(set(buy) == set(pln), f"HEESI: 6.4.2 has years {sorted(pln)}, 6.4.2A {sorted(buy)}")
    for y, v in buy.items():
        gap_ok("6.4.2A purchased steam total", y, [v["steam_coal"], v["steam_gas"], v["steam_biomass"]], v["=steam"])
        keep = parts_of(v)
        on_grid = sum(num(v[c]) for c in keep) + pln[y]["=sub_total"]
        if abs(on_grid - v["=on_grid"]) > 0.5 * (len(keep) + 2) and v["steam_biomass"] and v["steam_biomass"] == v["biomass"]:
            # 2015 and 2016: the steam 'Biomass' cell repeats the Biomass PP cell, and Total On Grid counts the
            # figure once. Biomass PP carries the series in every year, so the steam cell is the one left out.
            repeated.append(f"6.4.2A {y}: purchased steam 'Biomass' ({v['steam_biomass']:,.0f} GWh) repeats Biomass PP; "
                            f"Total On Grid counts it once, so it is returned once, as biomass")
            keep = [c for c in keep if c != "steam_biomass"]
        gap_ok("6.4.2A Total On Grid (6.4.2 Sub-Total + purchases)", y, [v[c] for c in keep] + [pln[y]["=sub_total"]], v["=on_grid"])
        records += [("6.4.2A", y, "pln_purchase", c, v[c]) for c in keep]
        printed.setdefault("6.4.2A Total On Grid", {})[y] = v["=on_grid"]
    off_by_year = {}
    for r in off:
        y = r["year"]
        v = dict(zip([c for _a, c in _GEN_642A_OFF], r["values"]))
        _require(y in buy and y not in off_by_year, f"HEESI 6.4.2A: off-grid year {y} unexpected or repeated")
        off_by_year[y] = v
        if "." in r["seps"]:
            dot_rows.append(f"6.4.2A off-grid {y}")
        gap_ok("6.4.2A Total Off Grid", y, [v[c] for c in parts_of(v)], v["=off_grid"])
        gap_ok("6.4.2A Grand Total (on-grid + off-grid)", y, [buy[y]["=on_grid"], v["=off_grid"]], v["=grand_total"])
        records += [("6.4.2A", y, "off_grid", c, v[c]) for c in parts_of(v)]
        printed.setdefault("6.4.2A Total Off Grid", {})[y] = v["=off_grid"]
        printed.setdefault("6.4.2A Grand Total", {})[y] = v["=grand_total"]
    _require(set(off_by_year) == set(buy), f"HEESI 6.4.2A: off-grid years {sorted(off_by_year)}, on-grid {sorted(buy)}")

    # 6.4.2B: 2025 by owner group.
    s = starts["6.4.2B"]
    b_pln, b_own = _heesi_runs(pages[s], s + 1, True, [("PLN", _GEN_642B_PLN), ("IUPTLS & PPU", _GEN_642B_OWN)], "HEESI 6.4.2B")
    (b_buy,) = _heesi_runs(pages[s + 1], s + 2, False, [("PLN Electricity Purchase from IPP, Captive Power, PPU", _GEN_642B_BUY)],
                           "HEESI 6.4.2B")
    _require(len(b_pln) == len(b_own) == len(b_buy) == 1 and b_pln[0]["year"] == b_own[0]["year"],
             "HEESI 6.4.2B: expected one row per owner group, all for one year")
    y25 = b_pln[0]["year"]
    subs25, total25 = {}, None
    for group, cols, r in (("pln", _GEN_642B_PLN, b_pln[0]), ("iuptls_ppu", _GEN_642B_OWN, b_own[0]),
                           ("pln_purchase", _GEN_642B_BUY, b_buy[0])):
        v = dict(zip([c for _a, c in cols], r["values"]))
        if "." in r["seps"]:
            dot_rows.append(f"6.4.2B {group} {y25}")
        gap_ok(f"6.4.2B {group} Sub Total", y25, [v[c] for c in parts_of(v)], v["=sub_total"])
        records += [("6.4.2B", y25, group, c, v[c]) for c in parts_of(v)]
        subs25[group] = v["=sub_total"]
        printed.setdefault(f"6.4.2B {group} Sub Total", {})[y25] = v["=sub_total"]
        total25 = v.get("=total", total25)
    _require(total25 is not None, "HEESI 6.4.2B: no Total")
    gap_ok("6.4.2B Total (PLN + IUPTLS & PPU + purchases)", y25, list(subs25.values()), total25)
    printed["6.4.2B Total"] = {y25: total25}

    df = pd.DataFrame(records, columns=["table", "year", "owner_group", "plant_type", "gwh"])
    df["year"] = df["year"].astype(int)

    # Figures for the brief: renewables (co-firing apart) and coal, on-grid and with off-grid; 2025 by owner group.
    last = max(pln)
    f = df[df["year"] == last]
    on = f[f["owner_group"].isin(["pln", "pln_purchase"])]
    on_total, grand = buy[last]["=on_grid"], off_by_year[last]["=grand_total"]
    ren_on = float(on.loc[on["plant_type"].isin(HEESI_GEN_RENEWABLE), "gwh"].sum())
    ren_all = float(f.loc[f["plant_type"].isin(HEESI_GEN_RENEWABLE), "gwh"].sum())
    coal = float(f.loc[f["plant_type"] == "steam_coal", "gwh"].sum())
    f25 = df[df["year"] == y25]
    ren25 = float(f25.loc[f25["plant_type"].isin(HEESI_GEN_RENEWABLE), "gwh"].sum())
    na = {}
    for (t, g, c), yrs in df[df["gwh"].isna()].groupby(["table", "owner_group", "plant_type"])["year"]:
        ys = sorted(yrs)
        na[f"{t} {g} {c}"] = f"{ys[0]}-{ys[-1]}" if ys == list(range(ys[0], ys[-1] + 1)) and len(ys) > 1 else ", ".join(map(str, ys))
    checks: dict = {
        "tables": {n: f"PDF pp. {i + 1}-{i + 2}, printed pp. {_printed_page(pages[i])}-{_printed_page(pages[i + 1])}"
                   for n, i in starts.items()},
        "years": sorted(pln) + [y25],
        "printed_totals_gwh": printed,
        "max_gap_gwh": {k: round(v, 3) for k, v in worst.items()},
        f"summary_{last}": {
            "on_grid_gwh": on_total,
            "renewable_on_grid_excl_cofiring_gwh": ren_on,
            "renewable_on_grid_share_pct": round(100 * ren_on / on_total, 2),
            "pln_cofiring_gwh": float(on.loc[on["plant_type"] == "steam_cofiring", "gwh"].sum()),
            "on_plus_off_grid_gwh": grand,
            "off_grid_gwh": off_by_year[last]["=off_grid"],
            "renewable_with_off_grid_gwh": ren_all,
            "renewable_with_off_grid_share_pct": round(100 * ren_all / grand, 2),
            "coal_gwh": coal,
            "coal_share_pct": round(100 * coal / grand, 2),
        },
        f"summary_{y25}": {
            "total_gwh": total25,
            "by_owner_group_gwh": subs25,
            "iuptls_ppu_share_pct": round(100 * subs25["iuptls_ppu"] / total25, 2),
            "iuptls_ppu_steam_gwh": float(f25.loc[(f25["owner_group"] == "iuptls_ppu") & (f25["plant_type"] == "steam"), "gwh"].sum()),
            "renewable_gwh": ren25,
            "renewable_share_pct": round(100 * ren25 / total25, 2),
        },
        "cofiring": {
            "6.4.2": "PLN's steam plants have a 'Cofiring/Biomass' column (steam_cofiring), inside the printed steam "
                     "total and the PLN Sub-Total; dedicated 'Biomass PP' is a column of its own (biomass)",
            "6.4.2A": "purchases: steam plants have a 'Biomass' column (steam_biomass), not called co-firing, beside a "
                      "'Biomass PP' column (biomass); off-grid prints 'Biomass + Bionabati PP' (biomass_biofuel); "
                      "no co-firing column",
            "6.4.2B": "one 'Bio Energy PP' figure per owner group (bioenergy); co-firing is not shown apart",
        },
        "notes": _heesi_notes(pages[starts["6.4.2"]]),
    }
    if dot_rows:
        checks["rows_grouping_thousands_with_dot"] = dot_rows
    if repeated:
        checks["repeated_figures"] = repeated
    if na:
        checks["not_available"] = na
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

    # Capacity by owner group. Owner groups summed must give esdm_capacity's non-PLN figures, province by type.
    S24, S19 = DL / "gat2" / "stat2024.pdf", DL / "gat2" / "stat2019.pdf"
    own24, o24 = show("ESDM 2024 capacity by owner group", esdm_capacity_by_owner(S24, 2024))
    for g, mw in {"IPP": 28073, "PPU": 4794, "IUPTLS": 20370}.items():
        assert abs(o24["national_mw"][g] - mw) <= 2, (g, o24["national_mw"])
    assert o24["printed_national_total_mw"] == 53240 and abs(o24["owner_lines_total_mw"] - 53240) <= 3, o24
    iu = o24["national_mw_by_type"]["IUPTLS"]
    assert abs(iu["coal"] + iu["gasified_coal"] - 13315) <= 2, iu
    own19, o19 = show("ESDM 2019 capacity by owner group", esdm_capacity_by_owner(S19, 2019))
    assert abs(o19["national_mw_by_type"]["IO"]["coal"] - 2278) <= 1, o19["national_mw_by_type"]["IO"]
    assert o19["steam_oil_gas_mw"] == {"PPU": {"36 Banten": 600.0}}, o19["steam_oil_gas_mw"]
    for own, cap, lines in ((own24, cap24, sum(o24["owner_lines"].values())), (own19, cap19, sum(o19["owner_lines"].values()))):
        a = own.assign(plant_type=own["plant_type"].replace({"steam_oil_gas": "gas"}))
        a = a.groupby(["province_code", "plant_type"])["mw"].sum()
        b = cap[cap["owner"] == "non_pln"].set_index(["province_code", "plant_type"])["mw"]
        diff = (a.reindex(b.index, fill_value=0.0) - b).abs()
        print(f"\nowner groups vs esdm_capacity non-PLN, by province and type: largest gap {diff.max():.3f} MW over {lines} owner lines")
        assert diff.max() <= 2.0 and set(a.index) <= set(b.index), diff.sort_values().tail()

    # National rows, printed; 2024 non-PLN by type is national minus PLN.
    nat24, n24 = show("ESDM 2024 national capacity", esdm_capacity_national(S24, 2024))
    assert n24["printed_total_mw"] == {"all": 100649, "pln": 47409, "non_pln": 53240}, n24["printed_total_mw"]
    assert "non_pln" in n24["derived"]
    nt = nat24.set_index(["owner", "plant_type"])["mw"]
    assert nt["non_pln", "coal"] == 54339 - 19863 and nt["all", "total"] == 100649
    nat19, n19 = show("ESDM 2019 national capacity", esdm_capacity_national(S19, 2019))
    assert n19["printed_total_mw"] == {"all": 69678.85, "pln": 42355.17, "non_pln": 27323.73}, n19["printed_total_mw"]
    sog = n19["steam_oil_gas_mw"]
    assert (sog["all"]["national"], sog["pln"]["national"], sog["non_pln"]["national"]) == (2060, 1460, 600), sog
    nt = nat19.set_index(["owner", "plant_type"])["mw"]
    assert nt["non_pln", "steam_oil_gas"] == 600 and nt["all", "steam_oil_gas"] == 2060

    pt24, p24 = show("ESDM 2024 province totals", esdm_capacity_province_totals(S24, 2024))
    assert p24["indonesia_mw"] == {"all": 100649, "pln": 47409, "non_pln": 53240} and len(pt24) == 3 * 34
    pt19, p19 = show("ESDM 2019 province totals", esdm_capacity_province_totals(S19, 2019))
    assert p19["indonesia_mw"] == {"all": 69678.85, "pln": 42355.17, "non_pln": 27323.73} and len(pt19) == 3 * 34

    el24, e24 = show("ESDM 2024 electrification", esdm_electrification(DL / "gat2" / "stat2024.pdf", 2024))
    assert e24["national_ratio_pct"] == 99.83 and len(el24) == 34
    e = el24.set_index("province_code")
    assert (e.loc["94", "pln_households"], e.loc["94", "households"]) == (532659, 916714), e.loc["94"].to_dict()
    assert round(e.loc["94", "pln_share_pct"], 1) == 58.1 and round(e.loc["94", "ratio_pct"], 2) == 96.73
    assert "LTSHE" in e24["non_pln_households_note"]["text"], e24["non_pln_households_note"]
    el19, e19 = show("ESDM 2019 electrification", esdm_electrification(DL / "gat2" / "stat2019.pdf", 2019))
    assert e19["national_ratio_pct"] == 98.89 and len(el19) == 34
    assert "LTSHE" in e19["non_pln_households_note"]["text"], e19["non_pln_households_note"]

    re25, h25 = show("HEESI 2025 renewable capacity", heesi_renewable_capacity(DL / "heesi" / "heesi2025.pdf"))
    ev25, v25 = show("HEESI 2025 EV charging", heesi_ev_charging(DL / "heesi" / "heesi2025.pdf"))
    assert (v25["total_spklu"], v25["total_spbklu"]) == (4778, 1936)
    assert (int(ev25["spklu"].sum()), int(ev25["spbklu"].sum())) == (4778, 1936)

    gen, g = show("HEESI 2025 generation", heesi_generation(DL / "heesi" / "heesi2025.pdf"))
    s24 = g["summary_2024"]
    assert (s24["on_grid_gwh"], s24["renewable_on_grid_excl_cofiring_gwh"]) == (343892, 39566), s24
    assert round(s24["renewable_on_grid_share_pct"], 1) == 11.5, s24
    assert (s24["on_plus_off_grid_gwh"], s24["renewable_with_off_grid_gwh"], s24["coal_gwh"]) == (371572, 67247, 228434), s24
    assert (s24["renewable_with_off_grid_share_pct"], s24["coal_share_pct"]) == (18.10, 61.48), s24
    s25 = g["summary_2025"]
    assert (s25["total_gwh"], s25["by_owner_group_gwh"]["iuptls_ppu"], s25["iuptls_ppu_steam_gwh"]) == (494353, 144470, 101720), s25
    gt = gen.groupby(["table", "year", "owner_group"])["gwh"].sum()
    for y in g["years"][:-1]:     # rows add up to the printed totals: on-grid, grand total
        assert abs(gt["6.4.2", y, "pln"] + gt["6.4.2A", y, "pln_purchase"] - g["printed_totals_gwh"]["6.4.2A Total On Grid"][y]) <= 8
        assert abs(gt["6.4.2", y, "pln"] + gt["6.4.2A", y, "pln_purchase"] + gt["6.4.2A", y, "off_grid"]
                   - g["printed_totals_gwh"]["6.4.2A Grand Total"][y]) <= 8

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
