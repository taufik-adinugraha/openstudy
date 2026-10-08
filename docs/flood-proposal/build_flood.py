"""Source of the flood proposal: sections with {KEY} citations, numbered in order of first use.

    python3 build_flood.py            -> sections_flood.json (all sections written so far, numbered)
    python3 build_flood.py <name>     -> also prints that section as the doc should show it
References: the verified ones from the fire proposal (build_v4.py and apa.json), plus FLOOD_REFS below."""
import json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
FIRE = os.path.normpath(os.path.join(HERE, "..", "karhutla-proposal"))

# the fire proposal's verified references (REFS dict, apa.json merged in)
_src = open(f"{FIRE}/build_v4.py", encoding="utf-8").read().split("S = []", 1)[0]
_cwd = os.getcwd(); os.chdir(FIRE); _ns = {}; exec(_src, _ns); os.chdir(_cwd)
REFS = dict(_ns["REFS"])

FLOOD_REFS = {}           # filled from the flood research, in refs_flood.py
exec(open(os.path.join(HERE, "refs_flood.py"), encoding="utf-8").read())
exec(open(os.path.join(HERE, "refs_lit.py"), encoding="utf-8").read())
REFS.update(FLOOD_REFS)
# APA dates read month first; a DOI's angle brackets are percent-encoded so markdown keeps them as text
_MONTHS = "January|February|March|April|May|June|July|August|September|October|November|December"
REFS = {k: re.sub(rf"\((\d{{4}}), (\d{{1,2}}) ({_MONTHS})\)", r"(\1, \3 \2)", v) for k, v in REFS.items()}
REFS = {k: re.sub(r"https?://\S+", lambda m: m.group(0).replace("<", "%3C").replace(">", "%3E"), v) for k, v in REFS.items()}

S = []                    # (name, markdown); appended by sections.py
exec(open(os.path.join(HERE, "sections.py"), encoding="utf-8").read())
ORDER = ["abstract", "glossary", "background", "gap", "objectives", "framework", "ecosystem", "methods", "new", "impact",
         "workplan", "risks", "limits", "qa"]
S.sort(key=lambda kv: ORDER.index(kv[0]) if kv[0] in ORDER else len(ORDER))

order, num = [], {}
def cite(m):
    keys = [k.strip() for k in m.group(1).split(",")]
    for k in keys:
        if k not in REFS:
            raise SystemExit(f"unknown citation key: {k}")
        if k not in num:
            order.append(k); num[k] = len(order)
    return "[" + ", ".join(str(n) for n in sorted(num[k] for k in keys)) + "]"
out = [[name, re.sub(r"\{([A-Z0-9_][A-Z0-9_, ]*)\}", cite, md)] for name, md in S]
refs_md = "## References\n\n" + "\n".join(f"{num[k]}. {REFS[k]}" for k in order)
out.append(["references", refs_md])
json.dump(out, open(os.path.join(HERE, "sections_flood.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(f"sections: {[n for n, _ in out]} | references cited: {len(order)}")
if len(sys.argv) > 1:
    print(dict(out)[sys.argv[1]])
