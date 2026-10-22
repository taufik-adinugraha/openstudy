"""Download Dishub's speed datasets from Satu Data Jakarta in full, one file per dataset (data/raw/satudata/<slug>.json).

    python3 pipeline/fetch_satudata.py

The portal's table endpoint returns up to 5,000 rows a page; each dataset is fetched page by page until its total.
"""
import json
import subprocess
from pathlib import Path

RAW = Path(__file__).resolve().parents[1] / "data" / "raw" / "satudata"
URL = "https://satudata.jakarta.go.id/backend/api/v2/satudata/get-table-data"
SLUGS = ["kecepatan-rata-rata-di-41-koridor-jalan-utama-pada-jam-sibuk-tahun-2019",
         "kecepatan-rata-rata-di-41-koridor-jalan-utama-pada-jam-sibuk-tahun-2020",
         "kecepatan-rata-rata-di-41-koridor-jalan-utama-pada-jam-sibuk-tahun-2022",
         "kecepatan-rata-rata-di-41-empat-puluh-satu-koridor-jalan-utama-pada-jam-sibuk",
         "kecepatan-rata-rata-di-ruas-jalan-yang-dikenakan-kebijakan-pembatasan-lalu-lintas-pada-jam-sibuk-tahun-2023",
         "kecepatan-rata-rata-di-ruas-jalan-yang-dikenakan-kebijakan-pembatasan-lalu-lintas-pada-jam-sibuk"]


def fetch(slug: str) -> tuple[list[dict], int]:
    rows, page, total = [], 1, 0
    while True:
        body = json.dumps({"page_url": slug, "kategori": "dataset", "page": page, "per_page": 5000})
        out = subprocess.run(["curl", "-sS", "--max-time", "120", "-X", "POST", "-H", "Content-Type: application/json",
                              "-H", "User-Agent: curl/8.7.1", "-d", body, URL], capture_output=True, check=True).stdout
        j = json.loads(out.decode("utf-8-sig"))
        fd = j.get("data") or []                                # this endpoint: {"data": [...], "total": n}
        total = int(j.get("total") or 0)
        rows += fd
        if not fd or len(rows) >= total:
            return rows, total
        page += 1


def main() -> None:
    RAW.mkdir(parents=True, exist_ok=True)
    for slug in SLUGS:
        rows, total = fetch(slug)
        (RAW / f"{slug}.json").write_text(json.dumps({"slug": slug, "url": f"https://satudata.jakarta.go.id/open-data/{slug}",
                                                       "total": total, "rows": rows}, ensure_ascii=False))
        print(f"{slug[-45:]:45s} {len(rows):5d} of {total}")


if __name__ == "__main__":
    main()
