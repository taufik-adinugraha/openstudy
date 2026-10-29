"""BPS's WebAPI, read-only and slowly (decision 4): the 8-digit HS records of exports and imports, 2023 onward.

    python3 -I pipeline/tr_bps_api.py master|countries|partners|tr2c_lines|codes|chapters|refresh|all

The WebAPI's foreign-trade data start in 2023 (its year list, list/model/year-exim-data, gives 2023-2026, and a
request for any earlier year answers "list-not-available"; checked 29 October 2026). Earlier years come from BPS's
annual books (tr_bps_books.py), as the spec's Records section says.

- master:     the HS master (full codes, with BPS's descriptions and HS edition) and the two-digit list
- countries:  BPS's country list (ISO2 id and name)
- partners:   the BPS partner -> ISO3 table (spec: written before any value is read), from labels only
- tr2c_lines: TR-2c's tariff lines, listed from the HS master's descriptions before any value is read
- codes:      monthly records (port x partner) of every 8-digit line under a listed code, both flows, 2023 to now
- chapters:   yearly records (port x partner) of every HS2 chapter, both flows, 2023-2025 (TR-1c, TR-M3, TR-1b's India)
- refresh:    the current year's months again, for TR-2c's diesel months and TR-7a's latest quarter at the run

Raw JSON goes to data/revamp/raw/bps_api/, tidy CSVs to data/revamp/inputs/bps_api_*/ with manifests. The key comes
from the repo's .env and is never printed or written: URLs are logged with <BPS_API_KEY> in its place. Nothing here
prints a value; logs give request counts, row counts and the months present.
"""
from __future__ import annotations

import csv
import gzip
import json
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import tr_common as tc  # noqa: E402

BASE = "https://webapi.bps.go.id/v1/api/"
UA = "openstudy.id research (non-commercial; https://openstudy.id)"   # the WebAPI terms forbid hiding the app's identity
RAWAPI = tc.RAW / "bps_api"
PAUSE_S = 4.0
WEBAPI_EDITION = "hs2022"           # BPS's master for the WebAPI years (2023 onward): BTKI 2022
FIRST_YEAR = 2023
LICENCE = ("BPS terms of use: free use, copying and redistribution, commercial and non-commercial, with a citation "
           "(title, access date, link); https://www.bps.go.id/en/term-of-use")
_KEY: str | None = None


def _key() -> str:
    global _KEY
    if _KEY is None:
        _KEY = tc.bps_key()
    return _KEY


def get(path: str, dest: Path, query: dict | None = None, refresh: bool = False) -> dict | None:
    """GET one WebAPI path into dest (cached); retries with backoff; returns the parsed JSON or None."""
    if dest.exists() and not refresh:
        return json.loads(dest.read_text())
    q = ("?" + urllib.parse.urlencode(query)) if query else ""
    url = f"{BASE}{path.strip('/')}/key/{_key()}/{q}"
    shown = f"{BASE}{path.strip('/')}/key/<BPS_API_KEY>/{q}"
    for attempt in range(6):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=300) as r:
                body = r.read()
            j = json.loads(body)
            dest.parent.mkdir(parents=True, exist_ok=True)
            tmp = dest.with_suffix(".tmp")
            tmp.write_bytes(body)
            tmp.replace(dest)
            time.sleep(PAUSE_S)
            return j
        except (urllib.error.URLError, TimeoutError, ValueError) as e:
            code = getattr(e, "code", None)
            tc.log(f"  retry {attempt + 1}: {shown} ({code or type(e).__name__})")
            if code == 400:
                return None
            time.sleep((60 if code == 429 else 15) * (attempt + 1))
    raise SystemExit(f"BPS WebAPI unreachable: {shown}")


def _pages(path: str, folder: Path, extra: dict, refresh=False) -> list[dict]:
    rows, page = [], 1
    while True:
        j = get(path, folder / f"page_{page:03d}.json", {**extra, "page": page, "limit": 1000}, refresh)
        d = j.get("data") if j else None
        if not isinstance(d, list) or len(d) < 2:
            break
        rows += d[1]
        if page >= int(d[0].get("pages", 1)):
            break
        page += 1
    return rows


# ── master and countries ─────────────────────────────────────────────────────────────────────────────────────
def master(refresh=False) -> None:
    full = _pages("list/model/hs-code", RAWAPI / "hs_master_full", {"type": 2}, refresh)
    two = _pages("list/model/hs-code", RAWAPI / "hs_master_hs2", {"type": 1}, refresh)
    out = tc.INPUTS / "bps_hs_master"
    out.mkdir(parents=True, exist_ok=True)
    for name, rows in (("hs_full.csv", full), ("hs2.csv", two)):
        with open(out / name, "w", newline="") as f:
            w = csv.writer(f)
            w.writerow(["code", "text", "edition"])
            for r in rows:
                w.writerow([str(r.get("id")).strip(), r.get("text", "").strip(), r.get("hs", "")])
    eds = sorted({r.get("hs", "") for r in full})
    lens = sorted({len(str(r.get("id")).strip()) for r in full})
    tc.manifest(out, dataset="BPS HS master (WebAPI list/model/hs-code, type 2 = full codes, type 1 = two digits)",
                source=BASE + "list/model/hs-code", licence=LICENCE, retrieved=tc.utc_now(), editions=eds,
                code_lengths=lens, n_full=len(full), n_hs2=len(two))
    tc.log(f"  HS master: {len(full)} full codes (editions {eds}, lengths {lens}), {len(two)} chapters")


def countries(refresh=False) -> None:
    rows = _pages("list/model/country", RAWAPI / "countries", {}, refresh)
    out = tc.INPUTS / "bps_countries"
    out.mkdir(parents=True, exist_ok=True)
    with open(out / "countries.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["iso2", "name"])
        for r in rows:
            w.writerow([str(r.get("id", "")).strip(), str(r.get("country", "")).strip()])
    tc.manifest(out, dataset="BPS foreign-trade country list (WebAPI list/model/country)", licence=LICENCE,
                source=BASE + "list/model/country", retrieved=tc.utc_now(), n=len(rows))
    tc.log(f"  countries: {len(rows)}")


def _iso3_of_iso2() -> dict[str, str]:
    import pycountry
    m = {c.alpha_2: c.alpha_3 for c in pycountry.countries}
    m.update({"XK": "XKX", "AN": "ANT", "TP": "TLS", "UK": "GBR", "EL": "GRC"})
    return m


def _norm(s: str) -> str:
    return re.sub(r"\s+", " ", re.sub(r"[^A-Z0-9 ]", " ", s.upper())).strip()


def partners() -> None:
    """BPS partner labels -> ISO3, written from labels only (the country list, every partner label in the raw
    WebAPI downloads, and the ISO2 codes of the books' country tables), before any value is read."""
    iso3 = _iso3_of_iso2()
    rows = {}
    with open(tc.INPUTS / "bps_countries" / "countries.csv") as f:
        for r in csv.DictReader(f):
            if r["iso2"]:
                rows[_norm(r["name"])] = {"label": r["name"], "iso2": r["iso2"], "iso3": iso3.get(r["iso2"], ""),
                                          "via": "BPS country list (ISO2 id)"}
    seen = set()
    for p in RAWAPI.glob("dataexim_*/**/*.json"):
        try:
            j = json.loads(p.read_text())
        except ValueError:
            continue
        for r in (j.get("data") or []) if isinstance(j.get("data"), list) else []:
            seen.add(r.get("ctr", ""))
    unmatched = sorted(lab for lab in seen if lab and _norm(lab) not in rows)
    books = tc.INPUTS / "bps_books" / "country_labels.csv"
    book_iso2 = set()
    if books.exists():
        with open(books) as f:
            book_iso2 = {r["iso2"] for r in csv.DictReader(f) if r.get("iso2")}
    out = tc.INPUTS / "bps_partners"
    out.mkdir(parents=True, exist_ok=True)
    with open(out / "partner_iso3.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["key", "label", "iso2", "iso3", "via"])
        for k, r in sorted(rows.items()):
            w.writerow([k, r["label"], r["iso2"], r["iso3"], r["via"]])
        for c in sorted(book_iso2):
            w.writerow([f"ISO2:{c}", c, c, iso3.get(c, ""), "BPS annual book country table (ISO2 code)"])
    tc.manifest(out, dataset="BPS partner -> ISO3 (spec: partners matched to BACI through ISO3 codes, in a table "
                             "written before any value is read)", written_before_values=True,
                matching="WebAPI partner names upper-cased, punctuation dropped, matched to BPS's country list "
                         "names; ISO2 -> ISO3 by ISO 3166-1 (pycountry); books carry ISO2 codes directly",
                webapi_labels_seen=len(seen), webapi_labels_unmatched=unmatched, book_iso2_codes=len(book_iso2))
    tc.log(f"  partners: {len(rows)} names, {len(book_iso2)} book codes; WebAPI labels seen {len(seen)}, "
           f"unmatched {len(unmatched)}: {unmatched[:12]}")


# ── TR-2c's lines ────────────────────────────────────────────────────────────────────────────────────────────
def tr2c_lines() -> None:
    """Listed from the HS master's own descriptions (BPS's 2022-edition master, which follows BTKI 2022), before any
    TR-2c value is read. The record keeps every candidate line, its description and why it is in or out."""
    out = tc.INPUTS / "tr2c_lines"
    if (out / "lines.json").exists():
        tc.log("  TR-2c lines already listed; not rewritten (they were fixed before any value was read)")
        return
    rows = [r for r in csv.DictReader(open(tc.INPUTS / "bps_hs_master" / "hs_full.csv"))
            if r["edition"] == WEBAPI_EDITION]
    p = tc.TR2C
    cands = {"diesel": [], "rice": [], "corn": []}
    for r in rows:
        code, text, ed = r["code"], r["text"], r["edition"]
        desc = re.sub(r"^\[\d+\]\s*", "", text)
        low = desc.lower()
        if code.startswith(p["diesel_parents"]):
            inc = bool(re.search(r"(?<!bio)diesel|\bgas ?oil", low))     # 'biodiesel' alone is not diesel fuel
            cands["diesel"].append({"code": code, "edition": ed, "description": desc, "included": inc,
                                    "why": "described as gas oil or diesel fuel" if inc else "not gas oil or diesel"})
        elif code.startswith(p["rice_parent"]):
            hit = [wd for wd in p["rice_exclude_words"] if wd in low] \
                or ["fragrant (the tariff book's fragrant-rice subheading)" for v in p["rice_fragrant_varieties"] if v in low][:1]
            cands["rice"].append({"code": code, "edition": ed, "description": desc, "included": not hit,
                                  "why": f"described as {hit[0]}" if hit else "under 1006.30, not glutinous, fragrant "
                                                                              "or parboiled"})
        elif code.startswith(p["corn_parent"]):
            cands["corn"].append({"code": code, "edition": ed, "description": desc, "included": True,
                                  "why": "all of 1005.90"})
    tc.write_json(out / "lines.json", {
        "listed_utc": tc.utc_now(), "listed_before_any_value_was_read": True,
        "source": "BPS HS master (WebAPI list/model/hs-code, type 2), edition hs2022 only, descriptions as BPS gives "
                  "them; the spec names 'the 2022 tariff book's own descriptions' (BTKI 2022), which this master "
                  "follows",
        "rules": {"diesel": "lines under 2710.19 and 2710.20 described as gas oil or diesel fuel",
                  "rice": "lines under 1006.30 other than those described as glutinous, fragrant or parboiled rice; "
                          "1006.40 not included", "corn": "all of 1005.90"},
        "lines": cands})
    tc.manifest(out, dataset="TR-2c tariff lines (listed before any value is read)",
                source="data/revamp/inputs/bps_hs_master/hs_full.csv")
    n = {k: (sum(1 for c in v if c["included"]), len(v)) for k, v in cands.items()}
    tc.log(f"  TR-2c lines (included, candidates): {n}")


# ── records ──────────────────────────────────────────────────────────────────────────────────────────────────
def listed_prefixes() -> tuple[str, ...]:
    ps = set(tc.NICKEL_ORE + tc.NICKEL_CHAIN + tc.BATTERY + tc.MATTE + tc.CELLS + tc.COAL + tc.PALM)
    ps |= {c for v in tc.SMELTER_INPUTS.values() for c in v}
    ps |= {c for v in tc.FOOD.values() for c in v}
    ps |= set(tc.TR2C["diesel_parents"]) | {tc.TR2C["rice_parent"], tc.TR2C["corn_parent"]}
    return tuple(sorted(ps))


def listed_codes() -> list[str]:
    """Every 8-digit line of BPS's hs2022 master under a listed code (the WebAPI's years, 2023 onward)."""
    rows = list(csv.DictReader(open(tc.INPUTS / "bps_hs_master" / "hs_full.csv")))
    pre = listed_prefixes()
    return sorted({r["code"] for r in rows if r["edition"] == WEBAPI_EDITION and r["code"].startswith(pre)})


def _years_now() -> list[int]:
    return list(range(FIRST_YEAR, date.today().year + 1))


def _fetch_batches(kind: str, codes: list[str], jenishs: int, periode: int, years: list[int], batch: int,
                   refresh_years=()) -> int:
    n = 0
    for flow, sumber in (("X", 1), ("M", 2)):
        for y in years:
            for i in range(0, len(codes), batch):
                part = codes[i:i + batch]
                dest = RAWAPI / f"dataexim_{kind}" / flow / str(y) / f"b{i // batch:03d}.json"
                path = f"dataexim/sumber/{sumber}/periode/{periode}/kodehs/{','.join(part)}/jenishs/{jenishs}/tahun/{y}"
                if get(path, dest, refresh=y in refresh_years) is not None:
                    n += 1
                dest.parent.mkdir(parents=True, exist_ok=True)
                (dest.parent / f"b{i // batch:03d}.codes").write_text(",".join(part))
    return n


def _tidy(kind: str) -> dict:
    """All raw batches of one kind to one gzipped CSV; returns structure only (rows, years, months present)."""
    out = tc.INPUTS / f"bps_api_{kind}"
    out.mkdir(parents=True, exist_ok=True)
    months, years, n = {}, set(), 0
    with gzip.open(out / "records.csv.gz", "wt", newline="") as f:
        w = csv.writer(f)
        w.writerow(["flow", "year", "month", "code", "description", "port", "partner", "value_usd", "netweight_kg"])
        for p in sorted((RAWAPI / f"dataexim_{kind}").glob("*/*/b*.json")):
            flow, year = p.parts[-3], int(p.parts[-2])
            j = json.loads(p.read_text())
            d = j.get("data")
            if not isinstance(d, list):
                continue
            for r in d:
                m = re.match(r"\[(\d+)\]", str(r.get("bulan", "")))
                mo = int(m.group(1)) if m else 0
                c = re.match(r"\[(\d+)\]\s*(.*)", str(r.get("kodehs", "")))
                code, desc = (c.group(1), c.group(2)) if c else (str(r.get("kodehs")), "")
                w.writerow([flow, year, mo, code, desc, r.get("pod", ""), r.get("ctr", ""), r.get("value"),
                            r.get("netweight")])
                months.setdefault((flow, year), set()).add(mo)
                years.add(year)
                n += 1
    present = {f"{fl}{y}": sorted(ms) for (fl, y), ms in sorted(months.items())}
    return {"rows": n, "years": sorted(years), "months_present": present}


def codes(refresh_years=()) -> None:
    cs = listed_codes()
    n = _fetch_batches("codes", cs, jenishs=2, periode=1, years=_years_now(), batch=20, refresh_years=refresh_years)    # the WebAPI refuses 30 codes in one request (HTTP 400)
    s = _tidy("codes")
    tc.manifest(tc.INPUTS / "bps_api_codes",
                dataset="BPS exports (FOB, US$) and imports (CIF, US$) with net weight (kg), by 8-digit HS line, "
                        "month, port and partner, every line under a listed code (WebAPI dataexim, jenishs 2, "
                        "periode 1)", source=BASE + "dataexim", licence=LICENCE, retrieved=tc.utc_now(),
                listed_prefixes=list(listed_prefixes()), n_codes=len(cs), requests=n, **s)
    tc.log(f"  listed codes: {len(cs)} lines, {n} requests, {s['rows']} rows; months present {s['months_present']}")


def chapters(years=(2023, 2024, 2025)) -> None:
    rows = list(csv.DictReader(open(tc.INPUTS / "bps_hs_master" / "hs2.csv")))
    chs = sorted({r["code"] for r in rows if re.fullmatch(r"\d{2}", r["code"])})
    n = _fetch_batches("chapters", chs, jenishs=1, periode=2, years=list(years), batch=8)
    s = _tidy("chapters")
    tc.manifest(tc.INPUTS / "bps_api_chapters",
                dataset="BPS exports and imports by HS2 chapter, port and partner, yearly (WebAPI dataexim, jenishs "
                        "1, periode 2)", source=BASE + "dataexim", licence=LICENCE, retrieved=tc.utc_now(),
                chapters=chs, requests=n, **s)
    tc.log(f"  chapters: {len(chs)}, {n} requests, {s['rows']} rows, years {s['years']}")


def raw_manifest() -> None:
    """Every raw WebAPI response as it came (sha256 each); the key is not in any file or name."""
    tc.manifest(RAWAPI, dataset="BPS WebAPI responses as received (HS master, country list, dataexim records)",
                source=BASE, licence=LICENCE, note="URLs carried the key; it was never written")


def refresh() -> None:
    """At the run: the current year's months again (newly published months; revisions to recent months)."""
    y = date.today().year
    codes(refresh_years=(y, y - 1) if date.today().month <= 3 else (y,))


if __name__ == "__main__":
    steps = sys.argv[1:] or ["all"]
    if steps == ["all"]:
        steps = ["master", "countries", "tr2c_lines", "codes", "chapters", "partners"]
    for s in steps:
        tc.log(f"bps_api {s}")
        {"master": master, "countries": countries, "partners": partners, "tr2c_lines": tr2c_lines, "codes": codes,
         "chapters": chapters, "refresh": refresh, "raw_manifest": raw_manifest}[s]()
    raw_manifest()
