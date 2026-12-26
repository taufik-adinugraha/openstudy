"""Access to every product the December VM run pulls (spec table "Products", "Operations: data, once").

Each reader returns time stamps (UTC) and fields over the requested area, or per-site daily records, plus a
provenance dict (granules or requests, versions, bytes). Keys are read from the repo's .env and never printed,
logged or written. One download at a time per host, never more than four at once overall (spec: Earthdata, S3 and
AERONET).

- MERRA-2 M2T1NXAER through Earthdata's cloud OPeNDAP, box subset; PM2.5 = DUSMASS25 + OCSMASS + BCSMASS +
  SSSMASS25 + SO4SMASS x 132.14/96.06 (no nitrate), kg/m3 -> ug/m3.
- CAMS-F: cams-global-atmospheric-composition-forecasts, particulate_matter_2.5um, type forecast, runs 00 and 12 UTC,
  leads 0-11 h (forecasts, not analyses), monthly requests to the Atmosphere Data Store.
- CAMS-R: cams-global-reanalysis-eac4, particulate_matter_2.5um, 3-hourly, yearly requests over the box and Crippa's
  domain.
- GEOS-CF: the anonymous S3 replay stores geos-cf-rpl.zarr (pm25_rh35_gcc) and geos-cf-v2-rpl.zarr (its total PM2.5
  at 35% humidity, name confirmed at the timing run).
- TROPOMI CO: the anonymous S3 bucket meeo-s5p, cloud-optimised CO column and qa_value files, read only in windows
  around the receptors; qa_value >= 0.5; RPRO to its end, OFFL after; versions recorded.
- VIIRS Deep Blue AERDB_L2_VIIRS_SNPP (LAADS), OMI OMAERUVd and TOMS TOMSEPL3 (GES DISC): granules from NASA's CMR,
  read near the receptors (or over the box for TOMS), then deleted.
"""
from __future__ import annotations

import io
import json
import math
import re
import time
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from urllib.parse import quote

import numpy as np

import hh_common as c

CMR = "https://cmr.earthdata.nasa.gov/search/granules.json"
MERRA2_COLL = "C1276812830-GES_DISC"
MERRA2_OPENDAP = "https://opendap.earthdata.nasa.gov/collections/{coll}/granules/{gran}.dap.nc4"
MERRA2_VARS = ("DUSMASS25", "OCSMASS", "BCSMASS", "SSSMASS25", "SO4SMASS")
ADS = "https://ads.atmosphere.copernicus.eu/api"
CAMSF = "cams-global-atmospheric-composition-forecasts"
CAMSR = "cams-global-reanalysis-eac4"
GEOSCF_STORES = {"v1": "s3://smce-geos-cf-public/geos-cf-rpl.zarr", "v2": "s3://smce-geos-cf-public/geos-cf-v2-rpl.zarr"}
MEEO = "https://meeo-s5p.s3.amazonaws.com"
VIIRS_DB = ("AERDB_L2_VIIRS_SNPP", "2")
VIIRS_AOD = "Aerosol_Optical_Thickness_550_Land_Ocean_Best_Estimate"
OMI = ("OMAERUVd", "003")
TOMS = ("TOMSEPL3", None)
MARGIN_DEG = 1.0                    # pulled around the box so every cell holding a box pixel is present


def earthdata_headers() -> dict:
    tok = c.env_value("EARTHDATA_TOKEN")
    if not tok:
        raise SystemExit("EARTHDATA_TOKEN is not set in the repo's .env")
    return {"Authorization": "Bearer " + tok, "User-Agent": c.UA}


def _secrets() -> tuple:
    return (c.env_value("EARTHDATA_TOKEN"), c.env_value("CDS_API_KEY"))


def cmr_granules(short_name: str, version: str | None, start: datetime, end: datetime, bbox=None) -> list[dict]:
    """Granule records (title, links, time) from NASA's CMR, paged."""
    out, page = [], 1
    while True:
        params = {"short_name": short_name, "temporal": f"{start:%Y-%m-%dT%H:%M:%SZ},{end:%Y-%m-%dT%H:%M:%SZ}",
                  "page_size": 2000, "page_num": page, "sort_key": "start_date"}
        if version:
            params["version"] = version
        if bbox:
            params["bounding_box"] = ",".join(str(v) for v in bbox)
        j = c.polite_get(CMR, params=params, min_interval=1.0).json()
        ent = j.get("feed", {}).get("entry", [])
        out += ent
        if len(ent) < 2000:
            return out
        page += 1


def data_link(entry: dict, ext=(".nc", ".nc4", ".he5", ".txt", ".hdf")) -> str | None:
    for l in entry.get("links", []):
        h = l.get("href", "")
        if h.startswith("https") and h.lower().endswith(ext) and "opendap" not in h:
            return h
    return None


# ════════════════════════════════════════════════════════════════════════════════════════════════════════════
# MERRA-2
# ════════════════════════════════════════════════════════════════════════════════════════════════════════════
def merra2_indices(area: dict) -> tuple[slice, slice]:
    """Index ranges on MERRA-2's 0.5 x 0.625 grid (lat -90..90, lon -180..179.375), with a margin."""
    i0 = int(math.floor((area["lat0"] - MARGIN_DEG + 90) / 0.5))
    i1 = int(math.ceil((area["lat1"] + MARGIN_DEG + 90) / 0.5))
    j0 = int(math.floor((area["lon0"] - MARGIN_DEG + 180) / 0.625))
    j1 = int(math.ceil((area["lon1"] + MARGIN_DEG + 180) / 0.625))
    return slice(max(i0, 0), min(i1, 360)), slice(max(j0, 0), min(j1, 575))


def merra2_day(day: date, area: dict = c.BOX) -> tuple[list[datetime], np.ndarray, np.ndarray, np.ndarray, dict]:
    import xarray as xr
    g = cmr_granules("M2T1NXAER", "5.12.4", datetime(day.year, day.month, day.day),
                     datetime(day.year, day.month, day.day, 23, 59, 59))
    if not g:
        raise FileNotFoundError(f"no M2T1NXAER granule for {day}")
    title = g[0]["title"]
    si, sj = merra2_indices(area)
    rng = lambda s: f"[{s.start}:1:{s.stop}]"
    ce = ";".join([f"/{v}[0:1:23]{rng(si)}{rng(sj)}" for v in MERRA2_VARS] +
                  [f"/lat{rng(si)}", f"/lon{rng(sj)}", "/time[0:1:23]"])
    url = MERRA2_OPENDAP.format(coll=MERRA2_COLL, gran=quote(title, safe=""))
    r = c.polite_get(url, params={"dap4.ce": ce}, headers=earthdata_headers(), secrets=_secrets(), timeout=600,
                     min_interval=0.5)
    ds = xr.open_dataset(io.BytesIO(r.content), engine="h5netcdf")
    pm = sum(ds[v].values for v in MERRA2_VARS[:4]) + ds["SO4SMASS"].values * c.MERRA2_SO4_TO_PM
    times = [datetime.combine(day, datetime.min.time()) + timedelta(minutes=30 + 60 * k) for k in range(pm.shape[0])]
    prov = {"granule": title, "bytes": len(r.content), "units": str(ds["DUSMASS25"].attrs.get("units")),
            "stream": title.split(":")[1].split(".")[0]}
    return times, pm * 1e9, ds["lat"].values, ds["lon"].values, prov


def merra2_last_day() -> date | None:
    """Where MERRA-2's coverage ends: the day of the latest M2T1NXAER granule in NASA's CMR."""
    j = c.polite_get(CMR, params={"short_name": "M2T1NXAER", "version": "5.12.4", "sort_key": "-start_date",
                                  "page_size": 1}, min_interval=1.0).json()
    ent = j.get("feed", {}).get("entry", [])
    return date.fromisoformat(ent[0]["time_start"][:10]) if ent else None


# ════════════════════════════════════════════════════════════════════════════════════════════════════════════
# The Atmosphere Data Store (CAMS-F, CAMS-R): submit, poll, download; job ids kept so nothing is resubmitted
# ════════════════════════════════════════════════════════════════════════════════════════════════════════════
class Ads:
    def __init__(self, ledger: Path):
        self.key = c.env_value("CDS_API_KEY")
        if not self.key:
            raise SystemExit("CDS_API_KEY is not set in the repo's .env")
        self.ledger = ledger

    def _req(self, method: str, path: str, body=None, timeout=120, tries=4):
        """One call to the ADS. A GET or DELETE whose connection drops is tried again, waiting 30, 60, then 90 s: on
        1 Dec 2026 one dropped status check ended the December run while its job was still being made. A POST is
        sent once, so a request is never submitted twice."""
        import requests
        url = path if path.startswith("http") else ADS + path
        c.allowed_url(url)
        n = tries if method in ("GET", "DELETE") else 1
        for attempt in range(n):
            try:
                return requests.request(method, url, timeout=timeout, json=body,
                                        headers={"PRIVATE-TOKEN": self.key, "User-Agent": c.UA})
            except (requests.ConnectionError, requests.Timeout) as e:
                if attempt == n - 1:
                    raise
                c.log(f"  ADS {method} lost its connection ({type(e).__name__}); trying again in {30 * (attempt + 1)} s")
                time.sleep(30 * (attempt + 1))

    def jobs(self) -> dict:
        return c.read_json(self.ledger, {})

    def put(self, key: str, **kw) -> None:
        j = self.jobs()
        j[key] = {**j.get(key, {}), **kw}
        c.write_json(self.ledger, j)

    def submit(self, key: str, dataset: str, request: dict, dest: Path, ahead: bool = False) -> str | None:
        """The request's job id: the recorded one, else a new job, submitted once. A job whose file was downloaded
        and has since been lost is asked for again. A request queued ahead that the ADS refuses is left for its
        turn (None); the request being waited for raises."""
        rec = self.jobs().get(key, {})
        if rec.get("job_id") and not (rec.get("status") == "downloaded" and not dest.exists()):
            return rec["job_id"]
        r = self._req("POST", f"/retrieve/v1/processes/{dataset}/execution", {"inputs": request})
        if r.status_code >= 400:
            if ahead:
                c.log(f"  ADS refused {key}, asked ahead (HTTP {r.status_code}); it is asked for again on its turn")
                return None
            raise RuntimeError(f"ADS refused {key}: HTTP {r.status_code} {r.text[:300]}")
        jid = r.json().get("jobID") or r.json().get("jobId")
        self.put(key, job_id=jid, dataset=dataset, request=request, submitted=c.utc_now(), status="submitted",
                 collected=None, bytes=None)
        return jid

    def status(self, jid: str) -> str:
        s = self._req("GET", f"/retrieve/v1/jobs/{jid}")
        return s.json().get("status") if s.status_code < 400 else ("gone" if s.status_code == 404 else "unknown")

    def collect(self, key: str, jid: str, dest: Path) -> Path:
        href = ((self._req("GET", f"/retrieve/v1/jobs/{jid}/results").json().get("asset") or {})
                .get("value") or {}).get("href")
        c.download(href, dest, timeout=3600)
        self.put(key, status="downloaded", bytes=dest.stat().st_size, collected=c.utc_now())
        try:
            self._req("DELETE", f"/retrieve/v1/jobs/{jid}", timeout=60)
        except Exception:  # noqa: BLE001 - freeing the slot is a courtesy
            pass
        return dest

    def get(self, key: str, dataset: str, request: dict, dest: Path, max_wait_s: int = 6 * 3600,
            ahead=()) -> Path:
        """Collect a request promptly (uncollected jobs expire): reuse a recorded job id, else submit once.

        `ahead` lists the requests that come next, as (key, dataset, request, dest). They are submitted now, so the
        ADS can work on them while this one waits (the owner, 2 Dec 2026: three at once), and each is downloaded as
        soon as it is ready and kept in its dest for its turn. Nothing is submitted twice; a problem with a request
        asked ahead is logged and left for its turn, where it is handled as before."""
        jid = None if dest.exists() else self.submit(key, dataset, request, dest)
        waiting = {}
        for k, dset, req, d in ahead:
            if not d.exists():
                j = self.submit(k, dset, req, d, ahead=True)
                if j:
                    waiting[k] = (j, d)
        if jid is None:
            return dest
        seen: dict = {}

        def note(k, st):
            if seen.get(k) != st:
                seen[k] = st
                c.log(f"  ADS {k}: {st}")

        t0 = time.time()
        while time.time() - t0 < max_wait_s:
            for k, (j, d) in list(waiting.items()):
                try:
                    st = self.status(j)
                    note(k, st)
                    if st == "successful":
                        self.collect(k, j, d)
                        del waiting[k]
                    elif st in ADS_ENDED:
                        self.put(k, job_id=None, status=st)
                        del waiting[k]
                except Exception as e:  # noqa: BLE001 - a request asked ahead never stops the one being waited for
                    c.log(f"  ADS {k} (asked ahead): {type(e).__name__}; tried again in a minute")
            st = self.status(jid)
            note(key, st)
            if st == "successful":
                return self.collect(key, jid, dest)
            if st in ADS_ENDED:
                self.put(key, job_id=None, status=st)
                raise RuntimeError(f"ADS job {key} ended {st}")
            time.sleep(60)
        raise TimeoutError(f"ADS job {key} still queued after {max_wait_s} s (job id kept; rerun to collect)")


ADS_ENDED = ("failed", "rejected", "dismissed", "gone")


def ads_area(area: dict) -> list[float]:
    """CDS order N, W, S, E with the margin."""
    return [area["lat1"] + MARGIN_DEG, area["lon0"] - MARGIN_DEG, area["lat0"] - MARGIN_DEG, area["lon1"] + MARGIN_DEG]


def camsf_request(days: list[date], area: dict = c.BOX) -> dict:
    return {"variable": ["particulate_matter_2.5um"], "date": f"{days[0]}/{days[-1]}", "time": ["00:00", "12:00"],
            "leadtime_hour": [str(h) for h in range(12)], "type": ["forecast"], "area": ads_area(area),
            "data_format": "netcdf"}


def camsr_request(days: list[date], area: dict = c.CAMSR_AREA) -> dict:
    return {"variable": ["particulate_matter_2.5um"], "date": f"{days[0]}/{days[-1]}",
            "time": [f"{h:02d}:00" for h in range(0, 24, 3)], "area": ads_area(area), "data_format": "netcdf"}


def read_cams(path: Path) -> tuple[list[datetime], np.ndarray, np.ndarray, np.ndarray, dict]:
    """Valid times (reference time + lead for the forecasts), fields in ug/m3, latitude, longitude."""
    import xarray as xr
    import zipfile
    paths = [path]
    if zipfile.is_zipfile(path):
        out = path.with_suffix("")
        out.mkdir(exist_ok=True)
        with zipfile.ZipFile(path) as z:
            z.extractall(out)
        paths = sorted(out.glob("*.nc"))
    ds = xr.open_mfdataset(paths, combine="by_coords") if len(paths) > 1 else xr.open_dataset(paths[0])
    var = next(v for v in ds.data_vars if v.startswith("pm2p5"))
    a = ds[var]
    if "forecast_period" in a.dims:
        ref = ds["forecast_reference_time"].values
        per = ds["forecast_period"].values
        steps, fields = [], []
        for i, r0 in enumerate(ref):
            for k, p in enumerate(per):
                lead = int(np.timedelta64(p, "h") / np.timedelta64(1, "h")) if np.issubdtype(np.asarray(p).dtype,
                                                                                            np.timedelta64) else int(p)
                if 0 <= lead <= 11:
                    t = (np.datetime64(r0, "s") + np.timedelta64(lead, "h")).astype(datetime)
                    steps.append(t)
                    fields.append(a.isel(forecast_reference_time=i, forecast_period=k).values)
        order = np.argsort(steps)
        times, arr = [steps[i] for i in order], np.stack([fields[i] for i in order])
    else:
        tname = "valid_time" if "valid_time" in a.dims else "time"
        times = [np.datetime64(t, "s").astype(datetime) for t in ds[tname].values]
        arr = a.values
    lat = ds["latitude"].values
    lon = ds["longitude"].values
    prov = {"variable": var, "units": str(a.attrs.get("units")), "steps": len(times)}
    return times, np.asarray(arr, float) * 1e9, lat, lon, prov


# ════════════════════════════════════════════════════════════════════════════════════════════════════════════
# GEOS-CF (anonymous S3 zarr)
# ════════════════════════════════════════════════════════════════════════════════════════════════════════════
def geoscf_open(version: str):
    import xarray as xr
    return xr.open_zarr(GEOSCF_STORES[version], storage_options={"anon": True}, consolidated=True)


def geoscf_slice(ds, var: str, start: datetime, end: datetime, area: dict = c.BOX):
    """Hourly fields over the area for the hours from start to end, found by the store's time labels.

    Both replay stores repeat blocks of their time axis (seen 1 December 2026: v1 holds hours of April 2024 to March
    2025 up to 13 times, v2 holds September 2025 twice), so a position on the axis is not an hour and the axis is not
    sorted. Every position whose label falls in the span is read, and each hour takes the value its copies hold: a copy
    without values (NaN, or the missing value 1e15) is passed over, and copies holding different values stop the run
    for an amendment."""
    tv = ds["time"].values
    pos = np.flatnonzero((tv >= np.datetime64(start)) & (tv <= np.datetime64(end)))
    labels = np.unique(tv[pos])
    k = np.searchsorted(labels, tv[pos])                             # each position's hour
    sub = ds[var].sel(lat=slice(area["lat0"] - MARGIN_DEG, area["lat1"] + MARGIN_DEG),
                      lon=slice(area["lon0"] - MARGIN_DEG, area["lon1"] + MARGIN_DEG))
    if "lev" in sub.dims:
        sub = sub.isel(lev=0)
    vals = np.full((len(labels), sub.sizes["lat"], sub.sizes["lon"]), np.nan)
    cuts = np.flatnonzero((np.diff(pos) != 1) | (np.diff(k) != 1)) + 1  # runs: consecutive positions and hours
    for run in np.split(np.arange(len(pos)), cuts):
        if not len(run):
            continue
        block = sub.isel(time=slice(int(pos[run[0]]), int(pos[run[-1]]) + 1)).load().values.astype(float)
        block[np.abs(block) > 1e14] = np.nan                         # missing_value 1e15
        have = vals[k[run[0]]:k[run[-1]] + 1]                        # a view: these hours so far
        both = np.isfinite(have) & np.isfinite(block)
        if not np.array_equal(have[both], block[both]):
            raise c.StopForAmendment(f"GEOS-CF {var}: two copies of the same hours hold different values "
                                     f"(hours from {str(labels[k[run[0]]])[:16]})")
        np.copyto(have, block, where=~np.isfinite(have))
    times = [np.datetime64(t, "s").astype(datetime) for t in labels]
    return times, vals, sub["lat"].values, sub["lon"].values, {"variable": var, "units": sub.attrs.get("units"),
                                                               "hours": int(len(labels)),
                                                               "positions_read": int(len(pos))}


def geoscf_last_time(ds, var: str) -> datetime | None:
    """The last hour with values (the time axis is allocated beyond the present): bisect over time chunks on one
    cell near Singapore. Positions are not hours (geoscf_slice), so the answer is the latest label up to the last
    position with values."""
    t = ds["time"].values
    cell = ds[var].sel(lat=1.25, lon=103.75, method="nearest")
    if "lev" in cell.dims:
        cell = cell.isel(lev=0)
    lo, hi = 0, len(t) - 1

    def has(i):
        v = float(cell.isel(time=i).load().values)
        return math.isfinite(v) and abs(v) < 1e14

    if not has(lo):
        return None
    while lo < hi:
        mid = (lo + hi + 1) // 2
        if has(mid):
            lo = mid
        else:
            hi = mid - 1
    return np.datetime64(t[:lo + 1].max(), "s").astype(datetime)


# ════════════════════════════════════════════════════════════════════════════════════════════════════════════
# TROPOMI CO (meeo-s5p, windows only)
# ════════════════════════════════════════════════════════════════════════════════════════════════════════════
def meeo_keys(stream: str, day: date) -> list[str]:
    import xml.etree.ElementTree as ET
    keys, token = [], None
    while True:
        params = {"list-type": "2", "prefix": f"COGT/{stream}/L2__CO____/{day:%Y/%m/%d}/"}
        if token:
            params["continuation-token"] = token
        root = ET.fromstring(c.polite_get(MEEO + "/", params=params, min_interval=0.3).content)
        ns = {"s": root.tag.split("}")[0].strip("{")}
        keys += [k.text for k in root.findall("s:Contents/s:Key", ns)]
        nt = root.find("s:NextContinuationToken", ns)
        if nt is None:
            return keys
        token = nt.text


def tropomi_orbits(day: date) -> tuple[str, list[tuple[str, str | None]]]:
    """(stream, [(CO column key, qa key)]): RPRO where it covers the day, OFFL after. The qa key is None where the
    bucket lists no qa file for the orbit (found 26 Dec 2026: one of the plan's 15,609 orbits, 05087 of 2018-10-06)."""
    for stream in ("RPRO", "OFFL"):
        ks = meeo_keys(stream, day)
        listed = set(ks)
        co = sorted(k for k in ks if k.endswith("carbonmonoxide_total_column_4326.tif"))
        if co:
            qa = [k.replace("carbonmonoxide_total_column_4326.tif", "qa_value_4326.tif") for k in co]
            return stream, [(k, q if q in listed else None) for k, q in zip(co, qa)]
    return "none", []


def processor_version(key: str) -> str:
    m = re.search(r"_(\d{2})_(\d{6})_\d{8}T\d{6}_PRODUCT", key)
    return m.group(2) if m else "unknown"


def window_mean(key_co: str, key_qa: str, lat: float, lon: float, radius_km: float, qa_min: float = 0.5):
    """Mean of valid pixels (qa >= 0.5) within radius_km of the point, read from a window of each COG."""
    import rasterio
    from rasterio.windows import from_bounds
    dlat = radius_km / 111.0
    dlon = radius_km / (111.0 * max(0.2, math.cos(math.radians(lat))))
    with rasterio.open(f"/vsicurl/{MEEO}/{key_co}") as co, rasterio.open(f"/vsicurl/{MEEO}/{key_qa}") as qa:
        b = co.bounds
        if lon + dlon < b.left or lon - dlon > b.right or lat + dlat < b.bottom or lat - dlat > b.top:
            return None
        w = from_bounds(lon - dlon, lat - dlat, lon + dlon, lat + dlat, co.transform)
        v = co.read(1, window=w, boundless=True, fill_value=np.nan).astype(float)
        q = qa.read(1, window=w, boundless=True, fill_value=0).astype(float)
        if co.nodata is not None:
            v[v == co.nodata] = np.nan
        q = q / 100.0 if np.nanmax(q) > 1.0 else q
        t = rasterio.windows.transform(w, co.transform)
        rows, cols = np.mgrid[0:v.shape[0], 0:v.shape[1]]
        xs, ys = rasterio.transform.xy(t, rows.ravel(), cols.ravel(), offset="center")
    from hh_measures import haversine_km
    d = haversine_km(lat, lon, np.asarray(ys), np.asarray(xs)).reshape(v.shape)
    ok = (d <= radius_km) & np.isfinite(v) & (q >= qa_min)
    return float(v[ok].mean()) if ok.any() else math.nan


def window_means(key_co: str, key_qa: str | None, sites: dict, radius_km: float, qa_min: float = 0.5,
                 no_qa: list | None = None) -> dict:
    """window_mean for every site ({name: (lon, lat)}) from one opening of the orbit's files: for each site the same
    bounds test, window, reads and mean as window_mean (kept as the reference; tests check the two agree bit for bit).
    Returns {name: None (outside the file), NaN (no valid pixel) or the mean}.

    The qa file is opened only when a site's disc holds a CO pixel: without one the answer is NaN whatever the qa says.
    An orbit with no qa file (key_qa None) gives NaN too, since no pixel can be shown to reach qa_min; the sites where
    it did hold CO pixels are added to `no_qa`, so a lost value is recorded and never silent."""
    import rasterio
    from rasterio.windows import from_bounds
    from hh_measures import haversine_km
    out, held = {}, {}
    with rasterio.Env(GDAL_HTTP_MAX_RETRY=4, GDAL_HTTP_RETRY_DELAY=5):       # a dropped or 5xx read is asked again
        with rasterio.open(f"/vsicurl/{MEEO}/{key_co}") as co:
            b = co.bounds
            for name, (lon, lat) in sites.items():
                dlat = radius_km / 111.0
                dlon = radius_km / (111.0 * max(0.2, math.cos(math.radians(lat))))
                if lon + dlon < b.left or lon - dlon > b.right or lat + dlat < b.bottom or lat - dlat > b.top:
                    out[name] = None
                    continue
                w = from_bounds(lon - dlon, lat - dlat, lon + dlon, lat + dlat, co.transform)
                v = co.read(1, window=w, boundless=True, fill_value=np.nan).astype(float)
                if co.nodata is not None:
                    v[v == co.nodata] = np.nan
                t = rasterio.windows.transform(w, co.transform)
                rows, cols = np.mgrid[0:v.shape[0], 0:v.shape[1]]
                xs, ys = rasterio.transform.xy(t, rows.ravel(), cols.ravel(), offset="center")
                d = haversine_km(lat, lon, np.asarray(ys), np.asarray(xs)).reshape(v.shape)
                near = (d <= radius_km) & np.isfinite(v)
                out[name] = math.nan
                if near.any():
                    held[name] = (w, v, near)
        if held and key_qa is None:
            if no_qa is not None:
                no_qa += list(held)
        elif held:
            with rasterio.open(f"/vsicurl/{MEEO}/{key_qa}") as qa:
                for name, (w, v, near) in held.items():
                    q = qa.read(1, window=w, boundless=True, fill_value=0).astype(float)
                    q = q / 100.0 if np.nanmax(q) > 1.0 else q
                    ok = near & (q >= qa_min)
                    if ok.any():
                        out[name] = float(v[ok].mean())
    return out


# ════════════════════════════════════════════════════════════════════════════════════════════════════════════
# VIIRS Deep Blue, OMI, TOMS (NASA granules)
# ════════════════════════════════════════════════════════════════════════════════════════════════════════════
def viirs_site_day(day: date, site: tuple[float, float], tmp: Path, radius_km: float = 25.0) -> dict:
    """Overpass: a granule pixel within 25 km of the site; valid: a non-fill best-estimate AOD there."""
    import netCDF4
    from hh_measures import haversine_km
    lon, lat = site
    g = cmr_granules(*VIIRS_DB, datetime(day.year, day.month, day.day) - timedelta(hours=9),
                     datetime(day.year, day.month, day.day, 23, 59) - timedelta(hours=7),
                     bbox=(lon - 0.3, lat - 0.3, lon + 0.3, lat + 0.3))
    out = {"overpass": False, "valid": False, "granules": []}
    for e in g:
        url = data_link(e)
        if not url:
            continue
        dest = tmp / Path(url).name
        c.download(url, dest, headers=earthdata_headers(), secrets=_secrets(), min_interval=0.5)
        try:
            with netCDF4.Dataset(dest) as nc:
                la, lo = nc["Latitude"][:].filled(np.nan), nc["Longitude"][:].filled(np.nan)
                aod = nc[VIIRS_AOD][:]
                near = haversine_km(lat, lon, la, lo) <= radius_km
                if near.any():
                    out["overpass"] = True
                    vals = np.ma.masked_invalid(aod)[near]
                    out["valid"] |= bool(np.ma.count(vals))
                out["granules"].append({"name": dest.name, "bytes": dest.stat().st_size,
                                        "sha256": c.sha256_file(dest)})
        finally:
            dest.unlink(missing_ok=True)
    return out


def viirs_day(day: date, sites: dict, tmp: Path, radius_km: float = 25.0) -> dict:
    """viirs_site_day for every site ({name: (lon, lat)}) of a day, downloading each granule once. Each site keeps its
    own granule search (the same CMR query, so the same granules in the same order) and the same per-granule test;
    only the downloads are shared. viirs_site_day stays as the reference (tests check the two agree exactly)."""
    import netCDF4
    from hh_measures import haversine_km
    urls = {}
    for name, (lon, lat) in sites.items():
        g = cmr_granules(*VIIRS_DB, datetime(day.year, day.month, day.day) - timedelta(hours=9),
                         datetime(day.year, day.month, day.day, 23, 59) - timedelta(hours=7),
                         bbox=(lon - 0.3, lat - 0.3, lon + 0.3, lat + 0.3))
        urls[name] = [u for u in (data_link(e) for e in g) if u]
    read = {}                                                  # url: (file record, {site: (overpass, valid)})
    for url in dict.fromkeys(u for us in urls.values() for u in us):
        dest = tmp / Path(url).name
        c.download(url, dest, headers=earthdata_headers(), secrets=_secrets(), min_interval=0.5)
        try:
            with netCDF4.Dataset(dest) as nc:
                la, lo = nc["Latitude"][:].filled(np.nan), nc["Longitude"][:].filled(np.nan)
                aod = nc[VIIRS_AOD][:]
                found = {}
                for name, (lon, lat) in sites.items():
                    if url not in urls[name]:
                        continue
                    near = haversine_km(lat, lon, la, lo) <= radius_km
                    found[name] = (True, bool(np.ma.count(np.ma.masked_invalid(aod)[near]))) if near.any() \
                        else (False, False)
                read[url] = ({"name": dest.name, "bytes": dest.stat().st_size, "sha256": c.sha256_file(dest)}, found)
        finally:
            dest.unlink(missing_ok=True)
    out = {}
    for name in sites:
        o = {"overpass": False, "valid": False, "granules": []}
        for url in urls[name]:
            rec, found = read[url]
            near_any, valid = found[name]
            if near_any:
                o["overpass"] = True
                o["valid"] |= valid
            o["granules"].append(dict(rec))
        out[name] = o
    return out


def omi_day(day: date, sites: dict, tmp: Path, radius_km: float = 25.0) -> dict:
    """OMAERUVd (1 degree): a site has a valid retrieval when a grid cell within 25 km of it has a value."""
    import h5py
    g = cmr_granules(*OMI, datetime(day.year, day.month, day.day), datetime(day.year, day.month, day.day, 23, 59))
    if not g:
        return {s: None for s in sites}
    url = data_link(g[0])
    dest = tmp / Path(url).name
    c.download(url, dest, headers=earthdata_headers(), secrets=_secrets(), min_interval=0.5)
    out = {}
    try:
        with h5py.File(dest, "r") as f:
            ds = next(f[k] for k in _h5_paths(f) if k.endswith("UVAerosolIndex"))
            ai = ds[()].astype(float)
            fill = ds.attrs.get("_FillValue")
            if fill is not None:
                ai[ai == float(np.ravel(fill)[0])] = np.nan
        lats, lons = np.arange(-89.5, 90, 1.0), np.arange(-179.5, 180, 1.0)
        for s, (lon, lat) in sites.items():
            ok = False
            for i, la in enumerate(lats):
                for j, lo in enumerate(lons):
                    if abs(la - lat) <= 1.0 and abs(lo - lon) <= 1.0 and _rect_km(lat, lon, la, lo, 0.5) <= radius_km:
                        ok |= math.isfinite(ai[i, j])
            out[s] = ok
        out["_file"] = {"name": dest.name, "sha256": c.sha256_file(dest), "bytes": dest.stat().st_size}
    finally:
        dest.unlink(missing_ok=True)
    return out


def _h5_paths(f) -> list[str]:
    out = []
    f.visit(out.append)
    return out


def _rect_km(lat, lon, clat, clon, half) -> float:
    """Distance from a point to a lat-lon rectangle (0 inside)."""
    from hh_measures import haversine_km
    plat = min(max(lat, clat - half), clat + half)
    plon = min(max(lon, clon - half), clon + half)
    return float(haversine_km(lat, lon, plat, plon))


def toms_cells(grid, lats, lons, fill, area: dict = c.BOX) -> np.ndarray:
    """The box's cells of one day's aerosol index grid, rows from south to north and columns from west to east (the
    order of the former ASCII files); the fill value becomes NaN and values keep the product's one decimal (F5.1)."""
    g = np.array(grid, float)
    la, lo = np.asarray(lats, float), np.asarray(lons, float)
    if g.shape != (len(la), len(lo)):
        raise ValueError(f"TOMS grid {g.shape} does not match its {len(la)} latitudes and {len(lo)} longitudes")
    rows, cols = np.argsort(la), np.argsort(lo)
    g, la, lo = g[np.ix_(rows, cols)], la[rows], lo[cols]
    g[g == float(fill)] = np.nan
    g = np.round(g, 1)
    return g[np.ix_((la >= area["lat0"]) & (la <= area["lat1"]), (lo >= area["lon0"]) & (lo <= area["lon1"]))]


def toms_day(day: date, tmp: Path, area: dict = c.BOX) -> dict:
    """TOMSEPL3 V008 (1 x 1.25 degrees): the day's aerosol index cells inside the box (M-7, reported). GES DISC serves
    each day as one HDF4 (HDF-EOS2) file, grid 'TOMS Level 3': the field 'Aerosol' (fill 999) with its latitudes
    (from 89.5 N southward) and longitudes beside it; read with pyhdf."""
    g = cmr_granules("TOMSEPL3", None, datetime(day.year, day.month, day.day), datetime(day.year, day.month, day.day,
                                                                                          23, 59))
    if not g:
        return {"cells": None}
    url = data_link(g[0], ext=(".hdf",))
    if url is None:
        raise FileNotFoundError(f"no HDF data link in the CMR record of {g[0].get('title')}")
    dest = tmp / Path(url).name
    c.download(url, dest, headers=earthdata_headers(), secrets=_secrets(), min_interval=0.5)
    try:
        from pyhdf.SD import SD, SDC
        f = SD(str(dest), SDC.READ)
        try:
            ai = f.select("Aerosol")
            grid, fill = ai.get(), ai.attributes().get("_FillValue", 999.0)
            lats, lons = f.select("YDim:TOMS Level 3").get(), f.select("XDim:TOMS Level 3").get()
        finally:
            f.end()
        sel = toms_cells(grid, lats, lons, fill, area)
        return {"cells": sel.tolist(), "sha256": c.sha256_file(dest), "bytes": dest.stat().st_size}
    finally:
        dest.unlink(missing_ok=True)
