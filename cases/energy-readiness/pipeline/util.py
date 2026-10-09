"""Small shared helpers: cached downloads with a hash ledger, ArcGIS paging, distances.

Every file fetched is kept under data/raw/ as served, and its SHA-256, size, source URL and fetch
time are appended to data/raw/manifest.json, so a later run can show exactly what it read.
"""

from __future__ import annotations

import hashlib
import json
import math
import time
from pathlib import Path

import requests

from config import RAW

UA = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) openstudy-research"}
MANIFEST = RAW / "manifest.json"


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def record(path: Path, url: str) -> None:
    log = json.loads(MANIFEST.read_text()) if MANIFEST.exists() else {}
    log[str(path.relative_to(RAW))] = {"url": url, "sha256": sha256(path), "bytes": path.stat().st_size,
                                       "fetched": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
    MANIFEST.parent.mkdir(parents=True, exist_ok=True)
    MANIFEST.write_text(json.dumps(log, indent=1, sort_keys=True))


def download(url: str, dest: Path, *, headers: dict | None = None, timeout: int = 300, tries: int = 5,
             min_bytes: int = 1) -> Path:
    """Fetch once and keep it; a cached file is never fetched again."""
    if dest.exists() and dest.stat().st_size >= min_bytes:
        return dest
    dest.parent.mkdir(parents=True, exist_ok=True)
    tmp = dest.with_suffix(dest.suffix + ".part")
    last = None
    for attempt in range(tries):
        try:
            with requests.get(url, headers=headers or UA, timeout=timeout, stream=True) as r:
                r.raise_for_status()
                with open(tmp, "wb") as f:
                    for chunk in r.iter_content(1 << 20):
                        f.write(chunk)
            if tmp.stat().st_size < min_bytes:
                raise IOError(f"only {tmp.stat().st_size} bytes")
            tmp.rename(dest)
            record(dest, url)
            return dest
        except (requests.RequestException, IOError) as e:
            last = e
            time.sleep(10 * (attempt + 1))
    raise SystemExit(f"could not fetch {url}: {last}")


def get_json(url: str, dest: Path, *, params: dict | None = None, timeout: int = 120, tries: int = 5):
    """A JSON response, cached as served."""
    if dest.exists():
        return json.loads(dest.read_text())
    last = None
    for attempt in range(tries):
        try:
            r = requests.get(url, params=params, headers=UA, timeout=timeout)
            r.raise_for_status()
            j = r.json()
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_text(json.dumps(j))
            record(dest, r.url)
            return j
        except (requests.RequestException, ValueError) as e:
            last = e
            time.sleep(10 * (attempt + 1))
    raise SystemExit(f"could not fetch {url}: {last}")


def arcgis_layer(base: str, dest_dir: Path, *, page: int = 2000) -> list[dict]:
    """Every feature of an ArcGIS REST layer, paged; each page cached as served."""
    feats, offset = [], 0
    while True:
        j = get_json(f"{base}/query", dest_dir / f"page_{offset:06d}.json",
                     params={"where": "1=1", "outFields": "*", "f": "json", "returnGeometry": "true",
                             "outSR": 4326, "resultOffset": offset, "resultRecordCount": page})
        got = j.get("features") or []
        feats += got
        if len(got) < page and not j.get("exceededTransferLimit"):
            break
        offset += page
    return feats


def km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Great-circle distance in kilometres."""
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp, dl = p2 - p1, math.radians(lon2 - lon1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 6371.0088 * 2 * math.asin(math.sqrt(a))
