"""Check reader.json against inventory.json: every date and number in a reader line must appear in the
checked fields the line says it came from (numbers may be rounded within ~1.5%, never invented), the
access line must agree with the access level, and no line may carry a note written to ourselves."""
import json, re, sys

inv = {e["id"]: e for e in json.load(open("inventory.json"))["satellites"]}
rd = json.load(open("reader.json"))["entries"]
MONTHS = ["january", "february", "march", "april", "may", "june", "july", "august", "september",
          "october", "november", "december"]
LINES = ("type_line", "for_line", "status_line", "end_line", "access_line", "orbit_line")
NOTE = re.compile(r"\b(computed|sources? read|researcher|catalogue number|celestrak|oscar\b|ceos\b|"
                  r"not stated|this task|\.py\b|\.json\b|orchestrator|the builder|TODO|verif)", re.I)
ACCESS_WORDS = {"open": ("no account",), "registration": ("account",), "conditions": ("but",),
                "partial": ("only",)}

def field_text(e, name):
    cur = e
    for p in name.split("."):
        cur = cur.get(p) if isinstance(cur, dict) else None
    return json.dumps(cur, ensure_ascii=False) if cur is not None else ""

def numbers(text):
    return [float(x.replace(",", "")) for x in re.findall(r"(?<![\w.])\d[\d,]*(?:\.\d+)?", text)]

ABBR = [m[:3] for m in MONTHS]
def dates(text):
    """(year, month) pairs in a text, from '2 November 2026', '2 Nov 2026', 'Nov 2026', '2026-11-02', '2026-11'."""
    out = set()
    for m in re.finditer(r"(?:(\d{1,2})\s+)?(" + "|".join(MONTHS + ABBR) + r")\.?\s+(\d{4})", text, re.I):
        out.add((int(m.group(3)), ABBR.index(m.group(2).lower()[:3]) + 1))
    for m in re.finditer(r"(\d{4})-(\d{2})(?:-\d{2})?", text):
        out.add((int(m.group(1)), int(m.group(2))))
    return out

flags, checked = [], 0
for i, (eid, r) in enumerate(rd.items()):
    e = inv.get(eid)
    if not e:
        flags.append(f"{eid}: not in inventory"); continue
    frm = r.get("from") or {}
    for k in LINES:
        line = r.get(k)
        if not line:
            continue
        checked += 1
        if NOTE.search(line):
            flags.append(f"{eid}.{k}: research chatter: {line}")
        src_fields = frm.get(k) or []
        src = " ".join(field_text(e, f) for f in src_fields) if src_fields else json.dumps(e, ensure_ascii=False)
        src_nums = numbers(src)
        for d in dates(line):
            if d not in dates(src):
                flags.append(f"{eid}.{k}: date {d[1]:02d}/{d[0]} not in {src_fields or 'entry'}: {line}")
        line_wo_dates = re.sub(r"(?:\d{1,2}\s+)?(?:" + "|".join(MONTHS) + r")\s+\d{4}|\d{4}-\d{2}(?:-\d{2})?", "", line, flags=re.I)
        for n in numbers(line_wo_dates):
            ok = any(abs(n - s) <= max(0.015 * abs(s), 0.05) for s in src_nums)
            if not ok:
                flags.append(f"{eid}.{k}: number {n:g} not in {src_fields or 'entry'}: {line}")
    acc, al = e.get("access"), (r.get("access_line") or "").lower()
    need = ACCESS_WORDS.get(acc)
    if need and not any(w in al for w in need):
        flags.append(f"{eid}.access_line: does not read as '{acc}': {r.get('access_line')}")

missing = [k for k, e in inv.items() if e["list"] in ("operating", "upcoming") and k not in rd]
print(f"{len(rd)} entries, {checked} lines checked, {len(flags)} flags; operating/upcoming without reader text: {len(missing)}")
for f in flags:
    print("  ", f[:260])
if missing:
    print("missing:", missing[:20])
