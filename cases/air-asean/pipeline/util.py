"""Small shared helpers: logging, polite HTTP, OpenAQ access, distances, gzip JSON cache."""

from __future__ import annotations

import gzip
import json
import math
import os
import sys
import time
from pathlib import Path

import numpy as np
import requests

import config

SESSION = requests.Session()
SESSION.headers["User-Agent"] = "openstudy-research air-asean (+https://openstudy.id)"
_TAG = Path(sys.argv[0]).stem if sys.argv and sys.argv[0] else "air-asean"


def log(msg: str) -> None:
    print(f"[{_TAG} {time.strftime('%H:%M:%S')}] {msg}", flush=True)


def require(cond: bool, msg: str) -> None:
    if not cond:
        log(f"FATAL: {msg}")
        sys.exit(2)


# ── gzip JSON cache ─────────────────────────────────────────────────────────────────────────
def read_gz(path: Path):
    with gzip.open(path, "rt") as f:
        return json.load(f)


def write_gz(path: Path, obj) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    with gzip.open(tmp, "wt") as f:
        json.dump(obj, f)
    tmp.replace(path)


def write_json(path: Path, obj) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(obj, indent=2, default=_json_default))
    tmp.replace(path)


def _json_default(o):
    if isinstance(o, (np.integer,)):
        return int(o)
    if isinstance(o, (np.floating,)):
        return None if not np.isfinite(o) else float(o)
    if isinstance(o, (np.bool_,)):
        return bool(o)
    if hasattr(o, "isoformat"):
        return o.isoformat()
    raise TypeError(type(o))


# ── HTTP ────────────────────────────────────────────────────────────────────────────────────
def redact(url: str) -> str:
    """URL safe for a log line: FIRMS carries its MAP_KEY in the path, so it is masked."""
    k = os.environ.get("FIRMS_MAP_KEY", "").strip()
    out = url.split("?")[0]
    return out.replace(k, "<MAP_KEY>") if k else out


def get(url: str, *, params=None, headers=None, tries: int = 6, timeout: int = 120,
        ok404: bool = False) -> requests.Response | None:
    """GET with backoff on 429/5xx/connection errors. Returns None on 404 when ok404."""
    for attempt in range(tries):
        try:
            r = SESSION.get(url, params=params, headers=headers, timeout=timeout)
        except requests.RequestException as e:
            wait = min(90, 5 * 2 ** attempt)
            log(f"  {type(e).__name__} on {redact(url)[:110]}; retry in {wait}s")
            time.sleep(wait)
            continue
        if r.status_code == 404 and ok404:
            return None
        if r.status_code == 429:
            wait = int(r.headers.get("retry-after") or r.headers.get("x-ratelimit-reset") or 0) or min(90, 10 * 2 ** attempt)
            log(f"  429 rate-limited; sleeping {wait}s")
            time.sleep(min(max(wait, 5), 120))
            continue
        if r.status_code >= 500:
            time.sleep(min(90, 5 * 2 ** attempt))
            continue
        r.raise_for_status()
        return r
    raise RuntimeError(f"giving up on {redact(url)} after {tries} tries")


def download(url: str, dest: Path, timeout: int = 3600) -> Path | None:
    """Stream a large file to disk (never held in memory); None on 404."""
    dest.parent.mkdir(parents=True, exist_ok=True)
    tmp = dest.with_suffix(dest.suffix + ".part")
    for attempt in range(4):
        try:
            with SESSION.get(url, stream=True, timeout=timeout) as r:
                if r.status_code == 404:
                    return None
                r.raise_for_status()
                with open(tmp, "wb") as f:
                    for chunk in r.iter_content(1 << 20):
                        f.write(chunk)
            tmp.replace(dest)
            return dest
        except requests.RequestException as e:
            log(f"  download {url.rsplit('/', 1)[-1]}: {type(e).__name__}; retry")
            time.sleep(10 * (attempt + 1))
    raise RuntimeError(f"download failed: {url}")


_OAQ_LAST = [0.0]


def openaq(path: str, **params) -> dict:
    """OpenAQ v3 GET, paced to ~55 requests a minute (the free tier allows 60/min, 2,000/h)."""
    key = os.environ.get("OPENAQ_API_KEY", "").strip() or os.environ.get("OPENAQ_KEY", "").strip()
    require(bool(key), "OPENAQ_API_KEY missing from the repo-root .env")
    dt = time.time() - _OAQ_LAST[0]
    if dt < 1.1:
        time.sleep(1.1 - dt)
    r = get(f"{config.OPENAQ_BASE}{path}", params=params,
            headers={"X-API-Key": key, "Accept": "application/json"}, timeout=90)
    _OAQ_LAST[0] = time.time()
    used = r.headers.get("x-ratelimit-used")
    # The hourly budget (2,000) is the binding one on long pulls: slow down near it.
    if used is not None and int(used) >= 58:
        time.sleep(float(r.headers.get("x-ratelimit-reset") or 30))
    return r.json()


# ── geometry ────────────────────────────────────────────────────────────────────────────────
R_EARTH_KM = 6371.0088


def haversine_km(lat1, lon1, lat2, lon2):
    lat1, lon1, lat2, lon2 = (np.radians(np.asarray(x, dtype=float)) for x in (lat1, lon1, lat2, lon2))
    a = np.sin((lat2 - lat1) / 2) ** 2 + np.cos(lat1) * np.cos(lat2) * np.sin((lon2 - lon1) / 2) ** 2
    return 2 * R_EARTH_KM * np.arcsin(np.sqrt(np.clip(a, 0, 1)))


def deg_pad_km(km: float, lat: float) -> tuple[float, float]:
    """Degrees of latitude and longitude spanning `km` at latitude `lat`."""
    dlat = km / 111.32
    dlon = km / (111.32 * max(math.cos(math.radians(lat)), 0.2))
    return dlat, dlon


def gcf_cell(lat, lon):
    """Index (i, j) of the GEOS-CF 0.25 deg cell whose centre is nearest (lat from -90, lon from -180)."""
    g = config.GCF_GRID_DEG
    i = np.rint((np.asarray(lat, dtype=float) + 90.0) / g).astype(int)
    j = np.rint((np.asarray(lon, dtype=float) + 180.0) / g).astype(int) % 1440
    return i, j
