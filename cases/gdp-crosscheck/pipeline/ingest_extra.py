"""Two sources outside the BPS variable tables: household spending (Susenas) and partners' trade.

  susenas   BPS static table 945: average monthly spending per person by province (Susenas, March
            round), 2011 onward, nominal rupiah. Read from the web API's static-table view and
            parsed from its HTML. Plus BPS population by province for totals (var in config).
  comtrade  UN Comtrade public preview (no key; at most 500 records a call): every reporter's
            imports FROM Indonesia (partner 360), and Indonesia's own exports TO the world, yearly,
            total goods. Partners report imports at CIF prices and Indonesia exports at FOB, so the
            level gap is expected; what is compared later is how the gap moves.
Writes data/indicators/susenas.parquet (tidy), susenas_raw.parquet (the table as served, as text),
susenas_notes.json, and data/indicators/comtrade_mirror.parquet. Loads only.
"""

from __future__ import annotations

import html
import io
import json
import time

import pandas as pd
import requests

from bps import UA, _get, key
from config import DATA, RAW

COMTRADE = "https://comtradeapi.un.org/public/v1/preview/C/A/HS"
YEARS = range(2011, 2026)


def susenas_table() -> pd.DataFrame:
    """The static table as BPS serves it. The HTML arrives entity-escaped (&lt;table&gt;), so it is
    unescaped before it is read; nothing else is changed."""
    url = f"https://webapi.bps.go.id/v1/api/view/model/statictable/lang/ind/domain/0000/id/945/key/{key()}/"
    j = _get(url, RAW / "bps" / "statictable_945.json")
    raw = (j.get("data") or {}).get("table") or ""
    tables = pd.read_html(io.StringIO(html.unescape(raw)))
    return max(tables, key=lambda x: x.size)


def susenas_tidy(t: pd.DataFrame) -> pd.DataFrame:
    """One row per province, component and year: rupiah per person per month, nominal.

    The table's header is two rows (component: Makanan / Bukan makanan / Jumlah; year), then one
    row per province and an Indonesia row, then notes. Thousands are separated by spaces; '-'
    is a genuine hole (Kalimantan Utara before 2015 is inside Kalimantan Timur, note 1; the new
    Papua provinces before 2024) and is kept as missing, never filled.
    """
    comp = [" ".join(str(x).split()) for x in t.iloc[2].tolist()]
    year = [str(x).strip() for x in t.iloc[3].tolist()]
    rows = []
    for i in range(4, len(t)):
        name = " ".join(str(t.iloc[i, 0]).split())
        if not name or name == "nan" or name.lower().startswith(("catatan", "-", "1)", "sumber")):
            continue
        for c in range(1, t.shape[1]):
            if not year[c].isdigit():
                continue
            cell = str(t.iloc[i, c]).replace("\u00a0", "").replace(" ", "").replace(",", "")
            val = pd.to_numeric(cell, errors="coerce") if cell not in ("-", "nan", "") else None
            rows.append({"province": name, "component": comp[c], "year": int(year[c]),
                         "value": None if val is None or pd.isna(val) else float(val)})
    notes = [" ".join(str(t.iloc[i, 0]).split()) for i in range(4, len(t))
             if str(t.iloc[i, 0]).strip().startswith(("-", "1)", "Sumber", "Catatan"))]
    d = pd.DataFrame(rows)
    d.attrs["notes"] = notes
    return d


# The preview returns every breakdown (second partner, mode of transport, customs procedure) as its
# own row and stops at 500 rows, so an unfiltered request for partners' imports from Indonesia
# came back cut off at 500 rows covering about 28 reporters. Asking for the totals only (second
# partner 0 = world, all modes, all customs procedures) gives one row per reporter. A response of
# exactly LIMIT rows is treated as truncated and refused.
TOTALS = {"partner2Code": 0, "motCode": 0, "customsCode": "C00", "includeDesc": "true"}
LIMIT = 500


def comtrade() -> pd.DataFrame:
    rows = []
    for y in YEARS:
        for label, params in (("partners_import_from_idn", {"partnerCode": 360, "flowCode": "M"}),
                              ("idn_export_to_world", {"reporterCode": 360, "partnerCode": 0, "flowCode": "X"})):
            params = {**params, **TOTALS}
            dest = RAW / "comtrade" / f"{label}_totals_{y}.json"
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
            if len(j.get("data") or []) >= LIMIT:
                raise SystemExit(f"Comtrade {label} {y}: {len(j['data'])} rows, the preview's cap; the answer is truncated")
            for d in j.get("data") or []:
                if d.get("partner2Code") not in (0, None) or d.get("motCode") not in (0, None) \
                        or d.get("customsCode") not in ("C00", None):
                    continue
                rows.append({"series": label, "year": y, "reporter": d.get("reporterCode"),
                             "reporter_name": d.get("reporterDesc"), "partner": d.get("partnerCode"),
                             "value_usd": d.get("primaryValue"), "cif_usd": d.get("cifvalue"), "fob_usd": d.get("fobvalue"),
                             "flow": d.get("flowCode"), "classification": d.get("classificationCode")})
    return pd.DataFrame(rows)


def comtrade_by_partner() -> pd.DataFrame:
    """Indonesia's own exports to each partner, yearly, totals only (added 2026-09-26 after review).

    Used only for a G-G7 sensitivity that decides nothing: the fixed partner panel's imports from
    Indonesia over Indonesia's exports to the same partners (a matched denominator). Downloaded after
    the first results were published; it changes no input the registered checks read.
    """
    rows = []
    for y in YEARS:
        dest = RAW / "comtrade" / f"idn_export_by_partner_totals_{y}.json"
        if dest.exists():
            j = json.loads(dest.read_text())
        else:
            q = {"period": y, "cmdCode": "TOTAL", "reporterCode": 360, "flowCode": "X", **TOTALS}
            for attempt in range(5):
                try:
                    r = requests.get(COMTRADE, params=q, headers={"User-Agent": "openstudy-research"}, timeout=120)
                    r.raise_for_status()
                    j = r.json()
                    break
                except (requests.RequestException, ValueError):
                    time.sleep(15 * (attempt + 1))
            else:
                raise SystemExit(f"Comtrade failed: exports by partner {y}")
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_text(json.dumps(j))
            time.sleep(3)
        if len(j.get("data") or []) >= LIMIT:
            raise SystemExit(f"Comtrade exports by partner {y}: capped at {LIMIT} rows")
        for d in j.get("data") or []:
            if d.get("partner2Code") not in (0, None) or d.get("motCode") not in (0, None) \
                    or d.get("customsCode") not in ("C00", None):
                continue
            rows.append({"year": y, "partner": d.get("partnerCode"), "partner_name": d.get("partnerDesc"),
                         "value_usd": d.get("primaryValue")})
    return pd.DataFrame(rows)


def main() -> None:
    import sys
    out = DATA / "indicators"
    out.mkdir(parents=True, exist_ok=True)
    if sys.argv[1:] == ["partners"]:
        p = comtrade_by_partner()
        p.to_parquet(out / "comtrade_idn_exports_by_partner.parquet", index=False)
        print(f"  Indonesia's exports by partner: {len(p)} rows, years {p['year'].min()}-{p['year'].max()}")
        return
    out = DATA / "indicators"
    out.mkdir(parents=True, exist_ok=True)
    t = susenas_table()
    raw = t.copy()
    raw.columns = [str(c) for c in raw.columns]
    raw.astype(str).to_parquet(out / "susenas_raw.parquet", index=False)
    s = susenas_tidy(t)
    s.to_parquet(out / "susenas.parquet", index=False)
    (out / "susenas_notes.json").write_text(json.dumps(s.attrs.get("notes", []), indent=1, ensure_ascii=False))
    print(f"  susenas: {s['province'].nunique()} provinces, years {s['year'].min()}-{s['year'].max()}, "
          f"{s['value'].isna().sum()} holes; components {sorted(s['component'].unique())}")
    c = comtrade()
    c.to_parquet(out / "comtrade_mirror.parquet", index=False)
    print(f"  comtrade: {len(c)} rows; by series {c.groupby('series').size().to_dict()}")


if __name__ == "__main__":
    main()
