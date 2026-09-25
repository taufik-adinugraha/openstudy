"""Stage 3c · fires: daily VIIRS S-NPP active-fire detections around every station.

Three pieces of the same product (VIIRS S-NPP 375 m, collection 2), because the FIRMS area API reads
the standard-processing archive at roughly 70 detections a second and the 2018-2024 years would take
days that way:

  2018-2024   FIRMS yearly country files (https://firms.modaps.eosdis.nasa.gov/data/country/), static,
              standard processing, with the `type` label. Thailand, Myanmar, Lao PDR, Cambodia, Viet Nam,
              Malaysia, Singapore, Indonesia, the Philippines, and China (Yunnan and Guangxi are inside
              the 300 km ring of northern Thailand and Hanoi).
  2025-01 ->  FIRMS area API, VIIRS_SNPP_SP, 5-day windows over 4-degree tiles that touch a station's
  2026-06     300 km ring (the archive ends 2026-06-30 per /data_availability on 2026-09-25).
  2026-07 ->  FIRMS area API, VIIRS_SNPP_NRT (near real time, no `type` column).

Every piece is cut to detections within 300 km of some station and stored slim (lat, lon, UTC time,
FRP, confidence, type) under data/raw/firms/ -- those are the cached raw responses.

Filters, applied to all three pieces alike (the sibling air-quality case's rule):
  type == 0     where the column exists (drops volcanoes, gas flares/industrial heat, offshore)
  static mask   0.01 deg cells the archive labelled 1/2/3 in >= 2 distinct months, plus one ring of
                neighbours; applied to every row, so the NRT tail (no `type`) is cleaned the same way
  confidence    low ('l') dropped

Station-day features, on the station's LOCAL day: detections within 25, 100 and 300 km, fire
radiative power summed within 100 and 300 km, and `fire_domain_n` (all kept detections in the whole
study area that UTC day) so a satellite outage (a zero everywhere) can be told from a quiet day.
Output: data/fire_days.parquet, data/fire_meta.json.
"""

from __future__ import annotations

import argparse
import io
import json
import os
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import date, timedelta

import numpy as np
import pandas as pd

import config
import util
from util import log

RAW = config.RAW_DIR / "firms"
ST = config.DATA_DIR / "stations.parquet"
OUT = config.DATA_DIR / "fire_days.parquet"
META = config.DATA_DIR / "fire_meta.json"
MASK = config.DATA_DIR / "firms_static_mask.parquet"

COUNTRY_URL = "https://firms.modaps.eosdis.nasa.gov/data/country/viirs-snpp/{y}/viirs-snpp_{y}_{name}.csv"
COUNTRIES = ["Thailand", "Myanmar", "Lao_PDR", "Cambodia", "Vietnam", "Malaysia", "Singapore",
             "Indonesia", "Philippines", "China"]
COUNTRY_YEARS = range(2018, 2025)
API_SP_START, API_SP_END = date(2025, 1, 1), date(2026, 6, 30)
TILE_DEG = 4.0
KEEP = ["latitude", "longitude", "acq_date", "acq_time", "frp", "confidence", "type"]
MAX_KM = max(config.FIRE_RINGS_KM)
CELL = 0.01
STRIDE = 1_000_000


def key() -> str:
    k = os.environ.get("FIRMS_MAP_KEY", "").strip()
    util.require(bool(k), "FIRMS_MAP_KEY missing from the repo-root .env")
    return k


def station_points() -> pd.DataFrame:
    st = pd.read_parquet(ST)
    return st[["station_id", "lat", "lon", "utc_offset_h"]].reset_index(drop=True)


def near_any(lat: np.ndarray, lon: np.ndarray, st: pd.DataFrame, km: float) -> np.ndarray:
    """True where a point lies within `km` of at least one station (blocked to bound memory)."""
    keep = np.zeros(len(lat), dtype=bool)
    sl, so = st["lat"].to_numpy(), st["lon"].to_numpy()
    for a in range(0, len(lat), 20000):
        b = min(a + 20000, len(lat))
        # cheap box test first, then the great circle
        box = (np.abs(lat[a:b, None] - sl[None, :]) < km / 111.0 + 0.1)
        cand = box.any(axis=1)
        if cand.any():
            ii = np.where(cand)[0] + a
            d = util.haversine_km(lat[ii, None], lon[ii, None], sl[None, :], so[None, :])
            keep[ii] = (d <= km).any(axis=1)
    return keep


def slim(df: pd.DataFrame, st: pd.DataFrame) -> pd.DataFrame:
    if df.empty:
        return pd.DataFrame({c: pd.Series(dtype="float64") for c in KEEP})
    for c in KEEP:
        if c not in df:
            df[c] = np.nan
    df = df[KEEP].copy()
    df["latitude"] = pd.to_numeric(df["latitude"], errors="coerce")
    df["longitude"] = pd.to_numeric(df["longitude"], errors="coerce")
    df = df.dropna(subset=["latitude", "longitude"])
    m = near_any(df["latitude"].to_numpy(), df["longitude"].to_numpy(), st, MAX_KM)
    df = df[m].copy()
    df["acq_time"] = pd.to_numeric(df["acq_time"], errors="coerce").fillna(0).astype(int)
    df["frp"] = pd.to_numeric(df["frp"], errors="coerce").astype("float32")
    df["type"] = pd.to_numeric(df["type"], errors="coerce").astype("float32")
    df["confidence"] = df["confidence"].astype(str).str.lower().str[0]
    return df


# ── piece 1: yearly country files ───────────────────────────────────────────────────────────
def country_files(st: pd.DataFrame, workers: int = 8) -> None:
    """The FIRMS file server sends each connection to this VM at 5-70 KB/s (2026-09-25), so the
    ~0.8 GB of yearly files are fetched eight at a time; each CSV is cut to the 300 km rings,
    written slim, and deleted."""
    d = RAW / "country"
    d.mkdir(parents=True, exist_ok=True)
    jobs = [(y, n) for y in COUNTRY_YEARS for n in COUNTRIES if not (d / f"{y}_{n}.parquet").exists()]
    log(f"{len(jobs)} country-year files to fetch")

    def fetch(job):
        y, name = job
        csv = d / f"{y}_{name}.csv"
        if not csv.exists() and util.download(COUNTRY_URL.format(y=y, name=name), csv, timeout=3600) is None:
            return job, None
        return job, csv

    with ThreadPoolExecutor(workers) as ex:
        for (y, name), csv in ex.map(fetch, jobs):
            if csv is None:
                log(f"  country file {y} {name}: 404")
                continue
            raw = pd.read_csv(csv, low_memory=False)
            s = slim(raw, st)
            s.to_parquet(d / f"{y}_{name}.parquet", index=False)
            csv.unlink()
            log(f"  country file {y} {name}: {len(raw):,} detections -> {len(s):,} within {MAX_KM} km of a station")


# ── pieces 2-3: area API ────────────────────────────────────────────────────────────────────
def tiles(st: pd.DataFrame) -> list[tuple[float, float, float, float]]:
    out = []
    for w in np.arange(90.0, 130.0, TILE_DEG):
        for s in np.arange(-12.0, 32.0, TILE_DEG):
            clat = np.clip(st["lat"].to_numpy(), s, s + TILE_DEG)
            clon = np.clip(st["lon"].to_numpy(), w, w + TILE_DEG)
            d = util.haversine_km(st["lat"], st["lon"], clat, clon)    # station -> nearest point of the tile
            if (d <= MAX_KM).any():
                out.append((float(w), float(s), float(w + TILE_DEG), float(s + TILE_DEG)))
    return out


def api_window(src: str, box, start: date, days: int) -> pd.DataFrame:
    w, s, e, n = box
    url = f"{config.FIRMS_BASE}/area/csv/{key()}/{src}/{w:g},{s:g},{e:g},{n:g}/{days}/{start.isoformat()}"
    for attempt in range(6):
        try:
            text = util.get(url, timeout=1800, tries=3).text
        except Exception:                                        # noqa: BLE001
            text = ""
        head = text.split("\n", 1)[0] if text else ""
        if "latitude" in head:
            return pd.read_csv(io.StringIO(text), low_memory=False)
        if head.lower().startswith("invalid"):
            raise RuntimeError(f"FIRMS refused the call: {head[:80]}")
        # an empty body is NOT zero fires: the server failed; back off and retry
        time.sleep(min(300, 20 * 2 ** attempt))
    raise RuntimeError(f"no CSV after retries: {src} {box} {start}")


def api_pieces(st: pd.DataFrame, workers: int) -> None:
    avail = pd.read_csv(io.StringIO(util.get(f"{config.FIRMS_BASE}/data_availability/csv/{key()}/ALL").text))
    av = {r.data_id: (pd.Timestamp(r.min_date).date(), pd.Timestamp(r.max_date).date()) for r in avail.itertuples()}
    sp_end = min(API_SP_END, av[config.FIRMS_SP][1])
    nrt_start = max(sp_end + timedelta(days=1), av[config.FIRMS_NRT][0])
    end = min(pd.Timestamp(config.END).date(), av[config.FIRMS_NRT][1])
    jobs = []
    for src, a, b in [(config.FIRMS_SP, API_SP_START, sp_end), (config.FIRMS_NRT, nrt_start, end)]:
        cur = a
        while cur <= b:
            days = min(config.FIRMS_WINDOW_DAYS, (b - cur).days + 1)
            for box in tiles(st):
                jobs.append((src, box, cur, days))
            cur += timedelta(days=days)
    d = RAW / "api"
    d.mkdir(parents=True, exist_ok=True)

    def dest(job):
        src, box, cur, days = job
        return d / f"{src}_{box[0]:g}_{box[1]:g}_{cur.isoformat()}_{days}.parquet"

    todo = [j for j in jobs if not dest(j).exists()]
    log(f"API: {len(jobs)} tile-windows ({len(tiles(st))} tiles), {len(todo)} still to fetch; "
        f"SP {API_SP_START}->{sp_end}, NRT {nrt_start}->{end}")

    def run(job):
        src, box, cur, days = job
        raw = api_window(src, box, cur, days)
        s = slim(raw, st)
        tmp = dest(job).with_suffix(".tmp")
        s.to_parquet(tmp, index=False)
        tmp.replace(dest(job))                                   # a killed run never leaves half a file
        time.sleep(config.FIRMS_SLEEP_S)
        return len(raw), len(s)

    t0, done, rows = time.time(), 0, 0
    with ThreadPoolExecutor(workers) as ex:
        futs = {ex.submit(run, j): j for j in todo}
        for f in futs:
            try:
                n_raw, n_keep = f.result()
                done += 1
                rows += n_raw
            except Exception as e:                               # noqa: BLE001
                log(f"  {futs[f][0]} {futs[f][1]} {futs[f][2]}: {type(e).__name__} {str(e)[:100]}; resumable")
            if done and done % 50 == 0:
                log(f"  {done}/{len(todo)} tile-windows, {rows:,} detections, {time.time() - t0:.0f} s")


# ── reduce ──────────────────────────────────────────────────────────────────────────────────
def _lean(f: pd.DataFrame, piece: str) -> pd.DataFrame:
    """One part in a compact form: UTC timestamp instead of date/time strings, categories for text."""
    hh, mm = f["acq_time"] // 100, f["acq_time"] % 100
    out = pd.DataFrame({
        "latitude": f["latitude"].astype("float64"), "longitude": f["longitude"].astype("float64"),
        "utc": pd.to_datetime(f["acq_date"]) + pd.to_timedelta(hh * 60 + mm, unit="m"),
        "frp": f["frp"].astype("float32"), "type": f["type"].astype("float32"),
        "confidence": f["confidence"].astype("category"),
    })
    out["piece"] = piece
    return out


def load_all() -> pd.DataFrame:
    frames = []
    for p in sorted((RAW / "country").glob("*.parquet")):
        frames.append(_lean(pd.read_parquet(p), "country_file"))
    for p in sorted((RAW / "api").glob("*.parquet")):
        try:
            f = pd.read_parquet(p)
        except Exception:                                        # noqa: BLE001 - truncated by a killed run
            log(f"  unreadable {p.name}: removed, rerun `fires.py api` to refetch")
            p.unlink()
            continue
        if len(f):
            frames.append(_lean(f, "api_nrt" if p.name.startswith(config.FIRMS_NRT) else "api_sp"))
    df = pd.concat(frames, ignore_index=True)
    del frames
    df["piece"] = df["piece"].astype("category")
    df["confidence"] = df["confidence"].astype("category")
    # tiles share edges and country files share borders: one detection once
    df = df.drop_duplicates(["latitude", "longitude", "utc"]).reset_index(drop=True)
    return df


def cell_ids(lat, lon):
    return np.floor(np.asarray(lat) / CELL).astype(np.int64) * STRIDE + np.floor(np.asarray(lon) / CELL).astype(np.int64)


def static_mask(df: pd.DataFrame) -> np.ndarray:
    lab = df[df["type"].isin([1, 2, 3])].copy()
    lab["cell"] = cell_ids(lab["latitude"], lab["longitude"])
    lab["month"] = lab["utc"].dt.to_period("M")
    per = lab.groupby("cell")["month"].nunique()
    core = per[per >= 2].index.to_numpy()
    ilat, ilon = core // STRIDE, core % STRIDE
    cells = {int(a * STRIDE + b) for di in (-1, 0, 1) for dj in (-1, 0, 1) for a, b in zip(ilat + di, ilon + dj)}
    m = np.array(sorted(cells), dtype=np.int64)
    pd.DataFrame({"cell": m}).to_parquet(MASK, index=False)
    log(f"static-source mask: {len(core):,} core cells labelled static in >= 2 months -> {len(m):,} with the ring")
    return m


def reduce(st: pd.DataFrame) -> dict:
    df = load_all()
    audit = {"detections_loaded": int(len(df)), "by_piece": df["piece"].value_counts().to_dict()}
    mask = static_mask(df)
    typ = df["type"].isin([1, 2, 3])
    low = df["confidence"].eq("l")
    inm = np.isin(cell_ids(df["latitude"], df["longitude"]), mask)
    audit.update(dropped_type_static=int(typ.sum()), dropped_low_conf=int((low & ~typ).sum()),
                 dropped_mask=int((inm & ~typ & ~low).sum()))
    df = df[~typ & ~low & ~inm].copy()
    audit["kept"] = int(len(df))
    audit["kept_by_piece"] = df["piece"].value_counts().to_dict()
    log(f"filters: {audit}")
    dom = df.groupby(df["utc"].dt.floor("D")).size()
    start, end = pd.Timestamp(config.START), pd.Timestamp(config.END)
    days = pd.date_range(start, end, freq="D")
    rows = []
    sl, so = st["lat"].to_numpy(), st["lon"].to_numpy()
    off = st["utc_offset_h"].to_numpy()
    rings = config.FIRE_RINGS_KM
    for month, g in df.groupby(df["utc"].dt.to_period("M")):
        la, lo = g["latitude"].to_numpy(), g["longitude"].to_numpy()
        frp = g["frp"].fillna(0).to_numpy()
        utc = g["utc"].to_numpy()
        for k in range(len(st)):
            near = np.abs(la - sl[k]) < MAX_KM / 111.0 + 0.1
            if not near.any():
                continue
            d = util.haversine_km(la[near], lo[near], sl[k], so[k])
            loc = (pd.to_datetime(utc[near]) + pd.Timedelta(hours=float(off[k]))).floor("D")
            f = pd.DataFrame({"date": loc, "d": d, "frp": frp[near]})
            f = f[f["d"] <= MAX_KM]
            if f.empty:
                continue
            agg = pd.DataFrame(index=pd.DatetimeIndex(sorted(f["date"].unique()), name="date"))
            for r in rings:
                agg[f"fire_n_{r}km"] = f[f["d"] <= r].groupby("date").size()
            for r in rings[1:]:
                agg[f"fire_frp_{r}km"] = f[f["d"] <= r].groupby("date")["frp"].sum()
            agg["station_id"] = st.at[k, "station_id"]
            rows.append(agg.reset_index())
    part = pd.concat(rows, ignore_index=True)
    # detections are grouped by UTC month, but a late-evening UTC detection on a month's last day
    # falls on the next LOCAL day: the same station-day can come from two groups, so sum them
    part = part.groupby(["station_id", "date"], as_index=False).sum(numeric_only=True)
    # every station-day of the window exists; no detection = 0 (outages are visible in fire_domain_n)
    full = pd.MultiIndex.from_product([st["station_id"], days], names=["station_id", "date"]).to_frame(index=False)
    out = full.merge(part, on=["station_id", "date"], how="left")
    for c in out.columns:
        if c.startswith("fire_"):
            out[c] = out[c].fillna(0).astype("float32")
    out["fire_domain_n"] = out["date"].map(dom).fillna(0).astype("int32")
    piece_day = df.groupby(df["utc"].dt.floor("D"))["piece"].agg(lambda s: s.mode().iat[0])
    out["fire_piece"] = out["date"].map(piece_day)
    out = out[(out["date"] >= start) & (out["date"] <= end)]
    out.to_parquet(OUT, index=False)
    zero_days = [d.date().isoformat() for d in days if dom.get(d, 0) == 0]
    audit["domain_days_with_zero_detections"] = len(zero_days)
    audit["domain_zero_days_list"] = zero_days
    log(f"wrote {OUT.name}: {len(out):,} station-days; {len(zero_days)} days with no kept detection anywhere")
    return audit


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("step", choices=["country", "api", "reduce", "all"], nargs="?", default="all")
    ap.add_argument("--workers", type=int, default=2)
    a = ap.parse_args()
    st = station_points()
    meta = json.loads(META.read_text()) if META.exists() else {}
    if a.step in ("country", "all"):
        country_files(st)
    if a.step in ("api", "all"):
        api_pieces(st, a.workers)
    if a.step in ("reduce", "all"):
        meta["reduce"] = reduce(st)
        util.write_json(META, meta)


if __name__ == "__main__":
    main()
