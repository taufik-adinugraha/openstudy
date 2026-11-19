#!/usr/bin/env python3
"""Frames for the night-lights card: Indonesia's light at night, one picture a year, 2018 to 2025.

The owner, 19 November 2026, about the older home cards: the night-lights card was a blue map of the 514 regencies,
coloured by rank, which read as a political map rather than as lights. This draws the light itself: NASA Black
Marble's yearly composite from NOAA-20 (VJ146A4), the instrument of the study's own record and of its video, read
from the study's backup (gs://raw-data-open-study/cases/nightlights-pulse/data/raw/bm/<year>-01/VJ146A4_radiance.tif,
fetched beforehand into one folder as <year>.tif).

Every year is drawn on ONE fixed scale, so a brighter frame is more light, not a different stretch: radiance
averaged to the card's cells, log1p against a fixed top, through the night-lights video's ember-to-warm-white
stops (video/cases/nightlights/fetch_bm.py), baked on the card's dark ground. Writes WebP frames and a small
record to openstudy/tools/tiles-src/nightlights/, which make_tiles.py embeds.

    uv run --no-project --with rasterio --with numpy --with pillow python3 openstudy/tools/tile_nightlights_frames.py <folder of <year>.tif>
"""

from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np
import rasterio
from PIL import Image, ImageFilter
from rasterio.enums import Resampling

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "openstudy" / "tools" / "tiles-src" / "nightlights"
BOX = (95.0, -11.5, 141.5, 6.5)            # the study's and the video's map box (W, S, E, N)
YEARS = list(range(2018, 2026))
PRODUCT = "VJ146A4"
WIDTH = 582                                # 1.5 x the 388 px the box spans on the 400 x 240 card
TOP = 4.0                                  # nW/cm2/sr at the top of the scale, the same for every year
GROUND = (5, 7, 13)
STOPS = [(0.00, (8, 10, 20)), (0.18, (60, 34, 18)), (0.40, (170, 92, 28)), (0.62, (240, 160, 60)),
         (0.82, (255, 215, 140)), (1.0, (255, 248, 228))]


def ramp(rad: np.ndarray) -> Image.Image:
    v = np.clip(np.log1p(np.nan_to_num(rad, nan=0.0)) / np.log1p(TOP), 0, 1)
    rgb = np.zeros(v.shape + (3,), np.float32)
    for (a, ca), (b, cb) in zip(STOPS, STOPS[1:]):
        m = (v >= a) & (v <= b)
        t = ((v - a) / (b - a))[m][:, None]
        rgb[m] = np.array(ca) * (1 - t) + np.array(cb) * t
    alpha = np.clip(v * 3.2, 0, 1)
    light = Image.fromarray(np.dstack([rgb, alpha * 255]).astype(np.uint8), "RGBA")
    glow = light.filter(ImageFilter.GaussianBlur(1.6))
    ground = Image.new("RGBA", light.size, GROUND + (255,))
    out = Image.alpha_composite(ground, glow)
    out = Image.alpha_composite(out, light)
    return out.convert("RGB")


def main() -> int:
    src = Path(sys.argv[1])
    kx = math.cos(math.radians((BOX[1] + BOX[3]) / 2))
    height = round(WIDTH * (BOX[3] - BOX[1]) / ((BOX[2] - BOX[0]) * kx))
    OUT.mkdir(parents=True, exist_ok=True)
    meta = {"product": PRODUCT, "credit": "NASA Black Marble (Román et al. 2018), NOAA-20 VIIRS, via the night-lights study",
            "box": list(BOX), "px": [WIDTH, height], "top_nW": TOP, "unit": "nW/cm²/sr", "frames": []}
    for y in YEARS:
        with rasterio.open(src / f"{y}.tif") as r:
            win = rasterio.windows.from_bounds(*BOX, r.transform)
            a = r.read(1, window=win, boundless=True, fill_value=0, out_shape=(height, WIDTH),
                       resampling=Resampling.average).astype(np.float32)
        a[a < 0] = 0
        name = f"{y}.webp"
        ramp(a).save(OUT / name, "WEBP", quality=72, method=6)
        meta["frames"].append({"year": y, "file": name, "light_sum": round(float(np.nansum(a)), 1),
                               "bytes": (OUT / name).stat().st_size})
        print(f"  {y}: {WIDTH} x {height}, light summed {np.nansum(a):,.0f}, {(OUT / name).stat().st_size // 1024} KB")
    (OUT / "frames.json").write_text(json.dumps(meta, indent=1, ensure_ascii=False) + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
