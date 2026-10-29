"""The card tile for the home page: openstudy/public/tiles/transport.svg, the transport case's animated card art.

    python3 pipeline/tile.py

Drawn from the case's own export (web/src/data/revamp/flows.json, BPS's 2023 commuter survey on the opening picture's
map), as the other tiles are drawn from their cases' data (openstudy/tools/make_tiles.py):
  - the thirteen cities and regencies and the land beyond, cropped to a 5:3 window over the commuter field;
  - a line for each stream of Table 2, as wide and as bright as the number of people on it;
  - light running along the biggest streams from home to work (the denser the dashes, the bigger the stream);
  - the whole flow swelling and ebbing through a cycle whose steps are Table 19's hours of leaving home, each as bright
    as its share of commuters (the rush between 6 and 7 is the brightest);
  - a circle at each city, as large as the people who come in.
Standalone (literal colours, no script), animated with CSS @keyframes so it moves inside an <img>, still under reduced
motion. viewBox 400x240 with slice, as every tile.
"""
from __future__ import annotations

import json
import math
import re
import sys
from pathlib import Path

CASE = Path(__file__).resolve().parents[1]
REPO = CASE.parents[1]
FLOWS = CASE / "web" / "src" / "data" / "revamp" / "flows.json"
OUT = REPO / "openstudy" / "public" / "tiles" / "transport.svg"
sys.path.insert(0, str(Path(__file__).resolve().parent))
from hero_map import clip, simplify, area  # noqa: E402  (the same clipping and simplifying as the page's map)

W, H = 400, 240
# the window on the opening picture's frame (960 units wide): the commuter field from Tangerang regency to Bekasi
# regency, from the coast to Bogor city, at 5:3
X0, X1 = 75.0, 915.0
Y0 = 150.0
S = W / (X1 - X0)
Y1 = Y0 + H / S
BEND = 0.17                  # as the page's lines bend (lib/commute-hero.js)
TOP = 60                     # streams that carry light
COL = {"sea": "#0f1624", "beyond": "#14171d", "land": "#1b1f27", "landJ": "#232833", "border": "#2c323d",
       "line": "#e9eaed", "light": "#fff4df", "glow": "#ffe2b0", "disc": "#e9eaed"}


def xy(x, y):
    return (x - X0) * S, (y - Y0) * S


def rings(d: str):
    for part in re.findall(r"M[^MZ]+Z?", d):
        pts = [tuple(map(float, p.split())) for p in re.split(r"[ML]", part.rstrip("Z")) if p.strip()]
        if len(pts) >= 3:
            yield pts


def path(d: str, tol: float) -> str:
    out = []
    box = (-2.0, -2.0, W + 2.0, H + 2.0)
    for ring in rings(d):
        pts = clip([xy(x, y) for x, y in ring], *box)
        if len(pts) < 3:
            continue
        pts = simplify(pts + [pts[0]], tol)[:-1]
        if len(pts) < 3 or area(pts) < 1.0:
            continue
        out.append("M" + "L".join(f"{x:.1f} {y:.1f}" for x, y in pts) + "Z")
    return "".join(out)


def main() -> None:
    D = json.loads(FLOWS.read_text())
    U, pairs, bands = D["units"], D["pairs"], D["bands"]
    nmax = max(p[2] for p in pairs)
    inmax = max(u["in"] for u in U)
    bmax = max(b["total"] for b in bands)
    land = "".join(f'<path class="{"j" if u["jakarta"] else "u"}" d="{path(u["d"], 0.45)}"/>' for u in U)
    beyond = path(D["beyond"], 0.7)

    def curve(i, j):
        a, b = U[i], U[j]
        cx, cy = (a["x"] + b["x"]) / 2 - (b["y"] - a["y"]) * BEND, (a["y"] + b["y"]) / 2 + (b["x"] - a["x"]) * BEND
        (x0, y0), (qx, qy), (x1, y1) = xy(a["x"], a["y"]), xy(cx, cy), xy(b["x"], b["y"])
        return f"M{x0:.1f} {y0:.1f}Q{qx:.1f} {qy:.1f} {x1:.1f} {y1:.1f}"

    lines = []
    for i, j, n in sorted(pairs, key=lambda p: p[2]):
        w = max(0.35, 3.6 * n / nmax)
        a = 0.06 + 0.36 * (n / nmax) ** 0.7
        lines.append(f'<path d="{curve(i, j)}" stroke-width="{w:.2f}" stroke-opacity="{a:.2f}"/>')
    # the light: three dash spacings by stream size, each its own loop at the same speed along the line
    top = sorted(pairs, key=lambda p: -p[2])[:TOP]
    glow, core = [], []
    for i, j, n in top:
        k = "a" if n >= nmax * 0.4 else "b" if n >= nmax * 0.15 else "c"
        d = curve(i, j)
        core.append(f'<path class="{k}" d="{d}"/>')
        if k != "c":
            glow.append(f'<path class="{k}" d="{d}"/>')
    # the morning, from Table 19: each step of the cycle as bright as its hour's share of commuters
    steps = [0.28 + 0.72 * b["total"] / bmax for b in bands]
    n = len(steps)
    frames = "".join(f"{100 * k / n:.1f}%{{opacity:{v:.2f}}}" for k, v in enumerate(steps)) + f"100%{{opacity:{steps[0]:.2f}}}"
    discs = "".join(
        f'<circle cx="{xy(u["x"], u["y"])[0]:.1f}" cy="{xy(u["x"], u["y"])[1]:.1f}" r="{max(1.6, 13.5 * math.sqrt(u["in"] / inmax)):.1f}"/>'
        for u in U)
    period = {"a": 9, "b": 14, "c": 22}            # px between dashes
    speed = 16.0                                   # px a second, the same on every line
    css = (
        f".u{{fill:{COL['land']};stroke:{COL['border']};stroke-width:.6}}.j{{fill:{COL['landJ']};stroke:{COL['border']};stroke-width:.6}}"
        f".ln path{{fill:none;stroke:{COL['line']};stroke-linecap:round}}"
        f".lt path{{fill:none;stroke-linecap:round}}"
        f".cr path{{stroke:{COL['light']};stroke-width:1.3}}.gl path{{stroke:{COL['glow']};stroke-width:3.4;opacity:.5}}"
        + "".join(f".lt path.{k}{{stroke-dasharray:1.6 {p - 1.6:.1f};animation:r{k} {p / speed:.2f}s linear infinite}}"
                  f"@keyframes r{k}{{from{{stroke-dashoffset:{p}}}to{{stroke-dashoffset:0}}}}" for k, p in period.items())
        + f".rush{{animation:rush 7.2s ease-in-out infinite}}@keyframes rush{{{frames}}}"
        f".dc circle{{fill:{COL['disc']};fill-opacity:.13;stroke:{COL['disc']};stroke-opacity:.75;stroke-width:.8}}"
        "@media (prefers-reduced-motion: reduce){*{animation:none!important}.rush{opacity:1}}"
    )
    svg = (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" preserveAspectRatio="xMidYMid slice" role="img" '
        f'aria-label="Greater Jakarta\'s commuters crossing city lines, streaming into Jakarta in the morning (BPS, 2023)">'
        f"<style>{css}</style>"
        f'<defs><filter id="tb" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="1.6"/></filter>'
        f'<radialGradient id="tg" cx="50%" cy="38%" r="60%"><stop offset="0" stop-color="#E4562E" stop-opacity=".10"/>'
        f'<stop offset="1" stop-color="#E4562E" stop-opacity="0"/></radialGradient></defs>'
        f'<rect width="{W}" height="{H}" fill="{COL["sea"]}"/>'
        f'<path d="{beyond}" fill="{COL["beyond"]}"/>{land}'
        f'<rect width="{W}" height="{H}" fill="url(#tg)"/>'
        f'<g class="ln">{"".join(lines)}</g>'
        f'<g class="rush"><g class="lt gl" filter="url(#tb)">{"".join(glow)}</g><g class="lt cr">{"".join(core)}</g></g>'
        f'<g class="dc">{discs}</g>'
        "</svg>"
    )
    OUT.write_text(svg + "\n")
    print(f"wrote {OUT.relative_to(REPO)}: {OUT.stat().st_size / 1024:.1f} KB, {len(lines)} lines, {len(core)} carrying light, "
          f"cycle steps {', '.join(f'{v:.2f}' for v in steps)}")


if __name__ == "__main__":
    main()
