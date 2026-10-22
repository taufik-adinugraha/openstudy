"""TomTom Traffic Index 2025 for Jakarta, as published on its city page, written as the case's record (D-T7, D-T9).

    python3 pipeline/tomtom.py      # reads data/raw/tomtom/jakarta_2025.html, writes data/records/tomtom_2025.json

Only the values the page publishes are read: the page's own component properties (Astro serialises them as
[type, value] pairs, HTML-escaped). TomTom's API is never called, and the key the page carries is never used.

Reuse: TomTom allows non-commercial use of the index contents "with clear reference to TomTom International BV as its
main source" (https://www.tomtom.com/traffic-index/press/). openstudy.id is non-commercial; every use carries CREDIT.

Fields, as TomTom names them: c is the congestion level in percent (extra travel time over free flow), v the average
speed and fv the free-flow speed, both km/h. "center" is the city centre, "metro" the metropolitan area. Highways are
TomTom's top road class (largely the toll network in Jakarta); nonHighways all other roads.
"""
import html
import json
import re
from pathlib import Path

CASE = Path(__file__).resolve().parents[1]
RAW = CASE / "data" / "raw" / "tomtom"
OUT = CASE / "data" / "records"
URL = "https://www.tomtom.com/traffic-index/city/jakarta/"
CREDIT = "TomTom Traffic Index, TomTom International BV"


def dec(x):
    """Astro's serialised props: [0, value] plain, [1, [...]] array."""
    if isinstance(x, list) and len(x) == 2 and isinstance(x[0], int):
        t, v = x
        if t == 0:
            return {k: dec(val) for k, val in v.items()} if isinstance(v, dict) else v
        if t == 1:
            return [dec(i) for i in v]
        return v
    if isinstance(x, dict):
        return {k: dec(v) for k, v in x.items()}
    return x


def main() -> None:
    page = (RAW / "jakarta_2025.html").read_text(encoding="utf-8", errors="replace")
    blob = None
    for p in re.findall(r'props="([^"]*)"', page):
        try:
            d = dec(json.loads(html.unescape(p)))
        except (ValueError, TypeError):
            continue
        if isinstance(d, dict) and isinstance(d.get("traffic"), dict) and "center" in d["traffic"]:
            blob = d
            break
    if blob is None:
        raise SystemExit("the page no longer carries the traffic properties; read it again before going on")
    rec = {"credit": CREDIT, "url": URL, "edition": "2025 data, published 20 January 2026",
           "retrieved": (RAW / "jakarta_2025.html").stat().st_mtime,
           "fields": {"c": "congestion level, % extra travel time over free flow", "v": "average speed, km/h",
                      "fv": "free-flow speed, km/h"},
           "current": blob["traffic"], "previous": blob.get("trafficPrevious")}
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "tomtom_2025.json").write_text(json.dumps(rec, indent=1))
    c = rec["current"]["center"]
    print(f"tomtom_2025.json: centre {c['all']['base']['c']}% , {c['all']['base']['v']} km/h (free flow "
          f"{c['all']['base']['fv']}); highways at {c['highways']['pm']['time']}:00 {c['highways']['pm']['v']} km/h; "
          f"{len(c['all']['weekHour'])} hours of the week")


if __name__ == "__main__":
    main()
