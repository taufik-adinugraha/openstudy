"""El Niño's two indices for the main page, each said with the day it was read (web/src/data/enso.json).

    python3 pipeline/revamp_enso.py --fetch    # save today's copy of NOAA's two tables, in a folder named by the day
    python3 pipeline/revamp_enso.py            # write enso.json from the latest dated copy

NOAA revises the latest weeks of its weekly table, and the latest seasons of its relative index, after they are first
posted: the week centred on 7 October 2026 read +3.3 °C in the copy of 18 October and +3.2 °C in the copy of
6 November. So a reading is only ever said with the day it was read. Each fetch is kept under
data/season-2026-scan/enso/<day>/ and never overwritten, the record carries that day as `read_on`, and the page prints
it. Run with --fetch before the page is built again, so that the page says the tables as they then stand.

Inputs, both from NOAA's Climate Prediction Center, fetched with plain curl:
- wksst9120.for, the weekly sea-surface temperature indices (OISST, 1991-2020 base): the week's centre, then SST and
  anomaly for Niño 1+2, 3, 3.4 and 4. The Niño 3.4 anomaly is kept.
- RONI.ascii.txt, the relative Oceanic Niño Index, NOAA's official index since February 2026: season, year, value.
- web/src/data/season.json, for the last day of the fire record (`as_of`).

What is written, and why each is there:
- the highest weekly reading before this year, and the weeks it was read (the old high the page compares with);
- the first week of this year's unbroken run above that high, up to the latest week ("from late September");
- the last week centred inside the fire record, which is the reading that belongs to the season the page counts;
- this year's highest weeks and the latest week, which may fall after the fire record ends;
- the relative index for July to September (the season the page says) and for its latest season, with the year that
  stood highest in each before this one.

The copy of 18 October 2026 at data/season-2026-scan/enso/wksst9120.for stays where it is: pipeline/revamp_season.py
read it for season.json, which this script does not change. These are descriptions of NOAA's tables, not checks.
"""
from __future__ import annotations

import json
import re
import subprocess
import sys
from datetime import date, datetime
from pathlib import Path

CASE = Path(__file__).resolve().parents[1]
COPIES = CASE / "data" / "season-2026-scan" / "enso"
SEASON = CASE / "web" / "src" / "data" / "season.json"
OUT = CASE / "web" / "src" / "data" / "enso.json"
TABLES = {
    "wksst9120.for": "https://www.cpc.ncep.noaa.gov/data/indices/wksst9120.for",
    "RONI.ascii.txt": "https://www.cpc.ncep.noaa.gov/data/indices/RONI.ascii.txt",
}
# the twelve overlapping three-month seasons as NOAA writes them, with each one's first month
SEASONS = ["DJF", "JFM", "FMA", "MAM", "AMJ", "MJJ", "JJA", "JAS", "ASO", "SON", "OND", "NDJ"]
FIRST_MONTH = {s: (i + 11) % 12 + 1 for i, s in enumerate(SEASONS)}          # DJF starts in December
STORY_SEASON = "JAS"                                                          # the season the page's story says


def fetch() -> None:
    """Today's copy of both tables, in a folder named by the day. A day's copy is never overwritten."""
    day = COPIES / date.today().isoformat()
    day.mkdir(parents=True, exist_ok=True)
    for name, url in TABLES.items():
        dest = day / name
        if dest.exists():
            print(f"  kept {dest.relative_to(CASE)} (already saved today)")
            continue
        r = subprocess.run(["curl", "-sS", "-L", "--max-time", "120", "-o", str(dest), "-w", "%{http_code}", url],
                           capture_output=True, text=True)
        if r.stdout.strip() != "200":
            dest.unlink(missing_ok=True)
            sys.exit(f"fetch failed (HTTP {r.stdout.strip() or r.stderr.strip()[:80]}): {url}")
        print(f"  saved {dest.relative_to(CASE)}")


def latest_copy() -> tuple[str, Path]:
    """The newest dated folder that holds both tables: its day and its path."""
    days = sorted(d for d in COPIES.iterdir() if d.is_dir() and re.fullmatch(r"\d{4}-\d{2}-\d{2}", d.name)
                  and all((d / n).exists() for n in TABLES)) if COPIES.exists() else []
    if not days:
        sys.exit(f"no dated copy of NOAA's tables under {COPIES.relative_to(CASE)}: run with --fetch first")
    return days[-1].name, days[-1]


def weekly(path: Path) -> list[tuple[date, float]]:
    """Every week of the table: its centre day and the Niño 3.4 anomaly (the sixth number after the date)."""
    rows = []
    for line in path.read_text().splitlines():
        m = re.match(r"\s*(\d{2})([A-Z]{3})(\d{4})", line)
        if not m:
            continue
        nums = re.findall(r"-?\d+\.\d", line[m.end():])
        if len(nums) >= 8:
            rows.append((datetime.strptime(f"{m.group(1)}{m.group(2).title()}{m.group(3)}", "%d%b%Y").date(), float(nums[5])))
    if len(rows) < 2000 or rows != sorted(rows):
        sys.exit(f"{path.name} does not read as the weekly table ({len(rows)} weeks)")
    return rows


def relative(path: Path) -> dict[tuple[str, int], float]:
    """The relative index: {(season, year): value}."""
    out = {}
    for line in path.read_text().splitlines():
        m = re.fullmatch(r"\s*([A-Z]{3})\s+(\d{4})\s+(-?\d+\.\d+)\s*", line)
        if m and m.group(1) in FIRST_MONTH:
            out[(m.group(1), int(m.group(2)))] = float(m.group(3))
    if len(out) < 800:
        sys.exit(f"{path.name} does not read as the relative index table ({len(out)} values)")
    return out


def main() -> None:
    if "--fetch" in sys.argv[1:]:
        fetch()
        return
    read_on, folder = latest_copy()
    year = int(read_on[:4])
    fire_to = date.fromisoformat(json.loads(SEASON.read_text())["as_of"])
    iso = lambda d: d.isoformat()                                                # noqa: E731

    w = weekly(folder / "wksst9120.for")
    before = [(d, a) for d, a in w if d.year < year]
    this = [(d, a) for d, a in w if d.year == year]
    if not this:
        sys.exit(f"the weekly table read on {read_on} has no week of {year}")
    old_high = max(a for _, a in before)
    # the unbroken run above the old high that reaches the latest week: its first week (None if the latest week is not above it)
    run = []
    for d, a in reversed(this):
        if a <= old_high:
            break
        run.append((d, a))
    run.reverse()
    in_record = [(d, a) for d, a in this if d <= fire_to]
    high = max(a for _, a in this)
    week = lambda d, a: {"week": iso(d), "anom": a}                              # noqa: E731

    r = relative(folder / "RONI.ascii.txt")
    last_season = [s for s in SEASONS if (s, year) in r][-1]

    def season(s: str) -> dict:
        earlier = {y: v for (ss, y), v in r.items() if ss == s and y < year}
        top = max(earlier, key=earlier.get)
        return {"season": s, "first_month": FIRST_MONTH[s], "last_month": (FIRST_MONTH[s] + 1) % 12 + 1, "year": year,
                "anom": r[(s, year)], "highest_before": {"year": top, "anom": earlier[top]}}

    out = {
        "read_on": read_on,
        "weekly": {
            "index": "Niño 3.4, weekly (OISST, 1991-2020 base)",
            "source": "NOAA Climate Prediction Center, weekly sea-surface temperature indices (wksst9120.for)",
            "url": TABLES["wksst9120.for"],
            "previous_high": {"anom": old_high, "weeks": [iso(d) for d, a in before if a == old_high]},
            "above_previous_high_from": week(*run[0]) if run else None,
            "fire_record_to": iso(fire_to),
            "at_fire_record_end": week(*in_record[-1]) if in_record else None,
            "high_this_year": {"anom": high, "weeks": [iso(d) for d, a in this if a == high]},
            "latest": week(*this[-1]),
        },
        "relative": {
            "index": "Relative Oceanic Niño Index (RONI), three-month seasons",
            "source": "NOAA Climate Prediction Center, Relative Oceanic Niño Index (RONI) table",
            "url": TABLES["RONI.ascii.txt"],
            "story_season": season(STORY_SEASON) if (STORY_SEASON, year) in r else None,
            "latest_season": season(last_season),
        },
    }
    OUT.write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n")
    wk, rel = out["weekly"], out["relative"]
    print(f"enso.json: tables as read on {read_on}; weekly high before {year} {wk['previous_high']}; above it from "
          f"{wk['above_previous_high_from']}; at the fire record's end ({wk['fire_record_to']}) {wk['at_fire_record_end']}; "
          f"{year}'s high {wk['high_this_year']}; relative index {rel['story_season']}; latest {rel['latest_season']}")


if __name__ == "__main__":
    main()
