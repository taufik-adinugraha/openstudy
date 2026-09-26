"""Display only · the home-page card tile, openstudy/public/tiles/airasean.svg, from the hero map's data.

The same burning season as the dashboard's opening map (pipeline/hero.py), coarsened and looped: GEOS-CF's
PM2.5 field breathing frame by frame (each frame the mean of ten days), satellite fire detections flaring
where they were densest, and the reference monitors as rings filled with their measured PM2.5 for the same
frame, on the field's colour scale. Built from web/public/data/hero.json only; nothing is invented between
values: frames step (steps(1, end)), they never blend. Format follows openstudy/tools/make_tiles.py: a 400 x 240
viewBox with slice, literal colours, motion from one @keyframes rule per layer reading per-element custom
properties (so it animates inside an <img>), and a reduced-motion still at the peak frame. Toned to sit with the
other tiles: a dark ground, the field at reduced opacity, sparse fire points jittered off the grid.
"""

from __future__ import annotations

import base64
import json

import numpy as np

import config

W, H = 400, 240
BOX = (93.0, 10.0, 110.0, 21.0)          # the tile's crop of the hero map: west, south, east, north
CELL = 0.75                              # field cells, degrees
FRAME_DAYS = 10
N_FIRES = 150
RAMP = ["#863E07", "#A35302", "#BE6C08", "#D98511", "#F3A01B", "#FEC264", "#FEE4B7"]   # the dark theme's --pm ramp
FIRE = "#63E3F0"
SRC = config.CASE_DIR / "web" / "public" / "data" / "hero.json"
OUT = config.REPO_ROOT / "openstudy" / "public" / "tiles" / "airasean.svg"


def dec(s: str, dtype=np.uint8) -> np.ndarray:
    return np.frombuffer(base64.b64decode(s), dtype=dtype)


def colour_class(k: float) -> str:
    return "none" if not np.isfinite(k) else RAMP[int(round(k))]


def unrle(s: str, n: int) -> np.ndarray:
    b = base64.b64decode(s)
    out = np.empty(n, np.uint8)
    i = 0
    for k in range(0, len(b), 2):
        out[i:i + b[k + 1]] = b[k]
        i += b[k + 1]
    return out


def unvarint(s: str) -> np.ndarray:
    b = base64.b64decode(s)
    vals, cur, shift, prev = [], 0, 0, 0
    for x in b:
        cur |= (x & 0x7F) << shift
        if x & 0x80:
            shift += 7
            continue
        prev += cur
        vals.append(prev)
        cur, shift = 0, 0
    return np.array(vals, dtype=np.int64)


def main() -> None:
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(OUT))
    out = __import__("pathlib").Path(ap.parse_args().out)
    D = json.loads(SRC.read_text())
    g, br = D["grid"], D["scale"]["breaks"]
    nd = D["days"]
    frames = [list(range(a, min(nd, a + FRAME_DAYS))) for a in range(0, nd, FRAME_DAYS)]
    nf = len(frames)
    grid = np.stack([unrle(s, g["nlat"] * g["nlon"]).reshape(g["nlat"], g["nlon"]).astype(float) for s in g["days"]])
    grid[grid == 255] = np.nan
    sx = W / (BOX[2] - BOX[0])
    sy = H / (BOX[3] - BOX[1])
    X = lambda lon: (lon - BOX[0]) * sx
    Y = lambda lat: (BOX[3] - lat) * sy
    lats = g["lat0"] + np.arange(g["nlat"]) * g["d"]
    lons = g["lon0"] + np.arange(g["nlon"]) * g["d"]
    peak = D["peak"]["index"] // FRAME_DAYS
    cells = []
    for la in np.arange(BOX[1], BOX[3], CELL):
        for lo in np.arange(BOX[0], BOX[2], CELL):
            mi = (lats >= la) & (lats < la + CELL)
            mj = (lons >= lo) & (lons < lo + CELL)
            if not mi.any() or not mj.any():
                continue
            sub = grid[:, mi][:, :, mj]
            vals = [float(np.round(np.nanmedian(sub[fr]))) if np.isfinite(sub[fr]).any() else np.nan for fr in frames]
            sty = "".join(f"--c{k}:{colour_class(v)};" for k, v in enumerate(vals))
            cells.append(f'<rect class="f" x="{X(lo):.1f}" y="{Y(la + CELL):.1f}" width="{CELL * sx + 0.6:.1f}" '
                         f'height="{CELL * sy + 0.6:.1f}" style="{sty}"/>')
    # fires: the densest 0.25-degree cells over the season, each flaring with its own count per frame
    fg = D["fire_grid"]
    per = np.zeros((nf, int(fg["nlat"] / 2.5) + 1, int(fg["nlon"] / 2.5) + 1))
    for d in range(nd):
        c = unvarint(D["fires"][d])
        i, j = c // fg["nlon"], c % fg["nlon"]
        np.add.at(per, (d // FRAME_DAYS, (i / 2.5).astype(int), (j / 2.5).astype(int)), 1)
    tot = per.sum(axis=0)
    fires = []
    q = np.percentile(per[per > 0], 90) if (per > 0).any() else 1
    rng = np.random.default_rng(config.SEED)
    for flat in np.argsort(tot, axis=None)[::-1][:N_FIRES]:
        i, j = np.unravel_index(flat, tot.shape)
        la, lo = fg["lat0"] + (i + rng.uniform(0.15, 0.85)) * 0.25, fg["lon0"] + (j + rng.uniform(0.15, 0.85)) * 0.25
        if not (BOX[0] <= lo <= BOX[2] and BOX[1] <= la <= BOX[3]) or tot[i, j] == 0:
            continue
        sty = "".join(f"--o{k}:{(0 if per[k, i, j] == 0 else 0.35 + 0.65 * min(1.0, per[k, i, j] / q)):.2f};" for k in range(nf))
        fires.append(f'<circle class="x" cx="{X(lo):.1f}" cy="{Y(la):.1f}" r="1.3" style="{sty}"/>')
    # monitors: grouped in 0.5-degree cells (Bangkok's many would overlap), filled with their frame means
    mon = np.stack([dec(s).astype(float) for s in D["monitors"]])       # colour classes, 255 = none
    mon[mon == 255] = np.nan
    st = np.array(D["stations"])
    key = np.floor(st[:, 0] / 0.5).astype(int) * 1000 + np.floor(st[:, 1] / 0.5).astype(int)
    rings = []
    for k in np.unique(key):
        m = key == k
        la, lo = st[m, 0].mean(), st[m, 1].mean()
        if not (BOX[0] <= lo <= BOX[2] and BOX[1] <= la <= BOX[3]):
            continue
        vals = [float(np.round(np.nanmedian(mon[fr][:, m]))) if np.isfinite(mon[fr][:, m]).any() else np.nan for fr in frames]
        sty = "".join(f"--c{i}:{colour_class(v)};" for i, v in enumerate(vals))
        rings.append(f'<circle class="m" cx="{X(lo):.1f}" cy="{Y(la):.1f}" r="{2.6 if m.sum() < 5 else 3.6}" style="{sty}"/>')
    # outline
    paths = []
    for ring in D["outline"]:
        pts = [(ring[k] / 100, ring[k + 1] / 100) for k in range(0, len(ring), 2)]
        if not any(BOX[0] - 1 <= a <= BOX[2] + 1 and BOX[1] - 1 <= b <= BOX[3] + 1 for a, b in pts):
            continue
        paths.append("M" + "L".join(f"{X(a):.1f} {Y(b):.1f}" for a, b in pts) + "Z")
    pct = [f"{k / nf * 100:.4g}%" for k in range(nf)]
    fk = "\n  ".join(f"{p} {{ fill: var(--c{k}); }}" for k, p in enumerate(pct))
    ok = "\n  ".join(f"{p} {{ opacity: var(--o{k}); }}" for k, p in enumerate(pct))
    dur = nf * 0.8
    css = f"""/* Built by cases/air-asean/pipeline/tile.py from the dashboard's hero data: the {D['days']}-day burning
   season, {nf} frames of {FRAME_DAYS} days each, one loop in {dur:.1f} s. The field is GEOS-CF's modelled PM2.5
   (a model); the rings are reference monitors filled with the PM2.5 they measured in the same frame, on the
   same scale; the bright points are VIIRS fire detections, densest cells only. Colours are literal. */
.f {{ fill: var(--c0); animation: aa-field {dur:.1f}s steps(1, end) infinite; }}
.m {{ fill: var(--c0); stroke: #E9EBEF; stroke-width: 0.8; animation: aa-field {dur:.1f}s steps(1, end) infinite; }}
.x {{ fill: {FIRE}; opacity: var(--o0); animation: aa-fire {dur:.1f}s steps(1, end) infinite; }}
.haze {{ opacity: 0.55; }}
.land {{ fill: none; stroke: #9BA3AF; stroke-opacity: 0.5; stroke-width: 0.6; }}
@keyframes aa-field {{
  {fk}
}}
@keyframes aa-fire {{
  {ok}
}}
@media (prefers-reduced-motion: reduce) {{
  .f, .m {{ animation: none; fill: var(--c{peak}); }}
  .x {{ animation: none; opacity: var(--o{peak}); }}
}}"""
    svg = f"""<svg viewBox="0 0 {W} {H}" preserveAspectRatio="xMidYMid slice" xmlns="http://www.w3.org/2000/svg">
<style type="text/css">/* <![CDATA[ */
{css}
/* ]]> */</style>
<rect width="{W}" height="{H}" fill="#0E1116"/>
<g class="haze">{"".join(cells)}</g>
<path class="land" d="{" ".join(paths)}"/>
<g>{"".join(fires)}</g>
<g>{"".join(rings)}</g>
</svg>
"""
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(svg)
    print(f"  wrote {out}: {len(svg) / 1024:.0f} KB, {len(cells)} cells, {len(fires)} fire cells, "
          f"{len(rings)} monitor groups, {nf} frames")


if __name__ == "__main__":
    main()
