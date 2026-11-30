#!/usr/bin/env python3
"""The relief region for the transport video: Greater Jakarta and the coast west of it (the plants at Suralaya and Cilegon,
for the air chapter), sharper than the kit's Indonesia region, which has 120 pixels a degree (a pixel about 900 m: the
thirteen cities and regencies would be a blur, and the kit draws the map's shapes on one 2048-pixel canvas over the
region's whole box, so on Indonesia's box each of them would be a few pixels wide).

    uv run --no-project --with pillow --with numpy python video/cases/transport/make_region.py [--tiles <cache folder>]

Writes video/cases/transport/region/day.jpg, elev.png and region.json (video.json three_d.region = "region").
- day.jpg: true colour, EOX Sentinel-2 cloudless 2016 (EPSG:4326 tiles, zoom 10, about 76 m a pixel), cut to the box.
  Licence: CC BY 4.0, "EOxCloudless https://cloudless.eox.at by EOX IT Services GmbH (Contains modified Copernicus
  Sentinel data 2016)": the credit goes on screen wherever the map shows. (The years from 2018 are CC BY-NC-SA; the 2017
  layer, also CC BY, has no data over Java at this zoom.)
- elev.png: the heights of the kit's own Indonesia region (NOAA ETOPO 2022, 30 arc-seconds, public domain), cut to the
  box and resampled smoothly to the picture's size; heights 0 to 5000 m in red (high byte) and green (low byte), land in
  blue, as the kit's relief tool writes them.
The tiles are fetched once into the cache folder (default: a folder beside this file's region, not kept in git).
"""
import argparse
import io
import json
import math
import subprocess
import time
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
KIT = Path.home() / "Documents/MyWork/explainer-video-kit/kit/engine/3d/regions/indonesia"
BOX = (105.80, -7.05, 107.40, -5.30)                  # west, south, east, north
LAYER, Z = "s2cloudless", 10                  # (the 2016 layer: the 2017 one has no data over Java at this zoom)
TW = 180 / 2 ** Z                                     # degrees a tile (EOX's WGS84 set: 2^(z+1) x 2^z tiles of 256 px)
PX = 256 / TW                                         # pixels a degree
URL = "https://tiles.maps.eox.at/wmts/1.0.0/{layer}/default/WGS84/{z}/{row}/{col}.jpg"
CREDIT = ("EOxCloudless https://cloudless.eox.at by EOX IT Services GmbH (Contains modified Copernicus Sentinel data 2016), "
          "CC BY 4.0")

ap = argparse.ArgumentParser()
ap.add_argument("--tiles", default=str(HERE / "region" / "tiles"))
a = ap.parse_args()
cache = Path(a.tiles)
cache.mkdir(parents=True, exist_ok=True)
W, S, E, N = BOX
c0, c1 = int(math.floor((W + 180) / TW)), int(math.floor((E + 180) / TW))
r0, r1 = int(math.floor((90 - N) / TW)), int(math.floor((90 - S) / TW))
mos = Image.new("RGB", ((c1 - c0 + 1) * 256, (r1 - r0 + 1) * 256))
for r in range(r0, r1 + 1):
    for c in range(c0, c1 + 1):
        f = cache / f"{LAYER}-{Z}-{r}-{c}.jpg"
        if not f.exists() or f.stat().st_size < 1000:
            subprocess.run(["curl", "-s", "-f", "--max-time", "30", "-o", str(f), URL.format(layer=LAYER, z=Z, row=r, col=c)], check=True)
            time.sleep(0.15)
        mos.paste(Image.open(f).convert("RGB"), ((c - c0) * 256, (r - r0) * 256))
# the box inside the mosaic
lon0, lat0 = c0 * TW - 180, 90 - r0 * TW
x0, x1 = (W - lon0) * PX, (E - lon0) * PX
y0, y1 = (lat0 - N) * PX, (lat0 - S) * PX
cols, rows = int(round((E - W) * PX)), int(round((N - S) * PX))
day = mos.transform((cols, rows), Image.EXTENT, (x0, y0, x1, y1), Image.BICUBIC)
out = HERE / "region"
out.mkdir(exist_ok=True)
day.save(out / "day.jpg", quality=90, optimize=True)

# heights: the kit's Indonesia region at 120 px a degree, cut to the box, resampled smoothly
info = json.loads((KIT / "region.json").read_text())
KW, KS, KE, KN = info["box"]
kpx = info["px_per_degree"]
el = np.asarray(Image.open(KIT / "elev.png").convert("RGB")).astype(np.float32)
h = (el[..., 0] * 256 + el[..., 1]) / 65535 * 5000
land = el[..., 2] / 255
ex0, ex1, ey0, ey1 = (W - KW) * kpx, (E - KW) * kpx, (KN - N) * kpx, (KN - S) * kpx
def cut(arr):
    im = Image.fromarray(arr.astype(np.float32), mode="F")
    return np.asarray(im.transform((cols, rows), Image.EXTENT, (ex0, ey0, ex1, ey1), Image.BICUBIC))
hz, lz = np.clip(cut(h), 0, 5000), cut(land)
v = np.round(hz / 5000 * 65535).astype(np.uint32)
rgb = np.zeros((rows, cols, 3), dtype=np.uint8)
rgb[..., 0], rgb[..., 1], rgb[..., 2] = v >> 8, v & 255, (lz > 0.5).astype(np.uint8) * 255
Image.fromarray(rgb).save(out / "elev.png", optimize=True)
(out / "region.json").write_text(json.dumps({"name": "Greater Jakarta", "box": list(BOX), "px_per_degree": round(PX, 2), "sources": {
    "day.jpg": f"{CREDIT}; WGS84 tiles, zoom {Z}, {LAYER}, cut to the box",
    "elev.png": "NOAA ETOPO 2022 (30 arc-seconds; public domain), from the kit's Indonesia region, cut to the box and resampled; "
                "heights 0 to 5000 m in red/green, land in blue"}, "credit": CREDIT}, indent=1) + "\n")
print(f"region: day.jpg and elev.png {cols} x {rows} ({PX:.0f} px a degree), {(c1 - c0 + 1) * (r1 - r0 + 1)} tiles, highest {hz.max():.0f} m")
