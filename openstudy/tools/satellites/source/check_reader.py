"""Check reader.json against inventory.json. Run from this folder: python3 check_reader.py

Every reader line (type, owner, operator, for, uses, status, end, access, orbit) is checked
against the checked inventory fields its `from` list names (the whole entry when it names none):

  DATES   every date in a line must be in those fields, compared in full: "21 January 2025"
          needs that day there (as 2025-01-21, 21 January 2025 or 21 Jan 2025); a month without
          a day ("January 2025") needs some date in that month.
  NUMBERS every other number must be in those fields EXACTLY. One rounding rule, and only one:
          a number written straight after "about", "roughly", "nearly" or "some" may be a source
          number rounded to the precision it is written in (its trailing zeros, or its decimals):
          "about 35,800 km" may come from 35,786, "about 4.9°" from 4.8903, "about 815 km"
          from 814.5 (halves round up). Nothing else is
          rounded, and nothing is ever invented.
  NOTES   no line may carry a note written to ourselves: where we looked (WMO, OSCAR, CEOS,
          CelesTrak, "Listed as"), guesses ("presumably"), file names or process words.
  ACCESS  the badge is the access level's own wording (build.py), so the access line must not
          say the level again in other words; a "conditions" line must state the conditions and
          a "partial" line must say what part is free ("only").
  LABELS  status_label is one of the six labels; a satellite that no longer sends data may have
          none, when no label is supported (its data stopped, but no end has been announced).

0 flags is the bar for publishing.
"""
import json
import math
import re

inv = {e["id"]: e for e in json.load(open("inventory.json"))["satellites"]}
rd = json.load(open("reader.json"))["entries"]
MONTHS = ["january", "february", "march", "april", "may", "june", "july", "august", "september",
          "october", "november", "december"]
ABBR = [m[:3] for m in MONTHS]
LINES = ("type_line", "owner_line", "operator_line", "for_line", "uses", "status_line", "end_line",
         "access_line", "orbit_line")
LABELS = ("operating", "extended mission", "standby", "commissioning", "partly working", "retired")
NOTE = re.compile(r"\b(computed|sources? read|researcher|catalogue number|celestrak|oscar|ceos|wmo|"
                  r"listed as|presumabl\w*|not stated|this task|\.py\b|\.json\b|orchestrator|the builder|"
                  r"TODO|verif\w*|we (?:looked|found|checked)|according to our)\b", re.I)
# the badge says the level; an access line that says it again in other words is a second wording
RESTATE = re.compile(r"^(?:free(?:,| with| account| no account|:)|partly free|not free)", re.I)
ROUND_WORDS = re.compile(r"(?:about|roughly|nearly|some)\s+$", re.I)
DATE_RE = re.compile(r"(?:(\d{1,2})\s+)?(" + "|".join(MONTHS + ABBR) + r")\.?\s+(\d{4})"
                     r"|(\d{4})-(\d{2})(?:-(\d{2}))?(?:T[\d:.]+Z?)?", re.I)


def field_text(e, name):
    cur = e
    for p in name.split("."):
        cur = cur.get(p) if isinstance(cur, dict) else None
    return json.dumps(cur, ensure_ascii=False) if cur is not None else ""


def dates(text):
    """(year, month, day-or-None) for every date in a text."""
    out = set()
    for m in DATE_RE.finditer(text):
        if m.group(2):
            day = int(m.group(1)) if m.group(1) else None
            out.add((int(m.group(3)), ABBR.index(m.group(2).lower()[:3]) + 1, day))
        else:
            out.add((int(m.group(4)), int(m.group(5)), int(m.group(6)) if m.group(6) else None))
    return out


def date_ok(d, src):
    y, m, day = d
    if day is None:
        return any((s[0], s[1]) == (y, m) for s in src)
    return (y, m, day) in src


def numbers_with_context(text):
    for m in re.finditer(r"(?<![\w.])\d[\d,]*(?:\.\d+)?(?!-D\b)", text):
        raw = m.group(0).rstrip(",")
        yield float(raw.replace(",", "")), raw, text[:m.start()]


def numbers(text):
    return [n for n, _, _ in numbers_with_context(text)]


def rounded_from(n, raw, src_nums):
    """n, written as `raw`, is some source number rounded to raw's precision."""
    if "." in raw:
        places = len(raw.split(".")[1])
        return any(round(s, places) == n for s in src_nums)
    digits = raw.replace(",", "")
    zeros = len(digits) - len(digits.rstrip("0"))
    if zeros >= len(digits):
        return False
    step = 10 ** zeros                       # 1 for a whole number: the nearest whole number
    return any(math.floor(s / step + 0.5) * step == n for s in src_nums)


flags, checked = [], 0
for eid, r in rd.items():
    e = inv.get(eid)
    if not e:
        flags.append(f"{eid}: not in inventory")
        continue
    frm = r.get("from") or {}
    if r.get("status_label") not in LABELS and not (e["list"] == "retired" and not r.get("status_label")):
        flags.append(f"{eid}.status_label: {r.get('status_label')!r} is not one of {LABELS}")
    for k in LINES:
        line = r.get(k)
        if isinstance(line, list):
            line = "; ".join(x for x in line if isinstance(x, str))
        if not line:
            continue
        checked += 1
        if NOTE.search(line):
            flags.append(f"{eid}.{k}: a note to ourselves: {line}")
        src_fields = frm.get(k) or []
        src = " ".join(field_text(e, f) for f in src_fields) if src_fields else json.dumps(e, ensure_ascii=False)
        src_dates = dates(src)
        for d in dates(line):
            if not date_ok(d, src_dates):
                shown = f"{d[2]} " if d[2] else ""
                flags.append(f"{eid}.{k}: date {shown}{MONTHS[d[1] - 1].title()} {d[0]} not in "
                             f"{src_fields or 'entry'}: {line}")
        src_nums = numbers(src)
        line_wo_dates = DATE_RE.sub(" ", line)
        for n, raw, before in numbers_with_context(line_wo_dates):
            if n in src_nums:
                continue
            if ROUND_WORDS.search(before) and rounded_from(n, raw, src_nums):
                continue
            flags.append(f"{eid}.{k}: number {raw} not in {src_fields or 'entry'}: {line}")
    acc, al = e.get("access"), (r.get("access_line") or "").strip()
    if al and RESTATE.search(al):
        flags.append(f"{eid}.access_line: says the access level again in other words: {al}")
    if e["list"] != "upcoming":
        if acc == "conditions" and not al:
            flags.append(f"{eid}.access_line: level 'conditions' but the line does not state them")
        if acc == "partial" and "only" not in al.lower():
            flags.append(f"{eid}.access_line: level 'partial' but the line does not say what part is free: {al}")

missing = [k for k, e in inv.items() if k not in rd]
print(f"{len(rd)} entries, {checked} lines checked, {len(flags)} flags; entries without reader text: {len(missing)}")
for f in flags:
    print("  ", f[:300])
if missing:
    print("missing:", missing[:20])
