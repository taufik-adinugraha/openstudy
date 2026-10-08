"""Build the unlisted proposal page, openstudy.id/fire-haze-proposal/, from sections_v4.json.

    python3 docs/karhutla-proposal/build_v4.py     # proposal text -> sections_v4.json (numbered citations)
    python3 docs/karhutla-proposal/make_page.py    # sections_v4.json -> openstudy/public/fire-haze-proposal/index.html

(build_v4.py reads apa.json and writes sections_v4.json in the working directory, so run it from this folder.)

Writes one self-contained HTML file: the site's palette and fonts, the three figures as inline SVG
(redrawn from the proposal doc's figures, same words and layout), citations linked to the reference
list, a contents list, `noindex` so search engines leave it out, and a print style that turns the page
light. The page is not linked from the homepage and is not in the assistant's index (it indexes .astro
pages only).
"""
import html, json, os, re, sys
from datetime import date
from ecosystem_svg import ecosystem_svg, release_svg

HERE = os.path.dirname(os.path.abspath(__file__))
SEC = dict(json.load(open(os.path.join(HERE, "sections_v4.json"), encoding="utf-8")))
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(
    HERE, "..", "..", "openstudy", "public", "fire-haze-proposal", "index.html")

# ── inline markdown ──────────────────────────────────────────────────────────────────────
def inline(s):
    s = html.escape(s, quote=False)
    s = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", s)
    s = re.sub(r"(?<![\w*])\*(?!\s)(.+?)(?<!\s)\*(?![\w*])", r"<em>\1</em>", s)
    def cite(m):
        nums = [n.strip() for n in m.group(1).split(",")]
        return "[" + ", ".join(f'<a class="cite" href="#ref-{n}">{n}</a>' for n in nums) + "]"
    s = re.sub(r"\[(\d+(?:,\s*\d+)*)\]", cite, s)
    return s

def slug(t):
    return re.sub(r"[^a-z0-9]+", "-", t.lower()).strip("-")

def md(text, headings):
    """The markdown the proposal uses: ##/### headings, paragraphs, - and 1. lists (one nested
    level, 4 spaces), and pipe tables."""
    out, lines, i = [], text.split("\n"), 0
    while i < len(lines):
        ln = lines[i]
        if not ln.strip():
            i += 1; continue
        m = re.match(r"^(#{2,3}) (.+)$", ln)
        if m:
            level, title = len(m.group(1)), m.group(2)
            hid = slug(title)
            if level == 2:
                headings.append((hid, title))
            out.append(f'<h{level} id="{hid}">{inline(title)}</h{level}>'); i += 1; continue
        if ln.startswith("|"):
            rows = []
            while i < len(lines) and lines[i].startswith("|"):
                rows.append([c.strip() for c in lines[i].strip().strip("|").split("|")]); i += 1
            head, body = rows[0], rows[2:]
            # each cell carries its column's name, so a phone can show a row as a card
            labels = [html.escape(c.replace("*", "")) for c in head]
            t = ['<div class="table-wrap"><table><thead><tr>']
            t += [f"<th>{inline(c)}</th>" for c in head] + ["</tr></thead><tbody>"]
            for r in body:
                t += ["<tr>"] + [f'<td data-label="{labels[j]}">{inline(c)}</td>' for j, c in enumerate(r)] + ["</tr>"]
            t.append("</tbody></table></div>")
            out.append("".join(t)); continue
        if re.match(r"^(- |\d+\. )", ln):
            ordered = bool(re.match(r"^\d+\. ", ln))
            tag = "ol" if ordered else "ul"
            items = []
            while i < len(lines) and (re.match(r"^(- |\d+\. )", lines[i]) or lines[i].startswith("    ")):
                cur = lines[i]
                if cur.startswith("    "):
                    items[-1][1].append(re.sub(r"^\s+- ", "", cur))
                else:
                    items.append([re.sub(r"^(- |\d+\. )", "", cur), []])
                i += 1
            t = [f"<{tag}>"]
            for text_, subs in items:
                sub = ("<ul>" + "".join(f"<li>{inline(s)}</li>" for s in subs) + "</ul>") if subs else ""
                t.append(f"<li>{inline(text_)}{sub}</li>")
            t.append(f"</{tag}>")
            out.append("".join(t)); continue
        para = [ln]; i += 1
        while i < len(lines) and lines[i].strip() and not re.match(r"^(#{2,3} |\||- |\d+\. )", lines[i]):
            para.append(lines[i]); i += 1
        out.append(f"<p>{inline(' '.join(para))}</p>")
        # a figure goes right after the paragraph that first mentions it, as in the doc
        for n in re.findall(r"Figure (\d)", " ".join(para)):
            if n in FIGS and n not in PLACED:
                PLACED.add(n)
                out.append(FIGS[n]())
    return "\n".join(out)

def link(m):
    """A URL in a reference, minus the sentence's closing full stop or comma (and an unmatched ')')."""
    url, tail = m.group(0), ""
    while url[-1] in ".," or (url[-1] == ")" and url.count("(") < url.count(")")):
        url, tail = url[:-1], url[-1] + tail
    return f'<a href="{url}">{url}</a>{tail}'

def references(text):
    items = []
    for ln in text.split("\n"):
        m = re.match(r"^(\d+)\. (.+)$", ln)
        if not m:
            continue
        n, body = m.groups()
        body = html.escape(body, quote=False)
        body = re.sub(r"https?://[^\s;]+", link, body)
        items.append(f'<li id="ref-{n}">{body}</li>')
    return '<h2 id="references">References</h2>\n<ol class="refs">' + "".join(items) + "</ol>"

# ── figures (inline SVG in the site's colours, via CSS variables so print can recolour) ──
EDGE, ACC, INK, QUIET = "var(--fig-edge)", "var(--accent)", "var(--ink)", "var(--muted)"
def T(x, y, s, size=13, weight=400, fill=INK, anchor="start"):
    return (f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" fill="{fill}" '
            f'text-anchor="{anchor}">{html.escape(s)}</text>')
def box(x, y, w, h, hot=False):
    if hot:
        return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" fill="{ACC}" fill-opacity="0.12" '
                f'stroke="{ACC}" stroke-width="2"/>')
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" fill="none" stroke="{EDGE}" stroke-width="1.25"/>'
def arrow(d, mid):
    return f'<path d="{d}" fill="none" stroke="{EDGE}" stroke-width="1.25" marker-end="url(#{mid})"/>'
def marker(mid):
    return (f'<defs><marker id="{mid}" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" '
            f'orient="auto-start-reverse"><path d="M0 0L10 5L0 10z" fill="{EDGE}"/></marker></defs>')
def svg(w, h, label, body):
    return (f'<svg viewBox="0 0 {w} {h}" role="img" aria-label="{html.escape(label)}" '
            f'xmlns="http://www.w3.org/2000/svg" font-family="IBM Plex Sans, Helvetica Neue, Arial, sans-serif">{body}</svg>')

def fig1():
    b = [marker("f1a"), T(24, 34, "Early warning acts on three links before fire becomes harm", 15, 600),
         T(24, 54, "Top: how fire becomes harm. Middle: what the system forecasts. Bottom: the decisions it supports", 11.5, fill=QUIET),
         T(24, 86, "How fire becomes harm", 13, 600)]
    chain = [("Ready to burn", ["Dry weather,", "El Niño,", "drained peat"]),
             ("Fire", ["People light", "fires to clear", "land"]),
             ("Smoke", ["Wind carries", "it across", "borders"]),
             ("Exposure", ["Towns, schools", "and clinics", "breathe it"]),
             ("Harm", ["Illness, early", "deaths, lost", "income"])]
    for k, (name, lines) in enumerate(chain):
        x = 24 + k * 146
        b += [box(x, 96, 128, 88), T(x + 12, 120, name, 13, 600)]
        b += [T(x + 12, 136 + 16 * j, s, 11.5, fill=QUIET) for j, s in enumerate(lines)]
    for x in (152, 298, 444, 590):
        b.append(arrow(f"M{x} 140H{x + 16}", "f1a"))
    fc = [(24, 128, "Peat dryness", ["How dry each", "peat area is"]),
          (170, 128, "Chance of fire", ["For each square,", "1 to 3 days ahead"]),
          (316, 274, "Smoke reach", ["Cities and towns likely to get smoke,", "from fires now and fires expected"])]
    for x, w, name, lines in fc:
        b += [box(x, 232, w, 72, hot=True), T(x + 12, 256, name, 13, 600)]
        b += [T(x + 12, 272 + 16 * j, s, 11.5) for j, s in enumerate(lines)]
    for x in (88, 234, 380, 526):
        b.append(arrow(f"M{x} 232V188", "f1a"))
    b += [T(608, 262, "What the system", 13, 600), T(608, 278, "forecasts", 13, 600)]
    dc = [(24, 128, "Re-wet peat", ["Block canals in", "the driest areas"]),
          (170, 128, "Move crews", ["Send crews and", "aircraft early"]),
          (316, 274, "Warn people", ["Schools and clinics prepare", "before the smoke arrives"])]
    for x, w, name, lines in dc:
        b += [box(x, 352, w, 72), T(x + 12, 376, name, 13, 600)]
        b += [T(x + 12, 392 + 16 * j, s, 11.5, fill=QUIET) for j, s in enumerate(lines)]
    for x in (88, 234, 453):
        b.append(arrow(f"M{x} 304V348", "f1a"))
    b += [T(608, 382, "Decisions it", 13, 600), T(608, 398, "supports", 13, 600)]
    return svg(760, 450, "Early warning acts on three links before fire becomes harm", "".join(b))

def fig2():
    steps = [("1. Collect", "Fire detections, weather, rain, soil and air data"),
             ("2. Check and clean", "Data steward: holds bad data back, removes false fires"),
             ("3. Build warning signs", "For each area and day: nearby fires, dryness, fuel"),
             ("4. Forecast", "Machine learning: chance of fire 1 to 3 days ahead"),
             ("5. Add peat and smoke", "Peat-dryness map; cities likely to get smoke"),
             ("6. Brief and audit", "Analyst drafts; auditors challenge; flags go to a person"),
             ("7. Deliver", "Alert agent to each staff member; Q&A assistant"),
             ("8. Score and report", "Daily scores; weekly, monthly and season reports")]
    b = [marker("f2a"), T(24, 34, "Each day, AI agents check, audit and deliver every forecast", 15, 600),
         T(24, 54, "The daily pipeline. Steps in colour are done by AI agents; every forecast is scored", 11.5, fill=QUIET)]
    for k, (name, line) in enumerate(steps):
        y = 72 + 72 * k
        hot = k in (1, 5, 6, 7)
        b += [box(200, y, 360, 52, hot), T(216, y + 21, name, 13, 600), T(216, y + 39, line, 11.5, fill=INK if hot else QUIET)]
        if k < 7:
            b.append(arrow(f"M380 {y + 52}V{y + 70}", "f2a"))
    b.append(arrow("M200 602H150V314H198", "f2a"))
    b.append(T(142, 462, "retrain each year", 11.5, fill=QUIET, anchor="end"))
    return svg(760, 652, "Each day, AI agents check, audit and deliver every forecast", "".join(b))

def fig3():
    rows = [("Set-up and targets", "2027-04-01", "2027-05-31", "right"),
            ("Build AI agents", "2027-04-01", "2028-01-31", "inside"),
            ("Southern ASEAN, trial season", "2027-06-01", "2027-10-31", "right"),
            ("Build: Mekong fire forecast", "2027-07-01", "2027-12-31", "right"),
            ("Build and test: peat, smoke", "2027-07-01", "2028-02-29", "inside"),
            ("Mekong region, trial", "2028-01-01", "2028-03-31", "left"),
            ("Checkpoint: go or stop", "2028-03-31", "2028-03-31", "left"),
            ("Handover and final report", "2028-02-01", "2028-03-31", "left")]
    d = lambda s: date.fromisoformat(s).toordinal()
    lo, hi = d("2027-04-01"), d("2028-04-01")
    X = lambda s: 260 + (d(s) - lo) / (hi - lo) * 440
    mon = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
    def span(a, z):
        if a == z:
            return f"{mon[int(a[5:7]) - 1]} {a[:4]}"
        if a[:4] == z[:4]:
            return f"{mon[int(a[5:7]) - 1]}–{mon[int(z[5:7]) - 1]} {z[:4]}"
        return f"{mon[int(a[5:7]) - 1]} {a[:4]}–{mon[int(z[5:7]) - 1]} {z[:4]}"
    bottom = 120 + 34 * (len(rows) - 1) + 14
    b = [T(24, 28, "Every forecast is trialled first; a checkpoint decides whether it goes live", 15, 600),
         T(24, 48, "First phase, by month: April 2027 to March 2028", 11.5, fill=QUIET)]
    for k in range(13):
        m = 3 + k
        q = f"{2027 + m // 12}-{m % 12 + 1:02d}-01"
        x = X(q)
        b.append(f'<line x1="{x:.1f}" x2="{x:.1f}" y1="94" y2="{bottom}" stroke="var(--grid)"/>')
        if k == 0 or q[5:7] == "01":
            b.append(T(f"{x:.1f}", 68, q[:4], 11.5, 600, anchor="middle"))
        b.append(T(f"{x:.1f}", 84, mon[int(q[5:7]) - 1], 11.5, fill=QUIET, anchor="middle"))
    b.append(f'<line x1="260" x2="700" y1="94" y2="94" stroke="{EDGE}" stroke-width="1.25"/>')
    gx = X("2028-03-31")
    b.append(f'<line x1="{gx:.1f}" x2="{gx:.1f}" y1="94" y2="{bottom}" stroke="{ACC}" stroke-width="1.25" stroke-dasharray="4 4"/>')
    for k, (name, a, z, side) in enumerate(rows):
        y = 120 + 34 * k
        gate = a == z
        b.append(f'<line x1="260" x2="{(X(a) - 92 if side == "left" else X(a)):.1f}" y1="{y}" y2="{y}" stroke="var(--grid)"/>')
        if gate:
            b.append(f'<path d="M{X(a):.1f} {y - 8}l8 8l-8 8l-8 -8z" fill="{ACC}"/>')
        else:
            b.append(f'<rect x="{X(a):.1f}" y="{y - 7}" width="{X(z) - X(a):.1f}" height="14" rx="7" fill="{EDGE}" '
                     f'fill-opacity="0.18" stroke="{EDGE}" stroke-width="1.25"/>')
        if side == "left":
            lx, ly, anc = X(a) - 10, y + 4, "end"
        elif side == "below":
            lx, ly, anc = (X(a) + X(z)) / 2, y + 22, "middle"
        elif side == "inside":
            lx, ly, anc = (X(a) + X(z)) / 2, y + 4, "middle"
        else:
            lx, ly, anc = X(z) + 14, y + 4, "start"
        b.append(T(f"{lx:.1f}", ly, span(a, z), 11.5, 600 if gate else 400, INK if gate else QUIET, anc))
        b.append(T(24, y + 4, name, 13, 600 if gate else 400))
    return svg(760, bottom + 32, "Every forecast is trialled first; a checkpoint decides whether it goes live", "".join(b))

def figure(svg_, n, caption):
    return f'<figure id="figure-{n}">{svg_}<figcaption><strong>Figure {n}.</strong> {html.escape(caption)}</figcaption></figure>'

TOTOP = """<button type="button" class="totop" aria-label="Back to top"><span aria-hidden="true">&uarr;</span> Top</button>
<script>
const totop = document.querySelector(".totop");
if (totop) {
  const sync = () => { if (window.scrollY > 600) totop.setAttribute("data-show", ""); else totop.removeAttribute("data-show"); };
  addEventListener("scroll", sync, { passive: true });
  sync();
  totop.addEventListener("click", () => {
    const reduce = matchMedia("(prefers-reduced-motion: reduce)").matches;
    window.scrollTo({ top: 0, behavior: reduce ? "auto" : "smooth" });
  });
}
</script>"""

# The site assistant: one script that adds its own button and panel (openstudy/public/assistant.js).
# It answers from this proposal and its slides, which ops/assistant keeps in its corpus and
# out of the site map, so the assistant on other pages never offers this unlisted page.
ASK = '<script src="/assistant.js" defer></script>'

# ── assemble ─────────────────────────────────────────────────────────────────────────────
FIGS = {"1": lambda: figure(open(os.path.join(HERE, "fig_integration_fire.svg"), encoding="utf-8").read(), 1,
                            "Today the pieces of fire and haze early warning are scattered; the project joins them in one system."),
        "2": lambda: figure(fig1(), 2, "Framework: how fire becomes harm, and the three links the system forecasts."),
        "3": lambda: figure(ecosystem_svg(title=True, uid="fig2eco"), 3,
                            "The AI ecosystem: machine-learning forecasts, seven AI parts and the humans who decide, around one shared record."),
        "4": lambda: figure(release_svg(title=True, uid="fig3rel"), 4,
                            "From draft to release: four safeguards, the last a person who is accountable."),
        "5": lambda: figure(fig2(), 5, "The daily pipeline, from satellite data to scored, delivered forecasts."),
        "6": lambda: figure(fig3(), 6, "Work plan for the first phase, April 2027 to March 2028.")}
PLACED = set()
headings = []
parts = []
order = [k for k in SEC if k not in ("lead", "references")]   # the sections, in the proposal's order
for key in order:
    parts.append(md(SEC[key], headings))
assert PLACED == set(FIGS), f"figures never mentioned in the text: {set(FIGS) - PLACED}"
parts.append(references(SEC["references"]))
headings.append(("references", "References"))
lead = re.sub(r"^\*(.+)\*$", r"\1", SEC["lead"].strip())

toc = "".join(f'<li><a href="#{h}">{inline(t)}</a></li>' for h, t in headings)

CSS = """
:root{--ground:#0A0E0D;--panel:#121918;--ink:#E8EFEC;--muted:#9BAAA5;--faint:#73847F;--accent:#4FD8C0;
--rule:#1E2926;--grid:#2C3A36;--fig-edge:#73847F;--locus:#FFC857;--serif:"Newsreader",Georgia,"Times New Roman",serif;
--sans:"IBM Plex Sans","Helvetica Neue",Arial,sans-serif;color-scheme:dark}
*{box-sizing:border-box}
html{scroll-behavior:smooth}
@media (prefers-reduced-motion:reduce){html{scroll-behavior:auto}}
body{margin:0;background:var(--ground);color:var(--ink);font-family:var(--serif);font-size:17px;line-height:1.62;
-webkit-font-smoothing:antialiased}
.wrap{max-width:60rem;margin:0 auto;padding:1.5rem 1rem 4rem}
.site{font-family:var(--sans);font-size:.85rem;letter-spacing:.04em}
.site a{color:var(--accent);text-decoration:none}
.site a:focus-visible,a:focus-visible{outline:2px solid var(--accent);outline-offset:2px}
h1{font-family:var(--serif);font-weight:600;font-size:clamp(1.9rem,4.6vw,2.6rem);line-height:1.15;margin:1.6rem 0 .5rem;
text-wrap:balance}
.lead{color:var(--muted);font-style:italic;margin:0 0 .4rem;max-width:66ch}
.meta{font-family:var(--sans);font-size:.85rem;color:var(--muted);margin:0 0 1.8rem}
h2{font-family:var(--sans);font-weight:600;font-size:1.3rem;line-height:1.3;margin:2.8rem 0 .8rem;padding-top:.6rem;
border-top:1px solid var(--rule);text-wrap:balance}
h3{font-family:var(--sans);font-weight:600;font-size:1.06rem;margin:1.9rem 0 .5rem}
p,li{max-width:66ch}
strong{font-weight:600}
a{color:var(--accent)}
a.cite{text-decoration:none}
a.cite:hover{text-decoration:underline}
ul,ol{padding-left:1.3rem}
li{margin:.3rem 0}
li::marker{color:var(--faint)}
nav.toc{font-family:var(--sans);font-size:.92rem;background:var(--panel);border:1px solid var(--rule);border-radius:8px;
padding:.9rem 1.2rem;margin:1.5rem 0}
nav.toc ul{margin:.4rem 0 0;padding:0;list-style:none;columns:2;column-gap:2rem}
nav.toc li{margin:0;padding:.18rem 0;break-inside:avoid}
nav.toc a{color:var(--ink);text-decoration:none}
nav.toc a:hover{color:var(--accent)}
nav.toc .label{color:var(--muted);font-size:.8rem;letter-spacing:.06em;text-transform:uppercase}
.table-wrap{overflow-x:auto;margin:1rem 0 1.4rem;border:1px solid var(--rule);border-radius:8px}
table{border-collapse:collapse;width:100%;font-family:var(--sans);font-size:.88rem;line-height:1.45}
th,td{text-align:left;vertical-align:top;padding:.55rem .7rem;border-bottom:1px solid var(--rule)}
th{background:var(--panel);color:var(--muted);font-weight:600}
tr:last-child td{border-bottom:none}
td{min-width:9rem}
figure{max-width:52rem;margin:1.6rem 0;padding:1rem;background:var(--panel);border:1px solid var(--rule);border-radius:8px}
figure svg{display:block;width:100%;height:auto}
figcaption{font-family:var(--sans);font-size:.85rem;color:var(--muted);margin-top:.6rem}
ol.refs{font-family:var(--sans);font-size:.82rem;line-height:1.5;color:var(--muted);padding-left:2.2rem}
ol.refs li{max-width:none;margin:.35rem 0;word-break:break-word}
ol.refs li:target{color:var(--ink);background:var(--panel);outline:1px solid var(--accent);border-radius:4px}
@media (max-width:640px){body{font-size:16px}nav.toc ul{columns:1}
.table-wrap{border:none;border-radius:0;overflow:visible}
.table-wrap table,.table-wrap tbody,.table-wrap tr,.table-wrap td{display:block}
.table-wrap thead{display:none}
.table-wrap tr{border:1px solid var(--rule);border-radius:8px;margin:0 0 .7rem;padding:.35rem 0}
.table-wrap td{border:none;min-width:0;padding:.3rem .85rem}
.table-wrap td:first-child{font-weight:600}
.table-wrap td:not(:first-child)::before{content:attr(data-label);display:block;font-size:.7rem;font-weight:600;letter-spacing:.06em;text-transform:uppercase;color:var(--faint)}}
/* back to top: the same button, ring and behaviour as the rest of openstudy.id (openstudy/src/styles/tokens.css) */
.totop{position:fixed;right:1rem;bottom:1rem;z-index:80;display:inline-flex;align-items:center;gap:.35rem;padding:.5rem .75rem;
border:1px solid var(--accent);background:color-mix(in srgb,var(--ground) 86%,transparent);-webkit-backdrop-filter:blur(6px);backdrop-filter:blur(6px);
color:var(--accent);font-family:var(--sans);font-size:.68rem;font-weight:600;letter-spacing:.1em;text-transform:uppercase;cursor:pointer;
box-shadow:0 0 22px color-mix(in srgb,var(--accent) 14%,transparent);opacity:0;transform:translateY(8px);pointer-events:none;
transition:opacity .2s ease,transform .2s ease,background .2s ease,color .2s ease;isolation:isolate}
.totop[data-show]{opacity:1;transform:none;pointer-events:auto}
.totop:hover,.totop:focus-visible{background:var(--accent);color:var(--ground)}
.totop:focus-visible{outline:2px solid var(--accent);outline-offset:2px}
@property --laser{syntax:"<angle>";initial-value:0deg;inherits:false}
.totop::after{content:"";position:absolute;inset:-1px;border-radius:inherit;padding:1px;pointer-events:none;
background:conic-gradient(from var(--laser),transparent 0deg 290deg,var(--accent) 332deg,transparent 360deg);
-webkit-mask:linear-gradient(#000 0 0) content-box,linear-gradient(#000 0 0);-webkit-mask-composite:xor;
mask:linear-gradient(#000 0 0) content-box,linear-gradient(#000 0 0);mask-composite:exclude;animation:laser 2.9s linear infinite}
@keyframes laser{to{--laser:360deg}}
@media (prefers-reduced-motion:reduce){.totop{transition:none}.totop::after{display:none}}
@media print{.totop{display:none!important}}
/* link to the slide version, opened in a new tab */
.deck-link{display:inline-block;margin-left:.8rem;padding:.18rem .6rem;border:1px solid var(--accent);border-radius:2px;color:var(--accent);
font-family:var(--sans);font-size:.72rem;font-weight:600;letter-spacing:.08em;text-transform:uppercase;text-decoration:none;vertical-align:1px}
.deck-link:hover,.deck-link:focus-visible{background:var(--accent);color:var(--ground)}
@media print{.deck-link{display:none}}
@media print{
:root{--ground:#fff;--panel:#f4f6f5;--ink:#111;--muted:#444;--faint:#777;--accent:#0b7a68;--rule:#ccc;--grid:#ddd;
--fig-edge:#666;--locus:#8A6100;color-scheme:light}
body{font-size:11pt}
.wrap{max-width:none;padding:0}
nav.toc,.site{display:none}
h2{break-after:avoid}
figure,table,tr{break-inside:avoid}
a{color:var(--ink);text-decoration:none}
}
"""

page = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex, nofollow">
<title>ASEAN Fire and Haze Early Warning</title>
<meta name="description" content="A proposal for tested, AI-based forecasts of fire, peat dryness and smoke in Southeast Asia. Draft for discussion.">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Newsreader:ital,opsz,wght@0,6..72,400;0,6..72,500;0,6..72,600;1,6..72,400&family=IBM+Plex+Sans:wght@400;500;600&display=swap">
<style>{CSS}</style>
</head>
<body>
<div class="wrap">
<header class="site"><a href="/">openstudy.id</a></header>
<main>
<h1>ASEAN Fire and Haze Early Warning</h1>
<p class="lead">{inline(lead)}</p>
<p class="meta">Draft for discussion · 8 October 2026<a class="deck-link" href="slides/" target="_blank" rel="noopener">View the slides &#x2197;</a></p>
<nav class="toc" aria-label="Contents"><span class="label">Contents</span><ul>{toc}</ul></nav>
{chr(10).join(parts)}
</main>
</div>
{TOTOP}
{ASK}
</body>
</html>
"""
open(OUT, "w", encoding="utf-8").write(page)
cites = sorted({int(n) for n in re.findall(r'href="#ref-(\d+)"', page)})
refs = sorted({int(n) for n in re.findall(r'id="ref-(\d+)"', page)})
print("bytes", len(page.encode()), "| citations linked:", len(cites), "| references:", len(refs),
      "| cited but missing:", sorted(set(cites) - set(refs)), "| listed but never cited:", sorted(set(refs) - set(cites)))
print("sections:", [h for h, _ in headings])

# ── the same proposal as plain markdown (proposal.md), for reviewers and for diffs ─────────
# Each figure is written out in words, after the paragraph that first mentions it (as on the page).
FIG_TEXT = {
    "1": "> **Figure 1.** Today the pieces of fire and haze early warning are scattered; the project joins them in one system.\n>\n"
         "> Top, today: six sources, each from a different body (fire alerts from NASA and Himawari; danger ratings from each country; "
         "weather from forecast centres; peat sensors from the peat agency; smoke forecasts from Copernicus; hotspot alerts from an ASEAN "
         "app), each reaching agency staff separately, who piece them together themselves. Bottom, with this project: open sources, and agency records where agreed (peat water levels, reports from the ground), flow into one "
         "shared record (every source in one place, checked as it arrives), one set of forecasts comes from it (chance of fire, peat dryness, "
         "smoke reach, checked by AI agents), and the person on duty receives checked warnings and signs them.",
    "2": "> **Figure 2.** Framework: how fire becomes harm, and the three links the system forecasts.\n>\n"
         "> - How fire becomes harm: Ready to burn (dry weather, El Niño, drained peat) → Fire (people light fires "
         "to clear land) → Smoke (wind carries it across borders) → Exposure (towns, schools and clinics breathe it) "
         "→ Harm (illness, early deaths, lost income).\n"
         "> - What the system forecasts: Peat dryness (how dry each peat area is), pointing to Ready to burn; Chance "
         "of fire (for each square, 1 to 3 days ahead), pointing to Fire; Smoke reach (cities and towns likely to get "
         "smoke, from fires now and fires expected), pointing to Smoke and Exposure.\n"
         "> - Decisions it supports: Re-wet peat (block canals in the driest areas), from Peat dryness; Move crews "
         "(send crews and aircraft early), from Chance of fire; Warn people (schools and clinics prepare before the "
         "smoke arrives), from Smoke reach.",
    "3": "> **Figure 3.** The AI ecosystem: machine-learning forecasts, seven AI parts and the humans who decide, around one shared record.\n>\n"
         "> In daily order: 1 Data steward (AI agent: checks every input; holds bad data back) → 2 Forecast models (machine "
         "learning: chance of fire, peat dryness, smoke reach) → 3 Analyst (AI agent: drafts each province's briefing, with "
         "reasons) → 4 Auditor panel (AI agents: challenge every output and score every forecast) → 5 Alert agent (AI agent: "
         "sends each person their area's warnings) → Agency staff (human: decide and act). 6 Q&A assistant (AI agent: "
         "answers questions from the record, in English) talks with the staff. Person on duty (human: reviews every flag; "
         "signs off anything new). Every part reads and writes one shared record, where every input, forecast, check, "
         "message and answer is logged and flags wait for a person. Each week, month and season: 7 Report writer (AI "
         "agent: weekly, monthly and season reports, built from the record, checked by the auditor panel and signed off "
         "by a person) → Managers and ASEAN bodies (human: plan crews and budgets; track how warnings work).",
    "5": "> **Figure 5.** The daily pipeline, from satellite data to scored, delivered forecasts.\n>\n"
         "> 1 Collect: fire detections, weather, rain, soil and air data → 2 Check and clean (AI agent): the data steward "
         "holds bad data back and removes false fires → 3 Build warning signs: for each area and day, nearby fires, "
         "dryness, fuel → 4 Forecast: machine learning, chance of fire 1 to 3 days ahead → 5 Add peat and smoke: "
         "peat-dryness map; cities likely to get smoke → 6 Brief and audit (AI agents): the analyst drafts, the auditors "
         "challenge, flags go to a person → 7 Deliver (AI agents): the alert agent to each staff member; the Q&A "
         "assistant → 8 Score and report (AI agents): daily scores; weekly, monthly and season reports. A loop marked \"retrain each "
         "year\" runs from step 8 back to step 4.",
    "6": "> **Figure 6.** Work plan for the first phase, April 2027 to March 2028.\n>\n"
         "> Set-up and targets: Apr–May 2027 · Build AI agents: Apr 2027–Jan 2028 · Southern ASEAN, trial season: "
         "Jun–Oct 2027 · Build: Mekong fire forecast: Jul–Dec 2027 · Build and test: peat, smoke: Jul 2027–Feb 2028 · "
         "Mekong region, trial: Jan–Mar 2028 · Checkpoint, go or stop: Mar 2028 · Handover and final report: Feb–Mar 2028.",
    "4": "> **Figure 4.** From draft to release: four safeguards, the last a person who is accountable.\n>\n"
         "> 1 Grounded draft (AI agent): written from the shared record; numbers come from queries → 2 Figure check "
         "(software): every number, date and place must match the record → 3 Auditor panel (4 AI agents): four roles "
         "challenge the draft; doubts become flags → 4 Human gateway (human, accountable): the person on duty reviews the "
         "flags, then signs off or stops the release → Released to staff and managers, with its sources and signer. A draft "
         "that fails a check goes back to be redrafted; a release the person on duty stops does not go out. Every step is "
         "logged, so each release can be traced to its sources and to the person who signed it.",
}
plain, placed = ["# ASEAN Fire and Haze Early Warning", "", SEC["lead"].strip(), ""], set()
for key in order:
    for block in SEC[key].split("\n\n"):
        plain += [block, ""]
        if not re.match(r"^(#|\||- |\d+\. )", block):
            for n in re.findall(r"Figure (\d)", block):
                if n not in placed:
                    placed.add(n)
                    plain += [FIG_TEXT[n], ""]
plain += [SEC["references"], ""]
open(os.path.join(HERE, "proposal.md"), "w", encoding="utf-8").write("\n".join(plain))
