"""Daily ERA5 weather for DKI Jakarta (and the transport case's Suralaya-Cilegon box), by the spec's rules
(spec/revamp-2026-10.md, "Data, fixed now": weather).

ERA5 hourly single levels, area-weighted over the 0.25 degree cells that overlap each area, with the transport
case's reading and weights (cases/transport/pipeline/air_era5_fetch.py: nc_parts and weights are imported; the
reading below is its read_all, given a list of files, because this case's three extra files sit in another folder).
The DKI polygon is geoBoundaries gbOpen IDN ADM1 (build 12 Dec 2023, OpenStreetMap via Wambacher, ODbL 1.0, used
only to compute weights), at cases/transport/data/raw/air/boundary/geoBoundaries-IDN-ADM1.geojson.

Per day and area, written to data/revamp/weather/era5_daily.csv:
  - the transport case's fields: at 06 UTC (13 WIB) the 10 m wind (u10, v10, wind_speed, wind_from_deg, and the
    sector: 8 sectors of 45 degrees centred on north, 0=N ... 7=NW), boundary-layer height (blh) and solar
    radiation (ssr, the 05-06 UTC accumulation / 3,600 s, W/m2); rain24, the 24 hourly totals ending at 06 UTC
    (mm), only when all 24 are present;
  - A-2's fields: boundary-layer height at 18 UTC of the day before and 00, 06 and 12 UTC (01, 07, 13 and 19 WIB)
    as blh_01wib .. blh_19wib, their mean as mixing_depth (only when all four are present), and rain_wib, the 24
    hourly totals of the WIB calendar day (valid times 18 UTC the day before to 17 UTC; ERA5's precipitation at a
    valid time is the hour ending then), only when all 24 are present.
Files that have not arrived are listed in era5_daily_info.json; their days are simply missing.

    uv run --no-project --python 3.12 --with pandas --with numpy --with netCDF4 --with shapely \
        python pipeline/revamp_weather.py
"""

from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

CASE = Path(__file__).resolve().parents[1]
REPO = CASE.parents[1]
TRANSPORT = REPO / "cases" / "transport" / "pipeline"
OWN_ERA5 = CASE / "data" / "revamp" / "raw" / "era5"
OUT = CASE / "data" / "revamp" / "weather"
TRANSPORT_FILES = ["all_a.nc", "rain_2018_2019.nc", "rain_2020_2021.nc", "rain_2022_2023.nc", "rain_2024_2025.nc"]
OWN_FILES = ["aq_a_2016_2018.nc", "aq_rain_2016_2017.nc", "aq_blh4_2016_2025.nc"]
FIRST, LAST = "2016-12-01", "2025-12-31"                    # the spec's fetched period


def transport():
    """The transport case's ERA5 module (its air_common sets the folders and the boundary path)."""
    if str(TRANSPORT) not in sys.path:
        sys.path.insert(0, str(TRANSPORT))
    import air_era5_fetch as T
    return T


def expected_files() -> dict[str, Path]:
    T = transport()
    out = {f"transport:{f}": T.OUT / f for f in TRANSPORT_FILES}
    out.update({f"air-quality:{f}": OWN_ERA5 / f for f in OWN_FILES})
    return out


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def read_files(paths: list[Path]) -> pd.DataFrame:
    """The transport case's read_all, for an explicit list of files: long table ts, lat, lon, var, value."""
    import netCDF4
    T = transport()
    frames = []
    for f in paths:
        for _name, blob in T.nc_parts(f):
            ds = netCDF4.Dataset("inmem", memory=blob)
            tname = "valid_time" if "valid_time" in ds.variables else "time"
            t = netCDF4.num2date(ds[tname][:], ds[tname].units, only_use_cftime_datetimes=False)
            t = pd.to_datetime([str(x) for x in t], utc=True)
            lat = np.asarray(ds["latitude"][:])
            lon = np.asarray(ds["longitude"][:])
            for v in ("u10", "v10", "blh", "ssrd", "tp"):
                if v not in ds.variables:
                    continue
                a = np.ma.filled(ds[v][:].astype("float64"), np.nan)
                if a.ndim == 4:          # (time, expver, lat, lon): one of the two is filled per time
                    with np.errstate(all="ignore"):
                        a = np.nanmean(a, axis=1)
                ii, jj = np.meshgrid(range(len(lat)), range(len(lon)), indexing="ij")
                frames.append(pd.DataFrame({
                    "ts": np.repeat(t, len(lat) * len(lon)),
                    "lat": np.tile(lat[ii.ravel()], len(t)),
                    "lon": np.tile(lon[jj.ravel()], len(t)),
                    "var": v,
                    "value": a.reshape(len(t), -1).ravel()}))
            ds.close()
    return pd.concat(frames, ignore_index=True)


def area_series(raw: pd.DataFrame, wts: dict) -> pd.DataFrame:
    """Hourly area means (columns u10, v10, blh, ssrd, tp), only where every cell of the area is present."""
    wdf = pd.DataFrame([(la, lo, wt) for (la, lo), wt in wts.items()], columns=["lat", "lon", "w"])
    sub = raw.merge(wdf, on=["lat", "lon"], how="inner")
    sub["wv"] = sub["w"] * sub["value"]
    g = sub.groupby(["var", "ts"], observed=True).agg(wv=("wv", "sum"), w=("w", "sum")).reset_index()
    g = g[g["w"] > 0.999]
    g["value"] = g["wv"] / g["w"]
    return g.pivot(index="ts", columns="var", values="value").sort_index()


def daily_rows(piv: pd.DataFrame, area: str) -> pd.DataFrame:
    days = pd.date_range(FIRST, LAST, freq="D", tz="UTC")
    col = lambda c: piv[c].dropna() if c in piv.columns else pd.Series(dtype=float)   # noqa: E731
    at = lambda s, ts: s.reindex(ts).to_numpy(dtype=float)                              # noqa: E731
    h = pd.Timedelta(hours=1)
    six = days + 6 * h
    out = pd.DataFrame({"date": days.strftime("%Y-%m-%d"), "area": area})
    u, v, b6, sw = at(col("u10"), six), at(col("v10"), six), at(col("blh"), six), at(col("ssrd"), six)
    ok = np.isfinite(u) & np.isfinite(v) & np.isfinite(b6) & np.isfinite(sw)
    frm = (np.degrees(np.arctan2(-u, -v)) + 360.0) % 360.0                   # direction the wind blows from
    out["u10"], out["v10"] = np.where(ok, u, np.nan), np.where(ok, v, np.nan)
    out["wind_speed"] = np.where(ok, np.hypot(u, v), np.nan)
    out["wind_from_deg"] = np.where(ok, frm, np.nan)
    out["sector"] = pd.array(np.where(ok, ((frm + 22.5) % 360) // 45, np.nan), dtype="Int64")
    out["blh"] = np.where(ok, b6, np.nan)
    out["ssr"] = np.where(ok, sw / 3600.0, np.nan)
    # rain: tp at valid time t is the hour ending at t; a 24 h sum ending at t needs all 24 hours
    tp = col("tp") * 1000.0                                                   # m -> mm
    rsum, rcnt = tp.rolling("24h").sum(), tp.rolling("24h").count()
    r24 = np.where(at(rcnt, six) == 24, at(rsum, six), np.nan)
    end_wib = days + 17 * h                                                   # 24:00 WIB of the day
    rwib = np.where(at(rcnt, end_wib) == 24, at(rsum, end_wib), np.nan)
    out["rain24"], out["rain_wib"] = r24, rwib
    blh = col("blh")
    four = np.column_stack([at(blh, days - 6 * h), at(blh, days), at(blh, six), at(blh, days + 12 * h)])
    for i, name in enumerate(("blh_01wib", "blh_07wib", "blh_13wib", "blh_19wib")):
        out[name] = four[:, i]
    out["mixing_depth"] = np.where(np.isfinite(four).all(axis=1), four.mean(axis=1), np.nan)
    return out


def build() -> dict:
    """Write era5_daily.csv from the files on disk; returns what was used and what is missing."""
    T = transport()
    files = expected_files()
    have = {k: p for k, p in files.items() if p.exists()}
    info = {"missing_files": sorted(k for k in files if k not in have),
            "files": {k: {"path": str(p.relative_to(REPO)), "sha256": sha256(p)} for k, p in have.items()}}
    boundary = T.C.RAW / "boundary" / "geoBoundaries-IDN-ADM1.geojson"
    info["boundary"] = {"path": str(boundary.relative_to(REPO)), "sha256": sha256(boundary) if boundary.exists()
                        else None}
    if not have or not boundary.exists():
        info["status"] = "no input"
        return info
    raw = read_files(sorted(have.values()))
    raw["lat"] = raw["lat"].round(2)
    raw["lon"] = raw["lon"].round(2)
    raw = raw.dropna(subset=["value"]).drop_duplicates(["ts", "lat", "lon", "var"])
    W = T.weights()
    out = pd.concat([daily_rows(area_series(raw, W[a]), a) for a in W], ignore_index=True)
    OUT.mkdir(parents=True, exist_ok=True)
    out.to_csv(OUT / "era5_daily.csv", index=False, float_format="%.6g")
    cov = {}
    for a in W:
        s = out[out["area"] == a]
        cov[a] = {"cells": {f"{k[0]},{k[1]}": round(v, 4) for k, v in W[a].items()},
                  "days": int(len(s)),
                  "days_with_06utc_fields": int(s["blh"].notna().sum()),
                  "days_with_rain24": int(s["rain24"].notna().sum()),
                  "days_with_rain_wib": int(s["rain_wib"].notna().sum()),
                  "days_with_mixing_depth": int(s["mixing_depth"].notna().sum())}
    info["coverage"] = cov
    info["status"] = "complete" if not info["missing_files"] else "partial"
    (OUT / "era5_daily_info.json").write_text(json.dumps(info, indent=1))
    return info


if __name__ == "__main__":
    print(json.dumps(build(), indent=1))
