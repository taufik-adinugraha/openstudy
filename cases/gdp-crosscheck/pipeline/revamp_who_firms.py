"""M-14: VIIRS 375 m heat detections in each nickel park's area, count and summed FRP per year (NASA FIRMS).

Sources: S-NPP from 2012 and NOAA-20 reported from 2020, as the spec says.
- The standard-processing archive comes from FIRMS's yearly country files for Indonesia
  (data/country/viirs-snpp/<year>/viirs-snpp_<year>_Indonesia.csv; NOAA-20 under viirs-jpss1). Each file is read,
  filtered to the four areas, and deleted.
- Days after the last yearly file come from the FIRMS area API: the archive (VIIRS_<sat>_SP) to its last day, then
  near-real-time (VIIRS_<sat>_NRT), in 5-day windows (the API's maximum; a request covers DATE to DATE + days - 1,
  checked), over the bounding box of the four areas, with FIRMS_MAP_KEY from .env.
A detection is kept when it falls inside a park's area (OSM outline + 5 km). Every detection counts (no confidence or
type filter: the spec names none); FIRMS's "type" field (archive only) is kept, so static industrial sources can be
told apart.

Writes data/revamp/raw/who/firms/detections_in_areas.csv and fetch_log.json; raw yearly files are deleted.
"""

from __future__ import annotations

import io
import json
import sys
import time
from datetime import date, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import pandas as pd
import requests
import shapely
from shapely.geometry import shape

import revamp_who_common as C

API = "https://firms.modaps.eosdis.nasa.gov/api"
COUNTRY = "https://firms.modaps.eosdis.nasa.gov/data/country/{name}/{year}/{name}_{year}_Indonesia.csv"
OUT = C.RAW / "firms"
SATS = {"SNPP": ("viirs-snpp", 2012), "NOAA20": ("viirs-jpss1", 2020)}
END = date(2026, 10, 25)
WINDOW = 5


def in_areas(df: pd.DataFrame, areas: dict, fam: str, src: str) -> list[pd.DataFrame]:
    out = []
    if df.empty:
        return out
    pts = shapely.points(df.longitude.to_numpy(), df.latitude.to_numpy())
    for park, geom in areas.items():
        inside = shapely.contains(geom, pts)
        if inside.any():
            sub = df[inside].copy()
            sub["park"], sub["family"], sub["source"] = park, fam, src
            out.append(sub)
    return out


def yearly(name: str, year: int) -> pd.DataFrame | None:
    """The year's Indonesia file, or the cached in-area rows of an earlier pass (marked by `cached_in_areas`)."""
    cache = OUT / "yearly_in_areas" / f"{name}_{year}.csv"
    if cache.exists():
        df = pd.read_csv(cache, low_memory=False)
        df.attrs["cached_in_areas"] = True
        return df
    url = COUNTRY.format(name=name, year=year)
    dest = OUT / "tmp" / f"{name}_{year}_Indonesia.csv"
    dest.parent.mkdir(parents=True, exist_ok=True)
    for k in range(4):
        try:
            with requests.get(url, stream=True, timeout=600) as r:
                if r.status_code == 404:
                    return None
                r.raise_for_status()
                with open(dest, "wb") as fh:
                    for chunk in r.iter_content(1 << 20):
                        fh.write(chunk)
            break
        except requests.RequestException:
            time.sleep(10 * (k + 1))
    else:
        raise RuntimeError(f"failed {url}")
    df = pd.read_csv(dest, low_memory=False)
    dest.unlink()
    return df


def nrt(key: str, src: str, box: str, start: date, days: int) -> pd.DataFrame:
    dest = OUT / src / f"{start.isoformat()}_{days}d.csv"
    if not dest.exists():
        url = f"{API}/area/csv/{key}/{src}/{box}/{days}/{start.isoformat()}"
        for k in range(6):
            r = requests.get(url, timeout=300)
            if r.status_code == 200 and not r.text.startswith("Invalid") and "Exceeding" not in r.text[:200]:
                break
            time.sleep(60 if "Exceeding" in r.text[:200] else 10 * (k + 1))
        else:
            raise RuntimeError(f"gave up {src} {start}")
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(r.text)
    t = dest.read_text()
    return pd.read_csv(io.StringIO(t)) if t.strip() and "," in t.splitlines()[0] else pd.DataFrame()


def main() -> None:
    key = C.env("FIRMS_MAP_KEY")
    gj = json.loads((C.WHO / "parks_outlines.geojson").read_text())
    areas = {f["properties"]["park"]: shape(f["geometry"]) for f in gj["features"] if f["properties"]["kind"] == "area"}
    b = shapely.union_all(list(areas.values())).bounds
    box = ",".join(f"{v:.3f}" for v in (b[0] - 0.01, b[1] - 0.01, b[2] + 0.01, b[3] + 0.01))
    rows, log = [], {}
    for fam, (name, first) in SATS.items():
        last_day, files = None, []
        for year in range(first, END.year + 1):
            df = yearly(name, year)
            if df is None:
                files.append({"year": year, "status": "no file"})
                continue
            days = pd.to_datetime(df.acq_date)
            last_day = max(last_day or date.min, date(year, 12, 31) if df.attrs.get("cached_in_areas") else days.max().date())
            files.append({"year": year, "url": COUNTRY.format(name=name, year=year),
                          **({"cached_in_area_rows": int(len(df))} if df.attrs.get("cached_in_areas") else
                             {"rows_indonesia": int(len(df)), "first": str(days.min().date()), "last": str(days.max().date())})})
            if df.attrs.get("cached_in_areas"):
                rows.append(df)
            else:
                got = in_areas(df, areas, fam, f"{name} yearly country file")
                rows += got
                cache = OUT / "yearly_in_areas" / f"{name}_{year}.csv"
                cache.parent.mkdir(parents=True, exist_ok=True)
                (pd.concat(got) if got else df.iloc[0:0]).to_csv(cache, index=False)
            print(fam, year, len(df), "rows; through", last_day, flush=True)
        avail = pd.read_csv(io.StringIO(requests.get(f"{API}/data_availability/csv/{key}/all", timeout=120).text))
        sp_end = date.fromisoformat(str(avail.set_index("data_id").loc[f"VIIRS_{fam}_SP", "max_date"])[:10])
        windows, d = {"SP": 0, "NRT": 0}, (last_day or date(first, 1, 1)) + timedelta(days=1)
        while d <= END:                      # archive API to its last day, near-real-time after it
            kind = "SP" if d <= sp_end else "NRT"
            stop = sp_end if kind == "SP" else END
            n = min(WINDOW, (stop - d).days + 1)
            src = f"VIIRS_{fam}_{kind}"
            rows += in_areas(nrt(key, src, box, d, n), areas, fam, src)
            d += timedelta(days=n)
            windows[kind] += 1
        log[fam] = {"yearly_files": files, "yearly_files_through": str(last_day), "api_sp_to": str(sp_end),
                    "api_windows": windows, "api_box_wsen": box, "end": str(END)}
        print(fam, "API windows:", windows, flush=True)
    det = pd.concat(rows) if rows else pd.DataFrame()
    det.to_csv(OUT / "detections_in_areas.csv", index=False)
    (OUT / "fetch_log.json").write_text(json.dumps({"families": log, "pulled_utc": C.now_utc()}, indent=1))
    try:
        (OUT / "tmp").rmdir()
    except OSError:
        pass
    print("detections in areas:", len(det))


if __name__ == "__main__":
    main()
