"""Build the slide version of the fire and haze proposal, openstudy.id/fire-haze-proposal/slides/.

    python3 docs/karhutla-proposal/build_v4.py      # proposal text -> sections_v4.json
    python3 docs/karhutla-proposal/make_slides.py   # -> openstudy/public/fire-haze-proposal/slides/index.html

Fifteen 16:9 slides with the same look and controls as the flood deck (docs/slides_kit.py). The six figures are the
proposal's own, drawn by make_page.py's functions; citations are written as {KEY} and resolved to the proposal's
reference numbers; every number a slide quotes is checked against the proposal text, so the build fails if the two
drift apart. The title slide's grid of squares is an illustration, and says so.
"""
import json, math, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
from slides_kit import ARROW, bullets, card, hud, icon, render, stat, tile  # noqa: E402

OUT = os.path.join(HERE, "..", "..", "openstudy", "public", "fire-haze-proposal", "slides", "index.html")
PROPOSAL = "/fire-haze-proposal/"
SECTIONS = json.load(open(os.path.join(HERE, "sections_v4.json"), encoding="utf-8"))
TEXT = "\n".join(md for _, md in SECTIONS)


def top_part(path, marker):
    """Run a generator's definitions only (everything above `marker`), so nothing is written."""
    src = open(path, encoding="utf-8").read().split(marker, 1)[0]
    ns = {"__file__": path, "__name__": "defs_only"}
    cwd, argv = os.getcwd(), sys.argv
    try:
        os.chdir(HERE); sys.path.insert(0, HERE); sys.argv = [path]
        exec(src, ns)
    finally:
        os.chdir(cwd); sys.argv = argv
    return ns


PAGE = top_part(os.path.join(HERE, "make_page.py"), "\nPLACED = set()")
FIG = {"1": open(os.path.join(HERE, "fig_integration_fire.svg"), encoding="utf-8").read(),
       "2": PAGE["fig1"](), "3": PAGE["ecosystem_svg"](title=True, uid="fig2eco"),
       "4": PAGE["release_svg"](title=True, uid="fig3rel"), "5": PAGE["fig2"](), "6": PAGE["fig3"]()}
slug = PAGE["slug"]


def ref_numbers():
    refs = top_part(os.path.join(HERE, "build_v4.py"), "\nS = []")["REFS"]
    lines = dict(SECTIONS)["references"].split("\n")[2:]
    by_text = {re.sub(r"^\d+\. ", "", l): int(l.split(".", 1)[0]) for l in lines}
    return {k: by_text[v] for k, v in refs.items() if v in by_text}


NUM = ref_numbers()


def sources(*keys, extra=""):
    nums = sorted({NUM[k] for k in keys})
    links = " ".join(f'<a href="{PROPOSAL}#ref-{n}" target="_blank" rel="noopener">[{n}]</a>' for n in nums)
    return " · ".join(p for p in (("Sources " + links) if nums else "", extra) if p)


def section_link(heading, label):
    return f'<a href="{PROPOSAL}#{slug(heading)}" target="_blank" rel="noopener">{label}</a>'


# Every number or date a slide states must appear in the proposal itself.
FACTS = ["USD 16.1 billion, 1.9% of its economy", "between 12,000 and 100,000 early deaths", "113,336", "647 schools",
         "26 August 2026", "20,928 hotspots", "1,278", "AUC 0.87", "0.78 for the index", "0.91 and 0.90", "about 1 in 5",
         "1 in 25", "fire followed 2% of the time", "61% of smoky days", "70% was required", "47% of their next fires",
         "April 2027 to March 2028", "June to October 2027", "July to December 2027",
         "trialled from January 2028", "checkpoint in March 2028", "from June 2028", "from January 2029", "up to seven days",
         "burn about one time in ten", "millions of past days and places", "sectoral scattered data, and data mismatch",
         "AI for Space, Earth, Ocean and Climate Intelligence", "Manggala Agni", "helicopters and water bombers",
         "re-wet first", "runs on an ordinary server", "unreliable at numerical forecasting", "about 28 km"]
missing = [f for f in FACTS if f not in TEXT]
assert not missing, f"slide facts not found in the proposal: {missing}"


# ── the title slide's illustration: a grid of squares, a few of them glowing with the chance of fire ──────────────
def risk_grid():
    cols, rows, cell, gap = 48, 7, 22, 3
    height = rows * (cell + gap) + 4
    clusters = [(31, 3.2, 3.0, 1.0), (38.5, 5.4, 2.4, .8), (13, 2.2, 2.8, .66), (22, 6.2, 2.2, .5), (44, 1.6, 1.9, .5)]
    cells = []
    for r in range(rows):
        for c in range(cols):
            v = sum(a * math.exp(-((c - cx) ** 2 + ((r - cy) * 1.5) ** 2) / (2 * sd * sd)) for cx, cy, sd, a in clusters)
            v += ((c * 7349 + r * 1931) % 97) / 97 * .12
            cells.append((v, c, r))
    ranked = sorted(cells, reverse=True)
    top = ranked[:3]
    hot = {(c, r) for _, c, r in ranked[:int(len(cells) * .03)]}             # the riskiest 3%: the watch list
    warm = {(c, r): i for i, (_, c, r) in enumerate(ranked[len(hot):len(hot) + int(len(cells) * .17)])}
    out = [f'<svg class="riskgrid" viewBox="0 0 1200 {height}" aria-hidden="true"><defs>'
           '<linearGradient id="scan" x1="0" x2="1"><stop offset="0" stop-color="#4FD8C0" stop-opacity="0"/>'
           '<stop offset=".85" stop-color="#4FD8C0" stop-opacity=".16"/><stop offset="1" stop-color="#4FD8C0" stop-opacity=".5"/></linearGradient></defs>']
    for v, c, r in cells:
        x, y = c * (cell + gap) + 1.5, r * (cell + gap) + 3
        if (c, r) in hot:
            out.append(f'<rect class="h" x="{x}" y="{y}" width="{cell}" height="{cell}" rx="2"/>')
        elif (c, r) in warm:
            op = round(.55 - .45 * warm[(c, r)] / max(1, len(warm) - 1), 2)
            out.append(f'<rect class="w" x="{x}" y="{y}" width="{cell}" height="{cell}" rx="2" fill-opacity="{op}"/>')
        else:
            out.append(f'<rect class="q" x="{x}" y="{y}" width="{cell}" height="{cell}" rx="2"/>')
    for v, c, r in top:
        cx, cy = c * (cell + gap) + 1.5 + cell / 2, r * (cell + gap) + 3 + cell / 2
        out.append(f'<circle class="ping" cx="{cx}" cy="{cy}" r="9"/>')
    out.append(f'<rect class="scan" x="-90" y="0" width="90" height="{height}" fill="url(#scan)"/></svg>')
    lead = top[0]
    return "".join(out), (lead[1] * (cell + gap) + 1.5 + cell / 2) / 1200, height


GRID, LEAD_X, GRID_H = risk_grid()

FIRE_CSS = """
.riskgrid{width:100%;height:100%;overflow:visible}
.riskgrid .q{fill:none;stroke:color-mix(in srgb,var(--accent) 16%,transparent);stroke-width:1}
.riskgrid .w{fill:var(--locus)}
.riskgrid .h{fill:var(--watch);filter:drop-shadow(0 0 6px rgba(255,140,105,.75))}
.riskgrid .ping{fill:none;stroke:var(--watch);stroke-width:1.5;transform-box:fill-box;transform-origin:center}
.riskgrid .scan{opacity:.9}
.gl{position:absolute;font-family:var(--mono);font-size:calc(var(--u)*.86);letter-spacing:.14em;text-transform:uppercase}
.gl-what{left:calc(var(--u)*4.6);top:calc(var(--u)*-2.2);color:var(--faint)}
.gl-watch{top:calc(var(--u)*-2.2);color:var(--watch);transform:translateX(-50%);white-space:nowrap}
html:not(.still) .riskgrid .ping{animation:pulse 2.4s ease-out 1.2s infinite}
html:not(.still) .slide.on .riskgrid .scan{animation:sweep 5.5s linear .4s infinite}
html:not(.still) .slide.on .riskgrid .w,html:not(.still) .slide.on .riskgrid .h{animation:fade 1.4s ease .3s both}
@keyframes sweep{from{transform:translateX(0)}to{transform:translateX(1300px)}}
@media (max-width:820px),(max-height:500px){.gl{position:static;display:block;margin-top:6px;transform:none;font-size:10px}.gl-watch{white-space:normal}.hero .hydrowrap{aspect-ratio:auto;margin-bottom:12px}.riskgrid{height:auto;overflow:hidden}}
.proof .stat{padding:calc(var(--u)*1.3) calc(var(--u)*2)}.proof .stat .num{font-size:calc(var(--u)*4.6)}
"""
# The grid sits in the flow below the chips, held at the foot of the slide: a title or subtitle that wraps to more
# lines pushes it down instead of sliding the chips over its labels.
FIRE_CSS += ("@media (min-width:821px) and (min-height:501px){.hero .hydrowrap{position:relative;bottom:auto;flex:none;"
             f"aspect-ratio:1200/{GRID_H};margin:auto calc(var(--u)*-4.6) calc(var(--u)*2)}}"
             ".hero .chips{margin-bottom:calc(var(--u)*3.4)}}\n")

# ── the slides ─────────────────────────────────────────────────────────────────────────────────────────
SLIDES = []


def add(kicker, title, body, src="", cls="", bg="", side=""):
    SLIDES.append(dict(kicker=kicker, title=title, body=body, src=src, cls=cls, bg=bg, side=side))


# 1 · title
add("ASTIF Call 2026 · AI for Space, Earth, Ocean and Climate Intelligence",
    "ASEAN Fire and Haze Early Warning",
    '<p class="sub">One system, tested before it goes live, that joins the scattered pieces of fire and haze early warning: forecasts of fire, '
    'peat dryness and smoke, checked by AI agents and brought to the people who act.</p>'
    '<div class="chips">'
    '<div class="chip"><b>First phase · 1 year</b><span>April 2027 to March 2028</span></div>'
    '<div class="chip"><b>2 regions</b><span>Parts of Southern ASEAN and the Mekong region</span></div>'
    '<div class="chip"><b>Checkpoint</b><span>March 2028: live use only where targets are met</span></div></div>'
    f'<div class="hydrowrap">{GRID}<span class="gl gl-what">Illustration · each square about 28 km across</span>'
    f'<span class="gl gl-watch" style="left:{LEAD_X * 100:.1f}%">Watch list: the riskiest squares, one to three days ahead</span></div>'
    '<p class="hint">Use ← → to move · F for full screen</p>',
    src=sources("ASTIF", extra="Draft for discussion · October 2026"), cls="hero",
    bg='<canvas class="flow" data-mode="embers"></canvas>')

# 2 · why
add("Why it matters", "Smoke from fires harms health, schooling and economies",
    '<div class="stats">'
    + stat("USD 16.1 billion", "cost of Indonesia's 2015 fires: 1.9% of its economy", 16.1, dec=1, pre="USD ", suf=" billion")
    + stat("12,000–100,000", "early deaths estimated from the 2015 smoke in Indonesia, Malaysia and Singapore, depending on the method")
    + stat("113,336", "cases of breathing infections linked to the fires by Indonesia's health ministry, by 9 September 2026", 113336, comma=True)
    + stat("647", "schools closed in Sarawak for a week, in 2026", 647)
    + '</div><p class="punch">Fires are seen within hours, and fire danger is rated days ahead. What we found missing is a chance of fire for each place, tested on ASEAN\'s own fire seasons, with its record published.</p>',
    src=sources("WB16", "CRIPPA16", "KOPLITZ16", "ANT", "MS"))

# 3 · live today
add("What exists today", "The pieces already exist, and they are live",
    '<div class="tiles">'
    + tile("FIRMS fire alerts", "NASA, with Japan's Himawari", "Free satellite fire alerts within hours")
    + tile("Haze and hotspot maps", "ASEAN Specialised Meteorological Centre", "Daily regional maps, and haze alerts: its highest raised on 26 August 2026")
    + tile("ASEAN Fire Alert Tool", "ASEAN Secretariat programme, funded by IFAD", "Hotspot alerts by phone for land that users register")
    + tile("Probability of Fire", "ECMWF, Europe's weather centre", "A global machine-learning forecast of fire")
    + tile("Fire danger and smoke", "Europe's Copernicus services", "A global fire-weather index, and smoke forecasts from fires already detected")
    + tile("SiPongi+", "Ministry of Forestry, Indonesia", "Forest and land fire monitoring")
    + tile("SPARTAN danger rating", "BMKG, Indonesia", "Fire-danger ratings up to seven days ahead")
    + tile("Fire Danger Rating System", "Malaysian Meteorological Department", "Ratings for Malaysia and for the whole region")
    + tile("FireWatch Việt Nam · GISTDA", "Viet Nam's forestry and forest protection department · Thailand's space agency", "Satellite fire data, danger forecasts and weekly fire-risk forecasts")
    + '</div><p class="note">…a danger rating system commissioned in the Philippines, and AI that detects fires in Indonesia and Viet Nam. Each '
      'covers part of the work. ASEAN\'s 2025 trend report finds a related problem where separate agencies handle disaster risk and climate adaptation: <q>sectoral scattered data, and data mismatch</q>.</p>',
    src=sources("FIRMS", "JAXA", "ASMCH", "ASMC", "FAT", "MCNORTON24", "CEMS", "CAMS", "SIP", "SP", "MM", "FW", "GIS", "GISW", "ASCC25",
                extra=section_link("2.1 Live systems today, and who runs them", "Full list: proposal, Section 2.1")))

# 4 · the gap
add("The gap", "Each covers part of the work. We found none that joins them all.",
    '<div class="split s-gap"><div class="col">'
    '<p class="minihead">What we found missing</p>'
    + bullets(["A chance of fire for each place and day, tested on ASEAN's own fire seasons, with its record published",
               "A satellite measure of peat dryness, checked against water levels",
               "Smoke warnings that include fires not yet burning",
               "One forecast, scored the same way in every country",
               "Automated checks of the data and forecasts before release, and warnings sent before fire to the person who can act"], "list x")
    + '<blockquote>On 3 October 2026 alone, Indonesia counted <b>20,928 hotspots</b> at all confidence levels, and only '
      '1,278 at high confidence. Staff must judge which of these need crews.</blockquote></div>'
    f'<div class="col fig">{hud(FIG["1"])}<p class="cap">Top: today. Bottom: with this project.</p></div></div>',
    src=sources("DB", extra=section_link("2.2 Where the gaps are", "Proposal, Section 2.2")))

# 5 · what we propose
add("What we propose", "One open system, end to end",
    '<p class="lead">In one year, join the pieces into one system, and build and trial it with fire and disaster agencies '
    'in Southern ASEAN and the Mekong region.</p><div class="cards four">'
    + card("record", "One shared record", "Every source in one place, checked as it arrives and kept as it was known", "ring")
    + card("flame", "Three forecasts", "The chance of fire in each area, one to three days ahead; how dry the peat is; "
           "which towns smoke is likely to reach", "ring")
    + card("agents", "AI agents that check and deliver", "They check every input, challenge every briefing, and send each "
           "staff member the warnings for their own area", "ring")
    + card("person", "A person who signs, and is accountable", "No briefing, alert or report goes out until the person on duty signs it off; "
           "no agent issues a public warning", "ring")
    + '</div>',
    src=section_link("4. How the project joins the scattered pieces", "Proposal, Sections 3 and 4"))

# 6 · how 1: framework
add("How · 1", "From conditions to harm, and where early warning acts",
    f'<div class="split s-fig"><div class="col fig">{hud(FIG["2"])}</div><div class="col">'
    + bullets(["<b>Forecasts three links:</b> how dry the peat is, where fire is likely, and where the smoke will go.",
               "<b>Each supports a decision that can break the chain earlier:</b> re-wetting the driest peat, moving crews and "
               "aircraft before fires spread, and warning schools and clinics before the smoke arrives."])
    + '</div></div>',
    src=section_link("4.1 From conditions to harm, and where early warning acts", "Proposal, Section 4.1"))

# 7 · how 2: the daily pipeline
add("How · 2", "One daily pipeline, from satellite data to scored warnings",
    bullets(["<b>Machine learning makes every forecast:</b> gradient-boosted trees, learned from millions of past days and places.",
               "<b>Honest percentages:</b> calibrated so that places given 10% burn about one time in ten.",
               "<b>Scored every day</b> against the fires that satellites later detect, and retrained each year."]),
    src=section_link("6. Methods", "Proposal, Section 6"), cls="figleft", side=hud(FIG["5"]))

# 8 · how 3: data
add("How · 3", "Built on open data, with a plan if a source is closed",
    '<div class="cols3">'
    f'<div class="pane p-open">{icon("open")}<p class="tag">Open · always available</p>'
    + bullets(["Satellite fire detections, from NASA", "Weather records and forecasts, from Copernicus and NOAA", "Rainfall, from CHIRPS",
               "Peat depth and land cover", "Air quality in Singapore, and from OpenAQ"])
    + f'</div><div class="pane p-agree">{icon("sign")}<p class="tag">By agreement with the agencies</p>'
    + bullets(["Water levels in peat", "Station and rain-gauge records", "Reports of fires on the ground", "Staff time in the trial seasons"])
    + '<p class="pnote">Agency data stay on servers in the region, where their owners\' agreements say.</p>'
    f'</div><div class="pane p-closed">{icon("route")}<p class="tag">If a source is closed</p>'
    + bullets(["The forecasts still run: the first version was built and tested on free public data alone",
               "Without water levels, the peat map is published as untested against the ground",
               "Without a region's agencies, there is no trial with staff there, and no live use after the checkpoint"])
    + '</div></div>',
    src=sources("NASAOPEN", "CDSCCBY", "NOAAGFS", "CHIRPSPAGE", "PEATMAP", "WC", "NEA", "OAQLIC", "OS1",
                extra=section_link("4.4 If a source is closed", "Proposal, Sections 4.2 to 4.4")))

# 9 · how 4: agents
add("How · 4", "AI agents check, explain and deliver. People decide.",
    bullets(["<b>Machine learning makes every forecast.</b> Language models only explain, check and deliver it: they are unreliable at numerical forecasting.",
             "<b>Six agent roles, one job each:</b> data steward, analyst, auditor panel, alert agent, assistant, report writer.",
             "<b>Four safeguards on every release:</b> written only from the record, every figure checked by software, challenged "
             "by four AI auditors, signed off by a person who is accountable.",
             "<b>No agent issues a public warning.</b> The agencies with that duty decide."]),
    src=sources("RAMESH25", extra=section_link("5. The AI ecosystem: agents that check, explain and deliver", "Proposal, Section 5")),
    cls="figleft", side=hud(FIG["3"]))

# 10 · proof: the first version
add("Proof · Southern ASEAN, on seasons it never learned from", "The first version: what works, and what does not",
    '<div class="stats">'
    + stat("AUC 0.87", "One day ahead. AUC runs from 0 to 1: 1 is perfect, 0.5 is no better than chance. "
           "The standard fire-weather index scores 0.78", verdict=("pass", "Good"))
    + stat("0.91 and 0.90", "AUC in 2015 and 2019, the two worst seasons since 2012, which it never learned from. "
           "Those seasons had more continuing fire, which is easier to foresee", verdict=("pass", "Good"))
    + stat("1 in 5", "of the riskiest 5% of areas each day had fire the next day: far better than a random pick (1 in 25), "
           "but only a little better than watching last week's fires (1 in 6)", verdict=("none", "Mixed"))
    + stat("2% → 2%", "Its percentages matched what happened: where it said about 2%, fire followed 2% of the time, one day ahead "
           "on past seasons. Live data are checked in the trial season", verdict=("pass", "Good"))
    + '</div><p class="punch small"><span class="vd fail">Failed</span>Tracing haze to its source: 61% agreement, where 70% was '
      'required. Ranking whole seasons: it put all seven in the right order, but seven seasons are too few to pass the test as set. '
      'Both results are published.</p>',
    src=sources("OS1", extra=section_link("7. Results so far: the first version", "Proposal, Section 7")), cls="proof")

# 11 · added value
ROWS = [("NASA and Himawari fire detections", "Used as the inputs and the record of fire, with likely false alarms removed and counted"),
        ("National fire-danger ratings", "A percentage chance of fire for each area, with its record of how often it came true"),
        ("ASEAN Fire Alert Tool: hotspot alerts, and risk notices from the danger rating", "A tested chance of fire before hotspots appear, for its risk notices"),
        ("Copernicus smoke forecasts, from fires already detected", "Warnings of which towns smoke is likely to reach, including from fires the forecast expects"),
        ("Weather-based peat ratings; Indonesia's peat sensors, reported out of action", "A satellite peat-dryness map, checked against water levels where they exist"),
        ("ECMWF's global Probability of Fire", "A forecast tested on ASEAN's own seasons and open to every ASEAN agency, compared with ECMWF's where it can be obtained")]
add("Added value", "What this adds to the systems live today",
    '<div class="vs"><div class="vshead"><span>Live today</span><span></span><span>This project adds</span></div>'
    + "".join(f'<div class="vsrow"><div class="was">{a}</div>{ARROW}<div class="adds">{b}</div></div>' for a, b in ROWS)
    + '</div><p class="punch small">It adds to the live systems. It replaces none.</p>',
    src=sources("JUBI", "POF", extra=section_link("4.5 What the project reuses, and what it builds", "Proposal, Sections 2.1 and 4.5")))

# 12 · what sets it apart
add("What is different", "Three things set it apart",
    '<div class="cards three">'
    + card("layers", "One system in place of scattered pieces", "Every source in one shared record, and one set of forecasts and warnings from it")
    + card("target", "Forecasts tested in the open", "A chance of fire for each area, with a public record of how often it came true, for each country")
    + card("agents", "AI agents that bring each warning to the person who acts", "They check, explain and deliver every forecast; a person signs off every release")
    + '</div><div class="banner ring"><b>And a separate watch list for quiet places.</b> Among places with no fire that week, '
      'ranked across three test years, the riskiest tenth held 47% of their next fires: nearly half, where a random pick would hold '
      'a tenth. A daily list for them is still to be tested.</div>',
    src=section_link("8. What is new", "Proposal, Section 8"))

# 13 · impact
WHO = [("Duty officers", "Start each day with the warnings for their own area, and the reasons"),
       ("Indonesia's disaster agencies", "Station helicopters and water bombers where fires are likely"),
       ("Forestry crews (Manggala Agni)", "Patrol the riskiest places and position crews before fires spread"),
       ("Indonesia's peat agency", "Use the peat map to choose where to re-wet first"),
       ("Schools and health services", "Prepare closures, masks and clinics before the smoke arrives"),
       ("Viet Nam's forest protection offices", "Warn of danger between weather stations, and protect U Minh's peat")]
add("Impact", "What one to three days of warning lets people do",
    '<div class="shifts wide">'
    + "".join(f'<div class="shift"><span class="from">{a}</span>{ARROW}<span class="into">{b}</span></div>' for a, b in WHO)
    + '</div><p class="honest">We found no study that measures how many lives or dollars a fire warning saves in this region, '
      'so we do not claim a number. We measure hits and misses, warning time, trust, use and time to action.</p>',
    src=section_link("9. Expected outcomes and impact", "Proposal, Section 9"))

# 14 · work plan
add("Work plan", "One year. Nothing goes live untested.",
    f'<div class="split s-plan"><div class="col fig">{hud(FIG["6"])}</div><div class="col"><ol class="miles">'
    '<li><b>April 2027</b><span>Agents built, the data steward and the auditor panel first</span></li>'
    '<li><b>June – Oct 2027</b><span>Southern ASEAN trial season: checked every day, not sent out as warnings</span></li>'
    '<li><b>July – Dec 2027</b><span>Mekong forecast built; its trial from January 2028</span></li>'
    '<li class="key"><b>March 2028</b><span>Checkpoint: targets met, or no live use</span></li>'
    '<li><b>June 2028 · Jan 2029</b><span>Live use where targets are met, in a second phase if supported</span></li>'
    '</ol></div></div>',
    src=section_link("10. Work plan", "Proposal, Section 10"))

# 15 · close
add("What it takes", "What it takes, and what it leaves behind",
    '<div class="cols3 close">'
    '<div class="pane"><p class="tag">From the agencies</p>'
    + bullets(["Staff to use and review the warnings in the trial seasons", "Water levels in peat, and station records, where they exist",
               "Reports of fires on the ground", "Time to test and review the results, from the first month"])
    + '</div><div class="pane"><p class="tag">What they get back</p>'
    + bullets(["Tested forecasts for their own area, with their record", "Briefings, alerts and an assistant that answers from the record",
               "Training for agency staff"])
    + '</div><div class="pane"><p class="tag">What lasts</p>'
    + bullets(["Open code, agent instructions and data", "Published scores for each country, season and agent",
               "A daily system whose forecast runs on an ordinary server, for a partner agency to run"])
    + f'</div></div><p class="final">Nothing goes live untested.</p>'
      f'<p class="cta"><a href="{PROPOSAL}" target="_blank" rel="noopener">Read the full proposal ↗</a></p>',
    src=section_link("13. Questions and answers", "Proposal, Sections 9 to 13"), cls="closing",
    bg='<canvas class="flow" data-mode="embers"></canvas>')

assert len(SLIDES) == 15, len(SLIDES)
FIRE_CSS += ".shifts.wide{flex:1;align-content:center}.shifts.wide .shift{grid-template-columns:28fr 6fr 66fr}\n"

if __name__ == "__main__":
    render(SLIDES, OUT, title="ASEAN Fire and Haze Early Warning: slides",
           description="The fire and haze early warning proposal in fifteen slides: what we propose, why, how, its impact "
                       "and what it adds to the systems live today.",
           brand="ASEAN Fire and Haze Early Warning", proposal=PROPOSAL, extra_css=FIRE_CSS)
