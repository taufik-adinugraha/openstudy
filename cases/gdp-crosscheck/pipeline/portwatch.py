"""IMF PortWatch: daily port calls and AIS-estimated cargo for every Indonesian port.

Two public ArcGIS feature layers (config.PORTWATCH), no key. The port list is read first and
filtered to Indonesia; daily rows are then paged through by port. Field names are taken from the
service's own metadata rather than assumed. Raw pages are kept in data/raw/portwatch/.
Writes data/indicators/portwatch_ports.parquet and data/indicators/portwatch.parquet. Loads only.
"""

from __future__ import annotations

import json
import time

import pandas as pd
import requests

from config import DATA, PORTWATCH, RAW

UA = {"User-Agent": "openstudy-research"}
PAGE = 2000


def query(url: str, where: str, dest, offset: int = 0) -> dict:
    params = {"where": where, "outFields": "*", "f": "json", "resultOffset": offset,
              "resultRecordCount": PAGE, "orderByFields": "ObjectId"}
    for attempt in range(5):
        try:
            r = requests.get(url, params=params, headers=UA, timeout=180)
            r.raise_for_status()
            j = r.json()
            if "error" in j:
                raise ValueError(j["error"])
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_text(json.dumps(j))
            return j
        except (requests.RequestException, ValueError):
            time.sleep(10 * (attempt + 1))
    raise SystemExit(f"PortWatch query failed: {url} {where} offset {offset}")


def all_rows(url: str, where: str, tag: str) -> pd.DataFrame:
    rows, offset = [], 0
    while True:
        j = query(url, where, RAW / "portwatch" / f"{tag}_{offset}.json", offset)
        feats = j.get("features") or []
        rows += [f["attributes"] for f in feats]
        if not j.get("exceededTransferLimit") and len(feats) < PAGE:
            break
        offset += len(feats)
    return pd.DataFrame(rows)


def main() -> None:
    iso = PORTWATCH["country_iso3"]
    ports = all_rows(PORTWATCH["ports"], f"ISO3 = '{iso}'", "ports")
    if ports.empty:
        raise SystemExit("no Indonesian ports returned; check the ISO3 field name in the port layer")
    out = DATA / "indicators"
    out.mkdir(parents=True, exist_ok=True)
    ports.to_parquet(out / "portwatch_ports.parquet", index=False)
    daily = all_rows(PORTWATCH["daily"], f"ISO3 = '{iso}'", "daily")
    daily.to_parquet(out / "portwatch.parquet", index=False)
    print(f"  {len(ports)} Indonesian ports; {len(daily)} daily rows; fields {list(daily.columns)[:14]}")


if __name__ == "__main__":
    main()
