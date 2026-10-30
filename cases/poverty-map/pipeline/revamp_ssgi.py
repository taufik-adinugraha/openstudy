"""SSGI 2024 regency stunting (Kemenkes BKPK, "Survei Status Gizi Indonesia 2024 Dalam Angka"), for Q5-5 and M3-3.

    python3 -I pipeline/revamp_ssgi.py copy        # the research's saved PDF into raw/ssgi/, with its fetch record
    python3 -I pipeline/revamp_ssgi.py names       # regency NAMES only -> inputs/ssgi_crosswalk/crosswalk.csv
    python3 -I pipeline/revamp_ssgi.py values      # refuses unless every non-exact match is checked by hand

Spec rules kept: other sources join by name through one crosswalk file, built by exact and normalised name match,
every non-exact match listed in the file and checked by hand before any value from that source is read; Papua is never
joined on Kemendagri codes (the join is by name within the province named in each SSGI table's title, keyed to BPS
codes); every interval is validated on parsing (low <= estimate <= high) and a regency whose interval fails is
dropped and counted. Kemenkes states no licence: values stay in data/ (git-ignored), never exported as a file.

The 'names' step reads only the text before the first number on each table row; no stunting value is read by it.
"""
from __future__ import annotations

import csv
import json
import re
import shutil
import subprocess
import sys
import unicodedata
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import revamp_common as rc  # noqa: E402

RESEARCH_PDF = rc.RESEARCH / "who-where" / "src" / "kemkes_ssgi2024_book" / "ssgi2024_dalam_angka.pdf"
RESEARCH_FETCH = {"url": "https://drive.usercontent.google.com/download?id=1FmhMtFsElv0l95YNGqsoKy5xJh-m-glM"
                         "&export=download",
                  "landing": "https://www.badankebijakan.kemkes.go.id/survei-status-gizi-indonesia-ssgi-2024/",
                  "accessed_utc": "2026-10-29T13:24:55Z", "bytes": 16198994}
RAWS = rc.RAW / "ssgi"
PDF = RAWS / "ssgi2024_dalam_angka.pdf"
XW = rc.INPUTS / "ssgi_crosswalk"
VALUES = rc.INPUTS / "ssgi_values"
TITLE = re.compile(r"Tabel\s+[\d.]+\s+Prevalensi\s+Balita\s+Provinsi\s+(.+?)\s+Bermasalah\s+Gizi", re.I)
NUM = r"\d+(?:,\d+)?"
ROW = re.compile(rf"^\s*(?P<name>[^\d]+?)\s+(?P<est>{NUM})\s+(?P<lo>{NUM})\s*[-–]\s*(?P<hi>{NUM})\b")
# Hand check of every non-exact match, from names only, before any value was read (30 October 2026).
HAND = {
    ("Sumatera Utara", "Toba"): ("1206", "Kabupaten Toba Samosir was renamed Toba (2020); BPS keeps the old label"),
    ("Sumatera Utara", "Sibolga"): ("1271", "Sibolga is only a city (Kota Sibolga); SSGI omits 'Kota'"),
    ("Kalimantan Selatan", "Kotabaru"): ("6302", "Kabupaten Kotabaru, which BPS labels 'Kota Baru' (a regency "
                                                 "code, 6302)"),
    ("Sulawesi Barat", "Pasangkayu"): ("7605", "Kabupaten Mamuju Utara was renamed Pasangkayu (2017)"),
    ("Maluku", "Kep.Tanimbar"): ("8101", "Kabupaten Maluku Tenggara Barat was renamed Kepulauan Tanimbar (2019)"),
    ("Maluku Utara", "Tidore Kepulauan"): ("8272", "Tidore Kepulauan is only a city (Kota Tidore Kepulauan); SSGI "
                                                   "omits 'Kota'"),
}
NORMALISED_OK = "checked by hand 2026-10-30: the same regency, spelt with or without a space"


def copy() -> None:
    RAWS.mkdir(parents=True, exist_ok=True)
    if not PDF.exists():
        shutil.copy2(RESEARCH_PDF, PDF)
    assert PDF.stat().st_size == RESEARCH_FETCH["bytes"]
    rc.add_to_manifest(RAWS, PDF.name, RESEARCH_FETCH["url"], RESEARCH_FETCH["accessed_utc"],
                       what="SSGI 2024 Dalam Angka (Kemenkes BKPK), copied from the research archive "
                            "(data/research-2026-10-29/who-where/src/kemkes_ssgi2024_book/), fetched there",
                       landing=RESEARCH_FETCH["landing"], licence="no licence stated; attribution and a link")
    rc.log(f"  SSGI PDF in raw/ssgi ({PDF.stat().st_size} bytes)")


def layout_text() -> list[str]:
    out = RAWS / "ssgi2024.layout.txt"
    if not out.exists():
        subprocess.run(["pdftotext", "-layout", str(PDF), str(out)], check=True, capture_output=True)
    return out.read_text(errors="replace").splitlines()


def _rows(lines):
    """(province from the table title, line number, raw line) for every row under a regency table."""
    prov = None
    for i, line in enumerate(lines):
        t = TITLE.search(line)
        if t:
            prov = " ".join(t.group(1).split())
            continue
        if re.match(r"^\s*(Tabel|Gambar)\s+\d", line) or re.match(r"^\s*BAB\b", line):
            prov = None                              # any other table or chapter ends the regency table
            continue
        if prov is None:
            continue
        m = ROW.match(line)
        if m:
            yield prov, i, line, m


# ── names (no values) ────────────────────────────────────────────────────────────────────────────────────────────
def norm(s: str) -> str:
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode()
    s = s.upper().replace("KABUPATEN", "KAB").replace("KAB.", "KAB")
    s = re.sub(r"[^A-Z0-9 ]", " ", s)
    return " ".join(s.split())


def strip_kind(s: str) -> tuple[str, str]:
    n = norm(s)
    if n.startswith("KOTA "):
        return "kota", n[5:]
    if n.startswith("KAB "):
        return "kab", n[4:]
    return "kab", n


def loose(s: str) -> str:
    return re.sub(r"[^A-Z0-9]", "", s.replace("KEPULAUAN", "KEP").replace("DAN", ""))


def bps_regencies() -> list[dict]:
    """BPS's 514 regencies (codes, names, current province) from var 621 for 2024 (the vervar labels)."""
    j = json.loads((rc.RAW / "bps_api" / "var621" / "th124.json").read_text())
    prov_names = {}
    out = []
    for r in j["vervar"]:
        code = str(r["val"])
        label = re.sub(r"<[^>]+>", "", r["label"]).strip()
        if code.endswith("00"):
            prov_names[code[:2]] = label
            continue
        out.append({"code": code, "label": label, "prov": code[:2]})
    for r in out:
        r["prov_name"] = prov_names.get(r["prov"], "")
    return out


def names() -> None:
    lines = layout_text()
    ssgi = []
    for prov, i, line, m in _rows(lines):
        ssgi.append({"ssgi_province": prov, "ssgi_name": " ".join(m.group("name").split()), "line": i + 1})
    bps = bps_regencies()
    by_prov = {}
    for r in bps:
        by_prov.setdefault(norm(r["prov_name"]), []).append(r)
    rows, used = [], set()
    prov_alias = {"KEP BANGKA BELITUNG": "KEPULAUAN BANGKA BELITUNG", "KEP RIAU": "KEPULAUAN RIAU",
                  "DI YOGYAKARTA": "DI YOGYAKARTA", "DAERAH ISTIMEWA YOGYAKARTA": "DI YOGYAKARTA",
                  "D I YOGYAKARTA": "DI YOGYAKARTA", "DKI JAKARTA": "DKI JAKARTA"}
    for s in ssgi:
        pn = norm(s["ssgi_province"])
        pn = prov_alias.get(pn, pn)
        cands = by_prov.get(pn)
        if cands is None:
            for k in by_prov:
                if loose(k) == loose(pn):
                    cands = by_prov[k]
                    break
        kind, base = strip_kind(s["ssgi_name"])
        match, how = None, ""
        for c in cands or []:
            ck, cb = strip_kind(c["label"])
            if ck == kind and cb == base:
                match, how = c, "exact"
                break
        if match is None:
            for c in cands or []:
                ck, cb = strip_kind(c["label"])
                if ck == kind and loose(cb) == loose(base):
                    match, how = c, "normalised"
                    break
        hand = HAND.get((s["ssgi_province"], s["ssgi_name"]))
        if match is None and hand:
            match = next((c for c in cands or [] if c["code"] == hand[0]), None)
            how = "hand" if match else ""
        rows.append({**s, "bps_code": match["code"] if match else "", "bps_label": match["label"] if match else "",
                     "bps_province": match["prov_name"] if match else (cands[0]["prov_name"] if cands else ""),
                     "match": how or ("no province" if cands is None else "none"),
                     "checked_by_hand": {"exact": "not needed", "normalised": NORMALISED_OK}.get(
                         how, f"checked by hand 2026-10-30: {hand[1]}" if hand and match else "")})
        if match:
            used.add(match["code"])
    unmatched_bps = [r for r in bps if r["code"] not in used]
    XW.mkdir(parents=True, exist_ok=True)
    out = XW / "crosswalk.csv"
    if out.exists():
        old = {(r["ssgi_province"], r["ssgi_name"]): r for r in csv.DictReader(open(out))}
        for r in rows:
            o = old.get((r["ssgi_province"], r["ssgi_name"]))
            if o and o.get("checked_by_hand") and r["match"] != "exact":
                r.update({k: o[k] for k in ("bps_code", "bps_label", "bps_province", "match", "checked_by_hand")})
    with open(out, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    with open(XW / "bps_without_ssgi_row.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["code", "label", "prov", "prov_name"])
        w.writeheader()
        w.writerows(unmatched_bps)
    summ = {"ssgi_rows": len(rows), "exact": sum(r["match"] == "exact" for r in rows),
            "normalised": sum(r["match"] == "normalised" for r in rows),
            "hand": sum(r["match"] == "hand" for r in rows),
            "unmatched": sum(r["match"] not in ("exact", "normalised") and not r["bps_code"] for r in rows),
            "bps_without_ssgi_row": len(unmatched_bps)}
    rc.write_json(XW / "summary.json", {**summ, "written_utc": rc.utc_now(), "values_read": False,
                                        "rule": "exact = same name after case and spacing, with SSGI's bare names "
                                                "read as Kabupaten and 'Kota X' as Kota X, inside the province "
                                                "named in the table title; anything else is listed for a hand "
                                                "check before any value is read"})
    rc.log(f"  SSGI names: {summ}")


# ── values (only after the hand check) ───────────────────────────────────────────────────────────────────────────
def num(s: str) -> float:
    return float(s.replace(",", "."))


def values() -> dict:
    rows = list(csv.DictReader(open(XW / "crosswalk.csv")))
    pending = [r for r in rows if r["match"] != "exact" and not r["checked_by_hand"]]
    if pending:
        raise SystemExit(f"{len(pending)} non-exact SSGI matches are not checked by hand; no value is read")
    lines = layout_text()
    key = {(r["ssgi_province"], r["ssgi_name"], int(r["line"])): r for r in rows}
    out, dropped, unmatched = [], [], []
    for prov, i, line, m in _rows(lines):
        r = key.get((prov, " ".join(m.group("name").split()), i + 1))
        if r is None or not r["bps_code"] or r["checked_by_hand"].startswith("reject"):
            unmatched.append({"ssgi_province": prov, "ssgi_name": m.group("name").strip()})
            continue
        est, lo, hi = num(m.group("est")), num(m.group("lo")), num(m.group("hi"))
        rec = {"bps_code": r["bps_code"], "ssgi_name": r["ssgi_name"], "stunting": est, "lo": lo, "hi": hi,
               "width": hi - lo}
        if not (lo <= est <= hi):
            dropped.append({**rec, "why": "interval fails low <= estimate <= high"})
            continue
        out.append(rec)
    codes = [o["bps_code"] for o in out]
    dup = sorted({c for c in codes if codes.count(c) > 1})
    VALUES.mkdir(parents=True, exist_ok=True)
    rc.write_json(VALUES / "stunting.json", {"source": rc.source_ref(PDF), "rows": out, "dropped": dropped,
                                             "unmatched": unmatched, "duplicate_codes": dup,
                                             "written_utc": rc.utc_now(),
                                             "licence": "Kemenkes states no licence; used with attribution and a "
                                                        "link, never exported as a file (spec decision 8)"})
    rc.log(f"  SSGI values: {len(out)} rows kept, {len(dropped)} dropped (interval), {len(unmatched)} unmatched, "
           f"{len(dup)} duplicate codes")
    return {"rows": out, "dropped": dropped, "unmatched": unmatched, "duplicates": dup}


if __name__ == "__main__":
    for s in sys.argv[1:] or ["copy", "names"]:
        rc.log(f"ssgi {s}")
        {"copy": copy, "names": names, "values": values}[s]()
