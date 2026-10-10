"""The second revision of 2026-10-10: the inventory contradictions found by the instrument research.

Applies revise_2026_10_10b_facts.py, whose every item was re-read at its agency source on 2026-10-10:
  1. NEW ENTRIES: satellites that meet the inclusion rule (README.md) and were missing, with their
     reader lines; the excluded-list entries they replace are removed.
  2. FACTS: status and list placement, the dates data stopped (which event each is), freshness
     lines re-read for the new as_of, and the numbers the pages show. Each item's quote and
     finding are stored on the entry (verification.revision_2026_10_10b), so check_reader.py can
     trace every new date and number.
  3. AS_OF and BOOKKEEPING: the inventory's as_of, counts, by_family and by_access.
It sets values rather than appending, so a second run changes nothing. It ran once, on the inventory
and reader lines left by revise_2026_10_10.py and revise_2026_10_10_owner.py, with --log, which wrote
revision_2026-10-10b.md; without --log the log is left alone. Run from this folder:

    python3 revise_2026_10_10b.py [--from DIR] [--log] && python3 check_reader.py
    python3 ../build.py --inventory inventory.json        (from openstudy/tools/satellites/)

--from DIR reads inventory.json and reader.json from DIR instead of this folder.
"""
import copy
import json
import re
import sys
from collections import Counter, OrderedDict
from pathlib import Path

from revise_2026_10_10b_facts import AS_OF, FACTS, NEW_ENTRIES, UNEXCLUDE

HERE = Path(__file__).resolve().parent
INV, RD, LOG = HERE / "inventory.json", HERE / "reader.json", HERE / "revision_2026-10-10b.md"
DATE = "2026-10-10"
KEY = "revision_2026_10_10b"
FROM_KEY = f"verification.{KEY}"
args = sys.argv[1:]
SRC = Path(args[args.index("--from") + 1]) if "--from" in args else HERE
WRITE_LOG = "--log" in args

inv = json.loads((SRC / INV.name).read_text(), object_pairs_hook=OrderedDict)
rd = json.loads((SRC / RD.name).read_text(), object_pairs_hook=OrderedDict)
R = rd["entries"]
log: list[tuple] = []        # (entry, field, old, new, source, quote)
findings: list[tuple] = []   # (entry, finding)
kept_rows: list[tuple] = []  # checked against the source and left as they were (same columns as log)
SENSOR = re.compile(r"^(\w+)\[(.+?)\]\.(\w+)$")


def _sensor(e, path, create=False):
    """'sensors[NAME].field' -> (the sensor dict whose name starts with NAME, field)."""
    m = SENSOR.match(path)
    lst, name, field = m.groups()
    hits = [s for s in (e.get(lst) or []) if str(s.get("name", "")).startswith(name)]
    if len(hits) != 1:
        raise SystemExit(f"{e['id']}: {path}: {len(hits)} sensors match {name!r}")
    return hits[0], field


def get_path(e, path):
    if SENSOR.match(path):
        s, field = _sensor(e, path)
        return s.get(field)
    cur = e
    for p in path.split("."):
        if not isinstance(cur, dict):
            return None
        cur = cur.get(p)
    return cur


def set_path(e, path, value):
    if SENSOR.match(path):
        s, field = _sensor(e, path)
        s[field] = value
        return
    parts = path.split(".")
    cur = e
    for p in parts[:-1]:
        if not isinstance(cur.get(p), dict):
            cur[p] = OrderedDict()
        cur = cur[p]
    cur[parts[-1]] = copy.deepcopy(value)


def short(v, n=160):
    s = v if isinstance(v, str) else json.dumps(v, ensure_ascii=False)
    s = " ".join(str(s).split())
    return s if len(s) <= n else s[: n - 1] + "…"


def note_change(eid, field, old, new, source, quote=""):
    if old != new:
        log.append((eid, field, old, new, source, quote))


def record(e, source, quote, set_, lines, finding):
    rec = e.setdefault("verification", OrderedDict()).setdefault(KEY, [])
    rec[:] = [x for x in rec if x.get("source") != source]
    rec.append(OrderedDict(date=DATE, source=source, quote=quote, set=set_ or {}, lines=sorted((lines or {}).keys()),
                           finding=finding))


# ── 1. new entries ───────────────────────────────────────────────────────────────────────────
for ent, lines, source, quote, finding in NEW_ENTRIES:
    findings.append((ent["id"], finding))
    if any(e["id"] == ent["id"] for e in inv["satellites"]):
        continue
    e = copy.deepcopy(ent)
    e["verification"] = OrderedDict()
    record(e, source, quote, {}, {k: v for k, v in lines.items() if k != "from"}, finding)
    inv["satellites"].append(e)
    R[e["id"]] = copy.deepcopy(lines)
    log.append((e["id"], "(new entry)", None, f"{e['name']}, list {e['list']}, access {e['access']}, data stopped "
                f"{e.get('stopped_date')}", source, quote))

kept = []
for x in inv["excluded"]:
    if any(x.get("name") == n and x.get("norad") == k for n, k in UNEXCLUDE):
        log.append(("(excluded)", x["name"], short(x.get("reason")), "removed: now in the inventory",
                    "the inclusion rule (README.md): no longer sending data, with a public archive", ""))
        continue
    kept.append(x)
inv["excluded"] = kept

by_id = {e["id"]: e for e in inv["satellites"]}

# ── 2. facts ─────────────────────────────────────────────────────────────────────────────────
for f in FACTS:
    eid = f["id"]
    e, r = by_id[eid], R[eid]
    findings.append((eid, f["finding"]))
    for path, value in (f.get("set") or {}).items():
        old = get_path(e, path)
        set_path(e, path, value)
        note_change(eid, path, old, value, f["source"], f["quote"])
    for url in f.get("add_sources") or []:
        if url not in (e.get("sources") or []):
            e.setdefault("sources", []).append(url)
            note_change(eid, "sources (added)", None, url, f["source"])
    record(e, f["source"], f["quote"], f.get("set"), f.get("lines"), f["finding"])
    frm = r.setdefault("from", OrderedDict())
    for k, text in (f.get("lines") or {}).items():
        note_change(eid, f"reader.{k}", r.get(k), text, f["source"], f["quote"])
        r[k] = text
        if k != "status_label" and text:
            extra = (f.get("from_extra") or {}).get(k, [])
            frm[k] = sorted(set((frm.get(k) or []) + [FROM_KEY, *extra]))
    if e["list"] != "retired":
        e.pop("stopped_date", None)
    # checked and kept: the log says so, with the source, so every item has a row
    if e["list"] == "retired" and e.get("stopped_date"):
        kept_rows.append((eid, "stopped_date (kept)", e["stopped_date"], e["stopped_date"], f["source"], f["quote"]))
    elif not f.get("set") and not f.get("lines"):
        kept_rows.append((eid, "list (kept)", e["list"], e["list"], f["source"], f["quote"]))

# ── 3. as_of and bookkeeping ─────────────────────────────────────────────────────────────────
note_change("(inventory)", "as_of", inv.get("as_of"), AS_OF,
            "the date the status, end and access lines describe: the facts of this revision were read on 2026-10-10")
inv["as_of"] = AS_OF

S = inv["satellites"]
old_counts = copy.deepcopy((inv.get("counts"), inv.get("by_family"), inv.get("by_access")))
inv["counts"] = OrderedDict((k, sum(e["list"] == k for e in S)) for k in ("operating", "retired", "upcoming"))
inv["by_family"] = OrderedDict((k, dict(Counter(e["family"] for e in S if e["list"] == k)))
                               for k in ("operating", "retired", "upcoming"))
inv["by_access"] = OrderedDict((k, dict(Counter(e["access"] for e in S if e["list"] == k)))
                               for k in ("operating", "retired", "upcoming"))
note_change("(inventory)", "counts, by_family, by_access", old_counts,
            (inv["counts"], inv["by_family"], inv["by_access"]), "recounted from the entries")

inv["revised"] = DATE
rd["written_utc"] = f"{DATE}T00:00:00Z"
INV.write_text(json.dumps(inv, indent=1, ensure_ascii=False) + "\n")
RD.write_text(json.dumps(rd, indent=1, ensure_ascii=False) + "\n")


# ── the change log ───────────────────────────────────────────────────────────────────────────
def cell(v, n=220):
    if v is None or v == "":
        return "(none)"
    return short(v, n).replace("|", "\\|")


rows = [f"| {eid} | {field} | {cell(old)} | {cell(new)} | {cell(src, 180)} | {cell(q, 400)} |"
        for eid, field, old, new, src, q in log + kept_rows]
decided = [f"- **{eid}**: {text}" for eid, text in findings]
if WRITE_LOG:
    LOG.write_text(f"""# Satellite inventory: changes of {DATE}, second revision

The inventory contradictions found by the instrument research (`../atlas/instruments.json`,
`inventory_contradictions` and `research_notes`), each re-read at its agency source on {DATE} and applied
by `revise_2026_10_10b.py` (facts in `revise_2026_10_10b_facts.py`). Every change below gives the entry, the
field, the old and new value, the source and its quote; the full quote and the decision are stored on the
entry itself (`verification.{KEY}`). `as_of` is now {AS_OF}.

## Lists

- Into the operating list: **IASI-NG** (on Metop-SGA1). Its Level 1c data have been free to all users since 7
  October 2026, in a Data Store collection EUMETSAT keeps adding to. It shares Metop-SGA1's catalogue number,
  so it is drawn as a part of Metop-SGA1; no satellite became drawn or undrawn.
- Added to the list of satellites that no longer send data (listed, not drawn): **Elektro-L No.3** (images
  stopped 10 September 2026; NTs OMZ keeps its images and an image archive free; JPEG images only) and
  **COSMIC-2 / FORMOSAT-7 FM3** (no profiles since 27 May 2025; UCAR keeps its 2019-2025 profiles open). Both
  leave the excluded list.
- Launched, with data not public, so they stay in "Launched, with data not yet public": MTG-I2, FY-4C,
  Sentinel-3C, FLEX, CLARREO Pathfinder, MicroCarb (in operation, label "operating"), 3MI (its release planned
  for 7 October 2026 has not appeared).
- Not sending data, so they stay in that list: GOES-16 (NOAA's backup in on-orbit storage, label "standby"),
  GOES-17 (in on-orbit storage but no longer the backup: label dropped), Himawari-8 (JMA "Standby").
- DMSP F16, F17 and F18 stay operating: no public SSMIS file is newer than 30 September 2026, the end of the
  military's pledge to share these data, but no agency has announced an end; their lines now say so.

## Numbers the pages show

FY-3F and FY-3H strip 2,800 km (MERSI-III), not 2,900; EMIT 75 km, not 72; HY-2B and HY-2C 1,350 km (the
width both scatterometer beams cover; the outer beam spans 1,700 km), not 1,300; Swarm C's line dates its
magnetometer's stop (5 November 2014). The other numeric contradictions (band edges, footprints, channel
counts, sensor-level swaths such as AMSU-A, HIRAS or WindRAD) touch only `sensors`, which no page shows; they
are left to the instrument table.

## Not verified

- COSMIC-2 FM3's safe mode: only WMO OSCAR states it; no TASA, NOAA or UCAR statement was found. UCAR's archive
  confirms the data stop (no FM3 profile after 02:11 UTC on 27 May 2025).
- Whether the DMSP SSMIS data have ended for good: no agency notice; NOAA OSPO's message index refuses
  automated reads (HTTP 403).
- Where Elektro-L No.3 is going: Roscosmos said only that it may be moved to 14.5° W; its westward drift is
  computed from CelesTrak's elements.
- FY-4A: whether data from the hours before its 06:00 UTC stop on 20 January 2025 are public anywhere; NSMC's
  catalogue ends on 19 January.
- 3MI: whether its release of 7 October 2026 went to selected users only (the release table, unlike the other
  rows, does not say "all users" for it); nothing is public.
- Ørsted: CNES dates the end of the field measurements to 22 June 2013, but DTU Space's files hold full days of
  data to 25 June 2013; the archive is kept as the data stop.

## For the owner to decide

- DMSP F16, F17 and F18: move them to the list of satellites that no longer send data (data stopped 30 September
  2026) if no newer public file appears in the next weeks.
- GOES-17 now has no label (data stopped, no end announced); "standby" would also fit OSPO's "On-Orbit Storage",
  but GOES-16, not GOES-17, is the backup.
- HY-2B and HY-2C: 1,350 km (both beams) is drawn; 1,700 km (outer beam) is the other choice.
- Elektro-L: NTs OMZ shows no licence or terms, which the inclusion rule asks for; No.2, No.4 and now No.3 are
  listed with "Only some data free" on the same footing. Elektro-L No.1 has folders for 2014 to 2016 in the same
  image archive (ELECTRO_L_1) but is excluded as retired; if they hold its images, the rule lists it as it now
  lists No.3.
  Elektro-L No.5 (launched 12 February 2026, in service at 76° E since August 2026) stays excluded: the site
  has no page for it.
- The instrument table (`../atlas/instruments.json`) has no records for the two new entries.

## Decisions, entry by entry

{chr(10).join(decided)}

{len(log)} changes, then {len(kept_rows)} values checked against their source and kept ("(kept)": the old
and new value are the same).

| entry | field | old | new | source | quote |
|---|---|---|---|---|---|
""" + "\n".join(rows) + "\n")
print(f"{len(log)} changes; {len(FACTS)} facts; {len(NEW_ENTRIES)} new entries"
      + (f"; log written to {LOG.name}" if WRITE_LOG else ""))
