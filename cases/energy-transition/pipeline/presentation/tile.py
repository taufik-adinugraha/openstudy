"""Display only · the card tile: openstudy/public/tiles/energy.svg.

The four nickel parks, in Sulawesi and North Maluku, where captive coal was built after 2019: each NO2 cell of
that box fades between its 2019 annual mean and its 2025 annual mean (TEMIS, TROPOMI), on a loop, and the four
parks are marked. Literal colours, CSS keyframes on per-element custom properties so it animates inside an
<img>, a still for reduced motion, viewBox 400x240 with slice. Outside the freeze; computes nothing a check
depends on.
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import config  # noqa: E402

BOX = (119.0, -5.5, 129.5, 2.0)       # west, south, east, north
STEP = 2                              # 0.25-degree cells (two TEMIS cells) keep the file small
OUT = config.REPO / "openstudy" / "public" / "tiles" / "energy.svg"
RAMP = ["#14100c", "#3a2210", "#6b3a12", "#a35a17", "#d98a2b", "#f5c35a", "#fff1b0"]
BREAKS = [40, 70, 110, 170, 260, 400]       # finer than the hero map's: card art needs the texture of the low classes


def level(v: float) -> int:
    return int(np.searchsorted(np.array(BREAKS), v, side="right")) if np.isfinite(v) else -1


def main() -> None:
    z = np.load(config.DATA / "satellite" / "no2_temis_indonesia.npz")
    no2, months, lat, lon = z["no2"], [str(m) for m in z["months"]], z["lat"], z["lon"]
    li = np.where((lat >= BOX[1]) & (lat <= BOX[3]))[0]
    lo = np.where((lon >= BOX[0]) & (lon <= BOX[2]))[0]

    def year_mean(y: int) -> np.ndarray:
        sel = [i for i, m in enumerate(months) if m.startswith(str(y))]
        with np.errstate(all="ignore"):
            return np.nanmean(no2[sel][:, li][:, :, lo], axis=0)
    a, b = year_mean(config.BASE_YEAR), year_mean(2025)
    rows, cols = len(li) // STEP, len(lo) // STEP
    cw, ch = 400 / cols, 240 / rows
    cells = []
    for r in range(rows):
        for c in range(cols):
            with np.errstate(all="ignore"):
                va = np.nanmean(a[r * STEP:(r + 1) * STEP, c * STEP:(c + 1) * STEP])
                vb = np.nanmean(b[r * STEP:(r + 1) * STEP, c * STEP:(c + 1) * STEP])
            ka, kb = level(va), level(vb)
            if max(ka, kb) <= 0:
                continue
            y = 240 - (r + 1) * ch           # rows run south to north; SVG y runs down
            ca, cb = RAMP[max(ka, 0)], RAMP[max(kb, 0)]
            cells.append(f'<rect x="{c * cw:.1f}" y="{y:.1f}" width="{cw + 0.4:.1f}" height="{ch + 0.4:.1f}" '
                         f'style="--a:{ca};--b:{cb}"/>')
    def xy(p):
        return (p["lon"] - BOX[0]) / (BOX[2] - BOX[0]) * 400, 240 - (p["lat"] - BOX[1]) / (BOX[3] - BOX[1]) * 240
    rings = "".join(f'<circle cx="{xy(p)[0]:.1f}" cy="{xy(p)[1]:.1f}" r="7"/>' for p in config.NICKEL_PARKS)
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 400 240" preserveAspectRatio="xMidYMid slice" role="img" aria-label="NO2 over Indonesia's four nickel parks, in Sulawesi and North Maluku, {config.BASE_YEAR} and 2025">
<style>
rect{{fill:var(--a);animation:t 6s ease-in-out infinite alternate}}
@keyframes t{{0%,15%{{fill:var(--a)}}85%,100%{{fill:var(--b)}}}}
circle{{fill:none;stroke:#fff1b0;stroke-width:1.5;opacity:.85}}
@media (prefers-reduced-motion: reduce){{rect{{animation:none;fill:var(--b)}}}}
</style>
<rect x="0" y="0" width="400" height="240" style="--a:#0c0b0a;--b:#0c0b0a"/>
{"".join(cells)}
{rings}
</svg>
'''
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(svg)
    print(f"  [tile] {OUT.relative_to(config.REPO)}: {len(cells)} cells, {OUT.stat().st_size / 1e3:.0f} KB")


if __name__ == "__main__":
    main()
