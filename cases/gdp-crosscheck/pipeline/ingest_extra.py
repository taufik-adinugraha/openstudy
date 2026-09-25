"""Two sources outside the BPS variable tables: household spending (Susenas) and partners' trade.

  susenas   BPS static table 945: average monthly spending per person by province (Susenas, March
            round), 2011 onward, nominal rupiah. Read from the web API's static-table view and
            parsed from its HTML. Plus BPS population by province for totals (var in config).
  comtrade  UN Comtrade public preview (no key; at most 500 records a call): every reporter's
            imports FROM Indonesia (partner 360), and Indonesia's own exports TO the world, yearly,
            total goods. Partners report imports at CIF prices and Indonesia exports at FOB, so the
            level gap is expected; what is compared later is how the gap moves.
Writes data/indicators/susenas.parquet, data/indicators/comtrade_mirror.parquet. Loads only.
"""

from __future__ import annotations

import io
import json
import time

import pandas as pd
import requests

from bps import UA, _get, key
from config import DATA, RAW

COMTRADE = "https://comtradeapi.un.org/public/v1/preview/C/A/HS"
YEARS = range(2011, 2026)


def susenas() -> pd.DataFrame:
    url = f"https://webapi.bps.go.id/v1/api/view/model/statictable/lang/ind/domain/0000/id/945/key/{key()}/"
    j = _get(url, RAW / "bps" / "statictable_945.json")
    html = (j.get("data") or {}).get("table") or ""
    tables = pd.read_html(io.StringIO(html))
    t = max(tables, key=lambda x: x.size)
    return t


def comtrade() -> pd.DataFrame:
    rows = []
    for y in YEARS:
        for label, params in (("partners_import_from_idn", {"partnerCode": 360, "flowCode": "M"}),
                              ("idn_export_to_world", {"reporterCode": 360, "partnerCode": 0, "flowCode": "X"})):
            dest = RAW / "comtrade" / f"{label}_{y}.json"
            if dest.exists():
                j = json.loads(dest.read_text())
            else:
                q = {"period": y, "cmdCode": "TOTAL", **params}
                for attempt in range(5):
                    try:
                        r = requests.get(COMTRADE, params=q, headers={"User-Agent": "openstudy-research"}, timeout=120)
                        r.raise_for_status()
                        j = r.json()
                        break
                    except (requests.RequestException, ValueError):
                        time.sleep(15 * (attempt + 1))
                else:
                    raise SystemExit(f"Comtrade failed: {label} {y}")
                dest.parent.mkdir(parents=True, exist_ok=True)
                dest.write_text(json.dumps(j))
                time.sleep(3)
            for d in j.get("data") or []:
                rows.append({"series": label, "year": y, "reporter": d.get("reporterCode"),
                             "reporter_name": d.get("reporterDesc"), "partner": d.get("partnerCode"),
                             "value_usd": d.get("primaryValue"), "flow": d.get("flowCode")})
    return pd.DataFrame(rows)


def main() -> None:
    out = DATA / "indicators"
    out.mkdir(parents=True, exist_ok=True)
    s = susenas()
    s.columns = [" | ".join(str(x) for x in c) if isinstance(c, tuple) else str(c) for c in s.columns]
    s.to_parquet(out / "susenas_raw.parquet", index=False)
    print(f"  susenas: table {s.shape}; columns {list(s.columns)[:6]}")
    c = comtrade()
    c.to_parquet(out / "comtrade_mirror.parquet", index=False)
    print(f"  comtrade: {len(c)} rows; by series {c.groupby('series').size().to_dict()}")


if __name__ == "__main__":
    main()
