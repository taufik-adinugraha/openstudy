"""Trackers: CELIOS's published Energy Transition Readiness Index (ETRI) scores, for check R-2 and comparison D-1.

Definition D9: regency ETRI for 2021 from the 2024 edition's appendix (a); for 2024 from the 2026 edition's
Indonesian text appendix (its English edition prints that table as an image); province scores from each
edition's Table 1, with the pillar scores from its pillar tables (2024 edition: Tables 2-4; 2026 Indonesian
edition: Tables 4, 6 and 8). Regencies are matched to BPS codes by province and normalised name (as D3),
2021 rows in the 2021 wave's codes, 2024 rows in the 2024 wave's. Rows CELIOS prints without an ETRI are
kept with an empty etri (R-2 leaves them out).

CELIOS's scores are used for a check; they are cited, not republished as a table.

    uv run python pipeline/ingest_trackers.py [celios]

Output, data/trackers/celios_etri.parquet: level, code, name (as printed), province_code, year (2021|2024),
etri, cei, er, gc.
"""

from __future__ import annotations

import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

import numpy as np
import pandas as pd

import config
import regions
import util

CHECKS = {   # values the plan and the research note cite, which the tables must reproduce
    ("province", 2021, "31"): 84.24, ("province", 2024, "31"): 92.3, ("province", 2021, "94"): 3.48,
}
BANDS = ((80, "Very High", "Sangat Tinggi"), (60, "High", "Tinggi"), (40, "Medium", "Sedang"),
         (20, "Low", "Rendah"), (0, "Very Low", "Sangat Rendah"))
CATEGORY = r"(Very High|High|Medium|Very Low|Low|Sangat Tinggi|Tinggi|Sedang|Sangat Rendah|Rendah)"
_ROW = re.compile(r"(?:^|\s{2,})(\d{1,2})\s{2,}(\S.*?)\s{2,}(\d{1,3}(?:[.,]\d+)?)\s+" + CATEGORY + r"\s*$")

# Province tables, located by their titles (pillar order: etri, cei, er, gc)
TABLES = {
    2021: {"etri": "Overall Results of the Energy Transition Readiness Index in Each Province",
           "cei": "Results of Clean Energy Initiative Measurement in Each Province",
           "er": "Result of Economic Resilience Measurement in Each Province",
           "gc": "Result of Government Capacity Measurement in Each Province"},
    2024: {"etri": "Indeks Kesiapan Transisi Energi di Setiap Provinsi",
           "cei": "Indeks Inisiasi Energi Bersih di Setiap Provinsi Tahun 2024",
           "er": "Indeks Ketahanan Ekonomi di Setiap Provinsi Tahun 2024",
           "gc": "Indeks Kapasitas Pemerintah di Setiap Provinsi Tahun 2024"},
}
APPENDIX = {
    2021: {"title": "Energy Transition Readiness Index for Each City and Regency",
           "header": ("Rank", "Cities/Regency", "Provinces", "ETRI", "CEI", "ER", "GC")},
    2024: {"title": "Indeks Kesiapan Transisi Energi Setiap Kota/Kabupaten",
           "header": ("KABUPATEN", "PROVINSI", "CEI", "ER", "GC", "ETRI")},
}
N_PROVINCES = {2021: 34, 2024: 38}
N_REGENCIES = 514


class CheckFailed(SystemExit):
    """A table disagrees with itself or with a value the plan cites."""


def _require(ok: bool, message: str) -> None:
    if not ok:
        raise CheckFailed(message)


def _pdf_pages(path: Path) -> list[str]:
    exe = shutil.which("pdftotext") or "/opt/homebrew/bin/pdftotext"
    out = subprocess.run([exe, "-layout", "-enc", "UTF-8", str(path), "-"], capture_output=True, check=True)
    return out.stdout.decode("utf-8", "replace").split("\f")


def _num(tok: str) -> float:
    """'84,24' (2024 edition) or '92.3' (2026 edition); '*' or nothing is missing."""
    if tok in ("*", "", None):
        return np.nan
    return float(tok.replace(",", "."))


def _band(score: float) -> tuple[str, str]:
    for lo, en, idn in BANDS:
        if score >= lo:
            return en, idn
    raise ValueError(score)


def _province_table(pages: list[str], title: str, n: int, where: str) -> list[tuple[int, str, float]]:
    """(rank, province as printed, score) from a ranked province table, checked against its own bands."""
    hits = [i for i, p in enumerate(pages) if title in " ".join(p.split())
            and sum(bool(_ROW.search(ln)) for ln in p.split("\n")) >= n // 2]
    _require(len(hits) == 1, f"{where}: table {title!r} found on {len(hits)} pages")
    rows = []
    for ln in pages[hits[0]].split("\n"):
        m = _ROW.search(ln)
        if m:
            rank, name, score, cat = int(m.group(1)), " ".join(m.group(2).split()), _num(m.group(3)), m.group(4)
            _require(cat in _band(score), f"{where}: {name} {score} is printed {cat!r}, its band is {_band(score)}")
            rows.append((rank, name, score))
    _require([r[0] for r in rows] == list(range(1, n + 1)), f"{where}: ranks {[r[0] for r in rows]}, expected 1..{n}")
    _require(all(a[2] >= b[2] for a, b in zip(rows, rows[1:])), f"{where}: scores not in rank order")
    return rows


def _appendix(pages: list[str], spec: dict, where: str) -> list[dict]:
    """Every regency row of a score appendix; numbers are placed under their column headings."""
    head = spec["header"]
    first = next((i for i, p in enumerate(pages) if spec["title"] in " ".join(p.split())
                  and any(re.search(r"\b" + re.escape(head[-1]) + r"\b", ln) for ln in p.split("\n"))), None)
    _require(first is not None, f"{where}: appendix {spec['title']!r} not found")
    rows, cols = [], None
    for page in pages[first:]:
        lines = page.split("\n")
        hl = next((ln for ln in lines if all(h in ln for h in head)), None)
        if hl is None:
            if rows:
                break                                    # past the appendix
            continue
        cols = {h: hl.index(h) + len(h) / 2 for h in head}
        numeric = [h for h in head if h in ("ETRI", "CEI", "ER", "GC")]
        for ln in lines:
            if ln is hl or not ln.strip():
                continue
            toks = [(m.start(), m.end(), m.group()) for m in re.finditer(r"\S+", ln)]
            vals, cut = {}, len(ln)
            for x0, x1, t in reversed(toks):
                if not re.fullmatch(r"\d{1,3}[.,]\d{1,2}|\*", t):
                    break
                h = min(numeric, key=lambda k: abs(cols[k] - (x0 + x1) / 2))
                _require(h not in vals, f"{where}: two numbers under {h}: {ln.strip()!r}")
                vals[h] = _num(t)
                cut = x0
            text = [c.strip() for c in re.split(r"\s{2,}", ln[:cut].strip()) if c.strip()]
            if not vals:
                continue                                  # titles, notes, page numbers
            if head[0] == "Rank":
                _require(len(text) == 3 and text[0].isdigit(), f"{where}: row not read: {ln.strip()!r}")
                rank, name, prov = int(text[0]), text[1], text[2]
            else:
                _require(len(text) == 2, f"{where}: row not read: {ln.strip()!r}")
                rank, (name, prov) = None, text
            rows.append({"rank": rank, "name": name, "province": prov,
                         **{k.lower(): vals.get(k, np.nan) for k in numeric}})
    return rows


def load_celios() -> None:
    pdfs = {2021: util.download(config.CELIOS["etri_2024"], config.RAW / "celios" / "etri_2024_en.pdf",
                                min_bytes=1_000_000),
            2024: util.download(config.CELIOS["etri_2026_id"], config.RAW / "celios" / "etri_2026_id.pdf",
                                min_bytes=1_000_000)}
    gz = regions.Gazetteer()
    out, rec = [], {}
    for year, pdf in pdfs.items():
        pages = _pdf_pages(pdf)
        where = f"CELIOS {year}"
        # provinces: Table 1 and the three pillar tables
        prov = {}
        for pillar, title in TABLES[year].items():
            for _rank, name, score in _province_table(pages, title, N_PROVINCES[year], f"{where} {pillar}"):
                code = gz.province(name)
                _require(code is not None, f"{where}: province {name!r} not recognised")
                prov.setdefault(code, {"name": name})[pillar] = score
        _require(len(prov) == N_PROVINCES[year] and all(len(v) == 5 for v in prov.values()),
                 f"{where}: the four province tables do not list the same {N_PROVINCES[year]} provinces")
        wave_provs = set(gz.df.loc[(gz.df.wave == year) & (gz.df.level == "province"), "code"])
        _require(set(prov) == wave_provs, f"{where}: provinces differ from the {year} list: {set(prov) ^ wave_provs}")
        for code, v in prov.items():
            out.append({"level": "province", "code": code, "name": v["name"], "province_code": code, "year": year,
                        **{k: v[k] for k in ("etri", "cei", "er", "gc")}})
        # regencies: the appendix
        app = _appendix(pages, APPENDIX[year], where)
        _require(len(app) == N_REGENCIES, f"{where}: {len(app)} regency rows, expected {N_REGENCIES}")
        if year == 2021:
            _require([r["rank"] for r in app] == list(range(1, N_REGENCIES + 1)), f"{where}: appendix ranks not 1..514")
        # the appendix is printed in ETRI order; a pair out of order is CELIOS's (listed), many would be a misread
        scored = [r for r in app if not np.isnan(r["etri"])]
        inverted = [f"{a['name']} {a['etri']} before {b['name']} {b['etri']}" for a, b in zip(scored, scored[1:])
                    if a["etri"] < b["etri"]]
        _require(len(inverted) <= 3, f"{where}: appendix far from ETRI order ({len(inverted)} pairs): {inverted[:5]}")
        unmatched = []
        for r in app:
            pc = gz.province(r["province"])
            code = gz.regency(r["name"], pc, wave=year) if pc else None
            if code is None:
                unmatched.append(f"{r['province']} | {r['name']}")
            out.append({"level": "regency", "code": code, "name": r["name"],
                        "province_code": gz.province_of(code, year) if code else pc, "year": year,
                        **{k: r[k] for k in ("etri", "cei", "er", "gc")}})
        _require(not unmatched, f"{where}: regencies not matched to BPS codes: {unmatched}")
        codes = [o["code"] for o in out if o["year"] == year and o["level"] == "regency"]
        dup = sorted({c for c in codes if codes.count(c) > 1})
        _require(not dup, f"{where}: two rows matched to one code: "
                          f"{[(o['code'], o['name']) for o in out if o['code'] in dup and o['year'] == year]}")
        rec[year] = {"source": str(config.CELIOS["etri_2024" if year == 2021 else "etri_2026_id"]),
                     "provinces": len(prov), "regencies": len(app),
                     "regencies_without_etri": [f"{r['name']} ({r['province']})" for r in app if np.isnan(r["etri"])],
                     "printed_out_of_etri_order": inverted}
    df = pd.DataFrame(out)[["level", "code", "name", "province_code", "year", "etri", "cei", "er", "gc"]]
    for (level, year, code), want in CHECKS.items():
        got = df.loc[(df.level == level) & (df.year == year) & (df.code == code), "etri"]
        _require(len(got) == 1 and abs(float(got.iloc[0]) - want) < 1e-9, f"CELIOS: {level} {code} {year} is "
                                                                          f"{got.tolist()}, the plan cites {want}")
    o = config.DATA / "trackers"
    o.mkdir(parents=True, exist_ok=True)
    df.to_parquet(o / "celios_etri.parquet", index=False)
    rec["spot_values"] = {f"{lv} {c} {y}": v for (lv, y, c), v in CHECKS.items()}
    (o / "celios_checks.json").write_text(json.dumps(rec, indent=1, default=str))
    for y in pdfs:
        print(f"  [celios] {y}: {rec[y]['provinces']} provinces (ETRI and three pillars, bands and rank order "
              f"checked), {rec[y]['regencies']} regencies all matched to BPS codes; without an ETRI: "
              f"{len(rec[y]['regencies_without_etri'])} ({', '.join(rec[y]['regencies_without_etri'])})")
    print(f"  [celios] spot values agree: {rec['spot_values']}")


STEPS = {"celios": load_celios}

if __name__ == "__main__":
    for step in (sys.argv[1:] or list(STEPS)):
        STEPS[step]()
