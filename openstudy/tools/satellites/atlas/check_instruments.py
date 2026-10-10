"""Check instruments.json (the atlas instrument table) against its own quotes and the inventory.

Run from this folder:

    python3 check_instruments.py                  the whole table, against ../source/inventory.json
    python3 check_instruments.py --part FILE      one batch file while it is being researched
    python3 check_instruments.py --fetch          also confirm every quote on its live page (network;
                                                  --cache DIR keeps the pages; see page_text.py)

What is checked, and what makes a flag:

  NUMBERS  every number in a fact field (spectrum, ground_detail, swath, revisit, a per-satellite
           note, a disagreement value, an inventory contradiction) must appear in the quotes of the
           sources that field cites (`src`, indices into the record's `sources`). Numbers in
           `type`, `measures` and `infer` must appear in some quote of the record. Values are
           compared as numbers ("3,040" = "3040"; "two" = 2). One rounding rule, as in
           ../source/check_reader.py: a number written straight after "about", "roughly",
           "nearly", "some", "around" or "approximately" may be a quoted number rounded to the
           precision it is written in. Nothing is converted between units.
  SOURCES  every source has a url, a publisher, a kind (agency, ceos, paper, builder, pointer), a
           verbatim quote and the date it was read. WMO OSCAR and eoPortal are pointers: a field
           whose cited sources are all pointers is flagged. Wikipedia and other tertiary sites
           are not sources at all.
  FIELDS   spectrum, ground_detail, swath and revisit are each an object with `text` and `src`, or
           null with the reason in `unverified` (could not be verified) or `not_applicable`.
           `revisit.scope` says whether the figure is for one satellite or a constellation.
  WORDING  page-facing text (type, measures, infer, the fields' text, per-satellite notes) carries
           no note to ourselves and no hype; `infer` is two or three short sentences.
  COVERAGE every satellite id is in the inventory; `by_satellite` lists, for every satellite in the
           inventory (operating, upcoming and no-longer-sending alike), at least one instrument,
           and agrees with the records' `satellites` lists both ways.

0 flags is the bar for using the table.
"""
import json
import math
import os
import re
import sys
from urllib.parse import urlparse

HERE = os.path.dirname(os.path.abspath(__file__))
INVENTORY = os.path.join(HERE, "..", "source", "inventory.json")
TABLE = os.path.join(HERE, "instruments.json")

FACT_FIELDS = ("spectrum", "ground_detail", "swath", "revisit")
FIELD_KEYS = {
    "spectrum": {"kind", "bands", "range", "unit", "radar_band", "centre_frequency", "frequency_unit",
                 "wavelength", "wavelength_unit", "text", "src"},
    "ground_detail": {"best", "typical", "unit", "text", "src"},
    "swath": {"km", "text", "src"},
    "revisit": {"text", "scope", "src"},
}
SPECTRUM_KINDS = {"optical", "infrared", "optical and infrared", "ultraviolet", "microwave", "radar",
                  "lidar", "radio", "other"}
SCOPES = {"one satellite", "constellation", "fixed view", "on request", "not imaging"}
SOURCE_KINDS = {"agency", "ceos", "paper", "builder", "pointer"}
NOT_NUMBERS = {"src", "unit", "frequency_unit", "wavelength_unit", "kind", "scope", "radar_band"}
POINTER_HOSTS = ("space.oscar.wmo.int", "eoportal.org", "directory.eoportal.org", "earth.esa.int/web/eoportal")
BANNED_HOSTS = ("wikipedia.org", "wikiwand.com", "skyrocket.de", "n2yo.com", "satsearch.co",
                "nextspaceflight.com", "heavens-above.com", "nssdc.gsfc.nasa.gov/nmc/spacecraft/query")
NOTE = re.compile(r"\b(computed|sources? read|researcher|celestrak|oscar|ceos|wmo|eoportal|"
                  r"listed as|presumabl\w*|not stated|this task|\.py\b|\.json\b|orchestrator|"
                  r"TODO|verif\w*|we (?:looked|found|checked)|according to our|inventory|"
                  r"handbook|unverified)\b", re.I)
HYPE = re.compile(r"\b(unprecedented|revolutionar\w*|game[- ]chang\w*|cutting[- ]edge|state[- ]of[- ]the[- ]art|"
                  r"groundbreaking|breakthrough|transformative|unparalleled|world[- ]class|incredibl\w*|"
                  r"amazing|stunning|unrivalled|unrivaled|best[- ]in[- ]class|next[- ]generation)\b", re.I)
ROUND_WORDS = re.compile(r"(?:about|roughly|nearly|some|around|approximately)\s+$", re.I)
ID_RE = re.compile(r"^[a-z0-9][a-z0-9-]*$")
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")

UNITS = {w: i for i, w in enumerate("zero one two three four five six seven eight nine ten eleven twelve "
                                    "thirteen fourteen fifteen sixteen seventeen eighteen nineteen".split())}
TENS = {w: 10 * (i + 2) for i, w in enumerate("twenty thirty forty fifty sixty seventy eighty ninety".split())}
EXTRA_WORDS = {"single": 1, "twin": 2, "dual": 2, "pair": 2, "double": 2, "triple": 3, "dozen": 12,
               "hundred": 100, "thousand": 1000}


def word_numbers(text):
    out = []
    for m in re.finditer(r"\b(" + "|".join(TENS) + r")(?:[- ](" + "|".join(list(UNITS)[1:10]) + r"))?\b"
                         r"|\b(" + "|".join(UNITS) + r")\b|\b(" + "|".join(EXTRA_WORDS) + r")\b", text, re.I):
        if m.group(1):
            out.append(TENS[m.group(1).lower()] + (UNITS[m.group(2).lower()] if m.group(2) else 0))
        elif m.group(3):
            out.append(UNITS[m.group(3).lower()])
        else:
            out.append(EXTRA_WORDS[m.group(4).lower()])
    return out


def quote_numbers(text):
    """Every number a quote states, read generously (thousands with commas or thin spaces,
    a leading decimal point, spelled-out numbers)."""
    t = text.replace("−", "-")
    nums = []
    for m in re.finditer(r"\d+(?:,\d{3})+(?:\.\d+)?|\d*\.\d+|\d+", t):
        raw = m.group(0)
        try:
            nums.append(float(raw.replace(",", "")))
        except ValueError:
            pass
    for m in re.finditer(r"\b\d{1,3}(?:[    ]\d{3})+\b", t):
        nums.append(float(re.sub(r"\D", "", m.group(0))))
    for m in re.finditer(r"(\d+(?:\.\d+)?)\s*[x×]\s*10\^?(-?\d+)", t):
        try:
            nums.append(float(m.group(1)) * 10 ** int(m.group(2)))
        except (ValueError, OverflowError):
            pass
    nums += [float(n) for n in word_numbers(t)]
    return nums


FIELD_NUM = re.compile(r"(?<![A-Za-z]-)(?<![A-Za-z]/)(?<![\w.])\d+(?:,\d{3})*(?:\.\d+)?(?![A-Z]{2})")


def text_numbers(text):
    """(value, as written, text before it) for every number in our own wording. Digits that are
    part of a name (Sentinel-2, AVHRR/3, CO2, B8, 3MI) are not numbers."""
    t = re.sub(r"(?<=\d)\s*[x×]\s*(?=\d)", " x ", text)
    for m in FIELD_NUM.finditer(t):
        raw = m.group(0)
        yield float(raw.replace(",", "")), raw, t[:m.start()]


def rounded_from(n, raw, src_nums):
    if "." in raw:
        places = len(raw.split(".")[1])
        return any(round(s, places) == n for s in src_nums)
    digits = raw.replace(",", "")
    zeros = len(digits) - len(digits.rstrip("0"))
    if zeros >= len(digits):
        return False
    step = 10 ** zeros
    return any(math.floor(s / step + 0.5) * step == n for s in src_nums)


def same(a, b):
    return abs(a - b) <= 1e-9 * max(1.0, abs(a), abs(b))


def values_in(obj, skip=NOT_NUMBERS):
    """Yield (number, written-as or None, text-before or '') for every number in a field value."""
    if obj is None or isinstance(obj, bool):
        return
    if isinstance(obj, (int, float)):
        yield float(obj), None, ""
    elif isinstance(obj, str):
        yield from text_numbers(obj)
    elif isinstance(obj, list):
        for x in obj:
            yield from values_in(x, skip)
    elif isinstance(obj, dict):
        for k, v in obj.items():
            if k not in skip:
                yield from values_in(v, skip)


def host_of(url):
    try:
        return urlparse(url).netloc.lower() + urlparse(url).path.lower()
    except ValueError:
        return ""


class Checker:
    def __init__(self, inventory):
        self.inv = inventory
        self.flags, self.info = [], []
        self.n_numbers = 0
        self.n_quotes = 0

    def flag(self, where, msg):
        self.flags.append(f"{where}: {msg}")

    def numbers_ok(self, where, obj, quotes, pointer_quotes=()):
        """Every number in obj must be in `quotes` (primary sources). A number found only in a
        pointer's quote (OSCAR, eoPortal) is flagged: a pointer is never the sole source."""
        src_nums = []
        for q in quotes:
            src_nums += quote_numbers(q)
        ptr_nums = []
        for q in pointer_quotes:
            ptr_nums += quote_numbers(q)
        for n, raw, before in values_in(obj):
            self.n_numbers += 1
            if any(same(n, s) for s in src_nums):
                continue
            if raw is not None and ROUND_WORDS.search(before) and rounded_from(n, raw, src_nums):
                continue
            shown = raw if raw is not None else (int(n) if n == int(n) else n)
            if any(same(n, s) for s in ptr_nums):
                self.flag(where, f"number {shown} is only in a pointer's quote (OSCAR or eoPortal)")
            else:
                self.flag(where, f"number {shown} is not in the quoted source text")

    def split(self, sources):
        """(primary quotes, pointer quotes) of a list of sources."""
        prim = [s.get("quote", "") for s in sources if not self.is_pointer(s)]
        ptr = [s.get("quote", "") for s in sources if self.is_pointer(s)]
        return prim, ptr

    def cited(self, rid, field, rec, src):
        srcs = rec.get("sources") or []
        if not isinstance(src, list) or not src:
            self.flag(f"{rid}.{field}", "cites no source (src)")
            return []
        out = []
        for i in src:
            if not isinstance(i, int) or i < 0 or i >= len(srcs):
                self.flag(f"{rid}.{field}", f"src {i!r} is not a source index (0..{len(srcs) - 1})")
            else:
                out.append(srcs[i])
        if out and all(self.is_pointer(s) for s in out):
            self.flag(f"{rid}.{field}", "rests only on a pointer (OSCAR or eoPortal); needs a primary source")
        return out

    @staticmethod
    def is_pointer(s):
        h = host_of(s.get("url", ""))
        return s.get("kind") == "pointer" or any(p in h for p in POINTER_HOSTS)

    def wording(self, where, text):
        if not isinstance(text, str):
            return
        if NOTE.search(text):
            self.flag(where, f"a note to ourselves in page text: {NOTE.search(text).group(0)!r}")
        if HYPE.search(text):
            self.flag(where, f"hype word: {HYPE.search(text).group(0)!r}")

    def record(self, rec, seen_ids):
        rid = rec.get("id") or "?"
        if not isinstance(rec.get("id"), str) or not ID_RE.match(rec["id"]):
            self.flag(rid, "id must be lowercase letters, digits and hyphens")
        if rid in seen_ids:
            self.flag(rid, "duplicate id")
        seen_ids.add(rid)
        for k in ("acronym", "name", "type", "measures", "infer"):
            if not isinstance(rec.get(k), str) or not rec[k].strip():
                self.flag(rid, f"{k} is missing")
        sats = rec.get("satellites")
        if not isinstance(sats, list) or not sats:
            self.flag(rid, "satellites is empty")
            sats = []
        for s in sats:
            if s not in self.inv:
                self.flag(rid, f"satellite {s!r} is not in the inventory")
        srcs = rec.get("sources")
        if not isinstance(srcs, list) or not srcs:
            self.flag(rid, "no sources")
            srcs = []
        for i, s in enumerate(srcs):
            w = f"{rid}.sources[{i}]"
            if not isinstance(s, dict):
                self.flag(w, "not an object")
                continue
            url = s.get("url") or ""
            if not url.startswith(("http://", "https://")):
                self.flag(w, "url missing")
            if any(b in host_of(url) for b in BANNED_HOSTS):
                self.flag(w, f"not an acceptable source: {url}")
            if s.get("kind") not in SOURCE_KINDS:
                self.flag(w, f"kind must be one of {sorted(SOURCE_KINDS)}")
            elif any(p in host_of(url) for p in POINTER_HOSTS) and s.get("kind") != "pointer":
                self.flag(w, "OSCAR and eoPortal are pointers: kind must be 'pointer'")
            if not isinstance(s.get("publisher"), str) or not s["publisher"].strip():
                self.flag(w, "publisher missing")
            if not isinstance(s.get("quote"), str) or len(s["quote"].strip()) < 10:
                self.flag(w, "quote missing or too short")
            else:
                self.n_quotes += 1
            if not isinstance(s.get("read"), str) or not DATE_RE.match(s["read"]):
                self.flag(w, "read must be the date read, YYYY-MM-DD")
        all_quotes = self.split([s for s in srcs if isinstance(s, dict)])
        unver = {u.get("field") for u in rec.get("unverified") or [] if isinstance(u, dict)}
        for u in rec.get("unverified") or []:
            if not isinstance(u, dict) or not u.get("field") or not u.get("why"):
                self.flag(rid, f"unverified entries need field and why: {u!r}")
        na = rec.get("not_applicable") or {}
        if not isinstance(na, dict):
            self.flag(rid, "not_applicable must be an object of field: reason")
            na = {}
        for f in FACT_FIELDS:
            v = rec.get(f, "MISSING")
            if v == "MISSING":
                self.flag(rid, f"{f} is missing (use null with a reason)")
                continue
            if v is None:
                if f not in unver and f not in na:
                    self.flag(rid, f"{f} is null but not listed in unverified or not_applicable")
                continue
            if not isinstance(v, dict):
                self.flag(rid, f"{f} must be an object or null")
                continue
            extra = set(v) - FIELD_KEYS[f]
            if extra:
                self.flag(rid, f"{f} has unknown keys {sorted(extra)}")
            if not isinstance(v.get("text"), str) or not v["text"].strip():
                self.flag(rid, f"{f}.text is missing")
            self.wording(f"{rid}.{f}.text", v.get("text"))
            cited = self.cited(rid, f, rec, v.get("src"))
            self.numbers_ok(f"{rid}.{f}", v, *self.split(cited))
            if f == "spectrum" and v.get("kind") not in SPECTRUM_KINDS:
                self.flag(rid, f"spectrum.kind must be one of {sorted(SPECTRUM_KINDS)}")
            if f == "ground_detail" and v.get("unit") not in ("m", "km"):
                self.flag(rid, "ground_detail.unit must be m or km")
            if f == "swath" and v.get("km") is not None and not isinstance(v.get("km"), (int, float)):
                self.flag(rid, "swath.km must be a number or null")
            if f == "revisit" and v.get("scope") not in SCOPES:
                self.flag(rid, f"revisit.scope must be one of {sorted(SCOPES)}")
        for k in ("type", "measures", "infer"):
            self.wording(f"{rid}.{k}", rec.get(k))
            self.numbers_ok(f"{rid}.{k}", rec.get(k), *all_quotes)
        infer = rec.get("infer") or ""
        sentences = [x for x in re.split(r"(?<=[.!?])\s+(?=[A-Z])", infer.strip()) if x]
        if not 2 <= len(sentences) <= 3:
            self.flag(f"{rid}.infer", f"{len(sentences)} sentences; write two or three short ones")
        if len(infer.split()) > 80:
            self.flag(f"{rid}.infer", f"{len(infer.split())} words; keep it short")
        for j, p in enumerate(rec.get("per_satellite") or []):
            w = f"{rid}.per_satellite[{j}]"
            if not isinstance(p, dict):
                self.flag(w, "not an object")
                continue
            for s in p.get("satellites") or []:
                if s not in sats:
                    self.flag(w, f"satellite {s!r} is not in the record's satellites")
            if not p.get("satellites"):
                self.flag(w, "names no satellite")
            self.wording(w, p.get("note"))
            cited = self.cited(rid, f"per_satellite[{j}]", rec, p.get("src"))
            self.numbers_ok(w, p.get("note"), *self.split(cited))
        for j, d in enumerate(rec.get("disagreements") or []):
            w = f"{rid}.disagreements[{j}]"
            if not isinstance(d, dict) or not d.get("field") or not d.get("show") or not d.get("why"):
                self.flag(w, "needs field, values, show and why")
                continue
            vals = d.get("values") or []
            if len(vals) < 2:
                self.flag(w, "a disagreement needs at least two values")
            for k, val in enumerate(vals):
                cited = self.cited(rid, f"disagreements[{j}].values[{k}]", rec, val.get("src"))
                self.numbers_ok(f"{w}.values[{k}]", val.get("text"), *self.split(cited))
        return rid, sats

    def contradictions(self, items):
        for j, c in enumerate(items or []):
            w = f"inventory_contradictions[{j}]"
            if not isinstance(c, dict):
                self.flag(w, "not an object")
                continue
            if c.get("satellite") not in self.inv:
                self.flag(w, f"satellite {c.get('satellite')!r} is not in the inventory")
            for k in ("field", "inventory_says", "source_says", "url", "quote"):
                if not c.get(k):
                    self.flag(w, f"{k} missing")
            self.numbers_ok(w, c.get("source_says"), [c.get("quote") or ""])

    def coverage(self, records, by_sat, also, owned=None):
        rec_sats = {r.get("id"): set(r.get("satellites") or []) for r in records}
        for s, ids in (by_sat or {}).items():
            if s not in self.inv:
                self.flag(f"by_satellite.{s}", "not in the inventory")
            if not isinstance(ids, list) or not ids:
                self.flag(f"by_satellite.{s}", "empty")
                continue
            if len(set(ids)) != len(ids):
                self.flag(f"by_satellite.{s}", "lists an instrument twice")
            for i in ids:
                if i not in rec_sats:
                    if owned is None:
                        self.flag(f"by_satellite.{s}", f"instrument {i!r} has no record")
                    else:
                        self.info.append(f"by_satellite.{s}: {i!r} is in another batch")
                elif s not in rec_sats[i]:
                    self.flag(f"by_satellite.{s}", f"{i!r} does not list {s} in its satellites")
        for i, ss in rec_sats.items():
            for s in ss:
                if owned is not None and s not in owned:
                    continue
                if i not in (by_sat or {}).get(s, []):
                    self.flag(f"by_satellite.{s}", f"missing {i!r}, whose record lists this satellite")
        for s in (also or {}):
            if s not in self.inv:
                self.flag(f"also_carries.{s}", "not in the inventory")
        targets = owned if owned is not None else set(self.inv)
        for s in sorted(targets):
            if s in self.inv and not (by_sat or {}).get(s):
                self.flag(f"by_satellite.{s}", f"({self.inv[s]['list']}) has no instrument")


def fetch_quotes(records, contradictions, cache):
    """Confirm every quote (records' sources and the inventory contradictions) on its live page."""
    sys.path.insert(0, HERE)
    sys.dont_write_bytecode = True           # leave no __pycache__ in this folder
    from page_text import page_text, find_quote  # noqa: E402
    items = [(f"{r['id']}.sources[{i}]", s.get("url"), s.get("quote") or "")
             for r in records for i, s in enumerate(r.get("sources") or [])]
    items += [(f"inventory_contradictions[{j}]", c.get("url"), c.get("quote") or "")
              for j, c in enumerate(contradictions or []) if isinstance(c, dict)]
    confirmed, unconfirmed, unreadable = 0, [], {}
    for where, url, q in items:
        text, meta = page_text(url, cache)
        if meta.get("error") and not text.strip():
            unreadable.setdefault(url, meta["error"])
            unconfirmed.append(f"{where} page not readable ({meta['error']}): {url}")
            continue
        missing = find_quote(q, text)
        if missing:
            unconfirmed.append(f"{where} not on the page: {' || '.join(missing)[:200]}  <{url}>")
        else:
            confirmed += 1
    return confirmed, unconfirmed, unreadable


def main(argv):
    part = argv[argv.index("--part") + 1] if "--part" in argv else None
    cache = argv[argv.index("--cache") + 1] if "--cache" in argv else None
    inv_list = json.load(open(INVENTORY))["satellites"]
    inv = {e["id"]: e for e in inv_list}
    data = json.load(open(part or TABLE))
    records = data.get("instruments") or []
    ck = Checker(inv)
    seen = set()
    for r in records:
        ck.record(r, seen)
    ck.contradictions(data.get("inventory_contradictions"))
    owned = None
    if part:
        owned = set(data.get("satellites_owned") or data.get("by_satellite", {}).keys())
    ck.coverage(records, data.get("by_satellite"), data.get("also_carries"), owned)

    # duplicate instruments under two ids
    seen_acr = {}
    for r in records:
        key = (r.get("acronym") or "").lower()
        for s in r.get("satellites") or []:
            if (key, s) in seen_acr and seen_acr[(key, s)] != r.get("id"):
                ck.flag(r.get("id"), f"same acronym and satellite as {seen_acr[(key, s)]!r}")
            seen_acr[(key, s)] = r.get("id")

    by_sat = data.get("by_satellite") or {}
    lists = {}
    for s, e in inv.items():
        lists.setdefault(e["list"], [0, 0])
        lists[e["list"]][1] += 1
        if by_sat.get(s):
            lists[e["list"]][0] += 1
    nulls = sum(1 for r in records for f in FACT_FIELDS if r.get(f) is None)
    unver = [(r["id"], u.get("field")) for r in records for u in r.get("unverified") or []]
    dis = sum(len(r.get("disagreements") or []) for r in records)
    print(f"{'part ' + os.path.basename(part) if part else 'instruments.json'}: {len(records)} instruments, "
          f"{sum(len(r.get('sources') or []) for r in records)} sources, {ck.n_quotes} quotes, "
          f"{ck.n_numbers} numbers checked")
    if not part:
        print("satellites with at least one instrument: " +
              ", ".join(f"{k} {v[0]}/{v[1]}" for k, v in sorted(lists.items())))
    else:
        print(f"satellites in this batch: {len(owned)}, with instruments: {sum(1 for s in owned if by_sat.get(s))}")
    print(f"fact fields left null: {nulls} (unverified: {len(unver)}, not applicable: "
          f"{sum(len(r.get('not_applicable') or {}) for r in records)}); disagreements recorded: {dis}; "
          f"inventory contradictions listed: {len(data.get('inventory_contradictions') or [])}")
    if "--fetch" in argv:
        ok, bad, unreadable = fetch_quotes(records, data.get("inventory_contradictions"), cache)
        print(f"quotes confirmed on the live page: {ok}; not confirmed: {len(bad)} "
              f"(pages curl could not read: {len(unreadable)})")
        for b in bad:
            print("   ", b)
    for i in ck.info[:50]:
        print("  info:", i)
    for f in ck.flags:
        print("  FLAG", f[:400])
    print(f"{len(ck.flags)} flags")
    return 1 if ck.flags else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
