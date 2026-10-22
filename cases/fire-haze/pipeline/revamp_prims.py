"""Totals from the PRIMS restoration records for the main page (web/src/data/prims.json): how many rewetting works were
built, of which kind, in which year and province, in what recorded condition, and how many peat-care villages.

    python3 pipeline/revamp_prims.py

Only totals leave this script. PRIMS's terms allow use outside the platform with a link that names the data custodian;
the records themselves are never modified or republished (data/raw/prims/README.md). These are descriptions of the
records, not checks: whether fire fell near the works is check PR-3 in spec/revamp-2026-10.md.
"""
import csv
import json
from collections import Counter, defaultdict
from pathlib import Path

CASE = Path(__file__).resolve().parents[1]
RAW = CASE / "data" / "raw" / "prims"
OUT = CASE / "web" / "src" / "data" / "prims.json"
CREDIT = {"name": "PRIMS, Badan Restorasi Gambut dan Mangrove (now BPGMN)", "url": "https://prims.brgm.go.id",
          "terms": "https://prims.brgm.go.id/kebijakan-data"}

# the records write a province three ways ("KALTENG", "KALIMANTAN TENGAH", "Kalimantan Tengah"); the case's names
PROVINCE = {"KALTENG": "Central Kalimantan", "KALIMANTAN TENGAH": "Central Kalimantan",
            "KALBAR": "West Kalimantan", "KALIMANTAN BARAT": "West Kalimantan",
            "KALSEL": "South Kalimantan", "KALIMANTAN SELATAN": "South Kalimantan",
            "SUMSEL": "South Sumatra", "SUMATERA SELATAN": "South Sumatra",
            "RIAU": "Riau", "JAMBI": "Jambi", "PAPUA": "Papua"}
KIND = {"R1.1 SBO": "deep_well", "R1.2 KSE": "canal_block", "R1.3 KTI": "canal_infill"}
CONDITION = {"BAIK": "good", "RUSAK RINGAN": "lightly_damaged", "RUSAK BERAT": "heavily_damaged"}


def province(s: str) -> str | None:
    return PROVINCE.get(" ".join(str(s or "").upper().split()))


def main() -> None:
    works = list(csv.DictReader(open(RAW / "infrastruktur_pembasahan_3r.csv", newline="", encoding="utf-8")))
    unplaced = Counter()
    by_kind, by_year, by_prov = Counter(), defaultdict(Counter), defaultdict(Counter)
    cond = Counter()
    for r in works:
        k = KIND.get(r["kegiatan"].strip(), "other")
        by_kind[k] += 1
        if r["tahun"].strip().isdigit():
            by_year[r["tahun"].strip()][k] += 1
        p = province(r["provinsi"])
        if p is None:
            unplaced[r["provinsi"]] += 1
        else:
            by_prov[p][k] += 1
        cond[CONDITION.get(r["sisfo_kondisi"].strip().upper(), "not_recorded")] += 1
    villages = json.loads((RAW / "dpg_publik.geojson").read_text())["features"]
    vil_prov, vil_year = Counter(), Counter()
    for f in villages:
        pr = f["properties"]
        p = province(pr.get("provinsi"))
        vil_prov[p or "unplaced"] += 1
        if str(pr.get("tahun") or "").isdigit():
            vil_year[str(pr["tahun"])] += 1
    planned = {k: len(json.loads((RAW / f"{f}.geojson").read_text())["features"])
               for k, f in (("canal_block", "rencana_sekat_kanal"), ("deep_well", "rencana_sumur_bor"),
                            ("canal_infill", "rencana_kanal_timbun"))}
    man = json.loads((RAW / "manifest.json").read_text())
    out = {"credit": CREDIT, "retrieved": man["retrieved"][:10],
           "works": {"total": len(works), "by_kind": dict(by_kind), "by_year": {y: dict(c) for y, c in sorted(by_year.items())},
                     "year_missing": sum(1 for r in works if not r["tahun"].strip().isdigit()),
                     "by_province": {p: dict(c) for p, c in sorted(by_prov.items())}, "condition": dict(cond),
                     "unplaced": dict(unplaced)},
           "planned": planned,
           "villages": {"total": len(villages), "by_province": dict(vil_prov), "by_year": dict(sorted(vil_year.items()))}}
    OUT.write_text(json.dumps(out, indent=1))
    print(f"prims.json: {len(works):,} works {dict(by_kind)}; condition {dict(cond)}; {len(villages):,} villages; "
          f"planned {planned}; unplaced provinces {dict(unplaced) or 'none'}")


if __name__ == "__main__":
    main()
