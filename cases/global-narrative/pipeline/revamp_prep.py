"""Laptop step 1, before the VM run (spec "Operations: data, once", "On the laptop" 1). Reads no view, visit or
attention figure; every value fetched here is saved, never printed.

    python3 -I pipeline/revamp_prep.py inputs|crosswalk|bps_names|bps|worldbank|brics|labels|universe|w5|redirects
    python3 -I pipeline/revamp_prep.py all          (in that order)

- inputs:     small files the VM steps need: GeoNames' country table (the crosswalk's source), GDELT's FIPS country
              names, GDELT's May 2018 outlet lookup and the Public Suffix List. Fetched once here, copied to the VM.
- crosswalk:  the ISO 3166-1 to FIPS 10-4 table, written before any value is read (spec "Outlet country", step 3).
- bps_names:  BPS's 248 passport labels of table 1470 matched to ISO codes, before any value is read.
- bps:        tables 1470, 1150, BPS Bali 106, static tables 28 and 193, and the 2025 yearly book (key from .env).
- worldbank:  SP.POP.TOTL, NY.GDP.MKTP.CD and IT.NET.USER.ZS for 2024, and the country list with regions.
- brics:      the nine members of 6 January 2025 against the BRICS chair's official site.
- labels:     the Wikidata IDs the spec names, against their English labels.
- universe:   question 8's universe, frozen with its query date, with W-7 (a)'s coverage check and widening rule.
- w5:         W-5's control set of 50 English Wikipedia articles (August 2025 top list), after the universe.
- redirects:  every Wikipedia article of Bali (Q3125978, Q4648) and Indonesia (Q252), with its redirects.

Outputs go to data/revamp/ (git-ignored), each folder with a manifest.json (source URL, fetch time, SHA-256).
The BPS key is read from .env and never printed: every URL is written with <BPS_API_KEY> in its place.
"""
from __future__ import annotations

import csv
import io
import json
import re
import sys
import time
from pathlib import Path
from urllib.parse import quote, urlencode

import requests

sys.path.insert(0, str(Path(__file__).resolve().parent))
import revamp_common as rc  # noqa: E402

INPUTS = rc.INPUTS
BPS_DIR = rc.OUT / "bps"
WB_DIR = rc.OUT / "worldbank"
WIKI_DIR = rc.OUT / "wiki"
UNIVERSE_DIR = rc.OUT / "universe"

import threading  # noqa: E402

_TL = threading.local()
_last_wm = [0.0]
_pace = threading.Lock()


def _session() -> requests.Session:
    s = getattr(_TL, "s", None)
    if s is None:
        s = _TL.s = requests.Session()
        s.headers.update({"User-Agent": rc.UA})
    return s


def get(url: str, *, params=None, timeout=60, tries=4, accept=None, redact: str = "") -> requests.Response:
    """One request at a time; a refusal (429, 5xx) or a network error waits and tries again, up to `tries` in all,
    and the last answer is returned as it is. Messages never show a key. Wikimedia's hosts get the User-Agent with
    contact information and at most one request every 0.35 seconds."""
    from urllib.parse import urlsplit
    headers = {"Accept": accept} if accept else {}
    wm = (urlsplit(url).hostname or "").endswith(rc.WIKIMEDIA_HOSTS)
    if wm:
        headers["User-Agent"] = rc.UA_WIKIMEDIA
    for attempt in range(tries):
        if wm:
            with _pace:                                   # one start every 0.35 s, whichever thread asks
                wait = rc.WIKIMEDIA_MIN_INTERVAL - (time.time() - _last_wm[0])
                if wait > 0:
                    time.sleep(wait)
                _last_wm[0] = time.time()
        try:
            r = _session().get(url, params=params, timeout=timeout, headers=headers)
        except requests.RequestException as e:
            msg = str(e).replace(redact, "<BPS_API_KEY>") if redact else str(e)
            rc.log(f"  try {attempt + 1}: {type(e).__name__}: {msg[:200]}")
            if attempt == tries - 1:
                raise RuntimeError(f"request failed after {tries} tries: {type(e).__name__}") from None
            time.sleep(10 * (attempt + 1))
            continue
        if (r.status_code == 429 or r.status_code >= 500) and attempt < tries - 1:
            try:
                wait = float(r.headers.get("Retry-After", 10 * (attempt + 1)))
            except ValueError:
                wait = 10 * (attempt + 1)
            rc.log(f"  HTTP {r.status_code}, waiting {wait:.0f} s")
            time.sleep(min(wait, 300))
            continue
        return r
    raise RuntimeError("unreachable")


def save(folder: Path, name: str, content: bytes, url: str, **extra) -> dict:
    folder.mkdir(parents=True, exist_ok=True)
    (folder / name).write_bytes(content)
    return rc.add_to_manifest(folder, name, url, rc.utc_now(), **extra)


# ── inputs ──────────────────────────────────────────────────────────────────────────────────────────────────────
INPUT_FILES = {
    "countryInfo.txt": ("https://download.geonames.org/export/dump/countryInfo.txt",
                        "GeoNames country information (ISO 3166-1, FIPS 10-4), CC BY 4.0"),
    "LOOKUP-COUNTRIES.TXT": ("https://data.gdeltproject.org/api/v2/guides/LOOKUP-COUNTRIES.TXT",
                             "GDELT's FIPS 10-4 country names"),
    "MASTER-GDELTDOMAINSBYCOUNTRY-MAY2018.TXT": (
        "http://data.gdeltproject.org/blog/2018-news-outlets-by-country-may2018-update/"
        "MASTER-GDELTDOMAINSBYCOUNTRY-MAY2018.TXT", "GDELT's May 2018 outlet lookup (spec 'Outlet country', step 2)"),
    "public_suffix_list.dat": ("https://publicsuffix.org/list/public_suffix_list.dat",
                               "Public Suffix List (spec 'Host and site'); its version line is recorded"),
}


def inputs() -> None:
    for name, (url, what) in INPUT_FILES.items():
        if (INPUTS / name).exists():
            rc.log(f"  {name}: already here")
            continue
        r = get(url, timeout=300)
        r.raise_for_status()
        extra = {"what": what}
        if name == "public_suffix_list.dat":
            head = r.content[:4000].decode("utf-8", "replace")
            extra["version"] = " | ".join(m.group(0) for m in re.finditer(r"// (VERSION|COMMIT): \S+", head))
        e = save(INPUTS, name, r.content, url, **extra)
        rc.log(f"  {name}: {e['bytes']:,} bytes")


# ── crosswalk ───────────────────────────────────────────────────────────────────────────────────────────────────
# Country-code top-level domains that differ from the ISO code, or exist without one. "uk" is ISO 3166-1's
# exceptionally reserved code for the United Kingdom (ISO GB); "eu", "su", "tp", "yu" and "an" name no current
# country, so they give no country (spec "Outlet country", step 3).
TLD_EXTRA = {"uk": "GB"}
TLD_NONE = ("eu", "su", "tp", "yu", "an")
# FIPS codes GDELT uses whose territory is part of one ISO code (GeoNames gives PS the FIPS code WE)
FIPS_EXTRA = {"GZ": "PS"}


def crosswalk() -> None:
    gn = (INPUTS / "countryInfo.txt").read_text(encoding="utf-8")
    gdelt_names = {}
    for line in (INPUTS / "LOOKUP-COUNTRIES.TXT").read_text(encoding="utf-8", errors="replace").splitlines():
        parts = line.rstrip("\r").split("\t")
        if len(parts) >= 2 and re.fullmatch(r"[A-Z]{2}", parts[0]):
            gdelt_names[parts[0]] = parts[1]
    rows = []
    for line in gn.splitlines():
        if not line or line.startswith("#"):
            continue
        f = line.split("\t")
        # A ccTLD is read as the ISO 3166-1 code it spells (spec step 3); GeoNames' own TLD column is noted where it
        # differs (BL and MF list .gp, GB lists .uk, XK lists none), and .uk is added below.
        iso2, iso3, fips, name, gn_tld = f[0], f[1], f[3], f[4], f[9].lstrip(".").lower()
        rows.append({"iso2": iso2, "iso3": iso3, "fips": fips, "name": name,
                     "gdelt_fips_name": gdelt_names.get(fips, ""), "tld": iso2.lower(),
                     "note": "" if gn_tld == iso2.lower() else f"GeoNames lists the ccTLD '{gn_tld}'"})
    have = {r["fips"] for r in rows if r["fips"]}
    for fips, iso2 in FIPS_EXTRA.items():
        base = next(r for r in rows if r["iso2"] == iso2)
        rows.append({"iso2": iso2, "iso3": base["iso3"], "fips": fips, "name": base["name"],
                     "gdelt_fips_name": gdelt_names.get(fips, ""), "tld": "",
                     "note": f"FIPS {fips} is part of ISO {iso2}; FIPS to ISO only"})
    for tld, iso2 in TLD_EXTRA.items():
        base = next(r for r in rows if r["iso2"] == iso2)
        rows.append({"iso2": iso2, "iso3": base["iso3"], "fips": base["fips"], "name": base["name"],
                     "gdelt_fips_name": base["gdelt_fips_name"], "tld": tld,
                     "note": f"ccTLD .{tld} is ISO's exceptionally reserved code for {base['name']}"})
    unmatched_gdelt = sorted(set(gdelt_names) - have - set(FIPS_EXTRA))
    out = INPUTS / "fips_iso.csv"
    with open(out, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    rc.add_to_manifest(INPUTS, out.name, "written here from countryInfo.txt and LOOKUP-COUNTRIES.TXT",
                       rc.utc_now(), what="the ISO 3166-1 to FIPS 10-4 crosswalk (see fips_iso_notes.json)")
    rc.write_json(INPUTS / "fips_iso_notes.json", {
        "written_utc": rc.utc_now(), "rows": len(rows),
        "source": "GeoNames countryInfo.txt (ISO alpha-2, alpha-3, FIPS 10-4), cross-checked with GDELT's "
                  "LOOKUP-COUNTRIES.TXT names",
        "tld_extra": TLD_EXTRA, "tld_without_country": TLD_NONE, "fips_extra": FIPS_EXTRA,
        "iso_without_fips": sorted(r["iso2"] for r in rows if not r["fips"]),
        "gdelt_fips_without_iso": {k: gdelt_names[k] for k in unmatched_gdelt},
        "sold_tlds_without_country": ["ac", "ai", "am", "cc", "co", "fm", "gg", "gl", "im", "io", "la", "ly", "me",
                                      "ms", "nu", "sh", "tk", "to", "tv", "ws"],
        "spec": "'Outlet country', step 3: written before any value is read"})
    rc.log(f"  crosswalk: {len(rows)} rows; GDELT FIPS codes without an ISO code: {len(unmatched_gdelt)}")


# ── BPS's passport labels (table 1470), matched to ISO codes before any value is read ──────────────────────────
# kind: country | former (a former or alternative name of the same state) | part (a part of a country, a city or an
# exclave) | region (a residual group) | subtotal | total | indonesia | stateless | lain_lain | international |
# unclear | defunct. "Who visits" uses the rows of kind country and former only (country_row); W-9 adds up every row
# that is not a subtotal or the total. Labels as BPS writes them, listed from the WebAPI's metadata of 29 Oct 2026.
BPS_NAMES = [
    ("Malaysia", "MY", "country"), ("Singapore", "SG", "country"), ("Timor Leste", "TL", "country"),
    ("Indonesia", "ID", "indonesia"), ("Philippines", "PH", "country"), ("Thailand", "TH", "country"),
    ("Vietnam", "VN", "country"), ("Myanmar/Burma", "MM", "country"), ("Brunei Darussalam", "BN", "country"),
    ("Kamboja", "KH", "country"), ("Laos", "LA", "country"), ("<b>A S E A N</b>", "", "subtotal"),
    ("Hongkong, RRT", "HK", "country"), ("Republik Rakyat Tiongkok", "CN", "country"), ("India", "IN", "country"),
    ("South Korea", "KR", "country"), ("Japan", "JP", "country"), ("Turki", "TR", "country"),
    ("Mongolia", "MN", "country"), ("Kazakhstan", "KZ", "country"), ("Pakistan", "PK", "country"),
    ("Uzbekistan", "UZ", "country"), ("Bangladesh", "BD", "country"), ("Nepal", "NP", "country"),
    ("Taiwan", "TW", "country"), ("Srilanka", "LK", "country"), ("Other Asia", "", "region"),
    ("Maladewa", "MV", "country"), ("Kirgistan", "KG", "country"), ("Tajikhistan", "TJ", "country"),
    ("Bhutan", "BT", "country"), ("Afganistan", "AF", "country"), ("Turkmenistan", "TM", "country"),
    ("Stateless", "", "stateless"), ("Korea Utara", "KP", "country"), ("Macao, RRT", "MO", "country"),
    ("British Indian Ocean Teritory", "IO", "country"), ("Lain-lain", "", "lain_lain"),
    ("<b>TOTAL ASIA (Excl.ASEAN)</b>", "", "subtotal"), ("Saudi Arabia", "SA", "country"), ("Oman", "OM", "country"),
    ("Egypt", "EG", "country"), ("Jordan", "JO", "country"), ("Uni Emirat Arab", "AE", "country"),
    ("Yaman", "YE", "country"), ("Other Middle East", "", "region"), ("Iran", "IR", "country"),
    ("Kuwait", "KW", "country"), ("Irak", "IQ", "country"), ("Syiria", "SY", "country"),
    ("Palestina", "PS", "country"), ("Libanon", "LB", "country"), ("Bahrain", "BH", "country"),
    ("Qatar", "QA", "country"), ("Israel", "IL", "country"), ("TOTAL MIDDLE EAST", "", "subtotal"),
    ("United Kingdom", "GB", "country"), ("R u s i a", "RU", "country"), ("France", "FR", "country"),
    ("Germany", "DE", "country"), ("Netherlands", "NL", "country"), ("I t a l y", "IT", "country"),
    ("Spain", "ES", "country"), ("Polandia", "PL", "country"), ("Ukraine", "UA", "country"),
    ("Sweden", "SE", "country"), ("Denmark", "DK", "country"), ("Switzerland", "CH", "country"),
    ("Portugal", "PT", "country"), ("Ceko", "CZ", "country"), ("Irlandia (Ireland)", "IE", "country"),
    ("Belgium", "BE", "country"), ("Norway", "NO", "country"), ("Romania", "RO", "country"),
    ("Austria", "AT", "country"), ("Hongaria", "HU", "country"), ("Finland", "FI", "country"),
    ("Belarus", "BY", "country"), ("Lithuania", "LT", "country"), ("Slovakia", "SK", "country"),
    ("Estonia", "EE", "country"), ("Bulgaria", "BG", "country"), ("Yunani (Greece)", "GR", "country"),
    ("Latvia", "LV", "country"), ("Croasia", "HR", "country"), ("Other West Europe", "", "region"),
    ("Iceland (Islandia)", "IS", "country"), ("Malta", "MT", "country"), ("Luxemburg", "LU", "country"),
    ("Liechtenstein", "LI", "country"), ("Monako", "MC", "country"), ("Andorra", "AD", "country"),
    ("San Marino", "SM", "country"), ("Aruba", "AW", "country"), ("Scotlandia", "GB", "part"),
    ("Vatikan", "VA", "country"), ("Volta Atas", "BF", "former"), ("Hellenic", "GR", "former"),
    ("Wales", "GB", "part"), ("Other East Europe", "", "region"), ("Serbia", "RS", "country"),
    ("Slovenia", "SI", "country"), ("Armenia", "AM", "country"), ("Azerbaijan", "AZ", "country"),
    ("Cyprus", "CY", "country"), ("Macedonia", "MK", "country"), ("Bosnia Herzegovina", "BA", "country"),
    ("Georgia", "GE", "country"), ("Albania", "AL", "country"), ("Moldova", "MD", "country"),
    ("Montenegro", "ME", "country"), ("Republik Cosovo", "XK", "country"), ("Siberia", "RU", "part"),
    ("Yugoslavia", "", "defunct"), ("TOTAL EUROPE", "", "subtotal"), ("United States of America", "US", "country"),
    ("Canada", "CA", "country"), ("Brazilia", "BR", "country"), ("Kolombia", "CO", "country"),
    ("Argentina", "AR", "country"), ("Mexiko", "MX", "country"), ("Chili", "CL", "country"),
    ("Central America", "", "region"), ("Costarika", "CR", "country"), ("Guatemala", "GT", "country"),
    ("Panama", "PA", "country"), ("Honduras", "HN", "country"), ("El Salvador", "SV", "country"),
    ("Nicaragua", "NI", "country"), ("Belize", "BZ", "country"), ("South America", "", "region"),
    ("Peru", "PE", "country"), ("Venezuela", "VE", "country"), ("Ekuador", "EC", "country"),
    ("Uruguay", "UY", "country"), ("Paraguay", "PY", "country"), ("Bolivia", "BO", "country"),
    ("Suriname", "SR", "country"), ("Guyana", "GY", "country"), ("Falkland Islands", "FK", "country"),
    ("Guiana", "", "unclear"), ("Other America", "", "region"), ("UNO", "", "international"),
    ("Kuba", "CU", "country"), ("Dominika", "DM", "country"), ("Trinidad & Tobago", "TT", "country"),
    ("St. Kitts & Nevis", "KN", "country"), ("Jamaika", "JM", "country"), ("Barbados", "BB", "country"),
    ("Grenadines (Grenada)", "GD", "country"), ("St. Lucia", "LC", "country"),
    ("Antigua & Barbuda", "AG", "country"), ("Bahama Islands", "BS", "country"), ("Haiti", "HT", "country"),
    ("Dominika Rep.", "DO", "country"), ("St. Vincent", "VC", "country"), ("Alaska", "US", "part"),
    ("Bermuda", "BM", "country"), ("Martinique", "MQ", "country"), ("Puertorico", "PR", "country"),
    ("St. Christopher", "KN", "former"), ("Guadelope", "GP", "country"), ("TOTAL AMERICA", "", "subtotal"),
    ("Australia", "AU", "country"), ("Papua New Guinea", "PG", "country"), ("New Zealand", "NZ", "country"),
    ("Other Oceania", "", "region"), ("Fiji Islands", "FJ", "country"), ("Vanuatu", "VU", "country"),
    ("Tonga", "TO", "country"), ("Solomon Islands", "SB", "country"), ("Samoa", "WS", "country"),
    ("Nauru", "NR", "country"), ("Palau Rep.", "PW", "country"), ("Cooks Islands", "CK", "country"),
    ("Guam", "GU", "country"), ("Kaledonia", "", "unclear"), ("Karibati (Kiribati)", "KI", "country"),
    ("Marshall Islands", "MH", "country"), ("Micronesia Rep.", "FM", "country"), ("Niue", "NU", "country"),
    ("Polynesia", "", "unclear"), ("Samoa Barat", "WS", "former"), ("Tuvalu", "TV", "country"),
    ("Walis & Futuna", "WF", "country"), ("TOTAL OCEANIA", "", "subtotal"), ("South Africa", "ZA", "country"),
    ("Maroko", "MA", "country"), ("Other Africa", "", "region"), ("Kenya", "KE", "country"),
    ("Tunisia", "TN", "country"), ("Aljazair / Algeria", "DZ", "country"), ("Mauritius", "MU", "country"),
    ("Tanzania", "TZ", "country"), ("Libya", "LY", "country"), ("Nigeria", "NG", "country"),
    ("Mozambik", "MZ", "country"), ("Zimbabwe", "ZW", "country"), ("Sudan", "SD", "country"),
    ("Somalia", "SO", "country"), ("Ghana", "GH", "country"), ("Kamerun", "CM", "country"),
    ("Uganda", "UG", "country"), ("Malagasy (Madagascar)", "MG", "country"), ("Ethiopia", "ET", "country"),
    ("Congo Rep. Dem.", "CD", "country"), ("Seychelles", "SC", "country"), ("Burkina Faso", "BF", "country"),
    ("Rwanda", "RW", "country"), ("Zambia", "ZM", "country"), ("Malawi", "MW", "country"),
    ("Senegal", "SN", "country"), ("Comoros", "KM", "country"), ("Mali", "ML", "country"),
    ("Eritrea", "ER", "country"), ("Chad", "TD", "country"), ("Sierra Leona", "SL", "country"),
    ("Namibia", "NA", "country"), ("Gambia", "GM", "country"), ("Bostwana", "BW", "country"),
    ("Liberia", "LR", "country"), ("Swaziland", "SZ", "country"), ("Guinea", "GN", "country"),
    ("Cape Verde", "CV", "country"), ("Ivory Coast (Pantai Gading)", "CI", "country"), ("Congo", "CG", "country"),
    ("Burundi", "BI", "country"), ("Mauritania", "MR", "country"), ("Togo", "TG", "country"),
    ("Gabon", "GA", "country"), ("Lesotho", "LS", "country"), ("South Sudan", "SS", "country"),
    ("Niger", "NE", "country"), ("Djibouti", "DJ", "country"), ("Guinea Equator", "GQ", "country"),
    ("Afrika Tengah Rep.", "CF", "country"), ("Angola", "AO", "country"), ("Benin", "BJ", "country"),
    ("Sahara", "", "unclear"), ("Sao Tome & Principe", "ST", "country"), ("Zaire", "CD", "former"),
    ("Burkinabe", "BF", "former"), ("Cabinda", "AO", "part"), ("Guinea Bissau", "GW", "country"),
    ("Maseru", "LS", "part"), ("Zomba", "MW", "part"), ("TOTAL AFRICA", "", "subtotal"),
    ("GRAND TOTAL", "", "total"),
]
assert len(BPS_NAMES) == 248 and len({n for n, _, _ in BPS_NAMES}) == 248
BPS_NOTES = {
    "former": "a former or alternative name of a state that has its own row (Upper Volta, Zaire, Western Samoa, "
              "St Christopher, Burkinabe, Hellenic): counted with that state",
    "part": "a part of a country, a city or an exclave (Scotland, Wales, Alaska, Siberia, Cabinda, Maseru, Zomba): "
            "not a country row; the parent's ISO code is recorded",
    "unclear": "Guiana (French Guiana or Guyana?), Kaledonia (New Caledonia or Caledonia?), Polynesia (French "
               "Polynesia or the region?), Sahara (Western Sahara or the desert?): not a country row",
    "defunct": "Yugoslavia: no current state; not a country row",
}


def bps_names() -> None:
    """The name table, from the code above; no BPS call and no value."""
    BPS_DIR.mkdir(parents=True, exist_ok=True)
    gn_iso = {r["iso2"] for r in csv.DictReader(open(INPUTS / "fips_iso.csv", encoding="utf-8"))}
    bad = [(n, i) for n, i, k in BPS_NAMES if i and i not in gn_iso]
    if bad:
        raise SystemExit(f"ISO codes missing from the crosswalk: {bad}")
    out = BPS_DIR / "bps_names_1470.csv"
    with open(out, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["position", "label", "iso2", "kind", "country_row", "leaf"])
        for i, (label, iso2, kind) in enumerate(BPS_NAMES, start=1):
            w.writerow([i, label, iso2, kind, kind in ("country", "former"), kind not in ("subtotal", "total")])
    rc.add_to_manifest(BPS_DIR, out.name, "written here from table 1470's labels (no value read)", rc.utc_now(),
                       what="BPS's passport labels matched to ISO codes (see bps_names_1470.json)")
    rc.write_json(BPS_DIR / "bps_names_1470.json", {
        "written_utc": rc.utc_now(), "labels": len(BPS_NAMES), "notes": BPS_NOTES,
        "rule": "spec 'BPS: visitors': 'Who visits' uses country rows only; the Indonesia passport row, Stateless, "
                "Lain-lain and every subtotal row are left out. Written before any value is read.",
        "source_of_labels": "BPS WebAPI metadata of table 1470 (vervar), 29 Oct 2026, read without its cells"})
    rc.log(f"  bps names: {len(BPS_NAMES)} labels, "
           f"{sum(k in ('country', 'former') for _, _, k in BPS_NAMES)} country rows")


# ── BPS tables and the yearly book ──────────────────────────────────────────────────────────────────────────────
BPS_BASE = "https://webapi.bps.go.id/v1/api"
BPS_TABLES = {  # (domain, var): years
    ("0000", "1470"): range(2017, 2027),
    ("0000", "1150"): range(2008, 2027),
    ("5100", "106"): range(2009, 2027),
}
BPS_STATIC = {("5100", "28"): "Banyaknya Wisatawan Mancanegara ke Bali dan Indonesia, 1969-2025",
              ("5100", "193"): "Banyaknya Wisatawan Mancanegara yang Datang Langsung ke Bali Menurut Kebangsaan "
                               "2019-2024"}
BOOK_TITLE = "Statistik Kunjungan Wisatawan Mancanegara 2025"


def bps_get(path: str) -> tuple[dict, str, bytes]:
    k = rc.env_value("BPS_API_KEY")
    if not k:
        raise SystemExit("BPS_API_KEY is not set in .env")
    url = f"{BPS_BASE}/{path}/key/{k}/"
    shown = f"{BPS_BASE}/{path}/key/<BPS_API_KEY>/"
    r = get(url, timeout=120, redact=k)
    time.sleep(1.5)                              # one call at a time, with a pause
    if r.status_code != 200:
        raise RuntimeError(f"BPS HTTP {r.status_code} for {shown}")
    return r.json(), shown, r.content


def bps() -> None:
    BPS_DIR.mkdir(parents=True, exist_ok=True)
    names = [n for n, _, _ in BPS_NAMES]
    for (dom, var), years in BPS_TABLES.items():
        for y in years:
            name = f"table_{dom}_{var}_{y}.json"
            if (BPS_DIR / name).exists():
                continue
            j, shown, raw = bps_get(f"list/model/data/lang/ind/domain/{dom}/var/{var}/th/{y - 1900}")
            avail = j.get("data-availability")
            save(BPS_DIR, name, raw, shown, availability=avail, last_update=j.get("last_update"))
            if var == "1470" and avail == "available":
                labels = {int(v.get("val")): v.get("label") for v in j.get("vervar") or []}
                want = {i: n for i, n in enumerate(names, start=1)}
                if labels != want:                        # labels only; no cell is looked at
                    raise SystemExit(f"table 1470 {y}: labels differ from the name table "
                                     f"({sum(labels.get(i) != n for i, n in want.items())} positions); "
                                     f"the name table needs a look before any value is read")
            rc.log(f"  bps {dom}/{var} {y}: {avail}")
    for (dom, sid), title in BPS_STATIC.items():
        name = f"static_{dom}_{sid}.json"
        if (BPS_DIR / name).exists():
            continue
        j, shown, raw = bps_get(f"view/model/statictable/lang/ind/domain/{dom}/id/{sid}")
        got = ((j.get("data") or {}).get("title") or "")
        save(BPS_DIR, name, raw, shown, title=got)
        rc.log(f"  bps static {dom}/{sid}: {got[:90]}")
        if re.sub(r"\W+", " ", got).strip().lower() != re.sub(r"\W+", " ", title).strip().lower():
            rc.log(f"  NOTE static {dom}/{sid}: title differs from the one the spec cites ({title})")
    if not (BPS_DIR / "skwm_2025.pdf").exists():
        rows, page, pages = [], 1, 1
        while page <= pages:
            path = f"list/model/publication/lang/ind/domain/0000/keyword/{quote('wisatawan mancanegara')}"
            j, shown, raw = bps_get(path + (f"/page/{page}" if page > 1 else ""))
            data = j.get("data") or []
            if len(data) > 1:
                pages = int(data[0].get("pages", 1))
                rows += data[1]
                save(BPS_DIR, f"publications_p{page}.json", raw, shown)
            page += 1
        hit = [p for p in rows if (p.get("title") or "").strip() == BOOK_TITLE]
        if len(hit) != 1:
            raise SystemExit(f"the yearly book was not found exactly once in BPS's list ({len(hit)} hits)")
        pdf = hit[0]["pdf"]
        r = get(pdf, timeout=600)
        r.raise_for_status()
        if not r.content.startswith(b"%PDF"):
            raise SystemExit("the yearly book's download is not a PDF")
        e = save(BPS_DIR, "skwm_2025.pdf", r.content, pdf, title=BOOK_TITLE, pub_id=hit[0].get("pub_id"),
                 released=hit[0].get("rl_date"))
        rc.log(f"  yearly book: {e['bytes'] / 1e6:.1f} MB")
    rc.write_json(BPS_DIR / "terms.json", {
        "attribution": "Layanan ini menggunakan API Badan Pusat Statistik (BPS).",
        "note": "Not an official BPS product (spec 'BPS: visitors'). The key is read from .env and never stored."})


# ── World Bank ──────────────────────────────────────────────────────────────────────────────────────────────────
WB_SERIES = ("SP.POP.TOTL", "NY.GDP.MKTP.CD", "IT.NET.USER.ZS")


def worldbank() -> None:
    WB_DIR.mkdir(parents=True, exist_ok=True)
    for s in WB_SERIES:
        name = f"{s}_2024.json"
        if (WB_DIR / name).exists():
            continue
        url = f"https://api.worldbank.org/v2/country/all/indicator/{s}?date=2024&format=json&per_page=20000"
        r = get(url, timeout=120)
        r.raise_for_status()
        j = r.json()
        meta = j[0] if isinstance(j, list) and j else {}
        save(WB_DIR, name, r.content, url, lastupdated=meta.get("lastupdated"), rows=meta.get("total"),
             licence="CC BY 4.0")
        rc.log(f"  world bank {s}: {meta.get('total')} rows, updated {meta.get('lastupdated')}")
        time.sleep(1)
    if not (WB_DIR / "countries.json").exists():
        url = "https://api.worldbank.org/v2/country?format=json&per_page=400"
        r = get(url, timeout=120)
        r.raise_for_status()
        save(WB_DIR, "countries.json", r.content, url, licence="CC BY 4.0")
        rc.log("  world bank country list saved")


# ── BRICS ───────────────────────────────────────────────────────────────────────────────────────────────────────
BRICS_URL = "https://www.brics2026.gov.in/about-us/"          # the chair's site (India, 2026); members at #about_members
BRICS_ALIASES = {"UAE": "United Arab Emirates", "Russian Federation": "Russia", "Islamic Republic of Iran": "Iran"}


def _brics_members(page: str) -> list[str]:
    import html as _html
    i = page.find('id="about_members"')
    if i < 0:
        return []
    seg = re.sub(r"<script.*?</script>|<style.*?</style>", "", page[i:i + 30000], flags=re.S)
    lines = [ln.strip() for ln in _html.unescape(re.sub(r"<[^>]+>", "\n", seg)).split("\n") if ln.strip()]
    try:
        a = lines.index("BRICS Member Countries")
        b = lines.index("BRICS Partner Countries")
    except ValueError:
        return []
    return [BRICS_ALIASES.get(x, x) for x in lines[a + 1:b]]


def brics() -> None:
    """Spec 'Groups for Q9-b': the list is checked against the BRICS chair's official site; a difference stops the
    check for an amendment. The live page is tried first; if it refuses, the Internet Archive's latest copy of the
    same page is read and recorded, and the outcome says which one was read."""
    folder = rc.OUT / "brics"
    folder.mkdir(parents=True, exist_ok=True)
    rec = {"spec_members": sorted(rc.BRICS_NAMES), "spec_apart": ["Saudi Arabia"], "official_page": BRICS_URL,
           "checked_utc": rc.utc_now()}
    r = get(BRICS_URL, timeout=60, tries=2)
    rec["live_status"] = r.status_code
    page, source = None, None
    if r.status_code == 200:
        page, source = r.text, BRICS_URL
        save(folder, "official_live.html", r.content, BRICS_URL)
    else:
        wb = f"https://web.archive.org/web/{rc.today_utc():%Y%m%d}000000id_/{BRICS_URL}"
        r2 = get(wb, timeout=120, tries=2)
        rec["archive_status"] = r2.status_code
        if r2.status_code == 200:
            page, source = r2.text, r2.url
            save(folder, "official_archived.html", r2.content, r2.url)
    members = _brics_members(page) if page else []
    rec.update({"source_read": source, "official_members": members})
    if not members:
        rec["outcome"] = "not checked: the official page could not be read"
    else:
        diff = sorted(set(members) ^ set(rc.BRICS_NAMES))
        rec["difference"] = diff
        rec["outcome"] = ("same members" if not diff else
                          "a difference: Q9-b's BRICS group stops for an amendment (spec 'Groups for Q9-b')")
        if source != BRICS_URL:
            rec["outcome"] += "; read from the Internet Archive's copy, because the live page refused"
    rc.write_json(folder / "brics_check.json", rec)
    rc.log(f"  brics: live HTTP {rec['live_status']}; {rec['outcome']}; differ: {rec.get('difference')}")


# ── Wikidata and Wikimedia helpers ──────────────────────────────────────────────────────────────────────────────
WDQS = "https://query.wikidata.org/sparql"
WD_API = "https://www.wikidata.org/w/api.php"
_last_wdqs = [0.0]


def wdqs_ids(where: str, page: int = 50000) -> list[str]:
    """Item IDs matching a WHERE clause, one query at a time, paged by the item's IRI (keyset paging), inside the
    service's 60-second limit; a page that times out is asked again at half the size."""
    out, cursor, refusals = [], "", 0
    while True:
        filt = f'FILTER(STR(?item) > "{cursor}")' if cursor else ""
        q = f"SELECT DISTINCT ?item WHERE {{ {where} {filt} }} ORDER BY STR(?item) LIMIT {page}"
        wait = 3 - (time.time() - _last_wdqs[0])
        if wait > 0:
            time.sleep(wait)
        r = get(WDQS, params={"query": q}, timeout=75, tries=1, accept="text/tab-separated-values")
        _last_wdqs[0] = time.time()
        if r.status_code == 429:
            refusals += 1
            if refusals > 5:
                raise RuntimeError("WDQS refused five times in a row")
            time.sleep(min(float(r.headers.get("Retry-After", 60) or 60), 600))
            continue
        refusals = 0
        if r.status_code != 200 or "TimeoutException" in r.text[:2000]:
            if page <= 5000:
                raise RuntimeError(f"WDQS failed (HTTP {r.status_code}) at page size {page}: {where}")
            page //= 2
            rc.log(f"  WDQS HTTP {r.status_code}; page size now {page}")
            continue
        rows = [ln.strip() for ln in r.text.splitlines()[1:] if ln.strip()]
        iris = [x.strip("<>") for x in rows]
        out.extend(q for q in (i.rsplit("/", 1)[-1] for i in iris) if re.fullmatch(r"Q\d+", q))
        if len(rows) < page:
            break
        cursor = iris[-1]
    return out


def wd_entities(ids: list[str], props: str, extra: dict | None = None, workers: int = 3) -> dict:
    """wbgetentities in batches of 50, with maxlag; at most three requests at once and under 200 a minute (spec
    'Polite access', Wikimedia), each finishing before the next on its connection."""
    from concurrent.futures import ThreadPoolExecutor
    batches = [ids[i:i + 50] for i in range(0, len(ids), 50)]
    out = {}
    with ThreadPoolExecutor(max_workers=max(1, min(workers, 3))) as ex:
        for n, got in enumerate(ex.map(lambda b: _wd_batch(b, props, extra), batches), start=1):
            out.update(got)
            if n % 500 == 0:
                rc.log(f"    wbgetentities: {n * 50:,} of {len(ids):,}")
    return out


MAXLAG = 10        # read-only batches back off when Wikidata lags more than 10 s (the edit bots' 5 s blocked reads
                   # for minutes on end on 29 October, with one query-service host reporting 5.7 s throughout)


def _wd_batch(batch: list[str], props: str, extra: dict | None) -> dict:
    """One batch of up to 50 IDs. Replication lag above MAXLAG seconds waits as long as the server's Retry-After
    asks (at least 5 seconds), for up to two hours; a refusal (429, 5xx) waits for Retry-After, at least 5 seconds,
    doubling up to 5 minutes, ten times at most."""
    params = {"action": "wbgetentities", "ids": "|".join(batch), "props": props, "format": "json",
              "maxlag": MAXLAG, **(extra or {})}
    lagged = refused = 0
    t0 = time.time()
    while True:
        r = get(WD_API, params=params, timeout=90)
        j = r.json() if r.status_code == 200 else {}
        try:
            after = float(r.headers.get("Retry-After", 0))
        except ValueError:
            after = 0.0
        if r.status_code == 200 and j.get("error", {}).get("code") == "maxlag":
            lagged += 1
            if time.time() - t0 > 7200:
                raise RuntimeError(f"Wikidata stayed lagged for two hours (batch starting {batch[0]})")
            if lagged % 60 == 1:
                rc.log(f"    wbgetentities: Wikidata lagged ({j['error'].get('info', '')[:80]}); waiting")
            time.sleep(max(after, 5.0))
            continue
        if r.status_code != 200:
            refused += 1
            if refused > 10:
                raise RuntimeError(f"wbgetentities refused ten times (batch starting {batch[0]})")
            wait = max(after, min(5 * 2 ** (refused - 1), 300))
            rc.log(f"    wbgetentities: HTTP {r.status_code}, waiting {wait:.0f} s")
            time.sleep(wait)
            continue
        return j.get("entities", {})


def wikipedias() -> dict[str, str]:
    """dbname -> base URL for every Wikipedia in Wikimedia's site matrix (closed ones included)."""
    folder = WIKI_DIR
    p = folder / "sitematrix.json"
    if not p.exists():
        url = "https://meta.wikimedia.org/w/api.php?action=sitematrix&format=json&smlimit=max"
        r = get(url, timeout=120)
        r.raise_for_status()
        save(folder, "sitematrix.json", r.content, url)
    sm = json.loads(p.read_text())["sitematrix"]
    out = {}
    for k, v in sm.items():
        if k in ("count", "specials") or not isinstance(v, dict):
            continue
        for site in v.get("site", []):
            if site.get("code") == "wiki":
                out[site["dbname"]] = site["url"]
    return out


def truthy_values(claims: dict, prop: str) -> set[str]:
    """Best-rank (truthy) item values of a property, as WDQS's wdt: prefix reads them."""
    st = [s for s in claims.get(prop, []) if s.get("rank") != "deprecated"]
    pref = [s for s in st if s.get("rank") == "preferred"]
    out = set()
    for s in (pref or st):
        dv = (s.get("mainsnak") or {}).get("datavalue") or {}
        if dv.get("type") == "wikibase-entityid":
            out.add(dv["value"].get("id"))
    return out


# ── labels ──────────────────────────────────────────────────────────────────────────────────────────────────────
def labels() -> None:
    """Spec: the readers' Wikidata IDs and K-2's classes, each against the English label the spec gives."""
    given = dict(rc.READER_QIDS)
    for cat in rc.K2_CLASSES.values():
        given.update(cat)
    ents = wd_entities(sorted(given), "labels", {"languages": "en"})
    rows = []
    for q, name in sorted(given.items()):
        lab = ((ents.get(q) or {}).get("labels") or {}).get("en", {}).get("value")
        want = re.sub(r"^the ", "", name)
        rows.append({"qid": q, "spec": name, "wikidata_en": lab, "match": (lab or "").lower() == want.lower()})
    bad = [r for r in rows if not r["match"]]
    rc.write_json(WIKI_DIR / "label_check.json", {
        "checked_utc": rc.utc_now(), "rule": "the English label equals the spec's name (a leading 'the' and letter "
        "case aside); a mismatch stops the measure using that ID for an amendment", "rows": rows, "mismatches": bad})
    rc.log(f"  labels: {len(rows)} IDs, {len(bad)} mismatches" + (f": {[(r['qid'], r['spec'], r['wikidata_en']) for r in bad]}" if bad else ""))


# ── universe (question 8) and W-7 (a) ───────────────────────────────────────────────────────────────────────────
BASE_RULE = {  # clause -> WHERE clause; one membership property per query
    "P17": "?item wdt:P17 wd:Q252 .",
    "P27": "?item wdt:P27 wd:Q252 .",
    "P495": "?item wdt:P495 wd:Q252 .",
    "P1532": "?item wdt:P1532 wd:Q252 .",
    "P2341=Q252": "?item wdt:P2341 wd:Q252 .",
    "P2341=ID-item": "?item wdt:P2341 ?v . ?v wdt:P17 wd:Q252 .",
    "P183=Q252": "?item wdt:P183 wd:Q252 .",
    "P183=ID-item": "?item wdt:P183 ?v . ?v wdt:P17 wd:Q252 .",
}
WIDEN_CANDIDATES = ("P131", "P276", "P706", "P361", "P1001", "P205")
PETSCAN = ("https://petscan.wmcloud.org/?language=en&project=wikipedia&categories=WikiProject%20Indonesia%20articles"
           "&depth=0&ns%5B1%5D=1&format=json&doit=1")


def _candidates(clauses: dict) -> dict[str, set[str]]:
    folder = UNIVERSE_DIR / "queries"
    folder.mkdir(parents=True, exist_ok=True)
    out = {}
    for name, where in clauses.items():
        p = folder / f"{name}.json"
        if p.exists():
            out[name] = set(json.loads(p.read_text())["ids"])
            continue
        t0 = time.time()
        ids = wdqs_ids(where)
        rc.write_json(p, {"clause": name, "where": where, "queried_utc": rc.utc_now(), "endpoint": WDQS,
                          "n": len(set(ids)), "ids": sorted(set(ids))})
        out[name] = set(ids)
        rc.log(f"  WDQS {name}: {len(out[name]):,} items in {time.time() - t0:.0f} s")
    return out


SITELINKS = UNIVERSE_DIR / "sitelinks"


def _sitelinks(ids: set[str], wps: dict) -> dict[str, int]:
    """The number of Wikipedia sitelinks of each item. The titles stay on disk, in chunks of 5,000 items, so a stop
    can resume and memory stays small."""
    SITELINKS.mkdir(parents=True, exist_ok=True)
    count: dict[str, int] = {}
    for p in sorted(SITELINKS.glob("chunk_*.json")):
        count.update({q: len(v) for q, v in json.loads(p.read_text()).items()})
    todo = sorted(set(ids) - set(count), key=lambda q: int(q[1:]))
    rc.log(f"  sitelinks: {len(count):,} cached, {len(todo):,} to ask")
    n0 = len(list(SITELINKS.glob("chunk_*.json")))
    for c in range(0, len(todo), 5000):
        chunk = todo[c:c + 5000]
        ents = wd_entities(chunk, "sitelinks")
        got = {}
        for q in chunk:
            sl = (ents.get(q) or {}).get("sitelinks") or {}
            got[q] = [(s, v.get("title")) for s, v in sl.items() if s in wps]
        rc.write_json(SITELINKS / f"chunk_{n0 + c // 5000:04d}.json", got)
        count.update({q: len(v) for q, v in got.items()})
        rc.log(f"    sitelinks: {c + len(chunk):,} of {len(todo):,} asked")
    return {q: count[q] for q in ids}


def _write_sitelinks(members: set[str]) -> int:
    """The members' Wikipedia articles (qid, site, title), streamed from the chunks into one parquet."""
    import pyarrow as pa
    import pyarrow.parquet as pq
    sch = pa.schema([("qid", pa.string()), ("site", pa.string()), ("title", pa.string())])
    out = UNIVERSE_DIR / "universe_sitelinks.parquet"
    n = 0
    with pq.ParquetWriter(out, sch, compression="zstd") as w:
        for p in sorted(SITELINKS.glob("chunk_*.json")):
            rows = [(q, s, t) for q, v in json.loads(p.read_text()).items() if q in members for s, t in v]
            if rows:
                w.write_table(pa.table({"qid": [r[0] for r in rows], "site": [r[1] for r in rows],
                                        "title": [r[2] for r in rows]}, schema=sch))
                n += len(rows)
    return n


def _petscan_items() -> tuple[list[dict], str]:
    folder = UNIVERSE_DIR
    p = folder / "petscan_wikiproject_indonesia.json"
    if not p.exists():
        r = get(PETSCAN, timeout=900, tries=3)
        r.raise_for_status()
        save(folder, p.name, r.content, PETSCAN, what="English Wikipedia talk pages in Category:WikiProject "
             "Indonesia articles (the project's banner adds them), depth 0")
    fetched = rc.read_json(folder / "manifest.json")["files"][p.name]["fetched_utc"]
    pages = json.loads(p.read_text())["*"][0]["a"]["*"]
    titles = sorted({pg["title"] for pg in pages if pg.get("namespace") == 1})
    # the article of each talk page: its Wikidata item, and whether it is a redirect or missing
    q = folder / "petscan_articles.json"
    if q.exists():
        return rc.read_json(q)["articles"], fetched
    arts = []
    for i in range(0, len(titles), 50):
        batch = titles[i:i + 50]
        r = get("https://en.wikipedia.org/w/api.php", params={
            "action": "query", "format": "json", "formatversion": 2, "prop": "pageprops|info",
            "ppprop": "wikibase_item|disambiguation", "titles": "|".join(t.replace("_", " ") for t in batch)},
            timeout=60)
        r.raise_for_status()
        for pg in r.json().get("query", {}).get("pages", []):
            arts.append({"title": pg.get("title"), "pageid": pg.get("pageid"), "missing": bool(pg.get("missing")),
                         "redirect": bool(pg.get("redirect")),
                         "disambiguation": "disambiguation" in (pg.get("pageprops") or {}),
                         "qid": (pg.get("pageprops") or {}).get("wikibase_item")})
        if (i // 50) % 100 == 99:
            rc.log(f"    petscan articles: {i + 50:,} of {len(titles):,}")
    rc.write_json(q, {"read_utc": rc.utc_now(), "talk_pages": len(titles), "articles": arts})
    return arts, fetched


def universe() -> None:
    """Spec 'The universe for question 8' and W-7 (a). Nothing here reads a view."""
    final = UNIVERSE_DIR / "universe.json"
    if final.exists():
        rc.log("  universe already frozen; delete nothing, it stays as frozen")
        return
    wps = wikipedias()
    cand = _candidates(BASE_RULE)
    p17 = cand["P17"]
    all_ids = set().union(*cand.values())
    links = _sitelinks(all_ids, wps)
    members = {q for q in all_ids if links[q]}
    via = {q: sorted(c for c, s in cand.items() if q in s) for q in members}
    rc.log(f"  universe by the base rule: {len(members):,} items with a Wikipedia article "
           f"(of {len(all_ids):,} candidates)")

    # W-7 (a): coverage of English Wikipedia's WikiProject Indonesia, before any view is read
    arts, petscan_date = _petscan_items()
    art = [a for a in arts if not a["missing"] and not a["redirect"]]
    total = len(art)
    covered = {a["title"] for a in art if a["qid"] in members}
    steps = [{"rule": "base", "covered": len(covered), "articles": total,
              "share": len(covered) / total if total else None}]
    added: list[str] = []
    widen_ids: dict[str, set[str]] = {}
    share = steps[0]["share"]
    stop_reason = None
    if share is not None and share < 0.80:
        missing = [a for a in art if a["title"] not in covered and a["qid"]]
        mq = sorted({a["qid"] for a in missing})
        indo = p17 | {"Q252"}
        hits: dict[str, set[str]] = {p: set() for p in WIDEN_CANDIDATES}
        for i in range(0, len(mq), 50):                # claims batch by batch, keeping only the six properties
            for q, e in wd_entities(mq[i:i + 50], "claims").items():
                cl = e.get("claims") or {}
                for p in WIDEN_CANDIDATES:
                    if truthy_values(cl, p) & indo:
                        hits[p].add(q)
        rc.write_json(UNIVERSE_DIR / "w7a_candidates.json", {
            "missing_items": len(mq), "rule": "truthy value Q252 or an item whose P17 is Q252",
            "adds": {p: len(s) for p, s in hits.items()}})
        left = list(WIDEN_CANDIDATES)
        while share < 0.80 and len(added) < 3 and left:
            gain = {p: len({a["title"] for a in missing if a["qid"] in hits[p] and a["title"] not in covered})
                    for p in left}
            best = max(gain.values())
            tops = [p for p in left if gain[p] == best]
            if best == 0:                             # nothing left to add: the widening ends here
                steps.append({"rule": "no candidate property adds a missing item"})
                break
            if len(tops) > 1:
                stop_reason = f"a tie between {tops} ({best} items each): the spec gives no rule; amendment needed"
                break
            p = tops[0]
            left.remove(p)
            added.append(p)
            covered |= {a["title"] for a in missing if a["qid"] in hits[p]}
            share = len(covered) / total
            steps.append({"rule": f"+{p}", "adds": best, "covered": len(covered), "articles": total,
                          "share": share})
            rc.log(f"  W-7 (a): +{p} adds {best} articles, coverage now {share:.3f}")
        # the added properties widen the whole universe, not only the WikiProject's items
        if added and not stop_reason:
            wq = {}
            for p in added:
                wq[f"{p}=Q252"] = f"?item wdt:{p} wd:Q252 ."
                wq[f"{p}=ID-item"] = f"?item wdt:{p} ?v . ?v wdt:P17 wd:Q252 ."
            widen_ids = _candidates(wq)
            new = set().union(*widen_ids.values()) - all_ids
            links.update(_sitelinks(new, wps))
            for name, s in widen_ids.items():
                for q in s:
                    if links.get(q):
                        members.add(q)
                        via.setdefault(q, [])
                        if name not in via[q]:
                            via[q].append(name)
    if stop_reason:                                   # nothing is frozen: the lead writes an amendment first
        rc.write_json(UNIVERSE_DIR / "w7a_stopped.json", {"stopped_utc": rc.utc_now(), "reason": stop_reason,
                                                          "steps": steps, "added_so_far": added})
        raise SystemExit(f"W-7 (a) stopped: {stop_reason}")
    verdict = ("covers" if share is not None and share >= 0.80 else
               "the universe misses some Indonesian topics (K-1 to K-3 say so)")
    rec_a = {"petscan_query": PETSCAN, "petscan_fetched_utc": petscan_date,
             "articles": total, "redirects_or_missing_left_out": len(arts) - total,
             "articles_without_item": sum(1 for a in art if not a["qid"]),
             "disambiguation_pages": sum(1 for a in art if a["disambiguation"]),
             "steps": steps, "added_properties": added, "coverage": share, "mark": 0.80, "outcome": verdict}
    # freeze: the item list with the clauses each entered through, and their Wikipedia articles
    import pandas as pd
    uni = pd.DataFrame({"qid": sorted(members, key=lambda q: int(q[1:]))})
    uni["clauses"] = uni["qid"].map(lambda q: "|".join(sorted(via[q])))
    uni["wikipedias"] = uni["qid"].map(lambda q: links[q])
    uni.to_parquet(UNIVERSE_DIR / "universe.parquet", index=False)
    n_links = _write_sitelinks(members)
    added_rule = {}
    for p in added:
        added_rule[f"{p}=Q252"] = f"?item wdt:{p} wd:Q252 ."
        added_rule[f"{p}=ID-item"] = f"?item wdt:{p} ?v . ?v wdt:P17 wd:Q252 ."
    rec = {"frozen_utc": rc.utc_now(), "items": len(uni), "rule": {
        "clauses": BASE_RULE, "added_by_w7a": added_rule,
        "sitelink": "at least one sitelink to a Wikipedia in Wikimedia's site matrix (closed ones included)",
        "values": "truthy (best-rank) statements, as WDQS's wdt: prefix reads them",
        "endpoint": WDQS + " (the main graph; scholarly articles live in a separate graph since May 2025)"},
        "by_clause": {c: int(sum(c in v for v in via.values())) for c in list(BASE_RULE) + list(widen_ids)},
        "w7a": rec_a, "wikipedia_articles": n_links, "files": ["universe.parquet", "universe_sitelinks.parquet"]}
    rc.write_json(final, rec)
    for name in ("universe.parquet", "universe_sitelinks.parquet"):
        rc.add_to_manifest(UNIVERSE_DIR, name, WDQS + " + " + WD_API, rec["frozen_utc"])
    rc.write_json(rc.CHECKS / "W-7.json", {
        "id": "W-7", "what": "Is the universe right?", "part_a": rec_a, "part_b": "pending (after views)",
        "status": f"(a) {verdict}", "spec": "cases/global-narrative/spec/revamp-2026-10.md (23d72e9)",
        "code_md5": rc.code_hashes(), "computed_utc": rc.utc_now()})
    rc.log(f"  universe frozen: {len(uni):,} items; W-7 (a): {verdict} ({share:.3f} of {total:,} articles)")


# ── W-5's control set ───────────────────────────────────────────────────────────────────────────────────────────
# the top list counts user traffic only; its path takes the access method where per-article takes the agent
TOP_URL = "https://wikimedia.org/api/rest_v1/metrics/pageviews/top/en.wikipedia/all-access/2025/08/all-days"


def w5() -> None:
    """The 50 most-viewed English Wikipedia articles of August 2025 (agent user), skipping the Main Page, special
    pages and other namespaces, the universe and the country articles; frozen without their views."""
    import pandas as pd
    if not (UNIVERSE_DIR / "universe.json").exists():
        raise SystemExit("freeze the universe first (W-5 skips its items)")
    out = WIKI_DIR / "w5_control.json"
    if out.exists():
        rc.log("  W-5 control set already frozen")
        return
    uni = set(pd.read_parquet(UNIVERSE_DIR / "universe.parquet")["qid"])
    r = get(TOP_URL, timeout=60)
    r.raise_for_status()
    raw_sha = __import__("hashlib").sha256(r.content).hexdigest()
    arts = r.json()["items"][0]["articles"]
    ranked = [(a["rank"], a["article"]) for a in sorted(arts, key=lambda a: a["rank"])]   # views dropped here
    ns = get("https://en.wikipedia.org/w/api.php", params={
        "action": "query", "meta": "siteinfo", "siprop": "namespaces|namespacealiases", "format": "json",
        "formatversion": 2}, timeout=60).json()["query"]
    prefixes = {v["name"] for v in ns["namespaces"].values() if v["id"] != 0} | \
               {v.get("canonical", "") for v in ns["namespaces"].values() if v["id"] != 0} | \
               {a["alias"] for a in ns["namespacealiases"]}
    prefixes.discard("")
    titles = [t for _, t in ranked]
    info = {}
    for i in range(0, len(titles), 50):
        batch = [t.replace("_", " ") for t in titles[i:i + 50]]
        j = get("https://en.wikipedia.org/w/api.php", params={
            "action": "query", "format": "json", "formatversion": 2, "prop": "pageprops|info",
            "ppprop": "wikibase_item", "titles": "|".join(batch)}, timeout=60).json()["query"]
        norm = {n["from"]: n["to"] for n in j.get("normalized", [])}
        pages = {p["title"]: p for p in j.get("pages", [])}
        for t in batch:
            p = pages.get(norm.get(t, t), {})
            info[t] = {"pageid": p.get("pageid"), "missing": bool(p.get("missing")) or "pageid" not in p,
                       "redirect": bool(p.get("redirect")), "qid": (p.get("pageprops") or {}).get("wikibase_item")}
    kept, skipped = [], []
    for rank, t in ranked:
        tt = t.replace("_", " ")
        pre = tt.split(":", 1)[0] if ":" in tt else ""
        i = info.get(tt, {})
        why = ("Main Page" if tt == "Main Page" else "special or other namespace" if pre in prefixes else
               "unknown title" if t == "-" else "not an existing article" if i.get("missing") else
               "redirect" if i.get("redirect") else "in the universe" if i.get("qid") in uni else
               "a country article" if i.get("qid") in rc.COUNTRY_QIDS else None)
        if why:
            skipped.append({"rank": rank, "title": t, "why": why})
        elif len(kept) < 50:
            kept.append({"rank": rank, "title": t, "pageid": i.get("pageid"), "qid": i.get("qid")})
    rc.write_json(out, {"frozen_utc": rc.utc_now(), "source": TOP_URL, "source_sha256": raw_sha,
                        "rule": "spec W-5: skipping the Main Page, special pages, the universe and the country "
                                "articles of Indonesia, the panel and the three shown countries; pages in other "
                                "namespaces and redirects are not articles",
                        "control": kept, "skipped_before_the_50th": [s for s in skipped
                                                                     if s["rank"] <= (kept[-1]["rank"] if kept else 0)]})
    rc.add_to_manifest(WIKI_DIR, out.name, TOP_URL, rc.utc_now(), what="W-5's control set, frozen without views")
    rc.log(f"  W-5 control set: {len(kept)} articles frozen (views not kept)")


# ── redirects of Bali and Indonesia ─────────────────────────────────────────────────────────────────────────────
def redirects() -> None:
    folder = WIKI_DIR
    out = folder / "redirects_bali_indonesia.json"
    if out.exists():
        rc.log("  redirect lists already fetched")
        return
    wps = wikipedias()
    ents = wd_entities(list(rc.BALI_QIDS) + ["Q252"], "sitelinks|labels", {"languages": "en"})
    rows, failed = [], []
    for q in list(rc.BALI_QIDS) + ["Q252"]:
        for site, v in sorted(((ents[q].get("sitelinks") or {}).items())):
            if site not in wps:
                continue
            api = wps[site] + "/w/api.php"
            params = {"action": "query", "format": "json", "formatversion": 2, "prop": "redirects|pageprops",
                      "ppprop": "disambiguation", "titles": v["title"], "rdlimit": "max",
                      "rdprop": "pageid|title"}
            reds, page = [], {}
            try:
                while True:
                    time.sleep(0.4)                      # well under 200 requests a minute
                    j = get(api, params=params, timeout=60).json()
                    pg = (j.get("query", {}).get("pages") or [{}])[0]
                    page = page or pg
                    reds += [{"pageid": x.get("pageid"), "ns": x.get("ns"), "title": x.get("title")}
                             for x in pg.get("redirects", [])]
                    if "continue" not in j:
                        break
                    params.update(j["continue"])
            except Exception as e:  # noqa: BLE001 — recorded; W-3 says "no list" for that article
                failed.append({"qid": q, "site": site, "title": v["title"], "error": type(e).__name__})
                continue
            rows.append({"qid": q, "site": site, "title": v["title"], "pageid": page.get("pageid"),
                         "disambiguation": "disambiguation" in (page.get("pageprops") or {}),
                         "redirects": reds})
    rc.write_json(out, {"fetched_utc": rc.utc_now(), "method": "MediaWiki API prop=redirects on each Wikipedia "
                        "article linked to Q3125978, Q4648 and Q252 (spec 'Bali', W-3)", "articles": rows,
                        "failed": failed})
    rc.add_to_manifest(folder, out.name, "<each Wikipedia>/w/api.php?action=query&prop=redirects", rc.utc_now())
    rc.log(f"  redirects: {len(rows)} articles, {sum(len(r['redirects']) for r in rows):,} redirects, "
           f"{sum(r['disambiguation'] for r in rows)} disambiguation pages, {len(failed)} failed")


STEPS = {"inputs": inputs, "crosswalk": crosswalk, "bps_names": bps_names, "bps": bps, "worldbank": worldbank,
         "brics": brics, "labels": labels, "universe": universe, "w5": w5, "redirects": redirects}


def main() -> int:
    rc.setup_log("prep", where="laptop")
    steps = sys.argv[1:] or ["all"]
    if steps == ["all"]:
        steps = list(STEPS)
    for s in steps:
        rc.log(f"prep {s}")
        STEPS[s]()
    return rc.OK


if __name__ == "__main__":
    rc.main_guard(main)
