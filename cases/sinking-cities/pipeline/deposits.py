"""Ohenhen et al. 2026's Java vertical land motion points (G-S6's deposit_primary for the Java sites) for one site's
box, read as one HTTP byte range of the longitude-sorted CSV.

    python deposits.py SITE [SITE ...]

Source: Zenodo record 15786357 (concept doi:10.5281/zenodo.15786356), file Java_VLM_EW.csv, CC BY 4.0 (config
DEPOSITS['ohenhen2026_java']). The file is sorted by longitude: 64 probes spread over it on 2026-11-24 all increased.
The range is found by bisection on 600-byte probes, so that the line before it lies west of the box minus 0.002 deg
and the line after it east of the box plus 0.002 deg; every row inside the box is kept. Read with curl's default user
agent (Zenodo answers browser-like ones with 403). Writes data/deposits/ohenhen2026_java_<site>.csv and
data/deposits/manifest.json: record id, file, Zenodo's own checksum of the whole file, the byte range, the sha256 of
the bytes read and of the kept slice, and the time.
"""

from __future__ import annotations

import hashlib
import json
import subprocess
import sys

import config
from common import utcnow, write_json

RECORD = "15786357"
FILE = "Java_VLM_EW.csv"
URL = f"https://zenodo.org/records/{RECORD}/files/{FILE}?download=1"
API = f"https://zenodo.org/api/records/{RECORD}"
OUT = config.DATA / "deposits"
MARGIN = 0.002


def curl(args: list[str]) -> bytes:
    r = subprocess.run(["curl", "-sSL", "--fail", "--retry", "4", "--retry-delay", "5"] + args, capture_output=True)
    if r.returncode:
        raise SystemExit(f"curl {' '.join(args)}: {r.stderr.decode()[:300]}")
    return r.stdout


def probe(off: int) -> tuple[int, float]:
    """(byte offset where the first complete line after `off` starts, its longitude)."""
    b = curl(["-r", f"{off}-{off + 599}", URL])
    i = b.index(b"\n") + 1
    j = b.index(b"\n", i)
    return off + i, float(b[i:j].split(b",")[0])


def first_line_at_or_after(lon: float, size: int) -> int:
    """Start of the first line whose longitude is >= lon (the file is sorted by longitude)."""
    lo, hi = 0, size - 1000
    while hi - lo > 600:
        mid = (lo + hi) // 2
        _, x = probe(mid)
        if x >= lon:
            hi = mid
        else:
            lo = mid
    start, x = probe(lo)
    while x < lon:                                     # walk forward to the exact line
        start, x = probe(start)
    return start


def main(sites: list[str]) -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    meta = json.loads(curl([API]))
    f = next(x for x in meta["files"] if x["key"] == FILE)
    size, checksum = int(f["size"]), f["checksum"]
    man_path = OUT / "manifest.json"
    man = json.loads(man_path.read_text()) if man_path.exists() else {"slices": {}}
    man.update({"record": RECORD, "doi_concept": "10.5281/zenodo.15786356", "file": FILE, "url": URL,
                "file_bytes": size, "zenodo_checksum": checksum, "licence": config.DEPOSITS["ohenhen2026_java"]["licence"],
                "cite": config.DEPOSITS["ohenhen2026_java"]["cite"]})
    for site in sites:
        have = man["slices"].get(site)
        if have and (OUT / have["file"]).exists() and \
                hashlib.sha256((OUT / have["file"]).read_bytes()).hexdigest() == have["sha256_slice"]:
            print(f"[deposits] {site}: slice already read {have['read']}, checksum unchanged", flush=True)
            continue
        w, s, e, n = config.SITES[site]["bbox"]
        a = first_line_at_or_after(w - MARGIN, size)
        b = first_line_at_or_after(e + MARGIN, size)
        data = curl(["-r", f"{a}-{b - 1}", URL])
        if len(data) != b - a:
            raise SystemExit(f"{site}: read {len(data)} bytes, expected {b - a}")
        rows, lons = [], []
        for ln in data.decode().splitlines():
            p = ln.split(",")
            lon, lat = float(p[0]), float(p[1])
            lons.append(lon)
            if w <= lon <= e and s <= lat <= n:
                rows.append(ln)
        # completeness: the line before the range lies west of w - MARGIN and the line at its end east of e + MARGIN
        # (bisection); inside the range the longitudes must not decrease, or the file is not sorted here
        if any(x > y for x, y in zip(lons, lons[1:])):
            raise SystemExit(f"{site}: longitudes decrease inside the range; the file is not sorted there")
        body = "Longitude,Latitude,VLM_cm_per_yr,VLM_sd_cm_per_yr,EW_cm_per_yr,EW_sd_cm_per_yr\n" + "\n".join(rows) + "\n"
        out = OUT / f"ohenhen2026_java_{site}.csv"
        out.write_text(body)
        man["slices"][site] = {"bbox": [w, s, e, n], "byte_range": [a, b - 1], "bytes_read": len(data),
                               "sha256_bytes_read": hashlib.sha256(data).hexdigest(),
                               "first_lon_in_range": lons[0], "last_lon_in_range": lons[-1], "rows_in_box": len(rows),
                               "file": out.name, "sha256_slice": hashlib.sha256(body.encode()).hexdigest(),
                               "read": utcnow()}
        print(f"[deposits] {site}: bytes {a}-{b - 1} ({len(data) / 1e6:.1f} MB), {len(rows)} rows in the box", flush=True)
        write_json(man_path, man)


if __name__ == "__main__":
    main(sys.argv[1:])
