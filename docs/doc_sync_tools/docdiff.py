"""Word-by-word diff of a doc export against its source sections, ignoring markdown formatting and figure lines."""
import json, re, html, difflib, sys
which, export = sys.argv[1], sys.argv[2]
DOCS = __import__("os").path.expanduser("~/Documents/MyWork/Demo/demo-lab/docs")
if which == "flood":
    secs = json.load(open(f"{DOCS}/flood-proposal/sections_flood.json", encoding="utf-8"))
    lead = ("*A proposal to join the scattered pieces of flood early warning in Southeast Asia into one system: forecasts "
            "from the season ahead to the hours before a flood, a satellite watch of the rivers and forests that shape floods, "
            "and checked guidance for the forecasters who issue the warnings.*")
    expected = lead + "\n\n" + "\n\n".join(md for _, md in secs)
    expected = re.sub(r"@@FIG\d@@", "", expected)
else:
    secs = json.load(open(f"{DOCS}/karhutla-proposal/sections_v4.json", encoding="utf-8"))
    sec = dict(secs)
    expected = sec["lead"].strip() + "\n\n" + "\n\n".join(md for name, md in secs if name != "lead")
md = open(export, encoding="utf-8").read()
lines = md.split("\n")
body, embeds = [], []
for l in lines[3:]:
    m = re.match(r"^&#91;embedded content: (.*)\\\]$", l) or re.match(r"^\\?\[embedded content: (.*)\\?\]$", l)
    if m:
        embeds.append(html.unescape(m.group(1))); continue
    body.append(l)
got = "\n".join(body)

def norm(t):
    t = html.unescape(t)
    t = re.sub(r"\\([\\`*_{}\[\]()#+\-.!|<>~&\"'=])", r"\1", t)
    out = []
    for l in t.split("\n"):
        s = l.strip()
        if re.fullmatch(r"\|?\s*:?-{3,}:?\s*(\|\s*:?-{3,}:?\s*)*\|?", s):
            continue
        s = re.sub(r"^#{1,6}\s+", "", s)
        s = re.sub(r"^(?:[-*+]|\d+[.)])\s+", "", s)
        s = s.replace("|", " ").replace("**", " ").replace("*", " ")
        s = re.sub(r"\[([^\]]*)\]\((https?://[^)]*)\)", r"\1", s)     # links -> their text
        out.append(s)
    return " ".join(out).split()

a, b = norm(expected), norm(got)
print("words: source", len(a), " doc", len(b))
sm = difflib.SequenceMatcher(None, a, b, autojunk=False)
n = 0
for op, i1, i2, j1, j2 in sm.get_opcodes():
    if op != "equal":
        n += 1
        print(op, "| src:", " ".join(a[max(i1-5,0):i2+5])[:300], "\n      | doc:", " ".join(b[max(j1-5,0):j2+5])[:300])
print("differences:", n)
print("embeds:", len(embeds))
for e in embeds: print("  ", e[:110])
# reference numbering: every ordered item number in the export should run 1..N without gaps
nums = [int(m.group(1)) for m in re.finditer(r"^(\d+)\. ", md, re.M)]
refs = md[md.find("## References"):]
rn = [int(m.group(1)) for m in re.finditer(r"^(\d+)\. ", refs, re.M)]
print("reference items:", len(rn), "first", rn[:3], "last", rn[-3:], "consecutive:", rn == list(range(1, len(rn) + 1)))
