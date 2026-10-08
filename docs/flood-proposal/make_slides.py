"""Build the slide version of the flood proposal, openstudy.id/flood-proposal/slides/, from the same sources.

    python3 docs/flood-proposal/build_flood.py    # proposal text -> sections_flood.json
    python3 docs/flood-proposal/make_slides.py    # -> openstudy/public/flood-proposal/slides/index.html

Fifteen 16:9 slides in one self-contained HTML file, in the site's palette and fonts. The six figures are the
proposal's own (imported from make_page.py, so their words match the doc and the page). Citations are written as
{KEY} and resolved to the proposal's reference numbers, linking to its reference list. Every number a slide quotes
is checked against the proposal text, so the build fails if the two drift apart.

Navigation: arrow keys, PageUp/PageDown, Space, Home/End, the buttons or a swipe; F for full screen; #n or ?s=n
opens slide n; ?still turns motion off. Narrow screens get every slide stacked; print gives one slide per page.
"""
import html, importlib.util, json, os, re

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "..", "openstudy", "public", "flood-proposal", "slides", "index.html")
PROPOSAL = "/flood-proposal/"

# ── the proposal's figures and reference numbers ─────────────────────────────────────────────────────
_spec = importlib.util.spec_from_file_location("make_page", os.path.join(HERE, "make_page.py"))
mp = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(mp)

SECTIONS = json.load(open(os.path.join(HERE, "sections_flood.json"), encoding="utf-8"))
TEXT = "\n".join(md for _, md in SECTIONS)


def ref_numbers():
    """key -> number, by matching REFS (as build_flood.py normalises them) against the numbered list."""
    src = open(os.path.join(HERE, "build_flood.py"), encoding="utf-8").read().split("\nS = []", 1)[0]
    ns = {"__file__": os.path.join(HERE, "build_flood.py"), "__name__": "refs_only"}
    cwd = os.getcwd()
    try:
        os.chdir(HERE)
        exec(src, ns)
    finally:
        os.chdir(cwd)
    lines = dict(SECTIONS)["references"].split("\n")[2:]
    by_text = {re.sub(r"^\d+\. ", "", l): int(l.split(".", 1)[0]) for l in lines}
    return {k: by_text[v] for k, v in ns["REFS"].items() if v in by_text}


NUM = ref_numbers()


def sources(*keys, extra=""):
    nums = sorted({NUM[k] for k in keys})
    links = " ".join(f'<a href="{PROPOSAL}#ref-{n}" target="_blank" rel="noopener">[{n}]</a>' for n in nums)
    parts = [p for p in (("Sources " + links) if nums else "", extra) if p]
    return " · ".join(parts)


def section_link(anchor, label):
    return f'<a href="{PROPOSAL}#{anchor}" target="_blank" rel="noopener">{label}</a>'


# Every number or date a slide states must appear in the proposal itself.
FACTS = ["1,189", "12 January 2026", "23.22 million", "5.3 times the five-year average", "3,211 mm", "1964 record",
         "USD 46.5 billion", "22 points", "up to seven days ahead", "up to seven months ahead", "up to ten days ahead",
         "two to three days ahead", "24 months", "April 2027 to March 2029", "1 April 2028", "end of June 2027",
         "September to December 2027", "November 2027 to February 2028", "September to December 2028",
         "November 2028 to February 2029", "January to March 2029", "one to ten days ahead", "one to seven days ahead",
         "every ASEAN country but Singapore", "sectoral scattered data, and data mismatch",
         "fragmentation and gaps in water and climate data", "We do not claim lives or money saved"]
missing = [f for f in FACTS if f not in TEXT]
assert not missing, f"slide facts not found in the proposal: {missing}"

FIG = {k: f() for k, f in mp.FIGS.items()}

# ── icons: one line style throughout ──────────────────────────────────────────────────────────────────
def icon(name):
    p = {
        "record": '<ellipse cx="12" cy="5.5" rx="7.5" ry="2.8"/><path d="M4.5 5.5v13c0 1.6 3.4 2.8 7.5 2.8s7.5-1.2 7.5-2.8v-13"/><path d="M4.5 12c0 1.6 3.4 2.8 7.5 2.8s7.5-1.2 7.5-2.8"/>',
        "chain": '<circle cx="4.5" cy="12" r="2.3"/><circle cx="12" cy="12" r="2.3"/><circle cx="19.5" cy="12" r="2.3"/><path d="M6.8 12h2.9M14.3 12h2.9"/>',
        "eye": '<path d="M2 12s3.6-6.5 10-6.5S22 12 22 12s-3.6 6.5-10 6.5S2 12 2 12z"/><circle cx="12" cy="12" r="3"/>',
        "person": '<circle cx="9" cy="7.5" r="3.3"/><path d="M3 20c0-3.4 2.7-6 6-6s6 2.6 6 6"/><path d="M15.5 11.5l2 2 3.8-4.3"/>',
        "shield": '<path d="M12 2.8l7.5 2.8v6c0 4.5-3.2 7.9-7.5 9.1-4.3-1.2-7.5-4.6-7.5-9.1v-6z"/><path d="M8.7 12l2.3 2.3 4.4-4.8"/>',
        "open": '<rect x="4.5" y="10.5" width="15" height="10" rx="2"/><path d="M8 10.5V7a4 4 0 0 1 7.6-1.7"/><circle cx="12" cy="15.5" r="1.3"/>',
        "sign": '<path d="M6 2.8h8.5L18 6.3v14.9H6z"/><path d="M14.5 2.8v3.5H18"/><path d="M8.6 15.5c1.3-2.1 2.3 1.9 3.6 0s1.9 1.1 3.2 0"/>',
        "route": '<circle cx="5.5" cy="18.5" r="2.2"/><circle cx="18.5" cy="5.5" r="2.2"/><path d="M7.7 18.5c6 0 2.6-13 8.6-13"/><path d="M5.5 16.3V9.5M18.5 7.7v6.8" stroke-dasharray="1.6 2"/>',
        "layers": '<path d="M12 3.5l9 4.8-9 4.8-9-4.8z"/><path d="M3 12.6l9 4.8 9-4.8"/>',
        "wave": '<path d="M2.5 9c2.4-2.2 4.4-2.2 6.4 0s4.1 2.2 6.3 0 4.2-2.2 6.3 0"/><path d="M2.5 15c2.4-2.2 4.4-2.2 6.4 0s4.1 2.2 6.3 0 4.2-2.2 6.3 0"/>',
        "agents": '<rect x="3.5" y="7" width="17" height="11" rx="3"/><circle cx="9" cy="12.5" r="1.4"/><circle cx="15" cy="12.5" r="1.4"/><path d="M12 7V3.8M9.5 3.8h5"/>',
    }[name]
    return (f'<svg class="ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" '
            f'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{p}</svg>')


def hud(svg, cls=""):
    """A figure in a frame with corner brackets."""
    return (f'<div class="hud {cls}"><i class="c tl"></i><i class="c tr"></i><i class="c bl"></i><i class="c br"></i>'
            f'{svg}</div>')


ARROW = ('<svg class="flowarrow" viewBox="0 0 64 16" aria-hidden="true"><path class="dash" d="M2 8h50"/>'
         '<path d="M50 3l8 5-8 5" fill="none"/></svg>')

HYDRO = """<svg class="hydro" viewBox="0 0 1200 204" aria-hidden="true">
<defs><linearGradient id="hg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#4FD8C0" stop-opacity=".34"/>
<stop offset="1" stop-color="#4FD8C0" stop-opacity="0"/></linearGradient></defs>
<path class="area" d="M0 173 C120 169 220 175 320 165 S520 157 600 140 S700 101 760 90 S860 28 905 33 S1020 100 1200 139 L1200 204 L0 204Z" fill="url(#hg)"/>
<path class="warn" d="M0 91H1200"/>
<path class="line" pathLength="1" d="M0 173 C120 169 220 175 320 165 S520 157 600 140 S700 101 760 90 S860 28 905 33 S1020 100 1200 139"/>
<g class="mark"><circle class="pulse" cx="640" cy="129" r="7"/><circle class="dot" cx="640" cy="129" r="5.5"/><path class="lead" d="M640 121V47"/></g>
</svg>"""

# ── the slides ─────────────────────────────────────────────────────────────────────────────────────────
N = 15
SLIDES = []


def add(kicker, title, body, src="", cls="", bg="", side=""):
    SLIDES.append(dict(kicker=kicker, title=title, body=body, src=src, cls=cls, bg=bg, side=side))


def stat(num, label, to, dec=0, pre="", suf="", comma=False):
    attrs = f'data-to="{to}" data-dec="{dec}" data-pre="{html.escape(pre)}" data-suf="{html.escape(suf)}"' + (' data-comma' if comma else "")
    return f'<div class="stat"><div class="num" {attrs}>{num}</div><p class="lbl">{label}</p></div>'


def tile(name, who, does):
    return (f'<div class="tile"><div class="live"><span class="pip"></span>Live</div><h3>{name}</h3>'
            f'<p class="who">{who}</p><p class="does">{does}</p></div>')


def card(ic, head, text, cls=""):
    return f'<div class="card {cls}">{icon(ic)}<h3>{head}</h3><p>{text}</p>{icon(ic).replace(chr(34)+"ic"+chr(34), chr(34)+"ic wm"+chr(34))}</div>'


def bullets(items, cls="list"):
    return f'<ul class="{cls}">' + "".join(f"<li>{i}</li>" for i in items) + "</ul>"


# 1 · title
add("ASTIF Call 2026 · AI for Space, Earth, Ocean and Climate Intelligence",
    "ASEAN Flood Early Warning and Prevention",
    '<p class="sub">One tested system that joins the scattered pieces of flood early warning, built with national '
    'agencies in Viet Nam and Indonesia.</p>'
    '<div class="chips">'
    '<div class="chip"><b>24 months</b><span>April 2027 to March 2029</span></div>'
    '<div class="chip"><b>2 pilot river basins</b><span>central Viet Nam and Indonesia</span></div>'
    '<div class="chip"><b>Go or stop</b><span>at the mid-term review, 1 April 2028</span></div></div>'
    f'<div class="hydrowrap">{HYDRO}<span class="hl hl-warn">Warning level</span>'
    '<span class="hl hl-mark">Guidance signed, before the river crosses it</span></div>'
    '<p class="hint">Use ← → to move · F for full screen</p>',
    src=sources("ASTIF", extra="Draft for discussion · October 2026"), cls="hero", bg='<canvas class="flow"></canvas>')

# 2 · why
add("Why it matters", "Floods are Southeast Asia's most common disaster",
    '<div class="stats">'
    + stat("1,189", "people killed by floods and landslides in Aceh, North Sumatra and West Sumatra in late November "
           "2025, by Indonesia's count of 12 January 2026", 1189, comma=True)
    + stat("23.22 million", "people affected by disasters across ASEAN in November 2025: 5.3 times the five-year average",
           23.22, dec=2, suf=" million")
    + stat("3,211 mm", "of rain in under four days on Bach Ma Peak, central Viet Nam, in October 2025; the Thu Bon "
           "River passed its 1964 record", 3211, suf=" mm", comma=True)
    + stat("USD 46.5 billion", "in damage and losses from Thailand's 2011 floods", 46.5, dec=1, pre="USD ", suf=" billion")
    + '</div><p class="punch">Warnings reduce these losses when they arrive in time, and people act on them.</p>',
    src=sources("ASEANAA22", "WBTHAI12", "AHAVN25OCT", "ANTARA26", "AHANOV25", "PAPPENBERGER15", "JAGNANI24"))

# 3 · live today
add("What exists today", "The pieces already exist, and they are live",
    '<div class="tiles">'
    + tile("GloFAS", "EU Copernicus Emergency Management Service", "Global river-flow forecasts, with outlooks up to seven months ahead")
    + tile("Flood Hub", "Google", "AI river-flood forecasts up to seven days ahead, in every ASEAN country but Singapore")
    + tile("Global Flood Monitoring", "EU Copernicus Emergency Management Service", "Maps of flooded land from every Sentinel-1 radar image, after the fact")
    + tile("Mekong flood forecasts", "Mekong River Commission", "Daily water levels at 22 points on the Mekong in the wet season")
    + tile("Flash Flood Guidance", "WMO, with Viet Nam as the regional centre", "Guidance on flash floods and landslides across the region")
    + tile("Climate Outlook Forum", "ASEAN Specialised Meteorological Centre", "Seasonal rainfall outlooks, with when the monsoon starts")
    + tile("Weather and climate forecasts", "BMKG, Indonesia", "Impact-based forecasts up to ten days ahead, and AI nowcasts")
    + tile("Hydro-meteorological forecasts", "Department of Hydro-Meteorology, Viet Nam", "Machine-learning rain forecasts; flood warnings two to three days ahead")
    + tile("Public alerts", "BMKG, Viet Nam's disaster authority, Thailand's DDPM, People in Need", "Warnings by text, app, cell broadcast, radio and village loudspeakers")
    + '</div><p class="note">…and more in Malaysia, Thailand and the Philippines. Each covers one part. ASEAN\'s 2025 '
      'trend report names the result: <q>sectoral scattered data, and data mismatch</q>.</p>',
    src=sources("GLOFASMV", "FLOODHUBCOV", "GFMOPENEO", "MRCFF", "SEAFFGS22", "ASEANCOF26", "BMKGIBF26", "VNMST25",
                "VISTA25", "VNDMS26", "DDPMCB26", "EWS1294", "ASCC25",
                extra=section_link("2-1-live-systems-today-and-who-runs-them", "Full list: proposal, Section 2.1")))

# 4 · the gap
add("The gap", "Each covers one part. We found none that joins them.",
    '<div class="split s-gap"><div class="col">'
    '<p class="minihead">What we found missing</p>'
    + bullets(["One chain from the season ahead to the hours before a flood, tested in each basin",
               "A record, station by station, of how often warnings were right, missed or false",
               "A watch of river channels and recent forest loss as flood risk",
               "Guidance that reaches the forecaster with its reasons and its record"], "list x")
    + '<blockquote><q>Fragmentation and gaps in water and climate data</q>: counted among the biggest challenges by '
      'the UN\'s Early Warnings for All plan.</blockquote></div>'
    f'<div class="col fig">{hud(FIG["1"])}<p class="cap">Top: today. Bottom: with this project.</p></div></div>',
    src=sources("EW4ALLPLAN", extra=section_link("2-2-where-the-gaps-are", "Proposal, Section 2.2")))

# 5 · what we propose
add("What we propose", "One open system, end to end",
    '<p class="lead">Over 24 months, join the pieces into one system, and build and test it with national agencies '
    'in two pilot river basins.</p><div class="cards four">'
    + card("record", "One shared record", "Every source in one place, checked as it arrives and kept as it was known", "ring")
    + card("chain", "One chain of forecasts", "Rainy-season start <span class=\"to\">→</span> rain, 1 to 10 days "
           "<span class=\"to\">→</span> river levels, hourly, 1 to 7 days <span class=\"to\">→</span> where floods will reach", "ring")
    + card("eye", "A watch upstream", "River channels and forests, watched from space; every change checked in the field", "ring")
    + card("person", "AI agents, and a person who signs", "Agents check, explain and deliver; the agency's duty "
           "forecaster signs every release", "ring")
    + '</div>',
    src=section_link("4-how-the-project-joins-the-scattered-pieces", "Proposal, Sections 3 and 4"))

# 6 · how 1: framework
add("How · 1", "From rain to harm, and where the system acts",
    f'<div class="split s-fig"><div class="col fig">{hud(FIG["2"])}</div><div class="col">'
    + bullets(["<b>Forecasts three links:</b> the rain, the river levels, and where and when the flood will reach",
               "<b>Watches two links people can change:</b> the forests that affect runoff, and the channels that carry the water",
               "<b>Supports a decision at each:</b> prepare for the season, guard forests, clear channels, warn and move people"])
    + '</div></div>',
    src=section_link("4-1-from-rain-to-harm-and-where-the-system-acts", "Proposal, Section 4.1"))

# 7 · how 2: the chain
add("How · 2", "One chain of forecasts, each scored against what happened",
    f'<div class="split s-fig"><div class="col fig">{hud(FIG["5"])}</div><div class="col">'
    + bullets(["<b>Machine learning makes every forecast.</b>",
               "<b>Each is tested on locked past years,</b> against the agencies' own forecasts, the corrected global ones and simple benchmarks.",
               "<b>At each warning station,</b> the system passes on whichever forecast scores best."])
    + '</div></div>',
    src=section_link("6-methods", "Proposal, Section 6"))

# 8 · how 3: data
add("How · 3", "Built mostly on open data, with a plan if a source is closed",
    '<div class="cols3">'
    f'<div class="pane p-open">{icon("open")}<p class="tag">Open · always available</p>'
    + bullets(["Rain and season forecasts from ECMWF and NOAA", "Satellite rain", "Radar maps of flooded land",
               "Satellite images of rivers and forests", "Terrain and population maps"])
    + f'</div><div class="pane p-agree">{icon("sign")}<p class="tag">By agreement with the agencies</p>'
    + bullets(["River levels at their warning stations, with live feeds", "Rain gauges, dam releases and river surveys",
               "Forecasters' time, on their existing shifts"])
    + '<p class="pnote">Signed by the end of June 2027. Data stay where the agencies and the law require.</p>'
    f'</div><div class="pane p-closed">{icon("route")}<p class="tag">If a source is closed</p>'
    + bullets(["A basin without agreements is replaced",
               "If no agency in a country agrees, the work there goes on without station forecasts: flood maps, the "
               "river and forest watch, the season outlook and a scorecard of the global forecasts",
               "The mid-term review decides whether it continues"])
    + '</div></div>',
    src=sources("ECMWFDATA", "NOAAGFS", "NASAOPEN", "SENTINELLEGAL", "VNLAW90",
                extra=section_link("4-4-if-a-source-is-closed", "Proposal, Sections 4.2 to 4.4")))

# 9 · how 4: agents
add("How · 4", "AI agents check, explain and deliver. People decide.",
    bullets(["<b>Machine learning makes every forecast.</b> Language models never do: they are unreliable with numbers.",
               "<b>Seven agent roles, one job each:</b> data steward, analyst, auditor panel, alert agent, assistant, "
               "river and forest watcher, report writer.",
               "<b>Four safeguards on every release:</b> written only from the record, every figure checked by "
               "software, challenged by four AI auditors, signed by the agency's forecaster.",
               "<b>No AI issues a warning.</b> The agencies keep their mandates."]),
    src=sources("VNLAW90", "IDLAW31", extra=section_link("5-the-ai-ecosystem-agents-that-check-explain-and-deliver", "Proposal, Section 5")),
    cls="figleft", side=hud(FIG["3"]))

# 10 · added value
ROWS = [("GloFAS and Flood Hub", "Corrected with the agencies' live gauge readings and scored at each warning station; the best forecast at each station is passed on"),
        ("Copernicus maps of flooded land, after the fact", "Forecasts of where water will reach, before it does"),
        ("Flash Flood Guidance System", "Passed on to forecasters, not duplicated"),
        ("National forecasts and warnings", "A station-by-station record of floods caught, missed and falsely warned, published with the agencies' consent"),
        ("GISTDA's maps of water hyacinth", "A watch of channel narrowing, sandbars, riverbank buildings and forest loss upstream, checked in the field"),
        ("Public alert channels", "Checked guidance for the duty forecaster, with its reasons and record; the agencies still issue every warning")]
add("Added value", "What this adds to the systems live today",
    '<div class="vs"><div class="vshead"><span>Live today</span><span></span><span>This project adds</span></div>'
    + "".join(f'<div class="vsrow"><div class="was">{a}</div>{ARROW}<div class="adds">{b}</div></div>' for a, b in ROWS)
    + '</div><p class="punch small">It adds to the live systems. It replaces none.</p>',
    src=sources("HDCC25", "GISTDA25", extra=section_link("4-5-what-the-project-reuses-and-what-it-builds", "Proposal, Sections 2.1 and 4.5")))

# 11 · what sets it apart
add("What is different", "Three things set it apart",
    '<div class="cards three">'
    + card("layers", "One system in place of scattered pieces", "Every source in one shared record, and one chain from the season ahead to the hours before a flood")
    + card("wave", "Prevention upstream of the flood", "The channels and forests that shape floods, watched from space and checked in the field, so agencies can act before the rains")
    + card("agents", "AI agents around tested forecasts", "They check, explain and deliver every forecast to the agencies' own forecasters, who sign each release")
    + '</div><div class="banner ring"><b>And it is tested in the open.</b> We found no national flood service in ASEAN '
      'that publishes, station by station, how often its warnings were right, missed or false. This project publishes '
      'it for every pilot station.</div>',
    src=section_link("7-what-is-new", "Proposal, Section 7"))

# 12 · impact
SHIFTS = [("Scattered sources", "One checked picture"),
          ("Forecasts", "Action: checked guidance, with its reason and record"),
          ("Response", "Prevention: channel and forest changes ranked before the season"),
          ("Trust", "Evidence: every forecast scored station by station"),
          ("Each country alone", "One open method any ASEAN member can run")]
add("Impact", "From scattered forecasts to checked, trusted action",
    '<div class="split s-impact"><div class="col"><p class="minihead">Who benefits</p>'
    + bullets(["Forecasters and staff at the disaster, water and weather agencies", "People living along the pilot rivers",
               "River and land managers", "ASEAN and Mekong bodies"], "list who")
    + '</div><div class="col"><p class="minihead">What changes</p><div class="shifts">'
    + "".join(f'<div class="shift"><span class="from">{a}</span>{ARROW}<span class="into">{b}</span></div>' for a, b in SHIFTS)
    + '</div></div></div><p class="honest">We do not claim lives or money saved. We measure how often forecasts were '
      'right, how early they came, whether forecasters used them, and which river and forest changes agencies addressed.</p>',
    src=section_link("8-impact", "Proposal, Section 8"))

# 13 · proof
STEPS = [("Register", "Tests and pass marks published first"), ("Build", "On past years only"),
         ("Test", "On locked years the models never saw"),
         ("Verdict", '<span class="vd pass">Pass</span><span class="vd fail">Fail</span><span class="vd none">Not enough evidence</span>'),
         ("Go on", "Only the parts that pass, after the mid-term review, 1 April 2028")]
add("Proof", "Nothing is claimed before it is tested",
    '<ol class="pipe">' + "".join(f'<li><b>{a}</b><div class="d">{b}</div></li>' for a, b in STEPS) + '</ol>'
    '<div class="split s-proof"><div class="col"><p class="minihead">Every forecast is compared with</p>'
    + bullets(["The agencies' own forecasts", "The global forecasts, corrected with local gauges",
               "Persistence: the river stays where it is", "Climatology: what usually happens at this time of year"])
    + '</div><div class="col"><p class="minihead">And scored on</p>'
    + bullets(["Floods caught, missed and falsely warned, at the agencies' own warning levels",
               "Timing error, by lead time", "Every result published, failures included"])
    + '</div></div>',
    src=sources("ASTIF", extra=section_link("6-methods", "Proposal, Section 6.9")))

# 14 · work plan
add("Work plan", "24 months. Nothing goes live untested.",
    f'<div class="split s-plan"><div class="col fig">{hud(FIG["6"])}</div><div class="col"><ol class="miles">'
    '<li><b>June 2027</b><span>Data agreements signed</span></li>'
    '<li><b>Sept 2027 – Feb 2028</b><span>Shadow trials in Viet Nam and Indonesia</span></li>'
    '<li class="key"><b>1 April 2028</b><span>Mid-term review: go or stop</span></li>'
    '<li><b>Sept 2028 – Feb 2029</b><span>Full trial seasons</span></li>'
    '<li><b>Jan – Mar 2029</b><span>Handover: code, methods and results published; staff trained</span></li>'
    '</ol></div></div>',
    src=sources("ASTIF", extra=section_link("9-work-plan", "Proposal, Section 9")))

# 15 · close
add("What it takes", "What it takes, and what it leaves behind",
    '<div class="cols3 close">'
    '<div class="pane"><p class="tag">From the agencies</p>'
    + bullets(["River and rain gauge records, with live feeds", "Release data for any large dam",
               "Forecasters' time, on their existing shifts", "Consent to publish scores at their gauges"])
    + '</div><div class="pane"><p class="tag">What they get back</p>'
    + bullets(["Their data checked and joined with every open source", "Forecasts scored station by station",
               "A tested system that their forecasters sign, and can run after the grant", "Trained staff"])
    + '</div><div class="pane"><p class="tag">What lasts</p>'
    + bullets(["Open code, methods and results", "Data-sharing agreements", "A regional scorecard of the global forecasts"])
    + f'</div></div><p class="final">Nothing goes live untested.</p>'
      f'<p class="cta"><a href="{PROPOSAL}" target="_blank" rel="noopener">Read the full proposal ↗</a></p>',
    src=section_link("12-questions-and-answers", "Proposal, Sections 8 to 12"), cls="closing", bg='<canvas class="flow"></canvas>')

assert len(SLIDES) == N, len(SLIDES)

# ── page ─────────────────────────────────────────────────────────────────────────────────────────────
CSS = r"""
:root{--ground:#0A0E0D;--panel:#121918;--ink:#E8EFEC;--muted:#9BAAA5;--faint:#73847F;--accent:#4FD8C0;
--rule:#1E2926;--grid:#2C3A36;--fig-edge:#73847F;--locus:#FFC857;--watch:#FF8C69;--deep:#040706;
--glow:color-mix(in srgb,var(--accent) 30%,transparent);--glow-soft:color-mix(in srgb,var(--accent) 12%,transparent);
--serif:"Newsreader",Georgia,"Times New Roman",serif;--sans:"IBM Plex Sans","Helvetica Neue",Arial,sans-serif;
--mono:"IBM Plex Mono",ui-monospace,"SFMono-Regular",Menlo,monospace;color-scheme:dark}
*{box-sizing:border-box}
html,body{margin:0;height:100%;background:var(--deep);color:var(--ink)}
body{font-family:var(--sans);-webkit-font-smoothing:antialiased;overflow:hidden}
a{color:var(--accent)}
a:focus-visible,button:focus-visible{outline:2px solid var(--accent);outline-offset:2px}
.deck{position:fixed;inset:0;display:grid;place-items:center}
.slide{grid-area:1/1;width:min(100vw,177.78vh);aspect-ratio:16/9;container-type:inline-size;position:relative;
overflow:hidden;background:var(--ground);opacity:0;visibility:hidden;transition:opacity .45s ease,visibility .45s;
--u:1cqw;--fs-kick:calc(var(--u)*.98);--fs-title:calc(var(--u)*3.15);--fs-hero:calc(var(--u)*5.3);
--fs-lead:calc(var(--u)*1.62);--fs-body:calc(var(--u)*1.36);--fs-small:calc(var(--u)*1.04);--fs-stat:calc(var(--u)*5.2);
box-shadow:0 0 0 1px var(--rule),0 2.5cqw 7cqw rgba(0,0,0,.65)}
.slide.on{opacity:1;visibility:visible}
.bg{position:absolute;inset:0;pointer-events:none;
background:radial-gradient(58% 60% at 8% -6%,var(--glow-soft),transparent 70%),
radial-gradient(48% 52% at 104% 108%,color-mix(in srgb,var(--accent) 9%,transparent),transparent 70%)}
.bg::after{content:"";position:absolute;inset:0;
background-image:linear-gradient(to right,color-mix(in srgb,var(--accent) 6%,transparent) 1px,transparent 1px),
linear-gradient(to bottom,color-mix(in srgb,var(--accent) 6%,transparent) 1px,transparent 1px);
background-size:calc(var(--u)*2.5) calc(var(--u)*2.5);
-webkit-mask-image:radial-gradient(75% 80% at 50% 45%,#000 0%,transparent 85%);mask-image:radial-gradient(75% 80% at 50% 45%,#000 0%,transparent 85%)}
.flow{position:absolute;inset:0;width:100%;height:100%;pointer-events:none;
-webkit-mask-image:linear-gradient(to bottom,transparent 0,#000 22%,#000 80%,transparent 100%);mask-image:linear-gradient(to bottom,transparent 0,#000 22%,#000 80%,transparent 100%)}
.frame{position:absolute;inset:0;padding:calc(var(--u)*3.6) calc(var(--u)*4.6) calc(var(--u)*2.6);display:flex;flex-direction:column}
.kick{font-family:var(--mono);font-size:var(--fs-kick);letter-spacing:.16em;text-transform:uppercase;color:var(--accent);margin:0 0 calc(var(--u)*.9)}
.kick .n{color:var(--faint);margin-right:.9em}
.title{font-family:var(--serif);font-weight:600;font-size:var(--fs-title);line-height:1.06;letter-spacing:-.01em;margin:0 0 calc(var(--u)*1.8);
max-width:88%;text-wrap:balance}
.body{flex:1;min-height:0;display:flex;flex-direction:column;font-size:var(--fs-body);line-height:1.42}
.body p{margin:0}
.foot{display:flex;align-items:center;gap:calc(var(--u)*1.6);margin-top:calc(var(--u)*1.2);font-family:var(--mono);
font-size:calc(var(--u)*.8);letter-spacing:.06em;color:var(--faint)}
.foot .brand{text-transform:uppercase;letter-spacing:.14em}
.foot .src{flex:1;text-align:right}
.foot a{color:var(--muted);text-decoration:none}
.foot a:hover{color:var(--accent)}
.foot .pg{color:var(--muted)}
/* lists */
.list{list-style:none;margin:0;padding:0;display:grid;gap:calc(var(--u)*1.05)}
.list li{position:relative;padding-left:calc(var(--u)*1.5);color:var(--ink)}
.list li::before{content:"";position:absolute;left:0;top:.62em;width:calc(var(--u)*.55);height:calc(var(--u)*.55);border-radius:50%;
background:var(--accent);box-shadow:0 0 calc(var(--u)*.8) var(--glow)}
.list.x li::before{background:none;border:1.5px solid var(--watch);box-shadow:none;border-radius:2px;transform:rotate(45deg)}
.list b{color:var(--ink);font-weight:600}
.minihead,.tag{font-family:var(--mono);font-size:var(--fs-small);letter-spacing:.14em;text-transform:uppercase;color:var(--muted);margin:0 0 calc(var(--u)*1.1)}
/* layouts */
.split{display:grid;gap:calc(var(--u)*3);flex:1;min-height:0;align-items:center}
.s-gap{grid-template-columns:40fr 60fr}
.s-fig{grid-template-columns:62fr 38fr}
.s-tall{grid-template-columns:44fr 56fr}
.s-plan{grid-template-columns:63fr 37fr}
.s-impact{grid-template-columns:36fr 64fr;align-items:start}
.s-proof{grid-template-columns:1fr 1fr;align-items:start;margin-top:calc(var(--u)*2.4)}
.s-proof .list li{font-size:calc(var(--u)*1.55)}
.s-proof .list{gap:calc(var(--u)*1.3)}
.col{min-width:0}
.col.fig{display:flex;flex-direction:column;justify-content:center;height:100%;min-height:0}
.col.fig .hud{flex:1 1 auto;min-height:0}
.cap{font-family:var(--mono);font-size:var(--fs-small);color:var(--faint);margin-top:calc(var(--u)*.8)!important;letter-spacing:.04em}
/* figure frame */
.hud{position:relative;padding:calc(var(--u)*1.1);background:color-mix(in srgb,var(--panel) 70%,transparent);
border:1px solid color-mix(in srgb,var(--accent) 14%,var(--rule));border-radius:calc(var(--u)*.4);
box-shadow:0 0 calc(var(--u)*3) color-mix(in srgb,var(--accent) 7%,transparent) inset;display:flex;align-items:center;justify-content:center}
.hud svg{display:block;width:100%;height:100%}
.figleft .frame{display:grid;grid-template-columns:47fr 53fr;grid-template-rows:auto auto 1fr auto;column-gap:calc(var(--u)*3)}
.figleft .side{grid-column:1;grid-row:1/4;min-height:0;display:flex}
.figleft .side .hud{flex:1;min-height:0}
.figleft .kick,.figleft .title,.figleft .body{grid-column:2}
.figleft .title{max-width:none;margin-top:calc(var(--u)*1.4)}
.figleft .body{justify-content:center}
.figleft .body .list{gap:calc(var(--u)*1.5)}
.figleft .foot{grid-column:1/-1}
.hud .c{position:absolute;width:calc(var(--u)*1.6);height:calc(var(--u)*1.6);border-color:var(--accent);border-style:solid;border-width:0;opacity:.9}
.hud .tl{top:-1px;left:-1px;border-top-width:2px;border-left-width:2px}
.hud .tr{top:-1px;right:-1px;border-top-width:2px;border-right-width:2px}
.hud .bl{bottom:-1px;left:-1px;border-bottom-width:2px;border-left-width:2px}
.hud .br{bottom:-1px;right:-1px;border-bottom-width:2px;border-right-width:2px}
/* hero */
.hero .title{font-size:var(--fs-hero);max-width:76%;margin-bottom:calc(var(--u)*1.4);
text-shadow:0 0 calc(var(--u)*3.4) color-mix(in srgb,var(--accent) 20%,transparent)}
.hero .sub{font-family:var(--serif);font-style:italic;font-size:var(--fs-lead);color:var(--muted);max-width:60%;line-height:1.38}
.chips{display:flex;gap:calc(var(--u)*1.4);margin-top:calc(var(--u)*2.2);position:relative;z-index:2}
.chip{padding:calc(var(--u)*.9) calc(var(--u)*1.3);border:1px solid color-mix(in srgb,var(--accent) 26%,var(--rule));border-radius:calc(var(--u)*.5);
background:color-mix(in srgb,var(--panel) 72%,transparent);-webkit-backdrop-filter:blur(6px);backdrop-filter:blur(6px);display:grid;gap:calc(var(--u)*.2)}
.chip b{font-family:var(--mono);font-size:calc(var(--u)*1.12);color:var(--accent);letter-spacing:.06em;text-transform:uppercase;font-weight:500}
.chip span{font-size:var(--fs-small);color:var(--muted)}
.hydrowrap{position:absolute;left:0;right:0;bottom:calc(var(--u)*4.6);aspect-ratio:1200/204;pointer-events:none}
.hydro{width:100%;height:100%}
.hydro .line{fill:none;stroke:var(--accent);stroke-width:3;vector-effect:non-scaling-stroke;filter:drop-shadow(0 0 6px rgba(79,216,192,.7))}
.hydro .warn{stroke:var(--locus);stroke-width:1.4;stroke-dasharray:7 7;vector-effect:non-scaling-stroke;opacity:.85}
.hydro .lead{stroke:var(--locus);stroke-width:1.2;vector-effect:non-scaling-stroke;stroke-dasharray:3 4}
.hydro .dot{fill:var(--locus)}
.hydro .pulse{fill:none;stroke:var(--locus);stroke-width:1.5;vector-effect:non-scaling-stroke;transform-box:fill-box;transform-origin:center}
.hl{position:absolute;font-family:var(--mono);font-size:calc(var(--u)*.86);letter-spacing:.14em;text-transform:uppercase;color:var(--locus)}
.hl-warn{right:calc(var(--u)*4.6);top:calc(44.6% - var(--u)*2)}
.hl-mark{right:calc(46.7% + var(--u)*.9);top:calc(23% - var(--u)*.6);text-align:right}
.hint{position:absolute;left:calc(var(--u)*4.6);bottom:calc(var(--u)*2.6);font-family:var(--mono);font-size:calc(var(--u)*.8);color:var(--faint);letter-spacing:.08em}
.hero .foot{position:absolute;left:calc(var(--u)*4.6);right:calc(var(--u)*4.6);bottom:calc(var(--u)*1.2);margin:0}
.hero .foot .brand{display:none}
/* stats */
.stats{display:grid;grid-template-columns:1fr 1fr;grid-auto-rows:1fr;gap:calc(var(--u)*1.8) calc(var(--u)*2.4);margin-top:calc(var(--u)*.2);flex:1;min-height:0}
.stat{padding:calc(var(--u)*1.6) calc(var(--u)*2);background:color-mix(in srgb,var(--panel) 62%,transparent);
border:1px solid var(--rule);border-radius:calc(var(--u)*.5);display:flex;flex-direction:column;justify-content:center}
.stat .num{font-family:var(--serif);font-weight:500;font-size:var(--fs-stat);line-height:1;color:var(--ink);
text-shadow:0 0 calc(var(--u)*2.6) var(--glow);font-variant-numeric:tabular-nums;white-space:nowrap}
.stat .lbl{margin-top:calc(var(--u)*1)!important;color:var(--muted);font-size:calc(var(--u)*1.28);line-height:1.4;max-width:92%}
.punch{margin-top:calc(var(--u)*.4)!important;font-family:var(--serif);font-size:var(--fs-lead);font-style:italic;color:var(--ink);padding-top:calc(var(--u)*1.6)}
.punch.small{font-size:calc(var(--u)*1.45)}
/* live tiles */
.tiles{display:grid;grid-template-columns:repeat(3,1fr);grid-auto-rows:1fr;gap:calc(var(--u)*1.1);flex:1;min-height:0}
.tile{position:relative;padding:calc(var(--u)*1.2) calc(var(--u)*1.4);display:flex;flex-direction:column;justify-content:center;background:color-mix(in srgb,var(--panel) 72%,transparent);
border:1px solid var(--rule);border-radius:calc(var(--u)*.5)}
.tile h3{margin:0;font-size:calc(var(--u)*1.42);font-weight:600;color:var(--ink);padding-right:calc(var(--u)*4.6)}
.tile .who{margin-top:calc(var(--u)*.3)!important;font-family:var(--mono);font-size:calc(var(--u)*.9);color:var(--accent);letter-spacing:.02em}
.tile .does{margin-top:calc(var(--u)*.55)!important;font-size:calc(var(--u)*1.16);color:var(--muted);line-height:1.35}
.live{position:absolute;top:calc(var(--u)*1);right:calc(var(--u)*1);display:flex;align-items:center;gap:calc(var(--u)*.45);
font-family:var(--mono);font-size:calc(var(--u)*.72);letter-spacing:.16em;text-transform:uppercase;color:var(--accent)}
.pip{width:calc(var(--u)*.55);height:calc(var(--u)*.55);border-radius:50%;background:var(--accent);box-shadow:0 0 0 0 var(--glow)}
.note{margin-top:calc(var(--u)*1.5)!important;color:var(--muted);font-size:calc(var(--u)*1.18)}
q{color:var(--ink);font-style:italic;quotes:"\201C" "\201D"}
blockquote{margin:calc(var(--u)*2) 0 0;padding:calc(var(--u)*1.1) calc(var(--u)*1.4);background:color-mix(in srgb,var(--panel) 70%,transparent);
border:1px solid var(--rule);border-radius:calc(var(--u)*.5);color:var(--muted);font-size:calc(var(--u)*1.12)}
/* cards */
.lead{font-family:var(--serif);font-style:italic;font-size:var(--fs-lead);color:var(--muted);max-width:74%;margin-bottom:calc(var(--u)*2.4)!important}
.cards{display:grid;gap:calc(var(--u)*1.6);flex:1;min-height:0}
.cards.four{grid-template-columns:repeat(4,1fr)}
.cards.three{grid-template-columns:repeat(3,1fr)}
.card{position:relative;padding:calc(var(--u)*1.6) calc(var(--u)*1.5);background:color-mix(in srgb,var(--panel) 78%,transparent);
border:1px solid color-mix(in srgb,var(--accent) 16%,var(--rule));border-radius:calc(var(--u)*.6);
-webkit-backdrop-filter:blur(6px);backdrop-filter:blur(6px);isolation:isolate}
.card{overflow:hidden}
.card>.ic{width:calc(var(--u)*3.2);height:calc(var(--u)*3.2);color:var(--accent);filter:drop-shadow(0 0 calc(var(--u)*.6) var(--glow))}
.card .wm{position:absolute;right:calc(var(--u)*-1.6);bottom:calc(var(--u)*-1.8);width:calc(var(--u)*11);height:calc(var(--u)*11);color:var(--accent);opacity:.07;filter:none}
.card h3{margin:calc(var(--u)*1.6) 0 calc(var(--u)*.8);font-family:var(--serif);font-weight:600;font-size:calc(var(--u)*2.05);line-height:1.12}
.card p{color:var(--muted);font-size:calc(var(--u)*1.38);line-height:1.45}
.card .to{color:var(--accent)}
.banner{position:relative;margin-top:calc(var(--u)*1.8);padding:calc(var(--u)*1.4) calc(var(--u)*1.8);border:1px solid color-mix(in srgb,var(--accent) 30%,var(--rule));
border-radius:calc(var(--u)*.6);background:color-mix(in srgb,var(--accent) 7%,var(--panel));font-size:calc(var(--u)*1.3);color:var(--muted);isolation:isolate}
.banner b{color:var(--ink)}
/* the site's moving ring */
@property --laser{syntax:"<angle>";initial-value:0deg;inherits:false}
.ring::after{content:"";position:absolute;inset:-1px;border-radius:inherit;padding:1px;pointer-events:none;
background:conic-gradient(from var(--laser),transparent 0deg 290deg,var(--accent) 332deg,transparent 360deg);
-webkit-mask:linear-gradient(#000 0 0) content-box,linear-gradient(#000 0 0);-webkit-mask-composite:xor;
mask:linear-gradient(#000 0 0) content-box,linear-gradient(#000 0 0);mask-composite:exclude;animation:laser 2.9s linear infinite}
.cards .ring:nth-child(2)::after{animation-delay:-.7s}.cards .ring:nth-child(3)::after{animation-delay:-1.4s}.cards .ring:nth-child(4)::after{animation-delay:-2.1s}
@keyframes laser{to{--laser:360deg}}
/* three panes */
.cols3{display:grid;grid-template-columns:repeat(3,1fr);gap:calc(var(--u)*1.6);flex:1;min-height:0}
.pane{padding:calc(var(--u)*1.8);border-radius:calc(var(--u)*.6);border:1px solid var(--rule);background:color-mix(in srgb,var(--panel) 74%,transparent);font-size:calc(var(--u)*1.36)}
.pane .ic{width:calc(var(--u)*3);height:calc(var(--u)*3);margin-bottom:calc(var(--u)*1)}
.pane .list{gap:calc(var(--u)*1.05)}
.p-open{border-color:color-mix(in srgb,var(--accent) 34%,var(--rule))}.p-open .ic,.p-open .tag{color:var(--accent)}
.p-agree{border-color:color-mix(in srgb,var(--locus) 34%,var(--rule))}.p-agree .ic,.p-agree .tag{color:var(--locus)}
.p-agree .list li::before{background:var(--locus);box-shadow:0 0 calc(var(--u)*.8) color-mix(in srgb,var(--locus) 40%,transparent)}
.p-closed{border-color:color-mix(in srgb,var(--watch) 34%,var(--rule))}.p-closed .ic,.p-closed .tag{color:var(--watch)}
.p-closed .list li::before{background:var(--watch);box-shadow:0 0 calc(var(--u)*.8) color-mix(in srgb,var(--watch) 40%,transparent)}
.pnote{margin-top:calc(var(--u)*1.1)!important;font-size:calc(var(--u)*1.04);color:var(--muted);font-style:italic}
.close{flex:0 0 auto}
.close .tag{color:var(--accent)}
.final{font-family:var(--serif);font-weight:600;font-size:calc(var(--u)*4.4);margin-top:auto!important;line-height:1.05;
text-shadow:0 0 calc(var(--u)*3) color-mix(in srgb,var(--accent) 26%,transparent)}
.cta{margin-top:calc(var(--u)*1)!important;font-family:var(--mono);font-size:calc(var(--u)*1.2);letter-spacing:.08em}
.cta a{text-decoration:none}
/* comparison */
.vs{display:grid;gap:calc(var(--u)*.95)}
.vshead{display:grid;grid-template-columns:30fr 6fr 64fr;font-family:var(--mono);font-size:calc(var(--u)*.86);letter-spacing:.14em;
text-transform:uppercase;color:var(--faint)}
.vshead span:last-child{color:var(--accent)}
.vsrow{display:grid;grid-template-columns:30fr 6fr 64fr;align-items:center}
.was{padding:calc(var(--u)*.8) calc(var(--u)*1.1);border:1px solid var(--rule);border-radius:calc(var(--u)*.45);color:var(--muted);font-size:calc(var(--u)*1.24);
background:color-mix(in srgb,var(--panel) 60%,transparent)}
.adds{padding:calc(var(--u)*.8) calc(var(--u)*1.2);border:1px solid color-mix(in srgb,var(--accent) 28%,var(--rule));border-radius:calc(var(--u)*.45);
background:color-mix(in srgb,var(--accent) 6%,var(--panel));font-size:calc(var(--u)*1.28);color:var(--ink)}
.flowarrow{width:70%;height:auto;justify-self:center;overflow:visible}
.flowarrow path{fill:none;stroke:var(--accent);stroke-width:1.6;stroke-linecap:round;stroke-linejoin:round}
.flowarrow .dash{stroke-dasharray:4 5}
/* impact */
.list.who li{font-size:calc(var(--u)*1.5)}
.shifts{display:grid;gap:calc(var(--u)*1.1)}
.shift{display:grid;grid-template-columns:26fr 7fr 67fr;align-items:center}
.shift .from{font-family:var(--mono);font-size:calc(var(--u)*1.1);color:var(--faint);letter-spacing:.06em;text-transform:uppercase}
.shift .into{padding:calc(var(--u)*.7) calc(var(--u)*1.1);border:1px solid color-mix(in srgb,var(--accent) 24%,var(--rule));border-radius:calc(var(--u)*.45);
background:color-mix(in srgb,var(--accent) 5%,var(--panel));font-size:calc(var(--u)*1.34)}
.honest{margin-top:auto!important;padding-top:calc(var(--u)*1.4);color:var(--muted);font-size:calc(var(--u)*1.12);font-style:italic;max-width:86%}
/* proof */
.pipe{list-style:none;margin:calc(var(--u)*.6) 0 0;padding:0;display:grid;grid-template-columns:repeat(5,1fr);gap:calc(var(--u)*1.4);counter-reset:p}
.pipe li{position:relative;padding:calc(var(--u)*1.2) calc(var(--u)*1.1);border:1px solid color-mix(in srgb,var(--accent) 22%,var(--rule));border-radius:calc(var(--u)*.55);
background:color-mix(in srgb,var(--panel) 76%,transparent);display:grid;gap:calc(var(--u)*.7);align-content:start;min-height:calc(var(--u)*12)}
.pipe li b{font-family:var(--mono);font-weight:500;font-size:calc(var(--u)*1.2);letter-spacing:.14em;text-transform:uppercase;color:var(--accent)}
.pipe li .d{font-size:calc(var(--u)*1.3);color:var(--muted);line-height:1.38}
.pipe li:not(:last-child)::after{content:"";position:absolute;right:calc(var(--u)*-1.4);top:50%;width:calc(var(--u)*1.4);height:1px;
background:linear-gradient(90deg,var(--accent),transparent)}
.vd{display:flex;align-items:center;gap:calc(var(--u)*.7);color:var(--ink);line-height:1.55;white-space:nowrap}
.vd::before{content:"";flex:none;width:calc(var(--u)*.62);height:calc(var(--u)*.62);border-radius:50%}
.vd.pass::before{background:var(--accent);box-shadow:0 0 calc(var(--u)*.7) var(--glow)}
.vd.fail::before{background:var(--watch);box-shadow:0 0 calc(var(--u)*.7) color-mix(in srgb,var(--watch) 50%,transparent)}
.vd.none::before{background:var(--locus);box-shadow:0 0 calc(var(--u)*.7) color-mix(in srgb,var(--locus) 50%,transparent)}
/* plan */
.miles{list-style:none;margin:0;padding:0;display:grid;gap:calc(var(--u)*1.05);position:relative}
.miles::before{content:"";position:absolute;left:calc(var(--u)*.3);top:calc(var(--u)*.6);bottom:calc(var(--u)*.6);width:1px;
background:linear-gradient(var(--accent),color-mix(in srgb,var(--accent) 10%,transparent))}
.miles li{position:relative;padding-left:calc(var(--u)*1.9);display:grid;gap:calc(var(--u)*.15)}
.miles li::before{content:"";position:absolute;left:0;top:calc(var(--u)*.35);width:calc(var(--u)*.65);height:calc(var(--u)*.65);border-radius:50%;
background:var(--ground);border:1.5px solid var(--accent)}
.miles li.key::before{background:var(--locus);border-color:var(--locus);box-shadow:0 0 calc(var(--u)*1) color-mix(in srgb,var(--locus) 60%,transparent)}
.miles b{font-family:var(--mono);font-weight:500;font-size:calc(var(--u)*1.0);letter-spacing:.08em;color:var(--accent)}
.miles li.key b{color:var(--locus)}
.miles span{font-size:calc(var(--u)*1.18);color:var(--ink)}
/* controls */
.ctrl{position:fixed;right:14px;bottom:14px;z-index:20;display:flex;align-items:center;gap:6px;font-family:var(--mono);font-size:12px}
.nb{position:relative;isolation:isolate;display:inline-flex;align-items:center;justify-content:center;min-width:34px;height:34px;padding:0 10px;
border:1px solid color-mix(in srgb,var(--accent) 55%,transparent);background:color-mix(in srgb,var(--deep) 80%,transparent);
-webkit-backdrop-filter:blur(6px);backdrop-filter:blur(6px);color:var(--accent);font:inherit;letter-spacing:.08em;cursor:pointer;
text-decoration:none;border-radius:2px}
.nb:hover{background:var(--accent);color:var(--ground)}
.count{color:var(--muted);padding:0 6px;letter-spacing:.08em}
.count b{color:var(--ink);font-weight:500}
.dots{position:fixed;left:50%;bottom:16px;transform:translateX(-50%);z-index:20;display:flex;gap:7px}
.dots button{width:7px;height:7px;padding:0;border-radius:50%;border:0;background:color-mix(in srgb,var(--accent) 28%,transparent);cursor:pointer}
.dots button[aria-current="true"]{background:var(--accent);box-shadow:0 0 8px var(--glow)}
.ctrl,.dots{transition:opacity .4s ease}
body.idle .ctrl,body.idle .dots{opacity:0;pointer-events:none}
.sr{position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0);white-space:nowrap}
/* motion, only when allowed */
html:not(.still) .slide.on .hydro .line{stroke-dasharray:1;animation:draw 2.8s cubic-bezier(.55,0,.2,1) .25s both}
html:not(.still) .slide.on .hydro .area{animation:fade 1.6s ease 1.2s both}
html:not(.still) .slide.on .hydro .mark,html:not(.still) .slide.on .hl{animation:fade .8s ease 2.1s both}
html:not(.still) .hydro .pulse{animation:pulse 2.4s ease-out 2.6s infinite}
html:not(.still) .pip{animation:pip 2.2s ease-out infinite}
html:not(.still) .tile:nth-child(3n+2) .pip{animation-delay:-.7s}html:not(.still) .tile:nth-child(3n) .pip{animation-delay:-1.4s}
html:not(.still) .flowarrow .dash{animation:dash 1.2s linear infinite}
html:not(.still) .slide.on .frame>.body>*{animation:rise .6s ease both}
html:not(.still) .slide.on .frame>.body>*:nth-child(2){animation-delay:.08s}
html:not(.still) .slide.on .frame>.body>*:nth-child(3){animation-delay:.16s}
html:not(.still) .slide.on .frame>.body>*:nth-child(4){animation-delay:.24s}
@keyframes draw{from{stroke-dashoffset:1}to{stroke-dashoffset:0}}
@keyframes fade{from{opacity:0}to{opacity:1}}
@keyframes rise{from{opacity:0;transform:translateY(calc(var(--u)*.8))}to{opacity:1;transform:none}}
@keyframes pulse{0%{transform:scale(1);opacity:.9}100%{transform:scale(3.4);opacity:0}}
@keyframes pip{0%{box-shadow:0 0 0 0 color-mix(in srgb,var(--accent) 70%,transparent)}100%{box-shadow:0 0 0 calc(var(--u)*.8) transparent}}
@keyframes dash{to{stroke-dashoffset:-18}}
html.still .ring::after{display:none}
@media (prefers-reduced-motion:reduce){.slide{transition:none}.ring::after{display:none}}
/* narrow screens: every slide stacked, readable sizes */
@media (max-width:820px),(max-height:500px){
body{overflow:auto;height:auto}
.deck{position:static;display:block;padding:12px}
.slide{opacity:1;visibility:visible;width:auto;aspect-ratio:auto;margin:0 0 16px;border-radius:12px;container-type:normal;
--u:7px;--fs-kick:11px;--fs-title:24px;--fs-hero:30px;--fs-lead:16px;--fs-body:15px;--fs-small:12px;--fs-stat:34px}
.frame{position:relative;padding:22px 18px 16px}
.split,.s-gap,.s-fig,.s-tall,.s-plan,.s-impact,.s-proof,.cards.four,.cards.three,.cols3,.tiles,.stats,.pipe{grid-template-columns:1fr}
.title,.hero .title,.hero .sub,.lead{max-width:none}
.figleft .frame{display:block}.figleft .side{display:block;margin-bottom:16px}
.hydrowrap{position:relative;bottom:auto;margin-top:18px}
.hl-warn{right:4px;top:30px}.hl-mark{left:auto;right:4px;top:4px}
.hint,.ctrl,.dots{display:none}
.hero .foot{position:static}
.col.fig,.col.fig .hud{height:auto;flex:none}.hud svg{height:auto}
.tile h3,.card h3{font-size:16px}.tile .who{font-size:11px}.tile .does,.card p,.pane,.note,blockquote,.stat .lbl,.honest,.was,.adds,.into,.miles span,.pipe li span,.list.who li{font-size:14px}
.vshead{display:none}.vsrow,.shift{grid-template-columns:1fr;gap:6px}.flowarrow{width:40px;transform:rotate(90deg);justify-self:start}
.pipe li:not(:last-child)::after{display:none}
.pipe li .d{font-size:14px}
.foot{flex-wrap:wrap;font-size:10px}.foot .src{text-align:left}
}
/* print: one slide per page */
@page{size:1280px 720px;margin:0}
@media print{
html,body{height:auto;overflow:visible;background:var(--ground)}
*{-webkit-print-color-adjust:exact;print-color-adjust:exact;animation:none!important;transition:none!important}
.deck{position:static;display:block}
.slide{opacity:1!important;visibility:visible!important;width:1280px;height:720px;aspect-ratio:auto;box-shadow:none;break-after:page;page-break-after:always}
.ctrl,.dots,.hint{display:none!important}
.ring::after{display:none}
}
"""

JS = r"""
(() => {
  const root = document.documentElement;
  const params = new URLSearchParams(location.search);
  const reduce = matchMedia("(prefers-reduced-motion: reduce)");
  if (params.has("still") || reduce.matches) root.classList.add("still");
  const still = () => root.classList.contains("still");
  const stacked = matchMedia("(max-width: 820px), (max-height: 500px)");
  const slides = [...document.querySelectorAll(".slide")];
  const cur = document.getElementById("cur");
  const say = document.getElementById("say");
  const dots = [...document.querySelectorAll(".dots button")];
  let at = 0;

  /* numbers count up to their printed value */
  function countUp(el) {
    if (el.dataset.done) return;
    el.dataset.done = "1";
    const final = el.textContent, to = parseFloat(el.dataset.to), dec = +el.dataset.dec || 0;
    if (still() || !isFinite(to)) return;
    const pre = el.dataset.pre || "", suf = el.dataset.suf || "", comma = "comma" in el.dataset;
    const fmt = v => pre + (comma ? Math.round(v).toLocaleString("en-US") : v.toFixed(dec)) + suf;
    const t0 = performance.now(), dur = 1300;
    const step = t => {
      const k = Math.min(1, (t - t0) / dur), e = 1 - Math.pow(1 - k, 3);
      el.textContent = k < 1 ? fmt(to * e) : final;
      if (k < 1) requestAnimationFrame(step);
    };
    requestAnimationFrame(step);
  }

  /* the river current behind the title and closing slides */
  const flows = new Map();
  function flowFor(canvas) {
    if (flows.has(canvas)) return flows.get(canvas);
    const ctx = canvas.getContext("2d");
    const f = { canvas, ctx, ps: [], run: false, t: 0, w: 0, h: 0 };
    const size = () => {
      const r = canvas.getBoundingClientRect(), d = Math.min(2, devicePixelRatio || 1);
      f.w = Math.max(1, Math.round(r.width * d)); f.h = Math.max(1, Math.round(r.height * d));
      canvas.width = f.w; canvas.height = f.h; f.d = d;
      const n = Math.round(Math.min(620, (r.width * r.height) / 1700));
      f.ps = Array.from({ length: n }, () => spawn(f, true));
    };
    f.size = size;
    flows.set(canvas, f);
    size();
    return f;
  }
  function spawn(f, anywhere) {
    return { x: anywhere ? Math.random() * f.w : -10, y: Math.random() * f.h, s: .45 + Math.random() * 1.1,
             a: .1 + Math.random() * .34, life: 260 + Math.random() * 420, hot: Math.random() < .05 };
  }
  function field(f, x, y) {
    const k = 1 / f.d;
    return Math.sin(y * k * .0062 + f.t * .00042) * .55 + Math.cos(x * k * .0031 - f.t * .00028) * .35
         + Math.sin((x + y) * k * .0019 + f.t * .0002) * .2;
  }
  function tick(f) {
    const { ctx } = f;
    ctx.globalCompositeOperation = "destination-out";
    ctx.fillStyle = "rgba(0,0,0,0.07)";
    ctx.fillRect(0, 0, f.w, f.h);
    ctx.globalCompositeOperation = "lighter";
    ctx.lineWidth = 1.1 * f.d;
    for (const p of f.ps) {
      const ang = field(f, p.x, p.y), sp = p.s * f.d * 1.15;
      const nx = p.x + Math.cos(ang) * sp + sp * .9, ny = p.y + Math.sin(ang) * sp * .7;
      ctx.strokeStyle = p.hot ? `rgba(255,200,87,${p.a})` : `rgba(79,216,192,${p.a})`;
      ctx.beginPath(); ctx.moveTo(p.x, p.y); ctx.lineTo(nx, ny); ctx.stroke();
      p.x = nx; p.y = ny; p.life--;
      if (p.x > f.w + 10 || p.y < -10 || p.y > f.h + 10 || p.life < 0) Object.assign(p, spawn(f, false));
    }
    f.t += 16;
  }
  function stillFrame(f) {
    f.ctx.clearRect(0, 0, f.w, f.h);
    for (let i = 0; i < 90; i++) tick(f);
  }
  function startFlow(slide) {
    const c = slide.querySelector("canvas.flow");
    if (!c) return;
    const f = flowFor(c);
    if (still()) { stillFrame(f); return; }
    if (f.run) return;
    f.run = true;
    const loop = () => { if (!f.run) return; if (!document.hidden) tick(f); requestAnimationFrame(loop); };
    requestAnimationFrame(loop);
  }
  function stopFlow(slide) {
    const c = slide.querySelector("canvas.flow");
    if (c && flows.has(c)) flows.get(c).run = false;
  }
  addEventListener("resize", () => { for (const f of flows.values()) { f.size(); if (still()) stillFrame(f); } });
  addEventListener("beforeprint", () => { for (const s of slides) { const c = s.querySelector("canvas.flow"); if (c) stillFrame(flowFor(c)); } });

  function activate(slide) {
    slide.querySelectorAll(".num[data-to]").forEach(countUp);
    startFlow(slide);
  }

  function show(i, push) {
    at = Math.max(0, Math.min(slides.length - 1, i));
    slides.forEach((s, j) => {
      const on = j === at;
      s.classList.toggle("on", on);
      s.toggleAttribute("inert", !on);
      s.setAttribute("aria-hidden", on ? "false" : "true");
      if (!on) stopFlow(s);
    });
    dots.forEach((d, j) => d.setAttribute("aria-current", j === at ? "true" : "false"));
    cur.textContent = at + 1;
    say.textContent = slides[at].getAttribute("aria-label");
    if (push !== false) history.replaceState(null, "", "#" + (at + 1));
    activate(slides[at]);
  }

  function stackMode() {
    slides.forEach(s => { s.classList.add("on"); s.removeAttribute("inert"); s.removeAttribute("aria-hidden"); });
    const io = new IntersectionObserver(es => es.forEach(e => {
      if (e.isIntersecting) activate(e.target); else stopFlow(e.target);
    }), { threshold: .35 });
    slides.forEach(s => io.observe(s));
  }

  if (stacked.matches) { stackMode(); return; }
  const start = parseInt(params.get("s") || location.hash.slice(1), 10);
  show(isFinite(start) ? start - 1 : 0, false);

  const next = () => show(at + 1), prev = () => show(at - 1);
  document.querySelector(".nb.next").addEventListener("click", next);
  document.querySelector(".nb.prev").addEventListener("click", prev);
  dots.forEach((d, j) => d.addEventListener("click", () => show(j)));
  const full = () => { if (!document.fullscreenElement) document.documentElement.requestFullscreen?.(); else document.exitFullscreen?.(); };
  document.querySelector(".nb.fs").addEventListener("click", full);
  addEventListener("keydown", e => {
    if (e.altKey || e.ctrlKey || e.metaKey) return;
    const k = e.key;
    if (k === "ArrowRight" || k === "PageDown" || k === " " || k === "ArrowDown") { e.preventDefault(); next(); }
    else if (k === "ArrowLeft" || k === "PageUp" || k === "ArrowUp") { e.preventDefault(); prev(); }
    else if (k === "Home") { e.preventDefault(); show(0); }
    else if (k === "End") { e.preventDefault(); show(slides.length - 1); }
    else if (k === "f" || k === "F") full();
  });
  addEventListener("hashchange", () => { const n = parseInt(location.hash.slice(1), 10); if (isFinite(n) && n - 1 !== at) show(n - 1, false); });
  let x0 = null, y0 = null;
  addEventListener("pointerdown", e => { if (e.pointerType !== "mouse") { x0 = e.clientX; y0 = e.clientY; } });
  addEventListener("pointerup", e => {
    if (x0 === null) return;
    const dx = e.clientX - x0, dy = e.clientY - y0; x0 = null;
    if (Math.abs(dx) > 50 && Math.abs(dy) < 60) (dx < 0 ? next : prev)();
  });
  stacked.addEventListener("change", () => location.reload());
  let idle;
  const wake = () => { document.body.classList.remove("idle"); clearTimeout(idle); idle = setTimeout(() => document.body.classList.add("idle"), 2600); };
  ["mousemove", "pointerdown", "keydown", "focusin"].forEach(t => addEventListener(t, wake, { passive: true }));
  wake();
})();
"""


def render():
    parts = []
    for i, s in enumerate(SLIDES, 1):
        title_text = re.sub(r"<[^>]+>", "", s["title"])
        h = "h1" if i == 1 else "h2"
        parts.append(
            f'<section class="slide {s["cls"]}" id="s{i}" aria-roledescription="slide" aria-label="{i} of {N}: '
            f'{html.escape(title_text)}"><div class="bg" aria-hidden="true"></div>{s["bg"]}<div class="frame">'
            + (f'<div class="side">{s["side"]}</div>' if s["side"] else "") +
            f'<p class="kick"><span class="n">{i:02d}</span>{s["kicker"]}</p><{h} class="title">{s["title"]}</{h}>'
            f'<div class="body">{s["body"]}</div>'
            f'<footer class="foot"><span class="brand">ASEAN Flood Early Warning and Prevention</span>'
            f'<span class="src">{s["src"]}</span><span class="pg">{i:02d} / {N}</span></footer></div></section>')
    dots = "".join(f'<button type="button" aria-label="Go to slide {i}"></button>' for i in range(1, N + 1))
    page = ("<!doctype html>\n<html lang=\"en\">\n<head>\n<meta charset=\"utf-8\">\n"
            "<meta name=\"viewport\" content=\"width=device-width, initial-scale=1\">\n"
            "<meta name=\"robots\" content=\"noindex, nofollow\">\n"
            "<title>ASEAN Flood Early Warning and Prevention: slides</title>\n"
            "<meta name=\"description\" content=\"The flood early warning proposal in fifteen slides: what we propose, why, "
            "how, its impact and what it adds to the systems live today.\">\n"
            "<link rel=\"icon\" href=\"/favicon.svg\" type=\"image/svg+xml\">\n"
            "<link rel=\"preconnect\" href=\"https://fonts.googleapis.com\">\n"
            "<link rel=\"preconnect\" href=\"https://fonts.gstatic.com\" crossorigin>\n"
            "<link rel=\"stylesheet\" href=\"https://fonts.googleapis.com/css2?family=Newsreader:ital,opsz,wght@0,6..72,400;"
            "0,6..72,500;0,6..72,600;1,6..72,400&family=IBM+Plex+Sans:wght@400;500;600&family=IBM+Plex+Mono:wght@400;500&display=swap\">\n"
            f"<style>{CSS}</style>\n</head>\n<body>\n<main class=\"deck\" aria-roledescription=\"slide deck\" "
            "aria-label=\"ASEAN Flood Early Warning and Prevention\">\n"
            + "\n".join(parts) +
            "\n</main>\n<nav class=\"ctrl\" aria-label=\"Slide controls\">"
            "<button type=\"button\" class=\"nb prev\" aria-label=\"Previous slide\">&lsaquo;</button>"
            f"<span class=\"count\"><b id=\"cur\">1</b> / {N}</span>"
            "<button type=\"button\" class=\"nb next\" aria-label=\"Next slide\">&rsaquo;</button>"
            "<button type=\"button\" class=\"nb fs\" aria-label=\"Full screen\" title=\"Full screen (F)\">&#x2922;</button>"
            f"<a class=\"nb doc\" href=\"{PROPOSAL}\" target=\"_blank\" rel=\"noopener\">Full proposal &#x2197;</a></nav>\n"
            f"<div class=\"dots\">{dots}</div>\n<p class=\"sr\" id=\"say\" aria-live=\"polite\"></p>\n"
            f"<script>{JS}</script>\n</body>\n</html>\n")
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    open(OUT, "w", encoding="utf-8").write(page)
    print(f"{OUT}: {len(page.encode())} bytes, {N} slides, citations resolved: {len(re.findall(r'#ref-', page))}")


if __name__ == "__main__":
    render()
