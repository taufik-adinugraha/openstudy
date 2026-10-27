"""ERA5 for the October 2026 revamp (spec/revamp-2026-10.md): the fields the transport case's requests do not cover.

The transport case fetches, over the same box, 10 m wind, boundary-layer height and solar radiation at 06 UTC and
hourly rain from December 2018 (cases/transport/pipeline/air_era5_fetch.py). This adds:
  - the same 06 UTC fields for 2016-2018, and hourly rain for 2016-2017 (A-1's weather-adjusted variant, A-2, M-4);
  - boundary-layer height at 00, 06, 12 and 18 UTC for 2016-2025 (A-2's mixing depth).
Fetched once (no schedule) into data/revamp/raw/era5/, one request at a time. The CDS account is shared with the
transport case, so a request is sent only when the account has none queued; job ids are kept in jobs.json so a
rerun re-attaches instead of submitting twice.

    uv run --no-project --with ecmwf-datastores-client python pipeline/revamp_era5.py
"""

from __future__ import annotations

import json
import os
import time
from pathlib import Path

CASE = Path(__file__).resolve().parents[1]
REPO = CASE.parents[1]
OUT = CASE / "data" / "revamp" / "raw" / "era5"
DATASET = "reanalysis-era5-single-levels"
AREA = [-5.75, 105.75, -6.5, 107.0]      # N, W, S, E: the transport case's ERA5_AREA, so both cases share the cells


def load_env() -> None:
    """Read the repo-root .env into os.environ without printing anything."""
    for line in (REPO / ".env").read_text().splitlines():
        line = line.strip()
        if line and not line.startswith("#") and "=" in line:
            k, v = line.split("=", 1)
            os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))


def requests() -> list[tuple[str, dict]]:
    days = [f"{d:02d}" for d in range(1, 32)]
    months = [f"{m:02d}" for m in range(1, 13)]
    base = {"product_type": ["reanalysis"], "area": AREA, "data_format": "netcdf", "download_format": "unarchived"}
    return [
        ("aq_a_2016_2018", dict(base, year=["2016", "2017", "2018"], month=months, day=days, time=["06:00"],
                                variable=["10m_u_component_of_wind", "10m_v_component_of_wind",
                                          "boundary_layer_height", "surface_solar_radiation_downwards"])),
        ("aq_rain_2016_2017", dict(base, year=["2016", "2017"], month=months, day=days,
                                   time=[f"{h:02d}:00" for h in range(24)], variable=["total_precipitation"])),
        ("aq_blh4_2016_2025", dict(base, year=[str(y) for y in range(2016, 2026)], month=months, day=days,
                                   time=["00:00", "06:00", "12:00", "18:00"], variable=["boundary_layer_height"])),
    ]


def main() -> None:
    from ecmwf.datastores import Client

    load_env()
    OUT.mkdir(parents=True, exist_ok=True)
    client = Client(url=os.environ["CDS_API_URL"], key=os.environ["CDS_API_KEY"])
    jf = OUT / "jobs.json"
    jobs = json.loads(jf.read_text()) if jf.exists() else {}
    say = lambda *a: print(time.strftime("%H:%M:%S"), *a, flush=True)  # noqa: E731
    for tag, req in requests():
        if (OUT / f"{tag}.nc").exists():
            say("on disk:", tag)
            continue
        cost = client.estimate_costs(DATASET, req)
        if cost["cost"] > cost["limit"]:
            raise SystemExit(f"{tag}: cost {cost['cost']:,.0f} is over the limit {cost['limit']:,.0f}")
        while True:
            if tag not in jobs:
                try:
                    busy = client.get_jobs(limit=20, status=["accepted", "running"]).request_ids
                except Exception:                                  # noqa: BLE001
                    busy = ["?"]
                if busy:
                    time.sleep(120)
                    continue
                jobs[tag] = client.submit(DATASET, req).request_id
                jf.write_text(json.dumps(jobs, indent=1))
                say("submitted", tag, f"(cost {cost['cost']:,.0f})")
                time.sleep(30)
            try:
                rem = client.get_remote(jobs[tag])
                st = rem.status
            except Exception as exc:                               # job no longer known: submit again
                say("lookup failed", tag, type(exc).__name__)
                del jobs[tag]
                jf.write_text(json.dumps(jobs, indent=1))
                continue
            if st == "successful":
                tmp = OUT / f"{tag}.part"
                try:
                    rem.download(str(tmp))
                except Exception as exc:                           # result expired or transfer broke: submit again
                    say("download failed", tag, type(exc).__name__)
                    del jobs[tag]
                    jf.write_text(json.dumps(jobs, indent=1))
                    continue
                tmp.rename(OUT / f"{tag}.nc")
                say("got", tag, (OUT / f"{tag}.nc").stat().st_size, "bytes")
                del jobs[tag]
                jf.write_text(json.dumps(jobs, indent=1))
                break
            if st in ("rejected", "failed", "dismissed", "deleted"):  # the slot was taken, or the job broke: again
                say(st, tag)
                del jobs[tag]
                jf.write_text(json.dumps(jobs, indent=1))
                time.sleep(120)
                continue
            time.sleep(60)
    say("all revamp ERA5 requests on disk")


if __name__ == "__main__":
    main()
