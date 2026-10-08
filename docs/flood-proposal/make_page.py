"""Build the unlisted proposal page, openstudy.id/flood-proposal/, from sections_flood.json.

    python3 docs/flood-proposal/build_flood.py    # proposal text -> sections_flood.json (numbered citations)
    python3 docs/flood-proposal/make_page.py      # sections_flood.json -> openstudy/public/flood-proposal/index.html

Writes one self-contained HTML file in the form of the fire-haze proposal page: the site's palette and
fonts, the six figures as inline SVG, citations linked to the reference list, a contents list, `noindex`
so search engines leave it out, and a print style that turns the page light. Figure 1 comes from
fig_integration.py; Figures 2 to 5 are converted from the same widget code the proposal doc shows (fig_*.json, written by the fig_*.py generators), so their
words and layout match the doc; Figure 6 is drawn here from fig_plan24's rows. The page is not linked from
the homepage and is not in the assistant's index (it indexes .astro pages only).
"""
import html, json, os, re, sys
from datetime import date

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from fig_plan24 import ROWS as PLAN_ROWS, TITLE as PLAN_TITLE, SUBTITLE as PLAN_SUBTITLE  # noqa: E402

OUT = os.path.join(HERE, "..", "..", "openstudy", "public", "flood-proposal", "index.html")
TITLE = "ASEAN Flood Early Warning and Prevention"
LEAD = ("A proposal to join the scattered pieces of flood early warning in Southeast Asia into one system: forecasts "
        "from the season ahead to the hours before a flood, a satellite watch of the rivers and forests that shape floods, "
        "and checked guidance for the forecasters who issue the warnings.")
DATED = "8 October 2026"
CAPTIONS = {
    "1": "Today the pieces of flood early warning are scattered; the project joins them in one system.",
    "2": "Framework: how rain becomes harm, and where the system forecasts and watches.",
    "3": "The AI ecosystem: machine learning forecasts and watches; AI agents check, explain and deliver; people decide.",
    "4": "From draft to release: four safeguards, the last the agency’s own forecaster.",
    "5": "The forecast chain and the river and forest watch: what each model forecasts, the data it uses, and how it is scored.",
    "6": "Work plan, April 2027 to March 2029, with the mid-term review on 1 April 2028 as the go-or-stop point.",
}


# ── inline markdown ──────────────────────────────────────────────────────────────────────
def inline(s):
    s = html.escape(s, quote=False)
    s = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", s)
    s = re.sub(r"(?<![\w*])\*(?!\s)(.+?)(?<!\s)\*(?![\w*])", r"<em>\1</em>", s)
    def cite(m):
        nums = [n.strip() for n in m.group(1).split(",")]
        return "[" + ", ".join(f'<a class="cite" href="#ref-{n}">{n}</a>' for n in nums) + "]"
    return re.sub(r"\[(\d+(?:,\s*\d+)*)\]", cite, s)


def slug(t):
    return re.sub(r"[^a-z0-9]+", "-", t.lower()).strip("-")


def md(text, headings, placed):
    """The markdown the proposal uses: ##/### headings, paragraphs, - and 1. lists (one nested level,
    4 spaces), pipe tables, and @@FIGn@@ on a line of its own where the doc embeds figure n."""
    out, lines, i = [], text.split("\n"), 0
    while i < len(lines):
        ln = lines[i]
        if not ln.strip():
            i += 1; continue
        fig = re.fullmatch(r"@@FIG(\d)@@", ln.strip())
        if fig:
            n = fig.group(1)
            out.append(figure(FIGS[n](), n, CAPTIONS[n])); placed.add(n); i += 1; continue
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
            tag = "ol" if re.match(r"^\d+\. ", ln) else "ul"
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
        while i < len(lines) and lines[i].strip() and not re.match(r"^(#{2,3} |\||- |\d+\. |@@FIG)", lines[i]):
            para.append(lines[i]); i += 1
        out.append(f"<p>{inline(' '.join(para))}</p>")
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
        body = re.sub(r"https?://[^\s;]+", link, html.escape(body, quote=False))
        items.append(f'<li id="ref-{n}">{body}</li>')
    return '<h2 id="references">References</h2>\n<ol class="refs">' + "".join(items) + "</ol>"


# ── figures 2 to 5: the doc's widget code, converted to plain SVG ────────────────────────
# Colours become the page's CSS variables, so its theme and print style recolour the figures.
COLOUR = {"edge": "var(--fig-edge)", "grid": "var(--grid)", "tint": "var(--ground)", "agent": "var(--accent)",
          "human": "var(--locus)", "ink": "var(--ink)", "quiet": "var(--muted)", "accent": "var(--accent)",
          "watch": "var(--watch)"}
ATTR = {"fontSize": "font-size", "fontWeight": "font-weight", "textAnchor": "text-anchor",
        "letterSpacing": "letter-spacing", "strokeWidth": "stroke-width", "strokeDasharray": "stroke-dasharray",
        "markerEnd": "marker-end", "markerStart": "marker-start", "fillOpacity": "fill-opacity"}


def rect(x, y, w, h, fill, opacity, stroke, width):
    return (f"<rect x='{x}' y='{y}' width='{w}' height='{h}' rx='8' fill='{fill}' fill-opacity='{opacity}' "
            f"stroke='{stroke}' stroke-width='{width}'/>")


def _col_eco(k):
    return COLOUR["agent"] if k == "agent" else COLOUR["edge"] if k == "model" else COLOUR["human"]


def _col_rel(k):
    return COLOUR["agent"] if k == "agent" else COLOUR["human"] if k == "human" else COLOUR["edge"]


# Each figure's box helper, in Python. The JavaScript it mirrors is quoted beside it, and the build
# stops if the widget code no longer contains those words, so a generator change cannot leave the
# page silently behind the doc.
HELPERS = {
    "fig_framework": (
        ["const box = (x, y, h, c) => <rect x={x} y={y} width='128' height={h} rx='8' fill={c ? c : 'none'} "
         "fillOpacity={c ? 0.12 : 1} stroke={c ? c : edge} strokeWidth={c ? 2 : 1.25}/>;"],
        "box", lambda x, y, h, c: rect(x, y, 128, h, COLOUR[c] if c else "none", 0.12 if c else 1,
                                       COLOUR[c] if c else COLOUR["edge"], 2 if c else 1.25)),
    "fig_ecosystem": (
        ["const col = k => k === 'agent' ? agent : k === 'model' ? edge : human;",
         "const node = (x, y, w, k) => <rect x={x} y={y} width={w} height='88' rx='8' fill={k === 'model' ? 'none' : col(k)} "
         "fillOpacity={k === 'model' ? 1 : 0.12} stroke={col(k)} strokeWidth={k === 'gate' ? 2.5 : k === 'model' ? 1.25 : 2}/>;"],
        "node", lambda x, y, w, k: rect(x, y, w, 88, "none" if k == "model" else _col_eco(k), 1 if k == "model" else 0.12,
                                        _col_eco(k), 2.5 if k == "gate" else 1.25 if k == "model" else 2)),
    "fig_release": (
        ["const col = k => k === 'agent' ? agent : k === 'human' ? human : edge;",
         "const step = (y, h, k) => <rect x='200' y={y} width='360' height={h} rx='8' fill={k === 'agent' || k === 'human' ? col(k) : 'none'} "
         "fillOpacity={k === 'agent' || k === 'human' ? 0.12 : 1} stroke={col(k)} strokeWidth={k === 'human' ? 2.5 : k === 'agent' ? 2 : 1.25}/>;"],
        "step", lambda y, h, k: rect(200, y, 360, h, _col_rel(k) if k in ("agent", "human") else "none",
                                     0.12 if k in ("agent", "human") else 1, _col_rel(k),
                                     2.5 if k == "human" else 2 if k == "agent" else 1.25)),
    "fig_methods": (
        ["const box = (x, y) => <rect x={x} y={y} width='160' height='132' rx='8' fill='none' stroke={edge} strokeWidth='1.25'/>;"],
        "box", lambda x, y: rect(x, y, 160, 132, "none", 1, COLOUR["edge"], 1.25)),
}


def _arg(a):
    a = a.strip()
    if re.fullmatch(r"-?\d+", a):
        return int(a)
    if re.fullmatch(r"-?\d+\.\d+", a):
        return float(a)
    if a.startswith("'"):
        return a.strip("'")
    return False if a == "false" else a      # otherwise a colour's name


def widget_svg(name):
    code = json.load(open(os.path.join(HERE, f"{name}.json"), encoding="utf-8"))["code"]
    js, fn_name, fn = HELPERS[name]
    for part in js:
        assert part in code, f"{name}: the widget's helper changed; update HELPERS in make_page.py"
    s = code[code.index("return <svg") + len("return "):code.rindex("</svg>") + len("</svg>")]
    s = re.sub(r"\{" + fn_name + r"\(([^()]*)\)\}", lambda m: fn(*[_arg(a) for a in m.group(1).split(",")]), s)
    s = re.sub(r"=\{(\w+)\}", lambda m: "='" + COLOUR[m.group(1)] + "'", s)
    s = re.sub(r" data-claude-[a-z-]+='[^']*'", "", s)
    for a, b in ATTR.items():
        s = s.replace(f" {a}=", f" {b}=")
    left = re.findall(r".{0,40}[{}].{0,40}", s)
    assert not left, f"{name}: untranslated widget code: {left[:3]}"
    return s.replace("<svg ", "<svg xmlns='http://www.w3.org/2000/svg' "
                     "font-family='IBM Plex Sans, Helvetica Neue, Arial, sans-serif' ", 1)


# ── figure 6: the work plan, drawn from fig_plan24's rows as the doc's timeline draws them ──
EDGE, ACC, INK, QUIET, GRID = (COLOUR[k] for k in ("edge", "accent", "ink", "quiet", "grid"))


def T(x, y, s, size=13, weight=400, fill=INK, anchor="start"):
    return (f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" fill="{fill}" '
            f'text-anchor="{anchor}">{html.escape(s)}</text>')


def plan_svg():
    d = lambda s: date.fromisoformat(s).toordinal()
    lo, hi = d("2027-04-01"), d("2029-04-01")
    X = lambda s: 260 + (d(s) - lo) / (hi - lo) * 440
    mon = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
    def span(a, z):
        if a == z:
            return f"{mon[int(a[5:7]) - 1]} {a[:4]}"
        if a[:4] == z[:4]:
            return f"{mon[int(a[5:7]) - 1]}–{mon[int(z[5:7]) - 1]} {z[:4]}"
        return f"{mon[int(a[5:7]) - 1]} {a[:4]}–{mon[int(z[5:7]) - 1]} {z[:4]}"
    bottom = 120 + 34 * (len(PLAN_ROWS) - 1) + 14
    b = [T(24, 28, PLAN_TITLE, 15, 600), T(24, 48, PLAN_SUBTITLE, 11.5, fill=QUIET)]
    for i in range(9):                                   # quarters, April 2027 to April 2029
        m = 3 + 3 * i
        q = f"{2027 + m // 12}-{m % 12 + 1:02d}-01"
        x = f"{X(q):.1f}"
        b.append(f'<line x1="{x}" x2="{x}" y1="94" y2="{bottom}" stroke="{GRID}"/>')
        if i == 0 or q[5:7] == "01":
            b.append(T(x, 68, q[:4], 11.5, 600, anchor="middle"))
        b.append(T(x, 84, mon[int(q[5:7]) - 1], 11.5, fill=QUIET, anchor="middle"))
    b.append(f'<line x1="260" x2="700" y1="94" y2="94" stroke="{EDGE}" stroke-width="1.25"/>')
    gate = next(r for r in PLAN_ROWS if r[0] == "gate")
    gx = f"{X(gate[1]):.1f}"
    b.append(f'<line x1="{gx}" x2="{gx}" y1="94" y2="{bottom}" stroke="{ACC}" stroke-width="1.25" stroke-dasharray="4 4"/>')
    for k, (key, a, z, side, name) in enumerate(PLAN_ROWS):
        y, go, words = 120 + 34 * k, key == "gate", span(a, z)
        c = ACC if go else EDGE
        x2 = max(260, X(a) - 18 - len(words) * 6.2) if side == "left" else X(a)
        b.append(f'<line x1="260" x2="{x2:.1f}" y1="{y}" y2="{y}" stroke="{GRID}"/>')
        if a == z:
            b.append(f'<path d="M{X(a):.1f} {y - 8}l8 8l-8 8l-8 -8z" fill="{c}"/>')
        else:
            b.append(f'<rect x="{X(a):.1f}" y="{y - 7}" width="{X(z) - X(a):.1f}" height="14" rx="7" fill="{c}" '
                     f'fill-opacity="0.18" stroke="{c}" stroke-width="1.25"/>')
        lx, anchor = ((X(a) - 10, "end") if side == "left" else ((X(a) + X(z)) / 2, "middle") if side == "inside"
                      else (X(z) + 14, "start"))
        b.append(T(f"{lx:.1f}", y + 4, words, 11.5, 600 if go else 400, INK if go else QUIET, anchor))
        b.append(T(24, y + 4, name, 13, 600 if go else 400))
    return (f'<svg viewBox="0 0 760 {bottom + 32}" role="img" aria-label="{html.escape(PLAN_TITLE)}" '
            f'xmlns="http://www.w3.org/2000/svg" font-family="IBM Plex Sans, Helvetica Neue, Arial, sans-serif">'
            + "".join(b) + "</svg>")


def figure(svg_, n, caption):
    return f'<figure id="figure-{n}">{svg_}<figcaption><strong>Figure {n}.</strong> {html.escape(caption)}</figcaption></figure>'


# Figure 1 is drawn by fig_integration.py, which writes the doc's widget and this SVG from the same shapes
FIGS = {"1": lambda: open(os.path.join(HERE, "fig_integration_flood.svg"), encoding="utf-8").read(),
        "2": lambda: widget_svg("fig_framework"), "3": lambda: widget_svg("fig_ecosystem"),
        "4": lambda: widget_svg("fig_release"), "5": lambda: widget_svg("fig_methods"), "6": plan_svg}

CSS = """
:root{--ground:#0A0E0D;--panel:#121918;--ink:#E8EFEC;--muted:#9BAAA5;--faint:#73847F;--accent:#4FD8C0;
--rule:#1E2926;--grid:#2C3A36;--fig-edge:#73847F;--locus:#FFC857;--watch:#FF8C69;
--serif:"Newsreader",Georgia,"Times New Roman",serif;--sans:"IBM Plex Sans","Helvetica Neue",Arial,sans-serif;color-scheme:dark}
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
--fig-edge:#666;--locus:#8A6100;--watch:#B4532A;color-scheme:light}
body{font-size:11pt}
.wrap{max-width:none;padding:0}
nav.toc,.site{display:none}
h2{break-after:avoid}
figure,table,tr{break-inside:avoid}
a{color:var(--ink);text-decoration:none}
}
"""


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


def build():
    sections = json.load(open(os.path.join(HERE, "sections_flood.json"), encoding="utf-8"))
    headings, placed, parts = [], set(), []
    for name, text in sections:
        if name != "references":
            parts.append(md(text, headings, placed))
    assert placed == set(FIGS), f"figures not placed: {set(FIGS) - placed}"
    parts.append(references(dict(sections)["references"]))
    headings.append(("references", "References"))
    toc = "".join(f'<li><a href="#{h}">{inline(t)}</a></li>' for h, t in headings)
    page = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex, nofollow">
<title>{TITLE}</title>
<meta name="description" content="A proposal for tested flood forecasts and a satellite watch of rivers and forests in Southeast Asia, with AI agents that check and deliver them to agency forecasters. Draft for discussion.">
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
<h1>{TITLE}</h1>
<p class="lead">{inline(LEAD)}</p>
<p class="meta">Draft for discussion · {DATED}<a class="deck-link" href="slides/" target="_blank" rel="noopener">View the slides &#x2197;</a></p>
<nav class="toc" aria-label="Contents"><span class="label">Contents</span><ul>{toc}</ul></nav>
{chr(10).join(parts)}
</main>
</div>
{TOTOP}
{ASK}
</body>
</html>
"""
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    open(OUT, "w", encoding="utf-8").write(page)
    cites = sorted({int(n) for n in re.findall(r'href="#ref-(\d+)"', page)})
    refs = sorted({int(n) for n in re.findall(r'id="ref-(\d+)"', page)})
    print("bytes", len(page.encode()), "| citations linked:", len(cites), "| references:", len(refs),
          "| cited but missing:", sorted(set(cites) - set(refs)), "| listed but never cited:", sorted(set(refs) - set(cites)))
    print("sections:", [h for h, _ in headings])


if __name__ == "__main__":
    build()
