"""BPS's records as the checks read them (spec "Records").

- 2023 onward: the WebAPI's monthly 8-digit records (tr_bps_api.py); a year is the sum of its months and counts only
  when all twelve months are present (the current year is partial and only TR-2c and TR-7a read its months).
- before 2023: BPS's annual books (tr_bps_books.py), from the latest book that holds the year and whose table was read
  and verified: a chapter's code rows are used only where they add up to the same book's figure for that chapter (HS2
  table); an HS2 table only where its chapters add up to its total or are each reproduced by their code rows; a
  country table only where its countries add up to its total (or to the verified HS2 total). Otherwise the next book
  back that holds the year. Exports: the table by HS code (6 or 8 digits); imports: the HS-line totals of the table by
  commodity and country of origin.
- codes are prefixes of the record's code string (every 8-digit line under a listed code belongs to it).
- partners: names (WebAPI) or ISO2 codes (books) to ISO3 through data/revamp/inputs/bps_partners/partner_iso3.csv.

All functions take and return plain pandas objects; nothing here prints a value.
"""
from __future__ import annotations

import csv
import re
import sys
from functools import lru_cache
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import tr_common as tc  # noqa: E402

API_FROM = 2023


@lru_cache(maxsize=None)
def api_codes():
    import pandas as pd
    p = tc.INPUTS / "bps_api_codes" / "records.csv.gz"
    d = pd.read_csv(p, dtype={"code": str, "partner": str, "port": str})
    d["value_usd"] = pd.to_numeric(d["value_usd"], errors="coerce").fillna(0.0)
    d["netweight_kg"] = pd.to_numeric(d["netweight_kg"], errors="coerce").fillna(0.0)
    return d


@lru_cache(maxsize=None)
def api_chapters():
    import pandas as pd
    p = tc.INPUTS / "bps_api_chapters" / "records.csv.gz"
    d = pd.read_csv(p, dtype={"code": str, "partner": str, "port": str})
    d["code"] = d["code"].str.zfill(2)
    d["value_usd"] = pd.to_numeric(d["value_usd"], errors="coerce").fillna(0.0)
    d["netweight_kg"] = pd.to_numeric(d["netweight_kg"], errors="coerce").fillna(0.0)
    return d


@lru_cache(maxsize=None)
def book(kind: str):
    """kind in x_hs, x_hs2, x_country, m_hs, m_hs2, m_country."""
    import pandas as pd
    d = pd.read_csv(tc.INPUTS / "bps_books" / f"{kind}.csv", dtype={"code": str, "label": str})
    for c in ("netweight_kg", "value_usd"):
        d[c] = pd.to_numeric(d[c], errors="coerce")
    d["book_key"] = d["book"].str.rsplit("_", n=2).str[0]
    d.attrs["kind"] = kind
    return d


def months_complete(flow: str) -> dict[int, list[int]]:
    d = api_codes()
    g = d[d.flow == flow].groupby("year")["month"].apply(lambda s: sorted(set(int(m) for m in s if m)))
    return g.to_dict()


def api_year_complete(flow: str, year: int) -> bool:
    return months_complete(flow).get(year, []) == list(range(1, 13))


KINDS = {"X": ("x_hs", "x_hs2", "x_country"), "M": ("m_hs", "m_hs2", "m_country")}
CHOICES: dict[str, str] = {}             # what was read from which book (tr_run.py writes it beside the records)


def _one_level(sub):
    """Where a book's code table mixes code lengths (a 6-digit and an 8-digit table), keep only the longest level, so
    that a prefix never counts a line twice."""
    codes = sub.code.str.fullmatch(r"\d{6,10}")
    if codes.any():
        lens = sub[codes].code.str.len()
        if lens.nunique() > 1:
            sub = sub[~codes | (sub.code.str.len() == lens.max())]
    return sub


@lru_cache(maxsize=None)
def verification(flow: str) -> dict:
    """{'code': {(book_key, year, hs2)}, 'hs2': {(book_key, year)}, 'country': {(book_key, year)}} of verified parts."""
    kc, kh, kn = KINDS[flow]
    try:
        c, h = book(kc), book(kh)
    except FileNotFoundError:
        return {"code": set(), "hs2": set(), "country": set()}
    code_ok, hs2_ok, country_ok = set(), set(), set()
    hs2 = {(r.book_key, int(r.year), r.code): r.value_usd for r in h.itertuples() if r.value_usd == r.value_usd}
    for (bk, y), g in c.groupby(["book_key", "year"]):
        g = _one_level(g[g.code.str.fullmatch(r"\d{6,10}")])
        sums = g.groupby(g.code.str[:2]).value_usd.sum()
        for ch, v in sums.items():
            ref = hs2.get((bk, int(y), ch))
            if ref is not None and abs(v - ref) <= max(1.0, 1e-3 * abs(ref)):
                code_ok.add((bk, int(y), ch))
    for (bk, y), g in h.groupby(["book_key", "year"]):
        chs = g[g.code != "TOTAL"]
        tot = g[g.code == "TOTAL"].value_usd
        ok_total = len(tot) and abs(chs.value_usd.sum() - float(tot.iloc[0])) <= max(1.0, 1e-4 * float(tot.iloc[0]))
        ok_codes = len(chs) > 50 and all((bk, int(y), ch) in code_ok for ch in chs.code)
        if ok_total or ok_codes:
            hs2_ok.add((bk, int(y)))
    try:
        n = book(kn)
        for (bk, y), g in n.groupby(["book_key", "year"]):
            rows = g[g.code != "TOTAL"].value_usd.sum()
            tot = g[g.code == "TOTAL"].value_usd
            ref = float(tot.iloc[0]) if len(tot) else None
            if ref is None and (bk, int(y)) in hs2_ok:
                hh = h[(h.book_key == bk) & (h.year == y) & (h.code != "TOTAL")]
                ref = float(hh.value_usd.sum())
            if ref and abs(rows - ref) <= 1e-3 * ref:
                country_ok.add((bk, int(y)))
    except FileNotFoundError:
        pass
    return {"code": code_ok, "hs2": hs2_ok, "country": country_ok}


def _book_year(bk: str) -> int:
    return int(bk[1:5])


def _pick_book_rows(d, year: int, chapter: str | None = None, kind: str | None = None):
    """Rows of the latest book that holds `year` and whose part (the chapter's code rows, the HS2 table or the country
    table) was verified; empty when no book qualifies."""
    kind = kind or d.attrs.get("kind")
    flow = "X" if kind.startswith("x") else "M"
    v = verification(flow)
    sub = d[d.year == year]
    books = sorted({bk for bk in sub.book_key}, key=_book_year, reverse=True)
    for bk in books:
        if kind.endswith("_hs") and chapter is not None:
            ok = (bk, year, chapter) in v["code"]
        elif kind.endswith("_hs2"):
            ok = (bk, year) in v["hs2"]
        elif kind.endswith("_country"):
            ok = (bk, year) in v["country"]
        else:
            ok = True
        if ok:
            CHOICES[f"{kind} {year}{' ' + chapter if chapter else ''}"] = bk
            out = sub[sub.book_key == bk]
            return _one_level(out) if kind.endswith("_hs") else out
    CHOICES[f"{kind} {year}{' ' + chapter if chapter else ''}"] = "none verified"
    return sub.iloc[0:0]


def annual(flow: str, prefixes, years, measure: str = "value_usd") -> dict[int, float | None]:
    """Yearly totals of every line under the prefixes; None where the year cannot be had."""
    pre = tuple(prefixes)
    out = {}
    for y in years:
        if y >= API_FROM:
            if not api_year_complete(flow, y):
                out[y] = None
                continue
            d = api_codes()
            s = d[(d.flow == flow) & (d.year == y) & d.code.str.startswith(pre)]
            out[y] = float(s[measure].sum())
            continue
        kind = "x_hs" if flow == "X" else "m_hs"
        d = book(kind)
        total, have = 0.0, True
        for chap in sorted({p[:2] for p in pre}):
            rows = _pick_book_rows(d, y, chapter=chap, kind=kind)
            if rows.empty:
                have = False
                break
            sel = rows[rows.code.str.startswith(tuple(p for p in pre if p[:2] == chap))]
            total += float(sel[measure].fillna(0.0).sum())
        out[y] = total if have else None
    return out


def monthly(flow: str, prefixes, codes_exact: tuple = ()):
    """Monthly totals (year, month) -> (value_usd, netweight_kg) from the WebAPI records."""
    d = api_codes()
    s = d[(d.flow == flow) & (d.month > 0)]
    s = s[s.code.str.startswith(tuple(prefixes))] if prefixes else s[s.code.isin(codes_exact)]
    return s.groupby(["year", "month"])[["value_usd", "netweight_kg"]].sum()


# ── partners ────────────────────────────────────────────────────────────────────────────────────────────────
def _norm(s: str) -> str:
    return re.sub(r"\s+", " ", re.sub(r"[^A-Z0-9 ]", " ", str(s).upper())).strip()


@lru_cache(maxsize=None)
def partner_table() -> dict[str, str]:
    m = {}
    for r in csv.DictReader(open(tc.INPUTS / "bps_partners" / "partner_iso3.csv")):
        m[r["key"]] = r["iso3"]
    return m


def iso3_of_label(label: str) -> str | None:
    return partner_table().get(_norm(label)) or None


def iso3_of_iso2(code: str) -> str | None:
    return partner_table().get(f"ISO2:{code}") or None


def exports_by_partner(years) -> tuple[dict, list]:
    """{year: {iso3: value_usd}} from the WebAPI chapters (2023+) or the books' country table; unmatched labels."""
    out, unmatched = {}, set()
    for y in years:
        acc = {}
        if y >= API_FROM:
            d = api_chapters()
            s = d[(d.flow == "X") & (d.year == y)].groupby("partner")["value_usd"].sum()
            for lab, v in s.items():
                i3 = iso3_of_label(lab)
                if not i3:
                    unmatched.add(lab)
                    i3 = f"BPS:{lab}"
                acc[i3] = acc.get(i3, 0.0) + float(v)
        else:
            rows = _pick_book_rows(book("x_country"), y, kind="x_country")
            for _, r in rows.iterrows():
                if r.code == "TOTAL":
                    continue
                i3 = iso3_of_iso2(r.code)
                if not i3:
                    unmatched.add(r.code)
                    i3 = f"BPS:{r.code}"
                acc[i3] = acc.get(i3, 0.0) + float(r.value_usd or 0.0)
        out[y] = acc
    return out, sorted(unmatched, key=str)   # a book row can lack a code (NaN): listed, its value kept in the total


def by_chapter(flow: str, years) -> dict[int, dict[str, float]]:
    """{year: {hs2: value_usd}}: WebAPI chapters (2023+) or the books' HS2 tables (exports: by 2-digit HS; imports:
    by HS section and chapter)."""
    out = {}
    for y in years:
        if y >= API_FROM:
            d = api_chapters()
            s = d[(d.flow == flow) & (d.year == y)].groupby("code")["value_usd"].sum()
            out[y] = {str(k).zfill(2): float(v) for k, v in s.items()}
        else:
            k = "x_hs2" if flow == "X" else "m_hs2"
            rows = _pick_book_rows(book(k), y, kind=k)
            out[y] = {r.code: float(r.value_usd or 0.0) for _, r in rows.iterrows() if r.code != "TOTAL"}
    return out


def book_total(flow: str, year: int) -> float | None:
    k = "x_hs2" if flow == "X" else "m_hs2"
    rows = _pick_book_rows(book(k), year, kind=k)
    t = rows[rows.code == "TOTAL"]
    return float(t.value_usd.iloc[0]) if len(t) else None
