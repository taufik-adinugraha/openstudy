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
  - DATA LINK: the first link in the inventory's portal text that is not an API endpoint,
    named by its host.
  - LOOK SIDE: offset_km is measured to one side of the track. A structured `look` field wins
    if the inventory has one; otherwise the entry's own words decide ("looks LEFT", "either
    side", "right of the track"), and failing those the right, the side offset_km is measured
    to. The side drives the drawing only. --notes lists every satellite whose side was not
    stated.
  - ENDED (retired): the inventory's end date, when it is a plain date.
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
ACCESS_WORDS = {"open": "Free, no account", "registration": "Free account",
                "conditions": "Free with conditions", "partial": "Partly free"}
STATUS_LABELS = ("operating", "extended mission", "standby", "commissioning", "partly working", "retired")
READER_FIELDS = {"status_label": "statusLabel", "status_line": "statusLine", "end_line": "endLine",
                 "access_line": "accessLine", "orbit_line": "orbitLine",
                 "owner_line": "owner", "operator_line": "operator"}
PLAIN_DATE = re.compile(r"^\d{4}(?:-\d{2}(?:-\d{2})?)?$")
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
URL_RE = re.compile(r"https?://[^\s;,()'\"]+")
API_RE = re.compile(r"/stac\b|/api/|//api\.")


def data_link(text) -> dict | None:
    """The first human-facing link in the portal text, named by its host."""
    if not isinstance(text, str):
        return None
    for m in URL_RE.finditer(text):
        url = m.group(0).rstrip(".")
        if API_RE.search(url):
            continue
        return {"url": url, "label": re.sub(r"^www\.", "", url.split("/")[2])}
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


def look_side(e: dict, notes: list[str]) -> str | None:
    if not e.get("offset_km"):
        return None
    if e.get("look") in ("left", "right", "both"):
        return e["look"]
    blob = " ".join(str(x) for x in (
        e.get("instrument"), (e.get("confidence") or {}).get("note"),
        (e.get("orbit") or {}).get("note"), json.dumps(e.get("sensors") or [])))
    if re.search(r"(?i)\b(?:both sides|either side)\b", blob):
        return "both"
    if re.search(r"(?i)\blooks? (?:to the )?left\b|\bleft[- ]looking\b|\bleft of (?:its|the) track\b", blob):
        return "left"
    if re.search(r"(?i)\blooks? (?:to the )?right\b|\bright[- ]looking\b|\bright of (?:its|the) track\b", blob):
        return "right"
    notes.append(f"{e['id']}: look side not stated; drawn to the right, the side offset_km is measured to")
    return "right"


# ── one entry, as a page sees it ────────────────────────────────────────────────────────────
def part_of(e: dict, reader: dict, cases: dict, notes: list[str]) -> dict:
    w = e["id"]
    p: dict = {"id": w, "name": e["name"], "list": e["list"], "family": e["family"]}
    if isinstance(e.get("launched"), str) and re.match(r"^\d{4}-\d{2}-\d{2}$", e["launched"]):
        p["launched"] = e["launched"]
    if e.get("access") in ACCESS_WORDS:
        p["access"] = e["access"]
    link = data_link((e.get("data") or {}).get("portal")) if e["list"] != "upcoming" else None
    if link:
        p["data"] = link
    for src, dst in READER_FIELDS.items():
        v = (reader.get(w) or {}).get(src)
        if isinstance(v, str) and v.strip():
            p[dst] = " ".join(v.split())
    if p.get("statusLabel") and p["statusLabel"] not in STATUS_LABELS:
        notes.append(f"reader.json {w}: status_label {p['statusLabel']!r} is not one of {', '.join(STATUS_LABELS)}")
    if e.get("swath_km"):
        p["swath"] = e["swath_km"]
    if e.get("offset_km") and e["list"] != "retired":
        p["offset"] = list(e["offset_km"])
        p["look"] = look_side(e, notes)
    if e.get("daylight_only"):
        p["daylightOnly"] = True
    p.update(orbit_numbers(e))
    lon = number((e.get("orbit") or {}).get("lon_deg"))
    if e.get("geostationary") and lon is not None:
        p["lonDeg"] = lon
    end = (e.get("end") or {}).get("date")
    if isinstance(end, str) and PLAIN_DATE.match(end.strip()):
        p["endDate"] = end.strip()
    c = cases.get(w, {}).get("cases") or []
    if c:
        p["cases"] = c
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
        if v.get("cases") and byid[k]["list"] != "operating":
            notes.append(f"cases.json: {k} is linked to cases but is {byid[k]['list']}, so it is not drawn")

    # ── drawn objects: operating entries grouped by catalogue number ──
    groups: dict[int, list[dict]] = {}
    not_drawn = []
    for e in S:
        if e["list"] != "operating":
            continue
        regime = (e.get("orbit") or {}).get("regime")
        if regime in NOT_DRAWN_REGIMES or not isinstance(e.get("norad"), int):
            nd = part_of(e, reader, case_map, notes)
            nd["regime"] = regime
            nd.pop("endDate", None)
            if not isinstance(e.get("norad"), int):
                nd["noCatalogue"] = True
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
        cases = []
        for p in ops:
            for c in p.get("cases") or []:
                if c not in cases:
                    cases.append(c)
        if len(parts) > 1:
            o = {"id": slug(host) if host else ops[0]["id"], "name": host or ops[0]["name"],
                 "host": host, "family": fam, "families": fams, "regime": regime}
            if geo:
                o["geostationary"] = True
            if strip:
                for k in ("swath", "offset", "look", "daylightOnly"):
                    if k in strip:
                        o[k] = strip[k]
                if len(ops) > 1:
                    o["stripOf"] = strip["id"]
            o.update(orbit_numbers(es[0]))
            if geo and number((es[0].get("orbit") or {}).get("lon_deg")) is not None:
                o["lonDeg"] = es[0]["orbit"]["lon_deg"]
            if cases:
                o["cases"] = cases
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
        for k in ("swath", "offset", "look", "daylightOnly", "cases", "altKm", "incDeg", "periodMin"):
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
        for k in ("swath", "offset", "look", "daylightOnly", "cases", "access", "altKm", "incDeg", "periodMin", "endDate", "lonDeg"):
            u.pop(k, None)
        upcoming.append(u)
    upcoming.sort(key=lambda r: (list(FAMILIES).index(r["family"]), natural(r["name"])))

    raw = json.dumps(inv, sort_keys=True, ensure_ascii=False).encode()
    sha = hashlib.sha256(raw).hexdigest()[:12]
    rsha = hashlib.sha256(json.dumps(reader, sort_keys=True, ensure_ascii=False).encode()).hexdigest()[:12] if reader else None
    srcs = {u for e in S for u in (e.get("sources") or []) if isinstance(u, str)}
    meta = {"built": inv.get("built"), "sha256": sha, "entries": len(S), "sources": len(srcs),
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
READER_KEYS = ("Line", "uses")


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
// WHAT A PAGE MAY SHOW. Structured fields (name, list, family, access level, launched, a
// retired satellite's endDate, a geostationary one's lonDeg, numbers) and reader.json's lines
// (statusLabel, statusLine, endLine, accessLine, orbitLine, and owner and operator from its
// owner_line and operator_line). The inventory's research text never comes here; build.py
// scans every string below with ops/gates' internal-note patterns and fails on a hit.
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
             "// Data access in plain words, for an entry without its own accessLine.\n"
             f"export const ACCESS = {j(ACCESS_WORDS)};\n",
             "// Case links go to each case's plain-language page: the reader who arrives here is the\n"
             "// reader that page was written for.\n"
             f"const CASE = {j(CASE)};\n"]
    body = ",\n".join(f"  {n}: {indent(j(sats[n]), 2).lstrip()}" for n in sorted(sats))
    parts.append(f"export const SATELLITES = {{\n{body},\n}};\n")
    parts.append("// Display order: by family, then low orbits before high ones, then by name.\n"
                 f"export const ORDER = {json.dumps(order)};\n")
    parts.append("// Operating, but not on the globe: at L1 (`regime` \"l1\"), or with no catalogue number.\n"
                 f"export const NOT_DRAWN = {j(not_drawn)};\n")
    parts.append("// Stopped, with a public archive. `endDate` is when, where the inventory gives a plain date.\n"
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
