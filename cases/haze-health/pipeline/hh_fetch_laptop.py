"""Laptop collection, before the VM run (spec "Operations: data, once", "On the laptop", 1).

    python -I hh_fetch_laptop.py nea-history | nea-october [--until YYYY-MM-DD] | polyclinic | aeronet [--refresh]
                                 | pky2019 | wpp | ghe | bps | all

- nea-history:  data.gov.sg "Historical 1-hr PM2.5" (d_6c0d5fc34838b12472475fdb73c0af29) and "Historical 24-hr PSI"
                (d_b4cf557f8750260d229c49fd768e11ed, the id recorded at download), whole files.
- nea-october:  October 2026 from api.data.gov.sg/v1/environment/pm25?date= and .../psi?date=, one call a day each,
                for every finished day (a day is fetched only once it has passed in Singapore, UTC+8).
- polyclinic:   data.gov.sg d_5d5508f1c954f5630d7b3aa7875d01f9 (2012-W01 to 2022). Its values are never printed: Q4-2
                is blind for 2019. The CDA's 2023-2026 bulletins are NOT fetched until the CDA permits in writing.
- aeronet:      AERONET version 3, level 1.5 daily AOD (AVG=20) at Palangkaraya, Jambi, Pontianak and Singapore,
                each site's whole record (UTC days, as published). Values are never printed.
- pky2019:      King's College London, DOI 10.18742/25533376 (Palangka Raya 2019 sensor network, CC BY 4.0).
- wpp:          UN WPP 2024 single-age population 1950-2023 and medium-variant deaths 2024-2100 (CC BY 3.0 IGO).
- ghe:          WHO GHE 2023 deaths by country, cause, age and sex for 2023 and 2015; the licence line inside the file
                is read on first download and recorded (CC BY-NC-SA 3.0 IGO).
- bps:          BPS WebAPI var 2809 (crude death rate by province, SUPAS 2025), var 1975 (mid-year population by
                province), var 2790 (population by regency and age group); the key is read from .env, never printed,
                logged or kept in a URL that is written anywhere.

Every saved file gets its SHA-256 and access date in its folder's manifest.json. Nothing here computes a gate, a
check or a measure; logs give counts of rows and the first and last dates only.
"""
from __future__ import annotations

import argparse
import gzip
import io
import json
import re
import sys
import time
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import hh_common as c  # noqa: E402

DGS_META = "https://api-production.data.gov.sg/v2/public/api/datasets/{id}/metadata"
DGS_INIT = "https://api-open.data.gov.sg/v1/public/api/datasets/{id}/initiate-download"
DGS_POLL = "https://api-open.data.gov.sg/v1/public/api/datasets/{id}/poll-download"
DGS_GAP_S = 7.0                                   # one call at a time, well inside data.gov.sg's announced limits
NEA_PM25_ID = "d_6c0d5fc34838b12472475fdb73c0af29"
NEA_PSI_ID = "d_b4cf557f8750260d229c49fd768e11ed"
POLY_ID = "d_5d5508f1c954f5630d7b3aa7875d01f9"
V1 = {"pm25": "https://api.data.gov.sg/v1/environment/pm25", "psi": "https://api.data.gov.sg/v1/environment/psi"}
OCT_FIRST, OCT_LAST = date(2026, 10, 1), date(2026, 10, 31)

AERONET_URL = ("https://aeronet.gsfc.nasa.gov/cgi-bin/print_web_data_v3?site={site}&year=1993&month=1&day=1"
               "&year2={y2}&month2=12&day2=31&AOD15=1&AVG=20&if_no_html=1")
FIGSHARE = "https://api.figshare.com/v2/articles/25533376"
WPP_BASE = "https://population.un.org/wpp/assets/Excel%20Files/1_Indicator%20(Standard)/CSV_FILES/"
WPP_FILES = ("WPP2024_PopulationBySingleAgeSex_Medium_1950-2023.csv.gz",
             "WPP2024_DeathsBySingleAgeSex_Medium_2024-2100.csv.gz")
GHE_BASE = "https://cdn.who.int/media/docs/default-source/gho-documents/global-health-estimates/"
GHE_FILES = {2023: "deaths_bycountry_age_sex_2023_2026-10-01e7663d9c-6384-479a-bb37-b58b127e7288.xlsx?sfvrsn=3ede9d95_2",
             2015: "deaths_bycountry_age_sex_2015_2026-10-01.xlsx?sfvrsn=20ded4c8_2"}
BPS_BASE = "https://webapi.bps.go.id/v1/api/"
BPS_GAP_S = 4.0


def _sg_today() -> date:
    return (datetime.now(timezone.utc) + timedelta(hours=8)).date()


# ── data.gov.sg whole datasets ─────────────────────────────────────────────────────────────────────────────────
def dgs_dataset(ds_id: str, folder: Path, name: str, refresh: bool = False) -> dict:
    """Metadata, then initiate-download and poll-download (one call at a time), then the file itself."""
    folder.mkdir(parents=True, exist_ok=True)
    meta = c.polite_get(DGS_META.format(id=ds_id), min_interval=DGS_GAP_S).json()
    (folder / f"{name}.metadata.json").write_text(json.dumps(meta, indent=1, ensure_ascii=False))
    c.add_to_manifest(folder, f"{name}.metadata.json", DGS_META.format(id=ds_id))
    d = meta.get("data") or {}
    c.log(f"  {ds_id} '{d.get('name')}': coverage {d.get('coverageStart')} -> {d.get('coverageEnd')}, "
          f"last updated {d.get('lastUpdatedAt')}")
    dest = folder / f"{name}.csv"
    if dest.exists() and not refresh:
        man = c.read_json(folder / "manifest.json", {"files": {}})
        c.log(f"  {dest.name}: kept (saved {man['files'].get(dest.name, {}).get('accessed_utc')}; --refresh to fetch)")
        return {"file": dest, "entry": man["files"][dest.name], "meta": d}
    url = None
    for attempt in range(12):
        j = c.polite_get(DGS_POLL.format(id=ds_id), min_interval=DGS_GAP_S, ok_codes=(200, 201)).json()
        dd = j.get("data") or {}
        if dd.get("url"):
            url = dd["url"]
            break
        if attempt == 0:
            c.polite_get(DGS_INIT.format(id=ds_id), min_interval=DGS_GAP_S, ok_codes=(200, 201))
        time.sleep(DGS_GAP_S)
    if not url:
        raise RuntimeError(f"data.gov.sg gave no download URL for {ds_id}")
    c.download(url, dest, min_interval=DGS_GAP_S)
    accessed = c.utc_now()
    entry = c.add_to_manifest(folder, dest.name, f"data.gov.sg dataset {ds_id} (signed download URL not kept)",
                              accessed, dataset_id=ds_id, dataset_name=d.get("name"),
                              coverage=[d.get("coverageStart"), d.get("coverageEnd")],
                              last_updated=d.get("lastUpdatedAt"),
                              attribution=c.LICENCE_SG.format(name=d.get("name"), date=accessed[:10]))
    return {"file": dest, "entry": entry, "meta": d}


def _csv_span(path: Path, col: str, fmt) -> dict:
    """Row count and first/last parsed time stamps of one column (no other column is read)."""
    import csv as _csv
    n, first, last, seen, dup = 0, None, None, set(), 0
    with open(path, newline="", encoding="utf-8") as f:
        for r in _csv.DictReader(f):
            n += 1
            t = fmt(r[col])
            dup += t in seen
            seen.add(t)
            first = t if first is None or t < first else first
            last = t if last is None or t > last else last
    return {"rows": n, "duplicate_time_stamps": dup, "first": first.isoformat() if first else None,
            "last": last.isoformat() if last else None}


def nea_ts(s: str) -> datetime:
    """NEA's local (UTC+8) time stamps: 'd/m/yyyy H:MM', and one row written 'yyyy-mm-dd HHH:MM:SS' (hour '010')."""
    s = s.strip()
    m = re.fullmatch(r"(\d{1,2})/(\d{1,2})/(\d{4}) (\d{1,2}):(\d{2})", s)
    if m:
        d, mo, y, h, mi = map(int, m.groups())
        return datetime(y, mo, d, h, mi)
    m = re.fullmatch(r"(\d{4})-(\d{2})-(\d{2}) (\d{1,3}):(\d{2}):(\d{2})", s)
    if m:
        y, mo, d, h, mi, _ = map(int, m.groups())
        return datetime(y, mo, d, h, mi)
    raise ValueError(f"unknown NEA time stamp {s!r}")


def nea_history() -> int:
    folder = c.RAW / "nea"
    out = {}
    for ds_id, name, col in ((NEA_PM25_ID, "historical_1hr_pm25", "1hr_pm25"),
                             (NEA_PSI_ID, "historical_24hr_psi", "24hr_psi")):
        got = dgs_dataset(ds_id, folder, name)
        try:
            span = _csv_span(got["file"], col, nea_ts)
        except (ValueError, KeyError) as e:
            span = {"parse_error": f"{type(e).__name__}: {e}"}
        c.add_to_manifest(folder, got["file"].name, got["entry"]["url"], got["entry"]["accessed_utc"],
                          **{k: v for k, v in got["entry"].items() if k not in ("file", "url", "accessed_utc", "span",
                                                                                 "bytes", "sha256")}, span=span)
        c.log(f"  {name}: {got['entry']['bytes']:,} bytes, {span}")
        out[name] = span
    c.manifest_meta(folder, dataset="NEA Singapore historical hourly PM2.5 and 24-hour PSI (five regions)",
                    licence="Singapore Open Data Licence v1.0", spec_use="G-1, G-2, Q6-1..Q6-5, Q4-2 haze weeks, M-5")
    return c.OK


def nea_october(until: date | None = None) -> int:
    """One call a day per endpoint, only for days that have ended in Singapore; days already saved are skipped."""
    last_done = _sg_today() - timedelta(1)
    stop = min(until or OCT_LAST, OCT_LAST, last_done)
    n_new = 0
    for kind, url in V1.items():
        folder = c.RAW / "nea" / f"v1_{kind}_2026-10"
        folder.mkdir(parents=True, exist_ok=True)
        d = OCT_FIRST
        while d <= stop:
            dest = folder / f"{d.isoformat()}.json"
            if not dest.exists():
                r = c.polite_get(url, params={"date": d.isoformat()}, min_interval=DGS_GAP_S)
                j = r.json()
                dest.write_text(json.dumps(j, ensure_ascii=False))
                items = j.get("items") or []
                c.add_to_manifest(folder, dest.name, f"{url}?date={d.isoformat()}", items=len(items),
                                  first=items[0].get("timestamp") if items else None,
                                  last=items[-1].get("timestamp") if items else None)
                n_new += 1
            d += timedelta(1)
        c.manifest_meta(folder, dataset=f"NEA {kind} by day, v1 API, October 2026 (one call a day)",
                        licence="Singapore Open Data Licence v1.0",
                        fetched_through=stop.isoformat(),
                        note="a date= call returns the stamps 01:00-23:00 of that date (23 hours); the 00:00 stamp "
                             "is not returned by any date= call, so each October day has at most 23 hours (valid "
                             "with 18, spec 'A monitor's daily mean')",
                        still_to_fetch=[x.isoformat() for x in c.days(stop + timedelta(1), OCT_LAST)])
    c.log(f"  nea-october: {n_new} new day files; fetched through {stop}; "
          f"{(OCT_LAST - stop).days} October day(s) wait until they have ended in Singapore")
    return c.OK


# ── polyclinic attendances (blind: values never printed) ───────────────────────────────────────────────────────
def polyclinic() -> int:
    folder = c.RAW / "sg_polyclinic"
    got = dgs_dataset(POLY_ID, folder, "average_daily_polyclinic_attendances")
    import csv as _csv
    n, weeks, diseases = 0, set(), set()
    with open(got["file"], newline="", encoding="utf-8") as f:
        for r in _csv.DictReader(f):
            n += 1
            weeks.add(r["epi_week"])
            diseases.add(r["disease"])
    span = {"rows": n, "first_week": min(weeks), "last_week": max(weeks), "n_weeks": len(weeks),
            "disease_labels": sorted(diseases)}
    c.add_to_manifest(folder, got["file"].name, got["entry"]["url"], got["entry"]["accessed_utc"],
                      **{k: v for k, v in got["entry"].items() if k not in ("file", "url", "accessed_utc", "bytes", "span",
                                                                             "sha256")}, span=span,
                      blind="Q4-2 is blind for 2019: no value of this file is printed or read before scoring")
    c.manifest_meta(folder, dataset="MOH average daily polyclinic attendances for selected diseases (weekly)",
                    licence="Singapore Open Data Licence v1.0", spec_use="Q4-2")
    c.log(f"  polyclinic: {got['entry']['bytes']:,} bytes; {n} rows, weeks {span['first_week']} to "
          f"{span['last_week']}; labels {span['disease_labels']}")
    return c.OK


# ── AERONET (values never printed) ─────────────────────────────────────────────────────────────────────────────
def aeronet(refresh: bool = False) -> int:
    folder = c.RAW / "aeronet"
    folder.mkdir(parents=True, exist_ok=True)
    y2 = datetime.now(timezone.utc).year
    for site in c.AERONET_SITES:
        dest = folder / f"{site}_L15_daily_v3.txt"
        if dest.exists() and not refresh:
            c.log(f"  aeronet {site}: kept (use --refresh to fetch again)")
            continue
        url = AERONET_URL.format(site=site, y2=y2)
        r = c.polite_get(url, min_interval=5.0, timeout=300)
        dest.write_bytes(r.content)
        lines = r.text.splitlines()
        hdr = next((i for i, l in enumerate(lines) if l.startswith("AERONET_Site")), None)
        rows = [l.split(",") for l in lines[hdr + 1:] if l.strip()] if hdr is not None else []
        dcol = lines[hdr].split(",").index("Date(dd:mm:yyyy)") if hdr is not None else None
        ds = sorted(datetime.strptime(x[dcol], "%d:%m:%Y").date() for x in rows) if rows else []
        c.add_to_manifest(folder, dest.name, url, rows=len(rows), first=ds[0] if ds else None,
                          last=ds[-1] if ds else None, aod_500_column="AOD_500nm" in (lines[hdr] if hdr else ""))
        c.log(f"  aeronet {site}: {len(rows)} daily rows, {ds[0] if ds else '-'} to {ds[-1] if ds else '-'}")
    c.manifest_meta(folder, dataset="AERONET version 3, level 1.5, daily averages (UTC days)",
                    licence="public domain; no AERONET-based result is published before the owner's note to the "
                            "site PIs (data policy: 'Please consult with the PI(s) and Co-I(s) of the data to be "
                            "used'); acknowledgement line and key citations on the page",
                    note="Level 1.5 for the last weeks of 2026 may still grow: refresh before scoring "
                         "(--refresh), after the December VM run",
                    spec_use="G-1, Q6-4, M-6")
    return c.OK


# ── Palangka Raya 2019 sensor network (KCL figshare) ──────────────────────────────────────────────────────────
def pky2019() -> int:
    folder = c.RAW / "pky2019"
    folder.mkdir(parents=True, exist_ok=True)
    art = c.polite_get(FIGSHARE, min_interval=3.0).json()
    (folder / "figshare_article.json").write_text(json.dumps(art, indent=1, ensure_ascii=False))
    c.add_to_manifest(folder, "figshare_article.json", FIGSHARE)
    import hashlib
    for f in art.get("files", []):
        dest = folder / f["name"]
        if not dest.exists():
            c.download(f["download_url"], dest, min_interval=3.0)
        md5 = hashlib.md5(dest.read_bytes()).hexdigest()
        ok = md5 == f.get("computed_md5")
        c.add_to_manifest(folder, f["name"], f["download_url"], figshare_md5=f.get("computed_md5"), md5_ok=ok)
        c.log(f"  pky2019 {f['name']}: {dest.stat().st_size:,} bytes, md5 {'ok' if ok else 'MISMATCH'}")
    c.manifest_meta(folder, dataset=art.get("title"), doi="10.18742/25533376",
                    licence=(art.get("license") or {}).get("name"), spec_use="Q6-2, Q6-3, Q6-5 at Palangka Raya",
                    note="the network's 2019 season mean (274) is published and seen; nothing is computed here")
    return c.OK


# ── UN WPP 2024 and WHO GHE 2023 ───────────────────────────────────────────────────────────────────────────────
def wpp() -> int:
    folder = c.RAW / "wpp2024"
    for name in WPP_FILES:
        dest = folder / name
        if not dest.exists():
            c.download(WPP_BASE + name, dest, min_interval=3.0, timeout=1800)
        with gzip.open(dest, "rt", encoding="utf-8", errors="replace") as f:
            header = f.readline().strip()
        c.add_to_manifest(folder, name, WPP_BASE + name, header=header)
        c.log(f"  wpp {name}: {dest.stat().st_size:,} bytes")
    c.manifest_meta(folder, dataset="UN World Population Prospects 2024 (medium variant)", licence=c.LICENCE_WPP,
                    spec_use="baseline rates (population of 2023 by single age), the alternative baseline (deaths "
                             "of 2026 by age), Q7-1/Q7-2 (2015)")
    return c.OK


def ghe() -> int:
    folder = c.RAW / "who_ghe2023"
    from openpyxl import load_workbook
    for year, tail in GHE_FILES.items():
        name = f"ghe2023_deaths_bycountry_age_sex_{year}.xlsx"
        dest = folder / name
        if not dest.exists():
            c.download(GHE_BASE + tail, dest, min_interval=3.0)
        wb = load_workbook(dest, read_only=True, data_only=True)
        sheets = wb.sheetnames
        lic = []                                   # the licence line inside the file, read on first download
        for ws in wb.worksheets:
            for row in ws.iter_rows(max_row=60, values_only=True):
                for v in row:
                    if isinstance(v, str) and re.search(r"(licen[cs]e|CC BY|Creative Commons)", v, re.I):
                        lic.append(" ".join(v.split()))
            if lic:
                break
        wb.close()
        c.add_to_manifest(folder, name, GHE_BASE + tail, sheets=sheets, licence_line_in_file=lic[:3])
        c.log(f"  ghe {year}: {dest.stat().st_size:,} bytes; sheets {sheets}; licence line: "
              f"{lic[0] if lic else 'NOT FOUND'}")
    c.manifest_meta(folder, dataset="WHO Global Health Estimates 2023: deaths by cause, age, sex, by country",
                    licence="CC BY-NC-SA 3.0 IGO (WHO); only our own estimates are published", licence_line=c.LICENCE_GHE,
                    spec_use="baseline rates (2023), Q7-1 and Q7-2 (2015)")
    return c.OK


# ── BPS WebAPI (one call at a time; the key never leaves this process) ────────────────────────────────────────
def _bps(path: str, dest: Path, key: str) -> dict | None:
    url = f"{BPS_BASE}{path.strip('/')}/key/{key}/"
    shown = f"{BPS_BASE}{path.strip('/')}/key/<BPS_API_KEY>/"
    r = c.polite_get(url, min_interval=BPS_GAP_S, secrets=(key,), timeout=300)
    j = r.json()
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(json.dumps(j, ensure_ascii=False))
    c.add_to_manifest(dest.parent, dest.name, shown)
    return j


def bps() -> int:
    key = c.env_value("BPS_API_KEY")
    if not key:
        raise SystemExit("BPS_API_KEY is not set in the repo's .env")
    folder = c.RAW / "bps"
    out = {}
    # 1. variable metadata and the years each table offers (th list)
    for var in (2809, 1975, 2790):
        j = _bps(f"list/model/var/lang/ind/domain/0000/var/{var}", folder / f"var{var}_meta.json", key)
        th = _bps(f"list/model/th/lang/ind/domain/0000/var/{var}", folder / f"var{var}_th.json", key)
        years = []
        if th and isinstance(th.get("data"), list) and len(th["data"]) > 1:
            years = sorted(int(t["th"]) for t in th["data"][1])
        out[var] = {"years": years}
        c.log(f"  bps var {var}: years offered {years[-6:] if years else 'none'}")
    # 2. the data: every SUPAS year of 2809; 2025 and 2026 of the populations
    for var, want in ((2809, None), (1975, (2025, 2026)), (2790, (2025, 2026))):
        ys = [y for y in out[var]["years"] if want is None or y in want]
        for y in ys:
            j = _bps(f"list/model/data/lang/ind/domain/0000/var/{var}/th/{y - 1900}",
                     folder / f"var{var}_{y}.json", key)
            vv = (j or {}).get("vervar") or []
            dc = (j or {}).get("datacontent") or {}
            out[var].setdefault("got", {})[y] = {"items": len(vv), "cells": len(dc),
                                                 "status": (j or {}).get("data-availability")}
            c.log(f"  bps var {var} {y}: {len(vv)} rows (provinces or regencies), {len(dc)} cells")
    # 3. is there a newer regency population table (SUPAS 2025)? metadata search only
    for kw in ("SUPAS 2025", "Hasil SUPAS", "penduduk kabupaten"):
        j = _bps(f"list/model/var/lang/ind/domain/0000/keyword/{kw.replace(' ', '%20')}",
                 folder / f"search_{kw.replace(' ', '_')}.json", key)
        rows = j["data"][1] if j and isinstance(j.get("data"), list) and len(j["data"]) > 1 else []
        out.setdefault("search", {})[kw] = [(r.get("var_id"), r.get("title")) for r in rows]
    c.manifest_meta(folder, dataset="BPS WebAPI: var 2809 (crude death rate by province, SUPAS), var 1975 (mid-year "
                                    "population by province), var 2790 (population by regency and age group)",
                    licence="BPS terms of use (free use with citation: title, access date, link); "
                            "pages built on these data show: " + c.LICENCE_BPS,
                    user_agent=c.UA, summary=out)
    for kw, rows in out.get("search", {}).items():
        c.log(f"  bps search '{kw}': {rows[:8]}")
    return c.OK


# ── Singapore's public holidays (Q4-2; Amendment 2, item 3) ────────────────────────────────────────────────────
# MOM's live page lists only the current years. For 2014-2019 the list is read from MOM's own public-holidays page as
# the Internet Archive captured it: one capture for each year, made after that year's list was final. The 2014 list is
# on the capture of 12 May 2015 (the page then listed 2013-2015), the 2015 list on 3 January 2016, the 2016 list on
# 1 July 2017 (2016-2018), the 2017 list on 3 January 2018, the 2018 list on 16 April 2019, and the 2019 list on
# 17 November 2019, by when every 2019 date had been confirmed. The reading is checked by hand against the page once.
WAYBACK = "https://web.archive.org/web/{ts}id_/{url}"
MOM_PH = "mom.gov.sg/employment-practices/public-holidays"
MOM_CAPTURES = {2014: ("20150512003228", "http://www." + MOM_PH), 2015: ("20160103151342", "http://www." + MOM_PH),
                2016: ("20170701005403", "http://www." + MOM_PH), 2017: ("20180103023523", "http://www." + MOM_PH),
                2018: ("20190416185526", "https://www." + MOM_PH), 2019: ("20191117203034", "https://www." + MOM_PH)}
MONTHS_EN = ("january", "february", "march", "april", "may", "june", "july", "august", "september", "october",
             "november", "december")
HOLIDAY_RULE = ("a holiday day is a date MOM's list gives, including each Monday (or next weekday) that MOM names as a "
                "public holiday after a Sunday holiday (spec Amendment 2, item 3)")


def _month_no(name: str) -> int | None:
    n = name.lower()[:3]
    for i, m in enumerate(MONTHS_EN):
        if m[:3] == n:
            return i + 1
    return None


def parse_mom_holidays(html_text: str, year: int) -> list[dict]:
    """The rows of MOM's holiday tables that fall in `year`: the listed dates, and the weekday MOM names as a public
    holiday after a Sunday holiday ('Monday, 6 Oct 2014 will be a public holiday', with or without the 'if your rest
    day' condition)."""
    import html as _html
    out = []
    for row in re.findall(r"<tr[^>]*>(.*?)</tr>", html_text, re.S):
        cells = [_html.unescape(re.sub(r"<[^>]+>", "", x)).strip()
                 for x in re.findall(r"<t[dh][^>]*>(.*?)</t[dh]>", row, re.S)]
        if len(cells) < 4 or cells[0] == "Date":
            continue
        name = re.split(r"\d", cells[3], 1)[0].strip() or cells[3][:40]
        for d, m, y in re.findall(r"(\d{1,2}) ([A-Z][a-z]+) (\d{4})", cells[0]):
            mo = _month_no(m)
            if mo and int(y) == year:
                out.append({"date": date(year, mo, int(d)).isoformat(), "name": name, "kind": "listed"})
        for wd, d, m, y in re.findall(r"(Monday|Tuesday|Wednesday|Thursday|Friday|Saturday),? (\d{1,2}) ([A-Z][a-z]+) "
                                      r"(\d{4}),? will be a public holiday", cells[3]):
            mo = _month_no(m)
            if mo and int(y) == year:
                out.append({"date": date(year, mo, int(d)).isoformat(), "name": f"{name} (holiday on {wd})",
                            "kind": "weekday_after_sunday"})
    seen, uniq = set(), []
    for h in sorted(out, key=lambda x: x["date"]):
        if h["date"] not in seen:
            seen.add(h["date"])
            uniq.append(h)
    return uniq


def sg_holidays() -> int:
    raw = c.RAW / "sg_holidays"
    raw.mkdir(parents=True, exist_ok=True)
    by_year, captures = {}, {}
    for year, (ts, url) in sorted(MOM_CAPTURES.items()):
        dest = raw / f"mom_public_holidays_{year}_wb{ts}.html"
        wb = WAYBACK.format(ts=ts, url=url)
        if not dest.exists():
            r = c.polite_get(wb, min_interval=3.0, timeout=120)
            dest.write_bytes(r.content)
            c.add_to_manifest(raw, dest.name, wb, capture_of=url, capture_utc=ts, for_year=year)
        hs = parse_mom_holidays(dest.read_text(errors="replace"), year)
        by_year[year] = hs
        captures[year] = {"capture": ts, "page": url, "archive_url": wb, "file": dest.name}
        c.log(f"  sg-holidays {year}: {len(hs)} holiday days from the capture of {ts[:8]}")
        for h in hs:
            c.log(f"    {h['date']}  {h['name']}  [{h['kind']}]")
    c.manifest_meta(raw, dataset="Ministry of Manpower (Singapore), 'Public holidays' page, Internet Archive captures",
                    licence="Singapore Government pages; dates only are used", rule=HOLIDAY_RULE, spec_use="Q4-2")
    inp = c.INPUTS / "sg_public_holidays"
    inp.mkdir(parents=True, exist_ok=True)
    out = {"source": "Ministry of Manpower, Singapore: the 'Public holidays' page as the Internet Archive captured it "
                     "(one capture per year, named below)", "rule": HOLIDAY_RULE, "years": sorted(by_year),
           "captures": captures, "by_year": by_year,
           "days": sorted(h["date"] for hs in by_year.values() for h in hs), "written_utc": c.utc_now()}
    c.write_json(inp / "holidays.json", out)
    c.add_to_manifest(inp, "holidays.json", "parsed from data/raw/sg_holidays (hh_fetch_laptop.py sg-holidays)",
                      days=len(out["days"]), years=out["years"])
    c.manifest_meta(inp, dataset="Singapore public holidays 2014-2019, from MOM's lists", rule=HOLIDAY_RULE,
                    spec_use="Q4-2 (the number of public holidays from Monday to Saturday in each epi week)")
    return c.OK


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("step", choices=["nea-history", "nea-october", "polyclinic", "aeronet", "pky2019", "wpp", "ghe",
                                     "bps", "sg-holidays", "all"])
    ap.add_argument("--until", type=date.fromisoformat)
    ap.add_argument("--refresh", action="store_true")
    a = ap.parse_args()
    c.setup_log(f"fetch_{a.step}")
    steps = {"nea-history": nea_history, "nea-october": lambda: nea_october(a.until), "polyclinic": polyclinic,
             "aeronet": lambda: aeronet(a.refresh), "pky2019": pky2019, "wpp": wpp, "ghe": ghe, "bps": bps,
             "sg-holidays": sg_holidays}
    todo = list(steps) if a.step == "all" else [a.step]
    for s in todo:
        c.log(f"== {s}")
        steps[s]()
    return c.OK


if __name__ == "__main__":
    c.main_guard(main)
