"""The 2026-10-10 revision of the satellite inventory and its reader lines.

Applies the open findings of NEXT_REVISION.md that are about content and data:
  1. FACTS: corrections re-checked against a primary source on 2026-10-10. Each names its
     source and quotes it; the quote is stored on the entry (verification.revision_2026_10_10)
     so check_reader.py can trace every new date and number to it.
  2. STRUCTURE: the fields build.py now exports (look, tasked, daylight_only, stopped_date,
     data.link, orbit.no_elements) and the inventory's `as_of`.
  3. WORDING: plain-language rewrites (revise_2026_10_10_lines.py), which add no facts.
  4. BOOKKEEPING: counts, by_family, by_access and the excluded list.
It sets values rather than appending, so a second run changes nothing. It ran once, on the
inventory and reader lines of 2026-10-02, with --log, which wrote the change log
(revision_2026-10-10.md); without --log the log is left alone. Run from this folder:

    python3 revise_2026_10_10.py [--from DIR] [--log] && python3 check_reader.py
    python3 ../build.py --inventory inventory.json        (from openstudy/tools/satellites/)

--from DIR reads inventory.json and reader.json from DIR instead of this folder.
"""
import copy
import json
import re
import sys
from collections import Counter, OrderedDict
from pathlib import Path

import revise_2026_10_10_lines as W
from revise_2026_10_10_facts import (FACTS, LOOK, TASKED, DAYLIGHT, LINKS, STOPPED, EXCLUDED, EXCLUDED_REASON, AS_OF,
                                      NEW_ENTRIES)

HERE = Path(__file__).resolve().parent
INV, RD, LOG = HERE / "inventory.json", HERE / "reader.json", HERE / "revision_2026-10-10.md"
DATE = "2026-10-10"
args = sys.argv[1:]
SRC = Path(args[args.index("--from") + 1]) if "--from" in args else HERE
WRITE_LOG = "--log" in args

inv = json.loads((SRC / INV.name).read_text(), object_pairs_hook=OrderedDict)
rd = json.loads((SRC / RD.name).read_text(), object_pairs_hook=OrderedDict)
R = rd["entries"]
log: list[tuple] = []        # (entry, field, old, new, source)


def get_path(e, path):
    cur = e
    for p in path.split("."):
        if not isinstance(cur, dict):
            return None
        cur = cur.get(p)
    return cur


def set_path(e, path, value):
    parts = path.split(".")
    cur = e
    for p in parts[:-1]:
        if not isinstance(cur.get(p), dict):
            cur[p] = OrderedDict()
        cur = cur[p]
    cur[parts[-1]] = value


def short(v, n=160):
    s = v if isinstance(v, str) else json.dumps(v, ensure_ascii=False)
    s = " ".join(str(s).split())
    return s if len(s) <= n else s[: n - 1] + "…"


def note_change(eid, field, old, new, source):
    if old != new:
        log.append((eid, field, old, new, source))


# ── 0. new entries (inventory and reader) ────────────────────────────────────────────────────
for ent, lines in NEW_ENTRIES:
    if any(e["id"] == ent["id"] for e in inv["satellites"]):
        continue
    inv["satellites"].append(ent)
    R[ent["id"]] = lines
    log.append((ent["id"], "(new entry)", None, f"{ent['name']}, list {ent['list']}, access {ent['access']}",
                "; ".join(ent.get("sources") or [])))

by_id = {e["id"]: e for e in inv["satellites"]}
note_change("(inventory)", "as_of", inv.get("as_of"), AS_OF,
            "the date the status, end and access lines describe; facts re-checked on 2026-10-10 were also true then")
inv["as_of"] = AS_OF

# ── 1. facts ─────────────────────────────────────────────────────────────────────────────────
for f in FACTS:
    eid = f["id"]
    e, r = by_id[eid], R[eid]
    for path, value in (f.get("set") or {}).items():
        old = get_path(e, path)
        set_path(e, path, value)
        note_change(eid, path, old, value, f["source"])
    rec = e.setdefault("verification", OrderedDict()).setdefault("revision_2026_10_10", [])
    rec[:] = [x for x in rec if x.get("source") != f["source"]]
    rec.append(OrderedDict(date=DATE, source=f["source"], quote=f["quote"], set=f.get("set") or {},
                           lines=sorted((f.get("lines") or {}).keys())))
    frm = r.setdefault("from", OrderedDict())
    for k, text in (f.get("lines") or {}).items():
        note_change(eid, f"reader.{k}", r.get(k), text, f["source"])
        r[k] = text
        if k != "status_label":
            extra = (f.get("from_extra") or {}).get(k, [])
            frm[k] = sorted(set((frm.get(k) or []) + ["verification.revision_2026_10_10", *extra]))

# ── 2. structure ─────────────────────────────────────────────────────────────────────────────
for eid, (look, source) in LOOK.items():
    e = by_id[eid]
    note_change(eid, "look", e.get("look"), look, source)
    e["look"] = look
    if look is not None:
        e.setdefault("look_source", source)
        e["look_source"] = source
for e in inv["satellites"]:
    e.setdefault("look", None)

for eid, (val, source) in TASKED.items():
    e = by_id[eid]
    note_change(eid, "tasked", e.get("tasked"), val, source)
    e["tasked"] = val
    e["tasked_source"] = source
for e in inv["satellites"]:
    e.setdefault("tasked", False)

for eid, (val, source) in DAYLIGHT.items():
    e = by_id[eid]
    note_change(eid, "daylight_only", e.get("daylight_only"), val, source)
    e["daylight_only"] = val

for eid, (link, source) in LINKS.items():
    e = by_id[eid]
    data = e.get("data")
    if not isinstance(data, dict):
        data = e["data"] = OrderedDict()
    note_change(eid, "data.link", data.get("link"), link, source)
    data["link"] = link

PLAIN = re.compile(r"^(\d{4}(?:-\d{2}(?:-\d{2})?)?)\b")
for e in inv["satellites"]:
    if e["list"] != "retired":
        e.pop("stopped_date", None)
        continue
    if e["id"] in STOPPED:
        val, source = STOPPED[e["id"]]
    else:
        m = PLAIN.match(str(e.get("stopped") or ""))
        val, source = (m.group(1) if m else None), "the entry's own `stopped` field"
    note_change(e["id"], "stopped_date", e.get("stopped_date"), val, source)
    e["stopped_date"] = val

# ── 3. wording ───────────────────────────────────────────────────────────────────────────────
WORDING = "wording only: the same facts, from the fields the line's `from` names"
touched = {(x[0], x[1]) for x in log}
for field, table in (("status_line", W.STATUS), ("end_line", W.END), ("for_line", W.FOR), ("orbit_line", W.ORBIT)):
    for eid, text in table.items():
        if (eid, f"reader.{field}") in touched:          # a fact correction already set this line
            continue
        r = R[eid]
        note_change(eid, f"reader.{field}", r.get(field), text, WORDING)
        r[field] = text
for eid, fields in W.FROM.items():
    frm = R[eid].setdefault("from", OrderedDict())
    for k, extra in fields.items():
        frm[k] = sorted(set((frm.get(k) or []) + extra))
for eid, r in R.items():
    if (eid, "reader.access_line") in touched:
        continue
    old = r.get("access_line")
    if old in W.ACCESS_BY_TEXT:
        new = W.ACCESS_BY_TEXT[old]
        note_change(eid, "reader.access_line", old, new,
                    "wording only: the badge now says the access level, so the line keeps the details")
        r["access_line"] = new

# ── 4. bookkeeping ───────────────────────────────────────────────────────────────────────────
S = inv["satellites"]
old_counts = copy.deepcopy((inv.get("counts"), inv.get("by_family"), inv.get("by_access")))
inv["counts"] = OrderedDict((k, sum(e["list"] == k for e in S)) for k in ("operating", "retired", "upcoming"))
inv["by_family"] = OrderedDict((k, dict(Counter(e["family"] for e in S if e["list"] == k)))
                               for k in ("operating", "retired", "upcoming"))
inv["by_access"] = OrderedDict((k, dict(Counter(e["access"] for e in S if e["list"] == k)))
                               for k in ("operating", "retired", "upcoming"))
note_change("(inventory)", "counts, by_family, by_access", old_counts,
            (inv["counts"], inv["by_family"], inv["by_access"]), "recounted from the entries")

kept = []
for x in inv["excluded"]:
    why = next((w for name, norad, w in EXCLUDED if x.get("name") == name and x.get("norad") == norad), None)
    if why:
        log.append(("(excluded)", x["name"], short(x.get("reason")), "removed", why))
        continue
    key = (x.get("name"), x.get("norad") if not isinstance(x.get("norad"), list) else tuple(x["norad"]))
    if key in EXCLUDED_REASON:
        new_reason = x["reason"] if x["reason"].endswith(EXCLUDED_REASON[key]) else x["reason"] + " " + EXCLUDED_REASON[key]
        note_change("(excluded)", f"{x['name']}: reason", x["reason"], new_reason, "the inclusion rule (README.md)")
        x["reason"] = new_reason
    kept.append(x)
inv["excluded"] = kept

inv["revised"] = DATE
rd["written_utc"] = f"{DATE}T00:00:00Z"
INV.write_text(json.dumps(inv, indent=1, ensure_ascii=False))
RD.write_text(json.dumps(rd, indent=1, ensure_ascii=False))

# ── the change log ───────────────────────────────────────────────────────────────────────────
def cell(v):
    if v is None or v == "":
        return "(none)"
    return short(v, 220).replace("|", "\\|")


rows = [f"| {eid} | {field} | {cell(old)} | {cell(new)} | {cell(src)} |" for eid, field, old, new, src in log]
if WRITE_LOG:
  LOG.write_text(f"""# Satellite inventory: changes of {DATE}

Every change made by `revise_2026_10_10.py` to `inventory.json` and `reader.json`: the entry, the
field, the old and new value, and the source. Fact corrections quote their source on the entry
itself (`verification.revision_2026_10_10`). "Wording only" changes add no fact. An empty new
value removes a line that only repeated another one.

## The inclusion rule applied (README.md, "Which satellites are listed")

- Added: ALOS-2 (JAXA keeps adding its 25 m ScanSAR Level 2.2 backscatter to a free archive, monthly, under stated
  terms; its finer products are sold, so "Only some data free") and RCM-1, RCM-2 and RCM-3 (Canada's public users get
  products at 16 m or coarser over land and 100 m over the oceans free with an EODMS account, under the RCM Public User
  Licence; "Only some data free").
- Left out, each needing the owner's decision because the rule's line falls inside them: ICEYE and Capella (growing
  curated sample sets, CC BY 4.0), Umbra (a growing set of sites it chooses, CC BY 4.0, few additions since August
  2026), Vantor, formerly Maxar (an ongoing programme, but each release is for a single disaster; CC BY-NC 4.0).
- Left out, clear under the rule: Satellogic EarthView (one-off, 2022), ALOS-4 (single-event releases only),
  TerraSAR-X and TanDEM-X (the 90 m elevation model is a one-off product, for science only).
- Kept, with no badge: TRITON (TACC's terms neither say the data are free nor mention a fee). The owner may prefer to
  drop it under the rule.

## Not changed, for lack of a primary source

- TRITON's planned crossing time: only WMO OSCAR's 10:00 exists, so the line gives the current time alone.
- SDGSAT-1's drift: no source; the claim is removed and only the current crossing time is given.
- CBERS-4A "extended mission": INPE never uses the term; the label stays "operating", with its 5-year design life.
- FY-4A's role: NSMC's status page still lists its instruments as operational at 123.5° E, while its public data stop
  on 19 January 2025; it is filed as a backup that no longer sends data, which the owner may want to revisit.

{len(log)} changes.

| entry | field | old | new | source |
|---|---|---|---|---|
""" + "\n".join(rows) + "\n")
print(f"{len(log)} changes; {len(FACTS)} fact corrections" + (f"; log written to {LOG.name}" if WRITE_LOG else ""))
