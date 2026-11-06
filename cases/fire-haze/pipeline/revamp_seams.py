"""Three seams in the 2026 data, for the main page's limits and the technical article (web/src/data/seams.json).

    uv run --with pandas --with pyarrow python pipeline/revamp_seams.py

A seam is a place where the record changes hands or has a hole. The page says each in its limits; this script reads each
from the records, so that no date or count is typed.

1. The fire record changes product. To a stated day it is NASA's standard product, after it the near-real-time feed
   (check PR-2's inputs say which day). The standard files carry a `type` field (vegetation fire, volcano, other fixed
   source, offshore) and the near-real-time files do not, which is read here from the headers of the downloads kept
   beside the record. So for the near-real-time months, fixed heat sources are removed by the study's mask alone.
2. The dryness changes stream. To a stated day it is the consolidated Copernicus record, after it the intermediate stream
   (check PR-2's inputs say which day).
3. Days with no detections. For the two seasons the page replays day by day (season.json's `daily`), every day of the
   season window with no detection in the study area is listed with what the record holds around it: the count over the
   record's whole area (2,348 squares, Malaysia and Brunei included) that day and on the days before and after, and the
   same from a second, separate download of the same feed for the area east of the study area, where one is kept. A day
   is marked `no_data` when all of these hold: nothing in the study area, nothing in the record's whole area, nothing in
   the second download, and detections in both on the day before and the day after. That is a day the feed carried
   nothing, not a day nothing burned. The time of the last detection before the gap and the first after it come from the
   second download, whose rows keep their time of day.
   For every other season, the days of the window with no detection in the record's whole area are listed too
   (`other_seasons_days`), and each stretch of such days is followed out to its first and last day, which may lie outside
   the window (`other_seasons`). No second download of the near-real-time feed is kept for those years, so the second
   look there is FIRMS's own yearly file for Indonesia, the standard product the record is built from, as another study
   on this machine keeps it for four industrial parks east of the study area (rows inside each park's outline and 5 km
   around it; cases/gdp-crosscheck): Suomi NPP's file, the record's own satellite and product, and NOAA-20's, a second
   satellite carrying the same instrument. A stretch is marked `no_data` when all of these hold: nothing in the record's
   whole area on any of its days, and detections on the day before and the day after; nothing in Suomi NPP's file at the
   parks on any of its days; and NOAA-20 detecting heat at the parks on enough of its days that Suomi NPP's ordinary
   misses there cannot account for them. Its ordinary misses are read from the same year: the share of the other days on
   which NOAA-20 saw the parks and Suomi NPP did not. The stretch must be less likely than one in RARE to come from those
   misses alone (that share raised to the number of NOAA-20's days in the stretch). Otherwise it is marked null: this
   cannot tell. A single day usually cannot be told this way, since Suomi NPP misses the parks on some days NOAA-20 sees
   them.

Inputs, all on the laptop: data/checks/PR-2.json; data/season-2026-scan/gcs/fires_daily.parquet (the cleaned record by
square and day, to 30 August 2026); data/season-2026-scan/nrt/ and east/ (FIRMS downloads in five-day windows: nrt/ for
the study area from 31 August 2026, east/ for 119-141.5 E); web/src/data/season.json; and, for the other seasons'
second look, cases/gdp-crosscheck/data/revamp/raw/who/firms/yearly_in_areas/ (viirs-snpp_<year>.csv from 2012,
viirs-jpss1_<year>.csv from 2020; where a file is not on the machine, no second look is taken and the stretch is null).
Descriptions of the record, not checks.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

import pandas as pd

CASE = Path(__file__).resolve().parents[1]
SCAN = CASE / "data" / "season-2026-scan"
PR2 = CASE / "data" / "checks" / "PR-2.json"
SEASON = CASE / "web" / "src" / "data" / "season.json"
OUT = CASE / "web" / "src" / "data" / "seams.json"
PARKS = CASE.parent / "gdp-crosscheck" / "data" / "revamp" / "raw" / "who" / "firms" / "yearly_in_areas"
RARE = 0.001                       # how unlikely Suomi NPP's ordinary misses must make a stretch before it is a feed gap
FIRE_SEAM = r"VIIRS_SNPP_SP collection \d+ to (?P<standard_to>\d{4}-\d{2}-\d{2}), VIIRS_SNPP_NRT after"
DRY_SEAM = (r"consolidated parts to (?P<consolidated_to>\d{4}-\d{2}-\d{2}), the EWDS intermediate stream from "
            r"(?P<intermediate_from>\d{4}-\d{2}-\d{2})")


def stated(pattern: str, inputs: list[dict]) -> dict:
    """The dates a pattern reads from the `version` of one of a check's inputs; stops if none reads as expected."""
    for i in inputs:
        m = re.search(pattern, str(i.get("version", "")))
        if m:
            return m.groupdict()
    sys.exit(f"seams.json not written: no input of PR-2 states its version as {pattern!r} expects")


def headers() -> dict:
    """Which of the downloads kept beside the record carry a `type` field, by product (the `version` column says which)."""
    out = {"standard": {"files": 0, "with_type_field": 0}, "near_real_time": {"files": 0, "with_type_field": 0}}
    for f in sorted([*(SCAN / "nrt").glob("*.csv"), *(SCAN / "east").glob("*.csv")]):
        try:
            head = pd.read_csv(f, nrows=1)
        except pd.errors.EmptyDataError:              # a window with no detections downloads as an empty file
            continue
        if head.empty or "version" not in head:
            continue
        k = "near_real_time" if str(head["version"].iloc[0]).upper().endswith("NRT") else "standard"
        out[k]["files"] += 1
        out[k]["with_type_field"] += int("type" in head.columns)
    return out


def second_download(day: pd.Timestamp) -> dict | None:
    """What the separate download for the area east of the study area holds on a day and the days around it."""
    frames = []
    for f in sorted((SCAN / "east").glob(f"{day.year}-*.csv")):
        try:
            frames.append(pd.read_csv(f, usecols=["longitude", "acq_date", "acq_time"]))
        except pd.errors.EmptyDataError:
            continue
    if not frames:
        return None
    d = pd.concat(frames, ignore_index=True)
    d["day"] = pd.to_datetime(d["acq_date"])
    d["at"] = d["day"] + pd.to_timedelta(d["acq_time"] // 100, unit="h") + pd.to_timedelta(d["acq_time"] % 100, unit="m")
    n = d.groupby("day").size()
    one = pd.Timedelta(days=1)
    if not ((day - one) in n.index and (day + one) in n.index):
        return None                                           # the download does not span the day: no second look
    before, after = d[d["day"] < day]["at"], d[d["day"] > day]["at"]
    return {"area": {"west": round(float(d["longitude"].min()), 1), "east": round(float(d["longitude"].max()), 1)},
            "detections": int(n.get(day, 0)), "day_before": int(n.get(day - one, 0)), "day_after": int(n.get(day + one, 0)),
            "last_before_utc": before.max().strftime("%Y-%m-%dT%H:%M"), "first_after_utc": after.min().strftime("%Y-%m-%dT%H:%M")}


def stretches(whole: pd.Series, year: int, w_from: str, w_to: str, first: pd.Timestamp, last: pd.Timestamp) -> list:
    """Each stretch of days with no detection in the record's whole area that touches the window of one year, followed
    out to its first and last day."""
    one, out, seen = pd.Timedelta(days=1), [], set()
    for day in pd.date_range(f"{year}-{w_from}", f"{year}-{w_to}"):
        if day > last or day in seen or int(whole.get(day, 0)) != 0:
            continue
        a = b = day
        while a - one >= first and int(whole.get(a - one, 0)) == 0:
            a -= one
        while b + one <= last and int(whole.get(b + one, 0)) == 0:
            b += one
        seen.update(pd.date_range(a, b))
        out.append((a, b))
    return out


def park_days(name: str, year: int) -> tuple | None:
    """One satellite's FIRMS yearly file for Indonesia (viirs-snpp: Suomi NPP; viirs-jpss1: NOAA-20), as kept for the four
    industrial parks: detections a day over the year, the parks' span of longitude, and how many parks. None where the
    file is not on this machine or is not that satellite's yearly file."""
    f = PARKS / f"{name}_{year}.csv"
    if not f.exists():
        return None
    d = pd.read_csv(f, usecols=["longitude", "acq_date", "park", "source"])
    if d.empty or not d["source"].eq(f"{name} yearly country file").all():
        return None
    n = d.groupby(pd.to_datetime(d["acq_date"])).size().reindex(pd.date_range(f"{year}-01-01", f"{year}-12-31"), fill_value=0)
    return n, (float(d["longitude"].min()), float(d["longitude"].max())), int(d["park"].nunique())


def parks_look(year: int, a: pd.Timestamp, b: pd.Timestamp, window: pd.DatetimeIndex) -> dict | None:
    """What Suomi NPP's and NOAA-20's yearly files hold at the parks over the stretch a..b, and Suomi NPP's ordinary misses
    there that year (the share of NOAA-20's other days at the parks on which Suomi NPP had nothing)."""
    snpp = park_days("viirs-snpp", year)
    if snpp is None:
        return None
    s, (west, east), places = snpp
    run = pd.date_range(a, b)
    before, after = s[(s.index < a) & (s > 0)], s[(s.index > b) & (s > 0)]
    out = {"places": places, "area": {"west": round(west), "east": round(east)}, "suomi_npp_detections": int(s[run].sum()),
           "suomi_npp_last_before": before.index.max().strftime("%Y-%m-%d") if len(before) else None,
           "suomi_npp_first_after": after.index.min().strftime("%Y-%m-%d") if len(after) else None, "noaa20": None}
    n20 = park_days("viirs-jpss1", year)
    if n20 is not None:
        t = n20[0]
        rest = t.index[(t > 0) & ~t.index.isin(run)]
        out["noaa20"] = {"days_with_detections": int((t[run] > 0).sum()), "days_with_detections_in_window": int((t[window] > 0).sum()),
                         "other_days_with_detections": int(len(rest)),
                         "suomi_npp_missed_share": round(float((s[rest] == 0).mean()), 4) if len(rest) else None}
    return out


def feed_gap(row: dict) -> bool | None:
    """True when a stretch reads as a gap in the feed (the rule in the header); False when Suomi NPP's own file holds
    detections at the parks inside it, so the feed carried something; None when this cannot tell."""
    look = row["second_look"]
    if not (row["whole_record_day_before"] > 0 and row["whole_record_day_after"] > 0 and look):
        return None
    if look["suomi_npp_detections"] > 0:
        return False
    n20 = look["noaa20"]
    if not (n20 and n20["days_with_detections"] > 0 and n20["suomi_npp_missed_share"] is not None):
        return None
    return True if n20["suomi_npp_missed_share"] ** n20["days_with_detections"] < RARE else None


def main() -> None:
    pr2 = json.loads(PR2.read_text())
    fire, dry = stated(FIRE_SEAM, pr2["inputs"]), stated(DRY_SEAM, pr2["inputs"])
    season = json.loads(SEASON.read_text())
    w_from, w_to = season["season_window"]["from"], season["season_window"]["to"]

    rec = pd.read_parquet(SCAN / "gcs" / "fires_daily.parquet", columns=["cell", "day", "n_fire"])
    whole = rec.groupby("day")["n_fire"].sum()
    squares = int(rec["cell"].nunique())
    last = rec["day"].max()
    one = pd.Timedelta(days=1)

    days = []
    for y, counts in sorted(season["daily"].items()):
        for i, v in enumerate(counts):
            if v != 0:
                continue
            day = pd.Timestamp(f"{y}-{w_from}") + pd.Timedelta(days=i)
            if day > last:                                    # past the record this script can read: not judged here
                continue
            row = {"day": day.strftime("%Y-%m-%d"), "study_area": 0,
                   "study_area_day_before": int(counts[i - 1]) if i > 0 else None,
                   "study_area_day_after": int(counts[i + 1]) if i + 1 < len(counts) else None,
                   "whole_record": int(whole.get(day, 0)), "whole_record_day_before": int(whole.get(day - one, 0)),
                   "whole_record_day_after": int(whole.get(day + one, 0)), "second_download": second_download(day)}
            s = row["second_download"]
            row["no_data"] = bool(row["whole_record"] == 0 and row["whole_record_day_before"] > 0 and row["whole_record_day_after"] > 0
                                  and s is not None and s["detections"] == 0 and s["day_before"] > 0 and s["day_after"] > 0)
            days.append(row)

    # every other season: days of the window with nothing in the record's whole area, and each stretch of them followed
    # out to its ends, with the second look at the parks
    replayed = {int(y) for y in season["daily"]}
    first = rec["day"].min()
    others, runs = [], []
    for y in range(int(str(season["record_from"])[:4]), int(str(season["as_of"])[:4]) + 1):
        if y in replayed:
            continue
        window = pd.date_range(f"{y}-{w_from}", f"{y}-{w_to}")
        for day in window:
            if day <= last and int(whole.get(day, 0)) == 0:
                others.append(day.strftime("%Y-%m-%d"))
        for a, b in stretches(whole, y, w_from, w_to, first, last):
            inside = window[(window >= a) & (window <= b)]
            row = {"season": y, "from": a.strftime("%Y-%m-%d"), "to": b.strftime("%Y-%m-%d"), "days": int((b - a).days + 1),
                   "in_window": {"from": inside.min().strftime("%Y-%m-%d"), "to": inside.max().strftime("%Y-%m-%d"),
                                 "days": int(len(inside))},
                   "whole_record_day_before": int(whole.get(a - one, 0)), "whole_record_day_after": int(whole.get(b + one, 0)),
                   "second_look": parks_look(y, a, b, inside)}
            row["no_data"] = feed_gap(row)
            runs.append(row)

    out = {
        "fire_record": {"standard_to": fire["standard_to"],
                        "near_real_time_from": (pd.Timestamp(fire["standard_to"]) + one).strftime("%Y-%m-%d"),
                        "downloads_checked": headers()},
        "dryness": dry,
        "days_without_detections": {"window": {"from": w_from, "to": w_to}, "seasons": sorted(replayed),
                                    "whole_record_squares": squares, "whole_record_to": last.strftime("%Y-%m-%d"),
                                    "days": days, "other_seasons_days": others, "other_seasons": runs},
    }
    OUT.write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n")
    print(f"seams.json: fire record {out['fire_record']}; dryness {dry}; days without detections "
          f"{[(d['day'], d['no_data']) for d in days]}; other seasons {others}; stretches "
          f"{[(r['from'], r['to'], r['no_data'], (r['second_look'] or {}).get('noaa20')) for r in runs]}")


if __name__ == "__main__":
    main()
