#!/usr/bin/env python3
"""The country at the end of the home page's road: Indonesia's lights in 2025, as points.

Reads the night-lights card's last frame (openstudy/tools/tiles-src/nightlights or the frame embedded in
openstudy/public/tiles/nightlights.svg: NASA Black Marble's yearly composite VJ146A4 for 2025 on the card's fixed log scale,
box 95-141.5 E, 11.5 S-6.5 N), turns the picture's ember scale back into a 0-1 brightness, and writes the cells that carry
light inside Indonesia as [longitude, latitude, brightness]. The coastline's points come from src/data/brain-map-points.json.

    python3 -I openstudy/tools/road-lights.py <frame.ppm, P6>
"""
import json, sys
from pathlib import Path

STOPS = [(0.00, (8, 10, 20)), (0.18, (60, 34, 18)), (0.40, (170, 92, 28)), (0.62, (240, 160, 60)), (0.82, (255, 215, 140)), (1.0, (255, 248, 228))]
LUM = [(k, 0.30 * r + 0.59 * g + 0.11 * b) for k, (r, g, b) in STOPS]
BOX = (95.0, -11.5, 141.5, 6.5)


def bright(r, g, b):
    y = 0.30 * r + 0.59 * g + 0.11 * b
    for (a, la), (c, lc) in zip(LUM, LUM[1:]):
        if y <= lc:
            return a + (c - a) * max(0.0, y - la) / (lc - la)
    return 1.0


raw = Path(sys.argv[1]).read_bytes()
head, off = [], 0
while len(head) < 4:
    end = min(i for i in (raw.find(b" ", off), raw.find(b"\n", off)) if i >= 0)
    head.append(raw[off:end]); off = end + 1
W, H = int(head[1]), int(head[2])
px = raw[off:]
val = [[bright(*px[3 * (y * W + x): 3 * (y * W + x) + 3]) for x in range(W)] for y in range(H)]
MAP = json.loads((Path(__file__).resolve().parents[1] / "src" / "data" / "brain-map-points.json").read_text())
NEAR = [tuple(p) for p in MAP["land"] + MAP["coast"]]          # Indonesia only: that file already leaves the neighbours out


def indonesia(lon, lat):
    if 103.2 < lon < 104.6 and lat > 1.18:                     # Johor and Singapore, a few kilometres from Batam
        return False
    return any(abs(lon - a) < 0.34 and abs(lat - b) < 0.34 and (lon - a) ** 2 + (lat - b) ** 2 < 0.34 ** 2 for a, b in NEAR)


pts = []
for y in range(0, H - 1, 2):                       # one point for each 2 x 2 cells: its brightest, at that cell's own place
    for x in range(0, W - 1, 2):
        v, i, j = max((val[y + j][x + i], i, j) for j in (0, 1) for i in (0, 1))
        if v < 0.2:
            continue
        lon = BOX[0] + (x + i + 0.5) / W * (BOX[2] - BOX[0]); lat = BOX[3] - (y + j + 0.5) / H * (BOX[3] - BOX[1])
        if indonesia(lon, lat):
            pts.append([round(lon, 2), round(lat, 2), round(v, 2)])
out = Path(__file__).resolve().parents[1] / "src" / "data" / "road-lights.json"
out.write_text(json.dumps({"source": "NASA Black Marble VJ146A4, 2025", "box": BOX, "points": pts}, separators=(",", ":")) + "\n")
print(W, H, len(pts), "points", out.stat().st_size, "bytes; brightest", max(p[2] for p in pts))
