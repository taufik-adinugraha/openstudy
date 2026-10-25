"""G-R2 support: the mid-year population BPS uses for regency GRDP per person, 2015 and 2025, every regency.

GRDP per person is GRDP divided by the mid-year population. BPS's national WebAPI has no regency population for
2015 (var 2790 starts in 2020), and only some provincial offices publish one. BPS's yearly national publication
"Produk Domestik Regional Bruto Kabupaten/Kota di Indonesia" prints, for every regency, GRDP at current prices
(billion Rp) and GRDP per person at current prices (thousand Rp). Their ratio is the population BPS divided by:
- 2015-2019 from the 2015-2019 edition (published 2020-10-05);
- 2021-2025 from the 2021-2025 edition (published 2026-06-10; 2025 very preliminary);
- 2020 from BPS's SP2020-based table (WebAPI var 2790), for the yearly chart only.
Tables are read from the PDF text layer after dropping the watermark (large glyphs) and padding spaces. Rows are
"NN. Kab./Kota Name v1..v5"; the regency code is the province code + NN, matched by name where the coding changed
(the Papua regencies moved to the 2022 provinces).
Check: the 2025 population is compared with BPS's SP2020 projection for 2025 (WebAPI var 2790, TOTAL).

Writes data/revamp/who/regency_population.csv.
"""

from __future__ import annotations

import difflib
import logging
import re
import sys
import warnings
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import pandas as pd
import pdfplumber
import requests

import revamp_who_common as C

logging.disable(logging.CRITICAL)
warnings.filterwarnings("ignore")

EDITIONS = {
    "2015-2019": {"pub_id": "379d44be220c36557802b8f3", "file": "pdrb_kabkota_2015_2019.pdf", "years": range(2015, 2020)},
    "2021-2025": {"pub_id": "234d5061d35a199c70e77766", "file": "pdrb_kabkota_2021_2025.pdf", "years": range(2021, 2026)},
}
ROW = re.compile(r"^(\d{2})\.\s*((?:Kab\.|Kota)\s*.+?)\s+((?:(?:[\d.,]+|[–-])\s+){4}(?:[\d.,]+|[–-]))\s*$")
T_GRDP = re.compile(r"PDRB Provinsi (.+?) Atas Dasar Harga Berlaku(?: Menurut)?", re.I)
T_PC = re.compile(r"PDRB Per Kapita Atas Dasar Harga Berlaku di Provinsi (.+?)(?:,|\s+Menurut|$)", re.I)


RENAMED = {"bireun": "bireuen", "padangsidempuan": "padangsidimpuan", "pasangkayu": "mamujuutara",
           "keptanimbar": "malukutenggarabarat"}


def norm(s: str) -> str:
    s = re.sub(r"^\s*(?:kab\.\s*|kabupaten\s+|kota\s+)", "", s.lower()).replace("kepulauan", "kep")
    s = re.sub(r"[^a-z]", "", s.replace(".", ""))
    return RENAMED.get(s, s)


def key(s: str) -> tuple[str, str]:
    """(kind, name) so that Kab. Sorong and Kota Sorong stay apart; BPS labels carry 'Kota' only for cities."""
    return ("kota" if re.match(r"^kota\s", s.strip().lower()) else "kab", norm(s))


def pdf_path(ed: str) -> Path:
    e = EDITIONS[ed]
    dest = C.RAW / "bps_pdf" / e["file"]
    if not dest.exists():
        d = (C.bps_view("publication", e["pub_id"]) or {}).get("data") or {}
        r = requests.get(d["pdf"], headers=C.UA, timeout=300)
        r.raise_for_status()
        dest.write_bytes(r.content)
    return dest


def num(s: str) -> float:
    return float(s.replace(".", "").replace(",", "."))


def parse(ed: str) -> dict:
    """{(kind, province name): {row code: (name, [five values, None where the cell is a dash])}}"""
    out, cur = {}, None
    with pdfplumber.open(pdf_path(ed)) as pdf:
        for page in pdf.pages:
            raw = page.extract_text() or ""
            flat = re.sub(r"\s+", " ", raw)
            m_pc, m_g = T_PC.search(flat), T_GRDP.search(flat)
            if m_pc and "Per Kapita" in flat[:600]:
                cur = ("pc", m_pc.group(1).strip())
            elif m_g and re.search(r"Atas Dasar Harga Berlaku\s*,?\s*Menurut Kabupaten/Kota", flat[:700]) \
                    and "Per Kapita" not in flat[:700] \
                    and "Distribusi" not in flat[:300]:
                cur = ("grdp", m_g.group(1).strip())
            elif re.search(r"Tabel/Table \d+", flat[:200]):
                cur = None                            # any other table
            if cur is None:
                continue
            q = page.filter(lambda o: o.get("object_type") != "char" or (o["size"] < 15 and o["text"] != " "))
            for line in (q.extract_text(x_tolerance=1.5) or "").splitlines():
                m = ROW.match(line.strip())
                if m:
                    vals = [num(v) if re.match(r"^[\d.,]+$", v) else None for v in m.group(3).split()]
                    out.setdefault(cur, {})[m.group(1)] = (m.group(2), vals)
    return out


def main() -> None:
    g, _ = C.bps_table(2194, (2015, 2015))
    regs = {int(r["item"]): str(r["item_label"]).strip() for r in g}
    p286, _ = C.bps_table(286, (2025, 2025))
    provs = {norm(str(r["item_label"])): int(r["item"]) // 100 for r in p286 if int(r["item"]) != 9999}
    provs.update({norm("Kepulauan Bangka Belitung"): 19, norm("Kepulauan Riau"): 21, norm("DI Yogyakarta"): 34,
                  norm("D.I. Yogyakarta"): 34, norm("DKI Jakarta"): 31})
    byname = {}
    for c, n in regs.items():
        byname.setdefault(key(n), []).append(c)
    rows = []
    for ed, e in EDITIONS.items():
        t = parse(ed)
        pcs = {p: v for (k, p), v in t.items() if k == "pc"}
        grd = {p: v for (k, p), v in t.items() if k == "grdp"}
        for p, items in pcs.items():
            pc = provs.get(norm(p))
            if pc is None or p not in grd:
                print(f"  {ed}: no match for province table '{p}' (code {pc}, grdp table {p in grd})")
                continue
            for nn, (name, v_pc) in items.items():
                if nn not in grd[p]:
                    continue
                code = pc * 100 + int(nn)
                plain = lambda x: re.sub(r"[^a-z]", "", re.sub(r"^\s*(?:kab\.\s*|kabupaten\s+)", "", x.lower()))
                same = code in regs and max(difflib.SequenceMatcher(None, norm(regs[code]), norm(name)).ratio(),
                                            difflib.SequenceMatcher(None, plain(regs[code]), plain(name)).ratio()) >= 0.85
                if not same:
                    cands = [c for c in byname.get(key(name), []) if c // 100 // 10 == pc // 10]
                    code = cands[0] if len(cands) == 1 else None
                if code is None:
                    print(f"  {ed}: unmatched regency '{name}' in {p}")
                    continue
                for i, year in enumerate(e["years"]):
                    v_g, v_p = grd[p][nn][1][i], v_pc[i]
                    if v_g and v_p:
                        rows.append({"code": code, "name": regs[code], "year": year, "source": f"PDRB Kab/Kota {ed}",
                                     "grdp_current_bn": v_g, "grdp_pc_current_thousand": v_p,
                                     "population": v_g * 1e9 / (v_p * 1e3)})
    r2790, _ = C.bps_table(2790, (2020, 2025))
    for r in r2790:                                    # 2020: no edition here; BPS's SP2020-based figure
        if r["cat_label"] == "TOTAL" and str(r["year"]) == "2020" and int(r["item"]) in regs:
            rows.append({"code": int(r["item"]), "name": regs[int(r["item"])], "year": 2020,
                         "source": "WebAPI var 2790 (SP2020)", "grdp_current_bn": None, "grdp_pc_current_thousand": None,
                         "population": r["value"]})
    df = pd.DataFrame(rows).drop_duplicates(["code", "year"])
    proj = {int(r["item"]): r["value"] for r in r2790 if r["cat_label"] == "TOTAL" and str(r["year"]) == "2025"}
    df["vs_sp2020_projection"] = [round(r.population / proj[r.code] - 1, 4) if r.year == 2025 and r.code in proj else None
                                  for r in df.itertuples()]
    df.sort_values(["code", "year"]).to_csv(C.WHO / "regency_population.csv", index=False)
    for y in (2015, 2025):
        print(y, "regencies:", int((df.year == y).sum()), "of", len(regs))
    d = df[df.year == 2025].vs_sp2020_projection.dropna()
    print("2025 vs SP2020 projection: median %.4f, max abs %.4f, n %d" % (d.median(), d.abs().max(), len(d)))


if __name__ == "__main__":
    main()
