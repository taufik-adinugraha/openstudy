"""List every TROPOMI NO2 granule (GES DISC, collection version 2) that crosses
the Jakarta + control-box subset box, 2018-04-30 to today. Metadata only.

Writes data/raw/air/cmr_granules.json: one row per granule with its file name,
start time, processing stream (RPRO/OFFL), processor version and orbit.
"""

from __future__ import annotations

import json
import sys

import requests

import air_common as C

CMR = "https://cmr.earthdata.nasa.gov/search/granules.json"


def parse(name: str) -> dict:
    # S5P_RPRO_L2__NO2____20190605T050658_20190605T064828_08510_03_020400_20221105T171059.nc
    p = name.split("_")
    stream = p[1]
    start = [x for x in p if len(x) == 15 and x[8] == "T"][0]
    tail = name[:-3].split("_")[-4:]          # orbit, collection, processor, production time
    return {"file": name, "stream": stream, "start": start, "orbit": int(tail[0]),
            "collection": tail[1], "processor": tail[2], "produced": tail[3]}


def main() -> None:
    w, s, e, n = C.SUBSET_BOX
    params = {
        "collection_concept_id": C.NO2_COLLECTION,
        "bounding_box": f"{w},{s},{e},{n}",
        "temporal": "2018-04-30T00:00:00Z,2026-12-31T23:59:59Z",
        "page_size": 2000,
        "sort_key": "start_date",
    }
    rows, after = [], None
    while True:
        h = {"CMR-Search-After": after} if after else {}
        r = requests.get(CMR, params=params, headers=h, timeout=120)
        r.raise_for_status()
        ent = r.json()["feed"]["entry"]
        for x in ent:
            name = x.get("producer_granule_id") or x["title"]
            if not name.endswith(".nc"):
                name = name + ".nc" if not name.endswith(".nc") else name
            row = parse(name)
            row["size_mb"] = float(x.get("granule_size") or 0)
            row["time_start"] = x.get("time_start")
            rows.append(row)
        after = r.headers.get("CMR-Search-After")
        print(f"page: {len(ent)} granules, total {len(rows)}", flush=True)
        if not ent or not after:
            break
    C.RAW.mkdir(parents=True, exist_ok=True)
    out = C.RAW / "cmr_granules.json"
    out.write_text(json.dumps({"collection": C.NO2_COLLECTION, "box": C.SUBSET_BOX,
                               "granules": rows}, indent=0))
    # version timeline
    seen = {}
    for g in rows:
        key = (g["stream"], g["processor"])
        seen.setdefault(key, [g["start"][:8], g["start"][:8], 0])
        seen[key][1] = g["start"][:8]
        seen[key][2] += 1
    for k, v in sorted(seen.items(), key=lambda kv: kv[1][0]):
        print(k, v)
    print(f"wrote {out} ({len(rows)} granules)", file=sys.stderr)


if __name__ == "__main__":
    main()
