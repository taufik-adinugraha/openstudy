"""The night-lights video's pictures and data, read from the case's published records (cases/nightlights-pulse/web), never typed.
Runs at `vk build` (the kit's signature: build(video_dir, assets_dir, F, cfg) -> dict, merged into V.D).

What it writes beside the page (film/assets/), all named in assets-3d/textures.json where the 3D stage reads them:
- NASA Black Marble over the relief's box, 2018 and 2025 (the second build's fetch_bm.py), and Weda Bay's close-ups (the energy
  video's);
- the sky over Mount Rinjani with the measured steps of added glow (the case page's own six pictures);
- the sky maps for 2014 and 2025 (the case page's); Bali on Nyepi night 2016 and two nights before, as the page shows them and as
  light alone (for the relief).
What it returns: regency outlines and their records (growth, people where no light is seen), the province records, the scatter
points, the sites and cities the scenes pin, and the credits.
"""
import json
import math
import shutil
from pathlib import Path

import numpy as np
from PIL import Image

BOX = (95.0, -11.5, 141.5, 6.5)                 # the relief's box (the kit's "indonesia" region): the outlines share it
VB = (0, 0, 1000.0, 387.1)                      # the outlines' viewBox (equirectangular)
SKY_GRID = (91.5, -14.5, 144.5, 9.5)            # the sky maps' grid: 30 arc-seconds, the 2014 atlas's (images.json)
PROV_EN = {"Maluku Utara": "North Maluku", "Nusa Tenggara Timur": "East Nusa Tenggara", "Sulawesi Tengah": "Central Sulawesi",
           "Papua Barat": "West Papua", "Jawa Barat": "West Java", "Jawa Tengah": "Central Java", "Jawa Timur": "East Java",
           "Papua Pegunungan": "Papua Pegunungan", "Papua Tengah": "Central Papua", "Papua Selatan": "South Papua",
           "Papua Barat Daya": "Southwest Papua", "Nusa Tenggara Barat": "West Nusa Tenggara", "Kalimantan Barat": "West Kalimantan",
           "Kalimantan Tengah": "Central Kalimantan", "Kalimantan Timur": "East Kalimantan", "Kalimantan Selatan": "South Kalimantan",
           "Kalimantan Utara": "North Kalimantan", "Sulawesi Selatan": "South Sulawesi", "Sulawesi Tenggara": "Southeast Sulawesi",
           "Sulawesi Utara": "North Sulawesi", "Sulawesi Barat": "West Sulawesi", "Sumatera Utara": "North Sumatra",
           "Sumatera Barat": "West Sumatra", "Sumatera Selatan": "South Sumatra", "DKI Jakarta": "Jakarta"}


# ── equirectangular outlines, simplified (the case videos' geo helpers, kept here so the video stands on the kit alone) ──
class Proj:
    def __init__(self, bbox, box):
        w0, s0, e0, n0 = bbox
        x, y, w, h = box
        self.k = min(w / (e0 - w0), h / (n0 - s0))
        self.x0 = x + (w - self.k * (e0 - w0)) / 2 - self.k * w0
        self.y0 = y + (h - self.k * (n0 - s0)) / 2 + self.k * n0

    def __call__(self, lon, lat):
        return self.x0 + self.k * lon, self.y0 - self.k * lat


def _dp(pts, tol):
    if len(pts) < 3:
        return pts
    keep = [False] * len(pts)
    keep[0] = keep[-1] = True
    stack = [(0, len(pts) - 1)]
    while stack:
        a, b = stack.pop()
        (ax, ay), (bx, by) = pts[a], pts[b]
        dx, dy = bx - ax, by - ay
        n = math.hypot(dx, dy)
        best, bi = -1.0, -1
        for i in range(a + 1, b):
            px, py = pts[i]
            d = abs(dy * px - dx * py + bx * ay - by * ax) / n if n > 1e-9 else math.hypot(px - ax, py - ay)
            if d > best:
                best, bi = d, i
        if best > tol:
            keep[bi] = True
            stack += [(a, bi), (bi, b)]
    return [p for p, k in zip(pts, keep) if k]


def rings(geom):
    if geom["type"] == "Polygon":
        return geom["coordinates"]
    if geom["type"] == "MultiPolygon":
        return [r for poly in geom["coordinates"] for r in poly]
    return []


def path(geom, proj, tol=0.22, min_px=0.5):
    out = []
    for ring in rings(geom):
        pts = _dp([proj(lon, lat) for lon, lat in ring], tol)
        xs, ys = [p[0] for p in pts], [p[1] for p in pts]
        if len(pts) < 3 or max(max(xs) - min(xs), max(ys) - min(ys)) < min_px:
            continue
        out.append("M" + "L".join(f"{x:.1f},{y:.1f}" for x, y in pts) + "Z")
    return "".join(out)


def centroid(geom):
    """The area-weighted centre of a (multi)polygon's outer rings, in degrees."""
    A = cx = cy = 0.0
    outer = geom["coordinates"][:1] if geom["type"] == "Polygon" else [p[0] for p in geom["coordinates"]]
    for ring in outer:
        for (x0, y0), (x1, y1) in zip(ring, ring[1:]):
            c = x0 * y1 - x1 * y0
            A += c; cx += (x0 + x1) * c; cy += (y0 + y1) * c
    if abs(A) < 1e-12:
        ring = rings(geom)[0]
        return sum(p[0] for p in ring) / len(ring), sum(p[1] for p in ring) / len(ring)
    return cx / (3 * A), cy / (3 * A)


def lights_only(src, dst):
    """The page's Nyepi pictures: the light (orange: red well above blue) kept as light; the page's grey (land with no clear
    view that night: cloud) kept as a faint grey veil, so the video can mark it; everything else (sea, clear dark land) on nothing."""
    a = np.asarray(Image.open(src).convert("RGB"), np.float32)
    k = np.clip((a[..., 0] - a[..., 2] - 18) / 120, 0, 1)
    grey = (np.abs(a[..., 0] - 58) < 12) & (np.abs(a[..., 1] - 64) < 12) & (np.abs(a[..., 2] - 76) < 12)
    out = np.dstack([a, k * 255])
    out[grey] = [128, 136, 150, 0.34 * 255]
    Image.fromarray(out.astype(np.uint8), "RGBA").save(dst, optimize=True)


def build(video_dir, assets, F, cfg):
    here = Path(video_dir).resolve()
    root = here.parents[2]
    web = root / "cases" / "nightlights-pulse" / "web"
    # the second build's Black Marble pictures (2018 and 2025, with bm.json), copied here on 20 November 2026 when the
    # old video folder video/cases/nightlights was archived to GCS and removed (the owner)
    old = here
    esrc = root / "video" / "cases" / "energy" / "assets-src"       # the energy video's: the parks' close-ups
    assets = Path(assets)
    rd = lambda p: json.loads(Path(p).read_text())
    plain, revamp, rr = rd(web / "src/data/plain.json"), rd(web / "src/data/revamp.json"), rd(web / "public/data/revamp_regencies.json")
    images, skyj, cal = rd(web / "public/img/images.json"), rd(web / "public/sky/sky.json"), rd(web / "public/data/calibration.json")
    shapes = rd(root / "cases/energy-transition/web/src/data/province_shapes.json")
    assert tuple(shapes["box"]) == BOX and tuple(shapes["viewBox"]) == VB, "the relief's outlines changed box"

    # ── the outlines: provinces (for borders and highlights) and the 514 regencies, in the same viewBox ──
    proj = Proj(BOX, VB)
    provs = [{"code": p["code"], "name": p["name"], "d": p["d"]} for p in shapes["provinces"]]
    feats = json.loads((web / "public/data/regencies.geojson").read_text())["features"]
    # each regency's yearly rates as the study fits them: 100 times the slope of the natural logarithm. The growth records call
    # them *_log_yr since 6 November 2026 (*_pct_yr are true percent a year from then on; before, they held the logarithm rates)
    lg = lambda v, k: v.get(k + "_log_yr", v.get(k + "_pct_yr"))
    byid = {r["id"]: r for r in plain["regencies"]}
    regs = []
    for f in feats:
        rid = f["properties"]["id"]; r = byid[rid]; v = rr.get(rid) or {}
        lon, lat = centroid(f["geometry"])
        regs.append({"id": rid, "name": r["name"], "d": path(f["geometry"], proj), "lon": round(lon, 3), "lat": round(lat, 3),
                     "prov": v.get("province"), "dark": v.get("dark"), "wo": bool(v.get("well_observed")), "g": lg(v, "growth")})
    assert len(regs) == F["regencies"], "the outlines no longer hold every regency"
    wo = [r for r in regs if r["wo"] and r["g"] is not None]
    assert len(wo) == F["growth_n"], "the regencies seen clearly enough are no longer the study's count"
    assert abs(sum(1 for r in wo if r["g"] > 0) / len(wo) - F["growth_up"]) < 1e-9, "their share that brightened no longer adds up"
    assert any(r["name"] == F["fastest_name"] for r in regs)

    # ── night lights: the whole country in 2018 and 2025 (VJ146A4, the relief's box); Weda Bay's close-ups ──
    bm = rd(old / "assets-src" / "bm.json")
    assert tuple(bm["box"]) == BOX
    for v in bm["files"].values():
        shutil.copyfile(old / "assets-src" / v["file"], assets / v["file"])
    for y in ("2018", "2025"):
        shutil.copyfile(esrc / f"bm-weda_bay-{y}.png", assets / f"bm-weda_bay-{y}.png")
    ebm = rd(esrc / "bm.json")["files"]
    pics = {"bm": sorted(int(f["year"]) for f in bm["files"].values()), "weda": [int(ebm["weda_bay-2018"]["year"]), int(ebm["weda_bay-2025"]["year"])]}
    wb = ebm["weda_bay-2025"]
    wbox = [round(wb["lon"] - wb["half_deg"], 4), round(wb["lat"] - wb["half_deg"], 4), round(wb["lon"] + wb["half_deg"], 4), round(wb["lat"] + wb["half_deg"], 4)]

    # ── growth against people and money (each regency seen clearly enough), and brightness against the size of the economy ──
    keep = [(k, v) for k, v in rr.items() if v.get("well_observed") and None not in (lg(v, "growth"), lg(v, "pop"), lg(v, "gdp"))]
    pts = [[round(lg(v, "pop"), 3), round(lg(v, "gdp"), 3), round(lg(v, "growth"), 2)] for k, v in keep]
    fastest = [i for i, (k, v) in enumerate(keep) if byid[k]["name"] == F["fastest_name"]]
    assert len(fastest) == 1, "the fastest regency is not on the growth boards"
    assert len(pts) == F["growth_n"], "the scatter no longer has the study's regencies"
    sc = cal["scatter"]; k25 = sc["years"].index(2025)
    lv = [p for p in sc["points"] if p["x"][k25] is not None and p["y"][k25] is not None]
    level = [[round(p["x"][k25], 3), round(p["y"][k25], 3)] for p in lv]
    level_fastest = [i for i, p in enumerate(lv) if p["name"] == F["fastest_name"]]
    lvat = {p["id"]: i for i, p in enumerate(lv)}
    pair = [lvat.get(k, -1) for k, v in keep]                      # each growth dot's own place on the board of size against brightness
    assert len(lvat) == len(lv) and sum(1 for j in pair if j >= 0) > 0.9 * len(pair), "the yearly record no longer holds the growth boards' regencies"

    # ── where no light is seen: provinces against the household survey; the people, by province; the highlands; the three ──
    pdk = revamp["people_dark"]
    provdark = [{"name": PROV_EN.get(p["name"], p["name"]), "dark": round(p["dark_share"], 4), "nopln": round(100 - p["households_with_pln_pct"], 2)}
                for p in pdk["provinces"] if p.get("households_with_pln_pct") is not None]
    darkpeople = []
    for p in pdk["provinces"]:
        rs = [r for r in regs if r["prov"] == p["name"]]
        assert rs, "no regencies for the province " + p["name"]
        darkpeople.append({"name": PROV_EN.get(p["name"], p["name"]), "people": round(p["dark_people"]), "java": p["code"][:1] == "3",
                           "lon": round(sum(r["lon"] for r in rs) / len(rs), 3), "lat": round(sum(r["lat"] for r in rs) / len(rs), 3)})
    assert abs(sum(d["people"] for d in darkpeople if d["java"]) / sum(d["people"] for d in darkpeople) - F["java_dark_share"]) < 0.002, "Java's share no longer adds up"
    low3 = []
    for i in range(3):
        nm = pdk["lowest_electricity"][i]["name"]; r = next(x for x in regs if x["name"] == nm)
        assert nm == F[f"low{i + 1}"], "the three regencies changed"
        low3.append({"name": nm, "id": r["id"], "prov": r["prov"], "lon": r["lon"], "lat": r["lat"]})
    hl = [r for r in regs if r["prov"] == F["hl_name"]]
    assert hl, "no regencies for the highland province"
    highlands = {"lon": round(sum(r["lon"] for r in hl) / len(hl), 3), "lat": round(sum(r["lat"] for r in hl) / len(hl), 3)}
    # the province as a glowing outline with a light tint (a picture of its own box, laid on the relief as added light): its
    # regencies filled into one mask, the edge of the mask drawn bright, a soft glow round it
    from PIL import ImageChops, ImageDraw, ImageFilter
    hlids = {r["id"] for r in hl}
    rgs = [rg for f in feats if f["properties"]["id"] in hlids for rg in (f["geometry"]["coordinates"] if f["geometry"]["type"] == "Polygon" else [p[0] for p in f["geometry"]["coordinates"]])]
    xs = [c[0] for rg in rgs for c in rg]; ys = [c[1] for rg in rgs for c in rg]
    hbox = [round(min(xs) - 0.3, 3), round(min(ys) - 0.3, 3), round(max(xs) + 0.3, 3), round(max(ys) + 0.3, 3)]
    W2 = 1400; H2 = round(W2 * (hbox[3] - hbox[1]) / (hbox[2] - hbox[0]))
    mask = Image.new("L", (W2, H2), 0); dr = ImageDraw.Draw(mask)
    for rg in rgs:
        dr.polygon([((x - hbox[0]) / (hbox[2] - hbox[0]) * W2, (hbox[3] - y) / (hbox[3] - hbox[1]) * H2) for x, y in rg], fill=255)
    band = ImageChops.subtract(mask, mask.filter(ImageFilter.MinFilter(7)))
    glow = band.filter(ImageFilter.GaussianBlur(7))
    al = np.clip(np.asarray(band, np.float32) + np.asarray(glow, np.float32) * 1.8 + np.asarray(mask, np.float32) * 0.07, 0, 255)
    rgb = np.zeros((H2, W2, 3), np.float32) + np.array([168, 186, 255], np.float32)
    Image.fromarray(np.dstack([rgb, al]).astype(np.uint8), "RGBA").save(assets / "hl-outline.png", optimize=True)

    # ── the study's national light, month by month (seasonally adjusted, as the study reads it): the calendar's shading ──
    idx = rd(web / "public/data/index.json")
    monthly = [[n["m"], round(n["sa"])] for n in idx["national"]]
    assert monthly[0][0] == F["first_month"] and monthly[-1][0] == F["latest_month"], "the national series no longer spans the record"

    # ── the sky: the Rinjani photograph with the glow added (the page's six levels), the two maps, the two observatories ──
    for lv in skyj["levels"]:
        shutil.copyfile(web / "public/sky" / lv["file"], assets / lv["file"])
    levels = [{"src": "assets/" + lv["file"], "ratio": lv["ratio"], "label": lv["label"]} for lv in skyj["levels"]]
    assert abs(levels[1]["ratio"] - F["level_polluted"]) < 0.001 and abs(levels[4]["ratio"] - F["level_mw"]) < 0.001, "the photo's steps are no longer the named levels"
    sky_maps = images["sky"]
    for y in ("2014", "2025"):
        shutil.copyfile(web / "public/img" / sky_maps["years"][y]["file"], assets / sky_maps["years"][y]["file"])
    cellpos = lambda c: (round(SKY_GRID[0] + (c[1] + 0.5) / 120, 3), round(SKY_GRID[3] - (c[0] + 0.5) / 120, 3))
    sites = {}
    for nm in ("Timau", "Bosscha"):
        s = revamp["sky"]["sites"][nm]; lon, lat = cellpos(s["cell"])
        sites[nm] = {"lon": lon, "lat": lat, "times": round(10 ** (-0.4 * (s["2025_mag"] - skyj["natural_mag"])), 3)}
    assert 123.5 < sites["Timau"]["lon"] < 124.5 and 107 < sites["Bosscha"]["lon"] < 108, "the sky grid's cells no longer land on the observatories"
    assert abs(revamp["sky"]["sites"]["Timau"]["2025_mag"] - F["timau_mag"]) < 1e-6 and abs(revamp["sky"]["sites"]["Bosscha"]["2025_mag"] - F["bosscha_mag"]) < 1e-6

    # ── Nyepi: Bali on its day of silence and two nights before (VNP46A2), as the page shows them, and as light alone ──
    ny = images["nyepi"]
    for nm, src in zip(("before", "during"), ny["files"]):
        shutil.copyfile(web / "public/img" / src, assets / f"nyepi-{nm}-map.png")
        lights_only(web / "public/img" / src, assets / f"nyepi-{nm}.png")
    nyy = revamp["nyepi"]
    assert len(nyy["usable_years"]) == F["nyepi_years"] and abs(nyy["bali_ratio_max"] - F["nyepi_max"]) < 1e-12

    # ── where to see the stars: the two cities and their nearest truly dark skies; the regencies with none on their island ──
    cities = []
    for key, label, fk in (("Kota Jakarta Pusat", "central Jakarta", "jkt"), ("Kota Yogyakarta", "Yogyakarta", "yog")):
        r = next(x for x in regs if x["name"] == key); td = rr[r["id"]]["truly_dark"]
        assert td["in"] == F[f"{fk}_dark_in"], "the nearest truly dark sky moved"
        cities.append({"name": label, "lon": r["lon"], "lat": r["lat"], "to": td["in"], "tlon": td["lon"], "tlat": td["lat"]})
    nodark = [r["id"] for r in regs if r["name"] in set(F["no_dark_names"])]

    # ── Southeast Asia: its eleven countries outlined, the neighbours faint (Natural Earth 1:50m, public domain) ──
    ne = json.loads((root / "video/cases/film/geo/sea_countries.geo.json").read_text())
    assert ne["source"].startswith("Natural Earth")
    SEA = {"BRN", "KHM", "IDN", "LAO", "MYS", "MMR", "PHL", "SGP", "THA", "TLS", "VNM"}
    SBOX, SVB = (90.0, -12.5, 146.0, 29.5), (0, 0, 640.0, 480.0)
    sproj = Proj(SBOX, SVB)
    sea = [{"name": f["properties"]["name"], "sea": f["properties"]["iso"] in SEA, "d": path(f["geometry"], sproj, tol=0.35, min_px=1.2)}
           for f in ne["features"]]
    assert sum(c["sea"] for c in sea) == 11, "the eleven countries of Southeast Asia are not all in the outline file"
    sea = [c for c in sea if c["d"]]

    # ── where the nights are clearest: each month's share of people whose nearest truly dark sky is clearest then ──
    clear = revamp["darksky"]["clearest_month_by_people"]
    assert revamp["darksky"]["clearest_month_top"] == F["clearest_month"]

    return {
        "map": {"vb": list(VB), "provinces": provs},
        "hl_outline": {"box": hbox, "regs": sorted(hlids)},
        "monthly": monthly,
        "sea": {"vb": list(SVB), "countries": sea},
        "clear": clear,
        "pics": pics,
        "regs": regs,
        "growth_r2": {"pop": revamp["growth"]["r2"]["population"], "gdp": revamp["growth"]["r2"]["gdp"]},
        "scatter": {"pts": pts, "level": level, "pair": pair, "level_year": sc["years"][k25], "fastest": fastest[0],
                    "level_fastest": level_fastest[0] if level_fastest else -1},
        "weda": {"box": wbox, "lon": wb["lon"], "lat": wb["lat"]},
        "dark": {"provinces": provdark, "people_by_province": darkpeople, "low3": low3, "highlands": highlands},
        "sky": {"levels": levels, "credit": skyj["credit"], "maps": {"box": list(SKY_GRID), "colours": sky_maps["colours"], "labels": sky_maps["labels"],
                "levels": sky_maps["levels_ratio"]}, "sites": sites},
        "nyepi": {"box": ny["box"], "year": ny["year"], "by_year": nyy["bali_ratio_by_year"], "map_before": "assets/nyepi-before-map.png",
                  "map_during": "assets/nyepi-during-map.png"},
        "find": {"cities": cities, "nodark": nodark},
        "credits": "Night lights: NASA Black Marble, Collection 2 (Román et al. 2018) · people: BPS's population projection for 2025, with Google Open Buildings; "
                   "GHS-POP and HRSL to compare · electrification: ESDM · homes' main source of lighting: BPS (Susenas 2025) · gas flares: Elvidge & Zhizhin (2021) · "
                   "lamp-fishing boats: Lumban-Gaol et al. (2019) · night-sky atlas: Falchi et al. (2016) · Rinjani sky photo: Ryan Gustiawan Putra "
                   "(CC BY-SA 4.0), Wikimedia Commons, skyglow added by openstudy.id · star counts: Kyba et al. (2023) · turtles: KKP and CMS · "
                   "insects: Owens et al. (2020), after Eisenbeis (2006) · pollinators: Knop et al. (2017) · health: Lai et al. (2021) · Bosscha: detikJabar · "
                   "Timau: ITB, CNN Indonesia, the Cabinet Secretariat (2018) and detikInet · ground sky readings: Priyatikanto et al. (2023), Herdiwijaya et al. (2020) · "
                   "dark-sky policy: Wibowo (2025), Penerbit BRIN · West Java Regional Regulation 2/2016 · "
                   "laws: Slovenia, France, Chile · warmer light: American Medical Association (2016) · dark-sky places: DarkSky International · "
                   "Weda Bay: IWIP · solar lamp kits: ESDM (2024) · Nyepi: Karang et al. (2021), PLN via detikBali · the Moon's phases: U.S. Naval Observatory and NASA · "
                   "Earth: NASA Blue Marble · relief: ETOPO 2022 (NOAA) · regency outlines: geoBoundaries, from BPS, WFP and OCHA ROAP (CC BY 3.0 IGO) · Southeast Asia: Natural Earth · "
                   "Layanan ini menggunakan API Badan Pusat Statistik (BPS).",
    }
