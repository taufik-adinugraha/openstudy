#!/usr/bin/env python3
"""Write the satellite data behind /learn/orbits/ from the checked satellite inventory.

    python3 openstudy/tools/satellites/build.py --inventory PATH [--reader PATH]          write both outputs
    python3 openstudy/tools/satellites/build.py --inventory PATH [--reader PATH] --check  exit 1 if either is stale
    python3 openstudy/tools/satellites/build.py --inventory PATH [--reader PATH] --notes  also list what it assumed

    --reader defaults to reader.json beside the inventory, when there is one.

Outputs:
  openstudy/src/data/satellites.js   who owns and flies each satellite, how to get its data, the
                                     reader's lines about it, and which of our cases read it
  ops/orbits-want.json               the catalogue numbers ops/orbits fetches element sets for

WHY A GENERATOR. The inventory is checked entry by entry and its corrections are made there,
not in these files. Re-running this picks them up. Nothing in the outputs is typed by hand
except what is not a fact about a satellite: the family names, blurbs and colours below
(design), the words for each access level (presentation) and cases.json (which of our cases
read which satellite, kept beside this script).

TWO KINDS OF TEXT, AND ONLY ONE IS SHOWN. The inventory's free text -- status, end, terms,
orbit summaries, notes, and owner and operator too -- is research: facts mixed with how they
were found ("not stated in the sources read", "CelesTrak 806 x 811", "OSCAR also lists ...").
None of it reaches a page. What a reader sees is:
  - the structured fields: name, list, family, access level, launch date, the end date when
    it is a plain date, a geostationary satellite's longitude, and numbers (swath, offsets,
    orbit height, tilt and period);
  - the reader text an editor writes into reader.json, keyed by entry id: status_label,
    status_line, end_line, access_line, orbit_line, owner_line and operator_line. An entry
    without one shows the structured fields alone. Nothing falls back to the research text.
Every string written is then scanned with ops/gates' internal-note patterns (and a few more
of this inventory's own); a hit fails the run, so a note cannot slip onto a page.

WHAT IT CHOOSES, AND HOW -- every rule is mechanical, so a correction is never lost to a hand
edit:
  - DRAWN: every operating entry with a catalogue number and an Earth orbit. Entries that share
    a catalogue number are instruments on one spacecraft (the ISS, GEO-KOMPSAT-2B) and become
    ONE object listing them; an instrument whose data are not yet public rides along on its
    host's card, marked so. An entry at L1 (DSCOVR) is listed, not drawn.
  - DATA LINK: the inventory's `data.link` when it chose one (the route that matches the
    access badge), otherwise the first link in its portal text that is not an API endpoint or a
    DOI. Named from LINK_NAMES; a link without a name stops the run.
  - LOOK SIDE: the inventory's `look` field, set from a source for every radar and lidar
    ("left", "right", "both", "down"; null for the rest). An entry with offset_km and no side
    stops the run: nothing is guessed from free text.
  - NOT DRAWN: an operating entry at L1, without a catalogue number, or whose orbit carries
    `no_elements` (CelesTrak publishes no element set for it) is listed, not drawn, and is
    left out of ops/orbits-want.json.
  - DATA STOPPED (retired): the inventory's `stopped_date`, when it is a plain date.
  - AS OF: the inventory's `as_of`, exported once as AS_OF.
  - ORDER: by family, then low orbits before high ones, then by name.

Stdlib only.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from importlib.machinery import SourceFileLoader
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
OUT_JS = ROOT / "openstudy" / "src" / "data" / "satellites.js"
OUT_WANT = ROOT / "ops" / "orbits-want.json"
CASES_FILE = HERE / "cases.json"
GATES = ROOT / "ops" / "gates"

# ── design, not data ────────────────────────────────────────────────────────────────────────
# FAMILY IS WHAT AN INSTRUMENT SENSES, not what it is called; the inventory assigns it. The
# colours are one categorical set validated ALL-PAIRS (a globe puts any two families side by
# side) on both of the page's surfaces with the dataviz validator; the result is pasted into
# the generated header. Change a colour and re-run the validator before shipping.
FAMILIES = {
    "light": {"label": "Light and heat", "color": "#0FA974",
              "blurb": "Records sunlight bouncing off the ground, and the heat the ground gives off."},
    "radar": {"label": "Radar", "color": "#D76F0B",
              "blurb": "Sends its own microwave pulses and times the echo, so darkness and cloud do not stop it."},
    "microwave": {"label": "Microwave glow", "color": "#7244F0",
                  "blurb": "Picks up the faint microwaves that sea, soil, ice and air give off by themselves, which pass through cloud."},
    "air": {"label": "The air itself", "color": "#3892ED",
            "blurb": "Measures gases and fine particles by the colours of light they absorb or give off."},
    "laser": {"label": "Laser", "color": "#C3184C",
              "blurb": "Fires laser pulses and times their echo, to measure the height of ice, trees, cloud and dust."},
    "gravity": {"label": "Gravity, magnetism and GPS", "color": "#D654BD",
                "blurb": "Measures the pull of gravity and the magnetic field, or how signals from GPS and other navigation satellites bend through the air and bounce off the sea."},
}
PALETTE_RESULT = [
    "node validate_palette.js \"#0FA974,#D76F0B,#7244F0,#3892ED,#C3184C,#D654BD\" --mode dark --pairs all",
    "on --surface \"#0A0E0D\" and again on --surface \"#121918\"; both runs print:",
    "  [PASS] Lightness band         all 6 inside L 0.48–0.67",
    "  [PASS] Chroma floor           all 6 >= 0.1",
    "  [PASS] CVD separation         worst all-pairs #D654BD↔#3892ED ΔE 9.8 (deutan) · tritan 3.9",
    "  [PASS] Normal-vision floor    worst all-pairs #D654BD↔#C3184C ΔE 17.3 (normal)",
    "  [PASS] Contrast vs surface    all 6 >= 3:1",
    "  → ALL CHECKS PASS  (exit 0)",
]
# The one wording set for access: the four badges. Every page says a satellite's access level
# in these words and no others; a reader line (access_line) adds only the details.
ACCESS_WORDS = {"open": "Free, no account", "registration": "Free, with an account",
                "conditions": "Free, with conditions", "partial": "Only some data free"}
STATUS_LABELS = ("operating", "extended mission", "standby", "commissioning", "partly working", "retired")
READER_FIELDS = {"status_label": "statusLabel", "status_line": "statusLine", "end_line": "endLine",
                 "access_line": "accessLine", "orbit_line": "orbitLine",
                 "owner_line": "owner", "operator_line": "operator",
                 "type_line": "type_line", "for_line": "for_line"}
# Which way an instrument looks: "left" or "right" of the track (side-looking imaging radar),
# "both" (an interferometer with a strip either side), "down" (altimeters, rain and cloud
# radars, lidars), or null (everything else: scanners whose strip is centred on the track).
LOOKS = ("left", "right", "both", "down")
PLAIN_DATE = re.compile(r"^\d{4}(?:-\d{2}(?:-\d{2})?)?$")

# Readable names for data links (presentation, not facts): the first prefix that matches a
# link's URL names it. A link with no name here stops the run, so no page shows a bare host
# name or a doi.org address.
LINK_NAMES = [
    ("https://registry.opendata.aws/noaa-goes", "NOAA GOES data on AWS"),
    ("https://registry.opendata.aws/noaa-himawari", "NOAA Himawari data on AWS"),
    ("https://registry.opendata.aws/noaa-gk2a", "NOAA GEO-KOMPSAT-2A data on AWS"),
    ("https://registry.opendata.aws/noaa-jpss", "NOAA JPSS data on AWS"),
    ("https://registry.opendata.aws/radarsat-1", "RADARSAT-1 data on AWS"),
    ("https://noaa-cdr-microwave-imager-brit-temp", "NOAA microwave climate records on AWS"),
    ("https://dataspace.copernicus.eu", "Copernicus Data Space Ecosystem"),
    ("https://data.eumetsat.int", "EUMETSAT Data Store"),
    ("https://search.earthdata.nasa.gov", "NASA Earthdata Search"),
    ("https://www.earthdata.nasa.gov/data/catalog/larc-cloud-dscovr-epic", "NASA Earthdata: DSCOVR EPIC"),
    ("https://www.earthdata.nasa.gov/data/platforms/space-based-platforms/calipso", "NASA Earthdata: CALIPSO"),
    ("https://www.earthdata.nasa.gov", "NASA Earthdata"),
    ("https://cmr.earthdata.nasa.gov", "NASA Earthdata"),
    ("https://asdc.larc.nasa.gov", "NASA Atmospheric Science Data Center"),
    ("https://disc.gsfc.nasa.gov", "NASA GES DISC"),
    ("https://gpm.nasa.gov", "NASA GPM data sources"),
    ("https://jsimpsonhttps.pps.eosdis.nasa.gov", "NASA Precipitation Processing System"),
    ("https://podaac.jpl.nasa.gov", "NASA PO.DAAC"),
    ("https://nsidc.org", "NASA NSIDC DAAC"),
    ("https://search.asf.alaska.edu", "Alaska Satellite Facility (ASF) Vertex"),
    ("https://earthexplorer.usgs.gov", "USGS EarthExplorer"),
    ("https://www.class.noaa.gov", "NOAA CLASS"),
    ("https://www.ncei.noaa.gov", "NOAA NCEI archive"),
    ("https://earth.esa.int", "ESA Earth Online"),
    ("https://swarm-diss.eo.esa.int", "ESA Swarm data access"),
    ("https://gportal.jaxa.jp", "JAXA G-Portal"),
    ("https://www.eorc.jaxa.jp", "JAXA EORC"),
    ("https://data2.gosat.nies.go.jp", "NIES GOSAT Data Archive Service"),
    ("https://prdct.gosat-2.nies.go.jp", "NIES GOSAT-2 Product Archive"),
    ("https://satellite.nsmc.org.cn", "FENGYUN Satellite Data Service"),
    ("https://data.nsmc.org.cn", "FENGYUN Satellite Data Service"),
    ("https://www.mosdac.gov.in", "ISRO MOSDAC"),
    ("https://bhoonidhi.nrsc.gov.in", "ISRO Bhoonidhi"),
    ("https://www.aviso.altimetry.fr", "CNES AVISO+"),
    ("https://aviso-data-center.cnes.fr", "CNES AVISO+ data center"),
    ("https://geodes-portal.cnes.fr", "CNES GEODES"),
    ("https://microcarb.aeris-data.fr", "AERIS MicroCarb portal"),
    ("https://www.hydrognss.org", "HydroGNSS data portal"),
    ("https://hydrognss.org", "HydroGNSS data portal"),
    ("https://data.inpe.br", "INPE Brazil Data Cube"),
    ("https://planning.enmap.org", "EnMAP Instrument Planning Portal"),
    ("https://prisma.asi.it", "ASI PRISMA portal"),
    ("https://phisat2.insula.earth", "CGI Insula: Φsat-2"),
    ("https://www.sdgsat.ac.cn", "SDGSAT-1 Open Science Program"),
    ("https://data.carbonmapper.org", "Carbon Mapper data portal"),
    ("https://www.methanesat.org", "MethaneSAT data portal"),
    ("https://databace.scisat.ca", "DatabACE (ACE science team)"),
    ("https://research-groups.usask.ca/osiris", "University of Saskatchewan: OSIRIS data"),
    ("https://data.cosmic.ucar.edu", "UCAR COSMIC data archive"),
    ("https://tacc.cwa.gov.tw", "TACC: TRITON data"),
    ("https://isdc.gfz.de", "GFZ ISDC"),
    ("https://isdc-data.gfz.de", "GFZ ISDC"),
    ("https://terrascope.be", "VITO Terrascope"),
    ("https://www.cloudsat.cira.colostate.edu", "CloudSat Data Processing Center"),
    ("https://data.kma.go.kr", "KMA Open MET Data Portal"),
    ("https://nesc.nier.go.kr", "Korea Environmental Satellite Center"),
    ("https://www.nosc.go.kr", "Korea Ocean Satellite Center"),
    ("https://electro.ntsomz.ru", "Roscosmos Elektro-L website"),
    ("https://arctic.ntsomz.ru", "Roscosmos Arktika-M website"),
    ("https://mss.must.edu.mo", "MUST MSS-1 data site"),
    ("https://www.eodms-sgdot.nrcan-rncan.gc.ca", "Natural Resources Canada EODMS"),
    ("ftp://ftp.space.dtu.dk", "DTU Space FTP archive"),
]
REGIME_RANK = {"sun-synchronous": 0, "low Earth orbit": 0, "iss": 0, "highly elliptical": 1, "geostationary": 2}
NOT_DRAWN_REGIMES = {"l1"}

# ── notes the inventory's researchers wrote to themselves ───────────────────────────────────
# No inventory text is written, so these are the last line of defence: with ops/gates' own
# patterns they check every string that is (reader.json's lines, the names), and a hit stops
# the run.
NOTE_RES = [re.compile(p) for p in (
    r"\bI (?:found|did|could|was|checked|used|read|saw|think|have|had)\b",
    r"(?i)\b(?:pages?|sources?) read\b",
    r"(?i)\bno (?:page|source) read\b",
    r"(?i)\bre-?checked\b",
    r"(?i)\bnot checked\b",
    r"(?i)satellites\.js",
    r"(?i)\bthis task\b",
    r"(?i)\bthe brief\b",
    r"(?i)\bseparate entry\b",
    r"(?i)\bnot (?:been )?confirmed\b",
    r"(?i)\bcould not be (?:reached|confirmed|checked|found|verified)\b",
    r"(?i)\bunreachable\b",
    r"(?i)\bsaved earlier\b",
    r"(?i)computed_check",
    r"(?i)\(computed\)",
    r"(?i)\bcarried over from\b",
    r"(?i)\bfound no\b",
    r"(?i)\b(?:was|were) not found\b",
    r"(?i)\(not found\)",
    r"(?i)\bno\b[^.;()]{0,60}?\b(?:was |were )?found\b",
    r"(?i)\bnot stated\b",
    # where a fact was looked up, rather than the fact: "OSCAR lists ...", "CelesTrak 806 x 811"
    r"(?i)\b(?:OSCAR|CEOS|CelesTrak|SATCAT|CMR)\b[^.;()]{0,24}?\b(?:lists?|listed|gives?|says|records?|shows?)\b",
    r"(?i)\bCelesTrak[,:]? \d",
    r"\b[A-Z][A-Za-z.+]{2,} (?:also )?(?:describes|says|lists|gives|notes|reports)\b",
    r"^\(\s*[A-Z][^():']{1,40}:\s*['‘\"]",          # (AWS registry: '...'): a quoted source
)]
NO_SPLIT = ("e.g.", "i.e.", "etc.", "vs.", "No.", "Nos.", "cf.", "approx.", "ca.", "St.", "Mt.", "U.S.", "U.K.",
            "Jan.", "Feb.", "Mar.", "Apr.", "Aug.", "Sep.", "Sept.", "Oct.", "Nov.", "Dec.", "Inc.", "Ltd.", "Dr.")


def sentences(text: str) -> list[str]:
    """Split on sentence ends, but not after an abbreviation such as U.S. or e.g."""
    out, start = [], 0
    for m in re.finditer(r"(?<=[.!?])['’\"”)]?\s+(?=[A-Z0-9'‘\"“(])", text):
        if any(text[start:m.start()].endswith(a) for a in NO_SPLIT):
            continue
        out.append(text[start:m.end()].strip())
        start = m.end()
    if text[start:].strip():
        out.append(text[start:].strip())
    return out


def is_note(s: str) -> bool:
    return any(r.search(s) for r in NOTE_RES)


def gate_patterns():
    """ops/gates' internal-note patterns, so this file is held to the same rule as the pages."""
    try:
        g = SourceFileLoader("ops_gates", str(GATES)).load_module()
        return [(rx, why) for rx, why in g._NOTE_RE]
    except Exception as e:                      # the generator still runs; the gap is reported
        print(f"  (could not load ops/gates' patterns: {e}; using this file's own)", file=sys.stderr)
        return []


# ── small parsers ───────────────────────────────────────────────────────────────────────────
URL_RE = re.compile(r"(?:https?|ftp)://[^\s;,()'\"]+")
API_RE = re.compile(r"/stac\b|/api/|//api\.|//doi\.org/")


def link_name(url: str) -> str:
    for prefix, name in LINK_NAMES:
        if url.startswith(prefix):
            return name
    raise SystemExit(f"no readable name for the data link {url}: add one to LINK_NAMES")


def data_link(data) -> dict | None:
    """The data link a page shows: the inventory's chosen `data.link` when it has one (the route
    that matches the access badge), otherwise the first human-facing link in the portal text.
    Named by LINK_NAMES, never by its bare host."""
    if not isinstance(data, dict):
        return None
    chosen = data.get("link")
    if isinstance(chosen, dict) and chosen.get("url"):
        return {"url": chosen["url"], "label": chosen.get("label") or link_name(chosen["url"])}
    text = data.get("portal")
    if not isinstance(text, str):
        return None
    for m in URL_RE.finditer(text):
        url = m.group(0).rstrip(".")
        if API_RE.search(url):
            continue
        return {"url": url, "label": link_name(url)}
    return None


def natural(name: str):
    return [int(p) if p.isdigit() else p.lower() for p in re.split(r"(\d+)", name)]


def slug(s: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")


def number(v):
    return v if isinstance(v, (int, float)) and not isinstance(v, bool) else None


def orbit_numbers(e: dict) -> dict:
    o = e.get("orbit") or {}
    out = {}
    alt = o.get("altitude_km")
    if number(alt) is not None:
        out["altKm"] = alt
    elif isinstance(alt, dict) and number(alt.get("apogee")) is not None and number(alt.get("perigee")) is not None:
        out["altKm"] = {"apogee": alt["apogee"], "perigee": alt["perigee"]}
    for k, out_k in (("inclination_deg", "incDeg"), ("period_min", "periodMin")):
        if number(o.get(k)) is not None:
            out[out_k] = o[k]
    return out


def look_side(e: dict) -> str | None:
    """The inventory's own `look` field, set from a source for every radar and lidar. A strip
    measured to one side (offset_km) must say which side: no guessing from free text."""
    look = e.get("look")
    if look is not None and look not in LOOKS:
        raise SystemExit(f"inventory: {e['id']}: look {look!r} is not one of {', '.join(LOOKS)} or null")
    if e.get("offset_km") and look not in ("left", "right", "both"):
        raise SystemExit(f"inventory: {e['id']}: has offset_km but no look side (left, right or both)")
    return look


def has_no_elements(e: dict) -> bool:
    """CelesTrak publishes no element set for it, so it cannot be drawn (orbit.no_elements)."""
    return bool((e.get("orbit") or {}).get("no_elements"))


# ── one entry, as a page sees it ────────────────────────────────────────────────────────────
def part_of(e: dict, reader: dict, cases: dict, notes: list[str]) -> dict:
    w = e["id"]
    r = reader.get(w) or {}
    p: dict = {"id": w, "name": e["name"], "list": e["list"], "family": e["family"]}
    if isinstance(e.get("launched"), str) and re.match(r"^\d{4}-\d{2}-\d{2}$", e["launched"]):
        p["launched"] = e["launched"]
    if e.get("access") in ACCESS_WORDS:
        p["access"] = e["access"]
    # the badge: one of the four access wordings; none for a satellite whose data are not out yet
    # and none where no source says the data are free (`free_unstated`): its access line says what the source says
    p["access_badge"] = (ACCESS_WORDS.get(e.get("access"))
                         if e["list"] != "upcoming" and not e.get("free_unstated") else None)
    link = data_link(e.get("data")) if e["list"] != "upcoming" else None
    if link:
        p["data"] = link
    for src, dst in READER_FIELDS.items():
        v = r.get(src)
        if isinstance(v, str) and v.strip():
            p[dst] = " ".join(v.split())
    p.setdefault("type_line", None)
    p.setdefault("for_line", None)
    p["uses"] = [" ".join(u.split()) for u in (r.get("uses") or []) if isinstance(u, str) and u.strip()]
    if p.get("statusLabel") and p["statusLabel"] not in STATUS_LABELS:
        notes.append(f"reader.json {w}: status_label {p['statusLabel']!r} is not one of {', '.join(STATUS_LABELS)}")
    if e.get("swath_km"):
        p["swath"] = e["swath_km"]
    p["look"] = look_side(e)
    if e.get("offset_km") and e["list"] != "retired":
        p["offset"] = list(e["offset_km"])
    p["tasked"] = bool(e.get("tasked"))
    p["daylight_only"] = bool(e.get("daylight_only"))
    if p["daylight_only"]:
        p["daylightOnly"] = True                      # the older name, kept for existing readers
    p.update(orbit_numbers(e))
    lon = number((e.get("orbit") or {}).get("lon_deg"))
    if e.get("geostationary") and lon is not None:
        p["lonDeg"] = lon
    end = (e.get("end") or {}).get("date")
    if isinstance(end, str) and PLAIN_DATE.match(end.strip()):
        p["endDate"] = end.strip()
    if e["list"] == "retired":
        stop = e.get("stopped_date")
        if isinstance(stop, str) and PLAIN_DATE.match(stop.strip()):
            p["data_stopped"] = stop.strip()
        else:
            notes.append(f"{w}: retired without a plain stopped_date; no data_stopped shown")
    c = cases.get(w, {}).get("cases") or []
    if c:
        p["cases"] = c
        # how the case reaches the data, where it is through a product made from them
        via = {k: v for k, v in (cases.get(w, {}).get("via") or {}).items() if k in c and v}
        if via:
            p["cases_via"] = via
    return p


def build(inv: dict, reader: dict, cases_doc: dict, notes: list[str]):
    S = inv["satellites"]
    ids = [e["id"] for e in S]
    dup = {i for i in ids if ids.count(i) > 1}
    if dup:
        raise SystemExit(f"inventory: duplicate ids {sorted(dup)}")
    for e in S:
        if e.get("family") not in FAMILIES:
            raise SystemExit(f"inventory: {e.get('id')}: unknown family {e.get('family')!r}")
        if e.get("list") not in ("operating", "retired", "upcoming"):
            raise SystemExit(f"inventory: {e['id']}: unknown list {e.get('list')!r}")
        if e["list"] != "upcoming" and e.get("access") not in ACCESS_WORDS:
            notes.append(f"{e['id']}: access {e.get('access')!r} has no words; shown without an access level")
    byid = {e["id"]: e for e in S}
    for k in reader:
        if k not in byid:
            notes.append(f"reader.json: {k} is not in the inventory; ignored")
    case_map = cases_doc["satellites"]
    CASE = cases_doc["cases"]
    for k, v in case_map.items():
        if k not in byid:
            raise SystemExit(f"cases.json: {k} is not in the inventory")
        for c in v.get("cases") or []:
            if c not in CASE:
                raise SystemExit(f"cases.json: {k}: unknown case {c!r}")
        for c in (v.get("via") or {}):
            if c not in (v.get("cases") or []):
                raise SystemExit(f"cases.json: {k}: 'via' names {c!r}, which is not one of its cases")
        if v.get("cases") and byid[k]["list"] == "upcoming":
            notes.append(f"cases.json: {k} is linked to cases but its data are not public yet")

    # ── drawn objects: operating entries grouped by catalogue number ──
    groups: dict[int, list[dict]] = {}
    not_drawn = []
    for e in S:
        if e["list"] != "operating":
            continue
        regime = (e.get("orbit") or {}).get("regime")
        if regime in NOT_DRAWN_REGIMES or not isinstance(e.get("norad"), int) or has_no_elements(e):
            nd = part_of(e, reader, case_map, notes)
            nd["regime"] = regime
            nd.pop("endDate", None)
            if not isinstance(e.get("norad"), int):
                nd["noCatalogue"] = True
            elif has_no_elements(e):
                nd["norad"] = e["norad"]
                nd["noElements"] = True
            not_drawn.append(nd)
            continue
        groups.setdefault(e["norad"], []).append(e)
    upcoming_by_norad: dict[int, list[dict]] = {}
    for e in S:
        if e["list"] == "upcoming" and isinstance(e.get("norad"), int) and e["norad"] in groups:
            upcoming_by_norad.setdefault(e["norad"], []).append(e)

    sats = {}
    for norad, es in groups.items():
        parts = [part_of(e, reader, case_map, notes) for e in es]
        parts += [part_of(e, reader, case_map, notes) for e in upcoming_by_norad.get(norad, [])]
        ops = [p for p in parts if p["list"] == "operating"]
        regime = (es[0].get("orbit") or {}).get("regime")
        geo = bool(es[0].get("geostationary"))
        hosts = {e.get("host") for e in es if e.get("host")}
        host = sorted(hosts)[0] if hosts else None
        fams = []
        for p in ops:
            if p["family"] not in fams:
                fams.append(p["family"])
        # the colour on the globe: the family most of its working instruments belong to
        fam = max(fams, key=lambda f: (sum(p["family"] == f for p in ops), -list(FAMILIES).index(f)))
        striped = [p for p in ops if p.get("swath")]
        strip = max(striped, key=lambda p: p["swath"]) if striped else None
        cases, via = [], {}
        for p in ops:
            for c in p.get("cases") or []:
                if c not in cases:
                    cases.append(c)
            via.update(p.get("cases_via") or {})
        if len(parts) > 1:
            o = {"id": slug(host) if host else ops[0]["id"], "name": host or ops[0]["name"],
                 "host": host, "family": fam, "families": fams, "regime": regime}
            if geo:
                o["geostationary"] = True
            if strip:
                for k in ("swath", "offset", "look", "daylightOnly", "daylight_only", "tasked"):
                    if k in strip:
                        o[k] = strip[k]
                if len(ops) > 1:
                    o["stripOf"] = strip["id"]
            # what the drawn strip does: taken from the instrument whose strip is drawn
            o.setdefault("look", None)
            o.setdefault("daylight_only", False)
            o.setdefault("tasked", False)
            o.update(orbit_numbers(es[0]))
            if geo and number((es[0].get("orbit") or {}).get("lon_deg")) is not None:
                o["lonDeg"] = es[0]["orbit"]["lon_deg"]
            if cases:
                o["cases"] = cases
            if via:
                o["cases_via"] = via
            o["parts"] = parts
        else:
            p = parts[0]
            o = {"id": p["id"], "name": p["name"], "list": p["list"]}
            if host and host != p["name"]:
                o["host"] = host
            o.update({"family": fam, "families": fams, "regime": regime})
            if geo:
                o["geostationary"] = True
            for k, v in p.items():
                if k not in ("id", "name", "family", "list"):
                    o[k] = v
        # a working satellite's end date is planned, expected or a database's guess, and the
        # inventory's word for which is research text; without it a bare date says too much
        o.pop("endDate", None)
        for q in o.get("parts", []):
            if q["list"] != "retired":
                q.pop("endDate", None)
        sats[norad] = o

    rank = lambda o: (list(FAMILIES).index(o["family"]), REGIME_RANK.get(o.get("regime"), 3), natural(o["name"]))
    order = sorted(sats, key=lambda n: rank(sats[n]))
    not_drawn.sort(key=rank)

    retired = []
    for e in S:
        if e["list"] != "retired":
            continue
        r = part_of(e, reader, case_map, notes)
        if e.get("host"):
            r["host"] = e["host"]
        # a retired satellite keeps its case links: a case may read its archive
        for k in ("swath", "offset", "daylightOnly", "altKm", "incDeg", "periodMin"):
            r.pop(k, None)
        retired.append(r)
    retired.sort(key=lambda r: (list(FAMILIES).index(r["family"]), natural(r["name"])))
    upcoming = []
    for e in S:
        if e["list"] != "upcoming":
            continue
        u = part_of(e, reader, case_map, notes)
        if e.get("host"):
            u["host"] = e["host"]
        for k in ("swath", "offset", "daylightOnly", "cases", "access", "altKm", "incDeg", "periodMin", "endDate", "lonDeg"):
            u.pop(k, None)
        upcoming.append(u)
    upcoming.sort(key=lambda r: (list(FAMILIES).index(r["family"]), natural(r["name"])))

    raw = json.dumps(inv, sort_keys=True, ensure_ascii=False).encode()
    sha = hashlib.sha256(raw).hexdigest()[:12]
    rsha = hashlib.sha256(json.dumps(reader, sort_keys=True, ensure_ascii=False).encode()).hexdigest()[:12] if reader else None
    srcs = {u for e in S for u in (e.get("sources") or []) if isinstance(u, str)}
    as_of = inv.get("as_of")
    if not (isinstance(as_of, str) and re.match(r"^\d{4}-\d{2}-\d{2}$", as_of)):
        raise SystemExit("inventory: as_of (the date its statuses describe, YYYY-MM-DD) is missing")
    meta = {"built": inv.get("built"), "as_of": as_of, "sha256": sha, "entries": len(S), "sources": len(srcs),
            "operating": sum(e["list"] == "operating" for e in S),
            "retired": len(retired), "upcoming": len(upcoming),
            "reader": {"entries": sum(1 for k in reader if k in byid), "sha256": rsha} if reader else None}

    js = render_js(sats, order, not_drawn, retired, upcoming, CASE, meta)
    want = {
        "about": "Catalogue numbers ops/orbits fetches element sets for: every satellite "
                 "/learn/orbits/ draws. Generated by openstudy/tools/satellites/build.py from the "
                 "satellite inventory; do not edit by hand.",
        "satellites": [{"id": n, "name": sats[n]["name"]} for n in sorted(sats)],
    }
    return js, want, (sats, not_drawn, retired, upcoming, meta)


# ── the last check: no string written may read as a note ───────────────────────────────────
def leaves(v, path=""):
    if isinstance(v, dict):
        for k, x in v.items():
            yield from leaves(x, f"{path}.{k}" if path else str(k))
    elif isinstance(v, list):
        for i, x in enumerate(v):
            yield from leaves(x, f"{path}[{i}]")
    elif isinstance(v, str):
        yield path, v


# Reader lines (reader.json) are written for readers and may attribute a claim to the agency that
# makes it ("EUMETSAT says it will operate until 2027"); research text may not. So the generic
# "<Name> says/lists/gives" pattern applies to research-derived strings only. Database names
# (OSCAR, CEOS, CelesTrak, SATCAT, CMR) stay banned everywhere: they are where we looked, not who said it.
ATTRIBUTION = r"\b[A-Z][A-Za-z.+]{2,} (?:also )?(?:describes|says|lists|gives|notes|reports)\b"
READER_KEYS = ("Line", "_line", "uses")


def scan(data) -> list[str]:
    pats = gate_patterns() + [(r, "inventory research note") for r in NOTE_RES]
    hits = []
    for path, s in leaves(data):
        if path.endswith((".url", ".href", ".id")):
            continue
        last = re.sub(r"\[\d+\]$", "", path.rsplit(".", 1)[-1])
        reader = last.endswith(READER_KEYS)
        for rx, why in pats:
            if reader and rx.pattern == ATTRIBUTION:
                continue
            m = rx.search(s)
            if m:
                hits.append(f"{path}: {why}: …{s[max(0, m.start() - 40):m.end() + 40]}…")
                break                                  # one report per string is enough
    return hits


# ── output ──────────────────────────────────────────────────────────────────────────────────
def j(v) -> str:
    return json.dumps(v, ensure_ascii=False, indent=2)


def indent(s: str, n: int) -> str:
    pad = " " * n
    return "\n".join(pad + ln if ln else ln for ln in s.splitlines())


def render_js(sats, order, not_drawn, retired, upcoming, CASE, meta) -> str:
    rd = meta["reader"]
    reader_txt = (f"reader.json (sha256 {rd['sha256']}, lines for {rd['entries']} entries)" if rd
                  else "no reader.json yet, so no reader lines")
    head = f"""// GENERATED by openstudy/tools/satellites/build.py -- do not edit by hand.
//
// Regenerate with:
//   python3 openstudy/tools/satellites/build.py --inventory <inventory.json> [--reader <reader.json>]
// and check it is current with --check. Built from the checked satellite inventory (built
// {meta['built']}, sha256 {meta['sha256']}, {meta['entries']} entries citing {meta['sources']} distinct sources: the agencies' own
// pages, WMO OSCAR, the CEOS database and CelesTrak) and {reader_txt}.
// Corrections go into those files, then this is re-run. The only hand-kept inputs are
// openstudy/tools/satellites/cases.json (which of our cases read which satellite, with the
// reason for each link) and, in build.py, the family names, blurbs and colours and the words
// for each access level.
//
// WHAT A PAGE MAY SHOW. Structured fields (name, list, family, access level and its badge,
// launched, a retired satellite's data_stopped, a geostationary one's lonDeg, numbers) and
// reader.json's lines (statusLabel, statusLine, endLine, accessLine, orbitLine, type_line,
// for_line, uses, and owner and operator from its owner_line and operator_line). The
// inventory's research text never comes here; build.py scans every string below with
// ops/gates' internal-note patterns and fails on a hit.
//
// STATUS AS OF. Every status, end and access line describes the satellite on AS_OF (also
// INVENTORY.as_of); a page shows that date once instead of each line saying how fresh it is.
//
// ON EVERY ENTRY (SATELLITES, each of their `parts`, NOT_DRAWN, RETIRED, UPCOMING):
//   type_line      what it is, in a few words (string or null)
//   for_line       what its data are used for, one sentence (string or null)
//   uses           short use phrases, for search and tags (array, possibly empty)
//   access_badge   one of ACCESS's four wordings; null for UPCOMING (no data out yet) and where
//                  no source says the data are free (TRITON: its access line says what TACC says)
//   accessLine     the details only (where the conditions are, what part is free); it never
//                  repeats the badge, and is absent when the badge and the data link say it all
//   tasked         true when it records only scenes or target areas it is commanded to, not
//                  everything beneath it (PRISMA, EnMAP, Tanager-1, Φsat-2, EMIT, ECOSTRESS)
//   daylight_only  true when the instrument whose strip is drawn records only in daylight
//                  (daylightOnly, the older name, is also set when true)
//   look           "left" or "right" of the track (side-looking imaging radar), "both"
//                  (SWOT's interferometer: a strip either side), "down" (altimeters, rain and
//                  cloud radars, lidars), or null (scanners whose strip is centred on the track)
//   data_stopped   RETIRED only: the date its data stopped (not a later break-up, re-entry or
//                  decommissioning), "YYYY", "YYYY-MM" or "YYYY-MM-DD"
//   cases          which of our cases read its data (keys of CASE), on SATELLITES and RETIRED
//   cases_via      where a case reaches the data through a product made from them, how, in
//                  words ("through ESA WorldCover 2021, ..."), keyed by case
// On a SATELLITES object with `parts`, look, tasked and daylight_only describe the drawn strip
// (`stripOf`); type_line, for_line, uses and access_badge are on each part.
//
// Where each satellite IS comes from orbits.json, which ops/orbits refreshes daily for the
// catalogue numbers listed in ops/orbits-want.json (also written by build.py).
//
// SATELLITES: one object per spacecraft on the globe, keyed by catalogue number. Instruments
// sharing a spacecraft are one object with `parts` (the ISS, GEO-KOMPSAT-2B); an instrument
// whose data are not yet public rides along as a part with list "upcoming". `id` is a stable
// slug. `swath` (km) is the strip one pass records; for side-looking radar `offset` gives the
// strip's near and far edges from the point below, on the `look` side ("right", "left", or
// "both" for an interferometer with strips either side of the track). `daylightOnly`
// instruments need the sun. `stripOf` names the instrument whose strip a multi-instrument
// object draws. altKm (or its apogee and perigee), incDeg and periodMin are the inventory's
// orbit numbers. Fields the inventory lacks are absent, never guessed.
//
// Colours: six families, validated as one categorical set, all pairs, because on a globe any
// two families can sit side by side:
{chr(10).join('//   ' + ln for ln in PALETTE_RESULT)}
// Family names always appear in text beside the colour, so colour is never the only cue.
"""
    parts = [head,
             f"export const FAMILIES = {j(FAMILIES)};\n",
             "// The four access badges, by access level: the only words a page uses for a level.\n"
             f"export const ACCESS = {j(ACCESS_WORDS)};\n",
             "// The date the status, end and access lines describe.\n"
             f"export const AS_OF = {json.dumps(meta['as_of'])};\n",
             "// Case links go to each case's plain-language page: the reader who arrives here is the\n"
             "// reader that page was written for.\n"
             f"const CASE = {j(CASE)};\n"]
    body = ",\n".join(f"  {n}: {indent(j(sats[n]), 2).lstrip()}" for n in sorted(sats))
    parts.append(f"export const SATELLITES = {{\n{body},\n}};\n")
    parts.append("// Display order: by family, then low orbits before high ones, then by name.\n"
                 f"export const ORDER = {json.dumps(order)};\n")
    parts.append("// Operating, but not on the globe: at L1 (`regime` \"l1\"), with no catalogue number\n"
                 "// (`noCatalogue`), or with no published element set to place it by (`noElements`).\n"
                 f"export const NOT_DRAWN = {j(not_drawn)};\n")
    parts.append("// No longer sending data, with a public archive: retired, lost, or a backup in storage\n"
                 "// (statusLabel \"standby\"). `data_stopped` is when its data stopped; `endDate` is the\n"
                 "// inventory's end date, which can be a later break-up or decommissioning.\n"
                 f"export const RETIRED = {j(retired)};\n")
    parts.append("// Launched, with data not yet public.\n"
                 f"export const UPCOMING = {j(upcoming)};\n")
    parts.append(f"export const INVENTORY = {j(meta)};\n")
    parts.append("""export function casesFor(id) {
  return (SATELLITES[id]?.cases ?? []).map((k) => CASE[k]).filter(Boolean);
}
export { CASE };
""")
    return "\n".join(parts)


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--inventory", required=True, help="path to inventory.json")
    ap.add_argument("--reader", help="path to reader.json (default: beside the inventory, if present)")
    ap.add_argument("--check", action="store_true", help="exit 1 if an output is out of date; write nothing")
    ap.add_argument("--notes", action="store_true", help="list what was left out or assumed")
    a = ap.parse_args(argv)
    inv_path = Path(a.inventory)
    inv = json.loads(inv_path.read_text())
    rpath = Path(a.reader) if a.reader else inv_path.with_name("reader.json")
    reader = {}
    if rpath.exists():
        reader = json.loads(rpath.read_text())
        if isinstance(reader, dict) and isinstance(reader.get("entries"), dict):
            reader = reader["entries"]
        reader = {k: v for k, v in reader.items() if isinstance(v, dict)}
    elif a.reader:
        raise SystemExit(f"no reader file at {rpath}")
    cases_doc = json.loads(CASES_FILE.read_text())
    notes: list[str] = []
    js, want, data = build(inv, reader, cases_doc, notes)
    hits = scan({"FAMILIES": FAMILIES, "SATELLITES": data[0], "NOT_DRAWN": data[1], "RETIRED": data[2],
                 "UPCOMING": data[3], "CASE": cases_doc["cases"]})
    if hits:
        print(f"  {len(hits)} string(s) read as notes, so nothing was written:", file=sys.stderr)
        for h in hits:
            print(f"    {h}", file=sys.stderr)
        return 1
    want_txt = json.dumps(want, ensure_ascii=False, indent=1) + "\n"
    outs = [(OUT_JS, js), (OUT_WANT, want_txt)]
    stale = [p for p, txt in outs if not p.exists() or p.read_text() != txt]
    if a.check:
        for p in stale:
            print(f"  out of date: {p.relative_to(ROOT)}")
        if not stale:
            print("  both outputs are current")
        return 1 if stale else 0
    for p, txt in outs:
        if p in stale:
            p.write_text(txt)
            print(f"  wrote {p.relative_to(ROOT)}")
        else:
            print(f"  unchanged {p.relative_to(ROOT)}")
    meta = data[4]
    print(f"  {len(want['satellites'])} objects drawn; reader lines for "
          f"{meta['reader']['entries'] if meta['reader'] else 0} entries; "
          f"note scan clean; {len(notes)} note(s)" + ("" if a.notes else " (--notes lists them)"))
    if a.notes:
        for n in notes:
            print(f"    {n}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
