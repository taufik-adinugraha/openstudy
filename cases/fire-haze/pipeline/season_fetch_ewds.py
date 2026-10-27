"""Season track: CEMS fire-danger data from the Copernicus EWDS store, reduced to compact tables.

    python season_fetch_ewds.py            # submit / poll / download / reduce until every job is done

Jobs (data_format netcdf, box N6 W95 S-9 E119):
  seasonal  cems-fire-seasonal, release 5 (SEAS5), drought_code; start months April-August, every year 1981-2026;
            the lead days whose valid dates fall in 1 Aug-31 Oct (92 days; SEPTEMBER is inside them). 1 deg grid,
            25 members to 2016 (re-forecasts), 51 after (live forecasts). Reduced to the member values averaged over
            the peat belt and the two AN-4a sub-regions (each peat cell takes its nearest valid 1 deg point, so a
            point counts once per peat cell mapped to it).
  hist8110  cems-fire-historical-v1, reanalysis, consolidated, 0.25 deg, drought_code, Aug-Oct 1981-2011.
  hist2026  cems-fire-historical-v1, reanalysis, INTERMEDIATE (the consolidated stream stops at July 2026),
            0.25 deg, drought_code and fine_fuel_moisture_code, 1 Jun-latest 2026.
Raw NetCDFs stay in data/raw/season/ewds/ until archived; job ids in data/season/ewds_jobs.json (resumable).
"""
from __future__ import annotations

import json
import os
import sys
import time
import urllib.error
import urllib.request
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import season_common as S  # noqa: E402

BASE = "https://ewds.climate.copernicus.eu/api/retrieve/v1"
LEDGER = S.WORK / "ewds_jobs.json"
RAWDIR = S.RAW / "ewds"
OUT_SEAS = S.WORK / "seasonal"            # one parquet per job
OUT_HIST = S.WORK / "hist"
AREA = [6, 95, -9, 119]
MAX_INFLIGHT = 1     # EWDS: 'request data sequentially'


def _h():
    return {"PRIVATE-TOKEN": S.env("CDS_API_KEY"), "Content-Type": "application/json"}


def _req(method, url, body=None, timeout=120):
    data = json.dumps(body).encode() if body is not None else None
    r = urllib.request.Request(url, data=data, headers=_h(), method=method)
    try:
        with urllib.request.urlopen(r, timeout=timeout) as f:
            txt = f.read().decode()
            return f.status, (json.loads(txt) if txt else {})
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode()[:500]


# The seasonal requests, in the order the pass marks need them. Measured 22 Oct 2026: EWDS runs one job of this
# account at a time (and queues at most one more per dataset). The April 1981-2003 NetCDF job (52,900 member-
# fields) took 106 minutes; the July 2017-2026 GRIB job (15,300 member-fields of live, 51-member forecasts) took 53.
# So: GRIB; the July start fetched for September only (all AN-1 and AN-2 need, every day); every 1 Aug-31 Oct
# request (AN-4a, and AN-1's June and August secondaries) for every 4th day from 1 Aug (1 Aug, 5 Aug, ..., 28 Oct:
# 23 days), the same days on the forecast and the observed side. Decided before any AN-4a value was computed.
# The June start (AN-4a's pass mark) first, then August (AN-1's secondary), then July, May, April (AN-4a, reported).
# The April 1981-2003 NetCDF part (every day) is kept and thinned the same way when used.
ASO_STEP = 4
REPORTED_STEP = ASO_STEP
SEAS_PLAN = [("sep", 7, range(2012, 2017), 1), ("sep", 7, range(2017, 2027), 1),
             ("aso", 6, range(2017, 2027), ASO_STEP), ("aso", 6, range(1981, 2017), ASO_STEP),
             ("aso", 8, range(2017, 2027), ASO_STEP), ("aso", 8, range(1981, 2017), ASO_STEP),
             ("aso", 7, range(2017, 2027), ASO_STEP), ("aso", 7, range(1981, 2017), ASO_STEP),
             ("aso", 5, range(2017, 2027), ASO_STEP), ("aso", 5, range(1981, 2017), ASO_STEP),
             ("aso", 4, range(2017, 2027), ASO_STEP), ("aso", 4, range(2004, 2017), ASO_STEP)]
SEAS_PLAN = SEAS_PLAN[: int(os.environ.get("SEASON_PLAN_MAX", str(len(SEAS_PLAN))))]


def seasonal_specs():
    out = []
    for win, sm, ys, step in SEAS_PLAN:
        first = date(2001, 9 if win == "sep" else 8, 1)
        n = 30 if win == "sep" else 92
        d0 = (first - date(2001, sm, 1)).days
        hours = [str(12 + 24 * d) for d in range(d0, d0 + n, step)]
        assert len(hours) * len(ys) <= 2150, (win, sm, ys)
        key = f"seas_{win}_m{sm:02d}_{ys[0]}_{ys[-1]}_s{step}"
        out.append(dict(key=key, kind="seasonal", dataset="cems-fire-seasonal", start_month=sm, lead0=d0,
                        dest=OUT_SEAS / f"{key}.parquet",
                        request={"variable": ["drought_code"], "release_version": "5",
                                 "year": [str(y) for y in ys], "month": [f"{sm:02d}"], "day": ["01"],
                                 "leadtime_hour": hours, "data_format": "grib", "area": AREA}))
    return out


def specs():
    out = []
    for ys in (range(1981, 1997), range(1997, 2012)):
        key = f"hist_dc_{ys[0]}_{ys[-1]}_augoct"
        out.append(dict(key=key, kind="hist", dataset="cems-fire-historical-v1", dest=OUT_HIST / f"{key}.parquet",
                        request={"product_type": ["reanalysis"], "variable": ["drought_code"],
                                 "dataset_type": "consolidated_dataset", "system_version": ["4_1"],
                                 "year": [str(y) for y in ys], "month": ["08", "09", "10"],
                                 "day": [f"{d:02d}" for d in range(1, 32)], "grid": "0.25/0.25",
                                 "area": AREA, "data_format": "netcdf"}))
    key = "hist_dcffmc_2026_intermediate"
    out.append(dict(key=key, kind="hist", dataset="cems-fire-historical-v1", dest=OUT_HIST / f"{key}.parquet",
                    request={"product_type": ["reanalysis"],
                             "variable": ["drought_code", "fine_fuel_moisture_code"],
                             "dataset_type": "intermediate_dataset", "system_version": ["4_1"],
                             "year": ["2026"], "month": ["06", "07", "08", "09", "10"],
                             "day": [f"{d:02d}" for d in range(1, 32)], "grid": "0.25/0.25",
                             "area": AREA, "data_format": "netcdf"}))
    # the 0.25 deg historical requests first (PR-1, PR-2, PR-4 and AN-3 need the 2026 intermediate stream), then
    # the seasonal requests in SEAS_PLAN order
    return out[::-1] + seasonal_specs()


def ledger():
    return json.loads(LEDGER.read_text()) if LEDGER.exists() else {}


def ledger_put(key, **kw):
    d = ledger()
    d[key] = {**d.get(key, {}), **kw}
    LEDGER.write_text(json.dumps(d, indent=1))


# ── reducers ──────────────────────────────────────────────────────────────────────────────────────────────
def _open(path: Path):
    import xarray as xr
    import zipfile
    with open(path, "rb") as fh:
        if fh.read(4) == b"GRIB":
            return xr.open_dataset(path, engine="cfgrib", decode_timedelta=True,
                                   backend_kwargs={"indexpath": ""})
    if zipfile.is_zipfile(path):
        out = path.with_suffix("")
        out.mkdir(exist_ok=True)
        with zipfile.ZipFile(path) as z:
            names = [n for n in z.namelist() if n.endswith(".nc")]
            for n in names:
                z.extract(n, out)
        dss = [xr.open_dataset(out / n, decode_timedelta=False) for n in names]
        return xr.merge(dss, compat="override", join="outer")
    return xr.open_dataset(path, decode_timedelta=False)


def region_weights(lat, lon, valid):
    """For each region, a weight per 1 deg point: the number of the region's peat cells mapped to it."""
    import numpy as np
    cells = S.study_cells()
    peat = cells[cells["peat"]]
    LA, LO = np.meshgrid(lat, lon, indexing="ij")
    vi = np.flatnonzero(valid.ravel())
    regions = {"peat_belt": peat, **{r: peat[peat["subregion"] == r] for r in S.SUBREGIONS}}
    W = {}
    for r, sub in regions.items():
        w = np.zeros(LA.size)
        d2 = ((sub["clat"].to_numpy()[:, None] - LA.ravel()[vi][None, :]) ** 2
              + (sub["clon"].to_numpy()[:, None] - LO.ravel()[vi][None, :]) ** 2)
        near = vi[np.argmin(d2, axis=1)]
        np.add.at(w, near, 1.0)
        W[r] = w.reshape(LA.shape)
    return W


def reduce_seasonal(spec, path: Path) -> None:
    import numpy as np
    import pandas as pd
    ds = _open(path)
    var = [v for v in ds.data_vars if ds[v].ndim >= 3][0]
    da = ds[var]
    if "time" not in da.dims:
        da = da.expand_dims("time")
    da = da.transpose("time", "number", "step", "latitude", "longitude")
    lat = ds["latitude"].values
    lon = ds["longitude"].values
    arr = da.values.astype("float32")                       # time, member, step, lat, lon
    valid = np.isfinite(arr).any(axis=(0, 1, 2))
    W = region_weights(lat, lon, valid)
    fin = np.isfinite(arr)
    arr = np.where(fin, arr, np.float32(0.0))
    times = pd.to_datetime(np.atleast_1d(ds["time"].values))
    steps_h = np.asarray(ds["step"].values, dtype="float64")
    if np.issubdtype(ds["step"].dtype, np.timedelta64):
        steps_h = ds["step"].values.astype("timedelta64[h]").astype("float64")
    lead = np.rint((steps_h - 12.0) / 24.0).astype(int)
    rows = []
    for r, w in W.items():
        ww = (w / w.sum()).astype("float32")
        v = np.tensordot(arr, ww, axes=([3, 4], [0, 1]))
        cover = np.tensordot(fin.astype("float32"), ww, axes=([3, 4], [0, 1]))
        v = np.where(cover > 0.999, v, np.nan)              # a member/step with any mapped point missing is dropped
        for it, t0 in enumerate(times):
            for im in range(arr.shape[1]):
                if not np.isfinite(v[it, im]).any():
                    continue                                  # member absent in this year (25 vs 51)
                rows.append(pd.DataFrame({"year": t0.year, "start_month": spec["start_month"], "member": im,
                                          "lead_day": lead, "valid": t0.normalize() + pd.to_timedelta(lead, "D"),
                                          "region": r, "dc": v[it, im].astype("float32")}))
    out = pd.concat(rows, ignore_index=True)
    out = out[out["dc"].notna()]
    spec["dest"].parent.mkdir(parents=True, exist_ok=True)
    out.to_parquet(spec["dest"], index=False)
    S.log(f"  {spec['key']}: {len(out):,} rows; years {out.year.min()}-{out.year.max()}; members "
          f"{sorted(out.groupby('year').member.nunique().unique().tolist())}")


def reduce_hist(spec, path: Path) -> None:
    import numpy as np
    import pandas as pd
    ds = _open(path)
    ren = {}
    for a, b in (("valid_time", "t"), ("time", "t"), ("latitude", "lat"), ("longitude", "lon")):
        if a in ds.coords and b not in ds.coords:
            ren[a] = b
    ds = ds.rename(ren).drop_vars(["number", "expver", "surface"], errors="ignore")
    short = {"drtcode": "dc", "dc": "dc", "ffmcode": "ffmc", "ffmc": "ffmc"}
    cells = S.study_cells()
    keep = set(cells["cell"])
    out = []
    t = pd.to_datetime(ds["t"].values)
    for m in sorted(set(zip(t.year, t.month))):
        sub = ds.isel(t=np.flatnonzero((t.year == m[0]) & (t.month == m[1])))
        df = sub.to_dataframe().reset_index()
        df = df.rename(columns={k: v for k, v in short.items() if k in df.columns})
        ilat = np.rint(df["lat"].to_numpy() / 0.25).astype("int64")
        ilon = np.rint(df["lon"].to_numpy() / 0.25).astype("int64")
        df["cell"] = ilat * 100_000 + (ilon + 3600)
        df = df[df["cell"].isin(keep)]
        df["day"] = pd.to_datetime(df["t"]).dt.normalize()
        cols = [c for c in ("dc", "ffmc") if c in df.columns]
        out.append(df[["cell", "day"] + cols])
    g = pd.concat(out, ignore_index=True)
    for c in ("dc", "ffmc"):
        if c in g.columns:
            g[c] = g[c].astype("float32")
    spec["dest"].parent.mkdir(parents=True, exist_ok=True)
    g.to_parquet(spec["dest"], index=False)
    S.log(f"  {spec['key']}: {len(g):,} rows {g.day.min().date()}->{g.day.max().date()} cols {list(g.columns)}")


def run(max_hours: float = 8.0) -> None:
    RAWDIR.mkdir(parents=True, exist_ok=True)
    S.WORK.mkdir(parents=True, exist_ok=True)
    sp = specs()
    deadline = time.time() + max_hours * 3600
    while time.time() < deadline:
        todo = [s for s in sp if not s["dest"].exists()]
        if not todo:
            S.log("ewds: all jobs reduced")
            return
        L = ledger()
        inflight = [s for s in todo if L.get(s["key"], {}).get("status") in ("accepted", "running")]
        for s in todo:
            if len(inflight) >= MAX_INFLIGHT:
                break
            v = L.get(s["key"], {})
            if v.get("job_id") and v.get("status") in ("accepted", "running", "successful"):
                continue
            if v.get("status") in ("failed", "submit_failed") and time.time() - v.get("ts", 0) < 120:
                continue                                      # back off two minutes after a rejection
            same = [o for o in inflight if o["dataset"] == s["dataset"]]
            if len(same) >= 2 or any(L.get(o["key"], {}).get("status") == "accepted" for o in same):
                continue                                      # EWDS queues at most one more per dataset
            st, j = _req("POST", f"{BASE}/processes/{s['dataset']}/execution", {"inputs": s["request"]})
            if st >= 400 or not isinstance(j, dict):
                S.log(f"  submit {s['key']}: HTTP {st} {str(j)[:300]}")
                ledger_put(s["key"], status="submit_failed", ts=time.time())
                continue
            ledger_put(s["key"], job_id=j.get("jobID"), status="accepted", ts=time.time())
            inflight.append(s)
            S.log(f"  submitted {s['key']} -> {j.get('jobID')}")
        progressed = False
        for s in todo:
            v = ledger().get(s["key"], {})
            jid = v.get("job_id")
            if not jid:
                continue
            raw = RAWDIR / (f"{s['key']}.grib" if s["request"].get("data_format") == "grib" else f"{s['key']}.nc")
            if not raw.exists():
                st, j = _req("GET", f"{BASE}/jobs/{jid}")
                status = j.get("status") if isinstance(j, dict) else f"http{st}"
                if status in ("accepted", "running"):
                    ledger_put(s["key"], status=status)
                    continue
                if status != "successful":
                    S.log(f"  {s['key']}: job {status} — requeue")
                    ledger_put(s["key"], status="failed", job_id=None, ts=time.time())
                    continue
                st, res = _req("GET", f"{BASE}/jobs/{jid}/results")
                if not (isinstance(res, dict) and isinstance(res.get("asset"), dict)):
                    # a finished job whose result is gone (e.g. expired while the VM was off): submit it again
                    S.log(f"  {s['key']}: job {jid} result unavailable (HTTP {st}) — requeue")
                    ledger_put(s["key"], status="failed", job_id=None, ts=time.time())
                    continue
                href = res["asset"]["value"]["href"]
                tmp = raw.with_suffix(".part")
                urllib.request.urlretrieve(href, tmp)
                tmp.rename(raw)
                ledger_put(s["key"], status="successful", bytes=raw.stat().st_size)
                S.log(f"  downloaded {s['key']} ({raw.stat().st_size/1e6:.1f} MB)")
            try:
                (reduce_seasonal if s["kind"] == "seasonal" else reduce_hist)(s, raw)
                ledger_put(s["key"], status="reduced")
                _req("DELETE", f"{BASE}/jobs/{jid}")
                progressed = True
            except Exception as exc:                          # noqa: BLE001
                S.log(f"  reduce {s['key']} failed: {type(exc).__name__} {exc}")
                ledger_put(s["key"], status="reduce_failed")
                raise
        if not progressed:
            time.sleep(30)
    S.log("ewds: deadline reached; rerun to continue")


if __name__ == "__main__":
    run()
