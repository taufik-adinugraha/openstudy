"""Check every inventory entry's catalogue number against CelesTrak's SATCAT and active list
(downloaded once, 2026-10-02). Reports name, launch date, decay and operational status."""
import csv, json, re, sys
satcat = {int(r["NORAD_CAT_ID"]): r for r in csv.DictReader(open("satcat.csv"))}
active = {int(o["NORAD_CAT_ID"]): o for o in json.load(open("active.json"))}
OPS = {"+": "operational", "-": "nonoperational", "P": "partially operational", "B": "backup",
       "S": "spare", "X": "extended mission", "D": "decayed", "?": "unknown", "": "none"}
norm = lambda s: re.sub(r"[^a-z0-9]", "", (s or "").lower())
files = sys.argv[1:]
rows, problems = [], []
for f in files:
    d = json.load(open(f))
    for lst in ("satellites", "retired_with_public_archive", "not_yet_public"):
        for s in d.get(lst) or []:
            n = s.get("norad")
            name = s.get("name")
            if n in (None, "", "null"):
                problems.append(f"{f}:{lst}: {name}: no catalogue number"); continue
            try: n = int(str(n).split()[0])
            except ValueError:
                problems.append(f"{f}:{lst}: {name}: catalogue number not numeric ({n})"); continue
            r = satcat.get(n)
            if not r:
                problems.append(f"{f}:{lst}: {name} {n}: NOT in SATCAT"); continue
            ln = (s.get("launched") or "")[:10]
            issues = []
            if ln and r["LAUNCH_DATE"] and ln != r["LAUNCH_DATE"]:
                issues.append(f"launch {ln} vs SATCAT {r['LAUNCH_DATE']}")
            if lst == "satellites" and r["DECAY_DATE"]:
                issues.append(f"SATCAT decay {r['DECAY_DATE']}")
            if lst == "satellites" and n != 25544 and n not in active:
                issues.append("not in CelesTrak active list")
            a, b = norm(name), norm(r["OBJECT_NAME"])
            if a[:5] not in b and b[:5] not in a:
                issues.append(f"name '{name}' vs SATCAT '{r['OBJECT_NAME']}'")
            rows.append((f.split(".")[0], lst, name, n, r["OBJECT_NAME"], OPS.get(r["OPS_STATUS_CODE"], r["OPS_STATUS_CODE"]), "; ".join(issues)))
print(f"{len(rows)} checked")
for row in rows:
    if row[-1]:
        print("  CHECK", row)
for p in problems:
    print("  PROBLEM", p)
