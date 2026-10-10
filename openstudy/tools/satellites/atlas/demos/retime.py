"""Bring an existing demo manifest up to the demo scripts' current rules, without re-running them.

The scripts were changed on 10 October 2026 after the facts review:
  * demos 1, 2 and 3 now give each Sentinel-2 scene the time its tile was recorded (SENSING_TIME in
    the granule's MTD_TL.xml, read by common.tile_sensing_time), not the item's `datetime`, which is
    the start of the whole datatake far up the track;
  * demo 5's two citations carry the collection titles exactly as NASA's CMR gives them;
  * demo 6 writes the micrometre sign (0.64 µm, not "um").
Re-running the demos would rebuild every picture from the archives (gigabytes, on the research
machine) to change only these fields. This applies the same rules to a manifest in place: it
fetches only the small tile metadata files, and everything else stays byte for byte.

    python3 -I retime.py [MANIFEST ...]

With no argument it updates openstudy/src/data/atlas-demos.json. Standard library only; reads are
anonymous (Planetary Computer SAS tokens). It sets values, so a second run changes nothing.
"""
from __future__ import annotations

import datetime as dt
import json
import re
import sys
import urllib.request
from pathlib import Path

PC_STAC = "https://planetarycomputer.microsoft.com/api/stac/v1"
PC_SAS = "https://planetarycomputer.microsoft.com/api/sas/v1/token"
UA = {"User-Agent": "openstudy-atlas-demos/1.0 (+https://openstudy.id)"}
COLL = "sentinel-2-l2a"
DEFAULT = Path(__file__).resolve().parents[4] / "src" / "data" / "atlas-demos.json"
CITATIONS = {
    "VJ202MOD": "VCST Team (2025). VIIRS/JPSS2 Moderate Resolution 6-Min L1B Swath 750 m V2.1. NASA LAADS DAAC. "
                "doi:10.5067/VIIRS/VJ202MOD.021",
    "VJ203MOD": "VCST Team (2025). VIIRS/JPSS2 Moderate Resolution Terrain-Corrected Geolocation 6-Min L1 Swath 750m "
                "V2.1. NASA LAADS DAAC. doi:10.5067/VIIRS/VJ203MOD.021",
}


def get(url: str) -> bytes:
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=120) as r:
        return r.read()


_token = None


def sign(href: str) -> str:
    global _token
    if _token is None:
        _token = json.loads(get(f"{PC_SAS}/{COLL}"))["token"]
    return f"{href}{'&' if '?' in href else '?'}{_token}"


_seen: dict[str, str] = {}


def sensing_time(item_id: str) -> str:
    """The same rule as common.tile_sensing_time: the tile's own SENSING_TIME, to the second, UTC."""
    if item_id not in _seen:
        item = json.loads(get(f"{PC_STAC}/collections/{COLL}/items/{item_id}"))
        xml = get(sign(item["assets"]["granule-metadata"]["href"])).decode("utf-8", "replace")
        m = re.search(r"<SENSING_TIME[^>]*>\s*([0-9T:.\-]+)Z?\s*</SENSING_TIME>", xml)
        if not m:
            sys.exit(f"no SENSING_TIME for {item_id}")
        _seen[item_id] = m.group(1).split(".")[0] + "Z"
        print(f"  {item_id}: {_seen[item_id]} (datatake start {item['properties']['datetime']})")
    return _seen[item_id]


def local_time(iso: str, hours: float = 8, zone: str = "WITA") -> str:
    """As common.local_time: '2026-09-13T02:40:11Z' -> '10:40 WITA (UTC+8), 13 September 2026'."""
    t = dt.datetime.fromisoformat(iso.replace("Z", "+00:00")) + dt.timedelta(hours=hours)
    return f"{t:%H:%M} {zone} (UTC+{hours:g}), {t.day} {t:%B %Y}"


def retime(doc: dict) -> None:
    D = doc["demos"]
    g = D["grid"]
    t = sensing_time(g["scene"]["item_id"])
    g["acquired_utc"], g["acquired_local"] = t, local_time(t)
    lv = D["levels"]
    t = sensing_time(lv["scene"]["level_2a"]["item_id"])
    lv["acquired_utc"], lv["acquired_local"] = t, local_time(t)
    mo = D["mosaic"]
    items = mo["scene"]["items"]
    times = []
    for i, it in enumerate(items):
        t = sensing_time(it["item_id"])
        it["acquired_utc"] = t
        times.append(t)
        for f in mo["files"]:
            if f.get("role") == "scene" and f.get("scene") == i:
                f["what"] = f"true colour, {it['satellite']}, {t[:16].replace('T', ' ')} UTC"
    mo["acquired_utc"] = times
    mo["acquired_local"] = [local_time(t) for t in times]
    tt = [dt.datetime.fromisoformat(t.replace("Z", "+00:00")) for t in times]
    for pair in mo.get("same_day_pairs") or []:
        i, j = pair["scenes"]
        pair["minutes_apart"] = round((tt[j] - tt[i]).total_seconds() / 60, 1)
    sw = D["swath"]
    sw["citations"] = [CITATIONS[k] for k in ("VJ202MOD", "VJ203MOD")]
    ge = D["geostationary"]
    ge["instrument"] = ge["instrument"].replace("0.64 um", "0.64 µm")


def main() -> int:
    paths = [Path(p) for p in sys.argv[1:]] or [DEFAULT]
    for p in paths:
        raw = p.read_text()
        doc = json.loads(raw)
        retime(doc)
        text = json.dumps(doc, ensure_ascii=False, indent=1) + ("\n" if raw.endswith("\n") else "")
        if text != raw:
            p.write_text(text)
            print(f"  wrote {p}")
        else:
            print(f"  {p} unchanged")
    return 0


if __name__ == "__main__":
    sys.exit(main())
