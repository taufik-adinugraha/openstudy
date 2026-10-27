"""Riders by month from BPS Jakarta (domain 3100), written as the case's record: data/records/riders_dki.json (D-T2).

    python3 pipeline/riders_dki.py

TransJakarta (variable 1324), MRT Jakarta (1318) and LRT Jakarta (1320), in people (boardings), as BPS Jakarta publishes
them from the operators. This table answers one year per request (a range of years returns nothing), so each year is
asked for on its own. A year's total is BPS's own yearly cell when it gives one, else the sum of twelve months.
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bps  # noqa: E402

CASE = Path(__file__).resolve().parents[1]
OUT = CASE / "data" / "records" / "riders_dki.json"
VARS = {1324: "transjakarta", 1318: "mrt_jakarta", 1320: "lrt_jakarta"}
YEARS = range(2019, 2027)
MONTHS = ["Januari", "Februari", "Maret", "April", "Mei", "Juni", "Juli", "Agustus", "September", "Oktober", "November", "Desember"]


def main() -> None:
    out = {"source": {"title": "BPS Provinsi DKI Jakarta, WebAPI domain 3100", "url": "https://jakarta.bps.go.id",
                      "licence": "BPS terms of use: reuse with attribution", "note": "Boardings, from the operators."},
           "lines": {}}
    for var, key in VARS.items():
        months, years = {}, {}
        title = None
        for y in YEARS:
            rows, meta = bps.table(var, (y, y), domain="3100")
            title = meta.get("title") or title
            m = {r["period_label"]: r["value"] for r in rows if r["year"] == y}
            for i, name in enumerate(MONTHS, start=1):
                if name in m:
                    months[f"{y}-{i:02d}"] = m[name]
            if "Tahunan" in m:
                years[str(y)] = {"riders": m["Tahunan"], "from": "BPS yearly cell"}
            elif all(n in m for n in MONTHS):
                years[str(y)] = {"riders": sum(m[n] for n in MONTHS), "from": "sum of 12 months"}
        out["lines"][key] = {"bps_var": var, "title": title, "months": months, "years": years}
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(out, indent=1, ensure_ascii=False))
    tj = out["lines"]["transjakarta"]
    print(f"riders_dki.json: TransJakarta months {min(tj['months'])}..{max(tj['months'])}; "
          f"MRT years {sorted(out['lines']['mrt_jakarta']['years'])}")


if __name__ == "__main__":
    main()
