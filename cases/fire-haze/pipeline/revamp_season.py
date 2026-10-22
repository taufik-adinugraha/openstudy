"""The fire record for the revamped main page, as of its latest day: seasons by year and province, the 2015 and 2026
seasons day by day, where 2026 burned again, and El Niño's weekly index (web/src/data/season.json).

    python3 pipeline/revamp_season.py

Inputs, the case's own (restored from the backup bucket into data/season-2026-scan/gcs on 2026-10-17):
- fires_daily.parquet, the cleaned record by 0.25° cell and day, to 2026-08-30;
- the live feed after that (data/season-2026-scan/nrt/, FIRMS VIIRS S-NPP near-real-time in five-day windows),
  cleaned here by the case's own rule (ingest_fires.clean: low confidence and the static mask removed);
- cell_static.parquet (provinces, land, peat) and static_mask.parquet;
- CPC's weekly Niño 3.4 file (data/season-2026-scan/enso/wksst9120.for).

The study area is the case's: Indonesian land cells from 95°E to 119°E (Sumatra, Java, Bali, Kalimantan). Seasons are
compared over the same window every year, 1 August to 16 October, because the live record of 2026 ends there for the
pre-registered checks; the latest day of data is reported separately. These are descriptions of the record, not checks:
the checks are in spec/revamp-2026-10.md. Nothing here splits detections by peat or by dryness, which the checks PR-1
and PR-2 do.
"""
import json
import re
import sys
from datetime import date
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import config  # noqa: E402
import ingest_fires  # noqa: E402
import util  # noqa: E402

CASE = Path(__file__).resolve().parents[1]
SCAN = CASE / "data" / "season-2026-scan"
OUT = CASE / "web" / "src" / "data" / "season.json"
WEST, EAST = 95.0, 119.0
SEASON = ("08-01", "10-16")          # month-day window compared every year
YEARS = range(2012, 2027)


def study_cells() -> pd.DataFrame:
    cs = pd.read_parquet(SCAN / "gcs" / "cell_static.parquet")
    land = cs[cs["is_land"] & (cs["country"] == "IDN") & cs["clon"].between(WEST, EAST)].copy()
    land["peat"] = land["peat_frac"].fillna(0) > 0
    return land


def live_feed(mask_ids: set[int]) -> pd.DataFrame:
    """The near-real-time files after the record's last day, cleaned as the case cleans them, as cell-day counts."""
    frames = []
    for f in sorted((SCAN / "nrt").glob("*.csv")):
        d = pd.read_csv(f)
        frames.append(d.rename(columns={"latitude": "lat", "longitude": "lon"}))
    raw = pd.concat(frames, ignore_index=True).drop_duplicates()
    kept, removed = ingest_fires.clean(raw, mask_ids)
    return ingest_fires.to_daily(kept), len(raw), len(removed)


def nino34_weekly() -> pd.DataFrame:
    """CPC's weekly OISST file: week centre date, then Niño 1+2, 3, 3.4, 4 (SST and anomaly). Niño 3.4 anomaly kept."""
    rows = []
    for line in (SCAN / "enso" / "wksst9120.for").read_text().splitlines():
        m = re.match(r"\s*(\d{2})([A-Z]{3})(\d{4})", line)
        if not m:
            continue
        nums = re.findall(r"-?\d+\.\d", line[m.end():])
        if len(nums) >= 8:
            rows.append({"week": pd.to_datetime(f"{m.group(1)}{m.group(2)}{m.group(3)}", format="%d%b%Y"),
                         "nino34_anom": float(nums[5])})
    return pd.DataFrame(rows)


def main() -> None:
    cells = study_cells()
    mask_ids = set(pd.read_parquet(SCAN / "gcs" / "static_mask.parquet")["cell"].astype("int64"))
    hist = pd.read_parquet(SCAN / "gcs" / "fires_daily.parquet")
    last_hist = hist["day"].max()
    live, live_raw, live_removed = live_feed(mask_ids)
    live = live[live["day"] > last_hist]
    rec = pd.concat([hist[["cell", "day", "n_fire"]], live[["cell", "day", "n_fire"]]], ignore_index=True)
    rec = rec.merge(cells[["cell", "adm1_name", "peat"]], on="cell", how="inner")
    rec["year"] = rec["day"].dt.year
    md = rec["day"].dt.strftime("%m-%d")
    in_season = (md >= SEASON[0]) & (md <= SEASON[1])
    latest = rec["day"].max()

    season = rec[in_season]
    by_year = season.groupby("year")["n_fire"].sum().reindex(YEARS, fill_value=0)
    by_prov = season.groupby(["adm1_name", "year"])["n_fire"].sum().unstack(fill_value=0).reindex(columns=YEARS, fill_value=0)

    def daily(y: int) -> list[int]:
        d = season[season["year"] == y].groupby("day")["n_fire"].sum()
        days = pd.date_range(f"{y}-{SEASON[0]}", f"{y}-{SEASON[1]}")
        return [int(v) for v in d.reindex(days, fill_value=0).values]

    def peak_week(y: int) -> dict:
        """The seven days of the window with the most detections: their first day and their count."""
        d = pd.Series(daily(y), index=pd.date_range(f"{y}-{SEASON[0]}", f"{y}-{SEASON[1]}"))
        r = d.rolling(7).sum().dropna()
        end = r.idxmax()
        return {"from": (end - pd.Timedelta(days=6)).strftime("%Y-%m-%d"), "to": end.strftime("%Y-%m-%d"), "detections": int(r.max())}

    # where 2026 burned: the share of its season's detections in the cells that burned most in 2015 and 2019 together
    past = season[season["year"].isin([2015, 2019])].groupby("cell")["n_fire"].sum()
    top = set(past.sort_values(ascending=False).index[: max(1, int(round(len(past) * 0.10)))])
    s26 = season[season["year"] == 2026]
    share_top = float(s26[s26["cell"].isin(top)]["n_fire"].sum() / s26["n_fire"].sum())
    share_new = float(s26[~s26["cell"].isin(set(past.index))]["n_fire"].sum() / s26["n_fire"].sum())

    n34 = nino34_weekly()
    before = n34[n34["week"].dt.year < 2026]
    rec_before = before.loc[before["nino34_anom"].idxmax()]
    y26 = n34[n34["week"].dt.year == 2026]
    peak26 = y26.loc[y26["nino34_anom"].idxmax()]

    out = {
        "as_of": latest.strftime("%Y-%m-%d"), "record_from": rec["day"].min().strftime("%Y-%m-%d"),
        "season_window": {"from": SEASON[0], "to": SEASON[1]},
        "study_area": {"land_cells": int(len(cells)), "peat_cells": int(cells["peat"].sum()), "west": WEST, "east": EAST},
        "live_feed": {"rows": live_raw, "removed": live_removed, "from": (last_hist + pd.Timedelta(days=1)).strftime("%Y-%m-%d")},
        "season_by_year": {str(y): int(v) for y, v in by_year.items()},
        "season_by_province": {p: {str(y): int(v) for y, v in r.items()} for p, r in by_prov.iterrows()},
        "daily": {"2015": daily(2015), "2026": daily(2026)},
        "peak_week": {str(y): peak_week(y) for y in (2015, 2019, 2023, 2026)},
        "repeat_2026": {"share_in_top_tenth_2015_2019_cells": round(share_top, 4), "top_cells": len(top),
                        "share_in_cells_without_2015_2019_fire": round(share_new, 4)},
        "nino34": {"peak_2026": {"week": peak26["week"].strftime("%Y-%m-%d"), "anom": float(peak26["nino34_anom"])},
                   "record_before_2026": {"week": rec_before["week"].strftime("%Y-%m-%d"), "anom": float(rec_before["nino34_anom"])},
                   "source": "NOAA CPC weekly OISST indices (wksst9120.for)"},
        "sources": {"fires": "NASA FIRMS, VIIRS Suomi NPP 375 m (standard and near-real-time), cleaned by the case's rules"},
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(out, indent=1))
    # the hero's replay: every square's detections each day of the 2015 and 2026 seasons, sparse
    sq = cells.set_index("cell")[["clat", "clon"]]
    hero = {"window": out["season_window"], "cells": [], "days": {}}
    index = {}
    for y in (2015, 2026):
        d = season[season["year"] == y].groupby(["day", "cell"])["n_fire"].sum().reset_index()
        d["i"] = (d["day"] - pd.Timestamp(f"{y}-{SEASON[0]}")).dt.days
        rows = []
        for r in d.itertuples(index=False):
            if r.cell not in index:
                index[r.cell] = len(hero["cells"])
                hero["cells"].append([float(sq.loc[r.cell, "clat"]), float(sq.loc[r.cell, "clon"])])
            rows.append([int(r.i), index[r.cell], int(r.n_fire)])
        hero["days"][str(y)] = rows
    pub = CASE / "web" / "public" / "data"
    pub.mkdir(parents=True, exist_ok=True)
    (pub / "season_cells.json").write_text(json.dumps(hero, separators=(",", ":")))
    top3 = sorted(((y, v) for y, v in out["season_by_year"].items()), key=lambda x: -x[1])[:4]
    print(f"season.json: record {out['record_from']} to {out['as_of']}; land cells {out['study_area']['land_cells']}, "
          f"peat {out['study_area']['peat_cells']}; 1 Aug-16 Oct: {top3}; 2026 repeat share {share_top:.3f}; "
          f"Niño 3.4 2026 peak {peak26['nino34_anom']} ({out['nino34']['peak_2026']['week']}), "
          f"record before {rec_before['nino34_anom']} ({out['nino34']['record_before_2026']['week']})")


if __name__ == "__main__":
    main()
