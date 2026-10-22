"""Rail riders by month from BPS (variable 72, D-T2), written as the case's record: data/records/riders_bps.json.

    python3 pipeline/riders.py

BPS counts boardings ("penumpang"), in thousands, from PT KAI, KAI Commuter and Jakarta's transport agency. KRL
Jabodetabek runs from 2006; MRT, LRT and the airport trains from 2024. BPS's "LRT" row is every LRT line it receives,
which is more than LRT Jakarta plus LRT Jabodebek, so it is kept but never shown as a Jakarta number. Before 2020 BPS
leaves the yearly cell empty; the year is then the sum of its twelve months, and says so.
"""
import json
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bps  # noqa: E402

CASE = Path(__file__).resolve().parents[1]
OUT = CASE / "data" / "records"
VAR = 72
LINES = {1: "krl_jabodetabek", 6: "mrt_jakarta", 7: "lrt_all_bps", 5: "airport_rail_all_bps"}
SOURCE = {"title": "BPS, Jumlah Penumpang Kereta Api (Ribu Orang), variable 72",
          "url": "https://www.bps.go.id/id/statistics-table/2/NzIjMg==/jumlah-penumpang-kereta-api.html",
          "note": "Source line: PT Kereta Api Indonesia, PT KAI Commuter Jabodetabek, and Dinas Perhubungan Provinsi DKI "
                  "Jakarta. Boardings, not trips.",
          "licence": "BPS terms of use: reuse with attribution"}


def main() -> None:
    rows, meta = bps.table(VAR, (2006, 2026))
    if not rows:
        raise SystemExit("BPS returned no rows for variable 72")
    out = {"source": {**SOURCE, "bps_title": meta.get("title"), "bps_unit": meta.get("unit")}, "lines": {}}
    for item, key in LINES.items():
        months, annual = {}, {}
        for r in rows:
            if r["item"] != item:
                continue
            if 1 <= r["period"] <= 12:
                months[f"{r['year']}-{r['period']:02d}"] = r["value"] * 1000
            elif r["period"] == 13:
                annual[r["year"]] = r["value"] * 1000
        by_year = defaultdict(list)
        for ym, v in months.items():
            by_year[int(ym[:4])].append(v)
        years = {}
        for y, vals in sorted(by_year.items()):
            if len(vals) == 12:
                years[y] = {"riders": annual.get(y, sum(vals)), "from": "BPS yearly cell" if y in annual else "sum of 12 months"}
        out["lines"][key] = {"label": next(r["item_label"] for r in rows if r["item"] == item),
                             "months": dict(sorted(months.items())), "years": years}
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "riders_bps.json").write_text(json.dumps(out, indent=1))
    k = out["lines"]["krl_jabodetabek"]["years"]
    print(f"riders_bps.json: KRL {min(k)}-{max(k)}; 2019 {k[2019]['riders']:,.0f}; 2025 {k[2025]['riders']:,.0f}; "
          f"latest month {max(out['lines']['krl_jabodetabek']['months'])}")


if __name__ == "__main__":
    main()
