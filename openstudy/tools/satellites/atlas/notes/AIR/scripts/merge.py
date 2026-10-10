"""Merge record files (each a JSON list of records, or an object with optional keys) into parts/AIR.json."""
import json, sys, os, glob
SCR = "/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad"
part_p = os.path.join(SCR, "parts", "AIR.json")
part = json.load(open(part_p))
order = ["tropomi", "omi", "mls", "oco-2-spectrometer", "oco-3-spectrometer", "tanso-fts", "tanso-cai",
         "tanso-fts-2", "tanso-cai-2", "sage-iii", "ace-fts", "maestro", "tanager-spectrometer",
         "methanesat-spectrometers", "osiris", "smr", "microcarb-spectrometer", "uvsq-ers", "uvsq-spectrometer"]
recs = {r["id"]: r for r in part["instruments"]}
for f in sys.argv[1:]:
    d = json.load(open(f))
    for r in d.get("instruments", []):
        recs[r["id"]] = r
    for k in ("also_carries",):
        if k in d:
            part[k].update(d[k])
    if "inventory_contradictions" in d:
        part["inventory_contradictions"] = d["inventory_contradictions"]
    if "notes" in d:
        part["notes"] = d["notes"]
part["instruments"] = [recs[i] for i in order if i in recs] + [r for i, r in recs.items() if i not in order]
tmp = part_p + ".tmp"
with open(tmp, "w") as fh:
    json.dump(part, fh, indent=2, ensure_ascii=False)
os.replace(tmp, part_p)
print("records:", [r["id"] for r in part["instruments"]])
