"""Figure 1 of the flood proposal as a Claude Docs widget module (one line, single quotes, literal text ids)."""
import json

def t(tid, x, y, words, size=None, weight=None, fill="ink", anchor=None):
    a = f"data-claude-text-id='{tid}' x='{x}' y='{y}'"
    if size: a += f" fontSize='{size}'"
    if weight: a += f" fontWeight='{weight}'"
    if anchor: a += f" textAnchor='{anchor}'"
    return f"<text {a} fill={{{fill}}}>{words}</text>"

COLS = [24, 170, 316, 462, 608]   # left edges; boxes 128 wide, 18 apart
chain = [("rain", "Rain", "Rainy season,", "storms, typhoons"),
         ("runoff", "Runoff", "Water the land", "cannot absorb"),
         ("river", "River", "Flow, and what", "the channel holds"),
         ("flood", "Flood", "Water spreads", "past the banks"),
         ("harm", "Harm", "Lives, homes,", "crops, schools")]
acts = [("fc-rain", "Rain forecast", "Season start and", "rain 1–10 days", "FORECAST", "accent"),
        ("watch-forest", "Forest watch", "Forest loss,", "land-use change", "WATCH", "watch"),
        ("fc-river", "River levels", "1–7 days ahead;", "channel changes", "FORECAST · WATCH", "accent"),
        ("fc-flood", "Flood forecast", "Where and when", "water will reach", "FORECAST", "accent")]
decide = [("dc-prepare", "Prepare", "Plans, supplies", "for the season"),
          ("dc-forests", "Guard forests", "Restore where", "loss raises risk"),
          ("dc-channels", "Clear channels", "Dredge, remove", "blockages"),
          ("dc-warn", "Warn and move", "People, animals", "and goods")]

out = ["export default () => { const edge = 'var(--cds-chart-axis)', accent = 'var(--cds-chart-categorical-1)', watch = 'var(--cds-chart-categorical-2)', ink = 'var(--cds-text-primary)', quiet = 'var(--cds-text-secondary)'; ",
       "const box = (x, y, h, c) => <rect x={x} y={y} width='128' height={h} rx='8' fill={c ? c : 'none'} fillOpacity={c ? 0.12 : 1} stroke={c ? c : edge} strokeWidth={c ? 2 : 1.25}/>; ",
       "return <svg viewBox='0 0 760 470' role='img' aria-label='Forecasts act on three links before rain becomes harm; prevention acts on two' fontSize='13'>",
       "<defs><marker id='fw-arrow' viewBox='0 0 10 10' refX='9' refY='5' markerWidth='6' markerHeight='6' orient='auto-start-reverse'><path d='M0 0L10 5L0 10z' fill={edge}/></marker></defs>",
       t("title", 24, 34, "Forecasts act on three links before rain becomes harm; prevention acts on two", 15, 600),
       t("subtitle", 24, 54, "Top: how rain becomes harm. Middle: what the system forecasts and watches. Bottom: the decisions it supports", 11.5, None, "quiet"),
       t("row-chain", 24, 86, "How rain becomes harm", None, 600)]
# the chain
for (key, name, l1, l2), x in zip(chain, COLS):
    out.append(f"<g data-claude-anchor='chain-{key}'>{{box({x}, 96, 88, false)}}"
               + t(f"{key}-name", x + 12, 120, name, None, 600)
               + t(f"{key}-1", x + 12, 140, l1, 11.5, None, "quiet") + t(f"{key}-2", x + 12, 156, l2, 11.5, None, "quiet") + "</g>")
# the middle row: forecasts (accent) and the forest watch (second colour), each with a tag on its top edge
for (key, name, l1, l2, tg, colour), x in zip(acts, COLS):
    c = "accent" if colour == "accent" else "watch"
    out.append(f"<g data-claude-anchor='{key}'>{{box({x}, 236, 84, {c})}}"
               + f"<text data-claude-text-id='{key}-kind' x='{x + 12}' y='256' fontSize='10.5' fontWeight='600' letterSpacing='0.6' fill={{{c}}}>{tg}</text>"
               + t(f"{key}-name", x + 12, 276, name, None, 600)
               + t(f"{key}-1", x + 12, 294, l1, 11.5) + t(f"{key}-2", x + 12, 310, l2, 11.5) + "</g>")
out += [t("row-acts-1", 608, 270, "What the system", None, 600), t("row-acts-2", 608, 286, "forecasts and", None, 600),
        t("row-acts-3", 608, 302, "watches", None, 600)]
# the bottom row: decisions
for (key, name, l1, l2), x in zip(decide, COLS):
    out.append(f"<g data-claude-anchor='{key}'>{{box({x}, 360, 76, false)}}"
               + t(f"{key}-name", x + 12, 384, name, None, 600)
               + t(f"{key}-1", x + 12, 402, l1, 11.5, None, "quiet") + t(f"{key}-2", x + 12, 418, l2, 11.5, None, "quiet") + "</g>")
out += [t("row-decide-1", 608, 390, "Decisions it", None, 600), t("row-decide-2", 608, 406, "supports", None, 600)]
# connectors: along the chain, up from each forecast or watch to its link, down to its decision
paths = []
for x in (152, 298, 444, 590):
    paths.append(f"<path d='M{x} 140H{x + 16}' markerEnd='url(#fw-arrow)'/>")
for x in (88, 234, 380, 526):
    paths.append(f"<path d='M{x} 236V188' markerEnd='url(#fw-arrow)'/>")
    paths.append(f"<path d='M{x} 320V356' markerEnd='url(#fw-arrow)'/>")
out.append("<g data-claude-anchor='connectors' fill='none' stroke={edge} strokeWidth='1.25'>" + "".join(paths) + "</g>")
out.append("</svg>; };")
code = "".join(out)
json.dump({"code": code}, open(__import__("os").path.join(__import__("os").path.dirname(__import__("os").path.abspath(__file__)), "fig_framework.json"), "w"), ensure_ascii=False)
print(len(code)); print(code[:600])
