"""Track OFFICIAL: pull the World Bank WDI series for M-10 (real GDI and GNI per person), raw and tidy.

Raw API responses (data and each indicator's metadata, including its source note) are kept byte for byte under
data/revamp/raw/official/wdi/; the tidy table goes to data/revamp/official/wdi_idn_income.csv. Licence CC BY 4.0.
"""

from __future__ import annotations

import json
import sys
import time
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pandas as pd  # noqa: E402

from revamp_off_common import OFFICIAL, RAW, now_utc, sha256_bytes  # noqa: E402

CODES = ["NY.GDP.MKTP.KN", "NY.GDP.MKTP.CN", "NY.GDY.TOTL.KN", "NY.TTF.GNFS.KN", "NY.GNP.MKTP.KN", "NY.GNP.MKTP.CN",
         "NY.GNP.PCAP.KN", "NY.GDP.PCAP.KN", "NY.GSR.NFCY.CN", "NY.GSR.NFCY.KN", "SP.POP.TOTL", "PA.NUS.FCRF"]
DATA = "https://api.worldbank.org/v2/country/IDN/indicator/{c}?format=json&per_page=200&date=2000:2026"
META = "https://api.worldbank.org/v2/indicator/{c}?format=json"


def get(url: str, dest: Path) -> bytes:
    if dest.exists():
        return dest.read_bytes()
    req = urllib.request.Request(url, headers={"User-Agent": "curl/8.4.0"})
    with urllib.request.urlopen(req, timeout=90) as r:
        b = r.read()
    json.loads(b)
    dest.write_bytes(b)
    time.sleep(0.5)
    return b


def main() -> None:
    out = RAW / "wdi"
    out.mkdir(parents=True, exist_ok=True)
    rows, meta = [], {"pulled_utc": now_utc(), "indicators": {}}
    for c in CODES:
        b = get(DATA.format(c=c), out / f"wdi_IDN_{c}.json")
        m = get(META.format(c=c), out / f"wdi_meta_{c}.json")
        j, mj = json.loads(b), json.loads(m)
        recs = j[1] or []
        info = (mj[1] or [{}])[0]
        meta["indicators"][c] = {"name": info.get("name"), "source_note": info.get("sourceNote"),
                                 "source_organization": info.get("sourceOrganization"),
                                 "lastupdated": j[0].get("lastupdated"), "sha256_raw": sha256_bytes(b),
                                 "url": DATA.format(c=c)}
        for r in recs:
            if r.get("value") is not None:
                rows.append({"indicator": c, "name": info.get("name"), "year": int(r["date"]), "value": r["value"]})
        print(c, len(recs), j[0].get("lastupdated"), info.get("name"))
    pd.DataFrame(rows).sort_values(["indicator", "year"]).to_csv(OFFICIAL / "wdi_idn_income.csv", index=False)
    (OFFICIAL / "wdi_vintage.json").write_text(json.dumps(meta, indent=1, ensure_ascii=False) + "\n")


if __name__ == "__main__":
    main()
