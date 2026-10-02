"""Merge the five domain inventories into one normalised list (inventory.json).

Rules:
- one entry per satellite (catalogue number), except where one spacecraft carries instruments
  run by different agencies with different data routes (the ISS, GEO-KOMPSAT-2B, MTG-S1, Metop-SGA1):
  those stay one entry per instrument, with `host`.
- duplicates across domains merge into the richer entry; sources and applications are unioned.
- orchestrator decisions from the researchers' notes are applied at the end, each recorded in
  `decisions` on the entry, so nothing changes silently.
"""
import json, re, collections

FILES = ["geo.json", "polar_weather.json", "land.json", "atmosphere.json", "radar_water.json"]
LISTS = {"satellites": "operating", "retired_with_public_archive": "retired", "not_yet_public": "upcoming"}
FAMILIES = ("light", "radar", "microwave", "air", "laser", "gravity")
SHARED_HOSTS = {25544: "International Space Station", 45246: "GEO-KOMPSAT-2B", 64723: "MTG-S1",
                65159: "Metop-SGA1"}

def slug(s):
    s = s.lower().replace("µ", "u").replace("ø", "o").replace("φ", "phi")
    s = re.sub(r"\(.*?\)", "", s)
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-")

def norm_conf(c):
    if isinstance(c, dict):
        return {"level": c.get("level") or c.get("confidence") or "medium", "note": c.get("note")}
    if isinstance(c, str):
        m = re.match(r"\s*(high|medium|low)\b[.:;,]?\s*(.*)", c, re.I | re.S)
        return {"level": m.group(1).lower(), "note": (m.group(2) or None)} if m else {"level": "medium", "note": c}
    return {"level": "medium", "note": None}

def norm_data(d):
    if not isinstance(d, dict):
        return None
    return {"portal": d.get("portal"), "terms": d.get("terms") or d.get("licence"),
            "policy": d.get("policy"), "registration": d.get("registration"), "note": d.get("note")}

def norm_orbit(s):
    od = s.get("orbit_detail") or {}
    cross = (od.get("equator_crossing_local_time") or od.get("equator_crossing_local")
             or od.get("equator_crossing"))
    if isinstance(cross, dict):
        cross = cross.get("local_time")
    alt = od.get("altitude_km")
    out = {"summary": s.get("orbit"), "altitude_km": alt, "inclination_deg": od.get("inclination_deg"),
           "period_min": od.get("period_min"), "repeat_days": od.get("repeat_days"), "crossing": cross,
           "lon_deg": od.get("lon_deg") if od.get("lon_deg") is not None else s.get("lon"),
           "note": od.get("note") or od.get("notes") or od.get("lon_note")}
    name, n = s.get("name", ""), s.get("norad")
    inc = od.get("inclination_deg")
    try: inc = float(inc)
    except (TypeError, ValueError): inc = None
    if s.get("geostationary"):
        reg = "geostationary"
    elif n == 25544:
        reg = "iss"
    elif "dscovr" in name.lower():
        reg = "l1"
    elif "arktika" in name.lower():
        reg = "highly elliptical"
    elif inc is not None and 95 <= inc <= 100.5:
        reg = "sun-synchronous"
    else:
        reg = "low Earth orbit"
    out["regime"] = reg
    return out

def norm_end(e):
    if not isinstance(e, dict):
        return None
    return {"date": e.get("date"), "kind": e.get("kind"), "text": e.get("text") or e.get("note"),
            "declared": e.get("declared"), "source": e.get("source")}

def as_int(n):
    try: return int(str(n).split()[0])
    except (TypeError, ValueError): return None

def normalise(s, lst, domain):
    n = as_int(s.get("norad"))
    fam = s.get("senses")
    if fam not in FAMILIES:
        fam = None
    host = SHARED_HOSTS.get(n) if n in SHARED_HOSTS else None
    e = {
        "id": slug(s["name"]), "name": s["name"], "aka": s.get("aka") or [], "norad": n, "host": host,
        "list": LISTS[lst], "family": fam, "type": s.get("type"),
        "owner": s.get("owner"), "operator": s.get("operator"), "launched": s.get("launched"),
        "stopped": s.get("stopped"), "stopped_event": s.get("stopped_event"),
        "status": s.get("status"), "continuity": s.get("continuity") or [],
        "orbit": norm_orbit(s), "end": norm_end(s.get("end")),
        "instrument": s.get("instrument"), "sensors": s.get("sensors") or [],
        "swath_km": s.get("swath_km"), "offset_km": s.get("offset_km"),
        "daylight_only": s.get("daylight_only"), "geostationary": bool(s.get("geostationary")),
        "revisit": s.get("revisit"), "for": s.get("for"), "applications": s.get("applications") or [],
        "data": norm_data(s.get("data")), "data_products": s.get("data_products") or [],
        "sources": s.get("sources") or [], "confidence": norm_conf(s.get("confidence")),
        "domains": [domain], "decisions": [],
    }
    return e

def richness(e):
    return (len(json.dumps(e.get("sensors"))) + len(json.dumps(e.get("data_products")))
            + 200 * (e["confidence"]["level"] == "high"))

def merge_pair(a, b):
    keep, other = (a, b) if richness(a) >= richness(b) else (b, a)
    keep["sources"] = list(dict.fromkeys(keep["sources"] + other["sources"]))
    keep["applications"] = list(dict.fromkeys(keep["applications"] + other["applications"]))
    keep["domains"] = sorted(set(keep["domains"] + other["domains"]))
    for k in ("family", "type", "owner", "operator", "for", "data", "end", "status"):
        if not keep.get(k) and other.get(k):
            keep[k] = other[k]
    # Two researchers disagreeing is information: keep the other's status and confidence note.
    if other.get("status") and other["status"] != keep.get("status"):
        keep.setdefault("other_views", []).append({"domain": other["domains"][0], "status": other["status"],
                                                   "confidence": other["confidence"]})
    keep["decisions"].append(f"merged duplicate entries from {', '.join(keep['domains'])}")
    return keep

entries, excluded, notes = [], [], []
for f in FILES:
    d = json.load(open(f))
    dom = d.get("domain") or f.split(".")[0]
    for lst in LISTS:
        for s in d.get(lst) or []:
            entries.append(normalise(s, lst, dom))
    for x in d.get("excluded") or []:
        x = dict(x); x["domain"] = dom; excluded.append(x)
    for k in ("notes", "notes_for_other_domains"):
        v = d.get(k) or []
        for x in ([v] if isinstance(v, str) else v):   # one researcher wrote a single string
            notes.append({"domain": dom, "note": x})

# dedupe: satellite-level by (norad, list); shared hosts keep one entry per instrument (by name).
# An entry without a catalogue number also matches a same-named entry that has one (EOS-05).
merged, index, by_name = [], {}, {}
for e in entries:
    if e["norad"] is None or e["norad"] in SHARED_HOSTS:
        key = ("name", slug(e["name"]), e["list"])
    else:
        key = ("norad", e["norad"], e["list"])
    nkey = (slug(e["name"]), e["list"])
    if key not in index and e["norad"] is None and nkey in by_name:
        key = by_name[nkey]
    if key not in index and e["norad"] is not None and nkey in by_name and by_name[nkey][0] == "name" \
            and e["norad"] not in SHARED_HOSTS:
        key = by_name[nkey]
    if key in index:
        merged[index[key]] = merge_pair(merged[index[key]], e)
        if merged[index[key]]["norad"] is None and e["norad"] is not None:
            merged[index[key]]["norad"] = e["norad"]
    else:
        index[key] = len(merged); merged.append(e); by_name.setdefault(nkey, key)

def find(name_prefix, lst=None):
    hits = [e for e in merged if e["name"].lower().startswith(name_prefix.lower()) and (lst is None or e["list"] == lst)]
    if len(hits) != 1:
        raise SystemExit(f"decision target '{name_prefix}' ({lst}) matched {len(hits)} entries: {[h['name'] for h in hits]}")
    return hits[0]

# ── orchestrator decisions (2026-10-02) ──────────────────────────────────────────────
def decide(e, text, **changes):
    e.update(changes); e["decisions"].append(text)

q = find("QuikSCAT")
decide(q, "launch date set to the UTC date (SATCAT 1999-06-20); 19 June was the US local date", launched="1999-06-20")

j = find("JERS-1", "retired")
merged.remove(j)
excluded.append({"name": "JERS-1", "domain": "radar_water", "reason":
    "archive not freely open: ASF's copy is limited to US-resident researchers and ESA's to eligible research "
    "users; only JAXA's 1992-1998 mosaics are free (radar/lidar helper, final report)", "source": None})

# Access levels: what a reader can actually do with the data, set here for the clear cases and
# checked for every entry by the verifiers.
for name, level, why in [
    ("HY-2B", "partial", "own data restricted to PRC citizens on NSOAS; only OSI SAF's derived winds are free (CC BY 4.0)"),
    ("HY-2C", "partial", "own data restricted to PRC citizens on NSOAS; only OSI SAF's derived winds are free (CC BY 4.0)"),
    ("TRITON", "conditions", "free registration that can be refused; redistribution forbidden"),
    ("Tanager-1", "conditions", "free from Carbon Mapper for non-commercial use, with attribution, under a revocable licence"),
]:
    e = find(name)
    decide(e, f"access level '{level}': {why}", access=level)

for name in ("ERS-1", "ERS-2", "Envisat", "Aeolus"):
    try:
        e = find(name, "retired")
    except SystemExit:
        continue
    decide(e, "access level 'conditions': ESA's terms limit use to users' 'own EO research and applications purposes'",
           access="conditions")
try:
    e = find("ALOS", "retired")
    decide(e, "access level 'partial': ASF's terrain-corrected product is unrestricted; Levels 1.0-1.5 carry JAXA's "
              "'All rights reserved' conditions", access="partial")
except SystemExit as ex:
    notes.append({"domain": "orchestrator", "note": f"ALOS decision not applied: {ex}"})
try:
    e = find("CloudSat", "retired")
    decide(e, "archive moving to NASA Earthdata Cloud; re-check the data link before publishing", recheck_link=True)
except SystemExit as ex:
    notes.append({"domain": "orchestrator", "note": f"CloudSat decision not applied: {ex}"})

# Default access level from the registration text, for the verifiers to confirm or correct.
for e in merged:
    if e.get("access"):
        continue
    reg = json.dumps((e.get("data") or {}).get("registration") or "").lower()
    if not e.get("data"):
        e["access"] = "unknown"
    elif reg.startswith('"none') or reg.startswith('"no ') or reg.startswith('"no,') or "no account" in reg or "no login" in reg:
        e["access"] = "open"
    else:
        e["access"] = "registration"
    e["access_auto"] = True

for name in ("Sentinel-5A", "IASI-NG", "3MI"):
    e = find(name, "upcoming")
    decide(e, "family 'air': a spectrometer, sounder or polarimeter for gases, temperature and aerosols", family="air")

# missing families (some retired or upcoming entries): from the first sensor's kind
KIND = [("lidar", "laser"), ("altimeter", "radar"), ("sar", "radar"), ("scatterometer", "radar"), ("radar", "radar"),
        ("radiometer", "microwave"), ("sounder", "microwave"), ("spectrometer", "air"), ("gnss", "gravity"),
        ("gravity", "gravity"), ("accelerometer", "gravity"), ("magnet", "gravity"), ("imager", "light"), ("camera", "light")]
for e in merged:
    if e["family"]:
        continue
    kinds = " ".join(str(s.get("kind", "")) for s in e["sensors"]).lower() + " " + str(e.get("instrument") or "").lower()
    for k, fam in KIND:
        if k in kinds:
            e["family"] = fam; e["decisions"].append(f"family '{fam}' set from sensor kind ('{k}')"); break

out = {"built": "2026-10-02", "families": FAMILIES,
       "counts": dict(collections.Counter(e["list"] for e in merged)),
       "by_family": {l: dict(collections.Counter(e["family"] for e in merged if e["list"] == l)) for l in LISTS.values()},
       "by_access": {l: dict(collections.Counter(e["access"] for e in merged if e["list"] == l)) for l in LISTS.values()},
       "satellites": merged, "excluded": excluded, "notes": notes}
json.dump(out, open("inventory_merged.json", "w"), indent=1, ensure_ascii=False)  # apply_verify.py writes inventory.json
print(json.dumps({k: out[k] for k in ("counts", "by_family", "by_access")}, indent=1))
print("excluded:", len(excluded), "| notes:", len(notes))
dups = [e["name"] for e in merged if any(d.startswith("merged") for d in e["decisions"])]
print("merged duplicates:", dups)
print("still no family:", [e["name"] for e in merged if not e["family"]])
ids = collections.Counter(e["id"] for e in merged)
print("duplicate ids:", [k for k, v in ids.items() if v > 1])
