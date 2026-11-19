"""Data for the pictures, read from the fire-haze case's published records (cases/fire-haze/web), never typed: the season replayed
square by square and day by day (NASA FIRMS, as the case cleans it), where the peat lies, the forecasts' ranks, the islands at the
same dryness, the works by province, the squares that burned most in 2015 and 2019 (data/repeat_cells.json: rebuilt from the
case's own fire record, and it must give the published share). The one photograph is NASA's (public domain): smoke over Borneo
on 1 September 2026."""
import json
import math
import re
import shutil
import warnings
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

BOX = (95.0, -11.5, 141.5, 6.5)                 # the relief's box: Indonesia's outlines share it
VB = (0, 0, 1000.0, 387.1)
PEAT_BOX = (94.5, -9.5, 119.5, 7.0)             # the peat picture's own box, laid on the relief (the study area and a margin)
PEAT_PX = 24                                     # pixels per degree: a study square (a quarter of a degree) is six across

# El Niño on the globe: NOAA OISST v2.1 (Final, NCEI; public domain), the daily sea-surface temperature anomalies of the 7 days centred
# on the weekly Niño 3.4 peak (figures.json nino_wk_d), fetched from NOAA CoastWatch ERDDAP (assets-src/oisst-*/SOURCE.txt). Their
# mean becomes an equirectangular picture laid on the globe (west edge -180°, north at the top): a diverging ramp, one hue an arm,
# lighter the further from normal (the dataviz skill's rule for a dark ground: here the ocean); near normal it fades out, so the real
# ocean shows; land and sea ice clear. The key in scenes.js draws the same stops.
SST_DIR = "assets-src/oisst-2026-10-04-to-10"
SST_NC = "oisst-v21-anom-ice-20261004-20261010.nc"
SST_LIM = 4.0                                    # °C: the ramp's ends; stronger anomalies take the end colour
SST_STOPS = [(-4, "#9cd2fb"), (-3, "#60abeb"), (-2, "#3a84ca"), (-1, "#2b639c"), (0, "#2c3742"),
             (1, "#a83825"), (2, "#dc532d"), (3, "#f8824c"), (4, "#ffbc84")]
# (OKLCH: cold hue 242-252, L 0.84/0.72/0.60/0.49; warm hue 32-58, L 0.50/0.62/0.73/0.85. Each arm passes the dataviz skill's
#  validate_palette.js --ordinal --mode dark on the darkest ocean the globe shows, #163158: monotone, steps >= 0.06 apart, one hue,
#  the step nearest normal 2.09:1 and 2.02:1 against it)
SST_ALPHA = (0.10, 0.82, 0.5, 3.0)              # alpha = a0 + a1 * smoothstep(e0, e1, |anomaly|): near normal the ocean itself shows
SST_W = 2880                                     # the picture's width (two pixels a quarter degree)
SST_ISLAND = 40                                  # land patches smaller than this many squares are drawn as the sea around them


def _lin(c):
    c = np.asarray(c, np.float64)
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


def _enc(c):
    c = np.clip(c, 0, 1)
    return np.where(c <= 0.0031308, 12.92 * c, 1.055 * np.power(c, 1 / 2.4) - 0.055)


def _oklab(rgb):                                 # sRGB 0..1 (..., 3) -> OKLab
    r, g, b = np.moveaxis(_lin(rgb), -1, 0)
    l = np.cbrt(0.4122214708 * r + 0.5363325363 * g + 0.0514459929 * b)
    m = np.cbrt(0.2119034982 * r + 0.6806995451 * g + 0.1073969566 * b)
    s = np.cbrt(0.0883024619 * r + 0.2817188376 * g + 0.6299787005 * b)
    return np.stack([0.2104542553 * l + 0.7936177850 * m - 0.0040720468 * s, 1.9779984951 * l - 2.4285922050 * m + 0.4505937099 * s,
                     0.0259040371 * l + 0.7827717662 * m - 0.8086757660 * s], -1)


def _from_oklab(lab):
    L, a, b = np.moveaxis(lab, -1, 0)
    l, m, s = (L + 0.3963377774 * a + 0.2158037573 * b) ** 3, (L - 0.1055613458 * a - 0.0638541728 * b) ** 3, (L - 0.0894841775 * a - 1.2914855480 * b) ** 3
    return _enc(np.stack([4.0767416621 * l - 3.3077115913 * m + 0.2309699292 * s, -1.2684380046 * l + 2.6097574011 * m - 0.3413193965 * s,
                          -0.0041960863 * l - 0.7034186147 * m + 1.7076147010 * s], -1))


def sst_ramp(v):
    """The colour (sRGB 0..1) and alpha of each anomaly in v (°C), interpolated in OKLab between the stops."""
    xs = np.array([s[0] for s in SST_STOPS], float)
    labs = _oklab(np.array([[int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)] for _, h in SST_STOPS]))
    v = np.clip(np.asarray(v, float), -SST_LIM, SST_LIM)
    lab = np.stack([np.interp(v, xs, labs[:, k]) for k in range(3)], -1)
    a0, a1, e0, e1 = SST_ALPHA
    t = np.clip((np.abs(v) - e0) / (e1 - e0), 0, 1)
    return _from_oklab(lab), a0 + a1 * t * t * (3 - 2 * t)


def sst_texture(here, assets, F):
    from scipy.io import netcdf_file
    from scipy.ndimage import distance_transform_edt
    src = here / SST_DIR / SST_NC
    params = json.dumps({"stops": SST_STOPS, "alpha": SST_ALPHA, "lim": SST_LIM, "w": SST_W, "island": SST_ISLAND, "v": 4})
    cache, meta_f = here / SST_DIR / "sst-anom.png", here / SST_DIR / "sst-anom.json"
    with netcdf_file(src, "r", mmap=False) as f:
        days = [str(np.datetime64(int(t), "s"))[:10] for t in f.variables["time"][:]]
        lat, lon = f.variables["latitude"][:].astype(float), f.variables["longitude"][:].astype(float)
        if not (meta_f.exists() and cache.exists() and json.loads(meta_f.read_text()).get("params") == params):
            an = f.variables["anom"][:, 0].astype(np.float32); ic = f.variables["ice"][:, 0].astype(np.float32)
            an[an < -9] = np.nan; ic[ic < -9] = np.nan
        else:
            an = None
    assert days[3] == F["nino_wk_d"] and len(days) == 7, "the sea-surface file is not the 7 days centred on the weekly peak"
    assert lat[0] < lat[-1] and abs(lon[0] + 179.875) < 1e-3, "the sea-surface grid is not the one this expects"
    if an is not None:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore", RuntimeWarning)              # (land: all seven days empty)
            mean = np.nanmean(an, 0)                                     # the week's mean
            ice = np.nan_to_num(np.nanmean(ic, 0))
        la, lo = (lat >= -5) & (lat <= 5), (lon >= -170) & (lon <= -120)
        box, w = mean[np.ix_(la, lo)], np.cos(np.radians(lat[la]))[:, None]
        ok = ~np.isnan(box)
        box_mean = float((box * w)[ok].sum() / (w * np.ones_like(box))[ok].sum())
        sea = ~np.isnan(mean)
        from scipy.ndimage import label
        lab, n = label(~sea)                                             # small islands (a few quarter-degree squares) take the sea's
        size = np.bincount(lab.ravel())                                  # colour around them: else every Pacific atoll is a pinhole
        sea = sea | ((size[lab] < SST_ISLAND) & (lab > 0))
        clear = np.clip((ice - 0.05) / 0.10, 0, 1)                       # sea ice from 15%: clear, as land is
        has = ~np.isnan(mean)
        v = np.where(has, mean, 0.0)
        idx = distance_transform_edt(~has, return_distances=False, return_indices=True)      # land takes its nearest sea's value,
        v = v[tuple(idx)]                                                                      # so the coast filters cleanly
        rgb, a = sst_ramp(v)
        a = a * sea * (1 - clear)
        rgb, a = rgb[::-1], a[::-1]                                      # north at the top
        H = SST_W // 2
        up = lambda ch: np.asarray(Image.fromarray(ch.astype(np.float32), "F").resize((SST_W, H), Image.BICUBIC))
        out = np.dstack([up(rgb[..., k]) for k in range(3)] + [up(a)])
        img = Image.fromarray((np.clip(out, 0, 1) * 255 + 0.5).astype(np.uint8), "RGBA")
        img.save(cache, optimize=True)
        meta_f.write_text(json.dumps({"params": params, "box_mean": round(box_mean, 3), "days": days}, indent=1))
    meta = json.loads(meta_f.read_text())
    assert abs(meta["box_mean"] - F["nino_wk_v"]) < 0.3, f"the map's Niño 3.4 mean ({meta['box_mean']}) is far from the weekly index ({F['nino_wk_v']})"
    shutil.copyfile(cache, assets / "sst-anom.png")
    return {"stops": [[s[0], s[1]] for s in SST_STOPS], "alpha": list(SST_ALPHA), "lim": SST_LIM, "from": days[0], "to": days[-1],
            "box_mean": meta["box_mean"], "base": "1971–2000"}



def fires_texture(cells, days, assets, w=4096, name="fires-2026.png", dots=False):
    """The 2026 season's fire detections laid on the globe: every square with any, a glowing ember-orange speck, brighter with more
    (on a log scale), the rest clear; equirectangular like the sea-surface picture."""
    from scipy.ndimage import gaussian_filter
    h = w // 2
    tot = {}
    for _, c, k in days:
        tot[c] = tot.get(c, 0) + k
    v = np.zeros((h, w), np.float32)
    mx = np.log1p(max(tot.values()))
    rng = np.random.default_rng(20261106)
    for c, k in sorted(tot.items()):
        lat, lon = cells[c]
        if dots:                                                     # (seen close: points scattered in the square, more for more)
            for _ in range(min(14, 1 + int(2 * math.log2(k + 1)))):
                x = int((lon + rng.uniform(-0.125, 0.125) + 180) / 360 * w); y = int((90 - lat + rng.uniform(-0.125, 0.125)) / 180 * h)
                v[y, x] = max(v[y, x], 0.55 + 0.45 * np.log1p(k) / mx)
            continue
        x0, x1 = int((lon - 0.125 + 180) / 360 * w), int(math.ceil((lon + 0.125 + 180) / 360 * w))
        y0, y1 = int((90 - lat - 0.125) / 180 * h), int(math.ceil((90 - lat + 0.125) / 180 * h))
        v[y0:y1, x0:x1] = np.maximum(v[y0:y1, x0:x1], (np.log1p(k) / mx) ** 1.6)
    glow = np.clip(v + gaussian_filter(v, 1.3) * 0.7, 0, 1)
    stops = np.array([[0.0, 0.62, 0.16, 0.06], [0.45, 0.94, 0.33, 0.10], [0.8, 1.0, 0.56, 0.22], [1.0, 1.0, 0.84, 0.52]])   # deep ember to hot
    rgb = np.stack([np.interp(glow, stops[:, 0], stops[:, i]) for i in (1, 2, 3)], -1)
    img = np.dstack([rgb, np.clip(0.1 + 1.1 * glow, 0, 1) * (glow > 0.01)])
    Image.fromarray((img * 255 + 0.5).astype(np.uint8), "RGBA").save(assets / name, optimize=True)


def risk_texture(day_file, cells, assets, box, px=24, name="risk-day.png"):
    """One day of the next-day fire-risk map, drawn as the site draws it (RiskMap.astro: each square's chance of a fire, 0-255,
    on the ramp --ramp-0..4, alpha 0.42 to 1, squares under 1.2% left clear), as a picture laid on the relief: its own box, north at
    the top, premultiplied as the stage blends it."""
    RAMP = [(0x16, 0x23, 0x2B), (0x4E, 0x5A, 0x55), (0xA8, 0x8A, 0x4E), (0xD9, 0x62, 0x8A), (0xF6, 0xC9, 0xDE)]
    vals = json.loads(Path(day_file).read_text())["leads"]["1"]
    w0, s0, e0, n0 = box
    W, H = round((e0 - w0) * px), round((n0 - s0) * px)
    pic = np.zeros((H, W, 4), np.float32)
    for (lat, lon), v in zip(cells, vals):
        v = v / 255.0
        if v < 0.012:
            continue
        t = min(1.0, v * 3.2)
        x = t * (len(RAMP) - 1); i = min(len(RAMP) - 2, int(x)); u = x - i
        rgb = [RAMP[i][k] + (RAMP[i + 1][k] - RAMP[i][k]) * u for k in range(3)]
        a = 0.42 + 0.58 * t
        x0 = round((lon - 0.125 - w0) * px); y0 = round((n0 - lat - 0.125) * px)
        pic[y0:y0 + 6, x0:x0 + 6] = rgb + [a]
    rgb = pic[..., :3] * pic[..., 3:4]
    Image.fromarray(np.dstack([rgb, pic[..., 3] * 255]).astype(np.uint8), "RGBA").save(assets / name, optimize=True)


def province_daily(SC, prov_of, prov, year):
    """A province's fire detections day by day over the season window, from the published cells-by-day record."""
    cells = SC["cells"]
    n = 1 + max(r[0] for r in SC["days"][year])
    d = [0] * n
    for day, c, k in SC["days"][year]:
        if prov_of.get((round(cells[c][0], 3), round(cells[c][1], 3))) == prov:
            d[day] += k
    return d


def board_textures(assets, kmband, W=1760, H=1280):
    """who.3-4's peatland board, the 2D illustration's own curves at twice its size: canals and roads on peat (a), and the same
    with their one-kilometre bands (b), to the same scale as the 2D picture it replaces (its band: kmband px wide on 880)."""
    from PIL import ImageDraw
    k = W / 880.0
    curves = [[[960, 240], [1160, 220], [1360, 280], [1800, 230]], [[1000, 150], [1040, 340], [1020, 580], [1080, 790]], [[960, 530], [1200, 550], [1500, 480], [1800, 570]],
              [[1500, 150], [1460, 340], [1540, 580], [1480, 790]], [[1180, 150], [1250, 300], [1240, 430], [1300, 530]]]
    bez = lambda q, t: [(1 - t) ** 3 * q[0][i] + 3 * (1 - t) ** 2 * t * q[1][i] + 3 * (1 - t) * t * t * q[2][i] + t ** 3 * q[3][i] for i in (0, 1)]
    pts = [[((x - 940) * k, (y - 150) * k) for x, y in (bez(q, j / 80) for j in range(81))] for q in curves]
    rng = np.random.default_rng(20261106)
    from scipy.ndimage import gaussian_filter
    n = gaussian_filter(rng.random((H // 4, W // 4)), 3) ; n = (n - n.min()) / (n.max() - n.min())
    n = np.asarray(Image.fromarray((n * 255).astype(np.uint8)).resize((W, H), Image.BICUBIC)) / 255.0
    base = np.stack([0.20 + 0.10 * n, 0.17 + 0.07 * n, 0.09 + 0.04 * n], -1)          # peat swamp, mottled
    a = Image.fromarray((base * 255).astype(np.uint8), "RGB")
    a.save(assets / "board-0.jpg", quality=90)                       # the peat alone, before its canals and roads are drawn
    def lines(im):
        d = ImageDraw.Draw(im)
        for i, ps in enumerate(pts):
            d.line(ps, fill=(185, 198, 211) if i % 2 else (44, 140, 184), width=int(round((5 if i % 2 else 7) * k)), joint="curve")
            for x, y in (ps[0], ps[-1]):
                r = (5 if i % 2 else 7) * k / 2; d.ellipse([x - r, y - r, x + r, y + r], fill=(185, 198, 211) if i % 2 else (44, 140, 184))
        return im
    lines(a).save(assets / "board-a.jpg", quality=90)
    band = Image.new("L", (W, H), 0); db = ImageDraw.Draw(band)
    r = kmband * k / 2                                               # a buffer: discs stamped all along each curve
    for q in curves:
        for j in range(401):
            x, y = bez(q, j / 400); x, y = (x - 940) * k, (y - 150) * k
            db.ellipse([x - r, y - r, x + r, y + r], fill=255)
    m = np.asarray(band, np.float32)[..., None] / 255.0 * 0.26
    b = np.asarray(Image.fromarray((base * 255).astype(np.uint8), "RGB"), np.float32) / 255.0
    b = b * (1 - m) + np.array([127, 233, 255]) / 255.0 * m
    lines(Image.fromarray((np.clip(b, 0, 1) * 255).astype(np.uint8), "RGB")).save(assets / "board-b.jpg", quality=90)
    near = float((np.asarray(band) > 127).mean())
    return {"near": round(near, 3)}

def build(video_dir, assets, F, cfg):
    here = Path(video_dir).resolve()
    root = here.parents[2]
    case = root / "cases" / "fire-haze" / "web"
    rd = lambda p: json.loads(Path(p).read_text())
    S, PR, R = rd(case / "src/data/season.json"), rd(case / "src/data/prims.json"), rd(case / "src/data/results.json")
    SC, G = rd(case / "public/data/season_cells.json"), rd(case / "public/data/grid.json")
    REC = rd(case / "public/data/receptors.json")["receptors"]
    shapes = rd(root / "cases/energy-transition/web/src/data/province_shapes.json")
    assert tuple(shapes["box"]) == BOX and tuple(shapes["viewBox"]) == VB, "the relief's outlines changed box"

    # Indonesia at night (NASA Black Marble, 2025), for the night scenes; NASA's photograph of the smoke over Borneo
    shutil.copyfile(root / "video/cases/nightlights/assets-src/bm-indonesia-2025.png", assets / "bm-indonesia-2025.png")
    im = Image.open(here / "assets-src" / "nasa-borneo-smoke-20260901.jpg").convert("RGB")
    im = im.resize((2160, round(2160 * im.height / im.width)), Image.LANCZOS)
    im.save(assets / "nasa-smoke.jpg", quality=88, optimize=True, progressive=True)

    # the season, square by square and day by day: every square with fire detections that day is a spark, in day order; the counter
    # adds each day's detections. The record's totals must be the figures'
    cells = SC["cells"]                                              # [lat, lon], a quarter of a degree, the square's centre
    sea = {}
    for y in ("2015", "2026"):
        rows = sorted(SC["days"][y], key=lambda r: (r[0], r[1]))
        ndays = 1 + max(r[0] for r in rows)
        jit = np.random.default_rng(20261105 + int(y))
        pts = [[round(cells[c][1] + float(jit.uniform(-0.11, 0.11)), 3), round(cells[c][0] + float(jit.uniform(-0.11, 0.11)), 3)] for _, c, _ in rows]   # each spark somewhere inside its square, not on a lattice
        start = [0] * (ndays + 1)
        daily = [0] * ndays
        for d, _, k in rows:
            start[d + 1] += 1
            daily[d] += k
        for d in range(ndays):
            start[d + 1] += start[d]
        assert sum(daily) == F[f"y{y}"], f"season_cells {y} no longer sums to the season total"
        sea[y] = {"pts": pts, "start": start, "daily": daily}
    assert len(sea["2026"]["daily"]) == len(sea["2015"]["daily"]) == 77

    # where the peat lies: the study's squares with peat (Indonesian land only, PEATGRIDS depth), soft olive-brown squares on their
    # own picture, laid on the relief
    w0, s0, e0, n0 = PEAT_BOX
    W, H = round((e0 - w0) * PEAT_PX), round((n0 - s0) * PEAT_PX)
    pic = np.zeros((H, W, 4), np.float32)
    n_peat, peat_sq = 0, []
    for (lat, lon), cc, pm in zip(G["cells"], G["country"], G["peat_m"]):
        if cc != "IDN" or not pm or pm <= 0:
            continue
        n_peat += 1
        peat_sq.append([round(lat, 3), round(lon, 3)])                 # (close.6: "the land that holds peat", the same squares)
        x0 = round((lon - 0.125 - w0) * PEAT_PX); y0 = round((n0 - lat - 0.125) * PEAT_PX)
        a = 0.45 + 0.5 * min(1.0, pm / 300.0)                        # deeper peat, a stronger colour
        pic[y0:y0 + 6, x0:x0 + 6] = [150, 112, 52, a]
    assert n_peat == F["peat_cells"], f"the grid's peat squares ({n_peat}) are no longer the study's ({F['peat_cells']})"
    rgb = (pic[..., :3]).astype(np.uint8); alpha = (pic[..., 3] * 255).astype(np.uint8)
    peat = Image.fromarray(np.dstack([rgb, alpha]), "RGBA").filter(ImageFilter.GaussianBlur(0.8))
    a = np.asarray(peat).astype(np.float32); a[..., :3] *= a[..., 3:4] / 255.0          # premultiplied, as the stage blends it
    Image.fromarray(a.astype(np.uint8), "RGBA").save(assets / "peat.png", optimize=True)

    # the squares of the land, the 143 that burned most in 2015 and 2019, and a hundred of 2026's fire detections drawn from the
    # record in proportion, as many inside those squares as the record has
    RC = rd(here / "data/repeat_cells.json")
    assert len(RC["land"]) == F["land_cells"] and len(RC["top"]) == F["repeat_cells"], "the squares are no longer the study's"
    _landset = {(round(c[0], 3), round(c[1], 3)) for c in RC["land"]}
    assert all(tuple(c) in _landset for c in peat_sq), "a square with peat is no longer among the study's squares of land"
    tops = {tuple(c) for c in RC["top"]}
    tot26, in26 = {}, 0
    for _, c, k in SC["days"]["2026"]:
        tot26[c] = tot26.get(c, 0) + k
    for c, k in tot26.items():
        if (round(cells[c][0], 3), round(cells[c][1], 3)) in tops:
            in26 += k
    share = in26 / sum(tot26.values())
    assert round(share, 4) == F["repeat_share"], f"the 143 squares give {share:.4f}, the study says {F['repeat_share']}"
    rng = np.random.default_rng(20261105)
    ids = sorted(tot26)
    inside = [c for c in ids if (round(cells[c][0], 3), round(cells[c][1], 3)) in tops]
    outside = [c for c in ids if c not in set(inside)]
    n_in = round(share * 100)
    pick = lambda pool, n: [c for c in rng.choice(pool, size=n, replace=True, p=np.array([tot26[c] for c in pool], float) / sum(tot26[c] for c in pool))]
    hundred = [[round(cells[c][0], 3), round(cells[c][1], 3), 1] for c in pick(inside, n_in)] + [[round(cells[c][0], 3), round(cells[c][1], 3), 0] for c in pick(outside, 100 - n_in)]
    order = rng.permutation(100)
    hundred = [hundred[i] for i in order]

    # the provinces: Indonesia's outlines for the relief
    provs = [{"code": p["code"], "name": p["name"], "d": p["d"]} for p in shapes["provinces"]]
    code = {p["name"]: p["code"] for p in shapes["provinces"]}
    code.update({"Bangka-Belitung Islands": "19", "Special Region of Yogyakarta": "34"})
    byp = S["season_by_province"]
    centres = {}
    for p in shapes["provinces"]:
        lx, ly = p["label"]
        centres[p["code"]] = [round(BOX[0] + lx / VB[2] * (BOX[2] - BOX[0]), 3), round(BOX[3] - ly / VB[3] * (BOX[3] - BOX[1]), 3)]

    # seen coming? each season's place by the 1 July forecasts and by how much land had fire each day; the warning rule: each season's
    # 1 July forecast of September dryness on the peat belt, against the level the frozen spec set in advance (read from its own row)
    an1 = R["checks"]["AN-1"]["per_season"]
    ranks = [[s["season"], s["rank_predictor"], s["rank_outcome"]] for s in an1]
    bad = {s["season"]: bool(s["bad"]) for s in R["checks"]["AN-2"]["per_season"]}
    spec = (root / "cases/fire-haze/spec/revamp-2026-10.md").read_text()
    lvl = re.search(r"^\| AN-2 \|[^|]*September DC is ≥ (\d+)", spec, re.M)
    warn = {"level": int(lvl.group(1)),
            "fc": {s["season"]: round(s["cems_fc_sep_dc_peat_belt_from_1jul"], 1) for s in R["checks"]["AN-2"]["per_season"]}}
    assert max(warn["fc"].values()) < warn["level"], "a season reached the warning level: the narration says none did"

    # the islands at the same dryness, the works by province (totals only)
    U = R["checks"]["PR-2"]["by_unit"]
    unit = lambda k: [round(U[k]["ratio_2026_over_2015"], 4), round(U[k]["ci"][0], 4), round(U[k]["ci"][1], 4)]
    islands = {"all": unit("all peat"), "sumatra": unit("island: Sumatra (with Riau Islands and Bangka-Belitung)"),
               "kalimantan": unit("island: Kalimantan"), "wkal": unit("province: West Kalimantan")}
    works = {code[p]: {"name": p, "wells": v.get("deep_well", 0), "blocks": v.get("canal_block", 0), "infill": v.get("canal_infill", 0)}
             for p, v in PR["works"]["by_province"].items()}

    # the three busiest years of building, said per day: the record's own yearly counts
    by_year = {y: sum(v.values()) for y, v in PR["works"]["by_year"].items()}
    top3 = sorted(sorted(by_year, key=lambda y: -by_year[y])[:3])
    assert [int(y) for y in top3] == list(range(int(top3[0]), int(top3[0]) + 3)), "the three busiest years are no longer in a row"
    n3 = sum(by_year[y] for y in top3)
    assert n3 > F["works"] / 2, "the three busiest years no longer hold most of the works"
    built3 = {"from": top3[0], "to": top3[2], "per_day": round(n3 / (3 * 365))}
    TN2 = R["measurements"]["TN-2"]["by_class"]
    tn = lambda c: sorted(TN2[m]["study_area"]["2012_2026_pooled"]["detections"]["by"][c]["ratio"] for m in TN2)
    land_peat = {"prod_mineral": tn("production_forest|mineral"), "prod_peat": tn("production_forest|peat"), "cons_peat": tn("conservation_protection_forest|peat")}
    assert land_peat["prod_mineral"][1] < 1 and land_peat["prod_peat"][0] > 3 and land_peat["cons_peat"][0] > 2.5, "the note on production forest's peat no longer matches the record"
    ck = byp["Central Kalimantan"]
    sst = sst_texture(here, assets, F)
    fires_texture(cells, SC["days"]["2026"], assets)
    # one day's fire detections, for the satellite's pass: the season's busiest day in the record
    d26 = sea["2026"]["daily"]; dmax = int(np.argmax(d26)); m0, dd0 = (int(x) for x in S["season_window"]["from"].split("-"))
    import datetime as _dt
    fday = (_dt.date(2026, m0, dd0) + _dt.timedelta(days=dmax)).isoformat()
    fires_texture(cells, [r for r in SC["days"]["2026"] if r[0] == dmax], assets, name="fires-day.png", dots=True)
    board = board_textures(assets, 154)
    cities = [[k.replace("_", " ").title(), round(v["lon"], 3), round(v["lat"], 3)] for k, v in REC.items()]

    # ── pictures restaged on 6 November 2026 (review FI-6) ──
    import datetime as _dt2
    prov_of = {(round(la, 3), round(lo, 3)): p for (la, lo), p in zip(G["cells"], G["province"])}
    m0, dd0 = (int(x) for x in S["season_window"]["from"].split("-")); m1, dd1 = (int(x) for x in S["season_window"]["to"].split("-"))
    # within a season (data/checks/AN-3.json): one province-season as the example of dating a take-off. Chosen by rule: of the seasons
    # the record holds day by day (2015 and 2026), the province-season whose two dating errors are closest to the averages over all of
    # them, with its take-off and both guesses inside the season window drawn
    A3 = rd(root / "cases/fire-haze/data/checks/AN-3.json")
    best = max(A3["signals"], key=lambda k: A3["signals"][k]["mae_improvement_days"])
    sig = A3["signals"][best]
    assert abs(sig["mae_improvement_days"] - F["an3_gain"]) < 1e-9 and sig["dated_onsets"] == F["an3_n"], "figures.json and AN-3 disagree"
    cands = []
    for r in A3["province_seasons"][best + " (dating)"]:
        y = r["season"]
        if str(y) not in SC["days"]:
            continue
        lo, hi = _dt2.date(y, m0, dd0), _dt2.date(y, m1, dd1)
        dates = [_dt2.date.fromisoformat(r[k]) for k in ("onset", "calendar_guess", "signal_guess")]
        if not all(lo <= x <= hi for x in dates):
            continue
        cands.append((abs(r["abs_err_calendar"] - sig["mae_calendar_days"]) + abs(r["abs_err_signal"] - sig["mae_signal_days"]), r["province"], y, r))
    _score, prov, yr, r = min(cands, key=lambda c: (c[0], c[1], c[2]))
    daily = province_daily(SC, prov_of, prov, str(yr))
    assert sum(daily) == S["season_by_province"][prov][str(yr)], f"{prov} {yr}: the cells-by-day record no longer sums to the season record"
    lo = _dt2.date(yr, m0, dd0)
    on_i = (_dt2.date.fromisoformat(r["onset"]) - lo).days
    if on_i >= 6:                                                   # the take-off as the record defines it: the first day the 7-day count passes
        c7 = [sum(daily[max(0, i - 6):i + 1]) for i in range(len(daily))]       # the province's own 95th percentile (season_an3.py)
        first = next((i for i in range(6, len(daily)) if c7[i] > A3["p95_by_province"][prov]), None)
        assert first == on_i, f"{prov} {yr}: the take-off drawn ({first}) is not the record's ({on_i})"
    an3 = {"province": prov, "season": yr, "daily": daily, "from": lo.isoformat(), "to": _dt2.date(yr, m1, dd1).isoformat(),
           "onset": r["onset"], "calendar": r["calendar_guess"], "signal": r["signal_guess"],
           "err_cal": r["abs_err_calendar"], "err_sig": r["abs_err_signal"]}
    # the yardstick of the season ranking (data/checks/AN-1.json: squares with at least one detection, counted every day): a patch of
    # the study's squares, lit day by day. The 8 x 8 block of squares with the most square-days of fire in the 2026 season, over the
    # eight days before 2026's worst week
    by = {}
    for d, c, k in SC["days"]["2026"]:
        by.setdefault(c, set()).add(d)
    cidx = {(round(c[0], 3), round(c[1], 3)): i for i, c in enumerate(cells)}
    best_blk = None
    for la4 in range(-36, 24):
        for lo4 in range(380, 476):
            tot = 0
            for i in range(8):
                for j in range(8):
                    ci = cidx.get((round(la4 / 4 + 0.25 * i, 3), round(lo4 / 4 + 0.25 * j, 3)))
                    if ci is not None:
                        tot += len(by.get(ci, ()))
            if best_blk is None or tot > best_blk[0]:
                best_blk = (tot, la4 / 4, lo4 / 4)
    _tot, bla, blo = best_blk
    wk0 = (_dt2.date.fromisoformat(S["peak_week"]["2026"]["from"]) - _dt2.date(2026, m0, dd0)).days
    pdays = []
    for d in range(wk0 - 8, wk0):
        lit = []
        for i in range(8):
            for j in range(8):
                ci = cidx.get((round(bla + 0.25 * i, 3), round(blo + 0.25 * j, 3)))
                if ci is not None and d in by.get(ci, ()):
                    lit.append(i * 8 + j)
        pdays.append({"date": (_dt2.date(2026, m0, dd0) + _dt2.timedelta(days=d)).isoformat(), "lit": lit})
    present = [i * 8 + j for i in range(8) for j in range(8) if (round(bla + 0.25 * i, 3), round(blo + 0.25 * j, 3)) in cidx]
    patch_provs = sorted({prov_of.get((round(bla + 0.25 * i, 3), round(blo + 0.25 * j, 3))) for i in range(8) for j in range(8)} - {None})   # (its own name: "provs" is the map's shapes, written below)
    patch = {"lat": bla, "lon": blo, "present": present, "days": pdays, "provinces": patch_provs}
    # one day of the next-day fire-risk map, as the site shows it first: the day with the most fire detections on the map (a blind
    # replay: its season was never used to fit the forecast), with the fires detected on the day it was for
    DY = rd(case / "public/data/days.json")
    rday = max(DY["risk_days"], key=lambda x: x["fires"])
    assert rday["anchor"], "the map's busiest day is no longer a blind replay"
    target = (_dt2.date.fromisoformat(rday["day"]) + _dt2.timedelta(days=1)).isoformat()
    have = {x["day"] for x in DY["risk_days"]}
    RB = [G["bbox"][0] - 0.125, G["bbox"][1] - 0.125, G["bbox"][2] + 0.125, G["bbox"][3] + 0.125]
    risk_texture(case / "public/data/risk" / f"{rday['day']}.json", G["cells"], assets, RB)
    Image.new("RGBA", (4, 4), (0, 0, 0, 0)).save(assets / "none.png")
    rpts, rn = [], 0
    if target in have:
        jit = np.random.default_rng(20261106)
        for ci, k in rd(case / "public/data/risk" / f"{target}.json")["fires"]:
            la, lo = G["cells"][ci]
            rn += k
            for _ in range(min(6, 1 + int(math.log2(k + 1)))):
                rpts.append([round(lo + float(jit.uniform(-0.11, 0.11)), 3), round(la + float(jit.uniform(-0.11, 0.11)), 3)])
    risk = {"day": rday["day"], "target": target if target in have else None, "box": RB, "pts": rpts, "n": rn, "n_day": rday["fires"]}
    # where the smoke came from: the city the site's tracing opens on, on its smokiest traced day; the air parcels traced back from it
    EP = DY["episodes"]
    city = "singapore" if any(e["receptor"] == "singapore" for e in EP) else EP[0]["receptor"]
    ep = max((e for e in EP if e["receptor"] == city), key=lambda e: e["exposure"])
    BK = rd(case / "public/data/back" / city / f"{ep['day']}.json")
    P, sub = BK["parcels"], 4
    tpts = []
    for st in range(max(len(q) for q in P) - 1):
        for u in range(sub):
            for q in P:
                if st + 1 < len(q):
                    f = u / sub
                    tpts.append([round(q[st][1] + (q[st + 1][1] - q[st][1]) * f, 3), round(q[st][0] + (q[st + 1][0] - q[st][0]) * f, 3)])
    trace = {"city": city.replace("_", " ").title(), "day": ep["day"], "lon": REC[city]["lon"], "lat": REC[city]["lat"], "pts": tpts,
             "hours": (max(len(q) for q in P) - 1) * BK["step_hours"], "parcels": len(P), "per_step": sub}
    # chapter 2's real layer: NASA's daily true-colour pictures of the season (assets-src/gibs-2026, SOURCE.txt), one date per
    # picture; the clip media/smoke-2026-timelapse.mp4 (clips.json) is made from them in date order at 8.5 pictures a second
    gibs = sorted(q.stem for q in (here / "assets-src" / "gibs-2026").glob("2026-*.jpg"))
    return {
        "gibs": {"days": gibs, "fps": 8.5},
        "map": {"vb": list(VB), "provinces": provs},
        "centres": centres,
        "season": {"y26": sea["2026"], "y15": sea["2015"], "from": S["season_window"]["from"], "to": S["season_window"]["to"],
                   "years": {y: S["season_by_year"][y] for y in sorted(S["season_by_year"])}, "peak": S["peak_week"]},
        "peat_box": list(PEAT_BOX),
        "squares": {"land": RC["land"], "top": RC["top"], "hundred": hundred, "peat": peat_sq},
        "ranks": ranks, "bad": bad, "warn": warn,
        "islands": islands, "works": works,
        "condition": PR["works"]["condition"],
        "built3": built3,
        "pr3_hi": R["checks"]["PR-3"]["hi"],
        "land_peat": land_peat,
        "enso": R["checks"]["AN-2"]["enso_baseline"],
        "ck": {"name": "Central Kalimantan", "code": code["Central Kalimantan"], "seasons": ck, "works": works[code["Central Kalimantan"]]},
        "cities": cities,
        "sst": sst, "board": board, "fday": {"date": fday, "n": int(d26[dmax])},
        "an3": an3, "patch": patch, "risk": risk, "trace": trace,
        "credits": "Fire detections: NASA FIRMS (VIIRS on Suomi NPP), cleaned by the study · smoke over Borneo, 1 September 2026: NASA Earth "
                   "Observatory, Lauren Dauphin, MODIS data from NASA EOSDIS LANCE and GIBS/Worldview · El Niño: NOAA CPC · sea surface: NOAA OISST v2.1 (NCEI), via CoastWatch ERDDAP · warnings: NOAA CPC, BMKG, "
                   "ASEAN Specialised Meteorological Centre · schools: InfoPublik · cost: World Bank, 2016 · dryness and its forecasts: Copernicus "
                   "EMS and ERA5 (CC BY 4.0) · peat: PEATGRIDS, version 1.0 (Widyastuti et al. 2024, CC BY 4.0), Global Forest Watch, the Forestry Ministry's peat units · works and villages: the "
                   "peat agency's records (PRIMS; BRGM, now BPGMN), totals · state forest: Kementerian Kehutanan SIGAP · oil palm: Descals et al. 2021 "
                   "and 2024 (CC BY 4.0) · canals: Dadap et al. 2021 (CC BY 3.0) · roads: © OpenStreetMap contributors (ODbL) · fire starts: Global Fire "
                   "Atlas (Andela et al., CC BY 4.0) · burned area: Gaveau et al. 2021; Gaveau, Descals and Salim 2026 (CC BY 4.0) · Hoscilo 2009; "
                   "Salmayenti et al. 2026; Vetrita & Cochrane 2020; Nikonovas et al. 2020 · Earth: NASA Blue Marble · night lights: NASA Black Marble · relief: ETOPO 2022 (NOAA) · province outlines: geoBoundaries, from OpenStreetMap contributors (ODbL)",
    }
