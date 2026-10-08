"""Figure 1 of both proposals: today the pieces of early warning are scattered; the project joins them.

Top: the same six sources each reach a person separately, who pieces them together. Bottom: the
sources flow into one shared record, one chain of forecasts runs from it, and the person receives checked
output and signs it. The figure is built once as shapes, then written two ways:

    fig_integration.json                          the flood doc's widget (single quotes, text ids, CDS colours)
    fig_integration_flood.svg                     the flood page (CSS variables, so its theme and print recolour it)
    ../karhutla-proposal/fig_integration_fire.svg the fire and haze page

Widths are checked with the same units as the other generators.
"""
import html, json, os

HERE = os.path.dirname(os.path.abspath(__file__))
FIRE = os.path.normpath(os.path.join(HERE, "..", "karhutla-proposal"))
UNITS = {"title": 8.5, "name": 7.4, "src": 6.6, "line": 6.2, "small": 5.7, "tag": 7.1}
TITLE = "Today the pieces are scattered; this project joins them in one system"

VARIANTS = {
    "flood": dict(
        subtitle="Top: how forecasters work today. Bottom: the same sources, joined end to end",
        sources=[("Season outlook", "ASEAN, agencies"), ("Rain forecast", "ECMWF, agencies"),
                 ("River forecast", "agencies, GloFAS"), ("Gauges, dams", "agencies"),
                 ("Flood maps", "Copernicus"), ("Forest maps", "global data sets")],
        today=("Duty forecaster", "pieces them together"),
        chain=("One chain of forecasts", "season → rain → river levels → flood reach, plus river and forest watch"),
        out=("Duty forecaster", "receives checked guidance, and signs it")),
    "fire": dict(
        subtitle="Top: how agency staff work today. Bottom: open sources and agency records, joined end to end",
        sources=[("Fire alerts", "NASA, Himawari"), ("Danger ratings", "each country"),
                 ("Weather", "forecast centres"), ("Peat sensors", "peat agency"),
                 ("Smoke forecast", "Copernicus"), ("Hotspot alerts", "ASEAN app")],
        joined=[("Fire alerts", "NASA, Himawari"), ("Danger ratings", "each country"),
                ("Weather", "forecast centres"), ("Peat records", "by agreement"),
                ("Smoke forecast", "Copernicus"), ("Ground reports", "by agreement")],
        today=("Agency staff", "piece them together"),
        chain=("One set of forecasts", "chance of fire → peat dryness → smoke reach, checked by AI agents"),
        out=("Person on duty", "receives checked warnings, and signs them")),
}

# colours by role: the doc's design tokens, and the pages' CSS variables
DOC = {"edge": "var(--cds-chart-axis)", "grid": "var(--cds-chart-grid)", "tint": "var(--cds-chart-reference-tint)",
       "agent": "var(--cds-chart-categorical-1)", "human": "var(--cds-chart-categorical-3)",
       "ink": "var(--cds-text-primary)", "quiet": "var(--cds-text-secondary)"}
PAGE = {"edge": "var(--fig-edge)", "grid": "var(--grid)", "tint": "var(--ground)", "agent": "var(--accent)",
        "human": "var(--locus)", "ink": "var(--ink)", "quiet": "var(--muted)"}


def build(v):
    """The figure as shapes: (kind, attributes). Text carries an id so the doc lets people edit its words."""
    problems, shapes = [], []
    def fits(words, unit, room, where):
        if len(words) * UNITS[unit] > room:
            problems.append(f"{where}: '{words}' ~{len(words) * UNITS[unit]:.0f} > {room}")
    def text(tid, x, y, words, size=13, weight=400, fill="ink", anchor="start", spacing=None):
        shapes.append(("text", dict(tid=tid, x=x, y=y, words=words, size=size, weight=weight, fill=fill,
                                    anchor=anchor, spacing=spacing)))
    def rect(x, y, w, h, stroke, fill="none", opacity=1, width=1.25):
        shapes.append(("rect", dict(x=x, y=y, w=w, h=h, stroke=stroke, fill=fill, opacity=opacity, width=width)))
    def arrow(d, stroke="edge"):
        shapes.append(("path", dict(d=d, stroke=stroke)))

    fits(TITLE, "title", 712, "title"); fits(v["subtitle"], "line", 712, "subtitle")
    text("title", 24, 34, TITLE, 15, 600)
    text("subtitle", 24, 54, v["subtitle"], 11.5, 400, "quiet")
    W, GAP, BH = 112, 8, 48
    xs = [24 + i * (W + GAP) for i in range(6)]

    def sources(prefix, y, items):
        for i, (name, who) in enumerate(items):
            fits(name, "src", W - 18, f"{prefix}-{i}"); fits(who, "small", W - 20, f"{prefix}-{i}")
            rect(xs[i], y, W, BH, "edge")
            text(f"{prefix}-{i}-name", xs[i] + 10, y + 20, name, 11.5, 600)
            text(f"{prefix}-{i}-who", xs[i] + 10, y + 37, who, 10.5, 400, "quiet")

    # today: each source reaches the person separately
    text("today-tag", 24, 88, "TODAY: SCATTERED", 10.5, 600, "quiet", spacing=0.6)
    sources("today", 98, v["sources"])
    bx, by, bw = 260, 196, 240
    for i in range(6):
        arrow(f"M{xs[i] + W // 2} {98 + BH}L{290 + i * 36} {by - 2}")
    name, line = v["today"]
    fits(name, "name", bw - 28, "today-box"); fits(line, "line", bw - 28, "today-box")
    rect(bx, by, bw, BH, "human", "human", 0.12, 2)
    text("today-name", bx + 14, by + 20, name, 13, 600)
    text("today-line", bx + 14, by + 38, line, 11.5, 400, "quiet")
    shapes.append(("rule", dict(y=268)))

    # with the project: the same sources, joined
    text("joined-tag", 24, 292, "WITH THIS PROJECT: ONE SYSTEM", 10.5, 600, "agent", spacing=0.6)
    sources("joined", 302, v.get("joined", v["sources"]))
    for i in range(6):
        arrow(f"M{xs[i] + W // 2} {302 + BH}V{372}")
    rect(24, 374, 712, 44, "edge", "tint")
    text("record-name", 40, 401, "One shared record", 13, 600)
    text("record-line", 224, 401, "every source in one place, checked as it arrives", 11.5, 400, "quiet")
    arrow("M380 418V438")
    name, line = v["chain"]
    fits(line, "line", 736 - 224 - 12, "chain-line")
    rect(24, 440, 712, 44, "edge")
    text("chain-name", 40, 467, name, 13, 600)
    text("chain-line", 224, 467, line, 11.5, 400, "quiet")
    arrow("M380 484V504")
    name, line = v["out"]
    fits(line, "line", 300 - 28, "out-line")
    rect(230, 506, 300, BH, "human", "human", 0.12, 2)
    text("out-name", 244, 526, name, 13, 600)
    text("out-line", 244, 544, line, 11.5, 400, "quiet")
    return shapes, problems, 578


def to_jsx(shapes, height):
    """The widget module: literal shapes, colour names resolved inside the module, a text id on every word."""
    attr = lambda d: " ".join(f"{k}='{v}'" for k, v in d.items())
    o = ["export default () => { const " + ", ".join(f"{k} = '{v}'" for k, v in DOC.items()) + "; ",
         f"return <svg viewBox='0 0 760 {height}' role='img' aria-label='{TITLE}' fontSize='13'>",
         "<defs><marker id='int-arrow' viewBox='0 0 10 10' refX='9' refY='5' markerWidth='6' markerHeight='6' "
         "orient='auto-start-reverse'><path d='M0 0L10 5L0 10z' fill={edge}/></marker></defs>"]
    for kind, a in shapes:
        if kind == "text":
            extra = f" letterSpacing='{a['spacing']}'" if a["spacing"] else ""
            anchor = f" textAnchor='{a['anchor']}'" if a["anchor"] != "start" else ""
            o.append(f"<text data-claude-text-id='{a['tid']}' x='{a['x']}' y='{a['y']}' fontSize='{a['size']}' "
                     f"fontWeight='{a['weight']}'{extra}{anchor} fill={{{a['fill']}}}>{html.escape(a['words'], quote=False)}</text>")
        elif kind == "rect":
            fill = "'none'" if a["fill"] == "none" else "{" + a["fill"] + "}"
            o.append(f"<rect x='{a['x']}' y='{a['y']}' width='{a['w']}' height='{a['h']}' rx='8' fill={fill} "
                     f"fillOpacity='{a['opacity']}' stroke={{{a['stroke']}}} strokeWidth='{a['width']}'/>")
        elif kind == "path":
            o.append(f"<path d='{a['d']}' fill='none' stroke={{{a['stroke']}}} strokeWidth='1.25' markerEnd='url(#int-arrow)'/>")
        elif kind == "rule":
            o.append(f"<path d='M24 {a['y']}H736' stroke={{grid}} strokeWidth='1.25' strokeDasharray='4 4'/>")
    o.append("</svg>; };")
    code = "".join(o)
    assert '"' not in code
    return code


def to_svg(shapes, height, uid):
    """The same shapes as plain SVG for the pages."""
    c = PAGE
    o = [f'<svg viewBox="0 0 760 {height}" role="img" aria-label="{html.escape(TITLE)}" xmlns="http://www.w3.org/2000/svg" '
         f'font-family="IBM Plex Sans, Helvetica Neue, Arial, sans-serif" font-size="13">',
         f'<defs><marker id="{uid}-arrow" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" '
         f'orient="auto-start-reverse"><path d="M0 0L10 5L0 10z" fill="{c["edge"]}"/></marker></defs>']
    for kind, a in shapes:
        if kind == "text":
            extra = f' letter-spacing="{a["spacing"]}"' if a["spacing"] else ""
            o.append(f'<text x="{a["x"]}" y="{a["y"]}" font-size="{a["size"]}" font-weight="{a["weight"]}"{extra} '
                     f'text-anchor="{a["anchor"]}" fill="{c[a["fill"]]}">{html.escape(a["words"], quote=False)}</text>')
        elif kind == "rect":
            fill = "none" if a["fill"] == "none" else c[a["fill"]]
            o.append(f'<rect x="{a["x"]}" y="{a["y"]}" width="{a["w"]}" height="{a["h"]}" rx="8" fill="{fill}" '
                     f'fill-opacity="{a["opacity"]}" stroke="{c[a["stroke"]]}" stroke-width="{a["width"]}"/>')
        elif kind == "path":
            o.append(f'<path d="{a["d"]}" fill="none" stroke="{c[a["stroke"]]}" stroke-width="1.25" marker-end="url(#{uid}-arrow)"/>')
        elif kind == "rule":
            o.append(f'<path d="M24 {a["y"]}H736" stroke="{c["grid"]}" stroke-width="1.25" stroke-dasharray="4 4"/>')
    o.append("</svg>")
    return "".join(o)


def main():
    for name, v in VARIANTS.items():
        shapes, problems, height = build(v)
        print(f"{name}: {len(shapes)} shapes, width problems: {problems or 'none'}")
        svg_path = (os.path.join(HERE, "fig_integration_flood.svg") if name == "flood"
                    else os.path.join(FIRE, "fig_integration_fire.svg"))
        open(svg_path, "w", encoding="utf-8").write(to_svg(shapes, height, f"int-{name}"))
        if name == "flood":
            code = to_jsx(shapes, height)
            ids = [s.split("'")[1] for s in code.split("data-claude-text-id=")[1:]]
            assert len(ids) == len(set(ids)), "duplicate text ids"
            json.dump({"code": code}, open(os.path.join(HERE, "fig_integration.json"), "w"), ensure_ascii=False)
            print(f"  fig_integration.json: {len(code)} chars, {len(ids)} text ids")


if __name__ == "__main__":
    main()
