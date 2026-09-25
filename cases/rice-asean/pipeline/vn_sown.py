"""Season-to-date rice sown area from the provincial statistics office's monthly reports, transcribed.

A DATA step (phase B, before the freeze, 2026-09-26). vn_reports.py kept the text of every monthly
socio-economic report on ctk.angiang.gov.vn (data/raw/official/vn_reports/angiang_<id>.txt); its
automatic parse (vnm_angiang_monthly.parquet) mislabels seasons where the annex table breaks across
pages, so G-R6 and G-R7 read the figures transcribed here instead. Each row is one season's
season-to-date sown area ("Dien tich gieo trong", column 3 "Luy ke") as printed in one report, or,
where the annex has no row for a season, the report's own narrative sentence. main() refuses to
write unless every transcribed figure appears verbatim in that report's text, and the report
number and month in its heading match.

Reports before July 2025 on the site are Kien Giang's (the office of the province merged into An
Giang on 1 July 2025); from July 2025 they are merged An Giang's (old An Giang + Kien Giang).
The April 2025 report is not on the site; 4227 is a second copy of 4224 (both kept in the listing,
one used). Kien Giang's narrative gives some figures "as of the 15th" of the report month; the
annex column is the report month's estimate. What was left out, and why, is in NOTES.

Writes data/official/vnm_sown.parquet and vnm_sown.json. Compares nothing.
"""

from __future__ import annotations

import json
import re

import pandas as pd

from config import DATA, RAW

TXT = RAW / "official" / "vn_reports"
OUT = DATA / "official"

# report id: (province reporting, report year, report month, report number as printed)
REPORTS = {
    "4086": ("Kien Giang", 2024, 7, "141/BC-CTK"), "4120": ("Kien Giang", 2024, 8, "159/BC-CTK"),
    "4135": ("Kien Giang", 2024, 9, "198 /BC-CTK"), "4162": ("Kien Giang", 2024, 10, "218/BC-CTK"),
    "4168": ("Kien Giang", 2024, 11, "242 /BC-CTK"), "4179": ("Kien Giang", 2024, 12, "01/BC-CTK"),
    "4187": ("Kien Giang", 2025, 1, "16/BC-CTK"), "4194": ("Kien Giang", 2025, 2, "32/BC-CTK"),
    "4208": ("Kien Giang", 2025, 3, "27/BC-CCTK"), "4224": ("Kien Giang", 2025, 5, "60/BC-CCTK"),
    "4233": ("Kien Giang", 2025, 6, "92/BC-CCTK"),
    "4238": ("An Giang", 2025, 7, "14 /BC-TKT"), "4250": ("An Giang", 2025, 8, "28 /BC-TKT"),
    "4258": ("An Giang", 2025, 9, "62   /BC-TKT"), "4287": ("An Giang", 2025, 10, "80/BC-TKT"),
    "4297": ("An Giang", 2025, 11, "109 /BC-TKT"), "4303": ("An Giang", 2025, 12, "13 1 /BC-TKT"),
    "4316": ("An Giang", 2026, 1, "16/BC-TKT"), "4322": ("An Giang", 2026, 2, "27/BC-TKT"),
    "4340": ("An Giang", 2026, 3, None), "4346": ("An Giang", 2026, 4, "63/BC-TKT"),
    "4356": ("An Giang", 2026, 5, "79 /BC-TKT"), "4359": ("An Giang", 2026, 6, "105/BC-TKT"),
    "4364": ("An Giang", 2026, 7, "119/BC-TKT"), "4367": ("An Giang", 2026, 8, "148/BC-TKT"),
}

# (report id, season key, printed figure, source, note). Season keys: "<season> <crop year>":
# DX = Dong Xuan (winter-spring), HT = He Thu (summer-autumn), TD = Thu Dong (autumn-winter,
# 'vu 3'), MUA = vu Mua (the wet-season crop). Crop years as the reports label them.
ROWS = [
    ("4086", "HT 2024", "276.949", "annex", "narrative: as of 15/7/2024"),
    ("4086", "TD 2024", "73.650", "annex", ""),
    ("4120", "HT 2024", "277.383", "annex", "narrative: as of 15/8/2024"),
    ("4120", "TD 2024", "93.866", "annex", ""),
    ("4135", "MUA 2023-2024", "72.415,61", "annex", "the finished 2023-24 wet-season crop, in the 2024 year total"),
    ("4135", "DX 2023-2024", "280.385", "annex", ""),
    ("4135", "HT 2024", "277.294,72", "annex", ""),
    ("4135", "TD 2024", "95.114", "annex", "narrative: as of 15/9/2024"),
    ("4162", "HT 2024", "277.294,72", "annex", ""),
    ("4162", "TD 2024", "95.584", "annex", ""),
    ("4162", "MUA 2024-2025", "74.092", "annex", "narrative 'Vu Mua 2025: tinh den ngay 15/10'"),
    ("4168", "TD 2024", "95.584", "annex", ""),
    ("4168", "MUA 2024-2025", "78.293", "annex", ""),
    ("4168", "DX 2024-2025", "52.522", "annex", ""),
    ("4179", "MUA 2023-2024", "72.415,61", "annex", ""),
    ("4179", "DX 2023-2024", "280.385,26", "annex", ""),
    ("4179", "HT 2024", "277.294,72", "annex", ""),
    ("4179", "TD 2024", "95.584", "annex", ""),
    ("4179", "DX 2024-2025", "276.769", "annex", ""),
    ("4187", "DX 2024-2025", "277.924", "annex", "narrative: as of 20/01/2025"),
    ("4187", "MUA 2024-2025", "78.569,73", "annex", ""),
    ("4194", "MUA 2024-2025", "78.569,73", "annex", ""),
    ("4194", "DX 2024-2025", "280.747", "annex", ""),
    ("4194", "HT 2025", "5.649,60", "annex", ""),
    ("4208", "DX 2024-2025", "280.729,02", "annex", ""),
    ("4208", "HT 2025", "35.878", "annex", "narrative: as of 15/3/2025"),
    ("4224", "DX 2024-2025", "280.729,02", "annex", ""),
    ("4224", "HT 2025", "209.295,70", "annex", "narrative: as of 15/5/2025"),
    ("4233", "MUA 2024-2025", "78.569,73", "annex", ""),
    ("4233", "DX 2024-2025", "280.729,02", "annex", ""),
    ("4233", "HT 2025", "276.100", "annex", "narrative: as of 15/6/2025"),
    ("4233", "TD 2025", "3.024", "annex", ""),
    ("4238", "HT 2025", "506.380,47", "annex", "first merged report"),
    ("4238", "TD 2025", "104.598,90", "annex", ""),
    ("4250", "DX 2024-2025", "508.728", "annex", "annex 'Thuc hien ky nay' column"),
    ("4250", "HT 2025", "506.765", "annex", "annex 'Thuc hien ky nay'; narrative 'gan 506,8 ngan ha'"),
    ("4250", "TD 2025", "198.673", "annex", "annex 'Thuc hien ky nay'; narrative '198,7 ngan ha'"),
    ("4250", "MUA 2024-2025", "81.989", "annex", "annex 'Thuc hien ky nay'"),
    ("4258", "MUA 2024-2025", "81.988,73", "annex", ""),
    ("4258", "DX 2024-2025", "508.727,67", "annex", ""),
    ("4258", "HT 2025", "505.509,30", "annex", ""),
    ("4258", "TD 2025", "247.781,60", "annex", ""),
    ("4287", "HT 2025", "505.509,30", "annex", ""),
    ("4287", "TD 2025", "247.781,60", "annex", ""),
    ("4287", "MUA 2024-2025", "81.988,73", "annex", "row labelled 'Lua vu Mua' with no crop year; the figure is the "
                                                       "2024-25 total printed in September, so it is read as that crop"),
    ("4297", "TD 2025", "247.728,54", "annex", ""),
    ("4297", "MUA 2025-2026", "72.888,76", "annex", ""),
    ("4297", "DX 2025-2026", "18.484,10", "annex", ""),
    ("4303", "MUA 2024-2025", "81.988,73", "annex", ""),
    ("4303", "DX 2024-2025", "508.727,67", "annex", ""),
    ("4303", "HT 2025", "505.509,30", "annex", ""),
    ("4303", "TD 2025", "247.728,54", "annex", ""),
    ("4303", "MUA 2025-2026", "73.697,46", "annex", ""),
    ("4303", "DX 2025-2026", "387.701,19", "annex", ""),
    ("4316", "DX 2025-2026", "502.755", "annex", ""),
    ("4316", "MUA 2025-2026", "73.697,86", "annex", ""),
    ("4322", "MUA 2025-2026", "74.543,79", "annex", ""),
    ("4322", "DX 2025-2026", "503.503", "annex", ""),
    ("4340", "DX 2025-2026", "503.563", "annex", ""),
    ("4346", "DX 2025-2026", "503.563", "annex", ""),
    ("4346", "HT 2026", "74,4", "narrative", "'vu He Thu da xuong giong duoc hon 74,4 ngan ha' (thousand ha); no annex row"),
    ("4356", "DX 2025-2026", "504.736", "annex", ""),
    ("4356", "HT 2026", "334.096", "annex", ""),
    ("4359", "MUA 2025-2026", "74.543,79", "annex", ""),
    ("4359", "DX 2025-2026", "504.736,14", "annex", ""),
    ("4359", "HT 2026", "505.500", "annex", ""),
    ("4364", "HT 2026", "503.000", "annex", ""),
    ("4364", "TD 2026", "58.471", "annex", ""),
    ("4367", "HT 2026", "503.000", "annex", ""),
    ("4367", "TD 2026", "70.000", "annex", ""),
]
NOTES = [
    "Year-total rows ('Lua ca nam', 'Lua 3 vu', 'Lua Mua va Lua Dong Xuan') are sums of season rows and are not transcribed.",
    "4227 duplicates 4224 (same number 60/BC-CCTK, same figures); 4224 is used.",
    "No April 2025 report is on the site; Kien Giang's He Thu 2025 goes from the March to the May report.",
    "4356's narrative 'Trong thang 5/2026, dien tich xuong giong cay lua 259,67 ngan ha' is the month's own sowing, not "
    "season-to-date; the annex figure is used.",
    "4359's narrative 'Rieng thang 6/2026, dien tich xuong giong vu lua He Thu la 155.500 ha' is the month's own sowing; "
    "the annex figure is used.",
]


SEASON_WORDS = {"HT": ("hèthu",), "DX": ("đôngxuân", "đ.xuân"), "TD": ("thuđông", "vụ3"), "MUA": ("mùa",)}


def squash(line: str) -> str:
    """Lower case with every space removed: some reports' text layer spaces out letters ('L úa T hu Đ ôn g')."""
    return re.sub(r"\s+", "", line).lower()


def header_ok(header: str, season: str, crop_year: str) -> bool:
    """The season header names this season, and its crop year when it prints one."""
    h = squash(header)
    if season == "MUA" and ("đôngxuân" in h or "hèthu" in h or "3vụ" in h):
        return False                                    # a year-total row ('Lua Mua va Lua Dong Xuan')
    if not any(w in h for w in SEASON_WORDS[season]):
        return False
    years = set(re.findall(r"(20\d\d)", h))
    return not years or years == set(re.findall(r"(20\d\d)", crop_year))


def under_header(lines: list[str], i: int, season: str, crop_year: str) -> bool:
    """Walk up from line i to the nearest line that opens a season row ('Lua ...') and check it."""
    for j in range(i, max(-1, i - 40), -1):
        if squash(lines[j]).startswith("lúa"):
            return header_ok(lines[j], season, crop_year)
    return False


def number(s: str, source: str) -> float:
    v = float(s.replace(".", "").replace(",", "."))
    return v * 1000.0 if source == "narrative" else v              # the narrative figure is in thousand ha


def main() -> None:
    rows, problems = [], []
    for rid, (prov, y, m, num) in REPORTS.items():
        t = (TXT / f"angiang_{rid}.txt").read_text()
        head = t[:6000]
        if num and num not in head:
            problems.append(f"{rid}: report number {num!r} not in its heading")
        if not re.search(rf"(?:THÁNG|tháng)\s+0?{m}\b[^\n]{{0,40}}{y}", t):
            problems.append(f"{rid}: month {m}/{y} not found in its text")
    for rid, season, printed, source, note in ROWS:
        t = (TXT / f"angiang_{rid}.txt").read_text()
        pat = (rf"Diện tích gieo (?:trồng|sạ|cấy)[^\n]*\s{re.escape(printed)}(?:\s|$)" if source == "annex"
               else rf"\s{re.escape(printed)}\s*\n?\s*ngàn ha")
        if source == "annex" and rid == "4250":
            pat = rf"Lúa vụ[^\n]*\s{re.escape(printed)}\s"
        if not re.search(pat, t):
            problems.append(f"{rid} {season}: {printed!r} not found as printed")
        else:
            # Checked 2026-09-26: the figure must sit under ITS season's header, not just on any sown-area line.
            lines = t.splitlines()
            s_code, cy = season.split(" ", 1)
            hits = [i for i, ln in enumerate(lines) if re.search(pat, ln + "\n")]
            if source == "narrative":
                ok = any(any(w in squash(" ".join(lines[max(0, i - 2):i + 1])) for w in SEASON_WORDS[s_code])
                         for i in range(len(lines)) if printed in lines[i])
            else:
                ok = any(under_header(lines, i, s_code, cy) for i in hits)
            if not ok:
                problems.append(f"{rid} {season}: {printed!r} is not under a {season} header")
        prov, y, m, _ = REPORTS[rid]
        s, cy = season.split(" ", 1)
        rows.append({"report_id": rid, "province": prov, "report_year": y, "report_month": m,
                     "month_end": (pd.Timestamp(y, m, 1) + pd.offsets.MonthEnd(0)).date(), "season": s,
                     "crop_year": cy, "season_key": season, "sown_ha": number(printed, source), "printed": printed,
                     "source": source, "note": note})
    if problems:
        raise SystemExit("transcription does not match the reports:\n  " + "\n  ".join(problems))
    d = pd.DataFrame(rows).sort_values(["season_key", "report_year", "report_month"])
    d.to_parquet(OUT / "vnm_sown.parquet", index=False)
    (OUT / "vnm_sown.json").write_text(json.dumps(
        {"what": "season-to-date rice sown area, transcribed from the provincial statistics office's monthly reports",
         "site": "https://ctk.angiang.gov.vn", "reports": {k: {"province": v[0], "month": f"{v[1]}-{v[2]:02d}",
                                                                "number": v[3]} for k, v in REPORTS.items()},
         "rows": len(d), "notes": NOTES, "licence": "none stated"}, indent=1, ensure_ascii=False))
    print(f"  {len(d)} rows from {d['report_id'].nunique()} reports; every figure found as printed, under its season")


if __name__ == "__main__":
    main()
