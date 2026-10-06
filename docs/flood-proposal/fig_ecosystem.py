"""Figures 2 and 3 of the flood proposal as Claude Docs widget modules (one line, single quotes,
literal text ids). Figure 2: the AI ecosystem (daily ring around the shared record, and a band for
each week, month and season). Figure 3: the four safeguards between a draft and a release.

Width checks use the guide's units: 15/600 = 8.5 a character, 13/600 = 7.4, 11.5 = 6.2, and the
10.5 tags with letter spacing about 7.1; a line must fit its box less 24."""
import json

OUT = __import__("os").path.dirname(__import__("os").path.abspath(__file__))
UNITS = {"title": 8.5, "name": 7.4, "line": 6.2, "tag": 7.1}
problems = []


def fits(words, kind, room, where):
    w = len(words.replace("&amp;", "&")) * UNITS[kind]
    if w > room:
        problems.append(f"{where}: '{words}' ~{w:.0f} > {room}")


def t(tid, x, y, words, size=None, weight=None, fill="ink", anchor=None, spacing=None):
    a = f"data-claude-text-id='{tid}' x='{x}' y='{y}'"
    if size: a += f" fontSize='{size}'"
    if weight: a += f" fontWeight='{weight}'"
    if spacing: a += f" letterSpacing='{spacing}'"
    if anchor: a += f" textAnchor='{anchor}'"
    return f"<text {a} fill={{{fill}}}>{words}</text>"


TAG_FILL = {"agent": "agent", "model": "quiet", "human": "human", "gate": "human"}


def node(key, x, y, w, kind, tag, name, l1, l2):
    room = w - 24
    fits(tag, "tag", room, key); fits(name, "name", room, key); fits(l1, "line", room, key); fits(l2, "line", room, key)
    return (f"<g data-claude-anchor='{key}'>{{node({x}, {y}, {w}, '{kind}')}}"
            + t(f"{key}-tag", x + 14, y + 20, tag, 10.5, 600, TAG_FILL[kind], spacing=0.6)
            + t(f"{key}-name", x + 14, y + 40, name, None, 600)
            + t(f"{key}-1", x + 14, y + 58, l1, 11.5, None, "quiet")
            + t(f"{key}-2", x + 14, y + 74, l2, 11.5, None, "quiet") + "</g>")


# ── Figure 2: the ecosystem ───────────────────────────────────────────────────────────────────
TITLE2 = "Machine learning forecasts; AI agents check, explain and deliver; people decide"
fits(TITLE2, "title", 712, "title")
H2 = 772
o = ["export default () => { const edge = 'var(--cds-chart-axis)', grid = 'var(--cds-chart-grid)', tint = 'var(--cds-chart-reference-tint)', "
     "agent = 'var(--cds-chart-categorical-1)', human = 'var(--cds-chart-categorical-3)', ink = 'var(--cds-text-primary)', quiet = 'var(--cds-text-secondary)'; ",
     "const col = k => k === 'agent' ? agent : k === 'model' ? edge : human; ",
     "const node = (x, y, w, k) => <rect x={x} y={y} width={w} height='88' rx='8' fill={k === 'model' ? 'none' : col(k)} fillOpacity={k === 'model' ? 1 : 0.12} stroke={col(k)} strokeWidth={k === 'gate' ? 2.5 : k === 'model' ? 1.25 : 2}/>; ",
     f"return <svg viewBox='0 0 760 {H2}' role='img' aria-label='{TITLE2}' fontSize='13'>",
     "<defs><marker id='eco-arrow' viewBox='0 0 10 10' refX='9' refY='5' markerWidth='6' markerHeight='6' orient='auto-start-reverse'><path d='M0 0L10 5L0 10z' fill={edge}/></marker></defs>",
     t("title", 24, 34, TITLE2, 15, 600),
     t("subtitle", 24, 54, "Numbers give the daily order. Every part reads and writes one shared record", 11.5, None, "quiet")]
# links to the shared record first, so boxes and arrows sit on top of them
spokes = [((116, 208), (276, 256)), ((380, 184), (380, 256)), ((600, 208), (484, 256)), ((552, 316), (512, 316)),
          ((600, 424), (484, 376)), ((380, 448), (380, 376)), ((160, 424), (276, 376)), ((208, 316), (248, 316))]
o.append("<g data-claude-anchor='record-links' fill='none' stroke={grid} strokeWidth='1.5' strokeDasharray='2 4'>"
         + "".join(f"<path d='M{a[0]} {a[1]}L{b[0]} {b[1]}'/>" for a, b in spokes) + "</g>")
# the shared record
o.append("<g data-claude-anchor='shared-record'><rect x='248' y='256' width='264' height='120' rx='8' fill={tint} stroke={edge} strokeWidth='1.25'/>"
         + t("record-name", 380, 288, "Shared record", None, 600, anchor="middle")
         + t("record-1", 380, 308, "Every input, forecast, check,", 11.5, None, "quiet", "middle")
         + t("record-2", 380, 326, "message and answer, logged;", 11.5, None, "quiet", "middle")
         + t("record-3", 380, 344, "flags wait for a person", 11.5, None, "quiet", "middle") + "</g>")
# the daily order
o.append(t("input", 24, 88, "Satellite, weather and river data", 11.5, 600))
arrows = ["M116 96V120", "M208 164L256 140", "M504 140L552 164", "M644 208V272", "M644 360V424", "M552 468L472 492"]
o.append("<g data-claude-anchor='daily-order' fill='none' stroke={edge} strokeWidth='1.25'>"
         + "".join(f"<path d='{d}' markerEnd='url(#eco-arrow)'/>" for d in arrows)
         + "<path d='M288 492L208 468' markerStart='url(#eco-arrow)' markerEnd='url(#eco-arrow)'/>"
         + "<path d='M248 652H288' markerEnd='url(#eco-arrow)'/><path d='M472 652H536' markerEnd='url(#eco-arrow)'/></g>")
# the ring
o += [node("steward", 24, 120, 184, "agent", "AI AGENT", "1 · Data steward", "Checks every input;", "flags doubtful data"),
      node("models", 256, 96, 248, "model", "MACHINE LEARNING", "2 · Forecast and watch models", "Forecast rain, levels, floods;", "spot river and forest change"),
      node("analyst", 552, 120, 184, "agent", "AI AGENT", "3 · Analyst", "Drafts each basin’s", "guidance, with reasons"),
      node("auditors", 552, 272, 184, "agent", "4 AI AGENTS", "4 · Auditor panel", "Challenges every output;", "scores every forecast"),
      node("alert", 552, 424, 184, "agent", "AI AGENT", "5 · Alert agent", "Sends signed guidance", "to designated staff"),
      node("staff", 288, 448, 184, "human", "HUMAN", "Agency staff", "Decide and act: warn,", "send crews, evacuate"),
      node("qa", 24, 424, 184, "agent", "AI AGENT", "6 · Q&amp;A assistant", "Answers questions from", "signed record, in English"),
      node("duty", 24, 272, 184, "gate", "HUMAN GATEWAY", "Duty forecaster", "From the agency; signs", "off every release")]
# each week, month and season
o.append("<g data-claude-anchor='periodic-band'><rect x='24' y='568' width='712' height='144' rx='8' fill='none' stroke={grid} strokeWidth='1.5' strokeDasharray='6 5'/>"
         + t("band-name", 40, 590, "Each week, month and season", 11.5, 600)
         + t("band-note", 232, 590, "Built from the record, checked by the auditor panel, signed off by a person", 11.5, None, "quiet") + "</g>")
fits("Built from the record, checked by the auditor panel, signed off by a person", "line", 736 - 232, "band-note")
o += [node("watcher", 40, 608, 208, "agent", "AI AGENT", "River and forest watcher", "Checks what the models spot;", "sends it for field checks"),
      node("reporter", 288, 608, 184, "agent", "AI AGENT", "Report writer", "Weekly, monthly and", "season reports"),
      node("managers", 536, 608, 184, "human", "HUMAN", "Managers and agencies", "Plan maintenance, crews", "and land-use decisions")]
# the human gateway on each release path
o.append("<g data-claude-anchor='sign-off-alerts'><path d='M644 383l9 9l-9 9l-9 -9z' fill={human}/>"
         + t("sign-off-alerts", 658, 396, "sign-off", 11, 600) + "</g>")
o.append("<g data-claude-anchor='sign-off-reports'><path d='M504 643l9 9l-9 9l-9 -9z' fill={human}/>"
         + t("sign-off-reports", 504, 634, "sign-off", 11, 600, anchor="middle") + "</g>")
# key
ly = 744
o.append("<g data-claude-anchor='key'>"
         f"<rect x='24' y='{ly - 10}' width='14' height='12' rx='3' fill={{agent}} fillOpacity='0.12' stroke={{agent}} strokeWidth='1.5'/>"
         + t("key-agent", 44, ly, "AI agent", 11.5, None, "quiet")
         + f"<rect x='106' y='{ly - 10}' width='14' height='12' rx='3' fill='none' stroke={{edge}} strokeWidth='1.25'/>"
         + t("key-ml", 126, ly, "Machine learning", 11.5, None, "quiet")
         + f"<rect x='237' y='{ly - 10}' width='14' height='12' rx='3' fill={{human}} fillOpacity='0.12' stroke={{human}} strokeWidth='1.5'/>"
         + t("key-human", 257, ly, "Human", 11.5, None, "quiet")
         + f"<path d='M307 {ly - 11}l7 7l-7 7l-7 -7z' fill={{human}}/>"
         + t("key-sign-off", 320, ly, "Human sign-off", 11.5, None, "quiet")
         + f"<path d='M419 {ly - 4}H447' fill='none' stroke={{edge}} strokeWidth='1.25' markerEnd='url(#eco-arrow)'/>"
         + t("key-daily", 453, ly, "Daily order", 11.5, None, "quiet")
         + f"<path d='M533 {ly - 4}H561' fill='none' stroke={{grid}} strokeWidth='1.5' strokeDasharray='2 4'/>"
         + t("key-record", 567, ly, "Reads, writes the record", 11.5, None, "quiet") + "</g>")
fits("Reads, writes the record", "line", 736 - 567, "key-record")
o.append("</svg>; };")
code2 = "".join(o)

# ── Figure 3: the four safeguards ─────────────────────────────────────────────────────────────
TITLE3 = "Every release passes four safeguards; the last is the agency’s own forecaster"
fits(TITLE3, "title", 712, "title3")
H3 = 608
r = ["export default () => { const edge = 'var(--cds-chart-axis)', grid = 'var(--cds-chart-grid)', tint = 'var(--cds-chart-reference-tint)', "
     "agent = 'var(--cds-chart-categorical-1)', human = 'var(--cds-chart-categorical-3)', ink = 'var(--cds-text-primary)', quiet = 'var(--cds-text-secondary)'; ",
     "const col = k => k === 'agent' ? agent : k === 'human' ? human : edge; ",
     "const step = (y, h, k) => <rect x='200' y={y} width='360' height={h} rx='8' fill={k === 'agent' || k === 'human' ? col(k) : 'none'} fillOpacity={k === 'agent' || k === 'human' ? 0.12 : 1} stroke={col(k)} strokeWidth={k === 'human' ? 2.5 : k === 'agent' ? 2 : 1.25}/>; ",
     f"return <svg viewBox='0 0 760 {H3}' role='img' aria-label='{TITLE3}' fontSize='13'>",
     "<defs><marker id='rel-arrow' viewBox='0 0 10 10' refX='9' refY='5' markerWidth='6' markerHeight='6' orient='auto-start-reverse'><path d='M0 0L10 5L0 10z' fill={edge}/></marker>"
     "<marker id='rel-stop-arrow' viewBox='0 0 10 10' refX='9' refY='5' markerWidth='6' markerHeight='6' orient='auto-start-reverse'><path d='M0 0L10 5L0 10z' fill={human}/></marker></defs>",
     t("title", 24, 34, TITLE3, 15, 600),
     t("subtitle", 24, 54, "How guidance or a report is checked before it reaches anyone", 11.5, None, "quiet")]
# connectors: down the steps; a failed figure check back to the draft; the gateway can stop a release
r.append("<g data-claude-anchor='connectors' fill='none' stroke={edge} strokeWidth='1.25'>"
         "<path d='M380 152V176' markerEnd='url(#rel-arrow)'/><path d='M380 248V272' markerEnd='url(#rel-arrow)'/>"
         "<path d='M380 344V368' markerEnd='url(#rel-arrow)'/><path d='M380 440V464' markerEnd='url(#rel-arrow)'/></g>")
r.append("<g data-claude-anchor='back-to-draft' fill='none' stroke={edge} strokeWidth='1.25' strokeDasharray='4 4'>"
         "<path d='M200 212H150V116H200' markerEnd='url(#rel-arrow)'/></g>")
r.append(t("fails-1", 142, 158, "fails a check:", 11.5, None, "quiet", "end") + t("fails-2", 142, 174, "back to the draft", 11.5, None, "quiet", "end"))
r.append("<g data-claude-anchor='stopped'><path d='M560 404H594' fill='none' stroke={human} strokeWidth='1.5' markerEnd='url(#rel-stop-arrow)'/>"
         + t("stopped-1", 602, 400, "stopped:", 11.5, 600) + t("stopped-2", 602, 416, "nothing goes out", 11.5, None, "quiet") + "</g>")
fits("nothing goes out", "line", 736 - 602, "stopped-2")
steps = [("draft", "agent", "AI AGENT", "1. Grounded draft", "From the shared record; numbers come from queries"),
         ("figure-check", "model", "SOFTWARE", "2. Figure check", "Every number, date and place must match the record"),
         ("auditors", "agent", "4 AI AGENTS", "3. Auditor panel", "Four roles challenge the draft; doubts become flags"),
         ("gateway", "human", "HUMAN · AGENCY FORECASTER", "4. Human gateway", "Duty forecaster reviews flags, then signs or stops it")]
for k, (key, kind, tag, name, line) in enumerate(steps):
    y = 80 + 96 * k
    for words, unit in ((tag, "tag"), (name, "name"), (line, "line")):
        fits(words, unit, 360 - 24, key)
    r.append(f"<g data-claude-anchor='step-{key}'>{{step({y}, 72, '{kind}')}}"
             + t(f"{key}-tag", 214, y + 20, tag, 10.5, 600, {"agent": "agent", "model": "quiet", "human": "human"}[kind], spacing=0.6)
             + t(f"{key}-name", 214, y + 40, name, None, 600)
             + t(f"{key}-line", 214, y + 58, line, 11.5, None, "quiet") + "</g>")
r.append("<g data-claude-anchor='step-released'>{step(464, 56, 'plain')}"
         + t("released-name", 214, 488, "Released", None, 600)
         + t("released-line", 214, 507, "To designated staff, with sources and signer’s role", 11.5, None, "quiet") + "</g>")
r.append("<g data-claude-anchor='log'><rect x='24' y='544' width='712' height='40' rx='8' fill={tint} stroke={grid} strokeWidth='1.25'/>"
         + t("log", 380, 569, "Every step is logged: each release can be traced to its sources and its signer", 11.5, None, "ink", "middle") + "</g>")
fits("Every step is logged: each release can be traced to its sources and its signer", "line", 712 - 24, "log")
r.append("</svg>; };")
code3 = "".join(r)

for name, code in (("fig_ecosystem.json", code2), ("fig_release.json", code3)):
    assert '"' not in code, name
    ids = [s.split("'")[1] for s in code.split("data-claude-text-id=")[1:]]
    assert len(ids) == len(set(ids)), (name, "duplicate text ids")
    json.dump({"code": code}, open(f"{OUT}/{name}", "w"), ensure_ascii=False)
    print(name, len(code), "chars,", len(ids), "text ids")
print("width problems:", problems or "none")
