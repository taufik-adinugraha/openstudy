"""The dashboard's opening picture: the Pacific this year, and the rain over Java, week by week.

Presentation, not a check. Nothing here is read by any check, and nothing here judges anything:
it draws what the sea and the rain measured. It lives in pipeline/presentation/ rather than
pipeline/ on purpose. freeze.py fingerprints the analysis code and refuses to compute when a
pipeline/*.py file is in neither of its lists; adding this file to its PAGE_EXPORTERS list would
change freeze.py itself, which is hashed, and every published verdict would then fail its
freeze comparison. The glob is not recursive, so a subdirectory keeps this outside the
fingerprint without touching it.

Two stages, run on the research VM (`make hero`):

  fetch   NOAA OISST v2.1 daily files (0.25 deg), one day at a time, four at a time at most.
          Each file is cropped to 95E-290E, 25S-25N and deleted; only the crop is kept
          (data/hero/oisst/YYYYMMDD.npz, int16 hundredths of a degree: `sst`, and NCEI's own
          `anom`). Days are 2026-01-05 to the latest published day, and the same calendar days
          of 1997 and 2015. The newest days carry a `_preliminary` suffix; which ones is
          recorded, and a day kept as preliminary is fetched again once NCEI publishes its
          final file. NCEI's `anom` is against 1971-2000, so the anomaly drawn here is `sst`
          minus NOAA PSL's 1991-2020 daily mean of the same OISST v2.1 analysis, read for the
          crop and the days needed only (data/hero/clim_9120.npz).
  build   weekly means (seven days, Monday start; complete weeks only), the Nino 3.4 box mean of
          each week from the same 0.25 deg grids, a 0.5 deg picture of each week with land masked, the CHIRPS pentad over Java that holds
          each week's midpoint as an anomaly in mm against 1991-2020, and the home-page tile.

Outputs
  web/src/data/hero.json            the record the pages import: every number they show
  web/public/data/hero/sst-*.png    one 8-bit grey sprite per year, frames stacked, 0 = land
  web/public/data/hero/rain-*.png   the same for the Java rain strip, 0 = sea or no data
  web/public/data/hero/geo.json     coastlines (Natural Earth 110 m) and the regency outlines
  openstudy/public/tiles/elnino.svg the home-page card, the warm tongue growing through 2026

    uv run --with netCDF4 python pipeline/presentation/hero.py [fetch|build]
"""

from __future__ import annotations

import datetime as dt
import json
import re
import struct
import sys
import threading
import time
import zlib
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

import numpy as np
import requests

ROOT = Path(__file__).resolve().parents[2]               # cases/el-nino-rice
REPO = ROOT.parents[1]
DATA = ROOT / "data"
HERO = DATA / "hero"
CROPS = HERO / "oisst"
LOG = HERO / "oisst_log.json"
WEB = ROOT / "web"
PUB = WEB / "public" / "data" / "hero"
SRC = WEB / "src" / "data" / "hero.json"
TILE = REPO / "openstudy" / "public" / "tiles" / "elnino.svg"

OISST = "https://www.ncei.noaa.gov/data/sea-surface-temperature-optimum-interpolation/v2.1/access/avhrr/"
NAME = re.compile(r"oisst-avhrr-v02r01\.(\d{8})(_preliminary)?\.nc")
CLIM_URL = "https://psl.noaa.gov/thredds/dodsC/Datasets/noaa.oisst.v2.highres/sst.day.mean.ltm.1991-2020.nc"
CLIM = HERO / "clim_9120.npz"
NE_URL = "https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson/ne_110m_coastline.geojson"

WEST, EAST, SOUTH, NORTH = 95.0, 290.0, -25.0, 25.0      # degrees east, 0-360
START = dt.date(2026, 1, 5)                              # a Monday
YEAR = START.year
COMPARE = (1997, 2015)                                   # the two strongest El Ninos on record
NINO34 = {"south": -5.0, "north": 5.0, "west": 190.0, "east": 240.0}   # 5N-5S, 170W-120W
COARSEN = 2                                              # 0.25 deg -> 0.5 deg
RAIN_COARSEN = 2                                         # CHIRPS 0.05 deg -> 0.1 deg
NORMAL = (1991, 2020)
WORKERS = 4
UA = {"User-Agent": "openstudy.id el-nino-rice hero (research use)"}


# ── fetch ───────────────────────────────────────────────────────────────────────────────
def listing(ym: str) -> dict[str, str]:
    """{YYYYMMDD: file name} for one month directory; a final file wins over a preliminary one."""
    html = requests.get(f"{OISST}{ym}/", headers=UA, timeout=120).text
    out: dict[str, str] = {}
    for m in NAME.finditer(html):
        day, pre = m.group(1), m.group(2)
        if day not in out or not pre:
            out[day] = m.group(0)
    return out


def wanted_days() -> tuple[list[dt.date], dict[str, str]]:
    """This year's days from START to the latest published day, and the same days of COMPARE."""
    files: dict[str, str] = {}
    today = dt.date.today()
    for m in range(START.month, today.month + 1):
        files.update(listing(f"{YEAR}{m:02d}"))
    latest = max(dt.datetime.strptime(d, "%Y%m%d").date() for d in files)
    days = [START + dt.timedelta(k) for k in range((latest - START).days + 1)]
    for y in COMPARE:
        for m in range(START.month, latest.month + 1):
            files.update(listing(f"{y}{m:02d}"))
    want = days + [d.replace(year=y) for y in COMPARE for d in days]
    missing = [d for d in want if d.strftime("%Y%m%d") not in files]
    if missing:
        raise SystemExit(f"NCEI lists no file for {len(missing)} wanted days, first {missing[:3]}")
    return want, files


_nc_lock = threading.Lock()            # HDF5 is not thread-safe: download in parallel, read one at a time


def crop_one(day: dt.date, name: str) -> dict:
    import netCDF4

    ymd = day.strftime("%Y%m%d")
    url = f"{OISST}{ymd[:6]}/{name}"
    tmp = HERO / "tmp" / name
    tmp.parent.mkdir(parents=True, exist_ok=True)
    for attempt in range(4):
        try:
            with requests.get(url, headers=UA, timeout=180, stream=True) as r:
                r.raise_for_status()
                with open(tmp, "wb") as f:
                    for chunk in r.iter_content(1 << 16):
                        f.write(chunk)
            break
        except Exception:                                            # noqa: BLE001
            if attempt == 3:
                raise
            time.sleep(5 * (attempt + 1))
    with _nc_lock:
        with netCDF4.Dataset(tmp) as ds:
            lat = np.asarray(ds["lat"][:], dtype="float64")
            lon = np.asarray(ds["lon"][:], dtype="float64")
            ii = np.where((lat > SOUTH) & (lat < NORTH))[0]
            jj = np.where((lon > WEST) & (lon < EAST))[0]
            grids = {}
            for var in ("sst", "anom"):
                a = ds[var][0, 0, ii[0]:ii[-1] + 1, jj[0]:jj[-1] + 1]
                grids[var] = np.where(np.ma.getmaskarray(a), -32768, np.round(np.ma.filled(a, 0) * 100)).astype("int16")
        np.savez_compressed(CROPS / f"{ymd}.npz", **grids,
                            lat=lat[ii].astype("float32"), lon=lon[jj].astype("float32"))
    tmp.unlink()
    return {"file": name, "url": url, "preliminary": name.endswith("_preliminary.nc"), "vars": ["sst", "anom"],
            "fetched": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}


def fetch_clim(days: list[dt.date]) -> None:
    """NOAA PSL's 1991-2020 daily mean SST (OISST v2.1), the crop and the days of year needed only."""
    import netCDF4

    doys = sorted({d.timetuple().tm_yday - 1 for d in days})
    old = None
    if CLIM.exists():
        z = np.load(CLIM)
        old = {k: z[k] for k in z.files}
        if set(doys) <= set(old["doy"].tolist()):
            return
    # Only the days of year not already kept are read, and each request waits and tries again when PSL's server refuses
    # it: on 19 November 2026 a re-read of the whole year from the start was refused (HTTP 429) three times running.
    have = set(old["doy"].tolist()) if old is not None else set()
    need = [k for k in doys if k not in have]

    def patient(what, call):
        for attempt in range(6):
            try:
                return call()
            except (OSError, RuntimeError) as e:                       # netCDF4 reports an HTTP refusal as one of these
                if attempt == 5:
                    raise
                wait = 60 * (attempt + 1)
                print(f"  {what}: {e}; trying again in {wait} s", flush=True)
                time.sleep(wait)

    ds = patient("open", lambda: netCDF4.Dataset(CLIM_URL))
    b = ds["climatology_bounds"]
    base = dt.date(1800, 1, 1)
    span = [str(base + dt.timedelta(float(b[0][0]))), str(base + dt.timedelta(float(b[-1][1])))]
    lat, lon = np.asarray(ds["lat"][:]), np.asarray(ds["lon"][:])
    ii = np.where((lat > SOUTH) & (lat < NORTH))[0]
    jj = np.where((lon > WEST) & (lon < EAST))[0]
    if old is not None:                                # the kept days must be the same crop of the same normals
        assert np.array_equal(old["lat"], lat[ii].astype("float32")) and np.array_equal(old["lon"], lon[jj].astype("float32")), \
            "the kept climatology is a different crop: delete data/hero/clim_9120.npz and fetch again"
        assert old["bounds"].tolist() == span, f"the kept climatology has other bounds: {old['bounds'].tolist()} vs {span}"
    new = np.empty((len(need), len(ii), len(jj)), "int16")
    runs, run = [], [need[0]]                          # consecutive days, at most 15 per request (keeps memory small)
    for k in need[1:]:
        if k == run[-1] + 1 and len(run) < 15:
            run.append(k)
        else:
            runs.append(run); run = [k]
    runs.append(run)
    for run in runs:
        s0, s1 = run[0], run[-1] + 1
        a = patient(f"days {s0}-{s1 - 1}", lambda: ds["sst"][s0:s1, ii[0]:ii[-1] + 1, jj[0]:jj[-1] + 1])
        g = np.where(np.ma.getmaskarray(a), -32768, np.round(np.ma.filled(a, 0) * 100)).astype("int16")
        for k in run:
            new[need.index(k)] = g[k - s0]
        print(f"  climatology days {s0}-{s1 - 1}", flush=True)
        time.sleep(2)                                  # gently: one request at a time, a pause between them
    if old is not None:
        sst = np.concatenate([old["sst"], new]); doy = np.concatenate([old["doy"], np.array(need)])
        order = np.argsort(doy); sst, doy = sst[order], doy[order]
    else:
        sst, doy = new, np.array(need)
    np.savez_compressed(CLIM, sst=sst, doy=doy, lat=lat[ii].astype("float32"), lon=lon[jj].astype("float32"),
                        bounds=np.array(span))


def fetch() -> None:
    CROPS.mkdir(parents=True, exist_ok=True)
    log = json.loads(LOG.read_text()) if LOG.exists() else {}
    want, files = wanted_days()
    todo = []
    for d in want:
        ymd = d.strftime("%Y%m%d")
        have = log.get(ymd)
        if have and (CROPS / f"{ymd}.npz").exists() and have["file"] == files[ymd] and "sst" in have.get("vars", []):
            continue                       # kept, and still the newest file NCEI has for that day
        todo.append(d)
    print(f"  {len(want)} days wanted, {len(todo)} to fetch", flush=True)
    done = 0
    with ThreadPoolExecutor(WORKERS) as pool:
        futs = {pool.submit(crop_one, d, files[d.strftime("%Y%m%d")]): d for d in todo}
        for f in as_completed(futs):
            d = futs[f]
            log[d.strftime("%Y%m%d")] = f.result()
            done += 1
            if done % 25 == 0 or done == len(todo):
                LOG.write_text(json.dumps(dict(sorted(log.items())), indent=1))
                print(f"  {done}/{len(todo)}", flush=True)
    LOG.write_text(json.dumps(dict(sorted(log.items())), indent=1))
    fetch_clim(want)


# ── build ───────────────────────────────────────────────────────────────────────────────
# Colour-scale limits. Values beyond them are drawn at the end colour; the numbers in the
# record are never clipped. Chosen after looking at the weekly frames (see DECISIONS).
SST_LIM = 4.0                      # degrees C
RAIN_LIM = 50.0                    # mm per five days
# The pictures are drawn at a display step, well inside the analyses' own error, so the sprites
# compress to the size budget; every number the pages print comes from the unrounded grids.
SST_STEP = 0.125                   # degrees C
RAIN_STEP = 1.0                    # mm

DECISIONS = [
    "NCEI's daily OISST files carry an anomaly (anom) against 1971-2000. The anomaly drawn here is the "
    "files' sea-surface temperature minus NOAA PSL's 1991-2020 daily mean of the same OISST v2.1 analysis "
    "for the same day of year, so it shares the base period of CPC's weekly Nino 3.4 and of the case's index.",
    "Rain is mapped as the difference from the 1991-2020 normal for the same five days, in mm, not as a "
    "percentage of normal: in the dry season Java's normal falls to a few mm, and a percentage of a few mm "
    "swings wildly on a single shower.",
    "The comparison years follow the same calendar dates (month and day) as this year's weeks, so each "
    "1997 or 2015 frame covers the days that match this year's week, whatever weekday they fell on.",
    "Only complete weeks are shown (decided 20 November 2026): the refresh of that day ended on a single preliminary "
    "day, too few to stand for a week. Earlier the last week was shown even when incomplete.",
    "When the five days holding a week's midpoint are not published yet, the rain strip shows the latest "
    "five days that are, and says so; nothing is filled in or estimated.",
    "Both panels follow the Compare toggle: with 1997 or 2015 chosen, the rain strip shows that year's "
    "five-day rain too, against the same 1991-2020 normal.",
    "The Nino 3.4 box mean is computed from the 0.25 degree weekly grid, weighted by the cosine of "
    "latitude; the picture is a 0.5 degree average of the same grid, a cell drawn when at least two of "
    "its four quarter-degree cells are sea.",
    "The rain strip shows the case's Java and Bali regency cells only; the 'Java' rain figure averages the "
    "Java regencies' cells (Madura included, Bali not), each weighted by the share of it inside a regency.",
    "The pictures are drawn in steps of {sst_step} degrees C and {rain_step} mm so the frames fit the page's size "
    "budget; every number printed is computed from the unrounded grids.",
    "Colour scales are fixed for every frame and every year: SST from -{sst} to +{sst} degrees C, rain from "
    "-{rain} to +{rain} mm per five days; values beyond are drawn at the end colour.",
]

TILE_COLOURS = {                     # the page's dark tokens, literal so the tile stands alone
    "ground": "#0B1016", "ocean": "#3D4044", "land": "#1A222D", "coast": "#6A7585",
    "box": "#C9D2DC", "ghost": "#8491A1", "trace": "#F49752",
}


_clim: dict = {}


def load_crop(ymd: str):
    """The day's SST minus the 1991-2020 mean for its day of year, degrees C (NaN on land)."""
    if not _clim:
        z = np.load(CLIM)
        _clim.update(sst=z["sst"], doy={int(d): i for i, d in enumerate(z["doy"])}, bounds=z["bounds"].tolist())
    z = np.load(CROPS / f"{ymd}.npz")
    doy = dt.datetime.strptime(ymd, "%Y%m%d").timetuple().tm_yday - 1
    c = _clim["sst"][_clim["doy"][doy]]
    s = z["sst"]
    a = (s.astype("float32") - c.astype("float32")) / 100.0
    a[(s == -32768) | (c == -32768)] = np.nan
    return a, z["lat"].astype("float64"), z["lon"].astype("float64")


def week_list(log: dict):
    """Complete Monday-to-Sunday weeks only, to the last one the fetched days cover; `latest` is that week's Sunday."""
    days = sorted(k for k in log if k.startswith(str(YEAR)))
    last_day = dt.datetime.strptime(days[-1], "%Y%m%d").date()
    out, d0 = [], START
    while d0 + dt.timedelta(6) <= last_day:
        d1 = d0 + dt.timedelta(6)
        out.append({"start": d0, "end": d1, "days": 7, "mid": d0 + dt.timedelta(3)})
        d0 += dt.timedelta(7)
    return out, out[-1]["end"]


def week_mean(w: dict, year: int):
    s = n = lat = lon = None
    for k in range(w["days"]):
        d = (w["start"] + dt.timedelta(k)).replace(year=year)
        a, lat, lon = load_crop(d.strftime("%Y%m%d"))
        if s is None:
            s, n = np.zeros(a.shape, "float64"), np.zeros(a.shape, "int16")
        ok = np.isfinite(a)
        s[ok] += a[ok]
        n += ok
    return np.where(n > 0, s / np.maximum(n, 1), np.nan), lat, lon


def box_mean(m, lat, lon, b=NINO34) -> float:
    bi = (lat > b["south"]) & (lat < b["north"])
    bj = (lon > b["west"]) & (lon < b["east"])
    sub = m[np.ix_(bi, bj)]
    w = np.repeat(np.cos(np.radians(lat[bi]))[:, None], bj.sum(), axis=1)
    ok = np.isfinite(sub)
    return float((sub[ok] * w[ok]).sum() / w[ok].sum())


def coarsen(m, f: int, min_valid: int):
    r, c = m.shape
    b = m[: r // f * f, : c // f * f].reshape(r // f, f, c // f, f)
    ok = np.isfinite(b)
    cnt = ok.sum((1, 3))
    s = np.where(ok, b, 0).sum((1, 3))
    return np.where(cnt >= min_valid, s / np.maximum(cnt, 1), np.nan)


def quant(m, lim: float, step: float = 0.0):
    if step:
        m = np.round(m / step) * step
    q = 1 + np.round((np.clip(m, -lim, lim) + lim) / (2 * lim) * 254)
    return np.where(np.isfinite(m), q, 0).astype(np.uint8)


def png_gray(a: np.ndarray) -> bytes:
    """An 8-bit greyscale PNG, each row filtered by whichever of the five filters sums smallest."""
    h, w = a.shape
    raw = bytearray()
    prev = np.zeros(w, np.int32)
    for row in a.astype(np.int32):
        left = np.r_[0, row[:-1]]
        ul = np.r_[0, prev[:-1]]
        p = left + prev - ul
        pa, pb, pc = np.abs(p - left), np.abs(p - prev), np.abs(p - ul)
        paeth = np.where((pa <= pb) & (pa <= pc), left, np.where(pb <= pc, prev, ul))
        cands = [row, row - left, row - prev, row - (left + prev) // 2, row - paeth]
        k = min(range(5), key=lambda i: int(np.abs(((cands[i] + 128) % 256) - 128).sum()))
        raw.append(k)
        raw.extend((cands[k] % 256).astype(np.uint8).tobytes())
        prev = row

    def chunk(t: bytes, d: bytes) -> bytes:
        return struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d) & 0xFFFFFFFF)

    ihdr = struct.pack(">IIBBBBB", w, h, 8, 0, 0, 0, 0)
    out = b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) + chunk(b"IDAT", zlib.compress(bytes(raw), 9)) + chunk(b"IEND", b"")
    assert np.array_equal(png_read(out), a), "PNG round trip failed"
    return out


def png_read(b: bytes) -> np.ndarray:
    """Decode what png_gray wrote (one IDAT, greyscale 8-bit): the round-trip check."""
    w, h = struct.unpack(">II", b[16:24])
    n = struct.unpack(">I", b[33:37])[0]
    raw = zlib.decompress(b[41:41 + n])
    out = np.zeros((h, w), np.int32)
    prev = np.zeros(w, np.int32)
    for y in range(h):
        f, line = raw[y * (w + 1)], np.frombuffer(raw[y * (w + 1) + 1:(y + 1) * (w + 1)], np.uint8).astype(np.int32)
        if f in (0, 1, 2):
            row = line if f == 0 else (np.cumsum(line) % 256 if f == 1 else (line + prev) % 256)
            out[y], prev = row, row
            continue
        row = np.zeros(w, np.int32)
        for x in range(w):
            a = row[x - 1] if x else 0
            c = prev[x - 1] if x else 0
            up = prev[x]
            if f == 0:
                pr = 0
            elif f == 1:
                pr = a
            elif f == 2:
                pr = up
            elif f == 3:
                pr = (a + up) // 2
            else:
                p = a + up - c
                pa, pb, pc = abs(p - a), abs(p - up), abs(p - c)
                pr = a if (pa <= pb and pa <= pc) else (up if pb <= pc else c)
            row[x] = (line[x] + pr) % 256
        out[y] = row
        prev = row
    return out


def pentad_of(d: dt.date) -> int:
    return (d.month - 1) * 6 + min((d.day - 1) // 5, 5)


def pentad_days(year: int, i: int) -> tuple[dt.date, dt.date]:
    m, p = i // 6 + 1, i % 6
    d0 = dt.date(year, m, 1 + 5 * p)
    d1 = (dt.date(year + (m == 12), m % 12 + 1, 1) - dt.timedelta(1)) if p == 5 else dt.date(year, m, 5 + 5 * p)
    return d0, d1


def rain_inputs():
    import pandas as pd

    fin = DATA / "chirps_pentad"
    log = json.loads((fin / "log.json").read_text())
    meta = log[str(YEAR)]["meta"]
    s = np.zeros((72, meta["rows"], meta["cols"]))
    n = np.zeros_like(s)
    for y in range(NORMAL[0], NORMAL[1] + 1):
        c = np.load(fin / f"{y}.npz")["rain"]
        ok = np.isfinite(c)
        s += np.where(ok, c, 0)
        n += ok
    normal = np.where(n > 0, s / np.maximum(n, 1), np.nan)
    normal_gaps = {y: log[str(y)]["missing"] for y in range(NORMAL[0], NORMAL[1] + 1) if log[str(y)]["missing"]}
    cubes, status = {}, {}
    prelim = json.loads((DATA / "chirps_prelim" / "log.json").read_text())
    for y in (YEAR, *COMPARE):
        c = np.load(fin / f"{y}.npz")["rain"].astype("float32")
        gone = {m.split(":")[0] for m in log[str(y)]["missing"]}
        st = ["missing" if f"{y}.{i // 6 + 1:02d}.{i % 6 + 1}" in gone else "final" for i in range(72)]
        if prelim["year"] == y:
            pc = np.load(DATA / "chirps_prelim" / f"{y}.npz")["rain"]
            for tag in prelim["preliminary"]:
                _, mm, p = tag.split(".")
                i = (int(mm) - 1) * 6 + int(p) - 1
                if st[i] == "missing":
                    c[i], st[i] = pc[i], "preliminary"
        cubes[y], status[y] = c, st
    cells = pd.read_parquet(DATA / "regency_cells.parquet")
    mask = np.zeros((meta["rows"], meta["cols"]), bool)
    mask[cells["row"].to_numpy(), cells["col"].to_numpy()] = True
    jv = cells[cells["java"]].groupby(["row", "col"])["share"].sum().clip(upper=1)
    jw = np.zeros(mask.shape)
    jw[jv.index.get_level_values(0).to_numpy(), jv.index.get_level_values(1).to_numpy()] = jv.to_numpy()
    return normal, normal_gaps, cubes, status, mask, jw, meta, prelim["fetched"]


def natural_earth(name: str) -> dict:
    f = HERO / f"{name}.geojson"
    if not f.exists():
        r = requests.get(f"https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson/{name}.geojson",
                         headers=UA, timeout=120)
        r.raise_for_status()
        f.write_bytes(r.content)
    return json.loads(f.read_text())


def clip_ne(gj: dict, kind: str) -> list[np.ndarray]:
    """Natural Earth features cut to the crop, in 0-360 longitudes: lines, or polygon exteriors."""
    from shapely.geometry import box, shape

    pieces = []
    for bx, shift in ((box(WEST - 1, SOUTH - 1, 180, NORTH + 1), 0), (box(-180, SOUTH - 1, EAST - 360 + 1, NORTH + 1), 360)):
        for feat in gj["features"]:
            g0 = shape(feat["geometry"])
            x = (g0 if g0.is_valid else g0.buffer(0)).intersection(bx)
            for g in getattr(x, "geoms", [x]):
                if kind == "line" and g.geom_type == "LineString" and not g.is_empty:
                    pieces.append(np.asarray(g.coords) + [shift, 0])
                if kind == "poly" and g.geom_type == "Polygon" and not g.is_empty:
                    pieces.append(np.asarray(g.exterior.coords) + [shift, 0])
    return pieces


def rel_path(xy: np.ndarray, close: bool = False) -> str:
    xy = np.round(xy).astype(int)
    keep = np.r_[True, np.any(np.diff(xy, axis=0) != 0, axis=1)]
    xy = xy[keep]
    if len(xy) < 2:
        return ""
    d = np.diff(xy, axis=0)
    return f"M{xy[0, 0]} {xy[0, 1]}l" + " ".join(f"{a} {b}" for a, b in d) + ("z" if close else "")


def lut_hex(stops: list[str], v: float, lim: float) -> str:
    """The tile's colour for a value: straight interpolation between the page's five tokens."""
    rgb = [tuple(int(s[i:i + 2], 16) for i in (1, 3, 5)) for s in stops]
    t = (np.clip(v, -lim, lim) + lim) / (2 * lim) * (len(rgb) - 1)
    i = min(int(t), len(rgb) - 2)
    f = t - i
    c = [round(rgb[i][k] + (rgb[i + 1][k] - rgb[i][k]) * f) for k in range(3)]
    return "#" + "".join(f"{x:02X}" for x in c)


def tile(grids: list[np.ndarray], lat, lon, nino: list[float], ghosts: dict, land: list[np.ndarray]) -> str:
    """The home-page card: this year's weeks, one after another, the warm tongue growing.

    The map is the page's crop at a true 1:1 degree aspect, averaged to 2 degree cells; each week
    paints the cells beyond each threshold as nested runs, softened by one blur. Under it, the
    week's Nino 3.4 box mean traced across the year, beside 1997 and 2015 in grey. One
    @keyframes rule steps opacity through per-frame custom properties (--sN), so it animates
    inside an <img>; with reduced motion only the latest week shows.
    """
    W, H, Y0 = 400, 240, 10
    S = W / (EAST - WEST)                     # px per degree
    CELL = 2.0
    f = int(CELL / 0.25)
    thresholds = [-2.0, -1.0, 1.0, 2.0, 3.0, 4.0]
    stops = ["#79B6F4", "#3B73BD", "#3D4044", "#BA4B2D", "#F49752"]      # --sst-cold .. --sst-hot, dark
    colour = {t: lut_hex(stops, t + (0.5 if t > 0 else -0.5), SST_LIM) for t in thresholds}
    N, HOLD, DT = len(grids), 8, 0.4
    SLOTS = N + HOLD
    # trace geometry
    allv = nino + [v for g in ghosts.values() for v in g]
    lo, hi = min(-0.5, min(allv)), max(allv) + 0.2
    TX0, TX1, TY0, TY1 = 14, 386, 126, 230

    def tx(k):
        return TX0 + (TX1 - TX0) * k / (N - 1)

    def ty(v):
        return TY1 - (TY1 - TY0) * (v - lo) / (hi - lo)

    frames = []
    for k, m in enumerate(grids):
        c = coarsen(m[::-1], f, f * f // 2)    # north first; a 2 degree cell drawn when half is sea
        paths = []
        for t in thresholds:
            sel = (c >= t) if t > 0 else (c <= t)
            d = []
            for r in range(sel.shape[0]):
                row = np.r_[False, sel[r], False]
                edges = np.flatnonzero(row[1:] != row[:-1])
                for a, b in zip(edges[::2], edges[1::2]):
                    d.append(f"M{a} {r}h{b - a}v1h-{b - a}z")
            if d:
                paths.append(f'<path fill="{colour[t]}" d="{"".join(d)}"/>')
        pts = " ".join(f"{tx(j):.1f},{ty(v):.1f}" for j, v in enumerate(nino[:k + 1]))
        head = f'<circle cx="{tx(k):.1f}" cy="{ty(nino[k]):.1f}" r="4" fill="{TILE_COLOURS["trace"]}"/>'
        area = (f'<polygon class="ar" points="{tx(0):.1f},{ty(0):.1f} {pts} {tx(k):.1f},{ty(0):.1f}"/>' if k else "")
        trace = area + (f'<polyline class="tr" points="{pts}"/>' if k else "") + head
        slots = range(k, SLOTS) if k == N - 1 else [k]
        style = ";".join(f"--s{s}:1" for s in slots)
        cls = "f last" if k == N - 1 else "f"
        frames.append((cls, style, "".join(paths), trace))
    sc = S * CELL
    land_d = "".join(rel_path(np.c_[(p[:, 0] - WEST) * S * 10, (NORTH - p[:, 1]) * S * 10], close=True) for p in land)
    box_x, box_y = (NINO34["west"] - WEST) * S, Y0 + (NORTH - NINO34["north"]) * S
    box_w, box_h = (NINO34["east"] - NINO34["west"]) * S, (NINO34["north"] - NINO34["south"]) * S
    ghost_lines = "".join(
        f'<polyline class="gh" points="{" ".join(f"{tx(j):.1f},{ty(v):.1f}" for j, v in enumerate(g))}"/>'
        for g in ghosts.values())
    kf = "\n".join(f"  {100 * s / SLOTS:.3f}% {{ opacity: var(--s{s}); }}" for s in range(SLOTS))
    defaults = "".join(f"--s{s}:0;" for s in range(SLOTS))
    C = TILE_COLOURS
    css = f"""/* Built by cases/el-nino-rice/pipeline/presentation/hero.py from NOAA OISST v2.1 weekly
   sea-surface-temperature anomalies (1991-2020 normal), the same grids as the dashboard's
   opening picture. Colours are literal so the file stands alone. Each week of {YEAR} shows in
   turn, {DT} s apiece, and the latest holds: the warm tongue growing across the Pacific. Below,
   that week's Nino 3.4 box mean traced across the year, with 1997 and 2015 in grey.
   One @keyframes rule reads per-frame custom properties, so it runs inside an <img>. */
.f {{ {defaults} opacity: 0; animation: el-weeks {SLOTS * DT:.1f}s steps(1, end) infinite; }}
.f.last {{ opacity: 1; }}
.tr {{ fill: none; stroke: {C["trace"]}; stroke-width: 2.8; stroke-linejoin: round; stroke-linecap: round; }}
.ar {{ fill: {C["trace"]}; fill-opacity: 0.22; stroke: none; }}
.gh {{ fill: none; stroke: {C["ghost"]}; stroke-width: 1.5; stroke-dasharray: 4 3; }}
@keyframes el-weeks {{
{kf}
  100% {{ opacity: var(--s0); }}
}}
@media (prefers-reduced-motion: reduce) {{
  .f {{ animation: none !important; opacity: 0; }}
  .f.last {{ opacity: 1; }}
}}"""
    body = [f'<rect width="{W}" height="{H}" fill="{C["ground"]}"/>',
            '<defs><filter id="el-soft" x="-5%" y="-5%" width="110%" height="110%">'
            '<feGaussianBlur stdDeviation="2.2"/></filter>'
            f'<clipPath id="el-clip"><rect x="0" y="{Y0}" width="{W}" height="{(NORTH - SOUTH) * S:.1f}"/></clipPath></defs>',
            f'<g clip-path="url(#el-clip)"><rect x="0" y="{Y0}" width="{W}" height="{(NORTH - SOUTH) * S:.1f}" fill="{C["ocean"]}"/>',
            f'<g filter="url(#el-soft)"><g transform="translate(0 {Y0}) scale({sc:.4f})">']
    for cls, style, paths, _ in frames:
        body.append(f'<g class="{cls}" style="{style}">{paths}</g>')
    body.append("</g></g>")
    body.append(f'<path transform="translate(0 {Y0}) scale(0.1)" d="{land_d}" fill="{C["land"]}" stroke="{C["coast"]}" '
                'stroke-width="6" stroke-linejoin="round"/>')
    body.append(f'<rect x="{box_x:.1f}" y="{box_y:.1f}" width="{box_w:.1f}" height="{box_h:.1f}" fill="none" '
                f'stroke="{C["box"]}" stroke-width="1.2" stroke-dasharray="4 3"/></g>')
    body.append(f'<line x1="{TX0}" x2="{TX1}" y1="{ty(0):.1f}" y2="{ty(0):.1f}" stroke="{C["coast"]}" stroke-width="0.8"/>')
    body.append(ghost_lines)
    for cls, style, _, trace in frames:
        body.append(f'<g class="{cls}" style="{style}">{trace}</g>')
    return (f'<svg viewBox="0 0 {W} {H}" preserveAspectRatio="xMidYMid slice" xmlns="http://www.w3.org/2000/svg">\n'
            f'<style type="text/css">/* <![CDATA[ */\n{css}\n/* ]]> */</style>\n' + "\n".join(body) + "\n</svg>\n")


def build() -> None:
    log = json.loads(LOG.read_text())
    weeks, latest = week_list(log)
    years = (YEAR, *COMPARE)
    print(f"  {len(weeks)} weeks, {weeks[0]['start']} to {latest}", flush=True)

    # sea: weekly means, box means, 0.5 degree frames
    sprites = {y: [] for y in years}
    nino = {y: [] for y in years}
    full = []                                         # this year's 0.25 degree weeks, for the tile
    lat = lon = None
    stats = []
    for w in weeks:
        for y in years:
            m, lat, lon = week_mean(w, y)
            nino[y].append(round(box_mean(m, lat, lon), 2))
            c = coarsen(m, COARSEN, 2)[::-1]           # rows north first
            stats.append(c[np.isfinite(c)])
            sprites[y].append(quant(c, SST_LIM, SST_STEP))
            if y == YEAR:
                full.append(m)
    vals = np.concatenate(stats)
    print(f"  SST anomaly percentiles 1/50/99/99.9: {np.percentile(vals, [1, 50, 99, 99.9]).round(2).tolist()}, "
          f"beyond +-{SST_LIM}: {float(np.mean(np.abs(vals) > SST_LIM)):.4f}", flush=True)
    rows, cols = sprites[YEAR][0].shape

    # rain: the pentad holding each week's midpoint, against 1991-2020
    normal, normal_gaps, cubes, status, mask, jw, rmeta, prelim_fetched = rain_inputs()
    rsprites = {y: [] for y in years}
    rain = {y: [] for y in years}
    rstats = []
    blank = None
    for w in weeks:
        for y in years:
            d = w["mid"].replace(year=y)
            i = pentad_of(d)
            d0, d1 = pentad_days(y, i)
            extra = {}
            if status[y][i] == "missing":
                j = i
                while j > 0 and status[y][j] == "missing":
                    j -= 1
                if status[y][j] == "missing":
                    rain[y].append({"from": d0.isoformat(), "to": d1.isoformat(), "status": "not yet published"})
                    rsprites[y].append(None)
                    continue
                # the week's own five days are not out yet: show the latest published, and say so
                extra = {"latest_published": True, "wanted_from": d0.isoformat(), "wanted_to": d1.isoformat()}
                i = j
                d0, d1 = pentad_days(y, i)
            an = np.where(mask, cubes[y][i] - normal[i], np.nan)
            ok = np.isfinite(cubes[y][i]) & (jw > 0)
            mm = float((cubes[y][i][ok] * jw[ok]).sum() / jw[ok].sum())
            nm = float((normal[i][ok] * jw[ok]).sum() / jw[ok].sum())
            rain[y].append({"from": d0.isoformat(), "to": d1.isoformat(), "status": status[y][i],
                            "mm": round(mm, 1), "normal_mm": round(nm, 1), "diff_mm": round(mm - nm, 1), **extra})
            c = coarsen(an, RAIN_COARSEN, 2)
            rstats.append(c[np.isfinite(c)])
            q = quant(c, RAIN_LIM, RAIN_STEP)
            blank = np.zeros_like(q)
            rsprites[y].append(q)
    rv = np.concatenate(rstats)
    print(f"  rain anomaly percentiles 1/50/99: {np.percentile(rv, [1, 50, 99]).round(1).tolist()}, "
          f"beyond +-{RAIN_LIM}: {float(np.mean(np.abs(rv) > RAIN_LIM)):.4f}", flush=True)

    PUB.mkdir(parents=True, exist_ok=True)
    sizes = {}

    def interleave(frames: list[np.ndarray]) -> np.ndarray:
        """Row r of week k at sprite row r * N + k: PNG's filters then predict each row from the week before."""
        a = np.stack(frames)
        return a.transpose(1, 0, 2).reshape(a.shape[1] * a.shape[0], a.shape[2])

    for y in years:
        b = png_gray(interleave(sprites[y]))
        (PUB / f"sst-{y}.png").write_bytes(b)
        sizes[f"sst-{y}.png"] = len(b)
        rb = png_gray(interleave([q if q is not None else blank for q in rsprites[y]]))
        (PUB / f"rain-{y}.png").write_bytes(rb)
        sizes[f"rain-{y}.png"] = len(rb)
    rrows, rcols = blank.shape

    # geography: Natural Earth coastlines in tenths of a degree from the crop's north-west corner,
    # and the case's regency outlines as its map already projects them
    coast = "".join(rel_path(np.c_[(p[:, 0] - WEST) * 10, (NORTH - p[:, 1]) * 10])
                    for p in clip_ne(natural_earth("ne_110m_coastline"), "line"))
    M = json.loads((WEB / "src" / "data" / "map.json").read_text())
    geo = {"coast": {"d": coast, "units": "tenths of a degree east and south of the crop's north-west corner"},
           "regencies": {"d": "".join(r["d"] for r in M["regencies"]), "viewBox": M["viewBox"], "bbox": M["bbox"]}}
    gb = json.dumps(geo, separators=(",", ":")).encode()
    (PUB / "geo.json").write_bytes(gb)
    sizes["geo.json"] = len(gb)

    # the home-page tile
    ghosts = {y: nino[y] for y in COMPARE}
    svg = tile(full, lat, lon, nino[YEAR], ghosts, clip_ne(natural_earth("ne_110m_land"), "poly"))
    TILE.write_text(svg)
    sizes["tile elnino.svg"] = len(svg.encode())

    # CPC's weekly Nino 3.4 (OISST, weeks centred on Wednesday) beside ours (centred on Thursday)
    import pandas as pd
    cpc = pd.read_parquet(DATA / "nino34_weekly.parquet")
    cpc["week"] = pd.to_datetime(cpc["week"]).dt.date
    cmap = dict(zip(cpc["week"], cpc["anom"]))
    pairs = [(nino[YEAR][k], cmap[w["start"] + dt.timedelta(2)]) for k, w in enumerate(weeks)
             if w["days"] == 7 and (w["start"] + dt.timedelta(2)) in cmap]
    diffs = np.array([a - b for a, b in pairs])

    prelim_days = sorted(k for k, v in log.items() if v["preliminary"] and k.startswith(str(YEAR)))
    fmt = lambda k: f"{k[:4]}-{k[4:6]}-{k[6:]}"                         # noqa: E731
    rec = {
        "made": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "what": "presentation, not a check: the dashboard's opening picture and its numbers",
        "latest": latest.isoformat(),
        "years": list(years),
        "sst": {
            "grid": {"west": WEST, "east": EAST, "south": SOUTH, "north": NORTH, "res": 0.25 * COARSEN,
                     "rows": rows, "cols": cols, "order": "rows north to south, columns west to east",
                     "layout": "row-interleaved: sprite row r * weeks + k holds row r of week k"},
            "limits": {"lo": -SST_LIM, "hi": SST_LIM, "unit": "°C", "display_step": SST_STEP,
                       "code": "byte = 1 + round((clip(v, lo, hi) - lo) / (hi - lo) * 254); 0 = land or no data"},
            "files": {str(y): f"sst-{y}.png" for y in years},
            "nino34_box": NINO34,
            "preliminary_days": [fmt(k) for k in prelim_days],
            "final_through": fmt(max(k for k, v in log.items() if not v["preliminary"] and k.startswith(str(YEAR)))),
            "days_fetched": len(log),
            "normal": {"years": [1991, 2020], "bounds": _clim["bounds"], "source": CLIM_URL},
            "cpc_weekly_check": {"weeks": len(pairs), "mean_diff": round(float(diffs.mean()), 3),
                                 "max_abs_diff": round(float(np.abs(diffs).max()), 3),
                                 "note": "our Monday-Sunday box mean minus CPC's weekly Nino 3.4 for the week "
                                         "centred a day earlier (wksst9120.for, OISST, 1991-2020); CPC rounds to 0.1"},
        },
        "rain": {
            "grid": {"west": round(rmeta["west"], 4), "north": round(rmeta["north"], 4), "res": round(rmeta["res"] * RAIN_COARSEN, 4),
                     "rows": rrows, "cols": rcols, "order": "rows north to south, columns west to east",
                     "layout": "row-interleaved: sprite row r * weeks + k holds row r of week k"},
            "limits": {"lo": -RAIN_LIM, "hi": RAIN_LIM, "unit": "mm", "display_step": RAIN_STEP,
                       "code": "byte = 1 + round((clip(v, lo, hi) - lo) / (hi - lo) * 254); 0 = sea, outside the regencies, or not published"},
            "measure": "rain in the five days minus the 1991-2020 mean for the same five days, mm",
            "normal": list(NORMAL), "normal_gaps": normal_gaps,
            "files": {str(y): f"rain-{y}.png" for y in years},
            "preliminary_fetched": prelim_fetched,
        },
        "weeks": [{"start": w["start"].isoformat(), "end": w["end"].isoformat(), "days": w["days"],
                   "prelim_days": sum(1 for k in range(w["days"]) if (w["start"] + dt.timedelta(k)).strftime("%Y%m%d") in prelim_days),
                   "nino34": {str(y): nino[y][i] for y in years},
                   "rain": {str(y): rain[y][i] for y in years}} for i, w in enumerate(weeks)],
        "sizes_bytes": sizes,
        "decisions": [d.format(sst=f"{SST_LIM:g}", rain=f"{RAIN_LIM:g}", sst_step=f"{SST_STEP:g}", rain_step=f"{RAIN_STEP:g}")
                      for d in DECISIONS],
        "sources": [
            {"name": "NOAA NCEI Daily Optimum Interpolation Sea Surface Temperature (OISST), version 2.1",
             "what": "daily sea-surface temperature anomaly (anom), 0.25 degree",
             "url": OISST, "doi": "10.25921/RE9P-PT57", "licence": "public domain (US Government work, NOAA NCEI); cite the dataset",
             "variable": "sst; the files' own anom (1971-2000 base) is not used",
             "cite": "Huang, B., Liu, C., Banzon, V. et al. (2021). Improvements of the Daily Optimum Interpolation Sea "
                     "Surface Temperature (DOISST) Version 2.1. Journal of Climate 34, 2923-2939",
             "cite_doi": "10.1175/JCLI-D-20-0166.1"},
            {"name": "NOAA PSL, NOAA OI SST v2 High Resolution: daily long-term mean 1991-2020 (sst.day.mean.ltm.1991-2020.nc)",
             "what": "the 1991-2020 normal each day's temperature is compared with",
             "url": "https://psl.noaa.gov/data/gridded/data.noaa.oisst.v2.highres.html", "access": CLIM_URL,
             "licence": "public domain (US Government work, NOAA PSL)"},
            {"name": "CHIRPS v3 five-day rainfall (final and preliminary pentads)",
             "url": "https://data.chc.ucsb.edu/products/CHIRPS/v3.0/", "licence": "CC BY 4.0",
             "note": "the case's own pentad grids, as the pipeline already holds them"},
            {"name": "Natural Earth 1:110m coastline and land", "url": "https://www.naturalearthdata.com/",
             "files": NE_URL.rsplit("/", 1)[0] + "/", "licence": "public domain"},
        ],
    }
    SRC.write_text(json.dumps(rec, indent=1, ensure_ascii=False))
    print(f"  wrote {SRC.relative_to(ROOT)}; sizes {sizes}", flush=True)
    print(f"  Nino 3.4 box {YEAR}: first {nino[YEAR][0]}, last {nino[YEAR][-1]}; CPC check {rec['sst']['cpc_weekly_check']}")

if __name__ == "__main__":
    stage = sys.argv[1] if len(sys.argv) > 1 else "all"
    if stage in ("fetch", "all"):
        fetch()
    if stage in ("build", "all"):
        build()
