"""ERA5 hourly single levels (Copernicus CDS) for Jakarta and the control box.

Two kinds of request over the area in air_common.ERA5_AREA:
  a) 10 m u and v wind, boundary-layer height, surface solar radiation
     downwards at 06 UTC (13:00 WIB, beside the satellite's overpass);
  b) total precipitation at every hour, for the rain of the previous 24 hours.
Raw NetCDF goes to data/raw/air/era5/ (resumable: an existing file is skipped).
`--daily` writes data/work/air/era5_daily.csv with, for each day and area
(dki, control), the area-weighted means described in air_common.
"""

from __future__ import annotations

import argparse
import json
import zipfile
from datetime import date

import numpy as np
import pandas as pd

import air_common as C

OUT = C.RAW / "era5"
DATASET = "reanalysis-era5-single-levels"
FIRST = date(2018, 12, 1)
LAST = date(2026, 10, 12)        # last TROPOMI day listed when this was written


def months_of(year: int) -> list[str]:
    lo = 12 if year == FIRST.year else 1
    hi = LAST.month if year == LAST.year else 12
    return [f"{m:02d}" for m in range(lo, hi + 1)]


VARS_A = ["10m_u_component_of_wind", "10m_v_component_of_wind",
          "boundary_layer_height", "surface_solar_radiation_downwards"]


def all_requests():
    """06 UTC fields and hourly rain, for 2018-2025 and for 2026 to the last TROPOMI day,
    sent one at a time (the CDS account, shared by several tracks, holds one queued
    request at a time). 2018-2025 includes Jan-Nov 2018, which is unused. Each request
    stays under the CDS size limit (121,000 on 26 Oct 2026, six for each hourly field of
    one variable), so hourly rain goes two years at a time and 2026 in three parts."""
    days = [f"{d:02d}" for d in range(1, 32)]
    months = [f"{m:02d}" for m in range(1, 13)]
    base = {"product_type": ["reanalysis"], "area": C.ERA5_AREA, "data_format": "netcdf",
            "download_format": "unarchived"}
    yrs = [str(y) for y in range(FIRST.year, LAST.year)]
    hours = [f"{h:02d}:00" for h in range(24)]
    allv = VARS_A + ["total_precipitation"]
    yr26 = [str(LAST.year)]
    return [
        ("all_a", dict(base, year=yrs, month=months, day=days, time=["06:00"], variable=VARS_A)),
        *[("rain_" + "_".join(yrs[i:i + 2]), dict(base, year=yrs[i:i + 2], month=months, day=days, time=hours,
                                                   variable=["total_precipitation"]))
          for i in range(0, len(yrs), 2)],
        # 2026 without any date after the last TROPOMI day (all five fields, every hour)
        ("2026_jan_may", dict(base, year=yr26, month=[f"{m:02d}" for m in range(1, 6)],
                              day=days, time=hours, variable=allv)),
        ("2026_jun_sep", dict(base, year=yr26, month=[f"{m:02d}" for m in range(6, LAST.month)],
                              day=days, time=hours, variable=allv)),
        ("2026_oct", dict(base, year=yr26, month=[f"{LAST.month:02d}"],
                          day=[f"{d:02d}" for d in range(1, LAST.day + 1)], time=hours, variable=allv)),
    ]


def same_request(a: dict, b: dict) -> bool:
    keys = ("variable", "year", "month", "day", "time", "area")
    norm = lambda x: sorted(map(str, x)) if isinstance(x, list) else [str(x)]
    return all(norm(a.get(k, [])) == norm(b.get(k, [])) for k in keys)


def fetch(in_flight: int = 1) -> None:
    """Keep up to `in_flight` requests queued at the CDS; download each when done
    (one download at a time). Job ids are kept in jobs.json, and requests of ours
    already queued at the CDS are re-attached rather than submitted twice."""
    import os
    import time

    from ecmwf.datastores import Client

    C.load_env()
    OUT.mkdir(parents=True, exist_ok=True)
    client = Client(url=os.environ["CDS_API_URL"], key=os.environ["CDS_API_KEY"])
    todo = [(tag, req) for tag, req in all_requests() if not (OUT / f"{tag}.nc").exists()]
    jf = OUT / "jobs.json"
    jobs = json.loads(jf.read_text()) if jf.exists() else {}
    # re-attach to requests of ours that are already waiting at the CDS
    try:
        listed = client.get_jobs(limit=50, status=["accepted", "running", "successful"])
        for rid in listed.request_ids:
            rem = client.get_remote(rid)
            req = rem.request
            for tag, mine in todo:
                if tag not in jobs and same_request(req, mine):
                    jobs[tag] = rid
                    print("re-attached", tag, flush=True)
    except Exception as exc:                                  # listing is a convenience only
        print("could not list jobs:", type(exc).__name__, str(exc)[:120], flush=True)
    # The account (shared by several tracks) holds one queued request at a time; a
    # request sent while another is queued is "rejected". So: submit only when the
    # account has nothing queued, and after each download wait 6 minutes so other
    # tracks can take the slot.
    fails: dict[str, int] = {}
    last_got = 0.0
    while todo:
        pending = [t for t, _ in todo if t in jobs]
        if not pending:
            if time.time() - last_got < 360:
                time.sleep(30)
                continue
            try:
                busy = client.get_jobs(limit=20, status=["accepted", "running"]).request_ids
            except Exception:                                  # noqa: BLE001
                busy = ["?"]
            if busy:
                time.sleep(120)
                continue
            tag, req = todo[0]
            jobs[tag] = client.submit(DATASET, req).request_id
            jf.write_text(json.dumps(jobs, indent=1))
            print(time.strftime("%H:%M:%S"), "submitted", tag, flush=True)
            time.sleep(30)
            continue
        tag = pending[0]
        try:
            rem = client.get_remote(jobs[tag])
            st = rem.status
        except Exception as exc:               # job no longer known to the CDS: submit again
            print(time.strftime("%H:%M:%S"), "  lookup failed", tag, type(exc).__name__, str(exc)[:120], flush=True)
            del jobs[tag]
            jf.write_text(json.dumps(jobs, indent=1))
            time.sleep(60)
            continue
        if st == "successful":
            tmp = OUT / f"{tag}.part"
            C.TRANSFER_FLAG.parent.mkdir(parents=True, exist_ok=True)
            C.TRANSFER_FLAG.touch()
            time.sleep(20)                     # let running satellite requests finish
            try:
                rem.download(str(tmp))
            except Exception as exc:           # result expired or transfer broke: submit again
                print(time.strftime("%H:%M:%S"), "  download failed", tag, type(exc).__name__, str(exc)[:120],
                      flush=True)
                del jobs[tag]
                jf.write_text(json.dumps(jobs, indent=1))
                time.sleep(60)
                continue
            finally:
                C.TRANSFER_FLAG.unlink(missing_ok=True)
            tmp.rename(OUT / f"{tag}.nc")
            print(time.strftime("%H:%M:%S"), "  got", tag, (OUT / f"{tag}.nc").stat().st_size, flush=True)
            todo = [(t, r) for t, r in todo if t != tag]
            del jobs[tag]
            jf.write_text(json.dumps(jobs, indent=1))
            last_got = time.time()
        elif st == "rejected":                 # the slot was taken in the meantime
            print(time.strftime("%H:%M:%S"), "  rejected (slot busy)", tag, flush=True)
            del jobs[tag]
            jf.write_text(json.dumps(jobs, indent=1))
            time.sleep(120)
        elif st in ("failed", "dismissed", "deleted"):
            fails[tag] = fails.get(tag, 0) + 1
            print(time.strftime("%H:%M:%S"), "  FAILED", tag, st, f"(attempt {fails[tag]})", flush=True)
            try:
                print("    ", str(rem.json.get("metadata", {}))[:400], flush=True)
            except Exception:                  # noqa: BLE001
                pass
            del jobs[tag]
            jf.write_text(json.dumps(jobs, indent=1))
            if fails[tag] >= 3:
                print("  giving up on", tag, flush=True)
                todo = [(t, r) for t, r in todo if t != tag]
            time.sleep(60)
        else:
            time.sleep(60)
    print("all ERA5 requests downloaded", flush=True)


def nc_parts(path):
    """CDS may ship a zip of NetCDF parts (instant and accumulated fields)."""
    if zipfile.is_zipfile(path):
        with zipfile.ZipFile(path) as z:
            return [(n, z.read(n)) for n in z.namelist() if n.endswith(".nc")]
    return [(path.name, path.read_bytes())]


def read_all() -> pd.DataFrame:
    import netCDF4

    frames = []
    for f in sorted(OUT.glob("*.nc")):
        for name, blob in nc_parts(f):
            ds = netCDF4.Dataset("inmem", memory=blob)
            tname = "valid_time" if "valid_time" in ds.variables else "time"
            t = netCDF4.num2date(ds[tname][:], ds[tname].units, only_use_cftime_datetimes=False)
            t = pd.to_datetime([str(x) for x in t], utc=True)
            lat = np.asarray(ds["latitude"][:])
            lon = np.asarray(ds["longitude"][:])
            for v in ("u10", "v10", "blh", "ssrd", "tp"):
                if v not in ds.variables:
                    continue
                a = np.ma.filled(ds[v][:].astype("float64"), np.nan)     # (time, lat, lon)
                if a.ndim == 4:          # (time, expver, lat, lon): one of the two is filled per time
                    with np.errstate(all="ignore"):
                        a = np.nanmean(a, axis=1)
                ii, jj = np.meshgrid(range(len(lat)), range(len(lon)), indexing="ij")
                df = pd.DataFrame({
                    "ts": np.repeat(t, len(lat) * len(lon)),
                    "lat": np.tile(lat[ii.ravel()], len(t)),
                    "lon": np.tile(lon[jj.ravel()], len(t)),
                    "var": v,
                    "value": a.reshape(len(t), -1).ravel()})
                frames.append(df)
            ds.close()
    return pd.concat(frames, ignore_index=True)


def weights() -> dict[str, dict[tuple[float, float], float]]:
    """Share of each area that falls in each 0.25 degree ERA5 cell."""
    from shapely.geometry import box, shape

    gj = json.loads((C.RAW / "boundary" / "geoBoundaries-IDN-ADM1.geojson").read_text())
    dki = [shape(f["geometry"]) for f in gj["features"] if f["properties"]["shapeISO"] == "ID-JK"][0]
    areas = {"dki": dki, "control": box(*C.CONTROL_BOX)}
    n, w, s, e = C.ERA5_AREA
    out = {}
    for k, geom in areas.items():
        wts = {}
        for la in np.arange(s, n + 1e-9, 0.25):
            for lo in np.arange(w, e + 1e-9, 0.25):
                cell = box(lo - 0.125, la - 0.125, lo + 0.125, la + 0.125)
                a = cell.intersection(geom).area
                if a > 0:
                    wts[(round(float(la), 2), round(float(lo), 2))] = a
        tot = sum(wts.values())
        out[k] = {kk: v / tot for kk, v in wts.items()}
    return out


def daily() -> None:
    raw = read_all()
    raw["lat"] = raw["lat"].round(2)
    raw["lon"] = raw["lon"].round(2)
    raw = raw.dropna(subset=["value"]).drop_duplicates(["ts", "lat", "lon", "var"])
    W = weights()
    rows = []
    for area, wts in W.items():
        wdf = pd.DataFrame([(la, lo, wt) for (la, lo), wt in wts.items()], columns=["lat", "lon", "w"])
        sub = raw.merge(wdf, on=["lat", "lon"], how="inner")
        sub["wv"] = sub["w"] * sub["value"]
        g = sub.groupby(["var", "ts"], observed=True).agg(wv=("wv", "sum"), w=("w", "sum")).reset_index()
        g = g[g["w"] > 0.999]                       # every cell of the area present
        g["value"] = g["wv"] / g["w"]
        piv = g.pivot(index="ts", columns="var", values="value").sort_index()
        # hourly rain: tp at valid hour t is the accumulation over the hour ending at t;
        # the 24-hour sum at 06 UTC covers (06 UTC the day before, 06 UTC]
        tp = piv["tp"].dropna() * 1000.0            # m -> mm
        rsum, rcnt = tp.rolling("24h").sum(), tp.rolling("24h").count()
        six = piv[piv.index.hour == 6].dropna(subset=["u10", "v10", "blh", "ssrd"])
        for ts, r in six.iterrows():
            rain = float(rsum.get(ts, np.nan)) if rcnt.get(ts, 0) == 24 else np.nan
            u, v = float(r["u10"]), float(r["v10"])
            spd = float(np.hypot(u, v))
            frm = (np.degrees(np.arctan2(-u, -v)) + 360.0) % 360.0      # direction the wind blows from
            sector = int(((frm + 22.5) % 360) // 45)                     # 0=N,1=NE,...,7=NW
            rows.append({"date": ts.date().isoformat(), "area": area, "u10": u, "v10": v,
                         "wind_speed": spd, "wind_from_deg": frm, "sector": sector,
                         "blh": float(r["blh"]), "ssr": float(r["ssrd"]) / 3600.0, "rain24": rain})
    df = pd.DataFrame(rows).sort_values(["area", "date"])
    C.WORK.mkdir(parents=True, exist_ok=True)
    df.to_csv(C.WORK / "era5_daily.csv", index=False)
    info = {a: {"cells": {f"{k[0]},{k[1]}": round(v, 4) for k, v in W[a].items()},
                "days": int((df["area"] == a).sum()),
                "first": df[df["area"] == a]["date"].min(), "last": df[df["area"] == a]["date"].max(),
                "rain_missing": int(df[(df["area"] == a)]["rain24"].isna().sum())} for a in W}
    (C.WORK / "era5_daily_info.json").write_text(json.dumps(info, indent=1))
    print(json.dumps(info, indent=1))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--daily", action="store_true")
    a = ap.parse_args()
    daily() if a.daily else fetch()
