"""Keep every monthly vintage of BPS's rice figures, including its 3-month "potensi" forecast.

BPS's web API holds only the latest vintage of var 2504 (harvested area by province, monthly,
with the next 3 months as potensi) and var 2506 (production). To score any harvest outlook against
BPS's own forecast later, each vintage has to be saved when it is live. Run daily from cron; a
vintage is saved only when its content changes (hash), under data/bps_vintages/<var>/<UTC date>.json.
"""

from __future__ import annotations

import hashlib
import json
import time
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data" / "bps_vintages"
REPO = ROOT.parents[1]
VARS = {2504: "harvested area by province, monthly (+ potensi)", 2506: "production by province, monthly (+ potensi)"}


def key() -> str:
    for line in open(REPO / ".env"):
        if line.startswith("BPS_API_KEY="):
            return line.split("=", 1)[1].strip().strip('"')
    raise SystemExit("no BPS key")


def main() -> None:
    k = key()
    year = int(time.strftime("%Y"))
    for var in VARS:
        for y in (year - 1, year):
            url = f"https://webapi.bps.go.id/v1/api/list/model/data/lang/ind/domain/0000/var/{var}/th/{y - 1900}/key/{k}/"
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) openstudy-research"})
            try:
                body = urllib.request.urlopen(req, timeout=120).read()
            except Exception as e:                                         # noqa: BLE001
                print(f"var {var} {y}: {type(e).__name__}")
                continue
            h = hashlib.sha256(body).hexdigest()[:16]
            d = OUT / str(var) / str(y)
            d.mkdir(parents=True, exist_ok=True)
            seen = {p.stem.split("_")[-1] for p in d.glob("*.json")}
            if h not in seen:
                (d / f"{time.strftime('%Y%m%d', time.gmtime())}_{h}.json").write_bytes(body)
                print(f"var {var} {y}: new vintage {h}")


if __name__ == "__main__":
    main()
