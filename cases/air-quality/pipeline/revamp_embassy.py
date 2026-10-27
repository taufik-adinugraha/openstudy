"""The US Embassy's hourly PM2.5 for Jakarta, from OpenAQ's open archive (spec/revamp-2026-10.md, "Data, fixed now").

The State Department's monitors at Jakarta Central and Jakarta South reached OpenAQ under two registrations each:
"StateAir" in 2016 (locations 2538 and 2537) and "AirNow" afterwards (8637 from 9 November 2016, 8320 from
3 October 2022). The data are US public domain. OpenAQ keeps every location's measurements as one gzipped CSV a day
in its AWS open-data bucket, readable without an account:
    https://openaq-data-archive.s3.amazonaws.com/records/csv.gz/locationid=<id>/year=<y>/month=<m>/location-<id>-<ymd>.csv.gz
Fetched once (no schedule), one file at a time, into data/revamp/raw/openaq/ (a rerun skips files on disk). Writes
data/revamp/embassy_hourly.csv with every PM2.5 row as published, and embassy_manifest.json with the file counts per
location and year. No cleaning here: the spec's rules (values below 0 or above 1,000 dropped, a day with at least 18
valid hours, and so on) are applied where the checks are computed.

    python3 pipeline/revamp_embassy.py
"""

from __future__ import annotations

import csv
import gzip
import io
import json
import re
import time
import urllib.request
from pathlib import Path

CASE = Path(__file__).resolve().parents[1]
REV = CASE / "data" / "revamp"
RAW = REV / "raw" / "openaq"
BUCKET = "https://openaq-data-archive.s3.amazonaws.com"
LOCATIONS = {2538: "central", 8637: "central", 2537: "south", 8320: "south"}


def get(url: str, tries: int = 4) -> bytes:
    for i in range(tries):
        try:
            with urllib.request.urlopen(url, timeout=60) as r:
                return r.read()
        except Exception:                                          # noqa: BLE001
            if i == tries - 1:
                raise
            time.sleep(5 * (i + 1))
    return b""


def keys(loc: int) -> list[str]:
    """Every daily file of a location, from the bucket's listing (1,000 keys a page)."""
    out, token = [], None
    while True:
        url = f"{BUCKET}/?list-type=2&prefix=records/csv.gz/locationid={loc}/"
        if token:
            url += "&continuation-token=" + urllib.request.quote(token, safe="")
        page = get(url).decode()
        out += re.findall(r"<Key>([^<]+\.csv\.gz)</Key>", page)
        m = re.search(r"<NextContinuationToken>([^<]+)</NextContinuationToken>", page)
        if not m:
            return out
        token = m.group(1)


def main() -> None:
    RAW.mkdir(parents=True, exist_ok=True)
    rows, manifest = [], {"source": BUCKET + "/records/csv.gz/", "licence": "US public domain (AirNow, StateAir)",
                          "fetched": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "locations": {}}
    for loc, site in LOCATIONS.items():
        ks = keys(loc)
        per_year: dict[str, int] = {}
        for k in ks:
            dest = RAW / k.split("records/csv.gz/", 1)[1]
            if not dest.exists():
                dest.parent.mkdir(parents=True, exist_ok=True)
                dest.write_bytes(get(f"{BUCKET}/{k}"))
            y = re.search(r"year=(\d{4})", k).group(1)
            per_year[y] = per_year.get(y, 0) + 1
            for r in csv.DictReader(io.StringIO(gzip.decompress(dest.read_bytes()).decode("utf-8"))):
                if r.get("parameter") == "pm25":
                    rows.append({"site": site, "location_id": loc, "sensor_id": r.get("sensors_id"),
                                 "datetime": r.get("datetime"), "value": r.get("value"), "units": r.get("units")})
        manifest["locations"][str(loc)] = {"site": site, "files": len(ks), "files_per_year": per_year}
        print(f"location {loc} ({site}): {len(ks)} daily files", flush=True)
    rows.sort(key=lambda r: (r["site"], r["datetime"], r["location_id"]))
    with open(REV / "embassy_hourly.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=["site", "location_id", "sensor_id", "datetime", "value", "units"])
        w.writeheader()
        w.writerows(rows)
    manifest["pm25_rows"] = len(rows)
    (REV / "embassy_manifest.json").write_text(json.dumps(manifest, indent=1))
    print(f"wrote data/revamp/embassy_hourly.csv ({len(rows):,} PM2.5 rows)", flush=True)


if __name__ == "__main__":
    main()
