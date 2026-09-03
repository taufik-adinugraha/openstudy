#!/usr/bin/env python3
"""Draw the two card tiles that were still photographs.

Eight of the ten cases had a purpose-drawn SVG whose motion is the phenomenon the case
measures; nightlights and poverty had stock stills, so `tileFor()` reported eight of ten
animated and the front page had to hedge. These two are the gap.

Both are built from the case's own published web data, joined on the case's own ids
(514/514 in both, checked below and asserted, because a tile drawn from a half-matched
join is a picture of nothing). Nothing here is decorative:

  nightlights  "Is your night getting brighter?" — 514 regencies, filled by real
               annual mean radiance, and the animation steps through the eight
               complete years 2018-2025. The archipelago brightening on the card IS
               the finding. The dark east stays dark, which is the other half of it.

  poverty      "Can a satellite tell you which districts are poor?" — 514 regencies
               filled by the 2025 population-weighted estimate, and each one breathes
               with the width of its own credible interval. Where the model is unsure,
               the shape is visibly unsure. That is the case's actual answer.

Motion uses ONE @keyframes rule reading per-element CSS custom properties, rather than
514 SMIL <animate> elements: same trick the transit tile already uses for `--d`/`--t`,
a fraction of the bytes, and it still animates inside an <img> (declarative CSS runs
there; script does not). Geometry is shared between the glow and core layers through
<defs> + two <use>, so each coastline is stored once rather than three times. There is
deliberately no separate dark "land" layer: document CSS cannot select into a <use>
shadow tree, so a third <use> would inherit the same animation as the lit ones and
defeat its own purpose. A floor on the animated opacity does the job for nothing.

    python3 openstudy/tools/make_tiles.py [--tol-px 0.45] [--check]

`--check` redraws into memory and compares against what is on disk, so the tiles can be
verified in CI without being rewritten.
"""

from __future__ import annotations

import argparse
import importlib.util
import json
import math
import pathlib
import sys
from importlib.machinery import SourceFileLoader

ROOT = pathlib.Path(__file__).resolve().parents[2]
OUT = ROOT / "openstudy" / "public" / "tiles"

W, H = 400, 240          # the tile's native box; cards render it at 5:3
PAD = 6


def _load(name: str, rel: str):
    """Import a case pipeline module by path.

    Douglas-Peucker and the polyline5-63 decoder both already exist in this repository
    and are already exercised by the pipelines that own them. Importing beats a third
    copy: a simplifier that quietly disagrees with the one used to build the case's
    own map would put a different coastline on the card than on the page.
    """
    spec = importlib.util.spec_from_loader(name, SourceFileLoader(name, str(ROOT / rel)))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


_shapes = _load("jk_shapes", "cases/jakarta-sinking/pipeline/shapes.py")
_pov = _load("pov_extract", "cases/poverty-map/pipeline/plain_extract.py")
simplify, m_per_deg_lon = _shapes.simplify, _shapes.m_per_deg_lon
ring_of = _pov.ring_of


# ------------------------------------------------------------------ geometry helpers
def rings_from_geojson(feat: dict) -> list[list[list[float]]]:
    g = feat.get("geometry") or {}
    t, c = g.get("type"), g.get("coordinates") or []
    if t == "Polygon":
        return [r for r in c]
    if t == "MultiPolygon":
        return [r for poly in c for r in poly]
    return []


def thin(rings: list[list[list[float]]], tol_m: float) -> list[list[list[float]]]:
    """Simplify every ring of ONE unit, backing off if the unit would vanish entirely.

    The fallback is scoped to the unit, not the ring: a regency is allowed to lose its
    offshore specks, but a regency that loses all of its rings would leave a hole in the
    map, so that unit alone is redrawn at a finer tolerance.
    """
    for attempt_m in (tol_m, tol_m / 3.0, tol_m / 12.0, 0.0):
        out = []
        for r in rings:
            if len(r) < 4:
                continue
            if attempt_m == 0.0:
                out.append(r)
                continue
            lat = sum(p[1] for p in r) / len(r)
            tx = attempt_m / max(m_per_deg_lon(lat), 1.0)
            ty = attempt_m / 111_320.0
            s = simplify(r, tx, ty)
            if len(s) >= 4:
                out.append(s)
        if out:
            return out
    return []


def project(bbox: tuple[float, float, float, float]):
    """Equirectangular, longitude corrected at the mean latitude, fitted to the box.

    Indonesia is 46 degrees wide and 17 tall, so it fits the tile's width and sits as a
    band with dark above and below. That is the right crop for this subject: the story
    on both cards is east-west, and cropping to fill the height would cut off Papua on
    one side and Aceh on the other.
    """
    x0, y0, x1, y1 = bbox
    kx = math.cos(math.radians((y0 + y1) / 2.0))
    dx, dy = (x1 - x0) * kx, (y1 - y0)
    s = min((W - 2 * PAD) / dx, (H - 2 * PAD) / dy)
    ox = (W - dx * s) / 2.0
    oy = (H - dy * s) / 2.0

    def to_px(lon: float, lat: float) -> tuple[float, float]:
        return (ox + (lon - x0) * kx * s, oy + (y1 - lat) * s)

    # Pixels per degree of latitude, so a caller can ask for a tolerance in tile
    # pixels — the only unit that means anything for a 400x240 card. Asking in metres
    # invites the mistake this replaced: 1,100 m sounds conservative and is 0.08 px
    # at this scale, which kept every vertex and produced a 718 KB tile.
    return to_px, s


def path_d(rings: list[list[list[float]]], to_px) -> str:
    """Project one unit's rings to a path, dropping the ones too small to see.

    The sub-pixel filter is unit-aware for the same reason `thin`'s fallback is. Both
    tiles first came out with 513 of 514 regencies, and both dropped the same one:
    Kepulauan Seribu, the Thousand Islands, which is 116 separate rings none of which
    is a third of a pixel across even though the archipelago as a whole spans 4 x 7 px.
    Every ring failed individually and the regency vanished. So if the filter would
    empty a unit, its largest ring is kept at whatever size it is — real geometry, just
    small, rather than a hole in the map or an invented dot at the centroid.
    """
    projected = []
    for r in rings:
        pts = [to_px(p[0], p[1]) for p in r]
        xs, ys = [q[0] for q in pts], [q[1] for q in pts]
        extent = max(max(xs) - min(xs), max(ys) - min(ys))
        projected.append((extent, pts))
    if not projected:
        return ""
    keep = [pts for extent, pts in projected if extent >= 0.33]
    if not keep:
        keep = [max(projected, key=lambda t: t[0])[1]]

    parts = []
    for pts in keep:
        seg = [f"M{pts[0][0]:.1f} {pts[0][1]:.1f}"]
        seg += [f"L{x:.1f} {y:.1f}" for x, y in pts[1:-1]]
        seg.append("Z")
        parts.append("".join(seg))
    return "".join(parts)


# ------------------------------------------------------------------ colour
def ramp(stops: list[tuple[float, tuple[int, int, int]]], t: float) -> str:
    t = 0.0 if t < 0 else 1.0 if t > 1 else t
    for i in range(len(stops) - 1):
        a, ca = stops[i]
        b, cb = stops[i + 1]
        if a <= t <= b:
            f = 0.0 if b == a else (t - a) / (b - a)
            r, g, bl = (round(ca[j] + (cb[j] - ca[j]) * f) for j in range(3))
            return f"#{r:02X}{g:02X}{bl:02X}"
    return f"#{stops[-1][1][0]:02X}{stops[-1][1][1]:02X}{stops[-1][1][2]:02X}"


# ------------------------------------------------------------------ nightlights
def build_nightlights(tol_px: float) -> str:
    base = ROOT / "cases" / "nightlights-pulse" / "web" / "public" / "data"
    ser = json.loads((base / "plain-series.json").read_text())
    geo = json.loads((base / "regencies.geojson").read_text())

    months, bright = ser["months"], ser["bright"]
    feats = {f["properties"]["id"]: f for f in geo["features"]}
    ids = [i for i in bright if i in feats]
    assert len(ids) == len(bright) == len(feats) == 514, \
        f"join broke: {len(ids)} of {len(bright)} series matched {len(feats)} shapes"

    # Complete calendar years only. The record runs 2018-01 to 2026-07, so 2026 is
    # seven months and would read as a collapse in brightness rather than a short year.
    by_year: dict[str, list[int]] = {}
    for k, m in enumerate(months):
        by_year.setdefault(m[:4], []).append(k)
    years = sorted(y for y, ix in by_year.items() if len(ix) == 12)
    assert years, "no complete year in the record"

    annual = {i: [sum(bright[i][k] for k in by_year[y]) / 12.0 for y in years] for i in ids}

    # TWO CHANNELS, TWO FACTS, and the split is forced by how skewed the data is.
    #
    # Radiance across the 514 regencies runs from 0.001 to 65.9 with a median of 0.117.
    # A magnitude scale — even log1p clipped at the 5th and 95th centiles — puts that
    # median at t = 0.04, which is the darkest colour in any ramp. The first render was
    # a black rectangle. True, and useless: most of Indonesia genuinely is dark at
    # night, but a card has to be legible to earn the click that leads to the page where
    # the magnitudes are.
    #
    # So colour is the unit's RANK among the 514 by its brightest year, which spreads
    # the palette over the real spatial pattern and still preserves the ordering that
    # matters (Java and the Sumatran cities bright, Papua and Maluku dark). Motion is
    # each unit's own trajectory, its annual mean as a fraction of its own peak, so a
    # regency that tripled visibly climbs and a flat one sits still.
    #
    # Neither channel is a magnitude, and the caption on the card must not imply one.
    peak = {i: max(vs) for i, vs in annual.items()}
    order = sorted(ids, key=lambda i: peak[i])
    rank = {i: k / (len(order) - 1) for k, i in enumerate(order)}

    # Opacity band, not 0..1: the floor keeps a dark regency drawn as land, because a
    # hole in the archipelago reads as "no data" when the finding is "no light".
    LOW, HIGH = 0.40, 1.0
    norm = {}
    for i, vs in annual.items():
        pk = peak[i]
        norm[i] = [LOW + (HIGH - LOW) * (v / pk if pk > 0 else 0.0) for v in vs]

    xs = [p[0] for i in ids for r in rings_from_geojson(feats[i]) for p in r]
    ys = [p[1] for i in ids for r in rings_from_geojson(feats[i]) for p in r]
    to_px, ppd = project((min(xs), min(ys), max(xs), max(ys)))
    tol_m = (tol_px / ppd) * 111_320.0

    NL = [(0.00, (0x0E, 0x1B, 0x3A)), (0.35, (0x1D, 0x4E, 0xD8)),
          (0.62, (0x22, 0xD3, 0xEE)), (0.85, (0xBD, 0xF3, 0xFF)),
          (1.00, (0xFF, 0xFF, 0xFF))]

    units = []
    for i in ids:
        d = path_d(thin(rings_from_geojson(feats[i]), tol_m), to_px)
        if not d:
            continue
        # One custom property per year, not one list property: a keyframe stop reads a
        # single value, so `--y0 … --y7` is what the animation can actually address.
        sty = "".join(f"--y{k}:{v:.3f};" for k, v in enumerate(norm[i]))
        units.append(f'<path class="u" d="{d}" fill="{ramp(NL, rank[i])}" style="{sty}"/>')

    assert len(units) == 514, f"only {len(units)} of 514 regencies drawn"

    n = len(years)
    pct = [f"{(k / n) * 100:.4g}%" for k in range(n)]
    frames = "\n  ".join(
        f"{p} {{ opacity: var(--y{k}); }}" for k, p in enumerate(pct)
    ) + f"\n  100% {{ opacity: var(--y0); }}"

    css = f"""/* Extracted from the case's own published series; colours are literal so the
   file stands alone. TWO CHANNELS: colour is the regency's rank among all 514 by its
   brightest year, and the animation steps through {years[0]}-{years[-1]}, one second per year,
   showing each regency's annual mean against its OWN peak. Neither is a magnitude.
   Radiance here spans 0.001 to 65.9 with a median of 0.117, so a magnitude scale
   renders the country black; the page carries the magnitudes, the card carries the
   pattern and the direction of travel. */
/* The animation is bound to `.u` itself and NOT to an ancestor class. `.u` lives in
   <defs>, and a <use> clone is matched by selectors against the ORIGINAL element's
   position in the tree, so `.lit .u` matches nothing: the first draft of this file
   combined that dead selector with `opacity: 0` and shipped an invisible tile. Both
   <use> layers therefore run the same animation, which is what the glow needs anyway. */
.u {{ stroke: #16263A; stroke-width: 0.2; opacity: var(--y0);
      animation: nl-years {n}s steps(1, end) infinite; }}
.glow {{ filter: url(#nl-bloom); opacity: 0.85; }}
@keyframes nl-years {{
  {frames}
}}
@media (prefers-reduced-motion: reduce) {{
  .u {{ animation: none; opacity: var(--y{n - 1}); }}
}}"""

    return f"""<svg viewBox="0 0 {W} {H}" preserveAspectRatio="xMidYMid slice" xmlns="http://www.w3.org/2000/svg">
<style type="text/css">/* <![CDATA[ */
{css}
/* ]]> */</style>
<defs>
  <filter id="nl-bloom" x="-60%" y="-60%" width="220%" height="220%">
    <feGaussianBlur stdDeviation="4.5"/>
  </filter>
  <g id="nl-units">
    {"".join(units)}
  </g>
</defs>
<rect width="{W}" height="{H}" fill="#060A12"/>
<g class="glow"><use href="#nl-units"/></g>
<use href="#nl-units"/>
</svg>
"""


# ------------------------------------------------------------------ poverty
def build_poverty(tol_px: float) -> str:
    base = ROOT / "cases" / "poverty-map" / "web" / "public" / "data"
    est = json.loads((base / "estimates.json").read_text())
    geo = json.loads((base / "adm2.geo.json").read_text())

    year = str(est["latest"])
    vals, lo_, hi_, pop = est["est"][year], est["lo"], est["hi"], est["pop"]
    parents, ids = est["parents"], geo["ids"]
    assert len(set(parents) & set(ids)) == len(set(ids)) == 514, "adm3->adm2 join broke"

    # Population-weighted up to the regency, because the estimates are published per
    # kecamatan and the geometry is per regency. An unweighted mean would let a village
    # of four hundred outvote a district of a million.
    #
    # Eight of the 7,069 rows carry no estimate in ANY year, and they are not districts:
    # their pcodes end 88888/99999, their parent is empty, and their names are Danau
    # Toba, Waduk Cirata, Waduk Kedungombo and Hutan — lakes, reservoirs and forest, the
    # residual polygons COD-AB uses for water. They are skipped on the parent test, not
    # on the null test, so a genuine missing estimate could never slip through as zero.
    real = set(ids)
    num: dict[str, float] = {}
    wid: dict[str, float] = {}
    den: dict[str, float] = {}
    skipped = 0
    for k, par in enumerate(parents):
        if par not in real:
            skipped += 1
            continue
        if vals[k] is None or lo_[k] is None or hi_[k] is None:
            raise SystemExit(f"  poverty: {est['pcodes'][k]} is a real regency's "
                             f"kecamatan but has no {year} estimate — refusing to "
                             f"draw it as zero")
        w = max(pop[k], 0.0)
        num[par] = num.get(par, 0.0) + vals[k] * w
        wid[par] = wid.get(par, 0.0) + max(hi_[k] - lo_[k], 0.0) * w
        den[par] = den.get(par, 0.0) + w
    assert skipped == 8, f"expected 8 non-district rows, skipped {skipped}"
    assert len(den) == 514, f"only {len(den)} of 514 regencies got a weight"
    rate = {u: (num[u] / den[u] if den.get(u) else 0.0) for u in ids}
    width = {u: (wid[u] / den[u] if den.get(u) else 0.0) for u in ids}

    rv = sorted(rate.values())
    r_lo, r_hi = rv[0], rv[-1]
    wv = sorted(width.values())
    # Clipped at the 95th centile so one extreme interval does not flatten the rest.
    w_hi = max(wv[int(len(wv) * 0.95)], 1e-9)

    bbox, step = geo["bbox"], geo["step"]
    shapes = {u: [ring_of(e, bbox, step) for e in geo["shapes"][k]]
              for k, u in enumerate(ids)}
    xs = [p[0] for rs in shapes.values() for r in rs for p in r]
    ys = [p[1] for rs in shapes.values() for r in rs for p in r]
    to_px, ppd = project((min(xs), min(ys), max(xs), max(ys)))
    tol_m = (tol_px / ppd) * 111_320.0

    PV = [(0.00, (0x10, 0x20, 0x46)), (0.28, (0x2B, 0x3F, 0xA8)),
          (0.55, (0x7C, 0x3A, 0xED)), (0.78, (0xE8, 0x35, 0xB0)),
          (1.00, (0xFF, 0xC4, 0x6B))]

    units = []
    for k, u in enumerate(ids):
        rings = [r for r in shapes[u] if r]
        d = path_d(thin(rings, tol_m), to_px)
        if not d:
            continue
        t = (rate[u] - r_lo) / max(r_hi - r_lo, 1e-9)
        unc = min(width[u] / w_hi, 1.0)
        # --a is the floor the shape breathes down to: a wide interval fades far, a
        # tight one barely moves. --t staggers the phase so the map shimmers rather
        # than pulsing as one block.
        floor = 1.0 - 0.72 * unc
        units.append(
            f'<path class="u" d="{d}" fill="{ramp(PV, t)}" '
            f'style="--a:{floor:.3f};--t:{-(k % 40) * 0.15:.2f}s"/>'
        )

    assert len(units) == 514, f"only {len(units)} of 514 regencies drawn"

    css = f"""/* Extracted from the case's own published estimates; colours are literal so the
   file stands alone. Fill is the {year} population-weighted poverty estimate per
   regency. Motion is the uncertainty itself: each shape breathes down to a floor set
   by the width of its own credible interval, so a district the model is unsure about
   visibly wavers and a district it is confident about holds steady. The page's answer
   to "can a satellite tell you which districts are poor" is "yes, with an error bar",
   and this is that error bar drawn. */
.u {{ stroke: #16203C; stroke-width: 0.2;
       animation: pv-breathe 5.5s ease-in-out var(--t) infinite; }}
.glow {{ filter: url(#pv-bloom); opacity: 0.8; }}
@keyframes pv-breathe {{
  0%, 100% {{ opacity: 1; }}
  50%      {{ opacity: var(--a); }}
}}
@media (prefers-reduced-motion: reduce) {{
  .u {{ animation: none; }}
}}"""

    return f"""<svg viewBox="0 0 {W} {H}" preserveAspectRatio="xMidYMid slice" xmlns="http://www.w3.org/2000/svg">
<style type="text/css">/* <![CDATA[ */
{css}
/* ]]> */</style>
<defs>
  <filter id="pv-bloom" x="-60%" y="-60%" width="220%" height="220%">
    <feGaussianBlur stdDeviation="3.5"/>
  </filter>
  <g id="pv-units">
    {"".join(units)}
  </g>
</defs>
<rect width="{W}" height="{H}" fill="#070B16"/>
<g class="glow"><use href="#pv-units"/></g>
<use href="#pv-units"/>
</svg>
"""


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--tol-px", type=float, default=0.45,
                    help="simplification tolerance in tile pixels (400x240)")
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args()

    made = {"nightlights.svg": build_nightlights(a.tol_px),
            "poverty.svg": build_poverty(a.tol_px)}

    rc = 0
    for name, svg in made.items():
        dest = OUT / name
        kb = len(svg.encode()) / 1024
        if a.check:
            cur = dest.read_text() if dest.exists() else ""
            ok = cur == svg
            print(f"  {name:18} {'matches' if ok else 'DIFFERS from'} disk ({kb:.0f} KB)")
            rc |= 0 if ok else 1
        else:
            dest.write_text(svg)
            print(f"  wrote {name:14} {kb:6.0f} KB")
    return rc


if __name__ == "__main__":
    raise SystemExit(main())
