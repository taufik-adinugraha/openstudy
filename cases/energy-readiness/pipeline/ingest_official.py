"""Official sources: BPS's regions, BPS web API series, BPK's audit opinions, the fiscal-capacity maps.

This step only loads. Every file fetched is kept as served under data/raw/ (hashed in the manifest), every
table is checked against what the same source prints about itself, and tidy tables go to data/official/.
Nothing is compared with anything else here.

    uv run python pipeline/ingest_official.py [regions|bps|bpk|pmk]...

Codes. regions.parquet lists both waves' codes (regions.py). The other tables carry the code a row had in its
own year: before 2022 the 2021 wave's coding, from 2022 on the 2024 wave's, except the BPS series, which
keep the codes BPS serves them under (the 34-province coding up to 2023, the 38-province coding from 2024;
checked here). So each wave finds its own years under its own codes; regions.crosswalk() pairs the 26 codes
the Papua split changed.

(The village-census books are read by podes_tables.py, not here.)
"""

from __future__ import annotations

import functools
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

import numpy as np
import pandas as pd

import bps
import config
import regions
import util

BPS_YEARS = (2020, 2025)

BPK_IHPS_URL = "https://www.bpk.go.id/assets/files/ihps/2025/I/ihps_i_2025_1765248795.pdf"   # listed on bpk.go.id/ihps
OPINIONS = ("WTP", "WDP", "TW", "TMP")
BPK_LATE = "*"           # printed where a government had not submitted its accounts ('Terlambat menyampaikan')

# The fiscal-capacity map in force in each wave year (plan 4b, C4; definition D6). Each map is set in
# August-December of year Y from year Y's regional budgets and stays in force until the next one replaces it
# (Pasal 5 of each), so the map in force through most of a year, including the months the village census was
# taken, is the one set the year before: PMK 120/PMK.07/2020 (promulgated 1 Sep 2020, replaced 1 Sep 2021)
# for 2021, and PMK 84/2023 (promulgated 1 Sep 2023, replaced by PMK 65/2024, set 19 Sep 2024) for 2024.
# Both are on JDIH BPK. (Read instead as "computed from the wave year's budgets", the maps would be PMK
# 116/PMK.07/2021 and PMK 65/2024 as amended by PMK 127/2024; also on JDIH BPK, not used.)
PMK_MAPS = {
    2021: {"pmk": "PMK 120/PMK.07/2020", "number": 120, "set_in": 2020, "data_year": 2020,
           "in_force": "1 Sep 2020 to 31 Aug 2021",
           "page": "https://peraturan.bpk.go.id/Details/144738/pmk-no-120pmk072020",
           "url": "https://peraturan.bpk.go.id/Download/136508/120_PMK.07_2020.pdf",
           "provinces": 34, "regencies": 508},
    2024: {"pmk": "PMK 84 Tahun 2023", "number": 84, "set_in": 2023, "data_year": 2023,
           "in_force": "1 Sep 2023 to Sep 2024 (replaced by PMK 65/2024)",
           "page": "https://peraturan.bpk.go.id/Details/268292/pmk-no-84-tahun-2023",
           "url": "https://peraturan.bpk.go.id/Download/325641/2023pmkeuangan084.pdf",
           "provinces": 38, "regencies": 508},
}
PMK_CATEGORIES = ("Sangat Rendah", "Rendah", "Sedang", "Tinggi", "Sangat Tinggi")


def _out() -> Path:
    p = config.DATA / "official"
    p.mkdir(parents=True, exist_ok=True)
    return p


class CheckFailed(SystemExit):
    """A table disagrees with itself or with a total printed in the same document."""


def _require(ok: bool, message: str) -> None:
    if not ok:
        raise CheckFailed(message)


def _pdf_pages(path: Path) -> list[str]:
    """The PDF's pages as `pdftotext -layout` text (poppler); index i is PDF page i + 1."""
    exe = shutil.which("pdftotext") or "/opt/homebrew/bin/pdftotext"
    out = subprocess.run([exe, "-layout", "-enc", "UTF-8", str(path), "-"], capture_output=True, check=True)
    return out.stdout.decode("utf-8", "replace").split("\f")


def _flat(text: str) -> str:
    return " ".join(text.split())


def _id_number(tok: str) -> float:
    """'0,220' or '84,24' (Indonesian decimals) as a float."""
    return float(tok.replace(".", "").replace(",", "."))


# ── regions ──────────────────────────────────────────────────────────────────────────────────────
def load_regions() -> None:
    regions.build()


# ── BPS web API series (definition D4) ───────────────────────────────────────────────────────────
def _bps_rows(df: pd.DataFrame) -> pd.DataFrame:
    """BPS's rows (vervar) to code and level: 9999 is Indonesia, NN00 a province, NNRR a regency."""
    v = df["item"].astype(int)
    out = pd.DataFrame({
        "code": np.where(v == 9999, "ID", np.where(v % 100 == 0, (v // 100).astype(str), v.astype(str))),
        "level": np.where(v == 9999, "national", np.where(v % 100 == 0, "province", "regency")),
        "name": df["item_label"].str.replace(r"<[^>]+>", "", regex=True).str.strip(),
        "year": pd.to_numeric(df["year"], errors="coerce"),
        "value": pd.to_numeric(df["value"], errors="coerce"),
    })
    return out


def load_bps() -> None:
    """Vars 2832, 416 and 415 for 2020-2025 from BPS's national domain (0000), whose tables list every
    province and every regency (579 rows: 514 regencies, 38 provinces, Indonesia, and the 26 regencies the
    Papua split renumbered, under their old codes too). Provincial domains number their variables
    differently and are not used."""
    reg = regions.load()
    sets = {w: set(reg.loc[reg.wave == w, "code"]) for w in config.WAVES}
    names = {w: dict(zip(reg.loc[reg.wave == w, "code"], reg.loc[reg.wave == w, "name"])) for w in config.WAVES}
    meta, out = {}, _out()
    for name, spec in config.BPS.items():
        raw, m = bps.table(spec["var"], BPS_YEARS, domain="0000")
        if raw.empty:
            raise SystemExit(f"BPS var {spec['var']} ({name}) returned nothing")
        df = _bps_rows(raw)
        df = df[df["year"].between(*BPS_YEARS)]
        # a call may return more years than it asked for; the same cell must then carry the same value
        conflict = df.groupby(["code", "year"])["value"].nunique()
        _require((conflict <= 1).all(), f"BPS var {spec['var']}: one cell served with two values: "
                                        f"{conflict[conflict > 1].index.tolist()[:5]}")
        df = df.drop_duplicates(["code", "year"]).dropna(subset=["value"])
        lo, hi = {"households_electricity": (0, 100), "years_schooling": (0, 20)}.get(name, (0, np.inf))
        _require(df["value"].between(lo, hi).all(), f"BPS var {spec['var']}: values outside {lo}-{hi}")
        national = df[df.level == "national"].set_index("year")["value"].to_dict()
        df = df[df.level != "national"]
        # which coding each year is served in, and what each wave year covers
        coding, missing = {}, {}
        for y, g in df.groupby("year"):
            codes = set(g["code"])
            fits = [w for w in config.WAVES if codes <= sets[w]]
            _require(bool(fits), f"BPS var {spec['var']} {y}: codes in neither wave's list: "
                                 f"{sorted(codes - sets[2021] - sets[2024])[:10]}")
            coding[int(y)] = fits[0] if len(fits) == 1 else "either"
        for w in config.WAVES:
            got = set(df.loc[df.year == w, "code"])
            _require(coding.get(w) in (w, "either"),
                     f"BPS var {spec['var']}: {w} is served in {coding.get(w)}'s coding")
            miss = sorted(sets[w] - got)
            missing[w] = [f"{c} {names[w][c]}" for c in miss]
        df = df[["code", "level", "name", "year", "value"]].astype({"year": int})
        df.to_parquet(out / f"bps_{name}.parquet", index=False)
        n = {w: int(((df.year == w) & (df.level == "regency")).sum()) for w in config.WAVES}
        meta[name] = {**m, "var": spec["var"], "domain": "0000", "rows": len(df),
                      "years": sorted(int(y) for y in df["year"].unique()), "coding_by_year": coding,
                      "regencies_in_wave_year": n, "missing_in_wave_year": missing,
                      "indonesia": {int(k): v for k, v in national.items()}}
        print(f"  [bps] {name}: var {spec['var']}, {len(df):,} rows, years {meta[name]['years']}; regencies with "
              f"a value in 2021 {n[2021]}, in 2024 {n[2024]}; coding by year {coding}; "
              f"missing in wave years: {sum(len(v) for v in missing.values())}")
    (out / "bps_meta.json").write_text(json.dumps(meta, indent=1, default=str))


# ── BPK audit opinions (definition D5) ───────────────────────────────────────────────────────────
_BPK_PROV = re.compile(r"^\s*(\d{1,2})\s+Provinsi\s+(\S.*?)\s*$")
_BPK_COUNTS = re.compile(r"^\s*(LKPD|Jumlah)((?:\s+\d+){5})\s*$")
_BPK_HEAD = re.compile(r"Entitas Pemerintah Daerah\s+2020\s+2021\s+2022\s+2023\s+2024")
_BPK_ENTITY = re.compile(r"^\s*(\d{1,3})\s+(\d{1,3})\s+(\S.*)$")


def _bpk_cells(line: str, start: int, years: dict[int, float]) -> tuple[str, dict[int, tuple[int, str]]]:
    """The entity name and its (count, opinion) cells, each placed under the nearest year heading."""
    words = [(m.start(), m.end(), m.group()) for m in re.finditer(r"\S+", line) if m.start() >= start]
    cells, name, i = {}, [], 0
    while i < len(words):
        x0, x1, w = words[i]
        nxt = words[i + 1] if i + 1 < len(words) else None
        if w in ("0", "1") and nxt and (nxt[2] in OPINIONS or nxt[2] == BPK_LATE):
            centre = (x0 + nxt[1]) / 2
            y = min(years, key=lambda k: abs(years[k] - centre))
            _require(y not in cells, f"BPK annex: two cells under {y}: {line.strip()!r}")
            cells[y] = (int(w), nxt[2])
            i += 2
            continue
        _require(not cells, f"BPK annex: text after the cells: {line.strip()!r}")
        name.append(w)
        i += 1
    return " ".join(name), cells


def _bpk_summary(pages: list[str]) -> dict:
    """The counts BPK prints about its own table in chapter II (IHPS I 2025, pp. 65-66)."""
    flat = _flat(" ".join(pages))
    found = {}
    m = re.search(r"atas (\d+) LKPD Tahun 2024, mengungkapkan opini Wajar Tanpa Pengecualian \(WTP\) atas (\d+) "
                  r"\([\d,]+%\) LKPD, opini Wajar Dengan Pengecualian \(WDP\) atas (\d+) \([\d,]+%\) LKPD, dan opini "
                  r"Tidak Menyatakan Pendapat \(TMP\) atas (\d+)", flat)
    _require(m is not None, "BPK: the 2024 opinion counts were not found in chapter II")
    found[2024] = {"total": int(m.group(1)), "WTP": int(m.group(2)), "WDP": int(m.group(3)), "TMP": int(m.group(4)),
                   "TW": 0}
    m = re.search(r"Pada LKPD Tahun 2023, sebanyak (\d+) dari (\d+) LKPD memperoleh opini WTP", flat)
    _require(m is not None, "BPK: the 2023 WTP count was not found")
    found[2023] = {"WTP": int(m.group(1)), "total": int(m.group(2))}
    m = re.search(r"opini WTP naik sebesar [\d,]+ poin persen, yaitu dari ([\d,]+)% pada LKPD Tahun 2020", flat)
    m2 = re.search(r"opini WDP juga naik sebesar [\d,]+ poin persen dari ([\d,]+)% pada LKPD Tahun 2020", flat)
    _require(m is not None and m2 is not None, "BPK: the 2020 shares were not found")
    found[2020] = {"WTP_pct": m.group(1), "WDP_pct": m2.group(1)}       # as printed: '89,7', '9'
    # by level, 2024; the sentence sits beside a chart, so the right-hand column is read on its own
    page = next((p for p in pages if "Berdasarkan tingkat pemerintahan, opini" in p), None)
    _require(page is not None, "BPK: the 2024 by-level sentence was not found")
    col = min(ln.index("Berdasarkan tingkat") for ln in page.split("\n") if "Berdasarkan tingkat" in ln)
    right = _flat(" ".join(ln[col:] for ln in page.split("\n") if len(ln) > col))
    m = re.search(r"WTP dicapai oleh (\d+) dari (\d+) pemerintah provinsi \(pemprov\) \(\d+%\), (\d+) dari (\d+) "
                  r"pemkab \([\d,]+%\), dan (\d+) dari (\d+) pemkot", right)
    _require(m is not None, f"BPK: the 2024 by-level counts were not read: {right[:300]!r}")
    n = [int(x) for x in m.groups()]
    found["2024_by_level"] = {"province": (n[0], n[1]), "regency": (n[2], n[3]), "city": (n[4], n[5])}
    return found


def load_bpk() -> None:
    """Every regional government's opinion on its own accounts, 2020-2024, from IHPS I 2025 annex C.1.1.
    Rows are written as printed (one per government and year with a cell); a government created in 2022 has
    no cell before its first accounts. '*' marks accounts not submitted in time (no opinion)."""
    pdf = util.download(BPK_IHPS_URL, config.RAW / "bpk" / "ihps_i_2025.pdf", min_bytes=5_000_000)
    pages = _pdf_pages(pdf)
    first = next((i for i, p in enumerate(pages) if re.search(r"(?m)^\s*Lampiran C\.1\.1\s*$", p)
                  and re.search(r"(?m)^\s*Daftar Opini LKPD Tahun 2020-2024\s*$", p)), None)
    _require(first is not None, "BPK: annex C.1.1 not found")
    g = regions.Gazetteer()
    rows, provinces, totals = [], [], None
    prov = None
    for pno in range(first, len(pages)):
        page = pages[pno]
        if pno > first and re.search(r"(?m)^\s*Lampiran C\.1\.2\s*$", page):
            break
        lines = page.split("\n")
        head = next((ln for ln in lines if _BPK_HEAD.search(ln)), None)
        _require(head is not None, f"BPK annex: no year heading on PDF page {pno + 1}")
        years = {int(m.group()): (m.start() + m.end()) / 2 for m in re.finditer(r"20(?:2[0-4])", head)}
        for ln in lines:
            if _BPK_HEAD.search(ln) or not ln.strip():
                continue
            m = _BPK_PROV.match(ln)
            if m:
                code = g.province(m.group(2))
                _require(code is not None, f"BPK annex: province {m.group(2)!r} not recognised")
                prov = {"no": int(m.group(1)), "name": m.group(2), "code": code, "printed": None, "rows": []}
                provinces.append(prov)
                continue
            m = _BPK_COUNTS.match(ln)
            if m:
                vals = dict(zip(range(2020, 2025), map(int, m.group(2).split())))
                if m.group(1) == "LKPD":
                    prov["printed"] = vals
                else:
                    totals = vals
                continue
            m = _BPK_ENTITY.match(ln)
            if m and prov is not None:
                name, cells = _bpk_cells(ln, m.start(3), years)
                _require(bool(cells), f"BPK annex: no opinion cells in {ln.strip()!r}")
                rec = {"no": int(m.group(2)), "province": prov["code"], "name": name, "cells": cells,
                       "col": m.start(3)}
                prov["rows"].append(rec)
                rows.append(rec)
                continue
            # the rest of a long name, on the next line under the name column
            if (rows and re.fullmatch(r"[A-Za-z .'()-]+", ln.strip()) and totals is None
                    and abs((len(ln) - len(ln.lstrip())) - rows[-1]["col"]) <= 4):
                rows[-1]["name"] += " " + ln.strip()
                continue
            if totals is not None or re.search(r"Lampiran|IHPS I Tahun 2025|Daftar Opini LKPD|Keterangan", ln):
                continue                                   # page furniture, and the legend after the Jumlah row
            raise CheckFailed(f"BPK annex: line not read on PDF page {pno + 1}: {ln.strip()!r}")
    # the annex against itself
    _require([r["no"] for r in rows] == list(range(1, len(rows) + 1)), "BPK annex: entity numbers not continuous")
    _require(len(provinces) == 38 and [p["no"] for p in provinces] == list(range(1, 39)), "BPK annex: not 38 provinces")
    _require(totals is not None, "BPK annex: the Jumlah row was not read")
    for p in provinces:
        for y in range(2020, 2025):
            n = sum(r["cells"].get(y, (0, None))[0] for r in p["rows"])
            _require(n == p["printed"][y], f"BPK annex: {p['name']} {y}: {n} accounts read, {p['printed'][y]} printed")
    for y in range(2020, 2025):
        _require(sum(p["printed"][y] for p in provinces) == totals[y], f"BPK annex: provinces do not add to Jumlah {y}")
    # codes: a provincial government is its province; the rest are matched within their province
    out_rows, unmatched = [], []
    for r in rows:
        nm = r["name"]
        # a provincial government: 'Pemerintah Aceh', 'Pemda D.I. Yogyakarta', 'Prov. ...'
        if re.match(r"^(Prov\.|Provinsi|Pemerintah|Pemda|Pemprov)\s", nm):
            code, level = (g.province(re.sub(r"^(Pemerintah|Pemda|Pemprov)\s+", "", nm)), "province")
            _require(code == r["province"], f"BPK annex: {nm!r} is not the government of its province")
        else:
            code, level = g.regency(nm, r["province"], wave=2024), "regency"
        if code is None:
            unmatched.append(f"{r['province']} {nm}")
            continue
        for y, (n, op) in r["cells"].items():
            c = g.to_wave(code, 2021) if (level == "regency" and y < regions.SPLIT_FIRST_YEAR) else code
            out_rows.append({"code": c, "level": level, "name": nm, "year": y,
                             "opinion": op if n == 1 else BPK_LATE})
    _require(not unmatched, f"BPK annex: names not matched to BPS codes: {unmatched}")
    df = pd.DataFrame(out_rows)
    _require(not df.duplicated(["code", "level", "year"]).any(), "BPK annex: two opinions for one government and year")
    # the annex against BPK's printed summary
    summ = _bpk_summary(pages)
    have = df[df.opinion.isin(OPINIONS)].groupby(["year", "opinion"]).size().unstack(fill_value=0)
    for y in (2023, 2024):
        _require(int(have.loc[y].sum()) == summ[y]["total"], f"BPK: {y}: {int(have.loc[y].sum())} opinions read, "
                                                             f"{summ[y]['total']} printed")
        for op in OPINIONS:
            if op in summ[y]:
                _require(int(have.loc[y].get(op, 0)) == summ[y][op], f"BPK: {y} {op}: {int(have.loc[y].get(op, 0))} "
                                                                     f"read, {summ[y][op]} printed")
    for op in ("WTP", "WDP"):                        # a printed share must be the read share, rounded as printed
        printed = summ[2020][f"{op}_pct"]
        decimals = len(printed.split(",")[1]) if "," in printed else 0
        pct = 100 * have.loc[2020].get(op, 0) / have.loc[2020].sum()
        _require(abs(pct - _id_number(printed)) <= 0.5 * 10 ** -decimals + 1e-9,
                 f"BPK: 2020 {op} {pct:.2f}%, printed {printed}%")
    d24 = df[(df.year == 2024) & df.opinion.isin(OPINIONS)]
    kind = np.where(d24.level == "province", "province",
                    np.where(d24.code.map(regions.is_city_code), "city", "regency"))
    for k, (wtp, n) in summ["2024_by_level"].items():
        sub = d24[kind == k]
        _require((int((sub.opinion == "WTP").sum()), len(sub)) == (wtp, n),
                 f"BPK: 2024 {k}: {(sub.opinion == 'WTP').sum()} WTP of {len(sub)} read, {wtp} of {n} printed")
    # what the index will find: regencies without a government of their own (Jakarta's administrative units)
    reg = regions.load()
    no_own = {}
    for w, years in config.AUDIT_YEARS.items():
        codes = set(reg.loc[(reg.wave == w) & (reg.level == "regency"), "code"])
        have_codes = set(df.loc[df.year.isin(years) & (df.level == "regency"), "code"])
        no_own[w] = sorted(codes - have_codes)
    out = _out()
    df.to_parquet(out / "bpk_opinions.parquet", index=False)
    counts = {int(y): {k: int(v) for k, v in r.items()} for y, r in
              df.groupby(["year", "opinion"]).size().unstack(fill_value=0).iterrows()}
    rec = {"source": BPK_IHPS_URL, "annex_pdf_pages": [first + 1, pno], "governments": len(rows),
           "printed_totals": totals, "opinions_by_year": counts, "printed_summary": summ,
           "regencies_without_own_accounts": no_own,
           "coding": f"years before {regions.SPLIT_FIRST_YEAR} in the 2021 wave's codes, later years in 2024's"}
    (out / "bpk_checks.json").write_text(json.dumps(rec, indent=1, default=str))
    print(f"  [bpk] {len(rows)} governments on PDF pp. {first + 1}-{pno}; opinions by year {counts}; printed totals "
          f"{totals} and BPK's own summary (2020 shares, 2023 WTP, 2024 by opinion and by level) agree; regencies "
          f"without accounts of their own in the audit years: {no_own}")


# ── fiscal-capacity maps (definition D6) ─────────────────────────────────────────────────────────
# A row: number, name (sometimes printed on the lines above and below instead), ratio, category. The
# regulations' text layers carry their publisher's OCR, so stray dots and split words are tolerated.
_PMK_ROW = re.compile(r"^\s*(\d{1,3})\.?(?:\s+(\S.*?))?\s{2,}(\d+\s?[,.]\s?\d+)[\s.,·•:;'`]*([A-Za-z][A-Za-z ]*?)\s*$")
_PMK_TEXT = re.compile(r"^\s+([A-Z][A-Za-z.'() -]*?)\s*$")
_PMK_TAIL = re.compile(r"^\s+([A-Za-z][A-Za-z.'() -]*?)?\s{2,}(\d+\s?[,.]\s?\d+)[\s.,·•:;'`]*([A-Za-z][A-Za-z ]*?)\s*$")


# The text layers' OCR misreads a few prefixes ('Kah.Tebo', 'Kata Metro', 'KotaAmbon'); they are put right
# before matching. A name the OCR misspelt ('Kab. Bogar') is matched only if exactly one regency of the
# province printed next to it is one letter away; every such match is listed in pmk_checks.json.
_PMK_OCR = ((r"^Kah\.?\s*", "Kab. "), (r"^Kab\.(?=\S)", "Kab. "), (r"^Kata\s+", "Kota "), (r"^Kota(?=[A-Z])", "Kota "))


def _pmk_codes(got: list, wave: int, g: regions.Gazetteer, where: str) -> tuple[list[str], list[str]]:
    """BPS codes for a map's regency rows, which are printed in province order but without provinces."""
    names = [functools.reduce(lambda s, pr: re.sub(pr[0], pr[1], s), _PMK_OCR, n) for _, n, _, _ in got]
    codes: list[str | None] = [None] * len(names)
    near = None
    for i, n in enumerate(names):
        codes[i] = g.regency_national(n, wave, near)
        if codes[i]:
            near = g.province_of(codes[i], wave)
    reg = g.df[(g.df.wave == wave) & (g.df.level == "regency")]
    fuzzy = []
    for i, n in enumerate(names):
        if codes[i]:
            continue
        before = next((c for c in reversed(codes[:i]) if c), None)       # the nearest matched rows either side
        after = next((c for c in codes[i + 1:] if c), None)
        around = {regions.fold(g.province_of(c, wave)) for c in (before, after) if c}
        hits = [(c, reg.loc[reg.code == c, "name"].iloc[0]) for c in g.regency_near(n, around, wave, exclude=codes)]
        _require(len(hits) == 1, f"{where}: {got[i][1]!r} (row {got[i][0]}) not matched to a BPS code ({hits})")
        codes[i] = hits[0][0]
        fuzzy.append(f"{got[i][1]} -> {hits[0][0]} {hits[0][1]}")
    # each province's rows must be one run, as the regulation prints them
    runs = [g.province_of(c, wave) for c in codes]
    blocks = [p for j, p in enumerate(runs) if j == 0 or p != runs[j - 1]]
    _require(len(blocks) == len(set(blocks)), f"{where}: a province's rows are not together: {blocks}")
    return codes, fuzzy


def _pmk_rows(block: list[str], where: str) -> list[tuple[int, str, float, str]]:
    """(number, name, ratio, category) for every row of one section."""
    items, skip = [], set()
    for i, ln in enumerate(block):
        if i in skip:
            continue
        m = _PMK_ROW.match(ln)
        if m and _pmk_category(m.group(4)):
            items.append({"line": i, "no": int(m.group(1)), "name": m.group(2),
                          "ratio": _id_number(re.sub(r"\s", "", m.group(3)).rstrip(".")),
                          "cat": _pmk_category(m.group(4))})
            continue
        head = re.match(r"^\s*(\d{1,3})\.?\s+((?:Kab|Kota|Prov)\S*(?:\s\S+)*)\s*$", ln)
        tail = _PMK_TAIL.match(block[i + 1]) if head and i + 1 < len(block) else None
        if head and tail and _pmk_category(tail.group(3)):     # the name's end, ratio and category on the next line
            items.append({"line": i + 1, "no": int(head.group(1)), "name": f"{head.group(2)} {tail.group(1) or ''}",
                          "ratio": _id_number(re.sub(r"\s", "", tail.group(2)).rstrip(".")),
                          "cat": _pmk_category(tail.group(3))})
            skip.add(i + 1)
        elif re.match(r"^\s*\d{1,3}\.?\s+(Kab|Kota|Prov)", ln):
            raise CheckFailed(f"{where}: row not read: {ln.strip()!r}")
    text = {i: _PMK_TEXT.match(ln).group(1) for i, ln in enumerate(block)
            if _PMK_TEXT.match(ln) and "Nama Daerah" not in ln}
    rows_at = {it["line"]: it for it in items}
    used = set()
    for it in items:                       # a name printed above and below its row's numbers
        if not it["name"]:
            parts = [text[j] for j in (it["line"] - 1, it["line"] + 1) if j in text]
            used |= {j for j in (it["line"] - 1, it["line"] + 1) if j in text}
            _require(bool(parts), f"{where}: row {it['no']} has no name")
            it["name"] = " ".join(parts)
    for it in items:                       # a name's start on the line above its row
        j = it["line"] - 1
        if j in text and j not in used and not re.match(r"(Kab|Kota|Prov)", it["name"]):
            it["name"] = f"{text[j]} {it['name']}"
            used.add(j)
    for j, t in sorted(text.items()):      # the rest of a name, on the line after its row
        if j not in used and (j - 1) in rows_at:
            rows_at[j - 1]["name"] += " " + t
    return [(it["no"], " ".join(it["name"].split()), it["ratio"], it["cat"]) for it in items]


def _pmk_category(text: str) -> str | None:
    key = re.sub(r"[^a-z]", "", text.lower())
    for c in PMK_CATEGORIES:
        if key == c.lower().replace(" ", ""):
            return c
    return None


def _pmk_cuts(lines: list[str]) -> list[list[float]]:
    """The category bounds printed in the body, one block per level (provinces, then regencies)."""
    blocks = []
    for i, ln in enumerate(lines):
        if re.search(r"Rentang\s+(IKFD|RKFD)", ln):
            body = re.sub(r"(\d)\s*,\s*(\d)", r"\1,\2", " ".join(lines[i + 1:i + 9]))
            body = re.sub(r"(\d,)\s+(\d)", r"\1\2", body)
            cuts = sorted({_id_number(x) for x in re.findall(r"\d+,\d{3}", body)})
            _require(len(cuts) == 4, f"PMK: category bounds not read ({cuts})")
            blocks.append(cuts)
    _require(len(blocks) == 2, f"PMK: {len(blocks)} blocks of category bounds, expected 2")
    return blocks


def _pmk_table(pages: list[str], spec: dict, wave: int, g: regions.Gazetteer) -> tuple[pd.DataFrame, dict]:
    lines = [ln for p in pages for ln in p.split("\n")]
    cuts = _pmk_cuts(lines)
    a = next(i for i, ln in enumerate(lines) if re.search(r"^\s*A\.\s*PETA KAPASITAS FISKAL DAERAH PROVINS", ln))
    b = next(i for i, ln in enumerate(lines) if re.search(r"^\s*B\.\s*PETA KAPASITAS FISKAL DAERAH KABUPATEN", ln))
    sections = {"province": lines[a:b], "regency": lines[b:]}
    rows, records = [], {}
    for level, block in sections.items():
        got = _pmk_rows(block, f"PMK {spec['pmk']} {level}")
        nos = [r[0] for r in got]
        want = spec["provinces"] if level == "province" else spec["regencies"]
        _require(nos == list(range(1, want + 1)), f"PMK {spec['pmk']} {level}: rows numbered {nos[:3]}..{nos[-3:]} "
                                                  f"({len(nos)}), expected 1..{want}")
        bounds = cuts[0] if level == "province" else cuts[1]
        for no, name, ratio, cat in got:
            expect = PMK_CATEGORIES[sum(ratio >= c for c in bounds)]
            _require(cat == expect, f"PMK {spec['pmk']}: {name} {ratio} is printed {cat!r}; its bounds say {expect!r}")
        if level == "province":
            codes, fuzzy = [g.province(name) for _, name, _, _ in got], []
            wave_provs = set(g.df.loc[(g.df.wave == wave) & (g.df.level == "province"), "code"])
            stray = [n for (_, n, _, _), c in zip(got, codes) if c not in wave_provs]
            _require(not stray, f"PMK {spec['pmk']}: provinces not in the {wave} list: {stray}")
        else:
            codes, fuzzy = _pmk_codes(got, wave, g, f"PMK {spec['pmk']}")
        for (no, name, ratio, cat), code in zip(got, codes):
            rows.append({"code": code, "level": level, "name": name, "year": wave, "ratio": ratio, "category": cat})
        records[level] = {"rows": len(got), "bounds": bounds, "matched_one_letter_off": fuzzy}
    df = pd.DataFrame(rows)
    twice = df[df.duplicated(["code", "level"], keep=False)].values.tolist()
    _require(not twice, f"PMK {spec['pmk']}: one code matched twice: {twice}")
    return df, records


def load_pmk() -> None:
    """The fiscal-capacity ratio and category of every province and regency in the map in force in each wave
    year (PMK_MAPS). Each map's rows are numbered without gaps, every printed category agrees with the bounds
    the regulation itself prints, and every name is matched to one BPS code of that wave."""
    g = regions.Gazetteer()
    frames, rec = [], {}
    for wave, spec in PMK_MAPS.items():
        pdf = util.download(spec["url"], config.RAW / "pmk" / Path(spec["url"]).name, min_bytes=100_000)
        pages = _pdf_pages(pdf)
        head = _flat(" ".join(pages[:2])).upper()
        num = re.search(r"NOMOR\s+(.+?)\s+TENTANG", head)
        _require("PETA KAPASITAS FISKAL DAERAH" in head and num is not None
                 and re.match(rf"{spec['number']}\b", num.group(1)) and str(spec["set_in"]) in num.group(1),
                 f"{spec['url']}: not {spec['pmk']} on the fiscal-capacity map ({num.group(1) if num else None!r})")
        df, r = _pmk_table(pages, spec, wave, g)
        frames.append(df)
        reg = g.df[(g.df.wave == wave) & (g.df.level == "regency")]
        absent = sorted(set(reg.code) - set(df.loc[df.level == "regency", "code"]))
        rec[wave] = {**spec, "printed_number": num.group(1), **r,
                     "regencies_without_a_ratio": [f"{c} {n}" for c, n in zip(reg.code, reg.name) if c in absent]}
        print(f"  [pmk] {wave}: {spec['pmk']} ({spec['in_force']}): {r['province']['rows']} provinces, "
              f"{r['regency']['rows']} regencies and cities, categories agree with the printed bounds; BPS regencies "
              f"without a ratio of their own: {len(absent)} ({', '.join(rec[wave]['regencies_without_a_ratio'])})")
    out = _out()
    pd.concat(frames, ignore_index=True).to_parquet(out / "pmk_fiscal.parquet", index=False)
    (out / "pmk_checks.json").write_text(json.dumps(rec, indent=1, default=str))


# ── BPS's village-census books (plan, section 3; definitions D2, A4, A5) ─────────────────────────
API = "https://webapi.bps.go.id/v1/api"
# Titles vary: "Provinsi" is sometimes left out, one is spelt "Statisitik", two carry no year (amendment A8), and
# executive summaries ("Ringkasan Eksekutif ...") are other publications and do not match.
BOOK_TITLE = re.compile(r"^Statis\w*tik Potensi (Desa|Kelurahan) (?:(?P<nat>Indonesia)|(?:Provinsi )?(?P<prov>.+?))"
                        r"(?: (?P<wave>\d{4}))?$")
PODES_WAVES = (2021, 2024, 2025)


def _publications(domain: str, keyword: str) -> list[dict]:
    """Every publication BPS's web API lists for a domain and keyword, all pages."""
    out, page = [], 1
    while True:
        url = f"{API}/list/model/publication/lang/ind/domain/{domain}/keyword/{keyword}/page/{page}/key/{bps.key()}/"
        # bps._get caches the response without recording the URL, so the key never reaches the manifest
        d = bps._get(url, config.RAW / "bps" / "publications" / f"{domain}_{keyword.replace('%20', '_')}_{page}.json")
        if not d or d.get("data") in (None, "", []) or len(d["data"]) < 2:
            return out
        meta, items = d["data"][0], d["data"][1]
        out += items
        if page >= int(meta.get("pages", 1)):
            return out
        page += 1


def find_books() -> list[dict]:
    """The national book and every provincial book of each wave, from BPS's publication lists. The 2022 Papua
    provinces publish under the Papua (9400) and Papua Barat (9100) domains."""
    import podes_tables as pt
    domains = ["0000"] + sorted({f"{c}00" for c in pt.provinces_of(2024) + pt.provinces_of(2021)} | {"9100", "9400"})
    found, undated = {}, []
    for dom in domains:
        for kw in ("potensi%20desa", "potensi%20kelurahan"):
            for it in _publications(dom, kw):
                m = BOOK_TITLE.match(" ".join(str(it.get("title", "")).split()))
                if not m or (m["wave"] and int(m["wave"]) not in PODES_WAVES):
                    continue
                code = "ID" if m["nat"] else pt.province_code(m["prov"])
                if code is None:
                    continue
                book = {"code": code, "domain": dom, "pub_id": it["pub_id"], "title": " ".join(it["title"].split()),
                        "pdf": it.get("pdf"), "rl_date": it.get("rl_date")}
                if m["wave"]:
                    found.setdefault((int(m["wave"]), code), {"wave": int(m["wave"]), **book})
                else:
                    undated.append(book)
    # A title without a year takes the latest census year, not after its release, for which the province has no
    # dated book; the reader then confirms the year from the book's running heads (amendment A8)
    for b in sorted(undated, key=lambda b: str(b["rl_date"]), reverse=True):
        released = int(str(b["rl_date"])[:4]) if b["rl_date"] else 0
        open_waves = [w for w in PODES_WAVES if w <= released and (w, b["code"]) not in found]
        if open_waves:
            found[(max(open_waves), b["code"])] = {"wave": max(open_waves), **b, "year_from": "release date"}
    return sorted(found.values(), key=lambda b: (b["wave"], b["code"]))


def load_podes() -> None:
    """Download and read every book; write per wave the counts, the units, and the sums check R-1 compares."""
    import podes_tables as pt
    out = _out()
    books = find_books()
    gz = regions.load()
    xw = regions.crosswalk(gz).set_index("code_2021")["code_2024"]
    readers = {"books": [], "missing": []}
    for wave in PODES_WAVES:
        wb = [b for b in books if b["wave"] == wave]
        expected = pt.provinces_of(2024 if wave >= 2024 else 2021)
        readers["missing"] += [{"wave": wave, "code": c} for c in expected if c not in {b["code"] for b in wb}]
        counts, units, nat_counts, nat_units, nat_total, prov_rows = [], [], None, None, {}, {}
        for b in wb:
            dest = config.RAW / "podes" / str(wave) / f"{b['code']}_{b['pub_id']}.pdf"
            util.download(b["pdf"], dest, min_bytes=100_000)
            util.record(dest, f"{API}/view/model/publication/lang/ind/domain/{b['domain']}/id/{b['pub_id']}/key/<key>/")
            try:
                c, u, ck = pt.read_book(dest, wave, strict=False)
            except (SystemExit, pt.CheckFailed) as e:   # an unreadable book (tables printed as images, a new layout)
                readers["books"].append({**{k: b[k] for k in ("wave", "code", "pub_id", "title")}, "error": str(e)[:300]})
                continue
            errors = {k: v["error"] for k, v in ck.items() if isinstance(v, dict) and "error" in v}
            readers["books"].append({**{k: b[k] for k in ("wave", "code", "pub_id", "title")}, "errors": errors,
                                     "tables": sorted(k for k in ck if k != "units" and k not in errors)})
            if wave >= 2024:                             # BPS's 2024 coding for the 26 renumbered Papua regencies (D1)
                for df in (c, u):
                    m = df["level"] == "regency"
                    df.loc[m, "code"] = df.loc[m, "code"].map(lambda x: xw.get(x, x))
            if b["code"] == "ID":
                nat_counts, nat_units = c, u
                nat_total = {k: v.get("national_total", {}) for k, v in ck.items() if isinstance(v, dict)}
            else:
                counts.append(c[c["level"] == "regency"])
                units.append(u[u["level"] == "regency"])
                prov_rows[b["code"]] = c[c["level"] == "regency"]
        if nat_counts is None:
            raise SystemExit(f"podes {wave}: the national book could not be read")
        # province rows from the national book (amendment A5); regency rows from the provincial books
        allc = pd.concat([nat_counts[nat_counts["level"] == "province"], *counts], ignore_index=True)
        allu = pd.concat([nat_units[nat_units["level"] == "province"], *units], ignore_index=True)
        allc.to_parquet(out / f"podes_{wave}.parquet", index=False)
        allu.to_parquet(out / f"podes_units_{wave}.parquet", index=False)
        # R-1's pairs, each [province, sum, printed]: a province's regencies summed against the national book's row
        # for it; 'ID', the provinces summed against the printed national total (amendment A7 reads them by province)
        sums = []
        natp = nat_counts[nat_counts["level"] == "province"]
        for (table, item), g in natp.groupby(["table", "item"]):
            pairs = []
            for prov, rc in prov_rows.items():
                r = rc[(rc["table"] == table) & (rc["item"] == item)]
                if len(r):
                    pairs.append([prov, float(r["count"].sum()), float(g.loc[g["code"] == prov, "count"].sum())])
            tot = next((v[item] for v in nat_total.values() if item in v), None)
            if tot is not None:
                pairs.append(["ID", float(g["count"].sum()), float(tot)])
            sums.append({"wave": wave, "table": table, "item": item, "pairs": pairs})
        prev = json.loads((out / "podes_sums.json").read_text()) if (out / "podes_sums.json").exists() else {"tables": []}
        prev["tables"] = [t for t in prev["tables"] if t["wave"] != wave] + sums
        (out / "podes_sums.json").write_text(json.dumps(prev, indent=1))
        print(f"  [podes] {wave}: {len(wb)} books, {allc['code'].nunique()} codes, {len(sums)} table columns summed")
    (out / "podes_readers.json").write_text(json.dumps(readers, indent=1, default=str))


STEPS = {"regions": load_regions, "bps": load_bps, "bpk": load_bpk, "pmk": load_pmk, "podes": load_podes}

# The default run leaves out the fiscal-capacity maps: amendment A1 drops C4 from both waves (and JDIH BPK answers
# the research VM with HTTP 403). `ingest_official.py pmk` still loads them on request.
DEFAULT = ("regions", "bps", "bpk", "podes")

if __name__ == "__main__":
    for step in (sys.argv[1:] or list(DEFAULT)):
        STEPS[step]()
