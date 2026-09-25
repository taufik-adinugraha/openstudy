"""Save the live-only air-quality feeds every hour, because nobody publishes their history.

Indonesia's ministry network (ISPU), Jakarta's own network, Hanoi's network, Thailand's Air4Thai
current feed (its history API keeps about 3 months) and Malaysia's index publish the latest values
only. Each run stores each feed's raw response, compressed, under data/live/<feed>/<UTC hour>.json.gz.
Public endpoints only, a plain client identity, one request per feed per hour. Sites that block
scripted clients (BMKG) are not polled. Air4Thai is not polled either: its server's certificate chain
is incomplete (verification fails) and OpenAQ already archives it hourly. Run from cron on the research VM; a failed feed is logged
and skipped, never retried in a loop.
"""

from __future__ import annotations

import gzip
import json
import time
from pathlib import Path

import urllib.request

DATA = Path(__file__).resolve().parents[1] / "data" / "live"
FEEDS = {
    "ispu_stations": "https://ispu.kemenlh.go.id/apimobile/v1/getStations",
    "jakarta_udara": "https://udara.jakarta.go.id/",
    "hanoi_48": "https://moitruongthudo.vn/public/dailystat/48",
    "hanoi_49": "https://moitruongthudo.vn/public/dailystat/49",
    "hanoi_14": "https://moitruongthudo.vn/public/dailystat/14",
    "hanoi_15": "https://moitruongthudo.vn/public/dailystat/15",
    "malaysia_apims": ("https://eqms.doe.gov.my/api3/publicmapproxy/PUBLIC_DISPLAY/CAQM_MCAQM_Current_Reading/"
                       "MapServer/0/query?where=1%3D1&outFields=*&f=json"),
    "singapore_pm25": "https://api-open.data.gov.sg/v2/real-time/api/pm25",
}


def main() -> None:
    stamp = time.strftime("%Y%m%dT%H00Z", time.gmtime())
    log = []
    for name, url in FEEDS.items():
        dest = DATA / name / f"{stamp}.json.gz"
        if dest.exists():
            continue
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "openstudy-research (air-quality archive)"})
            body = urllib.request.urlopen(req, timeout=60).read()
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_bytes(gzip.compress(body))
            log.append({"feed": name, "bytes": len(body), "ok": True})
        except Exception as e:                                    # noqa: BLE001
            log.append({"feed": name, "ok": False, "error": f"{type(e).__name__}: {str(e)[:120]}"})
    DATA.mkdir(parents=True, exist_ok=True)
    with open(DATA / "poll.log", "a") as f:
        f.write(json.dumps({"hour": stamp, "feeds": log}) + "\n")


if __name__ == "__main__":
    main()
