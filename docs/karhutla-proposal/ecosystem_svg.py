"""The AI ecosystem diagram, drawn once for both the proposal page (Figure 2) and the explainer page.

A ring in daily order (data steward, forecast models, analyst, auditor panel, alert agent, the staff
who act, the Q&A assistant), with the person on duty at the left edge, around one shared record
that every part reads and writes. Below it, a band for what happens each week, month and season:
the report writer and the managers and ASEAN bodies who read its reports. Each part carries a tag on its top edge: AI agent, machine
learning, or human. Colours come from CSS variables (--accent, --fig-edge, --ink,
--muted, --grid, --locus, --ground) so the page's theme and print style recolour it.

    from ecosystem_svg import ecosystem_svg
    ecosystem_svg(title=True)          # the proposal figure, with its own title and subtitle
    ecosystem_svg(interactive=True)    # the explainer: each node is focusable and carries data-key
"""
import html

TITLE = "Machine learning forecasts; AI agents check, explain and deliver; people decide"
SUBTITLE = "Numbers give the daily order. Every part reads and writes one shared record"

W, NODE_W, NODE_H = 760, 184, 72
# key, kind, tag, name, two short lines, top-left corner
NODES = [
    ("steward", "agent", "AI agent", "1 · Data steward", ("Checks every input;", "holds bad data back"), (24, 56)),
    ("models", "model", "Machine learning", "2 · Forecast models", ("Chance of fire, peat", "dryness, smoke reach"), (288, 32)),
    ("analyst", "agent", "AI agent", "3 · Analyst", ("Drafts each province's", "briefing, with reasons"), (552, 56)),
    ("auditors", "agent", "4 AI agents", "4 · Auditor panel", ("Challenges every output;", "scores every forecast"), (552, 200)),
    ("alert", "agent", "AI agent", "5 · Alert agent", ("Sends each person", "their area's warnings"), (552, 344)),
    ("staff", "people", "Human", "Agency staff", ("Decide and act: crews,", "patrols, notices"), (288, 368)),
    ("qa", "agent", "AI agent", "6 · Q&A assistant", ("Answers questions from", "the record, in English"), (24, 344)),
    ("duty", "people", "Human gateway", "Person on duty", ("Signs off every release;", "accountable for it"), (24, 200)),
    # the periodic band, below the daily ring
    ("reporter", "agent", "AI agent", "7 · Report writer", ("Weekly, monthly and", "season reports"), (40, 500)),
    ("managers", "people", "Human", "Managers, ASEAN bodies", ("Plan crews and budgets;", "track how warnings work"), (288, 500)),
]
BAND = (24, 464, 712, 120)  # x, y, w, h: "each week, month and season"
HUB = (248, 184, 264, 104)  # x, y, w, h
SIGN_OFFS = [(644, 308, (658, 312, "start")),   # auditor panel -> alert agent
             (256, 536, (256, 558, "middle"))]  # report writer -> managers
ARROWS = [  # daily order (solid)
    ((116, 32), (116, 56)), ((208, 92), (288, 68)), ((472, 68), (552, 92)), ((644, 128), (644, 200)),
    ((644, 272), (644, 344)), ((552, 380), (472, 404)),
    ((224, 536), (288, 536)),  # report writer -> managers and ASEAN bodies
]
TWO_WAY = [((288, 404), (208, 380))]  # staff <-> Q&A assistant
SPOKES = [((116, 128), (276, 184)), ((380, 104), (380, 184)), ((600, 128), (484, 184)), ((552, 236), (512, 236)),
          ((600, 344), (484, 288)), ((380, 368), (380, 288)), ((160, 344), (276, 288)), ((208, 236), (248, 236))]

STYLE = {
    "agent": dict(stroke="var(--accent)", fill="var(--accent)", fo="0.12", sw="1.75"),
    "model": dict(stroke="var(--fig-edge)", fill="none", fo="1", sw="1.5"),
    "people": dict(stroke="var(--locus)", fill="var(--locus)", fo="0.10", sw="1.5"),
}


def _t(x, y, s, size=11.5, weight=400, fill="var(--muted)", anchor="start"):
    return (f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" fill="{fill}" '
            f'text-anchor="{anchor}">{html.escape(s)}</text>')


def _line(a, b, dy, dash=None, marker=None, start_marker=None, stroke="var(--fig-edge)", sw="1.25"):
    (x1, y1), (x2, y2) = a, b
    extra = (f' stroke-dasharray="{dash}"' if dash else "") + (f' marker-end="url(#{marker})"' if marker else "") \
        + (f' marker-start="url(#{start_marker})"' if start_marker else "")
    return (f'<line x1="{x1}" y1="{y1 + dy}" x2="{x2}" y2="{y2 + dy}" stroke="{stroke}" '
            f'stroke-width="{sw}"{extra}/>')


def ecosystem_svg(title=False, interactive=False, uid="eco"):
    dy = 64 if title else 0
    height = 636 + dy
    m_end, m_start = f"{uid}-arrow", f"{uid}-arrow-start"
    out = [f'<svg viewBox="0 0 {W} {height}" role="img" aria-label="{html.escape(TITLE)}" '
           f'xmlns="http://www.w3.org/2000/svg" font-family="IBM Plex Sans, Helvetica Neue, Arial, sans-serif">',
           '<defs>'
           f'<marker id="{m_end}" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" orient="auto">'
           '<path d="M0 0L10 5L0 10z" fill="var(--fig-edge)"/></marker>'
           f'<marker id="{m_start}" viewBox="0 0 10 10" refX="1" refY="5" markerWidth="6" markerHeight="6" orient="auto">'
           '<path d="M10 0L0 5L10 10z" fill="var(--fig-edge)"/></marker></defs>']
    if title:
        out += [_t(24, 34, TITLE, 15, 600, "var(--ink)"), _t(24, 54, SUBTITLE)]
    # spokes first, so nodes and arrows sit on top of them
    out += [_line(a, b, dy, dash="2 4", stroke="var(--grid)", sw="1.5") for a, b in SPOKES]
    # the shared record
    hx, hy, hw, hh = HUB
    out.append(f'<rect x="{hx}" y="{hy + dy}" width="{hw}" height="{hh}" rx="12" fill="var(--ground)" '
               f'stroke="var(--fig-edge)" stroke-width="1.5"/>')
    cx = hx + hw // 2
    out += [_t(cx, hy + dy + 30, "Shared record", 13.5, 600, "var(--ink)", "middle"),
            _t(cx, hy + dy + 50, "Every input, forecast, check,", anchor="middle"),
            _t(cx, hy + dy + 68, "message and answer, logged;", anchor="middle"),
            _t(cx, hy + dy + 86, "flags wait for a person", anchor="middle")]
    # the daily order
    out.append(_t(24, 24 + dy, "Satellite, weather and air data", 11.5, 600, "var(--ink)"))
    out += [_line(a, b, dy, marker=m_end) for a, b in ARROWS]
    out += [_line(a, b, dy, marker=m_end, start_marker=m_start) for a, b in TWO_WAY]
    # the human gateway on each release path: nothing goes out without a person's sign-off
    for gx, gy, (tx, ty, anchor) in SIGN_OFFS:
        out += [f'<path d="M{gx} {gy + dy - 9}l9 9l-9 9l-9 -9z" fill="var(--locus)"/>',
                _t(tx, ty + dy, "sign-off", 11, 600, "var(--locus)", anchor)]
    # the periodic band: reports built from the record, checked, signed off
    bx, by, bw, bh = BAND
    out += [f'<rect x="{bx}" y="{by + dy}" width="{bw}" height="{bh}" rx="12" fill="none" stroke="var(--grid)" '
            f'stroke-width="1.5" stroke-dasharray="6 5"/>',
            _t(bx + 16, by + dy + 18, "Each week, month and season", 11.5, 600, "var(--ink)"),
            _t(496, by + dy + 56, "Built from the shared record,"),
            _t(496, by + dy + 74, "checked by the auditor panel"),
            _t(496, by + dy + 92, "and signed off by a person")]
    # the parts
    for key, kind, tag, name, lines, (x, y) in NODES:
        s = STYLE[kind]
        y += dy
        g_open = (f'<g class="node node-{kind}" data-key="{key}" tabindex="0" role="button" '
                  f'aria-label="{html.escape(name.split(" · ")[-1])}: {html.escape(" ".join(lines))}">'
                  if interactive else "<g>")
        out += [g_open,
                f'<rect class="node-box" x="{x}" y="{y}" width="{NODE_W}" height="{NODE_H}" rx="10" '
                f'fill="{s["fill"]}" fill-opacity="{s["fo"]}" stroke="{s["stroke"]}" stroke-width="{s["sw"]}"/>',
                _t(x + 14, y + 25, name, 13, 600, "var(--ink)"),
                _t(x + 14, y + 44, lines[0]), _t(x + 14, y + 61, lines[1])]
        # the tag on the top edge: what kind of part this is (AI agent, machine learning, human)
        label = tag.upper()
        tw = round(14 + len(label) * 6.3)
        out += [f'<rect x="{x + 10}" y="{y - 8}" width="{tw}" height="16" rx="8" fill="var(--panel)" '
                f'stroke="{s["stroke"]}" stroke-width="1.25"/>',
                f'<text x="{x + 10 + tw / 2:.1f}" y="{y + 3.5}" font-size="9.5" font-weight="600" letter-spacing="0.6" '
                f'fill="{s["stroke"]}" text-anchor="middle">{html.escape(label)}</text>', "</g>"]
    # legend
    ly = 616 + dy
    out += [f'<rect x="24" y="{ly - 10}" width="14" height="12" rx="3" fill="var(--accent)" fill-opacity="0.12" stroke="var(--accent)" stroke-width="1.5"/>',
            _t(44, ly, "AI agent"),
            f'<rect x="108" y="{ly - 10}" width="14" height="12" rx="3" fill="none" stroke="var(--fig-edge)" stroke-width="1.5"/>',
            _t(128, ly, "Machine learning"),
            f'<rect x="236" y="{ly - 10}" width="14" height="12" rx="3" fill="var(--locus)" fill-opacity="0.10" stroke="var(--locus)" stroke-width="1.5"/>',
            _t(256, ly, "Human"),
            f'<path d="M318 {ly - 13}l7 7l-7 7l-7 -7z" fill="var(--locus)"/>', _t(332, ly, "Human sign-off"),
            _line((428, ly - 4), (456, ly - 4), 0, marker=m_end), _t(462, ly, "Daily order"),
            _line((538, ly - 4), (566, ly - 4), 0, dash="2 4", stroke="var(--grid)", sw="1.5"),
            _t(572, ly, "Reads and writes the record")]
    out.append("</svg>")
    return "".join(out)


RELEASE_TITLE = "Every release passes four safeguards; the last is a person who is accountable"
RELEASE_SUB = "How a briefing, alert or report is checked before it reaches anyone"
RELEASE_STEPS = [  # name, line, kind, tag
    ("1. Grounded draft", "From the shared record; numbers come from queries", "agent", "AI agent"),
    ("2. Figure check", "Every number, date and place must match the record", "model", "Software"),
    ("3. Auditor panel", "Four roles challenge the draft; doubts become flags", "agent", "4 AI agents"),
    ("4. Human gateway", "Person on duty reviews flags, then signs or stops it", "people", "Human · accountable"),
    ("Released", "To staff and managers, with sources and signer", "plain", ""),
]


def release_svg(title=True, uid="rel"):
    """The checks between an agent's draft and a release, top to bottom: grounded draft, software
    figure check, auditor panel, human gateway. Failures go back to the draft; the gateway can stop it."""
    dy = 64 if title else 0
    m_end = f"{uid}-arrow"
    out = [f'<svg viewBox="0 0 {W} {446 + dy}" role="img" aria-label="{html.escape(RELEASE_TITLE)}" '
           f'xmlns="http://www.w3.org/2000/svg" font-family="IBM Plex Sans, Helvetica Neue, Arial, sans-serif">',
           f'<defs><marker id="{m_end}" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" '
           f'orient="auto"><path d="M0 0L10 5L0 10z" fill="var(--fig-edge)"/></marker></defs>']
    if title:
        out += [_t(24, 34, RELEASE_TITLE, 15, 600, "var(--ink)"), _t(24, 54, RELEASE_SUB)]
    style = dict(STYLE, plain=dict(stroke="var(--ink)", fill="none", fo="1", sw="1.25"))
    x, w, h = 200, 360, 56
    for k, (name, line, kind, tag) in enumerate(RELEASE_STEPS):
        y = 20 + dy + 76 * k
        st = style[kind]
        sw = "2.5" if kind == "people" else st["sw"]
        out += [f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="10" fill="{st["fill"]}" fill-opacity="{st["fo"]}" '
                f'stroke="{st["stroke"]}" stroke-width="{sw}"/>',
                _t(x + 16, y + 24, name, 13, 600, "var(--ink)"), _t(x + 16, y + 43, line)]
        if tag:
            label = tag.upper()
            tw = round(14 + len(label) * 6.3)
            out += [f'<rect x="{x + 10}" y="{y - 8}" width="{tw}" height="16" rx="8" fill="var(--panel)" '
                    f'stroke="{st["stroke"]}" stroke-width="1.25"/>',
                    f'<text x="{x + 10 + tw / 2:.1f}" y="{y + 3.5}" font-size="9.5" font-weight="600" letter-spacing="0.6" '
                    f'fill="{st["stroke"]}" text-anchor="middle">{html.escape(label)}</text>']
        if k < len(RELEASE_STEPS) - 1:
            out.append(_line((380, y + h), (380, y + 74), 0, marker=m_end))
    # failures go back to the draft; the gateway can stop a release
    y0, y2, y3 = 20 + dy + 28, 20 + dy + 76 * 2 + 28, 20 + dy + 76 * 3 + 28
    out += [f'<path d="M{x} {y2}H150V{y0}H{x - 2}" fill="none" stroke="var(--fig-edge)" stroke-width="1.25" '
            f'stroke-dasharray="4 4" marker-end="url(#{m_end})"/>',
            _t(142, (y0 + y2) / 2 - 6, "fails a check:", 11.5, 400, "var(--muted)", "end"),
            _t(142, (y0 + y2) / 2 + 10, "back to the draft", 11.5, 400, "var(--muted)", "end"),
            f'<path d="M{x + w} {y3}H{x + w + 34}" fill="none" stroke="var(--locus)" stroke-width="1.5" marker-end="url(#{m_end})"/>',
            _t(x + w + 42, y3 - 4, "stopped:", 11.5, 600, "var(--locus)"),
            _t(x + w + 42, y3 + 12, "nothing goes out", 11.5, 400, "var(--muted)")]
    # the log under everything
    ly = 20 + dy + 76 * 5 + 2
    out += [f'<rect x="24" y="{ly}" width="712" height="40" rx="10" fill="var(--ground)" stroke="var(--grid)" stroke-width="1.25"/>',
            _t(380, ly + 25, "Every step is logged: each release can be traced to its sources and to the person who signed it",
               11.5, 400, "var(--ink)", "middle"), "</svg>"]
    return "".join(out)
