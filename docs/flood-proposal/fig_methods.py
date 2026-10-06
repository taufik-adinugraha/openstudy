"""Figure 4 of the flood proposal as a Claude Docs widget: the forecast chain (season, rain, river flow,
flood reach), the data each model uses, the two watches that update the models, and how each is scored.
One line, single quotes, literal text ids; widths checked with the guide's units."""
import json, os

OUT = os.path.dirname(os.path.abspath(__file__))
UNITS = {"title": 8.5, "name": 7.4, "line": 6.2, "tag": 7.1}
problems = []


def fits(words, kind, room, where):
    w = len(words) * UNITS[kind]
    if w > room:
        problems.append(f"{where}: '{words}' ~{w:.0f} > {room}")


def t(tid, x, y, words, size=None, weight=None, fill="ink", anchor=None, spacing=None):
    a = f"data-claude-text-id='{tid}' x='{x}' y='{y}'"
    if size: a += f" fontSize='{size}'"
    if weight: a += f" fontWeight='{weight}'"
    if spacing: a += f" letterSpacing='{spacing}'"
    if anchor: a += f" textAnchor='{anchor}'"
    return f"<text {a} fill={{{fill}}}>{words}</text>"


W, H = 160, 132
def model(key, x, y, name, lead, d1, d2, d3):
    room = W - 24
    for words, unit in (("MACHINE LEARNING", "tag"), (name, "name"), (lead, "line"), (d1, "line"), (d2, "line"), (d3, "line")):
        fits(words, unit, room, key)
    return (f"<g data-claude-anchor='{key}'>{{box({x}, {y})}}"
            f"<line x1='{x + 14}' x2='{x + W - 14}' y1='{y + 68}' y2='{y + 68}' stroke={{grid}}/>"
            + t(f"{key}-tag", x + 14, y + 20, "MACHINE LEARNING", 10.5, 600, "quiet", spacing=0.6)
            + t(f"{key}-name", x + 14, y + 40, name, None, 600)
            + t(f"{key}-lead", x + 14, y + 58, lead, 11.5, None, "ink")
            + t(f"{key}-1", x + 14, y + 88, d1, 11.5, None, "quiet")
            + t(f"{key}-2", x + 14, y + 104, d2, 11.5, None, "quiet")
            + t(f"{key}-3", x + 14, y + 120, d3, 11.5, None, "quiet") + "</g>")


TITLE = "Each forecast builds on the one before; the watch updates the models"
fits(TITLE, "title", 712, "title")
SUB = "In each box: what it forecasts, then the data it uses. All are tested on years they did not learn from"
fits(SUB, "line", 712, "subtitle")
o = ["export default () => { const edge = 'var(--cds-chart-axis)', grid = 'var(--cds-chart-grid)', tint = 'var(--cds-chart-reference-tint)', "
     "ink = 'var(--cds-text-primary)', quiet = 'var(--cds-text-secondary)'; ",
     f"const box = (x, y) => <rect x={{x}} y={{y}} width='{W}' height='{H}' rx='8' fill='none' stroke={{edge}} strokeWidth='1.25'/>; ",
     "return <svg viewBox='0 0 760 460' role='img' aria-label='" + TITLE + "' fontSize='13'>",
     "<defs><marker id='m4-arrow' viewBox='0 0 10 10' refX='9' refY='5' markerWidth='6' markerHeight='6' orient='auto-start-reverse'><path d='M0 0L10 5L0 10z' fill={edge}/></marker></defs>",
     t("title", 24, 34, TITLE, 15, 600),
     t("subtitle", 24, 54, SUB, 11.5, None, "quiet")]
# the chain, left to right
o += [model("season", 24, 96, "Season outlook", "Weeks to months ahead", "Sub-seasonal and", "seasonal forecasts,", "sea temperatures"),
      model("rain", 208, 96, "Rain", "1 to 10 days ahead", "ECMWF and NOAA", "forecasts, satellite", "rain, rain gauges"),
      model("flow", 392, 96, "River levels", "Hourly, 1 to 7 days", "Gauges, dam releases,", "soil moisture, global", "forecasts, corrected"),
      model("reach", 576, 96, "Flood reach", "Where and when", "Corrected elevation,", "radar maps of", "past floods")]
# the watch, under the models it updates
o += [model("forest", 392, 300, "Forest watch", "Weekly to yearly", "Forest-loss maps,", "radar alerts,", "land cover"),
      model("channel", 576, 300, "Channel watch", "As images arrive", "Sentinel-1 radar,", "Sentinel-2 and", "Landsat images")]
# connectors: along the chain, and up from each watch to the model it updates
o.append("<g data-claude-anchor='connectors' fill='none' stroke={edge} strokeWidth='1.25'>"
         "<path d='M184 162H208' markerEnd='url(#m4-arrow)'/><path d='M368 162H392' markerEnd='url(#m4-arrow)'/>"
         "<path d='M552 162H576' markerEnd='url(#m4-arrow)'/>"
         "<path d='M472 300V228' markerEnd='url(#m4-arrow)'/><path d='M640 300V228' markerEnd='url(#m4-arrow)'/></g>")
o.append(t("label-land", 480, 268, "land cover", 11.5, None, "quiet") + t("label-channel", 648, 268, "channel shape", 11.5, None, "quiet"))
fits("channel shape", "line", 736 - 648, "label-channel")
# how each is scored
score = [("score-season", "Season: past seasons, held out one at a time"),
         ("score-rain", "Rain: against rain gauges"),
         ("score-flow", "River levels: floods caught, missed, false"),
         ("score-reach", "Flood reach: radar maps and reported floods"),
         ("score-watch", "Watch: field checks and random samples")]
o.append("<g data-claude-anchor='scoring'><rect x='24' y='300' width='344' height='132' rx='8' fill={tint} stroke={grid} strokeWidth='1.25'/>"
         + t("score-name", 40, 324, "Scored on locked past years", None, 600)
         + "".join(t(k, 40, 348 + 17 * i, words, 11.5, None, "ink") for i, (k, words) in enumerate(score)) + "</g>")
for k, words in score:
    fits(words, "line", 344 - 32, k)
o.append("</svg>; };")
code = "".join(o)
assert '"' not in code
ids = [s.split("'")[1] for s in code.split("data-claude-text-id=")[1:]]
assert len(ids) == len(set(ids)), "duplicate text ids"
json.dump({"code": code}, open(os.path.join(OUT, "fig_methods.json"), "w"), ensure_ascii=False)
print(len(code), "chars,", len(ids), "text ids; width problems:", problems or "none")
print(code)
