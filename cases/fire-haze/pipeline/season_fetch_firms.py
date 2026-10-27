"""Season track: FIRMS active fires that the case's record does not hold yet.

    python season_fetch_firms.py noaa20     # -> data/raw/shared/firms_noaa20/   (C-1 here; PP-2 in the place track)
    python season_fetch_firms.py modis      # -> data/raw/season/firms_modis/    (AN-4b's separate MODIS report)

Routes (as the case's ingest_fires.py does): the per-country yearly bulk CSVs for whole years
(firms.modaps.eosdis.nasa.gov/data/country/<family>/<year>/<family>_<year>_Indonesia.csv), then the `area` API in
5-day windows over the case's box (95-119 E, 9 S-6 N) for 2026, standard processing (SP) where FIRMS has it and
near-real-time (NRT) after. Raw CSVs are kept as downloaded (never republished) and archived when processed.
NOAA-20: bulk 2019-2025 (viirs-jpss1), API 2026-01-01..2026-06-30 VIIRS_NOAA20_SP, 2026-07-01..latest VIIRS_NOAA20_NRT.
MODIS:   bulk 2001-2025 (modis, Collection 6.1), API 2026-01-01..2026-07-31 MODIS_SP, 2026-08-01..2026-10-16 MODIS_NRT.
"""
from __future__ import annotations

import io
import json
import sys
import time
from datetime import date, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import season_common as S  # noqa: E402

BULK = "https://firms.modaps.eosdis.nasa.gov/data/country/{fam}/{y}/{fam}_{y}_Indonesia.csv"
AREA = "https://firms.modaps.eosdis.nasa.gov/api/area/csv/{key}/{src}/95,-9,119,6/{days}/{start}"
AVAIL = "https://firms.modaps.eosdis.nasa.gov/api/data_availability/csv/{key}/ALL"

PLAN = {
    "noaa20": dict(dest=S.SHARED / "firms_noaa20", fam="viirs-jpss1", bulk=range(2019, 2026),
                   api=[("VIIRS_NOAA20_SP", "2026-01-01", "2026-06-30"), ("VIIRS_NOAA20_NRT", "2026-07-01", None)],
                   shared=True),
    "modis": dict(dest=S.RAW / "firms_modis", fam="modis", bulk=range(2001, 2026),
                  api=[("MODIS_SP", "2026-01-01", "2026-07-31"), ("MODIS_NRT", "2026-08-01", "2026-10-16")],
                  shared=False),
}


def get(url: str, timeout: int = 300):
    import requests
    for attempt in range(5):
        try:
            r = requests.get(url, timeout=timeout)
            if r.status_code == 200:
                return r
            S.log(f"  HTTP {r.status_code} {url.split('?')[0][-80:]}: {r.text[:120]}")
        except Exception as exc:                            # noqa: BLE001
            S.log(f"  {type(exc).__name__} {exc}")
        time.sleep(15 * (attempt + 1))
    raise RuntimeError(f"failed: {url[-80:]}")


def main(which: str) -> None:
    import pandas as pd
    p = PLAN[which]
    dest: Path = p["dest"]
    dest.mkdir(parents=True, exist_ok=True)
    marker_dl = dest.parent / f"{dest.name}.downloading"
    marker_done = dest.parent / f"{dest.name}.done"
    if p["shared"]:
        if marker_done.exists():
            S.log(f"{dest.name}: already done")
            return
        marker_dl.write_text(f"season track, started {time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())}\n")
    key = S.env("FIRMS_MAP_KEY")
    avail = pd.read_csv(io.StringIO(get(AVAIL.format(key=key)).text))
    avail = {r.data_id: (r.min_date, r.max_date) for r in avail.itertuples()}
    manifest = {"bulk": {}, "api": [], "availability": {k: v for k, v in avail.items()
                                                       if k.startswith(("VIIRS_NOAA20", "MODIS"))}}
    for y in p["bulk"]:
        f = dest / f"{p['fam']}_{y}_Indonesia.csv"
        if not f.exists():
            r = get(BULK.format(fam=p["fam"], y=y), timeout=900)
            f.write_bytes(r.content)
            S.log(f"  bulk {f.name}: {len(r.content)/1e6:.1f} MB")
        manifest["bulk"][str(y)] = {"file": f.name, "url": BULK.format(fam=p["fam"], y=y), "bytes": f.stat().st_size}
    for src, a, b in p["api"]:
        end = date.fromisoformat(b or avail[src][1])
        end = min(end, date.fromisoformat(avail[src][1]))
        cur = date.fromisoformat(a)
        while cur <= end:
            days = min(5, (end - cur).days + 1)
            f = dest / f"{src}_{cur.isoformat()}_{days}.csv"
            if not f.exists():
                r = get(AREA.format(key=key, src=src, days=days, start=cur.isoformat()))
                txt = r.text
                if txt.lstrip().lower().startswith(("invalid", "<")):
                    raise RuntimeError(f"{src} {cur}: {txt[:120]}")
                f.write_text(txt)
                time.sleep(0.5)
            manifest["api"].append({"source": src, "start": cur.isoformat(), "days": days, "file": f.name})
            cur += timedelta(days=days)
        S.log(f"  api {src}: {a} -> {end}")
    manifest["url_api"] = AREA.replace("{key}", "<MAP_KEY>")
    manifest["fetched_utc"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    manifest["note"] = ("FIRMS VIIRS/MODIS active fires, raw as downloaded (bulk = Indonesia only; API = box "
                        "95-119E, 9S-6N). NASA open data; compute from it, do not republish the raw files. "
                        "NRT rows have no 'type' field: apply the case's static mask (ingest_fires.clean).")
    (dest / "manifest.json").write_text(json.dumps(manifest, indent=1))
    if p["shared"]:
        marker_done.write_text(f"season track, finished {manifest['fetched_utc']}; see {dest.name}/manifest.json\n")
        marker_dl.unlink(missing_ok=True)
    S.log(f"{which}: done -> {dest}")


if __name__ == "__main__":
    main(sys.argv[1])
