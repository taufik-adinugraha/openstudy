"""Payloads that bring the proposal's Claude Doc (tab "Proposal") in line with sections_v4.json.

    python3 docs/karhutla-proposal/doc_sync.py <out_dir> <blocks.json>

<blocks.json> lists the tab's current top-level blocks (from a full read). Writes, in order:
    00_header.json      the date chip, the lead, and the old body deleted (guarded on the read's revision)
    NN_text.json        the proposal text, appended at the end of the tab in pieces under the 32 KB write limit
    NN_fig<k>.json      a batch: figure k as a widget, and its embed appended where the page shows it
The six figures are the page's own SVG (make_page.py), converted to widget modules: attributes in JSX spelling,
the page's colour variables mapped to the doc's design tokens, an editable text id on every label, and no label
under 10.5 px. The tags that sit on a box's top edge (Figures 3 and 4) have a solid fill on the page; the doc's
tint is see-through, so the lines under each tag are clipped away instead, and each tag is sized for the doc's font.
"""
import json, math, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
OUT, BLOCKS = sys.argv[1], sys.argv[2]
os.makedirs(OUT, exist_ok=True)
SECTIONS = json.load(open(os.path.join(HERE, "sections_v4.json"), encoding="utf-8"))
SEC = dict(SECTIONS)
TAB_FILE, BODY = "24aea0f0-44be", "bea66314-7cfc"
AUTHOR = "u_h4mZLqQCLM6d3BO0IOlbHQ"            # the byline's person, kept as it is
DATE = "2026-10-08"
LIMIT = 26000                                   # characters of markdown per write, under the 32 KB cap

src = open(os.path.join(HERE, "make_page.py"), encoding="utf-8").read().split("\nPLACED = set()", 1)[0]
ns = {"__file__": os.path.join(HERE, "make_page.py"), "__name__": "defs_only"}
cwd, argv = os.getcwd(), sys.argv
os.chdir(HERE); sys.path.insert(0, HERE); sys.argv = ["make_page.py"]
exec(src, ns)
os.chdir(cwd); sys.argv = argv


def tag_width(label):
    """A tag's width in the doc's font: caps at 10.5 px, measured from the doc's own render, plus 8 a side."""
    return math.ceil(sum(9.8 if c in "MW" else 3.6 if c in "I ·" else 7.4 for c in label) + 16)


def knockout(svg, uid):
    """Resize each edge tag for the doc's font and clip every line and box away from under it."""
    holes = []

    def tag(m):
        x, y, stroke, ty, rest, label = float(m[1]), float(m[2]), m[3], m[4], m[5], m[6]
        w = tag_width(label)
        holes.append(f"M{x - 3:g} {y - 2:g}h{w + 6}v20h{-(w + 6)}z")
        return (f'<rect x="{x:g}" y="{y:g}" width="{w}" height="16" rx="8" fill="var(--panel)" stroke="{stroke}" '
                f'stroke-width="1.25"/><text x="{x + w / 2:g}" y="{ty}" font-size="9.5"{rest}>{label}</text>')
    svg = re.sub(r'<rect x="([\d.]+)" y="([\d.]+)" width="[\d.]+" height="16" rx="8" fill="var\(--panel\)" '
                 r'stroke="([^"]+)" stroke-width="1.25"/><text x="[\d.]+" y="([\d.]+)" font-size="9.5"([^>]*)>([^<]+)</text>',
                 tag, svg)
    assert holes, "no edge tags found"
    height = re.search(r'viewBox="0 0 760 (\d+)"', svg)[1]
    defs, body = svg.split("</defs>", 1)
    body = re.sub(r'<(line|path)\b', rf'<\1 clip-path="url(#{uid}-tags)"', body)
    body = re.sub(r'<rect (?=[^>]*rx="1[02]")', f'<rect clip-path="url(#{uid}-tags)" ', body)
    return (f'{defs}<clipPath id="{uid}-tags"><path d="M0 0H760V{height}H0z{"".join(holes)}" clip-rule="evenodd"/>'
            f'</clipPath></defs>{body}')


eco = ns["ecosystem_svg"](title=True, uid="fig2eco")
# the analyst -> auditor arrow ends in the auditor panel's tag once the tag is sized for the doc: move it right
assert eco.count('x1="644" y1="192" x2="644" y2="264"') == 1
eco = eco.replace('x1="644" y1="192" x2="644" y2="264"', 'x1="700" y1="192" x2="700" y2="264"')
SVG = {"1": open(os.path.join(HERE, "fig_integration_fire.svg"), encoding="utf-8").read(), "2": ns["fig1"](),
       "3": knockout(eco, "fig2eco"), "4": knockout(ns["release_svg"](title=True, uid="fig3rel"), "fig3rel"),
       "5": ns["fig2"](), "6": ns["fig3"]()}
CAPTION = {"1": "Today the pieces of fire and haze early warning are scattered; the project joins them in one system",
           "2": "Framework: how fire becomes harm, and the three links the system forecasts",
           "3": "The AI ecosystem: machine-learning forecasts, seven AI parts and the humans who decide, around one shared record",
           "4": "From draft to release: four safeguards, the last a person who is accountable",
           "5": "The daily pipeline, from satellite data to scored, delivered forecasts",
           "6": "Work plan for the first phase, April 2027 to March 2028"}

TOKENS = {"--accent": "var(--cds-chart-categorical-1)", "--locus": "var(--cds-chart-categorical-3)",
          "--ink": "var(--cds-text-primary)", "--muted": "var(--cds-text-secondary)", "--faint": "var(--cds-text-secondary)",
          "--fig-edge": "var(--cds-chart-axis)", "--grid": "var(--cds-chart-grid)",
          "--ground": "var(--cds-chart-reference-tint)", "--panel": "var(--cds-chart-reference-tint)"}
ATTR = {"font-size": "fontSize", "font-weight": "fontWeight", "fill-opacity": "fillOpacity", "letter-spacing": "letterSpacing",
        "marker-end": "markerEnd", "marker-start": "markerStart", "stroke-dasharray": "strokeDasharray",
        "stroke-width": "strokeWidth", "text-anchor": "textAnchor", "stroke-linecap": "strokeLinecap",
        "stroke-linejoin": "strokeLinejoin", "stroke-opacity": "strokeOpacity", "dominant-baseline": "dominantBaseline",
        "clip-path": "clipPath", "clip-rule": "clipRule"}


def slugify(words, used):
    base = re.sub(r"[^a-z0-9]+", "-", words.lower()).strip("-")[:56] or "label"
    s, n = base, 2
    while s in used:
        s = f"{base}-{n}"; n += 1
    used.add(s)
    return s


def to_widget(svg):
    svg = re.sub(r'\s(xmlns|font-family|class)="[^"]*"', "", svg)
    svg = re.sub(r"<svg\b[^>]*>", lambda m: re.sub(r'\s(width|height)="[^"]*"', "", m.group(0)), svg, count=1)
    for var, tok in TOKENS.items():
        svg = svg.replace(f"var({var})", tok)
    left = sorted(set(re.findall(r"var\((--[a-z-]+)\)", svg)) - {t[4:-1] for t in TOKENS.values()})
    assert not [v for v in left if not v.startswith("--cds-")], f"unmapped colours: {left}"
    for a, b in ATTR.items():
        svg = re.sub(rf'(\s){re.escape(a)}="', rf'\1{b}="', svg)
    assert not re.search(r'\s[a-z]+-[a-z-]+="', re.sub(r'\s(aria|data)-[a-z-]+="', " ", svg)), "a hyphenated attribute is left"
    used = set()

    def label(m):
        tag, words = m.group(1), m.group(2)
        if 'fontSize="9.5"' in tag:                      # the small tags: up to the doc's minimum, with tighter spacing
            tag = tag.replace('fontSize="9.5"', 'fontSize="10.5"').replace('letterSpacing="0.6"', 'letterSpacing="0.2"')
        plain = re.sub(r"&[a-z]+;|&#\d+;", " ", words)
        return f'<text data-claude-text-id="{slugify(plain, used)}"{tag[5:]}>{words}</text>'
    svg = re.sub(r"(<text\b[^>]*)>([^<]*)</text>", label, svg)
    assert svg.count("<text") == svg.count("data-claude-text-id"), "a label without an id"
    assert not re.search(r">[^<]*[{}][^<]*<", svg), "a brace in a label"
    sizes = {float(x) for x in re.findall(r'fontSize="([\d.]+)"', svg)}
    assert min(sizes) >= 10.5, sizes
    return "export default () => " + svg.strip() + ";"


# ── the text, in reading order, with each figure after the paragraph that first mentions it (as on the page) ──────
items, buf, placed = [], [], set()
for name, md in SECTIONS:
    if name == "lead":
        continue
    for block in md.split("\n\n"):
        buf.append(block)
        if re.match(r"^(#|\||- |\d+\. )", block):
            continue
        for k in re.findall(r"Figure (\d)", block):
            if k not in placed:
                placed.add(k)
                items.append(("text", "\n\n".join(buf))); buf = []
                items.append(("fig", k))
if buf:
    items.append(("text", "\n\n".join(buf)))
assert placed == set(SVG), placed

# split long text items at block boundaries
pieces = []
for kind, v in items:
    if kind == "fig":
        pieces.append((kind, v)); continue
    cur = []
    for block in v.split("\n\n"):
        if cur and len("\n\n".join(cur + [block])) > LIMIT:
            pieces.append(("text", "\n\n".join(cur))); cur = []
        cur.append(block)
    if cur:
        pieces.append(("text", "\n\n".join(cur)))

# ── payloads ──────────────────────────────────────────────────────────────────────────────────────────
blocks = json.load(open(BLOCKS, encoding="utf-8"))
rev, keep, body = blocks["rev"], blocks["keep"], blocks["body"]
date_id, date_h = keep[1][1], keep[1][2]
lead_id, lead_h = keep[2][1], keep[2][2]
lead = SEC["lead"].strip()
header = {"ops": [
    {"op": "replace", "target": {"kind": "blocks", "ids": [date_id]}, "ifHash": date_h, "ifRev": rev,
     "with": {"as": "markdown", "blocks": {"d": {"type": "date", "value": DATE}, "me": {"type": "mention", "user": AUTHOR}},
              "from": {"kind": "inline", "content": "<?claude block d?> · <?claude block me?>"}}},
    {"op": "replace", "target": {"kind": "blocks", "ids": [lead_id]}, "ifHash": lead_h, "ifRev": rev,
     "with": {"as": "markdown", "from": {"kind": "inline", "content": lead}}},
    {"op": "delete", "target": {"kind": "blocks", "ids": [b[1] for b in body]}, "ifRev": rev}]}
json.dump(header, open(os.path.join(OUT, "00_header.json"), "w", encoding="utf-8"), ensure_ascii=False)
files = ["00_header.json"]
for i, (kind, v) in enumerate(pieces, 1):
    if kind == "text":
        p = {"ops": [{"op": "insert", "target": {"kind": "root"}, "side": "end",
                      "source": {"as": "markdown", "from": {"kind": "inline", "content": v}}}]}
        fn = f"{i:02d}_text.json"
    else:
        p = [{"$lid": "w", "verb": "create", "object": "node", "engine": "widget",
              "payload": {"parent": {"object": "file", "id": TAB_FILE}, "code": to_widget(SVG[v])}},
             {"verb": "update", "ref": {"object": "node", "id": BODY}, "engine": "prose",
              "payload": {"ops": [{"op": "insert", "target": {"kind": "root"}, "side": "end",
                                   "source": {"as": "markdown",
                                              "blocks": {"dia": {"type": "embed", "ref": "node/$lid:w",
                                                                 "caption": f"Figure {v} · {CAPTION[v]}"}},
                                              "from": {"kind": "inline", "content": "<?claude block dia?>"}}}]}}]
        fn = f"{i:02d}_fig{v}.json"
    json.dump(p, open(os.path.join(OUT, fn), "w", encoding="utf-8"), ensure_ascii=False)
    files.append(fn)
for fn in files:
    print(fn, os.path.getsize(os.path.join(OUT, fn)), "bytes")
