"""Data for the transport video's pictures (vk build runs build() and merges its dict into V.D). Everything is read from the
study's records, never typed:

- D.asof: "Made <month year> · data <from> to <to>": made = the folder's last commit month (untracked: today); the data window
  is the study's own (cases/transport/web/src/data/revamp/meta.json window: January 2006 to October 2026).
- D.map: the thirteen cities and regencies of BPS's commuter survey as shapes for the relief world (geoBoundaries ADM2,
  CC BY 3.0 IGO, the same file the study's map uses), in the drawing units of the video's region box (region/region.json):
  x = (lon - west) x 1000, y = (north - lat) x 1000. Codes are BPS's names ("Jakarta Selatan", "Kota Bogor" ...).
- D.units: each unit's name as the page says it, whether it is in Jakarta, its commuters out and in, how they leave and
  travel (flows.json), and the point where its people live (data/records/commute_map.json, GHS-POP weighted).
- D.flows: the commuter flows between the units (BPS 2023, Table 2) with their two points, largest first.
- assets/pics/pop-glow.png: where people live, as the lights of the map before dawn (GHS-POP 2025, 1 km cells, as the study
  summed them; CC BY 4.0), laid on the region's box (the relief's "t-bm" night texture).
- D.region: the region's credit (EOX Sentinel-2 cloudless 2016, CC BY 4.0) and box.
- D.week (stage B2): TomTom's typical week in the city centre, hour by hour (jams.json tomtom.week.center): [day 0-6 from
  Monday, hour, % extra travel time, km/h].
- D.rail: the study's own rail timetable (data/acc/gtfs/rail_handencoded_2026-09.zip): every line station [lon, lat] and each
  line's stations in order (the first trip of each route), for the map of a stop within a walk.
- D.boxes: the air test's box over the plants west of Jakarta (air.json t10.box: west, south, east, north).
- D.endCredits, D.bpsNotice: the sources the video shows, and BPS's notice for its API as the page has it (index.astro BPS_NOTICE).
"""
import csv
import datetime
import io
import json
import re
import zipfile
import math
import subprocess
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

MONTHS = ("January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December")
GB_NAME = {"Jakarta Selatan": "Kota Jakarta Selatan", "Jakarta Timur": "Kota Jakarta Timur", "Jakarta Pusat": "Kota Jakarta Pusat",
           "Jakarta Barat": "Kota Jakarta Barat", "Jakarta Utara": "Kota Jakarta Utara", "Bogor": "Bogor", "Bekasi": "Bekasi",
           "Kota Bogor": "Kota Bogor", "Kota Bekasi": "Kota Bekasi", "Kota Depok": "Kota Depok", "Tangerang": "Tangerang",
           "Kota Tangerang": "Kota Tangerang", "Kota Tangerang Selatan": "Kota Tangerang Selatan"}


def rings(geom):
    if geom["type"] == "Polygon":
        return geom["coordinates"]
    return [r for poly in geom["coordinates"] for r in poly]


def build(video_dir, assets, F, cfg):
    here = Path(video_dir).resolve()
    root = here.parents[2]
    rv = root / "cases/transport/web/src/data/revamp"
    rd = lambda p: json.loads(Path(p).read_text())
    meta, flows = rd(rv / "meta.json"), rd(rv / "flows.json")
    cmap = rd(root / "cases/transport/data/records/commute_map.json")
    region = rd(here / "region" / "region.json")
    W, S, E, N = region["box"]

    # ── the as-of line ──
    try:
        made = subprocess.run(["git", "log", "-1", "--format=%cs", "--", "."], cwd=here, capture_output=True, text=True, timeout=10).stdout.strip()[:7]
    except (OSError, subprocess.SubprocessError):
        made = ""
    asof = {"made": made or datetime.date.today().isoformat()[:7], "data_from": meta["window"]["from"], "data_to": meta["window"]["to"]}

    # ── the thirteen units ──
    pts = {u["bps"]: u for u in cmap["units"]}
    units = []
    for u in flows["units"]:
        p = pts[u["bps"]]
        units.append({"code": u["bps"], "say": u["say"], "jakarta": u["jakarta"], "lon": p["lon"], "lat": p["lat"], "out": u["out"],
                      "in": u["in"], "leave": u["leave"], "modes": u["modes"]})
    assert len(units) == F["n_units"] == 13

    # ── their shapes, in the region's drawing units (1000 a degree) ──
    gb = rd(root / "cases/transport/data/raw/boundary/geoBoundaries-IDN-ADM2_simplified.geojson")
    byname = {f["properties"]["shapeName"]: f for f in gb["features"]}
    K = 1000.0
    vb = [0, 0, round((E - W) * K, 1), round((N - S) * K, 1)]
    provs = []
    for u in units:
        f = byname[GB_NAME[u["code"]]]
        d = ""
        for ring in rings(f["geometry"]):
            xy = [((lon - W) * K, (N - lat) * K) for lon, lat in ring]
            d += "M" + "L".join(f"{x:.1f} {y:.1f}" for x, y in xy) + "Z"
        provs.append({"code": u["code"], "d": d})

    # ── the flows between them, largest first, each with its two points ──
    idx = {i: u for i, u in enumerate(units)}
    pairs = sorted(flows["pairs"], key=lambda p: -p[2])
    fl = [{"from": idx[a]["code"], "to": idx[b]["code"], "n": n, "lon0": idx[a]["lon"], "lat0": idx[a]["lat"], "lon1": idx[b]["lon"],
           "lat1": idx[b]["lat"]} for a, b, n in pairs]
    assert fl[0]["n"] == F["largest_n"] and idx[pairs[0][0]]["say"] == F["largest_from"] and idx[pairs[0][1]]["say"] == F["largest_to"]

    # ── where people live, as light: the study's 1 km GHS-POP cells splatted on the region's box ──
    g = rd(root / "cases/transport/data/raw/ghspop/cells_1km_ghspop2025.json")
    PW, PH = 2000, int(round(2000 * (N - S) / (E - W)))
    # each 1 km cell becomes points of light scattered inside it, one for every 600 people (a seeded scatter, the same every
    # build), each a small soft dot; a faint wide glow under the densest parts. Lights, not a wash: rural cells stay dark
    rng = np.random.default_rng(7)
    dots = np.zeros((PH, PW), dtype=np.float32)
    cw, ch = 0.0095 / (E - W) * PW, 0.0091 / (N - S) * PH                    # one 1 km cell, in pixels
    for lon, lat, pop in zip(g["lon"], g["lat"], g["pop"]):
        n = int(pop // 600)
        if n <= 0:
            continue
        x = (lon - W) / (E - W) * PW + (rng.random(n) - 0.5) * cw
        y = (N - lat) / (N - S) * PH + (rng.random(n) - 0.5) * ch
        ok = (x >= 0) & (x < PW) & (y >= 0) & (y < PH)
        np.add.at(dots, (y[ok].astype(int), x[ok].astype(int)), 0.55 + 0.45 * rng.random(int(ok.sum())))
    d8 = Image.fromarray((np.clip(dots, 0, 1) * 255).astype(np.uint8), "L")
    core = np.asarray(d8.filter(ImageFilter.GaussianBlur(0.7))).astype(np.float32) / 255
    glow = np.asarray(d8.filter(ImageFilter.GaussianBlur(7))).astype(np.float32) / 255
    a = np.clip(1.6 * core + 1.1 * glow, 0, 0.85)
    rgba = np.zeros((PH, PW, 4), dtype=np.uint8)
    rgba[..., 0], rgba[..., 1], rgba[..., 2] = 255, 205, 140                  # warm window light
    rgba[..., 3] = (a * 255).astype(np.uint8)
    pics = assets / "pics"
    pics.mkdir(parents=True, exist_ok=True)
    Image.fromarray(rgba, "RGBA").save(pics / "pop-glow.png", optimize=True)
    (here / "assets-3d").mkdir(exist_ok=True)
    (here / "assets-3d" / "textures.json").write_text(json.dumps({"t-bm": "assets/pics/pop-glow.png"}, indent=1) + "\n")

    # ── stage B2: the week of the jams, the rail stations and lines, the plants' box, the end credits ──
    DAYS = ["MONDAY", "TUESDAY", "WEDNESDAY", "THURSDAY", "FRIDAY", "SATURDAY", "SUNDAY"]
    jams = rd(rv / "jams.json")
    week = sorted([[DAYS.index(d), h, c, v] for d, h, c, v in jams["tomtom"]["week"]["center"]])
    assert len(week) == 168
    with zipfile.ZipFile(root / "cases/transport/data/acc/gtfs/rail_handencoded_2026-09.zip") as z:
        rows = lambda n: list(csv.DictReader(io.TextIOWrapper(z.open(n), "utf-8-sig")))
        stops = {r["stop_id"]: (float(r["stop_lon"]), float(r["stop_lat"])) for r in rows("stops.txt")}
        trips = rows("trips.txt")
        st = rows("stop_times.txt")
    first = {}
    for t in trips:
        first.setdefault(t["route_id"], t["trip_id"])
    lines = []
    for rid, tid in first.items():
        seq = sorted((int(r["stop_sequence"]), r["stop_id"]) for r in st if r["trip_id"] == tid)
        lines.append({"route": rid, "pts": [list(stops[sid]) for _, sid in seq]})
    page = (root / "cases/transport/web/src/pages/index.astro").read_text()
    notice = re.search(r'const BPS_NOTICE = "([^"]+)"', page).group(1)
    air = rd(rv / "air.json")
    end = ("Data: BPS, Statistik Komuter Jabodetabek 2023 and 2019, and BPS's rail riders (BPS WebAPI) · Jakarta's transport agency "
           "(Dinas Perhubungan DKI Jakarta), LKIP 2025 · TransJakarta, KAI Commuter, MRT Jakarta, LRT Jakarta, LRT Jabodebek, Railink · "
           "OpenStreetMap contributors (ODbL) · WorldPop and GHSL (CC BY 4.0) · TomTom Traffic Index 2025, TomTom International BV · "
           "Contains modified Copernicus Sentinel data (Sentinel-5P TROPOMI, via NASA GES DISC) · ERA5, Copernicus Climate Change "
           "Service · US Embassy fine dust via OpenAQ · JICA · ITB · geoBoundaries · EOxCloudless 2016 · ETOPO 2022 · "
           "the study's model and checks: openstudy.id/transport")
    return {"week": week, "rail": {"stations": sorted({tuple(v) for v in stops.values()}), "lines": lines},
            "boxes": {"plants": air["t10"]["box"]}, "endCredits": end, "bpsNotice": notice,
            "asof": asof, "map": {"vb": vb, "provinces": provs}, "units": units, "flows": fl,
            "region": {"box": region["box"], "credit": region["credit"]},
            "credits": {"bps": "BPS, commuter survey of October 2023",
                        "map": "Map: geoBoundaries (CC BY 3.0 IGO) · EOxCloudless 2016, Copernicus Sentinel data (CC BY 4.0) · "
                               "lights where people live: GHS-POP 2025"}}
