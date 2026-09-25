"""The dashboard's opening visual and the home-page tile (presentation; judges nothing; outside the freeze).

Panel A, "The rains arriving": every unit of the five regions, drawn from its own simplified
boundary with faint land around it (Natural Earth 1:10m land, public domain). For each unit: the
day this season's rains started under its country's rule (BMKG's for the Tonle Sap and Java), the
unit's own median start over NORMAL (the same rule), and the difference in days. Java's 2026/27
season is under way; its units stay unfilled until the daily job calls them.
    -> web/src/data/hero_rains.json

Panel B, "Planting, seen by radar": the stored Sentinel-1 VH backscatter of each pilot window on its
primary orbit, one frame per acquisition from 2023, averaged to 40 m in linear power, on a
perceptual greyscale in dB, with the registered detector's planting events of that acquisition
tinted. Encoded as WebM (VP9) and MP4 (H.264) with ffmpeg (imageio-ffmpeg's static binary).
    -> web/public/hero/<pilot>.webm, .mp4, <pilot>_poster.png and web/src/data/hero_radar.json

Tile: openstudy/public/tiles/riceasean.svg, the units filling in by start date, looping (SMIL, so
it animates inside an <img>; a reduced-motion still shows the season's end state).

    uv run --with imageio-ffmpeg python pipeline/hero.py [rains] [radar] [tile]
"""

from __future__ import annotations

import datetime as dt
import io
import json
import math
import subprocess
import sys
import zipfile

import numpy as np
import pandas as pd
import requests

import detector
import wording
from checks import COUNTRY, season_start, unit_days
from config import DATA, PILOTS, RADAR_DETECTOR, REGIONS, REPO, ROOT, S1A_END

WEB = ROOT / "web"
NE_URL = "https://naciscdn.org/naturalearth/10m/physical/ne_10m_land.zip"
NE_DIR = DATA / "raw" / "naturalearth"
NORMAL = (1991, 2020)
START = dt.date(2026, 3, 1)                         # the northern search start of this season
ORDER = ["thai_central", "tonle_sap", "mekong", "central_luzon", "java"]
IW = 400.0                                          # inset width, SVG units
BINS = [-15, -5, 5, 15]            # days early/late, on rounded days: < -15, -15..-6, -5..5, 6..15, > 15
CLASSES = ["e2", "e1", "0", "l1", "l2"]
VP9_CRF, X264_CRF = 48, 33                          # sized for about 3 MB across both pilots and formats
TINT = 0.42                                         # the detector's events: a faint wash, the field still visible
TINT_RGB = (224, 64, 192)          # magenta: a hue the rains map does not use (tokens --hv-tint)
NODATA_RGB = (32, 58, 84)          # not paddy / no data: dark slate blue, off the grey ramp (tokens --hv-nodata)
TILE_COL = {"e2": "#7FB0FF", "e1": "#4F80CC", "0": "#7D8794", "l1": "#B97B3C", "l2": "#F2A65A"}


# ── Panel A ────────────────────────────────────────────────────────────────────────────
def land():
    import geopandas as gpd

    NE_DIR.mkdir(parents=True, exist_ok=True)
    shp = NE_DIR / "ne_10m_land.shp"
    if not shp.exists():
        b = requests.get(NE_URL, timeout=300, headers={"User-Agent": "curl/8.5.0"}).content
        zipfile.ZipFile(io.BytesIO(b)).extractall(NE_DIR)
    return gpd.read_file(shp)


def cls(a):
    """The class of a whole-day difference, matching the legend built from BINS on the page."""
    if a is None or not np.isfinite(a):
        return None
    a = int(round(a))
    if a < BINS[0]:
        return "e2"
    if a < BINS[1]:
        return "e1"
    if a <= BINS[2]:
        return "0"
    if a <= BINS[3]:
        return "l1"
    return "l2"


def path_d(geom, proj, tol_px: float) -> str:
    from shapely.geometry import MultiPolygon, Polygon

    polys = [geom] if isinstance(geom, Polygon) else list(getattr(geom, "geoms", []))
    out = []
    largest = None
    for p in polys:
        if not isinstance(p, Polygon):
            continue
        for ring in [p.exterior, *p.interiors]:
            xy = [proj(x, y) for x, y in ring.coords]
            if len(xy) < 4:
                continue
            area = 0.5 * abs(sum(x0 * y1 - x1 * y0 for (x0, y0), (x1, y1) in zip(xy, xy[1:] + xy[:1])))
            d = "M" + "L".join(f"{x:.1f} {y:.1f}" for x, y in xy[:-1]) + "Z"
            if largest is None or area > largest[0]:
                largest = (area, d)
            if area < tol_px ** 2 * 4:
                continue
            out.append(d)
    if not out and largest is not None:              # a small unit keeps its largest ring: no unit disappears
        out.append(largest[1])
    return "".join(out)


def unit_normals(region: str) -> tuple[pd.Series, pd.DataFrame]:
    rule, variant = COUNTRY[region]
    ud = unit_days(region, rule, variant)
    hist = ud[ud["season"].between(*NORMAL)].dropna(subset=["days"])
    return hist.groupby("unit_id")["days"].median(), ud


def rains() -> dict:
    rec = rains_at(0.7, "hero_rains.json")
    rains_at(2.4, "hero_rains_small.json")           # a lighter still for the plain page
    return rec


def rains_at(tol_px: float, name: str) -> dict:
    import geopandas as gpd
    from shapely.geometry import box

    units = gpd.read_parquet(DATA / "units.parquet")
    names = pd.read_parquet(DATA / "unit_summary.parquet").set_index("unit_id")
    ne = land()
    java_now = json.loads((DATA / "live" / "java_now.json").read_text())
    java_on = {u["unit_id"]: u for u in java_now["units"]}
    lg = json.loads((DATA / "chirps_prelim" / "log.json").read_text())
    end = dt.date.fromisoformat(max(lg["days"]["preliminary"][-1], java_now["prelim_through"]))
    regions = []
    for r in ORDER:
        g = units[units["region"] == r].copy()
        w0, s0, e0, n0 = g.total_bounds
        m = min(0.35, 0.08 * max(e0 - w0, n0 - s0))
        w0, s0, e0, n0 = w0 - m, s0 - m, e0 + m, n0 + m
        kx = math.cos(math.radians((s0 + n0) / 2))
        sc = IW / ((e0 - w0) * kx)
        ih = (n0 - s0) * sc
        proj = lambda x, y: ((x - w0) * kx * sc, (n0 - y) * sc)      # noqa: E731
        tol_deg = tol_px / sc
        normals, ud = unit_normals(r)
        season = 2026
        cur = ud[ud["season"] == season].set_index("unit_id")
        start = season_start(r, season)
        offset = (start - START).days                          # Java's season starts 1 August
        out_units = []
        for u in g.itertuples():
            geom = u.geometry.simplify(tol_deg, preserve_topology=True)
            d = path_d(geom, proj, tol_px) or path_d(u.geometry, proj, 0.0)
            if not d:
                raise SystemExit(f"{u.unit_id}: no outline to draw")
            if r == "java":
                j = java_on.get(u.unit_id, {})
                st = j.get("status", "not_yet")
                days = (dt.date.fromisoformat(j["onset"]) - start).days if j.get("onset") else None
            else:
                st = cur.loc[u.unit_id, "status"] if u.unit_id in cur.index else "not_yet"
                days = cur.loc[u.unit_id, "days"] if u.unit_id in cur.index else None
                days = None if days is None or not np.isfinite(days) else float(days)
                if st == "censored":
                    days = None
            nrm = normals.get(u.unit_id)
            a = (days - nrm) if (days is not None and nrm is not None and np.isfinite(nrm)) else None
            out_units.append({"id": u.unit_id, "n": names.loc[u.unit_id, "name"] if u.unit_id in names.index else "",
                              "d": d, "t": None if days is None else int(round(days)) + offset,
                              "a": None if a is None else int(round(a)), "c": cls(a),
                              "p": 1 if st == "onset_provisional" else 0, "s": st})
        clip = box(w0, s0, e0, n0)
        lnd = ne[ne.intersects(clip)].geometry.intersection(clip).simplify(tol_deg * 1.5)
        land_d = "".join(path_d(gm, proj, tol_px * 1.7) for gm in lnd if not gm.is_empty)
        regions.append({"key": r, "name": REGIONS[r]["name"], "country": REGIONS[r]["country"],
                        "unit_words": wording.UNIT_WORDS[r][1], "rule_basis": wording.RULE_BASIS[COUNTRY[r][0]],
                        "rule": COUNTRY[r][0], "w": IW, "h": round(ih, 1), "land": land_d, "units": out_units,
                        "season_start": str(start), "offset": offset,
                        "started": sum(1 for x in out_units if x["t"] is not None),
                        "n_units": len(out_units)})
    rec = {"start": str(START), "end": str(end), "days": (end - START).days, "normal": list(NORMAL), "bins": BINS,
           "classes": CLASSES, "regions": regions,
           "land_source": "Natural Earth 1:10m land (public domain)",
           "java": {"season": java_now["season"], "run": java_now["run"], "final_through": java_now["final_through"],
                    "prelim_through": java_now["prelim_through"]}}
    (WEB / "src" / "data" / name).write_text(json.dumps(rec, separators=(",", ":"), ensure_ascii=False))
    print(f"  rains ({name}): {sum(len(x['units']) for x in regions)} units, {(WEB / 'src' / 'data' / name).stat().st_size // 1024} KB")
    return rec


# ── Panel B ────────────────────────────────────────────────────────────────────────────
def grey(v: np.ndarray) -> np.ndarray:
    """0..1 -> sRGB grey that steps evenly in perceived lightness (CIE L* 10..94)."""
    L = 10 + 84 * np.clip(np.nan_to_num(v, nan=0.0), 0, 1)
    Y = np.where(L > 8, ((L + 16) / 116) ** 3, L / 903.3)
    s = np.where(Y <= 0.0031308, 12.92 * Y, 1.055 * Y ** (1 / 2.4) - 0.055)
    return np.round(255 * np.clip(s, 0, 1)).astype(np.uint8)


def ffmpeg() -> str:
    import imageio_ffmpeg

    return imageio_ffmpeg.get_ffmpeg_exe()


def radar_frames(pilot: str, since: str = "2023-01-01") -> dict:
    """The primary orbit's frames at 40 m (linear-power means of the 20 m paddy pixels), the detector's events,
    and each frame's own acquisition row (so its date and satellite are its own)."""
    r = detector.load(pilot)
    a = r["acq"]
    state, orbit = RADAR_DETECTOR["primary_orbit"][pilot]
    idx = np.flatnonzero(((a["orbit_state"] == state) & (a["orbit"] == orbit)).to_numpy())
    vh, dates = detector.orbit_stack(r, state, orbit)
    px, ev = detector.events_for(vh, dates)
    keep = np.flatnonzero(dates >= pd.Timestamp(since))
    rows, cols = r["rows"].astype(int) // 2, r["cols"].astype(int) // 2       # 20 m -> 40 m blocks
    n = int(max(rows.max(), cols.max())) + 1
    n += n % 2
    blk = rows * n + cols
    nb = n * n
    frames = []
    for i in keep:
        v = vh[i].astype("float64")
        ok = v != detector.NODATA
        lin = np.where(ok, 10.0 ** (v / 1000.0), 0.0)
        s_ = np.bincount(blk[ok], weights=lin[ok], minlength=nb)
        c = np.bincount(blk[ok], minlength=nb)
        with np.errstate(divide="ignore", invalid="ignore"):
            frames.append(np.where(c > 0, 10 * np.log10(s_ / np.maximum(c, 1)), np.nan))
    platforms = [a["platform"].iloc[idx[i]] for i in keep]
    fdates = [pd.Timestamp(a["date"].iloc[idx[i]]).normalize() for i in keep]
    assert all(fd == pd.Timestamp(dates[i]).normalize() for fd, i in zip(fdates, keep))
    return {"r": r, "state": state, "orbit": orbit, "keep": keep, "dates": dates, "px": px, "ev": ev, "n": n,
            "blk": blk, "paddy": np.bincount(blk, minlength=nb) > 0, "frames": frames, "platforms": platforms,
            "fdates": fdates}


def radar_video(pilot: str, F: dict, lo: float, hi: float, fps: int = 6) -> dict:
    n, blk, nb = F["n"], F["blk"], F["n"] * F["n"]
    ev_day = pd.to_datetime(F["ev"]).normalize()
    out_dir = WEB / "public" / "hero"
    out_dir.mkdir(parents=True, exist_ok=True)
    raw = bytearray()
    tint = np.array(TINT_RGB, dtype=np.float64)
    bg = np.array(NODATA_RGB, dtype=np.uint8)
    per_frame = []
    for db, day, plat in zip(F["frames"], F["fdates"], F["platforms"]):
        g = grey((db - lo) / (hi - lo))
        rgb = np.repeat(g[:, None], 3, axis=1).astype(np.float64)
        rgb[~np.isfinite(db)] = bg
        rgb[~F["paddy"]] = bg
        hit = np.zeros(nb, bool)
        sel = F["px"][ev_day == day]
        if len(sel):
            hit[np.unique(blk[sel])] = True
        rgb[hit] = (1 - TINT) * rgb[hit] + TINT * tint
        raw += rgb.reshape(n, n, 3).astype(np.uint8).tobytes()
        per_frame.append({"date": str(day.date()), "events_ha": round(float(len(sel)) * RADAR_DETECTOR["pixel_ha"], 2),
                          "platform": plat})
    ff = ffmpeg()
    # native 40 m size (the page scales it up with pixelated rendering)
    base = [ff, "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{n}x{n}", "-r", str(fps),
            "-i", "-"]
    subprocess.run(base + ["-c:v", "libvpx-vp9", "-b:v", "0", "-crf", str(VP9_CRF), "-row-mt", "1", "-deadline", "good",
                           "-pix_fmt", "yuv420p", str(out_dir / f"{pilot}.webm")], input=bytes(raw), check=True)
    subprocess.run(base + ["-c:v", "libx264", "-crf", str(X264_CRF), "-preset", "slow", "-pix_fmt", "yuv420p",
                           "-movflags", "+faststart", str(out_dir / f"{pilot}.mp4")], input=bytes(raw), check=True)
    best = int(np.argmax([f["events_ha"] for f in per_frame]))
    fb = n * n * 3
    subprocess.run([ff, "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{n}x{n}", "-i", "-",
                    "-frames:v", "1", str(out_dir / f"{pilot}_poster.png")],
                   input=bytes(raw[best * fb:(best + 1) * fb]), check=True)
    sizes = {k: (out_dir / f"{pilot}{k}").stat().st_size for k in (".webm", ".mp4", "_poster.png")}
    # the frames' own satellites after Sentinel-1A's end must match the monitor's count for the same orbit
    mon = json.loads((DATA / "monitor.json").read_text())
    want = mon["radar"][pilot]["since_s1a_end"]["platforms_primary"]
    got = pd.Series([f["platform"] for f in per_frame if f["date"] > S1A_END]).value_counts().to_dict()
    assert got == want, f"{pilot}: hero platforms after {S1A_END} {got} != monitor {want}"
    tint_seen = tuple(int(round((1 - TINT) * 119 + TINT * c)) for c in TINT_RGB)     # over mid-grey (L* 50)
    print(f"  radar {pilot}: {len(per_frame)} frames {n}x{n}, dB {lo}..{hi}, sizes {sizes}, platforms since end {got}")
    return {"name": PILOTS[pilot]["name"], "frames": per_frame, "fps": fps, "size_px": n, "res_m": 40, "db": [lo, hi],
            "orbit": [F["state"], F["orbit"]], "poster_frame": best,
            "files": {"webm": f"hero/{pilot}.webm", "mp4": f"hero/{pilot}.mp4", "poster": f"hero/{pilot}_poster.png"},
            "bytes": sizes, "colours": {"nodata": "#%02X%02X%02X" % NODATA_RGB, "tint": "#%02X%02X%02X" % TINT_RGB,
                                        "tint_seen": "#%02X%02X%02X" % tint_seen},
            "platforms_after_s1a_end": got}


def radar() -> dict:
    F = {p: radar_frames(p) for p in ("an_giang", "karawang")}
    vals = np.concatenate([db[np.isfinite(db)][::7] for f in F.values() for db in f["frames"]])
    lo, hi = np.percentile(vals, [2, 98])
    lo, hi = math.floor(lo), math.ceil(hi)                 # one dB scale for both pilots
    rec = {"pilots": {p: radar_video(p, F[p], lo, hi) for p in F}, "db": [lo, hi],
           "source": "Contains modified Copernicus Sentinel data, processed by Catalyst, via Microsoft Planetary Computer "
                     "(CC BY 4.0)",
           "detector": "the registered detector: tinted where it dates a possible planting on that image"}
    (WEB / "src" / "data" / "hero_radar.json").write_text(json.dumps(rec, indent=1))
    return rec


# ── tile ───────────────────────────────────────────────────────────────────────────────
def centroid(d: str) -> tuple[float, float]:
    import re

    xy = np.array([[float(a), float(b)] for a, b in re.findall(r"([-\d.]+) ([-\d.]+)", d)])
    return float(xy[:, 0].mean()), float(xy[:, 1].mean())


def tile_path(d: str, k: float, ox: float, oy: float) -> str:
    """A unit's outline moved into tile coordinates, rounded to half a pixel, repeats dropped."""
    import re

    out = []
    for ring in re.findall(r"M([^Z]+)Z", d):
        pts, last = [], None
        for a, b in re.findall(r"([-\d.]+) ([-\d.]+)", ring):
            q = (round((ox + float(a) * k) * 2) / 2, round((oy + float(b) * k) * 2) / 2)
            if q != last:
                pts.append(q)
                last = q
        if len(pts) >= 3:
            out.append("M" + "L".join(f"{x:g} {y:g}" for x, y in pts) + "Z")
    return "".join(out)


def tile(rec: dict) -> None:
    """Each district's outline, grouped by colour and by the step of the loop in which it fills. Motion is CSS
    @keyframes with steps(1) per group, so the site's reduced-motion rule stops it; the base fill is the
    season's final state, which is then the still. The loop starts at the first district's start of the
    rains, not on 1 March, and holds the final state before it repeats."""
    W, H = 400, 240
    slots = {"thai_central": (6, 6, 90, 116), "tonle_sap": (104, 6, 90, 116), "mekong": (204, 6, 90, 116),
             "central_luzon": (304, 6, 90, 116), "java": (6, 128, 388, 106)}
    dur, steps, off = 8.0, 60, "#29313B"
    ts = [u["t"] for reg in rec["regions"] for u in reg["units"] if u["t"] is not None and u["c"] is not None]
    t0, t1 = min(ts), max(ts)
    groups: dict = {}
    waits, frames = [], []
    for reg in rec["regions"]:
        x0, y0, sw, sh = slots[reg["key"]]
        k = min(sw / reg["w"], sh / reg["h"])
        ox, oy = x0 + (sw - reg["w"] * k) / 2, y0 + (sh - reg["h"] * k) / 2
        frames.append(f'<rect x="{x0 - 3}" y="{y0 - 3}" width="{sw + 6}" height="{sh + 6}" rx="6" fill="#121820"/>')
        for u in reg["units"]:
            d = tile_path(u["d"], k, ox, oy)
            if not d:
                cx, cy = centroid(u["d"])
                d = f"M{ox + cx * k - 0.8:.1f} {oy + cy * k:.1f}h1.6v1.2h-1.6Z"
            if u["t"] is None or u["c"] is None:
                waits.append(d)
                continue
            frac = (u["t"] - t0) / max(1, t1 - t0)
            step = min(steps - 1, max(1, round((0.04 + 0.78 * frac) * steps)))
            groups.setdefault((u["c"], step), []).append(d)
    css, body = [], []
    for gi, ((c, step), ds) in enumerate(sorted(groups.items(), key=lambda kv: kv[0][1])):
        col = TILE_COL[c]
        pct = step / steps * 100
        css.append(f"@keyframes a{gi}{{0%{{fill:{off}}}{pct:.1f}%,100%{{fill:{col}}}}}"
                   f".g{gi}{{animation:a{gi} {dur}s steps(1,end) infinite}}")
        body.append(f'<path class="u g{gi}" fill="{col}" d="{"".join(ds)}"/>')
    svg = f'''<svg viewBox="0 0 {W} {H}" preserveAspectRatio="xMidYMid slice" xmlns="http://www.w3.org/2000/svg" role="img" aria-labelledby="t">
<title id="t">Rice Season Watch: when this season's rains started in each district of five rice regions</title>
<style type="text/css">/* <![CDATA[ */
/* Rice Season Watch: the rains arriving. Every district of the five rice regions fills on the day this
   season's rains started (a rainfall-only version of each agency's criteria; BMKG's in Cambodia), coloured
   by days early (blue) or late (amber) against its own usual date; Java's season is under way and its
   regencies and cities wait, outlined. Built by cases/rice-asean/pipeline/hero.py. */
.u {{ stroke: #0D1115; stroke-width: 0.3; stroke-linejoin: round; }}
.wt {{ fill: #1A212A; stroke: #8A95A3; stroke-width: 0.45; }}
{"".join(css)}
@media (prefers-reduced-motion: reduce) {{
  * {{ animation: none !important; }}
}}
/* ]]> */</style>
<rect width="{W}" height="{H}" fill="#0D1115"/>
{"".join(frames)}
{"".join(body)}
<path class="wt" d="{"".join(waits)}"/>
</svg>
'''
    out = REPO / "openstudy" / "public" / "tiles" / "riceasean.svg"
    out.write_text(svg)
    print(f"  tile: {len(svg) // 1024} KB, {len(groups)} animated groups (CSS keyframes) -> {out}")


def main() -> None:
    todo = sys.argv[1:] or ["rains", "radar", "tile"]
    rec = rains() if ("rains" in todo or "tile" in todo) else None
    if "radar" in todo:
        radar()
    if "tile" in todo:
        tile(rec)


if __name__ == "__main__":
    main()
