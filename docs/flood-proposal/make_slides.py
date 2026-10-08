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
import html, importlib.util, json, os, re, sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from slides_kit import ARROW, bullets, card, hud, icon, render, stat, tile  # noqa: E402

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


# 1 · title
add("ASTIF Call 2026 · AI for Space, Earth, Ocean and Climate Intelligence",
    "ASEAN Flood Early Warning and Prevention",
    '<p class="sub">One system, tested before it goes live, that joins the scattered pieces of flood early warning, built with national '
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
    + tile("GloFAS", "EU Copernicus Emergency Management Service", "Global river-flow and flood-extent forecasts, with outlooks up to seven months ahead")
    + tile("Flood Hub", "Google", "AI river-flood forecasts up to seven days ahead, in every ASEAN country but Singapore")
    + tile("Global Flood Monitoring", "EU Copernicus Emergency Management Service", "Maps of flooded land from every Sentinel-1 radar image, after the fact")
    + tile("Mekong flood forecasts", "Mekong River Commission", "Daily water levels at 22 points on the Mekong in the wet season")
    + tile("Flash Flood Guidance", "WMO, with Viet Nam as the regional centre", "Flash-flood and landslide guidance for Viet Nam, Cambodia, Lao PDR and Thailand")
    + tile("Climate Outlook Forum", "ASEAN Specialised Meteorological Centre", "Seasonal rainfall outlooks, with when the monsoon starts")
    + tile("Weather and climate forecasts", "BMKG, Indonesia", "Rainy-season start for each zone; impact forecasts and AI nowcasts in design, with a pilot around Jakarta")
    + tile("Hydro-meteorological forecasts", "Department of Hydro-Meteorology, Viet Nam", "Machine-learning rain forecasts; flood warnings two to three days ahead")
    + tile("Public alerts", "BMKG, Viet Nam's disaster authority, Thailand's DDPM, People in Need", "Warnings by text, app, cell broadcast, radio and village loudspeakers")
    + '</div><p class="note">…and more in Malaysia, Thailand and the Philippines. Most cover one part. ASEAN\'s 2025 '
      'trend report finds a related problem where separate agencies handle disaster risk and climate adaptation: <q>sectoral scattered data, and data mismatch</q>.</p>',
    src=sources("GLOFASMV", "FLOODHUBCOV", "GFMOPENEO", "MRCFF", "SEAFFGS22", "WMOSEAFFGS22", "ASEANCOF26", "BMKGIBF26", "VNMST25",
                "VISTA25", "VNDMS26", "DDPMCB26", "EWS1294", "ASCC25",
                extra=section_link("2-1-live-systems-today-and-who-runs-them", "Full list: proposal, Section 2.1")))

# 4 · the gap
add("The gap", "Most cover one part. We found none that joins them all.",
    '<div class="split s-gap"><div class="col">'
    '<p class="minihead">What we found missing</p>'
    + bullets(["One chain from the season ahead to the hours before a flood, tested in each basin",
               "A published record, station by station, of how often warnings were right, missed or false",
               "A watch of channel changes and recent forest loss as signs of flood risk. Both are mapped and studied; we found no service that tracks them for flood risk",
               "Guidance that comes with its record of how often such guidance was right"], "list x")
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
    + card("eye", "A watch upstream", "River channels and forests, watched from space; flagged channel changes checked in the field", "ring")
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
               "<b>Each is tested on locked past years,</b> against the agencies' own forecasts where archived, the corrected global ones and simple benchmarks.",
               "<b>At each warning station,</b> the system passes on whichever forecast scores best."])
    + '</div></div>',
    src=section_link("6-methods", "Proposal, Section 6"))

# 8 · how 3: data
add("How · 3", "Built mostly on open data, with a plan if a source is closed",
    '<div class="cols3">'
    f'<div class="pane p-open">{icon("open")}<p class="tag">Open</p>'
    + bullets(["Rain and season forecasts from ECMWF and NOAA", "Satellite rain", "Radar maps of flooded land",
               "Satellite images of rivers and forests", "Terrain and population maps"])
    + f'</div><div class="pane p-agree">{icon("sign")}<p class="tag">By agreement with the agencies</p>'
    + bullets(["River levels at their warning stations, with live feeds", "Their archived forecasts and warnings",
                "Rain gauges, dam releases and river surveys",
               "Forecasters' time, on their existing shifts"])
    + '<p class="pnote">Signed by the end of June 2027. Data stay where the agencies and the law require.</p>'
    f'</div><div class="pane p-closed">{icon("route")}<p class="tag">If a source is closed</p>'
    + bullets(["A basin without agreements is replaced",
               "If no agency in a country agrees, the work there goes on without station forecasts: flood maps, the "
               "river and forest watch, the season outlook and a limited check of the global forecasts",
               "We propose deciding at the mid-term review whether it continues"])
    + '</div></div>',
    src=sources("ECMWFDATA", "NOAAGFS", "NASAOPEN", "SENTINELLEGAL", "VNLAW90",
                extra=section_link("4-4-if-a-source-is-closed", "Proposal, Sections 4.2 to 4.4")))

# 9 · how 4: agents
add("How · 4", "AI agents check, explain and deliver. People decide.",
    bullets(["<b>Machine learning makes every forecast.</b> Language models never do: they are unreliable at numerical forecasting.",
               "<b>Seven agent roles, one job each:</b> data steward, analyst, auditor panel, alert agent, assistant, "
               "river and forest watcher, report writer.",
               "<b>Four safeguards on every release:</b> written only from the record, every figure checked by "
               "software, challenged by four AI auditors, signed by the agency's forecaster.",
               "<b>No AI issues a warning.</b> The agencies keep their mandates."]),
    src=sources("VNLAW90", "IDLAW31", extra=section_link("5-the-ai-ecosystem-agents-that-check-explain-and-deliver", "Proposal, Section 5")),
    cls="figleft", side=hud(FIG["3"]))

# 10 · added value
ROWS = [("GloFAS and Flood Hub", "Corrected with the agencies' live gauge readings and scored at each warning station; the best forecast at each station is passed on"),
        ("Copernicus maps of flooded land, after the fact", "Flood-reach maps from the agencies' station forecasts, checked against these maps and the global flood-extent forecasts"),
        ("Flash Flood Guidance System", "Shown alongside the project's guidance in Viet Nam, not duplicated"),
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
          ("Separate national methods", "One open method any ASEAN member can run")]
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
    '<div class="split s-proof"><div class="col"><p class="minihead">Forecasts are compared with</p>'
    + bullets(["The agencies' own forecasts, where archived", "The global forecasts, corrected with local gauges",
               "Persistence, for river levels: the river stays where it is", "Climatology: what usually happens at this time of year"])
    + '</div><div class="col"><p class="minihead">And scored on</p>'
    + bullets(["River levels: floods caught, missed and falsely warned at the agencies' own warning levels, and timing error",
               "Rain, the rainy season and flood maps: each by its own measure", "Every result published, failures included"])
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
    + bullets(["River and rain gauge records, with live feeds", "Archived forecasts and warnings for the test years",
               "Release data for any large dam",
               "Forecasters' time, on their existing shifts", "Consent to publish scores at their gauges"])
    + '</div><div class="pane"><p class="tag">What they get back</p>'
    + bullets(["Their data checked and joined with every open source", "Forecasts scored station by station",
               "A tested system that their forecasters sign, and can run after the grant", "Trained staff"])
    + '</div><div class="pane"><p class="tag">What lasts</p>'
    + bullets(["Open code, methods and results", "Data-sharing agreements", "A scorecard of the global forecasts"])
    + f'</div></div><p class="final">Nothing goes live untested.</p>'
      f'<p class="cta"><a href="{PROPOSAL}" target="_blank" rel="noopener">Read the full proposal ↗</a></p>',
    src=section_link("12-questions-and-answers", "Proposal, Sections 8 to 12"), cls="closing", bg='<canvas class="flow"></canvas>')

assert len(SLIDES) == N, len(SLIDES)

# ── page ─────────────────────────────────────────────────────────────────────────────────────────────




if __name__ == "__main__":
    render(SLIDES, OUT, title="ASEAN Flood Early Warning and Prevention: slides",
           description="The flood early warning proposal in fifteen slides: what we propose, why, how, its impact "
                       "and what it adds to the systems live today.",
           brand="ASEAN Flood Early Warning and Prevention", proposal=PROPOSAL)
