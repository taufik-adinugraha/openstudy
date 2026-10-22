"""Jakarta's road speeds at the peaks, from Satu Data Jakarta (Dishub), as the case's record, and check T-7 (D-T9).

    python3 pipeline/speeds.py      # reads data/raw/satudata/*.json, writes data/records/speeds_dishub.json and T-7

The datasets give no licence; they are computed from and credited ("Dinas Perhubungan Provinsi DKI Jakarta, via Satu
Data Jakarta"), and never republished whole. Dishub samples its speeds from Google Maps and Waze (its own method note),
so the series is not independent of Google. The API writes decimal points as spaces ("22 98" is 22.98). A zero is a
missing value. The 2023 "41 corridor" dataset lists 48 roads, a different set, so it is kept as its own series.
"""
import json
import re
from collections import defaultdict
from pathlib import Path

CASE = Path(__file__).resolve().parents[1]
RAW = CASE / "data" / "raw" / "satudata"
OUT = CASE / "data" / "records"
CHECKS = CASE / "data" / "checks"
CREDIT = "Dinas Perhubungan Provinsi DKI Jakarta (Bidang Lalu Lintas), via Satu Data Jakarta"

FILES = {
    "corridors_2019": "kecepatan-rata-rata-di-41-koridor-jalan-utama-pada-jam-sibuk-t",
    "corridors_2020": "kecepatan-rata-rata-di-41-koridor-jalan-utama-pada-jam-sibuk-t",
    "corridors_2022": "kecepatan-rata-rata-di-41-koridor-jalan-utama-pada-jam-sibuk-t",
    "corridors_2023_48roads": "kecepatan-rata-rata-di-41-empat-puluh-satu-koridor-jalan-utam",
    "restricted_2023_daily": "kecepatan-rata-rata-di-ruas-jalan-yang-dikenakan-kebijakan-pe",
    "restricted_2024_monthly": "kecepatan-rata-rata-di-ruas-jalan-yang-dikenakan-kebijakan-pe",
}


def num(s) -> float | None:
    """'22 98' -> 22.98; '' or 0 -> None (missing)."""
    if s is None:
        return None
    t = re.sub(r"\s+", ".", str(s).strip()).replace(",", ".")
    try:
        v = float(t)
    except ValueError:
        return None
    return v if v > 0 else None


def load(slug_suffix_year: str | None, prefix: str) -> list[dict]:
    for f in sorted(RAW.glob(prefix + "*.json")):
        j = json.loads(f.read_text())
        if slug_suffix_year is None or j["slug"].endswith(slug_suffix_year):
            return j["rows"], j["url"]
    raise SystemExit(f"missing raw file for {prefix} {slug_suffix_year}")


def main() -> None:
    rec = {"credit": CREDIT, "method_note": "Speeds sampled by Dishub from Google Maps and Waze; zeros are missing.",
           "series": {}}
    # 2019: 41 corridors, by month, direction, morning and evening
    rows, url = load("tahun-2019", "kecepatan-rata-rata-di-41-koridor-jalan-utama-pada-jam-sibuk-t")
    pairs = defaultdict(dict)
    tidy = []
    for r in rows:
        when = r["waktu"].strip().lower()
        arah = re.sub(r"\s+", " ", r["arah"].strip().lower()).replace("pusa$", "pusat")
        arah = re.sub(r"pusa$", "pusat", arah)
        v = num(r["pencapaian_kecepatan_per_koridor"])
        tidy.append({"month": r["periode_data"], "time": when, "direction": arah, "corridor": r["koridor"].strip(),
                     "km": num(r["jarak"]), "target_kmh": num(r["target_kecepatan"]), "kmh": v})
        pairs[(r["periode_data"], arah, r["koridor"].strip())][when] = v
    rec["series"]["corridors_2019"] = {"url": url, "rows": tidy}
    both = [(k, p["pagi"], p["sore"]) for k, p in pairs.items() if p.get("pagi") and p.get("sore")]
    slower = sum(1 for _, am, pm in both if pm < am)
    share = slower / len(both) if both else None
    t7 = {"check": "T-7", "what": "evening peak slower than morning, Dishub 2019, per corridor, direction and month",
          "field": "pencapaian_kecepatan_per_koridor", "pairs": len(both), "evening_slower": slower,
          "share": round(share, 4) if share is not None else None, "mark": ">= 0.75",
          "pass": share is not None and share >= 0.75,
          "mean_morning_kmh": round(sum(am for _, am, _ in both) / len(both), 2),
          "mean_evening_kmh": round(sum(pm for _, _, pm in both) / len(both), 2), "source": url}
    # 2023 daily and 2024 onward monthly: 25 roads under the odd-even and other restrictions
    for key, suffix in (("restricted_2023_daily", "tahun-2023"), ("restricted_2024_monthly", None)):
        rows, url = load(suffix, "kecepatan-rata-rata-di-ruas-jalan-yang-dikenakan-kebijakan-pe")
        if suffix is None:
            rows, url = next((json.loads(f.read_text())["rows"], json.loads(f.read_text())["url"])
                             for f in RAW.glob("kecepatan-rata-rata-di-ruas-jalan-yang-dikenakan-kebijakan-pe*.json")
                             if not json.loads(f.read_text())["slug"].endswith("tahun-2023"))
        tidy = [{"period": r.get("tanggal") or r.get("periode_data"), "road": (r.get("ruas_jalan") or "").strip(),
                 "area": (r.get("wilayah") or "").strip(), "kmh": num(r.get("kecepatan"))} for r in rows]
        rec["series"][key] = {"url": url, "rows": tidy}
    OUT.mkdir(parents=True, exist_ok=True)
    CHECKS.mkdir(parents=True, exist_ok=True)
    (OUT / "speeds_dishub.json").write_text(json.dumps(rec, indent=1, ensure_ascii=False))
    (CHECKS / "T-7.json").write_text(json.dumps(t7, indent=1))
    print(f"speeds_dishub.json: {', '.join(f'{k} {len(v['rows'])}' for k, v in rec['series'].items())}")
    print(f"T-7: {'PASS' if t7['pass'] else 'FAIL'}: evening slower in {slower} of {len(both)} corridor-months "
          f"({t7['share']:.1%}); mean morning {t7['mean_morning_kmh']} km/h, evening {t7['mean_evening_kmh']} km/h")


if __name__ == "__main__":
    main()
