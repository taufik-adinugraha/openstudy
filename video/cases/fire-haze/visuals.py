"""Data for the pictures, read from the fire-haze case's published records (cases/fire-haze/web), never typed: the season replayed
square by square and day by day (NASA FIRMS, as the case cleans it), where the peat lies, the forecasts' ranks, the islands at the
same dryness, the works by province, the squares that burned most in 2015 and 2019 (data/repeat_cells.json: rebuilt from the
case's own fire record, and it must give the published share). The one photograph is NASA's (public domain): smoke over Borneo
on 1 September 2026."""
import json
import re
import shutil
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

BOX = (95.0, -11.5, 141.5, 6.5)                 # the relief's box: Indonesia's outlines share it
VB = (0, 0, 1000.0, 387.1)
PEAT_BOX = (94.5, -9.5, 119.5, 7.0)             # the peat picture's own box, laid on the relief (the study area and a margin)
PEAT_PX = 24                                     # pixels per degree: a study square (a quarter of a degree) is six across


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
    n_peat = 0
    for (lat, lon), cc, pm in zip(G["cells"], G["country"], G["peat_m"]):
        if cc != "IDN" or not pm or pm <= 0:
            continue
        n_peat += 1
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
    # the canals-and-roads sum at other distances and in the worst season, for the note beside it: (S/A) / ((1-S)/(1-A)), the same numbers
    P3 = json.loads((root / "cases/fire-haze/data/checks/PP-3.json").read_text())
    odds = lambda s, a: (s / a) / ((1 - s) / (1 - a))
    A3 = P3["peat_land"]["A"]
    band = lambda b: sorted(odds(P3["results"][k]["S"][b], A3[b]) for k in ("gfa", "viirs"))
    y15 = sorted(odds(next(x for x in P3["results"][k]["by_season"] if x["season"] == 2015)["S_1km"], A3["1km"]) for k in ("gfa", "viirs"))
    raw = {"half_km": band("0.5km"), "one_km": band("1km"), "two_km": band("2km"), "y2015": y15}
    assert 2 <= raw["one_km"][0] and raw["one_km"][1] <= 3 and raw["y2015"][1] < 2 and 1.35 < raw["half_km"][0] < 1.45 and 1.95 < raw["half_km"][1] < 2.05 \
        and 4.5 < raw["two_km"][0] and raw["two_km"][1] < 5.5, "the canals-and-roads note no longer matches the record"
    pp3 = {k: [round(x, 2 if k == "one_km" else 1) for x in v] for k, v in raw.items()}
    TN2 = R["measurements"]["TN-2"]["by_class"]
    tn = lambda c: sorted(TN2[m]["study_area"]["2012_2026_pooled"]["detections"]["by"][c]["ratio"] for m in TN2)
    land_peat = {"prod_mineral": tn("production_forest|mineral"), "prod_peat": tn("production_forest|peat"), "cons_peat": tn("conservation_protection_forest|peat")}
    assert land_peat["prod_mineral"][1] < 1 and land_peat["prod_peat"][0] > 3 and land_peat["cons_peat"][0] > 2.5, "the note on production forest's peat no longer matches the record"
    ck = byp["Central Kalimantan"]
    cities = [[k.replace("_", " ").title(), round(v["lon"], 3), round(v["lat"], 3)] for k, v in REC.items()]
    return {
        "map": {"vb": list(VB), "provinces": provs},
        "centres": centres,
        "season": {"y26": sea["2026"], "y15": sea["2015"], "from": S["season_window"]["from"], "to": S["season_window"]["to"],
                   "years": {y: S["season_by_year"][y] for y in sorted(S["season_by_year"])}, "peak": S["peak_week"]},
        "peat_box": list(PEAT_BOX),
        "squares": {"land": RC["land"], "top": RC["top"], "hundred": hundred},
        "ranks": ranks, "bad": bad, "warn": warn,
        "islands": islands, "works": works,
        "condition": PR["works"]["condition"],
        "built3": built3,
        "pr3_hi": R["checks"]["PR-3"]["hi"],
        "pp3": pp3, "land_peat": land_peat,
        "enso": R["checks"]["AN-2"]["enso_baseline"],
        "ck": {"name": "Central Kalimantan", "code": code["Central Kalimantan"], "seasons": ck, "works": works[code["Central Kalimantan"]]},
        "cities": cities,
        "credits": "Fire detections: NASA FIRMS (VIIRS on Suomi NPP), cleaned by the study · smoke over Borneo, 1 September 2026: NASA Earth "
                   "Observatory, Lauren Dauphin, MODIS data from NASA EOSDIS LANCE and GIBS/Worldview · El Niño: NOAA CPC · warnings: NOAA CPC, BMKG, "
                   "ASEAN Specialised Meteorological Centre · schools: InfoPublik · cost: World Bank, 2016 · dryness and its forecasts: Copernicus "
                   "Emergency Management Service and ERA5 (CC BY 4.0) · peat: PEATGRIDS (Widyastuti et al. 2025, CC BY 4.0), Global Forest Watch, the Forestry Ministry's peat units · works and villages: the "
                   "peat agency's records (PRIMS; BRGM, now BPGMN), totals · state forest: Kementerian Kehutanan SIGAP · oil palm: Descals et al. 2021 "
                   "and 2024 (CC BY 4.0) · canals: Dadap et al. 2021 (CC BY 3.0) · roads: © OpenStreetMap contributors (ODbL) · fire starts: Global Fire "
                   "Atlas (Andela et al., CC BY 4.0) · burned area: Gaveau et al. 2021; Gaveau, Descals and Salim 2026 (CC BY 4.0) · Hoscilo 2009; "
                   "Salmayenti et al. 2026; Vetrita & Cochrane 2020; Nikonovas et al. 2020 · Earth: NASA Blue Marble · night lights: NASA Black Marble · relief: ETOPO 2022 (NOAA)",
    }
