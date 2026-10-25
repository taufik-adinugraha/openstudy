"""M-14: list the TROPOMI NO2 granules (GES DISC, collection version 2) crossing the four parks' rings.

Metadata only, from NASA CMR (no credentials needed). The subset box is the bounding box of the four 30-60 km
rings fixed by revamp_who_parks_osm.py. Same approach as cases/transport/pipeline/air_granules.py.
Writes data/revamp/raw/who/tropomi/cmr_granules.json.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import requests

import revamp_who_common as C

CMR = "https://cmr.earthdata.nasa.gov/search/granules.json"
NO2_COLLECTION = "C2089270961-GES_DISC"          # S5P_L2__NO2____HiR version 2 (as in the transport case)
START = "2018-05-01T00:00:00Z"                   # spec M-14: "May 2018 onward"
END = "2026-10-25T23:59:59Z"


def subset_box() -> tuple[float, float, float, float]:
    meta = json.loads((C.WHO / "parks_outlines_meta.json").read_text())
    b = [p["bounds_lonlat"] for p in meta["parks"].values()]
    return (round(min(x[0] for x in b) - 0.05, 2), round(min(x[1] for x in b) - 0.05, 2),
            round(max(x[2] for x in b) + 0.05, 2), round(max(x[3] for x in b) + 0.05, 2))


def parse(name: str) -> dict:
    p = name.split("_")
    start = [x for x in p if len(x) == 15 and x[8] == "T"][0]
    tail = name[:-3].split("_")[-4:]
    return {"file": name, "stream": p[1], "start": start, "orbit": int(tail[0]), "collection": tail[1],
            "processor": tail[2], "produced": tail[3]}


def main() -> None:
    w, s, e, n = subset_box()
    params = {"collection_concept_id": NO2_COLLECTION, "bounding_box": f"{w},{s},{e},{n}",
              "temporal": f"{START},{END}", "page_size": 2000, "sort_key": "start_date"}
    rows, after = [], None
    while True:
        h = {"CMR-Search-After": after} if after else {}
        r = requests.get(CMR, params=params, headers=h, timeout=120)
        r.raise_for_status()
        ent = r.json()["feed"]["entry"]
        for x in ent:
            name = x.get("producer_granule_id") or x["title"]
            if not name.endswith(".nc"):
                name += ".nc"
            row = parse(name)
            row["size_mb"] = float(x.get("granule_size") or 0)
            rows.append(row)
        after = r.headers.get("CMR-Search-After")
        if not ent or not after:
            break
    out = C.RAW / "tropomi"
    out.mkdir(parents=True, exist_ok=True)
    (out / "cmr_granules.json").write_text(json.dumps({"collection": NO2_COLLECTION, "box_wsen": [w, s, e, n],
                                                       "temporal": [START, END], "listed_utc": C.now_utc(),
                                                       "granules": rows}))
    streams = {}
    for g in rows:
        k = (g["stream"], g["processor"])
        streams.setdefault(k, [g["start"][:8], g["start"][:8], 0])
        streams[k][1] = g["start"][:8]
        streams[k][2] += 1
    print(f"box {w},{s},{e},{n}: {len(rows)} granules, {len({g['orbit'] for g in rows})} orbits")
    for k, v in sorted(streams.items(), key=lambda kv: kv[1][0]):
        print("  ", k, v)


if __name__ == "__main__":
    main()
