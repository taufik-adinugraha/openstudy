"""Revamp (spec revamp-2026-10): fetch the public files that E-3, E-4 and the page's series read.

Each file is kept as downloaded under data/revamp/raw/<source>/, and data/revamp/raw/manifest.json
records for each: the URL (the BPS key replaced by <BPS_API_KEY>), bytes, sha256, HTTP status and
the UTC time. A file already on disk is not fetched again unless --refresh is given.

Light by design: a few dozen small requests, one at a time. No request goes to data.chc.ucsb.edu
(operation O-3): the rainfall comes from the case's archived CHIRPS cubes.

    python3 -I revamp_fetch.py [noaa] [wb] [fx] [bps] [bpspub] [--refresh]
"""

from __future__ import annotations

import datetime as dt
import hashlib
import json
import re
import sys
import time
import urllib.request
from pathlib import Path

PIPELINE = Path(__file__).resolve().parent
ROOT = PIPELINE.parent
REPO = ROOT.parents[1]
RAW = ROOT / "data" / "revamp" / "raw"
MANIFEST = RAW / "manifest.json"
UA = "openstudy-research (non-commercial; https://openstudy.id)"

NOAA = {
    "noaa_cpc/RONI.ascii.txt": "https://www.cpc.ncep.noaa.gov/data/indices/RONI.ascii.txt",
    "noaa_cpc/oni.ascii.txt": "https://www.cpc.ncep.noaa.gov/data/indices/oni.ascii.txt",
    "noaa_cpc/wksst9120.for": "https://www.cpc.ncep.noaa.gov/data/indices/wksst9120.for",
    "noaa_psl/dmi.had.long.data": "https://psl.noaa.gov/gcos_wgsp/Timeseries/Data/dmi.had.long.data",
    "noaa_osmc/dmi.nc": "https://stateoftheocean.osmc.noaa.gov/sur/data/dmi.nc",
}
WB = {  # the October 2026 workbook (updated 2 October 2026), the URL the research recorded (prices.md S1)
    "world_bank/CMO-Historical-Data-Monthly.xlsx":
        "https://thedocs.worldbank.org/en/doc/74e8be41ceb20fa0da750cda2f6b9e4e-0050012026/related/"
        "CMO-Historical-Data-Monthly.xlsx",
}
BPS_API = "https://webapi.bps.go.id/v1/api/"
BPS_VARS = {  # var: years
    2345: range(2018, 2027),     # national monthly production (padi, jagung), t GKG
    2504: range(2024, 2027),     # harvested area by province, monthly (latest vintage only)
    2506: range(2024, 2027),     # production by province, monthly (latest vintage only)
    1498: range(2018, 2026),     # area, yield, production by province, annual
    1718: range(2018, 2027),     # food-crop farmers' terms of trade (2018 = 100)
    295: range(2017, 2027),      # wholesale rice price, national
    500: range(2014, 2025),      # mill-gate rice price by quality (to 2023)
    2277: range(2024, 2027),     # mill-gate rice price by quality, 4 classes (2024-)
}
BPS_PUBS = {  # BPS, "Luas Panen dan Produksi Padi di Indonesia <year>" (pub_id from the WebAPI publication list)
    2019: "21930121d1e4d09459f7e195",
    2021: "c52d5cebe530c363d0ea4198",
    2022: "a78164ccd3ad09bdc88e70a2",
    2024: "c9aa01258cbe8b4b0b974baf",
}


def bps_key() -> str:
    for line in (REPO / ".env").read_text().splitlines():
        if line.startswith("BPS_API_KEY="):
            return line.split("=", 1)[1].strip().strip('"').strip("'")
    raise SystemExit("no BPS_API_KEY in .env")


def load_manifest() -> dict:
    return json.loads(MANIFEST.read_text()) if MANIFEST.exists() else {}


def save_manifest(m: dict) -> None:
    MANIFEST.write_text(json.dumps(dict(sorted(m.items())), indent=1))


def get(url: str, dest: Path, m: dict, shown_url: str | None = None, refresh: bool = False) -> bytes | None:
    rel = str(dest.relative_to(RAW))
    if dest.exists() and not refresh:
        body = dest.read_bytes()
        if rel not in m:                  # placed by hand earlier in the session: record it all the same
            m[rel] = {"url": shown_url or url, "status": "on disk",
                      "fetched_utc": dt.datetime.fromtimestamp(dest.stat().st_mtime, dt.timezone.utc)
                      .strftime("%Y-%m-%dT%H:%M:%SZ"),
                      "bytes": len(body), "sha256": hashlib.sha256(body).hexdigest()}
        return body
    dest.parent.mkdir(parents=True, exist_ok=True)
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    status, body = None, None
    for attempt in range(3):
        try:
            with urllib.request.urlopen(req, timeout=180) as r:
                status, body = r.status, r.read()
            break
        except Exception as e:                                     # noqa: BLE001
            status = getattr(e, "code", type(e).__name__)
            time.sleep(4 * (attempt + 1))
    m[rel] = {"url": shown_url or url, "status": status,
              "fetched_utc": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")}
    if body is None:
        print(f"  FAILED {rel}: {status}")
        return None
    dest.write_bytes(body)
    m[rel].update({"bytes": len(body), "sha256": hashlib.sha256(body).hexdigest()})
    print(f"  {rel}: {len(body):,} bytes")
    return body


def bps_api(path: str, dest: Path, m: dict, key: str, refresh: bool) -> dict | None:
    url = f"{BPS_API}{path.strip('/')}/key/{key}/"
    b = get(url, dest, m, shown_url=f"{BPS_API}{path.strip('/')}/key/<BPS_API_KEY>/", refresh=refresh)
    return json.loads(b) if b else None


def main() -> None:
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    refresh = "--refresh" in sys.argv
    groups = args or ["noaa", "wb", "fx", "bps", "bpspub"]
    m = load_manifest()
    try:
        if "noaa" in groups:
            for rel, url in NOAA.items():
                get(url, RAW / rel, m, refresh=refresh)
        if "wb" in groups:
            for rel, url in WB.items():
                get(url, RAW / rel, m, refresh=refresh)
        if "fx" in groups:            # ECB euro reference rates, cross-rated to USD by the Frankfurter service
            url = f"https://api.frankfurter.app/2017-01-01..{dt.date.today().isoformat()}?from=USD&to=IDR"
            get(url, RAW / "ecb_frankfurter" / "usd_idr_daily.json", m, refresh=refresh)
        if "bps" in groups or "bpspub" in groups:
            key = bps_key()
        if "bps" in groups:
            for var, years in BPS_VARS.items():
                for y in years:
                    bps_api(f"list/model/data/lang/ind/domain/0000/var/{var}/th/{y - 1900}",
                            RAW / "bps_api" / f"var{var}_{y}.json", m, key, refresh)
            bps_api("view/model/statictable/lang/ind/domain/0000/id/1043",
                    RAW / "bps_api" / "statictable_1043.json", m, key, refresh)
            for page in (1, 2):
                j = bps_api(f"list/model/pressrelease/lang/ind/domain/0000/keyword/nilai%20tukar%20petani/page/{page}",
                            RAW / "bps_api" / f"pressrelease_ntp_p{page}.json", m, key, refresh)
            # NTP releases whose abstract leaves out the mill-gate prices: the release PDF has them
            for p in (1, 2):
                f = RAW / "bps_api" / f"pressrelease_ntp_p{p}.json"
                if not f.exists():
                    continue
                for r in (json.loads(f.read_text()).get("data") or [None, []])[1]:
                    a = re.sub(r"<[^>]+>", " ", r.get("abstract") or "")
                    if r.get("rl_date", "") >= "2025-01-01" and "penggilingan" not in a and r.get("pdf"):
                        get(r["pdf"], RAW / "bps_brs" / f"{r['rl_date']}_{r['brs_id']}.pdf", m, refresh=refresh)
        if "bpspub" in groups:
            for year, pub in BPS_PUBS.items():
                j = bps_api(f"view/model/publication/lang/ind/domain/0000/id/{pub}",
                            RAW / "bps_pub" / f"pub_{year}.json", m, key, refresh)
                pdf = ((j or {}).get("data") or {}).get("pdf")
                if pdf:
                    get(pdf, RAW / "bps_pub" / f"luas_panen_produksi_padi_{year}.pdf", m, refresh=refresh)
    finally:
        save_manifest(m)


if __name__ == "__main__":
    main()
